"""BOULDER OF THE MASSAN HOUSES (room 593, beside the sack in the south west corner; also a lump by itself elsewhere).   python3 remake/tools/build_asset.py massan_stone
Read on the ROM picture: dark grey, dense light and dark specks, 26 px wide and 21 high in the game view = about 19 x 18 on the floor and 14 high, one cell.  User 2026-12-22: it is a stone, not a second sack."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G
from gameprop import Paint, material
from homeprops import Piece, tau
from mathutils import Vector
G.start(); LAND = os.environ.get("ONLY") == "land"      # ONLY=land: the light form for the landscape (godot/landscape.gd paints it with the rock of the land), R_OUT = plants_land
def boulder():
    P = Piece("Boulder", 17); g = np.random.default_rng(23); n, m = (30, 15) if LAND else (64, 36)
    cuts = []                                            # soft flat faces: directions with the distance where the ball is planed off
    for k in range(15): a = tau * k * 0.618; z = -0.55 + 1.5 * (k + 0.5) / 15; q = math.sqrt(max(0, 1 - z * z)); cuts.append((Vector((q * math.cos(a), q * math.sin(a), z)), g.uniform(0.86, 0.96)))
    K = [(g.normal(size=3), g.uniform(0, tau)) for _ in range(8)]
    def R(d):
        s = sum(math.exp(-13 * (c / max(d.dot(v), 1e-3))) for v, c in cuts if d.dot(v) > 0.2) + math.exp(-13 * 1.04); r = -math.log(s) / 13
        return r * (1 + 0.012 * sum(math.sin(5.0 * (d.x * q[0] + d.y * q[1] + d.z * q[2]) + f) for q, f in K) / 2) + 0.12
    rows = []
    for i in range(m + 1):
        row = []
        for j in range(n + 1):
            a = tau * (j % n) / n; t = math.pi * i / m; d = Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), -math.cos(t))); p = d * R(d); z = p.z * 7.9 + 6.2
            row.append(Vector((p.x * 9.9 + 0.10 * z, p.y * 9.2 + 0.06 * z, max(z, 0.0))))
        rows.append(row)
    p = Paint(30, 30, (74, 72, 75), 4 if LAND else 34, 0.05, 5); a, b, c = p.noise(5.0), p.noise(1.6), p.noise(0.45); p.c *= (1 + 0.16 * a + 0.12 * b + 0.10 * c)[..., None]
    for k in range(0 if LAND else 3000):
        x, y = g.uniform(0, 30), g.uniform(0, 30); r = g.uniform(0.05, 0.17); x0, x1, y0, y1 = [int(max(0, v * 34)) for v in (x - .4, x + .4, y - .4, y + .4)]; M = np.clip(0.5 - (np.hypot(p.x[y0:y1, x0:x1] - x, p.y[y0:y1, x0:x1] - y) - r) / 0.08, 0, 1)[..., None] * 0.65
        p.c[y0:y1, x0:x1] = p.c[y0:y1, x0:x1] * (1 - M) + np.array((160, 158, 156) if k % 5 < 2 else (44, 43, 46), float) * M
    s = P.custom(material("Boulder_stone", p.c, 0.92, normal=b * 1.2 + c * 1.0))      # painted from three sides (by the direction of each face): no drawn out specks at the top
    for i in range(m):
        for j in range(n):
            q = [rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]]; N = (q[2] - q[0]).cross(q[3] - q[1]); k = max(range(3), key=lambda t: abs(N[t])); u, v = [t for t in range(3) if t != k]
            P.face(q, [((e[u] + 15) / 30, (e[v] + (15 if v == 1 else 5)) / 30) for e in q], s)
    return P.done(sharp=70)
boulder()
