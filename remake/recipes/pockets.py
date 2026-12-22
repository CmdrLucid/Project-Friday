"""Pockets, the old treasure hunter (entity type 122 ENTITY_NPC_POCKETS, sprite graphic $41; bedrooms of Massan's inn, room 600). Static Blender 5.2 game mesh.
Read on the sprite (rows 0 back / 1 front): black hair combed straight back from a high forehead into a tied tail that stands out behind the nape, thick
black brows close over dark eyes, long straight nose, heavy black moustache, tanned skin; white shirt with short
puffed sleeves, open at the neck, a grey waistcoat of coarse cloth hanging open, one blue pixel at the belt = the stone of the buckle, brown trousers,
white cuffs over big brown boots, bare forearms with loose fists. Colours from his palette: skin fcb448 / 904800 / 482400, greys d8d8d8 / 909090 / 484848, blue 0000b4.
A named character: own head and eye shape, not the villagers' round eyes. Boots and studio are the old man's (recipes/old_man.py).
Build with factory startup; add -- --preview for pictures of the exported GLB.
"""
import os
import sys
from pathlib import Path
from math import sin, cos, sqrt, pi, tau, radians, exp
import bpy
from mathutils import Vector as V

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'lib'))
from figure_height import target_height, verify_standing_height
from friday import model02 as sculpt
from friday.model02 import body, line, egg, patch, X, Y, Z
from joints import check_arm
import old_man as om

base = Path(os.environ.get("LANDSTALKER_REMAKE_ASSETS", Path.home()/'.landstalker_remake/assets'))
out = base/'pockets'
game = base/'game/near/pockets'
file = out/'Pockets.glb'                                  # static; the game file with Stand and Walk comes from pockets_walk.py
sides = (-1, 1)
skin, warm, shade, deep = 'bf7a3e', 'b9653a', '7c451f', '4a2412'
hair, sheen = '17131b', '2f2b38'
shirt, shirt_shade = 'ebe7dc', 'c3c0ba'
vest, vest_light, vest_dark = '66666c', '85858a', '3b3b41'
trouser = '5a3215'
leather, brass, stone = '351c0e', 'd9a640', '2440d0'

# z, x, y, width, depth: longer and squarer than the old man's skull, held upright
SKULL = [(20.75, 0, -1.75, 0, 0), (20.95, 0, -1.8, 1.75, 1.75), (21.5, 0, -1.55, 2.8, 2.6), (22.6, 0, -1.05, 3.65, 3.45), (23.7, 0, -.8, 4.12, 3.85),
         (24.8, 0, -.7, 4.45, 4.07), (25.8, 0, -.65, 4.6, 4.17), (26.8, 0, -.55, 4.65, 4.25), (27.7, 0, -.45, 4.64, 4.4), (28.8, 0, -.3, 4.52, 4.47),
         (29.8, 0, -.15, 4.2, 4.3), (30.7, 0, 0, 3.62, 3.8), (31.5, 0, .1, 2.7, 2.9), (32.1, 0, .15, 1.5, 1.65), (32.35, 0, .15, 0, 0)]


def ring(z):
    for a, b in zip(SKULL, SKULL[1:]):
        if a[0] <= z <= b[0]:
            return V(a[2:]).lerp(V(b[2:]), (z-a[0])/(b[0]-a[0]))
    raise ValueError(z)


def relief(x, z):
    """cheekbones out, eye sockets and the cheeks below in: a lean face"""
    return (.20*exp(-((abs(x)-2.75)/.95)**2-((z-24.35)/.7)**2)
            - .22*exp(-((abs(x)-1.85)/1.15)**2-((z-26.1)/.75)**2)
            - .22*exp(-((abs(x)-2.75)/.9)**2-((z-22.9)/.7)**2)
            + .18*exp(-(x/2.6)**2-((z-27.35)/.5)**2)
            + .22*exp(-(x/1.2)**2-((z-21.5)/.6)**2))


