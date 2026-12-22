"""Orc (entity types 4 yellow, 5 dark red, 6 light red; sprite graphic $13).  Static Blender 5.2 game mesh, three colour files.
Build with factory startup.  Options after --:  --preview (pictures of the exported GLB), --only yellow.
Read on the sprite (stand, walk, blow, front and back): bent back with a high hump, head low in front of the chest, violet skullcap
with two horns, pink eyes, one shoulder plate and the AXE on HIS LEFT, strap from the left shoulder to the right hip, ragged kilt,
bands with studs on arms and ankles, bare feet.  The sprite is cut off at 32 pixels, the left arm is completed from the walk frame.
The axe (user 2026-12-22): pale fan blade on one side of the handle, round golden weight on the other, blow frames 2.0 / 3.1.
Units: 1 px across = 0.707, 1 px of height = 0.8165 (view 45 degrees round, 30 down).  Front is -Y, soles at z = 0.
"""
import os
import sys
from pathlib import Path
from math import sin, cos, sqrt, pi, tau, radians
import bpy
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'lib'))
from joints import check_arm
from friday import model02 as sculpt
from friday.model02 import body, line, egg, patch, X, Y, Z
import old_man

base = Path(os.environ.get('LANDSTALKER_REMAKE_ASSETS', Path.home()/'.landstalker_remake/assets'))
out, game = base/'orc', base/'game/near/orc'
sides = (-1, 1)
# skin, warm skin, crease, cloth, dark cloth, light cloth, strap / stripes, strap edge, eye
COLOURS = {
    'yellow':    ('dd9a30', 'd47f35', '7d4316', '5136b4', '35227e', '7a62d6', '4f7775', '86a8a2', 'ee5f8c'),
    'dark_red':  ('842a22', '7a231d', '3f1512', '1d6540', '0f4029', '3f8f62', '4f7775', '86a8a2', 'eda22e'),
    'light_red': ('dd5a33', 'cf4a32', '7c3520', '2f7ba0', '1d5676', '5ba6c8', '6fb2ea', 'a9d4f5', 'eda22e'),
}
ivory, blade, steel, dark, wood, bark = 'f8e3bf', 'c4c3bd', 'd3d8d8', '2a1518', '99602c', '623719'


def smooth(t):
    t = max(0, min(1, t))
    return t*t*(3-2*t)


def limb(c, pts, n=16, k=3, axis=X):
    """Tube through (x, y, z, r) with round ends."""
    a, b = V(pts[0][:3]), V(pts[1][:3])
    y, z = V(pts[-2][:3]), V(pts[-1][:3])
    d, e = (a-b).normalized(), (z-y).normalized()
    r, q = pts[0][3], pts[-1][3]
    line(c, [(*(a+d*r), 0), (*(a+d*r*.7), r*.71), *pts, (*(z+e*q*.7), q*.71), (*(z+e*q), 0)], axis, n, k)


class Skin:
    """Everything built inside the block melts into one surface; .tree is its shape for seating other parts."""
    def __init__(self, cell, rounds, triangles):
        self.args = dict(cell=cell, rounds=rounds, triangles=triangles)
    def __enter__(self):
        self.v, self.f = len(sculpt.mesh.coords), len(sculpt.mesh.faces)
        return self
    def __exit__(self, *error):
        if error[0]:
            return
        old_man.fuse(self.v, self.f, **self.args)
        co = sculpt.mesh.coords[self.v:]
        self.tree = BVHTree.FromPolygons(co, [[i-self.v for i in f] for f in sculpt.mesh.faces[self.f:]])
    def hit(self, p, d):
        h = self.tree.ray_cast(V(p), V(d).normalized())
        if h[0] is None:
            raise ValueError(('no surface', p, d))
        return h[0], h[1]
    def front(self, x, z, lift=0):
        return self.hit((x, -40, z), Y)[0]-Y*lift


def torso():
    sculpt.group = 'Body'
    global trunk
    with Skin(.2, 9, 5200) as trunk:
        egg(skin, (0, 1.3, 11.6), (5.3, 4.3, 3.5), n=24, r=14)
        egg(skin, (0, -.8, 15.3), (6.0, 5.1, 4.3), n=24, r=14)
        egg(skin, (0, .4, 19.6), (7.5, 5.2, 5.6), n=26, r=16)
        egg(skin, (0, 2.9, 22.7), (6.9, 4.4, 5.3), (.25, 0, 0), 26, 16)
        for s in sides:
            egg(skin, (s*3.0, -3.3, 19.4), (3.7, 1.8, 2.4), (.1, 0, s*.25), 18, 12)         # chest
            egg(skin, (s*3.6, 5.0, 22.2), (2.9, 1.9, 4.0), (.2, s*-.35, 0), 18, 12)         # shoulder blades
            egg(skin, (s*5.0, 1.2, 18.9), (2.2, 3.1, 3.9), (0, s*.3, 0), 18, 12)            # sides of the back
            limb(skin, [(s*2.4, 1.4, 26.0, 2.2), (s*5.4, .9, 25.0, 2.5), (s*7.4, .7, 23.3, 2.6)])
    # Navel and the folds of the belly.
    egg(crease, trunk.front(0, 14.75, -.03), (.34, .12, .42))


