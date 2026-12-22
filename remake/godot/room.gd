extends "res://lock.gd"
# A room of a house from inside (2026-12-22, first one: 593 = house A of Massan). Everything that differs from room to room is in rooms/room<N>.json;
# the walk data comes from tools/room_cells.py <N> (the user's ROM, local). Which room: journey "room", for tests LANDSTALKER_GODOT_ROOM=<N>.
# The original always looks from the south east and has only the two walls at the back. Here the camera turns freely: all four walls exist and
# the ones between the camera and the room fade out, with everything that hangs on them.
const FADE_WALL := 5.0                # per second
const FIRE := 1.5

var number := 593
var spec := {}
var walls := {}                       # "N" .. -> {parts: meshes, seen: 0..1, at: point on the wall, to: direction into the room}
var fire: OmniLight3D
var fire_t := 0.0
var middle := Vector3.ZERO            # of the room, metres

func _build_light() -> void:
	# warm light from the south east above (there is no roof, as in the original), glow from the fire pit, a little daylight through the door
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.014, 0.010, 0.009)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.70, 0.66, 0.70)
	env.ambient_light_energy = 0.42
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_white = 6.0
	env.ssao_enabled = true
	env.ssao_radius = 0.6
	env.ssao_intensity = 2.0
	env.glow_enabled = true
	env.glow_intensity = 0.35
	env.glow_bloom = 0.04
	env.adjustment_enabled = true
	env.adjustment_contrast = 1.12
	env.adjustment_saturation = 1.12
	var we := WorldEnvironment.new()
	we.environment = env
	var attr := CameraAttributesPractical.new()
	attr.dof_blur_far_enabled = true
	attr.dof_blur_amount = 0.05
	we.camera_attributes = attr
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.90, 0.76)
	sun.light_energy = 1.3
	sun.shadow_enabled = true
	sun.light_angular_distance = 0.0
	sun.directional_shadow_max_distance = 40.0
	sun.shadow_blur = 2.5
	sun.shadow_bias = 0.03
	sun.shadow_normal_bias = 1.0
	sun.rotation_degrees = Vector3(-54, 24, 0)
	add_child(sun)
	if spec.has("fire"):
		fire = OmniLight3D.new()
		fire.light_color = Color(1.0, 0.60, 0.30)
		fire.light_energy = FIRE
		fire.omni_range = 6.5
		fire.omni_attenuation = 1.1
		fire.shadow_enabled = true
		fire.shadow_blur = 2.0
		fire.position = _at(spec.fire[0], spec.fire[2], spec.fire[1])
		world.add_child(fire)
	var o: Array = spec.out.rect
	var day := SpotLight3D.new()
	day.light_color = Color(0.86, 0.93, 1.0)
	day.light_energy = 3.0
	day.spot_range = 7.0
	day.spot_angle = 38.0
	day.spot_attenuation = 0.8
	day.shadow_enabled = false
	var to := Vector2(spec.out.dir[0], spec.out.dir[1])
	var c := Vector2(o[0] + o[2] / 2.0, o[1] + o[3] / 2.0) + to * 30.0
	add_child(day)
	day.look_at_from_position(_at(c.x, c.y, 58.0) / CELL, _at(c.x - to.x * 62.0, c.y - to.y * 62.0, 0.0) / CELL, Vector3.UP)

func _at(x: float, y: float, z: float) -> Vector3:
	return Vector3(x - ORIGIN.x, FLOOR + z, y - ORIGIN.y)

func _put(base: String, file: String, missing: Array) -> Node3D:
	var n := _model(base, {"file": file})
	if n == null:
		if not missing.has(file): missing.append(file)
		return null
	world.add_child(n)
	return n

func _meshes(n: Node) -> Array:
	var l := n.find_children("*", "MeshInstance3D", true, false)
	if n is MeshInstance3D: l.append(n)
	return l

