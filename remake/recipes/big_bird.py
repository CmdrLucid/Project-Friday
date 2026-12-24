"""The strange big bird that carries Nigel and Friday to Mercator's island in the intro (no entity: the scene draws him itself; frames 11700 to 12900 of docs/replays/new_game_intro_shrine_cave.txt).  Static Blender 5.2 game mesh.
Form after the official picture the user gave (local only: ~/Project-Friday-Test/figuren_vorlagen/vogel_intro.jpg): eagle with a tousled crest, flying goggles pushed up on the forehead, small sly eyes, open laughing hooked beak, long shaggy beard of
neck feathers, broad wings with fingers of separate primaries, light seams on the coverts, long fan tail, brown feet tucked under it.  COLOURS AFTER THE GAME: slate blue-black feathers, golden brown leading edge, neck and wing bow, pale straw head,
cream beak, blue glasses with a red strap, tan tail with dark stripes, yellow feet.
Measured on the game picture (U = x - y): beak to tail 115 units, span 141 to 150, Nigel 32 high.  Front is -Y, his back is about 51 above the origin (he only flies; the game sets the height), Nigel's seat = SEAT.
Every feather is a closed blade of its own (group name = kind, side, number), so the wings can fold: big_bird_moves.py.   Build: blender -b --factory-startup -P big_bird.py -- --preview
"""
import os
import sys
import random
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, exp, radians
import bpy
from mathutils import Vector as V, Matrix as M
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1]/'lib')]
import figurekit as fk
from figurekit import sculpt, body, line, egg, patch, limb, Skin, spike, ring, turned, eye, X, Y, Z, sides
import old_man

out = Path(os.environ.get('LANDSTALKER_REMAKE_ASSETS', Path.home()/'.landstalker_remake/assets'))/'big_bird'
file = out/'Big_Bird_static.glb'
slate, slate_light, slate_dark = '3a3b49', '5b6180', '23232b'
gold, gold_light, gold_dark = '8a6a34', 'c2a068', '4f3a1a'
straw, straw_light, face_ = 'd6c186', 'efe2b4', 'b08c50'
tan, tan_dark = 'b39a72', '5c482e'
beak, beak_light, beak_dark, mouth, tongue = 'ecc65a', 'f6e6a8', '8f6a24', '7c2a22', 'd98a7c'
foot, foot_dark, claw = 'c9a03a', '7d5c1c', '2c2620'
glass, glass_dark, frame_, strap = '62c0ee', '1f5f94', 'd9dde4', 'a83224'
white, iris, black = 'f6efd8', '7a4a1c', '17120f'
SEAT = V((0, -4, 50.6))
rnd = random.Random(12)


def feather(group, c, root, d, up, L, W, bend=.10, sweep=0., point=False, tip=None, tip_from=.80, g0=.66, g1=1., n=8, flat=.16, rachis=None):
    """closed blade: d = where it points, up = its upper side; bends down by bend * L, tip = colour of the end"""
    d, up = V(d).normalized(), V(up)
    up = (up-d*up.dot(d)).normalized()
    side = d.cross(up)
    def width(t):
        a = min(1, (t/.22)**.6) if t > 0 else 0
        if point:
            return W*a*max(0, 1-max(0, (t-.35)/.65)**1.7)
        return W*a*(.86+.14*min(1, t/.6))*sqrt(max(0, 1-max(0, (t-.74)/.26)**2.2))
    stations = [0]+[.90*(i/(n-1))**.9 for i in range(1, n)]+[.955, .987, 1]
    if tip:
        stations = sorted(set(q for q in stations if abs(q-tip_from) > .05) | {tip_from})
    def ring_at(t, col):
        p = V(root)+d*(L*t)-up*(bend*L*t*t)+side*(sweep*L*t*t)
        w = width(t)
        g = g0+(g1-g0)*t
        if t in (0, 1) or w < .01:
            return [sculpt.vertex(p, col, g)]
        h = flat*W*(1-.55*t)
        prof = ((-1, -.55*h, .86), (-.48, .35*h, .97), (0, h, 1.10), (.48, .35*h, .97), (1, -.55*h, .86), (0, -.50*h-.05, .62))
        o = []
        for q, z, k in prof:
            o.append(sculpt.vertex(p+side*(q*w)+up*z, col, min(1, g*k)))
        return o
    sculpt.group = group
    parts = [(c, [t for t in stations if not tip or t <= tip_from])]
    if tip:
        parts.append((tip, [t for t in stations if t >= tip_from]))
    for col, ts in parts:
        sculpt.mesh.surface([ring_at(t, col) for t in ts])


