"""peoplekit.py - kit for the people of the towns (2026-12-23, user: all remaining figures, on my own).  One look with Pockets, the old man, the priest: big heads, almond eyes, soft cloth, sturdy shoes.
Works in Pockets' heights (soles 0, belt 12, shoulders 19, chin 20.8, skull 32.35); `finish` scales to the height wanted.  Parts: head (skull, eyes, brows, nose, mouth, ears), hair (shell = combed cap, lock, mane, bun), beard, trunk clothes, skirt, apron,
sleeves + arms + hands, trousers, shoes, armour.  `skin` = weights for every group of the kit, `clips` = Stand and Walk for all of them.  A recipe describes a person: recipes/townsfolk.py, castle_folk.py."""
import os
import sys
from math import sin, cos, pi, tau, sqrt, exp, radians, atan2
from pathlib import Path
import bpy
from mathutils import Vector as V, Matrix as M
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'recipes'))
import figurekit as fk
from figurekit import sculpt, body, line, egg, patch, limb, Skin, spike, ring as band, turned, X, Y, Z, sides
import old_man as om
import pockets as pk
from joints import check_arm
from figure_height import NIGEL_HEIGHT
from rigkit import Rig, thin, along, step, pivot, T, rx, ry, rz, SIDES
sculpt.mesh.no_shade = ('Face', 'Lids')      # mouth line, brows, folds, eyes lie on the skin: no contact shade from them (dark smears above the mouth, user 2026-12-23)

base = Path(os.environ.get('LANDSTALKER_REMAKE_ASSETS', Path.home()/'.landstalker_remake/assets'))
NIGEL = base/'game/near/nigel_study/charm01/Nigel.glb'
MAN = list(pk.SKULL)
WOMAN = [(20.45, 0, -2.45, 0, 0), (20.55, 0, -2.45, .62, .62), (20.95, 0, -2.25, 1.35, 1.5), (21.7, 0, -1.7, 2.35, 2.5), (22.7, 0, -1.1, 3.3, 3.4), (23.8, 0, -.82, 3.9, 3.82), (25.2, 0, -.65, 4.25, 4.04),
         (26.8, 0, -.55, 4.4, 4.2), (27.7, 0, -.45, 4.42, 4.34), (28.8, 0, -.3, 4.3, 4.4), (29.8, 0, -.15, 4.0, 4.23), (30.7, 0, 0, 3.45, 3.73), (31.5, 0, .1, 2.6, 2.85), (32.1, 0, .15, 1.45, 1.6), (32.35, 0, .15, 0, 0)]
CHILD = [(20.75, 0, -1.75, 0, 0), (20.9, 0, -1.8, 1.4, 1.4), (21.4, 0, -1.6, 2.7, 2.6), (22.4, 0, -1.1, 3.95, 3.6), (23.6, 0, -.8, 4.6, 4.05), (24.9, 0, -.65, 4.85, 4.25),
         (26.4, 0, -.55, 4.9, 4.4), (27.7, 0, -.45, 4.85, 4.5), (28.8, 0, -.3, 4.65, 4.5), (29.8, 0, -.15, 4.3, 4.3), (30.7, 0, 0, 3.7, 3.8), (31.5, 0, .1, 2.75, 2.9), (32.1, 0, .15, 1.5, 1.65), (32.35, 0, .15, 0, 0)]
C = V((0, -.4, 26.2))
tone = {}


def people(skin='eab088', warm='d98a66', shade='a8663f', deep='5a2f1c', skull=MAN, lean=.6, wide=1., jaw=1., long_=1.):
    """colours of the skin and shape of the skull for everything that follows; lean 0 = round cheeks .. 1 = hollow"""
    tone.update(skin=skin, warm=warm, shade=shade, deep=deep)
    pk.skin, pk.warm, pk.shade, pk.deep = skin, warm, shade, deep
    k = lambda z: wide*(jaw+(1-jaw)*min(1, max(0, (z-21.5)/3.6)))                        # wide = whole head, jaw = only its lower part, long_ = lower face drawn out
    zz = lambda z: 26.4-(26.4-z)*long_ if z < 26.4 else z
    pk.SKULL = [(z, x, y, w*k(z), h*(.5+.5*k(z))) for z, x, y, w, h in skull] if long_ == 1 else [(z, x, y, w*k(z), h*(.5+.5*k(z))) for z, x, y, w, h in skull]
    pk.relief = lambda x, z: (-.20*exp(-((abs(x)-1.85)/1.15)**2-((z-26.0)/.75)**2)-.30*lean*exp(-((abs(x)-3.0)/1.3)**2-((z-22.7)/1.3)**2)
                              + .13*exp(-(x/2.6)**2-((z-27.4)/.6)**2)+.14*exp(-(x/1.0)**2-((z-21.45)/.55)**2))


face = lambda x, z, d=0.: pk.face(x, z, d)


def blend(a, b, k):
    """colour between two hex colours"""
    return bytes(round(x+(y-x)*k) for x, y in zip(bytes.fromhex(a), bytes.fromhex(b))).hex()


def sock(s, x, z, d=0.):
    """point on the modelled face (the clay of `head`), not on the bare skull: brows and mouth lie on what is really there"""
    h = clay.tree.ray_cast(V((s*x, -30, z)), Y) if clay else (None,)
    return h[0]-Y*d if h[0] else face(s*x, z, d)


clay = None


def eye(s, z=25.5, tilt=.30, low=.46, high=.64, x0=.78, w=2.2, iris=('24140c', '6a3c1c', '120c0a'), look=-.03, lash='2a1712', lashes=False, lid=.24, bag=False, white='f3ebda', big=1.16):
    """almond eye on the skull with a lid of its own (group Lids, lifted by pk.LID_OPEN) for the blink"""
    def at(u, v, d=0.):
        x = x0+w*u; arch = max(.001, sin(pi*u)); mid = z+tilt*u
        lo, hi = mid-low*arch**.8, mid+high*arch**.58
        return face(s*x, lo+(hi-lo)*v, .05+.24*arch*sin(pi*v)**.7+d)
    k = low+high
    patch(white, [[at(i/20, j/10) for j in range(11)] for i in range(21)])
    for c, r, d in ((iris[0], .235*big, .03), (iris[1], .200*big, .045), (blend(iris[1], 'ffffff', .28), .150*big, .052), (iris[2], .108*big, .064)):
        grid = []
        low_ = c not in (iris[0], iris[1], iris[2])                                          # lighter lower half of the iris
        for j in range(15):
            f = .999*sin((j/14-.5)*pi); u = .48+f*r+look*s; span = 1.05*(r/.235)*sqrt(1-f*f)*(1.24/k)
            lo, hi = max(.02, .56-span*.62), min(.99, .56+span*.62)
            if low_: hi = min(hi, .50)
            grid.append([at(u, lo+(max(hi, lo+.001)-lo)*i/8, d) for i in range(9)])
        patch(c, grid)
    egg('fffdf4', at(.40+look*s, .74, .10), (.17, .07, .18), n=10, r=7)
    egg('fffdf4', at(.57+look*s, .30, .09), (.07, .05, .07), n=8, r=5)
    line(lash, [(*at(u, 1, .03), r) for u, r in ((0, 0), (.10, .10), (.35, .16), (.7, .19), (.93, .16), (1.0, 0))], Y, 8)
    line(blend(tone['shade'], tone['skin'], .35), [(*at(u, 0, .02), r) for u, r in ((0, 0), (.2, .04), (.6, .05), (1, 0))], Y, 6)
    if lashes:
        a = at(.92, .95, .05)
        line(lash, [(*at(.72, 1, .04), 0), (*a, .13, .10), (*(a+V((s*.32, .12, .26))), .08, .06), (*(a+V((s*.52, .28, .48))), 0)], Y, 7)
    was, sculpt.group = sculpt.group, 'Lids'
    patch(tone['skin'], [[at(i/16, j/8, .08+.19*sin(pi*i/16)**.6)+pk.LID_OPEN for j in range(9)] for i in range(17)])
    line(lash, [(*(at(u, .0, .10+.17*max(0, sin(pi*u))**.6)+pk.LID_OPEN), r) for u, r in ((0, 0), (.15, .07), (.5, .10), (.85, .08), (1, 0))], Y, 6)
    sculpt.group = was
    top = lambda u: z+tilt*u+high*sin(pi*min(1, max(0, u)))**.58+.10 if 0 < u < 1 else z+tilt*u
    line(tone['skin'], [(*face(s*(x0+w*u), top(u)+.10, .02), q, q*.8) if q else (*face(s*(x0+w*u), z+tilt*u+.1, 0), 0) for u, q in ((-.02, 0), (.15, lid*.7), (.45, lid), (.8, lid*.92), (1.05, 0))], Z, 10)
    if bag:
        line(tone['shade'], [(*face(s*1.05, z-.75, .02), 0), (*face(s*1.5, z-.95, .025), .045), (*face(s*2.05, z-1.0, .03), .05), (*face(s*2.6, z-.88, .025), .04), (*face(s*2.95, z-.70, .02), 0)], Y, 6)


