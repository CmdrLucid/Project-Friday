"""King Nole, thinned, rig and clips on the shapes of nole.py (sprite graphic $07: walk, one blow, teleport).  Blender 5.2, factory startup.
Clips, 60 fps: Stand (240: heavy breath, halberd upright beside him), Walk (Nigel's by lib/nigelwalk.py with more weight: the hips drop after each landing), Attack (94: halberd up, over the head to the left, wide round his right side, through the front at
frame HIT, low out to the left, back), Teleport_Out (48: he straightens, the golden light rises, he is drawn into it, a thin streak, gone) and Teleport_In (48: the way back); user 2026-12-23: he vanishes and appears at another place.
The light = object Beam on the bone Beam, shrunk to a point in all other clips; the game moves the figure between Out and In.
Plates over the shoulders have bones of their own that go half way with the arm; panels of the cloth give way to the knees as Kayla's do.
-- --preview, -- --check as in wally_moves.py.  Writes nole/moves/Nole.blend and game/near/nole/Nole.glb."""
import sys
from pathlib import Path
from math import sin, cos, pi, tau, atan2, exp
import bpy
import numpy as np
from mathutils import Vector as V, Matrix as M
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nole as model
from figurekit import fill_palette
from rigkit import Rig, thin, along, step, pivot, play, mix, fist_place, T, rx, ry, rz, SIDES

bpy.ops.wm.read_factory_settings(use_empty=True)
base = model.out.parent
STANDING = [q.copy() for q in model.paths[-1]]
man, weapon, rest = model.make(hanging=True)
beam = model.beam()
thin(man, {'Body': .5, 'Metal_Chain': .4, 'Metal_Helmet': .55, 'Metal_Pauldron1': .45, 'Metal_Pauldron-1': .45, 'Metal_Lame1': .6, 'Metal_Lame-1': .6, 'Metal_Gauntlet1': .5, 'Metal_Gauntlet-1': .5, 'Metal_Greave1': .6, 'Metal_Greave-1': .6,
           'Metal_Shoe1': .5, 'Metal_Shoe-1': .5, 'Metal_Belt': .5, 'Metal_Hand.R': .5, 'Metal_Hand.L': .45, 'Arm1': .6, 'Arm-1': .6})
fill_palette(man); fill_palette(weapon)
model.metal(man, weapon)
low = rest['low']
P = lambda x, y, z: V((x, y, z-low))                       # heights of nole.py
hipc, waist, neck = P(0, .7, 18.0), P(0, .7, 21.8), P(0, .2, 31.2)
legs = rest['legs']
PT, PF, PB = 19.2, 15.0, 12.6                             # joints of the panels: top, front, back
front = [P(0, -4.2, PT), P(0, -4.6, PF), P(0, -5.2, 10.6)]
back = [P(0, 4.9, PT), P(0, 5.2, PB), P(0, 5.8, 5.6)]


def skin(group, p):
    z = p.z+low; x = abs(p.x)
    if group in ('Dark', 'Metal_Helmet', 'Glow'):
        return {'Head': 1}
    if group in ('Body', 'Metal_Chain') or group.startswith('Cloth'):
        c = step(19.6, 24.2, z)
        h = step(31.2, 33.2, z) if group == 'Body' and x < 3.2 else .35*step(31.0, 33.0, z) if group.startswith('Cloth') and x < 3.4 else 0
        u = .45*step(7.4, 9.6, x)*step(25.5, 27.5, z) if group == 'Body' else 0
        n = '.L' if p.x > 0 else '.R'
        return {'Hips': 1-c, 'Chest': c*(1-h)*(1-u), 'Head': c*h*(1-u), 'Upper'+n: c*u}
    if group == 'Metal_Belt':
        return {'Hips': 1}
    if group in ('Mail_Front', 'Panel_F1', 'Panel_F-1', 'Panel_B'):
        n, m = ('Back', PB) if group == 'Panel_B' else ('Front', PF)
        a = 1-step(PT-1.4, PT, z); c = 1-step(m-1.6, m+1.6, z)
        return {'Hips': 1-a, n+'1': a*(1-c), n+'2': a*c}
    n = '.R' if group.endswith(('-1', '.R')) else '.L'
    if group.startswith('Metal_Pauldron'):
        return {'Plate'+n: 1}
    if group.startswith('Metal_Lame'):
        return {'Upper'+n: 1}
    if group.startswith('Metal_Gauntlet'):
        return {'Fore'+n: 1}
    if group.startswith('Metal_Hand'):
        return {'Hand'+n: 1}
    if group.startswith('Metal_Greave'):
        return {'Shin'+n: 1}
    if group.startswith('Metal_Shoe'):
        return {'Foot'+n: 1}
    if group.startswith('Mail'):
        h = step(15.6, 18.2, z)
        return {'Hips': h, 'Thigh'+n: 1-h}
    S, E, W = rest['arm'][n]
    if group.startswith('Arm'):
        f = step(-1.4, 1.4, (p-E).dot(((E-S).normalized()+(W-E).normalized()).normalized()))
        return {'Upper'+n: 1-f, 'Fore'+n: f}
    raise KeyError(group)


