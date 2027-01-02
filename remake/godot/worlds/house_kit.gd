extends RefCounted
# HOUSES OF ANY SIZE for own worlds (2027-01-02, user: "dass ich die Hausart einfach beliebig aufziehen kann", as the tab Houses of the classic room editor): the log house of Massan, the hut of Destel, the town house of Mercator.
# Measures, courses and materials are those of the approved models (recipes/massan_homes.py, destel_things.py, town_houses.py); walls and roof are made here for the size, doors, windows, signs and posts come from house_kit/House_Kit.glb
# (recipes/house_kit.py).  In a world such a house is a thing like every other; its file name says what it is, so undo, saving, copies and the meshes need nothing new:
#   house/town/6x5x2/plain.glb              6 cells wide (west - east), 5 deep, 2 storeys: walls and roof
#   house/log/5x5x1/E2.0r,S2.0d.glb         with what he set: wall, cell of the wall (from west / north), storey, d door, windows w (town) r (round, log house) b (Destel), signs j s f (jug, swords, flask)
# Every window goes into every house.  Nothing comes by itself, neither door nor windows (user 2027-01-02: "die Fenster muessten auch als Fenster drin sein und nicht fix", "die Tuer sollte man auch setzen muessen, nicht automatisch drin").
# Its zero = the middle of its ground; it is never turned and never scaled.
const KIT := "house_kit/House_Kit.glb"
const LEAST := 4                         # cells
const MOST := 20
const FLOORS := 3
const KINDS := {"log": {"name": "Log house", "high": 32.0, "in": 3.0, "door": 14.2, "sign": 8.2}, "destel": {"name": "Hut of Destel", "high": 29.6, "in": 3.0, "door": 16.0, "sign": 8.2},
	"town": {"name": "Town house", "high": 48.0, "in": 0.0, "door": 8.2, "sign": 6.5}}      # a storey; walls so far inside the cells; half the width of its door and of a sign with their frames
const WINDOWS := {"w": [8.2, -6.5, 6.5, 22.0, 38.0], "r": [9.5, -6.4, 6.4, 20.1, 32.9], "b": [8.0, -6.75, 6.75, 15.0, 42.0]}      # half its width with the frame; the hole in the wall
const SIDES := {"S": [Vector3(0, 0, 1), Vector3(1, 0, 0), 0.0], "E": [Vector3(1, 0, 0), Vector3(0, 0, 1), 90.0], "N": [Vector3(0, 0, -1), Vector3(1, 0, 0), 180.0], "W": [Vector3(-1, 0, 0), Vector3(0, 0, 1), 270.0]}      # outwards, along, turn of its parts
const PARTS := {"house_part/Door.glb": "d", "house_part/Window.glb": "w", "house_part/Window_Round.glb": "r", "house_part/Window_Destel.glb": "b", "house_part/Sign_Inn.glb": "j", "house_part/Sign_Weapons.glb": "s", "house_part/Sign_Goods.glb": "f"}      # cards
const PIECE := {"d": "Door", "w": "Town_Window", "r": "Log_Window", "b": "Destel_Window", "j": "Sign_jug", "s": "Sign_swords", "f": "Sign_flask"}

# ---- what the name says --------------------------------------------------------------------------------------------------------------------------------------------------------
static func is_house(f: String) -> bool: return f.begins_with("house/")
static var read_ := {}
static func read(f: String) -> Dictionary:      # {} = no such house
	if read_.has(f): return read_[f]
	var q := f.trim_suffix(".glb").split("/")
	var size := q[2].split("x") if q.size() == 4 else PackedStringArray()
	if q.size() != 4 or q[0] != "house" or not KINDS.has(q[1]) or size.size() != 3: return {}
	var h := {"kind": q[1], "w": clampi(int(size[0]), LEAST, MOST), "d": clampi(int(size[1]), LEAST, MOST), "h": clampi(int(size[2]), 1, FLOORS), "parts": {}}
	for s in q[3].split(",", false):
		var side := s.left(1)
		var nums := s.substr(1, s.length() - 2).split(".")
		if not SIDES.has(side) or nums.size() != 2 or not PIECE.has(s.right(1)): continue
		var key := "%s%d.%d" % [side, int(nums[0]), int(nums[1])]
		if not h.parts.has(key) and why_not(h, side, int(nums[0]), int(nums[1]), s.right(1)) == "": h.parts[key] = s.right(1)
	if read_.size() > 400: read_.clear()
	read_[f] = h
	return h
static func file_of(h: Dictionary) -> String:
	var l := []
	for k in h.parts: l.append(k + h.parts[k])
	l.sort()
	return "house/%s/%dx%dx%d/%s.glb" % [h.kind, h.w, h.d, h.h, ",".join(l) if not l.is_empty() else "plain"]
static func sized(f: String, w: int, d: int, h: int) -> String:      # the same house in another size: what does not fit any more goes
	var q := read(f).duplicate(true)
	q.w = clampi(w, LEAST, MOST)
	q.d = clampi(d, LEAST, MOST)
	q.h = clampi(h, 1, FLOORS)
	return file_of(read(file_of(q)))
static func cells(h: Dictionary, side: String) -> int: return h.w if side in ["S", "N"] else h.d
static func along(h: Dictionary, side: String, n: int) -> float: return -8.0 * cells(h, side) + 8.0 + 16.0 * n      # the middle of this cell of the wall
static func why_not(h: Dictionary, side: String, n: int, floor_: int, what: String) -> String:      # "" = it fits there
	if floor_ < 0 or floor_ >= h.h: return "The house is not that high"
	if what == "d" and floor_ > 0: return "A door only on the ground"
	var edge := 0 if h.kind == "town" and _wide(h, what) < 9.0 else 1
	if n < edge or n >= cells(h, side) - edge: return "Too close to the corner"
	for key in h.parts:
		if not key.begins_with(side) or int(key.get_slice(".", 1)) != floor_: continue
		var far := absi(int(key.substr(1).get_slice(".", 0)) - n)
		if far > 0 and far * 16.0 < _wide(h, h.parts[key]) + _wide(h, what) - 0.6: return "Too close to the door" if h.parts[key] == "d" else "Too close to the next one"
	return ""