func _build_room(base: String) -> Array:
	var missing := []
	var b: Array = spec.inner
	middle = _at((b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0, 14.0) / CELL
	var fl := _put(base, spec.shell + "_Floor.glb", missing)
	if fl: fl.position = _at(0, 0, 0)
	for s in ["N", "W", "S", "E"]:
		var to: Vector3 = {"N": Vector3(0, 0, 1), "S": Vector3(0, 0, -1), "W": Vector3(1, 0, 0), "E": Vector3(-1, 0, 0)}[s]
		walls[s] = {"parts": [], "seen": 1.0, "to": to, "at": (_at(b[0], b[1], 0) if s in ["N", "W"] else _at(b[2], b[3], 0)) / CELL}
		var w := _put(base, spec.shell + "_Wall" + s + ".glb", missing)
		if w:
			w.position = _at(0, 0, 0)
			for m in _meshes(w):
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF     # the light must not change with the camera
				walls[s].parts.append(m)
				_window(m, s)
	_build_doorway()
	for e in spec.pieces:
		var n := _put(base, e.file, missing)
		if n == null: continue
		n.position = _at(e.x, e.y, e.get("z", 0.0))
		n.rotation_degrees.y = e.yaw
		n.scale = Vector3.ONE * e.get("size", 1.0)
		if e.has("wall"):
			walls[e.wall].parts.append_array(_meshes(n))
		if e.file.ends_with("Fire_Pit.glb"):
			for m in _meshes(n):
				for i in m.mesh.get_surface_count():
					var mat: Material = m.mesh.surface_get_material(i)
					if mat and mat.resource_name == "ember":
						mat = mat.duplicate()
						mat.emission_enabled = true
						mat.emission = Color(1.0, 0.30, 0.06)
						mat.emission_energy_multiplier = 1.6
						m.set_surface_override_material(i, mat)
	return missing

const DAYLIGHT := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform float seen = 1.0;
void fragment() {
	// bright haze outside: white blue above, warm grass light below, soft at the edge
	ALBEDO = mix(vec3(0.62, 0.72, 0.86), vec3(0.66, 0.60, 0.38), smoothstep(0.45, 1.0, UV.y)) * 1.15;
	ALPHA = seen;
}
"""
var haze: ShaderMaterial

const OUTSIDE := """
shader_type spatial;
render_mode cull_disabled;
// leaves behind a window: drawn only where the eye looks at them through the opening, so nothing sticks out beside the wall
uniform vec4 colour : source_color;
uniform vec3 hole;      // middle of the opening, metres
uniform vec3 into;      // direction into the room
uniform vec2 span;      // half width, half height
void fragment() {
	vec3 at = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 eye = CAMERA_POSITION_WORLD;
	vec3 way = at - eye;
	vec3 p = eye + way * (dot(hole - eye, into) / dot(way, into)) - hole;
	if (abs(p.y) > span.y || abs(dot(p, cross(into, vec3(0.0, 1.0, 0.0)))) > span.x) { discard; }
	ALBEDO = colour.rgb;
	ROUGHNESS = 0.8;
}
"""

func _window(m: MeshInstance3D, side: String) -> void:
	for w in spec.get("windows", []):
		if w[0] != side: continue
		var along: float = (w[1] + w[2]) / 2.0
		var b: Array = spec.inner
		var c := _at(b[0] if side == "W" else b[2], along, (w[3] + w[4]) / 2.0) if side in ["W", "E"] else _at(along, b[1] if side == "N" else b[3], (w[3] + w[4]) / 2.0)
		for i in m.mesh.get_surface_count():
			var old := m.mesh.surface_get_material(i)
			if old and old.resource_name.begins_with("Window_leaf"):
				var sm := ShaderMaterial.new()
				sm.shader = Shader.new()
				sm.shader.code = OUTSIDE
				sm.set_shader_parameter("colour", [Color(0.17, 0.48, 0.15), Color(0.25, 0.59, 0.19), Color(0.11, 0.34, 0.12)][int(old.resource_name.right(1))])
				sm.set_shader_parameter("hole", c / CELL)
				sm.set_shader_parameter("into", walls[side].to)
				sm.set_shader_parameter("span", Vector2((w[2] - w[1]) / 2.0 + 1.0, (w[4] - w[3]) / 2.0 + 1.0) / CELL)
				m.set_surface_override_material(i, sm)

func _build_doorway() -> void:
	# daylight in the door opening, seen only from inside (it belongs to the wall with the door)
	var o: Array = spec.out.rect
	var to := Vector2(spec.out.dir[0], spec.out.dir[1])
	var side: String = {Vector2(1, 0): "E", Vector2(-1, 0): "W", Vector2(0, 1): "S", Vector2(0, -1): "N"}[to]
	var q := QuadMesh.new()
	q.size = Vector2(22.0, 38.0)
	haze = ShaderMaterial.new()
	haze.shader = Shader.new()
	haze.shader.code = DAYLIGHT
	q.material = haze
	var n := MeshInstance3D.new()
	n.mesh = q
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	world.add_child(n)
	var b: Array = spec.inner
	var x: float = (b[2] if to.x > 0 else b[0]) + to.x * 9.5 if to.x != 0 else o[0] + o[2] / 2.0
	var y: float = (b[3] if to.y > 0 else b[1]) + to.y * 9.5 if to.y != 0 else o[1] + o[3] / 2.0
	n.position = _at(x, y, 18.5)
	n.rotation.y = atan2(to.x, to.y)
	walls[side].haze = n

func _ready() -> void:
	_take_journey()
	number = int(journey.get("room", 593))
	if OS.get_environment("LANDSTALKER_GODOT_ROOM") != "" and not journey.has("room"):   # test aid: this room when room.tscn is started directly
		number = int(OS.get_environment("LANDSTALKER_GODOT_ROOM"))
	spec = JSON.parse_string(FileAccess.get_file_as_string("res://rooms/room%d.json" % number))
	detail_mode = "near" if detail_mode == "" else detail_mode
	_parse_shot()
	world = Node3D.new()
	world.scale = Vector3.ONE / CELL
	add_child(world)
	_build_light()
	var base := OS.get_environment("LANDSTALKER_REMAKE_ASSETS")
	if base == "":
		base = OS.get_environment("HOME") + "/.landstalker_remake/assets"
	var missing := _build_room(base)
	var cells_path := base.path_join("rooms/room%d_cells.json" % number)
	if FileAccess.file_exists(cells_path):
		for c in JSON.parse_string(FileAccess.get_file_as_string(cells_path)).cells:
			cells[Vector2i(int(c[0]), int(c[1]))] = [int(c[2]) * 16.0, int(c[3]) != 0]
	else:
		missing.append(cells_path)
	# Nigel: the same steps as in massan.gd's _ready
	if OS.get_environment("LANDSTALKER_GODOT_NIGEL") != "":
		nigel = "nigel_study/%s/Nigel.glb" % OS.get_environment("LANDSTALKER_GODOT_NIGEL")
	hero = _model(base, {"file": nigel})
	world.add_child(hero)
	hero_ap = _find_player(hero)
	for c in hero_ap.get_animation_list():
		hero_ap.get_animation(c).loop_mode = Animation.LOOP_NONE if c in ONCE else Animation.LOOP_LINEAR
	for c in ["Jump", "LeapL", "LeapR"]:
		_flatten_jump(hero_ap.get_animation(c) if hero_ap.has_animation(c) else null)
	hero_ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	_setup_upper()
	_setup_friday(base)
	_parse_input_script()
	testing = shot.has("file") or not script_steps.is_empty()
	if shot.has("file"):
		Engine.max_physics_steps_per_frame = 1
	yaw = 45.0                            # the side the original looks from
	pitch = -32.0
	dist = 15.5
	if shot.has("file"):
		var p := OS.get_environment("LANDSTALKER_GODOT_SHOT").split(",")
		if p.size() > 2: yaw = float(p[2])
		if p.size() > 3: pitch = float(p[3])
		if p.size() > 4: dist = float(p[4])
	cam = Camera3D.new()
	cam.fov = 40.0
	cam.near = 0.05
	cam.far = 200.0
	add_child(cam)
	_build_ui(missing, base)
	help = label
	_setup_arc(base)
	talk_table = {}
	for k in spec.get("talk", {}):
		talk_table[int(k)] = spec.talk[k]
	_setup_npcs(base, cells_path)
	_setup_audio(base)
	_setup_talk()
	var i: Dictionary = spec.in
	_arrive(Vector2(i.at[0], i.at[1]), Vector2(i.dir[0], i.dir[1]), int(i.passes))
	var s := OS.get_environment("LANDSTALKER_GODOT_START")
	if s != "" and not journey.has("room"):
		pos = Vector3(float(s.get_slice(",", 0)) * 16 + 8, float(s.get_slice(",", 1)) * 16 + 8, 0)
		prev_pos = pos
		walk_left = 0
		dark = 0.0
		target = _hero_point()
	_update_camera()
	for w in walls.values():
		w.seen = 1.0 if _wanted(w) else 0.0
	_show_walls(0.0)
	_update_label()
	print("room %d: %d pieces, %d missing, %d people, in after %d ms" % [number, spec.pieces.size(), missing.size(), npcs.size(), Time.get_ticks_msec()])

func _pack() -> Dictionary:
	var j := super()
	j.from = spec.out.from
	j.hearts = journey.get("hearts", 4.0)
	return j

func _physics_process(dt: float) -> void:
	super(dt)
	var r: Array = spec.out.rect
	var inside := Rect2(r[0], r[1], r[2], r[3]).has_point(Vector2(pos.x, pos.y))
	if not inside:
		armed = true
	elif armed and leaving == "" and walk_left == 0:
		_leave(spec.out.scene, Vector2(spec.out.dir[0], spec.out.dir[1]))

func _hero_point() -> Vector3:
	# a small room: the picture stays near its middle and follows Nigel only a third of the way
	return super().lerp(middle, 0.65)

func _wanted(w: Dictionary) -> bool:
	return (cam.global_position - w.at).dot(w.to) > 0.0

func _show_walls(dt: float) -> void:
	for w in walls.values():
		w.seen = move_toward(w.seen, 1.0 if _wanted(w) else 0.0, dt * FADE_WALL)
		for m in w.parts:
			m.visible = w.seen > 0.01
			m.transparency = 1.0 - smoothstep(0.0, 1.0, w.seen)
		if w.has("haze"):
			w.haze.visible = w.seen > 0.01
			haze.set_shader_parameter("seen", smoothstep(0.0, 1.0, w.seen))

func _process(dt: float) -> void:
	super(dt)
	_show_walls(dt)
	if fire:
		fire_t += dt
		fire.light_energy = FIRE * (1.0 + 0.10 * sin(fire_t * 7.3) + 0.07 * sin(fire_t * 11.9 + 1.0) + 0.05 * sin(fire_t * 23.0 + 2.0))

func _update_label() -> void:
	super()
	if label and label.text != "":
		label.text = "%s\n" % spec.title + label.text.get_slice("\n", 1) + "\n" + label.text.get_slice("\n", 2)
