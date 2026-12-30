extends RefCounted
# Nigel's arms for climbing (climb.gd: posts of a ladder, vine.gd): shoulder, elbow and fist on the joints the approved clips turn about (user 2026-12-30: "da passen die Schultern ueberhaupt nicht", "die Arme werden steif").
# THE SHOULDER IS NOT ONE POINT OF THE SLEEVE: with the arm down it is the origin of the bone, with the arm raised it lies 3 further up in the sleeve and sits a little higher and further in on the body (measured in Stand / Walk and in
# ClimbUp: the point of the bone that stays still).  Whoever turns the arm down but keeps the place of a raised one pushes the shoulders up to the ears.
# All sums are done in the space of the bone "Proportions" (it makes him 0.93 as wide: in the space of the skeleton no bone is a pure turn).
const RAISED := {".L": Vector3(-0.339, -2.928, -0.633), ".R": Vector3(0.482, -3.0, -0.435)}      # in the upper arm's space
const SEAT := {".L": Vector3(2.60, 19.99, 0.26), ".R": Vector3(-2.60, 19.99, 0.41)}               # where that point sits, rest pose
const ELBOW := {".L": Vector3(-0.005, -1.318, -0.064), ".R": Vector3(0.199, -1.199, -0.624)}      # in the forearm's space
const LOW := 0.70                     # radians the upper arm is lifted from hanging down: below = arm down, above HIGH = raised
const HIGH := 1.75
const STRAIGHT := 0.97                # share of its length an arm is stretched at most
const BEND := 2.2                     # radians an elbow bends at most
const ROLL := 1.7                     # the forearm turns about its own length at most

# his fist, measured in ClimbUp where it lies round a rung, in the hand's own space: where the thumb points, from the wrist to the middle of the grip, the closed fingers
const THUMB := {".L": Vector3(-0.232149, 0.157299, -0.959877), ".R": Vector3(0.314596, -0.000209, -0.949226)}
const PALM := {".L": Vector3(-0.972466, 0.838275, 0.372565), ".R": Vector3(1.030054, 0.780873, 0.341213)}
const CLOSED := {".L": Quaternion(0.036787, -0.009857, 0.258631, 0.965225), ".R": Quaternion(0.037109, 0.008567, -0.224788, 0.973663)}

static func space(sk: Skeleton3D) -> Transform3D: return sk.get_bone_global_pose(sk.find_bone("Proportions"))
static func at(sk: Skeleton3D, bone: String) -> Transform3D: return space(sk).affine_inverse() * sk.get_bone_global_pose(sk.find_bone(bone))
static func rest(sk: Skeleton3D, bone: String) -> Transform3D: return sk.get_bone_global_rest(sk.find_bone("Proportions")).affine_inverse() * sk.get_bone_global_rest(sk.find_bone(bone))

static func put(sk: Skeleton3D, bone: String, t: Transform3D, w := 1.0) -> void:      # t in the space of Proportions; w = how much of it
	var i := sk.find_bone(bone)
	var l := (space(sk).affine_inverse() * sk.get_bone_global_pose(sk.get_bone_parent(i))).affine_inverse() * t
	sk.set_bone_pose_position(i, sk.get_bone_pose_position(i).lerp(l.origin, w))
	sk.set_bone_pose_rotation(i, sk.get_bone_pose_rotation(i).slerp(l.basis.get_rotation_quaternion(), w))

