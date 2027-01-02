"""THINGS OF KING NOLE'S PALACE, folder palace_things/.   python3 remake/tools/build_asset.py palace_things
Arch_Palace  the way out as a free standing arch (godot/marks.gd), after the drawn doors of 126 / 137: slim round golden pillars with red stones, a flat lintel with a silver skull; opening 32 wide, 47 high, origin = middle of the threshold, both faces alike."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G
from homeprops import Piece
from mathutils import Matrix, Vector as V3
G.start(); G.SMALL = True
import palacekit as K
def arch():
    P = Piece("Arch_Palace", 21); b, au, s = K.bronze(P), K.gold(P), K.stone(P); W = 18.6
    for sx in (-1, 1):
        x = sx * W; P.box(x - 3.6, x + 3.6, -3.6, 3.6, -1, 2.6, .5, K.cornice(P, 0), "x", 16); P.rings([((x, 0, z), r, None) for r, z in ((3.0, 2.4), (3.1, 3.4), (2.5, 4.4), (2.4, 41.0), (3.0, 42.2), (3.4, 43.4), (3.4, 44.6))], b, 20)
        for z in (12.0, 24.0, 36.0):
            P.rings([((x, 0, z + h), r, None) for r, h in ((2.4, -2.0), (2.95, -1.4), (2.95, 1.4), (2.4, 2.0))], au, 20)
            for sy in (-1, 1): K.stone_at(P, lambda u, o, v, sy=sy, x=x, z=z: V3((x - sy * u, sy * (2.9 + o), z + v)), 1.5, ('ruby', 'emerald', 'sapphire')[int(z // 12) - 1])
    P.box(-W - 4.6, W + 4.6, -3.7, 3.7, 44.6, 51.4, .7, K.brick(P), "x", 64); P.box(-W - 5.4, W + 5.4, -4.5, 4.5, 51.2, 53.4, .7, K.cornice(P, 1), "x", 16)
    for z in (45.2, 50.8): [P.box(-W - 4.9, W + 4.9, sy * 3.9 - .5, sy * 3.9 + .5, z - .5, z + .5, .3, au, "x", 16) for sy in (-1, 1)]
    for t in (0, math.pi):
        M = Matrix.Rotation(t, 4, "Z") @ Matrix.Translation((0, -3.6, 48.2)) @ Matrix.Scale(.42, 4); K.skull(P, M, 0, 0)
        for x in (-13.5, 13.5): K.cab(P, Matrix.Rotation(t, 4, "Z"), x, -3.9, 48.0, 1.7, "ruby")
    return P
def door():      # Door_Palace: the stone door between the halls (115 118 .. 121), after the enlarged drawing of 119: ONE sculpted demon's face (second form, user 2026-12-27: the first 'noch nicht gut', tubes laid on a blob): hair blown back from the jewel, V of
    # brows, slit red eyes, wrinkled snout, hollow cheeks, gaping mouth with fangs, long locks beside it; golden frame; slides up
    import numpy as np
    from sculptkit import Clay, shade_uv, ramp_map
    P = Piece("Door_Palace", 23); au, n = K.gold(P), K.night(P); X = lambda s, x, y, z: V3((s * x, -1.2 - y, z))
    def lit(nm, col, k):
        def make():
            m = G.material(nm, np.ones((8, 8, 3)) * np.array(col, float), .15); b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Emission Color"].default_value = (*[(c / 255) ** 2.2 for c in col], 1); b.inputs["Emission Strength"].default_value = k; return m
        return K.own(P, nm, make)
    eye, bone = lit("pal_eye", (236, 44, 20), 1.6), K.plain(P, "pal_fang", (206, 204, 190), .45, 0, .08, 853); st = K.own(P, "pal_demon", lambda: ramp_map("pal_demon", ((20, 20, 28), (62, 64, 80), (112, 114, 138), (176, 178, 204)), .55, 851, .10, .08))
    P.box(-16.2, 16.2, -1.4, 1.4, 0, 47, .5, K.cornice(P, 1), "x", 16)
    c = Clay(); b, t = c.blob, c.tube
    c.sheet([[X(1, x, .2, z) for x in np.linspace(-14.2, 14.2, 9)] for z in np.linspace(1.4, 45.6, 13)], 1.2)
    b(X(1, 0, .2, 24), 1.0, (9.8, 3.2, 15.5)); b(X(1, 0, 1.2, 33), 1.0, (7.6, 3.0, 5.0)); b(X(1, 0, 2.0, 22), 1.0, (6.2, 3.0, 6.0))
    t([X(1, 0, 3.8, 31.5), X(1, 0, 4.4, 27.5), X(1, 0, 5.2, 23.6), X(1, 0, 5.3, 21.6)], [1.1, 1.15, 1.6, 1.7], smooth=5)      # bridge and tip of the nose
    for z, w in ((29.4, 2.2), (27.7, 2.5), (26.0, 2.7)): t([X(-1, w, 3.4, z + .9), X(1, 0, 4.9, z - .3), X(1, w, 3.4, z + .9)], [.35, .62, .35], smooth=4)      # wrinkles over it
    t([X(1, 6.6, 2.0, 12.6), X(1, 5.4, 3.4, 16.4), X(1, 2.6, 4.4, 18.6), X(1, 0, 4.7, 18.0), X(1, -2.6, 4.4, 18.6), X(1, -5.4, 3.4, 16.4), X(1, -6.6, 2.0, 12.6)], [1.0, 1.25, 1.2, .95, 1.2, 1.25, 1.0], smooth=5)      # upper lip
    t([X(1, 6.6, 2.0, 12.6), X(1, 5.9, 2.7, 8.2), X(1, 3.4, 3.5, 5.0), X(1, 0, 3.9, 4.2), X(1, -3.4, 3.5, 5.0), X(1, -5.9, 2.7, 8.2), X(1, -6.6, 2.0, 12.6)], [1.0, 1.2, 1.45, 1.6, 1.45, 1.2, 1.0], smooth=5)      # jaw
    for s in (-1, 1):
        t([X(s, 11.4, 1.0, 35.0), X(s, 8.6, 2.6, 32.6), X(s, 5.2, 3.9, 29.8), X(s, 1.7, 4.6, 27.2)], [.7, 1.35, 1.75, 1.2], smooth=5)      # brow
        t([X(s, 8.6, 2.0, 35.6), X(s, 5.4, 3.2, 33.2), X(s, 1.8, 3.6, 30.8)], [.4, .8, .5], smooth=5)
        t([X(s, 8.8, 1.8, 26.4), X(s, 6.2, 3.1, 24.0), X(s, 3.0, 3.7, 24.2)], [.6, .85, .5], smooth=4)      # under the eye
        t([X(s, 10.2, 1.0, 26.0), X(s, 7.8, 3.0, 22.4), X(s, 5.0, 3.6, 19.4)], [1.2, 1.9, 1.1], smooth=5); b(X(s, 2.1, 4.6, 21.2), 1.5, (1.05, .85, .95))      # cheek bone, side of the nose
        t([X(s, 8.6, 1.6, 20.6), X(s, 8.8, 2.0, 15.0), X(s, 7.6, 2.0, 9.6), X(s, 5.0, 2.4, 4.6)], [.7, 1.0, .9, .6], smooth=5)      # fold from the cheek to the chin
        for q, r in ((((2.6, 2.4, 35.2), (4.6, 3.2, 39.2), (8.4, 2.8, 42.2), (13.0, 1.4, 43.6)), 1.15), (((4.8, 2.4, 35.0), (7.4, 3.0, 38.0), (10.6, 2.4, 39.6), (13.6, 1.2, 39.4)), 1.1), (((7.6, 2.0, 34.6), (10.2, 2.4, 36.0), (13.2, 1.2, 35.0)), .95),
                     (((2.0, 2.0, 41.4), (4.4, 2.2, 43.2), (8.4, 1.2, 44.4)), .8), (((11.0, 1.4, 33.0), (12.7, 2.0, 28.0), (11.3, 1.9, 22.0), (12.8, 1.6, 15.5), (11.6, 1.2, 9.0), (12.9, .6, 3.6)), 1.25), (((10.2, 1.6, 21.0), (10.6, 2.2, 16.0), (9.4, 1.9, 11.0), (10.3, 1.4, 6.6), (9.0, .6, 2.8)), 1.0),
                     (((4.4, 2.0, 5.0), (6.8, 1.4, 3.4), (7.6, .5, 2.2)), .7)):      # hair and beard, every lock runs out into a point
            t([X(s, *k) for k in q], [r * (.8, 1.0, .9, .7, .45, .25)[k] if k < len(q) - 1 else .28 for k in range(len(q))], smooth=5)
    # hollows: eyes, mouth, nostrils
    cut = [((s * 4.9, 26.8), (3.4, 1.25), math.radians(s * 30), 1.9) for s in (-1, 1)] + [((0, 11.0), (4.7, 5.6), 0, 3.4)] + [((s * 1.7, 20.3), (.75, .55), 0, 1.0) for s in (-1, 1)] + [((s * 6.8, 17.4), (.7, 2.6), math.radians(s * -28), .7) for s in (-1, 1)]
    def push(p, nn):
        for (x, z), (w, h), a, d in cut:
            u, v = p.x - x, p.z - z; e = ((u * math.cos(a) + v * math.sin(a)) / w) ** 2 + ((v * math.cos(a) - u * math.sin(a)) / h) ** 2
            if e < 2.2: p.y += d * math.exp(-e * e)
        return p
    look = shade_uv(lambda p, nn: .10 + .115 * max(0, -1.2 - p.y) + .22 * max(0, nn.z) + .10 * max(0, -nn.y))
    a, k0 = len(P.v), len(P.f); c.into(P, st, .24, 3, 9000, uv=look, push=push)
    for s in (-1, 1):
        P.tube([X(s, x, y, z) for x, y, z in ((2.6, 2.5, 25.5), (4.8, 2.7, 26.6), (7.2, 1.9, 28.3))], [.35, .95, .25], eye, 10); P.blob(X(s, 4.5, 3.35, 26.4), .42, n, (.7, .6, 1.3), 10, 7)
        for x, z, l, r in ((3.7, 17.0, 5.0, .95), (1.7, 17.6, 2.2, .6)): P.tube([X(s, x, 2.9, z), X(s, x * .97, 3.2, z - l * .55), X(s, x * .9, 2.9, z - l)], [r, r * .7, .06], bone, 9)      # fangs above
        for x, z, l, r in ((3.0, 5.4, 3.6, .8), (1.1, 5.0, 1.7, .55)): P.tube([X(s, x, 2.7, z), X(s, x * 1.02, 2.9, z + l * .55), X(s, x * .95, 2.6, z + l)], [r, r * .7, .06], bone, 9)
    P.blob(X(1, 0, .9, 11.0), 1.0, n, (4.4, .7, 5.2), 20, 12)      # the dark of the mouth
    P.blob(X(1, 0, 2.4, 38.2), 1.0, au, (4.3, 1.4, 4.3), 24, 12); K.stone_at(P, lambda u, o, v: V3((u, -1.2 - 2.9 - o, 38.2 + v)), 3.6, "emerald", "oct")
    for x0, x1, z0, z1 in ((-16.2, 16.2, 0, 2.2), (-16.2, 16.2, 44.8, 47), (-16.2, -14, 1, 46), (14, 16.2, 1, 46)): P.box(x0, x1, -3.0, -1.0, z0, z1, .5, au, "x", 16)
    for x in (-15.1, 15.1): [P.blob((x, -3.0, z), 1.55, au, (1, .8, 1), 16, 10) for z in (1.3, 45.7)]
    # the other side alike
    v, f = len(P.v), len(P.f)
    for q in range(v): p = P.v[q]; P.v.append((-p[0], -p[1], p[2]))
    uv, at = list(P.uv), 0
    for q in range(f): F = P.f[q]; P.f.append([i + v for i in F]); P.s.append(P.s[q]); P.uv += uv[at:at + len(F)]; at += len(F)
    return P
def door_demon():      # Door_Demon: the door of 115 118 120 is the picture of the horned demon (drawing of 118), both sides alike, origin as Door_Palace
    P = Piece("Door_Demon", 24); P.box(-16.2, 16.2, -1.4, 1.4, 0, 47, .5, K.cornice(P, 1), "x", 16); D = Matrix.Diagonal((1, 1, 1.044, 1))
    for t in (0, math.pi): K.demon(P, Matrix.Rotation(t, 4, "Z") @ Matrix.Translation((0, -.9, 23.5)) @ D, 0, 0, .72)
    return P
q_ = door_demon().build(44); G.export(q_, "Door_Demon")
o = arch().build(44); G.export(o, "Arch_Palace"); d_ = door().build(44); G.export(d_, "Door_Palace"); G.group_sheet([d_], "tore", 230, (900, 760), ((-24, 20),), 24, 8, (.12, .12, .13))
