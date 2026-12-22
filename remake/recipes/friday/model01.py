"""Friday, Nigel's companion (user 2026-12-22). Toy diorama style, built from code in Blender 5.2 (factory startup).

References: the user's concept art (black bob with a fringe, white horns, long ears, strapless ragged black dress with a pale belt, purple
stirrup socks with free toes, bat wings with purple skin and a white claw, black tail with a spade) and sprite graphic 99 of the ROM
(entity type 97, six flying frames). Units = game units, z up, faces -y, feet at 0. Full size 11 (top of the hair); in the backpack the game
scales her down. Meshes are separate so that parts can be hidden: Friday (skin, dress, hair, face), Friday wings, Friday tail, Friday legs.
Writes friday/model01/Friday.blend."""
from math import *
from pathlib import Path
import sys
import bpy, bmesh
import numpy as np
from mathutils import Vector as V, Matrix as M, Euler
from mathutils.bvhtree import BVHTree

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; out = Path.home()/'.landstalker_remake/assets/friday/model01'; out.mkdir(parents=True, exist_ok=True)
sides = ((1, '.L'), (-1, '.R'))
MAT = {}
def paint(name, c, rough=.6, metal=0., spec=.4):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value = (*c, 1)
    p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal; p.inputs['Specular IOR Level'].default_value = spec; m.diffuse_color = (*c, 1); MAT[name] = m
for a in (('F skin', (.88, .43, .23), .52), ('F blush', (.80, .27, .20), .55), ('F lip', (.42, .075, .075), .45), ('F white', (.95, .92, .88), .3), ('F iris', (.23, .055, .50), .25), ('F iris light', (.50, .20, .85), .25),
          ('F black', (.012, .008, .02), .22), ('F glint', (1., 1., 1.), .15), ('F lash', (.016, .008, .022), .5), ('F brow', (.03, .018, .045), .6), ('F hair', (.022, .018, .046), .42), ('F hair light', (.060, .048, .125), .40),
          ('F horn', (.88, .82, .70), .38), ('F horn root', (.55, .45, .34), .5), ('F dress', (.026, .020, .036), .82), ('F dress fold', (.055, .042, .075), .8), ('F belt', (.56, .38, .44), .6), ('F sock', (.150, .048, .335), .85),
          ('F sock rib', (.095, .028, .225), .88), ('F wing arm', (.050, .032, .078), .55), ('F wing skin', (.118, .036, .270), .66), ('F claw', (.92, .88, .80), .3), ('F tail', (.036, .022, .058), .5), ('F spade', (.095, .035, .20), .5), ('F fang', (1., .97, .9), .25)): paint(*a)


