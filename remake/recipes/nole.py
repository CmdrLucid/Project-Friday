"""King Nole, the last enemy (entity type 165, sprite graphic $07).  Static Blender 5.2 game mesh: figure + halberd.
Form after the official painting the user gave (local only: ~/Project-Friday-Test/figuren_vorlagen/king_nole.jpg), COLOURS AFTER THE SPRITE (golden armour, blue cloth, black body, red eyes).
Painting: small helmet with a spiked crown between enormous shoulder balls, dark slit for eyes and mouth, long cheek plates, three long spikes per shoulder, two lames below, huge flared gauntlets, heavy iron fists, a cloth laid over both shoulders
that hangs down in folds before a black body, halberd: spear point, long socket, hook on one side, bat wing blade on the other.  Sprite: halberd in his RIGHT hand, grey chain mail over thighs and between the cloth, golden belt, cloth down to the
knees in front and to the ankles behind, round knee discs, ringed greaves, pointed shoes that curl up; frames: walk, one blow (halberd up, over the head, wide round his right side, low out to the left; no throw), teleport (golden streak: he vanishes and appears at another place, user).
52 px high = 40 units with the crown, 1.26 x Nigel.  Front is -Y.  Build: blender -b --factory-startup -P nole.py -- --preview
"""
import os
import sys
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, exp, radians, atan2
import bpy
from mathutils import Vector as V, Matrix
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1]/'lib')]
import figurekit as fk
from figurekit import sculpt, body, line, egg, patch, limb, Skin, spike, ring, turned, fist, X, Y, Z, sides
import old_man

out = Path(os.environ.get('LANDSTALKER_REMAKE_ASSETS', Path.home()/'.landstalker_remake/assets'))/'nole'
file = out/'Nole_static.glb'
gold, gold_light, gold_dark, gold_deep = 'ecb450', 'ffe2a0', 'b47c26', '5e3a10'
blue, blue_dark, blue_light = '3f6896', '1d3a5c', '6f96be'
black, mail, mail_dark, eye_red = '1b191f', '8d8f98', '4c4e58', 'ff2a1c'
iron, iron_light, iron_dark = '45464f', 'a9abb5', '24252c'
paths = {-1: [V((-9.4, .8, 29.6)), V((-13.4, 1.6, 22.6)), V((-13.0, -5.4, 20.6))], 1: [V((9.4, .8, 29.6)), V((13.6, 2.2, 22.6)), V((14.4, -1.6, 16.4))]}
ankle = {-1: V((-4.6, -.6, 3.2)), 1: V((4.8, 1.4, 3.2))}


def torso():
    global trunk
    sculpt.group = 'Body'
    with Skin(.22, 7, 3800) as trunk:
        egg(black, (0, .8, 18.6), (4.6, 3.5, 3.0), n=24, r=14)
        egg(black, (0, .6, 21.6), (4.5, 3.4, 3.4), n=24, r=14)
        egg(black, (0, .65, 20.0), (5.1, 4.2, 1.9), n=26, r=14)                                 # fills the belt
        egg(black, (0, .5, 26.4), (7.2, 4.6, 5.0), n=28, r=16)
        egg(black, (0, 1.6, 29.0), (7.4, 3.8, 3.4), n=28, r=16)
        limb(black, [(0, .8, 30.0, 3.0), (0, 0, 32.6, 2.6)], 20, 3)
        for s in sides:
            egg(black, (s*3.2, -2.6, 27.2), (3.2, 2.0, 2.5), (.1, 0, s*.2), 18, 12)
            limb(black, [(s*5.4, .8, 29.2, 3.0), (s*9.0, .8, 29.4, 2.6)], 18, 3)
    # chains across the breast (grey lines of the sprite)
    sculpt.group = 'Metal_Chain'
    for z in (28.4, 26.6, 24.6):
        n = 17
        for i in range(n):
            x = -2.8+5.6*i/(n-1)
            p = trunk.front(x, z-.75*(1-(x/2.8)**2), .10)
            q = trunk.front(x+.01, z-.75*(1-((x+.01)/2.8)**2), .10)
            d = (q-p).normalized()
            m = Matrix((d, Y, d.cross(Y))).transposed()
            egg(mail, p, (.24, .12, .17) if i % 2 else (.24, .17, .12), m.to_euler(), 10, 6)


def around(z, t):
    """how far the body reaches at height z in direction t (0 = front)"""
    d = V((sin(t), -cos(t), 0))
    h = trunk.tree.ray_cast(V((0, .6, z))+d*20, -d)
    return 20-h[3] if h[0] else 3.6


