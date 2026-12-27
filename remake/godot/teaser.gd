extends "res://massan.gd"
# The teaser of the remake (user 2026-12-27: 'nahaufnahme nigel oben am leuchtturm, meer im hintergrund, zoom out und dann drohnenflug bis nach mercator'): a film of its own, nothing of the game comes here.
# The whole island as lookout.gd shows it, with shadows; the lens goes along KEYS (places on the common map: x east, y south, z up, 16 units = 1 m).
#   LANDSTALKER_GODOT_FRAMES=folder   writes every picture (f00000.jpg ..), start with --fixed-fps 60 so that all clocks go by pictures
#   LANDSTALKER_GODOT_SHOT=folder with LANDSTALKER_GODOT_SEQ=0,2.5,..   only the pictures of these seconds;  LANDSTALKER_GODOT_CLOSE=x,y,z,tx,ty,tz,fov[;..]   only the views from these places
# remake/tools/teaser.py starts it unseen and cuts the film.
const Landscape := preload("res://landscape.gd")
const TOWER := Vector3(-4616, 9976, -128)      # foot of the lighthouse of Ryuma (610)
const DECK := 118.9                            # floor of its lantern
const K := 39.0 / 141.0                        # the real lantern room (627) is so much larger than the head of the tower in the town: it stands on the trunk in the size of the town, and he in it (user 2026-12-27: 'nigel muss wirklich im raum stehen, sonst ist er viel zu gross')
static func in_room(x: float, y: float, z: float) -> Vector3: return TOWER + Vector3(0, 0, DECK) + Vector3(x, y, z) * K      # units of the room from the middle of its floor -> map
var hero_at := Vector3(-55, 0, 0)              # units of the room
const HERO_YAW := -120.0                       # he looks over the land to Mercator
const LENGTH := 94.0
func by_him(x: float, y: float, z: float) -> Vector3: return in_room(hero_at.x + x, hero_at.y + y, hero_at.z + z)
var KEYS := [      # second, place of the lens, place it looks at, angle of view.  Between them the way and the TURN of the lens are smooth, so it may swing round
	[0.0, by_him(-38.5, -29, 24), by_him(0.5, 1, 23), 22.0],
	[4.5, by_him(-50, -37, 28), by_him(2, 2, 19), 28.0],
	[8.0, Vector3(-4705, 9912, 32), Vector3(-4616, 9976, -2), 42.0],
	# round Ryuma, out over the sea, then in over its roofs
	[11.0, Vector3(-4880, 9880, 120), Vector3(-4590, 9930, -60), 50.0],
	[14.5, Vector3(-5000, 10220, 110), Vector3(-4480, 9780, -90), 54.0],
	[18.0, Vector3(-4560, 10480, 40), Vector3(-4380, 9700, -90), 56.0],
	[21.5, Vector3(-3950, 10280, 60), Vector3(-4330, 9650, -90), 56.0],
	[25.0, Vector3(-4050, 9800, 120), Vector3(-4700, 9150, 0), 56.0],
	[28.0, Vector3(-4600, 9150, 280), Vector3(-5400, 8100, 200), 56.0],
	[31.0, Vector3(-5400, 8450, 520), Vector3(-6600, 6700, 120), 56.0],
	[34.0, Vector3(-6450, 7450, 420), Vector3(-7700, 5900, -20), 58.0],
	[37.0, Vector3(-7350, 6550, 0), Vector3(-8400, 5000, 0), 62.0],
	# Mercator
	[40.0, Vector3(-8100, 5600, 210), Vector3(-8480, 4300, 0), 57.0],
	[43.5, Vector3(-8750, 5000, 420), Vector3(-9050, 3900, 40), 54.0],
	[46.5, Vector3(-9900, 5150, 480), Vector3(-11600, 5900, 250), 56.0],
	# Verla
	[49.5, Vector3(-11400, 5800, 520), Vector3(-13000, 6350, 60), 56.0],
	[52.5, Vector3(-12500, 6050, 330), Vector3(-13250, 6500, -20), 56.0],
	[55.5, Vector3(-13500, 6600, 440), Vector3(-15200, 6100, 420), 56.0],
	# the sea in the west
	[58.5, Vector3(-14900, 6150, 780), Vector3(-16500, 5300, 150), 58.0],
	[61.5, Vector3(-16650, 5800, 130), Vector3(-18000, 4300, 60), 60.0],
	[64.5, Vector3(-17800, 4750, 10), Vector3(-18800, 3100, 80), 62.0],
	[67.5, Vector3(-18480, 3250, 170), Vector3(-18400, 1400, 420), 60.0],
	# Destel
	[70.5, Vector3(-18200, 1950, 640), Vector3(-18350, 500, 500), 56.0],
	[74.0, Vector3(-18250, 1050, 740), Vector3(-18420, 300, 470), 56.0],
	[77.0, Vector3(-18550, 50, 900), Vector3(-18700, -1200, 640), 56.0],
	# the lake shrine
	[80.0, Vector3(-18550, -900, 900), Vector3(-17300, -2000, 600), 58.0],
	[83.0, Vector3(-17800, -1420, 880), Vector3(-16700, -2150, 620), 57.0],
	[87.0, Vector3(-17060, -1540, 860), Vector3(-16590, -2200, 700), 54.0],
	[LENGTH, Vector3(-16960, -1540, 890), Vector3(-16600, -2200, 730), 47.0],
]
const number := 610
var ORIGIN_ := Vector2.ZERO
var scape = null
var place: Node3D
var stage_cam: Camera3D
var sun: DirectionalLight3D
var man: Node3D
var n_ := 0
var folder := ""
var views := []                                # [second or -1, view]
var at_view := 0
var wait := 0

