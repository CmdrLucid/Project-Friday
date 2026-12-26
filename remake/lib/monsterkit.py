"""monsterkit.py - enemies on two legs (2026-12-23, user: 'die restlichen Gegner'): body of melted muscles, bones or stones, feet, fists and claws, weapon on a bone, clips Stand, Walk (Nigel's by lib/nigelwalk.py, with weight and stoop), Attack, Hit.
A recipe sets the joints (J, his left side, final units), draws its parts into groups and calls `finish`.  Group names decide what a part hangs on (see `skin`): Body, Arm / Hand / Leg / Foot / Fore_ / Upper_ / Shin_ / Thigh_ + side, Kilt, Head.. , else via `rigid`."""
import os
import sys
import random
from math import sin, cos, pi, tau, sqrt, exp, radians, degrees
from pathlib import Path
import bpy
from mathutils import Vector as V, Matrix as M
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'recipes'))
import figurekit as fk
from figurekit import sculpt, body, line, egg, patch, limb, Skin, spike, ring, turned, eye, X, Y, Z, sides
import old_man
from rigkit import Rig, thin, along, step, pivot, play, mix, frame, T, rx, ry, rz, SIDES

base = Path(os.environ.get('LANDSTALKER_REMAKE_ASSETS', Path.home()/'.landstalker_remake/assets'))
NIGEL = base/'game/near/nigel_study/charm01/Nigel.glb'
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
pick = [a for a in args if not a.startswith('--')]
J, info = {}, {}
m_ = lambda p, s: V((s*p[0], p[1], p[2]))


