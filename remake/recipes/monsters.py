"""Enemies on two legs, on lib/monsterkit.py after their sprites (2026-12-23, user: 'die restlichen Gegner', on my own).  Blender 5.2, factory startup;  -- NAME ... [--preview], without a name all.
Each writes game/near/monsters/<Name>.glb with Stand, Walk, Attack, Hit.  Colours of the game's variants = one file each (Knight_Gold, Knight_White, ...)."""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1]/'lib')]
from monsters_base import *


# ---- KNIGHT in full plate (types 29 teal, 30 white, 31 gold; graphic $17): round boss plates everywhere, huge shoulder balls, crest, sword upright on the back hand ------------------------------
def knight(name, g, gl, gd, gdd, crest, crestl, sash, cape=None):
    start(hip=(2.6, .7, 15), knee=(3.6, -.4, 9), ankle=(3.8, .9, 3.1), shoulder=(6.6, .5, 25.2), elbow=(9.2, 1.6, 19.4), wrist=(9.7, -1.0, 14.2), neck=(0, .2, 28), waist=(0, .6, 18), hips=(0, .7, 15))
    clay('Body', gdd, [(0, .6, 16, 3.6, 2.9, 2.6), (0, .5, 19, 3.8, 3.0, 3.0), (0, .4, 23.5, 5.4, 3.8, 4.2), ('s', [(3, .6, 25, 2.4), (6, .5, 25.2, 2.1)]), [(0, .4, 26, 2.4), (0, 0, 29, 2.0)]], tris=2600)
    def disc(group, c, d, r, col=g, hole=True):
        sculpt.group = group; d = V(d).normalized()
        turned(col, c, d, [(-.5, 0), (-.4, r*.92), (0, r), (.35, r*.93), (.62, r*.70), (.55, r*.50), (.35, r*.44), (.38, 0)], 26); ring(gl, V(c)+d*.42, d, r*.80, .16, .14, 26, 7)
        if hole: egg(gdd, V(c)+d*.40, (r*.40, r*.40, .16), d.to_track_quat('Z', 'Y').to_euler(), 16, 7)
    sculpt.group = 'Metal_Chest'
    n = 40
    for z, w, h, y, c, k in ((25.6, 5.0, 3.9, .3, g, 1.2), (23.6, 5.7, 4.3, .2, g, 1.3), (21.4, 5.2, 4.0, .3, gl, 1.2), (19.5, 4.6, 3.6, .4, g, 1.0)):
        line(c, [(w*sin(t), y-h*cos(t), z, k, .55) for t in (tau*i/n for i in range(n+1))], Z, 12, 1)
    disc('Metal_Chest', (0, -4.3, 23.4), (0, -1, .1), 2.0); disc('Metal_Chest', (0, 4.9, 23.0), (0, 1, .05), 3.6); disc('Metal_Belt', (0, -3.6, 17.6), (0, -1, -.05), 1.3); disc('Metal_Belt', (0, 4.0, 18.0), (0, 1, 0), 2.1)
    sculpt.group = 'Metal_Belt'; line(gl, [(4.4*sin(t), .6-3.6*cos(t), 17.4, .7, .42) for t in (tau*i/n for i in range(n+1))], Z, 11, 1)
    kilt(gd, 17.0, 10.0, 4.6, 3.8, .7, jag=.4, folds=13, dark=gdd, teeth=7); sculpt.group = 'Kilt'         # mail: small links as fine rings
    for i in range(7): line(g if i % 2 else gl, [(V((sin(t)*(4.75+.09*i), .7-cos(t)*(3.95+.09*i), 16.2-.85*i))+V((sin(t), -cos(t), 0))*(.12*sin(9*t+1.3)*i/8)).to_tuple()+(.17+.09*(j % 2), .16) for j, t in enumerate(tau*q/64 for q in range(65))], Z, 6, 1)
    if False: line(sash, [(-3.6, -3.9, 25.6, 0), (-3.2, -4.4, 25.0, .4, .2), (0, -5.0, 22.2, .42, .2), (3.2, -4.2, 19.6, .4, .2), (3.8, -3.4, 19.0, 0)], Y, 8, 4)
    legs(gdd, (2.3, 2.1, 1.6, 1.6, 1.3), 'steel', 1.0, foot_c=g, calf=0, tris=900, spread=.28)
    for s in sides:
        H, K, A = [m_(J[q], s) for q in ('hip', 'knee', 'ankle')]
        d = (K-H).normalized(); sculpt.group = 'Metal_Thigh_%d' % s
        for i in range(3): turned(g if i % 2 else gl, H+d*(2.0+1.45*i), d, [(-.7, 1.7), (-.5, 2.5-.12*i), (.3, 2.55-.14*i), (.7, 2.3-.14*i), (.75, 1.6)], 24)
        d = (A-K).normalized(); sculpt.group = 'Metal_Shin_%d' % s
        for i in range(4): turned(gl if i % 2 else g, K+d*(1.3+1.25*i), d, [(-.65, 1.5), (-.45, 2.15-.05*i), (.25, 2.2-.05*i), (.62, 1.95-.05*i), (.66, 1.4)], 24)
        disc('Metal_Shin_%d' % s, K+V((s*.3, -1.4, .1)), (s*.2, -1, .1), 1.55)
        a, e, w = arm_path(s); u = (e-a).normalized(); f = (w-e).normalized()
        sculpt.group = 'Metal_Plate_%d' % s; c = a+V((s*1.1, 0, .9)); ax = V((s*.7, 0, .7)).normalized()
        turned(g, c, ax, [(3.9*cos(q), 3.9*sin(q)) for q in (pi*.62*i/12 for i in range(13))]+[(-1.6, 3.4)], 34); ring(gl, c-ax*1.35, ax, 3.72, .24, .2, 34, 8)
        disc('Metal_Plate_%d' % s, c+V((s*2.0, -2.9, .4)), (s*.55, -1, .15), 1.5); disc('Metal_Plate_%d' % s, c+V((s*1.9, 3.0, .4)), (s*.5, 1, .15), 1.7)
        sculpt.group = 'Metal_Upper_%d' % s
        for i in range(2): turned(gl if i else g, a+u*(3.6+1.3*i), -u, [(.7, 1.6), (.5, 2.4), (-.3, 2.5), (-.6, 2.2), (-.62, 1.5)], 24)
        sculpt.group = 'Metal_Fore_%d' % s
        for i in range(3): turned(g if i % 2 else gl, e+f*(.9+1.35*i), f, [(-.75, 1.4), (-.5, 2.15-.12*i), (.25, 2.2-.14*i), (.65, 1.95-.14*i), (.7, 1.3)], 24)
        disc('Metal_Fore_%d' % s, e+V((s*.9, .9, 0)), (s*.6, .8, 0), 1.35)
    arms(gdd, (1.8, 1.6, 1.4, 1.4, 1.1), 'fist', 1.02, .60, gl, 0, 900, hand_c=g)
    # helmet: closed, dark slit, breath holes, crest of feathers
    sculpt.group = 'Metal_Helmet'
    body(g, [(27.6, 0, -.3, 0, 0), (27.7, 0, -.3, 2.4, 2.5), (29.2, 0, -.4, 3.15, 3.2), (31.0, 0, -.3, 3.35, 3.4), (33.0, 0, -.1, 3.0, 3.2), (34.4, 0, .1, 1.9, 2.1), (34.9, 0, .1, 0, 0)], 34, lambda i, t, p, k: (p+V((0, -1.1*max(0, cos(t))**6*exp(-((p.z-29.3)/1.6)**2), 0)), k))
    sculpt.group = 'Head'; egg('120e10', (0, -2.6, 31.15), (2.6, 1.05, .62), n=20, r=10)
    for s in sides: egg('ff5a2a', (s*1.05, -3.55, 31.15), (.30, .12, .16), n=9, r=6)
    sculpt.group = 'Metal_Helmet'
    for z, c in ((31.95, gl), (30.35, gl)): line(c, [(3.5*sin(t), -.35-3.75*cos(t), z, .22, .20) for t in (radians(-80+160*i/20) for i in range(21))], Z, 8, 1)
    for s in sides:
        disc('Metal_Helmet', (s*3.3, .1, 31.0), (s, 0, 0), .95, hole=False)
        for i in range(3): egg(gdd, (s*(.45+.35*i), -3.95+.18*i, 29.1), (.13, .12, .36), n=8, r=5)
    sculpt.group = 'Hair'
    for i, (x, r_) in enumerate(((0, 1.0), (.55, .8), (-.55, .8))):
        line((crest, crestl, crestl)[i], [(x*.5, -.6, 34.6, 0), (x, -.4, 36.4, r_*.55, r_), (x*1.2, 1.0, 38.0, r_*.6, r_*1.1), (x*1.3, 3.2, 37.6, r_*.5, r_), (x*1.2, 5.0, 35.2, r_*.35, r_*.7), (x, 5.6, 33.2, 0)], X, 11, 4)
    def sword(gr, d, kn):
        sculpt.group = 'Metal_Blade'; w = d.cross(kn).normalized(); at = lambda q, a=0, b=0: gr+d*q+kn*a+w*b
        for c, a0, a1, h0, h1 in ((gl, 0, .55, .30, .30), ('fff6dc', .55, 1, .30, .0)):
            for sg in (1, -1):
                rows = []
                for q, W in ((2.0, 1.2), (4, 1.25), (12, 1.15), (18, 1.05), (20.4, .8), (22.6, 0)): rows.append([sculpt.vertex(at(q, sg2*W*k, sg*(h0+(h1-h0)*u)*(1 if W else 0)), c) for sg2, k, u in ((-1, a1, 1), (-1, a0, 0), (1, a0, 0), (1, a1, 1))])
                f = sculpt.mesh.faces
                for a, b in zip(rows, rows[1:]):
                    for j in ((0, 2) if a0 else (0, 1, 2)): f.append((a[j], a[j+1], b[j+1], b[j]))
        sculpt.group = 'Metal_Hilt'; line(gd, [(*at(1.7, -3.2, 0), 0), (*at(1.6, -3.0, 0), .45), (*at(1.45, 0, 0), .55), (*at(1.6, 3.0, 0), .45), (*at(1.7, 3.2, 0), 0)], w, 12, 3); egg(gl, at(-2.9), (.8, .8, .8), n=14, r=9)
        sculpt.group = 'Hilt'; line(gdd, [(*at(1.4), 0), (*at(1.3), .55), (*at(-2.2), .55), (*at(-2.4), 0)], w, 12, 2)
    r = finish(name, 'monsters', sword, dict(Metal_Chest='Chest'), dict(Metal_Chest=.6, Metal_Helmet=.6), METAL, wmetal={'Metal_': (.6, .28)}, blade=(0, -1, 0))
    up = V((-3.2, -8.6, -7.0)); mv = Moves(r, .06, (up, (-.06, -.12, 1), (-.8, .6, -.5)), 1.2, .8, .8, .42, edge=(0, -1, .1), wide=.3)
    L = r.L
    A = mv.keys('Attack', [(0, {}, 's'), (16, dict(g=(2.6, -6.0, 9.6), d=(.55, .72, .42), rp=(-1, 0, .1), chest=(-.12, 0, .14), hip=(-.2, 1.0, -.7), l=(5.0, -5.4, -7.6), edge=(0, -.6, .8)), 's'), (26, dict(g=(3.0, -5.6, 10.4), d=(.50, .78, .36), rp=(-1, 0, .1), chest=(-.16, 0, .18), hip=(-.2, 1.3, -.8), l=(5.0, -5.6, -7.2), edge=(0, -.6, .8)), 's'),
                          (35, dict(g=(2.2, -10.8, -4.0), d=(.10, -.92, .20), rp=(-.8, .4, -.6), chest=(.30, 0, -.06), hip=(.2, -1.9, -2.2), fl=(4.2, -3.6, 0, .05, 0), l=(5.6, 2.6, -9.2), edge=(0, .2, -1), head=(-.22, 0, 0)), 'i'), (44, dict(g=(2.2, -10.0, -6.4), d=(.10, -.88, -.25), rp=(-.8, .4, -.6), chest=(.36, 0, -.06), hip=(.2, -2.0, -2.6), fl=(4.2, -3.6, 0, .05, 0), l=(5.6, 2.8, -9.0), edge=(0, .2, -1), head=(-.26, 0, 0)), 'o'), (72, {}, 's')])
    mv.run([A, mv.hit()], (22, 35), marks=dict(hit_at=35/60))


