"""TRIAL beside the current Nigel (user 2026-12-22: 'probier mal 2 mit B'): shadow under the fringe with amber eyes shining out, stronger contrast.
Open idle01/Nigel.blend in Blender 5.2; writes charm01/ (Nigel.blend, Nigel.glb, SlashArc.glb). idle01 and look01 stay untouched. Shape, bones and
clips are the same, only colours change (and the light point in the eyes is larger). Everything is painted into textures, base colours and one vertex
colour (COLOR_0), nothing depends on Blender's nodes, so the game shows the same. Fringe shadow and dark folds are computed in the rest pose."""
from math import *
from pathlib import Path
from shutil import copyfile
import random
import bpy
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
sc = bpy.context.scene; src = Path(bpy.data.filepath); assert src.parent.name == 'idle01'
out = src.parent.parent/'charm01'; out.mkdir(parents=True, exist_ok=True); bpy.context.preferences.filepaths.save_version = 0
rig = next(o for o in sc.objects if o.type == 'ARMATURE'); random.seed(4)
objs = [o for o in sc.objects if o.type == 'MESH' and o.parent == rig and o.name != 'Carried barrel' and not o.name.startswith('Hit fleck')]
def st(x): x = min(1., max(0., x)); return x*x*(3-2*x)
def bsdf(m): return m.node_tree.nodes.get('Principled BSDF')

# ---- colours: (materials, multiply, saturation, value, roughness, dark folds) ----------------------------------------------
TONES = ((('Moulded saddle leather', 'Underlap', 'Flex panel', 'Bridle leather'), (.33, .27, .28), 1.05, 1., .38, .8),
         (('Oiled calfskin', 'Cognac toe', 'leather'), (1.32, 1.08, .72), 1.1, 1.05, .36, .9),
         (('Slate twill',), (1, 1, 1), 1., 1.2, None, .9), (('linen',), (1, 1, 1), .35, 1.25, None, .9), (('Cloud blue lining', 'Lower turn'), (1, 1, 1), 1.35, .9, None, .95),
         (('Forest green shirt', 'pine', 'Pine sleeve', 'jade'), (.52, 1.06, .86), 1.1, 1., None, .75),
         (('hair',), (.86, .78, .68), 1., 1., .5, .5), (('ochre',), (.98, .95, .9), 1., 1., .55, .35), (('honey',), (1, .97, .92), 1., 1., .42, .5), (('wheat',), (1, 1.04, 1.1), 1., 1., .42, .35)      # user: the sideburn and the dark lock were too brown
        ,
         (('Pack pocket', 'Russet hide', 'Soft leather'), (.8, .72, .66), 1.05, 1., None, .9))
def tone(c, mul, sat, val):
    """hue / saturation / value and multiply on linear colours (n x 3)"""
    hi = c.max(1, keepdims=True); return np.clip((hi+(c-hi)*sat)*val*np.array(mul), 0, 1)
lin = lambda c: np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4); srgb = lambda c: np.where(c <= .0031308, c*12.92, 1.055*c**(1/2.4)-.055)
FOLD = {}
for names, mul, sat, val, rough, fold in TONES:
    for n in names:
        m = bpy.data.materials.get(n)
        if not m: continue
        FOLD[n] = fold; b = bsdf(m); s = b.inputs['Base Color']
        if s.is_linked:
            node = s.links[0].from_node; im = node.image.copy(); im.name = 'Charm '+n; px = np.empty(im.size[0]*im.size[1]*4, 'f'); im.pixels.foreach_get(px); px = px.reshape(-1, 4)
            colour = im.colorspace_settings.name == 'sRGB'; c = lin(px[:, :3]) if colour else px[:, :3]; c = tone(c, mul, sat, val); px[:, :3] = srgb(c) if colour else c; im.pixels.foreach_set(px.ravel()); im.update(); im.pack(); node.image = im
        else: s.default_value = (*tone(np.array([s.default_value[:3]]), mul, sat, val)[0], 1)
        if rough is not None:
            for l in list(b.inputs['Roughness'].links): m.node_tree.links.remove(l)
            b.inputs['Roughness'].default_value = rough
