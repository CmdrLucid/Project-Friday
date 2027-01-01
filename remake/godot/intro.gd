extends "res://massan.gd"
# THE OPENING (2026-12-24, user: 'Mach bitte gleich das Intro von Anfang an'): Jypta (139 140 141), the harbour town Kalva (142), the flight (143); then route.gd goes on with the ledge 148.
# Everything moves as in the original, frame by frame: tools/intro_tracks.py wrote down where each figure stands (rooms/intro.json) and the sound (music/intro.wav); the clock of this film is the music.
# Nigel moves with the game's own means since the user's first look (2026-12-24): hero, jump, sword over the legs, flap and tail of the pack and Friday's way out of it and in are massan.gd; one logic pass per frame of the original (_hero_pass).
# Ours are the stages (recipes/intro_stages.py, tools/dock_room.py kalva), the camera, Friday's flights and the ride on the bird.   Any button twice (or held) skips.
# Test aids: LANDSTALKER_GODOT_INTRO=frame starts there; LANDSTALKER_GODOT_FILM=name,every,count takes pictures (every = 3900:4000:4200 = just at these frames, named after them; in between nothing is drawn, so it is quick).
const RATE := 60.0
const DIR := [Vector2(0, -1), Vector2(1, 0), Vector2(0, 1), Vector2(-1, 0)]
const CAST := {0: "nigel_study/charm01/Nigel.glb", 1: "old_man/OldMan.glb", 14: "massan_animals/Dog.glb", 11: "townsfolk/Man_Red.glb", 12: "townsfolk/Woman_Red.glb", 13: "townsfolk/Girl.glb", 79: "townsfolk/Woman_Brown.glb", 80: "townsfolk/Man_Brown.glb",
	20: "shrine_movers/Ball_Large.glb", 21: "shrine_movers/Platform_Drip.glb", 22: "shrine_movers/Crate_Iron.glb", 53: "nole_things/Raft.glb", 82: "ink/Ink.glb", 105: "kayla/Kayla.glb", 106: "wally/Wally.glb", 139: "monsters/Golem_Green.glb", 221: "intro_stages/Jypta_Idol.glb"}
const IN_AT := 4640.0
const SHOWN := [1, 5, 6]                  # captions: the places and the title; the names of the people who made the original stay with the original
# camera, a cut where two entries are one frame apart: [frame, yaw, pitch, distance, what it follows (number of the figure, or a place x, y, z), shift up]
const SHOTS := {
	139: [[640, -78, -6, 30, [50, 12.5, 215], 0], [860, -78, -6, 28, [50, 12.5, 205], 0], [930, -66, -12, 15, 0, 26], [1010, -60, -16, 12, 0, 18], [1110, -74, -8, 13, 0, 30], [1240, -66, -12, 14, 0, 24], [1330, -50, -20, 15, 0, 14], [1445, -30, -26, 18, 0, 8]],
	140: [[1496, 40, -22, 15, 0, 16], [1700, 45, -30, 17, 0, 10], [1960, 45, -26, 18, 0, 6], [2300, 38, -24, 19, 0, 14], [2700, 45, -28, 18, 0, 8], [2960, 50, -20, 14, 0, 14]],
	141: [[3026, 38, -18, 15, 0, 14], [3230, 42, -22, 15, 0, 14], [3380, 46, -26, 14, 0, 12], [3500, 30, -16, 11, 0, 18], [3578, 24, -14, 10, 0, 20], [3579, -78, -7, 7.6, 0, 24], [3790, -84, -4, 6.4, 0, 25]],
	142: [[3854, 58, -20, 13, 0, 16], [3930, 52, -24, 17, 0, 14], [4050, 45, -32, 36, [27, 16, 32], 0], [4150, 45, -28, 24, 0, 10], [4330, 45, -40, 19, 0, 12], [4680, 45, -36, 17, 0, 12], [4800, 38, -26, 14, [9.5, 17, 50], 0], [4910, 45, -30, 17, [13, 16, 74], 0], [5090, 52, -17, 5.4, [15.0, 15.6, 97], 0], [5388, 48, -15, 4.5, [15.0, 15.6, 97], 0], [5389, 12, -12, 4.4, [15.0, 15.6, 97], 0], [5538, 10, -12, 4.2, [15.0, 15.6, 97], 0], [5539, 54, -15, 4.4, [15.0, 15.6, 97], 0], [6050, 46, -13, 3.7, [15.0, 15.6, 97], 0], [6084, 8, -10, 3.9, [15.7, 15.6, 101], 0], [6212, 4, -9, 3.7, [15.7, 15.6, 101], 0], [6213, -4, -8, 3.2, [16.15, 15.6, 102], 0], [6321, -2, -8, 3.0, [16.15, 15.6, 102], 0], [6322, 24, -9, 3.5, [15.7, 15.6, 101], 0], [6419, 22, -9, 3.4, [15.7, 15.6, 101], 0],
		[6420, 62, -20, 13, [13, 18, 56], 0], [6635, 70, -16, 10, [13, 20.5, 52], 0], [6636, 172, -30, 6.2, [13.7, 22, 54], 0], [6700, 170, -26, 4.6, [15.1, 22.0, 57], 0], [6905, 168, -24, 4.0, [15.1, 22.0, 57], 0], [6906, 176, -26, 5.0, [13.2, 22.2, 54], 0], [7059, 172, -26, 4.7, [13.2, 22.2, 54], 0],
		[7060, 0, -9, 3.7, [15.7, 15.6, 101], 0], [7300, -4, -8, 3.2, [16.15, 15.6, 102], 0], [7559, -2, -8, 3.0, [16.15, 15.6, 102], 0], [7560, 26, -10, 3.9, [15.7, 15.6, 101], 0], [7827, 10, -9, 3.4, [15.7, 15.6, 101], 0], [7828, 30, -9, 3.3, [15.7, 15.6, 101], 0], [7953, 28, -9, 3.1, [15.7, 15.6, 101], 0], [7954, 170, -26, 4.4, [15.1, 22.0, 57], 0], [8090, 168, -25, 4.1, [15.1, 22.0, 57], 0], [8231, 170, -30, 6.0, [13.7, 22, 54], 0], [8232, 40, -24, 12, [11.8, 19, 50], 0], [8322, 38, -23, 11, [11.0, 18.4, 52], 0], [8323, 20, -18, 7, 0, 18], [8590, 40, -36, 14, 0, 12], [8840, 50, -34, 15, 0, 10], [8899, 45, -30, 17, [28, 24, 40], 0], [8919, 47, -30, 16.4, [28, 24, 40], 0], [8920, 14, -10, 4.6, [30.5, 26.5, 56], 0], [9049, 20, -9, 4.0, [30.5, 26.5, 56], 0], [9050, 60, -24, 12, 0, 16], [9180, 76, -12, 4.9, [27.05, 28.8, 48], 0], [9304, 72, -11, 4.6, [27.05, 28.8, 48], 0], [9305, 46, -10, 3.9, [27.05, 28.8, 48], 0], [9590, 52, -10, 3.5, [27.05, 28.8, 48], 0], [9591, 94, -4, 2.9, [27.05, 29.15, 54], 0], [9750, 88, -4, 2.5, [27.05, 29.15, 54], 0], [9751, 50, -10, 3.9, [27.05, 28.8, 48], 0], [10006, 44, -10, 3.9, [27.05, 28.8, 48], 0], [10007, 88, -4, 2.9, [27.05, 29.15, 54], 0], [10118, 90, -4, 2.5, [27.05, 29.15, 54], 0], [10119, 44, -10, 3.9, [27.05, 28.8, 48], 0], [10585, 54, -10, 3.7, [27.05, 28.8, 48], 0], [10586, 94, -4, 2.9, [27.05, 29.15, 54], 0], [10843, 88, -4, 2.5, [27.05, 29.15, 54], 0], [10844, 50, -10, 3.9, [27.05, 28.8, 48], 0], [11220, 46, -10, 3.9, [27.05, 28.8, 48], 0], [11221, 92, -8, 4.0, [27.05, 28.8, 48], 0], [11442, 86, -8, 3.7, [27.05, 28.8, 48], 0], [11443, 48, -10, 3.9, [27.05, 28.8, 48], 0], [11640, 52, -10, 3.9, [27.05, 28.8, 48], 0], [11735, 50, -20, 10, 0, 30]]}
var film := {}
var f := 640.0
var room := -1
var stage: Node3D
var actors: Array[Dictionary] = []
var player: AudioStreamPlayer
var env: Environment
var sun: DirectionalLight3D
var veil: ColorRect
var box: PanelContainer
var label_: Label
var cap: Label
var hint: Label
var base := ""
var eye := {}
var mate: Dictionary = {}                 # Friday beside the bird (143); in the town she is massan.gd's flyer
var lead: Dictionary = {}                 # Nigel in `actors`
var air: Array = []                       # his jumps: [frame of the pose 0, first frame on the ground, frame he leaves it]
var strokes: Array = []                   # frames at which he draws the sword
var walks_in := {}                        # figure -> [frame it really begins to move, way, units per frame, frames before]
var pivot := preload("res://pivot.gd").new()
var pass_n := -1
var nearer := Vector2.ZERO
var from_near := Vector2.ZERO
var in_jump: Array = []
var grip_n := -1
var rustle: AudioStreamPlayer
var Vine := preload("res://vine.gd")
var bird: Dictionary = {}
var skip_t := 0.0
var presses := 0
var ending := 0.0
var shoot := []
var shot_n := 0
var begin := 640.0
var beat := 0
var playing := {}                         # who -> acting.gd
var stands := {}                          # who -> {look, turn, mood} of the last cue
var fay: OmniLight3D
var cue := 0
var shot_i := 0
var page_ := ""
var order := []
var glow: OmniLight3D                     # a little warm light goes with him through the dark

func _ready() -> void:
	base = preload("res://where.gd").assets()
	detail_mode = "near"
	Kalva.prepare(base)
	film = JSON.parse_string(FileAccess.get_file_as_string(base.path_join("rooms/intro.json")))
	var lang: String = preload("res://where.gd").lang()
	texts = JSON.parse_string(FileAccess.get_file_as_string(lang.path_join("en_tone.json"))).get("strings", {})
	names = JSON.parse_string(FileAccess.get_file_as_string(lang.path_join("names.json")))
	_build_environment()
	idle_wait = 1 << 30
	idle_left = idle_wait
	for n in get_children():
		if n is WorldEnvironment: env = n.environment
		if n is DirectionalLight3D: sun = n
	cam = Camera3D.new()
	cam.fov = 40.0
	cam.near = 0.05
	cam.far = 700.0
	add_child(cam)
	_build_screen()
	if OS.get_environment("LANDSTALKER_GODOT_INTRO") != "": begin = float(OS.get_environment("LANDSTALKER_GODOT_INTRO"))
	if OS.get_environment("LANDSTALKER_GODOT_FILM") != "": shoot = Array(OS.get_environment("LANDSTALKER_GODOT_FILM").split(","))
	f = begin
	var w := base.path_join("music/intro.wav")
	if FileAccess.file_exists(w) and shoot.is_empty():
		player = AudioStreamPlayer.new()
		player.bus = "Music"
		player.stream = AudioStreamWAV.load_from_file(w)
		player.volume_db = -4.0
		add_child(player)
		player.play((f - 640.0) / RATE)
	var v := base.path_join("sounds/vine.wav")
	if FileAccess.file_exists(v) and shoot.is_empty():
		rustle = AudioStreamPlayer.new()
		rustle.stream = AudioStreamWAV.load_from_file(v)
		rustle.volume_db = -4.0
		add_child(rustle)

var tick_n := -99
func _tick() -> void:                      # sounds/vine.wav: cut out of the original by tools/intro_tracks.py, which leaves it out of intro.wav
	if pass_n - tick_n < 10 and pass_n >= tick_n: return      # when he hurries only every second hand
	tick_n = pass_n
	if rustle:
		rustle.pitch_scale = randf_range(0.95, 1.06)
		rustle.play()
	if OS.get_environment("LANDSTALKER_GODOT_STAND") != "": print("grip: %d z %.0f" % [pass_n, pos.z])