def face(x, z, d=0.):
    y, w, h = ring(z)
    return V((x, y-h*sqrt(max(.02, 1-(x/w)**2))-relief(x, z)-d, z))


def on_skull(direction, d=0.):
    """point of the skull in this direction from its middle, d outside"""
    c, n = V((0, -.4, 26.2)), direction.normalized()
    lo, hi = 0., 9.
    for _ in range(30):
        m = (lo+hi)/2
        p = c+n*m
        inside = 20.8 < p.z < 32.3
        if inside:
            y, w, h = ring(p.z)
            inside = w > .01 and (p.x/w)**2+((p.y-y)/h)**2 < 1
        lo, hi = (m, hi) if inside else (lo, m)
    return c+n*(lo+d)


def head():
    sculpt.group = 'Neck'
    body(skin, [(18.6, 0, .5, 0, 0), (18.7, 0, .5, 2.35, 2.1), (20.5, 0, .3, 2.05, 1.95), (22.4, 0, .1, 2.0, 1.95), (22.5, 0, .1, 0, 0)], 20)
    sculpt.group = 'Head'

    def adjust(i, t, p, gain):
        p.y -= relief(p.x, p.z)*max(0, cos(t))
        return p, gain
    dense = []                                            # more rows, so that the relief is smooth
    for a, b in zip(SKULL, SKULL[1:]):
        n = 1 if not a[3] or not b[3] else 3
        dense += [tuple(V(a[:3]).lerp(V(b[:3]), k/n))+tuple(V((*a[3:], 0)).lerp(V((*b[3:], 0)), k/n))[:2] for k in range(n)]
    dense.append(SKULL[-1])
    body(skin, dense, 48, adjust)
    for j in range(2):                                    # two creases on the high forehead
        pts = []
        for i in range(-5, 6):
            x = i*(.42-.06*j)
            z = 28.35+.55*j+.03*x*x
            pts.append((*face(x, z, -.015), .05*(1-(i/5)**2)))
        line(shade, pts, Y, 6, 1)
    for s in sides:
        # ears close to the head
        egg(skin, (s*4.62, -.35, 24.9), (.95, .75, 1.5), (-.2, s*.15, 0), 14, 10)
        egg(warm, (s*4.98, -.85, 25.1), (.5, .25, .98), (-.2, s*.15, 0), 12, 8)
        egg(skin, (s*4.6, -.75, 24.0), (.42, .3, .45))
        eye(s)
        # thick straight brow, low over the eye, the inner end lower: sceptical
        up = .34 if s > 0 else .06                          # his left one a little raised
        line(hair, [(*face(s*.5, 27.0, .0), 0), (*face(s*.85, 27.07+up*.5, .16), .4, .34), (*face(s*1.75, 27.24+up, .2), .50, .38),
                    (*face(s*2.75, 27.28+up, .16), .42, .33), (*face(s*3.5, 26.95+up*.7, .06), .22, .22), (*face(s*3.95, 26.5+up*.4, 0), 0)], Z, 11, 3)
        # crow's feet and the fold beside the nose, running into the moustache
        for j in range(2):
            line(shade, [(*face(s*3.4, 25.6-.12*j, .02), 0), (*face(s*3.7, 25.68-.36*j, .03), .045), (*face(s*3.98, 25.85-.6*j, .02), 0)], Y, 6)
        line(shade, [(*face(s*1.3, 24.15, .02), 0), (*face(s*1.8, 23.75, .02), .06), (*face(s*2.25, 23.1, .02), 0)], Y, 6)
    # long straight nose with a narrow bridge
    line(skin, [(*face(0, 27.35, -.3), 0), (*face(0, 26.7, -.2), .55, .5), (0, -5.0, 25.9, .56, .62), (0, -5.35, 25.0, .64, .72),
                (0, -5.6, 24.25, .82, .85), (0, -5.6, 23.8, .85, .75), (0, -5.25, 23.4, .55, .45), (0, -4.9, 23.2, 0)], X, 16, 3)
    egg('c37a42', (0, -5.88, 24.1), (.8, .68, .66), n=20, r=12)
    for s in sides:
        egg(skin, (s*.72, -5.25, 23.85), (.48, .58, .42), (0, 0, s*.2), 12, 8)
        egg(deep, (s*.6, -5.6, 23.55), (.2, .2, .1), (.3, 0, s*.3), 9, 6)
    # lower lip and the shadow over the chin; the mouth itself is under the moustache
    line(warm, [(*face(-.95, 22.05, -.05), 0), (*face(-.4, 21.95, .1), .2, .16), (*face(.4, 21.95, .1), .2, .16), (*face(.95, 22.05, -.05), 0)], Z, 9)
    line(shade, [(*face(-.6, 21.62, -.02), 0), (*face(0, 21.55, -.01), .07), (*face(.6, 21.62, -.02), 0)], Y, 6)
    # the moustache: two heavy halves that meet under the nose and end at the corners of the mouth (user 2026-12-22: the first one hung down too long)
    sculpt.group = 'Moustache'
    for s in sides:
        line(hair, [(-s*.12, -4.85, 23.2, 0), (s*.45, -5.2, 22.98, .62, .62), (s*1.15, -5.05, 22.72, .72, .66), (s*1.75, *face(s*1.75, 22.45, .3)[1:], .56, .52),
                    (s*2.2, *face(s*2.2, 22.16, .26)[1:], .38, .37), (s*2.5, *face(s*2.5, 21.98, .24)[1:], .19, .2), (s*2.68, *face(s*2.65, 21.92, .22)[1:], 0)], Z, 14, 4)
        for j in range(3):                                # a few combed strands on it
            k = .34*(j-1)
            line(sheen, [(s*.35, -5.72+.1*abs(j-1), 23.02+k, 0), (s*1.1, -5.66+.12*abs(j-1), 22.8+k, .1, .12),
                         (s*1.75, face(s*1.75, 22.45).y-.76+.1*abs(j-1), 22.47+k*.7, .09, .11), (s*2.25, face(s*2.25, 22.16).y-.6, 22.16+k*.3, 0)], Z, 6)


