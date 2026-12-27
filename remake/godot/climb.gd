extends "res://lock.gd"
# Ladders (2026-12-23, first one: the bunk bed in Gumi, room 604; user: 'die Leiter muss funktionieren, mit Nigels Kletter-Animation').
# The original (HandleUpRight_LadderNE $001A98): who stands on the ladder cell and walks against the wall climbs, one unit per pass. Here also down again: at the top edge he turns round and climbs down backwards;
# jump lets go. The clips ClimbUp / ClimbDown (recipes/nigel/climb01.py) carry him over two rungs, 5 units apart, in 72 passes: their pass follows from his HEIGHT, so hands and boots stay on the rungs at any pace.
# A ladder = {"x", "y": middle of the plane of the rungs, "dir": towards the wall, "top": height of the floor above, "low": of the floor below; "edge": instead of EDGE where the floor above is only one cell deep} in rooms/room<N>.json.
const STAND := 8.05                   # his middle before the rungs (Y in climb01.py)
const PER_CYCLE := 10.0               # units per cycle of the clips
const CYCLE := 1.2                    # seconds
const CLIMB_PACE := 0.5               # units per pass
const HOIST := 14.0                   # so far below the edge the climbing becomes the step over it
const STEP_OVER := 34.0                    # passes of that step
const CLIMB_STRIDE := 0.56                  # share of it after which his foot is on the floor
# How a ladder is drawn: [how far its posts stand out above the floor it leads to, rungs so far before its plane, posts so far from its middle, rungs so far above the steps of 5].  The hands follow it (user 2026-12-27: "muss ans
# Leiterende gekoppelt sein, wo immer das dann ist"; before, the post ends of the bunk bed, 54 above the lower floor, held his hands on EVERY ladder: he climbed on, his arms stayed below and his shoulders slipped up).
const WOOD := [7.5, 0.0, 7.65, 0.0]       # recipes/gumi_things.py Bunk_Ladder
const IRON := [4.0, 2.2, 6.8, -1.0]       # lib/thieveskit.py ladder: caves, shrines
func _made(_l: Dictionary) -> Array: return WOOD
const VineClimb := preload("res://vine.gd")      # a ladder with "vine": true: hand over hand on one stem (221, 223, 226: he climbed them like a ladder and with stiff arms, user 2026-12-25)
# his fist, measured in ClimbUp where it lies round a rung, in the hand's own space: where the thumb points, from the wrist to the middle of the grip, the closed fingers
const THUMB := {".L": Vector3(-0.232149, 0.157299, -0.959877), ".R": Vector3(0.314596, -0.000209, -0.949226)}
const PALM := {".L": Vector3(-0.972466, 0.838275, 0.372565), ".R": Vector3(1.030054, 0.780873, 0.341213)}
const CLOSED := {".L": Quaternion(0.036787, -0.009857, 0.258631, 0.965225), ".R": Quaternion(0.037109, 0.008567, -0.224788, 0.973663)}
const POST_LOW := 6.0                       # the ends of the posts so far above his soles: lower he does not reach without leaning on them
const WRIST := 0.42                       # radians: more a wrist on a post does not bend, the forearm turns instead
var palm_at := {}                         # side -> from the wrist to the grip as the hand lay in the last pass
const TURN := 14.0                    # passes he turns round in at the top
const EDGE := 10.0                    # he comes to stand this far behind the rungs
var ladders: Array = []
var rail := {}                        # the ladder he is on
var climb_way := ""                   # "climb", "over" (up on to the floor), "turn", "back" (from the floor on to the ladder)
var climb_f := 0.0
var climb_from := Vector3.ZERO
var climb_face := 0.0
var rung := 0
var rail_tip := 0.0                   # height of the ends of its posts, and the other measures of _made
var rail_out := 0.0
var rail_side := 7.65
var rail_lift := 0.0
var climb_to := 1.0                   # up or down, the last way

func _ladder_spot(l: Dictionary, away: float) -> Vector2:      # away = in front of the rungs, negative = on the floor above
	return Vector2(l.x, l.y) - Vector2(l.dir[0], l.dir[1]) * away

func _find_ladder(d: Vector2) -> void:
	if not grounded or jump_i >= 0 or cut != "" or _load_busy() or _load_pace() < 1.0 or talk_mode != "" or _busy():
		return
	for l in ladders:
		var to := Vector2(l.dir[0], l.dir[1])
		var rel := Vector2(pos.x - l.x, pos.y - l.y)
		var push := d.dot(to)
		var away := -rel.dot(to)
		if absf(rel.dot(to.orthogonal())) > 7.0:
			continue
		if push > 0.5 and absf(pos.z - l.get("low", 0.0)) < 1.0 and away > l.get("near", 2.0) and away < STAND + _made(l)[1] + 4.0:      # near: a ladder before a wall that stands out (185) is gripped from closer
			_grip(l, "climb")
		elif push < -0.5 and absf(pos.z - l.top) < 1.0 and away > -l.get("edge", EDGE) - 1.0 and away < 6.0:
			_grip(l, "turn")

