"""kit.py - shared parts of the figures built after the official drawings the user gave on 2027-01-01 (local only, never in git): cloth with a thickness, folds and a torn hem, open hands, heads and bodies taken over from
finished game models, pictures beside the drawing.  Final units: Nigel 32 high, he looks along -Y, +X = HIS left.  Nothing here moves: one standing model per figure, in the pose of the drawing; the joints are numbers at the top of
each recipe, so a rig can build the same figure with hanging arms later.
Call of a recipe: blender -b --factory-startup -P recipes/drawn/X.py -- [--preview] ; writes ASSETS/drawn/<Name>.glb (+ .blend) and the pictures to ASSETS/drawn/frames."""
import os
import random
import sys
from math import sin, cos, pi, tau, sqrt, exp, radians, atan2, floor
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[1]/'lib')]
import bpy
import numpy as np
from mathutils import Vector as V, Matrix as M, noise
from mathutils.bvhtree import BVHTree
import figurekit as fk
from figurekit import sculpt, body, line, egg, patch, limb, Skin, spike, ring, turned, eye, X, Y, Z, sides
import old_man
from rigkit import thin
from joints import check_arm

base = Path(os.environ.get('LANDSTALKER_REMAKE_ASSETS', Path.home()/'.landstalker_remake/assets'))
MODELS = HERE.parents[1]/'models/game/near'
OUT = base/'drawn'
taken = []                                                 # objects taken over from game models
step = lambda a, b, x: (lambda t: t*t*(3-2*t))(min(1, max(0, (x-a)/(b-a)))) if a != b else float(x >= b)
mir = lambda p, s: V((s*p[0], p[1], p[2]))


def blend(a, b, k): return bytes(round(x+(y-x)*k) for x, y in zip(bytes.fromhex(a), bytes.fromhex(b))).hex()


def start():
    bpy.ops.wm.read_factory_settings(use_empty=True); sculpt.start(); taken.clear(); fk.EYES.clear()
    sculpt.mesh.no_shade = ('Face', 'Lids')


def group(n): sculpt.group = n
def count(): return len(sculpt.mesh.coords), len(sculpt.mesh.faces)


def move(first, m):
    """everything built since point `first` turned / scaled by the matrix m"""
    co = sculpt.mesh.coords
    for i in range(first, len(co)): co[i] = m@V(co[i])


def solid(first=(0, 0)):
    """BVH of what was built since `first` (see count)"""
    a, b = first; return BVHTree.FromPolygons([V(q) for q in sculpt.mesh.coords[a:]], [[i-a for i in f] for f in sculpt.mesh.faces[b:]])


