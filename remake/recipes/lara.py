"""Lara, the princess (entity type 118, sprite graphic $64): shapes, rig and clips.  Blender 5.2, factory startup.
FORM after the drawing in the game's manual (page 11, the user gave it on 2026-12-24; local only: ~/Project-Friday-Test/figuren_vorlagen/lara_handbuch.jpg), COLOURS after the sprite: short ruffled blue hair with a broad ochre band, one
tuft that flies out to her right, long elf ears; white puffed sleeves with a dark band, bodice with a wavy white neckline, blue wrist bands, open hands held a little away; white scarf round the hips, knotted on her left; the skirt covers her
right leg (white hem) and leaves the left one bare, behind it a long pleated white train; crumpled brown boots with round toes.
Made like recipes/kayla.py (its body and strands are used here): upper body in Kayla's heights, moved up by LIFT, legs and skirt in final heights.
Clips, 60 fps: Stand (240: weight on her left leg, breath, a look to the side, blink), Walk (Nigel's by lib/nigelwalk.py).  -- --preview = pictures.  Writes game/near/castle_folk/Lara.glb."""
import os
import sys
from math import sin, cos, pi, tau, radians, exp, atan2
from pathlib import Path
import bpy
from mathutils import Vector as V, Matrix as M
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1]/'lib')]
import kayla as kb
import old_man as om
import figurekit as fk
from figure_height import NIGEL_HEIGHT
from joints import check_arm
from rigkit import Rig, thin, along, step, pivot, T, rx, ry, rz, SIDES
from nigelwalk import joint
sculpt, pk, body, line, egg, patch, X, Y, Z = kb.sculpt, kb.pk, kb.body, kb.line, kb.egg, kb.patch, kb.X, kb.Y, kb.Z
lock, face = kb.lock, pk.face
sides = (-1, 1)
HEIGHT, HEAD, LIFT = NIGEL_HEIGHT*1.05, .715, 8.4
skin, warm, shade, deep = 'f0b47e', 'dd8d5c', 'b3703e', '6a3418'
hair_, hair_l, hair_d = '58a4f0', 'a6d3ff', '2a5ca6'
blue, blue_l, blue_d = '4f9ae8', '8fc6fb', '24508f'
white, white_d = 'eaeef8', 'aab4cc'
band_, band_d = 'eda64c', '9a5a1e'
boot, boot_l, boot_d = '8c4d1c', 'b9722f', '4a240c'

pk.skin, pk.warm, pk.shade, pk.deep = kb.skin, kb.warm, kb.shade, kb.deep = skin, warm, shade, deep
kb.gold_hair, kb.light_hair, kb.dark_hair = hair_, hair_l, hair_d
kb.TORSO = [(10.2, 0, .5, 0, 0), (10.3, 0, .5, 3.10, 2.60), (11.2, 0, .5, 3.18, 2.62), (12.4, 0, .4, 2.72, 2.28), (13.6, 0, .3, 2.12, 1.84), (14.6, 0, .2, 2.28, 1.94), (15.8, 0, .1, 2.74, 2.26), (17.0, 0, .1, 3.02, 2.30),
            (18.2, 0, .2, 3.40, 1.98), (19.0, 0, .3, 3.02, 1.70), (19.6, 0, .35, 1.9, 1.45), (20.1, 0, .3, 1.30, 1.26), (20.15, 0, .3, 0, 0)]
kb.chest = lambda x, z: .44*exp(-((abs(x)-1.2)/.95)**2-((z-16.3)/1.05)**2)
around, shell = kb.around, kb.shell

# her eyes: Kayla's, rounder and larger, the outer corner less drawn up
src = kb.src
for a, b in (('mid = 25.45+.72*u', 'mid = 25.34+.40*u'), ('.44*arch**.8', '.56*arch**.8'), ('.74*arch**.6', '1.02*arch**.6'), ("('15245c', .25, .03), ('3f78d8', .205, .045), ('0b1026', .115, .06)", "('142a5e', .29, .03), ('3a7ad6', .24, .045), ('0b1026', .13, .06)")):
    assert a in src, a
    src = src.replace(a, b)
exec(src, pk.__dict__)