class Ground extends Node3D:                   # what landscape.gd asks of its place
	const number := 610
	var ORIGIN := Vector2.ZERO
	var FLOOR := 0.0
	var world: Node3D
	var assets_base := ""
	var film: Node
	func _at(x: float, y: float, z: float) -> Vector3: return Vector3(x, z, y)
	func _model(b: String, e: Dictionary) -> Node3D: return film._model(b, e)
	func _load_glb(p: String) -> Node3D: return film._load_glb(p)

func _ready() -> void:
	detail_mode = "near"
	var base: String = preload("res://where.gd").assets()
	_build_environment()
	_build_sky()
	idle_wait = 1 << 30
	idle_left = idle_wait
	for w in find_children("*", "WorldEnvironment", false, false):
		w.camera_attributes = null
		w.environment.fog_enabled = true
		w.environment.fog_light_color = Color(0.66, 0.79, 0.95)
		w.environment.fog_light_energy = 0.95
		w.environment.fog_density = 0.0005
		w.environment.fog_aerial_perspective = 0.35
		w.environment.fog_sky_affect = 0.0
	sun = find_children("*", "DirectionalLight3D", false, false)[0]
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	get_viewport().msaa_3d = Viewport.MSAA_4X
	get_viewport().scaling_3d_scale = float(OS.get_environment("LANDSTALKER_GODOT_DETAIL")) if OS.get_environment("LANDSTALKER_GODOT_DETAIL") != "" else 1.5      # reckoned larger and made smaller: nothing glitters far away
	get_viewport().anisotropic_filtering_level = Viewport.ANISOTROPY_16X
	stage_cam = Camera3D.new()
	stage_cam.near = 0.04
	stage_cam.far = 1800.0
	add_child(stage_cam)
	stage_cam.current = true
	place = Ground.new()
	place.film = self
	place.assets_base = base
	place.world = Node3D.new()
	place.world.scale = Vector3.ONE / 16.0
	add_child(place)
	place.add_child(place.world)
	scape = Landscape.of(number, base)
	scape.info.carpets = [[3.9, 0.0, 165.0, 5.8, 3], [7.2, 150.0, 350.0, 6.4, 2], [14.5, 320.0, 1300.0, 7.2, 1], [12.0, 0.0, 360.0, 7.2, 0]]
	scape.build(place)
	if scape.flies: scape.flies.visible = false
	for f in scape.flocks: f[0].visibility_range_end = 0.0
	_water()
	_things_of_all(base)
	scape._settle()
	man = _model(base, {"file": NIGEL})
	place.world.add_child(man)
	man.scale = Vector3.ONE * K
	if OS.get_environment("LANDSTALKER_GODOT_STAND") != "":      # test aid: x,y,z[,turn] in the room (pictures for the thumbnail)
		var h := OS.get_environment("LANDSTALKER_GODOT_STAND").split_floats(",")
		hero_at = Vector3(h[0], h[1], h[2])
		if h.size() > 3: man.rotation_degrees.y = h[3]
	man.position = _spot(in_room(hero_at.x, hero_at.y, hero_at.z))
	var head := _model(base, {"file": "sun_lantern/Lantern_Room.glb"})
	place.world.add_child(head)
	_calm(head)
	head.scale = Vector3.ONE * K
	head.position = _spot(in_room(0, 0, 0))
	man.rotation_degrees.y = HERO_YAW
	for m in man.find_children("FridayTail*", "MeshInstance3D", true, false): m.visible = false
	var ap := _find_player(man)
	if ap:
		ap.get_animation("Idle").loop_mode = Animation.LOOP_LINEAR
		ap.play("Idle")
	folder = OS.get_environment("LANDSTALKER_GODOT_FRAMES")
	if OS.get_environment("LANDSTALKER_GODOT_SHOT") != "":
		folder = OS.get_environment("LANDSTALKER_GODOT_SHOT")
		for s in OS.get_environment("LANDSTALKER_GODOT_CLOSE").split(";", false):
			var v := s.split_floats(",")
			views.append([-1.0, [Vector3(v[0], v[1], v[2]), Vector3(v[3], v[4], v[5]), v[6]]])
		for s in OS.get_environment("LANDSTALKER_GODOT_SEQ").split(",", false): views.append([float(s), view_at(float(s))])
	if not views.is_empty():
		var tight := []
		for i in int(LENGTH * 4.0):
			var p: Vector3 = view_at(i / 4.0)[0]
			var free: float = p.z - maxf(scape.height(p.x - scape.off.x, p.y - scape.off.y) + scape.off.z, scape.sea_level(p.x, p.y))
			if free < 170.0: tight.append("%.1f:%.0f" % [i / 4.0, free])
		print("teaser: units over the ground where it is low ", tight)
	if folder != "": DirAccess.make_dir_recursive_absolute(folder)
	RenderingServer.frame_post_draw.connect(_keep_picture)
	print("teaser: ready after %d ms" % Time.get_ticks_msec())

