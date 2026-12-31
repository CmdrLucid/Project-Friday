extends Node3D
# The island as it is seen from high up inside another scene (2026-12-25; the lantern room of the lighthouse showed an enlarged copy of the old Ryuma): the land of landscape.gd with the houses and things of the rooms round it, in a world
# of its own, painted into a picture that lies behind the room.  Its camera makes the same moves, `size` times smaller (the room is that much larger than the tower that stands in the land).
const Landscape := preload("res://landscape.gd")
const Flow := preload("res://flow.gd")
const SEEN := 6500.0                   # units
const CELL := 16.0
var ORIGIN := Vector2.ZERO             # what landscape.gd asks of its place
var FLOOR := 0.0
var world: Node3D
var hero: Node3D = null
var cam: Camera3D
var assets_base := ""
var host: Node                         # the room
var scape = null
var view: Dictionary
var picture: SubViewport

static func there(base: String, room: int) -> bool: return Landscape.covers(room, base)

func _at(x: float, y: float, z: float) -> Vector3: return Vector3(x, z, y)
func _model(base: String, entry: Dictionary) -> Node3D: return host._model(base, entry)
func _load_glb(path: String) -> Node3D: return host._load_glb(path)

static func open(place: Node, base: String, v: Dictionary) -> Node3D:
	var box := SubViewport.new()
	box.own_world_3d = true
	box.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	box.size = Vector2i(place.get_viewport().get_visible_rect().size)
	place.add_child(box)
	var me: Node3D = load("res://lookout.gd").new()
	box.add_child(me)
	me.picture = box
	me._build(place, base, v)
	var layer := CanvasLayer.new()       # behind everything: the background of the room's own picture
	layer.layer = -20
	place.add_child(layer)
	var sheet := TextureRect.new()
	sheet.texture = box.get_texture()
	sheet.set_anchors_preset(Control.PRESET_FULL_RECT)
	sheet.stretch_mode = TextureRect.STRETCH_SCALE
	layer.add_child(sheet)
	return me

func _build(place: Node, base: String, v: Dictionary) -> void:
	host = place
	assets_base = base
	view = v
	world = Node3D.new()
	world.scale = Vector3.ONE / CELL
	add_child(world)
	cam = Camera3D.new()
	cam.near = 0.3
	cam.far = 900.0
	add_child(cam)
	cam.current = true
	_light()
	var his = Landscape.last              # the land he walks on is kept for his way back, this is one of its own
	Landscape.last = null
	scape = Landscape.of(int(v.out), base)
	scape.info.carpets = [[14.0, 0.0, 700.0, 6.0, 1]]
	scape.build(self)
	if scape.flies: scape.flies.visible = false
	Landscape.last = his
	_sea()
	_things()
	scape._settle()

func _light() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	var sh := Shader.new()
	sh.code = host.SKY_SHADER
	var sm := ShaderMaterial.new()
	sm.shader = sh
	env.sky.sky_material = sm
	env.sky.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.8
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR      # the room's picture does the rest
	env.fog_enabled = true
	env.fog_light_color = Color(0.66, 0.78, 0.92)
	env.fog_density = 0.0016
	env.fog_sky_affect = 0.0
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.9, 0.76)
	sun.light_energy = 1.35
	sun.rotation_degrees = Vector3(-48, -35, 0)
	add_child(sun)

func _sea() -> void:
	var p := PlaneMesh.new()
	p.size = Vector2(scape.info.w, scape.info.h) * scape.info.res + Vector2(13200, 13200)
	p.subdivide_width = 71
	p.subdivide_depth = 71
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
	n.position = Vector3(scape.info.x + scape.info.w * scape.info.res / 2.0 - scape.off.x, float(scape.info.sea) - scape.off.z, scape.info.y + scape.info.h * scape.info.res / 2.0 - scape.off.y)

func _things() -> void:
	var skip := ["Rock_Shelf.glb", "Pine.glb", "Shrub.glb", "Church_Path.glb", "Sea_128.glb"]      # the land brings these itself (route.gd GROUND_OF_ROOM)
	var same := {}
	for k_ in scape.info.rooms:
		var to: Vector3 = scape.shift(int(k_))
		if Vector2(to.x, to.y).length() > SEEN: continue
		var f := assets_base.path_join("rooms/out%d.json" % int(k_))
		if not FileAccess.file_exists(f): continue
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(f))
		var list: Array = d.items.duplicate()
		for b in d.get("baked", []): list.append([b[0], b[1], b[2], b[3], b[4], 1.0])
		for i in list:
			var file: String = i[0]
			if skip.any(func(e): return file.ends_with(e)): continue
			var tall := 1.0
			if int(k_) == int(view.out) and file.get_file().begins_with(view.instead):
				file = view.trunk
				var foot: float = i[3] + to.z      # the trunk grows by `lift`, its top stays under the lantern floor
				tall = (float(view.at[2]) + lift() - foot) / (float(view.at[2]) - foot)
			if not same.has(file): same[file] = []
			same[file].append(Transform3D(Basis(Vector3.UP, deg_to_rad(float(i[4]))).scaled(Vector3(1.0, tall, 1.0) * float(i[5])), _at(i[1] + to.x, i[2] + to.y, i[3] + to.z)))
	var n := 0
	for file in same:
		var one := _model(assets_base, {"file": file})
		if one == null: continue
		world.add_child(one)
		for m: MeshInstance3D in one.find_children("*", "MeshInstance3D", true, false):
			var mesh: Mesh = m.mesh
			var paint: Material = m.material_override
			if range(mesh.get_surface_count()).any(func(q): return m.get_surface_override_material(q) != null):
				if mesh.get_surface_count() == 1: paint = m.get_active_material(0)
				else:
					mesh = mesh.duplicate()
					for q in mesh.get_surface_count(): mesh.surface_set_material(q, m.get_active_material(q))
			scape._group([mesh, world.global_transform.affine_inverse() * m.global_transform, paint, 0.0, 0.0, GeometryInstance3D.SHADOW_CASTING_SETTING_OFF], same[file])
		n += same[file].size()
		world.remove_child(one)
		one.queue_free()
	print("lookout: the island round room %d, %d things of %d kinds" % [int(view.out), n, same.size()])

# user 2026-12-31: from the top of Ryuma's lighthouse he saw huge houses beside him instead of the town below: in the land the tower is
# hardly higher than the houses (foot 32, lantern 151, the house on the hill stands at 112); "lift" in the room's view raises the eye that much
func lift() -> float: return float(view.get("lift", 0.0))

func follow(from: Camera3D) -> void:     # every picture
	var c: Vector3 = host.world.to_local(from.global_position)      # units of the room
	var mid: Vector3 = host._at(view.middle[0], view.middle[1], 0.0)
	var p: Vector3 = Vector3(view.at[0], view.at[2] + lift(), view.at[1]) + (c - mid) / float(view.size)
	cam.global_transform = Transform3D(from.global_transform.basis, p / CELL)
	cam.fov = from.fov
	cam.projection = from.projection
	if from.projection == Camera3D.PROJECTION_ORTHOGONAL: cam.size = from.size / float(view.size)
	var s := Vector2i(host.get_viewport().get_visible_rect().size)
	if picture.size != s: picture.size = s
	scape.follow(Vector3(p.x, p.z, p.y), Vector3(p.x, p.z, p.y))