def head():
    sculpt.group = 'Head'
    dense = []
    for a, b in zip(pk.SKULL, pk.SKULL[1:]):
        n = 1 if not a[3] or not b[3] else 3
        dense += [tuple(V(a[:3]).lerp(V(b[:3]), k/n))+tuple(V((*a[3:], 0)).lerp(V((*b[3:], 0)), k/n))[:2] for k in range(n)]
    dense.append(pk.SKULL[-1])

    def adjust(i, t, p, gain):
        p.y -= pk.relief(p.x, p.z)*max(0, cos(t))
        return p, gain
    body(skin, dense, 48, adjust)
    for s in sides:                                       # long ears, up and outwards, a little back
        line(skin, [(s*3.5, -.5, 24.5, 0), (s*4.2, -.55, 24.8, 1.0, .46), (s*5.4, -.25, 25.7, 1.05, .40), (s*7.2, .45, 27.1, .74, .28), (s*9.0, 1.15, 28.6, .40, .18), (s*10.6, 1.75, 30.0, 0)], Y, 16, 4)
        line(warm, [(s*4.4, -1.02, 24.9, 0), (s*5.5, -.72, 25.7, .60, .10), (s*7.1, .10, 27.0, .40, .09), (s*8.6, .75, 28.2, .16, .06), (s*9.4, 1.1, 28.9, 0)], Y, 9, 3)
        pk.eye(s)
        line('1c2440', [(*face(s*2.75, 26.22, .14), 0), (*face(s*3.1, 26.36, .16), .13, .10), (*face(s*3.45, 26.62, .14), .06, .05), (*face(s*3.62, 26.84, .1), 0)], Y, 8)
        line(shade, [(*face(s*1.0, 26.50, .02), 0), (*face(s*1.8, 27.02, .03), .035), (*face(s*2.7, 27.04, .03), .035), (*face(s*3.2, 26.82, .02), 0)], Y, 6)
        line(hair_d, [(*face(s*.86, 27.86, .06), 0), (*face(s*1.25, 28.02, .14), .11, .09), (*face(s*2.05, 28.22, .16), .12, .10), (*face(s*2.85, 28.08, .13), .08, .07), (*face(s*3.35, 27.74, .06), 0)], Z, 10, 3)
    line(skin, [(*face(0, 26.0, -.3), 0), (*face(0, 25.5, -.14), .26, .26), (*face(0, 24.95, .12), .26, .32), (0, -4.98, 24.45, .31, .36), (0, -4.98, 24.18, .31, .28), (0, -4.72, 23.95, .20, .2), (*face(0, 23.75, -.1), 0)], X, 16, 3)
    for s in sides: egg(shade, (s*.22, -4.83, 23.98), (.08, .09, .04), (.3, 0, s*.3), 8, 5)
    m = [(-.98, 22.98), (-.52, 22.74), (0, 22.67), (.52, 22.74), (.98, 22.98)]            # small, friendly
    line('c0604e', [(*face(-.84, 22.94, .0), 0), (*face(-.36, 22.88, .08), .10, .09), (*face(0, 22.80, .10), .09, .09), (*face(.36, 22.88, .08), .10, .09), (*face(.84, 22.94, .0), 0)], Z, 10, 3)
    line('d07a62', [(*face(-.66, 22.74, .0), 0), (*face(-.28, 22.53, .09), .13, .10), (*face(.28, 22.53, .09), .13, .10), (*face(.66, 22.74, .0), 0)], Z, 10, 3)
    line(deep, [(*face(x, z, .02 if i in (0, 4) else .13), 0 if i in (0, 4) else .042) for i, (x, z) in enumerate(m)], Y, 6, 3)


def hair():
    sculpt.group = 'Hair'
    rows = []
    for i in range(37):                                   # cap under the strands
        t = -180+10*i; a = abs(t)
        rim = 29.9 if a < 50 else 29.9-(a-50)*.12 if a < 80 else 26.2-(a-80)*.05
        root = V((.6, -1.4, 32.2)); d0 = (root-kb.C).normalized(); d1 = (kb.on(t, max(rim, 24.0), 0)-kb.C).normalized(); ang = max(.01, d0.angle(d1))
        rows.append([sculpt.vertex(pk.on_skull((d0*sin((1-u)*ang)+d1*sin(u*ang)).normalized(), .60*min(1, u*5+.6)*(1-.55*max(0, u-.8)/.2)), hair_, .88) for u in (j/14 for j in range(15))])
    for a, b in zip(rows, rows[1:]):
        for j in range(14): sculpt.mesh.faces.append((a[j], a[j+1], b[j+1], b[j]))
    # behind the band: two layers of straight strands down to the shoulders, their ends stand out in points
    for i, t in enumerate((-170, -142, -116, 170, 142, 116)): kb.fall(t, .8, .45, 19.6+.8*sin(i*2.1), 1.75, hair_d, i*1.3, .15, .5)
    for i, (t, z) in enumerate(((-178, 18.6), (-154, 19.2), (-130, 18.8), (-108, 19.8), (158, 18.8), (134, 19.4), (110, 19.4))): kb.fall(t, .85-.4*max(0, (165-abs(t))/75), 1.05, z, 1.75, hair_, i*2.2+.5, .18, 1.0, i % 2 == 0)
    for i, (t, z) in enumerate(((-166, 21.6), (-140, 20.8), (-116, 22.2), (172, 20.6), (146, 22.0), (120, 21.2))): kb.fall(t, .8-.45*max(0, (165-abs(t))/80), 1.75, z, 1.35, hair_ if i % 3 else hair_l, i*1.9+2, .22, 1.5, i % 3 != 0)
    sculpt.group = 'Hair'
    P = lambda *q: [V(p) for p in q]
    # before the band: everything falls from a parting over her left eye
    lock(P((.9, -2.4, 32.5), (-.9, -4.4, 32.9), (-3.0, -4.9, 31.7), (-4.7, -4.2, 29.6), (-5.4, -3.3, 27.2), (-5.1, -3.0, 24.8), (-4.8, -3.0, 22.6), (-5.0, -3.1, 20.4), (-5.6, -3.2, 18.8)), 1.35, hair_, .62, V((-.6, -.6, .5)), 12, 5, .3)
    lock(P((.7, -2.0, 33.0), (-1.4, -3.4, 34.0), (-3.8, -3.7, 33.5), (-6.0, -3.3, 32.0), (-7.6, -3.0, 31.0), (-9.4, -2.9, 31.3)), 1.45, hair_, .60, V((-.3, -.4, .9)), 12, 5, .3)       # the tuft that flies out
    lock(P((-.6, -3.0, 34.2), (-3.0, -3.9, 34.1), (-5.2, -3.6, 32.8), (-7.0, -3.3, 31.6)), .55, hair_l, .5, V((-.3, -.4, .9)), 9, 5, .1)
    lock(P((.6, -2.2, 32.8), (-1.6, -4.1, 33.0), (-4.2, -3.6, 31.6), (-6.2, -2.4, 29.6), (-6.6, -1.8, 27.4), (-6.2, -1.7, 25.2), (-6.9, -1.7, 23.6), (-7.9, -1.8, 23.3)), 1.2, hair_, .62, V((-.6, -.4, .6)), 12, 5, .3)
    lock(P((1.0, -3.0, 32.2), (-.4, -5.0, 31.6), (-1.6, -5.6, 30.0), (-2.3, -5.4, 28.2), (-2.9, -4.9, 26.6)), .98, hair_, .58, V((-.5, -.7, .4)), 11, 5, .3)
    lock(P((1.1, -3.2, 32.0), (.4, -5.1, 31.2), (-.1, -5.7, 29.6), (-.5, -5.6, 28.1), (-1.0, -5.2, 26.9)), .85, hair_, .58, X, 11, 5, .3)
    lock(P((1.2, -3.2, 32.0), (1.5, -5.0, 31.2), (1.5, -5.6, 29.7), (1.2, -5.5, 28.3), (.6, -5.2, 27.3)), .80, hair_l, .55, X, 11, 5, .3)
    lock(P((1.3, -3.1, 32.1), (2.5, -4.8, 31.4), (3.2, -5.2, 29.8), (3.1, -5.0, 28.2), (2.6, -4.8, 27.0)), .90, hair_, .58, V((.5, -.7, .4)), 11, 5, .3)
    lock(P((1.4, -2.7, 32.4), (3.4, -4.1, 31.9), (4.8, -3.8, 29.9), (5.1, -3.3, 27.4), (4.7, -3.1, 25.0), (4.6, -3.1, 22.8), (4.9, -3.1, 20.6), (5.6, -3.1, 19.2)), 1.12, hair_, .62, V((.6, -.6, .5)), 12, 5, .3)
    lock(P((3.6, -4.55, 31.6), (4.9, -4.1, 29.8), (5.35, -3.7, 27.6), (5.0, -3.5, 25.6)), .36, hair_l, .5, V((.6, -.6, .5)), 8, 5, .1)
    lock(P((-3.6, -5.2, 31.6), (-5.1, -4.6, 29.6), (-5.75, -3.8, 27.4), (-5.5, -3.5, 25.4)), .42, hair_l, .5, V((-.6, -.6, .5)), 8, 5, .1)
    band()


