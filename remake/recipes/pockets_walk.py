"""Pockets, rig and in-place Walk on top of the static model of pockets.py (unchanged shapes, more rings where a joint bends).
The Walk is NIGEL'S (user 2026-12-22: 'er ist immerhin noch ein Schatzjaeger, der muss fitter sein', not the old man's): read frame by frame from the
approved clip "Walk" in charm01/Nigel.glb and carried over to Pockets' own proportions: feet by the ratio of the leg lengths, hips, chest and head as turns,
both arms from Nigel's RIGHT arm (his left one makes room for the sword). Only the tail of hair is new. Blender 5.2, factory startup.
Add -- --preview for pictures (R_VIEWS=front,side,back  R_STEP=n picks fewer), -- --check for numbers only.
Writes pockets/walk01/Pockets.blend and the game file game/near/pockets/Pockets.glb with the clips Stand (240 frames: he breathes and blinks, user 2026-12-22) and Walk (60 fps loop).
"""
import os
import sys
from pathlib import Path
from math import sin, cos, sqrt, pi, tau, radians, degrees
import json
import struct
import bpy
import numpy as np
from mathutils import Vector as V, Matrix as M, Quaternion
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pockets as model
import old_man as om
from joints import check_arm
from figure_height import target_height, verify_standing_height
sculpt = model.sculpt

out = model.out/'walk01'
file = model.game/'Pockets.glb'
NIGEL = model.base/'game/near/nigel_study/charm01/Nigel.glb'
out.mkdir(parents=True, exist_ok=True)
file.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
CLEAR = .10           # how much farther out than Nigel's the elbows go

# ---- the shapes of pockets.py --------------------------------------------------------------------------------
plain = model.line


def line(c, points, axis=model.Y, n=8, k=2):
    plain(c, points, axis, n, 6 if sculpt.group.startswith('Trousers') else k)


model.line = line
sculpt.start()
model.head(); model.hair_back(); model.clothing(); model.boots(); model.arms()
k = target_height()/max(v.z for v in sculpt.mesh.coords)
man = om.finish('Pockets', k)

T = M.Translation
def rx(a): return M.Rotation(a, 4, 'X')
def ry(a): return M.Rotation(a, 4, 'Y')
def rz(a): return M.Rotation(a, 4, 'Z')
def pivot(p, r): return T(p)@r@T(-V(p))
def P(*p): return V(p)*k
def step(a, b, x):
    t = min(1, max(0, (x-a)/(b-a)))
    return t*t*(3-2*t)


# ---- joints, on the recipe's own centre lines ----------------------------------------------------------------
sides = {'.L': 1, '.R': -1}
hipc, waist, neck = P(0, .6, 10.8), P(0, .5, 13), P(0, .2, 20.6)
legs = {n: (P(2.14*s, .75, 11.4), P(2.3*s, .05+.27*s, 7.5), P(2.39*s, .45+.48*s, 3.3)) for n, s in sides.items()}
arm = {n: [q*k for q in model.ARMS[s]] for n, s in sides.items()}
tail = [P(0, 5.05, 23.7), P(0, 8.3, 21.7), P(0, 8.1, 14.6)]

data = bpy.data.armatures.new('Pockets')
rig = bpy.data.objects.new('PocketsRig', data)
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
bone('Head', neck, neck+P(0, -1, 9), 'Chest')
bone('Lids', P(0, -3, 25.6), P(0, -4, 25.6), 'Head')
bone('Tail1', tail[0], tail[1], 'Head')
bone('Tail2', tail[1], tail[2], 'Tail1')
for n, (H, K, A) in legs.items():
    bone('Thigh'+n, H, K, 'Hips'); bone('Shin'+n, K, A, 'Thigh'+n); bone('Foot'+n, A, A+P(0, -4, -2), 'Shin'+n)
    S, E, W = arm[n]
    bone('Upper'+n, S, E, 'Chest'); bone('Fore'+n, E, W, 'Upper'+n); bone('Hand'+n, W, W+model.HANDS[sides[n]][0]*2.5*k, 'Fore'+n)
bpy.ops.object.mode_set(mode='OBJECT')


