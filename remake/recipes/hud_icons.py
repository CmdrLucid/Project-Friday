"""HD icons for the HUD discs (remake/godot/hud.gd), rendered from our own game models (user 2026-12-22: not the pixel icons).
Sword = the blade and hilt of Nigel's game model (vertices of the groups 'Blade' / 'Sword' + the hilt ring), laid diagonally as an item icon;
EkeEke = massan_items/EkeEke.glb, Idol_Stone = gumi_things/Idol_Stone.glb, Key = shrine_key/Key.glb, Key_Flat = the same lying, Money_Bag = money_bag/MoneyBag.glb (both for the lines bottom right, user 2026-12-25). Writes ~/.landstalker_remake/assets/hud/<Name>.png (256 x 256, transparent).
Blender 5.2:  flatpak run --command=blender org.blender.Blender -b --factory-startup --python-exit-code 1 -P "$PWD/remake/recipes/hud_icons.py"
"""
import os
from pathlib import Path
from math import radians
import bpy
import numpy as np
from mathutils import Vector as V, Matrix as M

base = Path(os.environ.get("LANDSTALKER_REMAKE_ASSETS", Path.home()/'.landstalker_remake/assets'))
out = base/'hud'
SIZE = 256
SCABBARD = ('Chestnut chape', 'Burnished leather rim', 'Soft silver', 'Silver seams')   # materials of the scabbard around the blade


def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def load(f):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(f))
    return [o for o in bpy.data.objects if o not in before]


def sword():
    objs = load(base/'game/near/nigel_study/charm01/Nigel.glb')
    parts = []
    for o in objs:
        if o.type != 'MESH':
            continue
        groups = {g.index: g.name for g in o.vertex_groups}
        keep = set()
        for v in o.data.vertices:
            w = sum(g.weight for g in v.groups if groups.get(g.group) in ('Blade', 'Sword'))
            if w > 0.5:
                keep.add(v.index)
        if o.name == 'Hilt ring':
            keep = set(range(len(o.data.vertices)))
        if len(keep) < 20:
            continue
        if o.name == 'Scabbard loop':
            continue                       # at rest the sword sits in its scabbard: leave the scabbard out, the bare blade shows
        sheath = {i for i, m in enumerate(o.data.materials) if m and m.name in SCABBARD}
        faces = [p for p in o.data.polygons if all(i in keep for i in p.vertices) and p.material_index not in sheath]
        if not faces:
            continue
        idx = sorted({i for p in faces for i in p.vertices})
        remap = {i: k for k, i in enumerate(idx)}
        me = bpy.data.meshes.new('part')
        me.from_pydata([o.matrix_world @ o.data.vertices[i].co for i in idx], [], [[remap[i] for i in p.vertices] for p in faces])
        for m in o.data.materials:
            me.materials.append(m)
        for p, q in zip(me.polygons, faces):
            p.material_index = q.material_index
            p.use_smooth = True
        uv = o.data.uv_layers.active
        if uv:
            nu = me.uv_layers.new()
            loops = [l for q in faces for l in q.loop_indices]
            for l, k in zip(me.loops, loops):
                nu.data[l.index].uv = uv.data[k].uv
        for src in [a for a in o.data.attributes if a.name == 'Color']:     # the paint lives in the corner / point colours
            dst = me.attributes.new('Color', src.data_type, src.domain)
            if src.domain == 'POINT':
                for k, i in enumerate(idx):
                    dst.data[k].color = src.data[i].color
            else:
                loops = [l for q in faces for l in q.loop_indices]
                for k, l in enumerate(loops):
                    dst.data[k].color = src.data[l].color
            me.color_attributes.active_color = dst
        part = bpy.data.objects.new('Sword part', me)
        bpy.context.collection.objects.link(part)
        parts.append((part, o.name))
    for o in objs:
        bpy.data.objects.remove(o)
    pts = np.array([tuple(p.matrix_world @ v.co) for p, _ in parts for v in p.data.vertices])
    centre = pts.mean(0)
    u, s, vt = np.linalg.svd(pts - centre)
    axis = V(vt[0])
    hilt = np.array([tuple(p.matrix_world @ v.co) for p, n in parts if n == 'Hilt ring' for v in p.data.vertices])
    if len(hilt) and (V(hilt.mean(0)) - V(centre)).dot(axis) > 0:
        axis = -axis                       # the axis points from the hilt to the tip
    # tip to the upper right, as item icons lie
    rot = axis.rotation_difference(V((1, 0, 1)).normalized()).to_matrix().to_4x4()
    for p, _ in parts:
        p.matrix_world = rot @ M.Translation(-V(centre)) @ p.matrix_world
    return [p for p, _ in parts]


