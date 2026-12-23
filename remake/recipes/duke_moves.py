"""The Duke of Mercator, thinned, rig and clips on the shapes of duke.py.
FIGHT CLIPS after his sprite frames (graphic $0C, type 112; animations 0 / 1 walk behind / front, 2 / 3 lunge + wind up, 4 / 5 jump, 6 / 7 fencing walk, 8 / 9 hit, 10 drawing the sword): Draw, Guard (loop), Guard_Walk
(loop, forwards), Attack (the blow lands at frame HIT_AT), Jump (feet tucked up; the height comes from the game), Hit.  SITTING (graphic $0D, type 158, one single frame): Sit (loop, breath, blink, a bobbing foot) on
recipes/duke_chair.py, same origin.  Everything is made of key poses (POSES) in his own units, solved by arm and leg chains frame by frame.
Peace: Stand (240 frames: breath + blink, his LEFT FIST ON THE HIP behind the rapier as in the official drawing, user 2026-12-23) and
Walk (Nigel's, lib/nigelwalk.py, 60 fps loop).  The left fist stays on the hip while he walks: a swinging arm would strike the cup of the rapier, and it suits him.  Blender 5.2, factory startup.
-- --preview = pictures (R_VIEWS=front,side,back,left,hand,face  R_STEP=n  R_STAND=0,57,.. = frames of Stand), -- --check = numbers only.
Writes duke/walk01/Duke.blend and the game file game/near/duke/Duke.glb."""
import os
import sys
from pathlib import Path
from math import sin, cos, sqrt, pi, tau, radians, degrees
import bpy
import numpy as np
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import duke as model
import old_man as om
from joints import check_arm, arm_angles, LIMITS
from nigelwalk import NigelWalk, align, joint, pivot, step
sculpt, pk = model.sculpt, model.pk

out = model.out/'walk01'
file = pk.base/'game/near/duke/Duke.glb'
out.mkdir(parents=True, exist_ok=True)
file.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

model.build()
k = model.HEIGHT/max(V(v).z for v in sculpt.mesh.coords)
man = om.finish('Duke', k)

# ---- fewer triangles where the surface is flat (colours sit in the texture coordinates); striped cloth keeps its rows
THIN = {'Hair': .30, 'Head': .55, 'Arm1': .60, 'Arm-1': .60, 'Rapier': .60, 'Sword': .50, 'Boot1': .70, 'Boot-1': .70}
bpy.context.view_layer.objects.active = man
before = sum(len(p.vertices)-2 for p in man.data.polygons)
for g, share in THIN.items():
    i = man.vertex_groups[g].index
    own = {v.index for v in man.data.vertices if v.groups and v.groups[0].group == i}
    total = sum(len(p.vertices)-2 for p in man.data.polygons)
    part = sum(len(p.vertices)-2 for p in man.data.polygons if p.vertices[0] in own)
    m = man.modifiers.new('Thin', 'DECIMATE')
    m.vertex_group, m.vertex_group_factor, m.use_collapse_triangulate = g, 1000, True
    m.ratio = 1-part*(1-share)/total
    bpy.ops.object.modifier_apply(modifier=m.name)
count = {}
for p in man.data.polygons:
    g = man.vertex_groups[man.data.vertices[p.vertices[0]].groups[0].group].name; count[g] = count.get(g, 0)+len(p.vertices)-2
print('triangles', before, '->', sum(count.values()), count, flush=True)

T = M.Translation
def rx(a): return M.Rotation(a, 4, 'X')
def ry(a): return M.Rotation(a, 4, 'Y')
def rz(a): return M.Rotation(a, 4, 'Z')
UP = model.LIFT
def P(x, y, z): return V((x, y, z+UP))*k                  # a point in the heights of duke.py's upper body

# ---- joints --------------------------------------------------------------------------------------------------
sides = {'.L': 1, '.R': -1}
hipc, waist, neck = P(0, .5, 10.2), P(0, .5, 12.6), P(0, .2, 20.2)
legs = {n: (V((1.74*s, .52, 16.3))*k, V((2.1*s, .06+.22*s, 9.9))*k, V((2.39*s, .45+.48*s, 3.7))*k) for n, s in sides.items()}
arm = {n: [P(*q) for q in model.ARMS[s]] for n, s in sides.items()}
root = P(4.35, -2.35, 11.7)                               # where the rapier hangs

data = bpy.data.armatures.new('Duke')
rig = bpy.data.objects.new('DukeRig', data)
sc.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')


def bone(name, a, b, parent=None):
    e = data.edit_bones.new(name)
    e.head, e.tail = a, b
    if parent:
        e.parent = data.edit_bones[parent]


bone('Hips', hipc, waist)
bone('Chest', waist, neck, 'Hips')
bone('Head', neck, neck+V((0, -1, 7))*k, 'Chest')
bone('Lids', neck+V((0, -3, 4))*k, neck+V((0, -4, 4))*k, 'Head')
bone('Rapier', root, root+V((2.4, 3, -9.2))*k, 'Hips')
bone('Sword', root+V((-.6, -.8, 2.4))*k, root+V((-1.2, -1.6, 4.8))*k, 'Hips')
for n, (H, K, A) in legs.items():
    bone('Thigh'+n, H, K, 'Hips'); bone('Shin'+n, K, A, 'Thigh'+n); bone('Foot'+n, A, A+V((0, -4, -2))*k, 'Shin'+n)
    S, E, W = arm[n]
    bone('Upper'+n, S, E, 'Chest'); bone('Fore'+n, E, W, 'Upper'+n); bone('Hand'+n, W, W+model.HANDS[sides[n]][0]*2.5*k, 'Fore'+n)
bpy.ops.object.mode_set(mode='OBJECT')


# ---- skin ----------------------------------------------------------------------------------------------------
def along(p, a, b):
    d = b-a
    return (p-a).dot(d)/d.length_squared


