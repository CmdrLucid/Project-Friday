"""The Duke of Mercator, thinned, rig and clips on the shapes of duke.py: Stand (240 frames: breath + blink, his LEFT FIST ON THE HIP behind the rapier as in the official drawing, user 2026-12-23) and
Walk (Nigel's, lib/nigelwalk.py, 60 fps loop).  The left fist stays on the hip while he walks: a swinging arm would strike the cup of the rapier, and it suits him.  Blender 5.2, factory startup.
-- --preview = pictures (R_VIEWS=front,side,back,left,hand,face  R_STEP=n  R_STAND=0,57,.. = frames of Stand), -- --check = numbers only.
Writes duke/walk01/Duke.blend and the game file game/near/duke/Duke.glb."""
import os
import sys
from pathlib import Path
from math import sin, cos, sqrt, pi, tau, radians, degrees
import bpy
import numpy as np
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import duke as model
import old_man as om
from joints import check_arm
from nigelwalk import NigelWalk, align, joint, pivot, step
sculpt, pk = model.sculpt, model.pk

out = model.out/'walk01'
file = pk.base/'game/near/duke/Duke.glb'
out.mkdir(parents=True, exist_ok=True)
file.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

model.build()
k = model.HEIGHT/max(V(v).z for v in sculpt.mesh.coords)
man = om.finish('Duke', k)

# ---- fewer triangles where the surface is flat (colours sit in the texture coordinates); striped cloth keeps its rows
THIN = {'Hair': .30, 'Head': .55, 'Arm1': .60, 'Arm-1': .60, 'Rapier': .50, 'Boot1': .70, 'Boot-1': .70}
bpy.context.view_layer.objects.active = man
before = sum(len(p.vertices)-2 for p in man.data.polygons)
for g, share in THIN.items():
    i = man.vertex_groups[g].index
    own = {v.index for v in man.data.vertices if v.groups and v.groups[0].group == i}
    total = sum(len(p.vertices)-2 for p in man.data.polygons)
    part = sum(len(p.vertices)-2 for p in man.data.polygons if p.vertices[0] in own)
    m = man.modifiers.new('Thin', 'DECIMATE')
    m.vertex_group, m.vertex_group_factor, m.use_collapse_triangulate = g, 1000, True
    m.ratio = 1-part*(1-share)/total
    bpy.ops.object.modifier_apply(modifier=m.name)
count = {}
for p in man.data.polygons:
    g = man.vertex_groups[man.data.vertices[p.vertices[0]].groups[0].group].name; count[g] = count.get(g, 0)+len(p.vertices)-2
print('triangles', before, '->', sum(count.values()), count, flush=True)

T = M.Translation
def rx(a): return M.Rotation(a, 4, 'X')
def ry(a): return M.Rotation(a, 4, 'Y')
def rz(a): return M.Rotation(a, 4, 'Z')
UP = model.LIFT
def P(x, y, z): return V((x, y, z+UP))*k                  # a point in the heights of duke.py's upper body

# ---- joints --------------------------------------------------------------------------------------------------
sides = {'.L': 1, '.R': -1}
hipc, waist, neck = P(0, .5, 10.2), P(0, .5, 12.6), P(0, .2, 20.2)
legs = {n: (V((1.74*s, .52, 16.3))*k, V((2.1*s, .06+.22*s, 9.9))*k, V((2.39*s, .45+.48*s, 3.7))*k) for n, s in sides.items()}
arm = {n: [P(*q) for q in model.ARMS[s]] for n, s in sides.items()}
root = P(4.35, -2.35, 11.7)                               # where the rapier hangs

data = bpy.data.armatures.new('Duke')
rig = bpy.data.objects.new('DukeRig', data)
sc.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')


def bone(name, a, b, parent=None):
    e = data.edit_bones.new(name)
    e.head, e.tail = a, b
    if parent:
        e.parent = data.edit_bones[parent]


bone('Hips', hipc, waist)
bone('Chest', waist, neck, 'Hips')
bone('Head', neck, neck+V((0, -1, 7))*k, 'Chest')
bone('Lids', neck+V((0, -3, 4))*k, neck+V((0, -4, 4))*k, 'Head')
bone('Rapier', root, root+V((2.4, 3, -9.2))*k, 'Hips')
for n, (H, K, A) in legs.items():
    bone('Thigh'+n, H, K, 'Hips'); bone('Shin'+n, K, A, 'Thigh'+n); bone('Foot'+n, A, A+V((0, -4, -2))*k, 'Shin'+n)
    S, E, W = arm[n]
    bone('Upper'+n, S, E, 'Chest'); bone('Fore'+n, E, W, 'Upper'+n); bone('Hand'+n, W, W+model.HANDS[sides[n]][0]*2.5*k, 'Fore'+n)
