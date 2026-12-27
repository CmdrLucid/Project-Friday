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
def door():      # Door_Palace: the stone door between the halls (115 118 .. 121), after the enlarged drawing of 119: a demon's face of grey stone, slanting red eyes, a green jewel on the brow, a beard of strands, golden frame; slides up
    import numpy as np
    P = Piece("Door_Palace", 23); au, n = K.gold(P), K.night(P); st, li = K.plain(P, "pal_demon", (92, 94, 112), .62, 0, .16, 851), K.plain(P, "pal_demon_hi", (134, 138, 164), .5, .05, .12, 852)
    def lit(nm, col, k):
        def make():
            m = G.material(nm, np.ones((8, 8, 3)) * np.array(col, float), .15); b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Emission Color"].default_value = (*[(c / 255) ** 2.2 for c in col], 1); b.inputs["Emission Strength"].default_value = k; return m
        return K.own(P, nm, make)
    eye, gem = lit("pal_eye", (236, 44, 20), 1.6), lit("pal_gem", (30, 190, 50), .5); P.box(-16.2, 16.2, -1.6, 1.6, 0, 47, .5, K.cornice(P, 1), "x", 16)
    for t in (0, math.pi):
        M = Matrix.Rotation(t, 4, "Z"); at = lambda x, y, z: M @ V3((x, -1.4 - y, z)); X = lambda a, b: (a, b); sm = 1.0
        for a, b, c, d in ((-16, 16, 0, 2), (-16, 16, 45, 47), (-16, -13.8, 2, 45), (13.8, 16, 2, 45)): P.box(a, b, -3.0, -1.2, c, d, .4, au, "x", 16, M=M)
        P.blob(at(0, .2, 23), 1.0, st, (10.2, 2.6, 17), 28, 20)                                                        # the head
        for sx in (-1, 1):
            P.blob(at(sx * 5.4, 1.5, 19.5), 1.0, st, (4.4, 2.2, 5.0), 18, 12); P.blob(at(sx * 6.6, .8, 33.5), 1.0, st, (4.6, 2.0, 5.2), 18, 12)      # cheeks, temples
            P.tube([at(sx * u, y, z) for u, y, z in ((1.2, 3.3, 27.2), (4.2, 3.6, 28.0), (7.6, 2.8, 30.6), (10.8, 1.4, 34.6))], [1.5, 1.7, 1.4, .7], li, 10)      # brow
            P.blob(at(sx * 4.6, 2.7, 25.6), 1.0, n, (3.4, 1.0, 1.9), 16, 10); P.tube([at(sx * u, y, z) for u, y, z in ((2.2, 3.5, 24.3), (4.6, 3.8, 25.4), (7.0, 3.1, 27.2))], [.5, 1.15, .4], eye, 10)
            P.tube([at(sx * u, y, z) for u, y, z in ((1.0, 4.4, 20.6), (2.3, 4.0, 19.6), (2.6, 3.4, 21.2))], [.9, 1.1, .6], li, 8)      # nostril
            P.tube([at(sx * u, y, z) for u, y, z in ((2.8, 3.2, 17.4), (6.6, 2.9, 14.6), (9.4, 1.7, 8.8), (10.6, .8, 3.6))], [1.0, 1.5, 1.2, .5], li, 10)      # moustache
            P.tube([at(sx * u, y, z) for u, y, z in ((7.8, 1.0, 40.6), (10.6, 1.4, 39.0), (12.0, 1.2, 33.6), (11.2, .8, 28.0), (12.4, .7, 23.0))], [.7, 1.2, 1.2, .9, .4], li, 9)      # hair
            P.tube([at(sx * u, y, z) for u, y, z in ((4.0, 1.8, 41.4), (7.2, 2.2, 41.8), (9.4, 1.6, 37.4), (8.6, 1.6, 33.6))], [.6, 1.0, .9, .4], li, 9)
            P.tube([at(sx * u, y, z) for u, y, z in ((11.4, 1.0, 21.0), (12.4, 1.2, 15.0), (11.6, 1.0, 9.0), (12.2, .6, 3.8))], [.5, 1.0, .9, .4], st, 8)
        P.tube([at(0, y, z) for y, z in ((3.4, 29.0), (4.6, 24.6), (5.6, 20.8), (4.4, 18.8))], [1.0, 1.4, 1.9, .9], li, 12)      # nose
        P.blob(at(0, 2.6, 15.4), 1.0, n, (4.6, 1.2, 1.5), 16, 8); [P.box(q - .55, q + .55, -5.0, -4.0, 14.9, 16.4, .2, li, "x", 16, M=M) for q in (-3.0, -1.5, 0, 1.5, 3.0)]      # mouth, teeth
        for q, l in ((-6.2, 4.4), (-3.8, 3.2), (-1.3, 2.6), (1.3, 2.6), (3.8, 3.2), (6.2, 4.4)): P.tube([at(q * .8, 2.6, 13.6), at(q, 2.4, 9.6), at(q * 1.06, 1.6, l)], [.9, 1.1, .35], li if int(abs(q)) % 2 else st, 8)      # beard
        P.blob(at(0, 2.2, 37.6), 1.0, au, (4.1, 1.3, 4.1), 24, 12); K.stone_at(P, lambda u, o, v, at=at: at(u, 2.6 + o, 37.6 + v), 3.5, "emerald", "oct")
    return P
o = arch().build(44); G.export(o, "Arch_Palace"); d_ = door().build(44); G.export(d_, "Door_Palace"); G.group_sheet([d_], "tore", 230, (900, 760), ((-24, 20),), 24, 8, (.12, .12, .13))
