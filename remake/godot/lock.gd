extends "res://place.gd"
# Lock-on (user 2026-12-22): while L2 (Shift) is held near an enemy Nigel stays turned to one enemy and moves around it, the camera keeps both
# in view, Friday hovers over it. Right stick to the side (Tab) = the next enemy on that side. TOGGLE for a later option:
# press once on, once off. A scene names its enemies in _targets() (dictionaries with pos, height).
const TOGGLE := false
const REACH := 190.0                  # game units: as far as an enemy can be locked, let go at 1.35 x
const PACE := 0.86                    # part of the running speed while locked, towards and away
const SIDE := 0.58                    # the same for sidesteps
const OVER := 12.0                    # Friday above the enemy's top
const SHOULDER := 26.0                # degrees the camera may stand beside the line Nigel - enemy

var lock := {}                        # the enemy, {} = none
var lock_held := false
var lock_mix := 0.0                   # 0 free camera .. 1 fight camera
var lock_at := Vector3.ZERO           # last place of the enemy, the camera leaves it softly
var lock_flick := false
var lock_since := 999                 # passes without a lock, Friday goes home after a while
var lock_called := false              # Friday is out because of the lock
var legs := 0.0                       # turn of the legs against the upper body
var backing := false
var mark: Node3D
var mark_mat: StandardMaterial3D
var mark_pos := Vector3.ZERO
var mark_for := {}
var mark_there := false
var lock_script := PackedStringArray()     # test aid LANDSTALKER_GODOT_LOCK="from:to" (passes)

func _targets() -> Array:
	return []

func _fighting() -> bool:
	return not lock.is_empty()

func _lock_button() -> bool:
	if testing:
		return lock_script.size() == 2 and pass_no >= int(lock_script[0]) and pass_no < int(lock_script[1])
	# L2 is lock and zoom (user: only L2 / R2 zoom): what a press means depends on an enemy being in reach when it starts
	if Input.get_joy_axis(0, JOY_AXIS_TRIGGER_LEFT) < 0.3:
		l2_role = ""
	elif l2_role == "":
		l2_role = "zoom" if _choose(pos, REACH).is_empty() else "lock"
	return Input.is_key_pressed(KEY_SHIFT) or l2_role == "lock"

var l2_role := ""
var r2_down := false
var r2_way := -1.0
func _zoom() -> float:
	var r2 := Input.get_joy_axis(0, JOY_AXIS_TRIGGER_RIGHT)
	var near := not _choose(pos, REACH).is_empty()
	if r2 > 0.3 and not r2_down:
		r2_way = -r2_way if near else 1.0                # near enemies L2 is taken: every press of R2 turns the direction
	r2_down = r2 > 0.15
	return r2 * r2_way - (Input.get_joy_axis(0, JOY_AXIS_TRIGGER_LEFT) if l2_role == "zoom" else 0.0)

func _flat(d: Dictionary) -> Vector2:
	return Vector2(d.pos.x - pos.x, d.pos.y - pos.y)

func _choose(from: Vector3, reach: float) -> Dictionary:
	# near and ahead (of Nigel or of the camera) wins
	var best := INF
	var who := {}
	var a := deg_to_rad(yaw)
	for d in _targets():
		var to := Vector2(d.pos.x - from.x, d.pos.y - from.y)
		if to.length() > reach:
			continue
		var dir := atan2(to.x, to.y)
		var side := minf(absf(angle_difference(facing, dir)), absf(angle_difference(atan2(-sin(a), -cos(a)), dir)))
		var score := to.length() * (1.0 + side * 0.8)
		if score < best:
			best = score
			who = d
	return who

func _next_target(right: bool) -> void:
	# the neighbour seen on that side of the present one
	var best := INF
	var who := {}
	var here := atan2(_flat(lock).x, _flat(lock).y)
	for d in _targets():
		if is_same(d, lock) or _flat(d).length() > REACH:
			continue
		var turn := angle_difference(here, atan2(_flat(d).x, _flat(d).y))     # positive = to the left on the screen
		if (turn < 0.0) != right:
			continue
		if absf(turn) < best:
			best = absf(turn)
			who = d
	if not who.is_empty():
		lock = who

