"""rigkit.py - skeleton, skin, poses, checks, export and pictures for figures on two legs with a weapon in the right hand (2026-12-23; taken over from recipes/kayla_moves.py, used by wally_moves.py, nole_moves.py).
All lengths are final units.  His left side is +X, he looks along -Y.  A pose is a dictionary (see BASE); a clip is a function frame -> matrices per bone ("moves the rest pose to here")."""
import os
import sys
from math import sin, cos, pi, tau, radians, degrees
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector as V, Matrix as M
from joints import check_arm, arm_angles
from nigelwalk import NigelWalk, align, joint, pivot, step
T = M.Translation
def rx(a): return M.Rotation(a, 4, 'X')
def ry(a): return M.Rotation(a, 4, 'Y')
def rz(a): return M.Rotation(a, 4, 'Z')
def turn3(q): return rz(q[2])@rx(q[0])@ry(q[1])
SIDES = {'.L': 1, '.R': -1}


def frame(a, b):
    a = a.normalized()
    b = (b-a*b.dot(a)).normalized()
    return M((a, b, a.cross(b))).transposed()


def along(p, a, b):
    d = b-a
    return (p-a).dot(d)/d.length_squared


def thin(man, shares):
    """fewer triangles, group by group"""
    bpy.context.view_layer.objects.active = man
    count = lambda: sum(len(p.vertices)-2 for p in man.data.polygons)
    before = count()
    for g, share in shares.items():
        i = man.vertex_groups[g].index
        own = {v.index for v in man.data.vertices if v.groups and v.groups[0].group == i}
        part = sum(len(p.vertices)-2 for p in man.data.polygons if p.vertices[0] in own)
        m = man.modifiers.new('Thin', 'DECIMATE')
        m.vertex_group, m.vertex_group_factor, m.use_collapse_triangulate = g, 1000, True
        m.ratio = 1-part*(1-share)/count()
        bpy.ops.object.modifier_apply(modifier=m.name)
    print(man.name, 'triangles', before, '->', count(), flush=True)


def fist_place(standing, rest):
    """grip seen from the shoulder when the right arm (rest: hanging) takes the path of the standing model with the shaft upright"""
    kn, th = rest['hands']['.R']; q = rest['grip']-rest['arm']['.R'][2]
    f = (standing[2]-standing[1]).normalized(); a = V((0, 0, 1))-f*f.z; a.normalize()
    return standing[2]-standing[0]+f*q.dot(kn)+a*q.dot(th)+f.cross(a)*q.dot(kn.cross(th))


def mix(a, b, t):
    o = {}
    for q in a:
        if isinstance(a[q], (tuple, V)): o[q] = tuple(u+(v-u)*t for u, v in zip(a[q], b[q]))
        elif isinstance(a[q], (int, float)): o[q] = a[q]+(b[q]-a[q])*t
        else: o[q] = a[q] if t < .5 else b[q]
    return o


def play(keys, f):
    """keys = [(frame, pose, way there)]: s soft, i speeds up, o slows down, l even"""
    for (f0, a, _), (f1, b, e) in zip(keys, keys[1:]):
        if f <= f1:
            t = min(1, max(0, (f-f0)/(f1-f0))); return mix(a, b, {'s': t*t*(3-2*t), 'i': t*t, 'o': 1-(1-t)**2, 'l': t}[e])
    return keys[-1][1]


