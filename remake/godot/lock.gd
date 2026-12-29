extends "res://acts.gd"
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
	return Input.is_key_pressed(KEY_SHIFT) or Pad.axis(JOY_AXIS_TRIGGER_LEFT) > 0.3      # L2 only locks, the zoom is on L1 / R1 (user 2026-12-22)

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
		var flick := 0.0 if testing else Pad.axis(JOY_AXIS_RIGHT_X)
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
	_update_stab()
	_update_dodge()
	super(dt)
	_update_mark()

func _stick() -> Vector2:
	return _guide(super())

func _buttons() -> Array:
	var b := super()
	return [false, false, b[2]] if _flipping() and not feel.early else b

func _busy() -> bool:
	return _flipping()

func _cut_goal() -> Vector2:
	return Vector2.ZERO if lock.is_empty() else _flat(lock)

# Right stick pressed (R3) = the whole fight feel on / off, left stick pressed (L3) = shaking of the camera / camera and pad / off, keys 1 .. 6 = its parts (massan.gd `feel`)
const PARTS := ["hit", "early", "step", "dodge", "run", "narrow"]
func _unhandled_input(ev: InputEvent) -> void:
	super(ev)
	if testing:
		return
	if ev is InputEventJoypadButton and Pad.mine(ev) and ev.pressed:
		if ev.button_index == JOY_BUTTON_RIGHT_STICK:
			var on := not PARTS.any(func(k): return feel[k])
			for k in PARTS:
				feel[k] = on
		elif ev.button_index == JOY_BUTTON_LEFT_STICK:
			if not feel.shake:
				feel.shake = true
				feel.rumble = false
			elif not feel.rumble:
				feel.rumble = true
			else:
				feel.shake = false
				feel.rumble = false
	elif ev is InputEventKey and ev.pressed and not ev.echo and ev.keycode >= KEY_1 and ev.keycode <= KEY_6:
		var k: String = PARTS[ev.keycode - KEY_1]
		feel[k] = not feel[k]
	else:
		return
	if (ev is InputEventJoypadButton and Pad.mine(ev) and ev.button_index in [JOY_BUTTON_RIGHT_STICK, JOY_BUTTON_LEFT_STICK]) or ev is InputEventKey:
		if help and not help.visible:
			_say(_feel_line().split("   keys")[0].strip_edges().replace("R3 (press right stick): ", "").replace("L3 (left stick): ", ""))

var note: Label                       # a short word when a switch was used while the help is hidden
var note_left := 0.0
func _say(text: String) -> void:
	if note == null:
		note = Label.new()
		note.position = Vector2(24, 116)      # below the sword gauge (hud.gd), with two rows of hearts too
		note.add_theme_font_size_override("font_size", 20)
		note.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.7))
		note.add_theme_constant_override("outline_size", 6)
		var cl := CanvasLayer.new()
		add_child(cl)
		cl.add_child(note)
	note.text = text
	note_left = 2.0

func _feel_line() -> String:
	var on := PARTS.filter(func(k): return feel[k])
	var what := "NEW" if on.size() == PARTS.size() else "OLD" if on.is_empty() else ", ".join(on)
	return "\nR3 (press right stick): fight feel %s   L3 (left stick): shaking %s   keys 1-6: hit, early press, step, dodge, run, narrow escape" % [what, "off" if not feel.shake else "camera + pad" if feel.rumble else "camera"]

func _update_label() -> void:
	super()
	if label != null and label.text != "":
		label.text += _feel_line()

# the step into strokes 1 and 2: the clip has both feet planted, so the front one is lifted along and the rear one stays behind, then follows
const TRAIL := 5.0                    # units the rear foot can stay behind
func _step_feet() -> void:
	if cut not in ["Slash", "SlashBack"] or clip != cut or step_len < 1.5 or cut_f > step_span.y + 7.0:
		return
	var done := _step_done(cut_f)
	var after := smoothstep(step_span.y, step_span.y + 6.0, cut_f)
	var size := minf(1.0, step_len / 8.0)
	var part := clampf((cut_f - step_span.x) / (step_span.y - step_span.x), 0.0, 1.0)
	for n in [[".L", 1.0], [".R", -1.0]]:
		var g := skel.get_bone_global_pose(skel.find_bone("Boot" + n[0]))
		var at := g.origin
		if n[1] > 0.0:
			at.y += 2.4 * size * sin(PI * part)
		else:
			at.z -= minf(step_len * done, TRAIL) * (1.0 - after)
			at.y += 1.3 * size * sin(PI * after)
		_leg(n[0], at, Vector3(n[1] * 0.25, 0.0, 1.0), g.basis.get_rotation_quaternion(), 0.0, 1.0)

func _guide(mv: Vector2) -> Vector2:
	raw_stick = mv
	if _flipping():
		return Vector2.ZERO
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
	_step_feet()
	_sidestep(aside, pace)
	_ready_sword()
	_pose_stab()
	_pose_flip()
	_pose_roll()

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
		var air := f.y / STEP_LIFT
		var bq := Quaternion(Vector3.UP, n[1] * 0.20) * Quaternion(Vector3.BACK, -step_side * 0.16 * air) * Quaternion(Vector3.RIGHT, 0.22 * air) * rest.basis.get_rotation_quaternion()
		_leg(n[0], ankle, Vector3(n[1] * 0.28, 0.0, 1.0), bq, 0.0, w)