def band():
    """broad band over the hair from ear to ear (user 2026-12-24: 'der Haarreifen sitzt noch komplett falsch', it was a ring round the forehead): laid on the hair that is really there, in the gap behind the front strands"""
    from mathutils.bvhtree import BVHTree
    me = sculpt.mesh; tree = BVHTree.FromPolygons([V(c) for c in me.coords], [f for f in me.faces if me.weights[f[0]] in ('Hair', 'Mane')]); C = kb.C; N = 48; dirs, far = [], []
    for i in range(N+1):
        a = radians(-100+200*i/N); d = V((sin(a), .20-.16*cos(a), cos(a))).normalized(); r = []
        for w in (-.8, -.4, 0, .4, .8):
            hit = tree.ray_cast(C+d*14+Y*w, -d)
            if hit[0]: r.append(14-hit[3])
        dirs.append(d); far.append(sorted(r)[-2] if len(r) > 1 else 5.6)
    far = [max(far[max(0, i-1):i+2]) for i in range(N+1)]                  # over the strands, not down into every gap
    for _ in range(5): far = [(far[max(0, i-1)]+2*far[i]+far[min(N, i+1)])/4 for i in range(N+1)]
    end = lambda i: min(1, min(i, N-i)/5)                                   # its ends run in behind the ears
    P = [C+d*(r+.06-1.3*(1-end(i))**2) for i, (d, r) in enumerate(zip(dirs, far))]
    for c, w, h, up in ((band_d, 1.36, .24, 0), (band_, 1.12, .27, .07), ('ffd99c', .18, .10, .30)):
        line(c, [(*(p+d*up-Y*(.42 if w < .3 else 0)), 0 if i in (0, N) else w*(.55+.45*end(i)), 0 if i in (0, N) else h) for i, (p, d) in enumerate(zip(P, dirs))], Y, 14, 1)


def neck():
    sculpt.group = 'Neck'
    body(skin, [(18.5, 0, .4, 0, 0), (18.6, 0, .4, 2.35, 1.62), (19.05, 0, .38, 1.78, 1.50), (19.6, 0, .3, 1.38, 1.32), (20.2, 0, .2, 1.22, 1.22), (22.0, 0, .0, 1.2, 1.2), (22.1, 0, 0, 0, 0)], 20)


EDGE = lambda t: 17.75+.75*abs(sin(t))**1.6              # neckline: dips in front and behind, rises to the sleeves


def torso():
    sculpt.group = 'Body'
    dense = []
    for a, b in zip(kb.TORSO, kb.TORSO[1:]):
        for k in range(3 if a[3] and b[3] else 1): dense.append(tuple(V(a[:3]).lerp(V(b[:3]), k/3))+((a[3]+(b[3]-a[3])*k/3), a[4]+(b[4]-a[4])*k/3))
    dense.append(kb.TORSO[-1])
    body(skin, dense, 56, lambda i, t, p, gain: (p-V((0, kb.chest(p.x, p.z)*max(0, cos(t)), 0)), gain))
    shell(blue, -pi, pi, 12.4, 18, .18, 72, 16, lambda u, v: .92+.08*u+.03*sin(v*44+u*4)*(1-u), high=EDGE)
    frill = lambda t, d: around(t, EDGE(t)+.10*sin(11*t), d+.05*cos(11*t))
    line(white, [(*frill(tau*i/132-pi, .24), .30, .20) for i in range(133)], Z, 8, 1)     # wavy white neckline
    line(blue_d, [(*around(tau*i/48-pi, 13.35, .22), .13, .10) for i in range(49)], Z, 7, 1)