static func _wide(h: Dictionary, what: String) -> float: return WINDOWS[what][0] if WINDOWS.has(what) else KINDS[h.kind]["door" if what == "d" else "sign"]
static func eave(h: Dictionary) -> float: return 48.0 * h.h if h.kind == "town" else 50.0 + KINDS[h.kind].high * (h.h - 1)
static func box(f: String) -> AABB:      # what it stands on, without the eaves
	var h := read(f)
	if h.is_empty(): return AABB(Vector3(-6, 0, -6), Vector3(12, 16, 12))      # a name that says nothing (a damaged file)
	return AABB(Vector3(-8.0 * h.w, 0, -8.0 * h.d), Vector3(16.0 * h.w, eave(h) + 20.0, 16.0 * h.d))
static func doors(f: String) -> Array:      # [[middle of the cell before it, the way out, "S2.0"], ..] in units from its zero
	var h := read(f)
	var l := []
	for key in h.get("parts", {}):
		if h.parts[key] != "d": continue
		var s: Array = SIDES[key.left(1)]
		var p: Vector3 = s[1] * along(h, key.left(1), int(key.substr(1).get_slice(".", 0))) + s[0] * (8.0 * (h.d if key.left(1) in ["S", "N"] else h.w) + 8.0)
		l.append([Vector2(p.x, p.z), Vector2(s[0].x, s[0].z), key])
	l.sort_custom(func(a, b): return a[2] < b[2])
	return l
static func wall_at(h: Dictionary, p: Vector2, seen: Vector2) -> Array:      # [wall, cell of it] nearest to a place (units from its zero), [] = more than a cell away or deep inside; seen = where the lens stands: at a corner the wall one sees
	var half := Vector2(8.0 * h.w, 8.0 * h.d)
	if absf(p.x) > half.x + 16.0 or absf(p.y) > half.y + 16.0: return []
	var best := []
	var least := 20.0
	for side in SIDES:
		var s: Array = SIDES[side]
		var out := Vector2(s[0].x, s[0].z)
		var far := absf(p.dot(out) - half.dot(out.abs()))
		var a := p.dot(Vector2(s[1].x, s[1].z))
		if absf(a) > half.dot(Vector2(s[1].x, s[1].z)): continue
		if out.dot(seen) < 0.0: far += 9.0
		if far < least:
			least = far
			best = [side, clampi(floori((a + 8.0 * cells(h, side)) / 16.0), 0, cells(h, side) - 1)]
	return best

# ---- the kit ------------------------------------------------------------------------------------------------------------------------------------------------------------------
static var kit_ := {}                    # name -> mesh; "m:" + name -> material; "a:" + name -> [[material, points, normals, uv, corners], ..]
static func _kit(g: Node) -> Dictionary:
	if not kit_.is_empty(): return kit_
	var n: Node3D = g._model(g.assets_base, {"file": KIT})
	if n == null: return {}
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		var name := str(m.name)
		if name.begins_with("Mat_"): kit_["m:" + name.trim_prefix("Mat_")] = m.get_active_material(0)
		else:
			kit_[name] = m.mesh
			var l := []
			for s in m.mesh.get_surface_count():
				var a: Array = m.mesh.surface_get_arrays(s)
				l.append([m.mesh.surface_get_material(s), a[Mesh.ARRAY_VERTEX], a[Mesh.ARRAY_NORMAL], a[Mesh.ARRAY_TEX_UV], a[Mesh.ARRAY_INDEX]])
			kit_["a:" + name] = l
	n.queue_free()
	return kit_
class Cover:                              # what one material covers
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var u := PackedVector2Array()
	var i := PackedInt32Array()
var skins := {}                          # material -> Cover
var loose := []                          # rough: [mesh, where], hung beside each other instead of made one (a tenth of the time)
var kit := {}
var house := {}
var rough := false                       # while it is being drawn out: fewer points
static var ready_ := {}                  # made beforehand by prepare()
static func build(g: Node, f: String, rough_ := false) -> Node3D:
	if read(f).is_empty() or _kit(g).is_empty(): return null
	var me = load("res://worlds/house_kit.gd").new()
	var l: Array = ready_[f] if ready_.has(f) and not rough_ else me._shape(f, rough_)
	if not rough_: ready_.erase(f)
	var mesh := ArrayMesh.new()
	for q in l:
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, q[1])
		mesh.surface_set_material(mesh.get_surface_count() - 1, q[0])
	var m := MeshInstance3D.new()
	m.mesh = mesh
	var n := Node3D.new()
	n.add_child(m)
	for q in me.loose:
		var p := MeshInstance3D.new()
		p.mesh = q[0]
		p.transform = q[1]
		n.add_child(p)
	return n
static func prepare(g: Node, names: Array) -> void:      # many houses at once, on all cores (a world is opened): only numbers are reckoned here, nothing is asked of the graphics chip
	names = names.filter(func(f): return not read(f).is_empty())
	if names.size() < 3 or _kit(g).is_empty(): return
	var out := []
	out.resize(names.size())
	var houses := names.map(func(f): return read(f))
	var work := func(k: int) -> void:
		var me = load("res://worlds/house_kit.gd").new()
		out[k] = me._shape(names[k], false, houses[k])
	WorkerThreadPool.wait_for_group_task_completion(WorkerThreadPool.add_group_task(work, names.size()))
	ready_.clear()
	for k in names.size(): ready_[names[k]] = out[k]
static func part(g: Node, kind: String, what: String) -> Node3D:      # for the cursor and the cards: its wall lies 0 behind the middle
	var n := Node3D.new()
	var m := MeshInstance3D.new()
	m.mesh = _kit(g).get(_piece(kind, what))
	n.add_child(m)
	return n