func _spot(m: Vector3) -> Vector3: return Vector3(m.x - scape.off.x, m.z - scape.off.z, m.y - scape.off.y)      # map -> units of the world

var rows := []                                 # KEYS as [second, place, (turn, tilt) in radians, angle of view]
func _rows() -> void:
	var last := 0.0
	for k in KEYS:
		var d: Vector3 = k[2] - k[1]
		var turn := atan2(d.y, d.x)
		if not rows.is_empty(): turn = last + wrapf(turn - last, -PI, PI)
		last = turn
		rows.append([k[0], k[1], Vector2(turn, atan2(d.z, Vector2(d.x, d.y).length())), k[3]])
func view_at(t: float) -> Array:                # smooth through all keys (cubic, slopes from the neighbours); [place, place it looks at, angle]
	if rows.is_empty(): _rows()
	var i := 0
	while i < rows.size() - 2 and t >= rows[i + 1][0]: i += 1
	var a: Array = rows[i]
	var b: Array = rows[i + 1]
	var d: float = b[0] - a[0]
	var k := clampf((t - a[0]) / d, 0.0, 1.0)
	var out := []
	for q in [1, 2, 3]:
		var s0 = _slope(i, q) * d
		var s1 = _slope(i + 1, q) * d
		out.append(a[q] * (2 * k * k * k - 3 * k * k + 1) + s0 * (k * k * k - 2 * k * k + k) + b[q] * (-2 * k * k * k + 3 * k * k) + s1 * (k * k * k - k * k))
	var w: Vector2 = out[1]
	out[1] = out[0] + Vector3(cos(w.x) * cos(w.y), sin(w.x) * cos(w.y), sin(w.y)) * (45.0 if t < 5.0 else 400.0)
	return out