func _leg(side: String, ankle: Vector3, pole: Vector3, boot_turn: Quaternion, hangs: float, w: float) -> void:
	# thigh and shin so that the ankle is at `ankle` (skeleton space), the knee towards `pole`.
	# hangs: 0 = the boot has the direction boot_turn, 1 = it keeps boot_turn relative to the shin.
	var thigh := skel.find_bone("Thigh" + side)
	var shin := skel.find_bone("Shin" + side)
	var boot := skel.find_bone("Boot" + side)
	var hip_g := skel.get_bone_global_pose(skel.find_bone("Hips"))
	var top := hip_g * skel.get_bone_pose_position(thigh)
	var l1 := skel.get_bone_pose_position(shin).length()
	var l2 := skel.get_bone_pose_position(boot).length()
	var line := ankle - top
	var far := clampf(line.length(), absf(l1 - l2) + 2.0, (l1 + l2) * 0.995)
	line = line.normalized()
	ankle = top + line * far
	pole = (pole - line * line.dot(pole)).normalized()
	var s := (far * far + l1 * l1 - l2 * l2) / (2.0 * far)
	var knee := top + line * s + pole * sqrt(maxf(0.0, l1 * l1 - s * s))
	# turned with the hips first, so an upside down leg does not twist
	var rest_hips := skel.get_bone_global_rest(skel.find_bone("Hips")).basis.get_rotation_quaternion()
	var turn := hip_g.basis.get_rotation_quaternion() * rest_hips.inverse()
	var tq := turn * skel.get_bone_global_rest(thigh).basis.get_rotation_quaternion()
	var sq := turn * skel.get_bone_global_rest(shin).basis.get_rotation_quaternion()
	var rel := skel.get_bone_global_rest(shin).basis.get_rotation_quaternion()
	tq = Quaternion((tq * skel.get_bone_pose_position(shin)).normalized(), (knee - top).normalized()) * tq
	sq = Quaternion((sq * skel.get_bone_pose_position(boot)).normalized(), (ankle - knee).normalized()) * sq
	var bq := boot_turn
	if hangs > 0.0:
		bq = bq.slerp((sq * rel.inverse() * boot_turn).normalized(), hangs)
	_turn_to(thigh, tq, hip_g.basis.get_rotation_quaternion(), w)
	_turn_to(shin, sq, tq, w)
	_turn_to(boot, bq, sq, w)

# ---- somersault backwards ------------------------------------------------------------------------------------------------------
# B (C) while locked with the stick back, not in neutral (user 2026-12-22). Computed like the sidesteps: a table of key poses, the feet stay
# planted until the take-off and from the landing on. The game moves him back, the height is only in the picture.
const FLIP_UP := 7.0                  # take-off
const FLIP_DOWN := 32.0               # the feet are back on the ground
const FLIP_END := 45.0
const FLIP_FREE := 38.0               # from here on he may act again
const FLIP_WAY := 44.0                # units back
const FLIP_HIGH := 17.0               # top of the arc
const FLIP_SAFE := Vector2(2.0, 30.0) # nothing hurts him between these passes
const FLIP_KEYS := {   # pass, value; angles in degrees, forward positive
	"turn": [[0, 0], [5, 6], [7, -10], [11, -62], [16, -150], [21, -238], [26, -313], [30, -350], [32, -360], [45, -360]],
	"dip": [[0, 0], [4, -3.7], [7, 0.9], [11, 0], [28, 0], [32, -0.6], [36, -4.0], [45, 0]],
	"lean": [[0, 6], [4.5, 30], [7, -6], [10, -12], [16, 24], [21, 26], [27, 8], [32, 14], [36, 27], [45, 6]],
	"head": [[0, 0], [4.5, -14], [8, -22], [14, 8], [21, 14], [26, -14], [31, -8], [36, -16], [45, 0]],
	"leg": [[0, 1], [7, 1.0], [10, 0.92], [15, 0.52], [21, 0.50], [26, 0.74], [31, 0.93], [45, 0.93]],       # length hip - ankle
	"swing": [[0, 0], [7, -6], [10, 12], [15, 74], [21, 80], [26, 48], [31, 10], [45, 0]],                   # legs before the body
	"arm": [[0, -18], [3.5, 34], [8, -118], [11, -140], [16, -70], [21, -52], [26, -64], [32, -34], [36, -12], [45, -18]],
	"elbow": [[0, -50], [4.5, -28], [8, -26], [12, -44], [17, -86], [22, -84], [28, -48], [34, -44], [45, -50]],
	"spread": [[0, 14], [4.5, 22], [8, 16], [15, 20], [21, 26], [27, 46], [33, 42], [45, 14]]}
var flip_f := -1.0
var flip_dir := Vector2.ZERO
var flip_wish := 0                    # passes the button press is still remembered
var dodge_held := false
var flip_rest := 0

func _dodged() -> void:               # training.gd: a roll or somersault begins here
	pass

func _untouchable() -> bool:
	return (flip_f >= FLIP_SAFE.x and flip_f <= FLIP_SAFE.y) or (roll_f >= ROLL_SAFE.x and roll_f <= ROLL_SAFE.y)

func _flipping() -> bool:
	return (stab_f >= 0.0 and stab_f < STAB_FREE) or (flip_f >= 0.0 and flip_f < FLIP_FREE) or (roll_f >= 0.0 and roll_f < ROLL_FREE)

func _curve(name: String, t: float, keys := FLIP_KEYS) -> float:
	# smooth through the keys, flat where they turn round
	var k: Array = keys[name]
	if t <= k[0][0]: return k[0][1]
	if t >= k[-1][0]: return k[-1][1]
	var i := 0
	while k[i + 1][0] < t: i += 1
	var slope := func(j: int) -> float:
		if j <= 0 or j >= k.size() - 1: return 0.0
		var a: float = float(k[j][1] - k[j - 1][1]) / (k[j][0] - k[j - 1][0])
		var b: float = float(k[j + 1][1] - k[j][1]) / (k[j + 1][0] - k[j][0])
		return 0.0 if a * b <= 0.0 else 2.0 * a * b / (a + b)
	var h: float = k[i + 1][0] - k[i][0]
	return hermite(k[i][1], slope.call(i) * h, k[i + 1][1], slope.call(i + 1) * h, (t - k[i][0]) / h)

