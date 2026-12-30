extends SkeletonModifier3D
# Zak carries Lara off (35): he comes down on her, the claws of his feet close round her under the armpits and he flies away with her, she kicks and beats about her (user 2026-12-30: 'er soll sie einfach unter den
# Achseln krallen, er entfuehrt sie ja'; held by her raised arms it looked as if she came along of her own will; before that she hovered below him).
# Runs after the clip of the figure (Zak: Fly, Lara: Stand) and only changes the bones named here.   who = "zak": legs, feet, tail; "lara": arms, legs, back, train.   grip 0 .. 1 is led by kerker.gd _zak_flies.
var who := ""
var grip := 0.0
var way := Vector3.ZERO                  # how fast they fly, in the measures of the figure (x to her left, y up, z ahead)
var lag := Vector3.ZERO
var t := 0.0
const HOLD := {"L": Vector3(3.9, 20.9, 0.0), "R": Vector3(-3.9, 20.9, 0.0)}      # where the claws close: under her armpits, seen from her feet
const APART := Vector3(0, 14.6, 1.2)     # where his zero lies then, seen from hers

static func on(d: Dictionary, who_: String) -> SkeletonModifier3D:
	var m: SkeletonModifier3D = load("res://areas/carry_off.gd").new()
	m.who = who_
	d.node.find_children("*", "Skeleton3D", true, false)[0].add_child(m)
	return m

func _b(n: String) -> int: return get_skeleton().find_bone(n)

func _aim(bone: String, child: String, to: Vector3, k: float) -> void:      # turns a bone so that the next one lies in the direction of the point
	var sk := get_skeleton()
	var b := _b(bone)
	var g := sk.get_bone_global_pose(b)
	var from := (sk.get_bone_global_pose(_b(child)).origin - g.origin).normalized()
	var goal := (to - g.origin).normalized()
	if from.cross(goal).length() < 0.0001: return
	var q := Quaternion.IDENTITY.slerp(Quaternion(from, goal), k)
	sk.set_bone_global_pose(b, Transform3D(Basis(q) * g.basis, g.origin))

func _turn(bone: String, axis: Vector3, a: float) -> void:
	var sk := get_skeleton()
	var b := _b(bone)
	var g := sk.get_bone_global_pose(b)
	sk.set_bone_global_pose(b, Transform3D(Basis(axis, a) * g.basis, g.origin))

func _limb(a: String, b: String, c: String, goal: Vector3, pole: Vector3, k: float) -> void:      # two bones reach a point, the joint between them lies towards pole
	var sk := get_skeleton()
	var p := sk.get_bone_global_pose(_b(a)).origin
	var l1 := p.distance_to(sk.get_bone_global_pose(_b(b)).origin)
	var l2 := sk.get_bone_global_pose(_b(b)).origin.distance_to(sk.get_bone_global_pose(_b(c)).origin)
	var to := goal - p
	var far := clampf(to.length(), absf(l1 - l2) + 0.05, l1 + l2 - 0.05)
	var dir := to.normalized()
	var x := (l1 * l1 - l2 * l2 + far * far) / (2.0 * far)
	var side := (pole - dir * pole.dot(dir)).normalized()
	_aim(a, b, p + dir * x + side * sqrt(maxf(0.0, l1 * l1 - x * x)), k)
	_aim(b, c, p + dir * far, k)

func _process_modification() -> void:
	t += 1.0 / 60.0
	lag = lag.lerp(way, 0.05)
	var k := smoothstep(0.0, 1.0, grip)
	if who == "zak": _zak(k)
	else: _lara(k)