def brow(s, tint, z=27.1, r=.28, inner=0., outer=-.25, arch=.30, x0=.62, x1=3.55, lift=(0., 0.)):
    """a band of hair that lies on the brow: full near the nose, highest at two thirds, runs out to a point; lift = (left, right) raised a little: nobody has two equal brows"""
    up = lift[0 if s > 0 else 1]
    way = lambda u: (x0+(x1-x0)*u, z+up*(.4+.6*u)+inner+(outer-inner)*u+arch*sin(pi*min(1, u*.86+.02))**1.3)
    wide = lambda u: r*(.55+.75*u/.18 if u < .18 else 1.30-.35*(u-.18)/.5 if u < .68 else .95*(1-(u-.68)/.32)**.8)
    n = 16; rows = []
    for i in range(n+1):
        u = i/n; x, zz = way(u); w = max(.02, wide(u)); row = []
        for j in range(7):
            q = -1+j/3; e = (1-q*q)**.6 if abs(q) < 1 else 0
            row.append(sock(s, x+.10*q*u, zz+w*q, .02+.17*e*min(1, w/.16)))
        rows.append(row)
    patch(tint, rows if s > 0 else [r_[::-1] for r_ in rows], lambda a, b: .80+.20*b)
    line(tint, [(*rows[i][3], 0 if i in (0, n) else .035) for i in range(0, n+1, 2)], Z, 5, 1)


def nose(kind='man'):
    """part of the clay: bridge grows out of the brow, wings melt into the cheeks"""
    sk = tone['skin']
    if kind == 'button':
        line(sk, [(0, face(0, 25.6).y+.45, 25.7, 0), (0, face(0, 25.0).y+.18, 25.0, .40, .40), (0, face(0, 24.4).y-.12, 24.45, .52, .46), (0, face(0, 24.0).y+.15, 24.0, .42, .32), (0, face(0, 23.7).y+.4, 23.7, 0)], X, 14, 3)
        for s in sides: egg(sk, (s*.40, face(0, 24.2).y+.18, 24.18), (.30, .34, .26), n=10, r=7)
    elif kind == 'fine':
        line(sk, [(0, face(0, 26.8).y+.45, 26.8, 0), (0, face(0, 26.0).y+.22, 26.0, .40, .40), (0, face(0, 25.2).y-.10, 25.2, .36, .42), (0, face(0, 24.5).y-.42, 24.55, .44, .44), (0, face(0, 24.15).y-.16, 24.15, .38, .30), (0, face(0, 23.8).y+.35, 23.85, 0)], X, 16, 3)
        for s in sides: egg(sk, (s*.38, face(0, 24.3).y+.12, 24.28), (.28, .38, .25), n=10, r=7)
    elif kind == 'big':
        line(sk, [(0, face(0, 27.2).y+.45, 27.2, 0), (0, face(0, 26.4).y+.1, 26.4, .62, .6), (0, face(0, 25.5).y-.5, 25.5, .66, .75), (0, face(0, 24.6).y-1.0, 24.6, .98, .95), (0, face(0, 23.9).y-.6, 23.85, .80, .62), (0, face(0, 23.4).y+.3, 23.4, 0)], X, 18, 3)
        for s in sides: egg(sk, (s*.92, face(0, 24.2).y-.05, 24.2), (.52, .72, .48), n=14, r=9)
    else:
        line(sk, [(0, face(0, 27.3).y+.45, 27.3, 0), (0, face(0, 26.5).y+.12, 26.5, .52, .5), (0, face(0, 25.6).y-.32, 25.6, .48, .58), (0, face(0, 24.8).y-.72, 24.75, .58, .62), (0, face(0, 24.3).y-.62, 24.25, .62, .50), (0, face(0, 23.8).y+.25, 23.75, 0)], X, 16, 3)
        for s in sides: egg(sk, (s*.60, face(0, 24.4).y-.02, 24.32), (.38, .55, .36), (0, 0, s*.25), 12, 8)


def mouth(kind='calm', lips=None, z=22.55, w=1.15, side=.10):
    """line of the mouth in the clay, never quite even (side = one corner higher), corners pressed in; lips = painted ones"""
    up = {'calm': .06, 'smile': .34, 'grin': .42, 'sad': -.22, 'flat': 0.}[kind]
    P = [(-w+2*w*i/10) for i in range(11)]
    Zc = lambda x: z+up*(x/w)**2+side*.5*x/w
    at = lambda x, zz, d: sock(1 if x >= 0 else -1, abs(x), zz, d)
    if kind == 'grin':
        gap = lambda x: .62*(1-(x/w)**2)
        patch('6b2018', [[at(x, Zc(x)-gap(x)*j/4, .03) for x in P] for j in range(5)])
        patch('f7f0de', [[at(x*.86, Zc(x*.86)-.03-.24*(1-(x/w)**2)*j/2, .06) for x in P] for j in range(3)])
    if lips:
        up_ = lambda x: (.17-.10*exp(-(x/.16)**2))*(1-(x/w)**2)**.7; lo = lambda x: .33*(1-(x/w)**2)**.8
        patch(lips, [[at(x*.94, Zc(x*.94)+up_(x)*j/4, .03+.07*sin(pi*j/4)*(1-(x/w)**2)) for x in P] for j in range(5)], lambda a, b: .88)
        patch(lips, [[at(x*.86, Zc(x*.86)-lo(x)*(4-j)/4, .03+.12*sin(pi*j/4)*(1-(x/w)**2)) for x in P] for j in range(5)])
    line(tone['deep'], [(*at(x, Zc(x)+(.05 if abs(x) == w else 0), .01 if abs(x) == w else .04), 0 if abs(x) == w else .030+.040*(1-(x/w)**2)) for x in P], Y, 6, 3)
    if not lips:
        line(blend(tone['shade'], tone['skin'], .45), [(*at(-.45*w, z-.62, .0), 0), (*at(0, z-.70, .015), .06), (*at(.45*w, z-.62, .0), 0)], Y, 6, 3)      # shadow under the lower lip


