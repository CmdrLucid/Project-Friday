"""Mir, the wizard (entity type 124, sprite graphic $05): shapes, rig and clips.  Blender 5.2, factory startup.
FORM after the drawing in the game's manual (page 11, the user gave it on 2026-12-24; local only: ~/Project-Friday-Test/figuren_vorlagen/mir_handbuch.jpg), COLOURS after the sprite: a crumpled hat like a stovepipe that is bent over to
his right at the top, band with a light stone, a very wide brim with two drawn out points; under it a pale, calm old face, no beard, only the eyes (pink) in the shadow of the brim; dark hood cloth crossed on the breast, a pale knotted scarf, a chain of
bone beads; a ragged pelt over shoulders and arms; long open coat with pale lining, pale front panel with a spiral; wide sleeves, his right hand behind his back, the knotted staff in his left; wrapped feet.  HE FLOATS over his shadow.
Heights here: 40 = tip of the hat, 0 = lowest sole; FLOAT is added at the end.
Clips, 60 fps: Stand (240: floats up and down, blinks), Walk (48: glides, cloth and feet trail behind), Cast (60: the right hand comes from behind his back and is raised, open, 20 .. 40).  -- --preview = pictures.
Writes game/near/castle_folk/Mir.glb."""
import os
import random
import sys
from math import sin, cos, pi, tau, radians, exp, atan2
from pathlib import Path
import bpy
from mathutils import Vector as V, Matrix as M
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1]/'lib')]
import pockets as pk
import peoplekit as pe
import old_man as om
import figurekit as fk
from figurekit import sculpt, body, line, egg, patch, turned, X, Y, Z
from figure_height import NIGEL_HEIGHT
from joints import check_arm
from rigkit import Rig, thin, along, step, pivot, play, T, rx, ry, rz, SIDES
sides = (-1, 1)
HEIGHT, FLOAT = NIGEL_HEIGHT*1.13, 1.7                    # sprite: 45 pixels to the tip of the hat, Nigel 41
teal, teal_l, teal_d, night = '4f7a7a', '74a09c', '2a4a4a', '15191b'
pelt, pelt_l, pelt_d = 'e6a45e', 'ffd19a', '9a5e28'
pale, pale_d, grey = 'd9d7d0', 'a5a4a0', '6f7072'
wood, wood_l, wood_d = 'a8672c', 'e0a45c', '5a3012'
bone, skin = 'e4dcc6', 'e2bf9e'
dusk = ('9c8270', '5e4e49', '2d2628')                      # skin in the shadow of the brim


def grid(c, rows, gain=None, close=True, flip=False):
    """surface through rows of points; close = every row is a ring"""
    q = [[sculpt.vertex(p, c, gain(i, j) if gain else 1) for j, p in enumerate(r)] for i, r in enumerate(rows)]
    for a, b in zip(q, q[1:]):
        n = len(a)
        for j in range(n if close else n-1):
            f = (a[j], a[(j+1) % n], b[(j+1) % n], b[j]); sculpt.mesh.faces.append(f[::-1] if flip else f)


# ---- hat -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def hat():
    sculpt.group = 'Hat'
    def brim(a, r, top):                                  # r 0 .. 1 from the crown to the rim; two points at the sides, falls in front and behind
        s_, c_ = sin(a), cos(a); out = 2.35+(6.0-2.35)*r; pt = abs(s_)**6
        x = s_*(out+2.7*pt*r**2); y = -.2-c_*(out*.86); z = 33.9-1.55*r**1.1-1.35*r**2*max(0, c_)**1.5-.95*r**2*max(0, -c_)-.35*r*s_+r**2*(.38*sin(3*a+.6)+.22*sin(5*a+2))+1.0*pt*r**2*(.75 if s_ > 0 else .05)
        return V((x, y, z+(.16 if top else -.16)*(1-.65*r)))
    n = 72; R = [0, .12, .3, .5, .7, .86, .96, 1.]
    g = lambda i, j: .86+.12*sin(7*tau*j/n+R[i]*4)*R[i]**.5+.05*sin(13*tau*j/n)
    grid(teal, [[brim(tau*j/n, r, True) for j in range(n)] for r in R], g)
    grid(teal_d, [[brim(tau*j/n, r, False) for j in range(n)] for r in R], lambda i, j: .55, flip=True)
    e = [(brim(tau*j/n, 1, True)+brim(tau*j/n, 1, False))/2 for j in range(n+1)]; line(teal_l, [(*p, .13, .12) for p in e], Z, 7, 1)
    # crown: a pipe with soft dents that leans a little and falls over at the top; the tip is blunt
    way = [((0, -.1, 33.6), 2.45), ((.02, -.1, 34.4), 2.30), ((.10, -.05, 35.4), 2.02), ((-.05, .05, 36.4), 1.84), ((.05, .1, 37.4), 1.74), ((.10, .1, 38.3), 1.70), ((-.12, .05, 39.05), 1.52), ((-.75, -.05, 39.4), 1.28), ((-1.55, -.15, 39.25), 1.08), ((-2.35, -.22, 38.75), .95), ((-3.05, -.28, 38.3), .84), ((-3.6, -.30, 38.05), .66), ((-3.92, -.30, 37.95), .34)]
    pts = [V(p) for p, _ in way]; N = 6*(len(way)-1); rows, gains = [], []
    def at(q):
        i = min(int(q), len(pts)-2); u = q-i; a, b, c, d = pts[max(0, i-1)], pts[i], pts[i+1], pts[min(len(pts)-1, i+2)]
        return .5*(2*b+u*(c-a+u*(2*a-5*b+4*c-d+u*(3*(b-c)+d-a)))), way[i][1]+(way[i+1][1]-way[i][1])*u
    for i in range(N+1):
        q = i/6; p, r = at(q); t = (at(min(len(pts)-1.001, q+.1))[0]-at(max(0, q-.1))[0]).normalized(); e1 = (Y-t*t.y).normalized(); e2 = t.cross(e1); z = p.z
        crease = .22*exp(-((q-3.1)/.35)**2)+.20*exp(-((q-4.9)/.35)**2)+.26*exp(-((q-6.6)/.35)**2)+.16*exp(-((q-8.6)/.35)**2)
        rows.append([p+(e1*cos(a)+e2*sin(a))*(r*(1-crease*(.55+.45*sin(a+q*1.9)))*(1+.035*sin(3*a+q*2.2))) for a in (tau*j/34 for j in range(34))]); gains.append(1-.42*crease/.26)
    grid(teal, rows, lambda i, j: gains[i]*(.93+.07*sin(3*tau*j/34+i*.4))); q0 = [sculpt.vertex(p, teal, .8) for p in rows[-1]]; c = sculpt.vertex(V((-4.10, -.30, 37.9)), teal, .9)
    for j in range(34): sculpt.mesh.faces.append((q0[j], q0[(j+1) % 34], c))
    turned(wood_d, (0, -.1, 33.95), Z, [(0, 2.2), (0, 2.56), (.12, 2.64), (1.0, 2.44), (1.10, 2.34), (1.1, 2.0)], 40); turned(wood, (0, -.1, 34.12), Z, [(0, 2.3), (0, 2.66), (.62, 2.54), (.64, 2.2)], 40)
    egg(wood_l, (.12, -2.72, 34.42), (.74, .24, .50), n=18, r=10); egg('fff3d8', (.12, -2.90, 34.46), (.50, .20, .32), n=16, r=9)


