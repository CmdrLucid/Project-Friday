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
            for sy in (-1, 1): P.blob((x, sy * 2.95, z), 1.0, s, (1.25, .7, 1.25), 14, 9)
    P.box(-W - 4.6, W + 4.6, -3.7, 3.7, 44.6, 51.4, .7, K.brick(P), "x", 64); P.box(-W - 5.4, W + 5.4, -4.5, 4.5, 51.2, 53.4, .7, K.cornice(P, 1), "x", 16)
    for z in (45.2, 50.8): [P.box(-W - 4.9, W + 4.9, sy * 3.9 - .5, sy * 3.9 + .5, z - .5, z + .5, .3, au, "x", 16) for sy in (-1, 1)]
    for t in (0, math.pi):
        M = Matrix.Rotation(t, 4, "Z") @ Matrix.Translation((0, -3.6, 48.2)) @ Matrix.Scale(.42, 4); K.skull(P, M, 0, 0)
        for x in (-13.5, 13.5): P.blob(Matrix.Rotation(t, 4, "Z") @ V3((x, -4.0, 48.0)), 1.0, s, (1.5, .8, 1.5), 14, 9)
    return P
o = arch().build(44); G.export(o, "Arch_Palace"); G.group_sheet([o], "tore", 230, (900, 760), ((-24, 20),), 24, 8, (.12, .12, .13))
