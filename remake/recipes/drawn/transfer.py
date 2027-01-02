"""transfer.py - a second outfit takes over skeleton and ALL clips of the present figure 1:1 (user 2027-01-01 for Kayla and Zak: 'das Moveset 1:1 uebernehmen').
The new clothes were built on the standing model; every point gets the weights of the nearest skin of the present figure (only from the bones its group may use) and is led back into the rest pose by the inverse of its own
skinning, so it stands in the clip exactly where it was built.  Head, hands, weapon .. are the live pieces of the present file, with their weights and face keys."""
from kit import *
import bmesh
from mathutils.kdtree import KDTree


def live(path, keep, pose=None, clip='Stand', frame=0, nose=None):
    """the present figure with its clips, pieces that fail keep(part) cut out -> rig, objects, {bone: matrix rest -> built pose}, source points for the weights"""
    bpy.context.scene.render.fps = 60; old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(path)); new = [o for o in bpy.data.objects if o not in old]; rig = next(o for o in new if o.type == 'ARMATURE'); acts = list(bpy.data.actions)
    rig.animation_data_create(); rig.animation_data.action = next(a for a in acts if a.name.startswith(clip)); bpy.context.scene.frame_set(frame); W = rig.matrix_world.copy(); rest = {b.name: W@b.bone.matrix_local for b in rig.pose.bones}
    keep_ = {b.name: (b.location.copy(), b.rotation_quaternion.copy(), b.scale.copy()) for b in rig.pose.bones}; act = rig.animation_data.action; rig.animation_data.action = None
    for b in rig.pose.bones: b.location, b.rotation_quaternion, b.scale = keep_[b.name]
    bpy.context.view_layer.update(); stand = {b.name: (W@b.matrix)@rest[b.name].inverted() for b in rig.pose.bones}
    if pose:
        def turn(bone, r): b = rig.pose.bones[bone]; m = W@b.matrix; o = m.translation.copy(); b.matrix = W.inverted()@(M.Translation(o)@M(r).to_4x4()@M.Translation(-o)@m); bpy.context.view_layer.update()
        turn.at = lambda bone: (W@rig.pose.bones[bone].matrix).translation.copy(); pose(rig, turn)
    move_ = {b.name: (W@b.matrix)@rest[b.name].inverted() for b in rig.pose.bones}; dg = bpy.context.evaluated_depsgraph_get(); obs, src = [], []; meshes = [o for o in new if o.type == 'MESH' and not o.name.startswith('Icosphere')]
    for o in meshes:
        ev = o.evaluated_get(dg).to_mesh(); g = {x.index: x.name for x in o.vertex_groups}; me = o.data; n = len(me.vertices); par = list(range(n)); seen = {}; co = [o.matrix_world@v.co for v in ev.vertices]
        def find(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        for i, v in enumerate(me.vertices): par[find(i)] = find(seen.setdefault(tuple(round(x, 4) for x in v.co), i))
        for e in me.edges: par[find(e.vertices[0])] = find(e.vertices[1])
        pix = {}
        for m in me.materials:
            for q in m.node_tree.nodes if m and m.node_tree else []:
                if q.type == 'TEX_IMAGE' and m.name not in pix: a = np.empty(q.image.size[0]*q.image.size[1]*4, 'f'); q.image.pixels.foreach_get(a); pix[m.name] = a.reshape(q.image.size[1], q.image.size[0], 4)
        uv = me.uv_layers[0].data; C = {}
        for p in me.polygons:
            c = C.setdefault(find(p.vertices[0]), dict(f=[], v=set(), col=[], mat=me.materials[p.material_index].name)); c['f'].append(p.index); c['v'].update(p.vertices); a = pix.get(c['mat'])
            if a is not None and len(c['col']) < 80: u = uv[p.loop_start].uv; c['col'].append(a[min(a.shape[0]-1, int(u.y % 1*a.shape[0])), min(a.shape[1]-1, int(u.x % 1*a.shape[1])), :3])
        drop = []
        for c in C.values():
            P = [co[i] for i in c['v']]; b = {}
            for i in c['v']: w = max(me.vertices[i].groups, key=lambda q: q.weight); b[g[w.group]] = b.get(g[w.group], 0)+1
            part = dict(ob=o.name.split('.')[0], n=len(c['f']), bones=b, bone=max(b, key=b.get), lo=V([min(p[a] for p in P) for a in range(3)]), hi=V([max(p[a] for p in P) for a in range(3)]), col=np.mean(c['col'], 0)*255 if c['col'] else np.zeros(3), mat=c['mat'])
            src += [(co[i], {g[q.group]: q.weight for q in me.vertices[i].groups if q.weight > .001}) for i in c['v']]
            if nose and nose(part): ids = sorted(c['v']); at_ = {i: k for k, i in enumerate(ids)}; APART.append(([me.vertices[i].co.copy() for i in ids], [[at_[i] for i in me.polygons[f].vertices] for f in c['f']])); drop += c['f']; continue
            if not keep(part): drop += c['f']
        o.to_mesh_clear(); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in drop], context='FACES'); bm.to_mesh(me); bm.free(); ramps(me)
        if len(me.polygons): obs.append(o)
    for o in new:
        if o.type == 'MESH' and o not in obs: bpy.data.objects.remove(o)
    return rig, obs, move_, src, acts