class Rig:
    SOLE = .8                                             # how high the sole of a foot reaches; more for big round toes, else they dip into the ground
    def __init__(self, name, man, rest, hipc, waist, neck, skin, extra=(), weapon=None, foot='Foot%d', others=()):
        """skin(group, p) -> {bone: weight}; extra = [(bone, head, tail, parent)]; others = [(object, bone)] = more objects, each on one bone; weapon = object that hangs on the bone Weapon"""
        self.name, self.man, self.weapon, self.waist, self.neck = name, man, weapon, waist, neck
        self.legs, self.arm, self.hands, self.grip = rest['legs'], rest['arm'], rest['hands'], rest.get('grip')
        self.mid = (self.legs['.L'][0]+self.legs['.R'][0])/2 if self.legs else V(hipc)   # legs = {}: a figure that floats
        self.roll = False                                 # True: the upper arm turns about itself with the elbow (an arm out of a round hole)
        sc = self.sc = bpy.context.scene
        data = bpy.data.armatures.new(name)
        rig = self.rig = bpy.data.objects.new(name+'Rig', data)
        sc.collection.objects.link(rig)
        bpy.context.view_layer.objects.active = rig
        bpy.ops.object.mode_set(mode='EDIT')

        def bone(n, a, b, parent=None):
            e = data.edit_bones.new(n)
            e.head, e.tail = a, b
            if parent:
                e.parent = data.edit_bones[parent]
        bone('Hips', hipc, waist); bone('Chest', waist, neck, 'Hips'); bone('Head', neck, neck+V((0, -1, 6)), 'Chest')
        for n, (H, K, A) in self.legs.items():
            bone('Thigh'+n, H, K, 'Hips'); bone('Shin'+n, K, A, 'Thigh'+n); bone('Foot'+n, A, A+V((0, -4, -1.5)), 'Shin'+n)
        for n in (SIDES if self.arm else ()):             # arm = {}: a figure without arms (bird)
            S, E, W = self.arm[n]
            bone('Upper'+n, S, E, 'Chest'); bone('Fore'+n, E, W, 'Upper'+n); bone('Hand'+n, W, W+self.hands[n][0]*2, 'Fore'+n)
        if weapon:
            bone('Weapon', self.grip, self.grip+self.hands['.R'][1]*4, 'Hand.R')
        for q in extra:
            bone(*q)
        bpy.ops.object.mode_set(mode='OBJECT')
        self.bones = [b.name for b in data.bones]
        names = {g.index: g.name for g in man.vertex_groups}
        self.kind = [names[v.groups[0].group] for v in man.data.vertices]
        weights = [skin(g, v.co) for g, v in zip(self.kind, man.data.vertices)]
        man.vertex_groups.clear()
        made = {b: man.vertex_groups.new(name=b) for b in self.bones}
        for i, w in enumerate(weights):
            total = sum(w.values())
            for b, x in w.items():
                if x > .0005:
                    made[b].add([i], x/total, 'REPLACE')
        if weapon:
            weapon.vertex_groups.clear()
            weapon.vertex_groups.new(name='Weapon').add(range(len(weapon.data.vertices)), 1, 'REPLACE')
        self.others = [ob for ob, _ in others]
        for ob, b in others:
            ob.vertex_groups.clear()
            ob.vertex_groups.new(name=b).add(range(len(ob.data.vertices)), 1, 'REPLACE')
        for ob in [man, weapon]+self.others:
            if ob:
                ob.parent = rig
                ob.modifiers.new('Pose', 'ARMATURE').object = rig
        self.feet = {n: foot % s for n, s in SIDES.items()}
        self.soles = {n: [v.co-self.legs[n][2] for v, g in zip(man.data.vertices, self.kind) if g == self.feet[n] and v.co.z < self.SOLE] for n in self.legs}
        self.FREE = {'.L': 10., '.R': 5.}
        self.BASE = dict(hip=(0, 0, 0), hipr=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), headp=(0, 0, 0), knee=(0, -1, 0),
                         l=(2.6, -1, -10), lp=(1, .8, -.2), r=(-2.6, -1, -10), rp=(-1, .8, -.2), g=None, d=(0, 0, 1))
        for n, w_ in (('.L', 'fl'), ('.R', 'fr')):
            if self.legs:
                self.BASE[w_] = (self.legs[n][2].x, self.legs[n][2].y, 0, 0, 0)
        self.LIMIT_WARN = .12

    def nigel(self, glb, stride=1.):
        self.w = NigelWalk(glb, self.legs, self.soles, 1., stride)
        return self.w

    # ---- arms -------------------------------------------------------------------------------------------------
    def fold(self, mat, n, wr, pole, hand=None):
        """arm from its shoulder on the chest to the wrist, elbow towards pole; a hand without own turn follows the forearm so that nothing is wrung"""
        S, E, W = self.arm[n]; s = SIDES[n]; sh = mat['Chest']@S
        reach = (E-S).length+(W-E).length-.05
        if (wr-sh).length > reach:
            wr = sh+(wr-sh).normalized()*reach
        el = joint(sh, wr, (E-S).length, (W-E).length, pole)
        up = align(S, E, sh, el)
        if self.roll:
            up = T(sh)@(frame(el-sh, wr-el)@frame(E-S, W-E).transposed()).to_4x4()@T(-S)
        fo = (up.to_3x3()@(W-E)).rotation_difference(wr-el).to_matrix()@up.to_3x3()
        axis = (wr-el).normalized()
        if hand is None:
            ch = mat['Chest'].to_3x3()@V((0, -1, 0)); kn, th = self.hands[n]
            hand = min((M.Rotation(radians(v), 3, axis)@fo for v in range(-180, 180, 4)), key=lambda h: abs(arm_angles(s, sh, el, wr, h@kn, h@th, ch)['twist']-self.FREE[n]))
        q = (hand@fo.transposed()).to_quaternion()
        roll = 2*np.arctan2(V((q.x, q.y, q.z)).dot(axis), q.w); roll = (roll+pi) % tau-pi
        mat['Upper'+n] = up
        mat['Fore'+n] = T(el)@(M.Rotation(roll*.5, 3, axis)@fo).to_4x4()@T(-E)
        mat['Hand'+n] = T(wr)@hand.to_4x4()@T(-W)

    def hold(self, mat, g, d, pole, lean=0., edge=None):
        """right hand holds the weapon: g = middle of the grip, d = direction of the shaft towards the thumb (both world); the knuckles point as the forearm does.  lean = how far (radians) the shaft may lie aslant in the fist"""
        S, E, W = self.arm['.R']; kn0, th0 = self.hands['.R']; sh = mat['Chest']@S; d = V(d).normalized()
        base = frame(th0, kn0); kn = (g-sh).normalized()
        for _ in range(12):
            hd = d
            if lean:                                      # the hand itself turns less than the shaft asks
                f = kn; best = (d-f*d.dot(f)).normalized(); an = d.angle(best)
                hd = d.lerp(best, min(1, lean/max(an, 1e-6))).normalized()
            kk = kn-hd*kn.dot(hd)
            if kk.length < .05:
                kk = V((0, -1, 0))-hd*V((0, -1, 0)).dot(hd)
            hand = frame(hd, kk)@base.transposed()
            wr = g-hand@(self.grip-W)
            v = wr-sh; reach = (E-S).length+(W-E).length-.05
            if v.length > reach:
                wr = sh+v.normalized()*reach
            el = joint(sh, wr, (E-S).length, (W-E).length, pole)
            kn = (wr-el).normalized()
        self.fold(mat, '.R', wr, pole, hand)
        at = mat['Hand.R']@self.grip
        h = mat['Hand.R'].to_3x3()
        t = (h@th0).rotation_difference(d).to_matrix()@h
        if edge is not None and V(edge).length > .05:         # the shaft rolls in the fist until its blade (self.blade, rest direction) looks to edge
            b = t@self.blade; b = b-d*b.dot(d); e = V(edge); e = e-d*e.dot(d)
            if e.length > .05:
                t = frame(d, e)@frame(d, b).transposed()@t
        mat['Weapon'] = T(at)@t.to_4x4()@T(-self.grip)

    def reach(self, mat, g, d, pole, edge=None, start=False, slant=.62):
        """as hold, but the hand is SEARCHED: turn of the forearm, bend of the wrist both ways and place of the elbow inside the limits of joints.py, starting from the last frame (start=True: anew) so that nothing jumps;
        the shaft may lie aslant in the fist up to `slant`, what is left over is taken from its direction"""
        S, E, W = self.arm['.R']; kn0, th0 = self.hands['.R']; ch = mat['Chest'].to_3x3(); sh = mat['Chest']@S; d = V(d).normalized(); ahead = ch@V((0, -1, 0))
        l1, l2 = (E-S).length, (W-E).length; base = frame(th0, kn0).transposed(); off = self.grip-W; wide = {'twist': (-84, 72), 'flex': (-42, 42), 'side': (-15, 30), 'back': (-180, 44), 'across': (-180, 34), 'hinge': (26, 180)}

        def build(v):
            tw, fl, sd, sw = v
            wr = g-(self._h@off)
            for _ in range(3):
                q = wr-sh
                if q.length > l1+l2-.05: wr = sh+q.normalized()*(l1+l2-.05)
                ax = (wr-sh).normalized(); po = M.Rotation(sw, 3, ax)@pole
                el = joint(sh, wr, l1, l2, po); f = (wr-el).normalized(); u = (el-sh).normalized()
                t = -u-f*(-u).dot(f)                     # thumb up: away from the upper arm's end, as joints.py counts
                t = (M.Rotation(tw, 3, f)@t.normalized()); pa = f.cross(t)
                r_ = M.Rotation(sd, 3, pa)@M.Rotation(fl, 3, t)
                hand = frame(r_@t, r_@f)@base
                wr = g-hand@off
            self._h = hand
            return wr, el, hand, po

        def cost(v):
            wr, el, hand, _ = build(v)
            a = arm_angles(-1, sh, el, wr, hand@kn0, hand@th0, ahead)
            c = 6*max(0, (hand@th0).angle(d)-.35)**2+.8*(hand@th0).angle(d)**2+.10*v[3]**2+.05*(v[1]**2+v[2]**2)+3*((g-hand@off)-wr).length**2
            for q, (lo, hi) in wide.items():
                c += (max(0, lo-a[q], a[q]-hi)/12)**2
            if self._last is not None and not start:
                c += .25*sum((x-y)**2 for x, y in zip(v, self._last))
            return c
        if start or getattr(self, '_last', None) is None:
            self._last = None; self._h = self.hands and frame(d, V((0, -1, 0)) if abs(d.y) < .9 else V((-1, 0, 0)))@base
            seeds = [(t, 0., 0., 0.) for t in (-1.2, -.6, 0., .6, 1.2)]
        else:
            seeds = [self._last]
        best = None
        for v in seeds:
            v = list(v); c = cost(v); h = .3
            while h > .004:
                better = False
                for i in range(4):
                    for e in (h, -h):
                        n = v[:]; n[i] += e; k = cost(n)
                        if k < c-1e-7: v, c, better = n, k, True
                if not better: h *= .5
            if best is None or c < best[0]: best = (c, v)
        self._last = tuple(best[1]); wr, el, hand, po = build(self._last)
        self.fold(mat, '.R', wr, po, hand)
        th = hand@th0; an = th.angle(d)
        if an > slant:
            d = (M.Rotation(slant, 3, th.cross(d).normalized())@th).normalized()
        self.slants = getattr(self, 'slants', []); self.slants.append(degrees(an))
        at = mat['Hand.R']@self.grip; h = mat['Hand.R'].to_3x3(); t = (h@th0).rotation_difference(d).to_matrix()@h
        if edge is not None:
            b = t@self.blade; b = b-d*b.dot(d); e = V(edge); e = e-d*e.dot(d)
            if e.length > .05: t = frame(d, e)@frame(d, b).transposed()@t
        mat['Weapon'] = T(at)@t.to_4x4()@T(-self.grip)

    # ---- poses ------------------------------------------------------------------------------------------------
    def key(self, **q): return dict(self.BASE, **q)

    def trunk(self, mat, hips, chest_turn, head_turn, headp=(0, 0, 0)):
        chest = hips@pivot(self.waist, chest_turn)
        mat['Hips'], mat['Chest'] = hips, chest
        mat['Head'] = T(chest@self.neck+chest.to_3x3()@V(headp))@(chest.to_3x3()@head_turn.to_3x3()).to_4x4()@T(-self.neck)

    def solve(self, q):
        """fl / fr = ankle x, y, height of the lowest point, yaw, pitch;  l / r = wrist seen from the shoulder in the turn of the chest;  g = grip seen from the right shoulder (then d = direction of the shaft in the world)"""
        mat = {b: M.Identity(4) for b in self.bones}
        self.trunk(mat, T(V(q['hip']))@pivot(self.mid, turn3(q['hipr'])), turn3(q['chest']), turn3(q['head']), q['headp'])
        hips, chest = mat['Hips'], mat['Chest']
        for n, w_ in (('.L', 'fl'), ('.R', 'fr')):
            if not self.legs:
                break
            H, K, A = self.legs[n]; x, y, h, yaw, pitch = q[w_]
            r = (rz(yaw)@rx(pitch)).to_3x3()
            pos = V((x, y, h-min((r@v).z for v in self.soles[n]))); hip = hips@H; far = (K-H).length+(A-K).length-.02
            if (pos-hip).length > far:
                if (pos-hip).length-far > self.LIMIT_WARN:
                    print('   leg', n, 'short by %.2f' % ((pos-hip).length-far))
                pos = hip+(pos-hip).normalized()*far
            knee = joint(hip, pos, (K-H).length, (A-K).length, V(q.get('kneer', q['knee']) if n == '.R' else q['knee'])*.45+r@V((0, -1, 0))*.55)
            mat['Thigh'+n], mat['Shin'+n], mat['Foot'+n] = align(H, K, hip, knee), align(K, A, knee, pos), T(pos)@r.to_4x4()@T(-A)
        c3 = chest.to_3x3()
        self.fold(mat, '.L', chest@self.arm['.L'][0]+c3@V(q['l']), c3@V(q['lp']))
        if q['g'] is not None and q.get('search'):
            self.reach(mat, chest@self.arm['.R'][0]+c3@V(q['g']), q['d'], c3@V(q['rp']), q.get('edge'), q['search'] == 'new')
        elif q['g'] is not None:
            self.hold(mat, chest@self.arm['.R'][0]+c3@V(q['g']), q['d'], c3@V(q['rp']), q.get('lean', .35), q.get('edge'))
        else:
            self.fold(mat, '.R', chest@self.arm['.R'][0]+c3@V(q['r']), c3@V(q['rp']))
            if self.weapon:
                mat['Weapon'] = mat['Hand.R']
        return mat

    # ---- clips ------------------------------------------------------------------------------------------------
    def bake(self, clips, scaled=()):
        """clips = ((name, frames, pose function), ...), 60 fps; frame 0 = frame count for loops"""
        rig, self.clips, self.order = self.rig, {}, clips
        self.sc.render.fps = 60; self.sc.frame_start = 1
        for name, count, pose in clips:
            print('clip', name, count, flush=True)
            if rig.animation_data:
                rig.animation_data.action = None
            for f in range(count+1):
                m = pose(f)
                for pb in rig.pose.bones:
                    rest = pb.bone.matrix_local
                    rel = m[pb.name] if not pb.parent else m[pb.parent.name].inverted()@m[pb.name]
                    loc, q, sca = (rest.inverted()@rel@rest).decompose()
                    pb.rotation_mode = 'QUATERNION'
                    if f:
                        q.make_compatible(pb.rotation_quaternion)
                    pb.rotation_quaternion = q; pb.location = loc
                    props = ['location', 'rotation_quaternion']
                    if pb.name in scaled:
                        pb.scale = sca; props.append('scale')
                    for prop in props:
                        pb.keyframe_insert(data_path=prop, frame=f+1)
            act = rig.animation_data.action
            act.name = name; act.use_fake_user = True
            self.clips[name] = act

    def show(self, name, f):
        self.rig.animation_data.action = self.clips[name]
        self.sc.frame_set(f+1)

    def shape(self, ob=None):
        e = (ob or self.man).evaluated_get(bpy.context.evaluated_depsgraph_get())
        a = np.empty(3*len(e.data.vertices)); e.data.vertices.foreach_get('co', a)
        return a.reshape(-1, 3)

    def crossing(self, near=('Hand.R',), every=2):
        """where does the weapon go through the figure?  near = groups that may touch it"""
        from mathutils.bvhtree import BVHTree
        free = [p.vertices[:] for p in self.man.data.polygons if self.kind[p.vertices[0]] not in near]
        blade = [p.vertices[:] for p in self.weapon.data.polygons]; o = {}
        for name, count, _ in self.order:
            for f in range(0, count+1, every):
                self.show(name, f)
                if min(self.rig.pose.bones['Hips'].scale) < .5: continue
                hit = BVHTree.FromPolygons([V(p) for p in self.shape()], free).overlap(BVHTree.FromPolygons([V(p) for p in self.shape(self.weapon)], blade))
                for i in {self.kind[free[a][0]] for a, _ in hit}:
                    o.setdefault('%s %s' % (name, i), []).append(f)
        print('weapon through the figure:', {q: '%d frames %d..%d' % (len(v), v[0], v[-1]) for q, v in o.items()} or 'nowhere', flush=True)

    def measure(self, walk='Walk', every=3, extra=None):
        """arms natural in every frame, largest stretch, lowest point, sliding feet; extra(name, f, points, matrices) for own checks"""
        kinds = self.kinds = np.array(self.kind); rest = np.array([v.co for v in self.man.data.vertices])
        edges = np.array([e.vertices[:] for e in self.man.data.edges]); long_ = np.linalg.norm(rest[edges[:, 0]]-rest[edges[:, 1]], axis=1)
        faults, seen, track = {}, {}, []
        for name, count, _ in self.order:
            for f in range(0, count+1, 1 if name == walk else every):
                self.show(name, f); p = self.shape()
                mt = {b.name: b.matrix@b.bone.matrix_local.inverted() for b in self.rig.pose.bones}
                ahead = mt['Chest'].to_3x3()@V((0, -1, 0)) if self.arm else None
                for n, s in (SIDES.items() if self.arm and min(mt['Hips'].to_scale()) > .5 else ()):         # not while he is shrunk away
                    S, E, W = self.arm[n]; h = mt['Hand'+n].to_3x3()
                    for b in check_arm(name, s, mt['Upper'+n]@S, mt['Fore'+n]@E, mt['Hand'+n]@W, h@self.hands[n][0], h@self.hands[n][1], ahead, stop=False, quiet=True):
                        faults.setdefault('%s %s %s' % (name, n, b.split()[0]), []).append((f, float(b.split()[1])))
                e = np.linalg.norm(p[edges[:, 0]]-p[edges[:, 1]], axis=1); st = np.where(long_ > .22, e/np.maximum(long_, 1e-6), 1); i = int(st.argmax())
                seen[name] = max(seen.get(name, (0, '', 0)), (round(float(st[i]), 2), self.kind[edges[i][0]], f))
                seen[name+' floor'] = min(seen.get(name+' floor', (99, 0)), (round(float(p[:, 2].min()), 2), f))
                if name == walk: track.append(p)
                if extra: extra(name, f, p, mt)
        print('unnatural arms:', {q: (len(v), min(x[1] for x in v), max(x[1] for x in v), [x[0] for x in v][:12]) for q, v in faults.items()} or 'none')
        print('stretch / floor', seen)
        if track:
            slip = {}
            for n, g in self.feet.items():
                if not self.legs: break
                on = kinds == g; worst = 0
                for a, b in zip(track, track[1:]):
                    i = np.where(np.maximum(a[on][:, 2], b[on][:, 2]) < .06)[0]
                    if len(i): worst = max(worst, np.abs(b[on][i, 1]-a[on][i, 1]-self.w.rate/self.w.CYCLE).min())
                slip[n] = round(float(worst), 3)
            if self.legs: print('height %.2f, ground %.3f per frame, slip %s, loop %.5f' % (rest[:, 2].max(), self.w.rate/self.w.CYCLE, slip, abs(track[0]-track[-1]).max()))

    def save(self, file, blend, **marks):
        for q, v in marks.items():
            self.rig[q] = v
        self.show(self.order[0][0], 0)
        for o in bpy.data.objects:
            o.select_set(o in [self.rig, self.man, self.weapon]+self.others)
        bpy.context.view_layer.objects.active = self.rig
        file.parent.mkdir(parents=True, exist_ok=True); blend.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=str(file), export_format='GLB', use_selection=True, export_animations=True, export_frame_range=False, export_force_sampling=True, export_anim_slide_to_zero=True, export_vertex_color='NONE',
                                  export_image_format='AUTO', export_extras=True)
        import palette_uv; palette_uv.fix(file)                       # no white points at the edges
        print(file, file.stat().st_size, 'bytes', flush=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=True)

    def pictures(self, dest, jobs, size=(420, 520), centre=(0, -1, 17), width=44):
        """jobs = [(file name, clip, frame, azimuth, elevation)]"""
        sc = self.sc; dest.mkdir(parents=True, exist_ok=True)
        sc.render.engine = 'CYCLES'; sc.cycles.samples = 6; sc.cycles.use_denoising = True; sc.render.use_persistent_data = True
        sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
        sc.world = bpy.data.worlds.new('Studio'); sc.world.color = (.54, .48, .442)
        bpy.ops.mesh.primitive_plane_add(size=1700, location=(0, 0, -.05))
        m = bpy.data.materials.new('Limestone'); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.51, .449, .392, 1); bpy.context.object.data.materials.append(m)
        for p, e, r, c in (((-32, -45, 60), 39600, 37, (1, .82, .67)), ((39, -28, 36), 21300, 31, (.68, .83, 1)), ((14, 26, 54), 49700, 24, (1, .88, .67))):
            bpy.ops.object.light_add(type='AREA', location=p); l = bpy.context.object; l.data.energy = e; l.data.size = r; l.data.color = c; l.rotation_euler = (V((0, 0, 17))-l.location).to_track_quat('-Z', 'Y').to_euler()
        bpy.ops.object.camera_add(); cam = sc.camera = bpy.context.object; cam.data.type = 'ORTHO'
        sc.render.resolution_x, sc.render.resolution_y = size
        for job in jobs:
            name, clip, f, a, e = job[:5]
            look, wide = (V(job[5]), job[6]) if len(job) > 5 else (V(centre), width)
            a, e = radians(a), radians(e)
            cam.data.ortho_scale = wide; cam.location = look+V((sin(a)*cos(e), -cos(a)*cos(e), sin(e)))*120; cam.rotation_euler = (look-cam.location).to_track_quat('-Z', 'Y').to_euler()
            self.show(clip, f); sc.render.filepath = str(dest/(name+'.png')); bpy.ops.render.render(write_still=True)
