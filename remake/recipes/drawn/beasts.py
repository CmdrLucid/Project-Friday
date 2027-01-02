"""beasts.py - skeletons and clips of the six enemies after the drawings (user 2027-01-01: 'bei den anderen tob dich aus').  Any chain of bones; a clip = function frame -> world matrix per bone that moves the rest pose.
Called by kit.done when enemies.py runs with --rig.  60 frames a second, front = -Y.  Names every enemy has: Stand, Walk, Attack, Hit, Down; the rest is his own.  GLB extras: speed and hit times."""
from kit import *
from rigkit import Rig, along, play, rx, ry, rz, pivot, T
from nigelwalk import align, joint
from motion import chain, E_, sw, bump, blinks, slip
SD = {'.L': 1, '.R': -1}
I4 = M.Identity(4)
side = lambda g: '.R' if g.endswith('-1') else '.L'


class Skel:
    """what Rig.bake / show / shape / save need"""
    bake, show, shape, save = Rig.bake, Rig.show, Rig.shape, Rig.save


class Beast:
    def __init__(self, name, k, bones, skin, scaled=()):
        """bones = [(name, head, tail, parent)], skin(group, point, index, seat) -> {bone: weight}; seat(points) = the point of the same separate piece that lies nearest to them (a feather goes as one piece)"""
        man, obs = prepare(name, **dict(k, ground=False, height=None)); self.name = name; r = self.r = Skel(); r.man, r.weapon, r.others, r.name = man, None, [], name; r.sc = bpy.context.scene; data = bpy.data.armatures.new(name); rig = r.rig = bpy.data.objects.new(name+'Rig', data); r.sc.collection.objects.link(rig)
        bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
        for n, a, b, p in bones:
            e = data.edit_bones.new(n); e.head, e.tail = V(a), V(b)
            if p: e.parent = data.edit_bones[p]
        bpy.ops.object.mode_set(mode='OBJECT'); self.up = {n: p for n, a, b, p in bones}; self.at = {n: V(a) for n, a, b, p in bones}; self.end = {n: V(b) for n, a, b, p in bones}; self.bones = [b[0] for b in bones]; self.scaled = scaled
        gn = {g.index: g.name for g in man.vertex_groups}; kind = [gn[v.groups[0].group] for v in man.data.vertices]; n = len(kind); par = list(range(n)); seen = {}
        def find(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        for i, v in enumerate(man.data.vertices): par[find(i)] = find(seen.setdefault((kind[i],)+tuple(round(x, 3) for x in v.co), i))
        for e in man.data.edges: par[find(e.vertices[0])] = find(e.vertices[1])
        pc = {}; [pc.setdefault(find(i), []).append(i) for i in range(n)]; self.size = {q: len(v) for q, v in pc.items()}; memo = {}
        def seat(i, pts, big=10**9):
            q = find(i)
            if (q, 'long') not in memo:                    # a piece that runs along the bones (the arm itself) bends with them, a feather only sits on them
                ls = [0.]; [ls.append(ls[-1]+(y-x).length) for x, y in zip(pts, pts[1:])]; on = []
                for a in pc[q]:
                    c = man.data.vertices[a].co; d, l = min(((c-x.lerp(y, t)).length, l0+t*(y-x).length) for x, y, l0 in zip(pts, pts[1:], ls) for t in (min(1, max(0, along(c, x, y))),))
                    if d < 1.7: on.append(l)
                memo[(q, 'long')] = bool(on) and max(on)-min(on) > .45*ls[-1]
            if len(pc[q]) > big or (big < 10**8 and memo[(q, 'long')]): return man.data.vertices[i].co
            if q not in memo: memo[q] = min((man.data.vertices[a].co for a in pc[q]), key=lambda c: min((c-(x.lerp(y, min(1, max(0, along(c, x, y)))))).length for x, y in zip(pts, pts[1:])))
            return memo[q]
        W = [skin(g, v.co, i, seat) for i, (g, v) in enumerate(zip(kind, man.data.vertices))]; man.vertex_groups.clear(); made = {b: man.vertex_groups.new(name=b) for b in self.bones}
        for i, w in enumerate(W):
            s = sum(w.values())
            for b, x in w.items():
                if x/s > .002: made[b].add([i], x/s, 'REPLACE')
        man.parent = rig; man.modifiers.new('Pose', 'ARMATURE').object = rig; self.clips = []
    def fk(self, q, root=I4):
        """q = {bone: turn about its own head}; bones left out follow their parent"""
        m = {}
        for b in self.bones: p = m[self.up[b]] if self.up[b] else root; m[b] = p@pivot(self.at[b], q[b]) if b in q else p.copy()
        return m
    def to(self, m, b, a, c):
        """bone b (rest: head -> tail) laid from a to c, drawn out or pressed together along itself"""
        A, B = self.at[b], self.end[b]; d = (B-A).normalized(); s = (c-a).length/(B-A).length; k = M([[float(i == j)+(s-1)*d[i]*d[j] for j in range(3)] for i in range(3)]).to_4x4(); m[b] = T(a)@d.rotation_difference((c-a).normalized()).to_matrix().to_4x4()@k@T(-A)
    def add(self, name, N, f): self.clips.append((name, N, f))
    def keys(self, name, K, pose, over=None):
        """K = [(frame, numbers, way)], every key holds the same names; pose(q, f) -> matrices"""
        full, last = [], dict(K[0][1])
        for f0, q, e in K: last = dict(K[0][1], **q); full.append((f0, last, e))
        self.add(name, K[-1][0], lambda f: pose(dict(play(full, f), **(over(f, play(full, f)) if over else {})), f))
    def ship(self, lift=(), marks={}):
        r = self.r; only = os.environ.get('ONLY'); self.clips = [c for c in self.clips if not only or c[0] in only.split(',')]; r.bake(self.clips, self.scaled)
        floor = lambda f, n: (r.show(n, f), r.shape()[:, 2].min())[1]
        for name_ in lift:
            c = next((c for c in self.clips if c[0] == name_), None)
            if not c: continue
            low = [max(0, .0-floor(f, name_)) for f in range(c[1]+1)]; soft = [max(low[max(0, i-2):i+3]) for i in range(len(low))]; soft = [sum(soft[max(0, i-2):i+3])/len(soft[max(0, i-2):i+3]) for i in range(len(soft))]
            new = (name_, c[1], lambda f, old=c[2], s=soft: {q: T(V((0, 0, s[f])))@x for q, x in old(f).items()}); act = r.clips[name_]; r.rig.animation_data.action = None; bpy.data.actions.remove(act); keep = dict(r.clips); r.bake([new], self.scaled); keep[name_] = r.clips[name_]; r.clips = keep; self.clips = [new if q[0] == name_ else q for q in self.clips]; print(name_, 'lifted by up to %.2f' % max(soft))
        r.order = self.clips; print('floor', {c[0]: (round(min(l := [floor(f, c[0]) for f in range(0, c[1]+1, 4)]), 2), round(max(l), 2)) for c in self.clips})
        if 'Walk' in r.clips and 'ground_units_per_second' in marks: slip(r, 'Walk', marks['ground_units_per_second']/60)
        r.save(GAME/(self.name+'.glb'), OUT/(self.name+'_rig.blend'), **marks)


def turn_to(d0, u0, d1, u1):
    f = lambda d, u: (lambda a, b: M((a, b, a.cross(b))).transposed())(V(d).normalized(), (V(u)-V(d).normalized()*V(u).dot(V(d).normalized())).normalized()); return (f(d1, u1)@f(d0, u0).transposed()).to_4x4()


# ---- the egg on two feet ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def takeout(name, k):
    J = JT; c, hp, an = J['c'], J['hip'], J['ank']; L = {s: (an[s]-hp[s]).length for s in sides}
    def skin(g, p, i, seat):
        n = side(g)
        if g.startswith('Glow'): return {'Eyes': 1}
        if g == 'Shell': return {'Shell': 1}
        if g.startswith('Leg'): s = SD[n]; q = step(.55, 1.05, along(p, hp[s], an[s])); return {'Leg'+n: 1-q, 'Foot'+n: q}
        if g.startswith('Foot'): s = SD[n]; q = step(BALL[s]-.9, BALL[s]+.9, (p-an[s]).dot(J['toe'][s].normalized())); return {'Foot'+n: 1-q, 'Toes'+n: q}
        return {'Body': 1}
    BALL = {-1: 6.0, 1: 6.0}; BALL_ = {s: an[s]+J['toe'][s].normalized()*BALL[s]-J['up'][s].normalized()*1.6 for s in sides}          # the feet bend at the ball, else the toes dig in when he pushes off
    b = Beast(name, k, [('Body', c, c+Z*4, None), ('Shell', V((0, 4.6, 12.2)), V((0, 4.6, 18)), 'Body'), ('Eyes', c+V((0, -5, .9)), c+V((0, -6, .9)), 'Body')]+[q for n, s in SD.items() for q in (('Leg'+n, hp[s], an[s], 'Body'), ('Foot'+n, an[s], an[s]+J['toe'][s]*4, None), ('Toes'+n, BALL_[s], BALL_[s]+J['toe'][s]*2, 'Foot'+n))], skin, ('Body', 'Shell', 'Eyes', 'Leg.L', 'Leg.R'))
    REST = {s: dict(d=J['toe'][s], u=J['up'][s]) for s in sides}
    SOLE_ = {}                                             # every point of a foot seen from the ankle: how far ahead, how high, beyond the ball or not
    for s in sides:
        d_ = V(J['toe'][s]).normalized(); u_ = V(J['up'][s]); u_ = (u_-d_*u_.dot(d_)).normalized(); tp = {g.index for g in b.r.man.vertex_groups if g.name in ('Foot'+side('%+d' % s), 'Toes'+side('%+d' % s))}
        SOLE_[s] = np.array([((v.co-an[s]).dot(d_), (v.co-an[s]).dot(u_)) for v in b.r.man.data.vertices if v.groups and max(v.groups, key=lambda q: q.weight).group in tp])
        q = SOLE_[s]; print('foot', s, 'from %.2f to %.2f' % (q[:, 0].min(), q[:, 0].max()), 'sole by length', [(x, round(float(q[abs(q[:, 0]-x) < .5][:, 1].min()), 2)) for x in range(int(q[:, 0].min())+1, int(q[:, 0].max()))])
    def flat(s, p, bend):                                  # the points of the sole round the ankle at this pitch (+ = toes down) and bend of the toes (+ = up): (ahead, up)
        A = SOLE_[s].copy(); t = A[:, 0] > BALL[s]; o = np.array([BALL[s], -1.6]); q = A[t]-o; A[t] = o+np.stack([q[:, 0]*cos(bend)-q[:, 1]*sin(bend), q[:, 0]*sin(bend)+q[:, 1]*cos(bend)], 1); return np.stack([A[:, 0]*cos(p)+A[:, 1]*sin(p), -A[:, 0]*sin(p)+A[:, 1]*cos(p)], 1)
    def rise(s, p, bend=0.): return -flat(s, p, bend)[:, 1].min()
    def pose(q, f=0):
        """z = middle of the body over the ground, x, y; tilt / roll / yaw; sq = squash; fl, fr = (ankle x, y, A0 + height of the lowest point, yaw, pitch), tl, tr = toes bent up; sh = shell lifted, op = tipped open, e = eyes (1 open)"""
        sq = q['sq']; root = T(V((q['x'], q['y'], q['z']-c.z)))@pivot(c, rz(q['yaw'])@rx(q['tilt'])@ry(q['roll'])); root = root@T(c)@M.Diagonal((1+.45*sq, 1+.45*sq, 1-sq, 1))@T(-c); m = b.fk({}, root); ro = root.to_3x3()
        m['Shell'] = root@T(V((0, 0, q['sh'])))@pivot(b.at['Shell'], rx(-q['op'])); e = q['e']; m['Eyes'] = root@T(b.at['Eyes'])@M.Diagonal((1.+.3*(e-1)*(e > 1), 1, max(.05, e), 1))@T(-b.at['Eyes'])
        for n, s in SD.items():
            x, y, h, yaw, pitch = q['fl' if s > 0 else 'fr']; d = V((s*sin(yaw)*cos(pitch), -cos(yaw)*cos(pitch), -sin(pitch))); u = V((s*sin(yaw)*sin(pitch), -cos(yaw)*sin(pitch), cos(pitch))); bend = q.get('tl' if s > 0 else 'tr', 0.); a = V((s*x, y, h-A0+rise(s, pitch, bend))); H = root@hp[s]; b.to(m, 'Leg'+n, H, a); m['Foot'+n] = T(a)@turn_to(REST[s]['d'], REST[s]['u'], d, u)@T(-an[s])
            m['Toes'+n] = m['Foot'+n]@pivot(BALL_[s], M.Rotation(bend, 4, V(REST[s]['d']).normalized().cross(V(REST[s]['u']).normalized())))
        return m
    A0 = 3.2; S0 = dict(x=0., y=0., z=9.0, tilt=0., roll=0., yaw=0., sq=0., sh=0., op=0., e=1., tl=0., tr=0., fl=(4.4, .9, A0, .35, 0.), fr=(4.4, .9, A0, .35, 0.)); ft = lambda x, y, h, yaw=.35, p=0.: (x, y, A0+h, yaw, p)          # A0: the ankle over a flat sole
    def stand(f): a = tau*f/150; h = sin(2*a); t = bump(f, 96, 5)-.7*bump(f, 105, 5); return pose(sw(S0, x=.35*sin(a), z=9.0+.35*h, roll=.05*sin(a), sq=-.03*h, sh=.12*max(0, h)+.9*abs(t), op=.10*max(0, t), yaw=.12*sin(a+.5)+.10*t, e=1-blinks(f, (40, 118)), fr=ft(4.4, .9, .7*max(0, sin(tau*f/25))*step(60, 64, f)*(1-step(82, 86, f)), .35, -.22*max(0, sin(tau*f/25))*step(60, 64, f)*(1-step(82, 86, f))) ), f)
    b.add('Stand', 150, lambda f: stand(f % 150))
    # waddles with great slapping feet.  A foot on the ground is ROLLED: heel, whole sole, ball with the toes left lying; the ankle goes where the standing point of the sole asks (`way`), so nothing slides or dips (user 2027-01-02: 'passt der Lauf noch ueberhaupt nicht mit den Fuessen')
    N_, G_, DU = 40, 16.0, .54
    def roll(u):                                           # pitch and bend of the toes while it stands, u 0 .. 1
        up = step(.58, 1, u); return -.30*(1-step(0, .20, u))+.62*up, .60*up+.10*(1-step(0, .24, u))
    def way(s, n=480):                                     # ankle ahead of its place at u, the ground taken out: rolls on from standing point to standing point
        x, last, o = 0., None, []
        for i in range(n+1):
            A = flat(s, *roll(i/n)); k = A[:, 1].argmin()
            if last is not None: x += last[1]-A[last[0], 0]
            last = (k, A[k, 0]); o.append(x)
        m = o[n//3]; return [v-m for v in o]
    WAY = {s: way(s) for s in sides}; on_way = lambda s, u: float(np.interp(u*480, range(481), WAY[s])); YB = 1.2
    def tread(s, u):                                       # ankle y, height of the lowest point, pitch, bend
        if u < DU: q = u/DU; return YB-G_*DU*.5+G_*u-on_way(s, q), 0., *roll(q)
        q = (u-DU)/(1-DU); dt = 1e-3; y0, y1 = YB+G_*DU*.5-on_way(s, 1), YB-G_*DU*.5-on_way(s, 0); v0 = (G_-(on_way(s, 1)-on_way(s, 1-dt))/dt/DU)*(1-DU); v1 = (G_-(on_way(s, dt)-on_way(s, 0))/dt/DU)*(1-DU)
        y = (2*q**3-3*q*q+1)*y0+(q**3-2*q*q+q)*v0+(3*q*q-2*q**3)*y1+(q**3-q*q)*v1; p0, b0 = roll(1); p1, b1 = roll(0); e = step(0, .62, q); return y, 2.1*sin(pi*q)**1.3, p0+(-.10-p0)*e+(p1+.10)*step(.55, 1, q), b0*(1-step(0, .45, q))+.22*sin(pi*q)+b1*step(.6, 1, q)
    def walk(f):
        u = f/N_; a = tau*u; L_, R_ = tread(1, u % 1), tread(-1, (u+.5) % 1); w = sin(a-.25); hop = .5-.5*cos(2*a-.5)          # his left foot stands in the first half: the egg leans over the foot that carries it
        side_ = lambda q: 4.3+.5*q; S = lambda t: (t[0], A0+t[1]); return pose(sw(S0, z=9.5+.75*hop, x=1.15*w, y=-.2, tilt=.10+.04*cos(2*a), roll=.13*w, yaw=-.16*cos(a), sq=.05*(1-2*hop), sh=.45*max(0, sin(2*a-1.5)), op=.05*max(0, sin(2*a-1.5)), fl=(side_(L_[1]), *S(L_), .16, L_[2]), fr=(side_(R_[1]), *S(R_), .16, R_[2]), tl=L_[3], tr=R_[3]), f)
    b.add('Walk', N_, lambda f: walk(f % N_))
    # the jump of the drawing: legs kicked out to both sides, he comes down on his prey, the shell claps
    air = dict(z=17.0, sq=-.10, sh=1.5, op=.28, e=1.4, fl=(9.0, -1.0, 15.0, 1.25, .75), fr=(8.4, -1.2, 11.5, 1.30, -.70)); b.keys('Attack', [(0, S0, 's'), (12, dict(z=6.9, sq=.20, tilt=.10, e=.5), 's'), (17, dict(z=6.5, sq=.24, tilt=.12, e=.5), 's'), (30, air, 'o'), (36, dict(air, z=17.4), 's'), (46, dict(z=6.6, y=-2.5, sq=.30, tilt=.30, sh=0., op=0., fl=(6.4, 0., A0, .9, 0.), fr=(6.4, 0., A0, .9, 0.)), 'i'), (54, dict(z=8.0, y=-2.0, sq=-.04, tilt=.10, sh=.5, fl=(5.6, .4, A0, .6, 0.), fr=(5.6, .4, A0, .6, 0.)), 'o'), (72, S0, 's')], pose)
    # snaps: the shell tips back like a mouth and bites forward
    b.keys('Snap', [(0, S0, 's'), (14, dict(tilt=-.20, y=.8, z=9.2, op=.85, sh=.6, e=1.5), 's'), (20, dict(tilt=-.24, y=1.0, z=9.3, op=.95, sh=.7, e=1.5), 's'), (27, dict(tilt=.55, y=-3.0, z=8.2, op=-.02, sh=0., e=.4, sq=.10), 'i'), (34, dict(tilt=.48, y=-2.7, z=8.4, op=.12, sh=.2, e=.6), 'o'), (54, S0, 's')], pose)
    # pulls in the legs and is an egg; Pop = out again
    egg_ = dict(z=5.6, sq=.16, e=.02, sh=-1.9, fl=(1.9, .5, 3.4, .1, .2), fr=(1.9, .5, 3.4, .1, .2)); b.keys('Hide', [(0, S0, 's'), (10, dict(z=10.4, sq=-.06, sh=1.2, e=1.4), 'o'), (24, egg_, 'i'), (30, dict(egg_, roll=.10), 'o'), (38, dict(egg_, roll=-.06), 's'), (50, egg_, 's')], pose); b.keys('Pop', [(0, dict(S0, **egg_), 's'), (16, dict(egg_, roll=.10), 's'), (22, dict(egg_, roll=-.10), 's'), (28, dict(egg_, sq=.24), 's'), (38, dict(S0, z=11.6, sq=-.12, sh=2.2, op=.3, e=1.6, fl=(5.6, .4, A0+2.4, .7, .3), fr=(5.6, .4, A0+2.4, .7, .3)), 'o'), (50, dict(S0, z=8.0, sq=.10), 'i'), (64, S0, 's')], pose)
    b.keys('Hit', [(0, S0, 's'), (6, dict(y=2.0, z=9.8, tilt=-.42, yaw=.4, sh=2.4, op=.4, e=.15, fl=(6.0, -1.6, A0+1.6, .6, -.5), fr=(4.8, 1.2, A0, .5, 0.)), 'o'), (14, dict(y=1.8, z=8.2, tilt=-.25, yaw=.25, sh=.2, op=0., sq=.10, e=.15), 's'), (34, S0, 's')], pose)
    b.keys('Down', [(0, S0, 's'), (8, dict(y=1.6, z=10.5, tilt=-.5, sh=2.2, op=.3, e=.2, fl=(6.0, -2.4, A0+2.4, .6, -.6), fr=(6.0, -2.4, A0+2.4, .6, -.6)), 'o'), (24, dict(y=3.0, z=6.0, tilt=-1.75, sq=.12, e=.04, fl=(4.2, -2.2, 10.6, .5, -1.5), fr=(4.2, -2.2, 10.6, .5, -1.5)), 'i'), (32, dict(y=3.0, z=6.8, tilt=-1.62, e=.04, fl=(4.6, -2.2, 10.9, .7, -1.3), fr=(4.6, -2.2, 10.9, .7, -1.3)), 'o'), (42, dict(y=3.0, z=6.2, tilt=-1.70, sq=.06, e=.04, fl=(5.1, -2.7, 9.8, 1.0, -1.2), fr=(5.1, -2.7, 9.8, 1.0, -1.2)), 's'), (90, dict(y=3.0, z=6.2, tilt=-1.70, sq=.06, e=.04, fl=(5.3, -2.9, 9.5, 1.1, -1.1), fr=(5.3, -2.9, 9.5, 1.1, -1.1)), 's')], pose)
    b.ship(('Attack', 'Snap', 'Hide', 'Pop', 'Hit', 'Down'), dict(ground_units_per_second=G_/N_*60, hit_at=46/60, snap_at=27/60))
MOTION['Takeout'] = takeout


# ---- the eel in the mud -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def eel(name, k):
    P, hd = JT['neck'], JT['hd']; n_ = len(P)-1; N_ = ['N%d' % i for i in range(1, n_+1)]; jp = hd+V((0, 1.2, -4.2)); th = [atan2((b-a).y, (b-a).z) for a, b in zip(P, P[1:])]; be = [th[0]]+[b-a for a, b in zip(th, th[1:])]; drip = JT['drip']
    def skin(g, p, i, seat):
        if g == 'Mud': return {'Root': 1}
        if g in ('LowerLip', 'Drops'): return {'Jaw': 1}
        if g == 'Drip': return {'Drip': 1}
        if g.startswith('Eye') or g == 'UpperLip': return {'Head': 1}
        if g == 'Mouth': q = step(-4.6, -5.6, p.z-hd.z); return {'Head': 1-q, 'Jaw': q}
        q = p
        if g in ('Metal_Sword', 'Grip', 'Arrow', 'Scars'): q = seat(i, P)
        j = step(-3.6, -5.6, q.z-hd.z+.25*(q.y-hd.y)*0)*step(2.0, -1.5, q.y-hd.y) if g == 'Body' else 0; h = step(2.6, -.6, (q-P[-1]).dot((P[-2]-P[-1]).normalized())) if (q-P[-1]).length < 14 and q.y < -6 and q.z < 29 else 0
        w = chain(q, P, N_, .7); o = {b: x*(1-h) for b, x in w.items()}; o['Head'] = h*(1-j); o['Jaw'] = h*j; return o
    b = Beast(name, k, [('Root', (0, 3.4, 0), (0, 3.4, 2), None)]+[(a, P[i], P[i+1], N_[i-1] if i else 'Root') for i, a in enumerate(N_)]+[('Head', P[-1], hd+V((0, -6, 0)), N_[-1]), ('Jaw', jp, jp+V((0, -6, -2)), 'Head'), ('Drip', drip, drip-Z*6, 'Jaw')], skin, ('Drip',))
    def pose(q, f=0):
        """up = neck straightened (1 = a mast), lean forward (+), side, twist, head = nod (+ down), look, jaw, sink = pulled down into the mud, w = size of the wave that runs up the neck"""
        o = {}; w = q['w']
        for i, a in enumerate(N_): t = i/(n_-1); o[a] = rz(q['twist']/n_)@ry(q['side']/n_*(1.2-.4*t)+w*.10*sin(q['ph']-t*3.2))@rx(be[i]*q['up']*(1 if i else .6)+q['lean']*(.50, .34, .16, 0, 0, 0, 0)[i]+w*.05*sin(q['ph']*2-t*3))
        o['Head'] = rz(q['look'])@rx(q['head']); o['Jaw'] = rx(q['jaw']); m = b.fk(o); r_ = T(V((0, 0, -q['sink'])))
        for a in b.bones:
            if a != 'Root': m[a] = r_@m[a]
        d = m['Jaw']@drip; s = max(.02, q['dr']*max(.05, min(1.5, (d.z-.35)/(drip.z-.35)))); m['Drip'] = T(d)@M.Diagonal((min(1, s*1.3), min(1, s*1.3), s, 1))@T(-drip); return m          # the thread of mud hangs straight down
    S0 = dict(up=0., lean=0., side=0., twist=0., head=0., look=0., jaw=0., sink=0., w=0., ph=0., dr=.98)
    def reach(q): return q
    def stand(f): a = tau*f/200; return pose(sw(S0, up=.05+.05*sin(a), side=.30*sin(a), twist=.22*sin(a-.7), head=.05*sin(2*a), look=-.15*sin(a-1.1), jaw=.05+.06*sin(2*a+.6)+.22*bump(f, 130, 8), w=.6, ph=a, dr=.92-.06*sin(a)), f)
    b.add('Stand', 200, lambda f: stand(f % 200))
    def walk(f): a = tau*f/80; return pose(sw(S0, up=.16+.05*sin(2*a), lean=.30+.06*sin(2*a), side=.26*sin(a), twist=.30*sin(a-.6), head=-.16, look=-.22*sin(a-1), jaw=.10+.08*sin(2*a), w=1.3, ph=2*a, dr=.55), f)          # pushes through the mud, body in snakes
    b.add('Walk', 80, lambda f: walk(f % 80))
    b.keys('Attack', [(0, S0, 's'), (20, dict(up=.34, lean=-.55, head=.30, jaw=.30, dr=.3), 's'), (30, dict(up=.38, lean=-.68, head=.36, jaw=.62, side=.05, dr=.1), 's'), (39, dict(up=.50, lean=.76, head=-.44, jaw=.72, dr=.05), 'i'), (43, dict(up=.48, lean=.84, head=-.42, jaw=-.06, dr=.05), 'i'), (54, dict(up=.45, lean=.82, head=-.34, jaw=-.04, twist=.35, dr=.05), 's'), (64, dict(up=.40, lean=.68, head=-.30, jaw=-.04, twist=-.35, dr=.1), 's'), (96, S0, 's')], pose)
    b.keys('Spit', [(0, S0, 's'), (22, dict(up=.30, lean=-.36, head=.34, jaw=-.06, dr=.3), 's'), (36, dict(up=.34, lean=-.46, head=.42, jaw=-.08, dr=.05), 's'), (43, dict(up=.40, lean=.34, head=-.50, jaw=.66, dr=.02), 'i'), (60, dict(up=.38, lean=.28, head=-.46, jaw=.60, dr=.02), 's'), (88, S0, 's')], pose, lambda f, q: dict(w=.9*bump(f, 30, 10), ph=f*.5))
    dn = dict(up=.96, head=0., jaw=.05, sink=54., dr=.02); b.keys('Go_Down', [(0, S0, 's'), (18, dict(up=.50, lean=-.20, jaw=.3, dr=.2), 's'), (34, dict(up=.94, sink=3., jaw=.1, dr=.02), 's'), (64, dn, 'i')], pose, lambda f, q: dict(w=.5*step(20, 40, f), ph=f*.35)); b.keys('Come_Up', [(0, dict(S0, **dn), 's'), (26, dict(dn, sink=2., jaw=.55), 'o'), (40, dict(up=.72, lean=-.12, jaw=.60, sink=0., head=.1, dr=.05), 's'), (72, S0, 's')], pose, lambda f, q: dict(w=.7*(1-step(20, 60, f)), ph=-f*.4))
    b.keys('Hit', [(0, S0, 's'), (6, dict(up=.30, lean=-.48, side=.45, head=-.55, look=.40, jaw=.55, dr=.3), 'o'), (14, dict(up=.22, lean=-.36, side=.30, head=-.30, look=.20, jaw=.30, dr=.4), 's'), (36, S0, 's')], pose)
    b.keys('Down', [(0, S0, 's'), (10, dict(up=.62, lean=-.4, side=.2, head=-.5, jaw=.7, dr=.05), 'o'), (30, dict(up=.66, lean=-.2, side=-.35, head=-.3, jaw=.6, dr=.02), 's'), (56, dict(up=.52, lean=.86, side=-.12, head=-.50, jaw=.34, dr=.02), 'i'), (62, dict(up=.52, lean=.80, side=-.12, head=-.56, jaw=.42, dr=.02), 'o'), (70, dict(up=.52, lean=.86, side=-.12, head=-.50, jaw=.34, dr=.02), 'i'), (150, dict(up=.52, lean=.86, side=-.12, head=-.58, jaw=.30, sink=1., dr=.02), 's')], pose)
    b.ship((), dict(hit_at=41/60, spit_at=43/60, down_from=34/60, up_at=26/60))
MOTION['Mud_Eel'] = eel


# ---- the horned grub ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def mute(name, k):
    S_, R_ = JT['seg'], JT['r']; n_ = len(S_); B_ = ['S%d' % i for i in range(n_)]; hp, md = JT['head'], JT['mand']
    def skin(g, p, i, seat):
        if g.startswith('Mand'): return {'Mand'+side(g): 1}
        if g in ('Muscle', 'Skull', 'Teeth', 'HeadHorn') or g.startswith('Eye'): return {'Head': 1}
        if g == 'Fold': q = step(-7.8, -9.3, p.y)*.5; return {'S0': 1-q, 'Head': q}
        q = seat(i, S_, 900) if g == 'Horns' else p; best = min(range(n_-1), key=lambda a: (q-S_[a].lerp(S_[a+1], min(1, max(0, along(q, S_[a], S_[a+1]))))).length); t = min(1, max(0, along(q, S_[best], S_[best+1]))); t = step(.12, .88, t); return {B_[best]: 1-t, B_[best+1]: t}
    b = Beast(name, k, [('S0', S_[0], S_[0]+Z*4, None)]+[(B_[i], S_[i], S_[i]+Z*3, B_[i-1]) for i in range(1, n_)]+[('Head', hp, hp-Y*5, 'S0')]+[('Mand'+n, md[s], md[s]-Y*5, 'Head') for n, s in SD.items()], skin, tuple(B_)+('Head',))
    def pose(q, f=0, each=None):
        """y, z = shift of the front; pitch of the front, bend = the whole body sideways, curl = rolled in upright, head = (out, nod, look), mand = open, each(i) -> (dy, dz, swell) per ring"""
        m = {}; p = T(V((q['x'], q['y'], q['z'])))@pivot(S_[0], rz(q['yaw'])@rx(q['rl']-q['pitch'])); m['S0'] = p
        for i in range(1, n_): p = p@pivot((S_[i-1]+S_[i])/2, rz(q['bend']/(n_-1))@rx(q['curl']/(n_-1)+(q['pitch']*.85 if i == 1 else q['pitch']*.15 if i == 2 else 0))); m[B_[i]] = p
        for i in range(n_):
            dy, dz, sw_ = each(i) if each else (0, 0, 0); m[B_[i]] = T(V((0, dy, dz)))@m[B_[i]]@T(S_[i])@M.Diagonal((1+sw_, 1-.8*sw_, 1+sw_, 1))@T(-S_[i])
        o, nd, lk = q['head']; m['Head'] = m['S0']@T(V((0, -o, -.25*o)))@pivot(hp, rz(lk)@rx(nd))
        for n, s in SD.items(): m['Mand'+n] = m['Head']@pivot(md[s], rz(s*q['mand']))
        return m
    S0 = dict(x=0., y=0., z=0., yaw=0., rl=0., pitch=0., bend=0., curl=0., head=(0., 0., 0.), mand=0.); br = lambda f, N, a: (lambda i: (0, 0, a*sin(tau*f/N-i*.75)))
    b.add('Stand', 150, lambda f: pose(sw(S0, bend=.16*sin(tau*f/150), head=(.35+.35*sin(tau*f/75), .06*sin(tau*f/75), .14*sin(tau*f/150+.6)), mand=.08+.10*sin(tau*f/75+1)+.35*abs(sin(tau*f/12))*step(88, 92, f % 150)*(1-step(110, 114, f % 150))), f, br(f, 75, .035)))
    def crawl(f, N=60, A=1.55):                            # a wave runs from the tail to the head: a ring that is lifted goes forward, one that lies pushes
        w = lambda i: tau*f/N+i*.95; return pose(sw(S0, bend=.14*sin(tau*f/N), head=(.5+.5*sin(w(0)-.6), .07*sin(w(0)), .08*sin(tau*f/N)), mand=.12+.12*sin(tau*f/N)), f, lambda i: (A*sin(w(i)), 1.6*max(0, -cos(w(i)))**1.3, -.07*cos(w(i))))
    b.add('Walk', 60, lambda f: crawl(f % 60))
    b.keys('Attack', [(0, S0, 's'), (20, dict(y=3.2, z=3.2, pitch=.46, head=(-1.0, .30, 0.), mand=.50), 's'), (29, dict(y=3.6, z=3.6, pitch=.52, head=(-1.2, .34, 0.), mand=.62), 's'), (38, dict(y=-4.6, z=0., pitch=-.03, head=(3.4, -.12, 0.), mand=.62), 'i'), (41, dict(y=-4.8, z=0., pitch=-.03, head=(3.4, -.10, 0.), mand=-.28), 'l'), (50, dict(y=-4.4, z=.2, pitch=.02, head=(3.0, -.05, .30), mand=-.26), 's'), (58, dict(y=-4.0, z=.2, pitch=.02, head=(2.6, -.05, -.30), mand=-.24), 's'), (84, S0, 's')], pose)
    # horns out: he swells and every thorn stands
    b.keys('Bristle', [(0, S0, 's'), (16, dict(head=(-1.6, .2, 0.), mand=-.1), 's'), (24, dict(head=(1.6, -.15, 0.), mand=.7, z=.8, pitch=.10), 'i'), (70, dict(head=(1.4, -.12, 0.), mand=.6, z=.8, pitch=.10), 's'), (94, S0, 's')], lambda q, f: pose(q, f, lambda i: (0, 0, -.07*step(0, 16, f-i)*(1-step(18+i, 24+i, f))+.13*step(18+i, 26+i, f)*(1-step(66, 90, f))+.02*sin(f*.9+i)*step(26, 30, f)*(1-step(60, 70, f)))))
    # rolls himself up, nothing but thorns outside; Unroll back
    ro = dict(curl=-6.6, rl=2.35, pitch=0., z=5., y=6., head=(-2.4, .5, 0.), mand=-.3); b.keys('Curl', [(0, S0, 's'), (14, dict(pitch=.20, z=1., head=(.8, -.1, 0.)), 's'), (44, ro, 's'), (52, dict(ro, curl=-6.3), 'o'), (60, ro, 's')], pose); b.keys('Uncurl', [(0, dict(S0, **ro), 's'), (30, dict(curl=.25, rl=0., pitch=.15, z=.9, head=(1., -.1, 0.), mand=.4), 's'), (46, S0, 's')], pose)
    b.keys('Hit', [(0, S0, 's'), (6, dict(y=2.4, z=1.2, pitch=.20, bend=.5, head=(-1.8, .25, .35), mand=.5), 'o'), (14, dict(y=2.0, z=.4, pitch=.08, bend=.35, head=(-1.4, .15, .2), mand=.2), 's'), (34, S0, 's')], pose)
    b.keys('Down', [(0, S0, 's'), (10, dict(y=1.5, z=4.2, pitch=.62, bend=.3, head=(1., -.5, .2), mand=.8), 'o'), (30, dict(y=1.5, z=4.6, pitch=.66, bend=-.4, head=(1., -.55, -.2), mand=.7), 's'), (48, dict(y=0., z=-.2, pitch=-.06, bend=.35, head=(1.6, .30, .25), mand=.35), 'i'), (54, dict(y=0., z=.5, pitch=0., bend=.35, head=(1.6, .26, .25), mand=.40), 'o'), (62, dict(y=0., z=0., pitch=-.06, bend=.35, head=(1.6, .30, .25), mand=.35), 'i'), (120, dict(y=0., z=0., pitch=-.06, bend=.35, head=(1.8, .32, .25), mand=.45), 's')], lambda q, f: pose(q, f, lambda i: (0, 0, -.10*step(60, 110, f))))
    b.ship(('Stand', 'Walk', 'Attack', 'Bristle', 'Curl', 'Uncurl', 'Hit', 'Down'), dict(ground_units_per_second=tau*1.55, hit_at=40/60, bristle_from=24/60, bristle_to=70/60))
MOTION['Mute'] = mute


# ---- the spider that never keeps its feet still -----------------------------------------------------------------------------------------------------------------------------------------------------------------------
def spider(name, k):
    LG, h = JT['legs'], JT['h']; key = lambda i, s: '%d%s' % (i+1, '.L' if s > 0 else '.R'); c = V((0, .4, 11.6)); ab = V((0, 4.4, 13.2)); nk = V((0, -4.0, 11.6)); jw = {s: h+V((s*2.7, -3.2, -2.7)) for s in sides}; fe = {s: h+V((s*3.0, -1.6, -2.9)) for s in sides}
    def skin(g, p, i, seat):
        if g in ('Body', 'Thorns'): return {'Abdomen': 1}
        if g == 'Chest': return {'Body': 1}
        if g.startswith('Jaw'): return {'Jaw'+side(g): 1}
        if g.startswith('Feeler'): return {'Feeler'+side(g): 1}
        if g.startswith('Leg'):
            a, s = g[3:].split('_'); K_ = (int(a), int(s)); A, K, F = LG[K_]; n = key(*K_)
            if p.z < 2.1 and (p-F).length < 5.5: return {'Foot'+n: 1}
            d1 = (p-A.lerp(K, min(1, max(0, along(p, A, K))))).length; d2 = (p-K.lerp(F, min(1, max(0, along(p, K, F))))).length; return {'Upper'+n: 1} if d1 < d2 else {'Lower'+n: 1}
        return {'Head': 1}
    bones = [('Body', c, c+Z*3, None), ('Abdomen', ab, V((0, 15, 18)), 'Body'), ('Head', nk, nk-Y*5, 'Body')]+[(q+n, d[s], d[s]+V((0, -3, -4)), 'Head') for n, s in SD.items() for q, d in (('Jaw', jw), ('Feeler', fe))]
    for (i, s), (A, K, F) in LG.items(): n = key(i, s); bones += [('Upper'+n, A, K, 'Body'), ('Lower'+n, K, F, 'Upper'+n), ('Foot'+n, F, F+V((s*3, 0, 0)), 'Lower'+n)]
    b = Beast(name, k, bones, skin)
    def pose(q, f=0, foot=lambda i, s: (0, 0, 0)):
        """x, y, z = shift of the body, yaw, tilt (+ head down), roll; ab = abdomen lifted, wag; nod, look; jaw = open; feel; foot(i, s) -> shift of the foot from its place (x outwards); spread pulls all feet in or out"""
        root = T(V((q['x'], q['y'], q['z'])))@pivot(c, rz(q['yaw'])@rx(q['tilt'])@ry(q['roll'])); o = dict(Abdomen=rz(q['wag'])@rx(-q['ab']), Head=rz(q['look'])@rx(q['nod']))
        for n, s in SD.items(): o['Jaw'+n] = rz(s*q['jaw']*.55)@ry(-s*q['jaw']*.55); o['Feeler'+n] = rx(.25*sin(q['feel']+s))@ry(-s*.18*sin(q['feel']*1.3))
        m = b.fk(o, root)
        for (i, s), (A, K, F) in LG.items():
            n = key(i, s); dx, dy, dz = foot(i, s); g = V((F.x*q['spread']+s*dx, F.y*q['spread']+dy, F.z+dz)); G_ = T(V((q['gx'], q['gy'], 0)))@rz(q['gyaw']); g = G_@g; a = root@A; l1, l2 = (K-A).length, (F-K).length; d = g-a
            if d.length > l1+l2-.1: g = a+d.normalized()*(l1+l2-.1)
            if d.length < abs(l1-l2)+.3: g = a+d.normalized()*(abs(l1-l2)+.3)
            ou = (G_.to_3x3()@V((F.x-A.x, F.y-A.y, 0))).normalized(); kn = joint(a, g, l1, l2, Z*1.0+ou*.35); m['Upper'+n] = align(A, K, a, kn); m['Lower'+n] = align(K, F, kn, g); tip = max(0, min(1, dz/3)); m['Foot'+n] = T(g)@(G_.to_3x3()@M.Rotation(.7*tip, 3, V((-F.y, F.x, 0)).normalized())).to_4x4()@T(-F)
        return m
    S0 = dict(x=0., y=0., z=0., yaw=0., tilt=0., roll=0., ab=0., wag=0., nod=0., look=0., jaw=0., feel=0., spread=1., gx=0., gy=0., gyaw=0.)
    tap = {(0, 1): (12, 24, 36), (2, -1): (30, 44), (3, 1): (58, 70, 82), (1, -1): (76, 88), (0, -1): (104, 114, 124), (2, 1): (118, 132), (1, 1): (146, 156), (3, -1): (150, 164)}
    def busy(f): return lambda i, s: (lambda u: (.5*u, -.5*u, 2.0*u))(sum(bump(f, t, 2.9) for t in tap[(i, s)]))
    def stand(f): a = tau*f/180; return pose(sw(S0, x=.25*sin(a), z=.25*sin(2*a), roll=.02*sin(a), ab=.05*sin(2*a+.5), wag=.07*sin(a), nod=.05*sin(2*a), look=.16*sin(a+.5), jaw=.08+.10*sin(2*a)+.35*(bump(f, 66, 4)+bump(f, 76, 4)), feel=f*.21), f, busy(f % 180))
    b.add('Stand', 180, lambda f: stand(f % 180))
    def walk(f, N=32, G=13.0):                             # two sets of four feet in turn, quick
        def foot(i, s):
            ph = ((i+(s < 0)) % 2)*.5+.04*i; u = (f/N-ph) % 1
            if u < .56: return (0, -G*.28+G*u, 0)
            t = (u-.56)/.44; return (.4*sin(pi*t), G*.28-G*.56*E_(t), 2.9*sin(pi*t))
        a = tau*f/N; return pose(sw(S0, z=.35+.22*sin(2*a), yaw=.035*sin(a), roll=.03*cos(a), tilt=.03, ab=.06*sin(2*a+1), wag=.08*sin(a+.6), nod=-.04, jaw=.12+.10*sin(2*a), feel=f*.4), f, foot)
    b.add('Walk', 32, lambda f: walk(f % 32))
    up_ = lambda w: (lambda i, s: (-1.0*w, -2.0*w, 11.0*w) if i == 0 else (-.4*w, -1.0*w, 5.5*w) if i == 1 else (0, 0, 0))
    def atk(q, f): w = q['arm']; return pose(q, f, up_(w))
    A0 = dict(S0, arm=0.); b.keys('Attack', [(0, A0, 's'), (18, dict(y=2.6, z=2.8, tilt=-.50, ab=-.18, nod=-.10, jaw=.9, arm=1.), 's'), (28, dict(y=2.9, z=3.1, tilt=-.55, ab=-.20, nod=-.12, jaw=1.1, arm=1.1), 's'), (37, dict(y=-5.2, z=-3.0, tilt=.26, ab=.22, nod=-.22, jaw=1.1, arm=0.), 'i'), (40, dict(y=-5.4, z=-3.1, tilt=.28, ab=.24, nod=-.20, jaw=-.28, arm=0.), 'l'), (52, dict(y=-4.6, z=-2.4, tilt=.20, ab=.16, nod=-.16, jaw=-.20, arm=0.), 's'), (74, A0, 's')], atk)
    # the jump: gathers all eight legs under him and is in the air
    fl_ = lambda w: (lambda i, s: (-3.0*w, (-1.5 if i < 2 else 1.5)*w, 9.0*w)); b.keys('Leap', [(0, A0, 's'), (16, dict(z=-5.0, ab=.20, nod=-.15, jaw=.2), 's'), (22, dict(z=-5.6, ab=.24, nod=-.18, jaw=.2), 's'), (36, dict(z=12.0, tilt=-.20, jaw=.9, arm=1.), 'o'), (42, dict(z=12.6, tilt=-.02, jaw=1.1, arm=1.1), 's'), (54, dict(z=-4.4, tilt=.16, jaw=-.2, ab=.25, spread=1.10), 'i'), (62, dict(z=-3.2, tilt=.08, jaw=0., ab=.1, spread=1.06), 'o'), (82, A0, 's')], lambda q, f: pose(q, f, fl_(q['arm'])))
    # threatens: front legs in the air, saws clatter
    b.keys('Threat', [(0, A0, 's'), (20, dict(z=1.8, y=1.6, tilt=-.40, ab=-.15, arm=1., jaw=.8), 's'), (80, dict(z=1.8, y=1.6, tilt=-.40, ab=-.15, arm=1., jaw=.8), 's'), (104, A0, 's')], lambda q, f: (lambda e: pose(sw(q, jaw=q['jaw']+.45*e*sin(f*.9), roll=.06*e*sin(f*.22), look=.2*e*sin(f*.15)), f, lambda i, s: (lambda p: (p[0]+(1.4*e*sin(f*.5+s) if i < 2 else 0), p[1], p[2]+(1.5*e*sin(f*.5+1.6*s) if i < 2 else 0)))(up_(q['arm'])(i, s))))(step(16, 28, f)*(1-step(72, 84, f))))
    b.keys('Hit', [(0, A0, 's'), (6, dict(y=2.8, z=-1.8, tilt=-.20, roll=.14, yaw=.16, ab=.2, nod=-.3, jaw=.9, look=.3), 'o'), (14, dict(y=2.4, z=-2.2, tilt=-.10, roll=.08, yaw=.10, ab=.1, nod=-.15, jaw=.4), 's'), (34, A0, 's')], atk)
    cu = lambda w: (lambda i, s: (-LG[(i, s)][2].x*s*.62*w, -LG[(i, s)][2].y*.62*w, 0))
    def over(q, f):                                        # falls on his back, all legs close over the belly
        w = q['arm']; m = pose(sw(q, tilt=0., roll=0.), f, lambda i, s: (lambda d: (d[0], d[1], 3.0*w+1.1*w*sin(f*.55+i*1.7+s)*(1-step(58, 86, f))))(cu(w)(i, s))); r_ = pivot(V((0, 2, 11)), ry(q['roll'])); return {a: T(V((0, 0, q['gz'])))@r_@x for a, x in m.items()}
    D0 = dict(A0, gz=0.); b.keys('Down', [(0, D0, 's'), (10, dict(z=3.5, arm=.25, roll=.3, jaw=.9), 'o'), (30, dict(z=0., arm=.75, roll=2.9, gz=2., jaw=.6), 'i'), (36, dict(z=0., arm=.6, roll=3.2, gz=2.4, jaw=.5), 'o'), (46, dict(z=0., arm=.9, roll=pi, gz=2., jaw=.4), 's'), (88, dict(z=0., arm=1.12, roll=pi, gz=2., jaw=.15, ab=.1), 's'), (110, dict(z=0., arm=1.12, roll=pi, gz=2., jaw=.15, ab=.1), 's')], over)
    b.ship(('Leap', 'Down'), dict(ground_units_per_second=13.0/32*60, hit_at=39/60, leap_at=54/60))
MOTION['Busy_Foot'] = spider


# ---- the harpy --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def harpy(name, k):
    W, TH, KN, AN, bd, nk, tl = [JT[q] for q in ('wing', 'thigh', 'knee', 'ank', 'body', 'neck', 'tail')]
    def skin(g, p, i, seat):
        n = side(g); s = SD[n]
        if g == 'Body': h = step(nk.z-1.2, nk.z+1.0, p.z) if abs(p.x) < 2 else 0; a = step(2.6, 4.2, abs(p.x)); q = '.L' if p.x > 0 else '.R'; return {'Body': (1-h)*(1-a), 'Head': h*(1-a), 'WingA'+q: a}
        if g == 'Down': return {'Body': 1}
        if g.startswith('Wing'):
            q = seat(i, W[s], 420); w = chain(q, W[s], ('WingA'+n, 'WingB'+n, 'WingC'+n), .45); t = along(q, W[s][0], W[s][1]); a = step(-.15, .30, t); w['WingA'+n] = w.get('WingA'+n, 0); o = {x: y*a for x, y in w.items()}; o['Body'] = o.get('Body', 0)+1-a; return o
        if g.startswith('Breeches'): q = seat(i, [TH[s], KN[s]], 420); a = step(TH[s].z+.9, TH[s].z-1.6, q.z); return {'Body': 1-a, 'Thigh'+n: a}
        if g.startswith('Leg'): q = step(.62, .92, along(p, TH[s], KN[s])); f_ = step(.72, 1.0, along(p, KN[s], AN[s])); return {'Thigh'+n: 1-q, 'Shin'+n: q*(1-f_), 'Foot'+n: q*f_}
        if g == 'Tailfan': return {'Tail': 1}
        return {'Head': 1}
    b = Beast(name, k, [('Body', bd, bd+Z*4, None), ('Head', nk, nk-Y*4, 'Body'), ('Tail', tl, tl+V((0, 7, -3)), 'Body')]+[q for n, s in SD.items() for q in (('WingA'+n, W[s][0], W[s][1], 'Body'), ('WingB'+n, W[s][1], W[s][2], 'WingA'+n), ('WingC'+n, W[s][2], W[s][3], 'WingB'+n), ('Thigh'+n, TH[s], KN[s], 'Body'), ('Shin'+n, KN[s], AN[s], 'Thigh'+n), ('Foot'+n, AN[s], AN[s]+V((0, -3, -1)), 'Shin'+n))], skin)
    def pose(q, f=0):
        """x y z, tilt (+ bends forward), roll, yaw; w = (beat, fold, sweep back) of the wings: beat 0 = thrown up as drawn, + = down; lag of the hand; nod, look; t = tail lifted; legs (thigh swung forward, knee, claws spread) left / right"""
        root = T(V((q['x'], q['y'], q['z'])))@pivot(bd, rz(q['yaw'])@rx(q['tilt'])@ry(q['roll'])); o = dict(Head=rz(q['look'])@rx(q['nod']), Tail=rx(-q['t'])); be, fo, sb = q['w']
        for n, s in SD.items():
            o['WingA'+n] = ry(s*(be*.95+fo*.55))@rz(s*(sb+.55*fo)); o['WingB'+n] = ry(s*(be*.35+q['lag']*.45-fo*.55))@rz(s*(.30*sb+.75*fo)); o['WingC'+n] = ry(s*(q['lag']*.75+.10*be+fo*1.1))@rz(s*(.35*fo)); th_, kn_, cl_ = q['ll' if s > 0 else 'lr']; o['Thigh'+n] = rx(-th_); o['Shin'+n] = rx(kn_); o['Foot'+n] = rx(cl_)
        return b.fk(o, root)
    S0 = dict(x=0., y=0., z=0., tilt=0., roll=0., yaw=0., w=(.5, 0., 0.), lag=0., nod=0., look=0., t=0., ll=(0., 0., 0.), lr=(0., 0., 0.))
    def beat(f, N, A=1.0, mid=.62): a = tau*f/N; return (mid-A*.62*cos(a), 0., .10*sin(a)), -.85*A*sin(a), -cos(a)          # down strong, up with folded hands
    def hover(f, N=40): w, lag, d = beat(f, N); a = tau*f/N; g = tau*f/160; return pose(sw(S0, z=4.0+1.0*sin(a+2.4), x=.6*sin(g), y=.5*cos(g), tilt=.06+.05*sin(a), roll=.05*sin(g), w=w, lag=lag, nod=-.05*sin(a), look=.28*sin(g+.5), t=.14*sin(a-1.2), ll=(.10*sin(a-1), .14*sin(a-1.6), .2), lr=(.08*sin(a-1.3), .12*sin(a-1.9), .1)), f)
    b.add('Stand', 160, hover)
    def fly(f, N=32): w, lag, d = beat(f, N, 1.15); a = tau*f/N; return pose(sw(S0, z=5.0+.9*sin(a+2.4), tilt=.72, w=(w[0], 0., .22+w[2]), lag=lag, nod=-.58, t=.30+.10*sin(a-1.2), ll=(-.85, .55+.08*sin(a), .7), lr=(-1.15, .40+.08*sin(a-.5), .7)), f)
    b.add('Walk', 32, fly)
    # comes down with the claws first
    b.keys('Attack', [(0, dict(S0, z=4.), 's'), (16, dict(z=10., tilt=-.25, w=(-.15, 0., 0.), lag=.3, nod=.25, ll=(.5, .5, 0.), lr=(.3, .7, 0.), t=.3), 's'), (24, dict(z=11., tilt=-.30, w=(-.20, 0., 0.), lag=.35, nod=.30, ll=(.6, .6, 0.), lr=(.4, .8, 0.), t=.3), 's'), (36, dict(z=-.6, y=-6.0, tilt=-.60, w=(.10, .25, .45), lag=-.3, nod=.45, ll=(1.15, -.35, -.5), lr=(.75, -.30, -.5), t=-.3), 'i'), (44, dict(z=1.0, y=-5.0, tilt=-.35, w=(.95, 0., 0.), lag=.5, nod=.3, ll=(.7, .5, .7), lr=(.4, .6, .7)), 'o'), (56, dict(z=6.0, y=-2.0, tilt=0., w=(-.05, 0., 0.), lag=-.6, ll=(.3, .5, .6), lr=(.2, .4, .5)), 's'), (68, dict(z=5.5, w=(1.0, 0., 0.), lag=.5), 's'), (82, dict(S0, z=4.), 's')], pose)
    # wing blow: one great beat forward that throws wind (and feathers) at you
    b.keys('Gust', [(0, dict(S0, z=4.), 's'), (18, dict(z=6.5, y=1.5, tilt=-.35, w=(-.25, 0., -.45), lag=.2, nod=.25, ll=(.4, .5, 0.), lr=(.3, .5, 0.)), 's'), (28, dict(z=6.8, y=1.8, tilt=-.40, w=(-.30, 0., -.55), lag=.3, nod=.28, ll=(.4, .6, 0.), lr=(.3, .6, 0.)), 's'), (37, dict(z=3.6, y=-.5, tilt=.38, w=(.75, 0., .95), lag=.9, nod=-.35, ll=(-.3, .3, .3), lr=(-.4, .3, .3)), 'i'), (46, dict(z=3.2, tilt=.36, w=(.85, 0., 1.05), lag=.5, nod=-.32, ll=(-.3, .3, .3), lr=(-.4, .3, .3)), 'o'), (60, dict(z=5., w=(-.05, 0., 0.), lag=-.5), 's'), (76, dict(S0, z=4.), 's')], pose)
    # screams: neck stretched, wings wide
    b.keys('Screech', [(0, dict(S0, z=4.), 's'), (16, dict(z=3.4, tilt=.15, nod=.45, w=(.85, .2, 0.), lag=.3), 's'), (26, dict(z=5.2, tilt=-.22, nod=-.62, w=(.10, 0., -.15), lag=-.2, ll=(.3, .3, .5), lr=(.2, .3, .5), t=.3), 'i'), (66, dict(z=5.2, tilt=-.22, nod=-.62, w=(.16, 0., -.15), lag=-.2, ll=(.3, .3, .5), lr=(.2, .3, .5), t=.3), 's'), (86, dict(S0, z=4.), 's')], pose, lambda f, q: (lambda e: dict(look=.06*e*sin(f*1.7), w=(q['w'][0]+.10*e*sin(f*.9), q['w'][1], q['w'][2]), nod=q['nod']+.03*e*sin(f*2.1)))(step(24, 30, f)*(1-step(60, 70, f))))
    b.keys('Hit', [(0, dict(S0, z=4.), 's'), (6, dict(z=5.0, y=3.0, tilt=-.50, roll=.30, w=(.05, .45, .2), lag=.5, nod=.5, look=-.3, ll=(.7, .5, .4), lr=(.9, .4, .4)), 'o'), (15, dict(z=3.0, y=2.4, tilt=-.25, roll=.15, w=(1.0, .1, 0.), lag=.5, nod=.2), 's'), (26, dict(z=4.4, y=1., w=(0., 0., 0.), lag=-.5), 's'), (38, dict(S0, z=4.), 's')], pose)
    li = dict(z=-12.0, y=3.0, tilt=-1.40, w=(1.25, .15, .1), lag=-.2, nod=.25, look=.5, ll=(.55, .9, .9), lr=(.25, 1.1, .9), t=-.2); b.keys('Down', [(0, dict(S0, z=4.), 's'), (10, dict(z=6.0, y=2.5, tilt=-.55, roll=.3, w=(-.1, .6, .2), lag=.5, nod=.5, ll=(.8, .5, .4), lr=(1., .4, .4)), 'o'), (30, dict(li, z=-9.0), 'i'), (38, dict(li, z=-8.0, w=(1.0, .15, .1)), 'o'), (46, li, 'i'), (100, li, 's')], pose)
    b.ship(('Attack', 'Down'), dict(ground_units_per_second=24.0, hit_at=36/60, gust_at=37/60, screech_from=26/60, screech_to=66/60))
MOTION['Harpy_Drawn'] = harpy


# ---- the pale wasp ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def wasp(name, k):
    F_, H_, bd, LG, mo, tc, wg, wd = [JT[q] for q in ('front', 'hind', 'body', 'legs', 'mouth', 'tailc', 'wing', 'wdir')]; fn, hn = ['F1', 'F2', 'F3', 'F4'], ['H1', 'H2', 'H3', 'H4']; key = lambda i, s: '%d%s' % (i+1, '.L' if s > 0 else '.R')
    def skin(g, p, i, seat):
        if g == 'Front': t = step(-.3, .5, along(p, F_[0], F_[1])); w = chain(p, F_, fn, .7); o = {a: x*t for a, x in w.items()}; o['Body'] = 1-t; return o
        if g == 'Hind': t = step(-.3, .5, along(p, H_[0], H_[1])); w = chain(p, H_, hn, .7); o = {a: x*t for a, x in w.items()}; o['Body'] = 1-t; return o
        if g == 'Case': t = .5*step(H_[1].z+2, H_[3].z, p.z); return {'Body': 1-t, 'H1': t}
        if g == 'Head' or g.startswith('Eye'): return {'Head': 1}
        if g.startswith('Mouth'): return {'Mouth'+side(g): 1}
        if g.startswith('Tail'): return {'Claw'+side(g): 1}
        if g.startswith(('Wing', 'Vein')): a, s = g[4:].split('_'); return {'Wing'+key(int(a), int(s)): 1}
        a, s = g[3:].split('_'); A, K, C, E = LG[(int(a), int(s))]; n = key(int(a), int(s)); d = [(p-x.lerp(y, min(1, max(0, along(p, x, y))))).length for x, y in ((A, K), (K, C), (C, E))]; return {('Upper', 'Lower', 'Tip')[d.index(min(d))]+n: 1}
    bones = [('Body', bd, bd+Z*3, None)]+[(a, F_[i], F_[i+1], fn[i-1] if i else 'Body') for i, a in enumerate(fn)]+[('Head', F_[-1], F_[-1]+V((0, -2, -3)), 'F4')]+[(a, H_[i], H_[i+1], hn[i-1] if i else 'Body') for i, a in enumerate(hn)]
    for n, s in SD.items(): bones += [('Mouth'+n, mo+V((s*.9, 0, 0)), mo+V((s*1.4, -2, -4)), 'Head'), ('Claw'+n, tc+V((s*.9, 0, .6)), tc+V((s*1.4, -1, -3)), 'H4')]
    for (i, s), (A, K, C, E) in LG.items(): n = key(i, s); bones += [('Upper'+n, A, K, 'Body'), ('Lower'+n, K, C, 'Upper'+n), ('Tip'+n, C, E, 'Lower'+n)]
    for (j, s), o in wg.items(): bones.append(('Wing'+key(j, s), o, o+wd[(j, s)]*8, 'Body'))
    b = Beast(name, k, bones, skin)
    def pose(q, f=0, leg=None):
        """x y z tilt roll yaw; neck = front part raised (+) or bowed, curve sideways; hind = tail swung forward (+); mo = mouth open, cl = tail pincers open; wv = size of the whirr (0 = wings folded back), lg = (drawn in, forward)"""
        root = T(V((q['x'], q['y'], q['z'])))@pivot(bd, rz(q['yaw'])@rx(q['tilt'])@ry(q['roll'])); o = {}
        for i, a in enumerate(fn): o[a] = rz(q['side']/4)@rx(-q['neck']/4+.03*sin(f*.10-i))
        for i, a in enumerate(hn): o[a] = rx(-q['hind']/4*(.7+.2*i)+.03*sin(f*.10-i-2))@ry(.02*sin(f*.07-i))
        o['Head'] = rz(q['look'])@rx(-q['nod']); dr, fo = q['lg']
        for n, s in SD.items(): o['Mouth'+n] = ry(-s*(q['mo']*.5+.08*sin(f*.35+s)))@rx(.10*sin(f*.28+s)); o['Claw'+n] = ry(-s*(q['cl']*.5+.05*sin(f*.2)))
        for (i, s) in LG: n = key(i, s); ph = f*.10+i*1.3+(s < 0)*2; w_ = leg(i, s) if leg else (0, 0); o['Upper'+n] = rz(-s*(fo*.5+w_[0]))@ry(s*(.05*sin(ph)-dr*.35+w_[1])); o['Lower'+n] = ry(s*(.07*sin(ph-.8)+dr*.80)); o['Tip'+n] = ry(s*(.09*sin(ph-1.5)+dr*.35))
        for (j, s) in wg: n = key(j, s); wv = q['wv']; fl = sin(tau*f/6+j*.9)*wv; back = (1-min(1, wv*2)); o['Wing'+n] = ry(s*(fl*.62+.16*wv+back*(.35+.25*j)))@rz(s*back*(.95-.30*j))          # 10 beats a second
        return b.fk(o, root)
    S0 = dict(x=0., y=0., z=0., tilt=0., roll=0., yaw=0., neck=0., side=0., hind=0., look=0., nod=0., mo=0., cl=0., wv=1., lg=(0., 0.))
    def hover(f): a = tau*f/180; return pose(sw(S0, z=1.4+.9*sin(2*a), x=.9*sin(a), y=.6*cos(a), roll=.07*sin(a), yaw=.05*sin(a+.7), neck=.10*sin(2*a+.5), side=.25*sin(a+.4), hind=.14*sin(2*a-.7), look=.14*sin(a), mo=.15+.25*max(0, sin(2*a)), cl=.12+.12*sin(2*a+1)), f)
    b.add('Stand', 180, hover); b.add('Walk', 60, lambda f: (lambda a: pose(sw(S0, z=2.2+.6*sin(2*a), tilt=.30, neck=.55+.06*sin(2*a), hind=-.75+.10*sin(2*a-.8), roll=.05*sin(a), mo=.2, lg=(.45, -.55)), f))(tau*f/60))
    # shoots forward and seizes with the mouth
    b.keys('Attack', [(0, dict(S0, z=1.4), 's'), (20, dict(y=4.0, z=5.0, tilt=-.30, neck=.85, hind=.35, mo=1.0, lg=(.2, .5)), 's'), (28, dict(y=4.6, z=5.4, tilt=-.36, neck=.95, hind=.42, mo=1.25, lg=(.2, .6)), 's'), (37, dict(y=-8.0, z=-1.0, tilt=.40, neck=.20, hind=-.40, mo=1.25, lg=(-.1, .9)), 'i'), (40, dict(y=-8.4, z=-1.2, tilt=.42, neck=.10, hind=-.45, mo=-.35, lg=(.5, .9)), 'l'), (54, dict(y=-6.0, z=.4, tilt=.20, neck=.30, hind=-.2, mo=-.3, side=.4, lg=(.5, .7)), 's'), (82, dict(S0, z=1.4), 's')], pose)
    # the other end: swings the tail forward under himself, its pincers snap
    b.keys('Sting', [(0, dict(S0, z=1.4), 's'), (18, dict(z=6.0, y=1.5, tilt=-.20, neck=.70, hind=-.55, cl=.6, lg=(.3, -.3)), 's'), (26, dict(z=7.0, y=1.8, tilt=-.35, neck=.90, hind=-.65, cl=1.1, lg=(.3, -.3)), 's'), (35, dict(z=4.0, y=-3.0, tilt=-1.0, neck=1.25, hind=1.15, cl=1.1, lg=(-.2, .4)), 'i'), (38, dict(z=3.8, y=-3.2, tilt=-1.02, neck=1.25, hind=1.25, cl=-.4, lg=(-.2, .4)), 'l'), (50, dict(z=4.4, y=-2.0, tilt=-.75, neck=1.0, hind=.9, cl=-.3), 's'), (78, dict(S0, z=1.4), 's')], pose)
    # sits down, wings laid back; Take_Off
    si = dict(z=-4.0, tilt=.10, neck=.42, hind=.40, wv=0., mo=.1, lg=(-.35, 0.)); b.keys('Land', [(0, dict(S0, z=1.4), 's'), (30, dict(z=-2.6, tilt=-.12, neck=.40, hind=.30, wv=1., lg=(-.30, .2)), 's'), (40, dict(si, wv=.7), 's'), (62, si, 's')], pose); b.keys('Take_Off', [(0, dict(S0, **si), 's'), (12, dict(si, wv=.9, z=-4.4), 's'), (34, dict(z=3.4, tilt=-.15, neck=.3, hind=-.2), 'o'), (54, dict(S0, z=1.4), 's')], pose)
    b.keys('Hit', [(0, dict(S0, z=1.4), 's'), (6, dict(z=2.6, y=4.0, tilt=-.45, roll=.35, neck=.9, side=.7, hind=.6, mo=1.1, lg=(.5, .6), wv=.5), 'o'), (15, dict(z=-.4, y=3.0, tilt=-.15, roll=-.25, neck=.4, side=.2, hind=.2, mo=.4, lg=(.2, .2)), 's'), (38, dict(S0, z=1.4), 's')], pose)
    de = dict(z=-9.0, y=2.0, roll=pi-.25, tilt=.1, neck=1.1, hind=1.1, mo=.4, cl=.4, wv=0., lg=(1.15, .1)); b.keys('Down', [(0, dict(S0, z=1.4), 's'), (10, dict(z=3.5, y=3.0, tilt=-.5, roll=.5, neck=1.0, hind=.6, mo=1.1, wv=.6, lg=(.3, .4)), 'o'), (34, dict(de, lg=(.5, .1), wv=.3), 'i'), (40, dict(de, z=-7.8, lg=(.3, .1), wv=.2), 'o'), (48, dict(de, lg=(.6, .1)), 'i'), (90, de, 's'), (110, de, 's')], pose, lambda f, q: dict(lg=(q['lg'][0]+.25*sin(f*.8)*step(36, 44, f)*(1-step(60, 86, f)), q['lg'][1])))
    b.ship(('Attack', 'Sting', 'Land', 'Take_Off', 'Down', 'Hit'), dict(ground_units_per_second=22.0, hit_at=39/60, sting_at=37/60))
MOTION['Pale_Wasp'] = wasp