def arms():
    # Right arm bent, fist in front of the body.  Left arm hangs and carries the club.
    global paths, limbs
    limbs = {}
    paths = {-1: [V((-7.9, .5, 22.4)), V((-11.1, .7, 16.9)), V((-10.6, -5.2, 14.5))],
             1: [V((7.9, .5, 22.4)), V((11.7, 1.6, 16.8)), V((11.7, .7, 11.4))]}
    for s in sides:
        sculpt.group = 'Arm'+str(s)
        a, e, w = paths[s]
        out_ = V((s, 0, 0))
        with Skin(.17, 7, 2500) as limbs[s]:
            egg(skin, a+out_*.5+Z*.1, (3.6, 3.5, 3.7), n=20, r=14)
            u = e-a
            limb(skin, [(*(a+u*.2), 2.9), (*(a+u*.55), 2.55), (*(a+u*.86), 2.05), (*e, 2.0)])
            egg(skin, a+u*.55-Y*1.0+out_*.1, (1.9, 1.9, 2.7), (0, -s*.45, 0), 18, 12)
            egg(skin, a+u*.5+Y*1.1+out_*.5, (1.8, 1.7, 2.8), (0, -s*.45, 0), 18, 12)
            u = w-e
            limb(skin, [(*e, 2.0), (*(e+u*.28), 2.55), (*(e+u*.55), 2.25), (*(e+u*.85), 1.65), (*w, 1.5)], axis=X if s < 0 else Y)
            egg(skin, e+u*.3+out_*.5, (1.9, 2.0, 2.0), n=18, r=12)


def cuff(p, d, tree, width, studs, up, group, least=.5):
    """Band round a limb, direction d, as wide as the limb measured there, with silver studs."""
    sculpt.group = group
    d = V(d).normalized()
    u = (V(up)-d*V(up).dot(d)).normalized()
    v = d.cross(u)
    K = 24
    reach = []
    for i in range(K):
        n = u*cos(tau*i/K)+v*sin(tau*i/K)
        far = [6-h[3] for h in (tree.ray_cast(V(p)+d*(o*width)+n*6, -n) for o in (-.8, 0, .8)) if h[0] and h[3] < 6]
        reach.append(max(far+[least]))
    for _ in range(2):
        reach = [(reach[i-1]+2*reach[i]+reach[(i+1) % K])/4 for i in range(K)]
    rows = []
    prof = [(-1, -.35), (-1.0, .12), (-.86, .30), (-.62, .34), (-.5, .20), (.5, .20), (.62, .34), (.86, .30), (1.0, .12), (1, -.35)]
    for h, k in prof:
        c = cloth if abs(h) < .55 else navy
        rows.append((c, [V(p)+d*(h*width)+(u*cos(tau*i/K)+v*sin(tau*i/K))*(reach[i]+k) for i in range(K)]))
    # One colour per strip, the texture strips must not mix inside a face.
    for a, b in zip(rows, rows[1:]):
        c = cloth if a[0] == b[0] == cloth else navy
        sculpt.mesh.surface([[sculpt.vertex(q, c) for q in a[1]], [sculpt.vertex(q, c) for q in b[1]]])
    for i in range(studs):
        t = tau*(i+.5)/studs
        n = u*cos(t)+v*sin(t)
        q = V(p)+n*(reach[int(K*(i+.5)/studs) % K]+.16)
        line(steel, [(*q, .46), (*(q+n*.16), .44), (*(q+n*.5), .24), (*(q+n*.82), 0)], d, 10, 1)


def hand(wrist, along, forward, back, hole, group):
    """Closed hand round a grip, grown out of the wrist.  along = grip towards the thumb, forward = direction of the forearm,
    back = back of the hand.  Returns the centre of the grip, which follows from the wrist (never place it by itself)."""
    sculpt.group = group
    a, f = V(along).normalized(), V(forward).normalized()
    g = (f-a*f.dot(a)).normalized()
    e = V(back)
    e = (e-a*e.dot(a)-g*e.dot(g)).normalized()
    R = hole+.66
    c = V(wrist)+g*3.0-e*(R*.75)
    side = 1 if group.endswith('L') else -1
    check_arm(group, side, *paths[side], g, a, hand_root=c-g*3.0+e*(R*.75))
    at = lambda o, t, r=R: c+a*o+(e*cos(t)+g*sin(t))*r
    pos = lambda o, f, b: c+a*o+g*f+e*b           # along the grip, towards the knuckles, towards the back of the hand
    spread = (1.72, .60, -.54, -1.60)              # index .. little finger
    thick = (.72, .77, .73, .62)
    with Skin(.12, 5, 1300):
        # Back of the hand: narrow at the wrist, broad at the knuckles.
        line(skin, [(*(V(wrist)-f*1.3), 0), (*(V(wrist)-f*1.0), 1.4, 1.35), (*wrist, 1.5, 1.42), (*pos(0, -2.1, R*.85), 1.68, 1.3), (*pos(.02, -1.2, R+.1), 2.05, 1.12),
                    (*pos(.05, -.3, R+.28), 2.3, .86), (*pos(.05, .35, R+.22), 2.2, .6), (*pos(.05, .7, R), 0)], a, 20, 4)
        for o, q in zip(spread, thick):            # tendons running into the knuckles
            limb(skin, [(*pos(o*.7, -1.5, R+.12), .62), (*pos(o*.95, -.35, R+.42), q*.9)], 12, 3, a)
        limb(skin, [(*pos(.75, -2.2, R*.55), .95), (*pos(1.7, -1.65, R*.45), 1.05)], 14, 3, e)      # ball of the thumb
    if hole < .3:            # an empty fist has no hole
        egg(skin, c, (2.0, R+.15, R+.15), Matrix((a, g, e)).transposed().to_euler(), 14, 10)
    for o, q in zip(spread, thick):
        with Skin(.1, 4, 330):
            limb(skin, [(*pos(o, -.25, R+.42), q*1.06), (*at(o, .50, R+.42), q*1.08), (*at(o, 1.05, R+.22), q*.95), (*at(o, 1.65, R+.25), q*1.0),
                        (*at(o, 2.35, R+.1), q*.93), (*at(o, 2.95, R+.08), q*.93), (*at(o, 3.55, R), q*.82)], 14, 3, a)
        n = (at(o, 3.2, 1)-at(o, 3.2, 0)).normalized()
        egg(ivory, at(o, 3.2, R+.04)+n*q*.86, (q*.62, .17, q*.62), n.to_track_quat('Y', 'Z').to_euler(), 12, 7)
    # The thumb lies over the grip and closes on the index finger.
    with Skin(.1, 4, 420):
        limb(skin, [(*pos(1.55, -2.0, R*.55), .98), (*pos(2.35, -1.95, -.05), .84), (*pos(2.62, -1.65, -R*.85), .80), (*pos(2.3, -.75, -R-.62), .74), (*pos(1.85, .05, -R-.85), .62)], 14, 3, a)
    n = (-e*.9+a*.45).normalized()
    egg(ivory, pos(1.95, -.15, -R-.80)+n*.58, (.46, .16, .52), n.to_track_quat('Y', 'Z').to_euler(), 12, 7)
    return c