def skin(group, p):
    z = p.z/k; b = z-UP                                    # b = height in the numbers of the upper body
    if group in ('Lids', 'Head', 'Rapier', 'Sword'):
        return {group: 1}
    if group == 'Hair':
        return {'Head': 1}
    if group == 'Neck':
        w = step(19.2, 21.0, b)
        return {'Chest': 1-w, 'Head': w}
    if group == 'Coat':
        w = step(11.9, 15.5, b)
        if b < 11.95:                                      # the short skirt gives way to the thighs
            t = .80*min(1, max(0, (11.95-b)/3.6))**.8; side = step(-1.6, 1.6, p.x/k)
            return {'Hips': 1-t, 'Thigh.L': t*side, 'Thigh.R': t*(1-side)}
        return {'Chest': w, 'Hips': 1-w}
    if group in ('Belt', 'Pelvis'):
        return {'Hips': 1}
    n = '.R' if group.endswith('-1') else '.L'
    if group.startswith('Boot'):
        w = step(3.0, 5.0, z)
        return {'Foot'+n: 1-w, 'Shin'+n: w}
    if group.startswith('Trousers'):
        hip = step(14.6, 16.4, z); shin = 1-step(8.7, 11.1, z)
        return {'Hips': hip, 'Thigh'+n: (1-hip)*(1-shin), 'Shin'+n: (1-hip)*shin}
    S, E, W = arm[n]
    if group.startswith('Puff'):
        w = max(0, min(1, (along(p, S, E)+.55)/1.2))         # the ball turns only partly with the arm and stays round, the band fully
        return {'Chest': 1-w, 'Upper'+n: w}
    if group.startswith('Arm'):
        fore = step(-.13, .28, along(p, E, W)) if along(p, S, E) > .6 else 0
        hand = step(.86, 1.02, along(p, E, W))
        return {'Upper'+n: 1-fore, 'Fore'+n: fore*(1-hand), 'Hand'+n: fore*hand}
    raise KeyError(group)


old = {g.index: g.name for g in man.vertex_groups}
kind = [old[v.groups[0].group] for v in man.data.vertices]
weights = [skin(g, v.co) for g, v in zip(kind, man.data.vertices)]
man.vertex_groups.clear()
made = {b.name: man.vertex_groups.new(name=b.name) for b in data.bones}
for i, w in enumerate(weights):
    total = sum(w.values())
    for name, x in w.items():
        if x > .0005:
            made[name].add([i], x/total, 'REPLACE')
man.parent = rig
man.modifiers.new('Pose', 'ARMATURE').object = rig

# ---- motion --------------------------------------------------------------------------------------------------
soles = {n: [v.co-legs[n][2] for v, g in zip(man.data.vertices, kind) if g == 'Boot%d' % s and v.co.z < 1.2*k] for n, s in sides.items()}
w = NigelWalk(pk.base/'game/near/nigel_study/charm01/Nigel.glb', legs, soles, k)
CYCLE, rate = w.CYCLE, w.rate

# the fist on the hip, behind the cup of the rapier: wrist, pole of the elbow, knuckles, thumb
WRIST = P(*[float(q) for q in os.environ.get('D_WRIST', '6.35,1.3,12.1').split(',')])
POLE = V((1, .62, .1))
KNUCK = V((-.50, -.22, -.84)).normalized()
THUMB = V((.12, -1, .1))
THUMB = (THUMB-KNUCK*THUMB.dot(KNUCK)).normalized()


def frame(a, b):
    c = a.cross(b)
    return M((a, b, c)).transposed()


FREE = 20.                                                # turn of a free left forearm (joints.py: 0 = thumb up)


def fold(mat, n, sh, wr, pole, hand=None):
    """an arm from the shoulder to the wrist, elbow towards pole; hand = wanted turn of the hand (3 x 3), else it follows the forearm"""
    S, E, W = arm[n]
    reach = (E-S).length+(W-E).length-.05*k
    if (wr-sh).length > reach:
        print('   reach', n, 'short by %.2f' % (((wr-sh).length-reach)/k)); wr = sh+(wr-sh).normalized()*reach
    el = joint(sh, wr, (E-S).length, (W-E).length, pole)
    up = align(S, E, sh, el)
    fo = (up.to_3x3()@(W-E)).rotation_difference(wr-el).to_matrix()@up.to_3x3()
    loose = hand is None
    if loose:
        hand = fo
    axis = (wr-el).normalized()
    if n == '.L' and loose:                                # a free hand turns until the forearm is not wrung
        ch = mat['Chest'].to_3x3()@V((0, -1, 0)); kn, th = model.HANDS[1][:2]
        hand = min((M.Rotation(radians(v), 3, axis)@hand for v in range(-180, 180, 4)), key=lambda h: abs(arm_angles(1, sh, el, wr, h@kn, h@th, ch)['twist']-FREE))
    q = (hand@fo.transposed()).to_quaternion()
    roll = 2*np.arctan2(V((q.x, q.y, q.z)).dot(axis), q.w); roll = (roll+pi) % tau-pi
    fo = M.Rotation(roll*.5, 3, axis)@fo
    mat['Upper'+n] = up
    mat['Fore'+n] = T(el)@fo.to_4x4()@T(-E)
    mat['Hand'+n] = T(wr)@hand.to_4x4()@T(-W)


def hip_arm(mat, chest, hips):
    """left arm: the shoulder follows the chest, the fist stays where it rests on the hip"""
    n = '.L'; S, E, W = arm[n]
    sh, wr = chest@S, hips@WRIST
    r = hips.to_3x3()
    el = joint(sh, wr, (E-S).length, (W-E).length, r@POLE)
    up = align(S, E, sh, el)
    kn, th = model.HANDS[1][:2]
    hand = (r@frame(KNUCK, THUMB))@frame(kn, th).transposed()
    fo = (up.to_3x3()@(W-E)).rotation_difference(wr-el).to_matrix()@up.to_3x3()
    # half of the wrist's turn goes into the forearm, so that no skin is wrung
    q = (hand@fo.transposed()).to_quaternion(); axis = (wr-el).normalized()
    roll = 2*np.arctan2(V((q.x, q.y, q.z)).dot(axis), q.w); roll = (roll+pi) % tau-pi
    fo = M.Rotation(roll*.5, 3, axis)@fo
    mat['Upper'+n] = up
    mat['Fore'+n] = T(el)@fo.to_4x4()@T(-E)
    mat['Hand'+n] = T(wr)@hand.to_4x4()@T(-W)


