extends Node3D
# Project-Friday remake, Godot front end step 1 (2026-12-20, user: 'mach mal Schritt 1'):
# a viewer for the finished style-C models (Massan house, Massan villagers, Nigel with his 16 clips)
# on a meadow, warm sun with soft shadows, free orbit camera (the remake camera turns freely, user 2026-12-20).
# No game link yet. The models are loaded at run time from the player's own folder (never in git):
#   $LANDSTALKER_REMAKE_ASSETS or ~/.landstalker_remake/assets
# Sizes: the models are built in game units (16 per cell, Nigel ~32 high); the world root is scaled 1/16
# so one cell = one metre for the camera, shadows and fog.
# Test aid: LANDSTALKER_GODOT_SHOT=<file.png>[,frames[,yaw[,pitch[,dist[,clip]]]]] renders, saves one picture and quits.

const CELL := 16.0

# what stands where (cells, relative to the house centre; yaw in degrees; anim = clip to loop)
const LAYOUT := [
	{"file": "massan_house/massan_house_A.glb", "pos": Vector2(0, 0), "yaw": 0.0, "anim": "", "centre": true},
	{"file": "nigel_study/shoulder02/Nigel.glb", "pos": Vector2(1.0, 4.2), "yaw": 20.0, "anim": "Stand", "hero": true},
	{"file": "massan_villager/Massan.glb", "pos": Vector2(-2.2, 3.8), "yaw": 40.0, "anim": "Stand"},
	{"file": "massan_woman/ochre/Massan.glb", "pos": Vector2(3.4, 2.6), "yaw": -40.0, "anim": "Stand"},
	{"file": "massan_child/Massan_Kind.glb", "pos": Vector2(-0.8, 5.4), "yaw": 10.0, "anim": "Walk"},
	{"file": "massan_bear01/Massan.glb", "pos": Vector2(4.2, -1.0), "yaw": -70.0, "anim": "Walk"},
]

var world: Node3D
var cam: Camera3D
var yaw := 35.0
var pitch := -32.0
var dist := 13.0
var target := Vector3(0.6, 1.2, 1.6)
var hero_player: AnimationPlayer
var hero_clips: PackedStringArray = []
var hero_clip := 0
var label: Label
var shot := {}
var frame := 0
var dragging := false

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
	for e in LAYOUT:
		var n := _load_glb(base + "/" + e["file"])
		if n == null:
			missing.append(e["file"])
			continue
		n.position = Vector3(e["pos"].x * CELL, 0, e["pos"].y * CELL)
		if e.get("centre", false):   # models built at their place in the room (e.g. massan_house_vc): put the footprint centre on pos
			var bb := _aabb(n, Transform3D.IDENTITY)
			n.position -= Vector3(bb.get_center().x, 0, bb.get_center().z)
		n.rotation_degrees.y = e["yaw"]
		world.add_child(n)
		var ap := _find_player(n)
		if ap:
			for c in ap.get_animation_list():
				ap.get_animation(c).loop_mode = Animation.LOOP_LINEAR
			if e["anim"] != "" and ap.has_animation(e["anim"]):
				ap.play(e["anim"])
		if e.get("hero", false) and ap:
			hero_player = ap
			hero_clips = ap.get_animation_list()
			hero_clip = max(0, hero_clips.find("Stand"))
	cam = Camera3D.new()
	cam.fov = 40.0
	cam.near = 0.05
	cam.far = 400.0
	add_child(cam)
	_build_ui(missing, base)
	if shot.has("clip") and hero_player and hero_player.has_animation(shot["clip"]):
		hero_clip = hero_clips.find(shot["clip"])
		hero_player.play(shot["clip"])
	_update_camera()
	_update_label()
	print("godot viewer: models in after %d ms" % Time.get_ticks_msec())

func _parse_shot() -> void:
	var s := OS.get_environment("LANDSTALKER_GODOT_SHOT")
	if s == "":
		return
	var p := s.split(",")
	shot["file"] = p[0]
	shot["frames"] = int(p[1]) if p.size() > 1 else 90
	if p.size() > 2: yaw = float(p[2])
	if p.size() > 3: pitch = float(p[3])
	if p.size() > 4: dist = float(p[4])
	if p.size() > 5: shot["clip"] = p[5]