func _zak(k: float) -> void:
	var sk := get_skeleton()
	for s in ["L", "R"]:
		var hold: Vector3 = HOLD[s] - APART + Vector3(1.5 if s == "L" else -1.5, 3.7, -1.4)
		var foot := sk.get_bone_global_pose(_b("Foot." + s)).basis
		_limb("Thigh." + s, "Shin." + s, "Foot." + s, hold, Vector3(0.25 if s == "L" else -0.25, 0, 1), k)
		var b := _b("Foot." + s)
		var g := sk.get_bone_global_pose(b)
		sk.set_bone_global_pose(b, Transform3D((Basis(Vector3.BACK, (-0.42 if s == "L" else 0.42) * k) * Basis(Vector3.RIGHT, 0.62 * k)) * foot, g.origin))      # the toes reach round her from behind
	_turn("Tail1", Vector3.RIGHT, 0.95 * k)                # out of her hair
	_turn("Tail2", Vector3.RIGHT, 0.35 * k + 0.10 * sin(t * 3.0))

func _lara(k: float) -> void:
	var up := smoothstep(0.25, 0.8, k)      # she throws up her arms when he comes down on her
	var hang := smoothstep(0.75, 1.0, k)
	var sway := sin(t * 2.3) * 0.05
	var sk := get_skeleton()
	# the whole body swings below the claws
	var hip := _b("Hips")
	var g := sk.get_bone_global_pose(hip)
	var at := Vector3(0, HOLD.L.y, HOLD.L.z)
	var tilt := Basis(Vector3.RIGHT, hang * (clampf(lag.z * 0.10, -0.5, 0.5) + sway)) * Basis(Vector3.BACK, hang * (-clampf(lag.x * 0.10, -0.4, 0.4) + 0.04 * sin(t * 1.7)))
	sk.set_bone_global_pose(hip, Transform3D(tilt * g.basis, at + tilt * (g.origin - at)))
	var wild := hang * (0.75 + 0.25 * sin(t * 1.3))      # she fights
	for s in ["L", "R"]:
		var e := 1.0 if s == "L" else -1.0
		var beat := sin(t * 9.0 + (0.0 if s == "L" else 2.1))
		var p := sk.get_bone_global_pose(_b("Upper." + s)).origin      # her upper arms are pushed up by his toes, the hands beat about
		_aim("Upper." + s, "Fore." + s, p + tilt * Vector3(1.0 * e, 0.25 + 0.30 * wild * beat, 0.45 + 0.25 * wild * sin(t * 7.0 + e)), up)
		p = sk.get_bone_global_pose(_b("Fore." + s)).origin
		_aim("Fore." + s, "Hand." + s, p + tilt * Vector3((0.35 + 0.45 * wild * cos(t * 9.0 + e)) * e, 0.95 + 0.4 * wild * beat, 0.45), up)
		p = sk.get_bone_global_pose(_b("Thigh." + s)).origin      # her legs kick
		var step := sin(t * 8.5 + (0.0 if s == "L" else PI))
		_aim("Thigh." + s, "Shin." + s, p + tilt * Vector3(0.14 * e, -1.0, 0.35 + 0.65 * wild * step), hang)
		p = sk.get_bone_global_pose(_b("Shin." + s)).origin
		_aim("Shin." + s, "Foot." + s, p + tilt * Vector3(0.05 * e, -1.0, -0.55 + 0.55 * wild * sin(t * 8.5 - 0.9 + (0.0 if s == "L" else PI))), hang)
		_turn("Foot." + s, Vector3.RIGHT, 0.5 * hang)
	_turn("Head", Vector3.RIGHT, -0.20 * up + 0.16 * hang)      # first up to him, then down into the depth, and she shakes it
	_turn("Head", Vector3.UP, 0.32 * wild * sin(t * 4.1))
	var kick := sin(t * 8.5 + PI) * wild      # the blue panel hangs over her right leg and goes with it
	_turn("Front1", Vector3.RIGHT, -hang * maxf(0.0, 0.40 + 0.62 * kick))
	_turn("Front2", Vector3.RIGHT, hang * maxf(0.0, 0.25 + 0.55 * kick))
	for q in [["Back1", 0.9], ["Back2", 1.5]]:      # her train follows behind
		_turn(q[0], Vector3.RIGHT, hang * (clampf(lag.z * 0.10, -0.6, 0.6) * q[1] + 0.05 * sin(t * 3.1 + q[1])))