REST = 240                                                # one quiet breath, 4 s
BLINKS = (58, 171, 184)


def lids(f):
    return max(max(0, min(1, (f-b+4)/3)) if f < b else 1-step(b+1, b+7, f) for b in BLINKS)


def breathe(f):
    mat = {b.name: M.Identity(4) for b in data.bones}
    t = (f % REST)/REST
    b = step(0, .4, t)-step(.42, 1, t)
    body = pivot(waist, rx(-.024*b))
    up = T(V((0, 0, .12*b))*k)@body
    head = T(up@neck-neck)@pivot(neck, rx(.010*sin(tau*t-.8)+.010*sin(.8))@rz(.014*sin(tau*t)))
    mat['Chest'], mat['Head'] = body, head
    mat['Lids'] = head@T(-pk.LID_OPEN*model.HEAD*k*lids(f % REST))
    S, E, W = arm['.R']
    mat['Upper.R'] = up@pivot(S, rx(.020*b))
    mat['Fore.R'] = mat['Hand.R'] = mat['Upper.R']@pivot(E, rx(.012*b))
    hip_arm(mat, up, M.Identity(4))
    return mat


def walking(f):
    m = w.moves[f % CYCLE]
    a = tau*(f-w.first)/CYCLE                             # 0 = the left foot is farthest in front
    hips = w.hips(f)
    body = T(hips@waist)@w.turned(m, 'Body')@T(-waist)
    head = T(body@neck)@w.turned(m, 'Head')@T(-neck)
    mat = {'Hips': hips, 'Chest': body, 'Head': head, 'Lids': head}
    mat['Rapier'] = mat['Sword'] = hips@pivot(root, rx(.05*sin(a-.6))@ry(.03*sin(2*a-.9)))      # hangs on its belt and follows late
    for n in sides:
        mat.update(w.leg(n, f, hips))
    hip_arm(mat, body, hips)
    n = '.R'; S, E, W = arm[n]
    u, v = w.arm(n, f, .16)
    sh = body@S; el = sh+u*(E-S).length; wr = el+v*(W-E).length
    q1 = body.to_3x3()
    up = (q1@(E-S)).rotation_difference(u).to_matrix()@q1
    fo = (up@(W-E)).rotation_difference(v).to_matrix()@up
    mat['Upper'+n] = T(sh)@up.to_4x4()@T(-S)
    mat['Fore'+n] = T(el)@fo.to_4x4()@T(-E)
    mat['Hand'+n] = mat['Fore'+n]@pivot(W, M.Rotation(radians(6)*sin(a+pi-.9), 4, model.HANDS[-1][1]))
    return mat


# ---- fight and chair: key poses ------------------------------------------------------------------------------
"""One pose, his own units, he looks along -y, his right side is -x:
hip = shift of the hips, hipr / chest / head = turns (x > 0 bends forwards, z > 0 turns to his left) of hips, chest on the hips, head (z and x against the chest);
fl, fr = (x, y, height of the sole, yaw, pitch) of the ankles; knee = where the knees point;
g = grip of the sword seen from the right shoulder, b = direction of the blade, p = where the right palm looks, rp = right elbow;  l = left wrist seen from the left shoulder, lp = left elbow, lk / lt = knuckles / thumb
sw = 0 in the scabbard, 1 in the hand;  sc = where the scabbard points (seen from the hips)"""
GRIP, D = P(*(model.RAPIER[0]-model.RAPIER[1]*2.5)), model.RAPIER[1]
KN, TH, PA = model.HANDS[-1]
AX = (KN*cos(radians(30))+TH*sin(radians(30))).normalized()          # how the grip lies in the closed fist
HOLD = arm['.R'][2]+(KN*1.55+PA*.62)*k                               # its middle
BASE = dict(hip=(0, 0, 0), hipr=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), fl=(2.39, .93, 0, 0, 0), fr=(-2.39, -.03, 0, 0, 0), knee=(0, -1, 0), g=(-2.2, -3.6, -8.0), b=(0, -1, -.2), p=(1, 0, -.1),
            rp=(-1, .8, -.3), l=(2.2, -1.2, -7.6), lp=(1, .8, -.2), lk=None, lt=None, sw=1, sc=tuple(model.RAPIER[1]))


def key(**q): return dict(BASE, **q)


GUARD = key(hip=(0, -.3, -2.0), hipr=(0, 0, .42), chest=(-.05, 0, .30), head=(.03, 0, -.66), fl=(3.0, 4.4, 0, .85, 0), fr=(-1.7, -4.6, 0, .05, 0), knee=(-.1, -1, 0), g=(-1.2, -6.0, -5.0), b=(.18, -.82, -.22), p=(1, .1, .0),
            rp=(-.75, .3, -.8), l=(3.4, 3.9, 3.2), lp=(.7, .7, -.55))
WIND = dict(GUARD, hip=(.2, 1.5, -1.9), hipr=(0, 0, .62), chest=(.10, 0, .38), head=(-.04, 0, -.92), g=(-3.0, -3.8, -4.7), b=(.32, -.70, -.55), p=(.85, -.45, .15), rp=(-1, .5, .35), l=(3.0, 3.2, 3.8), lp=(.8, .6, -.3))
LUNGE = dict(GUARD, hip=(-.1, -3.4, -3.7), hipr=(.08, 0, .55), chest=(.06, 0, .52), head=(-.10, 0, -1.02), fr=(-1.6, -10.2, 0, 0, 0), g=(.3, -10.2, -.7), b=(.0, -1, .10), p=(1, 0, -.05), rp=(-.5, .2, -1), l=(2.6, 7.2, 1.9), lp=(.6, .3, -.8))
AIR = dict(GUARD, hip=(0, 0, .2), hipr=(-.06, 0, .30), chest=(-.12, 0, .30), head=(.10, 0, -.55), fl=(2.6, 2.6, .6, .45, -.45), fr=(-2.2, -3.6, 5.0, 0, -.25), g=(-4.4, -2.8, -3.2), b=(.32, -.70, -.60), p=(.9, -.4, .1), rp=(-1, .5, .3), l=(3.7, 2.4, 3.9), lp=(.9, .5, -.2))
CROUCH = dict(GUARD, hip=(0, -.4, -4.0), hipr=(.12, 0, .36), chest=(.18, 0, .28), head=(-.24, 0, -.60), fl=(2.9, 2.6, 0, .6, 0), fr=(-2.0, -3.0, 0, 0, 0), g=(-1.8, -4.8, -5.2), b=(.2, -.8, -.25), l=(4.4, 2.0, .4), lp=(.6, .3, -1))
HURT = dict(GUARD, hip=(.3, 2.2, -1.5), hipr=(-.10, 0, .30), chest=(-.22, .06, .12), head=(-.34, .10, -.30), g=(-3.4, -4.2, -5.2), b=(.10, -.70, -.40), l=(4.6, -2.6, -4.6), lp=(.8, .9, -.1))


