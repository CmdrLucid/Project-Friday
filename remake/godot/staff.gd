extends Node
# Nigel's wooden magic staff (recipes/magic_staff.py), put into any Nigel at run time, his own model file is not touched.
# Day by day it is a small wooden snail on his belt, on the right, where the sword is not (user 2027-01-02: it rolls itself up, as its wood does already; when he needs it it grows in his hand) and swings a little there.
# Only when he has FOUND it: journey.bag.magic_staff (`found`).  place.gd hangs it on him, wardrobe.gd on the figures of the menu and of the file select.
#   var st = preload("res://staff.gd").new(); hero.add_child(st); st.hang(hero)      -> the snail, nothing else
#   st.give(hero)        -> his AnimationPlayer knows also StaffGrow (64 pictures: 19 his hand is on the snail, 57 the staff stands on the ground), StaffShoulder (40, onto his shoulder), StaffStand, StaffWalk, StaffRun = how he RESTS and goes while it is out (user: as on the cover), StaffRaise (64 up, 104 he changes; straight after StaffGrow: from picture 40 on), StaffAway (94, off the shoulder, back on the belt).
#                           Whoever plays one of them has the staff in his hand, with every other clip it hangs on the belt: nothing else is to be done.
#   st.shine(front, strong, colour)      light in the gaps of the wood: front 0 = foot .. 1 = rolled up tip, so far it has come
const ITEM := "magic_staff"
const LIGHT := """
shader_type spatial;
render_mode unshaded, fog_disabled, blend_add, depth_draw_never, shadows_disabled;
uniform vec4 tint : source_color = vec4(1.0);
uniform float front = 0.0;
uniform float strong = 0.0;
void fragment() {                       // UV.x = how far along the limb, UV.y = how deep in a gap
	float come = 1.0 - smoothstep(front - 0.05, front + 0.012, UV.x);
	float off = (UV.x - front) / 0.022;
	float crest = exp(-off * off);             // no pow of something negative: that is no number and burns white
	float tip = smoothstep(0.965, 1.0, UV.x) * smoothstep(0.95, 1.0, front);
	float roll = smoothstep(0.55, 0.78, UV.x);
	float beat = 0.85 + 0.15 * sin(TIME * 9.0 - UV.x * 40.0);
	float k = (pow(clamp(UV.y, 0.0, 1.0), 1.4) * come * mix(0.30, 1.5, roll) * beat + crest * 0.75 + tip * 1.1 + come * roll * 0.10) * strong;
	ALBEDO = mix(tint.rgb, vec3(1.0), clamp(k - 0.75, 0.0, 0.8)) * k * 1.7;
}
"""
var skel: Skeleton3D
var ap: AnimationPlayer
var model: Node3D                            # the wood, rolled up as far as `grown` says
var wood: Skeleton3D                        # its joints
var roll: Animation                         # clip Roll: second 0 = snail, 1 = staff.  Its player is thrown away: whoever looks for the player or the bones of Nigel must find his own
var joint: PackedInt32Array = []            # track of Roll -> joint
var ring: Node3D                            # thong and ring round the belt
var pivot_at: Vector3                       # where the cord hangs in it (bind pose)
var out: Vector3                            # away from him there
var cord: Node3D
var hook: Transform3D                       # the snail seen from the pivot
var eye: Vector3                            # its middle in the room of the wood
var still: Transform3D                      # bone Hips in rest, turned round
var rest_way: Vector3                       # from the ring to its middle when he stands still
var room := 0.0                            # so far it is from his thigh then
var size := 1.0                            # his root node is larger than one
var extra := {}                            # clip -> {grown, hand, fist}: a number for every picture (nigel_staff.py)
var grown := -1.0
var bob := Vector3.ZERO                      # where the snail is (world) and was: it swings
var bob_was := Vector3.ZERO
var tilt := Basis.IDENTITY
var left := 0.0
var light := ShaderMaterial.new()
const GRIP := 1.0                           # the fist of the sword; that the fingers lie round the thicker wood is in the clips (bone Curl.R)

