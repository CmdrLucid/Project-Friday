"""Nigel's Idle with Friday in the backpack (user 2026-12-22: the tail slips in, she looks out of the gap and holds on to the edge).
Open look01/Nigel.blend in Blender 5.2; writes idle01/ (Nigel.blend, Nigel.glb, SlashArc.glb). Adds the clip Idle (480 passes, starts and ends in
Stand) and the shape key 'Flap lift' on the pack's flap. Everything else stays. Friday's part: recipes/friday/anim01.py (Peek)."""
from math import *
from pathlib import Path
from shutil import copyfile
import sys
import bpy
from mathutils import Matrix as M, Vector as V
from mathutils.bvhtree import BVHTree
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent/'friday')); from peek_times import *
sc = bpy.context.scene; src = Path(bpy.data.filepath); assert src.parent.name == 'look01'
out = src.parent.parent/'idle01'; out.mkdir(parents=True, exist_ok=True); bpy.context.preferences.filepaths.save_version = 0
rig = next(o for o in sc.objects if o.type == 'ARMATURE'); T = M.Translation
order = [b.name for b in rig.data.bones]; up = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}; J = {b.name: b.head_local.copy() for b in rig.data.bones}
def action(n): rig.animation_data.action = bpy.data.actions[n]; rig.animation_data.action_slot = rig.animation_data.action.slots[0]; return int(rig.animation_data.action.frame_range[1])
def pose(f): sc.frame_set(f); return {p.name: p.matrix@p.bone.matrix_local.inverted() for p in rig.pose.bones}
def R(x=0, y=0, z=0): return M.Rotation(radians(z), 4, 'Z')@M.Rotation(radians(y), 4, 'Y')@M.Rotation(radians(x), 4, 'X')
def about(p, r): return T(p)@r@T(-V(p))
if 'Idle' in bpy.data.actions: bpy.data.actions.remove(bpy.data.actions['Idle'])

# Friday's tail on the pack is HER tail (user 2026-12-22: 'wirkt ein bisschen groesser'; the old one was an own part, 60 .. 70 % thicker): the mesh of
# friday/model02 in the size she has in the game, laid along the bones of the hanging tail, arrow tip on the end of the last bone.
def curve_of(pts, k=24):
    """dense smooth line through pts with its running length"""
    r_ = []
    for i in range(len(pts)-1):
        p0, p1, p2, p3 = (pts[max(0, min(len(pts)-1, j))] for j in (i-1, i, i+1, i+2))
        r_ += [.5*(2*p1+(p2-p0)*u+(2*p0-5*p1+4*p2-p3)*u*u+(3*p1-p0-3*p2+p3)*u*u*u) for u in (q/k for q in range(k))]
    r_.append(pts[-1].copy()); l_ = [0.]
    for p, q in zip(r_, r_[1:]): l_.append(l_[-1]+(q-p).length)
    return r_, l_
def frame_at(c_, x):
    r_, l_ = c_; x = max(0., min(l_[-1], x)); i = min(max(0, next((k for k, v in enumerate(l_) if v >= x), len(l_)-1)-1), len(r_)-2); u = (x-l_[i])/max(1e-9, l_[i+1]-l_[i])
    d_ = (r_[min(i+2, len(r_)-1)]-r_[max(i-1, 0)]).normalized(); w_ = d_.cross(V((0, 1, 0))).normalized(); return r_[i].lerp(r_[i+1], u), d_, w_, d_.cross(w_).normalized()
