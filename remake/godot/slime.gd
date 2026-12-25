extends "res://main.gd"
# Preview of the slimes (recipes/slime.py) with their jelly shader. Not part of the village scene.
#   SLIME_OUT=<folder> SLIME_VIEW=clips|colours|sprite|fight [SLIME_FRAMES=264] [SLIME_STEP=2] godot --path remake/godot res://slime.tscn --disable-vsync
# clips: crawl, jump and shiver beside Nigel; colours: the six types; sprite: the drawn poses in the game's own camera direction;
# fight: Nigel hits twice, the third stroke pops it.
# palette of the ROM: 60 909090 484848, 61 4890d8 2448b4, 62 b49048 904800, 129 fcfc48 fc9000, 130 24b46c 246c00, 131 9000fc 4800b4;
# toned to the painted world (a little warmer and less pure, the white one milky)
const KINDS := {60: ["c4cac6", "5d6470"], 61: ["52a0dc", "1f459c"], 62: ["c08c40", "74390c"], 129: ["f4dc48", "d57c10"], 130: ["34b57e", "125c3c"], 131: ["9c48e0", "431698"]}

static var floor_shaders := {}
static var jelly: Shader
static func dress(model: Node3D, kind: int) -> MeshInstance3D:
	# The shader replaces the plain material of the GLB, the two solid parts take the palette's colours.
	var light := Color(KINDS[kind][0])
	var dark := Color(KINDS[kind][1])
	for item in model.find_children("*", "MeshInstance3D", true, false):
		var inst := item as MeshInstance3D
		for i in inst.mesh.get_surface_count():
			var m: Material
			if inst.mesh.surface_get_material(i).resource_name == "Jelly":
				m = ShaderMaterial.new()
				if jelly == null: jelly = load("res://slime.gdshader")      # held: else it is translated anew whenever the last slime has gone
				m.shader = jelly
				m.set_shader_parameter("light", light)
				m.set_shader_parameter("dark", dark)
			else:
				m = StandardMaterial3D.new()
				# Unshaded: inside the jelly it would lie in the body's own shadow.
				m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				m.albedo_color = dark.lerp(light, 0.15)
			inst.set_surface_override_material(i, m)
		inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# A material that reads the screen throws no shadow. A second, invisible copy does.
	# Its shape weights must follow the visible one (follow()).
	var seen := model.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D
	var caster := MeshInstance3D.new()
	caster.name = "Shade"
	caster.mesh = seen.mesh
	caster.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	seen.add_child(caster)
	# Where it touches: a soft dark patch, and in the shadow a pool of the light that came through the jelly.
	for part in [["Contact", Vector2.ZERO, 34.0, Color(0.10, 0.09, 0.13), "blend_mul"], ["Glow", Vector2(4.6, -6.6), 19.0, light * 0.26, "blend_add"]]:
		var quad := MeshInstance3D.new()
		quad.name = part[0]
		var pm := PlaneMesh.new()
		pm.size = Vector2.ONE * part[2]
		quad.mesh = pm
		quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var fm := ShaderMaterial.new()
		if not floor_shaders.has(part[0]):      # built once: every new shader has to be translated for the graphics chip, a hitch
			floor_shaders[part[0]] = Shader.new()
			floor_shaders[part[0]].code = FLOOR_SHADER % [part[4], "mix(vec3(1.0), tone, a * 0.78 * power)" if part[0] == "Contact" else "tone * a * a * power"]
		fm.shader = floor_shaders[part[0]]
		fm.set_shader_parameter("tone", Vector3(part[3].r, part[3].g, part[3].b))
		quad.material_override = fm
		quad.set_meta("away", part[1])
		model.add_child(quad)
	return seen

const FLOOR_SHADER := """
shader_type spatial;
render_mode unshaded, %s, depth_draw_never, shadows_disabled, cull_disabled;
uniform vec3 tone;
uniform float power = 1.0;
void fragment() {
	float r = length(UV - 0.5) * 2.0;
	float a = pow(1.0 - smoothstep(0.42, 1.0, r), 1.3);
	ALBEDO = %s;
}
"""