# ---- NINJA RAT (types 23 black, 24 red, 25 violet; graphic $15): bent double, brown snout between ears, bandaged dark clothes, claws, blade on the back ------------------------------------------
def ninja(name, cl, cll, cld, wrap, fur, furl, sash):
    start(hip=(2.3, 1.6, 11.6), knee=(3.4, -2.0, 7.4), ankle=(3.3, 1.6, 2.6), shoulder=(4.6, -2.6, 19.4), elbow=(7.0, -1.0, 14.4), wrist=(6.6, -4.6, 10.6), neck=(0, -5.0, 20.4), waist=(0, .8, 14), hips=(0, 1.6, 12))
    k = clay('Body', cl, [(0, 1.6, 12, 3.1, 2.7, 2.5), (0, .9, 15, 3.4, 3.1, 3.2), (0, -.6, 18.4, 4.9, 4.4, 3.9), (0, .8, 20.0, 4.0, 3.6, 2.8), ('s', [(2.4, -1.6, 20, 2.1), (4.6, -2.5, 19.4, 1.9)]), [(0, -2.4, 20.4, 2.6), (0, -5.0, 20.6, 2.3)]], tris=3600)
    sculpt.group = 'Body'                                 # folds of the wrapped cloth
    for z, y, t0 in ((21.2, .6, .2), (19.4, .4, -.2), (17.2, .5, .25), (15.0, .8, -.15)): line(cll, [(*(k.tree.ray_cast(V((sin(t)*14, y-cos(t)*14, z+t0*3*sin(t))), V((-sin(t), cos(t), 0)))[0] or V((sin(t)*4, y-cos(t)*4, z))), .34, .20) for t in (tau*i/40 for i in range(41))], Z, 8, 1)
    sculpt.group = 'Belt'; line(sash, [(3.5*sin(t), 1.35-3.2*cos(t), 13.2, .75, .36) for t in (tau*i/34 for i in range(35))], Z, 10, 1); egg(sash, (3.3, 2.6, 13.1), (.9, .9, .9), n=12, r=8)
    for q in (0, 1): line(sash, [(3.4, 2.8, 13, 0), (3.9+.3*q, 3.6+.4*q, 11.6, .55, .18), (4.0+.4*q, 4.2+.8*q, 9.6-q, .6, .16), (3.9, 4.4+q, 8.4-q, 0)], X, 8, 3)
    legs(cl, (2.4, 2.1, 1.6, 1.4, 1.0), 'toes', .82, 3, 'e0d6c0', foot_c=fur, tris=1300)
    for s in sides:
        H, K, A = [m_(J[q], s) for q in ('hip', 'knee', 'ankle')]; d = (A-K).normalized(); sculpt.group = 'Shin_%d' % s
        for i in range(4): ring(wrap if i % 2 else cll, K+d*(1.8+.75*i), d, 1.45-.06*i, .40, .22, 20, 7)
        a, e, w = arm_path(s); f = (w-e).normalized(); sculpt.group = 'Fore_%d' % s
        for i in range(4): ring(wrap if i % 2 else cll, e+f*(1.4+.8*i), f, 1.38-.07*i, .42, .22, 20, 7)
    arms(cl, (1.9, 1.55, 1.3, 1.3, .95), 'fist', .95, .34, 'e0d6c0', .8, hand_c=cl, left='claw')
    # skull mask with a round bone cap and three points (user: a skull, no mouse)
    o = V((0, -7.8, 22.4)); dk = blend(fur, '000000', .45); skull(fur, furl, dk, 'ff3a24', o, 1.12)
    sculpt.group = 'Head'
    for x, y, L, r_ in ((0, -1.2, 3.6, .85), (-1.9, -.4, 2.7, .75), (1.9, -.4, 2.7, .75)): spike(furl, o+V((x, y, 3.0-.16*x*x)), V((x*.22, -.12, 1)), r_, L, 11)
    clay('Head', cl, [(0, -5.6, 21.6, 2.7, 2.6, 2.9), (0, -4.6, 20.4, 2.8, 2.6, 2.4)], .16, 6, 1200)         # hood behind the mask
    sculpt.group = 'Body'; line(cll, [(4.0*sin(t), -3.4-1.2*abs(sin(t)), 21.0+2.3*cos(t), .9, .55) for t in (tau*i/28 for i in range(29))], Y, 10, 1)
    for s in sides:                                       # bone on elbows and knees, steel on the forearms
        H, K, A = [m_(J[q], s) for q in ('hip', 'knee', 'ankle')]; S, E, W = arm_path(s)
        sculpt.group = 'Shin_%d' % s; egg(fur, K+V((0, -1.15, .1)), (1.05, .75, 1.25), n=14, r=9); spike(furl, K+V((0, -1.6, .3)), V((0, -1, .35)), .55, 1.5, 9)
        sculpt.group = 'Fore_%d' % s; egg(fur, E+V((s*.3, 1.0, 0)), (.95, .75, 1.05), n=14, r=9); spike(furl, E+V((s*.4, 1.5, 0)), V((s*.3, 1, .2)), .5, 1.6, 9); f = (W-E).normalized(); ring('8a8e94', W-f*1.3, f, 1.30, .55, .24, 20, 8)
    sculpt.group = 'Sheath'; a, b = V((3.6, -1.8, 13.6)), V((5.6, 9.4, 10.2)); d = (b-a).normalized(); line('241c1a', [(*a, 0), (*(a+d*.2), .62, .36), (*(b-d*.8), .50, .30), (*b, 0)], d.cross(Z), 12, 2); ring(sash, a+d*2.2, d, .72, .3, .16, 16, 7)
    def katana(gr, d, kn):
        w = d.cross(kn).normalized(); at = lambda q, a=0, b_=0: gr+d*q+kn*a+w*b_
        sculpt.group = 'Hilt'; line(sash, [(*at(-2.6), 0), (*at(-2.4), .34), (*at(1.3), .34), (*at(1.5), 0)], w, 9, 2); turned('8a8e94', at(1.4), d, [(0, 0), (0, .95), (.22, .95), (.22, 0)], 18)
        curved(at, w, 16.5, .72, 3.2, '9aa4ac', '3a4248', 1.6)
    r = finish(name, 'monsters', katana, dict(Sheath='Hips', Jaw='Head'), {}, blend=(12.6, 16.6), neck=(20.2, 1.2), wmetal={'Metal_': (.55, .35)}, blade=(0, 1, 0))
    mv = Moves(r, .06, ((-1.4, -5.2, -6.6), (-.22, -.72, .46), (-.8, .7, -.4)), 1.0, .3, 1.0, .3, l=(2.2, -3.6, -8.2), wide=.4, edge=(0, -.6, -1))
    mv.run([slash(mv, .95), mv.hit()], (20, 31), marks=dict(hit_at=31/60)); blade_check(r); blade_check(r, 'Walk', 20); blade_check(r, 'Attack', 22)