LID_OPEN = V((0, .62, .80))


def eye(s):
    """Almond eye, the upper lid straight and low; the dark iris is cut by the lid."""
    def at(u, v, d=0.):
        x = .72+2.35*u
        arch = max(.001, sin(pi*u))
        mid = 25.62+.22*u
        low, high = mid-.62*arch**.8, mid+.62*arch**.55
        return face(s*x, low+(high-low)*v, .05+.24*arch*sin(pi*v)**.7+d)
    # skin of the socket turns into the eye, no gap from the side
    patch('f3ead6', [[at(i/20, j/10) for j in range(11)] for i in range(21)])
    for c, r, d in [('2c160d', .235, .03), ('5a2f14', .195, .045), ('130c10', .125, .06)]:
        grid = []
        for j in range(15):
            f = .999*sin((j/14-.5)*pi)
            u = .47+f*r-.03*s
            span = 1.05*(r/.235)*sqrt(1-f*f)
            lo, hi = max(.03, .66-span*.62), min(.985, .66+span*.62)
            grid.append([at(u, lo+(hi-lo)*i/8, d) for i in range(9)])
        patch(c, grid)
    egg('fffbea', at(.40-.03*s, .74, .09), (.13, .07, .13), n=9, r=6)
    line(hair, [(*at(u, 1, .03), r) for u, r in [(0, 0), (.12, .09), (.35, .13), (.7, .15), (.95, .12), (1, 0)]], Y, 8)
    line(shade, [(*at(u, 0, .02), r) for u, r in [(0, 0), (.2, .055), (.6, .07), (1, 0)]], Y, 6)
    # the lid for blinking: a shell of the eye's own form, kept up and back inside the head (LID_OPEN); bone "Lids" of pockets_walk.py brings it down
    was, sculpt.group = sculpt.group, 'Lids'
    patch(skin, [[at(i/16, j/8, .08+.19*sin(pi*i/16)**.6)+LID_OPEN for j in range(9)] for i in range(17)])
    line(hair, [(*(at(u, .0, .10+.17*max(0, sin(pi*u))**.6)+LID_OPEN), r) for u, r in [(0, 0), (.15, .07), (.5, .10), (.85, .08), (1, 0)]], Y, 6)
    sculpt.group = was
    # heavy upper lid between eye and brow, bag under the eye
    line(skin, [(*face(s*(.75+2.4*u), 26.27+.25*sin(pi*u)+.2*u, .02), r, r*.8) if r else (*face(s*(.75+2.4*u), 26.0+.2*u, 0), 0)
                for u, r in [(0, 0), (.15, .2), (.45, .28), (.8, .26), (1.05, 0)]], Z, 10)
    line(shade, [(*face(s*1.05, 24.9, .02), 0), (*face(s*1.5, 24.7, .025), .04), (*face(s*2.05, 24.64, .03), .045), (*face(s*2.6, 24.76, .025), .035), (*face(s*2.95, 24.92, .02), 0)], Y, 6)


