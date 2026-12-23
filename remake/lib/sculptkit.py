"""sculptkit.py - figures from clay: closed parts (blobs, tubes, sheets) are fused by a voxel remesh, smoothed and thinned to a game mesh, then added to a Piece with own uvs.
    c = Clay(); c.blob(...); c.tube(...); c.sheet(...); c.into(P, slot, voxel=0.35, smooth=6, tris=5000, uv=box_uv | shade_uv(...))"""
import math
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from homeprops import Piece
V3 = Vector; tau = math.tau
def box_uv(p, n):                     # stone, wood: the picture laid on from the nearest side
    a = max(range(3), key=lambda k: abs(n[k])); q = [p[k] for k in range(3) if k != a]; return (q[0] / 16 + 0.31 * a, q[1] / 16 + 0.17 * a)
class Clay:
    def __init__(self): self.P = Piece("clay", 1); self.P.names = ["x"]; self.P.mats = [None]
    def blob(self, c, r, sq=(1, 1, 1), turn=None, n=18, m=12):
        i = len(self.P.v); self.P.blob((0, 0, 0), r, 0, sq, n, m)
        for k in range(i, len(self.P.v)): v = V3(self.P.v[k]); self.P.v[k] = tuple(V3(c) + (turn @ v if turn is not None else v))
    def tube(self, path, r, seg=12, smooth=0):
        if smooth:
            from gameprop import smooth_path
            n = len(path); pts = smooth_path(path, smooth); r = list(r) if hasattr(r, "__len__") else [r] * n; R = [float(np.interp(k / smooth, range(n), r)) for k in range(len(pts))]; path, r = pts, R
        r = r if hasattr(r, "__len__") else [r] * len(path); self.P.tube(path, r, 0, seg)
        for p, q in ((path[0], r[0]), (path[-1], r[-1])): self.blob(p, q * 0.999, n=12, m=8)      # round ends
    def lathe(self, c, prof, seg=32, wob=None): self.P.lathe(c, prof, 0, seg, wob=wob)        # must begin and end near the axis
    def sheet(self, rows, th):        # a skin of thickness th over a grid of points
        A = [[V3(p) for p in r] for r in rows]; m, n = len(A), len(A[0]); N = [[None] * n for _ in range(m)]
        for i in range(m):
            for j in range(n): a = A[min(i + 1, m - 1)][j] - A[max(i - 1, 0)][j]; b = A[i][min(j + 1, n - 1)] - A[i][max(j - 1, 0)]; v = a.cross(b); N[i][j] = v.normalized() if v.length > 1e-6 else V3((0, 1, 0))
        F = [[A[i][j] + N[i][j] * th / 2 for j in range(n)] for i in range(m)]; B = [[A[i][j] - N[i][j] * th / 2 for j in range(n)] for i in range(m)]; u = [[(0, 0)] * n for _ in range(m)]; self.P.grid(F, u, 0, True); self.P.grid(B, u, 0)
        E = [(0, j) for j in range(n)] + [(i, n - 1) for i in range(1, m)] + [(m - 1, j) for j in range(n - 2, -1, -1)] + [(i, 0) for i in range(m - 2, 0, -1)]; E.append(E[0]); self.P.grid([[B[i][j] for i, j in E], [F[i][j] for i, j in E]], [[(0, 0)] * len(E)] * 2, 0)
    def into(self, P, slot, voxel=0.35, smooth=6, tris=5000, uv=box_uv, factor=0.5, push=None):
        """push(p, n) -> moved point: fine relief after fusing"""
        me = bpy.data.meshes.new("clay"); me.from_pydata(self.P.v, [], self.P.f); b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
        o = bpy.data.objects.new("clay", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = voxel; m.use_smooth_shade = True
        m = o.modifiers.new("s", "SMOOTH"); m.factor = factor; m.iterations = smooth
        def bake():
            bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = bpy.data.meshes.new_from_object(e); o.modifiers.clear(); o.data = q; return q
        q = bake()
        if push:
            nn = [v.normal.copy() for v in q.vertices]
            for v, n in zip(q.vertices, nn): v.co = push(v.co.copy(), n)
            q.update()
        q.calc_loop_triangles(); have = len(q.loop_triangles); m = o.modifiers.new("d", "DECIMATE"); m.ratio = min(1.0, tris / have); q = bake(); q.calc_loop_triangles(); N = [v.normal.copy() for v in q.vertices]
        for t in q.loop_triangles:
            pts = [q.vertices[i].co.copy() for i in t.vertices]; fn = t.normal; P.face(pts, [uv(p, fn if uv is box_uv else N[i]) for p, i in zip(pts, t.vertices)], slot)
        print("CLAY %s: %d -> %d triangles" % (P.name, have, len(q.loop_triangles))); bpy.data.objects.remove(o)
def shade_uv(f, scale=1 / 24):        # picture whose rows go from dark skin (v 0) to light skin (v 1): f(p, n) says how light a point is
    return lambda p, n: ((p.x + 0.7 * p.y + 0.4 * p.z) * scale, min(0.985, max(0.015, f(p, n))))
def ramp_map(name, cols, rough, seed=1, grain=0.06, metal=0.0, n=256):
    """the picture for shade_uv: colours from bottom to top, a little mottled"""
    from gameprop import Paint, material
    p = Paint(16, 16, (255, 255, 255), n // 16, grain, seed); v = np.clip(p.y / 16 + 0.05 * p.noise(2.0) + 0.03 * p.noise(0.6), 0, 1) * (len(cols) - 1); i = np.minimum(v.astype(int), len(cols) - 2); t = (v - i)[..., None]; c = np.array(cols, float); p.c = p.c / 255 * (c[i] * (1 - t) + c[i + 1] * t); return material(name, p.c, rough, metal)
