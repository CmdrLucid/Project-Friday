"""Friday with bones, blink and clips (user 2026-12-22: 'am Friday-Modell von Codex nichts mehr aendern, nur die Bewegungen und das Blinzeln
ergaenzen'). Open friday/model02/Friday.blend in Blender 5.2; writes friday/anim02/ (Friday.blend, Friday.glb). The rest shape, the colours and the
pictures of model02 stay exactly as they are (checked at the end).
  Fly   48 passes, loop, hovering.
  Out   84 passes, crawls out of the backpack and pushes off.
  In    96 passes, feet first back into the backpack.
  Peek  480 passes, runs in step with Nigel's Idle (../nigel/idle01.py), marks and seat in peek_times.py.
Shape keys Blink.L / Blink.R: the eye patches lie ON the skin, so a blink pushes them and the upper lash down to the lower lid, the skin behind is the
closed lid. model02 is built from separate pieces (islands), every piece gets its bone by what it is. Lengths in fifths of a unit are model02's own."""
from math import *
from pathlib import Path
import sys
import bpy
from mathutils import Matrix as M, Vector as V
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
line = [P5(*p) for p in ((0, 1.72, 26.67), (-3.64, 4, 23.26), (-8.57, 3.46, 19.51), (-11.64, 1.31, 15.16), (-10.2, -2.86, 12.34), (-6.51, -4.71, 12.1), (1, -5.17, 14.22), (8.2, -3.95, 15), (13.28, -2.31, 13.43), (13.94, -2.43, 10.36), (11.81, -3.02, 7.26))]; NT = 10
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
def write(name, seq, blink):
    act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act; last = {}
    for t, m in enumerate(seq):
        for n in order:
            rest = rig.data.bones[n].matrix_local; b = rest.inverted()@(m[up[n]].inverted()@m[n] if up[n] else m[n])@rest; q = b.to_quaternion()
            if n in last: q.make_compatible(last[n])
            last[n] = q.copy(); p = rig.pose.bones[n]; p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = q; p.location = b.translation
            for path in ('location', 'rotation_quaternion'): p.keyframe_insert(data_path=path, frame=t+1)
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
    for i in range(NT): turns['Tail.%02d' % i] = R(2*sin(beat-.5*i)-(3 if i in (4, 5) else 0), 2*sin(a-.55*i), 3*sin(a-.5*i))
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
            if n.startswith('Tail'): loc[n] = loc[n]@T(J[n])@R((14 if n == 'Tail.00' else 2)*sin(pi*wn))@T(-J[n])      # the tail swings up over the pocket
        for n in order: m[n] = m[up[n]]@loc[n] if up[n] else loc[n]
    seq.append(m)
write('Out', seq, lids([20])); print('CHECK Out: release', REL, 'end', OUTN, 'body point off', [round(x, 3) for x in AWAY], flush=True)

