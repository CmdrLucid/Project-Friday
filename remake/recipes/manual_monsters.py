"""manual_monsters.py - the six enemies that are drawn large in the American manual, page 21 'Monster Menagerie' (user 2026-12-23: 'schau dir die Gegner anhand dieser Illustrationen nochmal an'): mushroom, worm, skeleton, cyclops (= Giant), lizard man, knight.
FORM from the drawing, colours and what only the back view shows from the sprite.  Called by monsters.py and creatures.py with the colours of every variant.  Drawing: ~/Project-Friday-Test/figuren_vorlagen/monster_handbuch_s21.jpg"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1]/'lib')]
from math import atan2
from monsters_base import *
F = 'monsters'
def I(x, y, z): return T(V((x, y, z)))
def lay(n, t):                                            # turn for a flat egg: x along t, z along the normal n
    n = V(n).normalized(); t = V(t); t = (t-n*t.dot(n)).normalized(); return M((t, n.cross(t), n)).transposed().to_euler()


def bandage(tints, p, q, r0, r1, turns, seed=1, w=.62, h=.30):
    """cloth wound round a limb from p to q: uneven turns, each a little aslant"""
    rnd = random.Random(seed); d = (V(q)-V(p)).normalized()
    for i in range(turns):
        u = i/max(1, turns-1); k = d+V((rnd.uniform(-.24, .24), rnd.uniform(-.24, .24), 0)); ring(tints[i % len(tints)], V(p).lerp(V(q), u), k, r0+(r1-r0)*u, w*rnd.uniform(.85, 1.2), h, 24, 9)


# ---- MUSHROOM (types 54 to 56): tall bell of a cap whose rim is the upper lip of a big mouth, hanging jaw with crooked teeth, bent neck, below a bulge with ONE eye and thick folded lips, four hands for feet ---------------
def mushroom(name, cap, capl, capd, spot, stem, steml, stemd, gum, leaf):
    bpy.ops.wm.read_factory_settings(use_empty=True); sculpt.start(); rnd = random.Random(9); guml = blend(gum, 'fff0e8', .30); gumd = blend(gum, '3a0c14', .45)
    way = [V(q) for q in ((0, 0, 2.8), (0, 1.0, 6.0), (0, 2.6, 9.6), (0, 2.9, 13.0), (0, 1.8, 16.4), (0, .5, 19.8))]
    k = clay('Body', stem, [[(*p, r_) for p, r_ in zip(way, (4.2, 4.0, 3.1, 2.45, 2.0, 1.95))], (0, -.6, 3.7, 4.9, 4.5, 3.1), ('s', 3.3, -.4, 3.3, 2.2, 2.6, 2.4), (0, -2.8, 6.2, 3.3, 2.5, 2.6), ('s', [(1.0, -4.3, 8.0, .75), (2.6, -3.5, 7.2, .7), (3.6, -2.2, 6.0, .55)])], .18, 5, 4200)
    sculpt.group = 'Body'
    arc = lambda x0, z, sag, lift, n=9: [k.front(x0*(-1+2*i/(n-1)), z-sag*(1-(-1+2*i/(n-1))**2), lift) for i in range(n)]
    for x0, z, sag, R, c in ((3.5, 4.9, .55, .52, stem), (4.1, 3.75, .75, .78, gum), (3.7, 2.05, .55, .84, gum)):          # fold under the eye, closed mouth: two thick lips
        q = arc(x0, z, sag, .10); line(c, [(*q[0], 0)]+[(*p, R*(.62+.38*sin(pi*(i+1)/8))) for i, p in enumerate(q[1:-1])]+[(*q[-1], 0)], Z, 11, 3)
    q = arc(3.9, 2.95, .72, .52); line('2a0c10', [(*q[0], 0)]+[(*p, .20) for p in q[1:-1]]+[(*q[-1], 0)], Z, 7, 3)
    c = k.front(0, 6.35)+Y*.75; eye(c, (0, -1, .10), 1.65, 1, 'f6ecd4', blend(gum, 'c02040', .3), '16080a', stem, stemd, steml, slope=0., open_=.50, under=-.50, size=(.60, .50, .26), drop=.05, lid_group='Lid1')
    for z, sag, R in ((7.85, -.65, .50), (5.25, .40, .36)): q = arc(2.3, z, sag, .12, 7); line(blend(stem, steml, .35), [(*q[0], 0)]+[(*p, R) for p in q[1:-1]]+[(*q[-1], 0)], Z, 9, 3)
    # cap
    sculpt.group = 'Cap'; n_ = 56; prof = [(0, 31.0), (1.4, 30.8), (2.7, 30.0), (3.5, 28.6), (4.0, 26.8), (4.7, 25.0), (5.8, 23.5), (7.0, 22.4), (7.75, 21.3), (7.7, 20.3), (6.9, 19.7)]; prof = [tuple(q) for q in sculpt.spline([(a, 0, b) for a, b in prof], 3)]; prof = [(max(0, q[0]), q[2]) for q in prof]; und = [(6.9, 19.7), (5.6, 19.9), (3.8, 20.5), (1.8, 20.9), (0, 20.9)]
    f_ = lambda q, z, t: V((q*sin(t)*(1+.04*sin(3*t+1)*(z < 27)), -q*cos(t)*(1+.03*cos(4*t))-.3-.10*(z-20), z+.32*sin(3*t+.6)*(q/7.7)**2))
    sculpt.mesh.surface([[sculpt.vertex(f_(q, z, tau*j/n_), cap, .74+.26*(z-19)/12) for j in range(n_)] if q else [sculpt.vertex(f_(0, z, 0), cap)] for q, z in prof]); sculpt.mesh.surface([[sculpt.vertex(f_(q, z, tau*j/n_), capd, .78 if j % 2 else .5) for j in range(n_)] if q else [sculpt.vertex(f_(0, z, 0), capd)] for q, z in und])
    def on(u, t): u *= 3; i = min(int(u), len(prof)-2); a, b = prof[i], prof[i+1]; return f_(a[0]+(b[0]-a[0])*(u-i), a[1]+(b[1]-a[1])*(u-i), t)
    for u, t, a, b in ((1.6, .5, 1.2, .55), (3.2, -.7, 1.25, .55), (4.3, .25, 1.5, .55), (3.6, 1.7, 1.2, .6), (5.7, -.75, 1.35, .6), (5.8, .55, 1.4, .55), (5.2, 2.5, 1.5, .7), (6.8, 1.45, 1.5, .65), (7.4, 2.35, 1.4, .6), (3.0, 3.5, 1.3, .6), (5.4, 3.9, 1.6, .7), (7.2, 3.3, 1.5, .65), (6.4, 4.75, 1.5, .7), (4.2, 5.0, 1.0, .5), (7.7, 4.2, 1.2, .5), (7.7, .95, 1.1, .45)):
        p = on(u, t); e = .05; tu = on(u+e, t)-on(u-e, t); tt = on(u, t+e)-on(u, t-e); n = tt.cross(tu); n = n if n.dot(p-V((0, 0, 22))) > 0 else -n; egg(spot, p-n.normalized()*.06, (a, b, .24), lay(n, tt), 16, 7)
    # mouth: the rim of the cap is the upper lip
    q = [V((6.6*sin(t)*.72, -6.1*cos(t)-1.5, 20.35+.50*cos(5.2*t)+(1.1 if abs(t) > 1.05 else 0))) for t in (-1.2+2.4*i/12 for i in range(13))]
    line(gum, [(*q[0], 0)]+[(*p, .66, .85) for p in q[1:-1]]+[(*q[-1], 0)], Z, 13, 3); egg('2a0c10', (0, -4.0, 18.5), (3.6, 3.0, 1.75), n=24, r=12)
    tooth = lambda i, x, z, L, sg, R: spike('f6ecd0', V((x, -7.45+.20*x*x, z)), V((.22*sin(3*i+sg), -.10, sg)), R, L, 9, sink=.7)
    for i, (x, L, R) in enumerate(((-3.2, 1.3, .42), (-2.35, 2.0, .50), (-1.45, 1.3, .44), (-.6, 1.9, .48), (.3, 1.4, .44), (1.2, 2.3, .54), (2.15, 1.4, .46), (3.0, 1.7, .42))): tooth(i, x, 19.75, L, -1, R)
    j_ = clay('Jaw', gum, [(0, -4.2, 16.3, 3.3, 3.2, 1.35), (0, -1.6, 17.0, 2.7, 2.4, 1.7), [(-3.7, -3.4, 17.5, .80), (-3.6, -3.3, 17.5, .80)]], .16, 1, 2600)             # smooth: no bulges under the lip (user)
    sculpt.group = 'Jaw'; line(gum, [(-3.9, -2.2, 17.8, 0)]+[(3.75*sin(t), -3.0-4.7*cos(t)**.8, 17.35-.55*cos(t)+.12*cos(3*t), .78, .82) for t in (-1.45+2.9*i/12 for i in range(13))]+[(3.9, -2.2, 17.8, 0)], Z, 14, 3); egg('5a1420', (0, -4.4, 16.9), (3.2, 3.0, .75), n=22, r=10)
    for i, (x, L, R) in enumerate(((-2.8, 1.6, .44), (-1.9, 1.2, .42), (-1.0, 1.7, .48), (-.1, 1.1, .42), (.8, 1.5, .46), (1.65, 1.2, .42), (2.6, 1.7, .46))): tooth(i, x, 17.1, L, 1, R)
    # TWO hands he stands on (user), the body hangs free between them
    up = .9; sculpt.mesh.coords[:] = [V(q)+Z*up for q in sculpt.mesh.coords]; way = [q+Z*up for q in way]; fk.EYES[1] = (V(fk.EYES[1][0])+Z*up, *fk.EYES[1][1:])
    leafl = blend(leaf, 'ffffff', .18)
    for a, kk in ((-1.12, 1.35), (1.12, 1.35)):
        q = V((sin(a), -cos(a), 0)); turn = lambda b: V((sin(a+b), -cos(a+b), 0)); sculpt.group = 'Leaf'
        with Skin(.13, 4, 1500):
            limb(leaf, [(*(q*3.2+Z*3.4), 1.7), (*(q*5.2+Z*3.0), 1.25), (*(q*6.5+Z*1.7), 1.2)], 14); pa = q*6.8+Z*1.15; egg(leaf, pa, (1.5, 1.5, .95), n=16, r=10)
            tips = [(pa+turn(b)*L*kk+Z*(-.62), turn(b)) for b, L in ((-1.15, 2.1), (-.42, 2.9), (.15, 3.0), (.75, 2.6))]
            for (tip, dd) in tips: limb(leafl, [(*(pa+dd*.6), .68), (*(pa+(tip-pa)*.55+Z*.70), .66), (*tip, .48)], 11, 3)
        sculpt.group = 'Leaf'
        for tip, dd in tips: spike(capd, tip+dd*.15+Z*.08, dd-Z*.10, .40, 1.25, 8)
    B = [('Foot', V((0, 0, 0)), V((0, 0, 2)), None)]+[('S%d' % i, way[i], way[i+1], 'Foot' if i == 0 else 'S%d' % (i-1)) for i in range(5)]+[('Cap', way[5], way[5]+Z*8, 'S4'), ('Jaw', V((0, -1.2, 18.6)), V((0, -7, 17.4)), 'Cap'), ('Lid.L', V(fk.EYES[1][0]), V(fk.EYES[1][0])+fk.EYES[1][1], 'S0')]
    e0, u0 = V(fk.EYES[1][0]), fk.EYES[1][1].copy()
    def w(g, p):
        if g in ('Leaf', 'Cap', 'Jaw'): return {{'Leaf': 'Foot'}.get(g, g): 1}
        if g == 'Lid1': return {'Lid.L': 1}
        if g.startswith('Eye'): return {'S0': 1}
        u = max(0, min(4.99, 5*(p.z-2.8)/17))*(1-(1-step(-3.6, -1.2, p.y))*(1-step(8, 12, p.z)))*step(4, 10, p.z); i = int(u); k_ = u-i; return {'S%d' % i: 1-k_, 'S%d' % min(4, i+1): k_}
    info['face'] = (0, -4, 18); info['like'] = (38, 12); info['facew'] = 24; c = Creature(name, F, B, w)
    def go_(b, cap_=(0, 0, 0), sq=0., shift=(0, 0, 0), side=0., jaw=0., lid=0.):
        L = {'S%d' % i: rx(b)@ry(side) for i in range(5)}; L['S0'] = I(0, 0, -sq)@L['S0']; L['Foot'] = I(*shift); L['Cap'] = turn3(cap_); L['Jaw'] = rx(-jaw); L['Lid.L'] = M.Rotation(.75*lid, 4, u0); return c.pose(L)
    def stand(f): a = tau*f/120; return go_(.020*sin(a), (.05*sin(a-.8), .05*sin(2*a), .08*sin(a)), .25*sin(a)**2, side=.012*sin(a+.5), jaw=.05-.05*cos(2*a), lid=blink(f, (38, 88)))
    def hop(f): u = f/48; air = max(0, sin(pi*(u-.30)/.45)) if .30 < u < .75 else 0; cr = exp(-((u-.18)/.10)**2)+.8*exp(-((u-.84)/.08)**2); return go_(.07*cr-.05*air, (.16*cr-.14*air, 0, 0), .9*cr, (0, 0, 3.6*air), .02*sin(tau*u), .16*air)
    def waddle(f):                                        # user 2026-12-24: 'huepfen zu viel ... vielleicht muessen sie watscheln, weil keine Beine': like a penguin from one side of its foot to the other, never off the ground; the cap swings after
        a = tau*f/48; s_ = sin(a); lift = abs(cos(a)); roll = .17*s_; L = {'S%d' % i: rx(.015)@ry(-.030*sin(a-.35*i)) for i in range(5)}; L['S0'] = I(0, 0, -.35*(1-lift))@L['S0']
        L['Foot'] = I(-1.1*s_, 0, 0)@M.Rotation(.20*cos(a), 4, 'Z')@I(3.4*(1 if s_ > 0 else -1), 0, 0)@ry(roll)@I(-3.4*(1 if s_ > 0 else -1), 0, 0); L['Cap'] = turn3((.04*sin(2*a), -.10*sin(a-1.1), -.10*cos(a))); L['Jaw'] = rx(-(.05+.04*sin(2*a))); L['Lid.L'] = M.Rotation(0, 4, u0); return c.pose(L)
    def bite(f): b = step(0, 18, f)*(1-step(26, 32, f)); o = step(26, 32, f)*(1-step(42, 66, f)); return go_(-.11*b+.19*o, (-.25*b+.28*o, 0, 0), .6*b, jaw=.55*b-.02*o)
    def spore(f):                                         # draws itself together, shakes, throws the cap up: the spores fly (original state $22, pose $300 / $400 every four passes)
        b = step(0, 14, f)*(1-step(18, 23, f)); o = step(18, 23, f)*(1-step(48, 66, f)); q = o*sin(f*pi/4); return go_(.05*b, (.30*b-.22*o, 0, .16*q), 2.2*b-.5*o, (0, 0, 0), .045*q, .10*b+.35*o, .8*b)
    ship(c, [('Stand', 120, stand), ('Walk', 48, waddle), ('Spore', 66, spore), ('Hit', 26, lambda f: go_(-.10*sin(pi*f/26), (-.2*sin(pi*f/26), .15*sin(f*.8)*sin(pi*f/26), 0), .5*sin(pi*f/26), jaw=.25*sin(pi*f/26), lid=sin(pi*f/26))), ('Attack', 66, bite)], size=(280, 320), width=42, marks=dict(hit_at=31/60), pictures=[('a', 'Stand', 0, -28, 10), ('b', 'Stand', 40, 150, 14), ('c', 'Walk', 25, 60, 8), ('d0', 'Attack', 20, 60, 10), ('d1', 'Attack', 33, 60, 10)])


# ---- WORM (types 7 to 9): neck bent like a swan's, smooth segments with one coloured sleeve, face of a caricature: bulging eyes with heavy lids, long hooked nose, wide grin, big chin, shock of black hair ---------------------
def worm(name, sk, skl, skd, green, earth, earthd, hair):
    bpy.ops.wm.read_factory_settings(use_empty=True); sculpt.start(); rnd = random.Random(6)
    way = [V(q) for q in ((0, 0, -9), (0, 0, -4), (0, -.7, 1), (0, -1.0, 5.6), (0, .8, 10.2), (0, 3.6, 14.4), (0, 5.4, 19.0), (0, 3.6, 23.0), (0, -1.4, 23.6))]
    S_ = [V(q) for q in sculpt.spline(way, 24)]; run = [0.]
    for a, b in zip(S_, S_[1:]): run.append(run[-1]+(b-a).length)
    def at(s):
        i = max(0, min(len(S_)-2, next((q for q in range(len(run)-1) if run[q+1] >= s), len(S_)-2))); u = (s-run[i])/max(1e-6, run[i+1]-run[i]); return S_[i].lerp(S_[i+1], u), (S_[min(len(S_)-1, i+2)]-S_[max(0, i-1)]).normalized()
    R = lambda s: 2.95-.45*step(.35, .8, s/run[-1])-.45*step(.84, 1, s/run[-1]); sculpt.group = 'Body'; s = 0.; b0 = run[24*5]+.4; cuts = []; band = False
    while s < run[-1]-.3:
        L = 1.62
        if not band and s+L > b0: L = 4.3; band = True; cuts.append((s, s+L, green))
        else: cuts.append((s, min(run[-1], s+L), sk if len(cuts) % 2 else blend(sk, skl, .55)))
        s += L
    for a, b, c in cuts:
        rows = []; k_ = 1.05 if c == green else 1.; m = 9 if c == green else 6
        for i in range(m+1):
            u = i/m; p, d = at(a+(b-a)*u); e = min(u, 1-u)*(b-a); r_ = R(a)*k_*(1-.13*max(0, 1-e/.34)**2); v = X.cross(d); rows.append([sculpt.vertex(p+X*cos(t)*r_+v*sin(t)*r_, c, .97) for t in (tau*j/30 for j in range(30))])
        sculpt.mesh.surface(rows)
    limb(skd, [(*p, 1.95) for p in way[:-1]], 16, 4)
    O = V((0, -4.6, 22.3)); P = lambda x, y, z: tuple(O+V((x, y, z)))
    face = clay('Head', sk, [(*P(0, .2, .5), 2.9, 3.2, 3.0), (*P(0, 3.0, 1.2), 2.2, 2.4, 2.2), ('s', *P(1.72, -2.35, 1.50), 1.68, 1.75, 2.0, (0, .30, 0)), (*P(0, -1.9, -1.9), 2.3, 1.9, 1.5), ('s', *P(1.95, -1.5, -1.0), 1.25, 1.35, 1.15), ('s', [(*P(2.3, .3, -1.6), 1.1), (*P(1.9, -1.6, -3.4), 1.05), (*P(.6, -3.0, -4.3), 1.1)]), (*P(0, -3.0, -4.5), 1.5, 1.35, 1.25), ('s', *P(.75, -3.9, -4.7), .85, .8, .9),
                             [(*P(0, -2.2, 1.0), .75), (*P(0, -4.0, .55), .95), (*P(0, -5.8, -.15), .92), (*P(0, -7.1, -1.2), .62), (*P(0, -7.7, -2.5), .20)], ('s', *P(.8, -3.7, -.5), .72, .85, .6)], .13, 4, 5200)
    sculpt.group = 'Head'; n = 15                         # wide grin, seated on the face
    X_ = [-2.35+4.7*i/(n-1) for i in range(n)]; up = lambda x: O.z-2.25+.30*x*x*.62; lo = lambda x: O.z-3.75+.42*x*x*.86
    under = lambda x, z: face.hit((x, O.y-5.3, z), Y)[0]-Y*.07          # from behind the nose
    A = [under(x, up(x)) for x in X_]; B_ = [under(x, min(lo(x), up(x)-.02)) for x in X_]
    patch('2a0c0a', [[a.lerp(b, v)+Y*.05*sin(pi*v) for a, b in zip(A, B_)] for v in (i/6 for i in range(7))])
    for row, s_, z in ((A, -1, .42), (B_, 1, .34)):
        for i in range(2, n-2): egg('f4ecd0', row[i]+V((0, -.05, s_*z)), (.19, .14, z*(1-.30*abs(i-7)/7)), n=9, r=6)
    for row in (A, B_): line(skd, [(*row[0], 0)]+[(*(p+Y*.05), .11) for p in row[1:-1]]+[(*row[-1], 0)], Z, 7, 3)          # no lips (user): the mouth is a cut in the skin
    for s in sides:
        line(skd, [(*face.front(s*1.2, O.z-.9, .0), 0), (*face.front(s*2.35, O.z-1.45, .02), .11), (*face.front(s*2.75, O.z-2.3, .02), .10), (*face.front(s*2.55, O.z-3.1, .0), 0)], Y, 6, 4)          # fold from the nose round the grin
        egg('3a1a10', P(s*.62, -4.25, -.98), (.24, .30, .14), n=9, r=6)
        sculpt.group = 'Head'; line(sk, [(*P(s*2.5, .4, -.7), 0), (*P(s*2.9, .5, -.5), .75, .45), (*P(s*3.5, 1.1, .5), .62, .38), (*P(s*3.9, 1.7, 1.5), 0)], X, 11, 4); line(skd, [(*P(s*3.05, .15, -.2), 0), (*P(s*3.4, .6, .5), .22, .16), (*P(s*3.7, 1.2, 1.1), 0)], X, 7, 3)
    # eyes of the drawing: two great swollen lids (melted into the face above), the eye itself is only a slit at their lower edge
    sculpt.group = 'Head'
    for s in sides:
        n = 13; T_ = [-1+2*i/(n-1) for i in range(n)]; cz = O.z+1.42; on_ = lambda x, z, l: face.hit((s*x, O.y-20, z), Y)[0]-Y*l
        zu = lambda t: cz-.42+.22*t+.20*(1-t*t); zl = lambda t: zu(t)-1.0*max(0, 1-t*t)**.6; xx = lambda t: 2.12+1.02*t
        U = [on_(xx(t), zu(t), .03) for t in T_]; L_ = [on_(xx(t), zl(t), .03) for t in T_]
        patch('f8f0d0', [[a.lerp(b, v) for a, b in zip(U, L_)][::s] for v in (0, .25, .5, .75, 1)]); q = on_(xx(-.25), zu(-.25)-.34, .03); egg('140a08', q, (.36, .10, .38), n=16, r=9)
        line(blend(sk, skd, .22), [(*U[0], 0)]+[(*(p-Y*.05+Z*.07), .19) for p in U[1:-1]]+[(*U[-1], 0)], Z, 9, 3); line(blend(sk, skl, .4), [(*L_[0], 0)]+[(*(p-Y*.0-Z*.06), .15) for p in L_[1:-1]]+[(*L_[-1], 0)], Z, 9, 3)
        for dz, w_, k_ in ((.72, .045, .80),): line(skd, [(*on_(xx(t*k_), zu(t)+dz+(.20*(1-t*t) if dz > 0 else -.22*(1-t*t)), .0), 0 if abs(t) == 1 else w_) for t in (-1, -.6, -.2, .2, .6, 1)], Z, 6, 3)          # crease of the lid, bag below
    sculpt.group = 'Hair'
    for i in range(46):
        u = (i+.5)/46; t = i*2.39996; q = 2.55*sqrt(u); x, y = q*sin(t)*.98, -q*cos(t)*1.12+.55; h = face.tree.ray_cast(V((x, O.y+y, 60)), -Z)[0]
        if h is None: continue
        spike(hair, h, V((x*.30+rnd.uniform(-.25, .25), .30+.16*y+rnd.uniform(-.2, .25), 1)), .72, 2.3+1.5*rnd.random()-.35*q, 8, V((x*.12, .9, -.2)), .5, .8)
    sculpt.group = 'Mound'                                # broken earth stays on the ground
    rows = [[sculpt.vertex(V((0, 0, 1.6)), earthd, .5)]]
    for q, z in ((2.9, 1.6), (3.6, 2.4), (4.6, 2.0), (6.0, .9), (7.2, .0)): rows.append([sculpt.vertex(V((q*sin(t)*(1+.08*sin(5*t)), -q*cos(t)*(1+.08*cos(4*t)), z*(1+.18*sin(7*t+q)))), earth, .8+.2*z/2.5) for t in (tau*j/40 for j in range(40))])
    sculpt.mesh.surface(rows)
    for i in range(11):                                   # clods pushed up around the hole, edged as in the drawing
        t = tau*(i+.35*rnd.random())/11; q = 4.5+.8*rnd.random(); a = V((sin(t), -cos(t), 0)); b = V((-a.y, a.x, 0)); W, D, Hh = 1.25+.5*rnd.random(), 1.0+.3*rnd.random(), 1.2+.8*rnd.random(); up_ = (Z+a*.35).normalized(); c0 = a*q+Z*.9
        ringq = [(-1, -.7), (-.2, -1), (.8, -.8), (1, .3), (.3, 1), (-.8, .8)]; low = [c0+b*x*W+a*y*D-Z*.9 for x, y in ringq]; mid = [c0+b*x*W*1.03+a*y*D*1.03+up_*Hh*.55 for x, y in ringq]; top = [c0+b*x*W*.74+a*y*D*.74+up_*Hh for x, y in ringq]
        tint = (earth, earthd)[i % 2]; sculpt.mesh.surface([[sculpt.vertex(p, tint, g) for p in r_] for r_, g in ((low, .7), (mid, .92), (top, 1.))]+[[sculpt.vertex(sum(top, V())/6+up_*.08, tint, 1.)]])
    for i in range(16): t = rnd.random()*tau; q = 5.8+2.2*rnd.random(); r_ = .28+.35*rnd.random(); egg((earth, earthd)[i % 2], (q*sin(t), -q*cos(t), r_*.5+max(0, .8-.5*(q-5.8))), (r_, r_*.9, r_*.7), (rnd.random(), rnd.random(), 0), 8, 5)
    B = [('B%d' % i, way[i], way[i+1], 'B%d' % (i-1) if i else None) for i in range(8)]+[('Mound', V((0, 0, 0)), V((0, 0, 2)), None)]
    def w(g, p):
        if g == 'Mound': return {'Mound': 1}
        if g != 'Body': return {'B7': 1}
        j = min(range(0, len(S_), 3), key=lambda q: (V((0, p.y, p.z))-S_[q]).length); i = min(7, j//24); u = (j-24*i)/24; o = max(0, min(7, i+1 if u > .5 else i-1)); k = abs(u-.5); return {'B%d' % i: 1-k, 'B%d' % o: k} if o != i else {'B%d' % i: 1}
    info['face'] = tuple(O+V((0, -1, 0))); info['facew'] = 15; info['like'] = (-38, 8); c = Creature(name, F, B, w, {'Body': .55, 'Head': .7})
    def done(bend, down=0., lid=0.):
        L = {'B%d' % i: turn3(b) for i, b in enumerate(bend)}; L['B0'] = I(0, 0, -down)@L['B0']; return c.pose(L)
    def stand(f, k=1.): a = tau*f/120; return done([(0, 0, 0)]*2+[(.05*k*sin(a-.4*i), .07*k*sin(a-.45*i+1), 0) for i in range(5)]+[(-.12*k*sin(a-2), .05*sin(a), .12*sin(a))], .5*sin(a)**2, blink(f, (40, 92)))
    def up_(f): d = 1-step(0, 26, f); a = f*.5; return done([(0, 0, 0)]*2+[(.05*sin(a-.5*i)*d, .06*sin(a-.5*i)*d, 0) for i in range(4)]+[(.30*d, 0, 0), (.25*d, 0, 0)], 31.*d-1.2*sin(pi*step(16, 34, f)))
    def bite(f):                                          # original: rears up (pose $300, 15 passes), then the head comes down over him (pose $400); it never spits (user 2026-12-26)
        b = step(0, 18, f)*(1-step(24, 30, f)); o = step(24, 30, f)*(1-step(42, 62, f)); return done([(0, 0, 0)]+[(-.06*b+.24*o, 0, 0)]+[(-.13*b+.20*o, 0, 0) for i in range(3)]+[(-.13*b+.06*o, 0, 0), (-.20*b-.10*o, 0, 0), (-.16*b-.34*o, 0, 0)], 0)
    ship(c, [('Stand', 120, stand), ('Come_Up', 40, up_), ('Go_Down', 40, lambda f: up_(40-f)), ('Hit', 24, lambda f: done([(0, 0, 0)]*2+[(-.10*sin(pi*f/24), .06*sin(f*.9)*sin(pi*f/24), 0) for i in range(6)], 0, 1)), ('Attack', 62, bite)], size=(260, 300), width=44, marks=dict(hit_at=30/60),
         pictures=[('a', 'Stand', 0, -28, 10), ('b', 'Stand', 40, 60, 10), ('c', 'Come_Up', 14, -28, 14), ('d0', 'Attack', 18, 60, 10), ('d1', 'Attack', 33, 60, 10)])


# ---- SKELETON (types 41 to 43): bent forward, great round skull over a small face, wide sabre, round shield half as wide as he is tall ------------------------------------------------------------------------------------------
def skull2(b, bl, bd, glow, o, k):
    """after the drawing: tall wide brain case, edged sockets close together, nose hole, open cheek arches, narrow jaw"""
    P = lambda x, y, z: o+V((x, y, z))*k
    sculpt.group = 'Head'
    with Skin(.11*k, 4, 2000):                           # a real skull, no ball (user): steep forehead, narrow temples, highest and widest behind the middle, the back of the head hangs out
        loft = [q for q in sculpt.spline([(-2.95, 0, .9, 0), (-2.72, 1.25, 1.0, 1.05), (-2.2, 1.95, 1.2, 1.95), (-1.2, 2.25, 1.45, 2.60), (.1, 2.48, 1.6, 2.98), (1.4, 2.78, 1.6, 3.02), (2.5, 2.72, 1.45, 2.68), (3.4, 2.15, 1.2, 2.02), (4.0, 1.25, 1.05, 1.15), (4.25, 0, 1.0, 0)], 3)]
        sculpt.mesh.surface([[sculpt.vertex(P(sin(t)*w_*(1-.10*max(0, -cos(t))), y, cz+cos(t)*h_), b) for t in (tau*i/36 for i in range(36))] if w_ > .02 else [sculpt.vertex(P(0, y, cz), b)] for y, w_, cz, h_ in loft])
        for s in sides: egg(b, P(s*1.95, 1.3, -.75), (.50*k, .70*k, .85*k), n=12, r=8)
    with Skin(.11*k, 3, 2400):
        egg(b, P(0, -1.6, .35), (2.1*k, 1.35*k, 1.2*k), n=20, r=12); egg(b, P(0, -1.75, -1.6), (1.35*k, 1.25*k, 1.25*k), n=18, r=12)
        line(b, [(*P(-2.5, -1.3, .75), 0), (*P(-1.5, -2.75, .95), .42*k), (*P(-.4, -3.0, .55), .36*k), (*P(.4, -3.0, .55), .36*k), (*P(1.5, -2.75, .95), .42*k), (*P(2.5, -1.3, .75), 0)], Z, 10, 3)
        for s in sides:
            egg(b, P(s*1.55, -2.0, -.95), (.75*k, .70*k, .42*k), n=12, r=8); line(b, [(*P(s*1.4, -2.2, -.95), 0), (*P(s*2.1, -1.6, -1.0), .30*k), (*P(s*2.6, -.3, -.7), .30*k), (*P(s*2.55, .8, -.3), 0)], Z, 9, 3); line(b, [(*P(s*2.2, -1.7, .6), 0), (*P(s*2.2, -1.75, 0), .30*k), (*P(s*1.95, -1.9, -.8), 0)], X, 8, 3)
        line(b, [(*P(0, -2.6, .7), 0), (*P(0, -3.05, .2), .30*k), (*P(0, -3.2, -.35), 0)], X, 8, 3)
    for s in sides:
        egg('120e0e', P(s*1.12, -2.25, -.05), (.84*k, .75*k, .66*k), (0, s*.22, s*.25), 16, 10); egg('120e0e', P(s*.27, -2.95, -.92), (.22*k, .32*k, .40*k), (0, s*.35, 0), 9, 6)
    sculpt.group = 'Glow'
    for s in sides: egg(glow, P(s*1.0, -2.90, -.08), (.21*k, .16*k, .21*k), n=10, r=7)
    sculpt.group = 'Head'
    for i in range(8): x = -.98+.28*i; egg(bl, P(x, -2.95+.42*x*x, -2.35), (.145*k, .15*k, .34*k), n=8, r=6)
    sculpt.group = 'Jaw'
    line(b, [(*P(-2.05, .2, -1.2), 0), (*P(-2.0, -.1, -2.0), .42*k, .30*k), (*P(-1.75, -.7, -3.0), .42*k, .34*k), (*P(-1.0, -2.3, -3.65), .46*k, .36*k), (*P(0, -2.9, -3.75), .52*k, .42*k), (*P(1.0, -2.3, -3.65), .46*k, .36*k), (*P(1.75, -.7, -3.0), .42*k, .34*k), (*P(2.0, -.1, -2.0), .42*k, .30*k), (*P(2.05, .2, -1.2), 0)], Z, 11, 3)
    for i in range(7): x = -.84+.28*i; egg(bl, P(x, -2.82+.42*x*x, -3.08), (.13*k, .14*k, .30*k), n=8, r=6)


def skeleton(name, b, bl, bd, brass, brassl, glow):
    start(hip=(1.9, .8, 12.8), knee=(3.1, -1.2, 7.4), ankle=(3.0, .9, 2.2), shoulder=(4.7, -.6, 20.4), elbow=(6.8, .8, 15.2), wrist=(7.0, -1.6, 10.4), neck=(0, -1.0, 21.8), waist=(0, .9, 15.0), hips=(0, .8, 13))
    spine = [V(q) for q in ((0, 1.0, 12.8), (0, 1.5, 15.0), (0, 1.7, 17.6), (0, 1.2, 20.0), (0, .1, 22.0), (0, -1.0, 23.8))]; S_ = [V(q) for q in sculpt.spline(spine, 3)]
    for i, p in enumerate(S_):
        d = (S_[min(i+1, len(S_)-1)]-S_[max(0, i-1)]).normalized(); sculpt.group = 'Body'; turned(b if i % 2 else bl, p, d, [(-.40, .0), (-.38, .74), (-.12, .56), (.12, .56), (.38, .76), (.40, 0)], 14, flat=.9); spike(bd, p+Y*.45, V((0, 1, -.45)), .26, 1.0, 7)
    for i in range(7):                                    # ribs, hang down to the front
        z = 20.7-.92*i; w = (2.3, 3.15, 3.6, 3.75, 3.6, 3.1, 2.4)[i]; d = (2.0, 2.7, 3.0, 3.0, 2.6, 1.7, .5)[i]; y0 = 1.5-.10*abs(i-3)
        for s in sides:
            q = [(s*.4, y0, z+.45, 0), (s*w*.55, y0+.5, z+.55, .36, .24), (s*w*.95, y0-.6, z+.15, .38, .24), (s*w, -.9, z-.45, .38, .24), (s*w*.78, -d*.86, z-1.0, .36, .24)]
            line(bl if i % 2 else b, q+([(s*.75, -d-.55, z-1.05, .30, .22), (s*.2, -d-.65, z-.9, 0)] if i < 5 else [(s*w*.45, -d*1.0-.3, z-1.35, 0)]), Z, 9, 4)
    line(b, [(0, -2.3, 21.2, 0), (0, -2.7, 20.7, .85, .32), (0, -3.3, 19.4, .52, .28), (0, -3.6, 17.4, .60, .28), (0, -3.5, 16.2, .34, .2), (0, -3.4, 15.7, 0)], X, 10, 3)
    for s in sides:
        sculpt.group = 'Body'
        line(b, [(s*.3, -2.4, 21.1, 0), (s*2.0, -2.5, 21.5, .34), (s*3.6, -1.3, 21.5, .36), (s*4.8, -.5, 21.0, .44), (s*5.1, -.4, 20.8, 0)], Z, 9, 3)                      # collar bone
        patch(b, [[V((s*(1.5+2.9*u*(1-v)+.5*v), 2.15-1.5*u*(1-.4*v)+.25*sin(pi*u), 21.0-4.2*v-.3*u)) for u in (q/6 for q in range(7))][::s] for v in (q/8 for q in range(9))]); patch(bd, [[V((s*(1.5+2.9*u*(1-v)+.5*v), 1.9-1.5*u*(1-.4*v)+.25*sin(pi*u), 21.0-4.2*v-.3*u)) for u in (q/6 for q in range(7))][::-s] for v in (q/8 for q in range(9))])
        line(bl, [(s*1.5, 2.2, 20.3, 0), (s*3.0, 1.9, 20.7, .26), (s*4.5, .5, 21.0, .34), (s*4.9, -.2, 20.9, 0)], Z, 8, 3)                                                          # shoulder blade with its ridge
        wing = [[V((s*(.5+2.7*sin(pi*(.10+.62*u))*(.78+.22*v)), 1.9-2.7*u-.15*v, 12.0+3.0*v*(1-.35*u)-1.0*u*(1-v))) for u in (q/9 for q in range(10))] for v in (q/6 for q in range(7))]                       # hip bone: a bowl open to the front
        patch(b, [w_[::s] for w_ in wing]); patch(bd, [[p-V((s*.28, .1, 0)) for p in w_][::-s] for w_ in wing]); line(bl, [(*wing[-1][0], 0)]+[(*p, .34) for p in wing[-1][1:-1]]+[(*wing[-1][-1], 0)], Z, 9, 2)
        line(b, [(s*2.5, .6, 12.2, 0), (s*2.2, -.4, 11.9, .50, .42), (s*1.0, -1.1, 11.3, .38, .34), (0, -1.2, 11.2, .40, .34), (s*-.2, -1.2, 11.2, 0)], Z, 10, 3); line(b, [(s*2.3, .4, 11.9, 0), (s*1.8, .5, 10.8, .36), (s*1.0, -.2, 10.3, .34), (s*.6, -1.0, 11.0, 0)], X, 9, 3)
        H, K, A = [m_(J[q], s) for q in ('hip', 'knee', 'ankle')]
        def bone(g, p, q, r_, e_, bow=V((0, 0, 0))):
            sculpt.group = g; u = (q-p).normalized(); mid = p.lerp(q, .5)+bow; line(b, [(*(p-u*e_*.6), 0), (*p, e_), (*p.lerp(q, .13), r_*1.1), (*mid, r_*.82), (*p.lerp(q, .87), r_*1.1), (*q, e_), (*(q+u*e_*.6), 0)], Y if abs(u.y) < .8 else X, 12, 4)
            v = fk.across(u) if abs(u.x) > .8 else (X-u*X.dot(u)).normalized()
            for w_ in (-1, 1): egg(bl, q+v*w_*e_*.55, (e_*.62, e_*.75, e_*.62), n=11, r=8)          # double knob at the far end
        bone('Thigh_%d' % s, H, K, .56, .82, V((s*.15, -.35, 0))); bone('Shin_%d' % s, K, A, .48, .72); sculpt.group = 'Shin_%d' % s; egg(bl, K+V((0, -.95, .15)), (.66, .40, .74), n=12, r=8); line(b, [(*(K+V((s*.7, .4, -.6))), 0), (*(K+V((s*.95, .5, -1.3))), .24), (*(A+V((s*.85, .2, 1.0))), .20), (*(A+V((s*.7, .1, .1))), .34), (*(A+V((s*.7, .1, -.3))), 0)], Y, 8, 3)
        S, E, W = arm_path(s); bone('Upper_%d' % s, S, E, .50, .80); bone('Fore_%d' % s, E, W, .34, .56); sculpt.group = 'Fore_%d' % s; line(b, [(*(E+V((s*.55, .5, .3))), 0), (*(E+V((s*.62, .4, -.4))), .34), (*(E.lerp(W, .5)+V((s*.75, .1, 0))), .24), (*(W+V((s*.45, .2, .5))), .30), (*(W+V((s*.3, .1, 0))), 0)], Y, 8, 3)
        sculpt.group = 'Foot%d' % s; at = lambda x, y, z: V((A.x+s*.22*-y*.3+x, A.y+y, z))
        egg(b, at(0, 1.1, .85), (.72, 1.05, .78), n=12, r=8); egg(bl, at(0, -.2, 1.35), (.95, .95, .72), n=12, r=8)
        for j in range(4): x = -1.2+.8*j; line(b if j % 2 else bl, [(*at(x*.45, -.6, 1.25), 0), (*at(x*.6, -1.0, 1.1), .36), (*at(x*1.0, -2.7, .62), .27), (*at(x*1.1, -3.0, .58), .36), (*at(x*1.2, -3.9+.2*abs(x), .42), .24), (*at(x*1.24, -4.2+.2*abs(x), .40), .30), (*at(x*1.3, -5.0+.25*abs(x), .30), 0)], X, 8, 2)
    info['foot'] = True
    for g, q in (('Arm', 'elbow'), ('Leg', 'knee')):
        for s in sides: sculpt.group = '%s%d' % (g, s); egg(b, m_(J[q], s), (.3, .3, .3), n=8, r=5)
    info['hands'] = {}
    for s in sides:
        a, e, w = arm_path(s); n = '.L' if s > 0 else '.R'; f = (w-e).normalized(); th = V((-.25*s, -1, 0)); th = (th-f*th.dot(f)).normalized(); info['hands'][n] = (f, th)
        g = fk.fist(s, [a, e, w], th, V((s, 0, 0)), .34 if s < 0 else .10, 'Hand'+n, .66, b, bl)
        if s < 0: info['grip'] = g
    skull2(b, bl, bd, glow, V((0, -2.0, 25.4)), 1.0)
    sculpt.group = 'Shield'; a, e, w = arm_path(1); d = V((1, -.55, .05)).normalized(); c = e.lerp(w, .62)+d*1.9; dark = blend(brass, '20100a', .45)      # broad rim, sunken dark field with a raised emblem, boss of the sprite
    turned(blend(brass, brassl, .35), c, d, [(-.35, 0), (-.35, 4.0), (-.05, 5.0), (.30, 5.05), (.55, 4.7), (.55, 3.95), (.28, 3.75)], 44); turned(dark, c, d, [(.28, 3.78), (.62, 2.6), (.85, 1.3), (.9, 0)], 40); ring(brassl, c+d*.45, d, 4.95, .16, .16, 44, 8); ring(brassl, c+d*.50, d, 3.85, .15, .15, 40, 7); turned(brassl, c+d*.8, d, [(0, 1.45), (.45, 1.2), (.85, .55), (.95, 0)], 24)
    u_ = fk.across(d); v_ = d.cross(u_)
    for i in range(8): t = tau*i/8; q = u_*cos(t)+v_*sin(t); line(brass, [(*(c+d*.80+q*1.5), 0), (*(c+d*.72+q*2.0), .36, .22), (*(c+d*.50+q*3.0), .20, .18), (*(c+d*.40+q*3.6), 0)], d.cross(q), 8, 3)
    def sword(gr, d, kn):
        w = d.cross(kn).normalized(); at = lambda q, a=0, b_=0: gr+d*q+kn*a+w*b_
        sculpt.group = 'Hilt'; line('4a2a14', [(*at(-2.0), 0), (*at(-1.8), .33), (*at(1.0), .33), (*at(1.2), 0)], w, 10, 2); line(brass, [(*at(1.5, -2.3), 0), (*at(1.1, -1.9), .30), (*at(1.05, 0), .46), (*at(1.0, 1.9), .30), (*at(.6, 2.3), 0)], w, 10, 3); egg(brass, at(-2.2), (.55, .55, .55), n=11, r=8)
        curved(at, w, 15.5, 1.95, 8.4, 'd4d8de', '8e949c')
    r = finish(name, 'monsters', sword, dict(Shield='Fore.L', Jaw='Head'), {'Body': .8}, None, neck=(22.4, 1.5), wmetal={'Metal_': (.6, .3)}, blade=(0, 1, 0), arms_in=0.)
    mv = Moves(r, .22, ((-1.6, -5.4, -4.2), (-.15, -.30, 1), (-.8, .7, -.4)), 1.3, .2, 1.0, .35, l=tuple(r.L0['.L']+V((-1.4, -5.6, 5.0))), edge=(0, -1, .1), wide=.8, low=.9, head=-.05)
    # the thrust of the original (EnemyAI_Skeleton1 $1A937A state $22, pose $300): out of nowhere, arm and sabre in one line, the shield side far behind (user 2026-12-26: 'ihren ploetzlichen Ausfallschritt')
    fl = r.BASE['fl']; fr = r.BASE['fr']; F = (fl[0]+.3, fl[1]-6.6, 0, 0, 0); B_ = (fr[0]-.2, fr[1]+3.4, 0, -.2, 0); OUT = dict(g=(.6, -9.9, -1.9), d=(.05, -.90, .43), rp=(-.8, .3, -.6), chest=(.42, 0, .46), hip=(0, -2.6, -3.3), fl=F, fr=B_, edge=(.1, .5, -1), head=(-.34, 0, -.36), l=tuple(mv.l+V((1.6, 4.6, 1.4))))
    lunge = mv.keys('Lunge', [(0, {}, 's'), (7, dict(g=(-1.6, -3.6, -6.4), d=(.05, -.80, .60), chest=(.10, 0, -.34), hip=(0, 1.3, -1.5), edge=(.1, .2, -1), head=(-.04, 0, .24), l=tuple(mv.l+V((-.6, -1.2, 1.6)))), 's'), (13, OUT, 'i'), (30, dict(OUT, hip=(0, -3.7, -3.1)), 's'), (48, {}, 's')])
    mv.run([slash(mv, 1.), lunge, mv.hit()], (20, 31), marks=dict(hit_at=31/60)); blade_check(r); blade_check(r, 'Walk', 20); blade_check(r, 'Attack', 22); blade_check(r, 'Lunge', 13)
    for f in (0, 4, 7, 10, 13, 20, 30, 40):                # wrist: forearm against hand and against the blade
        r.show('Lunge', f+1); bpy.context.view_layer.update(); q = {n: r.rig.pose.bones[n].matrix@r.rig.data.bones[n].matrix_local.inverted() for n in ('Fore.R', 'Hand.R', 'Weapon')}
        S, E, W = r.arm['.R']; a = (q['Fore.R'].to_3x3()@(W-E)).normalized(); h = (q['Hand.R'].to_3x3()@info['hands']['.R'][0]).normalized(); b = (q['Weapon'].to_3x3()@r.hands['.R'][1]).normalized()
        print('WRIST', f, 'hand off the forearm %.0f, blade off the forearm %.0f' % (degrees(a.angle(h)), degrees(a.angle(b))), flush=True)


# ---- GIANT = 'Cyclops' of the manual (types 57 to 59): bent so far that the bald egg of a head hangs before the breast, shoulders above it, long pointed ears, wound shins, cuffs with spikes, loincloth, great wooden club -------------------
def giant(name, sk, skl, skd, cloth, clothd, brass, club, clubd):
    start(hip=(3.2, 1.6, 16.0), knee=(4.9, -1.4, 9.8), ankle=(4.8, 1.4, 3.4), shoulder=(8.7, -1.5, 31.2), elbow=(11.9, -.5, 24.8), wrist=(12.2, -3.4, 19.0), neck=(0, -4.2, 31.4), waist=(0, 1.1, 19.8), hips=(0, 1.6, 16.4))
    info['sole'] = 1.5
    k = clay('Body', sk, [(0, 1.6, 16.8, 4.6, 3.9, 3.4), (0, 1.2, 20.8, 4.8, 4.2, 4.4), (0, .8, 26.4, 6.6, 5.2, 5.2, (.22, 0, 0)), (0, .9, 30.0, 7.5, 5.1, 4.6, (.42, 0, 0)), ('s', 3.2, -4.2, 27.8, 3.8, 2.1, 2.7, (.25, 0, .15)), ('s', 1.6, -3.3, 23.0, 1.7, 1.1, 1.2), ('s', 1.6, -3.0, 20.7, 1.7, 1.1, 1.1), ('s', 1.55, -2.7, 18.7, 1.6, 1.0, 1.0),
                          ('s', [(4.6, 1.2, 29.4, 3.4), (4.0, 1.7, 25.4, 2.8), (2.9, 1.8, 21.0, 2.3)]),                 # one broad back that narrows to the waist (user: no hanging bulges)
                          ('s', [(.9, 1.2, 33.1, 2.7), (4.6, -.2, 33.1, 2.9), (8.1, -1.5, 32.0, 2.9)]), ('s', 3.9, 3.1, 30.2, 3.0, 2.0, 3.6, (.42, 0, .18)), [(0, 1.8, 32.4, 3.3), (0, -1.6, 33.7, 3.3), (0, -4.8, 33.8, 3.0)]], .22, 10, 6000)
    rnd = random.Random(5); sculpt.group = 'Body'         # dark blotches of the sprite
    def spot(tree, o, q, a, b):                           # patch of dark skin that follows the surface
        q = V(q).normalized(); u = fk.across(q); v = q.cross(u); w0 = rnd.random()*tau; rows = []
        for k_ in (1, .86, .5):
            row = []
            for i in range(20):
                t = tau*i/20; e = k_*(1+.13*sin(3*t+w0)); h = tree.ray_cast(V(o)+q*30+u*cos(t)*a*e+v*sin(t)*b*e, -q)[0]
                if h is None: return
                row.append(sculpt.vertex(h+q*(-.03 if k_ == 1 else .045), skd))
            rows.append(row)
        h = tree.ray_cast(V(o)+q*30, -q)[0]; sculpt.mesh.surface(rows+[[sculpt.vertex(h+q*.045, skd)]])
    for t, z, a, b in ((-1.0, 29.4, 1.2, .8), (1.25, 30.4, 1.3, .9), (.95, 22.6, 1.0, .7), (2.85, 31.0, 1.7, 1.1), (-2.45, 28.8, 1.3, 1.7), (2.55, 25.6, 1.2, .9), (-2.75, 22.8, 1.0, .8)): spot(k.tree, (0, 0, z), (sin(t), -cos(t), .25 if abs(t) > 2 else 0), a, b)
    for x0, z, sag in ((3.2, 25.2, .8),):          # folds of the belly under the breast
        q = [k.front(x0*(-1+2*i/8), z-sag*(1-(-1+2*i/8)**2), .02) for i in range(9)]; line(skd, [(*q[0], 0)]+[(*p, .13) for p in q[1:-1]]+[(*q[-1], 0)], Z, 7, 2)
    sculpt.group = 'Belt'
    for i, (z, w_, c) in enumerate(((18.6, .75, cloth), (17.7, .70, clothd), (16.9, .75, cloth))): line(c, [((5.1+.10*i)*sin(t), 1.4-(4.55+.08*i)*cos(t), z+.35*sin(2*t+i)-.45*cos(t), w_, .50) for t in (tau*j/36 for j in range(-1, 38))], Z, 10, 1)
    kilt(cloth, 17.2, 12.4, 6.2, 5.1, 1.6, jag=1.3, folds=9, dark=clothd, teeth=9)
    for sg, L in ((-1, 9.0), (1, 7.5)):                   # long tongue of cloth in front and behind, torn below
        sculpt.group = 'Flap_F' if sg < 0 else 'Flap_B'; g = [[V((x*(2.8-.45*v), 1.6+sg*(4.62+1.2*v*(1-v*.4)-1.15*x*x*(1-.35*v)+.24*sin(6*x+1)*v), 17.6-L*v*1.15-(1.1*abs(sin(5.5*x+.4))*v*v))) for x in (-1+2*j/20 for j in range(21))] for v in (i/12 for i in range(13))]
        patch(cloth, [q[::1 if sg < 0 else -1] for q in g], lambda a, b: .84+.16*sin(b*17)); patch(clothd, [[q-V((0, sg*.22, 0)) for q in w][::-1 if sg < 0 else 1] for w in g], lambda a, b: .7)
    legs(sk, (3.6, 3.2, 2.4, 2.2, 1.6), 'toes', 1.35, 4, blend(sk, 'fff0e0', .45), tris=1800, spread=.32, flat=.34)
    for s in sides:
        H, K, A = [m_(J[q], s) for q in ('hip', 'knee', 'ankle')]; sculpt.group = 'Shin_%d' % s; bandage((cloth, blend(cloth, clothd, .5), cloth, clothd), A+Z*.5, A.lerp(K, .62), 1.75, 2.12, 5, 3+s, .66, .34)
        a, e, w = arm_path(s); f = (w-e).normalized(); sculpt.group = 'Fore_%d' % s; ring(brass, w-f*1.1, f, 1.85, .62, .36, 26, 9); ring(blend(brass, '3a2008', .4), w-f*1.1, f, 1.98, .20, .30, 26, 8)
        for i in range(7): t = tau*i/7; u_ = fk.across(f); v_ = f.cross(u_); q = u_*cos(t)+v_*sin(t); spike(brass, w-f*1.1+q*2.1, q, .42, 1.35, 8)
        egg(skd, e.lerp(w, .35)+V((s*1.6, -.6, 0)), (.5, .8, .9), n=12, r=8)
        for i in range(4): pass
    arms(sk, (3.4, 2.9, 2.1, 2.45, 1.6), 'fist', 1.45, .80, blend(sk, 'fff0e0', .55), .95, 2400)
    n0 = len(sculpt.mesh.coords); O = V((0, -7.9, 33.3)); P = lambda x, y, z: tuple(O+V((x, y, z)))
    face = clay('Head', sk, [(*P(0, .4, 2.0), 3.35, 3.5, 3.9, (.22, 0, 0)), (*P(0, -.3, -1.2), 2.9, 2.5, 2.4), (*P(0, -1.1, -3.5), 1.80, 1.40, 1.35), ('s', [(*P(2.5, .4, -1.2), 1.0), (*P(1.9, -.4, -3.0), .95), (*P(.7, -1.3, -3.9), .95)]), [(*P(-2.9, -1.3, 1.05), .60), (*P(-1.5, -2.85, 1.85), .80), (*P(0, -3.25, 1.55), .86), (*P(1.5, -2.85, 1.85), .80), (*P(2.9, -1.3, 1.05), .60)], ('s', *P(1.9, -1.9, -1.5), 1.0, .85, .8), [(*P(0, -2.7, -1.35), .55), (*P(0, -3.35, -1.95), .85), (*P(0, -3.4, -2.2), .72)], ('s', *P(.8, -2.85, -2.2), .62, .60, .46), [(*P(0, 2.4, -.6), 2.7), (*P(0, 4.0, -.4), 2.8)]], .15, 4, 5200)
    sculpt.group = 'Head'
    fr = lambda x, z, l=.02: face.front(x, O.z+z, l)
    line('240e14', [(*fr(x, -3.25-.10*x*x), 0 if abs(x) == 1.7 else .15) for x in (-1.7, -1.1, -.4, .4, 1.1, 1.7)], Z, 7, 3); line(blend(sk, skd, .5), [(*fr(x, -3.62-.05*x*x, .04), 0 if abs(x) == 1.3 else .15) for x in (-1.3, -.7, 0, .7, 1.3)], Z, 8, 3)
    for s in sides:
        line(skd, [(*fr(s*.55, 3.2), 0), (*fr(s*.40, 2.6), .08), (*fr(s*.45, 2.1), 0)], X, 6, 3); line(skd, [(*fr(s*1.2, -2.0), 0), (*fr(s*1.85, -2.7), .07), (*fr(s*1.95, -3.4), 0)], Y, 6, 3); egg('240e14', fr(s*.55, -2.42, -.05), (.26, .2, .16), n=8, r=5)
        a, b_ = V(P(s*3.0, .6, -.9)), V(P(s*6.0, 2.0, 2.2)); line(sk, [(*(a-(b_-a)*.15), 0), (*a, 1.05, .45), (*(a.lerp(b_, .35)+Z*.15), 1.15, .40), (*(a.lerp(b_, .72)+Z*.10), .62, .28), (*b_, 0)], Z, 12, 4); line(skd, [(*(a+V((s*.15, -.40, .1))), 0), (*(a.lerp(b_, .35)+V((0, -.38, .15))), .60, .16), (*(a.lerp(b_, .75)+V((0, -.22, .1))), 0)], Z, 9, 3); ring(brass, a+V((s*.5, -.15, -1.35)), V((s, -.6, 0)), .72, .18, .18, 20, 7)
    for x, y, q in ((1.5, -.6, (.25, -.1, 1)), (-1.8, .5, (-.4, 0, 1)), (-.2, 2.8, (0, .7, 1))): spot(face.tree, O+V((x, y, 3.0)), q, 1.0, .75)
    sculpt.group = 'Eye1'; c = face.front(0, O.z+.10)+Y*.75          # a cyclops: ONE great eye (user)
    eye(c, (0, -1, .02), 1.62, 1, 'f6ead0', 'e8a020', '140a08', sk, skd, slope=0., open_=.34, under=-.56, size=(.56, .49, .24), drop=.06, lid_group='Lid1'); fk.EYES[-1] = fk.EYES[1]
    sculpt.group = 'Head'
    for z, sag in ((-1.62, .30),): line(blend(sk, skd, .5), [(*fr(x, z+sag*(x/1.5)**2, .02), 0 if abs(x) == 1.5 else .09) for x in (-1.5, -.9, -.3, .3, .9, 1.5)], Z, 7, 3)
    big = 1.22; at_ = O+V((0, 2.6, -1.0)); sculpt.mesh.coords[n0:] = [at_+(V(q)-at_)*big for q in sculpt.mesh.coords[n0:]]          # the head of the drawing is a third of the shoulders
    for s in sides: c, u, q = fk.EYES[s]; fk.EYES[s] = (at_+(V(c)-at_)*big, u, q*big)
    def weapon(gr, d, kn):
        sculpt.group = 'Club'; w = d.cross(kn).normalized(); at = lambda q, a=0, b=0: gr+d*q+kn*a+w*b; prof = [(-3.4, 0), (-3.3, .80), (-2.6, 1.15), (-1.9, .80), (2.0, .86), (5.4, 1.45), (10.0, 2.50), (14.2, 3.40), (17.4, 3.55), (19.6, 2.95), (20.9, 1.6), (21.2, 0)]
        P_ = [tuple(q) for q in sculpt.spline([(q, 0, r_) for q, r_ in prof], 3)]; u_ = kn; n_ = 36
        sculpt.mesh.surface([[sculpt.vertex(at(q, cos(t)*r_*(1+g), sin(t)*r_*(1+g)), club, .92+2.2*g) for t, g in ((tau*j/n_, .045*sin(7*tau*j/n_+.10*q)+.03*sin(12*tau*j/n_+.3*q)) for j in range(n_))] if r_ > .01 else [sculpt.vertex(at(q), club)] for q, _, r_ in P_])          # long grain of the wood
        gr_ = blend(club, clubd, .55); Rq = lambda q: next(a[2]+(b[2]-a[2])*(q-a[0])/max(1e-6, b[0]-a[0]) for a, b in zip(P_, P_[1:]) if b[0] >= q)
        for i in range(11): t = tau*i/11+.2; a, z = 3.9+2.4*sin(5*i)**2, 13.5+5.0*sin(3*i+1)**2; line(gr_, [(*at(q, cos(t+.10*sin(.5*q+i))*Rq(q), sin(t+.10*sin(.5*q+i))*Rq(q)), 0 if u in (0, 8) else .11) for u, q in ((u, a+(z-a)*u/8) for u in range(9))], d, 6, 2)          # long grain
        for q, t, r_ in ((9.4, .6, Rq(9.4)), (15.0, 2.9, Rq(15.0)), (12.6, 4.6, Rq(12.6))): v = kn*cos(t)+w*sin(t); egg(gr_, at(q)+v*r_*.98, (.85, .5, .22), lay(v, d), 14, 7); ring(club, at(q)+v*r_*1.0, v, .70, .16, .14, 16, 6, flat=.65, up=d)
        for q in (2.3, 2.9): ring(clubd, at(q), d, .98, .30, .18, 18, 7)
    def flaps(group, p):
        n = 'F' if group.endswith('F') else 'B'; a = 1-step(14.8, 17.2, p.z); return {'Hips': 1-a, 'Flap'+n: a}
    info['like'] = (25, 14); info['face'] = tuple(O); info['facew'] = 19
    r = finish(name, 'monsters', weapon, dict(Flap=flaps), {}, None, neck=(32.2, 3.2), extra=[('FlapF', V((0, -3.2, 16.6)), V((0, -4.4, 8)), 'Hips'), ('FlapB', V((0, 6.2, 16.6)), V((0, 7.2, 8)), 'Hips')])
    r.cloth = True
    mv = Moves(r, .08, (tuple(r.G0+V((-1.6, -.4, .4))), (-.22, -.90, -.38), tuple(r.P0['.R'])),          # the arm hangs, the club swings forward and down out of the fist
               1.6, 1.0, .9, .45, lambda m, c, f: flap(r, m, 16.6, -3.2, 6.2), l=tuple(r.L0['.L']+V((.4, -1.0, .8))), edge=(0, -.3, 1), wide=.9, head=.0, low=.6)
    A = slash(mv, 1.4, (16, 30, 40, 48, 78)); mv.run([A, mv.hit()], (28, 41), (320, 330), marks=dict(hit_at=40/60))


# ---- LIZARD MAN (types 26 to 28): bent, short blunt snout that points down, neck as thick as the head, rough scales from the nose to the shoulders, breast leather with straps to an iron ring, wound cloth, thick tail in a wide bow, broad sabre --------------
def lizard(name, sk, skl, skd, belly_, lea, leal, lead):
    start(hip=(2.8, 1.2, 13.6), knee=(4.3, -1.5, 8.2), ankle=(4.2, 1.4, 3), shoulder=(6.0, -2.4, 23), elbow=(8.7, -1.0, 17.0), wrist=(8.9, -3.8, 11.9), neck=(0, -4.6, 24.6), waist=(0, .8, 16.6), hips=(0, 1.2, 14)); iron = '8e929a'; info['sole'] = 1.2
    k = clay('Body', sk, [(0, 1.2, 14.2, 3.5, 3.1, 2.7), (0, .8, 17.2, 3.4, 2.9, 3.0), (0, -1.1, 21.2, 5.3, 3.9, 3.9, (.35, 0, 0)), (0, .5, 23.1, 4.9, 3.3, 2.8, (.45, 0, 0)), ('s', 2.3, -3.9, 21.6, 2.6, 1.6, 1.9, (.3, 0, .15)), ('s', [(2.4, -1.8, 24.5, 2.0), (5.7, -2.3, 23.3, 2.0)]), [(0, .2, 22.8, 3.5), (0, -1.6, 24.8, 3.7), (0, -4.0, 26.2, 3.5)]], tris=4600)          # the neck is as thick as the head
    sculpt.group = 'Body'
    for i in range(5): z = 18.6-1.05*i; line(belly_, [(*k.front(x*(1.9-.07*i), z-.12*abs(x), .04), 0 if abs(x) == 1 else .55, .16) for x in (-1, -.6, 0, .6, 1)], Z, 9, 3)
    sculpt.group = 'Harness'
    hit = lambda t, z, d: (lambda h: h+V((sin(t), -cos(t), 0))*d if h else V((sin(t)*4.6, -.8-cos(t)*3.6, z)))(k.tree.ray_cast(V((sin(t)*16, -.8-cos(t)*16, z)), V((-sin(t), cos(t), 0)))[0])
    rows = [[sculpt.vertex(hit(tau*j/40, z, d), c, g) for j in range(40)] for z, d, c, g in ((18.4, .05, lead, .6), (18.4, .42, lea, .82), (19.5, .46, lea, .87), (20.7, .46, lea, .92), (21.8, .46, lea, .96), (22.7, .42, lea, 1), (22.7, .05, lead, .6))]
    sculpt.mesh.surface(rows)
    line(leal, [(*hit(tau*j/40, 18.75, .55), .62, .26) for j in range(-1, 42)], Z, 10, 1); line(lead, [(*hit(tau*j/40, 22.65, .45), .24, .20) for j in range(-1, 42)], Z, 8, 1)
    for i in range(14): egg(iron, hit(tau*(i+.5)/14, 18.75, .80), (.22, .22, .22), n=8, r=6)
    c0 = hit(0, 20.9, .95)
    # back plate: leather up to the nape (sprite from behind), closed rim, one rivet at each upper corner; the scales of the neck end above it
    CB, TOP = V((0, -.6, 21.2)), radians(56)
    def on_back(q, th, lift):                             # q = 0 below .. 1 above, th = angle to the side
        low_ = q < .4; o = V((0, -.6, 18.6+2.6*q/.4)) if low_ else CB; ph = 0 if low_ else TOP*(q-.4)/.6; d = V((sin(th), cos(th)*cos(ph), cos(th)*sin(ph))); h = k.tree.ray_cast(o+d*24, -d)[0]
        return (h if h else o+d*4)+d*lift
    half = lambda q: radians(88-40*step(.25, 1, q)); nq, nt = 14, 22; grid = [[on_back(i/nq, half(i/nq)*(-1+2*j/nt), .66) for j in range(nt+1)] for i in range(nq+1)]
    for _ in range(3): grid = [[grid[i][j] if i in (0, nq) or j in (0, nt) else (grid[i][j]*2+(grid[i-1][j]+grid[i+1][j]+grid[i][j-1]+grid[i][j+1])*.5)/4 for j in range(nt+1)] for i in range(nq+1)]          # leather bridges the furrows
    patch(lea, [q[::-1] for q in grid], lambda a, b: .80+.20*a)
    edge = [q[0] for q in grid]+grid[-1][1:-1]+[q[-1] for q in grid[::-1]]; line(leal, [(*edge[0], 0)]+[(*q, .40, .34) for q in edge[1:-1]]+[(*edge[-1], 0)], Y, 9, 2)
    line(lead, [(*on_back(.02, 0, .60), 0)]+[(*(on_back(q, 0, .72)), .16) for q in (.12, .3, .5, .7, .88)]+[(*on_back(.97, 0, .60), 0)], X, 7, 4)          # seam
    for s in sides:                                       # straps from the ring over the shoulders, riveted on the back plate
        q = [(c0+V((s*.75, .30, .45)), 0)]
        for i in range(9):
            a = .42+1.45*i/8; x = s*(1.6+2.5*sin(min(pi/2, a*.95))); o = V((x, -.4, 20.6)); v = V((0, -cos(a), sin(a))); h = k.tree.ray_cast(o+v*30, -v)[0]
            if h: q.append((h+v*(.62 if h.z < 22.8 else .24), .62))
        for u, l_ in ((.93, .80), (.78, .98), (.66, .98)): q.append((on_back(u, s*half(u)*.80, l_), .62))
        q.append((on_back(.60, s*half(.6)*.80, .8), 0)); line(leal, [(*p, w_, .24) for p, w_ in q], X, 10, 3); c = on_back(.72, s*half(.72)*.80, 1.22); d = (c-CB).normalized(); turned(iron, c, d, [(-.2, .62), (.05, .60), (.28, .38), (.36, 0)], 18)
    line(leal, [(*(c0+V((0, .15, -.8))), 0), (*(c0+V((0, .15, -1.1))), .55, .22), (*hit(0, 18.9, .75), .55, .22), (*hit(0, 18.3, .6), 0)], X, 9, 2); ring(iron, c0, V((0, -1, .15)), 1.0, .20, .20, 26, 9)
    sculpt.group = 'Belt'
    for i, (z, w_, c) in enumerate(((16.0, .72, leal), (15.1, .70, blend(leal, lead, .35)), (14.2, .74, leal), (13.3, .66, blend(leal, lead, .3)))): line(c, [((4.05+.22*i)*sin(t), 1.0-(3.55+.20*i)*cos(t), z+.45*sin(t+.8*i)-.30*cos(2*t+i), w_, .46) for t in (tau*j/36 for j in range(-1, 38))], Z, 10, 1)          # cloth wound round the hips
    kilt(leal, 14.2, 9.2, 5.5, 4.6, 1.15, jag=.9, folds=8, dark=lead, teeth=7)
    legs(sk, (2.7, 2.4, 1.75, 1.7, 1.15), 'toes', 1.1, 3, 'e6dcc0', spread=.30, flat=.24)
    wrap = (leal, blend(leal, lead, .30), leal, blend(leal, 'fff0d8', .25))
    for s in sides:
        H, K, A = [m_(J[q], s) for q in ('hip', 'knee', 'ankle')]; sculpt.group = 'Shin_%d' % s; bandage(wrap, A+Z*.4, A.lerp(K, .60), 1.38, 1.72, 5, 5+s, .58, .32)
        a, e, w = arm_path(s); f = (w-e).normalized(); sculpt.group = 'Fore_%d' % s; bandage(wrap, w-f*1.0, w-f*3.1, 1.22, 1.44, 4, 8+s, .50, .28)
    arms(sk, (2.2, 1.85, 1.45, 1.6, 1.08), 'fist', .98, .44, 'e6dcc0', .9)
    # head: a LIZARD, no crocodile (user: look at the head again): short blunt snout, dome of skull and neck in one bow, small eye under a heavy brow, light lower jaw whose edge runs up behind the eye (sprite)
    pale = blend(belly_, sk, .10)
    face = clay('Head', sk, [[(0, -2.6, 25.6, 3.55), (0, -5.0, 26.7, 3.35), (0, -7.4, 26.5, 2.85)], [(0, -7.4, 26.0, 2.7), (0, -9.4, 25.0, 2.25), (0, -11.0, 24.1, 1.82), (0, -11.9, 23.6, 1.55)], ('s', [(1.0, -10.2, 26.0, .62), (1.95, -9.2, 26.75, .80), (2.65, -7.6, 26.9, .78), (2.85, -6.0, 26.4, .55)]), ('s', 2.0, -6.4, 25.2, 1.45, 2.2, 1.7), ('s', .72, -12.3, 24.5, .60, .66, .48)], .14, 5, 4200)
    jaw = clay('Jaw', pale, [[(0, -4.6, 23.4, 2.3), (0, -7.2, 23.6, 2.05), (0, -9.4, 22.95, 1.70), (0, -11.0, 22.4, 1.32), (0, -11.6, 22.25, 1.10)], ('s', [(1.45, -8.6, 23.35, .55), (2.45, -6.6, 23.75, .58), (3.05, -4.9, 24.5, .55), (3.28, -3.9, 25.6, .40), (3.15, -3.6, 26.6, .18)])], .14, 4, 2400)
    sculpt.group = 'Head'
    side = lambda s, y, z, l=.03: (lambda h: (h+V((s*l, 0, 0))) if h else V((s*1.2, y, z)))(face.tree.ray_cast(V((s*20, y, z)), V((-s, 0, 0)))[0])
    for s in sides:
        q = [side(s, y, z) for y, z in ((-13.1, 23.05), (-12.2, 23.0), (-10.6, 23.35), (-8.8, 24.15), (-7.3, 24.55), (-6.0, 24.9))]; line('1c0c0a', [(*q[0], 0)]+[(*p, .13) for p in q[1:-1]]+[(*q[-1], 0)], Z, 7, 4)
        for y, z, L in ((-11.6, 23.12, .55), (-9.6, 23.80, .42)): spike('f4ecd4', side(s, y, z, -.08), V((s*.15, 0, -1)), .17, L, 7)
        egg('140c0a', V((s*.88, -12.72, 24.62)), (.22, .24, .17), (0, 0, s*.5), 9, 6)
    head_eyes(((2.15, 0, 26.0), .85, -.06, .72), on=face, deep=.42, ball='f2d23a', iris='e07a1a', pupil='100a06', lid=sk, rim='1c140c', slope=.38, open_=.20, under=-.5, size=(.62, .56, .22))
    # rough scales on the ridge of the nose, crown and neck, small and overlapping: dark band whose edge is only a little jagged
    def scale(c, p, n, t, w_, L, h_):
        n = V(n).normalized(); t = (V(t)-n*V(t).dot(n)).normalized(); b = n.cross(t); at = lambda x, y, z: V(p)+b*x*w_+t*y*L+n*z*h_
        ro = lambda k_, y0, z0, z1: [at(sin(q)*k_, y0-cos(q)*k_*.95, z0+(z1-z0)*(.5-.5*cos(q))) for q in (tau*i/10 for i in range(10))]          # rounded shield, flat in front, its hind edge a little raised
        sculpt.mesh.surface([[sculpt.vertex(q, c, g) for q in row] for row, g in ((ro(1., 0, -.9, -.5), .86), (ro(.92, .06, -.10, .75), .94), (ro(.55, .08, .30, 1.), 1.))]+[[sculpt.vertex(at(0, .10, .72), c, 1.)]])
    rnd = random.Random(4); path = [V(q) for q in sculpt.spline([(0, -11.7, 23.6), (0, -9.4, 24.9), (0, -7.0, 26.0), (0, -4.6, 26.0), (0, -1.8, 24.6), (0, .8, 22.0), (0, 1.6, 20.0)], 14)]; tones = (blend(sk, skd, .90), blend(sk, skd, .72), blend(skd, '14140c', .15), blend(sk, skd, .80)); rows_ = 25
    for i in range(rows_):
        u = (i+.4)/rows_; q = u*(len(path)-2); a = int(q); c = path[a].lerp(path[a+1], q-a); tg = (path[a+1]-path[a]).normalized(); up_ = X.cross(tg); up_ = up_ if up_.z > 0 else -up_; wide = .60+.50*step(.05, .32, u); m = 3+round(3*step(.04, .3, u))
        for j in range(-m, m+1):
            v = wide*(j+(.5 if i % 2 else 0))/m+rnd.uniform(-.03, .03)
            if abs(v) > wide: continue
            n = up_*cos(v)+X*sin(v); best = None
            for g, tr in (('Hair', face.tree), ('Mane', k.tree)):
                h = tr.ray_cast(c+n*12, -n)
                if h[0] and (best is None or (h[0]-c).dot(n) > (best[1]-c).dot(n)): best = (g, h[0], h[1])
            under = best and best[1].y > -.6 and atan2(best[1].z-CB.z, best[1].y-CB.y) < TOP+(.30 if j == 0 else .12)          # there lies the leather
            if not best or under or any((best[1]-V(fk.EYES[s][0])).length < 1.25 for s in sides): continue
            sculpt.group = best[0]; e = 1+.25*rnd.random()+.35*(j == 0)*(u > .15); L = (.52+.40*step(.04, .35, u))*e; scale(tones[(i*3+j*5) % 4], best[1], best[2].lerp(n, .4), tg, L*.95, L*1.2, .34*e*(.7+.5*step(.05, .3, u))*(1+.9*(j == 0)))
    # tail: thick, in a wide bow to his left, light below
    tp = [(0, 3.2, 14.2, 2.9), (.8, 6.2, 13.0, 2.85), (2.6, 9.6, 10.4, 2.6), (5.2, 12.2, 6.8, 2.3), (8.2, 12.4, 3.6, 1.85), (10.8, 10.6, 2.0, 1.4), (12.4, 8.2, 1.4, .9), (13.2, 6.2, 1.15, .28)]
    sculpt.group = 'Tail'; limb(sk, tp, 18, 4, Z); S_ = [V(q[:3]) for q in sculpt.spline([q[:3] for q in tp], 6)]
    sculpt.group = 'Shield'; a, e, w = arm_path(1); d = V((1, -.5, .05)).normalized(); c = e.lerp(w, .62)+d*1.9; u_ = fk.across(d); v_ = d.cross(u_)
    turned(lea, c, d, [(-.35, 0), (-.35, 3.6), (-.05, 4.4), (.30, 4.45), (.60, 3.9), (.95, 2.4), (1.2, 1.2), (1.25, 0)], 40); ring(leal, c+d*.18, d, 4.35, .42, .30, 42, 9); ring(leal, c+d*.88, d, 2.5, .16, .14, 34, 7); turned(iron, c+d*1.05, d, [(0, 1.35), (.45, 1.1), (.9, .5), (1.0, 0)], 22)
    for i in range(8): t = tau*i/8; egg(iron, c+d*.72+(u_*cos(t)+v_*sin(t))*3.4, (.28, .28, .28), n=9, r=6)
    def blade(gr, d, kn):
        w = d.cross(kn).normalized(); at = lambda q, a=0, b=0: gr+d*q+kn*a+w*b
        sculpt.group = 'Hilt'; line(lead, [(*at(-2.6), 0), (*at(-2.4), .46), (*at(1.7), .46), (*at(1.9), 0)], w, 10, 2); egg('c9a24a', at(-2.8), (.75, .75, .75), n=12, r=8); line('c9a24a', [(*at(2.0, -2.1), 0), (*at(1.75, -1.8), .36), (*at(1.65, 0), .50), (*at(1.6, 1.8), .36), (*at(1.3, 2.2), 0)], w, 9, 2)
        curved(at, w, 15.5, 2.35, 10.0, 'e4e8ec', '9aa0a8', 1.8)
    def tail(group, p):
        j = min(range(len(S_)), key=lambda q: (S_[q]-p).length)/6; a = step(.1, 1.2, j); b = step(2.2, 3.8, j); return {'Hips': 1-a, 'Tail1': a*(1-b), 'Tail2': a*b}
    info['like'] = (-32, 12); info['face'] = (0, -7.5, 25.2); info['facew'] = 15
    T1, T2 = V(tp[0][:3]), V(tp[3][:3])
    r = finish(name, 'monsters', blade, dict(Harness='Chest', Mane='Chest', Shield='Fore.L', Tail=tail), {}, None, neck=(25.6, 3.6), wmetal={'Metal_': (.6, .28)}, blade=(0, 1, 0), extra=[('Tail1', T1, V((3, 10, 10)), 'Hips'), ('Tail2', T2, V((11, 10, 2)), 'Tail1')])
    def more(m, clip, f):
        N = {'Stand': 180, 'Walk': r.w.CYCLE}.get(clip, 60); a = tau*f/N; q = .08 if clip == 'Walk' else .05; low_ = T(V((0, 0, -m['Hips'].to_translation().z)))
        m['Tail1'] = m['Hips']@pivot(T1, rz(q*1.4*sin(a))); m['Tail2'] = m['Tail1']@pivot(T2, rz(q*2.2*sin(a-.9))@rx(.02*sin(a)))
        p = m['Tail2']@V(tp[5][:3]); m['Tail2'] = T(V((0, 0, max(-1.5, min(2.5, tp[5][2]-r.rest_shift-p.z)))))@m['Tail2']           # its bow keeps lying on the ground
    mv = Moves(r, .12, ((-1.8, -5.4, -7.8), (.05, -.90, .22), (-.8, .7, -.4)), 1.1, .5, .9, .4, more, l=tuple(r.L0['.L']+V((-1.2, -4.6, 3.6))), edge=(0, -.3, -1), wide=.9, low=.8)
    A = mv.keys('Attack', [(0, {}, 's'), (14, dict(g=(-1.6, -1.6, 10.8), d=(.35, .80, .45), rp=(-1, .3, .1), chest=(-.12, 0, -.26), hip=(0, 1.0, -1.0), edge=(0, -.4, 1)), 's'), (24, dict(g=(-1.2, -1.2, 11.2), d=(.35, .86, .36), rp=(-1, .3, .1), chest=(-.16, 0, -.30), hip=(0, 1.2, -1.1), edge=(0, -.4, 1)), 's'),
                          (29, dict(g=(-2.6, -7.6, 5.6), d=(-.10, -.70, .70), rp=(-1, .3, -.1), chest=(.05, 0, .05), hip=(0, -.6, -1.3), edge=(0, -.7, -.7)), 's'), (34, dict(g=(.6, -10.6, -2.6), d=(.30, -.92, .10), rp=(-.9, .3, -.5), chest=(.24, 0, .34), hip=(0, -1.8, -1.6), fl=(4.6, -2.8, 0, 0, 0), edge=(.3, 0, -1), head=(-.2, 0, -.2)), 'i'), (42, dict(g=(5.0, -9.4, -6.2), d=(.86, -.30, -.25), rp=(-.9, .2, -.7), chest=(.28, 0, .50), hip=(0, -1.9, -1.9), fl=(4.6, -2.8, 0, 0, 0), edge=(.2, .3, -1), head=(-.2, 0, -.3)), 'o'), (66, {}, 's')])
    mv.run([A, mv.hit()], (22, 34), marks=dict(hit_at=33/60)); blade_check(r); blade_check(r, 'Walk', 20); blade_check(r, 'Attack', 22)


# ---- KNIGHT (types 29 to 31): smooth round plate: huge shoulder balls with a standing edge, balls on elbows and knees, small pointed helmet with three upright slits, brush on top, plate skirt over mail, great sword in BOTH hands ----
def knight(name, g, gl, gd, gdd, crest, crestl, sash, cape=None):
    start(hip=(2.7, .8, 15), knee=(4.3, -.7, 9.2), ankle=(4.8, 1.0, 3.1), shoulder=(6.2, .4, 24.2), elbow=(9.7, .6, 18.4), wrist=(10.0, -2.4, 12.6), neck=(0, 0, 26.2), waist=(0, .6, 17.4), hips=(0, .7, 15)); mid_ = blend(g, gl, .45)
    clay('Body', gdd, [(0, .6, 16, 3.6, 2.9, 2.6), (0, .5, 19, 3.8, 3.0, 3.0), (0, .4, 22.5, 4.8, 3.5, 3.6), ('s', [(3, .5, 24, 2.2), (6, .4, 24.2, 2.0)]), [(0, .3, 25, 2.2), (0, -.2, 27.6, 1.9)]], tris=2200)
    def disc(group, c, d, r, col=g):
        sculpt.group = group; d = V(d).normalized()
        turned(col, c, d, [(-.5, 0), (-.4, r*.92), (0, r), (.35, r*.93), (.62, r*.70), (.55, r*.50), (.35, r*.44), (.38, 0)], 30); ring(gl, V(c)+d*.42, d, r*.80, .16, .14, 30, 7); egg(gdd, V(c)+d*.40, (r*.40, r*.40, .16), d.to_track_quat('Z', 'Y').to_euler(), 16, 7)
    ch = clay('Metal_Chest', g, [(0, .5, 22.0, 5.3, 4.1, 3.6), ('s', 2.3, -1.6, 22.7, 3.0, 2.2, 2.5, (.1, 0, .30)), (0, -1.9, 22.4, 2.4, 2.35, 2.9), (0, .5, 19.4, 4.5, 3.6, 2.0)], .16, 9, 2600)          # one arched plate with a ridge, no two balls
    sculpt.group = 'Metal_Chest'; line(gl, [(*ch.front(0, 24.8, -.05), 0), (*ch.front(0, 24.0, -.02), .16), (*ch.front(0, 22.6, -.02), .18), (*ch.front(0, 21.2, -.02), .16), (*ch.front(0, 20.2, -.05), 0)], X, 8, 4)
    for s in sides: q = [ch.front(s*x, z, .05) for x, z in ((.35, 20.7), (1.4, 20.35), (2.8, 20.6), (4.0, 21.5))]; line(gd, [(*q[0], 0), (*q[1], .13), (*q[2], .13), (*q[3], 0)], Z, 7, 4)                  # edge under the breast plates
    n = 40; el = lambda z, a, b, y=.5: [(a*sin(t), y-b*cos(t), z) for t in (tau*i/n for i in range(-1, n+2))]
    turned(mid_, (0, .1, 24.6), Z, [(0, 3.9), (.7, 3.8), (1.4, 3.1), (2.0, 2.6), (2.05, 2.2)], 34); ring(gl, (0, .1, 26.55), Z, 2.45, .22, .22, 34, 8)
    for z, a, b, c, w_ in ((17.9, 4.55, 3.75, g, .85), (16.6, 4.75, 3.95, mid_, .85)): line(c, [(*q, w_, .42) for q in el(z, a, b, .6)], Z, 12, 1)
    for x in (-1.25, 0, 1.25): line(gl if x == 0 else mid_, [(x, -3.35, 19.6, 0), (x, -3.6, 19.2, .52, .34), (x, -3.75, 17.4, .55, .36), (x, -3.6, 15.9, .5, .3), (x, -3.4, 15.5, 0)], X, 11, 3)
    disc('Metal_Chest', (0, 4.5, 22.2), (0, 1, .05), 3.4); disc('Metal_Belt', (0, 4.35, 17.2), (0, 1, 0), 1.7)
    # skirt: one smooth flared plate, mail below it
    sculpt.group = 'Kilt'; prof = [(16.4, 4.4, 3.7), (15.8, 4.95, 4.2), (14.6, 5.5, 4.7), (13.2, 6.1, 5.3), (12.2, 6.45, 5.65)]; dip = lambda t, i: -.55*i/4*max(0, cos(t))
    sculpt.mesh.surface([[sculpt.vertex(V((a*sin(t), .7-b*cos(t), z+dip(t, i))), g, .88+.03*i) for t in (tau*j/n for j in range(n))] for i, (z, a, b) in enumerate(prof)]+[[sculpt.vertex(V((a*.93*sin(t), .7-b*.93*cos(t), z+dip(t, i))), gdd, .8) for t in (tau*j/n for j in range(n))] for i, (z, a, b) in reversed(list(enumerate(prof)))])
    line(gl, [(6.45*sin(t), .7-5.65*cos(t), 12.2+dip(t, 4), .30, .26) for t in (tau*i/n for i in range(-1, n+2))], Z, 9, 1)
    back_ = lambda q, z: [sculpt.vertex(V((q*sin(t), .7-(q-.8)*cos(t), z-.4*max(0, cos(t)))), gdd, .9) for t in (tau*j/n for j in range(n))]; sculpt.mesh.surface([back_(5.6, 12.4), back_(5.85, 11.2), back_(5.9, 9.75), back_(5.7, 9.75), back_(5.4, 12.4)])          # no gaps between the rows of mail
    for i in range(4): line(gd if i % 2 else blend(g, gd, .4), [(V((sin(t)*(5.95+.02*i), .7-cos(t)*(5.15+.02*i), 11.75-.62*i-.4*max(0, cos(t))))+V((sin(t), -cos(t), 0))*(.14*sin(9*t+1.3))).to_tuple()+(.19+.10*(j % 2), .15) for j, t in enumerate(tau*q/72 for q in range(73))], Z, 6, 1)
    legs(gdd, (2.2, 2.0, 1.6, 1.6, 1.3), 'boot', 1.22, foot_c=g, calf=0, tris=900, spread=.34, flat=.22)
    for s in sides:
        H, K, A = [m_(J[q], s) for q in ('hip', 'knee', 'ankle')]
        d = (K-H).normalized(); sculpt.group = 'Metal_Thigh_%d' % s; turned(mid_, H+d*2.9, d, [(-1.6, 1.8), (-1.3, 2.45), (0, 2.5), (1.4, 2.25), (1.6, 1.7)], 26)
        d = (A-K).normalized(); sculpt.group = 'Metal_Shin_%d' % s; egg(g, K+V((s*.1, -.35, .1)), (2.75, 2.75, 2.75), n=30, r=20); ring(gl, K+V((s*.1, -.35, .1)), d, 2.72, .20, .18, 34, 8)
        for i in range(3): turned((mid_, g, mid_)[i], K+d*(3.0+1.25*i), d, [(-.75, 1.5), (-.6, 2.10-.06*i), (.35, 2.14-.06*i), (.66, 1.92-.05*i), (.70, 1.3)], 26)
        sculpt.group = 'Foot%d' % s; tn = M.Rotation(s*.34, 3, 'Z'); f_ = tn@V((0, -1, 0))
        for y, z, r_, c in ((-1.0, 1.70, 2.12, mid_), (-2.5, 1.75, 2.10, g)): ring(c, V((A.x, A.y, 0))+f_*-y*1.0+Z*z, (f_+Z*-.18), r_, .62, .26, 28, 9)
        a, e, w = arm_path(s); u = (e-a).normalized(); f = (w-e).normalized(); ax = V((s*.80, -.05, .60)).normalized(); c = a+V((s*1.0, 0, .5)); up_ = (Z-ax*Z.dot(ax)).normalized(); fw = ax.cross(up_)
        sculpt.group = 'Metal_Plate_%d' % s; turned(g, c, ax, [(3.75*cos(q), 3.75*sin(q)) for q in (pi*.60*i/13 for i in range(14))]+[(-1.35, 3.25)], 38); ring(gl, c-ax*1.15, ax, 3.62, .26, .22, 38, 9)
        fin = [[c+(up_*cos(t)+fw*sin(t))*(3.35+1.75*v*cos(t*.95))-ax*(1.0+.35*v) for t in (-1.35+2.7*i/16 for i in range(17))] for v in (0, .35, .7, 1)]          # standing edge that guards the neck
        for off, flip in ((.13, 1), (-.13, -1)): patch(mid_, [[q+ax*off for q in row][::s*flip] for row in fin])
        line(gl, [(*fin[-1][0], 0)]+[(*q, .26) for q in fin[-1][1:-1]]+[(*fin[-1][-1], 0)], ax, 8, 2)
        disc('Metal_Plate_%d' % s, c+ax*.6+V((s*.6, 3.1, -.2)), (s*.4, 1, .1), 1.7)
        sculpt.group = 'Metal_Upper_%d' % s; turned(mid_, a+u*3.6, u, [(-.9, 1.6), (-.7, 2.35), (.6, 2.3), (1.0, 1.9), (1.05, 1.4)], 24)
        sculpt.group = 'Metal_Fore_%d' % s; egg(g, e+u*.1+Y*.25, (2.35, 2.35, 2.35), n=26, r=18); ring(gl, e+u*.1+Y*.25, f, 2.32, .18, .16, 30, 8)
        for i in range(3): turned((mid_, g, mid_)[i], e+f*(2.3+1.15*i), f, [(-.75, 1.4), (-.6, 1.86+.10*i), (.45, 1.92+.12*i), (.68, 1.74+.12*i), (.70, 1.2)], 26)
    arms(gdd, (1.8, 1.6, 1.4, 1.4, 1.1), 'fist', 1.12, .52, gl, 0, 900, hand_c=mid_, both=True)
    # helmet
    sculpt.group = 'Metal_Helmet'; lift = V((0, -.9, .2))
    with Skin(.10, 6, 3000) as hm: body(g, [(26.0, 0, -1.9, 0, 0), (26.1, 0, -1.8, .8, 1.0), (27.0, 0, -1.2, 1.75, 2.1), (28.4, 0, -.8, 2.35, 2.85), (30.0, 0, -.5, 2.60, 3.10), (31.6, 0, -.3, 2.50, 2.95), (32.4, 0, -.15, 2.15, 2.55), (33.0, 0, 0, 1.70, 2.05), (33.45, 0, .05, 1.0, 1.2), (33.7, 0, .1, 0, 0)], 48, lambda i, t, p, k_: (p+V((0, -.75*max(0, cos(t))**5*(1-step(30.5, 32.5, p.z)), 0)), k_))
    for x, z0, z1 in ((-1.05, 28.4, 30.6), (0, 28.0, 30.8), (1.05, 28.4, 30.6)): line('100c0a', [(*hm.front(x, z1+.3, -.10), 0)]+[(*hm.front(x, z1+(z0-z1)*i/6, .04), .27, .12) for i in range(7)]+[(*hm.front(x, z0-.3, -.10), 0)], X, 10, 1)
    q = [hm.hit((sin(t)*20, -.5-cos(t)*20, 31.25-.35*cos(t)), V((-sin(t), cos(t), 0)))[0] for t in (radians(-115+230*i/24) for i in range(25))]; line(gl, [(*q[0], 0)]+[(*p, .26, .20) for p in q[1:-1]]+[(*q[-1], 0)], Z, 9, 1)
    q = [hm.hit((sin(t)*20, -.5-cos(t)*20, 27.1+2.9*(abs(t)/1.75)**1.4), V((-sin(t), cos(t), 0)))[0] for t in (1.75*(-1+2*i/24) for i in range(25))]; line(gd, [(*q[0], 0)]+[(*p, .16, .16) for p in q[1:-1]]+[(*q[-1], 0)], Z, 8, 1)
    for s in sides: turned(gl, V((s*2.45, -.3, 30.3)), V((s, 0, 0)), [(-.2, 0), (-.2, .85), (.25, .85), (.5, .5), (.55, 0)], 20)
    turned(gl, V((0, .1, 33.2)), V((0, .12, 1)), [(0, 1.15), (.5, 1.0), (.8, .62), (1.5, .66), (1.9, .85), (1.95, .5)], 22)
    sculpt.group = 'Hair'; rnd = random.Random(3)
    for i in range(34):                                   # brush of stiff hair
        t = i*2.39996; q = .62*sqrt((i+.5)/34); L = 4.6-1.2*q+.7*rnd.random(); spike((crest, crestl, crest, blend(crest, '101018', .35))[i % 4], V((q*sin(t), .35-q*cos(t), 34.6)), V((.42*q*sin(t), .16-.42*q*cos(t), 1)), .46, L, 8, V((.35*sin(t)*q, .9, -.1)), .5, 1.0)
    def sword(gr, d, kn):
        sculpt.group = 'Metal_Blade'; w = d.cross(kn).normalized(); at = lambda q, a=0, b=0: gr+d*q+kn*a+w*b
        for c, a0, a1, h0, h1 in ((gl, 0, .55, .46, .46), ('fff6dc', .55, 1, .46, .0)):
            for sg in (1, -1):
                rows = []
                for q, W in ((2.9, 2.05), (4.8, 2.20), (14, 2.05), (25, 1.90), (26.8, 2.45), (28.4, 1.75), (31.5, 0)): rows.append([sculpt.vertex(at(q, s2*W*k_, sg*(h0+(h1-h0)*u)*(1 if W else 0)), c) for s2, k_, u in ((-1, a1, 1), (-1, a0, 0), (1, a0, 0), (1, a1, 1))])
                f = sculpt.mesh.faces
                for a, b in zip(rows, rows[1:]):
                    for j in ((0, 2) if a0 else (0, 1, 2)): f.append((a[j], a[j+1], b[j+1], b[j]))
        sculpt.group = 'Metal_Hilt'; line(gd, [(*at(4.6, -5.3), 0), (*at(3.9, -4.8), .62), (*at(2.7, 0), .82), (*at(3.9, 4.8), .62), (*at(4.6, 5.3), 0)], w, 12, 4); egg(gl, at(2.7), (1.15, 1.15, 1.15), n=14, r=9); egg(gl, at(-6.4), (1.1, 1.1, 1.1), n=14, r=9)
        sculpt.group = 'Hilt'; line(gdd, [(*at(2.5), 0), (*at(2.4), .48), (*at(-5.7), .50), (*at(-5.9), 0)], w, 12, 2)
        for i in range(10): ring(sash, at(-5.2+.72*i), d+kn*.25, .50, .13, .09, 14, 6)
    info['like'] = (12, 12); info['face'] = (0, -1, 30.5); info['facew'] = 17; info['sole'] = 1.1
    shine = {'Metal_': (.60, .30), 'Foot': (.60, .32), 'Hand': (.60, .34)}
    r = finish(name, 'monsters', sword, dict(Metal_Chest='Chest'), dict(Metal_Chest=.8), shine, wmetal={'Metal_': (.42, .52)}, blade=(0, -1, 0))          # the broad flat blade blinded in the sun of the game with the usual shine
    mv = Moves(r, .04, ((8.0, -7.9, -4.8), (.40, .05, .91), (-1, .5, -.4)), 1.2, .8, .8, .42, lambda m, c, f: second(r, m, -3.3, lean=.70), edge=(1, -.35, -.4), wide=.9, low=1.0)
    A = mv.keys('Attack', [(0, {}, 's'), (9, dict(g=(6.4, -9.0, 1.6), d=(.12, -.05, .98), chest=(-.04, 0, .03), hip=(-.1, .5, -1.1), edge=(.5, -.8, 0)), 's'), (18, dict(g=(4.4, -6.2, 8.0), d=(-.38, .42, .82), rp=(-1, 0, .1), chest=(-.14, 0, .06), hip=(-.2, 1.0, -1.2), edge=(0, -.8, .6)), 's'), (26, dict(g=(4.4, -5.6, 8.8), d=(-.38, .55, .74), rp=(-1, 0, .1), chest=(-.18, 0, .08), hip=(-.2, 1.3, -1.3), edge=(0, -.7, .7)), 's'),
                          (35, dict(g=(5.2, -11.5, -2.0), d=(.04, -.94, .26), rp=(-.9, .3, -.6), chest=(.26, 0, -.02), hip=(.2, -1.9, -2.2), fl=(5.6, -3.6, 0, .05, 0), edge=(0, .2, -1), head=(-.2, 0, 0)), 'i'), (44, dict(g=(5.4, -11.3, -3.2), d=(.04, -.93, -.18), rp=(-.9, .3, -.6), chest=(.32, 0, -.02), hip=(.2, -2.0, -2.6), fl=(5.6, -3.6, 0, .05, 0), edge=(0, .2, -1), head=(-.24, 0, 0)), 'o'), (72, {}, 's')])
    mv.run([A, mv.hit()], (22, 35), marks=dict(hit_at=35/60))