# ---- body --------------------------------------------------------------------------------------------------------------
AX = [(-33, 41.5, 5.2, 5.4), (-26, 40.8, 7.8, 7.8), (-17, 40.3, 10.8, 9.8), (-6, 40.0, 11.8, 10.6), (6, 40.4, 10.6, 9.6), (17, 41.3, 7.8, 7.2), (26, 42.2, 5.2, 4.8), (32, 42.6, 3.2, 3.0)]      # y, z, half width, half height


def trunk(y):
    for a, b in zip(AX, AX[1:]):
        if y <= b[0]:
            u = max(0, (y-a[0])/(b[0]-a[0])); u = u*u*(3-2*u)
            return [a[k]+(b[k]-a[k])*u for k in (1, 2, 3)]
    return AX[-1][1:]


def on_trunk(y, t, lift=0.):
    """t = 0 on the back, + to his left"""
    z, w, h = trunk(y)
    n = V((sin(t)/w, 0, cos(t)/h)).normalized()
    return V((w*sin(t), y, z+h*cos(t)))+n*lift, n


def torso():
    sculpt.group = 'Body'
    rows = []
    ys = [-33+65*i/26 for i in range(27)]
    rows.append([sculpt.vertex(V((0, -35.5, 41.5)), slate)])
    for y in ys:
        rows.append([sculpt.vertex(on_trunk(y, tau*j/32)[0], slate if y > -20 else gold, .70+.25*cos(tau*j/32)) for j in range(32)]) if y <= -20 or y > -17.6 else rows.append([sculpt.vertex(on_trunk(y, tau*j/32)[0], slate, .70+.25*cos(tau*j/32)) for j in range(32)])
    rows.append([sculpt.vertex(V((0, 34, 42.7)), slate)])
    sculpt.mesh.surface(rows)
    # feathers lie like tiles, from the tail forward so that the front ones cover the next
    k = 0
    for i, y in enumerate(range(26, -20, -5)):
        z, w, h = trunk(y)
        n = max(9, round(2.05*w)+2)
        for j in range(n):
            t = tau*(j+.5*(i % 2))/n-pi
            p, nn = on_trunk(y, t, -.15)
            L = 9.5+1.5*rnd.random()
            back = abs(t) < 1.75
            feather('Tile%d' % (1 if y > 4 else 2), slate if back else gold, p-Y*2, (nn*.10+Y+V((rnd.uniform(-.06, .06), 0, 0))), nn, L, 2.9*w/11+1.0, .07, tip=(slate_light if rnd.random() < .55 else None) if back else gold_light, tip_from=.78, g0=.55, g1=.95, n=5, flat=.12)
            k += 1


def tail():
    n = 13
    order = sorted(range(n), key=lambda i: -abs(i-(n-1)/2))  # the middle ones lie on top
    for r, i in enumerate(order):
        a = -1+2*i/(n-1)
        t = radians(27)*a
        s = '.L' if a > .01 else '.R' if a < -.01 else '.M'
        root = V((3.4*a, 24+1.5*(1-abs(a)), 43.0+.10*r-.7*abs(a)))
        d = V((sin(t), cos(t), .02))
        L = 38-4.0*abs(a)**2
        feather('Tail%s%02d' % (s, i), tan, root, d, Z+X*.10*a, L, 3.3, .05, sweep=0, tip=tan_dark, tip_from=.90, g0=.50, g1=1., n=9, flat=.10)
        for q in (-.42, .42):                             # dark stripes along the vane as on the sprite
            sd = d.cross(Z).normalized()
            sculpt.group = 'Tail%s%02d' % (s, i)
            line(tan_dark, [(*(root+d*L*u+sd*q*3.0*min(1, u*2.2)+Z*(.13-.05*L*u*u+.18)), 0 if u in (.22, .88) else .26, .07) for u in (.22, .40, .62, .80, .88)], Z, 6, 2)
    for i in range(9):                                    # cover the roots
        a = -1+2*i/8
        feather('Tail.M%02d' % (20+i), slate, V((3.6*a, 21, 44.0-.8*a*a)), V((sin(.42*a), cos(.42*a), .02)), Z+X*.25*a, 15-2*abs(a), 2.7, .06, tip=slate_light, tip_from=.8, n=6)


