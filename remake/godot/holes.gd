extends RefCounted
# The doors in the drawn north and west walls of the caves: a smooth round opening, as the original draws it (user 2026-12-30: 'im Original sind die nicht zackig').
# The rock models have a ragged one (half as wide as 9 .. 14, about 41 high for a door of two cells; measured in all of them, lktest/kuppeltreppe/zungen/loch.py).  When a wall is loaded the rock round each door is laid flat and
# everything inside the outline of the arch is cut away exactly along it; a short dark jamb leads into the black.  dungeon.gd _build_training calls smooth() for every such wall.
const STRAIGHT := [44, 91, 110, 115, 118, 119, 120, 121, 186, 188, 190, 196, 197, 202, 204, 479]      # drawn with a square opening, built so already
const RIVER := {163: 20.0, 165: 20.0, 168: 20.0, 169: 20.0}      # half as wide, the brook of the first cave runs through (its bank stands beside it)
const SQUARE := {163: [165], 165: [170, 171]}      # drawn with a straight lintel, in the rock (163 above the brook)
const SIDE := 17.0                       # at the end of a wall at least so much rock stands beside the opening
const SOFT := 11.0                       # the dark runs out into the rock over this distance (user: 'der Verlauf in die Wand hinein')
const LIP := 8.0                         # the rim is round: so far beside the opening the rock begins to bend into it, hollowed out of the wall, not stuck on it (user 2026-12-30: no hard corners, more rock to be seen in the entrance)
const DEEPER := 34.0                     # length of the short way of the same rock behind it
const FLAT := 10.0                       # so far round the opening the rock is laid flat
static var done := {}                    # "room/part/mesh" -> mesh

static func outline(half: float, top: float, square := false) -> PackedVector2Array:      # against the clock, along the wall and up
	if square: return PackedVector2Array([Vector2(half, -12.0), Vector2(half, top), Vector2(-half, top), Vector2(-half, -12.0)])
	var l := PackedVector2Array([Vector2(half, -12.0)])
	var foot := top - half * 1.15
	for k in 13:
		var a := PI * k / 12.0
		l.append(Vector2(cos(a) * half, foot + sin(a) * half * 1.15))
	l.append(Vector2(-half, -12.0))
	return l

static func _beyond(p: Vector2, half: float, top: float, square := false) -> float:      # how far outside the arch
	if square: return absf(p.x) - half if p.y < top else maxf(absf(p.x) - half, p.y - top) if absf(p.x) < half else Vector2(absf(p.x) - half, p.y - top).length()
	var foot := top - half * 1.15
	if p.y < foot: return absf(p.x) - half
	return Vector2(p.x, (p.y - foot) / 1.15).length() - half

static func doors_of(room: int, exits: Array, side: String, part_ := "", tops := {}) -> Array:      # [along the wall, floor, line of the wall, half width, height]
	var out := []
	if room in STRAIGHT: return out
	for e in exits:
		if str(e.side) != side or int(e.stairs) != 0 or e.get("pad", false) or not e.has("cells") or e.cells.is_empty(): continue
		var n: bool = side == "N"
		var mid := 0.0
		for c in e.cells: mid += c[0 if n else 1] * 16.0 + 8.0
		var wide: float = e.cells.size() * 16.0
		var river: bool = RIVER.has(room) and float(e.z) == 0.0
		mid /= e.cells.size()
		if river and e.cells.size() == 2: mid -= 8.0      # the brook is three cells wide, the way for the raft two of them
		out.append([mid, float(e.get("sill", e.z)), e.cells.map(func(c): return c[1 if n else 0] * 16.0).min(), RIVER[room] if river else 15.0 if wide > 20.0 else 11.0, 60.0 if river else 42.0, not river and int(e.to) in SQUARE.get(room, []), room if room != 161 or part_ == "WallN2" else 0, 0.0, LIP, [], 24.0 if river else wide / 2.0])
		var d: Array = out[-1]
		if e.has("sill") and room < 750:      # high in the wall: the opening ends at the floor inside it, nothing hides what lies below (231)
			d[1] += 11.5
			d[4] -= 11.5
		for way in [-1, 1]:                # no floor beside it: a wall or the end of the room
			var ends: Array = e.cells.map(func(c): return int(c[0 if n else 1]))
			var by: int = (ends.min() if way < 0 else ends.max()) + way
			if river: by = floori((d[0] + way * 32.0) / 16.0)
			var row: int = e.cells.map(func(c): return int(c[1 if n else 0])).max()
			var top = tops.get(Vector2i(by, row) if n else Vector2i(row, by))
			if top == null and (room < 574 or room > 591) and not (room >= 270 and room <= 354 or room >= 803 and room <= 807): d[9].append(float(way))      # under the Greenmaze the walls are built to the end already (576)
	return out

static func smooth(n: Node3D, room: int, part: String, exits: Array, cells: Array) -> void:
	var side := part.substr(4, 1)
	var tops := {}
	for c in cells: tops[Vector2i(int(c[0]), int(c[1]))] = float(c[2]) * 16.0
	_clear_way(n, room, part, exits, tops)
	if TOPS.has(room): exits = exits.filter(func(e): return float(e.z) < TOPS[room] - 4.0)      # the steps in the corner end at the top of the wall
	var doors := doors_of(room, exits, side, part, tops)
	if doors.is_empty(): return
	var no := 0
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		no += 1
		var key := "%d/%s/%d" % [room, part, no]
		if not done.has(key):
			var rel := Transform3D.IDENTITY
			var k: Node = m
			while k != n and k is Node3D:
				rel = (k as Node3D).transform * rel
				k = k.get_parent()
			if done.size() > 60: done.clear()
			done[key] = _cut(m.mesh, rel, doors, side == "N")
		m.mesh = done[key]