def helmet():
    sculpt.group = 'Dark'
    egg(black, (0, -1.2, 34.6), (2.05, 2.1, 3.1), n=22, r=14)                                   # black inside
    sculpt.group = 'Metal_Helmet'
    # shell: from the front edge of the slit round the back; the front edge is shaped: brow, eye corner, cheek plate
    n, m = 40, 22
    prof = [(31.0, 2.35, 2.45, -1.55), (31.8, 2.55, 2.75, -1.45), (33.0, 2.72, 3.0, -1.2), (34.4, 2.82, 3.12, -1.0), (35.8, 2.80, 3.1, -.9), (37.0, 2.62, 2.92, -.8), (38.0, 2.2, 2.45, -.7), (38.7, 1.5, 1.7, -.65), (39.1, .7, .8, -.6)]
    def size(z):
        for a, b in zip(prof, prof[1:]):
            if z <= b[0]:
                u = max(0, (z-a[0])/(b[0]-a[0]))
                return [a[k]+(b[k]-a[k])*u for k in (1, 2, 3)]
        return prof[-1][1:]
    def slit(z):                                          # half width of the opening as an angle
        if z > 35.45: return 0
        if z > 33.95: return .86*min(1, (35.45-z)/.35)**.6
        return .86+(.26-.86)*min(1, (33.95-z)/.55)
    def shell(d, tint, flip, light):
        rows = []
        for i in range(m*2+1):
            z = 31.0+(39.1-31.0)*i/(2*m)
            z0 = z
            w, h, y = size(z)
            s0 = slit(z)
            row = []
            for j in range(n+1):
                t = s0+(tau-2*s0)*j/n
                low = .9*max(0, 1-min(t, tau-t)/1.4)**1.2*max(0, 1-i/8)                      # cheek plates longer in front
                row.append(sculpt.vertex(V(((w+d)*sin(t), y-(h+d)*cos(t), z0-low*1.6)), tint, light))
            rows.append(row)
        f = sculpt.mesh.faces
        for a, b in zip(rows, rows[1:]):
            for j in range(n):
                q = (a[j], a[j+1], b[j+1], b[j])
                f.append(q if not flip else q[::-1])
        return rows
    o = shell(.0, gold, False, .95)
    top = V((0, -.6, 39.35))
    cap = sculpt.vertex(top, gold, 1.)
    for j in range(n):
        sculpt.mesh.faces.append((o[-1][j], o[-1][j+1], cap))
    # rim round the slit
    for sg in sides:
        pts = []
        for i in range(2, 2*m+1):
            z = 31.0+8.1*i/(2*m)
            if slit(z) <= 0: break
            pts.append(V(sculpt.mesh.coords[o[i][0 if sg > 0 else -1]]))
        end = pts[-1]
        pts.append(V((0, size(35.5)[2]-size(35.5)[1], 35.52)))
        first = V(sculpt.mesh.coords[o[0][0 if sg > 0 else -1]])
        line(gold_light, [(*(p-Y*.05), .17, .17) for p in [first]+pts], X, 8, 1)
    # brow: heavy, comes down to the nose in the middle
    line(gold, [(-2.75, -2.1, 36.1, 0), (-2.1, -3.45, 36.05, .36, .30), (-1.0, -4.05, 35.85, .42, .36), (0, -4.2, 35.5, .44, .40), (1.0, -4.05, 35.85, .42, .36), (2.1, -3.45, 36.05, .36, .30), (2.75, -2.1, 36.1, 0)], Z, 12, 4)
    line(gold, [(0, -4.1, 35.4, 0), (0, -4.3, 35.0, .34, .28), (0, -4.32, 34.6, .20, .2), (0, -4.25, 34.25, 0)], X, 12, 3)       # nose guard
    line(gold_light, [(0, -4.1, 36.2, 0), (0, -3.95, 37.0, .22, .3), (0, -3.0, 38.4, .22, .3), (0, -1.2, 39.35, .2, .3), (0, 1.0, 38.8, .2, .3), (0, 2.1, 37.2, 0)], X, 10, 5)
    # crown: band with five long points
    def on(t, z, d):
        w, h, y = size(z)
        return V(((w+d)*sin(t), y-(h+d)*cos(t), z))
    line(gold_light, [(*on(tau*i/40, 36.75, .12), .46, .22) for i in range(41)], Z, 10, 1)
    line(gold_dark, [(*on(tau*i/40, 36.25, .16), .10, .12) for i in range(41)], Z, 6, 1)
    for t, L, r in ((0, 4.3, .78), (1.02, 3.5, .70), (-1.02, 3.5, .70), (2.2, 3.1, .66), (-2.2, 3.1, .66), (pi, 3.0, .66)):
        p = on(t, 36.8, .05)
        d = V((sin(t)*.62, -cos(t)*(.34 if t == 0 else .62), 1.0 if t == 0 else .72)).normalized()
        spike(gold, p, d, r, L, 14, belly=.60)
    for t in (.5, -.5, 1.6, -1.6, 2.7, -2.7):
        egg(gold_dark, on(t, 36.75, .32), (.24, .24, .24), n=10, r=7)
    # eyes: two glowing slits
    sculpt.group = 'Glow'
    for s in sides:
        a = [V((s*(.45+1.25*u), -3.62+.62*u, 34.28+.52*u)) for u in (0, .25, .5, .75, 1)]
        line(eye_red, [(*p, r, r*.6) for p, r in zip(a, (0, .25, .30, .22, 0))], Y, 12, 4)