def feet():
    for s in sides:
        g = 'Foot%d' % s
        sculpt.group = g
        hip, heel = V((s*5.5, 13, 34.5)), V((s*5.6, 25, 33.0))
        limb(gold, [(*hip, 3.4), (*hip.lerp(heel, .55), 2.4), (*heel.lerp(hip, .18), 1.5)], 14, 3)     # feathered thigh
        limb(foot, [(*heel.lerp(hip, .25), 1.15), (*heel, 1.25), (*(heel+V((0, 4.5, -.3))), 1.15)], 12, 3)
        palm = heel+V((0, 5.6, -.4))
        egg(foot, palm, (1.6, 1.6, 1.2), n=14, r=9)
        for x, L in ((-1.35, 5.2), (0, 6.0), (1.35, 5.2)):  # toes trail and curl
            d = V((x*.28, 1, -.05)).normalized()
            pts = [palm+V((x*.6, .4, 0)), palm+V((x*.8, 0, .25))+d*L*.45, palm+V((x*.8, 0, -.15))+d*L*.8, palm+V((x*.8, 0, -1.2))+d*L]
            limb(foot, [(*pts[0], .85), (*pts[1], .80), (*pts[2], .70), (*pts[3], .58)], 10, 3)
            for u in (.35, .6, .82):
                p = pts[0].lerp(pts[3], u)
                egg(foot_dark, p+Z*(.62+.35*sin(pi*u)), (.62, .22, .22), n=8, r=5)
            spike(claw, pts[3]-Z*.2, V((x*.10, .55, -.85)), .46, 2.3, 10, bend=V((0, -.8, -.1)))
        spike(claw, palm-Y*1.4-Z*.9, V((0, -.4, -1)), .46, 2.1, 10, bend=V((0, .8, 0)))


# ---- wings: laid out for his left side, x outwards ----------------------------------------------------------------------------------------------
JOINTS = [V((8.5, -11, 45)), V((26, -8, 47.6)), V((45, -12, 50)), V((57, -10, 51))]      # shoulder, elbow, wrist, end of the hand


def lead(x):
    way = ((6, -15), (14, -19.2), (24, -20.6), (36, -20.8), (44, -20.4), (50, -18.6), (55, -15.6), (59, -11.5), (61, -8))
    for a, b in zip(way, way[1:]):
        if x <= b[0]:
            return a[1]+(b[1]-a[1])*max(0, (x-a[0])/(b[0]-a[0]))
    return way[-1][1]


def chord(x): return 15.5-4.0*max(0, (x-10)/35) if x < 45 else max(1.5, 11.5-.62*(x-45))
def height(x): return 44.2+.145*(x-8.5)+(.8*sin(pi*min(1, max(0, (x-8)/50))))


