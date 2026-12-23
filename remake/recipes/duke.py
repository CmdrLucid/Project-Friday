"""The Duke of Mercator (entity types 112 / 158, sprite graphics $0C / $0D; his statue stands in the castle court, room 31). Static Blender 5.2 game mesh.
Read on the sprite (rows 0 back / 1 front, row 0 of $0D = in his chair): silver hair with dark depths, parted, full at the temples, chin long at the sides, down over the
collar behind, ears free; lean face, narrow eyes under dark straight brows; golden brown jacket with round puffed shoulders and a skirt under a black belt, a paler strap
from his left shoulder to the right hip, blue jewel at the neck; grey sleeves, grey trousers, pale grey cuffs over big brown shoes; a rapier with a golden basket at the left hip.
45 to 47 pixels high, Pockets and Nigel 41 to 43: 1.09 times their height, with longer legs (user 2026-11-21: 'wie ein groesseres, schlankeres Nigel-Modell').
Skull, face helpers, hands and studio come from pockets.py / old_man.py with his own numbers.  Build: blender -b --factory-startup -P duke.py -- --preview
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
LIFT = 3.0                                               # so much longer are his legs than those of the figures he shares parts with
sides = (-1, 1)
skin, warm, shade, deep = 'eeb383', 'd98a66', 'a8683f', '5d3018'
silver, groove, shine = '83848f', '30313a', 'b9bac4'
brow = '33323a'
coat, coat_light, coat_dark = 'a9631f', 'd6983c', '6b3a12'
strap, black, blue = 'e2ae52', '1d1a1f', '1f2fd0'
sleeve, sleeve_dark = '74757f', '4b4c55'
trouser, cuff = '5d5e68', 'b4b5bd'
gold, steel, scabbard = 'e3a93b', 'b9bcc6', '2d2c34'

pk.skin, pk.warm, pk.shade, pk.deep, pk.hair = skin, warm, shade, deep, brow
# z, x, y, width, depth: narrower than Pockets, a longer chin
pk.SKULL = [(20.35, 0, -1.95, 0, 0), (20.55, 0, -2.0, 1.25, 1.35), (21.1, 0, -1.8, 2.05, 2.2), (22.2, 0, -1.2, 3.05, 3.2), (23.5, 0, -.85, 3.75, 3.75),
            (24.8, 0, -.7, 4.12, 4.0), (25.8, 0, -.65, 4.28, 4.12), (26.8, 0, -.55, 4.34, 4.22), (27.7, 0, -.45, 4.34, 4.36), (28.8, 0, -.3, 4.24, 4.42),
            (29.8, 0, -.15, 3.96, 4.25), (30.7, 0, 0, 3.42, 3.75), (31.5, 0, .1, 2.55, 2.85), (32.1, 0, .15, 1.4, 1.6), (32.35, 0, .15, 0, 0)]


def relief(x, z):
    """high cheekbones, hollow cheeks, a straight brow, a narrow chin that stands out"""
    return (.24*exp(-((abs(x)-2.6)/.85)**2-((z-24.5)/.6)**2) - .20*exp(-((abs(x)-1.75)/1.1)**2-((z-26.0)/.7)**2)
            - .30*exp(-((abs(x)-2.45)/.8)**2-((z-22.8)/.75)**2) + .16*exp(-(x/2.5)**2-((z-27.3)/.5)**2) + .30*exp(-(x/1.0)**2-((z-21.2)/.6)**2))


pk.relief = relief
face = pk.face
# his eyes: Pockets' almond, but narrow and half closed, so that he looks down on people
src = inspect.getsource(pk.eye)
assert '.62*arch**.8' in src and '.62*arch**.55' in src
src = src.replace('.62*arch**.8', '.40*arch**.8').replace('.62*arch**.55', '.42*arch**.62').replace("('2c160d', .235, .03), ('5a2f14', .195, .045), ('130c10', .125, .06)", "('1c2230', .215, .03), ('4c6480', .175, .045), ('0f0e14', .10, .06)")
exec(src, pk.__dict__)


def head():
    sculpt.group = 'Neck'
    body(skin, [(18.6, 0, .5, 0, 0), (18.7, 0, .5, 1.95, 1.9), (20.5, 0, .25, 1.75, 1.8), (22.4, 0, .1, 1.75, 1.8), (22.5, 0, .1, 0, 0)], 20)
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
        egg(skin, (s*4.32, -.35, 24.9), (.85, .72, 1.42), (-.2, s*.15, 0), 14, 10)
        egg(warm, (s*4.64, -.8, 25.1), (.45, .24, .9), (-.2, s*.15, 0), 12, 8)
        egg(skin, (s*4.3, -.72, 24.05), (.38, .28, .4))
        pk.eye(s)
        up = .30 if s > 0 else .04                       # one brow raised
        line(brow, [(*face(s*.55, 26.72, .0), 0), (*face(s*.9, 26.78+up*.4, .14), .27, .24), (*face(s*1.75, 26.98+up, .18), .34, .27), (*face(s*2.7, 27.08+up, .14), .26, .22), (*face(s*3.6, 26.62+up*.6, 0), 0)], Z, 11, 3)
        line(shade, [(*face(s*1.2, 23.95, .02), 0), (*face(s*1.65, 23.45, .02), .05), (*face(s*1.95, 22.75, .02), 0)], Y, 6)      # fold beside the nose
        for j in range(2):
            line(shade, [(*face(s*3.2, 25.5-.12*j, .02), 0), (*face(s*3.45, 25.55-.34*j, .03), .035), (*face(s*3.68, 25.7-.55*j, .02), 0)], Y, 6)
    # long narrow aquiline nose
    line(skin, [(*face(0, 27.25, -.3), 0), (*face(0, 26.6, -.2), .46, .46), (0, -4.85, 25.8, .46, .60), (0, -5.15, 25.0, .46, .66), (0, -5.28, 24.25, .54, .62), (0, -5.15, 23.75, .55, .48), (0, -4.85, 23.4, .38, .32), (0, -4.65, 23.2, 0)], X, 16, 3)
    for s in sides:
        egg(skin, (s*.50, -4.88, 23.72), (.32, .46, .30), (0, 0, s*.2), 12, 8)
        egg(deep, (s*.42, -5.10, 23.47), (.13, .15, .07), (.3, 0, s*.3), 9, 6)
    # thin mouth, one corner drawn up
    line(deep, [(*face(-1.25, 22.15, -.01), 0), (*face(-.6, 22.08, .05), .075), (*face(.1, 22.08, .06), .08), (*face(.8, 22.2, .05), .075), (*face(1.4, 22.52, .0), 0)], Y, 7, 3)
    line(warm, [(*face(-1.0, 22.27, -.04), 0), (*face(-.3, 22.38, .06), .13, .10), (*face(.4, 22.4, .06), .13, .10), (*face(1.1, 22.5, -.03), 0)], Z, 9)
    line(warm, [(*face(-.85, 21.88, -.04), 0), (*face(-.2, 21.78, .10), .18, .13), (*face(.45, 21.82, .09), .17, .13), (*face(.95, 21.98, -.03), 0)], Z, 9)
    line(shade, [(*face(-.5, 21.42, -.02), 0), (*face(0, 21.36, -.01), .05), (*face(.5, 21.42, -.02), 0)], Y, 6)


C = V((0, -.4, 26.2))
PART = [V((1.25, -3.6, 30.6)), V((1.35, -2.2, 31.9)), V((1.0, -.4, 32.7)), V((.5, 1.4, 32.2))]      # the parting, from the forehead back to the crown (his left side)


def part_at(q):
    q = max(0, min(.999, q))*3
    i = int(q)
    return PART[i].lerp(PART[i+1], q-i)


# azimuth from the front (+ = his left): height where the hair ends, thickness in the middle of its way, thickness at the end, how far the ends turn out
RIM = [(0, 29.0, .95, .10, 0), (22, 28.9, 1.0, .12, 0), (40, 28.0, 1.15, .25, 0), (54, 26.6, 1.25, .5, .1), (64, 25.0, 1.2, .55, .2), (73, 23.6, 1.05, .45, .2), (82, 25.9, .95, .55, 0), (92, 26.7, 1.0, .75, 0), (101, 25.2, 1.0, .8, .1),
       (109, 22.4, 1.0, .75, .35), (120, 21.0, 1.05, .8, .5), (138, 20.3, 1.1, .85, .55), (158, 19.9, 1.15, .85, .55), (180, 19.6, 1.2, .85, .55)]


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
            lift += front*1.15*sin(pi*min(1, u*1.02))**1.3
            lift += flick*max(0, (u-.72)/.28)**2*1.3
            lift += .17*w*min(1, u*5)*(1-.25*u)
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
    for s, wide in ((-1, 1.), (1, .62)):                  # waves that rise from the parting and fall beside the forehead
        for k in range(4):
            a0 = s*(8+15*k*wide)
            r0 = part_at(.06+.16*k)
            e = []
            for u in (0, .22, .5, .78, 1):
                t = 16+(a0*1.55-16)*u if s < 0 else 16+(a0*1.3+18-16)*u
                z = r0.z+(28.6-1.1*k-r0.z)*u**1.35
                q = (scalp(t, max(z, 25.4), 0)-C).normalized() if u else (r0-C).normalized()
                e.append(pk.on_skull(q, 1.05+1.0*sin(pi*u)*(1-.12*k)-.25*u))
            lock(e, .40, shine if k % 2 == 0 else silver, 1, Z)
        for k in range(3):                               # side locks in front of the ear
            t = s*(56+7*k)
            lock([scalp(t-s*3, 28.6, 1.2), scalp(t, 26.8, 1.35), scalp(t+s*2, 25.0, 1.15), scalp(t+s*4, 23.6-.5*k, .95), scalp(t+s*5, 22.9-.4*k, .55)], .34, silver if k % 2 else shine)
        for k in range(5):                               # ends over the collar
            t = s*(112+16*k)
            zend = rim(t)[0]
            lock([scalp(t-s*4, 25.6, 1.0), scalp(t-s*1, 23.4, 1.2), scalp(t+s*2, zend+1.2, 1.35), scalp(t+s*4, zend-.2, 1.9), scalp(t+s*5, zend-.8, 2.6)], .46, shine if k % 2 else silver)


# ---- body: slim, one coat -------------------------------------------------------------------------------------------
pk.TORSO = TORSO = [(11.6, 0, .5, 0, 0), (11.7, 0, .5, 3.55, 2.85), (13.0, 0, .45, 3.6, 2.9), (14.6, 0, .3, 3.85, 3.15), (16.6, 0, .15, 4.25, 3.45), (18.2, 0, .15, 4.4, 3.4),
         (19.3, 0, .2, 4.15, 3.1), (20.1, 0, .3, 3.35, 2.65), (20.7, 0, .35, 2.35, 2.2), (20.75, 0, .35, 0, 0)]
around = pk.around


def clothing():
    sculpt.group = 'Coat'
    dense = []
    for a, b in zip(TORSO, TORSO[1:]):
        for k in range(3 if a[3] and b[3] else 1):
            dense.append(tuple(V(a[:3]).lerp(V(b[:3]), k/3))+((a[3]+(b[3]-a[3])*k/3), a[4]+(b[4]-a[4])*k/3))
    dense.append(TORSO[-1])

    def silk(i, t, p, gain):                              # the drawn slanting gloss of the cloth
        f = sin(3.2*t+p.z*1.15)
        return p+V((p.x, p.y, 0)).normalized()*(.07*sin(7*t+p.z*.5)*max(0, 1-abs(p.z-13)/2.5)), gain*(1+.16*max(0, f)**3)
    body(coat, dense, 48, silk)
    # skirt under the belt, open in front
    n, m = 60, 9
    rows = []
    for i in range(n+1):
        q = i/n
        t = .16+(tau-.32)*q
        row = []
        for d, order in ((.62, range(m+1)), (.3, range(m, -1, -1))):
            for j in order:
                z = 11.9-4.1*j/m-.35*sin(pi*q)
                fl = 1.15*(j/m)**1.15+.26*(j/m)*sin(9*t)
                y, w, h = pk.trunk(12.2)
                row.append(sculpt.vertex(V(((w+d+fl)*sin(t), y-(h+d+fl)*cos(t), z)), coat, (1+.14*max(0, sin(3.2*t+z*1.1))**3) if d > .5 else .55))
        rows.append(row)
    k = m+1
    for e in (rows[0], rows[-1]):
        a, b = e[:k], e[k:][::-1]
        for i in range(m):
            sculpt.mesh.faces.append((a[i], a[i+1], b[i+1], b[i]))
    sculpt.mesh.surface(rows)
    y, w, h = pk.trunk(12.2)
    hem = []
    for i in range(61):
        q = i/60
        t = .16+(tau-.32)*q
        fl = 1.15+.26*sin(9*t)
        hem.append((*V(((w+.5+fl)*sin(t), y-(h+.5+fl)*cos(t), 7.85-.35*sin(pi*q))), .2, .2))
    line(coat_light, [(*hem[0][:3], 0)]+hem+[(*hem[-1][:3], 0)], Z, 7, 1)
    # dark shirt in the open neck, lapels, collar, blue jewel on a white cloth
    grid = []
    for i in range(13):
        z = 15.4+5.0*i/12
        half = .02+.52*(i/12)**1.15
        grid.append([around(half*(j/6-1), z, .06+.06*(1-(j/6-1)**2)) for j in range(13)])
    patch(black, grid)
    for s in sides:
        flat = []
        for i in range(11):
            z = 14.9+5.6*i/10
            a = .02+.52*max(0, (z-15.4)/5.0)**1.15
            wide = (.05+.62*sin(pi*min(1, (i/10)**.8*.86))**.9)
            flat.append([around(s*(a+wide*j/6), z, .2+.26*sin(pi*(j+.6)/7)) for j in range(7)])
        patch(coat_light, flat)
        line(coat_dark, [(*around(s*.03, 15.2, .2), 0)]+[(*around(s*(.02+.52*max(0, (z-15.4)/5.0)**1.15), z, .34), .10, .10) for z in (15.8, 16.8, 17.8, 18.8, 19.7)]+[(*around(s*.62, 20.5, .3), 0)], X, 7, 2)
        for z in (14.3, 13.2):
            egg(gold, around(s*.13, z, .16), (.17, .12, .17), n=10, r=7)
    line(coat_dark, [(*around(0, 15.2, .04), 0), (*around(0, 14.6, .10), .08), (*around(0, 13.2, .10), .08), (*around(0, 12.7, .06), 0)], X, 6)
    ring_ = []
    for i in range(25):                                   # standing collar, open in front
        a = .62+(tau-1.24)*i/24
        ring_.append((2.35*sin(a), .28-2.2*cos(a), 20.75+.35*(1-cos(a))/2, .30, .72))
    line(coat, [(*ring_[0][:3], 0)]+ring_+[(*ring_[-1][:3], 0)], Z, 10, 1)
    for j, (z, w_, d_) in enumerate(((20.0, 1.25, .5), (19.4, .95, .5), (18.75, .7, .42))):
        egg('d7d8e2', around(0, z, .15), (w_, d_, .5), (.25, 0, 0), 16, 9)
    egg(gold, around(0, 18.95, .5), (.78, .22, .95), (.2, 0, 0), 18, 10)
    egg(blue, around(0, 18.95, .66), (.56, .26, .72), (.2, 0, 0), 16, 10)
    egg('a9b6ff', around(-.05, 19.2, .92), (.12, .05, .15), n=8, r=5)
    # strap: his left shoulder to the right hip, round the back again
    pts = []
    for i in range(33):
        a = tau*i/32
        t = 1.02-a                                       # starts over the left shoulder, comes down across the chest
        z = 15.9+4.1*cos(a)
        pts.append((*around(t, max(12.4, min(19.75, z)), .34), .13, .62))
    grid = []
    for i in range(65):
        a = tau*i/64
        t = .95-a
        z = 16.0+4.0*cos(a)*(1 if cos(a) > 0 else .92)
        z = max(12.5, min(19.6, z))
        g_ = max(0, min(1, (cos(t)-.25)/.35))*max(0, min(1, (z-13.4)/1.6))
        lift = .20+.46*g_*g_*(3-2*g_)                    # in front over the lapel
        grid.append([around(t+.02*(j-3), z+.30*(j-3)*.62, lift+.16*sin(pi*(j+.35)/6.7)) for j in range(7)])
    patch(strap, grid)
    sculpt.group = 'Belt'
    body(black, [(11.45, 0, .5, 0, 0), (11.5, 0, .5, 3.75, 3.05), (11.75, 0, .5, 3.95, 3.22), (12.55, 0, .48, 3.95, 3.22), (12.8, 0, .48, 3.8, 3.1), (12.85, 0, .48, 0, 0)], 36)
    for a, b, r in ((.72, .55, .17), (.0, .0, 0)):
        if r:
            line(gold, [(a*cos(q)+.0, -2.98-.12, 12.15+b*sin(q), r, r) for q in (tau*i/16 for i in range(17))], Y, 7, 1)
    line(gold, [(-.45, -3.1, 12.15, 0), (-.4, -3.16, 12.15, .1), (.5, -3.16, 12.15, .1), (.6, -3.1, 12.15, 0)], Z, 6)

    sculpt.group = 'Pelvis'
    body(trouser, [(8.6, 0, .55, 0, 0), (8.65, 0, .55, 2.8, 2.3), (9.6, 0, .55, 3.4, 2.75), (11.2, 0, .5, 3.55, 2.85), (11.9, 0, .5, 3.45, 2.75), (11.95, 0, .5, 0, 0)], 32)


def legs():
    """in final heights: these are longer than the shared figures'"""
    for s in sides:
        sculpt.group = 'Trousers%d' % s
        x = 2.02*s
        line(trouser, [(x*.9, .6, 12.6, 0), (x*.9, .6, 12.2, 1.9, 2.3), (x*.95, .5+.05*s, 11.2, 2.0, 2.25), (x*1.04, .32+.15*s, 9.4, 1.72, 1.88), (x*1.10, .24+.25*s, 8.1, 1.56, 1.68), (x*1.13, .38+.35*s, 7.0, 1.62, 1.78),
                       (x*1.16, .42+.45*s, 6.2, 1.74, 1.92), (x*1.17, .41+.48*s, 5.5, 1.6, 1.75), (x*1.17, .41+.48*s, 5.3, 0)], X, 24, 3)
        for k in range(3):                               # folds at the knee
            line(sleeve_dark, [(x*1.08-.9*s, -1.05+.22*s, 8.9-.62*k, 0), (x*1.08, -1.36+.22*s, 8.65-.62*k, .07), (x*1.08+.9*s, -1.05+.22*s, 8.95-.62*k, 0)], Y, 6, 2)


