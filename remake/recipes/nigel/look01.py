"""Details from the concept art (user 2026-12-21): golden hilt with a violet stone, brown grip and ring pommel; lighter, yellower hair;
a raised green collar, open at the front, as a separate mesh 'Raised collar' (hide the node to go without).

Open moves01/Nigel.blend in Blender 5.2; writes look01/ (Nigel.blend, Nigel.glb). Body, face, clothes, rig and all clips stay as they are.
Laced boots, cuirass and scabbard keep the user's earlier choices. `-- --no-export` only saves the scene."""
from math import *
from pathlib import Path
from shutil import copyfile
import sys
import bpy
from mathutils import Matrix as M, Vector as V, Euler

sc = bpy.context.scene; source = Path(bpy.data.filepath); assert source.parent.name == 'moves01'
out = source.parent.parent/'look01'; out.mkdir(parents=True, exist_ok=True); bpy.context.preferences.filepaths.save_version = 0
rig = next(o for o in sc.objects if o.type == 'ARMATURE')
hero = max((o for o in sc.objects if o.type == 'MESH' and o.parent == rig), key=lambda o: len(o.data.vertices)); me = hero.data
T = M.Translation
def rx(a): return M.Rotation(radians(a), 4, 'X')
def rz(a): return M.Rotation(radians(a), 4, 'Z')
# rest frame of the sword (as in moves01.py): x = flat side, y = towards the point, z = along the guard
S = M.Diagonal((.985, .985, .985, 1.))
sword = S@T(V((3.75, -1, 13.4))+V((-.377, .08, 1.22)))@Euler((.074, .05, .045)).to_matrix().to_4x4()@T(-V((3.75, -1, 13.4)))
guard = sword@V((3.75, -1.08, 13.42)); axis = (sword.to_3x3()@V((.02, .85, -.54))).normalized(); edge = (sword.to_3x3()@V((0, .54, .85))).normalized()
flat = axis.cross(edge).normalized(); base = M((flat, axis, edge)).transposed().to_4x4(); base = rz(-2)@rx(9.2)@M.Rotation(-.12, 4, axis)@base
case0 = T(guard+V((.32, 2.45, -1.30)))@base


def paint(name, colour, rough, metal=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*colour, 1); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    m.diffuse_color = (*colour, 1); return m
gold = paint('Hilt gold', (.86, .50, .085), .33, .6); wrap = paint('Grip wrap', (.40, .15, .045), .66); core = paint('Grip leather', (.17, .055, .018), .7)
stone = paint('Amethyst', (.17, .045, .46), .16, .1)

# ---- hair ---------------------------------------------------------------------------------------------------------------
for name, c in (('hair', (.78, .315, .022)), ('honey', (.94, .44, .035)), ('wheat', (1., .60, .12)), ('ochre', (.60, .21, .018)), ('brow', (.36, .13, .022))):
    m = bpy.data.materials[name]; m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (*c, 1); m.diffuse_color = (*c, 1)

# ---- hilt ---------------------------------------------------------------------------------------------------------------
blade = hero.vertex_groups['Blade'].index
mine = {v.index for v in me.vertices if any(g.group == blade and g.weight > .5 for g in v.groups)}
swap = {'Antique gold': gold, 'Indigo': gold, 'Cabochon': stone, 'brass': gold, 'steel': gold, 'violet': wrap, 'gun': core}; slot = {}
for m in {*swap.values()}: me.materials.append(m); slot[m] = len(me.materials)-1
ball = set(); inv = case0.inverted()
for f in me.polygons:
    if f.vertices[0] not in mine: continue
    n = me.materials[f.material_index].name.split('.')[0]
    if n == 'steel' and (inv@f.center).y < -3.6: ball.update(f.vertices)
    if n in swap: f.material_index = slot[swap[n]]
assert len(ball) > 50
def bead(co):                                                           # the round pommel becomes the small foot of the ring
    p = inv@co; return case0@V((p.x*.72, -4.05+(p.y+4.4)*.42, p.z*.72))
new = {i: bead(me.vertices[i].co) for i in ball}
for k in me.shape_keys.key_blocks:
    for i, p in new.items(): k.data[i].co = p
for i, p in new.items(): me.vertices[i].co = p


def part(name, verts, faces, slots, mats, weights, smooth=True, uv=None):
    d = bpy.data.meshes.new(name); d.from_pydata(verts, [], faces); d.update()
    for m in mats: d.materials.append(m)
    for f, s in zip(d.polygons, slots): f.material_index = s; f.use_smooth = smooth
    if uv:
        layer = d.uv_layers.new(name='UVMap')
        for lp in d.loops: layer.data[lp.index].uv = uv[lp.vertex_index]
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.parent = rig
    for g, w in weights.items():
        vg = o.vertex_groups.new(name=g)
        for i, x in enumerate(w):
            if x > 0: vg.add([i], x, 'REPLACE')
    a = o.modifiers.new('Rig', 'ARMATURE'); a.object = rig
    return o
for old in ('Raised collar', 'Hilt ring'):
    if old in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[old])
A, B, R, r = 28, 12, .60, .19
vs = [case0@V((r*sin(tau*j/B)*1.05, -4.92+(R+r*cos(tau*j/B))*sin(tau*i/A), (R+r*cos(tau*j/B))*cos(tau*i/A))) for i in range(A) for j in range(B)]
fs = [(i*B+j, i*B+(j+1) % B, ((i+1) % A)*B+(j+1) % B, ((i+1) % A)*B+j) for i in range(A) for j in range(B)]
part('Hilt ring', vs, fs, [0]*len(fs), [gold], {'Blade': [1.]*len(vs)})

