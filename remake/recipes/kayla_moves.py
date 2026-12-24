"""Kayla, thinned, rig and clips on the shapes of kayla.py (sprite graphic $1F: 0 / 1 walk, 2 / 3 jump, 4 / 5 whip).  Blender 5.2, factory startup.
Clips, 60 fps: Stand (240: weight on her left leg, fist on the hip, breath, blink), Walk (Nigel's by lib/nigelwalk.py, a little sway of the hips, the coiled whip swings along), Jump (feet tucked, the height comes from the game),
Whip (she lets the coils go, swings over the head, the lash cracks at frame CRACK, coils it up again).
The whip exists twice: the loops (bone Coil) and a lash of LINKS links (bones Lash00 ..); the one that is not there is shrunk to a point inside the fist.  The panels of the dress give way to knees and heels: their two joints are
turned in every frame just as far as the legs need.
-- --preview = pictures (R_CLIP=Whip:0,20,27  R_VIEWS=game,side,straight,back  R_SIZE=420x520), -- --check = numbers only.  Writes kayla/walk01/Kayla.blend and game/near/kayla/Kayla.glb."""
import os
import sys
from pathlib import Path
from math import sin, cos, pi, tau, radians, degrees, atan2
import bpy
import numpy as np
from mathutils import Vector as V, Matrix as M

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kayla as model
import old_man as om
from joints import check_arm, arm_angles
from nigelwalk import NigelWalk, align, joint, pivot, step
sculpt, pk = model.sculpt, model.pk

out = pk.base/'kayla/walk01'
file = pk.base/'game/near/kayla/Kayla.glb'
out.mkdir(parents=True, exist_ok=True)
file.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
UP = model.LIFT
LINKS, LINK = 14, 2.0

HIP_WRIST = model.ARMS[1][2].copy()                       # where the left wrist is when the fist rests on the hip
HIP_ELBOW = model.ARMS[1][1].copy()
model.FIST_ON_HIP = False
model.ARMS[1] = tuple(V((-q.x, q.y, q.z)) for q in model.ARMS[-1])
model.build()
KN, TH, PA = model.HANDS[-1]
GRIP0 = model.ARMS[-1][2]+KN*1.55+PA*.5+V((0, 0, UP))      # middle of the handle in the right fist
# the lash, straight ahead from the fist
sculpt.group = 'Lash'
n = LINKS*2
model.line(model.whip_, [(*(GRIP0+V((0, -.2, 0))), 0)]+[(*(GRIP0+V((0, -LINK*i/2, 0))), .36-.25*i/n) for i in range(1, n)]+[(*(GRIP0+V((0, -LINK*n/2, 0))), 0)], model.X, 8, 2)
k = model.HEIGHT/max(V(v).z for v in sculpt.mesh.coords)
man = om.finish('Kayla', k)

THIN = {'Mane': .42, 'Hair': .50, 'Head': .55, 'Body': .42, 'Shawl': .55, 'Sash': .50, 'Buckle': .6, 'Boot1': .48, 'Boot-1': .48, 'Leg1': .5, 'Leg-1': .5, 'Arm1': .62, 'Arm-1': .62, 'Whip': .7, 'Gold1': .7, 'Gold-1': .7}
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
print('triangles', before, '->', sum(len(p.vertices)-2 for p in man.data.polygons), flush=True)

T = M.Translation
def rx(a): return M.Rotation(a, 4, 'X')
def ry(a): return M.Rotation(a, 4, 'Y')
def rz(a): return M.Rotation(a, 4, 'Z')
def P(x, y, z): return V((x, y, z+UP))*k                  # heights of kayla.py's upper body
def F(x, y, z): return V((x, y, z))*k                     # final heights

# ---- joints --------------------------------------------------------------------------------------------------
sides = {'.L': 1, '.R': -1}
hipc, waist, neck = P(0, .5, 10.4), P(0, .3, 13.2), P(0, .15, 20.2)
legs = {n: tuple(q(s)*k for q in (model.HIP, model.KNEE, model.ANKLE)) for n, s in sides.items()}
arm = {n: [P(*q) for q in model.ARMS[s]] for n, s in sides.items()}
grip = GRIP0*k
mane = [neck+F(0, 2.2, 2.2), neck+F(0, 3.4, -2.6), neck+F(0, 3.2, -8.2)]
PT, PM = 19.7, 12.6                                       # joints of the panels
front = [F(0, -2.9, PT), F(0, -2.9, PM), F(0, -2.9, 5.6)]
back = [F(0, 3.9, PT), F(0, 3.9, PM), F(0, 3.9, 6.1)]

