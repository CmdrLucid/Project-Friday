"""nigelwalk.py - Nigel's approved Walk for other adult figures (user 2026-12-22: fit adults walk like him, no new gait).
Same measures as recipes/pockets_walk.py (which keeps its own copy), as a class for every further figure:
  w = NigelWalk(glb, legs, soles, k)   legs = {'.L': (hip, knee, ankle), '.R': ...} in final units (his left side = +X, he looks along -Y),
                                       soles = {side: [points of the sole, seen from the ankle]}, k = units of the recipe (only for tolerances)
  w.CYCLE frames at 60 fps, w.rate = ground per cycle, w.moves[f], w.turned(m, bone) = turn of one of Nigel's bones from his Stand
  w.hips(f) -> matrix of the hips;  w.leg(n, f, hips) -> matrices Thigh, Shin, Foot;  w.arm(n, f) -> directions of upper arm and forearm (Nigel's free right arm, mirrored for the left)
Pure helpers for poses: align, joint, pivot, step."""
import json
import struct
from math import sqrt
import numpy as np
from mathutils import Vector as V, Matrix as M, Quaternion

T = M.Translation


def pivot(p, r): return T(p)@r@T(-V(p))


def step(a, b, x):
    t = min(1, max(0, (x-a)/(b-a)))
    return t*t*(3-2*t)


def align(a, b, p, q):
    """moves the bone a -> b to p -> q by the smallest turn"""
    return T(p)@(b-a).rotation_difference(q-p).to_matrix().to_4x4()@T(-a)


def joint(a, c, l1, l2, pole):
    """knee / elbow between a and c, bent towards pole"""
    d = c-a; n = d.length
    assert abs(l1-l2) < n < l1+l2, ('out of reach', n, l1, l2)
    d.normalize()
    pole = (pole-d*d.dot(pole)).normalized()
    s = (n*n+l1*l1-l2*l2)/(2*n)
    return a+d*s+pole*sqrt(l1*l1-s*s)


class Figure:
    """Poses of a GLB figure: world matrix of every bone at a time of a clip, in Blender axes (x, -z, y)."""
    AXES = M(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))

    def __init__(self, path):
        raw = path.read_bytes()
        n = struct.unpack('<I', raw[12:16])[0]
        self.j, self.bin = json.loads(raw[20:20+n]), raw[28+n:]
        self.nodes = self.j['nodes']
        self.up = {c: i for i, x in enumerate(self.nodes) for c in x.get('children', [])}
        self.names = {x.get('name'): i for i, x in enumerate(self.nodes)}

    def read(self, i):
        a = self.j['accessors'][i]; v = self.j['bufferViews'][a['bufferView']]
        kind = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']]
        w = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
        size = np.dtype(kind).itemsize*w; start = v.get('byteOffset', 0)+a.get('byteOffset', 0); jump = v.get('byteStride', size)
        d = np.frombuffer(self.bin, 'u1', count=jump*(a['count']-1)+size, offset=start)
        d = np.stack([d[q*jump:q*jump+size] for q in range(a['count'])]) if jump != size else d
        return d.reshape(-1).view(kind).reshape(-1, w)

    def clip(self, name):
        a = next(x for x in self.j['animations'] if x['name'] == name)
        return [(c['target']['node'], c['target']['path'], self.read(a['samplers'][c['sampler']]['input'])[:, 0], self.read(a['samplers'][c['sampler']]['output']))
                for c in a['channels'] if c['target']['path'] in ('translation', 'rotation')]

    def pose(self, clip, t):
        over = {}
        for node, path, times, values in clip:
            i = min(max(int(np.searchsorted(times, t, 'right'))-1, 0), len(times)-1); i2 = min(i+1, len(times)-1)
            w = 0 if i == i2 else min(1, max(0, (t-times[i])/(times[i2]-times[i])))
            p, q = values[i], values[i2]
            if path == 'rotation':
                over[node, path] = Quaternion((p[3], *p[:3])).slerp(Quaternion((q[3], *q[:3])), w)
            else:
                over[node, path] = V(p.tolist()).lerp(V(q.tolist()), w)
        done = {}

        def world(i):
            if i not in done:
                x = self.nodes[i]; q = x.get('rotation', (0, 0, 0, 1))
                m = M.LocRotScale(over.get((i, 'translation'), V(x.get('translation', (0, 0, 0)))), over.get((i, 'rotation'), Quaternion((q[3], *q[:3]))), V(x.get('scale', (1, 1, 1))))
                done[i] = world(self.up[i])@m if i in self.up else m
            return done[i]
        return {n: self.AXES@world(i) for n, i in self.names.items()}

    def sole(self, name):
        """vertices of one boot, in the space of its bone"""
        skin = self.j['skins'][0]; b = skin['joints'].index(self.names[name]); got = []
        inv = M([list(q) for q in self.read(skin['inverseBindMatrices'])[b].reshape(4, 4).T.tolist()])
        for x in self.nodes:
            if 'mesh' not in x or 'skin' not in x:
                continue
            for q in self.j['meshes'][x['mesh']]['primitives']:
                p, jn, w = [self.read(q['attributes'][c]) for c in ('POSITION', 'JOINTS_0', 'WEIGHTS_0')]
                if w.dtype != np.dtype('<f4'):
                    w = w/np.iinfo(w.dtype).max
                got += [inv@V(v.tolist()) for v in p[((jn == b)*w).sum(1) > .95]]
        return got


