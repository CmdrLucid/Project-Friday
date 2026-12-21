"""Seat the villagers' eyes on the head (user 2026-12-21: from the side they float in front of it).

The sculpts stack flat balls (rim, white, iris, pupil, glint) in front of a round skull. Here every point of an eye is dropped onto the skull along
the eye's own direction and gets back only a thin layer height and a gentle common bulge; rims dive under the fur. Brows and lashes follow.
Open a finished villager .blend in Blender 5.2, `-- --out FOLDER` (default: next to it; the old .blend / .glb go to before_eyes/ first).
Only vertex positions of the eye parts change; rig, weights, clips, materials stay."""
from math import *
from pathlib import Path
from shutil import copyfile
import sys
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

src = Path(bpy.data.filepath); args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
out = Path(args[args.index('--out')+1]) if '--out' in args else src.parent
bpy.context.preferences.filepaths.save_version = 0
rig = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE'); mesh = next(o for o in bpy.context.scene.objects if o.type == 'MESH' and o.parent == rig)
me = mesh.data; co = [v.co.copy() for v in me.vertices]; mat = [m.name.split('.')[0] for m in me.materials]
near = {}                                                              # connected pieces with their materials
root = list(range(len(co)))
def find(i):
    while root[i] != i: root[i] = root[root[i]]; i = root[i]
    return i
for e in me.edges:
    a, b = map(find, e.vertices)
    if a != b: root[a] = b
pieces = {}
for f in me.polygons: pieces.setdefault(find(f.vertices[0]), [set(), []]); p = pieces[find(f.vertices[0])]; p[0].add(mat[f.material_index]); p[1].append(f)
class Piece:
    def __init__(self, mats, faces):
        self.mats = mats; self.faces = faces; self.ids = sorted({i for f in faces for i in f.vertices}); p = [co[i] for i in self.ids]
        self.lo = V([min(q[k] for q in p) for k in range(3)]); self.hi = V([max(q[k] for q in p) for k in range(3)]); self.c = (self.lo+self.hi)/2; self.size = self.hi-self.lo
pieces = [Piece(*p) for p in pieces.values()]
only = lambda m: [p for p in pieces if p.mats == {m}]
whites = only('white'); assert len(whites) == 2, len(whites)
skull = max((p for p in only('russet') if p.hi.z > whites[0].c.z > p.lo.z and abs(p.c.x) < .3), key=lambda p: p.size.x*p.size.z)
tree = BVHTree.FromPolygons(co, [list(f.vertices) for f in skull.faces])
new = {}
report = []
for w in whites:
    s = 1 if w.c.x > 0 else -1; rx, rz = w.size.x/2, w.size.z/2; k = w.size.z/2/1.46           # k: size against the adult sculpt
    hit = tree.ray_cast(V((w.c.x, w.lo.y-5*k, w.c.z)), V((0, 1, 0)))[0]
    # looking direction of the eye = mean normal of the skull under it, level
    n = V((0, 0, 0))
    for du in (-.6, 0, .6):
        for dv in (-.6, 0, .6): n += tree.ray_cast(V((w.c.x+du*rx, w.lo.y-5*k, w.c.z+dv*rz)), V((0, 1, 0)))[1]
    n = n.normalized(); n = -n if n.y > 0 else n; n.z *= .5; n.normalize(); side = V((0, 0, 1)).cross(n).normalized(); up = n.cross(side)
    def drop(p):
        h = tree.ray_cast(p+n*20*k, -n)[0]
        return h if h else None
    group = lambda m: [p for p in only(m) if (p.c-w.c).length < 1.25*k and p.size.z < 4.2*k and p.size.z > .15*k]
    stack = [(p, .05) for p in group('brow') if p.size.z > w.size.z*.95]+[(w, .10)]+[(p, .15) for p in group('iris')]
    stack += [(p, .19) for p in group('eye') if p.size.z > .8*k and p.size.x > .8*k]
    glints = group('glint'); rim = stack[0][0]; assert len(stack) == 4, [p.mats for p, _ in stack]
    R = max(abs((co[i]-w.c).dot(side)) for i in rim.ids), max(abs((co[i]-w.c).dot(up)) for i in rim.ids)
    def bulge(p):
        q = p-w.c; r = min(1., (q.dot(side)/R[0])**2+(q.dot(up)/R[1])**2); return .30*k*(1-r)
    before = max((co[i]-(drop(co[i]) or co[i])).dot(n) for g in glints for i in g.ids)/k
    for p, level in stack+[(g, .215) for g in glints]:
        depth = [(co[i]-p.c).dot(n) for i in p.ids]; top = max(depth)
        for i, d in zip(p.ids, depth):
            g = drop(co[i]); f = d/top                                   # 1 = middle of the front, 0 = edge, below = back
            if g is None: continue
            new[i] = g+n*((-.06*k+(level+.06)*k*min(1., max(0., f))**.5+bulge(g)) if f > 0 else -.16*k*min(1., -f)-.06*k+bulge(g)*(1+f))
    # brows and lashes: their middle line comes down onto the skull (lashes: onto the rim), thickness kept
    extra = [p for p in only('brow') if p is not rim and p.c.x*s > .5*k and p.lo.z > w.c.z+.4*k and p.lo.z < w.hi.z+2.6*k and p.c.y < w.c.y+3*k and p.size.y < 4*k]
    lashes = [p for p in only('eye') if p.c.x*s > 0 and p not in [q for q, _ in stack] and abs(p.c.z-w.hi.z) < 1.3*k and p.c.y < w.c.y+2*k and p.c.z > w.c.z]
    for p in extra+lashes:
        pts = [(i, drop(co[i])) for i in p.ids]; pts = [(i, g) for i, g in pts if g]
        if len(pts) < len(p.ids)*.7: continue
        val = {i: (co[i]-g).dot(n) for i, g in pts}; lift = .16 if p in extra else .13
        for i, g in pts:
            x = (co[i]-w.c).dot(side); ws = [(exp(-((((co[j]-w.c).dot(side)-x)/(.35*k))**2)), val[j]) for j, _ in pts]
            mid = sum(a*b for a, b in ws)/sum(a for a, _ in ws)
            new[i] = g+n*(max(-.12*k, (val[i]-mid)*(.8 if p in extra else 1.))+lift*k+(bulge(g)*.8 if p in lashes else 0.))
    for i, q in new.items(): me.vertices[i].co = q
    after = max((new[i]-drop(new[i])).dot(n) for g in glints for i in g.ids)/k
    report.append('%s highest point %.2f -> %.2f, brows %d, lashes %d' % ('left' if s > 0 else 'right', before, after, len(extra), len(lashes)))
me.update()
print('EYES', src.name, report, 'points moved', len(new), 'of', len(co), flush=True)
if '--dry' not in args:
    keep = out/'before_eyes'
    for f in (src, src.with_suffix('.glb')):
        if f.exists() and out == src.parent and not (keep/f.name).exists(): keep.mkdir(exist_ok=True); copyfile(f, keep/f.name)
    act = rig.animation_data.action
    bpy.ops.object.select_all(action='DESELECT'); rig.hide_set(False); rig.select_set(True); mesh.select_set(True); bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.gltf(filepath=str(out/(src.stem+'.glb')), export_format='GLB', use_selection=True, export_animations=True, export_frame_range=False,
                              export_force_sampling=True, export_anim_slide_to_zero=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/src.name), compress=True)
