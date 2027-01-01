"""ice_princess.py - the PRINCESS FROZEN IN ICE, 'where the crystal is' (user 2027-01-01), after the official drawing: asleep on her feet, head bowed, hands folded before her, long straight hair, long ears with a drop, dress wrapped
aslant with a loose fold over shoulders and breast, band on the left upper arm, bangles on the left wrist, bare legs.  The block of ice is a part of its own (object Ice, see-through; Ice_Lines = its edges and cracks, Ice_Foot = the rough
foot), she is a whole figure inside it: the ice can melt or burst later.  Colours are ours (the drawing has none).   blender -b -P recipes/drawn/ice_princess.py -- --preview"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *
import peoplekit as pe
SKIN = dict(skin='f3cfb4', warm='e2a28c', shade='b98471', deep='6b3a34'); HA, HAL, HAD = 'd8b25c', 'f0d48c', 'a47c34'; DR, DRL, DRD = 'e4e6f2', 'f6f7fc', 'a9b0cf'; GOLD, RED = 'd9a13a', '3f9fc4'
start()
# ---- head in the heights of the kit, asleep ------------------------------------------------------------------------------------------
pe.people(**SKIN, skull=pe.WOMAN, lean=.15, wide=.93)
pe.head(None, None, 'fine', 'calm', 'cf7f78', None, None, 1.35, .72, side=.02) if False else None
EYE = pe.eye; pe.eye = lambda s, **k: None
pe.head({}, dict(tint=HAD, z=27.15, r=.13, inner=-.02, outer=-.05, arch=.42), 'fine', 'calm', 'cc7c78', None, None, 1.35, .72, side=.0); pe.eye = EYE
H = Hair(pe.clay.tree, 4); f = lambda x, z, d=0.: pe.clay.tree.ray_cast(V((x, -30, z)), Y)[0]-Y*d
group('Face')
for s in sides:                                            # closed lids: a soft ball under the skin, lashes along its lower edge
    grid = []
    for i in range(17):
        u = i/16; row = []
        for j in range(9): v = j/8; x = .85+2.25*u; z = 25.45+.20*u-.52*sin(pi*u)**.8+(1.02*sin(pi*u)**.7)*v; row.append(f(s*x, z, .03+.20*sin(pi*u)**.8*sin(pi*(v*.85+.1))))
        grid.append(row)
    patch(SKIN['skin'], grid if s > 0 else grid[::-1], lambda a, b: 1-.10*b)
    low = lambda u: (.85+2.25*u, 25.45+.20*u-.52*sin(pi*u)**.8); line('4a2a20', [(*f(s*low(u)[0], low(u)[1], .09), r) for u, r in ((0, 0), (.15, .05), (.5, .085), (.85, .10), (1, .07))]+[(*(f(s*3.15, 25.66, .09)+V((s*.35, .1, -.10))), 0)], Y, 7, 3)
    for u in (.35, .55, .72, .88): p = f(s*low(u)[0], low(u)[1], .10); line('4a2a20', [(*p, .035), (*(p+V((s*(.06+.22*u), -.16, -.20))), .025), (*(p+V((s*(.10+.34*u), -.18, -.26))), 0)], Y, 5, 2)
    line(SKIN['shade'], [(*f(s*(.95+2.0*u), 26.05+.30*sin(pi*u)+.12*u, .02), r) for u, r in ((0, 0), (.4, .04), (1, 0))], Y, 6, 3)
group('Ear')
for s in sides:                                            # the ears of Nigel's people: a leaf with a rosy inside
    limb(SKIN['skin'], [(s*3.9, -.3, 24.8, .55), (s*4.2, -.2, 25.2, .62)], 12); line(SKIN['skin'], [(s*3.7, -.5, 24.3, 0), (s*4.5, -.4, 25.1, .95, .36), (s*5.9, .1, 26.7, .88, .30), (s*7.3, .7, 28.6, .46, .20), (s*8.3, 1.2, 30.1, 0)], V((.72*s, 0, -.69)), 14, 4)
    line(SKIN['warm'], [(s*4.3, -.85, 25.0, 0), (s*5.7, -.36, 26.6, .46, .09), (s*7.0, .30, 28.3, .22, .07), (s*7.7, .75, 29.2, 0)], V((.72*s, 0, -.69)), 8, 3)
    q = V((s*4.35, -.75, 23.9)); group('Gem'); ring(GOLD, q, X, .30, .07, .07, 14, 6); line(GOLD, [(*(q-Z*.3), .06), (*(q-Z*1.0), .06)], X, 6, 1); egg(RED, q-Z*1.75, (.30, .30, .72), n=12, r=8, taper=.0) if False else line(RED, [(*(q-Z*.95), 0), (*(q-Z*1.7), .26), (*(q-Z*2.3), .36), (*(q-Z*2.75), 0)], X, 10, 3); group('Ear')
group('Hair'); H.cap(HA, lambda a: 36-step(25, 60, abs(a))*22-step(70, 130, abs(a))*40, .30)
for i, (a, z1, r) in enumerate(((-176, 4.0, 1.35), (-158, 2.5, 1.35), (-140, 3.8, 1.35), (-122, 6.0, 1.3), (176, 3.0, 1.35), (158, 2.0, 1.4), (140, 1.0, 1.4), (122, .5, 1.35))): H.hang(a, z1, r, (HAD, HA, HAD, HA)[i % 4], .45, (a*.1, 84), .7, .5, i*1.3, flat=.40)
for i, (a, z1, r, fl, tw) in enumerate(((-168, 1.0, 1.25, 1.3, 4), (-148, 3.0, 1.25, 1.5, -6), (-128, 6.0, 1.2, 1.6, -5), (-110, 9.0, 1.1, 1.3, 0), (168, 0.0, 1.3, 1.6, 8), (148, -3.0, 1.3, 2.6, -14), (130, -1.0, 1.25, 3.4, -20), (112, 4.5, 1.15, 3.2, -16), (100, 10.0, .9, 2.6, -14))): H.hang(a, z1, r, (HA, HAL, HA)[i % 3], .80, (a*.12, 85), fl, .7, i*1.9+1, flat=.34)
for i, (a, z1, r, tip) in enumerate(((-62, 14.5, .72, (0, -.5, 0)), (-76, 12.5, .85, (-.5, 0, 0)), (-92, 13.5, .95, (-.9, 0, 0)), (-50, 17.0, .55, (.3, -.6, 0)), (60, 15.5, .70, (0, -.6, 0)), (74, 13.5, .85, (.5, -.3, 0)), (90, 12.0, .95, (.9, 0, 0)))): H.hang(a, z1, r, (HA, HAL)[i % 2], .55, (a*.15, 76), .5, .35, i*1.1, flat=.38, tip=tip)
for x, z, r, c, root in ((-3.4, 24.6, .62, HA, (-8, 72)), (-2.5, 25.6, .55, HAL, (-6, 72)), (-1.5, 26.6, .5, HA, (-3, 72)), (-.5, 25.8, .46, HAL, (0, 72)), (.5, 26.9, .48, HA, (3, 72)), (1.5, 26.1, .5, HAL, (5, 72)), (2.5, 26.3, .52, HA, (8, 72)), (3.4, 24.8, .62, HAL, (10, 72))): H.fringe(x, z, r*1.45, c, root, .5, .28, bend=-.25 if x < 0 else .25, tip=(-.12 if x < 0 else .12, -.05, -.8))
move(0, M.Translation((0, -.85, 24.15))@M.Rotation(-.10, 4, 'Z')@M.Rotation(.05, 4, 'Y')@M.Rotation(.30, 4, 'X')@M.Scale(.62, 4)@M.Translation((0, 1.0, -21.0)))
co = sculpt.mesh.coords                                    # long hair hangs straight down and behind the back, whatever the head does
for i in range(len(co)):
    p = V(co[i]); k = step(23.5, 19, p.z); co[i] = p+V((0, k*max(0, (23.5-p.z))*.16*(1 if p.y > -.6 else -.25), 0))

# ---- body ----------------------------------------------------------------------------------------------------------------------------------
T = Trunk([(12.4, 0, .55, 2.35, 2.0), (13.6, 0, .55, 3.0, 2.45), (14.6, 0, .5, 3.0, 2.45), (16.0, 0, .35, 2.5, 2.05), (17.4, 0, .22, 2.05, 1.72), (18.6, 0, .15, 2.25, 1.85), (19.8, 0, .10, 2.62, 2.05), (20.9, 0, .10, 2.85, 2.02), (21.9, 0, .18, 2.95, 1.78), (22.7, 0, .28, 2.55, 1.45), (23.2, 0, .30, 1.55, 1.2), (23.8, 0, .25, 1.02, .98), (24.9, 0, -.1, .92, .92)], lambda x, z: .55*exp(-((abs(x)-1.10)/.85)**2-((z-20.35)/.9)**2))
group('Body'); T.skin(SKIN['skin'], 15.0)
for s in sides: line(SKIN['shade'], [(*T.at(s*.5, 22.35, .01), 0), (*T.at(s*.24, 22.2, .03), .04), (*T.at(s*.05, 22.0, .01), 0)], Y, 6, 3)
fd = furrows(3, 16, deep=.09, wide=.05, slant=.20, reach=(.4, 1.1))
group('Dress'); sheet(DR, lambda u, v: T.at(tau*v, 21.1+.25*cos(tau*v*2)-4.6*u, .10+fd(u, tau*v)), 34, 80, .14, loop=True, out=(0, .3, 18), tone=lambda u, v: .96+.9*fd(u, tau*v))
# skirt: wrapped, its edge runs from the right hip down to a point at her left knee
fk_ = furrows(5, 20, u=(0, .95), deep=.20, wide=.055, slant=.22, reach=(.35, 1.0)); hemz = lambda t: 9.9-3.5*(.5+.5*sin(t-.35))**1.3
def skirt(u, v):
    t = tau*v; z = 16.9+(hemz(t)-16.9)*u; k = max(0, (14-z)/7); x0, y0, w, h = T.row(max(z, 13.9)); w += .10+.12*k; h += .10+.25*k; d = fk_(u, t)*step(.05, .25, u)+.10*sin(5*t+2)*k; return V(((w+d)*sin(t), y0-(h+d)*cos(t), z))
group('Skirt'); S_ = sheet(DR, skirt, 46, 96, .16, loop=True, lining=DRD, out=(0, .4, 12), tone=lambda u, v: .95+.8*fk_(u, tau*v))
line(GOLD, [(*(skirt(1, j/48)+V((0, 0, .18))+V((sin(tau*j/48), -cos(tau*j/48), 0))*.05), .14, .09) for j in range(-1, 50)], Z, 7, 1)
def over(u, v):                                            # the cloth laid over it, aslant from her left hip to the right thigh
    t = -1.75+3.5*v; z = 16.7-(1.0+4.1*(1-v)**1.2)*u+.5*(v-.5); return skirt(min(1, (16.9-z)/(16.9-hemz(t))), (t/tau) % 1)+V((sin(t), -cos(t), 0))*(.26+.16*sin(pi*(u*3.2+v*.8))**2)
sheet(DRL, over, 22, 50, .12, out=(0, .4, 14), tone=lambda u, v: .90+.10*sin(pi*(u*3.2+v*.8))**2)
group('Sash'); fa = lambda u, t: .16*abs(sin(pi*(u*3.1+.5*sin(t+.8)+.1*sin(3*t))))**.7; sheet(DRD, lambda u, v: T.at(tau*v, 17.9-1.35*u+.25*sin(tau*v), .22+fa(u, tau*v)), 18, 70, .12, loop=True, out=(0, .3, 17), tone=lambda u, v: .86+1.0*fa(u, tau*v))
# loose fold round shoulders and breast, off the shoulders, deeper on her left arm
group('Fold'); SHO = {s: V((2.95*s, .22, 21.9)) for s in sides}
def fold_(u, v):
    t = tau*v; w, h = 3.65+.25*sin(t), 2.35; top = 22.25-.55*cos(t)**2*(1 if cos(t) > 0 else .4)-.35*sin(t); z = top-(2.0+.55*sin(t)+.25*cos(2*t))*u; b = V((w*sin(t)*(1+.05*u), .25-(h+T.bump(w*sin(t)*.7, 20.4)*max(0, cos(t))*u)*cos(t), z)); return b+V((sin(t), -cos(t), 0))*(.20+.30*abs(sin(pi*(u*2.6+.35*sin(t+.4)+.1*sin(3*t))))**.8)
sheet(DRL, fold_, 24, 90, .16, loop=True, lining=DRD, out=(0, .3, 21), tone=lambda u, v: .78+.24*abs(sin(pi*(u*2.6+.35*sin(tau*v+.4)+.1*sin(3*tau*v))))**.8)
# arms, hands folded before the belly, a little to her right
EL = {1: V((4.15, .55, 17.7)), -1: V((-3.95, .75, 17.8))}; WR = {1: V((1.15, -3.05, 17.3)), -1: V((-1.75, -2.85, 17.1))}; fo = {}
for s in sides:
    a, e, w = SHO[s], EL[s], WR[s]; u, fw = (e-a).normalized(), (w-e).normalized(); group('Arm%d' % s)
    with Skin(.10, 5, 1700): limb(SKIN['skin'], [(*(a+V((-.5*s, 0, .1))), .78), (*(a+u*.5), .88), (*(a+u*2), .78), (*(e-u*.4), .66), (*e, .66)], 18); limb(SKIN['skin'], [(*e, .66), (*(e+fw*1.0), .70), (*(e+fw*2.6), .58), (*w, .45)], 18, 3, Z)
    group('Gold%d' % s)
    if s > 0: [ring(GOLD, a+u*q, u, .92, .13, .10, 26, 8) for q in (1.95, 2.75)]; turned(GOLD, a+u*1.95, u, [(0, .84), (.05, .90), (.75, .88), (.8, .82)], 26); [ring(GOLD, w-fw*(.35+.30*i), fw, .55+.03*i, .09, .09, 20, 7) for i in range(4)]
    else: ring(GOLD, w-fw*.45, fw, .55, .12, .10, 20, 8)
m_ = (WR[1]+WR[-1])/2
hand(WR[-1], V((.72, -.62, .22)), V((.25, .55, .55)), -1, SKIN['skin'], .50, (.75, .8, .85, .9), (1, 1.1, .9), (.5, .25), .03, nail='f0b8a8', wrist=.85, tris=1500)
hand(WR[1], V((-.90, -.36, .10)), V((-.10, .80, -.35)), 1, SKIN['skin'], .50, (.85, .9, .95, 1.0), (1, 1.15, .9), (.35, .35), .02, nail='f0b8a8', wrist=.85, tris=1500)
# legs, bare feet hanging a little
for s in sides:
    h, k, a = V((1.5*s, .55, 13.4)), V((1.32*s+.05, -.25+.25*s, 7.6)), V((1.02*s, .55+.3*s, 2.0)); group('Leg%d' % s)
    with Skin(.12, 5, 2400):
        limb(SKIN['skin'], [(*h, 1.5), (*h.lerp(k, .5), 1.28), (*k, .96)], 20); limb(SKIN['skin'], [(*k, .96), (*(k.lerp(a, .28)+Y*.12), 1.0), (*k.lerp(a, .7), .72), (*a, .58)], 20); egg(SKIN['skin'], k+V((0, -.35, .1)), (.72, .6, .8), n=14, r=9)
        limb(SKIN['skin'], [(*(a+V((0, .30, -.35))), .58), (*(a+V((.05*s, -.7, -.95))), .62), (*(a+V((.12*s, -1.8, -1.55))), .60)], 16)
        for i in range(5): x = (-.52+.27*i)*(-s); limb(SKIN['skin'], [(*(a+V((.12*s+x*.8, -1.9, -1.60))), .26), (*(a+V((.14*s+x, -2.6+.07*i*i, -1.95))), (.27, .2, .19, .18, .17)[i])], 8, 2)

# ---- the ice ----------------------------------------------------------------------------------------------------------------------------------
def ice():
    import bmesh
    rnd = random.Random(21); px = .0655; cx = 262; zz = lambda y: (610-y)*px                     # outline of the drawing: (x, y) in its picture points
    L = [(240, 27), (172, 62), (108, 205), (118, 260), (96, 368), (118, 455), (103, 540), (132, 630), (190, 712), (240, 743)]; R = [(240, 27), (300, 58), (362, 92), (378, 130), (384, 240), (398, 330), (396, 440), (412, 512), (424, 612), (384, 690), (312, 738), (240, 743)]
    def edge(P, z): Q = sorted((zz(y), (x-cx)*px) for x, y in P); return float(np.interp(z, [q[0] for q in Q], [q[1] for q in Q]))
    bm = bmesh.new(); lv = [zz(27), zz(62), zz(130), zz(215), zz(300), zz(375), zz(460), zz(540), zz(625), zz(700), zz(743)]
    for i, z in enumerate(lv):
        a, b = edge(L, z), edge(R, z); c, w = (a+b)/2, max(.5, (b-a)/2); d = w*.78 if z > zz(62) else max(3.9, min(7.0, w*.80)); n = 7 if 0 < i < len(lv)-1 else 4; o = .35*i
        for j in range(n): t = tau*(j+.5*(i % 2))/n+rnd.uniform(-.10, .10); q = rnd.uniform(.95, 1.05); bm.verts.new((c+w*q*sin(t)*(1.04 if abs(sin(t)) > .8 else 1), .25-d*q*cos(t), z+rnd.uniform(-.35, .35)*(0 < i < len(lv)-1)))
    bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bmesh.ops.dissolve_limit(bm, angle_limit=.42, verts=bm.verts, edges=bm.edges); E = [(e.verts[0].co.copy(), e.verts[1].co.copy(), e.calc_face_angle(0)) for e in bm.edges]
    bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('Ice'); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new('Ice', me); bpy.context.collection.objects.link(ob)
    m = bpy.data.materials.new('Ice'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.36, .72, 1, 1); b.inputs['Alpha'].default_value = .16; b.inputs['Roughness'].default_value = .06; b.inputs['Emission Color'].default_value = (.35, .7, 1, 1); b.inputs['Emission Strength'].default_value = .0; m.surface_render_method = 'BLENDED'; m.use_backface_culling = True; me.materials.append(m); tree = solid_of([ob])
    group('Ice_Lines')
    for p, q, a in E:
        if a < .22 or (p-q).length < 1.2: continue
        n = ((p+q)/2-V((0, .2, 17))).normalized(); r = .05+.06*min(1, a); L_ = (p-q).length; face_ = (n.y < -.1 or min(p.y, q.y) < -2.5) and -3 < (p.z+q.z)/2 < 40           # before her only short strokes at the corners, as drawn
        if not face_ or abs((p.x+q.x)/2) > 6.5: line('eefaff', [(*p, 0), (*(p.lerp(q, .12)+n*.01), r), (*(p.lerp(q, .5)+n*.02), r*.7), (*(p.lerp(q, .88)+n*.01), r), (*q, 0)], X, 6, 2)
        else:
            for u, w in ((p, q), (q, p)):
                if u.y < 0 and abs(u.x) < 5 and 14 < u.z < 34: continue          # nothing before her face and breast
                k = min(.3, 2.6/L_)*rnd.uniform(.5, 1); line('eefaff', [(*u, 0), (*u.lerp(w, k*.3), r), (*u.lerp(w, k), 0)], X, 6, 2)
    for o, d, L_, sl in (((-6, -9, 26), (.1, 1, 0), 4.2, .8), ((5, -9, 30), (-.1, 1, 0), 3.4, -.9), ((-5.5, -9, 6), (.1, 1, 0), 3.6, .45), ((6, -9, 9), (-.1, 1, 0), 4.0, -.6), ((2, -9, -3), (0, 1, 0), 3.5, .3), ((-3, -9, 33), (0, 1, 0), 2.5, -.5)):          # cracks and glints on the faces
        P = []
        for k in range(6): h = tree.ray_cast(V(o)+V((L_*(k/5-.5)+.25*(-1)**k*.5, 0, L_*sl*(k/5-.5))), V(d).normalized())[0]; P.append(h)
        P = [p for p in P if p]; 
        if len(P) > 3: line('dff4ff', [(*p, 0 if i in (0, len(P)-1) else .05) for i, p in enumerate(P)], Y, 5, 1)
    group('Ice_Foot'); zb = zz(743)
    for i in range(17):                                    # rough foot: shards of ice that hold the block
        t = tau*i/17+rnd.uniform(-.12, .12); R_ = rnd.uniform(3.0, 5.6); p = V((-.2+R_*sin(t), .2-R_*.85*cos(t), zb-.9)); up = V((sin(t)*.55, -cos(t)*.5, 1)).normalized(); L_ = rnd.uniform(2.2, 5.0); r = rnd.uniform(.9, 1.5); u_ = fk.across(up); v_ = up.cross(u_); rows = []
        for h, k in ((0, 1), (.62, .92), (1, .10)): rows.append([sculpt.vertex(p+up*L_*h+(u_*cos(tau*j/5+i)+v_*sin(tau*j/5+i))*r*k, ('bfe6f7', '9fd3ec', 'd6f2fb')[i % 3], .8+.25*h) for j in range(5)])
        sculpt.mesh.surface(rows); sculpt.mesh.faces.append(tuple(rows[-1]))
    return ob
taken.append(ice())
done('Ice_Princess', [('v', 24, 4, 54, (0, 0, 22)), ('k', 22, 2, 15, (0, -1, 35.5)), ('a', 24, 6, 32, (0, 0, 26)), ('l', -40, 10, 54, (0, 0, 22)), ('r', 165, 12, 54, (0, 0, 22))], want=52000, metal={'Gold': (.7, .35), 'Gem': (.3, .25)})