def ears(kind='round', out=0.):
    for s in sides:
        if kind == 'elf':
            line(tone['skin'], [(s*4.0, -.6, 24.6, 0), (s*4.5, -.6, 24.9, .85, .42), (s*5.7, -.15, 26.0, .95, .36), (s*7.0, .6, 27.6, .55, .22), (s*7.9, 1.1, 28.9, 0)], Y, 14, 4)
            line(tone['warm'], [(s*4.6, -1.02, 25.0, 0), (s*5.6, -.55, 26.0, .5, .1), (s*6.7, .2, 27.4, .28, .08), (s*7.2, .6, 28.1, 0)], Y, 8, 3)
        else:
            w = pk.ring(25)[1]
            egg(tone['skin'], (s*(w+.15), -.3, 25.0), (.90, .72, 1.42), (-.2, s*.15, 0), 14, 10)
            egg(tone['warm'], (s*(w+.50), -.78, 25.15), (.46, .24, .92), (-.2, s*.15, 0), 12, 8)


def head(eyes=None, brows=None, nose_='man', mouth_='calm', lips=None, ears_='round', cheeks=None, neck=2.2, chin=1., folds=0., freckles=False, side=.10):
    """skull, nose, cheek bones, chin and lips are ONE piece of clay (user 2026-12-23: better faces, no red cheeks set on top; `cheeks` is ignored).  folds 0 .. 1 = lines from nose to mouth, chin = how strong it is"""
    global clay
    sk = tone['skin']
    sculpt.group = 'Neck'
    body(sk, [(18.6, 0, .5, 0, 0), (18.7, 0, .5, neck*1.17, neck*1.05), (20.5, 0, .3, neck*1.02, neck*.97), (22.4, 0, .1, neck, neck*.97), (22.5, 0, .1, 0, 0)], 20)
    sculpt.group = 'Head'
    dense = []
    for a, b in zip(pk.SKULL, pk.SKULL[1:]):
        n = 1 if not a[3] or not b[3] else 3
        dense += [tuple(V(a[:3]).lerp(V(b[:3]), k/n))+tuple(V((*a[3:], 0)).lerp(V((*b[3:], 0)), k/n))[:2] for k in range(n)]
    dense.append(pk.SKULL[-1])
    with Skin(.105, 5, 6200) as clay:
        body(sk, dense, 44, lambda i, t, p, gain: (p-V((0, pk.relief(p.x, p.z)*max(0, cos(t)), 0)), gain))
        if nose_: nose(nose_)
        yc = pk.face(0, 21.6).y
        egg(sk, (0, yc+.95, 21.5), (1.35*chin, 1.12, .95), n=18, r=12)                           # chin, softly set in; the cheeks stay smooth (user, twice: 'lass die Backen weg')
        for s in sides:
            line(sk, [(*face(s*.5, 26.9, -.50), 0), (*face(s*1.2, 27.0, -.34), .42), (*face(s*2.4, 27.1, -.32), .44), (*face(s*3.4, 26.8, -.42), .34), (*face(s*3.9, 26.4, -.5), 0)], Z, 10, 3)      # brow
    sculpt.group = 'Face'
    if nose_ in ('man', 'big'):
        for s in sides:
            h = sock(s, .42, 23.98); egg(tone['deep'], h+V((0, .06, 0)), (.17, .12, .09), (.4, 0, s*.3), 9, 6)
    elif nose_:
        for s in sides: egg(tone['shade'], sock(s, .24, 24.02, -.03), (.10, .07, .05), (.4, 0, s*.3), 8, 5)
    if folds:
        for s in sides:
            line(blend(tone['skin'], tone['shade'], .5+.5*folds), [(*sock(s, 1.05, 24.1, .0), 0), (*sock(s, 1.55, 23.5, .015), .05*(.6+folds)), (*sock(s, 1.75, 22.8, .0), 0)], Y, 6)
    for s in sides:
        eye(s, **(eyes or {}))
        if brows: brow(s, **brows)
    if freckles:
        for s in sides:
            for x, z in ((1.7, 24.2), (2.2, 24.45), (2.6, 24.1), (2.05, 23.85), (3.0, 24.4)): egg(tone['shade'], sock(s, x, z, .0), (.085, .03, .075), n=7, r=5)
    if mouth_: mouth(mouth_, lips, side=side)
    if ears_: ears(ears_)


# ---- hair ---------------------------------------------------------------------------------------------------------------------------------------------
def scalp(t, u, zend, d, crown=V((0, .6, 32.3))):
    """point on the way from the crown (u 0) over the skull at the azimuth t (degrees, 0 = front, + = his left) down to the height zend (u 1); below the ears it hangs straight; d = outside the skull"""
    a = radians(t); z0 = max(zend, 25.4)
    y, w, h = pk.ring(z0)
    end = V((w*sin(a), y-h*cos(a), z0)); d0, d1 = (crown-C).normalized(), (end-C).normalized(); ang = max(.02, d0.angle(d1))
    arc = ang*5.6; tail = z0-zend; q = u*(arc+tail)
    if q <= arc:
        k = q/arc
        return pk.on_skull((d0*sin((1-k)*ang)+d1*sin(k*ang)).normalized(), d)
    p = pk.on_skull(d1, d); p.z -= q-arc
    return p


def shell(tint, rim, thick=.62, strands=15, deep=.16, tips=.45, crown=V((0, .6, 32.3)), group='Hair', wave=0., light=None, n=108, m=18, swirl=0.):
    """combed hair as one closed cap: rim(t) = height of its lower edge at the azimuth t; strands = grooves round the head, tips = how far their ends hang out"""
    sculpt.group = group
    outer, inner = [], []
    for i in range(n):
        t = -180+360*i/n
        g = abs(sin(strands*radians(t)/2+.6*sin(radians(t)*3)))**.7                          # 0 in a groove, 1 on a strand
        zr = rim(t)-tips*(g-.45)
        ro = []
        for j in range(m+1):
            u = j/m
            h = thick*(.45+.55*min(1, u*4))*(1-deep*2*(1-g)*min(1, max(0, u-.03)*3))+wave*sin(u*7+t*.05)*u
            if u > .86: h *= 1-.62*((u-.86)/.14)**2
            p = scalp(t+swirl*u*u, u, zr, h, crown)
            ro.append(sculpt.vertex(p, tint, .70+.30*g*(1-.25*u)))
        outer.append(ro)
        inner.append([sculpt.vertex(scalp(t+swirl, 1, zr+.10, .02, crown), tint, .55), sculpt.vertex(scalp(t+swirl*.7, .86, zr+.10, -.12, crown), tint, .5)])
    f = sculpt.mesh.faces
    top = sculpt.vertex(sum((V(sculpt.mesh.coords[r[0]]) for r in outer), V())/n+V((0, 0, .03)), tint, .85)
    for i in range(n): f.append((top, outer[i][0], outer[(i+1) % n][0]))
    for i in range(n):
        a, b = outer[i], outer[(i+1) % n]
        for j in range(m): f.append((a[j], a[j+1], b[j+1], b[j]))
        c, d = inner[i], inner[(i+1) % n]
        f.append((a[m], c[0], d[0], b[m])); f.append((c[0], c[1], d[1], d[0]))


def lock(points, r, tint, flat=.62, axis=Y, n=10, k=4, start=.25):
    """a strand: thick in the middle, pointed at its end"""
    m = len(points); pts = []
    for i, p in enumerate(points):
        u = i/(m-1)
        w = r*min(1, start+(1-start)*(u/.16)) if u < .16 else r*max(.12, 1-max(0, (u-.62)/.38)**1.8)
        pts.append((*p, w, w*flat) if 0 < i < m-1 else (*p, 0))
    line(tint, pts, axis, n, k)


