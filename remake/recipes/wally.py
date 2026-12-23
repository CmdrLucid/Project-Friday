"""Wally, one of Kayla's two men (entity type 106, sprite graphic $22): a green bird man with a spear.  Static Blender 5.2 game mesh.
Form after the group picture the user gave (local only: ~/Project-Friday-Test/figuren_vorlagen/kayla_ink_wally.jpg), COLOURS AFTER THE SPRITE.
Drawing: crest of two lobes one behind the other, small angry eyes under a hanging brow, strong orange beak like a Humboldt penguin's, lean body (user 2026-12-23: much narrower than the first try), long thin arms with ribbed orange wrist bands, big fists,
three long toes per foot, spear with a barbed arrow head.  Sprite: strap with gold studs from his left shoulder to the right hip, red brown belt, short yellow fur trunks with brown spots, thin shins, brown bands over the ankles,
violet eyes, spear upright in his RIGHT hand with a brown binding below the head; frames: walk, spear laid over the shoulder, a dance on one leg with the hand at the head.
44 px high = as tall as Nigel to the brow, the crest on top.  Front is -Y.  Build: blender -b --factory-startup -P wally.py -- --preview
"""
import os
import sys
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, exp, radians
import bpy
from mathutils import Vector as V, Matrix
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1]/'lib')]
import figurekit as fk
from figurekit import sculpt, body, line, egg, patch, limb, Skin, spike, ring, turned, fist, eye, X, Y, Z, sides
import old_man

out = Path(os.environ.get('LANDSTALKER_REMAKE_ASSETS', Path.home()/'.landstalker_remake/assets'))/'wally'
file = out/'Wally_static.glb'
green, light, crease, deep = '43a862', '6cc47e', '1d6338', '0d3a20'
beak, beak_dark, beak_low = 'f49c26', 'b45f1c', 'd97e22'
fur, spot, belt, belt_light, strap, strap_edge, gold = 'eda727', '8a4a1c', '92401f', 'd8714a', 'a04a24', 'e59a72', 'f2c052'
band, band_dark = 'c4702c', '7a3a18'
steel, steel_light, wood, wood_dark, claw = '8b8b96', 'c6c6d0', '6f6f7c', '44444f', 'd9d2a8'
white, violet = 'f6f0dc', '5a35b0'
paths = {-1: [V((-4.1, .5, 22.3)), V((-6.5, 1.0, 16.6)), V((-6.1, -5.0, 16.8))], 1: [V((4.1, .5, 22.3)), V((6.7, 1.9, 16.4)), V((7.0, -.7, 11.2))]}
ankle = {-1: V((-2.8, -.6, 3.0)), 1: V((3.0, 1.2, 3.0))}


def torso():
    global trunk
    sculpt.group = 'Body'
    with Skin(.16, 8, 6500) as trunk:
        egg(green, (0, .6, 14.7), (2.35, 1.95, 2.0), n=24, r=14)                                # hips
        limb(green, [(0, .6, 14.6, 1.95), (0, .55, 16.6, 1.72), (0, .4, 18.4, 1.95)], 24, 4)
        egg(green, (0, .55, 16.1), (2.22, 1.95, 1.2), n=22, r=12)                              # fills the belt
        egg(green, (0, .5, 20.3), (2.95, 2.3, 3.3), n=26, r=16)                                 # rib cage
        egg(green, (0, 1.25, 22.2), (3.35, 1.95, 2.3), (.25, 0, 0), 26, 16)                     # upper back
        for s in sides:
            egg(green, (s*1.35, -1.05, 20.9), (1.65, 1.15, 1.5), (.15, -s*.18, s*.25), 20, 13)    # breast
            egg(green, (s*2.0, 1.7, 21.5), (1.35, 1.0, 2.0), (.2, -s*.3, 0), 18, 12)
            limb(green, [(s*.8, .8, 23.6, 1.25), (s*2.5, .65, 23.2, 1.25), (s*3.8, .5, 22.6, 1.25)])
        limb(green, [(0, .6, 22.4, 2.0), (0, -1.0, 24.1, 1.75), (0, -3.0, 25.5, 1.85)], 24, 4)  # thin neck, carried forward
    line(crease, [(*trunk.front(0, 21.6, -.03), 0), (*trunk.front(0, 20.6, .0), .10), (*trunk.front(0, 19.4, .0), .08), (*trunk.front(0, 18.6, -.03), 0)], X, 6, 4)
    egg(crease, trunk.front(0, 16.9, -.02), (.20, .08, .26))


