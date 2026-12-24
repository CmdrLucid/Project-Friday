"""The big bird of the intro: rig and clips on the shapes of big_bird.py.  Blender 5.2, factory startup.
Clips, 60 fps: Glide (240 loop: wings spread, finger feathers give, he looks round to his passenger and laughs), Flap (96 loop; the game holds three pictures for 32 frames each: spread, down, up with hanging hands; here they flow into each other, elbow, wrist and
feathers follow later and later).  Bone Seat = Nigel's place on the back, Goggles hang on a bone of their own (0 = on the forehead).  Writes big_bird/moves/Big_Bird.blend and game/near/big_bird/Big_Bird.glb.   -- --preview, -- --check"""
import sys
from pathlib import Path
from math import sin, cos, pi, tau, radians, atan2
import bpy
from mathutils import Vector as V, Matrix as M
sys.path.insert(0, str(Path(__file__).resolve().parent))
import big_bird as model
from figurekit import fill_palette
from rigkit import Rig, along, step, pivot, T, rx, ry, rz, SIDES
import figurekit as fk

bpy.ops.wm.read_factory_settings(use_empty=True)
base = model.out.parent
bird = model.make()
fill_palette(bird)
model.shine(bird)
J = model.JOINTS
H = model.HEAD
waist, neck = V((0, 6, 41)), V((0, -25, 42.5))
jaw = V((0, H.y-3.0, H.z-2.2))
mirror = lambda p, s: V((s*p.x, p.y, p.z))


def chain(x):
    """weights of the wing's three parts at the distance x from the middle"""
    e = step(J[1].x-5, J[1].x+5, x); w = step(J[2].x-3.5, J[2].x+4.5, x); r = 1-step(4, 9, x)
    return {'Chest': r, 'Wing1': (1-r)*(1-e), 'Wing2': (1-r)*e*(1-w), 'Wing3': (1-r)*e*w}


root = {}                                                 # where each feather is seated: it moves as one piece
names = {g.index: g.name for g in bird.vertex_groups}
for v in bird.data.vertices:
    g = names[v.groups[0].group]
    if g.startswith(('Prim', 'Sec', 'Cov')):
        root[g] = min(root.get(g, 999), abs(v.co.x)) if not g.startswith('Prim') else root.get(g, 999)
for g in list(root):
    if g.startswith('Prim'):
        i = int(g[6:]); root[g] = 46+13*((i-30)/9 if i >= 30 else i/9)
    elif g.startswith('Sec'):
        root[g] = 9+35.5*int(g[5:])/13


def skin(group, p):
    n = '.L' if p.x > 0 else '.R'
    if group.startswith('Lid'):
        return {'Lid'+n: 1}
    if group == 'Jaw':
        return {'Jaw': 1}
    if group in ('Goggles', 'Glass'):
        return {'Goggles': 1}
    if group.startswith(('Head', 'Eye', 'Beak', 'Crest', 'Lock', 'Beard')):
        return {'Head': 1}
    if group.startswith('Ruff'):
        h = step(-24, -35, p.y) if False else 1-step(-37, -26, p.y)
        return {'Head': h, 'Chest': 1-h}
    if group == 'Neck':
        h = 1-step(-36, -26, p.y)
        return {'Head': h, 'Chest': 1-h}
    if group.startswith('Tail'):
        a = step(20, 30, p.y); m = group[4:6]
        return {'Hips': 1-a, 'Tail': a*(1 if m == '.M' else .35), 'Tail'+m: a*(0 if m == '.M' else .65)} if m != '.M' else {'Hips': 1-a, 'Tail': a}
    if group.startswith('Foot'):
        return {'Feet'+('.L' if group == 'Foot1' else '.R'): step(12, 17, p.y), 'Hips': 1-step(12, 17, p.y)}
    if group.startswith(('Prim', 'Sec', 'Cov')):
        n = '.L' if '.L' in group else '.R'
        return {k if k == 'Chest' else k+n: x for k, x in chain(max(root[group], 9)).items()}
    if group.startswith('Arm'):
        n = group[3:]
        return {k if k == 'Chest' else k+n: x for k, x in chain(abs(p.x)).items()}
    if group.startswith('Shoulder'):
        return {'Chest': .65, 'Wing1'+group[8:]: .35}
    c = 1-step(-8, 14, p.y)                                # body, its tiles
    return {'Chest': c, 'Hips': 1-c}


eyes = {s: q for s, q in fk.EYES.items()}
extra = [('Lid'+n, V(eyes[s][0]), V(eyes[s][0])+eyes[s][1], 'Head') for n, s in SIDES.items()]
extra += [('Jaw', jaw, jaw+V((0, -6, -2)), 'Head'), ('Goggles', H+V((0, 0, 4)), H+V((0, -4, 5)), 'Head'), ('Seat', model.SEAT, model.SEAT+V((0, 0, 6)), 'Chest'), ('Tail', V((0, 24, 43)), V((0, 40, 43)), 'Hips')]
for n, s in SIDES.items():
    extra += [('Wing%d%s' % (i+1, n), mirror(J[i], s), mirror(J[i+1], s), 'Chest' if i == 0 else 'Wing%d%s' % (i, n)) for i in range(3)]
    extra += [('Tail'+n, V((s*1.5, 25, 43)), V((s*9, 45, 43)), 'Tail'), ('Feet'+n, V((s*5.5, 13, 34.5)), V((s*5.6, 25, 33)), 'Hips')]
r = Rig('Big_Bird', bird, dict(legs={}, arm={}, hands={}), V((0, 6, 38)), waist, neck, skin, extra)