func _slope(i: int, q: int):
	if i == 0 or i == rows.size() - 1: return rows[i][q] * 0.0
	var l: float = rows[i][0] - rows[i - 1][0]
	var r: float = rows[i + 1][0] - rows[i][0]
	var before = (rows[i][q] - rows[i - 1][q]) / l
	var after = (rows[i + 1][q] - rows[i][q]) / r
	var s = (before * r + after * l) / (l + r)
	var most: float = 2.5 * minf(absf(before), absf(after)) if q == 3 else 2.5 * minf(before.length(), after.length())      # else the lens swings back before a fast stretch
	var size: float = absf(s) if q == 3 else s.length()
	return s * (most / size) if size > most else s

func _look_from(v: Array) -> void:
	var p := _spot(v[0]) / 16.0
	stage_cam.position = p
	stage_cam.look_at(_spot(v[1]) / 16.0, Vector3.UP)
	stage_cam.fov = v[2]
	var high: float = maxf(0.0, v[0].z - scape.height(v[0].x - scape.off.x, v[0].y - scape.off.y) - scape.off.z) / 16.0
	var from_him: float = v[0].distance_to(in_room(0, 0, 20)) / 16.0      # fine shadows as long as the lens is near
	sun.directional_shadow_max_distance = clampf(from_him * 7.0 - 14.0, 9.0, clampf(high * 5.0 + 20.0, 60.0, 330.0))
	var eye := p * 16.0
	var ahead := -stage_cam.global_basis.z
	var mid := eye + Vector3(ahead.x, 0, ahead.z) * minf(high * 16.0, 900.0)
	scape.follow(Vector3(mid.x, mid.z, mid.y), Vector3(eye.x, eye.z, eye.y))

func _process(_dt: float) -> void:
	if not views.is_empty():
		if at_view < views.size(): _look_from(views[at_view][1])
		return
	var t := n_ / 60.0
	if t > LENGTH:
		get_tree().quit()
		return
	_look_from(view_at(t))

func _physics_process(_dt: float) -> void: pass
func _unhandled_input(_ev: InputEvent) -> void: pass

func _keep_picture() -> void:
	if not views.is_empty():
		wait += 1
		if wait < 45: return                    # the sky and the tiles need some pictures
		wait = 0
		if at_view < views.size(): get_viewport().get_texture().get_image().save_png(folder.path_join("s%02d.png" % at_view))
		at_view += 1
		if at_view >= views.size(): get_tree().quit()
		return
	if wait < 60:                               # the first pictures are thrown away
		wait += 1
		return
	if folder != "": get_viewport().get_texture().get_image().save_jpg(folder.path_join("f%05d.jpg" % n_), 0.96)
	if n_ % 120 == 0: print("teaser: second %.0f of %.0f" % [n_ / 60.0, LENGTH])
	n_ += 1

func _water() -> void:                         # one water plane to the horizon, colours as route.gd _sea_to_horizon
	var p := PlaneMesh.new()
	p.size = Vector2(scape.info.w, scape.info.h) * scape.info.res + Vector2(26000, 26000)
	p.subdivide_width = 90
	p.subdivide_depth = 90
	var n := MeshInstance3D.new()
	n.mesh = p
	if Flow.sea == null:
		Flow.sea = Shader.new()
		Flow.sea.code = Flow.SEA
	var m := ShaderMaterial.new()
	m.shader = Flow.sea
	for c in [["deep_c", Color(0.03, 0.15, 0.48)], ["mid_c", Color(0.07, 0.29, 0.70)], ["swell_c", Color(0.10, 0.36, 0.76)], ["glint_c", Color(0.45, 0.76, 1.0)], ["calm", 0.6], ["level", scape.common.level], ["level_box", scape.level_box], ["level_base", float(scape.info.sea)]]: m.set_shader_parameter(c[0], c[1])
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	scape.root.add_child(n)
	scape.mats.append(m)
	n.position = _spot(Vector3(scape.info.x + scape.info.w * scape.info.res / 2.0, scape.info.y + scape.info.h * scape.info.res / 2.0, float(scape.info.sea)))

