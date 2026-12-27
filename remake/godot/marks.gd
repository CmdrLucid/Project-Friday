extends Node3D
# The ways out of a room, to be seen from every side (user 2026-12-24: a solid wall before the exit, footprints and a blue light: 'gefaellt mir nicht wirklich ... ich faende es besser, wenn wir dafuer Ingame was verwenden').
# When a wall fades before the camera, its GATES stay: the frame of every door is cut out of the wall's own mesh once and stands by itself.  Where he came in is shown by Friday, who waits beside that door (dungeon.gd _friday_waits).
# dungeon.gd: start() after the walls are built.
const HIGH := 81.0                        # what belongs to a door: so high (a taller post is cut off there),
const OUT := 3.5                          # so far behind the face of the wall (without the dark way through it: one looks through the gate into the room)
# The swamp shrine (posts and beams) and the dressed doors of the thieves' hideout are cut out of the wall, everywhere else an arch of the area's stone takes the place (recipes/door_arches.py).
const ARCHES := {"cave": "Arch_Cave", "kerker": "Arch_Keep", "mir": "Arch_Mir"}
const INTO := 11.0                        # and so far before it
var g                                     # dungeon.gd
var dressed := false

func start(owner_) -> void:
	g = owner_
	for key in g.walls:
		var w: Dictionary = g.walls[key]
		var doors := []
		for e in g.data.exits:
			if e.side == key[0] and int(e.stairs) == 0 and not g.arch_stands(e): doors.append(e)
		if doors.is_empty(): continue
		var frames := []
		dressed = w.parts.any(func(m): return range(m.mesh.get_surface_count()).any(func(q): return _stuff(m, q).begins_with("th_edge")))
		# the crypt of Mercator has narrow doors with a frame of its own: a wide arch stood in them as soon as he came in (user 2026-12-27)
		if int(g.number) in range(646, 660): dressed = true
		if g.data.style == "swamp" or dressed:
			for m in w.parts.duplicate():
				if m.has_meta("vault"): continue      # the beams of our own vault are no part of a gate
				var f := _cut(m, doors, key[0])
				if f: frames.append(f)
		else:
			for e in doors:
				var n: Node3D = g._model(g.assets_base, {"file": "door_arches/%s.glb" % ARCHES.get(g.data.style, "Arch_Nole") if not g.data.get("area", "") in ["mine", "labyrinth", "palace", "kazalt", "finale"] else {"finale": "palace_things/Arch_Palace.glb", "kazalt": "labyrinth_things/Arch_Kazalt.glb", "palace": "palace_things/Arch_Palace.glb", "mine": "mine_things/Arch_Mine.glb", "labyrinth": "labyrinth_things/Arch_Labyrinth%s.glb" % ("_Hot" if int(g.data.get("hot", 0)) else "")}[g.data.area]})
				if n == null: continue
				var a := edge(g, e)
				n.position = g._at(a.x, a.y, float(e.z))
				n.rotation.y = 0.0 if e.dir[1] != 0 else PI / 2
				var wide: float = e.zone[3] if key[0] in ["E", "W"] else e.zone[2]
				n.scale = Vector3(clampf(wide / 32.0, 0.8, 1.5), 1, 1) if wide > 20.0 else Vector3.ONE
				n.visible = false
				add_child(n)
				for q in g._meshes(n): q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				frames.append(n)
				if g.cave != null and not g.cave.keeps(g.number, g.assets_base):
					var had := get_children()
					_torches(n, a, e, wide)
					if g.cave.open_ways(g.number).any(func(q): return int(q[0]) == int(e.to) and int(q[3]) == 1):      # it stands in a wall that is only seen from this room
						for q in [n] + get_children().filter(func(k): return not k in had): g.cave.with_wall.append([int(g.number), q])
		w.frames = frames

# In the caves the light beside a door hangs on the arch itself (user 2026-12-27: no lanterns on stalagmites, 'auch in anderen Labyrinthen')
func _torches(arch: Node3D, a: Vector2, e: Dictionary, wide: float) -> void:
	var into := Vector2(e.dir[0], e.dir[1])
	var out := 20.5 * (clampf(wide / 32.0, 0.8, 1.5) if wide > 20.0 else 1.0)
	for k in [-1.0, 1.0]:
		var t: Node3D = g._model(g.assets_base, {"file": "mir_things/Torch.glb"})
		if t == null: return
		var p: Vector2 = a + into * 4.5 + Vector2(into.y, -into.x) * k * out
		t.position = g._at(p.x, p.y, float(e.z) + 29.0)
		t.rotation.y = atan2(into.x, into.y)
		add_child(t)

