"""gameprop.py - shared parts for small textured GAME PROPS (money bag, furniture of the Massan rooms): painted colour maps as packed PNGs, a mesh collector with own UVs, GLB export, previews.
Run inside Blender through tools/build_asset.py.  Units = game units (a map cell = 16), z up, Blender x = game x (east), Blender y = MINUS game y (north); the origin stands on the floor.
Game projection: U = x + yb, V = (x - yb) / 2 - z  = orthographic view from the south east, 30 degrees high, z squashed by 0.8165 (`gameview`)."""
import math, os
import bpy
import numpy as np
from mathutils import Vector

OUT = os.environ.get("R_OUT", ".")
def start():
    os.makedirs(OUT, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)

def material(name, rgb, rough=0.75, metallic=0.0, normal=None, double=False):
    """rgb = float array h x w x 3 in 0..255 (row 0 = v 0 = bottom); normal = height array (same size) -> tangent normal map"""
    def image(n, a, data=False):
        h, w = a.shape[:2]; img = bpy.data.images.new(n, w, h, alpha=False)
        if data: img.colorspace_settings.name = "Non-Color"
        px = np.ones((h, w, 4), np.float32); px[:, :, :3] = np.clip(a, 0, 1); img.pixels.foreach_set(px.ravel())
        img.filepath_raw = os.path.join(OUT, n + ".png"); img.file_format = "PNG"; img.save(); img.pack(); return img
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_backface_culling = not double; t = m.node_tree; b = t.nodes["Principled BSDF"]
    x = t.nodes.new("ShaderNodeTexImage"); x.image = image(name, rgb / 255.0); t.links.new(x.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metallic
    if normal is not None:
        gy, gx = np.gradient(normal); n = np.dstack([-gx, -gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
        x = t.nodes.new("ShaderNodeTexImage"); x.image = image(name + "_n", n * 0.5 + 0.5, True); k = t.nodes.new("ShaderNodeNormalMap")
        t.links.new(x.outputs[0], k.inputs["Color"]); t.links.new(k.outputs[0], b.inputs["Normal"])
    return m

class Prop:
    def __init__(self, name, mats): self.name = name; self.mats = mats; self.v = []; self.f = []; self.uv = []; self.s = []
    def face(self, pts, uv, slot=0): self.f.append(tuple(range(len(self.v), len(self.v) + len(pts)))); self.v += [tuple(p) for p in pts]; self.uv += uv; self.s.append(slot)
    def grid(self, rows, uvs, slot=0, flip=False):
        """rows of points (equal length); counter-clockwise seen from outside when rows go up and columns to the right"""
        for a, b, ua, ub in zip(rows, rows[1:], uvs, uvs[1:]):
            for j in range(len(a) - 1):
                p = [a[j], a[j + 1], b[j + 1], b[j]]; u = [ua[j], ua[j + 1], ub[j + 1], ub[j]]
                self.face(p[::-1] if flip else p, u[::-1] if flip else u, slot)
    def tube(self, path, r, slot=0, seg=8, closed=False, vlen=4.0, caps=True):
        """round rope / rod along path (parallel transport frame); r = number or list"""
        P = [Vector(p) for p in path]; n = len(P); R = r if hasattr(r, "__len__") else [r] * n; rows = []; uvs = []; d = 0.0; up = None
        idx = list(range(n)) + ([0] if closed else [])
        for q, i in enumerate(idx):
            t = (P[(i + 1) % n] - P[i - 1]) if closed or 0 < i < n - 1 else (P[1] - P[0] if i == 0 else P[-1] - P[-2]); t.normalize()
            if up is None: up = t.orthogonal().normalized()
            up = (up - t * up.dot(t)).normalized(); s = t.cross(up)
            if q: d += (P[i] - P[idx[q - 1]]).length
            rows.append([P[i] + (up * math.cos(math.tau * k / seg) + s * math.sin(math.tau * k / seg)) * R[i] for k in range(seg + 1)]); uvs.append([(k / seg, d / vlen) for k in range(seg + 1)])
        self.grid(rows, uvs, slot)
        if caps and not closed: self.face(rows[0][:seg][::-1], uvs[0][:seg][::-1], slot); self.face(rows[-1][:seg], uvs[-1][:seg], slot)
    def build(self, sharp=40.0, weld=1e-4):
        me = bpy.data.meshes.new(self.name); me.from_pydata(self.v, [], self.f); o = bpy.data.objects.new(self.name, me); bpy.context.scene.collection.objects.link(o)
        for m in self.mats: me.materials.append(m)
        l = me.uv_layers.new(name="UV")
        for d, uv in zip(l.data, self.uv): d.uv = uv
        for p, s in zip(me.polygons, self.s): p.material_index = s
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=weld); bpy.ops.object.mode_set(mode="OBJECT")
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(sharp)); return o

SMALL = False      # True (new recipes since 2026-12-22, user: game models stay small files): pictures inside the GLB as JPEG, a fifth of the PNG size; Godot reads both
def glb(path):
    """the selected objects as one GLB"""
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format="GLB", export_apply=True, **({"export_image_format": "JPEG", "export_image_quality": 88} if SMALL else {}))
def export(o, name, marks=()):
    """marks = [(kind, (x, y, z), size)]: places the game hangs something on, written as empty nodes 'Fire_0' / 'Candle_1' / 'Jewel_0' / 'Lantern_0' whose scale is the size (remake/godot/lamp.gd: flame + light)"""
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True)
    for i, (kind, at, size) in enumerate(marks):
        e = bpy.data.objects.new("%s_%d" % (kind, i), None); bpy.context.scene.collection.objects.link(e); e.parent = o; e.location = at; e.scale = (size,) * 3; e.select_set(True)
    bpy.context.view_layer.update(); bpy.context.view_layer.objects.active = o
    p = os.path.join(OUT, name + ".glb"); glb(p)
    o.data.calc_loop_triangles(); c = [o.matrix_world @ v.co for v in o.data.vertices]
    print("PROP %s: %d triangles, x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f, %.2f MB" % ((name, len(o.data.loop_triangles)) + tuple(f(v[k] for v in c) for k in range(3) for f in (min, max)) + (os.path.getsize(p) / 1e6,)))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, name + ".blend"))