static var sunny := true                 # the pool of light belongs to the sun; in the dark shrines it was a white shadow (user 2026-12-24): dungeon.gd turns it off
static func ground(model: Node3D, height: float, power := 1.0) -> void:
	# The patches stay on the floor while the figure is `height` above it, wider and weaker the higher it is.
	# `away` is a direction of the world (the sun's), the figure may be turned.
	for key in ["Contact", "Glow"]:
		var quad := model.get_node_or_null(key) as MeshInstance3D
		if quad == null:
			continue
		var away: Vector2 = quad.get_meta("away") * (1.0 + height * 0.09)
		var flat := Vector3(away.x, 0, away.y).rotated(Vector3.UP, -model.rotation.y)
		quad.position = Vector3(flat.x, 0.22 - height, flat.z)
		(quad.material_override as ShaderMaterial).set_shader_parameter("power", power / (1.0 + height * (0.35 if key == "Contact" else 0.08)) * (1.0 if sunny or key == "Contact" else 0.0))

static func follow(seen: MeshInstance3D) -> void:
	var caster := seen.get_node("Shade") as MeshInstance3D
	for i in seen.get_blend_shape_count():
		caster.set_blend_shape_value(i, seen.get_blend_shape_value(i))

static func tune(seen: MeshInstance3D, key: String, value: float) -> void:
	(seen.get_surface_override_material(0) as ShaderMaterial).set_shader_parameter(key, value)

# ---- popping ---------------------------------------------------------------------------------------------------
# Drops fly out in an arc, flatten into small puddles where they land and dry up. Everything follows from the time
# since the pop (60 per second) and the seed, nothing is simulated step by step.
const DROPS := 26
const DRY := 74.0          # the last puddle is gone after this many frames

class Pop extends Node3D:
	var drops := MultiMesh.new()
	var data: Array[Dictionary] = []
	func _init(kind: int, chance: int) -> void:
		var ball := SphereMesh.new()
		ball.radius = 1.0
		ball.height = 2.0
		ball.radial_segments = 20
		ball.rings = 10
		drops.transform_format = MultiMesh.TRANSFORM_3D
		drops.mesh = ball
		drops.instance_count = DROPS + 1
		var m := ShaderMaterial.new()
		m.shader = load("res://slime.gdshader")
		m.set_shader_parameter("light", Color(KINDS[kind][0]))
		m.set_shader_parameter("dark", Color(KINDS[kind][1]))
		m.set_shader_parameter("middle", 0.0)
		m.set_shader_parameter("body", 0.55)
		for shade in [false, true]:
			var inst := MultiMeshInstance3D.new()
			inst.multimesh = drops
			if shade:
				inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
				inst.material_override = StandardMaterial3D.new()
			else:
				inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				inst.material_override = m
			add_child(inst)
		var r := RandomNumberGenerator.new()
		r.seed = chance
		for i in DROPS:
			var a := TAU * (i + r.randf_range(-0.35, 0.35)) * 0.381966      # golden angle: even all round
			var high := (i + 0.5) / DROPS
			var out := Vector3(sin(a), 0, cos(a))
			data.append({"from": out * 9.5 * sqrt(1.0 - high * high) + Vector3.UP * (2.0 + 12.0 * high), "size": r.randf_range(0.8, 1.5) if i % 3 else r.randf_range(1.8, 2.6),
				"speed": out * r.randf_range(0.45, 1.15) * (1.15 - 0.6 * high) + Vector3.UP * r.randf_range(0.7, 1.3) * (0.6 + 1.1 * high)})
	func show_at(t: float) -> void:
		visible = t >= 0 and t < DRY
		if not visible:
			return
		const G := 0.135
		for i in DROPS:
			var d := data[i]
			var h: float = d.from.y - d.size * 0.4
			var land: float = (d.speed.y + sqrt(d.speed.y * d.speed.y + 2.0 * G * h)) / G
			var s: float = d.size * minf(1.0, 0.55 + t * 0.15)
			if t < land:
				var p: Vector3 = d.from + d.speed * t + Vector3.DOWN * G * t * t * 0.5
				var v: Vector3 = d.speed + Vector3.DOWN * G * t
				var pull := 1.0 + minf(v.length() * 0.22, 0.45)
				var up := v.normalized()
				var side := up.cross(Vector3(0.3, 0.1, 0.95)).normalized()
				drops.set_instance_transform(i, Transform3D(Basis(side * s / sqrt(pull), up * s * pull, side.cross(up) * s / sqrt(pull)), p))
			else:
				var w := t - land
				var flat := smoothstep(0.0, 6.0, w)
				var left := 1.0 - smoothstep(12.0, 30.0, w)
				var wide: float = d.size * lerpf(1.0, 1.7, flat) * (0.25 + 0.75 * left)
				var tall: float = d.size * lerpf(0.8, 0.26, flat) * left
				var p: Vector3 = d.from + d.speed * land
				drops.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3(wide, maxf(tall, 0.001), wide) if left > 0.0 else Vector3.ONE * 0.0001), Vector3(p.x, tall * 0.55, p.z)))
		# What is left of the body: one low puddle that dries up last.
		var grow := smoothstep(-2.0, 9.0, t)
		var rest := 1.0 - smoothstep(34.0, DRY, t)
		drops.set_instance_transform(DROPS, Transform3D(Basis.from_scale(Vector3(lerpf(7.0, 10.5, grow) * (0.2 + 0.8 * rest), lerpf(4.5, 1.1, grow) * rest + 0.001, lerpf(7.0, 9.6, grow) * (0.2 + 0.8 * rest))), Vector3(0, 0.25 * rest, 0)))

