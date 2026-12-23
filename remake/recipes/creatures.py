"""The other enemies, on lib/monsterkit.py after their sprites (2026-12-23, user: on my own): Fox_Mage (type 156), Hood_Mage (136 to 138), Spinner (157, 170) on two legs; Worm (7 to 9), Ghost (32 to 34), Mimic (44 to 46), Mushroom (54 to 56), Harpy_Bird (125 to 127),
Bone_Heap (143 to 145), Spectre (149 to 151), Fire_Demon (160), Gola (162) with bones of their own.  Same call as monsters.py; writes game/near/monsters/."""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1]/'lib')]
from math import atan2
from monsters_base import *
F = 'monsters'
b4 = lambda q: q.to_4x4()
def I(x, y, z): return T(V((x, y, z)))
def tube(group, c, pts, n=16, k=4, axis=X, gain=None): sculpt.group = group; limb(c, pts, n, k, axis)


# ---- FOX MAGE: old fox on his hind legs in a violet hooded robe, open in front, grey belly fur, big tail under the hem ------------------------------------------------------------------------------------
def fox(name, robe, robel, robed, fur, furl, grey):
    start(hip=(2.3, 1.0, 12.4), knee=(3.0, -1.6, 7.6), ankle=(3.0, 1.2, 2.6), shoulder=(4.8, .2, 21.4), elbow=(6.8, 1.0, 16.4), wrist=(7.0, -2.2, 12.4), neck=(0, -1.8, 23.4), waist=(0, .8, 15), hips=(0, 1.0, 12.6))
    k = clay('Body', grey, [(0, 1.0, 13, 3.2, 2.8, 2.6), (0, .6, 16.6, 3.5, 2.9, 3.0), (0, .2, 20.6, 4.2, 3.2, 3.2), ('s', [(2.0, 0, 22, 1.8), (4.6, .2, 21.6, 1.7)]), [(0, 0, 21.8, 2.3), (0, -1.8, 24.6, 2.0)]], tris=2400)
    sculpt.group = 'Body'; rnd = random.Random(4)
    for i in range(16): x = rnd.uniform(-1.8, 1.8); z = 12.4+8.5*i/15; p = k.front(x, z, -.05); line((grey, furl)[i % 2], [(*(p+Z*.9), 0), (*(p-Y*.35), .5, .25), (*(p-Y*.6-Z*1.4), 0)], X, 8, 3)
    legs(fur, (2.2, 1.9, 1.4, 1.2, .9), 'toes', .95, 3, 'ece4d0', tris=1200)
    arms(fur, (1.7, 1.4, 1.1, 1.15, .85), 'claw', .92, None, 'ece4d0')
    # robe: open in front, falls to the ground behind
    sculpt.group = 'Robe'; n, m = 64, 24
    def at(t, v, d=0.):
        z = 23.2-22.4*v; w = 4.4+1.2*step(0, .25, v)+1.5*v; h = 3.5+.8*step(0, .25, v)+2.6*v*step(-1, .4, -cos(t)); f = .38*v*sin(8*t+1.2*sin(2*t))
        return V(((w+d+f)*sin(t), .6-(h+d+f)*cos(t)+.8*v*max(0, -cos(t)), z))
    ts = [.55+(tau-1.1)*j/n for j in range(n+1)]
    o = [[sculpt.vertex(at(t, i/m), robe, .84+.16*sin(8*t+1.2*sin(2*t))*i/m) for t in ts] for i in range(m+1)]; q = [[sculpt.vertex(at(t, i/m, -.35), robed, .6) for t in ts] for i in range(m+1)]; f = sculpt.mesh.faces
    for i in range(m):
        for j in range(n): f.append((o[i][j], o[i][j+1], o[i+1][j+1], o[i+1][j])); f.append((q[i+1][j], q[i+1][j+1], q[i][j+1], q[i][j]))
        f.append((o[i][0], o[i+1][0], q[i+1][0], q[i][0])); f.append((q[i][n], q[i+1][n], o[i+1][n], o[i][n]))
    for j in range(n): f.append((o[m][j], o[m][j+1], q[m][j+1], q[m][j]))
    for e in (0, n): line(robel, [(*at(ts[e], i/14, .05), 0 if i in (0, 14) else .34, .26) for i in range(15)], X, 8, 1)
    for s in sides:                                       # wide sleeves
        a, e, w = arm_path(s); d = (w-e).normalized(); u = (e-a).normalized(); sculpt.group = 'Sleeve%d' % s
        line(robe, [(*(a-V((s*1.4, 0, -.4))), 0), (*(a-V((s*.4, 0, -.1))), 2.2), (*(a+u*1.6), 2.35), (*(e-u*.4), 2.2), (*(e+d*1.2), 2.4), (*(w-d*1.0), 2.9), (*(w-d*.2), 3.0), (*(w-d*1.2), 0)], Y, 20, 3); ring(robel, w-d*.35, d, 2.95, .30, .22, 24, 8)
    face = clay('Head', fur, [(0, -3.4, 27.0, 3.0, 3.1, 2.8), [(0, -5.4, 26.4, 1.7), (0, -8.2, 25.6, 1.15), (0, -10.4, 25.2, .75)], (0, -7.4, 24.7, .95, 2.4, .6), ('s', 2.0, -4.6, 25.8, 1.3, 1.3, 1.2), ('s', 1.3, -5.4, 28.0, .9, .8, .45)], .12, 5, 3400)
    sculpt.group = 'Head'; egg('17100e', (0, -11.1, 25.4), (.5, .42, .42), n=12, r=8)
    for s in sides:
        line('1c100c', [(0, -10.9, 24.95, 0), (s*.6, -9.6, 24.95, .09), (s*1.05, -7.2, 25.2, .09), (s*1.5, -5.6, 25.9, 0)], Z, 6, 4); spike('f0e8d4', V((s*.5, -9.9, 25.0)), V((0, 0, -1)), .18, .8, 7)
        for i in range(6): z = 25.6-.35*i; line((grey, furl)[i % 2], [(s*(2.4-.15*i), -4.9+.15*i, z, 0), (s*(3.0-.1*i), -4.7, z-.7, .55, .3), (s*(3.1-.2*i), -4.4, z-2.4, 0)], Y, 8, 3)
        line(fur, [(s*1.7, -2.4, 28.8, 0), (s*2.2, -2.3, 29.6, 1.15, .45), (s*3.2, -1.9, 31.6, .95, .35), (s*3.7, -1.6, 33.0, 0)], Y, 14, 3); line('3a2420', [(s*2.1, -2.7, 29.6, 0), (s*3.0, -2.3, 31.4, .55, .12), (s*3.4, -2.0, 32.4, 0)], Y, 9, 3)
        for i in range(4): line(furl, [(s*(.4+.3*i), -10.5+.4*i, 25.4, 0), (s*(1.6+.4*i), -10.2+.6*i, 25.9-.4*i, .045), (s*(2.8+.4*i), -9.4+.7*i, 25.9-.9*i, 0)], Z, 5, 2)
    head_eyes(((1.35, 0, 27.0), .62, .05, .78), on=face, deep=.45, ball='f0e2a8', iris='3a5ad0', pupil='0e0a10', lid=fur, rim='2a1712', slope=.40, open_=.14, under=-.45, size=(.6, .52, .24))
    sculpt.group = 'Hair'                                 # grey forelock, hood behind
    for i in range(7): x = -1.5+.5*i; line((grey, furl)[i % 2], [(x*.6, -2.6, 29.6, 0), (x, -3.4, 30.8, .5, .3), (x*1.4, -5.0, 30.6, .4, .25), (x*1.6, -6.0, 29.4, 0)], X, 8, 3)
    line(robe, [(4.0*sin(t), -.4-2.6*cos(t)+1.2*(cos(t) < 0)*abs(cos(t)), 25.6+4.6*max(0, 1-abs(t-pi)/1.9)**.6*1.0-1.2*max(0, cos(t)), 1.15, 1.0) for t in (.45+(tau-.9)*i/26 for i in range(27))], Z, 12, 1)
    with Skin(.2, 6, 1400): egg(robe, (0, 2.6, 27.0), (3.9, 2.6, 4.2), n=24, r=14); egg(robe, (0, 3.8, 23.8), (3.6, 2.0, 2.6), n=20, r=12)
    tube('Tail', fur, [(0, 4.4, 8.0, 1.6), (0, 7.4, 5.0, 2.3), (0, 10.4, 3.4, 2.5), (0, 13.2, 3.4, 2.0)], 18); sculpt.group = 'Tail'; egg(furl, (0, 15.0, 3.8), (1.5, 2.2, 1.5), n=16, r=10); spike(furl, V((0, 16.2, 4.0)), V((0, 1, .25)), 1.0, 2.4, 12)
    def robe_w(g, p): a = 1-step(9, 15, p.z); c = step(13.4, 17.6, p.z); return {'Hips': (1-a)*(1-c), 'Skirt': a*(1-c), 'Chest': c}
    def slv(g, p):
        n = '.R' if g.endswith('-1') else '.L'; a, e, w = [m_(J[q], 1 if n == '.L' else -1) for q in ('shoulder', 'elbow', 'wrist')]; f = step(-1.4, 1.4, (p-e).dot(((e-a).normalized()+(w-e).normalized()).normalized())); return {'Upper'+n: 1-f, 'Fore'+n: f}
    r = finish(name, F, None, dict(Robe=robe_w, Sleeve=slv, Tail='Tail'), {'Robe': .7}, None, neck=(23.6, 2.0), stride=.6, extra=[('Skirt', V((0, .8, 13)), V((0, .8, 2)), 'Hips'), ('Tail', V((0, 4.2, 8)), V((0, 12, 3.4)), 'Hips')])
    def more(m, c, f):
        N = {'Stand': 180, 'Walk': r.w.CYCLE}.get(c, 60); a = tau*f/N; m['Skirt'] = T(m['Hips']@V((0, .8, 13)))@rx(.02*sin(2*a))@ry(.05*sin(a-.7) if c == 'Walk' else .012*sin(a))@T(-V((0, .8, 13))); m['Tail'] = m['Hips']@pivot(V((0, 4.2, 8)), rz(.22*sin(a)))
    mv = Moves(r, .07, None, 1.0, .2, .6, .4, more, l=(2.2, -2.6, -8.4), rr=(-2.2, -2.6, -8.4))
    U = dict(r=(-3.0, -5.8, 5.6), rp=(-1, .4, -.3), chest=(-.06, 0, -.16), head=(-.02, 0, .12)); D = dict(r=(-1.0, -9.2, .6), rp=(-1, .4, -.4), chest=(.16, 0, .20), hip=(0, -.8, -.4), head=(-.10, 0, -.1), l=(3.4, .6, -7.8))
    mv.run([mv.keys('Attack', [(0, {}, 's'), (20, U, 's'), (32, dict(U, r=(-3.2, -5.4, 6.2)), 's'), (39, D, 'i'), (56, D, 's'), (80, {}, 's')]), mv.hit()], (26, 42), marks=dict(cast_at=39/60))


