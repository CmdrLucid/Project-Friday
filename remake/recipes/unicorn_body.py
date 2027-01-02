"""The unicorn's head, mane and legs after the drawing of the manual p. 22 and the sprite (user 2027-01-02: 'Schnauze und Augen passen auch noch nicht'): slim straight muzzle with a big nostril, round cheek set off from it, firm long mouth,
eyes = narrow red slits under a heavy brow that falls to the nose, ears laid back.  Mane (user: 'zieht sich bis nach vorn ans Horn in einem Stueck', 'hinten geht sie zu weit runter') = one high arch from the horn over the head to between the shoulder blades, short bristles on its ridge.
Legs (user: 'das sind keine menschlichen Beine', 'Position und Funktion des Gelenks') = hind legs of a horse: knee high under the kilt, strong gaskin that runs back and down to the HOCK, which bends BACKWARDS, slim cannon bone forwards down to the tufted fetlock, big round hoof.  A bone more per leg (Cannon); knee and hock bend together (thigh parallel to the cannon bone), as in a horse.
Called by codex_figures.py: `take_out` (old head, mane, legs), `slim_trunk`, then (trunk raised, leg bones set) `put_in`."""
import re
from math import sin, cos, pi, tau
from pathlib import Path
import bpy
from mathutils import Vector as V, Matrix as M
import figurekit as fk
from figurekit import sculpt, line, egg, limb, Skin, patch, turned, X, Y, Z, sides
import old_man

BLUE = ('4869a7', '91aded', '18233f', '9599a8', 'eeeade', '414450', '9396a3', '181924', 'a06a26')     # skin, light, dark, mane, its light, armour, light, dark, brass: Codex's blue one; the others from monsters.py
P, D, N = V((0, -2.5, 31.5)), V((0, -.70, -.714)).normalized(), V((0, -.714, .70)).normalized()      # crown, along the face to the nose, out of the bridge of the nose


def at(a, h, x=0.): return P+D*a+N*h+X*x


def colours(name):
    if name == 'Unicorn_Blue': return BLUE
    m = re.search(r"go\('%s', unicorn, ([^)]*)\)" % name, (Path(__file__).parent/'monsters.py').read_text()); return tuple(re.findall(r"'(\w{6})'", m[1]))


def mix(a, b, k): return ''.join('%02x' % round(int(a[i:i+2], 16)*(1-k)+int(b[i:i+2], 16)*k) for i in (0, 2, 4))


step = lambda a, b, x: (lambda t: t*t*(3-2*t))(max(0, min(1, (x-a)/(b-a))))


EYES = {'Unicorn_Red': ('fcd800', 'fffbc0')}                                    # as in the original palettes: the red one (type 39) has yellow eyes, blue and green pink red ones


