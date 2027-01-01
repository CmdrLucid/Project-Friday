"""kuriru.py - KURIRU (the name stands on the drawing in Japanese), a little girl of Nigel's people, after the official drawing: big bright eyes, short hair with a fringe and a flat HAIR CLIP in it (user: 'das ist eine Haarspange', no horn),
long ears straight to the sides, soft rolled collar, short cape with a fringe, robe to the ground, wide cuffs, round stitched shoes.  Height of a child = 21.33 (two thirds of an adult).  Colours are ours.   blender -b -P recipes/drawn/kuriru.py -- --preview"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *
import peoplekit as pe
SKIN = dict(skin='f4c49c', warm='e8987c', shade='bb7a58', deep='6a3420'); HA, HAL, HAD = 'b9652c', 'c87436', '8a4519'; CA, CAL, CAD = '4f8f6a', '7bb98f', '2c5a42'; FR = 'ecdfb8'; RO, ROL, ROD = 'e6d6b0', 'f3e8cc', 'a8926a'; SH, SHL, SHD = '9a5a30', 'c98a54', '4a2814'; CLIP = 'd8344a'
start()
pe.people(**SKIN, skull=pe.CHILD, lean=0, wide=1., jaw=.80)
egg_ = pe.egg; pe.egg = lambda c, loc, size, *a, **k: egg_(c, (0, loc[1]+.42, 21.42), (1.25, 1.12, .80), *a, **k) if tuple(size)[2] == .95 and loc[0] == 0 else egg_(c, loc, size, *a, **k)          # a small soft chin, no pad (user: 'Kinn passt noch nicht')
pe.head(dict(iris=('3a2410', '8a5a22', '140c08'), z=25.0, tilt=.06, low=.78, high=1.12, x0=.92, w=2.15, lashes=True, big=1.30, lash='3a1a10'), dict(tint=HAD, z=27.75, r=.13, inner=.02, outer=-.05, arch=.42), 'button', 'smile', None, None, None, 1.7, 1.35, side=.06, folds=0)
H = Hair(pe.clay.tree, 9); fr = lambda x, z, d=0.: pe.clay.tree.ray_cast(V((x, -30, z)), Y)[0]-Y*d
group('Face'); egg('7a4428', fr(-.15, 21.75, .0), (.09, .05, .09), n=8, r=5)          # beauty spot under the mouth
group('Ear')
for s in sides:
    group('Ear%d' % s)                                            # long, nearly level, a little up
    with Skin(.11, 4, 900): limb(SKIN['skin'], [(s*4.2, -.3, 24.4, .80), (s*5.0, -.35, 24.7, .75)], 12); line(SKIN['skin'], [(s*4.1, -.4, 23.9, 0), (s*5.1, -.4, 24.7, 1.25, .42), (s*6.9, -.1, 25.5, 1.18, .38), (s*9.0, .4, 26.5, .70, .28), (s*11.3, 1.0, 27.7, 0)], V((.40*s, 0, -.91)), 16, 4)
    line(SKIN['warm'], [(s*4.9, -.84, 24.6, 0), (s*6.7, -.52, 25.4, .74, .10), (s*8.7, .02, 26.4, .38, .08), (s*10.1, .5, 27.1, 0)], V((.40*s, 0, -.91)), 10, 3)
group('Hair')                                              # a smooth round crown, as drawn: one combed cap, only its ends are pointed locks
pe.shell(HA, lambda t: 28.9 if abs(t) < 40 else 28.9-(abs(t)-40)*.13 if abs(t) < 75 else 24.3-(abs(t)-75)*.030, 1.05, 11, .07, .5, V((-.3, .9, 32.3)), 'Hair')
o_ = lambda a, e, d=1.05: H.on(a, e, d)
def wedge(a0, e0, a1, e1, x, z, r, c, tip):                 # a broad lock of the fringe: lies on the cap, comes off it at the brow, ends in a point
    h = pe.clay.tree.ray_cast(V((max(-4.2, min(4.2, x)), -40, z+1.0)), Y)[0] or H.on(x*13, 0); e = V((x, h.y-.50, z+1.0)); lock([o_(a0, e0, .75), o_((a0*2+a1)/3, e0-(e0-e1)*.35, 1.06), o_(a1, e1, 1.12), o_(a1, e1, 1.0).lerp(e, .55)+V((0, -.12, .05)), e, e+V(tip)], r, c, .34, V((cos(radians(a1)), sin(radians(a1)), 0)), 12, 5, .35)
for a0, e0, a1, e1, x, z, r, c, tip in ((-34, 62, -58, 30, -4.1, 23.6, 1.05, HA, (-.25, .1, -1.3)), (-26, 64, -42, 36, -3.0, 25.4, 1.05, HAL, (.30, -.05, -1.2)), (-16, 66, -27, 40, -1.9, 26.2, 1.0, HA, (.35, -.05, -1.1)), (-6, 68, -10, 42, -.7, 26.7, .95, HAL, (.35, -.04, -1.0)), (8, 68, 8, 42, .55, 26.5, 1.0, HA, (-.30, -.04, -1.1)), (18, 66, 25, 40, 1.8, 26.2, 1.0, HAL, (-.35, -.05, -1.1)), (28, 64, 42, 36, 3.0, 25.2, 1.05, HA, (-.25, -.05, -1.3)), (36, 62, 58, 30, 4.1, 23.4, 1.05, HAL, (.2, .1, -1.4))): wedge(a0, e0, a1, e1, x, z, r, c, tip)
for i, (a, z1, r) in enumerate(((-72, 20.9, 1.05), (72, 20.7, 1.05), (-96, 20.5, 1.15), (96, 20.3, 1.15), (-120, 20.3, 1.3), (120, 20.1, 1.3), (-146, 20.0, 1.4), (146, 20.2, 1.4), (-170, 19.8, 1.4), (170, 20.0, 1.4))):
    p = o_(a, 2, .95); t_ = V((cos(radians(a)), sin(radians(a)), 0)); n_ = H.dir(a, 0); L = p.z-z1; lock([o_(a*.95, 44, .70), o_(a, 24, .98), p, p-Z*L*.45+n_*.10, p-Z*L*.78+n_*.22, p-Z*L+n_*.40+t_*(.35 if i % 4 < 2 else -.35)], r, (HA, HAL, HA)[i % 3], .34, t_, 12, 5, .45)
for a, e, t1, t2, r in ((-80, 46, (-2.2, .1, .15), (-4.6, .3, 1.15), .70), (-88, 30, (-1.9, .2, -.35), (-3.9, .5, .25), .62), (-74, 58, (-1.8, 0, .8), (-3.4, .2, 2.0), .50)): p = o_(a, e, .9); lock([o_(a*.6, e+26, .8), p, p+V(t1), p+V(t2)], r, HAL, .36, V((.2, 1, .2)), 10, 5, .55)          # locks the wind lifts to her right
# the clip: a flat bar with round ends that lies on the fringe and holds a strand, two studs
hair_ = solid(); q = [hair_.ray_cast(V((x, -40, z)), Y) for x, z in ((-1.72, 30.9), (-1.66, 29.9), (-1.62, 28.9), (-1.60, 27.9), (-1.60, 27.1))]; P = [h[0] for h in q]; y0 = [p.y for p in P]; P = [V((p.x, min(p.y, (y0[max(i-1, 0)]+y0[min(i+1, 4)])/2)-.10, p.z)) for i, p in enumerate(P)]; group('Clip'); P = [V(p) for p in sculpt.spline(P, 4)]; N = [X.cross(P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized()*(1) for i in range(len(P))]; N = [n if n.y < 0 else -n for n in N]; m = len(P)
strap(CLIP, P, N, lambda u: .52*sqrt(max(.08, 1-(2*u-1)**8)), .15)
for i in (3, m-4): egg('ffe9a8', P[i]+N[i]*.17, (.19, .12, .19), n=10, r=6)
HM = M.Translation((0, -.35, 15.25))@(M.Rotation(-.10, 4, 'Z')@M.Rotation(-.03, 4, 'Y')@M.Rotation(.04, 4, 'X') if not RIG else M.Identity(4))@M.Scale(.512, 4)@M.Translation((0, .6, -20.75)); move(0, HM)

# ---- robe: bell to the ground, wide folds, lies on the shoes -----------------------------------------------------------------------------------
fo = furrows(5, 16, u=(.25, 1), deep=.16, wide=.07, slant=.25, reach=(.3, .8)); hem = lambda t: 1.55+.28*sin(2*t+.8)+.18*sin(5*t)-.35*max(0, -cos(t))
def robe(u, v):
    t = tau*v; z = 13.6+(hem(t)-13.6)*u; k = u**.9; w, h = 2.15+2.35*k, 1.85+1.85*k; f_ = .20*u**1.5*sin(7*t+1.2*sin(2*t))+fo(u, t); return V(((w+f_)*sin(t), .25-(h+f_)*cos(t), z))
group('Robe'); sheet(RO, robe, 44, 110, .20, loop=True, lining=ROD, out=(0, .2, 7), tone=lambda u, v: .97+.7*fo(u, tau*v)+.05*sin(7*tau*v+1.2*sin(2*tau*v))*u)
line(ROL, [(*(robe(1, j/60)+V((0, 0, .15))), .20, .17) for j in range(-1, 62)], Z, 8, 1)
for s in sides: q = robe(.52, .5*(1-s)/1+.045*s if s < 0 else .045); egg(ROD, q-Y*.02, (.13, .07, .13), n=8, r=5); q = robe(.55, (1+.135*s) % 1); egg(ROD, q-Y*.02, (.13, .07, .13), n=8, r=5)          # four small buttons of the drawing
line(ROD, [(*(robe(.50, .97)-Y*.03), 0), (*(robe(.505, 1-.0)-Y*.03), .045), (*(robe(.50, .03)-Y*.03), 0)], Z, 5, 3)
# ---- sleeves, cuffs, mitten hands ------------------------------------------------------------------------------------------------------------------
for s in sides:
    a, e, w = V((1.6*s, .25, 12.0)), V((2.85*s, .45, 9.0)), V((3.55*s, -.35, 6.15)); u, f = (e-a).normalized(), (w-e).normalized(); group('Sleeve%d' % s); fs = furrows(20+s, 12, deep=.14, wide=.05, slant=.05, reach=(.7, 1.6))
    Tube(RO, [(*a, 1.0, 1.1), (*(a+u*1.3), 1.15, 1.25), (*e, 1.10, 1.15), (*(e+f*1.5), 1.15, 1.2), (*(w-f*.2), 1.12, 1.15)], X, 36, 7, fs)
    T_, e1, e2 = frames([w-f, w], X)[0]; cu = lambda u_, v, l=0.: w-f*1.55+f*1.75*u_+(e1*cos(tau*v)+e2*sin(tau*v))*(1.25+.10*sin(pi*u_)+.07*sin(3*tau*v+s)+l); sheet(ROL, cu, 9, 40, .22, loop=True, lining=ROD, out=w-f*.7)
    for uu in (.12, .9): line(ROD, [(*cu(uu, j/36, .01), .045, .045) for j in range(-1, 38)], f, 5, 1)
    hand(w+f*.35, f+V((-.05*s, -.10, 0)), V((-s, -.1, 0)), s, SKIN['skin'], .50, (.28, .32, .36, .42), (1, 1.0, .8), (.45, .15), .05, nail='f0b09a', wrist=.9, tris=1300, long_=.85)
# ---- cape with fringe, rolled collar ------------------------------------------------------------------------------------------------------------------
fc = furrows(31, 14, u=(.15, .95), deep=.15, wide=.08, slant=.28, reach=(.3, .8)); low = lambda t: 9.15+.32*cos(t)-.25*abs(sin(t))+.14*sin(3*t+1)
def cape(u, v, l=0.):
    t = tau*v; z = 14.9+(low(t)-14.9)*u; k = sin(pi/2*min(1, u*1.02))**.85; w, h = 1.35+3.25*k, 1.30+1.85*k; d = fc(u, t)+l+.08*u*sin(6*t); return V(((w+d)*sin(t), .15-(h+d)*cos(t), z-.25*u*0))
group('Cape'); sheet(CA, cape, 34, 110, .22, loop=True, lining=CAD, out=(0, .2, 11), tone=lambda u, v: .96+.8*fc(u, tau*v)); line(CAL, [(*cape(.965, j/70, .03), .15, .09) for j in range(-1, 72)], Z, 7, 1)
group('Fringe'); rnd = random.Random(3)
for j in range(92): v = j/92+rnd.uniform(-.002, .002); p = cape(.985, v, .02); q = V((p.x, p.y-.15, 0)).normalized(); L = .95+rnd.uniform(-.15, .15); line(FR, [(*(p+Z*.12), 0), (*(p+q*.03), .125, .09), (*(p+q*.10-Z*L*.6), .125, .09), (*(p+q*.12-Z*L), .08, .06), (*(p+q*.12-Z*(L+.08)), 0)], V((-q.y, q.x, 0)), 6, 2, )
fr_ = lambda u, t: .22*abs(sin(pi*(u*2.7+.22*sin(t*1+.5)+.14*sin(2*t+1))))**.75
def roll(u, v): t = tau*v; z = 15.75+.10*cos(t)-(2.35+.75*cos(t))*u; k = u**.7; return V(((1.22+1.45*k+fr_(u, t))*sin(t), .15-(1.18+1.40*k+fr_(u, t))*cos(t)-.15, z))
group('Collar'); sheet(CAL, roll, 26, 80, .20, loop=True, lining=CAD, out=(0, 0, 14.4), tone=lambda u, v: .80+1.0*fr_(u, tau*v)); body(CAD, [(13.8, 0, .0, 0, 0), (13.85, 0, 0, 1.3, 1.2), (15.5, 0, 0, 1.15, 1.1), (15.55, 0, 0, 0, 0)], 30)
# ---- shoes: round, stitched cap ---------------------------------------------------------------------------------------------------------------------------
for s in sides:
    group('Shoe%d' % s); o = V((2.15*s, -.35, 0)); tn = M.Rotation(.34*s, 3, 'Z'); at = lambda x, y, z: o+tn@V((x, y, z)); n0 = len(sculpt.mesh.coords)
    with Skin(.13, 4, 1500): egg(SH, at(0, -1.45, 1.05), (1.72, 2.25, 1.35), (0, 0, .34*s), 24, 14); egg(SH, at(0, .9, 1.15), (1.35, 1.5, 1.25), (0, 0, .34*s), 20, 12); limb(SH, [(*at(0, .7, 1.5), 1.15), (*at(0, .7, 3.0), 1.1)], 18)
    for i in range(n0, len(sculpt.mesh.coords)): q = V(sculpt.mesh.coords[i]); sculpt.mesh.coords[i] = V((q.x, q.y, max(q.z, .28)))
    tr_ = solid_ = BVHTree.FromPolygons([V(q) for q in sculpt.mesh.coords[n0:]], [[i-n0 for i in f_] for f_ in sculpt.mesh.faces if min(f_) >= n0]); seam = []
    body(SHD, [(0, *at(0, -.55, 0).xy, 0, 0)], 1) if False else None
    for i in range(33): t = tau*i/32; q = at(1.50*sin(t), -.50-2.85*cos(t), .18); seam.append((*q, .24, .20))
    line(SHD, seam+seam[1:3], Z, 8, 1); sculpt.mesh.surface([[sculpt.vertex(V(q[:3]), SHD) for q in seam[:-1]], [sculpt.vertex(at(0, -.5, .1), SHD)]])
    S_ = [tr_.ray_cast(at(0, 1.0, 1.05)+(tn@V((sin(t), -cos(t), .0)))*9, -(tn@V((sin(t), -cos(t), 0))))[0] for t in np.linspace(-1.25, 1.25, 12)]; S_ = [p for p in S_ if p]; line(SHD, [(*p, 0 if i in (0, len(S_)-1) else .05) for i, p in enumerate(S_)], Z, 5, 2)
    for a, b in zip(S_, S_[1:]): c = (a+b)/2; n = (c-at(0, 0, 1.05)).normalized(); d = (b-a).normalized(); [line(FR, [(*(c+d*.16*k+Z*.17+n*.03), 0), (*(c+n*.07), .05), (*(c-d*.16*k-Z*.17+n*.03), 0)], n, 5, 1) for k in (1, -1)]

S_ = {n: (V((1.6*s, .25, 12.0)), V((2.85*s, .45, 9.0)), V((3.55*s, -.35, 6.15))) for n, s in (('.L', 1), ('.R', -1))}; f_ = {n: (q[2]-q[1]).normalized() for n, q in S_.items()}
JT.update(legs={n: (V((1.3*s, .3, 7.6)), V((1.75*s, -.25, 4.3)), V((2.15*s, .35, 1.5))) for n, s in (('.L', 1), ('.R', -1))}, arm=S_, hands={n: (f_[n], (V((-.1*s, -1, 0))-f_[n]*V((-.1*s, -1, 0)).dot(f_[n])).normalized()) for n, s in (('.L', 1), ('.R', -1))}, hips=V((0, .3, 8.0)), waist=V((0, .3, 9.6)), neck=V((0, .1, 14.6)),
          lid=HM.to_3x3()@-pe.pk.LID_OPEN, ear={s: (HM@V((s*4.3, -.35, 24.5)), HM@V((s*10, .6, 27))) for s in sides})
done('Kuriru', [('v', 0, 4, 27, (0, 0, 10.6)), ('k', -4, 3, 10.5, (0, -1, 18.2)), ('l', 50, 12, 27, (0, 0, 10.6)), ('r', 165, 14, 27, (0, 0, 10.6)), ('s', -60, 8, 27, (0, 0, 10.6))], height=21.33, want=44000)