# ---- collar --------------------------------------------------------------------------------------------------------------
# The turned-up collar of his SHIRT, after the official picture (Nigel with raised sword, user 2026-12-23; figuren_vorlagen/nigel_friday_titelbild.jpg):
# a narrow stand on the neck, the leaf standing up from it, open in front, two points that lean up and outwards beside the chin.
# Rejected before: a ring floating round the neck like a hood; a saucer that stood far out behind ('geht so weit nach hinten, die Haare muessten drueber
# liegen'); a collar closed in front ('ein Hemdkragen geht nach vorne nicht zu'); another colour inside ('gleiche Farbe'); the leaf folded down ('aber
# Stehkragen'). And 'wirkt aufgesetzt, dran geklebt': the shirt below was a T-shirt with a finished round neck edge and the collar ended on it with a cut
# corner. So shirt and collar are ONE cloth now: from chest and shoulders it rises in a soft bend into the collar, in front it is open in a short slit and
# the edge of the collar runs on without a break as the hem of the slit; the round neck edge is covered. The slit shows his skin.
from mathutils.bvhtree import BVHTree
centre = V((0, -.55, 0)); pts, fcs, skin = [], [], []
for o in sc.objects:                                                   # everything of the body, in the rest pose
    if o.type != 'MESH' or o.parent != rig or o.name.startswith(('Carried', 'Hit fleck', 'Raised', 'Hilt', 'Mouth', 'Friday', 'Pack')): continue
    g = {x.index: x.name for x in o.vertex_groups}; k = len(pts); pts += [v.co.copy() for v in o.data.vertices]
    dom = [g[max(v.groups, key=lambda q: q.weight).group] if v.groups else '' for v in o.data.vertices]
    for f in o.data.polygons:
        if dom[f.vertices[0]] in ('Head', 'Fringe', 'Nape'): continue
        fcs.append([x+k for x in f.vertices]); skin.append(o.data.materials[f.material_index].name.split('.')[0] == 'skin')
tree = BVHTree.FromPolygons(pts, fcs)
def neckline(a):
    """(radius, height) where the skin of the neck ends and the shirt begins"""
    d = V((sin(radians(a)), -cos(radians(a)), 0)); r = 1.2
    while r < 2.4:
        hit = tree.ray_cast(centre+d*r+V((0, 0, 24)), V((0, 0, -1)))
        if hit[0] and not skin[hit[2]]: return r, hit[0].z
        r += .02
    return 1.8, 20.5
edge_ = [neckline(a) for a in range(0, 360, 5)]
for _ in range(3): edge_ = [tuple((edge_[a-1][k]+2*edge_[a][k]+edge_[(a+1) % 72][k])/4 for k in (0, 1)) for a in range(72)]
print('SEAM shirt edge radius', round(min(e[0] for e in edge_), 2), round(max(e[0] for e in edge_), 2), 'height', round(min(e[1] for e in edge_), 2), round(max(e[1] for e in edge_), 2), flush=True)
def seam(a): a = (a/5) % 72; i = int(a); return tuple(edge_[i][k]*(1-a+i)+edge_[(i+1) % 72][k]*(a-i) for k in (0, 1))
def lerp(a, b, t): return a+(b-a)*t
def soft(x): x = min(1., max(0., x)); return x*x*(3-2*x)
def keyed(x, *k):
    """smooth curve through (x, value) keys"""
    if x <= k[0][0]: return k[0][1]
    for i in range(len(k)-1):
        (x0, a), (x1, b) = k[i:i+2]
        if x <= x1:
            sl = lambda p, q: (q[1]-p[1])/(q[0]-p[0]); s = sl(k[i], k[i+1]); m0 = 0 if i == 0 or s*sl(k[i-1], k[i]) <= 0 else 2*s*sl(k[i-1], k[i])/(s+sl(k[i-1], k[i])); m1 = 0 if i+2 == len(k) or s*sl(k[i+1], k[i+2]) <= 0 else 2*s*sl(k[i+1], k[i+2])/(s+sl(k[i+1], k[i+2]))
            h = x1-x0; u = (x-x0)/h; return (2*u**3-3*u*u+1)*a+(u**3-2*u*u+u)*h*m0+(3*u*u-2*u**3)*b+(u**3-u*u)*h*m1
    return k[-1][1]
GAP = 20.; CORNER = .17                                                 # the collar starts this many degrees beside the front; radius of its points
def side_of(a): a = a % 360; return a if a <= 180 else 360-a
def shift(s): return 27.*max(0., 1-(s-GAP)/75)**1.5                     # the front edge runs outwards: this makes the points
def line(a):
    """(radius, height) of seam, two guides and free edge at a degrees round the neck (0 = front)"""
    s = side_of(a); r0, z0 = seam(a); r0 += .04; z0 -= .10; w = soft((s-60)/50); wave = .035*sin(radians(5*a+40))+.02*sin(radians(8*a+15)); q = soft((s-70)/70)
    r = keyed(s, (GAP, 4.02), (40, 3.80), (70, 3.48), (102, 3.06), (140, 2.58), (180, 2.36))+wave*w
    z = keyed(s, (GAP, 22.50), (40, 22.48), (70, 22.46), (102, 22.42), (140, 22.28), (180, 22.20))+.025*sin(radians(4*a+70))*w
    d, u = r-r0, z-z0
    return [(r0, z0), (r0+d*lerp(.10, .12, q), z0+u*lerp(.44, .42, q)), (r0+d*lerp(.46, .52, q), z0+u*lerp(.76, .82, q)), (r, z)]      # the stand goes straight up, the leaf leans outwards
def leaf(a, h):
    """point of the outer side: h = 0 seam .. 1 free edge"""
    P = line(a); b = ((1-h)**3, 3*h*(1-h)**2, 3*h*h*(1-h), h**3); r, z = (sum(w*p[i] for w, p in zip(b, P)) for i in (0, 1)); a = a % 360; a += (1 if a <= 180 else -1)*shift(side_of(a))*h**1.15
    return centre+V((sin(radians(a))*r, -cos(radians(a))*r, z))