func _update_lock() -> void:
	var held := _lock_button()
	var fresh := held and not lock_held
	lock_held = held
	var alive := false
	for d in _targets():
		alive = alive or is_same(d, lock)
	if not lock.is_empty():
		if (TOGGLE and fresh) or (not TOGGLE and not held) or _flat(lock).length() > REACH * 1.35:
			lock = {}
		elif not alive:
			lock = _choose(lock.pos, REACH * 0.8)      # beaten: on to the next one
	elif fresh:
		lock = _choose(pos, REACH)
	if not lock.is_empty():
		var flick := 0.0 if testing else Input.get_joy_axis(0, JOY_AXIS_RIGHT_X)
		if not testing and Input.is_key_pressed(KEY_TAB):
			flick = 1.0
		if absf(flick) > 0.6 and not lock_flick:
			_next_target(flick > 0.0)
		lock_flick = absf(flick) > 0.35
		lock_at = lock.pos
		lock_since = 0
		if fly_mode == "" and flyer != null:
			_call_friday()
			lock_called = true
	else:
		lock_since += 1
		if fly_mode == "":
			lock_called = false
		elif lock_called and lock_since > 75 and fly_mode == "hover":
			_call_friday()                              # home into the pack
			lock_called = false

func _physics_process(dt: float) -> void:
	_update_lock()
	_update_sword()
	super(dt)
	_update_mark()

func _stick() -> Vector2:
	return _guide(super())

func _guide(mv: Vector2) -> Vector2:
	if lock.is_empty() or walk_left > 0:
		return mv
	# up = towards the enemy, sideways = around it; the camera follows, so on the screen it stays the same
	return _screen_terms(_around(mv))

func _around(mv: Vector2) -> Vector2:
	# stick -> direction on the map, seen from the enemy
	var to := _flat(lock)
	if to.length() < 1.0:
		return Vector2.ZERO
	var ahead := to.normalized()
	var right := Vector2(-ahead.y, ahead.x)
	var step := ahead * -mv.y * PACE + right * mv.x * SIDE
	if to.length() < 20.0 and mv.y < 0.0:
		step -= ahead * -mv.y * PACE                   # not into it
	step += ahead * absf(mv.x) * SIDE * SIDE * SPEED / (2.0 * to.length())     # a straight step leads off the circle
	return step

func _screen_terms(w: Vector2) -> Vector2:
	var a := deg_to_rad(yaw)
	return Vector2(w.dot(Vector2(cos(a), -sin(a))), -w.dot(Vector2(-sin(a), -cos(a))))

func _pose_hero() -> void:
	# He looks at the enemy. Sideways = real sidesteps (_sidestep, user 2026-12-22: not the running legs turned aside);
	# otherwise his way goes into the running legs, more than 100 degrees off the stride runs backwards.
	var want := 0.0
	var aside := 0.0                      # -1 .. 1: to his right .. left, 0 = no sidestep
	var pace := 0.0
	backing = false
	if not lock.is_empty() and leaving == "":
		var to := _flat(lock)
		var way := Vector2(pos.x - prev_pos.x, pos.y - prev_pos.y)
		facing = atan2(to.x, to.y)
		if clip in ["Run", "Walk"] and way.length() > 0.1:
			want = angle_difference(facing, atan2(way.x, way.y))
			pace = way.length()
			aside = signf(want) * smoothstep(0.62, 0.85, absf(sin(want)))
			if absf(want) > deg_to_rad(100.0) and absf(aside) < 0.5:
				backing = true
				want = angle_difference(PI, want)
			if absf(aside) >= 0.5:
				want = 0.0
		if backing:
			hero_ap.speed_scale *= -1.0
	legs = lerp_angle(legs, clampf(want, deg_to_rad(-60.0), deg_to_rad(60.0)), 0.22)
	super()
	if absf(legs) > 0.01:
		var hips := skel.find_bone("Hips")
		var body := skel.find_bone("Body")
		var h := skel.get_bone_pose_rotation(hips)
		var b := skel.get_bone_pose_rotation(body)
		var turned := Quaternion(Vector3.UP, legs) * h
		skel.set_bone_pose_rotation(hips, turned)
		skel.set_bone_pose_rotation(body, turned.inverse() * Quaternion(Vector3.UP, legs * 0.18) * h * b)
	_sidestep(aside, pace)
	_ready_sword()