static func _cut(mesh: Mesh, rel: Transform3D, doors: Array, north: bool, known := false) -> Mesh:      # known = d[7] says already on which side the wall ends
	var box: AABB = rel * mesh.get_aabb()
	var here := doors.filter(func(d): return (d[0] > box.position.x - 8.0 and d[0] < box.end.x + 8.0 and d[2] > box.position.z - 44.0 and d[2] < box.end.z + 44.0) if north else (d[0] > box.position.z - 8.0 and d[0] < box.end.z + 8.0 and d[2] > box.position.x - 44.0 and d[2] < box.end.x + 44.0))
	here = here.filter(func(d): return d[1] > box.position.y - 24.0 and d[1] + 30.0 < box.end.y and (box.position.z if north else box.position.x) < d[2] + 10.0)      # not a piece of wall that stands before it (287: a strip of its rim hung before the door)
	if here.is_empty(): return mesh
	for d in here:
		if known:
			if d[7] != 0.0 and d[3] < 18.0: d[0] += d[7] * 3.0
			continue
		d[7] = 0.0
		for way in [1.0, -1.0]:
			var end: float = ((box.end.x if north else box.end.z) - d[0]) if way > 0.0 else d[0] - (box.position.x if north else box.position.z)
			if end < d[3] + SIDE - 1.0 and end > 6.0:      # 144 159 161: it stood out over the edge of the floor
				d[7] = way
				if d[3] < 18.0: d[0] += way * 3.0      # as drawn: the opening is as large as everywhere and the rock runs on beyond the edge of the floor (measured in the pictures of 144 and 161; user: 'dann passt in unserem Raum etwas nicht')
				break
	var back := rel.affine_inverse()
	var out := ArrayMesh.new()
	var all_ := []
	for i in mesh.get_surface_count(): all_.append(mesh.surface_get_arrays(i))
	var planes := []
	for d in here:                       # how far the face of the rock stands out round this door
		var l := []
		for i in all_.size():
			if _dark(mesh.surface_get_material(i)): continue
			for p: Vector3 in all_[i][Mesh.ARRAY_VERTEX]:
				p = rel * p
				var q := Vector2((p.x if north else p.z) - d[0], p.y - d[1])
				if q.y < 6.0 or q.y > d[4] + d[8] + 9.0: continue
				var o := _beyond(q, d[3] + d[8], d[4] + d[8] * 1.15, d[5])
				var t: float = (p.z if north else p.x) - d[2]
				if o > 0.0 and o < 9.0 and absf(t) < 40.0: l.append(t)
		l.sort()
		planes.append(INF if l.size() < 8 else float(l[int(l.size() * 0.72)]))      # its rear layers lie behind it
	var stone: Material = null
	var scale_ := 1.0 / 64.0
	var most := 0
	for i in all_.size():
		var mat := mesh.surface_get_material(i)
		if _dark(mat) or all_[i][Mesh.ARRAY_VERTEX].size() <= most: continue
		most = all_[i][Mesh.ARRAY_VERTEX].size()
		stone = mat
		if all_[i][Mesh.ARRAY_TEX_UV] == null or all_[i][Mesh.ARRAY_INDEX] == null: continue
		var p: PackedVector3Array = rel * (all_[i][Mesh.ARRAY_VERTEX] as PackedVector3Array)
		var u: PackedVector2Array = all_[i][Mesh.ARRAY_TEX_UV]
		var ii: PackedInt32Array = all_[i][Mesh.ARRAY_INDEX]
		var a := 0.0
		var b := 0.0
		for t in range(0, mini(ii.size(), 3000), 3):
			a += (p[ii[t + 1]] - p[ii[t]]).cross(p[ii[t + 2]] - p[ii[t]]).length()
			b += absf((u[ii[t + 1]] - u[ii[t]]).cross(u[ii[t + 2]] - u[ii[t]]))
		if a > 0.0 and b > 0.0: scale_ = sqrt(b / a)
	var soft := SurfaceTool.new()          # the dark that runs out into the rock and over the floor before the door
	soft.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in all_.size():
		var arr: Array = all_[i]
		var own: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		var ix: PackedInt32Array = arr[Mesh.ARRAY_INDEX] if arr[Mesh.ARRAY_INDEX] != null else PackedInt32Array(range(own.size()))
		var v: PackedVector3Array = rel * own
		if not _dark(mesh.surface_get_material(i)):
			for k in here.size():
				if planes[k] == INF: continue
				var d: Array = here[k]
				var pillar := 1 << 30              # its corners come behind those of the wall
				if mesh.surface_get_material(i) == stone:
					if d[7] != 0.0: pillar = v.size()
					for way in [1.0, -1.0]:        # the wall ends right beside the opening (144 159 165): a strip of rock beside it as drawn, no thin post
						if d[7] != way: continue
						var left := PackedInt32Array()
						for t in range(0, ix.size(), 3):
							var a: float = 0.0
							for o in 3: a += ((v[ix[t + o]].x if north else v[ix[t + o]].z) - d[0]) * way / 3.0
							if a < 1.0: left.append_array([ix[t], ix[t + 1], ix[t + 2]])
						v = _strip(arr, v, left, d, planes[k], way, d[8] + 9.0, box.end.y, north, scale_, back)
						ix = left
				var arch := outline(d[3] + d[8], d[4] + d[8] * 1.15, d[5])
				var flat := PackedVector2Array()
				flat.resize(v.size())
				for j in v.size():
					var p := v[j]
					var q := Vector2((p.x if north else p.z) - d[0], p.y - d[1])
					var t: float = (p.z if north else p.x) - d[2]
					flat[j] = q if absf(t) < 44.0 else Vector2(9999, 9999)
					if absf(t) >= 44.0 or absf(q.x) > d[3] + d[8] + FLAT or q.y < -13.0 or q.y > d[4] + d[8] + FLAT: continue
					var o := maxf(_beyond(q, d[3] + d[8], d[4] + d[8] * 1.15, d[5]), 0.0)
					var w := 1.0 - smoothstep(0.0, FLAT, o)
					if w <= 0.0: continue
					if j >= pillar and t < planes[k] - 13.5: continue      # its side runs back
					t = lerpf(t, planes[k], w) + d[2]
					if arr[Mesh.ARRAY_NORMAL] != null: arr[Mesh.ARRAY_NORMAL][j] = (arr[Mesh.ARRAY_NORMAL][j] as Vector3).lerp((back.basis * (Vector3.BACK if north else Vector3.RIGHT)).normalized(), w * 0.9).normalized()
					if north: p.z = t
					else: p.x = t
					v[j] = p
				var keep := PackedInt32Array()
				var more := []                    # new corners: [corner, corner, share]
				var count := v.size()
				var fresh := PackedVector2Array()
				for t in range(0, ix.size(), 3):
					var a := flat[ix[t]]
					var b := flat[ix[t + 1]]
					var c := flat[ix[t + 2]]
					if minf(a.x, minf(b.x, c.x)) > d[3] + d[8] or maxf(a.x, maxf(b.x, c.x)) < -d[3] - d[8] or minf(a.y, minf(b.y, c.y)) > d[4] + d[8] * 1.15 or maxf(a.y, maxf(b.y, c.y)) < -12.0:
						keep.append_array([ix[t], ix[t + 1], ix[t + 2]])
						continue
					var piece := [ix[t], ix[t + 1], ix[t + 2]]
					var outside := []
					for s in arch.size():        # what lies beyond one edge of the arch after the other stays
						var e0 := arch[s]
						var e1 := arch[(s + 1) % arch.size()]
						var o_ := []
						var i_ := []
						for u in piece.size():
							var ia: int = piece[u]
							var ib: int = piece[(u + 1) % piece.size()]
							var pa := flat[ia] if ia < count else fresh[ia - count]
							var pb := flat[ib] if ib < count else fresh[ib - count]
							var da := (e1 - e0).cross(pa - e0)      # > 0 = inside
							var db := (e1 - e0).cross(pb - e0)
							if da >= 0.0: i_.append(ia)
							else: o_.append(ia)
							if (da > 0.0 and db < 0.0) or (da < 0.0 and db > 0.0):
								var f := da / (da - db)
								more.append([ia, ib, f])
								fresh.append(pa.lerp(pb, f))
								i_.append(count + more.size() - 1)
								o_.append(count + more.size() - 1)
						if o_.size() > 2: outside.append(o_)
						piece = i_
						if piece.size() < 3: break
					if piece.size() < 3:             # never touched the opening: whole
						keep.append_array([ix[t], ix[t + 1], ix[t + 2]])
						continue
					for o in outside: for u in range(1, o.size() - 1): keep.append_array([o[0], o[u], o[u + 1]])
				ix = keep
				if not more.is_empty(): v = _grow(arr, v, more)
				_shade(soft, v, ix, d, north, back)
			if ix.is_empty(): ix = PackedInt32Array([0, 0, 0])
		if here[0][6] == 161:                # under the path to 159: the rock leans back to its edge and ends there, it is no post up to the roof
			for j in v.size():
				var p := v[j]
				if p.y > 62.0: p.x = maxf(p.x, 288.5)
				if p.y > 60.0: p = Vector3(p.x, minf(p.y, 143.0), maxf(p.z - minf((p.y - 60.0) / 84.0, 1.0) * 44.0, minf(p.z, 176.0)))
				v[j] = p
		arr[Mesh.ARRAY_VERTEX] = back * v
		arr[Mesh.ARRAY_INDEX] = ix
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		out.surface_set_material(out.get_surface_count() - 1, mesh.surface_get_material(i))
	var st := SurfaceTool.new()            # the short way behind it: the same rock all round, lost in the dark
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var end_ := SurfaceTool.new()
	end_.begin(Mesh.PRIMITIVE_TRIANGLES)
	var any_ := false
	for k in here.size():
		if planes[k] == INF: continue
		any_ = true
		var d: Array = here[k]
		var arch := outline(d[3], d[4], d[5])
		var wide := outline(d[3] + d[8], d[4] + d[8] * 1.15, d[5])
		var face: float = planes[k] + d[2]
		var front: float = face - d[8]
		var rough := FastNoiseLite.new()
		rough.seed = 3 + int(d[0])
		rough.frequency = 0.045
		var place := func(u: Vector2, t: float) -> Vector3: return Vector3(d[0] + u.x, d[1] + u.y, t) if north else Vector3(t, d[1] + u.y, d[0] + u.x)
		var rings := []                    # from the wall round the lip and on into the way: [share of the outer outline, depth, dark]
		for z in 6:
			var turn := PI / 2.0 * z / 5.0
			rings.append([1.0 - sin(turn), face - d[8] * (1.0 - cos(turn)), 0.12 + 0.20 * z / 5.0])
		for z in range(1, 9): rings.append([0.0, front - DEEPER * z / 8.0, lerpf(0.32, 1.0, smoothstep(0.0, 0.62 if d[3] > 12.0 else 0.38, z / 8.0))])
		var cols := []                     # round the outline: [inner, outer, length so far]
		var long := 0.0
		for s in arch.size() - 1:
			var parts := maxi(1, int(arch[s].distance_to(arch[s + 1]) / 4.0))
			for u in parts:
				var p := arch[s].lerp(arch[s + 1], float(u) / parts)
				if not cols.is_empty(): long += p.distance_to(cols[-1][0])
				cols.append([p, wide[s].lerp(wide[s + 1], float(u) / parts), long])
		for c in cols:                     # it stands on the floor
			c[0].y = maxf(c[0].y, -1.5)
			c[1].y = maxf(c[1].y, -1.5)
		cols.append([arch[arch.size() - 1], wide[wide.size() - 1], long + arch[arch.size() - 1].distance_to(cols[-1][0])])
		cols[-1][0].y = -1.5
		cols[-1][1].y = -1.5
		var grid := []
		var way_ := 0.0
		for z in rings.size():
			if z > 0: way_ += Vector2((rings[z][0] - rings[z - 1][0]) * d[8], rings[z][1] - rings[z - 1][1]).length()
			var row := []
			for c in cols:
				var p: Vector2 = c[0].lerp(c[1], rings[z][0])
				var inside: float = clampf((front + d[8] * 0.6 - rings[z][1]) / 10.0, 0.0, 1.0)      # not turned on a lathe: swells and hollows
				var by := 1.0 + inside * (0.05 + rough.get_noise_2d(c[2] * 1.3, rings[z][1] * 1.3) * 0.22)
				row.append([place.call(Vector2(p.x * by, p.y * by if p.y > 0.0 else p.y), rings[z][1]), Vector2(c[2], way_) * scale_, rings[z][2]])
			grid.append(row)
		for z in rings.size() - 1:
			for c in cols.size() - 1:
				var l := [grid[z][c], grid[z + 1][c], grid[z][c + 1], grid[z + 1][c + 1]]
				for o in ([0, 1, 2, 1, 3, 2] if north else [0, 2, 1, 1, 2, 3]):
					st.set_smooth_group(0)
					st.set_uv(l[o][1])
					st.add_vertex(back * l[o][0])
					soft.set_uv(Vector2.ZERO)
					soft.set_uv2(Vector2.ZERO)
					soft.set_color(Color(0, 0, l[o][2]))
					soft.add_vertex(back * l[o][0])
		if d[7] != 0.0:
			var a0: float = d[7] * (d[10] - 5.0)
			var a1: float = d[7] * (d[3] + d[8] + 1.0)
			var l := [Vector2(a0, -0.5), Vector2(a1, -0.5), Vector2(a1, -14.0), Vector2(a0, -14.0)]
			var top_ := [place.call(l[0], face - 0.6), place.call(l[1], face - 0.6), place.call(l[1], front - DEEPER), place.call(l[0], front - DEEPER)]
			var front_ := [place.call(l[0], face - 0.6), place.call(l[1], face - 0.6), place.call(l[2], face - 0.6), place.call(l[3], face - 0.6)]
			for q in [[top_, Vector3.UP], [front_, Vector3.BACK if north else Vector3.RIGHT]]:
				var turned: bool = (q[0][2] - q[0][0]).cross(q[0][1] - q[0][0]).dot(q[1]) < 0.0
				for o in ([0, 2, 1, 0, 3, 2] if turned else [0, 1, 2, 0, 2, 3]):
					st.set_smooth_group(-1)
					var p: Vector3 = q[0][o]
					st.set_uv(Vector2(p.x + p.z, p.y if q[1] != Vector3.UP else p.x - p.z) * scale_)
					st.add_vertex(back * p)
		for z in 8:                          # its floor is lost in the dark in the same way, without a line
			for o in [0, 1, 2, 1, 3, 2]:
				var q := (z + (0 if o < 2 else 1)) / 8.0
				var a: float = d[3] * 1.16 * (1.0 if o in [1, 3] else -1.0)
				soft.set_uv(Vector2.ZERO)
				soft.set_uv2(Vector2.ZERO)
				soft.set_color(Color(0, 0, maxf(0.004, smoothstep(0.0, 0.72, q))))
				soft.add_vertex(back * place.call(Vector2(a, 0.8), front - DEEPER * q))
		for s in range(1, arch.size() - 1):  # and black at its end
			for u in [arch[0], arch[s], arch[s + 1]]: end_.add_vertex(back * place.call(u * 1.3, front - DEEPER + 0.3))
	if any_:
		st.index()
		st.generate_normals()
		st.generate_tangents()
		st.commit(out)
		out.surface_set_material(out.get_surface_count() - 1, stone)
		end_.commit(out)
		out.surface_set_material(out.get_surface_count() - 1, _jamb())
		soft.commit(out)
		out.surface_set_material(out.get_surface_count() - 1, _dusk())
	return out