def wing(s):
    m = lambda p: V((s*p[0], p[1], p[2]))
    sg = '.L' if s > 0 else '.R'
    # the arm: closed airfoil, thick in front
    sculpt.group = 'Arm'+sg
    prof = ((0, 0), (.04, .62), (.14, 1.0), (.32, 1.0), (.62, .62), (1, .06), (.62, -.32), (.30, -.62), (.10, -.55))
    rows = []
    xs = [5, 8, 12, 17, 22, 26, 30, 35, 40, 44, 47, 50, 53, 56, 58.5, 60.5]
    top_ = lambda x, u: V((x, lead(x)+chord(x)*u, height(x)+(2.7-.028*x)*sum(((1-abs(u-a)/.18)*b if abs(u-a) < .18 else 0) for a, b in ((.14, 1), (.32, 1)))))
    def pt(x, u, h): return m((x, lead(x)+chord(x)*u, height(x)+(3.1-.036*x)*h))
    for x in xs:
        rows.append([sculpt.vertex(pt(x, u, h), gold, .80+.20*max(0, h)) for u, h in prof])
    rows = [[sculpt.vertex(m((4, -9, 43.5)), gold)]]+rows+[[sculpt.vertex(m((61.3, -7.6, height(61))), gold)]]
    sculpt.mesh.surface(rows)
    # pale wing bow along the front edge
    line(gold_light, [(*pt(x, .035, .50), 0 if i in (0, 12) else .85-.008*x, .42) for i, x in enumerate((8, 12, 17, 22, 27, 32, 37, 42, 46, 50, 54, 57, 60))], Z, 9, 2)
    up = lambda x: V((-.145*s, 0, 1))
    # flight feathers, the inner one always over the next outer one
    P, S_ = 10, 14
    for i in range(P-1, -1, -1):                          # primaries: 0 = innermost
        u = i/(P-1)
        a = radians(16+66*u**.95)
        x = 45.5+14*u
        root = m((x, lead(x)+chord(x)*(.72-.25*u), height(x)+.15-.10*i*.3))
        L = 25.5+4.5*sin(pi*(.25+.55*u))-4.5*u
        feather('Prim%s%02d' % (sg, i), slate_dark, root, V((s*sin(a), cos(a), .03+.05*u)), up(x), L, 2.35-.35*u, -.07, sweep=-s*.05 if True else 0, tip=gold_light, tip_from=.80, g0=.62, g1=1., n=9, flat=.13)
    for i in range(S_-1, -1, -1):                         # secondaries
        u = i/(S_-1)
        x = 9+35.5*u
        a = radians(-5+19*u*u)
        root = m((x, lead(x)+chord(x)*.80, height(x)+.12))
        feather('Sec%s%02d' % (sg, i), slate, root, V((s*sin(a), cos(a), -.03)), up(x), 24.5+1.6*sin(9*u)+.8*rnd.random(), 2.25, .05, tip=slate_light if i % 3 else tan, tip_from=.87, g0=.55, g1=1., n=8, flat=.12)
    # coverts: rows that lie over each other like tiles; light seams (picture) on the big ones
    for i in range(8, -1, -1):
        u = i/8
        x = 46+12.5*u; a = radians(18+58*u)
        feather('Prim%s%02d' % (sg, 30+min(9, round(u*9))), slate, m((x, lead(x)+chord(x)*(.50-.20*u), height(x)+.75)), V((s*sin(a), cos(a), 0)), up(x), 12-2.5*u, 1.95, .06, tip=tan, tip_from=.82, n=6)
    for row, (c0, L, W, n, col, tipc, gl) in enumerate(((.62, 13.0, 1.95, 15, slate, tan, 1.), (.40, 9.0, 1.85, 16, slate, slate_light, 1.), (.22, 7.0, 1.75, 17, gold, gold_light, .95), (.08, 6.0, 1.6, 17, gold, None, .95))):
        for i in range(n-1, -1, -1):
            x = 8+(37.5+3.0*row)*(i+.5*(row % 2))/(n-1)
            if x > 57: continue
            a = radians(-3+16*(x/45)**2+rnd.uniform(-2, 2))
            z = height(x)+(3.1-.036*x)*(.62, .92, 1.0, .72)[row]+.12
            feather('Cov%s%02d' % (sg, round(x)), col, m((x, lead(x)+chord(x)*c0, z)), V((s*sin(a), cos(a), (-.17, -.13, -.06, .06)[row])), up(x), L+rnd.random(), W, .04, tip=tipc, tip_from=.80, g0=.60, g1=gl, n=5, flat=.14)
    # feathers over the shoulder close the gap to the back
    for i in range(7):
        t = i/6
        p, nn = on_trunk(-17+19*t, s*.80, .2)
        feather('Shoulder'+sg, slate, p, V((s*.34, 1, .03)), nn+Z*.6, 13, 3.0, .10, tip=slate_light, tip_from=.8, n=6)


# ---- neck and head --------------------------------------------------------------------------------------------------------------------------------
HEAD = V((0, -40.5, 46.5))


