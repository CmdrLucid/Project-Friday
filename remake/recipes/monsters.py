"""Enemies on two legs, on lib/monsterkit.py after their sprites (2026-12-23, user: 'die restlichen Gegner', on my own).  Blender 5.2, factory startup;  -- NAME ... [--preview], without a name all.
Each writes game/near/monsters/<Name>.glb with Stand, Walk, Attack, Hit.  Colours of the game's variants = one file each (Knight_Gold, Knight_White, ...)."""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1]/'lib')]
from monsters_base import *
from manual_monsters import knight, lizard, skeleton, giant               # drawn large in the manual
from manual_monsters2 import golem, mummy, ninja, unicorn


# OLD, not used any more: quake_moves.py (2026-12-26) writes Quake_Grey / _Gold now
# ---- QUAKE (types 167 grey, 171 gold; graphic $0A): horned skull mask, broad as a gate, left forearm a pile of stone blocks he smashes on the ground, short rod in the right --------------------------------------------------------------------------------
def quake(name, a_, al, ad, cl, cld, bone):
    start(hip=(3.4, 1.0, 17.0), knee=(5.0, -1.4, 10.6), ankle=(5.0, 1.2, 3.6), shoulder=(9.6, -.8, 30.4), elbow=(12.8, .4, 23.2), wrist=(12.8, -3.0, 17.0), neck=(0, -3.0, 33), waist=(0, .9, 21), hips=(0, 1.0, 17.4))
    k = clay('Body', a_, [(0, 1.0, 18, 5.6, 4.6, 3.6), (0, .6, 22, 6.0, 4.9, 4.2), (0, 0, 28, 8.6, 6.0, 5.6), (0, 1.8, 30.4, 8.2, 5.2, 4.4), ('s', 3.9, -4.0, 28.6, 4.0, 2.2, 3.0), ('s', [(4.0, -.4, 32, 3.1), (9.0, -.8, 31, 3.1)]), [(0, -.8, 32, 3.4), (0, -3.6, 33.6, 3.0)]], .24, 7, 5200)
    hit = lambda t, z, d: (lambda h: (h[0] if h[0] else V((sin(t)*7, -cos(t)*5, z)))+V((sin(t), -cos(t), 0))*d)(k.tree.ray_cast(V((sin(t)*24, .4-cos(t)*24, z)), V((-sin(t), cos(t), 0))))
    sculpt.group = 'Harness'
    for t0, t1 in ((-.75, .55), (.75, -.55)): line(ad, [(*hit(t0+(t1-t0)*u, 32.0-11.5*u, .25), 0 if u in (0, 1) else 1.1, .32) for u in (i/12 for i in range(13))], X, 9, 1); line(ad, [(*hit(pi+(t0+(t1-t0)*u), 32.0-11.5*u, .25), 0 if u in (0, 1) else 1.1, .32) for u in (i/12 for i in range(13))], X, 9, 1)
    turned(al, hit(0, 26.2, .3), -Y, [(0, 1.8), (.5, 1.6), (.9, .8), (1.0, 0)], 22)
    sculpt.group = 'Belt'
    for i in range(3): line((al, a_, al)[i], [(*V((6.3*sin(t), .9-5.4*cos(t), 20.0-1.05*i)), .62, .55) for t in (tau*j/40 for j in range(41))], Z, 10, 1)
    kilt(cl, 18.0, 13.2, 7.0, 5.9, 1.0, jag=.6, folds=13, dark=cld, teeth=8)
    for sg in (-1, 1):
        sculpt.group = 'Flap_F' if sg < 0 else 'Flap_B'; g = [[V((x*(2.4-.2*v), 1.0+sg*(5.9+1.2*v*(1-v*.4)+.24*sin(6*x+1)*v), 18.6-9.0*v-.3*abs(sin(4*x))*v)) for x in (-1+2*j/14 for j in range(15))] for v in (i/12 for i in range(13))]
        patch(cl, g, lambda a, b: .82+.18*sin(b*15)); patch(cld, [[q-V((0, sg*.22, 0)) for q in w][::-1] for w in g], lambda a, b: .7)
    legs(a_, (3.6, 3.1, 2.4, 2.3, 1.7), 'boot', 1.35, foot_c=al, tris=1600)
    for s in sides:
        H, K, A = [m_(J[q], s) for q in ('hip', 'knee', 'ankle')]; d = (A-K).normalized(); sculpt.group = 'Shin_%d' % s
        for i in range(4): ring((ad, al)[i % 2], K+d*(1.6+1.25*i), d, 2.45-.14*i, .58, .34, 24, 8)
        sculpt.group = 'Shin_%d' % s; egg(al, K+V((0, -1.7, .2)), (1.7, 1.1, 1.6), n=18, r=11)
        S, E, W = arm_path(s); sculpt.group = 'Plate_%d' % s; ax = V((s*.65, 0, .75)).normalized(); c = S+V((s*.8, 0, .6)); R = 4.4 if s < 0 else 4.9
        turned(al, c, ax, [(R*cos(q), R*sin(q)) for q in (pi*.60*i/12 for i in range(13))]+[(-1.6, R*.86)], 32); ring(ad, c-ax*1.3, ax, R*.95, .30, .24, 32, 8)
    arms(a_, (3.3, 2.7, 2.1, 2.2, 1.6), 'fist', 1.32, .62, al, .9, 2000)
    # the stone arm: three blocks with worn edges round upper arm, forearm and fist
    def block(group, c, x, y, z, r_, col):
        sculpt.group = group; rows = []
        for i in range(15):
            v = -1+i/7; hz = max(-1, min(1, v*1.12)); k_ = 1-max(0, abs(v)*1.12-1)*2.2-.10*max(0, abs(hz)-.8)/.2; row = []
            for j in range(32):
                t = tau*j/32; q = (abs(cos(t))**5+abs(sin(t))**5)**(-1/5); row.append(sculpt.vertex(V(c)+M.Rotation(r_, 3, 'Y')@V((x*q*cos(t)*k_, y*q*sin(t)*k_, z*hz)), col, .80+.20*(hz*.5+.5)))
            rows.append(row)
        o = V(c); rows.insert(0, [sculpt.vertex(o+M.Rotation(r_, 3, 'Y')@V((0, 0, -z*1.01)), col, .7)]); rows.append([sculpt.vertex(o+M.Rotation(r_, 3, 'Y')@V((0, 0, z*1.01)), col)]); sculpt.mesh.surface(rows)
        for a, b, h in ((.4, 1.02, .3), (-.5, 1.02, -.4), (1.02, .3, .2)): egg(ad, o+V((x*a, -y*b, z*h)), (.42, .42, .42), n=9, r=6)
    S, E, W = arm_path(1); f = (W-E).normalized()
    block('Upper_1', S.lerp(E, .60)+V((.5, 0, 0)), 4.0, 4.0, 2.7, -.25, a_); block('Fore_1', E.lerp(W, .28)+V((.4, 0, 0)), 4.5, 4.5, 2.7, -.05, al); block('Fore_1', W+f*1.2+V((.3, 0, 0)), 4.2, 4.2, 3.2, 0, a_)
    # skull mask with horns
    sculpt.group = 'Head'; o = V((0, -5.0, 35.4))
    skull(bone, al, ad, 'ff4a2a', o, 1.45)
    sculpt.group = 'Helmet'; rows = []
    for i in range(9): q = pi*.50*i/8; rows.append([sculpt.vertex(o+V((4.35*sin(q)*sin(t), .5-4.7*sin(q)*cos(t), 1.6+3.6*cos(q))), a_, .8+.2*cos(q)) for t in (tau*j/34 for j in range(34))] if i else [sculpt.vertex(o+V((0, .5, 5.2)), a_)])
    rows.append([sculpt.vertex(o+V((3.8*sin(t), .5-4.1*cos(t), 1.5)), ad, .5) for t in (tau*j/34 for j in range(34))]); sculpt.mesh.surface(rows)
    line(al, [(*(o+V((4.4*sin(t), .5-4.75*cos(t), 1.75))), .42, .30) for t in (tau*j/34 for j in range(35))], Z, 9, 1); line(al, [(*(o+V((0, -4.1, 2.0))), 0), (*(o+V((0, -3.6, 3.6))), .5), (*(o+V((0, 0, 5.4))), .5), (*(o+V((0, 4.0, 4.0))), .5), (*(o+V((0, 5.1, 2.0))), 0)], X, 9, 4)
    for s in sides: line(bone, [(*(o+V((s*3.7, .4, 2.8))), 0), (*(o+V((s*4.2, .4, 3.0))), 1.05), (*(o+V((s*6.2, .1, 3.9))), .85), (*(o+V((s*6.9, -.4, 6.4))), .5), (*(o+V((s*6.2, -.8, 8.2))), 0)], Y, 13, 4); ring(ad, o+V((s*4.4, .4, 3.05)), V((s, 0, .3)), 1.1, .26, .2, 18, 7)
    def rod(gr, d, kn):
        w = d.cross(kn).normalized(); at = lambda q: gr+d*q; sculpt.group = 'Metal_Rod'; line(ad, [(*at(-4.2), 0), (*at(-4.0), .60), (*at(5.0), .60), (*at(5.2), 0)], w, 12, 2)
        for q in (-4.2, 5.4): egg(al, at(q), (1.15, 1.15, 1.15), n=16, r=10)
        for q in (-2.6, 3.4): ring(al, at(q), d, .68, .3, .2, 16, 7)
    def flaps(group, p):
        n = 'F' if group.endswith('F') else 'B'; a = 1-step(16.0, 18.4, p.z); return {'Hips': 1-a, 'Flap'+n: a}
    r = finish(name, 'monsters', rod, dict(Harness='Chest', Flap=flaps, Glow='Head', Jaw='Head'), {}, None, neck=(33, 3.2), wmetal={'Metal_': (.4, .45)}, extra=[('FlapF', V((0, -4.8, 17.6)), V((0, -5, 9)), 'Hips'), ('FlapB', V((0, 6.6, 17.6)), V((0, 6.6, 9)), 'Hips')])
    mv = Moves(r, .08, ((-1.8, -7.0, -9.0), (.55, -.80, .10), (-.8, .8, -.3)), 1.8, 1.3, .8, .55, lambda m, c, f: flap(r, m, 17.6, -4.8, 6.6), edge=(0, -.3, 1), wide=.4)
    U = dict(l=(-4.2, -6.8, 11.4), lp=(1, .2, .2), g=(-1.6, -8.0, -3.0), d=(.3, -.9, .3), chest=(-.16, 0, .16), hip=(0, 1.0, -.8), head=(.12, 0, -.1)); D = dict(l=(-3.6, -12.4, -6.8), lp=(1, .3, .1), g=(-2.4, 2.0, -9.6), d=(.2, -.9, -.2), chest=(.40, 0, -.10), hip=(0, -2.2, -3.6), fr=(-5.4, 4.0, 0, -.2, -.2), fl=(5.4, -3.6, 0, 0, 0), head=(-.30, 0, .1))
    mv.run([mv.keys('Attack', [(0, {}, 's'), (24, U, 's'), (38, dict(U, chest=(-.2, 0, .18)), 's'), (46, D, 'i'), (60, D, 's'), (94, {}, 's')]), mv.hit()], (32, 47), (330, 330), marks=dict(hit_at=46/60))


