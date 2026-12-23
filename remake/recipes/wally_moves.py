"""Wally, thinned, rig and clips on the shapes of wally.py (sprite graphic $22: walk, spear laid over the shoulder, dance on one leg with the hand at the head).  Blender 5.2, factory startup.
Clips, 60 fps: Stand (240: breath, blink, spear upright), Walk (Nigel's by lib/nigelwalk.py, stooped, his head nods like a pigeon's, the spear stays upright), Shoulder_Up (40) -> Shoulder (240 loop: spear on the right shoulder, head of it behind him),
Dance (72 loop: two hops on the left foot, right knee up, left hand behind the head).  Backwards from Shoulder to Stand: play Shoulder_Up in reverse.
-- --preview = pictures of every clip, -- --check = numbers only.  Writes wally/moves/Wally.blend and game/near/wally/Wally.glb."""
import sys
from pathlib import Path
from math import sin, cos, pi, tau, radians, exp
import bpy
from mathutils import Vector as V, Matrix as M
sys.path.insert(0, str(Path(__file__).resolve().parent))
import wally as model
from figurekit import fill_palette
from rigkit import Rig, thin, along, step, pivot, T, rx, ry, rz, SIDES

bpy.ops.wm.read_factory_settings(use_empty=True)
base = model.out.parent
STANDING = [q.copy() for q in model.paths[-1]]             # the arm of the standing model
man, spear, rest = model.make(hanging=True)
thin(man, {'Body': .5, 'Head': .5, 'Arm1': .6, 'Arm-1': .6, 'Leg1': .6, 'Leg-1': .6, 'Foot1': .55, 'Foot-1': .55, 'Hand.R': .55, 'Hand.L': .5, 'Beak': .7, 'Belt': .6})
fill_palette(man); fill_palette(spear)
model.metal(man, spear)
Z0 = rest['legs']['.L'][2].z-3.0                           # the figure was set down by this much
P = lambda x, y, z: V((x, y, z+Z0))
hipc, waist, neck = P(0, .6, 14.6), P(0, .55, 16.9), P(0, .2, 23.2)
eyes = rest['eyes']


def skin(group, p):
    z = p.z-Z0; x = abs(p.x); n = '.L' if p.x > 0 else '.R'
    if group.startswith('Lid'):
        return {'Lid.L' if group == 'Lid1' else 'Lid.R': 1}
    if group.startswith('Eye') or group in ('Head', 'Beak'):
        return {'Head': 1}
    if group in ('Body', 'Strap'):
        c = step(15.4, 18.6, z)
        q = along(p, P(0, .2, 23.0), P(0, -2.6, 25.2)) if group == 'Body' and x < 2.6 and z > 22.2 else 0      # neck
        h = step(.05, 1.0, q)
        u = .55*step(2.9, 4.9, x)*step(19.8, 21.4, z) if group == 'Body' else .25*step(2.4, 3.6, x)*step(20.5, 22, z)
        return {'Hips': 1-c, 'Chest': c*(1-h)*(1-u), 'Head': c*h*(1-u), 'Upper'+n: c*u}
    if group == 'Belt':
        return {'Hips': 1}
    if group == 'Trunks':                                  # short fur: its hem goes along with the thighs
        a = 1-step(13.0, 15.5, z); r = step(-1.0, 1.0, p.x)    # exactly like the skin below it
        return {'Hips': 1-a, 'Thigh.L': a*r, 'Thigh.R': a*(1-r)}
    n = '.R' if group.endswith(('-1', '.R')) else '.L'
    if group.startswith('Foot'):
        w = step(2.2, 3.5, z)
        return {'Foot'+n: 1-w, 'Shin'+n: w}
    if group.startswith('Anklet'):
        return {'Shin'+n: 1}
    if group.startswith('Leg'):
        H, K, A = rest['legs'][n]
        hip = step(13.0, 15.5, z); shin = step(-.18, .20, along(p, K, A)); foot = step(.86, 1.02, along(p, K, A))
        return {'Hips': hip, 'Thigh'+n: (1-hip)*(1-shin), 'Shin'+n: (1-hip)*shin*(1-foot), 'Foot'+n: (1-hip)*shin*foot}
    S, E, W = rest['arm'][n]
    if group.startswith('Cuff'):
        return {'Fore'+n: 1}
    if group.startswith('Hand'):
        h = step(-.02, .10, along(p, W, W+(W-E)))
        return {'Fore'+n: 1-h, 'Hand'+n: h}
    if group.startswith('Arm'):
        fore = step(-.24, .26, along(p, E, W)) if along(p, S, E) > .6 else 0
        hand = step(.88, 1.04, along(p, E, W)) if fore > .5 else 0
        sh = step(-.20, .14, along(p, S, E))
        return {'Chest': 1-sh, 'Upper'+n: sh*(1-fore), 'Fore'+n: sh*fore*(1-hand), 'Hand'+n: sh*fore*hand}
    raise KeyError(group)