def legs():
    global ankles
    ankles = {}
    global shanks
    shanks = {}
    for s in sides:
        dy = -1.3 if s < 0 else 1.0        # right foot in front
        sculpt.group = 'Leg'+str(s)
        x = s*4.1
        ankles[s] = V((x, 1.2+dy, 3.0))
        with Skin(.17, 6, 1500) as shanks[s]:
            limb(skin, [(s*3.1, 1.0+dy*.2, 11.4, 3.2), (s*3.8, .1+dy*.6, 9.0, 3.15), (x, -.5+dy, 6.9, 2.6), (x, .3+dy, 5.0, 2.45),
                        (x, 1.1+dy, 3.4, 1.95), (x, 1.2+dy, 2.3, 1.9)])
            egg(skin, (x, -1.7+dy, 7.0), (1.75, 1.3, 1.6), n=16, r=11)
            egg(skin, (x+s*.2, 1.7+dy, 5.6), (1.95, 1.7, 2.1), n=16, r=11)
        sculpt.group = 'Foot'+str(s)
        turn = Matrix.Rotation(s*.2, 3, 'Z')
        at = lambda px, py, pz: V((x, 1.2+dy, 0))+turn@V((px, py, pz))
        with Skin(.14, 6, 1500) as sole:
            p = lambda px, py, pz, r, q: (*at(px, py, pz), r, q)
            line(skin, [p(0, 2.5, 1.2, 0, 0), p(0, 2.0, 1.25, 1.35, 1.1), p(0, 1.0, 1.45, 1.85, 1.4), p(0, -.6, 1.6, 2.05, 1.5),
                        p(0, -2.2, 1.3, 2.35, 1.22), p(0, -3.8, 1.0, 2.6, .95), p(0, -4.8, .85, 2.3, .78), p(0, -5.4, .8, 0, 0)], X, 18, 4)
            limb(skin, [(*at(0, .2, 1.7), 1.75), (*at(0, 0, 3.0), 1.85)])
            for j, (tx, ty, r) in enumerate([(-1.75, -5.15, 1.02), (-.35, -5.6, .84), (.85, -5.4, .78), (1.95, -4.85, .72)]):
                limb(skin, [(*at(s*tx*.95, ty+1.5, r), r*.9), (*at(s*tx, ty, r*.98), r)], 14, 3)
        for tx, ty, r in [(-1.75, -5.15, 1.02), (-.35, -5.6, .84), (.85, -5.4, .78), (1.95, -4.85, .72)]:
            egg(ivory, at(s*tx, ty-r*.70, r*1.28), (r*.56, r*.42, r*.34), (.55, 0, s*.2), 12, 8)


