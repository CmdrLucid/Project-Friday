extends "res://AREA"
# One inside room for compare.py (it writes the scene of the area into the first line): with the exact projection of the original (o) and from four sides (b0 .. b3), there the hollow inside of the floor is pink.
# The background is dark red: what the original leaves black and we do not close shows at once.  LISTE=1 prints every visible piece with its box in units.
var sheet_: SubViewport
var lens: Camera3D
var n_ := 0
var step := 0
var mid := Vector3.ZERO
var span := 0.0
var U := [0.0, 0.0]
var V := [0.0, 0.0]
const SC := 2.0
const VIEWS := ["o", "b0", "b1", "b2", "b3"]
func _ready() -> void:
	super()
	var f := 1e9; var xs := []; var us := []; var vs := []
	for c in data.cells:
		var x: float = c[0] * 16.0; var y: float = c[1] * 16.0; var z: float = c[2] * 16.0
		for q in [[x, y], [x + 16, y], [x, y + 16], [x + 16, y + 16]]:
			us.append(q[0] - q[1] + 1184); vs.append((q[0] + q[1]) / 2 + 192 - z)
	U = [us.min() - 40, us.max() + 40]; V = [vs.min() - 140, vs.max() + 60]
	sheet_ = SubViewport.new()
	sheet_.world_3d = get_viewport().world_3d
	sheet_.msaa_3d = Viewport.MSAA_4X
	sheet_.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(sheet_)
	lens = Camera3D.new()
	lens.projection = Camera3D.PROJECTION_ORTHOGONAL
	lens.near = 0.1; lens.far = 400.0
	sheet_.add_child(lens)
	lens.current = true
	for we in find_children("*", "WorldEnvironment", true, false):
		we.environment.fog_enabled = false; we.environment.volumetric_fog_enabled = false; we.environment.glow_enabled = false
		we.environment.background_mode = Environment.BG_COLOR; we.environment.background_color = Color(0.25, 0.05, 0.05)
		we.environment.ambient_light_energy = maxf(we.environment.ambient_light_energy, 0.8)
		if we.camera_attributes: we.camera_attributes.dof_blur_far_enabled = false; we.camera_attributes.dof_blur_near_enabled = false
	_aim_at(0)
	print("SIZE %d U %s V %s" % [number, U, V])
func _aim_at(k: int) -> void:
	var w: float = U[1] - U[0]; var h: float = V[1] - V[0]
	if k == 0:
		sheet_.size = Vector2i(roundi(w * SC), roundi(h * SC / 0.8660254))
		lens.size = h / (16.0 * sqrt(1.5))
		var uc: float = (U[0] + U[1]) / 2; var vc: float = (V[0] + V[1]) / 2 - 192
		var t := _at(vc + (uc - 1184) / 2, vc - (uc - 1184) / 2, 0) / CELL
		lens.position = t + Vector3(1, 1, 1).normalized() * 120.0
		lens.look_at(t, Vector3.UP)
	else:
		var b: Array = data.box
		var t := _at((b[0] + b[2] / 2.0) * 16, (b[1] + b[3] / 2.0) * 16, 20) / CELL
		var s: float = (b[2] + b[3]) * 0.75 + 4
		sheet_.size = Vector2i(1400, 1000)
		lens.size = s * 0.8
		var a := deg_to_rad(45.0 + 90.0 * (k - 1))
		lens.position = t + Vector3(sin(a) * cos(0.55), sin(0.55), cos(a) * cos(0.55)) * 120.0
		lens.look_at(t, Vector3.UP)
func _update_camera() -> void:
	super()
	if lens != null: cam.global_transform = lens.global_transform
func _paint_back() -> void:      # the inside of the floor, seen from behind: pink
	var sh := Shader.new()
	sh.code = "shader_type spatial; render_mode cull_front, unshaded, fog_disabled; void fragment(){ ALBEDO = vec3(1.0, 0.0, 0.8); }"
	var pink := ShaderMaterial.new(); pink.shader = sh
	for g in find_children("*", "MeshInstance3D", true, false):
		var k: Node = g; var is_floor := false
		while k != null and k != self:
			if String(k.name).contains("_Floor"): is_floor = true
			k = k.get_parent()
		if not is_floor or g.mesh == null: continue
		for i in g.mesh.get_surface_count():
			var a = g.get_active_material(i)
			if a == null or a is BaseMaterial3D and a.transparency != 0 or a is ShaderMaterial and a.shader.code.contains("discard; }\n}"): continue
			if a is BaseMaterial3D and a.cull_mode == BaseMaterial3D.CULL_DISABLED: continue
			var c = a.duplicate(); c.next_pass = pink
			g.set_surface_override_material(i, c)
func _physics_process(_dt: float) -> void: pass
func _process(dt: float) -> void:
	n_ += 1
	super(dt)
	cam.global_transform = lens.global_transform
	_show_walls(1.0)
	if hero: hero.visible = false
	for d in foes: if d.has("node") and is_instance_valid(d.node): d.node.visible = false
	if n_ < 120 or n_ % 24 != 0: return
	print("VIEW %d %s" % [step, walls.keys().map(func(k): return "%s %.1f %d %s" % [k, walls[k].seen, walls[k].parts.size(), walls[k].parts.map(func(m): return m.visible)])])
	if step == 0 and OS.get_environment("LISTE") != "":
		for g in find_children("*", "MeshInstance3D", true, false):
			if not g.is_visible_in_tree() or g.mesh == null: continue
			var b: AABB = g.global_transform * g.get_aabb()
			var o := _at(0, 0, 0) / CELL
			var lo := (b.position - o) * 16.0; var hi := (b.end - o) * 16.0
			print("TEIL %s/%s x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f %s" % [g.get_parent().name, g.name, lo.x, hi.x, lo.z, hi.z, lo.y, hi.y, g.get_active_material(0).resource_name if g.mesh.get_surface_count() > 0 and g.get_active_material(0) else "-"])
	sheet_.get_texture().get_image().save_png(OS.get_environment("OUTDIR").path_join("%d_%s.png" % [number, VIEWS[step]]))
	step += 1
	if step >= VIEWS.size(): get_tree().quit(); return
	if step == 1 and OS.get_environment("PLAIN") == "": _paint_back()
	_aim_at(step)