func hermite(a: float, ma: float, b: float, mb: float, x: float) -> float:
	return a * (1.0 + 2.0 * x) * (1.0 - x) * (1.0 - x) + ma * x * (1.0 - x) * (1.0 - x) + b * x * x * (3.0 - 2.0 * x) + mb * x * x * (x - 1.0)

const FREE_AFTER := {"Slash": 12.0, "SlashBack": 10.0, "SlashDown": 20.0}      # the stroke has hit (STROKES in training.gd: `at` + 4)

func _update_dodge() -> void:
	var held := Input.is_key_pressed(KEY_C) or Pad.pressed(JOY_BUTTON_B)
	if testing:
		held = not script_steps.is_empty() and script_steps[0][3] == 5      # button 5 of the input script
	if held and not dodge_held:
		flip_wish = 12 if feel.early else 9
	dodge_held = held
	flip_wish = maxi(0, flip_wish - 1)
	flip_rest = maxi(0, flip_rest - 1)
	if flip_f >= 0.0:
		flip_f += 1.0
		if flip_f > FLIP_END:
			flip_f = -1.0
		elif flip_f == FLIP_UP:
			if jump_sound: _play("jump")
		elif flip_f == FLIP_DOWN:
			_play("land")
			flip_rest = 10
	if flip_wish > 0 and flip_f < 0.0 and roll_f < 0.0 and air_f < 0.0 and (stab_f < 0.0 or stab_f >= STAB_DODGE) and flip_rest == 0 and not lock.is_empty() and grounded and leaving == "" and walk_left == 0 and (cut == "" or cut_f >= (FREE_AFTER[cut] if feel.dodge else CUTS[cut]["lock"])):
		var mv: Vector2 = super._stick() if not testing else Vector2(script_steps[0][1], script_steps[0][2])
		if mv.y > 0.4 and mv.y >= absf(mv.x):            # only with the stick back (user); to the sides the roll will come here
			flip_wish = 0
			flip_f = 0.0
			_dodged()
			stab_f = -1.0
			flip_dir = -_flat(lock).normalized()
			vel = Vector2.ZERO
			cut = ""
			cut_queued = false
		elif absf(mv.x) > 0.4 and absf(mv.x) > absf(mv.y):
			flip_wish = 0
			roll_f = 0.0
			_dodged()
			stab_f = -1.0
			var ahead := _flat(lock).normalized()
			roll_dir = Vector2(-ahead.y, ahead.x) * signf(mv.x)
			vel = Vector2.ZERO
			roll_side = -signf(mv.x)                     # +1 = to his left (+x of the skeleton)
			cut = ""
			cut_queued = false
	if roll_f >= 0.0:
		roll_f += 1.0
		if roll_f > ROLL_END:
			roll_f = -1.0
		elif roll_f == 24.0:
			_play("land")
			flip_rest = 14
	if roll_f > 0.0:
		var v := roll_dir * (_curve("way", roll_f, ROLL_KEYS) - _curve("way", roll_f - 1.0, ROLL_KEYS))
		if _ground_at(pos.x + v.x, pos.y, pos.z, true) != null and _npc_at(pos.x + v.x, pos.y, pos.z, {}) == null: pos.x += v.x
		if _ground_at(pos.x, pos.y + v.y, pos.z, true) != null and _npc_at(pos.x, pos.y + v.y, pos.z, {}) == null: pos.y += v.y
	if flip_f > FLIP_UP - 1.0 and flip_f <= FLIP_DOWN:
		var v := flip_dir * FLIP_WAY / (FLIP_DOWN - FLIP_UP + 1.0)
		if _ground_at(pos.x + v.x, pos.y, pos.z, true) != null and _npc_at(pos.x + v.x, pos.y, pos.z, {}) == null: pos.x += v.x
		if _ground_at(pos.x, pos.y + v.y, pos.z, true) != null and _npc_at(pos.x, pos.y + v.y, pos.z, {}) == null: pos.y += v.y