def kilt():
    sculpt.group = 'Kilt'
    n = 72
    def reach(t, z):     # how far the body comes out here
        d = V((sin(t), -cos(t), 0))
        far = 0
        for tree in (trunk.tree, shanks[-1].tree, shanks[1].tree):
            h = tree.ray_cast(V((0, .5, z))+d*20, -d)
            if h[0] and h[3] < 20:
                far = max(far, 20-h[3])
        return far
    top = [max(reach(tau*i/n, z) for z in (13.7, 14.2, 14.7)) for i in range(n)]
    hips = [max(reach(tau*i/n, z)*k for z, k in ((13, 1), (11.5, 1), (10, 1), (8.6, 1), (7.6, 1), (7, 1))) for i in range(n)]
    for _ in range(3):
        top = [max(top[i], (top[i-1]+top[(i+1) % n])/2) for i in range(n)]
        hips = [max(hips[i], (hips[i-1]+hips[(i+1) % n])/2) for i in range(n)]
    def pick(row, t):
        k = (t % tau)/tau*n
        i = int(k)
        return row[i % n]*(1-k+i)+row[(i+1) % n]*(k-i)
    def ring(t, u):      # u 0 = belt, 1 = hem
        fold = smooth(u*1.3)*(.34*cos(9*t+.6)+.17*cos(14*t+2))
        w, h = 6.0+1.35*smooth(u), 5.35+1.25*smooth(u)
        q = 1/sqrt((sin(t)/w)**2+(cos(t)/h)**2)
        k = smooth(u*3.2)
        q = (pick(top, t)+.2)*(1-k)+max(q, pick(hips, t)+.55)*k+fold
        return V((q*sin(t), .5-q*cos(t), 0))
    tooth = [.9, .1, .75, .3, 1.0, .0, .55, .15, .8, .35, .95, .05, .65, .2]
    def hem(t):
        k = (t % tau)/tau*len(tooth)*1.0
        i = int(k)
        u = k-i
        return 6.9+1.75*(tooth[i % len(tooth)]*(1-u)+tooth[(i+1) % len(tooth)]*u)
    rows = []
    levels = [0, .1, .22, .36, .5, .64, .78, .9, 1]
    for side in (0, 1):
        for u in (levels if not side else levels[::-1]):
            row = []
            for i in range(n):
                t = tau*i/n
                p = ring(t, u)
                z = 14.3+(hem(t)-14.3)*u
                if side:
                    p = V((p.x*.955, .5+(p.y-.5)*.955, 0))
                row.append(sculpt.vertex(V((p.x, p.y, z)), cloth if not side else navy, 1.0-.10*u+.07*cos(9*t+.6)*u))
            rows.append(row)
    k = len(levels)
    sculpt.mesh.surface(rows[:k])
    sculpt.mesh.surface(rows[k:])
    sculpt.mesh.surface([[sculpt.vertex(sculpt.mesh.coords[i], navy) for i in rows[k-1]], [sculpt.vertex(sculpt.mesh.coords[i], navy) for i in rows[k]]])
    # Worn broad stripes in the lower half, as drawn: flat strips of cloth that follow the folds.
    for t0, span, u0, slope, w in [(-.62, 1.0, .60, .10, .085), (.45, .95, .74, -.08, .09), (1.45, 1.1, .56, .07, .08), (2.55, 1.05, .72, -.07, .095), (3.45, 1.1, .54, .09, .085),
                                   (4.55, 1.0, .70, .08, .09), (.15, .6, .42, .05, .05), (2.1, .65, .36, -.05, .05), (4.1, .7, .36, .05, .05), (5.3, .5, .44, -.06, .05)]:
        grid = []
        for i in range(17):
            q = i/16
            t, mid = t0+span*(q-.5), u0+slope*(q-.5)
            wide = w*(sin(pi*q)**.55)*(1+.28*sin(q*23+t0*5))
            row = []
            for k in (-1, -.4, .2, 1):
                u = mid+wide*k*(1+.22*sin(q*31+k*2+t0))
                p = ring(t, u)
                row.append(V((p.x, p.y, 14.3+(hem(t)-14.3)*u))+V((sin(t), -cos(t), 0))*.07)
            grid.append(row)
        patch(teal, grid, lambda a, b: .95)
    sculpt.group = 'Belt'
    prof = [(13.35, .0), (13.35, .3), (13.5, .5), (14.0, .58), (14.5, .5), (14.72, .3), (14.78, .0), (14.6, -.8)]
    sculpt.mesh.surface([[sculpt.vertex(V((sin(t)*q, .5-cos(t)*q, z)), steel) for t, q in ((tau*i/n, top[i]+o) for i in range(n))] for z, o in prof])
    fy = .5-top[0]-.55
    egg(old_man.brass, (0, fy, 14.05), (1.3, .38, 1.1), n=20, r=12)
    egg(old_man.honey, (0, fy-.3, 14.05), (.74, .24, .62), n=16, r=10)


def strap():
    """Runs over the left shoulder and round the right hip, seated on the skin by rays."""
    sculpt.group = 'Strap'
    c = V((.4, .8, 19.7))
    e1 = V((.62, 0, .785)).normalized()
    nrm = e1.cross(Y).normalized()
    N = 52
    radius = []
    for i in range(N):
        t = tau*i/N
        d = e1*cos(t)+Y*sin(t)
        best = 0
        for o in (-1.15, -.6, 0, .6, 1.15):
            h = trunk.tree.ray_cast(c+nrm*o+d*30, -d)
            best = max(best, 30-h[3])
        radius.append(best)
    least = radius
    for _ in range(5):     # small hollows are bridged
        radius = [(radius[i-1]+2*radius[i]+radius[(i+1) % N])/4 for i in range(N)]
    radius = [max(q, k-.04) for q, k in zip(radius, least)]     # never below the skin
    radius = [max(q, (radius[i-1]+radius[(i+1) % N])/2) for i, q in enumerate(radius)]
    def loop(col, off, w, h, lift):
        pts = []
        for i in range(N+2):
            t = tau*i/N
            pts.append((*(c+nrm*off+(e1*cos(t)+Y*sin(t))*(radius[i % N]+lift)), w, h))
        line(col, pts, nrm, 10, 1)
    loop(teal, 0, 1.25, .3, .12)
    for o in (-.86, .86):
        loop(rim, o, .13, .1, .40)


