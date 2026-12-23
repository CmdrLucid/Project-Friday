"""zak.py - ZAK (type 133), the Drakonian, after the two official drawings (user 2026-12-23: figuren_vorlagen/zak.png; the coloured one leads), what only the back shows and the poses from the sprites.
A proud winged warrior: bare green muscles, ochre throat and breast, head bowed with a frown, short snout with a zip of crooked teeth, crest of thorns from the forehead down the nape, wings half closed behind him like a cloak with a
great horn on each wrist; grey breast leather on ochre straps (crossed on the back), broad ochre belt, torn grey loincloth, bandaged wrists, cloth wound from below the knee over the instep, bare clawed toes, long smooth tail.
In his right hand (in EVERY frame of the sprite) the moon axe: round blade with a round bite, a bar across it as grip, a second bite in the edge.  Thrown it is entity 168 = Zak_Axe.glb (origin in the middle of the blade, flat in x / y).
Bones: the figure kit's + Tail1-3, Jaw, per side WingA (upper arm), WingB (forearm with the horn), WingF0-3 (fingers); Weapon shrinks away while the axe flies.
Clips: Stand, Walk, Open (spreads the wings), Fly (loop, frames 3/3 to 3/5 of the sprite), Attack (throws, catches), Hit.   blender -b -P zak.py -- [--preview]   STUDY=1 = standing pose only"""
import os
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent)]
from math import atan2
from monsters_base import *
from mathutils.kdtree import KDTree
import numpy as np
SK, SKL, SKD = '2c8247', '86b57e', '123f1f'
OC, OCL, OCD = 'cf9f48', 'dcc07c', '8a5c22'
LEA, LEAL, LEAD = 'b57f2e', 'd0a050', '5e3a14'
GRY, GRYL, GRYD = '75736a', '8d8a7e', '45443e'
CLO, CLOD = 'bbbcb3', '74766f'
WRA, WRAL, WRAD = 'd2b068', 'e6d09a', '94702f'
BAN, BAND = 'b4b3a9', '86857c'
HORN, HORND = 'c9cbc6', '8b8d88'
STEEL, EDGE, IRON = 'a4a8a7', 'e2e6e5', '5a5f5e'
mir = lambda p, s: V((s*p.x, p.y, p.z))

# ---- wings: built spread, folded by the bones ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
ROOT, ELB, WRI = V((3.1, 3.2, 25.2)), V((6.4, 4.7, 27.3)), V((10.4, 4.9, 34.2))
OUT = [V(q).normalized()*L for q, L in (((.93, .10, -.32), 22.5), ((.72, .14, -.68), 19.5), ((.42, .16, -.90), 17.0), ((.04, .14, -.99), 14.5))]
TIPS = [WRI+q for q in OUT]
LOW = V((2.3, 3.7, 19.6))
FOLD = dict(A=V((3.2, 1.7, 2.1)), B=V((2.5, -.3, 7.5)), F=[V((.15, .10, -.98)), V((.0, .15, -.99)), V((-.17, .14, -.97)), V((-.36, .06, -.93))])
turn_to = lambda old, new: frame(V(new), Y)@frame(V(old), Y).transposed()          # the wing keeps its flat side: no twisted skin


def wing(s, known):
    """arm, horn, four fingers, membranes in two layers (green outside, ochre inside); every point is entered in `known` with its weights"""
    n = '.L' if s > 0 else '.R'; mm = lambda p: mir(V(p), s); mesh = sculpt.mesh; sculpt.group = 'Wing%d' % s
    def note(a, w):
        for i in range(a, len(mesh.coords)): known.append((V(mesh.coords[i]), w(V(mesh.coords[i])) if callable(w) else w))
    def ab(p): q = step(-.12, .14, along(p, mm(ELB), mm(WRI))); return {'WingA'+n: 1-q, 'WingB'+n: q}
    a = len(mesh.coords)
    with Skin(.18, 5, 1300):
        limb(SK, [(*mm(ROOT-V((1.2, .8, .7))), 1.70), (*mm(ROOT), 1.75), (*mm(ROOT.lerp(ELB, .5)), 1.55), (*mm(ELB), 1.28)], 16, 4, Y)
        limb(SK, [(*mm(ELB), 1.28), (*mm(ELB.lerp(WRI, .3)), 1.26), (*mm(ELB.lerp(WRI, .65)), 1.0), (*mm(WRI-(WRI-ELB)*.05), 1.05)], 16, 4, Y); egg(SK, mm(WRI), (1.32, 1.28, 1.25), n=16, r=10)
        for i in range(3): p = ELB.lerp(WRI, .45); line(SK, [(*mm(p+V((.5, -.2+.5*i, 0))), 0), (*mm(p.lerp(WRI, .4)+V((.75, -.25+.5*i, 0))), .34), (*mm(WRI+V((.75, -.3+.5*i, -.3))), .40), (*mm(WRI+V((.8, -.3+.5*i, .1))), 0)], Y, 9, 3)          # tendons
    note(a, ab); a = len(mesh.coords); R = turn_to(FOLD['B'], WRI-ELB); at = lambda *q: mm(WRI+R@V(q)); up = mm(R@Z)
    line(HORN, [(*at(0, 0, .3), 0), (*at(0, 0, .6), 1.14), (*at(.05, 0, 1.3), 1.10), (*at(.40, .1, 2.6), .90), (*at(1.1, .3, 3.8), .60), (*at(2.1, .5, 4.7), .29), (*at(3.2, .8, 5.2), 0)], Y, 16, 4)
    ring(SKL, at(0, 0, .75), up, 1.22, .34, .26, 22, 8); ring(SK, at(0, 0, .05), up, 1.34, .30, .24, 22, 8); ring(HORND, at(.05, 0, 1.32), up, 1.12, .10, .12, 22, 6); note(a, {'WingB'+n: 1})
    bow = lambda i, u: WRI.lerp(TIPS[i], u)+V((.10, .06, .20-.05*i))*(TIPS[i]-WRI).length*.36*sin(pi*u)*(1 if i < 3 else .4)
    for i, r in enumerate((.80, .66, .60, .56)):
        a = len(mesh.coords); line(SK, [(*mm(bow(i, 0)), r)]+[(*mm(bow(i, u)), r*(1.06 if u == .3 else 1-.60*u)) for u in (.12, .3, .5, .7, .88)]+[(*mm(bow(i, 1)+OUT[i].normalized()*1.3), 0)], Y, 10, 3); note(a, {'WingF%d%s' % (i, n): 1})
    def sheet(at, w, nu, nv):
        for lift, c, shade in ((.24, SK, .74), (-.24, OC, .74)):
            g = []
            for i in range(nu+1):
                g.append([])
                for j in range(nv+1):
                    u, v = i/nu, j/nv; p = at(u, v); dark = shade+(.10*u if lift > 0 else .20*u)-.10*(1-sin(pi*v)) if v not in (0, 1) else shade-.10+.1*u; g[-1].append(sculpt.vertex(mm(p)+Y*lift, c, dark)); known.append((mm(p)+Y*lift, w(u, v)))
            f = mesh.faces; turn = (s > 0) == (lift > 0)
            for i in range(nu):
                for j in range(nv): q = (g[i][j], g[i+1][j], g[i+1][j+1], g[i][j+1]); f.append(q if turn else q[::-1])
    for i in range(3):
        def at_(u, v, i=i): uu = u*(1-.20*sin(pi*v)**.8); return bow(i, uu).lerp(bow(i+1, uu), v)+Y*.95*sin(pi*v)*u
        sheet(at_, lambda u, v, i=i: {'WingF%d%s' % (i, n): 1-v, 'WingF%d%s' % (i+1, n): v}, 14, 8)
    way = [WRI, ELB, ROOT, LOW]; L = [0]
    for p, q in zip(way, way[1:]): L.append(L[-1]+(q-p).length)
    def body_(u):
        d = u*L[-1]
        for i in range(3):
            if d <= L[i+1]+1e-6: k = (d-L[i])/(L[i+1]-L[i]); return way[i].lerp(way[i+1], k), i, k
    def at_(u, v): p, i, k = body_(u); return p.lerp(bow(3, u*(1-.22*sin(pi*v))), v)+Y*.7*sin(pi*v)*u
    def w(u, v): p, i, k = body_(u); b = [{'WingB'+n: 1}, {'WingA'+n: 1}, {'Chest': k, 'WingA'+n: 1-k}][i]; o = {q: x*(1-v) for q, x in b.items()}; o['WingF3'+n] = v; return o
    sheet(at_, w, 16, 8)


