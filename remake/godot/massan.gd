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
const JUMP_UP := [4, 4, 3, 3, 3, 2, 2, 2, 2, 1, 1, 1]                      # JumpAcceleration $00400C (ROM)
const FALL_DOWN := [1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 4, 4, 4, 5, 6, 7, 8]       # FallAcceleration $0032B4 (ROM), 8 = cap
const MUSIC_PIECE := "1"              # Massan's piece in Mods/music/music.json (user 2026-12-21: Bustling Street)
const HALF := 7.0                     # half of the 15 x 15 box
const DOOR_NAMES := {Vector2i(10, 17): "house A", Vector2i(25, 23): "house B", Vector2i(15, 8): "house C",
	Vector2i(15, 11): "house D", Vector2i(24, 6): "house E", Vector2i(24, 10): "house F", Vector2i(15, 4): "the inn (G)",
	Vector2i(3, 21): "the cave", Vector2i(3, 22): "the cave", Vector2i(21, 37): "the south exit", Vector2i(22, 37): "the south exit"}
const ONCE := ["Jump", "Slash", "Hit", "Death", "PickUp", "PutDown", "Throw", "CarryJump"]

var cells := {}                       # Vector2i -> [h, blocked]
var hero: Node3D
var hero_ap: AnimationPlayer
var pos := Vector3.ZERO               # Nigel in height map units: x, y, z (z 0 = height 0)
var prev_pos := Vector3.ZERO          # position of the previous logic pass (drawing interpolates)
var jump_i := -1                      # rising step (-1 = not rising)
var fall_i := 0                       # falling step (0 = on the ground)
var landing := 0
var cam_z := 0.0
var jump_held := false
var slash_held := false
var slash_t := 0
var arc: Array[MeshInstance3D] = []  # the approved Blender sword trail (recipes/nigel/slash_arc_export.py)
var music: AudioStreamPlayer
var sfx := {}                         # name -> AudioStreamPlayer (original effects, tools/game_sounds.py)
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
			_flatten_jump(hero_ap.get_animation("Jump") if hero_ap.has_animation("Jump") else null)
			hero_ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_PHYSICS   # pose per logic pass (jump / sword trail in step)
	else:
		missing.append("nigel_study/shoulder02/Nigel.glb")
	var s := OS.get_environment("LANDSTALKER_GODOT_START")   # test aid: start cell "x,y" of the height map
	if s != "":
		var p := s.split(",")
		start = Vector2(float(p[0]) * 16 + 8, float(p[1]) * 16 + 8)
	pos = Vector3(start.x, start.y, 0)
	var g = _ground_at(pos.x, pos.y, 999.0, true)
	pos.z = g if g != null else 0.0
	prev_pos = pos
	cam_z = pos.z
	_parse_input_script()
	if shot.has("file"):
		Engine.max_physics_steps_per_frame = 1   # test pictures: exactly one logic pass per drawn frame (hidden windows draw ~1 fps)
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
	_setup_arc(base)
	_setup_audio(base)
	_update_camera()
	_update_label()
	print("massan: %d models, %d cells, start (%.0f, %.0f, %.0f), in after %d ms" % [items.size(), cells.size(), pos.x, pos.y, pos.z, Time.get_ticks_msec()])

func _flatten_jump(anim: Animation) -> void:
	# The study's Jump clip lifts the hips itself (12.95 -> 40.4 units); in the game the logic lifts Nigel, so keep
	# only the crouch / landing dips below the rest height.
	if anim == null:
		return
	for t in anim.get_track_count():
		if anim.track_get_type(t) != Animation.TYPE_POSITION_3D or not str(anim.track_get_path(t)).ends_with("Hips"):
			continue
		var rest: Vector3 = anim.track_get_key_value(t, 0)
		for k in anim.track_get_key_count(t):
			var v: Vector3 = anim.track_get_key_value(t, k)
			v.y = min(v.y, rest.y)
			anim.track_set_key_value(t, k, v)