def boots():
    om.sole, om.tan, om.honey, om.brown = '2b150a', '8b4e1e', cuff, '4a270f'
    om.boots()


pk.ARMS = ARMS = {1: (V((4.35, .15, 18.75)), V((5.75, .8, 15.0)), V((5.95, -.85, 11.45))), -1: (V((-4.35, .15, 18.75)), V((-5.75, .9, 15.0)), V((-5.75, -1.65, 11.75)))}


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
        u = (el-sh).normalized()
        sculpt.group = 'Arm%d' % s
        first, start = len(sculpt.mesh.coords), len(sculpt.mesh.faces)
        line(sleeve, [(*(sh-u*.4), 0), (*(sh+u*.2), 1.35), (*(el-u*1.6), 1.32), (*(el-u*.4), 1.38), (*(el+f*.6), 1.40), (*(el+f*1.8), 1.22), (*(wr-f*1.0), 1.0), (*(wr-f*.35), .98), (*(wr-f*.3), 0)], thumb, 20, 4)
        for k in range(3):                               # folds in the bend
            q = el+(f*(.5*k-.1) if k else -u*.4)
            line(sleeve_dark, [(*(q-palm*1.0-thumb*.8), 0), (*(q-palm*1.38), .07), (*(q-palm*1.0+thumb*.8), 0)], knuck, 6, 2)
        line(sleeve_dark, [(*(wr-f*1.05), 0), (*(wr-f*1.0), 1.12), (*(wr-f*.55), 1.2), (*(wr-f*.1), 1.14), (*(wr+f*.02), 0)], thumb, 20, 2)
        line('d7d8e2', [(*(wr-f*.2), 0), (*(wr-f*.12), 1.1), (*(wr+f*.2), 1.2), (*(wr+f*.42), 1.02), (*(wr+f*.43), 0)], thumb, 20, 2)      # a little white cuff
        first, start = len(sculpt.mesh.coords), len(sculpt.mesh.faces)
        line(skin, [(*(wr-f*.5), 0), (*(wr-f*.4), .84), (*wr, .84), (*(wr+knuck*.6), 1.02, .80), (*(wr+knuck*1.4), 1.18, .78), (*(wr+knuck*2.1), 1.1, .7), (*(wr+knuck*2.5), 0)], thumb, 18, 4)
        ball = wr+knuck*.9+thumb*.78+palm*.2
        line(skin, [(*(wr+knuck*.4+thumb*.3), 0), (*ball, .5), (*(ball+knuck*.75+thumb*.25+palm*.35), .45), (*(ball+knuck*1.45+thumb*.02+palm*.8), .38), (*(ball+knuck*1.85-thumb*.2+palm*1.0), 0)], palm, 12, 3)
        om.fuse(first, start, cell=.1, rounds=5, triangles=1300)
        for j in range(4):
            o = wr+knuck*2.0+thumb*(.87-.57*j)
            c = 1+.07*j
            line(skin, [(*(o-knuck*.5), 0), (*(o+knuck*.05), .34), (*(o+knuck*.85+palm*.2*c), .33), (*(o+knuck*1.25+palm*.8*c), .31), (*(o+knuck*.95+palm*1.35*c), .27), (*(o+knuck*.6+palm*1.45*c), 0)], thumb, 10, 3)
        # the round puffed shoulder: pleats from the seam to a band
        sculpt.group = 'Puff%d' % s
        c0 = sh+V((s*.55, 0, -.35))
        m, n = 15, 40
        rows = []
        for i in range(m+1):
            a = pi*i/m
            row = []
            for j in range(n+1):
                b = tau*j/n
                q = cos(a)
                r = sin(a)*(1+.045*cos(10*b)*sin(a)) if 0 < i < m else 0
                e1 = thumb
                e2 = u.cross(e1).normalized()
                p = c0-u*q*2.25+(e1*cos(b)+e2*sin(b))*r*2.45
                row.append(sculpt.vertex(p, coat, 1+.10*cos(10*b)*sin(a)+.22*max(0, (p-c0).normalized().dot(V((s*.35, -.55, .75))))**4))
            rows.append(row)
        sculpt.mesh.surface(rows)
        line(coat_dark, [(*(c0+u*1.72), 0), (*(c0+u*1.78), 1.52), (*(c0+u*2.05), 1.62), (*(c0+u*2.35), 1.5), (*(c0+u*2.4), 0)], thumb, 24, 2)