def previews(o, size, mid, turns=(0, 60, 120, 180, 270), px=560, samples=24):
    """view_<deg>.png on a warm floor + gameview.png (exact game projection, transparent, 8 px per game pixel, foot origin at column 160 / row 184 of 320 x 224)"""
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    w = sc.world = bpy.data.worlds.new("W"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.40, 0.42, 0.47, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.7
    bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, -0.02)); fl = bpy.context.object
    m = bpy.data.materials.new("Floor"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.20, 0.115, 0.06, 1); m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1; fl.data.materials.append(m)
    T = Vector((0, 0, mid))
    def aim(q, t=T): q.rotation_euler = (t - q.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("Sun", "SUN"); d.energy = 3.2; d.angle = 0.12; d.color = (1, 0.90, 0.74); s = bpy.data.objects.new("Sun", d); sc.collection.objects.link(s)
    cd = bpy.data.cameras.new("Cam"); cd.type = "ORTHO"; cd.clip_end = 5000; cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    def look(deg, el, t=T):
        a = math.radians(deg - 45); cam.location = t + Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))) * 400; aim(cam, t)
        b = a - math.radians(65); s.location = t + Vector((math.cos(b), math.sin(b), 1.15)) * 100; aim(s, t)     # light from the left of the picture, as the sprites are shaded
    sc.render.resolution_x = sc.render.resolution_y = px; cd.ortho_scale = size
    for g in turns: look(g, math.radians(30)); sc.render.filepath = os.path.join(OUT, "view_%d.png" % g); bpy.ops.render.render(write_still=True)
    fl.hide_render = True; sc.render.film_transparent = True; o.scale.z = 0.81650; sc.render.resolution_x = 640; sc.render.resolution_y = 448
    cd.ortho_scale = 320 / math.sqrt(2); t = Vector((0, 0, 72 / math.sqrt(2) / math.cos(math.radians(30)))); look(0, math.radians(30), t)
    sc.render.resolution_percentage = 400; sc.cycles.samples = 12
    h = size * 0.62; sc.render.use_border = True; sc.render.border_min_x = max(0, 0.5 - h / 320); sc.render.border_max_x = min(1, 0.5 + h / 320); sc.render.border_min_y = max(0, 40 / 224 - h / 224); sc.render.border_max_y = min(1, 40 / 224 + h / 224)   # only round the prop
    sc.render.filepath = os.path.join(OUT, "gameview.png"); bpy.ops.render.render(write_still=True); o.scale.z = 1.0

