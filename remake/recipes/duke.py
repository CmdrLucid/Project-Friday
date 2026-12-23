"""The Duke of Mercator (entity types 112 / 158, sprite graphics $0C / $0D; his statue stands in the castle court, room 31). Static Blender 5.2 game mesh.
Form after the official drawing the user gave on 2026-12-23 (not in git), COLOURS AFTER THE SPRITE (his wish): long face with a square chin and a crooked smile, heavy brows, narrow eyes; hair combed
smoothly from a parting on his left, long pointed sideburns, ears free, only down to the nape; pin striped coat with a broad shawl collar (the pale slanting band of the sprite), huge puffed sleeves on a
band, belt and sword belt, short skirt; tight shirt sleeves and hose; wide folded cuffs over big round shoes; rapier with a golden cup, knuckle bow and a red stone in the pommel. The blue spot of the
sprite is his shirt.  Sprite: golden brown coat, grey sleeves and trousers, pale cuffs, brown shoes, silver hair with dark depths.
45 to 47 pixels high, Pockets and Nigel 41 to 43: 1.09 times their height; head 14 of 46 pixels.  Skull, face helpers and hands come from pockets.py with his own numbers.
Build: blender -b --factory-startup -P duke.py -- --preview
"""
import inspect
import os
import sys
from pathlib import Path
from math import sin, cos, sqrt, pi, tau, radians, exp
import bpy
from mathutils import Vector as V

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'lib'))
from figure_height import NIGEL_HEIGHT
from friday import model02 as sculpt
from friday.model02 import body, line, egg, patch, X, Y, Z
from joints import check_arm
import pockets as pk
import old_man as om

out = pk.base/'duke'
file = out/'Duke.glb'
HEIGHT = NIGEL_HEIGHT*1.09
LIFT = 6.3                                               # so much longer are his legs than those of the figures he shares parts with
HEAD = .78                                               # his head is smaller than theirs (14 of 46 pixels)
sides = (-1, 1)
skin, warm, shade, deep = 'eeb383', 'd98a66', 'a8683f', '5d3018'
silver, groove, shine = '83848f', '30313a', 'b9bac4'
brow = '33323a'
coat, coat_light, coat_dark = 'ad6722', 'cf8f38', '6b3a12'
leather, black, blue, blue_dark = '7a4a1c', '1d1a1f', '1e2c80', '141d58'
sleeve, sleeve_dark = '74757f', '4b4c55'
trouser, cuff = '5d5e68', 'b4b5bd'
gold, steel, scabbard, ruby = 'e3a93b', 'd5d9e2', '8d95a6', 'c01f38'

pk.skin, pk.warm, pk.shade, pk.deep, pk.hair = skin, warm, shade, deep, brow
# z, x, y, width, depth: narrower than Pockets, a longer chin
pk.SKULL = [(19.75, 0, -1.9, 0, 0), (19.95, 0, -2.0, 1.75, 1.45), (20.6, 0, -1.85, 2.45, 2.3), (21.7, 0, -1.35, 3.05, 3.1), (23.0, 0, -.95, 3.55, 3.65),
            (24.4, 0, -.75, 3.95, 3.95), (25.8, 0, -.65, 4.16, 4.1), (26.8, 0, -.55, 4.24, 4.2), (27.7, 0, -.45, 4.26, 4.34), (28.8, 0, -.3, 4.18, 4.4),
            (29.8, 0, -.15, 3.92, 4.23), (30.7, 0, 0, 3.4, 3.73), (31.5, 0, .1, 2.55, 2.85), (32.1, 0, .15, 1.4, 1.6), (32.35, 0, .15, 0, 0)]


def relief(x, z):
    """high cheekbones, hollow cheeks, a heavy brow, a square chin that stands out"""
    return (.30*exp(-((abs(x)-2.55)/.8)**2-((z-24.35)/.55)**2) - .22*exp(-((abs(x)-1.75)/1.1)**2-((z-25.95)/.6)**2)
            - .34*exp(-((abs(x)-2.35)/.75)**2-((z-22.5)/.9)**2) + .30*exp(-(x/2.7)**2-((z-27.0)/.42)**2) + .42*exp(-(x/1.35)**4-((z-20.65)/.62)**2) - .14*exp(-(x/1.6)**2-((z-21.55)/.28)**2))


pk.relief = relief
face = pk.face
# his eyes: Pockets' almond, but narrow and half closed, so that he looks down on people
src = inspect.getsource(pk.eye)
assert '.62*arch**.8' in src and '.62*arch**.55' in src
src = src.replace('.62*arch**.8', '.34*arch**.8').replace('.62*arch**.55', '.30*arch**.7').replace("('2c160d', .235, .03), ('5a2f14', .195, .045), ('130c10', .125, .06)", "('17161c', .19, .03), ('4a4e5a', .15, .045), ('0b0a0e', .09, .06)")
exec(src, pk.__dict__)