def fringe(tint, ends, r=.85, root=V((.5, -1.8, 32.3)), light=None, d=.55):
    """strands over the forehead: ends = [(x, z), ...]"""
    sculpt.group = 'Hair'
    light = blend(tint, light, .38) if light else None
    for i, (x, z) in enumerate(ends):
        e = V((x, face(x, max(z, 24.5)).y-d*.45, z)); m = pk.on_skull((V((x*.75, -4.6, 30.2))-C).normalized(), d+.25)
        q = root+V((x*.22, 0, 0))
        lock([q, q.lerp(m, .55)+V((0, -.3, .65)), m, m.lerp(e, .55)+V((x*.03, -.30, .1)), e], r, light if light and i % 3 == 1 else tint, .55, X if abs(x) < 2.6 else V((.6, -.6, .4)), 10, 4)


def mane(tint, ts, zend, r=1.7, out_=.9, wave=.7, flare=.8, dark=None, light=None, layers=2):
    """long strands down the back: ts = azimuths"""
    sculpt.group = 'Mane'
    light = blend(tint, light, .45) if light else None
    for L in range(layers):
        for i, t in enumerate(ts):
            tt = t+(7 if L else 0); z1 = zend+(1.8 if L else 0)+.9*sin(i*2.1+L)
            col = dark if dark and L == 0 and layers > 1 else (light if light and (i+L) % 4 == 1 else tint)
            pts = [scalp(tt, u, 25.4, out_*(.6+.6*u)+.45*L*u) for u in (.15, .5, .85)]
            n = max(3, round((25-z1)/2.2))
            for k in range(n+1):
                u = k/n; q = scalp(tt+9*sin(i*1.7+u*4)*u, 1, 25.4-(25.4-z1)*u, out_+.45*L+flare*u**1.2+wave*sin(i*1.3+u*5.5)*u)
                pts.append(q)
            a = radians(tt)
            lock(pts, r*(1 if L == 0 else .85), col, .6, V((cos(a), sin(a), 0)), 10, 3, .3)


# ---- clothes --------------------------------------------------------------------------------------------------------------------------------------------
def trunk_shape(shoulder=1., waist=1., belly=0., chest=0., depth=1.):
    """profile of the trunk (z, x, y, half width, half depth); belly > 0 = stout"""
    T0 = [(11.2, 0, .6, 0, 0), (11.25, 0, .6, 3.75, 3.0), (12.2, 0, .55, 3.7, 2.95), (13.4, 0, .5, 3.75, 3.0), (14.8, 0, .4, 4.05, 3.2), (16.4, 0, .3, 4.5, 3.4), (17.9, 0, .25, 4.85, 3.5), (19.3, 0, .25, 4.55, 3.35), (20.1, 0, .3, 3.8, 2.9), (20.7, 0, .35, 2.7, 2.4), (20.75, 0, .35, 0, 0)]
    o = []
    for z, x, y, w, h in T0:
        k = min(1, max(0, (z-12.5)/5.5)); f = waist+(shoulder-waist)*k; b = belly*exp(-((z-13.8)/2.4)**2)
        c = chest*exp(-((z-17.2)/1.3)**2)
        o.append((z, x, y-.55*b-.35*c, w*f+b*.75 if w else 0, h*f*depth+b*.9+c*.45 if h else 0))
    pk.TORSO = o
    return o


around = lambda t, z, d=0.: pk.around(t, z, d)


def shirt(tint, low=11.25, group='Shirt', fold=.09, d=0., high=20.75, hem=0., n=44, sash=None, stripes=None):
    """cloth over the whole trunk; hem > 0: it stands off below the belt as a tunic down to `low`"""
    sculpt.group = group
    zs = [low+(high-.06-low)*i/18 for i in range(19)]
    rows = []
    def at(t, z):
        zz = max(z, 11.3); p = around(t, zz, d+(hem*((11.8-z)/max(.1, 11.8-low))**.8*(1.5+.22*sin(7*t+1)) if z < 11.8 else 0)); p.z = z
        k = sin(6*t+z*1.3)*max(0, 1-abs(z-14.5)/3.5)
        return p+V((p.x, p.y, 0)).normalized()*fold*k
    top = V((0, .35, high))
    for z in zs:
        rows.append([sculpt.vertex(at(tau*j/n, z), tint, .90+.10*cos(tau*j/n)*0+.06*sin(6*tau*j/n+z*1.3)) for j in range(n)])
    rows.append([sculpt.vertex(top, tint)])
    under = [sculpt.vertex(at(tau*j/n, low)*1-V((sin(tau*j/n), -cos(tau*j/n), 0))*.35, tint, .6) for j in range(n)]
    inside = [sculpt.vertex(V((0, .6, low+.8)), tint, .5)]
    sculpt.mesh.surface([inside, under]+rows)


def neckline(tint, depth=3.0, half=.42, edge=None, z1=20.6, group='Shirt', d=.05):
    """open V or round neck: what shows in it (skin or a shirt below)"""
    sculpt.group = group
    grid = [[around((.03+half*(i/12)**.9)*(j/6-1), z1-depth+depth*i/12, d+.05*(1-(j/6-1)**2)) for j in range(13)] for i in range(13)]
    patch(tint, grid)
    if edge:
        for s in sides:
            pts = [(*around(s*(.03+half*(i/8)**.9), z1-depth+(depth-.05)*i/8, d+.05), 0 if i in (0, 8) else .15, 0 if i in (0, 8) else .12) for i in range(9)]
            line(edge, pts, X, 8, 2)


def vest(tint, opening=.45, low=11.0, high=20.4, d=.35, edge=None, group='Waistcoat', flare=.4, collar=None):
    """open waistcoat, one closed cross-section carried round the back"""
    sculpt.group = group
    n, m = 52, 12; rows = []
    op = lambda z: opening*(1+.55*(1-min(1, max(0, (z-low)/(high-low))))**2)
    for k in range(n+1):
        q = k/n; row = []; zs = [low+(high-low)*i/m for i in range(m+1)]
        for lift, order in ((d, zs), (.08, zs[::-1])):
            for z in order:
                t = op(z)+(tau-2*op(z))*q; f = flare*max(0, (13.6-z)/2.6)**1.5+.10*sin(9*t)*max(0, (15.5-z)/4)
                row.append(sculpt.vertex(around(t, max(z, 11.3), lift+f)-V((0, 0, max(0, 11.3-z))), tint, (.94+.06*sin(9*t)) if lift == d else .65))
        rows.append(row)
    for e in (rows[0], rows[-1]):
        a, b = e[:m+1], e[m+1:][::-1]
        for i in range(m): sculpt.mesh.faces.append((a[i], a[i+1], b[i+1], b[i]))
    sculpt.mesh.surface(rows)
    if edge:
        for s in sides:
            pts = [(*around(s*op(z), max(z, 11.3), d+flare*max(0, (13.6-z)/2.6)**1.5)-V((0, 0, max(0, 11.3-z))), .19, .17) for z in (low+(high-low)*i/12 for i in range(13))]
            pts = [(V(p[:3])) for p in pts]
            line(edge, [(*pts[0], 0)]+[(*p, .20, .18) for p in pts[1:-1]]+[(*pts[-1], 0)], Y, 8, 2)


def belt(tint, buckle=None, z=12.0, h=.62, d=.12, group='Belt'):
    sculpt.group = group
    y, w, dd = pk.trunk(max(z, 11.4))
    line(tint, [((w+d)*sin(t), y-(dd+d)*cos(t), z, h, .26) for t in (tau*i/40 for i in range(41))], Z, 10, 1)
    if buckle:
        p = V((0, y-dd-d-.22, z))
        egg(buckle, p, (.88, .22, .74), n=18, r=9); egg(tint, p-Y*.12, (.48, .16, .40), n=14, r=8)


