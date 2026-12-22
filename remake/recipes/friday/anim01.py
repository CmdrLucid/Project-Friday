"""Friday's clips. Open friday/model01/Friday.blend (Blender 5.2); writes friday/anim01/ (Friday.blend, Friday.glb).
  Fly   48 passes, loop, hovering: wings beat, body bobs against the beat, legs dangle, tail swings.
  Peek  480 passes, plays together with Nigel's Idle (recipes/nigel/idle01.py): she sits in the backpack, looks out of the gap on the right
        side, holds on to the edge, looks at Nigel, ducks away. For the clip she hangs on Nigel's Pack bone at SEAT; legs, wings and tail hidden.
The timing marks are shared through peek_times.py."""
from math import *
from pathlib import Path
import sys
import bpy
from mathutils import Matrix as M, Vector as V
sys.path.insert(0, str(Path(__file__).resolve().parent)); from peek_times import *
sc = bpy.context.scene; src = Path(bpy.data.filepath); assert src.parent.name == 'model01'
out = src.parent.parent/'anim01'; out.mkdir(parents=True, exist_ok=True); bpy.context.preferences.filepaths.save_version = 0
rig = next(o for o in sc.objects if o.type == 'ARMATURE'); parts = [o for o in sc.objects if o.type == 'MESH']; body = bpy.data.objects['Friday']
T = M.Translation; order = [b.name for b in rig.data.bones]; up = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}; J = {b.name: b.head_local.copy() for b in rig.data.bones}; E = {b.name: b.tail_local.copy() for b in rig.data.bones}
def R(x=0, y=0, z=0): return M.Rotation(radians(z), 4, 'Z')@M.Rotation(radians(y), 4, 'Y')@M.Rotation(radians(x), 4, 'X')
rig['Blink'] = 0.
d = body.data.shape_keys.key_blocks['Blink'].driver_add('value').driver; v = d.variables.new(); v.name = 'b'; v.type = 'SINGLE_PROP'; v.targets[0].id = rig; v.targets[0].data_path = '["Blink"]'; d.expression = 'b'


def pose(turns, root=M.Identity(4)):
    m = {}
    for n in order: m[n] = (m[up[n]] if up[n] else root)@T(J[n])@turns.get(n, M.Identity(4))@T(-J[n])
    return m
def aim(p, q, a, b): return T(a)@(q-p).rotation_difference(b-a).to_matrix().to_4x4()@T(-p)
def reach(m, side, hand, pole, turn):
    """arm to a point; hand gets the rotation `turn`"""
    a, b, c = (n+side for n in ('Upper arm', 'Forearm', 'Hand')); h = m['Chest']@J[a]; l1, l2 = (J[b]-J[a]).length, (J[c]-J[b]).length; d = hand-h; r = d.length
    if r > l1+l2-.01: hand = h+d*((l1+l2-.01)/r); d = hand-h; r = d.length
    d.normalize(); pole = (pole-d*pole.dot(d)).normalized(); x = (l1*l1-l2*l2+r*r)/(2*r); e = h+d*x+pole*sqrt(max(.0001, l1*l1-x*x))
    m[a] = aim(J[a], J[b], h, e); m[b] = aim(J[b], J[c], e, hand); m[c] = T(hand)@turn@T(-J[c])
def grip(side, fingers, thumb):
    """hand rotation from the directions of the fingers and the thumb"""
    a = 'Hand'+side; f0 = (E[a]-J[a]).normalized(); t0 = V((0, -1, 0)); t0 = (t0-f0*t0.dot(f0)).normalized(); f = V(fingers).normalized(); t = V(thumb); t = (t-f*t.dot(f)).normalized()
    A = M((f0, t0, f0.cross(t0))).transposed(); B = M((f, t, f.cross(t))).transposed(); return (B@A.transposed()).to_4x4()
def write(name, seq, blink):
    act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act; last = {}
    for t, m in enumerate(seq):
        for n in order:
            rest = rig.data.bones[n].matrix_local; b = rest.inverted()@(m[up[n]].inverted()@m[n] if up[n] else m[n])@rest; q = b.to_quaternion()
            if n in last: q.make_compatible(last[n])
            last[n] = q.copy(); p = rig.pose.bones[n]; p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = q; p.location = b.translation
            for path in ('location', 'rotation_quaternion'): p.keyframe_insert(data_path=path, frame=t+1)
        rig['Blink'] = float(blink(t)); rig.keyframe_insert(data_path='["Blink"]', frame=t+1)
    print('CHECK', name, len(seq), flush=True)
def lids(marks): return lambda t: max([max(0., 1-abs(t-k-2.5)/2.6) for k in marks]+[0.])