class Part:
    """faces with materials and per-point bone weights"""
    def __init__(self, name): self.name = name; self.v = []; self.f = []; self.m = []; self.w = []; self.mats = []; self.keys = {}
    def slot(self, m):
        if m not in self.mats: self.mats.append(m)
        return self.mats.index(m)
    def add(self, vs, fs, mat, w):
        k = len(self.v); self.v += [V(p) for p in vs]; self.f += [[i+k for i in f] for f in fs]; self.m += [self.slot(x) for x in (mat if isinstance(mat, list) else [mat]*len(fs))]
        self.w += [w(V(p)) if callable(w) else dict(w) if isinstance(w, dict) else {w: 1.} for p in vs]
    def rings(self, rows, mat, w, cap=True):
        n = len(rows[0]); vs = [p for r in rows for p in r]; fs = []; ms = []
        for i in range(len(rows)-1):
            for j in range(n): fs.append((i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j)); ms.append(mat(i, j) if callable(mat) else mat)
        if cap:
            fs += [tuple(range(n))[::-1], tuple(range((len(rows)-1)*n, len(rows)*n))]; ms += [mat(0, 0) if callable(mat) else mat, mat(len(rows)-2, 0) if callable(mat) else mat]
        self.add(vs, fs, ms, w)
    def tube(self, pts, rad, mat, w, flat=1., ref=(0, 1, 0), n=12, cap=True):
        """tube through points; rad = radius per point, flat = thickness along ref against the width"""
        pts = [V(p) for p in pts]; rows = []
        for i, p in enumerate(pts):
            d = (pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized(); a = d.cross(V(ref)).normalized(); b = a.cross(d); r = rad[i]
            rows.append([p+(a*cos(tau*j/n)+b*sin(tau*j/n)*flat)*r for j in range(n)])
        self.rings(rows, mat, w, cap)
    def ball(self, c, r, mat, w, rot=(0, 0, 0), n=20, m=12):
        R = Euler(rot).to_matrix(); r = (r, r, r) if isinstance(r, (int, float)) else r
        self.rings([[V(c)+R@V((r[0]*sin(b)*cos(tau*j/n), r[1]*sin(b)*sin(tau*j/n), -r[2]*cos(b))) for j in range(n)] for b in [max(.02, min(pi-.02, pi*i/m)) for i in range(m+1)]], mat, w)
    def build(self, smooth=True):
        me = bpy.data.meshes.new(self.name); me.from_pydata(self.v, [], self.f); me.update()
        for m in self.mats: me.materials.append(MAT[m])
        for f, s in zip(me.polygons, self.m): f.material_index = s; f.use_smooth = smooth
        o = bpy.data.objects.new(self.name, me); sc.collection.objects.link(o); gs = {}
        for i, w in enumerate(self.w):
            for b, x in w.items():
                if x > .001: gs.setdefault(b, o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([i], x, 'REPLACE')
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        if self.keys:                                                  # shape keys: name -> {point: place}
            o.shape_key_add(name='Basis')
            for k, d in self.keys.items():
                key = o.shape_key_add(name=k, from_mix=False); key.value = 0.
                for i, q in d.items(): key.data[i].co = q
        return o
def spline(pts, n):
    """n points on a smooth curve through pts"""
    P = [V(p) for p in pts]; res = []
    for k in range(n):
        x = k/(n-1)*(len(P)-1); i = min(int(x), len(P)-2); u = x-i; a, b, c, d = (P[max(0, min(len(P)-1, j))] for j in (i-1, i, i+1, i+2))
        res.append(.5*(2*b+u*(c-a+u*(2*a-5*b+4*c-d+u*(3*(b-c)+d-a)))))
    return res
def soft(x): x = min(1., max(0., x)); return x*x*(3-2*x)
def lerp(a, b, t): return a+(b-a)*t


# ---- skeleton ------------------------------------------------------------------------------------------------------------
J = {'Hips': (0, .05, 4.25), 'Chest': (0, .05, 5.25), 'Head': (0, -.02, 7.0)}; TAIL = {'Hips': (0, .05, 5.25), 'Chest': (0, 0, 6.8), 'Head': (0, -.05, 10.4)}; UP = {'Hips': None, 'Chest': 'Hips', 'Head': 'Chest'}
ARM = {}; LEG = {}; WING = {}
for s, side in sides:
    ARM[side] = [V((s*.92, .05, 6.48)), V((s*2.10, .10, 5.62)), V((s*3.08, -.22, 4.86)), V((s*3.62, -.42, 4.45))]
    for n, a, b, p in (('Upper arm', 0, 1, 'Chest'), ('Forearm', 1, 2, 'Upper arm'+side), ('Hand', 2, 3, 'Forearm'+side)): J[n+side] = tuple(ARM[side][a]); TAIL[n+side] = tuple(ARM[side][b]); UP[n+side] = p
    LEG[side] = [V((s*.50, .02, 4.05)), V((s*.60, -.10, 2.32)), V((s*.66, .14, .58)), V((s*.72, -.78, .16))]
    for n, a, b, p in (('Thigh', 0, 1, 'Hips'), ('Shin', 1, 2, 'Thigh'+side), ('Foot', 2, 3, 'Shin'+side)): J[n+side] = tuple(LEG[side][a]); TAIL[n+side] = tuple(LEG[side][b]); UP[n+side] = p
    WING[side] = dict(root=V((s*.34, .62, 6.25)), elbow=V((s*1.55, 1.25, 7.55)), wrist=V((s*2.75, 1.45, 9.35)), tip=V((s*6.35, 1.75, 11.9)), f2=V((s*5.75, 1.65, 8.35)), f3=V((s*4.05, 1.5, 6.35)), back=V((s*.42, .72, 5.05)))
    J['Wing'+side] = tuple(WING[side]['root']); TAIL['Wing'+side] = tuple(WING[side]['wrist']); UP['Wing'+side] = 'Chest'; J['Wing tip'+side] = tuple(WING[side]['wrist']); TAIL['Wing tip'+side] = tuple(WING[side]['tip']); UP['Wing tip'+side] = 'Wing'+side
tail_line = spline([(0, .55, 4.35), (.15, 1.35, 3.95), (.7, 2.25, 3.55), (1.75, 2.75, 3.75), (2.75, 2.65, 4.55), (3.2, 2.3, 5.55), (2.85, 2.05, 6.45)], 41); NT = 8
for i in range(NT):
    n = 'Tail.%02d' % i; J[n] = tuple(tail_line[i*5]); TAIL[n] = tuple(tail_line[(i+1)*5]); UP[n] = 'Tail.%02d' % (i-1) if i else 'Hips'
def seg(p, a, b): a, b = V(a), V(b); d = b-a; t = min(1., max(0., (p-a).dot(d)/d.dot(d))); return (p-a-d*t).length
def near(names, sharp=.32):
    """smooth weights from the distance to the bones (for limbs and the soft skin)"""
    def w(p):
        d = {n: seg(p, J[n], TAIL[n]) for n in names}; m = min(d.values()); x = {n: exp(-((v-m)/sharp)**1.5) for n, v in d.items()}; t = sum(x.values()); x = {n: v/t for n, v in x.items() if v/t > .02}; t = sum(x.values()); return {n: v/t for n, v in x.items()}
    return w

# ---- skin ----------------------------------------------------------------------------------------------------------------
HC = V((0, -.10, 8.72))
def loft(P, rows, w='Chest', mat='F skin', n=28): P.rings([[V((rx*cos(tau*j/n), cy-ry*sin(tau*j/n), z)) for j in range(n)] for z, rx, ry, cy in rows], mat, w)
raw = Part('raw')
loft(raw, [(3.75, .62, .50, .05), (4.05, .86, .66, .05), (4.45, .88, .68, .05), (4.95, .68, .54, .04), (5.3, .62, .50, .03), (5.75, .74, .58, 0), (6.15, .86, .60, 0), (6.5, .84, .50, .03), (6.75, .50, .38, .04), (6.95, .33, .33, .03), (7.6, .31, .31, 0)])
raw.ball(HC, (1.72, 1.58, 1.62), 'F skin', 'Head', n=36, m=22); raw.ball(HC+V((0, -.40, -.66)), (1.22, 1.06, .98), 'F skin', 'Head', n=30, m=18)      # skull and a small pointed chin
raw.ball(HC+V((0, -.62, -1.12)), (.74, .74, .60), 'F skin', 'Head'); raw.ball(HC+V((0, -.86, -1.42)), (.36, .38, .28), 'F skin', 'Head')
for s, side in sides:
    raw.ball(HC+V((s*.62, -.66, -.50)), (.80, .74, .70), 'F skin', 'Head')                                                                      # cheeks
    a = ARM[side]; raw.tube(spline([a[0]+V((-s*.35, 0, .02)), a[0], (a[0]+a[1])/2, a[1], (a[1]+a[2])/2+V((0, 0, .02)), a[2], a[2]+(a[3]-a[2])*.25], 22), [lerp(.33, .205, soft(k/9)) if k < 10 else lerp(.215, .15, soft((k-10)/10)) for k in range(22)], 'F skin', 'Chest', n=16)
    d = (a[3]-a[2]).normalized(); up = V((0, 0, 1)); f = V((0, -1, 0)); lat = d.cross(up).normalized()*s; lat = V((0, -1, 0)); lat = (lat-d*lat.dot(d)).normalized(); nn = d.cross(lat)
    raw.ball(a[2]+d*.30, (.25, .25, .25), 'F skin', 'Hand'+side)
    for q in (.0, .16): raw.ball(a[2]+d*(.28+q)+lat*.02, (.24, .22, .17), 'F skin', 'Hand'+side)
    for k in range(4):                                                                                                                          # four open fingers and a thumb
        o = (k-1.5)*.135; b = a[2]+d*.44+lat*(-o*1.0); e = (d+lat*(-o*2.1)).normalized(); L = [.40, .48, .46, .37][k]
        raw.tube([b, b+e*L*.5, b+e*L*.9, b+e*L], [.066, .062, .056, .036], 'F skin', 'Hand'+side, n=10)
    e = (d*.55+lat*1.0).normalized(); b = a[2]+d*.22+lat*.14; raw.tube([b, b+e*.2, b+(e+d*.25).normalized()*.40, b+(e+d*.3).normalized()*.45], [.10, .092, .075, .045], 'F skin', 'Hand'+side, n=10)
def remesh(P, voxel, faces, smooth=14):
    o = P.build(); bpy.context.view_layer.objects.active = o; o.select_set(True)
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; m.use_smooth_shade = True; bpy.ops.object.modifier_apply(modifier='r')
    m = o.modifiers.new('s', 'CORRECTIVE_SMOOTH') if False else o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = smooth; bpy.ops.object.modifier_apply(modifier='s')
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1., faces/len(o.data.polygons)/2); bpy.ops.object.modifier_apply(modifier='d')
    vs = [v.co.copy() for v in o.data.vertices]; fs = [tuple(f.vertices) for f in o.data.polygons]; bpy.data.objects.remove(o); return vs, fs
vs, fs = remesh(raw, .034, 17000, 16)
body = Part('Friday'); sk = near(['Hips', 'Chest']+[n+side for n in ('Upper arm', 'Forearm', 'Hand') for _, side in sides], .20)
def skin_weights(p):
    h = soft((p.z-6.98)/.32) if abs(p.x) < 1.9 else 0.
    if h >= 1: return {'Head': 1.}
    w = sk(p); w = {k: v*(1-h) for k, v in w.items()}
    if h: w['Head'] = h
    return w
face = BVHTree.FromPolygons(vs, fs)
def blush(f):
    c = sum((vs[i] for i in f), V())/len(f); return 'F skin'
body.add(vs, fs, [blush(f) for f in fs], skin_weights)

# ---- legs (own mesh: hidden while she sits in the pack) --------------------------------------------------------------------
raw = Part('raw')
for s, side in sides:
    a = LEG[side]; raw.tube(spline([a[0]+V((0, 0, .35)), a[0], (a[0]+a[1])/2+V((s*.03, -.03, 0)), a[1], (a[1]+a[2])/2+V((s*.02, .10, .06)), a[2]], 24), [lerp(.44, .27, soft(k/13)) if k < 14 else lerp(.27, .30, sin(pi*(k-13)/6)) if k < 19 else lerp(.27, .175, (k-19)/5) for k in range(24)], 'F skin', 'Hips', n=18)
    raw.ball(a[2]+V((0, .10, -.30)), (.235, .28, .24), 'F skin', 'Hips'); raw.tube([a[2]+V((0, .05, -.16)), a[2]+V((s*.02, -.30, -.28)), a[2]+V((s*.05, -.68, -.38)), a[2]+V((s*.06, -.84, -.41))], [.23, .25, .25, .15], 'F skin', 'Hips', flat=.62, ref=(0, 0, 1), n=16)
    for k in range(5): x = (k-2)*.105; raw.ball(a[2]+V((s*(.05-x), -.90+.055*abs(k-(1 if s > 0 else 1))-.02*(k == 0), -.43)), (.085 if k == 0 else .066, .105 if k == 0 else .082, .078 if k == 0 else .064), 'F skin', 'Hips', n=12, m=8)
vs2, fs2 = remesh(raw, .045, 5000, 5); legs = Part('Friday legs'); legs.add(vs2, fs2, 'F skin', lambda p: near([n+('.L' if p.x > 0 else '.R') for n in ('Thigh', 'Shin', 'Foot')], .16)(p))
for s, side in sides:                                                  # slouching stirrup socks, toes and heel free
    a = LEG[side]; rows = []; K = 26
    for i in range(K):
        t = i/(K-1); z = lerp(1.95, .60, t); q = lerp(0, 1, t); c = a[1].lerp(a[2], (a[1].z-z)/(a[1].z-a[2].z))+V((0, .05*sin(pi*t), 0)); fold = .040*sin(t*tau*4.2+.6)*(.35+.65*t); r = lerp(.375, .335, t)+fold+.05*t*t+(.03 if i == 0 else 0)
        rows.append([c+V(((r+.022*sin(5*u+t*9))*cos(u), -(r*1.04+.022*cos(4*u+t*7))*sin(u), .055*sin(2*u+t*8)*(.3+t))) for u in [tau*j/26 for j in range(26)]])
    for i in range(1, 9):                                              # over the instep and under the arch
        t = i/8; c = a[2]+V((s*.03*t, -.08-.40*t, -.06-.20*t)); r = lerp(.385, .30, t)+.018*sin(t*15); n_ = V((0, -sin(t*1.15), -cos(t*1.15))); v_ = V((0, cos(t*1.15), -sin(t*1.15)))
        rows.append([c+V((r*cos(u), 0, 0))-v_*(r*.98*sin(u)) for u in [tau*j/26 for j in range(26)]])
    legs.rings(rows, lambda i, j: 'F sock rib' if i < 2 or i % 5 == 3 else 'F sock', lambda p, side=side: near(['Shin'+side, 'Foot'+side], .16)(p), cap=False)

# ---- face ----------------------------------------------------------------------------------------------------------------
def on(x, z, lift=0.):
    h = face.ray_cast(V((x, -6, z)), V((0, 1, 0))); return h[0]+h[1]*lift*(1 if h[1].y < 0 else -1)
def patch(c, shape, lift, dome, mat, n=36, m=8, sink=.02):
    """thin inlay on the face: shape(angle) -> (dx, dz); every point sits on the skin"""
    rows = []
    for i in range(m+1):
        q = i/m; rows.append([on(c[0]+shape(tau*j/n)[0]*q, c[1]+shape(tau*j/n)[1]*q, lift+dome*(1-q*q)-(sink+lift if i == m else 0)) for j in range(n)])
    vs = [rows[0][0]]+[p for r in rows[1:] for p in r]; fs = [(0, 1+j, 1+(j+1) % n) for j in range(n)]
    for i in range(m-1): fs += [(1+i*n+j, 1+(i+1)*n+j, 1+(i+1)*n+(j+1) % n, 1+i*n+(j+1) % n) for j in range(n)]
    k = len(body.v); body.add(vs, fs, mat, 'Head'); return range(k, k+len(vs))
def stroke(pts, rad, mat, lift=.02, flat=.55, n=10):
    P = spline([(x, 0, z) for x, z in pts], 22); W = [np.interp(k/21, np.linspace(0, 1, len(rad)), rad) for k in range(22)]
    body.tube([on(p.x, p.z, lift) for p in P], W, mat, 'Head', flat=flat, ref=(0, 1, 0), n=n)
EX, EZ = .655, 8.52
for s, side in sides:
    def almond(w, h, tilt=.20):                                        # cat-like: pointed outer corner, tilted up
        def f(a):
            x, z = cos(a), sin(a); z *= .80*(1-.10*max(0, x)**2-.10*max(0, -x)**2) if z > 0 else .92*(1-.34*max(0, x)**2); X, Z = w*x*(1.08 if x > 0 else 1.), h*z; return s*(X*cos(tilt)-Z*sin(tilt)*.4), Z+X*tilt
        return f
    c = (s*EX, EZ); patch(c, almond(.462, .492), .012, .03, 'F lash', sink=.03); patch((s*EX, EZ-.02), almond(.430, .445), .034, .05, 'F white')
    i0 = (s*(EX-.05), EZ-.035); circ = lambda w, h: (lambda a: (w*cos(a), h*sin(a)))
    patch(i0, circ(.280, .352), .062, .05, 'F iris'); patch((i0[0], i0[1]-.12), circ(.215, .19), .078, .045, 'F iris light', n=28, m=6); patch((i0[0], i0[1]+.02), circ(.140, .205), .096, .045, 'F black', n=28, m=6)
    patch((i0[0]-.10, i0[1]+.13), circ(.082, .096), .122, .035, 'F glint', n=20, m=4); patch((i0[0]+.10, i0[1]-.15), circ(.045, .052), .118, .02, 'F glint', n=16, m=3)
    # upper lid: folded away under the lash line, the shape key 'Blink' pulls it over the eye
    g_ = almond(.470, .485); shut = patch(c, g_, .172, .03, 'F skin', sink=.05); hidden = {}
    for i in shut: hidden[i] = body.v[i].copy()
    for i in shut:
        x = hidden[i].x; best = max((g_(a)[1] for a in np.linspace(0, tau, 72) if abs(c[0]+g_(a)[0]-x) < .05), default=.1); body.v[i] = on(x, c[1]+best-.015, .135)
    body.keys.setdefault('Blink', {}).update(hidden)
    f = almond(.478, .50); top = [f(a) for a in np.linspace(pi*1.02, 0.02, 9)]; stroke([(c[0]+x, c[1]+z) for x, z in top]+[(s*(EX+.74), EZ+.34)], [.012, .035, .055, .066, .074, .080, .078, .062, .035, .004], 'F lash', .05, .7)
    stroke([(s*(EX+.44), EZ+.03), (s*(EX+.56), EZ+.05), (s*(EX+.67), EZ+.14)], [.03, .03, .003], 'F lash', .03)
    stroke([(s*.27, 8.98), (s*.50, 9.12), (s*.84, 9.27), (s*1.20, 9.27)], [.014, .058, .052, .008], 'F brow', .02, .6)
    patch((s*.96, 7.93), lambda a: (.20*cos(a), .10*sin(a)), .004, .008, 'F blush', n=24, m=4, sink=.006)
body.ball(on(0, 8.13)+V((0, -.015, 0)), (.085, .10, .075), 'F skin', 'Head', n=14, m=8)                                       # button nose
stroke([(-.27, 7.735), (-.12, 7.685), (.05, 7.68), (.22, 7.735), (.34, 7.83)], [.006, .024, .028, .024, .005], 'F lip', .008, .6)     # crooked smile with one fang
q = on(.185, 7.70, .012); body.tube([q+V((0, 0, .02)), q+V((0, -.005, -.045)), q+V((0, 0, -.095))], [.034, .026, .003], 'F fang', 'Head', n=8)
stroke([(-.08, 7.585), (.02, 7.572), (.12, 7.585)], [.004, .016, .004], 'F blush', .002, .4)
for s, side in sides:                                                  # long ears with a folded rim
    root = V((s*1.52, .02, 8.42)); tip = V((s*3.35, .42, 9.42)); line = spline([root, V((s*2.05, .06, 8.72)), V((s*2.72, .18, 9.10)), tip], 14)
    prof = lambda t: .50*sin(pi*min(1., t*.62+.30))**1.0*(1-t)**.62
    for mat, sc_, dy, th in (('F skin', 1., 0, .34), ('F blush', .66, -.085, .22)):
        body.tube([p+V((s*.05 if dy else 0, dy*(1-k/13), -.02 if dy else 0)) for k, p in enumerate(line)], [max(.012, prof(k/13)*sc_) for k in range(14)], mat, 'Head', flat=th, ref=(-s*.10, 1, -.05), n=18)

# ---- hair and horns -------------------------------------------------------------------------------------------------------
def lock(pts, width, mat, thick=.42, ref=None, n=12, k=18, prof=(.10, .62, .92, 1., .97, .84, .60, .30, .02)):
    P = spline(pts, k); w = [width*np.interp(i/(k-1), np.linspace(0, 1, len(prof)), prof) for i in range(k)]; rows = []
    for i, p in enumerate(P):
        d = (P[min(i+1, k-1)]-P[max(i-1, 0)]).normalized(); o = (p-HC); o = (o-d*o.dot(d)).normalized() if ref is None else V(ref); a = d.cross(o).normalized(); b = a.cross(d)
        rows.append([p+a*w[i]*cos(tau*j/n)+b*w[i]*thick*sin(tau*j/n) for j in range(n)])
    body.rings(rows, mat, 'Head')
hs = lambda az, el, r=1.: HC+V((sin(radians(az))*cos(radians(el))*1.72*r, -cos(radians(az))*cos(radians(el))*1.58*r, sin(radians(el))*1.62*r))
rows = []; N = 44                                                      # cap under the locks, hairline above the brows and behind the ears
for i in range(13):
    q = i/12; r_ = []
    for j in range(N):
        az = 360*j/N; side = min(az, 360-az); low = 38-52*soft((side-42)/58)-22*soft((side-110)/60); r_.append(hs(az, lerp(low, 89.5, q), 1.045+.05*sin(pi*q)))
    rows.append(r_)
body.rings(rows, 'F hair', 'Head')
for i in range(11):                                                    # back and sides of the bob: two layers, turned in at the neck
    az = 180+(i-5)*24.5; b = abs(i-5)/5
    lock([hs(az, 70, 1.04), hs(az, 40, 1.10), hs(az, 6, 1.13), hs(az, -22, 1.13), hs(az, -44, 1.03+.05*(i % 2))+V((0, 0, -.20-.08*(i % 3)))], .60, 'F hair' if i % 3 else 'F hair light', .40)
for i in range(8):
    az = 180+(i-3.5)*31; lock([hs(az, 78, 1.09), hs(az, 52, 1.17), hs(az, 20, 1.235), hs(az+4, -10, 1.27), hs(az+6, -27, 1.28)], .60, 'F hair light' if i in (2, 5) else 'F hair', .36)
for az, m in ((200, 'F hair'), (150, 'F hair'), (255, 'F hair'), (105, 'F hair'), (178, 'F hair light')):                                  # crown: short locks fan out from the parting and cover the meeting point
    lock([hs(az+180, 74, 1.12), hs(az, 87, 1.18), hs(az, 68, 1.25), hs(az, 50, 1.27), hs(az, 36, 1.12)], .62, 'F hair', .30)
for s, side in sides:                                                  # side locks framing the face, in front of the ears
    lock([hs(s*48, 62, 1.09), hs(s*66, 34, 1.16), hs(s*70, 4, 1.17), hs(s*63, -20, 1.14), hs(s*55, -40, 1.10)], .36, 'F hair', .5); lock([hs(s*62, 58, 1.10), hs(s*82, 30, 1.16), hs(s*84, 2, 1.18), hs(s*80, -22, 1.13)], .34, 'F hair light', .5)
for x, az0, az1, e1, w, m in ((-1, -8, -47, 9, .37, 'F hair'), (0, -5, -29, 13, .36, 'F hair light'), (0, 0, -11, 17, .34, 'F hair'), (0, 5, 8, 13, .36, 'F hair'), (0, 9, 27, 14, .37, 'F hair light'), (0, 13, 46, 8, .37, 'F hair')):   # fringe with gaps
    lock([hs(az0, 76, 1.13), hs(lerp(az0, az1, .45), 60, 1.17), hs(lerp(az0, az1, .8), 40, 1.17), hs(az1, 24+(e1-13)*.4, 1.125), hs(az1*1.03, e1, 1.075)], w, m, .40)
for s, side in sides:
    b = hs(s*30, 50, 1.02); P = spline([b, b+V((s*.16, -.26, .46)), b+V((s*.34, -.30, 1.05)), b+V((s*.40, -.16, 1.62)), b+V((s*.34, .04, 2.05))], 20)
    body.tube(P, [lerp(.27, .012, (k/19)**1.15)*(1+.05*sin(k*2.1)) for k in range(20)], lambda i, j: 'F horn root' if i < 3 else 'F horn', 'Head', n=16)

# ---- dress ---------------------------------------------------------------------------------------------------------------
N = 48; prof = [(6.18, .925, .665, -.005), (5.95, .905, .665, -.01), (5.7, .815, .625, 0), (5.3, .705, .565, .02), (5.08, .715, .575, .03), (4.8, .83, .70, .04), (4.4, 1.08, .92, .05), (4.0, 1.28, 1.10, .06)]
def cloth(z, rx, ry, cy, j, fold=0.): a = tau*j/N; f = 1+fold*sin(7*a+.7)+fold*.5*sin(4*a); return V((rx*f*cos(a), cy-ry*f*sin(a), z))
top = lambda j: .10*cos(2*tau*j/N+pi) + .07*sin(3*tau*j/N)              # heart-shaped upper edge
outer = [[cloth(z+(top(j) if i == 0 else top(j)*.5 if i == 1 else 0), rx, ry, cy, j, .0 if i < 5 else .035*(i-4)) for j in range(N)] for i, (z, rx, ry, cy) in enumerate(prof)]
def hem(j):                                                            # ragged points
    u = (j/N*8) % 1; k = int(j/N*8); L = [1.35, .75, 1.10, .60, 1.40, .85, 1.05, .70][k]; return .10+L*(1-abs(2*u-1))**1.15
low = [[cloth(3.98-hem(j)*q, 1.28+.30*q*hem(j), 1.10+.28*q*hem(j), .06, j, .10) for j in range(N)] for q in (.25, .5, .75, 1.)]
def lined(rows): return rows+[[p+(V((0, .03, p.z))-p).normalized()*.045 for p in r] for r in rows[::-1]]
def skirt(p):
    if p.z > 5.1: return {'Chest': soft((p.z-5.0)/.5), 'Hips': 1-soft((p.z-5.0)/.5)}
    w = soft((4.35-p.z)/1.5)*.55; l = soft((p.x+.5)/1.0); return {'Hips': 1-w, 'Thigh.L': w*l, 'Thigh.R': w*(1-l)}
body.rings(lined(outer[:5]), 'F dress', skirt, cap=False); sk_ = lined(outer[4:]+low)                       # the skirt goes with the legs: hidden in the pack
legs.rings(sk_, lambda i, j: 'F dress fold' if (j % 7 == 3 and 1 < i < 7) or i >= len(sk_)//2-1 else 'F dress', skirt, cap=False)
belt = [[cloth(z, rx, ry, .025, j) for j in range(N)] for z, rx, ry in ((5.02, .715, .575), (5.04, .765, .625), (5.13, .775, .635), (5.24, .755, .615), (5.26, .70, .56))]; body.rings(belt, 'F belt', {'Hips': .5, 'Chest': .5}, cap=False)

# ---- wings ---------------------------------------------------------------------------------------------------------------
wings = Part('Friday wings')
for s, side in sides:
    w = WING[side]; A, B = 'Wing'+side, 'Wing tip'+side
    def ww(p, w=w, A=A, B=B): t = soft(((p-w['wrist']).dot((w['tip']-w['root']).normalized())+.35)/.7); return {A: 1-t, B: t}
    arm = spline([w['root'], w['elbow'], w['wrist']], 16); wings.tube(arm, [lerp(.25, .15, soft(k/9)) if k < 13 else .15+.05*(k-12)/3 for k in range(16)], 'F wing arm', ww, n=14); wings.ball(w['wrist'], .205, 'F wing arm', ww, n=16, m=10)
    lead = spline([w['wrist'], w['wrist'].lerp(w['tip'], .5)+V((-s*.12, -.10, .34)), w['tip']], 16); f2 = spline([w['wrist'], w['wrist'].lerp(w['f2'], .5)+V((0, .12, .38)), w['f2']], 16); f3 = spline([w['wrist'], w['wrist'].lerp(w['f3'], .5)+V((s*.10, .16, .20)), w['f3']], 16)
    for L, r in ((lead, .135), (f2, .092), (f3, .088)): wings.tube(L, [lerp(r, .016, k/15) for k in range(16)], 'F wing arm', ww, n=10)
    wings.tube(spline([w['wrist']+V((-s*.05, -.05, .10)), w['wrist']+V((-s*.20, -.14, .46)), w['wrist']+V((-s*.52, -.18, .68)), w['wrist']+V((-s*.80, -.14, .66))], 12), [lerp(.15, .01, (k/11)**1.2) for k in range(12)], 'F claw', ww, n=12)
    body_edge = spline([w['root'], w['root'].lerp(w['back'], .5)+V((0, .05, 0)), w['back']], 16); inner_arm = arm                    # skin between the bones, scalloped, a little hollow
    def web(a, b, sag, na=16, nb=11):
        g = []
        for i in range(na):
            u = i/(na-1); r_ = []
            for j in range(nb):
                v = j/(nb-1); p = a[i].lerp(b[i], v); hub = a[0].lerp(b[0], v); k = 1-sag*sin(pi*v)*u**1.6; p = hub+(p-hub)*k; p += V((0, .26*sin(pi*v)*sin(pi*min(1., u*.9)), 0)); r_.append(p)
            g.append(r_)
        vs = [p for r_ in g for p in r_]; t = .022; vs = [p+V((0, -t, 0)) for p in vs]+[p+V((0, t, 0)) for p in vs]; n = na*nb; fs = []
        for i in range(na-1):
            for j in range(nb-1): q = (i*nb+j, i*nb+j+1, (i+1)*nb+j+1, (i+1)*nb+j); fs += [q, tuple(x+n for x in q[::-1])]
        for j in range(nb-1): q = ((na-1)*nb+j, (na-1)*nb+j+1); fs.append((q[0], q[1], q[1]+n, q[0]+n))
        wings.add(vs, fs, 'F wing skin', ww)
    web(lead, f2, .30); web(f2, f3, .28)
    a, b = f3, spline([w['wrist'], w['elbow'], w['root'], w['back']], 16); web(a, b, .24)

# ---- tail ----------------------------------------------------------------------------------------------------------------
tail = Part('Friday tail'); bones = ['Tail.%02d' % i for i in range(NT)]
tail.tube(tail_line, [lerp(.20, .085, soft(k/34)) for k in range(41)], 'F tail', near(bones, .22), ref=(0, .3, 1), n=12)
e = tail_line[-1]; d = (tail_line[-1]-tail_line[-3]).normalized(); lat = d.cross(V((0, 1, .2))).normalized(); th = lat.cross(d)
shape = [(-.06, .09), (.02, .30), (-.10, .52), (.10, .50), (.38, .33), (.68, .15), (.95, .01)]
rows = [[e+d*x+lat*w_*cos(tau*j/14)+th*min(.10, w_*.42)*sin(tau*j/14) for j in range(14)] for x, w_ in shape]; tail.rings(rows, 'F spade', bones[-1])

# ---- rig ------------------------------------------------------------------------------------------------------------------
ad = bpy.data.armatures.new('Friday rig'); rig = bpy.data.objects.new('Friday rig', ad); sc.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
for n in J:
    b = ad.edit_bones.new(n); b.head = J[n]; b.tail = TAIL[n]
for n in J:
    if UP[n]: ad.edit_bones[n].parent = ad.edit_bones[UP[n]]
bpy.ops.object.mode_set(mode='OBJECT')
objs = [p.build() for p in (body, legs, wings, tail)]
for o in objs:
    o.parent = rig; m = o.modifiers.new('Rig', 'ARMATURE'); m.object = rig
    total = [sum(g.weight for g in v.groups) for v in o.data.vertices]; assert min(total) > .98, (o.name, min(total))
    print('MESH', o.name, len(o.data.polygons), 'faces', flush=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Friday.blend'), compress=True); print('DONE', out, flush=True)