def skirt(tint, top=12.4, low=.35, r0=(3.95, 3.15), r1=(7.6, 7.0), folds=9, depth=.45, hem=None, hem_h=1.3, group='Skirt', n=72, m=20, bulge=.35, y0=.55, d=0., light=None):
    """long bell with folds that grow towards the hem, closed inside"""
    sculpt.group = group
    def at(t, v, dd=0.):
        k = v**(1-bulge)
        w, h = r0[0]+(r1[0]-r0[0])*k, r0[1]+(r1[1]-r0[1])*k
        f = depth*v**.8*(sin(folds*t+1.1*sin(2*t))+.35*sin((folds*2+1)*t+.7))
        return V(((w+f+dd)*sin(t), y0-(h+f+dd)*cos(t), top+(low-top)*v+.12*sin(folds*t+2)*v))
    parts = [(tint, 0, 1 if not hem else 1-hem_h/(top-low))]+([(hem, 1-hem_h/(top-low), 1)] if hem else [])
    for c, v0, v1 in parts:
        rows = []; mm = m if v1-v0 > .5 else 3
        for i in range(mm+1):
            v = v0+(v1-v0)*i/mm
            rows.append([sculpt.vertex(at(tau*j/n, v, d), c, .84+.16*sin(folds*tau*j/n+1.1*sin(2*tau*j/n))*v) for j in range(n)])
        if v0 == 0: rows.insert(0, [sculpt.vertex(V((0, y0, top+.05)), c)])
        if v1 == 1:
            rows.append([sculpt.vertex(at(tau*j/n, 1, d-.4), c, .5) for j in range(n)])
            rows.append([sculpt.vertex(V((0, y0, low+2.5)), c, .35)])
        sculpt.mesh.surface(rows)
    return at


def apron(tint, at, half=1.25, low=.90, edge=None, bib=None, d=.28, group='Apron', waistband=None):
    """apron on a skirt whose surface is `at`; bib = colour of its upper part on the breast"""
    sculpt.group = group
    def p(u, v, dd): return at(half*(1-.10*(1-v))*u, v*low*(1-.05*u*u), dd)
    g = [[p(-1+2*j/24, i/18, d) for j in range(25)] for i in range(19)]
    b = [[p(-1+2*j/24, i/18, d-.18) for j in range(25)] for i in range(19)]
    patch(tint, g, lambda a, c: .90+.10*sin(c*22)); patch(tint, [r[::-1] for r in b], lambda a, c: .6)
    E = [g[i][0] for i in range(19)]+g[18][1:]+[g[i][24] for i in range(17, -1, -1)]
    line(edge or tint, [(*E[0], 0)]+[(*q, .14, .12) for q in E[1:-1]]+[(*E[-1], 0)], Y, 7, 1)


def boots(tint='7a451d', sole='2e170b', cuff=None, dark='3a1e0e'):
    om.sole, om.tan, om.honey, om.brown = sole, tint, cuff or tint, dark
    om.boots()


def trousers(tint, r=1., low=5.0, cuffed=True):
    sculpt.group = 'Pelvis'
    body(tint, [(9.3, 0, .6, 0, 0), (9.35, 0, .6, 3.3, 2.6), (10.2, 0, .6, 3.95, 3.1), (11.4, 0, .55, 4.0, 3.2), (11.9, 0, .55, 3.9, 3.1), (11.95, 0, .55, 0, 0)], 30)
    for s in sides:
        sculpt.group = 'Trousers%d' % s
        x = 2.25*s
        line(tint, [(x*.95, .7, 11.7, 0), (x*.95, .7, 10.6, 2.1, 2.5), (x, .55+.15*s, 9.2, 2.15*r, 2.4*r), (x*1.02, .35+.3*s, 7.8, 2.05*r, 2.25*r), (x*1.04, .4+.4*s, 6.6, 2.0*r, 2.2*r), (x*1.05, .41+.47*s, 5.6, 1.95*r, 2.2*r), (x*1.05, .41+.48*s, low, 1.75*r, 1.95*r), (x*1.05, .41+.48*s, low, 0)], X, 22, 3)


ARMS = {1: (V((4.75, .15, 18.7)), V((6.15, .75, 15.0)), V((6.35, -1.05, 11.7)))}
ARMS[-1] = tuple(V((-q.x, q.y, q.z)) for q in ARMS[1])
HANDS = {}


def arms(sleeve=None, kind='short', cuff=None, r=1., hand=None, puff=1., glove=None, out_=0.):
    """hanging arms with loosely closed hands; kind: bare, short (puffed to above the elbow), long, wide (robe)"""
    for s in sides:
        sh, el, wr = [q+V((s*out_, 0, 0)) for q in ARMS[s]]
        f, u = (wr-el).normalized(), (el-sh).normalized()
        knuck = (f+V((-s*.08, 0, -.12))).normalized(); thumb = V((-s*.25, -1, .1)); thumb = (thumb-knuck*thumb.dot(knuck)).normalized()
        check_arm('%+d' % s, s, sh, el, wr, knuck, thumb, (0, -1, 0))
        HANDS[s] = knuck, thumb
        palm = knuck.cross(thumb); palm = -palm if palm.x*s > 0 else palm
        sk = glove or hand or tone['skin']
        sculpt.group = 'Arm%d' % s
        first, start = len(sculpt.mesh.coords), len(sculpt.mesh.faces)
        line(sk, [(*(sh-u*.3), 0), (*(sh+u*.1), 1.35*r), (*(sh+u*1.8), 1.38*r), (*(el-u*.3), 1.30*r), (*(el+f*.7), 1.36*r), (*(el+f*1.9), 1.26*r), (*(wr-f*.6), 1.0*r), (*wr, .94*r)]
             + [(*(wr+knuck*.6), 1.10, .86), (*(wr+knuck*1.4), 1.25, .84), (*(wr+knuck*2.1), 1.17, .76), (*(wr+knuck*2.5), 0)], thumb, 18, 4)
        ball = wr+knuck*.9+thumb*.85+palm*.2
        line(sk, [(*(wr+knuck*.4+thumb*.3), 0), (*ball, .55), (*(ball+knuck*.75+thumb*.25+palm*.35), .5), (*(ball+knuck*1.45+thumb*.02+palm*.8), .42), (*(ball+knuck*1.85-thumb*.2+palm*1.0), 0)], palm, 12, 3)
        om.fuse(first, start, cell=.11, rounds=6, triangles=1700)
        for j in range(4):
            o = wr+knuck*2.0+thumb*(.93-.6*j); c = 1+.07*j
            line(sk, [(*(o-knuck*.5), 0), (*(o+knuck*.05), .37), (*(o+knuck*.75+palm*.22*c), .36), (*(o+knuck*1.05+palm*.85*c), .34), (*(o+knuck*.68+palm*1.38*c), .3), (*(o+knuck*.32+palm*1.42*c), 0)], thumb, 9, 2)
        if not sleeve or kind == 'bare': continue
        sculpt.group = 'Sleeve%d' % s
        k = puff
        if kind == 'short':
            line(sleeve, [(*(sh-V((s*1.5, 0, -.45))), 0), (*(sh-V((s*.55, 0, -.15))), 1.7*k, 1.8*k), (*(sh+u*.7), 1.95*k, 2.0*k), (*(sh+u*1.9), 1.95*k, 2.0*k), (*(sh+u*2.8), 1.62*r, 1.66*r), (*(sh+u*3.0), 0)], Y, 20, 4)
            if cuff:
                line(cuff, [(*(sh+u*2.5), 0), (*(sh+u*2.55), 1.65*r, 1.65*r), (*(sh+u*2.8), 1.76*r, 1.76*r), (*(sh+u*3.15), 1.74*r, 1.74*r), (*(sh+u*3.35), 1.5*r, 1.5*r), (*(sh+u*3.37), 0)], Y, 18, 2)
        else:
            w = 2.7 if kind == 'wide' else 1.45
            line(sleeve, [(*(sh-V((s*1.5, 0, -.45))), 0), (*(sh-V((s*.55, 0, -.15))), 1.7*k, 1.8*k), (*(sh+u*.7), 1.85*k, 1.9*k), (*(sh+u*2.2), 1.75*k, 1.8*k), (*(el-u*.2), 1.62*r, 1.66*r), (*(el+f*1.0), 1.66*r, 1.7*r), (*el.lerp(wr, .72), (1.45+w)/2*r, (1.45+w)/2*r), (*(wr-f*.25), w*r, w*r), (*(wr+f*.02), w*r*.98, w*r*.98), (*(wr-f*.7), 0)], thumb, 20, 3)
            if cuff:
                line(cuff, [(*(wr-f*.95), 0), (*(wr-f*.93), w*r*1.0), (*(wr-f*.7), w*r*1.12), (*(wr-f*.1), w*r*1.14), (*(wr+f*.12), w*r*1.02), (*(wr+f*.12), 0)], thumb, 20, 2)