def pauldrons():
    for s in sides:
        a, e, w = paths[s]
        u = (e-a).normalized()
        o = V((s, 0, 0))
        c = a+V((s*1.3, -.1, 1.0))
        top = (Z*.80+o*.60).normalized()                  # where the ball looks to
        sculpt.group = 'Metal_Pauldron%d' % s
        R = 5.0
        prof = [(R*cos(q), R*sin(q)) for q in (pi*.60*i/14 for i in range(15))]
        lo = prof[-1]
        prof = [(q, r) for q, r in prof]+[(lo[0]-.10, lo[1]+.22), (lo[0]-.45, lo[1]+.18), (lo[0]-.5, lo[1]-.25), (lo[0]+.4, lo[1]-.5)]
        turned(gold, c, top, prof, 44, lambda i, t: 1 if i < 14 else .9)
        ring(gold_light, c+top*(lo[0]-.22), top, lo[1]+.12, .24, .20, 44, 8)
        for k in range(12):                               # rivets
            t = tau*k/12
            e1 = fk.across(top); e2 = top.cross(e1)
            q = pi*.53
            d = top*cos(q)+(e1*cos(t)+e2*sin(t))*sin(q)
            egg(gold_dark, c+d*R, (.22, .22, .22), n=9, r=6)
        for d, L, r in ((V((s*.12, -.42, 1)), 6.0, 1.12), (V((s*.88, -.15, .72)), 6.2, 1.12), (V((s*1.0, -.38, .02)), 4.8, .98)):
            d = d.normalized()
            spike(gold, c+d*(R-.05), d, r, L, 16, bend=Z*.35, belly=.62)
            ring(gold_dark, c+d*(R+.02), d, r+.06, .13, .16, 20, 7)
        # upper arm, two lames that follow it
        sculpt.group = 'Arm%d' % s
        limb(black, [(*(a+u*.5), 2.1), (*(a+u*4), 1.8), (*e, 1.75), (*e.lerp(w, .5), 1.6), (*w, 1.35)], 16, 3, Y)
        sculpt.group = 'Metal_Lame%d' % s
        for k, (q, r) in enumerate(((3.6, 3.55), (5.3, 3.05))):
            p = a+u*q
            turned(gold, p, -u, [(1.4, r*.80), (.8, r*.97), (.1, r*1.05), (-.75, r*1.10), (-.95, r*1.05), (-.9, r*.9), (0, r*.85)], 32)
            ring(gold_light, p-u*-.78, u, r*1.10, .15, .14, 32, 7)


def gauntlets():
    for s in sides:
        a, e, w = paths[s]
        f = (w-e).normalized()
        u = (e-a).normalized()
        sculpt.group = 'Metal_Gauntlet%d' % s
        # elbow cop with a point, then the great bell, open towards the elbow
        egg(gold, e+(u-f)*.25, (2.35, 2.35, 2.35), n=24, r=16)
        spike(gold, e+(u-f).normalized()*2.2, (u-f), .85, 2.4, 14)
        L = (w-e).length
        prof = [(L*.12, 2.6), (L*.05, 3.65), (L*.09, 3.90), (L*.28, 3.42), (L*.5, 2.72), (L*.72, 2.12), (L*.92, 1.85), (L*1.02, 1.95), (L*1.06, 1.75), (L*1.05, 1.2)]
        turned(gold, e, f, prof, 36)
        ring(gold_light, e+f*L*.07, f, 3.80, .24, .20, 40, 8)
        ring(gold_dark, e+f*L*.42, f, 2.98, .11, .10, 36, 7)
        ring(gold_dark, e+f*L*.58, f, 2.54, .11, .10, 36, 7)
        ring(gold_light, e+f*L*1.0, f, 1.98, .22, .16, 32, 8)