static func _piece(kind: String, what: String) -> String:
	if what in ["j", "s", "f"] and kind != "town": return "Destel_Sign_" + {"j": "jug", "s": "swords", "f": "bottle"}[what]
	if WINDOWS.has(what): return PIECE[what]
	return {"town": "Town_", "log": "Log_", "destel": "Destel_"}[kind] + PIECE[what]
func _shape(f: String, rough_: bool, h := {}) -> Array:      # [[material, arrays], ..]
	house = h if not h.is_empty() else read(f)
	kit = kit_
	rough = rough_
	match house.kind:
		"town": _town()
		"log": _log()
		"destel": _destel()
	for key in house.parts:
		var side: String = key.left(1)
		_hang(_piece(house.kind, house.parts[key]), _at(side, along(house, side, int(key.substr(1).get_slice(".", 0))), 0.0, KINDS[house.kind].high * int(key.get_slice(".", 1))), SIDES[side][2])
	var l := []
	for m in skins:
		var s: Cover = skins[m]
		if s.v.is_empty(): continue        # a material that was not needed after all
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = s.v
		a[Mesh.ARRAY_NORMAL] = s.n
		a[Mesh.ARRAY_TEX_UV] = s.u
		a[Mesh.ARRAY_INDEX] = s.i
		if not rough:
			var st := SurfaceTool.new()
			st.create_from_arrays(a)
			st.generate_tangents()
			a = st.commit_to_arrays()
		l.append([m, a])
	return l

# ---- shapes -----------------------------------------------------------------------------------------------------------------------------------------------------------------
func _half(side: String) -> float: return 8.0 * (house.d if side in ["S", "N"] else house.w) - KINDS[house.kind]["in"]      # middle of the house to this wall
func _long(side: String) -> float: return 8.0 * cells(house, side) - KINDS[house.kind]["in"]                                    # half its length
func _at(side: String, a: float, out: float, z: float) -> Vector3: return SIDES[side][1] * a + SIDES[side][0] * (_half(side) + out) + Vector3(0, z, 0)
func _skin(name: String) -> Cover:
	var m: Material = kit["m:" + name]
	if not skins.has(m): skins[m] = Cover.new()
	return skins[m]
func _hang(name: String, at: Vector3, turn: float) -> void:
	var to := Transform3D(Basis(Vector3.UP, deg_to_rad(turn)), at)
	if rough:
		loose.append([kit[name], to])
		return
	for q in kit["a:" + name]:
		if not skins.has(q[0]): skins[q[0]] = Cover.new()
		var s: Cover = skins[q[0]]
		var k := s.v.size()
		s.v.append_array(to * q[1])
		s.n.append_array(Transform3D(to.basis, Vector3.ZERO) * q[2])
		s.u.append_array(q[3])
		var l := PackedInt32Array()
		l.resize(q[4].size())
		for i in l.size(): l[i] = q[4][i] + k
		s.i.append_array(l)
func _quad(s: Cover, p: Array, n: Array, u: Array) -> void:      # four corners in a ring; it is seen from where its first normal points
	var k: int = s.v.size()
	for j in 4:
		s.v.append(p[j])
		s.n.append(n[j] if n.size() > 1 else n[0])
		s.u.append(Vector2(u[j].x, 1.0 - u[j].y))
	var c: Vector3 = (p[2] - p[0]).cross(p[3] - p[1])
	s.i.append_array([k, k + 2, k + 1, k, k + 3, k + 2] if c.dot(n[0]) > 0.0 else [k, k + 1, k + 2, k, k + 2, k + 3])
func _flat(s: Cover, p: Array, n: Vector3, u: Array) -> void: _quad(s, p, [n], u)
func _tube(s: Cover, way: Array, r: Array, seg: int, vlen: float, caps := "") -> void:      # round; caps = material of its two ends
	var first: int = s.v.size()
	var d := 0.0
	for i in way.size():
		var t: Vector3 = (way[mini(i + 1, way.size() - 1)] - way[maxi(i - 1, 0)]).normalized()
		var up := t.cross(Vector3.FORWARD if absf(t.y) > 0.9 else Vector3.UP).normalized()
		var si := t.cross(up)
		if i > 0: d += way[i].distance_to(way[i - 1])
		for k in seg + 1:
			var n := up * cos(TAU * k / seg) + si * sin(TAU * k / seg)
			s.v.append(way[i] + n * r[i])
			s.n.append(n)
			s.u.append(Vector2(float(k) / seg, 1.0 - d / vlen))
	for i in way.size() - 1:
		for k in seg:
			var a: int = first + i * (seg + 1) + k
			s.i.append_array([a, a + seg + 1, a + 1, a + 1, a + seg + 1, a + seg + 2])
	if caps == "": return
	var c := _skin(caps)
	for e in [0, way.size() - 1]:
		var t: Vector3 = (way[1] - way[0]).normalized() * (-1.0 if e == 0 else 1.0)
		var k0: int = c.v.size()
		for k in seg:
			c.v.append(s.v[first + e * (seg + 1) + k])
			c.n.append(t)
			c.u.append(Vector2(0.5 + 0.47 * cos(TAU * k / seg), 0.5 + 0.47 * sin(TAU * k / seg)))
		for k in range(1, seg - 1): c.i.append_array([k0, k0 + k, k0 + k + 1] if e == 0 else [k0, k0 + k + 1, k0 + k])