def HIP(s): return V((1.55*s, .5, 18.0))
def KNEE(s): return V((1.86*s, .10+.18*s, 10.7))
def ANKLE(s): return V((2.15*s, .55+.40*s, 3.0))


def legs():
    for s in sides:
        h, k, a = HIP(s), KNEE(s), ANKLE(s)
        sculpt.group = 'Leg%d' % s
        line(skin, [(*(h+V((0, 0, .5))), 0), (*(h+V((0, 0, .2))), 1.5, 1.75), (*h.lerp(k, .25), 1.55, 1.75), (*h.lerp(k, .55), 1.32, 1.46), (*h.lerp(k, .85), 1.06, 1.14), (*k, 1.0, 1.1), (*k.lerp(a, .2), .97, 1.14), (*k.lerp(a, .5), .88, 1.02), (*k.lerp(a, .72), .74, .84), (*k.lerp(a, .74), 0)], X, 22, 4)
        line(blue_d, [(*(h+V((0, 0, .9))), 0), (*(h+V((0, 0, .75))), 1.62, 1.88), (*h.lerp(k, .10), 1.68, 1.88), (*h.lerp(k, .22), 1.66, 1.86), (*h.lerp(k, .24), 1.62, 1.82), (*h.lerp(k, .25), 1.4, 1.5), (*h.lerp(k, .23), 0)], X, 22, 3)       # short dark trousers under the skirt
        # crumpled boots: a wide opening, three soft folds, a round heavy toe
        sculpt.group = 'Boot%d' % s
        c = lambda z: V((k.lerp(a, (k.z-z)/(k.z-a.z)).x, k.lerp(a, (k.z-z)/(k.z-a.z)).y, z))
        n = 36; prof = [(6.25, 1.05, .45), (7.05, 1.18, .5), (7.35, 1.42, .75), (7.25, 1.66, 1), (6.75, 1.72, .96), (6.25, 1.50, .62), (5.95, 1.62, .92), (5.45, 1.74, 1), (5.0, 1.46, .60), (4.72, 1.52, .9), (4.2, 1.60, 1), (3.75, 1.36, .62), (3.4, 1.42, .95), (2.7, 1.42, 1), (1.6, 1.38, .95), (.6, 1.30, .8)]
        rows = []
        for i, (z, r, g) in enumerate(prof):
            row = []
            for j in range(n):
                t = tau*j/n; q = c(z); w = .16*sin(t*2+i*1.7+s)+.07*sin(3*t+i*2.3)
                row.append(sculpt.vertex(V((q.x+(r+.05*sin(3*t+i))*sin(t), q.y-(r*1.10+.05*sin(3*t+i))*cos(t), z+(w if 1 < i < 12 else 0))), boot if g > .5 else boot_d, max(g, .6)))
            rows.append(row)
        rows.insert(0, [sculpt.vertex(c(6.2), boot_d, .5)]); rows.append([sculpt.vertex(c(.6), boot, .8)])
        sculpt.mesh.surface(rows)
        x, y = a.x, a.y
        line(boot, [(x, y+1.55, 1.4, 0), (x, y+1.35, 1.35, 1.10, 1.05), (x, y+.1, 1.45, 1.40, 1.25), (x+.10*s, y-1.5, 1.50, 1.52, 1.24), (x+.20*s, y-3.0, 1.52, 1.72, 1.36), (x+.26*s, y-4.2, 1.48, 1.66, 1.30), (x+.28*s, y-5.2, 1.36, 1.10, .92), (x+.28*s, y-5.7, 1.25, 0)], X, 24, 4)
        line(boot_d, [(x, y+1.75, .30, 0), (x, y+1.5, .24, 1.08, .24), (x+.05*s, y-.4, .24, 1.28, .24), (x+.18*s, y-2.9, .24, 1.68, .24), (x+.26*s, y-4.3, .24, 1.64, .24), (x+.28*s, y-5.4, .26, 1.0, .22), (x+.28*s, y-5.85, .30, 0)], X, 14, 3)
        line(boot_l, [(x-.9, y-3.0, 2.55, 0), (x-.3+.2*s, y-3.5, 2.86, .10), (x+.5+.2*s, y-3.5, 2.78, .10), (x+1.2, y-3.0, 2.35, 0)], Y, 6, 3)


# ---- skirt, train, scarf (final heights); t = azimuth, 0 in front, + to her left -------------------------------------------------------------------------------------------------
TOP = 20.3
def cloth(c, at, n, m, thick=.14, gain=lambda u, v: 1, dim=.7, v0=0., v1=1.):
    """a piece of cloth with both sides and closed edges: at(u, v, d), u and v 0 .. 1"""
    fr = [[at(j/n, v0+(v1-v0)*i/m, 0) for j in range(n+1)] for i in range(m+1)]; bk = [[at(j/n, v0+(v1-v0)*i/m, -thick) for j in range(n+1)] for i in range(m+1)]
    patch(c, fr, lambda a, b: gain(b, v0+(v1-v0)*a)); patch(c, [r[::-1] for r in bk], lambda a, b: dim)
    for e, f in ((fr[0], bk[0]), (fr[-1], bk[-1]), ([r[0] for r in fr], [r[0] for r in bk]), ([r[-1] for r in fr], [r[-1] for r in bk])): patch(c, [e, f])