def own_tail():
    with bpy.data.libraries.load(str(src.parent.parent.parent/'friday/model02/Friday.blend')) as (a_, b_): b_.objects = ['Friday tail']
    her = b_.objects[0].data; line_ = [V(p)/5 for p in ((0, 1.72, 26.67), (-3.64, 4, 23.26), (-8.57, 3.46, 19.51), (-11.64, 1.31, 15.16), (-10.2, -2.86, 12.34), (-6.51, -4.71, 12.1), (1, -5.17, 14.22), (8.2, -3.95, 15), (13.28, -2.31, 13.43), (13.94, -2.43, 10.36), (11.81, -3.02, 7.26))]      # as in model02.py
    A = curve_of(line_); o = bpy.data.objects['FridayTail']; names = ['Friday.%02d' % i for i in range(11)]; joints = [J[n] for n in names]+[rig.data.bones[names[-1]].tail_local.copy()]; toO = o.matrix_world.inverted()@rig.matrix_world; B = curve_of(joints)
    spade = 4.44/5*SCALE; end_ = B[1][-1]-spade; tube = {i for ids in pieces(her, range(len(her.vertices))) if len(ids) > 100 for i in ids}; pts, arc = [], []
    for v in her.vertices:
        if v.index in tube: k = min(range(len(A[0])), key=lambda q: (A[0][q]-v.co).length_squared); x = A[1][k]
        else: x = A[1][-1]
        c, d_, w_, n_ = frame_at(A, x); q = v.co-c; y = end_-(A[1][-1]-x)*SCALE; arc.append(y); c, e_, f_, g_ = frame_at(B, y); pts.append(toO@(c+(e_*q.dot(d_)+f_*q.dot(w_)+g_*q.dot(n_))*SCALE))
    keep = [tuple(f.vertices) for f in her.polygons if all(arc[i] > .02 for i in f.vertices)]; used = sorted({i for f in keep for i in f}); at = {i: k for k, i in enumerate(used)}
    o.data.name = 'old tail'; me = bpy.data.meshes.new('FridayTail'); assert me.name == 'FridayTail'; me.from_pydata([pts[i] for i in used], [], [tuple(at[i] for i in f) for f in keep]); me.update()
    for n, c in (('Friday tail', (.052, .020, .071)), ('Friday spade', (.018, .0105, .032))): m = bpy.data.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*c, 1); p.inputs['Roughness'].default_value = .77; me.materials.append(m)
    uv = me.uv_layers.new(name='UVMap')
    for f, g in zip(me.polygons, keep): f.use_smooth = True; f.material_index = 0 if g[0] in tube else 1
    old = o.data; o.data = me; o.vertex_groups.clear(); G = [o.vertex_groups.new(name=n) for n in names]; bone_ = [0.]
    for p, q in zip(joints, joints[1:]): bone_.append(bone_[-1]+(q-p).length)
    mid = [(p+q)/2 for p, q in zip(bone_, bone_[1:])]
    for i in used:                                                     # soft from bone to bone, the arrow stiff on the last one
        x = min(arc[i], end_) if i in tube else mid[-1]; k = max([j for j, v in enumerate(mid) if v <= x], default=0); u = smooth((x-mid[k])/(mid[k+1]-mid[k])) if k < 10 and x > mid[0] else 0.
        G[k].add([at[i]], 1-u, 'REPLACE')
        if u > 0: G[k+1].add([at[i]], u, 'REPLACE')
    print('CHECK tail', len(old.vertices), '->', len(me.vertices), 'points, hanging length', round(B[1][-1], 2), 'of her', round(A[1][-1]*SCALE+spade, 2), flush=True)
def pieces(me, ids):
    ids = set(ids); q = {i: i for i in ids}
    def f(i):
        while q[i] != i: q[i] = q[q[i]]; i = q[i]
        return i
    for e in me.edges:
        a, b = e.vertices
        if a in ids and b in ids: q[f(a)] = f(b)
    d = {}
    for i in ids: d.setdefault(f(i), []).append(i)
    return list(d.values())
own_tail()

