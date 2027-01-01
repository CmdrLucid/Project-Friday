"""demon_king.py - the DEMON KING with the staff (user 2027-01-01), after the official drawing ('sieht null aus wie seine Zeichnung' was said of an earlier try): tall and bare armed in torn cloth, two long horns rising from the brow, face deep
in shadow under straight strands with slit eyes that glow, long mane, one long ear, heavy fold of cloth round the shoulders, mantle with a torn slanting edge over the breast, band aslant round the hips, long torn
robe, cloak (in the drawing both blow in his movement, the standing model lets them hang), gnarled staff with a knotty head held aslant in the right claw hand, open left claw hand with bangles, wound shins.  Colours are ours.   blender -b -P recipes/drawn/demon_king.py -- --preview"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *
import peoplekit as pe
SK, SKS, SKD = 'a58fa8', '7c6784', '4a3a54'; FACE = dict(skin='4a3a55', warm='5a4462', shade='2c2136', deep='150f1c'); HA, HAL, HAD = 'd4d2de', 'f2f1f6', '8f8ca3'; HORN, HORND = 'd8c9a4', '7d6a4a'
CL, CLL, CLI = '54203a', '7a3450', '8e2b2f'; RO, ROD = '3a3450', '221e33'; MA, MAD = '6b2a46', '34121f'; BELT, BELTD = 'b08a4a', '6e5228'; WO, WOD, WOL = '85715a', '4a3a2a', 'a8937a'; GOLD, CLAW = 'd9a43a', '2b2430'; BAN, BAND = 'b9ae9a', '857a68'
start()
# ---- head -----------------------------------------------------------------------------------------------------------------------------------------------------------------
pe.people(**FACE, skull=pe.MAN, lean=1., wide=.88, jaw=.90, long_=1.08)
pe.head(dict(iris=('7a0f0a', 'e0321a', '2a0505'), z=25.75, tilt=.42, low=.16, high=.34, x0=.72, w=2.35, white='ffd23e', lash='0d0812', lid=.30, big=.9), dict(tint='16101c', z=26.55, r=.24, inner=-.28, outer=.95, arch=.10), 'man', 'sad', None, None, None, 2.0, .95, folds=.6, side=.0)
H = Hair(pe.clay.tree, 5)
group('Ear')
for s in sides: limb(FACE['skin'], [(s*3.6, -.3, 24.8, .6), (s*4.1, -.1, 25.2, .6)], 12); line(FACE['skin'], [(s*3.4, -.4, 24.2, 0), (s*4.3, -.2, 25.1, 1.0, .36), (s*5.6, .5, 27.0, .85, .30), (s*6.7, 1.3, 29.3, .40, .18), (s*7.3, 1.9, 31.0, 0)], V((.80*s, 0, -.60)), 14, 4); line(FACE['warm'], [(s*4.1, -.62, 25.0, 0), (s*5.4, .05, 26.9, .46, .09), (s*6.4, .9, 29.0, .2, .07), (s*6.8, 1.35, 30.0, 0)], V((.80*s, 0, -.60)), 8, 3)
group('Horn')
for s in sides:                                            # from the brow outwards, then up, tips a little back in; growth rings at the foot
    way = [V((s*1.9, -2.6, 30.0)), V((s*2.7, -3.1, 32.0)), V((s*3.35, -3.1, 34.6)), V((s*3.55, -2.7, 37.6)), V((s*3.25, -2.2, 40.4)), V((s*2.75, -1.8, 42.9))]
    hb = Tube(HORN, [(*p, r) for p, r in zip(way, (1.22, 1.18, .98, .72, .42, .05))], X, 22, 8, lambda u, t: .05*sin(95*u)*step(.5, .15, u), lambda u, t: .80+.25*u); ring(HORND, way[0].lerp(way[1], .25), way[1]-way[0], 1.20, .24, .22, 24, 8)
group('Hair'); H.cap(HAD, lambda a: 36-step(25, 60, abs(a))*22-step(70, 130, abs(a))*40, .35)
for i, a in enumerate((-176, -152, -128, 176, 152, 128)): H.hang(a, 12+1.5*(i % 3), 1.45, HAD, .5, (a*.08, 86), 1.0, .6, i*1.3, flat=.40)
for i, (a, z1, r, fl) in enumerate(((-166, 6.0, 1.3, 1.6), (-142, 8.0, 1.25, 1.4), (-118, 11.0, 1.15, 1.2), (-98, 14.0, 1.0, .9))): H.hang(a, z1, r, (HA, HAL)[i % 2], .8, (a*.1, 85), fl, .7, i*1.9, flat=.34)
# the strands before the face: long and straight, most of them before his right side, they part over the nose
for x, z, r, c, L in ((-3.7, 22.5, 1.05, HA, 9.0), (-3.0, 23.5, .95, HAL, 11.5), (-2.3, 24.6, .80, HA, 8.0), (3.5, 23.0, .90, HA, 6.5), (2.7, 25.0, .70, HAL, 3.5)):
    h = pe.clay.tree.ray_cast(V((max(-3.6, min(3.6, x)), -40, max(z, 25.0))), Y)[0]; a = h+V((0, -.55, 0)); k = -1 if x < 0 else 1
    lock([H.on(x*2, 80, .4), H.on(x*9, 58, .8), V((x*.96, H.on(x*11, 38, .8).y, 29.0)), a+V((k*.10, -.1, 0)), a+V((k*.30, -.25, -3.0)), a+V((k*.15, -.35, -3-L*.45)), a+V((-k*.25, -.5, -3-L*.8)), a+V((-k*.9, -.4, -3-L))], r, c, .34, X, 10, 5, .5)
for x, z, r, c, b in ((-1.5, 26.8, .62, HAL, -.5), (-.7, 26.0, .46, HA, -.25), (.5, 26.6, .46, HAL, .2), (1.4, 27.2, .60, HA, .5), (.0, 28.2, .55, HA, 0)): H.fringe(x, z, r, c, (x*3, 82), .5, .34, bend=b, tip=(.12 if x > 0 else -.12, -.05, -1.0))
# at rest the mane falls long and heavy over his back and his left shoulder (user 2027-01-01: in the drawing it only flies because he moves)
HM = M.Translation((-.2, -3.0, 29.3))@M.Rotation(-.16, 4, 'Z')@M.Rotation(.05, 4, 'Y')@M.Rotation(.24, 4, 'X')@M.Scale(.60, 4)@M.Translation((0, 1.2, -20.9)); move(0, HM)
HEAD_ = len(sculpt.mesh.coords)
# ---- trunk ------------------------------------------------------------------------------------------------------------------------------------------------------------------------
T = Trunk([(3.0, .2, .8, 4.6, 4.0), (9.0, .1, .6, 4.1, 3.6), (14.5, 0, .5, 3.6, 3.1), (18.0, 0, .35, 3.2, 2.7), (21.0, 0, .2, 3.7, 2.95), (24.5, 0, .1, 4.9, 3.3), (27.0, 0, .2, 5.3, 3.0), (28.6, 0, .3, 4.3, 2.5), (29.6, 0, .1, 2.5, 2.0), (30.6, 0, -.3, 1.7, 1.7)])
group('Neck'); limb(FACE['skin'], [(0, .4, 28.6, 1.7), (-.1, -1.2, 30.8, 1.4)], 18)
fr = furrows(3, 34, u=(0, 1), deep=.34, wide=.032, slant=.14, reach=(.3, .9)); tr_ = torn(5, (.025, .07), 1.)
def robe(u, v, l=0.): t = tau*v; z = 29.0+(4.6+.9*sin(t+.6)-29.0)*u+tr_(v)*3.0*u**6; k = step(18, 5, z); w_ = .9*k*sin(6*t+1.1*sin(2*t))+.35*k*sin(13*t); p = T.at(t, z, .10+.8*k+w_*.8+fr(u, t)*(.5+k)+l); return p+V((-.9*k*k*max(0, -sin(t)), .5*k, 0))
group('Robe'); sheet(RO, robe, 80, 190, .2, loop=True, lining=ROD, out=(0, .3, 15), tone=lambda u, v: .95+.55*fr(u, tau*v)+.06*sin(6*tau*v+1.1*sin(2*tau*v))*u)
# mantle over the breast: its torn edge runs from the left ribs down to the right hip, it stands off so that the dark below shows
fm = furrows(9, 22, deep=.26, wide=.06, slant=.35, reach=(.25, .7)); tm = torn(23, (.03, .09), 1.)
def mantle(u, v, l=0.): t = -1.75+3.45*v; R_ = max(0, -sin(t*.95)); low = 18.6+2.4*sin(t*.95)-2.2*R_**2; z = 29.3+(low-29.3)*u+tm(v)*2.0*u**4; return T.at(t, z, .45+.75*u**2+fm(u, t)+.25*u*sin(5*t+.8)+l)+V((-2.3*R_**2*u**1.6, .4*R_*u, 0))
group('Mantle'); sheet(MA, mantle, 44, 100, .22, lining=MAD, out=(0, .3, 24), tone=lambda u, v: .95+.7*fm(u, -1.75+3.45*v))
# band aslant round the hips, its end hangs at his right
group('Band'); bz = lambda t: 16.1+2.4*sin(t+.1); P = [T.at(t, bz(t), .55+.12*sin(3*t)) for t in (tau*j/70 for j in range(70))]; strap(BELT, P, [V((p.x, p.y-.4, 0)) for p in P], .95, .22, True); strap(BELTD, [p+V((p.x, p.y-.4, 0)).normalized()*.18+Z*.05 for p in P], [V((p.x, p.y-.4, 0)) for p in P], .62, .10, True, .9)
# heavy fold of cloth round the shoulders, thickest on his left
group('Stole'); fs = lambda u, t: abs(sin(pi*(u*2.7+.42*sin(t+.9)+.13*sin(3*t))))**.75
def stole(u, v):
    t = tau*v; b = 1+.25*max(0, sin(t)); a = pi*(1.25*u-.12); w, h = 5.3+.5*max(0, sin(t)), 3.15; zc = 28.0-1.5*max(0, cos(t))+.6*max(0, sin(t))+.7*max(0, -cos(t)); k = (w-1.9*b*cos(a)*.9+.0)/w; r = .30*fs(u, t)
    return V(((w*(1-.42*(1-u)**1.5)+r)*sin(t), .2-(h*(1-.30*(1-u)**1.5)+r+.9*max(0, cos(t))*u)*cos(t), zc+2.35*b*(1-u)**1.0-1.2*u+.5*sin(pi*u)))
sheet(CLL, stole, 30, 110, .26, loop=True, lining=CLI, out=(0, .3, 26.5), tone=lambda u, v: .76+.28*fs(u, tau*v))
# cloak: hangs from the shoulders behind, the right half blown far out to his right
fc = furrows(13, 26, u=(.15, 1), deep=.42, wide=.06, slant=.25, reach=(.15, .45)); tc = torn(31, (.02, .06), 1.)
def cloak(u, v):
    t = -1.62-3.05*v; W = max(0, 1-v*1.9)**1.3; k = u**.8; w, h = 5.3+2.5*k, 3.1+3.3*k; d = (.55*sin(17*v+.5)+.25*sin(37*v))*u**1.2+fc(u, t); z = 28.9-(25.0-2.0*W)*u+tc(v)*2.6*u**6-1.3*sin(pi*u)*W
    return V(((w+d)*sin(t)-4.2*W*u**1.25-.5*W*sin(pi*u), .5-(h+d)*cos(t)+2.4*W*u*sin(3.2*u+1)+.8*u+d*.8*W, z))
group('Cloak'); sheet(CL, cloak, 64, 150, .24, lining=CLI, out=(0, -1, 22), tone=lambda u, v: .90+.45*fc(u, -1.62-3.05*v)+.07*sin(17*v+.5)*u)
# the mane lies on the cloth of the back
bk = BVHTree.FromPolygons([V(q) for q in sculpt.mesh.coords[HEAD_:]], [[i-HEAD_ for i in f] for f in sculpt.mesh.faces if min(f) >= HEAD_])
group('Mane')
def cloth_y(x, z): q = [h.y for h in (bk.ray_cast(V((x+a, 40, z+b)), -Y)[0] for a in (-.8, 0, .8) for b in (-1, 0, 1)) if h]; return max(q) if q else 2.0
for L_ in range(2):
    for i in range(11-L_):
        q = (i+.5*L_)/5-1; az = 180-q*72; u0, u1 = H.dir(az*.1 if az < 180 else (az-360)*.1, 86), H.dir(az, 2); g_ = u0.angle(u1); P = [HM@H.on(az*.1 if az < 180 else (az-360)*.1, 86, .5)]
        for k in (.25, .5, .75, 1.): d = (u0*sin((1-k)*g_)+u1*sin(k*g_)).normalized(); h = H.tree.ray_cast(H.C+d*20, -d, 20)[0]; P.append(HM@(h+d*(.75+.45*L_)))
        e = P[-1]; zend = 13.5+4.5*q*q+1.6*((i*5) % 4)/3+2.2*L_; n = 8; W = []
        for k in range(1, n+1): u = k/n; z = e.z-(e.z-zend)*u; x = e.x+(q*4.3*(1+.10*u)-e.x)*step(0, .45, u)+.30*sin(5*u+i*1.9)*u; W.append([x, cloth_y(x, z)+.34+.34*L_, z])
        for _ in range(3): W = [W[0]]+[[W[k][0], (W[k-1][1]+2*W[k][1]+W[k+1][1])/4, W[k][2]] for k in range(1, n-1)]+[W[-1]]
        W[0][1] = max(W[0][1], (e.y+W[1][1])/2); P += [V(w) for w in W]; lock(P, (.98, .84)[L_], ((HAD, HA, HA), (HAL, HA, HAL))[L_][i % 3], .30, X, 12, 4, .55)
# ---- arms -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
SH = {1: V((5.5, .2, 27.0)), -1: V((-5.5, .1, 27.0))}; EL = {1: V((8.9, 1.5, 22.6)), -1: V((-8.9, .9, 22.9))}; WR = {1: V((7.0, -2.6, 19.6)), -1: V((-8.5, -4.0, 21.5))}
for s in sides:
    a, e, w = SH[s], EL[s], WR[s]; u, f = (e-a).normalized(), (w-e).normalized(); L, L2 = (e-a).length, (w-e).length; group('Arm%d' % s); o = V((s, 0, 0))
    with Skin(.14, 5, 3000):
        limb(SK, [(*(a-o*.9+Z*.3), 1.7), (*(a+u*.6), 1.85), (*(a+u*L*.55), 1.55), (*(e-u*.5), 1.18), (*e, 1.12)], 20); egg(SK, a+u*.9+o*.3, (1.75, 1.75, 1.9), n=18, r=12); egg(SK, a+u*L*.52-Y*.55, (1.12, 1.1, 1.65), (0, -s*.6, 0), 16, 10); egg(SK, a+u*L*.55+Y*.6, (1.1, 1.0, 1.7), (0, -s*.6, 0), 16, 10)
        limb(SK, [(*e, 1.12), (*(e+f*L2*.28), 1.38), (*(e+f*L2*.6), 1.12), (*(w-f*.3), .78), (*w, .76)], 20, 3, Z); egg(SK, e+f*L2*.3+o*.35, (1.1, 1.2, 1.3), n=16, r=10)
# left: open claw hand, bangles
g_staff = None
s, w, f = 1, WR[1], (WR[1]-EL[1]).normalized(); group('Gold1'); [ring(GOLD, w-f*(.55+.50*i), f, .92+.05*i, .15, .13, 26, 8) for i in range(3)]
hand(w, f*.7+V((-.25, -.15, -.55)), V((-.55, -.50, .55)), 1, SK, .86, (.25, .45, .62, .80), (1, .95, .8), (.75, .30), .10, claw=CLAW, wrist=.92, long_=1.12, tris=2600)
# right: closed round the staff
d = V((-.285, .02, .958)).normalized(); w = WR[-1]; f = V((-.10, -1, -.05)); f = (f-d*f.dot(d)).normalized(); p = d.cross(f); arm_ok('staff', -1, SH[-1], EL[-1], w, f, d, False)
g = hand(w, f, p, -1, SK, .88, (1.15, 1.2, 1.25, 1.3), (1, 1.25, 1.0), (.95, .75), .0, claw=CLAW, wrist=.92, tris=2600, long_=1.05)['grip']; g = w+f*1.95*.88*1.0+p*1.15*.88
group('Staff'); rn = random.Random(4); knots = [(rn.uniform(.03, .97), rn.uniform(0, tau), rn.uniform(.12, .28)) for _ in range(13)]; bump = lambda u, t: sum(h*exp(-((u-q)/.018)**2)*max(0, cos(t-a))**2 for q, a, h in knots)+.05*sin(4*t+22*u)+.035*sin(9*t-15*u)
k0 = (g.z-.05)/d.z; foot = g-d*k0; top = g+d*6.4; way = [foot+V((.10*sin(k*1.9), .12*sin(k*2.3+1), 0))*(0 < k < 9)+d*((top-foot).length*k/9) for k in range(10)]; way = [q if abs((q-g).dot(d)) > 2.2 else g+d*(q-g).dot(d) for q in way]
Tube(WO, [(*q, r) for q, r in zip(way, (.42, .46, .48, .50, .52, .55, .60, .68, .82, 1.05))], X, 30, 12, bump, lambda u, t: .9+.9*bump(u, t))
with Skin(.17, 4, 2400):                                   # the head: a knotty stump laid across, blunt end low to his right, a stub that points up to the left
    limb(WO, [(*(top-d*1.5), .95), (*top, 1.25), (*(top+d*1.0), 1.5)], 20); limb(WO, [(*(top+V((-4.1, -.1, -1.0))), 1.55), (*(top+V((-2.6, 0, .2))), 1.55), (*(top+V((-.6, 0, 1.3))), 1.60), (*(top+V((1.3, .1, 2.9))), 1.25), (*(top+V((2.9, .2, 4.6))), .95), (*(top+V((3.9, .2, 5.3))), .62)], 22, 4, Y)
    egg(WO, top+V((-4.5, -.1, -1.35)), (1.5, 1.6, 1.25), (0, .6, 0), 18, 12); egg(WO, top+V((-1.9, -1.0, 1.3)), (.8, .7, .7), n=14, r=9); egg(WO, top+V((.9, -.8, 1.5)), (.6, .6, .7), n=14, r=9); egg(WO, top+V((-3.0, .3, 1.6)), (.7, .7, .7), n=12, r=8)
hd = solid(); hv = lambda x, z: (lambda h: h[0]-Y*.02 if h[0] else None)(hd.ray_cast(top+V((x, -20, z)), Y))
for L_ in (((-5.0, -1.0), (-3.6, -.2), (-2.0, .9), (-.4, 1.7)), ((-4.6, -1.9), (-3.2, -.9), (-1.8, .1)), ((.6, 2.0), (1.8, 3.2), (3.0, 4.6)), ((-.2, .6), (.6, 1.1), (1.6, 2.4))): P = [q for q in (hv(*q) for q in L_) if q]; line(WOD, [(*q, 0 if i in (0, len(P)-1) else .09) for i, q in enumerate(P)], Y, 6, 3)
# ---- legs: wound shins, clawed feet --------------------------------------------------------------------------------------------------------------------------------------------------------
for s in sides:
    k, a = V((2.2*s, .1, 8.6)), V((2.6*s, .75+.2*s, 2.5)); dd = (a-k).normalized(); group('Shin%d' % s); fb = furrows(50+s, 12, deep=.12, wide=.05, slant=.1, reach=(.7, 1.6)); sh_ = Tube(BAN, [(*k, 1.75), (*k.lerp(a, .3), 1.72), (*k.lerp(a, .75), 1.28), (*a, 1.12)], X, 36, 8, fb)
    for i in range(8):
        u = .05+.125*i; tl = .035*(-1)**i; Q = [sh_.at(u+tl*sin(tau*j/26+i), tau*j/26, .07) for j in range(26)]; strap((BAN, blend(BAN, 'ffffff', .25), BAND)[i % 3], Q, [(q-sh_.axis(u)[0]) for q in Q], .40, .11, True)
    group('Foot%d' % s); tn = M.Rotation(s*.28, 3, 'Z'); at = lambda x, y, z: V((a.x, a.y, 0))+tn@V((x, y, z)); n0 = len(sculpt.mesh.coords)
    with Skin(.13, 5, 2000):
        limb(SK, [(*(a+Z*.3), 1.02), (*at(0, .3, 1.5), 1.15)], 16); limb(SK, [(*at(0, 1.2, .9), .95), (*at(0, -.8, 1.15), 1.3), (*at(0, -2.3, .9), 1.35)], 18)
        for x, y in ((-1.15, -3.6), (0, -4.1), (1.15, -3.6)): limb(SK, [(*at(x*.7, -2.0, .95), .75), (*at(x*.95, y*.8, .95), .62), (*at(x, y, .6), .52)], 12, 3)
    for x, y in ((-1.15, -3.6), (0, -4.1), (1.15, -3.6)): spike(CLAW, at(x, y-.35, .68), tn@V((x*.08, -1, -.35)), .34, 1.35, 10)
    for i in range(n0, len(sculpt.mesh.coords)): q = V(sculpt.mesh.coords[i]); sculpt.mesh.coords[i] = V((q.x, q.y, max(q.z, .12)))

NS = (('.L', 1), ('.R', -1)); fl_ = (WR[1]-EL[1]).normalized(); th_ = V((-.35, -.75, -.1)); th_ = (th_-fl_*th_.dot(fl_)).normalized(); fr_ = V((-.10, -1, -.05)); fr_ = (fr_-d*fr_.dot(d)).normalized()
JT.update(legs={n: (V((1.9*s, .5, 15.0)), V((2.2*s, .0, 8.6)), V((2.6*s, .75+.2*s, 2.5))) for n, s in NS}, arm={n: [SH[s], EL[s], WR[s]] for n, s in NS}, hands={'.L': (fl_, th_), '.R': (fr_, d.copy())}, grip=g.copy(), hips=V((0, .5, 15.4)), waist=V((0, .4, 18.6)), neck=V((0, -.4, 29.6)),
          lid=HM.to_3x3()@-pe.pk.LID_OPEN, cloak=[V((0, 3.4, 28.0)), V((0, 5.0, 17.5)), V((0, 5.8, 5.0))], cloakr=[V((-5.5, .6, 27.0)), V((-8.0, 1.4, 17.0)), V((-10.5, 2.0, 6.0))], mane=[V((0, 2.2, 32.0)), V((0, 5.0, 26.0)), V((0, 5.8, 19.5)), V((0, 6.0, 13.0))])
done('Demon_King', [('v', 0, 4, 50, (0, 0, 20.5)), ('k', -6, 2, 17, (0, -3, 33)), ('l', 50, 12, 50, (0, 0, 20.5)), ('r', 165, 14, 50, (0, 0, 20.5)), ('s', -60, 8, 50, (0, 0, 20.5))], want=70000, metal={'Gold': (.75, .32)})