# wing poses, degrees: raise, sweep back, twist (+ = front edge up) of shoulder, elbow, hand
SPREAD = ((5, 0, 2), (1, 0, 0), (2, 0, -1))
DOWN = ((-26, -7, -7), (-9, -4, -3), (-7, -5, -3))
UP = ((47, 6, 9), (-30, 9, 5), (-52, 16, 9))
KEYS = ((0, SPREAD), (32, DOWN), (64, UP), (96, SPREAD))
CYCLE = 96


def flow(f, part):
    """periodic, soft through the three poses of the game"""
    f %= CYCLE
    pose = [k[1][part] for k in KEYS[:3]]
    i = int(f//32); u = f/32-i
    a, b, c, d = (pose[(i+q) % 3] for q in (-1, 0, 1, 2))
    t = .50                                                # tension: the poses are reached, the way is round
    return [((2*u**3-3*u*u+1)*b[k]+(u**3-2*u*u+u)*t*(c[k]-a[k])+(-2*u**3+3*u*u)*c[k]+(u**3-u*u)*t*(d[k]-b[k])) for k in range(3)]


def turn(q, s):
    a, b, c = [radians(x) for x in q]
    return ry(-s*a)@rz(s*b)@rx(-c)


def build(chest, hips, wings, head=(0, 0, 0), jaw_=0., lid=(0., 0.), tail=(0, 0, 0), feet=0.):
    m = {b: M.Identity(4) for b in r.bones}
    m['Hips'] = hips; m['Chest'] = chest
    m['Seat'] = chest
    h = m['Head'] = T(chest@neck)@(chest.to_3x3().to_quaternion().slerp(M.Identity(3).to_quaternion(), .6).to_matrix().to_4x4()@rz(head[2])@rx(head[0])@ry(head[1]))@T(-neck)
    m['Goggles'] = h
    m['Jaw'] = h@pivot(jaw, rx(jaw_))
    for n, s in SIDES.items():
        c, u, _ = eyes[s]
        m['Lid'+n] = h@T(V(c))@M.Rotation(.75*lid[0 if s > 0 else 1], 4, u)@T(-V(c))
        p = chest
        for i in range(3):
            p = p@pivot(mirror(J[i], s), turn(wings[n][i], s)); m['Wing%d%s' % (i+1, n)] = p
        m['Tail'+n] = None
        m['Feet'+n] = hips@pivot(V((s*5.5, 13, 34.5)), rx(feet))
    t = m['Tail'] = hips@pivot(V((0, 24, 43)), rx(tail[0])@rz(tail[1]))
    for n, s in SIDES.items():
        m['Tail'+n] = t@pivot(V((s*1.5, 25, 43)), rz(-s*tail[2]))
    return m


def blink(f, at): return max(max(0, min(1, (f-b+4)/3)) if f < b else 1-step(b+1, b+7, f) for b in at)


def flap(f):
    a = tau*f/CYCLE
    lag = (0, 5, 10)
    w = {n: [flow(f-lag[i], i) for i in range(3)] for n in SIDES}
    lift = 1.9*sin(a-.35); pitch = .035*sin(a+.9)          # the body rises while the wings press down
    chest = T(V((0, .8*sin(a), lift)))@pivot(waist, rx(pitch))
    hips = T(V((0, .8*sin(a), lift)))@pivot(waist, rx(pitch*.3-.03*sin(a-.5)))
    return build(chest, hips, w, (-.05*sin(a+.6), 0, 0), .09+.05*sin(a), (0, 0), (.05+.09*sin(a-1.3), 0, .03+.05*sin(a-.4)), .06*sin(a-1.0))


REST = 240
def glide(f):
    a = tau*f/REST; lean = .05*sin(a)
    def part(i, s): return [SPREAD[i][0]+(1.6, 1.2, 2.6)[i]*sin(2*a-.7*i)+s*2.0*sin(a), SPREAD[i][1]+1.2*sin(2*a-1.0*i), SPREAD[i][2]+.9*sin(3*a+i+s)]
    w = {n: [part(i, s) for i in range(3)] for n, s in SIDES.items()}
    lift = .8*sin(2*a)
    look = step(62, 84, f)-step(140, 164, f)               # looks back over his left shoulder at the passenger, laughs
    laugh = look*(.16+.16*abs(sin(tau*(f-84)/26))) if 84 <= f <= 146 else .10*look
    chest = T(V((0, 0, lift)))@pivot(waist, ry(lean)@rx(.012*sin(2*a+1)))
    hips = T(V((0, 0, lift)))@pivot(waist, ry(lean*.7))
    return build(chest, hips, w, (.02*sin(2*a)-.06*look, .10*look, .62*look), .05+laugh, (blink(f, (30, 108, 200)), blink(f, (30, 44, 108, 200))), (.03*sin(2*a-1), -.05*sin(a-.5), .02+.03*sin(a)), .02*sin(2*a))


r.bake((('Glide', REST, glide), ('Flap', CYCLE, flap)))
r.measure(walk=None)
if '--check' not in sys.argv:
    r.save(base/'game/near/big_bird/Big_Bird.glb', base/'big_bird/moves/Big_Bird.blend')
if '--preview' in sys.argv:
    c = ((0, 4, 42), 172)
    jobs = [('flap_%02d' % f, 'Flap', f, -45, 28, *c) for f in (0, 16, 32, 48, 64, 80)]+[('vorn_%02d' % f, 'Flap', f, 0, 6, *c) for f in (0, 32, 48, 64)]
    jobs += [('glide_%03d' % f, 'Glide', f, -45, 28, *c) for f in (0, 110)]+[('kopf_%03d' % f, 'Glide', f, a, 10, (0, -40, 45), 40) for f, a in ((0, -30), (104, 60), (110, 20))]+[('schulter_64', 'Flap', 64, -60, 40, (8, -8, 48), 60)]
    r.pictures(base/'big_bird/moves/frames', jobs, (560, 440))