def eke():
    objs = [o for o in load(base/'massan_items/EkeEke.glb') if o.type == 'MESH']
    pts = np.array([tuple(o.matrix_world @ v.co) for o in objs for v in o.data.vertices])
    c = (pts.min(0) + pts.max(0)) / 2
    for o in objs:
        o.matrix_world = M.Translation(-V(c)) @ M.Rotation(radians(-20), 4, 'Z') @ o.matrix_world
    return objs


def render(name, objs, tilt=12.0):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 32
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = SIZE
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.world = bpy.data.worlds.new('w')
    sc.world.color = (.45, .42, .45)
    for p, w, r, col in [((-30, -45, 50), 26000, 30, (1, .86, .70)), ((40, -30, 20), 12000, 26, (.70, .82, 1)), ((10, 30, 40), 18000, 24, (1, .9, .75))]:
        bpy.ops.object.light_add(type='AREA', location=p)
        l = bpy.context.object
        l.data.energy, l.data.size, l.data.color = w, r, col
        l.rotation_euler = (-l.location).to_track_quat('-Z', 'Y').to_euler()
    pts = np.array([tuple(o.matrix_world @ v.co) for o in objs for v in o.data.vertices])
    bpy.ops.object.camera_add()
    cam = sc.camera = bpy.context.object
    cam.data.type = 'ORTHO'
    e = radians(tilt)
    cam.location = V((0, -100 * np.cos(e), 100 * np.sin(e)))
    cam.rotation_euler = (V((0, 0, 0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    view = cam.matrix_world.inverted()
    q = np.array([tuple(view @ V(p)) for p in pts])
    cam.data.ortho_scale = max(np.ptp(q[:, 0]), np.ptp(q[:, 1])) * 1.12
    cam.data.shift_x = (q[:, 0].max() + q[:, 0].min()) / 2 / cam.data.ortho_scale
    cam.data.shift_y = (q[:, 1].max() + q[:, 1].min()) / 2 / cam.data.ortho_scale
    out.mkdir(parents=True, exist_ok=True)
    sc.render.filepath = str(out/(name + '.png'))
    bpy.ops.render.render(write_still=True)
    print('icon', sc.render.filepath, flush=True)


def thing(file, turn=-20):
    objs = [o for o in load(base/file) if o.type == 'MESH']
    pts = np.array([tuple(o.matrix_world @ v.co) for o in objs for v in o.data.vertices])
    c = (pts.min(0) + pts.max(0)) / 2
    for o in objs:
        o.matrix_world = M.Rotation(radians(turn), 4, 'Z') @ M.Translation(-V(c)) @ o.matrix_world
    return objs


def lying(file):
    """the key of the line above the golds: lies level, its ring to the left, seen on its broad side (as the 10 x 4 key of the classic modern HUD, patch_autokey.py)"""
    objs = [o for o in load(base/file) if o.type == 'MESH']
    pts = np.array([tuple(o.matrix_world @ v.co) for o in objs for v in o.data.vertices])
    c, size = (pts.min(0) + pts.max(0)) / 2, np.ptp(pts, axis=0)
    a, b, d = [int(i) for i in np.argsort(-size)]              # long, broad, thin
    q = pts[:, a] - c[a]
    left = -1 if np.ptp(pts[q < -.3 * size[a]][:, b]) > np.ptp(pts[q > .3 * size[a]][:, b]) else 1      # the ring is the broader end
    R = M(((0, 0, 0), (0, 0, 0), (0, 0, 0)))
    R[0][a], R[2][b], R[1][d] = -left, 1, 1
    if R.determinant() < 0:
        R[1][d] = -1
    for o in objs:
        o.matrix_world = R.to_4x4() @ M.Translation(-V(c)) @ o.matrix_world
    print('key', size, 'ring', 'left' if left < 0 else 'turned')
    return objs


if __name__ == '__main__':
    clean()
    render('Key_Flat', lying('shrine_key/Key.glb'), tilt=0.0)
    clean()
    render('Money_Bag', thing('money_bag/MoneyBag.glb', 0), tilt=14.0)
    if os.environ.get('ONLY') == 'golds': raise SystemExit
    clean()
    render('Idol_Stone', thing('gumi_things/Idol_Stone.glb'))
    clean()
    render('Key', thing('shrine_key/Key.glb'))
    clean()
    render('Garlic', thing('mir_things/Garlic.glb'))
    clean()
    render('Sword', sword())
    clean()
    render('EkeEke', eke(), tilt=18.0)
