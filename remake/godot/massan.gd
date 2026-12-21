extends "res://main.gd"
# Massan (room 592) playable, step 2 of the Godot front end (2026-12-21).
# Builds the village from the local asset layout (massan_square/MassanTerrain.json, written by recipes/massan_terrain.py)
# and lets Nigel walk on the ORIGINAL height map (rooms/room592_cells.json, written by tools/room_cells.py from the
# user's ROM). Walk rules = the walk demo of 2026-10-27 (remake/play/play.js): 15 x 15 box, 1.3 units per pass, one
# step (16) up while walking, more only by jumping, blocked cells are walls. No game logic yet (people, doors, fights).
# Units: game units inside `world` (scaled 1 / 16), metres outside. Game x = east, game y = south = Godot +z.

const ORIGIN := Vector2(256, 304)     # layout origin in height map units (massan_terrain.py ORIGIN)
const FLOOR := 64.0                   # height 0 of the height map = z 64 in the models
const SPEED := 1.3                    # units per pass at full stick
const JUMP_V := 4.2
const GRAVITY := 0.32
const HALF := 7.0                     # half of the 15 x 15 box
const DOOR_NAMES := {Vector2i(10, 17): "house A", Vector2i(25, 23): "house B", Vector2i(15, 8): "house C",
	Vector2i(15, 11): "house D", Vector2i(24, 6): "house E", Vector2i(24, 10): "house F", Vector2i(15, 4): "the inn (G)",
	Vector2i(3, 21): "the cave", Vector2i(3, 22): "the cave", Vector2i(21, 37): "the south exit", Vector2i(22, 37): "the south exit"}
const ONCE := ["Jump", "Slash", "Hit", "Death", "PickUp", "PutDown", "Throw", "CarryJump"]

var cells := {}                       # Vector2i -> [h, blocked]
var hero: Node3D
var hero_ap: AnimationPlayer
var pos := Vector3.ZERO               # Nigel in height map units: x, y, z (z 0 = height 0)
var vz := 0.0
var jump_held := false
var slash_t := 0
var clip := ""
var facing := 0.0
var help: Label
var script_steps: Array = []          # test aid LANDSTALKER_GODOT_INPUT
var pass_no := 0

func _ready() -> void:
	_parse_shot()
	_build_environment()
	world = Node3D.new()
	world.scale = Vector3.ONE / CELL
	add_child(world)
	_build_ground()
	var base := OS.get_environment("LANDSTALKER_REMAKE_ASSETS")
	if base == "":
		base = OS.get_environment("HOME") + "/.landstalker_remake/assets"
	var missing := []
	var start := Vector2(112, 356)
	var layout_path := base.path_join("massan_square/MassanTerrain.json")
	var cells_path := base.path_join("rooms/room592_cells.json")
	for p in [layout_path, cells_path]:
		if not FileAccess.file_exists(p):
			missing.append(p)
	var items := []
	# terrain pieces share the layout origin; the south bank starts at the plateau edge (y 592) below the exit
	for name in ["MassanPlateau", "MassanRidge"]:
		items.append({"file": "massan_square/%s.glb" % name, "pos": Vector2.ZERO, "height": 0.0, "yaw": 0.0, "anim": ""})
	items.append({"file": "massan_square/SouthBank.glb", "pos": Vector2(352 - ORIGIN.x, 592 - ORIGIN.y) / CELL, "height": 0.0, "yaw": 0.0, "anim": ""})
	if FileAccess.file_exists(layout_path):
		for e in JSON.parse_string(FileAccess.get_file_as_string(layout_path)):
			var name: String = e[0]
			if name == "Nigel":
				start = Vector2(e[1], e[2]) + ORIGIN
				facing = deg_to_rad(e[4])
				continue
			var file := ("massan_homes/%s.glb" if name.begins_with("Massan_") else "massan_square/%s.glb") % name
			items.append({"file": file, "pos": Vector2(e[1], e[2]) / CELL, "height": e[3] / CELL, "yaw": float(e[4]), "anim": ""})
	_mark_hedges(items)
	for e in items:
		var n := _model(base, e)
		if n == null:
			if not missing.has(e.file):
				missing.append(e.file)
			continue
		n.position = Vector3(e.pos.x * CELL, e.height * CELL, e.pos.y * CELL)
		n.rotation_degrees.y = e.yaw
		world.add_child(n)
		for key in e.get("joins", []):
			for part in n.find_children("*", "MeshInstance3D", true, false):
				var inst := part as MeshInstance3D
				var index := inst.find_blend_shape_by_name(key)
				if index != -1:
					inst.set_blend_shape_value(index, 1.0)
	if FileAccess.file_exists(cells_path):
		var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(cells_path))
		for c in data.cells:
			cells[Vector2i(int(c[0]), int(c[1]))] = [int(c[2]) * 16.0, int(c[3]) != 0]
	hero = _model(base, {"file": "nigel_study/shoulder02/Nigel.glb"})
	if hero:
		world.add_child(hero)
		hero_ap = _find_player(hero)
		if hero_ap:
			for c in hero_ap.get_animation_list():
				hero_ap.get_animation(c).loop_mode = Animation.LOOP_NONE if c in ONCE else Animation.LOOP_LINEAR
	else:
		missing.append("nigel_study/shoulder02/Nigel.glb")
	var s := OS.get_environment("LANDSTALKER_GODOT_START")   # test aid: start cell "x,y" of the height map
	if s != "":
		var p := s.split(",")
		start = Vector2(float(p[0]) * 16 + 8, float(p[1]) * 16 + 8)
	pos = Vector3(start.x, start.y, 0)
	var g = _ground_at(pos.x, pos.y, 999.0, 0.0)
	pos.z = g if g != null else 0.0
	_parse_input_script()
	yaw = 45.0
	pitch = -34.0
	dist = 12.0
	if shot.has("file"):
		var p := OS.get_environment("LANDSTALKER_GODOT_SHOT").split(",")
		if p.size() > 2: yaw = float(p[2])
		if p.size() > 3: pitch = float(p[3])
		if p.size() > 4: dist = float(p[4])
	target = _hero_point()
	cam = Camera3D.new()
	cam.fov = 40.0
	cam.near = 0.05
	cam.far = 400.0
	add_child(cam)
	_build_ui(missing, base)
	help = label
	_place_hero()
	_update_camera()
	_update_label()
	print("massan: %d models, %d cells, start (%.0f, %.0f, %.0f), in after %d ms" % [items.size(), cells.size(), pos.x, pos.y, pos.z, Time.get_ticks_msec()])

