"""Friday with bones, blink and clips (user 2026-12-22: 'am Friday-Modell von Codex nichts mehr aendern, nur die Bewegungen und das Blinzeln
ergaenzen'). Open friday/model02/Friday.blend in Blender 5.2; writes friday/anim02/ (Friday.blend, Friday.glb). The rest shape, the colours and the
pictures of model02 stay exactly as they are (checked at the end).
  Fly   48 passes, loop, hovering.
  Out   84 passes, crawls out of the backpack and pushes off.
  In    134 passes, head first back into the backpack, the tail runs over the lip behind her and stays outside.
  Peek  480 passes, runs in step with Nigel's Idle (../nigel/idle01.py), marks and seat in peek_times.py.
Shape keys Blink.L / Blink.R: the eye patches lie ON the skin, so a blink pushes them and the upper lash down to the lower lid, the skin behind is the
closed lid. model02 is built from separate pieces (islands), every piece gets its bone by what it is. Lengths in fifths of a unit are model02's own."""
from math import *
from pathlib import Path
import sys
import bpy
from mathutils import Matrix as M, Vector as V, Quaternion as Q
from mathutils.bvhtree import BVHTree
sys.path.insert(0, str(Path(__file__).resolve().parent)); from peek_times import *
def lerp(a, b, t): return a+(b-a)*t
sc = bpy.context.scene; src = Path(bpy.data.filepath); assert src.parent.name == 'model02'
out = src.parent.parent/'anim02'; out.mkdir(parents=True, exist_ok=True); bpy.context.preferences.filepaths.save_version = 0
parts = [bpy.data.objects[n] for n in ('Friday', 'Friday legs', 'Friday wings', 'Friday tail')]; body, legs, wings, tail = parts
REST = {o.name: [v.co.copy() for v in o.data.vertices] for o in parts}; sides = ((1, '.L'), (-1, '.R')); T = M.Translation
def R(x=0, y=0, z=0): return M.Rotation(radians(z), 4, 'Z')@M.Rotation(radians(y), 4, 'Y')@M.Rotation(radians(x), 4, 'X')
def P5(*p): return V(p)/5

# ---- skeleton (places from model02.py) ------------------------------------------------------------------------------------
J, E, up = {}, {}, {}
def bone(n, a, b, parent=None): J[n], E[n], up[n] = V(a), V(b), parent
bone('Hips', P5(0, .2, HIPS*5), P5(0, .1, 33)); bone('Chest', P5(0, .1, 33), P5(0, .2, 42.5), 'Hips'); bone('Head', P5(0, .25, 44.2), P5(0, .2, 54.6), 'Chest'); bone('Hair', P5(0, 3.2, 49.6), P5(0, 5.6, 42.5), 'Head')
PALM = {}
for s, e in sides:
    bone('Lock'+e, P5(s*4.1, -.6, 50.2), P5(s*4.6, -.2, 43.5), 'Head'); bone('Ear'+e, P5(s*3.8, .3, 48.4), P5(s*9.68, 1.41, 51.6), 'Head')
    sh, el, wr = P5(s*4.5, .08, 39.8), P5(s*8.15, .42, 34.19), P5(s*11.68, -2.61, 30.11); f = V((s*.93, -.33, -.37)).normalized(); th = -V((s*.32, .94, -.065)); th = (th-f*th.dot(f)).normalized(); PALM[e] = (f, th)
    bone('Upper arm'+e, sh, el, 'Chest'); bone('Forearm'+e, el, wr, 'Upper arm'+e); bone('Hand'+e, wr, wr+f*.34, 'Forearm'+e); bone('Fingers'+e, wr+f*.34, wr+f*.64, 'Hand'+e)
    hip, kn, an = P5(s*2.15, .1, 26.4), P5(s*2.84, -.5, 15.0), P5(s*3.7, .35, 3.3)
    bone('Thigh'+e, hip, kn, 'Hips'); bone('Shin'+e, kn, an, 'Thigh'+e); bone('Foot'+e, an, P5(s*3.95, -2., 1.3), 'Shin'+e)
    bone('Wing'+e, P5(s*2.24, 1.44, 40.5), P5(s*14.2, 4.35, 53.42), 'Chest'); bone('Wing tip'+e, P5(s*14.2, 4.35, 53.42), P5(s*36.8, 11, 57.51), 'Wing'+e)
