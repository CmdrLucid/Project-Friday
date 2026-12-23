"""THE KEY (item $32) after its item picture (sprite graphic $23): silver, a thick oval ring with a small notch, a leather thong wound under the ring with one loose end, a round shaft, a large bit with three teeth.
python3 remake/tools/build_asset.py shrine_key -> shrine_key/Key.glb.   Stands upright, ring above, 20 high; the bit points to +x."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G
from homeprops import Piece, tau
from joinery import plain
from mathutils import Matrix, Vector
G.start(); G.SMALL = True; V3 = Vector
P = Piece("Key", 1); s = plain(P, "key_silver", (186, 190, 194), .30, .55, .08, 3); d = plain(P, "key_dark", (96, 116, 116), .42, .45, .08, 4); l = plain(P, "key_thong", (112, 62, 22), .85, 0, .16, 5)
ring = [V3((4.6 * math.cos(a), 0, 16.0 + 3.5 * math.sin(a))) for a in [tau * i / 26 for i in range(27)]]
P.tube(ring, [1.05 + .12 * math.sin(2 * tau * i / 26) for i in range(27)], s, 10, vlen=16)
P.tube([V3((0, 0, .2)), V3((0, 0, .5)), V3((0, 0, 12.6))], [.7, 1.12, 1.12], s, 12, vlen=16)      # shaft
for z, r in ((9.0, 1.5), (3.9, 1.45)): P.tube([V3((0, 0, z - .45)), V3((0, 0, z)), V3((0, 0, z + .45))], [1.1, r, 1.1], d, 12, vlen=16)
P.box(.7, 3.6, -.6, .6, .5, 7.0, .3, s, "z", 16)      # the bit: a plate with teeth and a hooked end
for a, b, x in ((.4, 1.7, 5.8), (2.9, 4.3, 5.0), (5.6, 7.1, 6.1)): P.box(3.2, x, -.6, .6, a, b, .28, s, "x", 16)
P.box(5.2, 6.1, -.6, .6, 4.7, 6.2, .25, d, "z", 16)
for i in range(4): P.tube([V3((1.55 * math.cos(a), 1.55 * math.sin(a), 10.2 + .75 * i + .35 * math.sin(a))) for a in [tau * k / 14 for k in range(15)]], .48, l, 7, vlen=8)      # thong
P.tube([V3((1.2, -.9, 12.0)), V3((3.2, -1.5, 11.6)), V3((5.4, -1.4, 10.0)), V3((6.6, -1.0, 7.4)), V3((6.2, -1.2, 4.6)), V3((5.0, -1.5, 3.4))], [.5, .46, .44, .42, .4, .25], l, 7, vlen=8)
o = P.build(46); G.export(o, "Key"); G.group_sheet([o], "schluessel", 26, (900, 900), ((-16, 12), (25, 30)), 20, 6, (.10, .10, .11), 1)