# ---- HOOD MAGE: empty hood over glowing eyes, ragged green robe, violet bone hands, floats, scythe with a pick ----------------------------------------------------------------------------------------------------------
def hood(name, robe, robel, robed, front_, bone, wood, glow):
    start(hip=(1.6, .6, 13), knee=(1.9, -.8, 9.4), ankle=(1.8, .9, 6.0), shoulder=(4.6, .4, 23.4), elbow=(6.8, 1.2, 18.6), wrist=(6.8, -2.0, 14.6), neck=(0, -.6, 25.4), waist=(0, .6, 16.4), hips=(0, .6, 13.4))
    sculpt.group = 'Robe'; n, m = 60, 22; rows = []
    for i in range(m+1):
        v = i/m; z = 25.0-18.0*v; w = 2.4+2.9*step(0, .16, v)-.5*sin(pi*min(1, v*1.6))+1.2*v; h = 2.2+1.7*step(0, .16, v)-.3*sin(pi*min(1, v*1.6))+1.1*v; row = []
        for j in range(n): t = tau*j/n; f = .34*v*sin(9*t+sin(2*t)); zz = z-(1.6*abs(sin(3.5*t+.6))-.5)*step(.86, 1, v); row.append(sculpt.vertex(V(((w+f)*sin(t), .6-(h+f)*cos(t), zz)), robe, .82+.18*sin(9*t+sin(2*t))*v))
        rows.append(row)
    rows.append([sculpt.vertex(V(sculpt.mesh.coords[q])*1+V((0, 0, .8))-V((sin(tau*j/n), -cos(tau*j/n), 0))*.5, robed, .5) for j, q in enumerate(rows[-1])]); rows.append([sculpt.vertex(V((0, .6, 12)), robed, .4)]); rows.insert(0, [sculpt.vertex(V((0, .6, 25.2)), robe)]); sculpt.mesh.surface(rows)
    g = [[V((x*(1.9+.5*v), .6-(4.05+1.0*v-.35*x*x)-.12, 22.4-13.6*v-.5*abs(sin(4*x))*(v > .95))) for x in (-1+2*j/10 for j in range(11))] for v in (i/12 for i in range(13))]; sculpt.group = 'Robe'; patch(front_, g, lambda a, b: .85+.15*sin(b*9)); line(robel, [(*q, .22, .18) for q in [w[0] for w in g]+g[-1][1:]+[w[-1] for w in g[::-1]][1:]], Y, 7, 1)
    for i in range(3): line('8a4a1c' if i % 2 else 'c98a3a', [((4.3-.1*i)*sin(t), .5-(3.7-.1*i)*cos(t), 23.4-.8*i, .40, .30) for t in (tau*j/36 for j in range(37))], Z, 8, 1)
    for s in sides:
        a, e, w = arm_path(s); d = (w-e).normalized(); u = (e-a).normalized(); sculpt.group = 'Sleeve%d' % s
        line(robe, [(*(a-V((s*1.6, 0, -.3))), 0), (*(a-V((s*.5, 0, -.1))), 1.9), (*(a+u*1.4), 1.9), (*(e-u*.4), 1.7), (*(e+d*1.0), 1.9), (*(w-d*1.4), 2.5), (*(w-d*.9), 2.5), (*(w-d*1.6), 0)], Y, 18, 3)
        H, K, A = [m_(J[q], s) for q in ('hip', 'knee', 'ankle')]; sculpt.group = 'Leg%d' % s; line(bone, [(*H, 0), (*H.lerp(K, .1), .6), (*K, .62), (*A.lerp(K, .1), .45), (*A, 0)], X, 10, 3)
        sculpt.group = 'Foot%d' % s; egg(bone, A-Z*.3, (.7, .9, .6), n=10, r=7)
        for j in range(3): line(bone, [(*(A+V((.35*(j-1), -.4, -.4))), 0), (*(A+V((.5*(j-1), -1.0, -.7))), .30), (*(A+V((.7*(j-1), -2.0, -1.4))), .22), (*(A+V((.75*(j-1), -2.5, -2.0))), 0)], X, 8, 2)
        sculpt.group = 'Arm%d' % s; line(bone, [(*e, 0), (*(e+d*.4), .55), (*e.lerp(w, .5), .42), (*(w-d*.3), .52), (*w, 0)], Y, 10, 3); egg(bone, a, (.4, .4, .4), n=8, r=5)
    info['hands'] = {}
    for s in sides:
        a, e, w = arm_path(s); k_ = '.L' if s > 0 else '.R'; f = (w-e).normalized(); th = V((-.25*s, -1, 0)); th = (th-f*th.dot(f)).normalized(); info['hands'][k_] = (f, th); gg = fk.fist(s, [a, e, w], th, V((s, 0, 0)), .42 if s < 0 else .10, 'Hand'+k_, .68, bone, 'e4d8f4')
        if s < 0: info['grip'] = gg
    sculpt.group = 'Hood'; c = V((0, -.6, 27.6)); rows = []; back = []
    for i in range(15):                                   # from the rim of the opening round to the tip behind
        v = i/14; r_ = (4.1*sin(pi*(.27+.73*v)) if v < 1 else 0); y = -4.0+8.6*v+.6*v*v; z0 = 27.7+1.1*v*0+2.4*v**2.2; k_ = 1-.12*v
        rows.append([sculpt.vertex(V((r_*sin(t)*.96, y-.7*(1-v)*max(0, cos(t)), z0+r_*1.18*cos(t)*k_)), robe if i else robel, .75+.25*max(0, cos(t))) for t in (tau*j/36 for j in range(36))] if v < 1 else [sculpt.vertex(V((0, y+.4, z0)), robe)])
    for i in range(8):
        v = i/7; r_ = (3.6*cos(pi*.5*v)); back.append([sculpt.vertex(V((r_*sin(t)*.94, -3.7+5.0*v, 27.7+r_*1.14*cos(t))), robed, .45*(1-v)+.05) for t in (tau*j/36 for j in range(36))] if i < 7 else [sculpt.vertex(V((0, 1.4, 27.7)), '0c0a0c', .3)])
    sculpt.mesh.surface(rows); sculpt.mesh.surface(back); line(robel, [(3.88*sin(t)*.96, -4.0-.7*max(0, cos(t)), 27.7+3.88*1.18*cos(t), .42, .36) for t in (tau*j/36 for j in range(37))], Y, 9, 1)
    sculpt.group = 'Head'; egg('120e12', (0, -.8, 27.4), (3.0, 2.2, 3.4), n=20, r=12)
    sculpt.group = 'Glow'
    for s in sides: line(glow, [(s*.5, -3.05, 27.7, 0), (s*1.0, -3.0, 28.0, .34, .2), (s*1.7, -2.7, 28.4, .28, .2), (s*2.1, -2.4, 28.7, 0)], Y, 9, 3)
    def scythe(gr, d, kn):
        w = d.cross(kn).normalized(); at = lambda q, a=0, b=0: gr+d*q+kn*a+w*b; sculpt.group = 'Shaft'
        line(wood, [(*at(-11), 0), (*at(-10.8), .42), (*at(-4, .3), .46), (*at(4, -.2), .46), (*at(13.4), .50), (*at(14.6), 0)], w, 11, 4)
        for q in (10.6, 11.4, 13.2): ring('8a4a1c', at(q), d, .58, .3, .2, 14, 7)
        sculpt.group = 'Metal_Blade'; n = 12; O = [at(12.8+1.6*sin(u*2.1)-6.2*u**1.8, 7.8*u, 0) for u in (i/n for i in range(n+1))]; Q = [at(11.4+1.5*sin(u*2.0)*.8-5.0*u**1.7, 7.7*u, 0) for u in (i/n for i in range(n+1))]; ff = sculpt.mesh.faces; mid = [a.lerp(b, .5) for a, b in zip(O, Q)]
        for col, A, B, ta, tb in (('5c606a', O, mid, .10, .26), ('b8bec8', mid, Q, .26, 0)):
            for sg in (1, -1):
                a = [sculpt.vertex(q+w*sg*ta*(1-i/n), col) for i, q in enumerate(A)]; b = [sculpt.vertex(q+w*sg*tb*(1-i/n), col) for i, q in enumerate(B)]
                for i in range(n): ff.append((a[i], a[i+1], b[i+1], b[i]))
        spike('8a8e98', at(12.2, -.3), (-kn+d*.25), .72, 4.4, 10)
    def robe_w(g, p): a = 1-step(11, 17, p.z); c = step(14.4, 18.4, p.z); return {'Hips': (1-a)*(1-c), 'Skirt': a*(1-c), 'Chest': c}
    def slv(g, p):
        n = '.R' if g.endswith('-1') else '.L'; a, e, w = [m_(J[q], 1 if n == '.L' else -1) for q in ('shoulder', 'elbow', 'wrist')]; f = step(-1.4, 1.4, (p-e).dot(((e-a).normalized()+(w-e).normalized()).normalized())); return {'Upper'+n: 1-f, 'Fore'+n: f}
    low = 3.2; r = finish_floating(name, scythe, dict(Robe=robe_w, Sleeve=slv, Hood='Head'), {'Robe': .7}, [('Skirt', V((0, .6, 15)), V((0, .6, 7)), 'Hips')], neck=(25.6, 1.6), blade=(0, -1, 0))
    def more(m, c, f): a = tau*f/{'Stand': 180, 'Walk': 90}.get(c, 60); m['Skirt'] = T(m['Hips']@V((0, .6, 15)))@rx(.10*sin(a*2-.8)+(.22 if c == 'Walk' else .04))@ry(.06*sin(a))@T(-V((0, .6, 15)))
    mv = Moves(r, .06, ((-1.8, -5.8, -5.6), (-.05, .06, 1), (-.8, .7, -.4)), more=more, l=tuple(r.L0['.L']+V((-.5, -2.0, 2.0))), edge=(0, -1, 0))
    def drift(f):
        a = tau*f/90; q = dict(mv.POSE); q['hip'] = (.4*sin(a), 0, .6*sin(2*a)); q['chest'] = (.22+.03*sin(2*a), .03*sin(a), 0); q['head'] = (-.14, 0, 0); q['search'] = 'new' if f == 0 else 'on'; return mv.done(r.solve(q), 'Walk', f)
    def stand(f):
        a = tau*f/180; q = dict(mv.POSE); q['hip'] = (.3*sin(a), 0, .9*sin(2*a)); q['chest'] = (.06+.02*sin(2*a), 0, .03*sin(a)); q['head'] = (-.02, 0, .10*sin(a+.6)); q['search'] = 'new' if f == 0 else 'on'; return mv.done(r.solve(q), 'Stand', f)
    save(r, [('Stand', 180, stand), ('Walk', 90, drift), slash(mv, .9), mv.hit()], (20, 31), marks=dict(hit_at=31/60), walk=None)


def finish_floating(name, weapon, rigid, shares, extra, **k):
    """like finish, but without feet on the ground: the figure keeps its height and gets no walk of Nigel's"""
    import rigkit
    keep = Rig.nigel; Rig.nigel = lambda self, *a: None; J_ = info.get('float', 3.2)
    try: r = finish(name, F, weapon, rigid, shares, extra=extra, **k)
    finally: Rig.nigel = keep
    for o in (r.man, r.weapon, r.rig): o.data.transform(T(V((0, 0, J_)))) if o else None
    d = V((0, 0, J_)); r.waist, r.neck, r.mid = r.waist+d, r.neck+d, r.mid+d; r.arm = {n: [q+d for q in a] for n, a in r.arm.items()}; r.grip = r.grip+d; r.legs = {}; r.H += J_; J['neck'] = J['neck']+d
    solve = r.solve; at = {n: 0 for n in SIDES}
    def solve_(q):
        m = solve(q)
        for n in SIDES:
            for b in ('Thigh', 'Shin', 'Foot'): m[b+n] = m['Hips']
        return m
    r.solve = solve_; r.LEGLESS = True
    for bone, off in (): pass
    r.shift = d; return r


