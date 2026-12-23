"""The people of the towns, built with lib/peoplekit.py after their sprites (user 2026-12-23: man, woman, children, the old ones, all of them on my own).  Blender 5.2, factory startup.
-- NAME [NAME ...] [--preview]; without a name all.  Each writes game/near/townsfolk/<Name>.glb with Stand (240) and Walk (Nigel's, by lib/nigelwalk.py; shorter steps under long skirts and for children).
Heights: adults as Nigel (user's rule), children two thirds, graphic number in the comment of each."""
import sys
from pathlib import Path
from math import sin, cos, pi, tau, radians, exp
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1]/'lib')]
from townsfolk_base import *
import peoplekit as pe


# ---- man 1 (type 11, graphic $42): red cap of hair, brown tunic with a loose collar, green shirt ------------------------------------------------------------
def man_red():
    people(**TAN, lean=.4)
    head(dict(iris=GREEN, tilt=.28), dict(tint='7a2418', z=26.95, r=.24, inner=-.06, outer=.12, lift=(.22, 0)), 'man', 'smile', side=.18)
    red, redl = '9a2c22', 'c0492f'
    shell(red, lambda t: 28.6 if abs(t) < 34 else 28.6-(abs(t)-34)*.10 if abs(t) < 78 else 24.2-(abs(t)-78)*.022, .85, 13, tips=.7)
    fringe(red, [(-3.4, 26.6), (-2.3, 27.3), (-1.0, 27.0), (.4, 27.6), (1.7, 27.2), (3.0, 27.0), (3.9, 26.0)], .95, V((1.2, -1.5, 32.6)), redl)
    trunk_shape(1.0, 1.0)
    shirt('b06f22', 8.6, hem=.9)
    neckline('1f5a3c', 2.4, .42, '7a4614')
    sculpt.group = 'Collar'                               # wide loose collar hanging on the breast
    for q, d, z in ((0, .30, 19.4), (1, .42, 18.5)):
        line('c98a34' if q else '8f5a1a', [(*around(t, z-.9*max(0, pe.cos(t))-.2*q, d), .72, .30) for t in (tau*i/32 for i in range(33))], Z, 10, 1)
    belt('5a3212', '8a5a22')
    trousers('6a4418', .95)
    arms('1f5a3c', 'short', '2f7a55')
    boots('6e3f16', '2a1608', '8a5522')


# ---- man 2 (types 80, 116 blue shirt, 117 cook, 121 sailor; graphic $43): short brown hair, open waistcoat ------------------------------------------------------
def man_vest(hair, hairl, vest_, edge, shirt_, trouser, boot, skin, cook=False, sailor=False):
    def build():
        people(**skin, lean=.5)
        head(dict(iris=BROWN, tilt=.2, high=.56, lid=.28), dict(tint=hair, z=26.95, r=.30, inner=-.10, outer=.05, arch=.22, lift=(0, .16)), 'man', 'smile' if cook else 'calm', folds=.35 if not cook else .6, chin=1.15, side=.14 if not sailor else -.22)
        shell(hair, lambda t: 28.9 if abs(t) < 48 else 28.9-(abs(t)-48)*.13 if abs(t) < 74 else 25.5-(abs(t)-74)*.018, .80, 17, tips=.35, light=hairl)
        fringe(hair, [(-3.3, 28.0), (-2.0, 28.5), (-.7, 28.3), (.6, 28.6), (1.9, 28.3), (3.2, 28.0)], .85, V((-1.2, -1.2, 32.5)), hairl, .5)
        trunk_shape(1.04, 1.0, belly=.55 if cook else .1)
        shirt(shirt_, 9.4, hem=.55)
        neckline(skin['skin'], 1.7, .34, shirt_)
        vest(vest_, .40 if not cook else .30, 9.6, edge=edge)
        belt('4a2612', 'c99a3c', 12.0)
        trousers(trouser, .98)
        arms(shirt_, 'short', shirt_, puff=1.02)
        boots(boot, '2a1408', None)
        if cook:                                          # white neckerchief
            sculpt.group = 'Collar'
            line('f2efe6', [(*around(t, 19.9-.8*max(0, cos(t)), .35), .55, .38) for t in (tau*i/28 for i in range(29))], Z, 10, 1)
            egg('f2efe6', around(0, 18.6, .5), (.55, .4, .5), n=12, r=8)
        if sailor:
            sculpt.group = 'Collar'
            line('e8e2d2', [(*around(t, 20.0-.5*max(0, cos(t)), .3), .5, .34) for t in (tau*i/28 for i in range(29))], Z, 10, 1)
    return build