def skirt_at(u, v, d):                                    # blue: from her left thigh over the front and the right side to the back
    t = .34-2.46*u; z = TOP+(5.0-TOP)*v; f = (.10+.12*sin(pi*u))*v**.7*sin(9*t+.6)+.05*sin(19*t)*v
    w, h = 3.55+1.25*v**.7+f+d, 2.98+1.30*v**.7+f+d
    return V((w*sin(t)-.75*v*max(0, -sin(t)), .5-h*cos(t), z+.15*sin(5*t)*v))      # wider on the right: the leg under it stands out


def train_at(u, v, d):                                    # white, pleated: from her left side round the back; its end lies behind her on the ground
    t = 1.28+2.95*u; z = TOP+(.42-TOP)*v; k = v**1.25; b = sin(pi*u)**.6; f = (.10+.30*v)*sin(17*t)
    w, h = 3.80+1.15*v**.7+1.0*k*k+f+d, 3.20+1.20*v**.7+.6*k*k+f+d
    return V((w*sin(t)+2.3*k*k*(1-u), .5-h*cos(t)+3.0*b*v**3, z+(1.3*(1-b)*v)))


def scarf():
    sculpt.group = 'Sash'
    low = lambda t: 19.75-3.9*step(-1.3, .75, t)*(1-step(.95, 2.3, t))
    rows, back = [], []
    for j in range(25):
        v = j/24; row, r2 = [], []
        for i in range(97):
            t = tau*i/96-pi; hi = 21.75+.15*sin(t); z = hi+(low(t)-hi)*v; q = max(0, TOP-z)/15.3
            w, h = (3.55+1.25*q**.7, 2.98+1.30*q**.7) if z < TOP else [q+.22 for q in kb.ring(z-LIFT)[1:]]
            fold = abs(sin(pi*(v*3.4+.45*sin(t+.5)+.10*sin(3*t))))**.8; e = sin(pi*v)**.4 if 0 < j < 24 else 0
            d = .16+e*(.10+.26*fold); row.append(sculpt.vertex(V(((w+d)*sin(t), .5-(h+d)*cos(t), z)), white, .66+.36*fold)); r2.append(sculpt.vertex(V(((w+.02)*sin(t), .5-(h+.02)*cos(t), z)), white, .6))
        rows.append(row); back.append(r2)
    for g, o in ((rows, 1), (back, -1)):
        for a, b in zip(g, g[1:]):
            for i in range(96):
                f = (a[i], b[i], b[i+1], a[i+1]); sculpt.mesh.faces.append(f if o > 0 else f[::-1])
    # knot on her left hip, two loops, two ends
    P = lambda t, z, d: V(((3.7+d)*sin(t), .5-(3.1+d)*cos(t), z)); k = P(.98, 20.5, .85)
    egg(white, k, (.72, .62, .70), (0, .3, -.9), 16, 10)
    for s, a in ((-1, .3), (1, -.2)): line(white, [(*k, 0), (*(k+V((s*.55, -.45*(s < 0), .45))), .34, .22), (*(k+V((s*1.35, -.5*(s < 0)+.35*(s > 0), .55+a))), .56, .26), (*(k+V((s*1.75, -.3*(s < 0)+.6*(s > 0), .05+a))), .44, .24), (*(k+V((s*1.0, -.1, -.25))), .30, .2), (*k, 0)], Y, 11, 4)
    for t, L, a in ((.82, 5.2, -.35), (1.14, 6.6, .45)):
        line(white, [(*k, 0), (*(P(t, 19.3, .9)), .42, .16), (*(P(t+a*.1, 17.6, .95)), .58, .15), (*(P(t+a*.2, 20.5-L*.8, 1.05)), .70, .15), (*(P(t+a*.3, 20.5-L, 1.1)), .78, .13), (*(P(t+a*.3, 20.4-L, 1.1)), 0)], V((cos(t), sin(t), 0)), 12, 4)


def skirt():
    sculpt.group = 'Front'
    light = lambda u, v: .93+.09*sin(9*(.34-2.46*u)+.6)*v**.6
    cloth(blue, skirt_at, 40, 18, gain=light, v1=.925); cloth(white, skirt_at, 40, 2, .17, light, v0=.925)
    sculpt.group = 'Train'
    cloth(white, train_at, 96, 22, .12, lambda u, v: .82+.18*sin(17*(1.28+2.95*u)), .88)


# ---- arms --------------------------------------------------------------------------------------------------------------------------------------------------------------------------
HANDS = {}
ARMS = {1: (V((3.20, .25, 18.15)), V((4.72, .75, 14.55)), V((5.55, -.35, 11.35)))}
ARMS[-1] = tuple(V((-q.x, q.y, q.z)) for q in ARMS[1])