data = bpy.data.armatures.new('Kayla')
rig = bpy.data.objects.new('KaylaRig', data)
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
bone('Head', neck, neck+F(0, -1, 7), 'Chest')
bone('Lids', neck+F(0, -3, 4), neck+F(0, -4, 4), 'Head')
bone('Mane1', mane[0], mane[1], 'Head'); bone('Mane2', mane[1], mane[2], 'Mane1')
bone('Front1', front[0], front[1], 'Hips'); bone('Front2', front[1], front[2], 'Front1')
bone('Back1', back[0], back[1], 'Hips'); bone('Back2', back[1], back[2], 'Back1')
for n, (H, K, A) in legs.items():
    bone('Thigh'+n, H, K, 'Hips'); bone('Shin'+n, K, A, 'Thigh'+n); bone('Foot'+n, A, A+F(0, -4, -2), 'Shin'+n)
    S, E, W = arm[n]
    bone('Upper'+n, S, E, 'Chest'); bone('Fore'+n, E, W, 'Upper'+n); bone('Hand'+n, W, W+model.HANDS[sides[n]][0]*2.*k, 'Fore'+n)
bone('Handle', grip, grip+TH*2.5*k, 'Hand.R')
bone('Coil', grip, grip+F(0, 0, -4), 'Hand.R')
for i in range(LINKS):
    bone('Lash%02d' % i, grip+F(0, -LINK*i, 0), grip+F(0, -LINK*(i+1), 0), 'Hand.R' if i == 0 else 'Lash%02d' % (i-1))
bpy.ops.object.mode_set(mode='OBJECT')


# ---- skin ----------------------------------------------------------------------------------------------------
def along(p, a, b):
    d = b-a
    return (p-a).dot(d)/d.length_squared


def skin(group, p):
    z = p.z/k
    b = z-UP
    if group in ('Lids', 'Head', 'Hair'):
        return {'Head' if group == 'Hair' else group: 1}
    if group == 'Mane':                                    # firm on the skull, softer and softer below the jaw
        h = (p.z-neck.z)/k
        a = 1-step(-.6, 3.2, h); c = 1-step(-7.5, -2.2, h)
        return {'Head': 1-a, 'Mane1': a*(1-c), 'Mane2': a*c}
    if group == 'Neck':
        w = step(19.6, 21.2, b)
        return {'Chest': 1-w, 'Head': w}
    if group == 'Body':
        w = step(12.0, 15.6, b)
        return {'Chest': w, 'Hips': 1-w}
    if group == 'Sash':
        w = .75*step(12.0, 15.6, b)
        return {'Chest': w, 'Hips': 1-w}
    if group in ('Skirt', 'Buckle'):
        return {'Hips': 1}
    if group == 'Shawl':                                   # its loop goes partly along with the right arm
        w = .60*step(3.3, 5.0, -p.x/k)
        return {'Chest': 1-w, 'Upper.R': w}
    if group.startswith('Panel'):
        n = 'Front' if group.endswith('Front') else 'Back'
        a = step(PT-.2, PT-1.6, z) if False else 1-step(PT-1.5, PT, z); c = 1-step(PM-1.6, PM+1.6, z)
        return {'Hips': 1-a, n+'1': a*(1-c), n+'2': a*c}
    if group == 'Grip':
        return {'Handle': 1}
    if group == 'Whip':
        return {'Coil': 1}
    if group == 'Lash':
        u = max(0, min(LINKS-.001, (grip.y-p.y)/(LINK*k)))
        i = int(u); f = u-i                                # each link holds its middle, its ends are shared
        w = {'Lash%02d' % i: 1}
        if f > .5 and i < LINKS-1: w = {'Lash%02d' % i: 1.5-f, 'Lash%02d' % (i+1): f-.5}
        if f < .5 and i > 0: w = {'Lash%02d' % i: .5+f, 'Lash%02d' % (i-1): .5-f}
        return w
    n = '.R' if group.endswith('-1') else '.L'
    if group.startswith('Boot'):
        w = step(2.9, 4.4, z)
        return {'Foot'+n: 1-w, 'Shin'+n: w}
    if group.startswith('Leg'):
        hip = step(16.8, 18.8, z); shin = 1-step(9.8, 12.2, z)
        return {'Hips': hip, 'Thigh'+n: (1-hip)*(1-shin), 'Shin'+n: (1-hip)*shin}
    S, E, W = arm[n]
    if group.startswith('Gold'):
        return {'Upper'+n: 1} if along(p, E, W) < .35 else {'Fore'+n: 1}
    if group.startswith('Arm'):
        fore = step(-.24, .26, along(p, E, W)) if along(p, S, E) > .6 else 0
        hand = step(.84, 1.04, along(p, E, W))
        sh = step(-.16, .12, along(p, S, E))
        return {'Chest': 1-sh, 'Upper'+n: sh*(1-fore), 'Fore'+n: sh*fore*(1-hand), 'Hand'+n: sh*fore*hand}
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
soles = {n: [v.co-legs[n][2] for v, g in zip(man.data.vertices, kind) if g == 'Boot%d' % s and v.co.z < 1.0*k] for n, s in sides.items()}
w = NigelWalk(pk.base/'game/near/nigel_study/charm01/Nigel.glb', legs, soles, k)
CYCLE, rate = w.CYCLE, w.rate
FREE = {'.L': 10., '.R': 5.}                               # turn of a free forearm (joints.py: 0 = thumb up)