# ---- women (types 12 and 107, graphic $48; 79, graphic $44) ------------------------------------------------------------------------------------------------
def woman(hair, hairl, hairb, bodice, sleeve, sash, dress, hem, apron_, band_, skin, long=True, iris=BROWN, lips='b8574a'):
    def build():
        people(**skin, skull=pe.WOMAN, lean=.2)
        head(dict(iris=iris, tilt=.40, low=.44, high=.76, lashes=True, big=1.24), dict(tint=hairb, z=27.3, r=.14, inner=.14, outer=-.02, arch=.42, lift=(.12, 0)), 'fine', 'smile', lips, 'round', None, 1.7, .72, side=.08)
        if long:                                          # hair to the shoulder blades, one side falls forward
            shell(hair, lambda t: 29.4 if abs(t) < 24 else 29.4-(abs(t)-24)*.15 if abs(t) < 60 else 22.6, .95, 12, tips=.5, crown=V((-.8, -.6, 32.4)))
            mane(hair, (-168, -140, -112, 168, 140, 112), 13.5, 1.8, 1.0, dark=hairb, light=hairl)
            fringe(hair, [(3.6, 23.6), (2.7, 26.6), (4.4, 21.6), (-2.6, 27.6), (-3.9, 24.6), (-4.6, 21.8)], 1.05, V((-1.0, -2.2, 32.4)), hairl)
        else:                                             # gathered under a kerchief-like roll, bun at the nape
            shell(hair, lambda t: 29.0 if abs(t) < 20 else 29.0-(abs(t)-20)*.075 if abs(t) < 75 else 23.6, .95, 14, tips=.2, crown=V((0, -.4, 32.4)))
            fringe(hair, [(2.6, 27.0), (3.8, 25.0), (-2.6, 27.0), (-3.8, 25.0), (4.4, 23.6), (-4.4, 23.6)], .95, V((0, -2.4, 32.4)), hairl)
            sculpt.group = 'Hair'
            egg(hair, (0, 5.4, 25.2), (2.5, 1.9, 2.2), n=20, r=13); egg(hairl, (0, 5.9, 25.6), (1.7, 1.6, 1.5), n=16, r=10)
            line(band_, [(*pe.scalp(t, .50, 24.5, .86), .60, .24) for t in (-150+300*i/30 for i in range(31))], Z, 9, 1)
        trunk_shape(.84, .84, chest=1.1)
        shirt(bodice, 11.3)
        neckline(skin['skin'], 2.4, .50, sash)
        at = skirt(dress, hem=hem, hem_h=1.2, r0=(3.35, 2.75), r1=(7.4, 6.9))
        apron(apron_, at, 1.15, .86, edge=apron_)
        belt(sash, None, 12.4, .55, .22)
        arms(sleeve, 'short', sleeve, r=.82, puff=1.0)
        boots('5a3212', '2a1408')
    return build


# ---- children (types 3 and 13, graphics $49, $4A) ----------------------------------------------------------------------------------------------------------------------
def boy():
    people(**TAN, skull=pe.CHILD, lean=0)
    head(dict(iris=BROWN, z=25.2, tilt=.10, low=.62, high=.84, x0=.84, w=2.3, big=1.32), dict(tint='4a2810', z=27.25, r=.19, inner=.05, outer=.0, arch=.34, lift=(.25, 0)), 'button', 'grin', None, 'round', None, 1.9, .8, freckles=True, side=.16)
    h, hl = '6a3c12', '9a6420'
    shell(h, lambda t: 28.2 if abs(t) < 45 else 28.2-(abs(t)-45)*.06 if abs(t) < 80 else 26.3 if abs(t) < 106 else 26.3-(abs(t)-106)*.10 if abs(t) < 128 else 24.0, 1.05, 14, tips=.4)
    fringe(h, [(-3.9, 26.0), (-2.8, 26.9), (-1.5, 26.7), (-.2, 27.1), (1.2, 26.8), (2.6, 26.9), (3.9, 26.1)], 1.05, V((.4, -1.2, 32.8)), hl)
    trunk_shape(.92, .96)
    shirt('1f6a34', 8.4, hem=.8)
    neckline('dc9a6c', 1.3, .36, '3fae3c')
    for z in (15.6, 17.4):                                # bright green stripes of the sprite
        sculpt.group = 'Shirt'; line('46b83e', [(*around(t, z, .06), .34, .10) for t in (tau*i/36 for i in range(37))], Z, 8, 1)
    belt('8a4a1c', None, 11.9, .5)
    trousers('7a4a1c', .95)
    arms('1f6a34', 'short', '3fae3c', r=.92, puff=.98)
    boots('a8322a', '3a1410', 'c96a3c')


