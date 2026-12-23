"""Ink, thinned, rig and clips on the shapes of ink.py (sprite graphic $21: floats and bobs, right fist raised).  Blender 5.2, factory startup.
Clips, 60 fps: Stand (180: he sinks and rises by 3 units as in the sprite (29 / 33 px), head, horns and fists follow late, blink), Walk (96: he floats ahead leaning, arms trail and row a little; no ground speed of its own), Arm_Up (30) -> Arm_Raised (96 loop:
right fist beside the head, shaken three times).  The puffs of steam over the horns belong to the game (nodes are the bones Horn.L / Horn.R).  Shadow and height come from the clip, the origin stays on the ground.
-- --preview, -- --check as in wally_moves.py.  Writes ink/moves/Ink.blend and game/near/ink/Ink.glb."""
import sys
from pathlib import Path
from math import sin, cos, pi, tau
import bpy
from mathutils import Vector as V, Matrix as M
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ink as model
from figurekit import fill_palette
from rigkit import Rig, thin, along, step, pivot, T, rx, ry, rz, turn3, SIDES

bpy.ops.wm.read_factory_settings(use_empty=True)
base = model.out.parent
man, rest = model.make()
thin(man, {'Head': .5, 'Arm1': .6, 'Arm-1': .6, 'Hand.R': .55, 'Hand.L': .55, 'Metal_Ball': .75, 'Spike1': .5, 'Spike-1': .5})
fill_palette(man)
model.metal(man)
C = model.C
hipc, waist, neck = C-V((0, 0, 4)), V(C), C+V((0, -4.0, 5.0))
eyes, horns = rest['eyes'], rest['horns']


def skin(group, p):
    n = '.L' if p.x > 0 else '.R'
    if group.startswith('Lid'):
        return {'Lid'+n: 1}
    if group.startswith('Horn'):
        a, b = horns[1 if p.x > 0 else -1]; h = step(.02, .55, along(p, a, b))
        return {'Head': 1-h, 'Horn'+n: h}
    if group.startswith('Eye') or group == 'Head':
        return {'Head': 1}
    if group.startswith(('Metal_Ball', 'Metal_Collar')):
        return {'Chest': 1}
    S, E, W = rest['arm'][n]
    if group.startswith(('Metal_Bell', 'Spike')):
        return {'Fore'+n: 1}
    if group.startswith('Hand'):
        h = step(-.02, .12, along(p, W, W+(W-E)))
        return {'Fore'+n: 1-h, 'Hand'+n: h}
    if group.startswith('Arm'):
        q = (p-E).dot(((E-S).normalized()+(W-E).normalized()).normalized())     # the plane that halves the elbow: it is bent at rest
        fore = step(-1.5, 1.5, q)
        return {'Upper'+n: 1-fore, 'Fore'+n: fore}
    raise KeyError(group)


extra = [('Lid'+n, eyes[s][0], eyes[s][0]+eyes[s][1], 'Head') for n, s in SIDES.items()]+[('Horn'+n, horns[s][0], horns[s][1], 'Head') for n, s in SIDES.items()]
r = Rig('Ink', man, rest, hipc, waist, neck, skin, extra)
r.roll = True
r.FREE = {'.L': 53., '.R': 53.}
W0 = {n: q[2]-q[0] for n, q in rest['arm'].items()}
POLE = {n: q[1]-(q[0]+q[2])/2 for n, q in rest['arm'].items()}


def finish(m, lid=0., horn=(0., 0.)):
    for n, s in SIDES.items():
        c, u, _ = eyes[s]
        m['Lid'+n] = m['Head']@T(c)@M.Rotation(.70*lid, 4, u)@T(-c)
        m['Horn'+n] = m['Head']@pivot(horns[s][0], rx(horn[0])@ry(s*horn[1]))
    return m


def pose(up=0., lean=0., tilt=0., turn=0., head=(0, 0, 0), l=(0, 0, 0), rr=(0, 0, 0), ahead=0., rp=None, arm=0.):
    """up = higher than at rest, l / rr = wrists beside their place at rest (ball's frame), arm 0 .. 1 = right fist raised"""
    q = r.key(hip=(0, ahead, up), chest=(lean, tilt, turn), head=head, l=tuple(W0['.L']+V(l)), lp=tuple(POLE['.L']))
    w0, p0 = W0['.R']+V(rr), POLE['.R']
    if arm:
        a = arm
        w1, p1 = V((-6.6, -3.2, 10.4))+V(rr), V((-1, .35, -.25))*4
        mid = V((-9.6, -4.4, 2.6))                         # on its way the fist swings out round the ball
        q['r'] = tuple(w0*(1-a)**2+mid*2*a*(1-a)+w1*a*a); q['rp'] = tuple(p0.lerp(p1, a))
    else:
        q['r'], q['rp'] = tuple(w0), tuple(p0)
    return r.solve(q)