func _pose_flip() -> void:
	if flip_f < 0.0:
		return
	var t := flip_f
	var w := smoothstep(0.0, 3.0, t) * (1.0 - smoothstep(FLIP_FREE, FLIP_END, t))
	var hips := skel.find_bone("Hips")
	var body := skel.find_bone("Body")
	var head := skel.find_bone("Head")
	var flight := clampf((t - FLIP_UP) / (FLIP_DOWN - FLIP_UP), 0.0, 1.0)
	var high := 4.0 * FLIP_HIGH * flight * (1.0 - flight)
	var air := smoothstep(FLIP_UP - 1.0, FLIP_UP + 2.0, t) * (1.0 - smoothstep(FLIP_DOWN - 3.0, FLIP_DOWN, t))
	# he turns about the middle of his weight, a little above the hips
	var turn := Quaternion(Vector3.RIGHT, deg_to_rad(_curve("turn", t)))
	var hip_rest := skel.get_bone_global_rest(hips)
	var over := Vector3(0, 3.6 * air, 0)
	var middle := hip_rest.origin + over + Vector3(0, _curve("dip", t) + high, 0)
	var hip_at := middle - turn * over
	var hip_rot := (turn * hip_rest.basis.get_rotation_quaternion()).normalized()
	skel.set_bone_pose_position(hips, skel.get_bone_pose_position(hips).lerp(hip_at, w))
	skel.set_bone_pose_rotation(hips, _long_way(skel.get_bone_pose_rotation(hips), hip_rot, w))
	var hq := skel.get_bone_global_pose(hips).basis.get_rotation_quaternion()
	var lean := turn * Quaternion(Vector3.RIGHT, deg_to_rad(_curve("lean", t)))
	_turn_to(body, (lean * skel.get_bone_global_rest(body).basis.get_rotation_quaternion()).normalized(), hq, w)
	var bq := skel.get_bone_global_pose(body).basis.get_rotation_quaternion()
	_turn_to(head, (lean * Quaternion(Vector3.RIGHT, deg_to_rad(_curve("head", t))) * skel.get_bone_global_rest(head).basis.get_rotation_quaternion()).normalized(), bq, w)
	for n in [[".L", 1.0], [".R", -1.0]]:
		var side: float = n[1]
		# arms: swing, tuck, open; the sword arm stays wider away from the body
		var up := skel.find_bone("Upper arm" + n[0])
		var fore := skel.find_bone("Forearm" + n[0])
		var blade := 1.0 if side < 0.0 and sword == "ready" else 0.0
		var spread := deg_to_rad(_curve("spread", t) + 24.0 * blade * air)
		var raise := deg_to_rad(_curve("arm", t) * (1.0 - 0.25 * blade * air))
		var uq := (lean * Quaternion(Vector3.BACK, side * spread) * Quaternion(Vector3.RIGHT, raise) * skel.get_bone_global_rest(up).basis.get_rotation_quaternion()).normalized()
		_turn_to(up, uq, bq, w)
		uq = skel.get_bone_global_pose(up).basis.get_rotation_quaternion()
		var fq := (lean * Quaternion(Vector3.BACK, side * spread) * Quaternion(Vector3.RIGHT, raise + deg_to_rad(_curve("elbow", t) * (1.0 - 0.45 * blade * air))) * skel.get_bone_global_rest(fore).basis.get_rotation_quaternion()).normalized()
		_turn_to(fore, fq, uq, w)
		_seat_elbow(n[0])
		# legs: planted, or drawn in and stretched out again in the space of the turning body
		var rest := skel.get_bone_global_rest(skel.find_bone("Boot" + n[0]))
		var thigh := skel.find_bone("Thigh" + n[0])
		var top := skel.get_bone_global_pose(hips) * skel.get_bone_pose_position(thigh)
		var length := skel.get_bone_pose_position(skel.find_bone("Shin" + n[0])).length() + skel.get_bone_pose_position(skel.find_bone("Boot" + n[0])).length()
		var swing := deg_to_rad(_curve("swing", t) + side * 5.0 * air)
		var free := top + turn * (Vector3(side * 0.05, -cos(swing), sin(swing)).normalized() * length * _curve("leg", t))
		var ground := Vector3(side * 3.0, rest.origin.y, rest.origin.z + side * 0.6)
		var planted := Quaternion(Vector3.UP, side * 0.16) * rest.basis.get_rotation_quaternion()
		var hanging := Quaternion(Vector3.RIGHT, 0.55) * rest.basis.get_rotation_quaternion()
		_leg(n[0], ground.lerp(free, air), (turn * Vector3(side * 0.22, 0.12, 1.0)), planted.slerp(hanging, air), air, w)
	if sword != "":
		_hold_blade(1.0)

# ---- roll to the side -----------------------------------------------------------------------------------------------------------
# B with the stick aside, only while locked (user 2026-12-22): he turns into the way, dives over the shoulder on that side, rolls
# as a ball and comes up looking at the enemy. Left and right are mirrored. ROLL_LIFT = height of the hips in every pass so that
# the lowest point of the real mesh lies on the ground (measured by baking it, without sword and scabbard).
const ROLL_END := 42.0
const ROLL_FREE := 31.0
const ROLL_SAFE := Vector2(2.0, 24.0)
const ROLL_KEYS := {
	"way": [[0, 0], [3, 1.5], [7, 11], [24, 47], [29, 51], [42, 51]],
	"yaw": [[0, 0], [4, 0.62], [8, 1], [22, 1], [31, 0.25], [37, 0], [42, 0]],                               # part of the way's direction
	"turn": [[0, 0], [4, 14], [7, 52], [11, 118], [16, 208], [21, 296], [25, 344], [28, 360], [42, 360]],
	"tilt": [[0, 0], [4, 8], [8, 40], [11, 56], [15, 48], [21, 16], [26, 0], [42, 0]],                                 # onto the shoulder
	"lean": [[0, 6], [4, 34], [8, 54], [12, 56], [19, 50], [24, 36], [30, 18], [42, 6]],
	"head": [[0, 0], [4, 8], [8, 40], [12, 50], [17, 46], [22, 14], [27, -10], [42, 0]],
	"tuck": [[0, 0], [5, 6], [9, 26], [15, 24], [22, 0], [42, 0]],                                          # head away from that shoulder
	"leg": [[0, 1], [5, 1.0], [8, 0.84], [11, 0.52], [13, 0.42], [19, 0.42], [23, 0.62], [42, 0.9]],
	"swing": [[0, 0], [5, -18], [8, -14], [12, 30], [15, 46], [19, 58], [24, 62], [30, 20], [42, 0]],
	"arm": [[0, -18], [4, -48], [8, -112], [12, -78], [20, -62], [26, -46], [42, -18]],
	"elbow": [[0, -50], [4, -34], [8, -30], [12, -84], [20, -90], [27, -60], [42, -50]],
	"spread": [[0, 14], [5, 12], [12, 18], [22, 22], [28, 26], [42, 14]]}
const ROLL_LIFT := [12.95, 12.6, 11.8, 10.8, 10.0, 9.9, 10.4, 11.2, 12.1, 12.6, 12.7, 12.5, 12.0, 11.1, 9.7, 8.3, 7.4, 6.3, 5.5, 4.6, 3.7,
	3.5, 3.6, 4.2, 5.3, 6.7, 8.1, 9.3, 10.2, 10.9, 11.4, 11.8, 12.1, 12.35, 12.55, 12.7, 12.8, 12.9, 12.95]
var roll_f := -1.0
var roll_dir := Vector2.ZERO
var roll_side := 1.0

