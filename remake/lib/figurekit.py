"""figurekit.py - parts shared by the figures Ink, Wally and King Nole (2026-12-23): eyes with lids, spikes, closed fists of any size, shiny metal, height, pictures.
Built on the helpers of recipes/friday/model02.py (line, egg, body, patch) and recipes/orc.py (Skin = parts melted into one surface, limb, hand, preview)."""
import sys
from math import sin, cos, pi, tau, radians
from pathlib import Path
import bpy
from mathutils import Vector as V, Matrix
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'recipes'))
from friday import model02 as sculpt
from friday.model02 import body, line, egg, patch, X, Y, Z
import old_man
import orc
from orc import Skin, limb, preview

sides = (-1, 1)
EYES = {}                                                 # side: (centre, axis of the lid, radius) of the last eyes built


def across(d):
    """a direction square to d"""
    d = V(d).normalized()
    a = X if abs(d.x) < .8 else Y
    return (a-d*a.dot(d)).normalized()


def spike(c, foot, d, r, length, n=14, bend=V((0, 0, 0)), sink=.5, belly=.62):
    """pointed cone that stands in the surface at foot; bend = how far the tip is carried aside"""
    p, d, b = V(foot), V(d).normalized(), V(bend)
    at = lambda q: p+d*length*q+b*q*q
    line(c, [(*(p-d*(sink+.1)), 0), (*(p-d*sink), r), (*p, r*.98), (*at(.35), r*belly*1.06), (*at(.7), r*belly*.52), (*at(.94), r*.13), (*at(1), 0)], across(d), n, 3)


def ring(c, centre, d, r, w, h=None, n=28, k=9, flat=1.0, up=None):
    """round band about the axis d; w = half its width along d, h = half its thickness"""
    d = V(d).normalized()
    u = across(d) if up is None else (V(up)-d*V(up).dot(d)).normalized()
    v = d.cross(u)
    line(c, [(*(V(centre)+u*cos(t)*r+v*sin(t)*r*flat), w, h or w) for t in (tau*i/n for i in range(-1, n+2))], d, k, 1)        # overlaps itself: no seam


def turned(c, centre, d, prof, n=28, gain=lambda i, t: 1, flat=1.0, up=None):
    """turned part about the axis d: prof = (along, radius)"""
    d = V(d).normalized()
    u = across(d) if up is None else (V(up)-d*V(up).dot(d)).normalized()
    v = d.cross(u)
    rows = []
    for i, (q, r) in enumerate(prof):
        if r <= 0:
            rows.append([sculpt.vertex(V(centre)+d*q, c, gain(i, 0))])
        else:
            rows.append([sculpt.vertex(V(centre)+d*q+(u*cos(t)+v*sin(t)*flat)*r, c, gain(i, t)) for t in (tau*j/n for j in range(n))])
    sculpt.mesh.surface(rows)


def fist(side, path, along, back, hole, group, size, tint, nail, square=True):
    """closed fist of recipes/orc.py in any size, grown out of the wrist; returns the middle of the grip"""
    orc.skin, orc.ivory, orc.paths = tint, nail, {side: path}
    first = len(sculpt.mesh.coords)
    w = path[2]
    f = (path[2]-path[1]).normalized()
    along = V(along)
    if square:
        along = (along-f*along.dot(f)).normalized()          # straight wrist
    c = orc.hand(w, along, f, back, hole/size, group)
    if hole/size < .3:                                    # an empty fist: no view through it from the thumb side
        a = along.normalized()
        g = (f-a*f.dot(a)).normalized()
        e = V(back)
        e = (e-a*e.dot(a)-g*e.dot(g)).normalized()
        egg(tint, c+a*.1, (2.55, 1.05, 1.05), Matrix((a, g, e)).transposed().to_euler(), 14, 10)
        egg(tint, c+a*.7-g*1.15-e*.25, (1.9, 1.45, 1.3), Matrix((a, g, e)).transposed().to_euler(), 14, 10)
    co = sculpt.mesh.coords
    for i in range(first, len(co)):
        co[i] = w+(V(co[i])-w)*size
    return w+(c-w)*size