static func _grow(arr: Array, v: PackedVector3Array, more: Array) -> PackedVector3Array:
	var was := v.size()
	for kind in [Mesh.ARRAY_NORMAL, Mesh.ARRAY_TANGENT, Mesh.ARRAY_COLOR, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_TEX_UV2]:
		if arr[kind] == null: continue
		var l = arr[kind]
		var each: int = 4 if kind == Mesh.ARRAY_TANGENT else 1
		for q in more:
			for u in each: l.append(lerp(l[q[0] * each + u], l[q[1] * each + u], q[2]) if not (each == 4 and u == 3) else l[q[0] * each + u])
		arr[kind] = l
	for q in more: v.append(v[q[0]].lerp(v[q[1]], q[2]))
	assert(v.size() == was + more.size())
	return v

static func _dark(m: Material) -> bool: return m != null and (m.resource_name in ["nole_dark", "cave_dark", "mir_dark", "passage_dark"] or m.resource_name.contains("void"))      # th_dark is a wall
static var jamb: StandardMaterial3D
static func _jamb() -> Material:
	if jamb == null:
		jamb = StandardMaterial3D.new()
		jamb.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		jamb.albedo_color = Color.BLACK
		jamb.cull_mode = BaseMaterial3D.CULL_DISABLED
		jamb.resource_name = "hole_jamb"
	return jamb