def arms():
    global limbs
    limbs = {}
    for s in sides:
        sculpt.group = 'Arm%d' % s
        a, e, w = paths[s]
        o = V((s, 0, 0))
        with Skin(.13, 6, 2200) as limbs[s]:
            egg(green, a+o*.10+Z*.05, (1.42, 1.5, 1.65), n=20, r=14)
            u = e-a
            limb(green, [(*(a+u*.15), 1.2), (*(a+u*.5), 1.0), (*(a+u*.85), .82), (*e, .90)], 18)
            u = w-e
            limb(green, [(*e, .90), (*(e+u*.28), 1.04), (*(e+u*.6), .86), (*(e+u*.88), .70), (*w, .70)], 18, axis=X if s < 0 else Y)
        f = (w-e).normalized()
        sculpt.group = 'Cuff%d' % s
        for k, q in enumerate((-1.75, -1.2, -.65)):
            ring(band if k % 2 == 0 else belt_light, w+f*q, f, .90-.03*k, .30, .24, 26, 9)


def legs():
    global shanks
    shanks = {}
    for s in sides:
        sculpt.group = 'Leg%d' % s
        a = ankle[s]
        h, k = V((s*1.45, .5, 14.4)), V((s*2.9, a.y-3.1, 8.5))
        with Skin(.13, 6, 1700) as shanks[s]:
            u = k-h
            limb(green, [(*h, 1.55), (*(h+u*.35), 1.45), (*(h+u*.75), 1.08), (*k, 1.0)], 18)
            u = a-k
            limb(green, [(*k, 1.0), (*(k+u*.3), .92), (*(k+u*.65), .72), (*a, .70)], 18)
            egg(green, k+u*.3+Y*.32, (.80, .82, 1.45), (.55, 0, 0), 16, 11)                     # calf
            egg(green, k-Y*.35, (.88, .72, .85), n=14, r=10)                                    # knee cap
        d = (a-k).normalized()
        sculpt.group = 'Anklet%d' % s
        for j, q in enumerate((-1.35, -.85, -.35)):
            ring(band_dark if j % 2 else band, a+d*q, d, 0.84+.02*j, .27, .2, 24, 8)
        # foot: three long toes that spread, a short heel
        sculpt.group = 'Foot%d' % s
        turn = Matrix.Rotation(-s*-.22, 3, 'Z')
        at = lambda x, y, z: V((a.x, a.y, 0))+turn@V((x, y, z))
        with Skin(.12, 6, 2300):
            limb(green, [(*(a+Z*.3), .95), (*at(0, -.1, 2.0), 1.15), (*at(0, -.7, 1.35), 1.25)], 16)
            limb(green, [(*at(0, 1.3, .85), .82), (*at(0, .3, 1.15), 1.1), (*at(0, -1.6, 1.15), 1.35)], 16)
            egg(green, at(0, -1.9, 1.05), (1.95, 1.7, .95), turn.to_euler(), 20, 12)
            for x, y in ((-2.75, -5.0), (0, -6.1), (2.75, -5.0)):
                p, q = V((x*.30, -1.9, 1.15)), V((x, y, .62))
                limb(green, [(*at(*p), 1.0), (*at(*p.lerp(q, .5)+Z*.22), .74), (*at(*p.lerp(q, .8)+Z*.05), .72), (*at(*q), .60)], 16, 3)
        for x, y in ((-2.75, -5.0), (0, -6.1), (2.75, -5.0)):
            q = V((x, y, .62))
            d = turn@V((x*.32, -1, 0)).normalized()
            line(claw, [(*(at(*q)+d*.2+Z*.1), 0), (*(at(*q)+d*.3+Z*.1), .42, .40), (*(at(*q)+d*.75-Z*.02), .30, .28), (*(at(*q)+d*1.35-Z*.42), 0)], X, 12, 3)