static func found(journey: Dictionary) -> bool: return int(journey.get("bag", {}).get(ITEM, 0)) > 0

static func of(hero: Node) -> Node:            # the one he already has
	for c in hero.get_children(): if c.has_meta("magic_staff"): return c
	return null

static func wear(hero: Node3D, has: bool) -> void:      # hangs it on him or takes it off; may be called again and again
	var now := of(hero)
	if has and now == null:
		now = new()
		hero.add_child(now)
		if not now.hang(hero): push_warning("magic staff: model missing")
	elif not has and now: now.drop()

func drop() -> void:
	for n in [model, cord, ring]: if n: n.free()
	if skel and skel.skeleton_updated.is_connected(_place): skel.skeleton_updated.disconnect(_place)
	free()

func hang(hero: Node3D) -> bool:
	set_meta("magic_staff", true)
	skel = hero.find_children("*", "Skeleton3D", true, false).front()
	ap = hero.find_children("*", "AnimationPlayer", true, false).front()
	var base: String = preload("res://where.gd").assets()
	var st := GLTFState.new()
	model = _load(base.path_join("Heart of Diamond/Magic_Staff_Roll.glb"), st)
	var loop := _load(base.path_join("Heart of Diamond/Staff_Loop.glb"))
	if model == null or loop == null or skel == null or skel.find_bone("Hips") < 0: return false
	var e: Array = st.json.scenes[0].extras.eye
	eye = Vector3(e[0], e[1], e[2])
	size = (skel.get_parent() as Node3D).scale.x if skel.get_parent() is Node3D else 1.0
	still = skel.get_bone_global_rest(skel.find_bone("Hips")).affine_inverse()
	ring = _part(loop, "Ring")
	pivot_at = (loop.find_child("Pivot", true, false) as Node3D).position
	out = (loop.find_child("Out", true, false) as Node3D).position
	cord = _part(loop, "Cord")
	hook = (loop.find_child("Hook", true, false) as Node3D).transform
	rest_way = hook.origin
	room = _leg(pivot_at + rest_way, skel.get_bone_global_rest(skel.find_bone("Thigh.R")).origin, skel.get_bone_global_rest(skel.find_bone("Shin.R")).origin).length() * 0.90      # his trousers give way a little
	loop.free()
	var player: AnimationPlayer = model.find_children("*", "AnimationPlayer", true, false).front()
	roll = player.get_animation("Roll")
	player.free()
	wood = model.find_children("*", "Skeleton3D", true, false).front()
	wood.set_meta("rides", true)             # flat.gd: he is stretched, it goes with him
	for i in roll.get_track_count(): joint.append(wood.find_bone(roll.track_get_path(i).get_concatenated_subnames()))
	skel.add_child(model)
	light.shader = Shader.new()
	light.shader.code = LIGHT
	for m: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		m.material_overlay = light
		m.mesh.surface_get_material(0).vertex_color_use_as_albedo = true      # its colours lie on the points
	_grow(0.0)
	skel.skeleton_updated.connect(_place)        # always in step with his bones, whoever moves them
	_place()
	return true

func _part(loop: Node, name_: String) -> Node3D:
	var n: Node3D = loop.find_child(name_, true, false)
	n.get_parent().remove_child(n)
	n.owner = null
	skel.add_child(n)
	return n

func _grow(to: float) -> void:
	if is_equal_approx(to, grown): return
	grown = to
	for i in joint.size():
		match roll.track_get_type(i):
			Animation.TYPE_POSITION_3D: wood.set_bone_pose_position(joint[i], roll.position_track_interpolate(i, to))
			Animation.TYPE_ROTATION_3D: wood.set_bone_pose_rotation(joint[i], roll.rotation_track_interpolate(i, to))
			Animation.TYPE_SCALE_3D: wood.set_bone_pose_scale(joint[i], roll.scale_track_interpolate(i, to))