def head():
    sculpt.group = 'Head'

    def adjust(i, t, p, gain):
        p.y -= relief(p.x, p.z)*max(0, cos(t))
        return p, gain
    dense = []
    for a, b in zip(pk.SKULL, pk.SKULL[1:]):
        n = 1 if not a[3] or not b[3] else 3
        dense += [tuple(V(a[:3]).lerp(V(b[:3]), k/n))+tuple(V((*a[3:], 0)).lerp(V((*b[3:], 0)), k/n))[:2] for k in range(n)]
    dense.append(pk.SKULL[-1])
    body(skin, dense, 48, adjust)
    for s in sides:
        egg(skin, (s*4.24, -.25, 24.8), (.85, .72, 1.5), (-.2, s*.15, 0), 14, 10)
        egg(warm, (s*4.56, -.7, 25.0), (.45, .24, .95), (-.2, s*.15, 0), 12, 8)
        egg(skin, (s*4.2, -.62, 23.9), (.38, .28, .42))
        pk.eye(s)
        # heavy angular brows: the right one pressed down, the left one drawn up at its bend
        up = .42 if s > 0 else -.02
        line(brow, [(*face(s*.42, 26.32, .06), 0), (*face(s*.75, 26.42+up*.15, .22), .36, .28), (*face(s*1.6, 26.74+up*.8, .26), .42, .30), (*face(s*2.55, 27.02+up, .2), .36, .26), (*face(s*3.3, 26.62+up*.7, .1), .2, .18), (*face(s*3.85, 26.05+up*.4, 0), 0)], Z, 11, 3)
        d = .28 if s > 0 else 0                          # folds from the nose to the smile
        line(shade, [(*face(s*1.15, 23.75, .02), 0), (*face(s*1.75, 23.15+d*.5, .02), .075), (*face(s*2.15, 22.35+d, .02), .07), (*face(s*2.2, 21.75+d, .02), 0)], Y, 6)
        line(shade, [(*face(s*2.75, 24.0, .02), 0), (*face(s*2.95, 23.3, .02), .045), (*face(s*2.9, 22.5, .02), 0)], Y, 6)      # hollow of the cheek
        for j in range(2):
            line(shade, [(*face(s*3.15, 25.4-.12*j, .02), 0), (*face(s*3.4, 25.42-.34*j, .03), .035), (*face(s*3.62, 25.55-.55*j, .02), 0)], Y, 6)
    line(shade, [(*face(-.16, 26.9, .02), 0), (*face(-.2, 26.4, .03), .06), (*face(-.14, 26.0, .02), 0)], X, 6)      # crease between the brows
    # straight strong nose with a broad tip
    line(skin, [(*face(0, 27.1, -.3), 0), (*face(0, 26.4, -.15), .52, .5), (0, -4.95, 25.6, .56, .62), (0, -5.28, 24.75, .62, .7), (0, -5.5, 24.0, .78, .74), (0, -5.42, 23.5, .76, .6), (0, -5.05, 23.1, .5, .4), (0, -4.7, 22.9, 0)], X, 18, 3)
    for s in sides:
        egg(skin, (s*.74, -4.98, 23.5), (.44, .56, .40), (0, 0, s*.2), 12, 8)
        egg(deep, (s*.58, -5.28, 23.17), (.18, .2, .08), (.3, 0, s*.3), 9, 6)
    # crooked smile: thin lips, his left corner high, the right one nearly straight
    m = [(-1.75, 21.92), (-1.0, 21.86), (-.1, 21.92), (.8, 22.12), (1.6, 22.5), (2.05, 22.86)]
    line(deep, [(*face(x, z, .0 if i in (0, 5) else .05), 0 if i in (0, 5) else .085) for i, (x, z) in enumerate(m)], Y, 7, 3)
    line(shade, [(*face(1.95, 23.05, .02), 0), (*face(2.12, 22.82, .03), .06), (*face(2.05, 22.5, .02), 0)], X, 6)
    line('dd9c70', [(*face(-1.0, 21.62, -.04), 0), (*face(-.2, 21.54, .05), .15, .08), (*face(.6, 21.68, .05), .14, .08), (*face(1.3, 21.96, -.03), 0)], Z, 9)
    line(shade, [(*face(-.85, 21.18, -.01), 0), (*face(0, 21.1, .01), .055), (*face(.85, 21.2, -.01), 0)], Y, 6)
    line(shade, [(*face(.02, 20.75, .01), 0), (*face(0, 20.45, .02), .05), (*face(0, 20.2, .01), 0)], X, 6)      # cleft in the chin


def neck():
    sculpt.group = 'Neck'
    body(skin, [(18.6, 0, .45, 0, 0), (18.7, 0, .45, 1.95, 1.85), (20.4, 0, .15, 1.62, 1.62), (22.0, 0, .0, 1.62, 1.62), (22.1, 0, 0, 0, 0)], 20)


C = V((0, -.4, 26.2))
PART = [V((1.25, -3.6, 30.6)), V((1.35, -2.2, 31.9)), V((1.0, -.4, 32.7)), V((.5, 1.4, 32.2))]      # the parting, from the forehead back to the crown (his left side)


def part_at(q):
    q = max(0, min(.999, q))*3
    i = int(q)
    return PART[i].lerp(PART[i+1], q-i)


