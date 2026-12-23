"""How far Friday pushes the flap of the backpack up (user 2026-12-22: 'sie schiebt ja quasi die Klappe mit ihrem Kopf nach oben').
Open nigel_study/idle01/Nigel.blend in Blender 5.2 after anim02.py. For every pass of Peek and Out it searches the smallest value of Nigel's shape key
'Flap lift' at which nothing of her is above the leather (tips may sink ALLOW into it), and writes friday/anim02/flap.json for godot/massan.gd."""
from pathlib import Path
import json, sys
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
sys.path.insert(0, str(Path(__file__).resolve().parent)); from peek_times import *
ALLOW, STEPS = .05, 40; root = Path(bpy.data.filepath).parent.parent.parent/'friday/anim02'; sc = bpy.context.scene
flap = bpy.data.objects['Pack flap'].data; low = [v.co.copy() for v in flap.shape_keys.key_blocks['Basis'].data]; high = [v.co.copy() for v in flap.shape_keys.key_blocks['Flap lift'].data]; faces = [tuple(f.vertices) for f in flap.polygons]
trees = [BVHTree.FromPolygons([a.lerp(b, k/STEPS) for a, b in zip(low, high)], faces) for k in range(STEPS+1)]
with bpy.data.libraries.load(str(root/'Friday.blend')) as (s, d): d.objects = s.objects; d.actions = ['Peek', 'Out', 'In']
fr = next(o for o in d.objects if o.type == 'ARMATURE')
for o in d.objects: sc.collection.objects.link(o)
GONE_IN = 100      # passes of In after which only the feet are left in sight (godot/massan.gd hides the rest)
def need(parts, seat=SEAT):
    dg = bpy.context.evaluated_depsgraph_get(); P = [q for o in parts for q in (seat@v.co for v in o.evaluated_get(dg).data.vertices) if q.z > 19.6 and q.y < 4.4]
    for k, t in enumerate(trees):
        bad = 0
        for q in P:
            h = t.ray_cast(q, V((0, 0, -1)), 2.2)
            if h[0] and h[3] > ALLOW: bad += 1
        if bad == 0: return k/STEPS
        P = [q for q in P if (h := t.ray_cast(q, V((0, 0, -1)), 2.2))[0]] or P      # the flap only goes up: the others stay clear
    return 1.
mesh = {o.name.split('.')[0]: o for o in d.objects if o.type == 'MESH'}; out = {}
for clip, passes in (('Peek', range(0, LENGTH+1, 2)), ('Out', range(0, 63, 2)), ('In', range(0, 119, 2))):
    fr.animation_data.action = bpy.data.actions[clip]; fr.animation_data.action_slot = fr.animation_data.action.slots[0]; r = []; fr.matrix_world = seat = SEAT_IN if clip == 'In' else SEAT
    for t in passes:
        sc.frame_set(t+1); parts = [mesh['Friday']]
        if clip == 'Out': parts += [mesh['Friday wings']]*(t >= 12)+[mesh['Friday legs']]*(t >= 24)
        if clip == 'In': parts = parts*(t < GONE_IN)+[mesh['Friday wings']]*(t < GONE_IN)+[mesh['Friday legs']]
        r.append(need(parts, seat) if clip == 'Out' or (clip == 'In' and t >= 22) or (clip == 'Peek' and IN <= t <= GONE) else 0.)
    r = [max(r[max(0, i-2):i+3]) for i in range(len(r))]; r = [sum(r[max(0, min(len(r)-1, i+k))] for k in range(-2, 3))/5 for i in range(len(r))]; out[clip] = [round(min(x, .45), 3) for x in r]      # one knee grazes the leather for a moment, better than a flap that flies open
    print('CHECK', clip, out[clip], flush=True)
(root/'flap.json').write_text(json.dumps(out)); print('DONE', flush=True)
