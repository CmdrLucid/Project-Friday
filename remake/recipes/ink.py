"""Ink, one of Kayla's two men (entity type 82, sprite graphic $21): a dark iron ball that floats above the ground, the head of an old goblin on its upper front.  Static Blender 5.2 game mesh.
Form after the group picture the user gave (local only: ~/Project-Friday-Test/figuren_vorlagen/kayla_ink_wally.jpg), COLOURS AFTER THE SPRITE (dark green, iron grey, red eyes).
Read there: ball without legs, below it only his shadow; high dome of a skull, brow drawn down to a V, big round nose on the ball, two long thin horns with a cut off end at the temples; bent bare arms from the upper back of the
ball, a dark bell with four pale spikes round each forearm, huge fists.  Sprite: ball 24 px = 17 units, floats and bobs, two arms that lift one after the other, puffs of steam over the horns (not in the model).
Front is -Y, ground z = 0.  Build: blender -b --factory-startup -P ink.py -- --preview
"""
import os
import sys
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, exp, radians
import bpy
from mathutils import Vector as V
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1]/'lib')]
import figurekit as fk
from figurekit import sculpt, body, line, egg, patch, limb, Skin, spike, ring, turned, fist, eye, X, Y, Z, sides
import old_man

out = Path(os.environ.get('LANDSTALKER_REMAKE_ASSETS', Path.home()/'.landstalker_remake/assets'))/'ink'
file = out/'Ink_static.glb'
FLOAT, R = 3.2, 8.5
C = V((0, 0, FLOAT+R))
green, light, warm, crease, deep = '2c5a42', '9aa892', '4b7252', '12301f', '0a1a11'
iron, iron_dark, bone, bone_dark, nail = '4a4852', '1b1a20', 'c9c4d2', '8e88a0', '8f9a7c'
red, white = 'e02a3c', 'f3ecd2'
paths = {s: [V((s*7.0, 1.6, C.z+4.0)), V((s*12.4, 2.0, C.z+6.2)), V((s*14.0, -2.6, C.z-.2))] for s in sides}


def ball():
    sculpt.group = 'Metal_Ball'
    n = 30
    lv = [(C.z-R*cos(pi*i/n), 0, 0, R*sin(pi*i/n), R*sin(pi*i/n)) for i in range(n+1)]
    lv[0], lv[-1] = (*lv[0][:3], 0, 0), (*lv[-1][:3], 0, 0)
    body(iron, lv, 60, lambda i, t, p, g: (p, .80+.20*sin(pi*i/n)))
    # finger holes of a bowling ball: two side by side and one apart, on the front and on the back as in the sprite
    for a, e in ((-50, 8), (-41, -1), (-27, -15), (130, 8), (139, -1), (153, -15)):
        a, e = radians(a), radians(e)
        d = V((sin(a)*cos(e), -cos(a)*cos(e), sin(e)))
        q = d.to_track_quat('Y', 'Z').to_euler()
        egg(iron_dark, C+d*(R-.02), (.56, .06, .56), q, 18, 8)
        ring(iron, C+d*(R-.03), d, .60, .10, .09, 22, 7)


