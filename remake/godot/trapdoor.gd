extends Node3D
# The trap door before the duke's throne (53).  What is drawn over the opening is cut out of the floor of the room exactly along its edge; the carpet and the boards in it split in the middle and hang down
# at both sides, below them goes a shaft of stone into the dark.  So the hole is as wide as the carpet that hid it, not wider (user 2026-12-30), and whoever falls is seen falling.
const DEEP := 150.0
const SKIN := 2.5                        # so thick a layer of the floor swings down with the flaps
const FAST := 24.0                       # passes until they hang
var flaps: Array = []
var turn := 0.0

static func open(world: Node3D, hole: Rect2, top: float, origin: Vector2, floor_: float) -> Node3D:
	var n: Node3D = load("res://trapdoor.gd").new()
	world.add_child(n)
	n._make(world, hole, top, origin, floor_)
	return n

func _make(world: Node3D, hole: Rect2, top: float, origin: Vector2, floor_: float) -> void:
	var r := Rect2(hole.position - origin, hole.size)      # in the measures of the world node: x, z
	var lid := [SurfaceSet.new(), SurfaceSet.new()]
	for m: MeshInstance3D in world.find_children("*", "MeshInstance3D", true, false):
		if m.mesh == null or m.skin != null or not m.is_visible_in_tree(): continue
		var rel: Transform3D = world.global_transform.affine_inverse() * m.global_transform
		var b: AABB = rel * m.mesh.get_aabb()
		if b.position.x > r.end.x or b.end.x < r.position.x or b.position.z > r.end.y or b.end.z < r.position.y or b.end.y < floor_ - 40.0 or b.position.y > floor_ + top + 1.0: continue
		_cut(m, rel, r, floor_ + top, lid)
	var mid := r.get_center()
	for k in 2:                              # west and east
		var hinge := Node3D.new()
		add_child(hinge)
		hinge.position = Vector3(r.position.x if k == 0 else r.end.x, floor_ + top, mid.y)
		var f := MeshInstance3D.new()
		f.mesh = lid[k].mesh()
		f.position = -hinge.position
		hinge.add_child(f)
		var wood := MeshInstance3D.new()     # the boards under the carpet
		var box := BoxMesh.new()
		box.size = Vector3(r.size.x / 2.0 - 0.2, 1.6, r.size.y - 0.4)
		wood.mesh = box
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(0.20, 0.12, 0.07)
		mat.roughness = 0.9
		wood.material_override = mat
		wood.position = Vector3((r.size.x / 4.0) * (1 if k == 0 else -1), -1.0, 0)
		hinge.add_child(wood)
		flaps.append(hinge)
	_shaft(r, floor_ + top)

func _physics_process(_dt: float) -> void:
	if turn >= 1.0: return
	turn = minf(1.0, turn + 1.0 / FAST)
	var a := deg_to_rad(91.0) * (1.0 - pow(1.0 - turn, 2.0) * cos(turn * 7.0))      # they fall and swing out
	flaps[0].rotation.z = -a
	flaps[1].rotation.z = a

