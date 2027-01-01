"""motion.py - skeletons and clips of the two-legged figures after the drawings (user 2027-01-01: the Duke 'muss hinken mit dem Holzbein', 'bei den anderen tob dich aus').  Called by kit.done when a recipe runs with --rig.
Rig, IK and bake: lib/rigkit.py.  60 frames a second, he looks along -Y, his left = +X.  The GLB extras name speed and hit times."""
from kit import *
import rigkit as rk
from rigkit import Rig, along, play, mix, rx, ry, rz, SIDES, pivot, T
from nigelwalk import align, joint
E_ = lambda t: t*t*(3-2*t)


def place(p): return (V(p)-V((0, 0, PLACE['low'])))*PLACE['k']
def joints():
    """JT of the recipe led through the scaling of `prepare`"""
    o = {}
    for q in ('legs', 'arm'): o[q] = {n: [place(p) for p in v] for n, v in JT[q].items()}
    o['hands'] = JT['hands']; o['grip'] = place(JT['grip']) if 'grip' in JT else None; return o


def limb(p, A, B, C, b1, b2, soft=.9, top=None, at=.0):
    """upper / lower part of a limb: the skin parts at the plane that halves the joint; top = (bone, from, to) = how far the trunk takes the upper end"""
    u, f = (B-A).normalized(), (C-B).normalized(); q = step(-soft, soft, (p-B).dot((u+f).normalized())-at); w = {b1: 1-q, b2: q}
    if top: k = step(top[1], top[2], along(p, A, B)); w = {b1: w[b1]*k, b2: w[b2], top[0]: 1-(w[b1]*k+w[b2])}
    return w


def chain(p, pts, names, soft=.5):
    """hair, tail, cloak: bones one behind the other along pts"""
    best = min(range(len(names)), key=lambda i: (p-(pts[i].lerp(pts[i+1], min(1, max(0, along(p, pts[i], pts[i+1])))))).length); t = along(p, pts[best], pts[best+1]); w = {names[best]: 1.}
    if t < soft and best > 0: k = .5-.5*max(0, t)/soft; w = {names[best]: 1-k, names[best-1]: k}
    elif t > 1-soft and best < len(names)-1: k = .5*(t-1+soft)/soft; k = min(.5, k); w = {names[best]: 1-k, names[best+1]: k}
    return w


def gait(f, N, G, phase, duty, lift, x, heel=.34, toe=.55, yaw=0., out_=0., y0=0., stiff=0.):
    """ankle of a walking foot for solve(): planted it goes back with the ground (G per cycle), then swings forward"""
    u = (f/N-phase) % 1
    if u < duty: q = u/duty; return (x, y0-G*duty/2+G*u, 0, yaw, -heel*(1-step(0, .22, q))+toe*step(.66, 1, q)**1.4)
    s = (u-duty)/(1-duty); e = E_(s)*.72+s*.28; return (x+out_*sin(pi*s), y0+G*duty/2-G*duty*e, lift*sin(pi*s**.85)**1.15, yaw, toe*(1-step(0, .45, s))*(1-stiff)-heel*step(.55, 1, s))


class Body:
    """a Rig with the small helpers every figure here needs"""
    def __init__(self, name, man, obs, skin, extra=(), weapon=None, foot='Foot%d', sole=.8, warn=.12):
        j = joints(); Rig.SOLE = sole; self.r = r = Rig(name, man, j, place(JT['hips']), place(JT['waist']), place(JT['neck']), skin, [(n, place(a), place(b), p) for n, a, b, p in extra], weapon, foot, [(o, 'Head') for o in obs if o not in (man, weapon)])
        r.LIMIT_WARN = warn; self.L0 = {n: r.arm[n][2]-r.arm[n][0] for n in SIDES}; self.P0 = {n: r.arm[n][1]-(r.arm[n][0]+r.arm[n][2])/2 for n in SIDES}; self.H = max(v.co.z for v in man.data.vertices); self.at = {n: place(a) for n, a, b, p in extra}
        self.base = r.key(l=tuple(self.L0['.L']), lp=tuple(self.P0['.L']), r=tuple(self.L0['.R']), rp=tuple(self.P0['.R'])); self.clips = []; self.more = lambda m, clip, f: m
    def l(self, x=0, y=0, z=0): return tuple(self.L0['.L']+V((x, y, z)))
    def rr(self, x=0, y=0, z=0): return tuple(self.L0['.R']+V((x, y, z)))
    def child(self, m, b, parent, turn): m[b] = m[parent]@pivot(self.at[b], turn); return m
    def add(self, name, N, pose): self.clips.append((name, N, lambda f: self.more(self.r.solve(pose(f) if callable(pose) else pose), name, f)))
    def keys(self, name, K, over=None):
        """K = [(frame, changes to the standing pose, way)]; over(f, q) = small additions"""
        full = [(f0, dict(self.base, **q), e) for f0, q, e in K]
        def pose(f): q = play(full, f); return dict(q, **over(f, q)) if over else q
        self.add(name, K[-1][0], pose)
    def ship(self, name, scaled=(), marks={}, walk='Walk'):
        r = self.r; only = os.environ.get('ONLY')
        if only: self.clips = [c for c in self.clips if c[0] in only.split(',')]
        r.bake(self.clips, scaled)
        for name_ in getattr(self, 'lift', ()):             # lying figures: nothing below the ground, measured on the skin
            c = next((c for c in self.clips if c[0] == name_), None)
            if not c: continue
            low = []
            for f in range(c[1]+1): r.show(name_, f); low.append(max(0, -min([r.shape(o)[:, 2].min() for o in [r.man]+([r.weapon] if r.weapon and getattr(self, 'lift_weapon', True) else [])])))
            soft = [max(low[max(0, i-3):i+4]) for i in range(len(low))]; soft = [sum(soft[max(0, i-3):i+4])/len(soft[max(0, i-3):i+4]) for i in range(len(soft))]; old = c[2]; new = (name_, c[1], lambda f: {q: T(V((0, 0, soft[f])))@x for q, x in old(f).items()}); act = r.clips[name_]; r.rig.animation_data.action = None; bpy.data.actions.remove(act); keep = dict(r.clips); r.bake([new], scaled); keep[name_] = r.clips[name_]; r.clips = keep; self.clips = [new if q[0] == name_ else q for q in self.clips]; print(name_, 'lifted by up to %.2f' % max(soft))
        r.order = self.clips
        if not only: r.measure(walk=None, every=6)
        r.save(GAME/(name+'.glb'), OUT/(name+'_rig.blend'), **marks)


def head_trunk(g, p, z0, z1, nk, sh, upper=.5):
    """Hips below z0, Chest above z1, the neck goes over into the head at nk, towards the arms (x > sh) a share for the upper arm"""
    c = step(z0, z1, p.z); h = step(nk-.9, nk+.9, p.z); u = upper*step(sh*.70, sh*1.1, abs(p.x))*step(z1, z1+1.5, p.z); n = '.L' if p.x > 0 else '.R'
    return {'Hips': 1-c, 'Chest': c*(1-h)*(1-u), 'Head': c*h*(1-u), 'Upper'+n: c*u}