func _pose_roll() -> void:
	if roll_f < 0.0:
		return
	var t := roll_f
	var k := ROLL_KEYS
	var w := smoothstep(0.0, 3.0, t) * (1.0 - smoothstep(ROLL_FREE, ROLL_END, t))
	var hips := skel.find_bone("Hips")
	var body := skel.find_bone("Body")
	var head := skel.find_bone("Head")
	var yaw_now := angle_difference(facing, atan2(roll_dir.x, roll_dir.y)) * _curve("yaw", t, k)
	var ball := smoothstep(5.0, 9.0, t) * (1.0 - smoothstep(20.0, 24.0, t))      # 0 standing .. 1 rolled up
	var turn := Quaternion(Vector3.UP, yaw_now) * Quaternion(Vector3.BACK, -roll_side * deg_to_rad(_curve("tilt", t, k))) * Quaternion(Vector3.RIGHT, deg_to_rad(_curve("turn", t, k)))
	turn = turn.normalized()
	var hip_rest := skel.get_bone_global_rest(hips)
	var table: Array = ROLL_LIFT
	var high := hip_rest.origin.y
	if not table.is_empty():
		var i := clampi(floori(t), 0, table.size() - 1)
		high = lerpf(table[i], table[mini(i + 1, table.size() - 1)], t - floorf(t))
	high -= (0.5 if roll_side > 0.0 else 0.1) * smoothstep(11.0, 14.0, t) * (1.0 - smoothstep(16.0, 19.0, t))      # the two sides differ a little (measured)
	var hip_at := Vector3(hip_rest.origin.x, high, hip_rest.origin.z)
	skel.set_bone_pose_position(hips, skel.get_bone_pose_position(hips).lerp(hip_at, w))
	skel.set_bone_pose_rotation(hips, _long_way(skel.get_bone_pose_rotation(hips), (turn * hip_rest.basis.get_rotation_quaternion()).normalized(), w))
	var hq := skel.get_bone_global_pose(hips).basis.get_rotation_quaternion()
	var lean := (turn * Quaternion(Vector3.RIGHT, deg_to_rad(_curve("lean", t, k)))).normalized()
	_turn_to(body, (lean * skel.get_bone_global_rest(body).basis.get_rotation_quaternion()).normalized(), hq, w)
	var bq := skel.get_bone_global_pose(body).basis.get_rotation_quaternion()
	_turn_to(head, (lean * Quaternion(Vector3.BACK, roll_side * deg_to_rad(_curve("tuck", t, k))) * Quaternion(Vector3.RIGHT, deg_to_rad(_curve("head", t, k))) * skel.get_bone_global_rest(head).basis.get_rotation_quaternion()).normalized(), bq, w)
	for n in [[".L", 1.0], [".R", -1.0]]:
		var side: float = n[1]
		var up := skel.find_bone("Upper arm" + n[0])
		var fore := skel.find_bone("Forearm" + n[0])
		var spread := deg_to_rad(_curve("spread", t, k))
		var raise := deg_to_rad(_curve("arm", t, k))
		_turn_to(up, (lean * Quaternion(Vector3.BACK, side * spread) * Quaternion(Vector3.RIGHT, raise) * skel.get_bone_global_rest(up).basis.get_rotation_quaternion()).normalized(), bq, w)
		var uq := skel.get_bone_global_pose(up).basis.get_rotation_quaternion()
		_turn_to(fore, (lean * Quaternion(Vector3.BACK, side * spread) * Quaternion(Vector3.RIGHT, raise + deg_to_rad(_curve("elbow", t, k))) * skel.get_bone_global_rest(fore).basis.get_rotation_quaternion()).normalized(), uq, w)
		_seat_elbow(n[0])
		var rest := skel.get_bone_global_rest(skel.find_bone("Boot" + n[0]))
		var top := skel.get_bone_global_pose(hips) * skel.get_bone_pose_position(skel.find_bone("Thigh" + n[0]))
		var length := skel.get_bone_pose_position(skel.find_bone("Shin" + n[0])).length() + skel.get_bone_pose_position(skel.find_bone("Boot" + n[0])).length()
		var swing := deg_to_rad(_curve("swing", t, k) + side * roll_side * 9.0 * ball)
		var free := top + turn * (Vector3(side * 0.10, -cos(swing), sin(swing)).normalized() * length * _curve("leg", t, k))
		var look := Quaternion(Vector3.UP, yaw_now)
		var ground := look * Vector3(side * 3.2, rest.origin.y, rest.origin.z + side * roll_side * 2.2 * (1.0 - smoothstep(30.0, 38.0, t)) + 7.5 * smoothstep(12.0, 18.0, t) * (1.0 - smoothstep(22.0, 30.0, t)))
		var planted := look * Quaternion(Vector3.UP, side * 0.16) * rest.basis.get_rotation_quaternion()
		var hanging := Quaternion(Vector3.RIGHT, 0.45) * rest.basis.get_rotation_quaternion()
		_leg(n[0], ground.lerp(free, ball), turn * Vector3(side * 0.25, 0.15, 1.0) if ball > 0.5 else look * Vector3(side * 0.25, 0.0, 1.0), planted.normalized().slerp(hanging, ball), ball, w)
	# scabbard level behind him, blade level out to his right along the axis of the roll: neither meets the ground
	var case := skel.find_bone("Sword")
	var case_rest := skel.get_bone_global_rest(case).basis.get_rotation_quaternion()
	var stiff := smoothstep(2.0, 7.0, t) * (1.0 - smoothstep(26.0, 34.0, t))
	var level := (Quaternion(Vector3.UP, yaw_now) * Vector3(0.55, 0.12, -0.83)).normalized()
	_turn_to(case, (Quaternion(Vector3(-0.01, -0.326, -0.945).normalized(), level) * case_rest).normalized(), hq, w * stiff)
	if sword != "":
		var hand := skel.find_bone("Hand.R")
		var want := Quaternion(Vector3.UP, yaw_now) * Vector3(-1.0, 0.16, 0.0).normalized()      # level, out to his right
		var hand_q := skel.get_bone_global_pose(hand).basis.get_rotation_quaternion()
		var blade := (hand_q * GRIP_TURN) * Vector3.UP
		var fq := skel.get_bone_global_pose(skel.get_bone_parent(hand)).basis.get_rotation_quaternion()
		_turn_to(hand, (Quaternion(blade.normalized(), want) * hand_q).normalized(), fq, w * stiff)
		_hold_blade(1.0)

