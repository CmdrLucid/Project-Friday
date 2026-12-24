extends "res://main.gd"
# THE OPENING (2026-12-24, user: 'Mach bitte gleich das Intro von Anfang an'): Jypta (139 140 141), the harbour town Kalva (142), the flight (143); then route.gd goes on with the ledge 148.
# Everything moves as in the original, frame by frame: tools/intro_tracks.py wrote down where each figure stands (rooms/intro.json) and the sound (music/intro.wav); the clock of this film is the music.
# Ours are the stages (recipes/intro_stages.py, tools/dock_room.py kalva), the camera, Friday's flights and the ride on the bird.   Any button twice (or held) skips.
# Test aids: LANDSTALKER_GODOT_INTRO=frame starts there; LANDSTALKER_GODOT_FILM=name,every,count takes pictures.
const RATE := 60.0
const DIR := [Vector2(0, -1), Vector2(1, 0), Vector2(0, 1), Vector2(-1, 0)]
const CAST := {0: "nigel_study/charm01/Nigel.glb", 1: "old_man/OldMan.glb", 14: "massan_animals/Dog.glb", 11: "townsfolk/Man_Red.glb", 12: "townsfolk/Woman_Red.glb", 13: "townsfolk/Girl.glb", 79: "townsfolk/Woman_Brown.glb", 80: "townsfolk/Man_Brown.glb",
	20: "shrine_movers/Ball_Large.glb", 21: "shrine_movers/Platform_Drip.glb", 22: "shrine_movers/Crate_Iron.glb", 53: "nole_things/Raft.glb", 82: "ink/Ink.glb", 105: "kayla/Kayla.glb", 106: "wally/Wally.glb", 139: "monsters/Golem_Green.glb", 221: "intro_stages/Jypta_Idol.glb"}
const IN_AT := 4640.0
const SHOWN := [1, 5, 6]                  # captions: the places and the title; the names of the people who made the original stay with the original
# camera: [frame, yaw, pitch, distance, what it follows (number of the figure, or a place x, y, z), shift up]
const SHOTS := {
	139: [[640, -78, -6, 30, [50, 12.5, 215], 0], [860, -78, -6, 28, [50, 12.5, 205], 0], [930, -66, -12, 15, 0, 26], [1010, -60, -16, 12, 0, 18], [1110, -74, -8, 13, 0, 30], [1240, -66, -12, 14, 0, 24], [1330, -50, -20, 15, 0, 14], [1445, -30, -26, 18, 0, 8]],
	140: [[1496, 40, -22, 15, 0, 16], [1700, 45, -30, 17, 0, 10], [1960, 45, -26, 18, 0, 6], [2300, 38, -24, 19, 0, 14], [2700, 45, -28, 18, 0, 8], [2960, 50, -20, 14, 0, 14]],
	141: [[3026, 38, -18, 15, 0, 14], [3230, 42, -22, 15, 0, 14], [3380, 46, -26, 14, 0, 12], [3500, 30, -16, 11, 0, 18], [3580, -48, -10, 8, 0, 24], [3790, -84, -4, 6.4, 0, 25]],
	142: [[3854, 45, -34, 40, [24, 16, 32], 0], [4120, 45, -28, 24, 0, 10], [4430, 45, -30, 21, 0, 14], [4800, 45, -30, 21, [11, 17, 60], 0], [5119, 40, -26, 11, [14.8, 15, 92], 0], [6050, 34, -24, 9, [14.8, 15, 94], 0], [6120, 20, -18, 7, 0, 20], [6330, 20, -18, 7, 0, 20], [6420, 62, -20, 13, [13, 18, 56], 0], [6640, 64, -11, 7, [13.0, 18.2, 53], 0], [7060, 70, -10, 6.4, [13.0, 18.2, 53], 0],
		[7080, 18, -16, 6.5, 0, 18], [7820, 30, -20, 7.5, 0, 18], [7940, 30, -20, 7.5, 0, 18], [7960, 66, -10, 6.6, [13.0, 18.2, 53], 0], [8300, 58, -14, 8, [12.2, 17.4, 52], 0], [8325, 20, -18, 7, 0, 18], [8590, 40, -26, 14, 0, 12], [8840, 50, -26, 15, 0, 10], [8899, 45, -30, 17, [28, 24, 40], 0], [9120, 60, -24, 12, 0, 16], [9180, 72, -13, 6.6, 0, 19], [10500, 88, -11, 6.0, 0, 20], [11640, 66, -14, 6.8, 0, 20], [11735, 50, -20, 10, 0, 30]]}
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
var texts := {}
var names := {}
var base := ""
var eye := {}
var friday: Dictionary = {}
var bird: Dictionary = {}
var skip_t := 0.0
var presses := 0
var ending := 0.0
var shoot := []
var shot_n := 0
var begin := 640.0
var beat := 0
var glow: OmniLight3D                     # a little warm light goes with him through the dark