func _build_screen() -> void:
	var cl := CanvasLayer.new()
	add_child(cl)
	veil = ColorRect.new()
	veil.color = Color.BLACK
	veil.set_anchors_preset(Control.PRESET_FULL_RECT)
	cl.add_child(veil)
	box = PanelContainer.new()                # the text box of the game (massan.gd)
	var sb := StyleBoxFlat.new()
	sb.bg_color = preload("res://look.gd").BOX
	sb.border_color = Color(0.62, 0.54, 0.86, 0.85)
	sb.set_border_width_all(3)
	sb.set_corner_radius_all(14)
	sb.set_content_margin_all(22)
	box.add_theme_stylebox_override("panel", sb)
	label_ = Label.new()
	label_.add_theme_font_size_override("font_size", 34)
	label_.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label_.add_theme_color_override("font_color", Color(0.96, 0.95, 1.0))
	label_.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.6))
	label_.add_theme_constant_override("shadow_offset_x", 2)
	label_.add_theme_constant_override("shadow_offset_y", 2)
	box.add_child(label_)
	box.visible = false
	cl.add_child(box)
	cap = Label.new()
	cap.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	cap.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	cap.set_anchors_preset(Control.PRESET_FULL_RECT)
	cap.add_theme_color_override("font_color", Color(1.0, 0.94, 0.78))
	cap.add_theme_color_override("font_outline_color", Color(0.10, 0.05, 0.02))
	cl.add_child(cap)
	hint = Label.new()
	hint.text = "Noch einmal druecken: Vorspann ueberspringen"
	hint.add_theme_font_size_override("font_size", 24)
	hint.add_theme_color_override("font_outline_color", Color.BLACK)
	hint.add_theme_constant_override("outline_size", 8)
	hint.position = Vector2(40, 30)
	hint.visible = false
	cl.add_child(hint)

func _at(x: float, y: float, z: float) -> Vector3:
	return Vector3(x, z, y) / CELL

func _put(file: String, x := 0.0, y := 0.0, z := 0.0, yaw_ := 0.0, size := 1.0) -> Node3D:
	var n := _model(base, {"file": file.trim_prefix("game/near/")})
	if n == null:
		push_warning("intro: missing " + file)
		return null
	stage.add_child(n)
	n.position = _at(x, y, z)
	n.rotation_degrees.y = yaw_
	n.scale = Vector3.ONE * size / CELL
	return n

func _sea(x0: float, y0: float, x1: float, y1: float, z: float, size: float) -> void:
	var w := 128.0 * size
	for i in ceili((x1 - x0) / w):
		for j in ceili((y1 - y0) / w): _put("harbour_ground/Sea_128.glb", x0 + w * (i + 0.5), y0 + w * (j + 0.5), z, 0, size)

# a wood in one go: the trees near the stage (cells, radius) with the full model and shadows, all others with the small one
func _wood(trees: Array, middle: Vector2, near: float) -> void:
	for far in [false, true]:
		var some := trees.filter(func(t): return (Vector2(t[0], t[1]).distance_to(middle) > near) == far)
		var n := _load_glb(base.path_join("game/%s/massan_square/Pine.glb" % ("far" if far else "near")))
		if n == null and far: n = _load_glb(base.path_join("game/near/massan_square/Pine.glb"))      # no small trees on this machine
		if n == null or some.is_empty(): continue
		stage.add_child(n)
		for m in n.find_children("*", "MeshInstance3D", true, false):
			var inst := m as MeshInstance3D
			var own := n.global_transform.affine_inverse() * inst.global_transform
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = inst.mesh
			mm.instance_count = some.size()
			for i in some.size():
				var t: Array = some[i]
				mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, deg_to_rad(t[3])).scaled(Vector3.ONE * t[4] / CELL), _at(t[0], t[1], t[2])) * own)
			var x := MultiMeshInstance3D.new()
			x.multimesh = mm
			x.material_override = inst.get_active_material(0) if inst.mesh.get_surface_count() == 1 else null
			if far: x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			stage.add_child(x)
		n.queue_free()

# ---- the stages --------------------------------------------------------------------------------------------------------
func _enter(s: Dictionary) -> void:
	var clock := Time.get_ticks_msec()
	room = int(s.room)
	_leave_mainland()
	if stage: stage.queue_free()
	stage = Node3D.new()
	add_child(stage)
	actors.clear()
	mate = {}
	bird = {}
	lead = {}
	playing.clear()
	stands.clear()
	cue = 0
	page_ = ""
	fly_look = NAN
	hero = null
	hero_ap = null
	friday = null
	flyer = null
	flap_parts = []
	upper = {}
	arc.clear()
	cut = ""
	clip = ""
	ease_n = 0
	ease_i = 0
	fly_mode = ""
	fly_home = false
	friday_f = -1.0
	tail_f = -1.0
	without_her = true
	pass_n = -1
	nearer = Vector2.ZERO
	solid = false
	world = Node3D.new()                      # the space of massan.gd: units of the height map
	stage.add_child(world)
	world.scale = Vector3.ONE / CELL
	world.position = Vector3(ORIGIN.x, -FLOOR, ORIGIN.y) / CELL
	eye = {}
	var out := room in [139, 142, 143]
	env.background_mode = Environment.BG_SKY if out and env.sky else Environment.BG_COLOR
	if not out: env.background_color = Color(0.010, 0.013, 0.012) if room == 140 else Color(0.004, 0.008, 0.026)
	elif env.sky == null: env.background_color = Color(0.62, 0.78, 0.90)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.74, 0.80, 0.92) if out else Color(0.62, 0.70, 0.64) if room == 140 else Color(0.50, 0.60, 0.92)
	env.ambient_light_energy = 0.55 if out else 0.50 if room == 140 else 0.62
	if out and env.sky and env.sky.sky_material is ProceduralSkyMaterial:      # below the horizon there is only sea here
		var m := env.sky.sky_material as ProceduralSkyMaterial
		m.ground_horizon_color = Color(0.52, 0.70, 0.82)
		m.ground_bottom_color = Color(0.16, 0.40, 0.58)
		m.sky_top_color = Color(0.24, 0.50, 0.82)
		m.sky_horizon_color = Color(0.74, 0.87, 0.95)
	env.fog_enabled = true
	env.fog_light_color = Color(0.70, 0.83, 0.92) if out else Color(0.012, 0.018, 0.015) if room == 140 else Color(0.008, 0.02, 0.07)
	env.fog_density = 0.0020 if out else 0.022
	env.fog_sky_affect = 0.0
	env.fog_height = 0.0 if room == 140 else 1.5      # the shafts go down into the dark: neither walls nor pillars show an end (user 2026-12-24: 'der Boden sieht sonst komisch aus')
	env.fog_height_density = 0.0 if out else 0.16
	sun.light_color = Color(1.0, 0.93, 0.80) if out else Color(0.86, 1.0, 0.82) if room == 140 else Color(0.62, 0.74, 1.0)
	sun.light_energy = 1.25 if out else 0.95 if room == 140 else 0.70
	sun.rotation_degrees = Vector3(-36, -64, 0) if room == 139 else Vector3(-50, 24, 0) if out else Vector3(-62, 24, 0)
	glow = null
	if room in [140, 141]:
		glow = OmniLight3D.new()
		glow.light_color = Color(1.0, 0.86, 0.66)
		glow.light_energy = 1.5
		glow.omni_range = 7.0
		stage.add_child(glow)
	match room:
		139:
			_put("intro_stages/Jypta_Out.glb")
			_put("intro_stages/Jypta_Goat.glb", 816.5, 200.0, 262.0)
			_sea(-9000, -9000, 9000, 9000, -44, 9.0)
			var r := RandomNumberGenerator.new()
			r.seed = 139
			var trees := []
			for k in 620:
				var x := r.randf_range(33.5, 92)
				var y := r.randf_range(-32, 56)
				if x < 64 and y > 8.5 and y < 20.5 or x > 49 and x < 65 and y > -1 and y < 27: continue
				if y > 20 and y < 30 and x < 47 and r.randf() < 0.55: continue
				trees.append([x * 16, y * 16, -1.0, r.randf_range(0, 360), r.randf_range(1.0, 1.7)])
			_wood(trees, Vector2(620, 200), 260.0)
		140: _put("intro_stages/Jypta_Deep.glb")
		141:
			_put("intro_stages/Jypta_Vault.glb")
			for q in [[11, 25, 130], [22, 25, 90], [33, 25, 150], [9, 34, 120], [9, 42, 150], [42, 30, 220], [42, 38, 180]]: _lamp(q[0] * 16, q[1] * 16 + 14, q[2], Color(0.30, 0.52, 1.0), 3.2, 14.0)
			_lamp(14 * 16, 32.5 * 16 + 20, 262, Color(1.0, 0.82, 0.45), 2.4, 6.0)
		142:
			var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(base.path_join("rooms/out142.json")))
			var land := Kalva.there(base)
			var ground := _put("outdoor_ground/Out142.glb")
			if land:
				if ground: _bare(ground, ["town_grass", "town_blade"])
				_mainland()
			var trees := []
			for i in d.items:
				if str(i[0]).ends_with("Pine.glb") and (absf(i[1] - 454.4) + absf(i[2] - 484.8) < 2.0 or absf(i[1] - 444.8) + absf(i[2] - 504.0) < 2.0): continue      # these two would stand between the camera and the two who hide
				if str(i[0]).ends_with("Pine.glb"): trees.append([i[1], i[2], i[3], i[4], i[5]])
				else: _put(str(i[0]), i[1], i[2], i[3], i[4], i[5])
			if land: trees = trees.filter(func(t): return not _on_lawn(d.ground, t))      # the block of cells full of pines was the wood; now there is a country
			_wood(trees, Vector2(300, 280), 330.0)
			if not land: _sea(-7000, -7000, 9000, 9000, 2.0, 8.0)
			for q in [[134, 244, 82], [256, 158, 104]]: _lamp(q[0], q[1], q[2], Color(1.0, 0.74, 0.42), 1.6, 5.0)      # lights in the two staircases
		143: _sky_ride()
	for w in s.who:
		if not CAST.has(int(w.type)) or room == 143: continue
		if int(w.type) == 0:
			_new_hero(w)
			continue
		var n := _put(CAST[int(w.type)])
		if n == null: continue
		var ap := _find_player(n)
		if ap:
			for c in ap.get_animation_list(): ap.get_animation(c).loop_mode = Animation.LOOP_NONE if c in ["Slash", "LeapL", "LeapR", "Jump", "PickUp", "PutDown"] else Animation.LOOP_LINEAR
		n.visible = false
		if ap and _acts(int(w.type), n): ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL      # advanced below, then acting.gd lays its part over the clip
		actors.append({"i": int(w.i), "type": int(w.type), "a": int(w.a), "t": w.t, "node": n, "ap": ap, "clip": "", "since": 0.0, "pos": Vector3.ZERO, "dir": 0, "drop": {20: 0.0}.get(int(w.type), 0.0)})
	walks_in.clear()
	for a in actors:
		if a.type == 0 and room != 142: _find_start(a, a.a, 60)
		elif a.type == 1 and room == 142: _find_start(a, 4940, 26)
	if room == 142:
		var first: float = walks_in[1][0] - 46.0 + AFTER      # he comes out of the terrace door behind the old man and is there when they begin to talk
		walks_in[0] = [5118.0, DIR[2], 1.0, 5118.0 - first, 2]
		air.append([OFF_RAFT + BEHIND, OFF_RAFT + BEHIND + 26.0, OFF_RAFT + BEHIND])      # off the raft and up to the quay, like the old man
		air.append([4112.0 + BEHIND, 4134.0 + BEHIND, 4112.0 + BEHIND])
	if room == 143: mate = {"node": _put("friday/anim02/Friday.glb"), "ap": null}
	if not mate.is_empty() and mate.node:
		mate.ap = _find_player(mate.node)
		if mate.ap and mate.ap.has_animation("Fly"):
			mate.ap.get_animation("Fly").loop_mode = Animation.LOOP_LINEAR
			mate.ap.play("Fly")
			if _acts(FRI, mate.node): mate.ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	if room == 143 and bird.get("rider") and _acts(0, bird.rider): playing[0].seated = true
	print("intro: room %d, %d figures, frame %d, built in %d ms" % [room, actors.size(), int(f), Time.get_ticks_msec() - clock])

# ---- the mainland round the harbour (142, user 2026-12-25): kalva.gd + tools/landscape_kalva.py ----
const Kalva := preload("res://kalva.gd")
var kalva: Node3D
var home: MeshInstance3D                  # the mainland behind the bird (143)
var before := {}                          # settings of the other rooms, given back when the town is left
func _on_lawn(cells: Array, t: Array) -> bool:
	if lawn.is_empty():
		for c in cells: if c[2] == "g": lawn[Vector2i(int(c[0]), int(c[1]))] = true
	return lawn.has(Vector2i(floori(t[0] / 16.0), floori(t[1] / 16.0)))
var lawn := {}

func _bare(n: Node3D, without: Array) -> void:      # the same model without some of its surfaces
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		var own := ArrayMesh.new()
		for i in m.mesh.get_surface_count():
			var mat: Material = m.get_active_material(i)
			if (m.mesh.surface_get_material(i).resource_name if m.mesh.surface_get_material(i) else "") in without: continue
			own.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, m.mesh.surface_get_arrays(i))
			own.surface_set_material(own.get_surface_count() - 1, mat)
		for i in m.get_surface_override_material_count(): m.set_surface_override_material(i, null)
		m.mesh = own
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF      # 60000 triangles that threw one shadow, that of the mole: a box does it (kalva.gd)

