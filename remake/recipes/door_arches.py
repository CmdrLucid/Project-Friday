"""THE WAY OUT AS A FREE STANDING ARCH (2026-12-24): when the wall of a room fades before the camera its doors stay as an arch of the area's own stone (godot/marks.gd).   python3 remake/tools/build_asset.py door_arches   (ONLY=Name[,Name])
Arch_Cave (waterfall shrine: boulders), Arch_Nole (King Nole's cave, thieves without dressed edges: the brown rock), Arch_Keep (dungeon of Mercator and crypt: dressed stones), Arch_Mir (Mir Tower: blue frame stones).
The swamp shrine and the dressed doors of the thieves' hideout are cut out of the wall itself.  Opening 32 wide, 47 high, origin = middle of the threshold, both faces alike (front -y)."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import numpy as np
import gameprop as G
from homeprops import Piece
from mathutils import Matrix, Vector as V3
G.start(); G.SMALL = True
import cavekit as C, nolekit as K, kerkerkit as D, mirkit as T
ONLY = [n for n in os.environ.get("ONLY", "").split(",") if n]; I = Matrix.Identity(4); W, FOOT = 18.4, 29.0      # half width to the middle of the stones, where the round part begins
def way(n_side, n_arc):
    """middle, angle and length of every stone from the left foot over the arch to the right foot"""
    h = FOOT / n_side; o = [(-W, h * (i + .5), math.pi / 2, h) for i in range(n_side)]; s = math.pi * W / n_arc
    o += [(-W * math.cos(a), FOOT + W * math.sin(a), math.pi / 2 - a, s) for a in (math.pi * (i + .5) / n_arc for i in range(n_arc))]
    return o + [(W, h * (n_side - i - .5), -math.pi / 2, h) for i in range(n_side)]
def dressed(name, slot, thick, deep, n_side=4, n_arc=9):
    P = Piece(name, 7); s = slot(P); g = np.random.default_rng(7)
    for k, (x, z, a, l) in enumerate(way(n_side, n_arc)):
        t = thick * (1.12 if k % 2 else 1.0); M = Matrix.Translation((x, 0, z)) @ Matrix.Rotation(-a, 4, "Y"); P.box(-l / 2 + .12, l / 2 - .12, -deep, deep, -t / 2, t / 2, .75, s, "x", 16, off=(g.random(), g.random()), M=M)
    return P
def cave():
    P = Piece("Arch_Cave", 8); g = np.random.default_rng(8)
    for x, z, a, l in way(3, 6):
        r = l * g.uniform(.62, .74); k = int(g.integers(4)); t = g.uniform(-.4, .4); st = g.bit_generator.state
        for M in (I, Matrix.Rotation(math.pi, 4, "Z")): g.bit_generator.state = st; C.lump(P, x if M is I else -x, z, r, r * .95, r * .8, C.boulder_mat(P, k), g, M, t, .1, 14, 7)
    return P
def nole():
    P = Piece("Arch_Nole", 9); g = np.random.default_rng(9)
    for x, z, a, l in way(4, 8): K.ball(P, V3((x + g.uniform(-.8, .8), g.uniform(-1, 1), z)), l * g.uniform(.72, .86), g, g.random() < .3)
    for sx in (-1, 1): [K.ball(P, V3((sx * (W + g.uniform(-2, 5)), g.uniform(-6, 6), 1.2)), g.uniform(2.2, 3.6), g) for _ in range(4)]
    return P
L = {"Arch_Cave": cave, "Arch_Nole": nole, "Arch_Keep": lambda: dressed("Arch_Keep", D.dressed, 5.6, 3.2), "Arch_Mir": lambda: dressed("Arch_Mir", T.framestone, 5.4, 3.0, 5, 11)}; objs = []
for n, f in L.items():
    if ONLY and n not in ONLY: continue
    o = f().build(44); G.export(o, n); objs.append(o)
G.group_sheet(objs, "tore", 230, (1700, 760), ((-24, 20),), 24, 8, (.12, .12, .13))