func _ready() -> void:
	base = OS.get_environment("LANDSTALKER_REMAKE_ASSETS")
	if base == "": base = OS.get_environment("HOME") + "/.landstalker_remake/assets"
	detail_mode = "near"
	film = JSON.parse_string(FileAccess.get_file_as_string(base.path_join("rooms/intro.json")))
	var lang := ProjectSettings.globalize_path("res://").path_join("../../landstalker/lang").simplify_path()
	texts = JSON.parse_string(FileAccess.get_file_as_string(lang.path_join("en_tone.json"))).get("strings", {})
	names = JSON.parse_string(FileAccess.get_file_as_string(lang.path_join("names.json")))
	_build_environment()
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
		player.stream = AudioStreamWAV.load_from_file(w)
		player.volume_db = -4.0
		add_child(player)
		player.play((f - 640.0) / RATE)

func _build_screen() -> void:
	var cl := CanvasLayer.new()
	add_child(cl)
	veil = ColorRect.new()
	veil.color = Color.BLACK
	veil.set_anchors_preset(Control.PRESET_FULL_RECT)
	cl.add_child(veil)
	box = PanelContainer.new()                # the text box of the game (massan.gd)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.13, 0.09, 0.30, 0.86)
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
	room = int(s.room)
	if stage: stage.queue_free()
	stage = Node3D.new()
	add_child(stage)
	actors.clear()
	friday = {}
	bird = {}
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
			_put("outdoor_ground/Out142.glb")
			var trees := []
			for i in d.items:
				if str(i[0]).ends_with("Pine.glb"): trees.append([i[1], i[2], i[3], i[4], i[5]])
				else: _put(str(i[0]), i[1], i[2], i[3], i[4], i[5])
			_wood(trees, Vector2(300, 280), 330.0)
			_sea(-7000, -7000, 9000, 9000, 2.0, 8.0)
		143: _sky_ride()
	for w in s.who:
		if not CAST.has(int(w.type)) or room == 143: continue
		if room == 139 and int(w.type) == 0: pass
		var n := _put(CAST[int(w.type)])
		if n == null: continue
		var ap := _find_player(n)
		if ap:
			for c in ap.get_animation_list(): ap.get_animation(c).loop_mode = Animation.LOOP_NONE if c in ["Slash", "LeapL", "LeapR", "Jump", "PickUp", "PutDown"] else Animation.LOOP_LINEAR
		n.visible = false
		actors.append({"i": int(w.i), "type": int(w.type), "a": int(w.a), "t": w.t, "node": n, "ap": ap, "clip": "", "since": 0.0, "pos": Vector3.ZERO, "dir": 0, "drop": {20: 0.0}.get(int(w.type), 0.0)})
	if room == 142 or room == 143: friday = {"node": _put("friday/anim02/Friday.glb"), "ap": null, "way": 0.0}
	if not friday.is_empty() and friday.node:
		friday.ap = _find_player(friday.node)
		friday.node.visible = false
		if friday.ap and friday.ap.has_animation("Fly"):
			friday.ap.get_animation("Fly").loop_mode = Animation.LOOP_LINEAR
			friday.ap.play("Fly")
	print("intro: room %d, %d figures, frame %d" % [room, actors.size(), int(f)])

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