# ---- skin ----------------------------------------------------------------------------------------------------
def along(p, a, b):
    d = b-a
    return (p-a).dot(d)/d.length_squared


def skin(group, p):
    z = p.z/k
    if group == 'Lids':
        return {'Lids': 1}
    if group in ('Head', 'Hair', 'Moustache'):
        return {'Head': 1}
    if group == 'Neck':
        w = step(19.8, 21.4, z)
        return {'Chest': 1-w, 'Head': w}
    if group == 'Tail':                                   # firm in the band, softer towards the tip
        y = p.y/k
        a = step(5.2, 7.6, y) if z > 21.5 else 1
        b = 1-step(16.5, 21.8, z)
        return {'Head': 1-a, 'Tail1': a*(1-b), 'Tail2': a*b}
    if group in ('Shirt', 'Waistcoat'):
        w = step(12.2, 16.5, z)
        return {'Chest': w, 'Hips': 1-w}
    if group in ('Belt', 'Pelvis'):
        return {'Hips': 1}
    n = '.R' if group.endswith('-1') else '.L'            # by name: the legs touch, a side read from x would tie points to the wrong leg
    if group.startswith('Boot'):
        w = step(2.6, 4.6, z)
        return {'Foot'+n: 1-w, 'Shin'+n: w}
    if group.startswith('Trousers'):
        hip = step(9.3, 11.5, z)
        shin = 1-step(6.3, 8.6, z)
        return {'Hips': hip, 'Thigh'+n: (1-hip)*(1-shin), 'Shin'+n: (1-hip)*shin}
    S, E, W = arm[n]
    if group.startswith('Sleeve'):
        w = step(-.3, .3, along(p, S, E))
        return {'Chest': 1-w, 'Upper'+n: w}
    if group.startswith('Arm'):
        fore = step(-.26, .28, along(p, E, W)) if along(p, S, E) > .6 else 0
        hand = step(.80, 1.06, along(p, E, W))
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

# ---- Nigel's Walk, read from his game file -------------------------------------------------------------------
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
        kind_ = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']]
        w = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
        size = np.dtype(kind_).itemsize*w; start = v.get('byteOffset', 0)+a.get('byteOffset', 0); jump = v.get('byteStride', size)
        d = np.frombuffer(self.bin, 'u1', count=jump*(a['count']-1)+size, offset=start)
        d = np.stack([d[q*jump:q*jump+size] for q in range(a['count'])]) if jump != size else d
        return d.reshape(-1).view(kind_).reshape(-1, w)

    def clip(self, name):
        a = next(x for x in self.j['animations'] if x['name'] == name)
        return [(c['target']['node'], c['target']['path'], self.read(a['samplers'][c['sampler']]['input'])[:, 0], self.read(a['samplers'][c['sampler']]['output']))
                for c in a['channels'] if c['target']['path'] in ('translation', 'rotation')]

    def pose(self, clip, t):
        over = {}
        for node, path_, times, values in clip:
            i = min(max(int(np.searchsorted(times, t, 'right'))-1, 0), len(times)-1); i2 = min(i+1, len(times)-1)
            w = 0 if i == i2 else min(1, max(0, (t-times[i])/(times[i2]-times[i])))
            p, q = values[i], values[i2]
            if path_ == 'rotation':
                p, q = Quaternion((p[3], *p[:3])), Quaternion((q[3], *q[:3]))
                over[node, path_] = p.slerp(q, w)
            else:
                over[node, path_] = V(p.tolist()).lerp(V(q.tolist()), w)
        done = {}
        def world(i):
            if i not in done:
                x = self.nodes[i]; q = x.get('rotation', (0, 0, 0, 1))
                m = M.LocRotScale(over.get((i, 'translation'), V(x.get('translation', (0, 0, 0)))), over.get((i, 'rotation'), Quaternion((q[3], *q[:3]))), V(x.get('scale', (1, 1, 1))))
                done[i] = world(self.up[i])@m if i in self.up else m
            return done[i]
        return {n: self.AXES@world(i) for n, i in self.names.items()}

    def sole(self, name):
        """vertices of one boot that touch the floor, in the space of its bone"""
        skin_ = self.j['skins'][0]; b = skin_['joints'].index(self.names[name]); got = []
        inv = M([list(q) for q in self.read(skin_['inverseBindMatrices'])[b].reshape(4, 4).T.tolist()])
        for x in self.nodes:
            if 'mesh' not in x or 'skin' not in x:
                continue
            for q in self.j['meshes'][x['mesh']]['primitives']:
                at = q['attributes']
                p, jn, w = [self.read(at[c]) for c in ('POSITION', 'JOINTS_0', 'WEIGHTS_0')]
                if w.dtype != np.dtype('<f4'):
                    w = w/np.iinfo(w.dtype).max
                got += [inv@V(v.tolist()) for v in p[((jn == b)*w).sum(1) > .95]]
        return got