# ---- SPINNER: squat bearded fighter between huge curved shields: one over head and back, one on each arm; he spins --------------------------------------------------------------------------------------------------------------
def spinner(name, st, stl, std, cloth, skin_, lens, shoe):
    """a small fellow inside the pieces of a round shell; the face stays in the shadow of the hood: a grey helmet and two round lenses (user: 'man sieht eigentlich gar nicht wirklich Gesicht')"""
    start(hip=(2.0, .4, 8.4), knee=(3.0, -1.0, 5.6), ankle=(3.2, .4, 2.4), shoulder=(4.0, -.6, 16.6), elbow=(6.0, .4, 12.6), wrist=(6.7, -2.6, 13.2), neck=(0, -1.6, 17.2), waist=(0, .4, 11), hips=(0, .4, 8.8))
    C0, R = V((0, .4, 14.2)), 10.9; dk = '1b1a1f'
    k = clay('Body', cloth, [(0, .4, 9.6, 3.4, 3.0, 2.6), (0, .2, 13.4, 4.0, 3.2, 3.6), ('s', [(2.0, -.2, 16.4, 1.7), (4.0, -.6, 16.4, 1.5)]), [(0, -.6, 16.6, 2.2), (0, -1.8, 18, 2.0)]], tris=1800)
    sculpt.group = 'Body'; line(blend(cloth, 'ffffff', .25), [(*k.front(0, 17.0, .02), 0), (*k.front(0, 15.4, .06), .30, .16), (*k.front(0, 12.0, .06), .30, .16), (*k.front(0, 9.8, .02), 0)], X, 8, 2)
    sculpt.group = 'Belt'; line(std, [(3.65*sin(t), .35-3.2*cos(t), 9.8, .55, .36) for t in (tau*i/34 for i in range(35))], Z, 10, 1)
    legs(skin_, (1.8, 1.5, 1.2, 1.15, .95), 'boot', .92, foot_c=shoe, tris=800); arms(cloth, (1.5, 1.35, 1.2, 1.15, .9), 'fist', .85, None, 'e8d8b0', hand_c=skin_, tris=900)
    for s in sides: H, K, A = [m_(J[q], s) for q in ('hip', 'knee', 'ankle')]; sculpt.group = 'Shin_%d' % s; ring(st, A+Z*1.0, V((0, 0, 1)), 1.35, .55, .30, 20, 8); a, e, w = arm_path(s); f = (w-e).normalized(); sculpt.group = 'Fore_%d' % s; ring(st, w-f*.7, f, 1.12, .45, .26, 18, 7)
    # head: dark in the shade, helmet, lenses, mouthpiece
    face = clay('Head', dk, [(0, -3.0, 19.4, 2.6, 2.6, 2.5), (0, -4.4, 18.2, 1.6, 1.4, 1.3)], .15, 5, 1000)
    sculpt.group = 'Head'; o = V((0, -2.9, 19.6)); rows = [[sculpt.vertex(o+V((2.95*sin(q)*sin(t), -2.95*sin(q)*cos(t), 2.95*cos(q)-.2*cos(t)*(q > 1.2))), st, .75+.25*cos(q)) for t in (tau*j_/28 for j_ in range(28))] if q else [sculpt.vertex(o+Z*2.95, stl)] for q in (pi*.50*i_/7 for i_ in range(8))]; rows.append([sculpt.vertex(o+V((2.6*sin(t), -2.6*cos(t), -.1)), dk) for t in (tau*j_/28 for j_ in range(28))]); sculpt.mesh.surface(rows)
    line(stl, [(2.98*sin(t), -2.9-2.98*cos(t), 19.55-.15*cos(t), .30, .22) for t in (tau*j_/28 for j_ in range(29))], Z, 8, 1); line(stl, [(0, -5.8, 19.8, 0), (0, -5.0, 21.4, .32, .2), (0, -2.9, 22.55, .34, .2), (0, -.6, 21.4, .32, .2), (0, .1, 19.8, 0)], X, 8, 3)
    for s in sides:
        c = V((s*1.12, -5.35, 18.95)); d = V((s*.28, -1, .02)).normalized(); turned(std, c-d*.5, d, [(0, 0), (0, 1.05), (.75, 1.12), (.95, 1.0), (.85, .85)], 22); ring(stl, c+d*.38, d, 1.02, .16, .14, 22, 7)
        sculpt.group = 'Glow'; egg(lens, c+d*.30, (.84, .84, .34), d.to_track_quat('Z', 'Y').to_euler(), 18, 9); egg('ffffff', c+d*.60+V((-.28, 0, .30)), (.17, .10, .17), n=8, r=5); sculpt.group = 'Head'
    line(std, [(*face.front(x, 17.6, .06), 0 if abs(x) == 1.1 else .34, .22) for x in (-1.1, -.5, 0, .5, 1.1)], Z, 8, 2)
    # the shell: pieces of one sphere about C0
    def shell_(group, d, up, au, av, hole=False, r=R, dents=7, seed=1):
        """d = where its middle looks, au / av = half angles across / along `up`"""
        sculpt.group = group; q_ = random.Random(seed); d = V(d).normalized(); u = V(up); u = (u-d*u.dot(d)).normalized(); v = d.cross(u); n_ = 44
        def P(q, t, rr):
            a = q/(abs(cos(t)/au)**2.6+abs(sin(t)/av)**2.6)**(1/2.6); return C0+(d*cos(a)+(v*cos(t)+u*sin(t))*sin(a))*rr
        tn = [tau*j_/n_ for j_ in range(n_)]; rows = [[sculpt.vertex(P(0, 0, r), blend(st, stl, .45))]]      # one colour per surface: between two colours the picture would show the ones that lie between them
        for q in (.12, .25, .38, .5, .62, .74, .84, .92): rows.append([sculpt.vertex(P(q, t, r), blend(st, stl, .45), .66+.34*(1-q)**.8) for t in tn])
        for q, rr in ((.965, r-.10), (.99, r-.35), (1.0, r-.65)): rows.append([sculpt.vertex(P(q, t, rr), blend(st, stl, .45), .60) for t in tn])
        sculpt.mesh.surface(rows); sculpt.mesh.surface([[sculpt.vertex(P(q, t, rr), std, .8) for t in tn] for q, rr in ((1.0, r-.65), (.985, r-1.0), (.95, r-1.15), (.6, r-1.1))]+[[sculpt.vertex(P(0, 0, r-1.1), std, .6)]])
        def pit(q, t, w):                                 # broken hole or dent: dark plate with an uneven rim, sunk into the shell
            c = P(q, t, r); o = (c-C0).normalized(); a1 = fk.across(o); a2 = o.cross(a1); m_n = 14; e = [w*q_.uniform(.72, 1.15) for _ in range(m_n)]
            ring_ = lambda k_, h, c1: [sculpt.vertex(C0+(c+(a1*cos(tau*j_/m_n)+a2*sin(tau*j_/m_n))*e[j_]*k_-C0).normalized()*(r+h), c1, .6) for j_ in range(m_n)]
            sculpt.mesh.surface([ring_(1.20, -.03, std), ring_(1.12, .07, std), ring_(.98, .06, std)]); sculpt.mesh.surface([ring_(1.0, .05, '101014'), ring_(.55, .06, '101014'), [sculpt.vertex(C0+o*(r+.06), '101014')]])
        if hole: pit(.10, 1.9, 2.2); pit(.30, .5, .55); pit(.36, 3.6, .42)
        for i_ in range(dents): pit(q_.uniform(.30, .80), tau*(i_+q_.random()*.7)/dents, q_.uniform(.16, .36))
        return P
    shell_('Shell_Back', (0, 1, .16), Z, radians(56), radians(46), True, seed=3); shell_('Shell_Low', (0, .80, -.92), Z, radians(50), radians(21), False, R-.25, 5, 4); shell_('Shell_Top', (0, -.02, 1), Y, radians(56), radians(44), False, R+.45, 7, 5)
    for s in sides:
        P = shell_('Shell_Arm%d' % s, (s, -.34, -.02), Z, radians(27), radians(52), True, R+1.2, 6, 6+s)
        sculpt.group = 'Shell_Arm%d' % s
        for i_ in range(4):                               # four long claws out of its lower end, bent like the sphere
            b_ = -.48+.32*i_; Q = []
            for i2 in range(7):
                an = radians(-42-6.6*i2-1.5*(i_ % 2)); az = -.34+b_*(1+.10*i2); dd = V((s*cos(az)*cos(an), sin(az)*cos(an), sin(an))); Q.append(C0+dd*(R+.70-.10*i2))
            line('c8ccd2' if i_ % 2 else 'e6e9ee', [(*Q[0], 0), (*Q[1], .52, .36), (*Q[2], .50, .34), (*Q[3], .44, .30), (*Q[4], .34, .24), (*Q[5], .20, .15), (*Q[6], 0)], Q[1].cross(Q[3]-Q[1]), 9, 3)
    extra = [('ShellB', C0, C0+Y*5, 'Chest'), ('ShellT', C0, C0+Z*5, 'Chest')]+[('Shell'+n, C0, C0+V((s*5, 0, 0)), 'Chest') for n, s in SIDES.items()]
    r = finish(name, F, None, dict(Shell_Arm=lambda g, p: {'Shell'+('.R' if g.endswith('-1') else '.L'): 1}, Shell_Back='ShellB', Shell_Low='ShellB', Shell_Top='ShellT', Glow='Head'), {}, None, neck=(17.8, 2.2), extra=extra)
    low = C0.z-r.rest_shift if hasattr(r, 'rest_shift') else C0.z; ctr = V((0, .4, low))
    def shells(m, open_=0.):
        """the arm shells go with the hands round the body, always looking away from its axis; hood and back open and close a little"""
        m['ShellB'] = m['Chest']@pivot(ctr, rx(-.05*open_)); m['ShellT'] = m['Chest']@pivot(ctr, rx(.10*open_)); inv = m['Chest'].inverted()
        for n, s in SIDES.items():
            W0 = r.arm[n][2]; W1 = inv@(m['Hand'+n]@W0); a0 = atan2(W0.y-ctr.y, W0.x); a1 = atan2(W1.y-ctr.y, W1.x); da = (a1-a0+pi) % tau-pi; e0 = atan2(W0.z-ctr.z, V((W0.x, W0.y-ctr.y, 0)).length); e1 = atan2(W1.z-ctr.z, V((W1.x, W1.y-ctr.y, 0)).length); t_ = V((sin(a1), -cos(a1), 0))
            m['Shell'+n] = m['Chest']@pivot(ctr, M.Rotation((e1-e0)*.6, 4, t_)@rz(da))
    mv = Moves(r, .02, None, 1.4, .3, .35, .5, lambda m, c, f: shells(m, sin(tau*f/{'Stand': 180, 'Walk': r.w.CYCLE}.get(c, 60)) if c in ('Stand', 'Walk') else 0), l=tuple(r.L0['.L']), rr=tuple(r.L0['.R']))
    N = 104; fl, fr = [list(r.BASE[q]) for q in ('fl', 'fr')]
    def spin(f):
        """closes the shells in front to a ball, draws the feet in, turns three times, opens again"""
        up = step(0, 18, f)*(1-step(84, N, f)); w = 6*pi*step(14, 88, f); q = dict(mv.POSE); q['l'] = tuple(V(mv.l).lerp(V((-.8, -6.3, -3.0)), up)); q['r'] = tuple(V(mv.rr).lerp(V((.8, -6.3, -3.0)), up)); q['lp'] = (1, .4, -.4); q['rp'] = (-1, .4, -.4)
        q['hip'] = (0, 0, -.25-1.6*up); q['chest'] = (.02+.10*up, 0, 0); q['head'] = (.12*up, 0, 0)
        for k_, b_ in (('fl', fl), ('fr', fr)): c_ = list(b_); c_[0] *= 1-.30*up; c_[2] += 2.6*up; q[k_] = tuple(c_)
        m = mv.done(r.solve(q), 'Attack', f); L_ = T(V((0, 0, -.9*up)))@rz(w); return {b: L_@x for b, x in m.items()}
    info['face'] = (0, -5, 18.5); info['facew'] = 15
    mv.run([('Attack', N, spin), mv.hit()], (24, 45), (320, 290), marks=dict(spin_from=18/60, spin_to=84/60), width=34)


def chain_pose(c, names, bend, base_=None):
    """bend[i] = (pitch, roll, yaw) of each link"""
    L = {n: turn3(b) for n, b in zip(names, bend)}
    if base_ is not None: L[names[0]] = base_@L[names[0]]
    return c.pose(L)


def worm(name, sk, skl, skd, green, earth, earthd, hair):
    bpy.ops.wm.read_factory_settings(use_empty=True); sculpt.start(); rnd = random.Random(6)
    way = [V((0, 0, -9)), V((0, 0, -4)), V((0, 0, 1)), V((0, .5, 6)), V((0, 1.4, 11)), V((0, 1.6, 15.6)), V((0, .2, 19.6)), V((0, -2.6, 22.4)), V((0, -5.4, 23.0))]
    S_ = list(sculpt.spline(way, 4)); sculpt.group = 'Body'
    for i, p in enumerate(S_[:-3]):                       # rings with dark joints
        d = (S_[i+1]-p).normalized(); R = 2.75-.45*max(0, (i-16)/16); g = 17 <= i <= 20; ring(green if g else (sk if i % 2 else skl), p+d*.6, d, R*.82, .95, .62, 26, 10)
    limb(skd, [(*p, 2.35) for p in way[:-1]], 16, 3)
    for i in range(6, len(S_)-4, 3): p = S_[i]; egg('1c140c', p+V((0, -2.75, .4)), (.34, .16, .62), n=9, r=6)
    face = clay('Head', sk, [(0, -6.0, 23.2, 2.7, 2.9, 2.9), (0, -7.6, 21.2, 2.0, 1.9, 1.5), [(0, -8.6, 23.4, .85), (0, -10.8, 22.6, .75), (0, -12.0, 21.8, .38)], (0, -9.2, 20.0, 1.2, 1.2, .8), ('s', 1.5, -7.8, 22.4, .9, .9, .8), ('s', 1.2, -8.3, 24.8, .9, .6, .42)], .13, 5, 3000)
    sculpt.group = 'Head'; egg('2a0e0c', (0, -8.9, 21.0), (1.35, .9, .62), n=16, r=9)
    for i in range(4): spike('f0e6c4', V((-.75+.5*i, -9.5, 21.45)), V((0, 0, -1)), .16, .5, 7)
    for s in sides: line(skd, [(s*1.0, -9.0, 22.4, 0), (s*1.6, -8.9, 21.4, .09), (s*1.6, -8.7, 20.4, 0)], Y, 6, 3); egg(sk, (s*2.6, -5.4, 23.0), (.4, .7, 1.0), n=12, r=8)
    head_eyes(((1.05, 0, 23.9), .45, .05, .66), on=face, deep=.45, ball='f8f0c8', iris='1c140c', pupil='000000', lid=sk, rim='2a1a10', slope=.36, open_=.26, under=-.5, size=(.42, .36, .2))
    sculpt.group = 'Hair'
    for i in range(12): t = -1.5+3.0*i/11; line(hair, [(1.6*sin(t), -4.8+.8*abs(sin(t)), 25.6, 0), (2.0*sin(t), -4.0, 26.8, .5, .35), (2.6*sin(t), -1.6, 27.8+.5*cos(5*t), .4, .26), (3.0*sin(t), .8, 27.4+.6*cos(3*t), 0)], X, 8, 3)
    sculpt.group = 'Mound'                                # earth stays on the ground
    rows = [[sculpt.vertex(V((0, 0, 1.9)), earthd, .5)]]
    for q, z in ((2.7, 1.9), (3.4, 2.5), (4.4, 2.3), (5.6, 1.2), (6.6, .0)): rows.append([sculpt.vertex(V((q*sin(t)*(1+.08*sin(5*t)), -q*cos(t)*(1+.08*cos(4*t)), z*(1+.18*sin(7*t+q)))), earth, .8+.2*z/2.5) for t in (tau*j/40 for j in range(40))])
    sculpt.mesh.surface(rows)
    for i in range(22): t = rnd.random()*tau; q = 3.2+3.4*rnd.random(); r_ = .35+.5*rnd.random(); egg((earth, earthd)[i % 2], (q*sin(t), -q*cos(t), max(.2, 2.3-.55*(q-3.2))), (r_, r_*.9, r_*.7), (rnd.random(), rnd.random(), 0), 9, 6)
    B = [('B%d' % i, way[i], way[i+1], 'B%d' % (i-1) if i else None) for i in range(8)]+[('Mound', V((0, 0, 0)), V((0, 0, 2)), None)]+[('Lid'+n, V(fk.EYES[s][0]), V(fk.EYES[s][0])+fk.EYES[s][1], 'B7') for n, s in SIDES.items()]
    def w(g, p):
        if g == 'Mound': return {'Mound': 1}
        if g.startswith('Lid'): return {'Lid.L' if p.x > 0 else 'Lid.R': 1}
        if g != 'Body': return {'B7': 1}
        i = min(range(8), key=lambda q: ((way[q]+way[q+1])/2-p).length); u = along(p, way[i], way[i+1]); j = i+1 if u > .5 else i-1; j = max(0, min(7, j)); k = max(0, abs(u-.5)); return {'B%d' % i: 1-min(.5, k), 'B%d' % j: min(.5, k)} if i != j else {'B%d' % i: 1}
    c = Creature(name, F, B, w, {'Body': .55, 'Head': .6}); eyes = {s: (V(q[0]), q[1]) for s, q in fk.EYES.items()}
    def done(bend, down=0., lid=0.):
        L = {'B%d' % i: turn3(b) for i, b in enumerate(bend)}; L['B0'] = I(0, 0, -down)@L['B0']; m = c.pose(L)
        for n, s in SIDES.items(): e, u = eyes[s]; m['Lid'+n] = m['B7']@T(e)@M.Rotation(.7*lid, 4, u)@T(-e)
        return m
    def stand(f, k=1.): a = tau*f/120; return done([(0, 0, 0)]*2+[(.05*k*sin(a-.4*i), .07*k*sin(a-.45*i+1), 0) for i in range(5)]+[(-.12*k*sin(a-2), .05*sin(a), .12*sin(a))], .5*sin(a)**2, blink(f, (40, 92)))
    def up_(f): d = 1-step(0, 26, f); a = f*.5; return done([(0, 0, 0)]*2+[(.05*sin(a-.5*i)*d, .06*sin(a-.5*i)*d, 0) for i in range(6)], 27.5*d-1.2*sin(pi*step(16, 34, f)))
    def spit(f):
        b = step(0, 18, f)*(1-step(24, 30, f)); o = step(24, 30, f)*(1-step(42, 62, f)); return done([(0, 0, 0)]*2+[(-.13*b+.12*o, 0, 0) for i in range(4)]+[(-.20*b+.10*o, 0, 0), (-.10*b-.18*o, 0, 0)], 0)
    ship(c, [('Stand', 120, stand), ('Come_Up', 40, up_), ('Go_Down', 40, lambda f: up_(40-f)), ('Hit', 24, lambda f: done([(0, 0, 0)]*2+[(-.10*sin(pi*f/24), .06*sin(f*.9)*sin(pi*f/24), 0) for i in range(6)], 0, 1)), ('Attack', 62, spit)], size=(260, 300), width=42, marks=dict(spit_at=29/60),
         pictures=[('a', 'Stand', 0, -28, 10), ('b', 'Stand', 40, 60, 10), ('c', 'Come_Up', 14, -28, 14), ('d0', 'Attack', 18, 60, 10), ('d1', 'Attack', 33, 60, 10)])