# the painted sky is only seen: what shines back on figures and stone stays the plain sky the film was lit with
const OLD_LIGHT := """
	if (AT_CUBEMAP_PASS) {
		float up = 1.0 - acos(clamp(d.y, -1.0, 1.0)) / (PI * 0.5);
		col = up >= 0.0 ? mix(vec3(0.507, 0.730, 0.888), vec3(0.047, 0.214, 0.638), clamp(1.0 - pow(1.0 - up, 6.667), 0.0, 1.0)) : mix(vec3(0.233, 0.448, 0.638), vec3(0.022, 0.133, 0.296), clamp(1.0 - pow(1.0 + up, 50.0), 0.0, 1.0));
	}
"""
func _mainland() -> void:
	kalva = Kalva.new()
	stage.add_child(kalva)
	kalva.build(base, self)
	var we: WorldEnvironment = find_children("*", "WorldEnvironment", false, false)[0]
	before = {"dark": env.ssao_intensity, "blur": we.camera_attributes, "sky": env.sky.sky_material, "far": cam.far, "split": [sun.directional_shadow_mode, sun.directional_shadow_split_1, sun.directional_shadow_max_distance], "haze": env.fog_aerial_perspective, "msaa": get_viewport().msaa_3d}
	we.camera_attributes = null               # the haze does it; the rest as route.gd _lighter
	cam.far = 1500.0
	env.fog_light_color = Color(0.66, 0.79, 0.95)
	env.fog_density = 0.0022
	env.fog_aerial_perspective = 0.35
	var sky := ShaderMaterial.new()
	sky.shader = Shader.new()
	sky.shader.code = SKY_SHADER.replace("	COLOR = col;", OLD_LIGHT + "	COLOR = col;").replace("TIME", "40.0")      # clouds that stand: moving ones would have the light of the sky reckoned anew in every picture
	env.sky.sky_material = sky
	RenderingServer.environment_set_ssao_quality(RenderingServer.ENV_SSAO_QUALITY_VERY_LOW, true, 0.5, 2, 30, 70)
	RenderingServer.directional_shadow_atlas_set_size(4096, true)
	RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_LOW)
	get_viewport().msaa_3d = Viewport.MSAA_2X
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_split_1 = 0.38
	sun.directional_shadow_max_distance = 46.0

func _leave_mainland() -> void:           # everything as the other rooms want it
	if kalva == null: return
	kalva.leave()
	kalva = null
	if not is_inside_tree(): return
	var we: WorldEnvironment = find_children("*", "WorldEnvironment", false, false)[0]
	we.camera_attributes = before.blur
	env.ssao_enabled = true
	env.ssao_intensity = before.dark
	env.sky.sky_material = before.sky
	env.fog_aerial_perspective = before.haze
	cam.far = before.far
	sun.directional_shadow_mode = before.split[0]
	sun.directional_shadow_split_1 = before.split[1]
	sun.directional_shadow_max_distance = before.split[2]
	get_viewport().msaa_3d = before.msaa
	RenderingServer.environment_set_ssao_quality(RenderingServer.ENV_SSAO_QUALITY_MEDIUM, true, 0.5, 2, 50, 300)
	RenderingServer.directional_shadow_atlas_set_size(ProjectSettings.get_setting("rendering/lights_and_shadows/directional_shadow/size"), true)
	RenderingServer.directional_soft_shadow_filter_set_quality(ProjectSettings.get_setting("rendering/lights_and_shadows/directional_shadow/soft_shadow_filter_quality"))

func _exit_tree() -> void:                # also when it is skipped in the middle of the town
	_leave_mainland()
	Kalva.forget()

func _lamp(x: float, y: float, z: float, col: Color, power: float, far: float) -> void:
	var l := OmniLight3D.new()
	l.light_color = col
	l.light_energy = power
	l.omni_range = far
	l.position = _at(x, y, z)
	stage.add_child(l)

# ---- the figures ---------------------------------------------------------------------------------------------------------
func _sample(a: Dictionary, at: float) -> Array:
	var k := clampf(at - a.a, 0.0, a.t.size() / 6 - 1.0)
	var i := int(k)
	var j := mini(i + 1, a.t.size() / 6 - 1)
	var p := Vector3(a.t[6 * i], a.t[6 * i + 1], a.t[6 * i + 2])
	var q := Vector3(a.t[6 * j], a.t[6 * j + 1], a.t[6 * j + 2])
	return [p.lerp(q, k - i) if p.distance_to(q) < 40.0 else p, int(a.t[6 * i + 3]), int(a.t[6 * i + 4]), int(a.t[6 * i + 5]), q - p]

func _clip(a: Dictionary, name: String, speed := 1.0, blend := 0.12, hold := -1.0) -> void:
	if a.ap == null or not a.ap.has_animation(name): return
	if a.clip != name:
		a.clip = name
		a.since = f
		a.ap.play(name, blend)
	a.ap.speed_scale = speed
	if hold >= 0.0:
		a.ap.speed_scale = 0.0
		a.ap.seek(minf(hold, a.ap.get_animation(name).length - 0.01), true)

# ---- Nigel: one pass per frame of the original ------------------------------------------------------------------------------
func _new_hero(w: Dictionary) -> void:
	hero = _model(base, {"file": CAST[0]})
	if hero == null: return
	world.add_child(hero)
	hero_ap = _find_player(hero)
	for c in hero_ap.get_animation_list(): hero_ap.get_animation(c).loop_mode = Animation.LOOP_NONE if c in ONCE else Animation.LOOP_LINEAR
	for c in ["Jump", "LeapL", "LeapR", "CarryJump"]: _flatten_jump(hero_ap.get_animation(c) if hero_ap.has_animation(c) else null)
	if hero_ap.has_animation("CarryJump"): _flatten_load(hero_ap.get_animation("CarryJump"))
	hero_ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	_setup_upper()
	Vine.add(hero_ap, skel)
	_setup_friday(base)
	_setup_arc(base)
	_acts(0, hero)
	if flyer: _acts(FRI, flyer)
	hero.visible = false
	lead = {"i": int(w.i), "type": 0, "a": int(w.a), "t": w.t, "node": hero, "ap": hero_ap, "clip": "", "since": 0.0, "pos": Vector3.ZERO, "dir": 0}
	actors.append(lead)
	air = []
	strokes = []
	var n: int = w.t.size() / 6
	var k := 0
	while k < n - 1:                          # a jump rises by 4 at once (JumpAcceleration); lifts do 1
		var up: float = w.t[6 * (k + 1) + 2] - w.t[6 * k + 2]
		if up >= 2.9 and up < 8.0 and int(w.t[6 * k + 4]) != 64:
			var e := k + 14
			while e < n - 1 and (int(w.t[6 * e + 4]) in [32, 36, 40] or absf(w.t[6 * e + 2] - w.t[6 * (e - 1) + 2]) > 1.1): e += 1
			while e > k + 2 and w.t[6 * e + 2] == w.t[6 * (e - 1) + 2]: e -= 1      # the first frame at the height he lands on
			air.append([int(w.a) + k, int(w.a) + e, int(w.a) + k])
			k = e
		elif k + 5 < n and w.t[6 * (k + 5) + 2] - w.t[6 * k + 2] <= -6.9 and int(w.t[6 * k + 4]) != 64:      # runs off a ledge and falls: only the second half of the jump
			var e := k + 5
			while e < n - 1 and w.t[6 * e + 2] < w.t[6 * (e - 1) + 2]: e += 1
			while e > k + 2 and w.t[6 * e + 2] == w.t[6 * (e - 1) + 2]: e -= 1
			air.append([int(w.a) + k - 12, int(w.a) + e, int(w.a) + k])
			k = e
		k += 1
	for i in range(1, n):
		if int(w.t[6 * i + 4]) == 56 and int(w.t[6 * i - 2]) != 56: strokes.append(int(w.a) + i - 5)

# Climbing went by in a rush (one unit per frame, then he stood and waited): the way up takes the time of the waiting too.  [frame of the film, frame of the recording]
const SLOW := {140: [[1716, 1716], [1722, 1722], [1938, 1828], [1946, 1946], [2844, 2844], [2846, 2872], [2874, 2900], [2935, 2957], [2936, 2958]]}      # and at the end he has time left to walk into the cave mouth (LEAVES)
const LEAVES := {140: [2936, Vector3(308, 523, 128), 3]}      # from this frame on he goes on in this direction
func _warp(n: float) -> float:
	if not SLOW.has(room): return n
	var K: Array = SLOW[room]
	if n <= K[0][0] or n >= K[-1][0]: return n
	for i in K.size() - 1:
		if n < K[i + 1][0]: return lerpf(K[i][1], K[i + 1][1], (n - K[i][0]) / float(K[i + 1][0] - K[i][0]))
	return n

# Who stands in a doorway at the beginning of a room came out of nowhere: he walks in from the dark behind it (user 2026-12-24)
func _find_start(a: Dictionary, from: int, before: int) -> void:
	var k: int = maxi(from - a.a, 0)
	var n: int = a.t.size() / 6
	if a.type == 1 or room == 142:            # first frame on the terrace
		while k < n - 2 and int(a.t[6 * k + 2]) != 80: k += 1
	while k < n - 2 and Vector2(a.t[6 * k + 6] - a.t[6 * k], a.t[6 * k + 7] - a.t[6 * k + 1]).length() < 0.2: k += 1
	var d := int(a.t[6 * (k + 1) + 3])
	walks_in[a.type] = [a.a + k, DIR[d], 1.0 if a.type == 1 else 2.0, before, d]

func _track(a: Dictionary, n: float) -> Array:
	var s := _way(a, n)
	if room == 142 and a.type in [0, 1]:
		if absf(s[0].z - 80.0) < 0.5 and s[0].y < 183.4: s[0].z = 80.0 + _steps_down(s[0].y)
		# Both follow the retimed path. The original pose flags can already say Stand at the door.
		if n >= 4134.0 + (BEHIND if a.type == 0 else 0.0) and n < walks_in[0][0]:
			var delta: Vector3 = _way(a, n + 1.0)[0] - s[0]
			var motion := Vector2(delta.x, delta.y)
			if motion.length() < 2.0:  # skip the hidden change of staircase
				s[2] = 8 if motion.length() > 0.15 else 0
				s[4] = Vector3(motion.x, motion.y, 0)
				s.append(motion)
	return s

# In the original he runs past the old man and waits at the door; the old man knows the way, so he goes behind him, up the stairs too (user 2026-12-24)
const BEHIND := 38.0                     # frames
const STROLL := 0.78                     # both walk so much slower than the original, else the empty house would be in the picture for four seconds
func _stroll(n: float) -> float:
	return n if n < 4160.0 or n > 4905.0 else 4160.0 + (n - 4160.0) * STROLL
# Both come on the raft (user 2026-12-24: 'der alte Mann und Nigel sollten gemeinsam am Floss sein'): in the original Nigel already waits on the quay.  The old man stands before him, jumps off first, Nigel does the same after him.
const ON_RAFT := {1: Vector2(-6, 6), 0: Vector2(6, -7)}
const OFF_RAFT := 4066.0                 # the old man leaves it
func _with_raft(who: int, n: float) -> Array:
	for o in actors:
		if o.type != 53: continue
		var r := _sample(o, n)
		var way := Vector3(r[4].x, r[4].y, 0)
		return [Vector3(r[0].x + ON_RAFT[who].x, r[0].y + ON_RAFT[who].y, 8.0), r[1], 4, 0, way]
	return []

# Up on the terrace he comes out of the door behind the old man and walks like him to his place (in the original he runs there; user 2026-12-24: 'laeuft Nigel auf einmal statt zu gehen')
const TALK_AT := Vector3(248, 248, 80)
const AFTER := 32.0                      # frames behind the old man
func _to_the_talk(n: float) -> Array:
	for o in actors:
		if o.type != 1: continue
		var turn := 5047.0                    # here the old man is at y 236 and goes to the left; Nigel goes straight on
		var m := n - AFTER
		if m < turn: return _way(o, m)
		var e: Vector3 = _way(o, turn)[0]
		var p := e.move_toward(TALK_AT, m - turn)
		var way := Vector3(TALK_AT.x - e.x, TALK_AT.y - e.y, 0).normalized() if p.distance_to(TALK_AT) > 0.5 else Vector3.ZERO
		return [p, 2 if way != Vector3.ZERO else 3, 8, 4 * (int(n / 4.0) % 8), way]
	return []