func _grip(l: Dictionary, way: String) -> void:
	rail = l
	var made := _made(l)
	rail_tip = float(l.get("tip", float(l.top) + made[0]))
	rail_out = made[1]
	rail_side = made[2]
	rail_lift = made[3]
	climb_way = way
	climb_f = 0.0
	climb_from = pos
	climb_face = facing
	rung = -1
	vel = Vector2.ZERO
	landing = 0

func _off() -> void:
	rail = {}
	climb_way = ""
	_snap(9)
	clip = ""                             # the logic pass starts its own clip

func _climbing(d: Vector2, jump: bool) -> bool:      # massan.gd: true = this pass belongs to the ladder
	if rail.is_empty():
		_find_ladder(d)
		if rail.is_empty():
			return false
	var to := Vector2(rail.dir[0], rail.dir[1])
	var face := atan2(to.x, to.y)
	var low: float = rail.get("low", 0.0)
	var top: float = rail.top
	var push := d.dot(to)
	var down := false
	match climb_way:
		"climb":
			if jump and not jump_held:       # he lets go and drops
				_off()
				jump_held = true
				jump_wish = 0
				return false
			facing = lerp_angle(facing, face, 0.3)
			var at := Vector2(pos.x, pos.y).move_toward(_ladder_spot(rail, STAND + rail_out), 1.2)
			pos.x = at.x
			pos.y = at.y
			if absf(push) > 0.3:
				down = push < 0.0
				climb_to = signf(push)
				pos.z = clampf(pos.z + CLIMB_PACE * push, low, top)
			if down and pos.z <= low + 0.01:
				_off()
				return false
			if pos.z >= top - HOIST and push > 0.3:
				climb_way = "over"
				climb_f = 0.0
				climb_from = pos
		"over":
			climb_f += 1.0
			_over(climb_f / STEP_OVER, top)
			if climb_f >= STEP_OVER:
				_off()
				return false
		"turn":
			climb_f += 1.0
			var t := smoothstep(0.0, 1.0, climb_f / TURN)
			facing = lerp_angle(climb_face, face, t)
			var at := Vector2(climb_from.x, climb_from.y).lerp(_ladder_spot(rail, -rail.get("edge", EDGE)), t)
			pos = Vector3(at.x, at.y, top)
			if climb_f >= TURN:
				climb_way = "back"
				climb_f = STEP_OVER
				var foot := _ladder_spot(rail, STAND + rail_out)
				climb_from = Vector3(foot.x, foot.y, top - HOIST)
		"back":
			down = true
			climb_f -= 1.0
			_over(climb_f / STEP_OVER, top)
			if climb_f <= 0.0:
				climb_way = "climb"
	grounded = true
	_climb_clip(low, down)
	return true

func _climb_away() -> bool:           # he climbs on into the next room while the picture goes dark (he used to freeze there)
	if climb_way == "climb":
		pos.z += CLIMB_PACE * climb_to
		_climb_clip(rail.get("low", 0.0), climb_to < 0.0)
	return true

func _over(t: float, top: float) -> void:    # from the ladder over the edge: first up, then forward
	var up := smoothstep(0.0, 0.72, t)
	var on := smoothstep(0.38, 1.0, t)
	var to := _ladder_spot(rail, -rail.get("edge", EDGE))
	var at := Vector2(climb_from.x, climb_from.y).lerp(to, on)
	pos = Vector3(at.x, at.y, lerpf(climb_from.z, top, up))

func _climb_clip(low: float, down: bool) -> void:
	var want := "ClimbDown" if down or (clip == "ClimbDown" and absf(pos.z - prev_pos.z) < 0.001) else "ClimbUp"
	var h := (pos.z - low - rail_lift) / PER_CYCLE
	var f := fposmod(-h if want == "ClimbDown" else h, 1.0) * CYCLE
	if climb_way == "turn":
		want = "Walk"
		f = fposmod(climb_f / 60.0 * 1.6, 0.8)
	elif climb_way in ["over", "back"] and climb_f > STEP_OVER * CLIMB_STRIDE:      # the last part is a step on the floor above
		want = "Walk"
		f = fposmod((climb_f - STEP_OVER * CLIMB_STRIDE) / 60.0 * 1.5, 0.8)
	elif rail.get("vine", false):            # one clip, up and down: its pass follows from the height
		VineClimb.add(hero_ap, skel)
		if hero_ap.has_animation("VineUp"):
			want = "VineUp"
			f = fposmod((pos.z - low) / VineClimb.PER, 1.0) * VineClimb.LONG
	if want != clip:
		_snap(8)
		hero_ap.play(want, 0.0, 0.0)
		clip = want
	hero_ap.speed_scale = 1.0
	hero_ap.seek(f, true)
	var n := floori((pos.z - low) / 5.0)
	if n != rung and climb_way == "climb":
		if rung >= 0:
			_play("lift")
		rung = n
	_pose_hero()

