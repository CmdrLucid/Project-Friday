"""skull.py - one small human skull in the diorama style, used by the chain on the wall and the bones on dungeon floors."""
import math
from mathutils import Vector
V3 = Vector
def skull(P, at, k, bone, dark, turn=None):
    """middle of the brain case at `at`, looks to -y, about 9 high at k = 1; turn = 3 x 3 matrix"""
    i0 = len(P.v); gs = lambda x, q: math.exp(-(x / q) ** 2); rows = []; n, m = 26, 18
    for i in range(m + 1):
        t = math.pi * i / m; row = []
        for j in range(n + 1):
            a = math.tau * (j % n) / n; d = V3((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), -math.cos(t))); r = 4.0 * (1 + 0.10 * max(0, d.y)); face = max(0, -d.y)
            r *= 1 - 0.20 * face * gs(abs(d.x) - 0.40, 0.17) * gs(d.z + 0.16, 0.17)          # eye sockets
            r *= 1 + 0.05 * face * gs(d.z - 0.10, 0.10)                                       # brow
            q = d * r; q.z *= 0.96; q.x *= 0.94 - 0.16 * max(0, -d.z); row.append(q)
        rows.append(row)
    P.grid(rows, [[(j / n, i / m) for j in range(n + 1)] for i in range(m + 1)], bone)
    for s in (-1, 1): P.blob((s * 1.45, -3.02, -0.72), 1.02, dark, (0.95, 0.55, 1.0), 12, 8); P.blob((s * 2.5, -2.2, -2.0), 1.0, bone, (0.9, 1.0, 0.55), 10, 7)
    P.blob((0, -3.75, -2.0), 0.52, dark, (0.8, 0.5, 1.2), 9, 6)
    P.box(-1.75, 1.75, -3.85, -0.8, -4.6, -2.6, 0.6, bone, "x", 8)
    for x in (-1.2, -0.4, 0.4, 1.2): P.box(x - 0.34, x + 0.34, -4.05, -3.5, -5.2, -4.0, 0.14, bone, "x", 8)
    for v in range(i0, len(P.v)): q = V3(P.v[v]) * k; P.v[v] = tuple(Vector(at) + (turn @ q if turn is not None else q))
def long_bone(P, a, b, r, slot):
    a, b = V3(a), V3(b); P.tube([a.lerp(b, t) for t in (0, 0.2, 0.5, 0.8, 1)], [r, r * 0.8, r * 0.7, r * 0.8, r], slot, 9); d = (b - a).normalized(); s = d.cross(V3((0, 0, 1))).normalized()
    for e, g in ((a, -1), (b, 1)):
        for q in (-1, 1): P.blob(e + s * q * r * 0.8 + d * g * r * 0.3, r * 1.15, slot, n=10, m=7)