def fold(mat, n, wr, pole, hand=None):
    """arm from its shoulder on the chest to the wrist, elbow towards pole; a hand without own turn follows the forearm so that nothing is wrung"""
    S, E, W = arm[n]; s = sides[n]; sh = mat['Chest']@S
    reach = (E-S).length+(W-E).length-.05*k
    if (wr-sh).length > reach:
        wr = sh+(wr-sh).normalized()*reach
    el = joint(sh, wr, (E-S).length, (W-E).length, pole)
    up = align(S, E, sh, el)
    fo = (up.to_3x3()@(W-E)).rotation_difference(wr-el).to_matrix()@up.to_3x3()
    axis = (wr-el).normalized()
    if hand is None:
        ch = mat['Chest'].to_3x3()@V((0, -1, 0)); kn, th = model.HANDS[s][:2]
        hand = min((M.Rotation(radians(v), 3, axis)@fo for v in range(-180, 180, 4)), key=lambda h: abs(arm_angles(s, sh, el, wr, h@kn, h@th, ch)['twist']-FREE[n]))
    q = (hand@fo.transposed()).to_quaternion()
    roll = 2*np.arctan2(V((q.x, q.y, q.z)).dot(axis), q.w); roll = (roll+pi) % tau-pi
    mat['Upper'+n] = up
    mat['Fore'+n] = T(el)@(M.Rotation(roll*.5, 3, axis)@fo).to_4x4()@T(-E)
    mat['Hand'+n] = T(wr)@hand.to_4x4()@T(-W)


def frame(a, b):
    b = (b-a*b.dot(a)).normalized()
    return M((a, b, a.cross(b))).transposed()


HIP_TURN = frame(*model.HIP_HAND)@frame(*model.HANDS[1][:2]).transposed()      # turn of the hand from the hanging arm to the fist on the hip


def shrink(at_): return at_@T(grip)@M.Scale(.001, 4)@T(-grip)


def coil(mat, swing=0., side=0., size=1., yaw=0.):
    """the loops hang straight down from the fist, whatever the hand does"""
    g = mat['Hand.R']@grip
    mat['Coil'] = T(g)@rz(yaw)@rx(swing)@ry(side)@M.Scale(max(.001, size), 4)@T(-grip)


def no_lash(mat):
    for i in range(LINKS):
        mat['Lash%02d' % i] = shrink(mat['Hand.R'])


def handle(mat, d=None):
    """the handle lies across the fist; in the blow it tips towards the lash, as far as a closed hand allows; -> its tip"""
    h = mat['Hand.R'].to_3x3(); kn, th = h@KN, h@TH; th = (th-kn*th.dot(kn)).normalized(); g = mat['Hand.R']@grip
    a = pi/2 if d is None else min(radians(100), max(radians(30), abs(atan2(d.dot(th), d.dot(kn)))))
    q = (kn*cos(a)+th*sin(a)).normalized()
    mat['Handle'] = T(g)@((h@TH).rotation_difference(q).to_matrix()@h).to_4x4()@T(-grip)
    return g+q*2.5*k


def turn3(q): return rz(q[2])@rx(q[0])@ry(q[1])


def leg_points(mat, n):
    """points of a leg with its thickness, world"""
    H, K, A = legs[n]; o = []
    for i in range(1, 9): o.append((mat['Thigh'+n]@H.lerp(K, i/8), 1.75-.5*i/8))
    for i in range(1, 9): o.append((mat['Shin'+n]@K.lerp(A, i/8), 1.45))
    o.append((mat['Foot'+n]@(A+F(0, 1.3, -1.6)), .5)); o.append((mat['Foot'+n]@(A+F(0, -2.6, -2.0)), .8))
    return o


