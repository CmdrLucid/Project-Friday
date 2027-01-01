extends RefCounted
# A standing turn in a scene. The script keeps its target direction even as the feet catch up.
var yaw := NAN
var start := 0.0
var arc := 0.0
var tick := 0
var length := 0

func advance(from: float, target: float, side := 0.0) -> float:
	var delta := angle_difference(from, target)
	if tick >= length:
		if absf(delta) < 0.48:
			yaw = NAN
			return lerp_angle(from, target, 0.22)
		start = from
		arc = side * PI if side != 0.0 and absf(delta) > 3.14 else delta
		length = roundi(9.0 + 5.0 * absf(arc))
		tick = 0
	tick += 1
	yaw = start + arc * smoothstep(0.08, 1.0, float(tick) / length)
	return yaw

func clear() -> void:
	yaw = NAN
	length = 0
	tick = 0

func pose(g, lead_with_head := true) -> void:
	if tick >= length: return
	var t := float(tick) / length
	var lead := arc * (smoothstep(0.0, 0.68, t) - smoothstep(0.08, 1.0, t))
	var sk: Skeleton3D = g.skel
	for part in (["Body", "Head"] if lead_with_head else []):
		var i := sk.find_bone(part)
		var parent := sk.get_bone_global_pose(sk.get_bone_parent(i)).basis
		var twist := Quaternion((parent.inverse() * Vector3.UP).normalized(), lead * (0.32 if part == "Body" else 0.52))
		sk.set_bone_pose_rotation(i, twist * sk.get_bone_pose_rotation(i))
	# Raise the leading knee, plant, then bring the trailing foot around.
	for side in [".L", ".R"]:
		var first: bool = (side == ".L") == (arc > 0.0)
		var lift := sin(PI * clampf((t - (0.0 if first else 0.45)) / 0.55, 0.0, 1.0))
		g._pitch_limb(sk.find_bone("Thigh" + side), -0.55 * lift)
		g._pitch_limb(sk.find_bone("Shin" + side), 0.94 * lift)
		g._pitch_limb(sk.find_bone("Boot" + side), -0.39 * lift)
		g._pitch_limb(sk.find_bone("Upper arm" + side), 0.26 * lift)
