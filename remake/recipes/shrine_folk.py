"""FIGURES OF THE SWAMP SHRINE'S LAST ROOM (28): Fara at the stake (entity 66) and the praying bears (67 of Gumi, 69 of Massan).
flatpak run --filesystem=home --command=blender org.blender.Blender -b --factory-startup --python-exit-code 1 -P remake/recipes/shrine_folk.py [-- PART_OF_NAME]
Poses of the finished villagers (massan_contrast: child, woman), nothing new is modelled on the bears; the stake, the ropes and the block under her feet are ours after the sprite.
Clips: Fara 'Stand' (tied: breathes, turns the head, pulls at the ropes), bears 'Pray' (upright on the knees, then down to the floor and up again, as the two frames of the sprite)."""
import bpy, math, os, sys
from mathutils import Matrix, Vector as V
from mathutils.geometry import convex_hull_2d
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "lib"))
A = os.environ.get("LANDSTALKER_REMAKE_ASSETS", os.path.expanduser("~/.landstalker_remake/assets")); OUT = os.path.join(A, "shrine_folk"); os.makedirs(OUT, exist_ok=True); os.environ["R_OUT"] = OUT
import gameprop as G, homeprops as HP, joinery
only = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else ""; tau = math.tau; X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)); FPS = 60

def load(rel):
    G.start(); G.OUT = OUT; G.SMALL = True; HP._mats.clear(); joinery._m.clear(); bpy.context.scene.render.fps = FPS
    bpy.ops.import_scene.gltf(filepath=os.path.join(A, "game/near/massan_contrast", rel)); arm = next(o for o in bpy.data.objects if o.type == "ARMATURE"); body = next(o for o in bpy.data.objects if o.type == "MESH" and o.vertex_groups)
    for o in list(bpy.data.objects):
        if o.type == "MESH" and not o.vertex_groups: bpy.data.objects.remove(o)
    c = body.data.color_attributes; c.active_color_index = 0; c.render_color_index = 0      # the painted folds: without a name in the node Blender renders (and exports) black
    for m in body.data.materials:
        for n in m.node_tree.nodes:
            if n.type == "VERTEX_COLOR": n.layer_name = c[0].name
    arm.animation_data_clear(); [bpy.data.actions.remove(a) for a in list(bpy.data.actions)]; return arm, body
class Pose:
    """turns bones round axes of the world; parents first"""
    def __init__(s, arm): s.arm = arm; s.b = arm.pose.bones; [setattr(p, "rotation_mode", "QUATERNION") for p in s.b]
    def rest(s):
        for p in s.b: p.matrix_basis = Matrix.Identity(4)
        bpy.context.view_layer.update()
    def turn(s, bone, axis, deg, move=None):
        p = s.b[bone]; h = p.matrix.translation.copy(); p.matrix = Matrix.Translation(h + (move or V())) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-h) @ p.matrix; bpy.context.view_layer.update()
    def aim(s, bone, tip, to):
        """turns the bone so that the joint `tip` (a child bone) points to `to`"""
        p = s.b[bone]; h = p.matrix.translation.copy(); d = s.b[tip].matrix.translation - h; q = d.rotation_difference(V(to) - h); p.matrix = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ p.matrix; bpy.context.view_layer.update()
    def reach(s, up, fore, paw, to, pole):
        """two bone chain: shoulder, elbow, wrist to the place `to`, elbow towards `pole`"""
        a = s.b[up].matrix.translation.copy(); l1 = (s.b[fore].matrix.translation - a).length; l2 = (s.b[paw].matrix.translation - s.b[fore].matrix.translation).length; d = V(to) - a; L = min(d.length, (l1 + l2) * .995); d.normalize(); c = (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L); n = V(pole) - a; n = (n - d * n.dot(d)).normalized(); e = a + d * l1 * c + n * l1 * math.sqrt(max(0, 1 - c * c)); s.aim(up, fore, e); s.aim(fore, paw, a + d * L)
    def key(s, f):
        for p in s.b: p.keyframe_insert("rotation_quaternion", frame=f); p.keyframe_insert("location", frame=f)
