"""Livelier Run, Jump and Slash plus LeapL / LeapR (running jumps) and SlashBack (return cut). Meshes, rig and the other clips stay.

Open run03/Nigel.blend in Blender 5.2; writes moves01/ next to the input (Nigel.blend, Nigel.glb, SlashArc.glb).
All clips 60 fps, one sample per logic pass. -y = forward, +x = Nigel's left. Times below are zero-based passes.
  Run        40 passes, 30 units per footfall, plays 1:1 at 1.5 units per pass. Left foot lands at 0, right foot at 20.
  Jump       standing jump, same marks as before: takeoff 12, apex 24, contact 36.
  LeapL / R  running jump, same marks; pass 36 IS Run pass 0 (left foot) / 20 (right foot), so the landing runs on.
  Slash      draw and cut in one motion (original: $FF113F counts 20 frames, the hit starts at 5), then the sword goes back.
  SlashBack  second cut from the end of the first, right to left, then the sword goes back.
  SlashDown  third cut (user 2026-12-21): wind-up = the pose of the concept art (hilt over the head, blade hanging in front, free hand
             out), then a chop from above with a step of ADVANCE units forward (the game moves Nigel, the clip keeps the planted foot).
`-- --only Run,Slash` builds only these, `-- --no-export` skips the GLBs (for quick looks)."""
from math import *
from pathlib import Path
import sys
import bpy
from mathutils import Matrix as M, Vector as V, Euler, Quaternion as Q

args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
only = args[args.index('--only')+1].split(',') if '--only' in args else ['Run', 'Jump', 'LeapL', 'LeapR', 'Slash', 'SlashBack', 'SlashDown']
sc = bpy.context.scene
source = Path(bpy.data.filepath)
assert source.parent.name == 'run03'
out = source.parent.parent/'moves01'
out.mkdir(parents=True, exist_ok=True)
bpy.context.preferences.filepaths.save_version = 0
rig = next(o for o in sc.objects if o.type == 'ARMATURE')
parts = [o for o in sc.objects if o.type == 'MESH' and o.parent == rig and o.name != 'Carried barrel' and not o.name.startswith('Hit fleck')]
hero = max(parts, key=lambda o: len(o.data.vertices))
T = M.Translation
sides = ((1, '.L'), (-1, '.R'))
SPEED = 1.5
STEP = 20                 # passes per footfall
CONTACT = 8               # passes a foot stays down
FLIGHT = [0]*13
for a in (4, 4, 3, 3, 3, 2, 2, 2, 2, 1, 1, 1): FLIGHT.append(FLIGHT[-1]+a)     # JumpAcceleration $00400C
FLIGHT += FLIGHT[12:24][::-1]+[0]*40                                          # the clips keep the baked arc, the game takes it out


def rx(a): return M.Rotation(radians(a), 4, 'X')
def ry(a): return M.Rotation(radians(a), 4, 'Y')
def rz(a): return M.Rotation(radians(a), 4, 'Z')
def rotate(p, r): return T(p)@r@T(-V(p))
def joint(n): return rig.data.bones[n].head_local.copy()
def smooth(x):
    x = min(1., max(0., x))
    return x*x*(3-2*x)
def aim(p, q, a, b): return T(a)@(q-p).rotation_difference(b-a).to_matrix().to_4x4()@T(-p)
def vec(mat, v): return mat.to_3x3()@v


def curve(t, keys):
    """monotone cubic through (time, value) keys"""
    if t <= keys[0][0]: return keys[0][1]
    if t >= keys[-1][0]: return keys[-1][1]
    sl = [(b[1]-a[1])/(b[0]-a[0]) for a, b in zip(keys, keys[1:])]
    ds = [0]+[2*a*b/(a+b) if a*b > 0 else 0 for a, b in zip(sl, sl[1:])]+[0]
    for i, ((x, y), (xx, yy)) in enumerate(zip(keys, keys[1:])):
        if t <= xx:
            d = xx-x; u = (t-x)/d
            return y+(yy-y)*u*u*(3-2*u)+d*u*(1-u)*((1-u)*ds[i]-u*ds[i+1])


