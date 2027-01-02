extends Node3D
# THE GAIA EFFECT (Statue of Gaia, charged stroke of the Gaia Sword): the ground rumbles and stones come down round Nigel.
# Original: GaiaEffect $016712: 41 stones in three sizes (SwordGfx Gaia $007FF0: a great lump, a middle one, crumbs; the great ones fall fastest), each comes twice, 130 pictures; the game stands still as long.
# Here as in the classic game with its option (landstalker/tools/patch_gaia.py): Live = the game goes on while they fall; Original = everything stands still (the tree is paused, like the menu).
# The stones are only to be seen: every enemy of the room was struck before they fall (training.gd _gaia_strikes).
const MANY := 41
const WAVES := 2
const LONG := 130                      # passes the original stands still
const NEAR := 20.0                     # so far round him they come down
const FAR := 175.0
const SIZES := [[8.2, 6.2], [5.0, 4.8], [2.8, 3.6]]      # half width, fastest fall per pass (7, 5, 3 lines a picture there)
const PULL := 0.20
const CHIPS := 150
const PUFFS := 130
const BROWN := Color(0.40, 0.28, 0.125)      # the two colours of the stones in the original: 136 102 34 and darker

var f := 0
var holds := false
var g: Node                            # the place (training.gd)
var stones: Array = []                 # {at, v, size, big, turn, axis, spin, ground, late, form, tone}
var chips: Array = []                  # [place, way, size, axis, angle, spin, age, life, ground, tone]
var puffs: Array = []                  # [place, way, size, age, life]
var forms: Array[MultiMesh] = []
var crumbs := MultiMesh.new()
var dust := MultiMesh.new()
var chance := RandomNumberGenerator.new()
var loud: Array = []
static var meshes: Array = []
static var stone_look: StandardMaterial3D
static var dust_look: StandardMaterial3D

static func _lump(seed_: int, rough: float) -> ArrayMesh:      # a worn stone: a ball pushed in and out, flat where pieces broke off
	var ball := SphereMesh.new()
	ball.radius = 1.0
	ball.height = 2.0
	ball.radial_segments = 18
	ball.rings = 10
	var a := ball.get_mesh_arrays()
	var r := RandomNumberGenerator.new()
	r.seed = seed_
	var cuts := []
	for k in 7: cuts.append([Vector3(r.randf_range(-1, 1), r.randf_range(-1, 1), r.randf_range(-1, 1)).normalized(), r.randf_range(0.66, 0.88)])
	var n := FastNoiseLite.new()
	n.seed = seed_
	n.frequency = 0.9
	var tall := r.randf_range(0.95, 1.2)
	var wide := r.randf_range(0.76, 0.92)
	var places: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var tones := PackedColorArray()
	for i in places.size():
		var p := places[i].normalized()
		var far := 1.0 + n.get_noise_3dv(p) * rough
		for c in cuts:
			var d: float = p.dot(c[0]) * far
			if d > c[1]: far *= lerpf(1.0, c[1] / d, 0.85)
		var t := clampf(0.72 + (far - 0.80) * 1.2, 0.5, 1.0)      # darker in the hollows
		tones.append(Color(t, t, t))
		places[i] = p * far * Vector3(1.0, tall, wide)
	a[Mesh.ARRAY_VERTEX] = places
	a[Mesh.ARRAY_COLOR] = tones
	a[Mesh.ARRAY_TANGENT] = null
	var st := SurfaceTool.new()
	st.create_from_arrays(a)
	st.generate_normals()
	return st.commit()