extra = [('Front1', front[0], front[1], 'Hips'), ('Front2', front[1], front[2], 'Front1'), ('Back1', back[0], back[1], 'Hips'), ('Back2', back[1], back[2], 'Back1'), ('Beam', V((0, 0, 0)), V((0, 0, 8)), None)]
extra += [('Plate'+n, rest['arm'][n][0], rest['arm'][n][0]+V((0, 0, 4)), 'Chest') for n in SIDES]
r = Rig('Nole', man, rest, hipc, waist, neck, skin, extra, weapon, 'Metal_Shoe%d', [(beam, 'Beam')])
r.blade = rest['blade']
w = r.nigel(base/'game/near/nigel_study/charm01/Nigel.glb')
CYCLE = w.CYCLE
G = fist_place(STANDING, rest)
EDGE = (-1, -.25, 0)
S_ = rest['arm']['.R'][0]
L_ = rest['arm']['.L'][2]-rest['arm']['.L'][0]


def leg_points(mat, n):
    H, K, A = legs[n]; o = []
    for i in range(1, 9): o.append((mat['Thigh'+n]@H.lerp(K, i/8), 3.05-.75*i/8))
    o.append((mat['Shin'+n]@(K+V((0, -.4, 0))), 2.4))
    for i in range(1, 9): o.append((mat['Shin'+n]@K.lerp(A, i/8), 2.5))
    o.append((mat['Foot'+n]@(A+V((0, 1.6, -1.6))), 1.2))
    return o


def panels(mat):
    """turn of the two joints of the front and the back panels so that legs stay behind the cloth"""
    inv = mat['Hips'].inverted(); o = []
    pts = [(inv@p, q) for n in SIDES for p, q in leg_points(mat, n)]
    for sg, (a, b, c), m in ((-1, front, PF), (1, back, PB)):
        one = 0.
        for p, q in pts:
            if b.z-1 < p.z < a.z-2:
                one = max(one, atan2(sg*(p.y+sg*q)-sg*a.y+.15, a.z-p.z))
        b2 = a+V((0, sg*sin(one)*(a.z-b.z), -cos(one)*(a.z-b.z))); two = -one*.6
        for p, q in pts:
            if c.z-.5 < p.z <= b2.z-.8:
                two = max(two, atan2(sg*(p.y+sg*q)-sg*b2.y+.12, b2.z-p.z)-one)
        o += [min(one, 1.3), max(-1.1, min(two, 1.2))]
    return o


def finish(m, q, light=0.):
    h = m['Hips']
    m['Front1'] = h@pivot(front[0], rx(-q[0])); m['Front2'] = m['Front1']@pivot(front[1], rx(-q[1]))
    m['Back1'] = h@pivot(back[0], rx(q[2])); m['Back2'] = m['Back1']@pivot(back[1], rx(q[3]))
    for n in SIDES:                                       # the plate goes half way with the arm, hangs on the shoulder
        S = rest['arm'][n][0]; c = m['Chest'].to_3x3()
        t = (c.transposed()@m['Upper'+n].to_3x3()).to_quaternion()
        m['Plate'+n] = T(m['Chest']@S)@(c@M.Identity(3).to_quaternion().slerp(t, .55).to_matrix()).to_4x4()@T(-S)
    m['Beam'] = M.Scale(.001, 4)
    return m


POSE = r.key(hip=(.3, 0, -.15), chest=(.02, 0, 0), g=tuple(G), d=(-.03, .04, 1), rp=(-.8, .7, -.5), l=tuple(L_), lp=(.9, .8, -.1), lean=.35, edge=EDGE)
REST = 240


def stand(f):
    t = (f % REST)/REST; b = step(0, .40, t)-step(.46, 1, t); q = dict(POSE)
    q['chest'] = (.02-.030*b, 0, .010*sin(tau*t)); q['head'] = (.024*b+.02, 0, .10*sin(tau*t+.4)); q['hip'] = (.3+.08*sin(tau*t), 0, -.15-.07*b)
    q['l'] = tuple(L_+V((.22*b, 0, .18*b)))
    m = r.solve(q); need = panels(m)
    return finish(m, [need[0]+.012*sin(tau*t), need[1]+.02*sin(tau*t-.6), need[2]+.015*b, need[3]+.02*sin(tau*2*t)])