# ---- parts for books / furniture (2026-12-22, Massan interiors) ----
def _box(self, x0, x1, y0, y1, z0, z1, r=0.3, slot=0, grain="x", scale=32.0, off=(0.0, 0.0), special=None, end=None, M=None):
    """bevelled box.  grain = axis the texture's v runs along; off = uv offset (own piece of wood per board); special = {'-y': slot} faces that show a whole picture (uv 0..1);
    end = slot of the end grain faces; M = Matrix applied to the points"""
    lo = (x0, y0, z0); hi = (x1, y1, z1); r = min(r, *[(hi[k] - lo[k]) * 0.45 for k in range(3)]); ga = "xyz".index(grain); special = special or {}
    def P(s, a):   # corner s = (0/1, 0/1, 0/1), pulled in on the two axes other than a
        q = [(hi if s[k] else lo)[k] + (0 if k == a else (-r if s[k] else r)) for k in range(3)]; return q
    def uvof(q, a):
        o = [k for k in range(3) if k != a]
        if ga in o: v = q[ga]; u = q[[k for k in o if k != ga][0]]
        else: u, v = q[o[0]], q[o[1]]
        return (u / scale + off[0], v / scale + off[1])
    def add(pts, a, slot_, uvs=None):
        c = Vector([(lo[k] + hi[k]) / 2 for k in range(3)]); V = [Vector(p) for p in pts]; n = (V[1] - V[0]).cross(V[2] - V[0]); m = sum(V, Vector()) / len(V)
        uvs = uvs or [uvof(p, a) for p in pts]
        if n.dot(m - c) < 0: V = V[::-1]; uvs = uvs[::-1]
        if M is not None: V = [M @ v for v in V]
        self.face(V, uvs, slot_)
    for a in range(3):
        b, c = [k for k in range(3) if k != a]
        for s in (0, 1):
            cs = []
            for t in ((0, 0), (1, 0), (1, 1), (0, 1)):
                q = [0, 0, 0]; q[a] = s; q[b], q[c] = t; cs.append(q)
            pts = [P(q, a) for q in cs]; name = "-+"[s] + "xyz"[a]
            if name in special:
                up = 2 if a != 2 else 1; ri = [k for k in range(3) if k not in (a, up)][0]; mir = name in ("-x", "+y", "-z")
                uv = [((1 - q[ri]) if mir else q[ri], q[up]) for q in cs]; add(pts, a, special[name], uv)
            else: add(pts, a, end if end is not None and a == ga else slot)
    for a in range(3):                          # 12 edges along axis a
        b, c = [k for k in range(3) if k != a]
        for sb in (0, 1):
            for sc in (0, 1):
                q0 = [0, 0, 0]; q0[b] = sb; q0[c] = sc; q1 = list(q0); q1[a] = 1
                add([P(q0, b), P(q1, b), P(q1, c), P(q0, c)], b, slot)
    for i in range(8):
        q = [i & 1, i >> 1 & 1, i >> 2 & 1]; add([P(q, 0), P(q, 1), P(q, 2)], 0, slot)
Prop.box = _box

