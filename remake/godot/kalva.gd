extends Node3D
# The mainland round Kalva, the harbour town of the opening (142; user 2026-12-25: 'Landschaft auch fuer das Intro im Hafen .. auf dem Festland').  Files: tools/landscape_kalva.py -> landscape_kalva/.
# The ground, the grass and the clouds' shadows are landscape.gd's; this node stands in for the `place` it wants (its zero is the zero of the film's stage, so ORIGIN and FLOOR are nothing).
# Ours here: round broad-leaved trees, poplars and bushes in three finenesses (made of folded leaves on lumps, painted by their height), the far hills and mountains as one coarse mesh, the farms, the sea without end.
const Landscape := preload("res://landscape.gd")
const CELL := 16.0
const ORIGIN := Vector2.ZERO
const FLOOR := 0.0
const number := 142
const GROUP := 448.0                   # plants are drawn in squares of this size
const STEPS := [[0.0, 46.0], [46.0, 110.0], [110.0, 0.0]]      # metres from the lens: fine, simple, a few faces
# balls of leaves a crown is made of: x, height, y, radius
const LUMPS := {"leaf": [[0, 35, 0, 15.5], [12, 28, 3, 11.5], [-10, 29, 8, 11.5], [-7, 28, -11, 11.5], [6, 30, -11, 11.0], [5, 27, 12, 10.5], [1, 45, -1, 11.0]],
	"poplar": [[0, 18, 0, 7.0], [1, 28, 0.5, 9.0], [-0.6, 40, -0.6, 9.2], [0.5, 52, 0.6, 8.2], [-0.3, 63, 0, 6.6], [0, 73, 0, 4.4]], "bush": [[0, 7, 0, 9.0], [6, 5.5, 3, 6.5], [-5, 5, -4.5, 6.5]]}
var world: Node3D
var assets_base := ""
var film: Node                         # intro.gd: it loads the models
var scape

const LEAVES := """
shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;
AIR
varying vec3 tint;
void vertex() {
	vec2 q = MODEL_MATRIX[3].xz * 16.0;
	float a = fract(sin(dot(floor(q), vec2(12.9898, 78.233))) * 43758.5453);
	float y = VERTEX.y;
	float w = gust(q);
	VERTEX += vec3(0.8, 0.0, 0.35) * (w * 2.0 - 0.5 + 0.30 * sin(TIME * 1.7 + q.x * 0.05 + q.y * 0.03)) * pow(max(0.0, y) / 60.0, 1.5) * 1.8;
	VERTEX += NORMAL * sin(TIME * 2.6 + VERTEX.x * 0.9 + VERTEX.z * 0.7 + a * 6.0) * 0.16 * COLOR.a;      // the leaves tremble a little
	tint = pow(COLOR.rgb, vec3(2.2)) * mix(vec3(0.86, 0.98, 0.90), vec3(1.22, 1.06, 0.74), a) * cloud(q);
}
void fragment() {
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize((INV_VIEW_MATRIX * vec4(FRONT_FACING ? NORMAL : -NORMAL, 0.0)).xyz), 0.0)).xyz);
	ALBEDO = tint;
	ROUGHNESS = 0.9;
	BACKLIGHT = tint * 0.25;
}
"""

func _at(x: float, y: float, z: float) -> Vector3: return Vector3(x, z, y)
func _model(base: String, entry: Dictionary) -> Node3D: return film._model(base, entry)
func _load_glb(path: String) -> Node3D: return film._load_glb(path)

static func there(base: String) -> bool:
	return FileAccess.file_exists(base.path_join("landscape_kalva/kalva.json")) and OS.get_environment("LANDSTALKER_GODOT_LAND") != "0"

# Files and meshes are made ready beside the film from its first picture on: else the clock of the music would run on while the town is built (2026-12-25: 0.8 s)
static var made := {}
static var task := -1
static func prepare(base: String) -> void:
	if there(base) and made.is_empty() and task < 0: task = WorkerThreadPool.add_task(_make.bind(base))
