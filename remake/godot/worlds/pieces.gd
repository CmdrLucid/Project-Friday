extends RefCounted
# The furniture of an own room (world.gd rooms "pieces": file, x, y, z, yaw, size, wall): built as room.gd does, and which cells it takes up.  For rooms of houses (own_room.gd) and dungeons (own_dungeon.gd); g = the scene.
static var boxes := {}                 # model -> AABB
static func set_up(g, e: Dictionary) -> Node3D:
	var n: Node3D = g._model(g.assets_base, {"file": e.file})
	if n == null: return null
	g.world.add_child(n)
	n.position = g._at(e.x, e.y, e.get("z", 0.0))
	n.rotation_degrees.y = e.get("yaw", 0.0)
	n.scale = Vector3.ONE * e.get("size", 1.0)
	if e.has("stretch"): n.scale = Vector3(e.stretch[0], e.stretch[1], e.stretch[2])
	if e.has("wall") and g.walls.has(e.wall): g.walls[e.wall].parts.append_array(g._meshes(n))
	return n
static func foot_cells(g, e: Dictionary) -> Array:      # the cells whose middle lies under the foot of the piece
	var b := box(g, str(e.file))
	var s := float(e.get("size", 1.0))
	var a := deg_to_rad(float(e.get("yaw", 0.0)))
	var out := []
	var far := ceili(maxf(b.size.x, b.size.z) * s / 16.0) + 1
	var c0 := Vector2i(floori(e.x / 16.0), floori(e.y / 16.0))
	for y in range(-far, far + 1):
		for x in range(-far, far + 1):
			var c := c0 + Vector2i(x, y)
			var d := Vector2(c) * 16.0 + Vector2(8, 8) - Vector2(e.x, e.y)
			var l := Vector2(d.x * cos(a) - d.y * sin(a), d.x * sin(a) + d.y * cos(a)) / s      # into the turn of the model (the inverse of world_land.gd turned)
			if l.x > b.position.x + 2.0 and l.x < b.end.x - 2.0 and l.y > b.position.z + 2.0 and l.y < b.end.z - 2.0: out.append(c)
	return out
static func box(g, f: String) -> AABB:
	if not boxes.has(f):
		var m: Node3D = g._model(g.assets_base, {"file": f})
		var out := []
		if m != null:
			_grow(m, Transform3D.IDENTITY, out)
			m.free()
		boxes[f] = AABB(Vector3(-6, 0, -6), Vector3(12, 16, 12)) if out.is_empty() else out[0]
	return boxes[f]
static func _grow(m: Node, to: Transform3D, out: Array) -> void:
	if m is VisualInstance3D:
		var b: AABB = to * m.get_aabb()
		if out.is_empty(): out.append(b)
		else: out[0] = out[0].merge(b)
	for c in m.get_children(): _grow(c, to * c.transform if c is Node3D else to, out)
static func stands(g, e: Dictionary) -> Array:      # [cells it shuts, how high they are then]; over 24 high nobody gets on it
	var tall: float = box(g, str(e.file)).end.y * float(e.get("size", 1.0))
	return [foot_cells(g, e), float(e.get("z", 0.0)) + (1000.0 if tall > 24.0 else tall)]