bpy.ops.object.mode_set(mode='OBJECT')


# ---- skin ----------------------------------------------------------------------------------------------------
def along(p, a, b):
    d = b-a
    return (p-a).dot(d)/d.length_squared


def skin(group, p):
    z = p.z/k; b = z-UP                                    # b = height in the numbers of the upper body
    if group in ('Lids', 'Head', 'Rapier'):
        return {group: 1}
    if group == 'Hair':
        return {'Head': 1}
    if group == 'Neck':
        w = step(19.2, 21.0, b)
        return {'Chest': 1-w, 'Head': w}
    if group == 'Coat':
        w = step(11.9, 15.5, b)
        return {'Chest': w, 'Hips': 1-w}
    if group in ('Belt', 'Pelvis'):
        return {'Hips': 1}
    n = '.R' if group.endswith('-1') else '.L'
    if group.startswith('Boot'):
        w = step(3.0, 5.0, z)
        return {'Foot'+n: 1-w, 'Shin'+n: w}
    if group.startswith('Trousers'):
        hip = step(14.6, 16.4, z); shin = 1-step(8.7, 11.1, z)
        return {'Hips': hip, 'Thigh'+n: (1-hip)*(1-shin), 'Shin'+n: (1-hip)*shin}
    S, E, W = arm[n]
    if group.startswith('Puff'):
        w = step(-.45, .15, along(p, S, E))
        return {'Chest': 1-w, 'Upper'+n: w}
    if group.startswith('Arm'):
        fore = step(-.26, .28, along(p, E, W)) if along(p, S, E) > .6 else 0
        hand = step(.86, 1.02, along(p, E, W))
        return {'Upper'+n: 1-fore, 'Fore'+n: fore*(1-hand), 'Hand'+n: fore*hand}
    raise KeyError(group)


old = {g.index: g.name for g in man.vertex_groups}
kind = [old[v.groups[0].group] for v in man.data.vertices]
weights = [skin(g, v.co) for g, v in zip(kind, man.data.vertices)]
man.vertex_groups.clear()
made = {b.name: man.vertex_groups.new(name=b.name) for b in data.bones}
for i, w in enumerate(weights):
    total = sum(w.values())
    for name, x in w.items():
        if x > .0005:
            made[name].add([i], x/total, 'REPLACE')
man.parent = rig
man.modifiers.new('Pose', 'ARMATURE').object = rig

# ---- motion --------------------------------------------------------------------------------------------------
soles = {n: [v.co-legs[n][2] for v, g in zip(man.data.vertices, kind) if g == 'Boot%d' % s and v.co.z < 1.2*k] for n, s in sides.items()}
w = NigelWalk(pk.base/'game/near/nigel_study/charm01/Nigel.glb', legs, soles, k)
CYCLE, rate = w.CYCLE, w.rate

# the fist on the hip, behind the cup of the rapier: wrist, pole of the elbow, knuckles, thumb
WRIST = P(*[float(q) for q in os.environ.get('D_WRIST', '6.35,1.3,12.1').split(',')])
POLE = V((1, .62, .1))
KNUCK = V((-.50, -.22, -.84)).normalized()
THUMB = V((.12, -1, .1))
THUMB = (THUMB-KNUCK*THUMB.dot(KNUCK)).normalized()


def frame(a, b):
    c = a.cross(b)
    return M((a, b, c)).transposed()


