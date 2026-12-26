"""WALLS AND FLOORS OF THE BUILT ROOMS OF AREA KLEIN (2026-12-26): the wholesaler at the docks (703, 660) and the Casino Arthurlier (663 .. 666).   ROOM=660 python3 remake/tools/build_asset.py klein_rooms
(klein_rooms.py starts this file for these rooms).  The builder of the castle (castle_rooms.py: rooms of any outline) with lib/klein_rooms_data.py; the casino has the panelled walls of the castle in grey, as drawn, and flag stones."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "lib"), HERE]
src = open(os.path.join(HERE, "castle_rooms.py")).read(); cut = src.index("for n, d in sorted(D.R.items()):"); CR = dict(__file__=os.path.join(HERE, "castle_rooms.py"), __name__="castle_rooms"); exec(compile(src[:cut], "castle_rooms.py", "exec"), CR)
TR = CR["TR"]; from town_rooms import V3, Matrix, plain, own, plaster, iron, rug, ground, brass, olive; import klein_rooms_data as KD, thieveskit as TK
from joinery import gold
N = int(os.environ["ROOM"]); d = KD.R[N]; GREY = {"plaster_khaki": (134, 134, 138), "plaster_khaki_low": (112, 112, 118), "plaster_khaki_dark": (92, 92, 98), "mould_khaki": (156, 156, 158), "mould_dark": (74, 70, 56)}
if N == 660: walls_ = CR["D"].walls; CR["D"].walls = lambda q: [(s, l, a, b, lo, lo, e) for s, l, a, b, lo, hi, e in walls_(q)]      # its walls are as high beside the stairs as elsewhere, as drawn
if d.get("look") == "casino":
    pl, pn, gr = TR.plaster, TR.plain, TR.ground
    def gp(P, name, c, seed): return pl(P, "cas_" + name, GREY.get(name, c), seed)
    def gn(P, name, c, *a, **k): return pn(P, "cas_" + name if name in GREY else name, GREY.get(name, c), *a, **k)
    def gg(P, kind): return gr(P, "slate" if kind == "khaki" else kind)
    TR.plaster = CR["plaster"] = gp; TR.plain = CR["plain"] = gn; TR.ground = CR["ground"] = gg
def grey(P, k=0): return plain(P, "cas_block_%d" % k, ((146, 146, 148), (118, 118, 122), (168, 168, 168))[k], .8, 0, .08, 901 + k)
def dark_olive(P): return plain(P, "cas_olive", (62, 60, 34), .75, 0, .10, 905)
def block(P, rects, z0, z1):                              # one stone, grey sides with mouldings, a sunk olive top
    for a, b, c, e in rects:
        x0, x1, y0, y1 = 16 * a, 16 * c + 16, -16 * e - 16, -16 * b; P.box(x0 + 1, x1 - 1, y0 + 1, y1 - 1, z0, z1 - 1.0, .1, grey(P, 1), "z", 32)
    U = [(16 * a, -16 * e - 16, 16 * c + 16, -16 * b) for a, b, c, e in rects]
    for loop in TR._outline(U):
        n = len(loop)
        for i in range(n):
            a, b = V3((*loop[i], 0)), V3((*loop[(i + 1) % n], 0)); v = (b - a).normalized(); L = (b - a).length; M = Matrix(((v.x, -v.y, 0, a.x), (v.y, v.x, 0, a.y), (0, 0, 1, 0), (0, 0, 0, 1)))
            P.box(-.2, L + .2, 0, 2.2, z0, z0 + 4, .7, grey(P, 0), "x", 32, M=M); P.box(-.6, L + .6, -.6, 3.4, z1 - 3.2, z1, .8, grey(P, 2), "x", 32, M=M); P.box(-.1, L + .1, .4, 1.6, z1 - 5.4, z1 - 3.6, .4, dark_olive(P), "x", 32, M=M)
    for a, b, c, e in rects: P.box(16 * a + .2, 16 * c + 15.8, -16 * e - 15.8, -16 * b - .2, z1 - 1.4, z1 - .5, .05, dark_olive(P), "x", 32)
def plate(P, x, y, kind, z=0.0):
    a, b, c, e = 16 * x + .5, 16 * x + 15.5, -16 * y - 15.5, -16 * y - .5; g = gold(P); red = plain(P, "cas_red", (206, 32, 28), .5, 0, .05, 906); tile = plain(P, "cas_tile", (104, 100, 44), .6, 0, .08, 907); w = plain(P, "cas_white", (232, 226, 214), .5, 0, .04, 908)
    P.box(a, b, c, e, z - .3, z + .5, .25, w if kind == "red" else g, "x", 16); P.box(a + 1.3, b - 1.3, c + 1.3, e - 1.3, z, z + .75, .2, red if kind == "red" else tile, "x", 16)
    if kind == "red": P.box(a + 3.4, b - 3.4, c + 3.4, e - 3.4, z, z + .95, .2, w, "x", 16); P.box(a + 4.6, b - 4.6, c + 4.6, e - 4.6, z, z + 1.15, .2, red, "x", 16)
    else: P.box(a + 5, b - 5, c + 5, e - 5, z, z + .95, .2, g, "x", 16)
def pool(P, rects):
    s = plain(P, "cas_pool", (74, 122, 206), .12, .1, .05, 909); C_ = {(x, y) for a, b, c, e in rects for x in range(a, c + 1) for y in range(b, e + 1)}
    for x, y in C_: P.face([V3((16 * x, -16 * y - 16, -3.4)), V3((16 * x + 16, -16 * y - 16, -3.4)), V3((16 * x + 16, -16 * y, -3.4)), V3((16 * x, -16 * y, -3.4))], [(0, 0), (1, 0), (1, 1), (0, 1)], s)
    for x, y in C_:                                       # a frame of pale stone round it
        for (u, v), q in (((-1, 0), (16 * x, 16 * x + 2.6, -16 * y - 16, -16 * y)), ((1, 0), (16 * x + 13.4, 16 * x + 16, -16 * y - 16, -16 * y)), ((0, -1), (16 * x, 16 * x + 16, -16 * y - 2.6, -16 * y)), ((0, 1), (16 * x, 16 * x + 16, -16 * y - 16, -16 * y - 13.4))):
            if (x + u, y + v) not in C_: P.box(*q, -7, .7, .3, grey(P, 2), "x" if v else "y", 32)
def extra(P):
    base = d["base"]
    for a, b, c, e, h in d.get("planks", []): TR.step(P, 16 * a, 16 * b, 16 * c + 16, 16 * e + 16, 16.0 * (h - base) + .3, 16.0 * (h - base) - 15)
    if d.get("pools"): pool(P, d["pools"])
    for rr, z0, z1 in d.get("blocks", []): block(P, rr, float(z0), float(z1))
    for x, y, kind, *z in d.get("plates", []): plate(P, x, y, kind, float(z[0]) if z else 0.0)
    ye = plain(P, "cas_band", (188, 178, 92), .85, 0, .10, 910)
    for x0, y0, x1, y1 in d.get("bands", []) if "look" in d else []: P.box(x0, x1, -y1, -y0, -.3, .35, .1, ye, "y", 32)
    for rr, h, look in d.get("tops", []): TR.top(P, rr, float(h), look)
    if N == 666:                                          # the pen: a sunk box with an olive rim, a ladder of iron up its north side
        a, b, c, e = d["pen"]
        for q in ((16 * a, 16 * c + 16, -16 * b - 16, -16 * b), (16 * a, 16 * c + 16, -16 * e - 16, -16 * e), (16 * a, 16 * a + 16, -16 * e, -16 * b - 16), (16 * c, 16 * c + 16, -16 * e, -16 * b - 16)): P.box(q[0] - .3, q[1] + .3, q[2] - .3, q[3] + .3, 12.6, 16.1, .6, grey(P, 2), "x", 32); P.box(q[0] + 3, q[1] - 3, q[2] + 3, q[3] - 3, 16, 16.6, .2, dark_olive(P), "x", 32)
        TK.ladder(P, Matrix.Translation((504, -656, 0)), 0, -32, 20)
    if N == 663:                                          # double doors of boards with round tops, set back in their openings, iron rings
        for a in (23, 32, 41):
            M = Matrix.Translation((55, -16 * (a + 2), 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z")
            for k in range(8): x = 4 * k; P.board(x + .1, x + 3.9, -.6 + .15 * (k % 2), 1.2, .2, 40, "orange" if k in (0, 7) else "tan", "z", .3, M=M)
            for z in (8, 30): [P.box(p, q, -1.2, -.4, z, z + 2.4, .3, iron(P), "x", 32, M=M) for p, q in ((.6, 14.6), (17.4, 31.4))]
            P.box(15.5, 16.5, -1.3, 0, .2, 40, .2, iron(P), "z", 32, M=M); [P.tube([M @ V3((x + 1.7 * math.cos(math.tau * i / 16), -1.7, 18 + 1.7 * math.sin(math.tau * i / 16))) for i in range(17)], .35, brass(P), 8) for x in (12.6, 19.4)]
    if N == 663:                                          # the rope from the well above: it hangs before the west wall, a knot at its end
        s = plain(P, "klein_rope", (176, 124, 54), .9, 0, .16, 911); w = plain(P, "klein_rope_dark", (112, 74, 28), .9, 0, .12, 912); x, y = 70.5, -152.0
        for k in range(3): P.tube([V3((x + .75 * math.cos(z * .55 + k * math.tau / 3), y + .75 * math.sin(z * .55 + k * math.tau / 3), z)) for z in [4 + 1.2 * i for i in range(150)]], .72, (s, w, s)[k], 6)
        P.blob((x, y, 5.6), 2.1, s, (1, 1, 1.15), 16, 12); P.blob((x, y, 2.6), 1.6, w, (1, 1, 1.4), 12, 8); r = iron(P); P.tube([V3((66, y, 182)), V3((x, y, 183)), V3((x + 3, y, 182))], 1.1, r, 8)
P0 = CR["Piece"]
def Piece(name, seed=0, *a, **k):
    P = P0(name, seed, *a, **k)
    if name.endswith("_Floor"):
        was = P.build
        def build(*q, **w): extra(P); return was(*q, **w)
        P.build = build
    return P
CR["Piece"] = Piece
d2 = {k: v for k, v in d.items() if k != "bands"}; CR["floor"](N, d2); CR["walls"](N, d2); print("PROP room", N)
