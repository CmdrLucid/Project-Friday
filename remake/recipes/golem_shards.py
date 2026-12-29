"""THE GUARDS BEFORE THE STATUE OF JYPTA FALL TO PIECES (user 2026-12-24: 'cooler, wenn die Statuen auf dem Weg zerfallen wuerden statt runterzuplumpsen').   python3 remake/tools/build_asset.py golem_shards
Golem_Green in the first pass of Stand, cut into solid lumps: random places in the body, each lump = the part of the body that is nearest to its place (cut by the middle planes, cuts closed with rough broken stone).
Writes game/near/monsters/Golem_Green_Shards.glb: objects Shard.000 .. with their own middle as origin, all together = the standing figure.  godot/intro.gd lets them fall."""
import os, sys, random
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import bpy, bmesh
import gameprop as G
from mathutils import Matrix, Vector as V3
from mathutils.bvhtree import BVHTree
G.start(); N = 50; BASE = os.path.expanduser(os.environ.get("LANDSTALKER_REMAKE_ASSETS", "~/.landstalker_remake/assets")) + "/game/near/monsters/"
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=BASE + "Golem_Green.glb", merge_vertices=True)
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE"); src = max((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: len(o.data.vertices)); act = next(a for a in bpy.data.actions if a.name.split(".")[0] == "Stand")
rig.animation_data_create(); [rig.animation_data.nla_tracks.remove(t) for t in list(rig.animation_data.nla_tracks)]; rig.animation_data.action = act
if hasattr(rig.animation_data, "action_slot") and act.slots: rig.animation_data.action_slot = act.slots[0]
bpy.context.scene.frame_set(int(act.frame_range[0])); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(src.evaluated_get(dg)); me.transform(src.evaluated_get(dg).matrix_world)
# Rejoin the duplicated vertices along UV seams before cutting. Keep the
# per-corner UVs and close any holes with the inner stone material.
weld=bmesh.new()
weld.from_mesh(me)
bmesh.ops.remove_doubles(weld,verts=weld.verts[:],dist=.00005)
def seal(b,material):
    edges=[e for e in b.edges if e.is_boundary]
    if edges:
        uv=b.loops.layers.uv.active or b.loops.layers.uv.new()
        for f in bmesh.ops.holes_fill(b,edges=edges,sides=0)['faces']:
            f.material_index=material
            f.smooth=False
            f.normal_update()
            n=f.normal
            if n.length<.0001:continue
            u=n.orthogonal().normalized()
            v=n.cross(u)
            for loop in f.loops:loop[uv].uv=(loop.vert.co.dot(u)/12,loop.vert.co.dot(v)/12)
seal(weld,len(me.materials))
print("boundaries before cutting",sum(e.is_boundary for e in weld.edges))
weld.to_mesh(me)
weld.free()
P = np.array([v.co[:] for v in me.vertices]); print("golem", [m.name for m in me.materials], [c.name for c in me.color_attributes], len(me.vertices), len(me.polygons), P.min(0), P.max(0)); tree = BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices for p in me.polygons]); R = random.Random(139)
def inside(p):
    n = 0; q = V3(p); w = V3((.31, .17, .94)).normalized()
    for _ in range(60):
        h = tree.ray_cast(q, w)
        if h[0] is None: break
        n += 1 if h[1].dot(w) > 0 else -1; q = h[0] + w * .001
    return n > 0
S = []; gap = 5.6
while len(S) < N:
    for _ in range(4000):
        p = V3([R.uniform(P[:, k].min(), P[:, k].max()) for k in range(3)])
        if all((p - q).length > gap for q in S) and inside(p): S.append(p); break
    else: gap *= .93
r = np.random.default_rng(4); t = np.zeros((128, 128))
for k, a in ((4, 1.0), (8, .8), (16, .6), (32, .4), (64, .25)):      # rough broken stone: soft noise in five sizes, tileable
    g = r.normal(0, 1, (k, k)); q = np.arange(128) / 128 * k; i0 = q.astype(int); u = q - i0; u = u * u * (3 - 2 * u); i1 = (i0 + 1) % k; row = g[i0] * (1 - u)[:, None] + g[i1] * u[:, None]; t += a * (row[:, i0] * (1 - u) + row[:, i1] * u)
t = (t - t.min()) / (t.max() - t.min())
broken = G.material("golem_broken", np.array((96., 148, 136)) * (.62 + .55 * t)[..., None], .95, normal=t * 5)
if not me.materials: me.materials.append(broken)
inner = len(me.materials); me.materials.append(broken); out = []
for i, s in enumerate(S):
    b = bmesh.new(); b.from_mesh(me)
    for q in sorted((q for q in S if q is not s), key=lambda q: (q - s).length)[:22]:
        n = (q - s).normalized(); c = (q + s) / 2
        if not b.verts or max((v.co - c).dot(n) for v in b.verts) <= 0: continue
        cut = bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=c, plane_no=n, clear_outer=True); e = [g for g in cut["geom_cut"] if isinstance(g, bmesh.types.BMEdge) and g.is_valid and g.is_boundary]
        if e:
            f = bmesh.ops.holes_fill(b, edges=e, sides=0)["faces"]; uv = b.loops.layers.uv.active or b.loops.layers.uv.new(); u = n.orthogonal().normalized(); w = n.cross(u)
            for g in f:
                g.material_index = inner; g.smooth = False
                if g.normal.dot(n) < 0: g.normal_flip()
                for l in g.loops: l[uv].uv = (l.vert.co.dot(u) / 12, l.vert.co.dot(w) / 12)
    if not b.faces: b.free(); continue
    seal(b,inner)
    assert not any(e.is_boundary for e in b.edges), "open shard"
    bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 3]); m = bpy.data.meshes.new("Shard.%03d" % len(out)); b.to_mesh(m); b.free(); [m.materials.append(q) for q in me.materials]; c = sum((v.co for v in m.vertices), V3()) / len(m.vertices); m.transform(Matrix.Translation(-c)); o = bpy.data.objects.new("Shard.%03d" % len(out), m); o.location = c; out.append(o)
for o in [o for o in bpy.data.objects if o not in out]: bpy.data.objects.remove(o)
for o in out: bpy.context.collection.objects.link(o)
bpy.ops.export_scene.gltf(filepath=BASE + "Golem_Green_Shards.glb", export_format="GLB", export_animations=False, export_apply=True, export_yup=True, export_vertex_color="ACTIVE", export_all_vertex_colors=True)
print("PROP Golem_Green_Shards: %d lumps, %d triangles, %.2f MB" % (len(out), sum(len(o.data.polygons) for o in out), os.path.getsize(BASE + "Golem_Green_Shards.glb") / 1e6))