# ---- the burnt Duke ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def duke(name, k):
    man, obs = prepare(name, **k)
    for g in man.vertex_groups: g.name = {'Boot1': 'Foot1', 'Metal_Peg': 'Foot-1'}.get(g.name, g.name)
    j = joints(); wa, nk, hp = place(JT['waist']).z, place(JT['neck']).z, j['legs']['.L'][0].z; sc = [place(p) for p in JT['scarf']]; cl = [(place(a), place(b), c) for a, b, c in JT['claw']]
    def skin(g, p):
        if g in ('Patch', 'Face', 'Hair'): return {'Head': 1}
        if g == 'Neck': h = step(nk-.6, nk+1, p.z); return {'Chest': 1-h, 'Head': h}
        if g == 'Scarf': h = .45*step(nk-.5, nk+1.2, p.z); return {'Chest': 1-h, 'Head': h}
        if g == 'Scarf_End': a = step(sc[0].z+.2, sc[1].z+1, p.z); return {'Chest': 1-a, 'ScarfEnd': a}
        if g in ('Shirt', 'Jacket', 'Sash'): return head_trunk(g, p, wa-1.8, wa+1.2, 99, j['arm']['.L'][0].x, .45 if g == 'Jacket' else .25)
        if g == 'Pelvis': a = .55*step(hp+.8, hp-1.6, p.z); r = step(-1.3, 1.3, p.x); return {'Hips': 1-a, 'Thigh.L': a*r, 'Thigh.R': a*(1-r)}
        if g.startswith('Metal_Blade'): return {'Claw%s' % g[-1]: 1}
        if g == 'Metal_Claw': return {'Hand.L': 1}
        if g.startswith('Hand'): A, B, C = j['arm']['.R']; q = step(.93, 1.05, along(p, B, C)); return {'Fore.R': 1-q, 'Hand.R': q}
        n = '.R' if '-1' in g or g == 'Peg' else '.L'
        if g.startswith('Sleeve'): return limb(p, *j['arm'][n], 'Upper'+n, 'Fore'+n, 1.3, ('Chest', -.30, .18))
        H, K, A = j['legs'][n]
        if g.startswith('Trousers'): w = limb(p, H, K, A, 'Thigh'+n, 'Shin'+n, 1.3); a = .75*step(H.z-1.2, H.z+1.4, p.z); return {'Hips': a, 'Thigh'+n: w['Thigh'+n]*(1-a), 'Shin'+n: w['Shin'+n]*(1-a)}
        if g in ('Cuff1', 'Cuff-1', 'Peg'): return {'Shin'+n: 1}
        if g == 'Foot1': q = step(A.z+.2, A.z+1.8, p.z); return {'Foot.L': 1-q, 'Shin.L': q}
        return {'Foot.R': 1}
    ex = [('ScarfEnd', *JT['scarf'], 'Chest')]+[('Claw%d' % i, a, b, 'Hand.L') for i, (a, b, c) in enumerate(JT['claw'])]
    b = Body(name, man, obs, skin, ex, warn=.5); r = b.r; FX, RX = r.BASE['fl'][0], r.BASE['fr'][0]; base = b.base
    grip = {}                                              # how far the claws are shut (+) or spread (-) per clip and frame
    def more(m, clip, f):
        m['Foot.R'] = m['Shin.R']                          # the peg is stiff to its tip
        c, sp = grip[clip](f) if clip in grip else (.05*sin(tau*f/120), 0)
        for i, (a, e, ax) in enumerate(cl): h = m['Hand.L']; m['Claw%d' % i] = h@pivot(a, M.Rotation(-(c*(1+.12*i)), 4, ax)@M.Rotation(sp*(i-1.5)*.16, 4, ax.cross((e-a).normalized())))
        v = m['Chest'].to_3x3()@Z; b.child(m, 'ScarfEnd', 'Chest', rx(-.9*max(-.5, min(.6, -v.y))+.05*sin(f*.11))@ry(.5*v.x)); return m
    b.more = more
    # he stands on the good leg, breathes heavily, the claws play
    gl, gr = (FX+.2, .2, 0, .06, 0), (RX-.7, -.6, 0, 0, 0)
    def stand(f):
        a = tau*f/240; br = sin(2*a); tw = exp(-((f-150)/7)**2); return dict(base, hip=(.75+.18*sin(a), .1, -.42+.10*br), hipr=(.02, .07, .04), chest=(.10-.035*br, -.10+.01*sin(a), -.03), head=(-.05+.03*br-.05*tw, .05, .10*sin(a+.6)+.16*tw), fl=gl, fr=gr, l=b.l(.4+.1*br, -.5, .5+.15*br), r=b.rr(-.3-.12*br, -.2, .35+.15*br))
    grip['Stand'] = lambda f: (.10+.10*sin(tau*f/120)-.45*exp(-((f-150)/9)**2)+.35*exp(-((f-172)/10)**2), .25+.5*exp(-((f-150)/10)**2)); b.add('Stand', 240, stand)
    # limping walk: long on the good leg, short and stiff on the peg; he throws the peg out to the side, falls onto it and heaves himself over it
    def walk(f, N=70, G=15.0, fast=1.):
        u = f/N; fl = gait(f, N, G, .0, .68, 1.5*fast, FX+.1, .30, .62); fr = gait(f, N, G, .60, .46, 1.25*fast, RX-.35, .0, .0, out_=-1.7, stiff=1)
        on = lambda c, w: exp(-((((u-c+.5) % 1)-.5)/w)**2); peg, good = on(.83, .11), on(.35, .17); drop = on(.64, .07)          # middle of the time on the peg / on the good leg / the moment he comes down on it
        return dict(base, hip=(-.95*peg+.85*good, .1-.5*drop, -.95+.80*peg-.25*good-.35*drop), hipr=(.03, -.13*peg+.08*good, .13*good-.16*peg), chest=(.17+.10*drop+.04*good, .24*peg-.13*good, -.20*good+.22*peg), head=(-.10-.06*drop, -.15*peg+.08*good, .10*good-.12*peg), fl=fl, fr=fr, knee=(.05, -1, 0), kneer=(-.1, -1, 0),
                    l=b.l(.7+.3*peg, -.9+1.3*peg-.9*good, .7+.25*drop), r=b.rr(-1.0-1.1*peg, .1-3.0*peg+2.6*good, .8+1.2*peg))
    grip['Walk'] = lambda f: (.12+.12*sin(tau*f/70), .15); b.add('Walk', 70, lambda f: walk(f % 70))
    def charge(f):                                         # hobbling storm: bent low, claw drawn back
        q = walk(f % 46, 46, 19.0, 1.25); q['chest'] = (q['chest'][0]+.34, q['chest'][1]*.9, q['chest'][2]-.30); q['head'] = (q['head'][0]-.36, q['head'][1], q['head'][2]+.26); q['hip'] = (q['hip'][0], q['hip'][1]-.4, q['hip'][2]-.55); q['l'] = b.l(2.3, 3.6+.5*sin(tau*f/46), 3.0); q['lp'] = (.9, .9, .2); return q
    grip['Charge'] = lambda f: (-.25, .9); b.add('Charge', 46, charge)
    # the claw high over the head, then down in front of him; the blades shut in the blow
    up = dict(hip=(.9, .9, -.5), hipr=(0, .04, -.25), chest=(-.22, -.05, -.52), head=(.10, 0, .42), l=(2.6, 1.6, 6.6), lp=(1, .9, .1), r=b.rr(-1.4, -3.6, 2.8), fl=gl, fr=(RX-.5, -1.2, 0, 0, 0)); dn = dict(hip=(-.5, -1.9, -2.2), hipr=(.06, -.05, .25), chest=(.52, .06, .56), head=(-.34, 0, -.40), l=(-1.2, -7.4, -5.4), lp=(1, -.1, .5), r=b.rr(-2.6, 3.0, 1.9), fl=(FX+.4, .9, 0, .1, .35), fr=(RX-.2, -3.4, 0, 0, 0))
    S0 = dict(hip=(.75, .1, -.42), hipr=(.02, .07, .04), chest=(.10, -.10, -.03), head=(-.05, .05, 0), fl=gl, fr=gr, l=b.l(.4, -.5, .5), r=b.rr(-.3, -.2, .35)); sw = lambda q, **w: dict(q, **w)
    b.keys('Attack', [(0, S0, 's'), (16, up, 's'), (22, sw(up, chest=(-.27, -.05, -.58)), 's'), (30, dn, 'i'), (38, sw(dn, hip=(-.5, -1.9, -2.45)), 'o'), (66, S0, 's')]); grip['Attack'] = lambda f: (-.45*step(4, 18, f)*(1-step(24, 30, f))+.62*step(25, 31, f)*(1-step(42, 60, f)), 1.1*step(4, 18, f)*(1-step(25, 31, f)))
    # two sweeps: from the inside outwards, then back with the whole weight
    inw = dict(hip=(.2, .2, -1.2), hipr=(0, 0, -.35), chest=(.16, -.05, -.85), head=(-.05, 0, .72), l=(-5.0, -5.6, -3.2), lp=(.8, -.6, -.8), r=b.rr(-1.6, 2.2, 1.6), fl=gl, fr=gr); ou = dict(hip=(.4, -1.0, -1.5), hipr=(0, 0, .30), chest=(.14, .05, .70), head=(-.05, 0, -.50), l=(7.6, -2.6, -1.6), lp=(.7, 1, -.6), r=b.rr(1.2, -3.0, 2.0), fl=(FX+.3, .6, 0, .1, .2), fr=(RX-.3, -2.6, 0, 0, 0)); ba = dict(hip=(-.2, -2.0, -2.0), hipr=(0, 0, -.30), chest=(.30, -.06, -.75), head=(-.18, 0, .55), l=(-4.6, -6.6, -3.4), lp=(.8, -.5, -.9), r=b.rr(-2.4, 2.6, 2.0), fl=(FX+.3, .9, 0, .1, .35), fr=(RX-.3, -3.2, 0, 0, 0))
    b.keys('Swipe', [(0, S0, 's'), (13, inw, 's'), (22, ou, 'i'), (27, sw(ou, chest=(.14, .05, .82), l=(7.9, -.9, -1.4)), 'o'), (38, ba, 'i'), (45, sw(ba, chest=(.30, -.06, -.88)), 'o'), (72, S0, 's')]); grip['Swipe'] = lambda f: (-.18*step(4, 14, f)*(1-step(44, 60, f)), .9*step(4, 14, f)*(1-step(44, 60, f)))
    # mad laughter: head thrown back, shoulders shake, the claw opens to the sky
    la = dict(hip=(.6, 1.0, -.6), hipr=(-.04, .03, 0), chest=(-.24, .04, .08), head=(-.42, 0, -.06), l=(4.4, -3.4, .6), lp=(1, .5, -1), r=b.rr(-2.2, -1.6, 2.4), fl=gl, fr=gr)
    b.keys('Laugh', [(0, S0, 's'), (24, sw(S0, chest=(.24, 0, 0), head=(.28, 0, 0), hip=(.7, -.3, -.9)), 's'), (48, la, 's'), (128, la, 's'), (156, S0, 's')], lambda f, q: (lambda k_, h: dict(hip=(q['hip'][0], q['hip'][1], q['hip'][2]+.16*k_*h), chest=(q['chest'][0]+.05*k_*h, q['chest'][1], q['chest'][2]+.02*k_*sin(f*.2)), head=(q['head'][0]-.07*k_*h, q['head'][1]+.03*k_*sin(f*.23), q['head'][2])))(step(18, 46, f)*(1-step(122, 146, f)), sin(f*.62))); grip['Laugh'] = lambda f: (-.35*step(26, 50, f)*(1-step(122, 146, f))+.10*sin(f*.5)*step(40, 60, f)*(1-step(118, 140, f)), .8*step(26, 50, f)*(1-step(122, 146, f)))
    # hit: thrown back onto the peg, he nearly falls
    hi = dict(hip=(-.7, 1.8, -.9), hipr=(-.05, -.10, -.1), chest=(-.34, .12, .22), head=(.30, .06, -.14), l=b.l(2.4, -2.8, 3.2), r=b.rr(-3.2, -2.2, 3.6), fl=(FX+.3, -.5, .25, .1, -.35), fr=(RX-.6, 2.0, 0, 0, 0)); b.keys('Hit', [(0, S0, 's'), (6, hi, 'o'), (13, sw(hi, hip=(-.9, 1.9, -1.3), chest=(-.26, .16, .22)), 's'), (36, S0, 's')]); grip['Hit'] = lambda f: (-.3*step(0, 6, f)*(1-step(14, 30, f)), .6*step(0, 6, f)*(1-step(14, 30, f)))
    # beaten: sinks on the good knee, holds himself up on the claw
    kn = dict(hip=(.2, .6, -7.6), hipr=(.12, 0, .12), chest=(.52, .05, .18), head=(.34, .04, -.10), l=(2.6, -8.6, -2.6), lp=(1, .4, -.6), r=b.rr(.6, -2.8, 1.0), fl=(FX+.3, 4.6, 0, .05, .75), fr=(RX-1.5, -5.6, 0, 0, 0), knee=(.15, -1, -.25))
    b.keys('Down', [(0, S0, 's'), (10, sw(S0, chest=(-.14, .05, .1), hip=(.2, 1.0, -.7), head=(.1, 0, 0)), 'o'), (40, kn, 'i'), (48, sw(kn, hip=(.2, .6, -7.9), chest=(.60, .05, .18)), 'o'), (70, kn, 's'), (130, sw(kn, chest=(.49, .05, .18), head=(.40, .04, -.05)), 's')]); grip['Down'] = lambda f: (.30*step(20, 40, f), .5*step(20, 40, f))
    b.lift = ['Down']; b.ship(name, marks=dict(ground_units_per_second=15.0/70*60, charge_units_per_second=19.0/46*60, hit_at=30/60, swipe_at=22/60, swipe2_at=38/60))