func _things_of_all(base: String) -> void:     # houses and things of all rooms of the island, as lookout.gd _things
	var skip := ["Rock_Shelf.glb", "Pine.glb", "Shrub.glb", "Church_Path.glb", "Sea_128.glb"]
	var same := {}
	for k in scape.info.rooms:
		var f := base.path_join("rooms/out%d.json" % int(k))
		if not FileAccess.file_exists(f): continue
		var to: Vector3 = scape.shift(int(k))
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(f))
		var list: Array = d.items.duplicate()
		_own_water(d, to)
		for b in d.get("baked", []): list.append([b[0], b[1], b[2], b[3], b[4], 1.0])
		for i in list:
			if skip.any(func(e): return str(i[0]).ends_with(e)): continue
			if str(i[0]).ends_with("/Lighthouse.glb"): i = ["big_things/Lighthouse_Trunk.glb"] + i.slice(1)
			if not same.has(i[0]): same[i[0]] = []
			same[i[0]].append(Transform3D(Basis(Vector3.UP, deg_to_rad(float(i[4]))).scaled(Vector3.ONE * float(i[5])), Vector3(i[1] + to.x, i[3] + to.z, i[2] + to.y)))
	var n := 0
	for file in same:
		var one := _model(base, {"file": file})
		if one == null: continue
		place.world.add_child(one)
		_calm(one)
		for m: MeshInstance3D in one.find_children("*", "MeshInstance3D", true, false):
			var mesh: Mesh = m.mesh
			var paint: Material = m.material_override
			if range(mesh.get_surface_count()).any(func(q): return m.get_surface_override_material(q) != null):
				if mesh.get_surface_count() == 1: paint = m.get_active_material(0)
				else:
					mesh = mesh.duplicate()
					for q in mesh.get_surface_count(): mesh.surface_set_material(q, m.get_active_material(q))
			scape._group([mesh, place.world.global_transform.affine_inverse() * m.global_transform, paint, 0.0, 0.0, GeometryInstance3D.SHADOW_CASTING_SETTING_ON], same[file])
		n += same[file].size()
		place.world.remove_child(one)
		one.queue_free()
	print("teaser: %d things of %d kinds" % [n, same.size()])

var calm_ := {}                                # picture -> the same with smaller and smaller copies: the models come without, brick walls far away swam in patterns
func _small_ones(t: Texture2D, relief: bool) -> Texture2D:
	if t == null or calm_.has(t): return calm_.get(t)
	var i := t.get_image()
	if i != null and not i.has_mipmaps():
		if i.is_compressed(): i.decompress()
		i.generate_mipmaps(relief)
		calm_[t] = ImageTexture.create_from_image(i)
	else: calm_[t] = t
	return calm_[t]
func _calm(one: Node3D) -> void:
	for m: MeshInstance3D in one.find_children("*", "MeshInstance3D", true, false):
		for q in m.mesh.get_surface_count():
			var p := m.get_active_material(q)
			if p is BaseMaterial3D:
				p.albedo_texture = _small_ones(p.albedo_texture, false)
				p.normal_texture = _small_ones(p.normal_texture, true)
				p.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC

# ---- water above the sea of the land: brooks of Destel, falls, the lake of the shrine (user 2026-12-27: 'der seeschrein schwebt', the river was missing).  The same as in the game: areas/out_destel.gd _fill_part, _sheet, _stream, _falls_down
func _own_water(d: Dictionary, by: Vector3) -> void:
	var into: Node3D = place.world
	for q in d.get("streams", []): _stream(into, by, q)
	for q in d.get("falls", []): _falls_down(into, by, q)
	for q in d.get("pools", []):
		var a := Vector3(q[0], q[1], q[4]) + by
		var b := Vector3(q[2], q[3], q[4]) + by
		var u := Vector2(0.62, 0.42)
		_sheet(into, [[place._at(b.x, a.y, a.z), place._at(a.x, a.y, a.z)], [place._at(b.x, b.y, a.z), place._at(a.x, b.y, a.z)]], [[u, u], [u, u]], "flow_sea", Vector3.UP)