# azimuth from the front (+ = his left): height where the hair ends, thickness in the middle of its way, thickness at the end, how far the ends turn out
RIM = [(0, 29.3, 1.0, .12, 0), (22, 29.2, 1.0, .12, 0), (40, 28.5, 1.0, .18, 0), (54, 27.4, .9, .22, 0), (66, 26.7, .8, .25, 0), (78, 26.6, .8, .35, 0), (90, 26.7, .85, .5, 0), (100, 25.6, .9, .6, 0),
       (109, 23.2, .9, .62, 0), (120, 21.4, .95, .62, -.05), (138, 20.4, 1.0, .62, -.1), (158, 19.9, 1.05, .62, -.1), (180, 19.7, 1.05, .62, -.1)]


def rim(t):
    a = abs(t)
    for p, q in zip(RIM, RIM[1:]):
        if a <= q[0]:
            k = (a-p[0])/(q[0]-p[0])
            k = k*k*(3-2*k)
            return [p[i]+(q[i]-p[i])*k for i in range(1, 5)]
    return list(RIM[-1][1:])


def scalp(t, z, d):
    """point beside head or neck at azimuth t in degrees, d outside; below the skull the hair hangs down from its widest place"""
    a = radians(t)
    if z > 24.2:
        y, w, h = pk.ring(z)
        return V(((w+d)*sin(a), y-(h+d)*cos(a), z))
    y, w, h = pk.ring(24.2)
    k = (24.2-z)/6
    w, h = w-.9*k, h-.6*k
    return V(((w+d)*sin(a), y+.35*k-(h+d)*cos(a), z))


def hair():
    """One shell of strands, each from the parting over the skull to its place on the rim, then loose locks on top of it."""
    sculpt.group = 'Hair'
    n, steps = 150, 34
    rows = []
    for i in range(n+1):
        t = -180+360*i/n
        zend, mid, tip, flick = rim(t)
        # front strands start at the front of the parting, back ones at the crown
        root = part_at(.05+.95*min(1, abs(t-16)/125))
        d0 = (root-C).normalized()
        end = scalp(t, zend, 0)
        side = V((sin(radians(t)), -cos(radians(t)), 0))
        w = .55*sin(i*tau/7.5+.7*sin(i*.31))+.45*sin(i*tau/12.5+1)
        row = []
        for j in range(steps+1):
            u = j/steps
            # over the skull down to its widest height, below that hanging
            z0 = root.z-.2
            # two ways, melted into each other: over the skull to an end on it, or down to its widest height and hanging from there
            e = (scalp(t, max(zend, 24.4), 0)-C).normalized()
            ang = d0.angle(e)
            n1 = (d0*sin((1-u)*ang)+e*sin(u*ang)).normalized() if ang > .01 else d0
            p1 = pk.on_skull(n1, 0)
            k = .62
            e = (scalp(t, 26.4, 0)-C).normalized()
            ang = d0.angle(e)
            v = min(1, u/k)
            n2 = (d0*sin((1-v)*ang)+e*sin(v*ang)).normalized() if ang > .01 else d0
            p2 = pk.on_skull(n2, 0)
            if u > k:
                v = (u-k)/(1-k)
                p2, n2 = scalp(t, 26.4+(min(zend, 26.4)-26.4)*v, 0), side
            m = max(0, min(1, (26.9-zend)/2.6))
            m = m*m*(3-2*m)
            p, nrm = p1.lerp(p2, m), n1.lerp(n2, m).normalized()
            lift = .38+(mid-.38)*min(1, u/.28)
            lift = lift+(tip-lift)*max(0, (u-.55)/.45)**1.4
            front = max(0, 1-abs(t)/48)                   # stands up from the forehead
            lift += front*1.0*sin(pi*min(1, u*1.02))**1.3
            lift += flick*max(0, (u-.72)/.28)**2*1.3
            lift += .11*w*min(1, u*5)*(1-.25*u)
            p = p+nrm*lift
            top = max(0, nrm.dot(V((.1, -.45, .88))))
            crown = max(0, 1-u*2.3) if abs(t) > 60 else max(0, 1-u*6)      # dark on the crown behind, as drawn
            glow = 1.02+.22*w*min(1, u*6)+.22*max(0, top-.72)*2.6*(abs(t) < 75)-.46*crown-.10*max(0, (u-.8)/.2)
            row.append(sculpt.vertex(p, silver, glow))
        # tucked under, so that no edge stands open
        q = row_end = V(sculpt.mesh.coords[row[-1]])
        row.append(sculpt.vertex(q-side*(tip+.45)+V((0, 0, .25)), groove, .8))
        rows.append(row)
    sculpt.mesh.surface(rows)
    # dark parting
    line(groove, [(*(part_at(0)+V((0, -.25, -.55))), 0)]+[(*(part_at(q)+(part_at(q)-C).normalized()*.10), .17, .12) for q in (0, .3, .6, .85)]+[(*part_at(1), 0)], X, 8, 3)

    def lock(points, r, tint=silver, gain=1., axis=Y):
        m = len(points)
        pts = [(*p, 0) if k in (0, m-1) else (*p, r*(.75+.5*sin(pi*k/(m-1))), r*.62) for k, p in enumerate(points)]
        line(tint, pts, axis, 9, 4)
    def ribbon(q0, t1, z1, r, high, tint):               # a broad combed strand from the parting to its place at the side, ends within the shell
        r0 = part_at(q0)
        e0, e1 = (r0-C).normalized(), (scalp(t1, max(z1, 24.4), 0)-C).normalized()
        ang = e0.angle(e1)
        pts = []
        for u in (0, .12, .3, .5, .7, .86, 1):
            q = (e0*sin((1-u)*ang)+e1*sin(u*ang)).normalized()
            q = (q+V((0, -.16*sin(pi*u), 0))).normalized()
            k = sin(pi*min(1, u*1.04))**.7 if 0 < u < 1 else 0
            pts.append((*pk.on_skull(q, .45+high*sin(pi*u)**.8), r*k, r*.36*k) if k else (*pk.on_skull(q, .3), 0))
        line(tint, pts, Y, 12, 4)
    for q0, t1, z1, rr, high, tint in ((.00, -56, 27.6, 1.25, .95, silver), (.08, -66, 27.1, 1.35, 1.15, shine), (.18, -78, 26.9, 1.35, 1.1, silver), (.32, -92, 26.6, 1.35, .95, silver), (.48, -106, 25.2, 1.3, .85, silver), (.68, -124, 23.8, 1.25, .75, silver),
                                      (.00, 48, 27.9, 1.0, .8, silver), (.10, 60, 27.2, 1.15, .95, shine), (.26, 76, 26.9, 1.2, .85, silver), (.44, 92, 26.7, 1.2, .75, silver), (.66, 112, 24.8, 1.2, .7, silver)):
        ribbon(q0, t1, z1, rr, high, tint)
    for s in sides:                                      # long sideburns, flat on the cheek, ending in a point
        grid = []
        for i in range(13):
            z = 28.4-6.0*i/12
            wide = (9.5*(1-max(0, (i-3)/9)**1.7)+.2)*min(1, .35+i/4)
            mid = s*(66-7*(i/12)**1.4)
            grid.append([scalp(mid+s*wide*(j/6-1), z, .12+.42*sin(pi*(j+.4)/12.8)*(1-.55*i/12)) if z > 24.2 else face(4.02*sin(radians(mid+s*wide*(j/6-1)))*pk.ring(z)[1]/4.02*.995, z, .08+.36*sin(pi*(j+.4)/12.8)*(1-.6*i/12)) for j in range(13)])
        patch(silver, grid)
    for t in (-168, -146, -124, 124, 146, 168):          # a few broad strands down the nape, their ends turned in
        zend = rim(t)[0]
        lock([scalp(t, 26.4, 1.0), scalp(t, 24.4, 1.0), scalp(t*1.01, 22.4, .9), scalp(t*1.02, zend+.5, .75), scalp(t*1.03, zend-.35, .25)], .78, silver)