# ---- finish ---------------------------------------------------------------------------------------------------------------------------------------------
def finish(name, height, top=None):
    """one object, scaled so that the skull (32.35, or `top`) is `height` high; -> object, scale"""
    k = height/(top or 32.35)
    fk.count()
    ob = om.finish(name, k)
    return ob, k


LEG = {s: (V((2.2*s, .7, 11.0)), V((2.3*s, .35+.3*s, 7.0)), V((2.39*s, .41+.48*s, 3.2))) for s in sides}


def rest_of(k):
    return dict(legs={n: tuple(q*k for q in LEG[s]) for n, s in SIDES.items()}, arm={n: [q*k for q in ARMS[s]] for n, s in SIDES.items()}, hands={n: HANDS[s] for n, s in SIDES.items()})


def weights(rest, k, skirt_=(12.4, .35), own=None):
    """weights for the groups of the kit; own(group, p) may answer first"""
    top, low = skirt_
    def skin(group, p):
        q = own(group, p) if own else None
        if q: return q
        z = p.z/k; x = abs(p.x)/k; n = '.L' if p.x > 0 else '.R'
        if group == 'Lids': return {'Lids': 1}
        if group in ('Head', 'Face', 'Hair', 'Beard', 'Moustache', 'Hat', 'Metal_Helmet', 'Plume'): return {'Head': 1}
        if group == 'Mane':
            a = 1-step(19.5, 24.5, z)
            return {'Head': 1-a, 'Mane': a}
        if group == 'Neck':
            w = step(18.8, 21.4, z); return {'Chest': 1-w, 'Head': w}
        if z < 11.6 and group in ('Shirt', 'Waistcoat', 'Coat'):    # hem of a tunic: exactly as the trousers below it
            hp = step(9.0, 11.6, z); r = step(-1.2, 1.2, p.x/k)
            return {'Hips': hp, 'Thigh.L': (1-hp)*r, 'Thigh.R': (1-hp)*(1-r)}
        if group in ('Shirt', 'Waistcoat', 'Coat', 'Cape', 'Metal_Chest', 'Collar'):
            w = step(11.6, 15.6, z); u = .30*step(3.6, 5.6, x)*step(15.5, 17.5, z)
            return {'Hips': 1-w, 'Chest': w*(1-u), 'Upper'+n: w*u}
        if group in ('Belt', 'Pelvis'): return {'Hips': 1}
        if group in ('Skirt', 'Robe', 'Apron'):                    # a bell wide enough for short steps: it swings on a bone of its own
            a = 1-step(low+(top-low)*.45, top, z); c = step(12.4, 15.6, z)
            return {'Hips': (1-a)*(1-c), 'Skirt': a*(1-c), 'Chest': c}
        n = '.R' if group.endswith(('-1', '.R')) else '.L'
        H, K, A = rest['legs'][n]; S, E, W = rest['arm'][n]
        if group.startswith('Trousers'):
            hip = step(9.4, 11.6, z); shin = 1-step(5.9, 8.1, z)
            return {'Hips': hip, 'Thigh'+n: (1-hip)*(1-shin), 'Shin'+n: (1-hip)*shin}
        if group.startswith('Boot'):
            w = step(2.6, 4.4, z); return {'Foot'+n: 1-w, 'Shin'+n: w}
        if group.startswith('Metal_Greave'): return {'Shin'+n: 1}
        if group.startswith('Metal_Pauldron'): return {'Upper'+n: .55, 'Chest': .45}
        if group.startswith('Metal_Bracer'): return {'Fore'+n: 1}
        if group.startswith('Metal_Cuisse'): return {'Thigh'+n: 1}
        if group.startswith(('Arm', 'Sleeve')):
            fore = step(-.24, .26, along(p, E, W)) if along(p, S, E) > .5 else 0
            hand = step(.86, 1.05, along(p, E, W)) if fore > .5 and group.startswith('Arm') else 0
            sh = step(-.22, .16, along(p, S, E))
            return {'Chest': 1-sh, 'Upper'+n: sh*(1-fore), 'Fore'+n: sh*fore*(1-hand), 'Hand'+n: sh*fore*hand}
        raise KeyError(group)
    return skin


def rigged(name, ob, k, own=None, stride=1., extra=(), skirt_=(12.4, .35), weapon=None, grip=None, others=(), hip=(0, .6, 10.8), waist=(0, .5, 13.2), neck=(0, .3, 20.4)):
    """skeleton + Nigel's walk for a figure of the kit"""
    rest = rest_of(k)
    if grip is not None: rest['grip'] = grip
    ex = [('Lids', V((0, -3, 25.5))*k, V((0, -4, 25.5))*k, 'Head')]+list(extra)
    if any(g.name in ('Skirt', 'Robe') for g in ob.vertex_groups): ex.append(('Skirt', V((0, .55, skirt_[0]))*k, V((0, .55, skirt_[1]))*k, 'Hips'))
    if any(g.name == 'Mane' for g in ob.vertex_groups): ex.append(('Mane', V((0, 4.2, 25))*k, V((0, 5, 15))*k, 'Head'))
    r = Rig(name, ob, rest, V(hip)*k, V(waist)*k, V(neck)*k, weights(rest, k, skirt_, own), ex, weapon, 'Boot%d', others)
    r.k = k; r.rest = rest
    r.nigel(NIGEL, stride)
    r.L0 = {n: rest['arm'][n][2]-rest['arm'][n][0] for n in SIDES}
    r.P0 = {n: rest['arm'][n][1]-(rest['arm'][n][0]+rest['arm'][n][2])/2 for n in SIDES}
    return r


REST = 240


def dress(r, m, lid=0., mane=(0., 0.), more=None, skirt=(0., 0.)):
    """bones that follow others"""
    k = r.k
    m['Lids'] = m['Head']@T(-pk.LID_OPEN*k*lid)
    if 'Mane' in r.bones: m['Mane'] = m['Head']@pivot(V((0, 4.2, 25))*k, rx(mane[0])@ry(mane[1]))
    if 'Skirt' in r.bones: m['Skirt'] = T(m['Hips']@V((0, .55*k, 12.2*k)))@rx(skirt[0])@ry(skirt[1])@T(-V((0, .55, 12.2))*k)      # hangs straight down, whatever the hips do
    if more: more(m)
    return m


def blink(f, at): return max(max(0, min(1, (f-b+4)/3)) if f < b else 1-step(b+1, b+7, f) for b in at)


