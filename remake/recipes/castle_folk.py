"""The people of the castle and the special ones, on lib/peoplekit.py after their sprites (2026-12-23, user: on my own; no larger drawings were at hand, named figures can be done again when he has some).  Same call as townsfolk.py.
Soldier (type 50), Dexter (52), Arthur (110), Zak (133), Mir (124, also Cast), Moralis = the man with the eye patch (128), Lara (118), Madame_Yard (51), Dwarf (48), Gnome (132), Dwarf_Woman (72), Skeleton_Priest (123).  Writes game/near/castle_folk/."""
import sys
from pathlib import Path
from math import sin, cos, pi, tau, radians, exp
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1]/'lib')]
import townsfolk_base as tb
from townsfolk_base import *
from peoplekit import cuirass, pauldrons, bracers, greaves, beard, robe, cap_point, shield, scalp, dress, along
import peoplekit as pe
METAL = {'Metal_': (.55, .36)}


def own_castle(g, p):
    if g == 'Metal_Shield': return {'Fore.L': 1}
    if g.startswith('Sword'): return {'Hips': 1}
    if g == 'Wings': return {'Chest': 1}


# ---- soldier: open helmet with two fins and a ridge, plates over a green coat, sword at the left hip ---------------------------------------------------------------
def scabbard(tint='4a3420', trim='c99a3c', x=4.3):
    sculpt.group = 'Sword'
    a, b = V((x, -1.6, 12.2)), V((x+1.5, 5.6, 4.2)); d = (b-a).normalized()
    line(tint, [(*a, 0), (*(a+d*.1), .62, .36), (*a.lerp(b, .5), .56, .34), (*(b-d*.6), .42, .28), (*b, 0)], X, 12, 3)
    band(trim, a+d*.5, d, .62, .24, .16, 14, 7); band(trim, b-d*1.0, d, .46, .24, .14, 14, 7)
    line(trim, [(*(a-d*.2-V((0, 1.5, .5))), 0), (*(a-d*.25-V((0, 1.3, .4))), .26), (*(a-d*.25+V((0, 1.2, .5))), .26), (*(a-d*.2+V((0, 1.4, .6))), 0)], X, 8, 2)
    line('3a2416', [(*(a-d*.2), 0), (*(a-d*.4), .30), (*(a-d*2.4), .30), (*(a-d*2.5), 0)], X, 10, 2); egg(trim, a-d*2.8, (.48, .48, .48), n=12, r=8)


def soldier():
    people(**TAN, lean=.5)
    head(dict(iris=BROWN, tilt=.15, high=.58), dict(tint='3a2412', z=26.9, r=.27, inner=-.16, outer=.14, arch=.12), 'man', 'flat', None, None, folds=.5, chin=1.25)
    t, tl, td = '5c8686', '93b5b0', '2f5050'
    sculpt.group = 'Metal_Helmet'
    rim = lambda a: 28.4 if abs(a) < 38 else 28.4-(abs(a)-38)*.25 if abs(a) < 58 else 23.2-(abs(a)-58)*.018
    n, m = 60, 14; rows = []
    for i in range(m+1):
        u = i/m; rows.append([sculpt.vertex(scalp(-180+360*j/n, max(.01, u), rim(-180+360*j/n), .62+.12*(u > .93)), t, .80+.20*(1-u)) for j in range(n)])
    rows.append([sculpt.vertex(scalp(-180+360*j/n, .99, rim(-180+360*j/n), .05), td, .5) for j in range(n)])
    sculpt.mesh.surface(rows); egg(t, (0, .6, 32.7), (1.2, 1.2, .5), n=16, r=8)
    line(tl, [(*scalp(a, 1, rim(a), .72), .30, .26) for a in (-180+360*j/60 for j in range(61))], Z, 8, 1)
    # ridge in the middle, fins on both sides: the spikes of the sprite
    for x, h, lean in ((0, 3.4, 0), (2.6, 3.0, .35), (-2.6, 3.0, -.35)):
        pts = [scalp(0 if not x else (52 if x > 0 else -52), u, 27.5, .5) for u in (.95, .7, .45)] if False else [V((x, -4.0, 29.6)), V((x*1.02, -3.0, 32.0)), V((x*.98, .2, 33.2-.12*abs(x)*2)), V((x*.95, 3.4, 31.6)), V((x*.9, 4.6, 28.8))]
        for i in range(5):
            u = i/4; k = u*(len(pts)-1); a = pts[int(min(k, 3))].lerp(pts[int(min(k, 3))+1], k-int(min(k, 3)))
            c = V((lean, (a.y)*.13, 1)).normalized()
            line(t if i % 2 else tl, [(*(a-c*.6), 0), (*(a-c*.3), .45, 1.15), (*(a+c*h*.5), .34, .85), (*(a+c*h*.95+Y*.6), .10, .22), (*(a+c*h+Y*.7), 0)], X, 10, 3)
    egg('c99a3c', (0, -4.95, 29.6), (.62, .34, .8), n=14, r=9)
    line(td, [(*face(-3.5, 21.5, .25), 0), (*face(-2.6, 20.9+.3, .3), .28), (0, -4.7, 20.75, .3), (*face(2.6, 21.2, .3), .28), (*face(3.5, 21.5, .25), 0)], Z, 8, 3)       # chin strap
    trunk_shape(1.04, 1.02)
    shirt('1f5a3c', 7.6, hem=1.0, group='Coat')
    cuirass(t, tl); pauldrons(t, tl, 2.45, 1); belt('6a3c14', 'd9a640', 12.1)
    sculpt.group = 'Metal_Chest'
    for x, z in ((0, 17.6), (.9, 16.7), (-.9, 16.7), (0, 15.8)): egg('d9a640', V((x, around(x/4.6, z, .9).y-.25, z)), (.5, .22, .5), n=12, r=8)       # golden badge
    trousers('3f5a34', .9)
    arms('1f5a3c', 'long', None, r=.98, glove='7a4a22'); bracers(t, tl)
    boots('8a5420', '2a1608', 'b5762e')
    scabbard()