TIE = V((0, 4.75, 23.6))


def hair_back():
    """One shell: every strand runs from the hairline over the skull to the tie at the nape."""
    sculpt.group = 'Hair'
    # azimuth from the front, height: forehead, temple, short sideburn, over the ear, behind the ear, nape
    edge = [(0, 29.35), (14, 29.65), (30, 29.6), (44, 29.0), (55, 28.0), (63, 26.8), (68, 25.4), (74, 24.6), (80, 25.4), (86, 26.5), (96, 26.75), (107, 26.1),
            (116, 24.6), (126, 23.1), (140, 22.3), (158, 22.0), (180, 21.9)]
    half = []
    n = 7
    for a, b in zip(edge, edge[1:]):
        for k in range(n):
            half.append((a[0]+(b[0]-a[0])*k/n, a[1]+(b[1]-a[1])*k/n))
    half.append(edge[-1])
    loop = [(-a, z) for a, z in half[::-1]]+half[1:]
    c = V((0, -.4, 26.2))
    end = (TIE-c).normalized()
    rows = []
    steps = 30
    for i, (a, z) in enumerate(loop):
        t = radians(a)
        y, w, h = ring(z)
        d0 = (V((w*sin(t), y-h*cos(t), z))-c).normalized()
        # the front strands run over the crown (hairline and tie lie almost opposite each other: a great circle would flip), the side ones straight back
        k = max(0, min(1, (100-abs(a))/60))
        k = k*k*(3-2*k)
        via = ((d0+end)*.5).lerp(V((d0.x*1.15, .12, 1.25)), k)
        strand = sin(abs(i-len(loop)/2)*tau/7.3)*.6+sin(i*tau/11.9+1.)*.4
        row = []
        for j in range(steps+1):
            u = j/steps
            q = d0*(1-u)**2+via*2*u*(1-u)+end*u*u
            thick = .62*min(1, (u/.16))**.5+.12*strand*min(1, u*6)*(1-.4*u)-.06
            p = on_skull(q, thick)
            p = p.lerp(TIE-Y*.1, max(0, (u-.82)/.18)**2)  # gathers in the tie
            up = max(0, (p-c).normalized().dot(V((.15, -.35, .92))))
            light = max(0, up-.86)*3.2*(.35+.65*max(0, strand))*min(1, u*4)
            row.append(sculpt.vertex(p, hair, 1+.22*strand+1.1*min(.6, light)))   # one colour only: every tint gets its own strip in the painted texture
        rows.append(row)
    f = sculpt.mesh.faces
    for a, b in zip(rows, rows[1:]):
        for j in range(steps):
            f.append((a[j], a[j+1], b[j+1], b[j]))
    sculpt.group = 'Tail'                                 # own part: it swings in the Walk (pockets_walk.py)
    # the tail: stands out behind, then hangs, thick with a blunt tip
    way = [(0, 4.3, 23.7), (0, 5.6, 23.75), (0, 7.2, 23.1), (0, 8.5, 21.4), (0, 9.0, 19.2), (0, 8.9, 17.1), (0, 8.5, 15.5), (0, 8.1, 14.6)]
    r = [0, .85, 1.35, 1.65, 1.6, 1.3, .75, 0]
    line(hair, [(*p, q, q*.92) if q else (*p, 0) for p, q in zip(way, r)], X, 18, 4)
    for j in range(9):
        a = tau*j/9+.3
        pts = []
        for k, (p, q) in enumerate(zip(way, r)):
            v = V((cos(a+.12*k), 0, 0))*q*.86
            d = (V(way[min(k+1, 7)])-V(way[max(k-1, 0)])).normalized()
            v += d.cross(X)*(sin(a+.12*k)*q*.8)
            pts.append((*(V(p)+v), .0 if k in (0, 7) else .42*min(1, q), .0 if k in (0, 7) else .34*min(1, q)))
        pts = [(*p[:3], 0) if p[3] == 0 else p for p in pts]
        line(sheen if j % 3 == 0 else hair, pts, X, 7, 3)
    # white band round the tail
    d = (V(way[2])-V(way[0])).normalized()
    p = V((0, 5.05, 23.72))
    line(shirt_shade, [(*(p-d*.5), 0), (*(p-d*.45), 1.0, 1.0), (*(p-d*.15), 1.17, 1.17), (*(p+d*.2), 1.17, 1.17), (*(p+d*.48), 1.02, 1.02), (*(p+d*.52), 0)], X, 18, 2)