def smooth(arm):
    for p in arm.pose.bones: p.rotation_mode = "QUATERNION"
def out(name, objs, arm, clip, frames):
    act = arm.animation_data.action; act.name = clip; act.use_fake_user = True; sc = bpy.context.scene; sc.frame_start, sc.frame_end = 0, frames; bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in objs]; p = os.path.join(OUT, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=p, use_selection=True, export_format="GLB", export_animations=True, export_frame_range=False, export_force_sampling=True, export_anim_slide_to_zero=True, export_image_format="JPEG", export_vertex_color="ACTIVE", export_all_vertex_colors=True)
    n = sum(len(o.data.polygons) for o in objs if o.type == "MESH"); print("PROP %s: %d faces, %.2f MB, clip %s %d frames" % (name, n, os.path.getsize(p) / 1e6, clip, frames))
def hull(body, z, r, extra):
    """outline of the posed body at the height z, with the stake, r outside"""
    e = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); W = body.matrix_world; P = [W @ v.co for v in me.vertices]; P = [(p.x, p.y) for p in P if abs(p.z - z) < .7] + extra; e.to_mesh_clear(); H = [V((*P[i], 0)) for i in convex_hull_2d(P)]; c = sum(H, V()) / len(H); H = [p + (p - c).normalized() * r for p in H]
    L = [0.0]; [L.append(L[-1] + (b - a).length) for a, b in zip(H, H[1:] + H[:1])]; o = []
    for k in range(30):                                  # evenly spaced
        t = L[-1] * k / 30; i = max(j for j in range(len(H)) if L[j] <= t); q = (t - L[i]) / max(1e-6, L[i + 1] - L[i]); o.append(H[i].lerp(H[(i + 1) % len(H)], q))
    return [(o[i - 1] + o[i] * 2 + o[(i + 1) % 30]) / 4 + V((0, 0, 0)) for i in range(30)]