def head(sk, skl, skd, eyes=('e01038', 'ff9a8c')):
    sculpt.group = 'Head'; A = M((X, N*-1, D*-1)).transposed().to_euler()       # eggs: their height lies along the face
    with Skin(.11, 5, 1900) as face:
        limb(sk, [(0, .9, 24.6, 2.8), (0, .6, 26.8, 2.35), (0, .1, 28.8, 2.25), (*at(.9, -1.5), 2.1)], 20)      # neck like a man's: stands up out of the shoulders, the head sits on top (user: 'eher ein menschlicher Hals')
        for s in sides:
            limb(sk, [(s*1.75, .5, 29.4, .50), (s*1.55, -1.0, 27.4, .58), (s*.75, -1.9, 25.2, .48)], 12)     # the two cords from behind the ear to the collar
            limb(sk, [(s*1.2, 1.5, 28.6, 1.1), (s*2.3, 1.4, 26.6, 1.25), (s*4.0, .9, 25.0, 1.3)], 12)        # shoulder muscle
        egg(sk, at(2.0, -.55), (1.95, 2.0, 2.3), A, 22, 14)
        egg(sk, (0, -.3, 31.0), (1.95, 2.2, 2.3), n=20, r=12)                    # back of the head, up to the mane
        for s in sides:
            egg(sk, at(3.55, -1.85, s*1.10), (1.02, 1.80, 1.85), A, 20, 12)         # round cheek
            limb(sk, [(*at(2.3, .55, s*1.62), .42), (*at(3.3, .88, s*1.50), .56), (*at(4.3, .98, s*1.08), .50), (*at(5.1, .80, s*.62), .30)], 12)     # brow, falls to the nose
            limb(sk, [(*at(4.0, -.62, s*1.62), .34), (*at(5.2, -.50, s*1.25), .32), (*at(6.4, -.42, s*.98), .22)], 12)                 # cheek bone
            egg(sk, at(7.95, .06, s*.72), (.56, .68, .80), A, 16, 10)            # flared nostril
        limb(sk, [(*at(2.4, .05), 1.5), (*at(4.2, -.15), 1.36), (*at(6.0, -.30), 1.18), (*at(7.6, -.36), 1.08)], 18)                     # straight bridge
        egg(sk, at(7.95, -.46), (1.24, 1.02, .95), A, 20, 12)
        limb(sk, [(*at(4.4, -1.85), 1.08), (*at(6.0, -1.62), .90), (*at(7.5, -1.44), .80), (*at(7.9, -1.38), .72)], 16)                 # lower jaw and chin
    def on(a, h, s, l=.03, d=(.9, .10, .30)):
        """point of the skin beside the head, seen from the side and a little from the front"""
        o = (X*s*d[0]+D*d[1]+N*d[2]).normalized(); q = face.tree.ray_cast(at(a, h, s*.4)+o*9, -o)
        return (q[0]+o*l) if q[0] else at(a, h, s)
    dark = mix(skd, '08060c', .6)
    for s in sides:
        # eye: dark slit, in it a red one with a hot middle; upper edge straight = the brow, lower edge a flat bow
        for c, grow, lift in ((dark, 1., .035), (eyes[0], .76, .085), (eyes[1], .30, .13)):
            rows = []
            for j in range(5):
                v = j/4; row = []
                for i in range(13):
                    u = -1+2*i/12; w = max(0, 1-abs(u)**2.2); a_ = 3.95+1.12*u*grow; top = .50+.02*u; h_ = top-(.5-.5*grow)*.34-(.46*w*grow)*v+.07*w*(1-v)*grow; row.append(on(a_, h_, s, lift))
                rows.append(row)
            patch(c, rows if s > 0 else [r[::-1] for r in rows], lambda p, q: 1)
        q = [on(a, h, s, .02) for a, h in ((2.75, .62), (3.6, .66), (4.6, .58), (5.35, .44))]; line(dark, [(*q[0], 0), (*q[1], .09), (*q[2], .11), (*q[3], 0)], X, 7, 4)        # crease under the brow
        q = [on(a, h, s, .01) for a, h in ((4.2, -.52), (5.0, -.36), (5.7, -.10))]; line(skd, [(*q[0], 0), (*q[1], .06), (*q[2], 0)], X, 6, 4)                         # drawn up skin below the eye
        q = [on(a, h, s, .005) for a, h in ((2.1, -1.0), (1.85, -2.0), (2.5, -3.0), (3.6, -3.35), (4.7, -2.95))]; line(mix(sk, skd, .75), [(*q[0], 0), (*q[1], .10), (*q[2], .13), (*q[3], .11), (*q[4], 0)], X, 6, 4)     # round edge of the cheek
        n0 = on(8.05, .16, s, 0, (.72, .30, .62)); o = (X*s*.72+D*.30+N*.62).normalized(); e = fk.across(o); egg('120a10', n0-o*.05, (.29, .15, .44), M((o.cross(D).normalized(), o, D)).transposed().to_euler(), 12, 8)
        q = [on(a, h, s, .01) for a, h in ((8.55, -.98), (7.8, -1.00), (6.9, -1.02), (6.0, -.94), (5.35, -.68))]; line('120a10', [(*q[0], 0), (*q[1], .085), (*q[2], .09), (*q[3], .07), (*q[4], 0)], X, 6, 4)     # mouth: long, firm, its corner drawn up
        b = at(1.1, .85, s*1.35); t = V((s*.95, 2.0, 3.2)); wd = lambda p, k: (*p, k, k*.42)     # ear laid back
        line(sk, [(*(b-t*.12), 0), wd(b, .62), wd(b+t*.35+X*s*.18, .72), wd(b+t*.72+X*s*.10, .42), (*(b+t), 0)], Y, 12, 4); f = V((0, -.36, .05))
        line(skd, [(*(b+t*.08+f), 0), wd(b+t*.36+X*s*.18+f*.8, .36), (*(b+t*.82+f*.35), 0)], Y, 7, 4)
    sculpt.group = 'Horn'; d = V((0, -.985, .17)).normalized(); a = face.hit(at(2.6, 9), -N)[0]-d*.2; b = a+d*8.4; e1 = fk.across(d); e2 = d.cross(e1)
    line('ece6d4', [(*(a-d*.4), 0), (*a, .60), (*a.lerp(b, .5), .33), (*a.lerp(b, .9), .10), (*b, 0)], X, 14, 3)
    line('a2967a', [(*(a.lerp(b, u)+(e1*cos(u*24)+e2*sin(u*24))*.58*(1-u)), .09*(1-u)+.02, .08*(1-u)+.02) for u in (i/34 for i in range(34))], d, 5, 1)