# Kayla and her two go in by the street door, one after the other (user 2026-12-24: 'laufen nicht in den Hauseingang, sondern durch die Wand')
const DOOR := Vector2(134, 300)
const TO_DOOR := {106: 8226.0, 105: 8232.0, 82: 8250.0}      # who starts when
const INTO := 1.9                        # units per frame
const GONE := 8850.0
func _by_the_door(a: Dictionary, n: float) -> Array:
	var from := Vector2({105: 216.0, 106: 200.0, 82: 200.0}[a.type] + BACK[a.type].x, {105: 296.0, 106: 280.0, 82: 296.0}[a.type] + BACK[a.type].y)
	var s := maxf(0.0, (n - TO_DOOR[a.type]) * INTO)
	var l := from.distance_to(DOOR)
	var p := from.move_toward(DOOR, s) if s < l else Vector2(DOOR.x, DOOR.y - (s - l))
	var way := Vector2.ZERO if s <= 0.0 else (DOOR - from).normalized() if s < l else Vector2(0, -1)
	return [Vector3(p.x, p.y, 32.0 + _steps_up(p.y)), 0 if s > 0.0 else 3, 8, 4 * (int(n / 4.0) % 8), Vector3(way.x, way.y, 0) * INTO, way]

func _way(a: Dictionary, n: float) -> Array:
	if room == 142 and a.type == 1 and n < OFF_RAFT + 20.0:
		var s := _with_raft(1, minf(n, OFF_RAFT))
		if n < OFF_RAFT: return s
		var g := _sample(a, n)
		g[0] = s[0].lerp(g[0], (n - OFF_RAFT) / 20.0)
		g[0].z = _sample(a, n)[0].z
		return g
	if a.type == 0 and room == 142 and n < walks_in[0][0] - walks_in[0][3]:
		if n < OFF_RAFT: return _with_raft(0, n)
		for o in actors:
			if o.type != 1: continue
			var s := _way(o, n - BEHIND)
			var p: Vector3 = s[0]
			if n < OFF_RAFT + BEHIND:            # he steps to the edge the old man has jumped from
				var h: Vector3 = _with_raft(0, n)[0]
				var g: Vector3 = _with_raft(1, n)[0]
				var way := (g - h) / BEHIND
				return [h.lerp(g, (n - OFF_RAFT) / BEHIND), 3, 8, 4 * (int(n / 4.0) % 8), way]
			return [p, s[1], 8, 4 * (int(n / 4.0) % 8), Vector3(DIR[s[1]].x, DIR[s[1]].y, 0) * STROLL]
	if a.type == 0 and room == 142 and n < walks_in[0][0]: return _to_the_talk(n)
	if BACK.has(a.type) and room == 142 and n >= 8226.0 and n < GONE: return _by_the_door(a, n)
	if a.type == 0 and LEAVES.has(room) and n >= LEAVES[room][0]:
		var l: Array = LEAVES[room]
		var v: Vector2 = DIR[l[2]] * 2.0
		return [l[1] + Vector3(v.x, v.y, 0) * (n - l[0]), l[2], 8, 4 * (int(n / 4.0) % 8), Vector3(v.x, v.y, 0)]
	if a.type == 1 and room == 142: n = _stroll(n)
	if a.type == 1 and room == 142 and (n > 4584.0 and n < walks_in[1][0]): return _stairs(a, n)
	if BACK.has(a.type) and room == 142 and n < 6700.0: return _round_the_house(a, n)
	if a.type == 0: n = _warp(n)
	if walks_in.has(a.type):
		var w: Array = walks_in[a.type]
		if n < w[0] and n > w[0] - w[3]:
			var s := _sample(a, maxf(w[0], a.a))
			var v: Vector2 = w[1] * w[2]
			return [s[0] - Vector3(v.x, v.y, 0) * (w[0] - n), w[4], 8, 4 * (int(n / 4.0) % 8), Vector3(v.x, v.y, 0)]
	return _sample(a, n)

func _seen(a: Dictionary, n: float) -> bool:
	if room == 142 and BACK.has(a.type) and n >= 8226.0 and n < GONE: return _by_the_door(a, n)[0].y > 246.0
	if walks_in.has(a.type) and n > walks_in[a.type][0] - walks_in[a.type][3] and n <= walks_in[a.type][0]: return true
	if room == 142 and BACK.has(a.type) and n < 6424.0: return false      # the three wait at the edge of the map from the beginning: not to be seen before they come (user)
	if room == 142 and a.type == 1 and n > 4640.0 and n < walks_in[1][0]: return _stroll(n) < 4672.0 or n > walks_in[1][0] - 46.0      # inside the house
	if a.type == 0 and LEAVES.has(room): return n >= a.a
	return n >= a.a and n < a.a + a.t.size() / 6

func _under_him(p: Vector3, n: float) -> float:      # the top of the platform he stands on: he rides exactly on it (in the recording it is one frame ahead)
	for b in actors:
		if b.type == 21 and _seen(b, n):
			var q: Vector3 = _sample(b, n)[0]
			if absf(p.x - q.x) < 15.5 and absf(p.y - q.y) < 15.5 and absf(p.z - q.z - 16.0) < 3.5: return q.z + 16.3
	return -1.0

func _lean(p: Vector3, n: float) -> Vector2:      # how far he has to move to stand well on the nearest platform under him
	var best := Vector2(99, 99)
	var many := 0
	for b in actors:
		if b.type == 21 and _seen(b, n):
			var q: Vector3 = _sample(b, n)[0]
			var d := Vector2(p.x - q.x, p.y - q.y)
			if absf(d.x) < 15.5 and absf(d.y) < 15.5 and absf(p.z - q.z - 16.0) < 3.5:
				many += 1
				if d.length() < best.length(): best = d
	return Vector2.ZERO if many != 1 else best.clampf(-1.0, 1.0) - best

# ---- crate and statue (141): the original lets them jump onto his palms; here the lifting and laying down of the game (PickUp / PutDown, hands.gd), user 2026-12-24 ----------
# While the platform carries him up past the crate his hands stay on it (the pass of PickUp follows from the height), then he swings it up; what he holds lies on the bone "Load base".
const LIFT_HIGH := [[40, 0.8], [45, 4.4], [50, 9.4], [55, 15.1], [60, 21.0], [65, 26.7], [70, 30.9]]      # pass of PickUp -> height of his palms
const CRATE := {"reach": 3312, "lift": 3325, "held": 3342, "lower": 3356, "down": 3374, "from": Vector3(280, 520, 144), "to": Vector3(264, 520, 160)}
const IDOL := {"reach": 3523, "from": Vector3(216, 520, 208)}
func _palms(high: float) -> float:
	for i in LIFT_HIGH.size() - 1:
		if high < LIFT_HIGH[i + 1][1]: return lerpf(LIFT_HIGH[i][0], LIFT_HIGH[i + 1][0], clampf(inverse_lerp(LIFT_HIGH[i][1], LIFT_HIGH[i + 1][1], high), 0.0, 1.0))
	return 70.0

func _hands_at(n: float, z: float) -> Array:      # clip and pass while his hands work, [] = nothing to do
	if room != 141: return []
	if n >= CRATE.reach and n < CRATE.lift: return ["PickUp", _palms(CRATE.from.z - z)]
	if n >= CRATE.lift and n < CRATE.held: return ["PickUp", minf(47.5 + 2.4 * (n - CRATE.lift), 92.0)]
	if n >= CRATE.lower and n <= CRATE.down: return ["PutDown", 8.0 + 1.5 * (n - CRATE.lower)]
	if n >= IDOL.reach and n < IDOL.reach + 46: return ["PickUp", minf(14.0 + 1.75 * (n - IDOL.reach), 92.0)]
	return []

func _load_place(a: Dictionary) -> void:           # 0 = where it stands, 1 = on his palms
	var bone: Vector3 = (skel.global_transform * skel.get_bone_global_pose(skel.find_bone("Load base"))).origin
	var rest: Vector3 = IDOL.from if a.type == 221 else CRATE.from if f < CRATE.lower else CRATE.to
	var part := 0.0
	if a.type == 221: part = smoothstep(30.0, 42.0, 14.0 + 1.75 * (f - IDOL.reach))
	elif f < CRATE.lower: part = smoothstep(CRATE.lift, CRATE.lift + 9.0, f)
	else: part = 1.0 - smoothstep(20.0, 35.0, 8.0 + 1.5 * (f - CRATE.lower))
	a.node.position = _at(rest.x, rest.y, rest.z).lerp(bone, part)

func _hero_pass(n: int) -> void:
	for who in [0, FRI]:
		if playing.has(who): playing[who].before()
	var a := lead
	hero.visible = _seen(a, n)
	var s := _track(a, n)
	var p: Vector3 = s[0]
	var state: int = s[2]
	if room == 142 and n > IN_AT and n < walks_in[0][0] - walks_in[0][3] and p.y < 214.0: hero.visible = false      # up the stairs of the house (the original lifts him through the roof)
	var jump: Array = []
	var landed := 99
	for q in air:
		if _warp(n) >= q[2] and _warp(n) < q[1]: jump = q
		elif n >= q[1] and n - q[1] < landed: landed = n - q[1]
	if jump.is_empty() and state != 64:
		var top := _under_him(p, n)
		if top > 0.0: p.z = top
	# the platforms are hardly wider than his feet: he stands nearer to their middle than the box of the original, and a jump leads him there already in the air
	if jump.is_empty():
		nearer = nearer.move_toward(_lean(p, n) if state != 64 else Vector2.ZERO, 1.4)
	else:
		if jump != in_jump: from_near = nearer
		var land := _lean(_sample(a, jump[1])[0], jump[1])
		nearer = from_near.lerp(land, clampf((_warp(n) - jump[2]) / maxf(jump[1] - jump[2], 1.0), 0.0, 1.0))
	in_jump = jump
	p += Vector3(nearer.x, nearer.y, 0)
	prev_pos = p if pass_n < 0 or p.distance_to(pos) > 30.0 else pos
	pos = p
	a.pos = p
	a.dir = s[1]
	var face := atan2(DIR[s[1]].x, DIR[s[1]].y)
	if s.size() > 5 and s[5].length() > 0.15: face = atan2(s[5].x, s[5].y)
	var turned := _turned(0, face, n)
	# He hears the stone, turns through the camera side, then pushes off already facing downhill.
	if room == 139 and n >= 1218 and n < 1243: turned = -PI / 2
	if pass_n >= 0 and jump.is_empty() and state in [0, 4] and cut == "" and p.distance_to(prev_pos) < 0.15:
		facing = pivot.advance(facing, turned, (1.0 if n < 1218 else -1.0) if room == 139 else 0.0)
	else:
		pivot.clear()
		facing = face if pass_n < 0 else lerp_angle(facing, turned, 0.28 if turned == face else 0.11) if absf(angle_difference(facing, turned)) < 0.9 else rotate_toward(facing, turned, 0.075)
	if OS.get_environment("LANDSTALKER_GODOT_TURNS") != "" and n % 4 == 0: print("turn: %d film %d wanted %d body %d legs %s her %s" % [n, roundi(rad_to_deg(face)), roundi(rad_to_deg(turned)), roundi(rad_to_deg(facing)), clip, fly_mode])      # test aid: which way he turns
	pass_n = n
	vel = Vector2(pos.x - prev_pos.x, pos.y - prev_pos.y)
	# the sword lies over whatever the legs do, as in the game
	for q in strokes:
		if n == q: _start_cut("Slash", 0.0, 4, true)
	if cut != "":
		cut_f += 1.0
		if cut_f >= CUTS[cut]["end"]: cut = ""
	var pace := Vector2(s[4].x, s[4].y).length()
	var walking := state in [8, 12, 24, 28] and pace > 0.15      # a platform that carries him moves him too, but then the original stands
	var want := "Stand"
	var at := -1.0
	var speed := 1.0
	grounded = jump.is_empty()
	if not grounded:
		want = "CarryJump" if state in [16, 20, 24, 28, 40] else (clip if clip in ["LeapL", "LeapR"] else _leap_side()) if pace > 0.5 else (clip if clip in AIR else "Jump")
		var t: float = _warp(n) - jump[0]
		var whole: float = jump[1] - jump[0]
		at = TAKEOFF + t if t < 12.0 else lerpf(APEX, TOUCHDOWN, clampf((t - 12.0) / maxf(whole - 12.0, 1.0), 0.0, 1.0))
	elif state == 64:
		want = "VineUp"
		if grip_n >= 0 and floori(pos.z / Vine.PER * 2.0) != grip_n or grip_n < 0: _tick()      # a hand closes: the sound of the original, at our pace
		grip_n = floori(pos.z / Vine.PER * 2.0)
		at = fposmod(pos.z / Vine.PER, 1.0) * Vine.LONG * 60.0
	elif state in [16, 20, 24, 28]:
		want = "CarryWalk" if walking else "Carry"
		speed = 1.6
	elif walking:
		want = "Run" if pace > 1.4 else "Walk"
		speed = pace / 1.5 if want == "Run" else 1.0
	elif landed < RECOVERY and clip in ["LeapL", "LeapR", "Jump"]:
		want = "Jump"
		at = TOUCHDOWN + landed
	var hands := _hands_at(n, p.z)
	if not hands.is_empty() and grounded:
		want = hands[0]
		at = hands[1]
		speed = 1.0
	if state != 64: grip_n = -1
	if want != clip:
		if want in ["PickUp", "PutDown"]: _snap(9)
		elif clip == "PutDown": _snap(16)
		if (want == "VineUp") != (clip == "VineUp") or clip in AIR and not want in AIR: _snap(8)
		if want in AIR and want != "Jump" or want in AIR and clip not in AIR: hero_ap.play(want, 0.055, 0.0)
		elif want in AIR or want in ["VineUp", "PickUp", "PutDown"] or clip in ["PickUp", "PutDown"]: hero_ap.play(want, 0.0, 0.0)
		else: hero_ap.play(want, 0.10)
		if want == "Run" and clip in ["LeapL", "LeapR"]: hero_ap.seek((0.0 if clip == "LeapL" else RUN_CYCLE / 2.0) / 60.0, true)
		clip = want
	hero_ap.speed_scale = speed
	if at >= 0.0: hero_ap.seek(at / 60.0, true)
	_her_times(n)
	_pose_hero()
	if want == "Stand": pivot.pose(self, stands.get(0, {}).get("look") == null)
	if room == 139 and n >= 1148 and n < 1250:
		var alarm := smoothstep(1148, 1172, n) * (1.0 - smoothstep(1218, 1243, n))
		_pitch_limb(skel.find_bone("Head"), -0.32 * alarm)
		_pitch_limb(skel.find_bone("Body"), -0.12 * alarm + 0.26 * smoothstep(1223, 1242, n) * (1.0 - smoothstep(1242, 1250, n)))
	if OS.get_environment("LANDSTALKER_GODOT_STAND") != "" and grounded and state != 64 and hero.visible: _stand_check(n)
	_update_arc()
	if playing.has(0):
		playing[0].hold = move_toward(playing[0].hold, 0.35 if walking or not grounded else 1.0, 0.06)
		_perform(0, 1.0 / 60.0)
	if playing.has(FRI):
		fly_look = _turned(FRI, facing + 0.55, n) if stands.has(FRI) else NAN
		if fly_mode == "hover" and flyer.visible: _perform(FRI, 1.0 / 60.0)

