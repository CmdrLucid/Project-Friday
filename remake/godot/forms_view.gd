extends Node3D
# Test aid for Nigel's transformations (forms_fx.gd): one figure, its clips one after the other with fire, wind and lightning; made for --write-movie.
# FORM_NIGEL=1: first Nigel with the rolled up staff on his belt (staff.gd): stands, walks, runs, takes it, it grows, he lifts it, changes; at the end back again, and it rolls itself up.
# FORM = bird | dragon | beast, FORM_CLIPS = Appear,Stand:40,Ability,..  (name or name:pictures), FORM_VIEW = yaw,pitch,distance,height,share of his way the lens goes along
const LOOPS := ["Stand", "Walk", "Run", "Fly", "Glide"]
const SPEED := {"bird": {"Walk": 0.35, "Run": 1.44, "Fly": 1.1, "Glide": 1.1}, "dragon": {"Walk": 0.38, "Run": 1.56}, "beast": {"Walk": 0.42, "Run": 2.84}}      # printed by nigel_forms_moves.py
const HIGH := 34.0                      # so high he flies here
const FILES := {"bird": "NorthwindBird", "dragon": "FireDragon", "beast": "ThunderBeast"}
var ap: AnimationPlayer
var fx
var figure: Node3D
var skel: Skeleton3D
var cam := Camera3D.new()
var list: Array = []
var at := 0
var f := 0.0
var after := 0
var go_on := 0.0
var hero: Node3D
var hero_ap: AnimationPlayer
var staff
var part := 0                           # 0 Nigel, 1 the form, 2 back again
var steps: Array = []                   # of Nigel: [clip, last picture, first picture]
var n_at := 0
var n_f := 0.0
var slow: Array = []                     # [ms, clip, picture]
var v: PackedFloat64Array

func _ready() -> void:
	var form := OS.get_environment("FORM") if OS.get_environment("FORM") != "" else "dragon"
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	doc.append_from_file(preload("res://where.gd").assets().path_join("Heart of Diamond/%s.glb" % FILES[form]), st)
	figure = doc.generate_scene(st, 60)
	add_child(figure)
	ap = figure.find_children("*", "AnimationPlayer", true, false).front()
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	skel = figure.find_children("*", "Skeleton3D", true, false).front()
	fx = preload("res://forms_fx.gd").new()
	add_child(fx)
	fx.setup(figure, form)
	for c in (OS.get_environment("FORM_CLIPS") if OS.get_environment("FORM_CLIPS") != "" else "Appear,Stand:40,Ability,Stand:30,Leap").split(","):
		var n := c.get_slice(":", 0)
		list.append([n, int(c.get_slice(":", 1)) if ":" in c else int(round(ap.get_animation(n).length * 60.0))])
	v = (OS.get_environment("FORM_VIEW") if OS.get_environment("FORM_VIEW") != "" else "45,10,190,24,0.5").split_floats(",")
	cam.fov = 30
	cam.far = 4000
	add_child(cam)
	var env := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.16, 0.20, 0.27)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.72, 0.80, 0.95)
	e.ambient_light_energy = 0.55
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	e.tonemap_white = 6.0             # as in the rooms (room.gd)
	e.glow_enabled = true
	e.glow_intensity = 0.35
	e.glow_bloom = 0.04
	e.fog_enabled = true
	e.fog_light_color = Color(0.16, 0.20, 0.27)
	e.fog_density = 0.0016
	env.environment = e
	add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48, 38, 0)
	sun.light_color = Color(1.0, 0.93, 0.82)
	sun.light_energy = 0.95
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 500
	add_child(sun)
	var ground := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(3000, 3000)
	ground.mesh = pm
	var gm := ShaderMaterial.new()
	gm.shader = Shader.new()
	gm.shader.code = "shader_type spatial;\nvarying vec3 w;\nvoid vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }\nvoid fragment() { vec2 c = floor(w.xz / 16.0); float k = mod(c.x + c.y, 2.0); ALBEDO = mix(vec3(0.17, 0.27, 0.14), vec3(0.20, 0.31, 0.16), k); ROUGHNESS = 1.0; }"
	ground.material_override = gm
	add_child(ground)
	if OS.get_environment("FORM_NIGEL") == "1": _hero()

func _show() -> void:
	if at < list.size():
		ap.play(list[at][0])
		ap.seek(minf(fmod(f, maxf(1.0, ap.current_animation_length * 60.0)) if ap.get_animation(list[at][0]).loop_mode != Animation.LOOP_NONE or list[at][0] in LOOPS else f, ap.current_animation_length * 60.0 - 0.01) / 60.0, true)
	var root := skel.global_transform * skel.get_bone_global_pose(skel.find_bone("Root")).origin
	var mid := Vector3(0, v[3], root.z * v[4])
	var a := deg_to_rad(v[0])
	var p := deg_to_rad(v[1])
	cam.look_at_from_position(mid + Vector3(sin(a) * cos(p), sin(p), cos(a) * cos(p)) * v[2], mid)