# ---- the sword stays out ------------------------------------------------------------------------------------------------------
# User 2026-12-22: in a fight he does not put it away. On the way back into the scabbard the clip Slash passes a guard, the
# point towards the enemy (pass READY): that is the pose he keeps. Drawing = the way there backwards, putting away = the
# rest of the clip as before. The blade lies in the hand the same way in every pass of the three cuts (GRIP, measured).
const READY := 30.8
const GRASP := 47.0                   # from here on the clip has the blade in the scabbard
const AWAY_AFTER := 45                # passes without a lock before he puts it away
const HOLD := {"Slash": 33.0, "SlashBack": 29.0, "SlashDown": 36.0}      # here a cut ends in the guard instead of sheathing
const GRIP_AT := Vector3(1.05, 1.55, -0.30)
const GRIP_TURN := Quaternion(0.157603, 0.776043, -0.609692, 0.034561)
var sword := ""                       # "" in the scabbard, "draw", "ready"
var sword_f := 0.0
var sword_w := 0.0
var sword_away := false               # the cut in progress is only the putting away

func _draw_from() -> float:
	return 3.0 if sword == "ready" or (sword == "draw" and sword_f < 40.0) else 0.0

func _update_sword() -> void:
	if not hero_ap or not hero_ap.has_animation("SlashDown"):
		return
	var on := not lock.is_empty()
	if sword_away and (cut != "Slash" or cut_f < READY - 1.0):
		sword_away = false                              # finished, or he strikes again
	if on and sword_away and cut_f < GRASP - 2.0:
		sword_away = false                              # still in his hand
		cut = ""
		sword = "ready"
	if on and sword == "" and not sword_away:
		if cut == "":
			sword = "draw"
			sword_f = 58.0
			sword_w = 0.0
		else:
			sword = "ready"                             # struck first, locked afterwards
			sword_w = 0.0
	if sword == "draw":
		sword_f = maxf(READY, sword_f - 2.3)
		if cut != "" or sword_f <= READY:
			sword = "ready"
	if sword == "ready" and cut != "" and not cut_queued and cut_f >= HOLD[cut]:
		cut = ""
	if sword == "ready" and cut == "" and lock_since > AWAY_AFTER and grounded:
		sword = ""
		sword_away = true
		cut = "Slash"                                   # the last part of the clip, no stroke and no sound
		cut_f = READY
		cut_queued = false
		ease_n = 0

func _ready_sword() -> void:
	if sword == "":
		sword_w = 0.0
		return
	var f := sword_f if sword == "draw" else READY
	if cut != "" and cut_f < CUTS[cut]["lock"] + 1.0:
		sword_w = 0.0                                   # the stroke has the arms
		return
	sword_w = move_toward(sword_w, 1.0, 0.25 if sword == "draw" else 0.12)
	var w := smoothstep(0.0, 1.0, sword_w)
	var a := hero_ap.get_animation("Slash")
	var time := f / 60.0
	# near the scabbard the body has to stand as in the clip, else the hand misses the hilt
	var stoop := smoothstep(READY, READY + 8.0, f)
	for e in upper["Slash"]:
		var part := "" if e[1] == Animation.TYPE_BLEND_SHAPE else skel.get_bone_name(e[3])
		if part == "Blade" or part == "Sword" or part.begins_with("Friday"):
			continue
		var k := w * (stoop if part in ["Body", "Head", "Pack", "Fringe", "Nape"] else 1.0)
		if e[1] == Animation.TYPE_ROTATION_3D:
			skel.set_bone_pose_rotation(e[3], skel.get_bone_pose_rotation(e[3]).slerp(a.rotation_track_interpolate(e[0], time), k))
		elif e[1] == Animation.TYPE_POSITION_3D:
			skel.set_bone_pose_position(e[3], skel.get_bone_pose_position(e[3]).lerp(a.position_track_interpolate(e[0], time), k))
		else:
			e[2].set_blend_shape_value(e[3], lerpf(e[2].get_blend_shape_value(e[3]), a.blend_shape_track_interpolate(e[0], time), k))
	if f < GRASP:
		_hold_blade(1.0 if sword == "draw" or cut == "" else w)

func _hold_blade(w: float) -> void:
	var blade := skel.find_bone("Blade")
	var hand := skel.get_bone_global_pose(skel.find_bone("Hand.R"))
	var there := skel.get_bone_global_pose(skel.get_bone_parent(blade)).affine_inverse() * hand * Transform3D(Basis(GRIP_TURN), GRIP_AT)
	skel.set_bone_pose_position(blade, skel.get_bone_pose_position(blade).lerp(there.origin, w))
	skel.set_bone_pose_rotation(blade, skel.get_bone_pose_rotation(blade).slerp(there.basis.get_rotation_quaternion(), w))