# ---- GHOST: wisp with a torn face, long curling tail; opens like an eye (sprite) ------------------------------------------------------------------------------------------------------------------------------------------------------------
def ghost(name, g, gl, gd, glow):
    bpy.ops.wm.read_factory_settings(use_empty=True); sculpt.start(); O = V((0, 0, 15))
    way = [V((0, -.6, 17)), V((0, 1.6, 14)), V((0, 3.4, 11)), V((0, 3.2, 8)), V((0, 5.4, 5.6)), V((0, 8.6, 4.8)), V((0, 11.6, 6.0)), V((0, 13.0, 8.2))]
    with Skin(.18, 6, 5200) as k:
        sculpt.group = 'Body'; egg(g, (0, -1.0, 18.0), (4.4, 3.9, 4.6), n=28, r=18); limb(g, [(*p, r_) for p, r_ in zip(way, (3.6, 3.4, 2.7, 2.1, 1.6, 1.15, .75, .3))], 20, 4)
        for s in sides: limb(g, [(s*3.0, -1.4, 15.8, 1.3), (s*5.4, -3.2, 14.6, 1.05), (s*6.8, -5.4, 15.2, .8), (s*7.0, -6.6, 16.2, .45)], 14, 4); limb(g, [(s*3.0, .6, 21.0, 1.1), (s*4.4, 2.0, 23.0, .8), (s*5.8, 3.8, 23.6, .35)], 12, 4)
        limb(g, [(0, .6, 22.0, 1.3), (0, 2.4, 24.2, .9), (0, 4.8, 24.8, .35)], 12, 4)
    for s in sides:
        sculpt.group = 'Arm%d' % s
        for j in range(3): line(gl, [(s*(6.6+.2*j), -5.8, 15.4+.4*j, 0), (s*(6.8+.4*j), -6.8, 16.0+.7*(j-1), .32), (s*(6.4+.3*j), -8.2, 16.2+1.3*(j-1), .2), (s*(5.9+.3*j), -9.0, 15.8+1.4*(j-1), 0)], Z, 8, 3)
    sculpt.group = 'Body'
    for s in sides: egg('100c14', k.front(s*1.75, 18.8, -.35), (1.35, .75, 1.6), (0, s*.30, s*.25), 18, 12)
    line('100c14', [(*k.front(x, 15.4-.35*abs(x)+.25*sin(4*x), .0), 0 if abs(x) == 2 else .62*(1-(x/2.6)**2)+.15, .3) for x in (-2, -1.4, -.7, 0, .7, 1.4, 2)], Z, 10, 3)
    for i in range(6): x = -1.4+.56*i; spike(gl, k.front(x, 15.9-.3*abs(x), .15), V((0, -.1, -1)), .22, .8, 7)
    sculpt.group = 'Glow'
    for s in sides: egg(glow, k.front(s*1.65, 18.7, -.10)+V((0, -.35, 0)), (.42, .3, .5), n=12, r=8)
    sculpt.group = 'Body'
    for i in range(18):                                   # torn shreds along the body
        u = i/18*(len(way)-2); a = way[int(u)].lerp(way[int(u)+1], u-int(u)); t = i*2.4; q = V((sin(t), .35, .6*cos(t))).normalized(); R = 3.0-.36*u; line((gl, gd, g)[i % 3], [(*(a+q*R*.7), 0), (*(a+q*R*1.0+V((0, .8, -.4))), .62, .24), (*(a+q*R*1.15+V((0, 2.6, -1.4))), 0)], fk.across(q), 7, 3)
    B = [('Root', O, O+Z*3, None)]+[('T%d' % i, way[i+1], way[i+2], 'Root' if i == 0 else 'T%d' % (i-1)) for i in range(6)]+[('Arm'+n, V((s*3, -1.4, 15.8)), V((s*7, -6, 15.6)), 'Root') for n, s in SIDES.items()]
    def w(gr, p):
        x = abs(p.x); n = '.L' if p.x > 0 else '.R'
        if gr.startswith('Arm'): return {'Arm'+n: 1}
        if gr == 'Glow': return {'Root': 1}
        if x > 3.4 and p.z < 18 and p.y < 0: q = step(3.2, 5.2, x); return {'Root': 1-q, 'Arm'+n: q}
        if p.z > 16: return {'Root': 1}
        i = min(range(7), key=lambda q: ((way[q]+way[q+1])/2-p).length); u = along(p, way[i], way[i+1]); a = 'T%d' % (i-1) if i else 'Root'; j = i+1 if u > .5 else i-1; b = 'T%d' % (min(6, j)-1) if j > 0 else 'Root'; k_ = min(.5, abs(u-.5)); return {a: 1-k_, b: k_} if a != b else {a: 1}
    c = Creature(name, F, B, w)
    def sway(f, N, amp, lean, arm=0., drop=0.):
        a = tau*f/N; L = {'Root': I(.5*sin(a), 0, 1.4*sin(2*a)-drop)@rx(lean+.05*sin(2*a))@ry(.06*sin(a))}
        for i in range(6): L['T%d' % i] = rx(amp*.5*sin(2*a-.7*i)-lean*.10)@rz(amp*sin(a*2-.8*i))
        for n, s in SIDES.items(): L['Arm'+n] = rz(s*(-.10+.12*sin(2*a+s)))@rx(.15*sin(2*a+.8*s)-arm)
        return c.pose(L)
    def dive(f): p = step(0, 18, f)*(1-step(22, 32, f)); q = step(22, 32, f)*(1-step(40, 64, f)); m = sway(f, 64, .16, -.30*p+.55*q, 1.0*p-.5*q); s_ = I(0, 3*p-9*q, 3.5*p-5.0*q); return {b: s_@x for b, x in m.items()}
    def fade(f): k_ = max(.001, 1-step(0, 30, f)); m = sway(f, 90, .2, 0); S = T(O)@rz(3*step(0, 30, f))@M.Diagonal((k_, k_, 1+.6*step(0, 30, f) if k_ > .002 else .001, 1))@T(-O); return {b: S@x for b, x in m.items()}
    ship(c, [('Stand', 120, lambda f: sway(f, 120, .13, .04)), ('Walk', 90, lambda f: sway(f, 90, .16, .34)), ('Vanish', 32, fade), ('Appear', 32, lambda f: fade(32-f)), ('Attack', 64, dive)], scaled=('Root',), size=(280, 280), width=40, centre=(0, 2, 14), marks=dict(hit_at=32/60),
         pictures=[('a', 'Stand', 0, -28, 10), ('b', 'Stand', 40, 60, 10), ('c', 'Walk', 30, 60, 10), ('d0', 'Attack', 18, 60, 10), ('d1', 'Attack', 33, 60, 10)])


# ---- MIMIC: chest on frog legs, lid with teeth, tongue --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def mimic(name, wood, woodl, woodd, iron, ironl, leg, legd):
    start(hip=(3.4, 1.4, 12.0), knee=(5.6, -2.2, 8.0), ankle=(4.6, 1.8, 3.2), shoulder=(3, 0, 20), elbow=(3.4, .4, 18), wrist=(3.4, -.6, 16), neck=(0, 3.8, 18.6), waist=(0, .6, 13.2), hips=(0, .8, 12))
    W, D, H, zb = 7.0, 5.2, 7.0, 12.0; sculpt.group = 'Box'
    def board(group, c, a, b, r_=.35, g=1.):              # beam between two corners (x, y, z)
        sculpt.group = group; (x0, y0, z0), (x1, y1, z1) = a, b; rows = []
        for i, z in enumerate((z0, z0+r_, z1-r_, z1)):
            k = r_ if i in (0, 3) else 0; rows.append([sculpt.vertex(V((x, y, z)), c, g) for x, y in ((x0+k+r_, y0+k), (x1-k-r_, y0+k), (x1-k, y0+k+r_), (x1-k, y1-k-r_), (x1-k-r_, y1-k), (x0+k+r_, y1-k), (x0+k, y1-k-r_), (x0+k, y0+k+r_))])
        rows.insert(0, [sculpt.vertex(V(((x0+x1)/2, (y0+y1)/2, z0)), c, g*.7)]); rows.append([sculpt.vertex(V(((x0+x1)/2, (y0+y1)/2, z1)), c, g)]); sculpt.mesh.surface(rows)
    n = 4
    for i in range(n):
        z0 = zb+H*i/n; z1 = zb+H*(i+1)/n-.12; c = (wood, woodl, wood, woodd)[i]
        board('Box', c, (-W, -D, z0), (W, -D+1.0, z1), .22); board('Box', c, (-W, D-1.0, z0), (W, D, z1), .22); board('Box', c, (-W, -D+.6, z0), (-W+1.0, D-.6, z1), .22); board('Box', c, (W-1.0, -D+.6, z0), (W, D-.6, z1), .22)
    board('Box', woodd, (-W+.5, -D+.5, zb-.2), (W-.5, D-.5, zb+.9), .2, .6)
    for s in sides:
        for y in (-D, D): board('Box', iron, (s*W-.9 if s > 0 else -W-.25, y-.25 if y < 0 else y-.9, zb-.35), (W+.25 if s > 0 else -W+.9, y+.9 if y < 0 else y+.25, zb+H+.1), .25)
    for z in (zb+.1, zb+H-.9): board('Box', iron, (-W-.2, -D-.22, z), (W+.2, -D+.2, z+.8), .18); board('Box', iron, (-W-.2, D-.2, z), (W+.2, D+.22, z+.8), .18)
    sculpt.group = 'Lid_Box'; m_n = 14                    # vaulted lid
    for i in range(5):
        x0, x1 = -W+2*W*i/5+.05, -W+2*W*(i+1)/5-.05; o, q = [], []
        for x in (x0, x0+.15, x1-.15, x1):
            k = .12 if x in (x0, x1) else 0; o.append([sculpt.vertex(V((x, -(D+.1-k)*cos(t), zb+H+.5+(3.9-k)*sin(t))), (wood, woodl)[i % 2], .8+.2*sin(t)) for t in (pi*j/m_n for j in range(m_n+1))]+[sculpt.vertex(V((x, (D-.6)*cos(t)*-1*-1, zb+H+.5+3.2*sin(t))), woodd, .5) for t in (pi*j/m_n for j in range(m_n+1))])
        sculpt.mesh.surface(o)
        for e in (o[0], o[-1]):
            for j in range(m_n): sculpt.mesh.faces.append((e[j], e[j+1], e[2*m_n+1-j-1], e[2*m_n+1-j]))
    for x in (-W+.2, -2.4, 2.4, W-.2): line(iron, [(x, -(D+.25)*cos(t), zb+H+.5+4.05*sin(t), .55, .26) for t in (pi*j/16 for j in range(17))], X, 9, 1)
    for x in (-W+.2, -2.4, 2.4, W-.2):
        for t in (.5, 1.2, 1.94, 2.64): egg(ironl, (x, -(D+.45)*cos(t), zb+H+.5+4.25*sin(t)), (.26, .26, .26), n=8, r=6)
    board('Lid_Box', iron, (-W-.2, -D-.3, zb+H+.25), (W+.2, -D+.3, zb+H+1.05), .18); board('Lid_Box', ironl, (-1.1, -D-.75, zb+H-.6), (1.1, -D-.2, zb+H+1.5), .2); egg('140c0a', (0, -D-.78, zb+H+.6), (.32, .12, .5), n=10, r=7)
    for i in range(11): x = -W+1.1+(2*W-2.2)*i/10; spike('efe4c4', V((x, -D+.15, zb+H+.35)), V((0, -.12, -1)), .48, 1.9-.5*(i % 2), 9); (sculpt.__setattr__('group', 'Box'), spike('efe4c4', V((x+.55, -D+.45, zb+H-.1)), V((0, -.08, 1)), .44, 1.6-.4*(i % 2), 9), sculpt.__setattr__('group', 'Lid_Box'))
    sculpt.group = 'Tongue'; line('d85a78', [(0, 2.0, zb+H-1.6, 0), (0, .4, zb+H-.9, 2.0, .5), (0, -3.6, zb+H+.1, 1.9, .45), (.4, -7.2, zb+H-1.0, 1.6, .4), (.6, -8.8, zb+H-3.4, 1.0, .35), (.5, -9.0, zb+H-4.4, 0)], X, 16, 4)
    sculpt.group = 'Glow'
    for s in sides: egg('ffb02a', (s*2.6, -2.6, zb+H+1.4), (.75, .75, .75), n=14, r=9); egg('140a08', (s*2.55, -3.25, zb+H+1.4), (.18, .2, .5), n=8, r=6)
    legs(leg, (2.2, 1.8, 1.3, 1.15, .9), 'toes', 1.15, 4, 'd8d2c0', tris=1300); sculpt.group = 'Body'; egg(legd, (0, 1.0, 12.2), (4.4, 3.2, 1.3), n=20, r=10)
    for s in sides:                                       # stubs so that the skeleton of the kit has arms (inside the box)
        a, e, w = arm_path(s); sculpt.group = 'Arm%d' % s; egg(woodd, e, (.3, .3, .3), n=6, r=4); sculpt.group = 'Hand'+('.L' if s > 0 else '.R'); egg(woodd, w, (.3, .3, .3), n=6, r=4); f = (w-e).normalized(); th = V((-.25*s, -1, 0)); th = (th-f*th.dot(f)).normalized(); info.setdefault('hands', {})['.L' if s > 0 else '.R'] = (f, th)
    info['grip'] = m_(J['wrist'], -1)
    r = finish(name, F, None, dict(Box='Chest', Lid_Box='Head', Tongue='Tongue', Glow='Chest'), {}, {'Metal_': (.5, .4)}, neck=(18.6, .1), extra=[('Tongue', V((0, .4, zb+H-.9)), V((0, -7, zb+H-1)), 'Chest')])
    gape = {'v': 0.}
    def more(m, c, f):
        N = {'Stand': 180, 'Walk': r.w.CYCLE}.get(c, 60); a = tau*f/N; o = .16+.05*sin(a) if c == 'Stand' else .18+.10*abs(sin(a)) if c == 'Walk' else gape['v']
        m['Head'] = m['Chest']@pivot(V((0, D-.2, zb+H+.4))-V((0, 0, .0)), rx(-o)); m['Tongue'] = m['Chest']@pivot(V((0, .4, zb+H-.9)), rx(.05*sin(2*a)-.25*o)@rz(.10*sin(a)))
    mv = Moves(r, .0, None, 2.2, .6, .0, .3, more)
    base_k = mv.keys('Attack', [(0, {}, 's'), (16, dict(hip=(0, 1.6, -2.0), chest=(-.22, 0, 0)), 's'), (26, dict(hip=(0, 1.8, -2.2), chest=(-.24, 0, 0)), 's'), (34, dict(hip=(0, -3.2, .6), chest=(.22, 0, 0)), 'i'), (44, dict(hip=(0, -3.0, -.6), chest=(.18, 0, 0)), 'o'), (66, {}, 's')])
    def bite(f): gape['v'] = .16+.95*step(4, 22, f)*(1-step(31, 36, f))+.25*step(44, 50, f)*(1-step(52, 60, f)); return base_k[2](f)
    mv.run([('Attack', 66, bite), mv.hit()], (22, 35), (320, 300), marks=dict(hit_at=35/60))


