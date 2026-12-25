extends RefCounted
# House doors that open (user 2026-12-25: 'Tueren wie in Mercator haben ein eigenes Geraeusch beim Oeffnen und die Tuer geht weg. Du koenntest auch Aufgeh-Animation machen').
# Original (HandleFloorDoorNW $0061CA / NE $00610A, CheckForDoorNW $0095AC, DoorTable $009A9C): on the step before a door of the table the blocks of the door are wiped away, sound $58 (SND_DoorLock), 6 frames of rest, then he
# walks in by himself, sound $55 and the fade.  Sounds and rests are the same here, only the leaf swings inwards instead of vanishing.  Which doors: "opens" of the houses in rooms/out<N>.json.
# The leaf is a part of the mesh of its house: it is cut out when he comes near, put on hinges, and the house shows the rest of these surfaces.  All of it is read from the model FILE beside the game: asking the
# graphics chip for the points of a mesh made the game wait up to 70 ms (2026-12-25).
const REST := 6                        # passes until he walks
const SWING := 15                      # passes = a quarter of a second
const WIDE := 100.0                    # degrees
const NEAR := 150.0                    # units: from here on a door is made ready
const KINDS := [["door_panel", ["door_panel", "door_wood", "gold2", "steel2"], ["town_wall"]], ["palace_portal", ["palace_portal", "palace_field", "palace_gilt"], ["palace_stone"]], ["tan", ["tan", "endgrain", "dark", "iron2"], ["shade", "city_brick"]]]      # what gives its size, of what it is made, what closes the wall behind it: town, castle, storehouse
const DEEP := 20.0                     # the dark behind it
var g: Node
var made := {}                         # room and cell -> {"leaves", "show", "hide", "t"}
var job := {}                          # the one that is being made
var open_ := {}                        # the one that opens now

func _key(h: Dictionary) -> Vector3i: return Vector3i(g.number, int(h.cell[0]), int(h.cell[1]))

func tend(place: Node) -> void:        # route.gd, every pass
	g = place
	if g.scape == null: return
	if not job.is_empty():
		_next()
		return
	if g.pass_no % 8 == 0 and open_.is_empty() and g.scape.parts.has(g.number):
		for h in g.data.get("houses", []):
			if h.has("opens") and not _ready_made(h) and Vector2(h.cell[0] * 16.0 + 8.0 - g.pos.x, h.cell[1] * 16.0 + 8.0 - g.pos.y).length() < NEAR:
				_begin(h)
				break
	if open_.is_empty(): return
	open_.t += 1
	var k := smoothstep(0.0, 1.0, minf(1.0, open_.t / float(SWING)))
	for l in open_.leaves: l[0].rotation.y = l[1] * deg_to_rad(WIDE) * k

func _ready_made(h: Dictionary) -> bool:
	var k := _key(h)
	return made.has(k) and (made[k].leaves.is_empty() or is_instance_valid(made[k].leaves[0][0]))

func open(h: Dictionary) -> void:
	if job.has("h") and job.h == h:
		while not job.is_empty(): _next(true)
	if not _ready_made(h): return
	open_ = made[_key(h)]
	open_.t = 0
	_show(open_, true)

func shut() -> void:                   # behind the dark
	if open_.is_empty(): return
	for l in open_.leaves: if is_instance_valid(l[0]): l[0].rotation.y = 0.0
	_show(open_, false)
	open_ = {}

func _show(d: Dictionary, on: bool) -> void:
	for n in d.show: if is_instance_valid(n): n.visible = on
	for e in d.hide: if is_instance_valid(e[0]): e[0].set_surface_override_material(e[1], _nothing() if on else e[2])

static var nothing: ShaderMaterial
static func _nothing() -> ShaderMaterial:
	if nothing == null:
		nothing = ShaderMaterial.new()
		nothing.shader = Shader.new()
		nothing.shader.code = "shader_type spatial;\nrender_mode unshaded;\nvoid vertex() { VERTEX = vec3(0.0, -99999.0, 0.0); }\nvoid fragment() { ALBEDO = vec3(0.0); }"
	return nothing

# ---- cutting it out ----
func _begin(h: Dictionary) -> void:
	var root: Node3D = g.scape.root
	var at: Vector3 = g._at(h.cell[0] * 16.0 + 8.0, h.cell[1] * 16.0 + 8.0, h.z) - root.position
	var out := Vector3(h.dir[0], 0, h.dir[1])
	made[_key(h)] = {"leaves": [], "show": [], "hide": [], "t": 0}
	var back := root.global_transform.affine_inverse()
	for m: MeshInstance3D in g.scape.parts[g.number].find_children("*", "MeshInstance3D", true, false):
		if m.mesh == null or not m.is_visible_in_tree(): continue
		var to := back * m.global_transform
		if not (to * m.mesh.get_aabb()).grow(2.0).intersects(AABB(at + Vector3(-6, 4, -6) - out * 14.0, Vector3(12, 30, 12))): continue
		var names := {}
		for s in m.mesh.get_surface_count():
			var mat := m.mesh.surface_get_material(s)
			names[mat.resource_name if mat != null else ""] = s
		for kind in KINDS:
			if not names.has(kind[0]): continue
			job = {"h": h, "m": m, "to": to, "at": at, "out": out, "side": Vector3(absf(out.z), 0, absf(out.x)), "kind": kind, "names": names, "arrays": {}, "file": _file_of(m), "task": -1, "found": {}, "meshes": []}
			if job.file == "": job = {}
			else: job.task = WorkerThreadPool.add_task(_search.bind(job))
			return