def arms():
    for s in sides:
        sh, el, wr = ARMS[s]; u, f = (el-sh).normalized(), (wr-el).normalized()
        knuck = V((s*.66, -.30, -.70)).normalized(); thumb = V((-s*.18, -1, .12)); thumb = (thumb-knuck*thumb.dot(knuck)).normalized()      # the open hands are held away, as drawn
        check_arm('lara %+d' % s, s, sh, el, wr, knuck, thumb, (0, -1, 0)); HANDS[s] = (knuck, thumb); palm = knuck.cross(thumb); palm = -palm if palm.z > 0 else palm
        sculpt.group = 'Arm%d' % s; first, start = len(sculpt.mesh.coords), len(sculpt.mesh.faces)
        line(skin, [(*(sh-u*.5+V((-s*1.2, 0, .05))), 0), (*(sh-u*.3+V((-s*.7, 0, .05))), .58), (*(sh-u*.05+V((-s*.15, 0, -.05))), .84), (*(sh+u*.55), .88), (*(sh+u*1.6), .78), (*(el-u*1.1), .69), (*el, .67), (*(el+f*1.1), .70), (*(el+f*2.2), .61), (*(wr-f*.5), .47), (*wr, .47), (*(wr+f*.1), 0)], thumb, 20, 4)
        line(skin, [(*(wr-f*.45), 0), (*(wr-f*.3), .46), (*wr, .50, .46), (*(wr+knuck*.55), .74, .42), (*(wr+knuck*1.25), .88, .40), (*(wr+knuck*1.75), .82, .34), (*(wr+knuck*2.0), 0)], thumb, 18, 4)
        b = wr+knuck*.55+thumb*.45
        line(skin, [(*(wr+knuck*.2+thumb*.15), 0), (*b, .33), (*(b+knuck*.45+thumb*.55+palm*.08), .29), (*(b+knuck*.95+thumb*.90+palm*.12), .25), (*(b+knuck*1.35+thumb*1.02+palm*.12), .17), (*(b+knuck*1.5+thumb*1.04+palm*.12), 0)], palm, 12, 3)
        om.fuse(first, start, cell=.08, rounds=4, triangles=2300)
        for j, L in enumerate((1.55, 1.85, 1.75, 1.35)):
            o = wr+knuck*1.62+thumb*(.62-.42*j); d = (knuck+thumb*(.20-.14*j)).normalized()
            line(skin, [(*(o-knuck*.4), 0), (*(o+d*.05), .245), (*(o+d*L*.5+palm*.02), .225), (*(o+d*L*.85+palm*.10), .185), (*(o+d*L+palm*.17), .10), (*(o+d*(L+.10)+palm*.2), 0)], thumb, 10, 3)
        fk.turned(blue_d, wr-f*1.42, f, [(0, .5), (.0, .74), (.10, .82), (.22, .80), (.23, .6)], 24, up=thumb)       # wrist band
        fk.turned(blue_l, wr-f*1.25, f, [(0, .5), (.0, .78), (.18, .90), (.70, .88), (.92, .74), (.93, .5)], 28, up=thumb)
        # puffed sleeve: gathered at the neckline and in a dark band round the arm
        sculpt.group = 'Sleeve%d' % s
        a_, b_ = sh+V((-s*.75, 0, .75)), sh+u*2.35; d = (b_-a_).normalized(); e1 = (Y-d*d.y).normalized(); e2 = d.cross(e1); rows = []
        for i, (q, r) in enumerate(((-.02, 0), (0, .95), (.10, 1.62), (.24, 2.16), (.42, 2.38), (.60, 2.30), (.76, 1.96), (.90, 1.42), (.98, 1.04), (1.02, .90), (1.0, .70), (.97, 0))):
            p = a_.lerp(b_, q)+V((s*.55, 0, .22))*sin(pi*min(1, max(0, q))); g = abs(sin(pi*min(1, max(0, q))))
            rows.append([sculpt.vertex(p, white, .8)] if not r else [sculpt.vertex(p+(e1*cos(x_)+e2*sin(x_))*(r+(.03+.10*(1-g))*cos(11*x_)), white, .84+.14*cos(11*x_)*(1.1-g)+.06*g) for x_ in (tau*j/66 for j in range(66))])
        sculpt.mesh.surface(rows)
        fk.turned(blue_d, sh+u*2.22, u, [(0, .6), (0, .94), (.10, 1.03), (.34, 1.03), (.44, .94), (.45, .6)], 26, up=Y)


def build():
    sculpt.start(); head(); hair(); co = sculpt.mesh.coords; o = V((0, -.05, 20.4))
    for i in range(len(co)): co[i] = o+(V(co[i])-V((0, -.1, 20.55)))*HEAD+V((0, -.15, .10))
    neck(); torso(); arms()
    for i in range(len(co)): co[i] = V(co[i])+V((0, 0, LIFT))
    legs(); skirt(); scarf()


# ---- rig ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------
PT, PM = 19.6, 11.5                                       # joints of skirt and train
FRONT, BACK = [V((0, -2.9, z)) for z in (PT, PM, 5.0)], [V((0, 3.6, z)) for z in (PT, PM, 2.0)]