static func _shade(soft: SurfaceTool, v: PackedVector3Array, ix: PackedInt32Array, d: Array, north: bool, back: Transform3D) -> void:      # the same faces of the rock once more, as a veil of dark
	for t in range(0, ix.size(), 3):
		var near := false
		for o in 3:
			var p := v[ix[t + o]]
			var q := Vector2((p.x if north else p.z) - d[0], p.y - d[1])
			if absf((p.z if north else p.x) - d[2]) < 44.0 and q.y > -12.0 and q.y < d[4] + SOFT * 1.5 and _beyond(q, d[3], d[4], d[5]) < SOFT * 1.3: near = true
		if not near: continue
		for o in 3:
			var p := v[ix[t + o]]
			soft.set_uv(Vector2((p.x if north else p.z) - d[0], p.y - d[1]))
			soft.set_uv2(Vector2(d[3], d[4] + (1000.0 if d[5] else 0.0)))
			soft.set_color(Color(0, 1, 0))
			soft.add_vertex(back * p)

const DUSK := """
shader_type spatial;
render_mode unshaded, shadows_disabled, depth_draw_never, cull_disabled;
varying float ahead;
varying float face;
varying float set;
void vertex() { set = COLOR.b; ahead = COLOR.r * 32.0; face = COLOR.g; }
float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h21(i), h21(i + vec2(1.0, 0.0)), f.x), mix(h21(i + vec2(0.0, 1.0)), h21(i + vec2(1.0, 1.0)), f.x), f.y); }
void fragment() {
	float half_ = UV2.x;
	bool square = UV2.y > 500.0;
	float top = square ? UV2.y - 1000.0 : UV2.y;
	vec2 p = UV;
	float o;
	if (square) { o = length(max(vec2(abs(p.x) - half_, p.y - top), 0.0)); }
	else {
		float foot = top - half_ * 1.15;
		o = p.y < foot ? abs(p.x) - half_ : length(vec2(p.x, (p.y - foot) / 1.15)) - half_;
	}
	o = length(vec2(max(o, 0.0), ahead));
	o += (noise(p * 0.22) - 0.5) * 2.0 * smoothstep(0.0, 6.0, o);
	ALBEDO = vec3(0.0);
	if (set > 0.0) { ALPHA = set; }
	else { ALPHA = face > 0.5 ? 0.26 * (1.0 - smoothstep(0.0, SOFT * 1.8, o)) : 1.0 - smoothstep(0.0, SOFT, o); }
}
"""
static var dusk: ShaderMaterial
static func _dusk() -> Material:
	if dusk == null:
		dusk = ShaderMaterial.new()
		dusk.shader = Shader.new()
		dusk.shader.code = DUSK.replace("SOFT", "%.1f" % SOFT)
		dusk.resource_name = "hole_dusk"
	return dusk