def head():
    global face
    sculpt.group = 'Head'
    with Skin(.12, 6, 6500) as face:
        # skull: high dome, leans back
        egg(green, (0, -5.0, 19.8), (3.75, 3.7, 3.6), (.25, 0, 0), 28, 18)
        line(green, [(0, -5.2, 18.6, 0), (0, -5.1, 19.0, 3.0), (0, -4.9, 20.8, 3.5, 3.45), (0, -4.3, 22.5, 3.15, 3.1), (0, -3.6, 24.0, 2.6, 2.6), (0, -3.0, 25.3, 1.85, 1.9), (0, -2.65, 26.1, 1.05, 1.1), (0, -2.5, 26.45, 0)], X, 28, 5)
        egg(green, (0, -7.0, 17.3), (3.3, 2.3, 2.1), n=24, r=14)                                # muzzle that lies on the ball
        # brow: a thick ridge drawn down to the nose
        line(green, [(-4.1, -5.3, 21.3, 0), (-3.4, -7.0, 21.0, .75), (-2.0, -8.35, 20.15, .95), (-.7, -9.0, 19.3, .85), (0, -9.05, 19.0, .75), (.7, -9.0, 19.3, .85), (2.0, -8.35, 20.15, .95), (3.4, -7.0, 21.0, .75), (4.1, -5.3, 21.3, 0)], Y, 14, 4)
        line(green, [(0, -8.4, 20.0, 0), (0, -9.0, 19.3, .7), (0, -9.7, 18.4, .85), (0, -10.0, 17.7, .9), (0, -9.5, 17.2, 0)], X, 14, 3)
        for s in sides:
            egg(green, (s*2.5, -7.5, 17.75), (1.55, 1.35, 1.1), (0, s*.3, 0), 18, 12)            # cheeks
            line(green, [(s*.8, -9.1, 17.0, 0), (s*1.5, -8.95, 16.75, .55), (s*2.7, -8.3, 16.5, .72), (s*3.6, -7.2, 16.9, .5), (s*4.0, -6.3, 17.4, 0)], Y, 12, 3)   # upper lip, drawn down
            limb(green, [(s*2.9, -5.2, 20.6, 1.25), (s*4.0, -5.0, 21.3, 1.0)], 16, 3)            # root of the horn
    egg(warm, (0, -10.55, 17.75), (1.42, 1.30, 1.30), n=24, r=16)                               # the nose
    for s in sides:
        egg(green, (s*1.25, -9.75, 17.45), (.62, .6, .55), n=14, r=10)
        egg(deep, (s*.55, -11.35, 16.95), (.26, .22, .17), (.5, 0, s*.4), 10, 7)
        sculpt.group = 'Eye%d' % s
        eye(face.front(s*1.72, 18.95)+V((0, .32, 0)), (s*.16, -1, -.02), .95, s, white, red, deep, green, crease, warm, slope=.50, open_=.10, under=-.55, size=(.50, .44, .2), lid_group='Lid%d' % s)
        sculpt.group = 'Head'
        # furrows: from the nose outwards, over the brow, on the forehead
        line(crease, [(*face.front(s*.9, 18.0, -.02), 0), (*face.front(s*1.6, 17.55, .0), .07), (*face.front(s*2.6, 17.35, .0), .06), (*face.front(s*3.2, 17.6, -.03), 0)], Y, 6, 4)
        line(crease, [(*face.front(s*.35, 20.4, -.02), 0), (*face.front(s*.55, 20.9, .0), .08), (*face.front(s*.45, 21.5, -.02), 0)], Y, 6, 4)
    for z, w in ((21.7, 1.5), (22.5, 1.2)):
        line(crease, [(*face.front(x*w, z+.22*abs(x), -.03 if abs(x) == 1 else .0), 0 if abs(x) == 1 else .06) for x in (-1, -.5, 0, .5, 1)], Y, 6, 4)
    for s in sides:
        # horns: long, thin, cut off at the end
        sculpt.group = 'Horn%d' % s
        a, b = V((s*3.6, -5.05, 21.0)), V((s*6.7, -4.2, 28.0))
        at = lambda q, o=0: a.lerp(b, q)+V((s*o, 0, 0))
        line(warm, [(*at(0), 0), (*at(.03), .95), (*at(.2, .35), .72), (*at(.5, .5), .52), (*at(.8, .25), .42), (*at(.95, .06), .44), (*at(1.0), .47)], Y, 14, 4)
        egg(light, at(1.0), (.50, .50, .16), (b-a).to_track_quat('Z', 'Y').to_euler(), 12, 6)