# ---- head: a calm old face, only the eyes lie in the shadow of the brim (user 2026-12-24: 'nur seine Augenpartie im Schatten', 'neutraler Gesichtsausdruck', no grin: 'eigentlich ist er ja nicht evil') -------------------
FACE = .66                                                # the kit's head (chin 20.9, eyes 25.5) in Mir's heights
place = lambda p: V((p.x*FACE, p.y*FACE+.15, 27.75+(p.z-20.9)*FACE))
def head():
    first = len(sculpt.mesh.coords)
    pe.people(skin=skin, warm='d09c7c', shade='a47c62', deep='7c5844', lean=.45)
    pe.head(dict(iris=('5a2348', 'd85aa8', '1c1018'), tilt=.04, low=.44, high=.50, white='c9bcc4', lash='191416', lid=.30, look=0.), dict(tint='8d8684', z=27.0, r=.26, inner=.02, outer=-.10, arch=.16), 'man', 'calm', None, None, neck=2.3, folds=.12, side=.0)
    me = sculpt.mesh; tree = pe.clay.tree
    for q in range(first, len(me.coords)):                # what belongs to the eyes and is skin lies in the shadow
        if me.weights[q] in ('Lids', 'Face') and me.coords[q][2] > 24.6 and me.colors[q][0] == me.rgb(skin): me.colors[q] = (me.rgb(dusk[2]), me.colors[q][1])
    sculpt.group = 'Face'
    def on(t, z, d):
        a = V((sin(t), -cos(t), 0)); h = tree.ray_cast(V((0, -.4, z))+a*14, -a); return (h[0] if h[0] else V((4.2*sin(t), -.4-4.2*cos(t), z)))+a*d
    edge = lambda t: 24.62-.75*(1-cos(t))+.10*sin(5*t)    # shadow line of the brim: across the bridge of the nose, lower at the temples; its rim is soft: three steps
    sculpt.group = 'Shade'; T_ = [1.75*q*abs(q)**.9 for q in (j/64-1 for j in range(129))]      # dense over the nose
    for k, c in enumerate(dusk):                          # the two lighter steps are narrow bands, the last one goes up under the hat
        lo = lambda t: edge(t)+.22*k; hi = lambda t: 29.6 if k == 2 else lo(t)+.5; m = 14 if k == 2 else 2
        patch(c, [[on(t, lo(t)+(hi(t)-lo(t))*i/m, .035+.018*k+.10*exp(-(t/.19)**2)) for t in T_] for i in range(m+1)])
    for q in range(first, len(me.coords)):
        c = me.coords[q]
        if me.weights[q] == 'Head' and c[2] > edge(atan2(c[0], -c[1]-.4))+1.5: me.colors[q] = (me.rgb(dusk[2]), me.colors[q][1])      # dark under the shade too: nothing pale peeps through beside the nose
        p = place(V(c)); f = 1-.42*step(31.4, 33.4, p.z); me.coords[q] = V((p.x*f, (p.y+.1)*f-.1, min(p.z, 33.2)))                     # the skull stays inside the hat


# ---- trunk ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------
TRUNK = [(4.9, 6.25, 5.2), (8, 5.75, 4.75), (12, 5.15, 4.2), (16, 4.65, 3.75), (19, 4.45, 3.5), (22, 4.65, 3.45), (24.4, 4.85, 3.4), (26.2, 4.3, 3.15), (27.6, 3.1, 2.75), (28.6, 2.3, 2.4)]      # z, half width, half depth
def size(z):
    if z <= TRUNK[0][0]: return TRUNK[0][1:]
    for a, b in zip(TRUNK, TRUNK[1:]):
        if z <= b[0]: k = (z-a[0])/(b[0]-a[0]); return a[1]+(b[1]-a[1])*k, a[2]+(b[2]-a[2])*k
    return TRUNK[-1][1:]