at = lambda m, b: m[b].to_translation()


class NigelWalk:
    def __init__(self, glb, legs, soles, k, stride=1.):
        """stride < 1: shorter steps (long skirts, small children)"""
        self.legs, self.soles, self.k, self.stride = legs, soles, k, stride
        sides = self.sides = {'.L': 1, '.R': -1}
        nigel = Figure(glb)
        walk, stand = nigel.clip('Walk'), nigel.clip('Stand')
        span = max(c[2][-1] for c in walk)
        n_ = self.CYCLE = round(span*60)
        still = self.still = nigel.pose(stand, 0)
        moves = self.moves = [nigel.pose(walk, span*f/n_) for f in range(n_)]
        own = {n: nigel.sole('Boot'+n) for n in sides}
        floor = min((still['Boot'+n]@q).z for n in sides for q in own[n])
        own = {n: [q for q in v if (still['Boot'+n]@q).z < floor+1.2] for n, v in own.items()}
        self.lift = {n: [min((m['Boot'+n]@q).z for q in own[n])-floor for m in moves] for n in sides}
        self.low = {n: min(v) for n, v in self.lift.items()}
        self.ratio = sum((q[1]-q[0]).length+(q[2]-q[1]).length for q in legs.values())/sum(
            (at(still, 'Shin'+n)-at(still, 'Thigh'+n)).length+(at(still, 'Boot'+n)-at(still, 'Shin'+n)).length for n in sides)
        self.mid = sum((at(still, 'Boot'+n) for n in sides), V())/2
        self.mymid = (legs['.L'][2]+legs['.R'][2])/2
        self.first = min(range(n_), key=lambda f: at(moves[f], 'Boot.L').y)           # the left foot is farthest in front
        self.hipmid = sum((at(still, 'Thigh'+n) for n in sides), V())/2
        steps = [(at(moves[(f+1) % n_], 'Boot'+n).y-at(moves[f], 'Boot'+n).y)*self.ratio for f in range(n_) for n in sides
                 if max(self.lift[n][f], self.lift[n][(f+1) % n_])-self.low[n] < .12]
        self.rate = float(np.median(steps))*n_*stride
        print('leg length to Nigel %.3f; planted feet %d samples, %.3f per frame' % (self.ratio, len(steps), self.rate/n_))
        self.slip = {n: self._slip(n) for n in sides}
        self.rise = 0.                                    # hips as high as the longest step allows
        while self._slack(self.rise+.01*k) > .06*k:
            self.rise += .01*k
        print('hips carried %.2f higher' % (self.rise/k))

    def turned(self, m, b, part=1.):
        q = (m[b]@self.still[b].inverted()).to_quaternion()
        return Quaternion().slerp(q, part).to_matrix().to_4x4()

    def foot(self, n, f):
        """ankle as Nigel's, on the figure's own sole"""
        m = self.moves[f % self.CYCLE]; b = 'Boot'+n; r = self.turned(m, b).to_3x3()
        return V((self.legs[n][2].x+(at(m, b)-at(self.still, b)).x*self.ratio, self.mymid.y+(at(m, b)-self.mid).y*self.ratio*self.stride,
                  -min((r@q).z for q in self.soles[n])+(self.lift[n][f % self.CYCLE]-self.low[n])*self.ratio*min(1, .25+.75*self.stride)))

    def _slip(self, n):
        """other shoes roll differently: shift each planted foot until its lowest point goes exactly with the ground"""
        C = self.CYCLE
        down = [self.lift[n][f]-self.low[n] < .11 for f in range(C)]
        begin = next(f for f in range(C) if down[f] and not down[f-1])
        count = next(q for q in range(C) if not down[(begin+q) % C])
        c = [0.]
        for q in range(count-1):
            f = begin+q
            t0, t1 = [self.turned(self.moves[g % C], 'Boot'+n).to_3x3() for g in (f, f+1)]
            a, b = self.foot(n, f), self.foot(n, f+1)
            low = min(self.soles[n], key=lambda v: (a+t0@v).z+(b+t1@v).z)
            c.append(c[-1]+self.rate/C-((b+t1@low).y-(a+t0@low).y))
        middle = c[count//2]
        c = [x-middle for x in c]
        full = [0.]*C
        for q in range(C):
            full[(begin+q) % C] = c[q] if q < count else c[-1]+(c[0]-c[-1])*step(0, 1, (q-count+1)/(C-count+1))
        print('foot', n, 'planted %d of %d frames, shifted %.2f..%.2f' % (count, C, min(full)/self.k, max(full)/self.k))
        return full

    def hips(self, f, up=None):
        m = self.moves[f % self.CYCLE]
        way = (sum((at(m, 'Thigh'+n) for n in self.sides), V())/2-self.hipmid)*self.ratio+V((0, 0, self.rise if up is None else up))
        return T(way)@pivot((self.legs['.L'][0]+self.legs['.R'][0])/2, self.turned(m, 'Hips'))

    def _slack(self, up):
        return min((K-H).length+(A-K).length-(self.foot(n, f)+V((0, self.slip[n][f], 0))-self.hips(f, up)@H).length
                   for f in range(self.CYCLE) for n, (H, K, A) in self.legs.items())

    def leg(self, n, f, hips):
        H, K, A = self.legs[n]; m = self.moves[f % self.CYCLE]
        pos = self.foot(n, f)+V((0, self.slip[n][f % self.CYCLE], 0)); hip = hips@H
        far = (K-H).length+(A-K).length-.03*self.k
        if (pos-hip).length > far:                        # never a stretched leg: the hip gives way instead
            print('frame', f, n, 'short by %.2f' % (((pos-hip).length-far)/self.k))
            hip = pos+(hip-pos).normalized()*far
        kn = at(m, 'Shin'+n)-(at(m, 'Thigh'+n)+at(m, 'Boot'+n))/2            # the knee points where Nigel's points
        knee = joint(hip, pos, (K-H).length, (A-K).length, kn+V((0, -.4, 0)))
        return {'Thigh'+n: align(H, K, hip, knee), 'Shin'+n: align(K, A, knee, pos), 'Foot'+n: T(pos)@self.turned(m, 'Boot'+n)@T(-A)}

    def arm(self, n, f, clear=0.):
        """directions of upper arm and forearm; clear = how much farther out the elbow goes"""
        s = self.sides[n]
        o = self.moves[(f+(self.CYCLE//2 if s > 0 else 0)) % self.CYCLE]
        u = at(o, 'Forearm.R')-at(o, 'Upper arm.R'); v = at(o, 'Hand.R')-at(o, 'Forearm.R')
        if s > 0:
            u.x, v.x = -u.x, -v.x
        return [(q.normalized()+V((s*clear, 0, 0))).normalized() for q in (u, v)]
