"""monsters_base.py - shared by monsters.py and creatures.py: `go` (one enemy, a failure does not stop the others), `skull`, `curved` blade, `slash` = blow with a weapon, `flap` = tongues of cloth."""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1]/'lib')]
import monsterkit as mk
from monsterkit import *
from rigkit import turn3
METAL = {'Metal_': (.60, .34)}
wanted = lambda n: not pick or n in pick or n.split('_')[0] in pick



def blend(a, b, k): return ''.join('%02x' % round(int(a[i:i+2], 16)*(1-k)+int(b[i:i+2], 16)*k) for i in (0, 2, 4))


def go(name, build, *a):
    if wanted(name):
        print('=====', name, flush=True); fk.EYES.clear()
        try: build(name, *a)
        except Exception: import traceback; print('FAILED', name); traceback.print_exc(file=sys.stdout)      # the others go on


def skull(b, bl, bd, glow, o, k):
    """bony head: skull, cheek bones, dark sockets with a light in them, teeth, lower jaw"""
    P = lambda x, y, z: o+V((x, y, z))*k
    sculpt.group = 'Head'
    with Skin(.12*k, 4, 2600):
        egg(b, P(0, .2, .6), (2.6*k, 2.9*k, 2.6*k), n=26, r=16); egg(b, P(0, -1.4, -1.5), (1.65*k, 1.5*k, 1.3*k), n=18, r=12)
        for s in sides: egg(b, P(s*1.75, -1.6, -.9), (.75*k, .85*k, .45*k), n=12, r=8)
        line(b, [(*P(-2.1, -1.5, .9), 0), (*P(-1.2, -2.35, 1.0), .42*k), (*P(0, -2.5, .65), .38*k), (*P(1.2, -2.35, 1.0), .42*k), (*P(2.1, -1.5, .9), 0)], Z, 10, 3)
    for s in sides:
        egg('140f10', P(s*1.05, -2.15, .0), (.80*k, .65*k, .74*k), (0, 0, s*.25), 14, 9); egg('140f10', P(s*.24, -2.75, -.95), (.20*k, .3*k, .36*k), (0, s*.3, 0), 9, 6)
    sculpt.group = 'Glow'
    for s in sides: egg(glow, P(s*1.0, -2.65, .0), (.22*k, .16*k, .22*k), n=10, r=7)
    sculpt.group = 'Head'
    for i in range(7): egg(bl, P(-.96+.32*i, -2.72+.10*(i-3)**2*.6, -2.05), (.155*k, .15*k, .30*k), n=7, r=5)
    sculpt.group = 'Jaw'
    line(b, [(*P(-1.9, -.4, -1.5), 0), (*P(-1.85, -.8, -2.2), .36*k), (*P(-1.2, -2.2, -2.95), .38*k), (*P(0, -2.75, -3.1), .42*k), (*P(1.2, -2.2, -2.95), .38*k), (*P(1.85, -.8, -2.2), .36*k), (*P(1.9, -.4, -1.5), 0)], Z, 10, 3)
    for i in range(6): egg(bl, P(-.80+.32*i, -2.62+.10*(i-2.5)**2*.6, -2.62), (.14*k, .14*k, .24*k), n=7, r=5)


def curved(at, w, L, wd, sag, light_, dark_, q0=1.3):
    """curved single edged blade: `finish(blade=(0, 1, 0))` turns the side AGAINST the knuckles (-a) forward, so the blade leaves the hilt towards -a and straightens up again: belly and edge look away from his face (sprites 26 and 41; user twice; `belly` measures it)"""
    sculpt.group = 'Metal_Blade'; n = 14; O, I = [], []
    for i in range(n+1):
        u = i/n; a = -sag*(2*u-u*u)*.55; k = wd*(1-u**4)+.02; O.append(at(q0+L*u, a-k*.55)); I.append(at(q0+L*u*.985, a+k*.55*(1-.35*u)))
    f = sculpt.mesh.faces; mid = [a.lerp(b_, .5) for a, b_ in zip(O, I)]
    for c, A, B, ta, tb in ((light_, O, mid, 0, .20), (dark_, mid, I, .20, .14)):
        for sg in (1, -1):
            a = [sculpt.vertex(q+w*sg*ta*(1-i/n), c) for i, q in enumerate(A)]; b_ = [sculpt.vertex(q+w*sg*tb*(1-i/n), c) for i, q in enumerate(B)]
            for i in range(n): f.append((a[i], a[i+1], b_[i+1], b_[i]))


def belly(r, clip='Stand', f=0):
    """check: how far the middle of the blade lies in front of (+) or behind (-) the straight line from hilt to point, seen from the head"""
    r.show(clip, f); P = [V(p) for p in r.shape(r.weapon)]; M_ = [V(p) for p in r.shape()]; i = r.man.vertex_groups['Head'].index
    H_ = [M_[v.index] for v in r.man.data.vertices if any(g.group == i and g.weight > .9 for g in v.groups)]; head = sum(H_, V())/len(H_)
    b = r.rig.pose.bones['Hand.R']; g = b.matrix@r.rig.data.bones['Hand.R'].matrix_local.inverted()@r.rest_grip
    far = max(P, key=lambda p: (p-g).length); d = (far-g).normalized(); L = (far-g).length; mid = [p for p in P if .42 < (p-g).dot(d)/L < .58]; m = sum(mid, V())/len(mid)
    off = (m-g)-d*(m-g).dot(d); h = head-m; h -= d*h.dot(d); print('BELLY %s %s %d: %.2f away from the face' % (r.name, clip, f, -off.dot(h.normalized())), flush=True)