func _pose_hero() -> void:
	super()
	if climb_way != "" and climb_way != "turn" and not rail.get("vine", false):      # a vine has no posts
		_hold_posts()

func _spot_at(x: float, y: float, z: float) -> Vector3:
	return Vector3(x - ORIGIN.x, FLOOR + z, y - ORIGIN.y)

func _hold_posts() -> void:           # above the last rung the clip would grip the air: both hands take the ends of the posts from the side, thumb up, and let go once he is above them (user 2026-12-27: 'seitlich festhalten, statt sich darauf aufzustuetzen')
	var post := rail_tip - 2.6            # middle of the fists
	var w := smoothstep(post - 26.0, post - 21.0, pos.z)
	if climb_way in ["over", "back"]:
		w *= 1.0 - smoothstep(CLIMB_STRIDE, CLIMB_STRIDE + 0.2, climb_f / STEP_OVER)
	var free := smoothstep(rail_tip - POST_LOW - 5.0, rail_tip - POST_LOW, pos.z)      # then the arms sink to his sides, not back to the rungs of the clip
	if w < 0.01:
		return
	var to := Vector2(rail.dir[0], rail.dir[1])
	var here := Transform3D(Basis(Vector3.UP, facing), _spot_at(pos.x, pos.y, pos.z)) * (hero.global_transform.affine_inverse() * skel.global_transform)
	var body := skel.get_bone_global_pose(skel.find_bone("Body"))
	var ahead := (here.basis.inverse() * Vector3(to.x, 0.0, to.y)).normalized()
	for side: String in [".L", ".R"]:
		var sg := 1.0 if side == ".L" else -1.0
		var aside := Vector2(cos(facing), -sin(facing)) * sg * rail_side      # his left is +x of the model
		var hand := skel.find_bone("Hand" + side)
		var fore := skel.find_bone("Forearm" + side)
		var grip := here.affine_inverse() * _spot_at(rail.x + aside.x - to.x * rail_out, rail.y + aside.y - to.y * rail_out, post)
		var shoulder := body * skel.get_bone_pose_position(skel.find_bone("Upper arm" + side))
		var reach: Vector3 = grip - (palm_at.get(side, Vector3(-sg * 0.8, 0.0, 0.9)) as Vector3) - shoulder
		_arm(side, reach.lerp(Vector3(sg * 2.6, -7.0, 1.6), free), Vector3(sg * 0.75, -0.25, -0.8), w)
		# the fist round the post, thumb up: the forearm turns about its own length, the wrist stays nearly straight
		var held := skel.get_bone_pose_rotation(hand)
		var fq := skel.get_bone_global_pose(fore).basis.get_rotation_quaternion()
		var straight := skel.get_bone_rest(hand).basis.get_rotation_quaternion()
		var bone: Vector3 = (skel.get_bone_global_pose(hand).origin - skel.get_bone_global_pose(fore) * ELBOW[side]).normalized()
		var lies: Vector3 = ((fq * straight) * (THUMB[side] as Vector3)).slide(bone)
		var up := (Vector3.UP + ahead * 0.35 - Vector3.RIGHT * sg * 0.15).slide(bone)      # with the arm straight down over the end of the post the thumb looks ahead and a little inwards
		if lies.length() > 0.05 and up.length() > 0.05:
			fq = (Quaternion(bone, clampf(lies.signed_angle_to(up, bone), -1.9, 1.9) * w * (1.0 - free)) * fq).normalized()
			_turn_to(fore, fq, skel.get_bone_global_pose(skel.find_bone("Upper arm" + side)).basis.get_rotation_quaternion(), 1.0)
			_seat_elbow(side)
		var easy := (fq * straight).normalized()
		var thumb: Vector3 = (easy * (THUMB[side] as Vector3)).normalized()
		var axis := thumb.cross(Vector3.UP)
		if axis.length() > 0.02: easy = (Quaternion(axis.normalized(), minf(thumb.angle_to(Vector3.UP), WRIST) * (1.0 - free)) * easy).normalized()
		skel.set_bone_pose_rotation(hand, held.slerp((fq.inverse() * easy).normalized(), w))
		var curl := skel.find_bone("Curl" + side)
		if curl >= 0: skel.set_bone_pose_rotation(curl, skel.get_bone_pose_rotation(curl).slerp(CLOSED[side] as Quaternion, w))
		palm_at[side] = easy * (PALM[side] as Vector3)