def rapier():
    sculpt.group = 'Rapier'
    a, d = V((4.75, -.9, 11.6)), V((.16, .60, -.80)).normalized()                       # mouth of the scabbard, its direction down and back
    line(scabbard, [(*a, 0), (*(a+d*.1), .50, .34), (*(a+d*5), .44, .30), (*(a+d*9.6), .34, .25), (*(a+d*10.4), .1), (*(a+d*10.6), 0)], X, 12, 3)
    for k in (0, 1.1, 5.2, 9.3):
        line(gold, [(*(a+d*(k-.02)), 0), (*(a+d*k), .58, .42), (*(a+d*(k+.42)), .57, .41), (*(a+d*(k+.44)), 0)], X, 12, 1)
    line(gold, [(*(a+d*10.3), 0), (*(a+d*10.35), .22), (*(a+d*10.8), .2), (*(a+d*11.0), 0)], X, 9, 2)
    h = a-d*.2
    e1 = X
    e2 = d.cross(X).normalized()
    line(gold, [(*(h+(e1*cos(q)+e2*sin(q))*1.35), .15, .15) for q in (tau*i/22 for i in range(23))], d, 7, 1)      # ring of the basket
    for q0 in (.2, 1.5, 2.8, 4.1, 5.4):
        o = e1*cos(q0)+e2*sin(q0)
        line(gold, [(*(h+o*1.35), .13), (*(h-d*1.0+o*1.42), .12), (*(h-d*2.1+o*1.0), .11), (*(h-d*2.9+o*.35), .1), (*(h-d*3.0), 0)], X, 6, 3)
    line(black, [(*h, 0), (*(h-d*.1), .27), (*(h-d*2.8), .25), (*(h-d*2.9), 0)], X, 10, 2)
    egg(gold, h-d*3.25, (.46, .46, .5), n=14, r=9)
    line(black, [(3.7, -1.2, 12.1, 0), (4.2, -1.15, 12.0, .12, .3), (4.75, -.75, 11.5, .12, .3), (5.0, -.5, 11.1, 0)], Z, 8, 3)      # hanger from the belt


def build():
    sculpt.start()
    head(); hair(); clothing(); arms(); rapier()
    co = sculpt.mesh.coords
    for i in range(len(co)):
        co[i] = V(co[i])+V((0, 0, LIFT))
    legs(); boots()


def preview():
    source = inspect.getsource(om.preview)
    source = source[:source.index("    shot('Dorfalter'")]+"""
    shot('Vorne',34,16,45,(0,0,17.5),737,870)
    shot('Ruecken',145,19,45,(0,2,17.5),737,870)
    shot('Seite',-90,8,45,(0,2,17.5),737,870)
    shot('Links',80,10,45,(0,2,17.5),737,870)
    shot('Gesicht',18,8,17,(0,-1,28.2),900,760)
    shot('Frontal',0,4,17,(0,-1,28.2),900,760)
    shot('Profil',-90,4,20,(0,2,27.5),900,760)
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