# ---- MUSHROOM: spotted cap over a bent pale body, two mouths, leaves for feet ----------------------------------------------------------------------------------------------------------------------------------------------------------------------
def mushroom(name, cap, capl, capd, spot, stem, steml, stemd, gum, leaf):
    bpy.ops.wm.read_factory_settings(use_empty=True); sculpt.start()
    way = [V((0, 0, 2.0)), V((0, 1.6, 5.0)), V((0, 2.6, 9.0)), V((0, 1.8, 13.0)), V((0, .2, 16.4)), V((0, -.6, 19.0))]
    k = clay('Body', stem, [[(*p, r_) for p, r_ in zip(way, (3.4, 3.7, 3.1, 2.3, 1.9, 1.8))], (0, -1.6, 4.6, 3.3, 3.2, 2.6), [(0, -3.0, 5.4, 2.4), (0, -5.4, 5.6, 1.9)], [(0, -3.0, 3.0, 2.0), (0, -5.0, 2.6, 1.6)]], .18, 6, 3400)
    sculpt.group = 'Body'
    for i in range(7): z = 6.0+1.6*i; p = k.tree.ray_cast(V((0, 20, z)), -Y)[0]; line(stemd, [(-1.0+.1*i, p.y-.25, z-.3, 0), (0, p.y+.04, z, .34, .16), (1.0-.1*i, p.y-.25, z-.3, 0)], Z, 7, 3)
    egg('2a0c10', (0, -5.2, 4.1), (1.9, 2.0, .95), n=20, r=11)
    for s in (1, -1):
        for i in range(7): x = -1.5+.5*i; spike('f6ecd0', V((x, -6.7+.22*x*x, 4.1+.72*s)), V((0, -.25, -s)), .26, .85, 8)
    line(gum, [(-2.0, -4.4, 4.2, 0), (-1.6, -6.4, 5.1, .34), (0, -7.2, 5.3, .38), (1.6, -6.4, 5.1, .34), (2.0, -4.4, 4.2, 0)], Z, 9, 4); line(gum, [(-2.0, -4.4, 4.0, 0), (-1.5, -6.0, 3.1, .34), (0, -6.7, 2.9, .38), (1.5, -6.0, 3.1, .34), (2.0, -4.4, 4.0, 0)], Z, 9, 4); line('e87a90', [(0, -3.6, 3.7, 0), (0, -5.6, 3.7, .9, .3), (0, -7.8, 3.2, .6, .24), (0, -8.8, 2.4, 0)], X, 10, 3)
    sculpt.group = 'Cap'; n_ = 48
    prof = [(0, 28.6), (2.4, 28.3), (4.8, 27.2), (6.8, 25.2), (7.9, 22.8), (8.1, 21.0), (7.4, 19.6)]; und = [(7.4, 19.6), (6.2, 19.5), (4.4, 20.0), (2.0, 20.6), (0, 20.6)]
    f_ = lambda q, z, t: V((q*sin(t)*(1+.03*sin(5*t)), -q*cos(t)*(1+.03*cos(4*t))-.4, z+.25*sin(3*t)*(q/8)))
    sculpt.mesh.surface([[sculpt.vertex(f_(q, z, tau*j/n_), cap, .72+.28*(z-19)/9.6) for j in range(n_)] if q else [sculpt.vertex(V((0, -.4, z)), cap)] for q, z in prof]); sculpt.mesh.surface([[sculpt.vertex(f_(q, z, tau*j/n_), capd, .75 if j % 2 else .5) for j in range(n_)] if q else [sculpt.vertex(V((0, -.4, z)), capd)] for q, z in und])
    line(capl, [(*f_(8.05, 20.6, tau*j/n_), .42, .5) for j in range(n_+1)], Z, 9, 1); rnd = random.Random(9)
    for i in range(17):
        q = (.08+.74*((i*.618) % 1)**1.0); t = i*2.4; k_ = q*(len(prof)-2); a = prof[int(k_)]; b = prof[int(k_)+1]; u = k_-int(k_); p = f_(a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u, t); nn = V((sin(t)*(.25+q), -cos(t)*(.25+q), 1.1-q)).normalized(); r_ = .65+.55*rnd.random(); egg(spot, p-nn*.05, (r_*1.25, r_*.85, .30), nn.to_track_quat('Z', 'Y').to_euler(), 14, 7)
    egg('2a0c10', (0, -6.6, 19.7), (3.0, 1.9, 1.0), n=22, r=11); line(gum, [(-3.3, -5.6, 20.0, 0), (-2.4, -7.7, 20.5, .46), (0, -8.8, 20.8, .5), (2.4, -7.7, 20.5, .46), (3.3, -5.6, 20.0, 0)], Z, 10, 4); line(gum, [(-3.3, -5.6, 19.8, 0), (-2.2, -7.4, 18.7, .46), (0, -8.2, 18.4, .5), (2.2, -7.4, 18.7, .46), (3.3, -5.6, 19.8, 0)], Z, 10, 4)
    for i in range(8): x = -2.1+.6*i; spike('f6ecd0', V((x, -7.9+.2*x*x, 20.35)), V((0, -.2, -1)), .28, .95, 8)
    sculpt.group = 'Leaf'
    for i in range(7): t = tau*(i+.3)/7; q = V((sin(t), -cos(t), 0)); line((leaf, capd)[i % 2], [(*(q*1.6+Z*1.4), 0), (*(q*3.6+Z*1.2), 1.5, .32), (*(q*6.0+Z*.6), 1.2, .26), (*(q*7.8+Z*.35), 0)], q.cross(Z), 10, 4)
    B = [('Foot', V((0, 0, 0)), V((0, 0, 2)), None)]+[('S%d' % i, way[i], way[i+1], 'Foot' if i == 0 else 'S%d' % (i-1)) for i in range(5)]+[('Cap', way[5], way[5]+Z*8, 'S4')]
    def w(g, p):
        if g == 'Leaf': return {'Foot': 1}
        if g == 'Cap': return {'Cap': 1}
        if p.z < 6.6 or p.y < -3: return {'S0': 1}
        u = max(0, min(4.99, 5*(p.z-2)/17)); i = int(u); k_ = u-i; return {'S%d' % i: 1-k_, 'S%d' % min(4, i+1): k_}
    c = Creature(name, F, B, w)
    def go_(b, cap_=(0, 0, 0), sq=0., shift=(0, 0, 0), side=0.): L = {'S%d' % i: rx(b)@ry(side) for i in range(5)}; L['S0'] = I(0, 0, -sq)@L['S0']; L['Foot'] = I(*shift); L['Cap'] = turn3(cap_); return c.pose(L)
    def stand(f): a = tau*f/120; return go_(.020*sin(a), (.05*sin(a-.8), .05*sin(2*a), .08*sin(a)), .25*sin(a)**2, side=.012*sin(a+.5))
    def hop(f): u = f/48; air = max(0, sin(pi*(u-.30)/.45)) if .30 < u < .75 else 0; cr = exp(-((u-.18)/.10)**2)+.8*exp(-((u-.84)/.08)**2); return go_(.07*cr-.05*air, (.16*cr-.14*air, 0, 0), 1.3*cr, (0, 0, 3.6*air), .02*sin(tau*u))
    def bite(f): b = step(0, 18, f)*(1-step(26, 32, f)); o = step(26, 32, f)*(1-step(42, 66, f)); return go_(-.11*b+.19*o, (-.25*b+.28*o, 0, 0), .8*b)
    ship(c, [('Stand', 120, stand), ('Walk', 48, hop), ('Hit', 26, lambda f: go_(-.10*sin(pi*f/26), (-.2*sin(pi*f/26), .15*sin(f*.8)*sin(pi*f/26), 0), .5*sin(pi*f/26))), ('Attack', 66, bite)], size=(280, 320), width=40, marks=dict(hit_at=31/60), pictures=[('a', 'Stand', 0, -28, 10), ('b', 'Stand', 40, 150, 14), ('c', 'Walk', 25, 60, 8), ('d0', 'Attack', 20, 60, 10), ('d1', 'Attack', 33, 60, 10)])


# ---- SPECTRE: ball of shadow with torn spikes, one hole of a mouth, two scythe arms, a horn that whips out -------------------------------------------------------------------------------------------------------------------------------------------------
def spectre(name, g, gl, gd, glow):
    bpy.ops.wm.read_factory_settings(use_empty=True); sculpt.start(); O = V((0, 0, 11)); rnd = random.Random(13)
    k = clay('Body', g, [(0, 0, 11, 5.2, 4.8, 5.0), (0, 1.6, 13.6, 4.2, 3.8, 3.4), ('s', 2.6, -.8, 12.6, 2.8, 2.8, 2.6)], .2, 6, 3000)
    sculpt.group = 'Body'; egg('0c0a0e', k.front(0, 10.0, -1.2), (2.7, 1.9, 2.3), n=24, r=14)
    for i in range(13): t = tau*i/13; p = k.front(2.5*sin(t), 10.0+2.1*cos(t), .05); spike('dcd6c4' if i % 2 else gl, p, V((-sin(t), -.45, -cos(t))), .36, 1.7, 8)
    sculpt.group = 'Glow'
    for s in sides: egg(glow, k.front(s*2.3, 14.0, -.05), (.95, .4, .48), (0, s*-.45, s*.3), 14, 8); egg('100a0a', k.front(s*2.2, 14.0, .28), (.18, .2, .36), n=8, r=6)
    sculpt.group = 'Body'
    for i in range(46):                                   # torn spikes that all sweep backwards
        z = 1-2*(i+.5)/46; t = i*2.39996; q = V((sqrt(1-z*z)*sin(t), -sqrt(1-z*z)*cos(t), z))
        if q.y < -.55: continue
        h = k.tree.ray_cast(O+V((0, .6, 1))+q*14, -q); L = 3.0+3.4*rnd.random()*(.6+.4*max(0, q.y+.4))
        if h[0]: d = (q+V((0, .85, .15))).normalized(); line((gd, g, gl, gd)[i % 4], [(*(h[0]-q*.6), 0), (*(h[0]+q*.1), 1.0, .5), (*(h[0]+d*L*.55), .62, .32), (*(h[0]+d*L+Z*.5), 0)], fk.across(d), 8, 3)
    for s in sides:
        sculpt.group = 'Arm%d' % s; limb(gd, [(s*4.2, -1.0, 11.6, 1.1), (s*7.0, -1.6, 13.4, .95), (s*8.6, -3.6, 12.0, .85)], 12, 4); line(gl, [(s*8.2, -3.0, 12.6, 0), (s*8.9, -4.2, 12.0, .95, .35), (s*9.2, -6.6, 9.4, .85, .28), (s*8.0, -8.6, 6.4, .5, .2), (s*6.4, -9.6, 4.6, 0)], X, 11, 4)
    way = [V((0, 1.4, 15.6)), V((0, 3.6, 18.6)), V((0, 5.0, 21.8)), V((0, 4.4, 25.0)), V((0, 1.8, 27.2))]; sculpt.group = 'Horn_'; limb(gd, [(*p, r_) for p, r_ in zip(way, (1.7, 1.25, .95, .6, .16))], 14, 5)
    for i in range(5): u = i/5*4; a = way[int(u)].lerp(way[min(4, int(u)+1)], u-int(u)); spike(gl, a+V((0, .6, .3)), V((0, 1, .5)), .34*(1.2-i/6), 1.5, 7)
    B = [('Root', O, O+Z*4, None)]+[('H%d' % i, way[i], way[i+1], 'Root' if i == 0 else 'H%d' % (i-1)) for i in range(4)]+[('Arm'+n, V((s*4.2, -1.0, 11.6)), V((s*8.6, -3.6, 12)), 'Root') for n, s in SIDES.items()]+[('Claw'+n, V((s*8.4, -3.4, 12.2)), V((s*7, -9, 5)), 'Arm'+n) for n, s in SIDES.items()]
    def w(gr, p):
        if gr.startswith('Arm'): n = '.L' if p.x > 0 else '.R'; q = step(-2.6, -4.0, p.y) if False else 1-step(-4.0, -2.8, p.y); return {'Arm'+n: 1-q, 'Claw'+n: q}
        if gr == 'Horn_': u = max(0, min(3.99, 4*(p.z-15.6)/11.6)); i = int(u); k_ = u-i; return {'H%d' % i: 1-k_*.5, 'H%d' % min(3, i+1): k_*.5} if i < 3 else {'H3': 1}
        return {'Root': 1}
    c = Creature(name, F, B, w)
    def mv(f, N, lean=0., op=0., whip=0., shift=(0, 0, 0), turn=0.):
        a = tau*f/N; L = {'Root': I(shift[0]+.4*sin(a), shift[1], shift[2]+1.1*sin(2*a))@rz(turn)@rx(lean+.05*sin(2*a))@ry(.07*sin(a))}
        for i in range(4): L['H%d' % i] = rx(.10*sin(2*a-.7*i)+whip)
        for n, s in SIDES.items(): L['Arm'+n] = rz(-s*(.10*sin(2*a)+op))@ry(-s*.10*sin(2*a+.6)); L['Claw'+n] = rx(.18*sin(2*a-.6)-.6*op)
        return c.pose(L)
    def cut(f): p = step(0, 18, f)*(1-step(24, 30, f)); q = step(24, 30, f)*(1-step(42, 66, f)); return mv(f, 66, -.25*p+.40*q, -.9*p+.55*q, -.22*p+.36*q, (0, 2*p-6*q, 1.5*p-2*q))
    ship(c, [('Stand', 120, lambda f: mv(f, 120)), ('Walk', 80, lambda f: mv(f, 80, .28, -.1)), ('Hit', 26, lambda f: mv(0, 26, -.35*sin(pi*f/26), -.4*sin(pi*f/26), 0, (0, 2.5*sin(pi*f/26), 0))), ('Attack', 66, cut)], size=(300, 290), width=38, centre=(0, 0, 14), marks=dict(hit_at=29/60), pictures=[('a', 'Stand', 0, -28, 10), ('b', 'Stand', 40, 150, 14), ('c', 'Walk', 25, 60, 8), ('d0', 'Attack', 20, 40, 10), ('d1', 'Attack', 32, 40, 10)])