static func _make(base: String) -> void:
	var dir := base.path_join("landscape_kalva")
	var l = Landscape.from_dir(dir, "kalva", number)
	var m := {"land": l, "far": far_land(dir, l.info, true), "far_all": far_land(dir, l.info, false)}
	for k in LUMPS: m[k] = range(STEPS.size()).map(func(n): return _tree(LUMPS[k], k, n))
	for t in ["town_grass.png", "town_dirt.png", "beach_sand.png", "route_rock.png", "route_rock_n.png"]:      # the paints of the ground, where landscape.gd looks for them
		var img := Image.load_from_file(base.path_join("outdoor_ground/" + t))
		if img == null or Landscape.textures.has(t): continue
		img.generate_mipmaps(t.ends_with("_n.png"))
		Landscape.textures[t] = ImageTexture.create_from_image(img)
	Landscape._noise()
	made = m
static func ready_things(base: String) -> Dictionary:
	prepare(base)
	if task >= 0: WorkerThreadPool.wait_for_task_completion(task)
	task = -1
	return made
static func forget() -> void:          # the film is over
	ready_things_only()
	for k in ["far", "far_all"]:
		if made.has(k) and is_instance_valid(made[k]) and made[k].get_parent() == null: made[k].free()
	made = {}
static func ready_things_only() -> void:
	if task >= 0: WorkerThreadPool.wait_for_task_completion(task)
	task = -1

func build(base: String, place: Node) -> void:      # when this node is in the tree
	film = place
	assets_base = base
	world = Node3D.new()
	add_child(world)
	world.scale = Vector3.ONE / CELL
	var m := ready_things(base)
	scape = m.land
	scape.info.flat = true                 # gentle land throws no shadow worth its price
	scape.info.carpets = [[7.0, 0.0, 330.0, 6.6, 2], [14.0, 300.0, 900.0, 7.6, 1], [15.0, 0.0, 600.0, 7.8, 0]]
	scape.build(self)
	if scape.flies: scape.flies.visible = false
	for t in scape.root.get_children(): if t is MeshInstance3D: t.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF      # gentle land throws no shadow worth its price
	for c in scape.carpets:            # flat boxes, so that a house can hide them
		for t in c[0].get_children(): t.custom_aabb = AABB(Vector3(t.custom_aabb.position.x, -30.0, t.custom_aabb.position.z), Vector3(t.custom_aabb.size.x, 190.0, t.custom_aabb.size.z))
	_walls()
	scape.root.add_child(m.far)
	_sea(float(scape.info.sea))
	for k in LUMPS:
		var spots := []
		for i in scape.info.plants[k]: spots.append(Transform3D(Basis(Vector3.UP, deg_to_rad(float(i[3]))).scaled(Vector3(1.0, 0.92 + 0.16 * fmod(float(i[3]) * 0.37, 1.0), 1.0) * float(i[4])), _at(i[0], i[1], i[2])))
		_grow(m[k], spots)
	for q in scape.info.farms: _farm(q)

# What stands behind the houses is not drawn: boxes inside their walls (recipes/dock_buildings.py), [x, y, width, depth, height].  Of the large house only two walls, somebody walks in its staircases
const WALLS := [[114, 98, 172, 6, 125], [114, 98, 6, 170, 125], [168, 194, 116, 74, 45], [306, 386, 44, 44, 92], [306, 386, 156, 60, 45], [98, 530, 44, 44, 85], [290, 530, 44, 44, 85], [-30, 66, 44, 146, 92], [-30, 66, 44, 218, 29]]
func _walls() -> void:
	for w in WALLS:
		var b := BoxOccluder3D.new()
		b.size = Vector3(w[2], w[4], w[3])
		var o := OccluderInstance3D.new()
		o.occluder = b
		o.position = Vector3(w[0] + w[2] / 2.0, 32.0 + w[4] / 2.0, w[1] + w[3] / 2.0)
		world.add_child(o)
	get_viewport().use_occlusion_culling = true
	var mole := MeshInstance3D.new()   # its shadow on the narrow water
	mole.mesh = BoxMesh.new()
	mole.mesh.size = Vector3(94, 62, 508)
	mole.position = Vector3(448, 1.4, -97)
	mole.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	world.add_child(mole)