def walk_raw(f):
    m = w.moves[f % CYCLE]; a = tau*(f-w.first)/CYCLE       # 0 = the left foot is farthest in front
    mat = {b: M.Identity(4) for b in r.bones}
    hips = T(V((-.55*sin(a+.3), 0, -.45-.35*sin(2*a+.5))))@w.hips(f)@pivot(r.mid, ry(.035*sin(a+.3)))
    chest = T(hips@waist)@w.turned(m, 'Body', .8)@T(-waist)@pivot(waist, rx(.03+.02*sin(2*a-.4))@ry(-.045*sin(a-.1)))
    mat['Hips'], mat['Chest'] = hips, chest
    mat['Head'] = T(chest@neck)@w.turned(m, 'Head', .7)@T(-neck)
    for n in SIDES:
        mat.update(w.leg(n, f, hips))
    u, v = w.arm('.L', f, .42)
    S, E, W = rest['arm']['.L']; sh = chest@S; el = sh+u*(E-S).length; wr = el+v*(W-E).length
    r.fold(mat, '.L', wr, el-(sh+wr)/2)
    c3 = chest.to_3x3()
    r.hold(mat, chest@S_+c3@(G+V((-.3, .2+.5*sin(a+pi/2), .35*cos(2*a)+1.5))), V((.05, .02-.05*sin(a+.6), 1)), c3@V((-.8, .7, -.5)), .35, EDGE)
    return mat


NEED = None
def walking(f):
    global NEED
    if NEED is None:
        a = np.array([panels(walk_raw(i)) for i in range(CYCLE)]); a = np.maximum.reduce([np.roll(a, i, 0) for i in range(-2, 3)])
        for _ in range(4): a = (np.roll(a, 1, 0)+2*a+np.roll(a, -1, 0))/4
        NEED = a
    return finish(walk_raw(f), NEED[f % CYCLE])


HIT, BLOW = 45, 94
K = r.key
RAISED = K(hip=(-.4, .8, -.5), hipr=(0, 0, -.12), chest=(-.05, 0, -.16), head=(.03, 0, .22), g=(-1.4, -9.8, .2), d=(-.05, .06, 1), rp=(-.9, .5, -.8), l=(6.0, -2.4, -11.2), lp=(1, .6, -.2), lean=.5, edge=(-.5, -1, 0), fl=(5.0, -1.0, 0, .05, 0), fr=(-5.0, 2.0, 0, -.25, 0))
OVER = K(hip=(-.2, 1.3, -1.0), hipr=(-.04, 0, -.10), chest=(-.12, .04, .06), head=(.08, 0, .06), g=(3.4, -6.6, 11.6), d=(.80, .50, .34), rp=(-1, -.1, .1), l=(5.2, -6.0, -8.8), lp=(1, .5, -.4), lean=.6, edge=(-.1, -1, .35), fl=(5.0, -2.2, 0, .05, 0), fr=(-5.2, 3.0, 0, -.35, 0))
WIDE = K(hip=(-.3, -.4, -1.5), hipr=(.03, 0, -.22), chest=(.05, -.05, -.34), head=(.0, 0, .44), g=(-8.4, -6.4, -4.6), d=(-.62, -.14, .77), rp=(-.6, .9, -.3), l=(7.8, -1.6, -8.4), lp=(.6, 1, .1), lean=.5, edge=(.45, -.9, .2), fl=(5.0, -4.0, 0, .05, 0), fr=(-5.3, 3.2, 0, -.40, -.1))
FRONT = K(hip=(.2, -2.0, -2.0), hipr=(.07, 0, .10), chest=(.14, .02, .20), head=(-.14, 0, -.22), g=(-1.0, -12.2, -5.4), d=(.60, -.78, .05), rp=(-.8, .5, -.6), l=(7.6, 3.4, -9.4), lp=(.7, 1, .1), lean=.5, edge=(.8, .6, -.1), fl=(5.0, -5.0, 0, .05, 0), fr=(-5.3, 3.4, 0, -.40, -.32))
AWAY = K(hip=(.6, -1.7, -2.2), hipr=(.08, 0, .26), chest=(.16, .04, .46), head=(-.12, 0, -.46), g=(5.4, -10.4, -8.4), d=(.93, .16, -.16), rp=(-.8, .2, -.8), l=(7.4, 3.2, -9.6), lp=(.8, 1, .3), lean=.5, edge=(-.15, 1, -.1), fl=(5.0, -5.0, 0, .05, 0), fr=(-5.3, 3.4, 0, -.40, -.32))
BACK = K(hip=(.4, -.8, -1.0), hipr=(.03, 0, .08), chest=(.05, 0, .10), head=(-.03, 0, -.14), g=(-1.6, -11.4, -3.4), d=(-.10, -.22, 1), rp=(-.8, .5, -.6), l=(6.0, -.6, -11.2), lp=(.9, .9, 0), lean=.4, edge=(-1, -.6, 0), fl=(5.0, -2.2, 0, .02, 0), fr=(-5.0, 1.4, 0, -.2, 0))
KEYS = [(0, POSE, 's'), (14, RAISED, 's'), (29, OVER, 's'), (39, WIDE, 'i'), (HIT, FRONT, 'l'), (52, AWAY, 'o'), (60, dict(AWAY, hip=(.6, -1.5, -2.0)), 's'), (69, mix(AWAY, BACK, .45)|dict(g=(2.6, -12.4, -6.2)), 's'), (78, BACK, 's'), (BLOW, POSE, 's')]