def solid_of(obs):
    co, f = [], []
    for o in obs:
        n = len(co); co += [o.matrix_world@v.co for v in o.data.vertices]; f += [[n+i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(co, f)


def outside(tree, o, d, far=40, lift=0.):
    """skin seen from outside in direction d from o"""
    d = V(d).normalized(); h = tree.ray_cast(V(o)+d*far, -d, far)[0]; return None if h is None else h+d*lift


# ---- surfaces -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def furrows(seed, n, u=(0, 1), deep=.16, wide=.05, slant=.10, reach=(.7, 1.6), t=(0, tau)):
    """folds of cloth: a sharp furrow with one full ridge beside it, aslant, fading out at both ends -> function (u, t) = displacement"""
    r = random.Random(seed); F = [(r.uniform(*u), r.uniform(*t), r.choice((-1, 1))*slant*r.uniform(.4, 1.5), r.uniform(*reach), deep*r.uniform(.6, 1.2), wide*r.uniform(.7, 1.4)) for _ in range(n)]
    def f(a, b):
        o = 0.
        for u0, t0, sl, L, d, w in F:
            q = (b-t0+pi) % tau-pi
            if abs(q) >= L: continue
            x = (a-u0-sl*q)/w
            if abs(x) < 3.2: o += d*cos(pi*q/L/2)**2*(-exp(-(x*1.5)**2)+.85*exp(-((x-1.15)*1.15)**2))
        return o
    return f


def frames(P, ref):
    """frame without twist along the points"""
    m = len(P); T = [(P[min(i+1, m-1)]-P[max(i-1, 0)]).normalized() for i in range(m)]; u = V(ref)-T[0]*V(ref).dot(T[0])
    if u.length < 1e-3: u = fk.across(T[0])
    u.normalize(); out = []
    for i in range(m):
        if i: u = T[i-1].rotation_difference(T[i])@u
        u = (u-T[i]*u.dot(T[i])).normalized(); out.append((T[i], u, T[i].cross(u)))
    return out


class Tube:
    """sleeve, trouser leg, trunk: pts = (x, y, z, r[, r2]) through a spline, closed at both ends; r along ref, r2 across; folds(u, t) adds to the radius.  t = 0 on the side of ref.  .at(u, t, d) = point on it"""
    def __init__(self, c, pts, ref=X, n=44, k=6, folds=None, tone=None, draw=True, open_=(False, False), gain=1.):
        q = [tuple(p)+((p[3],) if len(p) == 4 else ()) for p in pts]; A = [V(a) for a in sculpt.spline([p[:3] for p in q], k)]; R = [V(a) for a in sculpt.spline([(p[3], p[4], 0) for p in q], k)]
        self.P, self.R, self.F, self.folds = A, R, frames(A, ref), folds or (lambda u, t: 0); m = len(A)
        if not draw: return
        rows = []
        if not open_[0]: rows.append([sculpt.vertex(A[0]-self.F[0][0]*min(R[0].x, R[0].y)*.25, c, .8*gain)])
        for i in range(m):
            u = i/(m-1); rows.append([sculpt.vertex(self.at(u, tau*j/n), c, gain*((tone(u, tau*j/n) if tone else 1)*(1+.55*self.folds(u, tau*j/n)))) for j in range(n)])
        if not open_[1]: rows.append([sculpt.vertex(A[-1]+self.F[-1][0]*min(R[-1].x, R[-1].y)*.25, c, .8*gain)])
        sculpt.mesh.surface(rows)
    def at(self, u, t, d=0.):
        x = max(0, min(1, u))*(len(self.P)-1); i = min(int(x), len(self.P)-2); k = x-i; p, r = self.P[i].lerp(self.P[i+1], k), self.R[i].lerp(self.R[i+1], k); (T, a, b), (_, a2, b2) = self.F[i], self.F[i+1]
        a, b = a.lerp(a2, k), b.lerp(b2, k); e = self.folds(u, t)+d; return p+a*cos(t)*(r.x+e)+b*sin(t)*(r.y+e)
    def axis(self, u): i = round(max(0, min(1, u))*(len(self.P)-1)); return self.P[i], self.F[i][0]


def sheet(c, f, nu, nv, th=.22, lining=None, loop=False, tone=None, dark=.6, out=None):
    """cloth with a thickness: f(u, v), u 0 .. 1 downwards, v across (loop = closed round); its inner side lies th behind it (u down, v towards his left in front = outwards; else give th < 0); lining = colour of the inner side; out = a point inside the body: the cloth looks away from it whatever way u and v run"""
    G = [[V(f(i/nu, j/nv)) for j in range(nv+(0 if loop else 1))] for i in range(nu+1)]; w = len(G[0]); at = lambda i, j: G[i][j % w] if loop else G[i][min(max(j, 0), w-1)]
    N = [[(G[min(i+1, nu)][j]-G[max(i-1, 0)][j]).cross(at(i, j+1)-at(i, j-1)) for j in range(w)] for i in range(nu+1)]
    N = [[q.normalized() if q.length > 1e-9 else V((0, 0, 0)) for q in r] for r in N]
    for _ in range(5): N = [[(N[i][j]*2+N[max(i-1, 0)][j]+N[min(i+1, nu)][j]+N[i][(j-1) % w if loop else max(j-1, 0)]+N[i][(j+1) % w if loop else min(j+1, w-1)]).normalized() for j in range(w)] for i in range(nu+1)]          # calm: the inner side must not come through a fold
    if out is not None and sum(N[i][j].normalized().dot((G[i][j]-V(out)).normalized()) for i in range(1, nu) for j in range(w) if N[i][j].length > 1e-9) < 0: th = -th
    g = lambda i, j: tone(i/nu, j/nv) if tone else 1
    O = [[sculpt.vertex(p, c, g(i, j)) for j, p in enumerate(r)] for i, r in enumerate(G)]; I = [[sculpt.vertex(p-N[i][j].normalized()*th, lining or c, dark*g(i, j)) for j, p in enumerate(r)] for i, r in enumerate(G)]
    F = sculpt.mesh.faces
    for i in range(nu):
        for j in range(w if loop else w-1): k = (j+1) % w; F.append((O[i][j], O[i+1][j], O[i+1][k], O[i][k])); F.append((I[i][k], I[i+1][k], I[i+1][j], I[i][j]))
    for i in (0, nu):
        for j in range(w if loop else w-1): k = (j+1) % w; q = (O[i][j], O[i][k], I[i][k], I[i][j]); F.append(q if i == 0 else q[::-1])
    if not loop:
        for j in (0, w-1):
            for i in range(nu): q = (O[i][j], I[i][j], I[i+1][j], O[i+1][j]); F.append(q if j == 0 else q[::-1])
    return G


def torn(seed, gap=(.05, .11), deep=1., n=400):
    """ragged hem: function v (0 .. 1) -> how much is torn away there (0 .. deep), uneven points, closes round"""
    r = random.Random(seed); cut = [0.]
    while cut[-1] < 1-gap[1]: cut.append(cut[-1]+r.uniform(*gap))
    cut[-1] = 1.; tip = [deep*r.uniform(.25, 1) for _ in cut]; lean = [r.uniform(.3, .7) for _ in cut]
    def f(v):
        v = v % 1 if v != 1 else 1; i = min(max(j for j, q in enumerate(cut) if q <= v), len(cut)-2); u = (v-cut[i])/(cut[i+1]-cut[i]); q = u/lean[i] if u < lean[i] else (1-u)/(1-lean[i]); return tip[i]*(1-q**1.1)
    return f


def strap(c, P, N, w, h, close=False, gain=1.):
    """flat band with round edges through the points P (N = outwards), as in zak.py"""
    rows = []; m = len(P); P = [V(p) for p in P]
    for i, (p, n) in enumerate(zip(P, N)):
        d = (P[(i+1) % m]-P[i-1]) if close else (P[min(i+1, m-1)]-P[max(i-1, 0)]); n = V(n).normalized(); u = d.cross(n).normalized(); n = u.cross(d).normalized(); w_ = w(i/(m-1)) if callable(w) else w
        rows.append([sculpt.vertex(p+u*w_*a+n*h*b, c, gain*g) for a, b, g in ((-1, -.4, .7), (-1, .45, .86), (-.82, .95, .95), (0, 1.05, 1), (.82, .95, .95), (1, .45, .86), (1, -.4, .7))])
    sculpt.mesh.surface(rows+(rows[:1] if close else []))
    if not close:
        for r_ in (rows[0], rows[-1]): sculpt.mesh.faces.append(tuple(r_))


def lock(points, r, tint, flat=.55, axis=Y, n=10, k=4, start=.3, gain=1.):
    """a strand: pointed at its end, thick in the middle; r = half its width ALONG `axis` (= across the strand, lying on the head), flat = thickness to width"""
    P = [V(p) for p in points]; m = len(P); pts = []
    for i, p in enumerate(P):
        u = i/(m-1); w = r*min(1, start+(1-start)*(u/.16)) if u < .16 else r*max(.10, 1-max(0, (u-.5)/.5)**1.5); pts.append((*p, w, w*flat) if 0 < i < m-1 else (*p, 0))
    line(tint, pts, axis, n, k)


def spot(tree, tint, o, d, r, seed=0, lift=.03, n=22, gain=1., up=Z, tall=1.):
    """blotch that lies IN the surface: ragged patch thrown onto the tree from outside along -d"""
    d = V(d).normalized(); u = V(up)-d*V(up).dot(d); u.normalize(); v = d.cross(u); R = random.Random(seed); w = [R.uniform(.72, 1.15) for _ in range(9)]; G = []
    rad = lambda t: r*np.interp((t/tau*9) % 9, range(10), w+w[:1])
    for q in (0., .35, .7, 1.):
        row = []
        for j in range(n):
            t = tau*j/n; p = V(o)+(u*sin(t)*tall+v*cos(t))*rad(t)*max(q, .01); h = tree.ray_cast(p+d*20, -d)[0]; row.append(sculpt.vertex((h if h else p)+d*(lift if q < 1 else -.02), tint, gain))
        G.append(row)
    sculpt.mesh.surface(G)


# ---- hands ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def hand(w, f, palm, s, tint, size=1., curl=(.35, .45, .5, .55), bend=(1, 1.1, .8), thumb=(.55, .35), spread=.10, nail=None, claw=None, name=None, wrist=.95, cell=.11, tris=2200, long_=1., flat=.62, lean=0.):
    """open or half closed hand; w = wrist, f = direction of the fingers, palm = where the palm looks, s = +1 his left; curl per finger (index first, radians in the first joint), bend = what the three joints take of it,
    thumb = (away from the hand, towards the palm).  size 1 = a grown man's hand, 4.6 long.  Returns {'grip': middle of the hollow hand, 'tips': [..]}"""
    f = V(f).normalized(); p = V(palm); p = (p-f*p.dot(f)).normalized(); a = f.cross(p)*(-s)                         # a = towards the thumb (left hand, palm in, fingers down: forward)
    sculpt.group = name or 'Hand'+('.L' if s > 0 else '.R'); q = size; tips = []
    at = lambda x, y, z=0.: w+(f*x+a*y+p*z)*q
    with Skin(cell*q**.5, 4, tris):
        line(tint, [(*at(-.9, 0), 0), (*at(-.7, 0), wrist*q, wrist*q*.9), (*at(0, 0), wrist*q*1.02, wrist*q*.84), (*at(.9, .05), 1.22*q, .80*q), (*at(1.75, .05), 1.34*q, .70*q), (*at(2.15, 0), 1.22*q, .56*q), (*at(2.4, 0), 0)], a, 20, 4)
        limb(tint, [(*at(.25, .55, .2), .62*q), (*at(.95, .95, .3), .66*q)], 14, 3, p)
        b = at(.85, .95, .22); t0 = (f*cos(thumb[0])+a*sin(thumb[0])+p*thumb[1]).normalized(); t1 = (t0+f*.35+p*thumb[1]*.7-a*.15).normalized(); m1 = b+t0*1.05*q*long_; m2 = m1+t1*.85*q*long_
        limb(tint, [(*b, .52*q), (*m1, .42*q), (*(m1+t1*.35*q), .41*q), (*m2, .32*q)], 14, 3, p); tips.append((m2, t1, p))
        for i in range(4):
            y = .93-.62*i; sp = spread*(1.5-i); L = (1.0, 1.10, 1.02, .82)[i]*q*long_; r = (.38, .39, .37, .33)[i]*q; c0 = at(2.0-.07*(i-1)**2, y); limb(tint, [(*at(1.2, y*.9), r*1.05), (*c0, r*1.10)], 12, 2, a); d = (f*cos(sp)+a*sin(sp)).normalized(); ang = lean; o = [(*c0, r*1.10)]
            for k_, (len_, b_) in enumerate(zip((1.02, .72, .55), bend)):
                ang += curl[i]*b_; e = d*cos(ang)+p*sin(ang); c1 = c0+e*len_*L; o += [(*c0.lerp(c1, .5), r*(.98-.08*k_)), (*c1, r*(1.0-.10*k_))]; c0 = c1
            limb(tint, o, 12, 3, a); tips.append((c0, e, (p*cos(ang)-d*sin(ang)).normalized()))
    for t, d, pp in tips:
        if claw: spike(claw, t+d*.05*q, d-pp*.10, .30*q, 1.15*q, 9, bend=pp*.25*q)
        elif nail: n_ = -pp; egg(nail, t-d*.02*q+n_*.27*q, (.21*q, .07*q, .24*q), M((n_.cross(d), n_, d)).transposed().to_euler(), 10, 6)
    return dict(grip=at(2.5, 0, .9), tips=[t[0] for t in tips], a=a, f=f, p=p)


def ramps(me):
    """materials that take their colour from the points (front locks of Kayla and the Duke): the exporter writes them white, so the colours go into a small picture, dark to light"""
    a = me.color_attributes[0] if me.color_attributes else None
    for k, m in enumerate(me.materials):
        vc = [n for n in m.node_tree.nodes if n.type == 'VERTEX_COLOR'] if m and m.node_tree and not any(n.type == 'TEX_IMAGE' for n in m.node_tree.nodes) else []
        if not vc or a is None: continue
        L = [i for p in me.polygons if p.material_index == k for i in p.loop_indices]; c = np.array([a.data[i].color[:3] for i in L])
        if not len(c): continue
        y = c@np.array([.3, .6, .1]); lo, hi = y.min(), y.max()+1e-6; q = (y-lo)/(hi-lo); b = np.clip((q*32).astype(int), 0, 31); known = [n for n in range(32) if (b == n).any()]; T = np.array([[np.interp(n, known, [c[b == g][:, x].mean() for g in known]) for x in range(3)] for n in range(32)])
        im = bpy.data.images.new(m.name+' ramp', 64, 4, alpha=False); px = np.ones((4, 64, 4), 'f'); px[:, :, :3] = np.repeat(T, 2, 0)[None]**(1/2.2); im.pixels.foreach_set(px.ravel()); im.pack()
        uv = (me.uv_layers[0] if me.uv_layers else me.uv_layers.new()).data
        for i, x in zip(L, q): uv[i].uv = (.02+.96*x, .5)
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; s = m.node_tree.nodes['Principled BSDF'].inputs['Base Color']
        for l in list(s.links): m.node_tree.links.remove(l)
        m.node_tree.links.new(t.outputs['Color'], s); [m.node_tree.nodes.remove(n) for n in vc]


# ---- taken over from a game model -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
APART = []                                                 # (points, faces) of pieces that `apart` picked out of the last borrowed model


def borrow(path, keep, name='Borrowed', pose=None, keys={}, clip='Stand', frame=0, apart=None):
    """parts of a finished game model, standing as in its clip: keep(part) with part = dict(ob, n faces, bone, bones, lo, hi, col = mean colour 0 .. 255, mat); pose(rig, turn) may turn bones before (turn(bone, matrix3))"""
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(path)); new = [o for o in bpy.data.objects if o not in old]; rig = next(o for o in new if o.type == 'ARMATURE')
    rig.animation_data_create(); rig.animation_data.action = next(a for a in bpy.data.actions if a.name.startswith(clip)); bpy.context.scene.frame_set(frame)
    if pose:
        for b in rig.pose.bones: m = b.matrix.copy(); b['m'] = [x for r in m for x in r]
        rig.animation_data.action = None; bpy.context.view_layer.update()
        for b in sorted(rig.pose.bones, key=lambda b: len(b.parent_recursive)): q = b['m']; b.matrix = M([q[i*4:i*4+4] for i in range(4)]); bpy.context.view_layer.update()
        W = rig.matrix_world
        def turn(bone, r):                                 # r = rotation (world) about the joint
            b = rig.pose.bones[bone]; m = W@b.matrix; o = m.translation.copy(); b.matrix = W.inverted()@(M.Translation(o)@M(r).to_4x4()@M.Translation(-o)@m); bpy.context.view_layer.update()
        turn.at = lambda bone: (W@rig.pose.bones[bone].matrix).translation.copy(); pose(rig, turn)
    out = []
    for o in [o for o in new if o.type == 'MESH' and not o.name.startswith('Icosphere')]:
        if o.data.shape_keys:
            if o.data.shape_keys.animation_data: o.data.shape_keys.animation_data_clear()
            for k in o.data.shape_keys.key_blocks[1:]: k.value = keys.get(k.name, 0)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for o in [o for o in new if o.type == 'MESH' and not o.name.startswith('Icosphere')]:
        g = {x.index: x.name for x in o.vertex_groups}; ev = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(ev, depsgraph=dg); me.transform(o.matrix_world); n = len(me.vertices); par = list(range(n)); seen = {}
        def find(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        for i, v in enumerate(o.data.vertices): k = tuple(round(x, 4) for x in v.co); par[find(i)] = find(seen.setdefault(k, i))
        for e in me.edges: par[find(e.vertices[0])] = find(e.vertices[1])
        pix = {}
        for m in me.materials:
            for q in m.node_tree.nodes if m and m.node_tree else []:
                if q.type == 'TEX_IMAGE' and m.name not in pix: a = np.empty(q.image.size[0]*q.image.size[1]*4, 'f'); q.image.pixels.foreach_get(a); pix[m.name] = a.reshape(q.image.size[1], q.image.size[0], 4)
        uv = me.uv_layers[0].data; C = {}
        for p in me.polygons:
            c = C.setdefault(find(p.vertices[0]), dict(f=[], v=set(), col=[], mat=me.materials[p.material_index].name)); c['f'].append(p.index); c['v'].update(p.vertices); a = pix.get(c['mat'])
            if a is not None and len(c['col']) < 80: u = uv[p.loop_start].uv; c['col'].append(a[min(a.shape[0]-1, int(u.y % 1*a.shape[0])), min(a.shape[1]-1, int(u.x % 1*a.shape[1])), :3])
        drop = []
        for c in C.values():
            co = [me.vertices[i].co for i in c['v']]; b = {}
            for i in c['v']: w = max(o.data.vertices[i].groups, key=lambda q: q.weight); b[g[w.group]] = b.get(g[w.group], 0)+1
            part = dict(ob=o.name.split('.')[0], n=len(c['f']), bones=b, bone=max(b, key=b.get), lo=V([min(p[a] for p in co) for a in range(3)]), hi=V([max(p[a] for p in co) for a in range(3)]), col=np.mean(c['col'], 0)*255 if c['col'] else np.zeros(3), mat=c['mat'])
            if apart and apart(part): ids = sorted(c['v']); at_ = {i: k for k, i in enumerate(ids)}; APART.append(([me.vertices[i].co.copy() for i in ids], [[at_[i] for i in me.polygons[f].vertices] for f in c['f']])); drop += c['f']; continue
            if not keep(part): drop += c['f']
        import bmesh
        bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in drop], context='FACES'); bm.to_mesh(me); bm.free()
        if not len(me.polygons): continue
        ramps(me)
        ob = bpy.data.objects.new(name if not out else name+' '+o.name, me); bpy.context.collection.objects.link(ob); ob.vertex_groups.clear(); out.append(ob)
    for o in new: bpy.data.objects.remove(o)
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    taken.extend(out); return out