nigel = Figure(NIGEL)
walk, stand = nigel.clip('Walk'), nigel.clip('Stand')
SPAN = max(c[2][-1] for c in walk)
CYCLE = round(SPAN*60)                                    # as long as Nigel's: 0.8 s
still = nigel.pose(stand, 0)
moves = [nigel.pose(walk, SPAN*f/CYCLE) for f in range(CYCLE)]
at = lambda m, b: m[b].to_translation()
nsole = {n: nigel.sole('Boot'+n) for n in sides}
floor0 = min((still['Boot'+n]@q).z for n in sides for q in nsole[n])
nsole = {n: [q for q in v if (still['Boot'+n]@q).z < floor0+1.2] for n, v in nsole.items()}
lift = {n: [min((m['Boot'+n]@q).z for q in nsole[n])-floor0 for m in moves] for n in sides}
base_ = {n: min(v) for n, v in lift.items()}
print('Nigel: %d frames, sole height over the floor left %.2f..%.2f right %.2f..%.2f' % (CYCLE, base_['.L'], max(lift['.L']), base_['.R'], max(lift['.R'])))
ratio = sum((legs[n][1]-legs[n][0]).length+(legs[n][2]-legs[n][1]).length for n in sides)/sum(
    (at(still, 'Shin'+n)-at(still, 'Thigh'+n)).length+(at(still, 'Boot'+n)-at(still, 'Shin'+n)).length for n in sides)
print('leg length, Pockets to Nigel %.3f' % ratio)
mid = sum((at(still, 'Boot'+n) for n in sides), V())/2
mymid = (legs['.L'][2]+legs['.R'][2])/2
first = min(range(CYCLE), key=lambda f: at(moves[f], 'Boot.L').y)      # left foot farthest in front
hipmid = sum((at(still, 'Thigh'+n) for n in sides), V())/2


# ---- motion --------------------------------------------------------------------------------------------------
soles = {n: [v.co-legs[n][2] for v, g in zip(man.data.vertices, kind) if g == 'Boot%d' % s and v.co.z < 1.2*k] for n, s in sides.items()}


def turned(m, b, part=1.):
    """how far a bone of Nigel is turned from his Stand"""
    q = (m[b]@still[b].inverted()).to_quaternion()
    return Quaternion().slerp(q, part).to_matrix().to_4x4()


def align(a, b, p, q):
    return T(p)@(b-a).rotation_difference(q-p).to_matrix().to_4x4()@T(-a)


def joint(a, c, l1, l2, pole):
    d = c-a; n = d.length
    assert abs(l1-l2) < n < l1+l2, ('out of reach', n/k, l1/k, l2/k)
    d.normalize()
    pole = (pole-d*d.dot(pole)).normalized()
    s = (n*n+l1*l1-l2*l2)/(2*n)
    return a+d*s+pole*sqrt(l1*l1-s*s)


# ground speed = how fast a planted foot goes back
steps = []
for f in range(CYCLE):
    for n in sides:
        if max(lift[n][f], lift[n][(f+1) % CYCLE])-base_[n] < .12:
            steps.append((at(moves[(f+1) % CYCLE], 'Boot'+n).y-at(moves[f], 'Boot'+n).y)*ratio)
rate = float(np.median(steps))*CYCLE
print('planted feet: %d samples, %.3f..%.3f per frame, median %.3f' % (len(steps), min(steps), max(steps), rate/CYCLE))