# ---- sidesteps ---------------------------------------------------------------------------------------------------------------
# Low and square to the enemy: the leading foot steps out, the other one follows and never crosses it, a small hop between.
# Computed, no clip: the planted foot moves back exactly with the ground, the knees come from the leg lengths.
const STEP_REACH := 6.6               # units a planted foot passes under him
const STEP_HOME := 4.3                # each foot's own side of the middle
const STEP_DOWN := 0.44               # part of the cycle a foot is on the ground
const STEP_AFTER := 0.40              # the second foot lands this much later
const STEP_LIFT := 1.7
const STEP_LOW := 1.55                # how far he goes down
var step_w := 0.0                     # 0 clip .. 1 sidestep
var step_side := 1.0                  # +1 to his left (+x of the skeleton), -1 to his right
var step_u := 0.0                     # cycle
var guard := []                       # tracks of Stand above the hips
var rest_foot := {}

func _foot(u: float) -> Vector2:
	# x: way of the foot around its home, y: height
	u = fposmod(u, 1.0)
	if u < STEP_DOWN:
		return Vector2(STEP_REACH * (0.5 - u / STEP_DOWN), 0.0)
	var t := (u - STEP_DOWN) / (1.0 - STEP_DOWN)
	var k := STEP_REACH * (1.0 - STEP_DOWN) / STEP_DOWN       # leaves and meets the ground at the ground's speed
	var h00 := (1.0 + 2.0 * t) * (1.0 - t) * (1.0 - t)
	var x := -0.5 * STEP_REACH * h00 + 0.5 * STEP_REACH * (1.0 - h00) - k * t * (1.0 - t) * (1.0 - 2.0 * t)
	return Vector2(x, STEP_LIFT * pow(sin(PI * t), 1.3))

func _turn_to(bone: int, global: Quaternion, parent: Quaternion, w: float) -> void:
	skel.set_bone_pose_rotation(bone, skel.get_bone_pose_rotation(bone).slerp((parent.inverse() * global).normalized(), w))