func _process(_d: float) -> void:
	if hero and part != 1:
		_nigel()
		return
	_show()
	var was := Time.get_ticks_usec()          # only the effects, not the pose
	if at < list.size():
		fx.step(list[at][0], fmod(f, round(ap.current_animation_length * 60.0)) if list[at][0] in LOOPS else f)
		slow.append([snappedf((Time.get_ticks_usec() - was) / 1000.0, 0.1), list[at][0], int(f)])
		figure.position.z += SPEED[fx.kind].get(list[at][0], 0.0)
		figure.position.y = move_toward(figure.position.y, HIGH if list[at][0] in ["Fly", "Glide"] else 0.0, 2.0)
		f += 1.0
		if f >= list[at][1]:
			if list[at][0] == "Leap" or (list[at][0] == "Ability" and fx.kind == "beast"): go_on = roundf((skel.get_bone_global_pose(skel.find_bone("Root")).origin - skel.get_bone_rest(skel.find_bone("Root")).origin).z)
			at += 1
			f = 0.0
			if at < list.size() and go_on != 0.0:      # he has really gone forward: the next clip starts where he stands
				figure.position.z += go_on
				go_on = 0.0
	elif hero:
		part = 2
		n_f = 0.0
	else:
		fx.step("", 0.0)
		after += 1
		if after > 50:
			slow.sort_custom(func(a, b): return a[0] > b[0])
			print("slowest passes of the effects (ms, clip, picture): ", slow.slice(0, 7), "  middle ", slow[slow.size() / 2][0])
			get_tree().quit()

func _hero() -> void:
	hero = preload("res://staff.gd")._load(preload("res://where.gd").assets().path_join("game/near/nigel_study/charm01/Nigel.glb"))
	add_child(hero)
	hero_ap = hero.find_children("*", "AnimationPlayer", true, false).front()
	hero_ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	hero_ap.play("Stand")
	hero_ap.seek(0.0, true)
	staff = preload("res://staff.gd").new()
	hero.add_child(staff)
	if not staff.give(hero): push_error("no staff")
	figure.visible = false
	steps = [["Stand", 50, 0], ["Walk", 96, 0], ["Run", 80, 0], ["Stand", 30, 0], ["StaffGrow", 72, 0], ["StaffShoulder", 41, 0], ["StaffStand", 50, 0], ["StaffWalk", 96, 0], ["StaffRun", 80, 0], ["StaffStand", 30, 0], ["StaffRaise", 116, 0]]
	if OS.get_environment("FORM_HOLD") != "": steps = [[OS.get_environment("FORM_HOLD").get_slice(":", 0), 24, 0]]      # one clip, standing at one picture
	elif OS.get_environment("FORM_SHORT") == "1": steps = [["Stand", 30, 0], ["StaffGrow", 72, 0], ["StaffRaise", 116, 41]]

func _sheen(k: float) -> void:
	for m: MeshInstance3D in hero.find_children("*", "MeshInstance3D", true, false):
		if not staff.model.is_ancestor_of(m) and m != staff.model: m.material_overlay = fx.sheen if k > 0.01 else null
	fx.sheen.set_shader_parameter("strong", k)

func _pose(clip: String, sec: float) -> void:
	hero_ap.play(clip)
	hero_ap.seek(sec, true)