def stand_clip(r, stoop=0., breath=1., look=.07, more=None, blinks=(58, 150, 163), pose=None, lean=0.):
    """240 frames: breath, weight from foot to foot, a look to the side, blinks"""
    k = r.k
    def clip(f):
        t = (f % REST)/REST; b = (step(0, .42, t)-step(.46, 1, t))*breath
        q = r.key(hip=(.10*sin(tau*t)*k, 0, (-.12-.07*b)*k), chest=(stoop-.022*b, .006*sin(tau*t), .010*sin(tau*t+1)), head=(-stoop*.6+.020*b, .015*sin(tau*t), look*sin(tau*t+.5)),
                  l=tuple(r.L0['.L']+V((.06*b, -.05*b, .10*b))*k), lp=tuple(r.P0['.L']), r=tuple(r.L0['.R']+V((-.06*b, -.05*b, .10*b))*k), rp=tuple(r.P0['.R']))
        if pose: q.update(pose(t, b))
        return dress(r, r.solve(q), blink(f % REST, blinks), (.012*b, .01*sin(tau*t)), more, (.004*b, .010*sin(tau*t-.6)))
    return clip


def walk_clip(r, sway=1., stoop=0., swing=1., clear=.18, bob=0., more=None, hold=None, head_=.7, after=None):
    """Nigel's walk; swing = how much the arms take part; hold(f, a, mat, chest) may set the right arm itself"""
    w, k = r.w, r.k; C = w.CYCLE
    def clip(f):
        m = w.moves[f % C]; a = tau*(f-w.first)/C
        mat = {b: M.Identity(4) for b in r.bones}
        hips = T(V((-.22*sway*sin(a+.3)*k, 0, -bob*(1+cos(2*a+.6))*k)))@w.hips(f)@pivot(r.mid, ry(.03*sway*sin(a+.3)))
        tw = w.turned(m, 'Body', min(1, .45+.45*swing))
        chest = T(hips@r.waist)@tw@T(-r.waist)@pivot(r.waist, rx(stoop)@ry(-.03*sway*sin(a+.3)))
        mat['Hips'], mat['Chest'] = hips, chest
        mat['Head'] = T(chest@r.neck)@w.turned(m, 'Head', head_)@rx(stoop*.35)@T(-r.neck)
        for n in SIDES: mat.update(w.leg(n, f, hips))
        for n, s in SIDES.items():
            if n == '.R' and hold:
                hold(f, a, mat, chest); continue
            u, v = w.arm(n, f, clear); S, E, W = r.arm[n]; u0, v0 = (E-S).normalized(), (W-E).normalized()
            u, v = u0.lerp(u, swing).normalized(), v0.lerp(v, swing).normalized()
            sh = chest@S; el = sh+u*(E-S).length; wr = el+v*(W-E).length; pole = el-(sh+wr)/2
            r.fold(mat, n, wr, pole if pole.length > .05 else V((s*.3, 1, 0)))
        if after: after(f, a, mat)
        return dress(r, mat, 0., (.07+.05*cos(2*a-1.4), .06*sin(a-1.0)), more, (.020*sin(2*a-.6), .055*sin(a-.7)))
    return clip


def save(r, folder, name, clips, scaled=(), pictures=None, marks=None, size=(300, 380), centre=None, width=None):
    """bake, check, write game/near/<folder>/<name>.glb; pictures = [(file, clip, frame, azimuth, elevation, ...)]"""
    r.bake(clips, scaled)
    r.measure(walk='Walk' if any(c[0] == 'Walk' for c in clips) else None, every=6)
    fk.fill_palette(r.man)
    r.save(base/('game/near/%s/%s.glb' % (folder, name)), base/('%s/moves/%s.blend' % (folder, name)), **dict(ground_units_per_second=r.w.rate/r.w.CYCLE*60 if hasattr(r, 'w') else 0, **(marks or {})))
    if '--preview' in sys.argv:
        h = max(v.co.z for v in r.man.data.vertices); c = centre or (0, 0, h*.5); wd = width or h*1.30
        P = pictures or [('a', 'Stand', 0, -22, 8), ('b', 'Stand', 90, 150, 12), ('c', 'Walk', 2, 60, 8), ('d', 'Walk', 14, 60, 8), ('kopf', 'Stand', 0, -16, 4, (0, -1, h*.80), h*.52)]
        if os.environ.get('PIC') == 'v': P = [('spiel', 'Stand', 0, 45, 30), ('spielr', 'Stand', 0, 225, 30), ('vorn', 'Stand', 0, 0, 5), ('kopf', 'Stand', 0, 20, 5, (0, -1, h*.80), h*.52)]; size = (420, 420); wd = h*1.35
        r.pictures(base/('%s/moves/frames' % folder), [((name+'_'+p[0]), *p[1:3], *p[3:5], *(p[5:] if len(p) > 5 else (c, wd))) for p in P], size)


# ---- armour, robes, beards: for castle_folk.py and the enemies in armour ----------------------------------------------------------------------------------------
def cuirass(tint, trim=None, low=12.6, high=20.1, d=.34, ridge=.35, rivets=None):
    """breast and back plate over the trunk, a soft ridge down the front"""
    sculpt.group = 'Metal_Chest'; n = 44; rows = []
    zs = [low+(high-low)*i/14 for i in range(15)]
    def at(t, z, dd):
        p = around(t, z, dd+.35*exp(-((z-17.0)/1.8)**2)*max(0, cos(t))); return p+V((0, -ridge*exp(-(t/.18)**2)*exp(-((z-16.6)/2.6)**2), 0)) if abs(t) < 1 else p
    ts = [-pi+tau*j/n for j in range(n)]
    rows.append([sculpt.vertex(at(t, low, -.1), tint, .5) for t in ts])
    for z in zs: rows.append([sculpt.vertex(at(t, z, d), tint, .86+.14*cos(t)*.5+.07) for t in ts])
    rows.append([sculpt.vertex(at(t, high, -.1), tint, .6) for t in ts])
    sculpt.mesh.surface(rows)
    if trim:
        for z in (low+.1, high-.05): line(trim, [(*at(t, z, d+.05), .24, .20) for t in ts+[pi]], Z, 8, 1)
    if rivets:
        for t in (-1.0, -.6, .6, 1.0): egg(rivets, at(t, high-.75, d+.04), (.17, .17, .17), n=8, r=5)


def pauldrons(tint, trim=None, r=2.35, lames=1, out_=.35, up=.35, cap=.62):
    for s in sides:
        sh, el, _ = ARMS[s]; u = (el-sh).normalized()
        sculpt.group = 'Metal_Pauldron%d' % s
        ax = (Z*.75+X*s*.66).normalized(); c = sh+V((s*out_, 0, up))
        prof = [(r*cos(q), r*sin(q)) for q in (pi*cap*i/10 for i in range(11))]
        turned(tint, c, ax, prof+[(prof[-1][0]-.12, prof[-1][1]+.10), (prof[-1][0]-.18, prof[-1][1]-.18), (0, r*.5)], 30)
        if trim: band(trim, c+ax*(prof[-1][0]-.08), ax, prof[-1][1]+.06, .17, .15, 30, 7)
        for i in range(lames):
            q = sh+u*(1.7+.95*i)
            turned(tint, q, -u, [(.9, r*.55), (.5, r*.80), (0, r*.86), (-.45, r*.84), (-.55, r*.6)], 24)


def bracers(tint, trim=None, r=1.62):
    for s in sides:
        _, el, wr = ARMS[s]; f = (wr-el).normalized(); L = (wr-el).length
        sculpt.group = 'Metal_Bracer%d' % s
        turned(tint, el, f, [(L*.12, r*.7), (L*.14, r*1.12), (L*.3, r*1.06), (L*.6, r*.92), (L*.92, r*.84), (L*.95, r*.6)], 24)
        if trim:
            band(trim, el+f*L*.17, f, r*1.12, .16, .14, 24, 7); band(trim, el+f*L*.90, f, r*.85, .14, .13, 24, 7)