static func _strip(arr: Array, v: PackedVector3Array, ix: PackedInt32Array, d: Array, plane: float, way: float, side_: float, top: float, north: bool, scale_: float, back: Transform3D) -> PackedVector3Array:      # the end of the wall beside the opening: a solid pillar of rock with a side of its own, down beside the block of the floor (user 2026-12-30: a thin strip that hung in the air was not clean)
	var rough := FastNoiseLite.new()
	rough.seed = 11 + int(d[0])
	rough.noise_type = FastNoiseLite.TYPE_CELLULAR
	rough.cellular_return_type = FastNoiseLite.RETURN_DISTANCE
	rough.frequency = 0.04
	var was := v.size()
	var end: float = d[3] + side_
	const ROUND := 6.0
	const BACK := 48.0
	var line := []                         # seen from above: along the wall, round the corner, back along its end: [along, depth, outwards, length]
	var long := -3.0
	var n_ := int(ceil((end - ROUND + 3.0) / 3.0))
	for c in n_ + 1: line.append([lerpf(-3.0, end - ROUND, float(c) / n_), 0.0, Vector2(0, 1), 0.0])
	for c in range(1, 5):
		var a := PI / 2.0 * c / 4.0
		line.append([end - ROUND + sin(a) * ROUND, -ROUND * (1.0 - cos(a)), Vector2(sin(a), cos(a)), 0.0])
	for c in range(1, 13): line.append([end, -ROUND - (BACK - ROUND) * c / 12.0, Vector2(1, 0), 0.0])
	for c in line.size():
		if c > 0: long += Vector2(line[c][0] - line[c - 1][0], line[c][1] - line[c - 1][1]).length()
		line[c][3] = long
	var ups := []
	var y: float = d[1] - (26.0 if d[6] == 281 else 200.0)      # 281: below the platform one walks
	while y < top:
		ups.append(y)
		y += 4.0 if y > d[1] - 16.0 else 8.0
	ups.append(top)
	var at := func(q: Array, y_: float) -> Vector3:      # along, up, depth
		var o: float = (rough.get_noise_2d(q[3], y_) * -7.0 - 5.0) * smoothstep(0.0, 8.0, q[0])
		return Vector3(q[0] + q[2].x * o, y_, q[1] + q[2].y * o)
	for y_ in ups:
		for c in line.size():
			var p: Vector3 = at.call(line[c], y_)
			var along: Vector3 = at.call(line[mini(c + 1, line.size() - 1)], y_) - at.call(line[maxi(c - 1, 0)], y_)
			var up: Vector3 = at.call(line[c], y_ + 2.0) - at.call(line[c], y_ - 2.0)
			var n := along.cross(up).normalized()
			n = Vector3(n.x * way, n.y, n.z)
			var t: float = d[2] + plane + p.z
			v.append(Vector3(d[0] + p.x * way, y_, t) if north else Vector3(t, y_, d[0] + p.x * way))
			var g_ := Vector3(line[c][2].y * way, 0, -line[c][2].x)      # runs along the outline
			if arr[Mesh.ARRAY_NORMAL] != null: arr[Mesh.ARRAY_NORMAL].append((back.basis * (n if north else Vector3(n.z, n.y, n.x))).normalized())
			if arr[Mesh.ARRAY_TANGENT] != null: arr[Mesh.ARRAY_TANGENT].append_array([g_.x, 0.0, g_.z, way] if north else [g_.z, 0.0, g_.x, -way])
			if arr[Mesh.ARRAY_COLOR] != null: arr[Mesh.ARRAY_COLOR].append(Color.WHITE)
			if arr[Mesh.ARRAY_TEX_UV] != null: arr[Mesh.ARRAY_TEX_UV].append(Vector2(line[c][3], -y_) * scale_)
			if arr[Mesh.ARRAY_TEX_UV2] != null: arr[Mesh.ARRAY_TEX_UV2].append(Vector2.ZERO)
	var wide := line.size()
	for r in ups.size() - 1:
		for c in wide - 1:
			var q := was + r * wide + c
			var l := [q, q + wide, q + wide + 1, q, q + wide + 1, q + 1]      # clockwise as Godot wants it, seen from the room
			if (way < 0.0) != (not north): l.reverse()
			ix.append_array(l)
	return v