# ---- LIZARD MAN (types 26 green, 27 red, 28 blue; graphic $16): bull neck, long flat snout, leather harness, round shield on the left, curved blade in the right, long tail -----------------------------------
def lizard(name, sk, skl, skd, belly, lea, leal, lead):
    start(hip=(2.5, .9, 13.8), knee=(3.8, -1.4, 8.2), ankle=(3.7, 1.4, 3), shoulder=(5.6, -.6, 23), elbow=(8.0, .8, 17.4), wrist=(8.3, -2.0, 12.6), neck=(0, -2.0, 25.4), waist=(0, .6, 16.6), hips=(0, .9, 14))
    k = clay('Body', sk, [(0, .9, 14.4, 3.4, 3.0, 2.6), (0, .6, 17.4, 3.3, 2.7, 3.0), (0, .0, 21.6, 5.2, 3.8, 3.8), (0, .9, 23.2, 4.6, 3.2, 2.6), ('s', 2.0, -2.0, 22, 2.3, 1.7, 1.8), ('s', [(2.6, -.3, 24.0, 2.0), (5.4, -.6, 23.2, 1.9)]), [(0, -.4, 23.8, 3.0), (0, -2.6, 26.0, 2.7)]], tris=4200)
    sculpt.group = 'Body'
    for i in range(8): z = 23.2-1.15*i; h = k.front(0, z, .0); line(belly, [(*k.front(x*(1.9-.07*i), z-.12*abs(x), .04), 0 if abs(x) == 1 else .55, .16) for x in (-1, -.6, 0, .6, 1)], Z, 9, 3)
    sculpt.group = 'Harness'                              # leather breast plate with a boss
    hit = lambda t, z, d: (lambda h: h+V((sin(t), -cos(t), 0))*d if h else V((sin(t)*4.6, -cos(t)*3.6, z)))(k.tree.ray_cast(V((sin(t)*16, .2-cos(t)*16, z)), V((-sin(t), cos(t), 0)))[0])
    rows = [[sculpt.vertex(hit(tau*j/36, z, d), c, g) for j in range(36)] for z, d, c, g in ((18.0, .05, lead, .6), (18.0, .45, lea, .82), (19.3, .5, lea, .87), (20.6, .5, lea, .92), (21.8, .5, lea, .96), (22.9, .45, lea, 1), (22.9, .05, lead, .6))]
    sculpt.mesh.surface(rows)
    for z in (18.05, 22.85): line(leal, [(*hit(tau*j/36, z, .5), .30, .22) for j in range(37)], Z, 8, 1)
    for s in sides:                                       # straps lie on the shoulders
        over = [(k.tree.ray_cast(V((s*3.0, y, 40)), -Z)[0] or V((s*3.0, y, 23)))+Z*.12 for y in (-2.4, -1.2, .2, 1.6, 2.8)]
        line(lea, [(*hit(s*.60, 22.4, .25), 0), (*hit(s*.60, 22.9, .25), .8, .3)]+[(*q, .8, .3) for q in over]+[(*hit(pi-s*.60, 22.9, .25), .8, .3), (*hit(pi-s*.60, 22.4, .25), 0)], X, 9, 3)
    turned('c9ccd0', hit(0, 21.0, .5), -Y, [(0, 1.25), (.35, 1.1), (.75, .55), (.85, 0)], 20)
    sculpt.group = 'Belt'; line(lead, [(3.75*sin(t), .75-3.3*cos(t), 15.6, .8, .4) for t in (tau*i/34 for i in range(35))], Z, 10, 1); egg('c9a24a', (0, -2.75, 15.6), (1.0, .35, .85), n=16, r=9)
    kilt(leal, 15.3, 9.8, 5.3, 4.2, .85, jag=1.1, folds=7, dark=lead, teeth=9)
    legs(sk, (2.6, 2.3, 1.7, 1.6, 1.1), 'toes', 1.0, 3, 'e6dcc0')
    for s in sides:
        H, K, A = [m_(J[q], s) for q in ('hip', 'knee', 'ankle')]; d = (A-K).normalized(); sculpt.group = 'Shin_%d' % s
        for i in range(3): ring((lea, leal, lea)[i], K+d*(2.4+.95*i), d, 1.52-.08*i, .52, .28, 20, 8)
        a, e, w = arm_path(s); f = (w-e).normalized(); sculpt.group = 'Fore_%d' % s
        for i in range(2): ring((lea, leal)[i], w-f*(.9+.9*i), f, 1.2+.06*i, .48, .26, 20, 8)
    arms(sk, (2.1, 1.75, 1.4, 1.5, 1.05), 'fist', .92, .42, 'e6dcc0')
    face = clay('Head', sk, [(0, -3.8, 28.4, 3.2, 3.6, 2.7), (0, -7.0, 27.4, 2.3, 2.8, 1.5), (0, -9.4, 27.0, 1.8, 1.9, 1.15), (0, -6.4, 25.8, 2.1, 3.2, .85), (0, -8.8, 25.6, 1.5, 1.7, .65), ('s', 1.9, -5.0, 29.7, 1.1, 1.5, .7), ('s', 2.3, -3.6, 26.6, 1.3, 1.8, 1.4)], .14, 5, 4000)
    sculpt.group = 'Head'
    for s in sides:
        line('2a0e0c', [(0, -11.1, 26.25, 0), (s*1.2, -10.4, 26.25, .16), (s*2.0, -7.6, 26.4, .16), (s*2.35, -5.2, 26.9, .12), (s*2.3, -4.4, 27.2, 0)], Z, 6, 4)
        for i in range(6): spike('f4ecd4', V((s*(.55+.32*i), -10.95+1.05*i, 26.35+.03*i)), V((s*.15, -.1, -1 if i % 2 == 0 else 1)), .20, .62, 7)
        egg('140c0a', (s*.6, -11.05, 27.45), (.22, .2, .16), n=8, r=5)
    head_eyes(((1.95, 0, 28.7), .65, .1, .92), on=face, ball='f2d23a', iris='e07a1a', pupil='100a06', lid=sk, rim=skd, slope=.38, open_=.26, under=-.6, size=(.62, .56, .22))
    sculpt.group = 'Hair'
    for i in range(7): y = -4.6+1.25*i; z = 31.0-.02*i*i*3.0; spike(skd if i % 2 else skl, V((0, y, min(z, 30.9) if i < 3 else 30.6-1.15*(i-2.2))), V((0, .8, 1)), .75, 1.9, 9)
    sculpt.group = 'Tail'; pts = [(0, 2.8, 14.6, 2.3), (0, 5.4, 12.2, 1.9), (0, 7.8, 8.6, 1.5), (0, 9.4, 5.2, 1.15), (0, 11.4, 2.6, .85), (0, 14.4, 1.4, .55), (0, 17.0, 1.2, .3)]
    limb(sk, pts, 16, 4)
    for i in range(9): u = i/8*(len(pts)-1); a = V(pts[int(min(u, 5))][:4][:3]).lerp(V(pts[int(min(u, 5))+1][:3]), u-int(min(u, 5))); q = 2.2-1.9*i/8; spike(skd, a+V((0, .55, .75))*q, V((0, .8, 1)), .55*q/1.6+.1, .5+.8*q/2, 8)
    def shield():
        sculpt.group = 'Shield'; a, e, w = arm_path(1); c = e.lerp(w, .62)+V((2.1, -.6, .3)); d = V((1, -.3, .05)).normalized()
        turned(lea, c, d, [(-.3, 0), (-.3, 3.0), (-.1, 3.9), (.25, 3.9), (.75, 2.7), (1.1, 1.4), (1.2, 0)], 32); ring(leal, c+d*.08, d, 3.9, .38, .32, 34, 8); turned('c9ccd0', c+d*.9, d, [(0, 1.3), (.4, 1.1), (.9, .5), (1.0, 0)], 20)
        for i in range(6): t = tau*i/6; u_ = d.cross(Z).normalized(); v_ = d.cross(u_); egg('c9ccd0', c+d*.55+(u_*cos(t)+v_*sin(t))*2.9, (.3, .3, .3), n=9, r=6)
    shield()
    def blade(gr, d, kn):
        w = d.cross(kn).normalized(); at = lambda q, a=0, b=0: gr+d*q+kn*a+w*b
        sculpt.group = 'Hilt'; line(lead, [(*at(-2.4), 0), (*at(-2.2), .42), (*at(1.8), .42), (*at(2.0), 0)], w, 10, 2); egg('c9a24a', at(-2.5), (.6, .6, .6), n=10, r=7); line('c9a24a', [(*at(1.8, -1.7), 0), (*at(1.7, -1.5), .35), (*at(1.7, 1.5), .35), (*at(1.8, 1.7), 0)], w, 9, 2)
        curved(at, w, 14.5, 1.75, 11.5, 'e4e8ec', '9aa0a8', 1.9)
    def tail(group, p):
        t = max(0, (p.y-3.5)/12); return {'Hips': 1-step(2.6, 5.6, p.y), 'Tail1': step(2.6, 5.6, p.y)*(1-step(7.5, 11, p.y)), 'Tail2': step(7.5, 11, p.y)}
    r = finish(name, 'monsters', blade, dict(Harness='Chest', Shield='Fore.L', Tail=tail), {}, None, neck=(25.6, 2.6), wmetal={'Metal_': (.6, .28)}, blade=(0, 1, 0), extra=[('Tail1', V((0, 3.4, 14)), V((0, 8.4, 7.6)), 'Hips'), ('Tail2', V((0, 8.8, 6.6)), V((0, 16, 1.4)), 'Tail1')])
    def more(m, clip, f):
        N = {'Stand': 180, 'Walk': r.w.CYCLE}.get(clip, 60); a = tau*f/N; q = .10 if clip == 'Walk' else .06
        m['Tail1'] = m['Hips']@pivot(V((0, 3.4, 14)), rz(q*1.6*sin(a))); m['Tail2'] = m['Tail1']@pivot(V((0, 8.8, 6.6)), rz(q*2.4*sin(a-.9))@rx(-.06+.04*sin(a)))
    mv = Moves(r, .05, ((-1.6, -5.6, -8.0), (-.10, -.80, .30), (-.8, .7, -.4)), 1.1, .5, .9, .4, more, edge=(0, -.3, -1), wide=.3)
    A = mv.keys('Attack', [(0, {}, 's'), (14, dict(g=(-1.6, -1.6, 10.8), d=(.35, .80, .45), rp=(-1, .3, .1), chest=(-.12, 0, -.26), hip=(0, 1.0, -.6), edge=(0, -.4, 1)), 's'), (24, dict(g=(-1.2, -1.2, 11.2), d=(.35, .86, .36), rp=(-1, .3, .1), chest=(-.16, 0, -.30), hip=(0, 1.2, -.7), edge=(0, -.4, 1)), 's'),
                          (33, dict(g=(2.4, -11.0, -1.6), d=(.50, -.80, .20), rp=(-.9, .3, -.5), chest=(.24, 0, .34), hip=(0, -1.8, -1.6), fl=(4.0, -2.8, 0, 0, 0), edge=(.3, 0, -1), head=(-.2, 0, -.2)), 'i'), (42, dict(g=(5.0, -9.4, -6.2), d=(.86, -.30, -.25), rp=(-.9, .2, -.7), chest=(.28, 0, .50), hip=(0, -1.9, -1.9), fl=(4.0, -2.8, 0, 0, 0), edge=(.2, .3, -1), head=(-.2, 0, -.3)), 'o'), (66, {}, 's')])
    mv.run([A, mv.hit()], (22, 34), marks=dict(hit_at=33/60)); blade_check(r); blade_check(r, 'Walk', 20); blade_check(r, 'Attack', 22)


# ---- MUMMY (types 35 white, 36 green, 37 red; graphic $19): stooped, wound in cloth, green hands, one red eye -------------------------------------------------------------------------------------------------------
def mummy(name, cl, cld, cll, hand, glow):
    start(hip=(2.4, .8, 14.4), knee=(3.2, -1.2, 8.6), ankle=(3.2, 1.0, 3), shoulder=(5.8, -.8, 23.2), elbow=(8.0, .2, 17.6), wrist=(8.4, -2.6, 12.6), neck=(0, -1.6, 25.2), waist=(0, .7, 17), hips=(0, .8, 14.4))
    k = clay('Body', cl, [(0, .8, 14.8, 3.4, 2.8, 2.6), (0, .6, 17.6, 3.5, 2.7, 2.8), (0, .0, 21.8, 5.4, 3.8, 3.9), (0, 1.0, 23.4, 4.6, 3.1, 2.7), ('s', [(2.6, -.4, 24, 2.0), (5.6, -.8, 23.4, 1.9)]), [(0, -.4, 24, 2.6), (0, -2.0, 26.4, 2.2)]], tris=3800)
    rnd = random.Random(3)
    def wind(tree, group, axis_a, axis_b, n, wd, reach=14, lift=.10):
        """bandage: bands round a limb, each a little aslant, seated by rays"""
        sculpt.group = group; a, b = V(axis_a), V(axis_b); d = (b-a).normalized(); e1 = fk.across(d); e2 = d.cross(e1)
        for i in range(n):
            u = (i+.5)/n; c = a.lerp(b, u); tl = rnd.uniform(-.30, .30); ph = rnd.random()*tau; pts = []
            for j in range(29):
                t = tau*j/28; q = e1*cos(t)+e2*sin(t); o = c+d*(sin(t+ph)*tl*2.4); h = tree.ray_cast(o+q*reach, -q); p = (h[0] if h[0] and h[3] < reach else o+q*.5)+q*lift
                pts.append((*p, wd*(1+.12*sin(3*t+i)), .15))
            line((cl, cll, cld, cll)[i % 4], pts, d, 7, 1)
    wind(k.tree, 'Body', (0, .8, 13.6), (0, .2, 24.6), 13, .52)
    legs(cl, (2.4, 2.1, 1.7, 1.6, 1.25), 'boot', .95, tris=1300)
    for s in sides:
        H, K, A = [m_(J[q], s) for q in ('hip', 'knee', 'ankle')]
        wind(info['shanks'][s].tree, 'Thigh_%d' % s, H.lerp(K, .35), H.lerp(K, .92), 5, .55, 6); wind(info['shanks'][s].tree, 'Shin_%d' % s, K.lerp(A, .08), K.lerp(A, .98), 6, .50, 6)
    arms(cl, (2.0, 1.7, 1.45, 1.5, 1.1), 'claw', 1.05, None, None, .8, hand_c=hand)
    for s in sides:
        a, e, w = arm_path(s); u, f = (e-a).normalized(), (w-e).normalized(); rr = lambda q: 1.9-.35*q
        for i in range(5): sculpt.group = 'Upper_%d' % s; ring((cl, cll, cld)[i % 3], a+u*(1.6+.95*i), (u+V((0, rnd.uniform(-.25, .25), rnd.uniform(-.2, .2)))).normalized(), 1.86-.08*i, .52, .16, 22, 7)
        for i in range(6): sculpt.group = 'Fore_%d' % s; ring((cll, cl, cld)[i % 3], e+f*(.5+.9*i), (f+V((0, rnd.uniform(-.25, .25), rnd.uniform(-.2, .2)))).normalized(), 1.64-.07*i, .50, .16, 22, 7)
    face = clay('Head', cl, [(0, -3.0, 28.6, 3.0, 3.3, 3.2), (0, -4.2, 26.8, 2.2, 2.2, 1.7)], .14, 5, 2200)
    sculpt.group = 'Head'
    for i in range(8):
        z = 25.7+.72*i; tl = (.5, -.35, .25, -.5, .6, -.3, .2, -.4, .3)[i]
        if i in (3, 4): rng = [q for q in range(29)]
        pts = []
        for j in range(33):
            t = tau*j/32; q = V((sin(t), -cos(t), 0)); o = V((0, -3.1, z+tl*sin(t+i))); h = face.tree.ray_cast(o+q*12, -q)
            if h[0]: pts.append((*(h[0]+q*.08), .46 if not (i in (3, 4) and cos(t) > .75) else .16, .15))
        if len(pts) > 8: line((cll, cl, cld)[i % 3], pts, Z, 7, 1)
    egg('120c0e', face.front(1.15, 28.35, -.25), (.95, .55, .62), (0, 0, .25), 14, 9); egg('120c0e', face.front(-1.15, 28.35, -.35), (.80, .45, .38), (0, 0, -.25), 14, 9)
    sculpt.group = 'Glow'; egg(glow, face.front(1.15, 28.35, .22), (.50, .24, .50), n=14, r=9)
    sculpt.group = 'Head'; line('120c0e', [(*face.front(x, 26.2+.10*abs(x), .02), 0 if abs(x) == 1.2 else .16) for x in (-1.2, -.6, 0, .6, 1.2)], Z, 7, 3)
    for g_, p0, d_ in (('Fore_1', m_(J['wrist'], 1), 1), ('Fore_-1', m_(J['wrist'], -1), -1)): sculpt.group = g_; line(cll, [(*p0, 0), (*(p0+V((d_*.8, .8, -1.2))), .42, .10), (*(p0+V((d_*1.0, 1.6, -3.0))), .40, .10), (*(p0+V((d_*.7, 1.6, -4.4))), 0)], X, 7, 3)       # loose ends
    r = finish(name, 'monsters', None, dict(Glow='Head'), {'Body': .7}, None, neck=(25.4, 2.3))
    arm_up = (-2.0, -9.0, -1.4); mv = Moves(r, .10, None, 1.8, .7, .35, .3, l=(2.0, -5.0, -9.4), rr=(-1.2, -9.4, -3.8), breath=.7, wide=.3)
    A = mv.keys('Attack', [(0, {}, 's'), (18, dict(r=(-1.6, -2.6, 9.6), rp=(-1, .2, .1), chest=(-.12, 0, -.20), hip=(0, .9, -.6)), 's'), (30, dict(r=(-1.4, -2.0, 10.0), rp=(-1, .2, .1), chest=(-.15, 0, -.24), hip=(0, 1.1, -.7)), 's'), (38, dict(r=(1.0, -10.2, -3.4), rp=(-1, .3, -.2), chest=(.34, 0, .24), hip=(0, -1.8, -1.4), fr=(-3.5, -2.4, 0, 0, 0)), 'i'), (46, dict(r=(1.4, -9.0, -6.0), rp=(-1, .3, -.2), chest=(.38, 0, .28), hip=(0, -1.9, -1.7), fr=(-3.5, -2.4, 0, 0, 0)), 'o'), (72, {}, 's')])
    mv.run([A, mv.hit()], (28, 39), marks=dict(hit_at=38/60))