extra = [('Lid'+n, eyes[s][0], eyes[s][0]+eyes[s][1]*1.0, 'Head') for n, s in SIDES.items()]
r = Rig('Wally', man, rest, hipc, waist, neck, skin, extra, spear)
w = r.nigel(base/'game/near/nigel_study/charm01/Nigel.glb')
CYCLE = w.CYCLE
REST = 240
BLINKS = (64, 171, 183)


def lids(m, q):
    """q 0 open .. 1 shut: the upper lid rolls down over the eyeball"""
    for n, s in SIDES.items():
        c, u, _ = eyes[s]
        m['Lid'+n] = m['Head']@T(c)@M.Rotation(.62*q, 4, u)@T(-c)
    return m


def blink(f, at=BLINKS): return max(max(0, min(1, (f-b+4)/3)) if f < b else 1-step(b+1, b+7, f) for b in at)


S_, E_, W_ = rest['arm']['.R']
UP = V((.05, .05, 1)).normalized()
f_ = (STANDING[2]-STANDING[1]).normalized()
kn_, th_ = rest['hands']['.R']; q_ = rest['grip']-W_         # fist seen from the wrist, turned from the hanging into the standing arm
a_, b_ = UP-f_*UP.dot(f_), kn_.cross(th_)
G = STANDING[2]-STANDING[0]+f_*q_.dot(kn_)+a_.normalized()*q_.dot(th_)+f_.cross(a_.normalized())*q_.dot(b_)
L_ = rest['arm']['.L'][2]-rest['arm']['.L'][0]
G = G+V((-.35, 0, 0))
POSE = r.key(hip=(.25, 0, -.18), hipr=(0, -.03, 0), chest=(.03, .03, 0), g=tuple(G), d=(-.085, .02, 1), rp=(-.7, .8, -.5), l=tuple(L_), lp=(.8, .9, -.1))


def stand(f):
    t = (f % REST)/REST; b = step(0, .42, t)-step(.46, 1, t); q = dict(POSE)
    q['hip'] = (.25+.10*sin(tau*t), 0, -.18-.10*b); q['chest'] = (.03-.030*b, .03+.010*sin(tau*t), .012*sin(tau*t+1))
    q['head'] = (.028*b, .018*sin(tau*t), .07*sin(tau*t+.5)+.03*sin(2*tau*t)); q['headp'] = (0, -.10*b, .05*b)
    q['l'] = tuple(L_+V((.05*b, -.05*b, .10*b)))
    return lids(r.solve(q), blink(f % REST))


def walking(f):
    m = w.moves[f % CYCLE]; a = tau*(f-w.first)/CYCLE       # 0 = the left foot is farthest in front
    mat = {b: M.Identity(4) for b in r.bones}
    hips = T(V((-.16*sin(a+.3), 0, 0)))@w.hips(f)
    chest = T(hips@waist)@w.turned(m, 'Body', .8)@T(-waist)@pivot(waist, rx(.05)@ry(-.03*sin(a+.3)))
    mat['Hips'], mat['Chest'] = hips, chest
    nod = cos(2*a-.9)                                      # twice per cycle the head darts forward, then waits while the body follows
    level = chest.to_3x3().to_quaternion().slerp(M.Identity(3).to_quaternion(), .7).to_matrix()
    mat['Head'] = T(chest@neck+V((0, -.42*nod-.1, .10*nod)))@(level@rx(-.05*nod+.03).to_3x3()).to_4x4()@T(-neck)
    for n in SIDES:
        mat.update(w.leg(n, f, hips))
    u, v = w.arm('.L', f, .20)
    S, E, W = rest['arm']['.L']; sh = chest@S; el = sh+u*(E-S).length; wr = el+v*(W-E).length
    r.fold(mat, '.L', wr, el-(sh+wr)/2)
    c3 = chest.to_3x3()
    r.hold(mat, chest@S_+c3@(G+V((-.2, .25+.45*sin(a+pi/2), .30*cos(2*a)))), V((-.09, .03-.07*sin(a+.6), 1)), c3@V((-.7, .8, -.5)), .35)
    return lids(mat, 0)


# spear on the right shoulder: fist before the breast, shaft over the shoulder, head behind him (sprite frame 1 / 5)
OVER = V((.02, .85, .56)).normalized()
ONSH = r.key(hip=(.55, .1, -.22), hipr=(0, -.07, .06), chest=(-.05, .06, -.05), head=(.05, -.04, .10), g=(-.45, -5.75, -1.12), d=tuple(OVER), rp=(-.75, .35, -1), l=(2.9, .6, -10.6), lp=(.7, 1, 0), fl=(3.1, .9, 0, .10, 0), fr=(-3.2, -1.2, 0, -.16, 0))


def mix(a, b, t):
    o = {}
    for q in a:
        if isinstance(a[q], tuple): o[q] = tuple(u+(v-u)*t for u, v in zip(a[q], b[q]))
        else: o[q] = a[q] if t < .5 else b[q]
    return o


LIFT = r.key(**dict(mix(POSE, ONSH, .5), g=(-1.3, -6.2, -1.2), d=(-.10, .10, 1), chest=(-.03, .05, .06)))