MOTION['Duke_Burnt'] = duke


def split(man, names):
    """groups become an object of their own (staff), same material"""
    import bmesh
    idx = {g.index for g in man.vertex_groups if g.name in names}; pick = {v.index for v in man.data.vertices if v.groups[0].group in idx}; ob = man.copy(); ob.data = man.data.copy(); ob.name = names[0]; bpy.context.collection.objects.link(ob)
    for o, out in ((man, lambda i: i in pick), (ob, lambda i: i not in pick)): bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if out(v.index)], context='VERTS'); bm.to_mesh(o.data); bm.free()
    return ob


def blinks(f, at): return max([max(0, min(1, (f-b+4)/3)) if f < b else 1-step(b+1, b+7, f) for b in at]+[0])
def sw(q, **w): return dict(q, **w)
bump = lambda f, c, w: exp(-((f-c)/w)**2)


# ---- the little girl ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def kuriru(name, k):
    man, obs = prepare(name, **k)
    for g in man.vertex_groups: g.name = {'Shoe1': 'Foot1', 'Shoe-1': 'Foot-1'}.get(g.name, g.name)
    j = joints(); K_ = PLACE['k']; hz = place(JT['hips']).z; nk = place(JT['neck']).z
    def skin(g, p):
        n = '.R' if '-1' in g or g.endswith('.R') else '.L'
        if g.startswith('Ear'): return {'Ear'+n: 1}
        if g == 'Lids': return {'Lids': 1}
        if g in ('Head', 'Face', 'Hair', 'Clip'): return {'Head': 1}
        if g == 'Neck': h = step(nk-.5, nk+1, p.z); return {'Chest': 1-h, 'Head': h}
        if g == 'Collar': h = .55*step(nk-1.4, nk+.6, p.z); return {'Chest': 1-h, 'Head': h}
        if g in ('Cape', 'Fringe'): u = .42*step(1.6, 3.9, abs(p.x))*step(nk, nk-3, p.z); return {'Chest': 1-u, 'Upper'+('.L' if p.x > 0 else '.R'): u}
        if g == 'Robe': c = step(hz+.5, hz+3, p.z); a = step(hz-.2, 1.8, p.z); r = step(-1.9, 1.9, p.x); return {'Chest': c, 'Hips': (1-c)*(1-a), 'Skirt': (1-c)*a*.40, 'Shin.L': (1-c)*a*.60*r, 'Shin.R': (1-c)*a*.60*(1-r)}
        if g.startswith('Foot'): return {'Foot'+n: 1}
        if g.startswith('Hand'): return {'Hand'+n: 1}
        return limb(p, *j['arm'][n], 'Upper'+n, 'Fore'+n, .7, ('Chest', -.25, .2))
    ex = [('Lids', V((0, -2, 17)), V((0, -3, 17)), 'Head'), ('Skirt', V((0, .3, 7.8)), V((0, .3, 2)), 'Hips')]+[('Ear'+n, *JT['ear'][s], 'Head') for n, s in SIDES.items()]
    b = Body(name, man, obs, skin, ex, sole=.5, warn=.6); base = b.base; X0 = b.r.BASE['fl'][0]; lid = JT['lid']*K_; face = {}
    def more(m, clip, f):
        q = face.get(clip, lambda f: {})(f); m['Lids'] = m['Head']@T(lid*q.get('lid', blinks(f % 240, (70, 168, 181)) if clip == 'Stand' else 0))
        for n, s in SIDES.items(): e = q.get('ear', .04*sin(f*.09+s)); tw = q.get('twitch', {}).get(n, 0); b.child(m, 'Ear'+n, 'Head', rz(s*tw*.35)@ry(-s*(e+tw*.25)))          # e > 0 = ears up
        v = m['Hips'].to_translation(); b.child(m, 'Skirt', 'Hips', rx(q.get('sk', (0, 0))[0])@ry(q.get('sk', (0, 0))[1])); return m
    b.more = more; st = dict(hip=(0, 0, -.06), chest=(.02, 0, 0), head=(0, 0, 0)); L = lambda x, y, z: b.l(x, y, z); R = lambda x, y, z: b.rr(-x, y, z)
    def stand(f): a = tau*f/240; h = sin(2*a); return dict(base, hip=(.22*sin(a), 0, -.08-.04*h), hipr=(0, .02*sin(a), .03*sin(a)), chest=(.01-.02*h, -.02*sin(a), 0), head=(.02*h-.05*bump(f, 120, 26), .06*sin(a)+.10*bump(f, 118, 30), .16*sin(a+.4)), l=L(.1, -.1-.1*h, .1+.08*h), r=R(.1, -.1-.1*h, .1+.08*h))
    face['Stand'] = lambda f: dict(ear=.05*sin(tau*f/120), twitch={'.L': bump(f, 92, 3)-.6*bump(f, 99, 3), '.R': bump(f, 205, 3)-.6*bump(f, 212, 3)}); b.add('Stand', 240, stand)
    def walk(f, N=42, G=7.6, hop=.22): a = tau*f/N; return dict(base, hip=(-.20*cos(a), 0, -.18+hop*abs(sin(a))**1.2), hipr=(.02, .05*cos(a), .10*cos(a)), chest=(.05, -.05*cos(a), -.16*cos(a)), head=(-.03, .05*cos(a), .07*cos(a)), fl=gait(f, N, G, 0, .58, 1.0, X0-.1, .3, .5), fr=gait(f, N, G, .5, .58, 1.0, -X0+.1, .3, .5), l=L(.5, 1.5*cos(a), .6), r=R(.5, -1.5*cos(a), .6))
    face['Walk'] = lambda f: dict(ear=-.05+.10*sin(2*tau*f/42-.8), sk=(.06*sin(2*tau*f/42), .06*cos(tau*f/42))); b.add('Walk', 42, lambda f: walk(f % 42))
    def skip(f):                                           # skips along: two little hops a round, arms fly
        N = 48; a = tau*f/N; u = (2*f/N) % 1; h = 1.9*sin(pi*min(1, max(0, (u-.18)/.70)))**1.0 if .18 < u < .88 else 0; sq = bump(u, .05, .09)+bump(u, 1.05, .09); q = walk(f, N, 11.0, 0); up = h/1.9
        fl, fr = list(q['fl']), list(q['fr']); side = (2*f/N) % 2 < 1; fl[2] += h*1.0+(1.5*up if side else 0); fr[2] += h*1.0+(0 if side else 1.5*up); return dict(q, hip=(q['hip'][0], -.1, h-.45*sq), chest=(.02-.08*up, q['chest'][1]*1.6, q['chest'][2]*1.3), head=(-.10*up, .12*cos(a), .05), fl=tuple(fl), fr=tuple(fr), l=L(1.7+.6*up, 2.3*cos(a), 2.0+1.2*up), r=R(1.7+.6*up, -2.3*cos(a), 2.0+1.2*up))
    face['Skip'] = lambda f: dict(ear=(lambda u: .30*sin(tau*u+2.2))((2*f/48) % 1), sk=(-.10, .05*cos(tau*f/48))); b.add('Skip', 48, lambda f: skip(f % 48))
    w0 = dict(hip=(.25, 0, -.10), hipr=(0, .04, 0), chest=(-.04, .06, .06), head=(-.08, .14, .04), l=L(.1, -.1, .1), r=(-4.0, -2.4, 3.9), rp=(-1, .6, -.8))
    b.keys('Wave', [(0, st, 's'), (16, w0, 's'), (80, w0, 's'), (104, st, 's')], lambda f, q: (lambda e: dict(r=(q['r'][0]+1.5*e*sin(f*.36), q['r'][1], q['r'][2]-.3*e*abs(sin(f*.36))), head=(q['head'][0], q['head'][1]+.05*e*sin(f*.18), q['head'][2])))(step(12, 20, f)*(1-step(74, 84, f)))); face['Wave'] = lambda f: dict(ear=.16*step(8, 20, f)*(1-step(84, 100, f)), lid=.0+blinks(f, (52,)))
    cr = dict(hip=(0, .2, -1.3), chest=(.26, 0, 0), head=(-.10, 0, 0), l=L(.6, 1.8, .9), r=R(.6, 1.8, .9)); ju = dict(hip=(0, -.1, 3.3), chest=(-.16, 0, 0), head=(-.26, 0, 0), l=(3.5, -1.0, 4.9), lp=(1, .6, -.2), r=(-3.5, -1.0, 4.9), rp=(-1, .6, -.2), fl=(X0, .9, 3.0, .1, .65), fr=(-X0, .5, 3.5, -.1, .75)); la = sw(cr, hip=(0, 0, -1.1), l=(3.2, -1.2, 3.6), r=(-3.2, -1.2, 3.6), chest=(.14, 0, 0))
    b.keys('Cheer', [(0, st, 's'), (11, cr, 's'), (24, ju, 'o'), (36, la, 'i'), (44, sw(la, hip=(0, 0, -.5)), 'o'), (52, sw(cr, hip=(0, .1, -1.2), l=(3.2, -1.2, 3.0), r=(-3.2, -1.2, 3.0)), 's'), (64, ju, 'o'), (76, la, 'i'), (96, st, 's')]); face['Cheer'] = lambda f: dict(ear=.34*(bump(f, 32, 7)+bump(f, 72, 7))-.16*(bump(f, 20, 6)+bump(f, 60, 6)), lid=.9*step(14, 20, f)*(1-step(78, 88, f)), sk=(-.12*(bump(f, 26, 7)+bump(f, 66, 7)), 0))
    sy = dict(hip=(.3, .1, -.25), hipr=(0, .05, .24), chest=(.14, .05, .20), head=(.26, .10, -.34), l=(.2, -3.3, -4.3), lp=(1, .4, -.3), r=(-.2, -3.3, -4.3), rp=(-1, .4, -.3), fr=(-X0+.4, -.9, 0, .5, .25)); b.keys('Shy', [(0, st, 's'), (26, sy, 's'), (110, sy, 's'), (136, st, 's')], lambda f, q: dict(chest=(q['chest'][0], q['chest'][1], q['chest'][2]+.10*sin(f*.12)*step(20, 30, f)*(1-step(104, 120, f))), fr=(*q['fr'][:3], q['fr'][3]+.22*sin(f*.24)*step(24, 34, f)*(1-step(100, 112, f)), q['fr'][4])) if 'fr' in q else {}); face['Shy'] = lambda f: dict(ear=-.42*step(6, 28, f)*(1-step(108, 130, f)), lid=max(.25*step(10, 26, f)*(1-step(108, 126, f)), blinks(f, (58, 69))))
    b.keys('Nod', [(0, st, 's'), (8, sw(st, head=(-.10, 0, 0)), 's'), (16, sw(st, head=(.30, 0, 0), chest=(.07, 0, 0)), 's'), (24, sw(st, head=(-.06, 0, 0)), 's'), (32, sw(st, head=(.24, 0, 0), chest=(.06, 0, 0)), 's'), (46, st, 's')]); face['Nod'] = lambda f: dict(ear=.12*sin(f*.39), lid=.0)
    b.ship(name, marks=dict(ground_units_per_second=7.6/42*60, skip_units_per_second=11.0/48*60))
