"""dagger_runner.py - the ASSASSIN with two daggers after the official drawing (user: 'sieht in der Zeichnung wie ein flinker Assassin' - lean and quick, no hunchback): caught in mid run on his left foot, right knee drawn up, straight back
leaning forward, blue hair standing up like a flame, dusk grey skin, very long ears and nose, sly yellow eyes; open ochre vest over a blue shirt with crumpled sleeves, pack and broad strap, pale breeches, blue cuffs, wound shins, round
shoes, fingerless gloves, both daggers held point down.  Colours = the drawing.   blender -b -P recipes/drawn/dagger_runner.py -- --preview"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *
import peoplekit as pe
SKIN = dict(skin='666d7f', warm='7a7085', shade='3c4251', deep='14161e'); BL, BLL, BLD = '2a4fb0', '5b82dc', '162a66'; OC, OCL, OCD = 'dda63c', 'f0c870', '8f6420'; BR, BRL, BRD = 'a8612c', 'cb8448', '5c3113'; TR, TRD = 'cfcdd2', '8d8a96'; STEEL, EDGE, GUARD = 'cfd5dc', 'f4f7fa', 'd8c48a'; BK = '15151d'
start()
# ---- head -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
pe.people(**SKIN, skull=pe.MAN, lean=.9, wide=.88, jaw=.82, long_=1.05)
pe.head(dict(iris=('7a5a10', 'e8c040', '0a0806'), z=25.45, tilt=.62, low=.17, high=.27, x0=.62, w=2.45, white='fff3b0', lash='0c0c12', lid=.34, big=.50, look=-.04), None, None, None, None, None, None, 1.9, .95, folds=1.)
H = Hair(pe.clay.tree, 8); f = lambda x, z, d=0.: pe.clay.tree.ray_cast(V((x, -30, z)), Y)[0]-Y*d
group('Nose')
with Skin(.09, 4, 1100): line(SKIN['skin'], [(0, f(0, 27.0).y+.4, 27.0, 0), (0, f(0, 26.3).y, 26.3, .50, .50), (0, f(0, 25.3).y-1.0, 25.5, .50, .62), (-.05, f(0, 24.6).y-2.4, 24.6, .52, .60), (-.1, f(0, 24.4).y-3.7, 23.9, .40, .44), (-.12, f(0, 24.4).y-4.5, 23.35, .16, .18), (-.12, f(0, 24.4).y-4.8, 23.1, 0)], X, 16, 4); line(SKIN['skin'], [(0, f(0, 24.2).y+.3, 24.0, 0), (0, f(0, 24.2).y-.4, 24.05, .62, .42), (0, f(0, 24.4).y-1.8, 24.0, .46, .34), (0, f(0, 24.4).y-2.8, 23.85, 0)], X, 14, 3); [egg(SKIN['skin'], (s*.55, f(.5, 24.3).y-.25, 24.25), (.42, .62, .38), n=12, r=8) for s in sides]
for s in sides: egg(SKIN['deep'], (s*.55, f(.5, 24.2).y-.55, 23.95), (.16, .2, .08), n=8, r=5)
group('Face')                                              # dark and threatening (user 2027-01-01): eyes like slits under one heavy frown, sockets in shadow, teeth bared on his left
for s in sides:
    g_ = []                                                # shadow of the brow round the eye
    for a in range(9): u = a/8; g_.append([f(s*(.42+2.95*u), 25.15+.62*u+(1.35+.25*u)*(b/6-.5)*sin(pi*min(1, max(.02, u*.9+.06)))**.5+.30, .012) for b in range(7)])
    patch(SKIN['shade'], g_ if s > 0 else g_[::-1], lambda a, b: .72)
    up = .18 if s > 0 else 0; way = [(.18, 25.55), (.75, 25.92), (1.6, 26.42+up*.4), (2.5, 27.00+up), (3.25, 27.25+up), (3.85, 26.95+up)]; R_ = (0, .50, .56, .46, .28, 0)
    line(SKIN['skin'], [(*f(s*x, z+.20, -.06), r*.95, r*.90) if r else (*f(s*x, z+.2, -.3), 0) for (x, z), r in zip(way, R_)], Z, 12, 4); line(BK, [(*f(s*x, z+.12, .42 if r else .1), r*.66, r*.42) if r else (*f(s*x, z+.1, .05), 0) for (x, z), r in zip(way, R_)], Z, 11, 4)
    for k in range(3): line(SKIN['deep'], [(*f(s*(.16+.14*k), 25.9+.15*k, .05), 0), (*f(s*(.20+.20*k), 26.5+.18*k, .06), .055), (*f(s*(.12+.26*k), 27.1+.15*k, .02), 0)], X, 6, 3)                              # folds over the root of the nose
    line(SKIN['deep'], [(*f(s*.95, 24.6, .02), 0), (*f(s*1.65, 23.9, .04), .085), (*f(s*2.05, 22.9, .03), .07), (*f(s*1.95, 22.2, .0), 0)], Y, 7, 3); line(SKIN['shade'], [(*f(s*3.0, 24.6, .01), 0), (*f(s*2.75, 23.6, .03), .10), (*f(s*2.55, 22.6, .01), 0)], Y, 7, 3); line(SKIN['deep'], [(*f(s*1.1, 24.85, .02), 0), (*f(s*1.9, 24.72, .03), .05), (*f(s*2.8, 25.15, .01), 0)], Y, 6, 3)
up_ = lambda x: 22.62-.17*x*x+.16*x+.42*exp(-((x-.95)/.55)**2); lo_ = lambda x: 22.35-.20*x*x+.08*x-.22*exp(-((x-.75)/.75)**2); ends = (-1.75, 1.85); xs = np.linspace(*ends, 25); ta = lambda x: max(0, min(1, (x-ends[0])/.5, (ends[1]-x)/.35))**.6; U = lambda x: (up_(x)+lo_(x))/2+(up_(x)-lo_(x))/2*ta(x); D = lambda x: (up_(x)+lo_(x))/2-(up_(x)-lo_(x))/2*ta(x)
patch('1c070b', [[f(x, U(x)+(D(x)-U(x))*j/4, .02) for x in xs] for j in range(5)])
for i, x in enumerate(np.linspace(-1.35, 1.5, 12)):         # pointed teeth, one long eye tooth
    L_ = (U(x)-D(x))*(.62 if i % 2 else .55)+(.34 if i == 9 else 0); q = f(x, U(x), .05); spike('ece4c8', q, V((.02*(-1)**i, -.10, -1)), .125, L_+.06, 7, sink=.05)
    if i < 11: q = f(x+.12, D(x+.12), .05); spike('d8cfae', q, V((0, -.08, 1)), .11, (U(x+.12)-D(x+.12))*.5, 7, sink=.05)
for g_, r in ((U, .085), (D, .065)): line(SKIN['deep'], [(*f(x, g_(x), .05), 0 if i in (0, 24) else r) for i, x in enumerate(xs)], Y, 7, 1)
line(SKIN['shade'], [(*f(-.9, 21.55, .0), 0), (*f(0, 21.48, .02), .08), (*f(.9, 21.6, .0), 0)], Y, 6, 3)
group('Ear')
for s in sides: limb(SKIN['skin'], [(s*3.5, -.3, 24.7, .62), (s*4.0, -.1, 25.2, .62)], 12); line(SKIN['skin'], [(s*3.3, -.4, 24.0, 0), (s*4.4, -.1, 25.3, 1.15, .38), (s*6.2, .8, 27.9, .95, .30), (s*8.0, 1.8, 30.9, .50, .20), (s*9.4, 2.6, 33.6, 0)], V((.82*s, 0, -.57)), 14, 4); line(SKIN['shade'], [(s*4.3, -.52, 25.2, 0), (s*6.0, .42, 27.8, .52, .09), (s*7.7, 1.48, 30.6, .24, .07), (s*8.6, 2.1, 32.1, 0)], V((.82*s, 0, -.57)), 8, 3)
group('Hair'); H.cap(BK, lambda a: 33-step(25, 60, abs(a))*20-step(70, 130, abs(a))*34, .40)
for i, a in enumerate((-172, -148, -124, -100, 172, 148, 124, 100)): H.hang(a, 21.6+.8*(i % 3), 1.15, BK, .6, (a*.1, 84), .5, .2, i, flat=.42, tip=(0, .5, .2))
for x, z, r in ((-3.5, 25.6, .85), (-2.6, 27.0, .72), (-1.5, 27.8, .7), (-.55, 27.2, .6), (.35, 26.5, .55), (1.2, 27.6, .66), (2.3, 27.6, .74), (3.4, 26.0, .85)): H.fringe(x, z, r, BK, (x*2, 72), .5, .42, tip=(.1*x, -.15, -.7))
# the flame: pointed locks that all sweep up and to his left, short over the right temple, longest behind the crown; every one ends in a tip of its own
rn = random.Random(6); sweep = V((.42, .30, 1)).normalized()
for i, (a, e, r, L, c) in enumerate(((-20, 34, 1.15, 3.0, BL), (12, 36, 1.15, 3.6, BLL), (-48, 30, 1.1, 2.6, BLL), (42, 32, 1.1, 3.6, BL), (-74, 26, 1.1, 2.6, BL), (72, 28, 1.1, 3.2, BL), (-100, 24, 1.15, 2.8, BLL), (104, 28, 1.15, 3.6, BLL), (-132, 24, 1.2, 3.4, BL), (136, 26, 1.2, 4.0, BL), (170, 24, 1.2, 4.0, BLL), (-4, 52, 1.25, 4.8, BL), (-38, 50, 1.2, 3.7, BL), (34, 54, 1.25, 5.8, BL), (-72, 50, 1.2, 3.4, BLL), (74, 52, 1.2, 5.2, BLL), (-116, 50, 1.25, 4.4, BL), (120, 52, 1.25, 6.0, BL), (165, 52, 1.3, 6.2, BL), (-155, 50, 1.25, 5.4, BLL), (10, 74, 1.35, 7.0, BLL), (-70, 72, 1.3, 5.6, BL), (90, 74, 1.35, 8.4, BL), (160, 72, 1.35, 7.6, BLL))):
    p = H.on(a, e, .35); n = H.dir(a, e); w = V((rn.uniform(-.16, .16), rn.uniform(-.12, .12), 0)); d_ = (sweep+w+n*.42).normalized(); m = p+n*.95+d_*L*.34; tip = p+n*.55+d_*L+V((.25, .1, 0))*L*.18; ax = d_.cross(n); ax = ax.normalized() if ax.length > .15 else V((.3, -1, 0)).normalized(); lock([H.on(a, e-24, .05), p, p.lerp(m, .55)+n*.28, m, m.lerp(tip, .5)+n*.12, tip], r, c, .42, ax, 10, 5, .6)
HM = (M.Translation((0, -1.15, 24.3))@M.Rotation(.05, 4, 'X')@M.Scale(.60, 4)@M.Translation((0, 1.0, -21.0))) if RIG else M.Translation((-1.5, -3.9, 23.6))@M.Rotation(-.30, 4, 'Z')@M.Rotation(.14, 4, 'Y')@M.Rotation(.36, 4, 'X')@M.Scale(.60, 4)@M.Translation((0, 1.0, -21.0)); move(0, HM)
# ---- trunk upright, then leant forward from the waist --------------------------------------------------------------------------------------------------------------------------------------------------
n0 = len(sculpt.mesh.coords); LEAN = (M.Translation((0, .6, 17.0))@M.Rotation(.12, 4, 'X')@M.Translation((0, -.4, -17.0))) if RIG else M.Translation((-.1, .6, 17.0))@M.Rotation(-.10, 4, 'Z')@M.Rotation(-.10, 4, 'Y')@M.Rotation(.46, 4, 'X')@M.Translation((0, -.4, -17.0))
T = Trunk([(15.6, 0, .4, 2.5, 2.0), (17.0, 0, .35, 2.35, 1.85), (18.6, 0, .25, 2.55, 1.95), (20.6, 0, .15, 3.2, 2.25), (22.6, 0, .15, 3.65, 2.3), (24.0, 0, .25, 3.35, 2.0), (25.0, 0, .3, 2.1, 1.5), (25.8, 0, .2, 1.35, 1.25)])
fs = furrows(2, 14, deep=.14, wide=.06, slant=.2, reach=(.4, .9)); group('Shirt'); sheet(BL, lambda u, v: T.at(tau*v, 25.7-9.7*u, .02+fs(u, tau*v)), 40, 72, .14, loop=True, out=(0, .3, 21), tone=lambda u, v: .95+.8*fs(u, tau*v)); ring(BLD, (0, .2, 25.7), V((0, .1, 1)), 1.42, .22, .16, 30, 8)
group('Neck'); limb(SKIN['skin'], [(0, .3, 25.0, 1.15), (0, -.5, 27.6, 1.05)], 16)
op = lambda z: .22+.34*exp(-((z-20.6)/2.6)**2)+.25*step(23.6, 25.6, z); fv = furrows(4, 18, deep=.20, wide=.06, slant=.25, reach=(.35, .8)); tv = torn(6, (.06, .13), .9)
def vest(u, v): z = 25.5-(10.3-tv(v)*step(.7, 1, u))*u; o = op(z); t = o+(tau-2*o)*v; e = min(v, 1-v); return T.at(t, max(z, 15.7), .22+.75*step(18, 15.2, z)+fv(u, t)*step(0, .05, e)+.10*step(.05, 0, e))+V((0, 0, min(0, z-15.7)))
group('Vest'); G = sheet(OC, vest, 46, 100, .24, lining=OCD, out=(0, .3, 21), tone=lambda u, v: .96+.8*fv(u, tau*v))
for j in (1, -2): line(OCL, [(*G[i][j], 0 if i in (0, 46) else .11) for i in range(0, 47, 2)], X, 7, 2)
group('Belt'); P = [T.at(tau*j/50, 17.15+.35*sin(tau*j/50), .62) for j in range(50)]; strap(BR, P, [V((p.x, p.y-.35, 0)) for p in P], .55, .20, True); q = T.at(.25, 17.3, .86); buckle(GUARD, q, V((.25, -1, 0)), X, .55, .62, .11)
# pack: soft sack, rolled blanket on top, flap with a torn corner; it sits low between the shoulder blades
group('Pack')
with Skin(.17, 5, 2600): egg(BR, (.2, 3.9, 20.6), (3.0, 1.9, 3.4), n=24, r=14); egg(BR, (.2, 4.1, 18.6), (2.7, 1.9, 2.2), n=22, r=12); egg(BR, (-1.9, 3.7, 20.0), (1.3, 1.6, 2.6), n=16, r=10); egg(BR, (2.2, 3.7, 20.0), (1.3, 1.6, 2.6), n=16, r=10)
fp = furrows(8, 14, deep=.18, wide=.05, slant=.05, reach=(.8, 1.7)); Tube(BRL, [(-3.9, 3.9, 24.5, 1.25), (-2.0, 4.0, 24.8, 1.55), (.3, 4.05, 24.9, 1.62), (2.6, 4.0, 24.8, 1.55), (4.6, 3.9, 24.5, 1.30)], Y, 36, 8, fp)
for s in sides:
    for k in range(3): ring(BRD, (s*4.25+.35, 3.9, 24.5), X, .35+.32*k, .09, .08, 24, 6)
    P = [V((s*1.9+.2, 2.4, 24.9)), V((s*1.9+.2, 2.6, 26.1)), V((s*1.9+.2, 4.1, 26.7)), V((s*1.9+.2, 5.6, 25.8)), V((s*1.9+.2, 6.0, 24.2)), V((s*1.9+.2, 5.9, 21.5))]; P = [V(q) for q in sculpt.spline(P, 4)]; strap(BRD, P, [(q-V((q.x, 4.0, 23.6))) for q in P], .38, .12)
    Q = [V((s*2.3, 2.3, 24.6)), T.at(s*2.35, 24.6, .62), V((s*2.45, .35, 25.35)), T.at(s*.85, 24.1, .58), T.at(s*.95, 22.4, .58), T.at(s*1.15, 20.4, .62), T.at(s*1.45, 18.9, .66), T.at(s*2.0, 18.3, .75)]; Q = [V(q) for q in sculpt.spline(Q, 4)]; strap(BR, Q, [(q-V((q.x*.35, .9, q.z-.5 if q.z < 24.3 else 23.0))) for q in Q], .68, .20)
lock([V((4.3, 4.6, 25.2)), V((5.6, 4.6, 25.9)), V((6.9, 4.4, 25.5))], .5, TR, .3, V((0, 0, 1)), 8, 4, .6)                                # a rag that sticks out
move(n0, LEAN); Lp = lambda x, y, z: LEAN@V((x, y, z))
# ---- arms ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
SH = {1: Lp(3.45, .2, 23.6), -1: Lp(-3.45, .2, 23.6)}; EL = {1: V((8.0, .2, 20.0)), -1: V((-8.3, -1.5, 23.5))}; WR = {1: V((6.3, -4.1, 17.3)), -1: V((-5.0, -5.5, 21.6))}; TH = {1: V((-.42, -.10, .80)), -1: V((.62, .30, .72))}
if RIG: EL = {s: V((5.7*s, 1.0, 19.6)) for s in sides}; WR = {s: V((6.1*s, -1.7, 15.7)) for s in sides}; TH = {s: V((-.10*s, -.90, .30)) for s in sides}          # hanging arms, blades back along the forearm
FIST = {}
for s in sides:
    a, e, w = SH[s], EL[s], WR[s]; u, fw = (e-a).normalized(), (w-e).normalized(); L = (e-a).length; group('Sleeve%d' % s); fo = furrows(20+s, 30, deep=.24, wide=.028, slant=.03, reach=(1.0, 2.4)); print('arm', s, [round(x, 1) for x in a], round(L, 1), round((w-e).length, 1))
    Tube(BL, [(*(a-u*.9), .9, 1.0), (*(a+u*.2), 1.45, 1.5), (*(a+u*L*.45), 1.42, 1.46), (*(a+u*L*.80), 1.25, 1.28), (*(a+u*L*.93), 1.10, 1.12)], X, 40, 9, fo); ring(OCL, a+u*.1, u, 1.55, .20, .16, 32, 8)
    group('Arm%d' % s)
    with Skin(.11, 5, 1500): limb(SKIN['skin'], [(*(a+u*L*.7), .85), (*e, .88), (*(e+fw*1.4), .95), (*(e+fw*3.0), .78), (*w, .62)], 18, 3, Z); egg(SKIN['skin'], e+(u-fw).normalized()*.25, (.85, .85, .85), n=12, r=8)
    th = TH[s]; th = (th-fw*th.dot(fw)).normalized(); arm_ok('dagger %d' % s, s, a, e, w, fw, th, False); back = fw.cross(th)*(1 if s > 0 else -1); back = back if back.dot(V((s, -.3, .2))) > 0 else -back
    chk = orc_check = fk.orc.check_arm; fk.orc.check_arm = lambda *q, **k: None
    FIST[s] = (fw.copy(), th.copy()); g = fk.fist(s, [a, e, w], th, back, .36, 'Hand.L' if s > 0 else 'Hand.R', .56, SKIN['skin'], '3d4352'); fk.orc.check_arm = chk
    group('Glove%d' % s); T_, e1, e2 = frames([w-fw, w], Z)[0]; fg = furrows(30+s, 7, deep=.07, wide=.10, reach=(.5, 1.2)); gl = lambda q, v: w+fw*(-1.9+2.5*q)+(e1*cos(tau*v)+e2*sin(tau*v))*(.98+.10*sin(pi*q)+.20*q+fg(q, tau*v)); sheet(BR, gl, 12, 36, .14, loop=True, lining=BRD, out=w-fw*.6)
    for q in (.05, .35): Q = [gl(q, j/26) for j in range(26)]; strap(BRL, Q, [p-(w+fw*(-1.9+2.5*q)) for p in Q], .17, .07, True)
    # dagger, point down out of the fist
    d = -th; group('Grip'); Tube(BRD, [(*(g-d*1.9), .30), (*(g+d*1.7), .32)], X, 14, 6)
    for i in range(7): ring((BRL, BR)[i % 2], g-d*1.65+d*.50*i, d, .33, .17, .09, 16, 6)
    group('Metal_Guard'); egg(GUARD, g-d*2.1, (.45, .45, .45), n=12, r=8); sd = back.cross(d).normalized(); c = g+d*1.85; line(GUARD, [(*(c-sd*1.35-d*.25), 0), (*(c-sd*1.15-d*.12), .22, .26), (*c, .30, .36), (*(c+sd*1.15-d*.12), .22, .26), (*(c+sd*1.35-d*.25), 0)], d, 10, 4)
    group('Metal_Blade'); blade(STEEL, EDGE, [c+d*.1, c+d*2.5, c+d*5.0, c+d*8.6], sd, lambda q: 1.14-.12*q, .24, .62, 8)
    for z_ in (1, -1): line('5e6670', [(*(c+d*.7+sd.cross(d)*z_*.215), 0), (*(c+d*1.5+sd.cross(d)*z_*.235), .11, .04), (*(c+d*4.4+sd.cross(d)*z_*.235), .09, .04), (*(c+d*5.6+sd.cross(d)*z_*.20), 0)], sd, 7, 3)
# ---- legs: left one carries him, right knee drawn up, shin thrown back -------------------------------------------------------------------------------------------------------------------------------------------------
HIP = {1: V((1.35, .6, 15.9)), -1: V((-1.45, .5, 15.9))}; KNEE = {1: V((2.0, -1.0, 11.0)), -1: V((-4.1, -3.9, 12.7))}; ANK = {1: V((2.3, .5, 4.6)), -1: V((-2.6, 2.1, 10.2))}
if RIG: KNEE = {s: V((1.75*s, -.45, 10.5)) for s in sides}; ANK = {s: V((2.1*s, .45, 4.6)) for s in sides}
group('Hips')
with Skin(.15, 5, 1600): egg(TR, (0, .5, 16.2), (2.45, 1.95, 1.5), n=22, r=12); [limb(TR, [(*HIP[s], 1.75), (*HIP[s].lerp(KNEE[s], .25), 1.65)], 18) for s in sides]
for s in sides:
    h, k, a = HIP[s], KNEE[s], ANK[s]; d1, d2 = (k-h).normalized(), (a-k).normalized(); group('Breeches%d' % s); fb = furrows(40+s, 18, deep=.17, wide=.035, slant=.06, reach=(.6, 1.5)); q = k.lerp(a, .34)
    Tube(TR, [(*h, 1.55, 1.7), (*h.lerp(k, .5), 1.55, 1.6), (*(k-d1*.6), 1.35, 1.42), (*(k+(d1-d2)*.28), 1.36, 1.40), (*(k+d2*.7), 1.30, 1.34), (*q, 1.28, 1.30)], X, 40, 8, fb, lambda u, t: .95)
    egg(TR, k+(d1-d2).normalized()*.45, (.95, .95, .95), n=14, r=9); group('Cuff%d' % s); ring(BL, q+d2*.25, d2, 1.38, .52, .24, 34, 9); ring(BLD, q+d2*.72, d2, 1.22, .12, .14, 30, 7)
    group('Shin%d' % s); z0, z1 = q+d2*.6, a+d2*.35; fw_ = Tube(BR, [(*z0, 1.02), (*z0.lerp(z1, .4), 1.12), (*z1, .86)], X, 30, 7)
    for i in range(7):
        u = .05+.15*i; Q = [fw_.at(min(1, max(0, u+.07*(-1)**i*sin(tau*j/24+.6*i))), tau*j/24, .06) for j in range(24)]; strap((BRL, BR, blend(BRL, OC, .4))[i % 3], Q, [p-fw_.axis(u)[0] for p in Q], .36, .13, True)
    # round shoe; the left one flat on the ground, the right one hangs, its sole to the back
    group('Shoe%d' % s); fl_ = s > 0 or RIG; F = M.Identity(3) if fl_ else M.Rotation(.10, 3, 'Z')@M.Rotation(1.15, 3, 'X'); F = (M.Rotation(.18*s, 3, 'Z')@F) if fl_ else F; o = V((a.x, a.y, 2.0)) if fl_ else a+d2*1.1; at = lambda x, y, z: o+F@V((x, y, z)); m0 = len(sculpt.mesh.coords)
    with Skin(.12, 5, 1700): limb(BR, [(*a, .92), (*at(0, .2, -.1), 1.15)], 18); egg(BR, at(0, -1.5, -.55), (1.62, 2.1, 1.40), F.to_euler(), 24, 14); egg(BR, at(0, .5, -.7), (1.20, 1.35, 1.15), F.to_euler(), 20, 12)
    if fl_:
        for i in range(m0, len(sculpt.mesh.coords)): q = V(sculpt.mesh.coords[i]); sculpt.mesh.coords[i] = V((q.x, q.y, max(q.z, .30)))
    so = [at(1.34*sin(t)*(1-.16*max(0, -cos(t))), -.78-2.35*cos(t), -1.82 if fl_ else -1.72) for t in (tau*j/30 for j in range(30))]; line(BRD, [(*p, .22, .17) for p in so+so[:2]], F@Z, 7, 1); sculpt.mesh.surface([[sculpt.vertex(p, BRD) for p in so], [sculpt.vertex(at(0, -.7, -1.85 if fl_ else -1.75), BRD)]])

NS = (('.L', 1), ('.R', -1)); JT.update(legs={n: (HIP[s], KNEE[s], V((ANK[s].x, ANK[s].y, 2.3))) for n, s in NS}, arm={n: [SH[s], EL[s], WR[s]] for n, s in NS}, hands={n: FIST[s] for n, s in NS}, hips=V((0, .5, 16.2)), waist=V((0, .5, 18.6)), neck=LEAN@V((0, -.1, 25.4)), lid=HM.to_3x3()@-pe.pk.LID_OPEN, pack=(LEAN@V((0, 3.6, 24)), LEAN@V((0, 4.2, 18))))
done('Dagger_Runner', [('v', 0, 4, 38, (-.5, 0, 16.5)), ('k', -6, 2, 16, (-1.5, -4, 27.5)), ('l', 50, 12, 38, (0, 0, 16.5)), ('r', 165, 14, 38, (0, 0, 16.5)), ('s', -60, 8, 38, (0, 0, 16.5))], want=60000, metal={'Metal_': (.80, .28)})