# ---- Dexter and Arthur: closed helmet with a pointed visor and a long plume, shield on the left arm --------------------------------------------------------------------------
def champion(t, tl, td, trim, plume, plumel, cloth):
    def build():
        people(**FAIR)
        sculpt.group = 'Neck'; body(td, [(18.6, 0, .5, 0, 0), (18.7, 0, .5, 2.5, 2.3), (21.5, 0, .2, 2.3, 2.2), (21.6, 0, .2, 0, 0)], 20)
        sculpt.group = 'Metal_Helmet'
        skull_ = [(20.4, 0, -.5, 2.9, 2.9), (21.6, 0, -.6, 3.9, 3.7), (23.5, 0, -.6, 4.7, 4.5), (25.8, 0, -.5, 5.0, 4.8), (28.0, 0, -.3, 4.95, 4.95), (30.0, 0, 0, 4.4, 4.6), (31.6, 0, .2, 3.1, 3.4), (32.6, 0, .3, 1.5, 1.7), (32.9, 0, .3, 0, 0)]
        body(t, [(20.4, 0, -.5, 0, 0)]+skull_, 40)
        egg('141216', (0, -4.35, 26.2), (3.3, 1.2, 1.25), n=20, r=12)                          # dark slit
        for s in sides: egg('f3e6b0', (s*1.45, -5.52, 26.25), (.34, .10, .15), (0, s*.25, s*.2), 10, 6)      # his eyes catch the light
        # visor: lower half runs out to a point, upper half like a peak over the slit
        rows = []
        for i in range(9):
            u = i/8; z = 20.6+5.0*u; k = sin(pi*min(1, u*1.05))
            rows.append([sculpt.vertex(V(((5.05-.75*(abs(a)/1.42)**8)*sin(a)*(1-.10*(1-u)), -.6-4.7*cos(a)-2.3*k*max(0, cos(a))**4, z)), tl if u > .9 else t, .85+.15*u) for a in (radians(-81+162*j/22) for j in range(23))])
        f = sculpt.mesh.faces
        for a, b in zip(rows, rows[1:]):
            for j in range(22): f.append((a[j], a[j+1], b[j+1], b[j]))
        line(trim, [(5.12*sin(a), -.6-4.8*cos(a)-.25*max(0, cos(a))**4, 25.65, .26, .22) for a in (radians(-84+168*j/24) for j in range(25))], Z, 8, 1)
        line(t, [(5.0*sin(a), -.6-4.9*cos(a)-1.1*max(0, cos(a))**3, 27.55+.35*cos(a), .34, .85) for a in (radians(-84+168*j/24) for j in range(25))], Z, 10, 1)
        line(trim, [(5.05*sin(a), -.6-5.4*cos(a)-1.35*max(0, cos(a))**3, 27.35+.35*cos(a), .16, .16) for a in (radians(-84+168*j/24) for j in range(25))], Z, 7, 1)
        for s in sides:
            egg(trim, (s*4.95, -.4, 26.6), (.35, .75, .75), n=14, r=9)
            for q in (-.9, 0, .9): egg(td, (s*(1.0+.55*abs(q)), -6.4+.6*abs(q), 23.2+q*.7), (.16, .16, .30), n=8, r=5)      # holes to breathe
        line(tl, [(0, -4.9, 29.0, 0), (0, -4.2, 30.6, .26, .5), (0, -1.6, 32.7, .26, .6), (0, 1.8, 32.4, .26, .6), (0, 4.4, 29.4, .26, .5), (0, 4.9, 26.8, 0)], X, 10, 4)
        sculpt.group = 'Plume'
        for i, (x, L, r) in enumerate(((0, 1.0, 1.5), (.7, .93, 1.15), (-.7, .93, 1.15), (0, .82, 1.0))):
            lock([V((x*.4, -.6, 32.6)), V((x, .4, 35.6*1-(1-L)*4)), V((x*1.3, 3.6, 36.4*1-(1-L)*4)), V((x*1.5, 7.0*L, 34.0)), V((x*1.5, 8.6*L, 30.4)), V((x*1.3, 9.2*L, 26.8+(1-L)*6))], r, (plume, plumel, plume, plumel)[i], .55, X, 11, 4, .5)
        trunk_shape(1.08, 1.02)
        shirt(cloth, 7.9, hem=1.0, group='Coat')
        cuirass(t, trim, ridge=.5); pauldrons(t, trim, 2.65, 2)
        belt(td, trim, 12.1)
        sculpt.group = 'Coat'                             # plates of the skirt
        for j in range(8):
            a = tau*(j+.5)/8; p = around(a, 11.6, .55); d = V((sin(a), -cos(a), 0)); w = d.cross(Z)
            line(t, [(*(p+Z*.4), 0), (*(p+Z*.2), 1.15, .22), (*(p+d*.75-Z*1.6), 1.35, .22), (*(p+d*1.15-Z*3.0), 1.0, .2), (*(p+d*1.25-Z*3.5), 0)], w, 10, 3)
        trousers(td, .92)
        arms(td, 'long', None, r=1.0, glove=t); bracers(t, trim, 1.75)
        boots(t, '24242a', t); greaves(t, trim)
        shield(t, trim, trim, 4.3, 1.22, ring_=tl)
        scabbard('3a2a1c', trim, -4.3-0) if False else None
    return build