def inward(a, h):
    """direction up the cloth, direction towards the neck"""
    x = (leaf(a+1, h)-leaf(a-1, h)).normalized(); y = (leaf(a, min(1, h+.02))-leaf(a, max(0, h-.02))).normalized(); n = x.cross(y).normalized(); c = centre-leaf(a, h); c.z = 1.5
    return y, n if n.dot(c) > 0 else -n
def held(a, h):
    """how much the cloth goes along with the head: the seam stays on the shirt, the free edge gives way to chin and hair when he bends forward"""
    return .96*soft((h-.02)/.36)
# the face is not quite the same left and right: wherever jaw or cheek come close, the cloth leans further out (measured in the rest pose)
grp = {x.index: x.name for x in hero.vertex_groups}; lead = [grp[max(v.groups, key=lambda q: q.weight).group] if v.groups else '' for v in me.vertices]
jaw = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [list(f.vertices) for f in me.polygons if lead[f.vertices[0]] in ('Head', 'Nape', 'Fringe') and (me.vertices[f.vertices[0]].co-centre).xy.length > 1.7])
bare = leaf; ROOM = .155+.16; push = [[0.]*11 for _ in range(90)]
for i in range(90):
    if side_of(4*i) < GAP: continue
    for j in range(2, 11):
        p = bare(4*i, j/10); n = inward(4*i, j/10)[1]; hit = jaw.ray_cast(p-n*1.1, n, 1.1+ROOM)
        if hit[0]: push[i][j] = 1.1+ROOM-hit[3]
wide = [[max(push[(i+x) % 90][min(10, max(0, j+y))] for x in (-2, -1, 0, 1, 2) for y in (-1, 0, 1)) if j > 1 else 0. for j in range(11)] for i in range(90)]
for _ in range(3): wide = [[sum(wide[(i+x) % 90][min(10, max(0, j+y))] for x in (-1, 0, 1) for y in (-1, 0, 1))/9*(j > 0) for j in range(11)] for i in range(90)]
print('ROOM for the jaw: moved out by up to', round(max(map(max, wide)), 2), flush=True); lean = inward
def leaf(a, h):
    x = (a/4) % 90; i = int(x); u = x-i; y = min(9.999, max(0., h*10)); j = int(y); v = y-j
    w = lerp(lerp(wide[i][j], wide[(i+1) % 90][j], u), lerp(wide[i][j+1], wide[(i+1) % 90][j+1], u), v); p = bare(a, h)
    if w < 1e-4: return p
    e = (bare(a+1, h)-bare(a-1, h)).cross(bare(a, min(1, h+.02))-bare(a, max(0, h-.02))).normalized(); c = centre-p; c.z = 1.5
    return p-(e if e.dot(c) > 0 else -e)*w
def tall(a): return sum((leaf(a, (k+1)/8)-leaf(a, k/8)).length for k in range(8))      # length of the cloth from the seam to its edge
# the shirt's own surface below the collar: from the neck outwards over chest and shoulder, every 4 degrees, STEP apart along the surface
# only the body of the shirt, not the sleeves: the new cloth ends under the sleeves and under the leather, so nobody sees where it ends
green = {k for k, m in enumerate(me.materials) if m and m.name.startswith('Forest green shirt')}; root_ = list(range(len(me.vertices)))
def find(i):
    while root_[i] != i: root_[i] = root_[root_[i]]; i = root_[i]
    return i
for f in me.polygons:
    if f.material_index in green:
        for i in f.vertices[1:]: root_[find(i)] = find(f.vertices[0])
groups_ = {}
for f in me.polygons:
    if f.material_index in green: groups_.setdefault(find(f.vertices[0]), []).append(tuple(f.vertices))
cf = next(g for g in groups_.values() if min(me.vertices[i].co.x for f in g for i in f) < -3 and max(me.vertices[i].co.x for f in g for i in f) > 3)
cp = [v.co.copy() for v in me.vertices]; nm_ = {g.index: g.name for g in hero.vertex_groups}; owners = [{nm_[q.group]: q.weight for q in v.groups} for v in me.vertices]
cloth_ = BVHTree.FromPolygons(cp, cf); used = sorted({i for f in cf for i in f}); from mathutils import kdtree; kd = kdtree.KDTree(len(used))
for i in used: kd.insert(cp[i], i)
kd.balance()
def radial(a): return V((sin(radians(a)), -cos(radians(a)), 0))
STEP = .12; ROWS = 46; ground = []
for a in range(0, 360, 4):
    r0, z0 = seam(a); d = radial(a); way_ = [V((r0, 0, z0))]
    for e in range(88, -52, -2):                                        # seen from outside towards the breastbone
        w = d*cos(radians(e))+V((0, 0, sin(radians(e)))); hit = cloth_.ray_cast(centre+V((0, 0, 18.2))+w*9, -w)
        if hit[0]:
            p = hit[0]-centre; p = V((p.dot(d), 0, p.z))
            if p.x > r0+.02 and p.x > way_[-1].x-.25 and p.z < way_[-1].z+.5: way_.append(p)
    row = [way_[0]]; i = 1; left = STEP; at_ = way_[0]
    while len(row) < ROWS and i < len(way_):
        L_ = (way_[i]-at_).length
        if L_ >= left: at_ = at_.lerp(way_[i], left/L_); row.append(at_); left = STEP
        else: left -= L_; at_ = way_[i]; i += 1
    while len(row) < ROWS: row.append(row[-1]+V((.02, 0, -STEP)))
    ground.append(row)