def hip_arm(mat, chest, hips):
    """left arm: the shoulder follows the chest, the fist stays where it rests on the hip"""
    n = '.L'; S, E, W = arm[n]
    sh, wr = chest@S, hips@WRIST
    r = hips.to_3x3()
    el = joint(sh, wr, (E-S).length, (W-E).length, r@POLE)
    up = align(S, E, sh, el)
    kn, th = model.HANDS[1][:2]
    hand = (r@frame(KNUCK, THUMB))@frame(kn, th).transposed()
    fo = (up.to_3x3()@(W-E)).rotation_difference(wr-el).to_matrix()@up.to_3x3()
    # half of the wrist's turn goes into the forearm, so that no skin is wrung
    q = (hand@fo.transposed()).to_quaternion(); axis = (wr-el).normalized()
    roll = 2*np.arctan2(V((q.x, q.y, q.z)).dot(axis), q.w); roll = (roll+pi) % tau-pi
    fo = M.Rotation(roll*.5, 3, axis)@fo
    mat['Upper'+n] = up
    mat['Fore'+n] = T(el)@fo.to_4x4()@T(-E)
    mat['Hand'+n] = T(wr)@hand.to_4x4()@T(-W)


REST = 240                                                # one quiet breath, 4 s
BLINKS = (58, 171, 184)


def lids(f):
    return max(max(0, min(1, (f-b+4)/3)) if f < b else 1-step(b+1, b+7, f) for b in BLINKS)


def breathe(f):
    mat = {b.name: M.Identity(4) for b in data.bones}
    t = (f % REST)/REST
    b = step(0, .4, t)-step(.42, 1, t)
    body = pivot(waist, rx(-.024*b))
    up = T(V((0, 0, .12*b))*k)@body
    head = T(up@neck-neck)@pivot(neck, rx(.010*sin(tau*t-.8)+.010*sin(.8))@rz(.014*sin(tau*t)))
    mat['Chest'], mat['Head'] = body, head
    mat['Lids'] = head@T(-pk.LID_OPEN*model.HEAD*k*lids(f % REST))
    S, E, W = arm['.R']
    mat['Upper.R'] = up@pivot(S, rx(.020*b))
    mat['Fore.R'] = mat['Hand.R'] = mat['Upper.R']@pivot(E, rx(.012*b))
    hip_arm(mat, up, M.Identity(4))
    return mat


def walking(f):
    m = w.moves[f % CYCLE]
    a = tau*(f-w.first)/CYCLE                             # 0 = the left foot is farthest in front
    hips = w.hips(f)
    body = T(hips@waist)@w.turned(m, 'Body')@T(-waist)
    head = T(body@neck)@w.turned(m, 'Head')@T(-neck)
    mat = {'Hips': hips, 'Chest': body, 'Head': head, 'Lids': head}
    mat['Rapier'] = hips@pivot(root, rx(.05*sin(a-.6))@ry(.03*sin(2*a-.9)))      # hangs on its belt and follows late
    for n in sides:
        mat.update(w.leg(n, f, hips))
    hip_arm(mat, body, hips)
    n = '.R'; S, E, W = arm[n]
    u, v = w.arm(n, f, .16)
    sh = body@S; el = sh+u*(E-S).length; wr = el+v*(W-E).length
    q1 = body.to_3x3()
    up = (q1@(E-S)).rotation_difference(u).to_matrix()@q1
    fo = (up@(W-E)).rotation_difference(v).to_matrix()@up
    mat['Upper'+n] = T(sh)@up.to_4x4()@T(-S)
    mat['Fore'+n] = T(el)@fo.to_4x4()@T(-E)
    mat['Hand'+n] = mat['Fore'+n]@pivot(W, M.Rotation(radians(6)*sin(a+pi-.9), 4, model.HANDS[-1][1]))
    return mat


sc.render.fps = 60; sc.frame_start = 1; sc.frame_end = CYCLE
clips = {}
for name, count, pose in (('Stand', REST, breathe), ('Walk', CYCLE, walking)):
    if rig.animation_data:
        rig.animation_data.action = None
    for f in range(count+1):
        m = pose(f)
        for pb in rig.pose.bones:
            rest = pb.bone.matrix_local
            rel = m[pb.name] if not pb.parent else m[pb.parent.name].inverted()@m[pb.name]
            local = rest.inverted()@rel@rest
            q = local.to_quaternion()
            pb.rotation_mode = 'QUATERNION'
            if f:
                q.make_compatible(pb.rotation_quaternion)
            pb.rotation_quaternion = q; pb.location = local.to_translation()
            for prop in ('location', 'rotation_quaternion'):
                pb.keyframe_insert(data_path=prop, frame=f+1)
    act = rig.animation_data.action
    act.name = name; act.use_fake_user = True
    clips[name] = act


def show(name, f):
    rig.animation_data.action = clips[name]
    sc.frame_set(f)