def melt_nose(obs, wide=.16, fine=.085, grow=.55, rest=False):
    """the nose of the older heads is a piece of its own set on the face (user 2027-01-01 on Kayla: 'aufgepappt'): here the skin itself is refined and drawn out to it, root, wings and tip flow into cheeks and brow.  APART = the old nose"""
    import bmesh
    co, fa = APART[-1]; nose = BVHTree.FromPolygons(co, fa); lo, hi = V([min(q[k] for q in co) for k in range(3)]), V([max(q[k] for q in co) for k in range(3)]); mid = (lo+hi)/2; best = None
    for o in obs:                                          # the face = the piece that lies behind the nose
        h = (BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]) if rest else solid_of([o])).ray_cast(V((mid.x, lo.y-5, mid.z)), Y)          # rest = live pieces in the space of their own mesh
        if h[0] and (best is None or h[0].y < best[1]): best = (o, h[0].y, h[2])
    o, _, face = best; bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); near_ = {}; [near_.setdefault(tuple(round(x, 4) for x in v.co), []).append(v) for v in bm.verts]; own = set(bm.faces[face].verts); go = list(own)
    while go:                                              # only the skin itself is welded: the shut mouth and the teeth behind it have no height at rest, welded with the rest they were gone (2027-01-02)
        v = go.pop()
        for w in near_[tuple(round(x, 4) for x in v.co)]+[e.other_vert(v) for e in v.link_edges]:
            if w not in own: own.add(w); go.append(w)
    bmesh.ops.remove_doubles(bm, verts=list(own), dist=2e-5); bm.faces.ensure_lookup_table(); h = BVHTree.FromBMesh(bm).ray_cast(V((mid.x, lo.y-5, mid.z)), Y); todo, skin = [bm.faces[h[2]]], {bm.faces[h[2]]}
    while todo:
        for e in todo.pop().edges:
            for g in e.link_faces:
                if g not in skin: skin.add(g); todo.append(g)
    inside = lambda q, m=0.: lo.x-grow-m < q.x < hi.x+grow+m and lo.z-grow*.5-m < q.z < hi.z+grow+m and q.y < mid.y+1.6
    for _ in range(7):
        E = [e for e in {e for f in skin if f.is_valid for e in f.edges} if e.calc_length() > fine*(1 if inside((e.verts[0].co+e.verts[1].co)/2) else 99) and inside((e.verts[0].co+e.verts[1].co)/2)]
        if not E: break
        seed = next(f for f in skin if f.is_valid); bmesh.ops.subdivide_edges(bm, edges=E, cuts=1, use_grid_fill=False); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); seed = seed if seed.is_valid else None; skin = {seed} if seed else set(); todo = [seed] if seed else []
        while todo:
            for e in todo.pop().edges:
                for g in e.link_faces:
                    if g not in skin: skin.add(g); todo.append(g)
    W = {v for f in skin for v in f.verts if inside(v.co)}; first_ = {v: v.co.copy() for v in W}; uv = bm.loops.layers.uv.active; rim = [l[uv].uv.copy() for f in skin for l in f.loops if uv and inside(l.vert.co, .5) and not inside(l.vert.co, -.1)]; was = {}
    for v in W:
        h = nose.ray_cast(V((v.co.x, lo.y-5, v.co.z)), Y)[0]; a = v.co.y
        if h: b = h.y; was[v] = a; v.co.y = -wide*np.log(np.exp(-(a-mid.y)/wide)+np.exp(-(b-mid.y)/wide))+mid.y
    for r in range(10):                                    # soften the join, keep the ridge
        new = {}
        for v in W:
            d = min((v.co.x-lo.x+grow), (hi.x+grow-v.co.x), (hi.z+grow-v.co.z), (v.co.z-lo.z+grow*.5)); m = sum((e.other_vert(v).co for e in v.link_edges), V())/len(v.link_edges); new[v] = v.co.lerp(m, .45*min(1, max(0, d/.25)))
        for v, c in new.items(): v.co = c
    if uv and rim:                                         # the shade painted round the old nose goes
        m = V((float(np.median([q.x for q in rim])), float(np.median([q.y for q in rim]))))
        for f in skin:
            for l in f.loops:
                if inside(l.vert.co): q = l[uv].uv; d = min((l.vert.co.x-lo.x+grow), (hi.x+grow-l.vert.co.x), (hi.z+grow-l.vert.co.z), (l.vert.co.z-lo.z+grow*.5)); k = min(1, max(0, d/.4)); q.y += (m.y-q.y)*k*.9
    for L in bm.verts.layers.shape.values():               # the face keys go along
        for v in W: v[L] = V(v[L])+(v.co-first_[v]) if L.name != 'Basis' else v.co.copy()
    bm.to_mesh(o.data); bm.free()
    for n in ('custom_normal',):
        if n in o.data.attributes: o.data.attributes.remove(o.data.attributes[n])
    for p in o.data.polygons: p.use_smooth = True
    o.data.update(); print('nose melted into', o.name, len(W), 'points', flush=True)


