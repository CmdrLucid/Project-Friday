"""dwarf_elder.py - the OLD DWARF after the official drawing (user 2027-01-01: 'ein Zwerg'; 'bitte ueberall nochmal genau auf die Zeichnungen schauen'): stout, grey hair to the shoulders under a headband, one eye screwed up, the other
open under a raised brow, round nose, thick moustache and a LONG POINTED beard to the breast, coat with a standing collar and shoulder pieces with long fringes, cape behind, both gloved hands hold on to HIS OWN BELT before the
belly (user 2027-01-02: 'haelt sich einfach nur an seinem eigenen Guertel fest'; until then it was a short rod), wide breeches tied at the knee, big turned down boots.  Height 27.5 like our other dwarves.  Colours are ours.   blender -b -P recipes/drawn/dwarf_elder.py -- --preview"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *
import peoplekit as pe
SKIN = dict(skin='e2a277', warm='cc7a5c', shade='a0633f', deep='57301c'); HA, HAL, HAD = 'b4b2ac', 'd8d6ce', '77756f'; CO, COL, COD = '37507e', '5874a8', '1f3054'; TR, GO, GOL = 'c8963a', 'd9a93e', 'f0d080'; CP, CPD = '8c2f2c', '55181a'; GL, GLD = 'b98a52', '7c5730'; BR, BRD = '8a7a5c', '5b4e38'; BO, BOL, BOD = '5e3a22', '8c6238', '2c190e'; BAND = 'a83a30'
start()
# ---- head ------------------------------------------------------------------------------------------------------------------------------------------------------------
pe.people(**SKIN, skull=pe.MAN, lean=0, wide=1.05)
E_ = pe.eye; pe.eye = lambda s, **k: E_(s, **k) if s < 0 else None                                    # his right eye is open, the left one screwed up
pe.head(dict(iris=('2a1a10', '6a4a28', '120c08'), z=25.55, tilt=.10, low=.34, high=.52, bag=True, big=1.0, look=.02), None, 'big', None, None, 'round', None, 2.6, 1., folds=.5); pe.eye = E_
f = lambda x, z, d=0.: pe.clay.tree.ray_cast(V((x, -30, z)), Y)[0]-Y*d; H = Hair(pe.clay.tree, 12)
group('Face')
line(SKIN['skin'], [(*f(.75, 25.75, -.1), 0), (*f(1.3, 26.05, .05), .36, .30), (*f(2.1, 26.1, .06), .40, .32), (*f(3.0, 25.75, -.02), .22, .2), (*f(3.4, 25.5, -.1), 0)], Z, 10, 3); line(SKIN['skin'], [(*f(.9, 25.0, -.1), 0), (*f(1.5, 24.95, .06), .30, .28), (*f(2.3, 25.1, .05), .30, .26), (*f(3.0, 25.35, -.1), 0)], Z, 10, 3)
line('2a160e', [(*f(.85, 25.45, .12), 0), (*f(1.5, 25.42, .20), .075), (*f(2.3, 25.50, .19), .08), (*f(3.05, 25.42, .05), 0)], Y, 7, 3)
for z1 in (25.95, 25.45, 24.95): line(SKIN['shade'], [(*f(3.1, 25.45, .02), 0), (*f(3.5, (25.45+z1)/2, .02), .05), (*f(3.85, z1, .01), 0)], Y, 6, 3)                                   # laughing lines beside it
for k in range(3): line(SKIN['shade'], [(*f(-1.7+.4*k, 28.0+.35*k, .0), 0), (*f(0, 28.15+.38*k, .02), .05), (*f(1.8-.4*k, 27.85+.35*k, .0), 0)], Y, 6, 3)                          # furrows of the brow
for s, zi, zo, up in ((-1, 27.0, 27.15, .75), (1, 26.75, 26.45, .20)):                                 # bushy brows, the right one raised
    for i in range(9): u = i/8; x = s*(.55+2.9*u); z = zi+(zo-zi)*u+up*sin(pi*min(1, u*1.1)); p = f(x, z, .10); lock([p-V((s*.25, 0, .1)), p+V((s*.12, -.34, .10)), p+V((s*.55, -.42, .05+.25*(1-u))), p+V((s*.95, -.22, -.12+.3*(1-u)))], .30*(1-.35*u), (HAL, HA)[i % 2], .6, Z, 8, 3, .5)
# beard: full from ear to ear, runs down to a long point; locks over a melted core
group('Beard')
with Skin(.16, 5, 2200) as core:
    for s in sides: egg(HA, (s*3.7, -2.6, 22.9), (1.0, 1.6, 2.0), (0, s*.2, s*.3), 14, 9); egg(HA, (s*2.5, -4.4, 21.6), (1.6, 1.5, 1.7), n=16, r=10)
    egg(HA, (0, -5.0, 20.8), (2.9, 1.5, 1.8), n=20, r=12); limb(HA, [(0, -5.0, 20.6, 2.5), (0, -5.4, 18.0, 2.3), (0, -5.6, 15.4, 1.7), (0, -5.5, 13.0, .95), (.1, -5.3, 11.2, .25)], 20, 4)
rn = random.Random(5)
for row, (n, z0, L, w, r) in enumerate(((5, 15.6, 4.6, 1.3, .60), (7, 18.4, 5.6, 2.2, .72), (8, 20.6, 6.0, 3.0, .78), (8, 22.2, 4.2, 3.7, .72))):
    for i in range(n):
        q = -1+2*(i+.5)/n; x = q*w; P = []
        for k in range(5):
            u = k/4; z = z0-L*u; xx = x*(1-.55*u*(z0/20))+.16*sin(3*u+i*2.1); h = core.tree.ray_cast(V((xx, -30, z)), Y)[0]; y = h.y if h else -5.6+1.2*abs(q); P.append(V((xx, y-.16-.20*sin(pi*u), z)))
        lock(P, r, (HA, HAL, HA, HAD)[(i+row) % 4], .42, X, 9, 3, .55)
for s in sides:                                            # moustache, two heavy wings
    for j, (dz, r, L, c) in enumerate(((0, .78, 1., HAL), (-.35, .62, .85, HA), (.28, .5, .7, HAL))): lock([(-s*.15, f(0, 23.3).y-.35, 23.25+dz*.5), (s*.9*L, f(.9, 23.2).y-.75, 23.1+dz), (s*2.1*L, f(2, 22.8).y-.95, 22.2+dz), (s*3.0*L, f(2.6, 22).y-1.05, 20.8+dz), (s*3.25*L, f(2.6, 22).y-1.0, 19.5+dz)], r, c, .6, Z, 11, 4, .6)
line('5a201a', [(*f(-.55, 22.2, .8), 0), (*f(0, 22.05, 1.0), .22, .12), (*f(.55, 22.2, .8), 0)], Z, 8, 3)
# hair: thin on the crown, to the shoulders; band round the brow
group('Hair'); H.cap(HA, lambda a: 38-step(25, 55, abs(a))*16-step(88, 130, abs(a))*46, .34)
for i, a in enumerate((-176, -158, -140, -126, 176, 158, 140, 126)): H.hang(a, 17.0+.8*(i % 3), 1.35, (HA, HAD)[i % 2], .45, (a*.08, 86), .7, .25, i, flat=.38)
for i, a in enumerate((-167, -149, -132, 167, 149, 132)): H.hang(a, 16.4+1.2*((i*3) % 4)/2, 1.5, (HAL, HA, HA)[i % 3], .62, (a*.08, 86), .5, .25, i*1.7, flat=.30)
for x, r, c in ((-3.7, 1.0, HAL), (3.7, 1.0, HA), (-2.6, .95, HA), (-1.3, .95, HAL), (0, .95, HA), (1.3, .95, HAL), (2.6, .95, HA)): H.fringe(x, 29.4, r, c, (x*2, 82), .42, .34, tip=(x*.1, -.02, -.3))
for a, e, t_ in ((-88, 46, (-1.9, .2, .3)), (84, 50, (1.7, .3, .9)), (96, 36, (1.9, .5, -.3))): p = H.on(a, e, .5); lock([H.on(a*.7, e+28, .5), p, p+V(t_)*.55-Z*.2, p+V(t_)], .34, HAL, .4, V((0, 1, .3)), 8, 5, .5)        # wisps
group('Band'); hh = solid(); P = []
for i in range(48): t = tau*i/48; q = V((sin(t), -cos(t), 0)); o = V((0, -.4, 28.55+.25*cos(t))); h = hh.ray_cast(o+q*12, -q)[0]; P.append((h or o+q*4.6)+q*.02)
for _ in range(4): P = [(P[i-1]+P[i]*2+P[(i+1) % 48])/4 for i in range(48)]
P = [p+V((p.x, p.y+.4, 0)).normalized()*.14 for p in P]; strap(BAND, P, [V((p.x, p.y+.4, 0)) for p in P], .62, .16, True)
move(0, M.Translation((0, -.75, 19.1))@M.Rotation(.10, 4, 'X')@M.Rotation(-.04, 4, 'Y')@M.Scale(.575, 4)@M.Translation((0, .6, -20.6)))
HEAD_ = len(sculpt.mesh.coords)

# ---- trunk, coat ---------------------------------------------------------------------------------------------------------------------------------------------------------
T = Trunk([(7.6, 0, .5, 4.3, 3.8), (9.0, 0, .35, 4.35, 3.95), (11.0, 0, .1, 4.35, 4.05), (13.0, 0, .05, 4.3, 3.85), (15.0, 0, .2, 4.35, 3.35), (16.8, 0, .3, 4.3, 2.95), (18.0, 0, .35, 3.4, 2.5), (18.9, 0, .35, 2.2, 2.0), (19.8, 0, .35, 1.7, 1.7)])
fc = furrows(7, 18, deep=.16, wide=.06, slant=.14, reach=(.4, 1.0)); hem = lambda t: 6.0+.25*sin(2*t+1)+.15*sin(5*t)
def coat(u, v, l=0.): t = tau*v; z = 19.0+(hem(t)-19.0)*u; k = max(0, (9.2-z)/3); return T.at(t, max(z, 7.6), .10+.75*k+fc(u, t)+.16*k*sin(6*t)+l-.38*exp(-((z-9.25)/.95)**2))+V((0, 0, min(0, z-7.6)))
group('Coat'); sheet(CO, coat, 46, 110, .26, loop=True, lining=COD, out=(0, .2, 12), tone=lambda u, v: .96+.8*fc(u, tau*v)); line(COL, [(*(coat(.995, j/70)+Z*.1), .17, .16) for j in range(-1, 72)], Z, 8, 1)
for a in (-.66, .66): line(COD, [(*coat(u, (a+.10*(u-.5)*(1 if a > 0 else -1))/tau % 1, .03), 0 if u in (.12, 1) else .07) for u in np.linspace(.12, 1, 14)], X, 6, 2)                         # the two long seams of the drawing
line(COD, [(*coat(u, .0, .05), 0 if u in (.2, 1) else .08) for u in np.linspace(.2, 1, 14)], X, 6, 2)
for z in (.48, .88): egg(GO, coat(z, .018, .16), (.30, .17, .30), n=12, r=8)
# standing collar, laid open in front: two stiff leaves
group('Collar')
for s in sides:
    def leaf(u, v, s=s): a = s*(.28+2.9*v); o = .15+.85*u; z = 20.9-1.9*u-.95*max(0, cos(a))*(.3+.7*u)+.35*(1-u)*(1-cos(a))/2; w = 2.0+1.55*u**.9; return V((w*sin(a), .35-(w*.92)*cos(a)-.35*max(0, cos(a))*u, z))
    sheet(CO, leaf, 12, 30, .24, lining=COL, out=(0, .3, 18), tone=lambda u, v: .95); line(GO, [(*leaf(1, v), 0 if v == 1 else .13) for v in np.linspace(0, 1, 16)], Z, 7, 2); line(GO, [(*leaf(u, 0), .13 if 0 < u < 1 else .13) for u in np.linspace(0, 1, 6)], X, 7, 2)
# ---- arms: coming together before the belly --------------------------------------------------------------------------------------------------------------------------------------------
SH = {s: V((4.35*s, .3, 16.6)) for s in sides}; EL = {s: V((6.0*s, .0, 11.7)) for s in sides}; WR = {1: V((3.75, -3.55, 10.25)), -1: V((-3.75, -3.55, 10.35))}; rod = V((1, 0, .0)).normalized(); GR = {}
for s in sides:
    a, e, w = SH[s], EL[s], WR[s]; u, fw = (e-a).normalized(), (w-e).normalized(); group('Sleeve%d' % s); fs = furrows(40+s, 24, deep=.24, wide=.032, slant=.05, reach=(.8, 1.9))
    Tube(CO, [(*(a+V((-1.6*s, 0, .7))), 1.4, 1.6), (*(a+V((-.3*s, 0, .1))), 2.0, 2.1), (*(a+u*1.6), 2.15, 2.2), (*(e-u*.6), 1.95, 2.0), (*(e+fw*.6), 1.95, 2.0), (*(e+fw*2.0), 1.62, 1.66), (*(w-fw*1.3), 1.15, 1.2)], X, 46, 8, fs)
    # glove with a wide cuff
    group('Cuff%d' % s); T_, e1, e2 = frames([w-fw, w], Z)[0]; fq = furrows(50+s, 6, deep=.10, wide=.10, reach=(.4, .9)); sheet(GL, lambda q, v: w-fw*(2.7-2.5*q)+(e1*cos(tau*v)+e2*sin(tau*v))*(2.05-.85*q**.8+.12*sin(pi*q)+fq(q, tau*v)), 14, 44, .22, loop=True, lining=GLD, out=w-fw*1.5, tone=lambda q, v: .95+fq(q, tau*v)); line(GOL, [(*(w-fw*2.66+(e1*cos(tau*j/30)+e2*sin(tau*j/30))*2.03), .13, .13) for j in range(-1, 32)], fw, 7, 1)
    th = -rod*s; kn = (fw*.55+V((-.42*s, -.62, -.10))).normalized(); th = (th-kn*th.dot(kn)).normalized(); arm_ok('%+d' % s, s, a, e, w, kn, th, False)
    g = fk.fist(s, [a, e, w], V((-.62*s, -.35, .62)), V((.35*s, -.75, .35)), .42*.62, 'Hand.L' if s > 0 else 'Hand.R', .68, GL, GL); info_ = g; print('grip', s, [round(x, 2) for x in g])
    GR[s] = g
# the belt: broad leather round the coat, in front drawn forward a little by the two fists; between them a plain piece of it is seen, as in the drawing
group('Belt'); BE, BEL, BED = '6a3d1e', '9a6434', '3a1f0e'; WB = .78; P = []; N = []
for i in range(41): t = .80+(tau-1.60)*i/40; q = T.at(t, 9.25, .12); P.append(q); N.append(q-V((0, .1, 9.25)))
end, beg = P[-1], P[0]; front = [end, GR[-1]+V((-.95, .55, -.22)), GR[-1], GR[-1].lerp(GR[1], .5)-Y*.10, GR[1], GR[1]+V((.95, .55, -.22)), beg]; F_ = [V(q) for q in sculpt.spline(front, 7)][1:-1]; P += F_; N += [(q-V((0, -1.0, q.z))).normalized() for q in F_]
strap(BE, P, N, WB, .17, True)
for dz in (-1, 1): line(BEL, [(*(p+V((n.x, n.y, 0)).normalized()*.16+Z*dz*WB*.80), .075, .06) for p, n in zip(P+P[:2], N+N[:2])], Z, 7, 1)          # raised seams along both edges
for i in range(6, 36, 5): egg(GO, P[i]+V((N[i].x, N[i].y, 0)).normalized()*.20, (.17, .17, .17), n=9, r=6)
# index finger of the right hand, hidden in the fist until he points
hw = (WR[-1]-EL[-1]).normalized(); FB = GR[-1]+rod*.62-hw*.25+Z*.1; group('Finger'); limb(GL, [(*FB, .44), (*(FB+hw*1.1), .43), (*(FB+hw*2.1), .36)], 14, 4)
# ---- shoulder pieces with fringes ------------------------------------------------------------------------------------------------------------------------------------------------------------
for s in sides:
    group('Epaulette%d' % s); c = SH[s]+V((.75*s, -.1, .55)); ax = V((.50*s, 0, .87)); ex, ey = V((.87, 0, -.50*s)), V((0, 1, 0)); R1, R2 = 2.55, 2.45
    dome = lambda u, v, l=0.: c+(ex*cos(tau*v)*R1+ey*sin(tau*v)*R2)*(sin(pi/2*u)*(1+l))+ax*(1.55*cos(pi/2*u)-.15)
    sheet(TR, dome, 12, 44, .2, loop=True, out=c-ax*2, tone=lambda u, v: .95); line(GOL, [(*dome(1, j/36, .02), .24, .22) for j in range(-1, 38)], ax, 9, 1); line(GOL, [(*dome(.62, j/36, .01), .09, .07) for j in range(-1, 38)], ax, 7, 1)
    P = [V((s*1.5, -.2, 19.0)), V((s*2.3, -.25, 18.75)), V((s*3.2, -.2, 18.35)), c+ax*1.5]; strap(TR, P, [Z]*4, .75, .15); egg(GO, P[1]+Z*.22, (.3, .3, .2), n=12, r=8)
    for j in range(40):
        v = j/40; p = dome(1, v, .03); o = (p-c); o = (o-ax*o.dot(ax)).normalized()
        if o.x*s < -.72: continue                          # none towards the neck
        L = 2.1+.35*sin(j*2.3); g_ = V((0, 0, -1)); line((GOL, TR)[j % 2], [(*(p+Z*.1), 0), (*(p+o*.08), .19, .14), (*(p+o*.35+g_*L*.5), .20, .15), (*(p+o*.34+g_*L), .15, .12), (*(p+o*.33+g_*(L+.1)), 0)], V((-o.y, o.x, 0)) if abs(o.z) < .95 else X, 7, 3)
# ---- cape behind -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
fk2 = lambda u, v: .55*u**.7*sin(v*21+.6)+.22*u*sin(v*47)
def cape(u, v): a = 1.05+(tau-2.1)*v; z = 18.9-15.2*u+.30*sin(v*9)*u; w, h = 3.2+3.4*u**.55, 2.5+2.75*u**.55; d = fk2(u, v)*.55; return V(((w+d)*sin(a), .5-(h+d)*cos(a)+.5*u, z))
group('Cape'); sheet(CP, cape, 36, 110, .24, lining=CPD, out=(0, .3, 10), tone=lambda u, v: .90+.14*fk2(u, v))
# ---- breeches, boots -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
for s in sides:
    h, k, a = V((2.1*s, .4, 7.8)), V((2.85*s, -.25, 4.9)), V((3.05*s, .1, 2.6)); group('Breeches%d' % s); fb = furrows(60+s, 22, deep=.24, wide=.045, slant=.08, reach=(.6, 1.5))
    Tube(BR, [(*(h+V((-.3*s, 0, .8))), 1.5, 2.2), (*h, 2.05, 2.6), (*h.lerp(k, .5), 2.10, 2.5), (*k, 2.30, 2.5), (*k.lerp(a, .35), 2.15, 2.25), (*a, 1.7, 1.8)], X, 50, 8, fb)
    group('Tie%d' % s); q = k.lerp(a, .42); ring(BRD, q, Z, 2.12, .26, .16, 36, 8, 1.05, X); egg(BRD, q+V((1.6*s, -1.6, 0)), (.34, .34, .30), n=10, r=7)
    for w_, dz in ((.5, -1.0), (-.1, -1.2)): line(BRD, [(*(q+V((1.6*s, -1.65, 0))), 0), (*(q+V((1.75*s+w_*.4, -1.9, dz*.45))), .17, .07), (*(q+V((1.7*s+w_, -1.95, dz))), 0)], X, 7, 3)
    boot(BO, BOD, V((3.05*s, .1, 0)), .30, s, 1.0, 3.4, 1.02, 1.9, crease=BOD)
    group('Bootcuff%d' % s); wv = lambda t: .16*sin(3*t+s); sheet(BOL, lambda u, v: V((3.05*s+(1.95+.75*sin(pi/2*u)+.10*sin(5*tau*v))*sin(tau*v), .1-(2.05+.80*sin(pi/2*u)+.10*sin(5*tau*v))*cos(tau*v), 4.05+.25*sin(pi*u)-1.35*u**1.3+wv(tau*v)*u)), 12, 44, .2, loop=True, lining=BOD, out=(3.05*s, .1, 2.5))

# he is taller than our other dwarves are built: legs, coat and breast drawn out, hands and boots keep their form
co = sculpt.mesh.coords
for i in range(len(co)): p = V(co[i]); up = 3.3 if i < HEAD_ else float(np.interp(p.z, [3.4, 7.5, 9.3, 12.2, 15.8], [0, 1.9, 2.5, 2.6, 3.3])); co[i] = p+V((0, 0, up))

def wp(p): p = V(p); return p+V((0, 0, float(np.interp(p.z, [3.4, 7.5, 9.3, 12.2, 15.8], [0, 1.9, 2.5, 2.6, 3.3]))))
NS = (('.L', 1), ('.R', -1)); f_ = {n: (WR[s]-EL[s]).normalized() for n, s in NS}
JT.update(legs={n: (wp((2.1*s, .4, 7.8)), wp((2.85*s, -.25, 4.9)), V((3.05*s, .1, 2.2))) for n, s in NS}, arm={n: [wp(SH[s]), wp(EL[s]), wp(WR[s])] for n, s in NS}, hands={n: (f_[n], (V((-.62*s, -.35, .62))-f_[n]*V((-.62*s, -.35, .62)).dot(f_[n])).normalized()) for n, s in NS}, hips=wp((0, .4, 8.4)), waist=wp((0, .3, 10.6)), neck=wp((0, .2, 18.6)),
          lid=(M.Rotation(.10, 3, 'X')@M.Rotation(-.04, 3, 'Y'))@-pe.pk.LID_OPEN*.575, cape=[wp((0, 2.9, 18.4)), wp((0, 4.4, 11.0)), wp((0, 5.2, 4.0))], beard=(wp((0, -3.0, 18.2)), wp((0, -3.9, 12.6))), grips={n: wp(GR[s]) for n, s in NS}, finger=(wp(FB), wp(FB+hw*2)))
done('Dwarf_Elder', [('v', 4, 4, 35, (0, 0, 13.8)), ('k', 4, 3, 13.5, (0, -1, 22.4)), ('l', 50, 12, 35, (0, 0, 13.8)), ('r', 165, 14, 35, (0, 0, 13.8)), ('s', -60, 8, 35, (0, 0, 13.8))], height=27.5, want=56000)