# ---- SKELETON (types 41 white, 42 violet, 43 green; graphic $10): bones only, curved sword, golden buckler on the left --------------------------------------------------------------------------------------
def skeleton(name, b, bl, bd, brass, brassl, glow):
    start(hip=(1.9, .6, 12.8), knee=(2.9, -.9, 7.4), ankle=(2.7, .8, 2.2), shoulder=(4.6, .4, 20.6), elbow=(6.6, 1.4, 15.6), wrist=(6.8, -1.0, 11.0), neck=(0, .2, 22.4), waist=(0, .7, 15.4), hips=(0, .7, 13))
    sculpt.group = 'Body'
    for i in range(9): z = 13.4+1.02*i; egg(b if i % 2 else bl, (0, 1.2-.5*sin(pi*i/9), z), (.78, .74, .50), n=12, r=7); spike(bd, V((0, 1.7-.5*sin(pi*i/9), z)), V((0, 1, -.3)), .28, .9, 7)
    for i in range(6):                                    # ribs
        z = 20.6-1.05*i; w = (2.6, 3.3, 3.6, 3.5, 3.1, 2.4)[i]; d = (2.2, 2.7, 2.9, 2.8, 2.5, 1.9)[i]
        for s in sides: line(bl if i % 2 else b, [(s*.3, 1.5, z+.4, 0), (s*w*.6, 1.7, z+.5, .36), (s*w, .3, z, .36), (s*w*.86, -d*.75, z-.7, .34), (s*.9, -d-.1, z-.95, .30), (s*.2, -d-.15, z-.9, 0)], Z, 9, 4)
    line(b, [(0, -2.2, 21.2, 0), (0, -2.5, 20.8, .62, .3), (0, -3.05, 18.2, .55, .28), (0, -2.9, 16.6, .30, .2), (0, -2.8, 16.2, 0)], X, 10, 3)
    for s in sides:
        line(b, [(s*.3, -2.2, 21.1, 0), (s*2.2, -1.9, 21.6, .36), (s*4.2, -.2, 21.3, .40), (s*4.9, .3, 20.9, 0)], Z, 9, 3); line(bd, [(s*1.6, 2.0, 20.8, 0), (s*2.8, 2.1, 20.4, .9, .24), (s*2.6, 2.2, 18.6, .7, .22), (s*2.2, 2.2, 17.4, 0)], X, 9, 3)
        line(b, [(s*.3, 1.2, 13.6, 0), (s*1.6, 1.0, 14.2, .75, .4), (s*2.7, .5, 13.9, .9, .4), (s*2.3, .0, 12.6, .7, .45), (s*.9, -.8, 11.8, .45, .4), (0, -1.0, 11.8, 0)], Z, 12, 4)
        H, K, A = [m_(J[q], s) for q in ('hip', 'knee', 'ankle')]
        bone = lambda g, p, q, r_, e_: (setattr(sculpt, 'group', g), line(b, [(*(p-(q-p).normalized()*e_*.6), 0), (*p, e_), (*p.lerp(q, .14), r_), (*p.lerp(q, .5), r_*.85), (*p.lerp(q, .86), r_), (*q, e_), (*(q+(q-p).normalized()*e_*.6), 0)], Y if abs((q-p).normalized().y) < .8 else X, 11, 3))
        bone('Thigh_%d' % s, H, K, .52, .80); bone('Shin_%d' % s, K, A, .46, .74); sculpt.group = 'Shin_%d' % s; egg(bl, K+V((0, -.75, .1)), (.62, .42, .68), n=12, r=8); line(bd, [(*(K+V((s*.6, .3, -.6))), 0), (*(K+V((s*.75, .4, -1.4))), .22), (*(A+V((s*.6, .2, .8))), .20), (*(A+V((s*.5, .1, .2))), 0)], Y, 7, 2)
        S, E, W = arm_path(s); bone('Upper_%d' % s, S, E, .48, .76); bone('Fore_%d' % s, E, W, .34, .60); sculpt.group = 'Fore_%d' % s; line(bd, [(*(E+V((s*.5, .3, 0))), 0), (*(E+V((s*.55, .3, -.6))), .26), (*(W+V((s*.4, .2, .5))), .24), (*(W+V((s*.3, .1, 0))), 0)], Y, 7, 2)
        sculpt.group = 'Foot%d' % s; at = lambda x, y, z: V((A.x+s*.22*-y*.3+x, A.y+y, z))
        egg(b, at(0, .9, .9), (.7, .95, .75), n=12, r=8); egg(bl, at(0, -.3, 1.3), (.9, .9, .7), n=12, r=8)
        for j in range(4): x = -1.05+.7*j; line(b if j % 2 else bl, [(*at(x*.45, -.6, 1.2), 0), (*at(x*.6, -1.0, 1.05), .32), (*at(x*1.0, -2.6, .55), .25), (*at(x*1.1, -2.8, .5), .32), (*at(x*1.25, -4.1+.25*abs(x), .32), .24), (*at(x*1.3, -4.5+.25*abs(x), .3), 0)], X, 8, 2)
    info['foot'] = True
    sculpt.group = 'Arm1'; egg(b, V(J['elbow']), (.3, .3, .3), n=8, r=5); sculpt.group = 'Arm-1'; egg(b, m_(J['elbow'], -1), (.3, .3, .3), n=8, r=5)
    sculpt.group = 'Leg1'; egg(b, V(J['knee']), (.3, .3, .3), n=8, r=5); sculpt.group = 'Leg-1'; egg(b, m_(J['knee'], -1), (.3, .3, .3), n=8, r=5)
    info['hands'] = {}
    for s in sides:
        a, e, w = arm_path(s); n = '.L' if s > 0 else '.R'; f = (w-e).normalized(); th = V((-.25*s, -1, 0)); th = (th-f*th.dot(f)).normalized(); info['hands'][n] = (f, th)
        g = fk.fist(s, [a, e, w], th, V((s, 0, 0)), .30 if s < 0 else .10, 'Hand'+n, .62, b, bl)
        if s < 0: info['grip'] = g
    skull(b, bl, bd, glow, V((0, -.4, 25.6)), 1.0)
    sculpt.group = 'Shield'; a, e, w = arm_path(1); c = e.lerp(w, .7)+V((1.6, -.6, .2)); d = V((1, -.45, .05)).normalized()
    turned(brass, c, d, [(-.2, 0), (-.2, 2.4), (0, 3.1), (.3, 3.1), (.8, 2.2), (1.2, 1.3), (1.3, 0)], 30); ring('3a2412', c+d*.1, d, 3.1, .34, .28, 32, 8); turned(brassl, c+d*1.0, d, [(0, 1.25), (.5, 1.0), (.9, .4), (.95, 0)], 20); ring(brassl, c+d*.75, d, 2.3, .14, .12, 28, 6)
    def sword(gr, d, kn):
        w = d.cross(kn).normalized(); at = lambda q, a=0, b_=0: gr+d*q+kn*a+w*b_
        sculpt.group = 'Hilt'; line('4a2a14', [(*at(-1.9), 0), (*at(-1.7), .30), (*at(1.0), .30), (*at(1.2), 0)], w, 9, 2); line(brass, [(*at(1.2, -1.9), 0), (*at(1.0, -1.6), .34), (*at(1.15, 0), .42), (*at(1.0, 1.6), .34), (*at(1.4, 2.1), 0)], w, 9, 3); egg(brass, at(-2.0), (.45, .45, .45), n=9, r=6)
        curved(at, w, 13.5, 1.25, 7.6, 'd0d4da', '8a9098')
    r = finish(name, 'monsters', sword, dict(Shield='Fore.L', Jaw='Head'), {'Body': 1}, None, neck=(22.6, 1.5), wmetal={'Metal_': (.6, .3)}, blade=(0, 1, 0), arms_in=0.)
    mv = Moves(r, .06, ((-1.8, -5.6, -4.6), (-.15, .10, 1), (-.8, .7, -.4)), 1.3, .2, 1.0, .35, l=tuple(r.L0['.L']+V((-.6, -2.4, 2.6))), edge=(0, -1, .1), wide=.4)
    mv.run([slash(mv, 1.), mv.hit()], (20, 31), marks=dict(hit_at=31/60)); blade_check(r); blade_check(r, 'Walk', 20); blade_check(r, 'Attack', 22)


