"""QUAKE (types 167 grey, 171 gold): the clips for the figure of 2026-12-26 (Codex, `monsters/quake03/study.py` in the asset folder: stone body, hammer of its own), after the frames of his sprite (graphic $0A).
Blender 5.2, factory startup;  -- [Quake_Grey Quake_Gold] [--preview]    -> game/near/monsters/<Name>.glb (Stand Walk Attack Leap Hit), monsters/moves/<Name>.blend
Sprite: both hands stay on the shaft all the time.  At rest it lies across his belly, the head of the hammer at his left; the blow = up beside his left shoulder, upright over the skull, down before him, the head stands on the
ground; in the air the legs hang close together and the hammer stays across; he lands in a crouch.
The hammer is posed first (grip of the right hand, turn), then both arms are searched for it inside the limits of lib/joints.py; the left hand may slide along the shaft."""
import os, sys
from pathlib import Path
here = Path(__file__).resolve().parent; sys.path[:0] = [str(here), str(here.parent/'lib')]
study = Path(os.path.expanduser(os.environ.get('LANDSTALKER_REMAKE_ASSETS', '~/.landstalker_remake/assets')))/'monsters/quake03/study.py'
src = study.read_text().replace('Rig.nigel=lambda *a:None', '').replace('Path(__file__).parent', 'study.parent')
a = src.index('    export(out,name,14500)'); src = src[:a]+'    moves(r,name)\n'
from monsters_base import *
from mathutils import Matrix, Quaternion, Vector
from joints import arm_angles, LIMITS
from rigkit import joint, frame, align, pivot, T
AIR, LONG = 32, 60                       # Leap: passes in the air, whole clip
HIT_AT, HOLD, BLOW = 36, 66, 100         # Attack
smooth = lambda t: t*t*(3-2*t)


class Hammer:
    def __init__(self, r):
        self.r = r; self.G0 = r.grip.copy(); self.D0 = r.hands['.R'][1].normalized(); A = Vector((0, .33, 1)); self.A0 = (A-self.D0*A.dot(self.D0)).normalized(); self.F0 = frame(self.D0, self.A0)
        self.S0 = 18.65; self.last = {}; self.worst = {}; self.f = 0

    def turn(self, d, a):
        d = Vector(d).normalized(); a = Vector(a); a = (a-d*a.dot(d)).normalized(); return (frame(d, a)@self.F0.transposed()).to_quaternion()

    def arm(self, mat, n, P, q, clip):
        """searches turn round the shaft, slant of the shaft in the fist, place of the elbow"""
        r = self.r; S, E, W = r.arm[n]; s = 1 if n == '.L' else -1; l1, l2 = (E-S).length, (W-E).length; sh = mat['Chest']@S; ahead = mat['Chest'].to_3x3()@Vector((0, -1, 0)); kn, th = r.hands[n]; off = kn*1.95
        d = q@self.D0; R0 = q.to_matrix(); c3 = mat['Chest'].to_3x3(); rest_pole = c3@Vector((s*.75, .55, -.35))

        def build(v):
            roll, slant, sw, bow = v; h = Matrix.Rotation(roll, 3, d)@R0; h = Matrix.Rotation(slant, 3, h@kn.cross(th))@Matrix.Rotation(bow, 3, h@kn)@h; wr = P-h@off; k = wr-sh; far = max(0, k.length-(l1+l2-.05))
            if far: wr = sh+k.normalized()*(l1+l2-.05)
            po = Matrix.Rotation(sw, 3, (wr-sh).normalized())@rest_pole; el = joint(sh, wr, l1, l2, po); return h, wr, el, po, far

        def cost(v):
            h, wr, el, po, far = build(v); g = arm_angles(s, sh, el, wr, h@kn, h@th, ahead); c = 6*far*far+1.2*max(0, abs(v[1])-.25)**2+1.2*max(0, abs(v[3])-.3)**2+.06*v[2]**2+.03*(v[1]**2+v[3]**2)
            for k_, (lo, hi) in LIMITS.items():
                if k_ in g: m = 5 if k_ != 'side' else 2; c += (max(0, lo+m-g[k_], g[k_]-hi+m)/11)**2
            c += .00006*(g['flex']**2+g['side']**2)+.4*max(0, abs(v[1])-.55)*10+.4*max(0, abs(v[3])-.55)*10
            body = mat['Chest']@Vector((0, .5, 27)); e = el-body; c += .15*max(0, 9.5-Vector((e.x, e.y, 0)).length)**2
            if n in self.last: c += .35*sum((x-y)**2 for x, y in zip(v, self.last[n]))
            return c
        seeds = [self.last[n]] if n in self.last else [(x, 0., y, 0.) for x in (-1., 0., 1.) for y in (-.8, 0., .8)]; best = None
        for v in seeds:
            v = list(v); c = cost(v); h = .3
            while h > .003:
                more = False
                for i in range(4):
                    for e in (h, -h):
                        w = v[:]; w[i] += e; k = cost(w)
                        if k < c-1e-8: v, c, more = w, k, True
                if not more: h *= .5
            if best is None or c < best[0]: best = (c, v)
        self.last[n] = tuple(best[1]); h, wr, el, po, far = build(best[1]); r.fold(mat, n, wr, po, h)
        if far > .25: self.worst.setdefault((clip, n), []).append((self.f, round(far, 1)))

    def put(self, mat, G, q, slide, clip):
        G = Vector(G); mat['Weapon'] = T(G)@q.to_matrix().to_4x4()@T(-self.G0); d = q@self.D0; self.arm(mat, '.R', G, q, clip); self.arm(mat, '.L', G+d*slide, q, clip); return mat