# the flap gives way on Friday's side
def lifted(p):                                                         # the strap keeps its end at the buckle, the part of the flap above it arches
    held = smooth((17.9-p.z)/1.2)*smooth(1.6-abs(p.x+2.2)/.8); y_ = smooth((p.y-1.2)/1.15); w = max(smooth((-1.2-p.x)/2.4)*y_, .75*smooth((-.6-p.x)/2.0)*y_*smooth((p.z-18.6)/1.8))*(1-held)
    q = about((-1.0, 1.4, 21.0), R(22*w, 29*w, 0))@p+V((-.11*w, .14*w, .15*w))
    c = V((-2.0, 2.5, 20.25)); d = q-c; r = V((d.x/1.65, d.y/1.50, d.z/1.74)).length                               # and arches around her head and horns
    q = c+d*(1+(max(1., 1/max(r, .2))-1)*smooth(w*1.7)) if p.y > 1.5 else q
    horn = exp(-((p.x+3.1)/1.0)**2-((p.y-1.85)/.50)**2)*smooth((p.z-20.2)/.5); return q+V((0, 0, .42*horn))      # room for her left horn beside the hinge
rig['Flap'] = 0.; rig['Mouth'] = 0.
# The bag is a stack of closed cushions: with the key the cushions sink away inside the mouth, the new part 'Pack mouth' shows lip and inside.
FLOOR = 15.3; SINK = 'f'                                             # property 'Mouth': the cushions sink, lip, panel and curtain stand still inside them (only what would show when closed is drawn in a little)
def sunk(p):
    d, n = mouth(p.x, p.y)
    if d < .06 and p.z > FLOOR:                                        # inside: down to the floor, next to the lip also out behind the wall
        return V((p.x, p.y, 0))+n*((.06-d) if d > -.45 else 0)+V((0, 0, FLOOR-.15))
    w = smooth((-2.9-p.x)/.25)*smooth((p.y-1.05)/.35)                   # the side of the bag beyond the lip: not higher than its foot
    top_ = 18.72; return V((p.x, p.y, p.z+(min(p.z, top_)-p.z)*w))
action('Stand'); sc.frame_set(1); dg = bpy.context.evaluated_depsgraph_get(); inv_ = (rig.pose.bones['Pack'].matrix@rig.pose.bones['Pack'].bone.matrix_local.inverted()).inverted(); vs_, fs_ = [], []
for o in sc.objects:                                                   # everything of Nigel above the pack, in the pack's space
    if o.type != 'MESH' or o.parent != rig or o.name == 'Pack flap' or o.hide_render: continue
    e = o.evaluated_get(dg).data; g_ = o.vertex_groups.get('Pack'); off = {v.index for v in o.data.vertices if g_ and any(g.group == g_.index and g.weight > .3 for g in v.groups)}; k = len(vs_); vs_ += [inv_@(rig.matrix_world.inverted()@o.matrix_world@v.co) for v in e.vertices]; fs_ += [tuple(i+k for i in f.vertices) for f in e.polygons if f.vertices[0] not in off]
above = BVHTree.FromPolygons(vs_, fs_)
for name in ('Pack flap', 'Traveller'):
    o = bpy.data.objects[name]; me = o.data; pack = o.vertex_groups['Pack'].index
    if not me.shape_keys: o.shape_key_add(name='Basis')
    key = o.shape_key_add(name='Flap lift', from_mix=False); key.value = 0.
    if name == 'Pack flap':
        Q = [lifted(v.co) for v in me.vertices]; need = {}              # up to Nigel's collar, not into it: one smooth dent for all layers of the flap
        for v, q in zip(me.vertices, Q):
            h = above.ray_cast(V((q.x, q.y, min(v.co.z, q.z)-.1)), V((0, 0, 1)), 4)[0]; c = (round(q.x/.12), round(q.y/.12))
            need[c] = max(need.get(c, 0.), q.z-max(v.co.z, h.z-.20) if h else 0.)
        def dent(q):
            t = w = 0.
            for i in range(-4, 5):
                for j in range(-4, 5):
                    c = (round(q.x/.12)+i, round(q.y/.12)+j)
                    if c in need: k = exp(-((q.x-c[0]*.12)**2+(q.y-c[1]*.12)**2)/.045); t += k*need[c]; w += k
            return t/w if w else 0.
        for i, q in enumerate(Q): key.data[i].co = q-V((0, 0, 1.15*dent(q)*smooth((q.z-19.8)/.6)))
    else:
        mat = {i: me.materials[f.material_index].name.split('.')[0] for f in me.polygons for i in f.vertices}
        for ids in pieces(me, [v.index for v in me.vertices if any(g.group == pack and g.weight > .5 for g in v.groups)]):
            P = [me.vertices[i].co for i in ids]; long_ = max(p.x for p in P)-min(p.x for p in P) > 4; m = mat.get(ids[0], '')
            if long_: 
                for i in ids: key.data[i].co = sunk(me.vertices[i].co)          # bag, front, lining, piping
            elif m == 'cord':
                for i in ids: key.data[i].co = lifted(me.vertices[i].co)        # strap and stitching on top of the flap
    d = key.driver_add('value').driver; v = d.variables.new(); v.name = 'f'; v.type = 'SINGLE_PROP'; v.targets[0].id = rig; v.targets[0].data_path = '["Flap"]' if name == 'Pack flap' else '["Mouth"]'; d.expression = 'f' if name == 'Pack flap' else SINK