static func edge(g_, e: Dictionary) -> Vector2:      # where the way through the wall comes out into the room
	var at := Vector2(e.at[0], e.at[1])
	if int(e.stairs) != 0: return at
	var b: Array = g_.box
	if e.dir[0] > 0: return Vector2(b[0] if at.x < b[0] + 24.0 else at.x, at.y)
	if e.dir[0] < 0: return Vector2(b[2] if at.x > b[2] - 24.0 else at.x, at.y)
	if e.dir[1] > 0: return Vector2(at.x, b[1] if at.y < b[1] + 24.0 else at.y)
	return Vector2(at.x, b[3] if at.y > b[3] - 24.0 else at.y)

static func _stuff(m: MeshInstance3D, i: int) -> String:
	var q := m.get_active_material(i)
	return q.resource_name if q else ""

# the triangles of a wall that belong to a door, as a mesh of their own (both sides drawn)
func _cut(m: MeshInstance3D, doors: Array, side: String) -> MeshInstance3D:
	var out := ArrayMesh.new()
	var x: Transform3D = g.world.global_transform.affine_inverse() * m.global_transform      # -> game units, map = place + ORIGIN
	var L := []
	for e in doors:
		var a := edge(g, e)
		var wide: float = (e.zone[3] if side in ["E", "W"] else e.zone[2]) / 2.0
		wide = (minf(wide, 16.0) if g.data.style != "swamp" else wide)
		L.append([a, Vector2(e.dir[0], e.dir[1]), wide, float(e.z)])
	var rule: Array = [9.0, 58.0, "th_edge"] if dressed else [18.0, HIGH, ""]
	for i in m.mesh.get_surface_count():
		var stuff := _stuff(m, i)
		if not stuff.begins_with(rule[2]): continue
		var arr: Array = m.mesh.surface_get_arrays(i)
		var v: PackedVector3Array = x * (arr[Mesh.ARRAY_VERTEX] as PackedVector3Array)
		var ix: PackedInt32Array = arr[Mesh.ARRAY_INDEX] if arr[Mesh.ARRAY_INDEX] != null else PackedInt32Array(range(v.size()))
		var keep := PackedInt32Array()
		var own: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		var back := x.affine_inverse()
		for d in L:
			var o := Vector3(d[0].x - g.ORIGIN.x, d[3] + g.FLOOR, d[0].y - g.ORIGIN.y)
			var into := Vector3(d[1].x, 0, d[1].y)
			var along := Vector3(-into.z, 0, into.x)
			for k in range(0, ix.size(), 3):
				var c: Vector3 = (v[ix[k]] + v[ix[k + 1]] + v[ix[k + 2]]) / 3.0 - o
				var side_way := absf(c.dot(along))
				if side_way > d[2] + rule[0]: continue
				if rule[1] < HIGH and c.y > rule[1]: continue
				if maxf(v[ix[k]].y, maxf(v[ix[k + 1]].y, v[ix[k + 2]].y)) < o.y - 1.0 or minf(v[ix[k]].y, minf(v[ix[k + 1]].y, v[ix[k + 2]].y)) > o.y + HIGH - 1.0: continue
				var deep := c.dot(into)
				if deep < -OUT or deep > INTO: continue
				keep.append_array([ix[k], ix[k + 1], ix[k + 2]])
				for q in 3:
					var p: Vector3 = v[ix[k + q]]
					var low := clampf(p.y, o.y - 0.5, o.y + HIGH)
					if low != p.y: own[ix[k + q]] = back * Vector3(p.x, low, p.z)
		if keep.is_empty(): continue
		arr[Mesh.ARRAY_INDEX] = keep
		arr[Mesh.ARRAY_VERTEX] = own
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		var mat: Material = m.get_active_material(i)
		if mat is BaseMaterial3D:
			mat = mat.duplicate()
			mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		out.surface_set_material(out.get_surface_count() - 1, mat)
	if out.get_surface_count() == 0: return null
	var n := MeshInstance3D.new()
	n.mesh = out
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.visible = false
	m.add_sibling(n)
	n.transform = m.transform
	return n
