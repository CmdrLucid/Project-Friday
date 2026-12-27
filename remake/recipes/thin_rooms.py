"""THINNER ROCK (user 2026-12-27, after pictures of 392: 'ja' to a quarter): room models with far more triangles than anybody sees.  blender -b --factory-startup -P remake/recipes/thin_rooms.py -- FROM TO SHARE [LEAST]
every .glb of FROM with more than LEAST triangles (default 20000) -> TO with SHARE of them (the rock first, the rest of the room is weighted to stay); smaller ones are copied.  Materials, pictures, places stay; what one walks on is the
map of the room (rooms/dun<N>.json), not this model.  Room 392: 733000 -> 183000 triangles, 52 -> 65 pictures a second.
AFTER A LABYRINTH ROOM IS BUILT AGAIN (recipes/areas/labyrinth.py) run this once from the fine file; never twice on the same one.  Fine files of 2026-12-27: lktest/sicherung/labyrinth_fein_2026-12-27."""
import bpy, glob, os, shutil, sys
a = sys.argv[sys.argv.index("--") + 1:]; src, dst, share = a[0], a[1], float(a[2]); least = int(a[3]) if len(a) > 3 else 20000; os.makedirs(dst, exist_ok=True); A = B = 0
for f in sorted(glob.glob(os.path.join(src, "*.glb"))):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); objs = [o for o in bpy.data.objects if o.type == "MESH"]; n = sum(len(o.data.polygons) for o in objs); out = os.path.join(dst, os.path.basename(f)); A += n
    if n <= least: shutil.copyfile(f, out); B += n; print("thin_rooms: %s %d, kept" % (os.path.basename(f), n), flush=True); continue
    m = 0
    for o in objs:
        bpy.context.view_layer.objects.active = o; me = o.data; keep, rock = set(), set()
        for p in me.polygons: (rock if me.materials and me.materials[p.material_index] and me.materials[p.material_index].name.startswith(("lab_rock", "lab_edge")) else keep).update(p.vertices)
        o.vertex_groups.new(name="rock").add(list(rock - keep), 1.0, "REPLACE"); d = o.modifiers.new("d", "DECIMATE"); d.ratio = share; d.vertex_group = "rock"; d.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier="d"); o.vertex_groups.clear(); m += len(o.data.polygons)
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format="GLB", export_image_format="AUTO"); B += m; print("thin_rooms: %s %d -> %d, %.1f MB" % (os.path.basename(f), n, m, os.path.getsize(out) / 1e6), flush=True)
print("thin_rooms: together %.2f -> %.2f million triangles" % (A / 1e6, B / 1e6))
