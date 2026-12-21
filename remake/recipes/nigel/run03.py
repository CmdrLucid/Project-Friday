"""Longer in-place run for Massan. Open shoulder02/Nigel.blend in Blender 5.2."""
from math import cos, sin, tau, radians, sqrt, floor
from pathlib import Path
import bpy
from mathutils import Matrix as M, Vector as V

sc = bpy.context.scene
source = Path(bpy.data.filepath)
assert source.parent.name == 'shoulder02'
out = source.parent.parent / 'run03'
out.mkdir(parents=True, exist_ok=True)
rig = next(o for o in sc.objects if o.type == 'ARMATURE')
parts = [o for o in sc.objects if o.type == 'MESH' and o.parent == rig
         and o.name != 'Carried barrel' and not o.name.startswith('Hit fleck')]
mesh = max(parts, key=lambda o: len(o.data.vertices))
T = M.Translation
sides = ((1, '.L'), (-1, '.R'))


def action(name):
    ad = rig.animation_data
    ad.action = bpy.data.actions[name]
    ad.action_slot = ad.action.slots[0]


def pose(frame):
    sc.frame_set(frame)
    return {p.name: p.matrix @ p.bone.matrix_local.inverted() for p in rig.pose.bones}


def joint(n):
    return rig.data.bones[n].head_local.copy()


def aim(p, q, a, b):
    return T(a) @ (q-p).rotation_difference(b-a).to_matrix().to_4x4() @ T(-p)


def key(m, n, frame):
    pb = rig.pose.bones[n]
    rest = pb.bone.matrix_local
    rel = m[pb.parent.name].inverted() @ m[n] if pb.parent else m[n]
    local = rest.inverted() @ rel @ rest
    q = local.to_quaternion()
    if n in last:
        q.make_compatible(last[n])
    last[n] = q.copy()
    pb.rotation_quaternion = q
    pb.location = local.translation
    for prop in ('location', 'rotation_quaternion'):
        pb.keyframe_insert(data_path=prop, frame=frame)


def spline(values, t):
    j = floor(t)
    u = t-j
    a, b, c, d = (values[i % len(values)] for i in range(j-1, j+3))
    return b+.5*u*((c-a)+u*(2*a-5*b+4*c-d+u*(3*(b-c)+d-a)))


action('Run')
assert tuple(bpy.data.actions['Run'].frame_range) == (1, 33)
poses = [pose(i) for i in range(1, 34)]
# A step covers 20 units over 16 animation frames. The original upper body,
# arms, belt, pack and tail keep their individual offsets and timing.
step = 20.0
pitch = [-11, -1, 0, 3, 21, 47, 64, 75, 82, 84, 79, 67, 45, 17, -4, -15]
travel = [-4.15, -2.12, .32, 2.67, 4.12, 4.65, 5.83, 7.32,
          7.95, 7.29, 5.49, 2.78, -.55, -3.86, -6.19, -5.93]
lift = [0, 0, 0, 0, 0, 0, .85, 2.01, 2.95, 3.35, 3.24, 2.85, 3.04, 3.49, 3.03, 1.53]
drop = [.39, .16, 0, .05, .18, .23, .18, .37]
soles = {side: [v.co.copy()-joint('Boot'+side) for v in mesh.data.vertices
                if v.co.z < .93 and v.co.x*s > 0] for s, side in sides}


def height(side, angle):
    rot = M.Rotation(angle, 3, 'X')
    return -min((rot @ p).z for p in soles[side])


def ankle(side, t):
    a = radians(spline(pitch, t))
    z = height(side, a)
    yaw = -.16
    x = 1.70
    if t <= 5:
        # Roll heel to toe without sliding. Integrate the current sole radius
        # through the change in pitch to obtain the ankle's horizontal offset.
        origin = radians(pitch[0])
        da = (a-origin)/24
        roll = da*sum(height(side, origin+(k+.5)*da) for k in range(24))
        y = travel[0]+step*t/8-roll*cos(yaw)
        x += roll*sin(yaw)
    else:
        # Unwind the lateral shift of the toe pivot during recovery.
        x = spline([1.7,1.63,1.61,1.59,1.43,1.12,1.23,1.51,
                    1.81,1.98,2.01,2.0,1.98,1.95,1.88,1.79],t)
        y = spline(travel, t)
        z += max(0, spline(lift, t))
    return a, x, y, z


last = {}
for i, m in enumerate(poses):
    t = i*.5
    m['Hips'] = T((0, 0, -spline(drop, t))) @ m['Hips']
    key(m, 'Hips', i+1)
    for s, side in sides:
        u = (t+(8 if s < 0 else 0)) % 16
        b = tau*u/16
        H, K, A = [joint(n+side) for n in ('Thigh', 'Shin', 'Boot')]
        h = m['Hips'] @ H
        L, R = (K-H).length, (A-K).length
        a, x, y, z = ankle(side, u)
        swing = sin((u-5)*tau/22)**2 if u > 5 else 0
        yaw = s*(-.16+.056*swing)
        rot = M.Rotation(yaw, 4, 'Z') @ M.Rotation(a, 4, 'X')
        foot = V((s*x, y, z))
        direction = foot-h
        d = direction.length
        assert d < L+R-.025, (i, side, d-L-R)
        direction.normalize()
        pole = V((s*(.12+.05*sin(b+.79)), -1, 0))
        bend = (pole-direction*pole.dot(direction)).normalized()
        length = (L*L-R*R+d*d)/(2*d)
        knee = h+direction*length+bend*sqrt(max(.001,L*L-length*length))
        m['Thigh'+side] = aim(H,K,h,knee)
        m['Shin'+side] = aim(K,A,knee,foot)
        m['Boot'+side] = T(foot) @ rot @ T(-A)
        for n in ('Thigh','Shin','Boot'):
            key(m,n+side,i+1)

# Check the actual keyed transforms, including wraparound and the support foot.
for i, m in enumerate(poses):
    actual = pose(i+1)
    for s, side in sides:
        for n in ('Thigh', 'Shin', 'Boot'):
            name = n+side
            error = (actual[name] @ joint(name) - m[name] @ joint(name)).length
            assert error < .001, (i, name, error)
            if i == 32:
                assert max(abs(x-y) for a,b in zip(actual[name], poses[0][name])
                           for x,y in zip(a,b)) < .001
        n = 'Boot'+side
        z = min((actual[n] @ (joint(n)+p)).z for p in soles[side])
        assert z > -.002, (i, n, z)
        if (i+(16 if s < 0 else 0)) % 32 <= 10:
            assert abs(z) < .002, (i, n, z)
print('CHECK Run: 33 poses, ground contact and loop OK', flush=True)

action('Stand')
sc.frame_start = 1
sc.frame_end = 217
sc.frame_step = 1
sc.render.fps = 60
sc.frame_set(1)
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active = rig
for o in [rig, *parts]:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'Nigel.glb'), export_format='GLB', use_selection=True,
                          export_animations=True, export_frame_range=False,
                          export_force_sampling=True, export_anim_slide_to_zero=True)
action('Stand')
sc.frame_end = 60
sc.frame_set(1)
sc.render.filepath = str(out/'Preview_')
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Nigel.blend'), compress=True)