# ---- GIANT (types 57 violet, 58 brown, 59 black; graphic $1D): bull shoulders, bald head low between them, earrings, bracelets, long loincloth, club ----------------------------------------------------------------------
def giant(name, sk, skl, skd, cloth, clothd, brass, club, clubd):
    start(hip=(3.0, .9, 17.4), knee=(4.2, -1.2, 10.4), ankle=(4.2, 1.2, 3.4), shoulder=(8.4, -.6, 30.2), elbow=(11.6, .8, 23.0), wrist=(12.0, -2.2, 16.6), neck=(0, -2.4, 32.4), waist=(0, .8, 21), hips=(0, 1.0, 17.6))
    k = clay('Body', sk, [(0, 1.0, 18, 4.6, 3.9, 3.4), (0, .4, 22, 5.0, 4.3, 4.0), (0, -.2, 27.6, 7.6, 5.4, 5.2), (0, 1.6, 30.0, 7.4, 4.8, 4.2), ('s', 3.2, -3.6, 28.2, 3.7, 2.2, 2.7, (.1, 0, .2)), ('s', [(3.4, -.2, 31.6, 2.9), (8.0, -.6, 30.6, 2.9)]), ('s', 1.5, -3.6, 22.8, 1.6, 1.1, 1.2), ('s', 1.5, -3.5, 20.6, 1.6, 1.1, 1.1), ('s', 4.6, .4, 25.0, 2.0, 3.0, 4.0), [(0, -.6, 31.4, 3.4), (0, -3.0, 33.4, 3.0)]], .22, 7, 5200)
    rnd = random.Random(5); sculpt.group = 'Body'         # dark blotches of the sprite
    for t, z in ((-.9, 29.6), (.7, 30.6), (1.7, 28.4), (-1.9, 28.8), (2.6, 30.6), (-2.7, 27.2), (3.0, 26.0), (-.5, 24.6), (.95, 23.4)):
        q = V((sin(t), -cos(t), 0)); h = k.tree.ray_cast(V((0, 0, z))+q*20, -q)
        if h[0]: egg(skd, h[0]-h[1]*.12, (1.05+.4*rnd.random(), .85, .22), h[1].to_track_quat('Z', 'Y').to_euler(), 14, 7)
    line(skd, [(*k.front(0, 29.6, -.05), 0), (*k.front(0, 27.8, .0), .16), (*k.front(0, 25.6, .0), .12), (*k.front(0, 24.6, -.05), 0)], X, 7, 4)
    sculpt.group = 'Belt'; line(clothd, [(5.0*sin(t), .9-4.4*cos(t), 18.9, .75, .5) for t in (tau*i/36 for i in range(37))], Z, 10, 1)
    kilt(cloth, 18.7, 12.6, 6.4, 5.1, 1.0, jag=1.2, folds=11, dark=clothd, teeth=9)
    for sg, L in ((-1, 8.0), (1, 7.0)):                   # long tongue of cloth in front and behind
        sculpt.group = 'Flap_F' if sg < 0 else 'Flap_B'; g = [[V((x*(2.3-.25*v), 1.0+sg*(4.75+1.4*v*(1-v*.4)+.22*sin(5*x+1)*v), 18.9-L*v*1.25-.4*abs(sin(3*x))*v)) for x in (-1+2*j/14 for j in range(15))] for v in (i/12 for i in range(13))]
        patch(cloth, g, lambda a, b: .85+.15*sin(b*13)); patch(clothd, [[q-V((0, sg*.22, 0)) for q in w][::-1] for w in g], lambda a, b: .7)
    legs(sk, (3.4, 3.0, 2.2, 2.1, 1.5), 'toes', 1.2, 4, None, tris=1700)
    for s in sides:
        H, K, A = [m_(J[q], s) for q in ('hip', 'knee', 'ankle')]; d = (A-K).normalized(); sculpt.group = 'Shin_%d' % s
        for i in range(3): ring((cloth, clothd, cloth)[i], A-d*(.8+.8*i), d, 1.75+.10*i, .46, .3, 22, 8)
        a, e, w = arm_path(s); f = (w-e).normalized(); sculpt.group = 'Fore_%d' % s; ring(brass, w-f*.9, f, 1.72, .46, .32, 24, 8)
        for i in range(8): t = tau*i/8; u_ = fk.across(f); v_ = f.cross(u_); spike(brass, w-f*.9+(u_*cos(t)+v_*sin(t))*1.95, u_*cos(t)+v_*sin(t), .26, .85, 7)
        egg(skd, e.lerp(w, .35)+V((s*1.4, -.6, 0)), (.5, .8, .9), n=12, r=8)
    arms(sk, (3.3, 2.75, 2.0, 2.25, 1.5), 'fist', 1.30, .78, 'e4d2e8', .95, 2200)
    face = clay('Head', sk, [(0, -4.6, 35.4, 3.5, 3.6, 3.5), (0, -6.4, 33.2, 3.0, 2.5, 2.1), (0, -7.8, 32.2, 2.1, 1.4, 1.2), ('s', 2.0, -6.8, 34.0, 1.3, 1.1, .9), ('s', [(.5, -7.9, 36.1, .6), (1.8, -7.6, 36.4, .75), (3.0, -6.3, 36.3, .55)]), [(0, -7.7, 35.6, .55), (0, -8.8, 34.5, .95)], ('s', .75, -8.4, 34.3, .55, .55, .45), ('s', 3.6, -4.2, 34.6, .7, .9, 1.4)], .16, 5, 4200)
    sculpt.group = 'Head'; line('200c14', [(*face.front(x, 32.5+.10*x*x, .02), 0 if abs(x) == 2 else .20) for x in (-2, -1.2, -.4, .4, 1.2, 2)], Z, 7, 3)
    for s in sides: spike('f4ecd4', face.front(s*1.25, 32.45, .05), V((s*.1, -.2, 1)), .36, 1.5, 9); ring(brass, V((s*4.1, -4.4, 33.0)), V((s, -.3, 0)), .85, .20, .20, 20, 7); egg('200c14', face.front(s*.5, 34.15, -.05), (.24, .2, .16), n=8, r=5)
    egg(skd, face.front(0, 38.0, -.06)+V((0, .1, 0)), (1.1, .4, .8), n=12, r=7)
    head_eyes(((1.65, 0, 35.2), .15, -.05, .80), on=face, deep=.55, ball='f6ead0', iris='e8a020', pupil='140a08', lid=sk, rim=skd, slope=.42, open_=.24, under=-.45, size=(.55, .48, .22))
    def weapon(gr, d, kn):
        sculpt.group = 'Club'; w = d.cross(kn).normalized(); at = lambda q, a=0, b=0: gr+d*q+kn*a+w*b
        line(club, [(*at(-3.0), 0), (*at(-2.8), .85), (*at(-1.6), .78), (*at(2.0), .85), (*at(5.0), 1.25), (*at(8.5), 1.85), (*at(11.2), 2.15), (*at(12.8), 1.75), (*at(13.4), 0)], w, 18, 4)
        for i in range(9): t = tau*i*.38; q = 5.6+.8*i; R = 1.35+.10*i; v = kn*cos(t)+w*sin(t); egg(clubd, at(q)+v*R*.97, (.7, .7, .3), v.to_track_quat('Z', 'Y').to_euler(), 12, 6)
        for q in (-2.2, 1.5, 2.1): ring(clubd, at(q), d, .92, .28, .16, 18, 7)
    def flaps(group, p):
        n = 'F' if group.endswith('F') else 'B'; a = 1-step(16.2, 18.6, p.z); return {'Hips': 1-a, 'Flap'+n: a}
    r = finish(name, 'monsters', weapon, dict(Flap=flaps), {}, None, neck=(32.6, 3.2), extra=[('FlapF', V((0, -3.8, 17.6)), V((0, -5, 9)), 'Hips'), ('FlapB', V((0, 5.6, 17.6)), V((0, 6.6, 9)), 'Hips')])
    r.cloth = True
    mv = Moves(r, .10, ((-2.2, -6.4, -8.6), (-.35, -.75, .55), (-.8, .8, -.3)), 1.6, 1.0, .9, .45, lambda m, c, f: flap(r, m, 17.6, -3.8, 5.6), edge=(0, -.3, 1), wide=.4, head=.05)
    A = slash(mv, 1.4, (16, 30, 40, 48, 78)); mv.run([A, mv.hit()], (28, 41), (320, 330), marks=dict(hit_at=40/60))