MOTION['Kuriru'] = kuriru


# ---- the old dwarf -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def dwarf(name, k):
    man, obs = prepare(name, **k)
    for g in man.vertex_groups: g.name = {'Boot1': 'Foot1', 'Boot-1': 'Foot-1'}.get(g.name, g.name)
    j = joints(); hz, wz, nz = [place(JT[q]).z for q in ('hips', 'waist', 'neck')]; cp = [place(p) for p in JT['cape']]; bd = [place(p) for p in JT['beard']]
    def skin(g, p):
        n = '.R' if '-1' in g or g.endswith('.R') else '.L'
        if g == 'Lids': return {'Lids': 1}
        if g == 'Beard': a = step(bd[0].z, bd[1].z, p.z); return {'Head': 1-a, 'Beard': a}
        if g == 'Hair': a = .55*step(nz+1.2, nz-1.2, p.z); return {'Head': 1-a, 'Chest': a}
        if g in ('Head', 'Face', 'Band'): return {'Head': 1}
        if g == 'Neck': h = step(nz-.5, nz+1, p.z); return {'Chest': 1-h, 'Head': h}
        if g == 'Collar': return {'Chest': .85, 'Head': .15}
        if g == 'Coat':
            w = head_trunk('', p, wz-1.5, wz+1.5, 99, j['arm']['.L'][0].x, .30); a = .42*step(hz, hz-3.0, p.z); r = step(-2, 2, p.x); return {**{b_: x*(1-a) for b_, x in w.items()}, 'Thigh.L': a*r, 'Thigh.R': a*(1-r)}
        if g == 'Cape': return {'Chest': 1} if p.z > cp[0].z else chain(p, cp, ('Cape1', 'Cape2'), .6)
        if g.startswith('Epaulette'): return {'Upper'+n: .55, 'Chest': .45}
        if g == 'Rod': return {'Hand.R': 1}
        if g.startswith('Hand'): return {'Hand'+n: 1}
        if g.startswith('Cuff'): q = step(.55, .95, along(p, j['arm'][n][1], j['arm'][n][2])); return {'Fore'+n: 1-.3*q, 'Hand'+n: .3*q}
        if g.startswith('Sleeve'): return limb(p, *j['arm'][n], 'Upper'+n, 'Fore'+n, 1.3, ('Chest', -.30, .18))
        H, K, A = j['legs'][n]
        if g.startswith('Breeches'): w = limb(p, H, K, A, 'Thigh'+n, 'Shin'+n, 1.1); a = .7*step(H.z-1, H.z+1.2, p.z); return {'Hips': a, 'Thigh'+n: w['Thigh'+n]*(1-a), 'Shin'+n: w['Shin'+n]*(1-a)}
        if g.startswith(('Tie', 'Bootcuff')): return {'Shin'+n: 1}
        q = step(A.z+.3, A.z+1.6, p.z); return {'Foot'+n: 1-q, 'Shin'+n: q}
    ex = [('Lids', V((0, -3, 24)), V((0, -4, 24)), 'Head'), ('Beard', *JT['beard'], 'Head'), ('Cape1', JT['cape'][0], JT['cape'][1], 'Chest'), ('Cape2', JT['cape'][1], JT['cape'][2], 'Cape1')]
    b = Body(name, man, obs, skin, ex, sole=.6, warn=.5); base = b.base; X0 = b.r.BASE['fl'][0]; lid = JT['lid']*PLACE['k']; lids, be, ca = {}, {}, {}
    def more(m, clip, f):
        m['Lids'] = m['Head']@T(lid*(lids[clip](f) if clip in lids else 0)); v = m['Chest'].to_3x3()@Z; hd = m['Head'].to_3x3()@Z
        b.child(m, 'Beard', 'Head', rx(-.8*max(-.35, min(.55, -hd.y))+(be[clip](f) if clip in be else .03*sin(f*.05)))); a = ca[clip](f) if clip in ca else .015*sin(f*.052); b.child(m, 'Cape1', 'Chest', rx(-.75*max(-.4, min(.5, -v.y))-a)); b.child(m, 'Cape2', 'Cape1', rx(-a*1.4)); return m
    b.more = more; both = lambda x, y, z: dict(l=b.l(x, y, z), r=b.rr(-x, y, z)); st = dict(hip=(0, .1, -.12), chest=(.03, 0, 0), head=(0, 0, 0), **both(0, 0, 0))
    def stand(f):                                          # rocks from heels to toes, belly out, hums to himself
        a = tau*f/240; h = sin(2*a); rk_ = sin(a); return dict(base, hip=(.10*sin(a*1), .35*rk_, -.14+.05*h), hipr=(.03*rk_, 0, 0), chest=(.02-.03*h, .015*sin(a), .02*sin(a)), head=(.03*h-.04*rk_, .05*sin(2*a+.4), .12*sin(a+.8)), fl=(X0, .05, 0, .28, .10*max(0, -rk_)-.10*max(0, rk_)), fr=(-X0, .05, 0, -.28, .10*max(0, -rk_)-.10*max(0, rk_)), **both(0, -.05-.08*h, .10*h))
    lids['Stand'] = lambda f: blinks(f % 240, (64, 180, 192)); be['Stand'] = lambda f: .05*sin(tau*f/120-.6); b.add('Stand', 240, stand)
    def walk(f, N=58, G=9.6): a = tau*f/N; return dict(base, hip=(-.75*cos(a), 0, -.40+.30*abs(sin(a))), hipr=(.03, .13*cos(a), .13*cos(a)), chest=(.07+.03*sin(2*a), -.17*cos(a), -.20*cos(a)), head=(-.04-.02*sin(2*a), .09*cos(a), .10*cos(a)), fl=gait(f, N, G, 0, .62, 1.3, X0, .3, .45, .22), fr=gait(f, N, G, .5, .62, 1.3, -X0, .3, .45, -.22), **both(0, -.1*sin(2*a), .22*sin(2*a)))
    be['Walk'] = lambda f: .10*sin(2*tau*f/58-1); ca['Walk'] = lambda f: .10+.05*sin(2*tau*f/58-.8); b.add('Walk', 58, lambda f: walk(f % 58))
    bl = dict(hip=(0, .9, -.5), hipr=(-.05, 0, 0), chest=(-.20, 0, 0), head=(-.26, .05, .05), **both(.2, .3, -.1)); shake = lambda f, a, b_: step(a, a+14, f)*(1-step(b_-14, b_, f))
    b.keys('Laugh', [(0, st, 's'), (18, sw(st, chest=(.18, 0, 0), head=(.14, 0, 0), hip=(0, 0, -.5)), 's'), (36, bl, 's'), (118, bl, 's'), (146, st, 's')], lambda f, q: (lambda e, h: dict(hip=(q['hip'][0], q['hip'][1], q['hip'][2]+.20*e*h), chest=(q['chest'][0]+.07*e*h, 0, .03*e*sin(f*.19)), l=tuple(V(q['l'])+V((0, 0, .45*e*h))), r=tuple(V(q['r'])+V((0, 0, .45*e*h))), head=(q['head'][0]-.06*e*h, q['head'][1]+.05*e*sin(f*.2), q['head'][2])))(shake(f, 28, 134), sin(f*.58))); lids['Laugh'] = lambda f: shake(f, 24, 132); be['Laugh'] = lambda f: .14*sin(f*.58-1)*shake(f, 28, 134)
    pt = dict(hip=(-.3, -.5, -.4), hipr=(0, 0, .14), chest=(.06, 0, .34), head=(-.04, 0, -.20), r=(-2.4, -7.6, 1.4), rp=(-1, .2, -.5), l=(3.0, .6, -4.9), lp=(1, .6, .3)); b.keys('Point', [(0, st, 's'), (14, sw(st, r=b.rr(-1.0, .8, 1.5), chest=(0, 0, -.12)), 's'), (26, pt, 'o'), (76, pt, 's'), (102, st, 's')], lambda f, q: (lambda e: dict(r=tuple(V(q['r'])+V((0, .35*e*sin(f*.5), .25*e*sin(f*.5)))), head=(q['head'][0]+.05*e*sin(f*.5), q['head'][1], q['head'][2])))(shake(f, 26, 78))); lids['Point'] = lambda f: blinks(f, (50,))
    b.keys('Grumble', [(0, st, 's'), (14, sw(st, chest=(.12, 0, 0), head=(.16, 0, .22), hip=(0, 0, -.4)), 's'), (26, sw(st, chest=(.12, 0, 0), head=(.16, 0, -.26), hip=(0, 0, -.4)), 's'), (38, sw(st, chest=(.12, 0, 0), head=(.16, 0, .22), hip=(0, 0, -.4)), 's'), (50, sw(st, hip=(.55, 0, -.2), hipr=(0, .10, 0), chest=(-.02, -.08, 0), head=(.08, 0, 0), fr=(-X0, -1.0, 2.6, -.25, -.15)), 's'), (56, sw(st, hip=(-.1, -.1, -.55), chest=(.16, 0, 0), head=(.16, 0, 0), fr=(-X0, -.9, 0, -.25, 0)), 'i'), (90, st, 's')]); be['Grumble'] = lambda f: .10*sin(f*.26)*(1-step(50, 70, f))+.18*bump(f, 59, 4)
    b.keys('Bow', [(0, st, 's'), (34, dict(hip=(0, 1.3, -.7), hipr=(.18, 0, 0), chest=(.46, 0, 0), head=(.18, 0, 0), **both(.1, .9, -.6)), 's'), (62, dict(hip=(0, 1.3, -.72), hipr=(.18, 0, 0), chest=(.47, 0, 0), head=(.19, 0, 0), **both(.1, .9, -.6)), 's'), (100, st, 's')]); lids['Bow'] = lambda f: step(8, 26, f)*(1-step(66, 84, f))
    b.ship(name, marks=dict(ground_units_per_second=9.6/58*60, stamp_at=56/60))