def panels(mat, extra=(0., 0.)):
    """how far the two joints of each panel must turn so that knees, calves and heels stay behind the cloth: (front 1, 2, back 1, 2) in the frame of the hips"""
    inv = mat['Hips'].inverted(); pts = []; o = []
    for n in sides:
        for p, r in leg_points(mat, n):                    # the panel is curved: at its edges it lies up to 1.1 farther back than in the middle
            p = inv@p; x = min(3.0, abs(p.x)/k+.4*r); pts.append((p, (r+1.15*(x/3.0)**2)*k))
    for sg, (a, b, c) in ((-1, front), (1, back)):
        rest1 = 0.
        for p, r in pts:
            if PM*k < p.z < (PT-1.5)*k:
                rest1 = max(rest1, atan2(sg*(p.y+sg*r)-sg*a.y+.12*k, a.z-p.z))
        b2 = a+V((0, sg*sin(rest1)*(a.z-b.z), -cos(rest1)*(a.z-b.z))); rest2 = -rest1*.6     # the lower half wants to hang down again
        for p, r in pts:
            if c.z*.9 < p.z <= b2.z-.8*k:
                rest2 = max(rest2, atan2(sg*(p.y+sg*r)-sg*b2.y+.10*k, b2.z-p.z)-rest1)
        o += [rest1, rest2]
    return o


def hang(mat, q):
    h = mat['Hips']
    mat['Front1'] = h@pivot(front[0], rx(-q[0])); mat['Front2'] = mat['Front1']@pivot(front[1], rx(-q[1]))
    mat['Back1'] = h@pivot(back[0], rx(q[2])); mat['Back2'] = mat['Back1']@pivot(back[1], rx(q[3]))


def wave(mat, a, b, side=0.):
    """mane: turn of the upper and the lower half (> 0 = away from the back)"""
    mat['Mane1'] = mat['Head']@pivot(mane[0], rx(a)@ry(side)); mat['Mane2'] = mat['Mane1']@pivot(mane[1], rx(b)@ry(side*1.3))


REST = 240
BLINKS = (52, 150, 163)
def lids(f): return max(max(0, min(1, (f-b+4)/3)) if f < b else 1-step(b+1, b+7, f) for b in BLINKS)


BASE = dict(hip=(0, 0, 0), hipr=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), fl=(2.30, 1.07, 0, 0, 0), fr=(-2.30, .17, 0, 0, 0), knee=(0, -1, 0), r=(-2.2, -1.2, -7.4), rp=(-1, .8, -.2), l=(2.2, -1.2, -7.4), lp=(1, .8, -.2), fist=0., lid=0.)


def key(**q): return dict(BASE, **q)


def solve(q):
    """a pose in her own units (as in duke_moves.py): r / l = wrists seen from the shoulders, fist = 1: left fist on the hip"""
    mat = {b.name: M.Identity(4) for b in data.bones}
    mid = (legs['.L'][0]+legs['.R'][0])/2
    hips = T(V(q['hip'])*k)@pivot(mid, turn3(q['hipr']))
    chest = hips@pivot(waist, turn3(q['chest']))
    head = T(chest@neck)@(chest.to_3x3()@turn3(q['head']).to_3x3()).to_4x4()@T(-neck)
    mat['Hips'], mat['Chest'], mat['Head'] = hips, chest, head
    mat['Lids'] = head@T(-pk.LID_OPEN*model.HEAD*k*q['lid'])
    for n, w_ in (('.L', 'fl'), ('.R', 'fr')):
        H, K, A = legs[n]; x, y, h, yaw, pitch = q[w_]
        r = (rz(yaw)@rx(pitch)).to_3x3()
        pos = V((x*k, y*k, h*k-min((r@v).z for v in soles[n]))); hip = hips@H; far = (K-H).length+(A-K).length-.02*k
        if (pos-hip).length > far:
            if (pos-hip).length-far > .12*k: print('   leg', n, 'short by %.2f' % (((pos-hip).length-far)/k))
            pos = hip+(pos-hip).normalized()*far
        knee = joint(hip, pos, (K-H).length, (A-K).length, V(q['knee'])*.45+r@V((0, -1, 0))*.55)
        mat['Thigh'+n], mat['Shin'+n], mat['Foot'+n] = align(H, K, hip, knee), align(K, A, knee, pos), T(pos)@r.to_4x4()@T(-A)
    fold(mat, '.R', chest@arm['.R'][0]+V(q['r'])*k, V(q['rp']))
    S = arm['.L'][0]; W, E = P(*HIP_WRIST), P(*HIP_ELBOW); free = chest@S+V(q['l'])*k; t = q['fist']; t = t*t*(3-2*t)
    pole_h = hips.to_3x3()@(E-(S+W)/2)
    if t > .999:
        fold(mat, '.L', hips@W, pole_h, hips.to_3x3()@HIP_TURN)
    elif t < .001:
        fold(mat, '.L', free, V(q['lp']))
    else:
        a, b = dict(mat), dict(mat); fold(a, '.L', free, V(q['lp'])); fold(b, '.L', hips@W, pole_h, hips.to_3x3()@HIP_TURN)
        fold(mat, '.L', free.lerp(hips@W, t), V(q['lp']).normalized().lerp(pole_h.normalized(), t), a['Hand.L'].to_quaternion().slerp(b['Hand.L'].to_quaternion(), t).to_matrix())
    return mat