def around(t, z, d=0.): w, h = size(z); return V(((w+d)*sin(t), .3-(h+d)*cos(t), z))


def cloth(c, at, n, m, thick=.16, gain=lambda u, v: 1, dim=.7, back=None):
    """a piece of cloth with both sides (back = colour of the lining) and closed edges: at(u, v, d), u and v 0 .. 1"""
    fr = [[at(j/n, i/m, 0) for j in range(n+1)] for i in range(m+1)]; bk = [[at(j/n, i/m, -thick) for j in range(n+1)] for i in range(m+1)]; b_ = back or c
    patch(c, fr, lambda a, b: gain(b, a)); patch(b_, [r[::-1] for r in bk], lambda a, b: dim)
    for e, f in ((fr[0], bk[0]), (fr[-1], bk[-1]), ([r[0] for r in fr], [r[0] for r in bk]), ([r[-1] for r in fr], [r[-1] for r in bk])): patch(b_, [e, f])


OPEN = .40                                                # half opening of the coat
def robe():
    sculpt.group = 'Under'                                # grey gown under the coat
    zs = [5.9+(27.2-5.9)*i/22 for i in range(23)]
    grid(grey, [[around(tau*j/60, z, -.42-.75*(1-(z-5.9)/22)*step(.2, .7, 1-cos(tau*j/60))) for j in range(60)] for z in zs if z < 23.8][::-1], lambda i, j: .72+.10*sin(9*tau*j/60), flip=True)
    grid(teal_d, [[around(tau*j/60, z, -.30) for j in range(60)] for z in (28.3, 27, 25.6, 24.2, 22.6)], lambda i, j: .62, flip=True)
    c = sculpt.vertex(V((0, .3, 7.4)), night, .4); r = [sculpt.vertex(around(tau*j/60, 5.9, -.42-.75*step(.2, .7, 1-cos(tau*j/60))), grey, .45) for j in range(60)]
    for j in range(60): sculpt.mesh.faces.append((r[(j+1) % 60], r[j], c))
    sculpt.group = 'Robe'
    def coat(u, v, d):
        t = OPEN+(tau-2*OPEN)*u; z = 27.4+(5.3-27.4)*v; f = (.05+.34*v**1.2)*(sin(8*t+.6)+.4*sin(17*t)+.35); edge = .30*exp(-(min(u, 1-u)/.03)**2)
        rag = (.50*abs(sin(9.5*t+.4))+.32*abs(sin(17.3*t+1)))*step(.94, 1, v)
        p = around(t, z, f+edge*v+d); p.z -= rag-.12*sin(6*t)*v; return p
    cloth(teal, coat, 132, 30, .20, lambda u, v: .84+.15*sin(8*(OPEN+(tau-2*OPEN)*u)+.6)*min(1, .3+v), .75, pale_d)
    for s in sides:                                       # the pale lining is turned out along the opening
        def lap(u, v, d, s=s):
            z = 24.6+(5.5-24.6)*v; w = .10+.17*step(.05, .5, v); t = s*(OPEN-.03+w*u); f = (.05+.34*v**1.2)*(sin(8*t+.6)+.4*sin(17*t)); p = around(t, z, f+.36+.10*sin(pi*u)+.12*v+d); return p
        at = lap if s > 0 else (lambda u, v, d, lap=lap: lap(1-u, v, d)); cloth(pale, at, 6, 24, .14, lambda u, v: .92+.08*sin(v*30))
    # long pale panel in front, its lower end frayed, with the spiral of the sprite
    def panel(u, v, d):
        q = 2*u-1; z = 22.4+(4.9-22.4)*v; p = around(q*(.335-.02*v), z, .02+.10*cos(5*q)*v+.05*sin(11*q)+d); p.y -= .12*v; p.z -= .30*abs(sin(8*q+.7))*step(.95, 1, v); return p
    cloth(pale, panel, 22, 26, .14, lambda u, v: .92+.06*cos(5*(2*u-1))+.03*sin(v*37+u*9)); sculpt.group = 'Robe'
    P = lambda x, z: panel((x/(2*.33*size(z)[0])+.5), (22.4-z)/17.5, .05)
    spiral = [(.95*(1-.80*q)*cos(-pi/2+4.4*pi*q), 11.9+1.05*(1-.80*q)*sin(-pi/2+4.4*pi*q)) for q in (i/44 for i in range(45))]
    line(grey, [(*P(x, z), 0 if i in (0, 44) else .13, .06) for i, (x, z) in enumerate(spiral)], Y, 7, 1)
    for z in (14.6, 9.0, 16.2, 7.5):
        w = 1.05 if z in (14.6, 9.0) else .7; line(grey, [(*P(w*(2*i/8-1), z+.12*(1 if z > 12 else -1)*cos(pi*(2*i/8-1))), 0 if i in (0, 8) else .11, .05) for i in range(9)], Z, 6, 1)


