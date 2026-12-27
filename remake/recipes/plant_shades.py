"""Bodies that throw the shadows of pines and bushes on the island (plants_land/*_Shade.glb): 644 -> 70 and 180 -> 50 triangles (2026-12-27: in the Greenmaze the shadows alone were 1.7 million triangles, 3 to 4 ms of 20).
blender -b --factory-startup -P remake/recipes/plant_shades.py -- FROM TO      FROM = folder with the finer bodies (lktest/sicherung/plants_land_2026-12-27), never the simple ones again.  They keep the paint of the tree: with a plain one the trees that open round Nigel left their shadows behind."""
import bpy, os, sys
A, O = sys.argv[sys.argv.index("--") + 1:][:2]; os.makedirs(O, exist_ok=True)
for f, n in (("Pine_Shade", 70), ("Shrub_Shade", 50)):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(A, f + ".glb")); o = [x for x in bpy.data.objects if x.type == "MESH"][0]; bpy.context.view_layer.objects.active = o; o.select_set(True); a = len(o.data.polygons)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=.05); bpy.ops.object.mode_set(mode="OBJECT")
    d = o.modifiers.new("d", "DECIMATE"); d.ratio = n / len(o.data.polygons); bpy.ops.object.modifier_apply(modifier="d"); bpy.ops.export_scene.gltf(filepath=os.path.join(O, f + ".glb"), use_selection=True, export_format="GLB"); print("plant_shades:", f, a, "->", len(o.data.polygons))