func leave() -> void:                  # the film goes on elsewhere
	if Landscape.last == scape: Landscape.last = null
	if is_inside_tree(): get_viewport().use_occlusion_culling = false

func look(cam: Camera3D) -> void:      # every picture: the carpets of grass lie where the lens looks, beyond the cobbles
	var e := cam.global_position * CELL
	var way := -cam.global_transform.basis.z
	var flat := Vector2(way.x, way.z).normalized() * 560.0
	var mid := Vector3(e.x + flat.x, e.z + flat.y, 40.0)
	var eye := Vector3(e.x, e.z, e.y)
	scape.follow((mid - eye * 0.42) / 0.58, eye)
	for i in scape.carpets.size():
		scape.carpets[i][0].position.y = 40.0
		scape.carpets[i][0].visible = _green(Vector2(mid.x, mid.y), cam, float(scape.info.carpets[i][1]), float(scape.info.carpets[i][2]))
	if scape.gulls: scape.gulls.global_position = Vector3(560.0, 250.0, -260.0) / CELL

func _green(mid: Vector2, cam: Camera3D, from: float, to: float) -> bool:      # is there lawn to be seen in this ring?  Over the town and the water the chip would reckon ten thousand tufts for nothing
	var n := 0
	for i in 60:
		var q := mid + Vector2.from_angle(i * 2.39996) * lerpf(from, to, sqrt((i + 0.5) / 60.0))
		var h: float = scape.height(q.x, q.y)
		if h > TOWN_TOP and cam.is_position_in_frustum(Vector3(q.x, h, q.y) / CELL): n += 1
	return n > 1
const TOWN_TOP := 32.0