def flat(n, c, glow=(0, 0, 0)): b = bsdf(bpy.data.materials[n]); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Emission Color'].default_value = (*glow, 1); b.inputs['Emission Strength'].default_value = 1. if any(glow) else 0.
flat('ivory', (1, 1, 1), (.20, .185, .17)); flat('iris', (1, 1, 1), (.07, .03, .006)); flat('glint', (1, 1, 1), (.8, .8, .8)); flat('brow', (.12, .04, .012))

# ---- vertex colour --------------------------------------------------------------------------------------------------------
W = {o: [o.matrix_world@v.co for v in o.data.vertices] for o in objs}
solid = BVHTree.FromPolygons([p for o in objs for p in W[o]], [tuple(i+k for i in f.vertices) for o, k in zip(objs, np.cumsum([0]+[len(W[o]) for o in objs])) for f in o.data.polygons])
trav = bpy.data.objects['Traveller']; name = [m.name for m in trav.data.materials]
hair = BVHTree.FromPolygons(W[trav], [tuple(f.vertices) for f in trav.data.polygons if name[f.material_index] in ('hair', 'honey', 'wheat', 'ochre')])
DIRS = [V((sqrt(1-z*z)*cos(i*2.39996), sqrt(1-z*z)*sin(i*2.39996), z)) for i in range(60) for z in [(i+.5)/30-1]]
def folds(p, n):
    t = w = 0.
    for d in DIRS:
        k = n.dot(d)
        if k > .08: w += k; h = solid.ray_cast(p+n*.045+d*.01, d, 1.6)[3]; t += k*(1 if h is None else h/1.6*.35)
    return t/w if w else 1.
def smoothed(me, val, turns):
    nb = {i: [] for i in val}
    for e in me.edges:
        a, b = e.vertices
        if a in val and b in val: nb[a].append(b); nb[b].append(a)
    for _ in range(turns): val = {i: (val[i]+sum(val[j] for j in nb[i]))/(1+len(nb[i])) for i in val}
    return val
