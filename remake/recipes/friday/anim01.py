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
SCALE = .62; HIP = V((-2.42, 2.85, 17.42)); SEAT = M.Translation(HIP)@M.Rotation(radians(TURN), 4, 'Z')@M.Scale(SCALE, 4)@M.Translation((0, -.05, -4.25)); RIM = ((-3.80, 1.98, EDGE+.21), (-3.80, 3.46, EDGE+.17))   # the seat of this older figure
def lerp(a, b, t): return a+(b-a)*t
sc = bpy.context.scene; src = Path(bpy.data.filepath); assert src.parent.name == 'model01'
out = src.parent.parent/'anim01'; out.mkdir(parents=True, exist_ok=True); bpy.context.preferences.filepaths.save_version = 0
rig = next(o for o in sc.objects if o.type == 'ARMATURE'); parts = [o for o in sc.objects if o.type == 'MESH']; body = bpy.data.objects['Friday']
T = M.Translation; order = [b.name for b in rig.data.bones]; up = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}; J = {b.name: b.head_local.copy() for b in rig.data.bones}; E = {b.name: b.tail_local.copy() for b in rig.data.bones}
def R(x=0, y=0, z=0): return M.Rotation(radians(z), 4, 'Z')@M.Rotation(radians(y), 4, 'Y')@M.Rotation(radians(x), 4, 'X')
for e in ('.L', '.R'):
    rig['Blink'+e] = 0.; d = body.data.shape_keys.key_blocks['Blink'+e].driver_add('value').driver; v = d.variables.new(); v.name = 'b'; v.type = 'SINGLE_PROP'; v.targets[0].id = rig; v.targets[0].data_path = '["Blink%s"]' % e; d.expression = 'b'


rig['Ears'] = 0.; d = body.data.shape_keys.key_blocks['Ears back'].driver_add('value').driver; v = d.variables.new(); v.name = 'b'; v.type = 'SINGLE_PROP'; v.targets[0].id = rig; v.targets[0].data_path = '["Ears"]'; d.expression = 'b'
def pose(turns, root=M.Identity(4)):
    m = {}
    for n in order: m[n] = (m[up[n]] if up[n] else root)@T(J[n])@turns.get(n, M.Identity(4))@T(-J[n])
    return m
def aim(p, q, a, b): return T(a)@(q-p).rotation_difference(b-a).to_matrix().to_4x4()@T(-p)
def reach(m, side, hand, pole, turn, bend=0.):
    """arm to a point; hand gets the rotation `turn`"""
    a, b, c = (n+side for n in ('Upper arm', 'Forearm', 'Hand')); h = m['Chest']@J[a]; l1, l2 = (J[b]-J[a]).length, (J[c]-J[b]).length; d = hand-h; r = d.length
    far = r > l1+l2-.01                                                # deep in the pack the shoulder may be out of reach: nobody sees the upper arm there
    if far: r = l1+l2-.01
    d.normalize(); pole = (pole-d*pole.dot(d)).normalized(); x = (l1*l1-l2*l2+r*r)/(2*r); e = h+d*x+pole*sqrt(max(.0001, l1*l1-x*x))
    e = hand-d*(l2-.005) if far else e; m[a] = aim(J[a], J[b], h, e); m[b] = aim(J[b], J[c], e, hand); m[c] = T(hand)@turn@T(-J[c]); k = 'Fingers'+side
    ax = ((E[c]-J[c]).normalized()).cross(V((0, -1, 0))).normalized(); m[k] = m[c]@T(J[k])@M.Rotation(radians(bend), 4, ax)@T(-J[k])
def grip(side, fingers, thumb):
    """hand rotation from the directions of the fingers and the thumb"""
    a = 'Hand'+side; f0 = (E[a]-J[a]).normalized(); t0 = V((0, -1, 0)); t0 = (t0-f0*t0.dot(f0)).normalized(); f = V(fingers).normalized(); t = V(thumb); t = (t-f*t.dot(f)).normalized()
    A = M((f0, t0, f0.cross(t0))).transposed(); B = M((f, t, f.cross(t))).transposed(); return (B@A.transposed()).to_4x4()
def write(name, seq, blink, ears=lambda t: 0.):
    act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act; last = {}
    for t, m in enumerate(seq):
        for n in order:
            rest = rig.data.bones[n].matrix_local; b = rest.inverted()@(m[up[n]].inverted()@m[n] if up[n] else m[n])@rest; q = b.to_quaternion()
            if n in last: q.make_compatible(last[n])
            last[n] = q.copy(); p = rig.pose.bones[n]; p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = q; p.location = b.translation
            for path in ('location', 'rotation_quaternion'): p.keyframe_insert(data_path=path, frame=t+1)
        for e, x in zip(('.L', '.R'), blink(t)): rig['Blink'+e] = float(x); rig.keyframe_insert(data_path='["Blink%s"]' % e, frame=t+1)
        rig['Ears'] = float(ears(t)); rig.keyframe_insert(data_path='["Ears"]', frame=t+1)
    print('CHECK', name, len(seq), flush=True)