def legs():
    for s in sides:
        g = ankle[s]
        h, k = V((s*2.6, .8, 18.0)), V((s*4.7, g.y-2.6, 10.4))
        sculpt.group = 'Mail%d' % s
        # chain mail: rows of links stand out as fine rings
        u = k-h
        L = u.length
        rows = [(-.02, 0), (0, 2.6)]
        N = 22
        for i in range(N):
            q = L*i/N
            r = 3.0-.75*(i/N)
            rows += [(q+.05, r-.10), (q+L/N*.5, r+.08)]
        turned(mail, h, u, rows+[(L, 2.0), (L+.02, 0)], 44, lambda i, t: .74+.26*((i//2+int(round(t/tau*44))) % 2))
        sculpt.group = 'Metal_Greave%d' % s
        d = (g-k).normalized()
        D = (g-k).length
        # knee: ball with a round disc, a dark hole in the middle
        egg(gold, k, (2.2, 2.2, 2.2), n=24, r=16)
        front = (V((s*.18, -1, .12))).normalized()
        turned(gold_light, k+front*1.7, front, [(0, 1.75), (.35, 1.72), (.55, 1.45), (.50, 1.05), (.32, .85), (.35, .45), (.40, 0)], 30)
        egg(gold_deep, k+front*2.08, (.42, .16, .42), front.to_track_quat('Y', 'Z').to_euler(), 14, 8)
        prof = []
        for i in range(5):                                # five rings that overlap
            q0, q1 = D*(.14+.86*i/5), D*(.14+.86*(i+1)/5)
            r = (2.25, 2.35, 2.2, 1.95, 1.8)[i]
            prof += [(q0, r-.28), (q0+.10, r-.02), ((q0+q1)/2, r+.12), (q1-.12, r+.02), (q1, r-.24)]
        turned(gold, k, d, [(D*.13, 0)]+prof+[(D+.3, 1.3), (D+.31, 0)], 32, lambda i, t: .88 if i % 5 in (0, 1) else 1)
        # shoe: scales, the point curls up
        sculpt.group = 'Metal_Shoe%d' % s
        turn = Matrix.Rotation(s*.24, 3, 'Z')
        at = lambda x, y, z: V((g.x, g.y, 0))+turn@V((x, y, z))
        egg(gold, at(0, .5, 1.75), (1.95, 2.2, 1.75), turn.to_euler(), 22, 14)
        way = [(.6, 1.65, 1.9, 1.62), (-1.0, 1.72, 2.12, 1.70), (-2.5, 1.45, 2.08, 1.42), (-3.9, 1.18, 1.85, 1.15), (-5.2, 1.0, 1.5, .95), (-6.4, 1.05, 1.1, .78), (-7.3, 1.45, .78, .62), (-7.9, 2.15, .5, .45), (-8.0, 2.95, .26, .26)]
        for i in range(len(way)-1):                       # each scale starts a little inside the one behind it
            (y0, z0, w0, h0), (y1, z1, w1, h1) = way[i], way[i+1]
            p, q = V((0, y0, z0)), V((0, y1, z1))
            if i < len(way)-2:
                line(gold, [(*at(*p), 0), (*at(*p.lerp(q, .02)), w0*1.04, h0*1.05), (*at(*p.lerp(q, .5)), (w0+w1)*.52, (h0+h1)*.525), (*at(*p.lerp(q, 1.05)), w1*1.02, h1*1.02), (*at(*p.lerp(q, 1.12)), w1*.86, h1*.86), (*at(*p.lerp(q, 1.13)), 0)], turn@X, 22, 2)
            else:
                line(gold_light, [(*at(*p), 0), (*at(*p.lerp(q, .05)), w0*1.05, h0*1.05), (*at(*p.lerp(q, .6)), w0*.6, h0*.6), (*at(*(q+V((0, .25, .55)))), 0)], turn@X, 14, 3)
        for z in (0,):                                    # sole
            line(gold_deep, [(*at(0, 2.5, .32), 0), (*at(0, 2.0, .3), 1.3, .3), (*at(0, 0, .3), 1.75, .3), (*at(0, -2.5, .3), 1.85, .3), (*at(0, -4.8, .3), 1.35, .28), (*at(0, -6.0, .42), 0)], turn@X, 14, 3)


def fold_sheet(grid_at, nu, nv, tint, hem, th=.22, light=None, hem_from=.94):
    """cloth with a front, a back and closed edges; one strip of a second colour at the lower end.  grid_at(u, v) -> point, normal"""
    light = light or (lambda u, v: 1)
    for c, v0, v1, m in ((tint, 0, hem_from, nv), (hem, hem_from, 1, 2))[:1 if hem_from == 1 else 2]:
        A, B = [], []
        for i in range(m+1):
            v = v0+(v1-v0)*i/m
            ra, rb = [], []
            for j in range(nu+1):
                p, q = grid_at(j/nu, v)
                g = light(j/nu, v)
                ra.append((p+q*th/2, g)); rb.append((p-q*th/2, g*.72))
            A.append(ra); B.append(rb)
        for G, flip in ((A, False), (B, True)):
            rows = [[sculpt.vertex(p, c, g) for p, g in r] for r in G]
            for a, b in zip(rows, rows[1:]):
                for j in range(nu):
                    q = (a[j], a[j+1], b[j+1], b[j])
                    sculpt.mesh.faces.append(q[::-1] if flip else q)
        edges = [([r[0][0] for r in A], [r[0][0] for r in B]), ([r[-1][0] for r in A], [r[-1][0] for r in B])]
        edges.append(([p for p, g in A[-1]], [p for p, g in B[-1]]) if v1 == 1 else ([p for p, g in A[0]], [p for p, g in B[0]]))
        for e, f in edges:
            patch(c, [e, f], lambda a, b: .85)


def cloth():
    """the cloth of the painting: laid over both shoulders, in front two bands beside the black breast, behind one sheet; held by the golden belt, below it down to the knees / ankles"""
    n = 56
    rad = [max(around(20.0, tau*i/n), 4.0)+.62 for i in range(n)]
    for _ in range(4):
        rad = [(rad[i-1]+2*rad[i]+rad[(i+1) % n])/4 for i in range(n)]

    def tucked(p, k, d=-.40):
        """k = 0 the point as it is .. 1 behind the belt"""
        t = atan2(p.x, .6-p.y) % tau
        i = t/tau*n
        r = rad[int(i) % n]+(rad[(int(i)+1) % n]-rad[int(i) % n])*(i % 1)+d
        k = k*k*(3-2*k)
        return p.lerp(V((sin(t)*r, .6-cos(t)*r, p.z)), k)
    o = lambda x: V((x, .8, 26.6))
    def reach(x, q):                                      # q = angle: 0 front, 90 up, 180 back
        d = V((0, -cos(q), sin(q)))
        h = trunk.tree.ray_cast(o(x)+d*20, -d)
        return 20-h[3] if h[0] else 3.0
    def seat(x, v):
        """v 0 at the belt in front .. 1 at the belt behind; returns point and normal of the bare way over the shoulder"""
        a, b = .34, .66
        if a <= v <= b:
            q = pi*(v-a)/(b-a)
            d = V((0, -cos(q), sin(q)))
            return o(x)+d*max(reach(x, q), 3.9+.5*sin(q)), d
        k = (a-v)/a if v < a else (v-b)/(1-b)
        front = v < a
        q = 0 if front else pi
        y0 = max(reach(x, q), 3.9)
        z = 26.6-6.2*k
        d = -Y if front else Y
        h = trunk.tree.ray_cast(V((x, .8, z))+d*20, -d)
        r = 20-h[3] if h[0] else 3.0
        r = max(r, y0+((3.75 if front else 3.95)-y0)*k)
        return V((x, .8, z))+d*r, d
    M = 72
    for s in sides:
        sculpt.group = 'Cloth%d' % s
        N = 26
        P = []
        for i in range(M+1):
            v = i/M
            e_ = abs(2*v-1)                               # 1 at the belt, 0 on top
            back = v > .5
            x0 = (2.15-.5*e_) if not back else 2.15*(1-min(1, (v-.5)/.055))    # behind both halves meet in the middle
            x1 = 7.7-3.3*max(0, e_-.25)**1.3
            row = []
            for j in range(N+1):
                u = j/N
                x = s*(x0+(x1-x0)*u)
                p, d = seat(x, v)
                f_ = .27*sin(u*tau*2.3+.8+1.5*e_)*(.25+.9*e_)*(1 if u > .02 or not back else 0)
                row.append((p+d*(.42+f_), .84+.16*sin(u*tau*2.3+.8+1.5*e_)))
            P.append(row)
        for _ in range(3):                                # hanging cloth is smoother than the muscles below it
            P = [[((P[max(i-1, 0)][j][0]+P[i][j][0]*2+P[min(i+1, M)][j][0])/4, P[i][j][1]) for j in range(N+1)] for i in range(M+1)]
        P = [[(tucked(q, max(0, abs(2*i/M-1)-.62)/.38), g) for q, g in r] for i, r in enumerate(P)]
        def at(u, v, P=P, s=s):
            i, j = round(v*M), round(u*N)
            p = P[i][j][0]
            a = P[min(i+1, M)][j][0]-P[max(i-1, 0)][j][0]
            b = P[i][min(j+1, N)][0]-P[i][max(j-1, 0)][0]
            n = a.cross(b).normalized()*(s)
            return p, n if n.dot(seat(p.x, v)[1]) > 0 else -n
        first = len(sculpt.mesh.faces)
        fold_sheet(at, N, M, blue, blue, .24, lambda u, v, P=P: P[round(v*M)][round(u*N)][1], 1)
        if s > 0:
            sculpt.mesh.faces[first:] = [f[::-1] for f in sculpt.mesh.faces[first:]]
        for j in (0, N):
            line(blue_light, [(*P[i][j][0], .20, .20) for i in range(0, M+1 if j else int(M*.56), 1)], X, 8, 1)
    # belt
    sculpt.group = 'Metal_Belt'
    P = lambda i, z, d=0.: V((sin(tau*i/n)*(rad[i % n]+d), .6-cos(tau*i/n)*(rad[i % n]+d), z))
    line(gold, [(*P(i, 20.0), .72, .30) for i in range(n+1)], Z, 12, 1)
    for z in (19.42, 20.58):
        line(gold_light, [(*P(i, z, .16), .13, .16) for i in range(n+1)], Z, 7, 1)
    for i in range(3, n-2, 5):
        egg(gold_dark, P(i, 20.0, .30), (.26, .26, .26), n=10, r=7)
    turned(gold_light, P(0, 20.0, .22), -Y, [(0, 1.45), (.3, 1.42), (.5, 1.15), (.45, .85), (.3, .7), (.62, .35), (.7, 0)], 28)
    # below the belt: front two bands with mail between them, behind one long sheet
    sculpt.group = 'Mail_Front'
    def apron(u, v):
        x = -1.9+3.8*u
        return tucked(V((x, -4.0-.5*v-.35*(1-(x/1.9)**2)+.10*sin(v*60), 19.9-8.5*v)), max(0, 1-v*5), -.35), -Y
    fold_sheet(apron, 12, 48, mail, mail_dark, .25, lambda u, v: .74+.26*((int(u*12+.01)+int(v*48+.01)) % 2), .97)
    for s in sides:
        sculpt.group = 'Panel_F%d' % s
        def at(u, v, s=s):
            x = s*(1.7+(2.9+.5*v)*u)
            f_ = .30*sin(u*tau*1.6+.7+v)*(.2+v)
            return tucked(V((x, -4.35+.60*u*u-.95*v*(1-.25*u)-f_, 20.0-(9.4-.8*u)*v)), max(0, 1-v*5), -.18), -Y
        fold_sheet(at, 18, 22, blue, blue_light, .22, lambda u, v: .86+.14*sin(u*tau*1.6+.7+v), .955)
    sculpt.group = 'Panel_B'
    def at(u, v):
        t = -1+2*u
        f_ = .38*sin(u*tau*3+.4)*(.2+v)
        return tucked(V((t*(4.3+.5*v), 4.9-.9*t*t+1.0*v+f_, 20.0-14.5*v)), max(0, 1-v*7), -.18), Y
    fold_sheet(at, 36, 30, blue, blue_light, .24, lambda u, v: .84+.16*sin(u*tau*3+.4), .965)


def halberd(grip, d, blade_side):
    """separate object.  d = up the shaft, blade_side = direction of the great blade"""
    d = V(d).normalized()
    b = V(blade_side)
    b = (b-d*b.dot(d)).normalized()
    f = d.cross(b)
    at = lambda q, a=0, w=0: V(grip)+d*q+b*a+f*w
    sculpt.group = 'Shaft'
    line(iron_dark, [(*at(-16.2), 0), (*at(-16.1), .55), (*at(-15.4), .72), (*at(0), .70), (*at(8.0), .70), (*at(8.1), 0)], f, 16, 2)
    sculpt.group = 'Metal_Gold'
    turned(gold, at(-16.0), d, [(-1.7, 0), (-1.0, .45), (0, .95), (.9, 1.0), (1.3, .82), (1.35, .6)], 18)
    for q in (-6.0, 5.2):
        ring(gold, at(q), d, .74, .30, .17, 20, 8)
    turned(gold, at(7.4), d, [(-.5, .7), (-.35, 1.15), (.1, 1.28), (.5, 1.15), (.8, 1.0)], 24)
    turned(gold, at(18.2), d, [(-.7, 1.0), (-.35, 1.2), (.15, 1.25), (.55, 1.0), (.9, .7)], 24)
    sculpt.group = 'Metal_Socket'
    turned(iron, at(8.0), d, [(-.2, .8), (.0, 1.02), (5, 1.05), (9.9, 1.02), (10.1, .8)], 22)
    # spear point: four edges
    rows = []
    for q, r in ((18.6, .55), (19.2, .95), (20.3, 1.45), (21.2, 1.35), (23.6, .72), (26.4, 0)):
        rows.append([at(q, r*cos(t)*(1 if k % 2 == 0 else .42), r*sin(t)*.62) if r else at(q) for k, t in enumerate(tau*i/8 for i in range(8))] if r else [at(q)])
    for r1, r2 in zip(rows, rows[1:]):
        sculpt.mesh.surface([[sculpt.vertex(p, iron_light) for p in r1], [sculpt.vertex(p, iron_light) for p in r2]])

    def plate(tint, edge_tint, root, edge, thick, sharp=.72):
        """blade between a root line on the socket and its edge (two lists of (q, a) of equal length)"""
        n = len(root)
        def ringat(k):
            w = thick*(1-k)**.8
            pts = [(r[0]+(e[0]-r[0])*k, r[1]+(e[1]-r[1])*k) for r, e in zip(root, edge)]
            return [at(q, a, w) for q, a in pts]+[at(q, a, -w) for q, a in pts[::-1]]
        for c, ks in ((tint, (0, .25, .5, sharp)), (edge_tint, (sharp, .86, 1))):
            sculpt.mesh.surface([[sculpt.vertex(p, c) for p in ringat(k)] for k in ks])

    def curve(pts, k=5):
        q = [V((a, b, 0)) for a, b in pts]
        return [(p.x, p.y) for p in sculpt.spline(q, k)]
    # great blade like a bat's wing: long point up beside the spear, long point down to the hand
    k = 8
    outer = curve([(23.6, 5.0), (21.4, 6.5), (18.0, 7.4), (14.0, 7.7), (10.0, 7.4), (5.6, 6.2), (.8, 4.1)], k)
    inner = curve([(23.6, 5.0), (20.6, 2.9), (18.0, 1.0), (13.6, .85), (9.0, 1.0), (6.4, 2.7), (.8, 4.1)], k)
    plate(iron, iron_light, inner, outer, .42, .80)
    # hook on the other side, bent down
    o = curve([(17.4, -.9), (16.8, -2.6), (15.2, -4.6), (12.4, -6.2)], 5)
    i_ = curve([(13.2, -.9), (13.7, -2.0), (13.6, -3.6), (12.4, -6.2)], 5)
    n = len(o)
    m = [((a+c)/2, (b+e)/2) for (a, b), (c, e) in zip(o, i_)]
    for c, r1, r2, w1, w2 in ((iron_light, o, m, 0, .36), (iron, m, i_, .36, .0)):
        for sg in (1, -1):
            A = [sculpt.vertex(at(q, a, sg*w1*(1-k/(n-1))), c) for k, (q, a) in enumerate(r1)]
            B = [sculpt.vertex(at(q, a, sg*w2*(1-k/(n-1))), c) for k, (q, a) in enumerate(r2)]
            for k in range(n-1):
                sculpt.mesh.faces.append((A[k], A[k+1], B[k+1], B[k]))


def make(hanging=False):
    """king and halberd as two objects; hanging = rest pose for the rig (right arm down like the left)"""
    if hanging:
        paths[-1] = [V((-q.x, q.y, q.z)) for q in paths[1]]
    sculpt.start()
    torso()
    helmet()
    pauldrons()
    gauntlets()
    legs()
    cloth()
    r, l = paths[-1], paths[1]
    up = V((.25, -1, 0)).normalized() if hanging else V((-.03, .04, 1)).normalized()
    grip = fist(-1, r, up, V((-1, 0, 0)), .72, 'Metal_Hand.R', 1.28, gold, gold_light, square=hanging)
    fist(1, l, V((-.25, -1, 0)), V((1, 0, 0)), .10, 'Metal_Hand.L', 1.28, gold, gold_light)
    fk.count()
    king = old_man.finish('Nole', 1)
    f, g = (r[2]-r[1]).normalized(), (l[2]-l[1]).normalized()
    blade = V((-1, -.25, 0))
    if hanging:
        up = (up-f*up.dot(f)).normalized()
        blade = -up.cross(f)+f*.25
    halberd(grip, up, blade)
    weapon = old_man.finish('Halberd', 1)
    low = min(v.co.z for v in king.data.vertices)
    for ob in (king, weapon):
        for v in ob.data.vertices:
            v.co.z -= low
    d, th = Z*low, V((-.25, -1, 0))
    rest = dict(arm={'.L': [q-d for q in l], '.R': [q-d for q in r]}, hands={'.L': (g, (th-g*th.dot(g)).normalized()), '.R': (f, up)}, grip=grip-d, blade=blade.normalized(), low=low,
                legs={n: (V((s*2.6, .8, 18.0))-d, V((s*4.7, ankle[s].y-2.6, 10.4))-d, ankle[s]-d) for n, s in (('.L', 1), ('.R', -1))})
    return king, weapon, rest


def metal(king, weapon):
    fk.shiny(king, {'Metal_': (.62, .33)})
    fk.shiny(weapon, {'Metal_': (.62, .33), 'Shaft': (.4, .45)})
    # the eyes glow by themselves
    g = {v.index for v in king.data.vertices if king.vertex_groups[v.groups[0].group].name == 'Glow'}
    m = king.data.materials[0].copy()
    m.name = 'Nole glow'
    bs = m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Emission Color'].default_value = (1, .035, .015, 1)
    bs.inputs['Emission Strength'].default_value = 1.6
    king.data.materials.append(m)
    for p in king.data.polygons:
        if p.vertices[0] in g:
            p.material_index = len(king.data.materials)-1


def beam():
    """the golden light of his teleport (sprite: a spindle 18 x 60 px, dark in the middle, with ragged streaks), 49 high, its axis at the origin"""
    import random
    rnd = random.Random(7)
    obs = []
    def light(name, col, alpha, power):
        m = bpy.data.materials.new(name)
        b = m.node_tree.nodes.get('Principled BSDF')
        b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = power
        b.inputs['Alpha'].default_value = alpha; b.inputs['Roughness'].default_value = 1
        m.surface_render_method = 'BLENDED'
        return m
    H = 49.
    me = bpy.data.meshes.new('Beam')
    v, f, k = [], [], []
    def spindle(r, z0, z1, mat, cx=0, cy=0, n=20, m=18, rag=0.):
        i0 = len(v)
        for i in range(m+1):
            u = i/m
            w = r*sin(pi*u)**.62
            for j in range(n):
                t = tau*j/n
                q = w*(1+rag*(rnd.random()-.5)) if 0 < i < m else 0
                v.append((cx+q*cos(t), cy+q*sin(t), z0+(z1-z0)*u))
        for i in range(m):
            for j in range(n):
                f.append((i0+i*n+j, i0+i*n+(j+1) % n, i0+(i+1)*n+(j+1) % n, i0+(i+1)*n+j)); k.append(mat)
    spindle(6.4, 0, H, 0)
    spindle(4.3, 1.5, H-3, 1)
    spindle(1.7, 3, H-6, 2)
    for i in range(22):                                   # streaks that stand up at the rim
        a = tau*i/22+rnd.random()*.2; q = 4.6+2.4*rnd.random(); z = 3+26*rnd.random(); L = 9+15*rnd.random()
        spindle(.24+.16*rnd.random(), z, z+L, 2 if i % 3 else 1, q*cos(a), q*sin(a), 6, 6)
    me.from_pydata(v, [], f)
    for q in (light('Beam outer', (1, .50, .10), .28, 1.6), light('Beam inner', (1, .66, .22), .55, 2.4), light('Beam core', (1, .90, .62), 1., 3.2)):
        me.materials.append(q)
    for p, q in zip(me.polygons, k):
        p.material_index = q; p.use_smooth = True
    ob = bpy.data.objects.new('Beam', me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


if __name__ == '__main__':
    out.mkdir(exist_ok=True, parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    king, weapon, _ = make()
    metal(king, weapon)
    fk.export([king, weapon], file)
    if '--preview' in sys.argv:
        fk.orc.out = out
        c = (0, -1, 22)
        fk.preview({'Nole': file}, [('Vorne', 'Nole', -14, 8, 56, c, 900, 900), ('Links', 'Nole', 50, 12, 56, c, 900, 900), ('Hinten', 'Nole', 155, 14, 56, c, 900, 900), ('Seite', 'Nole', -90, 8, 56, c, 900, 900),
                                    ('Gesicht', 'Nole', -14, 6, 22, (0, -2, 34), 900, 900), ('Spiel', 'Nole', 45, 30, 56, c, 900, 900), ('Brust', 'Nole', 40, 24, 18, (0, -3, 24), 900, 900), ('Ruecken', 'Nole', 170, 20, 24, (0, 3, 28), 900, 900)])
