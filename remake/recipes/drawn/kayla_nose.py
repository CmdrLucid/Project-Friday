"""kayla_nose.py - the nose of the present Kayla melted into her face as on her second outfit (user 2027-01-02: 'ja').  Writes a whole file, of which tools/kayla_nose.py takes only the face: clips, whip, bath and foam of the game files stay bit for bit.
blender -b --factory-startup -P recipes/drawn/kayla_nose.py -- OLD_KAYLA.glb NEW.glb    (OLD = with the nose as a piece of its own, in git before 2027-01-02)"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *
import transfer
src, dst = sys.argv[sys.argv.index('--')+1:][:2]; start(); BATH = 'Bath' in src
nose_ = lambda p: p['bone'] == 'Head' and 250 < p['n'] < 600 and p['col'][0] > 180 and p['hi'].x-p['lo'].x < 1.3 and .8 < p['hi'].z-p['lo'].z < 2.2 and p['hi'].y < (-1.8 if not BATH else 99) and (not BATH or p['n'] == 358)          # as in kayla_outfit.py
rig, obs, mv, pts, acts = transfer.live(src, lambda p: True, nose=nose_); print('nose pieces', len(APART))
if len(APART) != 1: raise SystemExit('Error: one nose expected')
melt_nose(obs, rest=True)
rig.animation_data.action = next(a for a in acts if a.name.startswith('Stand')); bpy.context.scene.frame_set(0)
for o in bpy.data.objects: o.select_set(o in [rig]+obs)
bpy.context.view_layer.objects.active = rig
for a in acts: a.name = a.name.split('_'+rig.name)[0]
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', use_selection=True, export_animations=True, export_animation_mode='ACTIONS', export_frame_range=False, export_force_sampling=True, export_anim_slide_to_zero=True, export_vertex_color='NONE', export_image_format='AUTO', export_extras=True)
import palette_uv; palette_uv.fix(Path(dst)); print(dst, Path(dst).stat().st_size, 'bytes', flush=True)
