"""zak_armour.py - ZAK in his second outfit: another model, the present Zak stays as he is.  Form after the right, black and white one of the two official drawings (user 2027-01-01).  Body, head, wings and tail are those of our present
Zak (game/near/castle_folk); new: breast plate over his LEFT breast only on a shoulder strap and a side strap, two belts (the lower one aslant), a long apron of riveted plates over the torn cloth, steel greaves to the knee with plates
over the instep and three spikes at the outside, a bracer; tail to his RIGHT; pose: left forefinger raised, right fist at the belt, no axe.   blender -b -P recipes/drawn/zak_armour.py -- --preview"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *
SK, SKD = '2c8247', '123f1f'; LEA, LEAL, LEAD = '8a5526', 'b57f3e', '4a2c12'; STEEL, EDGE, IRON = '8f969c', 'c9ced2', '4d5257'; CLO, CLOD = 'bbbcb3', '74766f'; HORN, GOLD = 'dcdccb', 'c9973c'
start(); info = {}
def keep(p):
    c, b = p['col'], p['bone']; green = c[1] > c[0]*1.25 and c[1] > c[2]*1.1; grey = max(c)-min(c) < 22
    if p['ob'] == 'Weapon': return False
    if b in ('Head', 'Jaw', 'Lid.L', 'Lid.R') or b.startswith(('Wing', 'Tail')): return True
    if b == 'Chest': return p['n'] > 3000 or (p['hi'].z > 25.5 and p['lo'].z > 23 and p['n'] < 120 and c[1] >= c[0])                    # trunk, thorns of the nape
    if b in ('Hips',): return p['lo'].z < 3                                                                                          # tail
    if b.startswith(('Upper', 'Fore')): return green
    if b == 'Hand.L': return False
    if b == 'Hand.R': return True
    if b.startswith('Thigh'): return green
    if b.startswith(('Foot', 'Shin')): return green or (b.startswith('Foot') and (max(c)-min(c) < 30) and min(c) > 110)                # foot, claws
    return False
def pose(rig, turn):
    S, E, W = turn.at('Upper.L'), turn.at('Fore.L'), turn.at('Hand.L'); L1, L2 = (E-S).length, (W-E).length; e1 = S+V((.62, -.30, -.78)).normalized()*L1; turn('Upper.L', (E-S).rotation_difference(e1-S).to_matrix()); E, W = turn.at('Fore.L'), turn.at('Hand.L')
    w1 = E+V((-.16, -.62, .80)).normalized()*L2; turn('Fore.L', (W-E).rotation_difference(w1-E).to_matrix()); info['L'] = (S, E, turn.at('Hand.L'))
    S, E, W = turn.at('Upper.R'), turn.at('Fore.R'), turn.at('Hand.R'); L1, L2 = (E-S).length, (W-E).length; e1 = S+V((-.60, .32, -.74)).normalized()*L1; turn('Upper.R', (E-S).rotation_difference(e1-S).to_matrix()); E, W = turn.at('Fore.R'), turn.at('Hand.R')
    w1 = E+V((.52, -.62, -.58)).normalized()*L2; turn('Fore.R', (W-E).rotation_difference(w1-E).to_matrix()); info['R'] = (S, E, turn.at('Hand.R'))
    for b, a in (('Tail1', 1.95), ('Tail2', .25), ('Tail3', -.45)): turn(b, M.Rotation(a, 3, 'Z'))
    turn('Head', M.Rotation(.10, 3, 'X')@M.Rotation(-.22, 3, 'Z'))
    info.update({n+x: turn.at(n+x) for n in ('Thigh', 'Shin', 'Foot') for x in ('.L', '.R')})
old = borrow(MODELS/'castle_folk/Zak.glb', keep, 'Zak body', pose=pose)
k_ = old[0]; low = min(v.co.z for o in old for v in o.data.vertices); tree = parts_tree(k_, lambda lo, hi, n: n > 3500 and hi.x < 9); legs_ = parts_tree(k_, lambda lo, hi, n: n > 600 and hi.z < 18.5 and lo.z < 4 and abs(lo.x+hi.x) > 3)
print({k: [round(x, 1) for x in v] for k, v in info.items() if len(v) == 3 and not isinstance(v, tuple)})
def round_(t, z, l=0., a=0., b=0.):
    d = V((sin(t), -cos(t), 0)); o = V((0, .3, z)); h = tree.ray_cast(o+d*14, -d, 14)[0]; r = (h-o).length if h else 0; e = 1/sqrt((d.x/a)**2+(d.y/b)**2) if a else 0; return o+d*(max(r, e)+l)
C_ = (0, .3, 21)

# ---- breast plate on his left ---------------------------------------------------------------------------------------------------------
rimp = [(.02, 23.5), (.14, 24.7), (.42, 25.7), (.80, 25.9), (1.18, 25.2), (1.48, 23.6), (1.50, 21.6), (1.18, 20.0), (.66, 19.4), (.20, 19.8), (-.20, 20.7), (-.26, 21.8)]
E_ = [V(q) for q in sculpt.spline([(t, z, 0) for t, z in rimp+rimp[:1]], 5)][:-1]; mid = V((.62, 22.7, 0)); m = len(E_)
G = [[round_(*(mid.lerp(E_[j], max(.001, i/10)).xy), .0) for j in range(m)] for i in range(11)]
for _ in range(7): G = [[(G[i][j]*2+(G[max(i-1, 0)][j]+G[min(i+1, 10)][j])*.5+(G[i][j-1]+G[i][(j+1) % m])*.5)/4 for j in range(m)] for i in range(11)]
def lift(p, d): q, n, _, _ = tree.find_nearest(p); h = (p-q).dot(n); return p+n*max(0, d-h)
for _ in range(3):
    G = [[lift(p, .46) for p in r] for r in G]
    for _ in range(3): G = [[(G[i][j]*2+(G[max(i-1, 0)][j]+G[min(i+1, 10)][j])*.5+(G[i][j-1]+G[i][(j+1) % m])*.5)/4 if i < 10 else (G[i][j]*2+G[i][j-1]+G[i][(j+1) % m])/4 for j in range(m)] for i in range(11)]
c_ = sum(G[1], V())/m; G[0] = [c_+(p-c_)*.02 for p in G[1]]
group('Metal_Breast'); sheet(STEEL, lambda u, v: G[round(u*10)][round(v*m) % m], 10, m, .30, lining=IRON, loop=True, out=C_, tone=lambda u, v: .93+.07*cos(6*v))
line(EDGE, [(*(G[10][j % m]+(G[10][j % m]-V((0, .3, G[10][j % m].z))).normalized()*.02), .17, .17) for j in range(-1, m+2)], Z, 8, 1)
for j in range(0, m, 6): p = G[9][j]; egg(IRON, p+(p-V((0, .3, p.z))).normalized()*.10, (.22, .22, .22), n=9, r=6)
for (a, b, c) in (((.5, 23.9), (.62, 23.2), (.60, 22.6)), ((.9, 22.2), (.98, 21.6), (.9, 21.1)), ((.25, 21.6), (.33, 21.1), (.3, 20.8))): line(IRON, [(*(lift(round_(*q), .50)), r) for q, r in zip((a, b, c), (0, .05, 0))], X, 5, 3)          # scratches
# strap over the shoulder to the belt behind, strap round the ribs with a buckle on his right side
group('Strap'); off = lambda p, d=.16: lift(p, d)
P = [(.62, 25.4), (.78, 26.0)]; Q = [G[10][min(range(m), key=lambda j: (E_[j]-V((.60, 25.6, 0))).length)]+V((0, -.1, 0))]
for x, y, z in ((3.15, -1.5, 30), (3.0, 0, 30), (2.8, 1.4, 30)): h = tree.ray_cast(V((x, y, z)), V((0, 0, -1)))[0]; Q.append(h+Z*.16)
for t, z in ((2.5, 24.0), (2.75, 22.3), (3.0, 20.6), (3.25, 18.6)): Q.append(off(round_(t, z), .18))
Q = [off(V(q), .2) for q in sculpt.spline(Q, 4)]; strap(LEA, Q, [(q-V((1.0, .3, min(q.z, 23.0)))) for q in Q], .88, .20); n = Q[3]-V((1, .3, 23)); egg(IRON, Q[1]+V((-.35, -.3, .15)), (.2, .2, .2), n=9, r=6); egg(IRON, Q[1]+V((.45, -.3, .1)), (.2, .2, .2), n=9, r=6)
Q = [off(round_(t, z), .18) for t, z in ((-.18, 21.3), (-.45, 21.1), (-.8, 21.0), (-1.3, 21.2), (-1.9, 21.5), (-2.6, 21.7), (-3.3, 21.7), (-3.95, 21.6), (-4.5, 21.6), (-4.9, 21.8))]; Q = [off(V(q), .2) for q in sculpt.spline(Q, 4)]; strap(LEA, Q, [(q-V((0, .3, q.z))) for q in Q], .62, .18)
i = 5; buckle(GOLD, Q[i]+(Q[i]-V((0, .3, Q[i].z))).normalized()*.22, Q[i]-V((0, .3, Q[i].z)), Q[i+1]-Q[i-1], .62, .80); egg(IRON, Q[1]+V((0, -.22, .25)), (.18, .18, .18), n=8, r=6); egg(IRON, Q[1]+V((0, -.22, -.25)), (.18, .18, .18), n=8, r=6)

# ---- torn cloth, two belts, plated apron ---------------------------------------------------------------------------------------------------
fo = furrows(3, 18, u=(.1, 1), deep=.20, wide=.10, slant=.35, reach=(.15, .45)); tc = torn(12, (.022, .055), 2.6); hipr = lambda t, v: (4.35+1.95*v**.55, 4.05+1.65*v**.6)
def cloth(u, v, g=0., cut=tc, z1=9.4): t = tau*v; a, b = hipr(t, u); w_ = 1+.045*u*sin(9*t)+.02*u*sin(17*t+1); z = 17.0+(z1-17.0)*u+cut(v)*u**2; k = fo(u, t); p = V(((a*w_+g+k)*sin(t), .6-(b*w_+g+k)*cos(t), z)); e = V((sin(t), -cos(t), 0)); h = legs_.ray_cast(p+e*6, -e, 6)[0]; return p if h is None or u < .15 else h+e*(.42+g)
group('Kilt'); sheet(CLO, cloth, 30, 200, .18, lining=CLOD, loop=True, tone=lambda u, v: .96-.10*u+.8*fo(u, tau*v)); t2 = torn(31, (.03, .06), 2.2); sheet(CLOD, lambda u, v: cloth(u, v, -.30, t2, 8.9), 20, 150, .14, loop=True)
group('Belt'); gird = lambda t, z, l=0.: round_(t, z, l+.16, 4.35, 4.0)
def belt(za, zb, h, bt, seed):                             # zb = how much higher on his left
    Q = [gird(tau*j/60, za+zb*sin(tau*j/60), .02+.1*(seed > 1)) for j in range(60)]; strap(LEA, Q, [(q-V((0, .3, q.z))) for q in Q], h, .24, True); q = gird(bt, za+zb*sin(bt), .40+.1*(seed > 1)); buckle(GOLD, q, q-V((0, .3, q.z)), gird(bt+.1, za+zb*sin(bt+.1))-gird(bt-.1, za+zb*sin(bt-.1)), .78, h*1.22, .17)
    for j in range(5): q = gird(bt+.34+.16*j, za+zb*sin(bt+.34+.16*j), .30+.1*(seed > 1)); egg(LEAD, q, (.14, .10, .14), n=8, r=5)
ap = lambda x, v, l=0.: (lambda z: V((x, .6-(hipr(0, max(0, (17-z)/7.6))[1]+.42+l)*sqrt(max(.05, 1-((x)/(hipr(0, max(0, (17-z)/7.6))[0]+1.5))**2)), z)))(17.35-8.65*v)
xl = lambda v: -2.65+.55*v; xr = lambda v: 2.65-.55*v          # in the middle (user 2027-01-01)
gird_ = gird
def gird(t, z, l=0.):                                      # over the apron (user 2027-01-01: the belt lies OVER the loin guard, as drawn)
    p = gird_(t, z, l); v = (17.35-z)/8.65
    if OVER and -.02 < v < 1 and p.y < 0: k = step(xl(v)-1.1, xl(v)-.1, p.x)*(1-step(xr(v)+.1, xr(v)+1.1, p.x)); p.y = min(p.y, p.y+(ap(p.x, v, .66+l).y-p.y)*k)
    return p
OVER = False; belt(17.75, .05, .62, .10, 1); OVER = True; belt(16.10, 1.25, .58, .78, 2)
group('Metal_Apron'); N_ = 6
for k in range(N_):                                        # plates, each laid over the one below
    v0, v1 = k/N_, (k+1.16)/N_ if k < N_-1 else 1.
    def pl(u, w, v0=v0, v1=v1, k=k): v = v0+(v1-v0)*u; return ap(xl(v)+(xr(v)-xl(v))*w, v, .30-.24*u*0+.14*(u)+.10*sin(pi*w)+.05*(N_-k)*0)
    sheet(STEEL, pl, 7, 18, .20, lining=IRON, out=(0, 2, 12), tone=lambda u, w: .86+.16*u); line(EDGE, [(*(pl(1, w)-Y*.02), 0 if w in (0, 1) else .10) for w in np.linspace(0, 1, 11)], Z, 7, 1)
    for w in (.10, .90): egg(IRON, pl(.55, w)-Y*.10, (.19, .19, .19), n=9, r=6)
group('Apronrim')
for f in (xl, xr): Q = [ap(f(v), v, .48) for v in np.linspace(0, 1.0, 12)]; strap(LEA, Q, [V((.25*(1 if f is xr else -1), -1, 0))]*12, .34, .18)
Q = [ap(xl(1)+(xr(1)-xl(1))*w-.3+.6*w, 1.015, .50) for w in np.linspace(0, 1, 8)]; strap(LEA, Q, [V((0, -1, 0))]*8, .32, .18)

# ---- greaves with plates over the instep, bracers ---------------------------------------------------------------------------------------------
for n, s in (('.L', 1), ('.R', -1)):
    K, A = info['Shin'+n], info['Foot'+n]; d = (A-K).normalized(); H = (A-K).length; group('Metal_Greave%d' % s); base_ = []
    def leg_r(p, e): h = legs_.ray_cast(p+e*6, -e, 6)[0]; return (h-p).length if h else 1.6
    T_, u_, v_ = frames([K, A], X)[0]
    def gr(u, v, l=0.):
        p = K.lerp(A, .16+.84*u); t = tau*v; e = u_*cos(t)+v_*sin(t); w = [leg_r(p, (u_*cos(t+q)+v_*sin(t+q))) for q in (-.35, 0, .35)]; r = max(2.05-.42*step(.1, .85, u), sum(w)/3+.20); return p+e*(r+.28*step(.14, 0, u)+.22*step(.86, 1, u)+l)
    sheet(STEEL, gr, 22, 44, .22, lining=IRON, loop=True, out=K.lerp(A, .5), tone=lambda u, v: .92+.08*sin(3*tau*v))
    for u, c_, r_ in ((.0, EDGE, .17), (.13, IRON, .09), (.88, IRON, .09), (1., EDGE, .16)): line(c_, [(*gr(u, j/40, .04), r_, r_) for j in range(-1, 42)], d, 7, 1)
    for a, b in ((.3, .22), (.55, .30), (.7, .18)): line(IRON, [(*gr(a, b, .03), 0), (*gr(a+.05, b+.01, .03), .05), (*gr(a+.10, b+.005, .03), 0)], X, 5, 2)
    group('Strap%d' % s)
    for u in (.34, .68): Q = [gr(u, j/30, .05) for j in range(30)]; strap(LEA, Q, [(q-K.lerp(A, .16+.84*u)) for q in Q], .30, .12, True)
    group('Metal_Spike%d' % s)
    for i in range(3): u = .26+.24*i; w = .0 if s > 0 else .5; p = gr(u, w); turned(IRON, p-V((s*.1, 0, 0)), V((s, 0, 0)), [(0, 0), (0, .46), (.18, .46), (.3, .36), (.3, 0)], 14); spike(EDGE, p+V((s*.15, 0, 0)), V((s, 0, .10)), .32, 1.35, 12)
    group('Metal_Instep%d' % s); ft = V((.26*s, -1, 0)).normalized(); sd = V((1, .26*s, 0)).normalized()
    def top_(u): p = A+ft*(-.3+3.7*u); h = [legs_.ray_cast(V((p.x, p.y, 9))+sd*q, V((0, 0, -1)))[0] for q in (-.5, 0, .5)]; return min(A.z+.9, max([q.z for q in h if q]+[1.2])+.28)
    tp = [top_(i/8) for i in range(9)]; tp = [min(tp[:i+1]) for i in range(9)]
    for _ in range(3): tp = [tp[0]]+[(tp[i-1]+2*tp[i]+tp[i+1])/4 for i in range(1, 8)]+[tp[8]]
    def inst(u, v, l=0.): q = v*2-1; u = max(0, min(1, u)); zc = float(np.interp(u*8, range(9), tp))+l; p = A+ft*(-.3+3.7*u-.5*q*q)+sd*q*(2.15+.25*u+l*.4); return V((p.x, p.y, max(.35, zc-(zc-.55)*abs(q)**2.7)))
    for k in range(2):
        u0, u1 = (0, .60) if k == 0 else (.46, 1); f_ = lambda u, v, u0=u0, u1=u1, k=k: inst(u0+(u1-u0)*u, v, .16*(1-k)); sheet(STEEL, f_, 10, 26, .18, lining=IRON, out=A-Z*2, tone=lambda u, v: .88+.14*u); line(EDGE, [(*f_(1, v), 0 if v in (0, 1) else .12) for v in np.linspace(0, 1, 15)], ft, 7, 1)
        for v in (.16, .84): egg(IRON, f_(.5, v)+Z*.10, (.22, .22, .22), n=9, r=6)
for s in sides:
    S, E, W = info['L' if s > 0 else 'R']; f = (W-E).normalized(); arm_ok(str(s), s, S, E, W, f, V((-.2*s, -1, .2)), False); group('Bracer%d' % s); ft = parts_tree(k_, lambda lo, hi, n: n > 1200 and (lo.x > 4 if s > 0 else hi.x < -4) and lo.z > 8)
    T_, u_, v_ = frames([E, W], Z if abs(f.z) < .8 else X)[0]; L = (W-E).length
    def br(u, v, l=0.): p = E+f*L*(.46+.44*u); e = u_*cos(tau*v)+v_*sin(tau*v); h = ft.ray_cast(p+e*4, -e, 4)[0]; r = (h-p).length if h else 1.3; return p+e*(max(r, 1.25)+.16+l)
    sheet(LEA, br, 12, 36, .18, lining=LEAD, loop=True, out=E.lerp(W, .6), tone=lambda u, v: .95)
    for u in (0, 1): line(LEAL, [(*br(u, j/36, .03), .14, .14) for j in range(-1, 38)], f, 7, 1)
    for u in (.3, .7): Q = [br(u, j/30, .04) for j in range(30)]; strap(LEAD, Q, [(q-(E+f*L*(.46+.44*u))) for q in Q], .20, .10, True)
# his right fist closes round the end of the belt
group('Fistfill'); q = boxes(k_, lambda lo, hi, n: n > 120 and hi.x < -2 and 8 < lo.z < 17 and hi.z < 21 and hi.z-lo.z < 4.5 and hi.y < 1); lo, hi = V([min(a[0][k] for a in q) for k in range(3)]), V([max(a[1][k] for a in q) for k in range(3)]); c = (lo+hi)/2; egg(SK, c+V((.2, 0, .1)), (1.35, 1.6, 1.7), n=14, r=9); print('fist', lo, hi)
# raised left hand, forefinger up
S, E, W = info['L']; hand(W, V((-.10, -.12, 1)), V((-.62, -.78, 0)), 1, SK, 1.42, (.06, 1.55, 1.62, 1.66), (1, 1.05, .8), (1.05, .25), .05, claw=HORN, wrist=.95, tris=2600)

def moves(name, k):                                        # all clips of the present Zak, with his moon axe
    import transfer; man, _ = prepare(name, **dict(k, ground=False))
    def keep_(p): return keep(p) or p['ob'] == 'Weapon' or p['bone'] == 'Weapon' or p['bone'] == 'Hand.L'
    allow = {'Metal_Breast': ['Chest'], 'Strap': ['Chest', 'Hips'], 'Kilt': ['Hips', 'Thigh.L', 'Thigh.R'], 'Belt': ['Hips'], 'Metal_Apron': ['Hips', 'Thigh.L', 'Thigh.R'], 'Apronrim': ['Hips', 'Thigh.L', 'Thigh.R']}
    for s_, n in ((1, '.L'), (-1, '.R')): allow.update({'Metal_Greave%d' % s_: ['Shin'+n], 'Strap%d' % s_: ['Shin'+n], 'Metal_Spike%d' % s_: ['Shin'+n], 'Metal_Instep%d' % s_: ['Foot'+n], 'Bracer%d' % s_: ['Fore'+n]})
    def tweak(g, p, w):
        if g in ('Metal_Apron', 'Apronrim'): a = .42*step(16.5, 9, p.z); return {'Hips': 1-2*a*.9, 'Thigh.L': a*.9, 'Thigh.R': a*.9}          # a stiff plate: both thighs carry it alike
    return transfer.dress(name, man, MODELS/'castle_folk/Zak.glb', keep_, pose, allow, skip=('Hand.L', 'Fistfill', 'T'), tweak=tweak)
MOTION['Zak_Armour'] = moves

done('Zak_Armour', [('v', 8, 5, 46, (0, 0, 19)), ('k', 4, 4, 21, (1, 0, 23)), ('l', 50, 12, 46, (0, 0, 19)), ('r', 165, 14, 46, (0, 0, 19)), ('f', 10, 12, 24, (0, 0, 8))], want=70000, metal={'Metal_': (.70, .36)})