def pauldron():
    sculpt.group = 'Plate'
    c = V((8.5, .5, 22.6))
    axis = V((.52, -.10, .85)).normalized()
    u = (Y-axis*Y.dot(axis)).normalized()
    v = axis.cross(u)
    def ring(a, r, n=40):
        return [c+axis*(r*cos(a))+(u*cos(t)+v*sin(t))*(r*sin(a)*1.02) for t in (tau*i/n for i in range(n))]
    lo = 1.42
    def shell(col, angles, r):
        sculpt.mesh.surface([[sculpt.vertex(p, col, .92+.08*(p-c).normalized().z) for p in ring(a, r)] if a else [sculpt.vertex(c+axis*r, col)] for a in angles])
    shell(cloth, [0, .12, .25, .4, .55, .7, .85, 1.0, 1.15, 1.3, lo], 4.55)
    shell(navy, [lo, 1.2, .9, .5], 4.2)
    # Rolled rim, a raised band and studs.
    for a, r, w, col in [(lo, 4.45, .36, navy), (.98, 4.56, .17, light)]:
        pts = ring(a, r, 48)
        line(col, [(*p, w) for p in pts+pts[:2]], axis, 8, 1)
    for i in range(9):
        p = ring(1.2, 4.58, 9)[i]
        egg(steel, p, (.34, .34, .34), n=10, r=7)
    q = c+axis*4.4
    line(steel, [(*q, .95), (*(q+axis*.3), .9), (*(q+axis*.95), .5), (*(q+axis*1.75), 0)], u, 16, 2)


def head():
    global face
    sculpt.group = 'Head'
    with Skin(.12, 6, 5000) as face:
        limb(skin, [(0, 1.0, 22.8, 4.0), (0, -3.6, 22.4, 3.7)])
        egg(skin, (0, -6.3, 23.0), (4.05, 3.9, 4.1), n=26, r=16)
        egg(skin, (0, -7.6, 19.8), (4.15, 3.2, 2.5), (-.12, 0, 0), 26, 16)              # jaw
        egg(skin, (0, -9.5, 18.9), (2.5, 1.55, 1.45), n=20, r=12)                       # chin
        egg(skin, (0, -9.6, 20.9), (2.9, 1.6, 1.45), n=20, r=12)                        # muzzle
        line(skin, [(-4.0, -7.4, 23.9, 0), (-3.1, -8.9, 24.5, .85), (-1.5, -9.95, 24.15, .98), (0, -10.05, 23.75, .85), (1.5, -9.95, 24.15, .98), (3.1, -8.9, 24.5, .85), (4.0, -7.4, 23.9, 0)], Y, 14, 3)
        line(skin, [(0, -9.4, 24.2, 0), (0, -10.2, 23.4, .75), (0, -10.9, 22.5, 1.0), (0, -11.3, 21.9, 1.15), (0, -10.9, 21.1, .8), (0, -10.4, 20.7, 0)], X, 16, 3)
        for s in sides:
            egg(skin, (s*2.75, -8.2, 21.4), (1.6, 1.4, 1.35), n=18, r=12)                # cheeks
            egg(skin, (s*1.15, -10.85, 21.65), (.88, .85, .72), n=14, r=10)             # wings of the nose
        # Lower lip pushed forward.
        line(skin, [(-2.9, -8.9, 19.75, 0), (-2.0, -10.1, 19.45, .5), (0, -11.0, 19.3, .58), (2.0, -10.1, 19.45, .5), (2.9, -8.9, 19.75, 0)], Y, 12, 3)
    for s in sides:
        n = V((s*.45, -.88, -.15)).normalized()
        egg(crease, V((s*1.12, -11.5, 21.35)), (.33, .2, .24), (.3, 0, s*.35), 10, 7)
    # Mouth, teeth and two tusks growing up from the jaw.
    pts = []
    for i in range(-8, 9):
        x = i*.35
        z = 19.98+.035*x*x+.02*x
        pts.append((*face.front(x, z, -.05), .30*sqrt(max(0, 1-(i/8)**2)), .16 if abs(i) < 8 else 0))
    line(dark, pts, Y, 10, 2)
    for x, h in [(-1.12, .40), (-.40, .50), (.36, .46), (1.08, .38)]:
        p = face.front(x, 19.98, -.02)
        line(ivory, [(*(p-Z*.36), 0), (*(p-Z*.3), .33, .15), (*(p+Z*h*.6), .37, .16), (*(p+Z*h*.95), .30, .12), (*(p+Z*h*1.1), 0)], Y, 10, 1)
    for s in sides:
        p = face.front(s*1.85, 19.75, .05)
        line(ivory, [(*(p-Z*.45+Y*.3), .5), (*p, .56), (*(p+V((s*.22, -.28, .85))), .44), (*(p+V((s*.42, -.22, 1.65))), .24), (*(p+V((s*.42, -.02, 2.25))), 0)], Y, 12, 3)
    eyes()
    for s in sides:
        sculpt.group = 'Ear'+str(s)
        line(skin, [(s*3.2, -5.6, 21.9, 0), (s*3.9, -5.6, 22.1, .95, .5), (s*5.0, -5.2, 22.6, 1.2, .5), (s*6.3, -4.6, 23.3, .8, .34), (s*7.5, -3.9, 24.2, 0)], Y, 14, 4)
        line(warm, [(s*4.15, -6.0, 22.2, 0), (s*5.0, -5.72, 22.65, .68, .12), (s*6.0, -5.1, 23.2, .42, .1), (s*6.8, -4.6, 23.75, 0)], Y, 10, 3)
        ring = [V((s*5.15, -5.35, 20.75))+V((0, cos(t)*.75, sin(t)*.85)) for t in (tau*i/20 for i in range(21))]
        line(light, [(*p, .2) for p in ring], X, 8, 1)