def start(hip=(2.4, .6, 14), knee=(3.0, -.6, 8), ankle=(3.1, .8, 3), shoulder=(5.5, .5, 23), elbow=(7.4, 1.4, 17), wrist=(7.8, -.8, 11.8), neck=(0, .3, 25), waist=(0, .5, 16.5), hips=(0, .6, 14)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sculpt.start(); info.clear(); J.clear()
    J.update(hip=hip, knee=knee, ankle=ankle, shoulder=shoulder, elbow=elbow, wrist=wrist, neck=V(neck), waist=V(waist), hips=V(hips))


def arm_path(s): return [m_(J['shoulder'], s), m_(J['elbow'], s), m_(J['wrist'], s)]


def clay(group, c, parts, cell=.2, rounds=7, tris=5000):
    """parts = (x, y, z, rx, ry, rz[, turn]) eggs, or a list of (x, y, z, r) = limb; a part with x > 0 and a leading 's' is mirrored"""
    sculpt.group = group
    with Skin(cell, rounds, tris) as k:
        for p in parts:
            both = p[0] == 's'
            p = p[1:] if both else p
            if len(p) == 1: p = p[0]
            for s in (sides if both else (1,)):
                if isinstance(p[0], (list, tuple)): limb(c, [(s*q[0], *q[1:]) for q in p], 18, 3)
                else:
                    t = p[6] if len(p) > 6 else (0, 0, 0)
                    egg(c, (s*p[0], *p[1:3]), p[3:6], (t[0], s*t[1], s*t[2]), 22, 14)
    return k


def legs(c, r=(2.4, 2.2, 1.6, 1.5, 1.1), foot='toes', size=1., toes=3, claw='d8d2c0', extra=None, tris=1500, foot_c=None, calf=.9, spread=.22, flat=0.):
    """thigh, shin, foot: toes (with claws), boot, steel (ringed, pointed) or None"""
    info['foot'] = True; info['shanks'] = {}
    fc = foot_c or c
    for s in sides:
        H, K, A = [m_(J[q], s) for q in ('hip', 'knee', 'ankle')]
        sculpt.group = 'Leg%d' % s
        with Skin(.17, 6, tris) as k_:
            u, d = K-H, A-K
            limb(c, [(*H, r[0]), (*(H+u*.4), r[1]), (*(H+u*.8), (r[1]+r[2])/2), (*K, r[2])], 18)
            limb(c, [(*K, r[2]), (*(K+d*.35), r[3]), (*(K+d*.75), (r[3]+r[4])/2), (*A, r[4])], 18)
            if calf: egg(c, K+d*.3+Y*r[3]*.35, (r[3]*calf, r[3]*calf, d.length*.24), n=16, r=10)
        info['shanks'][s] = k_
        sculpt.group = 'Foot%d' % s; n0 = len(sculpt.mesh.coords)
        turn = M.Rotation(s*spread, 3, 'Z'); at = lambda x, y, z: V((A.x, A.y, 0))+turn@V((x*size, y*size, z*size))
        if foot == 'toes':
            T_ = {3: ((-1.7, -4.3), (0, -5.0), (1.7, -4.3)), 4: ((-2.0, -3.9), (-.7, -4.7), (.7, -4.6), (1.9, -3.8)), 2: ((-1.1, -4.6), (1.1, -4.6))}[toes]
            with Skin(.14, 6, 1500):
                limb(fc, [(*(A+Z*.4), r[4]), (*at(0, -.1, 1.8), 1.35*size)], 16); limb(fc, [(*at(0, 1.4, 1.0), 1.0*size), (*at(0, -.6, 1.3), 1.45*size), (*at(0, -2.2, 1.0), 1.6*size)], 16)
                for x, y in T_: limb(fc, [(*at(x*.5, -1.8, 1.0), 1.0*size), (*at(x*.9, y*.75, .95), .82*size), (*at(x, y, .75), .72*size)], 14, 3)
            if claw:
                for x, y in T_: spike(claw, at(x, y-.55, .85), turn@V((x*.10, -1, -.40)), .46*size, 1.6*size, 10)
        elif foot == 'boot':
            with Skin(.14, 6, 1100):
                limb(fc, [(*(A+Z*.8), r[4]*1.15), (*at(0, 0, 1.9), 1.55*size)], 16); limb(fc, [(*at(0, 1.5, 1.35), 1.35*size), (*at(0, -1.4, 1.5), 1.75*size), (*at(.2*s, -3.6, 1.35), 1.45*size)], 18)
        elif foot == 'steel':
            egg(fc, at(0, .3, 1.7), (1.85*size, 2.1*size, 1.65*size), turn.to_euler(), 20, 12)
            w = [(.6, 1.6, 1.85, 1.55), (-1.0, 1.65, 2.0, 1.6), (-2.5, 1.4, 1.95, 1.35), (-3.9, 1.15, 1.6, 1.05), (-5.1, 1.05, 1.0, .8), (-5.9, 1.25, .35, .4)]
            for (y0, z0, w0, h0), (y1, z1, w1, h1) in zip(w, w[1:]):
                p, q = V((0, y0, z0)), V((0, y1, z1))
                line(fc, [(*at(*p), 0), (*at(*p.lerp(q, .02)), w0*1.04*size, h0*1.05*size), (*at(*p.lerp(q, 1.05)), w1*1.04*size, h1*1.04*size), (*at(*p.lerp(q, 1.15)), w1*.82*size, h1*.82*size), (*at(*p.lerp(q, 1.16)), 0)], turn@X, 20, 2)
        if foot in ('toes', 'boot') and flat:             # a flat sole: round balls seem to float
            for i in range(n0, len(sculpt.mesh.coords)): q = V(sculpt.mesh.coords[i]); sculpt.mesh.coords[i] = V((q.x, q.y, max(q.z, flat*size)))


def arms(c, r=(1.9, 1.6, 1.3, 1.4, 1.0), hand='fist', size=1., grip=None, nail='cfc6a8', muscle=.8, tris=1700, hand_c=None, left=None, both=False, nail_r=.32):
    """arms hang with a bent elbow; hand = fist or claw (open, fingers with claws), left = another kind for the left one; grip = radius of the shaft in the right fist, both = the left fist is open for it too (see `second`)"""
    hc = hand_c or c; info['hands'] = {}
    for s in sides:
        a, e, w = arm_path(s); u, f = e-a, w-e; n = '.L' if s > 0 else '.R'
        sculpt.group = 'Arm%d' % s
        with Skin(.16, 6, tris):
            limb(c, [(*(a-u*.04), r[0]), (*(a+u*.45), r[1]), (*(a+u*.85), (r[1]+r[2])/2), (*e, r[2])], 18)
            limb(c, [(*e, r[2]), (*(e+f*.3), r[3]), (*(e+f*.75), (r[3]+r[4])/2), (*w, r[4])], 18, axis=Y)
            if muscle:
                egg(c, a+u*.5-Y*r[1]*.35, (r[1]*muscle, r[1]*muscle, u.length*.28), (0, -s*.3, 0), 14, 10); egg(c, a+V((s*.2, 0, .1)), (r[0]*1.12, r[0]*1.15, r[0]*1.2), n=18, r=12)
        kind = left if left and s > 0 else hand
        d = f.normalized(); th = V((-s*.25 if s > 0 else .25, -1, 0)); th = (th-d*th.dot(d)).normalized()
        info['hands'][n] = (d, th)
        if kind == 'fist':
            g = fk.fist(s, [a, e, w], th, V((s, 0, 0)), grip if grip and (s < 0 or both) else .10, 'Hand'+n, size, hc, nail)
            if s < 0: info['grip'] = g
            else: info['grip2'] = g-w
        elif kind == 'claw':
            sculpt.group = 'Hand'+n; pa = d.cross(th); pa = -pa if pa.x*s > 0 else pa
            with Skin(.12, 5, 1500):
                limb(hc, [(*(w-d*.8), r[4]), (*w, r[4]*.95), (*(w+d*1.4*size), 1.35*size)], 16, 3, Y); tips = []
                for i in range(4):
                    b = w+d*1.7*size+th*(1.15-.75*i)*size; t1 = b+(d*1.35+th*(.35-.22*i)+pa*.25)*size; t2 = t1+(d*1.05+pa*.75+th*(.15-.10*i))*size
                    limb(hc, [(*b, .52*size), (*t1, .46*size), (*t2, .36*size)], 12, 3, pa); tips.append((t2, (t2-t1).normalized()+pa*.5))
                b = w+d*.7*size+th*1.0*size; t1 = b+(th*1.1+d*.7+pa*.4)*size; t2 = t1+(d*.9+pa*.6)*size; limb(hc, [(*b, .6*size), (*t1, .5*size), (*t2, .38*size)], 12, 3, pa); tips.append((t2, (t2-t1).normalized()+pa*.4))
            if nail:
                for p, q in tips: spike(nail, p, q, nail_r*size, 1.35*size, 9)
            if s < 0: info.setdefault('grip', w+d*1.8*size)


def kilt(c, top, low, rx_, ry_, y0=.6, n=56, jag=.8, folds=9, dark=None, group='Kilt', flare=.6, lift=0., teeth=11, snug=.80):
    """short cloth round the hips, ragged hem, goes along with the thighs"""
    sculpt.group = group; rows = []
    for i in range(11):
        v = i/10; row = []
        for j in range(n):
            t = tau*j/n; h = low+jag*abs(sin(teeth*t/2+.6*sin(3*t))); z = top+(h-top)*v; k = (snug+(1-snug)*step(0, .45, v))+flare*.16*v
            row.append(V((rx_*k*sin(t), y0-ry_*k*cos(t), z))+V((sin(t), -cos(t), 0))*(.20*sin(folds*t+1.3)*v+lift*v))
        rows.append(row)
    out_ = [[sculpt.vertex(p, c, .84+.16*sin(folds*tau*j/n+1.3)*i/10) for j, p in enumerate(r_)] for i, r_ in enumerate(rows)]
    inn = [[sculpt.vertex(V((p.x*.93, y0+(p.y-y0)*.93, p.z)), dark or c, .55) for p in r_] for r_ in rows[::-1]]
    sculpt.mesh.surface(out_+inn+out_[:1])


def head_eyes(points, look_y=-1, on=None, deep=.4, **k):
    """on = clay of the head: the eyes are seated by a ray, `deep` radii below its surface"""
    for s in sides:
        sculpt.group = 'Eye%d' % s; c, lx, lz, r = points
        if on: c = on.hit((c[0], -70, c[2]), Y)[0]+V((0, r*deep, 0))
        eye(m_(c, s), (s*lx, look_y, lz), r, s, lid_group='Lid%d' % s, **k)


def skin_of(rest, rigid, blend_z, neck_w, arms_in=.55):
    lo, hi = blend_z; nz, nr = neck_w; neck, sx = J['neck'], J['shoulder'][0]
    def skin(group, p):
        n = '.L' if p.x > 0 else '.R'; x = abs(p.x)
        for k, b in rigid.items():
            if group.startswith(k):
                if callable(b): return b(group, p)
                if b.endswith('*'): b = b[:-1]+('.R' if group.endswith(('-1', '.R')) else '.L')
                return {b: 1}
        if group.startswith('Lid'): return {'Lid'+n: 1}
        if group.startswith(('Eye', 'Head', 'Face', 'Hair', 'Helmet', 'Metal_Helmet', 'Horn', 'Beak', 'Glow', 'Jaw')): return {'Head': 1}
        if group in ('Body', 'Fur', 'Metal_Body'):
            c = step(lo, hi, p.z); h = step(nz-1.4, nz+1.2, p.z) if x < nr and (p-neck).length < nr*2.2 else 0
            u = arms_in*step(sx*.62, sx*1.05, x)*step(lo+2, hi+1.5, p.z)
            return {'Hips': 1-c, 'Chest': c*(1-h)*(1-u), 'Head': c*h*(1-u), 'Upper'+n: c*u}
        if group in ('Belt', 'Metal_Belt'): return {'Hips': 1}
        H, K, A = rest['legs']['.L']; w = H.x
        if group == 'Kilt':
            a = 1-step(H.z-3.2, H.z+1.2, p.z); r = step(-1.2, 1.2, p.x)
            return {'Hips': 1-a, 'Thigh.L': a*r, 'Thigh.R': a*(1-r)}
        n = '.R' if group.endswith(('-1', '.R')) else '.L'
        H, K, A = rest['legs'][n]; S, E, W = rest['arm'][n]
        for k, b in (('Shin_', 'Shin'), ('Thigh_', 'Thigh'), ('Fore_', 'Fore'), ('Upper_', 'Upper')):
            if k in group: return {b+n: 1}
        if 'Plate_' in group: return {'Upper'+n: .55, 'Chest': .45}
        if group.startswith('Foot'):
            q = step(A.z-.8, A.z+.8, p.z); return {'Foot'+n: 1-q, 'Shin'+n: q}
        if group.startswith('Leg'):
            hip = step(H.z-2.0, H.z+1.0, p.z); shin = step(-.18, .20, along(p, K, A)); foot = step(.88, 1.04, along(p, K, A))
            return {'Hips': hip, 'Thigh'+n: (1-hip)*(1-shin), 'Shin'+n: (1-hip)*shin*(1-foot), 'Foot'+n: (1-hip)*shin*foot}
        if group.startswith('Hand'):
            q = step(-.02, .12, along(p, W, W+(W-E))); return {'Fore'+n: 1-q, 'Hand'+n: q}
        if group.startswith('Arm'):
            f = step(-1., 1., (p-E).dot(((E-S).normalized()+(W-E).normalized()).normalized())/max(.8, (W-E).length*.22)); q = step(.88, 1.04, along(p, E, W)) if f > .9 else 0; sh = step(-.24, .16, along(p, S, E))
            return {'Chest': 1-sh, 'Upper'+n: sh*(1-f), 'Fore'+n: sh*f*(1-q), 'Hand'+n: sh*f*q}
        raise KeyError(group)
    return skin


class Mon:
    pass


def finish(name, folder, weapon=None, rigid={}, shares={}, metal=None, blend=None, neck=None, stride=1., extra=(), blade=(-1, 0, 0), own_weights=None, wmetal=None, arms_in=.55):
    """melts nothing more: makes the object, the skeleton, Nigel's walk.  weapon(grip, d, kn) draws it (d = shaft, kn = where the knuckles point)"""
    fk.count(); man = old_man.finish(name, 1)
    ob = None; hd = info['hands']['.R']
    if weapon:
        weapon(info['grip'], hd[1], hd[0]); ob = old_man.finish('Weapon', 1)
    low = min(v.co.z for v in man.data.vertices)
    for o in (man, ob):
        if o:
            for v in o.data.vertices: v.co.z -= low
    d = Z*low
    have = {g.name for g in man.vertex_groups}
    S = {g: q for g, q in dict({'Body': .5, 'Head': .6, 'Arm1': .6, 'Arm-1': .6, 'Leg1': .6, 'Leg-1': .6, 'Foot1': .6, 'Foot-1': .6, 'Hand.L': .5, 'Hand.R': .5}, **shares).items() if g in have and q < 1}
    thin(man, S); fk.fill_palette(man)
    if metal: fk.shiny(man, metal)
    if ob:
        fk.fill_palette(ob)
        if wmetal: fk.shiny(ob, wmetal)
    rest = dict(legs={n: tuple(m_(J[q], s)-d for q in ('hip', 'knee', 'ankle')) for n, s in SIDES.items()}, arm={n: [q-d for q in arm_path(s)] for n, s in SIDES.items()}, hands=info['hands'], grip=info['grip']-d)
    J['neck'] = J['neck']-d
    ex = list(extra)
    if fk.EYES and any(g.name.startswith('Lid') for g in man.vertex_groups):
        ex += [('Lid'+n, fk.EYES[s][0]-d, fk.EYES[s][0]-d+fk.EYES[s][1], 'Head') for n, s in SIDES.items()]; info['eyes'] = {s: (q[0]-d, q[1]) for s, q in fk.EYES.items()}
    bz = blend or (J['waist'].z-1.8, J['waist'].z+1.8)
    Rig.SOLE = info.get('sole', .8)
    r = Rig(name, man, rest, J['hips']-d, J['waist']-d, J['neck'], skin_of(rest, rigid, bz, neck or (J['neck'].z, 2.6), arms_in), ex, ob, 'Foot%d')
    kn, th = hd; tc = th.cross(kn); b = V(blade); r.blade = (kn*b.y*-1+tc*b.x+th*b.z).normalized() if ob else V((1, 0, 0))
    r.nigel(NIGEL, stride); r.folder = folder; r.L = (V(J['elbow'])-V(J['shoulder'])).length+(V(J['wrist'])-V(J['elbow'])).length
    r.L0 = {n: rest['arm'][n][2]-rest['arm'][n][0] for n in SIDES}; r.P0 = {n: rest['arm'][n][1]-(rest['arm'][n][0]+rest['arm'][n][2])/2 for n in SIDES}
    r.rest_grip = rest['grip'].copy(); r.rest_shift = low; r.G0 = rest['grip']-rest['arm']['.R'][0]; r.H = max(v.co.z for v in man.data.vertices)
    r.has_lids = 'Lid.L' in r.bones
    return r


def lids(r, m, q=0.):
    if r.has_lids:
        for n, s in SIDES.items():
            c, u = info['eyes'][s]; m['Lid'+n] = m['Head']@T(c)@M.Rotation(.70*q, 4, u)@T(-c)
    return m


def blink(f, at): return max(max(0, min(1, (f-b+4)/3)) if f < b else 1-step(b+1, b+7, f) for b in at)


def second(r, m, off, pole=(1, .6, -.6), lean=.55):
    """the left hand on the shaft too, `off` units from the right one along it (after the pose is solved); lean = how far (radians) the shaft may lie aslant in the fist"""
    from rigkit import joint, arm_angles
    S, E, W = r.arm['.L']; kn0, th0 = r.hands['.L']; q = m['Weapon']; d = (q.to_3x3()@r.hands['.R'][1]).normalized(); g = q@(r.rest_grip+r.hands['.R'][1]*off)
    c3 = m['Chest'].to_3x3(); sh = m['Chest']@S; base = frame(th0, kn0).transposed(); L1, L2 = (E-S).length, (W-E).length; best = None
    for a in range(-24, 25):                              # the elbow goes where the wrist is wrung least
        po = M.Rotation(a*.055, 3, (g-sh).normalized())@(c3@V(pole)); kn = (g-sh).normalized()
        for _ in range(10):
            flat = (d-kn*d.dot(kn)).normalized(); hd = d.lerp(flat, min(1, lean/max(d.angle(flat), 1e-6))).normalized(); kk = kn-hd*kn.dot(hd)
            hand = frame(hd, kk)@base; wr = g-hand@info['grip2']; v = wr-sh
            if v.length > L1+L2-.05: wr = sh+v.normalized()*(L1+L2-.05)
            el = joint(sh, wr, L1, L2, po); kn = (wr-el).normalized()
        w = arm_angles(1, sh, el, wr, hand@kn0, hand@th0, c3@V((0, -1, 0))); c = .15*(a*.055)**2+sum((max(0, lo-w[n], w[n]-hi)/12)**2 for n, (lo, hi) in {'twist': (-80, 68), 'flex': (-42, 42), 'side': (-15, 30), 'back': (-180, 44), 'across': (-180, 34), 'hinge': (26, 180)}.items())
        if best is None or c < best[0]: best = (c, wr, po, hand)
    r.fold(m, '.L', *best[1:])


class Moves:
    """the four clips; hold = (grip seen from the right shoulder, direction, pole) in standing and walking, None = empty hand hangs"""
    def __init__(self, r, stoop=.05, hold=None, sway=1., heavy=0., swing=1., clear=.25, more=None, l=None, lp=None, edge=None, breath=1., head=0., wide=0., rr=None, low=0.):
        self.low = low                                    # how far he sinks into his knees
        self.r, self.stoop, self.hold, self.sway, self.heavy, self.swing, self.clear, self.more, self.edge, self.breath, self.head, self.wide = r, stoop, hold, sway, heavy, swing, clear, more or (lambda m, clip, f: None), edge, breath, head, wide
        self.l, self.lp = V(l) if l else r.L0['.L'], lp or tuple(r.P0['.L']); self.rr = V(rr) if rr else r.L0['.R']
        a = dict(hip=(0, 0, -.25-low), chest=(stoop, 0, 0), head=(-stoop*.7+head, 0, 0), l=tuple(self.l), lp=self.lp)
        for w_, s in (('fl', 1), ('fr', -1)):
            q = list(r.BASE[w_]); q[0] += s*wide; a[w_] = tuple(q)
        if hold: a.update(g=tuple(hold[0]), d=tuple(hold[1]), rp=tuple(hold[2]), lean=.5, search='on', edge=edge or (0, -1, 0))
        else: a.update(r=tuple(self.rr), rp=tuple(r.P0['.R']))
        self.POSE = r.key(**a)

    def done(self, m, clip, f, lid=0.):
        self.more(m, clip, f); return lids(self.r, m, lid)

    def stand(self, f, N=180):
        t = (f % N)/N; b = (step(0, .42, t)-step(.46, 1, t))*self.breath; q = dict(self.POSE); a = tau*t; h = self.r.H/33
        q['hip'] = (.18*h*sin(a), 0, -.25-self.low-.16*b); q['chest'] = (self.stoop-.05*b, 0, .02*sin(a)); q['head'] = (-self.stoop*.7+self.head+.04*b, 0, .10*sin(a+.5)); q['l'] = tuple(self.l+V((.18*b, -.10*b, .20*b))*h)
        if self.hold: q['g'] = tuple(V(self.hold[0])+V((-.12*b, 0, .22*b))*h); q['search'] = 'new' if f == 0 else 'on'
        else: q['r'] = tuple(self.rr+V((-.18*b, -.10*b, .20*b))*h)
        return self.done(self.r.solve(q), 'Stand', f, blink(f % N, (50, 131)))

    def walk(self, f):
        if f == 0 and self.hold and not getattr(self, 'warm', False):          # the searched arm starts as it will end: no jump where the loop closes
            self.warm = True
            for q in range(-14, 0): self.walk(q)
            self.warm = False
        r, w = self.r, self.r.w; C = w.CYCLE; m = w.moves[f % C]; a = tau*(f-w.first)/C; h = r.H/33
        mat = {b: M.Identity(4) for b in r.bones}
        hips = T(V((-.3*self.sway*sin(a+.3)*h, 0, -self.heavy*(.45+.35*sin(2*a+.5))*h)))@w.hips(f)@pivot(r.mid, ry(.035*self.sway*sin(a+.3)))
        chest = T(hips@r.waist)@w.turned(m, 'Body', .8)@T(-r.waist)@pivot(r.waist, rx(self.stoop+.02*self.heavy*sin(2*a-.4))@ry(-.04*self.sway*sin(a)))
        mat['Hips'], mat['Chest'] = hips, chest
        mat['Head'] = T(chest@r.neck)@w.turned(m, 'Head', .7)@rx(self.stoop*.3+self.head)@T(-r.neck)
        for n in SIDES: mat.update(w.leg(n, f, hips))
        c3 = chest.to_3x3()
        for n in SIDES:
            if n == '.R' and self.hold:
                g, d, p = self.hold; r.reach(mat, chest@r.arm['.R'][0]+c3@(V(g)+V((0, .5*sin(a+pi/2), .3*cos(2*a)))*h), V(d)+V((0, -.06*sin(a+.6), 0)), c3@V(p), self.edge or (0, -1, 0), f == -14); continue
            u, v = w.arm(n, f, self.clear); S, E, W = r.arm[n]
            base_ = (c3@(V(self.l) if n == '.L' else V(self.rr))); sh = chest@S; el = sh+u*(E-S).length; wr = (el+v*(W-E).length)*self.swing+(sh+base_)*(1-self.swing); pole = el-(sh+wr)/2
            r.fold(mat, n, wr, pole if pole.length > .1 else V((0, 1, 0)))
        return self.done(mat, 'Walk', f)

    def keys(self, name, K, loop=False):
        """K = [(frame, dict of changes to the standing pose, way)]"""
        full = [(f0, self.r.key(**dict(self.POSE, **q)), e) for f0, q, e in K]
        def clip(f):
            q = play(full, f)
            if self.hold: q = dict(q, search='new' if f == 0 else 'on')
            return self.done(self.r.solve(q), name, f)
        return (name, K[-1][0], clip)

    def hit(self):
        h = self.r.H/33
        back = dict(hip=(.3*h, 1.6*h, -.7*h), chest=(self.stoop-.34, .06, .16), head=(.22, .05, -.10), l=tuple(self.l+V((1.6, -1.6, 2.4))*h))
        return self.keys('Hit', [(0, {}, 's'), (6, back, 'o'), (12, dict(back, hip=(.3*h, 1.3*h, -.9*h)), 's'), (28, {}, 's')])

    def run(self, extra=(), pictures=None, size=(300, 330), width=None, N=180, marks=None, crossing=True):
        r = self.r; clips = [('Stand', N, lambda f: self.stand(f, N)), ('Walk', r.w.CYCLE, self.walk)]+list(extra)
        save(r, clips, pictures, size, width, marks, crossing)


def save(r, clips, pictures=None, size=(300, 330), width=None, marks=None, crossing=True, walk='Walk'):
    r.bake(clips); r.measure(walk=walk if any(c[0] == walk for c in clips) and hasattr(r, 'w') else None, every=6)
    if r.weapon and crossing: r.crossing(('Hand.R',), 4)
    r.save(base/('game/near/%s/%s.glb' % (r.folder, r.name)), base/('%s/moves/%s.blend' % (r.folder, r.name)), **dict({'ground_units_per_second': r.w.rate/r.w.CYCLE*60} if hasattr(r, 'w') else {}, **(marks or {})))
    if '--preview' in sys.argv:
        c = (0, -.5, r.H*.5); w = width or r.H*1.45; A = next((q for q in clips if q[0].startswith('Attack')), None)
        P = [('a', 'Stand', 0, -28, 10), ('b', 'Stand', 60, 150, 14)]+([('c', 'Walk', 2, 60, 8)] if any(q[0] == 'Walk' for q in clips) else [])
        if A: P += [('d%d' % i, A[0], f, -30, 12) for i, f in enumerate((pictures or [A[1]//4, A[1]//2]))]
        if os.environ.get('PIC') == 'v': return r.pictures(base/('%s/moves/frames' % r.folder), [(r.name+'_spiel', 'Stand', 0, 45, 30, c, w), (r.name+'_spielr', 'Stand', 0, 225, 30, c, w), (r.name+'_vorn', 'Stand', 0, 0, 5, c, w), (r.name+'_hb', 'Stand', 0, *info.get('like', (-35, 14)), c, w), (r.name+'_kopf', 'Stand', 0, 25, 8, info.get('face', (0, -3, r.H*.82)), info.get('facew', r.H*.5))], (420, 420))
        P = [q for q in P if not os.environ.get('PIC') or q[0] in os.environ['PIC'].split(',')]
        r.pictures(base/('%s/moves/frames' % r.folder), [(r.name+'_'+q[0], *q[1:], c, w*(1.15 if q[0].startswith('d') else 1)) for q in P], size)



# ---- creatures without the usual skeleton: any chain of bones, poses given as matrices ---------------------------------------------------------------------------------------------------------
class Creature:
    """bones = [(name, head, tail, parent)], weights(group, p) -> {bone: w}; a clip = function frame -> {bone: matrix that moves the rest pose}; bones left out follow their parent"""
    def __init__(self, name, folder, bones, weights, shares={}, metal=None):
        fk.count(); man = old_man.finish(name, 1); self.name, self.folder, self.man, self.weapon, self.others = name, folder, man, None, []
        have = {g.name for g in man.vertex_groups}; thin(man, {g: q for g, q in shares.items() if g in have}); fk.fill_palette(man)
        if metal: fk.shiny(man, metal)
        self.sc = bpy.context.scene; data = bpy.data.armatures.new(name); rig = self.rig = bpy.data.objects.new(name+'Rig', data); self.sc.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
        for n, a, b, p in bones:
            e = data.edit_bones.new(n); e.head, e.tail = V(a), V(b)
            if p: e.parent = data.edit_bones[p]
        bpy.ops.object.mode_set(mode='OBJECT'); self.up = {n: p for n, a, b, p in bones}; self.at = {n: V(a) for n, a, b, p in bones}; self.bones = [b[0] for b in bones]
        gn = {g.index: g.name for g in man.vertex_groups}; self.kind = [gn[v.groups[0].group] for v in man.data.vertices]; W = [weights(g, v.co) for g, v in zip(self.kind, man.data.vertices)]
        man.vertex_groups.clear(); made = {b: man.vertex_groups.new(name=b) for b in self.bones}
        for i, w in enumerate(W):
            t = sum(w.values())
            for b, x in w.items():
                if x > .0005: made[b].add([i], x/t, 'REPLACE')
        man.parent = rig; man.modifiers.new('Pose', 'ARMATURE').object = rig
        self.arm, self.legs, self.hands, self.feet = {}, {}, {}, {}; self.H = max(v.co.z for v in man.data.vertices)

    def pose(self, local):
        """local = {bone: turn about its own head (4 x 4 or rotation), may carry a shift}; children follow"""
        m = {}
        for b in self.bones:
            p = m[self.up[b]] if self.up[b] else M.Identity(4); q = local.get(b)
            m[b] = p@pivot(self.at[b], q) if q is not None else p.copy()
        return m

    bake, show, shape, save = Rig.bake, Rig.show, Rig.shape, Rig.save
    measure, pictures = Rig.measure, Rig.pictures


def ship(c, clips, scaled=(), pictures=None, size=(300, 300), width=None, marks=None, centre=None):
    c.bake(clips, scaled); c.measure(walk=None, every=6)
    c.save(base/('game/near/%s/%s.glb' % (c.folder, c.name)), base/('%s/moves/%s.blend' % (c.folder, c.name)), **(marks or {}))
    if '--preview' in sys.argv:
        w = width or c.H*1.5; o = centre or (0, 0, c.H*.5); P = pictures or [('a', 'Stand', 0, -28, 10), ('b', 'Stand', 40, 150, 14), ('c', clips[1][0], clips[1][1]//3, 60, 8), ('d0', clips[-1][0], clips[-1][1]//3, -30, 12), ('d1', clips[-1][0], clips[-1][1]//2, -30, 12)]
        if os.environ.get('PIC') == 'v': return c.pictures(base/('%s/moves/frames' % c.folder), [(c.name+'_spiel', 'Stand', 0, 45, 30, o, w), (c.name+'_spielr', 'Stand', 0, 225, 30, o, w), (c.name+'_vorn', 'Stand', 0, 0, 5, o, w), (c.name+'_hb', 'Stand', 0, *info.get('like', (-35, 14)), o, w), (c.name+'_kopf', 'Stand', 0, 25, 8, info.get('face', o), info.get('facew', w*.5))], (420, 420))
        P = [q for q in P if not os.environ.get('PIC') or q[0] in os.environ['PIC'].split(',')]
        c.pictures(base/('%s/moves/frames' % c.folder), [(c.name+'_'+q[0], *q[1:], o, w) for q in P], size)