# -> [upper arm, forearm] so that the wrist is at `wrist`, the elbow towards `pole`
static func solve(sk: Skeleton3D, side: String, wrist: Vector3, pole: Vector3) -> Array:
	var up := "Upper arm" + side
	var body := at(sk, "Body")
	var home := rest(sk, "Body").affine_inverse()
	var joint: Vector3 = sk.get_bone_rest(sk.find_bone("Forearm" + side)) * (ELBOW[side] as Vector3)      # elbow in the upper arm's space
	var lower: Vector3 = sk.get_bone_rest(sk.find_bone("Hand" + side)).origin - (ELBOW[side] as Vector3)
	var turn := (body.basis * home.basis).get_rotation_quaternion()
	var u0 := turn * rest(sk, up).basis.get_rotation_quaternion()
	var f0 := sk.get_bone_rest(sk.find_bone("Forearm" + side)).basis.get_rotation_quaternion()
	var lift := smoothstep(LOW, HIGH, Vector3.DOWN.angle_to(turn.inverse() * (wrist - body * (home * rest(sk, up).origin))))
	var uq := u0
	var fq := u0 * f0
	var p := Vector3.ZERO
	var seat := Vector3.ZERO
	for n in 8:
		p = (RAISED[side] as Vector3) * lift
		seat = body * (home * rest(sk, up).origin.lerp(SEAT[side], lift))
		var arm := joint - p
		var l1 := arm.length()
		var l2 := lower.length()
		var way := wrist - seat
		var far := clampf(way.length(), sqrt(l1 * l1 + l2 * l2 + 2.0 * l1 * l2 * cos(BEND)), (l1 + l2) * STRAIGHT)
		var line := way.normalized()
		var out := (pole - line * line.dot(pole)).normalized()
		var s := (far * far + l1 * l1 - l2 * l2) / (2.0 * far)
		var elbow := seat + line * s + out * sqrt(maxf(0.0, l1 * l1 - s * s))
		var along := (elbow - seat).normalized()
		var fore := (seat + line * far - elbow).normalized()
		uq = Quaternion((u0 * arm).normalized(), along) * u0
		fq = uq * f0
		var bends := (fq * lower).slide(along)      # the upper arm rolls until the elbow bends the way it was built
		var goes := fore.slide(along)
		if bends.length() > 0.05 and goes.length() > 0.05:
			uq = Quaternion(along, bends.signed_angle_to(goes, along) * smoothstep(0.1, 1.0, goes.length() * l2)) * uq
			fq = uq * f0
		fq = Quaternion((fq * lower).normalized(), fore) * fq
		lift = lerpf(lift, smoothstep(LOW, HIGH, Vector3.DOWN.angle_to(turn.inverse() * along)), 0.6)
	var top := Transform3D(Basis(uq.normalized()), seat - uq * p)
	return [top, Transform3D(Basis(fq.normalized()), top * joint - fq * (ELBOW[side] as Vector3))]

# The fist round a post or stem at `grip` (its thumb along `up`); open 0 .. 1 = the hand lies in line with the forearm and goes to `grip` with the wrist.  thumb, palm, closed: climb.gd
static func hold(sk: Skeleton3D, side: String, grip: Vector3, up: Vector3, pole: Vector3, w: float, open: float, thumb: Vector3, palm: Vector3, closed: Quaternion, bend: float) -> void:
	var sg := 1.0 if side == ".L" else -1.0
	var straight := sk.get_bone_rest(sk.find_bone("Hand" + side)).basis.get_rotation_quaternion()
	var inside := Vector3(-sg * 0.8, 0.0, 0.9)
	var both := []
	var hq := Quaternion.IDENTITY
	for n in 5:
		both = solve(sk, side, grip - inside * (1.0 - open), pole)
		var fq: Quaternion = (both[1] as Transform3D).basis.get_rotation_quaternion()
		var elbow: Vector3 = both[1] * (ELBOW[side] as Vector3)
		var bone: Vector3 = (both[1] * sk.get_bone_rest(sk.find_bone("Hand" + side)).origin - elbow).normalized()
		var lies := ((fq * straight) * thumb).slide(bone)
		var to := up.slide(bone)
		if lies.length() > 0.05 and to.length() > 0.05:
			fq = Quaternion(bone, clampf(lies.signed_angle_to(to, bone), -ROLL, ROLL) * (1.0 - open) * smoothstep(0.05, 0.4, to.length())) * fq
			both[1] = Transform3D(Basis(fq.normalized()), elbow - fq * (ELBOW[side] as Vector3))
		hq = (fq * straight).normalized()
		var now := (hq * thumb).normalized()
		var axis := now.cross(up)
		if axis.length() > 0.02: hq = (Quaternion(axis.normalized(), minf(now.angle_to(up), bend) * (1.0 - open)) * hq).normalized()
		inside = inside.lerp(hq * palm, 0.7)
	put(sk, "Upper arm" + side, both[0], w)
	put(sk, "Forearm" + side, both[1], w)
	var i := sk.find_bone("Hand" + side)
	var wrist: Vector3 = both[1] * sk.get_bone_rest(i).origin
	put(sk, "Hand" + side, Transform3D(Basis(hq), wrist), w)
	var c := sk.find_bone("Curl" + side)
	if c >= 0: sk.set_bone_pose_rotation(c, sk.get_bone_pose_rotation(c).slerp(sk.get_bone_rest(c).basis.get_rotation_quaternion().slerp(closed, 1.0 - 0.75 * open), w))
