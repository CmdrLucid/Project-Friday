"""Orc, rig and clips on the model of orc.py: Stand (breathing loop), Walk (in place), Attack (blow with the axe).  Blender 5.2, factory startup.
Reference: sprite graphic $13.  Walk rows 0 / 1 (four poses, long low steps, arms swinging), blow rows 2 / 3: axe over the head on one leg,
then a lunge with the blade down to the ground, the free arm swung back.
Every frame is measured: arms by lib/joints.py, soles, slip, axe against the ground, thighs through the kilt.
Options after --: --only yellow, --check (numbers only), --preview (R_CLIPS=Walk,Attack R_VIEWS=front,side R_STEP=4 R_FROM=36 R_TO=62 R_OUT=dir R_SIZE=300x300).
"""
import os
import sys
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, radians, degrees, atan2, asin, tanh
import bpy
import numpy as np
from mathutils import Vector as V, Matrix as M

sys.path.insert(0, str(Path(__file__).resolve().parent))
import orc as model
from joints import check_arm

args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
LONG = {'Stand': 120, 'Walk': 74, 'Run': 40, 'Attack': 96, 'Hit': 36, 'Fall': 150}
RUN_REACH, RUN_PLANT = 4.8, .49      # Run (user 2026-12-26: 'Orks sind zu langsam'; the original goes half as fast as Nigel): long hurried steps, he leans into it
# Fall (user 2026-12-22): the last hit throws him a step back, the axe slips out of his hand and drops beside him, the knees give way and he
# falls FORWARD on his face (user: he goes down on his knees, so forwards makes more sense than backwards), lies still; the game lets him vanish.
FALL = dict(slip=18, sag=22, knees=44, tip=54, land=76, slide=84, flat=104)   # slide..flat: the legs slip out behind, he lies flat on his belly (user 2026-12-22)
FOLD = float(os.environ.get('R_FOLD', '1.0'))
ARMB, ARMK, ARMO = (float(q) for q in os.environ.get('R_ARM', '1.0,.3,.35').split(','))
ARMKL, ARMOL = (float(q) for q in os.environ.get('R_ARML', '.3,.1').split(','))
AXE_REST = (17.0, -4.0)    # where the dropped axe lies, beside his left foot, out of the way of the falling body
HIT = 47                    # frame of Attack in which the blade lands
REACH, PLANT = 3.0, .66     # walk: half the way of a planted foot, part of the cycle on the ground
SIDES = {'.L': 1, '.R': -1}
T = M.Translation
rx, ry, rz = (lambda a, q=q: M.Rotation(a, 4, q) for q in 'XYZ')
pivot = lambda p, r: T(p)@r@T(-V(p))


def step(a, b, x):
    if a > b: return 1-step(b, a, x)
    t = min(1, max(0, (x-a)/(b-a)))
    return t*t*(3-2*t)


def track(f, keys):
    """Smooth curve through (frame, value) keys, no overshoot; numbers or tuples."""
    if isinstance(keys[0][1], (tuple, V)):
        return V([track(f, [(a, b[i]) for a, b in keys]) for i in range(len(keys[0][1]))])
    if f <= keys[0][0]: return keys[0][1]
    if f >= keys[-1][0]: return keys[-1][1]
    def slope(i):
        if i in (0, len(keys)-1): return 0
        a = (keys[i][1]-keys[i-1][1])/(keys[i][0]-keys[i-1][0]); b = (keys[i+1][1]-keys[i][1])/(keys[i+1][0]-keys[i][0])
        return 0 if a*b <= 0 else 2*a*b/(a+b)
    for i in range(len(keys)-1):
        (t0, a), (t1, b) = keys[i], keys[i+1]
        if t0 <= f <= t1:
            h = t1-t0; x = (f-t0)/h
            return a*(1+2*x)*(1-x)**2+slope(i)*h*x*(1-x)**2+b*x*x*(3-2*x)+slope(i+1)*h*x*x*(x-1)


def frame(d, n):
    """Rotation whose first axis is d and whose third is n made square to it."""
    d = d.normalized(); n = (n-d*n.dot(d)).normalized()
    return M((d, n.cross(d), n)).transposed()


TRAIL = (37.0, 48.0, 60)     # the band starts at this pass of Attack, stands whole when the blade has landed, is gone at the last one


