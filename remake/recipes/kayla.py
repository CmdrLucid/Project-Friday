"""Kayla, leader of the treasure thieves (entity type 105, sprite graphic $1F). Static Blender 5.2 game mesh.
Form after the official drawings the user gave on 2026-12-23 (local only: ~/Project-Friday-Test/figuren_vorlagen/kayla.png), COLOURS AFTER THE SPRITE: golden mane in broad waves down to the waist, the fringe swept to her left,
pale headband, blue eyes with long lashes, an even calm smile, beauty spot under her right mouth corner; gold choker, pale shawl from her left shoulder round her right upper arm, violet dress with white scrolls, pale sash, gold crescent with a red
stone, long front and back panel (white hem, white band), dark shorts under it (second drawing), grey boots with a turned down cuff and a heel, gold bands on upper arms and wrists, coiled whip in her right hand, left fist on her hip.
45 of 46 pixels of the sprite in height, as tall as Nigel x 1.09.  Build: blender -b --factory-startup -P kayla.py -- --preview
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

out = pk.base/'kayla'
file = out/'Kayla.glb'
HEIGHT = NIGEL_HEIGHT*1.09                                # to the top of her hair
LIFT = 8.3
HEAD = .70
sides = (-1, 1)
skin, warm, shade, deep = 'f6bd92', 'e58f6c', 'bf7650', '6a3420'
gold_hair, light_hair, dark_hair, brow = 'eda32a', 'fbca62', 'a9650f', '8a4a12'
violet, violet_dark, white = '4d2f9e', '301b6c', 'e9e7f2'
cloth, cloth_dark = 'bfc6da', '8790ab'
boot, boot_light, boot_dark = '80828e', 'c4c7d2', '3d3f4a'
gold, ruby, black, whip_, whip_dark = 'cf8420', 'cf2148', '1a1622', 'b9602c', '6a3114'

pk.skin, pk.warm, pk.shade, pk.deep, pk.hair = skin, warm, shade, deep, '2a1410'
# z, x, y, width, depth: narrow chin, round forehead
pk.SKULL = [(20.45, 0, -2.45, 0, 0), (20.55, 0, -2.45, .62, .62), (20.95, 0, -2.25, 1.35, 1.5), (21.7, 0, -1.7, 2.3, 2.5), (22.7, 0, -1.1, 3.2, 3.4), (23.8, 0, -.82, 3.78, 3.82), (25.2, 0, -.65, 4.1, 4.04),
            (26.8, 0, -.55, 4.24, 4.2), (27.7, 0, -.45, 4.26, 4.34), (28.8, 0, -.3, 4.18, 4.4), (29.8, 0, -.15, 3.92, 4.23), (30.7, 0, 0, 3.4, 3.73), (31.5, 0, .1, 2.55, 2.85), (32.1, 0, .15, 1.4, 1.6), (32.35, 0, .15, 0, 0)]


def relief(x, z):
    return (.13*exp(-((abs(x)-2.3)/1.0)**2-((z-24.1)/.8)**2) - .16*exp(-((abs(x)-1.85)/1.1)**2-((z-26.0)/.7)**2) + .10*exp(-(x/2.5)**2-((z-27.6)/.7)**2) + .10*exp(-(x/.8)**2-((z-21.3)/.45)**2))


pk.relief = relief
face = pk.face
# her eyes: Pockets' almond, opened wider and drawn up at the outer corner, blue, without the bags
src = Path(pk.__file__).read_text()
src = src[src.index('def eye(s):'):src.index('\n\n\nTIE')]
src = src[:src.index("    # heavy upper lid between eye and brow")]
for a, b in (('mid = 25.62+.22*u', 'mid = 25.45+.72*u'), ('.62*arch**.8', '.44*arch**.8'), ('.62*arch**.55', '.74*arch**.6'),
             ("('2c160d', .235, .03), ('5a2f14', .195, .045), ('130c10', .125, .06)", "('15245c', .25, .03), ('3f78d8', .205, .045), ('0b1026', .115, .06)"),
             ('[(0, 0), (.12, .09), (.35, .13), (.7, .15), (.95, .12), (1, 0)]', '[(0, 0), (.1, .10), (.35, .17), (.7, .22), (.95, .18), (1, 0)]')):
    assert a in src, a
    src = src.replace(a, b)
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
        egg(skin, (s*4.2, -.1, 25.0), (.75, .66, 1.3), (-.2, s*.15, 0), 14, 10)
        egg(warm, (s*4.5, -.5, 25.15), (.38, .22, .82), (-.2, s*.15, 0), 12, 8)
        pk.eye(s)
        # lashes that run out into a wing, a fold of the lid above them
        line('2a1410', [(*face(s*2.75, 26.38, .14), 0), (*face(s*3.1, 26.55, .16), .14, .11), (*face(s*3.5, 26.88, .14), .07, .06), (*face(s*3.72, 27.14, .1), 0)], Y, 8)
        line(shade, [(*face(s*1.0, 26.30, .02), 0), (*face(s*1.8, 26.86, .03), .045), (*face(s*2.7, 27.02, .03), .045), (*face(s*3.3, 26.95, .02), 0)], Y, 6)
        # soft high arches
        line(brow, [(*face(s*.72, 27.12, .06), 0), (*face(s*1.1, 27.30, .15), .15, .12), (*face(s*2.05, 27.86, .17), .16, .13), (*face(s*2.95, 28.06, .13), .11, .09), (*face(s*3.55, 27.80, .06), 0)], Z, 10, 3)
    # small nose: hardly any bridge, a fine tip that points a little up
    line(skin, [(*face(0, 26.2, -.3), 0), (*face(0, 25.6, -.12), .28, .28), (*face(0, 24.95, .18), .28, .36), (0, -5.10, 24.42, .33, .40), (0, -5.10, 24.12, .33, .30), (0, -4.80, 23.88, .22, .2), (*face(0, 23.7, -.1), 0)], X, 16, 3)
    for s in sides:
        egg(shade, (s*.24, -4.93, 23.92), (.09, .10, .04), (.3, 0, s*.3), 8, 5)
    # an even, calm smile (user 2026-12-23: the crooked mouth is the Duke's, not hers)
    m = [(-1.18, 22.92), (-.62, 22.70), (0, 22.64), (.62, 22.70), (1.18, 22.92)]
    line('b54a42', [(*face(-1.02, 22.88, .0), 0), (*face(-.45, 22.86, .08), .13, .10), (*face(0, 22.77, .10), .11, .10), (*face(.45, 22.86, .08), .13, .10), (*face(1.02, 22.88, .0), 0)], Z, 10, 3)
    line('c65f52', [(*face(-.80, 22.70, .0), 0), (*face(-.35, 22.46, .09), .15, .11), (*face(.35, 22.46, .09), .15, .11), (*face(.80, 22.70, .0), 0)], Z, 10, 3)
    line(deep, [(*face(x, z, .02 if i in (0, 4) else .13), 0 if i in (0, 4) else .045) for i, (x, z) in enumerate(m)], Y, 6, 3)
    egg('4a2214', face(-1.45, 22.25, .0), (.10, .06, .10), n=9, r=6)                       # beauty spot
    # headband: a flat cloth round the forehead, knotted under the hair
    sculpt.group = 'Hair'
    pts = []
    for i in range(41):
        t = tau*i/40
        z = 28.75+.35*cos(t)
        y, w, h = pk.ring(z)
        pts.append(((w+.16)*sin(t), y-(h+.16)*cos(t), z, .72, .17))
    line(cloth, pts, Z, 10, 1)
    for k in (-.3, .25):
        line(cloth_dark, [(*face(x, 28.95+k+.02*x, .34), 0 if abs(x) == 3.0 else .05) for x in (-3.0, -2, -1, 0, 1, 2, 3.0)], Y, 6)


def neck():
    sculpt.group = 'Neck'
    body(skin, [(18.9, 0, .4, 0, 0), (19.0, 0, .4, 1.75, 1.55), (20.0, 0, .2, 1.32, 1.3), (22.0, 0, .0, 1.3, 1.3), (22.1, 0, 0, 0, 0)], 20)
    body(gold, [(19.75, 0, .22, 0, 0), (19.76, 0, .22, 1.40, 1.38), (19.8, 0, .22, 1.62, 1.58), (20.0, 0, .2, 1.56, 1.52), (20.5, 0, .17, 1.55, 1.52), (20.7, 0, .15, 1.62, 1.58), (20.74, 0, .15, 1.40, 1.38), (20.75, 0, .15, 0, 0)], 40, lambda i, t, p, gain: (p, gain*(1+.55*max(0, cos(t+.6))**12)))


# ---- hair ---------------------------------------------------------------------------------------------------------------
C = V((0, -.4, 26.2))


def lock(points, r, tint, flat=.62, axis=Y, n=11, k=5, start=0.):
    """a broad wavy strand: thick in the middle, pointed at both ends"""
    m = len(points)
    pts = []
    for i, p in enumerate(points):
        u = i/(m-1)
        w = r*min(1, start+(1-start)*(u/.16)) if u < .16 else r*max(.12, 1-max(0, (u-.62)/.38)**1.8)
        pts.append((*p, w, w*flat) if 0 < i < m-1 else (*p, 0))
    line(tint, pts, axis, n, k)


def on(t, z, d):
    """beside the head at azimuth t (degrees, + = her left), below the jaw the mane hangs on from its widest place"""
    a = radians(t)
    y, w, h = pk.ring(max(z, 25.2))
    return V(((w+d)*sin(a), y-(h+d)*cos(a), z))


def part(q): return V((-.75+.35*q, -2.7+3.7*q, 32.15+.55*sin(pi*(.25+.6*q))))


def fall(t, q, out_, zend, r, tint, phase, wave=.9, flare=1.6, shine=False):
    """a long strand of the mane: from the parting over the skull, then down in broad waves that stand out more and more; its tip flips outwards"""
    p = [part(q)]
    s = 1 if t > 0 else -1
    d0, d1 = (part(q)-C).normalized(), (on(t, 27.0, 0)-C).normalized()
    ang = d0.angle(d1)
    for u in (.3, .62):
        p.append(pk.on_skull((d0*sin((1-u)*ang)+d1*sin(u*ang)).normalized(), out_*(.55+.6*u)+.45*sin(pi*u)))
    z, n = 26.8, max(4, round((26.8-zend)/2.3))
    for i in range(n+1):
        u = i/n
        fall_ = (z-zend)*u
        k = .25+.75*u
        d = out_+flare*u**1.15+wave*sin(phase+fall_*.72)*k
        tt = t+13*sin(phase*1.7+fall_*.58)*k+(s*128-t)*u**1.5*(abs(t) < 128)          # the side strands go behind the shoulders
        if i == n:
            p.append(on(tt+s*5, zend+.9, d+1.7))
        else:
            p.append(on(tt, z-fall_, d))
    sculpt.group = 'Mane'
    ax = V((cos(radians(t)), sin(radians(t)), 0))
    lock(p, r, tint, .62, ax, 11, 4, .25)
    if shine:                                             # the light streak of the drawing on its outer side
        c = V((0, 0, 0))
        q_ = [a+V((a.x, a.y+.5, 0)).normalized()*r*.40+V((0, 0, .1)) for a in p[1:max(5, int(len(p)*.62))]]
        lock(q_, r*.42, light_hair, .55, ax, 8, 4, .1)


def hair():
    sculpt.group = 'Hair'
    # cap under the strands
    rows = []
    for i in range(37):
        t = -180+10*i
        a = abs(t)
        rim = 29.7 if a < 50 else 29.7-(a-50)*.11 if a < 80 else 26.4-(a-80)*.06
        root = V((-.7, -1.2, 32.2))
        d0 = (root-C).normalized()
        d1 = (on(t, max(rim, 24.0), 0)-C).normalized()
        ang = max(.01, d0.angle(d1))
        row = []
        for j in range(15):
            u = j/14
            q = (d0*sin((1-u)*ang)+d1*sin(u*ang)).normalized()
            row.append(sculpt.vertex(pk.on_skull(q, .55*min(1, u*5+.6)*(1-.55*max(0, u-.8)/.2)), gold_hair, .9))
        rows.append(row)
    f = sculpt.mesh.faces
    for a, b in zip(rows, rows[1:]):
        for j in range(14):
            f.append((a[j], a[j+1], b[j+1], b[j]))
    # the mane: three layers
    for i, t in enumerate((-174, -150, -126, 174, 150, 126)):                            # lowest layer, dark: gives depth
        fall(t, .75, .45, 11.5+1.2*sin(i*2.1), 1.95, dark_hair, i*1.3, .6, .9)
    for i, (t, z) in enumerate(((-178, 9.0), (-152, 10.2), (-128, 9.6), (-108, 13.0), (158, 9.4), (134, 10.4), (112, 10.8), (92, 14.6))):
        fall(t, .95-.55*max(0, (165-abs(t))/75), 1.15, z, 1.95, gold_hair, i*2.2+.5, .95, 1.7, i % 2 == 0)
    for i, (t, z) in enumerate(((-166, 14.0), (-138, 13.0), (-112, 17.2), (170, 12.4), (144, 15.0), (118, 14.2), (88, 18.6))):
        fall(t, .9-.6*max(0, (165-abs(t))/80), 2.0, z, 1.55, gold_hair if i % 3 else light_hair, i*1.9+2, 1.15, 2.3, i % 3 != 0)
    sculpt.group = 'Hair'
    P = lambda *q: [V(p) for p in q]
    # her left side: the fringe sweeps over the temple in a wave and curls out beside the cheek
    lock(P((-.9, -3.0, 31.6), (.2, -4.7, 32.6), (2.2, -5.2, 32.3), (4.2, -4.5, 30.6), (5.6, -3.4, 28.4), (5.2, -3.1, 26.0), (4.5, -3.2, 24.0), (5.1, -3.3, 22.2), (6.6, -3.0, 21.6), (7.6, -2.6, 22.3)), 1.45, gold_hair, .62, V((.6, -.6, .5)), 12, 5, .3)
    lock(P((-.6, -2.5, 32.2), (1.2, -3.9, 33.6), (3.8, -3.6, 32.9), (6.0, -2.3, 30.8), (7.1, -1.5, 28.2), (6.4, -1.4, 25.8), (6.2, -1.4, 23.9), (7.3, -1.3, 22.6), (8.8, -1.1, 23.2)), 1.45, gold_hair, .62, V((.6, -.5, .6)), 12, 5, .3)
    lock(P((1.6, -4.4, 33.7), (4.0, -4.1, 32.9), (6.2, -2.9, 30.8), (7.3, -2.1, 28.3), (6.9, -2.0, 26.6)), .55, light_hair, .5, V((.6, -.5, .6)), 9, 5, .1)
    lock(P((-.8, -3.4, 31.4), (.5, -5.0, 31.2), (2.0, -5.5, 30.0), (3.2, -5.2, 28.6), (4.1, -4.7, 27.6)), .75, light_hair, .6, V((.5, -.7, .5)), 10, 5, .3)
    # forehead: thin wisps over the headband
    lock(P((-.9, -3.4, 31.4), (-.6, -4.95, 30.6), (-.2, -5.35, 29.2), (.25, -5.2, 27.9), (.9, -4.95, 27.1)), .55, gold_hair, .6, X, 9, 5, .3)
    lock(P((-1.1, -3.2, 31.5), (-1.7, -4.75, 30.7), (-1.9, -5.15, 29.3), (-1.75, -4.95, 28.1)), .50, gold_hair, .6, X, 9, 5, .3)
    # her right side: a full curl before the ear that turns in at the jaw, a wave that flies out
    lock(P((-1.0, -2.8, 31.7), (-2.6, -4.2, 32.3), (-4.5, -3.8, 30.8), (-5.3, -3.1, 28.6), (-4.9, -2.9, 26.4), (-4.5, -3.1, 24.4), (-4.4, -3.5, 22.8), (-3.6, -4.0, 22.0), (-2.9, -4.1, 22.7)), 1.18, gold_hair, .64, V((-.6, -.6, .5)), 12, 5, .3)
    lock(P((-4.6, -4.25, 28.6), (-5.0, -4.0, 27.0), (-4.75, -4.0, 25.2), (-4.7, -4.2, 23.7)), .34, light_hair, .5, V((-.6, -.6, .5)), 8, 5, .1)
    lock(P((-.9, -2.2, 32.3), (-2.4, -2.8, 33.5), (-4.8, -1.9, 32.5), (-6.4, -.7, 30.4), (-7.0, .2, 28.0), (-6.4, .9, 25.8), (-6.4, 1.3, 23.8), (-7.8, 1.5, 22.3), (-9.4, 1.4, 22.9)), 1.5, gold_hair, .62, V((-.6, -.3, .7)), 12, 5, .3)
    lock(P((-3.0, -3.0, 33.9), (-5.2, -2.1, 32.7), (-6.9, -1.0, 30.4), (-7.5, -.2, 28.0), (-7.0, .4, 26.4)), .58, light_hair, .5, V((-.6, -.3, .7)), 9, 5, .1)
    # crown: soft bulk
    for q, a, h_ in ((.35, -28, 1.35), (.55, 34, 1.4), (.75, 4, 1.3)):
        s = sin(radians(a))
        lock([part(q-.3)+V((0, 0, .1)), part(q)+V((1.4*s, -.4, .75*h_)), V((3.4*s, 1.6, 32.9)), V((4.2*s, 4.1, 30.9)), V((4.4*s, 5.2, 27.8)), V((4.2*s, 5.6, 24.4))], 1.7, gold_hair, .55, X, 12, 5, .3)


# ---- body ----------------------------------------------------------------------------------------------------------------
TORSO = [(10.2, 0, .5, 0, 0), (10.3, 0, .5, 3.25, 2.65), (11.2, 0, .5, 3.35, 2.7), (12.4, 0, .4, 2.9, 2.35), (13.6, 0, .3, 2.20, 1.88), (14.6, 0, .2, 2.38, 2.0), (15.8, 0, .1, 2.95, 2.4), (17.0, 0, .1, 3.25, 2.45),
         (18.2, 0, .2, 3.72, 2.05), (19.0, 0, .3, 3.30, 1.75), (19.6, 0, .35, 2.0, 1.5), (20.1, 0, .3, 1.35, 1.3), (20.15, 0, .3, 0, 0)]


def ring(z):
    for a, b in zip(TORSO[1:-1], TORSO[2:-1]):
        if a[0] <= z <= b[0]:
            return V(a[2:]).lerp(V(b[2:]), (z-a[0])/(b[0]-a[0]))
    return V(TORSO[1][2:]) if z < 12 else V(TORSO[-2][2:])


def chest(x, z): return .62*exp(-((abs(x)-1.3)/1.0)**2-((z-16.4)/1.05)**2)


def around(t, z, d=0.):
    y, w, h = ring(z)
    x = (w+d)*sin(t)
    return V((x, y-(h+d)*cos(t)-chest(x, z)*max(0, cos(t)), z))


def shell(c, t0, t1, z0, z1, d, n=28, m=8, gain=lambda u, v: 1, low=None, high=None):
    """cloth on the body between two azimuths; low / high = functions of the azimuth for a shaped edge"""
    grid = []
    for i in range(m+1):
        row = []
        for j in range(n+1):
            t = t0+(t1-t0)*j/n
            a, b = low(t) if low else z0, high(t) if high else z1
            row.append(around(t, a+(b-a)*i/m, d))
        grid.append(row)
    patch(c, grid, gain)


def ribbon(c, pts, r, n=6, k=3):
    line(c, [(*p, 0 if i in (0, len(pts)-1) else r) for i, p in enumerate(pts)], Y, n, k)


def scroll(cx, z, r, turn, start, sgn, d, width=.07):
    """a curl of the white embroidery on the bodice, laid on the body"""
    ribbon(white, [around((cx+r*(1-.72*q)*cos(start+sgn*turn*q))/2.9, z+r*(1-.72*q)*sin(start+sgn*turn*q), d) for q in (i/12 for i in range(13))], width, 6, 2)


def torso():
    sculpt.group = 'Body'
    dense = []
    for a, b in zip(TORSO, TORSO[1:]):
        for k in range(3 if a[3] and b[3] else 1):
            dense.append(tuple(V(a[:3]).lerp(V(b[:3]), k/3))+((a[3]+(b[3]-a[3])*k/3), a[4]+(b[4]-a[4])*k/3))
    dense.append(TORSO[-1])
    body(skin, dense, 56, lambda i, t, p, gain: (p-V((0, chest(p.x, p.z)*max(0, cos(t)), 0)), gain))
    for s in sides:                                       # collar bones
        line(shade, [(*around(s*.5, 18.45, .02), 0), (*around(s*.22, 18.35, .03), .06), (*around(s*.04, 18.2, .02), 0)], Y, 6)
    # black top under the dress, straps over the shoulders
    shell(black, -pi, pi, 13.4, 17.45, .07, 60, 10)
    for s in sides:
        line(black, [(*around(s*.42, 17.1, .1), 0), (*around(s*.42, 17.4, .10), .30, .10), (*around(s*.50, 18.4, .10), .26, .10), (*around(s*.75, 19.35, .10), .24, .10), (*around(s*2.3, 19.2, .10), .24, .10), (*around(s*2.6, 17.4, .10), .28, .10), (*around(s*2.6, 17.0, .1), 0)], X, 9, 4)
    # the dress: violet, with white scrolls
    edge = lambda t: 17.0+.22*cos(2*t)
    shell(violet, -pi, pi, 13.2, 17.2, .20, 64, 12, lambda u, v: .92+.12*u, high=edge)
    line(violet_dark, [(*around(tau*i/48-pi, edge(tau*i/48-pi), .20), .10, .10) for i in range(49)], Z, 7, 1)
    for cx, z, r, tu, st, sg in ((.55, 15.05, .55, 5.2, 0, 1), (-.45, 14.85, .5, 5.2, pi, -1), (1.55, 15.35, .5, 5.0, pi*.9, -1), (-1.35, 14.95, .38, 5.0, 0, 1), (.6, 16.05, .40, 4.6, -1.2, 1)):
        scroll(cx, z, r, tu, st, sg, .30)
    ribbon(white, [around(x/2.9, z, .30) for x, z in ((-1.9, 14.75), (-.8, 14.6), (.2, 14.65), (1.2, 14.85), (1.9, 15.4))], .07)
    # sash: slanting folds
    sculpt.group = 'Sash'
    rows = []
    for j in range(21):
        v = j/20
        row = []
        for i in range(73):
            a = tau*i/72-pi
            w = v*3.6+.55*sin(a+.6)+.12*sin(3*a)
            fold = abs(sin(pi*w))**.8
            e = sin(pi*v)**.45 if 0 < j < 20 else 0
            row.append(sculpt.vertex(around(a, 12.15+2.0*v+.22*sin(a+.4), .20+e*(.10+.24*fold)), cloth, .72+.30*fold))
        rows.append(row)
    f = sculpt.mesh.faces
    for a, b in zip(rows, rows[1:]):
        for i in range(72):
            f.append((a[i], a[i+1], b[i+1], b[i]))
    # hips of the dress down to where the slits begin
    sculpt.group = 'Skirt'
    shell(violet, -pi, pi, 10.6, 12.5, .30, 64, 7, lambda u, v: .95+.05*sin(v*40), low=lambda t: 10.4+1.0*exp(-((abs(t)-1.75)/.36)**2))
    # gold crescent with a red stone
    sculpt.group = 'Buckle'
    Q = [2*i/14-1 for i in range(15)]
    line(gold, [(*around(q*.60, 11.75-1.15*(1-q*q)+.12*q, .52), 0) if abs(q) == 1 else (*around(q*.60, 11.75-1.15*(1-q*q)+.12*q, .52), .16+.58*(1-q*q)**.8, .20) for q in Q], Z, 12, 2)
    line('fbe08e', [(*around(q*.52, 11.98-1.05*(1-q*q)+.12*q, .72), 0 if abs(q) == 1 else .07) for q in Q], Z, 6, 1)
    p = around(.03, 10.62, .72)
    egg(gold, p, (.62, .26, .70), n=16, r=10)
    egg(ruby, p-V((0, .16, 0)), (.44, .28, .50), n=16, r=10)
    egg('ffc4d2', p+V((-.14, -.42, .18)), (.10, .05, .12), n=8, r=5)


def shawl():
    """from her left shoulder across the breast, round the right upper arm and over the back again"""
    sculpt.group = 'Shawl'
    way = [((2.75, .1, 19.62), (.9, 0, -.25)), ((2.65, -1.4, 19.2), (.75, -.25, -.5)), ((2.05, -2.45, 18.4), (.55, -.25, -.75)), ((.5, -3.0, 17.75), (.25, -.15, -.95)), ((-1.9, -2.85, 17.35), (.0, -.12, -1)), ((-4.15, -1.8, 17.1), (-.1, -.1, -1)),
           ((-5.15, .15, 17.0), (-.12, 0, -1)), ((-4.3, 1.9, 17.2), (-.1, .1, -1)), ((-2.2, 2.65, 17.55), (0, .12, -1)), ((.2, 2.65, 18.05), (.2, .15, -.95)), ((1.75, 2.1, 18.75), (.5, .3, -.7)), ((2.5, 1.2, 19.3), (.75, .2, -.4))]
    # one cloth with folds that run along it, both sides
    m = len(way)
    loop = [(V(a), V(b).normalized()) for a, b in way]
    N, K = 6*m, 22
    def at(i):                                            # closed Catmull-Rom through the way
        i = i % N
        a, u = divmod(i, 6); u /= 6
        q = [loop[(a+k) % m] for k in (-1, 0, 1, 2)]
        f = lambda c: .5*(2*q[1][c]+u*(q[2][c]-q[0][c]+u*(2*q[0][c]-5*q[1][c]+4*q[2][c]-q[3][c]+u*(3*(q[1][c]-q[2][c])+q[3][c]-q[0][c]))))
        return f(0), f(1).normalized()
    outer, inner, tone = [], [], []
    for i in range(N+1):
        p, d = at(i)
        t = (at(i+1)[0]-at(i-1)[0]).normalized()
        n = t.cross(d).normalized()
        c = V((0 if abs(p.x) < 3.4 else p.x*.82, .25, p.z))
        if n.dot(p-c) < 0:
            n = -n
        a = tau*i/N
        wide = 2.15+.35*sin(a+2.6)
        ro, ri, rt = [], [], []
        for j in range(K+1):
            v = j/K
            edge = sin(pi*v)**.45 if 0 < j < K else 0
            w = v*3.4+.32*sin(2*a+.5)+.16*sin(5*a+v*2)
            fold = abs(sin(pi*w))**.8
            ro.append(p+d*wide*(v-.12)+n*(.10+edge*(.16+.26*fold)))
            ri.append(p+d*wide*(v-.12)+n*(.10-.10*edge))
            rt.append(.70+.32*fold)
        outer.append(ro); inner.append(ri); tone.append(rt)
    for g_, dim in ((outer, 1), (inner, .7)):
        rows = [[sculpt.vertex(q, cloth, tone[i][j]*dim) for j, q in enumerate(r_)] for i, r_ in enumerate(g_)]
        for a, b in zip(rows, rows[1:]):
            for j in range(K):
                f_ = (a[j], a[j+1], b[j+1], b[j])
                sculpt.mesh.faces.append(f_ if dim == 1 else f_[::-1])


# ---- legs in final heights --------------------------------------------------------------------------------------------------
def HIP(s): return V((1.62*s, .5, 18.4))
def KNEE(s): return V((1.98*s, .05+.2*s, 11.0))
def ANKLE(s): return V((2.30*s, .62+.45*s, 3.5))


def legs():
    for s in sides:
        h, k, a = HIP(s), KNEE(s), ANKLE(s)
        sculpt.group = 'Leg%d' % s
        line(skin, [(*(h+V((0, 0, .5))), 0), (*(h+V((0, 0, .2))), 1.6, 1.85), (*h.lerp(k, .25), 1.66, 1.86), (*h.lerp(k, .55), 1.42, 1.55), (*h.lerp(k, .85), 1.12, 1.2), (*k, 1.06, 1.16), (*k.lerp(a, .2), 1.02, 1.2), (*k.lerp(a, .4), .95, 1.12), (*k.lerp(a, .5), 0)], X, 22, 4)
        # dark shorts of the second drawing
        line(black, [(*(h+V((0, 0, .9))), 0), (*(h+V((0, 0, .75))), 1.72, 1.98), (*h.lerp(k, .15), 1.80, 2.0), (*h.lerp(k, .43), 1.62, 1.78), (*h.lerp(k, .47), 1.60, 1.76), (*h.lerp(k, .48), 1.4, 1.5), (*h.lerp(k, .46), 0)], X, 22, 3)
        # boots: shaft, turned down cuff, pointed foot on a heel
        sculpt.group = 'Boot%d' % s
        top = k.lerp(a, .13)
        line(boot, [(*top, 0), (*k.lerp(a, .15), 1.22, 1.36), (*k.lerp(a, .35), 1.20, 1.36), (*k.lerp(a, .6), 1.04, 1.16), (*k.lerp(a, .82), .92, 1.0), (*a, .95, 1.05), (*(a+V((0, -.15, -.7))), 1.0, 1.25), (*(a+V((0, -.3, -1.3))), .95, 1.35), (*(a+V((0, -.35, -1.7))), 0)], X, 22, 4)
        for q in (.70, .80, .90):
            c = k.lerp(a, q)
            line(boot_dark, [(c.x-.95, c.y+.2, c.z+.12, 0), (c.x-.5, c.y-.86, c.z-.02, .06), (c.x+.4, c.y-.9, c.z+.08, .07), (c.x+.98, c.y+.1, c.z-.1, 0)], Y, 6, 3)
        rows = []
        for i in range(8):                                # cuff with points front and back
            u = i/7
            row = []
            for j in range(33):
                t = tau*j/32
                low = .55+.30*cos(2*t)**2+.10*sin(5*t)
                r1 = 1.24+.42*sin(pi*min(1, u*1.05)*.62)
                row.append(sculpt.vertex(V((top.x+r1*sin(t), top.y-(r1+.14)*cos(t), top.z+.42*sin(pi*min(1, u*3)*.5)-(u*2.0*low if u > .15 else 0)+.1)), boot_light, 1-.10*u))
            rows.append(row)
        sculpt.mesh.surface(rows)
        x, y = a.x, a.y
        line(boot, [(x, y+1.35, 2.2, 0), (x, y+1.15, 2.25, .95, .85), (x, y-.2, 2.05, 1.06, 1.02), (x+.08*s, y-1.6, 1.52, 1.10, .92), (x+.14*s, y-3.0, 1.0, 1.18, .74), (x+.16*s, y-4.2, .80, .98, .60), (x+.14*s, y-5.0, .70, .55, .42), (x+.14*s, y-5.35, .62, 0)], X, 20, 4)
        line(boot_dark, [(x+.06*s, y-1.4, .85, 0), (x+.1*s, y-1.7, .62, .92, .22), (x+.14*s, y-3.0, .22, 1.16, .22), (x+.16*s, y-4.2, .20, .98, .20), (x+.14*s, y-5.1, .24, .5, .18), (x+.14*s, y-5.4, .3, 0)], X, 12, 3)
        line(boot_dark, [(x, y+1.05, 2.0, 0), (x, y+1.05, 1.9, .72, .74), (x, y+1.0, 1.0, .50, .55), (x, y+.95, .06, .46, .50), (x, y+.95, .0, 0)], X, 14, 2)


def panel(mid, half, top, bottom, front):
    """hanging cloth in front of or behind the legs, white hem all round, white band with embroidery"""
    sculpt.group = 'Panel_Front' if front else 'Panel_Back'
    sg = 1 if front else -1

    def at(u, v, d):                                      # u -1 .. 1 across, v 0 .. 1 downwards
        t = mid+half*u
        z = top+(bottom-top)*v
        w, h = 3.62+.25*v, 3.0+.25*v
        fold = (.16*sin(5.2*u+1.1)+.07*sin(11*u))*v**.8
        x, y = (w+d)*sin(t), (h+d)*cos(t)
        y = y*(1-.35*v)+(h+d)*(.35*v)*.93                 # straightens as it falls: less round than the hips
        return V((x, .5-sg*(y+fold+.25*v), z+(.18*sin(3*u+.6)*v)))

    def strip(c, u0, u1, v0, v1, n, m, d=.0):
        fr = [[at(u0+(u1-u0)*j/n, v0+(v1-v0)*i/m, d) for j in range(n+1)] for i in range(m+1)]
        bk = [[at(u0+(u1-u0)*j/n, v0+(v1-v0)*i/m, d-.16) for j in range(n+1)] for i in range(m+1)]
        light = lambda a, b: 1+.10*sin(5.2*(u0+(u1-u0)*b)+.4)*(v0+(v1-v0)*a)
        patch(c, fr, light)
        patch(c, [r[::-1] for r in bk], lambda a, b: .72)
        for e, f in ((fr[0], bk[0]), (fr[-1], bk[-1]), ([r[0] for r in fr], [r[0] for r in bk]), ([r[-1] for r in fr], [r[-1] for r in bk])):
            patch(c, [e, f])
    e = .10
    strip(violet, -1+e, 1-e, 0, .66, 14, 12)
    strip(white, -1+e, 1-e, .66, .76, 14, 2)
    strip(violet, -1+e, 1-e, .76, .95, 14, 4)
    strip(white, -1+e, 1-e, .95, 1, 14, 1)
    for a, b in ((-1, -1+e), (1-e, 1)):
        strip(white, a, b, 0, 1, 2, 18, .02)
    for v0, sgn in ((.625, 1), (.80, -1), (.915, 1)):     # embroidery: a wavy line with small curls
        ribbon(white, [at(-.72+1.44*i/16, v0+.006*sin(i*2.4)*sgn, .06) for i in range(17)], .06, 6, 2)
        for i in range(5):
            u = -.56+.28*i
            ribbon(white, [at(u+.07*cos(a), v0-sgn*.013+.012*sin(a), .06) for a in (tau*j/7 for j in range(7))], .055, 5, 2)


# ---- arms ----------------------------------------------------------------------------------------------------------------------
HANDS = {}
FIST_ON_HIP = True                                        # kayla_moves.py builds both arms hanging: a bent rest pose crumples the elbow when it is straightened
HIP_HAND = V((-.52, -.22, -.82)).normalized(), V((.10, -1, .1))
ARMS = {1: (V((3.55, .25, 18.35)), V((6.70, 1.55, 15.35)), V((4.95, .85, 12.05))), -1: (V((-3.55, .25, 18.35)), V((-5.25, .75, 14.25)), V((-5.85, -.95, 10.75)))}


def arms():
    for s in sides:
        sh, el, wr = ARMS[s]
        u, f = (el-sh).normalized(), (wr-el).normalized()
        if s > 0 and FIST_ON_HIP:
            knuck, thumb = HIP_HAND
        else:
            knuck, thumb = (f+V((-.10*s, 0, -.15))).normalized(), V((-.30*s, -1, .05))
        thumb = (thumb-knuck*thumb.dot(knuck)).normalized()
        check_arm('kayla %+d' % s, s, sh, el, wr, knuck, thumb, (0, -1, 0))
        palm = knuck.cross(thumb)
        if palm.x*s > 0:
            palm = -palm
        HANDS[s] = (knuck, thumb, palm)
        sculpt.group = 'Arm%d' % s
        first, start = len(sculpt.mesh.coords), len(sculpt.mesh.faces)
        line(skin, [(*(sh-u*.55+V((-s*1.3, 0, .05))), 0), (*(sh-u*.35+V((-s*.75, 0, .05))), .62), (*(sh-u*.05+V((-s*.18, 0, -.05))), .90), (*(sh+u*.55), .96), (*(sh+u*1.6), .84), (*(el-u*1.1), .74), (*el, .72), (*(el+f*1.1), .76), (*(el+f*2.2), .66), (*(wr-f*.5), .50), (*wr, .50), (*(wr+f*.1), 0)], thumb, 20, 4)
        line(skin, [(*(wr-f*.4), 0), (*(wr-f*.3), .50), (*wr, .54), (*(wr+knuck*.55), .78, .58), (*(wr+knuck*1.2), .92, .58), (*(wr+knuck*1.75), .86, .52), (*(wr+knuck*2.05), 0)], thumb, 18, 4)
        ball = wr+knuck*.8+thumb*.62+palm*.15
        line(skin, [(*(wr+knuck*.35+thumb*.25), 0), (*ball, .36), (*(ball+knuck*.6+thumb*.18+palm*.32), .33), (*(ball+knuck*1.1-thumb*.05+palm*.75), .28), (*(ball+knuck*1.35-thumb*.25+palm*.9), 0)], palm, 12, 3)
        om.fuse(first, start, cell=.085, rounds=4, triangles=2300)
        for j in range(4):
            o = wr+knuck*1.65+thumb*(.67-.445*j)
            c = 1+.07*j
            line(skin, [(*(o-knuck*.4), 0), (*(o+knuck*.05), .265), (*(o+knuck*.52+palm*.2*c), .26), (*(o+knuck*.66+palm*.70*c), .245), (*(o+knuck*.24+palm*1.05*c), .225), (*(o-knuck*.22+palm*.9*c), .19), (*(o-knuck*.42+palm*.72*c), 0)], thumb, 10, 3)
        # gold: band on the upper arm, round bracelet
        sculpt.group = 'Gold%d' % s

        def turned(prof, a, d, n=26):
            e1 = (thumb-d*thumb.dot(d)).normalized()
            e2 = d.cross(e1)
            rows = []
            for h_, r_ in prof:
                rows.append([sculpt.vertex(a+d*h_+(e1*cos(tau*j/n)+e2*sin(tau*j/n))*r_, gold, 1+.55*max(0, cos(tau*j/n-.9))**10+.25*max(0, cos(tau*j/n-2.6))**14) for j in range(n+1)])
            sculpt.mesh.surface(rows)
        L = (el-sh).length
        b0, h = sh+u*L*.44, L*.36
        turned([(-.02, .70), (0, 1.02), (.14, 1.08), (.26, 1.02), (.30, .95), (h-.30, .93), (h-.26, 1.0), (h-.14, 1.06), (h, 1.0), (h+.02, .68)], b0, u)
        turned([(-.02, .52), (0, .74), (.22, .98), (.55, 1.10), (.88, .98), (1.10, .74), (1.12, .50)], wr-f*1.12, f)


def whip():
    """coiled in her right hand: four loops, the plaited grip, the end hangs down"""
    sculpt.group = 'Grip'                                 # the handle stays in the fist, the loops (Whip) hang from it
    wr = ARMS[-1][2]
    kn, th, pa = HANDS[-1]
    g = wr+kn*1.55+pa*.5
    down = V((0, 0, -1))
    side = V((-.35, -.93, 0)).normalized()
    nor = V((-.93, .35, 0)).normalized()
    line(whip_dark, [(*(g-th*1.9), 0), (*(g-th*1.8), .30), (*(g+th*1.9), .30), (*(g+th*2.4), .38), (*(g+th*2.7), .30), (*(g+th*2.75), 0)], pa, 10, 3)
    e2 = th.cross(pa)
    for k in range(9):
        c = g+th*(-1.6+.42*k)
        line(whip_, [(*(c+(pa*cos(q)+e2*sin(q))*.31+th*.05*q), .06, .06) for q in (tau*i/9 for i in range(10))], th, 5, 1)
    sculpt.group = 'Whip'
    for k in range(4):
        a, b = 2.45+.20*k, 3.15+.22*((k*2) % 4)
        c = g+down*(b-.12)+nor*(.33*(k-1.5))
        line(whip_ if k % 2 else 'cf7a3e', [(*(c+side*a*sin(q)-down*b*cos(q)+nor*.12*sin(2*q+k)), .27, .27) for q in (tau*i/26 for i in range(27))], nor, 9, 1)
    e = g+down*5.6+side*1.0
    line(whip_, [(*(g+down*1.0+side*1.5), 0), (*(g+down*2.6+side*1.35), .20), (*e, .17), (*(e+down*1.9+side*.5), .13), (*(e+down*3.1-side*.3), .08), (*(e+down*3.7-side*.1), 0)], nor, 8, 4)


def build():
    sculpt.start()
    head()
    hair()
    co = sculpt.mesh.coords
    o = V((0, -.05, 20.4))
    for i in range(len(co)):
        co[i] = o+(V(co[i])-V((0, -.1, 20.55)))*HEAD+V((0, -.15, .15))
    neck()
    torso()
    shawl()
    arms()
    whip()
    for i in range(len(co)):
        co[i] = V(co[i])+V((0, 0, LIFT))
    legs()
    panel(.06, .92, 19.9, 5.6, True)
    panel(0, .95, 19.9, 6.1, False)


def stance():
    """weight on her left leg, hip out to that side, as drawn; only for the standing model"""
    way = ((0, 0), (3.5, 0), (11.0, .55), (19.0, 1.10), (22.5, .75), (27.0, .15), (30.0, .0), (60, .0))
    co = sculpt.mesh.coords
    for i in range(len(co)):
        z = co[i][2]
        for (a, u), (b, w) in zip(way, way[1:]):
            if z <= b or b == 60:
                k = max(0, min(1, (z-a)/(b-a)))
                k = k*k*(3-2*k)
                co[i] = V(co[i])+V((u+(w-u)*k, 0, 0))
                break


def preview():
    source = inspect.getsource(om.preview)
    source = source[:source.index("    shot('Dorfalter'")]+"""
    shot('Vorne',-20,10,42,(0,0,17),700,900)
    shot('Links',50,12,42,(0,0,17),700,900)
    shot('Ruecken',160,14,42,(0,0,17),700,900)
    shot('Seite',-90,8,42,(0,0,17),700,900)
    shot('Gesicht',-16,4,15.5,(0,-1,30.6),900,900)
    shot('Frontal',10,4,15.5,(0,-1,30.6),900,900)
    shot('Brust',-12,8,17,(0,-1,24.0),900,900)
    shot('Spiel',45,30,44,(0,0,17),700,900)
"""
    g = dict(om.__dict__, file=file, out=out)
    exec(source, g)
    g['preview']()


if __name__ == '__main__':
    out.mkdir(exist_ok=True, parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build()
    stance()
    k = HEIGHT/max(V(v).z for v in sculpt.mesh.coords)
    man = om.finish('Kayla', k)
    bpy.context.view_layer.objects.active = man
    n = {}
    for p in man.data.polygons:
        g = man.vertex_groups[man.data.vertices[p.vertices[0]].groups[0].group].name
        n[g] = n.get(g, 0)+len(p.vertices)-2
    z = [v.co.z for v in man.data.vertices]
    print('height %.2f, scale %.3f, lowest %.3f, triangles %d' % (max(z), k, min(z), sum(n.values())), n)
    bpy.ops.export_scene.gltf(filepath=str(file), export_format='GLB', use_selection=True, export_animations=False, export_vertex_color='NONE', export_image_format='AUTO')
    print(file, file.stat().st_size, 'bytes', flush=True)
    if '--preview' in sys.argv:
        preview()