# ---- the moon axe ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def axe(gr, d, kn):
    """round blade (middle 2.6 before the grip) with a round bite whose horns reach round the fist; d = bar of the grip, kn = where the knuckles point"""
    w = d.cross(kn).normalized(); at = lambda q, a=0, b=0.: gr+d*q+kn*a+w*b; f = sculpt.mesh.faces
    CO, R_, CB, rb = 2.6, 6.8, -.6, 4.3; hq = 3.31; th = atan2(hq, -3.34-CB); nt, nr = radians(56), 2.35; NA, NQ = CO+R_*1.02*cos(nt), R_*1.02*sin(nt)
    def far(t):
        c, s_ = cos(t), sin(t); b = CB-CO; r = -b*c+sqrt(max(0, (b*c)**2-b*b+R_*R_)); x, y = CB-NA, -NQ; h = x*c+y*s_; q = h*h-(x*x+y*y-nr*nr)
        if q > 0 and -h-sqrt(q) < r and -h > 0: r = min(r, -h-sqrt(q))
        for t0, k in ((-.55, .34), (-1.25, .26), (.12, .22), (1.85, .24)): r -= k*max(0, 1-abs(t-t0)/.035)             # notches of old fights
        return r
    T_ = sorted({round(-th+2*th*i/72, 5) for i in range(49)}|{round(t0+e, 5) for t0 in (-.55, -1.25, .12, 1.85) for e in (-.036, 0, .036)}|{round(t, 5) for t in np.linspace(.52, 1.32, 34)}); P = lambda t, r: (r*sin(t), CB+r*cos(t))
    cols = []
    for t in T_:
        r1 = max(rb+.02, far(t)); k = r1-rb; e = min(1.25, k*.45); thick = min(.46, .10+k*.16); cols.append([(P(t, rb), thick), (P(t, rb+k*.30), thick), (P(t, r1-e), thick*.92), (P(t, r1-e), thick*.92), (P(t, r1), .0)])
    sculpt.group = 'Metal_Blade'
    for sg in (1, -1):
        V_ = [[sculpt.vertex(at(q, a, sg*b), (STEEL, STEEL, STEEL, EDGE, EDGE)[i], (.84, .93, 1, .96, 1)[i]) for i, ((q, a), b) in enumerate(c)] for c in cols]
        for x, y in zip(V_, V_[1:]):
            for i in (0, 1, 3): q = (x[i], x[i+1], y[i+1], y[i]); f.append(q if sg > 0 else q[::-1])
    sculpt.group = 'Metal_Rim'; rim = [P(-th*.97+2*th*.97*i/44, rb-.02) for i in range(45)]; line(IRON, [(*at(*rim[0]), 0)]+[(*at(*q), .22, .62) for q in rim[1:-1]]+[(*at(*rim[-1]), 0)], w, 8, 1)
    for t in (-.42, .42): turned(IRON, at(*P(t, rb+1.3)), w, [(-.75, 0), (-.72, .34), (-.55, .48), (.55, .48), (.72, .34), (.75, 0)], 14)          # two rivets (sprite)
    sculpt.group = 'Grip'; b = sqrt(rb*rb-CB*CB); limb(LEAD, [(*at(-b-.2), .36), (*at(0), .40), (*at(b+.2), .36)], 12, 3, w)
    for i in range(13): q = -3.1+6.2*i/12; ring(LEA if i % 2 else LEAL, at(q), d+kn*.22, .43, .24, .12, 14, 6)
    sculpt.group = 'Metal_Cap'
    for q in (-b+.35, b-.35): turned('c79a3c', at(q), d, [(-.62, 0), (-.60, .56), (-.40, .72), (.40, .72), (.60, .56), (.62, 0)], 16)


# ---- the figure --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def strap(c, P, N, w, h, close=False, gain=1.):
    """flat band with round edges through the points P (N = outwards)"""
    rows = []; m = len(P)
    for i, (p, n) in enumerate(zip(P, N)):
        d = (P[(i+1) % m]-P[i-1]) if close else (P[min(i+1, m-1)]-P[max(i-1, 0)]); n = V(n).normalized(); u = d.cross(n).normalized(); n = u.cross(d).normalized(); w_ = w(i/(m-1)) if callable(w) else w
        rows.append([sculpt.vertex(V(p)+u*w_*a+n*h*b, c, gain*g) for a, b, g in ((-1, -.4, .7), (-1, .45, .86), (-.82, .95, .95), (0, 1.05, 1), (.82, .95, .95), (1, .45, .86), (1, -.4, .7))])
    sculpt.mesh.surface(rows+(rows[:1] if close else []))


