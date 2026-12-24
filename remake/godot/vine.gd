extends RefCounted
# Climbing a VINE (user 2026-12-24: 'fuer die Ranke brauchen wir eine separate Kletteranimation'): ClimbUp belongs to a ladder, both hands beside each other on rungs.  A vine is one stem in the middle: hand over hand
# close before the breast, the body swings a little to the side of the hand that pulls, knees outwards, the boots push off from the wall left and right of the stem.
# The clip is computed on Nigel's own bones when it is needed (no new model file) and added to his player as "VineUp".  One cycle = PER units of height, its pass follows from the height.
const PER := 15.0                     # units per cycle: two pulls
const LONG := 1.0                     # seconds of the clip
const KEYS := 40
const STEM := 6.6                     # the stem lies this far before the middle of his feet (he stands 8 before the wall)
const GRIP := 0.60                    # share of the cycle a hand or boot holds
const HAND_TOP := 25.6
const BOOT_TOP := 8.2

static func _aim(sk: Skeleton3D, bone: String, at: Vector3, way: Vector3) -> void:
	var i := sk.find_bone(bone)
	var r := sk.get_bone_global_rest(i).basis.orthonormalized()
	var d := way.normalized()
	sk.set_bone_global_pose(i, Transform3D(Basis(Quaternion(r.y.normalized(), d)) * r, at))

static func _two(sk: Skeleton3D, up: String, low: String, end: String, goal: Vector3, pole: Vector3) -> Vector3:
	var a := sk.get_bone_global_pose(sk.find_bone(up)).origin
	var l1 := sk.get_bone_rest(sk.find_bone(low)).origin.length()
	var l2 := sk.get_bone_rest(sk.find_bone(end)).origin.length()
	var w := goal - a
	var far := clampf(w.length(), absf(l1 - l2) + 0.6, (l1 + l2) * 0.98)
	var d := w.normalized()
	var p := (pole - d * pole.dot(d)).normalized()
	var k := (l1 * l1 + far * far - l2 * l2) / (2.0 * far)
	var mid := a + d * k + p * sqrt(maxf(0.0, l1 * l1 - k * k))
	_aim(sk, up, a, mid - a)
	_aim(sk, low, mid, a + d * far - mid)
	return a + d * far

# where a hand or boot is at phase t of its own cycle: holds (sinks as he rises), then goes up again in a bow away from the wall -> [height below the top, 0 .. 1 how far it is off]
static func _hold(t: float) -> Vector2:
	t = fposmod(t, 1.0)
	if t < GRIP: return Vector2(-PER * t, 0.0)
	var k := (t - GRIP) / (1.0 - GRIP)
	return Vector2(lerpf(-PER * GRIP, 0.0, smoothstep(0.0, 1.0, k)), sin(PI * k))