# ---- body: slim, one coat -------------------------------------------------------------------------------------------
pk.TORSO = TORSO = [(11.6, 0, .5, 0, 0), (11.7, 0, .5, 3.05, 2.55), (13.0, 0, .45, 3.15, 2.65), (14.6, 0, .3, 3.65, 3.0), (16.6, 0, .15, 4.35, 3.35), (18.2, 0, .15, 4.75, 3.35),
         (19.3, 0, .2, 4.55, 3.05), (20.0, 0, .3, 3.6, 2.6), (20.6, 0, .35, 2.4, 2.2), (20.75, 0, .35, 0, 0)]
around = pk.around


def stripes(t, count, width=.13):                          # 1 on a pin stripe, 0 beside it
    q = abs((t*count/tau+.5) % 1-.5)*tau/count
    return max(0, 1-q/width)


def clothing():
    sculpt.group = 'Coat'
    dense = []
    for a, b in zip(TORSO, TORSO[1:]):
        for k in range(2 if a[3] and b[3] else 1):
            dense.append(tuple(V(a[:3]).lerp(V(b[:3]), k/2))+((a[3]+(b[3]-a[3])*k/2), a[4]+(b[4]-a[4])*k/2))
    dense.append(TORSO[-1])
    body(coat, dense, 100, lambda i, t, p, gain: (p+V((p.x, p.y, 0)).normalized()*(.09*sin(9*t+p.z*.4)*max(0, 1-abs(p.z-13)/2.2)), gain*(1-.52*stripes(t, 20, .055))))
    # short skirt under the belt, his left side over the right one
    n, m = 110, 4
    rows = []
    for i in range(n+1):
        q = i/n
        t = .10+(tau+.16)*q
        over = .16*(1-min(1, q/.05))+.0
        row = []
        for d, order in ((.55, range(m+1)), (.28, range(m, -1, -1))):
            for j in order:
                z = 11.9-3.75*j/m+.18*sin(5*t)*(j/m)
                fl = .62*(j/m)**1.05+.20*(j/m)*sin(8*t+.6)+over
                y, w, h = pk.trunk(12.2)
                row.append(sculpt.vertex(V(((w+d+fl)*sin(t), y-(h+d+fl)*cos(t), z)), coat, (1-.52*stripes(t, 22, .05))*(1+.10*sin(8*t+.6)*(j/m)) if d > .5 else .55))
        rows.append(row)
    k = m+1
    for e in (rows[0], rows[-1]):
        a, b = e[:k], e[k:][::-1]
        for i in range(m):
            sculpt.mesh.faces.append((a[i], a[i+1], b[i+1], b[i]))
    sculpt.mesh.surface(rows)
    # blue shirt with a round neck in the deep opening
    half = lambda z: .03+.60*max(0, min(1, (z-12.9)/7.6))**1.05
    grid = []
    for i in range(16):
        z = 12.7+7.85*i/15
        grid.append([around(half(z)*(j/7-1), z, .07+.05*(1-(j/7-1)**2)) for j in range(15)])
    patch(blue, grid)
    for z, r_ in ((20.7, .30), (20.98, .17)):
        line(blue if r_ > .2 else blue_dark, [(1.72*sin(a), .28-1.72*cos(a), z, r_, r_*.8) for a in (tau*i/28 for i in range(29))], Z, 9, 1)
    for k in range(3):                                   # folds of the shirt
        z = 16.2+1.35*k
        line(blue_dark, [(*around(-half(z)*.75, z+.35, .1), 0), (*around(-.02, z-.12, .16), .05), (*around(half(z)*.75, z+.4, .1), 0)], Y, 6, 3)
    # broad shawl collar: rises round the neck behind, widest on the chest, runs out at the belt
    for s in sides:
        flat, edge = [], []
        for i in range(25):
            z = 12.75+7.9*i/24
            q = i/24
            wide = .10+.62*sin(pi*min(1, q*.62+.12))**1.6*(1-.28*max(0, q-.75)/.25)
            row = []
            for j in range(9):
                v = j/8
                lift = .16+.40*sin(pi*(v*.86+.10))**.8*(.45+.55*min(1, q*4))+(.34*max(0, q-.86)/.14)*(1-v)
                row.append(around(s*(half(z)-.015+wide*v), z+.0, lift))
            flat.append(row)
            edge.append((*around(s*(half(z)+wide), z, .24), .085, .085))
        patch(coat_light, flat)
        line(coat_dark, [(*edge[0][:3], 0)]+edge+[(*edge[-1][:3], 0)], X, 7, 1)
        for k in (.36, .70):                             # its pin stripes follow the edge
            line(coat_dark, [(*flat[i][int(k*8)], .0 if i in (1, 23) else .05) if i not in (1, 23) else (*flat[i][int(k*8)], 0) for i in range(1, 24)], X, 6, 1)
    ring_ = []
    for i in range(29):
        a = .74+(tau-1.48)*i/28
        ring_.append((2.5*sin(a), .32-2.3*cos(a), 20.62+.55*((1-cos(a))/2)**1.3, .42, .95))
    line(coat_light, [(*ring_[0][:3], 0)]+ring_+[(*ring_[-1][:3], 0)], Z, 11, 1)
    # belt, buckle, slanting sword belt
    sculpt.group = 'Belt'
    body(leather, [(11.45, 0, .5, 0, 0), (11.5, 0, .5, 3.25, 2.75), (11.7, 0, .5, 3.48, 2.95), (12.75, 0, .48, 3.48, 2.95), (12.95, 0, .48, 3.3, 2.8), (13.0, 0, .48, 0, 0)], 40)
    fr = lambda x, z: V((x, .5-2.98*sqrt(max(0, 1-(x/3.55)**2))-.08, z))
    line(gold, [(*fr(-.2+.95*cx, 12.22+.68*cz), .16, .16) for cx, cz in ((-1, -.7), (-1, .7), (-.7, 1), (.7, 1), (1, .7), (1, -.7), (.7, -1), (-.7, -1), (-1, -.7))], Y, 8, 1)
    line(gold, [(*fr(-.3, 12.22), 0), (*fr(-.25, 12.22), .1), (*fr(.95, 12.22), .1), (*fr(1.05, 12.22), 0)], Z, 6)
    grid = []
    for i in range(49):
        t = tau*i/48
        z = 11.35-1.0*sin(t)                             # low on his left
        y, w, h = pk.trunk(12.2)
        fl = .62+.20*max(0, (11.9-z)/3.75)*3.0
        grid.append([V(((w+fl+.16*sin(pi*(j+.3)/4.6))*sin(t), y-(h+fl+.16*sin(pi*(j+.3)/4.6))*cos(t), z+.21*(j-2))) for j in range(5)])
    patch('9a6428', grid)

    sculpt.group = 'Pelvis'
    body(trouser, [(8.6, 0, .55, 0, 0), (8.65, 0, .55, 2.5, 2.1), (9.6, 0, .55, 3.0, 2.5), (11.2, 0, .5, 3.1, 2.6), (11.9, 0, .5, 3.0, 2.5), (11.95, 0, .5, 0, 0)], 32)


