"""MUSHROOMS ASLEEP (enemies 54 55 56 before they wake, and the false ones that never do; user 2026-12-24).   python3 remake/tools/build_asset.py mushroom_buds   (ONLY=Name)
As in the sprite (graphic $1C, 15 x 11): three small mushrooms close together on a little heap of earth, a big one in the middle, a low one before it, a leaf-like flat one beside it; about 15 wide, 10 high.
Buds_Green / Buds_Red / Buds_Black: colours of the figures (recipes/creatures.py mushroom).  Origin = middle on the ground."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G
from homeprops import Piece, tau
from joinery import plain
from mathutils import Vector as V3
G.start(); G.SMALL = True; ONLY = os.environ.get("ONLY", ""); objs = []
hexa = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def bud(P, x, y, h, r, lean, cap, dark, spot, stem, seed):
    g = np.random.default_rng(seed); dx, dy = lean; L = []
    for i in range(6): t = i / 5; L.append(V3((x + dx * t * t, y + dy * t * t, -.4 + (h - r * .55) * t)))      # the stem, thicker at its foot
    P.rings([(q, r * (.66 - .24 * i / 5), None) for i, q in enumerate(L)], stem, 14)
    top = L[-1]; m = 10; T = []                                       # the cap: a dome with a rolled brim
    for j in range(m + 1): a = max(.03, j / m * 1.85); T.append((top + V3((dx * .1 * j / m, dy * .1 * j / m, r * .92 * math.cos(a))), r * math.sin(min(a, 1.57)) * (1 if a < 1.57 else 1 - (a - 1.57) * 1.1), None))
    P.rings(T[::-1], cap, 22)
    P.blob(top + V3((0, 0, -r * .16)), r * .86, dark, (1, 1, .22), 16, 6)
    for k in range(6): a = g.uniform(0, tau); b = g.uniform(.35, 1.15); c = V3((math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), math.cos(b) * .92)); P.blob(top + c * r * .98, r * g.uniform(.10, .17), spot, (1, 1, .7), 9, 6)
def make(name, cap, capd, spot, stem):
    P = Piece(name, 54); c, d, s, w, e = (plain(P, "%s_%s" % (name.lower(), k), hexa(v), q, 0, .10, 7) for k, v, q in (("cap", cap, .55), ("under", capd, .8), ("spot", spot, .6), ("stem", stem, .8), ("earth", "6a4a26", 1.0)))
    P.blob((0, 0, 0), 6.6, e, (1.12, .92, .20), 20, 8, .05)
    bud(P, 0, 1.2, 9.6, 4.0, (.4, .3), c, d, s, w, 1); bud(P, -4.4, -1.0, 6.0, 2.9, (-1.0, -.3), c, d, s, w, 2); bud(P, 3.9, -2.0, 5.0, 2.6, (.9, -.5), c, d, s, w, 3)
    return P
L_ = {"Buds_Green": ('6a9a48', '35582a', 'f4cc6a', 'e8c878'), "Buds_Red": ('d81c38', '840c20', 'f4b46a', 'f0b092'), "Buds_Black": ('68686c', '323238', 'c08c5c', 'b0a290')}
for k, v in L_.items():
    if ONLY and k not in ONLY.split(","): continue
    objs.append(make(k, *v).done())
G.group_sheet(objs, "pilze", 60, (1500, 600), ((20, 32),), samples=24, gap=6, floor=(.10, .09, .07))