# The wall that runs up to a door from the side bulged before the opening (144): beside the way it is as straight as drawn.
static func _clear_way(n: Node3D, room: int, part: String, exits: Array, tops: Dictionary) -> void:
	var other := "W" if part[4] == "N" else "N"
	var north := other == "N"
	var doors := doors_of(room, exits, other, "", tops).filter(func(d): return d[9].has(-1.0))
	if doors.is_empty(): return
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		var rel := Transform3D.IDENTITY
		var k: Node = m
		while k != n and k is Node3D:
			rel = (k as Node3D).transform * rel
			k = k.get_parent()
		var back := rel.affine_inverse()
		var out := ArrayMesh.new()
		var moved := false
		for i in m.mesh.get_surface_count():
			var arr: Array = m.mesh.surface_get_arrays(i)
			var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			for j in v.size():
				var p := rel * v[j]
				for d in doors:
					var a: float = (p.x if north else p.z) - d[0]
					var t: float = (p.z if north else p.x) - d[2]
					var edge: float = -d[10] - 0.5
					if a < edge or a > 0.0 or t > 46.0 or t < -60.0 or p.y < d[1] - 6.0 or p.y > d[1] + d[4] + 40.0: continue
					var w := (1.0 - smoothstep(18.0, 46.0, t)) * (1.0 - smoothstep(d[1] + d[4] + 6.0, d[1] + d[4] + 40.0, p.y))
					a = d[0] + lerpf(a, edge + (a - edge) * 0.12, w)
					p = Vector3(a, p.y, p.z) if north else Vector3(p.x, p.y, a)
					v[j] = back * p
					moved = true
			arr[Mesh.ARRAY_VERTEX] = v
			out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
			out.surface_set_material(out.get_surface_count() - 1, m.mesh.surface_get_material(i))
		if moved: m.mesh = out

# ---- rooms without models of their walls (mines, labyrinth, Kazalt, cave of Gumi): the rock of cavern.gd was slit open over each door up to its top; as drawn the wall goes on over a round opening (user 2026-12-30) ----
static func fill(cave, e: Dictionary, stuff: Material, shut := false) -> MeshInstance3D:      # shut = no opening at all: behind the doors of the houses
	var g = cave.g
	var north: bool = str(e.side) == "N"
	var tops := {}
	for c in g.data.cells: tops[Vector2i(int(c[0]), int(c[1]))] = float(c[2]) * 16.0
	var raw: Array = g.data.exits.filter(func(q): return str(q.side) == str(e.side) and int(q.to) == int(e.to) and int(q.stairs) == 0 and absf(float(q.z) - float(e.z)) < 1.0 and q.has("cells") and not q.cells.is_empty())
	raw = doors_of(-1, raw, str(e.side), "", tops).filter(func(d): return absf(d[0] - e.at[0 if north else 1]) < 12.0)
	if raw.is_empty(): return null
	var d: Array = raw[0]
	d[5] = square(str(g.data.get("area", "")), int(g.number), int(e.to), false)
	var tall := func(a: float, t: float) -> float: return cave.rock_height(d[0] + a, d[2] + t) if north else cave.rock_height(d[2] + t, d[0] + a)
	var top := -1e9
	var alone := false
	var from: float = -d[10] - 7.0
	var to: float = d[10] + 7.0
	for way in [-1.0, 1.0]:                # as far as the slit is open: up to the first solid rock beside it (it is often wider than the door)
		var a: float = d[10] + 1.0
		var last: float = d[10] + 90.0
		while a < last and minf(tall.call(way * a, -10.0), tall.call(way * a, -16.0)) < d[1] + 56.0: a += 2.0
		if a >= last:                        # none: the drawn wall goes on beside the door (385), to the edge of the room at most
			var rim: float = (float(g.box[2]) if north else float(g.box[3])) - d[0] if way > 0.0 else d[0] - (float(g.box[0]) if north else float(g.box[1]))
			a = clampf(rim, d[10] + 26.0, d[10] + 48.0)      # at least so much that rock stands beside the rim (375 471)
			alone = true
		else:
			top = maxf(top, tall.call(way * (a + 8.0), -14.0))
			a += 18.0
		if way < 0.0: from = -a
		else: to = a
	top = maxf(top, d[1] + 84.0)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var cols := int(ceil((to - from) / 3.0))
	var low: float = d[1] - (170.0 if alone else 14.0)
	var rows := int(ceil((top + 0.5 - low) / 4.0))
	for r in rows + 1:
		for c in cols + 1:
			var a: float = d[0] + lerpf(from, to, float(c) / cols)
			var y: float = lerpf(low, top + 0.5, float(r) / rows)
			var t: float = d[2] - 0.6 - 9.0 * smoothstep(maxf(d[10] + 6.0, (to if a > d[0] else -from) - 12.0), to if a > d[0] else -from, absf(a - d[0]))      # its edges run back into the rock beside it
			st.set_uv(Vector2(a, -y) / 64.0)
			st.set_normal(Vector3.BACK if north else Vector3.RIGHT)
			st.add_vertex(Vector3(a, y, t) if north else Vector3(t, y, a))
	for r in rows:
		for c in cols:
			var q := r * (cols + 1) + c
			var l := [q, q + cols + 1, q + cols + 2, q, q + cols + 2, q + 1]
			if not north: l.reverse()
			for o in l: st.add_index(o)
	st.set_material(stuff)
	st.generate_tangents()
	var m := MeshInstance3D.new()
	m.mesh = st.commit() if shut else _cut(st.commit(), Transform3D.IDENTITY, [d], north, true)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	cave.root.add_child(m)
	m.position = g._at(0, 0, 0)
	return m