def band(axe_at):
    """The blow's trail as drawn (blow rows, second pose): ONE closed pale crescent, a point behind him, broadest at the blade (user 2026-12-22:
    continuous, not single strokes as Nigel's).  Swept by the blade's edge itself, in shape keys that the clip Attack drives; nothing to do in the game."""
    a = V(model.along).normalized(); b = V(model.down_); b = (b-a*b.dot(a)).normalized(); side = a.cross(b)
    N, start, whole, gone = 44, *TRAIL
    def edge(f, j, w=0):           # point of the edge at pass f, j = 1 far end .. -1 near the hand
        return axe_at(f)@(grip+a*(8.6+4.45*j)+b*(6.0-1.6*j*j)+side*w)
    def shape(i):
        head = max(start+.02, min(i, whole+2.0))
        tail = start if i <= whole+1 else start+(head-start)*step(whole+1, gone, i)
        pts = []
        for k in range(N+1):
            q = k/N; f = tail+(head-tail)*q
            grow = min(1, (head-tail)/4)
            w = (sin(q*pi/2)**.85)*(1-.12*step(.9, 1, q))*grow
            for j, h in ((1, 0), (1-.62*w, .20*w), (1-1.24*w, 0), (1-.62*w, -.20*w)):
                pts.append(edge(f, j, h))
        return pts
    passes = list(range(int(start)+1, gone+1))
    first = shape(passes[0])
    faces = [(4*k+c, 4*k+(c+1) % 4, 4*k+4+(c+1) % 4, 4*k+4+c) for k in range(N) for c in range(4)]+[(4*N+3, 4*N+2, 4*N+1, 4*N), (0, 1, 2, 3)]
    # At rest everything lies in one point inside the chest: nothing to see in the other clips.
    me = bpy.data.meshes.new('Trail'); me.from_pydata([V((0, 1.2, 19))]*len(first), [], faces); me.update()
    for p in me.polygons: p.use_smooth = True
    uv = me.uv_layers.new()
    for l in me.loops: uv.data[l.index].uv = ((l.vertex_index//4+.5)/(N+1), .5)
    ob = bpy.data.objects.new('Trail', me); sc.collection.objects.link(ob); ob.parent = rig
    ob.shape_key_add(name='Basis')
    for i in passes:
        key = ob.shape_key_add(name=str(i))
        for v, q in zip(key.data, shape(i)): v.co = q
        key.value = 0
    im = bpy.data.images.new('Trail', 64, 4, alpha=True); px = np.ones((4, 64, 4), dtype='f'); u = np.linspace(0, 1, 64)[:, None]
    # Colours of the drawing: cream at the thin end, silver, nearly white at the blade.
    px[:, :, :3] = np.where(u < .3, (1-u/.3)*[.99, .86, .72]+u/.3*[.88, .89, .90], (1-(u-.3)/.7)*[.88, .89, .90]+(u-.3)/.7*[.98, .99, 1.0])
    px[:, :, 3] = (.35+.60*np.clip(u/.45, 0, 1))[:, 0]
    im.pixels.foreach_set(px.ravel()); im.pack()
    m = bpy.data.materials.new('Trail'); m.use_backface_culling = True; m.surface_render_method = 'BLENDED'
    t = m.node_tree; bs = t.nodes['Principled BSDF']; tex = t.nodes.new('ShaderNodeTexImage'); tex.image = im
    bs.inputs['Base Color'].default_value = (0, 0, 0, 1); bs.inputs['Roughness'].default_value = 1; bs.inputs['Emission Strength'].default_value = 1
    t.links.new(tex.outputs['Color'], bs.inputs['Emission Color']); t.links.new(tex.outputs['Alpha'], bs.inputs['Alpha'])
    me.materials.append(m)
    return ob, passes


def make(name):
    global trail, rig, orc, axe, kind, sc, clips, J, legs, grip, faults
    orc, axe = model.build(name, export=False)
    sc = bpy.context.scene
    down = V((0, 0, model.low))
    # ---- joints: the ones the shape was built on ----
    J = {}
    for n, s in SIDES.items():
        J['S'+n], J['E'+n], J['W'+n] = [q-down for q in model.paths[s]]
    grip = model.grip-down
    hipc, waist, neck = V((0, 1.2, 11.2)), V((0, 1.2, 14.4)), V((0, -1.6, 22.4))
    J.update(hipc=hipc, waist=waist, neck=neck)
    legs = {}
    for n, s in SIDES.items():
        a = model.ankles[s]
        legs[n] = (V((s*3.4, 1.0, 11.0)), V((s*4.1, a.y-1.9, 6.7)), V((a.x, a.y, 2.5)))
    data = bpy.data.armatures.new('Orc rig')
    rig = bpy.data.objects.new('OrcRig', data)
    sc.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    def bone(b, a, c, parent=None):
        e = data.edit_bones.new(b)
        e.head, e.tail = a, c
        if parent: e.parent = data.edit_bones[parent]
    bone('Hips', hipc, waist); bone('Chest', waist, V((0, 1.2, 22)), 'Hips'); bone('Head', neck, neck+V((0, -5, 1)), 'Chest')
    for n, s in SIDES.items():
        H, K, A = legs[n]
        for part, y in (('Front', -3.2), ('Side', .8), ('Back', 4.4)):
            J[part+n] = V((s*(4.2 if part == 'Side' else 2.6), y, 13.0))
            bone(part+n, J[part+n], J[part+n]-Z*3, 'Hips')
        bone('Thigh'+n, H, K, 'Hips'); bone('Shin'+n, K, A, 'Thigh'+n); bone('Foot'+n, A, A+V((0, -4, -1.6)), 'Shin'+n)
        bone('Upper'+n, J['S'+n], J['E'+n], 'Chest'); bone('Fore'+n, J['E'+n], J['W'+n], 'Upper'+n)
        bone('Hand'+n, J['W'+n], J['W'+n]+(J['W'+n]-J['E'+n])*.6, 'Fore'+n)
    bone('Plate', J['S.L'], J['S.L']+V((2, 0, 4)), 'Chest')
    bone('Axe', grip, grip+V(model.along).normalized()*5, 'Hand.L')
    bpy.ops.object.mode_set(mode='OBJECT')
    # ---- skin ----
    old = {g.index: g.name for g in orc.vertex_groups}
    kind = [old[v.groups[0].group] for v in orc.data.vertices]
    part = lambda p, a, b: (p-a).dot(b-a)/(b-a).length_squared
    def weigh(g, p):
        chest = step(13.6, 17.6, p.z)
        n = '.L' if g.endswith('1') and not g.endswith('-1') or g.endswith('.L') else '.R'
        if g in ('Helmet',) or g.startswith(('Horn', 'Ear')): return {'Head': 1}
        if g == 'Head':
            w = 1-step(-3.4, .8, p.y)
            return {'Head': w, 'Chest': 1-w}
        if g in ('Body', 'Strap', 'Belt'): return {'Chest': chest, 'Hips': 1-chest}
        if g == 'Kilt':
            loose = 1-step(10.2, 13.4, p.z)
            left = step(-2.2, 2.2, p.x)
            t = degrees(atan2(p.y-.5, abs(p.x)))          # -90 front, 0 side, 90 back
            back, front = step(5, 70, t), step(-5, -70, t)
            aside = 1-back-front
            w = {'Chest': chest, 'Hips': (1-chest)*(1-loose)}
            for a, x in (('Front', front), ('Side', aside), ('Back', back)):
                w[a+'.L'], w[a+'.R'] = (1-chest)*loose*x*left, (1-chest)*loose*x*(1-left)
            return w
        if g == 'Plate': return {'Plate': 1}
        if g.startswith('Hand'): return {'Hand'+n: 1}
        if g.startswith('Cuff'): return {'Fore'+n: 1}
        if g.startswith('Anklet'): return {'Shin'+n: 1}
        if g.startswith(('Arm', 'Band')):
            w = step(-.30, .30, part(p, J['E'+n], J['W'+n])) if part(p, J['S'+n], J['E'+n]) > .55 else 0
            return {'Upper'+n: 1-w, 'Fore'+n: w}
        if g.startswith('Leg'):
            hip, shin = step(8.9, 12.2, p.z), 1-step(4.3, 9.0, p.z)
            foot = 1-step(1.6, 3.2, p.z)
            return {'Hips': hip, 'Thigh'+n: (1-hip)*(1-shin), 'Shin'+n: (1-hip)*shin*(1-foot), 'Foot'+n: (1-hip)*shin*foot}
        if g.startswith('Foot'):
            w = step(2.4, 4.4, p.z)
            return {'Foot'+n: 1-w, 'Shin'+n: w}
        raise KeyError(g)
    # The thighs are slimmer where the kilt always hides them, so a lifted leg has room.
    for g, v in zip(kind, orc.data.vertices):
        if g.startswith('Leg'):
            H, K, A = legs['.L' if g == 'Leg1' else '.R']
            q = max(0, min(1, (v.co.z-K.z)/(H.z-K.z))); m = K.lerp(H, q); thin = 1-.44*step(7.6, 9.6, v.co.z)
            v.co.x, v.co.y = m.x+(v.co.x-m.x)*thin, m.y+(v.co.y-m.y)*thin
    weights = [weigh(g, v.co) for g, v in zip(kind, orc.data.vertices)]
    global REST, BIDX, BW, BNAMES, DOM
    BNAMES = [b.name for b in data.bones if b.name != 'Axe']
    REST = np.array([tuple(v.co) for v in orc.data.vertices])
    BIDX = np.zeros((len(REST), 4), int); BW = np.zeros((len(REST), 4))
    for i, w in enumerate(weights):
        w = sorted(w.items(), key=lambda q: -q[1])[:4]; total = sum(x for _, x in w)
        for j, (b, x) in enumerate(w): BIDX[i, j], BW[i, j] = BNAMES.index(b), x/total
    DOM = np.array([BNAMES[q] for q in BIDX[:, 0]])
    orc.vertex_groups.clear()
    made = {b.name: orc.vertex_groups.new(name=b.name) for b in data.bones if b.name != 'Axe'}
    for i, w in enumerate(weights):
        w = dict(sorted(w.items(), key=lambda q: -q[1])[:4])
        total = sum(w.values())
        for b, x in w.items():
            if x > .001: made[b].add([i], x/total, 'REPLACE')
    axe.vertex_groups.clear()
    axe.vertex_groups.new(name='Axe').add(range(len(axe.data.vertices)), 1, 'REPLACE')
    for o in (orc, axe):
        o.parent = rig
        o.modifiers.new('Pose', 'ARMATURE').object = rig
    sole = {n: [v.co-legs[n][2] for v, g in zip(orc.data.vertices, kind) if g == 'Foot%d' % s and v.co.z < 1.4] for n, s in SIDES.items()}
    faults = []

    # ---- limbs ----
    def knee(a, c, l1, l2, pole):
        d = c-a; q = d.length
        if q > (l1+l2)*.998: faults.append('leg too short %.2f' % (q-l1-l2)); q = (l1+l2)*.998
        d.normalize(); pole = (pole-d*d.dot(pole)).normalized()
        x = (q*q+l1*l1-l2*l2)/(2*q)
        return a+d*x+pole*sqrt(max(0, l1*l1-x*x))
    def put(a, b, p, q):
        return T(p)@(b-a).rotation_difference(q-p).to_matrix().to_4x4()@T(-a)
    def leg(mat, n, y, lift, pitch, turn=0., x=0.):
        """Foot: way of the ball against its place at rest, height, pitch (+ = on the toes)."""
        H, K, A = legs[n]; s = SIDES[n]
        r = rz(turn)@rx(pitch); ball = V((0, -3.6 if pitch > 0 else 1.4, -A.z))
        pos = V((A.x+x, A.y+y+ball.y-(rx(pitch)@ball).y, lift-min((r.to_3x3()@q).z for q in sole[n])))
        hip = mat['Hips']@H
        k = knee(hip, pos, (K-H).length, (A-K).length, V((.30*s, -1, .0)))
        mat['Thigh'+n], mat['Shin'+n], mat['Foot'+n] = put(H, K, hip, k), put(K, A, k, pos), T(pos)@r@T(-A)
        d = mat['Hips'].inverted().to_3x3()@(k-hip); e = K-H
        up = atan2(-d.y, -d.z)-atan2(-e.y, -e.z)            # thigh forwards +
        out_ = max(0, asin(max(-1, min(1, s*d.x/d.length)))-asin(s*e.x/e.length))      # thigh outwards
        for part_, q in (('Front', 1.15*tanh(max(0, up)*1.55)), ('Back', min(0, up)*1.12), ('Side', .6*tanh(up*1.2))):
            wide = out_*.9+(.22 if part_ == 'Side' else .06)*tanh(abs(up))
            mat[part_+n] = mat['Hips']@pivot(J[part_+n], ry(-s*wide)@rx(-q))
    rest = {}
    for n in SIDES:
        S, E, W = J['S'+n], J['E'+n], J['W'+n]
        rest[n] = ((E-S).normalized(), (W-E).normalized())
    a0 = V(model.along).normalized()
    f0 = rest['.L'][1]; g0 = (f0-a0*f0.dot(a0)).normalized()
    fr = rest['.R'][1]; ar = (Z-fr*Z.dot(fr)).normalized()
    def arm(mat, n, u, f, a=None, label='', free=0.):
        """Directions in the frame of the chest: upper arm, forearm, grip towards the thumb (left hand)."""
        S, E, W = J['S'+n], J['E'+n], J['W'+n]; s = SIDES[n]
        ru, rf = rest[n]
        u, f = V(u).normalized(), V(f).normalized()
        lift = step(70, 150, degrees(u.angle(-Z)))           # the shoulder rises with the arm
        at = S+V((-s*.7, 0, 1.5))*lift
        nr, nn = ru.cross(rf), u.cross(f)
        Ru = frame(u, nn)@frame(ru, nr).inverted()
        Rf = frame(f, nn)@frame(rf, nr).inverted()
        if a is not None and free > 0:       # the hand lets go of the axe: back to its own rest on the forearm
            a = V(a).normalized()*(1-free)+(Rf@a0)*free
        if a is None:
            Rh, th, kn = Rf, Rf@ar, Rf@fr
        else:
            a = V(a).normalized(); g = (f-a*f.dot(a)).normalized()
            Rh = frame(a, g)@frame(a0, g0).inverted(); th, kn = a, g
            # The forearm takes most of the hand's turn, as radius and ulna do.
            q = Rh@Rf.inverted(); w = V((1, 0, 0)) if abs(f.x) < .8 else Y; w = (w-f*w.dot(f)).normalized()
            z = q@w; z = (z-f*z.dot(f)).normalized()
            Rf = M.Rotation(atan2(f.dot(w.cross(z)), w.dot(z))*.6, 3, f)@Rf
        e = at+u*(E-S).length; w = e+f*(W-E).length
        bad = check_arm(n, s, at, e, w, kn, th, stop=False, quiet=True)
        if bad: faults.append('%s arm%s %s' % (label, n, '; '.join(bad)))
        c = mat['Chest']
        mat['Upper'+n] = c@T(at)@Ru.to_4x4()@T(-S)
        mat['Fore'+n] = c@T(e)@Rf.to_4x4()@T(-E)
        mat['Hand'+n] = c@T(w)@Rh.to_4x4()@T(-W)
        if n == '.L':
            mat['Axe'] = mat['Hand.L']
            q = Ru.to_quaternion()
            mat['Plate'] = c@T(at)@M.Identity(3).to_quaternion().slerp(q, .6).to_matrix().to_4x4()@T(-S)
    def swing(n, back, bend=0., out_=0.):
        """Arm of the rest pose swung from the shoulder, elbow bent a little more."""
        u, f = rest[n]; axis = u.cross(f).normalized()
        r = M.Rotation(back, 3, 'X')@M.Rotation(-SIDES[n]*out_, 3, 'Y')
        return r@u, r@(M.Rotation(bend, 3, axis)@f), r
    def trunk(shift, hips, chest, head):
        h = T(shift)@pivot(hipc, hips); c = h@pivot(waist, chest)
        return {'Hips': h, 'Chest': c, 'Head': c@pivot(neck, head)}

    # ---- falling ----
    def lbs(mat):
        P = np.stack([(np.array(mat[b])[:3, :3]@REST.T).T+np.array(mat[b])[:3, 3] for b in BNAMES])
        return (BW[..., None]*P[BIDX, np.arange(len(REST))[:, None]]).sum(1)
    legv = np.isin(DOM, [p+n for p in ('Thigh', 'Shin') for n in SIDES])      # knee region, the feet are on the floor anyway
    lowleg = np.isin(DOM, [p+n for p in ('Shin', 'Foot') for n in SIDES])
    av = np.array([tuple(v.co) for v in axe.data.vertices])
    side0 = a0.cross(V(model.down_)).normalized()
    def lying():
        d = V((.35, -1, 0)).normalized()
        R = frame(d, Z)@frame(a0, side0).inverted()
        q = (np.array(R)@(av-np.array(grip)).T).T
        return T(V((AXE_REST[0], AXE_REST[1], .06-q[:, 2].min())))@R.to_4x4()@T(-grip)
    cache = {}
    def kneel(i, tag, hipz, flat=0., roll=0.):
        F = FALL; k = lambda *keys: track(i, keys)
        shift = V(k((0, (0, 0, 0)), (7, (0, 1.7, -.2)), (14, (-.5, 2.3, -.5)), (22, (.3, 2.6, -.6)), (F['knees'], (0, 2.3, 0)), (F['tip'], (0, 2.1, 0))))
        shift.z += hipz
        # flat: while he tips over the back straightens and the head goes up, so chest and belly land and not the jaw
        bend_ = k((0, 0), (6, -.30), (14, -.12), (22, .05), (F['knees'], .22), (50, .30), (F['tip'], .26))-.55*flat
        look = k((0, 0), (5, -.30), (13, -.05), (F['knees'], .25), (F['tip'], .35))-1.0*flat
        sway = k((0, 0), (10, .10), (18, -.08), (30, .06), (44, -.04), (50, .03), (F['tip'], 0))
        mat = trunk(shift, rz(sway*.4)@rx(bend_*.3), rz(sway)@rx(bend_*.7), rz(-sway*.6)@rx(look)@ry(-.6*roll))
        toes = radians(k((0, 0), (F['knees']-11, 0), (F['knees'], 62)))      # heels stay down until the knees are nearly on the floor (user 2026-12-22)
        leg(mat, '.R', k((0, 0), (4, 0), (13, 3.2), (F['knees'], 3.2)), k((0, 0), (5, 0), (8, 1.5), (13, 0)), radians(k((0, 0), (5, 6), (9, -6), (13, 0)))+toes)
        leg(mat, '.L', k((0, 0), (12, 0), (20, 2.6), (F['knees'], 2.6)), k((0, 0), (13, 0), (16, .5), (20, 0)), toes)
        for n in SIDES:              # the front flap of the kilt folds up against the thighs, else it would stand in the floor when he lies
            mat['Front'+n] = mat['Front'+n]@pivot(J['Front'+n], rx(-FOLD*flat))
        fl = k((0, 0), (5, 1), (14, .4), (22, 0)); kn = step(F['sag'], F['knees'], i)
        # kneeling: the long arms hang out to the sides with bent elbows, the hands just above the floor; tipping over: thrown forward past the head
        u, f, r = swing('.L', -.30*fl-.10*kn+ARMB*flat, .35*fl+.45*kn+ARMKL*flat, .30*fl+.30*kn+ARMOL*flat); arm(mat, '.L', u, f, r@a0, tag, step(F['slip'], F['slip']+12, i))
        u, f, r = swing('.R', -.35*fl-.10*kn+ARMB*flat, .30*fl+.45*kn+ARMK*flat, .30*fl+.30*kn+ARMO*flat); arm(mat, '.R', u, f, None, tag)
        return mat
    def kneeling(i, tag):
        # the hips sink until the knees touch the floor (measured on the skinned legs, not guessed)
        if i <= FALL['sag']: return kneel(i, tag, 0)
        if i in cache: return {b: q.copy() for b, q in cache[i].items()}
        if i > FALL['tip']:
            n0 = len(faults); kneeling(FALL['tip'], tag); del faults[n0:]
            u = fall_curve(i)**2    # the back straightens later than he tips over, so it never lifts him up again
            return kneel(FALL['tip'], tag, cache['hip'], u, step(FALL['tip']+8, FALL['land']-2, i))
        n0 = len(faults)
        nat = lbs(kneel(i, tag, 0))[legv][:, 2].min()
        want = nat+(0-nat)*step(FALL['sag'], FALL['knees'], i)
        lo, hi = -10.0, 0.0
        for _ in range(22):
            m = (lo+hi)/2; z = lbs(kneel(i, tag, m))[legv][:, 2].min()
            lo, hi = (m, hi) if z < want else (lo, m)
        del faults[n0:]
        cache[i] = kneel(i, tag, hi)
        if i == FALL['tip']: cache['hip'] = hi
        return {b: q.copy() for b, q in cache[i].items()}
    def prone(tag):
        # lying flat on the belly: a straight stance with the back stretched, head lifted and turned, toes pointed, turned over by 90 degrees
        mat = trunk(V((0, 0, 0)), rx(-.06), rx(-.20), rx(-.65)@ry(-.6))
        for n, s_ in SIDES.items():
            leg(mat, n, 0, 0, radians(80), 0, .8*s_)
            mat['Front'+n] = mat['Front'+n]@pivot(J['Front'+n], rx(-FOLD))
        # arms beside him on the floor, not raised over his back
        pb, pk, po = (float(q) for q in os.environ.get('R_PRONE', '.15,.35,.45').split(','))
        u, f, r = swing('.L', pb, pk, po); arm(mat, '.L', u, f, r@a0, tag, 1)
        u, f, r = swing('.R', pb, pk, po); arm(mat, '.R', u, f, None, tag)
        R = rx(pi/2); mat = {b: R@q for b, q in mat.items()}
        z = lbs(mat)[:, 2].min()
        return mat, z
    order = sorted(rig.data.bones, key=lambda b: len(b.parent_recursive))
    def blend(A, B, w):
        # per joint, in the chain (blending whole-world matrices would pull the joints apart)
        out = {}
        for b in order:
            if b.name == 'Axe': continue
            p = b.parent.name if b.parent else None
            ra = A[b.name] if not p else A[p].inverted()@A[b.name]
            rb = B[b.name] if not p else B[p].inverted()@B[b.name]
            q = ra.to_quaternion().slerp(rb.to_quaternion(), w); t = ra.to_translation().lerp(rb.to_translation(), w)
            rel = T(t)@q.to_matrix().to_4x4()
            out[b.name] = rel if not p else out[p]@rel
        return out
    def fall_curve(i):
        u = max(0, min(1, (i-FALL['tip'])/(FALL['land']-FALL['tip'])))
        return u*u*(1.25-.25*u)                         # slow first, a tree falls ever faster
    def fall(i, tag):
        F = FALL
        mat = kneeling(i, tag)
        hand = kneeling(F['slip'], tag)['Hand.L']
        if i > F['tip']:
            if 'tmax' not in cache:
                knees = [mat['Thigh'+n]@legs[n][1] for n in SIDES]; P = (knees[0]+knees[1])/2
                body = ~lowleg; mat = kneel(F['tip'], tag, cache['hip'], 1, 1)
                lo, hi = .3, 2.4
                if os.environ.get('R_DEBUG'):
                    z = lbs(kneel(F['tip'], tag, cache['hip'])); 
                    for g in ('Hand.L', 'Hand.R', 'Front.L', 'Head', 'Chest', 'Thigh.L'): print('  kneeling lowest %s %.2f' % (g, z[DOM == g][:, 2].min()))
                for _ in range(24):
                    th = (lo+hi)/2; G = pivot(P, rx(th)); t = {b: (q if b.startswith(('Shin', 'Foot')) else G@q) for b, q in mat.items()}
                    z = lbs(t); lo, hi = (th, hi) if z[body][:, 2].min() > .05 else (lo, th)
                    if os.environ.get('R_DEBUG'): j = np.argmin(np.where(body, z[:, 2], 99)); print('  %.1f deg lowest %s %.2f' % (degrees(th), DOM[j], z[j, 2]))
                cache['tmax'], cache['pivot'] = lo, P
                print('fall: he lies at %.1f degrees, turned about the knees at y %.2f z %.2f' % (degrees(lo), P.y, P.z), flush=True)
            ang = fall_curve(i)
            if i > F['land']: ang = 1-.05*sin(pi*min(1, (i-F['land'])/9))      # a small bounce on the belly
            G = pivot(cache['pivot'], rx(cache['tmax']*min(1, ang)))
            mat = {b: (q if b.startswith(('Shin', 'Foot')) else G@q) for b, q in mat.items()}
            if i > F['slide']:
                if 'prone' not in cache:
                    n0 = len(faults); pm, z = prone(tag)
                    # the chest stays where it hit the floor, the rest comes down behind it
                    land = {b: q for b, q in mat.items()}
                    d = (land['Chest']@waist)-(pm['Chest']@waist); d.z = -z+.05
                    cache['prone'] = {b: T(d)@q for b, q in pm.items()}
                    low = lbs(cache['prone'])[:, 2]
                    print('fall: lying flat, lowest %.2f, belly %.2f, feet %.2f, arm faults %d' % (low.min(), low[DOM == 'Hips'].min(), low[lowleg].min(), len(faults)-n0), flush=True)
                mat = blend(mat, cache['prone'], step(F['slide'], F['flat'], i))
        if i > F['slip']:
            q = min(1, (i-F['slip'])/20); end = lying()
            p0, p1 = hand@grip, end@grip
            p = p0.lerp(p1, q); p.z = p0.z+(p1.z-p0.z)*q*q+(.7*sin(pi*min(1, (i-F['slip']-20)/6)) if q >= 1 else 0)
            r = hand.to_quaternion().slerp(end.to_quaternion(), step(0, 1, q)).to_matrix().to_4x4()
            mat['Axe'] = T(p)@r@T(-grip)
        return mat

    # ---- clips ----
    rate = 2*REACH/PLANT
    def pose(clip, i):
        t = i/LONG[clip]; a = tau*t; tag = '%s %d' % (clip, i)
        if clip == 'Stand':
            b = sin(a); late = sin(a-.7)
            mat = trunk(V((.18*sin(a), 0, -.16+.12*b)), rx(0), rx(-.022*b), rx(.018*late)@rz(.05*sin(a-.4)))
            for n in SIDES: leg(mat, n, 0, 0, 0)
            u, f, r = swing('.L', .02*late, .03*b, .05); arm(mat, '.L', u, f, r@a0, tag)
            u, f, r = swing('.R', -.03*late, .05*b); arm(mat, '.R', u, f, None, tag)
            return mat
        if clip in ('Walk', 'Run'):
            run = clip == 'Run'; REACH, PLANT = (RUN_REACH, RUN_PLANT) if run else (globals()['REACH'], globals()['PLANT']); rate = 2*REACH/PLANT
            # Left foot lands at 0, right foot at .5.  Heavy (user 2026-12-22: the first one was too light-footed): flat stamping feet, after
            # each landing the whole weight drops into the leg, is pushed up slowly and hangs over the planted foot; chest and head follow late.
            half_ = lambda u: (u % .5)*2
            side = sin(a-.45)
            sink = lambda u: track(half_(u), [(0, -.10), (.17, -.95), (.30, -.80), (.68, .22), (.86, .16), (1, -.10)])
            nod = lambda u: track(half_(u), [(0, 0), (.20, 1), (.55, .15), (.80, 0), (1, 0)])
            mat = trunk(V((1.35*side, -.2, -.95+.62*sink(t))), rz(-.12*cos(a-.1))@ry(-.075*side), rz(.23*cos(a-.4))@ry(.13*sin(a-.65))@rx((.15 if run else .06)+.075*nod(t-.02)),
                        rz(-.10*cos(a-.6))@ry(-.045*sin(a-.8))@rx(-.05+.085*nod(t-.06)))
            for n, s in SIDES.items():
                x = (t+(0 if s > 0 else .5)) % 1
                h = 1-PLANT
                if x <= PLANT: y, up = -REACH+rate*x, 0
                else:
                    q = (x-PLANT)/h
                    y = REACH*(1+2*q)*(1-q)**2+rate*h*q*(1-q)**2-REACH*q*q*(3-2*q)+rate*h*q*q*(q-1)
                    up = track(q, [(0, 0), (.42, 1), (.70, .82), (1, 0)])      # lifted slowly, stamped down
                pitch = radians(track(x, [(0, -5), (.05, 0), (.47, 0), (.66, 23), (.80, 13), (.93, -5), (1, -5)]))
                leg(mat, n, y+(0 if run else 1.0)-(legs[n][2].y-.0), (2.1 if run else 1.35)*up, pitch*(1.5 if run else 1), .13*s, .25*s)
            u, f, r = swing('.L', .25*cos(a-.45)-.05+.05*nod(t-.08), .16-.08*cos(a-.8)-.05*nod(t-.08), .15); arm(mat, '.L', u, f, r@V((.02, -.97, .16)), tag)
            u, f, r = swing('.R', -.34*cos(a-.45)+.05*nod(t-.08), .10*cos(a-.9)-.06*nod(t-.08), .05); arm(mat, '.R', u, f, None, tag)
            return mat
        if clip == 'Hit':
            # flinch: struck in the chest, thrown back a little, arms fly forward, back in the stance (normal hits; the last one is Fall)
            k = lambda *keys: track(i, keys); e = LONG['Hit']
            shift = V(k((0, (0, 0, 0)), (5, (0, 1.5, -.25)), (12, (0, 1.0, -.45)), (e, (0, 0, 0))))
            bend_ = k((0, 0), (4, -.26), (11, -.08), (18, .06), (e, 0)); jolt = k((0, 0), (3, -.34), (10, .10), (18, .02), (e, 0))
            twist = k((0, 0), (4, .10), (14, -.03), (e, 0))
            mat = trunk(shift, rz(twist*.5)@rx(bend_*.3), rz(twist)@rx(bend_*.7), rx(jolt))
            for n in SIDES: leg(mat, n, 0, 0, 0)
            fl = k((0, 0), (4, 1), (16, .3), (e, 0))
            u, f, r = swing('.L', -.25*fl, .20*fl, .45*fl); arm(mat, '.L', u, f, r@a0, tag)
            u, f, r = swing('.R', -.40*fl, .30*fl, .30*fl); arm(mat, '.R', u, f, None, tag)
            return mat
        if clip == 'Fall':
            return fall(i, tag)
        up, over, hit, hold, end = 26, 35, HIT, 62, LONG['Attack']
        k = lambda *keys: track(i, keys)
        shift = k((0, (0, 0, 0)), (up, (1.3, 1.0, -.35)), (over, (1.2, 1.2, -.2)), (hit, (-.6, -2.8, -1.45)), (hit+4, (-.6, -2.9, -1.65)), (hold, (-.5, -2.6, -1.35)), (end, (0, 0, 0)))
        bend_ = k((0, 0), (up, -.16), (over, -.20), (hit, .37), (hit+4, .39), (hold, .31), (end, 0))
        yaw = k((0, 0), (up, .34), (over, .40), (hit, -.30), (hit+4, -.34), (hold, -.28), (end, 0))
        roll = k((0, 0), (up, -.10), (over, -.12), (hit, .06), (hold, .05), (end, 0))
        look = k((0, 0), (up, .12), (over, .14), (hit, -.30), (hold, -.28), (end, 0))
        mat = trunk(shift, rz(yaw*.35)@rx(bend_*.3), rz(yaw*.65)@ry(roll)@rx(bend_*.7), rz(-yaw*.8)@rx(look))
        leg(mat, '.R', k((0, 0), (10, 0), (up, -1.0), (over, -1.6), (hit-2, -5.2), (hold+6, -5.2), (end-8, 0), (end, 0)),
            k((0, 0), (8, 0), (up, 1.9), (over, 2.1), (hit-2, 0), (hold+6, 0), (hold+18, 1.3), (end-8, 0)),
            radians(k((0, 0), (8, 0), (up, 14), (over, 4), (hit-5, -14), (hit, 0), (hold+6, 0), (hold+15, 12), (end-8, 0))))
        leg(mat, '.L', 0, 0, radians(k((0, 0), (over, 0), (hit, 24), (hit+4, 26), (hold, 22), (hold+20, 0))))
        rl, rr = rest['.L'], rest['.R']
        u = k((0, rl[0]), (13, (.60, -.42, -.50)), (up, (.58, -.30, .72)), (over, (.56, -.20, .80)), (hit-5, (.50, -.78, .30)), (hit, (.42, -.78, -.50)), (hit+4, (.42, -.76, -.54)), (hold, (.44, -.70, -.58)), (end, rl[0]))
        f = k((0, rl[1]), (13, (-.10, -.95, .10)), (up, (-.12, .30, .92)), (over, (-.14, .52, .82)), (hit-5, (-.12, -.60, .78)), (hit, (-.24, -.76, -.60)), (hit+4, (-.24, -.72, -.65)), (hold, (-.22, -.68, -.70)), (end, rl[1]))
        g = k((0, a0), (13, (-.22, -.25, .94)), (up, (-.12, .98, .05)), (over, (-.12, .98, -.22)), (hit-5, (-.12, .52, .84)), (hit, (-.24, -.88, .38)), (hit+4, (-.24, -.89, .34)), (hold, (-.28, -.88, .32)), (end, a0))
        arm(mat, '.L', u, f, g, tag)
        u = k((0, rr[0]), (up, (-.72, -.42, -.55)), (over, (-.74, -.44, -.50)), (hit, (-.76, .42, -.50)), (hold, (-.74, .38, -.56)), (end, rr[0]))
        f = k((0, rr[1]), (up, (.10, -.92, .30)), (over, (.10, -.90, .36)), (hit, (-.42, -.30, -.85)), (hold, (-.36, -.40, -.84)), (end, rr[1]))
        arm(mat, '.R', u, f, None, tag)
        return mat

    trail, passes = band(lambda f: pose('Attack', f)['Axe'])
    keys = trail.data.shape_keys; keys.animation_data_create()
    sc.render.fps = 60
    clips = {}
    for clip, count in LONG.items():
        if rig.animation_data: rig.animation_data.action = None
        for i in range(count+1):
            m = pose(clip, i if clip == 'Fall' else i % count)
            for pb in rig.pose.bones:
                r = pb.bone.matrix_local
                rel = m[pb.name] if not pb.parent else m[pb.parent.name].inverted()@m[pb.name]
                local = r.inverted()@rel@r
                q = local.to_quaternion(); pb.rotation_mode = 'QUATERNION'
                if i: q.make_compatible(pb.rotation_quaternion)
                pb.rotation_quaternion = q; pb.location = local.to_translation()
                for prop in ('location', 'rotation_quaternion'): pb.keyframe_insert(data_path=prop, frame=i+1)
        act = rig.animation_data.action; act.name = clip; act.use_fake_user = True
        # The trail's keys live in the same clip, in all of them: Godot keeps a morph's last value when a clip has no track for it.
        slot = act.slots.new(id_type='KEY', name='Trail')
        keys.animation_data.action = act; keys.animation_data.action_slot = slot
        for q in passes:
            block = keys.key_blocks[str(q)]
            for i in ((q-1, q, q+1) if clip == 'Attack' else (0, count)):
                if i > passes[-1]: continue
                block.value = 1.0 if clip == 'Attack' and i == q and q < passes[-1] else 0.0
                block.keyframe_insert('value', frame=i+1)
            if clip == 'Attack':
                for i in (0, count):
                    block.value = 0; block.keyframe_insert('value', frame=i+1)
        for layer in act.layers:
            for strip in layer.strips:
                bag = strip.channelbag(slot)
                for c in (bag.fcurves if bag else ()):
                    for k in c.keyframe_points: k.interpolation = 'LINEAR'
        clips[clip] = act
    rig['ground_units_per_second'] = rate/LONG['Walk']*60
    rig['attack_hit_frame'] = HIT
    return rate


X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))