static func _looks() -> void:
	if not meshes.is_empty(): return
	for k in 3: meshes.append(_lump(31 + 7 * k, 0.34))
	stone_look = StandardMaterial3D.new()
	stone_look.vertex_color_use_as_albedo = true
	stone_look.roughness = 0.92
	var noise := FastNoiseLite.new()
	noise.frequency = 0.03
	noise.fractal_octaves = 4
	var ramp := Gradient.new()
	ramp.set_color(0, Color(0.70, 0.66, 0.60))
	ramp.set_color(1, Color(1.0, 0.98, 0.92))
	var pic := NoiseTexture2D.new()
	pic.width = 128
	pic.height = 128
	pic.seamless = true
	pic.noise = noise
	pic.color_ramp = ramp
	stone_look.albedo_texture = pic
	stone_look.uv1_triplanar = true
	stone_look.uv1_scale = Vector3.ONE * 0.5
	var soft := Gradient.new()
	soft.set_color(0, Color(1, 1, 1, 0.75))
	soft.set_color(1, Color(1, 1, 1, 0.0))
	var spot := GradientTexture2D.new()
	spot.gradient = soft
	spot.fill = GradientTexture2D.FILL_RADIAL
	spot.fill_from = Vector2(0.5, 0.5)
	spot.fill_to = Vector2(1.0, 0.5)
	dust_look = StandardMaterial3D.new()
	dust_look.albedo_texture = spot
	dust_look.vertex_color_use_as_albedo = true
	dust_look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	dust_look.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	dust_look.billboard_keep_scale = true
	dust_look.roughness = 1.0
	dust_look.proximity_fade_enabled = true
	dust_look.proximity_fade_distance = 0.15

func _many(mm: MultiMesh, mesh: Mesh, count: int, look: Material, shade: bool) -> void:
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = mesh
	mm.instance_count = count
	mm.visible_instance_count = 0
	var n := MultiMeshInstance3D.new()
	n.multimesh = mm
	n.material_override = look
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shade else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.custom_aabb = AABB(Vector3.ONE * -1e4, Vector3.ONE * 2e4)
	add_child(n)

func _init() -> void:
	_looks()
	for k in 3:
		forms.append(MultiMesh.new())
		_many(forms[k], meshes[k], MANY * WAVES, stone_look, true)
	_many(crumbs, meshes[1], CHIPS, stone_look, false)
	var q := QuadMesh.new()
	q.size = Vector2(2, 2)
	_many(dust, q, PUFFS, dust_look, false)

# `place` = the scene; its _rock_ground tells how high the ground lies, null = nothing there
func start(place: Node, live: bool, seed_: int) -> void:
	g = place
	holds = not live
	chance.seed = seed_
	for w in WAVES:
		for i in MANY:
			var big := i % 3
			var at := Vector2.ZERO
			var ground = null
			for again in 7:
				at = Vector2.from_angle(chance.randf() * TAU) * sqrt(chance.randf_range(NEAR * NEAR / (FAR * FAR), 1.0)) * FAR + Vector2(g.pos.x, g.pos.y)
				ground = g._rock_ground(at.x, at.y)
				if ground != null and (ground > g.pos.z + 72.0 or ground < g.pos.z - 130.0): ground = null      # a wood, a roof, the abyss
				if ground != null: break
			if ground == null: continue
			var size: float = SIZES[big][0] * chance.randf_range(0.82, 1.15)
			stones.append({"at": Vector3(at.x - g.ORIGIN.x, g.FLOOR + maxf(ground, g.pos.z) + chance.randf_range(130.0, 200.0), at.y - g.ORIGIN.y), "v": 1.6, "size": size, "big": big, "form": chance.randi() % 3,
				"axis": Vector3(chance.randf_range(-1, 1), chance.randf_range(-0.4, 0.4), chance.randf_range(-1, 1)).normalized(), "turn": chance.randf() * TAU, "spin": chance.randf_range(0.03, 0.11), "ground": g.FLOOR + ground + size * 0.5,
				"late": w * 46 + chance.randi_range(0, 42), "age": 0, "tone": BROWN * chance.randf_range(0.82, 1.18)})
	if holds:
		process_mode = Node.PROCESS_MODE_ALWAYS
		loud = g.sfx.values()                 # what sounds goes on while everything stands
		if g.music != null: loud.append(g.music)
		loud = loud.filter(func(p): return p.process_mode == Node.PROCESS_MODE_INHERIT)
		for p in loud: p.process_mode = Node.PROCESS_MODE_ALWAYS
		get_tree().paused = true

func falls() -> bool: return not stones.is_empty()

func _go_on() -> void:
	holds = false
	get_tree().paused = false
	for p in loud: if is_instance_valid(p): p.process_mode = Node.PROCESS_MODE_INHERIT
	loud.clear()
	g.cam.v_offset = 0.0
	process_mode = Node.PROCESS_MODE_INHERIT