# a door in the side of a block in the middle of a room: a dark round opening on its face, softly lost in the stone; slab = the closed metal doors of the houses of Kazalt
# the form of a door as drawn (every one looked at in the pictures of the original, 2026-12-30; user: 'hier sind alles eckige Tueren' = the labyrinth)
const NARROW := {251: [253], 264: [266], 737: [738, 749]}      # mines and Kazalt: these are square, all others there round
static func square(area: String, room: int, to: int, block: bool) -> bool:
	if area == "labyrinth": return true
	if area in ["mine", "klein", "kazalt"]: return to in NARROW.get(room, [])
	return block and room != 193           # doors in blocks of masonry; 193: rock

static func painted(cave, e: Dictionary, line: float, slab := false) -> void:
	var g = cave.g
	var north: bool = str(e.side) == "N"
	var mid: float = e.at[0 if north else 1]
	var half := 8.0 if slab else 15.0 if (e.zone[2] if north else e.zone[3]) > 20.0 else 9.0
	var top := 45.5 if slab else 42.0
	var corner: float = 1000.0 if not slab and square(str(g.data.get("area", "")), int(g.number), int(e.to), true) else 0.0
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var w := half + (3.0 if slab else SOFT)
	var h := top + (3.0 if slab else SOFT)
	for q in [Vector2(-w, 0), Vector2(w, 0), Vector2(w, h), Vector2(-w, 0), Vector2(w, h), Vector2(-w, h)]:
		st.set_uv(q)
		st.set_uv2(Vector2(half, top + corner))
		st.set_color(Color(0, 0, 0))
		st.add_vertex(Vector3(mid + q.x, float(e.z) + q.y, line + 0.9) if north else Vector3(line + 0.9, float(e.z) + q.y, mid + q.x))
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	m.material_override = _dusk()
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	cave.root.add_child(m)
	m.position = g._at(0, 0, 0)
	if not slab: return
	var door: Node3D = g._model(g.assets_base, {"file": "kazalt_door/Door_Kazalt_%s.glb" % ("N" if north else "W")})      # recipes/kazalt_door.py
	if door == null: return
	cave.root.add_child(door)
	door.position = g._at(mid, line + 1.0, float(e.z)) if north else g._at(line + 1.0, mid, float(e.z))
	door.rotation_degrees.y = 0.0 if north else 90.0

# ---- walls no higher than drawn ----------------------------------------------------------------------------------------------------------------------------------------------------------
# rooms whose steps in the corner lead up over the wall (an arrow in the drawing): it ends at the top step, black above; our models went on 56 higher for an opening the original has not
const TOPS := {291: 113.0, 299: 113.0, 309: 113.0, 324: 113.0, 343: 113.0, 353: 113.0}
# cave of Destel: walls between the floors stood before the way behind them (271: he was not to be seen at all).  In the view of the original a wall may reach just so high that every cell behind it is seen (lktest/kuppeltreppe/zungen/verdeckt2.py)
const BEFORE := [271, 274, 287, 288, 289]      # not 276 281: their pieces hang between the floors as drawn
const NEVER := {281: ["WallW2"], 288: ["WallN4"]}      # pieces that stood free in the room; the drawing has none there
# a stair up at the back walls: the wall ends at its top step, no door up there, black above (every picture of the original; user 2026-12-30: 'man geht ja die Treppe hoch')
static func top_of(room: int, exits: Array) -> float:
	var h: float = TOPS.get(room, 0.0)
	for e in exits: if int(e.stairs) > 0 and str(e.side) in ["N", "W"] and not e.get("pad", false): h = maxf(h, float(e.z) + 1.0)
	return h