def show(clip, f):
    rig.animation_data.action = clips[clip]
    k = trail.data.shape_keys.animation_data; k.action = clips[clip]; k.action_slot = next(q for q in clips[clip].slots if q.target_id_type == 'KEY')
    sc.frame_set(f)


def skinned(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    a = np.empty(3*len(e.data.vertices)); e.data.vertices.foreach_get('co', a)
    return a.reshape(-1, 3)


def measure(rate):
    from mathutils.bvhtree import BVHTree
    kinds = np.array(kind)
    polys = [p.vertices[:] for p in orc.data.polygons]
    kilt = [p for p in polys if kind[p[0]] == 'Kilt']
    legsv = [i for i, g in enumerate(kind) if g.startswith('Leg')]
    body = [p for p in polys if kind[p[0]] in ('Body', 'Head', 'Helmet', 'Horn1', 'Horn-1', 'Leg1', 'Leg-1', 'Foot1', 'Foot-1', 'Kilt')]
    print('arm / leg faults:', len(faults)); [print('  ', q) for q in faults[:14]]
    for clip, count in LONG.items():
        rows = []; prev = None; deep = (0, 0); cut = []
        for f in range(1, count+2):
            show(clip, f); p, a = skinned(orc), skinned(axe)
            feet = [p[kinds == 'Foot%d' % s] for s in (1, -1)]
            row = dict(low=min(q[:, 2].min() for q in feet), axe=a[:, 2].min(), feet=feet, p=p)
            if prev is not None:
                row['fast'] = max(np.linalg.norm(p-prev[0], axis=1).max(), np.linalg.norm(a-prev[1], axis=1).max())
                if clip == 'Walk':
                    slip = 0
                    for j, s in enumerate((0, .5)):
                        x = ((f-2)/count+s) % 1
                        if x+1/count > PLANT: continue
                        q, b = feet[j], rows[-1]['feet'][j]; i = np.where(np.maximum(q[:, 2], b[:, 2]) < .12)[0]
                        if len(i): slip = max(slip, np.abs(q[i, 1]-b[i, 1]-rate/count).min())
                    row['slip'] = slip
            if f % 2:
                pts = [V(q) for q in p]
                tree = BVHTree.FromPolygons(pts, kilt); low = min(pts[i].z for q in kilt for i in q)
                mid = sum((pts[i] for q in kilt[::5] for i in q), V())/sum(len(q) for q in kilt[::5])
                for i in legsv:
                    q = pts[i]
                    if q.z < low+1.8: continue
                    o = V((mid.x, mid.y, q.z)); d = q-o
                    if d.length < 1.5 or abs(d.x) < 2.2 and False: continue
                    h = tree.ray_cast(q+d.normalized()*.02, d.normalized())
                    if h[0] is None:
                        b = tree.ray_cast(q, -d.normalized())
                        if b[0] and b[3] < d.length and b[3] > deep[0]: deep = (round(b[3], 2), f)
                hits = BVHTree.FromPolygons(pts, body).overlap(BVHTree.FromPolygons([V(q) for q in a], [q.vertices[:] for q in axe.data.polygons]))
                if hits: cut.append((f, len(hits), kind[body[hits[0][0]][0]]))
            rows.append(row); prev = (p, a)
        fast = [r['fast'] for r in rows[1:]]
        print(clip, 'soles %.2f..%.2f' % (min(r['low'] for r in rows), max(r['low'] for r in rows)), 'axe lowest %.2f' % min(r['axe'] for r in rows), 'at', 1+int(np.argmin([r['axe'] for r in rows])),
              'fastest %.2f at %d' % (max(fast), 2+int(np.argmax(fast))), 'loop %.4f' % abs(rows[0]['p']-rows[-1]['p']).max(), 'slip %.3f' % max(r.get('slip', 0) for r in rows),
              'leg through kilt', deep, 'axe cuts', cut[:8], flush=True)


def save(name):
    show('Stand', 1)
    # The exporter finds a shape key clip only through the track list (else just the active one is written, seen in Godot 2026-12-22).
    k = trail.data.shape_keys.animation_data
    k.action = None
    for clip in LONG:
        t = k.nla_tracks.new(); t.name = clip
        strip = t.strips.new(clip, 1, clips[clip]); strip.action_slot = next(q for q in clips[clip].slots if q.target_id_type == 'KEY')
        t.mute = True
    for o in bpy.data.objects: o.select_set(o in (rig, orc, axe, trail))
    bpy.context.view_layer.objects.active = rig
    file = model.game/('Orc_%s.glb' % name)
    bpy.ops.export_scene.gltf(filepath=str(file), export_format='GLB', use_selection=True, export_animations=True, export_frame_range=False, export_force_sampling=True,
                              export_anim_slide_to_zero=True, export_morph_normal=False, export_vertex_color='NONE', export_image_format='AUTO', export_extras=True)
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'lib')); import palette_uv; palette_uv.fix(file)      # no white points at the edges
    print(file, file.stat().st_size, 'bytes', flush=True)
    import json, struct
    raw = file.read_bytes(); j = json.loads(raw[20:20+struct.unpack('<I', raw[12:16])[0]])
    for q in j['animations']: assert any(c['target']['path'] == 'weights' for c in q['channels']), 'trail missing in '+q['name']
    assert len(j['animations']) == len(LONG), [q['name'] for q in j['animations']]
    bpy.ops.wm.save_as_mainfile(filepath=str(model.out/('Orc_%s.blend' % name)), compress=True)


