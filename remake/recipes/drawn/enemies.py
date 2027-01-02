"""enemies.py - six enemies after the official drawings (user 2027-01-01); four of them carry their Japanese names: Takeout (an eggshell on a ball of black hair with two great feet), Mud_Eel (doro-unagi, comes out of the mud), Mute (a horned
grub), Busy_Foot (a spider); without a name: Harpy_Drawn (hag with wings) and Pale_Wasp.  The harpies, worms .. of the game stay as they are.  Colours = the drawings.
blender -b -P recipes/drawn/enemies.py -- Takeout|Mud_Eel|Mute|Busy_Foot|Harpy_Drawn|Pale_Wasp [--preview]"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *


def takeout():
    SH, SHL, SHD, FUR, FURL, CR, CRD = 'd3dde6', 'eef4f8', '8d9dad', '131419', '2c2f3a', 'ead9b4', 'b89a68'; c = V((0, 0, 9.4)); R = 5.0; rn = random.Random(4)
    group('Fur'); egg(FUR, c, (R, R*.96, R*.92), n=26, r=16)
    for i in range(760):
        z = 1-2*(i+.5)/760; a = i*2.39996; q = V((sqrt(1-z*z)*sin(a), -sqrt(1-z*z)*cos(a), z)); q = (q+V((rn.uniform(-.08, .08), rn.uniform(-.08, .08), rn.uniform(-.08, .08)))).normalized()
        if q.z > .62: continue
        d = (q+V((rn.uniform(-.28, .28), rn.uniform(-.28, .28), rn.uniform(-.34, .12)))).normalized(); cone(FURL if i % 5 == 0 else FUR, c+V((q.x*R, q.y*R*.96, q.z*R*.92))*.96, d, rn.uniform(.22, .36), rn.uniform(1.2, 2.5), 4, a)
    for s in sides:                                        # two sparks deep in the hair
        p = c+V((s*1.75, -R*.96-.62, .95)); group('Glow%d' % s); egg('ffd84a', p, (.30, .24, .27), (0, 0, s*.3), 14, 9); egg('fffbe0', p-Y*.24, (.12, .08, .11), n=8, r=6)
    # the shell: pointed egg, broken all round below, one crack runs up from the edge
    group('Shell'); tj = torn(9, (.055, .12), 1.); Hz = 12.6
    def shell(u, v): t = tau*v; z0 = 9.5+2.7*(1-tj(v)); q = min(1, u)**1.25; z = c.z+Hz-(c.z+Hz-z0)*q; h = (z-10.2)/(c.z+Hz-10.2); r = 6.35*sqrt(max(0, 1-max(0, h)**2.05))*(1-.13*max(0, h))*(1-.05*max(0, -h)*6); return V((r*sin(t), -r*.97*cos(t), z))
    G = sheet(SH, lambda u, v: shell(.0002+.9998*u**1.35, v), 40, 120, .34, lining=SHD, loop=True, out=(0, 0, 12), tone=lambda u, v: .93+.07*sin(5*v+2*u)); P = [shell(u, v) for u, v in ((.98, .035), (.90, .022), (.83, .045), (.75, .030), (.66, .062), (.58, .058))]; line(SHD, [(*(p*1.0+V((p.x, p.y, 0)).normalized()*.03), 0 if i == 5 else .085*(1-i*.13)) for i, p in enumerate(P)], X, 5, 2)
    P = [shell(u, v) for u, v in ((.83, .045), (.79, .075), (.74, .080))]; line(SHD, [(*(p+V((p.x, p.y, 0)).normalized()*.03), (.05, .04, 0)[i]) for i, p in enumerate(P)], X, 5, 2)
    for z, a, r in ((15, -.9, .30), (13.6, .9, .22), (18, .5, .2), (12.9, -.35, .18), (16.5, 1.6, .26)): h = (z-10.2)/(c.z+Hz-10.2); rr = 6.35*sqrt(1-h**2.05)*(1-.13*h); egg(SHD, (rr*sin(a), -rr*.97*cos(a), z), (r, .05, r*.8), (0, 0, a), 10, 6)
    # two short thin legs with great bare FEET (user 2027-01-01: 'das sind Fuesse, keine Haende'), kicked out to both sides as he hops: round heel, arch, ball, five round toes
    def foot(ank, heel, d, up, L, s, w):
        d = V(d).normalized(); up = V(up); up = (up-d*up.dot(d)).normalized(); a = d.cross(up)*(-s); at = lambda x, y, z: V(heel)+d*x*L+a*y*w+up*z*w          # a = towards the big toe (inner side)
        with Skin(.15, 5, 2600):
            egg(CR, at(.02, 0, 0), (1.25*w, 1.2*w, 1.25*w), n=20, r=13); limb(CR, [(*V(ank), .92), (*at(.07, 0, .75), 1.0*w), (*at(.16, 0, .25), 1.10*w)], 16)
            limb(CR, [(*at(.0, 0, .05), 1.12*w), (*at(.25, .05, .32), .98*w), (*at(.48, .05, .22), 1.05*w), (*at(.66, .05, -.02), .95*w)], 20)
            for y in (-.95, -.3, .4, .95): egg(CR, at(.68, y, -.08), (.95*w, .78*w, .74*w), M((d, a, up)).transposed().to_euler(), 14, 9)          # broad ball of the foot
            for k, (y, x, r) in enumerate(((1.22, 1.04, .66), (.50, 1.07, .50), (-.12, 1.04, .47), (-.70, .98, .44), (-1.24, .89, .41))): limb(CR, [(*at(.72-.02*k, y*.95, -.02), r*w*1.02), (*at(x-.10, y*1.20, .18), r*w*.86), (*at(x, y*1.36, -.04), r*w*1.06)], 12, 3, up)
        for k, (y, x, r) in enumerate(((1.22, 1.04, .66), (.50, 1.07, .50), (-.12, 1.04, .47), (-.70, .98, .44), (-1.24, .89, .41))): n_ = (up+d*.35).normalized(); egg('fff3d6', at(x+.01, y*1.36, -.04)+n_*r*w*.96, (r*w*.58, r*w*.52, .10), M((a, n_.cross(a), n_)).transposed().to_euler(), 12, 7)
        for k in range(3): line(CRD, [(*(at(.16+.05*k, -.55, .92-.10*k)), 0), (*(at(.17+.05*k, 0, 1.24-.12*k)), .05), (*(at(.16+.05*k, .55, .92-.10*k)), 0)], d, 5, 3)                          # creases at the ankle
    if RIG:                                                # to walk he needs two feet that can STAND: both alike, leg into the top of the heel (the left one of the drawing is kicked up, its leg comes from the side of the sole; the clip Attack shows that kick)
        hp, an, d_, u_ = {}, {}, {}, {}
        for s in sides:
            hp[s], an[s], d_[s], u_[s] = c+V((s*3.4, -.9, -2.8)), V((s*5.6, -1.2, 4.6)), V((s*.34, -.94, 0)), V((0, 0, 1)); hl = an[s]-d_[s].normalized()*.2-Z*1.75
            group('Leg%d' % s); limb(CR, [(*hp[s], .80), (*(hp[s].lerp(an[s], .55)+V((s*.35, -.3, .25))), .84), (*an[s], .92)], 16, 4, Y); group('Foot%d' % s); foot(an[s], hl, d_[s], u_[s], 9.0, s, 1.45)
        JT.update(c=c, hip=hp, ank=an, toe=d_, up=u_)
    else:
        group('Leg-1'); limb(CR, [(*(c+V((-3.5, -1.2, -2.7))), .78), (*V((-5.2, -1.6, 5.3)), .80), (*V((-6.3, -1.8, 5.3)), .90)], 16, 4, Y); group('Foot-1'); foot(V((-6.3, -1.8, 5.3)), V((-7.2, -1.9, 3.9)), (-.74, -.22, .64), (.45, -.42, .78), 9.6, -1, 1.52)
        group('Leg1'); limb(CR, [(*(c+V((3.5, -1.2, -2.9))), .78), (*V((6.0, -1.5, 5.9)), .84), (*V((8.0, -1.8, 7.6)), .88)], 16, 4, Y); group('Foot1'); foot(V((8.0, -1.8, 7.6)), V((8.3, -1.6, 9.2)), (.66, -.24, -.71), (.72, -.35, .60), 8.6, 1, 1.42)
        JT.update(c=c, hip={-1: c+V((-3.5, -1.2, -2.7)), 1: c+V((3.5, -1.2, -2.9))}, ank={-1: V((-6.3, -1.8, 5.3)), 1: V((8.0, -1.8, 7.6))}, toe={-1: V((-.74, -.22, .64)), 1: V((.66, -.24, -.71))}, up={-1: V((.45, -.42, .78)), 1: V((.72, -.35, .60))})
    done('Takeout', [('v', 0, 6, 46, (0, 0, 11.5)), ('l', 40, 14, 40, (0, 0, 11.5)), ('r', 165, 14, 46, (0, 0, 11.5)), ('s', -70, 4, 36, (0, 0, 11.5))], ground=False, want=30000, height=None)


def mud_eel():
    SK, MUD, MUDL, MUDD, FIN, SPI, LIP, TOOTH = '3c4a66', '4a3520', '8a6a3c', '22180f', '7a4a9a', '1a1c26', 'c9bda4', 'f2ead2'; rn = random.Random(8); dye(SK, [(0, '18203a'), (.30, '34456a'), (.52, '5d6c88'), (.74, 'a79f92'), (1, 'd2c5ab')], lambda p, n, g: BEL(p, n))
    way = [(0, 3.2, -1.5, 7.0), (0, 3.6, 3.0, 6.6), (0, 4.4, 10.0, 6.1), (0, 4.9, 17.5, 5.8), (0, 3.8, 24.0, 5.6), (0, .2, 28.4, 5.3), (0, -5.2, 29.0, 5.0), (0, -10.2, 25.8, 4.7), (0, -13.6, 21.4, 4.6)]
    P = [V(q) for q in sculpt.spline([w[:3] for w in way], 8)]
    def BEL(p, n):                                         # the inner side of the bow is the belly
        i = min(range(len(P)), key=lambda k: (P[k]-p).length); d = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized(); inn = X.cross(d); q = (p-P[i]); q = (q-d*q.dot(d)); q = q.normalized() if q.length > .1 else n; b = q.dot(inn); return .30+.62*step(.05, .62, b)-.24*step(-.2, -.8, b)+.05*noise.noise(p*.35)
    group('Body')
    with Skin(.30, 6, 9000) as sk:
        limb(SK, way, 30, 5); hd = V((0, -15.2, 18.6))      # head: flat skull, blunt snout, heavy jaw hanging open
        egg(SK, hd+V((0, .6, .6)), (4.7, 5.0, 4.0), (.55, 0, 0), 28, 18); egg(SK, hd+V((0, -4.0, -1.6)), (4.0, 3.9, 2.7), (.45, 0, 0), 26, 16); egg(SK, hd+V((0, -6.3, -2.4)), (3.2, 2.0, 2.0), (.4, 0, 0), 22, 14)
        for s in sides: limb(SK, [(*(hd+V((s*3.0, 1.5, -3.2))), 2.6), (*(hd+V((s*3.2, -2.8, -5.8))), 2.0), (*(hd+V((s*2.9, -7.4, -6.9))), 1.6)], 18); egg(SK, hd+V((s*3.3, -2.6, 1.6)), (1.9, 2.1, 1.9), n=18, r=12); egg(SK, hd+V((s*1.0, -7.9, -1.5)), (.75, .8, .6), n=12, r=8)
        limb(SK, [(*(hd+V((-2.9, -7.4, -6.9))), 1.6), (*(hd+V((0, -10.2, -6.9))), 1.9), (*(hd+V((2.9, -7.4, -6.9))), 1.6)], 18); egg(SK, hd+V((0, -9.4, -7.6)), (2.6, 2.1, 1.5), n=18, r=12); egg(SK, hd+V((0, -3.0, -6.6)), (3.0, 3.4, 1.4), (.35, 0, 0), 20, 12)
    f = lambda x, z: sk.tree.ray_cast(V((x, -45, z)), Y)[0]
    group('Mouth'); egg('3a1216', hd+V((0, -5.0, -4.7)), (3.5, 5.0, 1.5), (.16, 0, 0), 22, 14); line('b5646a', [(*(hd+V((0, -1.2, -5.0))), 0), (*(hd+V((0, -4.6, -5.2))), 1.6, .5), (*(hd+V((0, -7.6, -5.0))), 1.2, .4), (*(hd+V((0, -8.8, -4.8))), 0)], X, 14, 3)
    for up in (1, 0):                                      # lips with crooked teeth; the lower jaw stands far out before the upper one (user 2027-01-01), its long teeth stick up outside the upper lip
        group('UpperLip' if up else 'LowerLip'); C_ = [hd+(V((3.7*sin(a), -2.2-5.4*max(0, cos(a))**.8, -3.0-.9*cos(a))) if up else V((4.15*sin(a), -2.4-9.2*max(0, cos(a))**.75, -5.9+.75*max(0, cos(a))+.5*abs(sin(a))))) for a in np.linspace(-1.5, 1.5, 19)]; line(LIP, [(*C_[0], 0)]+[(*p, .52 if up else .72) for p in C_[1:-1]]+[(*C_[-1], 0)], Z, 12, 3)
        for i in range(15):
            p = C_[2+i]
            if up: L = rn.uniform(.8, 1.3)*(1.5 if i in (3, 11) else 1); spike(TOOTH, p+V((0, .1, -.2)), V((rn.uniform(-.2, .2), -.05, -1)), .34, L, 8)
            else: big = {2: 1.5, 4: 2.3, 6: 1.6, 8: 2.6, 10: 1.9, 12: 2.4}.get(i, .9); spike(TOOTH, p+V((0, .05, .25)), V((rn.uniform(-.35, .35), -.30 if big > 1.4 else -.05, 1)), .34+.10*(big > 1.4), 1.15*big, 9, bend=V((rn.uniform(-.25, .25), .3, 0)))
    for s in sides:                                        # staring fish eyes
        c = hd+V((s*3.6, -3.2, 2.0)); o = V((s*.72, -.66, .22)).normalized(); group('Eye%d' % s); egg('e9eef0', c+o*.55, (1.75, 1.75, 1.75), n=24, r=16); m = o.to_track_quat('Y', 'Z').to_euler(); [egg(t, c+o*(.55+1.75-d), (r, .22, r), m, 20, 8) for t, r, d in (('8fa6b8', .95, .13), ('c9dbe6', .72, .03), ('12141c', .40, -.06))]; egg('ffffff', c+o*2.45+V((-.25, -.1, .35)), (.18, .12, .18), n=8, r=6); ring(SPI, c+o*.95, o, 1.72, .20, .22, 30, 8)
        line(SPI, [(*(sk.tree.find_nearest(hd+V((s*4.3, 3.0, -1.0+k)))[0]), .12) for k in (0, -1.3, -2.6)], X, 6, 3)
    group('Fin')                                           # purple sail on the neck, stretched over black rays
    root = [V((0, y, z)) for y, z in ((-13.6, 26.0), (-11.0, 29.3), (-8.0, 32.2), (-4.6, 33.9), (-1.0, 34.0))]; tip = [V((0, y, z)) for y, z in ((-15.0, 31.5), (-12.3, 35.2), (-8.6, 37.6), (-4.0, 38.0), (.6, 36.4))]
    for a, b in zip(root, tip): d = b-a; line(SPI, [(*(a-d*.25), .55), (*a, .50), (*a.lerp(b, .55), .30), (*(b+d*.14), 0)], X, 9, 3)
    def sail(u, v): q = v*4; i = min(3, int(q)); k = q-i; a, b = root[i].lerp(root[i+1], k), tip[i].lerp(tip[i+1], k); return a.lerp(b, 1-u*1.1)-V((0, 0, 1))*1.5*sin(pi*k)*(1-u)*.9+X*.25*sin(pi*k)
    sheet(FIN, sail, 12, 40, .16, out=(9, -7, 32), tone=lambda u, v: .78+.22*abs(cos(4*pi*v)))
    # old scars, a sword and an arrow that stuck in his back
    group('Scars')
    for k in range(6): z = 23.5-.9*k; h = sk.tree.ray_cast(V((20, -1.6-.55*k*0+.3*k, z+2.5)), -X)[0]; h and line(SPI, [(*(h+V((.04, -.9, .15))), 0), (*(h+V((.10, 0, 0))), .09), (*(h+V((.04, .9, -.1))), 0)], Z, 5, 3)
    def stuck(o, d, kind):
        d = V(d).normalized(); h, n, _, _ = sk.tree.ray_cast(V(o)+d*25, -d); u = fk.across(d)
        if kind: group('Metal_Sword'); blade('bcc4cc', 'eef2f5', [h+d*3.4, h+d*1.6, h-d*2.5], u, .62, .16, .95); egg('c9a24a', h+d*3.5, (.3, .3, .3)); line('c9a24a', [(*(h+d*3.5-u*1.9), 0), (*(h+d*3.5-u*1.6), .28), (*(h+d*3.5+u*1.6), .28), (*(h+d*3.5+u*1.9), 0)], d, 9, 2); group('Grip'); limb('5a3a22', [(*(h+d*3.6), .34), (*(h+d*6.6), .32)], 12); [ring('8a6238', h+d*(4.0+.5*i), d, .35, .14, .08, 14, 6) for i in range(5)]; egg('c9a24a', h+d*7.0, (.5, .5, .5), n=12, r=8)
        else: group('Arrow'); limb('8a6a3c', [(*(h-d*1.5), .17), (*(h+d*5.6), .17)], 8); [sheet('d8d0bc', lambda p, q, a=a: h+d*(5.6-1.9*p)+(u*cos(a)+d.cross(u)*sin(a))*(.1+.75*q*(1-.4*p)), 3, 3, .06) for a in (0, 2.1, 4.2)]
        line('6e1a1a', [(*(h+d*.05), .45), (*(h+V((0, .1, -1.1))), .22), (*(h+V((0, 0, -2.3))), 0)], X, 7, 3)
    stuck((0, 4, 22), (.35, .85, .42), 1); stuck((0, 4.5, 16), (-.35, 1, .05), 0)
    # the mud: a pool in rings, a lump pushed up round the body, drops from the mouth
    group('Mud'); rows = []
    for r, z in ((0, .5), (4, .6), (6.4, 2.6), (7.6, 2.3), (9.0, .9), (10.6, 1.3), (12.0, .55), (13.8, .85), (15.4, .35), (17.0, .10), (17.4, -.1)): rows.append([sculpt.vertex(V(((r*(1+.07*sin(3*t+1)+.04*sin(7*t)))*sin(t)*1.0, 2.0-(r*(1+.07*sin(3*t+1)+.04*sin(7*t)))*1.05*cos(t), z+.16*sin(5*t+r))), MUD if 2 < r < 17.3 else MUDD, .85+.15*sin(r*2.2)) for t in (tau*j/72 for j in range(72))])
    sculpt.mesh.surface(rows)
    for a, r, L in ((-.5, 11.3, 1.2), (.9, 12.8, 1.0), (2.4, 11.0, 1.1), (-2.0, 13.0, .9), (.2, 15.2, .8)): line(MUDL, [(*V(((r+.3*sin(3*t))*sin(t), 2.0-(r+.3*sin(3*t))*1.05*cos(t), 1.12-.05*abs(r-11))), 0 if k in (0, 8) else .20, 0 if k in (0, 8) else .07) for k, t in enumerate(np.linspace(a-L/2, a+L/2, 9))], Z, 7, 2)
    group('Drip'); b = hd+V((.4, -9.6, -9.0)); line(MUDL, [(*(b+Z*1.2), 0), (*b, .75), (*(b-Z*2.0), .45), (*(b-Z*(b.z-2.2)), .30), (*(b-Z*(b.z-.9)), 1.0), (*(b-Z*(b.z-.2)), 0)], X, 12, 5); group('Mud'); ring(MUDL, V((b.x, b.y, .45)), Z, 1.9, .3, .25, 26, 8)
    group('Drops')
    for s, y in ((-1, -6.6), (1, -7.8)): q = hd+V((s*2.6, y, -8.3)); line(MUDL, [(*(q+Z*.8), 0), (*q, .4), (*(q-Z*1.5), .22), (*(q-Z*2.2), .34), (*(q-Z*2.7), 0)], X, 9, 4)
    for i in range(len(sculpt.mesh.coords)): q = V(sculpt.mesh.coords[i]); sculpt.mesh.coords[i] = V((q.x, q.y, max(q.z, -.1)))
    JT.update(neck=[V(q) for q in ((0, 3.4, 0), (0, 4.0, 7.0), (0, 4.8, 14.5), (0, 4.5, 21.5), (0, 1.6, 27.3), (0, -4.0, 29.3), (0, -9.4, 26.6), (0, -13.2, 21.8))], hd=hd, drip=b.copy())
    done('Mud_Eel', [('v', 62, 8, 62, (0, -5, 18)), ('k', 40, 4, 26, (0, -14, 19)), ('l', 10, 10, 54, (0, 0, 18)), ('r', 200, 14, 54, (0, 0, 18)), ('s', -100, 8, 62, (0, -5, 18))], want=52000, metal={'Metal_': (.8, .3)}, ground=False)


def mute():
    SK, SKL, HO, HOD, ME, BONE, TE = '6d7f96', 'b7c3ce', 'd9a7a0', 'a86f6c', '9a5242', 'bfb9b2', 'efe6d4'; rn = random.Random(3); dye(SK, [(0, '3a475c'), (.35, '64788f'), (.7, '93a5b6'), (1, 'c9d2d8')], lambda p, n, g: .42+.26*noise.noise(p*.30)+.30*step(.3, .95, n.z)-.34*step(0, -.8, n.z))
    seg = [(0, 0, 9.6, 10.4, 8.0), (.3, 9.8, 8.9, 8.9, 5.2), (1.0, 16.2, 8.7, 8.1, 4.6), (2.3, 22.0, 9.0, 7.3, 4.2), (4.3, 27.0, 9.6, 6.3, 3.7), (6.9, 30.6, 10.3, 5.2, 3.2), (9.6, 32.6, 10.9, 3.9, 2.6), (11.8, 33.2, 11.2, 2.5, 2.1)]          # the tail is bent aside and a little up
    group('Body')
    with Skin(.34, 5, 9500) as sk:
        for i, (x, y, z, r, d) in enumerate(seg): a = atan2(seg[min(i+1, 7)][0]-seg[max(i-1, 0)][0], seg[min(i+1, 7)][1]-seg[max(i-1, 0)][1]); egg(SK, (x, y, z), (r, d, min(r, z*1.02)*.97), (0, 0, -a), 34, 20)
        egg(SK, (0, -6.3, 7.6), (7.3, 3.6, 6.9), n=26, r=16)                                                   # thick lip round the head
        for s in sides: egg(SK, (s*6.2, -4.4, 3.8), (3.4, 3.6, 3.2), n=18, r=12); egg(SK, (s*4.4, -6.0, 12.5), (2.4, 2.4, 2.0), (0, 0, s*.4), 16, 10)
    hit = lambda o, d: sk.tree.ray_cast(V(o)+V(d).normalized()*40, -V(d).normalized())
    group('Fold')
    for r, y in ((5.9, -8.9), (6.9, -7.4)): line(SK, [(r*.94*sin(t), y+.5*cos(t)*.4, 6.6+r*.93*cos(t)*.95, .85, .55) for t in (tau*i/34 for i in range(-1, 36))], Y, 11, 1)
    # head pushed out of the lip: raw muscle over the skull, a bony face with a comb of teeth
    h = V((0, -11.6, 5.9)); group('Muscle')
    with Skin(.17, 4, 1700): egg(ME, h+V((0, .6, .8)), (4.6, 4.9, 4.2), (.25, 0, 0), 26, 16)
    mt = solid_ = None
    for i in range(17):                                    # strands that run together at the brow
        a = -1.75+3.5*i/16; P = []
        for k in range(7): u = k/6; q = V((sin(a)*cos(.25+1.35*u), -sin(.25+1.35*u)*.95+.15, cos(a)*cos(.25+1.35*u)+.18)); P.append(h+V((0, .6, .8))+V((q.x*4.75, q.y*5.0, q.z*4.35)))
        line(('b8705a', ME, 'c98a70')[i % 3], [(*p, 0 if k in (0, 6) else (.62, .44)[0]*(1-.55*abs(k/6-.35)), 0 if k in (0, 6) else .32) for k, p in enumerate(P)], V((cos(a), 0, -sin(a))), 8, 3)
    group('Skull')
    with Skin(.15, 4, 2600) as fc:
        egg(BONE, h+V((0, -3.2, -1.2)), (3.3, 2.9, 3.0), (.3, 0, 0), 24, 16); egg(BONE, h+V((0, -5.2, -2.6)), (2.5, 2.0, 1.8), (.35, 0, 0), 20, 13)
        for s in sides: egg(BONE, h+V((s*1.7, -4.6, .3)), (1.25, 1.3, 1.0), (0, 0, s*.4), 16, 10); limb(BONE, [(*(h+V((s*3.0, -1.5, -2.6))), 1.3), (*(h+V((s*2.7, -4.6, -4.2))), 1.0), (*(h+V((s*1.4, -6.3, -4.9))), .8)], 14)
    for s in sides:
        group('Eye%d' % s); q = fc.hit(h+V((s*1.55, -20, -.75)), Y)[0]; egg('1a1216', q+Y*.15, (1.05, .55, .62), (0, s*.55, 0), 18, 11); egg('ff7a2a', q-Y*.30+Z*.02, (.26, .16, .17), n=12, r=8); group('Skull'); line(BONE, [(*(q+V((-s*1.1, -.1, -.35))), 0), (*(q+V((-s*.55, -.55, .25))), .42, .36), (*(q+V((s*.35, -.55, .85))), .48, .40), (*(q+V((s*1.4, .1, 1.15))), 0)], Z, 10, 3)
        group('HeadHorn'); spike(HO, h+V((s*1.6, -5.2, .9)), V((s*.35, -.55, .75)), .62, 2.0, 12, bend=V((0, -.2, .3)))
        group('Mand%d' % s); blade(HO, 'f0cfc6', [h+V((s*3.3, -3.6, -3.4)), h+V((s*4.6, -6.0, -3.9)), h+V((s*4.1, -8.6, -4.7)), h+V((s*2.3, -9.9, -5.2))], Z, .85, .55, .45, 6)                                             # mandibles
    group('Teeth'); egg('2a0f12', h+V((0, -6.35, -3.9)), (2.1, .9, 1.25), n=16, r=10)
    for i in range(9): x = -1.9+.475*i; L = 2.9-.16*(i-4)**2*.6; q = h+V((x, -6.9+.16*abs(i-4)**1.4*.6, -2.9)); spike(TE, q, V((x*.05, -.18, -1)), .30, L, 8, bend=V((0, .25, 0))); i < 8 and spike(TE, h+V((x+.24, -6.5+.16*abs(i-3.5)**1.4*.6, -5.3)), V((0, -.2, 1)), .26, 1.7, 7)
    # horns: a wreath on the front, short ones along both sides
    group('Horns'); HN = [(.0, .62, 1.9, .95), (-.55, .45, 2.0, 1.0), (.55, .45, 2.0, 1.0), (-.95, .10, 2.4, 1.0), (.95, .10, 2.4, 1.0), (-1.25, .55, 2.9, 1.0), (1.25, .55, 2.9, 1.0), (-1.15, -.35, 3.0, 1.0), (1.15, -.35, 3.0, 1.0), (-.35, .95, 1.8, .85), (.4, .98, 1.8, .85)]
    for a, e, L, r in HN:
        d = V((sin(a)*cos(e), -cos(a)*cos(e), sin(e))); p, n, _, _ = hit((0, -1.0, 9.4), d); ring(SK, p+n*.05, n, r*.98, .42, .34, 20, 8); spike(HO, p, (n+d*.4+V((0, -.25, .15))).normalized(), r*.86, L*1.9, 14, bend=V((d.x*.6, -1.1, .5)))
    for i, (x, y, z, r, d) in enumerate(seg[1:6]):
        for s in sides:
            for e, L in ((-.32, 2.3), (.25, 1.5)):
                dd = V((s*cos(e), -.12, sin(e))); q = hit((x, y, z*.9), dd)
                if q[0]: spike(HO if e < 0 else HOD, q[0], (q[1]+V((s*.2, -.35, .05))).normalized(), .62-.05*i, L*1.5*(1-.08*i), 12, bend=V((0, -.9, .5)))
    group('Tail')                                          # pale ribs of the last rings
    for i in (5, 6, 7):
        x, y, z, r, d = seg[i]; a = atan2(seg[min(i+1, 7)][0]-seg[i-1][0], seg[min(i+1, 7)][1]-seg[i-1][1]); ax = V((sin(a), cos(a), .12)).normalized()
        for k in (-.4, .35): ring('d8dde0', V((x, y, z))+ax*d*k, ax, r*.99*sqrt(1-k*k)+.05, .34, .22, 34, 8, .97, Z)
    JT.update(seg=[V(q[:3]) for q in seg], r=[q[3] for q in seg], head=V((0, -7.6, 7.2)), mand={s: h+V((s*3.3, -3.6, -3.4)) for s in sides})
    done('Mute', [('v', 24, 24, 56, (4, 8, 8)), ('k', 8, 10, 22, (0, -12, 6.5)), ('l', 60, 14, 52, (3, 10, 8)), ('r', 160, 18, 52, (3, 12, 8)), ('s', -80, 8, 52, (3, 10, 8))], want=46000)


def busy_foot():
    BL, BLL, BLD, PA, PAD, EY, TE = '4d78bd', '8fb6e6', '27406e', 'cfc9b6', '8f8a74', 'c05a9a', 'f0ead6'; dye(BL, [(0, '20365f'), (.35, '456fb2'), (.7, '7fa8de'), (1, 'bcd6f4')], lambda p, n, g: .40+.34*step(.2, .95, n.z)-.30*step(0, -.8, n.z)+.10*noise.noise(p*.4)); rn = random.Random(2)
    # abdomen: a bulb of overlapping plates with thorns, waist, chest
    group('Body'); c = V((0, 9.6, 15.2)); ax = V((0, .90, .42)).normalized(); up = X.cross(ax)*-1; up = up if up.z > 0 else -up; pl = []
    for i in range(6):
        u = i/5; o = c+ax*(-6.6+2.55*i); r = (4.3, 6.2, 7.1, 6.9, 5.4, 3.1)[i]; r2 = (6.0, 7.0, 7.2, 6.0, 3.9, .7)[i]; prof = [(-.55, r*.80), (-.25, r*.97), (.1, r*1.02), (.9, r*.5+r2*.5+.12), (2.1, r2*.98), (2.9, r2*.90)]; turned(BL, o, ax, prof, 44, lambda k, t: .92+.08*sin(2*t), .94, up); pl.append((o, r)); ring(BLD, o+ax*-.35, ax, r*.96, .16, .14, 44, 7, .94, up)
    egg(BLD, c, (5.6, 7.2, 5.6), (atan2(ax.z, ax.y), 0, 0), 24, 16); egg(BL, c+ax*8.3, (1.7, 1.9, 1.7), (atan2(ax.z, ax.y), 0, 0), 16, 10)
    group('Thorns')
    for i, a, L in ((1, 0, 3.4), (2, -.62, 3.2), (2, .62, 3.2), (3, 0, 3.8), (4, -.55, 2.8), (4, .55, 2.8), (5, 0, 2.4)): o, r = pl[i]; d = up*cos(a)+X*sin(a); p = o+ax*.5+d*r*.97; ring(BLL, p, d, .98, .30, .26, 20, 7); spike(BLL, p, (d+ax*.15).normalized(), .88, L, 14, bend=ax*.5)
    group('Chest')
    with Skin(.22, 5, 3200) as ch: egg(BL, (0, .4, 11.6), (4.9, 5.0, 3.6), n=26, r=16); egg(BL, (0, -2.6, 11.6), (3.6, 2.6, 3.0), n=20, r=12); egg(BL, (0, 4.2, 13.0), (2.6, 2.8, 2.4), n=18, r=12); [egg(BL, (s*4.0, y, 11.4), (1.5, 1.4, 1.5), n=14, r=9) for s in sides for y in (-2.4, -.4, 1.8, 3.6)]
    # head: bony, wrinkled, six eyes of two sizes, saw jaws
    h = V((0, -7.3, 11.4)); group('Head')
    with Skin(.16, 4, 3200) as hd:
        egg(PA, h, (3.9, 3.9, 3.5), n=26, r=17); egg(PA, h+V((0, -2.0, -1.9)), (3.0, 2.5, 2.1), n=22, r=14); egg(PA, h+V((0, 2.6, .7)), (3.0, 2.6, 2.6), n=18, r=12)
        for s in sides: egg(PA, h+V((s*2.5, -1.7, .9)), (1.4, 1.5, 1.1), (0, 0, s*.5), 14, 9); egg(PA, h+V((s*2.5, -2.6, -2.3)), (1.3, 1.5, 1.3), n=14, r=9)
    for (x, z, r) in ((1.35, .55, .92), (2.75, 1.15, .72), (.75, 2.05, .55), (2.15, -1.05, .60)):
        for s in sides: q, n = hd.hit(h+V((s*x, -20, z)), Y); group('Eye%d' % s); ring(PAD, q+n*.05, n, r*1.02, .20, .20, 22, 7); egg(EY, q, (r, r, r), n=18, r=12); m = n.to_track_quat('Y', 'Z').to_euler(); egg('5a1f48', q+n*r*.90, (r*.48, r*.14, r*.48), m, 14, 7); egg('ffe2f4', q+n*r*.97+V((-.22*r, -.1, .34*r)), (r*.20, r*.12, r*.20), n=8, r=6)
    group('Wrinkles')
    for k in range(5): z = 2.1+.35*k; P = [hd.tree.ray_cast(h+V((x, -20, z-.10*x*x)), Y)[0] for x in np.linspace(-1.7+.2*k, 1.7-.2*k, 7)]; P = [p for p in P if p]; len(P) > 2 and line(PAD, [(*p, 0 if i in (0, len(P)-1) else .08) for i, p in enumerate(P)], Y, 5, 2)
    group('Mouth'); egg('2a0f1c', h+V((0, -3.6, -2.9)), (1.7, 1.2, 1.1), n=16, r=10)
    for i in range(7): x = -1.35+.45*i; spike(TE, h+V((x, -4.55+.12*abs(i-3)**1.5, -2.2)), V((0, -.1, -1)), .24, 1.25-.12*abs(i-3), 8)
    for s in sides:                                        # jaws: broad hooks with a row of teeth inside
        W = [h+V((s*2.7, -3.2, -2.7)), h+V((s*3.9, -5.0, -4.2)), h+V((s*3.7, -6.4, -6.6)), h+V((s*2.3, -7.0, -8.6)), h+V((s*.9, -7.2, -9.6))]; group('Jaw%d' % s); blade(BL, BLL, W, V((1, 0, .1)), lambda u: 1.45-.5*u, .85, .55, 8); Q = [V(q) for q in sculpt.spline(W, 6)]
        for k in range(6): i = 7+3*k; q = Q[i]; d = (Q[i+1]-Q[i-1]).normalized(); n = V((-s, 0, 0)); n = (n-d*n.dot(d)).normalized(); spike(TE, q+n*(1.05-.09*k), n-d*.15, .38-.03*k, 1.15-.1*k, 8)
        group('Feeler%d' % s); line(BL, [(*(h+V((s*3.0, -1.6, -2.9))), .5), (*(h+V((s*4.9, -3.0, -4.3))), .52), (*(h+V((s*5.3, -3.8, -7.0))), .40), (*(h+V((s*4.9, -4.4, -8.6))), .30), (*(h+V((s*4.7, -4.5, -9.2))), 0)], X, 10, 4)
    # eight legs: up to the knee high above the body, down to a flat three-toed foot
    LEG = [((4.0, -2.4), (10.0, -9.5, 18.0), (13.0, -15.5)), ((4.4, -.4), (13.0, -4.0, 20.0), (19.5, -6.0)), ((4.4, 1.8), (13.0, 4.0, 21.0), (20.0, 6.5)), ((4.0, 3.6), (9.5, 11.0, 21.5), (14.5, 18.0))]
    for s in sides:
        for i, ((x, y), k, (fx, fy)) in enumerate(LEG):
            a, k, f = V((s*x, y, 11.6)), V((s*k[0], k[1], k[2]+(.8 if s < 0 and i == 1 else 0))), V((s*fx, fy, 1.5)); g = 'Leg%d_%d' % (i, s); group(g); mid = k.lerp(f, .54)+V((s*1.0, 0, .5)); o = (k-(a+f)/2).normalized()
            egg(PA, a, (1.25, 1.25, 1.25), n=14, r=9); line(BL, [(*a, 0), (*a.lerp(k, .06), .80), (*a.lerp(k, .45), 1.25), (*a.lerp(k, .88), .95), (*a.lerp(k, .95), 0)], X, 14, 4)
            with Skin(.18, 3, 500): egg(PA, k, (1.45, 1.35, 1.35), n=16, r=10); egg(PA, k+o*.6, (1.0, 1.0, 1.0), n=12, r=8)
            for q in (-.5, .1, .7): ring(PAD, k+(f-k).normalized()*q, (f-k).normalized(), 1.38-.12*abs(q), .09, .08, 20, 6)
            line(BL, [(*k.lerp(mid, .08), 0), (*k.lerp(mid, .12), .95), (*k.lerp(mid, .5), 1.05), (*k.lerp(mid, .94), .72), (*mid, 0)], X, 14, 4); egg(PA, mid, (.88, .88, .88), n=14, r=9); line(BL, [(*mid, 0), (*mid.lerp(f, .08), .68), (*mid.lerp(f, .6), .62), (*f, .55), (*(f-Z*.4), 0)], X, 12, 4)
            out_ = V((f.x-a.x, f.y-a.y, 0)).normalized()
            with Skin(.16, 3, 700):
                egg(BL, f-Z*.3, (1.0, 1.0, .9), n=14, r=9)
                for an, L in ((-.62, 3.4), (0, 4.2), (.62, 3.4), (pi, 1.9)): d = M.Rotation(an, 3, 'Z')@out_; line(BL, [(*(f-Z*.4), 0), (*(f+d*.3-Z*.4), .75, .62), (*(f+d*L*.5-Z*.72), .80, .45), (*(f+d*L*.85-Z*1.15), .42, .26), (*(f+d*L-Z*1.38), 0)], d.cross(Z), 12, 4)
    JT.update(legs={(i, s): (V((s*x, y, 11.6)), V((s*k[0], k[1], k[2]+(.8 if s < 0 and i == 1 else 0))), V((s*fx, fy, 1.5))) for s in sides for i, ((x, y), k, (fx, fy)) in enumerate(LEG)}, h=h)
    done('Busy_Foot', [('v', 24, 16, 52, (0, 0, 11)), ('k', 14, 6, 21, (0, -7, 10)), ('l', -50, 22, 54, (0, 0, 11)), ('r', 165, 24, 54, (0, 0, 11))], want=56000)


def feather(c, tipc, a, d, L, w, n, bend=0., th=.14, split=.60, sharp=2.2):
    """closed feather: seat a, direction d, n = upper side; its outer part has another colour (cut into the blade, same surface)"""
    d = V(d).normalized(); n = V(n); n = (n-d*n.dot(d)).normalized(); s = d.cross(n); m = 9; F = sculpt.mesh.faces; W = lambda u: w*min(1, .30+1.5*u)*(1-max(0, (u-.60)/.40)**sharp)**(.5 if sharp > 2 else .9) if u < 1 else 0
    at = lambda u, x, y: V(a)+d*L*u+n*(bend*u*u*L+y*th*(1-.5*u))+s*x*W(u)
    for lo, hi, col in ((0, split, c), (split, 1, tipc)):
        for sg in (1, -1):
            R = []
            for i in range(m+1): u = lo+(hi-lo)*i/m; R.append([sculpt.vertex(at(u, x, sg*(1-abs(x))*(1 if abs(x) < .99 else 0)+.35*sg*(abs(x) < .05)), col, .86+.14*abs(x)) for x in (-1, -.5, 0, .5, 1)])
            for p, q in zip(R, R[1:]):
                for j in range(4): f = (p[j], q[j], q[j+1], p[j+1]); F.append(f if sg > 0 else f[::-1])


def harpy():
    import peoplekit as pe
    SKIN = dict(skin='e6c8a4', warm='cf8f72', shade='a87a58', deep='3a1f18'); WH, CR, OR, ORD, BK, BKL = 'f4efe4', 'e8d4b0', 'c8692c', '94431a', '14131a', '2e2c3a'; LEGC, CLAW = 'd9c49a', '1d1b24'; rn = random.Random(5)
    pe.people(**SKIN, skull=pe.MAN, lean=1., wide=.84, jaw=.82, long_=1.06)
    pe.head(dict(iris=('1a3a5a', '5aa0d0', '0a0c14'), z=25.7, tilt=.50, low=.22, high=.40, x0=.68, w=2.35, white='e8f0f0', lash='140c10', lid=.32, big=.62), None, None, None, None, None, None, 1.5, .8, folds=1.); f = lambda x, z, d=0.: pe.clay.tree.ray_cast(V((x, -30, z)), Y)[0]-Y*d; sk_ = SKIN['skin']; H = Hair(pe.clay.tree, 4)
    group('Nose')
    with Skin(.09, 4, 900): line(sk_, [(0, f(0, 27.2).y+.4, 27.2, 0), (0, f(0, 26.5).y-.2, 26.5, .52, .5), (0, f(0, 25.6).y-1.7, 26.0, .50, .62), (0, f(0, 25).y-2.9, 25.0, .52, .66), (0, f(0, 24.5).y-3.1, 23.9, .42, .46), (0, f(0, 24.5).y-2.9, 23.2, .18, .2), (0, f(0, 24.5).y-2.75, 22.9, 0)], X, 16, 4); line(sk_, [(0, f(0, 24.3).y+.3, 24.1, 0), (0, f(0, 24.3).y-.6, 24.2, .62, .5), (0, f(0, 24.3).y-1.9, 24.3, .50, .46), (0, f(0, 24.3).y-2.6, 24.4, 0)], X, 14, 3); [egg(sk_, (s*.55, f(.5, 24.4).y-.35, 24.3), (.42, .7, .40), n=12, r=8) for s in sides]
    group('Chin')
    with Skin(.11, 4, 900): limb(sk_, [(0, f(0, 21.6).y+1.3, 21.4, 1.35), (0, f(0, 21.6).y-.3, 20.6, 1.0), (0, f(0, 21.6).y-1.7, 20.1, .62), (0, f(0, 21.6).y-2.5, 20.2, .28)], 16)                       # long pointed chin
    group('Face')
    for s in sides:
        g_ = [[f(s*(.45+2.8*u), 25.4+.5*u+(1.3+.2*u)*(b/6-.5)*sin(pi*min(1, max(.02, u*.9+.06)))**.5+.3, .012) for b in range(7)] for u in (a/8 for a in range(9))]; patch(SKIN['shade'], g_ if s > 0 else g_[::-1], lambda a, b: .8)
        line(sk_, [(*f(s*.2, 26.0, -.3), 0), (*f(s*.8, 26.35, -.02), .46, .44), (*f(s*1.8, 26.85, .0), .50, .46), (*f(s*3.0, 27.4, -.05), .32, .3), (*f(s*3.7, 27.3, -.3), 0)], Z, 11, 4); line(BK, [(*f(s*.25, 26.05, .2), 0), (*f(s*.8, 26.35, .40), .18, .14), (*f(s*1.8, 26.9, .42), .20, .15), (*f(s*3.2, 27.9, .2), 0)], Z, 8, 4)
        line(SKIN['deep'], [(*f(s*.95, 24.7, .02), 0), (*f(s*1.75, 24.0, .04), .08), (*f(s*2.3, 22.9, .03), .07), (*f(s*2.2, 22.0, .0), 0)], Y, 7, 3)
    U = lambda x: 23.15+.10*x*x-.35*exp(-(x/.6)**2); D = lambda x: 21.75+.34*x*x; xs = np.linspace(-1.95, 1.95, 23); patch('3a0c10', [[f(x, U(x)+(D(x)-U(x))*j/5, .03) for x in xs] for j in range(6)]); patch('b5485a', [[f(x, D(x)+.12+(.45*(1-(x/1.2)**2))*j/3, .06) for x in np.linspace(-1.1, 1.1, 11)] for j in range(4)])
    for i, x in enumerate(np.linspace(-1.55, 1.55, 11)): spike('efe6c8', f(x, U(x), .06), V((0, -.1, -1)), .16, .62 if i % 3 else .85, 7, sink=.05); i % 2 and spike('e0d5b0', f(x, D(x), .06), V((0, -.1, 1)), .15, .55, 7, sink=.05)
    for g_, r in ((U, .10), (D, .11)): line(SKIN['warm'], [(*f(x, g_(x), .05), 0 if i in (0, 22) else r) for i, x in enumerate(xs)], Y, 7, 1)
    group('Ear')
    for s in sides: limb(sk_, [(s*3.3, -.3, 24.7, .6), (s*3.9, -.1, 25.0, .6)], 12); line(sk_, [(s*3.1, -.4, 24.0, 0), (s*4.2, .0, 24.9, 1.05, .36), (s*6.0, 1.4, 25.9, .85, .28), (s*7.8, 2.8, 27.3, .40, .18), (s*9.0, 3.8, 28.6, 0)], V((.50*s, 0, -.86)), 14, 4); line(SKIN['warm'], [(s*4.2, -.42, 24.8, 0), (s*5.8, .95, 25.8, .46, .08), (s*7.4, 2.35, 27.0, .2, .06), (s*8.2, 3.0, 27.8, 0)], V((.50*s, 0, -.86)), 8, 3)
    group('Hair'); H.cap(BK, lambda a: 38-step(25, 60, abs(a))*20-step(70, 130, abs(a))*36, .4)
    for i, (a, e, L) in enumerate([(a+rn.uniform(-7, 7), e, L) for e, n, L in ((26, 13, 2.6), (46, 11, 3.6), (66, 8, 4.8), (84, 4, 6.0)) for a in np.linspace(-180, 180, n, endpoint=False)]):
        if e < 40 and abs(a) < 34: continue
        p = H.on(a, e, .35); n = H.dir(a, e); d = (V((.10, .28, 1))+n*.55+V((rn.uniform(-.15, .15), rn.uniform(-.15, .15), 0))).normalized(); L *= rn.uniform(.8, 1.2); ax = d.cross(n); ax = ax.normalized() if ax.length > .15 else X; lock([H.on(a, e-22, .05), p, p+n*.6+d*L*.35, p+n*.5+d*L*.72, p+d*L+V((.15*L, 0, 0))], 1.25, (BK, BK, BKL)[i % 3], .45, ax, 9, 4, .6)
    for x, z, r in ((-2.8, 27.3, .8), (-1.5, 28.4, .7), (0, 28.0, .6), (1.4, 28.6, .7), (2.8, 27.2, .8)): H.fringe(x, z, r, BK, (x*2, 72), .5, .42, tip=(.1*x, -.1, -.6))
    move(0, M.Translation((0, -4.0, 25.6))@M.Rotation(-.22, 4, 'Z')@M.Rotation(.26, 4, 'X')@M.Scale(.60, 4)@M.Translation((0, 1.0, -21.0)))
    # body: bony shoulders, breast and belly covered with down, big feather breeches
    group('Body')
    with Skin(.17, 5, 3200) as tk: limb(sk_, [(0, -3.2, 25.4, .95), (0, -1.6, 23.6, 1.1)], 16); egg(sk_, (0, -.6, 21.0), (3.0, 2.2, 3.1), (.3, 0, 0), 24, 15); egg(sk_, (0, .5, 17.0), (2.2, 1.9, 2.6), n=20, r=13); [limb(sk_, [(s*.7, -1.3, 23.3, .9), (s*3.4, -.3, 23.7, 1.25)], 16) for s in sides]
    with_ = tk.tree; group('Down')
    for i in range(210):
        v = (i+.5)/210; z = 22.9-7.0*v; a = i*2.39996 % tau-pi
        if abs(a) > 2.2 and v < .30: continue
        d = V((sin(a), -cos(a), 0)); q = with_.ray_cast(V((0, -.4, z))+d*12, -d); 
        if q[0]: feather(WH if i % 4 else CR, WH if v < .6 else OR, q[0]-q[1]*.05+Z*.3, V((0, 0, -1))+q[1]*.30, 1.9, .70, q[1], -.05, .12, .62)
    for s in sides:                                        # thighs as great feather balls, one leg forward, the other one stretched down
        fw = s < 0; th = V((s*2.9, -1.6 if fw else .9, 13.4)); rx = V((3.3, 3.5, 4.2)); group('Breeches%d' % s); egg(CR, th, rx*.93, n=20, r=14); kn = V((s*3.4, -5.0, 8.4)) if fw else V((s*3.6, .6, 7.6)); ank = V((s*3.5, -7.6, 4.9)) if fw else V((s*3.9, 1.3, 2.9))
        for i in range(190):
            z = 1-2*(i+.5)/190; a = i*2.39996; q = V((sqrt(1-z*z)*sin(a), -sqrt(1-z*z)*cos(a), z)); p = th+V((q.x*rx.x, q.y*rx.y, q.z*rx.z))*.95; d = (V((q.x*.35, q.y*.35+.12, -1))).normalized(); low = step(.35, -.55, z); L = 2.9+1.5*low+rn.uniform(-.3, .5); feather(WH if z > -.1 else CR, (WH if z > .55 else 'e9b27a' if z > .18 else OR) if i % 5 else ORD, p, d+q*.30, L, .80, q, -.05, .13, .42, 1.5)
        group('Leg%d' % s)
        with Skin(.12, 4, 1700):
            limb(LEGC, [(*th.lerp(kn, .35), 1.4), (*kn, .85), (*kn.lerp(ank, .5), .62), (*ank, .68)], 16); fw_ = V((s*.12, -1, 0)).normalized(); dn = V((0, 0, -1)); tp = []
            for an, L in ((-.55, 3.5), (0, 4.1), (.55, 3.5), (pi, 2.4)):
                d = M.Rotation(an, 3, 'Z')@fw_; d = (d+dn*(.40 if fw else .62)).normalized(); k1 = ank+d*L*.55+Z*.45; k2 = ank+d*L; limb(LEGC, [(*ank, .62), (*k1, .52), (*k2, .40)], 12, 3); tp.append((k2, (d+dn*.5).normalized(), d))
        for p, d, d0 in tp: spike(CLAW, p, d, .44, 2.5, 11, bend=(dn*.9-d0*.5))
        for k in range(4): ring('b39a68', kn.lerp(ank, .25+.18*k), ank-kn, .74-.03*k, .13, .09, 18, 6)
    group('Tailfan')
    for i in range(9): a = (-4+i)*.17; feather(WH, OR if i % 2 else ORD, V((.25*(i-4), 2.6, 14.6)), V((sin(a), .92, -.36+.05*abs(i-4))), 8.6-.25*abs(i-4), .95, Z, -.02, .14, .55); i < 8 and feather(CR, OR, V((.3*(i-3.5), 2.2, 15.2)), V((sin(a), .85, -.26)), 5.6, .95, Z, -.02, .14, .6); i < 7 and feather(WH, CR, V((.42*(i-3), 1.7, 15.9)), V((sin(a)*.9, .85, -.20)), 3.6, .95, Z, -.05, .14, .6)
    # wings thrown up
    for s in sides:
        S, E, W_, T_ = V((s*3.5, .2, 23.6)), V((s*7.2, 1.6, 27.4)), V((s*11.4, 1.0, 34.0)), V((s*17.2, .6, 39.2)); group('Wing%d' % s)
        with Skin(.17, 5, 1600): limb(sk_, [(*S, 1.35), (*S.lerp(E, .5), 1.2), (*E, 1.05)], 16); limb(CR, [(*E, 1.1), (*E.lerp(W_, .5), 1.05), (*W_, .95), (*W_.lerp(T_, .6), .7), (*T_, .35)], 16)
        bone = [V(q) for q in sculpt.spline([S, E, W_, T_], 12)]; N_ = V((-.15*s, -1, .05)).normalized()
        for L0, c1, c2, n, w, dy, sp in ((11.5, WH, OR, 19, 1.02, .42, .58), (7.6, CR, OR, 17, 1.0, .12, .50), (4.6, WH, 'dca070', 17, .95, -.20, .55), (2.9, CR, CR, 15, .9, -.48, .6)):          # flight feathers, then shorter rows over them
            for i in range(n):
                u = (i+.5)/n; q = .16+.84*u; x = q*(len(bone)-1); k = min(int(x), len(bone)-2); p = bone[k].lerp(bone[k+1], x-k); ang = -1.72+1.55*u**1.25; d = V((s*(.16+.84*max(0, sin(ang+pi/2))), .10, sin(ang))); Lg = L0*(.62+.62*sin(pi*min(1, .12+.80*u))); feather(c1, c2 if i % 4 else (ORD if c2 == OR else c2), p+Y*dy, d, Lg, w, N_, .03, .13, sp)
        for i in range(26): u = i/25; x = u*(len(bone)-1); k = min(int(x), len(bone)-2); p = bone[k].lerp(bone[k+1], x-k); d = (bone[k+1]-bone[k]).normalized(); i > 5 and feather(WH if i % 2 else CR, WH, p-Y*.75, d*.9+V((0, -.2, -.5)), 2.5, .8, N_, .0, .14, .6)
    for i in range(len(sculpt.mesh.coords)): sculpt.mesh.coords[i] = V(sculpt.mesh.coords[i])+Z*3.0
    u3 = Z*3.0; JT.update(wing={s: [V(q)+u3 for q in ((s*3.5, .2, 23.6), (s*7.2, 1.6, 27.4), (s*11.4, 1.0, 34.0), (s*17.2, .6, 39.2))] for s in sides}, thigh={s: V((s*2.0, -.4, 17.2))+u3 for s in sides}, knee={-1: V((-3.4, -5.0, 8.4))+u3, 1: V((3.6, .6, 7.6))+u3}, ank={-1: V((-3.5, -7.6, 4.9))+u3, 1: V((3.9, 1.3, 2.9))+u3}, body=V((0, .2, 19))+u3, neck=V((0, -2.6, 24.8))+u3, tail=V((0, 2.2, 15.2))+u3)
    done('Harpy_Drawn', [('v', 22, 2, 52, (0, 0, 24)), ('k', 10, 2, 17, (0, -5, 31.5)), ('l', -35, 10, 52, (0, 0, 24)), ('r', 165, 12, 52, (0, 0, 24))], want=90000, ground=False)


def pale_wasp():
    PL, PLD, SHE, SHL, PK, PKD, EY, WI = 'ded9d2', 'a39a92', '5e4c44', '8a7468', 'd79a94', 'a35c5c', '4aa0d8', 'bcd8ee'; dye(PL, [(0, '8f8580'), (.4, 'cfc8c0'), (.75, 'eae6e0'), (1, 'fffdf8')], lambda p, n, g: .58+.30*n.z+.16*noise.noise(p*.45)); rn = random.Random(6); up = Z*13.0
    def worm(path, name, tris, ribs, squash=1.):          # a body of rings: every ring swells a little
        P = [V(q[:3]) for q in path]; R = [q[3] for q in path]; group(name); tb = Tube(PL, [(*p, r*squash, r) for p, r in zip(P, R)], X, 36, 14, lambda u, t: .16*abs(sin(pi*u*ribs))**.6-.10, lambda u, t: .80+.22*abs(sin(pi*u*ribs))**.6); return tb
    # front part: from the shoulders forward and down to the head; hind part hangs below, its end turned forward
    a = worm([(0, .2, 13.2, 2.4), (0, -2.0, 14.4, 2.9), (0, -5.0, 13.6, 3.0), (0, -8.2, 10.9, 2.75), (0, -10.6, 7.4, 2.45), (0, -11.8, 4.6, 2.3)], 'Front', 0, 9); b = worm([(0, .5, 12.6, 2.6), (0, 2.0, 9.6, 3.5), (0, 2.0, 5.2, 3.9), (0, .9, .8, 3.9), (0, -.6, -3.0, 3.3), (0, -1.8, -5.4, 2.1)], 'Hind', 0, 8, 1.05)
    # dark wing case over the back
    group('Case'); back = [V((0, -2.2, 17.0)), V((0, 1.6, 17.6)), V((0, 5.6, 13.6)), V((0, 7.2, 7.6)), V((0, 7.0, 1.2)), V((0, 5.2, -4.6))]; C_ = [V(q) for q in sculpt.spline(back, 8)]; cen = [V((0, -1.6, 13.6)), V((0, .8, 12.8)), V((0, 2.2, 9.8)), V((0, 2.2, 5.2)), V((0, 1.0, .8)), V((0, .2, -3.0))]; K_ = [V(q) for q in sculpt.spline(cen, 8)]
    def case(u, v): x = u*(len(C_)-1); i = min(int(x), len(C_)-2); p, k = C_[i].lerp(C_[i+1], x-i), K_[i].lerp(K_[i+1], x-i); t = (v*2-1)*1.65; d = p-k; w = (5.0*sin(pi*min(1, .14+.80*u))**.6); return k+d*cos(t)*(1 if abs(t) < 1.57 else .6)+X*sin(t)*w+d.normalized()*.10*sin(22*u)
    sheet(SHE, case, 40, 36, .30, lining=SHL, out=(0, .8, 7), tone=lambda u, v: .84+.16*sin(22*u)+.10*cos(6*(v-.5))); [line(SHL, [(*case(u, v), .14) for u in np.linspace(.01, .99, 22)], X, 7, 1) for v in (0., 1.)]; line('3a2c28', [(*(case(u, .5)+Y*.05), 0 if u in (0, 1) else .10) for u in np.linspace(0, 1, 16)], X, 6, 2)
    # head: big blue eyes, two small ones above, feelers and pincers round the mouth
    h = V((0, -12.4, 3.0)); group('Head')
    with Skin(.15, 4, 2200) as hd: egg(PL, h, (2.7, 2.6, 2.8), (-.3, 0, 0), 24, 16); egg(PL, h+V((0, -.9, -1.7)), (2.1, 1.7, 1.5), n=20, r=13); [egg(PL, h+V((s*1.7, -.8, -.2)), (1.1, 1.2, 1.2), n=14, r=9) for s in sides]
    for s in sides:
        group('Eye%d' % s); o = V((s*.82, -.55, .10)).normalized(); c = h+V((s*2.0, -1.1, -.2)); egg(EY, c+o*.2, (1.25, 1.25, 1.4), n=22, r=14); egg('bfe6ff', c+o*1.25+V((-.2, -.2, .5)), (.34, .26, .36), n=10, r=7); egg('1d5a8c', c+o*.86-Z*.35, (.72, .72, .70), n=16, r=10)
        q, n = hd.hit(h+V((s*.85, -20, 1.5)), Y); egg('3a6a8c', q, (.42, .40, .42), n=12, r=8); egg('d8f0ff', q+n*.36+Z*.12, (.11, .11, .11), n=7, r=5)
    def claw(o, W_, w, c=PK, teeth=4, inn=X):
        P = [V(o)+V(q) for q in W_]; blade(c, 'f0c8c0', P, inn, w, w*.55, .45, 6); Q = [V(q) for q in sculpt.spline(P, 5)]
        for k in range(teeth): i = len(Q)//2+k*2; i < len(Q)-1 and spike(PKD, Q[i]+V(inn)*w*.55*(1-k*.12), V(inn)+(Q[i]-Q[i-1]).normalized()*.4, .16, .55, 6)
    m = h+V((0, -1.6, -2.6))
    for s in sides:
        group('Mouth%d' % s); claw(m+V((s*.9, 0, 0)), ((0, 0, 0), (s*1.3, -1.2, -1.6), (s*1.5, -1.9, -4.2), (s*.5, -2.3, -6.4)), .62, inn=V((-s, 0, 0))); limb(PK, [(*(m+V((s*1.4, .5, .3))), .36), (*(m+V((s*2.9, -.2, -1.0))), .34), (*(m+V((s*3.4, -1.2, -3.2))), .32)], 10); egg(PK, m+V((s*3.5, -1.5, -4.0)), (.55, .55, 1.0), (.3, s*.15, 0), 12, 8)
        limb(PL, [(*(m+V((s*.35, -.3, -.2))), .26), (*(m+V((s*.7, -2.2, -2.6))), .24), (*(m+V((s*1.2, -3.0, -6.0))), .20), (*(m+V((s*1.5, -3.2, -7.6))), .24)], 9); egg(PK, m+V((s*1.55, -3.25, -8.0)), (.34, .34, .6), n=10, r=7)
        e = V((0, -2.0, -6.0)); group('Tail%d' % s); claw(e+V((s*1.0, 0, 0)), ((0, 0, .6), (s*1.3, -.5, -1.0), (s*1.5, -.9, -3.2), (s*.5, -1.3, -5.2)), .58, inn=V((-s, 0, 0))); limb(PK, [(*(e+V((s*.35, -.3, .3))), .28), (*(e+V((s*.45, -.8, -1.6))), .22), (*(e+V((s*.7, -1.2, -3.2))), .12)], 8)
    # six long legs: pale, jointed, rosy saw at the foot
    LG = [((1.9, -2.6, 13.0), (7.2, -5.6, 18.4), (8.8, -8.8, 8.6), (7.6, -10.0, .4)), ((2.4, .6, 12.4), (9.2, 1.0, 17.6), (11.4, .6, 6.8), (10.4, -1.0, -3.2)), ((2.6, 2.6, 9.0), (9.6, 7.2, 12.6), (12.6, 9.0, 2.4), (11.4, 7.6, -7.6))]
    for s in sides:
        for i, L in enumerate(LG):
            a_, k, c, e = [V((s*q[0], q[1], q[2])) for q in L]; group('Leg%d_%d' % (i, s)); line(PL, [(*a_, 0), (*a_.lerp(k, .05), 1.05), (*a_.lerp(k, .35), .92), (*a_.lerp(k, .92), .50), (*k, 0)], X, 14, 4); egg(PK, k, (.68, .68, .68), n=12, r=8); line(PL, [(*k, 0), (*k.lerp(c, .05), .50), (*k.lerp(c, .5), .42), (*k.lerp(c, .95), .34), (*c, 0)], X, 12, 4); egg(PK, c, (.50, .50, .50), n=12, r=8)
            d = (e-c).normalized(); o = V((s, -.3, 0)); o = (o-d*o.dot(d)).normalized(); line(PK, [(*c, 0), (*c.lerp(e, .08), .34), (*c.lerp(e, .55), .55), (*c.lerp(e, .85), .42), (*(e-o*.5), 0)], X, 10, 4)
            for q in range(4): spike(PKD, c.lerp(e, .42+.13*q)-o*.35, (-o+d*.5), .17, .72, 6)
            spike(PKD, e-d*.6, d-o*.5, .3, 1.5, 8)
    # two pairs of narrow clear wings
    for s in sides:
        for j, (dv, L, w) in enumerate(((V((.62, .34, .78)), 21, 2.2), (V((.86, .62, .28)), 17.5, 1.9))):
            d = V((s*dv.x, dv.y, dv.z)).normalized(); o = V((s*1.8, .9+.8*j, 15.6-.8*j)); n = d.cross(V((0, 1, -.35))).normalized(); sd = d.cross(n).normalized(); wd = lambda u: w*sin(pi*min(1, .05+.90*u**.75))**.8+.10; group('Wing%d_%d' % (j, s)); sheet(WI, lambda u, v: o+d*L*u+sd*(2*v-1)*wd(u)+n*(.35*sin(3*u+j)+.10*sin(18*v)), 22, 12, .06, tone=lambda u, v: .9, dark=.9); group('Vein%d_%d' % (j, s))
            for v in (-.96, -.4, .15, .62, .96): line('7fa6c8', [(*(o+d*L*u+sd*v*wd(u)+n*(.35*sin(3*u+j)+.10*sin(9*(v+1))+.03)), 0 if u > .97 else (.24 if v == -.96 else .10)*(1-.6*u)) for u in np.linspace(0, .98, 12)], n, 6, 2)
            egg(SHL, o, (.9, .9, .9), n=12, r=8)
    for i in range(len(sculpt.mesh.coords)): sculpt.mesh.coords[i] = V(sculpt.mesh.coords[i])+up
    JT.update(front=[V(q)+up for q in ((0, -.6, 14.0), (0, -4.2, 14.0), (0, -7.6, 11.5), (0, -10.2, 8.0), (0, -11.8, 5.2))], hind=[V(q)+up for q in ((0, 1.6, 10.8), (0, 2.1, 6.6), (0, 1.6, 2.4), (0, .2, -1.6), (0, -1.6, -5.2))], body=V((0, .8, 13))+up, legs={(i, s): [V((s*q[0], q[1], q[2]))+up for q in L] for s in sides for i, L in enumerate(LG)}, mouth=m+up, tailc=V((0, -2.0, -6.0))+up, wing={(j, s): V((s*1.8, .9+.8*j, 15.6-.8*j))+up for s in sides for j in (0, 1)}, wdir={(j, s): V((s*dv[0], dv[1], dv[2])).normalized() for s in sides for j, dv in enumerate(((.62, .34, .78), (.86, .62, .28)))})
    done('Pale_Wasp', [('v', 52, 2, 54, (0, -1, 21)), ('k', 30, 0, 19, (0, -13, 13.5)), ('l', 5, 10, 54, (0, -1, 21)), ('r', 160, 16, 54, (0, -1, 21)), ('s', -60, 12, 54, (0, -1, 21))], want=52000, ground=False, glass={'Wing': (.42, .15)}, metal={'Case': (.1, .35)})


if __name__ == '__main__':
    want_ = [a for a in sys.argv[sys.argv.index('--')+1:] if not a.startswith('--')]
    for n, f in dict(Takeout=takeout, Mud_Eel=mud_eel, Mute=mute, Busy_Foot=busy_foot, Harpy_Drawn=harpy, Pale_Wasp=pale_wasp).items():
        if not want_ or n in want_: start(); DYES.clear(); f()