def hood():
    """dark cloth round the neck, crossed on the breast; pale knotted scarf; chain of bone beads"""
    sculpt.group = 'Hood'
    for s, lift in ((-1, .10), (1, .34)):                 # two lapels, the left one on top
        def lap(u, v, d, s=s, lift=lift):
            a = V((s*2.75, -1.2, 30.6)).lerp(V((-s*.35, -3.35-lift, 25.2)), v); b = V((s*4.5, -1.0, 28.6)).lerp(V((s*1.35, -3.6-lift, 22.6)), v); p = a.lerp(b, u); p += V((0, -1.15*sin(pi*min(1, v*1.05))-.35*sin(pi*u), .25*sin(pi*u)))
            return p+V((0, -d-.07*sin(u*13+v*4), 0))
        at = lap if s < 0 else (lambda u, v, d, lap=lap: lap(1-u, v, d)); cloth(teal_d, at, 12, 16, .30, lambda u, v: .84+.16*sin(u*13+v*4), .7)
    n = 48; prof = [(27.2, 3.3, 2.9), (28.4, 3.45, 3.0), (29.6, 3.35, 2.9), (30.7, 3.05, 2.6), (31.0, 2.75, 2.35), (30.2, 2.55, 2.2), (28.4, 2.3, 2.1)]     # collar that stands up behind the head
    grid(teal_d, [[V((w*sin(a), .45-h*cos(a)*(1 if cos(a) < 0 else .82), z-(1.55*max(0, cos(a))**1.3))) for a in (tau*j/n for j in range(n))] for z, w, h in prof], lambda i, j: .80+.12*sin(7*tau*j/n+i))
    sculpt.group = 'Scarf'
    k = V((.05, -4.55, 26.7))                              # a cloth gathered in a flat knot under the chin; its folds run apart and end in uneven points
    def fall(u, v, d, w0=.42, w1=1.85, L=5.0, y=0., n=4.5, ph=.4, dx=0.):
        q = 2*u-1; b = v**.75; f = (.10+.34*b)*sin(n*pi*u+ph); z = k.z-.25-L*v*(1-.20*q*q)-.45*abs(sin(2.6*pi*u+.5+ph))*step(.75, 1, v)
        return V((k.x+q*(w0+(w1-w0)*b)+dx*v+.12*sin(v*5+ph), k.y-.10-y-.62*sin(pi*min(1, .15+v*.80))-f-d+.55*q*q*b, z))
    fold_ = lambda n, ph: (lambda u, v: .80+.20*sin(n*pi*u+ph))
    cloth(pale, lambda u, v, d: fall(u, v, d), 40, 16, .16, fold_(4.5, .4), .7); cloth(pale, lambda u, v, d: fall(u, v, d, .34, 1.15, 3.3, .36, 3.4, 1.9, -.35), 30, 12, .16, fold_(3.4, 1.9), .7)
    line(pale, [(*(k+V((-.95, .15, .12))), 0), (*(k+V((-.60, -.12, .10))), .40, .30), (*(k+V((0, -.32, -.02))), .50, .36), (*(k+V((.60, -.12, .04))), .40, .30), (*(k+V((.95, .15, .10))), 0)], Z, 12, 3)
    line(pale_d, [(*(k+V((-.25, -.60, .30))), 0), (*(k+V((-.05, -.70, 0))), .06), (*(k+V((.15, -.60, -.35))), 0)], Y, 6, 3)
    sculpt.group = 'Beads'
    n = 25
    for i in range(n):
        q = i/(n-1); a = pi*(1.02-1.04*q); x = 3.35*cos(a)*(1 if True else 1); z = 27.6-6.5*max(0, sin(a))**.80; y = around(atan2(x, 3.6), max(z, 21), .95).y-.55*sin(a); r = .40+.10*sin(a)+(.10 if i % 3 == 1 else 0)
        egg(bone if i % 3 else wood_l, (x, y, z), (r, r*.86, r*.94), (0, a, 0), 11, 8)


def pelt_():
    """ragged pelt over shoulders and upper arms: one hide with long torn tongues, thin strands on it"""
    sculpt.group = 'Cape'; n, m = 168, 16; rnd = random.Random(5); tips = []
    while sum(w for w, _ in tips) < n: tips.append((rnd.choice((4, 5, 6, 7, 8)), rnd.uniform(.7, 2.5)))
    tooth = []
    for w, L in tips: tooth += [L*(1-abs(2*(i+.5)/w-1))**1.15 for i in range(w)]
    open_ = .52; hem = lambda t: 21.2+1.5*abs(sin(t))**2.0-.4*max(0, -cos(t))        # lower in front and behind, higher over the arms
    def at(u, v, d):
        t = open_*(1-.62*(1-v))+(tau-2*open_*(1-.62*(1-v)))*u; top = 29.2-3.4*max(0, cos(t))**1.6; z = top+(hem(t)-top)*v; j = min(n-1, int(u*n)); z -= tooth[j]*step(.78, 1, v)
        sh = 1.95*abs(sin(t))**1.4*sin(pi*min(1, .12+.80*v))**1.0; f = (.05+.20*v)*(sin(11*t)+.5*sin(23*t+1)); w, h = size(max(z, 24.2)); k = min(1, v*2.6); w0 = 2.9+1.3*max(0, cos(t)); w = w0+(max(w, w0)-w0)*k; h = 2.7+(h-2.7)*k
        return V(((w+.62+sh+.75*v*abs(sin(t))+f+d)*sin(t), .35-(h+.62+.35*v+f+d)*cos(t), z))
    cloth(pelt, at, n, m, .30, lambda u, v: .82+.16*sin(11*(open_+(tau-2*open_)*u))*(.3+.7*v)+.04*sin(u*400), .62, pelt_d)
    for i in range(150):                                  # single strands lie along it, the lowest hang over the hem
        u, v0 = rnd.random(), rnd.uniform(.12, .74); L = rnd.uniform(.20, .34); w = rnd.uniform(.16, .30); du = rnd.uniform(-.006, .006)
        q = [at(min(.999, max(.001, u+du*k/4)), min(1, v0+L*k/4), .05+.10*sin(pi*k/4)) for k in range(5)]; t = open_+(tau-2*open_)*u
        line(rnd.choice((pelt, pelt, pelt_l, 'd08f48')), [(*p, 0 if k in (0, 4) else w*(1-.18*k), 0 if k in (0, 4) else .09) for k, p in enumerate(q)], V((cos(t), sin(t), 0)), 7, 2)