# ---- Moralis: bald, long red hair behind, patch over his left eye, long green coat ------------------------------------------------------------------------------------
def moralis():
    people(skin='e2a27a', warm='cf8058', shade='9c5c36', deep='54291a', lean=.5)
    head(dict(iris=BROWN, tilt=.05, low=.46, high=.52, bag=True, lid=.32), dict(tint='7a2a1c', z=26.95, r=.32, inner=-.14, outer=.05, arch=.2), 'big', None, None, 'round')
    h, hl, hd = '8e2e22', 'b04a34', '5a1a14'
    sculpt.group = 'Head'
    for j in range(3): line(pe.tone['shade'], [(*face(x*.6, 28.4+.55*j+.03*x*x, .0), 0 if abs(x) == 4 else .05) for x in (-4, -2.5, -1, 1, 2.5, 4)], Y, 6)
    shell(h, lambda t: 31.9 if abs(t) < 62 else 31.9-(abs(t)-62)*.30 if abs(t) < 90 else 23.2, .55, 14, tips=.3, crown=V((0, 4.3, 29.2)))
    mane(h, (-168, -138, -108, 168, 138, 108), 14.8, 1.55, .7, wave=.5, flare=.5, dark=hd, light=hl)
    beard('7a2a1c', .55, .95, hl)
    sculpt.group = 'Hat'                                  # the patch and its strap
    c = face(1.95, 25.65, .42)
    g = [[face(1.95+1.42*r*cos(q), 25.65+1.12*r*sin(q)-.12*r*r*sin(q)**2, .42+.10*(1-r*r)) for q in (tau*j/24 for j in range(25))] for r in (.02, .4, .75, 1)]
    patch('1c1618', g); line('3a2c2a', [(*q, .10, .08) for q in g[-1]], Y, 7, 1)
    line('241c1e', [(*scalp(a, 1, z, .20), .30, .13) for a, z in ((28, 26.4), (18, 27.3), (4, 28.2), (-14, 29.0), (-34, 29.6), (-58, 29.6), (-86, 28.8), (-120, 27.6), (-160, 26.6), (160, 26.0), (120, 25.7), (84, 25.7), (54, 25.7))], Z, 8, 3)
    trunk_shape(1.06, 1.08, belly=.7)
    shirt('b5762a', 9.0, hem=.5); neckline('d9a86a', 1.8, .30, '6a3c14')
    for z in (17.8, 16.2, 14.6): egg('2c1c4a', around(0, z, .25), (.24, .14, .24), n=10, r=7)
    belt('4a2a14', 'c99a3c', 12.0)
    trousers('9a6424', 1.0)
    robe('2a6e4e', 2.6, (6.3, 5.7), .62, '174430', '1d5038', 9, .35, 20.2, .42)
    sculpt.group = 'Robe'                                 # collar laid back
    line('1d5038', [(*around(t, 20.0-.9*max(0, cos(t)), .62), .75, .30) for t in (.62+(tau-1.24)*i/28 for i in range(29))], Z, 10, 1)
    arms('2a6e4e', 'wide', '1d5038', r=.92)
    boots('8a5420', '2a1608', 'b5762e')


# ---- Lara, the princess ---------------------------------------------------------------------------------------------------------------------------------------------------
def lara():
    people(skin='f2b888', warm='e29068', shade='b8754a', deep='6a3420', skull=pe.WOMAN, lean=.2)
    head(dict(iris=BLUE, tilt=.45, low=.50, high=.78, lashes=True, big=1.26), dict(tint='3f78c8', z=27.35, r=.14, inner=.12, outer=.0, arch=.42), 'fine', 'smile', 'c0605a', 'elf', None, 1.65, .7)
    h, hl, hd = '58a4f0', 'a8d4ff', '2f66b8'
    shell(h, lambda t: 29.2 if abs(t) < 24 else 29.2-(abs(t)-24)*.12 if abs(t) < 66 else 23.4, .9, 13, tips=.6, crown=V((.5, -.4, 32.4)))
    mane(h, (-172, -146, -120, 172, 146, 120), 14.6, 1.65, .9, wave=.6, flare=.6, dark=hd, light=hl)
    fringe(h, [(-3.3, 25.6), (-2.1, 27.2), (-.6, 27.0), (.9, 27.6), (2.5, 27.0), (3.9, 24.6)], .95, V((.5, -2.0, 32.5)), hl)
    sculpt.group = 'Hair'
    line('e8a04a', [(*pe.scalp(t, .42, 24.5, 1.22), .50, .22) for t in (-150+300*i/30 for i in range(31))], Z, 9, 1)
    trunk_shape(.84, .80, chest=1.25)
    shirt(pe.tone['skin'], 11.2, fold=0)
    sculpt.group = 'Shirt'                                # top without straps
    n = 44; rows = [[sculpt.vertex(around(tau*j/n, 13.6+3.6*i/8+(.28*cos(2*tau*j/n) if i == 8 else 0), .16), '4a94e8', .86+.14*i/8) for j in range(n)] for i in range(9)]
    rows = [[sculpt.vertex(around(tau*j/n, 13.6, -.05), '2f66b8') for j in range(n)]]+rows+[[sculpt.vertex(around(tau*j/n, 17.2, -.05), '2f66b8') for j in range(n)]]
    sculpt.mesh.surface(rows)
    for z in (13.6, 17.2): line('2f66b8', [(*around(tau*j/40, z+(.28*cos(2*tau*j/40) if z > 15 else 0), .18), .16, .13) for j in range(41)], Z, 7, 1)
    belt('24202c', 'd9a640', 12.2, .75, .18)
    sculpt.group = 'Pelvis'; body('2f66b8', [(9.0, 0, .6, 0, 0), (9.05, 0, .6, 2.9, 2.5), (10.4, 0, .6, 3.55, 2.9), (11.8, 0, .55, 3.6, 2.95), (11.9, 0, .55, 0, 0)], 28)
    for s in sides:
        sculpt.group = 'Trousers%d' % s; x = 2.0*s
        line(pe.tone['skin'], [(x*.95, .7, 11.4, 0), (x*.95, .7, 10.4, 1.7, 1.95), (x, .55+.15*s, 8.6, 1.62, 1.8), (x*1.08, .35+.3*s, 7.0, 1.38, 1.5), (x*1.15, .41+.45*s, 5.4, 1.42, 1.6), (x*1.18, .41+.48*s, 4.9, 0)], X, 20, 3)
    sculpt.group = 'Skirt'
    def strip(c, t0, t1, low, d, w1=1.25):
        g = []
        for i in range(13):
            v = i/12; row = []
            for j in range(13):
                t = t0+(t1-t0)*j/12; p = around(t, 11.9, d); q = V((sin(t)*(4.1+w1*v), .55-cos(t)*(3.5+w1*v), 11.9+(low-11.9)*v)); row.append(p.lerp(q, min(1, v*2))+V((sin(t), -cos(t), 0))*.22*sin(5*t)*v)
            g.append(row)
        patch(c, g, lambda a, b: .88+.12*sin(b*14)); patch(c, [[q-V((sin(t0+(t1-t0)*k/12), -cos(t0+(t1-t0)*k/12), 0))*.16 for k, q in enumerate(r_)][::-1] for r_ in g], lambda a, b: .6)
    strip('4a94e8', -.62, .62, 4.4, .25); strip('3a3644', pi-1.45, pi+1.45, 2.6, .25, 1.9)
    arms(None, 'bare', r=.80)
    boots('8a5420', '2a1608', 'c08a44')