def dress(name, man, path, keep, pose, allow, nose=None, skip=(), tweak=None, file=None, soft=6):
    """allow = {group prefix: bones it may hang on}; skip = groups of the new model that the live figure brings itself; tweak(group, p, w) may change weights"""
    for o in list(taken): bpy.data.objects.remove(o)
    taken.clear(); names = {g.index: g.name for g in man.vertex_groups}; kind = [names[v.groups[0].group] for v in man.data.vertices]
    rig, obs, mv, src, acts = live(path, keep, pose, nose=nose)
    if nose and APART: melt_nose([o for o in obs], rest=True)
    trees = {}; W = []
    for v, g in zip(man.data.vertices, kind):
        if g.startswith(skip) if skip else False: W.append({'Hips': 1}); continue
        k = max((q for q in allow if g.startswith(q)), key=len); bones = allow[k]
        if k not in trees:
            own = [(p, w) for p, w in src if sum(x for b, x in w.items() if b in bones) > .5]; t = KDTree(len(own)); [t.insert(p, i) for i, (p, _) in enumerate(own)]; t.balance(); trees[k] = (t, own)
        t, own = trees[k]; w = {}
        for p, i, d in t.find_n(v.co, soft):
            for b, x in own[i][1].items():
                if b in bones: w[b] = w.get(b, 0)+x/(d+.15)**2
        s = sum(w.values()); w = {b: x/s for b, x in w.items()}
        if tweak: w = tweak(g, v.co, w) or w
        W.append(w)
    near = [[] for _ in kind]; weld = {}                     # calm the weights along the cloth; points that lie on each other get the same
    for e in man.data.edges: a, b = e.vertices; near[a].append(b); near[b].append(a)
    for i, v in enumerate(man.data.vertices): weld.setdefault(tuple(round(x, 3) for x in v.co), []).append(i)
    for _ in range(4):
        new = []
        for i, w in enumerate(W):
            o = {b: 2*x for b, x in w.items()}; n = near[i]
            for j in n:
                for b, x in W[j].items(): o[b] = o.get(b, 0)+x
            s = sum(o.values()); new.append({b: x/s for b, x in o.items()})
        W = new
    for ids in weld.values():
        if len(ids) > 1 and len({kind[i] for i in ids}) == 1:
            o = {}
            for i in ids:
                for b, x in W[i].items(): o[b] = o.get(b, 0)+x/len(ids)
            for i in ids: W[i] = o
    gone = [v.index for v, g in zip(man.data.vertices, kind) if skip and g.startswith(skip)]; man.vertex_groups.clear(); vg = {}; inv = rig.matrix_world.inverted(); worst = 0
    for v, w in zip(man.data.vertices, W):
        w = dict(sorted(w.items(), key=lambda q: -q[1])[:4]); s = sum(w.values()); m = M([[0]*4 for _ in range(4)])
        for b, x in w.items(): m = m+mv[b]*(x/s)
        q = m.inverted()@v.co; worst = max(worst, (q-v.co).length); v.co = inv@q
        for b, x in w.items(): vg.setdefault(b, man.vertex_groups.new(name=b) if b not in vg else vg[b]).add([v.index], x/s, 'REPLACE')
    bm = bmesh.new(); bm.from_mesh(man.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in gone], context='VERTS'); bm.to_mesh(man.data); bm.free(); man.data.update()
    man.parent = rig; man.matrix_parent_inverse = M.Identity(4); man.modifiers.new('Pose', 'ARMATURE').object = rig; print(name, 'led back into the rest pose by up to %.2f' % worst, flush=True)
    rig.animation_data.action = next(a for a in acts if a.name.startswith('Stand')); bpy.context.scene.frame_set(0)
    for o in obs: n = o.name.split('.')[0]; (bpy.data.objects[n] if n in bpy.data.objects and bpy.data.objects[n] is not o else o).name = n+' old'; o.name = n          # the game looks for the mesh called Face
    for o in bpy.data.objects: o.select_set(o in [rig, man]+obs)
    bpy.context.view_layer.objects.active = rig; GAME.mkdir(parents=True, exist_ok=True); file = GAME/(name+'.glb')
    for a in acts: a.name = a.name.split('_'+rig.name)[0]
    bpy.ops.export_scene.gltf(filepath=str(file), export_format='GLB', use_selection=True, export_animations=True, export_animation_mode='ACTIONS', export_frame_range=False, export_force_sampling=True, export_anim_slide_to_zero=True, export_vertex_color='NONE', export_image_format='AUTO', export_extras=True)
    import palette_uv; palette_uv.fix(file); print(file, file.stat().st_size, 'bytes', flush=True); return file