# ---- arms: the right one is built hanging, the clips lay it behind his back -----------------------------------------------------------------------------------------------------------
HANDS = {}
ARMS = {1: (V((4.35, .35, 25.9)), V((7.55, .75, 21.5)), V((8.05, -3.15, 20.9))), -1: (V((-4.35, .35, 25.9)), V((-6.15, .95, 20.9)), V((-6.75, -1.05, 16.4)))}
STAFF = V((.105, .02, 1.)).normalized()                   # leans outwards at the top


def sleeve(s, sh, el, wr, r0, r1, drop):
    """wide sleeve: narrow at the shoulder, its mouth hangs open below the wrist, pale lining turned over at the edge, dark inside"""
    sculpt.group = 'Sleeve%d' % s; u, f = (el-sh).normalized(), (wr-el).normalized(); n = 40; way = []
    for q in (0, .22, .5, .8): way.append((sh.lerp(el, q), u, r0*(.95+.10*sin(pi*q)), 0))
    way.append((el+(u+f).normalized()*.0+(u-f).normalized()*.25, (u+f).normalized(), r0*1.10, .05))
    for q in (.25, .5, .75, 1.0): way.append((el.lerp(wr, q), f, r0+(r1-r0)*q**1.2, q*q))
    rows = []
    for i, (p, d, r, k) in enumerate(way):
        dn = V((0, 0, -1)); dn = (dn-d*dn.dot(d)); dn = dn.normalized() if dn.length > .3 else (V((0, 1, 0))-d*d.y).normalized(); sd = d.cross(dn)
        rows.append([p+(dn*cos(a)*(1+(drop/max(r, .1))*k*max(0, cos(a))**1.5)+sd*sin(a)*(1-.18*k))*r+d*(-.9*k*max(0, cos(a)))+(dn*cos(a)+sd*sin(a))*.10*sin(5*a+i) for a in (tau*j/n for j in range(n))])
    grid(teal, rows, lambda i, j: .86+.12*sin(5*tau*j/n+i)); mid = sum(rows[-1], V())/n
    out_ = [p+(p-mid).normalized()*.10+f*.12 for p in rows[-1]]; ins = [p+(mid-p)*.12+f*.10 for p in rows[-1]]; deep = [p+(mid-p)*.30-f*1.4 for p in rows[-1]]; end = wr-f*2.0
    back = [p+(p-mid).normalized()*.10-f*.55 for p in rows[-1]]
    grid(pale, [back, out_, ins], lambda i, j: .95-.10*(i == 2)); grid(pale_d, [ins, deep], lambda i, j: .85-.45*i); c = sculpt.vertex(end, night, .5); q = [sculpt.vertex(p, night, .6) for p in deep]
    for j in range(n): sculpt.mesh.faces.append((q[j], q[(j+1) % n], c))
    grid(teal, [rows[0], [sh+(p-sh)*.4 for p in rows[0]]], None, flip=True)


def arms():
    tint, nail = skin, 'efe4d6'                           # pale hands
    # left: a fist round the staff
    sh, el, wr = ARMS[1]; f = (wr-el).normalized(); along_ = (STAFF-f*STAFF.dot(f)).normalized()
    g = fk.fist(1, [sh, el, wr], along_, V((1, 0, 0)), .50, 'Hand.L', .74, tint, nail); HANDS[1] = (f, along_)
    sculpt.group = 'Hand.L'; line(tint, [(*(wr-f*2.4), 0), (*(wr-f*2.2), .72), (*(wr-f*.8), .62), (*(wr+f*.1), .60), (*(wr+f*.4), 0)], along_, 16, 3)
    staff(g); sleeve(1, sh, el, wr-f*.15, 1.62, 2.15, 4.4)
    # right: an open hand with long fingers
    sh, el, wr = ARMS[-1]; u, f = (el-sh).normalized(), (wr-el).normalized(); kn = (f+V((.06, 0, 0))).normalized(); th = V((.25, -1, .1)); th = (th-kn*th.dot(kn)).normalized(); HANDS[-1] = (kn, th); pa = kn.cross(th); pa = pa if pa.x > 0 else -pa
    check_arm('mir -1', -1, sh, el, wr, kn, th, (0, -1, 0)); sculpt.group = 'Hand-1'; first, start = len(sculpt.mesh.coords), len(sculpt.mesh.faces)
    line(tint, [(*(wr-f*2.4), 0), (*(wr-f*2.2), .72), (*(wr-f*.6), .60), (*wr, .60, .50), (*(wr+kn*.8), .92, .50), (*(wr+kn*1.7), 1.06, .48), (*(wr+kn*2.3), .98, .42), (*(wr+kn*2.6), 0)], th, 18, 4)
    b = wr+kn*.8+th*.6; line(tint, [(*(wr+kn*.3+th*.2), 0), (*b, .42), (*(b+kn*.6+th*.75+pa*.1), .36), (*(b+kn*1.2+th*1.2+pa*.25), .30), (*(b+kn*1.8+th*1.4+pa*.45), .20), (*(b+kn*2.1+th*1.42+pa*.55), 0)], pa, 12, 3)
    om.fuse(first, start, cell=.09, rounds=4, triangles=1500)
    for j, L in enumerate((2.1, 2.5, 2.35, 1.8)):
        o = wr+kn*2.1+th*(.76-.50*j); d = (kn+th*(.26-.17*j)).normalized(); line(tint, [(*(o-kn*.5), 0), (*(o+d*.05), .31), (*(o+d*L*.45+pa*.05), .29), (*(o+d*L*.8+pa*.30), .23), (*(o+d*L+pa*.55), .13), (*(o+d*(L+.15)+pa*.62), 0)], th, 10, 3)
    sleeve(-1, sh, el, wr-f*.3, 1.62, 2.05, 1.0)