func _box(name: String, side: String, a0: float, a1: float, o0: float, o1: float, z0: float, z1: float, r: float, lengthwise := true, shift := 0.0) -> void:      # a board with broken edges; lengthwise = its grain runs along the wall
	var s := _skin(name)
	var b := [SIDES[side][1], SIDES[side][0], Vector3.UP]
	var mid := _at(side, (a0 + a1) / 2.0, (o0 + o1) / 2.0, (z0 + z1) / 2.0)
	var h := [(a1 - a0) / 2.0, (o1 - o0) / 2.0, (z1 - z0) / 2.0]
	r = minf(r, [h[0], h[1], h[2]].min() * 0.9)
	var p := func(c: Array) -> Vector3: return mid + b[0] * c[0] + b[1] * c[1] + b[2] * c[2]
	var uv := func(c: Array, k: int) -> Vector2:
		var g: float = c[0] if lengthwise else c[2]
		var q: float = c[1] + c[2] if lengthwise and k != 0 else c[0] + c[1] if not lengthwise else c[1]
		if k == 0 and lengthwise: g = c[2]
		if k == 2 and not lengthwise: g = c[1]
		return Vector2(q / 32.0 + shift, g / 32.0 + shift * 0.7)
	for k in 3:
		var i := (k + 1) % 3
		var j := (k + 2) % 3
		for e in [-1.0, 1.0]:
			var l := []
			for q in [[-1, -1], [1, -1], [1, 1], [-1, 1]]:
				var c := [0.0, 0.0, 0.0]
				c[k] = h[k] * e
				c[i] = (h[i] - r) * q[0]
				c[j] = (h[j] - r) * q[1]
				l.append(c)
			_flat(s, l.map(p), b[k] * e, l.map(func(c): return uv.call(c, k)))
		for e in [[-1.0, -1.0], [-1.0, 1.0], [1.0, -1.0], [1.0, 1.0]]:      # the broken edges along axis k, softly shaded
			var l := []
			for q in [[-1, 0], [1, 0], [1, 1], [-1, 1]]:
				var c := [0.0, 0.0, 0.0]
				c[k] = (h[k] - r) * q[0]
				c[i] = (h[i] - (0.0 if q[1] == 0 else r)) * e[0]
				c[j] = (h[j] - (r if q[1] == 0 else 0.0)) * e[1]
				l.append(c)
			var n0: Vector3 = b[i] * e[0]
			var n1: Vector3 = b[j] * e[1]
			var at: int = s.v.size()
			_flat(s, l.map(p), (n0 + n1).normalized(), l.map(func(c): return uv.call(c, i)))
			for q in 4: s.n[at + q] = (n0 if q < 2 else n1).lerp((n0 + n1).normalized(), 0.35).normalized()
func _grid(s: Cover, rows: Array, us: Array, vs: Array, from := 0, to := -1) -> void:      # closed rings, each going round against the clock seen from above, one after the other upwards / inwards
	if to < 0: to = rows.size() - 1
	var n: int = rows[0].size() - 1        # the last point is the first again
	var first: int = s.v.size()
	for i in range(from, to + 1):
		var r: PackedVector3Array = rows[i]
		var lo: PackedVector3Array = rows[maxi(i - 1, 0)]
		var hi: PackedVector3Array = rows[mini(i + 1, rows.size() - 1)]
		for j in n + 1:
			s.v.append(r[j])
			s.n.append((r[(j + 1) % n] - r[(j + n - 1) % n]).cross(hi[j] - lo[j]).normalized())
			s.u.append(Vector2(us[i][j], 1.0 - vs[i]))
	for i in to - from:
		for j in n:
			var a: int = first + i * (n + 1) + j
			s.i.append_array([a, a + n + 2, a + 1, a, a + n + 1, a + n + 2])
func _under(name: String, x: float, y: float, z: float) -> void:      # the roof from below
	_flat(_skin(name), [Vector3(-x, z, -y), Vector3(x, z, -y), Vector3(x, z, y), Vector3(-x, z, y)], Vector3.DOWN, [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)])

# ---- town house: recipes/town_houses.py ------------------------------------------------------------------------------------------------------------------------------------------
func _town() -> void:
	var high := eave(house)
	var no := 0
	for side in ["S", "E", "N", "W"]:
		var l := _long(side)
		var holes := []                        # [from, to, low, top] along the wall
		var gaps := []
		for key in house.parts:
			if key.left(1) != side: continue
			var a := along(house, side, int(key.substr(1).get_slice(".", 0)))
			var z := 48.0 * int(key.get_slice(".", 1))
			var what: String = house.parts[key]
			if WINDOWS.has(what):
				var q: Array = WINDOWS[what]
				holes.append([a + q[1], a + q[2], z + q[3], z + q[4], 1.7 if what != "b" else 6.0])
				if what == "b": _back(side, holes[-1], 6.0)
			elif what == "d":
				holes.append([a - 6.8, a + 6.8, 3.0, 43.0, 2.4])
				gaps.append([a - 7.7, a + 7.7])
		_pierced("town_wall", side, l, high, holes, no * 7.3)
		gaps.sort()
		var x := -l - 0.7
		for q in gaps + [[l + 0.7, 0.0]]:      # the foot of grey stones, open at the doors
			if q[0] - x > 0.6: _box("town_plinth", side, x, q[0], -0.4, 0.75, 0.0, 6.2, 0.35, true, no * 0.21)
			x = q[1]
		_box("dark", side, -l - 1.3, l + 1.3, -0.3, 1.5, high - 2.4, high - 0.2, 0.4)
		no += 1
	var least := minf(_long("S"), _long("E"))
	var inset := minf(24.5, least - 4.0)
	_tiles(_long("S"), _long("E"), high, high + 24.0 * inset / 24.5, inset)
func _back(side: String, q: Array, deep: float) -> void:      # dark behind an opening: [from, to, low, top]
	_flat(_skin("destel_dark"), [_at(side, q[0], -deep, q[2]), _at(side, q[1], -deep, q[2]), _at(side, q[1], -deep, q[3]), _at(side, q[0], -deep, q[3])], SIDES[side][0], [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)])