# ---- In ------------------------------------------------------------------------------------------------------------------
# Back into the backpack, her own movement (user 2026-12-22: 'sollte sie mit den Fuessen besser die Oeffnung treffen'). Passes 0 .. PRE: the game carries her
# to the pack while Fly turns into this pose: wings closed, feet stretched back. Then in her seat's space: feet over the lip into the opening, she slides
# in backwards, hands on the lip, they go last.
PRE, INN = 26, 96; IY = [(0, -4.6), (10, -4.0), (24, -2.6), (34, -1.2), (44, .35), (52, 1.05), (60, 1.2), (70, 1.0)]; IZ = [(0, 11.2), (10, 11.0), (24, 10.4), (34, 9.6), (44, 7.5), (52, 5.7), (60, 4.3), (70, 3.2)]; IP = [(0, 52), (10, 64), (24, 72), (34, 66), (44, 46), (52, 23), (60, 9), (70, 4)]
inat = lambda g: V((0, curve(g, IY), curve(g, IZ))); HOME = inat(0)-J['Hips']; seq = []
trail = coil+[inat(g)+V((0, .35, -.05-.70*smooth((g-24)/14))) for g in range(70, -1, -1)]+[inat(0)+V((0, .35, -.05))+carried(k/FLIGHT, HOME)[0] for k in range(1, PRE+1)]; far_ = [0.]
for p, q in zip(trail, trail[1:]): far_.append(far_[-1]+(q-p).length)
start = pose(hover0, T(HOME+at0))
for t in range(INN+1):
    g = max(0, t-PRE); h = inat(g); pitch = curve(g, IP); m = pose({'Hips': R(pitch), 'Chest': R(curve(g, [(0, -10), (24, -8), (44, 6), (70, 6)])), 'Head': R(-pitch*curve(g, [(0, .70), (24, .66), (40, .42), (56, .45), (70, .7)])-curve(g, [(0, 0), (52, 0), (70, 14)])), 'Hair': R(-14)}, T(h-J['Hips']))
    for s, side in sides:
        late = 0 if side == '.L' else 3
        fy = curve(g+late*.4, [(0, -.1), (10, .5), (24, 1.45), (34, 1.3), (44, .95), (56, .7), (70, .9)]); fz = curve(g+late*.4, [(0, 10.45), (10, 10.05), (24, 8.8), (34, 6.2), (44, 3.9), (56, 3.0), (70, 2.9)])      # legs stay stretched: straight over the lip, never bent into the side pocket
        up1 = smooth((g-42)/10); leg(m, side, V((s*.36, fy, fz)), (s*.35, lerp(-.25, -.9, up1), lerp(-1., .55, up1)), (s*.05, lerp(.85, -.6, up1), -.55))
        sail(m, side, (curve(g, [(0, -1.3), (24, -.8), (34, .5), (44, 1.1), (60, .9)]), curve(g, [(0, 10.6), (24, 10.45), (34, 9.8), (44, 8.0), (54, 4.6), (64, 2.6)])), (curve(g, [(0, 1.1), (24, 1.5), (70, 1.3)]), curve(g, [(0, 9.85), (14, 9.6), (24, 8.8), (34, 6.6), (44, 4.0), (70, 2.4)])), 0., smooth((g-42)/18))
        ear = smooth((g-10)/16); m['Ear'+side] = m['Head']@T(J['Ear'+side])@R(0, 0, s*68*ear)@T(-J['Ear'+side]); m['Lock'+side] = m['Head']@T(J['Lock'+side])@R(16*ear)@T(-J['Lock'+side])
        e = rim[side]; grab = smooth((g-16-late)/11); slip = smooth((g-58-late)/8); go = m['Chest']@(J['Upper arm'+side]+V((s*1.0, -.75, -1.15)))
        hand = go.lerp(e+V((0, .3, .55))*sin(pi*grab), grab)+V((0, 1.5, -1.7))*slip; hold = grip(side, local((-1., 0, -.10)), V((-s, 0, 0)))
        reach(m, side, hand, V((s*.5, 1.0, .5)), m['Chest'].to_quaternion().slerp(hold.to_quaternion(), grab).to_matrix().to_4x4(), 74*grab*(1-slip))
    D, w_ = carried((PRE-t)/FLIGHT, HOME) if t < PRE else (V((0, 0, 0)), 0.); follow(m, far_[len(coil)+70-min(g, 70)+max(0, PRE-t)], D, radians(131.5)*smooth(w_/.6), V((0, 0, HIPS))+HOME)      # tail first: it slides in before she lands
    if t < PRE:
        loc = {}
        for n in order:
            pa, pb = (start[up[n]].inverted()@start[n], m[up[n]].inverted()@m[n]) if up[n] else (start[n], m[n]); wn = smooth(t/(PRE-6)) if n.startswith('Wing') else smooth(t/14) if n.startswith('Tail') else smooth((t-2)/(PRE-2))      # wings and tail are away before she touches the pack
           
            if n == 'Tail.00': H = loc['Hips']; pb = H.inverted()@T(H@J[n])@m[n].to_quaternion().to_matrix().to_4x4()@T(-J[n])
            qa, qb = pa.to_quaternion(), pb.to_quaternion(); qa.make_compatible(qb); qq = qa.slerp(qb, wn).to_matrix().to_4x4(); loc[n] = T((pa@J[n]).lerp(pb@J[n], wn))@qq@T(-J[n])
            if n.startswith('Tail'): loc[n] = loc[n]@T(J[n])@R((14 if n == 'Tail.00' else 2)*sin(pi*wn))@T(-J[n])
        for n in order: m[n] = m[up[n]]@loc[n] if up[n] else loc[n]
    seq.append(m)
write('In', seq, lids([60])); print('CHECK In: carried', PRE, 'end', INN, 'body point off', [round(x, 3) for x in HOME], flush=True)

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
