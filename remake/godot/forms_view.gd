extends Node3D
# Test aid for Nigel's transformations (forms_fx.gd): one figure, its clips one after the other with fire, wind and lightning; made for --write-movie.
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
var slow: Array = []                     # [ms, clip, picture]
var v: PackedFloat64Array

func _ready() -> void:
	var form := OS.get_environment("FORM") if OS.get_environment("FORM") != "" else "dragon"
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	doc.append_from_file(preload("res://where.gd").assets().path_join("game/near/nigel_study/forms04/moves/%s.glb" % FILES[form]), st)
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
	else:
		fx.step("", 0.0)
		after += 1
		if after > 50:
			slow.sort_custom(func(a, b): return a[0] > b[0])
			print("slowest passes of the effects (ms, clip, picture): ", slow.slice(0, 7), "  middle ", slow[slow.size() / 2][0])
			get_tree().quit()