func _long_way(from: Quaternion, to: Quaternion, w: float) -> Quaternion:
	return to if w >= 1.0 else from.slerp(to, w).normalized()

# ---- stab --------------------------------------------------------------------------------------------------------------------
# Locked, stick towards the enemy + X (user 2026-12-22): as the first stroke, or out of the combo after stroke 1 or 2 (in the rhythm of the next
# cut), never straight after the chop: there the press is stroke 1 of a new combo (STAB_REST). Computed like
# the dodges, out of the guard: draws back, then the whole body goes behind the point, right foot in front. The blade's direction is given,
# the wrist follows on the shortest way; in the approved cuts it bends up to 45 degrees, here it stays about there too (measured).
const STAB_END := 32.0
const STAB_FREE := 25.0
const STAB_DODGE := 15.0              # it has hit
const STAB_OUT := Vector2(5.0, 10.0)  # passes of the step
const STAB_WAY := 30.0
const STAB_REST := 24                 # passes without a stab once the chop has ended (at 36: again one second after it began)
const STAB_GAP := 29.0                # longer reach than the cuts
const STAB_KEYS := {
	"dip": [[0, -0.6], [5, -2.4], [10, -4.0], [16, -3.8], [32, -0.4]],
	"ahead": [[0, 0], [5, -2.2], [10, 3.6], [16, 3.2], [30, 0], [32, 0]],
	"hips": [[0, 0], [5, -18], [10, 24], [16, 21], [30, 0], [32, 0]],                       # turned, to his left positive
	"chest": [[0, -20], [5, -46], [10, 50], [16, 46], [30, -20], [32, -20]],
	"lean": [[0, 5], [5, 1], [10, 22], [16, 19], [30, 5], [32, 5]]}
# hands as seen from their shoulder (left +x, up +y, ahead +z), then the blade
const STAB_HAND := [[0, Vector3(-5.2, -2.9, 2.8)], [5, Vector3(-3.0, -4.5, -0.4)], [7, Vector3(-2.3, -4.6, 3.2)], [10, Vector3(0.7, -3.3, 7.2)], [16, Vector3(0.5, -3.3, 7.0)], [22, Vector3(-3.0, -3.4, 4.8)], [30, Vector3(-5.2, -2.9, 2.8)]]
# where the elbow points: close to the body and straight back while he draws (user 2026-12-22: it stood out to the side), then low under the arm
const STAB_ELBOW := [[0, Vector3(-0.75, -0.8, -0.35)], [3, Vector3(-0.40, 0.0, -1.0)], [6, Vector3(-0.30, 0.0, -1.0)], [10, Vector3(-0.45, -1.0, -0.2)], [16, Vector3(-0.45, -1.0, -0.2)], [24, Vector3(-0.7, -0.7, -0.6)], [30, Vector3(-0.75, -0.8, -0.35)]]
const STAB_LEFT := [[0, Vector3(2.0, -4.6, 3.4)], [5, Vector3(0.6, -3.0, 6.4)], [10, Vector3(4.2, -4.6, -4.0)], [16, Vector3(4.2, -4.8, -3.6)], [30, Vector3(2.0, -4.6, 3.4)]]
const STAB_BLADE := [[0, Vector3(0.0, 0.30, 0.95)], [5, Vector3(0.02, 0.18, 1.0)], [10, Vector3(0.0, 0.03, 1.0)], [16, Vector3(0.0, 0.03, 1.0)], [30, Vector3(0.0, 0.30, 0.95)]]
var raw_stick := Vector2.ZERO
var stab_f := -1.0
var stab_len := 0.0
var stab_rest := 0
var stab_in := 3.0                    # passes until the pose is his own: more out of a stroke, there the way is longer (the hit stays at 10)
var stab_roll := 0.0                  # turn of the forearm
var stab_dir := Vector2.ZERO
var stab_light: Array[MeshInstance3D] = []

func _wants_special() -> bool:
	return not (lock.is_empty() or stab_rest > 0 or raw_stick.y > -0.5 or absf(raw_stick.x) > absf(raw_stick.y) or flip_f >= 0.0 or roll_f >= 0.0 or walk_left > 0)

func _special() -> void:
	stab_in = 3.0 if cut == "" else 6.0
	cut = ""
	cut_queued = false
	stab_f = 0.0
	stab_dir = _flat(lock).normalized()
	stab_len = clampf(_flat(lock).length() - STAB_GAP, 0.0, STAB_WAY)
	sword = "ready"
	vel = Vector2.ZERO
	_snap(int(stab_in))

func _update_stab() -> void:
	if cut == "SlashDown" and not air_stroke:
		stab_rest = STAB_REST
	else:
		stab_rest = 0 if cut != "" else maxi(0, stab_rest - 1)
	if stab_f < 0.0:
		return
	stab_f += 1.0
	if stab_f > STAB_END or cut != "":
		stab_f = -1.0
		return
	if stab_f == 6.0:
		_play("sword")
	if stab_f > STAB_OUT.x and stab_f <= STAB_OUT.y:
		var v := stab_dir * stab_len * (smoothstep(STAB_OUT.x, STAB_OUT.y, stab_f) - smoothstep(STAB_OUT.x, STAB_OUT.y, stab_f - 1.0))
		if _ground_at(pos.x + v.x, pos.y, pos.z, false) != null and _npc_at(pos.x + v.x, pos.y, pos.z, {}) == null: pos.x += v.x
		if _ground_at(pos.x, pos.y + v.y, pos.z, false) != null and _npc_at(pos.x, pos.y + v.y, pos.z, {}) == null: pos.y += v.y