# ---- GOLEM (types 146 green, 147 white, 148 gold; statues 119, 139, 163, 164; graphic $0E): boulders, arms to the ground, small horned head sunk into the breast, red eyes and maw ------------------------------------------------------
def golem(name, st, stl, std, glow, statue=False):
    start(hip=(3.0, 1.2, 11.0), knee=(4.3, -.6, 7.0), ankle=(4.4, 1.0, 2.9), shoulder=(8.4, -.6, 23.0), elbow=(11.4, .2, 15.4), wrist=(11.6, -2.6, 9.0), neck=(0, -3.0, 23.6), waist=(0, 1.0, 14.4), hips=(0, 1.2, 11.4))
    import bmesh
    red = '3a0a08'
    def stone(group, c, p, r, seed=0, rot=(0, 0, 0), n=15, edge=.13):
        """hewn block: hull of points on a rounded box, worn edges, flat sides (the inner points of every side lie in its plane, so smooth shading leaves it flat)"""
        q = random.Random(seed*13+5); bm = bmesh.new(); m3 = M.Rotation(rot[2], 3, 'Z')@M.Rotation(rot[1], 3, 'Y')@M.Rotation(rot[0], 3, 'X'); r = V(r); w = min(r)
        for i in range(n):
            z = 1-2*(i+.5)/n; t = i*2.39996+q.uniform(-.25, .25); d = V((sqrt(1-z*z)*cos(t), sqrt(1-z*z)*sin(t), z)); k = (abs(d.x)**3+abs(d.y)**3+abs(d.z)**3)**(-1/3)*q.uniform(.93, 1.05); bm.verts.new(V((d.x*r.x, d.y*r.y, d.z*r.z))*k)
        h = bmesh.ops.convex_hull(bm, input=bm.verts[:]); bmesh.ops.delete(bm, geom=[v for v in h['geom_interior'] if isinstance(v, bmesh.types.BMVert)], context='VERTS')
        bmesh.ops.dissolve_limit(bm, angle_limit=radians(17), verts=bm.verts[:], edges=bm.edges[:]); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=w*edge, segments=2, profile=.5, affect='EDGES', clamp_overlap=True)
        big = [f for f in bm.faces if f.calc_area() > w*w*.10]; bmesh.ops.inset_individual(bm, faces=big, thickness=w*.035, depth=0); bm.normal_update(); sculpt.group = group; bm.verts.ensure_lookup_table(); base_ = len(sculpt.mesh.coords)
        for v in bm.verts: nn = m3@v.normal; sculpt.vertex(V(p)+m3@v.co, c, .72+.28*max(0, min(1, nn.z*.5+.55)))
        for f in bm.faces: sculpt.mesh.faces.append(tuple(base_+v.index for v in f.verts))
        bm.free()
    # dark core that closes the gaps, on it the stones: built like Quake, broad breast, shoulders as wide as a gate, waist, heavy forearms
    clay('Body', std, [(0, 1.2, 11.6, 4.4, 3.8, 2.6), (0, .9, 15.0, 4.4, 3.8, 3.4), (0, .6, 20.4, 6.2, 4.6, 4.8), ('s', [(3.0, .2, 23.4, 3.0), (7.6, -.4, 23.0, 2.6)]), [(0, -.6, 23.4, 3.0), (0, -3.4, 24.0, 2.4)]], .26, 6, 1600)
    P_ = [('Body', stl, (s*3.05, -4.0, 20.6), (3.1, 1.9, 2.7), (.18, 0, -s*.22)) for s in sides]+[('Body', st, (s*1.75, -3.7, 16.9), (1.65, 1.3, 1.25), (0, 0, -s*.15)) for s in sides]+[('Body', stl, (s*1.65, -3.6, 14.3), (1.6, 1.25, 1.2), (0, 0, -s*.15)) for s in sides]+[('Body', std, (s*4.6, -.8, 15.6), (1.6, 2.6, 2.4), (0, s*.15, 0)) for s in sides]
    P_ += [('Body', st, (s*3.3, 4.2, 21.0), (3.3, 2.1, 3.4), (-.15, 0, s*.2)) for s in sides]+[('Body', stl, (s*2.4, 4.4, 15.6), (2.4, 1.8, 2.5), (.1, 0, s*.2)) for s in sides]+[('Body', stl, (0, 3.6, 24.3), (3.4, 2.7, 2.4), (-.35, 0, 0)), ('Body', std, (0, 5.0, 17.6), (1.0, 1.0, 3.4), (0, 0, 0)), ('Body', stl, (0, -3.2, 11.6), (2.3, 1.7, 1.5), (0, 0, 0))]+[('Body', st, (s*2.6, 3.6, 11.4), (2.6, 2.2, 2.3), (0, 0, s*.2)) for s in sides]+[('Body', st, (s*3.9, -.6, 25.0), (2.7, 2.5, 1.5), (0, s*.3, 0)) for s in sides]
    for j, (g, c, p, r_, t_) in enumerate(P_): stone(g, c, p, r_, j+1, t_)
    for s in sides:
        S, E, W = arm_path(s); H, K, A = [m_(J[q], s) for q in ('hip', 'knee', 'ankle')]; f = (W-E).normalized(); u = (E-S).normalized(); k0 = 30+(20 if s > 0 else 0)
        for g_, pts in (('Upper_%d' % s, (S, E)), ('Fore_%d' % s, (E, W)), ('Thigh_%d' % s, (H, K)), ('Shin_%d' % s, (K, A))): sculpt.group = g_; limb(std, [(*pts[0], 1.9), (*pts[0].lerp(pts[1], .5), 1.9), (*pts[1], 1.6)], 12, 2)
        stone('Upper_%d' % s, stl, S+V((s*1.0, -.1, 1.0)), (3.9, 3.8, 3.1), k0, (0, s*.35, 0), 17); stone('Upper_%d' % s, st, S.lerp(E, .60)+V((s*.3, 0, 0)), (2.6, 2.7, 2.8), k0+1, (0, -s*.25, 0)); stone('Fore_%d' % s, std, E+V((s*.2, .9, .1)), (1.9, 1.7, 1.9), k0+2)
        stone('Fore_%d' % s, stl, E.lerp(W, .30)+V((s*.2, 0, 0)), (3.3, 3.3, 2.1), k0+3, (.15, 0, 0), 16); stone('Fore_%d' % s, st, E.lerp(W, .84)+V((s*.1, 0, 0)), (3.0, 3.0, 1.9), k0+4, (.15, 0, .4), 16)
        stone('Thigh_%d' % s, st, H.lerp(K, .50)+V((s*.4, -.3, 0)), (2.9, 3.0, 2.7), k0+5, (0, s*.2, 0)); stone('Shin_%d' % s, stl, K+V((0, -1.5, .3)), (1.7, 1.2, 1.6), k0+6); stone('Shin_%d' % s, st, K.lerp(A, .62), (2.5, 2.6, 1.9), k0+7)
        g = 'Foot%d' % s; stone(g, st, (A.x, A.y-.2, 1.7), (2.5, 2.9, 1.65), k0+8)
        for j, x in enumerate((-1.75, 0, 1.75)): stone(g, stl if j % 2 else std, (A.x+x, A.y-3.4+.35*abs(x)*.6, 1.05), (1.0, 1.5, 1.05), k0+9+j, (0, 0, -x*.12), 12)
        n = '.L' if s > 0 else '.R'; g = 'Hand'+n; stone(g, st, W+f*1.7, (2.3, 2.5, 1.7), k0+12, (.15, 0, 0))
        for j in range(3): stone(g, stl if j % 2 else st, W+f*3.5+V((s*.3, 1.55-1.55*j-.4, 0)), (1.35, .85, 1.25), k0+13+j, (.15, 0, 0), 12)
        stone(g, stl, W+f*2.2+V((-s*1.9, -1.7, 0)), (.95, 1.05, 1.5), k0+16, (.3, 0, 0), 12)
        th = V((-s*.25, -1, 0)); th = (th-f*th.dot(f)).normalized(); info.setdefault('hands', {})[n] = (f, th)
        for g_, p in (('Arm%d' % s, E), ('Leg%d' % s, K)): sculpt.group = g_; egg(std, p, (.4, .4, .4), n=8, r=5)
    info['grip'] = m_(J['wrist'], -1)
    # head: a block with a heavy brow, short thin horns and a jaw that hangs open; no skull (user)
    o = V((0, -5.4, 24.6)); stone('Head', st, o+V((0, .6, .9)), (2.9, 2.7, 2.3), 81, (.12, 0, 0), 17); stone('Head', stl, o+V((0, -1.7, 1.3)), (2.7, 1.1, .85), 82, (.2, 0, 0), 14); stone('Head', stl, o+V((0, -2.1, -.1)), (.75, .8, 1.0), 83, (.2, 0, 0), 12)
    for s in sides: stone('Head', st, o+V((s*1.95, -1.4, -.8)), (1.05, 1.2, 1.0), 84+s, (0, 0, s*.3), 12); line(stl, [(*(o+V((s*1.9, .3, 2.4))), 0), (*(o+V((s*2.0, .3, 2.7))), .40), (*(o+V((s*2.8, .1, 3.8))), .27), (*(o+V((s*3.1, -.2, 5.4))), 0)], Y, 9, 3)
    egg(red, o+V((0, -1.2, -1.9)), (1.95, 1.3, 1.25), n=16, r=9)
    stone('Jaw', stl, o+V((0, -1.3, -3.5)), (2.4, 1.7, .95), 88, (-.12, 0, 0), 16)
    for s in sides: stone('Jaw', st, o+V((s*2.2, -.3, -2.5)), (.75, 1.2, 1.3), 89+s, (0, 0, 0), 12); stone('Jaw', stl, o+V((s*1.2, -2.5, -2.6)), (.38, .38, .62), 92+s, (0, 0, 0), 10, .1)
    sculpt.group = 'Glow'
    for s in sides: egg(glow, o+V((s*1.15, -2.15, .32)), (.55, .32, .30), (0, s*-.28, 0), 12, 7)
    if not statue: egg(glow, o+V((0, -1.75, -2.05)), (1.25, .9, .62), n=14, r=8)
    r = finish(name, 'monsters', None, dict(Glow='Head', Jaw='Head'), {'Body': 1, 'Head': 1, 'Hand.L': 1, 'Hand.R': 1, 'Foot1': 1, 'Foot-1': 1}, None, neck=(24.0, .1))
    if statue: return save(r, [('Stand', 60, lambda f: r.solve(r.key(hip=(0, 0, -.15), l=tuple(r.L0['.L']), lp=tuple(r.P0['.L']), r=tuple(r.L0['.R']), rp=tuple(r.P0['.R']))))])
    mv = Moves(r, .06, None, 2.2, 1.2, .8, .35, breath=.6, wide=.4)
    U = dict(l=(-2.4, -4.0, 10.6), lp=(1, .2, 0), r=(2.4, -4.0, 10.6), rp=(-1, .2, 0), chest=(-.16, 0, 0), hip=(0, .9, -.6), head=(.14, 0, 0)); D = dict(l=(-1.6, -11.4, -5.6), lp=(1, .3, .1), r=(1.6, -11.4, -5.6), rp=(-1, .3, .1), chest=(.42, 0, 0), hip=(0, -1.0, -2.6), head=(-.34, 0, 0))
    mv.run([mv.keys('Attack', [(0, {}, 's'), (22, U, 's'), (34, dict(U, chest=(-.20, 0, 0)), 's'), (42, D, 'i'), (54, D, 's'), (84, {}, 's')]), mv.hit()], (28, 43), (320, 320), marks=dict(hit_at=42/60))