def mix(a, b, t): return {q: tuple(u+(v-u)*t for u, v in zip(a[q], b[q])) if isinstance(a[q], tuple) else a[q]+(b[q]-a[q])*t for q in a}


def play(keys, f):
    for (f0, a, _), (f1, b, e) in zip(keys, keys[1:]):
        if f <= f1:
            t = min(1, max(0, (f-f0)/(f1-f0))); return mix(a, b, {'s': t*t*(3-2*t), 'i': t*t, 'o': 1-(1-t)**2, 'l': t}[e])
    return keys[-1][1]


POSE = key(hip=(.95, 0, -.34), hipr=(0, -.085, -.06), chest=(-.02, .12, .10), head=(.02, -.05, -.06), fl=(2.35, 1.15, 0, .22, 0), fr=(-2.75, -.75, 0, -.28, 0), r=(-1.9, -1.0, -7.5), fist=1.)      # Stand, start and end of every clip


def stand(f):
    t = (f % REST)/REST; b = step(0, .4, t)-step(.42, 1, t); q = dict(POSE)
    q['chest'] = (-.02-.024*b, .12+.006*sin(tau*t), .10); q['head'] = (.02+.022*b, -.05+.012*sin(tau*t), -.06+.03*sin(tau*t+.6)); q['r'] = (-1.9-.05*b, -1.0, -7.5+.08*b); q['lid'] = lids(f % REST)
    m = solve(q); hang(m, panels(m)); coil(m, .025*sin(tau*2*t), .02*sin(tau*2*t+1)); no_lash(m); handle(m); wave(m, .012*b, .02*b+.012*sin(tau*2*t))
    return m


def smooth_loop(a, n=4):
    a = np.array(a, float); a = np.maximum.reduce([np.roll(a, i, 0) for i in range(-2, 3)])      # never less than needed
    for _ in range(n): a = (np.roll(a, 1, 0)+2*a+np.roll(a, -1, 0))/4
    return a


def walk_raw(f):
    m = w.moves[f % CYCLE]; a = tau*(f-w.first)/CYCLE       # 0 = the left foot is farthest in front
    hips = T(F(-.28*sin(a+.3), 0, 0))@w.hips(f)@pivot((legs['.L'][0]+legs['.R'][0])/2, ry(.055*sin(a+.3)))
    chest = T(hips@waist)@w.turned(m, 'Body')@T(-waist)@pivot(waist, ry(-.05*sin(a+.3)))
    head = T(chest@neck)@w.turned(m, 'Head')@T(-neck)
    mat = {b.name: M.Identity(4) for b in data.bones}
    mat.update({'Hips': hips, 'Chest': chest, 'Head': head, 'Lids': head})
    for n in sides:
        mat.update(w.leg(n, f, hips))
        u, v = w.arm(n, f, .20 if n == '.L' else .26)
        S, E, W = arm[n]; sh = chest@S; el = sh+u*(E-S).length; wr = el+v*(W-E).length
        fold(mat, n, wr, el-(sh+wr)/2)
    return mat, a


NEED = None


def walking(f):
    global NEED
    if NEED is None:
        NEED = smooth_loop([panels(walk_raw(i)[0]) for i in range(CYCLE)])
    m, a = walk_raw(f); q = NEED[f % CYCLE]
    hang(m, q); coil(m, .20*sin(a+pi-1.0), .05*sin(2*a)); no_lash(m); handle(m); wave(m, .05+.05*cos(2*a-1.4), .08+.09*cos(2*a-2.3), .07*sin(a-1.2))
    return m