# ---- BIRD: man sized harpy with an orange body, black crest, wings with fingers, yellow claws ------------------------------------------------------------------------------------------------------------------------------------------------------------------
def bird(name, f1, f2, fd, crest, legc, claw, eyec):
    bpy.ops.wm.read_factory_settings(use_empty=True); sculpt.start(); import big_bird as bb; up_z = 12.
    k = clay('Body', f1, [(0, .6, 19, 3.6, 3.6, 4.6), (0, -.8, 23, 3.3, 3.1, 3.4), [(0, -1.4, 25.6, 2.3), (0, -2.6, 28.4, 2.0)], ('s', 1.9, .4, 15.6, 1.9, 2.1, 2.6)], .18, 6, 2800); rnd = random.Random(21)
    for i in range(6):
        for j in range(11):
            t = tau*(j+.5*(i % 2))/11; z = 26-2.0*i; q = V((sin(t), -cos(t), 0)); h = k.tree.ray_cast(V((0, 0, z))+q*12, -q)
            if h[0]: bb.feather('Body', (f1, f2, f1, fd)[(i+j) % 4], h[0]-q*.2+Z*.6, q*.28-Z, q, 3.0+.6*rnd.random(), 1.15, .05, n=4, flat=.16, g0=.7)
    face = clay('Head', f1, [(0, -3.6, 30.0, 2.7, 2.8, 2.6), ('s', 1.3, -5.2, 31.0, .9, .8, .45)], .13, 5, 1600); sculpt.group = 'Beak'
    line(claw and 'e8b43a', [(0, -5.0, 30.2, 0), (0, -5.6, 30.1, 1.15, 1.1), (0, -7.6, 29.4, .85, .9), (0, -9.0, 28.0, .4, .5), (0, -9.0, 26.9, 0)], X, 16, 4); line('b57a1c', [(0, -5.0, 28.9, 0), (0, -5.6, 28.8, .9, .5), (0, -7.4, 28.2, .5, .35), (0, -8.0, 27.8, 0)], X, 12, 3)
    head_eyes(((1.35, 0, 30.4), .7, .0, .70), on=face, deep=.4, ball='f6f0d8', iris=eyec, pupil='100a08', lid=f1, rim=fd, slope=.46, open_=.18, under=-.5)
    for i in range(12): t = -1.4+2.8*i/11; bb.feather('Hair', (crest, '34303a')[i % 2], V((1.4*sin(t), -3.4+1.0*(i % 3), 32.0)), V((.7*sin(t), .75+.25*(i % 2), .75)), V((0, -.6, .8)), 4.4+1.2*(i % 2), .85, -.10, point=True, n=5, flat=.25)
    for i in range(7): a = -1+2*i/6; bb.feather('Tail', (f1, f2)[i % 2], V((.9*a, 3.0, 14.6-.1*abs(a))), V((.42*a, .55, -.75)), V((0, .8, .5)), 9.5-1.5*abs(a), 1.35, .08, tip=fd, tip_from=.82, n=6)
    JW = [V((3.0, .2, 25.0)), V((8.6, 1.4, 26.4)), V((14.6, .2, 27.0)), V((18.6, .4, 26.6))]
    for s in sides:
        sg = '.L' if s > 0 else '.R'; q_ = lambda p: V((s*p[0], p[1], p[2])); sculpt.group = 'Wing'+sg; limb(f1, [(*q_(JW[0]), 1.5), (*q_(JW[1]), 1.05), (*q_(JW[2]), .85), (*q_(JW[3]), .5)], 14, 4)
        for i in range(8): u = i/7; a = radians(20+66*u); p = JW[2].lerp(JW[3], u); bb.feather('Prim%s%d' % (sg, i), f1, q_(p), V((s*sin(a), .12, -cos(a))), V((0, 1, 0)), 11.5+2.5*sin(pi*(.3+.5*u)), 1.15, .05, sweep=s*.04, tip=fd, tip_from=.78, n=6, g0=.65)
        for i in range(9): u = i/8; p = JW[0].lerp(JW[1], min(1, 2*u)) if u < .5 else JW[1].lerp(JW[2], 2*u-1); bb.feather('Sec%s%02d' % (sg, round(p.x)), (f2, f1)[i % 2], q_(p), V((s*(.05+.30*u), .10, -1)), V((0, 1, 0)), 10.0, 1.25, .05, tip=fd, tip_from=.84, n=6, g0=.65)
        for i in range(12): u = i/11; p = JW[0].lerp(JW[1], min(1, 2*u)) if u < .5 else JW[1].lerp(JW[2], 2*u-1); bb.feather('Sec%s%02d' % (sg, round(p.x)), (f1, f2)[i % 2], q_(p)+V((0, .6, .3)), V((s*(.05+.25*u), .16, -1)), V((0, 1, .1)), 5.0, 1.05, .05, n=5, g0=.75)
        g = 'Leg'+sg; sculpt.group = g; limb(f2, [(s*1.9, .4, 15.0, 1.8), (s*2.3, -.6, 12.6, 1.2), (s*2.4, .6, 10.4, .75)], 14, 3); limb(legc, [(s*2.4, .6, 10.6, .55), (s*2.6, -1.6, 8.0, .5), (s*2.7, -2.0, 6.8, .6)], 11, 3)
        for j in range(4): a = (-.6, 0, .6, pi)[j]; d = V((sin(a), -cos(a), 0)); p = V((s*2.7, -2.0, 6.7)); limb(legc, [(*p, .5), (*(p+d*1.6-Z*.4), .42), (*(p+d*2.8-Z*1.3), .34)], 10, 3); spike(claw, p+d*2.9-Z*1.5, d*.35-Z, .30, 1.6, 8, bend=-d*.5)
    up = V((0, 0, up_z-6)); co = sculpt.mesh.coords
    for i in range(len(co)): co[i] = V(co[i])+up
    ey = {s: (V(q[0])+up, q[1]) for s, q in fk.EYES.items()}; m2 = lambda p, s: V((s*p.x, p.y, p.z))+up
    B = [('Root', V((0, .4, 18))+up, V((0, .4, 24))+up, None), ('Head', V((0, -1.8, 27))+up, V((0, -4, 31))+up, 'Root'), ('Tail', V((0, 3, 15))+up, V((0, 7, 8))+up, 'Root')]
    for n, s in SIDES.items(): B += [('Lid'+n, ey[s][0], ey[s][0]+ey[s][1], 'Head'), ('Leg'+n, V((s*1.9, .4, 15.2))+up, V((s*2.6, -1.6, 7))+up, 'Root')]+[('W%d%s' % (i, n), m2(JW[i], s), m2(JW[i+1], s), 'Root' if i == 0 else 'W%d%s' % (i-1, n)) for i in range(3)]
    def ch(x, n): e = step(7.0, 10.2, x); w_ = step(13.2, 16.0, x); r_ = 1-step(1.6, 3.6, x); return {'Root': r_, 'W0'+n: (1-r_)*(1-e), 'W1'+n: (1-r_)*e*(1-w_), 'W2'+n: (1-r_)*e*w_}
    def w(g, p):
        n = '.L' if p.x > 0 else '.R'
        if g.startswith('Lid'): return {'Lid'+n: 1}
        if g.startswith(('Head', 'Eye', 'Beak', 'Hair')): return {'Head': 1}
        if g == 'Tail': return {'Tail': 1}
        if g.startswith('Leg'): return {g: 1}
        if g.startswith('Prim'): return {'W2'+g[4:6]: 1}
        if g.startswith('Sec'): return {k_: v for k_, v in ch(max(3.6, float(g[5:])), g[3:5]).items() if v > 0}
        if g.startswith('Wing'): return ch(abs(p.x), g[4:])
        h = step(26, 28.4, p.z-up.z); return {'Root': 1-h, 'Head': h}
    c = Creature(name, F, B, w, {'Body': .8})
    def fly(f, N, amp=1., lean=0., shift=(0, 0, 0), legs_=0., still=0.):
        a = tau*f/N; L = {'Root': I(shift[0], shift[1], shift[2]-1.6*amp*sin(a+.5))@rx(lean), 'Head': rx(-lean*.8+.04*sin(a)), 'Tail': rx(.15*sin(a-1)-.2*lean)}
        for n, s in SIDES.items():
            L['W0'+n] = ry(-s*(.18+.72*amp*cos(a)+still))@rz(s*.10*sin(a)); L['W1'+n] = ry(-s*(-.12+.38*amp*cos(a-.7))); L['W2'+n] = ry(-s*(-.10+.55*amp*cos(a-1.3))); L['Leg'+n] = rx(legs_+.12*sin(a-1+.4*s))
        m = c.pose(L)
        for n, s in SIDES.items(): m['Lid'+n] = m['Head']
        return m
    def strike(f): p = step(0, 20, f)*(1-step(26, 34, f)); q = step(26, 34, f)*(1-step(44, 72, f)); return fly(f*2, 48, 1-.6*q, -.25*p-.55*q, (0, 3*p-9*q, 5*p-7*q), -.3*p-1.0*q, .5*q)
    ship(c, [('Stand', 48, lambda f: fly(f, 48)), ('Walk', 40, lambda f: fly(f, 40, 1.05, .45, legs_=.7)), ('Hit', 24, lambda f: fly(0, 48, 1, -.4*sin(pi*f/24), (0, 2*sin(pi*f/24), 0))), ('Attack', 72, strike)], size=(330, 300), width=56, centre=(0, 0, 24), marks=dict(hit_at=34/60), pictures=[('a', 'Stand', 0, -28, 10), ('b', 'Stand', 20, 150, 14), ('c', 'Walk', 25, 60, 8), ('d0', 'Attack', 20, 30, 10), ('d1', 'Attack', 36, 30, 10)])


# ---- BONE HEAP: pile of bones out of which the ghosts come -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def heap(name, b, bl, bd, glow):
    bpy.ops.wm.read_factory_settings(use_empty=True); sculpt.start(); rnd = random.Random(17)
    sculpt.group = 'Heap'; egg('4a4236', (0, 0, .2), (8.0, 6.6, 4.0), n=26, r=14)
    sculpt.mesh.coords[:] = [V((V(p).x, V(p).y, max(0, V(p).z))) for p in sculpt.mesh.coords]
    for i in range(120):
        t = rnd.random()*tau; q = rnd.random()**.55; z = 4.4*sqrt(max(0, 1-q*q)); c = V((9.0*q*sin(t), -7.4*q*cos(t), .5+z)); d = V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.45, .45))).normalized(); L = 1.6+2.2*rnd.random(); g_ = 'Heap' if i < 40 else 'Loose%d' % (i % 3); sculpt.group = g_
        a, e = c-d*L, c+d*L; a.z, e.z = max(.45, a.z), max(.45, e.z); d = (e-a).normalized(); s_ = fk.across(d); col = (b, bl, bd, b)[i % 4]
        line(col, [(*(a-d*.3), 0), (*a, .55, .42), (*a.lerp(e, .16), .34), (*a.lerp(e, .84), .34), (*e, .55, .42), (*(e+d*.3), 0)], s_, 9, 3)
        for p, k_ in ((a, -1), (e, 1)): egg(col, p+s_*.32+d*k_*.12, (.36, .36, .36), n=8, r=6); egg(col, p-s_*.32+d*k_*.12, (.36, .36, .36), n=8, r=6)
    for i in range(7): t = tau*i/7+.4; q = V((sin(t), -cos(t)*.8, 0)); sculpt.group = 'Heap'; line((bl, b)[i % 2], [(*(q*6.0+Z*1.6), 0), (*(q*8.4+Z*3.6), .46), (*(q*8.8+Z*6.2), .36), (*(q*7.2+Z*8.0), 0)], q.cross(Z), 9, 4)
    for i, (o, k_, tn) in enumerate(((V((-2.4, -5.4, 4.6)), .74, .5), (V((3.6, -4.2, 5.0)), .66, -.7), (V((.4, -.6, 6.6)), .84, .1))):
        i0 = len(sculpt.mesh.coords); w0 = len(sculpt.mesh.weights); skull(b, bl, bd, glow, V((0, 0, 0)), k_); R = M.Rotation(tn, 3, 'Z')@M.Rotation(.18, 3, 'X'); co = sculpt.mesh.coords
        for j in range(i0, len(co)): co[j] = R@V(co[j])+o
        for j in range(w0, len(sculpt.mesh.weights)): sculpt.mesh.weights[j] = 'Skull%d' % i
    B = [('Root', V((0, 0, 0)), V((0, 0, 4)), None)]+[('Loose%d' % i, V((0, 0, 1)), V((0, 0, 5)), 'Root') for i in range(3)]+[('Skull%d' % i, o, o+Z*2, 'Root') for i, o in enumerate((V((-2.4, -5.4, 5.0)), V((3.6, -4.2, 5.6)), V((.4, .4, 7.4))))]
    c = Creature(name, F, B, lambda g, p: {g if g != 'Heap' else 'Root': 1})
    def rattle(f, N, k_): a = tau*f/N; L = {'Loose%d' % i: I(.06*k_*sin(5*a+i), 0, .10*k_*abs(sin(4*a+2*i)))@rz(.02*k_*sin(3*a+i)) for i in range(3)}; L.update({'Skull%d' % i: rx(.05*k_*sin(3*a+i))@rz(.10*k_*sin((1+i)*a+i)) for i in range(3)}); return c.pose(L)
    ship(c, [('Stand', 180, lambda f: rattle(f, 180, 1)), ('Attack', 60, lambda f: rattle(f, 60, 1+5*sin(pi*f/60)))], size=(300, 240), width=26, pictures=[('a', 'Stand', 0, -28, 18), ('b', 'Stand', 40, 150, 18), ('c', 'Stand', 90, 60, 14), ('d0', 'Attack', 20, -30, 30), ('d1', 'Attack', 32, 10, 12)])