MOTION['Dwarf_Elder'] = dwarf


# ---- the demon king --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def demon(name, k):
    man, obs = prepare(name, **k); staff = split(man, ('Staff',)); j = joints(); hz, wz, nz = [place(JT[q]).z for q in ('hips', 'waist', 'neck')]; cl, cr, mn = [[place(p) for p in JT[q]] for q in ('cloak', 'cloakr', 'mane')]
    def skin(g, p):
        n = '.R' if '-1' in g or g.endswith('.R') else '.L'
        if g == 'Lids': return {'Lids': 1}
        if g == 'Mane': h = step(mn[0].z-2.5, mn[0].z+.5, p.z); w = chain(p, mn[1:], ('Mane1', 'Mane2'), .6) if p.z < mn[1].z else {'Mane1': 1}; return {'Head': h, **{b_: x*(1-h) for b_, x in w.items()}}
        if g in ('Head', 'Face', 'Hair', 'Horn', 'Ear'): a = .5*step(nz+.5, nz-5, p.z) if g == 'Hair' else 0; return {'Head': 1-a, 'Chest': a}
        if g == 'Neck': h = step(nz-.5, nz+1, p.z); return {'Chest': 1-h, 'Head': h}
        if g == 'Stole': u = .25*step(3, 6, abs(p.x)); h = .2*step(nz-1, nz+1, p.z); return {'Chest': 1-u-h, 'Head': h, 'Upper'+('.L' if p.x > 0 else '.R'): u}
        if g == 'Mantle': c = .8+.2*step(wz-1, wz+3, p.z); return {'Chest': c, 'Hips': 1-c}
        if g == 'Band': return {'Hips': 1}
        if g == 'Robe': c = step(wz-2, wz+2, p.z); a = .80*step(hz+.5, hz-7, p.z); r = step(-2.4, 2.4, p.x); lo = step(10, 5, p.z)*.5; return {'Chest': c, 'Hips': (1-c)*(1-a), 'Thigh.L': (1-c)*a*r*(1-lo), 'Thigh.R': (1-c)*a*(1-r)*(1-lo), 'Shin.L': (1-c)*a*r*lo, 'Shin.R': (1-c)*a*(1-r)*lo}
        if g == 'Cloak':
            a = step(1.0, 6.0, -p.x); w = chain(p, cl, ('Cloak1', 'Cloak2'), .6) if p.z < cl[0].z else {'Chest': 1}; v = chain(p, cr, ('CloakR1', 'CloakR2'), .6) if p.z < cr[0].z else {'Chest': 1}; o = {}
            for q, x in ((w, 1-a), (v, a)):
                for b_, y in q.items(): o[b_] = o.get(b_, 0)+y*x
            return o
        if g == 'Gold1': return {'Fore.L': 1}
        if g.startswith('Hand'): q = step(-.02, .10, along(p, j['arm'][n][2], j['arm'][n][2]+(j['arm'][n][2]-j['arm'][n][1]))); return {'Fore'+n: 1-q, 'Hand'+n: q}
        if g.startswith('Arm'): return limb(p, *j['arm'][n], 'Upper'+n, 'Fore'+n, 1.1, ('Chest', -.26, .16))
        H, K, A = j['legs'][n]
        if g.startswith('Shin'): q = step(A.z+.9, A.z-.2, p.z); return {'Shin'+n: 1-.5*q, 'Foot'+n: .5*q}
        q = step(A.z-.2, A.z+.8, p.z); return {'Foot'+n: 1-q, 'Shin'+n: q}
    ex = [('Lids', V((0, -4, 33)), V((0, -5, 33)), 'Head')]+[(a, JT[q][i], JT[q][i+1], pa) for q, r_ in (('cloak', (('Cloak1', 0, 'Chest'), ('Cloak2', 1, 'Cloak1'))), ('cloakr', (('CloakR1', 0, 'Chest'), ('CloakR2', 1, 'CloakR1'))), ('mane', (('Mane1', 1, 'Chest'), ('Mane2', 2, 'Mane1')))) for a, i, pa in r_]
    b = Body(name, man, obs, skin, ex, staff, sole=.8, warn=.8); r = b.r; r.blade = V((0, -1, 0)); base = b.base; X0 = b.r.BASE['fl'][0]; G0 = tuple(r.grip-r.arm['.R'][0]); D0 = tuple(JT['hands']['.R'][1]); lid = JT['lid']*PLACE['k']; wind, lids, post = {}, {}, {}
    def more(m, clip, f):
        m['Lids'] = m['Head']@T(lid*(lids[clip](f) if clip in lids else 0)); v = m['Chest'].to_3x3()@Z; a, sd = wind[clip](f) if clip in wind else (0, 0); w1, w2 = .035*sin(f*.052), .05*sin(f*.052-1.1); ln = -.85*max(-.4, min(.55, -v.y))          # cloth and hair hang straight down whatever the chest does
        b.child(m, 'Cloak1', 'Chest', rx(ln-a-w1)@ry(-.6*v.x)); b.child(m, 'Cloak2', 'Cloak1', rx(-a*.9-w2)); b.child(m, 'CloakR1', 'Chest', rx(ln*.8-a*.7)@ry(-.5*v.x+sd+.6*w1)); b.child(m, 'CloakR2', 'CloakR1', rx(-a*.6)@ry(sd*.9+w2)); b.child(m, 'Mane1', 'Chest', rx(ln*.9-a*.7-.5*w1)@ry(-.5*v.x)); b.child(m, 'Mane2', 'Mane1', rx(-a*.8-w1))
        if clip in post: G = post[clip](f); m = {q: G@x for q, x in m.items()}
        return m
    b.more = more; st = dict(hip=(0, 0, -.25), chest=(.04, 0, 0), head=(.02, 0, 0), g=G0, d=D0, lean=.5); fl0, fr0 = (X0, .3, 0, .1, 0), (-X0, -.2, 0, -.1, 0); st.update(fl=fl0, fr=fr0)
    base.update(st)
    def stand(f): a = tau*f/240; h = sin(2*a); return dict(base, hip=(.12*sin(a), 0, -.26-.05*h), chest=(.04-.03*h, 0, .02*sin(a)), head=(.03+.02*h, .03*sin(a), .10*sin(a+.5)), l=b.l(.15+.1*h, -.15, .15*h), g=tuple(V(G0)+V((.05*sin(a), 0, -.10*h))))
    lids['Stand'] = lambda f: blinks(f % 240, (84, 200)); wind['Stand'] = lambda f: (.03+.03*sin(tau*f/240), .05+.05*sin(tau*f/120)); b.add('Stand', 240, stand)
    LS = JT['grip'].z/JT['hands']['.R'][1].z; SHz, SHy = r.arm['.R'][0].z, r.arm['.R'][0].y
    def walk(f, N=64, G=17.0):                             # strides; the staff goes forward with the left foot, is set down and stays on its place until it is behind him
        a = tau*f/N; u = (f/N-.04) % 1; hz_ = -.55+.25*abs(sin(a)); s_ = (u-.60)/.40; ty = -9.6+G*u if u < .60 else -9.6+G*.60*(1-E_(s_)); tz = 0 if u < .60 else 2.2*sin(pi*s_); gy = -6.4+.30*(ty+4.5); dx, dy = -.20, (gy-ty)/LS; dz = sqrt(1-dx*dx-dy*dy)
        return dict(base, hip=(-.28*cos(a), 0, hz_), hipr=(.02, .03*cos(a), .10*cos(a)), chest=(.08, -.03*cos(a), -.10*cos(a)), head=(-.03, 0, .06*cos(a)), fl=gait(f, N, G, 0, .62, 1.5, X0-.4, .3, .5), fr=gait(f, N, G, .5, .62, 1.5, -X0+.4, .3, .5), l=b.l(.4, 1.9*cos(a+pi), .5), g=(G0[0], gy-SHy, tz+LS*dz-SHz-hz_), d=(dx, dy, dz), lean=.6)
    wind['Walk'] = lambda f: (.20+.05*sin(2*tau*f/64), .16+.05*sin(tau*f/64)); b.add('Walk', 64, lambda f: walk(f % 64))
    # calls the storm: staff to the sky, left claw opens, he leans back; cast_at he throws both forward
    ga = dict(hip=(0, .4, -1.0), chest=(.26, 0, -.10), head=(.20, 0, .05), l=b.l(-1.5, -2.0, 1.0), g=tuple(V(G0)+V((.8, 1.0, -1.2))), d=(-.10, .05, 1)); up = dict(hip=(0, .8, .1), chest=(-.26, 0, -.06), head=(-.30, 0, 0), l=(5.2, -2.4, 5.4), lp=(1, .6, -.5), g=(-3.0, -2.6, 9.0), d=(-.14, -.05, 1)); th = dict(hip=(0, -1.9, -1.5), chest=(.34, 0, .22), head=(-.16, 0, -.18), l=(2.2, -8.6, 1.4), lp=(1, .2, -.7), g=(-1.2, -9.0, 1.6), d=(-.10, -.80, .62), fl=(X0, 1.9, 0, .1, .2), fr=(-X0, -3.6, 0, -.1, 0))
    b.keys('Cast', [(0, st, 's'), (20, ga, 's'), (46, up, 's'), (84, sw(up, hip=(0, 1.0, .2)), 's'), (94, th, 'i'), (112, sw(th, hip=(0, -2.0, -1.7)), 's'), (146, st, 's')], lambda f, q: (lambda e: dict(g=tuple(V(q['g'])+V((.10*e*sin(f*1.9), 0, .12*e*sin(f*2.3)))), l=tuple(V(q['l'])+V((.16*e*sin(f*2.1), .1*e*sin(f*1.7), 0)))))(step(40, 52, f)*(1-step(82, 90, f)))); wind['Cast'] = lambda f: (.55*step(28, 56, f)*(1-step(112, 142, f))+.10*sin(f*.45)*step(40, 56, f)*(1-step(104, 130, f)), .50*step(28, 56, f)*(1-step(112, 142, f))+.08*sin(f*.37)*step(40, 56, f)*(1-step(104, 130, f)))
    # blow with the staff: lifted over the right shoulder, comes down before him
    li = dict(hip=(-.3, .9, -.4), hipr=(0, 0, -.20), chest=(-.16, 0, -.50), head=(.06, 0, .40), l=b.l(1.2, -3.2, 2.6), g=(-2.4, -.6, 6.2), d=(.20, .62, .76)); sl = dict(hip=(.2, -2.6, -3.0), hipr=(.05, 0, .22), chest=(.50, 0, .46), head=(-.34, 0, -.34), l=b.l(1.0, 3.6, 1.4), g=(1.8, -8.2, -5.4), d=(.05, -.94, .10), fl=(X0, 2.6, 0, .1, .4), fr=(-X0, -4.6, 0, -.1, 0))
    b.keys('Slam', [(0, st, 's'), (22, li, 's'), (30, sw(li, chest=(-.20, 0, -.58)), 's'), (40, sl, 'i'), (54, sw(sl, hip=(.2, -2.6, -3.3)), 'o'), (90, st, 's')]); wind['Slam'] = lambda f: (.30*step(30, 42, f)*(1-step(56, 84, f))-.10*bump(f, 24, 8), .20*step(8, 24, f)*(1-step(50, 80, f)))
    # left claw: from behind his back in a wide bow
    c1 = dict(hip=(.2, .6, -.7), hipr=(0, 0, .22), chest=(.02, 0, .62), head=(0, 0, -.52), l=(7.0, 2.6, 1.2), lp=(.6, 1, -.3), g=tuple(V(G0)+V((.2, .6, .2)))); c2 = dict(hip=(-.3, -1.5, -1.3), hipr=(0, 0, -.25), chest=(.22, 0, -.62), head=(-.08, 0, .46), l=(-3.4, -8.2, -1.6), lp=(1, -.3, -.6), fl=(X0, -3.2, 0, .1, 0), fr=(-X0, 1.6, 0, -.1, .25)); b.keys('Claw', [(0, st, 's'), (16, c1, 's'), (21, sw(c1, chest=(.02, 0, .70)), 's'), (30, c2, 'i'), (37, sw(c2, chest=(.24, 0, -.74)), 'o'), (64, st, 's')]); wind['Claw'] = lambda f: (.25*bump(f, 32, 10), -.30*bump(f, 18, 8)+.35*bump(f, 34, 10))
    lg = dict(hip=(0, .7, -.3), chest=(-.20, 0, .04), head=(-.34, .04, 0), l=(4.6, -4.2, -1.2), lp=(1, .4, -.8)); b.keys('Laugh', [(0, st, 's'), (22, sw(st, chest=(.20, 0, 0), head=(.24, 0, 0), hip=(0, 0, -.7)), 's'), (46, lg, 's'), (126, lg, 's'), (156, st, 's')], lambda f, q: (lambda e, h: dict(hip=(q['hip'][0], q['hip'][1], q['hip'][2]+.14*e*h), chest=(q['chest'][0]+.045*e*h, 0, .03*e*sin(f*.17)), head=(q['head'][0]-.05*e*h, q['head'][1]+.04*e*sin(f*.16), q['head'][2]), l=tuple(V(q['l'])+V((0, 0, .25*e*h)))))(step(30, 50, f)*(1-step(116, 136, f)), sin(f*.46))); wind['Laugh'] = lambda f: (.20*step(20, 50, f)*(1-step(120, 150, f)), .18*step(20, 50, f)*(1-step(120, 150, f))+.04*sin(f*.3)*step(30, 50, f)*(1-step(116, 136, f)))
    hi = dict(hip=(.3, 1.8, -.9), chest=(-.28, .05, .20), head=(.28, 0, -.16), l=b.l(2.4, -3.2, 3.0), g=tuple(V(G0)+V((-1.0, .8, 1.2))), d=(-.42, .15, .90), fr=(-X0, -.9, .5, -.1, -.3)); b.keys('Hit', [(0, st, 's'), (6, hi, 'o'), (13, sw(hi, hip=(.3, 1.9, -1.2)), 's'), (36, st, 's')]); wind['Hit'] = lambda f: (-.35*bump(f, 8, 6), .2*bump(f, 9, 7))
    # he turns into his cloak and is gone; the game puts him down elsewhere and plays Appear
    cu = dict(hip=(0, 0, -1.2), chest=(.24, 0, .20), head=(.20, 0, 0), l=(-4.6, -5.0, -1.2), lp=(1, -.3, -.4), g=tuple(V(G0)+V((3.0, .2, .8))), d=(.0, .0, 1)); tele = lambda q: T(V((0, 0, 2.2*q)))@rz(-5.2*q*q)@M.Diagonal((max(.02, 1-q), max(.02, 1-q), 1+.9*q*(1-q)*2-.25*q, 1)); b.keys('Vanish', [(0, st, 's'), (16, sw(cu, hip=(0, 0, -1.6)), 's'), (44, cu, 's')]); post['Vanish'] = lambda f: tele(step(12, 43, f)); wind['Vanish'] = lambda f: (.7*step(14, 34, f), .9*step(14, 34, f)); b.keys('Appear', [(0, cu, 's'), (26, sw(cu, hip=(0, 0, -1.4)), 's'), (60, st, 's')]); post['Appear'] = lambda f: tele(1-step(1, 28, f)); wind['Appear'] = lambda f: (.7*(1-step(20, 50, f)), .9*(1-step(20, 50, f)))
    kn = dict(hip=(.1, .4, -8.6), hipr=(.10, 0, 0), chest=(.42, 0, -.10), head=(.34, 0, .06), l=(3.0, -6.4, -6.0), lp=(1, .4, 0), g=(-1.9, -5.6, 5.4), d=(-.10, .06, 1), fl=(X0, -4.6, 0, .1, 0), fr=(-X0, 6.0, 0, -.05, .85), knee=(.1, -1, -.2)); b.keys('Down', [(0, st, 's'), (12, sw(hi, hip=(.3, 1.4, -1.0)), 'o'), (46, kn, 'i'), (54, sw(kn, hip=(.1, .4, -8.9), chest=(.50, 0, -.10)), 'o'), (130, sw(kn, head=(.42, 0, .06)), 's')]); wind['Down'] = lambda f: (.35*bump(f, 40, 12)+.10*step(44, 60, f), .25*bump(f, 40, 12)); lids['Down'] = lambda f: .6*step(60, 110, f)
    b.lift = ['Slam', 'Cast', 'Down']; b.lift_weapon = False; b.ship(name, ('Hips',), marks=dict(ground_units_per_second=17.0/64*60, cast_at=94/60, slam_at=40/60, claw_at=28/60, gone_at=43/60))