static func add(ap: AnimationPlayer, sk: Skeleton3D) -> void:
	if ap.has_animation("VineUp") or not ap.has_animation("ClimbUp"): return
	var old := ap.get_animation("ClimbUp")
	var path := ""
	for t in old.get_track_count():
		if old.track_get_type(t) == Animation.TYPE_ROTATION_3D:
			path = str(old.track_get_path(t)).get_slice(":", 0)
			break
	var a := Animation.new()
	a.length = LONG
	a.loop_mode = Animation.LOOP_LINEAR
	var curl := {}
	for t in old.get_track_count():           # pack, tail, sword and face stay as on the ladder's first pass
		var bone := old.track_get_path(t).get_concatenated_subnames()
		var kind := old.track_get_type(t)
		if bone.begins_with("Curl") and kind == Animation.TYPE_ROTATION_3D: curl[bone] = old.track_get_key_value(t, 0)
		if kind == Animation.TYPE_BLEND_SHAPE or bone.begins_with("Friday") or bone in ["Fringe", "Nape", "Pack", "Sword", "Blade", "Load base"]:
			var n := a.add_track(kind)
			a.track_set_path(n, old.track_get_path(t))
			var v = old.track_get_key_value(t, 0)
			if bone.begins_with("Sleeve lift"): v = 0.55
			a.track_insert_key(n, 0.0, v)
	var moved := ["Hips", "Body", "Head", "Upper arm.L", "Forearm.L", "Hand.L", "Curl.L", "Upper arm.R", "Forearm.R", "Hand.R", "Curl.R", "Thigh.L", "Shin.L", "Boot.L", "Thigh.R", "Shin.R", "Boot.R"]
	var lines := {}
	for b in moved:
		for kind in [Animation.TYPE_POSITION_3D, Animation.TYPE_ROTATION_3D]:
			var n := a.add_track(kind)
			a.track_set_path(n, NodePath(path + ":" + b))
			lines[[b, kind]] = n
	var keep := []
	for i in sk.get_bone_count(): keep.append(sk.get_bone_pose(i))
	for key in KEYS + 1:
		var t := float(key % KEYS) / KEYS
		sk.reset_bone_poses()
		var swing := sin(TAU * (t + 0.05))              # + = towards his left hand, which holds in the first half
		var pull := 0.5 - 0.5 * cos(TAU * 2.0 * t)
		var hips := Vector3(0.75 * swing, 12.1 + 0.45 * pull, 0.4)
		var lean := Basis(Vector3.RIGHT, -0.02 - 0.05 * pull) * Basis(Vector3.BACK, -0.07 * swing) * Basis(Vector3.UP, 0.10 * swing)
		var i := sk.find_bone("Hips")
		sk.set_bone_global_pose(i, Transform3D(Basis(Vector3.BACK, 0.05 * swing) * sk.get_bone_global_rest(i).basis, hips))
		i = sk.find_bone("Body")
		sk.set_bone_global_pose(i, Transform3D(Basis(Vector3.RIGHT, 0.10) * lean * sk.get_bone_global_rest(i).basis, sk.get_bone_global_pose(i).origin))
		i = sk.find_bone("Head")
		sk.set_bone_global_pose(i, Transform3D(Basis(Vector3.UP, -0.30 * swing) * Basis(Vector3.RIGHT, -0.26) * sk.get_bone_global_rest(i).basis, sk.get_bone_global_pose(i).origin + Vector3(0, 0, -0.5)))
		for s in [["L", 1.0, 0.0], ["R", -1.0, 0.5]]:
			var x: float = s[1]
			var h := _hold(t + s[2])
			var hand := _two(sk, "Upper arm." + s[0], "Forearm." + s[0], "Hand." + s[0], Vector3(x * (0.9 + 2.6 * h.y), HAND_TOP + h.x, STEM - 1.0 - 1.4 * h.y), Vector3(x * 0.9, -0.55, -0.15))
			var fore := sk.get_bone_global_pose(sk.find_bone("Forearm." + s[0])).basis.y.normalized()
			_aim(sk, "Hand." + s[0], hand, fore + Vector3(-x * 0.35, 0.10, 0.45))
			if curl.has("Curl." + s[0]): sk.set_bone_pose_rotation(sk.find_bone("Curl." + s[0]), curl["Curl." + s[0]])
			var f := _hold(t + s[2] + 0.5 + 0.06)       # the boot of the other side holds while this hand reaches
			var boot := _two(sk, "Thigh." + s[0], "Shin." + s[0], "Boot." + s[0], Vector3(x * (3.0 + 0.6 * f.y), BOOT_TOP + 0.6 + f.x, 4.4 - 1.6 * f.y), Vector3(x * 0.85, 0.35, 0.65))
			_aim(sk, "Boot." + s[0], boot, Vector3(x * 0.42, -0.05 - 0.5 * f.y, 0.90))
		for b in moved:
			i = sk.find_bone(b)
			a.position_track_insert_key(lines[[b, Animation.TYPE_POSITION_3D]], LONG * key / KEYS, sk.get_bone_pose_position(i))
			a.rotation_track_insert_key(lines[[b, Animation.TYPE_ROTATION_3D]], LONG * key / KEYS, sk.get_bone_pose_rotation(i))
	for q in sk.get_bone_count(): sk.set_bone_pose(q, keep[q])
	ap.get_animation_library(ap.get_animation_library_list()[0]).add_animation("VineUp", a)