# test aid LANDSTALKER_GODOT_STAND=1: how far his soles are off what is really built below him (stage and platforms), every 6th frame
var solid := false
func _stand_check(n: int) -> void:
	if not solid:
		solid = true
		for m in stage.find_children("*", "MeshInstance3D", true, false):
			if hero.is_ancestor_of(m) or flyer != null and flyer.is_ancestor_of(m): continue
			if actors.any(func(b): return b.type != 21 and b.node.is_ancestor_of(m)): continue
			m.create_trimesh_collision()
		return
	if n % 6 != 0: return
	var space := get_world_3d().direct_space_state
	var L := []
	for o in [Vector2(0, 0), Vector2(3, 3), Vector2(-3, -3), Vector2(3, -3), Vector2(-3, 3)]:
		var h := space.intersect_ray(PhysicsRayQueryParameters3D.create(_at(pos.x + o.x, pos.y + o.y, pos.z + 14.0), _at(pos.x + o.x, pos.y + o.y, pos.z - 30.0)))
		L.append("-" if h.is_empty() else "%.1f" % (h.position.y * CELL - pos.z))
	print("stand: %d room %d (%.0f, %.0f, %.0f) %s ground %s" % [n, room, pos.x, pos.y, pos.z, clip, " ".join(L)])

# 6072: she comes flying out of nowhere and hides behind him; about 8416 into his pack (they run), about 9166 out again; 11701 off to the bird.  Out and in are her own clips of the game: they take their time, so they begin earlier
func _her_times(n: int) -> void:
	if room != 142 or flyer == null: return
	if n >= 6052 and without_her and n < 8400:
		hover_at = Vector3.INF
		_friday_is_out()
		if n < 6080: fly_pos = Vector3(pos.x - 210.0 - ORIGIN.x, pos.z + 130.0 + FLOOR, pos.y + 90.0 - ORIGIN.y)
	if n >= 8400: without_her = false
	if without_her: return
	hover_at = pos + (Vector3(19, 5, 21) if n < 8400 else Vector3(-3, 14, 20))      # beside him where the camera sees her
	if n > 11690: hover_at += Vector3(40, -90, 150) * smoothstep(11690.0, 11736.0, n)
	if n == 8372 and fly_mode == "hover": _call_friday()
	if n == 9036 and fly_mode == "": _call_friday()
	if n > 9200 and n < 11600 and fly_mode == "": _friday_is_out()      # the film was begun in the middle (test aid)

func _update_actors(dt: float) -> void:
	_cues()
	if not lead.is_empty():
		var now := int(f) + 1                 # his passes run one ahead: drawn between the last two he is where everything else is at f (he hung one frame behind the platforms: sank in when they rose, floated when they went down; user 2026-12-24)
		if pass_n < 0 or now - pass_n > 12: pass_n = -1 if pass_n < 0 else now - 2
		if pass_n < 0: _hero_pass(now - 1)
		while pass_n < now: _hero_pass(pass_n + 1)
		var q := prev_pos.lerp(pos, clampf(f - now + 1.0, 0.0, 1.0))
		hero.position = Vector3(q.x - ORIGIN.x, q.z + FLOOR, q.y - ORIGIN.y)
		hero.rotation.y = facing
		_place_flyer()
	for a in actors:
		if a.type == 0: continue
		var n: Node3D = a.node
		n.visible = _seen(a, f) and not (a.type == 20 and f < 1096.0)
		if a.type == 139 and room == 141:          # three guards of stone stand in his way; each falls to pieces under one stroke
			_guard(a, strokes[a.i - 1] + 9 if a.i <= strokes.size() else 1 << 30)
			continue
		if a.type in [22, 221] and room == 141:
			if n.visible: _load_place(a)
			continue
		if a.type == 22 and room == 142: n.visible = false       # the box that lifts him through the house in the original, unseen there too
		if not n.visible: continue
		var s := _track(a, f)
		var p: Vector3 = s[0]
		var step := Vector2(s[4].x, s[4].y).length()
		if step > 0.15 and a.type != 20 and int(s[2]) != 8 and not _steps_on(a, int(f)): step = 0.0      # carried, not walking: the old man on his raft
		if a.type == 20:                          # user: it comes out of the doorway behind him and rolls (in the original it drops from above, where nobody sees it)
			if f < 1171.0: p = Vector3(752.0 + 2.0 * (1171.0 - f), 200.0, 144.0)
			elif f > 1412.0: p.z = 30.0 - 0.35 * pow(f - 1410.0, 2.0)
			if not a.has("roll"):
				a.roll = Basis.IDENTITY
				a.pos = p
			var way := Vector3(p.x - a.pos.x, 0, p.y - a.pos.y)
			if way.length() < 40.0 and way.length() > 0.001: a.roll = Basis(Vector3(way.z, 0, -way.x).normalized(), way.length() / BALL) * a.roll
			var b: Basis = a.roll.scaled(Vector3.ONE / CELL)
			n.transform = Transform3D(b, _at(p.x, p.y, p.z + BALL) - b * Vector3(0, BALL, 0))      # turns about its middle (the model's zero is its foot: it hopped)
		elif a.type == 53: n.position = _at(p.x, p.y, p.z + 2.5 + 0.8 * sin(f * 0.05))
		elif a.type == 21: n.position = _at(p.x, p.y, p.z + 16.0)
		else:
			p += _aside(a)
			n.position = _at(p.x, p.y, p.z)
		a.pos = p
		a.dir = s[1]
		if a.type in [1, 11, 12, 13, 14, 79, 80, 82, 105, 106, 53]:
			var face := atan2(DIR[s[1]].x, DIR[s[1]].y)
			if s.size() > 5 and s[5].length() > 0.1: face = atan2(s[5].x, s[5].y)
			if step < 0.15: face = _turned(a.type, face, int(f))
			n.rotation.y = lerp_angle(n.rotation.y, face, 1.0 - exp(-dt * 9.0)) if a.has("seen") else face
			a.seen = true
			if a.ap:
				# His short cane-assisted steps need a quicker cadence than the other walkers.
				var pace := step * 1.85 if room == 142 and a.type == OLD else step / 1.2
				_clip(a, "Run" if step > 1.4 and a.ap.has_animation("Run") else "Walk" if step > 0.15 else "Stand", clampf(pace, 0.8, 1.8) if step > 0.15 else 1.0)
			if a.ap and playing.has(a.type):
				playing[a.type].before()
				a.ap.advance(dt)
				playing[a.type].hold = move_toward(playing[a.type].hold, 0.4 if step > 0.15 else 1.0, dt * 4.0)
				_perform(a.type, dt)
	if OS.get_environment("LANDSTALKER_GODOT_RIDES") != "" and not lead.is_empty() and hero.visible:      # test aid: him against the platform under him, as drawn
		for b in actors:
			if b.type != 21 or not b.node.visible: continue
			var d: Vector3 = (hero.global_position - b.node.global_position) * CELL
			if absf(d.x) < 16.0 and absf(d.z) < 16.0 and absf(d.y) < 7.0: print("ride: %d nr %d  off %.1f %.1f  high %.2f  %s %s" % [int(f), b.i, d.x, d.z, d.y, clip, "air" if not grounded else ""])
	if room == 142 and flyer:                 # she is small and dark: a little light of her own in the talks
		if fay == null or not is_instance_valid(fay):
			fay = OmniLight3D.new()
			fay.light_color = Color(1.0, 0.92, 0.82)
			fay.omni_range = 1.5
			stage.add_child(fay)
		fay.visible = flyer.visible and fly_mode == "hover"
		var by := cam.global_position - flyer.global_position
		fay.global_position = flyer.global_position + Vector3(0, 0.5, 0) + Vector3(by.x, 0.25, by.z).normalized() * 0.85
		fay.light_energy = 1.1
	if glow and not actors.is_empty(): glow.position = _at(actors[0].pos.x + 14, actors[0].pos.y + 18, actors[0].pos.z + 44)

# ---- the guards crumble (user 2026-12-24: 'cooler, wenn die Statuen zerfallen wuerden statt runterzuplumpsen') ------------------
# recipes/golem_shards.py: the standing figure as solid lumps.  From where the blade hits the lumps come loose one after the other, fall, hit the narrow stones and go to dust; what misses them drops into the dark.
const Dust := preload("res://impact.gd").Dust
const SHARDS := "monsters/Golem_Green_Shards.glb"
const STONES := {1: Vector2(432, 704), 2: Vector2(368, 400), 3: Vector2(288, 336)}      # where there is ground (x) under each guard, y 512 .. 528, z 48
func _guard(a: Dictionary, hit: int) -> void:
	var n: Node3D = a.node
	var s := _sample(a, a.a)
	n.position = _at(s[0].x, s[0].y, s[0].z)
	n.rotation.y = atan2(DIR[s[1]].x, DIR[s[1]].y)
	n.visible = f < hit
	if not a.has("lumps"):                     # statues: they do not breathe
		if a.ap:
			a.ap.play("Stand", 0.0, 0.0)
			a.ap.seek(0.0, true)
		a.lumps = []
		a.done = hit
		var whole := _put(SHARDS, s[0].x, s[0].y, s[0].z)
		if whole == null: return
		whole.rotation.y = n.rotation.y
		whole.visible = false
		a.whole = whole
		var r := RandomNumberGenerator.new()
		r.seed = 139 + a.i
		var from: Vector3 = whole.transform.basis.inverse() * Vector3(1, 0, 0).normalized()      # Nigel comes from +x
		from = from.normalized()
		for m in whole.find_children("*", "MeshInstance3D", true, false):
			for small in 2:                    # each lump and a splinter of it
				var o: MeshInstance3D = m if small == 0 else m.duplicate()
				if small == 1: m.get_parent().add_child(o)
				var c: Vector3 = o.position
				var size: float = o.get_aabb().size.length() * 0.28
				if small == 1:
					o.scale = Vector3.ONE * r.randf_range(0.22, 0.42)
					size *= o.scale.x
				var out := Vector3(c.x, 0, c.z).normalized()
				a.lumps.append({"node": o, "p": c, "size": size, "wait": 1.0 + c.distance_to(from * 7.0 + Vector3(0, 17, 0)) * 0.55 + r.randf_range(0, 3), "v": -from * r.randf_range(0.25, 0.95) + out * r.randf_range(0.15, 0.75) + Vector3(0, r.randf_range(-0.1, 0.7), 0),
					"axis": Vector3(r.randf_range(-1, 1), r.randf_range(-1, 1), r.randf_range(-1, 1)).normalized(), "spin": r.randf_range(0.04, 0.20), "life": r.randf_range(40, 72), "scale": o.scale.x, "basis": Basis.IDENTITY})
		a.dust = []
		for k in 3:
			var d := Dust.new()
			stage.add_child(d)
			d.scale = Vector3.ONE / CELL
			d.mat.albedo_color = Color(0.60, 0.80, 0.78, 0.9)
			d.set_meta("begin", hit + [3, 9, 20][k])
			d.set_meta("up", [13.0, 5.0, 1.0][k])
			a.dust.append(d)
		a.chance = r
	if a.lumps.is_empty(): return
	a.whole.visible = f >= hit and f < hit + 130
	while a.done < int(f):
		a.done += 1
		_crumble(a, a.done - hit, s[0])