def cloth():
    """short fur trunks, belt, strap"""
    sculpt.group = 'Trunks'
    n = 64
    reach = lambda z, t: max((trunk.hit((sin(t)*12, .55-cos(t)*12, z), (-sin(t), cos(t), 0))[0]-V((0, .55, z))).length, 2.2)
    waist = [reach(16.25, tau*i/n) for i in range(n)]
    hem = [12.0+.50*abs(sin(4.5*t+.4))-.95*exp(-((min(t, tau-t))/.5)**2)-.6*exp(-((t-pi)/.5)**2)+.35*sin(11*t) for t in (tau*i/n for i in range(n))]
    rows = []
    M = 14
    trees = [trunk.tree, shanks[-1].tree, shanks[1].tree]
    def wide(z, t):
        d = V((sin(t), -cos(t), 0))
        h = [15-q[3] for q in (k.ray_cast(V((0, .55, z))+d*15, -d) for k in trees) if q[0]]
        return max(h+[1.9])
    size = []
    for j in range(M+1):
        r = [wide(16.0+(hem[i]-16.0)*j/M, tau*i/n) for i in range(n)]
        r = [max(r[i], (r[i-3]+r[(i+3) % n])/2, (r[i-6]+r[(i+6) % n])/2*.97) for i in range(n)]
        for _ in range(3):
            r = [(r[i-1]+2*r[i]+r[(i+1) % n])/4 for i in range(n)]
        size.append(r)
    for j in range(1, M+1):                                # cloth does not go in again below the hips
        size[j] = [max(a, b-.10) for a, b in zip(size[j], size[j-1])]
    for j in range(M+1):
        v = j/M
        row = []
        for i in range(n):
            t = tau*i/n
            r = size[j][i]+.32+(.10+.10*sin(5*t))*v
            row.append(sculpt.vertex(V((sin(t)*r, .55-cos(t)*r, 16.0+(hem[i]-16.0)*v)), fur, .94+.06*cos(9*t)*v))
        rows.append(row)
    inner = []
    for j in (M, M-3, 2):
        inner.append([sculpt.vertex(V(sculpt.mesh.coords[q])*1-V((sin(tau*i/n), -cos(tau*i/n), 0))*.35, spot, .8) for i, q in enumerate(rows[j])])
    sculpt.mesh.surface(rows+inner)
    co = [V(sculpt.mesh.coords[q]) for r in rows for q in r]
    for i, j, r in ((3, 8, .55), (9, 10, .38), (14, 6, .5), (20, 10, .55), (27, 7, .42), (33, 10, .6), (39, 6, .5), (45, 9, .42), (51, 6, .52), (57, 10, .45), (62, 5, .3), (30, 4, .32), (7, 5, .30), (24, 5, .3), (42, 11, .3)):
        p = co[j*n+i]
        a, b = (co[j*n+(i+1) % n]-co[j*n+i-1]).normalized(), (co[(j-1)*n+i]-co[(j+1)*n+i]).normalized()
        nn = a.cross(b).normalized()
        if nn.dot(p-V((0, .55, p.z))) < 0:
            nn = -nn
        egg(spot, p-nn*.02, (r*.8, r*.62, .06), nn.to_track_quat('Z', 'Y').to_euler(), 12, 6)
    sculpt.group = 'Belt'
    BZ = 16.15
    pts = []
    for i in range(n+1):
        t = tau*i/n
        r = waist[i % n]+.20
        pts.append((sin(t)*r, .55-cos(t)*r, BZ+.10*sin(t), .50, .24))
    line(belt, pts, Z, 12, 1)
    for o in (-.40, .40):
        line(belt_light, [(p[0]*1.07, .55+(p[1]-.55)*1.07, p[2]+o, .09, .09) for p in pts], Z, 6, 1)
    p = V((0, .55-(waist[0]+.46), BZ))
    egg(gold, p, (.85, .22, .72), n=20, r=10)
    egg(beak_dark, p-Y*.17, (.5, .12, .40), n=16, r=8)
    # strap: a closed band that lies on breast and back, seat measured by rays
    sculpt.group = 'Strap'
    A, B = V((2.5, .5, 24.0)), V((-2.0, .5, 16.0))                                            # over his left shoulder, to the right hip
    mid = (A+B)/2
    e1 = (A-B).normalized()
    nor = Y.cross(e1).normalized()
    N, W = 72, .66
    way = [e1*cos(tau*i/N)+Y*sin(tau*i/N) for i in range(N)]
    def seat(o):                                          # every line along the strap has its own seat, so its edges lie on too
        q = []
        for d in way:
            h = trunk.tree.ray_cast(mid+nor*o+d*12, -d)
            q.append(12-h[3] if h[0] else 1.8)
        q = [max(q[i], .5*q[i]+.25*(q[i-2]+q[(i+2) % N])) for i in range(N)]
        for _ in range(3):
            q = [(q[i-1]+2*q[i]+q[(i+1) % N])/4 for i in range(N)]
        return q
    K = 6
    Q = [seat(-W+2*W*k/K) for k in range(K+1)]
    pt = lambda i, k, lift: mid+nor*(-W+2*W*k/K)+way[i % N]*(Q[k][i % N]+lift)
    top = [[pt(i, k, .27) for i in range(N+1)] for k in range(K+1)]
    low = [[pt(i, k, -.15) for i in range(N+1)] for k in (0, K)]
    patch(strap, top)
    patch(strap, [low[0], top[0]])
    patch(strap, [top[-1], low[1]])
    for k in (0, K):
        line(strap_edge, [(*pt(i, k, .25), .11, .10) for i in range(N+1)], nor, 6, 1)
    pts = top[K//2]
    for i in range(N//2+3, N-2, 4):                                                            # studs on the front half
        d = way[i]
        egg(gold if (i//4) % 2 else 'd8d4dc', pts[i]+d*.03, (.31, .31, .22), d.to_track_quat('Z', 'Y').to_euler(), 14, 8)


def head():
    global face
    sculpt.group = 'Head'
    with Skin(.11, 6, 6500) as face:
        egg(green, (0, -4.6, 26.6), (3.15, 3.3, 3.0), n=26, r=16)
        egg(green, (0, -5.1, 25.0), (2.75, 2.5, 1.9), n=22, r=14)                               # cheeks
        # crest: front lobe runs up from the brow, the taller one stands behind it
        # the sprite shows both barely higher than the head, the drawing looks down on them: they lie back.  Narrower than deep, like a comb
        line(green, [(0, -7.2, 27.0, 0), (0, -6.6, 27.6, 1.5, 1.1), (0, -5.3, 28.6, 1.62, 1.9), (0, -3.9, 29.9, 1.38, 1.75), (0, -2.8, 31.0, 1.0, 1.3), (0, -2.3, 31.6, .5, .7), (0, -2.1, 31.8, 0)], X, 20, 5)
        line(green, [(0, -3.4, 25.8, 0), (0, -3.0, 26.8, 1.75, 1.9), (0, -1.7, 28.4, 1.58, 2.0), (0, -.1, 30.2, 1.32, 1.65), (0, 1.3, 31.9, .98, 1.2), (0, 2.0, 32.8, .5, .62), (0, 2.25, 33.1, 0)], X, 20, 5)
        line(green, [(0, -1.2, 25.6, 0), (0, -.7, 26.3, 1.2, 1.3), (0, .8, 27.4, .95, 1.1), (0, 2.1, 28.4, .5, .6), (0, 2.6, 28.8, 0)], X, 18, 4)
        for s in sides:                                                                        # hanging brow
            line(green, [(s*.25, -7.95, 26.2, 0), (s*.9, -7.75, 26.6, .62), (s*1.9, -7.15, 27.35, .78), (s*2.75, -6.0, 27.75, .62), (s*3.2, -4.6, 27.5, 0)], Y, 14, 4)
    # beak after the user's photo of a Humboldt penguin (2026-12-23; an eagle's, a parrot's and a cormorant's were wrong): length to height 2.2 : 1, the back dips behind the forehead, swells again before the tip and falls off round;
    # the lower half is nearly as high and ends blunt under the tip, mouth shut.  Its line ends at the beak: a stroke going on over the cheek looked like a scar (user).  way = the mouth line, up / dn = heights above and below it.  No knobs beside it (user)
    sculpt.group = 'Beak'
    WIDE = 1.25                                           # user 2026-12-23: a little broader, side view stays
    def bill(c, way, pinch, light=lambda q: 1):
        way = [(V((0, y, z)), w, up, dn) for y, z, w, up, dn in way]
        pts = list(sculpt.spline([V((p.y, p.z, w)) for p, w, up, dn in way], 5))
        hs = list(sculpt.spline([V((up, dn, 0)) for p, w, up, dn in way], 5))
        rows = []
        for i, (q, h) in enumerate(zip(pts, hs)):
            a_, b_ = pts[max(0, i-1)], pts[min(len(pts)-1, i+1)]
            d = V((0, b_.x-a_.x, b_.y-a_.y)).normalized()
            n = X.cross(d)
            if n.dot(V((0, -.5, .5))) < 0:                                                      # towards the back of the beak
                n = -n
            o = V((0, q.x, q.y))
            if q.z < .02:
                rows.append([sculpt.vertex(o, c)])
                continue
            row = []
            for j in range(28):
                t = tau*j/28
                k = cos(t)
                row.append(sculpt.vertex(o+X*(q.z*WIDE*sin(t)*(1-pinch*max(0, k)**1.5))+n*(h.x*k if k > 0 else h.y*k), c, light(k)))
            rows.append(row)
        sculpt.mesh.surface(rows)
    bill(beak, [(-5.6, 25.25, 1.45, 1.42, .10), (-6.6, 25.12, 1.38, 1.32, .10), (-7.8, 24.97, 1.20, 1.12, .10), (-9.1, 24.80, 1.04, 1.08, .10), (-10.2, 24.65, .97, 1.20, .10), (-11.0, 24.52, .88, 1.18, .10), (-11.6, 24.36, .75, 1.00, .12), (-11.98, 24.10, .55, .66, .14), (-12.08, 23.82, .30, .32, .14), (-12.06, 23.64, 0, 0, 0)], .30, lambda k: .92+.08*k)
    bill(beak_low, [(-5.6, 25.13, 1.34, .05, 1.36), (-6.6, 25.00, 1.28, .05, 1.30), (-7.8, 24.85, 1.11, .05, 1.20), (-9.1, 24.68, .96, .05, 1.10), (-10.2, 24.53, .88, .05, 1.00), (-11.0, 24.40, .77, .05, .82), (-11.45, 24.30, .58, .05, .56), (-11.68, 24.22, .30, .05, .28), (-11.76, 24.18, 0, 0, 0)], -.12)
    for s in sides:
        line(deep, [(s*1.500, -7.4, 24.93, 0), (s*1.275, -9.1, 24.70, .04), (s*1.150, -10.5, 24.50, .04), (s*0.875, -11.45, 24.28, .03), (s*0.500, -11.8, 24.1, 0)], Z, 6, 4)              # mouth line
        line(beak_dark, [(s*1.225, -7.3, 25.88, 0), (s*1.188, -8.0, 25.62, .10, .05), (s*1.150, -8.9, 25.36, .11, .05), (s*1.125, -9.7, 25.12, 0)], Z, 8, 4)                              # nostril in its slanting groove
        sculpt.group = 'Eye%d' % s
        eye(face.front(s*1.85, 26.65)+V((0, .30, 0)), (s*.34, -1, -.04), .84, s, white, violet, deep, green, crease, light, slope=.46, open_=.16, under=-.62, size=(.60, .54, .27), lid_group='Lid%d' % s)
        sculpt.group = 'Beak'


def spear(grip, d, front):
    """separate object: grey shaft, brown binding, barbed arrow head"""
    d = V(d).normalized()
    f = V(front)
    f = (f-d*f.dot(d)).normalized()                       # flat side of the head
    w = d.cross(f)
    at = lambda q, a=0, b=0: V(grip)+d*q+w*a+f*b
    sculpt.group = 'Shaft'
    line(wood, [(*at(-10.2), 0), (*at(-10.1), .42), (*at(-9.4), .56), (*at(-8.6), .56), (*at(0), .50), (*at(12.2), .48), (*at(12.3), 0)], f, 14, 2)
    turned(steel, at(-10.6), d, [(-.5, 0), (0, .34), (.5, .62), (1.7, .66), (1.75, .5)], 16)
    for q in (-4.6, 4.2):
        ring(wood_dark, at(q), d, .50, .22, .12, 16, 6)
    sculpt.group = 'Binding'
    for k in range(5):
        ring(band_dark if k % 2 else band, at(10.4+.42*k), d, .52, .24, .19, 18, 7)
    sculpt.group = 'Metal_Head'
    edge = [(0, 5.6), (.75, 3.9), (1.45, 2.2), (2.35, .15), (2.75, -.95), (1.65, -.35), (.62, .0), (.5, -.55)]
    out_ = [(a, q) for a, q in edge]+[(-a, q) for a, q in edge[:0:-1]]
    base = 12.75
    v = sculpt.vertex
    n = len(out_)
    for sg in (1, -1):                                    # two faces, each rises from the edge to a ridge; one colour per strip
        rim = [at(base+q, a, 0) for a, q in out_]
        mid = [at(base+(q*.80+.35), a*.62, sg*.20) for a, q in out_]
        top = [at(base+max(-.4, min(4.4, q*.8+.35)), 0, sg*.42) for a, q in out_]
        for c, r1, r2 in ((steel_light, rim, mid), (steel, mid, top)):
            r1, r2 = [v(p, c, .96) for p in r1], [v(p, c, 1.) for p in r2]
            for i in range(n):
                j = (i+1) % n
                sculpt.mesh.faces.append((r1[i], r1[j], r2[j], r2[i]))

def make(hanging=False):
    """figure and spear as two objects, soles on the ground; -> man, weapon, what the rig needs in final units.  hanging = rest pose for the rig: right arm down like the left, else its elbow crumples when it bends more"""
    if hanging:
        paths[-1] = [V((-q.x, q.y, q.z)) for q in paths[1]]
    sculpt.start()
    torso()
    arms()
    legs()
    cloth()
    head()
    r, l = paths[-1], paths[1]
    up = V((.25, -1, 0)) if hanging else V((.05, .05, 1))
    grip = fist(-1, r, up, V((-1, 0, 0)), .50, 'Hand.R', .72, green, claw)
    fist(1, l, V((-.25, -1, 0)), V((1, 0, 0)), .08, 'Hand.L', .72, green, claw)
    fk.count()
    man = old_man.finish('Wally', 1)
    f = (r[2]-r[1]).normalized()
    along = (up-f*up.dot(f)).normalized()
    spear(grip, along, f)
    weapon = old_man.finish('Spear', 1)
    low = min(v.co.z for v in man.data.vertices)+.10       # soles pressed flat
    for ob in (man, weapon):
        for v in ob.data.vertices:
            v.co.z = max(0, v.co.z-low)
    d = Z*low
    g = (l[2]-l[1]).normalized()
    th = V((-.25, -1, 0))
    rest = dict(arm={'.L': [q-d for q in l], '.R': [q-d for q in r]}, hands={'.L': (g, (th-g*th.dot(g)).normalized()), '.R': (f, along)}, grip=grip-d,
                eyes={s: (c-d, u, q) for s, (c, u, q) in fk.EYES.items()}, legs={'.L': 1, '.R': -1})
    rest['legs'] = {n: (V((s*1.45, .5, 14.4))-d, V((s*2.9, ankle[s].y-3.1, 8.5))-d, ankle[s]-d) for n, s in (('.L', 1), ('.R', -1))}
    return man, weapon, rest


def metal(man, weapon):
    fk.shiny(weapon, {'Metal_': (.6, .35), 'Shaft': (.3, .5)})


if __name__ == '__main__':
    out.mkdir(exist_ok=True, parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    man, weapon, _ = make()
    metal(man, weapon)
    fk.export([man, weapon], file)
    if '--preview' in sys.argv:
        fk.orc.out = out
        c = (0, -1, 17)
        fk.preview({'Wally': file}, [('Vorne', 'Wally', -20, 10, 42, c, 800, 900), ('Links', 'Wally', 50, 12, 42, c, 800, 900), ('Hinten', 'Wally', 155, 14, 42, c, 800, 900), ('Seite', 'Wally', -90, 8, 42, c, 800, 900),
                                     ('Gesicht', 'Wally', -14, 8, 17, (0, -5, 27.0), 800, 900), ('Spiel', 'Wally', 45, 30, 42, c, 800, 900), ('Schnabel', 'Wally', 62, 8, 17, (0, -6, 27.0), 800, 900), ('Frontal', 'Wally', 12, 10, 17, (0, -5, 27.0), 800, 900)])