def zak(name):
    start(hip=(2.75, .9, 15.2), knee=(3.8, -.7, 9.2), ankle=(4.2, 1.2, 3.1), shoulder=(6.9, .2, 25.3), elbow=(9.3, 1.4, 19.0), wrist=(9.5, -1.7, 13.4), neck=(0, -.6, 27.4), waist=(0, .6, 18.0), hips=(0, .9, 15.4)); info['sole'] = 1.1; rnd = random.Random(133)
    k = clay('Body', SK, [(0, .9, 15.2, 3.7, 3.2, 2.7), (0, .5, 18.2, 3.55, 2.9, 3.0), (0, .1, 22.3, 5.2, 3.8, 3.8), (0, 1.2, 24.4, 5.5, 3.1, 2.9, (.25, 0, 0)), ('s', 2.45, -2.55, 23.5, 2.75, 1.65, 1.95, (.18, 0, .20)), ('s', [(4.9, .9, 23.9, 2.0), (4.0, 1.0, 21.5, 1.60), (2.7, .9, 18.4, 1.2)]),
                          ('s', [(.9, .5, 27.7, 1.9), (3.4, .5, 26.6, 1.95), (6.2, .2, 25.7, 2.0)]), ('s', 2.9, 2.9, 23.6, 2.2, 1.35, 2.6, (.2, 0, .15)), ('s', 1.10, -2.75, 20.3, 1.15, .60, .72), ('s', 1.05, -2.10, 19.0, 1.10, .60, .70), [(0, .7, 25.6, 3.0), (0, -.2, 27.6, 2.65), (0, -1.5, 29.4, 2.45)]], .19, 7, 6000)
    ray = lambda o, d, l=0.: (lambda h: h+V(d).normalized()*l if h else V(o))(k.tree.ray_cast(V(o)+V(d).normalized()*30, -V(d).normalized())[0])          # skin of the trunk seen from outside, in direction d from o
    round_ = lambda t, z, l=0.: ray((0, .3, z), (sin(t), -cos(t), 0), l)
    # breast leather: deep round neck, drawn into straps at the shoulders, narrow band under the arms; bridges the hollow between the muscles
    sculpt.group = 'Harness'; lerp_ = lambda Q, t: next(a[1]+(b[1]-a[1])*(lambda q: q*q*(3-2*q))((t-a[0])/(b[0]-a[0])) for a, b in zip(Q, Q[1:]) if t <= b[0]+1e-9)
    top = lambda t: lerp_([(0, 22.75), (.42, 23.7), (.80, 25.7), (1.05, 25.5), (1.32, 23.4), (1.75, 22.5), (2.2, 22.3)], abs(t)); low = lambda t: lerp_([(0, 19.45), (.5, 19.75), (1.1, 20.6), (1.7, 21.25), (2.2, 21.25)], abs(t))
    nt, nz = 36, 7; G = [[round_(-2.2+4.4*j/nt, low(-2.2+4.4*j/nt)+(top(-2.2+4.4*j/nt)-low(-2.2+4.4*j/nt))*i/nz, .40) for j in range(nt+1)] for i in range(nz+1)]
    for _ in range(4): G = [[G[i][j] if j in (0, nt) else (G[i][j]*2+(G[max(i-1, 0)][j]+G[min(i+1, nz)][j]+G[i][j-1]+G[i][j+1])*.5)/4 for j in range(nt+1)] for i in range(nz+1)]
    def off(p, d=.30): q, n, _, _ = k.tree.find_nearest(p); h = (p-q).dot(n); return p+n*max(0, d-h)          # never closer to the skin than d
    G = [[off(p) for p in r_] for r_ in G]
    for i in (0, nz):
        for _ in range(4): G[i] = [G[i][0]]+[(G[i][j-1]+G[i][j]*2+G[i][j+1])/4 for j in range(1, nt)]+[G[i][-1]]          # calm edge
        G[i] = [off(p, .28) for p in G[i]]
    patch(GRY, G, lambda a, b: .84+.14*sin(pi*a)); mid = [q for q in G[0]]
    out_ = lambda j: V((sin(-2.2+4.4*j/nt), -cos(-2.2+4.4*j/nt), 0))
    for i in (0, nz): line(GRYL, [(*G[i][0], 0)]+[(*(G[i][j]+out_(j)*.03), .17, .15) for j in range(1, nt)]+[(*G[i][-1], 0)], Z, 8, 1)          # rolled edge
    for i, js in ((1, range(4, nt-3, 4)), (nz-1, range(8, nt-7, 5))):
        for j in js: egg(IRON, G[i][j]+out_(j)*.12, (.20, .20, .20), n=8, r=6)
    for s in sides:                                       # straps over the shoulders, crossed on the back, down to the belt
        Q = []
        for i in range(10): a = .16+1.69*i/9; Q.append(((s*(3.55-.45*step(.7, 1.8, a)), .0, 24.0), (s*.10, -cos(a), sin(a))))          # sewn on the leather in front, straight over the shoulder
        for x, z in ((2.0, 26.4), (1.1, 25.0), (0, 23.3), (-1.2, 21.7), (-2.3, 20.2), (-2.9, 19.2)): Q.append(((s*x, 0, z), (s*x*.05, 1, .10 if z > 25 else 0)))
        P = [off(ray(o, d, .10), (.60, .60, .58, .42, .24)[i] if i < 5 else .12+.16*(i > 10 and s > 0)) for i, (o, d) in enumerate(Q)]; N = [V(d) for o, d in Q]; P = [V(q) for q in sculpt.spline(P, 3)]; N = [V(q) for q in sculpt.spline(N, 3)]; strap(LEA, P, N, .78, .22)
        sculpt.group = 'Metal_Buckle'; q = 11; n = N[q].normalized(); c = P[q]+n*.26; u = (P[q+1]-P[q-1]).cross(n).normalized(); v = n.cross(u)
        line('d8a63e', [(*(c+u*a+v*b), .16, .14) for a, b in ((-1.0, 0), (-1.0, .62), (0, .70), (1.0, .62), (1.0, 0), (1.0, -.62), (0, -.70), (-1.0, -.62), (-1.0, 0), (-1.0, .62))], n, 8, 2); line('d8a63e', [(*(c-v*.72), .11), (*(c+n*.12), .12), (*(c+v*.80), .09)], u, 7, 2); sculpt.group = 'Harness'
        for a in (-.42, .42): egg(IRON, P[2]+(P[3]-P[1]).cross(N[2]).normalized()*a+N[2].normalized()*.24, (.19, .19, .19), n=8, r=6)          # two rivets
    b_ = [round_(2.1+(2*pi-4.2)*j/14, 21.7, .16) for j in range(15)]; strap(LEA, b_, [V((sin(2.1+(2*pi-4.2)*j/14), -cos(2.1+(2*pi-4.2)*j/14), 0)) for j in range(15)], .55, .20)
    # belt: one broad piece of leather, rolled above and below
    sculpt.group = 'Belt'; el = lambda t, z, a, tilt=.55: V((a*4.0*sin(t), .55-a*3.55*cos(t), z-tilt*cos(t)+.12*sin(2*t))); prof = [(-1.55, .94), (-1.60, 1.05), (-1.32, 1.11), (-1.05, 1.075), (0, 1.10), (.90, 1.06), (1.15, 1.09), (1.38, 1.03), (1.32, .92)]
    def girth(p): c = V((0, .55, p.z)); d = V((p.x, p.y-.55, 0)); h = k.tree.ray_cast(c+d.normalized()*20, -d.normalized())[0]; return p if h is None else c+d.normalized()*max(d.length, (h-c).length+.24)          # never inside the waist
    sculpt.mesh.surface([[sculpt.vertex(girth(el(t, 18.05+z, a)), LEA, g) for t in (tau*j/48 for j in range(48))] for (z, a), g in zip(prof, (.55, .78, .96, .84, 1, .86, 1, .82, .55))])
    # loincloth: two layers of torn grey cloth
    def cloth(c, cd, z0, hem, seed, grow, deep):
        rr = random.Random(seed); cuts = [0]
        while cuts[-1] < tau-.30: cuts.append(cuts[-1]+rr.uniform(.16, .34))
        cuts[-1] = tau; tip = [rr.uniform(.35, 1)*deep for _ in cuts]; lean = [rr.uniform(.35, .65) for _ in cuts]; n = 108; sculpt.group = 'Kilt'; rows = []
        def end(t):
            i = max(j for j, q in enumerate(cuts) if q <= t+1e-9); i = min(i, len(cuts)-2); u = (t-cuts[i])/(cuts[i+1]-cuts[i]); q = u/lean[i] if u < lean[i] else (1-u)/(1-lean[i]); return hem+1.5*step(.45, 0, abs(t-pi))-tip[i]*max(0, q)**1.15
        for v in (0, .12, .3, .5, .68, .84, 1):
            row = []
            for j in range(n):
                t = tau*j/n; z = z0+(end(t)-z0)*v-.4*cos(t)*(1-v); f = .10+.62*step(0, .5, v)+.5*v; a = 4.05+grow+2.25*v**.42; b = 3.50+grow+1.85*v**.5; fold = 1+.035*v*sin(9*t+seed)+.02*v*sin(17*t+2*seed); row.append(V((a*fold*sin(t), .65-b*fold*cos(t), z)))
            rows.append(row)
        g = lambda i, j: (.96-.05*i)*(1+.05*sin(9*tau*j/n+seed)); O = [[sculpt.vertex(p, c, g(i, j)) for j, p in enumerate(r_)] for i, r_ in enumerate(rows)]; I_ = [[sculpt.vertex(V((p.x*.955, .65+(p.y-.65)*.955, p.z+.05)), cd, .7) for p in r_] for r_ in rows[::-1]]; sculpt.mesh.surface(O+I_)
    cloth(CLO, CLOD, 17.2, 12.7, 3, .28, 2.9); cloth(CLOD, GRYD, 16.8, 12.0, 8, -.05, 2.2)
    # legs with the muscles over the knee, wound cloth from below the knee over the instep, four toes
    info['foot'] = True; info['shanks'] = {}
    for s in sides:
        H, K, A = [m_(J[q], s) for q in ('hip', 'knee', 'ankle')]; u, d = K-H, A-K; sculpt.group = 'Leg%d' % s
        with Skin(.17, 5, 2000) as shank:
            limb(SK, [(*H, 2.45), (*(H+u*.4), 2.55), (*(H+u*.78), 2.15), (*K, 1.85)], 18); limb(SK, [(*K, 1.85), (*(K+d*.3), 1.95), (*(K+d*.75), 1.45), (*A, 1.25)], 18)
            egg(SK, K+V((-s*1.05, -.65, 1.75)), (1.15, 1.15, 1.75), (0, s*.15, 0), 16, 10); egg(SK, K+V((s*1.15, -.55, 2.4)), (1.15, 1.2, 2.1), (0, -s*.12, 0), 16, 10); egg(SK, K+V((0, -1.25, 2.9)), (1.25, 1.0, 2.2), n=16, r=10); egg(SK, K+V((0, -1.25, .05)), (1.10, .85, 1.05), n=16, r=10); egg(SK, K+d*.32+Y*1.1, (1.5, 1.3, 1.8), n=16, r=10)
        info['shanks'][s] = shank; spread = M.Rotation(s*.26, 3, 'Z'); at = lambda x, y, z: V((A.x, A.y, 0))+spread@V((x, y, z)); sculpt.group = 'Foot%d' % s; n0 = len(sculpt.mesh.coords)
        with Skin(.14, 5, 1900):
            limb(SK, [(*(A+Z*.4), 1.3), (*at(0, 0, 1.9), 1.5)], 16); limb(SK, [(*at(0, 1.6, 1.15), 1.25), (*at(0, -.6, 1.5), 1.7), (*at(0, -2.4, 1.35), 1.85)], 18)
            toes = ((-2.05, -5.1, .70), (-.70, -6.2, .78), (.74, -6.1, .78), (2.05, -5.0, .70))
            for x, y, r_ in toes: limb(SK, [(*at(x*.72, -2.3, 1.30), .86), (*at(x*1.0, y*.74, 1.66), r_*.98), (*at(x*1.08, y, .92), r_*.86)], 14, 4)
        for x, y, r_ in toes: p = at(x*1.08, y-.30, 1.02); q = spread@V((x*.06, -1, -.42)); spike(HORN, p, q, .54, 1.95, 11, bend=V((0, 0, -.12)))
        spike(HORND, at(0, 2.65, 1.1), spread@V((0, 1, -.25)), .55, 1.0, 9)
        for i in range(n0, len(sculpt.mesh.coords)): q = V(sculpt.mesh.coords[i]); sculpt.mesh.coords[i] = V((q.x, q.y, max(q.z, .30)))
        # the cloth: one loose tube with folds, bands wound over it, torn at both ends
        way = [K+d*.22, K+d*.45, K+d*.70, A+Z*.3, at(0, -.9, 2.0), at(0, -2.2, 1.55), at(0, -3.3, 1.35)]; rad = [2.42, 2.28, 1.98, 1.85, 2.0, 2.12, 2.10]; S_ = list(sculpt.spline([(*p, r_) for p, r_ in zip(way, rad)], 5)); S_ = [(V(q[:3]), q[3]) if len(q) > 3 else None for q in [tuple(z_) for z_ in S_]] if len(S_[0]) > 3 else None
        P_ = [V(q) for q in sculpt.spline(way, 5)]; R_ = [q[0] for q in sculpt.spline([(r_, 0, 0) for r_ in rad], 5)]; m = len(P_); cut = next(i for i, p in enumerate(P_) if p.z < A.z+1.0); rows = []; up_ = [K-A]*0
        def round__(i, a, lift=0., flat=None):
            d_ = (P_[min(i+1, m-1)]-P_[max(i-1, 0)]).normalized(); u_ = spread@X; v_ = d_.cross(u_).normalized(); u_ = v_.cross(d_); foot_ = step(cut, m-4, i); r_ = R_[i]+lift; return P_[i]+u_*cos(a)*r_*(1+.05*foot_)+v_*sin(a)*r_*(1-.24*foot_)
        fold = lambda i, a: .11*sin(2.1*i+1.2*sin(a+.5*s)+.6*cos(2*a+i))+.06*sin(3.7*i+2.0*a)
        n_ = 20; grid = [[round__(i, tau*j/n_, fold(i, tau*j/n_)) for j in range(n_)] for i in range(m)]
        for i in range(m):
            for j in range(n_): grid[i][j].z = max(grid[i][j].z, .16)
        def put(i, rows_, c, gains):                       # one seam between shin and foot: both use the same row of points
            sculpt.mesh.surface([[sculpt.vertex(p, c, g*(1+.35*fold(i+q, tau*j/n_))) for j, p in enumerate(r_)] for q, (r_, g) in enumerate(zip(rows_, gains))])
        lip = [[round__(0, tau*j/n_, x+.10*sin(3*tau*j/n_+s))+(K-A).normalized()*(z+.16*sin(2*tau*j/n_+1)) for j in range(n_)] for x, z in ((-.55, -.5), (-.30, .35), (.12, .75), (.42, .55), (.50, .05), (.30, -.42))]
        sculpt.group = 'Shin_%d' % s; put(0, lip, WRAL, (.45, .7, 1, 1, .92, .7)); put(0, grid[:cut+1], WRA, [.92]*(cut+1)); sculpt.group = 'Foot%d' % s
        torn = [[round__(m-1, tau*j/n_, x)+(spread@V((0, -1, 0)))*(z+(.55*abs(sin(3.5*tau*j/n_+s)) if z else 0)) for j in range(n_)] for x, z in ((.14, .001), (-.10, .25))]
        for r_ in torn:
            for p in r_: p.z = max(p.z, .16)
        put(cut, grid[cut:]+torn, WRA, [.92]*(m-cut)+[1, .55])
        for q in range(7):                                 # bands wound round it, each a little aslant
            i = 3+q*4; i = min(i, m-3); c, dd = P_[i], (P_[i+1]-P_[i-1]).normalized(); tilt = spread@V((.30*(-1)**q*s, .0, .12*sin(3*q))); sculpt.group = 'Shin_%d' % s if i <= cut-1 else 'Foot%d' % s; e = (dd+tilt).normalized(); u_ = spread@X; v_ = e.cross(u_).normalized(); u_ = v_.cross(e); foot_ = step(cut, m-4, i); pts = []
            for j in range(-1, n_+2): a = tau*j/n_; r_ = R_[i]+.13+.05*sin(2*a+q); p = c+u_*cos(a)*r_*(1+.05*foot_)+v_*sin(a)*r_*(1-.24*foot_); p.z = max(p.z, .30); pts.append((*p, .60+.10*sin(a+q), .17))
            line((WRAL, WRA, blend(WRA, WRAD, .35))[q % 3], pts, e, 7, 1)
        a, e, w = arm_path(s); f = (w-e).normalized(); sculpt.group = 'Fore_%d' % s
        for i in range(6): q = i/5; ring((BAN, blend(BAN, BAND, .55), blend(BAN, 'ffffff', .25))[i % 3], (w-f*.35).lerp(w-f*3.5, q), f+V((rnd.uniform(-.22, .22), rnd.uniform(-.22, .22), 0)), 1.40+.36*q, .42*rnd.uniform(.9, 1.2), .24, 24, 8)
    arms(SK, (2.55, 2.15, 1.65, 1.85, 1.22), 'fist', 1.05, .40, HORN, .98, 2300, left='claw', nail_r=.43)
    # head: high skull, V of brows drawn down to the bridge of the nose with a knob at its lower end, eyes like slits, straight narrow snout, jaw muscles
    face = clay('Head', SK, [(0, -2.5, 31.5, 2.45, 2.85, 2.85, (.20, 0, 0)), (0, -.7, 30.3, 2.3, 2.4, 2.7), [(0, -4.0, 30.6, 2.0), (0, -5.7, 29.6, 1.60), (0, -7.1, 28.8, 1.32), (0, -8.0, 28.3, 1.16)], (0, -8.45, 28.05, 1.10, .70, .84), ('s', .60, -8.25, 28.95, .46, .62, .40), [(0, -4.7, 31.9, .85), (0, -6.2, 30.7, .62), (0, -7.6, 29.6, .42)],
                             ('s', [(.58, -6.10, 30.85, .46), (1.28, -5.45, 31.20, .66), (1.98, -4.35, 31.70, .68), (2.10, -3.0, 32.0, .50), (1.75, -1.6, 32.0, .40)]), ('s', .74, -6.30, 30.85, .38, .46, .36), ('s', 1.60, -4.5, 29.45, .95, 1.5, .80, (.35, 0, .25)), ('s', 1.42, -2.5, 29.0, 1.12, 2.3, 2.1, (.35, 0, 0))], .13, 4, 5600)
    jaw = clay('Jaw', SK, [[(0, -2.2, 27.35, 1.95), (0, -4.6, 26.85, 1.45), (0, -6.2, 26.80, 1.14), (0, -7.4, 26.72, .92)], (0, -7.95, 26.67, .78, .62, .60)], .13, 4, 1700)
    lip = lambda y: float(np.interp(y, [-9.2, -8.4, -7.0, -5.6, -4.7, -3.9], [27.18, 27.26, 27.60, 27.92, 27.95, 27.60]))                    # line between the lips: its corner turns DOWN
    flank = lambda s, y, z, l=0.: (lambda hs: max((h for h in hs if h), key=lambda h: h.x*s, default=V((s*.8, y, z))))([q.tree.ray_cast(V((s*20, y, z)), V((-s, 0, 0)))[0] for q in (face, jaw)])+V((s*l, 0, 0))
    sculpt.group = 'Head'
    for s in sides:
        q = [flank(s, y, lip(y), .02) for y in (-8.75, -8.2, -7.4, -6.6, -5.7, -4.8, -4.1)]; line('1a0e0c', [(*q[0], 0)]+[(*p, .13) for p in q[1:-1]]+[(*q[-1], 0)], Z, 6, 2)
        for i, (y, L) in enumerate(((-8.45, .50), (-7.95, .34), (-7.45, .56), (-6.85, .34), (-6.3, .48), (-5.7, .32), (-5.2, .38))): spike('dcdccb', flank(s, y, lip(y)+.10, -.05), V((s*.22, -.12+.30*(i % 2), -1)), .17, L, 6)
        egg('0e1a10', V((s*.62, -8.84, 28.78)), (.21, .18, .15), (.4, 0, s*.6), 8, 5)
        for a, b, c in (((1.30, -6.4, 29.75), (1.4, -5.7, 29.95), (1.5, -5.1, 30.05)), ((1.2, -7.1, 29.25), (1.3, -6.4, 29.40), (1.4, -5.7, 29.45)), ((1.1, -7.6, 28.7), (1.2, -7.0, 28.8), (1.3, -6.4, 28.85))): q = [flank(s, p[1], p[2], .0) for p in (a, b, c)]; line(SKD, [(*q[0], 0), (*q[1], .07), (*q[2], 0)], Z, 6, 2)          # folds of the drawn up nose
    for x in (-.36, .36): spike('dcdccb', face.front(x, 27.45, -.05), V((x*.3, -.35, -1)), .16, .42, 6)
    sculpt.group = 'Jaw'
    for s in sides:
        for i, (y, L) in enumerate(((-8.15, .42), (-7.7, .52), (-7.15, .36), (-6.6, .46), (-6.0, .34))): h = jaw.tree.ray_cast(V((s*20, y, lip(y)-.36)), V((-s, 0, 0)))[0]; spike('d0d0be', (h or V((s*.7, y, lip(y)-.4)))+V((s*.03, 0, 0)), V((s*.26, .20*(-1)**i, 1)), .16, L, 6)
    line('4a1418', [(0, -4.2, 27.4, 0), (0, -6.0, 27.35, .95, .22), (0, -7.6, 27.2, .72, .18), (0, -8.2, 27.1, 0)], X, 10, 2)
    for s in sides:                                       # eyes lie IN the skull (centre along the normal of the skin), slits under the brow
        h, nn = face.hit((s*1.50, -70, 30.30), Y); q = .74; sculpt.group = 'Eye%d' % s
        eye(h-nn*q*.80, (nn*.55+V((s*.22, -1, -.10))*.45), q, s, 'e6eab8', 'dca92a', '0c100a', SK, '0c1c10', slope=.42, open_=.10, under=-.40, size=(.56, .50, .20), drop=.12, lid_group='Lid%d' % s)
    # crest of thorns: forehead, crown, nape
    path = [V(q) for q in sculpt.spline([(0, -4.9, 31.3), (0, -3.4, 31.5), (0, -1.8, 31.1), (0, -.5, 29.9), (0, .0, 28.2), (0, .5, 26.6), (0, 1.2, 25.0)], 12)]; m = 17; sculpt.group = 'Head'
    for row, (ang, n, size) in enumerate(((0, m, 1.), (.34, m-6, .74), (-.34, m-6, .74), (.70, 8, .60), (-.70, 8, .60))):
        for i in range(n):
            u = (i+(.5 if row else 0)+rnd.uniform(-.12, .12))/m; u = max(0, min(.97, u)); q = u*(len(path)-2); j = int(q); c = path[j].lerp(path[j+1], q-j); tg = (path[j+1]-path[j]).normalized(); up = X.cross(tg); up = up if up.dot(V((0, .4, 1))) > 0 else -up
            nn = up*cos(ang)+X*sin(ang); best = max((h for h in (t_.ray_cast(c+nn*12, -nn)[0] for t_ in (face.tree, k.tree)) if h), key=lambda h: (h-c).dot(nn), default=None)
            if best is None: continue
            L = size*(1.45+.50*sin(pi*min(1, u*2.2))-.55*step(.55, 1, u))*rnd.uniform(.85, 1.15); dd = (nn+tg*(.66-.22*step(.45, .8, u))+X*rnd.uniform(-.10, .10)).normalized(); wd = .54*size**.5*(1-.22*step(.5, .9, u)); sculpt.group = 'Head' if best.z > 28.2 else 'Mane'
            line((SKD, blend(SKD, SK, .45), blend(SKD, SKL, .25))[(i+row) % 3], [(*(best-dd*.55), 0), (*(best-dd*.4), wd, .24), (*(best+dd*L*.25), wd*.92, .22), (*(best+dd*L*.6+tg*.10), wd*.50, .13), (*(best+dd*L+tg*.28), 0)], tg, 6, 1)
    # tail: smooth, to his left, its end comes round again (drawing)
    tp = [(0, 2.4, 14.4, 2.35), (.3, 4.9, 10.8, 2.10), (1.5, 7.8, 6.7, 1.80), (3.9, 10.3, 3.5, 1.50), (7.2, 11.4, 1.85, 1.18), (10.3, 10.6, 1.30, .86), (12.3, 8.2, 1.0, .54), (12.7, 5.6, .85, .10)]
    sculpt.group = 'Tail'; limb(SK, tp, 18, 4, Z); S_ = [V(q) for q in sculpt.spline([q[:3] for q in tp], 6)]
    known = []
    for s in sides: wing(s, known)
    kd = KDTree(len(known)); [kd.insert(p, i) for i, (p, w_) in enumerate(known)]; kd.balance(); wing_w = lambda group, p: known[kd.find(p)[1]][1]
    def tail(group, p): j = min(range(len(S_)), key=lambda q: (S_[q]-p).length)/6; a, b, c = step(.1, 1.2, j), step(1.6, 2.8, j), step(3.6, 4.9, j); return {'Hips': 1-a, 'Tail1': a*(1-b), 'Tail2': a*b*(1-c), 'Tail3': a*b*c}
    sx = J['shoulder'][0]
    def leather(group, p): n = '.L' if p.x > 0 else '.R'; u = .55*step(sx*.62, sx*1.05, abs(p.x)); return {'Chest': 1-u, 'Upper'+n: u}
    def nape(group, p): h = step(26.2, 28.8, p.z); return {'Chest': 1-h, 'Head': h}
    hz = J['hip'][2]
    def torn_cloth(group, p): a = 1-step(hz-1.9, hz+1.3, p.z); q = step(-1.5, 1.5, p.x); return {'Hips': 1-a, 'Thigh.L': a*q, 'Thigh.R': a*(1-q)}
    jp = V((0, -2.4, 27.7)); T1, T2, T3 = [V(tp[i][:3]) for i in (0, 2, 4)]; extra = [('Tail1', T1, T2, 'Hips'), ('Tail2', T2, T3, 'Tail1'), ('Tail3', T3, V(tp[7][:3]), 'Tail2'), ('Jaw', jp, V((0, -8, 26.6)), 'Head')]
    for n, s in SIDES.items(): extra += [('WingA'+n, mir(ROOT, s), mir(ELB, s), 'Chest'), ('WingB'+n, mir(ELB, s), mir(WRI, s), 'WingA'+n)]+[('WingF%d%s' % (i, n), mir(WRI, s), mir(TIPS[i], s), 'WingB'+n) for i in range(4)]
    soft = (0, .60)
    r = finish(name, 'castle_folk', axe, dict(Harness=leather, Metal_Buckle=leather, Mane=nape, Kilt=torn_cloth, Tail=tail, Wing=wing_w, Jaw='Jaw'), {'Body': .7, 'Head': .6, 'Jaw': .5, 'Leg1': .5, 'Leg-1': .5, 'Foot1': .48, 'Foot-1': .48, 'Shin_1': .6, 'Shin_-1': .6, 'Fore_1': .45, 'Fore_-1': .45, 'Hand.L': .55, 'Hand.R': .45, 'Kilt': .7, 'Wing1': .66, 'Wing-1': .66, 'Tail': .7, 'Metal_Buckle': .6}, {'Metal_': (.75, .30), 'Body': soft, 'Head': soft, 'Jaw': soft, 'Arm': soft, 'Leg': soft, 'Hand': soft, 'Tail': soft, 'Lid': soft}, neck=(27.4, 2.9), extra=extra, blade=(0, -1, 0), wmetal={'Metal_': (.80, .30)})
    shift = V((0, 0, r.rest_shift)); dye(r, shift)

    def wings(m, k_, beat=0., lag=0.):
        """k_ 0 = folded, 1 = as built (spread); beat = the whole wing lifted (+) or lowered about the line of view, lag = the fingers behind it"""
        C = m['Chest']
        for n, s in SIDES.items():
            sw = M.Rotation(-s*beat, 3, 'Y'); sl = M.Rotation(-s*(beat-lag), 3, 'Y'); go_ = lambda old, new, q=sw: q@mir(V(new).normalized().lerp(V(old).normalized(), k_), s); Rt = lambda old, new: turn_to(mir(V(old), s), new).to_4x4()
            root = mir(ROOT, s)-shift; dA, dB = go_(ELB-ROOT, FOLD['A']), go_(WRI-ELB, FOLD['B']); el = root+dA.normalized()*(ELB-ROOT).length; wr = el+dB.normalized()*(WRI-ELB).length
            m['WingA'+n] = C@T(el)@Rt(ELB-ROOT, dA)@T(-(mir(ELB, s)-shift)); m['WingB'+n] = C@T(el)@Rt(WRI-ELB, dB)@T(-(mir(ELB, s)-shift))
            for i in range(4): m['WingF%d%s' % (i, n)] = C@T(wr)@Rt(OUT[i], go_(OUT[i], FOLD['F'][i], sl))@T(-(mir(WRI, s)-shift))
    r.wings = wings; tb = [q-shift for q in (T1, T2, T3)]; jb = jp-shift
    spread = {'Open': lambda f: step(6, 26, f)*(1-step(66, 92, f)), 'Attack': lambda f: .42*step(2, 18, f)*(1-step(34, 60, f)), 'Hit': lambda f: .30*step(0, 7, f)*(1-step(12, 28, f))}; AT, CT = 35, 87
    def more(m, clip, f):
        N = {'Stand': 180, 'Walk': r.w.CYCLE, 'Fly': 48, 'Proud': 180}.get(clip, 60); a = tau*f/N; q = {'Walk': .09, 'Fly': .10}.get(clip, .05); tp_ = (.10 if clip == 'Fly' else 0)
        m['Tail1'] = m['Hips']@pivot(tb[0], rz(q*1.3*sin(a))@rx(-tp_*3)); m['Tail2'] = m['Tail1']@pivot(tb[1], rz(q*1.8*sin(a-.8))); m['Tail3'] = m['Tail2']@pivot(tb[2], rz(q*2.4*sin(a-1.6)))
        if clip != 'Fly':
            for b_, q in (('Tail2', tb[2]), ('Tail3', V(tp[6][:3])-shift)): d_ = T(V((0, 0, max(-2.2, min(2.6, q.z-(m[b_]@q).z)))))*1; m[b_] = d_@m[b_]
        if clip == 'Fly': wings(m, .80+.20*cos(a), .16+.52*cos(a), -.34*sin(a))
        else: wings(m, spread[clip](f) if clip in spread else .012+.012*sin(2*a), .16*sin(f*.30)*step(20, 30, f)*(1-step(60, 72, f)) if clip == 'Open' else 0)
        m['Jaw'] = m['Head']@pivot(jb, rx({'Open': .40*step(16, 28, f)*(1-step(58, 74, f)), 'Attack': .34*step(18, 28, f)*(1-step(38, 52, f)), 'Hit': .30*step(0, 6, f)*(1-step(12, 26, f))}.get(clip, .012+.012*sin(a))))
        if clip == 'Attack':
            k_ = 1 if f <= AT or f >= CT+3 else max(.002, step(CT-1, CT+3, f)); g = r.rest_grip; m['Weapon'] = m['Weapon']@T(g)@M.Scale(k_, 4)@T(-g)
    hold = ((-2.6, -5.0, -9.0), (.10, -.72, .69), (-.9, .75, -.3))
    mv = Moves(r, .03, hold, 1.1, .55, .85, .5, more, wide=.7, head=.28, edge=(0, 0, 0), l=tuple(r.L0['.L']+V((.5, -.8, .6))))
    info['like'] = (22, 6); info['face'] = (0, -4.6, 30.0-r.rest_shift); info['facew'] = 15
    if os.environ.get('STUDY'): r.bake([('Stand', 0, lambda f: mv.stand(f))]); shots(r); return
    clips(r, mv, AT, CT)