eye = [W[trav][i].z for f in trav.data.polygons if name[f.material_index] == 'iris' for i in f.vertices]; EYE = min(eye), max(eye); DZ = EYE[0]-24.42      # the sketch was made in Stand, colours are painted in the rest pose
fy = min(W[trav][i].y for f in trav.data.polygons if name[f.material_index] == 'iris' for i in f.vertices)+3.84
print('CHECK rest pose against Stand: eyes', [round(x, 2) for x in EYE], 'shift z', round(DZ, 2), 'y', round(fy, 2), flush=True)
LIGHT = [V((-.12+random.uniform(-.12, .12), -.22+random.uniform(-.12, .12), 1)).normalized() for _ in range(28)]
for o in objs:
    me = o.data; mats = [m.name if m else '' for m in me.materials]; use = {}
    for f in me.polygons:
        for i in f.vertices: use.setdefault(i, mats[f.material_index])
    col = np.ones((len(me.vertices), 4), 'f'); nm = o.matrix_world.to_3x3()
    dark = {i: folds(W[o][i], (nm@me.vertices[i].normal).normalized()) for i, n in use.items() if n in FOLD}; dark = smoothed(me, dark, 2)
    ball = o.name.startswith('Armhole')                                 # the ball of the shoulder lies hidden at rest but shows with every move of the arm: painted dark it was a dark patch on the shirt (user 2026-12-23)
    for i, k in dark.items(): col[i, :3] = max(1-FOLD[use[i]]*(1-k), .93 if ball else .72 if use[i] in ('hair', 'ochre', 'honey', 'wheat') else .30)      # hidden points under other parts are pitch black and would shine through at the edges
    if o == trav:
        val = {}
        for i, n in use.items():
            p = W[o][i]-V((0, fy, DZ))
            if n in ('skin', 'lip', 'Lip contour', 'Lower lip') and p.z > 22.3 and p.y < .2 and abs(p.x) < 4.2:
                k = sum(hair.ray_cast(W[o][i]+V((0, -.05, .02)), d, 9)[0] is not None for d in LIGHT)/len(LIGHT)
                val[i] = max(k, .55*st((p.z-25.55)/.5))*st((p.z-24.55)/.95)*st((-p.y-1.25-.25*max(0, 25.4-p.z))/1.0)*st((3.0-abs(p.x+.35))/.7)      # only below the fringe, not at the temples; only below the fringe: forehead, brows, sockets; never the cheeks
            elif n == 'iris': u = st((p.z-24.5)/.85); col[i, :3] = [a+(b-a)*u for a, b in zip((.95, .46, .07), (.20, .045, .012))]
            elif n == 'ivory': u = min(1., max(0., (p.z-25.05)/.45)); col[i, :3] = [a+(b-a)*u for a, b in zip((1., .95, .88), (.494, .447, .468))]
        for i, k in smoothed(me, val, 3).items(): col[i, :3] = [1-k*(1-c) for c in (.66, .45, .35)]
        print('CHECK fringe shadow on', sum(k > .1 for k in val.values()), 'points', flush=True)
        ids = sorted(i for i, n in use.items() if n == 'glint'); mid = [sum((W[o][i].x for i in ids))/len(ids)]
        for side in (-1, 1):                                           # larger light point, in every expression
            S = [i for i in ids if (W[o][i].x > mid[0]) == (side > 0)]
            for kb in me.shape_keys.key_blocks if me.shape_keys else []:
                c0 = sum((kb.data[i].co for i in S), V())/len(S)
                for i in S: kb.data[i].co = c0+(kb.data[i].co-c0)*1.56
            c0 = sum((me.vertices[i].co for i in S), V())/len(S)
            for i in S: me.vertices[i].co = c0+(me.vertices[i].co-c0)*1.56
    for a in list(me.color_attributes): me.color_attributes.remove(a)
    at = me.color_attributes.new('Charm', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', col.ravel()); me.color_attributes.active_color = at; me.color_attributes.render_color_index = 0
# ---- one bare arm (user 2026-12-24: dark blue flashed out below the rolled sleeves when he runs; 'einfach eine Gliedmasse, die durchgehend ausschaut', no elbow to be seen) ----
# It was the dark under-sleeve of the first Nigel (end of the upper arm + lining).  Only dyed in skin colour it looked like the joint of a doll: a ball with a jagged seam, the stub of the forearm sticking out behind.
# Two round pieces round one ball still showed the ball.  Now it is ONE tube from the sleeve into the glove whose points follow both bones, softly blended round the point the arm really turns about (measured over all
# clips, 1.2 units above the bone's head; miss under .1, Walk .44, sword strokes more); thickness, middle and blend are searched over all 21 clips so that
# it comes through the cuff less than the old forearm did in every one (the cuff itself is approved and stays).  A material of its own: the skin of the face keeps its points
# in tools/game_figures.py.
import bmesh
SKIN = bpy.data.materials['skin'].copy(); SKIN.name = 'Arm skin'; TURN = {'.L': V((4.884, -.061, 16.324)), '.R': V((-4.564, -.954, 16.321))}; RAD = 1.04; RIM = {'.L': (.08, -.03), '.R': (-.07, .17)}      # RIM = middle of the cuff's opening beside that point
hero_ = bpy.data.objects['Traveller']; hm = hero_.data; vg = {g.index: g.name for g in hero_.vertex_groups}; own_ = [vg[max(v.groups, key=lambda q: q.weight).group] if v.groups else '' for v in hm.vertices]
skin_ = {i for f in hm.polygons if hm.materials[f.material_index].name == 'skin' for i in f.vertices}
for side, X in TURN.items():
    fb, ub = rig.data.bones['Forearm'+side], rig.data.bones['Upper arm'+side]; fx = (fb.tail_local-fb.head_local).normalized(); ux = (ub.head_local-ub.tail_local).normalized()
    a_ = V((0, -1, 0)); a_ = (a_-fx*a_.dot(fx)).normalized(); b_ = fx.cross(a_); ids = [i for i in skin_ if own_[i] == 'Forearm'+side]
    ring = [hm.vertices[i].co-X for i in ids if 1.6 < (hm.vertices[i].co-X).dot(fx) < 2.6]; ea, eb = [[q.dot(e) for q in ring] for e in (a_, b_)]      # the forearm where the glove begins
    mid, ra, rb = ((max(ea)+min(ea))/2, (max(eb)+min(eb))/2), (max(ea)-min(ea))/2+.015, (max(eb)-min(eb))/2+.015; NU = 28
    lerp = lambda a, b, k: a+(b-a)*k; HS = [-1.9+4.3*n/21 for n in range(22)]; share = []; verts = []; cx, cy = RIM[side]
    for h in HS:                                                        # h = way from the turning point, down to the glove; the cuff ends at .55
        t = st((h+.2)/2.); k = st((h-.4)/1.7); ax = (-ux).lerp(fx, st(h+.5)).normalized(); u = V((0, -1, 0)); u = (u-ax*u.dot(ax)).normalized(); w = ax.cross(u); c = X+(-ux if h < 0 else fx)*h
        for n in range(NU): verts.append(c+u*(lerp(cx, mid[0], k)+lerp(RAD, ra, k)*cos(tau*n/NU))+w*(lerp(cy, mid[1], k)+lerp(RAD, rb, k)*sin(tau*n/NU))); share.append(t)
    faces = [(j*NU+i, j*NU+(i+1) % NU, (j+1)*NU+(i+1) % NU, (j+1)*NU+i) for j in range(len(HS)-1) for i in range(NU)]
    o = bpy.data.objects['Sleeve lining'+side]; assert o.matrix_world.translation.length < 1e-5
    d = bpy.data.meshes.new('Bare arm'+side); d.from_pydata(verts, [], faces); d.materials.append(SKIN); d.uv_layers.new(name='UVMap')
    f = d.polygons[NU*10]; out_ = f.center-X
    if f.normal.dot(out_-fx*out_.dot(fx)) < 0: d.flip_normals()
    for f in d.polygons: f.use_smooth = True
    o.data = d; o.vertex_groups.clear(); gf, gu = o.vertex_groups.new(name='Forearm'+side), o.vertex_groups.new(name='Upper arm'+side)
    for i, t in enumerate(share):
        if t > 0: gf.add([i], t, 'REPLACE')
        if t < 1: gu.add([i], 1-t, 'REPLACE')
    for i in ids:                                                       # the old forearm above the glove: inside the new arm
        q = hm.vertices[i].co-X; h = q.dot(fx); c = X+a_*mid[0]*.6+b_*mid[1]*.6
        if h < 2.0:
            new_ = c+fx*max(h, 0.)+(q-fx*h-a_*mid[0]*.6-b_*mid[1]*.6)*(.55+.4*st((h-1.2)/.8)); delta = new_-hm.vertices[i].co; hm.vertices[i].co = new_
            for kb in hm.shape_keys.key_blocks: kb.data[i].co += delta
bm = bmesh.new(); bm.from_mesh(hm); gone = [v for v in bm.verts if v.link_faces and all(hm.materials[f.material_index].name == 'Shadowed linen' for f in v.link_faces)]; print('CHECK dark under-sleeve taken out:', len(gone), 'points', flush=True)
bmesh.ops.delete(bm, geom=gone, context='VERTS'); bm.to_mesh(hm); bm.free()
for o in (hero_, *(bpy.data.objects['Sleeve lining'+side] for side in TURN)):      # after the painting, so that the shadows on cuffs and shirt stay exactly as approved; the arm itself is one even colour
    if o != hero_: at = o.data.color_attributes.new('Charm', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', [1.]*4*len(o.data.vertices)); o.data.color_attributes.active_color = at; o.data.color_attributes.render_color_index = 0
    W[o] = [o.matrix_world@v.co for v in o.data.vertices]

for m in bpy.data.materials:                                           # the same picture in Blender
    if m.node_tree and bsdf(m) and any(m.name in [x.name for x in o.data.materials if x] for o in objs):
        nt = m.node_tree; s = bsdf(m).inputs['Base Color']; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Charm'; x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1
        if s.is_linked: nt.links.new(s.links[0].from_socket, x.inputs[6])
        else: x.inputs[6].default_value = s.default_value
        nt.links.new(a.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], s)
rig.animation_data.action = bpy.data.actions['Stand']; rig.animation_data.action_slot = rig.animation_data.action.slots[0]; sc.frame_set(1)
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = rig
for o in [rig, *objs]: o.hide_set(False); o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'Nigel.glb'), export_format='GLB', use_selection=True, export_animations=True, export_frame_range=False, export_force_sampling=True, export_anim_slide_to_zero=True, export_vertex_color='NONE')

