"""big pictures of heads side by side for judging faces: blender -b -P head_test.py -- game/near/x/Name.glb ...  -> ~/.landstalker_remake/assets/head_test/<Name>_<view>.png (front, 3/4, profile), same light and scale per head"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1]/'lib')]
import bpy
import figurekit as fk
from mathutils import Vector as V
base = Path.home()/'.landstalker_remake/assets'
fk.orc.out = base/'head_test'; fk.orc.out.mkdir(exist_ok=True)
for f in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(base/f))
    q = [o.matrix_world@V(c) for o in bpy.data.objects if o.type == 'MESH' for c in o.bound_box]; h = max(p.z for p in q); n = Path(f).stem
    top = {'Kayla': 34.6, 'Duke': 34.6}.get(n, h); size = {'Kayla': 13, 'Duke': 14}.get(n, h*.47); c = (0, -1, top-size*.47)
    fk.preview({'X': base/f}, [(n+'_v', 'X', 0, 3, size, c, 460, 460), (n+'_d', 'X', -32, 5, size, c, 460, 460), (n+'_p', 'X', -88, 3, size, c, 460, 460)], {'X': 0})
