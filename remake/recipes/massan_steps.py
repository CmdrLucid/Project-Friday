"""Massan stairs (room 592) as a GAME asset: the approved log-stump steps (asset 4, recipes/steps_c.py, user 2026-10-25
'ja die passen') rebuilt with embedded image textures (style of recipes/massan_homes.py) and placed on the real step cells.
Run: flatpak run --command=blender org.blender.Blender -b --factory-startup --python-exit-code 1 -P "$PWD/remake/recipes/massan_steps.py"
Writes ~/.landstalker_remake/assets/game/near/massan_square/Steps.glb (local only; the step cells come from the user's ROM).

Steps = walkable cells one step above their south neighbour in the stair block between the square and the terrace
(height map x 11..20, rows 14 / 15; roomdata 'steps'). Each run of step cells is filled with upright stumps in two staggered
rows (7.5 apart, radius 3.1..4.2) whose tops are at the cell height (walkable surface), feet sunk below the lower ground.
Same origin as MassanPlateau / MassanRidge (massan_terrain.py: x - 256, north = 304 - y, z + 64)."""
from pathlib import Path
from math import sin, cos, tau, hypot
from random import Random
import os, sys
import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'lib')]
import roomdata as rd
import massan_homes as home

home.far = False
OUT = home.ASSETS / 'game' / 'near' / 'massan_square'
FLOOR = 64


def runs():
    rom = os.path.expanduser(os.environ.get('R_ROM', '~/Documents/NonSteamGames/landstalker/landstalker.md'))
    R = rd.classify(rd.load(rom, 592))
    cells = sorted(p for p, e in R['steps'] if e == 'S' and 11 <= p[0] <= 20 and 14 <= p[1] <= 15)
    out = []
    for x, y in cells:
        h = R['cells'][(x, y)]['h']
        if out and out[-1][1] == y and out[-1][2] == h and out[-1][0][1] == x:
            out[-1][0][1] = x + 1
        else:
            out.append([[x, x + 1], y, h])
    return out


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bark = home.pigment("Stump bark", "c08e52", "bark")      # ochre bark (cmat 'stump' of steps_c)
    top = home.pigment("Stump top", "c3c8d2", "ring")        # weathered grey-blue tops with growth rings
    earth = home.pigment("Stump earth", "5c3d26", "bark")    # dark earth between the stumps (hides the terrain's grey riser)
    verts, faces, uvs, mats = [], [], [], []
    rnd = Random(31)
    def P(x, y, z):
        return (x - 256.0, 304.0 - y, FLOOR + z)
    count = 0
    for (x0c, x1c), cy, h in runs():
        x0, x1 = x0c * 16.0, x1c * 16.0
        front = (cy + 1) * 16.0
        zt = 16.0 * h
        zb = 16.0 * (h - 1) - 3.0
        for j in range(2):
            # the terrain already has a block for each step: the front row stands IN FRONT of its riser, the back row
            # on its top; the tops are 0.6 above the walking height so they form the visible step (first try: hidden inside)
            yc0 = front - 1.0 - j * 7.5
            x = x0 + 0.6 + (2.6 if j % 2 else 0.0) * rnd.random()
            while x < x1 - 2.5:
                r = 3.1 + rnd.random() * 1.1
                xc = x + r
                x = xc + r + rnd.random() * 0.6
                if xc > x1 - 1.5:
                    break
                yc = yc0 + (rnd.random() - .5) * 1.4
                t = zt + 0.6 + (rnd.random() - .5) * 0.4
                sa, sb = (rnd.random() - .5) * .08, (rnd.random() - .5) * .08
                rb = r * (1.0 + rnd.random() * .1)
                rt = r * (0.92 + rnd.random() * .06)
                n = 14
                base = len(verts)
                for i in range(n + 1):                       # side: bottom / top rings, seam duplicated for the UV
                    a = tau * i / n
                    for z, rr in ((zb, rb), (None, rt)):
                        dx, dy = cos(a) * rr, sin(a) * rr
                        zz = t + sa * dx + sb * dy if z is None else z
                        verts.append(P(xc + dx, yc + dy, zz))
                for i in range(n):
                    a, b = base + 2 * i, base + 2 * i + 2
                    faces.append((a, b, b + 1, a + 1))
                    u0, u1 = 2.0 * i / n, 2.0 * (i + 1) / n
                    v0, v1 = 0.0, (t - zb) / 24.0
                    uvs.append(((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
                    mats.append(0)
                c = len(verts)                               # top cap: a slight dome with a disc UV (growth rings)
                verts.append(P(xc, yc, t + 0.5))
                ring = []
                for i in range(n):
                    a = tau * i / n
                    dx, dy = cos(a) * rt, sin(a) * rt
                    ring.append(len(verts))
                    verts.append(P(xc + dx, yc + dy, t + sa * dx + sb * dy))
                for i in range(n):
                    i2 = (i + 1) % n
                    faces.append((c, ring[i], ring[i2]))
                    a1, a2 = tau * i / n, tau * i2 / n
                    uvs.append(((.5, .5), (.5 + .5 * cos(a1), .5 + .5 * sin(a1)), (.5 + .5 * cos(a2), .5 + .5 * sin(a2))))
                    mats.append(1)
                count += 1
        # dark earth plate just in front of the terrain riser, between the stumps
        b = len(verts)
        for (xx, zz) in ((x0, zb), (x1, zb), (x1, zt), (x0, zt)):
            verts.append(P(xx, front + 0.5, zz))
        faces.append((b, b + 1, b + 2, b + 3))
        uvs.append(((0, 0), (4, 0), (4, 1), (0, 1)))
        mats.append(2)
    me = bpy.data.meshes.new("Steps")
    me.from_pydata(verts, [], faces)
    uv = me.uv_layers.new(name="UVMap")
    k = 0
    for poly, fu in zip(me.polygons, uvs):
        for li, (u, v) in zip(poly.loop_indices, fu):
            uv.data[li].uv = (u, v)
    for poly, m in zip(me.polygons, mats):
        poly.material_index = m
        poly.use_smooth = m == 0
    me.materials.append(bark)
    me.materials.append(top)
    me.materials.append(earth)
    me.validate()
    ob = bpy.data.objects.new("Steps", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / 'Steps.glb'
    bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB', use_selection=True, export_apply=True,
                              export_yup=True, export_image_format='JPEG', export_jpeg_quality=86)
    me.calc_loop_triangles()
    print('massan_steps:', count, 'stumps,', len(me.loop_triangles), 'triangles,', path.stat().st_size, 'bytes ->', path, flush=True)


if __name__ == '__main__':
    build()