func _sheet(into: Node3D, rows: Array, uvs: Array, name_: String, up: Vector3) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in rows.size() - 1:
		for j in rows[i].size() - 1:
			for q in [[i, j], [i + 1, j], [i, j + 1], [i, j + 1], [i + 1, j], [i + 1, j + 1]]:
				st.set_normal(up)
				st.set_uv(uvs[q[0]][q[1]])
				st.add_vertex(rows[q[0]][q[1]])
	var mat := StandardMaterial3D.new()
	mat.resource_name = name_
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	st.set_material(mat)
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	var n := Node3D.new()
	n.add_child(m)
	into.add_child(n)
	n.position = Vector3.ZERO
	Flow.fit(n)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if name_ == "flow_brook":                 # its bed lies close below: the shader reckons depth from what is behind it, a shallow brook would be nothing but foam
		if brook_code == null:
			brook_code = Shader.new()
			brook_code.code = Flow.SEA.replace("float deep = max(0.0, at.y - behind.y);", "float deep = 12.0;")
		var w := ShaderMaterial.new()
		w.shader = brook_code
		for q in [["deep_c", Color(0.04, 0.22, 0.50)], ["mid_c", Color(0.10, 0.40, 0.72)], ["swell_c", Color(0.16, 0.48, 0.76)], ["glint_c", Color(0.55, 0.86, 1.0)], ["calm", 0.12], ["current", 22.0]]: w.set_shader_parameter(q[0], q[1])
		m.set_surface_override_material(0, w)

static var brook_code: Shader
func _stream(into: Node3D, by: Vector3, s: Dictionary) -> void:
	var line := []                            # points every 12 units, bends rounded
	for i in s.line.size() - 1:
		var a := Vector3(s.line[i][0], s.line[i][1], s.line[i][2])
		var b := Vector3(s.line[i + 1][0], s.line[i + 1][1], s.line[i + 1][2])
		var n := maxi(1, int(a.distance_to(b) / 12.0))
		for k in n: line.append(a.lerp(b, float(k) / n))
		if i == s.line.size() - 2: line.append(b)
	var rows := []
	var uvs := []
	for i in line.size():
		var t: Vector3 = line[mini(i + 1, line.size() - 1)] - line[maxi(i - 1, 0)]
		var way := Vector2(t.x, t.y).normalized()
		var side := Vector2(-way.y, way.x)
		var w: float = float(s.wide) * (1.0 + 0.05 * sin(i * 1.9))
		var p: Vector3 = line[i] + by
		rows.append([-1.0, -0.33, 0.33, 1.0].map(func(u): return place._at(p.x + side.x * w * u, p.y + side.y * w * u, p.z)))
		var run := Vector2(0.5 + way.x * 0.5, 0.5 + way.y * 0.5)      # flow.gd: the way the water runs
		uvs.append([run, run, run, run])
	_sheet(into, rows, uvs, "flow_brook", Vector3.UP)

func _falls_down(into: Node3D, by: Vector3, s: Dictionary) -> void:
	var at := Vector3(s.at[0], s.at[1], s.at[2]) + by
	var out := Vector2(s.dir[0], s.dir[1])
	var side := Vector2(-out.y, out.x)
	var w: float = float(s.wide)
	var tall: float = at.z - (float(s.to) + by.z)
	var hot: bool = str(s.get("look", "")) == "lava"
	for layer in [[0.0, 1.0, "flow_lava" if hot else "flow_water"]] if hot else [[0.0, 1.0, "flow_water"], [4.0, 0.9, "flow_veil"]]:
		var rows := []
		var uvs := []
		var n := maxi(4, int(tall / 10.0))
		for i in n + 1:
			var u := float(i) / n
			var ahead: float = layer[0] + 2.0 + 9.0 * (1.0 - exp(-u * tall / 26.0))      # it leaves the edge in a bow
			var row := []
			var uv := []
			for j in 7:
				var v := j / 3.0 - 1.0
				var x: float = at.x + side.x * w * v * layer[1] + out.x * (ahead + 2.0 * (1.0 - v * v))
				var y: float = at.y + side.y * w * v * layer[1] + out.y * (ahead + 2.0 * (1.0 - v * v))
				row.append(place._at(x, y, at.z - tall * u + (1.0 if i == 0 else 0.0)))
				uv.append(Vector2((v + 1.0) * w / 32.0, -tall * u / 64.0))
			rows.append(row)
			uvs.append(uv)
		_sheet(into, rows, uvs, layer[2], Vector3(out.x, 0.0, out.y))