func _spot(keys: Array, t: float) -> Vector3:
	if t <= keys[0][0]: return keys[0][1]
	for i in keys.size() - 1:
		if t < keys[i + 1][0]:
			return keys[i][1].lerp(keys[i + 1][1], smoothstep(keys[i][0], keys[i + 1][0], t))
	return keys[-1][1]

# The elbow does not turn at the origin of the forearm's bone but at this point of it (its own space, solved from the approved clips: left over
# 0.1 units, without it up to 2.4). Turned about the origin, the round end of the forearm slips out of the sleeve (user 2026-12-22).
const ELBOW := {".R": Vector3(0.172, -1.190, -0.618), ".L": Vector3(0.092, -1.183, -0.052)}
const ELBOW_MOST := 104.0             # degrees, the approved clips go to about 130

func _seat_elbow(side: String) -> void:
	# after the forearm got its turn: its place, so that the joint stays closed
	var fore := skel.find_bone("Forearm" + side)
	var joint: Vector3 = skel.get_bone_rest(fore) * ELBOW[side]
	skel.set_bone_pose_position(fore, joint - skel.get_bone_pose_rotation(fore) * ELBOW[side])

func _arm(side: String, reach: Vector3, pole: Vector3, w: float) -> void:
	# upper arm and forearm so that the hand is at shoulder + reach, the elbow towards `pole` (skeleton space)
	var up := skel.find_bone("Upper arm" + side)
	var fore := skel.find_bone("Forearm" + side)
	var hand := skel.find_bone("Hand" + side)
	var body := skel.get_bone_global_pose(skel.find_bone("Body"))
	var top := body * skel.get_bone_pose_position(up)
	var joint: Vector3 = skel.get_bone_rest(fore) * ELBOW[side]                    # in the upper arm's space
	var lower: Vector3 = skel.get_bone_pose_position(hand) - ELBOW[side]           # elbow to hand in the forearm's space
	var l1 := joint.length()
	var l2 := lower.length()
	var far := clampf(reach.length(), sqrt(l1 * l1 + l2 * l2 + 2.0 * l1 * l2 * cos(deg_to_rad(ELBOW_MOST))), (l1 + l2) * 0.985)
	var line := reach.normalized()
	pole = (pole - line * line.dot(pole)).normalized()
	var s := (far * far + l1 * l1 - l2 * l2) / (2.0 * far)
	var elbow := top + line * s + pole * sqrt(maxf(0.0, l1 * l1 - s * s))
	var end := top + line * far
	var bq := body.basis.get_rotation_quaternion()
	var turn := bq * skel.get_bone_global_rest(skel.find_bone("Body")).basis.get_rotation_quaternion().inverse()
	var uq := turn * skel.get_bone_global_rest(up).basis.get_rotation_quaternion()
	uq = Quaternion((uq * joint).normalized(), (elbow - top).normalized()) * uq
	# the upper arm rolls until the elbow bends the way it was built, so the forearm needs less twist
	var along := (elbow - top).normalized()
	var fq := uq * skel.get_bone_rest(fore).basis.get_rotation_quaternion()
	var bends := (fq * lower).slide(along)
	var goes := (end - elbow).slide(along)
	if bends.length() > 0.05 and goes.length() > 0.05:
		uq = Quaternion(along, bends.signed_angle_to(goes, along)) * uq
		fq = uq * skel.get_bone_rest(fore).basis.get_rotation_quaternion()
	fq = Quaternion((fq * lower).normalized(), (end - elbow).normalized()) * fq
	_turn_to(up, uq.normalized(), bq, w)
	_turn_to(fore, fq.normalized(), skel.get_bone_global_pose(up).basis.get_rotation_quaternion(), w)
	_seat_elbow(side)