func _load_glb(path: String) -> Node3D:
	# a glb is read once (slow: Nigel is 35 MB) and kept as a Godot scene in ~/.landstalker_remake/godot_cache;
	# the cache is used while it is newer than the glb
	if not FileAccess.file_exists(path):
		push_warning("missing model: " + path)
		return null
	var cdir := OS.get_environment("HOME") + "/.landstalker_remake/godot_cache"
	DirAccess.make_dir_recursive_absolute(cdir)
	var key := path.replace(OS.get_environment("HOME"), "").replace("/", "_").replace(".glb", ".scn")
	var cpath := cdir + "/" + key
	if FileAccess.file_exists(cpath) and FileAccess.get_modified_time(cpath) >= FileAccess.get_modified_time(path):
		var ps := ResourceLoader.load(cpath, "", ResourceLoader.CACHE_MODE_IGNORE) as PackedScene
		if ps:
			return ps.instantiate() as Node3D
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	if doc.append_from_file(path, st) != OK:
		push_warning("cannot read: " + path)
		return null
	var n := doc.generate_scene(st) as Node3D
	if n:
		_own(n, n)
		var pk := PackedScene.new()
		if pk.pack(n) == OK:
			ResourceSaver.save(pk, cpath)
	return n

func _own(root: Node, n: Node) -> void:
	for c in n.get_children():
		c.owner = root
		_own(root, c)

func _aabb(n: Node, xf: Transform3D) -> AABB:
	var r := AABB()
	var first := true
	var t := xf
	if n is Node3D:
		t = xf * (n as Node3D).transform
	if n is MeshInstance3D and (n as MeshInstance3D).mesh:
		r = t * (n as MeshInstance3D).mesh.get_aabb()
		first = false
	for c in n.get_children():
		var b := _aabb(c, t)
		if b.size != Vector3.ZERO:
			r = b if first else r.merge(b)
			first = false
	return r

func _find_player(n: Node) -> AnimationPlayer:
	if n is AnimationPlayer:
		return n
	for c in n.get_children():
		var r := _find_player(c)
		if r:
			return r
	return null

func _build_environment() -> void:
	# style C: warm sun, soft shadows, ambient occlusion, gentle glow, a little depth of field
	var env := Environment.new()
	var sky := Sky.new()
	var sm := ProceduralSkyMaterial.new()
	sm.sky_top_color = Color(0.42, 0.62, 0.88)
	sm.sky_horizon_color = Color(0.86, 0.84, 0.76)
	sm.ground_bottom_color = Color(0.30, 0.34, 0.22)
	sm.ground_horizon_color = Color(0.70, 0.72, 0.58)
	sky.sky_material = sm
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.8
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_white = 6.0
	env.ssao_enabled = true
	env.ssao_radius = 0.6
	env.ssao_intensity = 1.6
	env.glow_enabled = true
	env.glow_intensity = 0.35
	env.glow_bloom = 0.05
	var we := WorldEnvironment.new()
	we.environment = env
	var attr := CameraAttributesPractical.new()
	attr.dof_blur_far_enabled = true
	attr.dof_blur_far_distance = 30.0
	attr.dof_blur_far_transition = 20.0
	attr.dof_blur_amount = 0.06
	we.camera_attributes = attr
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.9, 0.76)
	sun.light_energy = 1.35
	sun.shadow_enabled = true
	sun.light_angular_distance = 1.5
	sun.directional_shadow_max_distance = 60.0
	sun.shadow_blur = 1.5
	sun.rotation_degrees = Vector3(-48, -35, 0)
	add_child(sun)

func _build_ground() -> void:
	var pm := PlaneMesh.new()
	pm.size = Vector2(60, 60) * CELL
	var mat := StandardMaterial3D.new()
	var nt := NoiseTexture2D.new()
	var noise := FastNoiseLite.new()
	noise.frequency = 0.05
	nt.noise = noise
	nt.seamless = true
	var grad := Gradient.new()
	grad.set_color(0, Color(0.30, 0.50, 0.20))
	grad.set_color(1, Color(0.44, 0.64, 0.28))
	nt.color_ramp = grad
	mat.albedo_texture = nt
	mat.uv1_scale = Vector3(14, 14, 1)
	mat.roughness = 1.0
	pm.material = mat
	var mi := MeshInstance3D.new()
	mi.mesh = pm
	world.add_child(mi)