# ---- Fly -----------------------------------------------------------------------------------------------------------------
N = 48; seq = []
for t in range(N+1):
    a = tau*t/N; beat = 2*a; w = sin(beat); late = sin(beat-.8); slow = sin(a)      # two wing beats per loop, slow sway
    turns = {'Hips': R(14+2*sin(beat+.6), 2.5*slow), 'Chest': R(-7-2*w, -2*slow, 3*slow), 'Head': R(-6+3*sin(beat+1.4), -3*slow, 5*sin(a+.6))}
    for s, side in ((1, '.L'), (-1, '.R')):
        turns['Wing'+side] = R(0, s*(4+27*w), s*(-14-15*sin(beat-.5))); turns['Wing tip'+side] = R(0, s*(6+24*sin(beat-.95)), s*(-8-10*late))
        turns['Upper arm'+side] = R(-6+5*sin(beat+.9), s*(-7-6*sin(beat+.4))); turns['Forearm'+side] = R(-16+4*sin(beat+.2), s*-10); turns['Hand'+side] = R(8*sin(beat-.4), s*(-14))
        lead = 1 if s > 0 else -.4
        turns['Thigh'+side] = R(-16*lead-5+4*sin(beat-.5+.7*s), s*-3); turns['Shin'+side] = R(26+14*max(0, -s)+7*sin(beat-1.2+.6*s)); turns['Foot'+side] = R(34+6*sin(beat-1.8+.6*s))
    for i in range(8): turns['Tail.%02d' % i] = R(5*sin(beat-.5*i), 4*sin(a-.55*i), 11*sin(a-.5*i))
    seq.append(pose(turns, T((.18*slow, .10*sin(beat), .42*sin(beat+pi*.92)))))
write('Fly', seq, lids([20]))

# ---- Peek ----------------------------------------------------------------------------------------------------------------
P = SEAT; inv = P.inverted(); seq = []; quiet = lambda t: 1.
rim = {'.L': inv@V(RIM[0]), '.R': inv@V(RIM[1])}                        # where the hands lie on the edge, in her own space
for t in range(LENGTH+1):
    c = lambda *k: curve(t, k)
    high = c((IN+6, 0), (IN+16, .52), (HALF, .50), (HALF+12, 1.), (OUT-10, 1.), (OUT-5, 1.06), (OUT+5, .0))      # 0 hidden .. 1 leaning on the edge
    bob = .5*sin(t*tau/88)+.3*sin(t*tau/53+1)
    look = c((IN, 0), (IN+22, 0), (IN+30, 34), (IN+42, 34), (HALF-8, -30), (HALF+4, -24), (HALF+24, 8), (150, 12), (172, 40), (205, 38), (222, -8), (NOTICE+12, -6), (NOTICE+26, 58), (TURNBACK, 60), (TURNBACK+20, 30), (OUT-8, 24), (OUT+4, 0))   # + = towards Nigel's face
    nod = c((IN, 6), (HALF, -2), (HALF+20, 0), (172, 6), (222, -6), (NOTICE+26, -16), (NOTICE+50, -20), (TURNBACK, -14), (OUT-6, 4), (OUT+5, 22)); tilt = c((HALF+20, 0), (150, -9), (205, 7), (NOTICE+30, 11), (NOTICE+60, 14), (TURNBACK+10, 0))
    shift = V(HIDE).lerp(V((0, 0, 0)), high); lean = 4+30*high+1.2*bob*high
    m = pose({'Hips': R(lean), 'Chest': R(6*high, 0, look*.12), 'Head': R(-lean*.86-2+nod+1.6*bob, tilt, look*.88)}, T(shift+V((0, 0, .03*bob))))
    grab = smooth((high-.30)/.25)
    for s, side in ((1, '.L'), (-1, '.R')):
        free = m['Chest']@(J['Upper arm'+side]+V((s*.25, -.9, -.9)))
        wave = smooth((t-NOTICE-44)/8)*smooth((TURNBACK-6-t)/8) if side == '.L' else 0.               # a little wave to Nigel, with the hand on his side
        p = free.lerp(rim[side], grab); top = m['Chest']@V((s*(2.45+.22*sin(t*.42)), -1.35, 7.75)); p = p.lerp(top, wave)
        hold = grip(side, (s*.10, -.86, -.50), (-s, 0, -.1)); hello = grip(side, (s*(.25+.55*sin(t*.42)), -.15, 1.), (-s, -.25, 0))
        reach(m, side, p, V((s*1.0, .35, -.35)), hold.to_quaternion().slerp(hello.to_quaternion(), wave).to_matrix().to_4x4())
    seq.append(m)
write('Peek', seq, lids([IN+34, HALF+30, 196, 214, NOTICE+34, TURNBACK+12]))

sc.render.fps = 60; bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = rig
for o in [rig, *parts]: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'Friday.glb'), export_format='GLB', use_selection=True, export_animations=True, export_frame_range=False, export_force_sampling=True, export_anim_slide_to_zero=True)
sc.frame_end = 48; bpy.ops.wm.save_as_mainfile(filepath=str(out/'Friday.blend'), compress=True); print('DONE', out, flush=True)