# ---- Madame Yard --------------------------------------------------------------------------------------------------------------------------------------------------------------
def yard():
    people(skin='d9945c', warm='c4764a', shade='915428', deep='4a2616', lean=.2)
    head(dict(iris=('24104a', '6a4ad0', '120c0a'), tilt=.30, low=.50, high=.66, lashes=True, lid=.36), dict(tint='4a2a14', z=27.4, r=.18, inner=0, outer=.08, arch=.58, lift=(.2, 0)), 'man', 'smile', 'c8283c', 'round', None, 2.4, 1.3, folds=.4)
    sculpt.group = 'Head'
    for s in sides:                                       # violet shadow on the lids, shaven chin
        patch('7a62d6', [[pe.sock(s, .85+2.1*u, 26.30+.30*u+.50*v*sin(pi*u)**.6, .05) for u in (i/12 for i in range(13))] for v in (0, .5, 1)])
        egg('d9a640', (s*(pk_w()+.55), -.7, 23.4), (.5, .5, .5), n=14, r=9)
    egg('3a2010', pe.sock(1, 1.75, 23.05, .0), (.11, .06, .11), n=9, r=6)                       # beauty spot
    h, hl, hd = '8a5c34', 'b98a58', '5a3818'
    shell(h, lambda t: 29.0 if abs(t) < 50 else 29.0-(abs(t)-50)*.09 if abs(t) < 90 else 24.6, .9, 18, tips=.1, light=hl)
    import random; rnd = random.Random(4)                 # high hair full of curls
    for ring_, (z, r, n) in enumerate(((31.6, 4.3, 12), (33.6, 3.9, 11), (35.4, 3.1, 9), (36.8, 1.7, 5))):
        for j in range(n):
            t = tau*(j+.5*(ring_ % 2))/n; c = V((r*sin(t), .3-r*cos(t), z+.4*rnd.random())); d = V((sin(t), -cos(t), .35)).normalized()
            band((h, hl, hd)[(j+ring_) % 3], c, d, .95, .52, .52, 14, 7); egg(hd, c, (.75, .75, .75), n=10, r=7)
    egg(h, (0, .3, 34.0), (3.4, 3.4, 3.6), n=20, r=12)
    trunk_shape(1.16, 1.02, belly=.3, chest=1.1)
    shirt('c08a34', 11.2); neckline(pe.tone['skin'], 2.6, .62, 'e8c070')
    skirt('6f5ad0', 12.4, 5.8, (4.3, 3.6), (6.2, 5.7), 9, .35, '3f2c86', .9)
    sculpt.group = 'Apron'
    patch('c08a34', [[V(((1.6+.5*v)*x, -3.7-2.2*v**.8+.2*x*x, 12.0-6.8*v)) for x in (-1+2*j/10 for j in range(11))] for v in (i/10 for i in range(11))])
    belt('3f8a5a', 'd9d9d9', 12.3, .6, .3)
    sculpt.group = 'Pelvis'
    for s in sides:
        sculpt.group = 'Trousers%d' % s; x = 2.2*s
        line(pe.tone['skin'], [(x*.95, .7, 11.2, 0), (x*.95, .7, 10.4, 1.9, 2.1), (x, .55+.15*s, 8.4, 1.85, 2.0), (x*1.05, .4+.3*s, 6.6, 1.65, 1.8), (x*1.08, .41+.45*s, 5.2, 1.7, 1.9), (x*1.08, .41+.48*s, 4.8, 0)], X, 20, 3)
    arms('6f5ad0', 'short', '9a8af0', r=1.12, puff=1.28)
    boots('7a5a1c', '2a1c08', 'b5924a')


def pk_w(): return pe.pk.ring(25)[1]
def mouth_again(): pe.mouth('smile', 'c8283c')