func _build_ui(missing: Array, base: String) -> void:
	var cl := CanvasLayer.new()
	add_child(cl)
	label = Label.new()
	label.position = Vector2(12, 8)
	label.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8))
	label.add_theme_constant_override("shadow_offset_x", 1)
	label.add_theme_constant_override("shadow_offset_y", 1)
	cl.add_child(label)
	if missing.size() > 0:
		var w := Label.new()
		w.position = Vector2(12, 740)
		w.add_theme_color_override("font_color", Color(1, 0.5, 0.4))
		w.text = "Missing in " + base + ":\n" + "\n".join(missing)
		cl.add_child(w)

func _update_label() -> void:
	if shot.size() > 0:
		label.text = ""
		return
	var clip: String = hero_clips[hero_clip] if hero_clips.size() > 0 else "-"
	label.text = "Nigel: %s  (%d / %d)\nA / Space: next clip   B / Backspace: previous\nRight stick / mouse drag: turn the camera   L2 R2 / wheel: zoom   left stick / WASD: move\nStart / Esc: quit" % [clip, hero_clip + 1, hero_clips.size()]

func _next_clip(d: int) -> void:
	if hero_player == null or hero_clips.size() == 0:
		return
	hero_clip = (hero_clip + d + hero_clips.size()) % hero_clips.size()
	hero_player.play(hero_clips[hero_clip], 0.2)
	_update_label()

func _update_camera() -> void:
	pitch = clamp(pitch, -85.0, -5.0)
	dist = clamp(dist, 3.0, 60.0)
	var b := Basis.from_euler(Vector3(deg_to_rad(pitch), deg_to_rad(yaw), 0))
	cam.position = target + b * Vector3(0, 0, dist)
	cam.look_at(target, Vector3.UP)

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
			JOY_BUTTON_A: _next_clip(1)
			JOY_BUTTON_B: _next_clip(-1)
			JOY_BUTTON_START: get_tree().quit()
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		match ev.keycode:
			KEY_SPACE: _next_clip(1)
			KEY_BACKSPACE: _next_clip(-1)
			KEY_ESCAPE: get_tree().quit()

func _process(dt: float) -> void:
	# pad: right stick turns, left stick moves the look point, triggers zoom
	var rx := Input.get_joy_axis(0, JOY_AXIS_RIGHT_X)
	var ry := Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y)
	var lx := Input.get_joy_axis(0, JOY_AXIS_LEFT_X)
	var ly := Input.get_joy_axis(0, JOY_AXIS_LEFT_Y)
	var zt := Input.get_joy_axis(0, JOY_AXIS_TRIGGER_RIGHT) - Input.get_joy_axis(0, JOY_AXIS_TRIGGER_LEFT)
	if abs(rx) > 0.15: yaw -= rx * 120.0 * dt
	if abs(ry) > 0.15: pitch -= ry * 80.0 * dt
	if abs(zt) > 0.1: dist *= 1.0 - zt * 1.2 * dt
	var mv := Vector2(lx if abs(lx) > 0.15 else 0.0, ly if abs(ly) > 0.15 else 0.0)
	if Input.is_key_pressed(KEY_A): mv.x -= 1
	if Input.is_key_pressed(KEY_D): mv.x += 1
	if Input.is_key_pressed(KEY_W): mv.y -= 1
	if Input.is_key_pressed(KEY_S): mv.y += 1
	if mv.length() > 0:
		var fwd := Vector3(-sin(deg_to_rad(yaw)), 0, -cos(deg_to_rad(yaw)))
		var right := Vector3(cos(deg_to_rad(yaw)), 0, -sin(deg_to_rad(yaw)))
		target += (right * mv.x - fwd * mv.y) * 6.0 * dt
	_update_camera()
	if shot.size() > 0:
		frame += 1
		if frame % 30 == 0:
			print("godot viewer: frame %d at %d ms" % [frame, Time.get_ticks_msec()])
		if frame == shot["frames"]:
			var img := get_viewport().get_texture().get_image()
			img.save_png(shot["file"])
			print("godot viewer: picture ", shot["file"])
			get_tree().quit()