func _hero(a: Dictionary, s: Array, moving: float) -> void:
	match int(s[2]):
		32, 36: _clip(a, "LeapL", 1.0, 0.06, clampf((f - a.since) / 60.0, 0.0, 0.62) if a.clip == "LeapL" else 0.0)
		40: _clip(a, "CarryJump")
		56: _clip(a, "Slash", 1.4, 0.04)
		64: _clip(a, "ClimbUp", clampf(absf(s[4].z) * 1.1, 0.0, 1.4))
		16: _clip(a, "Carry", 1.0, 0.3)
		24: _clip(a, "CarryWalk")
		_: _clip(a, "Run" if moving > 1.4 else "Walk" if moving > 0.15 else "Stand", clampf(moving / 2.0, 0.7, 1.4) if moving > 1.4 else 1.0)

func _update_actors(dt: float) -> void:
	for a in actors:
		var n: Node3D = a.node
		var last: float = a.a + a.t.size() / 6
		n.visible = f >= a.a and f < last and not (a.type == 20 and f < 1138.0)
		if a.type == 139 and room == 141:          # three guards stand in his way; each falls to one stroke
			var hit: float = {1: 3088.0, 2: 3146.0, 3: 3203.0}.get(a.i, 9e9)
			var k := clampf((f - hit) / 26.0, 0.0, 1.0)
			n.visible = k < 1.0
			var s0 := _sample(a, a.a)
			n.position = _at(s0[0].x - 10.0 * k, s0[0].y, s0[0].z - 60.0 * k * k)
			n.rotation = Vector3(0, atan2(DIR[s0[1]].x, DIR[s0[1]].y), 0.9 * k)
			_clip(a, "Hit" if k > 0.0 else "Stand")
			continue
		if a.type == 22 and room == 142: n.visible = false       # the box that lifts him through the house in the original, unseen there too
		if not n.visible: continue
		var s := _sample(a, f)
		var p: Vector3 = s[0]
		if room == 142 and a.type == 0 and f > IN_AT and f < 5050.0:      # he goes in at the door behind the old man (the original lifts him through the roof)
			var w := f - IN_AT
			if w > 84.0: n.visible = false
			s = [Vector3(maxf(168.0 - w * 0.75, 134.0), 280.0 - maxf(0.0, w - 46.0) * 0.75, 32.0), 3 if w < 46.0 else 0, 8, 0, Vector3(0.75, 0, 0)]
			p = s[0]
		var step := Vector2(s[4].x, s[4].y).length()
		if a.type == 20:
			var way := Vector3(p.x - a.pos.x, 0, p.y - a.pos.y)
			if way.length() < 40.0 and way.length() > 0.01: n.rotate(Vector3(way.z, 0, -way.x).normalized(), way.length() / 13.5)
			n.position = _at(p.x, p.y, p.z + 13.5)
		elif a.type == 53: n.position = _at(p.x, p.y, p.z + 2.5 + 0.8 * sin(f * 0.05))
		elif a.type == 21: n.position = _at(p.x, p.y, p.z + 16.0)
		else: n.position = _at(p.x, p.y, p.z)
		a.pos = p
		a.dir = s[1]
		if a.type in [0, 1, 11, 12, 13, 14, 79, 80, 82, 105, 106, 53]:
			var face := atan2(DIR[s[1]].x, DIR[s[1]].y)
			n.rotation.y = lerp_angle(n.rotation.y, face, 1.0 - exp(-dt * 14.0)) if a.has("seen") else face
			a.seen = true
			if a.type == 0: _hero(a, s, step)
			elif a.ap: _clip(a, "Run" if step > 1.4 and a.ap.has_animation("Run") else "Walk" if step > 0.15 else "Stand", clampf(step / 1.2, 0.8, 1.8) if step > 0.15 else 1.0)

	if glow and not actors.is_empty(): glow.position = _at(actors[0].pos.x + 14, actors[0].pos.y + 18, actors[0].pos.z + 44)