func _pierced(name: String, side: String, l: float, high: float, holes: Array, off: float) -> void:
	var s := _skin(name)
	var n: Vector3 = SIDES[side][0]
	var xs := [-l, l]
	var zs := [0.0, high]
	for h in holes:
		for q in [h[0], h[1]]: if not q in xs: xs.append(q)
		for q in [h[2], h[3]]: if not q in zs: zs.append(q)
	xs.sort()
	zs.sort()
	var lay := func(a: float, b: float, c: float, d: float) -> void:
		_flat(s, [_at(side, a, 0, c), _at(side, b, 0, c), _at(side, b, 0, d), _at(side, a, 0, d)], n, [[a, c], [b, c], [b, d], [a, d]].map(func(q): return Vector2((q[0] + l + off) / 32.0, q[1] / 32.0)))
	for i in xs.size() - 1:
		var run := []
		for k in zs.size() - 1:
			if holes.any(func(h): return h[0] < (xs[i] + xs[i + 1]) / 2.0 and h[1] > (xs[i] + xs[i + 1]) / 2.0 and h[2] < (zs[k] + zs[k + 1]) / 2.0 and h[3] > (zs[k] + zs[k + 1]) / 2.0):
				if not run.is_empty(): lay.call(xs[i], xs[i + 1], run[0], run[1])
				run = []
			else: run = [zs[k], zs[k + 1]] if run.is_empty() else [run[0], zs[k + 1]]
		if not run.is_empty(): lay.call(xs[i], xs[i + 1], run[0], run[1])
	for h in holes:                        # the sides of the openings
		var along_: Vector3 = SIDES[side][1]
		for q in [[h[0], h[2], h[1], h[2], Vector3.UP], [h[0], h[3], h[1], h[3], Vector3.DOWN], [h[0], h[2], h[0], h[3], along_], [h[1], h[2], h[1], h[3], -along_]]:
			_flat(s, [_at(side, q[0], 0, q[1]), _at(side, q[2], 0, q[3]), _at(side, q[2], -h[4], q[3]), _at(side, q[0], -h[4], q[1])], q[4], [Vector2(0, 0), Vector2(0.4, 0), Vector2(0.4, h[4] / 32.0), Vector2(0, h[4] / 32.0)])
func _tiles(x: float, y: float, ze: float, zt: float, inset: float) -> void:      # lib/townkit.py courses() over one rectangle: each course a step, round tiles on the hips, a slab in a white rim on top
	var over := 1.8
	x += over
	y += over
	var z0 := ze - over * (zt - ze) / inset + 0.1
	inset += over
	var n := maxi(3, roundi(Vector2(zt - z0, inset).length() / 4.1))
	var d := inset / n
	var s := _skin("town_tiles")
	var cap := _skin("town_ridge")
	for k in n:
		var za := lerpf(z0, zt, float(k) / n)
		var zb := lerpf(z0, zt, float(k + 1) / n) + 0.02
		var v0 := k * 0.25
		for side in SIDES:
			var out: Vector3 = SIDES[side][0]
			var al: Vector3 = SIDES[side][1]
			var far := y if side in ["S", "N"] else x
			var long := x if side in ["S", "N"] else y
			var p := func(a: float, by: float, z: float) -> Vector3: return al * (a * (long - by)) + out * (far - by) + Vector3(0, z, 0)
			var t := func(q: Vector3, v: float) -> Vector2: return Vector2(q.dot(al) / 16.0, v)
			var a0: Vector3 = p.call(-1.0, d * k - 0.36, za)
			var b0: Vector3 = p.call(1.0, d * k - 0.36, za)
			var a1 := a0 + Vector3(0, 0.8, 0)
			var b1 := b0 + Vector3(0, 0.8, 0)
			var a2: Vector3 = p.call(-1.0, d * (k + 1), zb)
			var b2: Vector3 = p.call(1.0, d * (k + 1), zb)
			_flat(s, [a0, b0, b1, a1], out, [t.call(a0, v0), t.call(b0, v0), t.call(b1, v0 + 0.03), t.call(a1, v0 + 0.03)])
			_flat(s, [a1, b1, b2, a2], (out * (zb - za - 0.8) + Vector3.UP * (d + 0.36)).normalized(), [t.call(a1, v0 + 0.03), t.call(b1, v0 + 0.03), t.call(b2, v0 + 0.25), t.call(a2, v0 + 0.25)])
			if side in ["S", "N"]: for q in [[a1, a2], [b1, b2]]: _tube(cap, [q[0] + (q[0] - q[1]) * 0.10 + Vector3(0, 0.1, 0), q[1] + Vector3(0, 0.25, 0)], [1.09, 0.87], 7, 4.0)
	_under("dark", x, y, z0)
	x -= inset
	y -= inset
	_flat(_skin("town_slab"), [Vector3(-x, zt + 0.3, -y), Vector3(x, zt + 0.3, -y), Vector3(x, zt + 0.3, y), Vector3(-x, zt + 0.3, y)], Vector3.UP, [Vector2(-x, y) / 32.0, Vector2(x, y) / 32.0, Vector2(x, -y) / 32.0, Vector2(-x, -y) / 32.0])
	for side in SIDES:
		var l := x if side in ["S", "N"] else y
		var o := (y if side in ["S", "N"] else x) - _half(side)
		_box("town_white", side, -l - 0.8, l + 0.8, o - 1.5, o + 0.8, zt - 0.6, zt + 1.5, 0.4)