def render(name, objs, arm, frames, views=((-25, 14), (60, 14)), size=52, mid=17):
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; w = sc.world = bpy.data.worlds.new("W"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.4, .42, .47, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .8
    bpy.ops.mesh.primitive_plane_add(size=900); fl = bpy.context.object; m = bpy.data.materials.new("Floor"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.12, .12, .13, 1); fl.data.materials.append(m)
    d = bpy.data.lights.new("Sun", "SUN"); d.energy = 3.2; d.angle = .12; d.color = (1, .9, .74); s = bpy.data.objects.new("Sun", d); sc.collection.objects.link(s); s.rotation_euler = V((.6, 1.0, -1.1)).to_track_quat("-Z", "Y").to_euler(); cd = bpy.data.cameras.new("Cam"); cd.type = "ORTHO"; cd.ortho_scale = size; cd.clip_end = 2000; cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 560, 620
    for f in frames:
        sc.frame_set(f)
        for a, e in views: q, t = math.radians(a), math.radians(e); cam.location = V((math.sin(q) * math.cos(t), -math.cos(q) * math.cos(t), math.sin(t))) * 300 + V((0, 0, mid)); cam.rotation_euler = (V((0, 0, mid)) - cam.location).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = os.path.join(OUT, "%s_%d_%d.png" % (name, f, a)); bpy.ops.render.render(write_still=True)

def fara():
    arm, body = load("massan_child/Massan_Kind.glb"); up = 3.4; arm.location.z += up; bpy.context.view_layer.update(); P = Pose(arm); N = 120; back = 4.4
    for f in range(0, N + 1, 6):
        t = tau * f / N; P.rest(); P.turn("Chest", X, -3 + 1.6 * math.sin(t)); P.turn("Chest", Z, 5 * math.sin(t) * (1 + .5 * math.sin(3 * t))); P.turn("Head", X, 9 + 4 * math.sin(2 * t + .6)); P.turn("Head", Z, 17 * math.sin(t + .5)); P.turn("Head", Y, 5 * math.sin(t))
        for sg, s in ((1, "L"), (-1, "R")):               # arms behind her, round the stake
            q = P.b["Upper." + s].matrix.translation; P.reach("Upper." + s, "Fore." + s, "Paw." + s, (sg * 2.3, q.y + 3.3, q.z - 4.2), (sg * 9, q.y + 1.5, q.z - 2.5)); P.turn("Thigh." + s, Y, sg * 7); P.turn("Foot." + s, X, 10)
        P.key(f)
    bpy.context.scene.frame_set(0); H = HP.Piece("Stake", 1); import shrinekit as S; w, d = S.logdark(H), S.logwood(H); y = back
    H.lathe((0, y, 0), [(2.9, 0), (2.7, 8), (2.5, 20), (2.4, 30), (2.0, 32.4), (.9, 34.4), (.02, 35)], w, 14, vs=[0, .25, .6, .9, .97, 1.05, 1.08], wob=lambda a, z: .05 * math.cos(5 * a) + .03 * math.sin(3 * a + z * .3))
    for i in range(4): H.box(-6.2 + 3.1 * i + .1, -3.1 + 3.1 * i - .1, -6.4, 2.6, 0, up - .1, .5, d, "y", 32, off=(i * .25, i * .3), end=S.logend(H))
    for i, (z, tilt) in enumerate(((4.7 + up, .5), (5.8 + up, -.6), (6.9 + up, .6), (7.9 + up, -.5), (2.6 + up, .3))):
        L = hull(body, z, .42, [(2.6 * math.cos(a), y + 2.6 * math.sin(a)) for a in [tau * k / 12 for k in range(12)]]); H.tube([p + V((0, 0, z + tilt * p.x / 7)) for p in L], .5, H.m("rope"), 8, closed=True, vlen=5)
    for z in (28.5, 30.0): H.tube([V((2.65 * math.cos(tau * k / 16), y + 2.65 * math.sin(tau * k / 16), z + .3 * math.sin(tau * k / 16))) for k in range(16)], .5, H.m("rope"), 6, closed=True)
    o = H.build(44); out("Fara_Stake", [arm, body, o], arm, "Stand", N); render("Fara", [arm, body, o], arm, (0, 60), size=46, mid=18)
def bear(name, rel):
    arm, body = load(rel); P = Pose(arm); N = 180
    def pose(k):                                          # k 0 = upright on the knees, hands before the breast; 1 = down on the floor
        P.rest(); P.turn("Hips", X, 6 + 30 * k, V((0, 2.2 + 2.0 * k, -3.7 - .4 * k))); P.turn("Chest", X, 2 + 42 * k); P.turn("Head", X, 14 + 12 * k)
        for sg, s in ((1, "L"), (-1, "R")):
            h = P.b["Thigh." + s].matrix.translation.copy(); P.aim("Thigh." + s, "Shin." + s, (h.x + sg * .8, h.y - 3.2, 1.5)); q = P.b["Shin." + s].matrix.translation.copy(); P.aim("Shin." + s, "Foot." + s, (q.x + sg * .2, q.y + 4.2, 1.3)); P.turn("Foot." + s, X, 62)
            c = P.b["Upper." + s].matrix.translation.copy(); a = V((sg * 1.5, c.y - 5.4, c.z - 2.6)); b = V((sg * 3.0, c.y - 6.6, 1.5)); P.reach("Upper." + s, "Fore." + s, "Paw." + s, a.lerp(b, k), (sg * 12, c.y - 1, c.z - 5))
            P.turn("Paw." + s, X, -70 * (1 - k) + 5 * k); P.turn("Paw." + s, Z, sg * 12 * (1 - k))
    ease = lambda t: t * t * (3 - 2 * t)
    for f in range(0, N + 1, 5): t = f / N; k = 0 if t < .18 else ease((t - .18) / .27) if t < .45 else 1 if t < .62 else 1 - ease((t - .62) / .30) if t < .92 else 0; pose(k); P.key(f)
    out(name, [arm, body], arm, "Pray", N); render(name, [arm, body], arm, (0, 95), size=44, mid=12)
for n, f in (("Fara", fara), ("Gumi_Praying", lambda: bear("Gumi_Praying", "massan_woman/Gumi.glb")), ("Massan_Praying", lambda: bear("Massan_Praying", "massan_woman/ochre/Massan.glb"))):
    if only in n: f()