func _next(now := false) -> void:
	if not is_instance_valid(job.m) or not is_instance_valid(g.scape.root):
		finish()
		return
	if now or WorkerThreadPool.is_task_completed(job.task):
		WorkerThreadPool.wait_for_task_completion(job.task)
		_build()
		job = {}

func finish() -> void:                 # nothing may still run when the scene goes
	if not job.is_empty(): WorkerThreadPool.wait_for_task_completion(job.task)
	job = {}

func _file_of(m: Node) -> String:
	var n := m
	while n != null and not n.has_meta("file"): n = n.get_parent()
	return g._near_file(n.get_meta("file")) if n != null else ""

static func _read(path: String, wanted: Array) -> Dictionary:      # points, normals, picture places and triangles of these materials out of a model file (glb)
	var b := FileAccess.get_file_as_bytes(path)
	if b.size() < 28 or b.decode_u32(0) != 0x46546C67: return {}
	var n := b.decode_u32(12)
	var d = JSON.parse_string(b.slice(20, 20 + n).get_string_from_utf8())
	var from := 28 + n
	var raw := func(i: int) -> PackedByteArray:
		var a: Dictionary = d.accessors[i]
		var v: Dictionary = d.bufferViews[int(a.bufferView)]
		var wide: int = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a.type] * {5126: 4, 5125: 4, 5123: 2, 5121: 1}[int(a.componentType)]
		var at: int = from + int(v.get("byteOffset", 0)) + int(a.get("byteOffset", 0))
		return b.slice(at, at + int(a.count) * wide)
	var out := {}
	if d.meshes.size() != 1: return out
	for q in d.meshes[0].primitives:
		var name_: String = d.materials[int(q.material)].name
		if not name_ in wanted or not q.has("indices"): continue
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		for e in [["POSITION", Mesh.ARRAY_VERTEX], ["NORMAL", Mesh.ARRAY_NORMAL]]:
			var f: PackedFloat32Array = raw.call(int(q.attributes[e[0]])).to_float32_array()
			var list := PackedVector3Array()
			list.resize(f.size() / 3)
			for i in list.size(): list[i] = Vector3(f[i * 3], f[i * 3 + 1], f[i * 3 + 2])
			arr[e[1]] = list
		if q.attributes.has("TEXCOORD_0"):
			var f: PackedFloat32Array = raw.call(int(q.attributes["TEXCOORD_0"])).to_float32_array()
			var list := PackedVector2Array()
			list.resize(f.size() / 2)
			for i in list.size(): list[i] = Vector2(f[i * 2], f[i * 2 + 1])
			arr[Mesh.ARRAY_TEX_UV] = list
		var r: PackedByteArray = raw.call(int(q.indices))
		var ix := PackedInt32Array()
		if int(d.accessors[int(q.indices)].componentType) == 5123:
			ix.resize(r.size() / 2)
			for i in ix.size(): ix[i] = r.decode_u16(i * 2)
		else: ix = r.to_int32_array()
		for i in range(0, ix.size(), 3):    # the format turns the other way round than Godot
			var t := ix[i + 1]
			ix[i + 1] = ix[i + 2]
			ix[i + 2] = t
		arr[Mesh.ARRAY_INDEX] = ix
		out[name_] = arr
	return out

