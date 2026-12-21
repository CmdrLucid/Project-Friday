"""Export the approved sword trail ('Wide arc', slash05, user 2026-12-17) for the game front end (user 2026-12-21:
'den Bogen aus Blender uebernehmen').
Run: flatpak run --command=blender org.blender.Blender -b ~/.landstalker_remake/assets/nigel_study/shoulder02/Nigel.blend \
       --python remake/recipes/nigel/slash_arc_export.py
Writes ~/.landstalker_remake/assets/game/near/nigel_study/shoulder02/SlashArc.glb: the five 'Wide stroke' meshes with their
19 shape keys '15'..'33' (key t is fully on at Slash frame t + 1, 60 fps, see wide_arc() in slash05.py) and the material
names; Godot (remake/godot/massan.gd) drives the morph weights from the Slash clip time and draws the materials itself
(emission colour x strength, opacity, the wash's fade ramp across UV v)."""
import os
import bpy

out = os.path.expanduser("~/.landstalker_remake/assets/game/near/nigel_study/shoulder02/SlashArc.glb")
os.makedirs(os.path.dirname(out), exist_ok=True)
strokes = [o for o in bpy.data.objects if o.name.startswith("Wide stroke")]
assert len(strokes) == 5, [o.name for o in strokes]
bpy.ops.object.select_all(action="DESELECT")
for o in strokes:
    o.driver_remove("hide_render")
    o.driver_remove("hide_viewport")
    o.hide_render = o.hide_viewport = False
    o.hide_set(False)
    o.select_set(True)
    for k in o.data.shape_keys.key_blocks:
        k.value = 0.0
    o.data.shape_keys.animation_data_clear()
bpy.context.view_layer.objects.active = strokes[0]
bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_morph=True, export_morph_normal=False,
                          export_animations=False, export_apply=False, export_materials="PLACEHOLDER", export_yup=True)
print("slash_arc_export:", out, os.path.getsize(out), "bytes")
