"""wallkit.py - shapes for things on a wall: the wall is the plane y = 0, the piece hangs in front of it (towards -y), x centred, z 0 = its lowest point."""
import math
import numpy as np
from mathutils import Vector, Matrix
V3 = Vector; tau = math.tau

def boss(P, w, h, d, slot, z0, y=0.0, sq=2.0, n=44, m=8, vert=1.0):    # domed disc / shield body in front of the wall
    rows = []; uv = []
    for i in range(m + 1):
        k = 1 - i / m if i < m else 0.001; row = [V3((w * k * math.copysign(abs(math.cos(a)) ** (2 / sq), math.cos(a)), y - 0.5 - d * (1 - k * k) ** 0.5 if i else y - 0.5, z0 + h * k * math.copysign(abs(math.sin(a)) ** (2 / sq), math.sin(a)))) for a in np.linspace(0, tau, n + 1)]; rows.append(row); uv.append([((p.x + w) / (2 * w), (p.z - z0 + h) / (2 * h)) for p in row])
    P.grid(rows, uv, slot); return rows[0]
def sheet(P, slot, w, h, z0, y, wav, sag=0.0, nx=22, ny=16, th=0.18, back=None, low=None):   # hanging cloth: slot in front, the same behind; low(x) = how much the lower edge is cut up there
    f = lambda i, j: V3((-w / 2 + w * i / nx, y - wav * (1 + math.sin(tau * 1.5 * i / nx + 0.6)) * (0.35 + 0.65 * (1 - j / ny)), z0 + (low(-w / 2 + w * i / nx) if low else 0) * (1 - j / ny) + h * j / ny - sag * math.sin(math.pi * i / nx) * (j / ny)))
    A = [[f(i, j) for i in range(nx + 1)] for j in range(ny + 1)]; U = [[(i / nx, j / ny + (low(-w / 2 + w * i / nx) / h if low else 0) * (1 - j / ny)) for i in range(nx + 1)] for j in range(ny + 1)]; P.grid(A, U, slot); B = [[p + V3((0, th, 0)) for p in r] for r in A]; P.grid(B, U, slot, True)
    E = [(0, i) for i in range(nx)] + [(j, nx) for j in range(ny)] + [(ny, i) for i in range(nx, 0, -1)] + [(j, 0) for j in range(ny, 0, -1)]; E.append(E[0]); P.grid([[B[j][i] for j, i in E], [A[j][i] for j, i in E]], [[U[j][i] for j, i in E]] * 2, slot)

FRONT = Matrix.Rotation(math.pi / 2, 4, "X")          # turned part (axis z) -> axis towards the room (-y)
def disc(P, x, z, prof, slot, seg=28, y=0.0):         # lathe lying on the wall: prof = [(r, how far out)]
    P.lathe((0, 0, 0), prof, slot, seg, M=Matrix.Translation((x, y, z)) @ FRONT)
def frame(P, w, h, rail, wood, picture, deep=2.2):    # picture frame: four rails with a raised edge, the picture lies deeper
    P.box(-w / 2 + rail * 0.6, w / 2 - rail * 0.6, -deep * 0.45, 0, rail * 0.6, h - rail * 0.6, 0.05, P.m("dark"), special={"-y": picture})
    for z in (0, h - rail): P.box(-w / 2, w / 2, -deep, 0, z, z + rail, rail * 0.28, wood, "x", 32)
    for x in (-w / 2, w / 2 - rail): P.box(x, x + rail, -deep * 0.97, 0, rail * 0.8, h - rail * 0.8, rail * 0.28, wood, "z", 32)
    q = rail * 0.86; R = [V3((-w / 2 + q, -deep * 0.9, q)), V3((w / 2 - q, -deep * 0.9, q)), V3((w / 2 - q, -deep * 0.9, h - q)), V3((-w / 2 + q, -deep * 0.9, h - q))]
    for a, b in zip(R, R[1:] + R[:1]): P.tube([a, (a + b) / 2, b], rail * 0.13, wood, 7, vlen=32)
def slab(P, pts, t0, t1, slot, y=-1.0, M=None, edge=None, centre=None):
    """flat blade / plate: outline pts (x, z) counter-clockwise from the front, thick t0 in its middle and t1 at the edge"""
    c = V3((sum(p[0] for p in pts) / len(pts), 0, sum(p[1] for p in pts) / len(pts))) if centre is None else V3((centre[0], 0, centre[1])); T = lambda v: (M @ v if M is not None else v)
    for sg in (-1, 1):
        for a, b in zip(pts, pts[1:] + pts[:1]):
            A, B = V3((a[0], y + sg * t1 / 2, a[1])), V3((b[0], y + sg * t1 / 2, b[1])); C = V3((c.x, y + sg * t0 / 2, c.z)); q = [A, B, C] if sg < 0 else [B, A, C]; P.face([T(v) for v in q], [(v.x / 16 + .5, v.z / 16 + .5) for v in q], slot)
    for a, b in zip(pts, pts[1:] + pts[:1]): P.face([T(V3((x, y + s * t1 / 2, z))) for x, z, s in ((a[0], a[1], 1), (b[0], b[1], 1), (b[0], b[1], -1), (a[0], a[1], -1))], [(0, 0), (.1, 0), (.1, .1), (0, .1)], slot if edge is None else edge)
def sweep(P, path, prof, slot, closed=False, ends=True):
    """a moulding along a line on the wall: path = [(x, z)], prof = [(outwards, how far in front of the wall)] counter-clockwise; mitred corners"""
    n = len(path); rows = []; uv = []; L = 0.0
    for i, (x, z) in enumerate(path):
        a = path[i - 1] if i or closed else path[0]; b = path[(i + 1) % n] if i < n - 1 or closed else path[-1]; d1 = Vector((x - a[0], z - a[1])); d2 = Vector((b[0] - x, b[1] - z)); d1 = d1.normalized() if d1.length > 1e-6 else d2.normalized(); d2 = d2.normalized() if d2.length > 1e-6 else d1; n1 = Vector((d1.y, -d1.x)); n2 = Vector((d2.y, -d2.x)); m = (n1 + n2).normalized(); k = 1 / max(0.35, m.dot(n1)); L += (Vector((x - a[0], z - a[1]))).length if i else 0
        rows.append([V3((x + m.x * o * k, -y, z + m.y * o * k)) for o, y in prof + prof[:1]]); uv.append([(j / 6, L / 16) for j in range(len(prof) + 1)])
    if closed: rows.append(rows[0]); uv.append([(u, v + 0.5) for u, v in uv[0]])
    P.grid(rows, uv, slot)
    if ends and not closed: P.face(rows[0][:-1], [(0, 0)] * len(prof), slot); P.face(rows[-1][:-1][::-1], [(0, 0)] * len(prof), slot)
def arch_path(w, z0, zs, rise, n=14):   # from the left foot over the arch to the right foot
    return [(-w / 2, z0)] + [(-w / 2 * math.cos(math.pi * i / n), zs + rise * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(w / 2, z0)]
def fill(P, path, y, slot, size=None):   # flat pane inside a line, picture 0..1 over its box (or repeated every `size`)
    xs = [p[0] for p in path]; zs = [p[1] for p in path]; x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs); u = (lambda x, z: (x / size, z / size)) if size else (lambda x, z: ((x - x0) / (x1 - x0), (z - z0) / (z1 - z0))); q = [V3((x, -y, z)) for x, z in path]
    P.face(q[::-1], [u(x, z) for x, z in path[::-1]], slot)