def eye(c, look, r, s, ball, iris, pupil, lid, rim, low=None, slope=.36, open_=.42, under=-.62, size=(.60, .54, .27), drop=.10, glint=True, lid_group=None):
    """eyeball with an upper lid that slopes down to the nose (slope) and a lower lid; s = +1 his left eye"""
    look = V(look).normalized()
    u = look.cross(Z).normalized()
    if u.x < 0:
        u = -u                                            # u = towards +X
    v = u.cross(look)
    if v.z < 0:
        v = -v
    low = low or lid
    EYES[s] = (V(c), u.copy(), r)
    home = sculpt.group

    def at(a, b, k=1.):
        return c+(u*a+v*b+look*max(0, 1-a*a-b*b)**.5)*(r*k)
    egg(ball, c, (r, r, r), n=22, r=14)
    for rad, col, k in ((size[0], rim, 1.015), (size[1], iris, 1.03), (size[2], pupil, 1.045)):
        rows = [[sculpt.vertex(at(rad*q*cos(t), rad*q*sin(t)-drop, k), col) for t in (tau*i/24 for i in range(24))] for q in (1, .66, .33)]
        rows.append([sculpt.vertex(at(0, -drop, k), col)])
        sculpt.mesh.surface(rows)
    if glint:
        egg('fffdf2', at(-.20, .12, 1.05), (.15*r, .1*r, .15*r), n=10, r=7)
    for top in (True, False):
        if lid_group:                                     # the upper lid is a part of its own that turns about the eyeball: blink
            sculpt.group = lid_group if top else home
        grid = []
        for i in range(9):
            row = []
            for j in range(19):
                b = -1.45+2.9*j/18
                inner = -s*sin(b)
                edge = open_-slope*inner if top else under-.05*inner
                lat = edge+(((2.1 if lid_group else 1.35) if top else -1.35)-edge)*i/8
                row.append(c+(u*(sin(b)*cos(lat))+v*sin(lat)+look*(cos(b)*cos(lat)))*(r*1.13))
            grid.append(row)
        patch(lid if top else low, grid, lambda p, q: .86+.12*p)
        line(rim if top else low, [(*p, .085*r*sin(pi*j/18)**.5 if 0 < j < 18 else 0) for j, p in enumerate(grid[0])], Y, 7, 1)
    sculpt.group = home


def shiny(ob, groups):
    """parts named in groups = {prefix: (metallic, roughness)} get their own material (same painted picture)"""
    names = {g.index: g.name for g in ob.vertex_groups}
    slots = {}
    for p in ob.data.polygons:
        g = names[ob.data.vertices[p.vertices[0]].groups[0].group]
        for k, (metal, rough) in groups.items():
            if g.startswith(k):
                if (metal, rough) not in slots:
                    m = ob.data.materials[0].copy()
                    m.name = ob.name+' metal %d' % len(slots)
                    b = m.node_tree.nodes.get('Principled BSDF')
                    for name, value in (('Metallic', metal), ('Roughness', rough)):
                        for l in list(b.inputs[name].links):
                            m.node_tree.links.remove(l)
                        b.inputs[name].default_value = value
                    ob.data.materials.append(m)
                    slots[(metal, rough)] = len(ob.data.materials)-1
                p.material_index = slots[(metal, rough)]
                break


def fill_palette(ob):
    """the unused fields of the painted colour table are white and shine through as pale dots on thin dark lines seen from afar (small mip levels): give them the mean colour"""
    import numpy as np
    im = next(n.image for n in ob.data.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE')
    w, h = im.size
    q = np.empty(w*h*4, dtype='f')
    im.pixels.foreach_get(q)
    q = q.reshape(h, w, 4)
    empty = [(y, x) for y in range(0, h, 64) for x in range(0, w, 64) if q[y:y+64, x:x+64, :3].min() > .995]
    used = np.ones((h, w), bool)
    for y, x in empty:
        used[y:y+64, x:x+64] = False
    mean = q[used][:, :3].mean(0)
    for y, x in empty:
        q[y:y+64, x:x+64, :3] = mean*.6
    im.pixels.foreach_set(q.ravel())
    im.pack()
    print(ob.name, 'colour table: %d empty fields filled' % len(empty), flush=True)


def count():
    n = {}
    for f in sculpt.mesh.faces:
        k = sculpt.mesh.weights[f[0]]
        n[k] = n.get(k, 0)+len(f)-2
    print('triangles', sum(n.values()), n, flush=True)


def export(obs, file):
    for ob in obs:
        fill_palette(ob)
    for ob in bpy.data.objects:
        ob.select_set(ob in obs)
    bpy.context.view_layer.objects.active = obs[0]
    for ob in obs:
        q = [v.co for v in ob.data.vertices]
        print(ob.name, 'x %.2f .. %.2f  y %.2f .. %.2f  z %.2f .. %.2f' % tuple(f(v[a] for v in q) for a in range(3) for f in (min, max)), flush=True)
    bpy.ops.export_scene.gltf(filepath=str(file), export_format='GLB', use_selection=True, export_animations=False, export_vertex_color='NONE', export_image_format='AUTO')
    import palette_uv; palette_uv.fix(file)                           # no white points at the edges
    print(file, file.stat().st_size, 'bytes', flush=True)