def mane(c, cl):
    """one piece: a shell drawn along the line from the horn over the crown down the nape; its locks are furrows that run back and down, the ridge bristles"""
    sculpt.group = 'Mane'; tone = mix(c, cl, .72)                  # ONE colour, only lighter and darker: corners of two colours would draw stripes
    path = [V(q) for q in sculpt.spline([(0, -5.0, 30.7), (0, -4.3, 31.8), (0, -2.8, 32.8), (0, -.6, 33.0), (0, 1.4, 32.2), (0, 2.6, 30.4), (0, 3.2, 28.2), (0, 4.0, 26.2), (0, 4.9, 24.4), (0, 5.3, 22.7)], 12)]
    at_ = lambda v, T: (lambda q: T[int(q)]+(T[min(len(T)-1, int(q)+1)]-T[int(q)])*(q-int(q)))(v*(len(T)-1))
    high, wide = (.35, 1.15, 1.75, 2.15, 2.2, 1.95, 1.6, 1.25, .85, .04), (.45, .85, 1.15, 1.6, 2.1, 2.4, 2.35, 1.9, 1.15, .04); n, k, LOCKS = 72, 24, 8; rows = []
    for i in range(n+1):
        u = i/n; q = u*(len(path)-1); a = min(len(path)-2, int(q)); p = path[a].lerp(path[a+1], q-a); t = (path[a+1]-path[a]).normalized(); up = t.cross(X); up = up if up.dot(p-V((0, -.5, 28))) > 0 else -up; row = []
        for j in range(k+1):
            f = (-1+2*j/k)*1.85; side = abs(f)/1.85; w = (u*LOCKS-side**1.15*2.5) % 1; fur = .5-.5*cos(tau*w); ridge = max(0, 1-side*5)
            h, b = at_(u, high), at_(u, wide); g = .87+.17*fur
            row.append(sculpt.vertex(p+X*(b*sin(f)*g)+up*(h*cos(f)*g-.75*min(1, b)*(1-cos(f))+ridge*min(1, h)*.60*(w if w < .75 else (1-w)*3)), tone, .76+.24*fur**.7))
        rows.append(row)
    sculpt.mesh.surface(rows)                               # runs out in one point between the shoulder blades, its locks go on to the end (user: 'der letzte Zipfel ist noch komisch')