CROUCH = key(hip=(.1, .5, -3.6), hipr=(.16, 0, 0), chest=(.18, 0, 0), head=(-.26, 0, 0), fl=(2.4, 1.6, 0, .12, 0), fr=(-2.4, -.4, 0, -.12, 0), r=(-3.4, 2.0, -5.9), l=(3.4, 2.0, -5.9), rp=(-.6, 1, .4), lp=(.6, 1, .4))
AIR = key(hip=(0, 0, .2), hipr=(-.05, 0, 0), chest=(-.12, 0, .06), head=(.08, 0, 0), fl=(2.2, 2.6, .8, .10, -.55), fr=(-2.0, -2.6, 5.6, 0, -.30), r=(-6.4, -.8, -2.4), l=(6.4, -.6, -1.6), rp=(-.3, .8, -.6), lp=(.3, .8, -.6))
JUMP = [(0, POSE, 's'), (9, CROUCH, 's'), (14, dict(AIR, fl=(2.2, 1.8, 0, .1, -.85), fr=(-2.1, -1.2, 2.0, 0, -.35)), 'i'), (24, AIR, 'o'), (34, dict(AIR, fr=(-2.2, -1.8, 3.0, 0, -.05), r=(-6.2, -.8, -1.4), l=(6.2, -.6, -.8)), 's'), (41, CROUCH, 'i'), (58, POSE, 's')]

# the blow: she stands with her left foot ahead, throws the arm back and over the shoulder, the lash runs out ahead of her
CRACK, WHIP_END = 32, 74
OPEN = key(hip=(.3, .2, -.9), hipr=(0, 0, -.30), chest=(-.02, 0, -.22), head=(.02, 0, .46), fl=(2.2, -2.2, 0, .05, 0), fr=(-2.7, 3.0, 0, -.55, 0), r=(-3.4, 1.0, -6.6), l=(3.6, -4.2, -4.6), rp=(-.8, .8, .2), lp=(1, .6, -.5))
RAISED = key(hip=(.1, 1.2, -1.2), hipr=(-.06, 0, -.46), chest=(-.12, 0, -.40), head=(.10, 0, .78), fl=(2.2, -2.6, 0, .05, 0), fr=(-2.8, 3.2, 0, -.65, 0), r=(-3.6, 1.6, 5.6), l=(3.2, -5.6, -2.6), rp=(-1, .35, -.2), lp=(1, .5, -.6))
THROWN = key(hip=(-.1, -1.8, -1.9), hipr=(.10, 0, .16), chest=(.16, 0, .34), head=(-.18, 0, -.44), fl=(2.2, -3.4, 0, .05, 0), fr=(-2.7, 3.4, 0, -.5, -.35), r=(1.0, -7.8, -.8), l=(4.6, 3.4, -4.4), rp=(-.7, .3, -.9), lp=(.8, .8, .3))
BLOW = [(0, POSE, 's'), (10, OPEN, 's'), (22, RAISED, 's'), (CRACK-3, dict(mix(RAISED, THROWN, .72), r=(-1.4, -5.2, 4.4)), 'i'), (CRACK, THROWN, 'o'), (44, dict(THROWN, hip=(-.1, -1.9, -2.0), r=(1.0, -7.7, -1.4)), 's'), (WHIP_END, POSE, 's')]
# direction of the lash in the plane of the blow, degrees: 0 ahead, 90 up, 180 behind, 270 / -90 down;  (frame, at the fist, at the tip)
LASH = [(0, 270, 270), (8, 270, 276), (16, 232, 262), (23, 150, 222), (27, 78, 196), (30, 14, 128), (CRACK, -4, 44), (CRACK+3, -8, 34), (42, -22, 62), (52, -58, -20), (62, -88, -84), (WHIP_END, -90, -90)]


def lash_angles(f):
    for (f0, a0, b0), (f1, a1, b1) in zip(LASH, LASH[1:]):
        if f <= f1:
            t = (f-f0)/(f1-f0); t = t*t*(3-2*t) if f0 not in (23, 27) else t
            return a0+(a1-a0)*t, b0+(b1-b0)*t
    return LASH[-1][1:]