# ---- walking on the height map (same rules as remake/play/play.js) ----------------------------------------------
func _ground_at(x: float, y: float, z: float, climb: float):
	# highest walk height under the 15 x 15 box, or null if a corner is blocked / too high
	var g := -1e9
	for d in [Vector2(-HALF, -HALF), Vector2(HALF, -HALF), Vector2(-HALF, HALF), Vector2(HALF, HALF)]:
		var c = cells.get(Vector2i(floori((x + d.x) / 16.0), floori((y + d.y) / 16.0)))
		if c == null or c[1] or c[0] > z + climb + 0.01:
			return null
		g = max(g, c[0])
	return g

func _stick() -> Vector2:
	var mv := Vector2(Input.get_joy_axis(0, JOY_AXIS_LEFT_X), Input.get_joy_axis(0, JOY_AXIS_LEFT_Y))
	if mv.length() < 0.2:
		mv = Vector2.ZERO
	if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT) or Input.is_joy_button_pressed(0, JOY_BUTTON_DPAD_LEFT): mv.x -= 1
	if Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT) or Input.is_joy_button_pressed(0, JOY_BUTTON_DPAD_RIGHT): mv.x += 1
	if Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP) or Input.is_joy_button_pressed(0, JOY_BUTTON_DPAD_UP): mv.y -= 1
	if Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN) or Input.is_joy_button_pressed(0, JOY_BUTTON_DPAD_DOWN): mv.y += 1
	return mv.limit_length(1.0)

func _physics_process(_dt: float) -> void:
	pass_no += 1
	var mv := _stick()
	var jump := Input.is_key_pressed(KEY_SPACE) or Input.is_joy_button_pressed(0, JOY_BUTTON_A)
	var slash := Input.is_key_pressed(KEY_F) or Input.is_joy_button_pressed(0, JOY_BUTTON_B) or Input.is_joy_button_pressed(0, JOY_BUTTON_X)
	if not script_steps.is_empty():
		var st: Array = script_steps[0]
		mv = Vector2(st[1], st[2])
		jump = st[3] != 0
		slash = false
		st[0] -= 1
		if st[0] <= 0:
			script_steps.pop_front()
			print("massan: pass %d at (%.1f, %.1f, %.1f) cell (%d, %d)" % [pass_no, pos.x, pos.y, pos.z, floori(pos.x / 16), floori(pos.y / 16)])
	# camera relative: stick up = away from the camera
	var a := deg_to_rad(yaw)
	var fwd := Vector2(-sin(a), -cos(a))
	var right := Vector2(cos(a), -sin(a))
	var d := right * mv.x - fwd * mv.y
	var moving := d.length() > 0.01
	if slash and slash_t == 0 and vz == 0.0:
		slash_t = 54
	if slash_t > 0:
		slash_t -= 1
		moving = false
	if moving:
		var step := d * SPEED
		var climb := 16.0 if vz == 0.0 else 0.0     # one step up while walking, more only by jumping
		if _ground_at(pos.x + step.x, pos.y, pos.z, climb) != null:
			pos.x += step.x
		if _ground_at(pos.x, pos.y + step.y, pos.z, climb) != null:
			pos.y += step.y
		facing = atan2(d.x, d.y)
	var g = _ground_at(pos.x, pos.y, pos.z, 16.0)
	if jump and not jump_held and slash_t == 0 and pos.z <= (g if g != null else pos.z) + 0.01:
		vz = JUMP_V
	jump_held = jump
	if g != null and g > pos.z and vz == 0.0:
		pos.z = g
	if vz != 0.0 or (g != null and pos.z > g):
		vz -= GRAVITY
		pos.z += vz
		if g != null and pos.z <= g:
			pos.z = g
			vz = 0.0
	# animation
	var want := "Stand"
	if slash_t > 0:
		want = "Slash"
	elif vz != 0.0:
		want = "Jump"
	elif moving:
		want = "Run" if d.length() > 0.6 else "Walk"
	if hero_ap and want != clip and hero_ap.has_animation(want):
		hero_ap.play(want, 0.12)
		clip = want
	if hero_ap and moving and vz == 0.0:
		hero_ap.speed_scale = clampf(d.length() / (1.0 if clip == "Run" else 0.6), 0.5, 1.2)
	elif hero_ap:
		hero_ap.speed_scale = 1.0
	_place_hero()
	_update_label()
	if shot.has("file") and script_steps.is_empty():
		frame += 1
		if frame >= shot["frames"]:
			var img := get_viewport().get_texture().get_image()
			img.save_png(shot["file"])
			print("massan: picture ", shot["file"])
			get_tree().quit()