# ---- dwarfs -------------------------------------------------------------------------------------------------------------------------------------------------------------------
def dwarf(cap, capd, tunic, yoke, hair, shoe, skin, woman=False):
    def build():
        people(**skin, skull=pe.CHILD, lean=0)
        head(dict(iris=BLUE if woman else BROWN, z=25.4, tilt=.25 if woman else .05, low=.62, high=.80 if woman else .60, lashes=woman), dict(tint=hair, z=27.2, r=.16 if woman else .42, inner=0 if woman else -.10, outer=.0, arch=.36 if woman else .22, lift=(.15, 0)), 'button' if woman else 'big', 'smile', 'c0605a' if woman else None, 'elf', folds=0 if woman else .8)
        if woman:
            shell(hair, lambda t: 28.6 if abs(t) < 40 else 28.6-(abs(t)-40)*.12 if abs(t) < 80 else 21.6, .85, 13, tips=.6)
            fringe(hair, [(-3.4, 26.2), (-2.0, 27.0), (-.5, 27.2), (1.1, 27.0), (2.7, 26.6), (3.9, 25.6)], .95, V((0, -2.2, 31.4)), '7ad84a')
            cap_point(cap, 'b0302a', V((.8, 5.4, 35.2)), 33.6, low=29.4)
        else:
            shell(hair, lambda t: 29.4 if abs(t) < 55 else 29.4-(abs(t)-55)*.16 if abs(t) < 80 else 23.0, .6, 12, tips=.3)
            cap_point(cap, capd, V((.6, 6.2, 35.0)), 34.0, low=28.7)
            beard(hair, .75, 1.05, None)
        trunk_shape(.98, 1.08, belly=.7 if not woman else .3)
        shirt(tunic, 8.2, hem=.9); neckline(yoke, 1.8, .7)
        sculpt.group = 'Collar'; line(yoke, [(*around(t, 19.6-1.0*abs(sin(t/2)*0+cos(t)*.5+.5), .30), .85, .28) for t in (tau*i/36 for i in range(37))], Z, 10, 1)
        belt('4a5a5a', 'd9a640', 11.9, .6)
        trousers(shoe, 1.02)
        if woman: arms('9ab0b0', 'short', 'c4d4d4', r=.92)
        else: arms(None, 'bare', r=1.10)
        boots(shoe, '14281c', shoe)
        sculpt.group = 'Boot1'
        for s in sides:                                   # big round toes
            sculpt.group = 'Boot%d' % s; egg(shoe, (2.7*s, -3.6+.4*s, 1.75), (2.35, 2.3, 1.75), n=20, r=12)
    return build


# ---- skeleton priest: black hooded robe, only the bony face shows ---------------------------------------------------------------------------------------------------------------------
def bone_priest():
    people(skin='cfc8b4', warm='a89c84', shade='6e6452', deep='1a1614', lean=1.)
    sculpt.group = 'Head'; bone = 'cfc8b4'
    with pe.Skin(.14, 4, 2600):
        egg(bone, (0, -.6, 27.4), (4.0, 4.2, 4.0), n=26, r=16); egg(bone, (0, -2.6, 23.6), (2.5, 2.3, 2.2), n=20, r=12)
        for s in sides: egg(bone, (s*2.5, -3.5, 24.9), (1.0, .8, .6), n=12, r=8)
        line(bone, [(-3.0, -3.4, 27.6, 0), (-1.8, -4.6, 27.7, .55), (0, -4.8, 27.2, .5), (1.8, -4.6, 27.7, .55), (3.0, -3.4, 27.6, 0)], Z, 10, 3)
    for s in sides:
        egg('171214', (s*1.6, -4.05, 26.2), (1.12, .9, 1.0), (0, 0, s*.3), 16, 10); egg('e8b44a', (s*1.6, -4.85, 26.2), (.24, .14, .24), n=10, r=7)
        egg('171214', (s*.35, -4.7, 24.6), (.3, .4, .5), (0, s*.3, 0), 10, 7)
    for i in range(7): egg('e4dec8', (-1.5+.5*i, -4.75+.09*(i-3)**2, 23.0), (.22, .2, .42), n=8, r=6)
    line('171214', [(-1.7, -4.45, 22.55, 0), (-.8, -4.95, 22.55, .07), (.8, -4.95, 22.55, .07), (1.7, -4.45, 22.55, 0)], Z, 6, 3)
    sculpt.group = 'Neck'; body(bone, [(18.6, 0, .5, 0, 0), (18.7, 0, .5, 1.3, 1.2), (22.0, 0, 0, 1.2, 1.2), (22.1, 0, 0, 0, 0)], 16)
    k, kl, kd = '2c2a30', '56545e', '17161a'
    body(k, [(19.0, 0, .6, 0, 0), (19.05, 0, .6, 3.9, 3.3), (20.6, 0, .8, 3.7, 2.9), (22.4, 0, 1.4, 4.1, 2.9), (23.4, 0, 1.6, 0, 0)], 30)
    shell(k, lambda t: 29.6 if abs(t) < 30 else 29.6-(abs(t)-30)*.20 if abs(t) < 65 else 21.4, 1.15, 11, tips=0., crown=V((0, 1.4, 32.4)), group='Hat')
    sculpt.group = 'Hat'; line(kl, [(*scalp(t, 1, 29.6-max(0, abs(t)-30)*.20, 1.0), .42, .36) for t in (-68+136*i/22 for i in range(23))], Z, 9, 1)
    lock([V((0, 2.6, 33.2)), V((0, 5.6, 32.0)), V((0, 7.2, 28.6)), V((0, 7.0, 25.0))], 1.7, k, .7, X, 12, 4, .6)
    trunk_shape(1.0, 1.05)
    robe(k, .5, (6.4, 6.0), 0, None, kd, 9, .4, 20.2, .3)
    sculpt.group = 'Cape'; line(kl, [(*around(t, 19.6-.8*max(0, cos(t)), .55), 1.0, .42) for t in (tau*i/36 for i in range(37))], Z, 12, 1)
    sculpt.group = 'Cape'
    for i in range(-5, 6): egg('d9a640', around(i*.13, 18.6-2.0*(1-(i/5.5)**2), .75), (.30, .18, .30), n=10, r=7)
    line('d9a640', [(*around(0, 16.4, .95), 0), (*around(0, 16.2, 1.0), .22), (*around(0, 13.6, .85), .22), (*around(0, 13.4, .8), 0)], X, 8, 2); line('d9a640', [(*around(-.22, 15.4, .9), 0), (*around(-.2, 15.4, .95), .2), (*around(.2, 15.4, .95), .2), (*around(.22, 15.4, .9), 0)], Z, 8, 2)
    arms(k, 'wide', kd, r=.80, hand=bone)
    boots('6a4020', '1a0e06')


