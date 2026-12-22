extends "res://place.gd"
# Lock-on (user 2026-12-22): while L2 (Shift) is held Nigel stays turned to one enemy and moves around it, the camera keeps both
# in view, Friday hovers over it. Right stick to the side (Tab) = the next enemy on that side. TOGGLE for a later option:
# press once on, once off. A scene names its enemies in _targets() (dictionaries with pos, height).
const TOGGLE := false
const REACH := 190.0                  # game units: as far as an enemy can be locked, let go at 1.35 x
const PACE := 0.86                    # part of the running speed while locked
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
	return Input.is_key_pressed(KEY_SHIFT) or (Input.get_joy_axis(0, JOY_AXIS_TRIGGER_LEFT) > 0.4 and not Input.is_joy_button_pressed(0, JOY_BUTTON_LEFT_SHOULDER))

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
	var step := ahead * -mv.y + right * mv.x
	if to.length() < 20.0 and mv.y < 0.0:
		step -= ahead * -mv.y                          # not into it
	step += ahead * absf(mv.x) * SPEED / (2.0 * to.length())     # a straight step leads off the circle
	return step * PACE

func _screen_terms(w: Vector2) -> Vector2:
	var a := deg_to_rad(yaw)
	return Vector2(w.dot(Vector2(cos(a), -sin(a))), -w.dot(Vector2(-sin(a), -cos(a))))

func _pose_hero() -> void:
	# Before the pose: he looks at the enemy, his way goes into the legs. More than 100 degrees off = the stride runs backwards.
	var want := 0.0
	backing = false
	if not lock.is_empty() and leaving == "":
		var to := _flat(lock)
		var way := Vector2(pos.x - prev_pos.x, pos.y - prev_pos.y)
		facing = atan2(to.x, to.y)
		if clip in ["Run", "Walk"] and way.length() > 0.1:
			want = angle_difference(facing, atan2(way.x, way.y))
			if absf(want) > deg_to_rad(100.0):
				backing = true
				want = angle_difference(PI, want)
		if backing:
			hero_ap.speed_scale *= -1.0
	legs = lerp_angle(legs, clampf(want, deg_to_rad(-80.0), deg_to_rad(80.0)), 0.22)
	super()
	if absf(legs) > 0.01:
		var hips := skel.find_bone("Hips")
		var body := skel.find_bone("Body")
		var h := skel.get_bone_pose_rotation(hips)
		var b := skel.get_bone_pose_rotation(body)
		var turned := Quaternion(Vector3.UP, legs) * h
		skel.set_bone_pose_rotation(hips, turned)
		skel.set_bone_pose_rotation(body, turned.inverse() * Quaternion(Vector3.UP, legs * 0.18) * h * b)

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