def legs(sk, skd, c, cl, hoof_c, J):
    """J[side] = hip, knee, hock, fetlock"""
    for s in sides:
        H, K, B, A = J[s]; u, d, e = K-H, B-K, A-B; sculpt.group = 'Leg%d' % s; fw = lambda ax: (-Y-ax*(-Y).dot(ax)).normalized(); tilt = lambda ax, f: M((ax.cross(f), f*-1, ax)).transposed().to_euler()
        ul, dl, el = u.normalized(), d.normalized(), e.normalized(); F1, F2, F3 = fw(ul), fw(dl), fw(el); heel = (F2*-1+F3*-1).normalized()
        with Skin(.14, 6, 1500) as leg:
            limb(sk, [(*H, 2.45), (*(H+u*.5), 2.65), (*K, 2.05)], 20); egg(sk, H+u*.6+F1*.25+X*s*.3, (1.9, 1.5, 2.9), tilt(ul, F1), 18, 12)      # thigh, mostly under the kilt
            limb(sk, [(*K, 2.05), (*(K+d*.25), 1.95), (*(K+d*.55), 1.42), (*(K+d*.82), 1.02), (*B, .98)], 20)                                    # gaskin
            egg(sk, K+d*.24+F2*.20+X*s*.40, (1.45, 1.45, 2.9), tilt(dl, F2), 18, 12); egg(sk, K+d*.26-F2*.75, (1.35, 1.15, 2.3), tilt(dl, F2), 16, 10); egg(sk, K+F1*.55, (1.2, .9, 1.3), tilt(ul, F1), 16, 10)
            egg(sk, B+heel*.72+Z*.45, (.55, .72, .95), tilt(dl, F2), 14, 10); limb(sk, [(*(K+d*.45-F2*1.05), .45), (*(K+d*.75-F2*1.0), .36), (*(B+heel*.95+Z*.75), .42)], 12)       # point of the hock and the tendon that runs up from it
            egg(sk, B+F3*.25, (1.0, .95, 1.15), tilt(el, F3), 16, 10)
            limb(sk, [(*B, 1.0), (*(B+e*.25), .92), (*(B+e*.6), .80), (*(B+e*.88), .92), (*A, 1.12)], 18); limb(sk, [(*(B+e*.15-F3*.65), .42), (*(B+e*.6-F3*.62), .34), (*(B+e*.95-F3*.70), .48)], 12)        # cannon bone, tendon behind it
        def on(p, o, l=.01): o = o.normalized(); q = leg.tree.ray_cast(p+o*9, -o); return q[0]+o*l if q[0] else p
        for g in (-1, 1):                                                         # hollow between bone and tendon over the hock
            q = [on(K+d*v-F2*w, X*g, .005) for v, w in ((.60, .55), (.76, .58), (.92, .50))]; line(mix(sk, skd, .40), [(*q[0], 0), (*q[1], .11), (*q[2], 0)], Y, 5, 3)
        sculpt.group = 'Foot%d' % s; R = M.Rotation(s*.22, 3, 'Z'); G = V((A.x, A.y, 0)); n = 24
        prof = [(0, 0, 0, 0), (0, 2.05, 2.55, -1.15), (.25, 2.28, 2.85, -1.15), (.95, 2.30, 2.80, -1.05), (1.7, 2.08, 2.42, -.85), (2.35, 1.72, 1.90, -.55), (2.85, 1.40, 1.45, -.25), (3.1, .6, .6, -.1)]      # height, half width, half length, middle: a big round dome
        sculpt.mesh.surface([[sculpt.vertex(G+R@V((w*sin(t), y-l*cos(t), z)), hoof_c, .70+.10*z) for t in (tau*i/n for i in range(n))] if w else [sculpt.vertex(G+R@V((0, -1.15, 0)), hoof_c, .5)] for z, w, l, y in prof])
        rnd = __import__('random').Random(5+s)
        for lay, (m, top, low, out, wd) in enumerate(((19, 4.1, 1.35, 2.15, .46), (15, 5.0, 2.5, 1.62, .42))):      # fetlock: shaggy fur in two rows, every lock of its own length, swept a little aside
            for i in range(m):
                t = tau*(i+.5*lay+.35*rnd.random())/m; o = R@V((sin(t), -cos(t)*1.12, 0)); q = G+R@V((0, -.30, 0)); L = low+.9*rnd.random()-.3; sw = o.cross(Z)*(rnd.random()-.5)*.9; k_ = .92+.2*rnd.random()
                line((c, cl, mix(c, cl, .5), mix(c, cl, .8))[rnd.randrange(4)], [(*(q+o*.80+Z*top), 0), (*(q+o*1.30*k_+Z*(top*.60+L*.40)), wd, .36), (*(q+o*out*k_+sw*.5+Z*(top*.22+L*.78)), wd*.62, .26), (*(q+o*(out+.1)*k_+sw+Z*(L-.35)), 0)], o.cross(Z), 5, 2)


def islands(ob):
    m = ob.data; root = list(range(len(m.vertices))); parts = {}
    def find(i):
        while root[i] != i: root[i] = root[root[i]]; i = root[i]
        return i
    for e in m.edges: a, b = map(find, e.vertices); root[a] = b
    for v in m.vertices: parts.setdefault(find(v.index), []).append(v)
    return list(parts.values())