DYES = []                                                 # (tint, stops, f): see dye


def dye(tint, stops, f): DYES.append((tint, stops, f))


def run_dyes(man):
    """one skin that runs softly through several colours (as `dye` in zak.py): the field of `tint` in the painted table becomes a small map, across = stops [(0 .. 1, colour)], up = light; f(p, n, group) = place of a point on it"""
    im = next(q.image for q in man.data.materials[0].node_tree.nodes if q.type == 'TEX_IMAGE'); W, H_ = im.size; px = np.empty(W*H_*4, dtype='f'); im.pixels.foreach_get(px); px = px.reshape(H_, W, 4); names = {g.index: g.name for g in man.vertex_groups}; rows = H_//64; uv = man.data.uv_layers[0].data
    for tint, stops, f in DYES:
        want = np.array([int(tint[i:i+2], 16)/255 for i in (0, 2, 4)]); cx, cy = min(((x, y) for y in range(rows) for x in range(W//64)), key=lambda c: abs(px[c[1]*64+56:c[1]*64+62, c[0]*64+8:c[0]*64+56, :3].mean((0, 1))-want).sum()); lin = np.array([[(int(c[i:i+2], 16)/255)**2.2 for i in (0, 2, 4)] for _, c in stops]); memo = {}
        for l in man.data.loops:
            u = uv[l.index].uv
            if cx <= u.x*(W//64) < cx+1 and cy <= u.y*rows < cy+1:
                i = l.vertex_index
                if i not in memo: v = man.data.vertices[i]; memo[i] = min(1, max(0, f(v.co, v.normal, names[v.groups[0].group])))
                uv[l.index].uv = ((cx+.06+.88*memo[i])/(W//64), u.y)
        for row in range(64):
            g = min(1, max(0, (row-5)/53))
            for col in range(64): t = min(1, max(0, (col/63-.06)/.88)); c = np.array([np.interp(t, [q for q, _ in stops], lin[:, i]) for i in range(3)]); px[cy*64+row, cx*64+col, :3] = (c*(.36+.64*g))**(1/2.2)
    im.pixels.foreach_set(px.ravel()); im.pack(); DYES.clear()


def cone(c, p, d, r, L, n=4, turn=0.):
    """plain hair or thorn: n sides, few triangles"""
    d = V(d).normalized(); u = fk.across(d); v = d.cross(u); a = [sculpt.vertex(V(p)+(u*cos(turn+tau*j/n)+v*sin(turn+tau*j/n))*r, c, .8) for j in range(n)]; t = sculpt.vertex(V(p)+d*L, c, 1)
    for j in range(n): sculpt.mesh.faces.append((a[j], a[(j+1) % n], t))


# ---- finish --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def prepare(name, shares={}, metal=None, height=None, top=None, ground=True, want=46000, glass=None):
    """one file: what was built (+ what was taken over); height = scale so that `top` (or the highest point) stands there; shares = {group: part of the triangles kept}"""
    fk.count(); man = old_man.finish(name, 1); obs = [man]+taken
    if ground: low = min(v.co.z for o in obs for v in o.data.vertices)
    else: low = 0
    k = height/((top or max(v.co.z for o in obs for v in o.data.vertices))-low) if height else 1.
    for o in obs: o.data.transform(M.Scale(k, 4)@M.Translation((0, 0, -low))); o.data.update()
    have = {g.name for g in man.vertex_groups}; S = {}
    for g in have:
        for q, x in shares.items():
            if g.startswith(q): S[g] = x
    have_ = {}
    for p in man.data.polygons: g = man.vertex_groups[man.data.vertices[p.vertices[0]].groups[0].group].name; have_[g] = have_.get(g, 0)+len(p.vertices)-2
    rest = sum(len(p.vertices)-2 for o in taken for p in o.data.polygons); big = {g: n*S.get(g, 1) for g, n in have_.items() if n > 900 and not g.startswith(('Face', 'Eye', 'Lid', 'Head'))}; small = sum(n*S.get(g, 1) for g, n in have_.items() if g not in big); q = (want-rest-small)/max(1, sum(big.values()))
    if q < 1:                                              # down to about `want` triangles, faces and small parts stay
        for g in big: S[g] = S.get(g, 1)*max(.16, q)
    if S: thin(man, S)
    fk.fill_palette(man)
    if DYES: run_dyes(man)
    if metal: fk.shiny(man, metal)
    for g, (a, rough) in (glass or {}).items():            # see-through parts: {group: (alpha, roughness)}
        n = len(man.data.materials); fk.shiny(man, {g: (.0, rough)})
        for m in list(man.data.materials)[n:]: m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = a; m.surface_render_method = 'BLENDED'
    PLACE.clear(); PLACE.update(k=k, low=low)               # joints of a recipe go the same way: V((x, y, z-low))*k
    OUT.mkdir(parents=True, exist_ok=True); tris = sum(len(p.vertices)-2 for o in obs for p in o.data.polygons); z = [v.co.z for o in obs for v in o.data.vertices]; print('%s: %d triangles, z %.2f .. %.2f, scale %.3f' % (name, tris, min(z), max(z), k), flush=True)
    return man, obs


PLACE = {}
RIG = '--rig' in sys.argv                                   # the recipe builds the figure for its skeleton (arms hanging ..) and hands it to MOTION[name] of motion.py / beasts.py
MOTION, JT = {}, {}
GAME = base/'Heart of Diamond'


def finish(name, **q):
    man, obs = prepare(name, **q)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(name+'.blend')), compress=True)
    for ob in bpy.data.objects: ob.select_set(ob in obs)
    bpy.context.view_layer.objects.active = man; file = OUT/(name+'.glb')
    bpy.ops.export_scene.gltf(filepath=str(file), export_format='GLB', use_selection=True, export_animations=False, export_vertex_color='NONE', export_image_format='AUTO')
    import palette_uv; palette_uv.fix(file); print(file, file.stat().st_size, 'bytes', flush=True); return file


def pictures(file, shots, size=(560, 760), samples=8):
    """shots = (name, azimuth, elevation, width, focus[, (w, h)]) of the finished file, studio light as in old_man.preview"""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=str(file)); sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.render.use_persistent_data = True
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.world = bpy.data.worlds.new('Studio'); sc.world.color = (.62, .58, .55); bpy.ops.mesh.primitive_plane_add(size=1700, location=(0, 0, -.013)); m = bpy.data.materials.new('Floor')
    m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (.51, .449, .392, 1); bpy.context.object.data.materials.append(m)
    for p, w, r, c in [((-32, -45, 60), 39600, 37, (1, .88, .76)), ((39, -28, 36), 23300, 31, (.76, .87, 1)), ((14, 26, 54), 49700, 24, (1, .90, .74))]:
        bpy.ops.object.light_add(type='AREA', location=p); l = bpy.context.object; l.data.energy = w; l.data.size = r; l.data.color = c; l.rotation_euler = (V((0, 0, 17))-l.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.ops.object.camera_add(); cam = sc.camera = bpy.context.object; cam.data.type = 'ORTHO'; cam.data.clip_end = 500; d = OUT/'frames'; d.mkdir(exist_ok=True); only = os.environ.get('PIC')
    for n, az, el, wide, f, *wh in shots:
        if only and n not in only.split(','): continue
        az, el, f = radians(az), radians(el), V(f); cam.location = f+V((sin(az)*cos(el), -cos(az)*cos(el), sin(el)))*130; cam.rotation_euler = (f-cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = wide
        sc.render.resolution_x, sc.render.resolution_y = wh[0] if wh else size; sc.render.filepath = str(d/(Path(file).stem+'_'+n+'.png')); bpy.ops.render.render(write_still=True)


def done(name, shots, **k):
    if RIG:
        if name not in MOTION: import motion
        if name not in MOTION: import beasts
        return MOTION[name](name, k)
    f = finish(name, **k)
    if '--preview' in sys.argv: pictures(f, shots)


# ---- things several figures wear ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def blade(c, edge, way, side, w, th=.20, tip=.55, n=5):
    """blade along the points `way` (splined), flat across `side`; w = half width (number or function of u), thick in the middle, runs out to a point; edge = colour of its rims"""
    P = [V(p) for p in sculpt.spline(way, n)]; m = len(P); F = sculpt.mesh.faces; rows = {1: [], -1: []}
    for i, p in enumerate(P):
        u = i/(m-1); d = (P[min(i+1, m-1)]-P[max(i-1, 0)]).normalized(); a = V(side); a = (a-d*a.dot(d)).normalized(); b = d.cross(a); ww = (w(u) if callable(w) else w)*(1 if u < tip else sqrt(max(0, 1-((u-tip)/(1-tip))**2))); ww = max(ww, .012); t = th*min(1, ww/.3)
        for s in (1, -1): rows[s].append([sculpt.vertex(p+a*ww*x+b*s*t*y, col, g) for x, y, col, g in ((-1, 0, edge, 1), (-.72, .62, edge, .96), (-.72, .62, c, .90), (0, 1, c, 1), (.72, .62, c, .86), (.72, .62, edge, .96), (1, 0, edge, 1))])
    for s in (1, -1):
        for x, y in zip(rows[s], rows[s][1:]):
            for i in (0, 2, 3, 5): q = (x[i], x[i+1], y[i+1], y[i]); F.append(q if s > 0 else q[::-1])


def boot(c, sole, pos, turn=0., s=1, size=1., top=4.8, toe=1., shaft=1.9, name=None, crease='4a270f', n=36):
    """round boot of our figures (sections of the Duke's, duke.py): pos = ankle on the ground, turn = toes outwards"""
    sculpt.group = name or 'Boot%d' % s; first = len(sculpt.mesh.coords)
    def lay(col, st, bul=None): body(col, [(z, .30*s*q, y*toe, w, h*(toe if z < 3 else 1)) for z, q, y, w, h in st], n, bul)
    lay(sole, [(0, 1, -1.5, 0, 0), (0, 1, -1.5, 2.2, 3.6), (.16, 1, -1.5, 2.42, 3.86), (.46, 1, -1.5, 2.44, 3.88), (.6, 1, -1.5, 2.3, 3.7), (.62, 1, -1.5, 0, 0)])
    def bulge(i, t, p, gain): f = max(0, cos(t)); k = f**2*exp(-((p.z-1.9)/1.5)**2); return p+V((0, -.35*k, .42*k)), gain*(1+.16*max(0, f)**6*exp(-((p.z-2.4)/.9)**2))
    lay(c, [(.42, 1, -1.5, 0, 0), (.5, 1, -1.5, 2.42, 3.82), (.9, 1, -1.5, 2.56, 3.95), (1.6, 1, -1.48, 2.6, 3.92), (2.3, 1, -1.4, 2.45, 3.62), (2.85, .8, -1.1, 2.2, 3.05), (3.2, .5, -.6, 1.95, 2.5), (3.6, .15, .0, 1.86, 2.1), (4.2, 0, .1, shaft, shaft*1.08), (top, 0, 0, shaft, shaft*1.05), (top+.05, 0, 0, 0, 0)], bulge)
    for j in range(3): line(crease, [(-1.75, -.75, 3.05+j*.36, 0), (-.8, -1.95+.25*j, 3.12+j*.36, .08), (.4, -2.05+.25*j, 3.02+j*.36, .1), (1.8, -.85, 3.2+j*.36, 0)], Y, 6, 3)
    move(first, M.Translation(pos)@M.Rotation(s*turn, 4, 'Z')@M.Scale(size, 4))


def arm_ok(name, s, sh, el, wr, f, a, stop=True): return check_arm(name, s, sh, el, wr, f, a, (0, -1, 0), stop=stop)


def parts_tree(ob, test):
    """BVH of the separate pieces of an object for which test(lo, hi, points) is true (the trunk without arms and wings)"""
    me = ob.data; n = len(me.vertices); par = list(range(n)); seen = {}
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for i, v in enumerate(me.vertices): par[find(i)] = find(seen.setdefault(tuple(round(x, 3) for x in v.co), i))
    for e in me.edges: par[find(e.vertices[0])] = find(e.vertices[1])
    C = {}
    for p in me.polygons: C.setdefault(find(p.vertices[0]), []).append(p)
    F = []
    for c in C.values():
        q = [me.vertices[i].co for p in c for i in p.vertices]
        if test(V([min(a[k] for a in q) for k in range(3)]), V([max(a[k] for a in q) for k in range(3)]), len(c)): F += [list(p.vertices) for p in c]
    return BVHTree.FromPolygons([v.co for v in me.vertices], F)


def buckle(c, p, n, d, w, h, r=.14):
    """frame with a pin: p = middle, n = outwards, d = along the strap"""
    n = V(n).normalized(); d = (V(d)-n*V(d).dot(n)).normalized(); v = n.cross(d); Q = [p+d*a*w+v*b*h for a, b in ((-1, 0), (-1, .8), (-.8, 1), (.8, 1), (1, .8), (1, -.8), (.8, -1), (-.8, -1), (-1, -.8), (-1, 0), (-1, .8))]; line(c, [(*q, r, r*.9) for q in Q], n, 8, 1); line(c, [(*(p-d*w), 0), (*(p-d*w*.9+n*.05), r*.7), (*(p+d*w*.95+n*.08), r*.6), (*(p+d*w*1.1), 0)], v, 7, 1)


class Trunk:
    """body by rows (z, x, y, half width, half depth), smooth between them; bump(x, z) = how far the front stands out (breast); .at(t, z, d): t = 0 in front, + = his left"""
    def __init__(self, rows, bump=None): self.r, self.bump = rows, bump or (lambda x, z: 0)
    def row(self, z):
        R = self.r; z = min(max(z, R[0][0]), R[-1][0]-1e-6); i = max(j for j, q in enumerate(R[:-1]) if q[0] <= z); k = (z-R[i][0])/(R[i+1][0]-R[i][0]); a, b, c, d = R[max(i-1, 0)], R[i], R[i+1], R[min(i+2, len(R)-1)]
        return [.5*(2*b[n]+k*(c[n]-a[n]+k*(2*a[n]-5*b[n]+4*c[n]-d[n]+k*(3*(b[n]-c[n])+d[n]-a[n])))) for n in range(1, 5)]
    def at(self, t, z, d=0.): x0, y0, w, h = self.row(z); x = (w+d)*sin(t); return V((x0+x, y0-(h+d)*cos(t)-self.bump(x, z)*max(0, cos(t)), z))
    def skin(self, c, z0=None, z1=None, n=56, m=40):
        a, b = z0 or self.r[0][0], z1 or self.r[-1][0]; rows = [[sculpt.vertex(V((*self.row(a)[:2], a-.05)), c)]]+[[sculpt.vertex(self.at(tau*j/n, a+(b-a)*i/m), c, .97+.03*cos(tau*j/n)) for j in range(n)] for i in range(m+1)]+[[sculpt.vertex(V((*self.row(b)[:2], b+.05)), c)]]; sculpt.mesh.surface(rows)


class Hair:
    """strands on a head of lib/peoplekit.py (its own heights: chin 20.5, crown 32.35), tree = the clay of that head"""
    C = V((0, -.4, 26.2))
    def __init__(self, tree, seed=1): self.tree, self.rnd = tree, random.Random(seed)
    def dir(self, az, el): return V((sin(radians(az))*cos(radians(el)), -cos(radians(az))*cos(radians(el)), sin(radians(el))))
    def on(self, az, el, d=0.): q = self.dir(az, el); h = self.tree.ray_cast(self.C+q*20, -q, 20)[0]; return (h or self.C+q*4.3)+q*d
    def cap(self, c, rim, d=.35, n=72, m=14, gain=.9):
        rows = [[sculpt.vertex(self.on(-180+360*i/n, 88+(rim((-180+360*i/n+180) % 360-180)-88)*j/m, d if j < m else .02), c, gain) for j in range(m+1)] for i in range(n)]; f = sculpt.mesh.faces
        for i in range(n):
            for j in range(m): f.append((rows[i][j], rows[i][j+1], rows[(i+1) % n][j+1], rows[(i+1) % n][j]))
        f.append(tuple(r[0] for r in rows))
    def hang(self, az, zend, r, c, d=.5, root=None, flare=.0, wave=0., phase=0., turn=0., flat=.40, tip=(0, 0, 0), eq=6, step_=2.4, start=.45, gain=1.):
        """from the parting root = (azimuth, elevation) over the skull, from its widest place straight down to the height zend, flare = how far it stands off below, turn = degrees it wanders"""
        a0, e0 = root or (az*.8, 78); P = [self.on(a0, e0, d*.5)]
        u0, u1 = self.dir(a0, e0), self.dir(az, eq); g = max(.05, u0.angle(u1))
        for k in (.25, .5, .75): q = (u0*sin((1-k)*g)+u1*sin(k*g)).normalized(); h = self.tree.ray_cast(self.C+q*20, -q, 20)[0]; P.append((h or self.C+q*4.3)+q*d)          # straight over the skull: no hole at the crown
        q = self.on(az, eq, d); P.append(q); L = q.z-zend; n = max(2, round(L/step_)); o = V((sin(radians(az)), -cos(radians(az)), 0)); s = V((cos(radians(az)), sin(radians(az)), 0))
        for k in range(1, n+1): u = k/n; P.append(q+V((0, 0, -L*u))+o*(flare*u**1.4)+s*(wave*sin(phase+u*5.5)*u+turn*u*u)+V(tip)*max(0, u-.6)/.4)
        lock(P, r, c, flat, s, 10, 4, start, gain)
    def fringe(self, x, z, r, c, root=(0, 72), d=.45, flat=.40, bend=0., tip=(0, -.05, -.3), gain=1.):
        """over the forehead to the height z beside the middle"""
        h = self.tree.ray_cast(V((max(-3.9, min(3.9, x)), -40, z)), Y)[0] or self.on(x*14, 20); e = h+V((0, -d*.75, 0)); m = V((root[0]*.02*0+x*.72+bend, 0, z+(30.6-z)*.62)); hm = self.tree.ray_cast(V((m.x, -40, m.z)), Y)[0] or self.on(m.x*14, 40)
        lock([self.on(root[0], root[1], d*.5), self.on(root[0]*.5+x*9, 60, d*1.1), hm+V((0, -d*1.05, .1)), e, e+V(tip)], r, c, flat, X, 9, 5, .45, gain)


def boxes(ob, test):
    """(lo, hi) of the separate pieces of an object that pass the test"""
    got = []
    parts_tree(ob, lambda lo, hi, n: bool(test(lo, hi, n) and (got.append((lo, hi)) or True))); return got