# ---- Mir, the wizard of the tower: wide floppy hat, fur round the shoulders, face in the shadow -----------------------------------------------------------------------------------------------
def mir():
    people(skin='4a4448', warm='5e5458', shade='2c282c', deep='141214', lean=1.)
    head(dict(iris=('5a1040', 'ff4aa8', 'ffd0ea'), tilt=.45, low=.36, high=.44, white='2a1c26', lash='141214', lid=.36), dict(tint='8a8f92', z=26.9, r=.42, inner=-.30, outer=.35, arch=.10), 'man', None, None, None)
    t, tl, td = '4f7a7a', '7da5a2', '2c4848'
    sculpt.group = 'Hat'
    def brim(a, r_, z_):
        w = 1+.10*sin(2*a+.4); return V((r_*w*sin(a), -.4-r_*w*.94*cos(a), z_+.55*sin(2*a+1.2)*(r_/8.6)**2-1.1*(r_/8.6)**2*abs(sin(a))**2))
    rows = [[sculpt.vertex(brim(tau*j/48, r_, z_), c, g) for j in range(48)] for r_, z_, c, g in ((4.3, 28.6, td, .5), (6.4, 28.3, td, .55), (8.5, 27.9, td, .7), (8.8, 28.1, tl, 1), (8.5, 28.35, t, 1), (6.4, 28.9, t, .95), (4.7, 29.4, t, .85), (4.5, 30.4, t, .9))]
    sculpt.mesh.surface(rows)
    line(t, [(0, -.3, 29.2, 0), (0, -.3, 29.4, 4.6, 4.5), (0, -.1, 31.0, 4.2, 4.2), (.2, .5, 33.4, 3.1, 3.2), (.5, 1.4, 35.6, 2.1, 2.2), (1.2, 2.9, 37.4, 1.4, 1.4), (2.2, 5.0, 37.6, .9, .9), (3.0, 6.8, 36.4, .5, .5), (3.2, 7.4, 35.4, 0)], X, 26, 4)
    line('b5743a', [(4.75*sin(a), -.3-4.65*cos(a), 30.1, .55, .28) for a in (tau*i/36 for i in range(37))], Z, 10, 1); egg('f0c070', (0, -5.1, 30.1), (.8, .3, .7), n=14, r=9)
    beard('8a8f92', 1.7, .8, 'b9bec0')
    trunk_shape(1.02, .95)
    sculpt.group = 'Robe'
    body('8e8e92', [(.6, 0, .55, 0, 0), (.62, 0, .3, 5.7, 5.9), (6, 0, .5, 4.4, 4.1), (11.9, 0, .5, 3.6, 2.9), (16, 0, .35, 4.0, 3.1), (19.6, 0, .3, 3.8, 2.9), (19.7, 0, .3, 0, 0)], 32, lambda i, a, p, g: (p, .82+.18*sin(6*a)))
    robe(t, .7, (6.9, 6.5), .50, td, td, 8, .35, 20.1, .45)
    for z in (15.0, 12.4): sculpt.group = 'Robe'; line('d9a24a', [(*around(a, z, .30), .24, .16) for a in (-.6+1.2*i/14 for i in range(15))], Z, 8, 1)
    sculpt.group = 'Cape'                                 # fur: three rows of tufts
    import random; rnd = random.Random(8)
    for r_, (z, n, d, L) in enumerate(((17.0, 26, 1.0, 3.2), (18.4, 24, 1.2, 3.0), (19.8, 20, .8, 2.8))):
        for j in range(n):
            a = tau*(j+.5*(r_ % 2))/n; p = around(a, min(z, 19.6), .2); e = around(a, max(12, z-L), d+.45*rnd.random()); e.z = z-L-.5*rnd.random()
            lock([p+Z*.3, p.lerp(e, .35)+V((sin(a), -cos(a), 0))*(.55*d), p.lerp(e, .75)+V((sin(a), -cos(a), 0))*(.45*d), e], 1.05, ('e0a058', 'c47c34', 'f2c488')[(j+r_) % 3], .62, V((cos(a), sin(a), 0)), 8, 3, .5)
    arms(t, 'wide', td, r=.84, hand='6a6468')
    boots('b5743a', '4a2a14')


