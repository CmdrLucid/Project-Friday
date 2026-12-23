"""Check: which triangles of Friday cross the backpack or its flap, pass by pass, along the whole way as godot/massan.gd carries her (Nigel stands).
Open nigel_study/idle01/Nigel.blend in Blender 5.2, `-P way_check.py -- Out` (or In), after anim02.py and flap.py. Prints part, bone, count and the
mean place in her seat's space. A few dozen triangles of a wing claw or an ear are a graze nobody sees; hundreds are a fault."""
import bpy, sys
from math import *
from mathutils import Matrix as M, Vector as V, Quaternion
from mathutils.bvhtree import BVHTree
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); ASSETS = Path(bpy.data.filepath).parent.parent.parent; from peek_times import *
CL = sys.argv[-1]; sc = bpy.context.scene; nig = next(o for o in sc.objects if o.type == 'ARMATURE')
with bpy.data.libraries.load(str(ASSETS/'friday/anim02/Friday.blend')) as (s, d): d.objects = s.objects; d.actions = ['Out', 'In', 'Fly']
fr = next(o for o in d.objects if o.type == 'ARMATURE')
for o in d.objects: sc.collection.objects.link(o)
nig.animation_data.action = bpy.data.actions['Stand']; nig.animation_data.action_slot = nig.animation_data.action.slots[0]; sc.frame_set(1)
p = nig.pose.bones['Pack']; B = nig.matrix_world@p.matrix@p.bone.matrix_local.inverted(); inv = B.inverted(); dg = bpy.context.evaluated_depsgraph_get()
def keyed(o, k):                                                       # rest mesh with 'Flap lift' = k, in the pack's space
    kb = o.data.shape_keys.key_blocks; return [a.co.lerp(b.co, k) for a, b in zip(kb['Basis'].data, kb['Flap lift'].data)]
tr = bpy.data.objects['Traveller']; g = {x.index: x.name for x in tr.vertex_groups}; pk = {v.index for v in tr.data.vertices if v.groups and g[max(v.groups, key=lambda x: x.weight).group] == 'Pack'}
bag = BVHTree.FromPolygons(keyed(tr, 1.), [tuple(q.vertices) for q in tr.data.polygons if q.vertices[0] in pk and not tr.data.materials[q.material_index].name.startswith('cord')])
cords = BVHTree.FromPolygons(keyed(tr, 1.), [tuple(q.vertices) for q in tr.data.polygons if q.vertices[0] in pk and tr.data.materials[q.material_index].name.startswith('cord')])
for k_ in (0., 1.):
    pts = keyed(tr, k_); fl_ = BVHTree.FromPolygons(keyed(bpy.data.objects['Pack flap'], .10), [tuple(q.vertices) for q in bpy.data.objects['Pack flap'].data.polygons]); ids = {i for q in tr.data.polygons if q.vertices[0] in pk and tr.data.materials[q.material_index].name.startswith('cord') for i in q.vertices}; ds = sorted(fl_.find_nearest(pts[i])[3] for i in ids); print('W cords key', k_, 'distance to the flap at .10: median', round(ds[len(ds)//2], 2), 'most', round(ds[-1], 2))
import json
pf = bpy.data.objects['Pack flap']; ft = json.load(open(ASSETS/'friday/anim02/flap.json')); flaps = {}
def flapat(k):
    k = max(.10, round(k*40)/40)
    if k not in flaps: flaps[k] = BVHTree.FromPolygons(keyed(pf, k), [tuple(q.vertices) for q in pf.data.polygons])
    return flaps[k]
e = tr.evaluated_get(dg).data; body = BVHTree.FromPolygons([inv@tr.matrix_world@v.co for v in e.vertices], [tuple(q.vertices) for q in e.polygons if q.vertices[0] not in pk])
REL, END, FL, PRE, IE = 62, 100, 46, 26, 134; BODY = V((0, 0, HIPS)); AW = {'Out': V((0, -3.64, 5.0)), 'In': V((0, 7.16, 4.5))}[CL]; seat = B@(SEAT_IN if CL == 'In' else SEAT); S = .76
h = V((0, -1, 0)); side = V((-1, 0, 0)); goal = V((0, 0, 20))+side*15+h*4+V((0, 0, HIPS*S)); fromp = seat@(BODY+AW)
def bez(a, b, c, e_, t): return a*(1-t)**3+b*3*t*(1-t)**2+c*3*t*t*(1-t)+e_*t**3
def sm(x): x = min(1., max(0., x)); return x*x*(3-2*x)
def act(n, f): fr.animation_data.action = bpy.data.actions[n]; fr.animation_data.action_slot = fr.animation_data.action.slots[0]; sc.frame_set(f+1)
qs = seat.to_quaternion(); mesh = {o.name.split('.')[0]: o for o in d.objects if o.type == 'MESH'}
steps = range(30, REL+30, 2) if CL == 'Out' else range(FL-PRE, FL+IE-PRE, 2)
for t in steps:
    f = t if CL == 'Out' else REL+FL-t
    if (CL == 'Out' and t <= REL) or (CL == 'In' and t >= FL): act(CL, t if CL == 'Out' else t-FL+PRE); mw = seat.copy()
    else:
        w = (f-REL)/FL; w = w*.55+sm(w)*.45; pos = bez(fromp, fromp+side*13-h*4+V((0, 0, 2)), goal+side*6-h*7-V((0, 0, 3)), goal, w)
        look = Quaternion((0, 0, 1), radians(-90 if CL == 'Out' else 31)); q = qs.slerp(look, sm(w/.6)); c = BODY.copy()
        if CL == 'Out' and f < END: act('Out', f); c += AW
        elif CL == 'In': act('In', t-FL+PRE); c += AW
        else: act('Fly', (f-END) % 48)
        mw = M.Translation(pos)@q.to_matrix().to_4x4()@M.Scale(S, 4); mw = M.Translation(pos-mw@c+mw.translation)@mw.to_3x3().to_4x4()
    c_ = t if CL == 'Out' else t-FL+PRE; tb = ft[CL]; flap = flapat(tb[max(0, min(len(tb)-1, round(min(c_, 56 if CL == 'Out' else 999)/2)))] if c_ >= 0 else 0.)
    fr.matrix_world = mw; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); r = {}
    for n, o in mesh.items():
        m = o.evaluated_get(dg).data; P = [inv@mw@v.co for v in m.vertices]; T = BVHTree.FromPolygons(P, [tuple(q.vertices) for q in m.polygons]); gn = {x.index: x.name for x in o.vertex_groups}
        for what, tree in (('bag', bag), ('flap', flap), ('nigel', body))[:2]:
            c = {}; w_ = []
            for x, y in T.overlap(tree):
                v = o.data.vertices[m.polygons[x].vertices[0]]; q = P[v.index]
                if what != 'bag' or q.x < -3.25: k = gn[max(v.groups, key=lambda z: z.weight).group]; c[k] = c.get(k, 0)+1; w_.append(seat.inverted()@B@q)
            if c: a_ = sum(w_, V())/len(w_); r[n[6:].strip() or 'body', what] = (c, tuple(round(x, 1) for x in a_))
    print('W', CL, t, r, flush=True)