MOTION['Demon_King'] = demon


# ---- the assassin ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def runner(name, k):
    man, obs = prepare(name, **k)
    for g in man.vertex_groups: g.name = {'Shoe1': 'Foot1', 'Shoe-1': 'Foot-1'}.get(g.name, g.name)
    j = joints(); hz, wz, nz = [place(JT[q]).z for q in ('hips', 'waist', 'neck')]
    def skin(g, p):
        n = '.R' if '-1' in g or g.endswith('.R') else '.L'; side = '.L' if p.x > 0 else '.R'
        if g == 'Lids': return {'Lids': 1}
        if g in ('Head', 'Face', 'Hair', 'Ear', 'Nose'): return {'Head': 1}
        if g == 'Neck': h = step(nz-.5, nz+1, p.z); return {'Chest': 1-h, 'Head': h}
        if g in ('Shirt', 'Vest'):
            w = head_trunk('', p, wz-1.6, wz+1.6, 99, j['arm']['.L'][0].x, .32); a = .5*step(hz+.3, hz-1.6, p.z) if g == 'Vest' else 0; r = step(-1.4, 1.4, p.x); return {**{b_: x*(1-a) for b_, x in w.items()}, 'Thigh.L': a*r, 'Thigh.R': a*(1-r)}
        if g == 'Belt': return {'Hips': 1}
        if g == 'Pack': q = step(1.4, 3.0, p.y); return {'Chest': 1-q, 'Pack': q}
        if g in ('Grip', 'Metal_Guard', 'Metal_Blade'): return {'Hand'+side: 1}
        if g == 'Hips': a = .55*step(hz-.2, hz-1.8, p.z); r = step(-1, 1, p.x); return {'Hips': 1-a, 'Thigh.L': a*r, 'Thigh.R': a*(1-r)}
        S, E, W = j['arm'][n]
        if g.startswith('Hand'): return {'Hand'+n: 1}
        if g.startswith('Glove'): q = step(.72, .98, along(p, E, W)); return {'Fore'+n: 1-.8*q, 'Hand'+n: .8*q}
        if g.startswith(('Sleeve', 'Arm')): return limb(p, S, E, W, 'Upper'+n, 'Fore'+n, 1.0, ('Chest', -.28, .18))
        H, K, A = j['legs'][n]
        if g.startswith('Breeches'): w = limb(p, H, K, A, 'Thigh'+n, 'Shin'+n, 1.0); a = .6*step(H.z-.9, H.z+.8, p.z); return {'Hips': a, 'Thigh'+n: w['Thigh'+n]*(1-a), 'Shin'+n: w['Shin'+n]*(1-a)}
        if g.startswith(('Cuff', 'Shin')): return {'Shin'+n: 1}
        q = step(A.z+.7, A.z+2.0, p.z); return {'Foot'+n: 1-q, 'Shin'+n: q}
    b = Body(name, man, obs, skin, [('Lids', V((0, -3, 28)), V((0, -4, 28)), 'Head'), ('Pack', *JT['pack'], 'Chest')], sole=.7, warn=.9); base = b.base; X0 = b.r.BASE['fl'][0]; lid = JT['lid']*PLACE['k']; lids, pk, post = {}, {}, {}
    def more(m, clip, f):
        m['Lids'] = m['Head']@T(lid*(lids[clip](f) if clip in lids else 0)); b.child(m, 'Pack', 'Chest', rx(pk[clip](f) if clip in pk else .015*sin(f*.1)))
        if clip in post: G = post[clip](f); m = {q: G@x for q, x in m.items()}
        return m
    b.more = more; st = dict(hip=(.1, .3, -2.2), hipr=(.10, 0, -.18), chest=(.30, 0, -.14), head=(-.46, 0, .30), l=(3.6, -4.2, -4.0), lp=(1, .9, -.3), r=(-2.8, -4.6, -2.8), rp=(-1, .8, -.3), fl=(X0+.6, -2.2, 0, .15, 0), fr=(-X0-.5, 2.2, 0, -.45, .18))
    base.update(st)
    def stand(f):                                          # crouched and ready, never quite still: shifts his weight, the blades circle
        a = tau*f/160; h = sin(2*a); return dict(base, hip=(.1+.45*sin(a), .3+.25*cos(a), -2.3-.22*h), hipr=(.10, .03*sin(a), -.18+.05*sin(a)), chest=(.31-.03*h, -.04*sin(a), -.14-.06*sin(a)), head=(-.47+.02*h, .05*sin(a), .30+.08*sin(a+.7)), l=(3.6+.35*sin(2*a), -4.2+.35*cos(2*a), -4.0+.3*h), r=(-2.8-.35*cos(2*a), -4.6+.35*sin(2*a), -2.8+.35*h))
    lids['Stand'] = lambda f: blinks(f % 160, (104,)); b.add('Stand', 160, stand)
    def walk(f, N=62, G=12.5):                             # stalks: low, long soft steps, toes first
        a = tau*f/N; return dict(base, hip=(-.30*cos(a), 0, -2.6+.16*cos(2*a)), hipr=(.14, .03*cos(a), .16*cos(a)), chest=(.36, -.04*cos(a), -.24*cos(a)), head=(-.58, .03*cos(a), .10*cos(a)), fl=gait(f, N, G, 0, .62, 2.1, X0-.5, -.10, .45), fr=gait(f, N, G, .5, .62, 2.1, -X0+.5, -.10, .45), l=(3.4, -3.4+1.4*cos(a+pi)*-1, -4.2), r=(-3.4, -3.4-1.4*cos(a+pi)*-1, -4.2))
    b.add('Walk', 62, lambda f: walk(f % 62))
    def run(f, N=30, G=25.0):                              # the drawing: knee high, shin thrown back, blades down and out
        a = tau*f/N; u = lambda ph: (f/N-ph) % 1; fly = .9*abs(sin(a+.55))**1.3
        def foot(ph, x): u_ = u(ph); g = list(gait(f, N, G, ph, .34, 5.2, x, .10, .95)); s_ = (u_-.34)/.66; g[4] += .55*sin(pi*max(0, s_))**2 if u_ > .34 else 0; g[2] += fly*.5 if u_ > .34 else 0; return tuple(g)
        return dict(base, hip=(-.16*cos(a), -.2, -1.15+fly), hipr=(.22, .03*cos(a), .22*cos(a)), chest=(.42, -.05*cos(a), -.38*cos(a)), head=(-.70, .04*cos(a), .16*cos(a)), fl=foot(0, X0-.7), fr=foot(.5, -X0+.7), l=(3.6, -1.6+4.3*cos(a), -2.6-1.3*cos(a)), lp=(1, 1, .2), r=(-3.6, -1.6-4.3*cos(a), -2.6+1.3*cos(a)), rp=(-1, 1, .2))
    pk['Run'] = lambda f: .07*sin(2*tau*f/30-.6); b.add('Run', 30, lambda f: run(f % 30))
    # right blade across, left blade after it, both crossed out again
    a1 = sw(st, hip=(.2, .6, -2.0), hipr=(.05, 0, -.45), chest=(.18, 0, -.62), head=(-.18, 0, .72), r=(-6.2, 1.2, 1.6), rp=(-.5, 1, -.2), l=(2.6, -5.0, -3.2)); a2 = sw(st, hip=(-.1, -1.8, -2.7), hipr=(.12, 0, .30), chest=(.38, 0, .50), head=(-.34, 0, -.52), r=(4.2, -6.4, -3.0), rp=(-1, -.2, -.5), l=(6.2, 1.4, 1.4), lp=(.5, 1, -.2), fl=(X0+.6, 2.2, 0, .2, .3), fr=(-X0-.3, -3.8, 0, -.1, 0)); a3 = sw(a2, hip=(.1, -2.4, -2.8), hipr=(.12, 0, -.28), chest=(.40, 0, -.50), head=(-.34, 0, .50), l=(-4.2, -6.4, -3.0), lp=(1, -.2, -.5), r=(-6.2, 1.2, -1.2), rp=(-.5, 1, 0))
    b.keys('Attack', [(0, st, 's'), (9, a1, 's'), (16, a2, 'i'), (19, sw(a2, chest=(.38, 0, .58)), 'o'), (27, a3, 'i'), (32, sw(a3, chest=(.40, 0, -.60)), 'o'), (54, st, 's')])
    # whirl: once round himself, both blades level
    wh = sw(st, hip=(0, 0, -1.9), hipr=(.04, 0, 0), chest=(.10, 0, 0), head=(-.10, 0, .3), l=(6.6, -1.6, .0), lp=(.3, 1, 0), r=(-6.6, -1.6, .0), rp=(-.3, 1, 0), fl=(1.3, -.4, 0, .1, .4), fr=(-1.6, 1.2, 1.8, -.2, .8)); b.keys('Spin', [(0, st, 's'), (10, sw(a1, l=(-2.2, -5.2, -1.6)), 's'), (18, wh, 's'), (38, wh, 's'), (60, st, 's')]); post['Spin'] = lambda f: rz(-2*tau*(step(9, 42, f) if f < 42 else 1))
    # leaps on his prey: both blades over the head, down with the landing
    cr = sw(st, hip=(0, .8, -5.2), hipr=(.25, 0, 0), chest=(.55, 0, 0), head=(-.62, 0, 0), l=(3.6, 2.6, -3.0), r=(-3.6, 2.6, -3.0), fl=(X0+.3, -.6, 0, .2, .1), fr=(-X0-.3, .8, 0, -.2, .3)); tp = sw(st, hip=(0, 0, 8.6), hipr=(-.08, 0, 0), chest=(-.16, 0, 0), head=(-.10, 0, 0), l=(2.0, -1.0, 6.4), lp=(1, .6, 0), r=(-2.0, -1.0, 6.4), rp=(-1, .6, 0), fl=(X0, 2.6, 8.0, .1, 1.0), fr=(-X0, -1.6, 9.6, -.1, .5)); ln = sw(st, hip=(0, -1.0, -5.6), hipr=(.28, 0, 0), chest=(.66, 0, 0), head=(-.66, 0, 0), l=(1.8, -6.4, -4.4), r=(-1.8, -6.4, -4.4), fl=(X0+.5, 1.8, 0, .2, .5), fr=(-X0-.4, -3.2, 0, -.15, 0))
    b.keys('Leap', [(0, st, 's'), (13, cr, 's'), (30, tp, 'o'), (35, sw(tp, hip=(0, -.2, 8.9), chest=(-.20, 0, 0)), 's'), (47, ln, 'i'), (58, sw(ln, hip=(0, -1.0, -5.9)), 'o'), (82, st, 's')])
    # back flip out of reach
    cr2 = sw(cr, hip=(0, .3, -4.4), chest=(.30, 0, 0), head=(-.30, 0, 0)); tu = sw(st, hip=(0, 0, 0), hipr=(0, 0, 0), chest=(.55, 0, 0), head=(.25, 0, 0), l=(4.2, -4.6, -4.0), r=(-4.2, -4.6, -4.0), fl=(X0-.3, -4.6, 8.4, 0, .3), fr=(-X0+.3, -4.6, 8.4, 0, .3)); ce = V((0, 0, 15.0)); b.keys('Dodge', [(0, st, 's'), (9, cr2, 's'), (16, sw(st, hip=(0, .4, .2), chest=(-.20, 0, 0), head=(-.1, 0, 0), l=(3.4, -3.0, 4.4), r=(-3.4, -3.0, 4.4), fl=(X0, 0, .2, 0, .8), fr=(-X0, 0, .2, 0, .8)), 'o'), (24, tu, 's'), (32, tu, 's'), (42, sw(cr2, hip=(0, 0, -4.8)), 's'), (62, st, 's')]); post['Dodge'] = lambda f: T(V((0, 11*step(13, 42, f), 7.5*sin(pi*min(1, max(0, (f-14)/27))))))@pivot(ce, rx(-tau*step(14, 41, f)))
    be = sw(st, hip=(.3, .2, -1.0), hipr=(0, 0, .10), chest=(.06, .05, .20), head=(-.06, .10, -.14), r=(-1.4, -7.6, .6), rp=(-1, .2, -.5), l=(4.6, 1.0, -4.2)); b.keys('Threat', [(0, st, 's'), (18, be, 's'), (74, be, 's'), (98, st, 's')], lambda f, q: (lambda e: dict(r=(q['r'][0]+1.0*e*sin(f*.20), q['r'][1]+.2*e*cos(f*.2), q['r'][2]+.35*e*sin(f*.40)), head=(q['head'][0]+.05*e*sin(f*.20), q['head'][1]+.10*e*sin(f*.10), q['head'][2])))(step(16, 26, f)*(1-step(68, 80, f))))
    hi = sw(st, hip=(.3, 2.0, -1.6), hipr=(-.06, 0, .1), chest=(-.26, .08, .24), head=(.24, .05, -.10), l=(5.4, -2.6, 1.2), r=(-5.0, -3.0, 1.0), fr=(-X0-.5, 3.4, 0, -.3, .3), fl=(X0+.6, -1.2, .6, .1, -.3)); b.keys('Hit', [(0, st, 's'), (5, hi, 'o'), (10, sw(hi, hip=(.3, 2.1, -1.9)), 's'), (28, st, 's')])
    fa = sw(st, hip=(0, 2.0, -11.0), hipr=(-1.35, 0, .1), chest=(-.10, .05, .15), head=(.10, .2, .3), l=(6.2, 1.2, 1.8), lp=(0, 1, .4), r=(-6.2, 1.2, -.6), rp=(0, 1, .4), fl=(X0+1.2, -9.5, 0, .4, -.9), fr=(-X0-1.0, -7.0, 0, -.3, -.2)); b.keys('Down', [(0, st, 's'), (7, hi, 'o'), (16, sw(hi, hip=(0, 2.6, -4.6), hipr=(-.5, 0, .1), fl=(X0+1, -4.5, 1.2, .2, -.5), fr=(-X0-.8, -2.6, 0, -.2, 0)), 's'), (28, fa, 'i'), (33, sw(fa, hip=(0, 2.0, -10.4)), 'o'), (38, fa, 'i'), (90, fa, 's')]); lids['Down'] = lambda f: step(36, 60, f)
    b.lift = ['Down']; b.ship(name, marks=dict(ground_units_per_second=12.5/62*60, run_units_per_second=25.0/30*60, hit_at=15/60, hit2_at=26/60, leap_at=47/60, spin_from=12/60, spin_to=40/60))
MOTION['Dagger_Runner'] = runner