func _crumble(a: Dictionary, t: int, at: Vector3) -> void:
	for d in a.dust:
		if a.done == d.get_meta("begin"): d.start(_at(at.x - 3.0, at.y, at.z + d.get_meta("up")), a.chance)
		elif d.t < Dust.LONG:
			d.t += 0.75
			d.show_now()
		d.mat.albedo_color.a *= 0.5            # thin, the lumps should be seen
	var turn: Basis = a.whole.transform.basis * CELL      # figure -> map
	var span: Vector2 = STONES.get(a.i, Vector2.ZERO)
	for q in a.lumps:
		if t < q.wait:
			if q.scale < 1.0: q.node.visible = false
			else: q.node.position = q.p + Vector3(sin(t * 2.1 + q.wait), 0, cos(t * 1.7)) * 0.12      # it begins to give
			continue
		q.node.visible = true
		q.v.y -= 0.21
		q.p += q.v
		q.basis = Basis(q.axis, q.spin) * q.basis
		var w: Vector3 = at + Vector3((turn * q.p).x, (turn * q.p).z, 0)
		if q.p.y < q.size and q.p.y > q.size - 6.0 and q.v.y < 0.0 and w.x > span.x and w.x < span.y and absf(w.y - 520.0) < 9.5:
			q.p.y = q.size
			q.v = Vector3(q.v.x * 0.55, -q.v.y * 0.24 if q.v.y < -0.8 else 0.0, q.v.z * 0.55)
			q.spin *= 0.45
		var old := smoothstep(q.life, q.life + 26.0, t - q.wait)      # to dust
		q.node.transform = Transform3D(q.basis.scaled(Vector3.ONE * maxf(q.scale * (1.0 - old), 0.001)), q.p - Vector3(0, q.size * old, 0))
		if old >= 1.0: q.node.visible = false

const BALL := 13.5
# ---- the staircases of the house in Kalva (recipes/dock_buildings.py stairwell: landing 8, steps 5 deep and 4.2 high, 7.4 and 3.3 below the terrace): up from the street door at y 272, up again to the terrace door at y 192
func _steps_up(y: float) -> float:
	return clampf((267.4 - y) * 0.84, 0.0, 46.2)
func _steps_down(y: float) -> float:
	return -clampf((183.4 - y) * 0.446, 0.0, 36.3)

func _stairs(a: Dictionary, n: float) -> Array:      # the old man: in at the street door, later out on the terrace
	var w: Array = walks_in[1]
	if n < 4800.0:
		var s := _sample(a, minf(n, 4609.0))
		var p: Vector3 = s[0]
		if n > 4609.0: p.y -= n - 4609.0
		p.x = lerpf(p.x, 134.0, smoothstep(296.0, 268.0, p.y))
		p.z = 32.0 + _steps_up(p.y)
		return [p, 0, 8, 4 * (int(n / 4.0) % 8), Vector3(0, -1, 0)]
	var e: Vector3 = _sample(a, w[0])[0]
	var y: float = e.y - (w[0] - n)
	return [Vector3(e.x, y, 80.0), w[4], 8, 4 * (int(n / 4.0) % 8), Vector3(0, 1, 0)]

# Kayla, Wally and Ink come round the corner from behind the house (user 2026-12-24: 'schoener, wenn die hinterm Haus hervorlaufen')
const ROUTE := {105: [Vector2(84, 176), 6424.0], 106: [Vector2(70, 152), 6436.0], 82: [Vector2(92, 140), 6448.0]}
func _round_the_house(a: Dictionary, n: float) -> Array:
	var end := Vector2({105: 216.0, 106: 200.0, 82: 200.0}[a.type] + BACK[a.type].x, {105: 296.0, 106: 280.0, 82: 296.0}[a.type] + BACK[a.type].y)
	var L := [ROUTE[a.type][0], Vector2(ROUTE[a.type][0].x, 300.0 + 0.3 * (end.y - 330.0)), end]
	var l1: float = L[0].distance_to(L[1])
	var l2: float = L[1].distance_to(L[2])
	var t0: float = ROUTE[a.type][1]
	var v := (l1 + l2) / (6650.0 - t0 - (6448.0 - t0) * 0.5)
	var s := clampf((n - t0) * v, 0.0, l1 + l2)
	var p: Vector2 = L[0].move_toward(L[1], s) if s < l1 else L[1].move_toward(L[2], s - l1)
	var way: Vector2 = Vector2.ZERO if s <= 0.0 or s >= l1 + l2 else ((L[1] - L[0]) if s < l1 else (L[2] - L[1])).normalized() * v
	return [Vector3(p.x, p.y, 32.0) - BACK[a.type], 2 if s < l1 else 1, 8, 4 * (int(n / 4.0) % 8), Vector3(way.x, way.y, 0), way]
func _steps_on(a: Dictionary, n: int) -> bool:      # its feet move: the picture of the original changes while it goes
	var k := clampi(n - a.a, 0, a.t.size() / 6 - 1)
	for i in range(maxi(0, k - 12), mini(a.t.size() / 6, k + 12)):
		if a.t[6 * i + 5] != a.t[6 * k + 5]: return true
	return false

# The three stand right at the wall in the original, where the slanted view hides nothing; here they stand back in the street and look up at the two on the terrace (user 2026-12-24)
const BACK := {105: Vector3(26, 56, 0), 106: Vector3(-6, 62, 0), 82: Vector3(24, 74, 0)}
func _aside(a: Dictionary) -> Vector3:
	if room != 142 or not BACK.has(a.type): return Vector3.ZERO
	return BACK[a.type] if f < 8226.0 else Vector3.ZERO

# ---- acting (user 2026-12-24: 'dass die Charaktere keine Mimik oder Gestik haben'; 'Nigel und Friday sollten sich auch ansehen und nicht stur nach vorne') -----------------------------
# [frame of the film, who, {look = whom or which place, turn = how far the body turns there too, mood = keys of the face, do = [gesture, seconds]}]; what a cue does not name stays as it was, 'mood' replaces the whole mood
const Acting := preload("res://acting.gd")
const FRI := 63                           # her entity in the original
const OLD := 1
const KAYLA := 105
const WALLY := 106
const INK := 82
const NAMED := {"nigel": 0, "friday": FRI, "kayla": KAYLA, "wally": WALLY, "ink": INK, "Owner": OLD}
const UPSET := {"Brows up": 1.0}
const ANGRY := {"Brows down": 1.0, "Determined": 0.75}
const CUES := {142: [
	[4990, OLD, {"look": 0, "mood": {"Smile": 0.5}}], [4990, 0, {"look": OLD}],
	[5119, OLD, {"do": ["laugh", 1.5]}], [5250, OLD, {"do": ["yes", 1.2]}], [5389, 0, {"do": ["fist", 1.7]}],
	[5545, OLD, {"mood": {"Smile": 0.5, "Brows up": 1.0}}], [5640, OLD, {"mood": {"Smile": 0.6}, "do": ["laugh", 1.4]}], [5790, OLD, {"do": ["yes", 1.2]}], [5895, OLD, {"do": ["laugh", 1.5]}],
	[6066, OLD, {"look": FRI, "mood": UPSET}], [6076, 0, {"look": FRI, "turn": 0.8}], [6060, FRI, {"look": 0, "turn": 1.0, "mood": UPSET}],
	[6091, 0, {"mood": {"Gasp": 0.85}, "do": ["shock", 1.7]}], [6190, 0, {"mood": {}}],
	[6213, FRI, {"do": ["plead", 1.8]}], [6326, 0, {"do": ["shrug", 1.7]}],
	[6424, KAYLA, {"look": 0}], [6436, WALLY, {"look": 0}], [6448, INK, {"look": 0}],
	[6560, FRI, {"look": KAYLA, "turn": 0.6}], [6600, 0, {"look": KAYLA, "turn": 0.7}], [6610, OLD, {"look": KAYLA, "turn": 0.6}], [6600, KAYLA, {"turn": 1.0}], [6606, WALLY, {"turn": 1.0}], [6612, INK, {"turn": 1.0}],
	[6655, KAYLA, {"mood": {"Brows down": 0.8}, "do": ["demand", 2.6]}], [6822, KAYLA, {"do": ["fist_left", 1.5]}],
	[6880, WALLY, {"look": KAYLA}], [6911, WALLY, {"look": 0, "do": ["threat", 1.5]}], [6970, INK, {"look": 0}], [6994, INK, {"do": ["yes", 1.3]}], [6915, KAYLA, {"mood": {"Smile": 0.9}}],
	[7066, FRI, {"look": 0, "turn": 1.0, "mood": UPSET}], [7090, 0, {"look": FRI, "turn": 0.75}], [7090, OLD, {"look": FRI, "turn": 0.0, "do": ["duck", 6.0]}],
	[7085, FRI, {"do": ["beat", 2.2]}], [7300, FRI, {"do": ["spread", 2.4]}], [7330, 0, {"do": ["chin", 3.0]}], [7480, OLD, {"look": 0}],
	[7560, FRI, {"do": ["plead", 4.0]}], [7600, OLD, {"look": FRI, "do": ["duck", 6.0]}],
	[7828, 0, {"mood": {"Gasp": 0.5}, "do": ["shock", 1.8]}], [7850, 0, {"mood": {}}], [7840, OLD, {"look": 0}],
	[7954, KAYLA, {"mood": {"Brows down": 1.0}, "do": ["fist_left", 2.2]}], [7962, 0, {"look": KAYLA, "turn": 0.7}], [7966, FRI, {"look": KAYLA, "turn": 0.6}], [7966, OLD, {"look": KAYLA, "turn": 0.4}],
	[8010, WALLY, {"look": KAYLA}], [8020, INK, {"look": KAYLA}], [8100, KAYLA, {"do": ["demand", 1.9]}], [8150, WALLY, {"look": 0, "do": ["threat", 1.3]}],
	[8226, KAYLA, {"look": null, "turn": 0.0}], [8226, WALLY, {"look": null, "turn": 0.0}], [8226, INK, {"look": null, "turn": 0.0}],
	[8300, FRI, {"look": 0, "turn": 1.0}], [8310, 0, {"look": FRI, "turn": 0.5}], [8326, FRI, {"do": ["come", 0.75]}],
	[8400, 0, {"look": null, "turn": 0.0, "mood": {"Determined": 0.5}}], [8420, 0, {"do": ["fist", 1.4]}], [8640, 0, {"mood": {}}],
	[8420, OLD, {"look": 0, "mood": UPSET}],
	[8912, KAYLA, {"mood": {"Smile": 1.0}, "do": ["proud_laugh", 2.4]}],
	[9040, FRI, {"look": 0, "turn": 1.0, "mood": {"Smile": 1.0}}], [9130, 0, {"look": FRI, "turn": 0.72}],
	[9172, FRI, {"do": ["laugh", 1.7]}], [9305, 0, {"do": ["no", 0.9]}], [9385, 0, {"do": ["beat", 1.9]}], [9320, FRI, {"mood": {}}], [9515, 0, {"do": ["chin", 1.5]}],
	[9591, FRI, {"mood": ANGRY, "do": ["hips", 2.8]}], [9751, 0, {"do": ["thumb", 1.2]}], [9830, 0, {"do": ["point", 2.4]}], [9790, FRI, {"mood": {}}],
	[10000, FRI, {"look": Vector3(480, 470, 20), "turn": 0.7, "mood": UPSET}], [10010, FRI, {"do": ["shrug", 2.2]}], [10080, FRI, {"look": 0, "turn": 1.0}],
	[10119, 0, {"mood": {"Gasp": 0.7}, "do": ["shock", 1.5]}], [10170, 0, {"mood": ANGRY}], [10222, 0, {"do": ["spread", 4.6]}],
	[10560, 0, {"mood": {}}], [10590, FRI, {"do": ["shrug", 2.2]}], [10735, FRI, {"mood": {"Smile": 0.7}, "do": ["yes", 1.4]}], [10700, 0, {"do": ["chin", 2.3]}],
	[10846, 0, {"do": ["fist", 1.9]}], [10986, 0, {"do": ["thumb", 2.4]}],
	[11225, FRI, {"mood": {"Brows down": 0.6}, "do": ["away", 1.3]}], [11310, FRI, {"mood": {"Smile": 0.8}, "do": ["come", 1.6]}],
	[11443, 0, {"mood": ANGRY, "do": ["spread", 2.4]}], [11600, 0, {"do": ["thumb", 1.4]}], [11690, 0, {"look": null, "turn": 0.0, "mood": {}}]],
	143: [[11780, FRI, {"mood": {"Smile": 1.0}}], [12020, 0, {"look": FRI, "mood": {"Determined": 0.6}}], [12030, FRI, {"look": 0, "turn": 0.55}], [12110, FRI, {"do": ["laugh", 1.8]}], [12190, 0, {"look": null, "mood": {"Resting face": 0.4}}], [12260, FRI, {"look": null, "turn": 0.0}], [12420, 0, {"mood": {}}]]}