for _ in range(3): ground = [[(ground[i-1][j]+ground[i][j]*2+ground[(i+1) % 90][j]+ground[i][max(0, j-1)]+ground[i][min(ROWS-1, j+1)])/6 if j else ground[i][0] for j in range(ROWS)] for i in range(90)]
def floor_(a, v):
    a = (a/4) % 90; i = int(a); u = a-i; p, q = ground[i], ground[(i+1) % 90]; j = min(ROWS-2, max(0, int(v/STEP))); w = v/STEP-j; g = [x[j].lerp(x[j+1], w) for x in (p, q)]; return centre+radial(4*a)*lerp(g[0].x, g[1].x, u)+V((0, 0, lerp(g[0].z, g[1].z, u)))
def up_from(a, v):
    """direction away from the body on the shirt"""
    t = floor_(a, v+.05)-floor_(a, max(0, v-.05)); x = floor_(a+2, v)-floor_(a-2, v); n = x.cross(t).normalized(); return n if n.dot(radial(a)+V((0, 0, .6))) > 0 else -n
SLIT, HEM, FOLD = 1.10, .30, .11                                        # length of the slit below the neck, width of the hem, how far the hem stands above the skin
def slit(v): return GAP*max(0., 1-v/SLIT)**.75                          # half opening in degrees, closes downwards
def on_shirt(s, sg, v):
    """angle on the body for the column that starts at s: in front the columns follow the edge of the slit"""
    return sg*(s-(GAP-slit(v))*soft(1-(s-GAP)/75))
def rest(s, v): return soft((v-lerp(4.55, .75, soft((s-95)/25)))/.35)      # 1 = sunk into the shirt: the new cloth ends unseen
hides = ('Moulded saddle leather', 'Underlap', 'Flex panel', 'cord', 'Bridle leather', 'Russet hide', 'Deep suede', 'Soft leather', 'oak', 'lace'); lp, lf = [], []
for o in (hero, bpy.data.objects.get('Nigel \u2022 Leather cuirass')):
    k = len(lp); lp += [v.co.copy() for v in o.data.vertices]; lf += [[x+k for x in f.vertices] for f in o.data.polygons if o.data.materials[f.material_index].name.split('.')[0] in hides]
leather = BVHTree.FromPolygons(lp, lf)
def round_(d): return sqrt(max(.02, 1-(1-min(d/.10, 1.))**2))           # soft front edge
def hemmed(d): return soft((HEM-d)/.05+.5)
CORNER = .17
def along(a): return 2.35*radians(side_of(a)-GAP)                       # way from the front edge
def top(a):
    """free edge in h: the corner is round"""
    s = along(a); return 1. if s >= CORNER else 1-(CORNER-sqrt(max(0., CORNER**2-(CORNER-s)**2)))/tall(a)
def thick(a, h): return .145*(1+.24*hemmed(min(along(a), (top(a)-h)*tall(a))))*round_(along(a))
H = [1., .955, .89, .80, .68, .55, .42, .30]; BEND = 4; VS = [.42, .58, .75, .92, 1.10, 1.32, 1.65, 2.1, 2.65, 3.2, 3.8, 4.4, 5.0]; K = len(H)+BEND+len(VS); KI = len(H)+BEND; ROUND = 3; per = K+ROUND+KI
A = [GAP+x for x in (0, .7, 1.8, 3.4, 5.4, 7.8, 10.6, 14.4)]; n_ = 60; A = A+[lerp(A[-1], 360-A[-1], k/n_) for k in range(1, n_)]+[360-a for a in A[::-1]]; N = len(A)
def column(a):
    """outer and inner side of the cloth from the free edge down over the bend onto the shirt"""
    s = side_of(a); sg = 1 if a % 360 <= 180 else -1; d = along(a); e = top(a); O, I = [], []
    for h in H: y, n = lean(a, h*e); t = thick(a, h*e); p = leaf(a, h*e); m = (.145-t)/2 if d < .10 else 0.; O.append(p+n*max(0., m)-n*.03*hemmed(min(d, (e-h*e)*tall(a)))); I.append(p+n*(max(0., m)+t))
    low = []
    for v in VS:
        b = on_shirt(s, sg, v); f = floor_(b, v); n = up_from(b, v); k = rest(s, v); hem = hemmed(d)*soft((SLIT+.25-v)/.3); fold = .022*sin(radians(s*7+v*70))*soft((d-.35)/.5)*soft((v-.3)/.4)
        o_ = lerp(.065+.045*hem+fold, -.05, k); over = leather.ray_cast(f-n*.05, n, .45)
        if over[0]: o_ = min(o_, over[3]-.05-.035)                      # stays under strap and leather
        o_ = lerp(-.02, o_, round_(d) if v < SLIT else 1.); low.append((f+n*o_, f-n*.07))
    p0, p3 = O[-1], low[0][0]; t0 = (O[-1]-O[-2]).normalized(); t3 = (low[1][0]-low[0][0]).normalized(); L_ = (p3-p0).length
    for k in range(1, BEND+1): u = k/(BEND+1); q = p0*(1-u)**3+(p0+t0*L_*.42)*3*u*(1-u)**2+(p3-t3*L_*.42)*3*u*u*(1-u)+p3*u**3; O.append(q); I.append(I[len(H)-1].lerp(low[0][1], u))
    return O+[p for p, q in low], I+[q for p, q in low]
cols = [column(a) for a in A]; outer = [c[0] for c in cols]; inner = [c[1] for c in cols]
for _ in range(2): outer = [[(outer[i-1][j]+outer[i][j]*4+outer[i+1][j]+outer[i][max(0, j-1)]+outer[i][min(K-1, j+1)])/8 if 3 < i < N-4 and 3 < j < K-1 else outer[i][j] for j in range(K)] for i in range(N)]
for G_ in (outer, inner):                                               # no kink where the collar bends into the shirt
    for _ in range(14):
        for i in range(N): c = G_[i]; new_ = [(c[j-1]+c[j]*2+c[j+1])/4 for j in range(4, KI+2)]; c[4:KI+2] = new_