def girl():
    people(**FAIR, skull=pe.CHILD, lean=0)
    head(dict(iris=BLUE, z=25.2, tilt=.22, low=.62, high=.88, x0=.84, w=2.3, lashes=True, big=1.34), dict(tint='a8741c', z=27.4, r=.14, inner=.1, outer=.05, arch=.38), 'button', 'smile', 'd07a6c', 'round', None, 1.8, .75)
    h, hl, hb = 'e0a92a', 'f8d860', 'a8741c'
    shell(h, lambda t: 28.8 if abs(t) < 30 else 28.8-(abs(t)-30)*.09 if abs(t) < 75 else 24.8+(abs(t)-75)*.02, .85, 16, tips=.2, crown=V((0, 2.6, 31.6)))
    fringe(h, [(-3.6, 26.0), (-2.4, 27.2), (-1.0, 27.0), (.6, 27.4), (2.2, 27.0), (3.6, 26.0)], .95, V((0, -.6, 32.8)), hl)
    sculpt.group = 'Hair'                                 # ribbon at the crown
    band('5a5ae8', V((0, 3.6, 31.6)), V((0, .8, .55)), 1.15, .42, .30, 22, 8)
    for s in sides: lock([V((0, 3.4, 32.2)), V((s*1.6, 3.0, 33.4)), V((s*2.7, 3.2, 32.9)), V((s*1.9, 3.5, 32.1)), V((0, 3.6, 32.0))], .55, '6f6ff4', .4, Y, 8, 3, .4)
    sculpt.group = 'Mane'                                 # pony tail
    for i, (x, z1, r) in enumerate(((0, 19.0, 1.5), (-1.0, 20.2, 1.2), (1.0, 20.6, 1.2), (.3, 18.2, 1.0))):
        lock([V((x*.3, 3.6, 31.8)), V((x*.8, 6.6, 32.4)), V((x*1.3, 9.0, 30.0)), V((x*1.7, 9.6, 26.4)), V((x*1.6, 8.8, 22.8)), V((x*1.1, 9.6, z1))], r, (h, hl, h, hb)[i], .75, X, 11, 4, .4)
    trunk_shape(.84, .86)
    shirt('c4301c', 11.2)
    neckline('f0f0ea', 1.6, .46, 'f0f0ea')
    at = skirt('8a2a18', 12.2, 5.4, (4.15, 3.35), (6.1, 5.6), 8, .35, 'c4301c', 1.0)
    belt('46a838', None, 12.2, .55, .22)
    sculpt.group = 'Pelvis'
    trousers('f0eee4', .82, 4.8)
    arms('e4e4e0', 'short', 'f6f6f2', r=.86, puff=1.0)
    boots('8a4f1c', '3a1e0c', 'b5742e')