def dye(r, shift):
    """green and ochre skin run into each other: the field of the colour SK in the painted table becomes a small map (across = green to ochre, up = light), every point of the skin gets its place on it"""
    man = r.man; im = next(q.image for q in man.data.materials[0].node_tree.nodes if q.type == 'TEX_IMAGE'); W, H_ = im.size; px = np.empty(W*H_*4, dtype='f'); im.pixels.foreach_get(px); px = px.reshape(H_, W, 4)
    want = np.array([int(SK[i:i+2], 16)/255 for i in (0, 2, 4)]); cx, cy = min(((x, y) for y in range(H_//64) for x in range(W//64)), key=lambda c: abs(px[c[1]*64+56:c[1]*64+62, c[0]*64+8:c[0]*64+56, :3].mean((0, 1))-want).sum())
    stops = [(0, blend(SK, SKL, .75)), (.28, blend(SK, SKL, .22)), (.42, SK), (.58, SK), (.70, blend(OCD, SK, .35)), (.80, OC), (1, OCL)]; lin = np.array([[(int(c[i:i+2], 16)/255)**2.2 for i in (0, 2, 4)] for _, c in stops])
    for row in range(64):
        g = min(1, max(0, (row-5)/53))
        for col in range(64): t = min(1, max(0, (col/63-.06)/.88)); c = np.array([np.interp(t, [q for q, _ in stops], lin[:, i]) for i in range(3)]); px[cy*64+row, cx*64+col, :3] = (c*(.36+.64*g))**(1/2.2)
    im.pixels.foreach_set(px.ravel()); im.pack(); from mathutils import noise
    arm = {n: [q for q in r.arm[n]] for n in SIDES}; memo = {}
    def mix_(i):
        v = man.data.vertices[i]; g = r.kind[i]; p = v.co+shift; n = v.normal; x = abs(p.x); base_ = .52+.14*noise.noise(p*.22)-.20*step(.25, .95, n.z)
        if g == 'Body':
            w = np.interp(p.z, [15, 18, 20.5, 23, 25, 26.3, 27.5, 30], [4.0, 4.4, 4.6, 5.4, 5.0, 2.7, 1.75, 1.7]); return base_+(.90-base_)*step(-.7, .5, w-x)*step(.02, .42, -n.y)
        if g == 'Jaw': return base_+(.86-base_)*step(.05, .55, -n.z)
        if g == 'Head': return base_-.26*step(32.0, 34.0, p.z)
        if g.startswith('Arm'): s = '.L' if p.x > 0 else '.R'; S, E, _ = arm[s]; a = along(v.co, S, E); return base_+(.86-base_)*step(.30, .75, -n.x*SIDES[s])*step(-.1, .3, -n.y)*(1-step(.45, .75, a))
        return base_
    uv = man.data.uv_layers[0].data; rows = H_//64
    for l in man.data.loops:
        u = uv[l.index].uv
        if cx <= u.x*8 < cx+1 and cy <= u.y*rows < cy+1:
            i = l.vertex_index; t = memo.get(i)
            if t is None: t = memo[i] = max(0, min(1, mix_(i)))
            uv[l.index].uv = ((cx+.06+.88*t)/8, u.y)


def shots(r, more=(), only=None):
    h = r.H; c = (0, 0, 20); P = [('vorn', 'Stand', 0, 0, 4, c, 46), ('hb', 'Stand', 0, *info['like'], c, 46), ('spiel', 'Stand', 0, 45, 30, c, 46), ('spielr', 'Stand', 0, 225, 30, c, 46), ('seite', 'Stand', 0, -90, 4, (0, 2, 20), 46), ('kopf', 'Stand', 0, 25, 4, info['face'], info['facew']), ('kopf2', 'Stand', 0, -45, 6, info['face'], 13), ('kopf3', 'Stand', 0, 0, 0, info['face'], 13), ('kopf4', 'Stand', 0, 88, 4, info['face'], 13), ('kopf5', 'Stand', 0, 45, 30, info['face'], 15), ('kopf6', 'Stand', 0, 205, 14, info['face'], 17)]
    r.pictures(base/'castle_folk/moves/frames', [(r.name+'_'+q[0], *q[1:]) for q in list(P)+list(more) if not only or q[0] in only], (560, 560))


def clips(r, mv, AT, CT):
    W = lambda *q: tuple(mv.l+V(q))
    up = dict(chest=(-.08, 0, 0), head=(-.06, 0, 0), hip=(0, .3, .1), l=W(2.6, -1.2, 3.0), g=(-4.6, -5.2, -7.4), d=(-.10, -.75, .65)); O = mv.keys('Open', [(0, {}, 's'), (22, up, 's'), (62, up, 's'), (96, {}, 's')])
    back = dict(g=(-1.6, 1.0, 8.6), d=(.92, -.20, .22), rp=(-1, .1, .1), chest=(-.12, 0, -.40), head=(.18, 0, .34), hip=(0, 1.0, -.7), l=W(-1.6, -5.4, 6.4)); wait = dict(g=(-1.8, -9.2, -1.0), d=(.25, -.10, .96), rp=(-1, .3, -.3), chest=(.02, 0, .02), head=(.10, 0, 0), l=W(.4, -1.4, 1.4), hip=(0, -.4, -.8))
    A = mv.keys('Attack', [(0, {}, 's'), (8, dict(g=(-6.2, -6.2, -.6), d=(.45, -.30, .84), rp=(-1, .5, -.2), chest=(-.04, 0, -.16), head=(.24, 0, .12), hip=(0, .4, -.4), l=W(-.4, -2.0, 2.4)), 's'), (13, dict(g=(-6.8, -3.6, 5.0), d=(.80, -.25, .55), rp=(-1, .3, -.1), chest=(-.09, 0, -.30), head=(.20, 0, .24), hip=(0, .8, -.6), l=W(-1.2, -4.2, 5.0)), 'l'), (19, back, 'o'), (26, dict(back, g=(-1.8, 1.4, 8.8), chest=(-.16, 0, -.46), hip=(0, 1.2, -.9)), 's'),
                           (AT-4, dict(back, g=(-3.6, -6.6, 6.8), d=(.88, .15, .45), chest=(.02, 0, -.06), head=(.18, 0, .06), hip=(0, -.8, -1.2), fl=(4.9, -1.6, .5, 0, 0), l=W(.6, .6, 2.6)), 'i'), (AT, dict(g=(-.8, -11.2, 2.2), d=(.72, .16, .68), rp=(-1, .2, -.2), chest=(.16, 0, .22), head=(.16, 0, -.10), hip=(0, -1.6, -1.4), fl=(4.9, -3.0, 0, 0, 0), l=W(1.6, 3.0, 1.6)), 'l'),
                           (AT+9, dict(g=(7.4, -9.0, -2.8), d=(.35, .35, .87), rp=(-.8, -.1, -.7), chest=(.18, 0, .60), head=(.10, 0, -.36), hip=(0, -1.8, -1.6), fl=(4.9, -3.0, 0, 0, 0), l=W(1.8, 3.6, 1.8)), 'o'), (AT+29, wait, 's'), (CT-2, dict(wait, g=(-1.6, -9.8, -.2)), 's'), (CT+6, dict(wait, g=(-2.4, -7.2, -2.0), chest=(-.04, 0, -.14)), 'o'), (CT+26, {}, 's')])
    air = dict(mv.POSE, chest=(.14, 0, 0), head=(.06, 0, 0), l=W(1.8, -1.6, 2.2), g=(-4.2, -4.6, -8.6), d=(-.05, -.72, .69))
    def fly(f):                                           # loop of 48: sinks while the wings rise, legs drawn up and hanging
        if f == 0:
            for q in range(-12, 0): fly(q)
        a = tau*f/48; q = dict(air, hip=(0, 0, 7.0-.85*sin(a)), chest=(.14+.04*cos(a), 0, 0), fl=(4.3, 1.2, 8.4-.6*sin(a-.5), 0, .50+.08*sin(a)), fr=(-4.1, 2.4, 8.0-.6*sin(a-.7), 0, .60+.08*sin(a-.3)), search='new' if f == -12 else 'on'); return mv.done(r.solve(q), 'Fly', f)
    # arms crossed as in the drawing: the fist under the left arm, the open left hand on the right one, the axe hangs behind his right hip
    cross = dict(mv.POSE, chest=(-.02, 0, .10), head=(.30, 0, -.06), g=None, r=(8.2, -6.2, -4.4), rp=(-.7, -.5, -1), l=(-8.4, -7.6, -2.6), lp=(.7, -.5, -1), search=None)
    def proud(f):
        a = tau*f/180; b = step(0, .42, f/180)-step(.46, 1, f/180); q = dict(cross, hip=(.12*sin(a), 0, -.25-.12*b), chest=(-.02-.05*b, 0, .10+.015*sin(a)), head=(.30+.04*b, 0, -.06+.05*sin(a+.5))); m = r.solve(q)
        o = m['Hips']@V((-12.0, 3.0, 14.2)); m['Weapon'] = T(o)@(m['Hips'].to_3x3()@frame(V((-.16, 0, 1)), V((.93, .34, .15)))@frame(r.hands['.R'][1], r.hands['.R'][0]).transposed()).to_4x4()@T(-r.rest_grip); return mv.done(m, 'Proud', f, blink(f % 180, (50, 131)))
    C = [('Stand', 180, lambda f: mv.stand(f, 180)), ('Walk', r.w.CYCLE, mv.walk), O, ('Fly', 48, fly), A, mv.hit(), ('Proud', 180, proud)]; only = os.environ.get('ONLY')
    if only: C = [C[0][:1]+(0,)+C[0][2:]]+[q for q in C[1:] if q[0] in only.split(',')]
    r.bake(C, ('Weapon',)); r.measure(walk='Walk' if any(q[0] == 'Walk' for q in C) else None, every=6); r.crossing(('Hand.R',), 4)
    if not only: r.save(base/'game/near/castle_folk/Zak.glb', base/'castle_folk/moves/Zak.blend', ground_units_per_second=r.w.rate/r.w.CYCLE*60, throw_at=AT/60, catch_at=CT/60, open_from=26/60, open_to=66/60, fly_height=7.)
    if '--preview' in sys.argv:
        P = [(c, f, a, e) for c, f, a, e in (('Walk', 2, 60, 8), ('Walk', 24, -35, 10), ('Walk', 46, 210, 14), ('Open', 44, 25, 10), ('Open', 44, 200, 14), ('Fly', 0, 30, 14), ('Fly', 12, 30, 14), ('Fly', 24, 30, 14), ('Fly', 36, 90, 8), ('Attack', 22, 45, 14), ('Attack', AT, 45, 14), ('Attack', AT+10, 45, 14), ('Attack', CT+6, 45, 14), ('Hit', 8, -40, 10), ('Proud', 0, 22, 6), ('Proud', 0, -40, 14)) if any(c == q[0] for q in C)]
        r.pictures(base/'castle_folk/moves/frames', [('Zak_z%02d' % i, c, f, a, e, (0, 0, 27 if c == 'Fly' else 21), 58 if c in ('Open', 'Fly') else 50) for i, (c, f, a, e) in enumerate(P)], (480, 480)); open(base/'castle_folk/moves/frames/Zak_z.txt', 'w').write(str(len(P)))


def zak_axe(name):
    """the thrown axe alone (entity 168): middle of the blade in the origin, flat in x / y, spins about z"""
    bpy.ops.wm.read_factory_settings(use_empty=True); sculpt.start(); axe(V((-2.6, 0, 0)), Y, X); import old_man; ob = old_man.finish(name, 1); fk.shiny(ob, {'Metal_': (.80, .30)}); fk.export([ob], base/'game/near/castle_folk/Zak_Axe.glb')


if __name__ == '__main__': go('Zak', zak); go('Zak_Axe', zak_axe)