def staff(g):
    """a root: thin shaft with knots, at the top it swells and rolls in to a heavy knob"""
    sculpt.group = 'Staff'; d = STAFF; rnd = random.Random(3); lo, hi = g.z-1.0, 28.2; e = X-d*d.x; P = lambda z, a=0., b=0.: g+d*((z-g.z)/d.z)+V((a, b, 0))
    pts = [(*P(1.0), 0)]+[(*P(1.0+(hi-1.0)*i/16, .16*sin(i*1.9), .12*sin(i*2.6+1)), (.36+.018*i)*(1+.16*sin(i*2.3))) for i in range(1, 17)]
    top = P(hi); pts += [(*(top+V((.05, 0, 1.0))), .88, .84), (*(top+V((.0, -.05, 2.2))), 1.10, 1.02), (*(top+V((.30, -.05, 3.4))), 1.20, 1.10), (*(top+V((1.20, -.05, 4.35))), 1.28, 1.16), (*(top+V((2.35, -.05, 4.05))), 1.24, 1.14), (*(top+V((2.85, -.10, 2.9))), 1.12, 1.05), (*(top+V((2.30, -.15, 1.95))), .95, .92), (*(top+V((1.45, -.15, 2.1))), .62, .66), (*(top+V((1.1, -.15, 2.5))), 0)]
    line(wood, pts, Y, 18, 4)
    for q in ((4.2, .3), (9.6, 2.2), (15.1, 4.0), (18.4, 5.4)): p = P(q[0], .30*cos(q[1]), .30*sin(q[1])); egg(wood, p, (.42, .42, .55), (rnd.random(), .3, 0), 11, 8); egg(wood_d, p+V((.30*cos(q[1]), .30*sin(q[1])-.05, 0)), (.16, .16, .20), n=9, r=6)
    for a, b in (((-.62, -.75, .8), (-.55, -.82, 3.0)), ((-.05, -1.0, .6), (.10, -1.08, 3.4)), ((.55, -.70, .2), (.62, -.80, 1.9))):        # grain
        a, b = top+V(a), top+V(b); line(wood_d, [(*a, 0), (*a.lerp(b, .35), .07), (*a.lerp(b, .7), .07), (*b, 0)], Y, 6, 3)
    line(wood_l, [(*(top+V((-.35, -.98, 1.6))), 0), (*(top+V((-.15, -1.12, 2.9))), .16, .07), (*(top+V((.65, -1.16, 4.2))), .20, .07), (*(top+V((1.7, -1.16, 4.5))), 0)], Y, 7, 3); egg(wood_l, top+V((2.35, -1.10, 3.35)), (.42, .14, .50), (0, .4, 0), 12, 8)


FOOT = {s: V((2.55*s, .3, 3.2)) for s in sides}
def feet():
    for s in sides:                                       # wrapped feet that hang down, toes forwards and a little out
        sculpt.group = 'Boot%d' % s; a = FOOT[s]; o = lambda x, y, z: (a.x+s*x, a.y+y, z)
        line(night, [(*o(-.3, .2, 8.4), 0), (*o(-.3, .2, 8.2), 1.05, 1.1), (*o(-.1, .1, 5.2), 1.0, 1.05), (*o(0, 0, 3.6), 1.05, 1.1), (*o(0, 0, 3.3), 0)], X, 16, 3)
        line(pelt, [(*o(0, .1, 5.0), 0), (*o(0, .1, 4.8), 1.16, 1.22), (*o(0, .05, 3.6), 1.22, 1.32), (*o(.05, -.35, 2.45), 1.34, 1.50), (*o(.15, -1.5, 1.75), 1.52, 1.42), (*o(.28, -2.8, 1.38), 1.66, 1.38), (*o(.38, -3.8, 1.32), 1.46, 1.20), (*o(.42, -4.5, 1.36), .85, .75), (*o(.44, -4.8, 1.4), 0)], X, 22, 4)
        for p, d, r in ((o(0, .08, 4.5), (0, .05, 1), 1.24), (o(0, .02, 3.75), (.1*s, .3, 1), 1.32), (o(.03, -.15, 2.95), (-.1*s, .75, 1), 1.46), (o(.1, -1.0, 2.05), (.1*s, 1, .55), 1.60), (o(.2, -2.0, 1.62), (-.12*s, 1, .2), 1.60)): fk.ring(wood, p, V(d), r, .26, .13, 26, 7)      # straps
        line(wood_d, [(*o(0, 1.2, .55), 0), (*o(.0, .9, .40), .95, .26), (*o(.15, -1.6, .22), 1.36, .24), (*o(.32, -3.4, .22), 1.44, .24), (*o(.42, -4.6, .42), .7, .2), (*o(.44, -4.9, .55), 0)], X, 14, 3)


