"""Nigel's Idle with Friday in the backpack (user 2026-12-22: the tail slips in, she looks out of the gap and holds on to the edge).
Open look01/Nigel.blend in Blender 5.2; writes idle01/ (Nigel.blend, Nigel.glb, SlashArc.glb). Adds the clip Idle (480 passes, starts and ends in
Stand) and the shape key 'Flap lift' on the pack's flap. Everything else stays. Friday's part: recipes/friday/anim01.py (Peek)."""
from math import *
from pathlib import Path
from shutil import copyfile
import sys
import bpy
from mathutils import Matrix as M, Vector as V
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

# the flap gives way on Friday's side
def lifted(p):                                                         # the strap keeps its end at the buckle
    held = smooth((17.9-p.z)/1.2)*smooth(1.6-abs(p.x+2.2)/.8); w = smooth((-1.2-p.x)/2.4)*smooth((p.y-1.3)/1.6)*(1-held)
    q = about((-1.0, 1.4, 21.0), R(24*w, 31*w, 0))@p+V((-.12*w, .16*w, .16*w))
    c = V((-2.75, 2.95, 19.75)); d = q-c; r = V((d.x/1.45, d.y/1.55, d.z/1.75)).length                             # and arches around her head
    return c+d*(1+(max(1., 1/max(r, .2))-1)*w) if p.y > 1.6 else q
rig['Flap'] = 0.
for name in ('Pack flap', 'Traveller'):
    o = bpy.data.objects[name]; me = o.data; pack = o.vertex_groups['Pack'].index
    if not me.shape_keys: o.shape_key_add(name='Basis')
    key = o.shape_key_add(name='Flap lift', from_mix=False); key.value = 0.
    if name == 'Pack flap': ids = range(len(me.vertices))
    else:                                                              # strap and stitching on top of the flap
        ids = {i for f in me.polygons if me.materials[f.material_index].name.split('.')[0] == 'cord' for i in f.vertices if any(g.group == pack and g.weight > .5 for g in me.vertices[i].groups)}
    for i in ids:
        q = me.vertices[i].co
        if name == 'Traveller' and q.y < 3.85:                         # piping along the rim of the bag: bends down out of her way
            w = smooth((-.6-q.x)/1.2); key.data[i].co = V((q.x, q.y, min(q.z, 18.45+.25*(q.z-18.45)) if w >= 1 else q.z+(min(q.z, 18.45+.25*(q.z-18.45))-q.z)*w))
        else: key.data[i].co = lifted(q)
    if name == 'Traveller':                                            # the dark lining gives way as well: room for her behind the edge
        for i in {i for f in me.polygons if me.materials[f.material_index].name.startswith(('Deep suede', 'Russet hide')) for i in f.vertices if any(g.group == pack and g.weight > .5 for g in me.vertices[i].groups)}:
            q = me.vertices[i].co.copy(); w = smooth((-.4-q.x)/1.6)*smooth((q.z-18.55)/.45)*smooth((q.y-1.5)/.5); q.x += (-.75-q.x)*w; key.data[i].co = q
    d = key.driver_add('value').driver; v = d.variables.new(); v.name = 'f'; v.type = 'SINGLE_PROP'; v.targets[0].id = rig; v.targets[0].data_path = '["Flap"]'; d.expression = 'f'
for a in list(bpy.data.actions):
    if a.users and any(l for l in a.layers) and a.name in ('Stand', 'Walk', 'Run', 'Jump', 'LeapL', 'LeapR', 'Slash', 'SlashBack', 'SlashDown', 'Hit', 'Sleep', 'Death', 'ClimbUp', 'ClimbDown', 'Carry', 'CarryWalk', 'CarryJump', 'PickUp', 'Throw', 'PutDown'):
        end = action(a.name); rig['Flap'] = 0.
        for f in (1, end): rig.keyframe_insert(data_path='["Flap"]', frame=f)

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
props = [k for k in ('Flinch', 'Rest', 'LoadVisible', 'DropletsVisible', 'Ear sweep', 'Sleeve lift.L', 'Sleeve lift.R', 'Determined', 'Gasp', 'Palm support', 'Grip', 'Flap') if k in rig]
blinks = (30, 150, 206, NOTICE+8, NOTICE+70, TURNBACK+8, 430)
for t, m in enumerate(seq):
    for n in order:
        rest = rig.data.bones[n].matrix_local; b = rest.inverted()@(m[up[n]].inverted()@m[n] if up[n] else m[n])@rest; q = b.to_quaternion()
        if n in last: q.make_compatible(last[n])
        last[n] = q.copy(); p = rig.pose.bones[n]; p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = q; p.location = b.translation
        for x in ('location', 'rotation_quaternion'): p.keyframe_insert(data_path=x, frame=t+1)
    jig = .10*sin(t*.5)*smooth((t-IN-20)/20)*smooth((OUT-t)/20)
    val = {'Flinch': max([max(0., 1-abs(t-k-2.5)/2.8) for k in blinks]+[0.]), 'Flap': curve(t, [(TAIL_IN+8, 0), (TAIL_IN+16, .25), (TAIL_IN+30, 0), (IN-4, 0), (IN+4, .34), (IN+9, .22), (HAND2, .40), (EYES, .55), (EYES+8, .95), (SLIP+8, .80), (CHIN, 1.), (OUT-2, 1.), (OUT+10, .35), (OUT+18, .10), (OUT+24, 0), (TAIL_OUT, 0), (TAIL_OUT+8, .25), (TAIL_OUT+24, 0)])+jig*.3}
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