def skinned(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    a = np.empty(3*len(e.data.vertices)); e.data.vertices.foreach_get('co', a)
    return a.reshape(-1, 3)


# ---- measure -------------------------------------------------------------------------------------------------
rest = np.array([v.co for v in man.data.vertices])
print('height %.3f (Nigel x %.3f), lowest %.4f' % (rest[:, 2].max(), rest[:, 2].max()/model.NIGEL_HEIGHT, rest[:, 2].min()))
edges = np.array([e.vertices[:] for e in man.data.edges])
long_ = np.linalg.norm(rest[edges[:, 0]]-rest[edges[:, 1]], axis=1)
kinds = np.array(kind)
faces = [tuple(f.vertices) for f in man.data.polygons]
cloth = [f for f in faces if all(kind[i] in ('Coat', 'Belt', 'Pelvis', 'Trousers1', 'Trousers-1') for i in f)]
sword = [f for f in faces if all(kind[i] == 'Rapier' for i in f)]


def depth(p, group, what, every=5):
    """how deep points of a group sit in cloth or rapier (model units), by three votes"""
    tree = BVHTree.FromPolygons([V(q) for q in p], what); deep = 0; n = 0
    for i in np.where(kinds == group)[0][::every]:
        q = V(p[i]); votes = 0
        for d in (V((1, .013, .007)), V((-.02, -1, .011)), V((.013, .017, 1))):
            d = d.normalized(); hits = 0; o = q.copy()
            while hits < 60:
                h = tree.ray_cast(o, d)
                if h[0] is None:
                    break
                hits += 1; o = h[0]+d*.005
            votes += hits % 2
        if votes >= 2:
            n += 1; deep = max(deep, tree.find_nearest(q)[3]/k)
    return deep, n


faults, bends, track, worst_in = [], [], [], {}
for name, frames in (('Stand', (1, 97, 171)), ('Walk', range(1, CYCLE+2))):
    for f in frames:
        show(name, f)
        p = skinned(man)
        mt = {b.name: b.matrix@b.bone.matrix_local.inverted() for b in rig.pose.bones}
        ahead = mt['Chest'].to_3x3()@V((0, -1, 0))
        for n, s in sides.items():
            S, E, W = arm[n]; h = mt['Hand'+n].to_3x3()
            args = (mt['Upper'+n]@S, mt['Fore'+n]@E, mt['Hand'+n]@W, h@model.HANDS[s][0], h@model.HANDS[s][1], ahead)
            bad = check_arm('%s %d%s' % (name, f, n), s, *args, stop=False, quiet=f > 1)
            faults += ['%s %d%s %s' % (name, f, n, b) for b in bad]
        e = np.linalg.norm(p[edges[:, 0]]-p[edges[:, 1]], axis=1)
        st = np.where(long_ > .25*k, e/np.maximum(long_, 1e-6), 1); i = int(st.argmax())
        if name == 'Walk':
            knees = [degrees((mt['Shin'+n]@legs[n][1]-mt['Thigh'+n]@legs[n][0]).angle(mt['Foot'+n]@legs[n][2]-mt['Shin'+n]@legs[n][1])) for n in sides]
            track.append(dict(L=p[kinds == 'Boot1'], R=p[kinds == 'Boot-1'], man=p, knees=knees))
        if name == 'Stand' or f % 6 == 1:
            for g, what, t in (('Arm1', cloth, 'left arm in the clothes'), ('Arm-1', cloth, 'right arm in the clothes'), ('Arm1', sword, 'left arm in the rapier'),
                               ('Trousers1', [q for q in cloth if kind[q[0]] == 'Coat'], ''), ('Boot1', sword, 'left shoe in the rapier'), ('Trousers1', sword, 'left leg in the rapier')):
                if t:
                    worst_in[name, t] = max(worst_in.get((name, t), (0, 0, 0)), (*depth(p, g, what), f))
            worst_in[name, 'stretch'] = max(worst_in.get((name, 'stretch'), (0, '', 0)), (round(float(st[i]), 2), kind[edges[i][0]], f))
print('unnatural arms:', len(faults), faults[:6] or 'none')
for q, x in worst_in.items():
    print(' ', q, x)
low = [min(t['L'][:, 2].min(), t['R'][:, 2].min()) for t in track]
print('floor: shoes %.3f..%.3f' % (min(low), max(low)))


def slide(key):
    worst = 0
    for a, b in zip(track, track[1:]):
        i = np.where(np.maximum(a[key][:, 2], b[key][:, 2]) < .06*k)[0]
        if len(i):
            worst = max(worst, np.abs(b[key][i, 1]-a[key][i, 1]-rate/CYCLE).min())
    return worst


print('ground speed %.3f per frame; largest slip left %.3f right %.3f' % (rate/CYCLE, slide('L'), slide('R')))
print('knee bend %.0f..%.0f' % (min(min(t['knees']) for t in track), max(max(t['knees']) for t in track)))
print('loop error', float(abs(track[0]['man']-track[-1]['man']).max()), flush=True)

# ---- save ----------------------------------------------------------------------------------------------------
rig['ground_units_per_second'] = rate/CYCLE*60
show('Stand', 1)
for o in bpy.data.objects:
    o.select_set(o in (rig, man))
bpy.context.view_layer.objects.active = rig
if '--check' not in sys.argv:
    bpy.ops.export_scene.gltf(filepath=str(file), export_format='GLB', use_selection=True, export_animations=True, export_frame_range=False, export_force_sampling=True,
                              export_anim_slide_to_zero=True, export_vertex_color='NONE', export_image_format='AUTO', export_extras=True)
    print(file, file.stat().st_size, 'bytes', flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Duke.blend'), compress=True)

if '--preview' in sys.argv:
    dest = Path(os.environ.get('R_OUT', out/'frames')); dest.mkdir(parents=True, exist_ok=True)
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = int(os.environ.get('R_SAMPLES', '6')); sc.cycles.use_denoising = True
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.world = bpy.data.worlds.new('Studio'); sc.world.color = (.54, .48, .442)
    bpy.ops.mesh.primitive_plane_add(size=1700, location=(0, 0, -.05))
    m = bpy.data.materials.new('Limestone')
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.51, .449, .392, 1)
    bpy.context.object.data.materials.append(m)
    for p, e, r, c in [((-32, -45, 60), 39600, 37, (1, .82, .67)), ((39, -28, 36), 21300, 31, (.68, .83, 1)), ((14, 26, 54), 49700, 24, (1, .88, .67))]:
        bpy.ops.object.light_add(type='AREA', location=p); l = bpy.context.object
        l.data.energy = e; l.data.size = r; l.data.color = c
        l.rotation_euler = (V((0, 0, 17))-l.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.ops.object.camera_add(); cam = sc.camera = bpy.context.object
    cam.data.type = 'ORTHO'
    sc.render.resolution_x, sc.render.resolution_y = [int(v) for v in os.environ.get('R_SIZE', '420x520').split('x')]
    # azimuth, height, scale, focus
    views = {'front': (-22, 14, 42, (0, 0, 17.2)), 'side': (-90, 6, 42, (0, 0, 17.2)), 'back': (150, 18, 42, (0, 0, 17.2)), 'left': (80, 8, 42, (0, 0, 17.2)), 'straight': (0, 6, 42, (0, 0, 17.2)),
             'hand': (25, 10, 17, (4.5, 0, 19)), 'handside': (85, 12, 17, (4.5, 0, 19)), 'handback': (150, 20, 17, (4.5, 0, 19)), 'handtop': (50, 50, 17, (4.5, 0, 19)), 'face': (0, 6, 14, (0, -1, 30.4)), 'right': (-40, 5, 17, (-5, 0, 18))}
    for view in os.environ.get('R_VIEWS', 'front,side,back,left').split(','):
        a, e, size, look = views[view]; a, e, look = radians(a), radians(e), V(look)
        cam.data.ortho_scale = size
        cam.location = look+V((sin(a)*cos(e), -cos(a)*cos(e), sin(e)))*120
        cam.rotation_euler = (look-cam.location).to_track_quat('-Z', 'Y').to_euler()
        for f in ([int(v) for v in os.environ['R_STAND'].split(',')] if 'R_STAND' in os.environ else range(0, CYCLE, int(os.environ.get('R_STEP', '6')))):
            show('Stand' if 'R_STAND' in os.environ else 'Walk', f+1)
            sc.render.filepath = str(dest/('%s_%03d.png' % (view, f)))
            bpy.ops.render.render(write_still=True)
    print('pictures in', dest, flush=True)