def build():
    sculpt.start(); hat(); head(); robe(); hood(); arms(); pelt_(); feet(); co = sculpt.mesh.coords
    for i in range(len(co)): co[i] = V(co[i])+V((0, 0, FLOAT))


# ---- rig -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
TAIL = [V((0, .4, z+FLOAT)) for z in (19.5, 12.0, 5.0)]
def rig(ob, k):
    up = V((0, 0, FLOAT)); arm = {n: [(q+up)*k for q in ARMS[s]] for n, s in SIDES.items()}; foot = {n: (FOOT[s]+V((0, 0, 1.6))+up)*k for n, s in SIDES.items()}

    def skin_(g, p):
        z = p.z/k-FLOAT
        if g == 'Lids': return {'Lids': 1}
        if g == 'Hat': a = step(36.8, 39.0, z)*step(.5, 2.6, -p.x/k); return {'Head': 1-a, 'Tip': a}
        if g in ('Head', 'Face', 'Shade'): return {'Head': 1}
        if g == 'Neck': a = step(26.4, 28.2, z); return {'Chest': 1-a, 'Head': a}
        if g == 'Hood': a = .35*step(28.2, 30.6, z); return {'Chest': 1-a, 'Head': a}
        if g in ('Scarf', 'Beads'): return {'Chest': 1}
        if g == 'Cape': n = '.L' if p.x > 0 else '.R'; a = .72*step(3.6, 6.2, abs(p.x)/k)*(1-step(25.6, 28.2, z)); return {'Chest': 1-a, 'Upper'+n: a}
        if g in ('Robe', 'Under'): c = step(17.5, 22, z); a = (1-step(14, 20, z)); b = 1-step(6.5, 13.5, z); return {'Chest': c, 'Hips': (1-c)*(1-a), 'Tail1': (1-c)*a*(1-b), 'Tail2': (1-c)*a*b}
        n = '.R' if g.endswith('-1') else '.L'
        if g.startswith('Boot'): a = 1-step(5.5, 8.2, z); return {'Tail2': 1-a, 'Foot'+n: a}
        if g == 'Staff': return {'Hand.L': 1}
        S, E, W = arm[n]
        if g.startswith('Hand'): h = step(.80, 1.02, along(p, E, W)); return {'Fore'+n: 1-h, 'Hand'+n: h}
        sh = step(-.15, .25, along(p, S, E)); fore = step(-.20, .30, along(p, E, W)) if along(p, S, E) > .55 else 0; return {'Chest': 1-sh, 'Upper'+n: sh*(1-fore), 'Fore'+n: sh*fore}
    neck = (V((0, .1, 28.4))+up)*k; K = lambda q: q*k
    ex = [('Lids', neck+V((0, -3, 2))*k, neck+V((0, -4, 2))*k, 'Head'), ('Tip', (V((-.2, 0, 39.0))+up)*k, (V((-3.9, -.3, 38.0))+up)*k, 'Head'), ('Tail1', K(TAIL[0]), K(TAIL[1]), 'Hips'), ('Tail2', K(TAIL[1]), K(TAIL[2]), 'Tail1')]
    ex += [('Foot'+n, foot[n], foot[n]+V((0, -3, -3))*k, 'Tail2') for n in SIDES]
    r = Rig('Mir', ob, dict(legs={}, arm=arm, hands={n: HANDS[s] for n, s in SIDES.items()}), (V((0, .3, 18.5))+up)*k, (V((0, .3, 20.5))+up)*k, neck, skin_, ex, None, 'Boot%d'); r.k = k; r.foot = foot; r.tip = ex[1][1]
    return r