def legs():
    """in final heights: long and slim, over them the wide folded cuffs and the round shoes"""
    top = 8.9+LIFT
    for s in sides:
        sculpt.group = 'Trousers%d' % s
        x, y = 2.39*s, .41+.48*s
        line(trouser, [(1.72*s, .55, top+.6, 0), (1.72*s, .55, top+.2, 1.6, 1.95), (1.78*s, .5+.05*s, top-1.6, 1.72, 1.95), (1.98*s, .28+.15*s, 9.8, 1.42, 1.55), (2.1*s, .12+.25*s, 8.6, 1.28, 1.38), (2.2*s, .32+.35*s, 7.4, 1.30, 1.48),
                       (2.3*s, .42+.45*s, 6.3, 1.18, 1.34), (x, y, 5.0, 1.05, 1.15), (x, y, 4.6, 0)], X, 22, 3)
        for k in range(3):
            line(sleeve_dark, [(2.1*s-.8*s, -.85+.22*s, 9.3-.55*k, 0), (2.1*s, -1.18+.22*s, 9.05-.55*k, .06), (2.1*s+.8*s, -.85+.22*s, 9.35-.55*k, 0)], Y, 6, 2)
        # cuffs: a wide roll that sags over the shoe, folded over once
        sculpt.group = 'Boot%d' % s

        def sag(deep):
            return lambda i, t, p, gain: (p+(p-V((x, y, p.z))).normalized()*(.13*sin(5*t+i*.8+s)+.07*sin(9*t-i))+V((0, 0, .22*sin(2*t+s)+.12*sin(5*t+1)))*deep, gain*(1+.07*sin(5*t+i*.8+s)))
        body(cuff, [(3.7, x, y, 0, 0), (3.75, x, y, 2.1, 2.3), (4.1, x, y, 2.5, 2.7), (4.7, x, y, 2.62, 2.8), (5.3, x, y, 2.42, 2.6), (5.5, x, y, 2.2, 2.35), (5.55, x, y, 0, 0)], 36, sag(.8))
        body(cuff, [(5.0, x, y, 0, 0), (5.05, x, y, 2.2, 2.35), (5.35, x, y, 2.5, 2.66), (6.0, x, y, 2.55, 2.7), (6.7, x, y, 2.25, 2.4), (6.95, x, y, 1.95, 2.1), (6.8, x, y, 1.5, 1.65), (6.3, x, y, 1.3, 1.4), (6.2, x, y, 0, 0)], 36, sag(1.))


