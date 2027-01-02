extends RefCounted
# Ladders of own worlds and rooms (2027-01-02, user: ladders and crates inside): a being {"is": "ladder"} at the foot of a wall; how high it is follows from the floor before and behind.  Climbed by climb.gd as every ladder of the game.
# Built here because every wall has its own height: measures and iron of recipes/destel_things.py Ladder_96 (posts 7.4 from the middle, rungs 5 apart, the ends bent over the edge), the other one in the colours of Ladder_Tower (castle dungeon).
const OUT := [Vector2i(0, 1), Vector2i(1, 0), Vector2i(0, -1), Vector2i(-1, 0)]      # turn 0 = it looks south, the wall is north of it
const LEAST := 31.0                      # two steps: one he jumps
const MOST := 320.0
const PLANE := 6.8                       # its rungs so far from the middle of the cell, 1.2 before the wall
const MADE := [11.0, 0.0, 7.4, 0.0]      # climb.gd _made
const KINDS := {"ladder/Iron.glb": [Color8(150, 152, 156), Color8(150, 152, 156)], "ladder/Castle.glb": [Color8(178, 92, 30), Color8(150, 154, 150)]}      # posts, rungs; no files: picture() and build() make them
static func at_wall(walk: Callable, c: Vector2i, turn: float) -> Array:      # [low, top] of a ladder in this cell, [] = no wall for one; walk(cell) = [height, shut, ..]
	var out: Vector2i = OUT[posmod(roundi(turn / 90.0), 4)]
	var a: Array = walk.call(c)
	var b: Array = walk.call(c - out)
	if a[1] or b[1] or a.size() > 2 and a[2] or b.size() > 2 and b[2]: return []      # soft land has no edge
	return [float(a[0]), float(b[0])] if b[0] - a[0] >= LEAST and b[0] - a[0] <= MOST else []
static func turn_for(walk: Callable, c: Vector2i, turn: float) -> float:      # the chosen facing first, then the others; -1 = no wall here
	for k in [0, 90, 270, 180]:
		var t := fposmod(snappedf(turn, 90.0) + k, 360.0)
		if not at_wall(walk, c, t).is_empty(): return t
	return -1.0
static func rail(q: Dictionary, h: Array) -> Dictionary:      # for climb.gd
	var out: Vector2i = OUT[posmod(roundi(float(q.get("turn", 0.0)) / 90.0), 4)]
	return {"x": float(q.x) - out.x * PLANE, "y": float(q.y) - out.y * PLANE, "dir": [-out.x, -out.y], "low": h[0], "top": h[1], "tip": h[1] + 11.0, "own": true}
static func build(file: String, high: float) -> Node3D:      # its zero = the middle of its cell on the floor
	var mesh := ArrayMesh.new()
	for part in 2:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var mat := StandardMaterial3D.new()
		mat.albedo_color = KINDS.get(file, KINDS.values()[0])[part]
		mat.roughness = 0.45
		mat.metallic = 0.45
		if part == 0:
			for x in [-7.4, 7.4]:
				var way := [Vector3(x, 0, 0), Vector3(x, high + 10.0, 0), Vector3(x, high + 14.0, -1.6), Vector3(x, high + 15.0, -3.8)]
				for i in 3: _tube(st, way[i], way[i + 1], 1.0)
				for i in [1, 2, 3]: _ball(st, way[i], 1.0)
		else: for k in range(1, int((high - 0.5) / 5.0) + 1): _tube(st, Vector3(-7.4, 5.0 * k, 0), Vector3(7.4, 5.0 * k, 0), 0.75)
		st.set_material(mat)
		st.commit(mesh)
	var m := MeshInstance3D.new()
	m.mesh = mesh
	m.position.z = -PLANE
	var n := Node3D.new()
	n.add_child(m)
	return n
static func picture(file: String) -> Node3D: return build(file, 48.0)      # for the cursor and the card
static func _tube(st: SurfaceTool, a: Vector3, b: Vector3, r: float) -> void:
	var c := CylinderMesh.new()
	c.top_radius = r
	c.bottom_radius = r
	c.height = a.distance_to(b)
	c.radial_segments = 10
	c.rings = 1
	var up := (b - a).normalized()
	var side := Vector3.FORWARD if absf(up.y) > 0.9 else Vector3.UP
	var x := up.cross(side).normalized()
	st.append_from(c, 0, Transform3D(Basis(x, up, x.cross(up)), (a + b) / 2.0))
static func _ball(st: SurfaceTool, a: Vector3, r: float) -> void:
	var s := SphereMesh.new()
	s.radius = r
	s.height = r * 2.0
	s.radial_segments = 10
	s.rings = 5
	st.append_from(s, 0, Transform3D(Basis.IDENTITY, a))