func _sidestep(aside: float, pace: float) -> void:
	if absf(aside) >= 0.5:
		if signf(aside) != step_side and step_w < 0.2:
			step_side = signf(aside)
			step_u = 0.0
		elif signf(aside) != step_side:       # turns round: down to the clip's legs first, then the other way
			aside = 0.0
	step_w = move_toward(step_w, 1.0 if absf(aside) >= 0.5 else 0.0, 0.14)
	if step_w <= 0.0:
		return
	step_u = fposmod(step_u + maxf(pace, 0.5) * STEP_DOWN / STEP_REACH, 1.0)
	var w := smoothstep(0.0, 1.0, step_w)
	if guard.is_empty():
		var a := hero_ap.get_animation("Stand")
		for t in a.get_track_count():
			var part := a.track_get_path(t).get_concatenated_subnames()
			var above := part in ["Body", "Head"] or part.begins_with("Upper arm") or part.begins_with("Forearm") or part.begins_with("Hand")
			if above and a.track_get_type(t) == Animation.TYPE_ROTATION_3D and skel.find_bone(part) >= 0:
				guard.append([t, skel.find_bone(part)])
		for n in [".L", ".R"]:
			rest_foot[n] = skel.get_bone_global_rest(skel.find_bone("Boot" + n))
	# hips: low, lowest when the leading foot takes the weight, a little ahead of the feet
	var hips := skel.find_bone("Hips")
	var low := STEP_LOW + 0.55 * cos(TAU * (step_u - 0.16))
	var hip_at := skel.get_bone_rest(hips).origin + Vector3(step_side * 0.35 * sin(TAU * (step_u - 0.05)), -low, 0.0)
	skel.set_bone_pose_position(hips, skel.get_bone_pose_position(hips).lerp(hip_at, w))
	var hip_rot := (Quaternion(Vector3.UP, step_side * 0.14) * Quaternion(Vector3.BACK, -step_side * 0.05) * skel.get_bone_rest(hips).basis.get_rotation_quaternion()).normalized()
	skel.set_bone_pose_rotation(hips, skel.get_bone_pose_rotation(hips).slerp(hip_rot, w))
	# upper body: the arms of Stand, lifted into a guard; not while a sword clip still runs on them
	if cut == "":
		var a := hero_ap.get_animation("Stand")
		for e in guard:
			skel.set_bone_pose_rotation(e[1], skel.get_bone_pose_rotation(e[1]).slerp(a.rotation_track_interpolate(e[0], 0.0), w))
		var bob := 0.05 * sin(TAU * (step_u - 0.10))
		var hq := skel.get_bone_global_pose(hips).basis.get_rotation_quaternion()
		var body := skel.find_bone("Body")
		var bq := skel.get_bone_global_pose(body).basis.get_rotation_quaternion()
		_turn_to(body, Quaternion(Vector3.UP, -step_side * 0.10) * Quaternion(Vector3.RIGHT, 0.10) * bq, hq, w)
		for n in [[".L", 1.0], [".R", -1.0]]:
			var up := skel.find_bone("Upper arm" + n[0])
			var fore := skel.find_bone("Forearm" + n[0])
			var pq := skel.get_bone_global_pose(body).basis.get_rotation_quaternion()
			var uq := skel.get_bone_global_pose(up).basis.get_rotation_quaternion()
			_turn_to(up, Quaternion(Vector3.BACK, n[1] * (0.30 + bob)) * Quaternion(Vector3.RIGHT, 0.12) * uq, pq, w)
			uq = skel.get_bone_global_pose(up).basis.get_rotation_quaternion()
			var fq := skel.get_bone_global_pose(fore).basis.get_rotation_quaternion()
			_turn_to(fore, Quaternion(Vector3.RIGHT, -1.05 - bob) * fq, uq, w)
	# legs
	for n in [[".L", 1.0], [".R", -1.0]]:
		var leads: bool = n[1] == step_side
		var f := _foot(step_u - (0.0 if leads else STEP_AFTER))
		var rest: Transform3D = rest_foot[n[0]]
		var ankle := Vector3(n[1] * STEP_HOME + step_side * f.x, rest.origin.y + f.y, rest.origin.z + n[1] * 0.5)
		var thigh := skel.find_bone("Thigh" + n[0])
		var shin := skel.find_bone("Shin" + n[0])
		var boot := skel.find_bone("Boot" + n[0])
		var hip_g := skel.get_bone_global_pose(hips)
		var top := hip_g * skel.get_bone_pose_position(thigh)
		var l1 := skel.get_bone_pose_position(shin).length()
		var l2 := skel.get_bone_pose_position(boot).length()
		var line := ankle - top
		var far := clampf(line.length(), 1.0, (l1 + l2) * 0.995)
		line = line.normalized()
		ankle = top + line * far
		var pole := Vector3(n[1] * 0.28, 0.0, 1.0)
		pole = (pole - line * line.dot(pole)).normalized()
		var s := (far * far + l1 * l1 - l2 * l2) / (2.0 * far)
		var knee := top + line * s + pole * sqrt(maxf(0.0, l1 * l1 - s * s))
		var tq := skel.get_bone_global_rest(thigh).basis.get_rotation_quaternion()
		var sq := skel.get_bone_global_rest(shin).basis.get_rotation_quaternion()
		tq = Quaternion((tq * skel.get_bone_pose_position(shin)).normalized(), (knee - top).normalized()) * tq
		sq = Quaternion((sq * skel.get_bone_pose_position(boot)).normalized(), (ankle - knee).normalized()) * sq
		var air := f.y / STEP_LIFT
		var bq := Quaternion(Vector3.UP, n[1] * 0.20) * Quaternion(Vector3.BACK, -step_side * 0.16 * air) * Quaternion(Vector3.RIGHT, 0.22 * air) * rest.basis.get_rotation_quaternion()
		_turn_to(thigh, tq, hip_g.basis.get_rotation_quaternion(), w)
		_turn_to(shin, sq, tq, w)
		_turn_to(boot, bq, sq, w)

# ---- Friday and the light over the enemy ---------------------------------------------------------------------------------
func _hover_place() -> Vector3:
	if lock.is_empty():
		return super()
	var glide := Vector3(pos.x - prev_pos.x, 0, pos.y - prev_pos.y) * 9.0     # massan.gd looks ahead for Nigel's own way, not wanted here
	return _above(lock) - glide

func _above(d: Dictionary) -> Vector3:
	return Vector3(d.pos.x - ORIGIN.x, FLOOR + d.pos.z * 0.6 + d.height + OVER, d.pos.y - ORIGIN.y)