func _who(i: int) -> Dictionary:
	for a in actors:
		if a.i == i and a.node.visible: return a
	return {}

# ---- Friday --------------------------------------------------------------------------------------------------------------
# 6072: she comes flying out of nowhere and hides behind him; 8416 into his pack; 9166 out again; 11701 off to the bird
func _update_friday(dt: float) -> void:
	if friday.is_empty() or friday.node == null: return
	var n: Node3D = friday.node
	var a := _who(0)
	if room != 142 or a.is_empty():
		n.visible = false
		return
	var h := n.position * CELL
	var fwd := Vector2(sin(a.node.rotation.y), cos(a.node.rotation.y))
	var side := Vector2(-fwd.y, fwd.x)
	var hover := Vector3(a.pos.x + side.x * 15 + fwd.x * 13, a.pos.z + 23 + 1.6 * sin(f * 0.07), a.pos.y + side.y * 15 + fwd.y * 13)
	var want := hover
	var size := 1.0
	n.visible = f >= 6060.0 and f < 8440.0 or f >= 9150.0
	if f < 6120.0:
		var k := smoothstep(6060.0, 6120.0, f)
		want = Vector3(a.pos.x - 200, 190, a.pos.y + 150).lerp(hover, k) + Vector3(0, -26.0 * sin(PI * k), 0)
		h = want
	elif f > 8400.0 and f < 8440.0:
		var k := smoothstep(8404.0, 8438.0, f)
		want = hover.lerp(Vector3(a.pos.x - fwd.x * 6, a.pos.z + 18, a.pos.y - fwd.y * 6), k)
		h = want
		size = lerpf(1.0, 0.2, k)
	elif f >= 9150.0 and f < 9200.0:
		var k := smoothstep(9152.0, 9196.0, f)
		want = Vector3(a.pos.x - fwd.x * 6, a.pos.z + 18, a.pos.y - fwd.y * 6).lerp(hover, k) + Vector3(0, 12.0 * sin(PI * k), 0)
		h = want
		size = lerpf(0.2, 1.0, k)
	elif f > 11690.0: want = hover + Vector3(60, 160, -120) * smoothstep(11690.0, 11735.0, f)
	var before := h
	h = h.lerp(want, 1.0 - exp(-dt * 6.0))
	n.position = h / CELL
	n.scale = Vector3.ONE * size / CELL
	var look := Vector2(a.pos.x - h.x, a.pos.y - h.z) if (want - before).length() < 12.0 else Vector2(want.x - before.x, want.z - before.z)
	if look.length() > 1.0: n.rotation.y = lerp_angle(n.rotation.y, atan2(look.x, look.y), 1.0 - exp(-dt * 5.0))