def attack(f):
    m = r.solve(dict(play(KEYS, f), search='new' if f == 0 else 'on')); q = panels(m); fly = step(34, 44, f)*(1-step(50, 74, f))     # the cloth flies behind the turn
    return finish(m, [max(q[0], .22*fly), q[1]+.16*fly, max(q[2], .50*fly), q[3]+.30*fly])


GONE = 48
STRAIGHT = dict(POSE, hip=(0, 0, .15), chest=(-.05, 0, 0), head=(-.10, 0, 0), l=(4.4, -.4, -12.4))


def vanish(f):
    """0 he stands .. 48 gone"""
    a = step(0, 13, f)
    m = r.solve(mix(POSE, STRAIGHT, a)); m = finish(m, [x+.05*a*sin(f*.9) for x in panels(m)])
    thinner = 1-step(13, 25, f); stretch = 1+.04*step(12, 24, f)
    kx = max(.001, thinner)
    s = M.Diagonal((kx, kx, stretch if f < 25 else .001, 1))
    for b in m:
        m[b] = s@m[b]
    grow = step(3, 15, f); narrow = 1-step(24, 40, f); end = 1-step(41, 48, f)
    flick = 1+.06*sin(f*2.1)
    x = max(.001, (.25+.95*step(5, 15, f))*(.10+.90*narrow)*flick*(1 if f > 2 else 0)*max(.02, end)); z = max(.001, grow*(1.0+.12*(1-narrow))*(end if f > 41 else 1))
    m['Beam'] = T(V((0, .3, (1-end)*24)))@rz(.09*f)@M.Diagonal((x, x, z, 1))
    return m


r.bake((('Stand', REST, stand), ('Walk', CYCLE, walking), ('Attack', BLOW, attack), ('Teleport_Out', GONE, vanish), ('Teleport_In', GONE, lambda f: vanish(GONE-f))), scaled=('Hips', 'Beam'))
print('shaft aslant to the thumb, degrees: largest %.0f' % max(r.slants), [round(x) for x in r.slants[::6]])
r.measure()
r.crossing(('Metal_Hand.R',))
if '--check' not in sys.argv:
    r.save(base/'game/near/nole/Nole.glb', base/'nole/moves/Nole.blend', ground_units_per_second=w.rate/CYCLE*60, hit_at=HIT/60, gone_at=GONE/60)
if '--preview' in sys.argv:
    pick = sys.argv[sys.argv.index('--preview')+1:]
    jobs = [('stand_%d' % i, 'Stand', f, a, 10) for i, (f, a) in enumerate(((0, -20), (100, 150)))]+[('walk_%d' % i, 'Walk', i*CYCLE//4, a, 10) for i, a in enumerate((60, 60, 60, -20))]
    jobs += [('attack_%02d' % f, 'Attack', f, -25, 12) for f in (7, 14, 22, 29, 34, 39, 42, HIT, 52, 72)]+[('oben_%02d' % f, 'Attack', f, 30, 30) for f in (29, 39, HIT, 52)]
    jobs += [('weg_%02d' % f, 'Teleport_Out', f, -20, 10) for f in (6, 12, 17, 22, 30, 38, 44)]
    r.pictures(base/'nole/moves/frames', [j for j in jobs if not pick or j[0].split('_')[0] in pick], (520, 520), (0, -3, 23), 66)