def cast(r):
    """Mir raises his right hand (sprite frames 4, 5): 60 frames, the hand is up from 18 to 40"""
    from rigkit import play, V as Vv
    k = r.k; q0 = dict(l=tuple(r.L0['.L']), lp=tuple(r.P0['.L']), r=tuple(r.L0['.R']), rp=tuple(r.P0['.R']))
    A = r.key(**q0)
    B = r.key(**dict(q0, r=tuple(V((-3.6, -4.2, 4.6))*k), rp=(-1, .2, -.6), chest=(-.05, 0, -.10), head=(-.03, 0, .10), l=tuple(r.L0['.L']+V((.8, .6, .5))*k)))
    keys = [(0, A, 's'), (18, B, 's'), (24, dict(B, r=tuple(V((-3.9, -4.8, 5.2))*k)), 's'), (40, B, 's'), (60, A, 's')]
    return lambda f: dress(r, r.solve(play(keys, f)), 0., (0, 0), None, (.02*sin(f*.2), .02*sin(f*.15)))


# ---- Zak: horned, winged fighter ---------------------------------------------------------------------------------------------------------------------------------------------------------
def zak():
    people(skin='3f7a52', warm='2f6040', shade='1d4229', deep='101c14', lean=.9)
    head(dict(iris=('5a2a08', 'f0a82c', '140c08'), tilt=.55, low=.42, high=.48, lid=.40), dict(tint='24482f', z=27.0, r=.50, inner=-.38, outer=.45, arch=.0, x1=3.9), None, None, None, None, None, 2.5)
    g, gl, gd = '3f7a52', '6aa67a', '1f4a30'; go, gol = 'b5742a', 'f0b04a'
    sculpt.group = 'Head'                                 # muzzle with fangs
    with pe.Skin(.14, 5, 1500):
        egg(g, (0, -5.0, 23.3), (2.5, 2.0, 1.7), n=22, r=14); egg(g, (0, -4.6, 21.8), (2.2, 1.9, 1.1), n=18, r=12); egg(g, (0, -6.2, 24.2), (1.15, .9, .75), n=14, r=9)
    line('140c0a', [(*(V((x, -6.9+.20*x*x, 22.75+.10*x*x))), 0 if abs(x) == 2.2 else .13) for x in (-2.2, -1.5, -.7, 0, .7, 1.5, 2.2)], Z, 7, 2)
    for s in sides:
        egg('140c0a', (s*.42, -7.0, 24.25), (.24, .2, .18), n=9, r=6)
        pe.spike('f0e6cc', V((s*1.35, -6.35, 22.6)), V((0, -.15, 1)), .30, 1.2, 10); pe.spike('f0e6cc', V((s*.75, -6.6, 23.0)), V((0, -.1, -1)), .22, .8, 10)
        line('8e9296', [(s*2.9, -.6, 30.2, 0), (s*3.2, -.6, 30.6, 1.05), (s*4.4, -.4, 32.6, .9), (s*4.9, -.4, 35.0, .66), (s*4.4, -.6, 37.4, .38), (s*3.9, -.8, 38.9, 0)], Y, 16, 4)     # horns
        for q in (.25, .42, .58): band('5c6064', V((s*(3.3+1.7*q*1.4), -.5, 30.6+6.8*q)), V((s*.35*(1-q*1.6), 0, 1)), .98-.62*q, .10, .09, 16, 6)
        line(g, [(s*4.0, -.4, 25.4, 0), (s*4.6, -.2, 25.9, .8, .4), (s*6.0, .9, 26.8, .6, .3), (s*7.2, 2.0, 27.8, 0)], Y, 12, 3)
    sculpt.group = 'Hair'                                 # scaly crest over head and nape
    for r_ in range(6):
        for j in range(-3-r_ % 2+1, 4):
            t = 180*0+(j+.5*(r_ % 2))*26; p = scalp(180+t if r_ > 1 else t*1.0, (.18, .38, .32, .55, .75, .95)[r_], 23, .25); e = scalp(180+t if r_ > 1 else t, (.40, .62, .58, .80, 1.0, 1.0)[r_], 21.4 if r_ == 5 else 23, .75)
            lock([p, p.lerp(e, .5)+(p-pe.C).normalized()*.7, e+(e-pe.C).normalized()*.35], 1.15, (g, gl, gd)[(j+r_) % 3], .4, V((0, 1, 0)) if r_ < 2 else X, 8, 3, .7)
    trunk_shape(1.16, .98)
    shirt(g, 11.2, fold=.03)
    sculpt.group = 'Metal_Chest'                          # grey mail on the breast, golden bands over the belly
    n = 40
    for i, z in enumerate((19.2, 18.3, 17.4, 16.5)):
        line('9a9ea2' if i % 2 else '74787e', [(*around(a, z, .22), .55, .26) for a in (tau*j/n for j in range(n+1))], Z, 9, 1)
    for i, z in enumerate((15.3, 14.2, 13.1)):
        line(go if i % 2 else gol, [(*around(a, z-.35*max(0, cos(a)), .26), .66, .30) for a in (tau*j/n for j in range(n+1))], Z, 10, 1)
    egg(gol, around(0, 17.6, .7), (.9, .4, .9), n=16, r=10)
    pauldrons('8e9296', gol, 2.7, 1); belt('6a3c14', gol, 12.0, .7)
    skirt('9a9a98', 12.0, 6.6, (4.2, 3.5), (5.6, 5.1), 11, .45, '6e6e6e', .7)
    sculpt.group = 'Pelvis'; body(gd, [(9.0, 0, .6, 0, 0), (9.05, 0, .6, 3.0, 2.6), (11.8, 0, .55, 3.8, 3.1), (11.9, 0, .55, 0, 0)], 26)
    for s in sides:
        sculpt.group = 'Trousers%d' % s; x = 2.3*s
        line(g, [(x*.95, .7, 11.2, 0), (x*.95, .7, 10.2, 2.1, 2.3), (x, .55+.15*s, 8.4, 2.0, 2.2), (x*1.02, .4+.3*s, 6.6, 1.7, 1.85), (x*1.04, .41+.45*s, 4.8, 1.5, 1.6), (x*1.04, .41+.48*s, 3.0, 1.4, 1.5), (x*1.04, .41+.48*s, 2.6, 0)], X, 20, 3)
        sculpt.group = 'Metal_Greave%d' % s
        for i in range(4): band((go, gol)[i % 2], V((x*1.04, .41+.46*s, 3.7+.95*i)), Z, 1.75+.12*i, .46, .26, 26, 8)
        sculpt.group = 'Boot%d' % s                      # clawed feet
        with pe.Skin(.16, 5, 1300):
            egg(g, (x*1.04, .2+.48*s, 1.6), (1.8, 2.4, 1.5), n=18, r=12)
            for tx, ty in ((-1.35, -4.0), (0, -4.7), (1.35, -4.0)): limb(g, [(x*1.04+tx*.5, -1.2+.48*s, 1.4, 1.1), (x*1.04+tx, ty+.48*s, .95, .85)], 14, 3)
        for tx, ty in ((-1.35, -4.0), (0, -4.7), (1.35, -4.0)): pe.spike('d8d2c0', V((x*1.04+tx, ty-.65+.48*s, 1.0)), V((tx*.12, -1, -.45)), .42, 1.3, 10)
    arms(None, 'bare', r=1.22, hand=g); bracers(go, gol, 1.75)
    sculpt.group = 'Wings'                                # folded: they stand up beside the head and hang down to the heels like a cloak
    for s in sides:
        root = V((s*2.4, 3.8, 18.8)); wrist = V((s*6.4, 7.0, 30.6)); tips = [V((s*8.6, 6.4, 12.0)), V((s*7.6, 8.6, 5.6)), V((s*5.2, 9.8, 2.6)), V((s*2.4, 9.6, 4.6)), V((s*1.0, 6.6, 9.0))]
        limb(gd, [(*root, 1.0), (*root.lerp(wrist, .5)+V((s*1.0, .8, 0)), .85), (*wrist, .8)], 12, 4); pe.spike('8e9296', wrist, V((s*.1, -.2, 1)), .55, 2.4, 10)
        fingers = [[wrist.lerp(q, u)+V((s*1.3, .9, 0))*sin(pi*u)*(1-.15*i) for u in (k_/8 for k_ in range(9))] for i, q in enumerate(tips)]
        for fi in fingers: line(gd, [(*fi[0], 0)]+[(*q, .42*(1-.6*i/8)) for i, q in enumerate(fi[1:-1])]+[(*fi[-1], 0)], X, 9, 2)
        for a, b in zip(fingers, fingers[1:]):
            grid = []
            for i in range(9):
                u = i/8; grid.append([a[i].lerp(b[i], v)+V((0, -.5, .0))*sin(pi*v)*u+V((0, 0, 2.2*u*u))*sin(pi*v) for v in (j/6 for j in range(7))])
            patch('2f6a48', grid, lambda x, y: .75+.25*x); patch('8a5a2c', [[q-V((0, .16, 0)) for q in r_][::-1] for r_ in grid], lambda x, y: .8)