func _acts(who: int, n: Node) -> bool:
	if not who in [0, FRI, OLD, KAYLA, WALLY, INK, 11, 12, 13, 79, 80]: return false
	var a = Acting.new()
	if not a.setup(n): return false
	playing[who] = a
	return true

func _cues() -> void:
	if cue == 0:
		order = CUES.get(room, []).duplicate()
		order.sort_custom(func(x, y): return x[0] < y[0])
	while cue < order.size() and order[cue][0] <= f:
		var q: Array = order[cue]
		cue += 1
		if not stands.has(q[1]): stands[q[1]] = {"look": null, "turn": 0.0}
		var s: Dictionary = stands[q[1]]
		for k in ["look", "turn"]:
			if q[2].has(k): s[k] = q[2][k]
		if not playing.has(q[1]): continue
		if q[2].has("mood"): playing[q[1]].mood = q[2].mood
		if q[2].has("do") and f - q[0] < 40.0:
			playing[q[1]].play(q[2].do[0], q[2].do[1], _spot(s.look))

func _spot(whom) -> Vector3:              # the face of him who is looked at, in the world
	if whom == null: return Vector3.INF
	if whom is Vector3: return _at(whom.x, whom.y, whom.z)
	if not playing.has(whom) or playing[whom].sk == null: return Vector3.INF
	if whom == FRI and flyer != null and fly_mode in ["call", "out"]:      # on her way out of the pack she circles round him: he looks to where she will be, else he turns once round himself after her (user 2026-12-24)
		return (flyer.get_parent() as Node3D).global_transform * (_hover_place() + Vector3(0, 6, 0))
	var sk_: Skeleton3D = playing[whom].sk
	return sk_.global_transform * (sk_.get_bone_global_pose(playing[whom].head).origin + Vector3(0, 1.0 if whom == FRI else 3.6, 0))

func _turned(who: int, face: float, n: int) -> float:      # the body turns towards whom it looks at, the head does the rest
	var s: Dictionary = stands.get(who, {})
	if s.is_empty() or s.look == null or s.turn <= 0.0: return face
	# Follow her flight with the eyes. The feet turn once towards her resting place.
	if room == 142 and who == 0 and s.look == FRI:
		if n < 6129: return face
		var perch := _hover_place() - _hero_logic()
		# The recording flips direction halfway through her second entrance.
		var base_face := PI / 2 if n >= 9130 else face
		return lerp_angle(base_face, atan2(perch.x, perch.z), s.turn)
	var to := _spot(s.look)
	if to == Vector3.INF or not playing.has(who): return face
	var d: Vector3 = to - playing[who].sk.global_position
	return lerp_angle(face, atan2(d.x, d.z), s.turn)

func _perform(who: int, dt: float) -> void:
	var a = playing[who]
	var s: Dictionary = stands.get(who, {})
	a.look = _spot(s.get("look", null)) if not s.is_empty() else Vector3.INF
	if s.is_empty() and who in [11, 12, 13, 79, 80] and not lead.is_empty():      # people in the street look after him who runs past
		var to := _spot(0)
		if to.distance_to(a.sk.global_position) < 9.0 and hero.visible: a.look = to
	if a.look != Vector3.INF and who in [0, FRI] and cam:      # as on a stage: a little open towards the camera, so that the face is seen
		var here: Vector3 = a.sk.global_position
		var d: Vector3 = a.look - here
		var to_cam := cam.global_position - here
		var off := wrapf(atan2(to_cam.x, to_cam.z) - atan2(d.x, d.z), -PI, PI)
		a.look = here + d.rotated(Vector3.UP, clampf(off * 0.4, -0.30, 0.30))
	a.after(dt)

func _who(i: int) -> Dictionary:
	for a in actors:
		if a.i == i and a.node.visible: return a
	return {}

# ---- the flight (143) ---------------------------------------------------------------------------------------------------
const SEA_LOW := -900.0                   # so high that the shape of the island can be seen: the bay and Mercator look towards him (island map of the original, user 2026-12-24)
func _sky_ride() -> void:
	_sea(-23000, -23000, 23000, 23000, SEA_LOW, 12.0)
	cam.far = 1600.0                       # the sea went only half way to the horizon, a blue stripe lay between
	home = null
	if Kalva.there(base):                  # behind them the coast they come from, turned so that its sea lies ahead (user 2026-12-25: the landscape of the mainland)
		home = Kalva.ready_things(base).far_all
		stage.add_child(home)
		home.scale = Vector3.ONE / CELL
		home.rotation_degrees.y = 90.0
	bird = {"node": _put("big_bird/Big_Bird.glb"), "rider": _put(CAST[0])}
	for k in ["node", "rider"]:
		var ap := _find_player(bird[k])
		bird[k + "_ap"] = ap
		if k == "rider" and bird.rider:         # she flies beside him: no tail on the pack
			for m in bird.rider.find_children("FridayTail*", "MeshInstance3D", true, false): m.visible = false
		if ap:
			for c in ap.get_animation_list(): ap.get_animation(c).loop_mode = Animation.LOOP_LINEAR
	if bird.node_ap: bird.node_ap.play("Flap")
	bird.curl = {}
	if bird.rider_ap:                         # closed hands as on the rungs of a ladder; then the bones are ours
		bird.rider_ap.play("ClimbUp")
		bird.rider_ap.seek(0.0, true)
		var sk: Skeleton3D = bird.rider.find_children("*", "Skeleton3D", true, false)[0]
		for q in ["L", "R"]: bird.curl[q] = sk.get_bone_pose_rotation(sk.find_bone("Curl." + q))
		bird.rider_ap.stop()
		bird.rider_ap.active = false
		sk.reset_bone_poses()
	bird.island = _put("intro_stages/Island.glb", 0, 0, 0, 0, 1.6)
	for k in 26:                              # the ring of clouds round it
		var c := MeshInstance3D.new()
		var a := PI + PI * floorf(k / 3.0) / 8.0 + 0.055 * (k % 3) + 0.05 * sin(k * 5.1)      # heaps of cloud behind the island
		c.mesh = SphereMesh.new()
		var white := StandardMaterial3D.new()
		white.albedo_color = Color(1, 1, 1)
		white.emission_enabled = true
		white.emission = Color(0.62, 0.70, 0.80)
		white.emission_energy_multiplier = 0.4
		c.material_override = white
		c.scale = Vector3(74, 34, 60) * (0.6 + 0.8 * absf(sin(k * 2.3)))
		c.position = Vector3(cos(a) * 860.0, 46.0 + 18.0 * sin(k * 1.7), sin(a) * 760.0)
		c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if bird.island: bird.island.add_child(c)
	var r := RandomNumberGenerator.new()
	r.seed = 143
	var puff := StandardMaterial3D.new()
	puff.albedo_color = Color(1, 1, 1, 1)
	puff.roughness = 1.0
	puff.emission_enabled = true
	puff.emission = Color(0.62, 0.70, 0.80)
	puff.emission_energy_multiplier = 0.35
	var ball := SphereMesh.new()
	ball.radius = 1.0
	ball.height = 2.0
	ball.radial_segments = 20
	ball.rings = 12
	bird.clouds = []
	for k in 34:                              # small round clouds like those of the diorama
		var c := Node3D.new()
		stage.add_child(c)
		c.position = Vector3(r.randf_range(-70, 70), r.randf_range(-22, 6), r.randf_range(-150, 60))
		if c.position.z < -30.0 and absf(c.position.x - 12.0) < 34.0: c.position.x += 52.0 * signf(c.position.x - 12.0)      # the view of the island stays free
		if Vector2(c.position.x, c.position.y + 2).length() < 14.0: c.position.x += 24.0 * signf(c.position.x + 0.01)
		for q in r.randi_range(4, 7):
			var m := MeshInstance3D.new()
			m.mesh = ball
			m.material_override = puff
			m.scale = Vector3(1.6, 0.85, 1.2) * r.randf_range(1.0, 2.6)
			m.position = Vector3(r.randf_range(-4.5, 4.5), r.randf_range(-0.5, 0.9), r.randf_range(-1.6, 1.6))
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			c.add_child(m)
		bird.clouds.append(c)

# He rides as on the official picture: astride before the wings, bent forward, both hands in the feathers of the neck (user 2026-12-24).  Legs and arms are set by two bones each to places on the bird,
# so hands and knees stay where they are while the wings beat.  Places in the bird's own space, y up, z ahead.
const SADDLE := Vector3(0, 57.8, 12.5)       # the back is 50.6 high there: he sits on it, belt and thighs are to be seen (user 2027-01-01: he sat sunk in the feathers)
const GRIP := Vector3(3.4, 51.4, 24.8)
const FOOT := Vector3(9.4, 48.6, 14.5)
func _aim(sk: Skeleton3D, bone: String, at: Vector3, way: Vector3, twist := 0.0) -> void:
	var i := sk.find_bone(bone)
	var r := sk.get_bone_global_rest(i).basis.orthonormalized()
	var d := way.normalized()
	sk.set_bone_global_pose(i, Transform3D(Basis(d, twist) * Basis(Quaternion(r.y.normalized(), d)) * r, at))

func _two(sk: Skeleton3D, up: String, low: String, end: String, goal: Vector3, pole: Vector3, twist := 0.0) -> Vector3:      # shoulder, elbow, wrist: the middle joint bends towards the pole
	var a := sk.get_bone_global_pose(sk.find_bone(up)).origin
	var l1: float = sk.get_bone_rest(sk.find_bone(low)).origin.length()
	var l2: float = sk.get_bone_rest(sk.find_bone(end)).origin.length()
	var w := goal - a
	var far := clampf(w.length(), absf(l1 - l2) + 0.1, (l1 + l2) * 0.985)
	var d := w.normalized()
	var p := (pole - d * pole.dot(d)).normalized()
	var k := (l1 * l1 + far * far - l2 * l2) / (2.0 * far)
	var mid := a + d * k + p * sqrt(maxf(0.0, l1 * l1 - k * k))
	var hand := a + d * far
	_aim(sk, up, a, mid - a, twist)
	_aim(sk, low, mid, hand - mid, twist)
	return hand

func _ride(t: float) -> void:
	var bs: Skeleton3D = bird.node.find_children("*", "Skeleton3D", true, false)[0]
	var ns: Skeleton3D = bird.rider.find_children("*", "Skeleton3D", true, false)[0]
	var c := bs.find_bone("Chest")
	var moved := bs.get_bone_global_pose(c) * bs.get_bone_global_rest(c).affine_inverse()      # how far his back is off its rest
	var seat := moved * SADDLE
	var hips := ns.get_bone_global_rest(ns.find_bone("Hips")).origin
	var turn := moved.basis.orthonormalized()
	bird.rider.transform = bird.node.transform * Transform3D(turn, seat - turn * hips)
	var here := func(p: Vector3) -> Vector3: return turn.inverse() * (moved * p - seat) + hips
	var beat := sin(t * 3.4)
	var lean := 0.50 + 0.035 * beat
	for q in [["Hips", lean * 0.45], ["Body", lean], ["Head", lean - 0.62 + 0.05 * sin(t * 0.8)]]:
		var i := ns.find_bone(q[0])
		var r := ns.get_bone_global_rest(i)
		var o := hips if q[0] == "Hips" else ns.get_bone_global_pose(i).origin
		var look := Basis(Vector3.UP, 0.30 * sin(t * 0.55)) if q[0] == "Head" else Basis.IDENTITY
		ns.set_bone_global_pose(i, Transform3D(Basis(Vector3.RIGHT, q[1]) * look * r.basis.orthonormalized(), o))
	for s in [["L", 1.0], ["R", -1.0]]:
		var m := Vector3(s[1], 1, 1)
		var foot := _two(ns, "Thigh." + s[0], "Shin." + s[0], "Boot." + s[0], here.call(FOOT * m), Vector3(s[1] * 0.9, 0.35, 0.8))
		_aim(ns, "Boot." + s[0], foot, Vector3(s[1] * 0.25, -0.55, 0.85) if ns.get_bone_global_rest(ns.find_bone("Boot." + s[0])).basis.y.z > 0.4 else Vector3(s[1] * 0.18, -0.95, 0.30))
		var hand := _two(ns, "Upper arm." + s[0], "Forearm." + s[0], "Hand." + s[0], here.call((GRIP + Vector3(0, 0.5 * beat, 0)) * m), Vector3(s[1] * 0.9, -0.55, -0.35))
		var fore := ns.get_bone_global_pose(ns.find_bone("Forearm." + s[0])).basis.y.normalized()
		_aim(ns, "Hand." + s[0], hand, fore + Vector3(-s[1] * 0.10, -0.25, 0.10))
		if bird.curl.has(s[0]): ns.set_bone_pose_rotation(ns.find_bone("Curl." + s[0]), bird.curl[s[0]])