for _ in range(2):                                                      # nothing of the old shirt comes through
    for i in range(N):
        for j in range(KI, K):
            v = VS[j-KI]; b = on_shirt(side_of(A[i]), 1 if A[i] <= 180 else -1, v); n = up_from(b, v)
            if rest(side_of(A[i]), v) > .02: continue
            hit = cloth_.ray_cast(outer[i][j]+n*.8, -n, .8+.05)
            if hit[0]: outer[i][j] = outer[i][j]+n*(.8+.05-hit[3])
sunk = set()
for i in range(N):                                                      # and nothing of the new one through the leather: well under it there is no cloth at all
    deep = [False]*K; under = False
    for j in range(KI, K):
        v = VS[j-KI]; b = on_shirt(side_of(A[i]), 1 if A[i] <= 180 else -1, v); n = up_from(b, v); f = floor_(b, v); over = leather.ray_cast(f-n*.1, n, .9); deep[j] = over[0] is not None
        if deep[j]:
            room = over[3]-.1-.06; high = (outer[i][j]-f).dot(n)
            if all(deep[max(KI, j-2):j+1]) and j > KI+2: under = True
            if under: outer[i][j] = f-n*.06
            elif high > room: outer[i][j] = outer[i][j]-n*(high-room)
        if under: sunk.add((i, j))
verts, uv, weights = [], [], []; way = 0.
def body_weights(p):
    r = {}; near = kd.find_n(p, 4); t = sum(1/(x[2]+.02) for x in near)
    for _, i, d in near:
        for g, w in owners[i].items():
            if g in ('Body', 'Upper arm.L', 'Upper arm.R', 'Hips'): r[g] = r.get(g, 0)+w/(d+.02)/t
    t = sum(r.values()) or 1.; return {g: w/t for g, w in r.items()} or {'Body': 1.}
def blend_w(i, j):
    """below the collar the pull of the head fades out over the bend, else the cloth gets a sharp crease when he bends forward"""
    w = body_weights(outer[i][j]); pull = held(A[i], H[-1]*top(A[i])*max(0., 1-(j-len(H)+1)/(BEND+1)/.8)); r = {g: x*(1-pull) for g, x in w.items()}; r['Head'] = pull; return r
base_w = [[blend_w(i, j) if j >= len(H) else None for j in range(K)] for i in range(N)]
def mix_w(a, b, u): return {g: lerp(a.get(g, 0.), b.get(g, 0.), u) for g in {*a, *b}}
def cloth_w(i, j): return {'Head': held(A[i], H[j]*top(A[i])), 'Body': 1-held(A[i], H[j]*top(A[i]))} if j < len(H) else base_w[i][j]
for i, a in enumerate(A):
    if i: way += (outer[i][len(H)]-outer[i-1][len(H)]).length
    e = top(a); o_, n_i = outer[i], inner[i]; y, _ = lean(a, e); m = (o_[0]+n_i[0])/2; ax = n_i[0]-o_[0]; rad = ax.length/2; ax = ax.normalized() if rad > 1e-5 else V((0, 0, 1))
    lip = [m-ax*rad*cos(pi*(k+1)/(ROUND+1))+y*rad*sin(pi*(k+1)/(ROUND+1)) for k in range(ROUND)]; run = [0.]
    for p, q in zip(o_, o_[1:]): run.append(run[-1]+(q-p).length)
    def w_at(j): return {'Head': held(a, H[j]*e), 'Body': 1-held(a, H[j]*e)} if j < len(H) else base_w[i][j]
    verts += o_[::-1]+lip+n_i[:KI]; uv += [(way, -r) for r in run[::-1]]+[(way, 0)]*ROUND+[(way, -r) for r in run[:KI]]; weights += [w_at(j) for j in range(K)][::-1]+[w_at(0)]*ROUND+[w_at(j) for j in range(KI)]
faces = [(i*per+j, i*per+j+1, (i+1)*per+j+1, (i+1)*per+j) for i in range(N-1) for j in range(per-1) if not {(i, K-1-j), (i, K-2-j), (i+1, K-1-j), (i+1, K-2-j)} <= sunk]; cloth = len(faces); slots = [0]*cloth
# the hem: one soft roll of the same cloth without a break, from the foot of the slit up its edge, along the front of the collar, round the corner and along the free edge
def rim_(i, j): return (outer[i][j]+inner[i][j])/2 if j < KI else outer[i][j]
foot = KI+max(k for k, v in enumerate(VS) if v <= SLIT); path = [(rim_(0, j), 0, j) for j in range(foot, -1, -1)]+[(rim_(i, 0), i, 0) for i in range(1, N-1)]+[(rim_(N-1, j), N-1, j) for j in range(foot+1)]
pts_ = [p for p, i, j in path]; dense = [(pts_[0], 0.)]
for k, (p, q) in enumerate(zip(pts_, pts_[1:])):
    n_s = max(1, int((q-p).length/.05)); dense += [(p.lerp(q, t/n_s), k+t/n_s) for t in range(1, n_s+1)]
P_ = [p for p, t in dense]
for _ in range(30): P_ = [P_[0]]+[(P_[k-1]+P_[k]*2+P_[k+1])/4 for k in range(1, len(P_)-1)]+[P_[-1]]
keep, dist = [0], 0.
for k in range(1, len(P_)):
    dist += (P_[k]-P_[k-1]).length
    if dist > .13 or k == len(P_)-1: keep.append(k); dist = 0.