def eyes():
    for s in sides:
        x, z = 1.72, 22.85
        c = face.front(s*x, z)+V((0, .42, 0))
        look = V((s*.20, -1, -.06)).normalized()
        u = Z.cross(look).normalized()*-1
        v = look.cross(u)*-1
        if v.z < 0:
            v = -v
        r = .98
        def at(a, b, k=1.0):       # a, b in the plane of the look
            q = max(0, 1-a*a-b*b)
            return c+(u*a+v*b+look*sqrt(q))*(r*k)
        egg('fff0cf', c, (r, r, r), n=22, r=14)
        for rad, col, k in [(.60, crease, 1.015), (.54, iris, 1.03), (.27, dark, 1.045)]:
            rows = [[sculpt.vertex(at(rad*q*cos(t), rad*q*sin(t)-.10, k), col) for t in (tau*i/24 for i in range(24))] for q in (1, .66, .33)]
            rows.append([sculpt.vertex(at(0, -.10, k), col)])
            sculpt.mesh.surface(rows)
        egg('fffdf2', at(-.20, .12, 1.05), (.15, .1, .15), n=10, r=7)
        # Lids: shells over the ball, the upper one slopes down to the nose.
        def lid(top):
            grid = []
            for i in range(9):
                row = []
                for j in range(19):
                    b = -1.45+2.9*j/18
                    a = sin(b)
                    inner = -s*(1 if u.x > 0 else -1)*a      # +1 at the nose
                    edge = (.42-.36*inner) if top else (-.62-.05*inner)
                    f = i/8
                    lat = edge+(1.35-edge)*f if top else edge+(-1.35-edge)*f
                    row.append(c+(u*(sin(b)*cos(lat))+v*sin(lat)+look*(cos(b)*cos(lat)))*(r*1.13))
                grid.append(row)
            patch(skin if top else warm, grid, lambda p, q: .86+.12*p)
            line(crease if top else warm, [(*p, .085*sin(pi*j/18)**.5 if 0 < j < 18 else 0) for j, p in enumerate(grid[0])], Y, 7, 1)
        lid(True)
        lid(False)


def helmet():
    sculpt.group = 'Helmet'
    c = V((0, -6.0, 23.3))
    R = V((4.55, 4.55, 4.95))
    def low(t):       # height of the rim: above the brow in front, down to the neck behind
        return .33-.42*smooth((1-cos(t))/2)
    def at(t, lat, k=1.0):
        return c+V((R.x*cos(lat)*sin(t), -R.y*cos(lat)*cos(t), R.z*sin(lat)))*k
    n = 44
    rows = []
    for i in range(10):
        f = i/9
        rows.append([sculpt.vertex(at(t, low(t)+(pi/2-low(t))*f), cloth, .93+.07*f) for t in (tau*j/n for j in range(n if i < 9 else 1))])
    sculpt.mesh.surface(rows)
    pts = [at(pi+tau*j/n, low(pi+tau*j/n), 1.0) for j in range(n+2)]
    line(navy, [(*p, .42, .30) for p in pts], Z, 10, 1)
    # Ridge from the brow to the neck, with rivets along the rim.
    ridge = [at(0, low(0)+(pi/2-low(0))*i/8, 1.005) for i in range(9)]+[at(pi, pi/2-(pi/2-low(pi))*i/8, 1.005) for i in range(1, 9)]
    line(light, [(*p, .42 if 0 < i < 16 else 0, .2 if 0 < i < 16 else 0) for i, p in enumerate(ridge)], X, 10, 2)
    for j in range(10):
        t = tau*(j+.5)/10
        egg(steel, at(t, low(t), 1.07), (.23, .23, .23), n=9, r=6)
    for s in sides:
        sculpt.group = 'Horn'+str(s)
        p = [V((s*3.6, -6.1, 25.9)), V((s*4.7, -6.2, 26.6)), V((s*6.0, -6.4, 27.7)), V((s*6.5, -6.6, 29.2)), V((s*6.1, -6.8, 30.5)), V((s*5.4, -6.9, 31.5))]
        line(ivory, [(*q, r) for q, r in zip(p, (1.35, 1.3, 1.12, .82, .45, 0))], Y, 16, 4)
        for f, r in [(.0, 1.52), (.42, 1.42)]:
            q, d = p[1].lerp(p[2], f), (p[2]-p[1]).normalized()
            a = d.cross(Y).normalized()
            loop = [q+(a*cos(t)+d.cross(a)*sin(t))*(r-.12) for t in (tau*i/24 for i in range(25))]
            line(steel if f else navy, [(*w, .24) for w in loop], d, 8, 1)