def rig(ob, k):
    P = lambda x, y, z: V((x, y, z+LIFT))*k
    rest = dict(legs={n: tuple(q(s)*k for q in (HIP, KNEE, ANKLE)) for n, s in SIDES.items()}, arm={n: [P(*q) for q in ARMS[s]] for n, s in SIDES.items()}, hands={n: HANDS[s] for n, s in SIDES.items()}); hipc, waist, neck_ = P(0, .5, 10.4), P(0, .3, 13.2), P(0, .15, 20.2)

    def skin_(g, p):
        z = p.z/k; b = z-LIFT
        if g == 'Lids': return {'Lids': 1}
        if g in ('Head', 'Hair'): return {'Head': 1}
        if g == 'Mane': a = 1-step(-.8, 3.4, (p.z-neck_.z)/k); return {'Head': 1-a, 'Mane': a}
        if g == 'Neck': w = step(19.6, 21.2, b); return {'Chest': 1-w, 'Head': w}
        if g in ('Body', 'Shirt'): w = step(11.8, 15.4, b); return {'Chest': w, 'Hips': 1-w}
        if g == 'Sash':
            w = step(13.0, 15.0, b); a = .8*(1-step(15.6, 19.2, z)); return {'Hips': (1-w)*(1-a), 'Chest': w, 'Front1': a}
        if g in ('Front', 'Train'):
            t = atan2(p.x, -(p.y-.5*k)); f = .5+.5*cos(t) if g == 'Front' else 0; f = step(.15, .85, f)            # the part of the blue cloth behind her goes with the train
            a = 1-step(PT-2.0, PT+.3, z); c = 1-step(PM-4.5, PM+4.5, z); return {'Hips': 1-a, 'Front1': a*(1-c)*f, 'Front2': a*c*f, 'Back1': a*(1-c)*(1-f), 'Back2': a*c*(1-f)}
        n = '.R' if g.endswith('-1') else '.L'
        if g.startswith('Boot'): w = step(2.4, 4.0, z); return {'Foot'+n: 1-w, 'Shin'+n: w}
        if g.startswith('Leg'): h = step(16.4, 18.4, z); q = 1-step(9.5, 11.9, z); return {'Hips': h, 'Thigh'+n: (1-h)*(1-q), 'Shin'+n: (1-h)*q}
        S, E, W = rest['arm'][n]; sh = step(-.18, .16, along(p, S, E))
        if g.startswith('Sleeve'): return {'Chest': 1-.92*step(-.25, .42, along(p, S, E)), 'Upper'+n: .92*step(-.25, .42, along(p, S, E))}
        fore = step(-.24, .26, along(p, E, W)) if along(p, S, E) > .6 else 0; hand = step(.86, 1.06, along(p, E, W)) if fore > .5 else 0
        return {'Chest': 1-sh, 'Upper'+n: sh*(1-fore), 'Fore'+n: sh*fore*(1-hand), 'Hand'+n: sh*fore*hand}
    K = lambda q: q*k
    ex = [('Lids', neck_+V((0, -3, 4))*k, neck_+V((0, -4, 4))*k, 'Head'), ('Mane', neck_+V((0, 2.4, 2.6))*k, neck_+V((0, 3.2, -2))*k, 'Head'), ('Front1', K(FRONT[0]), K(FRONT[1]), 'Hips'), ('Front2', K(FRONT[1]), K(FRONT[2]), 'Front1'), ('Back1', K(BACK[0]), K(BACK[1]), 'Hips'), ('Back2', K(BACK[1]), K(BACK[2]), 'Back1')]
    r = Rig('Lara', ob, rest, hipc, waist, neck_, skin_, ex, None, 'Boot%d'); r.k = k; r.mane = ex[1][1]
    r.nigel(pk.base/'game/near/nigel_study/charm01/Nigel.glb'); r.L0 = {n: rest['arm'][n][2]-rest['arm'][n][0] for n in SIDES}; r.P0 = {n: rest['arm'][n][1]-(rest['arm'][n][0]+rest['arm'][n][2])/2 for n in SIDES}
    return r


def leg_points(r, m, n):
    H, K, A = r.legs[n]; k = r.k
    return [(m['Thigh'+n]@H.lerp(K, i/8), 1.65-.5*i/8) for i in range(1, 9)]+[(m['Shin'+n]@K.lerp(A, i/8), 1.2+.55*step(.45, .6, i/8)) for i in range(1, 9)]+[(m['Foot'+n]@(A+V((0, 1.5, -1.4))*k), .7), (m['Foot'+n]@(A+V((0, -3.2, -1.5))*k), 1.6)]


def panels(r, m):
    """how far the two joints of skirt and train must turn so that the legs stay behind the cloth, as in kayla_moves.py: (front 1, 2, back 1, 2)"""
    k = r.k; inv = m['Hips'].inverted(); o = []
    for sg, J, who in ((-1, FRONT, ('.R',)), (1, BACK, SIDES)):       # in front the cloth covers only her right leg
        a, b, c = (q*k for q in J); pts = []
        for n in who:
            for p, q in leg_points(r, m, n): p = inv@p; pts.append((p, (q+.9*(min(3., abs(p.x)/k)/3)**2)*k))
        r1 = 0.
        for p, q in pts:
            if PM*k < p.z < (PT-1.5)*k: r1 = max(r1, atan2(sg*(p.y+sg*q)-sg*a.y+.05*k, a.z-p.z))
        b2 = a+V((0, sg*sin(r1)*(a.z-b.z), -cos(r1)*(a.z-b.z))); r2 = -r1*.6; far = c.z*.9 if sg < 0 else 2.0*k
        for p, q in pts:
            room = (0 if sg < 0 else 2.6*(b2.z-p.z)/b2.z)*k            # the train stands off more and more towards the ground
            if far < p.z <= b2.z-.8*k: r2 = max(r2, atan2(sg*(p.y+sg*q)-sg*b2.y-room+.05*k, b2.z-p.z)-r1)
        o += [r1, r2]
    return o


def hang(r, m, q, sway=0., lag=0.):
    h = m['Hips']; k = r.k; f, b = [x*k for x in FRONT], [x*k for x in BACK]
    m['Front1'] = h@pivot(f[0], rx(-q[0])@ry(sway)); m['Front2'] = m['Front1']@pivot(f[1], rx(-q[1])@ry(sway*.8)); m['Back1'] = h@pivot(b[0], rx(q[2])@ry(sway)); m['Back2'] = m['Back1']@pivot(b[1], rx(q[3]+lag)@ry(sway*1.2))