SIDES = 7; RADIUS = .082; kr = len(verts); side_ = None
for c, k in enumerate(keep):
    go = (P_[min(len(P_)-1, k+2)]-P_[max(0, k-2)]).normalized(); side_ = (V((0, -1, .2)) if side_ is None else side_); side_ = (side_-go*side_.dot(go)).normalized(); up_ = go.cross(side_); fade = soft((c+.6)/2.5)*soft((len(keep)-c-.4)/2.5)
    t = dense[k][1]; a_, b_ = path[min(len(path)-1, int(t))], path[min(len(path)-1, int(t)+1)]; w = mix_w(cloth_w(a_[1], a_[2]), cloth_w(b_[1], b_[2]), t-int(t))
    for q in range(SIDES): verts.append(P_[k]+(side_*cos(tau*q/SIDES)+up_*sin(tau*q/SIDES))*RADIUS*lerp(.35, 1., fade)); uv.append((c*.13, q*.07)); weights.append(w)
for c in range(len(keep)-1): faces += [(kr+c*SIDES+q, kr+(c+1)*SIDES+q, kr+(c+1)*SIDES+(q+1) % SIDES, kr+c*SIDES+(q+1) % SIDES) for q in range(SIDES)]
faces += [tuple(kr+q for q in range(SIDES)), tuple(kr+(len(keep)-1)*SIDES+q for q in range(SIDES))[::-1]]; hem_ = len(faces)-cloth; slots += [0]*hem_
# his skin in the slit: a soft patch from the neck down, over the shirt and its old round edge, below the hem
skinned = BVHTree.FromPolygons(pts, [f for f, k in zip(fcs, skin) if k]); M_, NV = 8, 12; k0 = len(verts); patch = []
for j in range(NV+1):
    v = -.55+(SLIT+.62)*j/NV; row = []
    for i in range(M_+1):
        b = (2*i/M_-1)*(slit(max(0., v))+5.5); d = radial(b)
        if v < 0:
            z = seam(b)[1]-v; hit = skinned.ray_cast(centre+d*4+V((0, 0, z)), -d); p = (hit[0] if hit[0] else centre+d*1.8+V((0, 0, z)))+d*lerp(-.035, .010, soft((v+.55)/.2)*soft((1-abs(2*i/M_-1))/.3))
        else: p = floor_(b, v)+up_from(b, v)*.03
        row.append(p)
    patch.append(row)
for _ in range(3): patch = [[(patch[j-1][i]+patch[j][i]*2+patch[j+1][i])/4 if 0 < j < NV else patch[j][i] for i in range(M_+1)] for j in range(NV+1)]
for j in range(NV+1):
    for i in range(M_+1):
        p = patch[j][i]; d = radial((2*i/M_-1)*20); hit = cloth_.ray_cast(p+d*1.2, -d, 1.2+.05)
        if hit[0]: patch[j][i] = p+d*(1.2+.05-hit[3])
        verts.append(patch[j][i]); uv.append((.5+.02*i, .5+.02*j)); weights.append({'Body': 1.})
faces += [(k0+j*(M_+1)+i, k0+j*(M_+1)+i+1, k0+(j+1)*(M_+1)+i+1, k0+(j+1)*(M_+1)+i) for j in range(NV) for i in range(M_)]; slots += [1]*(NV*M_)
shirt = next(m for m in (s.material for o in sc.objects if o.type == 'MESH' for s in o.material_slots) if m and m.name.startswith('Forest green shirt')); skin_ = next(m for m in me.materials if m.name == 'skin')
lay = me.uv_layers.active.data; got = []                                # the weave as large as on the shirt: picture length per unit measured on the chest
for f in me.polygons:
    if me.materials[f.material_index] == shirt and f.area > 1e-5:
        L_ = [lay[i].uv.copy() for i in f.loop_indices]; w_ = abs(sum(p.x*q.y-q.x*p.y for p, q in zip(L_, L_[1:]+L_[:1])))/2; got.append(sqrt(w_/f.area))