def axe(grip, along, down):
    """Separate object: brown handle, fan blade towards the knuckles, round golden weight on the back."""
    sculpt.group = 'Axe'
    g, a = V(grip), V(along).normalized()
    b = V(down)
    b = (b-a*b.dot(a)).normalized()
    side = a.cross(b)
    at = lambda q, o=0, w=0: g+a*q+b*o+side*w
    H = 8.6          # hand to the middle of the head
    line(wood, [(*at(-3.7), 0), (*at(-3.55), .7), (*at(-3.0), 1.0), (*at(-2.4), .8), (*at(0), .74), (*at(3.5, .12), .78), (*at(6.5, .05), .84), (*at(H+2.0), .86), (*at(H+2.5), .7), (*at(H+2.75), 0)], b, 14, 3)
    def band(q, w, r, col):
        pts = [at(q)+(b*cos(t)+side*sin(t))*r for t in (tau*i/20 for i in range(22))]
        line(col, [(*p, w) for p in pts], a, 8, 1)
    for i in range(4):
        band(-2.1-.32*i+.0, .17, .84, bark)
    for i in range(3):
        band(H-2.35-.34*i, .19, .86, bark)
    # Socket round the handle.
    brass, honey, gold = 'c08a35', 'a86c22', 'c9923a'
    line(brass, [(*at(H-1.75), 0), (*at(H-1.7), 1.05), (*at(H-1.4), 1.22), (*at(H), 1.3), (*at(H+1.4), 1.22), (*at(H+1.7), 1.05), (*at(H+1.75), 0)], b, 18, 2)
    for q in (H-1.45, H+1.45):
        band(q, .2, 1.2, honey)
    # Weight on the back.
    line(gold, [(*at(H, -.6), 0), (*at(H, -.8), 1.25), (*at(H, -1.5), 1.1), (*at(H, -1.9), 0)], a, 16, 2)
    egg(gold, at(H, -3.0), (2.05, 2.05, 2.05), n=22, r=14)
    # Fan blade: closed rings from the socket to the edge.
    M = 15
    def ring(f):
        half = 1.45+3.0*f**1.35
        thick = .72*(1-f)**.75+.05*(1-f)
        front, back = [], []
        for i in range(M):
            j = -1+2*i/(M-1)
            o = .9+(6.0-.9)*f-1.6*f*f*j*j
            if f > .97:
                o -= {4: .30, 9: .22, 11: .0}.get(i, 0)      # two nicks
            w = thick*(1-.35*j*j)
            front.append(at(H+half*j, o, w))
            back.append(at(H+half*j, o, -w))
        return front+back[::-1]
    def shell(col, stops, light_):
        sculpt.mesh.surface([[sculpt.vertex(p, col, light_) for p in ring(f)] for f in stops])
    sculpt.group = 'Blade'      # two colours meet edge to edge: never thinned
    shell(blade, [0, .15, .3, .45, .58, .7], .93)
    shell(steel, [.7, .72, .86, 1.0], 1.0)
    sculpt.group = 'Axe'
    for o in (1.0, -1.0):       # rivets
        for q in (-.55, .55):
            egg(honey, at(H+q, 1.75, o*.58), (.24, .24, .24), n=9, r=6)


THIN = {'Body': .5, 'Arm-1': .62, 'Arm1': .62, 'Leg-1': .75, 'Leg1': .75, 'Foot-1': .5, 'Foot1': .5, 'Head': .44, 'Ear-1': .3, 'Ear1': .3, 'Helmet': .42,
        'Horn-1': .33, 'Horn1': .33, 'Belt': .5, 'Strap': .36, 'Plate': .42, 'Hand.R': .55, 'Hand.L': .55, 'Axe': .36}


def thin(ob):
    """Fewer triangles where the surface is flat, part by part.  Colours and baked shading stay (they are in the texture coordinates).
    Not in the list: parts whose colours meet edge to edge (kilt, bands, blade), they would tear."""
    bpy.context.view_layer.objects.active = ob
    before = sum(len(p.vertices)-2 for p in ob.data.polygons)
    for g in [g.name for g in ob.vertex_groups]:
        if g not in THIN:
            continue
        i = ob.vertex_groups[g].index
        own = {v.index for v in ob.data.vertices if v.groups and v.groups[0].group == i}
        total = sum(len(p.vertices)-2 for p in ob.data.polygons)
        part = sum(len(p.vertices)-2 for p in ob.data.polygons if p.vertices[0] in own)
        m = ob.modifiers.new('Thin', 'DECIMATE')
        m.vertex_group, m.vertex_group_factor, m.use_collapse_triangulate = g, 1000, True
        m.ratio = 1-part*(1-THIN[g])/total
        bpy.ops.object.modifier_apply(modifier=m.name)
    print(ob.name, 'thinned', before, '->', sum(len(p.vertices)-2 for p in ob.data.polygons), flush=True)