# ---- old woman (type 63, graphic $47): bent low under a pack, grey hair in rolls, red shawl ---------------------------------------------------------------------------------------
def old_woman():
    people(skin='e2a37c', warm='d08664', shade='9c6240', deep='5a2f1c', lean=.9)
    head(dict(iris=BROWN, tilt=-.05, low=.46, high=.50, bag=True, lid=.30), dict(tint='9aa5a5', z=26.9, r=.22, inner=.12, outer=-.30, arch=.3), 'big', 'smile', folds=1., chin=1.1)
    g, gl, gd = '7f9494', 'b4c4c0', '4f6666'
    sculpt.group = 'Head'
    for j in range(3): line(pe.tone['shade'], [(*face(x*.62, 28.2+.42*j+.04*x*x, .0), 0 if abs(x) == 3 else .05) for x in (-3, -2, -1, 0, 1, 2, 3)], Y, 6)
    for s in sides:
        line(pe.tone['shade'], [(*face(s*1.45, 23.9, .02), 0), (*face(s*1.95, 23.2, .03), .05), (*face(s*1.9, 22.5, .02), 0)], Y, 6)
    shell(g, lambda t: 29.2 if abs(t) < 40 else 29.2-(abs(t)-40)*.09 if abs(t) < 80 else 24.6, .95, 18, tips=.1, light=gl, crown=V((0, .4, 32.3)))
    sculpt.group = 'Hair'
    for s in sides:                                       # rolls over the ears, bun on top (rings of the sprite)
        for q, r in ((0, 1.65), (1, 1.05), (2, .5)):
            band((g, gl, gd)[q], V((s*(4.7+.35*q), .6, 26.4)), V((s, 0, 0)), r, .46, .46, 22, 8)
    for q, (r, z) in enumerate(((2.0, 32.6), (1.6, 33.6), (.9, 34.4))): egg((g, gl, g)[q], (0, 1.6, z), (r, r, .85), n=20, r=10)
    trunk_shape(.96, 1.05, belly=.6)
    shirt('4f7070', 11.2)
    at = skirt('b5741c', 12.6, .3, (4.1, 3.4), (7.7, 7.2), 7, .40, '8a5412', 1.0)
    belt('6a3a14', None, 12.5, .5, .4)
    sculpt.group = 'Cape'                                 # red shawl: over the shoulders, knotted in front
    n, m = 48, 9; rows = []
    for i in range(m+1):
        v = i/m; row = []
        for j in range(n):
            t = tau*j/n; z = 20.9-5.2*v*(1+.28*abs(sin(t/2))**2); q = around(t, min(20.0, max(z, 12)), .35+.55*sin(pi*min(1, v*1.1))+.10*sin(9*t)*v)
            q.z = z; row.append(sculpt.vertex(q*1 if v else V((2.6*sin(t), .35-2.4*cos(t), 21.0)), '9a2c24', .82+.18*sin(9*t)*v))
        rows.append(row)
    sculpt.mesh.surface(rows)
    line('c04a34', [(*V(sculpt.mesh.coords[q]), .20, .16) for q in rows[-1]+rows[-1][:1]], Z, 7, 1)
    egg('c04a34', around(0, 18.7, .95), (.62, .45, .55), n=12, r=8)
    for s in sides: lock([around(s*.05, 18.6, .95), around(s*.16, 17.4, 1.15), around(s*.26, 15.9, 1.1), around(s*.22, 14.8, 1.0)], .55, 'b03a2c', .45, Y, 9, 3, .5)
    sculpt.group = 'Pack'                                 # the pack on her back, held by a cord across the breast
    with pe.Skin(.25, 6, 1300):
        egg('5f8484', (0, 6.6, 16.4), (4.6, 3.6, 4.2), n=26, r=16); egg('5f8484', (.4, 5.2, 19.6), (2.6, 2.4, 1.8), n=18, r=12)
    band('3c5656', V((.4, 5.3, 20.4)), V((.1, -.1, 1)), 1.35, .34, .30, 22, 8)
    for a in (0, 1, 2): lock([V((.4, 5.3, 20.5)), V((.4+1.2*(a-1), 5.2+.4*a, 22.2)), V((.4+2.4*(a-1), 5.6, 22.9))], .7, '7fa0a0', .6, Y, 8, 3, .6)
    arms('4f7070', 'long', '7fa0a0', r=.86, puff=.96)
    boots('5a3212', '2a1408')


figure('Man_Red', man_red)
figure('Man_Brown', man_vest('5a3010', '9a6424', 'c07a1c', '7a4a12', '2f6a58', '1f5a40', '7a2a1c', TAN))
figure('Man_Blue', man_vest('6e4a24', 'a87a40', 'd9942c', '8a5a14', '5aa8e8', '2f6aa8', '8a4a24', FAIR))
figure('Cook', man_vest('4a1410', '8a4a44', 'eceae2', 'b9b4a6', 'f4f2ea', 'e4e0d6', '6a2c14', TAN, cook=True))
figure('Sailor', man_vest('7a3a0c', 'a85a1c', '8f4c12', '5a2c0a', '6f6ad0', '3c3a8a', '8a4a1c', dict(skin='c07c44', warm='ac6236', shade='7c451f', deep='4a2412'), sailor=True))
figure('Woman_Red', woman('9a2c26', 'b5463a', '6e1c18', '14543a', 'b5741c', 'a8483a', 'b5741c', '8a5412', '3f5f60', 'c8604a', FAIR, iris=GREEN), stride=.52, walk=dict(swing=.55), stand=dict(look=.10))
figure('Woman_Blond', woman('e0a01c', 'f0c452', 'a8700c', '4a2cb0', 'f07898', 'e8b840', 'f07898', 'c85878', '3f62b0', 'f8dc9a', FAIR, iris=BLUE), stride=.52, walk=dict(swing=.55), stand=dict(look=.10))
figure('Woman_Brown', woman('a8501c', 'c06c30', '7a2f14', '3f6e60', '9a2c26', 'b5741c', '9a2c26', '6e1c18', '4a6a6a', 'd9a05a', TAN, long=False), stride=.52, walk=dict(swing=.55), stand=dict(look=.10))
figure('Boy', boy, H*2/3, stride=.95, walk=dict(sway=1.2, swing=1.0, bob=.10), stand=dict(look=.16))
figure('Girl', girl, H*2/3, stride=.85, walk=dict(sway=1.3, swing=.9, bob=.12), stand=dict(look=.16), skirt_=(12.2, 5.4))
figure('Old_Woman', old_woman, H*.90, stride=.42, walk=dict(swing=.35, stoop=.34), stand=dict(stoop=.34, look=.06), own=lambda g, p: {'Chest': 1} if g == 'Pack' else None)