TORSO = [(11.6, 0, .55, 0, 0), (11.7, 0, .55, 4.15, 3.3), (13.0, 0, .5, 4.2, 3.35), (14.6, 0, .35, 4.35, 3.55), (16.6, 0, .2, 4.65, 3.75), (18.2, 0, .2, 4.8, 3.7),
         (19.3, 0, .25, 4.55, 3.4), (20.1, 0, .3, 3.8, 2.95), (20.7, 0, .35, 2.75, 2.45), (20.75, 0, .35, 0, 0)]


def trunk(z):
    for a, b in zip(TORSO[1:], TORSO[2:]):
        if a[0] <= z <= b[0]:
            return V(a[2:]).lerp(V(b[2:]), (z-a[0])/(b[0]-a[0]))
    return V(TORSO[1][2:]) if z < 12 else V(TORSO[-2][2:])


def around(t, z, d=0.):
    """point on the trunk at azimuth t (0 = front, + = his left), d outside"""
    y, w, h = trunk(z)
    return V(((w+d)*sin(t), y-(h+d)*cos(t), z))


def clothing():
    sculpt.group = 'Shirt'

    def folds(i, t, p, gain):
        k = sin(6*t+i*.9)*max(0, 1-abs(p.z-14.5)/3.5)
        return p+V((p.x, p.y, 0)).normalized()*.09*k, gain*(1+.03*k)
    dense = []
    for a, b in zip(TORSO, TORSO[1:]):
        for k in range(2 if a[3] and b[3] else 1):
            dense.append(tuple(V(a[:3]).lerp(V(b[:3]), k/2))+((a[3]+(b[3]-a[3])*k/2), a[4]+(b[4]-a[4])*k/2))
    dense.append(TORSO[-1])
    body(shirt, dense, 40, folds)
    # open neck: tanned chest in a V with turned edges
    grid = []
    for i in range(13):
        z = 17.3+3.55*i/12
        half = .02+.44*(i/12)**1.1
        grid.append([around(half*(j/6-1), z, .05+.05*(1-(j/6-1)**2)) for j in range(13)])
    patch(skin, grid)
    for s in sides:
        pts = [(*around(s*(.02+.44*(i/8)**1.1), 17.3+3.5*i/8, .1), .0 if i in (0, 8) else .17+.12*i/8, .0 if i in (0, 8) else .13) for i in range(9)]
        line(shirt, [(*p[:3], 0) if not p[3] else p for p in pts], X, 8, 2)
    line(shirt_shade, [(*around(0, 17.35, .05), 0), (*around(0, 16.8, .12), .09), (*around(0, 14, .12), .09), (*around(0, 13.3, .08), 0)], X, 6)
    for z in (16.5, 15.2, 13.9):
        egg(vest_dark, around(.03, z, .16), (.16, .1, .16), n=9, r=6)

    # waistcoat of coarse grey cloth, open in front; one closed cross-section carried round the back from edge to edge
    sculpt.group = 'Waistcoat'
    n, m = 56, 12

    def opening(z):                                       # half opening in radians: wide at the chest, wider again at the hem
        k = max(0, min(1, (z-11.2)/9.3))
        return .50+.34*(1-k)**2.2+.16*max(0, k-.55)
    def slice_(q, low, high, d0, d1, tint):
        row = []
        heights = [low(q)+(high(q)-low(q))*k/m for k in range(m+1)]
        for side_, order in ((d1, heights), (d0, heights[::-1])):
            for z in order:
                t = opening(z)+(tau-2*opening(z))*q
                flare = .38*max(0, (13.6-z)/2.4)**1.5     # hem stands off a little
                fold = .1*sin(11*t+.8)*max(0, (15.5-z)/4)
                # coarse cloth: a light chequer as drawn
                weave = 1+.05*(1 if (int(round(q*n))+int(z*2.2)) % 2 else -1)
                row.append(sculpt.vertex(around(t, z, side_+flare+fold), tint, weave if side_ == d1 else .7))
        return row
    front = lambda q: min(1, min(q, 1-q)/.12)             # 0 at the front edges
    low = lambda q: 11.35-.55*(1-front(q))**2+.25*sin(pi*q)
    high = lambda q: 20.55-.0*q
    rows = [slice_(k/n, low, high, .12, .5, vest) for k in range(n+1)]
    for end in (rows[0], rows[-1]):                       # close the front edges
        a, b = end[:m+1], end[m+1:][::-1]
        for i in range(m):
            sculpt.mesh.faces.append((a[i], a[i+1], b[i+1], b[i]))
    sculpt.mesh.surface(rows)
    for s in sides:                                       # dark binding along the edge
        q = 0 if s > 0 else 1
        pts = []
        for i in range(15):
            z = low(q)+(20.35-low(q))*i/14
            flare = .38*max(0, (13.6-z)/2.4)**1.5
            t = opening(z)*s
            pts.append((*around(t, z, .34+flare+(.1*sin(11*(t if s > 0 else tau+t)+.8)*max(0, (15.5-z)/4))), .24, .24))
        line(vest_dark, [(*pts[0][:3], 0)]+pts+[(*pts[-1][:3], 0)], Y, 9, 2)
        # small breast pocket: he is Pockets, after all
        flat = [[around(s*(.98+.057*(j-4)), 15.1+1.75*i/8, .44+.27*min(1, 3*min(j, 8-j)/8, 3*min(i, 8-i)/8)) for j in range(9)] for i in range(9)]
        patch(vest_light, flat)
        line(vest_dark, [(*around(s*.73, 16.85, .5), 0), (*around(s*.78, 16.85, .66), .16, .13), (*around(s*.98, 16.8, .72), .18, .14),
                         (*around(s*1.18, 16.85, .66), .16, .13), (*around(s*1.23, 16.85, .5), 0)], Z, 8, 2)

    sculpt.group = 'Belt'
    body(leather, [(11.3, 0, .55, 0, 0), (11.35, 0, .55, 4.25, 3.42), (11.6, 0, .55, 4.38, 3.55), (12.4, 0, .53, 4.38, 3.55), (12.65, 0, .53, 4.28, 3.45), (12.7, 0, .53, 0, 0)], 36)
    egg(brass, (0, -3.12, 12.0), (.95, .3, .72), n=18, r=10)
    egg(stone, (0, -3.36, 12.0), (.5, .26, .4), n=14, r=9)
    egg('9fb4ff', (-.16, -3.6, 12.14), (.12, .05, .09), n=8, r=5)

    sculpt.group = 'Pelvis'
    body(trouser, [(9.3, 0, .6, 0, 0), (9.35, 0, .6, 3.3, 2.6), (10.2, 0, .6, 4.1, 3.2), (11.4, 0, .55, 4.2, 3.35), (11.9, 0, .55, 4.1, 3.25), (11.95, 0, .55, 0, 0)], 32)
    for s in sides:
        sculpt.group = 'Trousers%d' % s
        x = 2.25*s
        # baggy, blousing over the white cuffs: only a narrow edge of them shows, as drawn
        line(trouser, [(x*.95, .7, 11.7, 0), (x*.95, .7, 10.6, 2.15, 2.6), (x, .55+.15*s, 9.2, 2.3, 2.65), (x*1.02, .35+.3*s, 7.8, 2.36, 2.62), (x*1.04, .4+.4*s, 6.9, 2.56, 2.82),
                       (x*1.05, .41+.44*s, 6.15, 2.7, 2.98), (x*1.05, .41+.47*s, 5.5, 2.6, 2.88), (x*1.05, .41+.48*s, 5.1, 2.3, 2.55), (x*1.05, .41+.48*s, 4.98, 1.9, 2.1), (x*1.05, .41+.48*s, 5.0, 0)], X, 24, 3)