def mix(a, b, t):
    o = {}
    for q in a:
        x, y = a[q], b[q]
        if not isinstance(x, tuple) or not isinstance(y, tuple):
            o[q] = x if t < .5 else y
        else:
            o[q] = tuple(u+(v-u)*t for u, v in zip(x, y))
    return o


def turn3(q): return rz(q[2])@rx(q[0])@ry(q[1])


def right(q, sh, grip, b, phi, psi, alpha):
    """the three things a fencer is free to choose while grip and blade are given: phi = turn of the fist about the grip, psi = height of the elbow, alpha = how steep the grip lies in the fist (degrees)"""
    p = V(q['p']); p = (p-b*p.dot(b)).normalized(); p = M.Rotation(radians(phi), 3, b)@p
    ax = (KN*cos(radians(alpha))+TH*sin(radians(alpha))).normalized()
    hand = frame(b, p)@frame(ax, PA).transposed()
    S, E, W = arm['.R']; wr = grip-hand@(HOLD-W); d = wr-sh; far = (E-S).length+(W-E).length-.05*k
    if d.length > far:
        d = d.normalized()*far; wr = sh+d
    pole = V(q['rp']); e = d.normalized(); pole = M.Rotation(radians(psi), 3, e)@(pole-e*pole.dot(e))
    return hand, wr, joint(sh, wr, (E-S).length, (W-E).length, pole)


def cost(q, phi, psi, alpha):
    """how unnatural the right arm is: distance to the limits of lib/joints.py, a little for leaving the middle"""
    mid = (legs['.L'][0]+legs['.R'][0])/2
    hips = T(V(q['hip'])*k)@pivot(mid, turn3(q['hipr'])); chest = hips@pivot(waist, turn3(q['chest']))
    sh = chest@arm['.R'][0]; grip = V(q['gabs']) if q.get('gabs') else sh+V(q['g'])*k
    hand, wr, el = right(q, sh, grip, V(q['b']).normalized(), phi, psi, alpha)
    a = arm_angles(-1, sh, el, wr, hand@KN, hand@TH, chest.to_3x3()@V((0, -1, 0)))
    c = 0.
    for n, v in a.items():
        lo, hi = LIMITS[n]
        lo, hi = lo+4, hi-4
        c += max(0, lo-v, v-hi)**1.3
    c += .004*abs(a['twist'])+.010*abs(a['flex'])+.006*abs(a['side'])
    e = chest.inverted()@el                                # the elbow stays out of the ribs
    c += 14*max(0, 4.9-abs(e.x)/k)*(1 if abs(e.y)/k < 2.8 else .15)
    c += 30*max(0, (grip-hand@(HOLD-arm['.R'][2])-sh).length/k-((arm['.R'][1]-arm['.R'][0]).length+(arm['.R'][2]-arm['.R'][1]).length)/k+.05)
    return c


PHI, PSI, ALPHA = list(range(-180, 180, 15)), list(range(-90, 91, 15)), (18, 28, 40, 52, 64)
GRID = [(a, b, c) for a in range(len(PHI)) for b in range(len(PSI)) for c in range(len(ALPHA))]


def costs(q):
    return np.array([cost(q, PHI[a], PSI[b], ALPHA[c]) for a, b, c in GRID]).reshape(len(PHI), len(PSI), len(ALPHA))


def relax(name, poses, start=None, end=None):
    """cheapest smooth way through all frames (every third one is searched); start / end = given states; -> free values per frame"""
    at_ = sorted(set(list(range(0, len(poses), 3))+[len(poses)-1])); C = [costs(poses[f]) for f in at_]
    lock = lambda c, s_: np.where(np.arange(c.size).reshape(c.shape) == np.ravel_multi_index(s_, c.shape), c, 1e9)
    if start: C[0] = lock(C[0], start)
    if end: C[-1] = lock(C[-1], end)
    best = [C[0]]; back = []; idx = np.arange(C[0].size).reshape(C[0].shape)
    for c in C[1:]:
        low = np.full(c.shape, 1e12); src = np.zeros(c.shape, int)
        for da in (-2, -1, 0, 1, 2):
            for db in (-2, -1, 0, 1, 2):
                for dc in (-1, 0, 1):
                    m = np.roll(best[-1], da, 0); i = np.roll(idx, da, 0); m = np.roll(m, (db, dc), (1, 2)).copy(); i = np.roll(i, (db, dc), (1, 2))
                    if db > 0: m[:, :db] = 1e12
                    if db < 0: m[:, db:] = 1e12
                    if dc > 0: m[:, :, :dc] = 1e12
                    if dc < 0: m[:, :, dc:] = 1e12
                    m = m+.9*(da*da+db*db+dc*dc); w_ = m < low; low[w_] = m[w_]; src[w_] = i[w_]
        best.append(low+c); back.append(src)
    j = int(best[-1].argmin()); way = [j]
    for s_ in reversed(back): j = int(s_.flat[j]); way.append(j)
    way = [np.unravel_index(j, C[0].shape) for j in reversed(way)]
    print('relax %-10s cost worst %.1f mean %.1f' % (name, max(C[i][w_] for i, w_ in enumerate(way)), np.mean([C[i][w_] for i, w_ in enumerate(way)])), flush=True)
    v = np.array([(PHI[a], PSI[b], ALPHA[c]) for a, b, c in way], float); v[:, 0] = np.degrees(np.unwrap(np.radians(v[:, 0])))
    full = np.stack([np.interp(range(len(poses)), at_, v[:, i]) for i in range(3)], 1); a0, a1 = full[0].copy(), full[-1].copy()
    for _ in range(10):
        full[1:-1] = (full[:-2]+2*full[1:-1]+full[2:])/4
    return [tuple(x) for x in full]