func _exit_tree() -> void:
	if holds: _go_on()

func _physics_process(_dt: float) -> void:
	f += 1
	if holds:
		g.cam.v_offset = (0.05 if f % 4 < 2 else -0.05) * (1.0 - smoothstep(LONG - 30.0, LONG, f))      # $016848: up and down by 4 lines, all the time
		if f >= LONG: _go_on()
	_fall()
	_scatter()
	if stones.is_empty() and chips.is_empty() and puffs.is_empty() and not holds: queue_free()

func _fall() -> void:
	var n := [0, 0, 0]
	for s in stones.duplicate():
		if f < s.late: continue
		s.age += 1
		s.v = minf(s.v + PULL, SIZES[s.big][1])
		s.at.y -= s.v
		s.turn += s.spin
		if s.at.y <= s.ground:
			s.at.y = s.ground
			_bursts(s)
			stones.erase(s)
			continue
		forms[s.form].set_instance_transform(n[s.form], Transform3D(Basis(s.axis, s.turn).scaled(Vector3.ONE * s.size * smoothstep(0.0, 9.0, s.age)), s.at))
		forms[s.form].set_instance_color(n[s.form], s.tone)
		n[s.form] += 1
	for k in 3: forms[k].visible_instance_count = n[k]

func _bursts(s: Dictionary) -> void:     # it goes to pieces on the ground, in a little dust
	for i in [5, 4, 2][s.big]:
		if chips.size() >= CHIPS: break
		var out := Vector3.FORWARD.rotated(Vector3.UP, chance.randf() * TAU)
		chips.append([s.at + out * s.size * 0.4, out * chance.randf_range(0.35, 1.1) + Vector3.UP * chance.randf_range(0.9, 2.1), s.size * chance.randf_range(0.20, 0.42), Vector3(out.z, 0.2, -out.x).normalized(), chance.randf() * TAU, chance.randf_range(0.1, 0.3),
			0.0, chance.randf_range(26, 46), s.ground - s.size * 0.5, s.tone])
	for i in [4, 3, 1][s.big]:
		if puffs.size() >= PUFFS: break
		var out := Vector3.FORWARD.rotated(Vector3.UP, chance.randf() * TAU)
		puffs.append([s.at + out * s.size * 0.5 - Vector3.UP * s.size * 0.2, out * chance.randf_range(0.25, 0.7) + Vector3.UP * chance.randf_range(0.05, 0.22), s.size * chance.randf_range(0.7, 1.1), 0.0, chance.randf_range(22, 38)])

func _scatter() -> void:
	var left: Array = []
	for c in chips:
		c[6] += 1.0
		if c[6] >= c[7]: continue
		c[1].y -= 0.17
		c[0] += c[1]
		c[4] += c[5]
		if c[0].y < c[8] + c[2] * 0.6 and c[1].y < 0.0:
			c[0].y = c[8] + c[2] * 0.6
			c[1] = Vector3(c[1].x * 0.5, -c[1].y * 0.3, c[1].z * 0.5)
			c[5] *= 0.4
		crumbs.set_instance_transform(left.size(), Transform3D(Basis(c[3], c[4]).scaled(Vector3.ONE * c[2] * (1.0 - smoothstep(0.7, 1.0, c[6] / c[7]))), c[0]))
		crumbs.set_instance_color(left.size(), c[9])
		left.append(c)
	chips = left
	crumbs.visible_instance_count = chips.size()
	left = []
	for p in puffs:
		p[3] += 1.0
		if p[3] >= p[4]: continue
		p[1] *= 0.93
		p[0] += p[1]
		var k: float = p[3] / p[4]
		dust.set_instance_transform(left.size(), Transform3D(Basis.from_scale(Vector3.ONE * p[2] * lerpf(0.7, 2.0, sqrt(k))), p[0]))
		dust.set_instance_color(left.size(), Color(0.80, 0.68, 0.50, 0.55 * (1.0 - smoothstep(0.2, 1.0, k))))
		left.append(p)
	puffs = left
	dust.visible_instance_count = puffs.size()