blade_check = belly                                      # some recipes have a colour called belly


def slash(mv, k=1., T_=(12, 22, 31, 40, 62), low=0., out=0.):
    """right hand over the shoulder, down across the front to the left; k = size against the skeleton, out = farther aside when he draws back (big helmets)"""
    r = mv.r; h = r.L/10.6
    g = lambda *q: tuple(V(q)*h); fl = r.BASE['fl']; F = (fl[0]+.3, fl[1]-3.2*k, 0, 0, 0); L_ = lambda *q: tuple(mv.l+V(q)*h)
    back = dict(g=g(-.6-out, -2.4, 8.4), d=(.25-.18*out, .80, .50), rp=(-1, .2, .1), chest=(mv.stoop-.18, 0, -.22), hip=(0, 1.0*k, -.6*k), edge=(0, -.5, 1), l=L_(-.2, -1.4, 1.2))
    return mv.keys('Attack', [(0, {}, 's'), (T_[0], back, 's'), (T_[1], dict(back, g=g(-.3-out, -2.0, 8.8), chest=(mv.stoop-.22, 0, -.28)), 's'),
                              (T_[2], dict(g=g(2.2, -9.0, -1.2+low), d=(.35, -.88, .15), rp=(-.9, .4, -.5), chest=(mv.stoop+.24, 0, .28), hip=(0, -1.7*k, -1.5*k), fl=F, edge=(.2, 0, -1), head=(-.18, 0, -.18), l=L_(.8, 3.6, 1.4)), 'i'),
                              (T_[3], dict(g=g(4.2, -7.6, -5.0+low), d=(.80, -.42, -.25), rp=(-.9, .3, -.7), chest=(mv.stoop+.28, 0, .44), hip=(0, -1.8*k, -1.8*k), fl=F, edge=(.2, .4, -1), head=(-.18, 0, -.28), l=L_(.9, 4.0, 1.6)), 'o'), (T_[4], {}, 's')])


def thrust(mv, k=1., up=.43):
    """the thrust of the original (EnemyAI_Skeleton1 $1A937A state $22, EnemyAI_Unicorn1 $1A8B40 state $23): out of nowhere, arm and sabre in one line, the other side far behind (user 2026-12-26: 'ihren ploetzlichen Ausfallschritt').
    The hand stays in line with the forearm (user: 'sieht nicht richtig aus von Handgelenk zu Schwertposition')"""
    r = mv.r; h = r.L/10.6; g = lambda *q: tuple(V(q)*h); L_ = lambda *q: tuple(mv.l+V(q)*h); fl, fr = r.BASE['fl'], r.BASE['fr']
    out = dict(g=g(.6, -9.9, -1.9), d=(.05, -.90, up), rp=(-.8, .3, -.6), chest=(mv.stoop+.20, 0, .46), hip=(0, -2.6*k, -3.3*k), fl=(fl[0]+.3, fl[1]-6.6*k, 0, 0, 0), fr=(fr[0]-.2, fr[1]+3.4*k, 0, -.2, 0), edge=(.1, .5, -1), head=(-.34, 0, -.36), l=L_(1.6, 4.6, 1.4))
    return mv.keys('Lunge', [(0, {}, 's'), (7, dict(g=g(-1.6, -3.6, -6.4), d=(.05, -.80, .60), chest=(mv.stoop-.12, 0, -.34), hip=(0, 1.3*k, -1.5*k), edge=(.1, .2, -1), head=(-.04, 0, .24), l=L_(-.6, -1.2, 1.6)), 's'), (13, out, 'i'), (30, dict(out, hip=(0, -2.9*k, -3.5*k)), 's'), (48, {}, 's')])


def wrist(r, clip, frames):
    """prints how far hand and blade stand off the forearm"""
    for f in frames:
        r.show(clip, f+1); bpy.context.view_layer.update(); q = {n: r.rig.pose.bones[n].matrix@r.rig.data.bones[n].matrix_local.inverted() for n in ('Fore.R', 'Hand.R', 'Weapon')}
        S, E, W = r.arm['.R']; a = (q['Fore.R'].to_3x3()@(W-E)).normalized(); h = (q['Hand.R'].to_3x3()@info['hands']['.R'][0]).normalized(); b = (q['Weapon'].to_3x3()@r.hands['.R'][1]).normalized()
        print('WRIST', r.name, clip, f, 'hand off the forearm %.0f, blade off the forearm %.0f' % (degrees(a.angle(h)), degrees(a.angle(b))), flush=True)


def flap(r, m, z, yf, yb):
    """tongues of cloth: hang down, give way to the thigh and knee that comes forward (back)"""
    h = m['Hips']; inv = h.inverted(); f, b = 0., 0.
    for n in SIDES:
        H, K, A = r.legs[n]
        for q, rad in ((H.lerp(K, .6), 1.6), (K, 1.6)):
            p = inv@(m['Thigh'+n]@q); L = max(1.5, z-p.z); from math import atan2
            f = max(f, atan2(-(p.y-rad)+yf, L)); b = max(b, atan2(p.y+rad-yb, L))
        p = inv@(m['Shin'+n]@K.lerp(A, .5)); L = max(1.5, z-p.z); from math import atan2
        b = max(b, atan2(p.y+1.4-yb, L))
    m['FlapF'] = h@pivot(V((0, yf, z)), rx(-min(1.4, f))); m['FlapB'] = h@pivot(V((0, yb, z)), rx(min(1.2, b)))