REST, BLINKS = 240, (46, 148, 161)
def clips(r):
    k = r.k; blink = lambda f: max(max(0, min(1, (f-b+4)/3)) if f < b else 1-step(b+1, b+7, f) for b in BLINKS)

    def follow(m, lid=0., a=0., b=0.): m['Lids'] = m['Head']@T(-pk.LID_OPEN*HEAD*k*lid); m['Mane'] = m['Head']@pivot(r.mane, rx(a)@ry(b))

    def stand(f):
        t = (f % REST)/REST; b = step(0, .42, t)-step(.46, 1, t); A = {n: r.legs[n][2] for n in SIDES}; c = [V(r.L0[n]) for n in SIDES]
        q = r.key(hip=(.62*k, 0, (-.20-.05*b)*k), hipr=(0, -.055, -.05), chest=(-.03-.022*b, .085+.006*sin(tau*t), .08+.01*sin(tau*t+1)), head=(.05+.020*b, -.10+.015*sin(tau*t), -.10+.05*sin(tau*t+.5)),
                  fl=(A['.L'].x+.05*k, A['.L'].y+.35*k, 0, .16, 0), fr=(A['.R'].x+.10*k, A['.R'].y-.75*k, 0, -.34, 0), l=tuple(c[0]+V((.30+.08*b, -.1, .10+.1*b))*k), lp=tuple(r.P0['.L']), r=tuple(c[1]+V((-.35-.08*b, .15, .12+.1*b))*k), rp=tuple(r.P0['.R']))
        m = r.solve(q); follow(m, blink(f % REST), .012*b, .012*sin(tau*t)); hang(r, m, panels(r, m), .008*sin(tau*t-.6)); return m
    w = r.w

    def raw(f):
        m = w.moves[f % w.CYCLE]; a = tau*(f-w.first)/w.CYCLE; mat = {b: M.Identity(4) for b in r.bones}
        hips = T(V((-.26*sin(a+.3)*k, 0, 0)))@w.hips(f)@pivot(r.mid, ry(.045*sin(a+.3))); chest = T(hips@r.waist)@w.turned(m, 'Body', .8)@T(-r.waist)@pivot(r.waist, ry(-.045*sin(a+.3)))
        mat['Hips'], mat['Chest'] = hips, chest; mat['Head'] = T(chest@r.neck)@w.turned(m, 'Head', .7)@T(-r.neck)
        for n in SIDES: mat.update(w.leg(n, f, hips))
        for n, s in SIDES.items():
            u, v = w.arm(n, f, .30); S, E, W = r.arm[n]; u0, v0 = (E-S).normalized(), (W-E).normalized(); u, v = u0.lerp(u, .75).normalized(), v0.lerp(v, .65).normalized(); sh = chest@S; el = sh+u*(E-S).length; wr = el+v*(W-E).length; pole = el-(sh+wr)/2
            r.fold(mat, n, wr, pole if pole.length > .05 else V((s*.3, 1, 0)))
        return mat, a
    need = []

    def walk(f):
        if not need:
            import numpy as np
            a = np.array([panels(r, raw(i)[0]) for i in range(w.CYCLE)]); a = np.maximum.reduce([np.roll(a, i, 0) for i in range(-2, 3)])
            for _ in range(4): a = (np.roll(a, 1, 0)+2*a+np.roll(a, -1, 0))/4
            need.extend(a.tolist())
        m, a = raw(f); follow(m, 0., .06+.05*cos(2*a-1.4), .06*sin(a-1.0)); hang(r, m, need[f % w.CYCLE], .035*sin(a-.7), .05+.04*sin(2*a-.6)); return m
    return [('Stand', REST, stand), ('Walk', w.CYCLE, walk)]


SHARES = {'Mane': .40, 'Hair': .55, 'Head': .5, 'Body': .3, 'Sash': .55, 'Train': .75, 'Boot1': .6, 'Boot-1': .6, 'Leg1': .5, 'Leg-1': .5, 'Arm1': .65, 'Arm-1': .65, 'Sleeve1': .6, 'Sleeve-1': .6}
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build(); fk.count(); k = HEIGHT/max(V(v).z for v in sculpt.mesh.coords); ob = om.finish('Lara', k); thin(ob, SHARES)
    r = rig(ob, k); r.bake(clips(r)); r.measure(every=6); fk.fill_palette(r.man)
    r.save(pk.base/'game/near/castle_folk/Lara.glb', pk.base/'castle_folk/moves/Lara.blend', ground_units_per_second=r.w.rate/r.w.CYCLE*60)
    if '--preview' in sys.argv:
        h = HEIGHT; c = (0, 0, h*.5); P = [('vorn', 'Stand', 0, 0, 5), ('schraeg', 'Stand', 0, -28, 8), ('spiel', 'Stand', 0, 45, 30), ('spielr', 'Stand', 0, 225, 30), ('hinten', 'Stand', 0, 180, 8), ('seite', 'Stand', 0, 90, 5), ('kopf', 'Stand', 0, 20, 5, (0, -1, h*.82), h*.46), ('kopfl', 'Stand', 0, -30, 5, (0, -1, h*.82), h*.46), ('geh1', 'Walk', 2, 60, 8), ('geh2', 'Walk', 14, 60, 8), ('geh3', 'Walk', 26, 150, 10)]
        pick = os.environ.get('PICS'); P = [p for p in P if not pick or p[0] in pick.split(',')]
        r.pictures(pk.base/'castle_folk/moves/frames', [('Lara_'+p[0], *p[1:3], *p[3:5], *(p[5:] if len(p) > 5 else (c, h*1.22))) for p in P], (440, 520))
