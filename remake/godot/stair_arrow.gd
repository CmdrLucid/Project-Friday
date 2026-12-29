extends Node3D
# The arrow of the original over a stair (user 2026-12-29: 'mit den Pfeilen uebernehmen', 'eher schwebend nach unten zeigen lassen wie im Original', 'ueberall wo es Treppen gibt'): it hovers there, points down or up and always turns
# its face to the lens.  Used by dungeon.gd (from the exits), room.gd and route.gd (rooms/stairs.json: room -> [[x, y, z of the stair cell, 1 up / -1 down, flag that opens it]], read from floor kind 5 of the ROM).
const DOWN := 32.0                     # its middle so many units over the stair cell
const UP := 24.0
var home := Vector3.ZERO
var size := 1.0
static var arrow_form: ArrayMesh
static func form_() -> ArrayMesh:      # points down, 1 high, a slab with a rim
	if arrow_form != null: return arrow_form
	var form := [Vector2(0, -0.5), Vector2(0.44, -0.02), Vector2(0.18, -0.02), Vector2(0.18, 0.5), Vector2(-0.18, 0.5), Vector2(-0.18, -0.02), Vector2(-0.44, -0.02)]
	arrow_form = ArrayMesh.new()
	for layer in [[1.0, 0.07, 0], [1.22, 0.05, 1]]:      # the pale arrow, behind it a dark one a little larger: an outline as in the drawing
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var v := func(q: int, z: float) -> Vector3:
			var c := Vector2(0, 0.02)
			var o: Vector2 = form[q]
			if layer[2] == 1: o += Vector2(signf(o.x) * 0.055, signf(o.y - c.y) * 0.055 if absf(o.y) > 0.1 else 0.045) if q != 0 else Vector2(0, -0.085)
			return Vector3(o.x, o.y, z)
		for z in [layer[1], -layer[1]]:
			for t in [[0, 1, 6], [2, 3, 4], [2, 4, 5]]:
				for q in (t if z < 0.0 else [t[0], t[2], t[1]]):
					st.set_normal(Vector3(0, 0, signf(z)))
					st.add_vertex(v.call(q, z))
		for q in form.size():
			var w := (q + 1) % form.size()
			for o in [[q, 1.0], [w, 1.0], [w, -1.0], [q, 1.0], [w, -1.0], [q, -1.0]]:
				st.set_normal(Vector3((form[q].x + form[w].x), (form[q].y + form[w].y), 0.01).normalized())
				st.add_vertex(v.call(o[0], o[1] * layer[1]))
		st.commit(arrow_form)
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.albedo_color = Color(0.97, 0.96, 0.90) if layer[2] == 0 else Color(0.10, 0.13, 0.14)
		arrow_form.surface_set_material(layer[2], m)
	return arrow_form

static func put(parent: Node3D, at: Vector3, up: bool) -> Node3D:      # at = its middle, in the count of the parent
	var n: Node3D = load("res://stair_arrow.gd").new()
	var m := MeshInstance3D.new()
	m.mesh = form_()
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if up: m.rotation.z = PI
	n.add_child(m)
	parent.add_child(n)
	n.size = 1.0 / parent.global_transform.basis.get_scale().x      # the world of a room is counted in units and shown sixteen times smaller
	n.scale = Vector3.ONE * 1.05 * n.size
	n.home = at
	n.position = at
	return n

static var book := {}
static func places(room: int) -> Array:
	if book.is_empty(): book = JSON.parse_string(FileAccess.get_file_as_string("res://rooms/stairs.json"))
	return book.get(str(room), [])

func _process(_dt: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null or not visible: return
	position = home + Vector3(0, 0.09 * sin(Time.get_ticks_msec() / 1000.0 * 2.6) * size, 0)
	var to := cam.global_position - global_position
	rotation.y = atan2(to.x, to.z)
