"""kayla_outfit.py - KAYLA in her second outfit: another model, the present Kayla stays as she is.  Form after the right, black and white one of the two official drawings (user 2027-01-01: 'ein neues Outfit').  Head, mane, headband,
choker, arms and the gold bands are those of our present Kayla (game/near/kayla); new: bodice of shiny leather laced in front, pale sash knotted on her right hip with long ends, tight shorts to above the knee, long soft boots to
the thigh with a heel; pose of the drawing: right hand behind her head, left fist on her hip.   Colours are ours (the drawing has none): her violet as leather, pale sash, her grey boots.   blender -b -P recipes/drawn/kayla_outfit.py -- --preview"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *
SKIN, SKIND = 'f0b78d', 'b9744f'
LEA, LEAL, LEAD = '41298a', '6a50b8', '241552'
CORD, SASH, SASHD = 'e9c27a', 'bfc6da', '8790ab'
SHO, SHOD, BO, BOL, BOD = '2b1d5c', '1a1138', '80828e', 'b9bcc8', '3d3f4a'

start()
def keep(p):
    c = p['col']; b = p['bone']
    if p['ob'] == 'Face' or b in ('Head', 'Lids', 'Mane1', 'Mane2'): return True
    if b in ('Hand.R', 'Handle') and (c[0] < 150 or c[2] < 75): return False                                                                          # grip of the whip
    if b.startswith(('Upper', 'Fore', 'Hand')) and c[0] > c[2]*1.15 and not (p['lo'].z < 23 and p['n'] > 3000): return True            # arms, fingers, gold bands
    if b == 'Chest' and p['n'] == 480: return True                                                                                # choker
    return False
G0 = {}
def pose(rig, turn):
    # right arm: elbow up and out, hand behind her head
    S, E, W = turn.at('Upper.R'), turn.at('Fore.R'), turn.at('Hand.R'); L1, L2 = (E-S).length, (W-E).length
    e1 = S+V((-.80, .12, .58)).normalized()*L1; turn('Upper.R', (E-S).rotation_difference(e1-S).to_matrix()); E, W = turn.at('Fore.R'), turn.at('Hand.R')
    w1 = E+V((.72, .42, .55)).normalized()*L2; turn('Fore.R', (W-E).rotation_difference(w1-E).to_matrix()); G0['arm'] = (S.copy(), E.copy(), turn.at('Hand.R'))
nose_ = lambda p: p['bone'] == 'Head' and 250 < p['n'] < 600 and p['col'][0] > 180 and p['hi'].y < -1.8 and p['hi'].x-p['lo'].x < .9 and 1 < p['hi'].z-p['lo'].z < 2.2
old = borrow(MODELS/'kayla/Kayla.glb', keep, 'Kayla head', pose=pose, apart=nose_); print('nose pieces', len(APART))
if APART: melt_nose(old)                                     # since 2027-01-02 the present Kayla has hers melted in already
print('arm', [tuple(round(x, 2) for x in q) for q in G0['arm']])

# ---- trunk of the present Kayla in Stand (x is not 0: weight on her left leg), z: x, y, half width, half depth ------------------
TR = [(13.2, .74, .62, 2.30, 2.05), (14.4, .74, .58, 2.95, 2.45), (15.3, .74, .52, 2.90, 2.42), (16.2, .72, .42, 2.45, 2.05), (17.1, .70, .32, 1.98, 1.70), (18.0, .68, .24, 2.08, 1.74), (19.0, .68, .15, 2.52, 2.02), (20.0, .68, .10, 2.80, 2.12), (21.0, .68, .18, 2.95, 1.86), (21.8, .68, .26, 2.72, 1.55), (22.4, .70, .30, 1.75, 1.30), (22.9, .72, .30, 1.2, 1.15), (23.6, .74, .30, 1.15, 1.12)]
def tr(z):
    z = min(max(z, TR[0][0]), TR[-1][0]-1e-6); i = max(j for j, q in enumerate(TR[:-1]) if q[0] <= z); k = (z-TR[i][0])/(TR[i+1][0]-TR[i][0]); a, b, c, d = TR[max(i-1, 0)], TR[i], TR[i+1], TR[min(i+2, len(TR)-1)]
    return [.5*(2*b[n]+k*(c[n]-a[n]+k*(2*a[n]-5*b[n]+4*c[n]-d[n]+k*(3*(b[n]-c[n])+d[n]-a[n])))) for n in range(1, 5)]
bust = lambda x, z: .62*exp(-((abs(x)-1.12)/.88)**2-((z-19.85)/.92)**2)
def on_(t, z, d=0.): cx, cy, w, h = tr(z); x = (w+d)*sin(t); return V((cx+x, cy-(h+d)*cos(t)-bust(x, z)*max(0, cos(t)), z))
group('Body'); body(SKIN, [(14.9, .74, .6, 0, 0)]+[(z, *tr(z)) for z in np.linspace(15.0, 23.5, 40)]+[(23.6, .74, .3, 0, 0)], 64, lambda i, t, p, gain: (p-V((0, bust(p.x-tr(p.z)[0], p.z)*max(0, cos(t)), 0)), gain))
for s in sides: line(SKIND, [(*on_(s*.5, 21.55, .01), 0), (*on_(s*.24, 21.42, .03), .045), (*on_(s*.05, 21.25, .01), 0)], Y, 6, 3)                       # collar bones
group('Neck'); limb(SKIN, [(.74, .30, 22.9, 1.12), (.74, .30, 23.9, 1.08), (.70, .28, 24.9, 1.05), (.68, .30, 25.7, 1.0)], 26, 4)          # between choker and chin (user saw none: found in the close-up of 2027-01-02)
# bodice: shiny, V open in front, laced criss cross, narrow straps
group('Bodice'); open_ = lambda z: .05+.17*step(17.6, 20.9, z); top = lambda t: 20.75+.55*exp(-((abs(t)-.62)/.34)**2)-.55*step(1.2, 2.2, abs(t))
def bod(u, v): t0 = -pi+tau*v; t = t0; z = 17.15+(top(t)-17.15)*(1-u); o = open_(z); k = abs(t)/pi; return on_((1 if t > 0 else -1)*(o+(pi-o)*k), z, .13+.05*sin(pi*u))
n_ = 84
for s in sides:
    def half(u, v, s=s): t = pi*v; z = 17.15+(top(t)-17.15)*(1-u); o = open_(z); return on_(s*(o+(pi-o)*v), z, .13+.05*sin(pi*u))
    G = sheet(LEA, half, 26, 44, .13*s, lining=LEAD, tone=lambda u, v: .84+.42*max(0, sin(7.5*v+3.2*u+.4))**8+.10*sin(pi*u))
    line(LEAL, [(*G[i][0], 0 if i in (0, 26) else .09) for i in range(0, 27, 2)], X, 7, 2); line(LEAL, [(*G[0][j], 0 if j in (0, 44) else .085) for j in range(0, 45, 2)], Z, 7, 2)
group('Lace'); zz = [17.75+.52*i for i in range(6)]; ey = lambda s, z: on_(s*(open_(z)+.05), z, .24)
for i, z in enumerate(zz):
    for s in sides: egg('b9822e', ey(s, z), (.13, .09, .13), n=9, r=6)
    if i < 5:
        for s in sides: a, b = ey(s, z), ey(-s, zz[i+1]); m = (a+b)/2-Y*.13*(1 if s > 0 else 1.5); line(CORD, [(*a, 0), (*a.lerp(m, .2), .055), (*m, .06), (*b.lerp(m, .2), .055), (*b, 0)], Z, 7, 3)
a, b = ey(1, zz[-1]), ey(-1, zz[-1]); line(CORD, [(*a, 0), (*((a+b)/2-Y*.12), .06), (*b, 0)], Z, 7, 4)
for s in sides: k = (a if s > 0 else b); line(CORD, [(*k, 0), (*(k+V((s*.25, -.22, -.1))), .055), (*(k+V((s*.42, -.20, -.75))), .05), (*(k+V((s*.30, -.10, -1.25))), 0)], X, 7, 4)
for s in sides:                                            # straps
    P = [on_(s*.62, 21.1, .13), on_(s*.72, 21.7, .10), on_(s*1.05, 22.25, .12), on_(s*1.6, 22.45, .10), on_(s*2.2, 22.0, .10), on_(s*2.45, 21.0, .12), on_(s*2.5, 20.3, .14)]; P = [V(q) for q in sculpt.spline(P, 4)]; strap(LEA, P, [(q-V((tr(q.z)[0], tr(q.z)[1], q.z-1.0))) for q in P], .20, .07)
# sash: one pale cloth in folds round the waist, knot on her right hip, two long ends
group('Sash'); fa = lambda u, t: .24*abs(sin(pi*(u*4.2+.60*sin(t+.9)+.13*sin(3*t))))**.7-.05; sh_ = lambda t: .32*sin(t+.5)
sheet(SASH, lambda u, v: on_(tau*v, 17.55-2.15*u+sh_(tau*v), .17+fa(u, tau*v)*sin(pi*min(1, max(0, u*.96+.02)))**.4), 28, 90, .16, loop=True, tone=lambda u, v: .74+1.2*fa(u, tau*v))
kt = on_(-1.05, 16.5+sh_(-1.05), .50)
with Skin(.09, 3, 900): egg(SASH, kt, (.55, .50, .62), (.2, .3, .5), 16, 10); egg(SASH, kt+V((.18, -.12, .38)), (.52, .34, .34), (0, .5, .3), 14, 9); egg(SASH, kt+V((-.22, .02, -.30)), (.46, .40, .42), (0, -.4, 0), 14, 9)
for k, (dx, dy, L, w, tw) in enumerate(((-2.9, .2, 7.6, .95, .5), (-1.15, .9, 5.6, .70, -.4))):
    way = [kt+V((-.1, 0, -.1)), kt+V((dx*.28, dy*.3-.25, -L*.12)), kt+V((dx*.62, dy*.5-.25, -L*.40)), kt+V((dx*.92, dy*.8, -L*.72)), kt+V((dx*.86, dy, -L))]; Q = [V(q) for q in sculpt.spline(way, 6)]; m = len(Q)
    def end_(u, v, Q=Q, m=m, w=w, tw=tw, k=k):
        x = u*(m-1); i = min(int(x), m-2); p = Q[i].lerp(Q[i+1], x-i); d = (Q[i+1]-Q[i]).normalized(); a = (V((.80, -.60, 0))-d*V((.80, -.60, 0)).dot(d)).normalized(); b = d.cross(a); q = v*2-1; wd = .28+(w-.28)*step(0, .6, u); wd *= 1-.35*step(.86, 1, u); return p+a*q*wd+b*(.20*sin(7*q+tw*4*u+k)*step(0, .35, u)+.25*sin(3*u+k))-d*.5*step(.8, 1, u)*(q*q)
    sheet(SASH, end_, 34, 16, .10, tone=lambda u, v: .84+.16*sin(14*v+4*u))

# ---- legs: weight on her left leg, right one set out to the side -------------------------------------------------------------------
HIP = {1: V((2.02, .55, 14.2)), -1: V((-.52, .55, 14.2))}; KNEE = {1: V((2.72, .05, 8.2)), -1: V((-1.35, -.45, 8.2))}; ANK = {1: V((3.15, .95, 2.3)), -1: V((-2.05, .30, 2.3))}
SHO, SHOD = '241a4a', '140e2c'
group('Shorts')
with Skin(.13, 4, 5200):
    body(SHO, [(13.2, .74, .6, 0, 0)]+[(z, (q := tr(z))[0], q[1], q[2]+.10, q[3]+.10) for z in np.linspace(13.5, 16.5, 12)]+[(16.55, .74, .5, 0, 0)], 48)
    for s in sides: h, k = HIP[s], KNEE[s]; q = h.lerp(k, .70); Tube(SHO, [(*(h+V((-.16*s, 0, 1.2))), 1.15, 1.65), (*(h+V((0, 0, .1))), 1.56, 1.98), (*h.lerp(k, .25), 1.55, 1.80), (*h.lerp(k, .5), 1.38, 1.54), (*q, 1.24, 1.38)], X, 36, 6)
for s in sides:
    h, k, a = HIP[s], KNEE[s], ANK[s]; group('Hem%d' % s); q = h.lerp(k, .69); ring(SHOD, q, (k-h), 1.30, .12, .07, 40, 7, 1.10, X)
    group('Leg%d' % s); Tube(SKIN, [(*h.lerp(k, .5), 1.18, 1.34), (*h.lerp(k, .8), 1.10, 1.2), (*k, 1.0, 1.1)], X, 30, 5)
    # boots: soft leather from the middle of the thigh, folds at knee and ankle, pointed foot on a heel
    group('Boot%d' % s); tp = h.lerp(k, .80); fo2 = furrows(70+s, 13, u=(.28, .55), deep=.15, wide=.022, slant=.03, reach=(.6, 1.5)); fo3 = furrows(80+s, 9, u=(.82, .97), deep=.15, wide=.020, slant=.03, reach=(.6, 1.5)); fo4 = lambda u, t: fo2(u, t)+fo3(u, t)
    bt = Tube(BO, [(*tp, 1.36, 1.50), (*h.lerp(k, .90), 1.28, 1.42), (*k, 1.18, 1.30), (*k.lerp(a, .18), 1.14, 1.34), (*k.lerp(a, .40), 1.12, 1.34), (*k.lerp(a, .70), .92, 1.06), (*k.lerp(a, .90), .82, .92), (*(a+V((0, .05, -.1))), .88, 1.0)], X, 40, 9, fo4, lambda u, t: .92+.22*max(0, cos(t-1.3))**10)
    w_ = lambda t: .16*sin(2*t+s)+.10*sin(5*t); d_ = (k-h).normalized()
    sheet(BO, lambda u, v: bt.at(.0, tau*v, .05+.06*sin(pi*u))+d_*(-.45+.62*u+w_(tau*v)*.8), 6, 48, -.10, lining=BOD, loop=True)                          # soft uneven rim
    x, y = a.x, a.y; turn = M.Translation((x, y, 0))@M.Rotation(.10 if s > 0 else -.42, 4, 'Z'); f0 = len(sculpt.mesh.coords)
    with Skin(.10, 4, 1500): line(BO, [(0, 1.15, 2.3, 0), (0, 1.0, 2.35, .84, .86), (0, .1, 2.2, .96, 1.02), (0, -1.1, 1.62, .98, .88), (0, -2.3, 1.05, 1.04, .72), (.04*s, -3.3, .78, .90, .56), (.08*s, -4.2, .62, .58, .40), (.10*s, -4.8, .55, 0)], X, 22, 4)
    line(BOD, [(0, -.9, .92, 0), (0, -1.3, .62, .84, .16), (0, -2.3, .22, 1.02, .18), (.04*s, -3.3, .18, .90, .17), (.08*s, -4.3, .22, .52, .15), (.1*s, -4.75, .28, 0)], X, 14, 3); line(BOD, [(0, 1.0, 1.9, 0), (0, 1.0, 1.75, .66, .66), (0, .95, .9, .42, .46), (0, .9, .05, .36, .40), (0, .9, 0, 0)], X, 16, 2)
    move(f0, turn)

def moves(name, k):                                        # all clips of the present Kayla, with her whip
    import transfer; man, _ = prepare(name, **dict(k, ground=False)); H_ = ['Hips', 'Chest', 'Upper.L', 'Upper.R']
    def keep_(p): return keep(p) or p['bone'] in ('Handle', 'Coil') or p['bone'].startswith('Lash') or (p['bone'] == 'Hand.R')
    allow = {'Body': H_, 'Neck': ['Chest', 'Head'], 'Bodice': H_, 'Lace': ['Hips', 'Chest'], 'Sash': ['Hips', 'Chest'], 'Shorts': ['Hips', 'Thigh.L', 'Thigh.R']}
    for s_, n in ((1, '.L'), (-1, '.R')): allow.update({'Hem%d' % s_: ['Thigh'+n], 'Leg%d' % s_: ['Thigh'+n, 'Shin'+n], 'Boot%d' % s_: ['Thigh'+n, 'Shin'+n, 'Foot'+n]})
    def tweak(g, p, w):
        if g == 'Sash' and p.z < 15.6: a = .45*step(15.6, 11, p.z); return {'Hips': 1-a, 'Thigh.R': a}          # the hanging ends swing a little with the right leg
    return transfer.dress(name, man, MODELS/'kayla/Kayla.glb', keep_, pose, allow, nose_, tweak=tweak)
MOTION['Kayla_Outfit'] = moves

done('Kayla_Outfit', [('v', 6, 4, 38, (0.3, 0, 16.5)), ('k', 6, 3, 15, (.4, -1, 25.5)), ('n', 40, 3, 8, (.6, -1, 26)), ('l', 50, 12, 38, (0, 0, 16.5)), ('r', 165, 14, 38, (0, 0, 16.5)), ('s', -60, 8, 38, (0, 0, 16.5))], want=56000, metal={'Bodice': (.15, .30), 'Shorts': (.12, .34)})