def whip(f):
    m = solve(play(BLOW, f)); hang(m, panels(m))
    handle(m)
    size = step(3, 11, f)*(1-step(56, 69, f))              # the coils go over into the lash and back
    coil(m, 0, 0, 1-step(2, 9, f) if f < 30 else step(60, 71, f))
    if size < .004:
        no_lash(m)
    else:
        a, b = lash_angles(f); blend = step(6, 20, f)*(1-step(50, 62, f))
        handle(m, None if blend < .01 else (V((0, -cos(radians(a)), sin(radians(a))))*blend+m['Hand.R'].to_3x3()@TH*(1-blend)).normalized()); p = m['Handle']@(grip+TH*2.5*k)
        for i in range(LINKS):
            u = i/(LINKS-1); an = radians(a+(b-a)*u**1.35+7*sin(f*.42-u*7)*(1-abs(2*u-1))*(1 if 10 < f < 60 else 0))
            d = V((.10*sin(3.0*u+f*.08)*u, -cos(an), sin(an))).normalized(); L = LINK*k*size
            if p.z+d.z*L < .32*k:                          # lies on the floor, runs on along it
                dz = (.32*k-p.z)/L; dz = max(-1, min(1, dz)); fl = V((d.x, d.y if abs(d.y) > .15 else -.4, 0)).normalized(); d = fl*(1-dz*dz)**.5+V((0, 0, dz))
            q = V((0, -1, 0)).rotation_difference(d).to_matrix().to_4x4()
            m['Lash%02d' % i] = T(p)@q@M.Scale(size, 4)@T(-(grip+F(0, -LINK*i, 0))); p = p+d*L
    s = {22: .10, CRACK: -.22}; wave(m, .02+.20*step(24, 33, f)*(1-step(36, 60, f))-.08*step(12, 22, f)*(1-step(24, 30, f)), .03+.34*step(27, 36, f)*(1-step(40, 66, f))-.10*step(14, 24, f)*(1-step(26, 32, f)), .10*step(14, 22, f)*(1-step(26, 34, f)))
    return m


def jump(f):
    m = solve(play(JUMP, f)); hang(m, [max(a, b) for a, b in zip(panels(m), [.30*step(24, 36, f)*(1-step(38, 48, f))]*4)])
    fall_ = step(26, 36, f)*(1-step(39, 52, f)); rise = step(10, 16, f)*(1-step(18, 26, f)); coil(m, .25*rise-.2*fall_, 0); no_lash(m); handle(m); wave(m, .38*fall_-.06*rise, .55*fall_-.10*rise)
    return m


CLIPS = (('Stand', REST, stand), ('Walk', CYCLE, walking), ('Jump', 58, jump), ('Whip', WHIP_END, whip))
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
            loc, q, sca = (rest.inverted()@rel@rest).decompose()
            pb.rotation_mode = 'QUATERNION'
            if f:
                q.make_compatible(pb.rotation_quaternion)
            pb.rotation_quaternion = q; pb.location = loc
            props = ['location', 'rotation_quaternion']
            if pb.name in ('Coil', 'Lash00'):
                pb.scale = sca; props.append('scale')
            for prop in props:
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
kinds = np.array(kind)
rest = np.array([v.co for v in man.data.vertices])
edges = np.array([e.vertices[:] for e in man.data.edges])
long_ = np.linalg.norm(rest[edges[:, 0]]-rest[edges[:, 1]], axis=1)
faults, track, seen = {}, [], {}
for name, count, _ in CLIPS:
    for f in range(1, count+2, 1 if name == 'Walk' else 3):
        show(name, f)
        p = skinned(man)
        mt = {b.name: b.matrix@b.bone.matrix_local.inverted() for b in rig.pose.bones}
        ahead = mt['Chest'].to_3x3()@V((0, -1, 0))
        for n, s in sides.items():
            S, E, W = arm[n]; h = mt['Hand'+n].to_3x3()
            for b in check_arm(name, s, mt['Upper'+n]@S, mt['Fore'+n]@E, mt['Hand'+n]@W, h@model.HANDS[s][0], h@model.HANDS[s][1], ahead, stop=False, quiet=True):
                q = '%s %s %s' % (name, n, b.split()[0]); faults.setdefault(q, []).append((f, float(b.split()[1])))
        body_ = np.isin(kinds, ('Lash', 'Whip'), invert=True)
        e = np.linalg.norm(p[edges[:, 0]]-p[edges[:, 1]], axis=1); st = np.where((long_ > .25*k) & body_[edges[:, 0]], e/np.maximum(long_, 1e-6), 1); i = int(st.argmax())
        seen[name] = max(seen.get(name, (0, '', 0)), (round(float(st[i]), 2), kind[edges[i][0]], f))
        low = p[body_][:, 2].min()/k; seen[name+' floor'] = min(seen.get(name+' floor', (9, 0)), (round(float(low), 2), f))
        if name == 'Walk': track.append(dict(L=p[kinds == 'Boot1'], R=p[kinds == 'Boot-1'], man=p))