func _nigel() -> void:
	var c: Color = fx.TINT[fx.kind]
	fx.step("", 0.0)
	if part == 0:
		var clip: String = steps[n_at][0]
		var long := hero_ap.get_animation(clip).length
		if OS.get_environment("FORM_HOLD") != "": n_f = clampf(n_f, 0, 23)
		if OS.get_environment("FORM_HOLD") != "": _pose(clip, float(OS.get_environment("FORM_HOLD").get_slice(":", 1)) / 60.0)
		else: _pose(clip, minf(n_f / 60.0, long) if clip in ["StaffRaise", "StaffGrow", "StaffShoulder"] else fmod(n_f / 60.0, long))
		hero.position.z += {"StaffWalk": 0.55, "StaffRun": 1.35, "Walk": 0.55, "Run": 1.35}.get(clip, 0.0)
		staff.shine(0.0, 0.0, c)
		if clip == "StaffGrow":
			if n_f == 21: fx.sound("staff_lift")
			staff.shine(smoothstep(26, 56, n_f), 0.75 * smoothstep(24, 34, n_f) * (1.0 - smoothstep(54, 70, n_f)), c)      # the light runs ahead of the wood
			if n_f == 57:
				fx.sound("staff_thud")
				fx._dust(Vector3(staff.foot_at().x, 0, staff.foot_at().z), 9, 0.5, Color(0.80, 0.78, 0.74), 2, 7, 0.30)
		if clip == "StaffRaise":
			if n_f == 8: fx.sound("staff_lift")
			if n_f == 40:
				fx.sound("staff_thud")
				fx._dust(Vector3(staff.foot_at().x, 0, staff.foot_at().z), 9, 0.5, Color(0.80, 0.78, 0.74), 2, 7, 0.30)
			if n_f == 64: fx.sound("staff_light")
			var go := smoothstep(64, 100, n_f)
			staff.shine(lerpf(0.30, 1.0, go), smoothstep(62, 70, n_f) * (1.0 + 0.9 * smoothstep(92, 104, n_f)), c)
			if n_f > 74:
				fx.flash(staff.roll_at(), lerpf(0.10, 0.85, smoothstep(74, 104, n_f)), lerpf(8, 34, smoothstep(74, 104, n_f)))
				for i in 2: fx.puff(2, staff.roll_at() + fx._ball() * lerpf(7.0, 3.0, go), fx._ball() * 0.12 + Vector3.UP * 0.08, 24, 1.1, 0.3, c)
			_sheen(smoothstep(90, 104, n_f))
			hero.scale = Vector3.ONE * lerpf(1.0, 0.30, smoothstep(103, 115, n_f))      # he becomes the ball out of which the form grows
			if n_f == 104: fx.flash(hero.global_position + Vector3.UP * 16, 1.5, 90)
		n_f += 1.0
		if n_f >= steps[n_at][1]:
			n_at += 1
			n_f = float(steps[n_at][2]) if n_at < steps.size() else 0.0
			if n_at >= steps.size():
				part = 1
				hero.visible = false
				figure.visible = true
				figure.position = hero.position
				_sheen(0.0)
		_look(hero.position.z, 1.0)
	else:                                  # back: the form rolls up again, he stands there
		if n_f < 30.0:
			ap.play("Appear")
			ap.seek((30.0 - n_f) / 60.0, true)
			for m: MeshInstance3D in figure.find_children("*", "MeshInstance3D", true, false): m.material_overlay = fx.sheen
			fx.sheen.set_shader_parameter("strong", smoothstep(0, 7, n_f))
			fx.flash(figure.global_position + Vector3.UP * lerpf(18, 6, n_f / 30.0), 0.8, lerpf(70, 40, n_f / 30.0))
			if n_f == 0: fx.sound("staff_light", 1.0)
		else:
			if n_f == 30:
				figure.visible = false
				hero.visible = true
				hero.position = figure.position
				hero.scale = Vector3.ONE
				fx._dust(hero.position, 12, 0.9, Color(0.80, 0.78, 0.74), 4, 13, 0.30)
				for i in 30: fx.puff(2, hero.position + Vector3.UP * 14 + fx._ball() * 5.0, fx._ball().normalized() * randf_range(0.5, 1.4), randf_range(20, 44), 1.8, 0.4, c, 1.0, -0.004, 0.04)
			if n_f < 110.0: _pose("StaffStand", fmod((n_f - 30.0) / 60.0, 1.0))      # on his shoulder, then it rolls itself up again and hangs on his belt
			elif n_f < 204.0: _pose("StaffAway", (n_f - 110.0) / 60.0)
			else: _pose("Stand", fmod((n_f - 204.0) / 60.0, 1.0))
			if n_f == 152: fx.sound("staff_lift")
			staff.shine(1.0, 1.0 - smoothstep(36, 80, n_f), c)
			_sheen(1.0 - smoothstep(32, 52, n_f))
		n_f += 1.0
		_look(figure.position.z, 1.0)
		if n_f > 270: get_tree().quit()

func _look(z: float, near: float) -> void:
	if OS.get_environment("FORM_HAND") != "":      # close to his right hand, the lens goes round it: once in FORM_HAND pictures
		var b: Transform3D = staff.skel.global_transform * staff.skel.get_bone_global_pose(staff.skel.find_bone("Curl.R"))
		var w := TAU * Engine.get_process_frames() / float(OS.get_environment("FORM_HAND"))
		cam.look_at_from_position(b.origin + Vector3(sin(w), 0.18, cos(w)) * 17.0, b.origin)
		return
	var mid := Vector3(0, v[3] - 6.0, z * 0.97)
	var a := deg_to_rad(v[0])
	var p := deg_to_rad(v[1])
	cam.look_at_from_position(mid + Vector3(sin(a) * cos(p), sin(p), cos(a) * cos(p)) * v[2] * 0.78 * near * (float(OS.get_environment("FORM_NEAR")) if OS.get_environment("FORM_NEAR") != "" else 1.0), mid)