def ruff():
    """rows of long feathers from the head back over neck and breast; below the beak they are longest: the beard"""
    # base under them
    sculpt.group = 'Neck'
    limb(gold, [(0, -24, 41.3, 8.0), (0, -31, 42.8, 6.9), (0, -36.5, 45.0, 5.9)], 24, 4)
    rows = 6
    for r in range(rows):                                 # 0 = lowest row at the breast
        u = r/(rows-1)
        c = V((0, -22.5-14.5*u, 41.2+4.6*u))
        ax = V((0, .93, -.30+.05*u)).normalized()         # feathers run backwards along the neck
        e1 = (Z-ax*Z.dot(ax)).normalized()
        R = 8.4-2.2*u
        n = 20-r
        for j in range(n):
            t = tau*(j+.5*(r % 2))/n
            low = max(0, -cos(t))                         # 1 below
            q = e1*cos(t)+X*sin(t)
            p = c+q*R*(1+.10*low)
            L = (10.5+1.5*rnd.random())*(1+.50*low*u)
            d = ax*(1-.45*low*u)+q*(.20+.10*low)-Z*(.75*low*u)+X*rnd.uniform(-.08, .08)
            col = (gold, gold, gold_light, gold, straw, straw)[r] if rnd.random() < .75 else (gold_light, gold_dark, gold, straw, gold_light, gold_light)[r]
            feather('Ruff%d' % r, col, p, d, q, L, 1.75-.12*u, .05-.12*low*u, sweep=rnd.uniform(-.06, .06), point=True, tip=None, g0=.55, g1=1., n=6, flat=.20)