# ---- QUAKE (types 167 grey, 171 gold; graphic $0A): horned skull mask, broad as a gate, left forearm a pile of stone blocks he smashes on the ground, short rod in the right --------------------------------------------------------------------------------
def quake(name, a_, al, ad, cl, cld, bone):
    start(hip=(3.4, 1.0, 17.0), knee=(5.0, -1.4, 10.6), ankle=(5.0, 1.2, 3.6), shoulder=(9.6, -.8, 30.4), elbow=(12.8, .4, 23.2), wrist=(12.8, -3.0, 17.0), neck=(0, -3.0, 33), waist=(0, .9, 21), hips=(0, 1.0, 17.4))
    k = clay('Body', a_, [(0, 1.0, 18, 5.6, 4.6, 3.6), (0, .6, 22, 6.0, 4.9, 4.2), (0, 0, 28, 8.6, 6.0, 5.6), (0, 1.8, 30.4, 8.2, 5.2, 4.4), ('s', 3.9, -4.0, 28.6, 4.0, 2.2, 3.0), ('s', [(4.0, -.4, 32, 3.1), (9.0, -.8, 31, 3.1)]), [(0, -.8, 32, 3.4), (0, -3.6, 33.6, 3.0)]], .24, 7, 5200)
    hit = lambda t, z, d: (lambda h: (h[0] if h[0] else V((sin(t)*7, -cos(t)*5, z)))+V((sin(t), -cos(t), 0))*d)(k.tree.ray_cast(V((sin(t)*24, .4-cos(t)*24, z)), V((-sin(t), cos(t), 0))))
    sculpt.group = 'Harness'
    for t0, t1 in ((-.75, .55), (.75, -.55)): line(ad, [(*hit(t0+(t1-t0)*u, 32.0-11.5*u, .25), 0 if u in (0, 1) else 1.1, .32) for u in (i/12 for i in range(13))], X, 9, 1); line(ad, [(*hit(pi+(t0+(t1-t0)*u), 32.0-11.5*u, .25), 0 if u in (0, 1) else 1.1, .32) for u in (i/12 for i in range(13))], X, 9, 1)
    turned(al, hit(0, 26.2, .3), -Y, [(0, 1.8), (.5, 1.6), (.9, .8), (1.0, 0)], 22)
    sculpt.group = 'Belt'
    for i in range(3): line((al, a_, al)[i], [(*V((6.3*sin(t), .9-5.4*cos(t), 20.0-1.05*i)), .62, .55) for t in (tau*j/40 for j in range(41))], Z, 10, 1)
    kilt(cl, 18.0, 13.2, 7.0, 5.9, 1.0, jag=.6, folds=13, dark=cld, teeth=8)
    for sg in (-1, 1):
        sculpt.group = 'Flap_F' if sg < 0 else 'Flap_B'; g = [[V((x*(2.4-.2*v), 1.0+sg*(5.9+1.2*v*(1-v*.4)+.24*sin(6*x+1)*v), 18.6-9.0*v-.3*abs(sin(4*x))*v)) for x in (-1+2*j/14 for j in range(15))] for v in (i/12 for i in range(13))]
        patch(cl, g, lambda a, b: .82+.18*sin(b*15)); patch(cld, [[q-V((0, sg*.22, 0)) for q in w][::-1] for w in g], lambda a, b: .7)
    legs(a_, (3.6, 3.1, 2.4, 2.3, 1.7), 'boot', 1.35, foot_c=al, tris=1600)
    for s in sides:
        H, K, A = [m_(J[q], s) for q in ('hip', 'knee', 'ankle')]; d = (A-K).normalized(); sculpt.group = 'Shin_%d' % s
        for i in range(4): ring((ad, al)[i % 2], K+d*(1.6+1.25*i), d, 2.45-.14*i, .58, .34, 24, 8)
        sculpt.group = 'Shin_%d' % s; egg(al, K+V((0, -1.7, .2)), (1.7, 1.1, 1.6), n=18, r=11)
        S, E, W = arm_path(s); sculpt.group = 'Plate_%d' % s; ax = V((s*.65, 0, .75)).normalized(); c = S+V((s*.8, 0, .6)); R = 4.4 if s < 0 else 4.9
        turned(al, c, ax, [(R*cos(q), R*sin(q)) for q in (pi*.60*i/12 for i in range(13))]+[(-1.6, R*.86)], 32); ring(ad, c-ax*1.3, ax, R*.95, .30, .24, 32, 8)
    arms(a_, (3.3, 2.7, 2.1, 2.2, 1.6), 'fist', 1.32, .62, al, .9, 2000)
    # the stone arm: three blocks with worn edges round upper arm, forearm and fist
    def block(group, c, x, y, z, r_, col):
        sculpt.group = group; rows = []
        for i in range(15):
            v = -1+i/7; hz = max(-1, min(1, v*1.12)); k_ = 1-max(0, abs(v)*1.12-1)*2.2-.10*max(0, abs(hz)-.8)/.2; row = []
            for j in range(32):
                t = tau*j/32; q = (abs(cos(t))**5+abs(sin(t))**5)**(-1/5); row.append(sculpt.vertex(V(c)+M.Rotation(r_, 3, 'Y')@V((x*q*cos(t)*k_, y*q*sin(t)*k_, z*hz)), col, .80+.20*(hz*.5+.5)))
            rows.append(row)
        o = V(c); rows.insert(0, [sculpt.vertex(o+M.Rotation(r_, 3, 'Y')@V((0, 0, -z*1.01)), col, .7)]); rows.append([sculpt.vertex(o+M.Rotation(r_, 3, 'Y')@V((0, 0, z*1.01)), col)]); sculpt.mesh.surface(rows)
        for a, b, h in ((.4, 1.02, .3), (-.5, 1.02, -.4), (1.02, .3, .2)): egg(ad, o+V((x*a, -y*b, z*h)), (.42, .42, .42), n=9, r=6)
    S, E, W = arm_path(1); f = (W-E).normalized()
    block('Upper_1', S.lerp(E, .60)+V((.5, 0, 0)), 4.0, 4.0, 2.7, -.25, a_); block('Fore_1', E.lerp(W, .28)+V((.4, 0, 0)), 4.5, 4.5, 2.7, -.05, al); block('Fore_1', W+f*1.2+V((.3, 0, 0)), 4.2, 4.2, 3.2, 0, a_)
    # skull mask with horns
    sculpt.group = 'Head'; o = V((0, -5.0, 35.4))
    skull(bone, al, ad, 'ff4a2a', o, 1.45)
    sculpt.group = 'Helmet'; rows = []
    for i in range(9): q = pi*.50*i/8; rows.append([sculpt.vertex(o+V((4.35*sin(q)*sin(t), .5-4.7*sin(q)*cos(t), 1.6+3.6*cos(q))), a_, .8+.2*cos(q)) for t in (tau*j/34 for j in range(34))] if i else [sculpt.vertex(o+V((0, .5, 5.2)), a_)])
    rows.append([sculpt.vertex(o+V((3.8*sin(t), .5-4.1*cos(t), 1.5)), ad, .5) for t in (tau*j/34 for j in range(34))]); sculpt.mesh.surface(rows)
    line(al, [(*(o+V((4.4*sin(t), .5-4.75*cos(t), 1.75))), .42, .30) for t in (tau*j/34 for j in range(35))], Z, 9, 1); line(al, [(*(o+V((0, -4.1, 2.0))), 0), (*(o+V((0, -3.6, 3.6))), .5), (*(o+V((0, 0, 5.4))), .5), (*(o+V((0, 4.0, 4.0))), .5), (*(o+V((0, 5.1, 2.0))), 0)], X, 9, 4)
    for s in sides: line(bone, [(*(o+V((s*3.7, .4, 2.8))), 0), (*(o+V((s*4.2, .4, 3.0))), 1.05), (*(o+V((s*6.2, .1, 3.9))), .85), (*(o+V((s*6.9, -.4, 6.4))), .5), (*(o+V((s*6.2, -.8, 8.2))), 0)], Y, 13, 4); ring(ad, o+V((s*4.4, .4, 3.05)), V((s, 0, .3)), 1.1, .26, .2, 18, 7)
    def rod(gr, d, kn):
        w = d.cross(kn).normalized(); at = lambda q: gr+d*q; sculpt.group = 'Metal_Rod'; line(ad, [(*at(-4.2), 0), (*at(-4.0), .60), (*at(5.0), .60), (*at(5.2), 0)], w, 12, 2)
        for q in (-4.2, 5.4): egg(al, at(q), (1.15, 1.15, 1.15), n=16, r=10)
        for q in (-2.6, 3.4): ring(al, at(q), d, .68, .3, .2, 16, 7)
    def flaps(group, p):
        n = 'F' if group.endswith('F') else 'B'; a = 1-step(16.0, 18.4, p.z); return {'Hips': 1-a, 'Flap'+n: a}
    r = finish(name, 'monsters', rod, dict(Harness='Chest', Flap=flaps, Glow='Head', Jaw='Head'), {}, None, neck=(33, 3.2), wmetal={'Metal_': (.4, .45)}, extra=[('FlapF', V((0, -4.8, 17.6)), V((0, -5, 9)), 'Hips'), ('FlapB', V((0, 6.6, 17.6)), V((0, 6.6, 9)), 'Hips')])
    mv = Moves(r, .08, ((-1.8, -7.0, -9.0), (.55, -.80, .10), (-.8, .8, -.3)), 1.8, 1.3, .8, .55, lambda m, c, f: flap(r, m, 17.6, -4.8, 6.6), edge=(0, -.3, 1), wide=.4)
    U = dict(l=(-4.2, -6.8, 11.4), lp=(1, .2, .2), g=(-1.6, -8.0, -3.0), d=(.3, -.9, .3), chest=(-.16, 0, .16), hip=(0, 1.0, -.8), head=(.12, 0, -.1)); D = dict(l=(-3.6, -12.4, -6.8), lp=(1, .3, .1), g=(-2.4, 2.0, -9.6), d=(.2, -.9, -.2), chest=(.40, 0, -.10), hip=(0, -2.2, -3.6), fr=(-5.4, 4.0, 0, -.2, -.2), fl=(5.4, -3.6, 0, 0, 0), head=(-.30, 0, .1))
    mv.run([mv.keys('Attack', [(0, {}, 's'), (24, U, 's'), (38, dict(U, chest=(-.2, 0, .18)), 's'), (46, D, 'i'), (60, D, 's'), (94, {}, 's')]), mv.hit()], (32, 47), (330, 330), marks=dict(hit_at=46/60))