func _now() -> Array:                        # [grown, how much it is in his hand]
	var c := String(ap.current_animation) if ap else ""
	if c == "" and ap: c = String(ap.assigned_animation)
	if not c.begins_with("Staff"): return [0.0, 0.0]
	if not extra.has(c): return [1.0, 1.0]
	var f := ap.current_animation_position * 60.0 if ap.current_animation != "" else 1e6
	return [_at(extra[c].grown, f), _at(extra[c].hand, f)]

static func _at(list: Array, f: float) -> float:
	var i := clampi(int(f), 0, list.size() - 1)
	return lerpf(list[i], list[mini(i + 1, list.size() - 1)], clampf(f - i, 0.0, 1.0))

func _place() -> void:
	if model == null or not skel.is_inside_tree(): return
	var hips := skel.get_bone_global_pose(skel.find_bone("Hips")) * still
	ring.transform = hips
	var hung := hips * Transform3D(tilt, pivot_at)
	cord.transform = hung
	var now := _now()
	_grow(now[0])
	var t := hung * hook * Transform3D(Basis.IDENTITY, -eye)
	var hand := skel.find_bone("Staff")
	if now[1] > 0.0 and hand >= 0:
		var h := skel.get_bone_global_pose(hand) * Transform3D(Basis.from_scale(Vector3.ONE / size), Vector3.ZERO)
		t = h if now[1] >= 1.0 else Transform3D(Basis(t.basis.get_rotation_quaternion().slerp(h.basis.get_rotation_quaternion(), now[1])).scaled(Vector3.ONE * lerpf(t.basis.get_scale().x, 1.0 / size, now[1])), Vector3.ZERO)
		if now[1] < 1.0: t.origin = (hung * hook * Transform3D(Basis.IDENTITY, -eye) * eye).lerp(h * eye, now[1]) - t.basis * eye
	model.transform = t

# ---- it hangs in a ring: gravity and his movements swing it, behind it is his coat, and the thigh pushes it forwards when he runs.  Counted in his own measure, so the size of the room plays no part
static func _leg(p: Vector3, a: Vector3, b: Vector3) -> Vector3:      # from the nearest point of the thigh to p
	var w := b - a
	return p - a - w * clampf((p - a).dot(w) / w.length_squared(), 0.0, 1.0)

func _process(dt: float) -> void:
	if model == null or not skel.is_inside_tree(): return
	var b := skel.get_bone_global_pose(skel.find_bone("Hips")) * still
	var g := skel.global_transform
	var k := g.basis.get_scale().y
	if k <= 0.0: return
	var long := rest_way.length()
	var at := g * (b * pivot_at)
	var r := (g.basis * b.basis).orthonormalized()
	var hip := b.affine_inverse() * skel.get_bone_global_pose(skel.find_bone("Thigh.R")).origin - pivot_at      # seen from the ring, in the room of his hips
	var knee := b.affine_inverse() * skel.get_bone_global_pose(skel.find_bone("Shin.R")).origin - pivot_at
	var lie := atan2(rest_way.dot(out), -rest_way.y)      # so steep it lies on his coat or, when the leg comes up, on the thigh
	var best := lie
	var most := -INF
	for i in 30:
		var a := lie + i * 0.06
		var far := _leg((out * sin(a) + Vector3.DOWN * cos(a)) * long, hip, knee).length()
		if far > most:
			most = far
			best = a
		if far >= room: break
	lie = best
	left = minf(left + dt, 0.1)
	if bob == Vector3.ZERO or bob.distance_to(at) > 6.0 * k:      # new, or he was put somewhere else
		bob = at + r * rest_way * k
		bob_was = bob
	while left >= 1.0 / 60.0:
		left -= 1.0 / 60.0
		var v := (bob - bob_was) * 0.90
		bob_was = bob
		bob += v + Vector3.DOWN * 0.030 * k
		var o: Vector3 = (r.inverse() * ((bob - at) / k)).normalized() * long      # seen from his hips: +x his left, +y up, +z forwards
		var side := out.cross(Vector3.UP)
		var aside := clampf(o.dot(side), -0.40 * long, 0.40 * long)
		var up := clampf(atan2(o.dot(out), -o.y), lie, lie + 0.7)
		o = (out * sin(up) + Vector3.DOWN * cos(up)) * sqrt(long * long - aside * aside) + side * aside
		bob = at + r * o * k
	var way: Vector3 = (r.inverse() * (bob - at)).normalized()
	tilt = Basis(Quaternion(rest_way.normalized(), way)) if way.is_finite() and way.dot(rest_way) > -0.5 else Basis.IDENTITY
	_place()