if __name__ == '__main__':
    go('Knight_Gold', knight, 'd99a34', 'ffd98a', '8a5a18', '3a2410', '2f58d8', '8a9cf8', '35b0c0')
    go('Knight_White', knight, 'a4a6ac', 'e4e6ea', '66686e', '26262c', 'c0221c', 'f0584a', 'e8862a')
    go('Knight_Teal', knight, '3f9a7e', '8ed8bc', '1f5a4a', '10261f', 'c0a45a', 'f0dc9a', 'e8862a')
    go('Ninja_Black', ninja, '26454a', '3f6468', '142a2e', '2f5a34', 'a87a52', 'c99a70', '2f6a3a')
    go('Ninja_Red', ninja, 'b0201c', 'd84a3a', '5a1410', '2a6ab0', '8a8c90', 'c4c6ca', '2a6ab0')
    go('Ninja_Violet', ninja, '6a3cc0', '9468e8', '34186a', '9468e8', 'd8486a', 'f49ab0', 'd8486a')
    go('Lizard_Green', lizard, '41703a', '6f9a52', '274a22', 'b9bf92', '8a5426', 'c0904a', '4a2a12')
    go('Lizard_Red', lizard, 'b03a1e', 'dc6a44', '6a1c0c', 'e4c4a4', '5a5a60', '9a9aa0', '2c2c32')
    go('Lizard_Blue', lizard, '5c64a0', '8a92cc', '30365e', 'c0c4dc', '8a5426', 'c0904a', '4a2a12')
    go('Mummy_White', mummy, 'c4c2ba', '8a8880', 'e6e4dc', '5a9068', 'ff3a5a')
    go('Mummy_Green', mummy, '3f9a6a', '1f5a3c', '8ad8a8', 'a8622a', 'ffb02a')
    go('Mummy_Red', mummy, 'b8582a', '6a2810', 'e89a5a', '8a5ad8', '4ad0ff')
    go('Skeleton_White', skeleton, 'c2bca8', 'e6e0cc', '8c8672', 'c9862a', 'f4c04a', 'ff4a2a')
    go('Skeleton_Violet', skeleton, '8a5ac4', 'b48ae8', '4a2c7c', 'b84028', 'e8705a', 'ffd84a')
    go('Skeleton_Green', skeleton, '3a8a74', '6cc4a8', '1a4e42', '2a70c8', '7ac0ff', 'ff4a2a')
    go('Giant_Violet', giant, '8a3cc0', 'b474e0', '4a1c74', '3f7a62', '1f4a3c', 'e0982a', 'd9a03a', '3f6a58')
    go('Giant_Brown', giant, 'a0643c', 'cc9468', '5a341c', '4a7a4a', '28482a', 'd9a03a', '8a8a3a', '4c4e1c')
    go('Giant_Black', giant, '6a6a70', '9c9ca4', '34343a', 'd8364f', '84162c', 'e0982a', 'ec6426', '8a2c10')
    go('Golem_Green', golem, '2a8464', '52b08c', '14493a', 'ff3a20')
    go('Golem_White', golem, 'b0a4a0', 'd8cec8', '6c6260', 'ff5a20')
    go('Golem_Gold', golem, 'c08a26', 'ecbc58', '6e4a10', 'ff3a20')
    if 'old_quake' in sys.argv: go('Quake_Grey', quake, '8b8e96', 'bcbfc6', '3c3e46', '9a7c5a'*0+'74767e', '44464e', 'e8e2d0')
    if 'old_quake' in sys.argv: go('Quake_Gold', quake, 'd8a468', 'f6d8a4', '8a5a2c', 'f0d0a0', '9a6a3a', 'fff0d0')
    go('Unicorn_Blue', unicorn, '5a86cc', '8ab4f0', '2c4a80', '3a3a44', '8a8a96', '7a7c84', 'b0b2ba', '3a3c44', 'c98a2a')
    go('Unicorn_Red', unicorn, 'd0401c', 'f4754a', '7a1c0a', '8a3c18', 'd87a3c', 'c06a30', 'eca058', '5a2c10', '3a9a62')
    go('Unicorn_Green', unicorn, '76b030', 'a8dc60', '3f6816', '8a4c1c', 'd08a40', 'a86a2c', 'd89c50', '5a3414', 'b8501c')