func _setup_mark() -> void:
	# She needs two seconds out of the pack: until she is there a small light flies ahead and shows the choice at once.
	mark = Node3D.new()
	var ball := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = 1.3
	sm.height = 2.6
	ball.mesh = sm
	var core := StandardMaterial3D.new()
	core.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	core.albedo_color = Color(1.9, 1.7, 1.15)
	ball.material_override = core
	mark.add_child(ball)
	var halo := MeshInstance3D.new()
	var qm := QuadMesh.new()
	qm.size = Vector2(15, 15)
	halo.mesh = qm
	mark_mat = StandardMaterial3D.new()
	mark_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mark_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mark_mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mark_mat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	mark_mat.billboard_keep_scale = true               # else 15 units become 15 metres
	var tex := GradientTexture2D.new()
	var g := Gradient.new()
	g.set_color(0, Color(1.0, 0.86, 0.5, 0.75))
	g.set_color(1, Color(1.0, 0.6, 0.35, 0.0))
	tex.gradient = g
	tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.5)
	tex.fill_to = Vector2(1.0, 0.5)
	mark_mat.albedo_texture = tex
	halo.material_override = mark_mat
	mark.add_child(halo)
	for m in [ball, halo]:
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mark.visible = false
	world.add_child(mark)
	lock_script = OS.get_environment("LANDSTALKER_GODOT_LOCK").split(":", false)

func _update_mark() -> void:
	if mark == null:
		_setup_mark()
	var home := Vector3(pos.x - ORIGIN.x, FLOOR + pos.z + 24.0, pos.y - ORIGIN.y)
	if lock.is_empty():
		mark.visible = false
		mark_pos = home
		return
	var goal := _above(lock) - Vector3(0, 7.0, 0)
	mark_pos = mark_pos.lerp(goal, 0.28)
	mark.position = mark_pos + Vector3(0, sin(pass_no * 0.09) * 1.2, 0)
	if fly_mode != "hover" or not is_same(lock, mark_for):
		mark_there = false
		mark_for = lock
	if fly_mode == "hover" and fly_pos.distance_to(_above(lock)) < 14.0:
		mark_there = true                              # she has arrived, the light is not needed any more for this one
	mark.visible = not mark_there

# ---- camera --------------------------------------------------------------------------------------------------------------
func _hero_point() -> Vector3:
	var p := super()
	var e := Vector3(lock_at.x - ORIGIN.x, FLOOR + 10.0 + cam_z, lock_at.y - ORIGIN.y) / CELL
	return p.lerp(e, 0.40 * smoothstep(0.0, 1.0, lock_mix))

func _process(dt: float) -> void:
	var held := yaw
	super(dt)
	lock_mix = move_toward(lock_mix, 0.0 if lock.is_empty() else 1.0, dt * 3.0)
	if lock_mix <= 0.0:
		return
	if not lock.is_empty():
		yaw = held                                     # the right stick chooses enemies now
		var line := rad_to_deg(atan2(-_flat(lock).x, -_flat(lock).y))
		var off := wrapf(yaw - line, -180.0, 180.0)
		var goal := line + clampf(off, -SHOULDER, SHOULDER)
		yaw += wrapf(goal - yaw, -180.0, 180.0) * (1.0 - exp(-dt * 5.0))
	var keep := dist
	var apart := Vector2(lock_at.x - pos.x, lock_at.y - pos.y).length() / CELL
	dist = lerpf(dist, maxf(dist, 7.5 + apart * 0.75), smoothstep(0.0, 1.0, lock_mix))
	_update_camera()
	dist = keep

func _solid(_p: Vector3) -> bool:     # game units, height map axes: is this place inside a rock?
	return false

var cam_room := 99.0                  # free way behind the target, opens slowly, closes at once
func _update_camera() -> void:
	# the camera stays on this side of a rock face
	var b := Basis.from_euler(Vector3(deg_to_rad(clampf(pitch, -80.0, -8.0)), deg_to_rad(yaw), 0))
	var free := 99.0
	for i in range(1, 25):
		var far := dist * i / 24.0
		var p := (target + b * Vector3(0, 0, far + 0.6)) * CELL
		if _solid(Vector3(p.x + ORIGIN.x, p.z + ORIGIN.y, p.y - FLOOR)):
			free = maxf(far - 0.3, 3.0)
			break
	cam_room = minf(free, lerpf(cam_room, free, 0.06))
	var keep := dist
	dist = minf(dist, cam_room)
	super()
	dist = keep