static func lower(n: Node3D, room: int, part: String, cells: Array, exits: Array) -> void:
	var most := top_of(room, exits)
	if part in NEVER.get(room, []):
		for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false): m.mesh = ArrayMesh.new()
		return
	if most == 0.0 and not room in BEFORE: return
	var north := part[4] == "N"
	var tops := {}
	for c in cells: tops[Vector2i(int(c[0]), int(c[1]))] = float(c[2]) * 16.0
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		var rel := Transform3D.IDENTITY
		var k: Node = m
		while k != n and k is Node3D:
			rel = (k as Node3D).transform * rel
			k = k.get_parent()
		var back := rel.affine_inverse()
		var box: AABB = rel * m.mesh.get_aabb()
		var plane := int(round(((box.position.z + box.end.z) if north else (box.position.x + box.end.x)) / 32.0))
		var h: float = most if most > 0.0 else 9999.0      # one height for the whole piece
		if room in BEFORE:
			for col in range(floori((box.position.x if north else box.position.z) / 16.0), floori((box.end.x if north else box.end.z) / 16.0) + 1):
				for q in range(1, 46):
					var c := Vector2i(col - q, plane - q) if north else Vector2i(plane - q, col - q)
					if tops.has(c) and tops[c] < 230.0: h = minf(h, tops[c] + 16.0 * q)
		h += 2.0
		if h > box.end.y: continue
		var out := ArrayMesh.new()
		for i in m.mesh.get_surface_count():
			var arr: Array = m.mesh.surface_get_arrays(i)
			var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			for j in v.size():
				var p := rel * v[j]
				if p.y > h: v[j] = back * Vector3(p.x, h + minf((p.y - h) * 0.03, 3.0), p.z)
			arr[Mesh.ARRAY_VERTEX] = v
			out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
			out.surface_set_material(out.get_surface_count() - 1, m.mesh.surface_get_material(i))
		m.mesh = out

# the rings of stones round the two openings in blocks of masonry (180 283) that belonged to the floor model: built arches are gone everywhere
const RINGS := {180: AABB(Vector3(413.5, 3.0, 261.0), Vector3(11.0, 48.0, 53.0)), 283: AABB(Vector3(254.0, 35.5, 208.0), Vector3(11.0, 48.0, 63.0))}
static func no_ring(n: Node3D, room: int) -> void:
	if not RINGS.has(room): return
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		var out := ArrayMesh.new()
		for i in m.mesh.get_surface_count():
			var arr: Array = m.mesh.surface_get_arrays(i)
			var mat := m.mesh.surface_get_material(i)
			if mat != null and mat.resource_name.begins_with("cave_bare"):
				var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
				var ix: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
				var keep := PackedInt32Array()
				for t in range(0, ix.size(), 3):
					if not RINGS[room].has_point((v[ix[t]] + v[ix[t + 1]] + v[ix[t + 2]]) / 3.0): keep.append_array([ix[t], ix[t + 1], ix[t + 2]])
				arr[Mesh.ARRAY_INDEX] = keep if not keep.is_empty() else PackedInt32Array([0, 0, 0])
			out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
			out.surface_set_material(out.get_surface_count() - 1, mat)
		m.mesh = out

# ---- the tunnels of Helga (786 .. 802) have no cavern.gd: their tongues of floor before the ways in the south and east, two cells long as everywhere ----
static func tongues(g, floor_: Node3D) -> void:
	var top: Material = null
	var side: Material = null
	for m: MeshInstance3D in floor_.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var mat := m.get_active_material(i)
			if mat == null: continue
			var name_: String = m.mesh.surface_get_material(i).resource_name if m.mesh.surface_get_material(i) != null else ""
			if name_ == "cave_plates": top = mat
			if name_ == "cave_crag": side = mat
	if top == null: return
	if side == null: side = top
	for e in g.data.exits:
		if int(e.stairs) != 0 or not str(e.side) in ["S", "E"] or e.get("pad", false) or not e.has("cells") or e.cells.is_empty(): continue
		var south: bool = str(e.side) == "S"
		var line: float = g.box[3] if south else g.box[2]
		var a0 := 1e9
		var a1 := -1e9
		for c in e.cells:
			a0 = minf(a0, float(c[0 if south else 1]) * 16.0)
			a1 = maxf(a1, float(c[0 if south else 1]) * 16.0 + 16.0)
		var z: float = float(e.z)
		var at := func(a: float, t: float, y: float) -> Vector3: return Vector3(a, y, line + t) if south else Vector3(line + t, y, a)
		var up := SurfaceTool.new()
		var down := SurfaceTool.new()
		for st in [up, down]: st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var faces := [[up, [at.call(a0, -1.0, z + 0.3), at.call(a1, -1.0, z + 0.3), at.call(a1, 32.0, z + 0.3), at.call(a0, 32.0, z + 0.3)], Vector3.UP],
			[down, [at.call(a0, 32.0, z + 0.3), at.call(a1, 32.0, z + 0.3), at.call(a1, 32.0, z - 210.0), at.call(a0, 32.0, z - 210.0)], Vector3.BACK if south else Vector3.RIGHT],
			[down, [at.call(a0, -1.0, z + 0.3), at.call(a0, 32.0, z + 0.3), at.call(a0, 32.0, z - 210.0), at.call(a0, -1.0, z - 210.0)], Vector3.LEFT if south else Vector3.FORWARD],
			[down, [at.call(a1, -1.0, z + 0.3), at.call(a1, 32.0, z + 0.3), at.call(a1, 32.0, z - 210.0), at.call(a1, -1.0, z - 210.0)], Vector3.RIGHT if south else Vector3.BACK]]
		for f in faces:
			var q: Array = f[1]
			var turned: bool = (q[2] - q[0]).cross(q[1] - q[0]).dot(f[2]) < 0.0
			for o in ([0, 2, 1, 0, 3, 2] if turned else [0, 1, 2, 0, 2, 3]):
				var p: Vector3 = q[o]
				f[0].set_normal(f[2])
				f[0].set_uv((Vector2(p.x, p.z) if f[2] == Vector3.UP else Vector2(p.x + p.z, -p.y)) / 96.0)
				f[0].add_vertex(p)
		for k in 2:
			var st: SurfaceTool = [up, down][k]
			st.generate_tangents()
			var n := MeshInstance3D.new()
			n.mesh = st.commit()
			n.mesh.surface_set_material(0, [top, side][k])
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			g.world.add_child(n)
			n.position = g._at(0, 0, 0)