# Blender 5.2's exporter wrote the colour list as plain white for this mesh (ACTIVE and NAME): put it into the file here, matched by material + place.
import json, struct
from mathutils.kdtree import KDTree
TREE = {}
for o in objs:
    d = {}
    for f in o.data.polygons:
        for i in f.vertices: d.setdefault(o.data.materials[f.material_index].name, set()).add(i)
    at = o.data.color_attributes['Charm'].data
    for n, ids in d.items():
        ids = sorted(ids); t = KDTree(len(ids))
        for k, i in enumerate(ids): t.insert(rig.matrix_world.inverted()@W[o][i] if o != trav or n != 'glint' else rig.matrix_world.inverted()@o.matrix_world@o.data.vertices[i].co, k)
        t.balance(); TREE.setdefault(n, []).append((t, [tuple(at[i].color)[:3] for i in ids]))
raw = (out/'Nigel.glb').read_bytes(); n_ = struct.unpack_from('<I', raw, 12)[0]; doc = json.loads(raw[20:20+n_]); data = bytearray(raw[28+n_:28+n_+struct.unpack_from('<I', raw, 20+n_)[0]]); far = 0.; seen = {}
for mesh in doc['meshes']:
    for p in mesh['primitives']:
        a = doc['accessors'][p['attributes']['POSITION']]; v = doc['bufferViews'][a['bufferView']]; pos = np.frombuffer(bytes(data[v.get('byteOffset', 0)+a.get('byteOffset', 0):][:a['count']*12]), '<f4').reshape(-1, 3); name_ = doc['materials'][p['material']]['name']; col = np.ones((len(pos), 3), '<f4')
        for i, (x, y, z) in enumerate(pos):
            q = V((x, -z, y)); best = min(((*t.find(q)[1:], c) for t, c in TREE[name_]), key=lambda h: h[1]); col[i] = best[2][best[0]]; far = max(far, best[1])
        data.extend(bytes(-len(data) % 4)); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(data), byteLength=col.nbytes, target=34962)); data.extend(col.tobytes())
        doc['accessors'].append(dict(bufferView=len(doc['bufferViews'])-1, componentType=5126, count=len(col), type='VEC3')); p['attributes']['COLOR_0'] = len(doc['accessors'])-1; seen[name_] = [round(float(c), 2) for c in col.min(0)]
data.extend(bytes(-len(data) % 4)); doc['buffers'] = [dict(byteLength=len(data))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' '*(-len(js) % 4)
(out/'Nigel.glb').write_bytes(struct.pack('<4sIII4s', b'glTF', 2, 28+len(js)+len(data), len(js), b'JSON')+js+struct.pack('<I4s', len(data), b'BIN\0')+data)
print('CHECK colours in the file: largest distance', round(far, 5), {k: seen[k] for k in ('iris', 'ivory', 'skin', 'honey')}, flush=True); assert far < .01 and seen['iris'][2] < .1
copyfile(src.parent/'SlashArc.glb', out/'SlashArc.glb')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Nigel.blend'), compress=True); print('DONE', out, flush=True)