def moves(r, name):
    H = Hammer(r); w = r.w; rest = H.turn(H.D0, H.A0); G0 = H.G0; fl, fr = r.BASE['fl'], r.BASE['fr']
    lean = lambda m, G: m['Chest']@Vector(G)                   # carried by the chest

    def body(hip=(0, 0, 0), chest=(.04, 0, 0), head=(0, 0, 0), hipr=(0, 0, 0), l=None, r_=None, flaps=(0, 0)):
        m = r.solve(r.key(hip=hip, hipr=hipr, chest=chest, head=head, fl=l or fl, fr=r_ or fr, r=tuple(r.L0['.R']), l=tuple(r.L0['.L']))); hang(m, *flaps); return m

    def hang(m, f=0., b=0.):                                    # the two tassets hang down whatever the hips do
        for bone, at, ang in (('FlapF', Vector((0, -4.8, 17.6)), f), ('FlapB', Vector((0, 6.6, 17.6)), b)):
            if bone in m: m[bone] = T(m['Hips']@at)@rx(ang)@T(-at)

    def across(m, clip, dip=0., tip=0., out=0.):              # the shaft before the belly, moves with the chest
        c = m['Chest']; base_ = c@Matrix.Identity(4); G = base_@G0+Vector((0, -out, -dip)); q = c.to_quaternion()@Quaternion((0, 1, 0), tip)@rest; return H.put(m, G, q, H.S0, clip)

    def stand(f, N=180):
        a = tau*(f % N)/N; b = .5-.5*cos(2*a); m = body((.22*sin(a), 0, -.35-.22*b), (.05-.045*b, 0, .022*sin(a)), (-.02+.04*b, 0, .10*sin(a+.5)), flaps=(.03*sin(a), -.03*sin(a))); return across(m, 'Stand', -.25*b, .03*sin(a+.6))

    def walk(f):
        C = w.CYCLE; p = w.moves[f % C]; a = tau*(f-w.first)/C; m = {b: Matrix.Identity(4) for b in r.bones}
        hips = T(Vector((-.75*sin(a+.3), 0, -.5-.4*sin(2*a+.5))))@w.hips(f % C)@pivot(r.mid, ry(.045*sin(a+.3)))
        chest = T(hips@r.waist)@w.turned(p, 'Body', .75)@T(-r.waist)@pivot(r.waist, rx(.09+.025*sin(2*a-.4))@ry(-.05*sin(a)))
        m['Hips'], m['Chest'] = hips, chest; m['Head'] = T(chest@r.neck)@w.turned(p, 'Head', .7)@rx(-.03)@T(-r.neck)
        for n in ('.L', '.R'): m.update(w.leg(n, f % C, hips))
        hang(m, -.10+.09*sin(2*a), .05*sin(2*a+1)); return across(m, 'Walk', .35*sin(2*a-.9), .07*sin(a-.4))

    def warm(clip, count):
        def g(f):
            if f == 0:
                H.last = {}
                for k in range(count-24, count): clip(k)
            return clip(f)
        return g

    # frame, hips, chest, head, left foot, right foot, grip, shaft, long side of the head, place of the left hand, flaps
    X, Y_, Z_ = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)); idle = ((0, 0, -.35), (.05, 0, 0), (-.02, 0, 0), fl, fr, None, None, None, H.S0, 0.)
    LF, RF = (fl[0], fl[1]-3.6, 0, .06, 0), (fr[0]-.4, fr[1]+2.6, 0, -.22, 0)
    K = [(0, *idle),
         (7, (.3, .5, -.7), (0, 0, .08), (0, 0, -.06), fl, (fr[0], fr[1]+.6, .5, -.06, 0), (-6.6, -14.0, 23.0), (.86, .02, .50), (-.35, .40, .85), 13.6, .03),
         (13, (.5, .7, -.9), (.0, 0, .16), (-.04, 0, -.12), fl, (fr[0], fr[1]+1.2, 0, -.12, 0), (-3.2, -14.0, 28.0), (.60, .12, .79), (-.55, .60, .45), 9.0, .05),
         (25, (0, 1.2, -.5), (-.08, 0, .03), (-.10, 0, -.02), (fl[0], fl[1]-1.6, 1.6, 0, .10), RF, (1.0, -12.6, 33.8), (.04, .14, .98), (0, 1, -.2), 5.4, -.06),
         (29, (0, .3, -.7), (-.02, 0, 0), (-.08, 0, 0), (fl[0], fl[1]-3.0, 1.0, 0, .05), RF, (.8, -13.0, 33.4), (.04, -.16, .98), (0, 1, .1), 5.2, -.04),
         (HIT_AT, (0, -2.8, -3.8), (.60, 0, -.05), (-.40, 0, 0), LF, RF, (-.4, -14.6, 15.4), (.03, -.97, -.215), (0, -.2, 1), 5.0, .24),
         (HIT_AT+4, (0, -2.7, -3.3), (.56, 0, -.05), (-.36, 0, 0), LF, RF, (-.4, -14.4, 16.0), (.03, -.97, -.23), (0, -.2, 1), 5.0, .16),
         (HOLD, (0, -2.6, -3.5), (.57, 0, -.05), (-.32, 0, .04), LF, RF, (-.4, -14.5, 15.8), (.03, -.97, -.225), (0, -.2, 1), 5.0, .20),
         (80, (.3, -.9, -1.9), (.26, 0, -.03), (-.12, 0, .02), (fl[0], fl[1]-1.8, .8, .03, 0), (fr[0]-.2, fr[1]+1.4, 0, -.1, 0), (-6.6, -11.4, 18.4), (.95, -.27, .10), (0, .2, 1), 14.0, .05),
         (BLOW, *idle)]

    def attack(f):
        H.f = f
        i = max(k for k in range(len(K)-1) if K[k][0] <= f) if f < BLOW else len(K)-2; A, B = K[i], K[i+1]; t = (f-A[0])/(B[0]-A[0]); u = t**1.7 if B[0] == HIT_AT else 1-(1-t)**2 if B[0] == HIT_AT+4 else t if B[0] == 29 else smooth(t)
        mix = lambda x, y: tuple(p+(q-p)*u for p, q in zip(x, y)); m = body(mix(A[1], B[1]), mix(A[2], B[2]), mix(A[3], B[3]), l=mix(A[4], B[4]), r_=mix(A[5], B[5]), flaps=(A[10]+(B[10]-A[10])*u, 0)); c = m['Chest']
        ends = [((c@G0, c.to_quaternion()@rest) if k[6] is None else (Vector(k[6]), H.turn(k[7], k[8]))) for k in (A, B)]; (g0, q0), (g1, q1) = ends; q1 = q1.copy()
        if q0.dot(q1) < 0: q1.negate()
        G = g0.lerp(g1, u)
        if B[0] == HIT_AT: G += Vector((0, -3.4, 1.6))*sin(pi*u)          # over the front, not through the chest
        if B[0] == 80: G += Vector((0, -.6, 0))*sin(pi*u)
        return H.put(m, G, q0.slerp(q1, u), A[9]+(B[9]-A[9])*u, 'Attack')

    def leap(f):
        up = smooth(min(1, f/7)); down = smooth(max(0, min(1, (f-AIR+7)/7))); air = up*(1-down); land = smooth(max(0, min(1, (f-AIR+2)/5)))*(1-smooth(max(0, min(1, (f-AIR-8)/(LONG-AIR-8))))); t = f/AIR
        start = max(0, 1-f/5)*.0; L = lambda q, s: (q[0]*(1-.42*air)+s*.5*land, q[1]+(1.4 if s > 0 else 2.2)*air-.8*land, .9*air, s*.12*land, (.50 if s > 0 else .62)*air)
        m = body((0, .3*air-1.0*land, -.35+1.1*air-4.0*land), (.05+.05*air+.30*land, 0, .05*air), (-.02+.12*air*min(1, t)-.22*land, 0, 0), l=L(fl, 1), r_=L(fr, -1), flaps=(-.16*air*(1 if t < .5 else 1.8)+.15*land, .1*air))
        return across(m, 'Leap', -1.4*air+1.6*land, -.05*air+.05*land, .5*land)

    def hit(f, N=22):
        k = smooth(min(1, f/5))*(1-smooth(max(0, min(1, (f-9)/(N-9))))); m = body((.4*k, 1.7*k, -.35-.8*k), (.05-.36*k, .06*k, .18*k), (-.02+.24*k, .05*k, -.14*k), l=(fl[0], fl[1], 0, 0, 0), r_=(fr[0], fr[1]+1.6*k, 0, -.1*k, 0), flaps=(-.12*k, .1*k)); return across(m, 'Hit', -1.3*k, .10*k)

    def fresh(clip):
        def g(f):
            if f == 0: H.last = {}
            return clip(f)
        return g
    clips = [('Stand', 180, warm(stand, 180)), ('Walk', w.CYCLE, warm(walk, w.CYCLE)), ('Attack', BLOW, fresh(attack)), ('Leap', LONG, fresh(leap)), ('Hit', 22, fresh(hit))]
    r.show = Rig.show.__get__(r); r.bake(clips); low = {}

    def far(clip, f, p, mt):                                   # how low the hammer comes
        z = float(r.shape(r.weapon)[:, 2].min()); low[clip] = min(low.get(clip, (99, 0)), (round(z, 2), f))
    r.measure(every=2, extra=far); print('hammer lowest', low, 'hands short of the shaft', H.worst); r.crossing(('Hand.R', 'Hand.L'), 2)
    A = study.parents[2]; file = A/('game/near/monsters/%s.glb' % name); blend = A/('monsters/moves/%s.blend' % name); file.parent.mkdir(parents=True, exist_ok=True); blend.parent.mkdir(parents=True, exist_ok=True)
    if os.environ.get('QUAKE_OUT'): blend = Path(os.environ['QUAKE_OUT'])/blend.name
    out_ = Path(os.environ.get('QUAKE_OUT', str(file.parent)))/file.name
    for k, v in dict(ground_units_per_second=w.rate/w.CYCLE*60, hit_at=HIT_AT/60).items(): r.rig[k] = v
    r.show('Stand', 0)
    for o in bpy.data.objects: o.select_set(o in (r.rig, r.man, r.weapon))
    bpy.context.view_layer.objects.active = r.rig
    bpy.ops.export_scene.gltf(filepath=str(out_), export_format='GLB', use_selection=True, export_animations=True, export_frame_range=False, export_force_sampling=True, export_anim_slide_to_zero=True, export_vertex_color='NONE', export_image_format='JPEG', export_jpeg_quality=90, export_extras=True)
    print(out_, out_.stat().st_size, 'bytes', flush=True); bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=True)
    if '--preview' in sys.argv and name.endswith('Grey'):
        J_ = [('Stand', 0), ('Walk', 0), ('Walk', w.CYCLE//4), ('Walk', w.CYCLE//2), ('Attack', 12), ('Attack', 25), ('Attack', 32), ('Attack', HIT_AT+4), ('Attack', 80), ('Leap', 14), ('Leap', AIR+3), ('Hit', 7)]
        for v, az in (('v', 45), ('r', 225), ('s', 100)): Rig.pictures(r, Path(os.environ['QUAKE_PIC']), [('%s%02d' % (v, i), c, f, az, 30 if v != 's' else 8) for i, (c, f) in enumerate(J_)], (300, 330), (0, -4, 23), 72)


exec(compile(src, str(study), 'exec'), globals())
for n, p in (('Quake_Grey', '080a0f 38383d 605f61 888889 b6b1a4'), ('Quake_Gold', '180d09 522717 97502a c8823c f0c07b')):
    if n in sys.argv or not any(q.startswith('Quake_') for q in sys.argv): build(n, p)