line = [P5(*p) for p in ((0, 1.72, 26.67), (-3.64, 4, 23.26), (-8.57, 3.46, 19.51), (-11.64, 1.31, 15.16), (-10.2, -2.86, 12.34), (-6.51, -4.71, 12.1), (1, -5.17, 14.22), (8.2, -3.95, 15), (13.28, -2.31, 13.43), (13.94, -2.43, 10.36), (11.81, -3.02, 7.26))]
KT = 2; rings = [sum((tail.data.vertices[k*10+i].co for i in range(10)), V())/10 for k in range(41)]; assert max((rings[4*k]-line[k]).length for k in range(11)) < .02      # the tube of model02: four rings per piece
line = rings[::4//KT]; NT = 10*KT                                       # two bones per piece (user 2026-12-23: the tail 'wirkt noch ein bisschen falsch'): with ten long ones it cut through the leather below the lip
for i in range(NT): bone('Tail.%02d' % i, line[i], line[i+1], 'Tail.%02d' % (i-1) if i else 'Hips')
order = list(J)

# ---- weights: one rule per piece ------------------------------------------------------------------------------------------
def islands(me):
    p = list(range(len(me.vertices)))
    def f(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for e in me.edges: a, b = f(e.vertices[0]), f(e.vertices[1]); p[max(a, b)] = min(a, b)
    d = {}
    for i in range(len(p)): d.setdefault(f(i), []).append(i)
    return list(d.values())
def two(a, b, w): return {a: 1-w, b: w}
def seg(p, a, b): d = b-a; t = min(1., max(0., (p-a).dot(d)/d.dot(d))); return (p-a-d*t).length
def near(p, names, sharp):
    d = {n: seg(p, J[n], E[n]) for n in names}; m = min(d.values()); x = {n: exp(-((v-m)/sharp)**1.5) for n, v in d.items()}; x = {n: v for n, v in x.items() if v > .02}; t = sum(x.values()); return {n: v/t for n, v in x.items()}
def across(p, a, b, half):
    """hinge: from bone a to bone b along b's joint plane (bisector of the two bones)"""
    n = ((J[b]-J[a]).normalized()+(E[b]-J[b]).normalized()).normalized(); return two(a, b, smooth((p-J[b]).dot(n)/(2*half)+.5))
EYE, LASH = {'.L': [], '.R': []}, {'.L': [], '.R': []}   # pieces of the eyes per side
def rule(o, ids, group):
    q = [o.data.vertices[i].co*5 for i in ids]; lo = V([min(p[k] for p in q) for k in range(3)]); hi = V([max(p[k] for p in q) for k in range(3)]); e = '.L' if lo.x+hi.x > 0 else '.R'; n = len(ids)
    if o is tail: return lambda p: near(p, ['Tail.%02d' % i for i in range(NT)], .16) if n > 100 else {'Tail.%02d' % (NT-1): 1.}
    if o is wings:
        d = (J['Wing tip'+e]-J['Wing'+e]).normalized(); w0, r0 = J['Wing tip'+e], E['Wing tip'+e]
        def wing(p):                                                    # arm and inner sail with the arm, the outer sail with the tip, soft along the middle rib
            v = p-w0; a = degrees(atan2(abs(v.x), -v.z)) if v.length > .02 else 0.; a = a if v.x*(1 if e == '.L' else -1) > 0 else -a; return two('Wing'+e, 'Wing tip'+e, smooth((a-2)/44)*smooth(v.length/.5))
        return wing
    if o is legs:
        if n > 500:
            def skirt(p): w = smooth((5.1-p.z)/1.5)*.6; l = smooth((p.x+.45)/.9); return {'Hips': 1-w, 'Thigh.L': w*l, 'Thigh.R': w*(1-l)}
            return skirt
        if group.startswith('Thigh'): return lambda p: across(p, 'Thigh'+e, 'Shin'+e, .22)
        if group.startswith('Shin'): return lambda p: two('Shin'+e, 'Foot'+e, smooth((.92-p.z)/.42))
        return lambda p: {'Foot'+e: 1.}
    if group.startswith('Arm'): return lambda p: {k: v for k, v in (across(p, 'Upper arm'+e, 'Forearm'+e, .20) if seg(p, J['Upper arm'+e], E['Upper arm'+e]) < seg(p, J['Hand'+e], E['Hand'+e]) else across(p, 'Forearm'+e, 'Hand'+e, .12)).items()}
    if group.startswith('Hand'):
        f, _ = PALM[e]
        if n == 58: return lambda p: {'Hand'+e: 1.}                     # thumb
        return lambda p: two('Hand'+e, 'Fingers'+e, smooth(((p-J['Hand'+e]).dot(f)-.27)/.14))
    if group == 'Chest':
        def trunk(p):
            h = smooth((p.z-8.62)/.45); c = smooth((p.z-6.1)/.9); return {'Head': h, 'Chest': (1-h)*c, 'Hips': (1-h)*(1-c)}
        return trunk
    if hi.z < 52 and abs(lo.x+hi.x) > 8 and lo.z > 47.5 and max(abs(lo.x), abs(hi.x)) > 7: return lambda p: {'Ear'+e: 1.}
    if hi.y < -2.2 and lo.z > 47.9 and hi.z < 50.1 and abs(lo.x+hi.x) > 1.5:
        (LASH if n == 97 else EYE)[e].append(ids); return lambda p: {'Head': 1.}
    if n in (142, 101, 82, 47) and hi.z > 51 and lo.z < 46:                    # hanging locks: at the sides and in the back
        b = 'Lock'+e if max(abs(lo.x), abs(hi.x)) > 6 or hi.y < 1 else 'Hair'; return lambda p: two('Head', b, smooth((9.95-p.z)/1.3))
    return lambda p: {'Head': 1.}
for o in parts:
    names = {g.index: g.name for g in o.vertex_groups}; old = [names[v.groups[0].group] for v in o.data.vertices]; todo = []
    for ids in islands(o.data): r = rule(o, ids, old[ids[0]]); todo += [(i, r(o.data.vertices[i].co)) for i in ids]
    o.vertex_groups.clear(); gs = {}
    for i, w in todo:
        assert abs(sum(w.values())-1) < 1e-4
        for b, x in w.items():
            if x > .001: gs.setdefault(b, o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([i], x, 'REPLACE')
print('CHECK eye pieces', {e: (len(EYE[e]), len(LASH[e])) for e in EYE}); assert all(len(EYE[e]) == 8 and len(LASH[e]) == 1 for e in EYE)

# ---- blink ---------------------------------------------------------------------------------------------------------------
me = body.data; skin = set(islands(me)[0]); vs = [v.co*5 for v in me.vertices]; face = BVHTree.FromPolygons(vs, [tuple(f.vertices) for f in me.polygons if f.vertices[0] in skin])
def ys(x, z): return face.ray_cast(V((x, -20, z)), V((0, 1, 0)))[0].y
body.shape_key_add(name='Basis')
for s, e in sides:
    key = body.shape_key_add(name='Blink'+e, from_mix=False); key.value = 0.
    def lids_at(x): u = min(1., max(0., (abs(x)-.55)/2.42)); arch = max(.001, sin(pi*u))**.81; mid = 48.54+.71*u+.04*s; return mid-.78*arch, mid+(.78+.09*s)*arch     # model02's own lid curves
    for ids, lash in [(k, False) for k in EYE[e]]+[(k, True) for k in LASH[e]]:
        low_lash = not lash and len(ids) == 58
        for i in ids:
            p = vs[i]; lo, hi = lids_at(p.x); d = p.y-ys(p.x, p.z)
            if low_lash: continue
            shut = lo+.16*(hi-lo)
            z = p.z-(hi-shut) if lash else shut+(p.z-shut)*.05; q = V((p.x, ys(p.x, z)+(d-.03 if lash else -.03+.2*d), z)); key.data[i].co = q/5

# ---- rig -----------------------------------------------------------------------------------------------------------------
ad = bpy.data.armatures.new('Friday rig'); rig = bpy.data.objects.new('Friday rig', ad); sc.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
for n in order: b = ad.edit_bones.new(n); b.head = J[n]; b.tail = E[n]
for n in order:
    if up[n]: ad.edit_bones[n].parent = ad.edit_bones[up[n]]
bpy.ops.object.mode_set(mode='OBJECT')
for o in parts: o.parent = rig; m = o.modifiers.new('Rig', 'ARMATURE'); m.object = rig
for e in ('.L', '.R'):
    rig['Blink'+e] = 0.; d = me.shape_keys.key_blocks['Blink'+e].driver_add('value').driver; v = d.variables.new(); v.name = 'b'; v.type = 'SINGLE_PROP'; v.targets[0].id = rig; v.targets[0].data_path = '["Blink%s"]' % e; d.expression = 'b'

# ---- posing --------------------------------------------------------------------------------------------------------------
def pose(turns, root=M.Identity(4)):
    m = {}
    for n in order: m[n] = (m[up[n]] if up[n] else root)@T(J[n])@turns.get(n, M.Identity(4))@T(-J[n])
    return m
def aim(p, q, a, b): return T(a)@(q-p).rotation_difference(b-a).to_matrix().to_4x4()@T(-p)
def reach(m, side, hand, pole, turn, bend=0.):
    """arm to a point; the hand gets the rotation `turn`, the fingers bend by `bend` degrees"""
    a, b, c = (n+side for n in ('Upper arm', 'Forearm', 'Hand')); h = m['Chest']@J[a]; l1, l2 = (J[b]-J[a]).length, (J[c]-J[b]).length; d = hand-h; r = d.length
    far = r > l1+l2-.01                                                # deep in the pack the shoulder may be out of reach: nobody sees the upper arm there
    if far: r = l1+l2-.01
    d.normalize(); pole = (pole-d*pole.dot(d)).normalized(); x = (l1*l1-l2*l2+r*r)/(2*r); e = h+d*x+pole*sqrt(max(.0001, l1*l1-x*x))
    e = hand-d*(l2-.005) if far else e; m[a] = aim(J[a], J[b], h, e); m[b] = aim(J[b], J[c], e, hand); m[c] = T(hand)@turn@T(-J[c]); k = 'Fingers'+side; f, th = PALM[side]
    m[k] = m[c]@T(J[k])@M.Rotation(radians(bend), 4, f.cross(th).normalized())@T(-J[k])
def grip(side, fingers, thumb):
    """hand rotation from the directions of the fingers and the thumb"""
    f0, t0 = PALM[side]; f = V(fingers).normalized(); t = V(thumb); t = (t-f*t.dot(f)).normalized()
    A = M((f0, t0, f0.cross(t0))).transposed(); B = M((f, t, f.cross(t))).transposed(); return (B@A.transposed()).to_4x4()
def write(name, seq, blink, small=None):
    act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act; last = {}
    for t, m in enumerate(seq):
        for n in order:
            rest = rig.data.bones[n].matrix_local; b = rest.inverted()@(m[up[n]].inverted()@m[n] if up[n] else m[n])@rest; q = b.to_quaternion()
            if n in last: q.make_compatible(last[n])
            last[n] = q.copy(); p = rig.pose.bones[n]; p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = q; p.location = b.translation
            for path in ('location', 'rotation_quaternion'): p.keyframe_insert(data_path=path, frame=t+1)
            if n in ('Wing.L', 'Wing.R'): p.scale = (small(t) if small else 1.,)*3; p.keyframe_insert(data_path='scale', frame=t+1)      # folded wings are a little smaller, else they cut the flap
        for e, x in zip(('.L', '.R'), blink(t)): rig['Blink'+e] = float(x); rig.keyframe_insert(data_path='["Blink%s"]' % e, frame=t+1)
    print('CHECK', name, len(seq), flush=True)
def lids(marks, wink=None):
    def f(t):
        b = max([max(0., 1-max(0., abs(t-k-3)-.6)/2.6) for k in marks]+[0.]); w = smooth((t-wink)/4)*smooth((wink+24-t)/5) if wink else 0.
        return b, max(b, w)                                             # left, right eye
    return f

# ---- Fly -----------------------------------------------------------------------------------------------------------------
N = 48
def hover(t):
    """turns and place of the hovering clip at pass t"""
    a = tau*t/N; beat = 2*a; w = sin(beat); slow = sin(a)              # two wing beats per loop, slow sway
    turns = {'Hips': R(10+2*sin(beat+.6), 2.5*slow), 'Chest': R(-5-2*w, -2*slow, 3*slow), 'Head': R(-4+2.5*sin(beat+1.4), -3*slow, 5*sin(a+.6)), 'Hair': R(5+5*sin(beat-1.0), 0, -3*sin(a-.2))}
    for s, side in sides:
        turns['Wing'+side] = R(0, s*(15+11*w), s*(8+5*sin(beat+.3))); turns['Wing tip'+side] = R(0, s*(4+24*sin(beat-.95)), s*(-12-9*sin(beat-.8)))
        turns['Lock'+side] = R(3+3*sin(beat-.9), s*(-2-2*sin(beat-.6))); turns['Ear'+side] = R(0, s*(2*sin(beat-.7)), s*(4+4*sin(beat-.9)))
        turns['Upper arm'+side] = R(-6+5*sin(beat+.9), s*(-5-5*sin(beat+.4))); turns['Forearm'+side] = R(-12+4*sin(beat+.2), s*-8); turns['Hand'+side] = R(7*sin(beat-.4), s*-12)
        turns['Thigh'+side] = R((2 if s > 0 else 11)+3*sin(beat-.5+.7*s), s*-2); turns['Shin'+side] = R((16 if s > 0 else 34)+6*sin(beat-1.2+.6*s)); turns['Foot'+side] = R(30+6*sin(beat-1.8+.6*s))
    for i in range(NT): k = i/KT; turns['Tail.%02d' % i] = R((2*sin(beat-.5*k)-(3 if 4 <= k < 6 else 0))/KT, 2*sin(a-.55*k)/KT, 3*sin(a-.5*k)/KT)
    return turns, V((.18*slow, .10*sin(beat), .42*sin(beat+pi*.92)))
seq = []
for t in range(N+1): turns, at = hover(t); seq.append(pose(turns, T(at)))
write('Fly', seq, lids([20]))

# ---- Out -----------------------------------------------------------------------------------------------------------------
# She crawls out of the backpack (user 2026-12-22), in the space of her seat (SEAT): hands on the lip, pulls herself up, flat under the flap, one knee
# over the lip, pushes off at pass REL. From there the game carries her body point (hips + AWAY) to her place while the pose turns into pass 0 of Fly.
# Played backwards for the return: she backs in, feet first, the hands go last.
REL, OUTN = 62, 84; inv = SEAT.inverted(); seq = []; rim = {'.L': inv@V(RIM[0]), '.R': inv@V(RIM[1])}
def local(d): return (inv.to_3x3()@V(d)).normalized()
HY = [(0, 1.0), (14, .75), (28, .25), (40, -.70), (50, -1.9), (REL, -3.6)]; HZ = [(0, 3.3), (14, 5.0), (28, 7.3), (36, 9.0), (44, 9.9), (52, 10.3), (REL, 10.8)]; PITCH = [(0, 4), (14, 10), (28, 34), (40, 66), (50, 70), (REL, 46)]
hipat = lambda t: V((0, curve(t, HY), curve(t, HZ))); AWAY = hipat(REL)-J['Hips']
FLIGHT = 46.                                                           # as in godot/massan.gd: passes between the pack and her place beside Nigel
def carried(x, off):
    """how far the game has carried her from the pack (in her seat's space, Nigel standing); x = 0 at the pack, 1 at her place; the same curve as _update_flyer"""
    w = .55*x+.45*smooth(x); a = SEAT@(V((0, 0, HIPS))+off); sd, h = V((-1, 0, 0)), V((0, -1, 0)); g_ = V((0, 0, 20+HIPS*SCALE))+sd*15+h*4; b, c = a+sd*13-h*4+V((0, 0, 2)), g_+sd*6-h*7-V((0, 0, 3))
    return inv@(a*(1-w)**3+b*3*w*(1-w)**2+c*3*w*w*(1-w)+g_*w**3)-inv@a, w
coil = [V((.55*cos(k*.55), .75+.55*sin(k*.55), 2.6+.018*k)) for k in range(46)]      # the tail lies rolled up at the bottom and follows her along her own way
trail = coil+[hipat(t)+V((0, .35, -.75+.75*smooth((t-38)/16))) for t in range(OUTN+1) if t <= REL]+[hipat(REL)+V((0, .35, 0))+carried(k/FLIGHT, AWAY)[0] for k in range(1, OUTN-REL+1)]; far_ = [0.]
for p, q in zip(trail, trail[1:]): far_.append(far_[-1]+(q-p).length)
def on_trail(x):
    x = max(0., x); i = 0
    while i < len(far_)-2 and far_[i+1] < x: i += 1
    return trail[i].lerp(trail[i+1], min(1., (x-far_[i])/max(1e-6, far_[i+1]-far_[i])))
def follow(m, x, off=V((0, 0, 0)), yaw=0., centre=V((0, 0, 0))):
    """the tail lies on her own trail; off / yaw = where and how the game holds her at this pass"""
    Y = M.Rotation(yaw, 4, 'Z'); a = m['Hips']@J['Tail.00']; at_ = centre+Y@(a-centre)+off; cum = 0.
    for i in range(NT):
        n = 'Tail.%02d' % i; L = (E[n]-J[n]).length; cum += L; q = on_trail(x-cum); w = q-at_; w = w.normalized() if w.length > .05 else V((0, .3, -1)).normalized(); d = Y.inverted()@w; m[n] = aim(J[n], E[n], a, a+d*L); a = a+d*L; at_ = at_+w*L
def leg(m, side, ankle, pole, toes):
    """leg to a point: ankle (y, z), x beside her middle"""
    a, b, c = (n+side for n in ('Thigh', 'Shin', 'Foot')); h = m['Hips']@J[a]; l1, l2 = (J[b]-J[a]).length, (J[c]-J[b]).length; d = ankle-h; q = min(max(d.length, .35), l1+l2-.02); d.normalize(); pole = V(pole); pole = (pole-d*pole.dot(d)).normalized()
    x = (l1*l1-l2*l2+q*q)/(2*q); k = h+d*x+pole*sqrt(max(.0001, l1*l1-x*x)); e = h+d*q; m[a] = aim(J[a], J[b], h, k); m[b] = aim(J[b], J[c], k, e); m[c] = aim(J[c], E[c], e, e+V(toes).normalized())
def dirs(m, chain, ways):
    """turn a chain of bones so that each one points along its direction"""
    for n, w in zip(chain, ways):
        par = m[up[n]]; a = par@J[n]; m[n] = aim(J[n], E[n], a, a+V(w).normalized()*(E[n]-J[n]).length)
def sail(m, side, arm, tip, lift=0., roll=0.):
    """closed wing in her seat's space: wrist and tip point at (y, z) places, so that it slides through the opening; lift = folded upright beside her head; roll = sail rolled across her back"""
    s = 1 if side == '.L' else -1; a, b = 'Wing'+side, 'Wing tip'+side; j = m['Chest']@J[a]; la, lb = (E[a]-J[a]).length, (E[b]-J[b]).length
    d0 = (V((s*.55, *arm))-j).normalized(); d = d0*(1-lift)**2+V((s*1.0, .15, .25))*2.2*lift*(1-lift)+V((s*.42, .22, 1.)).normalized()*lift**2; d.normalize(); k = j+d*la
    e = (V((s*.45, *tip))-k).normalized(); e = e*(1-lift)**2+V((s*.35, .7, -.45))*2*lift*(1-lift)+V((s*.12, .30, -1.)).normalized()*lift**2; e = e.normalized().lerp(V((s*-.55, .75, .12)).normalized(), roll)
    dirs(m, [a, b], [d, e])
fold = {side: ((s*.08, .16, -1.), (s*.02, .16, -1.)) for s, side in sides}              # wings trail closed down her back and slip out behind her
hover0, at0 = hover(0); end = pose(hover0, T(AWAY+at0))
for t in range(OUTN+1):
    u = min(t, REL); c = lambda *k: curve(u, k); h = hipat(u); pitch = curve(u, PITCH); d = {n: M.Identity(4) for n in ()}
    m = pose({'Hips': R(pitch), 'Chest': R(c((0, 6), (28, 8), (44, -6), (REL, -14))), 'Head': R(-pitch*.72-c((0, 14), (28, 4), (REL, 0)), 0, c((0, 0), (30, 0), (44, 14), (REL, 0))), 'Hair': R(-14)}, T(h-J['Hips']))
    for s, side in sides:
        mix = lambda p, q, w: tuple(lerp(x, y, w) for x, y in zip(p, q)); late = 0 if side == '.L' else 8                                  # one foot after the other: up inside the mouth, over the lip, onto the side pocket
        fy = curve(u, [(0, .3), (24+late, .2), (33+late, -.35), (38+late, -1.45), (43+late, -2.1)]); fz = curve(u, [(0, 3.4), (12, 4.2), (24+late, 6.6), (33+late, 9.6), (38+late, 10.35), (43+late, 9.3)])
        leg(m, side, V((s*curve(u-late, [(0, .30), (32, .30), (44, .72)]), fy, fz)), (s*lerp(-.12, .05 if side == '.L' else .40, smooth((u-36-late)/8)), lerp(.05, -.95, smooth((u-31-late)/7)), lerp(1., .8, smooth((u-31)/7))-.6*smooth((u-39)/7) if side == '.L' else lerp(1., .05, smooth((u-33)/7))), (s*.1, -1, -.28))      # knees up beside her chest until the foot is over the lip
        if u < 34: dirs(m, ['Wing'+side, 'Wing tip'+side], [m['Chest'].to_3x3()@V(fold[side][0]), mix(tuple(m['Chest'].to_3x3()@V(fold[side][1])), (s*-.55, .75, .12), 1-smooth((u-12)/20))])      # and the sails rolled across her back while she is deep
        else:                                                           # they come out closed and level behind her, over the lip and under the flap
            q0 = [m['Chest'].to_3x3()@V(x) for x in fold[side]]; sail(m, side, (curve(u, [(34, 1.0), (44, .3), (52, -1.0)]), curve(u, [(34, 7.6), (44, 9.9), (52, 10.5)])), (curve(u, [(34, 1.4), (52, 1.1)]), curve(u, [(34, 4.5), (44, 7.4), (52, 9.4)])), 0.)
            if u < 42: ks = smooth((u-34)/8); dirs(m, ['Wing'+side, 'Wing tip'+side], [x.normalized().lerp((m[n]@E[n]-m[n]@J[n]).normalized(), ks) for x, n in zip(q0, ('Wing'+side, 'Wing tip'+side))])
        ear = 1-smooth((u-40)/16); m['Ear'+side] = m['Head']@T(J['Ear'+side])@R(0, 0, s*68*ear)@T(-J['Ear'+side]); m['Lock'+side] = m['Head']@T(J['Lock'+side])@R(16*ear)@T(-J['Lock'+side])
        first = 0 if side == '.R' else 5; e = rim[side]; out_ = smooth((u-first+4)/10); free = smooth((u-46)/13)                                       # hands: over the lip, hold, let go behind her
        hand = e+V((0, 1.5, -1.7))*(1-out_)+V((0, .3, .55))*sin(pi*min(1., out_))*(1-free); go = m['Chest']@(J['Upper arm'+side]+V((s*1.15, -.35, -1.15))); hold = grip(side, local((-1., 0, -.10)), V((-s, 0, 0))); loose = m['Chest'].to_quaternion()
        reach(m, side, hand.lerp(go, free), V((s*.5, 1.0, .5)), hold.to_quaternion().slerp(loose, free).to_matrix().to_4x4(), lerp(8, 74, out_)*(1-free))
    follow(m, far_[len(coil)+min(t, len(trail)-len(coil)-1)], carried((t-REL)/FLIGHT, AWAY)[0] if t > REL else V((0, 0, 0)))
    if t > REL-10:                                                      # everything opens: into the hovering pose
        w = smooth((t-REL+10)/(OUTN-REL+10)); loc = {}
        for n in order:
            pa, pb = (m[up[n]].inverted()@m[n], end[up[n]].inverted()@end[n]) if up[n] else (m[n], end[n]); wn = smooth((t-REL-6)/16) if n.startswith('Wing') else smooth((t-REL-8)/14) if n.startswith('Tail') else smooth((t-REL)/(OUTN-REL)) if n.startswith(('Hips', 'Thigh', 'Shin', 'Foot')) else w      # wings open only clear of the flap, the feet stand until she jumps
            if n == 'Tail.00': H = loc['Hips']; pa = H.inverted()@T(H@J[n])@m[n].to_quaternion().to_matrix().to_4x4()@T(-J[n])      # keeps its direction while she straightens up, else it tips down into the side pocket
            qa, qb = pa.to_quaternion(), pb.to_quaternion(); qa.make_compatible(qb); qq = qa.slerp(qb, wn).to_matrix().to_4x4(); a0 = pa@J[n]; b0 = pb@J[n]; loc[n] = T(a0.lerp(b0, wn))@qq@T(-J[n])
            if n.startswith('Tail'): loc[n] = loc[n]@T(J[n])@R((14 if n == 'Tail.00' else 2/KT)*sin(pi*wn))@T(-J[n])      # the tail swings up over the pocket
        for n in order: m[n] = m[up[n]]@loc[n] if up[n] else loc[n]
    seq.append(m)
write('Out', seq, lids([20])); print('CHECK Out: release', REL, 'end', OUTN, 'body point off', [round(x, 3) for x in AWAY], flush=True)

# ---- In ------------------------------------------------------------------------------------------------------------------
# Back into the backpack HEAD FIRST (user 2026-12-23: 'mehr Sinn machen, sie fliegt mit dem Kopf voraus rein und dann bleibt der Schwanz auch gleich
# heraushaengend'; before, she backed in feet first and had to turn round inside before the tail came out). In the space of SEAT_IN = her seat turned by
# half a circle: -y leads into the pack, +y outside. Passes 0 .. PRE: the game carries her while Fly turns into this pose; then hands on the lip, she looks
# into the hole, pushes herself in up to the belly, is stuck for a moment and kicks, slides in, the feet go last. The tail slides over the lip until it
# hangs exactly like the tail on the pack (TAIL_WAY in godot/massan.gd, read from there), so the game can swap the two without anybody seeing it.
# She is in after 92 passes, the last piece of the tail is pulled in behind her and settles (until DIVE).
import re
PRE, DIVE = 26, 108; INN = PRE+DIVE; out_in = SEAT_IN.inverted(); seq = []
def local_in(d): return (out_in.to_3x3()@V(d)).normalized()
IY = [(0, 7.2), (8, 5.3), (18, 3.75), (28, 2.7), (38, 1.75), (46, 1.1), (62, .95), (70, .1), (77, -.85), (84, -1.1), (92, -1.1)]
IZ = [(0, 10.3), (8, 10.0), (18, 9.9), (28, 9.95), (38, 9.9), (46, 9.7), (62, 9.65), (70, 9.75), (77, 9.2), (84, 6.5), (92, 3.6)]
IP = [(0, 80), (8, 88), (18, 98), (28, 112), (38, 128), (46, 143), (62, 146), (70, 162), (77, 176), (92, 182)]
inat = lambda g: V((0, curve(g, IY), curve(g, IZ))); HOME = inat(0)-J['Hips']; start = pose(hover0, T(HOME+at0))
rim_in = {'.L': out_in@V((-3.20, RIM[1][1], EDGE+.10)), '.R': out_in@V((-3.20, RIM[0][1], EDGE+.10))}
# the tail on the pack: the line it lies on, where its tip ends, how the arrow is turned
gd = (Path(__file__).resolve().parents[2]/'godot/massan.gd').read_text(); block = gd[gd.index('const TAIL_WAY'):]; block = block[:block.index(']')]
way_ = [V((float(x), -float(z), float(y))) for x, y, z in re.findall(r'Vector3\(([-\d.]+), ([-\d.]+), ([-\d.]+)\)', block)]; TWIST = float(re.search(r'const TAIL_TWIST := ([-\d.]+)', gd)[1]); assert len(way_) == 16
line_ = []
for i in range(15):
    p0, p1, p2, p3 = (way_[max(0, min(15, j))] for j in (i-1, i, i+1, i+2))
    line_ += [.5*(2*p1+(p2-p0)*u+(2*p0-5*p1+4*p2-p3)*u*u+(3*p1-p0-3*p2+p3)*u**3) for u in (k/16 for k in range(16))]
with bpy.data.libraries.load(str(src.parent.parent.parent/'nigel_study/idle01/Nigel.blend')) as (a_, b_): b_.objects = ['FridayTail']
pt = b_.objects[0]; pr = pt.parent.data if pt.parent else next(m.object for m in pt.modifiers if m.type == 'ARMATURE').data; pj = [pr.bones['Friday.%02d' % i].matrix_local.copy() for i in range(11)]; pp = [m.translation for m in pj]; pp.append(pp[10]+pj[10].to_3x3()@V((0, .70, 0)))
plen = [0.]
for p, q in zip(pp, pp[1:]): plen.append(plen[-1]+(q-p).length)
def cum(P):
    r = [0.]
    for p, q in zip(P, P[1:]): r.append(r[-1]+(q-p).length)
    return r
lc = cum(line_); zero = lc[7*16]-plen[3]                                # joint 3 lies on the lip
def on_line(P, c, s):
    i = min(len(P)-2, max(0, next((k for k, v in enumerate(c) if v > s), len(c))-1)); return P[i].lerp(P[i+1], (s-c[i])/max(1e-6, c[i+1]-c[i]))      # runs on straight beyond the end
turn_ = M.Identity(3).to_quaternion(); PK = [on_line(line_, lc, zero+s) for s in plen]
for i in range(11): w = (PK[i+1]-PK[i]).normalized(); turn_ = ((turn_@(pj[i].to_3x3()@V((0, 1, 0)))).rotation_difference(w)@turn_).normalized()
arrow_pack = [PK[10]+(M.Rotation(TWIST, 3, w)@turn_.to_matrix())@(pt.data.vertices[i].co-pp[10]) for i in sorted({i for f in pt.data.polygons if f.material_index == 1 for i in f.vertices})]
SPADE = 4.44/5; END = zero+plen[11]-SPADE*SCALE                         # her last bone ends where the arrow begins
outside = [out_in@p for p in line_[5*16:]]; oc = cum(outside); s_end = (END-lc[5*16])/SCALE; tan5 = (outside[1]-outside[0]).normalized(); LT = [(E['Tail.%02d' % i]-J['Tail.%02d' % i]).length for i in range(NT)]
s_lip = oc[2*16]; OUTSIDE = s_end-s_lip; ALL = sum(LT); PIECE = ALL/10      # the place on the lip; what hangs outside at the end; her whole tail
def dir_on(P, c, s): return (on_line(P, c, s+.03)-on_line(P, c, s-.03)).normalized()
def slid(g, root, up_, free_way, lift=0.):
    """joints of the tail over the lip, which is ONE FIXED POINT of it (before, it was turned joint by joint about its root and went through the leather).
    Outside: from the lip on, first as it stands in the air (free_way: distance from the root -> direction), then it sinks, the part at the lip first; it is
    laid from the TIP backwards, so that the end is exact. How much is outside shrinks until OUTSIDE: she pulls it in. Inside: a chain from the last joint
    outside to her hips; from the moment she is out of sight it only follows (true bone lengths, solved from both ends)."""
    n_out = curve(g, [(56, ALL-1.9), (70, ALL-2.2), (82, OUTSIDE+2.1), (94, OUTSIDE+.55), (DIVE-3, OUTSIDE)]); Q = [on_line(outside, oc, s_lip)]; u = 0.
    while u < n_out+.3:
        w = smooth((g-54-1.5*u)/27); a_, b_ = free_way(ALL-n_out+u), dir_on(outside, oc, s_lip+u+.03); sway = radians(7)*sin(g*.24-u*.5)*w*smooth(u/2)*smooth((DIVE-4-g)/20)
        d_ = Q_().slerp(a_.rotation_difference(b_), w)@a_; Q.append(Q[-1]+(M.Rotation(sway, 3, 'Y')@d_)*.06); u += .06
    P = outside[:2*16]+Q; c = cum(P); P = [p+V((0, 0, lift*exp(-((x-c[2*16])/.55)**2))) for p, x in zip(P, c)]; c = cum(P);      # lift: a little higher over the lip where two joints straddle it
    low = s_lip*(1-smooth((g-74)/12))-.05; s = c[2*16]+n_out; r = [on_line(P, c, s)]; i = NT-1
    while i > 0:                                                        # from joint i+1 back to joint i
        lo, hi = 0., s
        if (P[0]-r[-1]).length < LT[i]: break
        for _ in range(30):
            m_ = (lo+hi)/2; lo, hi = (m_, hi) if (on_line(P, c, m_)-r[-1]).length > LT[i] else (lo, m_)
        if hi < low: break
        s = hi; r.append(on_line(P, c, s)); i -= 1
    end_ = r[-1]; n_ = i+1; deep = smooth((g-74)/12); have = sum(LT[:n_])*.985; root = root.copy()
    if (root-end_).length > have: root = end_+(root-end_).normalized()*have
    b = root+up_*2.2*deep; d_ = end_+V((0, -.4, .15)).lerp(V((0, -.4, -2.4)), deep); X = [root*(1-t)**3+b*3*t*(1-t)**2+d_*3*t*t*(1-t)+end_*t**3 for t in (k/n_ for k in range(n_+1))]
    for _ in range(60):
        X[-1] = end_.copy()
        for k in range(n_-1, -1, -1): X[k] = X[k+1]+(X[k]-X[k+1]).normalized()*LT[k]
        X[0] = root.copy()
        for k in range(1, n_+1): X[k] = X[k-1]+(X[k]-X[k-1]).normalized()*LT[k-1]
    return X+r[-2::-1], (X[-1]-end_).length
Q_ = Q
def wall(P):
    """how far above the middle of the lip the tail goes over the edge of the opening (pack's rest space); below 0 it would go through the leather"""
    P = [SEAT_IN@p for p in P]; h = 9.
    for p, q in zip(P, P[1:]):
        for k in range(12):
            a_, b_ = p.lerp(q, k/12), p.lerp(q, (k+1)/12)
            if mouth(a_.x, a_.y)[0]*mouth(b_.x, b_.y)[0] <= 0: h = min(h, a_.z-lip_z(a_.x, a_.y))
    return h
def kick(g, starts): return max([0.]+[sin(pi*(g-a)/10)**2 for a in starts if a < g < a+10])
def aim_tail(m, pts, roll):
    for i in range(NT):
        n = 'Tail.%02d' % i; d = (pts[i+1]-pts[i]).normalized(); m[n] = T(pts[i])@M.Rotation(roll*smooth((i/KT-2)/7), 4, d)@T(-pts[i])@aim(J[n], E[n], pts[i], pts[i+1])
def dive(g, roll=0.):      # dive.miss = gap in the chain of the tail, dive.low = its lowest way over the lip
    h = inat(g); pitch = curve(g, IP); stuck = smooth((g-45)/5)*smooth((66-g)/6); wob = sin((g-46)*tau/11)*stuck
    m = pose({'Hips': R(pitch), 'Chest': R(curve(g, [(0, -8), (20, 0), (38, 10), (46, 6), (77, 8), (92, 26)])), 'Head': R(curve(g, [(0, -30), (6, -2), (12, 10), (24, 16), (46, 20), (62, 18), (92, 32)]), 0, 9*sin((g-8)*tau/20)*smooth((g-8)/4)*smooth((26-g)/6)), 'Hair': R(-10)},
             T(h+V((.10*wob, 0, 0)))@M.Rotation(radians(7*wob), 4, 'Z')@T(-J['Hips']))
    R3 = m['Hips'].to_3x3(); belly = R3@V((0, -1, 0))
    for s, side in sides:
        a = 'Thigh'+side; hip = m['Hips']@J[a]; k = kick(g, (44, 57) if s > 0 else (50, 62)); e = radians(curve(g, [(0, 3), (18, 1), (28, -4), (38, 2), (46, 8), (66, 14)])+34*k); r = curve(g, [(0, 4.4), (28, 4.3), (46, 4.25)])-1.1*k
        ankle = V((s*curve(g, [(42, .42), (54, .58)]), hip.y+r*cos(e), hip.z+r*sin(e))); far = V((s*curve(g, [(66, .58), (80, .52), (92, .34)]), curve(g, [(66, 4.7), (70, 3.9), (77, 3.0), (82, 2.1), (87, 1.0), (92, .5)]), curve(g, [(66, 11.0), (70, 11.1), (77, 10.95), (82, 10.65), (87, 8.9), (92, 6.6)])+(.35*sin((g-70)*.9)*s*smooth((g-70)/4)*smooth((86-g)/4))))
        ankle = ankle.lerp(far, smooth((g-62)/8)); leg(m, side, ankle, R3@V((s*.15, -1, 0)), (ankle-hip).normalized()*.9+belly*.45)
        dirs(m, ['Wing'+side, 'Wing tip'+side], [m['Chest'].to_3x3()@V((s*.12, .16, -1)), m['Chest'].to_3x3()@V((s*.03, .05, 1))])      # folded like a bat's: arm down the back, the sail back up along it
        ear = smooth((g-6)/14); m['Ear'+side] = m['Head']@T(J['Ear'+side])@R(0, 0, s*68*ear)@T(-J['Ear'+side]); m['Lock'+side] = m['Head']@T(J['Lock'+side])@R(12*ear)@T(-J['Lock'+side])
        late = 0 if side == '.R' else 3; grab = smooth((g-1-late)/8); free = smooth((g-36-late)/11); C3 = m['Chest'].to_3x3()
        ahead = m['Chest']@(J['Upper arm'+side]+V((-s*.05, -.45, 2.25))); hold = grip(side, local_in((1., 0, -.12)), V((-s, 0, 0))).to_quaternion(); reachq = grip(side, C3@V((0, -.1, 1.)), C3@V((-s, 0, 0))).to_quaternion()
        hand = ahead.lerp(rim_in[side], grab)+V((0, 0, .45))*sin(pi*grab)*(g < 12); hand = hand.lerp(ahead, free)+V((0, 0, .25))*sin(pi*free)
        reach(m, side, hand, V((s*.8, .5, .45)), reachq.slerp(hold, grab*(1-free)).to_matrix().to_4x4(), 52*grab*(1-free))
    root = m['Hips']@J['Tail.00']; free_ = [root]; P = root.copy()
    def free_way(v):                                                    # behind her in the air: level under the flap, then up in a curve, wagging, but not between her legs (v = distance from the root)
        k = v/PIECE; e = radians(4+46*smooth((k-1.2)/3)-62*smooth((k-5.5)/3.5)); y_ = radians((10+16*stuck)*sin(g*.30-k*.55))*(1-smooth((g-40)/10)*(1-smooth((v-3.8)/2.6))); return V((sin(y_)*cos(e), cos(e)*cos(y_), sin(e)))
    v = 0.
    for i in range(NT): P = P+free_way(v+LT[i]/2)*LT[i]; v += LT[i]; free_.append(P)
    P = free_
    if g > 44:                                                          # her hips are over the lip: from now on the tail lies on it
        lift = 0.
        for _ in range(4):
            over, dive.miss = slid(max(g, 56), root, (R3@V((0, .5, -1))).normalized(), free_way, lift); h_ = wall(over)
            if h_ > .15: break
            lift += (.17-h_)/SCALE*1.3
        w = smooth((g-44)/14); P = [root.lerp(over[0], w)]
        for i in range(NT): a_, b_ = (free_[i+1]-free_[i]).normalized(), (over[i+1]-over[i]).normalized(); P.append(P[-1]+(Q().slerp(a_.rotation_difference(b_), w)@a_)*LT[i])
        if g > 60: h_ = wall(P); dive.each[g] = round(h_, 2); dive.low = min(dive.low, h_)
    aim_tail(m, P, roll*smooth((g-66)/20)); return m
td = tail.data; tube_ = {i for ids in islands(td) if len(ids) > 100 for i in ids}; mine = [i for i in range(len(td.vertices)) if i not in tube_]; assert len(mine) == len(arrow_pack), (len(mine), len(arrow_pack))
dive.low = 9.; dive.each = {}
def off(roll): m = SEAT_IN@dive(DIVE, roll)['Tail.%02d' % (NT-1)]; return sum((m@td.vertices[i].co-p).length for i, p in zip(mine, arrow_pack))/len(mine)
ROLL = min((off(radians(a)), radians(a)) for a in range(-180, 180, 6))[1]; ROLL = min((off(ROLL+radians(a*.5)), ROLL+radians(a*.5)) for a in range(-14, 15))[1]
print('CHECK tail: arrow beside the one on the pack by', round(off(ROLL), 3), 'units, turned', round(degrees(ROLL)), 'tip misses by', round(dive.miss, 4), flush=True); assert off(ROLL) < .12 and abs(dive.miss) < .05
for o in [pt.parent, pt]:
    if o: bpy.data.objects.remove(o)
for a in [a for a in bpy.data.actions if a.name not in ('Fly', 'Out')]: bpy.data.actions.remove(a)      # nothing of Nigel stays in her file
for t in range(INN+1):
    m = dive(max(0, t-PRE), ROLL)
    if t < PRE+8:
        loc = {}
        for n in order:
            pa, pb = (start[up[n]].inverted()@start[n], m[up[n]].inverted()@m[n]) if up[n] else (start[n], m[n]); wn = smooth((t-3)/(PRE-3)) if n.startswith('Wing') else smooth(t/22) if n.startswith('Tail') else smooth(t/PRE)      # she beats her wings until just before the pack
            qa, qb = pa.to_quaternion(), pb.to_quaternion(); qa.make_compatible(qb); qq = qa.slerp(qb, wn).to_matrix().to_4x4(); loc[n] = T((pa@J[n]).lerp(pb@J[n], wn))@qq@T(-J[n])
        for n in order: m[n] = m[up[n]]@loc[n] if up[n] else loc[n]
    seq.append(m)
print('CHECK tail over the lip: lowest', round(dive.low, 3), 'units above its middle', dive.each, flush=True); assert dive.low > .10      # leather .10 thick, tail .13
write('In', seq, lids([PRE+14]), lambda t: 1-.42*smooth((t-4)/(PRE-4))); print('CHECK In: carried', PRE, 'end', INN, 'body point off', [round(x, 3) for x in HOME], flush=True)

# ---- Peek ----------------------------------------------------------------------------------------------------------------
# Like a child at a railing (user 2026-12-22): both hands hook over the edge first, then she pulls herself up, eyes, slip, chin on the edge.
LEAN = -20.     # chest against the head: + = shoulders in front, - = shoulders behind
inv = SEAT.inverted(); seq = []; rim = {'.L': inv@V(RIM[0]), '.R': inv@V(RIM[1])}
def local(d): return (inv.to_3x3()@V(d)).normalized()
for t in range(LENGTH+1):
    c = lambda *k: curve(t, k)
    # height of the head: 0 = chin on the edge, -.75 = only the eyes, -2.6 = gone
    up_ = c((EYES-12, -2.6), (EYES+4, -.98), (EYES+9, -.64), (EYES+14, -.72), (SLIP, -.69), (SLIP+7, -1.40), (SLIP+12, -1.31), (CHIN, -.10), (CHIN+6, .02), (CHIN+14, -.04), (CHIN+50, -.10), (NOTICE+10, -.10), (NOTICE+24, -.17), (WINK+30, -.18), (TURNBACK+20, -.10), (OUT-14, -.06), (OUT-7, -.04), (OUT+3, -1.12), (OUT+11, -2.6))
    fwd = c((EYES-10, 1.0), (EYES+2, .62), (CHIN-6, .58), (CHIN+5, .22), (NOTICE+6, .24), (NOTICE+24, .40), (TURNBACK, .40), (TURNBACK+20, .24), (OUT-6, .20), (OUT+2, .6), (OUT+10, 1.0))                                              # towards / over the edge
    strain = smooth((t-EYES+6)/8)*smooth((CHIN+8-t)/10); wob = .022*sin(t*1.05)*strain; sway = sin(t*tau/96)
    look = c((EYES+8, 0), (EYES+20, -30), (EYES+30, 28), (SLIP, 10), (CHIN+8, 0), (CHIN+22, -34), (CHIN+40, -30), (CHIN+58, 20), (NOTICE+8, 14), (NOTICE+26, 36), (TURNBACK+4, 36), (TURNBACK+20, 10), (OUT-10, 0))   # + = towards Nigel's face
    nod = c((EYES, -8), (SLIP, -4), (CHIN+2, -14), (CHIN+14, 5), (NOTICE+8, 4), (NOTICE+26, -5), (WINK+20, -6), (TURNBACK+18, 3), (OUT-7, -10), (OUT+4, 8)); tilt = c((CHIN+10, 0), (CHIN+30, -6), (CHIN+58, 2), (NOTICE+12, 0), (WINK, 3), (WINK+26, 5), (TURNBACK+12, 0))
    ear = c((NOTICE+14, 1.), (NOTICE+24, .82), (TURNBACK, .82), (TURNBACK+12, 1.))                                                   # ears against the hair in the pack, up a little when Nigel looks
    tuck = .85*smooth((-up_-1.0)/1.0)                                  # deep in the pack she crouches: the hips come up under the chest, else they stick out of the bottom
    turns = {'Hips': T((0, 0, tuck))@R(8), 'Chest': T((0, 0, -tuck))@R(6, 0, look*.10), 'Head': R(-12+nod+1.2*sway, tilt+.65*wob*50, look*.90), 'Hair': R(-20, 0, -look*.75)}
    for s, side in sides: k = 1.1 if side == '.R' else ear; turns['Ear'+side] = R(0, 0, s*68*k)@R(0, s*-6*k)      # the right one stays back, the flap is there
    for s, side in sides: turns['Lock'+side] = R(34 if s > 0 else 46-.72*max(0, look), s*(6 if s > 0 else 16+.45*max(0, look)))      # the side locks fall into the bag, not through the lip
    # she leans back into the pack from the neck down, the head stays where the marks want it
    side_ = .05*smooth((t-CHIN-30)/20)*smooth((OUT-t)/16); root = V((wob-side_, fwd, up_+.03*sway)); want = pose(turns, T(root))['Head']; low = dict(turns); low['Hips'] = T((0, 0, tuck))@R(8-LEAN); low['Chest'] = T((0, 0, -tuck))@R(6-LEAN*.4, 0, look*.10)
    m = pose(low, T(root)); gap = want@J['Head']-m['Head']@J['Head']; low['Head'] = (m['Chest'].to_3x3().inverted()@want.to_3x3()).to_4x4(); m = pose(low, T(root+gap))
    for s, side in sides:
        first = IN+4 if side == '.R' else HAND2; go = OUT+13 if side == '.L' else OUT+17; e = rim[side]
        out_ = smooth((t-first)/9)*smooth((go-t)/6); pat = .14*abs(sin((t-first-8)*.42))*smooth((t-first-7)/3)*smooth((first+21-t)/4)       # comes up from inside, pats the edge, holds
        below = e+V((0, 1.43, -1.6)); over = e+V((0, .46, .59)); p = below.lerp(over, smooth(out_*2)).lerp(e, smooth(out_*2-1))+V((0, 0, pat))
        flat_ = local((-1., 0, -.10)); hang = grip(side, flat_, V((-s, 0, 0)))                                                               # palm down, thumbs towards each other
        bend = lerp(8, 82, smooth((out_-.72)/.28))-20*pat/.62
        wave = smooth((t-WINK+2)/8)*smooth((WINK+44-t)/8) if side == '.L' else 0.
        if wave: tip_ = sin((t-WINK)*.46); bend = lerp(bend, 34+32*tip_, wave); p = p+V((.03, .03, .26*wave)); hang = hang.to_quaternion().slerp(grip(side, V((s*.15, -.55, .85)), V((-s, 0, 0))).to_quaternion(), wave).to_matrix().to_4x4()   # waves with the fingers, wrist on the edge
        reach(m, side, p, V((s*.35, 1.1, -.5)), hang, bend)      # elbows behind the edge
    seq.append(m)
write('Peek', seq, lids([EYES+16, SLIP+6, CHIN+26, CHIN+62, NOTICE+20, TURNBACK+10], WINK+2))

for o in parts:                                                        # nothing of model02 has moved
    assert len(o.data.vertices) == len(REST[o.name]) and max((v.co-p).length for v, p in zip(o.data.vertices, REST[o.name])) == 0., o.name
print('CHECK rest shape equals model02', sum(map(len, REST.values())), 'points')
sc.render.fps = 60; bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = rig
for o in [rig, *parts]: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'Friday.glb'), export_format='GLB', use_selection=True, export_animations=True, export_frame_range=False, export_force_sampling=True, export_anim_slide_to_zero=True, export_vertex_color='NONE', export_image_format='AUTO')
sc.frame_end = 48; bpy.ops.wm.save_as_mainfile(filepath=str(out/'Friday.blend'), compress=True); print('DONE', out, flush=True)