def arms():
    for s in sides:
        sh, el, wr = paths[s]
        u, f = (el-sh).normalized(), (wr-el).normalized()
        sculpt.group = 'Metal_Collar%d' % s
        n = (sh-C).normalized()
        ring(iron_dark, C+n*(R-.05), n, 1.75, .30, .34, 30, 9)                                  # the hole the arm comes out of
        sculpt.group = 'Arm%d' % s
        with Skin(.13, 6, 1900):
            limb(green, [(*(sh-u*1.6), 1.45), (*(sh+u*1.0), 1.40), (*(sh+u*3.4), 1.28), (*(el-u*1.0), 1.35), (*el, 1.62)], 18, 3, Y)
            limb(green, [(*el, 1.62), (*(el+f*1.3), 1.42), (*(el+f*3.0), 1.55), (*(wr-f*1.2), 1.35), (*wr, 1.35)], 18, 3, Y)
            egg(green, el+(u-f)*.55, (1.25, 1.25, 1.25), n=16, r=11)                            # elbow
        # bell with spikes
        sculpt.group = 'Metal_Bell%d' % s
        top = el.lerp(wr, .47)
        L = (wr-top).length+.7
        turned(iron, top, f, [(-.10, 0), (-.05, 1.2), (0, 1.62), (.18, 1.86), (L*.25, 2.42), (L*.5, 2.86), (L*.75, 3.08), (L*.93, 3.10), (L, 2.98), (L+.02, 2.6), (L-.5, 2.2), (L-.6, 0)], 36, lambda i, t: .92+.1*(i in (2, 3)))
        ring(iron_dark, top+f*(L-.12), f, 3.04, .16, .14, 36, 8)
        sculpt.group = 'Spike%d' % s
        c = top+f*(L*.52)
        e1 = (V((s, 0, 0))-f*f.x*s).normalized()                                                # outwards
        e2 = f.cross(e1)
        for k in range(4):
            t = tau*k/4+pi/4
            d = (e1*cos(t)+e2*sin(t)-f*.12).normalized()
            spike(bone, c+d*2.72, d, 1.05, 3.3, 16, belly=.70, sink=.5)
            ring(bone_dark, c+d*2.80, d, 1.02, .10, .13, 18, 6)
        fist(s, [sh, el, wr], (-Y*.8-X*s*.6), V((s, 0, 0)), .10, 'Hand.%s' % 'RL'[s > 0], 1.52, green, nail)


def make():
    sculpt.start()
    ball()
    first = len(sculpt.mesh.coords)
    head()
    co, o = sculpt.mesh.coords, V((0, -5.5, 17.6))
    small = lambda p: o+(V(p)-o)*.92                      # the drawing's head is smaller against the ball than the sprite's
    for i in range(first, len(co)):
        co[i] = small(co[i])
    arms()
    fk.count()
    man = old_man.finish('Ink', 1)
    hands = {}
    for n, s in (('.L', 1), ('.R', -1)):
        f = (paths[s][2]-paths[s][1]).normalized()
        th = -Y*.8-X*s*.6
        hands[n] = (f, (th-f*th.dot(f)).normalized())
    rest = dict(legs={}, arm={'.L': paths[1], '.R': paths[-1]}, hands=hands, eyes={s: (small(c), u, r*.92) for s, (c, u, r) in fk.EYES.items()},
                horns={s: (small((s*3.6, -5.05, 21.0)), small((s*6.7, -4.2, 28.0))) for s in sides})
    return man, rest


def metal(man):
    fk.shiny(man, {'Metal_': (.55, .34)})


if __name__ == '__main__':
    out.mkdir(exist_ok=True, parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    man, _ = make()
    metal(man)
    fk.export([man], file)
    if '--preview' in sys.argv:
        import orc
        orc.out = out
        c = (0, -1, 14)
        fk.preview({'Ink': file}, [('Vorne', 'Ink', -20, 14, 42, c, 900, 800), ('Links', 'Ink', 50, 14, 42, c, 900, 800), ('Hinten', 'Ink', 155, 18, 42, c, 900, 800), ('Seite', 'Ink', -90, 8, 42, c, 900, 800),
                                   ('Gesicht', 'Ink', -14, 12, 17, (0, -5, 20.5), 900, 900), ('Spiel', 'Ink', 45, 30, 42, c, 900, 800)])