def tilt(sc): return pivot(root, D.rotation_difference(V(sc)).to_matrix().to_4x4())


def solve(q):
    mat = {b.name: M.Identity(4) for b in data.bones}
    mid = (legs['.L'][0]+legs['.R'][0])/2
    hips = T(V(q['hip'])*k)@pivot(mid, turn3(q['hipr']))
    chest = hips@pivot(waist, turn3(q['chest']))
    head = T(chest@neck)@(chest.to_3x3()@turn3(q['head']).to_3x3()).to_4x4()@T(-neck)
    mat['Hips'], mat['Chest'], mat['Head'] = hips, chest, head
    mat['Lids'] = head@T(-pk.LID_OPEN*model.HEAD*k*q.get('lid', 0))
    for n, w_ in (('.L', 'fl'), ('.R', 'fr')):
        H, K, A = legs[n]; x, y, h, yaw, pitch = q[w_]
        r = (rz(yaw)@rx(pitch)).to_3x3()
        pos = V((x*k, y*k, h*k-min((r@v).z for v in soles[n]))); hip = hips@H; far = (K-H).length+(A-K).length-.03*k
        if (pos-hip).length > far:
            print('   leg', n, 'short by %.2f' % (((pos-hip).length-far)/k)); pos = hip+(pos-hip).normalized()*far
        toe = r@V((0, -1, 0)); kn = V(q['knee'])*.45+toe*.55+V(q.get('k'+n[1].lower(), (0, 0, 0)))
        knee = joint(hip, pos, (K-H).length, (A-K).length, kn)
        mat['Thigh'+n], mat['Shin'+n], mat['Foot'+n] = align(H, K, hip, knee), align(K, A, knee, pos), T(pos)@r.to_4x4()@T(-A)
    # right hand round the grip
    b = V(q['b']).normalized()
    sh = chest@arm['.R'][0]
    grip = V(q['gabs']) if q.get('gabs') else sh+V(q['g'])*k
    hand, wr, el = right(q, sh, grip, b, *q.get('free', (0, 0, 40)))
    fold(mat, '.R', sh, wr, el-(sh+wr)/2, hand)
    mat['Rapier'] = hips@tilt(q['sc'])
    if q['sw']:
        f0 = V((0, -1, 0)); f0 = (f0-D*f0.dot(D)).normalized(); f1 = hand@KN; f1 = (f1-b*f1.dot(b)).normalized()
        grip = mat['Hand.R']@HOLD
        mat['Sword'] = T(grip)@(frame(b, f1)@frame(D, f0).transposed()).to_4x4()@T(-GRIP)
    else:
        mat['Sword'] = mat['Rapier']
    if q.get('fist'):
        hip_arm(mat, chest, hips)
    else:
        S = chest@arm['.L'][0]; w_ = None
        if q['lk']:
            u, v = V(q['lk']).normalized(), V(q['lt']); v = (v-u*v.dot(u)).normalized(); w_ = frame(u, v)@frame(*model.HANDS[1][:2]).transposed()
        fold(mat, '.L', S, S+V(q['l'])*k, V(q['lp']), w_)
    return mat


def play(keys, f):
    """keys = [(frame, pose, easing)]: easing of the way TO this pose: 's' soft, 'i' slow then fast, 'o' fast then slow, 'l' even"""
    for (f0, a, _), (f1, b, e) in zip(keys, keys[1:]):
        if f <= f1:
            t = min(1, max(0, (f-f0)/(f1-f0))); t = {'s': t*t*(3-2*t), 'i': t*t, 'o': 1-(1-t)**2, 'l': t}[e]
            return mix(a, b, t)
    return keys[-1][1]


def guard_q(f, n=96):
    """en garde: light springing in the knees, the point of the blade circles a little"""
    a = tau*f/n; q = dict(GUARD); s_ = sin(2*a)
    q['hip'] = (0, -.3+.10*sin(a), -2.0-.22*(1-cos(2*a))/2); q['chest'] = (-.05-.02*s_, 0, .30); q['b'] = (.18+.06*sin(a), -.82, -.22+.05*cos(a)-.05); q['l'] = (3.4, 3.9+.12*sin(a), 3.2+.15*s_)
    return q


GW, GSTEP = 40, 5.0                                       # fencing step: the front foot goes ahead, the back foot follows, never crossing


def guard_walk_q(f):
    t = (f % GW)/GW; q = dict(GUARD)
    def foot_(t0, y):                                      # planted feet go back evenly with the ground, 14 frames in the air
        u = (t-t0) % 1; air = 14/GW
        if u < air: v = u/air; s_ = v*v*(3-2*v); return y+GSTEP*(.5-air)-(GSTEP*(1-air))*s_+0, 1.5*sin(pi*v)
        return y+GSTEP*(.5-air)-GSTEP*(1-air)+GSTEP*(u-air), 0
    yr, hr = foot_(0, -4.6); yl, hl = foot_(.42, 4.4)
    q['fr'] = (-1.7, yr, hr, .05, .22*sin(pi*min(1, t/.35)) if t < .35 else 0); q['fl'] = (3.0, yl, hl, .85, 0)
    a = tau*t; q['hip'] = (.10*sin(a), -.3+.25*sin(a+.6), -2.05+.22*sin(2*a+.5)); q['chest'] = (-.05, .02*sin(a), .30+.04*sin(a)); q['l'] = (3.4, 3.9+.2*sin(a), 3.2+.2*sin(2*a)); q['b'] = (.18, -.82, -.22+.05*sin(a))
    return q