BACK_HAND = V((-1.2, 5.05, 19.3)); BACK_POLE = V((-1, .42, .12))
def clips(r):
    k = r.k; up = V((0, 0, FLOAT)); S0 = r.arm['.R'][0]; blinks = (70, 172, 185); blink = lambda f: max(max(0, min(1, (f-b+4)/3)) if f < b else 1-step(b+1, b+7, f) for b in blinks)

    def pose(hip=(0, 0, 0), hipr=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), tail=(0, 0), side=0., feet=(0, 0), tip=0., lid=0., la=(0, 0, 0), back=1., wrist=None, pole=(-1, .5, -.2), turn=(0, 0, 0)):
        m = {b: M.Identity(4) for b in r.bones}; q3 = lambda q: rz(q[2])@rx(q[0])@ry(q[1]); r.trunk(m, T(V(hip)*k)@pivot(r.waist, q3(hipr)), q3(chest), q3(head)); C = m['Chest']; H = m['Head']
        m['Lids'] = H@T(-pk.LID_OPEN*FACE*k*lid); m['Tip'] = H@pivot(r.tip, ry(tip)); m['Tail1'] = m['Hips']@pivot(TAIL[0]*k, rx(tail[0])@ry(side)); m['Tail2'] = m['Tail1']@pivot(TAIL[1]*k, rx(tail[1])@ry(side*1.2))
        for i, n in enumerate(SIDES): m['Foot'+n] = m['Tail2']@pivot(r.foot[n], rx(feet[i]))
        S, E, W = r.arm['.L']; m['Upper.L'] = C@pivot(S, q3(la)); m['Fore.L'] = m['Upper.L']; m['Hand.L'] = m['Upper.L']
        a = (BACK_HAND+up)*k; b = S0+V(wrist or (-2.5, -1, -9))*k; p = a.lerp(b, 1-back)+V((-4.4, -1.5, -1.6))*k*(4*back*(1-back)); po = (BACK_POLE*back+V(pole)*(1-back)).normalized()
        r.fold(m, '.R', C@p, C.to_3x3()@po)
        if any(turn): W_ = m['Hand.R']@r.arm['.R'][2]; m['Hand.R'] = T(W_)@q3(turn)@T(-W_)@m['Hand.R']
        return m

    def stand(f):
        t = (f % 240)/240; a = tau*t; return pose(hip=(.10*sin(a), 0, .34*sin(2*a)), hipr=(.012*sin(2*a-.6), .012*sin(a), .02*sin(a+.4)), chest=(-.02+.012*sin(2*a-.9), 0, .02*sin(a)), head=(.06+.015*sin(2*a-1.2), .02*sin(a+1), .10*sin(a-.4)), tail=(.018*sin(2*a-1.2), .035*sin(2*a-1.9)), side=.014*sin(a-.8),
                                                 feet=(.16+.09*sin(2*a-2.2), .20+.09*sin(2*a-1.6)), tip=.05*sin(2*a-1.8), lid=blink(f % 240), la=(.012*sin(2*a-1), .010*sin(2*a-1), 0))

    def walk(f):                                          # he glides: leans forward, everything loose trails behind
        a = tau*f/48; return pose(hip=(0, 0, .22*sin(a)), hipr=(.13+.012*sin(a), .025*sin(a), 0), chest=(.03, 0, .03*sin(a)), head=(-.10, 0, 0), tail=(.13+.03*sin(a-.8), .17+.05*sin(a-1.5)), side=.025*sin(a-.9), feet=(.42+.08*sin(a-1.8), .50+.08*sin(a-2.4)), tip=-.10+.05*sin(a-1.6), la=(.03+.015*sin(a-.8), 0, 0))
    HI = dict(back=0., wrist=(-5.0, -5.6, 3.2), pole=(-1, .35, -.75), turn=(-.35, 0, 0)); keys = [(0, 1.), (9, .55), (18, 0.), (42, 0.), (52, .5), (60, 1.)]

    def cast(f):
        for (f0, a0), (f1, a1) in zip(keys, keys[1:]):
            if f <= f1: t = (f-f0)/(f1-f0); b = a0+(a1-a0)*t*t*(3-2*t); break
        e = 1-b; w = V((-5.4, -2.2, -4.0)).lerp(V(HI['wrist']), step(.45, 1, e))+V((0, 0, .35*sin(f*.55)*(18 < f < 42)))
        return pose(hip=(0, 0, .5*step(6, 24, f)*(1-step(42, 60, f))), hipr=(-.03*e, 0, 0), chest=(-.05*e, 0, -.16*e), head=(-.02+.06*(1-e), 0, .16*e), tail=(.02, .04*e), feet=(.16+.10*e, .20+.10*e), back=b, wrist=tuple(w), pole=HI['pole'], turn=tuple(x*step(.5, 1, e) for x in HI['turn']), la=(-.05*e, -.04*e, 0))
    return [('Stand', 240, stand), ('Walk', 48, walk), ('Cast', 60, cast)]


SHARES = {'Hat': .5, 'Under': .5, 'Robe': .38, 'Cape': .6, 'Hood': .6, 'Beads': .6, 'Staff': .6, 'Hand.L': .5, 'Sleeve1': .7, 'Sleeve-1': .7, 'Boot1': .6, 'Boot-1': .6, 'Scarf': .7, 'Head': .45, 'Face': .6}
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build(); fk.count(); k = HEIGHT/(max(V(v).z for v in sculpt.mesh.coords)-FLOAT); ob = om.finish('Mir', k); thin(ob, SHARES)
    r = rig(ob, k); r.bake(clips(r)); r.measure(walk=None, every=6); fk.fill_palette(r.man)
    r.save(pk.base/'game/near/castle_folk/Mir.glb', pk.base/'castle_folk/moves/Mir.blend', ground_units_per_second=24.5, floats=FLOAT*k)
    if '--preview' in sys.argv:
        h = HEIGHT+FLOAT*k; c = (0, 0, h*.5); P = [('vorn', 'Stand', 0, 0, 5), ('schraeg', 'Stand', 0, -28, 8), ('spiel', 'Stand', 0, 45, 30), ('spielr', 'Stand', 0, 225, 30), ('hinten', 'Stand', 0, 180, 8), ('seite', 'Stand', 0, 90, 5), ('kopf', 'Stand', 0, 8, 2, (0, -1, h*.76), h*.50), ('nah', 'Stand', 0, 12, -4, (0, -1, h*.735), h*.20), ('stab', 'Stand', 0, 30, 5, (5, -1, h*.62), h*.50), ('gleit', 'Walk', 12, 60, 8), ('zauber', 'Cast', 30, -20, 8), ('zauberr', 'Cast', 30, 200, 12), ('halb', 'Cast', 10, -40, 10)]
        pick = os.environ.get('PICS'); P = [p for p in P if not pick or p[0] in pick.split(',')]
        r.pictures(pk.base/'castle_folk/moves/frames', [('Mir_'+p[0], *p[1:3], *p[3:5], *(p[5:] if len(p) > 5 else (c, h*1.22))) for p in P], (440, 520))