def preview(rate):
    dest = Path(os.environ.get('R_OUT', model.out/'frames')); dest.mkdir(parents=True, exist_ok=True)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('R_SAMPLES', '4')); sc.cycles.use_denoising = True
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.world = bpy.data.worlds.new('Studio'); sc.world.color = (.54, .48, .442)
    def flat(name, c):
        m = bpy.data.materials.new(name); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*c, 1)
        bpy.context.object.data.materials.append(m)
    ground = []                                  # stripes that move with the ground show a sliding foot
    for i in range(-14, 15):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, i*rate/2, -.02)); o = bpy.context.object
        o.scale = (90, rate/4, 1); flat('Stripe', (.46, .40, .33)); ground.append(o)
    bpy.ops.mesh.primitive_plane_add(size=1700, location=(0, 0, -.05)); flat('Limestone', (.51, .449, .392))
    for p, w, r, c in [((-32, -45, 60), 39600, 37, (1, .82, .67)), ((39, -28, 36), 21300, 31, (.68, .83, 1)), ((14, 26, 54), 49700, 24, (1, .88, .67))]:
        bpy.ops.object.light_add(type='AREA', location=p); l = bpy.context.object
        l.data.energy, l.data.size, l.data.color = w, r, c
        l.rotation_euler = (V((0, 0, 15))-l.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.ops.object.camera_add(); cam = sc.camera = bpy.context.object
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = float(os.environ.get('R_SCALE', '52'))
    sc.render.resolution_x, sc.render.resolution_y = [int(v) for v in os.environ.get('R_SIZE', '300x300').split('x')]
    look = V([float(v) for v in os.environ.get('R_LOOK', '0,-4,17').split(',')])
    angles = {'front': (38, 16), 'right': (-40, 14), 'side': (90, 5), 'back': (150, 20), 'game': (45, 30), 'ahead': (0, 8)}
    for clip in os.environ.get('R_CLIPS', 'Walk,Attack').split(','):
        for view in os.environ.get('R_VIEWS', 'front,side').split(','):
            a, e = [radians(v) for v in angles[view]]
            cam.location = look+V((sin(a)*cos(e), -cos(a)*cos(e), sin(e)))*120
            cam.rotation_euler = (look-cam.location).to_track_quat('-Z', 'Y').to_euler()
            for f in range(int(os.environ.get('R_FROM', '0')), min(LONG[clip], int(os.environ.get('R_TO', '999'))), int(os.environ.get('R_STEP', '4'))):
                show(clip, f+1)
                for i, o in enumerate(ground): o.location.y = ((i-14)+(2*f/LONG[clip] % 1 if clip == 'Walk' else 0))*rate/2
                sc.render.filepath = str(dest/('%s_%s_%03d.png' % (clip, view, f)))
                bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    model.out.mkdir(exist_ok=True, parents=True); model.game.mkdir(exist_ok=True, parents=True)
    names = [args[args.index('--only')+1]] if '--only' in args else list(model.COLOURS)
    for name in names:
        rate = make(name)
        if name == names[0]: measure(rate)
        if '--check' not in args: save(name)
    if '--preview' in args: preview(rate)