# ---- UNICORN WARRIOR (types 38 blue, 39 red, 40 green; graphic $1A): long horse face with one horn, wild dark mane, scale shield like a wing on the left, sword, blue legs, mail skirt ------------------------------------------------------------------------------------
def unicorn(name, sk, skl, skd, mane_, manel, arm_, arml, armd, brass):
    start(hip=(2.4, .8, 14.6), knee=(3.5, -1.8, 9.0), ankle=(3.4, 1.8, 3.4), shoulder=(5.6, .2, 23.6), elbow=(7.8, 1.2, 18), wrist=(8.0, -1.8, 13.2), neck=(0, -.6, 25.8), waist=(0, .6, 17), hips=(0, .8, 14.6))
    k = clay('Body', sk, [(0, .8, 15, 3.3, 2.8, 2.5), (0, .6, 18, 3.3, 2.7, 2.8), (0, .2, 22, 5.2, 3.7, 3.8), (0, 1.0, 23.6, 4.4, 3.1, 2.6), ('s', [(2.6, .1, 24.6, 2.0), (5.4, .2, 23.8, 1.9)]), [(0, .2, 24.4, 2.8), (0, -.6, 27.4, 2.5), (0, -1.4, 29.4, 2.3)]], tris=3000)
    hit = lambda t, z, d: (lambda h: (h[0] if h[0] else V((sin(t)*4.6, -cos(t)*3.6, z)))+V((sin(t), -cos(t), 0))*d)(k.tree.ray_cast(V((sin(t)*16, .4-cos(t)*16, z)), V((-sin(t), cos(t), 0))))
    sculpt.group = 'Metal_Chest'
    for i in range(5): z = 23.6-1.35*i; line((arm_, arml)[i % 2], [(*hit(t, z-.4*max(0, cos(t)), .22), .82, .34) for t in (tau*j/36 for j in range(37))], Z, 10, 1)
    sculpt.group = 'Belt'; line(armd, [(3.9*sin(t), .75-3.4*cos(t), 16.4, .7, .4) for t in (tau*i/34 for i in range(35))], Z, 10, 1); egg(brass, (0, -2.9, 16.4), (.95, .32, .8), n=16, r=9)
    kilt(arm_, 16.2, 11.0, 5.2, 4.1, .8, jag=.5, folds=13, dark=armd, teeth=9)
    legs(sk, (2.3, 1.85, 1.25, 1.15, .80), None, tris=1300)
    for s in sides:
        A = m_(J['ankle'], s); K = m_(J['knee'], s); sculpt.group = 'Foot%d' % s        # hoof
        turned(armd, (A.x, A.y-.9, 0), V((0, -.18, 1)), [(0, 0), (0, 2.45), (.35, 2.50), (2.1, 1.75), (2.4, 1.1), (2.4, 0)], 24)
        with Skin(.12, 5, 600): limb(sk, [(*(A+Z*.5), .95), (A.x, A.y-.4, 1.9, 1.15), (A.x, A.y-.9, 1.5, 1.2)], 14)
        for i in range(9): t = pi*.15+pi*1.7*i/8; q = V((sin(t), -cos(t), 0)); line(manel if i % 2 else mane_, [(*(A+q*.7+Z*.6), 0), (*(A+q*1.25-Z*.6), .42, .24), (*(A+q*1.95+V((0, -.6, -2.2))), 0)], fk.across(q), 7, 3)
        d = (A-K).normalized(); sculpt.group = 'Shin_%d' % s; ring(arm_, K+d*1.6, d, 1.55, .5, .28, 20, 8)
    arms(sk, (2.0, 1.7, 1.35, 1.45, 1.0), 'fist', .92, .40, 'c8c8d0')
    for s in sides:                                       # both arms: long guards of overlapping steel scales from the shoulder to below the elbow (sprite; no shield)
        S, E, W = arm_path(s); f = (W-E).normalized(); sculpt.group = 'Fore_%d' % s; ring(brass, W-f*.8, f, 1.25, .55, .30, 20, 8)
        sculpt.group = 'Upper_%d' % s; ax = (E-S).normalized(); o1 = (V((s, 0, .25))-ax*V((s, 0, .25)).dot(ax)).normalized(); o2 = ax.cross(o1).normalized(); o2 = -o2 if o2.y > 0 else o2
        at_ = lambda v, q: S+ax*(-2.7+10.6*v)+(o1*cos(q)+o2*sin(q))*(3.4*sin(pi*min(1, .16+v*.62))**.6+.5*v)+o1*.3
        g = [[at_(v, q) for q in (-1.55+3.1*j/16 for j in range(17))] for v in (i_/14 for i_ in range(15))]; patch(armd, g if s < 0 else [w_[::-1] for w_ in g], lambda a_, b_: .8); patch(armd, [[p_-(p_-S-ax*(p_-S).dot(ax)).normalized()*.3 for p_ in w_] for w_ in (g if s > 0 else [w_[::-1] for w_ in g])], lambda a_, b_: .5)
        for i_ in range(8):
            v = .02+.128*i_; m_n = 6 if i_ % 2 else 7
            for j in range(m_n):
                q = -1.42+2.84*(j+.5)/m_n; p0, p1, p2 = at_(v, q), at_(min(1, v+.10), q), at_(min(1.04, v+.20), q); n_ = (o1*cos(q)+o2*sin(q)).normalized()
                line((arm_, arml, arm_)[(i_+2*j) % 3], [(*(p0+n_*.02), 0), (*(p0.lerp(p1, .5)+n_*.16), .72, .16), (*(p1+n_*.24), .74, .18), (*(p2.lerp(p1, .3)+n_*.30), .42, .15), (*(p2+n_*.30), 0)], n_.cross(p2-p0), 8, 2)
    face = clay('Head', sk, [(0, -2.6, 30.6, 2.6, 2.9, 2.6), [(0, -4.0, 30.0, 2.0), (0, -6.8, 28.0, 1.55), (0, -8.8, 26.6, 1.35)], (0, -9.4, 26.3, 1.35, 1.1, 1.1), (0, -7.4, 25.8, 1.0, 2.0, .7), ('s', 1.6, -4.4, 29.4, .9, 1.4, 1.1), ('s', 1.3, -4.9, 31.3, .7, .8, .45)], .13, 5, 3400)
    sculpt.group = 'Head'
    for s in sides:
        egg('140c10', (s*.62, -10.3, 26.7), (.28, .22, .34), n=9, r=6); line('140c10', [(0, -10.35, 25.75, 0), (s*.9, -9.7, 25.75, .10), (s*1.3, -8.0, 26.3, .09), (s*1.35, -7.0, 26.9, 0)], Z, 6, 3)
        for i in range(4): egg('ece4cc', (s*(.2+.30*i), -10.15+.28*i, 25.8), (.15, .16, .22), n=7, r=5)
        line(sk, [(s*1.5, -1.8, 32.4, 0), (s*1.8, -1.7, 33.0, .75, .36), (s*2.4, -1.5, 34.6, .55, .25), (s*2.7, -1.4, 35.8, 0)], Y, 11, 3)
    head_eyes(((1.55, 0, 30.3), .75, .05, .74), on=face, deep=.5, ball='2a1014', iris='ff3a5a', pupil='ffe0e8', lid=sk, rim=skd, slope=.42, open_=.22, under=-.5, size=(.62, .56, .22), glint=False)
    sculpt.group = 'Horn_'; a, b = V((0, -4.9, 32.0)), V((0, -13.6, 35.6)); d = (b-a).normalized(); line('e8e2d0', [(*(a-d*.5), 0), (*a, .85), (*a.lerp(b, .5), .5), (*a.lerp(b, .9), .14), (*b, 0)], X, 14, 3)
    e1 = fk.across(d); e2 = d.cross(e1); line('b4a888', [(*(a.lerp(b, u)+(e1*cos(u*22)+e2*sin(u*22))*.84*(1-u)), .12*(1-u)+.02, .10*(1-u)+.02) for u in (i/44 for i in range(44))], d, 6, 1)
    sculpt.group = 'Hair'; rnd = random.Random(2)
    for L in range(3):                                    # a mane down to the middle of the back, wider than the head
        for i in range(15):
            u = i/14; q = -1.75+3.5*u+.10*(L % 2); c_ = cos(q); r0 = 1.5-.35*L; p = V((r0*sin(q)*1.25, -2.4+2.4*max(0, c_)-.5*L*0, 33.2+.25*L-.5*abs(sin(q)))); drop = (19.0+7.5*(1-max(0, c_))+1.6*rnd.random()-1.2*(L == 0)); w_ = V((sin(q)*1.05, .25+c_, 0)).normalized()
            pts = [p-Z*.4, p+w_*1.6+Z*(1.0+.4*L), p+w_*(3.2+.35*L)-Z*1.6, V((p.x, p.y, 0))+w_*(4.3+.35*L)+Z*(p.z*.45+drop*.55), V((p.x, p.y, 0))+w_*(4.5+.5*L)+Z*(p.z*.18+drop*.82), V((p.x, p.y, 0))+w_*(4.9+.6*L)+Z*drop]
            line((mane_, manel, mane_, blend(mane_, manel, .5))[(i+L) % 4], [(*pts[0], 0), (*pts[1], 1.05, .55), (*pts[2], 1.15, .58), (*pts[3], 1.0, .5), (*pts[4], .62, .36), (*pts[5], 0)], w_.cross(Z), 9, 3)
    for i in range(5): x = -1.0+.5*i; line(manel if i % 2 else mane_, [(x*.6, -2.8, 33.2, 0), (x, -4.0, 34.0, .55, .35), (x*1.5, -5.4, 32.8, .42, .25), (x*1.8, -6.0, 31.0, 0)], X, 8, 3)
    def sword(gr, d, kn):
        w = d.cross(kn).normalized(); at = lambda q, a=0, b_=0: gr+d*q+kn*a+w*b_
        sculpt.group = 'Hilt'; line('3a2014', [(*at(-2.0), 0), (*at(-1.9), .38), (*at(1.4), .38), (*at(1.6), 0)], w, 9, 2); line(brass, [(*at(1.7, -2.3), 0), (*at(1.5, -2.0), .36), (*at(1.5, 2.0), .36), (*at(1.7, 2.3), 0)], w, 9, 2); egg(brass, at(-2.3), (.6, .6, .6), n=10, r=7)
        for b_ in (-.9, 0, .9): line(brass, [(*at(1.6, -1.3, b_*1.1), 0), (*at(1.4, -1.9, b_*1.3), .34), (*at(-.3, -2.35, b_*1.3), .32), (*at(-1.9, -1.4, b_*.8), .30), (*at(-2.3, -.2, b_*.2), 0)], w, 8, 4)      # golden basket round the fingers
        sculpt.group = 'Metal_Blade'
        for sg in (1, -1):
            for c0, a0, a1, h0, h1 in (('9aa0aa', 0, .5, .26, .22), ('e6eaf0', .5, 1, .22, 0)):
                for sd in (1, -1):
                    P = [(at(q, sd*W*a0, sg*h0*(W > 0)), at(q, sd*W*a1, sg*h1*(W > 0))) for q, W in ((1.7, .95), (8, .90), (14, .75), (16.4, .45), (17.6, 0))]; A_ = [(sculpt.vertex(x, c0), sculpt.vertex(y, c0)) for x, y in P]
                    for x, y in zip(A_, A_[1:]): sculpt.mesh.faces.append((x[0], x[1], y[1], y[0]))
    r = finish(name, 'monsters', sword, dict(Metal_Chest='Chest', Hair=lambda g, p: (lambda q: {'Head': q, 'Chest': 1-q})(step(23.5, 29.5, p.z))), {}, {'Metal_': (.5, .4)}, neck=(26.4, 2.4), wmetal={'Metal_': (.6, .28)}, blade=(0, 1, 0))
    mv = Moves(r, .07, ((-1.6, -6.0, -7.0), (-.10, -.55, .85), (-.8, .7, -.4)), 1.0, .4, .8, .5, l=tuple(r.L0['.L']+V((-.4, -2.2, 1.4))), edge=(0, -.4, -1), wide=.4)
    mv.run([slash(mv, 1.05), mv.hit()], (20, 31), marks=dict(hit_at=31/60))      # over the head, as frame 3/4 of the sprite


if __name__ == '__main__':
    go('Knight_Gold', knight, 'd99a34', 'ffd98a', '8a5a18', '3a2410', '2f58d8', '8a9cf8', '35b0c0')
    go('Knight_White', knight, 'a4a6ac', 'e4e6ea', '66686e', '26262c', 'c0221c', 'f0584a', 'e8862a')
    go('Knight_Teal', knight, '3f9a7e', '8ed8bc', '1f5a4a', '10261f', 'c0a45a', 'f0dc9a', 'e8862a')
    go('Ninja_Black', ninja, '26454a', '3f6468', '142a2e', '2f5a34', 'a87a52', 'c99a70', '2f6a3a')
    go('Ninja_Red', ninja, 'b0201c', 'd84a3a', '5a1410', '2a6ab0', '8a8c90', 'c4c6ca', '2a6ab0')
    go('Ninja_Violet', ninja, '6a3cc0', '9468e8', '34186a', '9468e8', 'd8486a', 'f49ab0', 'd8486a')
    go('Lizard_Green', lizard, '41703a', '6f9a52', '274a22', 'b9bf92', '8a5426', 'c0904a', '4a2a12')
    go('Lizard_Red', lizard, 'b03a1e', 'dc6a44', '6a1c0c', 'e4c4a4', '5a5a60', '9a9aa0', '2c2c32')
    go('Lizard_Blue', lizard, '5c64a0', '8a92cc', '30365e', 'c0c4dc', '8a5426', 'c0904a', '4a2a12')
    go('Mummy_White', mummy, 'c4c2ba', '8a8880', 'e6e4dc', '5a9068', 'ff3a5a')
    go('Mummy_Green', mummy, '3f9a6a', '1f5a3c', '8ad8a8', 'a8622a', 'ffb02a')
    go('Mummy_Red', mummy, 'b8582a', '6a2810', 'e89a5a', '8a5ad8', '4ad0ff')
    go('Skeleton_White', skeleton, 'c2bca8', 'e6e0cc', '8c8672', 'c9862a', 'f4c04a', 'ff4a2a')
    go('Skeleton_Violet', skeleton, '8a5ac4', 'b48ae8', '4a2c7c', 'b84028', 'e8705a', 'ffd84a')
    go('Skeleton_Green', skeleton, '3a8a74', '6cc4a8', '1a4e42', '2a70c8', '7ac0ff', 'ff4a2a')
    go('Giant_Violet', giant, '8a3cc0', 'b474e0', '4a1c74', '3f7a62', '1f4a3c', 'e0982a', 'd9a03a', '3f6a58')
    go('Giant_Brown', giant, 'a0643c', 'cc9468', '5a341c', '4a7a4a', '28482a', 'd9a03a', '8a8a3a', '4c4e1c')
    go('Giant_Black', giant, '6a6a70', '9c9ca4', '34343a', 'd8364f', '84162c', 'e0982a', 'ec6426', '8a2c10')
    go('Golem_Green', golem, '2a8464', '52b08c', '14493a', 'ff3a20')
    go('Golem_White', golem, 'b0a4a0', 'd8cec8', '6c6260', 'ff5a20')
    go('Golem_Gold', golem, 'c08a26', 'ecbc58', '6e4a10', 'ff3a20')
    go('Quake_Grey', quake, '8b8e96', 'bcbfc6', '3c3e46', '9a7c5a'*0+'74767e', '44464e', 'e8e2d0')
    go('Quake_Gold', quake, 'd8a468', 'f6d8a4', '8a5a2c', 'f0d0a0', '9a6a3a', 'fff0d0')
    go('Unicorn_Blue', unicorn, '5a86cc', '8ab4f0', '2c4a80', '3a3a44', '8a8a96', '7a7c84', 'b0b2ba', '3a3c44', 'c98a2a')
    go('Unicorn_Red', unicorn, 'd0401c', 'f4754a', '7a1c0a', '8a3c18', 'd87a3c', 'c06a30', 'eca058', '5a2c10', '3a9a62')
    go('Unicorn_Green', unicorn, '76b030', 'a8dc60', '3f6816', '8a4c1c', 'd08a40', 'a86a2c', 'd89c50', '5a3414', 'b8501c')