def _lathe(self, c, prof, slot=0, seg=32, vs=None, wob=None, M=None):
    """turned part: prof = [(r, z)] from the bottom up (outside), going on over the lip to the inside; v = share of the way unless vs is given"""
    d = [0.0]
    for a, b in zip(prof, prof[1:]): d.append(d[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    vs = vs or [x / d[-1] for x in d]; rows = []; uvs = []
    for (r, z), v in zip(prof, vs):
        row = []
        for j in range(seg + 1):
            a = math.tau * (j % seg) / seg; k = r * (1 + (wob(a, z) if wob else 0)); p = Vector((c[0] + k * math.cos(a), c[1] + k * math.sin(a), c[2] + z)); row.append(M @ p if M is not None else p)
        rows.append(row); uvs.append([(j / seg, v) for j in range(seg + 1)])
    self.grid(rows, uvs, slot)
Prop.lathe = _lathe

def smooth_path(pts, n=5):
    p = [Vector(q) for q in pts]; p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; o = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): o.append(0.5 * ((2 * p[i]) + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    return o + [p[-2]]

class Paint:
    """a painted picture in world units w x h (origin at the bottom left); soft shapes by distance fields"""
    def __init__(self, w, h, base, px=24, grain=0.05, seed=1):
        self.w = w; self.h = h; self.px = px; n, m = int(h * px), int(w * px); self.y, self.x = (np.mgrid[0:n, 0:m] + 0.5) / px; self.rng = np.random.default_rng(seed)
        self.c = np.ones((n, m, 3)) * np.array(base, float); self.H = np.zeros((n, m))
        g = self.noise(3.0) * 0.6 + self.noise(0.7) * 0.4; self.c *= (1 + grain * 2 * g + self.rng.normal(0, grain * 0.25, g.shape))[..., None]
    def noise(self, s):    # smooth value noise, cell size s
        gy, gx = int(self.h / s) + 3, int(self.w / s) + 3; g = self.rng.uniform(-1, 1, (gy, gx)); X, Y = self.x / s, self.y / s; i, j = X.astype(int), Y.astype(int); f = lambda t: t * t * (3 - 2 * t); a, b = f(X - i), f(Y - j)
        return (g[j, i] * (1 - a) + g[j, i + 1] * a) * (1 - b) + (g[j + 1, i] * (1 - a) + g[j + 1, i + 1] * a) * b
    def fill(self, d, col, soft=0.05, op=1.0, raise_=0.0):   # d = signed distance (< 0 inside)
        m = np.clip(0.5 - d / (2 * soft), 0, 1) * op; self.c = self.c * (1 - m[..., None]) + np.array(col, float) * m[..., None]; self.H += raise_ * m
    def disc(self, x, y, r): return np.hypot(self.x - x, self.y - y) - r
    def ring(self, x, y, r, w): return np.abs(self.disc(x, y, r)) - w / 2
    def rect(self, x0, y0, x1, y1, r=0.0):
        dx = np.abs(self.x - (x0 + x1) / 2) - (x1 - x0) / 2 + r; dy = np.abs(self.y - (y0 + y1) / 2) - (y1 - y0) / 2 + r; return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - r
    def line(self, pts, w):
        d = np.full(self.x.shape, 1e9)
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            ux, uy = bx - ax, by - ay; t = np.clip(((self.x - ax) * ux + (self.y - ay) * uy) / max(ux * ux + uy * uy, 1e-9), 0, 1); d = np.minimum(d, np.hypot(self.x - ax - t * ux, self.y - ay - t * uy))
        return d - w / 2
    def poly(self, pts):
        inside = np.zeros(self.x.shape, bool); n = len(pts)
        for i in range(n):
            (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
            if ay == by: continue
            inside ^= ((ay > self.y) != (by > self.y)) & (self.x < (bx - ax) * (self.y - ay) / (by - ay) + ax)
        d = self.line(list(pts) + [pts[0]], 0.0); return np.where(inside, -d, d)
    def curve(self, pts, w, n=6): return self.line([(p.x, p.y) for p in smooth_path([(x, y, 0) for x, y in pts], n)], w)
    def glyphs(self, x0, x1, y, h, col, w=0.28, seed=0):   # a line of invented letters
        r = np.random.default_rng(seed); x = x0
        while x + h * 0.5 < x1:
            k = r.integers(0, 5); q = h * r.uniform(0.45, 0.62); P = {0: [(0, 0), (0, 1), (1, .6)], 1: [(0, 1), (.5, 0), (1, 1)], 2: [(1, 1), (0, .7), (1, .3), (0, 0)], 3: [(0, 0), (.5, 1), (1, 0)], 4: [(0, 1), (1, 1), (.4, .5), (.9, 0)]}[int(k)]
            self.fill(self.line([(x + a * q, y + b * h) for a, b in P], w), col, 0.05); x += q + h * 0.32

def wood(name, c=(150, 84, 34), planks=4, seed=1, n=512, rough=0.78, contrast=1.0, w=None):
    """tileable wood, v along the grain: `planks` different boards side by side over u 0..1 (no seams painted: the boards are geometry)"""
    r = np.random.default_rng(seed); v, u = np.mgrid[0:n, 0:n] / n; b = (u * planks).astype(int); ph = r.uniform(0, 6.28, planks)[b]; t = u * planks % 1; T = math.tau
    g = u * planks * 2.2 + 0.13 * np.sin(T * v + ph) + 0.03 * np.sin(T * 2 * v + 2 * ph)
    kn = np.hypot((t - 0.5 - 0.25 * np.sin(3 * ph)) * 2.2, ((v - (0.5 + 0.35 * np.sin(5 * ph)) + 0.5) % 1 - 0.5) * 8); g += 0.5 * np.exp(-kn * kn * 1.5)
    s = 1 + contrast * (0.07 * np.cos(2 * ph) + 0.055 * np.sin(T * 1.6 * g) + 0.045 * np.sin(T * 5 * g + ph) + 0.03 * np.sin(T * 13 * g)) - contrast * 0.35 * np.exp(-kn * kn * 9)
    s += r.normal(0, 0.018, u.shape); fine = r.normal(0, 1, (8, n)); s += 0.03 * contrast * np.repeat(fine, n // 8, 0)
    return material(name, s[..., None] * np.array(c, float), rough)

def group_sheet(objs, name, width, px=(1700, 620), views=((0, 30), (75, 24), (180, 30)), samples=20, gap=5.0, floor=(0.20, 0.115, 0.06), rows=1):
    """all objects of a group side by side (their exported origins are not changed): name_<deg>.png.  They stand in rows across the picture and turn on the spot."""
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    w = sc.world = bpy.data.worlds.new("W"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.40, 0.42, 0.47, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.75
    bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, -0.02)); fl = bpy.context.object; m = bpy.data.materials.new("Floor"); m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = floor + (1,); m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1; fl.data.materials.append(m)
    d = bpy.data.lights.new("Sun", "SUN"); d.energy = 3.2; d.angle = 0.12; d.color = (1, 0.90, 0.74); s = bpy.data.objects.new("Sun", d); sc.collection.objects.link(s); s.rotation_euler = Vector((0.75, 1.0, -1.25)).to_track_quat("-Z", "Y").to_euler()
    cd = bpy.data.cameras.new("Cam"); cd.type = "ORTHO"; cd.clip_end = 9000; cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = px; cd.ortho_scale = width
    per = math.ceil(len(objs) / rows)
    for deg, el in views:
        e = math.radians(el); a = math.radians(deg - 45); R = []
        for o in objs:       # extent across / along the view after turning on the spot
            cs = [Vector(c) for c in o.bound_box]; t = -a - math.pi / 2; q = [(c.x * math.cos(t) - c.y * math.sin(t), c.x * math.sin(t) + c.y * math.cos(t), c.z) for c in cs]
            R.append((min(c[0] for c in q), max(c[0] for c in q), min(c[1] for c in q), max(c[1] for c in q), max(c[2] for c in q)))
        yy = 0.0; ys = []; tops = []
        for k in range(rows):
            it = list(range(k * per, min(len(objs), (k + 1) * per))); tot = sum(R[i][1] - R[i][0] for i in it) + gap * (len(it) - 1); x = -tot / 2; back = max(R[i][3] - R[i][2] for i in it); hi = max(R[i][4] for i in it)
            if k: yy -= hi / math.tan(e) * 0.8 + gap
            for i in it:
                objs[i].rotation_euler = (0, 0, -a - math.pi / 2); objs[i].location = (x - R[i][0], yy - R[i][3], 0); x += R[i][1] - R[i][0] + gap
            ys.append(yy); tops.append(hi); yy -= back
        top = tops[0] * math.cos(e) ; bot = yy * math.sin(e); mid = (top + bot) / 2
        cam.location = (0, -2000 * math.cos(e), 2000 * math.sin(e) + mid / math.cos(e)); cam.rotation_euler = (math.pi / 2 - e, 0, 0)
        sc.render.filepath = os.path.join(OUT, "%s_%d.png" % (name, deg)); bpy.ops.render.render(write_still=True)
    for q in (fl, s, cam): bpy.data.objects.remove(q)      # the next sheet brings its own