def boots():
    """big round shoes: thin sole, bulging toe, an ankle with creases"""
    sole, brown_, light, dark = '2b150a', '8b4e1e', 'b87a34', '4a270f'
    for s in sides:
        sculpt.group = 'Boot%d' % s
        x, y = 2.39*s, .41+.48*s
        deck = lambda c, stack, n=26: body(c, [(z, x+s*dx, y+dy, w, h) for z, dx, dy, w, h in stack], n)
        deck(sole, [(0, .33, -1.5, 0, 0), (0, .33, -1.5, 2.2, 3.6), (.16, .33, -1.5, 2.42, 3.86), (.46, .33, -1.5, 2.44, 3.88), (.6, .33, -1.5, 2.3, 3.7), (.62, .33, -1.5, 0, 0)])

        def bulge(i, t, p, gain):                        # the toe cap swells forwards and up
            f = max(0, cos(t))
            k = f**2*exp(-((p.z-1.9)/1.5)**2)
            return p+V((0, -.35*k, .42*k)), gain*(1+.22*max(0, f)**6*exp(-((p.z-2.4)/.9)**2))
        deck(brown_, [(.42, .32, -1.5, 0, 0), (.5, .32, -1.5, 2.42, 3.82), (.9, .33, -1.5, 2.56, 3.95), (1.6, .34, -1.48, 2.6, 3.92), (2.3, .33, -1.4, 2.45, 3.62), (2.85, .26, -1.1, 2.2, 3.05), (3.2, .16, -.6, 1.95, 2.5),
                      (3.6, .05, .0, 1.86, 2.1), (4.4, 0, .1, 1.9, 2.05), (4.8, 0, 0, 1.9, 2.0), (4.85, 0, 0, 0, 0)], 32) if False else body(brown_, [(z, x+s*dx, y+dy, w, h) for z, dx, dy, w, h in
                     [(.42, .32, -1.5, 0, 0), (.5, .32, -1.5, 2.42, 3.82), (.9, .33, -1.5, 2.56, 3.95), (1.6, .34, -1.48, 2.6, 3.92), (2.3, .33, -1.4, 2.45, 3.62), (2.85, .26, -1.1, 2.2, 3.05), (3.2, .16, -.6, 1.95, 2.5),
                      (3.6, .05, .0, 1.86, 2.1), (4.4, 0, .1, 1.9, 2.05), (4.8, 0, 0, 1.9, 2.0), (4.85, 0, 0, 0, 0)]], 32, bulge)
        for j in range(3):
            line(dark, [(x-1.75, y-.75, 3.05+j*.36, 0), (x-.8, y-1.95+.25*j, 3.12+j*.36, .08), (x+.4, y-2.05+.25*j, 3.02+j*.36, .1), (x+1.8, y-.85, 3.2+j*.36, 0)], Y, 6, 3)


HANDS = {}                                               # knuckles, thumb and palm of each hand, for the poses of duke_moves.py
pk.ARMS = ARMS = {1: (V((4.85, .15, 18.2)), V((7.35, .75, 14.0)), V((7.0, -1.25, 10.4))), -1: (V((-4.85, .15, 18.2)), V((-7.25, .95, 14.0)), V((-6.75, -1.45, 10.45)))}
PUFF = 3.55