func _shaft(r: Rect2, top: float) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var a := r.position
	var b := r.end
	var ring := [Vector2(a.x, a.y), Vector2(b.x, a.y), Vector2(b.x, b.y), Vector2(a.x, b.y)]
	for k in 4:
		var p: Vector2 = ring[k]
		var q: Vector2 = ring[(k + 1) % 4]
		for v in [[p, 0.0], [q, 0.0], [q, 1.0], [p, 0.0], [q, 1.0], [p, 1.0]]:
			st.set_uv(Vector2(p.distance_to(v[0]), DEEP * v[1]))
			st.add_vertex(Vector3(v[0].x, top - 0.4 - DEEP * v[1], v[0].y))
	for v in [0, 1, 2, 0, 2, 3]:            # black below
		st.set_uv(Vector2(0, DEEP * 2.0))
		st.add_vertex(Vector3(ring[v].x, top - DEEP, ring[v].y))
	var n := MeshInstance3D.new()
	n.mesh = st.commit()
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void fragment() {
	float row = floor(UV.y / 9.0);
	vec2 q = vec2(UV.x + mod(row, 2.0) * 8.0, UV.y);
	vec2 cell = vec2(floor(q.x / 16.0), row);
	vec2 in_ = vec2(mod(q.x, 16.0), mod(q.y, 9.0));
	float edge = min(min(in_.x, 16.0 - in_.x), min(in_.y, 9.0 - in_.y));
	float stone = mix(0.45, 1.0, smoothstep(0.2, 1.1, edge)) * (0.82 + 0.30 * h(cell));
	float deep = 1.0 - smoothstep(0.0, 85.0, UV.y);
	ALBEDO = vec3(0.105, 0.088, 0.066) * stone * deep * deep;
}
"""
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(n)

func _cut(m: MeshInstance3D, rel: Transform3D, r: Rect2, top: float, lid: Array) -> void:
	var out := ArrayMesh.new()
	var mats := []
	var touched := false
	for i in m.mesh.get_surface_count():
		var arr := m.mesh.surface_get_arrays(i)
		var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		var ix: PackedInt32Array = arr[Mesh.ARRAY_INDEX] if arr[Mesh.ARRAY_INDEX] != null else PackedInt32Array(range(v.size()))
		var mat := m.get_active_material(i)
		var keep := SurfaceSet.new()
		for t in range(0, ix.size(), 3):
			var piece := []
			for o in 3: piece.append(_corner(arr, ix[t + o], rel * v[ix[t + o]]))
			var lo := Vector2(INF, INF)
			var hi := Vector2(-INF, -INF)
			var low := INF
			for c in piece:
				lo = lo.min(Vector2(c.at.x, c.at.z))
				hi = hi.max(Vector2(c.at.x, c.at.z))
				low = minf(low, c.at.y)
			if hi.x <= r.position.x or lo.x >= r.end.x or hi.y <= r.position.y or lo.y >= r.end.y or low > top + 6.0:
				keep.add(mat, piece)
				continue
			touched = true
			for e in [[0, r.position.x, 1.0], [0, r.end.x, -1.0], [2, r.position.y, 1.0], [2, r.end.y, -1.0]]:      # what lies beyond one edge after the other stays
				var both := _split(piece, e[0], e[1], e[2])
				keep.add(mat, both[1])
				piece = both[0]
				if piece.size() < 3: break
			if piece.size() > 2 and low > top - SKIN:
				var half := _split(piece, 0, r.get_center().x, -1.0)
				lid[0].add(mat, half[0])
				lid[1].add(mat, half[1])
		for q in keep.sets:
			q[1].generate_tangents()
			q[1].commit(out)
			mats.append(q[0])
	if not touched or out.get_surface_count() == 0: return
	for i in m.get_surface_override_material_count(): m.set_surface_override_material(i, null)
	# the corners are in the measures of the world now: the mesh hangs there
	for i in mats.size(): out.surface_set_material(i, mats[i])
	var back := rel.affine_inverse()
	var holder := MeshInstance3D.new()
	holder.mesh = out
	holder.transform = back
	holder.cast_shadow = m.cast_shadow
	holder.material_override = m.material_override
	m.add_child(holder)
	m.mesh = null

static func _corner(arr: Array, j: int, at: Vector3) -> Dictionary:
	return {"at": at, "n": arr[Mesh.ARRAY_NORMAL][j] if arr[Mesh.ARRAY_NORMAL] != null else Vector3.UP, "uv": arr[Mesh.ARRAY_TEX_UV][j] if arr[Mesh.ARRAY_TEX_UV] != null else Vector2.ZERO,
		"uv2": arr[Mesh.ARRAY_TEX_UV2][j] if arr[Mesh.ARRAY_TEX_UV2] != null else Vector2.ZERO, "c": arr[Mesh.ARRAY_COLOR][j] if arr[Mesh.ARRAY_COLOR] != null else Color.WHITE}

static func _split(piece: Array, axis: int, line: float, sign_: float) -> Array:      # [on the side of the hole, beyond]
	var a := []
	var b := []
	for k in piece.size():
		var p: Dictionary = piece[k]
		var q: Dictionary = piece[(k + 1) % piece.size()]
		var dp: float = (p.at[axis] - line) * sign_
		var dq: float = (q.at[axis] - line) * sign_
		if dp >= 0.0: a.append(p)
		if dp <= 0.0: b.append(p)
		if dp > 0.0 and dq < 0.0 or dp < 0.0 and dq > 0.0:
			var u := dp / (dp - dq)
			var c := {"at": p.at.lerp(q.at, u), "n": p.n.lerp(q.n, u).normalized(), "uv": p.uv.lerp(q.uv, u), "uv2": p.uv2.lerp(q.uv2, u), "c": p.c.lerp(q.c, u)}
			a.append(c)
			b.append(c)
	return [a, b]

class SurfaceSet:
	var sets: Array = []                   # [material, SurfaceTool]
	func add(mat: Material, piece: Array) -> void:
		if piece.size() < 3: return
		var st: SurfaceTool = null
		for q in sets: if q[0] == mat: st = q[1]
		if st == null:
			st = SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			sets.append([mat, st])
		for k in range(1, piece.size() - 1):
			for c in [piece[0], piece[k], piece[k + 1]]:
				st.set_normal(c.n)
				st.set_uv(c.uv)
				st.set_uv2(c.uv2)
				st.set_color(c.c)
				st.add_vertex(c.at)
	func mesh() -> ArrayMesh:
		var out := ArrayMesh.new()
		for q in sets:
			q[1].generate_tangents()
			q[1].commit(out)
			out.surface_set_material(out.get_surface_count() - 1, q[0])
		return out