# ---- walking on the height map --------------------------------------------------------------------------------------
# Rules (user 2026-12-21 + ROM): no step up while walking, a step (also the small stairs) needs a jump; the jump rises
# by JumpAcceleration $00400C (12 passes, 28 units), falling uses FallAcceleration $0032B4 (HandleJump_Step $003FD4,
# TestForFalling $003266). Blocked cells are columns of their height: entered only from the air or from another
# blocked cell, never by walking on the ground (bush tops can be reached by jumping, houses / cliffs are too high).
func _ground_at(x: float, y: float, z: float, airborne: bool):
	# highest top under the 15 x 15 box, or null if a corner is too high / not enterable
	var g := -1e9
	var on_blocked := _blocked_under(pos.x, pos.y)
	for d in [Vector2(-HALF, -HALF), Vector2(HALF, -HALF), Vector2(-HALF, HALF), Vector2(HALF, HALF)]:
		var c = cells.get(Vector2i(floori((x + d.x) / 16.0), floori((y + d.y) / 16.0)))
		if c == null or c[0] > z + 0.01:
			return null
		if c[1] and not airborne and not on_blocked:
			return null
		g = max(g, c[0])
	return g

func _blocked_under(x: float, y: float) -> bool:
	var c = cells.get(Vector2i(floori(x / 16.0), floori(y / 16.0)))
	return c != null and c[1] and pos.z >= c[0] - 0.01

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
	prev_pos = pos
	var mv := _stick()
	var jump := Input.is_key_pressed(KEY_SPACE) or Input.is_joy_button_pressed(0, JOY_BUTTON_A)
	var slash := Input.is_key_pressed(KEY_F) or Input.is_joy_button_pressed(0, JOY_BUTTON_B) or Input.is_joy_button_pressed(0, JOY_BUTTON_X)
	if not script_steps.is_empty():
		var st: Array = script_steps[0]
		mv = Vector2(st[1], st[2])
		jump = st[3] == 1
		slash = st[3] == 2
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
	var airborne := jump_i >= 0 or fall_i > 0
	if slash and not slash_held and slash_t == 0 and not airborne:
		slash_t = int(round((hero_ap.get_animation("Slash").length if hero_ap and hero_ap.has_animation("Slash") else 0.9) * 60.0))
		_play("sword")
	slash_held = slash
	if slash_t > 0:
		slash_t -= 1
		moving = false
	if moving:
		var step := d * SPEED
		if _ground_at(pos.x + step.x, pos.y, pos.z, airborne) != null:
			pos.x += step.x
		if _ground_at(pos.x, pos.y + step.y, pos.z, airborne) != null:
			pos.y += step.y
		facing = atan2(d.x, d.y)
	var g = _ground_at(pos.x, pos.y, pos.z, true)
	var ground: float = g if g != null else pos.z
	var landed := false
	if jump and not jump_held and slash_t == 0 and not airborne:
		jump_i = 0
		fall_i = 0
	jump_held = jump
	if jump_i >= 0:
		pos.z += JUMP_UP[jump_i]
		jump_i += 1
		if jump_i >= JUMP_UP.size():
			jump_i = -1
	elif pos.z > ground + 0.01:
		pos.z = max(ground, pos.z - FALL_DOWN[min(fall_i, FALL_DOWN.size() - 1)])
		fall_i += 1
		if pos.z <= ground + 0.01:
			landed = true
			fall_i = 0
	else:
		pos.z = ground
		fall_i = 0
	# animation: the Jump clip is driven by the jump state (rise 0.2..0.4 s, fall 0.4..0.58 s, landing from 0.6 s)
	var want := "Stand"
	if slash_t > 0:
		want = "Slash"
	elif jump_i >= 0 or fall_i > 0:
		want = "Jump"
	elif landing > 0 and not moving:
		want = "Jump"
	elif moving:
		want = "Run" if d.length() > 0.6 else "Walk"
	landing = max(landing - 1, 0)
	if landed:
		landing = 18
		_play("land")
	if hero_ap:
		if want != clip and hero_ap.has_animation(want):
			hero_ap.play(want, 0.06 if want == "Jump" or clip == "Jump" else 0.12)
			clip = want
		if clip == "Jump":
			if jump_i >= 0:
				hero_ap.speed_scale = 0.0
				hero_ap.seek(0.2 + 0.2 * jump_i / JUMP_UP.size(), true)
			elif fall_i > 0:
				hero_ap.speed_scale = 0.0
				hero_ap.seek(min(0.4 + 0.2 * fall_i / 12.0, 0.58), true)
			elif landed:
				hero_ap.seek(0.6, true)
				hero_ap.speed_scale = 1.0
		elif moving:
			hero_ap.speed_scale = clampf(d.length() / (1.0 if clip == "Run" else 0.6), 0.5, 1.2)
		else:
			hero_ap.speed_scale = 1.0
	_update_arc()
	_update_label()
	if shot.has("file") and script_steps.is_empty():
		frame += 1
		if frame >= shot["frames"]:
			var img := get_viewport().get_texture().get_image()
			img.save_png(shot["file"])
			print("massan: picture ", shot["file"])
			get_tree().quit()