func give(hero: Node3D) -> bool:
	if model == null and not hang(hero): return false
	if skel.find_bone("Staff") >= 0: return true
	var st := GLTFState.new()
	var moves := _load(preload("res://where.gd").assets().path_join("Heart of Diamond/Staff_Moves.glb"), st)
	if moves == null: return false
	for a in st.json.animations: if a.has("extras"): extra[a.name] = a.extras
	skel.add_bone("Staff")
	var way := ""                           # how his own clips name his bones
	var own := ap.get_animation("Stand")
	for i in own.get_track_count():
		if own.track_get_path(i).get_subname_count() > 0 and skel.find_bone(own.track_get_path(i).get_subname(0)) >= 0: way = String(own.track_get_path(i).get_concatenated_names())
	var from: AnimationPlayer = moves.find_children("*", "AnimationPlayer", true, false).front()
	var lib := ap.get_animation_library("")
	for c in from.get_animation_list():
		var a: Animation = from.get_animation(c).duplicate()
		for i in range(a.get_track_count() - 1, -1, -1):
			var p := a.track_get_path(i)
			if p.get_subname_count() == 0: a.remove_track(i)
			else: a.track_set_path(i, NodePath(way + ":" + String(p.get_subname(0))))
		for i in own.get_track_count():             # the keys of his face and glove, as he stands; the fist round the wood, for the thrust his brows and the sleeve of the raised arm
			if own.track_get_type(i) != Animation.TYPE_BLEND_SHAPE: continue
			var n := a.add_track(Animation.TYPE_BLEND_SHAPE)
			var key := String(own.track_get_path(i).get_concatenated_subnames())
			a.track_set_path(n, own.track_get_path(i))
			a.blend_shape_track_insert_key(n, 0.0, (GRIP if not extra.has(c) else extra[c].fist[0]) if key == "Sword grip" else 0.0)
			if extra.has(c) and key == "Sword grip":
				for q in range(1, extra[c].fist.size()): a.blend_shape_track_insert_key(n, q / 60.0, extra[c].fist[q])
			if c == "StaffRaise" and key in ["Determined", "Sleeve lift.R"]:
				a.blend_shape_track_insert_key(n, 0.70 if key == "Determined" else 0.90, 0.0)
				a.blend_shape_track_insert_key(n, 1.05, 1.0 if key == "Determined" else 0.8)
		a.loop_mode = Animation.LOOP_NONE if c in ["StaffRaise", "StaffGrow", "StaffAway", "StaffShoulder"] else Animation.LOOP_LINEAR
		if not lib.has_animation(c): lib.add_animation(c, a)
	moves.free()
	return true

static func _load(file: String, s := GLTFState.new()) -> Node3D:
	if not FileAccess.file_exists(file): return null
	var d := GLTFDocument.new()
	if d.append_from_file(file, s) != OK: return null
	return d.generate_scene(s, 60, false, false)      # no track may be dropped because it stands still

func shine(front: float, strong: float, colour: Color) -> void:
	light.set_shader_parameter("front", front)
	light.set_shader_parameter("strong", strong)
	light.set_shader_parameter("tint", colour)
func roll_at() -> Vector3: return model.global_transform * Vector3(1.55, 31.2, 0.0)      # the middle of the roll
func foot_at() -> Vector3: return model.global_transform.origin