# his left arm hangs loosely, the right forearm comes forward a little, as in the front row of the sprite
ARMS = {1: (V((4.75, .15, 18.9)), V((6.05, .75, 15.2)), V((6.25, -1.05, 11.9))),
        -1: (V((-4.75, .15, 18.9)), V((-6.05, .85, 15.25)), V((-5.95, -2.2, 12.95)))}


HANDS = {}                                               # knuckles and thumb of each hand, for the joint check of the Walk


def arms():
    for s in sides:
        sh, el, wr = ARMS[s]
        f = (wr-el).normalized()
        knuck = (f+V((-s*.08, 0, -.12))).normalized()
        thumb = V((-s*.25, -1, .1))
        thumb = (thumb-knuck*thumb.dot(knuck)).normalized()
        check_arm('pockets %+d' % s, s, sh, el, wr, knuck, thumb, (0, -1, 0))
        HANDS[s] = knuck, thumb
        palm = knuck.cross(thumb)                         # side the fingers close to: towards the body
        if palm.x*s > 0:
            palm = -palm
        u = (el-sh).normalized()
        sculpt.group = 'Sleeve%d' % s
        # short puffed shirt sleeve, gathered in a grey cuff above the elbow
        line(shirt, [(*(sh-V((s*1.5, 0, -.45))), 0), (*(sh-V((s*.55, 0, -.15))), 1.75, 1.85), (*(sh+u*.7), 2.05, 2.1), (*(sh+u*1.9), 2.1, 2.15), (*(sh+u*2.7), 1.75, 1.8), (*(sh+u*2.95), 0)], Y, 20, 4)
        line(shirt_shade, [(*(sh+u*2.45), 0), (*(sh+u*2.5), 1.75, 1.75), (*(sh+u*2.75), 1.86, 1.86), (*(sh+u*3.1), 1.84, 1.84), (*(sh+u*3.3), 1.68, 1.68), (*(sh+u*3.32), 0)], Y, 20, 2)
        sculpt.group = 'Arm%d' % s
        first, start = len(sculpt.mesh.coords), len(sculpt.mesh.faces)
        # upper arm, forearm, wrist and palm are one skin
        line(skin, [(*(sh+u*2.3), 0), (*(sh+u*2.8), 1.35), (*(el-u*.3), 1.36), (*(el+f*.7), 1.42), (*(el+f*1.9), 1.32), (*(wr-f*.6), 1.05), (*wr, .98)]
             + [(*(wr+knuck*.6), 1.12, .88), (*(wr+knuck*1.4), 1.28, .86), (*(wr+knuck*2.1), 1.2, .78), (*(wr+knuck*2.5), 0)], thumb, 18, 4)
        ball = wr+knuck*.9+thumb*.85+palm*.2
        line(skin, [(*(wr+knuck*.4+thumb*.3), 0), (*ball, .55), (*(ball+knuck*.75+thumb*.25+palm*.35), .5), (*(ball+knuck*1.45+thumb*.02+palm*.8), .42), (*(ball+knuck*1.85-thumb*.2+palm*1.0), 0)], palm, 12, 3)
        om.fuse(first, start, cell=.1, rounds=6, triangles=2200)
        for j in range(4):                                # loosely closed fingers, little finger more
            o = wr+knuck*2.0+thumb*(.93-.6*j)
            c = 1+.07*j
            line(skin, [(*(o-knuck*.5), 0), (*(o+knuck*.05), .37), (*(o+knuck*.75+palm*.22*c), .36), (*(o+knuck*1.05+palm*.85*c), .34), (*(o+knuck*.68+palm*1.38*c), .3), (*(o+knuck*.32+palm*1.42*c), 0)], thumb, 10, 3)