def lerp_(a, b, t): return a+(b-a)*t
def mouth_mesh():
    x0, x1, y0, y1 = MOUTH; path = []                                  # lip line, counter-clockwise
    for cx, cy, a0 in ((x1-CORNER, y1-CORNER, 0), (x0+CORNER, y1-CORNER, 90), (x0+CORNER, y0+CORNER, 180), (x1-CORNER, y0+CORNER, 270)):
        for k in range(9): a = radians(a0+90*k/8); path.append((V((cx+CORNER*cos(a), cy+CORNER*sin(a), 0)), V((cos(a), sin(a), 0))))
    full = []
    for (p, n), (q, m) in zip(path, path[1:]+path[:1]):
        k = max(1, int((q-p).length/.16)); full += [(p.lerp(q, j/k), n.lerp(m, j/k).normalized()) for j in range(k)]
    prof = [(.10, -1.0, 0), (.105, -.6, 0), (.11, -.16, 0)]+[(LIP*cos(radians(a)), LIP*sin(radians(a)), 1) for a in range(-40, 221, 26)]+[(-.075, -.2, 2), (-.07, -.9, 2), (-.06, -2.2, 2), (-.06, FLOOR+.1-19.42, 2)]      # outer wall, rolled lip, inside
    vs, fs, ms = [], [], []; n_ = len(full); k_ = len(prof)
    for i, (p, n) in enumerate(full):
        for a, z, _ in prof: vs.append(p+n*a+V((0, 0, lip_z(p.x, p.y)+z+.012*sin(i*.9)*(0 if a < 0 else 1))))
    for i in range(n_):
        for j in range(k_-1): fs.append((i*k_+j, ((i+1) % n_)*k_+j, ((i+1) % n_)*k_+j+1, i*k_+j+1)); ms.append((0, 1, 2)[min(prof[j][2], prof[j+1][2]) if prof[j+1][2] == 1 or prof[j][2] == 0 else 2])
    fs.append(tuple(i*k_+k_-1 for i in range(n_))); ms.append(2)
    fm = bpy.data.objects['Pack flap'].data; under = BVHTree.FromPolygons([v.co for v in fm.vertices], [tuple(f.vertices) for f in fm.polygons]); row = []      # a curtain behind the mouth: no daylight through the bag under the flap
    for j in range(24):
        y = 1.28+j*.131; h = under.ray_cast(V((-.62, y, 19.3)), V((0, 0, 1)), 4)[0]
        if h: row.append((y, h.z+.02))
    k = len(vs); vs += [V((-.62, y, z)) for y, z in row]+[V((-.62, y, 17.9)) for y, z in row]
    for j in range(len(row)-1): fs.append((k+j, k+j+1, k+len(row)+j+1, k+len(row)+j)); ms.append(2)
    panel = len(vs); bm_ = bpy.data.objects['Traveller'].data; bag = BVHTree.FromPolygons([v.co for v in bm_.vertices], [tuple(f.vertices) for f in bm_.polygons if any(bm_.materials[f.material_index].name.startswith(n) for n in ('Russet hide',))]); K = 20      # leather panel on Nigel's side, from the lip up to the top edge of the bag
    for j in range(K):
        x = -3.30+j*(2.72/(K-1)); h = bag.ray_cast(V((x, 1.24, 22.5)), V((0, 0, -1)), 5)[0]; top_ = (h.z if h else 20.2)+.03; y = 1.47-.10*smooth((-2.95-x)/.35)
        vs += [V((x, y+.02*sin(3*x+z), z)) for z in (lerp_(18.7, top_, i/5) for i in range(6))]
    fs += [(panel+j*6+i, panel+j*6+i+1, panel+(j+1)*6+i+1, panel+(j+1)*6+i) for j in range(K-1) for i in range(5)]; ms += [0]*((K-1)*5)
    for q_, f in enumerate(fs):                                        # panel looks away from Nigel, the curtain towards the mouth
        a, b, c = (vs[i] for i in f[:3]); m_ = (b-a).cross(c-a)
        if (f[0] >= panel and m_.y < 0) or (n_*k_ <= f[0] < panel and m_.x > 0): fs[q_] = tuple(reversed(f))
    me = bpy.data.meshes.new('Pack mouth'); me.from_pydata(vs, [], fs); find = lambda s: next(m for m in bpy.data.materials if m.name.split('.')[0] == s and m.users)
    for s_ in ('Soft leather', 'Russet hide', 'Deep suede'): me.materials.append(find(s_))
    uv = me.uv_layers.new(name=bpy.data.objects['Pack flap'].data.uv_layers.active.name)
    for f, m in zip(me.polygons, ms):
        f.material_index = m; f.use_smooth = True
        for l in f.loop_indices: v = me.loops[l].vertex_index; uv.data[l].uv = ((v//k_)*.05, (v % k_)*.06)
    me.update(); o = bpy.data.objects.new('Pack mouth', me); sc.collection.objects.link(o); o.vertex_groups.new(name='Pack').add(range(len(vs)), 1., 'REPLACE'); o.shape_key_add(name='Basis'); up_ = o.shape_key_add(name='Flap lift', from_mix=False); up_.value = 0.
    mid = V(((x0+x1)/2, (y0+y1)/2, 0)); bo = bpy.data.objects['Traveller']; bg = bo.vertex_groups['Pack'].index; own = [v.index for v in bo.data.vertices if any(g.group == bg and g.weight > .5 for g in v.groups)]; cush = {}
    for c, ids in enumerate(pieces(bo.data, own)):
        X = [bo.data.vertices[i].co.x for i in ids]
        if max(X)-min(X) > 4 and len(ids) > 60: cush.update({i: c for i in ids})
    trees = [BVHTree.FromPolygons([v.co for v in bo.data.vertices], [tuple(f.vertices) for f in bo.data.polygons if cush.get(f.vertices[0]) == c]) for c in set(cush.values())]
    def hidden(q):                                                     # inside one of the closed cushions
        for t in trees:
            h = t.find_nearest(q)
            if h[0] and (q-h[0]).dot(h[1]) < -.04: return True
        return False
    basis = o.data.shape_keys.key_blocks['Basis'].data; pull = [0.]*n_
    def drawn(q, u): return V((mid.x+(q.x-mid.x)*(1-.16*u), mid.y+(q.y-mid.y)*(1-.16*u), q.z-.35*u))
    for i in range(n_):
        rim = [vs[i*k_+j] for j in range(k_-3)]
        while pull[i] < 1 and not all(hidden(drawn(q, pull[i])) for q in rim if q.z > 18.75): pull[i] += .1
    wide = [max(pull[(i+j) % n_] for j in range(-3, 4)) for i in range(n_)]; wide = [sum(wide[(i+j) % n_] for j in range(-3, 4))/7 for i in range(n_)]
    print('CHECK lip drawn in when closed: columns', sum(w > 0 for w in wide), 'of', n_, 'most', round(max(wide), 2), flush=True)
    for i in range(len(vs)):
        q = V(vs[i])
        if i < n_*k_: w = drawn(q, wide[i//k_])
        elif hidden(q): w = q
        else: w = V((q.x*.96, q.y+(.12 if i >= panel else 0), q.z-.35))
        basis[i].co = w; o.data.vertices[i].co = w
    return o
part = mouth_mesh(); part.parent = rig; part.matrix_world = bpy.data.objects['Pack flap'].matrix_world.copy(); m = part.modifiers.new('Follow pack', 'ARMATURE'); m.object = rig      # own mesh: the game export keeps it whole
d = part.data.shape_keys.key_blocks['Flap lift'].driver_add('value').driver; v = d.variables.new(); v.name = 'f'; v.type = 'SINGLE_PROP'; v.targets[0].id = rig; v.targets[0].data_path = '["Mouth"]'; d.expression = SINK
print('CHECK mouth', len(part.data.vertices), [m.name for m in part.data.materials], flush=True)
# straps and stitching on top of the flap: own part that follows the flap (the bag's own key stands still at 1 in the game, the opening is always there)
tr_ = bpy.data.objects['Traveller']; me_ = tr_.data; kb_ = me_.shape_keys.key_blocks; pg = tr_.vertex_groups['Pack'].index; cords = set()
mt_ = {i: me_.materials[f.material_index].name.split('.')[0] for f in me_.polygons for i in f.vertices}
for ids in pieces(me_, [v.index for v in me_.vertices if any(g.group == pg and g.weight > .5 for g in v.groups)]):
    X = [me_.vertices[i].co.x for i in ids]
    if mt_.get(ids[0], '') == 'cord' and max(X)-min(X) <= 4: cords |= set(ids)
bpy.ops.object.select_all(action='DESELECT'); tr_.hide_set(False); tr_.select_set(True); bpy.context.view_layer.objects.active = tr_; tr_.active_shape_key_index = 0
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='VERT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
for v_ in me_.vertices: v_.select = v_.index in cords
n0 = len(me_.vertices); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
st_ = next(o for o in bpy.context.selected_objects if o != tr_); st_.name = 'Pack flap straps'; st_.data.name = 'Pack straps'
for k_ in [k.name for k in st_.data.shape_keys.key_blocks if k.name not in ('Basis', 'Flap lift')]: st_.shape_key_remove(st_.data.shape_keys.key_blocks[k_])
st_.data.shape_keys.animation_data_clear(); d = st_.data.shape_keys.key_blocks['Flap lift'].driver_add('value').driver; v = d.variables.new(); v.name = 'f'; v.type = 'SINGLE_PROP'; v.targets[0].id = rig; v.targets[0].data_path = '["Flap"]'; d.expression = 'f'
print('CHECK straps', len(cords), 'points of', n0, 'now', len(tr_.data.vertices), len(st_.data.vertices), [k.name for k in st_.data.shape_keys.key_blocks], 'drivers left in the body', len(tr_.data.shape_keys.animation_data.drivers), flush=True); assert len(st_.data.vertices) == len(cords) and len(tr_.data.vertices) == n0-len(cords)
for a in list(bpy.data.actions):
    if a.users and any(l for l in a.layers) and a.name in ('Stand', 'Walk', 'Run', 'Jump', 'LeapL', 'LeapR', 'Slash', 'SlashBack', 'SlashDown', 'Hit', 'Sleep', 'Death', 'ClimbUp', 'ClimbDown', 'Carry', 'CarryWalk', 'CarryJump', 'PickUp', 'Throw', 'PutDown'):
        end = action(a.name); rig['Flap'] = 0.
        rig['Mouth'] = 0.
        for f in (1, end):
            for k in ('Flap', 'Mouth'): rig.keyframe_insert(data_path='["%s"]' % k, frame=f)

action('Stand'); breath = [pose(1+i) for i in range(60)]; STAND = breath[0]
tail = [b for b in order if b.startswith('Friday.')]; tip = rig.data.bones[tail[-1]].tail_local.copy(); chain = [J[n] for n in tail]+[tip]; LEN = [(b-a).length for a, b in zip(chain, chain[1:])]
rel = {n: STAND['Pack'].inverted()@STAND[n] for n in tail}; line = [rel[n]@J[n] for n in tail]+[rel[tail[-1]]@tip]                 # the hanging tail in the pack's space
inside = [V((.9, 3.0, 15.6)), V((-.2, 3.0, 17.2)), V((-1.3, 2.9, 19.0)), V((-2.0, 2.8, 20.2))]                                   # and where it goes
path = inside+line; cum = [0.]
for a, b in zip(path, path[1:]): cum.append(cum[-1]+(b-a).length)
def along(s):
    s = max(0., min(cum[-1], s)); i = max(k for k in range(len(cum)-1) if cum[k] <= s); u = (s-cum[i])/(cum[i+1]-cum[i]); return path[i].lerp(path[i+1], u)
seq = []
for t in range(LENGTH+1):
    c = lambda *k: curve(t, k)
    m = {k: v.copy() for k, v in breath[t % 60].items()}; on = smooth(t/24)*smooth((LENGTH-t)/24)
    sway = sin(t*tau/240-.4)*on; b2 = sin(t*tau/120)*on
    # weight from one leg to the other, chest and head live on top; feet stay where they are (the hips move only a little)
    hips = T((.42*sway, 0, -.12*abs(sway)))@about(J['Hips'], R(0, 1.6*sway, 2.0*sway))@m['Hips']; legs = {n: m[n] for n in order if n.startswith(('Thigh', 'Shin', 'Boot'))}
    turn = c((40, 0), (72, 8), (100, 8), (130, -4), (NOTICE, 0), (NOTICE+22, -50), (NOTICE+34, -56), (TURNBACK-6, -56), (TURNBACK+24, 6), (410, 10), (440, 0)); back = c((NOTICE, 0), (NOTICE+26, -13), (TURNBACK-4, -13), (TURNBACK+22, 0))
    nod = c((60, 0), (80, -4), (110, 0), (NOTICE+6, 0), (NOTICE+30, 9), (NOTICE+60, 7), (TURNBACK, 9), (TURNBACK+24, -2), (430, 0)); lean = c((NOTICE, 0), (NOTICE+30, 5), (TURNBACK, 5), (TURNBACK+24, 0))
    chest = about(J['Body'], R(.8*b2, -1.4*sway-lean*.3, back-1.5*sway)); new = {'Hips': hips}; delta = hips@m['Hips'].inverted()
    for n in order:
        if n in new or n in legs or n == 'Load base': continue
        new[n] = (new[up[n]]@m[up[n]].inverted()@m[n]) if up[n] else m[n]
        if n == 'Body': new[n] = new[n]@chest
        if n == 'Head': new[n] = new[n]@about(J['Head'], R(nod+1.2*b2, lean+1.*sway, turn-back))
        if n in ('Fringe', 'Nape'): new[n] = new[n]@about(J[n], R(0, 0, 0))
    new['Load base'] = m['Load base']
    for side in ('.L', '.R'):                                           # legs: same boots, knees follow
        H, K, A = (J[x+side] for x in ('Thigh', 'Shin', 'Boot')); h = hips@H; foot = m['Boot'+side]@A; l1, l2 = (K-H).length, (A-K).length; d = foot-h; r = min(d.length, l1+l2-.0005); d.normalize()
        pole = (m['Shin'+side]@K)-(m['Thigh'+side]@H); pole = pole+V((0, -.02, 0)); pole = (pole-d*pole.dot(d)).normalized(); x = (l1*l1-l2*l2+r*r)/(2*r); k = h+d*x+pole*sqrt(max(1e-6, l1*l1-x*x))
        aim = lambda p, q, a, b: T(a)@(q-p).rotation_difference(b-a).to_matrix().to_4x4()@T(-p)
        new['Thigh'+side] = aim(H, K, h, k); new['Shin'+side] = aim(K, A, k, foot); new['Boot'+side] = m['Boot'+side]
    # tail: a wiggle, then it slides along its own line into the pack, later back out
    gone = c((TAIL_IN, 0), (TAIL_IN+8, -.05), (TAIL_IN+26, 1), (TAIL_OUT, 1), (TAIL_OUT+16, -.04), (TAIL_OUT+24, 0)); s0 = cum[len(inside)]; total = sum(LEN)
    if gone > .001 or gone < -.001:
        pts = []; s = s0-gone*(total+.9)
        for L in [0.]+LEN: s += L; pts.append(along(s) if s < cum[-1] else line[-1]+(line[-1]-line[-2]).normalized()*(s-cum[-1]))
        wig = (sin(t*.75)*.35*smooth((t-TAIL_IN+10)/8)*smooth((TAIL_IN+14-t)/10)+sin(t*.6)*.4*smooth((t-TAIL_OUT-10)/6)*smooth((TAIL_OUT+44-t)/22))
        for i, n in enumerate(tail):
            a, b = pts[i], pts[i+1]; q = (chain[i+1]-chain[i]).rotation_difference(b-a).to_matrix().to_4x4(); new[n] = new['Pack']@T(a+V((0, wig*i*.12, 0)))@q@T(-chain[i])
    elif TAIL_OUT+24 <= t < TAIL_OUT+50:
        for i, n in enumerate(tail): new[n] = new[n]@about(J[n], R(0, 0, 0))
    seq.append(new)
act = bpy.data.actions.new('Idle'); act.use_fake_user = True; rig.animation_data.action = act; last = {}
props = [k for k in ('Flinch', 'Rest', 'LoadVisible', 'DropletsVisible', 'Ear sweep', 'Sleeve lift.L', 'Sleeve lift.R', 'Determined', 'Gasp', 'Palm support', 'Grip', 'Flap', 'Mouth') if k in rig]
blinks = (30, 150, 206, NOTICE+8, NOTICE+70, TURNBACK+8, 430)
for t, m in enumerate(seq):
    for n in order:
        rest = rig.data.bones[n].matrix_local; b = rest.inverted()@(m[up[n]].inverted()@m[n] if up[n] else m[n])@rest; q = b.to_quaternion()
        if n in last: q.make_compatible(last[n])
        last[n] = q.copy(); p = rig.pose.bones[n]; p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = q; p.location = b.translation
        for x in ('location', 'rotation_quaternion'): p.keyframe_insert(data_path=x, frame=t+1)
    jig = .10*sin(t*.5)*smooth((t-IN-20)/20)*smooth((OUT-t)/20)
    val = {'Flinch': max([max(0., 1-abs(t-k-2.5)/2.8) for k in blinks]+[0.]), 'Mouth': smooth((t-TAIL_IN+12)/22)*smooth((TAIL_OUT+50-t)/24),      # opens once, closes once
           'Flap': curve(t, [(TAIL_IN-14, 0), (TAIL_IN+6, .24), (IN-4, .24), (HAND2, .42), (EYES, .58), (EYES+10, .95), (SLIP+8, .84), (CHIN, 1.), (OUT-2, 1.), (OUT+26, .24), (TAIL_OUT+24, .24), (TAIL_OUT+48, 0)])+jig*.3}
    for k in props: rig[k] = float(val.get(k, 0.)); rig.keyframe_insert(data_path='["%s"]' % k, frame=t+1)
print('CHECK Idle', len(seq), 'start / end off Stand', max(max(abs(x) for row in seq[i][n]-STAND[n] for x in row) for i in (0, -1) for n in order), flush=True)
action('Stand'); sc.frame_start = 1; sc.frame_end = 217; sc.frame_set(1)
if '--no-export' not in sys.argv:
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = rig
    for o in sc.objects:
        if o == rig or (o.type == 'MESH' and o.parent == rig and o.name != 'Carried barrel' and not o.name.startswith('Hit fleck')): o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(out/'Nigel.glb'), export_format='GLB', use_selection=True, export_animations=True, export_frame_range=False, export_force_sampling=True, export_anim_slide_to_zero=True)
    copyfile(src.parent/'SlashArc.glb', out/'SlashArc.glb')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Nigel.blend'), compress=True); print('DONE', out, flush=True)
