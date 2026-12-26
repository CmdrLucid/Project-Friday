"""Codex's figures of 2026-12-26 (user: 'sollen die bisherigen ersetzen, sind aber noch nicht animiert') get the clips of our own ones.  Blender 5.2, factory startup;  -- [NAME ...]
Codex kept the bones of the old models (skeleton, lizard, golem, spectre exactly; ninja and unicorn with their legs wider), so every clip is taken over frame by frame:
turn of each bone against its rest pose from monsters/moves/<Name>.blend, joints from the new body, the legs solved anew so that the soles stay where the old clip has them.
Out: game/near/monsters/<Name>.glb, monsters/codex/<Name>.blend.  Variants (WHITE golem ..) = the same body with the colours of its palette picture changed.
The models of Codex themselves: ~/.landstalker_remake/assets/monsters/<folder>/ (study.py builds each)."""
import sys, os
from pathlib import Path
from math import sqrt
sys.path[:0] = [str(Path(__file__).resolve().parents[1]/'lib')]
import bpy
from mathutils import Matrix as M, Vector as V
HOME = Path.home()/'.landstalker_remake/assets'; base = Path(os.environ.get('LANDSTALKER_REMAKE_ASSETS', HOME)); T = M.Translation
# name -> (folder of Codex, name of his file, clips from, {} or the ramp of colours (dark, middle, light) from -> to)
JADE = ('061318', '087453', '15946e')
FIGURES = {'Skeleton_White': ('skeleton01', 'Skeleton_White', None), 'Lizard_Green': ('lizard02', 'Lizard_Green', None), 'Ninja_Black': ('ninja01', 'Ninja_Black', None), 'Golem_Green': ('taurus02', 'Golem_Green', None),
           'Golem_White': ('taurus02', 'Golem_Green', (JADE, ('3c3634', 'b0a4a0', 'd8cec8'))), 'Golem_Gold': ('taurus02', 'Golem_Green', (JADE, ('3e2608', 'c08a26', 'ecbc58'))),
           'Unicorn_Blue': ('review05/game', 'Unicorn_Blue', None), 'Spectre_Gray': ('spectre01', 'Spectre_Gray', None)}
FIGURES.update({n: ('colours', n, None) for n in ('Skeleton_Violet', 'Skeleton_Green', 'Lizard_Red', 'Lizard_Blue', 'Ninja_Red', 'Ninja_Violet', 'Unicorn_Red', 'Unicorn_Green', 'Spectre_Orange', 'Spectre_Purple')})      # codex_colours.py


def moves_of(name):
    for b in (base, HOME):
        f = b/('monsters/moves/%s.blend' % name)
        if f.exists(): return f
    raise SystemExit('no clips for '+name)


def recolour(ob, ramp):
    import colorsys
    import numpy as np
    rgb = lambda h: np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)])
    lum = lambda c: c@np.array((.3, .59, .11))
    a, b = [np.array([rgb(h) for h in q]) for q in ramp]; la = lum(a)
    for mat in ob.data.materials:
        for n in mat.node_tree.nodes:
            if n.type != 'TEX_IMAGE' or n.image.get('done'): continue
            im = n.image; p = np.array(im.pixels[:]).reshape(-1, 4)
            for c in np.unique(p[:, :3].round(4), axis=0):
                h, s, v = colorsys.rgb_to_hsv(*c)
                if s > .25 and not .33 < h < .60: continue                     # the red of eyes, mouth and core stays
                i = np.interp(lum(c), la, (0, 1, 2)); hi = max(0, lum(c)-la[2])
                q = (1-(i % 1))*b[int(i)]+(i % 1)*b[min(2, int(i)+1)] if i < 2 else np.minimum(1, b[2]+hi)
                if i <= 0: q = b[0]*min(1, lum(c)/max(1e-4, la[0]))
                p[(p[:, :3].round(4) == c).all(1), :3] = q
            im.pixels[:] = p.ravel().tolist(); im.update(); im.pack(); im['done'] = 1