got.sort(); weave = got[len(got)//2]; uv = [(x*weave, y*weave) for x, y in uv]
cu = bpy.data.objects['Nigel \u2022 Leather cuirass']; import bmesh; bm = bmesh.new(); bm.from_mesh(cu.data)      # the binding of the old round neck: the shirt has a collar now
gone = [f for f in bm.faces if cu.data.materials[f.material_index].name.startswith('Forest green shirt') and all(v.co.z > 19.9 and (v.co-centre).xy.length < 2.15 for v in f.verts)]; print('OLD neck edge:', len(gone), 'faces removed', flush=True)
bmesh.ops.delete(bm, geom=gone, context='FACES'); bm.to_mesh(cu.data); bm.free()
bm = bmesh.new(); bm.from_mesh(me); own_ = {frozenset(f) for f in cf}      # and the top ring of the old shirt under it: it showed beside the hem when he bends forward (points stay, only faces go)
gone = [f for f in bm.faces if frozenset(v.index for v in f.verts) in own_ and f.calc_center_median().z > 19.9 and (f.calc_center_median()-centre).xy.length < 2.25]; print('OLD top ring:', len(gone), 'faces removed', flush=True)
bmesh.ops.delete(bm, geom=gone, context='FACES_ONLY'); bm.to_mesh(me); bm.free()
names = sorted({g for w in weights for g in w}); collar = part('Raised collar', verts, faces, slots, [shirt, skin_], {g: [w.get(g, 0.) for w in weights] for g in names}, uv=uv)
import bmesh
bm = bmesh.new(); bm.from_mesh(collar.data); bm.faces.ensure_lookup_table(); ring = bm.faces[:cloth]; tube = bm.faces[cloth:cloth+hem_]
if next(f for f in ring if abs(f.verts[0].index-((N//2)*per+K-4)) < 2).normal.dot(V((0, 1, .4))) < 0: bmesh.ops.reverse_faces(bm, faces=ring)      # a face of the outer side at the nape looks away from the neck
f = tube[len(tube)//2]; c_ = min((P_[k] for k in keep), key=lambda p: (p-f.calc_center_median()).length)
if f.normal.dot(f.calc_center_median()-c_) < 0: bmesh.ops.reverse_faces(bm, faces=tube)
for f in bm.faces[-NV*M_:]:
    if f.normal.dot(V((0, -1, 0))) < 0: f.normal_flip()
bm.to_mesh(collar.data); bm.free(); bpy.context.view_layer.update(); collar.data.validate(); print('COLLAR', len(verts), 'points', sum(len(f)-2 for f in faces), 'triangles', names, flush=True)

# ---- rolled-up sleeves ----------------------------------------------------------------------------------------------------
# User 2026-12-23: 'die gehen besser, gern nach nochmal anhand des Artworks'. Before: two even wavy rings, nearly white, like whipped cream. The official picture (figuren_vorlagen/nigel_friday_titelbild.jpg)
# shows ONE broad cuff turned up once: round and close to the forearm below, wider towards the shoulder, its thick free edge stands off the green sleeve with a dark gap; a few short slanting folds that run out
# from both edges, never rings; pale grey blue.
gn_ = {x.index: x.name for x in bpy.data.objects['Traveller'].vertex_groups}; hm_ = bpy.data.objects['Traveller'].data; ld_ = [gn_[max(v.groups, key=lambda q: q.weight).group] if v.groups else '' for v in hm_.vertices]
from mathutils.bvhtree import BVHTree
arm_ = {}
for sd in ('.L', '.R'):                                                 # what lies inside: green sleeve, under-sleeve and lining
    li_ = bpy.data.objects['Sleeve lining'+sd].data; n0 = len(hm_.vertices); arm_[sd] = BVHTree.FromPolygons([v.co.copy() for v in hm_.vertices]+[v.co.copy() for v in li_.vertices], [tuple(q.vertices) for q in hm_.polygons if ld_[q.vertices[0]] == 'Upper arm'+sd]+[tuple(i+n0 for i in q.vertices) for q in li_.polygons])
def cuff(side):
    b = rig.data.bones['Upper arm'+side]; A, L_ = b.head_local.copy(), (b.tail_local-b.head_local); ax = L_.normalized(); f = V((0, -1, 0)); f = (f-ax*f.dot(ax)).normalized(); s_ = ax.cross(f); inward = 90 if side == '.L' else -90; sg = 1 if side == '.L' else -1
    st_ = lambda x: min(1., max(0., x))**2*(3-2*min(1., max(0., x)))
    def track(x, K):                                                    # one smooth line through the places, no rings
        if x <= K[0][0]: return K[0][1]
        if x >= K[-1][0]: return K[-1][1]
        i = next(i for i in range(len(K)-1) if x <= K[i+1][0]); sl = lambda i: (K[min(len(K)-1, i+1)][1]-K[max(0, i-1)][1])/(K[min(len(K)-1, i+1)][0]-K[max(0, i-1)][0]); h = K[i+1][0]-K[i][0]; t = (x-K[i][0])/h
        return (2*t**3-3*t*t+1)*K[i][1]+(t**3-2*t*t+t)*h*sl(i)+(3*t*t-2*t**3)*K[i+1][1]+(t**3-t*t)*h*sl(i+1)
    OUT = ((1.22, 1.97), (1.65, 1.99), (2.05, 1.96), (2.45, 1.86), (2.85, 1.73), (3.16, 1.56), (3.38, 1.40))      # slim ('fast ein bisschen zu dick fuer unser Modell')      # way from the shoulder, radius: free edge .. roll at the forearm
    # folds: (angle, way) from .. to, depth, width in units; the start lies on an edge, the end runs out
    F_ = [((16, 3.40), (44, 1.75), 0.16, 0.24), ((66, 3.40), (52, 2.35), 0.11, 0.18), ((118, 3.40), (150, 1.95), 0.15, 0.23), ((196, 3.40), (170, 2.20), 0.12, 0.20), ((248, 3.40), (276, 1.70), 0.16, 0.25), ((312, 3.40), (300, 2.40), 0.10, 0.17),
          ((350, 1.02), (16, 2.15), 0.12, 0.22), ((84, 1.02), (66, 1.75), 0.09, 0.18), ((140, 1.02), (168, 1.95), 0.11, 0.20), ((222, 1.02), (206, 1.85), 0.11, 0.20), ((292, 1.02), (322, 2.20), 0.13, 0.23)]
    def push(t, h):
        d = 0.
        for (a0, h0), (a1, h1), deep, w in F_:
            x = (degrees(t)*sg-a0+180) % 360-180; x = radians(x)*2.05; y = h-h0; ex, ey = radians(a1-a0)*2.05, h1-h0; n_ = hypot(ex, ey); k = (x*ex+y*ey)/n_; q = (x*ey-y*ex)/n_
            if -.9 < k < n_: g_ = (1-max(0., k)/n_)**.75*st_((k+.9)/.9); w_ = w*(.55+.75*g_); d += deep*g_*(-exp(-(abs(q)/(w_*.52))**1.25)+.58*exp(-((q-w_*1.0)/(w_*.62))**2)+.30*exp(-((q+w_*1.1)/(w_*.8))**2))      # a sharp furrow, a full ridge beside it
        return d*(1-.55*st_((h-2.70)/.45))      # shallower at the forearm, the lining lies close below
    edge0 = lambda t: .07*sin(2*t+.7*sg)+.045*sin(3*t-1.1)      # the free edge is not level
    near_ = lambda t: 1-.13*st_((cos(t-radians(inward))+.15)/1.0)-.03*st_(-cos(t-radians(inward)))      # flatter towards the body
    def at_(t, h, r): return A+ax*h+(f*cos(t)+s_*sin(t))*r
    NU = 208; hs = [1.22+(3.38-1.22)*(i/42) for i in range(43)]; rows, slots = [], []
    def inside(t, h):
        d_ = f*cos(t)+s_*sin(t); hit = arm_[side].ray_cast(A+ax*h+d_*4, -d_, 4)[3]; return 4-hit if hit else 0.
    def outer(t, h, extra=0.):
        w = 1-st_((h-1.22)/1.1); h_ = h+edge0(t)*w; r = (track(h, OUT)+.035*sin(2*t+1.2)+.025*sin(3*t+.4*sg))*near_(t)+push(t, h)
        r = max(r, inside(t, h_)+.055)      # never into the sleeve below
        return at_(t, h_, r+extra)
    ring = lambda fn: [fn(tau*i/NU) for i in range(NU)]
    rows.append((ring(lambda t: at_(t, 2.10, 1.58*near_(t))), 1)); rows.append((ring(lambda t: outer(t, 1.62, -.15)), 1)); rows.append((ring(lambda t: outer(t, 1.36, -.165)), 1))      # inside of the turned-up part, down into the gap
    for a_, r_ in ((-150, .0), (-110, 0.), (-68, 0.), (-30, 0.)):      # thick round free edge
        rows.append((ring(lambda t: outer(t, 1.24)-(f*cos(t)+s_*sin(t))*.082+(f*cos(t)+s_*sin(t))*.09*cos(radians(a_))+ax*.09*sin(radians(a_))), 0 if a_ > -100 else 1))
    for h in hs[1:]: rows.append((ring(lambda t: outer(t, h)), 0))
    low = lambda t, dr, dh: at_(t, 3.38+dh+.04*sin(2*t+.6)*st_((dh+.12)/.12), max(1.40*near_(t)+push(t, 3.36), inside(t, 3.38)+.055)+dr)
    for dr, dh in ((-.05, .06), (-.11, .065), (-.15, .01), (-.15, -.12)): rows.append((ring(lambda t: low(t, dr, dh)), 0 if dh > 0 else 1))
    rows.append((ring(lambda t: at_(t, 2.7, 1.15*near_(t))), 1))
    verts = [p for r, _ in rows for p in r]; faces = [(j*NU+i, j*NU+(i+1) % NU, (j+1)*NU+(i+1) % NU, (j+1)*NU+i) for j in range(len(rows)-1) for i in range(NU)]; slots = [min(rows[j][1], rows[j+1][1]) for j in range(len(rows)-1) for i in range(NU)]
    return verts, faces, slots, NU, len(rows), A, ax
for side in ('.L', '.R'):
    o = bpy.data.objects['Sleeve folds'+side]; old = o.data; lay = old.uv_layers.active.data; got = [[], []]      # the weave as large as before, across and along measured apart (the picture is not square)
    for q in old.polygons:
        i_, v_ = list(q.loop_indices), [old.vertices[k].co for k in q.vertices]
        for a in (0, 1):
            du = lay[i_[a+1]].uv-lay[i_[a]].uv; l_ = (v_[a+1]-v_[a]).length
            if l_ > .02: got[0 if abs(du.x) > abs(du.y) else 1].append(max(abs(du.x), abs(du.y))/l_)
    dens = [sorted(g)[len(g)//2] for g in got]; verts, faces, slots, NU, NR, A_, ax_ = cuff(side); mats = [m for m in old.materials]; name = old.name; old.name = 'old cuff'+side
    d = bpy.data.meshes.new(name); d.from_pydata(verts, [], faces); [d.materials.append(m) for m in mats]; uv = d.uv_layers.new(name='UVMap')
    for q, s in zip(d.polygons, slots): q.material_index = s; q.use_smooth = True
    for q in d.polygons:
        j, i = divmod(q.index, NU)
        for k, (di, dj) in zip(q.loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[k].uv = ((i+di)/NU*12.*dens[0], (verts[(j+dj)*NU+(i+di) % NU]-A_).dot(ax_)*dens[1])
    import bmesh
    bm = bmesh.new(); bm.from_mesh(d); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); q = max(bm.faces, key=lambda q: ((q.calc_center_median()-A_)-ax_*(q.calc_center_median()-A_).dot(ax_)).length); c = q.calc_center_median()-A_
    if q.normal.dot(c-ax_*c.dot(ax_)) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(d); bm.free(); o.data = d; o.vertex_groups.clear(); o.vertex_groups.new(name='Upper arm'+side).add(list(range(len(verts))), 1., 'REPLACE'); d.validate(); print('CUFF', side, len(verts), 'points', len(faces), 'faces', [m.name for m in mats], flush=True)

ad = rig.animation_data; ad.action = bpy.data.actions['Stand']; ad.action_slot = ad.action.slots[0]
sc.frame_start = 1; sc.frame_end = 217; sc.frame_step = 1; sc.frame_set(1)
if '--no-export' not in sys.argv:
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = rig
    for o in sc.objects:
        if o == rig or (o.type == 'MESH' and o.parent == rig and o.name != 'Carried barrel' and not o.name.startswith('Hit fleck')): o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(out/'Nigel.glb'), export_format='GLB', use_selection=True, export_animations=True, export_frame_range=False,
                              export_force_sampling=True, export_anim_slide_to_zero=True)
    copyfile(source.parent/'SlashArc.glb', out/'SlashArc.glb')
sc.frame_end = 60; sc.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=str(out/'Nigel.blend'), compress=True)
print('DONE', out, flush=True)