HIT_AT = 17
ATTACK = [(0, GUARD, 's'), (11, WIND, 's'), (13, WIND, 'l'), (HIT_AT, LUNGE, 'i'), (25, dict(LUNGE, hip=(-.1, -3.6, -3.8)), 'o'), (44, GUARD, 's')]
JUMP = [(0, GUARD, 's'), (8, CROUCH, 's'), (13, dict(AIR, fl=(2.6, 3.4, 0, .45, -.75), fr=(-2.2, -2.6, 2.2, 0, -.3)), 'i'), (22, AIR, 'o'), (32, dict(AIR, fr=(-2.2, -4.4, 3.2, 0, -.05)), 's'), (39, CROUCH, 'i'), (54, GUARD, 's')]
HIT = [(0, GUARD, 's'), (5, HURT, 'o'), (10, dict(HURT, hip=(.3, 2.4, -1.7)), 's'), (28, GUARD, 's')]


DRAWN = 52


def draw():
    """his hand goes across to the hilt, the blade comes out along the scabbard, sweeps up and into the guard"""
    turn_ = dict(hip=(0, 0, -.5), hipr=(0, 0, .16), chest=(-.10, 0, .44), head=(.06, 0, -.50), b=tuple(D), fl=(2.6, 1.6, 0, .25, 0), fr=(-2.2, -.6, 0, 0, 0), rp=(-.9, -.45, .1), p=(1, .1, 0))
    at_hips = lambda q, v: tuple(T(V(q['hip'])*k)@pivot((legs['.L'][0]+legs['.R'][0])/2, turn3(q['hipr']))@v)
    sc = V((.52, .42, -.74)).normalized(); dirs = lambda q: tuple(turn3(q['hipr']).to_3x3()@sc)      # he tips the scabbard: the blade comes out to the side, not past his face
    grip_ = tilt(sc)@GRIP
    a = key(**turn_, sw=0); a['b'] = dirs(a); a['gabs'] = at_hips(a, grip_); a['sc'] = tuple(sc); a['fist'] = 1
    start = key(sw=0, g=(-2.0, -1.6, -9.6), b=(.30, -.60, -.74), p=(1, .1, 0), fist=1); start['gabs'] = tuple(arm['.R'][0]+V(start['g'])*k)
    held = dict(a, sw=1); out_ = dict(held, chest=(-.02, 0, .30), head=(.02, 0, -.40)); out_['gabs'] = at_hips(a, grip_-sc*8.4*k); out_['rp'] = (-1, -.2, .35); out_['fist'] = 0; out_['l'] = (3.4, -2.4, -6.2)
    g_ = dict(GUARD); q = T(V(g_['hip'])*k)@pivot((legs['.L'][0]+legs['.R'][0])/2, turn3(g_['hipr'])); sh = q@pivot(waist, turn3(g_['chest']))@arm['.R'][0]; g_['gabs'] = tuple(sh+V(g_['g'])*k); g_['fist'] = 0
    way = mix(start, a, .5); way['gabs'] = tuple(P(-1.6, -7.4, 13.4)); way['b'] = (.30, -.62, -.55); way['sw'] = 0; way['sc'] = tuple((D+sc)/2)
    return [(0, start, 's'), (8, way, 'i'), (16, a, 'o'), (18, held, 'l'), (28, dict(out_, gabs=tuple(out_['gabs'])), 'i'), (34, dict(out_, b=(.50, -.55, -.45), gabs=tuple(V(out_['gabs'])+V((-1.2, -1.2, -1.0))*k)), 'l'), (DRAWN, g_, 's')]


def draw_q(keys, f): return play([(a, {x: y for x, y in b.items() if x != 'fist'}, c) for a, b, c in keys], f)


def mixed(q, f):
    """the left fist leaves the hip softly: both arm poses are solved and blended"""
    m = solve(q)
    if f <= 18:
        m = solve(dict(q, fist=1))
    elif f < 28:
        h = {}; hips = m['Hips']; hip_arm(h, m['Chest'], hips); t = step(18, 28, f)
        S, E, W = arm['.L']; w0 = h['Hand.L']@W; w1 = m['Hand.L']@W
        p0 = h['Fore.L']@E-(m['Chest']@S+w0)/2; p1 = m['Fore.L']@E-(m['Chest']@S+w1)/2
        r = h['Hand.L'].to_quaternion().slerp(m['Hand.L'].to_quaternion(), t).to_matrix(); fold(m, '.L', m['Chest']@S, w0.lerp(w1, t), p0.lerp(p1, t), r)
    return m


SEAT = 9.6                                                # height of the seat, shared with duke_chair.py


def sit_q(f):
    """in his chair as drawn: leaning back into the corner, left elbow on the arm, cheek on the fist, right leg thrown over the left one, right hand on the other arm"""
    t = (f % REST)/REST; b = step(0, .4, t)-step(.42, 1, t); bob = sin(tau*3*t)*.10
    q = key(sw=0, hip=(.2, .5, SEAT+2.0-16.3), hipr=(-.20, 0, 0), chest=(-.03-.02*b, .10, -.06), head=(.12+.01*sin(tau*t), .13, .10), fl=(2.0, -5.2, 0, .12, 0), fr=(2.8, -7.7, 7.8+.4*bob, .35, .25+bob), knee=(0, -1, .6),
            g=(-2.6, -5.3, -4.9+.1*b), b=(.62, -.55, .1), p=(.15, .1, -1), rp=(-1, .5, -.3), l=(1.25, -3.35, .95+.08*b), lp=(.55, .1, -1), lk=(-.45, .10, .88), lt=(.1, 1, .2), lid=lids(f))
    q['kr'] = (.2, -.2, 1.2)
    return q


def sit(q):
    m = solve(q)
    m['Rapier'] = m['Sword'] = m['Hips']@pivot(root, (m['Hips'].to_3x3().transposed()@D.rotation_difference(V((.30, .88, -.36)).normalized()).to_matrix()).to_4x4())      # the scabbard goes out between arm and back of the chair
    return m


if True:                                                  # where the chair has to carry him (duke_chair.py)
    m_ = sit(dict(sit_q(0), free=(0, 0, 40)))
    print('SIT k %.4f' % k, {n: tuple(round(x/k, 2) for x in q) for n, q in dict(elbowL=m_['Fore.L']@arm['.L'][1], wristL=m_['Hand.L']@arm['.L'][2], elbowR=m_['Fore.R']@arm['.R'][1], wristR=m_['Hand.R']@arm['.R'][2],
          shoulderL=m_['Chest']@arm['.L'][0], neck=m_['Chest']@neck, kneeL=m_['Shin.L']@legs['.L'][1], kneeR=m_['Shin.R']@legs['.R'][1], hip=m_['Hips']@hipc).items()})