func _pose_stab() -> void:
	if stab_f < 0.0:
		_show_stab_light()
		return
	var t := stab_f
	var k := STAB_KEYS
	var w := smoothstep(0.0, stab_in, t) * (1.0 - smoothstep(STAB_FREE, STAB_END, t))
	var hips := skel.find_bone("Hips")
	var body := skel.find_bone("Body")
	var head := skel.find_bone("Head")
	var hip_rest := skel.get_bone_global_rest(hips)
	skel.set_bone_pose_position(hips, skel.get_bone_pose_position(hips).lerp(hip_rest.origin + Vector3(0, _curve("dip", t, k), _curve("ahead", t, k)), w))
	skel.set_bone_pose_rotation(hips, skel.get_bone_pose_rotation(hips).slerp((Quaternion(Vector3.UP, deg_to_rad(_curve("hips", t, k))) * hip_rest.basis.get_rotation_quaternion()).normalized(), w))
	var hq := skel.get_bone_global_pose(hips).basis.get_rotation_quaternion()
	var lean := deg_to_rad(_curve("lean", t, k))
	var chest := Quaternion(Vector3.RIGHT, lean) * Quaternion(Vector3.UP, deg_to_rad(_curve("chest", t, k)))
	_turn_to(body, (chest * skel.get_bone_global_rest(body).basis.get_rotation_quaternion()).normalized(), hq, w)
	var bq := skel.get_bone_global_pose(body).basis.get_rotation_quaternion()
	var look := Quaternion(Vector3.RIGHT, lean * 0.35) * Quaternion(Vector3.UP, deg_to_rad(_curve("chest", t, k) * 0.22))       # eyes on the enemy
	_turn_to(head, (look * skel.get_bone_global_rest(head).basis.get_rotation_quaternion()).normalized(), bq, w)
	_arm(".R", _spot(STAB_HAND, t), _spot(STAB_ELBOW, t), w)
	_arm(".L", _spot(STAB_LEFT, t), Vector3(0.7, -0.6, -0.5), w)
	var hand := skel.find_bone("Hand.R")
	var fq := skel.get_bone_global_pose(skel.get_bone_parent(hand)).basis.get_rotation_quaternion()
	# the forearm turns about its own length so that the grip lies towards the blade's direction: the wrist only has to bend, not to twist
	var bone := (skel.get_bone_global_pose(hand).origin - skel.get_bone_global_pose(skel.get_bone_parent(hand)) * ELBOW[".R"]).normalized()
	var lies := ((fq * skel.get_bone_rest(hand).basis.get_rotation_quaternion() * GRIP_TURN) * Vector3.UP).slide(bone)
	var to := _spot(STAB_BLADE, t).normalized().slide(bone)
	if lies.length() > 0.05 and to.length() > 0.05:
		stab_roll = clampf(lies.signed_angle_to(to, bone), -1.75, 1.75)
	fq = (Quaternion(bone, stab_roll * w) * fq).normalized()
	_turn_to(skel.get_bone_parent(hand), fq, skel.get_bone_global_pose(skel.find_bone("Upper arm.R")).basis.get_rotation_quaternion(), 1.0)
	_seat_elbow(".R")
	var easy := (fq * skel.get_bone_rest(hand).basis.get_rotation_quaternion()).normalized()
	var want := _spot(STAB_BLADE, t).normalized()
	_turn_to(hand, (Quaternion(((easy * GRIP_TURN) * Vector3.UP).normalized(), want) * easy).normalized(), fq, w)
	# feet: the right one steps out, the left one stays where it is on the ground; then the left one follows, then the right one comes back
	var done := smoothstep(STAB_OUT.x, STAB_OUT.y, t)
	var out := smoothstep(4.0, 10.0, t)
	var follow := smoothstep(15.0, 22.0, t)
	var home := smoothstep(21.0, 29.0, t)
	for n in [[".L", 1.0], [".R", -1.0]]:
		var rest := skel.get_bone_global_rest(skel.find_bone("Boot" + n[0]))
		var at := rest.origin
		var tip := 0.0
		if n[1] < 0.0:
			at.z += 10.5 * out * (1.0 - home)
			at.y += 2.6 * sin(PI * clampf((t - 4.0) / 6.0, 0.0, 1.0)) + 1.6 * sin(PI * home)
		else:
			at.x += 0.8 * out * (1.0 - follow)
			at.z -= (2.0 + minf(stab_len, 6.0)) * done * (1.0 - follow)
			tip = 0.50 * done * (1.0 - follow)            # on the toes
			at.y += 1.9 * done * (1.0 - follow) + 1.4 * sin(PI * follow)
		var boot := Quaternion(Vector3.UP, n[1] * 0.22) * Quaternion(Vector3.RIGHT, tip) * rest.basis.get_rotation_quaternion()
		_leg(n[0], at, Vector3(n[1] * 0.22, 0.0, 1.0), boot.normalized(), 0.0, w)
	_hold_blade(1.0)
	_show_stab_light()

func _show_stab_light() -> void:
	# thin streaks along the blade, in the look of the cuts' arcs
	var on := stab_f >= 7.0 and stab_f < 16.0
	if on and stab_light.is_empty():
		var sh := Shader.new()
		sh.code = ARC_SHADER
		for i in 3:
			var ball := SphereMesh.new()
			ball.radius = 0.5
			ball.height = 1.0
			ball.radial_segments = 10
			ball.rings = 12
			var m := ShaderMaterial.new()
			m.shader = sh
			m.set_shader_parameter("col", Vector3(0.88, 0.96, 1.0))
			m.set_shader_parameter("strength", 2.4)
			var mi := MeshInstance3D.new()
			mi.mesh = ball
			mi.material_override = m
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			skel.add_child(mi)
			stab_light.append(mi)
	for i in stab_light.size():
		var mi := stab_light[i]
		mi.visible = on
		if not on:
			continue
		var grow := smoothstep(7.0, 10.0, stab_f)
		var fade := 1.0 - smoothstep(10.0, 16.0, stab_f)
		var long: float = [24.0, 15.0, 12.0][i] * lerpf(0.25, 1.0, grow)
		var thin: float = [0.55, 0.32, 0.28][i] * fade
		var hand := skel.get_bone_global_pose(skel.find_bone("Hand.R")).origin
		mi.position = hand + Vector3([0.2, 2.0, -1.9][i], [1.7, 0.4, -0.9][i], [9.0, 7.0, 5.0][i] * lerpf(0.4, 1.0, grow))
		mi.rotation = Vector3(PI / 2, 0, 0)
		mi.scale = Vector3(maxf(thin, 0.01), long, maxf(thin, 0.01))
		(mi.material_override as ShaderMaterial).set_shader_parameter("opacity", 0.6 * fade)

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
	var before := dist
	super(dt)
	if note != null:
		note_left -= dt
		note.modulate.a = clampf(note_left * 2.0, 0.0, 1.0)
	if free_cam and not lock.is_empty() and dist != before:
		# locked, the camera keeps both in view: no zoom that would only show after the fight
		var low := 7.5 + Vector2(lock_at.x - pos.x, lock_at.y - pos.y).length() / CELL * 0.75
		dist = maxf(dist, minf(before, low)) if dist < before else maxf(dist, low)
	lock_mix = move_toward(lock_mix, 0.0 if lock.is_empty() else 1.0, dt * 3.0)
	if lock_mix <= 0.0:
		return
	var turned := yaw
	if not lock.is_empty():
		yaw = held                                     # the right stick chooses enemies now
	if not free_cam:                                   # the camera of the original stays as it is, only the turn is held
		if yaw != turned: _update_camera()
		return
	if not lock.is_empty():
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
	if not free_cam:
		super()
		return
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
