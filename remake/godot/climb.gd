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
const POST := 54.0                    # height above the lower floor where the posts of the ladder end: there his hands stay when the rungs are below them
const POST_SIDE := 7.65
const VineClimb := preload("res://vine.gd")      # a ladder with "vine": true: hand over hand on one stem (221, 223, 226: he climbed them like a ladder and with stiff arms, user 2026-12-25)
const TURN := 14.0                    # passes he turns round in at the top
const EDGE := 10.0                    # he comes to stand this far behind the rungs
var ladders: Array = []
var rail := {}                        # the ladder he is on
var climb_way := ""                   # "climb", "over" (up on to the floor), "turn", "back" (from the floor on to the ladder)
var climb_f := 0.0
var climb_from := Vector3.ZERO
var climb_face := 0.0
var rung := 0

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
		if push > 0.5 and absf(pos.z - l.get("low", 0.0)) < 1.0 and away > l.get("near", 2.0) and away < STAND + 4.0:      # near: a ladder before a wall that stands out (185) is gripped from closer
			_grip(l, "climb")
		elif push < -0.5 and absf(pos.z - l.top) < 1.0 and away > -l.get("edge", EDGE) - 1.0 and away < 6.0:
			_grip(l, "turn")

func _grip(l: Dictionary, way: String) -> void:
	rail = l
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
			var at := Vector2(pos.x, pos.y).move_toward(_ladder_spot(rail, STAND), 1.2)
			pos.x = at.x
			pos.y = at.y
			if absf(push) > 0.3:
				down = push < 0.0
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
				var foot := _ladder_spot(rail, STAND)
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

func _over(t: float, top: float) -> void:    # from the ladder over the edge: first up, then forward
	var up := smoothstep(0.0, 0.72, t)
	var on := smoothstep(0.38, 1.0, t)
	var to := _ladder_spot(rail, -rail.get("edge", EDGE))
	var at := Vector2(climb_from.x, climb_from.y).lerp(to, on)
	pos = Vector3(at.x, at.y, lerpf(climb_from.z, top, up))

func _climb_clip(low: float, down: bool) -> void:
	var want := "ClimbDown" if down or (clip == "ClimbDown" and absf(pos.z - prev_pos.z) < 0.001) else "ClimbUp"
	var h := (pos.z - low) / PER_CYCLE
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

func _hold_posts() -> void:           # above the last rung the clip would grip the air: both hands stay on the ends of the posts, then he pushes himself up from them
	var low: float = rail.get("low", 0.0)
	var post: float = low + float(rail.get("post", POST))
	var w := smoothstep(post - 25.0, post - 20.0, pos.z)
	if climb_way in ["over", "back"]:
		w *= 1.0 - smoothstep(CLIMB_STRIDE, CLIMB_STRIDE + 0.2, climb_f / STEP_OVER)
	if w < 0.01:
		return
	var to := Vector2(rail.dir[0], rail.dir[1])
	var here := Transform3D(Basis(Vector3.UP, facing), _spot_at(pos.x, pos.y, pos.z)) * (hero.global_transform.affine_inverse() * skel.global_transform)
	var body := skel.get_bone_global_pose(skel.find_bone("Body"))
	for side: String in [".L", ".R"]:
		var sg := 1.0 if side == ".L" else -1.0
		var aside := Vector2(cos(facing), -sin(facing)) * sg * POST_SIDE      # his left is +x of the model
		var grip := here.affine_inverse() * _spot_at(rail.x + aside.x - to.x * 0.6, rail.y + aside.y - to.y * 0.6, post + 1.6)
		var shoulder := body * skel.get_bone_pose_position(skel.find_bone("Upper arm" + side))
		_arm(side, grip - shoulder, Vector3(sg * 0.75, -0.25, -0.8), w)