# ---- FIRE DEMON: glowing giant whose legs are a column of flames -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def FIRE_CELL(px, tint):
    """which cell (column, row) of the colour table holds this colour"""
    want = [c**(1/2.2) for c in tint]; best = min(((sum((float(px[r_*64+61, c_*64+32, i])-want[i])**2 for i in range(3)), c_, r_) for r_ in range(px.shape[0]//64) for c_ in range(px.shape[1]//64))); return best[1], best[2]


def fire(name, hot, mid_, red, dark):
    start(hip=(2.6, .8, 13), knee=(2.8, .2, 8), ankle=(2.8, .8, 3), shoulder=(9.2, -.6, 32), elbow=(13.0, .8, 25), wrist=(13.4, -3.0, 18.8), neck=(0, -2.0, 35), waist=(0, .6, 20), hips=(0, .8, 13))
    k = clay('Body', hot, [(0, .8, 14, 3.6, 3.2, 4.0), (0, .6, 19, 4.4, 3.8, 4.0), (0, .4, 24, 6.2, 4.8, 4.0), (0, 0, 29.6, 8.4, 5.8, 5.0), (0, 1.6, 32, 7.6, 4.8, 4.0), ('s', 3.6, -3.8, 30.0, 4.0, 2.2, 2.8), ('s', [(3.6, -.2, 33.6, 3.0), (8.8, -.6, 32.4, 3.1)]), [(0, -.4, 33, 3.2), (0, -2.4, 36, 2.6)], [(0, .8, 14, 3.4), (0, .8, 8, 4.0), (0, .8, 5.0, 4.4)]], .24, 6, 5200)
    sculpt.group = 'Body'; line(mid_, [(*k.front(0, 31.4, -.05), 0), (*k.front(0, 29.0, .0), .24), (*k.front(0, 25, .0), .20), (*k.front(0, 20, -.05), 0)], X, 7, 4)
    arms(hot, (3.2, 2.7, 2.1, 2.3, 1.6), 'fist', 1.50, None, red, .95, 2200)
    face = clay('Head', hot, [(0, -3.8, 38.4, 3.0, 3.1, 3.2), (0, -5.4, 36.4, 2.4, 2.0, 1.7), ('s', [(.4, -6.4, 39.2, .6), (1.6, -6.2, 39.6, .75), (2.8, -5.0, 40.0, .5)])], .15, 5, 2600)
    sculpt.group = 'Head'; egg(dark, face.front(0, 35.7, -.10), (1.15, .5, .38), n=14, r=8)
    for s in sides: egg(dark, face.front(s*1.25, 38.3, -.15), (.90, .5, .50), (0, s*-.40, s*.2), 14, 8)
    sculpt.group = 'Glow'
    for s in sides: egg('fff6c0', face.front(s*1.2, 38.2, .20), (.46, .24, .20), (0, s*-.45, 0), 10, 7)
    rnd = random.Random(31); given = {}                   # given = heat of the points of the flames, foot hot, tips red
    def flame(group, p, d, L, W, cool=1., n_=8, k_=3):
        """a licking tongue: belly low, bends twice, ends in a thin point"""
        d = V(d).normalized(); ax = fk.across(d); ay = d.cross(ax); sculpt.group = group; ph = rnd.random()*tau; aw = ax*cos(ph)+ay*sin(ph); lean = V((rnd.uniform(-.25, .25), rnd.uniform(-.05, .30), .35))*L*.45
        U_ = [(0, 0), (.06, .72), (.20, 1.0), (.38, .86), (.56, .58), (.74, .32), (.89, .13), (1, 0)]; P = [p-d*W*.5+d*(L+W*.5)*u+lean*u*u+aw*W*.85*sin(5.2*u+ph)*u for u, _ in U_]
        first = len(sculpt.mesh.coords); line(hot, [(*q, w_*W, w_*W*.68) for q, (u, w_) in zip(P, U_)], ay, n_, k_)
        for i_ in range(first, len(sculpt.mesh.coords)): u = max(0, min(1, (V(sculpt.mesh.coords[i_])-p).dot(d+lean*.5/L)/L)); given[i_] = cool*(.95-.88*u**.75)
    for i in range(10): t = -1.9+3.8*i/9; flame('Flame_Head', V((2.3*sin(t), -3.2+1.6*(1-cos(t))+.6*(i % 2), 40.2-.7*abs(t))), V((.6*sin(t), .55, 1)), 6.0+2.8*(i % 2), 1.35, .72)
    for s in sides:
        for i in range(6): flame('Flame_Up%d' % s, m_(J['shoulder'], s)+V((s*(-.9+.75*i), 1.5-.5*(i % 3), 2.7-.12*i*i)), V((s*(.05+.10*i), .30, 1)), 5.6+2.4*(i % 2)-.3*i, 1.25)
        for i in range(5): e, w = m_(J['elbow'], s), m_(J['wrist'], s); flame('Flame_Fore%d' % s, e.lerp(w, .18*i)+V((s*(.9+.3*(i % 2)), 1.5, .2)), V((s*.45, .7, .9)), 3.6+1.2*(i % 2), .95)
        for i in range(4): h = k.hit((s*(1.6+1.7*i), 30, 32.8-1.9*i), -Y)[0]; flame('Body', h-Y*.4, V((s*.12, .55, 1)), 5.0+1.6*(i % 2), 1.35)
        for i in range(3): h = k.hit((s*30, .8+.8*i, 25.5-4.2*i), V((-s, 0, 0)))[0]; flame('Body', h-V((s*.3, 0, 0)), V((s*.40, .25, 1)), 3.8, 1.0)
    for r_, n, L, W in ((7.6, 15, 6.4, 2.2), (5.6, 12, 9.0, 2.2), (4.0, 9, 11.0, 2.0)):
        for i in range(n): t = tau*(i+.4*(r_ < 6))/n; flame('Flame_Low%d' % (i % 3), V((r_*sin(t), .8-r_*cos(t), 1.0)), V((.32*sin(t), -.32*cos(t), 1)), L*(.8+.4*rnd.random()), W)
    sculpt.group = 'Pool'; first = len(sculpt.mesh.coords); sculpt.mesh.surface([[sculpt.vertex(V((0, .8, 1.6)), hot)]]+[[sculpt.vertex(V((q*sin(t)*(1+.10*sin(6*t)), .8-q*cos(t)*(1+.10*cos(5*t)), z)), hot) for t in (tau*j/40 for j in range(40))] for q, z in ((4.0, 1.5), (7.0, 1.2), (9.2, .6), (10.4, .0))])
    for i_ in range(first, len(sculpt.mesh.coords)): c_ = V(sculpt.mesh.coords[i_]); given[i_] = max(.12, .75-.62*(V((c_.x, c_.y-.8, 0)).length/10)**2)
    for s in sides: sculpt.group = 'Leg%d' % s; egg(hot, m_(J['knee'], s), (.4, .4, .4), n=8, r=5); sculpt.group = 'Foot%d' % s; egg(hot, m_(J['ankle'], s)-Z*2.6, (.6, .8, .35), n=10, r=7)
    from mathutils import noise
    tint = sculpt.mesh.rgb(hot)                           # heat -> the light value of the one colour `hot`; the soft contact shade cools the hollows by itself; the ramp comes into the picture below
    for i_, (c_, g_) in enumerate(sculpt.mesh.colors):
        if c_ != tint: continue
        p_ = V(sculpt.mesh.coords[i_]); gr = sculpt.mesh.weights[i_]
        h_ = given.get(i_); h_ = h_ if h_ is not None else (.46 if gr == 'Head' else .70)+.80*noise.noise(V((p_.x*.42, p_.y*.42, p_.z*.16)))+.30*noise.noise(V((p_.x*1.1, p_.y*1.1, p_.z*.45+9)))
        sculpt.mesh.colors[i_] = (c_, .40+.60*max(0, min(1, h_)))
    fl = lambda b: (lambda g, p: {b+('.R' if g.endswith('-1') else '.L'): 1})
    r = finish(name, F, None, dict(Flame_Head='Head', Flame_Up=fl('Upper'), Flame_Fore=fl('Fore'), Flame_Low0='Low0', Flame_Low1='Low1', Flame_Low2='Low2', Pool='Pool', Glow='Head'), {}, None, (14, 24), neck=(35.2, 2.8), extra=[('Low%d' % i, V((0, .8, 0)), V((0, .8, 6)), None) for i in range(3)]+[('Pool', V((0, .8, 0)), V((3, .8, 0)), None)])
    import numpy as np
    for m in r.man.data.materials:                        # the fire picture: the row of the colour `hot` becomes a ramp of embers, flame and white heat; it gives light by itself
        b = m.node_tree.nodes.get('Principled BSDF'); tex = next(n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE'); im = tex.image; w_, h_ = im.size; px = np.empty(w_*h_*4, dtype='f'); im.pixels.foreach_get(px); px = px.reshape(h_, w_, 4)
        stops = [(0, '2a0604'), (.16, '7a0e06'), (.34, 'd8240e'), (.52, 'ff5a10'), (.70, 'ff9a20'), (.86, 'ffd45a'), (1, 'fff2b8')]; col = [[int(c[i:i+2], 16)/255 for i in (0, 2, 4)] for _, c in stops]
        cell = FIRE_CELL(px, tint)
        for row in range(64):
            v = max(0, min(1, (row-5)/53)); px[cell[1]*64+row, cell[0]*64:cell[0]*64+64, :3] = [np.interp(v, [q for q, _ in stops], [c[i] for c in col]) for i in range(3)]
        im.pixels.foreach_set(px.ravel()); im.pack(); m.node_tree.links.new(tex.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .55
    def more(m, c, f):
        N = {'Stand': 180, 'Walk': 90}.get(c, 60); a = tau*f/N; q = V((0, .8, 0)); o = m['Hips']@V((0, .8, 13)); d = V((o.x, o.y-.8, 0))*.6; lean = I(d.x, d.y, 0)
        for i in range(3): k_ = 1+.16*sin((4 if N > 100 else 3)*a+2.1*i); m['Low%d' % i] = lean@T(q)@rz(.10*sin(2*a+i))@M.Diagonal((1, 1, k_, 1))@T(-q)
        m['Pool'] = lean
        for n in SIDES:
            for b_ in ('Thigh', 'Shin', 'Foot'): m[b_+n] = lean
    solve = r.solve
    r.LIMIT_WARN = 99; mv = Moves(r, .06, None, breath=1.6, more=more, l=tuple(r.L0['.L']+V((1.4, -2.4, 1.4))), rr=tuple(r.L0['.R']+V((-1.4, -2.4, 1.4))))
    def glide(f): a = tau*f/90; q = dict(mv.POSE); q['hip'] = (.8*sin(a), 0, .5*sin(2*a)); q['chest'] = (.20+.03*sin(2*a), .04*sin(a), .06*sin(a)); q['head'] = (-.10, 0, 0); q['l'] = tuple(V(mv.l)+V((.6, 1.4*sin(a), .6))); q['r'] = tuple(V(mv.rr)+V((-.6, -1.4*sin(a), .6))); return mv.done(solve(q), 'Walk', f)
    U = dict(r=(-3.4, -2.6, 13.0), rp=(-1, .2, .1), chest=(-.16, 0, -.26), head=(.1, 0, .2)); D = dict(r=(2.0, -14.0, -2.0), rp=(-1, .4, -.3), chest=(.30, 0, .34), head=(-.2, 0, -.2), l=tuple(V(mv.l)+V((1, 4, 1))))
    save(r, [('Stand', 180, lambda f: mv.stand(f)), ('Walk', 90, glide), mv.keys('Attack', [(0, {}, 's'), (20, U, 's'), (32, dict(U, chest=(-.2, 0, -.3)), 's'), (40, D, 'i'), (50, D, 's'), (78, {}, 's')]), mv.hit()], (28, 41), (330, 340), marks=dict(hit_at=40/60), walk=None)


# ---- GOLA: head and neck of the great dragon -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def gola(name, sk, skl, skd, fin, finl, horn, eyec):
    bpy.ops.wm.read_factory_settings(use_empty=True); sculpt.start(); rnd = random.Random(41)
    way = [V((0, 34, 78)), V((0, 33, 64)), V((0, 28, 52)), V((0, 20, 43)), V((0, 10, 38)), V((0, 1, 36))]
    k = clay('Neck', sk, [[(*p, r_) for p, r_ in zip(way, (11.5, 11, 10.2, 9.4, 8.6, 8.0))]], .5, 6, 5200)
    S_ = list(sculpt.spline(way, 7)); sculpt.group = 'Neck'
    for i, p in enumerate(S_[:-2]):
        d = (S_[i+1]-p).normalized(); s_ = X; u_ = s_.cross(d).normalized(); u_ = -u_ if u_.dot(V((0, 1, .2))) < 0 else u_; R = 11.4-3.2*i/len(S_)
        line(finl if i % 2 else 'd8c8b0', [(*(p-u_*R*.98*cos(t)+s_*R*.98*sin(t)), 0 if abs(t) > .8 else 1.35, .8) for t in (-.85, -.6, -.3, 0, .3, .6, .85)], d, 9, 2)                         # belly plates
        if i % 2 == 0: spike(skd if i % 4 else fin, p+u_*R*.93, u_+d*-.35, 2.0, 6.0-1.5*i/len(S_), 9, bend=-d*1.5)
        for t in (1.2, 1.75, 2.3):                        # scales
            for s in sides: q = u_*-cos(t)+s_*s*sin(t); line((sk, skl, skd)[(i+int(t*3)) % 3], [(*(p+q*R*.96+d*1.6), 0), (*(p+q*R*1.02+d*.6), 2.0, .5), (*(p+q*R*1.06-d*1.4), 1.6, .45), (*(p+q*R*1.03-d*2.8), 0)], q.cross(d), 8, 2)
    face = clay('Head', sk, [(0, -6, 36, 9.0, 9.5, 8.0), [(0, -12, 35, 6.6), (0, -22, 31.5, 5.4), (0, -30, 28.5, 4.4)], (0, -32, 28.6, 4.6, 3.4, 3.4), ('s', 3.0, -31.5, 31.2, 1.7, 2.2, 1.5), ('s', [(3.0, -14, 41.4, 2.0), (6.4, -9, 42.8, 2.2), (8.6, -3, 41.6, 1.4)]), ('s', 6.8, -6, 33, 3.4, 5.5, 4.4)], .34, 6, 6500)
    sculpt.group = 'Jaw'; jw = clay('Jaw', skd, [[(0, -6, 28.6, 5.2), (0, -16, 25.4, 4.2), (0, -26, 23.0, 3.4)], (0, -27.5, 23.0, 3.4, 2.6, 1.9), ('s', 5.4, -5, 29.6, 2.6, 4.0, 3.0)], .34, 6, 2600)
    sculpt.group = 'Jaw'; line('7a1c24', [(0, -5, 31.0, 0), (0, -10, 29.6, 4.0, 1.0), (0, -20, 26.4, 3.2, .8), (0, -27, 24.6, 1.8, .6), (0, -29, 24.4, 0)], X, 18, 4); line('d8586a', [(0, -6, 31.4, 0), (0, -12, 30.0, 2.2, .9), (0, -20, 27.6, 1.9, .7), (0, -26, 26.4, 1.1, .5), (0, -29, 26.8, 0)], X, 14, 4)
    for s in sides:
        for i in range(8): u = i/7; spike('f4ecd8', V((s*(4.6-2.0*u), -11-18.5*u, 28.4-4.0*u)), V((s*.18, 0, 1)), .85-.25*u+(.4 if i == 6 else 0), 3.0+(1.8 if i == 6 else 0), 9)
    sculpt.group = 'Head'; line('6a1420', [(0, -6, 32.4, 0), (0, -11, 31.6, 4.6, .8), (0, -22, 28.0, 3.9, .7), (0, -31, 25.4, 3.0, .6), (0, -33, 25.2, 0)], X, 18, 4)
    for s in sides:
        for i in range(9): u = i/8; spike('f4ecd8', V((s*(5.2-2.2*u), -10.5-21.5*u, 31.2-5.4*u)), V((s*.15, -.05, -1)), .95-.25*u+(.45 if i == 7 else 0), 3.2+(2.0 if i in (3, 7) else 0), 9)
        egg('120c14', (s*2.6, -34.0, 31.0), (.85, 1.1, .8), n=12, r=8)
        line(horn, [(s*4.4, -1.0, 42.4, 0), (s*5.0, -.4, 44.0, 2.6), (s*7.6, 3.4, 51.0, 2.1), (s*9.6, 9.0, 56.4, 1.5), (s*9.2, 15.5, 58.4, .8), (s*8.0, 20.0, 57.6, 0)], Y, 18, 5)
        for q in (.2, .34, .48, .62): c_ = V((s*(5.0+5.0*q), -.4+8.4*q, 44.0+13.4*q)); ring(skd, c_, V((s*.35, .45, 1-q)), 2.55-1.6*q, .34, .24, 20, 7)
        line(horn, [(s*7.6, .5, 32.0, 0), (s*8.8, 1.0, 32.0, 1.5), (s*12.0, 4.4, 30.6, 1.0), (s*13.4, 9.0, 31.0, 0)], Y, 13, 4)
        sculpt.group = 'Fin%d' % s; root = V((s*8.4, 2.5, 36)); ribs = [root+V((s*9, 10, 11)), root+V((s*12, 13, 3.0)), root+V((s*11, 12, -6)), root+V((s*7, 8, -11))]; F_ = [[root.lerp(q, u)+V((s*1.4, 0, 0))*sin(pi*u) for u in (i/7 for i in range(8))] for q in ribs]
        for R_ in F_: line(finl, [(*R_[0], 0)]+[(*q, .85*(1-.7*i/7)) for i, q in enumerate(R_[1:-1])]+[(*R_[-1], 0)], Y, 9, 2)
        for a, b in zip(F_, F_[1:]):
            g_ = [[a[i].lerp(b[i], v)-(a[i].lerp(b[i], .5)-root)*.16*sin(pi*v)*(i/7) for v in (j/6 for j in range(7))] for i in range(8)]; patch(fin, g_, lambda x, y: .7+.3*x); patch(fin, [[q+V((0, .3, 0)) for q in w][::-1] for w in g_], lambda x, y: .6)
        sculpt.group = 'Head'
    for i in range(6): spike(skd, V((0, -20+4.6*i, 36.0+1.35*i)), V((0, .55, 1)), 1.3, 3.0+.5*i, 9)
    head_eyes(((4.4, 0, 38.0), .9, .1, 2.5), on=face, deep=.55, ball=eyec, iris='e87a1c', pupil='0c0608', lid=sk, rim=skd, slope=.50, open_=.26, under=-.6, size=(.62, .54, .20))
    ey = {s: (V(q[0]), q[1]) for s, q in fk.EYES.items()}; jp = V((0, -4, 31))
    B = [('N%d' % i, way[i], way[i+1], 'N%d' % (i-1) if i else None) for i in range(5)]+[('Head', way[5], V((0, -20, 34)), 'N4'), ('Jaw', jp, V((0, -20, 25)), 'Head')]+[('Lid'+n, ey[s][0], ey[s][0]+ey[s][1], 'Head') for n, s in SIDES.items()]+[('Fin'+n, V((s*8.4, 2.5, 36)), V((s*18, 14, 38)), 'Head') for n, s in SIDES.items()]
    def w(g, p):
        n = '.L' if p.x > 0 else '.R'
        if g.startswith('Lid'): return {'Lid'+n: 1}
        if g.startswith('Fin'): return {'Fin'+n: 1}
        if g == 'Jaw': return {'Jaw': 1}
        if g != 'Neck': return {'Head': 1}
        i = min(range(5), key=lambda q: ((way[q]+way[q+1])/2-p).length); u = along(p, way[i], way[i+1]); j = i+1 if u > .5 else i-1; k_ = min(.5, abs(u-.5)); a = 'N%d' % i; b = 'Head' if j == 5 else 'N%d' % max(0, j); return {a: 1-k_, b: k_} if a != b else {a: 1}
    c = Creature(name, F, B, w, {'Neck': .55, 'Head': .7})
    def mv(bend, head=(0, 0, 0), jaw=0., lid=0., fin_=0.):
        L = {'N%d' % i: turn3(b) for i, b in enumerate(bend)}; L['Head'] = turn3(head); L['Jaw'] = rx(jaw); L.update({'Fin'+n: rz(s*fin_) for n, s in SIDES.items()}); m = c.pose(L)
        for n, s in SIDES.items(): e, u = ey[s]; m['Lid'+n] = m['Head']@T(e)@M.Rotation(.8*lid, 4, u)@T(-e)
        return m
    def stand(f): a = tau*f/240; return mv([(.03*sin(a-.5*i), .02*sin(a+.4*i), .03*sin(a-.4*i)) for i in range(5)], (.04*sin(a), .02*sin(a), .06*sin(a+1)), .10+.06*sin(2*a), blink(f, (70, 180)), .08*sin(2*a))
    def bite(f): p = step(0, 28, f)*(1-step(36, 46, f)); q = step(36, 46, f)*(1-step(58, 96, f)); return mv([(-.02*p, 0, 0), (-.10*p+.06*q, 0, 0), (-.14*p+.10*q, 0, 0), (-.16*p+.12*q, 0, 0), (-.10*p+.08*q, 0, 0)], (.20*p-.18*q, 0, 0), .10+.62*step(14, 34, f)*(1-step(43, 48, f)), 0, .35*p)
    def breath(f): p = step(0, 26, f)*(1-step(34, 42, f)); q = step(34, 42, f)*(1-step(84, 110, f)); return mv([(-.06*p+.03*q, 0, .06*q*sin(f*.12)) for i in range(5)], (-.25*p+.12*q, 0, .10*q*sin(f*.12)), .08+.70*q+.02*sin(f*1.7)*q, 0, .30*q)
    ship(c, [('Stand', 240, stand), ('Breath', 110, breath), ('Hit', 34, lambda f: mv([(-.05*sin(pi*f/34), 0, .03*sin(f*.7)*sin(pi*f/34))]*5, (-.2*sin(pi*f/34), 0, 0), .4*sin(pi*f/34), sin(pi*f/34))), ('Attack', 96, bite)], size=(360, 340), width=104, centre=(0, 2, 44), marks=dict(hit_at=46/60, breath_from=42/60, breath_to=84/60), pictures=[('a', 'Stand', 0, -40, 8), ('b', 'Stand', 80, -80, 8), ('c', 'Breath', 60, -40, 8), ('d0', 'Attack', 30, -60, 8), ('d1', 'Attack', 46, -60, 8)])


if __name__ == '__main__':
    go('Fox_Mage', fox, 'a05aa8', 'c88ad0', '4e2a5c', 'c8743c', 'f0c49a', '9a9aa0')
    go('Hood_Mage_Green', hood, '2c5a30', '4a8450', '142c18', 'b5742a', 'b49ae0', '8a4a1c', 'ffd84a')
    go('Hood_Mage_Yellow', hood, 'e8a31c', 'ffce5c', '805208', '2a4ac8', 'c4a48a', '5a5c6a', '6ae0ff')
    go('Hood_Mage_Red', hood, 'c0182e', 'ec4c5e', '560a16', '6e8c20', 'e8909c', '5e6a1e', 'fff06a')
    go('Spinner_White', spinner, '888b93', 'b6b9c0', '3a3c44', '3f7048', 'd9845a', 'c4c8ce', 'c0502c')
    go('Spinner_Red', spinner, 'c43a58', 'f090a6', '561428', '4a2aa0', '9abc4a', 'd8dce0', '6aa42a')
    go('Worm_Green', worm, 'dca84a', 'f4cc74', '7a5a20', '3f8a48', 'a87c2e', '6a4a18', '1a1614')
    go('Worm_Red', worm, 'dca84a', 'f4cc74', '7a5a20', 'b8342a', 'a87c2e', '6a4a18', '1a1614')
    go('Worm_Blue', worm, 'dca84a', 'f4cc74', '7a5a20', '7a4ae0', 'a87c2e', '6a4a18', '1a1614')
    go('Ghost_Gray', ghost, '9a9aa4', 'd4d4dc', '56565f', 'ff5a3a')
    go('Ghost_Green', ghost, 'b49c74', 'e8d8b0', '664c2c', 'ff8a2a')
    go('Ghost_Blue', ghost, '94d0b4', 'd4ffe6', '3a6484', '4a8aff')
    go('Mimic_Black', mimic, '6a4420', 'a8702c', '2e1c0e', '4a4a50', '8a8a92', '2f5a38', '1c3a24')
    go('Mimic_Brown', mimic, '6a4420', 'a8702c', '2e1c0e', '4a4a50', '8a8a92', '7a5230', '4a2e18')
    go('Mimic_Blue', mimic, '6a4420', 'a8702c', '2e1c0e', '4a4a50', '8a8a92', '2a4a9a', '182a60')
    go('Mushroom_Green', mushroom, '6a9a48', '94c066', '35582a', 'f4cc6a', 'e8c878', 'f8e4ac', 'a87c38', 'e86a84', '4a8a40')
    go('Mushroom_Red', mushroom, 'd81c38', 'f4607a', '840c20', 'f4b46a', 'f0b092', 'ffd8c2', 'ac6044', '5a7ae0', 'c02034')
    go('Mushroom_Black', mushroom, '68686c', '98989e', '323238', 'c08c5c', 'b0a290', 'd2c6b4', '6a5e50', '5a7ae0', '5a5a5e')
    go('Spectre_Gray', spectre, '6a6a62', 'a8a89a', '26262a', 'ffd84a')
    go('Spectre_Orange', spectre, 'c07a34', 'f4c07a', '4a2a10', 'fff0a0')
    go('Spectre_Purple', spectre, 'a060b0', 'dca4e6', '3c1c48', '8affc0')
    go('Harpy_Orange', bird, 'dc8450', 'f4b488', '7a3c1c', '1a161c', 'd99a2a', '5a86d0', '2a62c8')
    go('Harpy_Red', bird, 'd8201c', 'fa6e58', '7a0c0c', '1a161c', 'd99a2a', '4a86e0', '3a9aff')
    go('Harpy_Black', bird, '44484e', '767c84', '202226', '121014', 'd98a2a', '2ac07a', '5ae0a0')
    go('Bone_Heap', heap, 'b4ac8c', 'dcd6b8', '6e6650', 'ff6a2a')
    go('Bone_Heap_Green', heap, '7f9c78', 'b0c8a4', '46583e', 'ffd84a')
    go('Bone_Heap_Violet', heap, '94689e', 'c49ccc', '50305a', '8affc0')
    go('Fire_Demon', fire, 'ffb638', 'ff7a1c', 'd8240e', '3a0a08')
    go('Gola', gola, '2a62c8', '5a9af0', '142c6a', '7a5ab8', 'b094dc', 'd8b8b0', 'ffe44a')