def take_out(ob):
    """old head, eyes, lids, horn, ears, mane (all that hangs on the head apart from the body itself), legs, hooves and their tufts"""
    import bmesh
    name = {g.index: g.name for g in ob.vertex_groups}; gone = []; most = {'head': 0, 'leg': 0}
    for q in islands(ob):
        w = lambda *k: max(sum(g.weight for g in v.groups if name[g.group].startswith(k)) for v in q); body = min(v.co.z for v in q) < 15 and max(v.co.z for v in q) > 24
        kind = 'leg' if w('Shin', 'Foot') > .5 else 'head' if w('Head', 'Lid') > .2 and not body else None
        if kind: gone += [v.index for v in q]; most[kind] += len(q)
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in gone], context='VERTS'); bm.to_mesh(ob.data); bm.free(); ob.data.update(); print('BODY taken out:', most, flush=True)


def slim_trunk(ob):
    """the stump of the old horse's neck on the body goes down into the new one"""
    grey = 0
    for q in islands(ob):
        if min(v.co.z for v in q) > 17 or max(v.co.z for v in q) < 26 or len(q) < 120: continue       # the body: from the hips to the neck in one piece
        for v in q:
            k = step(24.8, 26.6, v.co.z)*(1-step(3.2, 4.4, abs(v.co.x)))
            if k: v.co.x *= 1-.45*k; v.co.y = .9+(v.co.y-.9)*(1-.60*k); v.co.z = 25+(v.co.z-25)*(1-.55*k); grey += 1
    ob.data.update(); print('BODY neck slimmed:', grey, 'vertices', flush=True)


def put_in(ob, name, rig, dz):
    """dz = how far the trunk was raised"""
    sk, skl, skd, c, cl, arm, arml, armd = colours(name)[:8]; B = rig.data.bones; J = {s: [B[b+('.L' if s > 0 else '.R')].head_local.copy() for b in ('Thigh', 'Shin', 'Cannon', 'Foot')] for s in sides}
    sculpt.start(); head(sk, skl, skd, *([EYES[name]] if name in EYES else [])); mane(c, cl); legs(sk, skd, c, cl, mix(arm, armd, .35), J); new = old_man.finish('Body new', 1); fk.fill_palette(new)
    gn = {g.index: g.name for g in new.vertex_groups}; kind = [gn[v.groups[0].group] for v in new.data.vertices]; new.vertex_groups.clear(); G = {}
    def put(i, **w):
        for b, x in w.items():
            b = b.replace('_', '.')
            if x > .001: (G.get(b) or G.setdefault(b, new.vertex_groups.new(name=b))).add([i], x, 'REPLACE')
    for v, g in zip(new.data.vertices, kind):
        p = v.co
        if g in ('Head', 'Horn'): put(v.index, Head=1)
        elif g == 'Mane': h = step(24.5, 29.5, p.z); put(v.index, Head=h, Chest=1-h)
        else:
            s = -1 if g.endswith('-1') else 1; n = '_L' if s > 0 else '_R'; H, K, B_, A = J[s]; ax = [(b-a).normalized() for a, b in ((H, K), (K, B_), (B_, A))]; over = lambda q, a, b, r_: step(-r_, r_, (p-q).dot((a+b).normalized()))
            if g.startswith('Foot'): put(v.index, **{'Foot'+n: 1}); continue
            hip = step(H.z-2.0, H.z+1.0, p.z); knee = over(K, ax[0], ax[1], 1.3); hock = over(B_, ax[1], ax[2], .8); foot = step(.88, 1.03, (p-B_).dot(ax[2])/(A-B_).length); m = 1-hip
            put(v.index, Hips=hip, **{'Thigh'+n: m*(1-knee), 'Shin'+n: m*knee*(1-hock), 'Cannon'+n: m*knee*hock*(1-foot), 'Foot'+n: m*knee*hock*foot})
        if g in ('Head', 'Horn', 'Mane'): p.z += dz
    count = {}
    for q in new.data.polygons: k = kind[q.vertices[0]].rstrip('-1'); count[k] = count.get(k, 0)+len(q.vertices)-2
    new.data.uv_layers[0].name = ob.data.uv_layers[0].name
    for o in bpy.data.objects: o.select_set(o in (ob, new))
    bpy.context.view_layer.objects.active = ob; bpy.ops.object.join(); print('BODY new parts, triangles:', count, 'figure now', sum(len(q.vertices)-2 for q in ob.data.polygons), flush=True)
