"""zak.py - ZAK (type 133), a Drakonian = a dragon that walks upright (user 2026-12-23: 'der ist ein Drakonien, ein Drache').  Read from the enlarged sprites (front, back and the two frames with open wings):
scaly green head with a crest and a short deep snout that points down and forward, no horns (the two points beside the head are the claws of his folded wings), golden collar and belly plates, grey mail on the breast, scales over the
shoulders, golden bracelets, ragged grey loin cloth, ringed golden greaves, clawed feet, long tail.  Wings green with grey bones outside, rust brown inside.
Bones: the figure kit's (Nigel's names) + Tail1-3, Jaw, and per side WingA (upper arm), WingB (forearm with the claw), WingF0-3 (fingers); the membranes hang between two fingers.
Clips: Stand, Walk (wings folded), Open (spreads them, frames 2/4 and 3/4 of the sprite), Attack (throws; his blade is entity 168), Hit.   blender -b -P zak.py -- [--preview]"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent)]
from monsters_base import *
from mathutils.kdtree import KDTree
SK, SKL, SKD, GR, GRL, GRD, GO, GOL, GOD, RU, RUD = '2f6b3c', '5a9458', '183c24', '8d9198', 'c2c6ca', '4c5058', 'c8842a', 'f0bc58', '6a3c10', 'b0602a', '6a3414'
ROOT, ELB, WRI = V((2.0, 3.3, 21.6)), V((6.4, 5.4, 25.6)), V((10.4, 4.9, 33.0))
TIPS = [V((31, 7.0, 24.0)), V((26.5, 8.2, 14.0)), V((18.5, 8.0, 10.0)), V((11.0, 6.6, 11.5))]
LOW = V((2.0, 3.7, 15.0))
# directions of the folded wing, seen from the breast, his left side
FOLD = dict(A=V((4.6, 3.0, 2.0)), B=V((.5, -1.8, 8.0)), F=[V((.02, -.10, -1)), V((-.02, .06, -1)), V((-.08, .20, -1)), V((-.16, .32, -1))])


def wing(s, known):
    """bones as limbs, claw, membranes in two layers (green outside = behind, rust inside = in front); every point is entered in `known` with its weights"""
    n = '.L' if s > 0 else '.R'; mm = lambda p: V((s*p.x, p.y, p.z)); mesh = sculpt.mesh
    def note(a, w):
        for i in range(a, len(mesh.coords)): known.append((V(mesh.coords[i]), w(V(mesh.coords[i])) if callable(w) else w))
    sculpt.group = 'Wing%d' % s
    ab = lambda p: (lambda q: {'WingA'+n: 1-q, 'WingB'+n: q})(step(-.12, .14, along(p, mm(ELB), mm(WRI)))) if True else 0
    a = len(mesh.coords); limb(SK, [(*mm(ROOT-V((1.4, .9, .6))), 1.5), (*mm(ROOT), 1.6), (*mm(ROOT.lerp(ELB, .5)), 1.3), (*mm(ELB), 1.2), (*mm(ELB.lerp(WRI, .5)), 1.05), (*mm(WRI), 1.15)], 14, 4, Y); note(a, ab)
    a = len(mesh.coords)
    line(GRL, [(*mm(WRI-V((.2, 0, .7))), 0), (*mm(WRI+V((0, -.1, .3))), 1.0), (*mm(WRI+V((.5, -.5, 2.2))), .85), (*mm(WRI+V((.3, -1.1, 4.0))), .52), (*mm(WRI+V((-.6, -1.6, 5.6))), 0)], Y, 12, 4)
    ring(GRD, mm(WRI+V((0, -.1, .4))), V((0, 0, 1)), 1.08, .35, .22, 18, 7); note(a, {'WingB'+n: 1})
    bow = lambda i, u: WRI.lerp(TIPS[i], u)+V((.10, .10, .25-.05*i))*(TIPS[i]-WRI).length*.42*sin(pi*u)*(1 if i < 3 else .4)
    for i, r in enumerate((.62, .52, .48, .46)):
        a = len(mesh.coords); line(GR if i else SKL, [(*mm(bow(i, 0)), r*.9)]+[(*mm(bow(i, u)), r*(1-.72*u)) for u in (.12, .3, .5, .7, .88)]+[(*mm(bow(i, 1)+(TIPS[i]-WRI).normalized()*1.0), 0)], Y, 9, 3); note(a, {'WingF%d%s' % (i, n): 1})
    def sheet(at, w, nu, nv):
        for lift, c, shade in ((.24, SK, .80), (-.24, RU, .84)):                              # behind green, in front rust
            a = len(mesh.coords); g = []; k = []
            for i in range(nu+1):
                g.append([]); 
                for j in range(nv+1):
                    u, v = i/nu, j/nv; p = at(u, v); g[-1].append(sculpt.vertex(mm(p)+Y*lift, c, shade+.20*sin(pi*v)*(1 if lift > 0 else -.6))); known.append((mm(p)+Y*lift, w(u, v)))
            f = mesh.faces; turn = (s > 0) == (lift > 0)
            for i in range(nu):
                for j in range(nv): q = (g[i][j], g[i+1][j], g[i+1][j+1], g[i][j+1]); f.append(q if turn else q[::-1])
    for i in range(3):                                    # between two fingers: bellies back a little, hollow edge
        def at(u, v, i=i):
            uu = u*(1-.26*sin(pi*v)); return bow(i, uu).lerp(bow(i+1, uu), v)+Y*1.1*sin(pi*v)*u
        sheet(at, lambda u, v, i=i: {'WingF%d%s' % (i, n): 1-v, 'WingF%d%s' % (i+1, n): v}, 12, 8)
    way = [WRI, ELB, ROOT, LOW]; L = [0]
    for p, q in zip(way, way[1:]): L.append(L[-1]+(q-p).length)
    def body_(u):
        d = u*L[-1]
        for i in range(3):
            if d <= L[i+1]+1e-6: k = (d-L[i])/(L[i+1]-L[i]); return way[i].lerp(way[i+1], k), i, k
    def at(u, v): p, i, k = body_(u); q = bow(3, u*(1-.22*sin(pi*v))); return p.lerp(q, v)+Y*.8*sin(pi*v)*u
    def w(u, v):
        p, i, k = body_(u); b = [{'WingB'+n: 1}, {'WingA'+n: 1}, {'Chest': k, 'WingA'+n: 1-k}][i]; o = {q: x*(1-v) for q, x in b.items()}; o['WingF3'+n] = v; return o
    sheet(at, w, 14, 8)


def zak(name):
    start(hip=(2.6, .7, 13.6), knee=(3.5, -1.0, 8.4), ankle=(3.5, 1.1, 3), shoulder=(5.9, -.4, 23.2), elbow=(8.3, .8, 17.8), wrist=(8.6, -1.6, 12.8), neck=(0, -1.6, 25.4), waist=(0, .6, 16.6), hips=(0, .8, 14))
    k = clay('Body', SK, [(0, .7, 14.4, 3.7, 3.2, 2.7), (0, .3, 17.4, 3.9, 3.3, 3.0), (0, .0, 21.6, 5.3, 3.9, 3.7), (0, 1.1, 23.2, 4.8, 3.3, 2.6), ('s', 2.1, -1.9, 21.9, 2.5, 1.9, 2.0), ('s', [(2.6, -.2, 24.2, 2.1), (5.6, -.4, 23.3, 2.0)]), [(0, -.2, 24.0, 3.2), (0, -2.2, 26.4, 2.7), (0, -3.6, 28.4, 2.4)]], tris=4600)
    sculpt.group = 'Body'
    for i in range(6):                                    # golden belly plates
        z = 19.0-1.0*i; w = 2.7+.35*sin(pi*i/5); line((GO, GOL)[i % 2], [(*k.front(x*w, z-.35*(1-x*x)+.2, .10), 0 if abs(x) == 1 else .56, .26) for x in (-1, -.7, -.35, 0, .35, .7, 1)], Z, 9, 3)
    sculpt.group = 'Harness'                              # mail on the breast: a plate with rows of small scales
    hit = lambda t, z, d: (lambda h: h+V((sin(t), -cos(t), 0))*d if h else V((sin(t)*5, -cos(t)*3.8, z)))(k.tree.ray_cast(V((sin(t)*16, .0-cos(t)*16, z)), V((-sin(t), cos(t), 0)))[0])
    g = [[hit(-1.12+2.24*j/18, 19.6+4.0*i/8-(.7*cos(1.3*(-1.12+2.24*j/18)) if i == 0 else 0), .30) for j in range(19)] for i in range(9)]; patch(GRD, g, lambda a, b: .8)
    for i in range(5):
        for j in range(11-(i % 2)):
            t = -1.02+2.04*(j+.5*(i % 2))/10; p = hit(t, 23.1-.82*i, .34); o = V((sin(t), -cos(t), 0)); line((GR, GRL)[(i+j) % 2], [(*(p+Z*.45), 0), (*(p+Z*.15+o*.08), .46, .17), (*(p-Z*.35+o*.14), .40, .16), (*(p-Z*.75+o*.06), 0)], o.cross(Z), 7, 2)
    line(GO, [(*hit(-1.15+2.3*j/14, 19.4-.75*cos(1.3*(-1.15+2.3*j/14)), .42), 0 if j in (0, 14) else .42, .24) for j in range(15)], Z, 9, 1)
    for i, (z, r_) in enumerate(((24.6, .62), (25.7, .52))): line((GO, GOL)[i], [(*hit(tau*j/36, z-.9*cos(tau*j/36), .20), r_, .34) for j in range(37)], Z, 10, 1)     # collar
    egg(GOL, hit(0, 23.8, .45), (.7, .35, .8), n=14, r=9)
    sculpt.group = 'Belt'; line(GOD, [(4.0*sin(t), .75-3.55*cos(t), 14.9, .55, .4) for t in (tau*i/34 for i in range(35))], Z, 10, 1)
    kilt(GR, 15.2, 9.0, 5.7, 4.6, .75, jag=1.9, folds=7, dark=GRD, teeth=9)
    legs(SK, (2.8, 2.5, 1.8, 1.7, 1.2), 'toes', 1.05, 3, 'e6e2d4', foot_c=SK)
    for s in sides:
        H, K, A = [m_(J[q], s) for q in ('hip', 'knee', 'ankle')]; d = (A-K).normalized(); sculpt.group = 'Metal_Shin_%d' % s
        for i in range(5): ring((GO, GOL)[i % 2], K+d*(1.7+.86*i), d, 2.0-.09*i, .50, .36, 24, 9)
        # the grey on knees and shoulders of the sprite is the light on his scales, no metal (user)
        a, e, w = arm_path(s); f = (w-e).normalized(); sculpt.group = 'Metal_Fore_%d' % s
        for i in range(2): ring((GO, GOL)[i], w-f*(.8+.95*i), f, 1.32+.10*i, .50, .30, 20, 8)
        sculpt.group = 'Plate_%d' % s; c = V(a)+V((s*.2, 0, .1))
        for i, (el, m_n) in enumerate(((1.15, 3), (.72, 5), (.28, 6), (-.12, 6))):                              # rows of broad scales over the shoulder
            for j in range(m_n):
                az = -1.45+2.9*(j+.5)/m_n; o = V((s*cos(el)*cos(az), cos(el)*sin(az), sin(el))); q = c+o*2.62; dn = (o*o.z-Z).normalized() if abs(o.z) < .98 else V((s, 0, -.2)).normalized()
                line((SK, SKL, SKD)[(i+2*j) % 3], [(*(q-dn*.95), 0), (*(q-dn*.45+o*.12), .82, .26), (*(q+dn*.35+o*.22), .74, .26), (*(q+dn*1.15+o*.16), 0)], o.cross(dn), 9, 3)
    arms(SK, (2.1, 1.8, 1.45, 1.55, 1.1), 'claw', .95, None, 'e6e2d4')
    # head: a dragon, no crocodile (user): high skull, short deep snout with a hooked upper lip, closed mouth without a row of teeth, heavy brows, crest, skin sails at the cheeks
    face = clay('Head', SK, [(0, -4.8, 30.0, 3.3, 3.4, 3.0), [(0, -6.4, 30.0, 2.7), (0, -8.4, 28.8, 2.25), (0, -10.2, 27.7, 1.75)], (0, -10.7, 27.5, 1.75, 1.35, 1.35), (0, -11.6, 26.7, .85, .7, .75), ('s', .95, -10.9, 28.5, .72, .85, .60),
                             ('s', [(.7, -8.0, 30.9, .70), (1.9, -7.0, 31.9, 1.0), (2.9, -5.0, 32.3, .85), (3.2, -3.0, 32.1, .45)]), ('s', 2.4, -4.6, 28.2, 1.5, 2.2, 1.8), [(0, -10.2, 29.0, .55), (0, -8.4, 30.4, .65), (0, -6.6, 31.8, .6)]], .13, 5, 5200)
    jaw = clay('Jaw', SKL, [[(0, -4.4, 26.9, 2.1), (0, -7.6, 26.2, 1.75), (0, -9.8, 25.9, 1.35)], (0, -10.2, 25.9, 1.3, .95, .8), (0, -10.0, 24.9, .55, .55, .9)], .13, 5, 1500)
    sculpt.group = 'Head'
    for s in sides:
        egg('10140e', (s*1.05, -11.62, 28.45), (.30, .22, .20), (0, 0, s*.5), 9, 6)
        line(SKD, [(*face.hit((s*30, y, z), V((-s, 0, 0)))[0], 0 if i in (0, 5) else .13) for i, (y, z) in enumerate(((-11.0, 26.9), (-10.0, 26.95), (-8.6, 27.05), (-7.2, 27.3), (-6.0, 27.8), (-5.2, 28.5)))], X, 6, 3)      # line of the closed mouth
        for y, L in ((-10.3, .62), (-8.9, .42), (-7.7, .42)): spike('f2ead6', V((s*1.0, y, 26.75)), V((s*.10, 0, -1)), .20, L, 8)                                    # few short teeth, inside the lips: seen only when he roars
        for i, (z, x) in enumerate(((31.6, 2.9), (30.2, 3.2))): spike((SKD, SKL)[i], V((s*x, -2.9, z)), V((s*.45, 1, .35-.25*i)), .85, 3.6-.6*i, 10, bend=V((0, 0, .8)))
        root = V((s*3.0, -3.2, 28.6)); ribs = [root+V((s*3.4, 3.2, 3.0)), root+V((s*4.2, 3.4, .9)), root+V((s*3.6, 3.0, -1.3)), root+V((s*2.1, 2.2, -2.9))]                       # sail at the cheek: three skins between four bones
        for q in ribs: line(SKD, [(*root, 0), (*root.lerp(q, .15), .34), (*root.lerp(q, .6), .22), (*root.lerp(q, 1.08), 0)], Z, 8, 2)
        for qa, qb in zip(ribs, ribs[1:]):
            g = [[root.lerp(qa, u*(1-.2*sin(pi*v))).lerp(root.lerp(qb, u*(1-.2*sin(pi*v))), v) for v in (j/6 for j in range(7))] for u in (.05+.95*i/6 for i in range(7))]; patch(RU, g, lambda x, y: .75+.25*x); patch(SKL, [[q+V((s*.02, .14, 0)) for q in w][::-1] for w in g], lambda x, y: .75)
    line('3c1014', [(0, -5.6, 27.6, 0), (0, -8.0, 27.0, 1.5, .25), (0, -9.9, 26.7, 1.1, .22), (0, -10.8, 26.6, 0)], X, 12, 3)
    for i in range(7): u = i/6; p = face.hit((0, -7.4+5.6*u, 45), -Z)[0]; spike((SKD, SK)[i % 2], p, V((0, 1.1+.4*u, 1)), .60+.45*sin(pi*u), 1.5+2.4*u, 10, bend=V((0, 0, .5)))      # crest, swept back
    for i, (y, z) in enumerate(((-.6, 29.4), (.6, 27.2), (1.9, 25.2))): spike((SK, SKD)[i % 2], V((0, y, z)), V((0, 1, .7)), .9, 3.2-.5*i, 9)
    head_eyes(((1.85, 0, 30.6), .55, .02, .98), on=face, deep=.30, ball='f6d23c', iris='e8891c', pupil='120a06', lid=SK, rim=SKD, slope=.50, open_=.28, under=-.55, size=(.60, .56, .18))
    # tail
    sculpt.group = 'Tail'; pts = [(0, 2.6, 14.0, 2.5), (0, 5.4, 10.6, 2.0), (0, 8.0, 6.4, 1.6), (0, 10.8, 3.0, 1.25), (0, 14.4, 1.5, .95), (0, 18.4, 1.1, .60), (0, 21.4, 1.1, .25)]
    limb(SK, pts, 16, 4); S_ = list(sculpt.spline([p[:3] for p in pts], 3))
    for i, p in enumerate(S_[2:-1]): u = i/(len(S_)-3); d = (S_[i+3]-p).normalized(); up = X.cross(d); up = -up if up.z < 0 else up; spike((SKD, GR)[i % 2], p+up*(2.0-1.7*u), up+d*.4, .55*(1-.6*u), 1.6*(1-.55*u), 8)
    known = []
    for s in sides: wing(s, known)
    kd = KDTree(len(known)); [kd.insert(p, i) for i, (p, w_) in enumerate(known)]; kd.balance()
    def wing_w(group, p): return known[kd.find(p)[1]][1]
    def tail(group, p):
        a, b, c = step(3.0, 6.0, p.y), step(7.0, 11, p.y), step(12.5, 16.5, p.y); return {'Hips': 1-a, 'Tail1': a*(1-b), 'Tail2': b*(1-c), 'Tail3': b*c}
    mir = lambda p, s: V((s*p.x, p.y, p.z)); jp = V((0, -4.6, 27.0)); extra = [('Tail1', V((0, 3.4, 13)), V((0, 8, 6.4)), 'Hips'), ('Tail2', V((0, 9, 4.8)), V((0, 14, 1.6)), 'Tail1'), ('Tail3', V((0, 14.6, 1.5)), V((0, 21, 1.1)), 'Tail2'), ('Jaw', jp, V((0, -11, 25)), 'Head')]
    for n, s in SIDES.items(): extra += [('WingA'+n, mir(ROOT, s), mir(ELB, s), 'Chest'), ('WingB'+n, mir(ELB, s), mir(WRI, s), 'WingA'+n)]+[('WingF%d%s' % (i, n), mir(WRI, s), mir(TIPS[i], s), 'WingB'+n) for i in range(4)]
    r = finish(name, 'castle_folk', None, dict(Harness='Chest', Tail=tail, Wing=wing_w, Jaw='Jaw'), {}, METAL, neck=(25.8, 2.8), extra=extra)
    def wings(m, k_, beat=0., pleat=1.):
        """k_ 0 = folded, 1 = as built (spread); beat = whole wing turned forward (+) or back about the breast"""
        C = m['Chest']
        for n, s in SIDES.items():
            sw = M.Rotation(s*beat, 3, 'Z'); go_ = lambda old, new: (sw@(mir(new.normalized().lerp(old.normalized(), k_), s))).normalized()
            R = lambda old, new: mir(old, s).normalized().rotation_difference(go_(old, new)).to_matrix().to_4x4()
            root = mir(ROOT, s); el = root+go_(ELB-ROOT, FOLD['A'])*(ELB-ROOT).length; wr = el+go_(WRI-ELB, FOLD['B'])*(WRI-ELB).length
            m['WingA'+n] = C@T(root)@R(ELB-ROOT, FOLD['A'])@T(-root); m['WingB'+n] = C@T(el)@R(WRI-ELB, FOLD['B'])@T(-mir(ELB, s))
            for i in range(4): m['WingF%d%s' % (i, n)] = C@T(wr)@R(TIPS[i]-WRI, FOLD['F'][i])@T(-mir(WRI, s))
    spread = {'Open': lambda f: step(6, 26, f)*(1-step(66, 92, f)), 'Attack': lambda f: .45*step(2, 18, f)*(1-step(40, 62, f)), 'Hit': lambda f: .30*step(0, 7, f)*(1-step(12, 28, f))}
    def more(m, clip, f):
        N = {'Stand': 180, 'Walk': r.w.CYCLE}.get(clip, 60); a = tau*f/N; q = .10 if clip == 'Walk' else .06
        m['Tail1'] = m['Hips']@pivot(V((0, 3.4, 13)), rz(q*1.5*sin(a))); m['Tail2'] = m['Tail1']@pivot(V((0, 9, 4.8)), rz(q*2.0*sin(a-.8))); m['Tail3'] = m['Tail2']@pivot(V((0, 14.6, 1.5)), rz(q*2.6*sin(a-1.6)))
        k_ = spread[clip](f) if clip in spread else .015+.015*sin(2*a); wings(m, k_, (.16*sin(f*.30)*step(20, 30, f)*(1-step(60, 72, f))) if clip == 'Open' else 0)
        jaw_ = {'Open': .42*step(16, 28, f)*(1-step(58, 74, f)), 'Attack': .35*step(18, 28, f)*(1-step(38, 52, f)), 'Hit': .30*step(0, 6, f)*(1-step(12, 26, f))}.get(clip, .02+.02*sin(a))
        m['Jaw'] = m['Head']@pivot(jp, rx(jaw_))
    mv = Moves(r, .06, None, 1.0, .5, .85, .5, more, wide=.4)
    up = dict(chest=(-.10, 0, 0), head=(.10, 0, 0), hip=(0, .3, .1), l=tuple(mv.l+V((2.6, -1.2, 3.0))), r=tuple(mv.rr+V((-2.6, -1.2, 3.0))))
    O = mv.keys('Open', [(0, {}, 's'), (22, up, 's'), (62, up, 's'), (96, {}, 's')])
    back = dict(r=(-1.6, 1.6, 8.6), rp=(-1, .3, .2), chest=(-.12, 0, -.34), hip=(0, 1.0, -.5), l=tuple(mv.l+V((.4, -3.4, 3.4))))
    A = mv.keys('Attack', [(0, {}, 's'), (14, back, 's'), (22, dict(back, r=(-1.4, 2.0, 8.9), chest=(-.16, 0, -.40)), 's'), (30, dict(r=(2.6, -9.4, 1.0), rp=(-.9, .3, -.4), chest=(.22, 0, .34), hip=(0, -1.6, -1.4), fl=(4.2, -2.8, 0, 0, 0), head=(-.18, 0, -.24), l=tuple(mv.l+V((.6, 3.4, 1.4)))), 'i'),
                           (40, dict(r=(4.6, -7.4, -4.4), rp=(-.9, .3, -.6), chest=(.26, 0, .44), hip=(0, -1.7, -1.6), fl=(4.2, -2.8, 0, 0, 0), head=(-.18, 0, -.30), l=tuple(mv.l+V((.8, 3.6, 1.6)))), 'o'), (64, {}, 's')])
    info['face'] = (0, -6, 28.4); info['facew'] = 17
    global KEEP; KEEP = r
    mv.run([O, A, mv.hit()], (14, 30), marks=dict(throw_at=28/60, open_from=26/60, open_to=66/60), width=46)
    if '--preview' in sys.argv: r.pictures(base/'castle_folk/moves/frames', [('Zak_auf', 'Open', 44, 45, 30, (0, 0, 20), 58), ('Zak_aufr', 'Open', 44, 225, 30, (0, 0, 20), 58), ('Zak_wurf', 'Attack', 30, 45, 30, (0, 0, 18), 50), ('Zak_seite', 'Stand', 0, 90, 5, (0, 2, 18), 48)], (420, 420))


if __name__ == '__main__': go('Zak', zak)