# ---- log house: recipes/massan_homes.py --------------------------------------------------------------------------------------------------------------------------------------------
func _log() -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = 592
	for side in ["E", "S", "W", "N"]:
		var l := _long(side)
		var open := []                         # [along, storey, what]
		for key in house.parts: if key.left(1) == side and (house.parts[key] == "d" or WINDOWS.has(house.parts[key])): open.append([along(house, side, int(key.substr(1).get_slice(".", 0))), int(key.get_slice(".", 1)), house.parts[key]])
		open.sort()
		for k in 7 + 4 * (house.h - 1):
			var z: float = -1.5 + 8.0 * k
			var mat := "Pine_green" if k % 5 in [0, 1, 3] else "Faded_spruce"
			var from := []                       # the end a piece begins with: [] = the corner, [x] = cut straight, [x, z, r] = round
			for q in open:
				if q[2] == "d" and k <= 5:
					_timber(side, l, from, [q[0] - 8.0], z, mat, dice)
					if k == 5: _timber(side, l, [q[0] - 8.0], [q[0] + 8.0], z, mat, dice, 35.0)
					from = [q[0] + 8.0]
				elif q[2] in ["w", "b"]:             # a square hole in the logs, those at its edges cut lengthwise
					var o: Array = WINDOWS[q[2]]
					var low: float = o[3] + 32.0 * q[1]
					var high: float = o[4] + 32.0 * q[1]
					if z + 4.0 <= low or z - 4.0 >= high: continue
					_timber(side, l, from, [q[0] + o[1]], z, mat, dice)
					if z - 4.0 < low - 0.1: _timber(side, l, [q[0] + o[1]], [q[0] + o[2]], z, mat, dice, -1.0, low)
					if z + 4.0 > high + 0.1: _timber(side, l, [q[0] + o[1]], [q[0] + o[2]], z, mat, dice, high)
					from = [q[0] + o[2]]
				elif q[2] == "r" and absf(z - 26.5 - 32.0 * q[1]) < 12.0:
					var round_ := [q[0], 26.5 + 32.0 * q[1], 8.0]
					_timber(side, l, from, round_, z, mat, dice)
					from = round_
			_timber(side, l, from, [], z, mat, dice)
		for q in open: if q[2] == "b": _back(side, [q[0] - 7.5, q[0] + 7.5, 14.0 + 32.0 * q[1], 43.0 + 32.0 * q[1]], 7.8)
		for q in open: if q[2] == "d": for a in [-11.5, 11.5]: _hang("Log_Post_1", _at(side, q[0] + a, 0, 0), SIDES[side][2])
		for e in [-1, 1]:                      # thin posts beside the corners, where nothing is in their way
			var n := 1 if e < 0 else cells(house, side) - 2
			var here: Array = house.parts.keys().filter(func(key): return key.left(1) == side and int(key.substr(1).get_slice(".", 0)) == n)
			if here.any(func(key): return house.parts[key] == "d"): continue
			_hang("Log_Side_%d" % house.h, _at(side, e * (l - 7.5), 0, 0), SIDES[side][2])
			if here.is_empty() and cells(house, side) > 4: _hang("Log_Post_%d" % house.h, _at(side, e * (l - 14.5), 0, 0), SIDES[side][2])
	_reed()
func _timber(side: String, l: float, a: Array, b: Array, z: float, mat: String, dice: RandomNumberGenerator, sill := -1.0, head := -1.0) -> void:
	var s := _skin(mat)
	var dark := _skin("Walnut")
	var out: Vector3 = SIDES[side][0]
	var al: Vector3 = SIDES[side][1]
	var steps := 4 if rough else 9
	var low := maxf(0.0, z - 4.0) if sill < 0.0 else sill
	var high := z + 4.0 if head < 0.0 else head
	var bottom := maxf(0.0, z - 4.0)
	var shift := dice.randf()
	var place := func(e: Array, sign_: float, o: float, h: float) -> float:
		if e.is_empty(): return sign_ * (l + o)
		if e.size() == 1: return e[0]
		return e[0] - sign_ * sqrt(maxf(0.0, e[2] * e[2] - (h - e[1]) * (h - e[1])))
	var first: int = s.v.size()
	var edge := []
	for i in steps + 1:
		var h := lerpf(low, high, 0.5 + 0.5 * sin(PI * (float(i) / steps - 0.5)))
		var t := 2.0 * (h - bottom) / (z + 4.0 - bottom) - 1.0
		var curve := sqrt(maxf(0.0, 1.0 - t * t))
		var o := 2.25 * curve - 2.25
		var n := (out * curve / 2.25 + Vector3.UP * t / 4.0).normalized()
		var pair := []
		for e in 2:
			var f: float = place.call([a, b][e], [-1.0, 1.0][e], o, h)
			pair.append(f)
			s.v.append(_at(side, f, o, h))
			s.n.append(n)
			s.u.append(Vector2(h / 21.0, 1.0 - shift - f / 39.0))
		edge.append([o, h, pair])
	var turned: bool = al.cross(Vector3.UP).dot(out) > 0.0
	for i in steps:
		var k: int = first + i * 2
		s.i.append_array([k, k + 2, k + 1, k + 1, k + 2, k + 3] if turned else [k, k + 1, k + 2, k + 1, k + 3, k + 2])
	for q in [[edge[0], Vector3.DOWN], [edge[-1], Vector3.UP]]:      # seen only beside an opening
		if a.is_empty() and b.is_empty(): break
		var p: Array = q[0]
		_flat(s, [_at(side, p[2][0], p[0], p[1]), _at(side, p[2][1], p[0], p[1]), _at(side, p[2][1], -8, p[1]), _at(side, p[2][0], -8, p[1])], q[1], [Vector2(0, 0), Vector2(0, 1), Vector2(0.3, 1), Vector2(0.3, 0)])
	for e in 2:
		if [a, b][e].is_empty(): continue
		for i in steps:
			var p: Array = edge[i]
			var q: Array = edge[i + 1]
			if absf(q[1] - p[1]) < 0.01: continue
			_flat(dark, [_at(side, p[2][e], p[0], p[1]), _at(side, q[2][e], q[0], q[1]), _at(side, q[2][e], -8, q[1]), _at(side, p[2][e], -8, p[1])], al * (-1.0 if e == 0 else 1.0), [Vector2(0.5, 0.2), Vector2(0.5, 0.3), Vector2(0.2, 0.3), Vector2(0.2, 0.2)])