def head():
    global face
    H = HEAD
    sculpt.group = 'Head'
    with Skin(.24, 6, 5200) as face:
        egg(straw, H, (6.1, 6.4, 5.9), n=28, r=18)
        egg(straw, H+V((0, -.2, -2.3)), (5.2, 4.3, 3.9), (.1, 0, 0), 24, 16)                     # cheeks: they end behind the corner of the beak (user 2026-12-24: 'Schnabel und einen Mund')
        egg(straw, H+V((0, 3.0, 1.0)), (5.4, 5.2, 5.2), n=22, r=14)
        for s in sides:                                   # brow hangs over the eye, outer end high: sly
            line(straw, [(s*.8, H.y-5.9, H.z+1.7, 0), (s*1.8, H.y-6.0, H.z+2.35, .75), (s*3.4, H.y-5.0, H.z+3.0, .90), (s*4.9, H.y-3.2, H.z+2.9, .8), (s*5.8, H.y-1.2, H.z+2.6, 0)], Y, 14, 4)
    # eyes: small, half shut, both look to his left, where the passenger pays
    for s in sides:
        sculpt.group = 'Eye%d' % s
        eye(face.hit((s*2.75, -95, H.z+.10), Y)[0]+V((0, .55, 0)), (s*.42, -1, .06), 1.50, s, white, iris, black, straw, gold_dark, face_, slope=.22, open_=.42, under=-.50, size=(.56, .50, .27), drop=.06, lid_group='Lid%d' % s)
    # beak
    y0, z0 = H.y-5.0, H.z-1.7
    def bill(group, c, way, pinch, gain=lambda k: 1, n=26):
        sculpt.group = group
        pts = list(sculpt.spline([V((y, z, w)) for y, z, w, up, dn in way], 5))
        hs = list(sculpt.spline([V((up, dn, 0)) for y, z, w, up, dn in way], 5))
        rows = []
        for i, (q, h) in enumerate(zip(pts, hs)):
            a, b = pts[max(0, i-1)], pts[min(len(pts)-1, i+1)]
            d = V((0, b.x-a.x, b.y-a.y)).normalized(); nn = X.cross(d)
            if nn.dot(V((0, -.5, .5))) < 0: nn = -nn
            o = V((0, q.x, q.y))
            if q.z < .02:
                rows.append([sculpt.vertex(o, c)]); continue
            rows.append([sculpt.vertex(o+X*(q.z*sin(t)*(1-pinch*max(0, cos(t))**1.5))+nn*((h.x if cos(t) > 0 else h.y)*cos(t)), c, gain(cos(t))) for t in (tau*j/n for j in range(n))])
        sculpt.mesh.surface(rows)
    G = lambda k: .90+.10*k
    bill('Beak', beak, [(y0+1.6, z0+.5, 3.3, 2.1, .5), (y0-.6, z0+.6, 3.35, 2.5, .55), (y0-3.0, z0+.45, 2.85, 2.5, .55), (y0-5.2, z0-.15, 2.10, 2.1, .55), (y0-6.9, z0-1.5, 1.25, 1.35, .55), (y0-7.45, z0-3.2, .62, .65, .45), (y0-7.25, z0-4.5, 0, 0, 0)], .30, G)
    # both halves start in ONE corner of the mouth right under the upper beak; nothing of the face lies between them
    bill('Jaw', beak, [(y0+2.2, z0-.5, 3.05, .35, 1.0), (y0+.4, z0-1.45, 3.0, .35, 1.15), (y0-1.8, z0-2.85, 2.5, .35, 1.1), (y0-3.9, z0-4.05, 1.55, .3, .85), (y0-5.1, z0-4.5, .65, .2, .4), (y0-5.6, z0-4.6, 0, 0, 0)], 0., G)
    sculpt.group = 'Jaw'
    line(mouth, [(0, y0+2.0, z0-.15, 0), (0, y0+.3, z0-.95, 2.5, .5), (0, y0-1.8, z0-2.35, 2.05, .42), (0, y0-3.7, z0-3.6, 1.15, .3), (0, y0-4.6, z0-4.1, 0)], X, 16, 4)
    line(tongue, [(0, y0+1.4, z0-.2, 0), (0, y0-.1, z0-.75, 1.25, .5), (0, y0-1.8, z0-1.85, 1.2, .45), (0, y0-3.1, z0-2.75, .8, .35), (0, y0-3.8, z0-3.1, 0)], X, 14, 4)
    sculpt.group = 'Head'
    egg(mouth, (0, y0+1.5, z0-.6), (2.9, 2.0, 1.2), n=18, r=12)                                 # throat
    sculpt.group = 'Beak'
    line(mouth, [(0, y0+1.4, z0+.0, 0), (0, y0-.6, z0-.05, 2.7, .3), (0, y0-3.0, z0-.15, 2.2, .3), (0, y0-5.0, z0-.75, 1.4, .3), (0, y0-6.3, z0-1.8, 0)], X, 14, 3)
    for s in sides:
        egg(beak_dark, (s*1.75, y0-2.8, z0+2.05), (.26, .62, .30), (.25, 0, s*-.25), 12, 8)
        line(beak_dark, [(s*3.34, y0+1.0, z0-.2, 0), (s*3.28, y0-.2, z0-.2, .13), (s*2.7, y0-3.0, z0-.25, .11), (s*1.9, y0-5.2, z0-.85, .09), (s*1.0, y0-6.7, z0-2.2, 0)], Z, 6, 4)
        line(beak_light, [(s*2.7, y0+2.0, z0+1.0, 0), (s*3.0, y0+1.3, z0+.3, .42, .30), (s*3.15, y0+1.25, z0-.35, .46, .30), (s*3.0, y0+1.6, z0-1.0, .36, .26), (s*2.6, y0+2.2, z0-1.5, 0)], Y, 10, 4)   # soft corner of the mouth
    # crest: tousled, stands up and falls back
    for i, (x, y, L, dx, dy, w) in enumerate(((0, -4.2, 6.4, .05, .20, 1.0), (1.5, -3.6, 5.6, .30, .10, .95), (-1.6, -3.4, 6.0, -.34, .34, .95), (.4, -2.2, 7.4, -.10, .55, 1.1), (2.7, -2.0, 5.4, .55, .60, .95), (-2.8, -1.8, 5.6, -.50, .75, .95), (1.2, -.2, 7.4, .22, .95, 1.1),
                                              (-1.4, 0, 7.0, -.20, 1.10, 1.1), (3.4, .6, 6.2, .55, 1.3, 1.0), (-3.6, .8, 6.4, -.60, 1.3, 1.0), (0, 1.8, 7.6, .04, 1.6, 1.2))):
        p = H+V((x, y, 0)); r2 = 1-(x/6.1)**2-(y/6.4)**2
        p.z = H.z+5.9*sqrt(max(.1, r2))-.7
        feather('Crest%d' % (i % 3), gold_dark if i % 4 == 0 else straw if i % 2 else gold, p, V((dx, dy, 1)), V((-dx, 1, -dy)) if False else V((0, 1, -dy)), L, w, -.16, sweep=(.10, -.12, .06)[i % 3], point=True, g0=.7, g1=1., n=6, flat=.28)
    # shaggy locks beside and behind the cheek, they lead over into the beard
    for s in sides:
        for i, (y, z, L, dz) in enumerate(((-2.2, -1.2, 8.0, -.95), (-.6, .4, 9.0, -.80), (1.2, 1.8, 9.6, -.62), (3.0, 3.0, 9.6, -.42), (-3.2, -3.4, 8.0, -1.2), (-1.4, -2.6, 9.4, -1.05), (.8, -1.2, 10.0, -.9), (2.8, .4, 10.0, -.62))):
            hit = face.hit(H+V((s*20, y, z)), V((-s, 0, 0)))
            feather('Lock%d' % s, (straw, gold_light, straw, gold)[i % 4], hit[0]-V((s*.35, 0, 0)), V((s*.12, .62, dz)), V((s, 0, 0)), L, 1.35, .05, sweep=.07*s, point=True, g0=.65, g1=1., n=6, flat=.22)
    # beard under the lower beak
    for i in range(9):
        a = -1+2*i/8
        feather('Beard', (straw, gold_light, gold)[i % 3], H+V((3.9*a, -3.4+1.6*abs(a), -5.0+.6*abs(a))), V((.14*a, .30, -1)), V((a*.5, -1, 0)), 11.5-2.5*abs(a), 1.45, -.05, sweep=.05*a, point=True, g0=.6, g1=1., n=6, flat=.22)