var pop: Pop
var hero: AnimationPlayer
var view := OS.get_environment("SLIME_VIEW")
var actors: Array[Dictionary] = []

func _slime(kind: int, at: Vector3, turn: float) -> Dictionary:
	var n := _load_glb(preload("res://where.gd").assets() + "/game/near/slime/Slime.glb")
	var seen := dress(n, kind)
	n.position = at
	n.rotation_degrees.y = turn
	world.add_child(n)
	var d := {"node": n, "ap": _find_player(n), "home": at, "seen": seen, "turn": deg_to_rad(turn)}
	d.ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	actors.append(d)
	return d

func _pose(d: Dictionary, clip: String, f: float, forward := 0.0, up := 0.0) -> void:
	d.ap.play(clip)
	d.ap.seek(f / 60.0, true)
	follow(d.seen)
	d.node.position = d.home + Vector3(sin(d.turn), 0, cos(d.turn)) * forward + Vector3.UP * up
	ground(d.node, up)

func _place(f: int) -> void:
	if view == "clips":
		# There and back: two crawl cycles or one jump, then half a turn while resting.
		var c := f % 264
		var h := c % 132
		var way := 1.0 if c < 132 else -1.0
		var d := actors[0]
		_pose(d, "Walk" if h < 88 else "Stand", h % 44 if h < 88 else 0, way * (minf(h, 88) / 44.0 - 1.0) * 7.0)
		d.node.rotation.y = d.turn + PI * smoothstep(90, 128, h) + (0.0 if way > 0 else PI)
		d = actors[1]
		var t := clampf((h - 13) / 31.0, 0, 1)
		_pose(d, "Jump" if h < 68 else "Stand", h if h < 68 else 0, way * 30.0 * (t - 0.5), 60.0 * t * (1 - t))
		d.node.rotation.y = d.turn + PI * smoothstep(84, 124, h) + (0.0 if way > 0 else PI)
		var w := c % 132
		_pose(actors[2], "Wobble" if w < 64 else "Stand", w if w < 64 else (w - 64) * 96.0 / 68.0)
	elif view == "fight":
		# Three strokes 58 frames apart, the cut meets the slime at clip frame 17. The third one pops it.
		var d := actors[0]
		var n := f / 58
		var h := f % 58
		var hit := n * 58 + 17
		if n < 3:
			hero.play("Slash")
			hero.seek(minf(h, 53) / 60.0, true)
		else:
			hero.play("Stand")
			hero.seek((f - 174) / 60.0, true)
		var since := f - (hit if h >= 17 else hit - 58)
		if n > 2:
			since = f - 133
		var dead := f >= 133
		var idle := f < 17 or (not dead and since >= 34)
		if idle:
			_pose(d, "Stand", f % 96)
		elif dead:
			_pose(d, "Burst", minf(since, 12))
		else:
			_pose(d, "Hit", since)
		# The blow pushes it back a little.
		d.node.position.x += 5.0 * (smoothstep(17, 27, f) + smoothstep(75, 85, f))
		tune(d.seen, "flash", 0.18 * (1.0 - smoothstep(0.0, 6.0, since)) if f >= 17 and since >= 0 else 0.0)
		tune(d.seen, "fade", 1.0 - smoothstep(9.0, 13.0, since) if dead else 1.0)
		d.node.visible = not dead or since < 13
		pop.position = d.node.position
		pop.show_at(f - 133 - 9)
	elif view == "sprite":
		var i := 0
		for p in [["Stand", 0], ["Walk", 12], ["Walk", 22], ["Walk", 33], ["Jump", 19], ["Jump", 27], ["Wobble", 18], ["Wobble", 22]]:
			_pose(actors[i], p[0], p[1])
			i += 1
	else:
		for i in actors.size():
			_pose(actors[i], "Stand", (f + 16 * i) % 96)