def lids(marks, wink=None):
    def f(t):
        b = max([max(0., 1-abs(t-k-2.5)/2.6) for k in marks]+[0.]); w = smooth((t-wink)/4)*smooth((wink+24-t)/5) if wink else 0.
        return b, max(b, w)                                             # left, right eye
    return f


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
# Like a child at a railing (user 2026-12-22): both hands hook over the edge first, then she pulls herself up, eyes, slip, chin on the edge.
inv = SEAT.inverted(); seq = []; rim = {'.L': inv@V(RIM[0]), '.R': inv@V(RIM[1])}
def local(d): return (inv.to_3x3()@V(d)).normalized()
for t in range(LENGTH+1):
    c = lambda *k: curve(t, k)
    # height of the head in own units: 0 = chin on the edge, -1.25 = only the eyes, -4.6 = gone
    up_ = c((EYES-12, -4.1), (EYES+4, -1.55), (EYES+9, -1.02), (EYES+14, -1.14), (SLIP, -1.10), (SLIP+7, -2.25), (SLIP+12, -2.10), (CHIN, -.10), (CHIN+6, .16), (CHIN+14, 0), (NOTICE+10, 0), (NOTICE+24, .22), (WINK+30, .20), (OUT-14, .02), (OUT-7, .30), (OUT+3, -1.8), (OUT+11, -4.1))
    fwd = c((EYES-10, 2.6), (EYES+2, 1.75), (CHIN-6, 1.65), (CHIN+5, .05), (OUT-6, .0), (OUT+2, 1.6), (OUT+10, 2.6))                                                   # towards / over the edge
    strain = smooth((t-EYES+6)/8)*smooth((CHIN+8-t)/10); wob = .035*sin(t*1.05)*strain; sway = sin(t*tau/96)
    look = c((EYES+8, 0), (EYES+20, -30), (EYES+30, 28), (SLIP, 10), (CHIN+8, 0), (CHIN+22, -34), (CHIN+40, -30), (CHIN+58, 24), (NOTICE+8, 16), (NOTICE+26, 52), (TURNBACK+4, 52), (TURNBACK+20, 10), (OUT-10, 0))   # + = towards Nigel's face
    nod = c((EYES, -8), (SLIP, -4), (CHIN+2, -14), (CHIN+14, 5), (NOTICE+8, 4), (NOTICE+26, -5), (WINK+20, -6), (TURNBACK+18, 3), (OUT-7, -10), (OUT+4, 8)); tilt = c((CHIN+10, 0), (CHIN+30, -10), (CHIN+58, 9), (NOTICE+12, 0), (WINK, 13), (WINK+26, 15), (TURNBACK+12, 0))
    m = pose({'Hips': R(8), 'Chest': R(6, 0, look*.10), 'Head': R(-12+nod+1.2*sway, tilt+2*wob*20, look*.90)}, T((wob, fwd, up_+.05*sway)))
    for s, side in ((1, '.L'), (-1, '.R')):
        first = IN+4 if side == '.R' else HAND2; go = OUT+13 if side == '.L' else OUT+17; e = rim[side]
        out_ = smooth((t-first)/9)*smooth((go-t)/6); pat = .22*abs(sin((t-first-8)*.42))*smooth((t-first-7)/3)*smooth((first+21-t)/4)       # comes up from inside, pats the edge, holds
        below = e+V((0, 2.3, -2.6)); over = e+V((0, .75, .95)); p = below.lerp(over, smooth(out_*2)).lerp(e, smooth(out_*2-1))+V((0, 0, pat))
        flat_ = local((-1., 0, -.10)); hang = grip(side, flat_, V((-s, 0, 0)))                                                               # palm down, thumbs towards each other
        bend = lerp(8, 88, smooth((out_-.72)/.28))-20*pat
        wave = smooth((t-WINK+2)/8)*smooth((WINK+44-t)/8) if side == '.L' else 0.
        if wave: tip_ = sin((t-WINK)*.46); bend = lerp(bend, 38+34*tip_, wave); p = p+V((.05, .05, .42*wave)); hang = hang.to_quaternion().slerp(grip(side, V((s*.15, -.55, .85)), V((-s, 0, 0))).to_quaternion(), wave).to_matrix().to_4x4()   # waves with the fingers, wrist on the edge
        reach(m, side, p, V((s*.8, .5, -.9)), hang, bend)
    seq.append(m)
write('Peek', seq, lids([EYES+16, SLIP+6, CHIN+26, CHIN+62, NOTICE+20, TURNBACK+10], WINK+2), lambda t: curve(t, [(NOTICE+14, 1.), (NOTICE+24, .90), (TURNBACK, .90), (TURNBACK+12, 1.)]))      # down while she hides, up when Nigel looks

sc.render.fps = 60; bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = rig
for o in [rig, *parts]: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'Friday.glb'), export_format='GLB', use_selection=True, export_animations=True, export_frame_range=False, export_force_sampling=True, export_anim_slide_to_zero=True)
sc.frame_end = 48; bpy.ops.wm.save_as_mainfile(filepath=str(out/'Friday.blend'), compress=True); print('DONE', out, flush=True)