func _reed() -> void:                    # thatch in round courses, each curls under at its edge
	var hx := _long("S")
	var hy := _long("E")
	var span := minf(hx, hy) + 5.0
	var ex := hx + 5.0 - span
	var ey := hy + 5.0 - span
	var base: float = 32.0 * (house.h - 1)
	var rise := minf(27.0 * span / 42.0, 50.0)
	var top := 50.0 + rise
	var height := func(r: float) -> float: return top - rise * pow(minf(span, r) / span, 1.25)
	var many := maxi(3, roundi(span / 10.5))
	for layer in many:
		var outer := span * (1.0 - 0.92 * layer / many)
		var inner := span * (1.0 - 0.92 * (layer + 1) / many) if layer < many - 1 else 1.2
		var fall: float = height.call(outer)
		var lip := fall - (4.4 if layer == 0 else 1.65)
		var sides := []                        # points of each side: as close on a long one
		for k in 4: sides.append(maxi(6, roundi((outer + (ey if k % 2 == 0 else ex)) * (0.35 if rough else 1.24 * clampf(60.0 / (outer + (ey if k % 2 == 0 else ex)), 0.5, 1.0)))))
		var rows := []
		var us := []
		var vs := []
		var phase := layer * 0.93
		var wide := 4.0 * maxi(1, roundi((outer + (ex + ey) / 2.0) / 17.0))
		var total: int = sides.reduce(func(a, b): return a + b, 0)
		for q in [[outer - 4.0, lip + 0.46], [outer - 1.55, lip], [outer, lip + 1.23], [outer + 0.14, fall + 0.17], [outer - 1.0, fall + 1.52], [outer - 3.1, height.call(outer - 3.1) + 0.52], [inner - 1.1, height.call(inner) - 0.51]]:
			var r: float = q[0]
			var pts := PackedVector3Array()
			var u := PackedFloat32Array()
			var c := 0
			var strength := minf(1.0, r / 10.0) * (0.24 if rows.size() == 6 else 1.0)
			for k in 4:
				var nor: Vector2 = [Vector2(1, 0), Vector2(0, 1), Vector2(-1, 0), Vector2(0, -1)][k]      # east, north, west, south; y = north
				var t := Vector2(-nor.y, nor.x)
				var n: int = sides[k]
				for j in n:
					var f := float(j) / n
					var a := TAU * (f + k)
					var scallop := cos((n / 3) * a + phase) + 0.47 * cos((n / 4) * a + phase)
					var ripple := sin(a) + 0.61 * sin(a * 3.0 + phase) + 0.27 * sin(a * 5.0)
					var d := r + strength * (0.37 * scallop + 0.26 * ripple)
					var b := f * 2.0 - 1.0
					var bevel := 0.085 * pow(absf(b), 8.0)
					var v := (nor * (1.0 - bevel) + t * (b * (1.0 - bevel))) * d
					v += Vector2(ex, ey) * (nor + t * b)
					pts.append(Vector3(v.x, base + q[1] + strength * (0.36 * scallop + 0.4 * ripple), -v.y))
					u.append(0.21 * layer + wide * c / total)
					c += 1
			pts.append(pts[0])
			u.append(0.21 * layer + wide)
			rows.append(pts)
			us.append(u)
			vs.append((q[1] - lip) / 23.0)
		_grid(_skin("Under_thatch"), rows, us, vs, 0, 1)
		_grid(_skin("Honey_reed" if layer % 2 == 0 else "Winter_straw"), rows, us, vs, 1, 6)
		if layer == 0: _under("Under_thatch", outer - 4.0 + ex, outer - 4.0 + ey, base + lip + 0.5)
	var peak := Vector3(0, base + top, 0)
	if maxf(ex, ey) < 6.0: return _hang("Log_Cross", peak, 0.0)
	var long := maxf(ex, ey)
	var along_: Vector3 = Vector3(1, 0, 0) if ex > ey else Vector3(0, 0, 1)
	var n := maxi(2, roundi(long * 2.0 / 16.0) + 1)
	for i in n: _hang("Log_Spar", peak + along_ * lerpf(-long, long, float(i) / (n - 1)), 90.0 if ex > ey else 0.0)
	if long >= 16.0:                       # smoke holes, as on the long house of Massan
		for e in [-1, 1]:
			var r := span * 0.55
			var side: Vector3 = (Vector3(0, 0, 1) if ex > ey else Vector3(1, 0, 0)) * r
			_hang("Log_Vent", Vector3(0, base + height.call(r), 0) + side + along_ * (e * long + 1.5), 0.0)

# ---- hut of Destel: recipes/destel_things.py ------------------------------------------------------------------------------------------------------------------------------------------
func _destel() -> void:
	var ze := eave(house)
	var green := _skin("destel_log")
	var post := _skin("destel_post")
	for side in ["N", "E", "S", "W"]:
		var l := _long(side)
		var open := []                         # [from, to, low, top]
		for key in house.parts:
			if key.left(1) != side: continue
			var a := along(house, side, int(key.substr(1).get_slice(".", 0)))
			var z := 29.6 * int(key.get_slice(".", 1))
			var what: String = house.parts[key]
			if what == "d": open.append([a - 8.5, a + 8.5, 0.0, 35.0, 0.0])
			elif what == "r":                    # round: each log ends under its rim; what is missing of them above and below it is filled
				open.append([a, a, z + 16.7, z + 36.3, z + 26.5])
				for q in [[14.6, 18.6], [34.6, 37.0]]: _box("destel_log", side, a - 6.4, a + 6.4, -4.0, -0.7, z + q[0], z + q[1], 1.1)
			elif WINDOWS.has(what): open.append([a + WINDOWS[what][1], a + WINDOWS[what][2], z + WINDOWS[what][3], z + WINDOWS[what][4], 0.0])
		open.sort()
		for k in 7 + 4 * (house.h - 1):
			var z: float = 3.6 + 7.4 * k
			var at := -l + 3.0
			for v in open.filter(func(q): return q[2] - 3.0 < z and z < q[3] + 1.0 if q[4] == 0.0 else absf(z - q[4]) < 9.6) + [[l - 3.0, 0.0, 0.0, 0.0, 0.0]]:
				var q: Array = v
				if v[4] != 0.0:
					var half := sqrt(maxf(0.0, 33.6 - pow(maxf(0.0, absf(z - v[4]) - 4.0), 2.0)))
					q = [v[0] - half, v[0] + half]
				if q[0] > at + 1.0: _tube(green, [_at(side, at, -3.9, z), _at(side, (at + q[0]) / 2.0, -3.9 + 0.25 * sin(k * 2.1), z), _at(side, q[0], -3.9, z)], [4.0, 4.0, 4.0], 6 if rough else 10, 40.0, "destel_dark" if open.any(func(q): return q[4] != 0.0) else "")
				at = maxf(at, q[1])
		var dark := [_at(side, -l, -6.5, 0), _at(side, l, -6.5, 0), _at(side, l, -6.5, ze), _at(side, -l, -6.5, ze)]
		_flat(_skin("destel_dark"), dark, SIDES[side][0], [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)])
		var a := -l + 6.0                      # short stubs at the foot
		var i := 0
		while a < l - 6.0 and not rough:
			var wd := 4.4 + 1.1 * sin(i * 2.3 + l)
			if not open.any(func(q): return q[2] == 0.0 and a + wd > q[0] - 7.0 and a < q[1] + 7.0): _box("destel_foot", side, a, a + wd - 0.5, -1.0, 1.6, -0.5, 4.6 + 0.7 * sin(i * 1.7), 0.9, false)
			a += wd
			i += 1
	for x in [-1, 1]: for y in [-1, 1]:
		var c := Vector3(x * (_long("S") - 3.6), 0, y * (_long("E") - 3.6))
		_tube(post, [c + Vector3(0, -1, 0), c + Vector3(0, 6, 0), c + Vector3(0, 26, 0), c + Vector3(0, ze + 1.0, 0)], [5.4, 5.2, 4.9, 4.8], 8 if rough else 16, 20.0)
	_thatch(ze)