func _place_hero(dt: float = 1.0) -> void:
	# drawn between the last two logic passes, so the picture is smooth at any frame rate
	if hero:
		var p := _drawn_pos()
		hero.position = Vector3(p.x - ORIGIN.x, p.z + FLOOR, p.y - ORIGIN.y)
		hero.rotation.y = lerp_angle(hero.rotation.y, facing, clampf(dt * 18.0, 0.0, 1.0))

func _drawn_pos() -> Vector3:
	return prev_pos.lerp(pos, Engine.get_physics_interpolation_fraction())

func _hero_point() -> Vector3:
	var p := _drawn_pos()
	return Vector3(p.x - ORIGIN.x, FLOOR + 20.0 + (p.z if fall_i == 0 and jump_i < 0 else cam_z), p.y - ORIGIN.y) / CELL

# ---- sword arc: the approved 'Wide arc' of the Blender study (slash05, user 2026-12-17), exported with its shape keys -----
const ARC_LOOK := [   # per stroke: colour, emission strength, opacity (streak() in recipes/nigel/slash05.py); 4 = the wash with its fade ramp
	[Color(0.82, 0.93, 1.0), 2.85, 0.89], [Color(0.94, 0.98, 1.0), 2.28, 0.71], [Color(0.88, 0.96, 1.0), 2.06, 0.62],
	[Color(0.93, 0.975, 1.0), 1.98, 0.49], [Color(0.75, 0.875, 1.0), 2.02, 0.16]]
const ARC_SHADER := """
shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never, shadows_disabled;
uniform vec3 col;
uniform float strength;
uniform float opacity;
uniform bool wash;
float ease_ramp(float a, float b, float t) { return mix(a, b, t * t * (3.0 - 2.0 * t)); }
void fragment() {
	float o = opacity;
	if (wash) {   // Blender colour ramp (EASE) across the band: 0 -> 0, 0.42 -> 0.054, 0.8 -> 0.151, 1 -> 0.265
		float y = 1.0 - UV.y;
		o = y < 0.42 ? ease_ramp(0.0, 0.054, y / 0.42) : y < 0.8 ? ease_ramp(0.054, 0.151, (y - 0.42) / 0.38) : ease_ramp(0.151, 0.265, (y - 0.8) / 0.2);
	}
	ALBEDO = col * strength;
	ALPHA = o;
}
"""