def arms():
    for s in sides:
        sh, el, wr = ARMS[s]
        f = (wr-el).normalized()
        knuck = (f+V((-s*.08, 0, -.12))).normalized()
        thumb = V((-s*.25, -1, .1))
        thumb = (thumb-knuck*thumb.dot(knuck)).normalized()
        check_arm('duke %+d' % s, s, sh, el, wr, knuck, thumb, (0, -1, 0))
        palm = knuck.cross(thumb)
        if palm.x*s > 0:
            palm = -palm
        HANDS[s] = (knuck, thumb, palm)
        u = (el-sh).normalized()
        sculpt.group = 'Arm%d' % s
        first, start = len(sculpt.mesh.coords), len(sculpt.mesh.faces)
        line(sleeve, [(*(sh+u*1.0), 0), (*(sh+u*1.4), 1.15), (*(el-u*1.2), 1.12), (*(el-u*.3), 1.18), (*(el+f*.6), 1.20), (*(el+f*1.7), 1.06), (*(wr-f*1.0), .88), (*(wr-f*.2), .86), (*(wr-f*.15), 0)], thumb, 20, 4)
        line(sleeve_dark, [(*(wr-f*.5), 0), (*(wr-f*.45), .94), (*(wr-f*.2), 1.0), (*(wr+f*.05), .95), (*(wr+f*.08), 0)], thumb, 20, 2)
        first, start = len(sculpt.mesh.coords), len(sculpt.mesh.faces)
        line(skin, [(*(wr-f*.5), 0), (*(wr-f*.4), .84), (*wr, .84), (*(wr+knuck*.6), 1.02, .80), (*(wr+knuck*1.4), 1.18, .78), (*(wr+knuck*2.1), 1.1, .7), (*(wr+knuck*2.5), 0)], thumb, 18, 4)
        ball = wr+knuck*.9+thumb*.78+palm*.2
        line(skin, [(*(wr+knuck*.4+thumb*.3), 0), (*ball, .5), (*(ball+knuck*.75+thumb*.25+palm*.35), .45), (*(ball+knuck*1.45+thumb*.02+palm*.8), .38), (*(ball+knuck*1.85-thumb*.2+palm*1.0), 0)], palm, 12, 3)
        om.fuse(first, start, cell=.1, rounds=5, triangles=1300)
        for j in range(4):
            o = wr+knuck*2.0+thumb*(.87-.57*j)
            c = 1+.07*j
            line(skin, [(*(o-knuck*.5), 0), (*(o+knuck*.05), .36), (*(o+knuck*.62+palm*.22*c), .36), (*(o+knuck*.80+palm*.80*c), .34), (*(o+knuck*.32+palm*1.28*c), .31), (*(o-knuck*.25+palm*1.12*c), .27), (*(o-knuck*.55+palm*.9*c), 0)], thumb, 10, 3)
        # the huge puffed sleeve: gathered at the shoulder seam and into a band above the elbow
        sculpt.group = 'Puff%d' % s
        c0 = sh+u*.75+V((s*1.15, 0, .35))
        off = (c0-sh)-u*(c0-sh).dot(u)                   # the ball sits outside the arm's axis, its lower end must close round the arm (user 2026-12-23)
        long_ = .74*PUFF
        e1 = (thumb-u*thumb.dot(u)).normalized()
        e2 = u.cross(e1).normalized()
        m, n = 12, 84
        rows = []
        for i in range(m+1):
            a = pi*i/m
            row = []
            for j in range(n+1):
                b = tau*j/n
                gather = abs(cos(a))**2.2
                q = sin(a)**.82*(1+.055*cos(18*b)*gather) if 0 < i < m else 0
                w_ = max(0, min(1, (a/pi-.42)/.46)); w_ = w_*w_*(3-2*w_)
                p = c0-off*w_-u*cos(a)*long_+(e1*cos(b)*.97+e2*sin(b)*1.03)*q*PUFF
                row.append(sculpt.vertex(p, coat, (1-.52*stripes(b, 14, .085)*min(1, sin(a)*2.2))*(1+.13*cos(18*b)*gather+.16*max(0, (p-c0).normalized().dot(V((s*.35, -.5, .79))))**3)))
            rows.append(row)
        sculpt.mesh.surface(rows)
        b0 = c0-off+u*long_*.84
        line(coat, [(*b0, 0), (*(b0+u*.05), 1.56), (*(b0+u*.3), 1.68), (*(b0+u*.85), 1.62), (*(b0+u*1.08), 1.44), (*(b0+u*1.12), 1.2), (*(b0+u*1.0), 0)], thumb, 28, 2)


RAPIER = (V((4.35, -2.35, 11.7)), V((.24, .30, -.92)).normalized())