def loop(t, keys, period):
    """smooth periodic curve through (time, value) keys (Catmull-Rom over uneven times)"""
    n = len(keys); t = (t-keys[0][0]) % period+keys[0][0]
    k = lambda i: (keys[i % n][0]+period*(i//n), keys[i % n][1])
    i = max(j for j in range(n) if keys[j][0] <= t)
    (x0, a), (x1, b), (x2, c), (x3, d) = (k(j) for j in range(i-1, i+3))
    m1 = ((c-b)/(x2-x1)*(x1-x0)+(b-a)/(x1-x0)*(x2-x1))/(x2-x0)
    m2 = ((d-c)/(x3-x2)*(x2-x1)+(c-b)/(x2-x1)*(x3-x2))/(x3-x1)
    h = x2-x1; u = (t-x1)/h
    return (2*u**3-3*u*u+1)*b+(u**3-2*u*u+u)*h*m1+(-2*u**3+3*u*u)*c+(u**3-u*u)*h*m2


# ---- the rig: rest geometry shared with slash05 / strike02 / shoulder02 -------------------------------------------------
S = M.Diagonal((.985, .985, .985, 1.))
def tr(pivot, delta, rot, scale):
    return S@T(V(pivot)+V(delta))@Euler(rot).to_matrix().to_4x4()@M.Diagonal((*scale, 1.))@T(-V(pivot))
sword = tr((3.75, -1, 13.4), (-.377, .08, 1.22), (.074, .05, .045), (1, 1, 1))
guard = sword@V((3.75, -1.08, 13.42))
axis = (sword.to_3x3()@V((.02, .85, -.54))).normalized()
edge = (sword.to_3x3()@V((0, .54, .85))).normalized()
flat = axis.cross(edge).normalized()
bladebasis = M((flat, axis, edge)).transposed().to_4x4()
offset = rz(-2)@rx(9.2)@M.Rotation(-.12, 4, axis)
guard += V((.32, 2.45, -1.30))
bladebasis = offset@bladebasis
axis = offset@axis; flat = offset@flat; edge = offset@edge
origin = guard-axis*2.08
L = 14.6
case0 = T(guard)@bladebasis
elbows, cuffs, palms = {}, {}, {}
for s, side in sides:
    b = tr((s*4.4, 0, 18), (-s*.21, -.41+.23*s, 1.66), (.045 if s == 1 else -.09, -.149 if s == 1 else .05, .036), (.858, .899, 1.076))
    elbows[side] = b@V((s*4.74, -.035, 15.10)); cuffs[side] = b@V((s*5.27, -1.23, 10.48)); palms[side] = b@V((s*5.34, -1.47, 9.3))
soles = {side: [v.co.copy()-joint('Boot'+side) for v in hero.data.vertices if v.co.z < .93 and v.co.x*s > 0] for s, side in sides}
HIP = V((0, 0, 13.07))
arms = ('Upper arm', 'Forearm', 'Hand', 'Curl')
tail = [b.name for b in rig.data.bones if b.name.startswith('Friday.')]
order = [b.name for b in rig.data.bones]
parent = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}


def action(name):
    ad = rig.animation_data; ad.action = bpy.data.actions[name]; ad.action_slot = ad.action.slots[0]
    return int(ad.action.frame_range[1])
def pose(t):
    f = t+1; sc.frame_set(floor(f), subframe=f-floor(f))
    return {p.name: p.matrix@p.bone.matrix_local.inverted() for p in rig.pose.bones}
def basis(m, n):
    rest = rig.data.bones[n].matrix_local
    return rest.inverted()@(m[parent[n]].inverted()@m[n] if parent[n] else m[n])@rest
def unbasis(m, n, b):
    rest = rig.data.bones[n].matrix_local; r = rest@b@rest.inverted()
    m[n] = m[parent[n]]@r if parent[n] else r
def blend(a, b, w, names=None):
    """pose between a and b, joint by joint in local space; names = only these bones (the others from a, carried along)"""
    m = {}
    for n in order:
        x = basis(a, n); u = w if names is None or n in names else 0
        if u:
            y = basis(b, n); q = x.to_quaternion(); r = y.to_quaternion()
            x = T(x.translation.lerp(y.translation, u))@q.slerp(r, u).to_matrix().to_4x4()
        unbasis(m, n, x)
    return m


action('Stand'); STAND = pose(0)
action('Slash'); GRASP = pose(0)['Hand.R'].inverted()@pose(0)['Blade']
OLDCUT = {i: pose(i*.25) for i in range(0, 54*4+1)}
def oldcut(t): return OLDCUT[min(216, max(0, round(t*4)))]
action('Run'); OLDRUN = pose(8)
CENTRE = cuffs['.R']-vec(GRASP, axis)*.62


# ---- building blocks ---------------------------------------------------------------------------------------------------
def torso(p, hips, chest, head):
    """p = pelvis shift; hips / chest = (yaw, lean, bank) in the world; head = (yaw, nod, bank) in the world"""
    m = {}
    m['Load base'] = M.Identity(4)
    h = T(p)@rotate(HIP, rz(hips[0])@ry(hips[2])@rx(hips[1]))
    waist = h@V((0, 0, 14.0))
    m['Hips'] = h
    m['Body'] = T(waist)@rz(chest[0])@ry(chest[2])@rx(chest[1])@T(-V((0, 0, 14.0)))
    neck = m['Body']@joint('Head')
    m['Head'] = T(neck)@rz(head[0])@ry(head[2])@rx(head[1])@T(-joint('Head'))
    return m


def arm(m, side, swing, out_, turn, bend, wrist=8, bow=6, curl=42):
    """free arm: swing + = back, out_ = away from the body, turn = across the chest, bend = elbow"""
    s = 1 if side == '.L' else -1
    sh = joint('Upper arm'+side)
    up = m['Body']@rotate(sh, rz(-s*turn)@ry(-s*out_)@rx(swing))
    fore = up@rotate(elbows[side], rz(-s*turn*.55)@rx(-bend))
    m['Upper arm'+side] = up; m['Forearm'+side] = fore
    m['Hand'+side] = fore@rotate(cuffs[side], rx(wrist)@ry(s*bow))
    m['Curl'+side] = m['Hand'+side]@rotate(joint('Curl'+side), ry(s*curl))


TOES = 18.6              # knee folds, laces and boots of the mesh look this far outwards at rest (his broad stand)
def hinged(p, q, a, b, n, s, out_):
    """bone p-q laid on a-b with its knee hinge on n (the shortest turn of `aim` rolls a lifted leg outwards); out_ = how far its front still looks outwards"""
    def frame(d, x): d = d.normalized(); x = (x-d*x.dot(d)).normalized(); return M((x, d, x.cross(d))).transposed()
    g = radians(TOES-out_); return T(a)@(frame(b-a, n)@frame(q-p, V((cos(g), s*sin(g), 0))).transposed()).to_4x4()@T(-p)
def leg(m, side, foot, rot, pole, out_=None, along=0.):
    """out_ = None: shortest turn (standing poses); a number: a true hinge, front of the leg this many degrees outwards. along = the boot follows the plane of the leg"""
    H, K, A = (joint(n+side) for n in ('Thigh', 'Shin', 'Boot'))
    h = m['Hips']@H; l1, l2 = (K-H).length, (A-K).length
    d = foot-h; r = d.length
    if r > l1+l2-.03:
        leg.over = max(leg.over, r-l1-l2+.03); foot = h+d*((l1+l2-.03)/r); d = foot-h; r = d.length
    d.normalize(); pole = (pole-d*pole.dot(d)).normalized(); a = (l1*l1-l2*l2+r*r)/(2*r)
    knee = h+d*a+pole*sqrt(max(.0001, l1*l1-a*a))
    if out_ is None: m['Thigh'+side] = aim(H, K, h, knee); m['Shin'+side] = aim(K, A, knee, foot)
    else:
        s = 1 if side == '.L' else -1; n = pole.cross(d).normalized()
        m['Thigh'+side] = hinged(H, K, h, knee, n, s, out_); m['Shin'+side] = hinged(K, A, knee, foot, n, s, out_)
        if along: rot = Q().slerp(V((1, 0, 0)).rotation_difference(n), along).to_matrix().to_4x4()@rot
    m['Boot'+side] = T(foot)@rot@T(-A)
leg.over = 0.


def sole(side, rot): return -min((rot@p).z for p in soles[side])      # ankle height with the boot on the floor
def lengths(side): return (joint('Shin'+side)-joint('Thigh'+side)).length, (joint('Boot'+side)-joint('Shin'+side)).length
def angles(h, foot, side):
    """thigh and shin angle (degrees, forward positive) of a leg seen from the side"""
    l1, l2 = lengths(side); y, z = -(foot.y-h.y), h.z-foot.z; r = min(hypot(y, z), l1+l2-.03)
    a = atan2(y, z); k = acos((l1*l1+r*r-l2*l2)/(2*l1*r)); th = a+k
    return degrees(th), degrees(atan2(y-l1*sin(th), z-l1*cos(th)))
def swing_leg(m, side, th, sh, pitch, x, yaw=6, lift=False, kx=None, out_=None, along=0.):
    """leg in the air from the thigh / shin angle, boot pitch (toe down positive). x = ankle, kx = knee, both counted outwards from the middle.
    Without kx a folded leg pushes the knee outwards twice as far as the ankle stands beside the hip (user 2026-12-23: 'die Knie wirken nach aussen gerichtet')"""
    s = 1 if side == '.L' else -1; l1, l2 = lengths(side); h = m['Hips']@joint('Thigh'+side); a, b = radians(th), radians(sh)
    foot = V((s*x, h.y-l1*sin(a)-l2*sin(b), h.z-l1*cos(a)-l2*cos(b)))
    rot = rz(-s*yaw)@rx(pitch) if out_ is None else rx(pitch)@rz(-s*(TOES-yaw))
    if lift: foot.z = max(foot.z, sole(side, rot)+lift)
    c = V((0, -cos(a), sin(a)))                                         # the knee's side of the thigh
    if kx is None: leg(m, side, foot, rot, c+V((s*.13, 0, 0)))
    else: leg(m, side, foot, rot, V((s*kx-h.x, -l1*sin(a), -l1*cos(a))), out_, along)


def lag(drive, freq, damp, amp, periodic):
    """follow-through: a damped spring pushed by `drive` (one value per pass), scaled to `amp` at its largest swing"""
    n = len(drive); x = v = 0.; w = tau*freq/60; res = []
    for i in range(n*(6 if periodic else 1)):
        for _ in range(4):
            v += (-w*w*x-2*damp*w*v+drive[i % n])/4; x += v/4
        res.append(x)
    res = res[-n:]; top = max(map(abs, res)) or 1.
    mean = sum(res)/n if periodic else 0.
    top = max(abs(r-mean) for r in res) or 1.
    return [(r-mean)*amp/top for r in res]


def accel(seq, n, p, periodic):
    P = [m[n]@p for m in seq]; k = len(P)
    g = (lambda i: P[i % k]) if periodic else (lambda i: P[min(k-1, max(0, i))])
    return [g(i+1)+g(i-1)-2*g(i) for i in range(k)]


def follow(seq, periodic, scale=1., stream=0., sheath=True, fade=lambda t: 1.):
    """hair, pack, sheath and Friday's tail trail behind the body instead of being glued to it"""
    n = len(seq); hat = accel(seq, 'Head', joint('Nape'), periodic); back = accel(seq, 'Body', joint('Pack'), periodic); hip = accel(seq, 'Hips', joint('Sword'), periodic)
    c = lambda a, i: [v[i] for v in a]
    nape = lag(c(hat, 2), 3.1, .30, 7*scale, periodic); napeside = lag([-v for v in c(hat, 0)], 2.6, .32, 6*scale, periodic)
    fringe = lag(c(hat, 2), 3.8, .34, 8*scale, periodic)
    pack = lag(c(back, 2), 3.6, .34, 5.5*scale, periodic); packlift = lag([-v for v in c(back, 2)], 3.8, .36, .42*scale, periodic); packside = lag(c(back, 0), 2.8, .35, 4*scale, periodic)
    case = lag(c(hip, 2), 3.0, .32, 7*scale, periodic); caseside = lag(c(hip, 0), 2.6, .35, 5*scale, periodic)
    lift = lag(c(back, 2), 2.0, .30, 16*scale, periodic); wag = lag(c(back, 0), 1.7, .28, 20*scale, periodic)
    yaw = [degrees(m['Body'].to_euler('ZYX').z) for m in seq]
    g = lambda a, i: a[int(floor(i)) % n]*(1-i % 1)+a[int(floor(i)+1) % n]*(i % 1) if periodic else a[max(0, min(n-1, int(i)))]
    for t, m in enumerate(seq):
        f = fade(t)
        m['Fringe'] = m['Head']@rotate(joint('Fringe'), rx(f*fringe[t]))
        m['Nape'] = m['Head']@rotate(joint('Nape'), rx(-f*(nape[t]+stream*.08))@ry(f*napeside[t]))
        m['Pack'] = m['Body']@T((0, 0, f*packlift[t]))@rotate(joint('Pack')+V((0, -1.6, 2.4)), rx(f*pack[t])@ry(f*packside[t]))
        if sheath:
            rel = OLDRUN['Hips'].inverted()@OLDRUN['Sword'] if periodic else STAND['Hips'].inverted()@STAND['Sword']
            pin = rel@case0@V((0, 2.46, 0))
            m['Sword'] = m['Hips']@rotate(pin, rx(-f*case[t])@rz(f*caseside[t]))@rel
            m['Blade'] = m['Sword']
        p = 'Pack'; N = len(tail)
        for j, name in enumerate(tail):                                 # every joint repeats the body's motion a little later
            u = (j+.5)/N; late = t-7.5*u
            sw = (g(wag, late)*1.5-.45*g(yaw, late))*f*(.35+.65*u); up = (g(lift, late)*1.2+stream)*f*(1-.45*u)
            base = STAND['Pack'].inverted()@STAND[name]
            prev = STAND['Pack'].inverted()@STAND[tail[j-1]] if j else M.Identity(4)
            rel = prev.inverted()@base
            m[name] = m[p]@rel@rotate(joint(name), ry(sw/3.4)@rx(up/3.2)); p = name


def write(name, seq, props=None):
    old = bpy.data.actions.get(name)
    if old: rig.animation_data.action = None; bpy.data.actions.remove(old)
    act = bpy.data.actions.new(name); act.use_fake_user = True
    rig.animation_data.action = act
    last = {}
    for t, m in enumerate(seq):
        for n in order:
            pb = rig.pose.bones[n]
            if n == 'Load base': b = M.Identity(4)
            else: b = basis(m, n)
            q = b.to_quaternion()
            if n in last: q.make_compatible(last[n])
            last[n] = q.copy(); pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = q; pb.location = b.translation
            for path in ('location', 'rotation_quaternion'): pb.keyframe_insert(data_path=path, frame=t+1)
        for k in ('Flinch', 'Rest', 'LoadVisible', 'DropletsVisible', 'Ear sweep', 'Sleeve lift.L', 'Sleeve lift.R', 'Determined', 'Gasp', 'Palm support', 'Grip'):
            rig[k] = float((props or {}).get(k, lambda t: 0.)(t)); rig.keyframe_insert(data_path='["%s"]' % k, frame=t+1)
    for i, m in enumerate(seq):
        real = pose(i)
        for n in ('Head', 'Hand.L', 'Hand.R', 'Boot.L', 'Boot.R', 'Blade', tail[-1]):
            e = max(abs(c) for row in real[n]-m[n] for c in row); assert e < .003, (name, i, n, e)
    print('CHECK', name, len(seq), 'poses', flush=True)


# ---- Run ---------------------------------------------------------------------------------------------------------------
CYC = 2*STEP
FRONT = -4.9                          # ankle at touchdown, in front of the pelvis
TOE, KNEE = 7, 5                      # boots / knees of the run look this many degrees outwards
KNEEPOLE = lambda s: V((s*.10, -1, 0))
def stance(side, u):
    """boot on the floor, u passes after touchdown: heel, flat, roll over the toe without sliding"""
    p = lambda v: curve(v, [(-1, -9), (0, -7), (1.6, 0), (4.4, 1), (6.3, 16), (8, 43), (9, 60)])
    s = 1 if side == '.L' else -1; n = 24; roll = 0.
    for i in range(n):
        a, b = p(u*i/n), p(u*(i+1)/n); roll += radians(b-a)*sole(side, rx((a+b)/2)@rz(-s*(TOES-TOE)))
    rot = rx(p(u))@rz(-s*(TOES-TOE))
    return V((s*1.55, FRONT+SPEED*u-roll, sole(side, rot))), rot, p(u)
def bounce(t):
    """pelvis height: free flight between two contacts, a soft spring while a foot is down"""
    t %= STEP; h = 1.75; n = STEP-CONTACT
    if t >= CONTACT:
        u = (t-CONTACT)/n; return -1.75+4*h*u*(1-u)
    u = t/CONTACT; return -1.75-4*(h*CONTACT/n)*u*(1-u)
def run_torso(t, big=0.):
    a = tau*t/CYC; b = 2*a
    # the pelvis leads, the shoulders answer about a pass and a half later, the head keeps its line but is not nailed down
    hips = (-15*cos(a+.38), 8+2.5*cos(b-.9), 5.5*sin(a+.35))
    chest = (19*cos(a+.10), 21+3.2*cos(b-1.55), -4.2*sin(a+.10))
    head = (3.2*cos(a-.35), 5+3.4*cos(b-2.35), -1.8*sin(a-.3))
    p = V((.62*sin(a+.62), -.35*cos(b-.6), bounce(t)))
    return torso(p, hips, chest, head)
ARM = [(-2, 62, 80), (5, 42, 70), (11, -4, 66), (18, -40, 88), (24, -24, 84), (31, 24, 64)]      # passes after this side's footfall, swing, elbow
def run_arm(u): return loop(u, [(a, b) for a, b, c in ARM], CYC), loop(u, [(a, c) for a, b, c in ARM], CYC)
def run_arms(m, t):
    for s, side in sides:
        u = t+(STEP if s < 0 else 0); sw, el = run_arm(u); front = smooth((22-sw)/60)
        arm(m, side, sw, (19 if s > 0 else 13)+5*(1-front), 3+15*front, el, wrist=6+13*sin(tau*(u-6)/CYC), bow=8, curl=44)
def air_keys(m, side):
    """thigh / shin / boot keys while this leg is off the floor, joined to the contact poses at both ends"""
    return [(11.5, -27, -84, 86), (15.5, -8, -110, 106), (19.5, 20, -104, 99), (23.5, 50, -74, 66), (27.5, 69, -36, 27), (31.5, 66, -3, -3), (35.5, 50, 13, -14), (38, 41, 9, -13)]
ends = {}
def run_pose(t):
    t %= CYC; m = run_torso(t)
    for s, side in sides:
        u = (t+(STEP if s < 0 else 0)) % CYC
        if u <= CONTACT:
            foot, rot, _ = stance(side, u); leg(m, side, foot, rot, KNEEPOLE(s), KNEE)
        else:
            if side not in ends:                                       # angles just before lift-off and after touchdown give the slopes
                ends[side] = []
                for v in (CONTACT-1, CONTACT, CYC, CYC+1):
                    tt = v-(STEP if s < 0 else 0); q = run_torso(tt); foot, rot, pit = stance(side, v % CYC)
                    leg(q, side, foot, rot, KNEEPOLE(s), KNEE)
                    ends[side].append((v, *angles(q['Hips']@joint('Thigh'+side), foot, side), pit, s*(q['Shin'+side]@joint('Shin'+side)).x))
            e = ends[side]; keys = e[:2]+air_keys(m, side)+e[2:]
            th, sh, pit = (loop(u, [(k[0], k[i]) for k in keys], 400) for i in (1, 2, 3))
            x = loop(u, [(7, 1.55), (8, 1.55), (14, 1.65), (20, 1.8), (28, 1.8), (35, 1.65), (40, 1.55), (41, 1.55)], 400)
            kx = loop(u, [(e[0][0], e[0][4]), (e[1][0], e[1][4]), (14, 2.08), (20, 2.05), (28, 1.98), (35, 1.82), (e[2][0], e[2][4]), (e[3][0], e[3][4])], 400)
            swing_leg(m, side, th, sh, pit, x, TOE, kx=kx, out_=KNEE, along=smooth((u-CONTACT)/5)*smooth((CYC-u)/5))
    run_arms(m, t)
    return m


# ---- Jump --------------------------------------------------------------------------------------------------------------
def track(t, *k): return curve(t, k)
def stand_foot(side): return STAND['Boot'+side]@joint('Boot'+side), STAND['Boot'+side].to_3x3().to_4x4()
def planted(side, heel):
    """standing foot with the heel raised by `heel` degrees over the resting toe"""
    p, r = stand_foot(side); toe = V((0, -3.4, -2.62)); rot = r@rx(heel); q = p+vec(r, toe)-vec(rot, toe); q.z = sole(side, rot)
    return q, rot
def jump_pose(t):
    k = lambda *a: curve(t, a)
    z = k((0, 0), (7, -3.6), (10, -1.2), (12, 1.35), (15, 1.0), (20, .2), (25, -.3), (31, .1), (36, -.35), (40, -4.6), (43, -4.3), (50, -.7), (56, 0), (60, 0))
    y = k((0, 0), (7, .9), (12, -.5), (20, -.4), (36, .1), (40, .75), (50, .1), (56, 0))
    yaw = k((0, 0), (7, 0), (12, 0), (18, 13), (24, 2), (30, -11), (36, -3), (42, 0), (60, 0))
    m = torso(V((0, y, z+FLIGHT[min(t, 60)])),
              (-yaw*.8, k((0, 0), (7, 13), (12, -5), (18, 5), (25, 10), (31, 3), (36, 4), (40, 15), (50, 3), (56, 0)), 0),
              (yaw, k((0, 0), (7, 30), (12, -5), (17, 7), (24, 17), (31, 9), (36, 9), (40, 33), (44, 30), (51, 6), (56, 0)), k((12, 0), (18, -5), (24, 0), (30, 5), (36, 0))),
              (yaw*.2, k((0, 0), (7, 12), (12, -14), (18, -7), (24, 5), (31, 13), (36, 8), (41, 17), (50, 2), (56, 0)), 0))
    # arms like the sprite (animation 36): away from the body, a little bent. Right fist forward with the left knee, then both open out
    # to the sides for balance over the top and on the way down, and drop with the landing
    arm(m, '.R', k((0, 0), (7, 48), (10, 10), (13, -40), (17, -58), (22, -30), (27, 2), (33, 6), (37, 2), (41, 26), (48, 8), (56, 0)),
        k((0, 6), (7, 16), (13, 24), (18, 36), (24, 50), (31, 64), (36, 56), (41, 30), (52, 8)), k((12, 0), (17, 2), (24, 0), (40, 4)),
        k((0, 20), (7, 28), (12, 34), (17, 52), (24, 38), (31, 22), (37, 24), (41, 40), (52, 22)), k((12, 0), (18, -8), (30, -12), (38, 10), (50, 4)))
    arm(m, '.L', k((0, 0), (7, 52), (10, 40), (14, 30), (18, 34), (23, 16), (28, -4), (33, -4), (37, 2), (41, 28), (48, 10), (56, 0)),
        k((0, 10), (7, 20), (13, 34), (18, 48), (25, 60), (31, 68), (36, 58), (41, 34), (52, 12)), k((12, 4), (24, 0), (40, 4)),
        k((0, 20), (7, 28), (12, 30), (18, 46), (25, 34), (31, 22), (37, 24), (41, 40), (52, 22)), k((12, 0), (18, 4), (30, -12), (38, 10), (50, 4)))
    for s, side in sides:
        if t <= 12 or t >= 36:
            heel = k((0, 0), (6, 0), (10, 22), (12, 46)) if t <= 12 else k((36, 16), (38, 0), (60, 0))
            foot, rot = planted(side, heel)
            foot.z += FLIGHT[min(t, 60)]; leg(m, side, foot, rot, V((s*(.16+.10*smooth(-z/4)), -1, 0)))
        else:
            def rim(v, heel):
                zz = {12: 1.35, 36: -.35}[v]; q = torso(V((0, {12: -.5, 36: .1}[v], zz)), (0 if v == 12 else 2.4, -5 if v == 12 else 4, 0), (0, 0, 0), (0, 0, 0))
                foot, _ = planted(side, heel); return angles(q['Hips']@joint('Thigh'+side), foot, side)
            a, b = rim(12, 46), rim(36, 16)
            if s > 0: keys = [(12, *a, 46), (17, 58, -52, 48), (21.5, 84, -34, 22), (26, 66, -30, 24), (31, 27, -8, 26), (36, *b, 16)]
            else: keys = [(12, *a, 46), (16, -22, -52, 74), (20.5, -14, -88, 96), (25.5, 36, -72, 60), (29.5, 52, -28, 14), (33, 27, -4, 6), (36, *b, 16)]
            th, sh, pit = (curve(t, [(q[0], q[i]) for q in keys]) for i in (1, 2, 3))
            x = abs(stand_foot(side)[0].x)
            swing_leg(m, side, th, sh, pit, curve(t, [(12, x), (18, 2.3), (30, 2.4), (36, x)]), yaw=curve(t, [(12, 8), (24, 6), (36, 8)]))
    return m


def leap_pose(t, first):
    """running jump: Run's own flight stretched to 24 passes and opened up. first = Run pass at lift-off (28 = left knee leads)"""
    lead, trail = ('.L', '.R') if first == 28 else ('.R', '.L'); d = 1 if lead == '.L' else -1
    if t <= 12: m = run_pose(first-12+t); return m
    if t >= 36: m = run_pose(first+12+t-36); return m
    r = first+curve(t, [(12, 0), (14, 1.0), (22, 5.2), (30, 9.0), (34, 11.0), (36, 12)])
    w = smooth((t-12)/7)*smooth((36-t)/8); e = lambda *a: curve(t, a)
    a = tau*r/CYC
    p = V((0, 0, bounce(first)+e((12, 0), (18, 1.0), (24, .7), (31, .9), (36, 0))+FLIGHT[t]))
    p.x = .62*sin(a+.62)*(1-w)
    mix = lambda x, y: x*(1-w)+y*w
    hips = (mix(-15*cos(a+.38), -d*20), mix(8+2.5*cos(2*a-.9), 7), mix(5.5*sin(a+.35), 0))
    chest = (mix(19*cos(a+.10), d*23), mix(21+3.2*cos(2*a-1.55), e((12, 14), (18, 9), (25, 19), (31, 20), (36, 17))), mix(-4.2*sin(a+.10), -d*5))
    head = (mix(3.2*cos(a-.35), d*4), mix(5+3.4*cos(2*a-2.35), e((12, 0), (18, -4), (25, 7), (31, 11), (36, 5))), 0)
    m = torso(p, hips, chest, head)
    for side in (lead, trail):
        s = 1 if side == '.L' else -1; u = r+(STEP if s < 0 else 0); sw, el = run_arm(u)
        if side == lead: tgt = (e((12, 30), (18, 62), (25, 50), (31, 24), (36, 40)), e((12, 20), (18, 46), (25, 66), (31, 60), (36, 26)), 2, e((12, 70), (18, 58), (25, 48), (36, 80)))
        else: tgt = (e((12, -30), (17, -62), (23, -58), (30, -44), (36, -40)), e((12, 18), (18, 38), (25, 52), (31, 48), (36, 20)), -4, e((12, 80), (17, 46), (25, 42), (36, 85)))
        front = smooth((22-sw)/60)
        arm(m, side, mix(sw, tgt[0]), mix((19 if s > 0 else 13)+5*(1-front), tgt[1]), mix(3+15*front, tgt[2]), mix(el, tgt[3]), wrist=mix(6+13*sin(tau*(u-6)/CYC), -6), bow=8, curl=44)
        run = run_pose(r);                                               # run angles at this moment
        h = run['Hips']@joint('Thigh'+side); kn = run['Thigh'+side]@joint('Shin'+side); an = run['Boot'+side]@joint('Boot'+side)
        th, sh = degrees(atan2(-(kn.y-h.y), h.z-kn.z)), degrees(atan2(-(an.y-kn.y), kn.z-an.z))
        f = vec(run['Boot'+side], V((0, -1, 0))); pit = degrees(atan2(-f.z, -f.y))
        if side == lead: k = (e((12, 66), (18, 88), (25, 80), (31, 60), (36, 45)), e((12, -40), (18, -26), (25, 4), (31, 16), (36, 8)), e((12, 30), (18, 26), (25, 2), (31, -10), (36, -9)))
        else: k = (e((12, -28), (17, -46), (24, -40), (30, -16), (36, 20)), e((12, -50), (17, -74), (24, -92), (30, -112), (36, -104)), e((12, 50), (17, 88), (24, 104), (30, 112), (36, 99)))
        def near(a, b): return b+((a-b+180) % 360-180)
        swing_leg(m, side, mix(th, k[0]), mix(sh, near(k[1], sh)), mix(pit, near(k[2], pit)), mix(s*an.x, 1.85), TOE, kx=mix(s*kn.x, 2.1), out_=KNEE, along=1)
    return m


# ---- Slash -------------------------------------------------------------------------------------------------------------
def heading(yaw, pitch): return rz(yaw)@rx(pitch)@V((0, -1, 0))
def weapon(yaw, pitch, roll): return rz(yaw)@rx(-pitch)@ry(roll-10)@rz(180)@bladebasis.inverted()      # as in strike02
def place(g, yaw, pitch, roll): return T(g)@weapon(yaw, pitch, roll)@T(-guard)
def spin(B):
    R = B.to_3x3()@bladebasis.to_3x3()@M.Rotation(pi, 3, 'Z'); d = -R.col[1]; yaw, pit = atan2(d.x, -d.y), asin(max(-1, min(1, d.z)))
    r = (M.Rotation(yaw, 3, 'Z')@M.Rotation(-pit, 3, 'X')).inverted()@R
    return degrees(yaw), degrees(pit), degrees(atan2(r[0][2], r[0][0]))+10
def near(a, b): return b+((a-b+180) % 360-180)


KNUCKLES = tr((-4.4, 0, 18), (.21, -.64, 1.66), (-.09, .05, .036), (.858, .899, 1.076))@V((-5.34, -1.47, 9.23))
# What a right arm can do (user 2026-12-21: 'keine Verdrehungen, die in der Realitaet nie funktionieren wuerden').
# elbow bend, forearm twist (0 = thumb up, - = palm down), wrist flex, wrist sideways (the glove holds the hilt diagonally, 30 = relaxed),
# all measured on the finished pose. Soft limits; outside them the cost climbs steeply.
LIMITS = {'bend': (4, 135), 'twist': (-92, 80), 'flex': (-48, 48), 'side': (-12, 60)}
def arm_angles(m, elbow, wrist):
    h = m['Body']@joint('Upper arm.R'); hand = m['Blade']@GRASP.inverted()
    u = (elbow-h).normalized(); f = (wrist-elbow).normalized(); k = vec(hand, KNUCKLES-CENTRE).normalized(); th = vec(m['Blade'], axis).normalized()
    up = -u-f*(-u).dot(f); t = th-f*th.dot(f)
    twist = degrees(atan2(f.dot(up.cross(t)), up.dot(t))) if up.length > .02 and t.length > .02 else 0.
    side = k-th*k.dot(th); fp = f-th*f.dot(th)
    return {'bend': degrees(u.angle(f)), 'twist': twist, 'flex': degrees(atan2(th.dot(fp.cross(side)), fp.dot(side))), 'side': degrees(asin(max(-1, min(1, f.dot(th)))))}
def arm_cost(m, elbow, wrist):
    a = arm_angles(m, elbow, wrist); c = 0.
    straight = min(1., max(0., (a['bend']-8)/40))                       # a straight arm turns in the shoulder as well
    for k, (lo, hi) in LIMITS.items():
        o = max(lo-a[k], a[k]-hi, 0.)*(straight if k == 'twist' else 1.); c += (o/10)**2
    c += (a['flex']/60)**2+((a['side']-28)/70)**2+(straight*(a['twist']+15)/140)**2
    u = m['Body'].to_3x3().inverted()@(elbow-m['Body']@joint('Upper arm.R')).normalized()
    c += 6*max(0., u.x-.25)**2*4+5*max(0., u.z-.05)**2*4                # upper arm: neither through the chest nor above the shoulder
    c += 8*max(0., u.y-.80)**2*4
    return c
def arm_ring(m):
    """all elbow places for this sword: [(angle, elbow, wrist)], shoulder to wrist fixed"""
    sh, el, cuff = joint('Upper arm.R'), elbows['.R'], cuffs['.R']; l1, l2 = (el-sh).length, (cuff-el).length
    l1 += 5*m.get('lift', 0.)                    # raised shoulder: the sleeve shape follows (fit01 / shoulder02)
    hand = m['Blade']@GRASP.inverted(); wrist = hand@CENTRE; h = m['Body']@sh; d = wrist-h; r = d.length; over = max(0., r-l1-l2+.02)
    if over: wrist = h+d*((l1+l2-.02)/r); d = wrist-h; r = d.length
    if r < abs(l1-l2)+.05: r = abs(l1-l2)+.05
    d.normalize(); e1 = V((0, 0, -1)); e1 = (e1-d*e1.dot(d)).normalized(); e2 = d.cross(e1); a = (l1*l1-l2*l2+r*r)/(2*r); q = sqrt(max(.0001, l1*l1-a*a))
    return over, [(i*7.5, h+d*a+(e1*cos(radians(i*7.5))+e2*sin(radians(i*7.5)))*q, wrist) for i in range(48)]
def arm_set(m, elbow, wrist):
    sh, el, cuff = joint('Upper arm.R'), elbows['.R'], cuffs['.R']; hand = m['Blade']@GRASP.inverted(); h = m['Body']@sh; fd = (wrist-elbow).normalized()
    m['Upper arm.R'] = T(elbow)@aim(sh, el, h, elbow).to_3x3().to_4x4()@T(-el)
    m['Forearm.R'] = T(elbow)@vec(hand, cuff-el).rotation_difference(fd).to_matrix().to_4x4()@hand.to_3x3().to_4x4()@T(-el)
    m['Hand.R'] = T(wrist)@hand.to_3x3().to_4x4()@T(-CENTRE)
    m['Curl.R'] = m['Hand.R']
def sword_arms(ms, name):
    """the elbow path for a whole clip: best joints in every pass, no jumps between passes (Viterbi over the elbow circle)"""
    rings = []; best = []; back = []
    for t, m in enumerate(ms):
        over, ring = arm_ring(m); rings.append((over, ring)); cost = [arm_cost(m, e, w) for _, e, w in ring]
        if not best: best = cost; back.append(None); continue
        step = []; frm = []; prev = rings[t-1][1]; hb, hp = m['Body'], ms[t-1]['Body']
        for i in range(48):
            here = hb.inverted()@ring[i][1]
            opts = [best[j]+.55*(here-hp.inverted()@prev[j][1]).length**2 for j in range(48)]
            j = min(range(48), key=opts.__getitem__); step.append(opts[j]+cost[i]); frm.append(j)
        best = step; back.append(frm)
    i = min(range(48), key=best.__getitem__); path = [i]
    for frm in back[:0:-1]: i = frm[i]; path.append(i)
    path.reverse(); el = [rings[t][1][i][1] for t, i in enumerate(path)]
    for t, m in enumerate(ms): arm_set(m, el[t], rings[t][1][0][2])
    return [(rings[t][0], arm_angles(m, el[t], rings[t][1][0][2]), arm_cost(m, el[t], rings[t][1][0][2])) for t, m in enumerate(ms)]


def sheath_hand(m):
    """left hand closed around the scabbard below its mouth"""
    side = '.L'; case = m['Sword']@case0; sh, el, cuff = joint('Upper arm.L'), elbows[side], cuffs[side]; l1, l2 = (el-sh).length, (cuff-el).length
    hold = case@V((0, 3.6, 0)); h = m['Body']@sh; ax = vec(case, V((0, 1, 0))).normalized()
    outw = (V((1, -.35, .25))-ax*V((1, -.35, .25)).dot(ax)).normalized()            # the palm lies on the outer face
    grip = hold+outw*.75; finger = (V((-.25, -.9, -.45))-ax*V((-.25, -.9, -.45)).dot(ax)).normalized()
    wrist = grip-finger*1.35+outw*.15; d = wrist-h; r = d.length
    if r > l1+l2-.02: wrist = h+d*((l1+l2-.02)/r); d = wrist-h; r = d.length
    d.normalize(); pole = V((.75, .8, -.25)); pole = (pole-d*pole.dot(d)).normalized(); a = (l1*l1-l2*l2+r*r)/(2*r)
    elbow = h+d*a+pole*sqrt(max(.0001, l1*l1-a*a))
    m['Upper arm.L'] = aim(sh, el, h, elbow); fore = aim(el, cuff, elbow, wrist)
    old = (palms[side]-cuff).normalized(); m['Forearm.L'] = fore
    turn = vec(fore, old).rotation_difference((finger+(wrist-elbow).normalized()*.9).normalized()).to_matrix().to_4x4()
    m['Hand.L'] = T(wrist)@turn@fore.to_3x3().to_4x4()@T(-cuff)
    m['Curl.L'] = m['Hand.L']@rotate(joint('Curl.L'), ry(58))


def out_case(p):
    """scabbard turned across the hips by the left hand, for a sword drawn p units: (yaw from the pelvis, pitch, roll, shift of the loop).
    Found by search over arm_cost: thumb up, wrist straight, elbow near a right angle for the whole pull"""
    return 126-2.2*p, 0., 34., V((.24*p, .02*p, -.08*p))
DRAWN = 8.                                # further out the arm would have to twist: the point leaves the scabbard while turning


def strike(name, n, body, feet_home, chest, pull, free, case, left, grip, home, feet=0., stance=None):
    """one sword clip. body(t) = moment of the approved cut (strike02) for torso and legs, chest(t) = (world yaw, weight) of the shoulders,
    pull(t) = units the sword is drawn while it is in the scabbard, free(t, in_scabbard) = sword in the hand outside (None = use pull),
    stance(t) = whole pose instead of the approved cut's body,
    case(t) = scabbard turned out, left(t) = left hand on it, grip(t) = right hand on the hilt, home(t) = back to Stand"""
    ms, loose = [], []
    for t in range(n):
        src = stance(t) if stance else oldcut(body(t)); m = blend(src, STAND, home(t)); m['lift'] = src.get('lift', 0.)
        yaw, w = chest(t)
        if w:
            a = degrees(m['Body'].to_euler('ZYX').z); piv = m['Hips']@V((0, 0, 14.)); turn = T(piv)@rz((yaw-a)*w)@T(-piv); hd = m['Head'].copy()
            for k in order:
                if k in ('Body', 'Pack') or k.startswith(('Friday', 'Upper', 'Fore', 'Hand', 'Curl')): m[k] = turn@m[k]
            m['Head'] = T(m['Body']@joint('Head'))@hd.to_3x3().to_4x4()@T(-joint('Head'))
        for k in ('Fringe', 'Nape'): m[k] = m['Head']@src['Head'].inverted()@src[k]
        for s, side in sides if not stance else ():                   # planted lunge of the cut, then one step home each
            fs = oldcut(max(body(t), feet)); a = fs['Boot'+side]@joint('Boot'+side); ra = fs['Boot'+side].to_quaternion(); b, rb = stand_foot(side); w = feet_home(t, side)
            if w > 0:
                a = oldcut(31)['Boot'+side]@joint('Boot'+side); ra = oldcut(31)['Boot'+side].to_quaternion()
                rot = ra.slerp(rb.to_quaternion(), w).to_matrix().to_4x4()@rx(14*sin(pi*w)); q = a.lerp(b, w); q.z = sole(side, rot)+1.15*sin(pi*w)
            else: rot = ra.to_matrix().to_4x4(); q = a
            leg(m, side, q, rot, V((s*.24, -1, 0)))
        hang = m['Hips']@STAND['Hips'].inverted()@STAND['Sword']; w = case(t); y, p, r = spin(hang); hy = degrees(m['Hips'].to_euler('ZYX').z)
        cy, cp, cr, shift = out_case(pull(t)); cy = near(cy+hy, y)
        o = weapon(y+(cy-y)*w, p+(cp-p)*w, r+(cr-r)*w); pin = hang@case0@V((0, 2.46, 0))+vec(m['Hips'], shift)*w
        m['Sword'] = T(pin-vec(o, axis)*2.46)@o@T(-guard)
        loose.append({k: m[k].copy() for k in order if k.endswith('.R') and k.startswith(arms)})
        inside = slid(m, pull(t)); f = free(t, inside); m['Blade'] = f if f is not None else inside
        ms.append(m)
    info = sword_arms(ms, name); seq = []
    for t, m in enumerate(ms):
        over, a, c = info[t]; g = grip(t)
        if over > .02 and free(t, m['Blade']) is not None: m['Blade'] = m['Hand.R']@GRASP     # out of reach: the sword follows the hand
        if g > .9: print('ARM', name, t, 'cost %.1f' % c, 'short %.1f' % over, {k: round(v) for k, v in a.items()}, flush=True)
        if g < 1:
            held = m; m = dict(m)
            for k in loose[t]: m[k] = loose[t][k]
            m = blend(m, held, g, [b+'.R' for b in arms]); m['Sword'], m['Blade'] = held['Sword'], held['Blade']
        w = left(t)
        if w > 0:
            held = dict(m); sheath_hand(held); keep = m['Sword'], m['Blade']; m = blend(m, held, w, [b+'.L' for b in arms]); m['Sword'], m['Blade'] = keep
        seq.append(m)
    return seq
CUT = 5                                   # the edge is free and the cut starts
def slid(m, p): return T(vec(m['Sword'], -axis)*p)@m['Sword']
def between(A, B, w, arcy=0., lift=0.):
    """sword on its way from A to B: guard on a line with a bulge, direction and roll turned evenly"""
    a, b = spin(A), spin(B); g = (A@guard).lerp(B@guard, w); k = 4*w*(1-w); g += V((0, -arcy*k, lift*k))
    return place(g, *[x+(near(y, x)-x)*w for x, y in zip(a, b)])
def way(t, keys):
    """sword through (pass, guard, yaw, pitch, roll) keys"""
    return place(V([curve(t, [(k[0], k[1][i]) for k in keys]) for i in range(3)]), *(curve(t, [(k[0], k[i]) for k in keys]) for i in (2, 3, 4)))
def settle(seq, a, b): return [blend(m, STAND, smooth((t-a)/(b-a))) if t > a else m for t, m in enumerate(seq)]


RETURN = [(28, (-11.6, -1.5, 13.4), -52, 8, 74), (32, (-8.6, -8.2, 14.6), 22, 22, 50)]           # sword from the follow-through round to the front
HOLD = 24                                 # user 2026-12-21: the sword waits at the end of a cut, that is the moment to press again
def slash():
    # passes -> moment of the approved cut: load, sweep (same speed as the original's hit frames), follow-through
    body = lambda t: curve(t, [(0, 12), (2, 14), (CUT, 16.8), (8, 20), (13, 27.5), (17, 31), (HOLD, 31.8), (31, 38), (41, 47), (47, 54)])
    IN, DOWN, REST = 37, 46, 60
    pull = lambda t: DRAWN*smooth((t-1.5)/(CUT-1.5)) if t < 17 else DRAWN*(1-smooth((t-IN)/(DOWN-IN)))
    def free(t, inside):
        if t < CUT: return None
        if t <= HOLD:
            b = oldcut(body(t))['Blade']; w = smooth((t-CUT+1)/3.5)
            if w < 1: b = between(inside, b, w, 1.5)
            return b
        if t < IN:
            a = oldcut(body(HOLD))['Blade']; y = spin(a); e = spin(inside); keys = [(HOLD, a@guard, *y)]+[(k[0], V(k[1]), *k[2:]) for k in RETURN]+[(IN, inside@guard, near(e[0], 60), e[1], e[2])]
            return way(t, keys)
    seq = strike('Slash', REST+1, body, lambda t, s: smooth((t-27)/11) if s == '.L' else smooth((t-38)/9),
                 lambda t: (curve(t, [(0, 14), (2, 9), (CUT, 3), (17, 3), (30, 5), (60, 5)]), 1-smooth((t-CUT)/3.5) if t < 20 else smooth((t-HOLD-3)/9)*(1-smooth((t-DOWN)/9))), pull, free,
                 lambda t: curve(t, [(0, .4), (2, 1), (7, 1), (13, 0), (27, 0), (IN-3, 1), (DOWN+1, 1), (DOWN+9, 0)]),
                 lambda t: curve(t, [(0, .6), (2, 1), (5, 1), (9, 0), (27, 0), (IN-4, 1), (DOWN+4, 1), (DOWN+11, 0)]),
                 lambda t: curve(t, [(0, .45), (2, 1), (DOWN, 1), (DOWN+9, 0)]), lambda t: smooth((t-27)/26))
    return settle(seq, DOWN+4, REST), dict(IN=IN, DOWN=DOWN, REST=REST)


BACK = 21                                 # end of the hold after the second cut
def slash_back():
    # the approved sweep backwards, with the pelvis a little ahead of the blade
    arcm = lambda t: curve(t, [(0, 30.5), (2.5, 28.5), (6, 21), (8.8, 17), (11.8, 14.5), (BACK, 13.6)])
    body = lambda t: curve(t, [(0, 29.5), (4, 23), (7, 18.5), (10, 15.5), (15, 14.5), (60, 14.5)])
    IN, DOWN, REST = 29, 38, 52
    pull = lambda t: DRAWN if t < IN else DRAWN*(1-smooth((t-IN)/(DOWN-IN)))
    def free(t, inside):
        if t <= BACK: return oldcut(arcm(t))['Blade']
        if t < IN: return between(oldcut(arcm(BACK))['Blade'], inside, smooth((t-BACK)/(IN-BACK)), 1.0, .5)
    seq = strike('SlashBack', REST+1, body, lambda t, s: smooth((t-22)/10) if s == '.L' else smooth((t-31)/9),
                 lambda t: (5, smooth((t-BACK+1)/9)*(1-smooth((t-DOWN)/9))), pull, free,
                 lambda t: curve(t, [(0, 0), (BACK-1, 0), (IN-2, 1), (DOWN+1, 1), (DOWN+9, 0)]), lambda t: curve(t, [(0, 0), (BACK-1, 0), (IN-2, 1), (DOWN+4, 1), (DOWN+11, 0)]),
                 lambda t: curve(t, [(0, 1), (DOWN, 1), (DOWN+9, 0)]), lambda t: smooth((t-22)/22), feet=16.)
    return settle(seq, DOWN+4, REST), dict(IN=IN, DOWN=DOWN, REST=REST)


ADVANCE = 12.                             # units the game moves Nigel forward during the chop
def advance(t): return ADVANCE*smooth((t-10)/6)
def beat(t): return curve(t, [(0, 0), (6, 5), (11, 7.4), (13, 9), (18, 14)]) if t < 18 else t-4     # pass of the clip -> moment of the drawing below: raise, hold, chop
def swordkeys(t, keys):
    """sword through (pass, hand, yaw, pitch, roll): hand = middle of the wrist strap; directions turn as quaternions, pitch may go over the top"""
    q = [weapon(*k[2:]).to_quaternion() for k in keys]
    for a, b in zip(q, q[1:]): b.make_compatible(a)
    i = max(0, max([j for j, k in enumerate(keys) if k[0] <= t], default=0)); i = min(i, len(keys)-2)
    w = min(1., max(0., (t-keys[i][0])/(keys[i+1][0]-keys[i][0])))
    o = q[i].slerp(q[i+1], w)
    R = o.to_matrix().to_4x4(); hand = V([curve(t, [(k[0], k[1][n]) for k in keys]) for n in range(3)])
    grip = GRASP.inverted()                                              # wrist strap seen from the sword
    return T(hand-vec(R, grip@CENTRE))@R
def slash_down():
    IN, DOWN, REST = 38, 47, 61
    k = lambda t, *a: curve(beat(t), a)
    c = lambda t, *a: curve(t, a)
    lunge = {side: oldcut(20)['Boot'+side]@joint('Boot'+side) for _, side in sides}; turn = {side: oldcut(20)['Boot'+side].to_3x3().to_4x4() for _, side in sides}
    def stance(t):
        adv = advance(t)
        z = k(t, (0, -2.6), (5, -2.1), (8, -1.3), (11, -2.8), (14, -4.5), (20, -4.3), (28, -3.0), (36, -.7), (44, 0))
        y = k(t, (0, -2.6), (5, -1.9), (8, -1.0), (12, -3.2), (15, -3.8), (22, -3.8), (28, -2.9), (36, -.6), (42, 0))
        m = torso(V((k(t, (0, 0), (6, .5), (13, -.3), (24, 0)), y, z)),
                  (k(t, (0, 8), (5, -14), (8, -20), (13, 12), (20, 10), (32, 0)), k(t, (0, 5), (6, -5), (9, -3), (14, 14), (20, 13), (34, 0)), 0),
                  (k(t, (0, 40), (5, -12), (8, -30), (13, 20), (20, 17), (32, 5), (60, 0)), k(t, (0, 14), (6, -7), (9, -6), (14, 36), (20, 33), (31, 9), (44, 2)), k(t, (0, 0), (7, -5), (13, 4), (24, 0))),
                  (k(t, (0, 0), (6, -4), (13, 2), (30, 0)), k(t, (0, 5), (6, 0), (10, 2), (14, 19), (20, 14), (32, 6), (44, 0)), 0))
        # free hand: reaching out in front with open fingers (concept art), then pulled back to the hip as the blade comes down
        arm(m, '.L', k(t, (0, 10), (5, -78), (8, -84), (12, 10), (15, 52), (21, 44), (30, 10)), k(t, (0, 22), (6, 20), (13, 24), (30, 14)), k(t, (0, 4), (6, 10), (13, 0)),
            k(t, (0, 50), (6, 16), (9, 14), (14, 78), (21, 70), (30, 40)), wrist=k(t, (0, 8), (5, -38), (9, -38), (13, 8)), bow=4, curl=k(t, (0, 40), (4, 2), (9, 2), (13, 46)))
        for n in arms: m[n+'.R'] = m['Body']@STAND['Body'].inverted()@STAND[n+'.R']
        for n in ('Fringe', 'Nape', 'Pack', *tail): m[n] = (m['Head'] if n in ('Fringe', 'Nape') else m['Body'])@STAND['Head' if n in ('Fringe', 'Nape') else 'Body'].inverted()@STAND[n]
        m['Sword'] = m['Hips']@STAND['Hips'].inverted()@STAND['Sword']; m['Blade'] = m['Sword']
        m['lift'] = LIFT(beat(t))
        for s, side in sides:
            home, rh = stand_foot(side); ra = turn[side]; a = lunge[side].copy()
            if s > 0:                                                    # left boot planted while the body passes over it, heel up, then one step home
                heel = k(t, (6, 0), (12, 46), (22, 42)); w = smooth((t-24)/9); tip = V((0, -3.4, -2.62)); rot = ra@rx(heel)
                p = a+V((0, adv, 0))+vec(ra, tip)-vec(rot, tip)
                if w > 0: rot = rot.to_quaternion().slerp(rh.to_quaternion(), w).to_matrix().to_4x4()
                p = p.lerp(home, w); p.z = sole(side, rot)+1.5*sin(pi*w)
            else:                                                        # right boot: long step through, lands with the cut, later back under the body
                w = smooth((beat(t)-4)/8); front = V((-2.6, -9.0, 0)); rot = (ra.to_quaternion().slerp(rz(9).to_quaternion(), w)).to_matrix().to_4x4()@rx(k(t, (4, 0), (6.5, 30), (10, -16), (12.5, 0)))
                p = (a+V((0, adv*(1-w), 0))).lerp(front, w); p.z = sole(side, rot)+3.0*sin(pi*w)
                u = smooth((t-31)/10)
                if u > 0: rot = rot.to_quaternion().slerp(rh.to_quaternion(), u).to_matrix().to_4x4(); p = p.lerp(home, u); p.z = sole(side, rot)+1.2*sin(pi*u)
            o0, leg.over = leg.over, 0.; leg(m, side, p, rot, V((s*.24, -1, 0)))
            if leg.over > .1: print('OVER leg', t, side, round(leg.over, 2))
            leg.over = max(o0, leg.over)
        return m
    pull = lambda t: DRAWN if t < IN else DRAWN*(1-smooth((t-IN)/(DOWN-IN)))
    def free(t, inside):
        if t >= IN: return None
        e = spin(inside); hand = inside@GRASP.inverted()@CENTRE
        keys = DOWNKEYS+[(beat(IN), tuple(hand), *e)]
        return swordkeys(beat(t), keys)
    seq = strike('SlashDown', REST+1, None, None, lambda t: (0, 0), pull, free,
                 lambda t: c(t, (0, 0), (27, 0), (IN-3, 1), (DOWN+1, 1), (DOWN+9, 0)), lambda t: c(t, (0, 0), (27, 0), (IN-4, 1), (DOWN+4, 1), (DOWN+11, 0)),
                 lambda t: c(t, (0, 1), (DOWN, 1), (DOWN+9, 0)), lambda t: 0., stance=stance)
    w = {n: [m[n].copy() for m in seq] for n in ('Sword', 'Blade')}; follow(seq, False, .8, 0., sheath=False, fade=lambda t: smooth(t/4)*smooth((REST-t)/12))
    for i, m in enumerate(seq): m['Sword'], m['Blade'] = w['Sword'][i], w['Blade'][i]
    return settle(seq, DOWN+4, REST), dict(IN=IN, DOWN=DOWN, REST=REST)
def LIFT(t): return curve(t, [(1, 0), (5, .5), (9, .5), (12, .1), (14, 0)])
# pass, wrist, blade yaw, pitch (over 90 = pointing back over the head), roll
DOWNKEYS = [(0, (3.6, -8.6, 14.8), 125, 0, 88), (3, (-.6, -9.6, 19.0), 104, -14, 112), (5, (-4.8, -8.0, 22.6), 80, -22, 130), (7, (-5.7, -6.2, 23.8), 100, -4, 136),
            (9, (-6.3, -5.4, 23.6), 1, 140, 9), (11, (-5.1, -11.8, 20.4), 1, 83, 9), (12.5, (-4.0, -15.6, 13.7), 8, 27, 11), (14, (-2.9, -14.2, 8.0), 4, -18, 10),
            (20, (-3.0, -14.0, 8.2), 7, -19, 13), (26, (-6.5, -12.2, 13.0), 39, 2, 60)]          # found with arm_cost, edge leading in the chop


# ---- build -------------------------------------------------------------------------------------------------------------
# The closed glove was tied to the drawn blade; now it can also close around the hilt in the sheath.
rig['Grip'] = 0.
drv = next(d for d in hero.data.shape_keys.animation_data.drivers if 'Sword grip' in d.data_path).driver
if not any(v.name == 'grip' for v in drv.variables):
    v = drv.variables.new(); v.name = 'grip'; v.type = 'SINGLE_PROP'; v.targets[0].id = rig; v.targets[0].data_path = '["Grip"]'
    drv.expression = 'max(min(1.0, x*x+y*y+z*z), grip)'
for a in list(bpy.data.actions):
    if a.name in ('Stand', 'Walk', 'Hit', 'Sleep', 'Death', 'ClimbUp', 'ClimbDown', 'Carry', 'CarryWalk', 'CarryJump', 'PickUp', 'Throw', 'PutDown'):
        end = action(a.name); rig['Grip'] = 0.
        for f in (1, end): rig.keyframe_insert(data_path='["Grip"]', frame=f)

results = {}
if 'Run' in only:
    seq = [run_pose(t) for t in range(CYC)]; follow(seq, True, 1., 16.); seq.append({k: v.copy() for k, v in seq[0].items()})
    for t, m in enumerate(seq):
        for s, side in sides:
            u = (t+(STEP if s < 0 else 0)) % CYC; low = min((m['Boot'+side]@(joint('Boot'+side)+p)).z for p in soles[side])
            assert low > -.02, ('floor', t, side, low)
            if u <= CONTACT: assert low < .02, ('contact', t, side, low)
            elif 9.5 < u < 38.5: assert low > .1, ('drag', t, side, round(low, 2))
    write('Run', seq); results['Run'] = seq; print('CHECK Run overreach', round(leg.over, 3), flush=True)
if 'Jump' in only:
    seq = [jump_pose(t) for t in range(61)]; follow(seq, False, .9, 0., fade=lambda t: smooth(t/8)*smooth((60-t)/12))
    ease = lambda t: max(1-smooth(t/6), smooth((t-46)/12)); seq = [blend(m, STAND, ease(t)) if ease(t) else m for t, m in enumerate(seq)]
    write('Jump', seq); results['Jump'] = seq
for name, first in (('LeapL', 28), ('LeapR', 8)):
    if name in only:
        seq = [leap_pose(t, first) for t in range(61)]; follow(seq, False, 1., 14.); write(name, seq); results[name] = seq
for name, make in (('Slash', slash), ('SlashBack', slash_back), ('SlashDown', slash_down)):
    if name in only:
        seq, mark = make(); sword_seq = [(m['Sword'].copy(), m['Blade'].copy()) for m in seq]
        for m, (a, b) in zip(seq, sword_seq): m['Sword'], m['Blade'] = a, b
        write(name, seq, {'Determined': lambda t, mk=mark: curve(t, [(0, .5), (3, 1.), (HOLD, 1.), (mk['IN'], .5), (mk['DOWN'], .0)]) if name == 'Slash' else curve(t, [(0, 1.), (mk['IN']-9, 1.), (mk['IN'], .5), (mk['DOWN'], .0)]),
                          'Sleeve lift.R': lambda t: LIFT(beat(t)) if name == 'SlashDown' else 0.,
                          'Grip': lambda t, mk=mark: curve(t, [(0, .4), (2, 1.), (mk['DOWN']+1, 1.), (mk['DOWN']+5, 0.)])})
        results[name] = seq
        print('CHECK', name, 'leg overreach', round(leg.over, 2), mark, flush=True)


# ---- sword trail: the approved 'Wide arc' (slash05 / strike01), swept along the new cuts --------------------------------
def trail(name, prefix, t0, t1):
    """five strokes with one shape key per pass between t0 and t1 + 6 (zero-based pass = key name)"""
    action(name); pts = []
    for i in range(int((t1-t0)*8)+9):
        sc.frame_set(floor(t0+i/8)+1, subframe=(t0+i/8) % 1); pb = rig.pose.bones['Blade']; pts.append(pb.matrix@pb.bone.matrix_local.inverted())
    span0 = t1-t0; obs = []
    for j, (inset, width, span, off) in enumerate([(0, .36, 1.03, .016), (4.20, .214, .81, .055), (8.22, .169, .60, .085), (11.74, .116, .475, .122), (0, 0, 1.03, .024)]):
        wash = j == 4; cols = 9 if wash else 2; rows = 65; me = bpy.data.meshes.new(prefix+' path')
        def shape(t):
            end = min(t1, t-off); begin = max(t0, t-span*span0)
            if end < begin: begin = end = t0
            fade = min(1., (end-begin)/2.2)*max(0., min(1., (t1+5.6-t)/4.3)); vs = []
            for n in range(rows):
                u = n/(rows-1); f = (begin+(end-begin)*u-t0)*8; i = int(f); tip = L-.065-.21*(1-u)**2; taper = sin(pi*u)**.52*fade*(.58+.65*u)
                for c in range(cols):
                    ac = c/(cols-1)
                    dist = tip-(1-ac)*12.80*(1-(1-u)**2.1)*fade if wash else tip-inset+width*taper*(2*ac-1)
                    p = guard+axis*dist+flat*(.026 if wash else .079); vs.append((pts[i]@p).lerp(pts[i+1]@p, f-i))
            return vs
        me.from_pydata(shape(t0), [], [(n, n+1, n+1+cols, n+cols) for n in range((rows-1)*cols) if n % cols < cols-1])
        uv = me.uv_layers.new(name='Fade')
        for lp in me.loops: r, c = divmod(lp.vertex_index, cols); uv.data[lp.index].uv = (r/(rows-1), c/(cols-1))
        o = bpy.data.objects.new('%s stroke %d' % (prefix, j), me); sc.collection.objects.link(o); obs.append(o)
        me.materials.append(STROKE[j]); o.shape_key_add(name='Basis')
        for t in range(int(ceil(t0)), int(t1)+6):
            k = o.shape_key_add(name=str(t))
            for p, v in zip(k.data, shape(t)): p.co = v
            for dt, val in ((-1, 0), (0, 1), (1, 0)): k.value = val; k.keyframe_insert(data_path='value', frame=t+1+dt)
        o.data.shape_keys.animation_data.action.name = prefix+' stroke %d' % j
    return obs
if any(n.startswith('Slash') for n in only):
    STROKE = [bpy.data.objects['Wide stroke %d' % j].data.materials[0] for j in range(5)]
    for o in [o for o in bpy.data.objects if o.name.startswith(('Wide stroke', 'Slash preview'))]: bpy.data.objects.remove(o)
    arcs = []
    if 'Slash' in only: arcs += trail('Slash', 'Wide', CUT-.5, 14.5)
    if 'SlashBack' in only: arcs += trail('SlashBack', 'Back', 1., 12.5)
    if 'SlashDown' in only: arcs += trail('SlashDown', 'Down', 13., 18.)
action('Stand'); sc.frame_start = 1; sc.frame_end = 217; sc.frame_step = 1; sc.render.fps = 60; sc.frame_set(1)
if '--no-export' not in args:
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = rig
    for o in [rig, *parts]: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(out/'Nigel.glb'), export_format='GLB', use_selection=True, export_animations=True, export_frame_range=False,
                              export_force_sampling=True, export_anim_slide_to_zero=True)
action('Stand'); sc.frame_end = 60; sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Nigel.blend'), compress=True)
if '--no-export' not in args:                              # after saving: the trail for the game (no previews, no drivers)
    bpy.ops.object.select_all(action='DESELECT')
    for o in arcs:
        o.data.shape_keys.animation_data_clear(); o.select_set(True)
        for k in o.data.shape_keys.key_blocks: k.value = 0.
    bpy.context.view_layer.objects.active = arcs[0]
    bpy.ops.export_scene.gltf(filepath=str(out/'SlashArc.glb'), use_selection=True, export_morph=True, export_morph_normal=False, export_animations=False,
                              export_apply=False, export_materials='PLACEHOLDER', export_yup=True)
print('DONE', out, flush=True)