def belly(w):
    """grip, direction of the handle, belly of the blade (its middle against the line from guard to tip), as it stands now"""
    import numpy as np
    e = w.evaluated_get(bpy.context.evaluated_depsgraph_get()); p = np.array([v.co for v in e.data.vertices]); c = p.mean(0); u = np.linalg.svd(p-c)[2][0]; t = (p-c)@u
    if u[2] < 0: u, t = -u, -t                                                  # standing: the tip is up
    t = (t-t.min())/(t.max()-t.min()); mid = lambda a, b: p[(t >= a) & (t <= b)].mean(0); a, m, z = mid(.33, .40), mid(.62, .70), mid(.95, 1); d = (z-a)/np.linalg.norm(z-a); s = (m-a)-d*((m-a)@d)
    return V(mid(.05, .20)), V(mid(.20, .24)-mid(.0, .04)).normalized(), V(s)


def turn_sabre(rig, w):
    """Codex held the unicorn's sabre the wrong way round: belly and knuckle guard to the back (user 2026-12-26: 'das Gebogene muss ja Richtung Boden zeigen').  Turned round its handle until the belly looks forward / down in Stand"""
    from math import atan2, degrees
    g, d, b = belly(w); want = V((0, -1, 0)); want -= d*want.dot(d); b -= d*b.dot(d); ang = atan2(d.dot(b.cross(want)), b.dot(want))
    pb = rig.pose.bones['Weapon']; D = pb.matrix@rig.data.bones['Weapon'].matrix_local.inverted(); I = D.inverted(); g0 = I@g; d0 = (I.to_3x3()@d).normalized(); R = T(g0)@M.Rotation(ang, 4, d0)@T(-g0)
    w.data.transform(R); w.data.update(); bpy.context.view_layer.update(); print('SABRE turned %.0f, belly now' % degrees(ang), [round(q, 2) for q in belly(w)[2]], flush=True)