print('unnatural arms:', {q: (len(v), min(x[1] for x in v), max(x[1] for x in v), [x[0] for x in v][:8]) for q, v in faults.items()} or 'none')
print('stretch / floor', seen)


def slide(key_):
    worst = 0
    for a, b in zip(track, track[1:]):
        i = np.where(np.maximum(a[key_][:, 2], b[key_][:, 2]) < .06*k)[0]
        if len(i): worst = max(worst, np.abs(b[key_][i, 1]-a[key_][i, 1]-rate/CYCLE).min())
    return worst


print('height %.2f, ground speed %.3f per frame, slip left %.3f right %.3f, loop %.5f' % (rest[:, 2].max(), rate/CYCLE, slide('L'), slide('R'), abs(track[0]['man']-track[-1]['man']).max()))

# ---- save ----------------------------------------------------------------------------------------------------
rig['ground_units_per_second'] = rate/CYCLE*60; rig['crack_at'] = CRACK/60; rig['whip_reach'] = LINKS*LINK*k
show('Stand', 1)
for o in bpy.data.objects:
    o.select_set(o in (rig, man))
bpy.context.view_layer.objects.active = rig
if '--check' not in sys.argv:
    bpy.ops.export_scene.gltf(filepath=str(file), export_format='GLB', use_selection=True, export_animations=True, export_frame_range=False, export_force_sampling=True, export_anim_slide_to_zero=True, export_vertex_color='NONE', export_image_format='AUTO', export_extras=True)
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'lib')); import palette_uv; palette_uv.fix(file)      # no white points at the edges
    print(file, file.stat().st_size, 'bytes', flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Kayla.blend'), compress=True)

if '--preview' in sys.argv:
    dest = Path(os.environ.get('R_OUT', out/'frames')); dest.mkdir(parents=True, exist_ok=True)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 6; sc.cycles.use_denoising = True; sc.render.use_persistent_data = True
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.world = bpy.data.worlds.new('Studio'); sc.world.color = (.54, .48, .442)
    bpy.ops.mesh.primitive_plane_add(size=1700, location=(0, 0, -.05))
    m = bpy.data.materials.new('Limestone'); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.51, .449, .392, 1); bpy.context.object.data.materials.append(m)
    for p, e, r, c in [((-32, -45, 60), 39600, 37, (1, .82, .67)), ((39, -28, 36), 21300, 31, (.68, .83, 1)), ((14, 26, 54), 49700, 24, (1, .88, .67))]:
        bpy.ops.object.light_add(type='AREA', location=p); l = bpy.context.object; l.data.energy = e; l.data.size = r; l.data.color = c; l.rotation_euler = (V((0, 0, 17))-l.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.ops.object.camera_add(); cam = sc.camera = bpy.context.object; cam.data.type = 'ORTHO'
    sc.render.resolution_x, sc.render.resolution_y = [int(v) for v in os.environ.get('R_SIZE', '420x520').split('x')]
    views = {'shoulder': (30, 12, 15, (3, 0, 25)), 'shoulderback': (140, 15, 15, (3, 0, 25)), 'game': (-45, 26, 46, (0, -2, 16.5)), 'side': (-90, 6, 44, (0, 0, 16.8)), 'left': (90, 6, 44, (0, 0, 16.8)), 'straight': (0, 6, 42, (0, 0, 17)), 'back': (150, 14, 44, (0, 0, 17)), 'front': (-20, 10, 42, (0, 0, 17)), 'wide': (-90, 8, 78, (0, -13, 20)), 'widegame': (-50, 24, 78, (0, -11, 17))}
    clip_, fr_ = os.environ.get('R_CLIP', 'Walk:0,8,16,24,32,40').split(':')
    for view in os.environ.get('R_VIEWS', 'game,side').split(','):
        a, e, size, look = views[view]; a, e, look = radians(a), radians(e), V(look)
        cam.data.ortho_scale = size; cam.location = look+V((sin(a)*cos(e), -cos(a)*cos(e), sin(e)))*120; cam.rotation_euler = (look-cam.location).to_track_quat('-Z', 'Y').to_euler()
        for f in fr_.split(','):
            show(clip_, int(f)+1); sc.render.filepath = str(dest/('%s_%03d.png' % (view, int(f)))); bpy.ops.render.render(write_still=True)