func _update_bird(dt: float) -> void:
	if bird.is_empty() or bird.node == null: return
	var t := (f - 11779.0) / RATE
	var bank := 0.14 * sin(t * 0.55)
	var up := 5.0 * sin(t * 0.9) + 4.0 * sin(t * 2.1)
	bird.node.position = Vector3(2.4 * sin(t * 0.4), up / CELL, 0)
	bird.node.rotation = Vector3(0.05 * sin(t * 0.9), PI, bank)
	var x: Transform3D = bird.node.transform
	for who in [0, FRI]:
		if playing.has(who): playing[who].before()
	if bird.rider:
		_ride(t)
		if playing.has(0): _perform(0, dt)
	if mate.get("node") != null:
		mate.node.visible = true
		var k := smoothstep(0.0, 1.0, t / 2.0)
		mate.node.position = x.origin + Vector3(-2.0 - 3.0 * (1 - k), 4.6 + 0.25 * sin(t * 3.0), -1.4 + 0.5 * sin(t * 0.8))
		mate.node.rotation.y = _turned(FRI, PI - 0.45, 0)
		if playing.has(FRI):
			mate.ap.advance(dt)
			_perform(FRI, dt)
	for c in bird.clouds:
		c.position.z += dt * 20.0
		if c.position.z > 60.0: c.position.z -= 210.0
	if bird.island: bird.island.position = Vector3(22.0 - 0.8 * t, (SEA_LOW + 3.0) / CELL, -205.0 + 4.0 * t)
	if home: home.position = Vector3(-40.0 - 0.8 * t, (SEA_LOW - 2.0) / CELL, 190.0 + 4.0 * t)
	if bird.node_ap: bird.node_ap.speed_scale = 0.9 + 0.2 * sin(t * 0.7)
	# first his face with the coast they come from behind him, then round his left side until the island comes into sight ahead (user 2026-12-27: 'zuerst von vorne auf Nigel .. dass die Insel dann erst ins Blickfeld kommt')
	var k2 := 1.0 - smoothstep(3.0, 11.5, t)
	var a := lerpf(-0.42, -2.55, k2)
	var far := lerpf(9.6, 9.0, k2) - 1.6 * sin(PI * k2)
	cam.position = x.origin + Vector3(sin(a) * far, lerpf(6.6, 4.3, k2), cos(a) * far)
	if OS.get_environment("LANDSTALKER_GODOT_NEAR") != "":      # test aid: round the rider, close
		var q := float(OS.get_environment("LANDSTALKER_GODOT_NEAR")) + (f - begin) * 0.0175
		var o := x * Vector3(0, 60, 14)
		cam.position = o + Vector3(sin(q) * 3.6, 1.1, cos(q) * 3.6)
		cam.look_at(o, Vector3.UP)
		return
	cam.look_at(x.origin + Vector3(0.3, lerpf(3.4, 2.9, k2), lerpf(-3.4, -0.8, k2)), Vector3.UP)

# ---- camera -------------------------------------------------------------------------------------------------------------
func _update_eye(dt: float) -> void:
	if not SHOTS.has(room): return
	var K: Array = SHOTS[room]
	var i := 0
	while i < K.size() - 1 and f >= K[i + 1][0]: i += 1
	if i != shot_i and i > 0 and K[i][0] - K[i - 1][0] <= 1: eye = {}      # a cut
	shot_i = i
	var p: Array = K[i]
	var q: Array = K[mini(i + 1, K.size() - 1)]
	var k := smoothstep(0.0, 1.0, clampf((f - p[0]) / maxf(q[0] - p[0], 1.0), 0.0, 1.0)) if q[0] - p[0] > 1 else 0.0      # a cut: nothing between the two views (one picture of a half turn flashed up)
	var ends := []
	for s in [p, q]:
		if s[4] is Array: ends.append(Vector3(s[4][0] * 16.0, s[4][2], s[4][1] * 16.0))
		else:
			var a := _who(int(s[4]))
			ends.append(Vector3(a.pos.x, a.pos.z + s[5], a.pos.y) if not a.is_empty() else eye.get("aim", Vector3(816, 200, 200)))
	var aim: Vector3 = ends[0].lerp(ends[1], k)
	if eye.is_empty(): eye = {"aim": aim}
	eye.aim = eye.aim.lerp(aim, 1.0 - exp(-dt * 4.5))
	if OS.get_environment("LANDSTALKER_GODOT_CLOSE") != "" and not lead.is_empty():      # test aid yaw,pitch,distance[,x,y,z]: close to Nigel or to that place
		var c := OS.get_environment("LANDSTALKER_GODOT_CLOSE").split_floats(",")
		var e := Basis.from_euler(Vector3(deg_to_rad(c[1]), deg_to_rad(c[0]), 0))
		cam.global_transform = Transform3D(e, (_at(lead.pos.x, lead.pos.y, lead.pos.z + 17.0) if c.size() < 6 else _at(c[3], c[4], c[5])) + e * Vector3(0, 0, c[2]))
		return
	var b := Basis.from_euler(Vector3(deg_to_rad(lerpf(p[2], q[2], k)), deg_to_rad(lerpf(p[1], q[1], k)), 0))
	cam.global_transform = Transform3D(b, eye.aim / CELL + b * Vector3(0, 0, lerpf(p[3], q[3], k)))

# ---- words --------------------------------------------------------------------------------------------------------------
func _text(id: String) -> String:
	var t: String = texts.get(id, {}).get("t", "")
	var re := RegEx.new()
	re.compile("\\{=([a-z_]+)(:[a-z]+)?\\}")
	for m in re.search_all(t): t = t.replace(m.get_string(), names.get(m.get_string(1), {}).get("en", m.get_string(1).capitalize()))
	t = t.replace("{SoftNewLine}", " ").replace("{NewLine}", " ").replace("{BreakSpace}", " ").replace("{Item}", "Statue of Jypta")
	re.compile("\\{[^}]*\\}")
	t = re.sub(t, "", true)
	while t.contains("  "): t = t.replace("  ", " ")
	return _speaker(id) + t.strip_edges()

func _update_words() -> void:
	var now := -1
	for i in film.says.size():
		if f >= film.says[i][0]: now = i
	box.visible = false
	if now >= 0:
		var s: Array = film.says[now]
		var until: float = film.says[now + 1][0] if now + 1 < film.says.size() else 1e9
		var at := f - float(s[0])
		for q in film.scenes:                 # a new place: the old words are gone
			if q.a > s[0] and q.a <= f + 14: at = 1e9
		var pages := []
		var start := 0.0
		for id in s[1]:
			var t := _text(id)
			pages.append([start, t])
			start += t.length() * 1.55 + 75.0
		var room_for: float = until - s[0] if until - s[0] < 620.0 else start + 170.0      # the last words stay until the next ones, as in the original
		if at < room_for:
			var squeeze := minf(1.0, (until - float(s[0]) - 20.0) / start)      # as fast as the original goes on
			var page := 0
			for k in pages.size():
				if at >= pages[k][0] * squeeze: page = k
			label_.text = pages[page][1]
			if page_ != "%d %d" % [now, page]:      # the mouth of the speaker starts with the line
				page_ = "%d %d" % [now, page]
				var ends: float = pages[page + 1][0] * squeeze if page + 1 < pages.size() else minf(room_for, start * squeeze)
				for who in NAMED:
					if not s[1][page] in SPEAK[who] or not playing.has(NAMED[who]): continue
					playing[NAMED[who]].say(pages[page][1].trim_prefix(_speaker(s[1][page])), (ends - pages[page][0] * squeeze) / RATE)
					playing[NAMED[who]].said = maxf(0.0, at - pages[page][0] * squeeze) / RATE
			label_.visible_characters = int((at - pages[page][0] * squeeze) / (1.35 * squeeze))
			var vs := get_viewport().get_visible_rect().size
			var w := minf(vs.x - 80.0, 860.0)
			label_.custom_minimum_size = Vector2(w - 44.0, 96.0)
			box.size = Vector2(w, 140.0)
			box.position = Vector2((vs.x - w) / 2.0, vs.y - box.size.y - 40.0)
			box.visible = true
	cap.visible = false
	for c in film.captions:
		if int(c[2]) in SHOWN and f >= c[0] and f < c[0] + c[1]:
			var u: float = (f - c[0]) / c[1]
			cap.text = c[3] + ("\n" if c[3] != "" and c[4] != "" else "") + c[4]
			var big := int(c[2]) == 6
			cap.add_theme_font_size_override("font_size", 128 if big else 62)
			cap.add_theme_constant_override("outline_size", 34 if big else 20)
			cap.vertical_alignment = VERTICAL_ALIGNMENT_TOP      # the words stand over the figures, not in their faces
			cap.offset_top = 60.0 if big else 80.0
			cap.modulate.a = smoothstep(0.0, 0.14, u) * (1.0 - smoothstep(0.86, 1.0, u))
			cap.visible = true

# ---- the clock ----------------------------------------------------------------------------------------------------------
func _process(dt: float) -> void:
	if not shoot.is_empty(): f += 1.0
	elif player and player.playing:           # even steps, the music only corrects them: its own position comes in jumps
		var heard := 640.0 + (player.get_playback_position() + AudioServer.get_time_since_last_mix() - AudioServer.get_output_latency()) * RATE
		f += dt * RATE
		f = heard if absf(heard - f) > 20.0 else maxf(f + (heard - f) * 0.04, f - 0.3 * dt * RATE)
	else: f += dt * RATE
	var s: Dictionary = {}
	for q in film.scenes:
		if f >= q.a - 14: s = q
	if not s.is_empty() and int(s.room) != room: _enter(s)
	if room >= 0:
		_update_actors(dt)
		if room == 143: _update_bird(dt)
		else: _update_eye(dt)
		if kalva:
			kalva.look(cam)
			var wide := smoothstep(11.5, 8.0, cam.global_position.distance_to(eye.get("aim", Vector3.ZERO) / CELL))      # the dark in the corners costs a quarter of a picture; from far away it is hardly to be seen
			env.ssao_enabled = wide > 0.01
			env.ssao_intensity = before.dark * wide
		var up := 1.0 - smoothstep(0.0, 26.0, f - float(s.a)) if room != 139 else 1.0 - smoothstep(846.0, 890.0, f)
		var down := smoothstep(float(s.b) - 22.0, float(s.b), f)
		veil.color.a = clampf(maxf(maxf(up, down), ending), 0.0, 1.0)
	_update_words()
	beat += 1
	if beat % 240 == 0 and OS.get_environment("LANDSTALKER_GODOT_FPS") != "": print("intro: frame %d room %d %d fps" % [int(f), room, int(Engine.get_frames_per_second())])      # test aid
	if skip_t > 0.0:
		skip_t -= dt
		hint.visible = skip_t > 0.0
		if skip_t <= 0.0: presses = 0
	if ending > 0.0 or f > 13012.0:
		ending += dt * 2.0
		if player: player.volume_db -= dt * 40.0
		if ending >= 1.2: _go_on()
	if shoot.size() > 1 and str(shoot[1]).contains(":"):
		var at := Array(str(shoot[1]).split(":")).map(func(q): return int(q))
		RenderingServer.render_loop_enabled = at.any(func(q): return q >= int(f) and q - int(f) < 12)
		if not at.any(func(q): return q >= int(f) and q - int(f) < 90): f += 5.0
		if int(f) in at:
			var now := int(f)
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s_%05d.png" % [shoot[0], now])
			if now >= at.max(): get_tree().quit()
	elif shoot.size() > 2:
		var n := int(f - begin)
		if n > 0 and n % int(shoot[1]) == 0:
			shot_n += 1
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s_%03d.png" % [shoot[0], shot_n])
			if shot_n >= int(shoot[2]): get_tree().quit()

func _go_on() -> void:
	set_process(false)
	get_tree().root.set_meta("journey", {"out": 148, "bird": true, "flags": {"story": true, "road": true}})
	get_tree().change_scene_to_file.call_deferred("res://route.tscn")

func _physics_process(_dt: float) -> void:
	pass

func _unhandled_input(ev: InputEvent) -> void:
	if not shoot.is_empty(): return           # a test picture run does not listen
	if (ev is InputEventJoypadButton and Pad.mine(ev) and ev.pressed) or (ev is InputEventKey and ev.pressed and not ev.echo) or (ev is InputEventMouseButton and ev.pressed):
		presses += 1
		skip_t = 3.0
		if presses >= 2 and ending == 0.0: ending = 0.01
