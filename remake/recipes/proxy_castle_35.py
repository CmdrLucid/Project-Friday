#!/usr/bin/env python3
"""LIGHT SHAPES: the Mercator castle TOWER SUMMIT, room 35 (MECATOR_CASTLE_TOWER_SUMMIT; room 34 = the fall, same tower).
Invisible shapes for the lighting only (never drawn). GAME coordinates x east, y south, z up (units; a cell = 16).

Why (user recording rec_20261129_1043, 'der fehlende Burgturm'): the height map holds only the climbing cubes Nigel stands on (cells (31, 31),
(32, 31), (36, 31), (37, 31) at 192), the wall top as BARRIER $4F00 (x 31..39, rows 27..30 = 240) and 'fall' cells at 0 in front; the whole
drawn tower (two round corner towers, the keep's front / side walls far down) was blocked 0 / fall floor = the light saw flat floor there.

Measured on the room picture (U = x - y + 1184, V = (x + y) / 2 - z; scratch ~/Project-Friday-Test/lktest/turm ov.py overlays):
  * anchors: the climbing cubes (real cells at 192) touch the keep's FRONT face y 496; the wall walk is the barrier height 240, the merlons on the
    outer edges are 16 cubes (top 256): their top front edge lies on the line y 496 z 256 (overlay).
  * the merlon rows of the two side faces run back along -y: left face x 470, right face x 630 (from their top lines at z 256).
  * ROUND CORNER TOWERS: silhouettes U 1136 .. 1200 (left) and U 1297 .. 1360 (right) -> radius 22.5 (U width = 2 r sqrt 2), axes U 1168 / 1328.5;
    centred on the side face lines -> (470, 486) and (630, 486) (the left one stays out of the walkable cube cell 31, 31); their rims (top
    ellipse centres V 198 / 279.7) -> top 279 / 278 = 278 for both; the top is open (dark pit, inner radius ~16).
  * ROOFS: a red square canopy on four thin legs over each tower, plate ~32 square, centre V 176 / 256 -> plate 296..302 with a low pyramid to 306.
  * the keep runs far below the picture (the room's ground is not drawn): bottom -400; its depth back to y 300 (off the picture top).
The fall cells in front get ground -400 (data op 'ground' replace, light only) so the view rays reach the drawn face below 192.
Run: python3 remake/recipes/proxy_castle_35.py -> landstalker/data/proxies/castle_35_tower.obj (our own geometry)."""
import math, os
HERE = os.path.dirname(os.path.abspath(__file__))
PROX = os.path.join(HERE, "..", "..", "landstalker", "data", "proxies")

KX0, KX1, KY0, KY1, WALK, BOT = 470.0, 630.0, 300.0, 496.0, 240.0, -400.0   # keep block (walk = wall top)
MER, MD, ML, MG = 256.0, 16.0, 14.0, 4.0                                     # merlon top, depth, length, gap
TR, TTOP, TPIT, TIN, TSEG = 22.5, 278.0, 270.0, 16.0, 32                     # corner towers
TOWERS = ((470.0, 486.0), (630.0, 486.0))
ROOF_S, ROOF_Z0, ROOF_Z1, ROOF_TIP, LEG = 16.0, 296.0, 302.0, 306.0, 1.5     # canopy half size, plate, pyramid tip, leg half width


class Mesh:
    def __init__(self): self.V, self.F = [], []
    def v(self, p): self.V.append(p); return len(self.V)
    def f(self, *ix): self.F.append(ix)
    def prism(self, poly, z0, z1):
        """vertical prism over a CONVEX polygon (order as in proxy_castle_32: counter-clockwise in x / y with y south); closed"""
        n = len(poly); lo = [self.v((x, y, z0)) for x, y in poly]; hi = [self.v((x, y, z1)) for x, y in poly]
        self.f(*reversed(lo)); self.f(*hi)
        for i in range(n):
            j = (i + 1) % n; self.f(lo[i], lo[j], hi[j], hi[i])
    def box(self, x0, y0, x1, y1, z0, z1): self.prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)
    def write(self, path, head):
        with open(path, "w") as o:
            o.write("# " + head + "\n")
            for p in self.V: o.write("v %.3f %.3f %.3f\n" % p)
            for t in self.F: o.write("f " + " ".join(str(i) for i in t) + "\n")


def circle(cx, cy, r, n): return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def merlons_x(m, x0, x1, y0, y1):
    """a row of merlons along x (x0..x1), evenly spread, ends flush"""
    n = max(1, int(round((x1 - x0 + MG) / (ML + MG)))); step = (x1 - x0 + MG) / n
    for k in range(n): m.box(x0 + k * step, y0, x0 + k * step + step - MG, y1, WALK, MER)


def merlons_y(m, x0, x1, y0, y1):
    n = max(1, int(round((y1 - y0 + MG) / (ML + MG)))); step = (y1 - y0 + MG) / n
    for k in range(n): m.box(x0, y0 + k * step, x1, y0 + k * step + step - MG, WALK, MER)


def tower(m, cx, cy):
    m.prism(circle(cx, cy, TR, TSEG), BOT, TPIT)                 # body up to the pit floor
    ring_o, ring_i = circle(cx, cy, TR, TSEG), circle(cx, cy, TIN, TSEG)
    for k in range(TSEG):                                          # the open rim: one convex piece per segment
        j = (k + 1) % TSEG
        m.prism([ring_o[k], ring_o[j], ring_i[j], ring_i[k]], TPIT, TTOP)
    for sx in (-1, 1):                                             # four legs on the rim
        for sy in (-1, 1):
            lx, ly = cx + sx * (ROOF_S - 4), cy + sy * (ROOF_S - 4)
            m.box(lx - LEG, ly - LEG, lx + LEG, ly + LEG, TTOP - 2, ROOF_Z0)
    s = ROOF_S
    m.box(cx - s, cy - s, cx + s, cy + s, ROOF_Z0, ROOF_Z1)       # canopy plate
    b = [m.v((cx - s, cy - s, ROOF_Z1)), m.v((cx + s, cy - s, ROOF_Z1)), m.v((cx + s, cy + s, ROOF_Z1)), m.v((cx - s, cy + s, ROOF_Z1))]
    t = m.v((cx, cy, ROOF_TIP))
    for i in range(4): m.f(b[i], b[(i + 1) % 4], t)               # low pyramid roof
    m.f(*reversed(b))


def build():
    m = Mesh()
    m.box(KX0, KY0, KX1, KY1, BOT, WALK)                          # keep body (front y 496, side faces x 470 / 630)
    merlons_x(m, KX0 + TR, KX1 - TR, KY1 - MD, KY1)               # front row between the towers
    merlons_y(m, KX0, KX0 + MD, KY0, 486.0 - TR)                  # left face row (behind the left tower)
    merlons_y(m, KX1 - MD, KX1, KY0, 486.0 - TR)                  # right face row
    for cx, cy in TOWERS: tower(m, cx, cy)
    return m


if __name__ == "__main__":
    os.makedirs(PROX, exist_ok=True)
    p = os.path.join(PROX, "castle_35_tower.obj")
    build().write(p, "room 35 Mercator castle tower summit: keep x 470..630 y 300..496 walk 240, merlons 256, round corner towers r 22.5 "
                     "at (470,486) / (630,486) top 278 with canopy roofs (remake/recipes/proxy_castle_35.py, own geometry)")
    print("proxy_castle_35:", p)