def boots():
    om.sole, om.tan, om.honey, om.brown = '2e170b', '7a451d', shirt, '3a1e0e'
    om.boots()


def preview():
    import inspect
    src = inspect.getsource(om.preview)
    src = src[:src.index("    shot('Dorfalter'")]
    src += """
    shot('Vorne',34,16,41,(0,0,16),737,870)
    shot('Ruecken',145,19,41,(0,2,16),737,870)
    shot('Seite',-90,8,41,(0,2,16),737,870)
    shot('Gesicht',14,6,17,(0,-1,25.2),900,760)
    shot('Frontal',0,4,17,(0,-1,25.2),900,760)
    shot('Profil',-90,4,20,(0,2,24.5),900,760)
    shot('Oben',25,45,20,(0,0,27),700,700)
    shot('Spiel',45,30,41,(0,0,15.5),584,668)
    shot('SpielRueck',135,30,41,(0,0,15.5),584,668)
    shot('HandL',70,5,12,(6,-1,11.5),500,500)
    shot('HandLv',5,5,12,(6,-1,11.5),500,500)
    shot('HandR',-70,5,12,(-6,-2,12),500,500)
    shot('HandRv',-5,5,12,(-6,-2,12),500,500)
"""
    g = dict(om.__dict__, file=file, out=out)
    exec(src, g)
    g['preview']()


if __name__ == '__main__':
    out.mkdir(exist_ok=True, parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sculpt.start()
    head()
    hair_back()
    clothing()
    boots()
    arms()
    scale = target_height()/max(v.z for v in sculpt.mesh.coords)
    man = om.finish('Pockets', scale)
    bpy.context.view_layer.objects.active = man
    verify_standing_height(man)
    bpy.ops.export_scene.gltf(filepath=str(file), export_format='GLB', use_selection=True,
                              export_animations=False, export_vertex_color='NONE', export_image_format='AUTO')
    print(file, file.stat().st_size, 'bytes', flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Pockets.blend'), compress=True)
    if '--preview' in sys.argv:
        preview()