def build(name):
    folder, file, ramp = FIGURES[name]
    f = base/('monsters/%s/%s.blend' % (folder, file)); bpy.ops.wm.open_mainfile(filepath=str(f if f.exists() else HOME/('monsters/%s/%s.blend' % (folder, file))))
    sc = bpy.context.scene; rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); parts = [o for o in bpy.data.objects if o.type == 'MESH' and o.find_armature() == rig]
    for o in list(bpy.data.objects):
        if o != rig and o not in parts: bpy.data.objects.remove(o)
    for pb in rig.pose.bones: pb.matrix_basis = M.Identity(4)
    have = set(bpy.data.objects)
    with bpy.data.libraries.load(str(moves_of(name))) as (src, dst): dst.objects = [o for o in src.objects if o.endswith('Rig')]; dst.actions = list(src.actions)
    old = next(o for o in bpy.data.objects if o not in have and o.type == 'ARMATURE'); sc.collection.objects.link(old); acts = {a.name.split('.')[0]: a for a in bpy.data.actions}
    for k, v in old.items(): rig[k] = v
    bones = [b.name for b in rig.data.bones]; up = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}; order = sorted(bones, key=lambda n: len(rig.data.bones[n].parent_recursive))
    R0 = {n: old.data.bones[n].matrix_local.copy() for n in bones}; R1 = {n: rig.data.bones[n].matrix_local.copy() for n in bones}
    shifted = max((R0[n].translation-R1[n].translation).length for n in bones if not n.startswith('Lid')) > 1e-3; low = 0.
    SOLE = {s: [v.co.copy() for o in parts for v in o.data.vertices if any(o.vertex_groups[g.group].name == 'Foot'+s and g.weight > .9 for g in v.groups)] or [V((0, 0, 9))] for s in ('.L', '.R')}
    def frame():
        D = {n: old.pose.bones[n].matrix@R0[n].inverted() for n in bones}
        if not shifted: return D
        N = {}
        for n in order:
            p = up[n]; h0, h1 = R0[n].translation, R1[n].translation
            rel = (D[p].inverted() if p else M.Identity(4))@D[n]; q = rel.to_3x3().to_4x4(); t = rel@h0-h0
            N[n] = (N[p] if p else M.Identity(4))@T(h1+t)@q@T(-h1)
        for s in ('.L', '.R'):                                                  # hip, knee, sole: the sole as in the old clip, seen from its own place
            a, b, c = 'Thigh'+s, 'Shin'+s, 'Foot'+s; A0, B0, C0 = [R1[k].translation for k in (a, b, c)]
            A = N[a]@A0; C = C0+(D[c]@R0[c].translation-R0[c].translation); knee = N[a]@B0
            l1, l2 = (B0-A0).length, (C0-B0).length; d = C-A; L = min(d.length, l1+l2-.01)
            if d.length > L: C = A+d.normalized()*L; d = C-A
            u = d.normalized(); x = (l1*l1-l2*l2+L*L)/(2*L); pole = knee-A; pole -= u*pole.dot(u); B = A+u*x+pole.normalized()*sqrt(max(0, l1*l1-x*x))
            f = D[c].to_3x3()
            for k, p0, q0, p1, q1 in ((a, A0, B0, A, B), (b, B0, C0, B, C)):
                turn = N[k].to_3x3(); turn = (turn@(q0-p0)).rotation_difference(q1-p1).to_matrix()@turn; N[k] = T(p1)@turn.to_4x4()@T(-p0)
            N[c] = T(C)@f.to_4x4()@T(-C0)
            deep = min((N[c]@v).z for v in SOLE[s]); N[c] = T(V((0, 0, max(0, -deep))))@N[c]      # a longer hoof than the old one
        return N
    old.animation_data_create(); rig.animation_data_create(); new = []
    for clip, act in sorted(acts.items()):
        old.animation_data.action = act; old.animation_data.action_slot = next(s for s in act.slots if s.target_id_type == 'OBJECT'); f0, f1 = (int(round(v)) for v in act.frame_range); keys = []
        for f in range(f0, f1+1):
            sc.frame_set(f); bpy.context.view_layer.update(); keys.append((f, frame()))
        to = bpy.data.actions.new('new '+clip); to.use_fake_user = True; rig.animation_data.action = to
        for f, m in keys:
            for pb in rig.pose.bones:
                rest = R1[pb.name]; rel = m[pb.name] if not pb.parent else m[pb.parent.name].inverted()@m[pb.name]; q = rest.inverted()@rel@rest
                loc, rot, size = q.decompose(); pb.rotation_mode = 'QUATERNION'
                if f > f0: rot.make_compatible(pb.rotation_quaternion)
                pb.location, pb.rotation_quaternion, pb.scale = loc, rot, size
                for w in ('location', 'rotation_quaternion', 'scale'): pb.keyframe_insert(w, frame=f)
        new.append((clip, to))
    bpy.data.objects.remove(old)
    for a in acts.values(): bpy.data.actions.remove(a)
    for clip, a in new: a.name = clip
    if name.startswith('Unicorn'):
        rig.animation_data.action = dict(new)['Stand']; sc.frame_set(1); bpy.context.view_layer.update(); turn_sabre(rig, next(o for o in parts if o.name.startswith('Weapon')))
    if ramp:
        for o in parts: recolour(o, ramp)
    out = []
    for clip, a in new:                                                         # soles against the ground in every clip
        rig.animation_data.action = a; lo = 9.
        for f in range(int(a.frame_range[0]), int(a.frame_range[1])+1, 3):
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); lo = min(lo, min((o.evaluated_get(dg).matrix_world@v.co).z for o in parts for v in o.evaluated_get(dg).data.vertices))
        out.append('%s %.2f' % (clip, lo))
    print('FIGURE', name, 'legs solved' if shifted else 'same bones', 'lowest point:', ', '.join(out), {k: round(v, 2) for k, v in rig.items() if isinstance(v, float)}, flush=True)
    rig.animation_data.action = dict(new).get('Stand', new[0][1]); sc.frame_set(1); sc.render.fps = 60
    for o in bpy.data.objects: o.select_set(o == rig or o in parts)
    bpy.context.view_layer.objects.active = rig; glb = base/('game/near/monsters/%s.glb' % name); blend = base/('monsters/codex/%s.blend' % name); glb.parent.mkdir(parents=True, exist_ok=True); blend.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(glb), export_format='GLB', use_selection=True, export_animations=True, export_frame_range=False, export_force_sampling=True, export_anim_slide_to_zero=True, export_vertex_color='NONE', export_image_format='AUTO', export_extras=True)
    import palette_uv; palette_uv.fix(glb); print(glb, glb.stat().st_size, 'bytes', flush=True); bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=True)


if __name__ == '__main__':
    pick = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for n in pick or FIGURES: build(n)
