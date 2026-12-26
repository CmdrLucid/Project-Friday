"""THE MINES OF VERLA, their own things (2026-12-26).   python3 remake/tools/build_asset.py mine_things [ONLY=Arch_Mine]
Arch_Mine: the way out as a gate of timber, posts with braces and a heavy lintel (opening 32 wide, 47 high like recipes/door_arches.py, origin = middle of the threshold, both faces alike).  Cave_In: the fallen rock that fills the passage 243, 48 wide,
with broken props sticking out; gone once Marley is beaten."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import numpy as np
import gameprop as G
from homeprops import Piece
from joinery import own, plain
from mathutils import Matrix, Vector as V3
G.start(); G.SMALL = True; ONLY = os.environ.get("ONLY", ""); objs = []
def timber(P): return own(P, "mine_timber", lambda: G.wood("mine_timber", (128, 92, 50), 2, 71, 512, .86, 1.3))
def beam(P, a, b, w, d, k=0):
    a, b = V3(a), V3(b); q = (b - a).normalized(); s = V3((0, 1, 0)) if abs(q.y) < .9 else V3((1, 0, 0)); u = q.cross(s).normalized(); v = u.cross(q); M = Matrix(((q.x, u.x, v.x, a.x), (q.y, u.y, v.y, a.y), (q.z, u.z, v.z, a.z), (0, 0, 0, 1))); P.box(0, (b - a).length, -w, w, -d, d, .7, timber(P), "x", 32, off=(k * .37 % 1, k * .61 % 1), M=M)
def gate():
    P = Piece("Arch_Mine", 3); iron = plain(P, "mine_iron", (62, 58, 54), .55, .5, .1, 9)
    for s in (-1, 1):
        beam(P, (s * 19.6, 0, -1), (s * 18.4, 0, 48), 3.1, 3.4, s + 2); beam(P, (s * 17.2, 0, 34), (s * 8.6, 0, 48.6), 1.7, 2.2, s + 5); beam(P, (s * 24.6, 0, -1), (s * 23.0, 0, 44), 1.9, 2.4, s + 8)
        P.box(s * 18.6 - 3.7, s * 18.6 + 3.7, -4.0, 4.0, 43.0, 44.6, .3, iron, "x", 16); P.box(s * 19.6 - 4.6, s * 19.6 + 4.6, -4.6, 4.6, -1, 2.2, .8, timber(P), "x", 32, off=(.2, .4 * s))
        for y in (-3.9, 3.9): P.blob((s * 18.4, y, 51.4), 1.0, iron, (1.1, .7, 1.1), 10, 6)
    beam(P, (-27.5, 0, 51.6), (27.5, 0, 51.6), 3.4, 3.6, 12); beam(P, (-23, .6, 57.6), (24, -.4, 57.6), 2.4, 2.8, 15); return P
def cave_in():
    import nolekit as K
    P = Piece("Cave_In", 5); g = np.random.default_rng(8); st = [plain(P, "mine_rock_%d" % k, c, .95, 0, .28, 40 + k, size=16) for k, c in enumerate(((112, 100, 70), (92, 84, 60), (130, 112, 76)))]
    for i in range(46):
        x = g.uniform(-22, 22); y = g.uniform(-15, 15); top = 46 * (1 - (abs(y) / 19) ** 1.6); z = g.uniform(0, 1) ** .8 * top; r = g.uniform(3.4, 8.6) * (1 - .35 * z / 46)
        if abs(x) + r > 25: x = math.copysign(25 - r, x)
        P.blob((x, y, max(z, r * .45)), 1.0, st[i % 3], (r * g.uniform(.9, 1.25), r * g.uniform(.85, 1.1), r * g.uniform(.72, .95)), 9, 6, .24)
    for a, b in (((-20, -10, 2), (-6, -17, 34)), ((14, -13, 0), (4, -15, 30)), ((-8, -16, 18), (17, -13, 27))): beam(P, a, b, 1.9, 1.9, int(a[0]) + 30)
    return P
L = dict(Arch_Mine=gate, Cave_In=cave_in)
for n, f in L.items():
    if ONLY and n not in ONLY.split(","): continue
    P = f(); o = P.build(42); G.export(o, n); objs.append(o)
G.group_sheet(objs, "mine", 130, (1400, 760), ((-24, 20),), 20, 8, (.16, .13, .10))
