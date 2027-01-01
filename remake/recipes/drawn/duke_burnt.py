"""duke_burnt.py - the DUKE OF MERCATOR after Gola burnt him: another model, the present Duke (game/near/duke) stays as he is.  Form after the right one of the two official drawings (user 2027-01-01: 'nachdem er vom Drachen von
Gola verbrannt wurde'); FACE = the one of our present Duke (user: 'der Herzog sieht nicht aus wie das bisherige Herzogmodell im Gesicht').  Patch over his right eye on a slanting strap, singed bristling hair with one long strand
before his left ear, stubble, charred rag round the neck, short open jacket, torn shirt and sash, loose trousers, peg leg on his right, slouched boot on the left, steel claw of four long blades in place of his left hand.
Colours: his own (silver hair, brown coat, grey trousers), scorched.   blender -b --factory-startup -P recipes/drawn/duke_burnt.py -- --preview"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *
HAIR, HAIRL, HAIRM = '9a9ba6', 'b4b5c0', '8a8b97'          # only silver (user 2027-01-01: no dark hair)
JAC, JACL, JACD = '6e3d1e', '8a5529', '33201a'
SHIRT, SHIRTD, SASH = 'c9bda6', '8d806b', 'b3a78f'
TRO, TROD = '5d5e68', '3c3d46'
CHAR, WOOD, WOODD, BOOT, STEEL, EDGE, IRON = '1f1a1b', '9a6a3a', '5f3d1e', '6f4220', '9aa0aa', 'dfe4ea', '4b4f58'
rnd = random.Random(7); C = V((0, .25, 27.4))

start()
old = borrow(MODELS/'duke/Duke.glb', lambda p: p['bone'] in ('Head', 'Lids') and p['mat'] != 'Silver locks' and not (p['n'] > 1800) and not (p['n'] == 288 and p['hi'].z < 25) and not (p['ob'] == 'Face' and p['hi'].z < 25.4), 'Duke head', keys={'Brows down': 1.}, apart=lambda p: p['bone'] == 'Head' and 350 < p['n'] < 520 and p['hi'].x-p['lo'].x < 1.1 and p['hi'].z-p['lo'].z > 1.8 and p['hi'].y < -1.5)
print('nose pieces', len(APART)); melt_nose(old)
skull = solid_of(old)
on = lambda az, el, d=0.: (lambda q: (outside(skull, C, q) or C+q*4.0)+q*d)(V((sin(radians(az))*cos(radians(el)), -cos(radians(az))*cos(radians(el)), sin(radians(el)))))

# ---- trunk: z, y, half width, half depth ------------------------------------------------------------------------------------
TR = [(12.6, .5, 3.5, 2.8), (14.2, .5, 3.75, 2.95), (15.6, .45, 3.6, 2.8), (17.2, .35, 3.85, 2.85), (19.2, .25, 4.55, 3.0), (20.8, .25, 4.85, 2.85), (21.8, .35, 4.3, 2.5), (22.5, .45, 3.1, 2.15), (23.2, .5, 2.1, 1.9)]
def tr(z): z = min(max(z, TR[0][0]), TR[-1][0]-1e-6); i = max(j for j, q in enumerate(TR[:-1]) if q[0] <= z); k = (z-TR[i][0])/(TR[i+1][0]-TR[i][0]); return [a+(b-a)*k for a, b in zip(TR[i][1:], TR[i+1][1:])]
def rnd_(t, z, d=0.): y, w, h = tr(z); return V(((w+d)*sin(t), y-(h+d)*cos(t), z))
group('Neck'); limb('e0a477', [(0, .7, 21.6, 1.9), (0, .45, 24.2, 1.75)], 20)
group('Shirt'); fs = furrows(3, 16, deep=.17, wide=.035, slant=.10, t=(-1, 1)); sheet(SHIRT, lambda u, v: rnd_(tau*v, 22.6-7.6*u, .0+fs(u, tau*v)), 46, 90, .15, loop=True, tone=lambda u, v: 1+.9*fs(u, tau*v))
for t0, z0 in ((-.20, 20.4), (.05, 20.7), (.24, 20.3)): line(SHIRTD, [(*rnd_(t0, z0+.4, .05), 0), (*rnd_(t0*.8, z0-.4, .08), .05), (*rnd_(t0*.7, z0-1.2, .04), 0)], Y, 6, 3)         # slits of the torn neck
group('Sash'); fa = lambda u, t: .22*abs(sin(pi*(u*4.3+.55*sin(t+.5)+.14*sin(3*t))))**.7-.05; sheet(SASH, lambda u, v: rnd_(tau*v, 17.3-2.3*u+.25*sin(tau*v+.6), .14+fa(u, tau*v)*sin(pi*min(1, max(0, u*.96+.02)))**.4), 26, 80, .2, loop=True, tone=lambda u, v: .74+1.2*fa(u, tau*v))
# jacket: short, open, hangs straight from the breast; hem singed
op = lambda z: .30+.16*step(19, 22.5, z)+.10*step(17, 15, z); fj = furrows(11, 20, deep=.17, wide=.05, slant=.16, reach=(.4, 1.0)); hem = torn(5, (.03, .08), .42)
def jac(u, v):
    z = 22.9-(7.5-hem(v)*step(.6, 1, u))*u; o = op(z); t = o+(tau-2*o)*v; side = min(v, 1-v); return rnd_(t, max(z, 15.6), .42+.28*step(19.5, 15.5, z)+fj(u, t)*step(0, .06, side)+.16*step(.05, 0, side))+V((0, 0, min(0, z-15.6)))
group('Jacket'); Gj = sheet(JAC, jac, 44, 120, .26, lining=JACD, tone=lambda u, v: (1+.8*fj(u, v*tau))*(1-.45*step(.86, 1, u)*(.6+.4*sin(40*v)**2)))
for j in (1, -2): line(JACL, [(*Gj[0][j], 0)]+[(*Gj[i][j], .13, .11) for i in range(1, 43, 3)]+[(*Gj[44][j], 0)], X, 8, 2)        # welt along the edges
for s in sides:                                            # lapel laid back, seam and yoke, rivets
    e = lambda z, a, d: rnd_(s*(op(z)+a), z, d)
    G = [[e(22.9-5.6*i/20, (.02+(.50*sin(pi*min(1, .12+i/20*.95))**1.1)*j/8), .50+.16*sin(pi*(j+.5)/9)) for j in range(9)] for i in range(21)]; sheet(JACL, lambda u, v: G[round(u*20)][round(v*8)], 20, 8, .14*s, tone=lambda u, v: .8+.18*v)
    for z in (17.6, 16.5): h = rnd_(s*(op(z)+.14), z, .74); egg(IRON, h, (.2, .14, .2), n=9, r=6)
    line(JACD, [(*rnd_(s*(.62+.1*k), 20.3-.55*k, .50), 0 if k in (0, 8) else .05) for k in range(9)], Y, 6, 1)

# ---- arms --------------------------------------------------------------------------------------------------------------------
SH = {s: V((4.55*s, .35, 21.1)) for s in sides}; EL = {1: V((7.15, 1.15, 17.1)), -1: V((-6.75, 1.0, 16.8))}; WR = {1: V((8.25, -1.35, 14.3)), -1: V((-6.75, -.85, 13.2))}
for s in sides:
    a, e, w = SH[s], EL[s], WR[s]; u, f = (e-a).normalized(), (w-e).normalized(); group('Sleeve%d' % s); fo = furrows(20+s, 26, deep=.24, wide=.030, slant=.05, reach=(.8, 1.9)); end = w-f*(.1 if s > 0 else .9)
    sl = Tube(JAC, [(*(a-V((1.5*s, 0, -.9))), 1.3, 1.5), (*(a-V((.5*s, 0, -.25))), 1.95, 2.0), (*(a+u*.9), 2.05, 2.15), (*(a+u*2.5), 1.80, 1.9), (*(e-u*.4), 1.66, 1.74), (*(e+f*1.0), 1.70, 1.74), (*(e+f*2.4), 1.60, 1.62), (*end, 1.52, 1.50)], X, 48, 8, fo)
    line(JACD, [(*(sl.at(.26, tau*i/24, .05)), .075, .075) for i in range(-1, 26)], u, 6, 1)                                                                                        # armhole seam
    # strap on the shoulder
    P = [rnd_(s*q, z, .62) for q, z in ((.95, 22.75), (1.15, 22.3), (1.35, 21.9))]+[a+V((s*(.9+.5*k), 0, 1.72-.45*k)) for k in range(3)]; strap(JACL, P, [V((s*.35, 0, 1))]*6, .55, .13); egg(IRON, P[0]+V((0, 0, .2)), (.22, .22, .16), n=10, r=6)
# right: turned back torn cuff and a clenched fist
s, w, f = -1, WR[-1], (WR[-1]-EL[-1]).normalized(); group('Sleeve-1'); cu = torn(9, (.05, .12), .55); fc = furrows(4, 7, deep=.14, wide=.12, reach=(.5, 1))
c0 = w-f*1.9; T_, e1, e2 = frames([c0, c0+f], X)[0]
sheet(JACL, lambda u, v: c0+f*(u*1.55-cu(v)*.45*(1-u))+(e1*cos(tau*v)+e2*sin(tau*v))*(1.72+.16*sin(pi*u)+fc(u, tau*v)), 9, 60, .2, lining=JACD, loop=True, tone=lambda u, v: .95)
kn = (f+V((.10, 0, -.10))).normalized(); th = V((.30, -1, .05)); th = (th-kn*th.dot(kn)).normalized(); arm_ok('right', -1, SH[-1], EL[-1], w, kn, th)
HANDR = (kn.copy(), th.copy()); fk.fist(-1, [SH[-1], EL[-1], w], th, V((-1, 0, 0)), .10, 'Hand.R', .66, 'e0a477', 'd6a98a')
# left: the claw
s, w, f = 1, WR[1], (WR[1]-EL[1]).normalized(); d = (f*.35+V((.10, -.10, -1))).normalized(); out_ = (V((.45, -1, .1))-d*V((.45, -1, .1)).dot(d)).normalized(); ac = d.cross(out_).normalized(); ac = ac if ac.x < 0 else -ac       # ac = across the knuckles, towards the leg
group('Metal_Claw'); turned(STEEL, w-f*.9, f, [(0, 0), (0, 1.35), (.15, 1.74), (.5, 1.80), (.75, 1.66), (1.3, 1.60), (1.5, 1.72), (1.75, 1.66), (1.8, 0)], 30)
turned(IRON, w+ac*1.45-out_*.1, ac, [(-.5, 0), (-.5, .9), (-.3, 1.05), (.25, 1.05), (.42, .9), (.42, .55), (.25, .45), (.25, 0)], 22)
k0 = w+d*1.2
with Skin(.14, 4, 1500): egg(STEEL, k0-d*.1+out_*.35, (1.3, 2.35, 1.75), M((out_, ac, d)).transposed().to_euler(), 24, 14); egg(STEEL, k0+d*.9+out_*.55, (.95, 2.15, 1.1), M((out_, ac, d)).transposed().to_euler(), 22, 12)
for i in range(3): line(IRON, [(*(k0+out_*(1.50-.14*abs(i-1))+ac*(1.35-1.35*i)+d*(-1.0)), 0), (*(k0+out_*1.62+ac*(1.35-1.35*i)+d*.1), .12), (*(k0+out_*1.42+ac*(1.35-1.35*i)+d*1.5), 0)], ac, 7, 3)
CLAW = []
for i, (o, L, tw) in enumerate(((2.25, 8.2, 0), (.55, 8.9, 0), (-.95, 8.9, 0), (-2.35, 8.0, 0))):
    b = k0+d*1.1+ac*o*.92+out_*(.62-.10*abs(o)); sd = (ac+out_*(.22*(i-1.5))).normalized(); bow = out_*1.1+ac*(.55 if i == 0 else .1-.25*i)
    group('Metal_Blade%d' % i); CLAW.append((b, b+d*L, ac))
    egg(IRON, b, (.62, .62, .62), n=14, r=9); turned(IRON, b-ac*.45, ac, [(0, 0), (0, .5), (.9, .5), (.9, 0)], 14)
    blade(STEEL, EDGE, [b+d*.1, b+d*L*.22+bow*.7, b+d*L*.5+bow, b+d*L*.78+bow*.5, b+d*L-out_*.3-ac*(.25-.3*(i == 3))], sd, lambda u: .36+.50*sin(pi*min(1, u*1.2))**.9, .19, .42, 8)
group('Metal_Claw'); HANDL = (d.copy(), ac.copy()); blade(IRON, IRON, [k0-out_*.75+d*.7, k0-out_*1.0+d*2.0, k0-out_*.7+d*3.6], ac, .8, .18, .35)                                   # dark guard between the blades

# ---- legs ---------------------------------------------------------------------------------------------------------------------
group('Pelvis'); fp = furrows(31, 8, deep=.12, wide=.08, reach=(.4, .9), t=(-1.2, 1.2)); sheet(TRO, lambda u, v: rnd_(tau*v, 15.5-3.1*u, .12+.25*u+fp(u, tau*v)), 18, 80, .2, loop=True)
line(TROD, [(*rnd_(.0, 15.3, .22), 0), (*rnd_(.02, 14.6, .3), .07), (*rnd_(.05, 13.4, .36), .07), (*rnd_(.0, 12.6, .3), 0)], X, 6, 3)
HIP, KNEE = {s: V((1.95*s, .5, 13.6)) for s in sides}, {1: V((2.85, -.35, 8.6)), -1: V((-2.55, -.45, 8.6))}; ANK = {1: V((3.35, .45, 4.3)), -1: V((-2.75, .25, 5.3))}
for s in sides:
    h, k, a = HIP[s], KNEE[s], ANK[s]; group('Trousers%d' % s); fo = furrows(40+s, 30, deep=.24, wide=.026, slant=.05, reach=(.7, 1.8))
    Tube(TRO, [(*(h+V((-.25*s, 0, 1.2))), 1.6, 2.2), (*h, 2.0, 2.6), (*h.lerp(k, .45), 2.05, 2.3), (*k, 1.85, 2.0), (*k.lerp(a, .5), 1.92, 2.0), (*a, 1.95, 2.0)], X, 52, 8, fo)
# left: cuff wound over the slouched boot
a = ANK[1]; group('Cuff1'); q = furrows(51, 9, deep=.15, wide=.09, reach=(.6, 1.4)); wob = lambda t: .22*sin(2*t+1)
for z0, z1, r, c_ in ((5.7, 4.3, 2.28, TRO), (4.6, 3.1, 2.42, blend(TRO, 'ffffff', .10))): sheet(c_, lambda u, v: V((a.x+(r+.30*sin(pi*u)**.7+q(u, tau*v))*sin(tau*v), a.y-(r*1.05+.30*sin(pi*u)**.7+q(u, tau*v))*cos(tau*v), z0+(z1-z0)*u+wob(tau*v))), 14, 60, .3, loop=True, lining=TROD, tone=lambda u, v: .9+q(u, tau*v))
boot(BOOT, '2b150a', V((a.x, a.y, 0)), .20, 1, .95, 4.6, .98, 1.75)
# right: torn rolled up leg, peg
a = ANK[-1]; group('Cuff-1'); q = furrows(53, 9, deep=.18, wide=.09, reach=(.6, 1.4)); tq = torn(8, (.05, .12), 1.0)
sheet(blend(TRO, 'ffffff', .10), lambda u, v: V((a.x+(2.15+.42*sin(pi*u)**.6+.15*u+q(u, tau*v))*sin(tau*v), a.y-(2.2+.42*sin(pi*u)**.6+.15*u+q(u, tau*v))*cos(tau*v), 7.3-2.5*u+tq(v)*.55*u+.25*sin(tau*v+2))), 16, 90, .26, loop=True, lining=TROD, tone=lambda u, v: .92+q(u, tau*v))
for i in range(5): t = -2.2+.5*i+rnd.uniform(-.1, .1); p = V((a.x+2.5*sin(t), a.y-2.5*cos(t), 7.0-.3*i)); line(TROD, [(*p, 0), (*(p+V((sin(t)*.5, -cos(t)*.3, .25))), .05), (*(p+V((sin(t)*1.0, -cos(t)*.6, -.15))), 0)], Y, 5, 2)             # loose threads
group('Peg'); grain = lambda u, t: .05*sin(7*t+3*sin(5*u))+.03*sin(13*t); Tube(WOOD, [(a.x, a.y, 6.6, 1.15), (a.x, a.y, 4.6, 1.12), (a.x-.05, a.y, 2.2, .92), (a.x-.08, a.y, .0, .80)], X, 36, 9, grain, lambda u, t: 1+1.8*grain(u, t))
group('Metal_Peg'); turned(IRON, (a.x-.08, a.y, 0), Z, [(0, 0), (0, .86), (.1, .94), (.8, .96), (.9, .84), (.9, 0)], 26); group('Peg'); ring(JACD, (a.x, a.y, 4.35), Z, 1.14, .30, .14, 28, 8)

# ---- burnt scarf: wound twice round the neck, two frayed ends before the breast (user 2027-01-01: 'ein verbrannter / ausgefranster Schal ... um seinen Hals rumwickeln') --------------------------
SC, SCL, EMB = '352c2b', '4a3d3a', '6b4a38'; group('Scarf'); pl = lambda k: lambda u, t: .13*abs(sin(2.5*t+.9*sin(9*u+k)+k))**.7-.05+.05*sin(23*u+2*t+k)
def coil(t0, t1, r0, r1, z0, z1, w, h, k, c, m=26):
    P = []
    for i in range(m):
        q = i/(m-1); t = t0+(t1-t0)*q; r = r0+(r1-r0)*q; P.append((r*1.12*sin(t), .35-r*.98*cos(t)-.15*max(0, cos(t)), z0+(z1-z0)*q-.55*max(0, cos(t))*(r/3)+.18*sin(2*t+k), w*(1+.10*sin(3*t+k)), h))
    Tube(c, P, Z, 34, 4, pl(k), lambda u, t: .92+1.0*pl(k)(u, t))
coil(-.9, 2*pi-.3, 2.35, 2.45, 23.35, 23.55, .80, .46, 0, SC); coil(.5, 2*pi+1.1, 2.95, 3.05, 22.45, 22.75, 1.02, .58, 2.1, SCL); coil(-1.3, 1.5, 3.25, 3.35, 21.95, 22.0, .78, .50, 4.0, SC, 14)
rs = random.Random(12)
def tail(x0, z0, L, w, lean, k, c, seed):                  # an end that hangs over the jacket: folds along it, holes eaten by the fire, frayed threads
    tq = torn(seed, (.07, .17), 1.)
    def f(u, v): q = 2*v-1; z = z0-(L-tq(v)*1.5*step(.5, 1, u))*u; x = x0+lean*u+.22*sin(5*u+k)*u+q*w*(.62+.42*u); b = rnd_(atan2(x/4.4, 1), max(15.6, min(22.6, z)), .95); return V((x, b.y-.30-.16*sin(6.5*q+3*u+k)-.25*(1-u), z))
    G = sheet(c, f, 30, 26, .17, out=(0, 4, 19), tone=lambda u, v: (.90+.16*sin(6.5*(2*v-1)+3*u+k))*(1-.25*step(.8, 1, u)))
    for j in range(0, 27): p = G[30][j]; L_ = rs.uniform(.35, 1.15); a = V((rs.uniform(-.2, .2), rs.uniform(-.12, .05), 0)); line((EMB, c, SCL)[j % 3], [(*(p+Z*.25), 0), (*(p+Z*.05), .075), (*(p+a*.5-Z*L_*.5), .065), (*(p+a-Z*L_), 0)], X, 5, 3)
    for v in (0, 26):
        for i in range(3, 30, 3): p = G[i][v]; sg = -1 if v == 0 else 1; line(EMB, [(*p, 0), (*(p+V((sg*.22, -.06, -.10))), .055), (*(p+V((sg*rs.uniform(.35, .6), -.04, -.38))), 0)], Y, 5, 2)
group('Scarf_End'); tail(-1.15, 21.9, 5.6, 1.25, -.35, .3, SC, 3); tail(.95, 21.7, 3.9, 1.05, .45, 2.0, SCL, 8)
group('Scarf')
with Skin(.11, 3, 900): egg(SC, rnd_(-.05, 21.75, 1.15), (1.15, .62, .80), (0, .25, 0), 18, 12); egg(SC, rnd_(-.16, 21.35, 1.05), (.7, .55, .6), (0, -.4, 0), 14, 9)          # where the ends are drawn through
# ---- patch, strap, stubble, burns ------------------------------------------------------------------------------------------------
group('Patch'); ex = V((-1.17, 0, 26.98)); front = lambda x, z, d=0.: (skull.ray_cast(V((x, -30, z)), Y)[0] or V((x, -2, z)))-Y*d
E_ = [ex+V((1.06*cos(t), 0, .92*sin(t) if sin(t) > 0 else 1.22*sin(t)*(1-.15*abs(cos(t))))) for t in (tau*j/28 for j in range(28))]
ctr = front(ex.x, ex.z, .42); rim_ = [front(p.x, p.z, .10) for p in E_]; rows = []
for i in range(9): q = max(i/8, .001); rows.append([sculpt.vertex(ctr.lerp(r, q)+V((0, -.22*max(0, 1-q*q)**.6, 0)), CHAR, 1-.15*q) for r in rim_])
rows.append([sculpt.vertex(r+Y*.25, CHAR, .6) for r in rim_]); sculpt.mesh.surface(rows); line('4a3a34', [(*(p-Y*.03), .07, .07) for p in rim_+rim_[:2]], Y, 6, 1)
up_ = [on(a_, e_, .13) for a_, e_ in ((-20, 10), (-6, 24), (12, 38), (36, 50), (70, 52), (110, 42), (150, 22), (180, 4), (-150, -8), (-115, -12), (-85, -12), (-58, -8), (-38, -6))]; P = [V(p) for p in sculpt.spline(up_, 5)]; strap(CHAR, P, [(p-C).normalized() for p in P], .27, .10)
group('Face')                                              # grim crooked mouth, teeth bared on his left (the smile of the old face is taken out)
M_ = [(-1.15, 24.22), (-.7, 24.42), (-.1, 24.50), (.45, 24.46), (.95, 24.30), (1.30, 24.02)]; gap = lambda x: .34*max(0, 1-((x-.45)/.72)**2)**.7; mz = lambda x: float(np.interp(x, [q[0] for q in M_], [q[1] for q in M_]))
patch('3a1612', [[front(x, mz(x)+gap(x)*.35-gap(x)*j/4, .03) for x in np.linspace(-.27, 1.17, 15)] for j in range(5)]); patch('e9e0c8', [[front(x, mz(x)+gap(x)*.28-gap(x)*.80*j/3, .05) for x in np.linspace(-.18, 1.08, 15)] for j in range(4)])
for x in (.05, .30, .55, .80): line('6b4a36', [(*front(x, mz(x)+gap(x)*.3, .055), 0), (*front(x, mz(x)-gap(x)*.1, .065), .018), (*front(x, mz(x)-gap(x)*.5, .055), 0)], X, 5, 2)
line('4a2214', [(*front(x, mz(x)+gap(x)*.35, .03), 0 if i in (0, 12) else .055) for i, x in enumerate(np.linspace(-1.15, 1.30, 13))], Y, 6, 2); line('5d3018', [(*front(x, mz(x)-gap(x)*.65, .03), 0 if i in (0, 8) else .04) for i, x in enumerate(np.linspace(-.3, 1.2, 9))], Y, 6, 2)
line('a8683f', [(*front(-.6, 23.92, .0), 0), (*front(.1, 23.86, .02), .05), (*front(.75, 23.84, .0), 0)], Y, 6, 3); line('a8683f', [(*front(1.25, 24.9, .0), 0), (*front(1.55, 24.45, .02), .05), (*front(1.58, 23.95, .0), 0)], Y, 6, 3)
for i in range(80):
    x = rnd.uniform(-1.9, 1.9); z = rnd.uniform(23.35, 25.1)
    if z > 24.5 and abs(x) < .95 or abs(z-24.45) < .22 and abs(x) < 1.1: continue
    h = skull.ray_cast(V((x, -30, z)), Y)
    if h[0]: egg('94705a', h[0], (.038, .02, .038), n=5, r=3)
for o, d, r, c_ in (((-1.7, 0, 25.5), (-.45, -1, 0), .62, 'c98562'), ((-2.1, 0, 26.0), (-.8, -1, 0), .55, 'cf8e69'), ((-1.0, 0, 28.35), (-.2, -1, .2), .55, 'c98562'), ((1.9, 0, 24.5), (.7, -1, 0), .45, 'cf8e69')): spot(skull, c_, o, d, r, int(r*100), .025, tall=1.3)

# ---- hair: singed, bristling to all sides ------------------------------------------------------------------------------------------
group('Hair'); rim = lambda a: 41-step(38, 62, abs(a))*26-step(70, 125, abs(a))*44                       # lowest elevation of the hair at this azimuth
rows = []
for i in range(72):
    a = -180+5*i; rows.append([sculpt.vertex(on(a, 88+(rim(a)-88)*j/14, .34 if j < 14 else .04), HAIRM, .9) for j in range(15)])
f_ = sculpt.mesh.faces
for i in range(72):
    for j in range(14): f_.append((rows[i][j], rows[i][j+1], rows[(i+1) % 72][j+1], rows[(i+1) % 72][j]))
f_.append(tuple(r[0] for r in rows))
def tuft(a, e, L, r, c_, turn=0., lift=.5):
    """straw hair: flat pointed lock along the skull, only its tip stands off"""
    e1 = e-L*13; p0, p1, p2 = on(a, min(89, e+10), .20), on(a+turn*.4, e, .36+.14*lift), on(a+turn, e1, .26+.34*lift); q = (p2-p1).normalized(); n = (p2-C).normalized(); lock([p0, p1, p2, p2+q*L*.45+n*.50*lift], r*.82, c_, .36, n.cross(q), 9, 4, .5)
for e, n, L, r in ((78, 9, 2.3, 1.05), (62, 13, 2.2, 1.0), (46, 17, 2.0, .92), (30, 19, 1.8, .84), (15, 19, 1.5, .74), (1, 17, 1.2, .62), (-12, 14, .9, .50)):
    for i in range(n):
        a = (-180+360*(i+.5*(e % 2))/n+rnd.uniform(-7, 7)+180) % 360-180
        if e < rim(a)+(4 if abs(a) > 62 else 12): continue
        tuft(a, e, L*rnd.uniform(.8, 1.3), r*rnd.uniform(.8, 1.2), (HAIR, HAIRL, HAIR, HAIRM, HAIRL, HAIR, HAIR, HAIRM)[rnd.randrange(8)], rnd.uniform(-20, 20), rnd.uniform(.3, 1.3)**1.4)
for x, z, r, c_ in ((-2.3, 27.9, .58, HAIR), (-1.75, 28.7, .58, HAIRL), (-1.2, 28.1, .50, HAIR), (-.65, 28.8, .55, HAIRL), (-.15, 28.2, .50, HAIR), (.4, 28.9, .55, HAIRL), (.85, 27.9, .48, HAIR), (1.4, 28.6, .44, HAIR), (1.9, 27.7, .5, HAIRL), (2.3, 27.2, .50, HAIR), (.1, 29.4, .5, HAIRM)):          # fringe over the brow, uneven points
    e = front(max(-2.2, min(2.2, x)), z, .22); e.x = x; az = x*17; lock([on(az*.9+10, 70, .30), on(az*1.0+5, 54, .60), on(az, 41, .50), e.lerp(on(az, 40, .5), .4), e+V((rnd.uniform(-.25, .25), -.02, -.25))], r*.95, c_, .36, X, 9, 5, .5)
for p, r, c_ in (((2.55, -.9, 28.6), .55, HAIR), ((2.75, -1.2, 28.2), .5, HAIRL), ((2.5, -1.35, 27.6), .42, HAIRM)):                             # the long strand before his left ear, ends ragged on the collar
    p = V(p); q = p.x-2.5; lock([on(48, 48, .6), p, p+V((.25, -.2, -2.0)), p+V((.10+q, -.35, -3.9)), p+V((.35+q*1.5, -.55, -5.4)), p+V((.1+q*2, -.45, -6.5-q))], r, c_, .5, V((1, .5, 0)), 10, 5, .5)
for a, L in ((-95, 1.9), (-84, 1.6), (88, 1.4)): p = on(a, 6, .35); lock([on(a, 30, .5), p, p+V((0, -.15, -1.2)), p+V((.08, -.2, -L-1.1))], .42, HAIR, .5, V((cos(radians(a)), sin(radians(a)), 0)), 9, 4, .5)

# the head of the drawing is smaller: nine tenths, the body so much taller and a little leaner
hm = M.Translation((0, .5, 32))@M.Scale(.90, 4)@M.Translation((0, -.5, -32)); bm_ = M.Diagonal((.97, .97, 1.037, 1))
for o in old: o.data.transform(hm)
gr = sculpt.mesh.weights; co = sculpt.mesh.coords
for i in range(len(co)): co[i] = (hm if gr[i] in ('Patch', 'Face', 'Hair') else bm_)@V(co[i])

q_ = lambda p: bm_@V(p); dr_ = lambda d: (bm_.to_3x3()@V(d)).normalized()
JT.update(legs={'.L': (q_(HIP[1]), q_(KNEE[1]), q_((3.35, .45, 2.9))), '.R': (q_(HIP[-1]), q_(KNEE[-1]), q_((-2.83, .25, .95)))}, arm={'.L': [q_(x) for x in (SH[1], EL[1], WR[1])], '.R': [q_(x) for x in (SH[-1], EL[-1], WR[-1])]}, hands={'.L': tuple(dr_(x) for x in HANDL), '.R': tuple(dr_(x) for x in HANDR)},
          claw=[(q_(a), q_(b), dr_(c)) for a, b, c in CLAW], hips=q_((0, .5, 14.6)), waist=q_((0, .45, 17.2)), neck=q_((0, .5, 23.0)), scarf=(q_((-.2, -3.3, 21.6)), q_((-.5, -3.9, 16.5))))

done('Duke_Burnt', [('v', -4, 5, 41, (0.8, 0, 16.2)), ('k', -4, 3, 14, (0, -1, 27.4)), ('l', 50, 12, 41, (0, 0, 16.2)), ('r', 160, 14, 41, (0, 0, 16.2)), ('s', -60, 8, 41, (0, 0, 16.2))], shares={'Sleeve': .55, 'Trousers': .5, 'Shirt': .45, 'Jacket': .5, 'Sash': .6, 'Cuff': .5, 'Pelvis': .5, 'Hand': .5},
     metal={'Metal_': (.75, .32)})