# ---- the land beyond the map: hills, then mountains, turning into the colour of the air --------------------------------
static func far_land(dir: String, info: Dictionary, hole_in_it: bool) -> MeshInstance3D:      # with a hole where the fine land lies; the flight (143) takes all of it
	var f: Array = info.far
	var n := int(f[0])
	var step := float(f[1])
	var from := float(f[2])
	var raw := FileAccess.get_file_as_bytes(dir.path_join("kalva_fern.bin")).to_float32_array()
	var a := Vector2(info.x, info.y)
	var near := Rect2(a, Vector2(info.w, info.h) * float(info.res))
	var st := PackedVector3Array()
	var nm := PackedVector3Array()
	var cl := PackedColorArray()
	for j in n:
		for i in n:
			var k := (j * n + i) * 4
			var p := Vector2(from + i * step, from + j * step)
			var low := 14.0 if hole_in_it and near.has_point(p) else 0.0      # under the fine ground where the two overlap
			st.append(Vector3(p.x, raw[k] - low, p.y))
			nm.append(Vector3(raw[(j * n + maxi(i - 1, 0)) * 4] - raw[(j * n + mini(i + 1, n - 1)) * 4], 2.0 * step, raw[(maxi(j - 1, 0) * n + i) * 4] - raw[(mini(j + 1, n - 1) * n + i) * 4]).normalized())
			cl.append(Color(raw[k + 1], raw[k + 2], raw[k + 3]))
	var ix := PackedInt32Array()
	var hole := near.grow(-step * 1.5)
	for j in n - 1:
		for i in n - 1:
			var k := j * n + i
			if hole_in_it and hole.has_point(Vector2(st[k].x, st[k].z)) and hole.has_point(Vector2(st[k + n + 1].x, st[k + n + 1].z)): continue
			if maxf(maxf(st[k].y, st[k + 1].y), maxf(st[k + n].y, st[k + n + 1].y)) < float(info.sea) - 12.0: continue
			ix.append_array(PackedInt32Array([k, k + 1, k + n, k + 1, k + n + 1, k + n]))
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = st
	arr[Mesh.ARRAY_NORMAL] = nm
	arr[Mesh.ARRAY_COLOR] = cl
	arr[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	mat.roughness = 1.0
	mat.metallic_specular = 0.0
	var inst := MeshInstance3D.new()
	inst.mesh = m
	inst.material_override = mat
	inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return inst

func _sea(z: float) -> void:           # one plane to the horizon, the water of the harbour (flow.gd) in the colours it had
	var from := _model(assets_base, {"file": "harbour_ground/Sea_128.glb"})
	if from == null: return
	for m: MeshInstance3D in from.find_children("*", "MeshInstance3D", true, false):
		var p := PlaneMesh.new()
		p.size = Vector2.ONE * 12000.0
		p.subdivide_width = 24
		p.subdivide_depth = 24
		var n := MeshInstance3D.new()
		n.mesh = p
		n.material_override = m.get_active_material(0)
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.position.y = z
		n.scale = Vector3.ONE * 2.5          # the waves of the film were large (pieces eight times as big); this fits the beaches too
		world.add_child(n)
		break
	from.queue_free()

func _farm(q: Array) -> void:          # [x, y, height, turn]: a house and a shed under its trees
	for h in [["massan_homes/Massan_B.glb", 0.0, 0.0, 0.0, 1.0], ["massan_homes/Massan_D.glb", 86.0, 34.0, 80.0, 0.8]]:
		var n := _load_glb(assets_base.path_join("game/far").path_join(h[0]))
		if n == null: continue
		world.add_child(n)
		var at := Vector2(h[1], h[2]).rotated(deg_to_rad(float(q[3])))
		n.position = _at(q[0] + at.x, q[1] + at.y, scape.height(q[0] + at.x, q[1] + at.y) - 1.0)
		n.rotation_degrees.y = h[3] - float(q[3])
		n.scale = Vector3.ONE * h[4]
		for m in n.find_children("*", "GeometryInstance3D", true, false): m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

# ---- broad leaves --------------------------------------------------------------------------------------------------------
static func _ball(st: SurfaceTool, at: Vector3, r: float, rings: int, sides: int, paint: Callable, tremble := 0.0) -> void:
	var p := func(i: int, j: int) -> Vector3: return Vector3(sin(PI * i / rings) * cos(TAU * (j + 0.5 * i) / sides), cos(PI * i / rings), sin(PI * i / rings) * sin(TAU * (j + 0.5 * i) / sides))
	for i in rings:
		for j in sides:
			for t in [[[i, j], [i + 1, j], [i, j + 1]], [[i, j + 1], [i + 1, j], [i + 1, j + 1]]]:
				if i == 0 and t[2] == [i, j + 1] and t[0] == [i, j] and i == 0: continue
				if i == rings - 1 and t[1][0] == rings and t[2][0] == rings: continue
				for q in t:
					var d: Vector3 = p.call(q[0], q[1])
					var c: Color = paint.call(at + d * r, d)
					c.a = tremble
					st.set_color(c)
					st.set_normal(d)
					st.add_vertex(at + d * r)

static func _tree(lumps: Array, kind: String, fine: int) -> ArrayMesh:      # fine 0 = all leaves, 1 = fewer and larger ones, 2 = only the lumps
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var top := 0.0
	for l in lumps: top = maxf(top, l[1] + l[3])
	var foot: float = lumps[0][1] - lumps[0][3] if kind != "bush" else 0.0
	var dark: Color = {"leaf": Color(0.13, 0.30, 0.13), "poplar": Color(0.12, 0.30, 0.17), "bush": Color(0.14, 0.33, 0.13)}[kind]
	var light: Color = {"leaf": Color(0.55, 0.74, 0.25), "poplar": Color(0.46, 0.69, 0.30), "bush": Color(0.56, 0.76, 0.28)}[kind]
	var paint := func(v: Vector3, d: Vector3) -> Color:
		return dark.lerp(light, clampf(0.12 + 0.50 * (v.y - foot) / (top - foot) + 0.34 * d.y, 0.0, 1.0))
	if kind != "bush":                   # the trunk
		var sides := 7 if fine == 0 else 4
		var high: float = lumps[0][1]
		for i in sides:
			for q in [[i, 0.0], [i + 1, 0.0], [i, 1.0], [i + 1, 0.0], [i + 1, 1.0], [i, 1.0]]:
				var a: float = TAU * q[0] / sides
				var d := Vector3(cos(a), 0, sin(a))
				st.set_color(Color(0.42, 0.29, 0.18, 0.0) if q[1] > 0.5 else Color(0.52, 0.37, 0.24, 0.0))
				st.set_normal(d)
				st.add_vertex(d * lerpf(3.3 if kind == "leaf" else 2.2, 1.9 if kind == "leaf" else 1.5, q[1]) + Vector3.UP * (high * q[1] - 3.0 * (1.0 - q[1])))
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	for l in lumps:
		var o := Vector3(l[0], l[1], l[2])
		var r: float = l[3]
		if fine == 2:
			_ball(st, o, r * 1.02, 3, 5, paint)
			continue
		_ball(st, o, r * 0.86, 4 if fine == 0 else 3, 7 if fine == 0 else 5, func(v, d): return paint.call(v, d).darkened(0.42))
		var size := (3.3 if fine == 0 else 5.4) * (0.62 + 0.38 * r / 11.0)
		var n := int(r * r * 4.0 * PI / (size * size * (1.75 if fine == 0 else 2.1)))
		for i in n:                        # leaves like shingles from the crown down, each folded along its middle
			var y := 1.0 - 2.0 * (i + 0.5) / n
			if kind == "bush" and o.y + y * r < 0.5: continue
			var a := i * 2.39996 + rng.randf() * 0.4
			var d := Vector3(sqrt(1.0 - y * y) * cos(a), y, sqrt(1.0 - y * y) * sin(a))
			var p := o + d * r * rng.randf_range(0.90, 1.04)
			if lumps.any(func(m): return m != l and p.distance_to(Vector3(m[0], m[1], m[2])) < float(m[3]) * 0.86): continue
			var down := (Vector3.DOWN - d * Vector3.DOWN.dot(d))
			down = (down.normalized() if down.length() > 0.1 else Vector3(cos(a), 0, sin(a))) + d * 0.42
			var side := down.cross(d).normalized().rotated(d, rng.randf_range(-0.5, 0.5))
			down = d.cross(side) * -1.0 if d.cross(side).dot(down) < 0.0 else d.cross(side)
			var root := p - down * size * 0.75
			var tip := p + down * size * 1.05 + d * size * 0.38
			var wing := size * 0.72
			var own := rng.randf_range(-0.07, 0.09)
			var c: Color = paint.call(p, d)
			c = c.lightened(own) if own > 0.0 else c.darkened(-own)
			var soft := (d * 0.8 + Vector3.UP * 0.25).normalized()
			for t in [[root, 0.68, p - side * wing + d * 0.2, 0.92, tip, 1.12], [root, 0.68, tip, 1.12, p + side * wing + d * 0.2, 0.92]]:
				for k in 3:
					var e: Color = c * float(t[2 * k + 1])
					e.a = 1.0
					st.set_color(e)
					st.set_normal(soft)
					st.add_vertex(t[2 * k])
	return st.commit()

func _grow(meshes: Array, spots: Array) -> void:
	var mat := ShaderMaterial.new()
	mat.shader = Shader.new()
	mat.shader.code = LEAVES.replace("AIR\n", Landscape.AIR)
	mat.set_shader_parameter("soft_noise", scape.common.soft_noise)
	var groups := {}
	for s: Transform3D in spots:
		var k := Vector2i(floori(s.origin.x / GROUP), floori(s.origin.z / GROUP))
		if not groups.has(k): groups[k] = []
		groups[k].append(s)
	for n in STEPS.size():
		var mesh: ArrayMesh = meshes[n]
		for k in groups:
			var mid := Vector3.ZERO
			for s in groups[k]: mid += s.origin / groups[k].size()
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = mesh
			mm.instance_count = groups[k].size()
			for i in groups[k].size(): mm.set_instance_transform(i, groups[k][i].translated(-mid))
			var inst := MultiMeshInstance3D.new()
			inst.multimesh = mm
			inst.position = mid
			inst.material_override = mat
			inst.visibility_range_begin = STEPS[n][0]
			inst.visibility_range_end = STEPS[n][1]
			if n > 0: inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			scape.root.add_child(inst)