func _place_hero() -> void:
	if hero:
		hero.position = Vector3(pos.x - ORIGIN.x, pos.z + FLOOR, pos.y - ORIGIN.y)
		hero.rotation.y = lerp_angle(hero.rotation.y, facing, 0.35)

func _hero_point() -> Vector3:
	return Vector3(pos.x - ORIGIN.x, pos.z + FLOOR + 20.0, pos.y - ORIGIN.y) / CELL

# ---- camera and input --------------------------------------------------------------------------------------------
func _process(dt: float) -> void:
	var rx := Input.get_joy_axis(0, JOY_AXIS_RIGHT_X)
	var ry := Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y)
	var zt := Input.get_joy_axis(0, JOY_AXIS_TRIGGER_RIGHT) - Input.get_joy_axis(0, JOY_AXIS_TRIGGER_LEFT)
	if abs(rx) > 0.15: yaw -= rx * 120.0 * dt
	if abs(ry) > 0.15: pitch -= ry * 80.0 * dt
	if abs(zt) > 0.1: dist *= 1.0 - zt * 1.2 * dt
	if Input.is_key_pressed(KEY_Q): yaw += 90.0 * dt
	if Input.is_key_pressed(KEY_E): yaw -= 90.0 * dt
	target = target.lerp(_hero_point(), clampf(dt * 8.0, 0.0, 1.0))
	_update_camera()

func _update_camera() -> void:
	pitch = clamp(pitch, -80.0, -8.0)
	dist = clamp(dist, 3.0, 40.0)
	var b := Basis.from_euler(Vector3(deg_to_rad(pitch), deg_to_rad(yaw), 0))
	cam.position = target + b * Vector3(0, 0, dist)
	cam.look_at(target, Vector3.UP)
	_update_detail()

func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventMouseButton:
		if ev.button_index == MOUSE_BUTTON_LEFT or ev.button_index == MOUSE_BUTTON_RIGHT:
			dragging = ev.pressed
		elif ev.button_index == MOUSE_BUTTON_WHEEL_UP and ev.pressed:
			dist *= 0.9
		elif ev.button_index == MOUSE_BUTTON_WHEEL_DOWN and ev.pressed:
			dist *= 1.1
	elif ev is InputEventMouseMotion and dragging:
		yaw -= ev.relative.x * 0.3
		pitch -= ev.relative.y * 0.3
	elif ev is InputEventJoypadButton and ev.pressed:
		match ev.button_index:
			JOY_BUTTON_LEFT_SHOULDER: yaw += 45.0
			JOY_BUTTON_RIGHT_SHOULDER: yaw -= 45.0
			JOY_BUTTON_BACK: help.visible = not help.visible
			JOY_BUTTON_START: get_tree().quit()
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		match ev.keycode:
			KEY_H: help.visible = not help.visible
			KEY_ESCAPE: get_tree().quit()

func _update_label() -> void:
	if label == null:
		return
	if shot.size() > 0:
		label.text = ""
		return
	var c := Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))
	var where := ""
	for k in DOOR_NAMES:
		if c.distance_squared_to(k) <= 1:
			where = "\nAt the door of %s (insides come later)" % DOOR_NAMES[k]
			break
	label.text = "Massan  cell %d, %d  height %d  %d fps%s\nLeft stick / WASD: walk   A / Space: jump   B / F: sword\nRight stick / mouse: camera   L1 R1 / Q E: turn   L2 R2 / wheel: zoom   Select / H: help   Start / Esc: quit" % [c.x, c.y, int(pos.z / 16.0), Engine.get_frames_per_second(), where]

func _parse_input_script() -> void:
	# test aid: LANDSTALKER_GODOT_INPUT="passes:mx:my:jump;..." (stick in camera terms, e.g. 120:0:-1:0 = 120 passes up)
	var s := OS.get_environment("LANDSTALKER_GODOT_INPUT")
	if s == "":
		return
	for part in s.split(";"):
		var p := part.split(":")
		if p.size() == 4:
			script_steps.append([int(p[0]), float(p[1]), float(p[2]), int(p[3])])