def foot(n, f):
    """ankle of Pockets as Nigel's, on his own sole"""
    m = moves[f % CYCLE]; r = turned(m, 'Boot'+n).to_3x3(); b = 'Boot'+n
    return V((legs[n][2].x+(at(m, b)-at(still, b)).x*ratio, mymid.y+(at(m, b)-mid).y*ratio,
              -min((r@q).z for q in soles[n])+(lift[n][f % CYCLE]-base_[n])*ratio))


# his boots are longer than Nigel's, so heel and toe roll differently: shift each planted foot until its lowest point goes exactly with the ground
slip = {}
for n in sides:
    down = [lift[n][f]-base_[n] < .11 for f in range(CYCLE)]
    begin = next(f for f in range(CYCLE) if down[f] and not down[f-1])
    count = next(q for q in range(CYCLE) if not down[(begin+q) % CYCLE])
    c = [0.]
    for q in range(count-1):
        f = begin+q
        t0, t1 = [turned(moves[g % CYCLE], 'Boot'+n).to_3x3() for g in (f, f+1)]
        z0, z1 = [(foot(n, f)+t0@v).z for v in soles[n]], [(foot(n, f+1)+t1@v).z for v in soles[n]]
        low = min(range(len(z0)), key=lambda i: z0[i]+z1[i]); v = soles[n][low]
        c.append(c[-1]+rate/CYCLE-((foot(n, f+1)+t1@v).y-(foot(n, f)+t0@v).y))
    middle = c[count//2]
    c = [x-middle for x in c]
    full = [0.]*CYCLE
    for q in range(CYCLE):
        full[(begin+q) % CYCLE] = c[q] if q < count else c[-1]+(c[0]-c[-1])*step(0, 1, (q-count+1)/(CYCLE-count+1))
    slip[n] = full
    print('foot', n, 'planted %d of %d frames, shifted %.2f..%.2f' % (count, CYCLE, min(full)/k, max(full)/k))


def slack(up):
    """how much leg is left over in the most stretched frame when the hips are carried higher by up"""
    left = 9e9
    for f in range(CYCLE):
        m = moves[f]
        way = (sum((at(m, 'Thigh'+n) for n in sides), V())/2-hipmid)*ratio+V((0, 0, up))
        hips = T(way)@pivot((legs['.L'][0]+legs['.R'][0])/2, turned(m, 'Hips'))
        for n, (H, K, A) in legs.items():
            left = min(left, (K-H).length+(A-K).length-(foot(n, f)+V((0, slip[n][f], 0))-hips@H).length)
    return left


rise = 0.                                                 # with his short legs he would walk crouched: carry the hips as high as the longest step allows
while slack(rise+.01*k) > .06*k:
    rise += .01*k
print('hips carried %.2f higher' % (rise/k))


REST = 240                                                # one quiet breath, 4 s
BLINKS = (58, 171, 184)                                   # the lids are down here; the last two are a double blink


def lids(f):
    """0 = open, 1 = shut: down in 3 frames, shut for 2, up in 6"""
    return max(max(0, min(1, (f-b+4)/3)) if f < b else 1-step(b+1, b+7, f) for b in BLINKS)


def breathe(f):
    """the standing pose with a breath: in for two fifths, out for three; feet, hips and hands' grip stay as they are"""
    mat = {b.name: M.Identity(4) for b in data.bones}
    t = (f % REST)/REST
    b = step(0, .4, t)-step(.42, 1, t)
    body = pivot(waist, rx(-.026*b))
    up = T(P(0, 0, .13*b))@body
    head = T(up@neck-neck)@pivot(neck, rx(.010*sin(tau*t-.8)+.010*sin(.8))@rz(.012*sin(tau*t)))      # the look stays level
    mat['Chest'], mat['Head'] = body, head
    mat['Tail1'] = head@pivot(tail[0], rx(.02*b)); mat['Tail2'] = mat['Tail1']
    mat['Lids'] = head@T(-model.LID_OPEN*k*lids(f % REST))
    for n in sides:
        S, E, W = arm[n]
        mat['Upper'+n] = up@pivot(S, rx(.020*b))
        mat['Fore'+n] = mat['Hand'+n] = mat['Upper'+n]@pivot(E, rx(.012*b))
    return mat


def pose(f, g=1):
    """frame f of the cycle; g = 0: standing"""
    if not g:
        return breathe(f)
    m = moves[f % CYCLE]
    a = tau*(f-first)/CYCLE                               # 0 = the left foot is farthest in front
    way = (sum((at(m, 'Thigh'+n) for n in sides), V())/2-hipmid)*ratio+V((0, 0, rise))
    hips = T(way)@pivot((legs['.L'][0]+legs['.R'][0])/2, turned(m, 'Hips'))
    body = T(hips@waist)@turned(m, 'Body')@T(-waist)
    head = T(body@neck)@turned(m, 'Head')@T(-neck)
    mat = {'Hips': hips, 'Chest': body, 'Head': head, 'Lids': head}
    # the tail of hair follows late: sideways once, up and down twice per cycle
    mat['Tail1'] = head@pivot(tail[0], rz(.16*sin(a-1.25))@rx(.12+.10*cos(2*a-2.6)))
    mat['Tail2'] = mat['Tail1']@pivot(tail[1], ry(-.17*sin(a-2.0))@rx(.14+.13*cos(2*a-3.4)))
    for n, s in sides.items():
        H, K, A = legs[n]
        turn = turned(m, 'Boot'+n)
        pos = foot(n, f)+V((0, slip[n][f % CYCLE], 0))
        hip = hips@H
        far = (K-H).length+(A-K).length-.03*k
        if (pos-hip).length > far:                        # never a stretched leg: the hip gives way instead
            print('frame', f, n, 'short by %.2f' % (((pos-hip).length-far)/k))
            hip = pos+(hip-pos).normalized()*far
        # the knee points where Nigel's points
        kn = at(m, 'Shin'+n)-(at(m, 'Thigh'+n)+at(m, 'Boot'+n))/2
        knee = joint(hip, pos, (K-H).length, (A-K).length, kn+V((0, -.4, 0)))
        mat['Thigh'+n] = align(H, K, hip, knee)
        mat['Shin'+n] = align(K, A, knee, pos)
        mat['Foot'+n] = T(pos)@turn@T(-A)
        # Nigel's right arm; mirrored and half a cycle later for the left one
        o = moves[(f+(CYCLE//2 if s > 0 else 0)) % CYCLE]
        u = at(o, 'Forearm.R')-at(o, 'Upper arm.R'); v = at(o, 'Hand.R')-at(o, 'Forearm.R')
        if s > 0:
            u.x, v.x = -u.x, -v.x
        u, v = u.normalized(), v.normalized()
        out_ = rx(0).to_3x3()@V((s*CLEAR, 0, 0))          # he is broader than Nigel: elbows a little farther out
        u = (u+out_).normalized(); v = (v+out_).normalized()
        S, E, W = arm[n]
        sh = body@S; el = sh+u*(E-S).length; wr = el+v*(W-E).length
        # least turn from the chest, then from the upper arm: no twisted skin
        q1 = body.to_3x3()
        up = (q1@(E-S)).rotation_difference(u).to_matrix()@q1
        fo = (up@(W-E)).rotation_difference(v).to_matrix()@up
        mat['Upper'+n] = T(sh)@up.to_4x4()@T(-S)
        mat['Fore'+n] = T(el)@fo.to_4x4()@T(-E)
        late = a+(0 if s > 0 else pi)
        mat['Hand'+n] = mat['Fore'+n]@pivot(W, M.Rotation(radians(7)*sin(late-.9), 4, model.HANDS[s][1]))
    return mat


sc.render.fps = 60; sc.frame_start = 1; sc.frame_end = CYCLE
clips = {}
for name, count in (('Stand', REST), ('Walk', CYCLE)):
    if rig.animation_data:
        rig.animation_data.action = None
    for f in range(count+1):
        m = pose(f, 0 if name == 'Stand' else 1)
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


# ---- measure every frame -------------------------------------------------------------------------------------
show('Stand', 1)
verify_standing_height(man)
rest = np.array([v.co for v in man.data.vertices])
print('Stand differs from the static model by', abs(skinned(man)-rest).max())
edges = np.array([e.vertices[:] for e in man.data.edges])
long_ = np.linalg.norm(rest[edges[:, 0]]-rest[edges[:, 1]], axis=1)
kinds = np.array(kind)
faults, angles, track = [], [], []
limb = {n: np.array([g in ('Arm%d' % s, 'Sleeve%d' % s) for g in kind]) for n, s in sides.items()}
faces = [tuple(f.vertices) for f in man.data.polygons]
body_faces = [f for f in faces if all(kind[i] in ('Shirt', 'Waistcoat', 'Belt', 'Pelvis', 'Trousers1', 'Trousers-1') for i in f)]


def hands_in_body(p):
    """how deep a forearm or hand vertex sits in waistcoat or trousers (model units)"""
    deep = 0
    tree = BVHTree.FromPolygons([V(q) for q in p], body_faces)
    for n in sides:
        for i in np.where(np.array([g == 'Arm%d' % sides[n] for g in kind]))[0][::5]:
            q = V(p[i])
            hits = 0; o = q.copy(); d = V((sides[n], .013, .007)).normalized()
            while True:
                h = tree.ray_cast(o, d)
                if h[0] is None:
                    break
                hits += 1; o = h[0]+d*.01
            if hits % 2:
                deep = max(deep, tree.find_nearest(q)[3]/k)
    return deep


print('arms in the clothes, Stand: %.2f' % hands_in_body(rest))
show('Stand', 97); a = skinned(man); print('breath moves him by at most %.2f, arms in the clothes %.2f' % (np.linalg.norm(a-rest, axis=1)[kinds != 'Lids'].max()/k, hands_in_body(a)))
inside = []
for f in range(1, CYCLE+2):
    show('Walk', f)
    p = skinned(man)
    mt = {b.name: b.matrix@b.bone.matrix_local.inverted() for b in rig.pose.bones}
    ahead = mt['Chest'].to_3x3()@V((0, -1, 0))
    for n, s in sides.items():
        S, E, W = arm[n]; h = mt['Hand'+n].to_3x3()
        args = (mt['Upper'+n]@S, mt['Fore'+n]@E, mt['Hand'+n]@W, h@model.HANDS[s][0], h@model.HANDS[s][1], ahead)
        bad = check_arm('walk %d%s' % (f, n), s, *args, stop=False, quiet=True)
        faults += ['%d%s %s' % (f, n, b) for b in bad]
        angles.append(degrees((args[1]-args[0]).angle(args[2]-args[1])))
    e = np.linalg.norm(p[edges[:, 0]]-p[edges[:, 1]], axis=1)
    stretch = np.where(long_ > .25*k, e/np.maximum(long_, 1e-6), 1)
    worst = int(stretch.argmax())
    knees = [degrees((mt['Shin'+n]@legs[n][1]-mt['Thigh'+n]@legs[n][0]).angle(mt['Foot'+n]@legs[n][2]-mt['Shin'+n]@legs[n][1])) for n in sides]
    if stretch[worst] > 4 and f % 12 == 1:
        print('stretched', f, kind[edges[worst][0]], [tuple(round(float(x), 2) for x in rest[i]/k) for i in edges[worst]], '%.2f' % (e[worst]/k))
    track.append(dict(f=f, L=p[kinds == 'Boot1'], R=p[kinds == 'Boot-1'], man=p, knees=knees, stretch=(round(float(stretch[worst]), 2), kind[edges[worst][0]])))
    if f % 4 == 1:
        inside.append((round(hands_in_body(p), 2), f))
print('unnatural arms:', faults[:8] or 'none', '| elbow bend %.0f..%.0f' % (min(angles), max(angles)))
print('arms in the clothes at most (depth, frame)', max(inside))
low = [min(t['L'][:, 2].min(), t['R'][:, 2].min()) for t in track]
print('floor: boots %.3f..%.3f' % (min(low), max(low)))


def slide(key):
    worst = 0
    for a, b in zip(track, track[1:]):
        i = np.where(np.maximum(a[key][:, 2], b[key][:, 2]) < .06*k)[0]
        if len(i):
            worst = max(worst, np.abs(b[key][i, 1]-a[key][i, 1]-rate/CYCLE).min())
    return worst


print('ground speed %.3f units per frame, %.2f per cycle' % (rate/CYCLE, rate))
print('largest slip per frame: left %.3f right %.3f' % (slide('L'), slide('R')))
print('knee bend %.0f..%.0f' % (min(min(t['knees']) for t in track), max(max(t['knees']) for t in track)))
print('largest stretch', max(t['stretch'] for t in track))
print('loop error', float(abs(track[0]['man']-track[-1]['man']).max()), flush=True)

# ---- save ----------------------------------------------------------------------------------------------------
rig['ground_units_per_second'] = rate/CYCLE*60
show('Stand', 1)
for o in bpy.data.objects:
    o.select_set(o in (rig, man))
bpy.context.view_layer.objects.active = rig
if '--check' not in sys.argv:
    bpy.ops.export_scene.gltf(filepath=str(file), export_format='GLB', use_selection=True, export_animations=True,
                              export_frame_range=False, export_force_sampling=True, export_anim_slide_to_zero=True,
                              export_vertex_color='NONE', export_image_format='AUTO', export_extras=True)
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'lib')); import palette_uv; palette_uv.fix(file)      # no white points at the edges
    print(file, file.stat().st_size, 'bytes', flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Pockets.blend'), compress=True)

if '--preview' in sys.argv:
    dest = Path(os.environ.get('R_OUT', out/'frames')); dest.mkdir(parents=True, exist_ok=True)
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = int(os.environ.get('R_SAMPLES', '4')); sc.cycles.use_denoising = True
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.world = bpy.data.worlds.new('Studio'); sc.world.color = (.54, .48, .442)
    ground = []                                           # a striped floor moving with the ground speed shows any sliding foot
    for i in range(-14, 15):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, i*rate/4, -.02)); o = bpy.context.object
        o.scale = (60, rate/8, 1)
        m = bpy.data.materials.new('Stripe')
        m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.46, .40, .33, 1)
        o.data.materials.append(m); ground.append(o)
    bpy.ops.mesh.primitive_plane_add(size=1700, location=(0, 0, -.05))
    m = bpy.data.materials.new('Limestone')
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.51, .449, .392, 1)
    bpy.context.object.data.materials.append(m)
    for p, w, r, c in [((-32, -45, 60), 39600, 37, (1, .82, .67)), ((39, -28, 36), 21300, 31, (.68, .83, 1)), ((14, 26, 54), 49700, 24, (1, .88, .67))]:
        bpy.ops.object.light_add(type='AREA', location=p); l = bpy.context.object
        l.data.energy = w; l.data.size = r; l.data.color = c
        l.rotation_euler = (V((0, 0, 17))-l.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.ops.object.camera_add(); cam = sc.camera = bpy.context.object
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = float(os.environ.get('R_SCALE', '41'))
    sc.render.resolution_x, sc.render.resolution_y = [int(v) for v in os.environ.get('R_SIZE', '400x460').split('x')]
    look = V([float(v) for v in os.environ.get('R_LOOK', '0,.5,15.3').split(',')])
    views = {'front': (-38, 18), 'side': (-90, 6), 'back': (142, 20), 'left': (90, 8), 'face': (0, 8)}
    for view in os.environ.get('R_VIEWS', 'front,side,back').split(','):
        a, e = [radians(v) for v in views[view]]
        cam.location = look+V((sin(a)*cos(e), -cos(a)*cos(e), sin(e)))*120
        cam.rotation_euler = (look-cam.location).to_track_quat('-Z', 'Y').to_euler()
        for f in ([int(v) for v in os.environ['R_STAND'].split(',')] if 'R_STAND' in os.environ else range(0, CYCLE, int(os.environ.get('R_STEP', '2')))):      # R_STAND=0,57,.. = frames of Stand
            show('Stand' if 'R_STAND' in os.environ else 'Walk', f+1)
            for i, o in enumerate(ground):
                o.location.y = ((i-14)+(4*f/CYCLE) % 1)*rate/4
            sc.render.filepath = str(dest/('%s_%02d.png' % (view, f)))
            bpy.ops.render.render(write_still=True)
    print('pictures in', dest, flush=True)