func _search(j: Dictionary) -> void:       # beside the game: which triangles are the leaf
	j.arrays = _read(j.file, j.kind[1] + j.kind[2])
	if not j.arrays.has(j.kind[0]): return
	var frame := {}                       # points as (along the wall, up, out of the house), from the door
	for n in j.arrays:
		var list := PackedVector3Array()
		for v in j.arrays[n][Mesh.ARRAY_VERTEX]:
			var q: Vector3 = j.to * v - j.at
			list.append(Vector3(q.dot(j.side), q.y, q.dot(j.out)))
		frame[n] = list
	var lo := Vector3.INF
	var hi := -Vector3.INF
	var each := func(n: String, do: Callable) -> void:
		var ix: PackedInt32Array = j.arrays[n][Mesh.ARRAY_INDEX]
		var p: PackedVector3Array = frame[n]
		for t in range(0, ix.size(), 3): do.call(ix[t], ix[t + 1], ix[t + 2], (p[ix[t]] + p[ix[t + 1]] + p[ix[t + 2]]) / 3.0)
	var box := [lo, hi]
	var p0: PackedVector3Array = frame[j.kind[0]]
	each.call(j.kind[0], func(a, b, c, m):
		if absf(m.x) < 22.0 and m.y > -2.0 and m.y < 60.0 and m.z > -32.0 and m.z < 4.0:
			for i in [a, b, c]:
				box[0] = box[0].min(p0[i])
				box[1] = box[1].max(p0[i]))
	if box[0].x == INF: return
	j.box = AABB(box[0], box[1] - box[0])
	var room := AABB(box[0] - Vector3(0.7, 0.7, 0.8), box[1] - box[0] + Vector3(1.4, 1.4, 5.0))
	var wall := room.grow(1.0)
	var two: bool = j.box.size.x > 20.0      # the doors of the castle have two leaves
	var half: float = box[0].x + j.box.size.x / 2.0
	for n in j.arrays:
		var parts := [PackedInt32Array(), PackedInt32Array(), PackedInt32Array()]      # stays, left, right
		var gone: bool = n in j.kind[2]
		each.call(n, func(a, b, c, m):
			if gone:
				if not wall.has_point(m): parts[0].append_array(PackedInt32Array([a, b, c]))
				return
			var w := 0 if not room.has_point(m) else 2 if two and m.x > half else 1
			parts[w].append(a)
			parts[w].append(b)
			parts[w].append(c))
		j.found[n] = parts
		for k in 3:
			if parts[k].is_empty(): continue
			var arr: Array = j.arrays[n].duplicate()
			arr[Mesh.ARRAY_INDEX] = parts[k]
			var st := SurfaceTool.new()
			st.create_from_arrays(arr)
			if arr[Mesh.ARRAY_TEX_UV] != null: st.generate_tangents()
			j.meshes.append([n, k, st.commit_to_arrays()])

func _build() -> void:
	if not job.has("box"): return
	var d: Dictionary = made[_key(job.h)] if made.has(_key(job.h)) else {}
	if d.is_empty(): return
	var into: Node3D = g.scape.parts[g.number]
	var m: MeshInstance3D = job.m
	var place := into.global_transform.affine_inverse() * m.global_transform
	var stay := ArrayMesh.new()
	var leaf := [ArrayMesh.new(), ArrayMesh.new()]
	for n in job.found:
		var s: int = job.names[n]
		var mat := m.get_active_material(s)
		for q in job.meshes:
			if q[0] != n: continue
			var to: ArrayMesh = stay if q[1] == 0 else leaf[q[1] - 1]
			to.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, q[2])
			to.surface_set_material(to.get_surface_count() - 1, mat)
		d.hide.append([m, s, m.get_surface_override_material(s)])
	var rest := MeshInstance3D.new()
	rest.mesh = stay
	into.add_child(rest)
	rest.transform = place
	d.show.append(rest)
	var b: AABB = job.box
	var spot := func(x: float, y: float, z: float) -> Vector3: return job.at + job.side * x + Vector3.UP * y + job.out * z
	var turn := signf(job.side.cross(Vector3.UP).dot(job.out))      # which way round is inwards
	for k in 2:
		if leaf[k].get_surface_count() == 0: continue
		var hinge := Node3D.new()
		into.add_child(hinge)
		hinge.position = spot.call(b.position.x if k == 0 else b.end.x, 0.0, b.position.z)
		var one := MeshInstance3D.new()
		one.mesh = leaf[k]
		hinge.add_child(one)
		one.transform = hinge.transform.affine_inverse() * place
		d.leaves.append([hinge, turn if k == 0 else -turn])
		d.show.append(hinge)
	var box := MeshInstance3D.new()         # the dark hall behind it
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var c := []
	for z in [b.position.z + 1.6, b.position.z - DEEP]:
		for q in [Vector2(b.position.x - 2.0, b.position.y - 3.0), Vector2(b.end.x + 2.0, b.position.y - 3.0), Vector2(b.end.x + 2.0, b.end.y + 2.2), Vector2(b.position.x - 2.0, b.end.y + 2.2)]: c.append(spot.call(q.x, q.y, z))
	for f in [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]:
		var way: Vector3 = (c[f[1]] - c[f[0]]).cross(c[f[2]] - c[f[0]])
		var seen: bool = way.dot((c[f[0]] + c[f[2]]) / 2.0 - (c[0] + c[6]) / 2.0) > 0.0      # only from inside: where the wall before him opens softly nobody sees a black block
		for i in [0, 1, 2, 0, 2, 3] if seen else [0, 2, 1, 0, 3, 2]: st.add_vertex(c[f[i]])
	box.mesh = st.commit()
	var dark := StandardMaterial3D.new()
	dark.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	dark.albedo_color = Color(0.035, 0.028, 0.025)
	box.material_override = dark
	box.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	into.add_child(box)
	d.show.append(box)
	for n in d.show: n.visible = false
	if g.testing: print("door: %s made, %d leaves, %.0f x %.0f" % [_key(job.h), d.leaves.size(), b.size.x, b.size.y])
