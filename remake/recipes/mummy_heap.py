"""MUMMY, UNWOUND (enemies 35 36 37; EnemyAI_Mummy1 $1A7B0E state $22, pose $500): it falls into a heap of its own bandages, lies in wait and winds itself up again when Nigel is near.   python3 remake/tools/build_asset.py mummy_heap   (ONLY=Name)
A flat pile of loops of bandage, a few ends lie about; about 22 wide, 6 high.  Heap_White / Heap_Green / Heap_Red: colours of recipes/monsters.py mummy.  Origin = middle on the ground."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G
from homeprops import Piece, tau
from joinery import plain
from mathutils import Vector as V3
G.start(); G.SMALL = True; ONLY = os.environ.get("ONLY", ""); objs = []
hexa = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def make(name, a, b, c):
    P = Piece(name, 35); g = np.random.default_rng(5); M = [plain(P, "%s_%d" % (name.lower(), k), hexa(v), .95, 0, .14, 7 + k) for k, v in enumerate((a, b, c))]
    P.blob((0, 0, 0), 7.0, M[1], (1.1, .85, .30), 20, 8, .05)
    for i in range(11):                                              # loops, the wide ones below
        u = i / 10; R = 8.6 - 5.2 * u; ox, oy = g.uniform(-1.6, 1.6), g.uniform(-1.2, 1.2); z = .7 + 4.0 * u; ph = g.uniform(0, tau); el = g.uniform(.62, .85); tilt = g.uniform(-.16, .16); L = []
        for j in range(27):
            t = ph + tau * 1.06 * j / 26; L.append((V3((ox + R * math.cos(t), oy + R * el * math.sin(t), max(.55, z + tilt * R * math.cos(t) + .35 * math.sin(3 * t)))), .30 if j in (0, 26) else 1.02 - .22 * u, None))
        P.rings(L, M[i % 3 if i % 3 != 1 else 0], 9)
    for k, (x, y, d) in enumerate(((8.0, 2.0, .3), (-7.6, -3.0, 3.6), (1.0, -6.4, 4.9))):      # loose ends on the floor
        L = [(V3((x + 6.5 * u * math.cos(d + .9 * math.sin(4 * u)), y + 6.5 * u * math.sin(d + .9 * math.sin(4 * u)), .5)), .75 * (1 - .75 * u ** 3), None) for u in (q / 12 for q in range(13))]
        P.rings(L, M[(k * 2) % 3], 8)
    return P
L_ = {"Heap_White": ('c4c2ba', '8a8880', 'e6e4dc'), "Heap_Green": ('3f9a6a', '1f5a3c', '8ad8a8'), "Heap_Red": ('b8582a', '6a2810', 'e89a5a')}
for k, v in L_.items():
    if ONLY and k not in ONLY.split(","): continue
    objs.append(make(k, *v).done())
G.group_sheet(objs, "bandagen", 80, (1500, 600), ((20, 32),), samples=24, gap=6, floor=(.10, .09, .07))