func _setup_arc(base: String) -> void:
	if hero == null:
		return
	var n := _load_glb(base.path_join("game/near/nigel_study/shoulder02/SlashArc.glb"))
	if n == null:
		return
	hero.add_child(n)
	var sh := Shader.new()
	sh.code = ARC_SHADER
	for node in n.find_children("Wide stroke*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		var j := int(mi.name.right(1))
		var m := ShaderMaterial.new()
		m.shader = sh
		m.set_shader_parameter("col", Vector3(ARC_LOOK[j][0].r, ARC_LOOK[j][0].g, ARC_LOOK[j][0].b))
		m.set_shader_parameter("strength", ARC_LOOK[j][1])
		m.set_shader_parameter("opacity", ARC_LOOK[j][2])
		m.set_shader_parameter("wash", j == 4)
		mi.material_override = m
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visible = false
		arc.append(mi)

func _update_arc() -> void:
	# shape key t is fully on at Blender frame t + 1 (60 fps, frame 1 = clip start), linear between neighbours
	var on := hero_ap != null and clip == "Slash" and slash_t > 0
	var f := hero_ap.current_animation_position * 60.0 + 1.0 if on else 0.0
	for mi in arc:
		mi.visible = on and f > 14.0 and f < 35.0
		if not mi.visible:
			continue
		for i in mi.get_blend_shape_count():
			var t := int(mi.mesh.get_blend_shape_name(i))
			mi.set_blend_shape_value(i, maxf(0.0, 1.0 - absf(f - (t + 1))))

# ---- sound: the room's music piece from the user's Mods folder, original effects -------------------------------------
func _setup_audio(base: String) -> void:
	var mods := ProjectSettings.globalize_path("res://").path_join("../../landstalker/Mods").simplify_path()
	if OS.get_environment("LANDSTALKER_GODOT_MODS") != "":   # Mods folder of the game (default: the repository's landstalker/Mods, the launcher's folder)
		mods = OS.get_environment("LANDSTALKER_GODOT_MODS")
	var cfg_path := mods.path_join("music/music.json")
	if FileAccess.file_exists(cfg_path) and not shot.has("file"):
		var cfg = JSON.parse_string(FileAccess.get_file_as_string(cfg_path))
		var piece = cfg.get("pieces", {}).get(MUSIC_PIECE) if cfg is Dictionary else null
		if piece is Dictionary:
			var f: String = mods.path_join("music").path_join(piece.get("file", ""))
			var stream: AudioStream = null
			if f.to_lower().ends_with(".mp3"):
				stream = AudioStreamMP3.load_from_file(f)
			elif f.to_lower().ends_with(".ogg"):
				stream = AudioStreamOggVorbis.load_from_file(f)
			if stream:
				stream.set("loop", true)
				stream.set("loop_offset", float(piece.get("loop_start", 0.0)))
				music = AudioStreamPlayer.new()
				music.stream = stream
				music.volume_db = linear_to_db(max(float(piece.get("volume", 100)), 1.0) / 100.0) - 6.0
				add_child(music)
				music.play()
				print("massan: music ", f)
	for name in ["sword", "land"]:
		var w := base.path_join("sounds/%s.wav" % name)
		if FileAccess.file_exists(w):
			var pl := AudioStreamPlayer.new()
			pl.stream = AudioStreamWAV.load_from_file(w)
			pl.volume_db = 6.0      # the captures are quiet (peak about -18 dB)
			add_child(pl)
			sfx[name] = pl

func _play(name: String) -> void:
	if sfx.has(name):
		sfx[name].play()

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
	if fall_i == 0 and jump_i < 0:
		cam_z = pos.z     # the camera keeps its height during a jump (no bobbing), follows after landing
	_place_hero(dt)
	target = target.lerp(_hero_point(), clampf(dt * 10.0, 0.0, 1.0))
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
	# test aid: LANDSTALKER_GODOT_INPUT="passes:mx:my:button;..." (stick in camera terms, button 1 = jump, 2 = sword; e.g. 120:0:-1:0 = 120 passes up)
	var s := OS.get_environment("LANDSTALKER_GODOT_INPUT")
	if s == "":
		return
	for part in s.split(";"):
		var p := part.split(":")
		if p.size() == 4:
			script_steps.append([int(p[0]), float(p[1]), float(p[2]), int(p[3])])