# ---- the flight (143) ---------------------------------------------------------------------------------------------------
func _sky_ride() -> void:
	_sea(-12000, -12000, 12000, 12000, -520, 12.0)
	bird = {"node": _put("big_bird/Big_Bird.glb"), "rider": _put(CAST[0])}
	for k in ["node", "rider"]:
		var ap := _find_player(bird[k])
		bird[k + "_ap"] = ap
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
		var a := TAU * k / 26.0
		c.mesh = SphereMesh.new()
		var white := StandardMaterial3D.new()
		white.albedo_color = Color(1, 1, 1)
		white.emission_enabled = true
		white.emission = Color(0.62, 0.70, 0.80)
		white.emission_energy_multiplier = 0.4
		c.material_override = white
		c.scale = Vector3(120, 22, 74) * (0.8 + 0.5 * absf(sin(k * 2.3)))
		c.position = Vector3(cos(a) * 430.0, 34.0 + 12.0 * sin(k * 1.7), sin(a) * 400.0)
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
const SADDLE := Vector3(0, 50.4, 12.5)
const GRIP := Vector3(3.4, 49.0, 24.8)
const FOOT := Vector3(8.7, 44.6, 13.8)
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
	if bird.rider: _ride(t)
	if friday.get("node") != null:
		friday.node.visible = true
		var k := smoothstep(0.0, 1.0, t / 2.0)
		friday.node.position = x.origin + Vector3(-2.0 - 3.0 * (1 - k), 4.6 + 0.25 * sin(t * 3.0), -1.4 + 0.5 * sin(t * 0.8))
		friday.node.rotation.y = PI - 0.45
	for c in bird.clouds:
		c.position.z += dt * 20.0
		if c.position.z > 60.0: c.position.z -= 210.0
	if bird.island: bird.island.position = Vector3(26.0 - 0.5 * t, -520.0 / CELL, -330.0 + 7.0 * t)
	if bird.node_ap: bird.node_ap.speed_scale = 0.9 + 0.2 * sin(t * 0.7)
	# from behind over his shoulder with the island ahead, then round his left side to the head of the bird
	var k2 := smoothstep(4.5, 17.0, t)
	var a := lerpf(-0.42, -2.35, k2)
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
	var p: Array = K[i]
	var q: Array = K[mini(i + 1, K.size() - 1)]
	var k := smoothstep(0.0, 1.0, clampf((f - p[0]) / maxf(q[0] - p[0], 1.0), 0.0, 1.0))
	var ends := []
	for s in [p, q]:
		if s[4] is Array: ends.append(Vector3(s[4][0] * 16.0, s[4][2], s[4][1] * 16.0))
		else:
			var a := _who(int(s[4]))
			ends.append(Vector3(a.pos.x, a.pos.z + s[5], a.pos.y) if not a.is_empty() else eye.get("aim", Vector3(816, 200, 200)))
	var aim: Vector3 = ends[0].lerp(ends[1], k)
	if eye.is_empty(): eye = {"aim": aim}
	eye.aim = eye.aim.lerp(aim, 1.0 - exp(-dt * 4.5))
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
	return t.strip_edges()

func _update_words() -> void:
	var now := -1
	for i in film.says.size():
		if f >= film.says[i][0]: now = i
	box.visible = false
	if now >= 0:
		var s: Array = film.says[now]
		var until: float = film.says[now + 1][0] if now + 1 < film.says.size() else 1e9
		var at := f - float(s[0])
		var pages := []
		var start := 0.0
		for id in s[1]:
			var t := _text(id)
			pages.append([start, t])
			start += t.length() * 1.55 + 75.0
		var room_for: float = minf(until - s[0], start + 60.0)
		if at < room_for:
			var squeeze := minf(1.0, (until - float(s[0]) - 20.0) / start)      # as fast as the original goes on
			var page := 0
			for k in pages.size():
				if at >= pages[k][0] * squeeze: page = k
			label_.text = pages[page][1]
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
			cap.modulate.a = smoothstep(0.0, 0.14, u) * (1.0 - smoothstep(0.86, 1.0, u))
			cap.visible = true

# ---- the clock ----------------------------------------------------------------------------------------------------------
func _process(dt: float) -> void:
	if not shoot.is_empty(): f += 1.0
	elif player and player.playing: f = maxf(f, 640.0 + (player.get_playback_position() + AudioServer.get_time_since_last_mix() - AudioServer.get_output_latency()) * RATE)
	else: f += dt * RATE
	var s: Dictionary = {}
	for q in film.scenes:
		if f >= q.a - 14: s = q
	if not s.is_empty() and int(s.room) != room: _enter(s)
	if room >= 0:
		_update_actors(dt)
		_update_friday(dt)
		if room == 143: _update_bird(dt)
		else: _update_eye(dt)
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
	if shoot.size() > 2:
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
	if (ev is InputEventJoypadButton and ev.pressed) or (ev is InputEventKey and ev.pressed and not ev.echo) or (ev is InputEventMouseButton and ev.pressed):
		presses += 1
		skip_t = 3.0
		if presses >= 2 and ending == 0.0: ending = 0.01