DRAW = draw()
START = np.unravel_index(int(costs(GUARD).argmin()), (len(PHI), len(PSI), len(ALPHA)))       # how he holds the rapier en garde; every fight clip begins and ends so


def clip(name, q, count, start=START, end=START, how=solve):
    poses = [q(f) for f in range(count+1)]
    for p, v in zip(poses, relax(name, poses, start, end)): p['free'] = v
    return lambda f: how(poses[f])


def sit_clip():
    s_ = np.unravel_index(int(costs(sit_q(0)).argmin()), (len(PHI), len(PSI), len(ALPHA))); v = (PHI[s_[0]], PSI[s_[1]], ALPHA[s_[2]]); print('sit: cost %.1f' % cost(sit_q(0), *v))
    return lambda f: sit(dict(sit_q(f), free=v))


REACH = clip('Draw', lambda f: draw_q(DRAW, f), DRAWN, None, START, lambda q: q)
CLIPS = (('Stand', REST, breathe), ('Walk', CYCLE, walking), ('Draw', DRAWN, lambda f: mixed(REACH(f), f)), ('Guard', 96, clip('Guard', guard_q, 96)), ('Guard_Walk', GW, clip('Guard_Walk', guard_walk_q, GW)), ('Attack', 44, clip('Attack', lambda f: play(ATTACK, f), 44)),
         ('Jump', 54, clip('Jump', lambda f: play(JUMP, f), 54)), ('Hit', 28, clip('Hit', lambda f: play(HIT, f), 28)), ('Sit', REST, sit_clip()))
LENGTH = {n: c for n, c, _ in CLIPS}
sc.render.fps = 60; sc.frame_start = 1; sc.frame_end = CYCLE
clips = {}
for name, count, pose in CLIPS:
    print('clip', name, count, flush=True)
    if rig.animation_data:
        rig.animation_data.action = None
    for f in range(count+1):
        m = pose(f)
        for pb in rig.pose.bones:
            rest = pb.bone.matrix_local
            rel = m[pb.name] if not pb.parent else m[pb.parent.name].inverted()@m[pb.name]
            local = rest.inverted()@rel@rest
            q = local.to_quaternion()
            pb.rotation_mode = 'QUATERNION'
            if f:
                q.make_compatible(pb.rotation_quaternion)
            pb.rotation_quaternion = q; pb.location = local.to_translation()
            for prop in ('location', 'rotation_quaternion'):
                pb.keyframe_insert(data_path=prop, frame=f+1)
    act = rig.animation_data.action
    act.name = name; act.use_fake_user = True
    clips[name] = act


def show(name, f):
    rig.animation_data.action = clips[name]
    sc.frame_set(f)


