"""manual_monsters2.py - the eight enemies of page 22 of the American manual (user 2026-12-23): unicorn, ninja, mummy, taurus golem (this half), ghost, chest mimic, reaper (= Hood_Mage), specter.
Form from the drawing, colours and back from the sprite; same kit and callers as manual_monsters.py.  Drawing: ~/Project-Friday-Test/figuren_vorlagen/monster_handbuch_s22.jpg"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1]/'lib')]
from math import atan2
from monsters_base import *
from manual_monsters import I, lay, bandage, skull2
F = 'monsters'


def seat(tree, c, q, lift=0., reach=30):
    """point of the surface seen from outside in direction q from c"""
    q = V(q).normalized(); h = tree.ray_cast(V(c)+q*reach, -q)[0]; return (h if h else V(c)+q*2)+q*lift


def tile(c, a, b, d, e, n, h, edge=.16):
    """one plate of armour on the corners a b d e (round), raised by h with a worn edge"""
    m = (a+b+d+e)/4; low = [a, b, d, e]; f = sculpt.mesh.faces; r0, r1, r2 = [[sculpt.vertex(p.lerp(m, k)+n*z, c, g) for p in low] for k, z, g in ((.03, -.06, .62), (.05, h*.75, .86), (edge, h, 1.))]
    for x, y in ((r0, r1), (r1, r2)):
        for i in range(4): f.append((x[i], x[(i+1) % 4], y[(i+1) % 4], y[i]))
    f.append(tuple(r2))


# ---- UNICORN (types 38 to 40): thick arched neck, horse head bowed before the breast, thin horn, bristling crest and long mane, leaf shaped shells of plates on both shoulders, thin sabre with a round cup --------------------------
def unicorn(name, sk, skl, skd, mane_, manel, arm_, arml, armd, brass):
    start(hip=(2.7, 1.2, 14.8), knee=(4.1, -2.0, 9.2), ankle=(3.9, 2.0, 3.4), shoulder=(6.2, -1.2, 24.0), elbow=(8.7, .0, 18.2), wrist=(8.9, -3.0, 13.2), neck=(0, -1.4, 26.0), waist=(0, .9, 17), hips=(0, 1.0, 14.8)); cloth = blend(arm_, 'f0ece0', .25)
    k = clay('Body', sk, [(0, 1.1, 15, 3.5, 3.0, 2.6), (0, .8, 18, 3.6, 3.0, 2.9), (0, -.8, 21.8, 5.5, 4.4, 4.1, (.25, 0, 0)), (0, .8, 23.6, 4.9, 3.6, 3.0, (.35, 0, 0)), ('s', [(2.6, -.6, 25.0, 2.1), (5.9, -1.1, 24.2, 2.0)]), [(0, .4, 24.4, 3.3), (0, -1.6, 27.6, 3.1)]], tris=3400)
    hit = lambda t, z, d: (lambda h: h+V((sin(t), -cos(t), 0))*d if h else V((sin(t)*5, -.6-cos(t)*4, z)))(k.tree.ray_cast(V((sin(t)*16, -.4-cos(t)*16, z)), V((-sin(t), cos(t), 0)))[0])
    sculpt.group = 'Metal_Chest'; n = 44                  # smooth breast plate with a rim, bands below it (sprite)
    sculpt.mesh.surface([[sculpt.vertex(hit(tau*j/n, z-.7*max(0, cos(tau*j/n))*(z < 20), d), arm_, g) for j in range(n)] for z, d, g in ((19.9, .05, .6), (19.9, .42, .86), (21.4, .46, .94), (22.8, .46, 1.), (23.9, .40, 1.), (23.9, .05, .7))])
    for z, w_ in ((19.95, .40), (23.85, .34)): line(arml, [(*hit(t, z-.7*max(0, cos(t))*(z < 20), .48), w_, .26) for t in (tau*j/n for j in range(-1, n+2))], Z, 9, 1)
    for i, z in enumerate((18.7, 17.6)): line((armd, arm_)[i], [(*hit(t, z-.5*max(0, cos(t)), .20), .66, .32) for t in (tau*j/n for j in range(-1, n+2))], Z, 9, 1)
    q = [V(hit(0, z, .50)) for z in (23.4, 22.4, 21.2, 20.0)]; line(arml, [(*q[0], 0), (*q[1], .16), (*q[2], .16), (*q[3], 0)], X, 7, 3)
    sculpt.group = 'Belt'
    for i, (z, w_) in enumerate(((16.6, .66), (15.7, .62), (14.8, .66))): line((cloth, blend(cloth, armd, .4), cloth)[i], [((4.0+.22*i)*sin(t), 1.0-(3.5+.22*i)*cos(t), z+.40*sin(t+.8*i)-.45*cos(t), w_, .44) for t in (tau*j/36 for j in range(-1, 38))], Z, 10, 1)
    kilt(cloth, 15.0, 10.2, 5.5, 4.6, 1.1, jag=.4, folds=8, dark=armd, teeth=5)
    legs(sk, (3.0, 2.4, 1.35, 1.25, .82), None, tris=1400)
    for s in sides:
        A = m_(J['ankle'], s); K = m_(J['knee'], s); sculpt.group = 'Foot%d' % s; tn = M.Rotation(s*.25, 3, 'Z')
        turned(blend(mane_, 'c8c0b0', .35), (A.x, A.y-1.1, 0), V((0, -.22, 1)), [(0, 0), (0, 2.75), (.35, 2.85), (2.2, 2.0), (2.7, 1.2), (2.7, 0)], 26)
        with Skin(.12, 5, 600): limb(sk, [(*(A+Z*.5), .92), (A.x, A.y-.5, 2.2, 1.25), (A.x, A.y-1.0, 1.9, 1.35)], 14)
        for i in range(13): t = tau*i/13; q = V((sin(t), -cos(t), 0)); line((mane_, manel, blend(mane_, manel, .5))[i % 3], [(*(A+q*.6+Z*.7), 0), (*(A+q*1.30-Z*.5), .50, .28), (*(A+q*2.3+V((0, -.7, -2.0))), 0)], fk.across(q), 7, 3)          # tufts over the hoof
    arms(sk, (2.2, 1.85, 1.4, 1.55, 1.02), 'fist', .95, .38, 'c8c8d0')
    for s in sides:
        S, E, W = arm_path(s); f = (W-E).normalized(); sculpt.group = 'Fore_%d' % s
        for i in range(3): ring((brass, armd, brass)[i], W-f*(.9+.62*i), f, 1.26+.06*i, .32, .26, 20, 8)
        # shell: big rectangular plates on a leaf that starts on the shoulder and stands off behind the arm (both arms: user)
        sculpt.group = 'Upper_%d' % s; ax = V((s*.36, .42, -.83)).normalized(); o1 = (V((s, .55, .55))-ax*V((s, .55, .55)).dot(ax)).normalized(); o2 = ax.cross(o1).normalized(); o2 = -o2 if o2.y > 0 else o2; top = S+V((-s*.9, .3, 2.6))
        wide = lambda v: 1.28*(min(1, .55+v*1.6) if v < .3 else 1-max(0, (v-.45)/.55)**1.7*.94); at_ = lambda v, q, l=0.: top+ax*(12.2*v)+(o1*cos(q*wide(v))+o2*sin(q*wide(v)))*(3.7+.6*sin(pi*v)+l)-o1*(1.4*v*v)
        g = [[at_(v, q) for q in (-1+2*j/12 for j in range(13))] for v in (i/18 for i in range(19))]; order = [w_[::-s] for w_ in g]; patch(armd, order, lambda a_, b_: .75); patch(armd, [[p-(o1*.30) for p in w_][::-1] for w_ in order], lambda a_, b_: .45)
        rows_ = 7
        for i in range(rows_):
            v0, v1 = i/rows_, (i+1)/rows_; m = 4 if wide((v0+v1)/2) > .7 else 3 if wide((v0+v1)/2) > .35 else 1
            for j in range(m):
                q0, q1 = -1+2*j/m, -1+2*(j+1)/m; c = [at_(v0, q0), at_(v0, q1), at_(v1, q1), at_(v1, q0)]; c = c if s < 0 else c[::-1]; nn = (o1*cos((q0+q1)/2*wide(v0))+o2*sin((q0+q1)/2*wide(v0))).normalized(); tile((arm_, arml, blend(arm_, arml, .5))[(i+2*j) % 3], *c, nn, .34)
        rim = [w_[0] for w_ in g]+[w_[-1] for w_ in g[::-1]]; rim = rim+rim[:2]; line(arml, [(*p, .30, .30) for p in rim], o1, 8, 2)
    # neck and head
    face = clay('Head', sk, [[(0, -.4, 26.2, 3.2), (0, -2.8, 29.6, 3.05), (0, -5.6, 31.0, 2.7), (0, -7.8, 30.4, 2.3)], (0, -8.0, 29.6, 2.2, 2.2, 2.1), [(0, -8.6, 28.9, 1.95), (0, -10.0, 26.8, 1.45), (0, -10.9, 25.2, 1.28), (0, -11.2, 24.6, 1.20)], [(0, -6.6, 27.8, 1.75), (0, -8.6, 25.8, 1.15), (0, -10.0, 24.4, .92)], ('s', 1.30, -7.3, 28.1, 1.05, 1.7, 1.6), ('s', [(1.0, -9.8, 30.3, .5), (1.75, -9.0, 30.5, .62), (2.1, -7.8, 30.1, .45)]), ('s', .62, -11.7, 25.3, .55, .55, .60)], .13, 5, 4200)
    sculpt.group = 'Head'; side = lambda s, y, z, l=.03: (lambda h: (h+V((s*l, 0, 0))) if h else V((s*1.1, y, z)))(face.tree.ray_cast(V((s*20, y, z)), V((-s, 0, 0)))[0])
    for s in sides:
        egg('140c10', V((s*.86, -12.0, 25.25)), (.24, .22, .36), (0, s*.4, 0), 10, 7); q = [side(s, y, z) for y, z in ((-12.1, 24.05), (-11.0, 24.35), (-9.6, 25.3), (-8.6, 26.3))]; line('140c10', [(*q[0], 0), (*q[1], .10), (*q[2], .10), (*q[3], 0)], Z, 6, 4)
        line(sk, [(s*1.3, -6.4, 31.8, 0), (s*1.6, -6.3, 32.6, .85, .42), (s*2.3, -6.0, 34.2, .70, .30), (s*2.9, -5.6, 36.0, 0)], Y, 12, 4); line(skd, [(s*1.55, -6.75, 32.5, 0), (s*2.25, -6.35, 34.0, .38, .12), (s*2.75, -5.85, 35.4, 0)], Y, 7, 3)
    head_eyes(((1.80, 0, 29.35), .85, -.05, .72), on=face, deep=.45, ball='2a1014', iris='ff3a5a', pupil='ffe0e8', lid=sk, rim=skd, slope=.44, open_=.18, under=-.5, size=(.62, .56, .22), glint=False)
    sculpt.group = 'Horn_'; a = face.front(0, 30.9)+Y*.3; d = V((0, -.86, .52)).normalized(); b = a+d*9.6; line('ece6d4', [(*(a-d*.5), 0), (*a, .72), (*a.lerp(b, .5), .40), (*a.lerp(b, .9), .12), (*b, 0)], X, 14, 3); e1 = fk.across(d); e2 = d.cross(e1)
    line('b4a888', [(*(a.lerp(b, u)+(e1*cos(u*24)+e2*sin(u*24))*.70*(1-u)), .10*(1-u)+.02, .09*(1-u)+.02) for u in (i/44 for i in range(44))], d, 6, 1)
    sculpt.group = 'Hair'; rnd = random.Random(2); path = [V(q) for q in sculpt.spline([(0, -8.6, 31.6), (0, -6.6, 33.2), (0, -3.8, 33.0), (0, -.8, 31.0), (0, 1.6, 28.0), (0, 3.2, 25.0)], 10)]
    for i in range(48):                                   # crest that bristles along the arch of the neck
        u = i/47*(len(path)-2); q = int(u); p = path[q].lerp(path[q+1], u-q); tg = (path[q+1]-path[q]).normalized(); up_ = X.cross(tg); up_ = up_ if up_.dot(p-V((0, -3, 27))) > 0 else -up_; x = (-1, 0, 1)[i % 3]*.55; L = 1.9+.9*rnd.random(); dr = (up_+tg*.45+X*x*.5).normalized()
        line((mane_, manel, mane_, blend(mane_, manel, .5))[i % 4], [(*(p+X*x-up_*1.0), 0), (*(p+X*x+dr*.1), .62, .34), (*(p+X*x+dr*L*.6), .44, .24), (*(p+X*x+dr*L+tg*.7), 0)], tg, 7, 3)
    for L in range(2):                                    # long mane (sprite, user) that falls from it down to the middle of the back
        for i in range(17):
            u = .18+.74*i/16; q = u*(len(path)-2); a_ = int(q); p = path[a_].lerp(path[a_+1], q-a_); s = 1 if (i+L) % 2 else -1; out = 2.9+.5*L+.5*rnd.random(); low_ = 18.6+6.5*(1-u)+1.8*rnd.random()
            pts = [p+V((s*.3, 0, -.3)), p+V((s*1.7, .6, .35)), p+V((s*(out+.3), 1.4, -2.4)), V((s*(out-.2), max(p.y+2.6, 3.4+1.2*u), (p.z+low_)*.5)), V((s*(1.4+1.6*rnd.random()), max(p.y+4.0, 5.2), low_))]
            line((manel, mane_, blend(mane_, manel, .5), mane_)[(i+L) % 4], [(*pts[0], 0), (*pts[1], .85, .42), (*pts[2], 1.0, .46), (*pts[3], .80, .38), (*pts[4], 0)], V((0, 1, .2)), 9, 4)
    def sword(gr, d, kn):
        w = d.cross(kn).normalized(); at = lambda q, a=0, b_=0: gr+d*q+kn*a+w*b_
        sculpt.group = 'Hilt'; line('3a2014', [(*at(-2.3), 0), (*at(-2.1), .36), (*at(1.6), .36), (*at(1.8), 0)], w, 9, 2); egg(brass, at(-2.5), (.62, .62, .62), n=12, r=8)
        c = at(1.0, .5); turned(brass, c, d, [(1.75, 0), (1.70, .9), (1.30, 1.75), (.55, 2.25), (-.35, 2.35), (-.45, 2.22), (.40, 2.05), (1.10, 1.55), (1.40, .8), (1.45, 0)], 30); ring(blend(brass, 'fff0c0', .4), c-d*.35, d, 2.32, .20, .20, 30, 7)          # round cup round the hand
        line(brass, [(*at(.4, 2.6), 0), (*at(-.4, 2.55), .30, .22), (*at(-1.6, 1.9), .28, .22), (*at(-2.5, .2), 0)], w, 8, 4); curved(at, w, 20.0, 1.25, 8.6, 'e6eaf0', '9aa0aa', 2.6)
    info['like'] = (28, 12); info['face'] = (0, -7, 29.5); info['facew'] = 19
    r = finish(name, F, sword, dict(Metal_Chest='Chest', Hair=lambda g, p: (lambda q: {'Head': q, 'Chest': 1-q})(step(22.5, 29.5, p.z))), {}, {'Metal_': (.45, .42)}, neck=(26.4, 3.0), wmetal={'Metal_': (.55, .32)}, blade=(0, 1, 0))
    mv = Moves(r, .10, ((-1.4, -5.8, -5.8), (-.12, -.30, .95), (-.8, .7, -.4)), 1.0, .4, .8, .5, l=tuple(r.L0['.L']+V((-.2, -1.6, 1.0))), edge=(0, -1, .1), wide=.8, low=.7)
    mv.run([slash(mv, 1.05), thrust(mv, up=.66), mv.hit()], (20, 31), marks=dict(hit_at=31/60)); blade_check(r); blade_check(r, 'Attack', 22); wrist(r, 'Lunge', (7, 13, 20, 30))


# ---- NINJA (types 23 to 25): crouched in a loose dark robe, small smooth skull for a mask, spiked bowl on the crown, bone balls on the knees, bone toe caps, wound forearms, very long thin sword --------------------------------------
def ninja(name, cl, cll, cld, wrap, fur, furl, sash):
    start(hip=(2.5, 1.8, 11.8), knee=(4.2, -2.4, 7.6), ankle=(4.0, 1.4, 2.6), shoulder=(5.0, -2.2, 19.6), elbow=(7.8, -1.0, 14.4), wrist=(7.4, -5.0, 10.8), neck=(0, -4.6, 20.6), waist=(0, 1.0, 14), hips=(0, 1.8, 12.2)); bone = blend(fur, furl, .45)
    k = clay('Body', cl, [(0, 1.8, 12.2, 3.5, 3.1, 2.6), (0, 1.0, 15, 4.0, 3.6, 3.2), (0, -.4, 18.2, 5.2, 4.6, 3.9), (0, 1.5, 19.8, 5.0, 4.1, 3.8), ('s', [(2.4, -1.2, 20.6, 2.4), (5.0, -2.1, 19.6, 2.2)]), [(0, -1.6, 20.8, 3.2), (0, -4.8, 21.4, 2.8)]], .2, 8, 4000)
    sculpt.group = 'Body'                                 # deep folds of the robe: bands that run from the shoulders to the belt, light on their ridge
    for i in range(11):
        t0 = -1.5+3.0*i/10; w_ = 1.0+.35*sin(5*i); pts = [seat(k.tree, (0, .4, z), (sin(t0+dt), -cos(t0+dt), .10), .02) for z, dt in ((22.0, .30*sin(3*i)), (20.0, .10), (17.6, -.12*cos(2*i)), (15.4, .10*sin(i)), (13.8, .16))]
        line((blend(cl, cll, .55), blend(cl, cll, .30))[i % 2], [(*pts[0], 0), (*pts[1], .95*w_, .20), (*pts[2], 1.15*w_, .24), (*pts[3], .85*w_, .20), (*pts[4], 0)], V((sin(t0), -cos(t0), 0)).cross(Z), 11, 4)
    sculpt.group = 'Belt'; line(sash, [(4.0*sin(t), 1.35-3.6*cos(t), 13.3, .85, .42) for t in (tau*i/34 for i in range(-1, 36))], Z, 10, 1); egg(sash, (3.6, 2.8, 13.2), (1.0, 1.0, 1.0), n=12, r=8)
    for q in (0, 1): line(sash, [(3.7, 3.0, 13, 0), (4.2+.3*q, 3.8+.4*q, 11.6, .62, .2), (4.3+.4*q, 4.4+.8*q, 9.4-q, .66, .18), (4.2, 4.6+q, 8.0-q, 0)], X, 8, 3)
    kilt(cl, 13.0, 9.0, 4.9, 4.3, 1.5, jag=1.0, folds=9, dark=cld, teeth=9)
    legs(cl, (3.0, 2.8, 2.35, 1.9, 1.15), 'boot', .92, foot_c=cl, tris=1500, spread=.30, flat=.2)
    for s in sides:
        H, K, A = [m_(J[q], s) for q in ('hip', 'knee', 'ankle')]; d = (A-K).normalized(); sculpt.group = 'Shin_%d' % s; bandage((wrap, blend(wrap, cld, .4), wrap), A+Z*.5-d*.0, A.lerp(K, .50), 1.32, 1.85, 4, 6+s, .52, .26)
        egg(bone, K+V((s*.1, -1.35, .1)), (1.85, 1.65, 1.85), n=22, r=14); ring(cld, K+V((s*.1, -1.0, .1)), V((s*.05, -1, .1)), 1.86, .20, .18, 24, 7)          # big round bone on the knee
        sculpt.group = 'Foot%d' % s; tn = M.Rotation(s*.30, 3, 'Z'); egg(bone, V((A.x, A.y, 0))+tn@V((0, -3.2, 1.35)), (1.50, 1.75, 1.30), tn.to_euler(), 20, 12)
        S, E, W = arm_path(s); u = (E-S).normalized(); f = (W-E).normalized(); sculpt.group = 'Upper_%d' % s
        line(cl, [(*(S-u*1.4), 0), (*(S-u*.9), 1.7), (*(S+u*1.2), 2.45), (*(S+u*3.6), 2.55), (*(E-u*.2), 2.75), (*(E+u*.35), 2.55), (*(E+u*.0), 0)], Y, 18, 3)          # wide sleeve
        for i in range(4): q = V((s*cos(1.5*i), sin(1.5*i), 0)); line((blend(cl, cll, .5), blend(cl, cll, .3))[i % 2], [(*(S+q*2.0-u*.5), 0), (*(S+u*1.6+q*2.35), .75, .16), (*(S+u*3.8+q*2.5), .85, .16), (*(E+q*2.5), 0)], u.cross(q), 7, 3)
        egg(cl, S+V((s*.1, 0, -.1)), (2.45, 2.45, 2.3), n=20, r=12)
        sculpt.group = 'Fore_%d' % s; bandage((bone, blend(bone, 'ffffff', .3)), E+f*.7, E+f*1.7, 1.72, 1.68, 2, 3+s, .60, .30); bandage((wrap, blend(wrap, cld, .4)), E+f*2.4, W-f*.4, 1.55, 1.15, 5, 9+s, .42, .24)
    arms(cl, (1.9, 1.55, 1.35, 1.35, .98), 'fist', 1.0, .34, blend(cl, wrap, .35), 0, hand_c=blend(cl, wrap, .35), left='claw')
    # head: hood, the skull before the face, the bowl with its spikes behind on the crown
    clay('Head', cl, [(0, -5.6, 22.4, 2.75, 2.9, 2.9), (0, -4.2, 20.8, 3.0, 2.8, 2.4), (0, -7.0, 21.6, 2.1, 1.7, 2.3)], .16, 6, 1600)
    o = V((0, -8.0, 21.6)); tilt = M.Rotation(.24, 3, 'X'); P = lambda x, y, z: o+tilt@V((x, y, z)); sculpt.group = 'Head'
    with Skin(.10, 6, 2600) as mk_:
        for c, r_ in (((0, .1, 1.35), (2.05, 1.75, 2.05)), ((0, -.35, -.45), (1.65, 1.35, 1.35)), ((0, -.65, -1.9), (1.12, .95, 1.25)), ((1.15, -.65, -.95), (.62, .60, .50)), ((-1.15, -.65, -.95), (.62, .60, .50))): egg(bone, P(*c), r_, (.24, 0, 0), 24, 16)
    fr = lambda x, z, l=0.: mk_.hit((x, -40, P(0, 0, z).z), Y)[0]-Y*l
    for s in sides: egg('0e0a0a', fr(s*.82, -.35, -.22), (.52, .42, .60), (0, s*.15, s*.2), 14, 9); egg('0e0a0a', fr(s*.20, -1.25, -.08), (.13, .16, .30), (0, s*.3, 0), 8, 6)
    for x in (-.60, -.20, .20, .60): line('0e0a0a', [(*fr(x, -1.95-.1*abs(x), -.03), 0), (*fr(x, -2.25, .01), .085), (*fr(x*.95, -2.75, .01), .085), (*fr(x*.9, -3.0, -.03), 0)], X, 6, 2)
    sculpt.group = 'Glow'
    for s in sides: egg('ff3a24', fr(s*.80, -.38, .12), (.15, .10, .15), n=8, r=6)
    sculpt.group = 'Metal_Helmet'; d = V((0, .10, 1)).normalized(); c = V((0, -4.7, 24.1)); steel = blend(bone, 'b8b8bc', .25)
    turned(steel, c, d, [(-.25, 2.9), (-.25, 3.15), (.30, 3.20), (1.0, 2.90), (1.7, 2.25), (2.2, 1.3), (2.4, 0)], 34); ring(blend(steel, '3a2a1c', .35), c, d, 3.15, .36, .26, 34, 8); spike(steel, c+d*2.3, d, 1.0, 4.0, 14)
    for i in range(7): t = tau*(i+.5)/7; q = V((sin(t), -cos(t), 0)); p = c+q*2.75+d*1.0; spike(steel, p, (q*.95+d*.45), .72, 2.5, 12, d*.9); egg(steel, p, (.95, .95, .75), n=12, r=8)
    sculpt.group = 'Sheath'; a, b = V((3.8, -1.4, 13.6)), V((6.0, 10.6, 10.4)); d = (b-a).normalized(); line('241c1a', [(*a, 0), (*(a+d*.2), .62, .36), (*(b-d*.8), .50, .30), (*b, 0)], d.cross(Z), 12, 2); ring(sash, a+d*2.2, d, .72, .3, .16, 16, 7)
    def katana(gr, d, kn):
        w = d.cross(kn).normalized(); at = lambda q, a=0, b_=0: gr+d*q+kn*a+w*b_
        sculpt.group = 'Hilt'; line(sash, [(*at(-4.6), 0), (*at(-4.4), .36, .32), (*at(1.4), .36, .32), (*at(1.6), 0)], w, 9, 2); turned('8a8e94', at(1.5), d, [(0, 0), (0, 1.05), (.24, 1.05), (.24, 0)], 20)
        for i in range(8): ring(cld, at(-4.0+.70*i), d+kn*(.35 if i % 2 else -.35), .40, .10, .07, 12, 5)
        curved(at, w, 21.0, .80, 4.0, 'c4ccd4', '5a646c', 1.7)
    info['like'] = (30, 12); info['face'] = (0, -6.5, 23.4); info['facew'] = 15
    r = finish(name, F, katana, dict(Sheath='Hips'), {}, {'Metal_': (.25, .55)}, blend=(12.6, 16.6), neck=(20.4, 1.6), wmetal={'Metal_': (.55, .35)}, blade=(0, 1, 0))
    mv = Moves(r, .06, ((-1.4, -5.4, -6.0), (-.22, -.72, .46), (-.8, .7, -.4)), 1.0, .3, 1.0, .3, l=(2.0, -4.6, -8.4), wide=.9, low=1.0, edge=(0, -.6, -1))
    mv.run([slash(mv, .95, out=2.2), mv.hit()], (20, 31), marks=dict(hit_at=31/60)); blade_check(r); blade_check(r, 'Attack', 22)


# ---- MUMMY (types 35 to 37): thin and tall, bent, cap of bandages with a strip down one cheek, dried face between black hair, long arms with huge clawed hands ----------------------------------------------------------------------
def mummy(name, cl, cld, cll, hand, glow):
    start(hip=(2.3, 1.0, 15.0), knee=(3.8, -1.6, 9.0), ankle=(3.7, 1.2, 3), shoulder=(5.8, -2.0, 24.0), elbow=(8.8, -.8, 17.8), wrist=(9.0, -4.0, 11.8), neck=(0, -4.2, 25.8), waist=(0, 1.0, 17.8), hips=(0, 1.0, 15.0))
    k = clay('Body', cl, [(0, 1.0, 15.2, 3.2, 2.6, 2.4), (0, .9, 18.2, 2.75, 2.2, 3.0), (0, -.6, 22.4, 4.5, 3.3, 3.6, (.28, 0, 0)), (0, .7, 24.0, 4.2, 2.9, 2.6, (.4, 0, 0)), ('s', 2.1, -3.3, 22.6, 2.3, 1.3, 1.6, (.25, 0, .15)), ('s', [(2.4, -1.4, 25.2, 1.9), (5.5, -1.9, 24.3, 1.8)]), [(0, -1.4, 25.2, 2.4), (0, -4.4, 26.4, 2.0)]], tris=3800)
    rnd = random.Random(3)
    def wind(tree, group, axis_a, axis_b, n, wd, reach=14, lift=.10):
        sculpt.group = group; a, b = V(axis_a), V(axis_b); d = (b-a).normalized(); e1 = fk.across(d); e2 = d.cross(e1)
        for i in range(n):
            u = (i+.5)/n; c = a.lerp(b, u); tl = rnd.uniform(-.34, .34); ph = rnd.random()*tau; pts = []
            for j in range(-1, 30):
                t = tau*j/28; q = e1*cos(t)+e2*sin(t); o = c+d*(sin(t+ph)*tl*2.4); h = tree.ray_cast(o+q*reach, -q); p = (h[0] if h[0] and h[3] < reach else o+q*.5)+q*lift; pts.append((*p, wd*(1+.12*sin(3*t+i)), .15))
            line((cl, cll, cld, cll)[i % 4], pts, d, 7, 1)
    wind(k.tree, 'Body', (0, 1.0, 13.2), (0, -.6, 24.6), 15, .50); sculpt.group = 'Body'
    for i in range(5):                                    # bands over the shoulders and across the nape
        for s in sides:
            pts = []
            for j in range(13):
                a = -.35+3.6*j/12; x = s*(1.5+1.05*i+(1.0-.3*i)*cos(a)); o = V((x, -.3, 21.8)); v = V((0, -cos(a), sin(a))); h = k.tree.ray_cast(o+v*30, -v)[0]
                if h: pts.append((*(h+v*.12), .52, .15))
            if len(pts) > 5: line((cll, cl, cld, cll, cl)[i], [(*pts[0][:3], 0)]+pts[1:-1]+[(*pts[-1][:3], 0)], X, 7, 2)
    legs(cl, (2.15, 1.85, 1.45, 1.35, 1.05), 'boot', 1.02, tris=1300, spread=.28, flat=.2)
    for s in sides:
        H, K, A = [m_(J[q], s) for q in ('hip', 'knee', 'ankle')]
        wind(info['shanks'][s].tree, 'Thigh_%d' % s, H.lerp(K, -.12), H.lerp(K, .92), 8, .56, 8); wind(info['shanks'][s].tree, 'Shin_%d' % s, K.lerp(A, .08), K.lerp(A, .98), 6, .50, 6)
        sculpt.group = 'Foot%d' % s; tn = M.Rotation(s*.28, 3, 'Z'); f_ = tn@V((0, -1, 0))
        for i, (y, z, r_) in enumerate(((-.2, 1.75, 1.72), (.8, 1.65, 1.85), (1.8, 1.55, 1.82), (2.8, 1.45, 1.70), (3.7, 1.40, 1.50), (4.5, 1.40, 1.15))): ring((cll, cl, cld)[i % 3], V((A.x, A.y, 0))+f_*y+Z*z, f_+Z*rnd.uniform(-.3, .1), r_, .50, .15, 22, 7)
    arms(cl, (1.75, 1.45, 1.20, 1.28, .92), 'claw', 1.42, None, blend(hand, 'f0ecc8', .45), .7, hand_c=hand)
    for s in sides:
        a, e, w = arm_path(s); sculpt.group = 'Upper_%d' % s; bandage((cl, cll, cld), a+(e-a)*-.02, a+(e-a)*.88, 1.98, 1.42, 8, 4+s, .52, .16); sculpt.group = 'Fore_%d' % s; bandage((cll, cl, cld), e+(w-e)*.08, e+(w-e)*.94, 1.42, 1.08, 7, 8+s, .50, .16)
        for i, (x, L) in enumerate(((.7, 3.6), (1.1, 2.4))): line((cll, cl)[i], [(*(w+V((s*x*.6, .5, .2))), 0), (*(w+V((s*x, 1.1, -1.0))), .42, .10), (*(w+V((s*x*1.1, 1.5, -L*.7))), .38, .10), (*(w+V((s*x*.8, 1.3, -L))), 0)], X, 7, 3)          # loose ends
    dry = blend(cl, hand, .30); O = V((0, -7.0, 28.6)); P = lambda x, y, z: tuple(O+V((x, y, z)))
    face = clay('Head', dry, [(*P(0, .5, 1.0), 2.5, 2.8, 2.7), (*P(0, -.7, -1.1), 1.95, 1.75, 1.7), (*P(0, -1.1, -2.9), 1.15, 1.0, 1.05), ('s', *P(1.35, -1.5, -.9), .62, .60, .45), ('s', [(*P(.35, -2.1, .55), .36), (*P(1.2, -1.95, .75), .42), (*P(1.9, -1.2, .6), .3)]), [(*P(0, -2.1, .3), .40), (*P(0, -2.75, -.75), .52)], [(*P(0, 2.4, -1.6), 1.9), (*P(0, 3.6, -2.2), 2.0)]], .12, 4, 3600)
    fr = lambda x, z, l=.02: face.front(x, O.z+z, l); sculpt.group = 'Head'
    for i in range(6):                                    # cap of bandages, its lower edge sits on the brow
        z = O.z+1.0+.56*i; tl = (.10, -.25, .30, -.20, .25, 0)[i]; pts = []
        for j in range(-1, 34):
            t = tau*j/32; q = V((sin(t), -cos(t), 0)); h = face.tree.ray_cast(O+V((0, .5, z-O.z+tl*sin(t+i)))+q*12, -q)
            if h[0]: pts.append((*(h[0]+q*.16), .46, .24))
        if len(pts) > 8: line((cll, cl, cld)[i % 3], pts, Z, 8, 1)
    egg(cl, P(0, .5, 2.95), (1.75, 1.95, 1.0), n=20, r=10); line(cll, [(*P(-1.6, .4, 3.3), 0), (*P(0, .2, 4.1), .5, .2), (*P(1.7, .6, 3.2), 0)], Y, 8, 4); line(cl, [(*P(.4, 1.9, 3.4), 0), (*P(1.3, 3.0, 4.0), .34, .10), (*P(1.9, 4.0, 3.6), 0)], Z, 7, 3)
    line(cll, [(*P(2.45, -.5, 1.6), 0), (*P(2.62, -.6, .8), .55, .18), (*P(2.35, -.7, -1.2), .55, .18), (*P(1.9, -.2, -3.2), .52, .18), (*P(2.6, 2.0, -5.0), 0)], Y, 9, 4)          # strip down his left cheek
    for s in sides:
        egg('160c0c', fr(s*.86, .02, -.16), (.62, .42, .48), (0, 0, s*-.15), 14, 9); egg('160c0c', fr(s*.20, -1.02, -.03), (.13, .14, .20), n=8, r=6)
        line(blend(dry, '2a1a14', .5), [(*fr(s*1.35, -1.3), 0), (*fr(s*1.15, -2.0), .09), (*fr(s*.95, -2.6), 0)], Y, 6, 3)
        for i in range(6):                                # black hair beside the face, two strands reach the breast
            y = -1.5+.55*i; x = 1.95+.32*min(i, 3)*.6; L = (5.8, 7.6, 5.0, 6.4, 5.4, 4.6)[i]+.6*(s > 0); line(('1c1614', '2c2220')[i % 2], [(*P(s*(x-.25), y, .95), 0), (*P(s*(x+.10), y-.10, .1), .42, .22), (*P(s*(x-.05), y-.25, -L*.45), .42, .20), (*P(s*(x-.35), y-.5, -L*.8), .28, .14), (*P(s*(x-.5), y-.6, -L), 0)], Y, 8, 4)
    egg('160c0c', fr(0, -2.35, -.30), (.72, .40, .36), n=14, r=8)
    for i in range(5): egg('d8d0b0', fr(-.44+.22*i, -2.15, .02), (.10, .10, .16), n=7, r=5)
    sculpt.group = 'Glow'; egg(glow, fr(-.86, .02, .20), (.34, .18, .32), n=14, r=9); egg(blend(glow, '1a0a0a', .55), fr(.86, .02, .16), (.16, .12, .16), n=10, r=7)
    info['like'] = (32, 10); info['face'] = tuple(O); info['facew'] = 14
    r = finish(name, F, None, dict(Glow='Head'), {'Body': .7}, None, neck=(26.0, 2.0))
    mv = Moves(r, .10, None, 1.8, .7, .35, .3, l=(1.6, -5.6, -10.2), rr=(-1.0, -9.2, -7.6), breath=.7, wide=.8, low=.6)
    A = mv.keys('Attack', [(0, {}, 's'), (18, dict(r=(-1.6, -2.6, 11.0), rp=(-1, .2, .1), chest=(-.12, 0, -.20), hip=(0, .9, -1.0)), 's'), (30, dict(r=(-1.4, -2.0, 11.4), rp=(-1, .2, .1), chest=(-.15, 0, -.24), hip=(0, 1.1, -1.1)), 's'), (38, dict(r=(1.0, -11.6, -3.8), rp=(-1, .3, -.2), chest=(.34, 0, .24), hip=(0, -1.8, -1.6), fr=(-4.2, -2.4, 0, 0, 0)), 'i'), (46, dict(r=(1.4, -10.2, -6.8), rp=(-1, .3, -.2), chest=(.38, 0, .28), hip=(0, -1.9, -1.9), fr=(-4.2, -2.4, 0, 0, 0)), 'o'), (72, {}, 's')])
    G_ = dict(r=(1.4, -11.4, -2.0), rp=(-1, .3, -.3), l=(-1.4, -11.4, -2.0), lp=(1, .3, -.3), chest=(.30, 0, 0), hip=(0, -1.6, -1.2), head=(-.20, 0, 0))      # Grab: both arms round him (EnemyAI_Mummy1 $1A7B0E state $24: sucks a little life as long as he stays)
    mv.run([A, mv.keys('Grab', [(0, {}, 's'), (10, G_, 'i'), (22, dict(G_, chest=(.36, .05, .06)), 's'), (34, dict(G_, chest=(.36, -.05, -.06)), 's'), (46, G_, 's'), (60, {}, 's')]), mv.hit()], (28, 39), marks=dict(hit_at=38/60))


# ---- GOLEM = 'Taurus Golem' (types 146 to 148; statues 119, 139, 163, 164): a BULL of polished boulders: ball shoulders higher than the head, horns, broad snout, round breast and belly, arms to the knees, huge striped toes ------------
def golem(name, st, stl, std, glow, statue=False):
    start(hip=(3.4, 1.4, 12.0), knee=(4.6, -1.2, 7.4), ankle=(4.7, 1.4, 2.9), shoulder=(8.4, -.4, 24.6), elbow=(11.4, .4, 17.2), wrist=(11.8, -2.4, 10.6), neck=(0, -3.4, 24.4), waist=(0, 1.0, 15.6), hips=(0, 1.4, 12.4)); red = '3a0a08'; info['sole'] = 1.2; mid_ = blend(st, stl, .45)
    clay('Body', std, [(0, 1.4, 12.4, 4.4, 3.8, 2.8), (0, .9, 16.0, 4.6, 4.0, 3.6), (0, .4, 21.6, 6.2, 4.7, 4.8), ('s', [(3.0, .2, 24.2, 3.0), (7.6, -.3, 24.4, 2.6)]), [(0, -.6, 24.4, 3.0), (0, -4.0, 25.2, 2.6)]], .26, 6, 1500)
    def rock(g, c, p, r_, t=(0, 0, 0), n=26):             # worn round boulder: an egg with a few flat places
        sculpt.group = g; a = len(sculpt.mesh.coords); egg(c, p, r_, t, n, n*2//3); q = random.Random(int(abs(p[0])*31+abs(p[1])*17+p[2]*7)); flat = [V((q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(-1, 1))).normalized() for _ in range(4)]; m = min(r_)
        for i in range(a, len(sculpt.mesh.coords)):
            v = V(sculpt.mesh.coords[i])-V(p)
            for d in flat:
                e = v.dot(d)-sqrt((r_[0]*d.x)**2+(r_[1]*d.y)**2+(r_[2]*d.z)**2)*.95
                if e > 0: v -= d*e*.75
            sculpt.mesh.coords[i] = V(p)+v
    for s in sides:
        for c, p, r_, t in ((mid_, (s*3.0, -3.0, 22.0), (3.35, 2.6, 2.7), (.2, 0, -s*.2)), (st, (s*3.3, 4.0, 22.4), (3.4, 2.4, 3.5), (-.15, 0, s*.2)), (mid_, (s*2.6, 4.2, 16.4), (2.6, 2.0, 2.6), (.1, 0, s*.2)), (st, (s*2.7, 3.8, 12.2), (2.7, 2.3, 2.3), (0, 0, s*.2)), (st, (s*4.7, -.4, 17.0), (1.7, 3.0, 2.7), (0, s*.12, 0))): rock('Body', c, p, r_, t)
    rock('Body', st, (0, -3.0, 13.4), (3.3, 2.0, 1.9)); rock('Body', mid_, (0, -3.0, 17.6), (4.5, 3.3, 3.1), (0, 0, 0), 32); rock('Body', st, (0, 4.0, 25.4), (3.6, 2.7, 2.4), (-.35, 0, 0))
    sculpt.group = 'Body'
    for z, hw in ((18.9, 1.0), (17.4, 1.15), (15.9, 1.0)): line(blend(st, std, .6), [(4.56*sin(t)*sqrt(1-((z-17.6)/3.1)**2), -3.0-3.34*cos(t)*sqrt(1-((z-17.6)/3.1)**2), z-.35*cos(t), 0 if abs(t) > hw-.01 else .09) for t in (hw*(-1+2*i/14) for i in range(15))], Z, 7, 2)          # joints in the belly (sprite)
    for s in sides:
        S, E, W = arm_path(s); H, K, A = [m_(J[q], s) for q in ('hip', 'knee', 'ankle')]; f = (W-E).normalized(); u = (E-S).normalized()
        for g_, pts, r_ in (('Upper_%d' % s, (S, E), 1.9), ('Fore_%d' % s, (E, W), 1.7), ('Thigh_%d' % s, (H, K), 2.0), ('Shin_%d' % s, (K, A), 1.7)): sculpt.group = g_; limb(std, [(*pts[0], r_), (*pts[1], r_*.85)], 12, 2)
        g = 'Upper_%d' % s; rock(g, mid_, tuple(S+V((s*.9, .1, 1.5))), (4.1, 4.2, 4.2), (0, 0, 0), 32); ring(std, S+u*3.2, u, 2.5, .28, .3, 26, 8); rock(g, st, tuple(S.lerp(E, .64)), (2.6, 2.7, 2.0), (0, -s*.35, 0))
        g = 'Fore_%d' % s; rock(g, std, tuple(E+V((s*.1, .5, 0))), (1.9, 1.9, 1.8)); rock(g, mid_, tuple(E.lerp(W, .48)), (2.95, 3.0, 3.5), (-.42, 0, 0), 28); ring(stl, W-f*.3, f, 2.15, .70, .42, 26, 9); spike(stl, W-f*.3+V((s*2.3, 0, 0)), V((s, 0, .1)), .55, 1.6, 9)
        g = 'Thigh_%d' % s; rock(g, mid_, tuple(H.lerp(K, .42)+V((s*.4, -.5, 0))), (3.0, 3.1, 3.4), (.35, s*.2, 0), 28); g = 'Shin_%d' % s; rock(g, st, tuple(K+V((0, -1.1, .2))), (1.9, 1.5, 1.7)); rock(g, mid_, tuple(K.lerp(A, .60)), (2.5, 2.6, 2.2))
        g = 'Foot%d' % s; n0 = len(sculpt.mesh.coords); rock(g, st, (A.x, A.y-.2, 1.7), (2.6, 3.0, 1.8))
        for j, x in enumerate((-1.75, 0, 1.75)):          # toes with bands across
            a = V((A.x+x, A.y-2.6+.3*abs(x)*.5, 1.35)); d = V((x*.12, -1, -.06)).normalized(); sculpt.group = g; limb((st, mid_, st)[j], [(*a, 1.05), (*(a+d*1.7), 1.12), (*(a+d*2.9), .95)], 16, 3)
            for q in (.5, 1.4, 2.3): ring(stl, a+d*q, d, 1.10-.03*q, .22, .16, 18, 7)
        for i in range(n0, len(sculpt.mesh.coords)): q = V(sculpt.mesh.coords[i]); sculpt.mesh.coords[i] = V((q.x, q.y, max(q.z, .25)))
        n = '.L' if s > 0 else '.R'; g = 'Hand'+n; rock(g, st, tuple(W+f*1.8), (2.4, 2.6, 2.1), (.15, 0, 0))
        for j in range(3): rock(g, mid_, tuple(W+f*3.4+V((s*.2, 1.5-1.5*j-.4, 0))), (1.35, .92, 1.45), (.15, 0, 0), 16)
        rock(g, mid_, tuple(W+f*2.2+V((-s*1.9, -1.8, 0))), (1.0, 1.05, 1.55), (.3, 0, 0), 16)
        th = V((-s*.25, -1, 0)); th = (th-f*th.dot(f)).normalized(); info.setdefault('hands', {})[n] = (f, th)
        for g_, p in (('Arm%d' % s, E), ('Leg%d' % s, K)): sculpt.group = g_; egg(std, p, (.4, .4, .4), n=8, r=5)
    info['grip'] = m_(J['wrist'], -1)
    o = V((0, -6.6, 26.2)); P = lambda x, y, z: tuple(o+V((x, y, z)))          # head of a bull
    hd = clay('Head', mid_, [(*P(0, .6, .9), 3.1, 3.0, 2.5), (*P(0, 2.6, .2), 3.2, 2.6, 2.6), [(*P(0, -1.6, -.1), 2.2), (*P(0, -3.6, -1.3), 1.95), (*P(0, -4.4, -1.8), 1.85)], ('s', *P(1.15, -5.3, -1.6), 1.05, .95, 1.05), ('s', [(*P(.5, -2.3, 1.4), .75), (*P(1.9, -1.8, 1.5), .85), (*P(2.8, -.7, 1.0), .6)]), ('s', *P(2.2, -1.0, -.9), 1.2, 1.7, 1.3)], .15, 5, 3600)
    sculpt.group = 'Head'
    for s in sides:
        line(stl, [(*P(s*2.2, .6, 1.7), 0), (*P(s*2.8, .6, 2.0), 1.05), (*P(s*4.1, .3, 2.5), .88), (*P(s*4.9, -.1, 3.9), .62), (*P(s*4.8, -.6, 5.5), .32), (*P(s*4.5, -.9, 6.6), 0)], Y, 14, 4)
        for q in ((3.0, .55, 2.05), (3.6, .45, 2.25)): ring(st, V(P(s*q[0], q[1], q[2])), V((s, -.15, .35)), .98, .14, .10, 18, 6)
        line(st, [(*P(s*2.6, 1.2, .6), 0), (*P(s*3.3, 1.2, .5), .75, .35), (*P(s*4.7, 1.3, -.1), .62, .28), (*P(s*5.5, 1.4, -.7), 0)], Y, 11, 3)
        egg('1a0808', hd.front(s*.95, o.z-1.55, .0), (.42, .30, .34), (0, s*.4, 0), 12, 8)
    egg(red, P(0, -2.6, -2.9), (1.75, 2.3, .95), n=18, r=10); rock('Jaw', st, P(0, -2.2, -3.9), (1.9, 2.4, .85), (-.10, 0, 0), 20)
    for s in sides: sculpt.group = 'Jaw'; spike(stl, V(P(s*1.25, -3.7, -3.5)), V((s*.15, -.1, 1)), .36, 1.1, 9)
    sculpt.group = 'Glow'
    for s in sides: egg(glow, hd.front(s*1.45, o.z+.45, -.02), (.58, .32, .34), (0, s*-.30, s*.3), 14, 8)
    if not statue: egg(glow, P(0, -3.4, -2.95), (1.15, 1.2, .50), n=14, r=8)
    info['like'] = (-32, 28); info['face'] = P(0, -.5, 0); info['facew'] = 20
    r = finish(name, F, None, dict(Glow='Head', Jaw='Head'), {'Body': .8, 'Hand.L': 1, 'Hand.R': 1, 'Foot1': 1, 'Foot-1': 1}, None, neck=(24.6, .1))
    if statue: return save(r, [('Stand', 60, lambda f: r.solve(r.key(hip=(0, 0, -.15), l=tuple(r.L0['.L']), lp=tuple(r.P0['.L']), r=tuple(r.L0['.R']), rp=tuple(r.P0['.R']))))])
    mv = Moves(r, .06, None, 2.2, 1.2, .8, .35, breath=.6, wide=.4)
    U = dict(l=(-2.4, -4.0, 10.6), lp=(1, .2, 0), r=(2.4, -4.0, 10.6), rp=(-1, .2, 0), chest=(-.16, 0, 0), hip=(0, .9, -.6), head=(.14, 0, 0)); D = dict(l=(-1.6, -11.4, -5.6), lp=(1, .3, .1), r=(1.6, -11.4, -5.6), rp=(-1, .3, .1), chest=(.42, 0, 0), hip=(0, -1.0, -2.6), head=(-.34, 0, 0))
    mv.run([mv.keys('Attack', [(0, {}, 's'), (22, U, 's'), (34, dict(U, chest=(-.20, 0, 0)), 's'), (42, D, 'i'), (54, D, 's'), (84, {}, 's')]), mv.hit()], (28, 43), (320, 320), marks=dict(hit_at=42/60))


# ---- GHOST (types 32 to 34): a torn flame with jaws wide open, long neck in an S, thin tail; short screaming skull for a face, no arms, everything streams backwards ---------------------------------------------------------------------------------------------
def ghost(name, g, gl, gd, glow):
    bpy.ops.wm.read_factory_settings(use_empty=True); sculpt.start(); O = V((0, -1.0, 21)); rnd = random.Random(8)
    way = [V(q) for q in ((0, -2.4, 21.6), (0, 1.8, 22.0), (0, 4.4, 19.2), (0, 3.6, 15.4), (0, 1.4, 12.0), (0, 1.6, 8.8), (0, 4.6, 6.4), (0, 8.8, 5.4), (0, 13.4, 6.4))]; rad = (2.7, 2.9, 2.5, 2.0, 1.65, 1.35, 1.0, .65, .15)
    P = lambda x, y, z: (x, y, z)
    with Skin(.16, 5, 6200) as k:
        sculpt.group = 'Body'; limb(g, [(*p, r_) for p, r_ in zip(way, rad)], 20, 4)
        # the face of the drawing: a short screaming skull, no snout (user): high round brow, two soft hollows that look forwards, below it the jaw torn wide open
        egg(g, (0, -4.6, 22.0), (3.0, 3.4, 2.9), n=28, r=18); egg(g, (0, -6.6, 20.9), (2.3, 1.9, 1.8), n=22, r=14); limb(g, [(0, -6.6, 20.2, 2.0), (0, -7.9, 19.6, 1.55), (0, -8.6, 18.9, .9)], 16, 4)
        for s in sides: limb(g, [(s*.5, -7.7, 23.1, .55), (s*1.6, -7.2, 23.6, .80), (s*2.6, -5.6, 23.5, .75), (s*3.0, -3.8, 23.0, .4)], 12, 3); egg(g, (s*1.9, -6.6, 20.7), (.95, 1.2, .85), n=16, r=10)
    with Skin(.15, 4, 2600) as jaw:
        sculpt.group = 'Jaw'; limb(g, [(0, -1.8, 19.2, 1.7), (0, -3.4, 16.4, 1.55), (0, -5.8, 14.2, 1.55), (0, -8.2, 13.5, 1.25), (0, -9.8, 13.8, .7)], 16, 4)
        for s in sides: limb(g, [(s*1.3, -2.4, 19.0, .9), (s*1.7, -4.2, 16.6, .85), (s*1.6, -6.6, 14.7, .75), (s*1.0, -9.0, 14.3, .55)], 12, 4)
    sculpt.group = 'Body'; dark = blend(gd, '0c0a14', .65); hol = blend(gd, '14121c', .35); fr = lambda x, z, l=0.: k.front(x, z, l)
    line(hol, [(0, -8.7, 18.5, 0), (0, -7.8, 18.9, 1.0, .30), (0, -6.4, 19.3, 1.7, .40), (0, -4.0, 18.6, 1.7, .5), (0, -2.0, 18.0, 0)], X, 14, 3); egg(dark, (0, -2.9, 17.6), (1.7, 1.2, 2.2), (-.35, 0, 0), 18, 12)          # roof of the mouth and throat
    for s in sides:
        egg(hol, fr(s*1.32, 22.0, -.42), (.98, .75, 1.05), (0, s*.22, s*.30), 18, 11); egg(dark, fr(s*1.30, 21.95, -.22), (.62, .60, .70), (0, s*.22, s*.30), 14, 9); egg(hol, fr(s*.30, 20.75, -.10), (.30, .30, .62), (0, s*.42, 0), 12, 8)
        for i in range(9):                                # the upper jaw hangs in shreds, no neat teeth
            t = i/8; p = V((s*(.25+1.75*sin(t*1.45)), -8.8+3.9*t**1.3, 18.9+.75*t)); L = (1.2, 2.4, 1.5, 3.0, 1.7, 2.3, 1.2, 2.6, 1.6)[i]; line((gl, g)[i % 2], [(*(p+Z*.7), 0), (*p, .46, .30), (*(p+V((s*.12, -.25*sin(2.3*i), -L*.55))), .26, .18), (*(p+V((s*.05, -.55+.5*sin(3*i), -L))), 0)], X, 8, 3)
        for q0, q1, w_ in (((2.0, -5.4, 19.9), (1.8, -4.9, 15.9), .34), ((1.7, -4.4, 19.4), (1.7, -4.0, 16.6), .48)): a, b_ = V((s*q0[0], *q0[1:])), V((s*q1[0], *q1[1:])); m = a.lerp(b_, .5)+V((-s*.45, .2, 0)); line(g, [(*(a+Z*.6), 0), (*a, w_*1.7, w_), (*m, w_*.7, w_*.45), (*b_, w_*1.6, w_), (*(b_-Z*.6), 0)], Y, 9, 4)          # skin stretched between the jaws
    sculpt.group = 'Glow'
    for s in sides: egg(glow, fr(s*1.24, 21.95, .36), (.34, .24, .38), n=14, r=9); egg('fff2d8', fr(s*1.20, 22.0, .56), (.14, .10, .16), n=8, r=6)
    sculpt.group = 'Jaw'; line(hol, [(0, -9.4, 14.4, 0), (0, -8.0, 14.6, .95, .22), (0, -5.8, 15.4, 1.3, .3), (0, -3.6, 17.4, 1.3, .35), (0, -2.4, 19.0, 0)], X, 12, 3)
    for s in sides:
        for i in range(7):
            t = i/6; p = V((s*(.3+1.35*sin(t*1.5)), -9.9+5.2*t, 14.0+.75*t+1.4*t*t)); L = (1.7, 1.0, 2.2, 1.2, 1.9, 1.1, 1.5)[i]; line((gl, g)[i % 2], [(*(p-Z*.6), 0), (*p, .42, .28), (*(p+V((s*.10, -.35, L*.55))), .24, .16), (*(p+V((s*.05, -.7+.4*sin(2*i), L))), 0)], X, 8, 3)
        for i, (y, z, L) in enumerate(((-3.0, 16.2, 3.4), (-5.0, 14.0, 3.2), (-7.0, 12.8, 2.4))): p = V((s*(1.3-.2*i), y, z)); line((gl, g, gl)[i], [(*p, 0), (*(p+V((s*.3, .5, -.2))), .70, .36), (*(p+V((s*.8, L*.6, .3))), .42, .22), (*(p+V((s*1.0, L, 1.0))), 0)], Z, 8, 4)          # wisps of the lower jaw
    def flame(p, d, L, w_, c, lift=.6):                   # one tongue of the flame
        d = V(d).normalized(); b = fk.across(d); a = rnd.uniform(-.5, .5); q = b*a; line(c, [(*(V(p)-d*.8), 0), (*(V(p)+d*.2), w_, w_*.55), (*(V(p)+d*L*.40+q*.5), w_*.72, w_*.42), (*(V(p)+d*L*.75+Z*lift*.5+q*1.2), w_*.34, w_*.2), (*(V(p)+d*L+Z*lift+q*1.0), 0)], b, 8, 4)
    sculpt.group = 'Body'
    for i in range(30):                                   # mane of flames from the brow over the crown to the nape
        u = i/29; t = (-1.25+2.5*((i*.618) % 1)); y = -5.6+9.4*u; c = V((0, y, 21.6)); q = V((sin(t), 0, cos(t)*1.0)); h = k.tree.ray_cast(c+q*14, -q)[0] or c+q*2; flame(h, q*(.55-.25*u)+V((0, 1.0, .10)), 3.2+4.4*u*rnd.uniform(.6, 1.1)+.8*rnd.random(), .95+.25*rnd.random(), (gl, g, gl, blend(g, gd, .4))[i % 4], .5+.8*rnd.random())
    for i in range(9): t = -1.0+2.0*i/8; flame((2.0*sin(t), 5.6+.5*cos(t), 20.2-.9*abs(t)), (sin(t)*.5, 1, .10+.35*cos(t)), 5.0+2.4*rnd.random(), 1.0, (gl, g)[i % 2], .9)
    for i, (y, z, L) in enumerate(((4.6, 15.6, 3.6), (4.8, 14.6, 4.6), (4.2, 13.4, 3.0), (2.6, 11.0, 2.6), (2.8, 9.2, 2.4), (4.0, 7.4, 2.6), (5.6, 6.6, 2.4))):
        for s in sides: flame((s*.55, y-.9, z), (s*.30, 1, .15), L, .62, (gl, g)[i % 2], .6)
    B = [('Root', O, O+Z*3, None), ('Jaw', V((0, -2.4, 19.8)), V((0, -8, 15)), 'Root')]+[('T%d' % i, way[i+1], way[i+2], 'Root' if i == 0 else 'T%d' % (i-1)) for i in range(7)]
    def w(gr, p):
        if gr == 'Jaw': return {'Jaw': 1}
        if gr == 'Glow': return {'Root': 1}
        if p.y < -.6 and p.z > 13: q = step(16.0, 19.4, p.z); return {'Root': q, 'Jaw': 1-q}          # head, and the skin that hangs down to the jaw
        i = min(range(8), key=lambda q: (lambda t_: (way[q].lerp(way[q+1], t_)-p).length)(max(0, min(1, along(p, way[q], way[q+1]))))); u = max(0, min(1, along(p, way[i], way[i+1]))); a = 'T%d' % (i-1) if i else 'Root'; j = i+1 if u > .5 else i-1; b = 'T%d' % (min(7, j)-1) if j > 0 else 'Root'; k_ = min(.5, abs(u-.5)); return {a: 1-k_, b: k_} if a != b else {a: 1}
    info['like'] = (68, 6); info['face'] = (0, -6, 19); info['facew'] = 21; c = Creature(name, F, B, w)
    def sway(f, N, amp, lean, jw=.10, drop=0.):
        a = tau*f/N; L = {'Root': I(.5*sin(a), 0, 1.4*sin(2*a)-drop)@rx(lean+.05*sin(2*a))@ry(.06*sin(a)), 'Jaw': rx(.10-jw+.08*sin(2*a+.5))}
        for i in range(7): L['T%d' % i] = rx(amp*.5*sin(2*a-.7*i)-lean*.12)@rz(amp*sin(2*a-.8*i))
        return c.pose(L)
    def dive(f): p = step(0, 18, f)*(1-step(22, 32, f)); q = step(22, 32, f)*(1-step(40, 64, f)); m = sway(f, 64, .14, -.30*p+.42*q, .10-.35*p+.42*q); s_ = I(0, 3*p-9*q, 3.0*p-3.5*q); return {b: s_@x for b, x in m.items()}
    def fade(f): k_ = max(.001, 1-step(0, 30, f)); m = sway(f, 90, .2, 0); S = T(O)@rz(3*step(0, 30, f))@M.Diagonal((k_, k_, 1+.6*step(0, 30, f) if k_ > .002 else .001, 1))@T(-O); return {b: S@x for b, x in m.items()}
    ship(c, [('Stand', 120, lambda f: sway(f, 120, .11, .02)), ('Walk', 90, lambda f: sway(f, 90, .14, .16)), ('Vanish', 32, fade), ('Appear', 32, lambda f: fade(32-f)), ('Attack', 64, dive)], scaled=('Root',), size=(280, 280), width=44, centre=(0, 1, 14.5), marks=dict(hit_at=32/60),
         pictures=[('a', 'Stand', 0, -28, 10), ('b', 'Stand', 40, 60, 10), ('c', 'Walk', 30, 60, 10), ('d0', 'Attack', 18, 60, 10), ('d1', 'Attack', 33, 60, 10)])


# ---- CHEST MIMIC (types 44 to 46): the chest stands on its lid: box above, the vaulted lid below is the lower jaw, both lips of curved boards with teeth, ONE great eye in the dark, shaggy fur below, thin legs with long hands ---------
def mimic(name, wood, woodl, woodd, iron, ironl, leg, legd):
    start(hip=(7.7, 2.0, 14.6), knee=(9.6, -1.4, 9.0), ankle=(8.6, 1.8, 2.8), shoulder=(3, 0, 24), elbow=(3.4, .4, 22.5), wrist=(3.4, -.6, 21), neck=(0, 4.8, 18.2), waist=(0, 1.6, 15.8), hips=(0, 2.0, 14.6)); rnd = random.Random(12); black = '0c0a0c'; info['sole'] = 1.1
    W, D, z0, z1 = 7.2, 5.4, 18.2, 25.2
    def board(group, c, a, b, r_=.3, g=1.):
        sculpt.group = group; (x0, y0, w0), (x1, y1, w1) = a, b; rows = []
        for i, z in enumerate((w0, w0+r_, w1-r_, w1)):
            q = r_ if i in (0, 3) else 0; rows.append([sculpt.vertex(V((x, y, z)), c, g) for x, y in ((x0+q+r_, y0+q), (x1-q-r_, y0+q), (x1-q, y0+q+r_), (x1-q, y1-q-r_), (x1-q-r_, y1-q), (x0+q+r_, y1-q), (x0+q, y1-q-r_), (x0+q, y0+q+r_))])
        rows.insert(0, [sculpt.vertex(V(((x0+x1)/2, (y0+y1)/2, w0)), c, g*.7)]); rows.append([sculpt.vertex(V(((x0+x1)/2, (y0+y1)/2, w1)), c, g)]); sculpt.mesh.surface(rows)
    n = 4; tones = (wood, woodl, wood, blend(wood, woodl, .5))
    for i in range(n):                                    # planks sunk behind the frame, on five sides
        a, b = z0+1.0+(z1-z0-2.0)*i/n, z0+1.0+(z1-z0-2.0)*(i+1)/n-.10; c = tones[i]
        board('Box', c, (-W+.4, -D+.35, a), (W-.4, -D+1.2, b), .16); board('Box', c, (-W+.4, D-1.2, a), (W-.4, D-.35, b), .16); board('Box', c, (-W+.35, -D+1.0, a), (-W+1.2, D-1.0, b), .16); board('Box', c, (W-1.2, -D+1.0, a), (W-.35, D-1.0, b), .16)
        y0, y1 = -D+1.0+(2*D-2.0)*i/n, -D+1.0+(2*D-2.0)*(i+1)/n-.10; board('Box', c, (-W+.8, y0, z1-1.1), (W-.8, y1, z1-.35), .16)
    for z in (z0, z1-1.15):
        for y in (-D, D-1.15): board('Box', iron, (-W, y, z), (W, y+1.15, z+1.15), .22)
        for x in (-W, W-1.15): board('Box', iron, (x, -D+.6, z), (x+1.15, D-.6, z+1.15), .22)
    for x in (-W, W-1.15):
        for y in (-D, D-1.15): board('Box', iron, (x-.08, y-.08, z0), (x+1.23, y+1.23, z1), .22)
        for y in (-D-.10, D+.10):
            for z in (z0+.6, z1-.6): egg(ironl, (x+.57, y, z), (.26, .16, .26), n=9, r=6)
    board('Box', black, (-W+.9, -D+.9, z0+.3), (W-.9, D-.9, z0+1.6), .2, .6)
    # upper lip: short boards that curl out over the opening
    lip = lambda x, u: V((x, -D-.1-1.9*sin(1.45*u), z0+.7-2.3*(1-cos(1.45*u))-.35*u)); m_n = 9; sculpt.group = 'Box'
    for i in range(m_n):
        x0, x1 = -W+2*W*i/m_n+.05, -W+2*W*(i+1)/m_n-.05; c = iron if i in (0, m_n-1) else tones[i % 4]; o = .28 if i in (0, m_n-1) else 0
        up_ = [[sculpt.vertex(lip(x, u)+V((0, -.30-o, .10+o*.6)), c, .95) for x in (x0, (x0+x1)/2, x1)] for u in (q/6 for q in range(7))]; lo_ = [[sculpt.vertex(lip(x, u)+V((0, .25, -.25)), woodd, .55) for x in (x0, (x0+x1)/2, x1)] for u in (q/6 for q in range(7))]
        sculpt.mesh.surface([a+b[::-1] for a, b in zip(up_, lo_)]); e = up_[-1]+lo_[-1][::-1]; sculpt.mesh.faces.append(tuple(e)); e = up_[0]+lo_[0][::-1]; sculpt.mesh.faces.append(tuple(e[::-1]))
    # lid below: half a barrel, hinged behind, hangs open
    HZ = V((0, D-.3, z0-.1)); op = M.Rotation(.74, 3, 'X'); first = len(sculpt.mesh.coords)
    vault = lambda x, t, r_=1.: HZ+op@V((x, -(D-.2)-(D+.1)*r_*cos(t), -.2-3.5*r_*sin(t)))
    for i in range(m_n):
        x0, x1 = -W+2*W*i/m_n+.05, -W+2*W*(i+1)/m_n-.05; c = iron if i in (0, m_n-1) else tones[(i+2) % 4]; r_ = 1.06 if i in (0, m_n-1) else 1.; sculpt.group = 'Lid_Box'
        sculpt.mesh.surface([[sculpt.vertex(vault(x, pi*j/16, r_), c, .95) for j in range(17)]+[sculpt.vertex(vault(x, pi*(16-j)/16, .86), woodd, .5) for j in range(17)] for x in (x0, (x0+x1)/2, x1)])
        for x in (x0, x1):
            e = [[sculpt.vertex(vault(x, pi*j/16, r_), c, .8), sculpt.vertex(vault(x, pi*j/16, .86), woodd, .6)] for j in range(17)]
            for a, b in zip(e, e[1:]): sculpt.mesh.faces.append((a[0], b[0], b[1], a[1]) if x == x0 else (a[0], a[1], b[1], b[0]))
    for s in sides: sculpt.group = 'Lid_Box'; e = [sculpt.vertex(vault(s*(W-.3), pi*j/16, .98), woodd, .75) for j in range(17)]; sculpt.mesh.faces.append(tuple(e if s > 0 else e[::-1]))
    sculpt.group = 'Lid_Box'; patch(black, [[vault(x, pi*j/12, .84)+op@V((0, 0, .1)) for j in range(13)] for x in (-W+.5+(2*W-1)*i/4 for i in range(5))], lambda a, b: .7); patch(black, [[vault(x, pi*j/12, .84)+op@V((0, 0, .1)) for j in range(13)][::-1] for x in (-W+.5+(2*W-1)*i/4 for i in range(5))], lambda a, b: .7)
    tooth = 'efe6c8'
    for i in range(13): x = -W+.9+(2*W-1.8)*i/12; sculpt.group = 'Box'; spike(tooth, lip(x, .93)+V((0, .15, 0)), V((.10*sin(3*i), .22, -1)), .52, (1.9, 1.1, 1.6, 1.2, 1.0, 1.1, 1.3)[i % 7]+.9*(i in (0, 12)), 9)
    for i in range(12): x = -W+1.3+(2*W-2.6)*i/11; sculpt.group = 'Lid_Box'; spike(tooth, vault(x, .06, .93), op@V((.10*sin(2*i), .10, 1)), .50, (1.9, 1.3, 1.7, 1.2, 1.5, 1.1)[i % 6]+.7*(i in (0, 11)), 9)
    # dark throat with the eye
    sculpt.group = 'Throat'; patch(black, [[V((x, D-1.4-1.2*cos(1.2*x/W), z)) for x in (-W+.8+(2*W-1.6)*j/8 for j in range(9))] for z in (z0+.8-1.35*i for i in range(6))], lambda a, b: .8)
    for s in sides:                                       # dark cheeks: nobody looks through between box and lid
        q = [V((s*(W-1.3), y, z)) for y, z in ((-4.2, z0+.4), (4.6, z0+.4), (4.6, z0-.6), (-4.2, z0-6.9))]
        for o_ in (0, .12): e = [sculpt.vertex(p+V((s*o_, 0, 0)), black, .7) for p in q]; sculpt.mesh.faces.append(tuple(e if (s > 0) == (o_ > 0) else e[::-1]))
    eo = V((.5, -4.2, z0-3.7)); sculpt.group = 'Eye_ball'; egg('f2ecd8', eo, (2.45, 2.45, 2.45), n=30, r=20); lk = V((.12, -1, .02)).normalized(); u_ = lk.cross(Z).normalized(); v_ = u_.cross(lk)
    for rad_, c, kk in ((.62, '3a1408', 1.012), (.56, 'e8781c', 1.02), (.27, '0a0606', 1.035)): sculpt.mesh.surface([[sculpt.vertex(eo+(u_*cos(t)*q*rad_+v_*sin(t)*q*rad_+lk*sqrt(1-(q*rad_)**2))*2.45*kk, c) for t in (tau*i/30 for i in range(30))] for q in (1, .66, .33)]+[[sculpt.vertex(eo+lk*2.45*kk, c)]])
    egg('fffdf2', eo+(u_*-.32+v_*.34+lk*.90)*2.45, (.26, .16, .26), n=10, r=7)
    for i in range(7): t = tau*i/7; q = u_*cos(t)+v_*sin(t); line('c8402c', [(*(eo+(q*.98+lk*-.1)*2.47), 0), (*(eo+(q*.88+lk*.42+u_*.06*sin(5*i)).normalized()*2.47), .07), (*(eo+(q*.74+lk*.66).normalized()*2.47), 0)], lk, 5, 3)
    line('8a2c30', [(*(eo+V((0, 1.4, .2))), 0), (*(eo+V((0, 2.0, .2))), 1.0), (*(eo+V((-.4, 5.6, 1.8))), .8), (*(eo+V((-.5, 7.4, 2.4))), 0)], X, 12, 3)          # its nerve
    # fur
    fur = (blend(iron, ironl, .35), ironl, iron, blend(ironl, 'ffffff', .15))
    for i in range(64):
        x = -W+.8+(2*W-1.6)*((i*.618) % 1); t = pi*(.22+.62*((i*.7549) % 1)); sculpt.group = 'Lid_Box'; p = vault(x, t, .98); nn = (p-vault(x, t, .5)).normalized(); L = 2.2+1.8*rnd.random(); line(fur[i % 4], [(*(p-nn*.4), 0), (*(p+nn*.3), .62, .28), (*(p+nn*.9-Z*L*.5), .48, .20), (*(p+nn*.9-Z*L+V((rnd.uniform(-.5, .5), rnd.uniform(-.3, .5), 0))), 0)], fk.across(nn), 7, 3)
    legs(leg, (1.50, 1.15, 1.20, .95, .72), None, tris=1300, calf=.55); sculpt.group = 'Body'; egg(black, (0, 4.4, 15.4), (3.0, 1.0, 1.0), n=14, r=8)
    for s in sides:                                       # hip that grows out of the bottom of the box, foot like a long hand
        A = m_(J['ankle'], s); sculpt.group = 'Body'; limb(leg, [(s*5.8, 2.6, z0+.5, 1.7), (s*7.3, 2.2, z0-1.6, 1.75), (*m_(J['hip'], s), 1.6)], 16, 3)
        sculpt.group = 'Foot%d' % s; n0 = len(sculpt.mesh.coords); tn = M.Rotation(s*.42, 3, 'Z'); at = lambda x, y, z: V((A.x, A.y, 0))+tn@V((x, y, z)); tips = []
        with Skin(.13, 4, 1800):
            limb(leg, [(*(A+Z*.4), .80), (*at(0, -.2, 1.7), 1.05)], 14); egg(leg, at(0, -1.0, 1.15), (1.55, 1.75, .95), tn.to_euler(), 18, 12); limb(leg, [(*at(0, .4, 1.0), .85), (*at(0, 1.9, .75), .62)], 12)
            for b_, L in ((-.62, 4.4), (-.20, 5.4), (.22, 5.3), (.66, 4.2)):
                d = tn@V((sin(b_), -cos(b_), 0)); o_ = at(0, -1.0, 0)+d*1.0; limb(leg, [(*(o_+Z*1.2), .66), (*(o_+d*L*.42+Z*1.65), .60), (*(o_+d*L*.72+Z*1.0), .50), (*(o_+d*L+Z*.55), .42)], 12, 3); tips.append((o_+d*L+Z*.6, d))
        sculpt.group = 'Foot%d' % s
        for p, d in tips: spike('d8d2c0', p, d-Z*.22, .36, 1.5, 9)
        for i in range(n0, len(sculpt.mesh.coords)): q = V(sculpt.mesh.coords[i]); sculpt.mesh.coords[i] = V((q.x, q.y, max(q.z, .14)))
        for i in range(11):                               # fur down from the edge of the box over the gap
            y = -3.6+8.0*i/10; sculpt.group = 'Box'; L = 2.6+2.6*rnd.random()*(1-.5*i/10); line(fur[i % 4], [(s*(W-.7), y, z0+.4, 0), (s*(W-.2), y, z0-.4, .60, .26), (s*(W-.3), y+.2, z0-L*.6, .46, .20), (s*(W-.6), y+.4, z0-L, 0)], Y, 7, 3)
    for s in sides:
        H, K, A = [m_(J[q], s) for q in ('hip', 'knee', 'ankle')]; sculpt.group = 'Thigh_%d' % s
        for i in range(12): t = tau*i/12; q = V((cos(t), sin(t), 0)); line(fur[i % 4], [(*(H+q*.9+Z*1.6), 0), (*(H+q*1.7+Z*.6), .55, .26), (*(H+q*1.95-Z*1.2), .40, .20), (*(H+q*1.7-Z*(2.6+rnd.random())), 0)], q.cross(Z), 7, 3)
        a, e, w = arm_path(s); sculpt.group = 'Arm%d' % s; egg(woodd, e, (.3, .3, .3), n=6, r=4); nn = '.L' if s > 0 else '.R'; sculpt.group = 'Hand'+nn; egg(woodd, w, (.3, .3, .3), n=6, r=4); f = (w-e).normalized(); th = V((-.25*s, -1, 0)); th = (th-f*th.dot(f)).normalized(); info.setdefault('hands', {})[nn] = (f, th)
    info['grip'] = m_(J['wrist'], -1); info['like'] = (-28, 22); info['face'] = tuple(eo+V((0, 0, .5))); info['facew'] = 20
    r = finish(name, F, None, dict(Box='Chest', Lid_Box='Head', Throat='Chest', Eye_ball='Ball'), {}, {'Metal_': (.5, .4)}, neck=(16.6, .1), extra=[('Ball', eo, eo+V((0, -3, 0)), 'Chest')])
    gape = {'v': 0.}; piv = HZ-V((0, 0, r.rest_shift)); ec = eo-V((0, 0, r.rest_shift))
    def more(m, c, f):
        N = {'Stand': 180, 'Walk': r.w.CYCLE}.get(c, 60); a = tau*f/N; o = -.06+.07*sin(2*a) if c == 'Stand' else -.10+.12*abs(sin(a)) if c == 'Walk' else gape['v']
        look = .38*step(.15, .20, f/N)*(1-step(.42, .47, f/N))-.42*step(.55, .60, f/N)*(1-step(.85, .90, f/N)) if c == 'Stand' else 0
        m['Head'] = m['Chest']@pivot(piv, rx(o)); m['Ball'] = m['Chest']@pivot(ec, rz(look)@rx(.10*sin(a)))
    mv = Moves(r, .06, None, 2.2, .6, .0, .3, more, wide=.6, low=.5)
    base_k = mv.keys('Attack', [(0, {}, 's'), (16, dict(hip=(0, 1.6, -2.4), chest=(-.22, 0, 0)), 's'), (26, dict(hip=(0, 1.8, -2.6), chest=(-.24, 0, 0)), 's'), (34, dict(hip=(0, -3.2, 0), chest=(.26, 0, 0)), 'i'), (44, dict(hip=(0, -3.0, -1.0), chest=(.22, 0, 0)), 'o'), (66, {}, 's')])
    def bite(f): gape['v'] = -.06+.34*step(4, 22, f)*(1-step(31, 36, f))-.52*step(31, 36, f)*(1-step(44, 52, f)); return base_k[2](f)
    hit_ = mv.hit()
    def ouch(f): gape['v'] = .25*sin(pi*f/28); return hit_[2](f)
    mv.run([('Attack', 66, bite), (hit_[0], hit_[1], ouch)], (22, 35), (320, 300), marks=dict(hit_at=35/60))


# ---- REAPER = Hood_Mage (types 136 to 138): tall hood drawn over a black face with two points of light, short ragged cape, skull on a cord, long round apron before the robe, bare bony arms and feet, gnarled scythe, floats -------------
def hood(name, robe, robel, robed, front_, bone, wood, glow):
    from creatures import finish_floating
    start(hip=(1.6, .8, 13), knee=(1.9, -.6, 9.4), ankle=(1.8, 1.1, 6.0), shoulder=(4.1, -.2, 23.0), elbow=(6.6, .8, 17.8), wrist=(6.9, -2.6, 13.2), neck=(0, -1.6, 25.2), waist=(0, .8, 16.4), hips=(0, .8, 13.4)); trim = blend(front_, '3a1c0c', .35)
    fold = lambda t: sin(7*t+sin(2*t)); n = 64
    def cloth(group, c, rows_, ragged, dark, inside=.45): # rows = (z, w, h, y): a hanging cloth with folds and a torn hem, closed inside
        sculpt.group = group; R_ = []; m = len(rows_)-1
        for i, (z, w, h, y) in enumerate(rows_):
            v = i/m; row = []
            for j in range(n): t = tau*j/n; f = .46*v*fold(t); zz = z-(ragged*(abs(sin(5.5*t+.6))+.6*abs(sin(13*t)))-ragged*.7)*step(.72, 1, v); row.append(sculpt.vertex(V(((w+f)*sin(t), y-(h+f)*cos(t), zz)), c, .84+.16*fold(t)*v))
            R_.append(row)
        for k_, up_ in ((.35, .4), (1.5, 3.0)): R_.append([sculpt.vertex(V(sculpt.mesh.coords[q])+Z*up_-V((sin(tau*j/n), -cos(tau*j/n), 0))*k_, dark, inside) for j, q in enumerate(R_[m])])
        sculpt.mesh.surface(R_)
    cloth('Robe', robe, [(22.5, 3.4, 2.8, .5), (19, 3.7, 3.0, .7), (16, 3.6, 3.0, .8), (13, 3.8, 3.2, .9), (10, 4.2, 3.6, 1.0), (7.4, 4.6, 3.9, 1.1)], .9, robed)
    sculpt.group = 'Robe'; sculpt.mesh.surface([[sculpt.vertex(V((3.8*sin(tau*j/24), .9-3.2*cos(tau*j/24), 11)), robed, .35) for j in range(24)], [sculpt.vertex(V((0, .9, 11.2)), robed, .3)]]); sculpt.mesh.surface([[sculpt.vertex(V((3.8*sin(tau*j/24), .9-3.2*cos(tau*j/24), 11)), robed, .35) for j in range(24)][::-1], [sculpt.vertex(V((0, .9, 11.2)), robed, .3)]])
    def apron(w0, w1, za, zb_, lift, c, round_):          # panel before the robe, round or torn below
        g = [[V((x*(w0+(w1-w0)*v)*(1 if not round_ else sqrt(max(.02, 1-max(0, (v-.62)/.38)**2.4))), .95-(3.25+.9*v**1.4+lift-.55*x*x), za+(zb_-za)*v-(0 if round_ else .7*abs(sin(4.5*x+1))*step(.8, 1, v)))) for x in (-1+2*j/14 for j in range(15))] for v in (i/16 for i in range(17))]
        sculpt.group = 'Robe'; patch(c, g, lambda a, b: .88+.12*sin(b*11)); patch(blend(c, '000000', .4), [[p+Y*.16 for p in q][::-1] for q in g]); e = [q[0] for q in g]+(g[-1][1:-1] if not round_ else [])+[q[-1] for q in g[::-1]]; line(trim, [(*e[0], 0)]+[(*p, .20, .16) for p in e[1:-1]]+[(*e[-1], 0)], Y, 7, 1)
    apron(1.7, 2.0, 18.6, 6.6, .25, blend(front_, robe, .18), False); apron(2.7, 2.7, 18.8, 10.4, .55, front_, True)
    # bare bony arms and feet
    skin_ = blend(bone, 'ffffff', .12); legs_ = [m_(J[q], 1) for q in ('hip', 'knee', 'ankle')]
    arms(skin_, (1.05, .80, .66, .80, .60), 'fist', .78, .44, blend(bone, 'f0e8ff', .5), .5, left='claw')
    for s in sides:
        H, K, A = [m_(J[q], s) for q in ('hip', 'knee', 'ankle')]; sculpt.group = 'Leg%d' % s; limb(skin_, [(*H, 1.0), (*K, .85), (*A, .62)], 14, 4); sculpt.group = 'Foot%d' % s; egg(skin_, A-Z*.3, (.95, 1.0, .75), n=12, r=8)
        for j in range(4): x = -.9+.6*j; line(skin_, [(*(A+V((x*.5, -.3, -.3))), 0), (*(A+V((x*.8, -1.0, -.7))), .44), (*(A+V((x*1.2, -2.2, -1.5))), .34), (*(A+V((x*1.3, -2.9, -2.3))), .22), (*(A+V((x*1.35, -3.2, -2.9))), 0)], X, 9, 3)
    cloth('Cape', blend(robe, robel, .25), [(25.7, 2.5, 2.3, -.6), (25.0, 4.6, 3.3, -.3), (23.8, 6.1, 3.9, 0), (21.6, 7.4, 4.6, .4), (18.8, 8.3, 5.2, .7), (16.6, 8.6, 5.5, .8)], .8, robed)
    sculpt.group = 'Cape'
    for i in range(2): line((trim, front_)[i], [((3.95+.62*i)*sin(t), -.42-(3.05+.32*i)*cos(t), 25.15-.42*i, .32, .24) for t in (tau*j/36 for j in range(-1, 38))], Z, 8, 1)
    line('3a2a1c', [(-1.9, -3.4, 24.0, 0), (-1.5, -4.35, 22.6, .13), (0, -5.0, 20.9, .13), (1.5, -4.35, 22.6, .13), (1.9, -3.4, 24.0, 0)], X, 6, 4)
    n0 = len(sculpt.mesh.coords); g0 = sculpt.group; skull2('e4dcc8', 'f6f0e0', 'a89c80', '140c0a', V((0, 0, 0)), 1.0); keep = sculpt.mesh.weights if hasattr(sculpt.mesh, 'weights') else None
    if keep is not None: keep[n0:] = ['Pendant']*(len(sculpt.mesh.coords)-n0)
    tn = M.Rotation(.10, 3, 'X'); sculpt.mesh.coords[n0:] = [V((0, -5.35, 20.4))+tn@(V(q)*.36) for q in sculpt.mesh.coords[n0:]]
    # hood: high, its point falls back, the front edge hangs over the brow
    sculpt.group = 'Hood'; rows = []; back = []; m = 16
    for i in range(m+1):
        v = i/m; r_ = 3.75*sin(pi*(.30+.70*v))+.12*sin(9*v) if i < m else 0; y = -5.0+8.4*v+.8*v*v; cz = 27.2+1.9*v**1.6-1.2*max(0, v-.7); st_ = 1.28-.22*v
        rows.append([sculpt.vertex(V((r_*sin(t)*(.94-.10*max(0, cos(t))), y-1.0*(1-v)**2*max(0, cos(t))+.7*(1-v)*max(0, -cos(t)), cz+r_*st_*cos(t)+.7*(1-v)*max(0, cos(t))**3)), robe, .80+.20*max(0, cos(t))+.08*sin(5*t+6*v)) for t in (tau*j/40 for j in range(40))] if i < m else [sculpt.vertex(V((0, y+.8, cz-.4)), robe)])
    sculpt.mesh.surface(rows); a0 = rows[0]
    for i in range(7): k_ = 1-.14*i; back.append([sculpt.vertex(V((sculpt.mesh.coords[q][0]*k_, sculpt.mesh.coords[q][1]+.25+1.0*i, 27.2+(sculpt.mesh.coords[q][2]-27.2)*k_)), robed if i < 2 else '0c0a0c', .45-.05*i) for q in a0])
    back.append([sculpt.vertex(V((0, 2.4, 27.2)), '0c0a0c', .2)]); sculpt.mesh.surface([q[::-1] for q in back] if False else back[::1]); line(blend(robe, robel, .55), [(*sculpt.mesh.coords[q], .40, .34) for q in a0+a0[:2]], Y, 9, 1)
    face = clay('Head', '1c161a', [(0, -2.2, 27.6, 2.2, 1.9, 2.7), (0, -3.0, 26.0, 1.5, 1.4, 1.4), [(0, -3.8, 27.9, .45), (0, -4.35, 26.9, .55)]], .16, 4, 900)
    sculpt.group = 'Glow'
    for s in sides: p = face.front(s*.95, 28.3, .02); egg(glow, p, (.33, .20, .33), n=12, r=8); egg('fffbe8', p-Y*.14, (.16, .10, .16), n=8, r=6)
    def scythe(gr, d, kn):
        w = d.cross(kn).normalized(); at = lambda q, a=0, b=0: gr+d*q+kn*a+w*b; sculpt.group = 'Shaft'; rnd = random.Random(4)
        line(wood, [(*at(-13), 0), (*at(-12.6, .1), .42), (*at(-9, -.25, .1), .50), (*at(-5.5, .25, -.1), .44), (*at(-1.5), .46), (*at(2), .46), (*at(5, -.25, .15), .56), (*at(8.5, .30, -.1), .52), (*at(11.4, -.1), .72), (*at(13.2, .1), 1.05), (*at(14.8, .1), 1.15), (*at(16.0, 0), .75), (*at(16.4), 0)], w, 14, 5)
        for q, t in ((-8.2, .5), (-4.4, 2.6), (5.8, 1.4), (9.6, 4.0)): v = kn*cos(t)+w*sin(t); egg(blend(wood, '2a140a', .3), at(q)+v*.42, (.42, .42, .5), n=10, r=7)
        for q in (12.2, 15.4): ring('5a3a22', at(q), d, 1.02, .22, .20, 18, 7)
        sculpt.group = 'Metal_Blade'; n_ = 16; O_ = [at(14.9+1.0*sin(u*2.4)-5.4*u**2.0, .6+9.6*u, 0) for u in (i/n_ for i in range(n_+1))]; Q = [at(12.9+1.1*sin(u*2.3)-3.7*u**1.9, .6+9.4*u, 0) for u in (i/n_ for i in range(n_+1))]; ff = sculpt.mesh.faces; mid = [a.lerp(b, .55) for a, b in zip(O_, Q)]
        for col, A, B_, ta, tb in (('3c4048', O_, mid, .12, .30), ('a8aeb8', mid, Q, .30, 0)):
            for sg in (1, -1):
                a = [sculpt.vertex(q+w*sg*ta*(1-i/n_), col) for i, q in enumerate(A)]; b = [sculpt.vertex(q+w*sg*tb*(1-i/n_), col) for i, q in enumerate(B_)]
                for i in range(n_): ff.append((a[i], a[i+1], b[i+1], b[i]))
        spike('6a6e78', at(14.0, -.7), (-kn+d*.35), .62, 2.6, 10)
    def robe_w(g, p): a = 1-step(10, 17, p.z); c = step(14.6, 18.6, p.z); return {'Hips': (1-a)*(1-c), 'Skirt': a*(1-c), 'Chest': c}
    def cape_w(g, p): u = .97*step(2.6, 5.6, abs(p.x))*(1-.25*step(3.0, 5.4, p.y)); return {'Chest': 1-u, 'Upper'+('.L' if p.x > 0 else '.R'): u}
    r = finish_floating(name, scythe, dict(Robe=robe_w, Cape=cape_w, Pendant='Chest', Hood='Head'), {'Robe': .7, 'Cape': .8}, [('Skirt', V((0, .8, 15)), V((0, .8, 7)), 'Hips')], neck=(25.6, 1.6), blade=(0, -1, 0))
    info['like'] = (25, 6); info['face'] = (0, -3, 30.4); info['facew'] = 14
    def more(m, c, f): a = tau*f/{'Stand': 180, 'Walk': 90}.get(c, 60); m['Skirt'] = T(m['Hips']@V((0, .8, 15)))@rx(.08*sin(a*2-.8)+(.20 if c == 'Walk' else .03))@ry(.05*sin(a))@T(-V((0, .8, 15)))
    mv = Moves(r, .16, ((-2.2, -6.0, -4.8), (-.06, .02, 1), (-.8, .7, -.4)), more=more, l=tuple(r.L0['.L']+V((-.3, -1.4, 1.4))), edge=(-.7, -.7, 0))
    def drift(f):
        a = tau*f/90; q = dict(mv.POSE); q['hip'] = (.4*sin(a), 0, .6*sin(2*a)); q['chest'] = (.26+.03*sin(2*a), .03*sin(a), 0); q['head'] = (-.18, 0, 0); q['search'] = 'new' if f == 0 else 'on'; return mv.done(r.solve(q), 'Walk', f)
    def stand(f):
        a = tau*f/180; q = dict(mv.POSE); q['hip'] = (.3*sin(a), 0, .9*sin(2*a)); q['chest'] = (.16+.02*sin(2*a), 0, .03*sin(a)); q['head'] = (-.04, 0, .10*sin(a+.6)); q['search'] = 'new' if f == 0 else 'on'; return mv.done(r.solve(q), 'Stand', f)
    save(r, [('Stand', 180, stand), ('Walk', 90, drift), slash(mv, .9, out=1.0), mv.hit()], (20, 31), marks=dict(hit_at=31/60), walk=None)


# ---- SPECTER (types 149 to 151): a ghost like a crumpled sheet (user: 'sieht in der Zeichnung wie ein Geist aus'): torn peaks on the crown, one dark hole for a face with two sparks, arms like sleeves lifted at the elbow with three long hanging fingers, tatters below --
def spectre(name, g, gl, gd, glow):
    bpy.ops.wm.read_factory_settings(use_empty=True); sculpt.start(); O = V((0, 0, 13)); rnd = random.Random(13); pale = blend(g, gl, .72); soft = blend(g, gl, .38); dark = blend(gd, '08060a', .75)
    with Skin(.17, 6, 7600) as k:
        sculpt.group = 'Body'; egg(pale, (0, .6, 14.2), (4.7, 4.6, 4.7), n=30, r=20); egg(pale, (0, 1.2, 10.2), (4.7, 4.3, 4.0), n=28, r=18); egg(pale, (0, 1.8, 17.2), (3.5, 3.5, 2.7), n=24, r=14)
        for s in sides: limb(pale, [(s*.1, -4.6, 17.35, .80), (s*1.7, -4.5, 17.55, .85), (s*3.4, -3.3, 16.9, .85), (s*4.1, -2.1, 14.6, .75), (s*3.5, -2.9, 12.2, .65), (s*2.0, -3.5, 10.9, .6), (s*.2, -3.8, 10.4, .6)], 14, 4)          # hem of the hood round the face
        for p in (((-1.6, 1.6, 18.4, 1.9), (-3.0, 2.6, 21.0, 1.15), (-4.6, 3.4, 22.8, .22)), ((1.9, 1.4, 18.6, 1.8), (2.6, 1.8, 21.6, 1.05), (2.2, 2.6, 24.0, .20)), ((3.4, 2.6, 16.6, 1.6), (5.2, 3.8, 18.8, .95), (6.0, 5.2, 20.4, .20)), ((-3.6, 3.0, 15.4, 1.6), (-5.4, 4.6, 16.8, .95), (-6.6, 6.4, 17.4, .20)), ((.6, 4.2, 15.0, 1.7), (.9, 6.8, 16.4, 1.0), (.4, 9.2, 16.8, .20)), ((2.0, 4.0, 11.6, 1.5), (3.0, 6.2, 11.6, .85), (3.4, 8.2, 12.4, .18))): limb(pale, p, 14, 5)          # peaks of the cloth
        for i in range(11):                               # tatters
            t = tau*(i+.4)/11; q = V((sin(t), -cos(t), 0)); L = (5.4, 3.6, 6.2, 3.4, 4.8, 6.6, 3.8, 5.8, 3.4, 5.2, 4.2)[i]; a = V((0, 1.3, 8.8))+q*3.4; limb(pale, [(*a, 1.40), (*(a+q*.55-Z*L*.55), .78), (*(a+q*.2+V((0, 1.0, 0))-Z*L), .16)], 12, 4)
        for s in sides: limb(pale, [(s*3.4, .2, 13.6, 2.1), (s*5.6, -.8, 15.8, 1.75), (s*7.3, -1.6, 16.6, 1.55), (s*8.3, -2.2, 16.2, 1.45)], 16, 5); limb(pale, [(s*7.2, -1.2, 16.6, 1.2), (s*7.9, -.2, 18.4, .7), (s*8.4, .9, 19.6, .16)], 12, 4)          # lifted sleeve with a torn point at the elbow
    sculpt.group = 'Body'; egg(dark, (0, -2.0, 13.9), (3.75, 2.55, 3.45), n=36, r=22)          # fills the whole opening: a hole, no ball
    sculpt.group = 'Glow'
    for s in sides: egg(blend(glow, '000000', .35), (s*1.25, -4.36, 14.3), (.56, .22, .66), (0, s*.10, s*-.25), 16, 10); egg('fffdf0', (s*1.22, -4.54, 14.3), (.30, .15, .38), (0, s*.10, s*-.25), 12, 8)
    for s in sides:
        sculpt.group = 'Arm%d' % s
        # SICKLE hand (user): one broad blade that rises out of the sleeve, bows over and hooks back in with its point
        way_ = [V((s*x, y, z)) for x, y, z in ((7.6, -1.9, 16.4), (9.2, -2.8, 17.3), (11.0, -3.8, 16.2), (12.0, -4.7, 13.2), (11.7, -5.5, 9.8), (10.3, -6.0, 7.0), (8.3, -6.2, 5.2))]; S_ = [V(q) for q in sculpt.spline(way_, 5)]; m = len(S_)-1; n_ = V((0, -1, -.25)).normalized(); wd = lambda u: (1.15+.95*sin(pi*min(1, .10+u*1.35)))*max(0, 1-u**2.6)
        O_, I_ = [], []
        for i, p in enumerate(S_): u = i/m; d = (S_[min(m, i+1)]-S_[max(0, i-1)]).normalized(); side = d.cross(n_).normalized(); side = side if side.dot(V((s*8.6, p.y, 10.5))-p) > 0 else -side; O_.append(p-side*wd(u)*.62); I_.append(p+side*wd(u)*.88)
        M1 = [a.lerp(b_, .42) for a, b_ in zip(O_, I_)]; M2 = [a.lerp(b_, .74) for a, b_ in zip(O_, I_)]; ff = sculpt.mesh.faces
        for col, A_, B_, ta, tb in ((gl, O_, M1, .10, .46), ('f6f2e6', M1, M2, .46, .30), (blend(gd, g, .45), M2, I_, .30, 0)):          # light back, dark ground edge on the inside
            for sg in (1, -1):
                a = [sculpt.vertex(q+n_*sg*ta*(1-(i/m)**3), col) for i, q in enumerate(A_)]; b = [sculpt.vertex(q+n_*sg*tb*(1-(i/m)**3), col) for i, q in enumerate(B_)]
                for i in range(m): ff.append((a[i], a[i+1], b[i+1], b[i]))
        for sg in (1,):
            a = [sculpt.vertex(q+n_*.10*(1-(i/m)**3), gl) for i, q in enumerate(O_)]; b = [sculpt.vertex(q-n_*.10*(1-(i/m)**3), gl) for i, q in enumerate(O_)]
            for i in range(m): ff.append((a[i], a[i+1], b[i+1], b[i]))
        for i in range(7):                                # torn cuff
            t = tau*i/7; c_ = V((s*8.5, -2.4, 16.2)); d = V((s*.80, -.50, .05)).normalized(); u1 = fk.across(d); u2 = d.cross(u1); q = u1*cos(t)+u2*sin(t); line(pale, [(*(c_+q*1.0-d*1.2), 0), (*(c_+q*1.35-d*.2), .62, .34), (*(c_+q*1.45+d*.9), .40, .22), (*(c_+q*1.35+d*(1.7+.6*(i % 2))), 0)], d.cross(q), 8, 3)
    way = [V(q) for q in ((0, 1.2, 16.8), (0, 2.6, 20.6), (0, 3.2, 24.0), (0, 2.6, 26.8), (0, .8, 29.0))]; sculpt.group = 'Horn_'; limb(pale, [(*p, r_) for p, r_ in zip(way, (1.9, 1.35, .95, .55, .12))], 14, 5)          # the peak that whips out
    B = [('Root', O, O+Z*4, None)]+[('H%d' % i, way[i], way[i+1], 'Root' if i == 0 else 'H%d' % (i-1)) for i in range(4)]+[('Arm'+n, V((s*3.6, 0, 13.6)), V((s*7.9, -2.0, 16.4)), 'Root') for n, s in SIDES.items()]+[('Claw'+n, V((s*7.9, -2.0, 16.4)), V((s*11.5, -5, 11)), 'Arm'+n) for n, s in SIDES.items()]+[('Hem', V((0, 1.6, 9.6)), V((0, 2.2, 4)), 'Root')]
    def w(gr, p):
        n = '.L' if p.x > 0 else '.R'; x = abs(p.x)
        if gr.startswith('Arm'): return {'Claw'+n: 1}
        if gr == 'Horn_': u = max(0, min(3.99, min(((way[q].lerp(way[q+1], t_)-p).length, q+t_) for q in range(4) for t_ in (0, .25, .5, .75, 1))[1])); i = int(u); k_ = u-i; return {'H%d' % i: 1-k_*.5, 'H%d' % min(3, i+1): k_*.5} if i < 3 else {'H3': 1}
        if gr == 'Glow': return {'Root': 1}
        a = step(3.6, 6.4, x)*step(11.5, 13.0, p.z)*(1-step(1.6, 3.2, p.y)); h = (1-step(6.6, 11.0, p.z))*(1-a); return {'Root': (1-a)*(1-h), 'Arm'+n: a, 'Hem': h}
    info['like'] = (-34, 14); info['face'] = (0, -4, 14); info['facew'] = 17; c = Creature(name, F, B, w)
    def mv(f, N, lean=0., op=0., whip=0., shift=(0, 0, 0), turn=0.):
        a = tau*f/N; L = {'Root': I(shift[0]+.4*sin(a), shift[1], shift[2]+1.1*sin(2*a))@rz(turn)@rx(lean+.05*sin(2*a))@ry(.07*sin(a)), 'Hem': rx(.14*sin(2*a-.9)-.35*lean)@ry(.10*sin(a-.6))}
        for i in range(4): L['H%d' % i] = rx(.10*sin(2*a-.7*i)+whip-(.62, .55, .60, .50)[i])          # at rest it lies on the back, it whips out in the attack
        for n, s in SIDES.items(): L['Arm'+n] = rz(-s*(.10*sin(2*a)+op))@ry(-s*.10*sin(2*a+.6)); L['Claw'+n] = rx(.10*sin(2*a-.6)-.7*op)@rz(s*.5*op)
        return c.pose(L)
    def cut(f): p = step(0, 18, f)*(1-step(24, 30, f)); q = step(24, 30, f)*(1-step(42, 66, f)); return mv(f, 66, -.25*p+.40*q, -.6*p+.70*q, -.10*p+.95*q, (0, 2*p-6*q, 1.5*p-1.0*q))
    def cast(f): p = step(0, 40, f)*(1-step(58, 62, f)); q = step(58, 62, f)*(1-step(72, 92, f)); return mv(f, 92, -.18*p+.22*q, .95*p-.3*q, .5*p+.2*q, (.12*p*sin(f*1.9), 1.5*p-3*q, 2.0*p))      # EnemyAI_Spectre1 $1AD352 state $22: spreads its claws, trembles, lets the shot go at 60
    ship(c, [('Stand', 120, lambda f: mv(f, 120)), ('Walk', 80, lambda f: mv(f, 80, .24, -.1)), ('Hit', 26, lambda f: mv(0, 26, -.35*sin(pi*f/26), -.4*sin(pi*f/26), 0, (0, 2.5*sin(pi*f/26), 0))), ('Attack', 66, cut), ('Cast', 92, cast)], size=(300, 290), width=42, centre=(0, -1, 14), marks=dict(hit_at=29/60), pictures=[('a', 'Stand', 0, -28, 10), ('b', 'Stand', 40, 150, 14), ('c', 'Walk', 25, 60, 8), ('d0', 'Attack', 20, 40, 10), ('d1', 'Attack', 32, 40, 10)])