REST, FLY, UPS, HOLD = 180, 96, 30, 96
BLINKS = (40, 126, 138)
def blink(f, at=BLINKS): return max(max(0, min(1, (f-b+4)/3)) if f < b else 1-step(b+1, b+7, f) for b in at)
def bob(a): return 1.5-1.5*cos(a)                          # 0 .. 3 units


def stand(f):
    a = tau*f/REST; v = sin(a); late = -cos(a-.9)          # v = speed upwards
    return finish(pose(bob(a), .02*v, .025*sin(a+1), 0, (-.03*v, 0, .05*sin(a+.5)), (.15*v, 0, -.75*sin(a-.35)), (-.15*v, 0, -.75*sin(a-.35))), blink(f % REST), (-.07*sin(a-.6), -.05*sin(a-.6)))


def walking(f):
    a = tau*f/FLY; v = sin(a); row = sin(a+.6)
    return finish(pose(.6+.9*bob(a)*.7, .20+.03*v, .05*sin(a), 0, (-.18-.03*v, 0, -.04*sin(a)), (.3, 1.7+.8*row, .3-.6*v), (-.3, 1.7-.8*row, .3-.6*v)), 0, (-.16-.05*v, -.03*v))


def raised(f):
    """fist up; three shakes, then a rest"""
    a = tau*f/HOLD; k = step(0, 6, f)*(1-step(54, 66, f)) if f < HOLD else 0; s = sin(tau*3*f/60)*k
    return finish(pose(bob(a), -.05+.02*sin(a), -.07, .06*s, (.02, .04, -.12-.05*s), (.1, 0, -.6*sin(a-.35)), (.55*s, -1.0*abs(s), .9*s), arm=1.), 0, (-.06*sin(a-.6), .03*s))


def arm_up(f):
    t = f/UPS; a = step(.05, .85, t); over = sin(pi*step(.6, 1, t))*.5
    m0 = dict(lean=-.05*a, tilt=-.07*a+.05*sin(pi*t), head=(.02*a, .04*a, -.12*a), l=(.1*a, 0, .6*sin(.35)*(1 if a >= 0 else 0)), rr=(0, 0, .75*sin(.35)*(1-a)+over))
    return finish(pose(0, turn=.10*sin(pi*t), arm=a, **m0), 0, (.07*sin(.6)*(1-a)+.06*sin(.6)*a-.10*sin(pi*t), .05*sin(.6)*(1-a)))


r.bake((('Stand', REST, stand), ('Walk', FLY, walking), ('Arm_Up', UPS, arm_up), ('Arm_Raised', HOLD, raised)))


low = {}
def clear(name, f, p, mt):                                # fists and forearms must not dip into the ball
    c = mt['Chest']@C; k = [i for i, g in enumerate(r.kind) if g.startswith(('Hand', 'Metal_Bell', 'Spike'))]
    d = min((V(p[i])-c).length for i in k[::3])-model.R
    low[name] = min(low.get(name, (99, 0)), (round(d, 2), f))
r.measure(walk=None, extra=clear)
print('nearest to the ball', low)
if '--check' not in sys.argv:
    r.save(base/'game/near/ink/Ink.glb', base/'ink/moves/Ink.blend')
if '--preview' in sys.argv:
    jobs = [('stand_%d' % i, 'Stand', f, -20, 10) for i, f in enumerate((0, 41, 90, 135))]+[('walk_%d' % i, 'Walk', f, a, 10) for i, (f, a) in enumerate(((0, 60), (24, 60), (60, -20), (72, 150)))]
    jobs += [('up_%d' % i, 'Arm_Up', f, -20, 10) for i, f in enumerate((6, 13, 19, 30))]+[('raised_%d' % i, 'Arm_Raised', f, a, 10) for i, (f, a) in enumerate(((5, -20), (15, -20), (15, 160), (48, 45)))]
    r.pictures(base/'ink/moves/frames', jobs, (560, 480), (0, -1, 16), 46)