def build(name, export=True):
    global low, grip, along, down_
    global skin, warm, crease, cloth, navy, light, teal, rim, iris
    skin, warm, crease, cloth, navy, light, teal, rim, iris = COLOURS[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sculpt.start()
    torso()
    arms()
    legs()
    head()
    helmet()
    kilt()
    strap()
    pauldron()
    r, l = paths[-1], paths[1]
    fr, fl = (r[2]-r[1]).normalized(), (l[2]-l[1]).normalized()
    along = V((-.52, -.84, -.08)).normalized()
    hand(r[2], Z-fr*Z.dot(fr), fr, -X, .10, 'Hand.R')
    grip = hand(l[2], along, fl, X, .74, 'Hand.L')
    cuff(r[2]-fr*.55, fr, limbs[-1].tree, 1.0, 5, Z, 'Cuff.R')
    cuff(l[2]-fl*.55, fl, limbs[1].tree, 1.0, 5, Y, 'Cuff.L')
    for s in sides:
        a, e = paths[s][:2]
        cuff(a.lerp(e, .74), e-a, limbs[s].tree, .62, 0, Y, 'Band'+str(s))
        cuff(ankles[s]+Z*.35, Z, shanks[s].tree, .75, 5, Y, 'Anklet'+str(s))
    count = {}
    for f in sculpt.mesh.faces:
        k = sculpt.mesh.weights[f[0]]
        count[k] = count.get(k, 0)+len(f)-2
    print(count)
    orc = old_man.finish('Orc', 1)
    down_ = fl
    axe(grip, along, fl)
    weapon = old_man.finish('Axe', 1)
    z = [v.co.z for v in orc.data.vertices]
    low = min(z)+.12        # the soles are pressed flat
    for ob in (orc, weapon):
        for v in ob.data.vertices:
            v.co.z = max(0, v.co.z-low)
        ob.data.update()
    for ob in (orc, weapon):
        thin(ob)
    if not export:
        return orc, weapon
    print(name, 'height %.2f' % (max(z)-low), 'axe lowest %.2f' % min(v.co.z for v in weapon.data.vertices), flush=True)
    for axis in range(2):
        q = [v.co[axis] for v in orc.data.vertices]
        print('  axis', 'xy'[axis], '%.2f .. %.2f' % (min(q), max(q)))
    for ob in (orc, weapon):
        ob.select_set(True)
    file = out/('Orc_%s_static.glb' % name)      # the game files come from orc_moves.py
    bpy.ops.export_scene.gltf(filepath=str(file), export_format='GLB', use_selection=True, export_animations=False, export_vertex_color='NONE', export_image_format='AUTO')
    print(file, file.stat().st_size, 'bytes', flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/('Orc_%s.blend' % name)), compress=True)
    return file


def preview(files, shots, place={}):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    groups = {}
    for name, f in files.items():
        old = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(f))
        groups[name] = [o for o in bpy.data.objects if o not in old]
        if name in place:
            for o in groups[name]:
                if o.animation_data:        # figures with clips stand
                    o.animation_data.action = None
                    for track in o.animation_data.nla_tracks:
                        track.mute = not track.name.startswith('Stand')
                if o.parent is None:
                    o.location.x += place[name]
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 12
    sc.cycles.use_denoising = True
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.world = bpy.data.worlds.new('Studio')
    sc.world.color = (.54, .48, .442)
    bpy.ops.mesh.primitive_plane_add(size=1700, location=(0, 0, -.013))
    bg = bpy.data.materials.new('Limestone')
    bg.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (.51, .449, .392, 1)
    bpy.context.object.data.materials.append(bg)
    for p, w, r, c in [((-32, -45, 60), 39600, 37, (1, .82, .67)), ((39, -28, 36), 21300, 31, (.68, .83, 1)), ((14, 26, 54), 49700, 24, (1, .88, .67))]:
        bpy.ops.object.light_add(type='AREA', location=p)
        l = bpy.context.object
        l.data.energy, l.data.size, l.data.color = w, r, c
        l.rotation_euler = (V((0, 0, 15))-l.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.ops.object.camera_add()
    cam = sc.camera = bpy.context.object
    cam.data.type = 'ORTHO'
    for shot, only, a, e, size, focus, w, h in shots:
        for name, obs in groups.items():
            for o in obs:
                o.hide_render = only != '*' and name != only
        a, e = radians(a), radians(e)
        cam.location = V(focus)+V((sin(a)*cos(e), -cos(a)*cos(e), sin(e)))*120
        cam.rotation_euler = (V(focus)-cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = size
        sc.render.resolution_x, sc.render.resolution_y = w, h
        sc.render.filepath = str(out/(shot+'.png'))
        bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    out.mkdir(exist_ok=True, parents=True)
    game.mkdir(exist_ok=True, parents=True)
    names = [args[args.index('--only')+1]] if '--only' in args else list(COLOURS)
    files = {n: build(n) for n in names}
    if '--hands' in args:
        n = names[0]
        lh, rh = (9.8, -3.0, 8.6), (-9.6, -8.4, 14.0)
        preview(files, [('L%d' % i, n, a, e, 15, lh, 600, 600) for i, (a, e) in enumerate([(75, 10), (35, 14), (-40, 12), (150, 15)])]
                + [('R%d' % i, n, a, e, 13, rh, 600, 600) for i, (a, e) in enumerate([(-75, 10), (-20, 14), (45, 14), (-45, 30)])])
    if '--preview' in args:
        n = names[0]
        c = (0, -2, 15)
        preview(files, [('Vorne', n, -35, 14, 40, c, 800, 800), ('Links', n, 40, 14, 40, c, 800, 800), ('Hinten', n, 150, 18, 40, c, 800, 800),
                        ('Seite', n, 90, 8, 40, c, 800, 800), ('Gesicht', n, -18, 6, 17, (0, -6, 23.5), 900, 800), ('Spiel', n, 45, 30, 40, c, 800, 800)])
    if '--line' in args:       # three colours beside Nigel
        nigel = base/'game/near/nigel_study/charm01/Nigel.glb'
        row = dict(files, nigel=nigel)
        place = {n: x for n, x in zip(row, (-34, 0, 34, 61))}
        preview(row, [('Reihe', '*', 0, 14, 126, (9, 0, 15), 1800, 640)], place)
