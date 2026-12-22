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

def export(o, name):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    p = os.path.join(OUT, name + ".glb"); bpy.ops.export_scene.gltf(filepath=p, use_selection=True, export_format="GLB", export_apply=True)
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