def rapier():
    sculpt.group = 'Rapier'
    a, d = RAPIER                      # mouth of the scabbard, its direction: down, out and a little back
    side = d.cross(Y).normalized()
    front = d.cross(side).normalized()
    if front.y > 0:
        front = -front

    def turned(c, prof, n=28, gain=1.):                  # turned part on the axis of the blade: (how far down, radius)
        rows = []
        for h, r_ in prof:
            rows.append([sculpt.vertex(a+d*h+(side*cos(tau*j/n)+front*sin(tau*j/n))*r_, c, gain) for j in range(n+1)])
        sculpt.mesh.surface(rows)
    line(steel, [(*(a+d*.3), 0), (*(a+d*.35), .62, .36), (*(a+d*5), .54, .32), (*(a+d*9.4), .44, .27), (*(a+d*9.5), 0)], side, 14, 3)
    line(scabbard, [(*(a+d*1.7+front*.33), 0), (*(a+d*2.2+front*.36), .13, .06), (*(a+d*8.6+front*.28), .11, .05), (*(a+d*9.1+front*.24), 0)], side, 7, 2)      # its ridge
    line(gold, [(*(a+d*9.2), 0), (*(a+d*9.25), .54, .37), (*(a+d*9.7), .52, .36), (*(a+d*10.5), .3, .22), (*(a+d*11.1), 0)], side, 12, 3)
    line(leather, [(*(a+d*.2), 0), (*(a+d*.25), .74, .5), (*(a+d*1.5), .72, .48), (*(a+d*1.55), 0)], side, 14, 2)
    for h in (.3, 1.4):
        line(gold, [(*(a+d*h), 0), (*(a+d*(h+.02)), .82, .57), (*(a+d*(h+.22)), .82, .57), (*(a+d*(h+.24)), 0)], side, 14, 1)
    # the sword itself is a group of its own: he draws it in the fight (duke_moves.py); its blade stands inside the scabbard
    sculpt.group = 'Sword'
    line('e8ecf2', [(*(a+d*.1), 0), (*(a+d*.15), .30, .15), (*(a+d*4), .26, .13), (*(a+d*8.6), .17, .10), (*(a+d*10.2), 0)], side, 8, 2)
    # the cup, open towards the hand
    turned(gold, [(.35, 0), (.33, .5), (.12, 1.15), (-.35, 1.75), (-.95, 2.08), (-1.45, 2.16), (-1.6, 2.26), (-1.72, 2.2), (-1.66, 2.02), (-1.4, 1.94), (-.9, 1.84), (-.3, 1.5), (.05, .95), (.12, 0)])
    # grip with silver wire, pommel with the red stone, knuckle bow
    line(black, [(*(a+d*.1), 0), (*a, .42), (*(a-d*2.2), .46), (*(a-d*4.2), .38), (*(a-d*4.3), 0)], side, 12, 3)
    for k in range(6):
        h = -.7-.62*k
        line(steel, [(*(a+d*(h+.12*sin(q))+(side*cos(q)+front*sin(q))*.46), .06, .06) for q in (tau*i/14 for i in range(15))], d, 5, 1)
    p = a-d*4.9
    egg(gold, p, (.82, .82, .82), n=18, r=12)
    egg(ruby, p+front*.55, (.5, .5, .5), n=14, r=9)
    egg('f3a7b2', p+front*1.0+V((-.14, 0, .16)), (.11, .07, .11), n=8, r=5)
    bow = [a+d*h+front*r_ for h, r_ in ((-1.55, 2.15), (-2.3, 2.55), (-3.3, 2.45), (-4.2, 1.75), (-4.75, .75))]
    line(gold, [(*bow[0], 0)]+[(*q, .26, .17) for q in bow]+[(*(bow[-1]-front*.3), 0)], side, 9, 4)
    sculpt.group = 'Rapier'
    line(leather, [(3.3, -2.35, 12.3, 0), (3.6, -2.75, 12.15, .14, .34), (4.1, -2.75, 11.7, .14, .34), (4.4, -2.5, 11.2, 0)], Z, 8, 3)


def build():
    sculpt.start()
    head(); hair()
    co = sculpt.mesh.coords
    n = len(co)
    o = V((0, .15, 20.4))
    for i in range(n):                                    # smaller, seated on the neck, a little forward
        co[i] = o+(V(co[i])-V((0, -.1, 20.55)))*HEAD+V((0, -.25, .15))
    neck(); clothing(); arms(); rapier()
    for i in range(len(co)):
        co[i] = V(co[i])+V((0, 0, LIFT))
    legs(); boots()


def preview():
    source = inspect.getsource(om.preview)
    source = source[:source.index("    shot('Dorfalter'")]+"""
    shot('Vorne',-22,16,45,(0,0,17.5),737,870)
    shot('Ruecken',145,19,45,(0,2,17.5),737,870)
    shot('Seite',-90,8,45,(0,2,17.5),737,870)
    shot('Links',80,10,45,(0,2,17.5),737,870)
    shot('Gesicht',18,8,14,(0,-1,30.2),900,760)
    shot('Frontal',0,4,14,(0,-1,30.2),900,760)
    shot('Profil',-90,4,17,(0,1,30),900,760)
    shot('Oben',25,45,20,(0,0,30),700,700)
    shot('Spiel',45,30,45,(0,0,17),584,668)
    shot('SpielRueck',-135,30,45,(0,0,17),584,668)
"""
    g = dict(om.__dict__, file=file, out=out)
    exec(source, g)
    g['preview']()


if __name__ == '__main__':
    out.mkdir(exist_ok=True, parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build()
    k = HEIGHT/max(V(v).z for v in sculpt.mesh.coords)
    man = om.finish('Duke', k)
    bpy.context.view_layer.objects.active = man
    print('height %.2f, scale %.3f' % (max(v.co.z for v in man.data.vertices), k))
    bpy.ops.export_scene.gltf(filepath=str(file), export_format='GLB', use_selection=True, export_animations=False, export_vertex_color='NONE', export_image_format='AUTO')
    print(file, file.stat().st_size, 'bytes', flush=True)
    if '--preview' in sys.argv:
        preview()