def greaves(tint, trim=None, knee=True, shoe=None, sole='2a2a30'):
    """shin plates over the legs, knee caps; shoe = steel shoes in place of boots"""
    for s in sides:
        H, K, A = LEG[s]; x = 2.3*s
        if shoe: pass
        sculpt.group = 'Metal_Greave%d' % s
        body(tint, [(3.5, x, A.y, 1.6, 1.7), (3.55, x, A.y, 2.15, 2.3), (4.6, x, A.y-.02, 2.2, 2.35), (5.9, x, A.y-.05, 2.35, 2.5), (6.6, x, A.y-.05, 2.3, 2.45), (6.62, x, A.y, 1.7, 1.8)], 26)
        if knee:
            egg(tint, (x, K.y-1.75, 7.35), (1.35, .95, 1.35), n=18, r=12)
            if trim: band(trim, V((x, K.y-2.55, 7.35)), -Y, .62, .16, .14, 18, 6)
        if trim: line(trim, [(x+2.4*sin(t), A.y-.05-2.55*cos(t), 6.35, .18, .16) for t in (tau*i/26 for i in range(27))], Z, 7, 1)


def beard(tint, length=1., width=1., light=None, moustache=True, tips=5, group='Beard'):
    sculpt.group = group
    with Skin(.16, 5, 1500):
        for s in sides:
            egg(tint, (s*3.55*width, -3.6, 23.1), (.95, 1.5, 1.7), (0, s*.2, s*.3), 14, 9)
            egg(tint, (s*2.7*width, -5.0, 21.8), (1.5, 1.5, 1.5), n=16, r=10)
        egg(tint, (0, -5.9, 21.0), (2.7*width, 1.7, 1.5), n=20, r=12)
        limb(tint, [(0, -5.6, 21.0, 2.0*width), (0, -5.5, 21.0-2.0*length, 1.7*width), (0, -5.0, 21.0-3.6*length, .8*width)], 18, 3)
    for i in range(tips):
        a = -1+2*i/(tips-1)
        lock([V((2.6*a*width, -6.4+.7*a*a, 21.6)), V((2.3*a*width, -6.9+.7*a*a, 20.2-.6*length)), V((1.7*a*width, -6.6+.5*a*a, 19.6-1.9*length*(1-.3*abs(a)))), V((1.2*a*width, -6.0, 19.4-3.4*length*(1-.35*abs(a))))], .72, light if light and i % 2 else tint, .7, X, 9, 3, .5)
    if moustache:
        for s in sides:
            line(tint, [(-s*.1, -4.9, 23.2, 0), (s*.5, -5.55, 22.95, .5, .5), (s*1.3, -5.45, 22.6, .55, .5), (s*2.1, -5.05, 22.0, .42, .4), (s*2.7, -4.7, 21.3, 0)], Z, 12, 3)


def robe(tint, low=.6, r1=(6.4, 5.8), open_=0., lining=None, hem=None, folds=9, depth=.35, top=19.9, d=.45, belt_z=None, n=72, m=26, group='Robe'):
    """long robe from the shoulders to the ground; open_ = half width of the front gap (radians)"""
    sculpt.group = group
    def at(t, v, dd):
        z = top+(low-top)*v; zz = max(12.0, z); p = around(t, min(zz, 20.0), dd)
        if z < 12.0:
            k = (12.0-z)/(12.0-low); w = V((r1[0]*sin(t), .6-r1[1]*cos(t), z)); q = p.lerp(w, k**.8); f = depth*k*(sin(folds*t+1.1*sin(2*t)))
            p = q+V((sin(t), -cos(t), 0))*f
        p.z = z
        return p
    ts = [open_+(tau-2*open_)*j/n for j in range(n+1)]
    parts = [(tint, 0, .93 if hem else 1)]+([(hem, .93, 1)] if hem else [])
    for c, v0, v1 in parts:
        k = m if v1-v0 > .5 else 3
        out_ = [[sculpt.vertex(at(t, v0+(v1-v0)*i/k, d), c, .84+.16*sin(folds*t+1.1*sin(2*t))*(v0+(v1-v0)*i/k)) for t in ts] for i in range(k+1)]
        inn = [[sculpt.vertex(at(t, v0+(v1-v0)*i/k, d-.32), lining or c, .6) for t in ts] for i in range(k+1)]
        f = sculpt.mesh.faces
        for i in range(k):
            for j in range(n):
                f.append((out_[i][j], out_[i][j+1], out_[i+1][j+1], out_[i+1][j])); f.append((inn[i+1][j], inn[i+1][j+1], inn[i][j+1], inn[i][j]))
            if open_:
                f.append((out_[i][0], out_[i+1][0], inn[i+1][0], inn[i][0])); f.append((inn[i][n], inn[i+1][n], out_[i+1][n], out_[i][n]))
        if v1 == 1:
            for j in range(n): f.append((out_[k][j], out_[k][j+1], inn[k][j+1], inn[k][j]))
    return at


def cap_point(tint, brim=None, tip=V((0, 4.5, 36.5)), top=33.8, fold=1., low=28.6, group='Hat'):
    """soft pointed cap that flops over; low = height of its edge"""
    sculpt.group = group
    y, w, h = pk.ring(low)
    line(tint, [(0, y, low-.1, 0), (0, y, low, w+.80, h+.95), (0, y+.15, low+1.4, w+.85, h+1.05), (0, y+.4, (low+top)/2+.6, w*.98, h*1.02), (0, y+1.2, top, w*.58, h*.58), (0, (y+tip.y)/2+1.2, (top+tip.z)/2+.5, w*.34, w*.34), (tip.x, tip.y, tip.z, .55, .55), (tip.x, tip.y+.6, tip.z-.5, 0)], X, 30, 4)
    if brim: line(brim, [((w+.85)*sin(t), y-(h+1.0)*cos(t), low+.25, .55, .30) for t in (tau*i/36 for i in range(37))], Z, 10, 1)


def shield(tint, trim, boss, r=4.2, tall=1.25, at=None, out_=V((1, -.25, .05)), group='Metal_Shield', ring_=None):
    """round or oval shield on the outside of the left forearm"""
    sculpt.group = group
    _, el, wr = ARMS[1]; c = at or el.lerp(wr, .72)+V((1.9, -.4, .4)); d = V(out_).normalized(); u = (Z-d*Z.dot(d)).normalized(); v = d.cross(u)
    def disc(col, prof, k=30):
        rows = []
        for q, rr in prof:
            rows.append([sculpt.vertex(c+d*q+(v*cos(t)+u*sin(t)*tall)*rr, col, .92+.08*sin(t)) for t in (tau*j/k for j in range(k))] if rr else [sculpt.vertex(c+d*q, col)])
        sculpt.mesh.surface(rows)
    disc(tint, [(-.25, 0), (-.25, r*.7), (-.1, r*.98), (.12, r*.98), (.55, r*.72), (.95, r*.38), (1.1, 0)])
    line(trim, [(*(c+d*.05+(v*cos(t)+u*sin(t)*tall)*r), .34, .30) for t in (tau*j/36 for j in range(37))], d, 9, 1)
    if ring_: line(ring_, [(*(c+d*.68+(v*cos(t)+u*sin(t)*tall)*r*.62), .20, .18) for t in (tau*j/30 for j in range(31))], d, 7, 1)
    egg(boss, c+d*1.1, (r*.26, r*.26, r*.26*tall), n=16, r=10)