def skinned(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    a = np.empty(3*len(e.data.vertices)); e.data.vertices.foreach_get('co', a)
    return a.reshape(-1, 3)


# ---- measure -------------------------------------------------------------------------------------------------
rest = np.array([v.co for v in man.data.vertices])
print('height %.3f (Nigel x %.3f), lowest %.4f' % (rest[:, 2].max(), rest[:, 2].max()/model.NIGEL_HEIGHT, rest[:, 2].min()))
edges = np.array([e.vertices[:] for e in man.data.edges])
long_ = np.linalg.norm(rest[edges[:, 0]]-rest[edges[:, 1]], axis=1)
kinds = np.array(kind)
faces = [tuple(f.vertices) for f in man.data.polygons]
cloth = [f for f in faces if all(kind[i] in ('Coat', 'Belt', 'Pelvis', 'Trousers1', 'Trousers-1') for i in f)]
sword = [f for f in faces if all(kind[i] == 'Rapier' for i in f)]


def depth(p, group, what, every=5):
    """how deep points of a group sit in cloth or rapier (model units), by three votes"""
    tree = BVHTree.FromPolygons([V(q) for q in p], what); deep = 0; n = 0
    for i in np.where(kinds == group)[0][::every]:
        q = V(p[i]); votes = 0
        for d in (V((1, .013, .007)), V((-.02, -1, .011)), V((.013, .017, 1))):
            d = d.normalized(); hits = 0; o = q.copy()
            while hits < 60:
                h = tree.ray_cast(o, d)
                if h[0] is None:
                    break
                hits += 1; o = h[0]+d*.005
            votes += hits % 2
        if votes >= 2:
            n += 1; deep = max(deep, tree.find_nearest(q)[3]/k)
    return deep, n


faults, bends, track, worst_in = [], [], [], {}
for name, frames in [('Stand', (1, 97, 171)), ('Walk', range(1, CYCLE+2))]+[(n, range(1, LENGTH[n]+2, 4)) for n in ('Draw', 'Guard', 'Guard_Walk', 'Attack', 'Jump', 'Hit', 'Sit')]:
    for f in frames:
        show(name, f)
        p = skinned(man)
        mt = {b.name: b.matrix@b.bone.matrix_local.inverted() for b in rig.pose.bones}
        ahead = mt['Chest'].to_3x3()@V((0, -1, 0))
        for n, s in sides.items():
            S, E, W = arm[n]; h = mt['Hand'+n].to_3x3()
            args = (mt['Upper'+n]@S, mt['Fore'+n]@E, mt['Hand'+n]@W, h@model.HANDS[s][0], h@model.HANDS[s][1], ahead)
            bad = check_arm('%s %d%s' % (name, f, n), s, *args, stop=False, quiet=True)
            faults += ['%s %d%s %s' % (name, f, n, b) for b in bad]
        e = np.linalg.norm(p[edges[:, 0]]-p[edges[:, 1]], axis=1)
        st = np.where(long_ > .25*k, e/np.maximum(long_, 1e-6), 1); i = int(st.argmax())
        if name == 'Walk':
            knees = [degrees((mt['Shin'+n]@legs[n][1]-mt['Thigh'+n]@legs[n][0]).angle(mt['Foot'+n]@legs[n][2]-mt['Shin'+n]@legs[n][1])) for n in sides]
            track.append(dict(L=p[kinds == 'Boot1'], R=p[kinds == 'Boot-1'], man=p, knees=knees))
        if name == 'Stand' or f % (6 if name == 'Walk' else 8) == 1:
            for g, what, t in (('Arm1', cloth, 'left arm in the clothes'), ('Arm-1', cloth, 'right arm in the clothes'), ('Arm1', sword, 'left arm in the rapier'), ('Sword', cloth, 'sword in the clothes'),
                               ('Trousers1', [q for q in cloth if kind[q[0]] == 'Coat'], ''), ('Boot1', sword, 'left shoe in the rapier'), ('Trousers1', sword, 'left leg in the rapier')):
                if t:
                    worst_in[name, t] = max(worst_in.get((name, t), (0, 0, 0)), (*depth(p, g, what), f))
            worst_in[name, 'stretch'] = max(worst_in.get((name, 'stretch'), (0, '', 0)), (round(float(st[i]), 2), kind[edges[i][0]], f))
print('unnatural arms:', len(faults)); [print('  ', q) for q in faults]
for q, x in worst_in.items():
    print(' ', q, x)
low = [min(t['L'][:, 2].min(), t['R'][:, 2].min()) for t in track]
print('floor: shoes %.3f..%.3f' % (min(low), max(low)))


def slide(key):
    worst = 0
    for a, b in zip(track, track[1:]):
        i = np.where(np.maximum(a[key][:, 2], b[key][:, 2]) < .06*k)[0]
        if len(i):
            worst = max(worst, np.abs(b[key][i, 1]-a[key][i, 1]-rate/CYCLE).min())
    return worst


print('ground speed %.3f per frame; largest slip left %.3f right %.3f' % (rate/CYCLE, slide('L'), slide('R')))
print('knee bend %.0f..%.0f' % (min(min(t['knees']) for t in track), max(max(t['knees']) for t in track)))
print('loop error', float(abs(track[0]['man']-track[-1]['man']).max()), flush=True)

# ---- save ----------------------------------------------------------------------------------------------------
rig['ground_units_per_second'] = rate/CYCLE*60; rig['guard_units_per_second'] = GSTEP*k/GW*60; rig['hit_at'] = HIT_AT/60
show('Stand', 1)
for o in bpy.data.objects:
    o.select_set(o in (rig, man))
bpy.context.view_layer.objects.active = rig
if '--check' not in sys.argv:
    bpy.ops.export_scene.gltf(filepath=str(file), export_format='GLB', use_selection=True, export_animations=True, export_frame_range=False, export_force_sampling=True,
                              export_anim_slide_to_zero=True, export_vertex_color='NONE', export_image_format='AUTO', export_extras=True)
    print(file, file.stat().st_size, 'bytes', flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Duke.blend'), compress=True)

if '--preview' in sys.argv:
    dest = Path(os.environ.get('R_OUT', out/'frames')); dest.mkdir(parents=True, exist_ok=True)
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = int(os.environ.get('R_SAMPLES', '6')); sc.cycles.use_denoising = True
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.world = bpy.data.worlds.new('Studio'); sc.world.color = (.54, .48, .442)
    bpy.ops.mesh.primitive_plane_add(size=1700, location=(0, 0, -.05))
    m = bpy.data.materials.new('Limestone')
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.51, .449, .392, 1)
    bpy.context.object.data.materials.append(m)
    for p, e, r, c in [((-32, -45, 60), 39600, 37, (1, .82, .67)), ((39, -28, 36), 21300, 31, (.68, .83, 1)), ((14, 26, 54), 49700, 24, (1, .88, .67))]:
        bpy.ops.object.light_add(type='AREA', location=p); l = bpy.context.object
        l.data.energy = e; l.data.size = r; l.data.color = c
        l.rotation_euler = (V((0, 0, 17))-l.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.ops.object.camera_add(); cam = sc.camera = bpy.context.object
    cam.data.type = 'ORTHO'
    sc.render.resolution_x, sc.render.resolution_y = [int(v) for v in os.environ.get('R_SIZE', '420x520').split('x')]
    # azimuth, height, scale, focus
    views = {'front': (-22, 14, 42, (0, 0, 17.2)), 'side': (-90, 6, 42, (0, 0, 17.2)), 'back': (150, 18, 42, (0, 0, 17.2)), 'left': (80, 8, 42, (0, 0, 17.2)), 'straight': (0, 6, 42, (0, 0, 17.2)), 'game': (-45, 28, 46, (0, -2, 16)), 'gameback': (135, 28, 46, (0, -2, 16)), 'sideR': (-90, 8, 46, (0, -3, 16)),
             'hand': (25, 10, 17, (4.5, 0, 19)), 'handside': (85, 12, 17, (4.5, 0, 19)), 'handback': (150, 20, 17, (4.5, 0, 19)), 'handtop': (50, 50, 17, (4.5, 0, 19)), 'face': (0, 6, 14, (0, -1, 30.4)), 'right': (-40, 5, 17, (-5, 0, 18)), 'rightin': (20, 0, 17, (-5, 0, 18)), 'rightback': (-140, 10, 17, (-5, 0, 18))}
    if 'R_CLIP' in os.environ:                             # R_CLIP=Attack:0,11,17 = single frames of a clip
        clip_, fr_ = os.environ['R_CLIP'].split(':'); shots = [(clip_, int(v)) for v in fr_.split(',')]
    else:
        shots = [('Stand', int(v)) for v in os.environ['R_STAND'].split(',')] if 'R_STAND' in os.environ else [('Walk', f) for f in range(0, CYCLE, int(os.environ.get('R_STEP', '6')))]
    for view in os.environ.get('R_VIEWS', 'front,side,back,left').split(','):
        a, e, size, look = views[view]; a, e, look = radians(a), radians(e), V(look)
        cam.data.ortho_scale = size
        cam.location = look+V((sin(a)*cos(e), -cos(a)*cos(e), sin(e)))*120
        cam.rotation_euler = (look-cam.location).to_track_quat('-Z', 'Y').to_euler()
        for c_, f in shots:
            show(c_, f+1)
            sc.render.filepath = str(dest/('%s_%03d.png' % (view, f)))
            bpy.ops.render.render(write_still=True)
    print('pictures in', dest, flush=True)