figure = tb.figure
def f(name, build, **k): figure(name, build, folder='castle_folk', **k)
f('Soldier', soldier, own=own_castle, metal=METAL, walk=dict(swing=.8), shares={'Metal_Chest': .6})
f('Dexter', champion('5f8a88', '9cbcb6', '2c4a4c', 'c98a4a', 'b0342c', 'd9685a', '1f5a44'), own=own_castle, metal=METAL, walk=dict(swing=.6, clear=.34), shares={'Metal_Helmet': .6})
f('Arthur', champion('b52a2c', 'e0605a', '5a1216', 'd9b43c', '2f9a3c', '74cc5a', '6a1418'), own=own_castle, metal=METAL, walk=dict(swing=.6, clear=.34), shares={'Metal_Helmet': .6})
f('Moralis', moralis, walk=dict(swing=.55, sway=1.2), stand=dict(look=.12), stride=.62, skirt_=(12.0, 2.6))
f('Lara', lara, walk=dict(swing=.8, sway=1.3), skirt_=(11.9, 2.6))
f('Madame_Yard', yard, walk=dict(swing=.8, sway=2.0), stand=dict(look=.12), stride=.75, skirt_=(12.4, 5.8), height=H*1.08)
f('Dwarf', dwarf('b5742a', '6a3c14', 'b0342c', '6a3c14', '5a3418', '3f7a52', TAN), height=H*.78, walk=dict(sway=1.5, swing=1.0), stride=.9)
f('Gnome', dwarf('a83a18', '3a3030', '2a7ac4', '34323a', '3a2820', '8a3c10', dict(skin='d9743a', warm='c25c2a', shade='8a3c18', deep='3a1a0c')), height=H*.78, walk=dict(sway=1.5, swing=1.0), stride=.9)
f('Dwarf_Woman', dwarf('b5742a', '6a3c14', 'e0bc1c', '6a4a1c', '35a83a', '3f7a62', FAIR, True), height=H*.76, walk=dict(sway=1.6, swing=.9), stride=.85)
f('Skeleton_Priest', bone_priest, walk=dict(swing=.3), stride=.45, skirt_=(12.0, .5))
f('Mir', mir, walk=dict(swing=.35), stride=.45, skirt_=(12.0, .7), height=H*1.02, clips=lambda r: [('Cast', 60, cast(r))])
f('Zak', zak, own=own_castle, metal=METAL, walk=dict(swing=.8, sway=1.4, clear=.40), height=H*1.14, skirt_=(12.0, 6.6))