func _ready() -> void:
	_build_environment()
	world = Node3D.new()
	world.scale = Vector3.ONE / CELL
	add_child(world)
	_build_ground()
	var vp := SubViewport.new()
	vp.size = Vector2i(1200, 520)
	vp.world_3d = get_viewport().world_3d
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	cam = Camera3D.new()
	vp.add_child(cam)
	cam.fov = 24.0
	var look := Vector3(0, 0.75, 0)
	if view == "clips":
		_slime(60, Vector3(-46, 0, 2), 50)
		_slime(61, Vector3(-6, 0, 0), 50)
		_slime(130, Vector3(29, 0, 4), 30)
		var nigel := _model(preload("res://where.gd").assets(), {"file": "nigel_study/shoulder02/Nigel.glb"})
		if nigel:
			nigel.position = Vector3(60, 0, -4)
			nigel.rotation_degrees.y = -25
			world.add_child(nigel)
			var ap := _find_player(nigel)
			ap.play("Stand")
		cam.position = Vector3(0, 4.6, 11.0)
		look.y = 1.05
	elif view == "fight":
		vp.size = Vector2i(900, 520)
		_slime(int(OS.get_environment("SLIME_KIND")) if OS.get_environment("SLIME_KIND") != "" else 61, Vector3(10, 0, 0), -90)
		var nigel := _model(preload("res://where.gd").assets(), {"file": "nigel_study/shoulder02/Nigel.glb"})
		nigel.position = Vector3(-16, 0, 0)
		nigel.rotation_degrees.y = 90
		world.add_child(nigel)
		hero = _find_player(nigel)
		hero.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		pop = Pop.new(61, 7)
		world.add_child(pop)
		cam.position = Vector3(1.6, 3.9, 8.6)
		look = Vector3(0.2, 0.95, 0)
	elif view == "sprite":
		vp.size = Vector2i(1600, 260)
		for i in 8:
			_slime(60, Vector3(i * 32 - 112, 0, 0).rotated(Vector3.UP, 0), 0)
		cam.projection = Camera3D.PROJECTION_ORTHOGONAL
		cam.size = 2.6
		cam.position = Vector3(0, 12.2, 20)
		for d in actors:
			d.turn = deg_to_rad(-45)
			d.node.rotation.y = d.turn
	else:
		var i := 0
		for k in KINDS:
			_slime(k, Vector3((i % 3) * 34 - 34, 0, (i / 3) * 30 - 18), 20 - 15 * (i % 3))
			i += 1
		cam.position = Vector3(0, 4.6, 8.6)
		look.y = 0.35
	cam.look_at_from_position(cam.position, look)
	cam.current = true
	var folder := OS.get_environment("SLIME_OUT")
	if folder == "":
		return
	DirAccess.make_dir_recursive_absolute(folder)
	var count := maxi(1, int(OS.get_environment("SLIME_FRAMES")))
	var every := maxi(1, int(OS.get_environment("SLIME_STEP")))
	# Drawn on demand without the window: a covered window only gets one frame per second.
	# The idle frame in between hands moved nodes and Nigel's skeleton to the renderer.
	RenderingServer.render_loop_enabled = false
	for warm in 8:
		_place(0)
		await get_tree().process_frame
		RenderingServer.force_draw(false)
	for f in range(0, count, every):
		_place(f)
		await get_tree().process_frame
		RenderingServer.force_draw(false)
		vp.get_texture().get_image().save_png("%s/%s_%03d.png" % [folder, view, f])
	print("saved ", folder)
	get_tree().quit()

func _process(_delta: float) -> void:
	if OS.get_environment("SLIME_OUT") == "" and actors:
		frame += 1
		_place(frame)

func _input(event: InputEvent) -> void:
	# Not while recording: a pad used in another window reaches this one, too.
	if event.is_action_pressed("ui_cancel") and OS.get_environment("SLIME_OUT") == "":
		get_tree().quit()