def goggles():
    """pushed up on the forehead (picture); they hang on a bone of their own and can be pulled down over the eyes"""
    H = HEAD
    sculpt.group = 'Goggles'
    for s in sides:
        look = V((s*.34, -1, .42)).normalized()
        c = face.hit(H+V((s*2.7, -20, 5.0)), Y)[0]+look*.6
        turned(frame_, c-look*1.3, look, [(-.3, 0), (0, 2.3), (.5, 2.55), (1.6, 2.6), (2.0, 2.45), (2.15, 2.15), (2.0, 1.95), (1.6, 1.9)], 30)
        ring(gold_dark, c-look*.7, look, 2.62, .22, .16, 30, 7)
        sculpt.group = 'Glass'
        turned(glass, c-look*1.3, look, [(1.55, 1.98), (1.95, 1.5), (2.2, .85), (2.28, 0)], 26, lambda i, t: .78+.22*max(0, cos(t-.8)))
        u = look.cross(Z).normalized(); v = u.cross(look)
        egg('f4fbff', c+look*.86+(-u*.75+(v if v.z > 0 else -v)*.70), (.50, .16, .34), look.to_track_quat('Y', 'Z').to_euler(), 12, 7)
        sculpt.group = 'Goggles'
    a = face.hit(H+V((0, -20, 5.3)), Y)[0]
    limb(frame_, [(-1.0, a.y-.5, a.z, .5), (0, a.y-.75, a.z+.15, .5), (1.0, a.y-.5, a.z, .5)], 10, 3)
    for s in sides:                                       # red strap round the back of the head
        way = []
        for i in range(11):
            t = radians(52+128*i/10)
            z = H.z+4.7-1.6*i/10
            d = V((s*sin(t), -cos(t), 0))
            h = face.tree.ray_cast(V((0, H.y+1.2, z))+d*22, -d)
            way.append((h[0] if h[0] else V((0, H.y+1.2, z))+d*5)+d*.42)
        line(strap, [(*p, .95, .30) for p in way], Z, 10, 2)


def make():
    sculpt.start()
    torso()
    tail()
    feet()
    for s in sides:
        wing(s)
    ruff()
    head()
    goggles()
    n = {}
    for f in sculpt.mesh.faces:
        k = sculpt.mesh.weights[f[0]].rstrip('0123456789').rstrip('.LRM-')
        n[k] = n.get(k, 0)+len(f)-2
    print('triangles', sum(n.values()), n, flush=True)
    return old_man.finish('Big_Bird', 1)


def shine(bird):
    fk.shiny(bird, {'Glass': (.10, .12), 'Goggles': (.35, .40)})


if __name__ == '__main__':
    out.mkdir(exist_ok=True, parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bird = make()
    shine(bird)
    fk.export([bird], file)
    if '--preview' in sys.argv:
        fk.orc.out = out
        c = (0, 5, 42)
        fk.preview({'B': file}, [('Oben', 'B', 25, 50, 165, c, 1000, 800), ('Vorne', 'B', -25, 14, 165, c, 1000, 800), ('Spiel', 'B', -45, 30, 165, c, 1000, 800), ('Hinten', 'B', 160, 32, 165, c, 1000, 800),
                                 ('Kopf', 'B', -32, 8, 34, (0, -40, 44), 900, 900), ('Kopfseite', 'B', -88, 4, 38, (0, -38, 43), 900, 900), ('Unten', 'B', -40, -28, 165, c, 1000, 800)])