func _thatch(ze: float) -> void:         # five thick courses, soft round corners, the eave hangs 4 over the wall
	var w := _long("S") + 4.2
	var d := _long("E") + 4.2
	var hs := minf(w, d)
	var zt := ze + minf(27.0 * hs / 41.2, 48.0) + (7.0 if absf(w - d) > 40.0 else 0.0)
	var many := maxi(4, roundi(hs / 8.2))
	var n := roundi((w + d) * (0.24 if rough else 0.51)) * 2
	var loop := func(inset: float, rc: float) -> Array:      # n + 1 points evenly on a rounded rectangle, its length
		var a := maxf(w - inset, 0.05)
		var b := maxf(d - inset, 0.05)
		rc = minf(rc, minf(a, b))
		var full := PackedVector2Array()
		for q in [[a - rc, b - rc, 0], [-(a - rc), b - rc, 1], [-(a - rc), -(b - rc), 2], [a - rc, -(b - rc), 3]]:
			for k in 7: full.append(Vector2(q[0], q[1]) + Vector2.from_angle(PI / 2.0 * (q[2] + k / 6.0)) * rc)
		full.append(full[0])
		var ds := PackedFloat32Array([0.0])
		for k in range(1, full.size()): ds.append(ds[-1] + full[k].distance_to(full[k - 1]))
		var out := PackedVector2Array()
		var at := 0
		for k in n + 1:
			var far := ds[-1] * k / n
			while at < ds.size() - 2 and ds[at + 1] < far: at += 1
			out.append(full[at].lerp(full[at + 1], clampf((far - ds[at]) / maxf(ds[at + 1] - ds[at], 0.0001), 0.0, 1.0)))
		return [out, ds[-1]]
	var z := func(i: float) -> float: return ze - 1.5 + (zt - ze + 1.5) * (1.0 - pow(1.0 - minf(i / hs, 1.0), 1.18))
	var s := _skin("destel_thatch")
	var rows := []
	var us := []
	var vs := []
	var far := 0.0
	var turns := roundf(loop.call(0.0, 7.0)[1] / 20.0)
	for k in many:
		for q in [[0.0, -1.9 if k > 0 else -2.6], [0.10, 0.25], [0.55, 0.5], [1.0, 0.1], [1.0, -1.7]]:
			var i: float = minf(hs * (k + q[0]) / many + (2.5 if q[1] == -1.7 else 0.0), hs)      # its end reaches under the next one
			var pts := PackedVector3Array()
			var u := PackedFloat32Array()
			var line: PackedVector2Array = loop.call(i, 7.0 * (1.0 - i / hs) + 1.0)[0]
			for j in n + 1:
				var wob := (0.55 * sin(j * 2.9 + k) + 0.45 * sin(j * 5.3 + k * 2.0)) * (1.0 if q[0] < 0.1 else 0.14)
				pts.append(Vector3(line[j].x, z.call(i) + q[1] + wob, -line[j].y))
				u.append(turns * j / n)
			pts[n] = pts[0]
			far = far + (hs / many * (0.1 if q[0] == 0.10 else 0.45) * 1.2 if q[0] > 0.0 else 0.4) if not rows.is_empty() else 0.0
			rows.append(pts)
			us.append(u)
			vs.append(far / 20.0)
	for k in many: _grid(s, rows.slice(k * 5, k * 5 + 5), us.slice(k * 5, k * 5 + 5), vs.slice(k * 5, k * 5 + 5))      # each course for itself: a hard line where it lies on the one below
	_under("destel_thatch", w - 1.5, d - 1.5, z.call(0.0) - 1.9)
	if absf(w - d) > 4.0:                  # the ridge: bound bundles
		var q := Vector3(w - hs, 0, 0) if w > d else Vector3(0, 0, d - hs)
		_tube(s, [Vector3(0, zt + 0.2, 0) - q, Vector3(0, zt + 0.7, 0), Vector3(0, zt + 0.2, 0) + q], [1.9, 1.9, 1.9], 10, 20.0)
		var m := maxi(2, int(q.length() * 2.0 / 9.0))
		var e := q.normalized().cross(Vector3.UP)
		for k in m + 1:
			var at := 2.0 * k / m - 1.0
			var c := q * at + Vector3(0, zt + 0.2 + 0.5 * (1.0 - at * at), 0)
			var ring := []
			for t in 9: ring.append(c + (e * cos(TAU * t / 8.0) + Vector3.UP * sin(TAU * t / 8.0)) * 2.3)
			_tube(_skin("destel_post"), ring, ring.map(func(_q): return 0.5), 6, 4.0)