def play(keys, f):
    for (f0, a, _), (f1, b, e) in zip(keys, keys[1:]):
        if f <= f1:
            t = min(1, max(0, (f-f0)/(f1-f0))); return mix(a, b, {'s': t*t*(3-2*t), 'i': t*t, 'o': 1-(1-t)**2, 'l': t}[e])
    return keys[-1][1]


def shoulder_up(f): return lids(r.solve(play([(0, POSE, 's'), (15, LIFT, 's'), (32, dict(ONSH, g=(-.45, -5.75, -1.05), hip=(.55, .1, -.42)), 's'), (40, ONSH, 's')], f)), 0)


def shoulder(f):
    t = (f % REST)/REST; b = step(0, .42, t)-step(.46, 1, t); q = dict(ONSH)
    q['chest'] = (-.05-.028*b, .06+.02*sin(tau*t), -.05); q['hip'] = (.55+.12*sin(tau*t), .1, -.22-.08*b)
    look = step(.18, .26, t)-step(.52, .60, t)             # looks round once, bored
    q['head'] = (.05+.02*b, -.04-.05*look, .10+.42*look-.30*(step(.66, .72, t)-step(.90, .97, t))); q['l'] = (2.9+.1*b, .6, -10.6+.12*b)
    q['d'] = tuple((OVER+V((0, 0, .03*sin(tau*2*t)))).normalized())
    return lids(r.solve(q), blink(f % REST, (30, 47, 128, 200)))


# the dance: stands on his left foot, right knee drawn up, left hand behind the head, spear up in the right hand
HOP = 36


def dance(f):
    h = (f % (2*HOP))/HOP; t = h % 1; side = sin(pi*h)     # one hop takes HOP frames; side = sways once per loop
    air = max(0, sin(pi*(t-.22)/.56)) if .22 < t < .78 else 0
    dip = exp(-((t-.06)/.10)**2)+exp(-((t-1.06)/.10)**2)+.8*exp(-((t-.90)/.09)**2)+.8*exp(-((t+.10)/.09)**2)
    turn = .16*sin(pi*h*1.0+pi/2)
    q = r.key(hip=(1.7, .2, -.5-1.0*min(1, dip)+2.3*air), hipr=(-.05, .10+.03*side, turn*.5), chest=(-.06+.07*dip, -.16-.05*side, turn), head=(.06-.08*dip, .12, -.10-turn), headp=(0, -.15*dip, 0),
              fl=(2.1, .9, 2.0*air, .12, .34*air), fr=(-2.5, -2.7-.3*air, 7.2+.5*dip+1.5*air, -.30, .42+.2*air), knee=(-.12, -1, 0), kneer=(-1.5, -1, .5),
              g=(-5.6, -3.9, -1.8+.7*dip), d=(.10-.05*side, .05, 1), rp=(-.9, .5, -.6), l=(2.5, .5, 5.7-.25*dip), lp=(1, .10, .2))
    return lids(r.solve(q), 1 if t < .1 or t > .93 else 0 if t < .85 else (t-.85)/.08)


r.bake((('Stand', REST, stand), ('Walk', CYCLE, walking), ('Shoulder_Up', 40, shoulder_up), ('Shoulder', REST, shoulder), ('Dance', 2*HOP, dance)))
r.measure()
r.crossing()
if '--check' not in sys.argv:
    r.save(base/'game/near/wally/Wally.glb', base/'wally/moves/Wally.blend', ground_units_per_second=w.rate/CYCLE*60)
if '--preview' in sys.argv:
    jobs = [('stand_%d' % i, 'Stand', f, a, 12) for i, (f, a) in enumerate(((0, -20), (64, 45), (100, 150)))]
    jobs += [('walk_%d' % i, 'Walk', i*CYCLE//6, 60, 10) for i in range(6)]
    jobs += [('up_%d' % i, 'Shoulder_Up', f, -35, 12) for i, f in enumerate((8, 15, 24))]+[('shoulder_%d' % i, 'Shoulder', f, a, 12) for i, (f, a) in enumerate(((0, -35), (90, 45), (0, 150)))]
    jobs += [('dance_%d' % i, 'Dance', f, -25, 12) for i, f in enumerate((0, 8, 18, 28, 36, 54))]
    jobs += [('danceside_0', 'Dance', 18, -80, 10), ('danceside_1', 'Dance', 4, 40, 10), ('hose_0', 'Walk', 16, 40, 6, (0, 0, 12), 18), ('hose_1', 'Walk', 28, -40, 6, (0, 0, 12), 18), ('hose_2', 'Walk', 0, 150, 6, (0, 0, 12), 18),
             ('ellbogen_0', 'Shoulder', 0, -70, 10, (-5, 0, 19), 16), ('ellbogen_1', 'Shoulder', 0, 200, 10, (-5, 0, 19), 16), ('hals_0', 'Walk', 6, 70, 10, (0, -2, 24), 18)]
    r.pictures(base/'wally/moves/frames', jobs)
