extends RefCounted
# THE HAND LAYER (user 2027-01-01): what was changed by hand in the Build Mode (build_mode.gd) lies as a layer of its own over the finished land and over the rooms: rooms/hand.json.  It is laid when the land is read and while he
# builds, cell by cell, so a change is there at once and exactly as it was made; no rule of tools/landscape.py rounds, moves or leaves out anything of it, and the land can be built anew below it.
# Everything in cells of the MAP (16 units; the whole island), heights in units of the map; so it does not matter which room a place belongs to.
#   ground  cell -> [height or null, kind or ""]      kind: g grass, d path, s sand, r rock
#   walk    cell -> [height he stands at, shut, the drawn land itself carries him (a slope)]
#   hill    cell -> so much higher or lower than the land is there, soft from cell to cell; 0 = a way or a house, nothing runs over onto it
#   bare    cell -> true                              the plants of the land there are gone
#   put     [file, x, y, z, turn, size, solid, room]  a thing that was placed
#   gone    [room, file, x, y]                        a thing of a room file that was taken away (x, y of the room)
const PATH := "res://rooms/hand.json"
const PARTS := ["ground", "hill", "walk", "bare", "put", "gone"]
const PLANTS := {"pine": "massan_square/Pine.glb", "shrub": "massan_square/Shrub.glb", "rock": "massan_stone/Boulder.glb", "reed": "swamp_things/Swamp_Reeds_16.glb", "dead": "swamp_things/Dead_Tree_1.glb"}
const COLOURS := {"g": Color(0, 0, 0), "d": Color(1, 0, 0), "s": Color(0, 1, 0), "r": Color(0, 0, 1)}
static var data_ = null

static func all() -> Dictionary:
	if data_ == null: data_ = read(PATH)
	return data_
static func read(path: String) -> Dictionary:
	var out := {"ground": {}, "hill": {}, "walk": {}, "bare": {}, "put": [], "gone": []}
	var d = JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else null
	if not d is Dictionary: return out
	for q in d.get("ground", []): out.ground[Vector2i(q[0], q[1])] = [q[2], str(q[3])]
	for q in d.get("walk", []): out.walk[Vector2i(q[0], q[1])] = [float(q[2]), int(q[3]) != 0, q.size() > 4 and int(q[4]) != 0]
	for q in d.get("hill", []): out.hill[Vector2i(q[0], q[1])] = float(q[2])
	for q in d.get("bare", []): out.bare[Vector2i(q[0], q[1])] = true
	out.put = d.get("put", [])
	out.gone = d.get("gone", [])
	return out
static func text(d: Dictionary) -> String:      # one entry a line, in a fixed order
	var l := {"ground": [], "hill": [], "walk": [], "bare": [], "put": d.put, "gone": d.gone}
	for c in d.ground: l.ground.append([c.x, c.y, d.ground[c][0], d.ground[c][1]])
	for c in d.walk: l.walk.append([c.x, c.y, d.walk[c][0], int(d.walk[c][1])] + ([1] if d.walk[c][2] else []))
	for c in d.hill: l.hill.append([c.x, c.y, snappedf(d.hill[c], 0.01)])
	for c in d.bare: l.bare.append([c.x, c.y])
	var out := "{\"about\": \"changed by hand in the Build Mode of the remake, cells and units of the whole map; godot/hand.gd\""
	for k in PARTS:
		if k in ["ground", "hill", "walk", "bare"]: l[k].sort_custom(func(a, b): return a[1] < b[1] or a[1] == b[1] and a[0] < b[0])
		out += ",\n\"%s\": [%s]" % [k, "" if l[k].is_empty() else "\n  " + ",\n  ".join(l[k].map(func(q): return JSON.stringify(q))) + "\n"]
	return out + "}\n"
static func store() -> void:
	var f := FileAccess.open(ProjectSettings.globalize_path(PATH), FileAccess.WRITE)
	if f: f.store_string(text(all()))

# ---- asked by route.gd -----------------------------------------------------------------------------------------------------------------------------------------------------
static func _from(l, n: int) -> Vector2i:
	var own: Array = l.info.rooms[str(n)]
	return Vector2i(roundi(own[0] / 16.0), roundi(own[1] / 16.0))
static func box_of(l, n: int) -> Rect2i:      # the room on the map, in cells
	var b = l.info.get("boxes", {}).get(str(n))
	return Rect2i() if b == null else Rect2i(int(b[0]), int(b[2]), int(b[1]) - int(b[0]) + 1, int(b[3]) - int(b[2]) + 1)
static func walk_over(l, n: int, out: Dictionary, soft: Dictionary) -> void:      # the cells of room n
	var w: Dictionary = all().walk
	var hill: Dictionary = all().hill
	if w.is_empty() and hill.is_empty(): return
	var from := _from(l, n)
	var box := box_of(l, n).grow(14)
	var z: float = l.info.rooms[str(n)][2]
	for c in w:
		var k: Vector2i = c - from
		if not out.has(k) and (w[c][1] or not box.has_point(c)): continue
		out[k] = [w[c][0] - z, w[c][1]]
		if w[c][2]: soft[k] = true
		else: soft.erase(k)
	for c in hill:                         # rock he may not stand on is as high as it is drawn now
		var k: Vector2i = c - from
		if hill[c] != 0.0 and out.has(k) and out[k][1] and not w.has(c): out[k] = [out[k][0] + hill[c], true]
static func things_over(l, n: int, list: Array) -> Array:      # the things of room n, without the plants
	var d := all()
	if d.put.is_empty() and d.gone.is_empty() or not l.info.rooms.has(str(n)): return list
	var own: Array = l.info.rooms[str(n)]
	var gone: Array = d.gone.filter(func(q): return int(q[0]) == n)
	if not gone.is_empty(): list = list.filter(func(i): return i[1] is String or not gone.any(func(q): return q[1] == i[0] and absf(q[2] - i[1]) < 1.0 and absf(q[3] - i[2]) < 1.0))
	for q in d.put: if int(q[7]) == n and not PLANTS.values().has(q[0]): list = list + [[q[0], q[1] - own[0], q[2] - own[1], q[3] - own[2], q[4], q[5]]]
	return list

# ---- on the land (landscape.gd) --------------------------------------------------------------------------------------------------------------------------------------------
var l                                  # the land
var surf: Image                        # its heights as they are drawn
var mask: Image                        # cells with a hard edge
var steps: ImageTexture
var base := {}                         # cell -> [heights, paint, drawn heights, edge] as the land has them, for every cell that was touched
var plants := {}                       # kind -> the plants of the land itself
var by_cell := {}                      # cell -> [[kind, plant]]
func _init(land) -> void: l = land

func start(surface: Image, edges: Image) -> void:      # before the pictures go to the graphics chip
	surf = surface
	mask = edges
	for k in PLANTS: plants[k] = l.info.plants.get(k, [])
	if int(l.info.res) != 4 or l.walk.is_empty(): return
	if l.levels == null: l._level()
	weave(all().ground.keys() + all().hill.keys())
	set_plants()
func set_plants() -> void:             # info.plants = those of the land without the bare cells, with the placed ones
	var d := all()
	for k in PLANTS:
		var list: Array = plants[k]
		if not d.bare.is_empty(): list = list.filter(func(q): return not d.bare.has(Vector2i(floori(q[0] / 16.0), floori(q[1] / 16.0))))
		var mine: Array = d.put.filter(func(q): return q[0] == PLANTS[k]).map(func(q): return q.slice(1, 6))
		if not d.hill.is_empty(): list = list.map(func(q): return _lifted(q, d.hill))
		if not mine.is_empty(): list = list + mine
		if not list.is_empty() or l.info.plants.has(k): l.info.plants[k] = list
	l.firs_ = {}
	l.shrubs = {}

static func rise(hill: Dictionary, x: float, y: float) -> float:      # how much the land is raised at a place: soft between the middles of the cells
	var u := x / 16.0 - 0.5
	var v := y / 16.0 - 0.5
	var c := Vector2i(floori(u), floori(v))
	if hill.get(Vector2i(floori(x / 16.0), floori(y / 16.0))) == 0.0: return 0.0
	return lerpf(lerpf(hill.get(c, 0.0), hill.get(c + Vector2i(1, 0), 0.0), u - c.x), lerpf(hill.get(c + Vector2i(0, 1), 0.0), hill.get(c + Vector2i(1, 1), 0.0), u - c.x), v - c.y)
static func _lifted(q: Array, hill: Dictionary) -> Array:      # a plant of the land goes up and down with it
	var by := rise(hill, q[0], q[1])
	if by == 0.0: return q
	var o := q.duplicate()
	o[2] = float(q[2]) + by
	return o

func spot(c: Vector2i) -> Vector2i: return c * 4 - Vector2i(int(l.info.x), int(l.info.y)) / 4
func inside(c: Vector2i) -> bool: return Rect2i(4, 4, int(l.info.w) - 8, int(l.info.h) - 8).encloses(Rect2i(spot(c), Vector2i(4, 4)))
const ROUND := [Vector2i(0, 0), Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(-1, -1), Vector2i(1, -1), Vector2i(-1, 1)]

func weave(cells: Array) -> void:      # these cells and those beside them as `ground` says now
	var d: Dictionary = all().ground
	var near := {}
	for c in cells: for w in ROUND: if inside(c + w): near[c + w] = true
	for c in near:
		var at := spot(c)
		var r := Rect2i(at, Vector2i(4, 4))
		if base.has(c):                    # first as the land has it
			l.heights.blit_rect(base[c][0], Rect2i(0, 0, 4, 4), at)
			l.info.paint.blit_rect(base[c][1], Rect2i(0, 0, 4, 4), at)
			surf.blit_rect(base[c][2], Rect2i(0, 0, 4, 4), at)
			mask.set_pixelv(at / 4, base[c][3])
		else: base[c] = [l.heights.get_region(r), l.info.paint.get_region(r), surf.get_region(r), mask.get_pixelv(at / 4)]
	var hill: Dictionary = all().hill
	if not hill.is_empty():
		for c in near:
			if hill.get(c) == 0.0 or not ROUND.any(func(w): return hill.has(c + w)): continue
			var at := spot(c)
			for y in 4:
				for x in 4:
					var by := rise(hill, c.x * 16.0 + x * 4.0 + 2.0, c.y * 16.0 + y * 4.0 + 2.0)
					if by == 0.0: continue
					for m in [l.heights, surf]: m.set_pixel(at.x + x, at.y + y, Color(m.get_pixel(at.x + x, at.y + y).r + by, 0, 0))
	for c in near:
		if not d.has(c): continue
		if d[c][0] != null: _level(c, d[c][0])
		if d[c][1] != "": _colour(Rect2i(spot(c), Vector2i(4, 4)), COLOURS[d[c][1]])
	for c in near: if not d.has(c) or d[c][0] == null or d[c][1] == "": _beside(c, d)
	for c in near: _bounds(c)

func _level(c: Vector2i, h: float) -> void:
	var r := Rect2i(spot(c), Vector2i(4, 4))
	l.heights.fill_rect(r, Color(h, 0, 0))
	surf.fill_rect(r, Color(h, 0, 0))
	mask.set_pixelv(r.position / 4, Color.WHITE)
func _colour(r: Rect2i, col: Color) -> void:
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x): l.info.paint.set_pixel(x, y, Color(col.r, col.g, col.b, l.info.paint.get_pixel(x, y).a))

func _beside(c: Vector2i, d: Dictionary) -> void:      # its neighbours end in a clean edge: flat up to a step, no seam of the old colour
	var has_h: bool = d.has(c) and d[c][0] != null
	if not has_h and ROUND.any(func(w): return d.has(c + w) and d[c + w][0] != null):
		var h := flat(c)
		if h > -1e8: _level(c, h)
	if d.has(c) and d[c][1] != "": return
	var k := kind(c)
	if not COLOURS.has(k): return
	for w in ROUND:
		if w == Vector2i.ZERO or not d.has(c + w) or d[c + w][1] == "": continue
		var a := Vector2i(2 if w.x > 0 else 0, 2 if w.y > 0 else 0)
		_colour(Rect2i(spot(c) + a, Vector2i(4 if w.x == 0 else 2, 4 if w.y == 0 else 2)), COLOURS[k])

func middle(c: Vector2i) -> float:     # height of the land in the middle of a cell
	var l_ := PackedFloat32Array()
	for y in 4: for x in 4: l_.append(surf.get_pixelv(spot(c) + Vector2i(x, y)).r)
	l_.sort()
	return (l_[7] + l_[8]) / 2.0
func flat(c: Vector2i) -> float:       # its height if it is level, else -1e9
	var h := middle(c)
	if h < sea(c) + 1.0: return -1e9
	var n := 0
	for y in 4: for x in 4: if absf(surf.get_pixelv(spot(c) + Vector2i(x, y)).r - h) < 3.0: n += 1
	return h if n >= 6 else -1e9
func sea(c: Vector2i) -> float: return l.sea_level(c.x * 16.0 + 8.0, c.y * 16.0 + 8.0)
func kind(c: Vector2i) -> String:      # what lies there: g d s r, w water, p paving, "" not clear
	if middle(c) < sea(c): return "w"
	var q := Color(0, 0, 0, 0)
	for w in [Vector2i(1, 1), Vector2i(2, 1), Vector2i(1, 2), Vector2i(2, 2)]: q += l.info.paint.get_pixelv(spot(c) + w) / 4.0
	if q.r > 0.5 and q.b > 0.5: return "p"
	return "r" if q.b > 0.5 else "d" if q.r > 0.5 else "s" if q.g > 0.5 else "g" if q.r < 0.35 and q.g < 0.35 else ""

func _bounds(c: Vector2i) -> void:     # lowest and highest place of its tile, else a raised cell would not be drawn from every side
	if l.lows.is_empty(): return
	var wide := int(l.TILE / l.info.res)
	var at := spot(c) / wide
	var i: int = at.y * l.tiles.x + at.x
	if i >= l.lows.size(): return
	var h := middle(c)
	if h - 8.0 >= l.lows[i] and h + 8.0 <= l.highs[i]: return
	l.lows[i] = minf(l.lows[i], h - 8.0)
	l.highs[i] = maxf(l.highs[i], h + 8.0)
	for k in l.shown:
		var m: MeshInstance3D = l.shown[k]
		var n: int = l.FINE[k.x][1]
		if m == null or not Rect2i(k.y, k.z, n, n).has_point(at): continue
		var b := m.custom_aabb.merge(AABB(Vector3(0, l.lows[i] - l.built.y, 0), Vector3(1, l.highs[i] - l.lows[i], 1)))
		m.custom_aabb = b

var new_high := false                  # the pictures the graphics chip does not have yet
var new_paint := false
func show() -> void:                   # they go there as a whole (heights 40 MB, paint 80 MB: some 50 ms), so not more often than needed
	if new_high:
		l.common.high.update(surf)
		steps.update(mask)
	if new_paint: l.common.paint.update(l.info.paint)
	new_high = false
	new_paint = false

func plants_of(c: Vector2i) -> Array:  # [[kind, [x, y, z, turn, size]]] of the land itself in a cell
	if by_cell.is_empty():
		for k in plants:
			for q in plants[k]:
				var at := Vector2i(floori(q[0] / 16.0), floori(q[1] / 16.0))
				if not by_cell.has(at): by_cell[at] = []
				by_cell[at].append([k, q])
	return by_cell.get(c, [])
func plants_now(c: Vector2i) -> Array: # [[kind, plant, number in put or -1]] as it is to be
	var d := all()
	var out := []
	if not d.bare.has(c): for q in plants_of(c): out.append([q[0], _lifted(q[1], d.hill), -1])
	for i in d.put.size():
		var q: Array = d.put[i]
		if PLANTS.values().has(q[0]) and Vector2i(floori(q[1] / 16.0), floori(q[2] / 16.0)) == c: out.append([PLANTS.find_key(q[0]), q.slice(1, 6), i])
	return out
func plant(cells: Array) -> void:      # the plants of these cells anew: what stood there is hidden, the rest set up as the land does it
	if cells.is_empty(): return
	var want := {}
	for c in cells: want[c] = true
	var low := Vector2(1e9, 1e9)
	var high := Vector2(-1e9, -1e9)
	for c in cells:
		low = low.min(Vector2(c) * 16.0)
		high = high.max(Vector2(c) * 16.0 + Vector2(16, 16))
	for m in l.root.get_children():
		if not m is MultiMeshInstance3D or not m.has_meta("plants"): continue
		var mid := Vector2(m.position.x + l.built.x, m.position.z + l.built.z)
		if mid.x < low.x - l.WIDE or mid.y < low.y - l.WIDE or mid.x > high.x + l.WIDE or mid.y > high.y + l.WIDE: continue
		for i in m.multimesh.instance_count:
			var w: Transform3D = m.multimesh.get_instance_transform(i)
			if want.has(Vector2i(floori((mid.x + w.origin.x) / 16.0), floori((mid.y + w.origin.z) / 16.0))): m.multimesh.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ONE * 0.0001), w.origin - Vector3(0, 5000, 0)))
	var spots := {}
	for c in want:
		for q in plants_now(c):
			var p: Array = q[1]
			if not spots.has(q[0]): spots[q[0]] = []
			spots[q[0]].append(Transform3D(Basis(Vector3.UP, deg_to_rad(float(p[3]))).scaled(Vector3.ONE * float(p[4])), Vector3(p[0] - l.built.x, p[2] - l.built.y, p[1] - l.built.z)))
	for k in spots: l.many(k, spots[k])

func _lift_plants(cells: Dictionary, was: Dictionary, now: Dictionary) -> void:      # what stands on a hill that was raised or lowered
	var box := Rect2()
	for c in cells: box = Rect2(Vector2(c) * 16.0, Vector2(16, 16)) if not box.has_area() else box.merge(Rect2(Vector2(c) * 16.0, Vector2(16, 16)))
	var wide := box.grow(l.WIDE)
	for m in l.root.get_children():
		if not m is MultiMeshInstance3D or not m.has_meta("plants"): continue
		var mid := Vector2(m.position.x + l.built.x, m.position.z + l.built.z)
		if not wide.has_point(mid): continue
		var buf: PackedFloat32Array = m.multimesh.buffer
		var some := false
		for i in m.multimesh.instance_count:
			var x := mid.x + buf[i * 12 + 3]
			var y := mid.y + buf[i * 12 + 11]
			if not box.has_point(Vector2(x, y)) or not cells.has(Vector2i(floori(x / 16.0), floori(y / 16.0))): continue
			buf[i * 12 + 7] += rise(now, x, y) - rise(was, x, y)
			some = true
		if some:
			m.multimesh.buffer = buf
			m.custom_aabb = AABB()

func refresh(was: Dictionary) -> Dictionary:      # from the state `was` to that of now; says what is different: {"cells", "rooms"}
	var d := all()
	var ground := {}
	for w in [was.ground, d.ground]: for c in w: if was.ground.get(c) != d.ground.get(c): ground[c] = true
	var hills := {}
	for w in [was.hill, d.hill]: for c in w: if was.hill.get(c) != d.hill.get(c): hills[c] = true
	if not hills.is_empty():
		new_high = true
		var round_ := {}
		for c in hills: for w in ROUND: round_[c + w] = true
		_lift_plants(round_, was.hill, d.hill)
	var green := {}
	for w in [was.bare, d.bare]: for c in w: if was.bare.has(c) != d.bare.has(c): green[c] = true
	var rooms := {}
	var gone_was := {}
	var gone_now := {}
	for q in was.gone: gone_was[q] = true
	for q in d.gone: gone_now[q] = true
	for w in [[gone_was, gone_now], [gone_now, gone_was]]: for q in w[0]: if not w[1].has(q): rooms[int(q[0])] = true
	var put_was := {}
	var put_now := {}
	for q in was.put: put_was[q] = true
	for q in d.put: put_now[q] = true
	for w in [[put_was, put_now], [put_now, put_was]]:
		for q in w[0]:
			if w[1].has(q): continue
			if PLANTS.values().has(q[0]): green[Vector2i(floori(q[1] / 16.0), floori(q[2] / 16.0))] = true
			else: rooms[int(q[7])] = true
	if not ground.is_empty() or not hills.is_empty():
		weave(ground.keys() + hills.keys())
		for c in ground:
			var a: Array = was.ground.get(c, [null, ""])
			var b: Array = d.ground.get(c, [null, ""])
			new_high = new_high or a[0] != b[0]
			new_paint = new_paint or a[1] != b[1]
	plant(green.keys())
	for n in rooms: if l.parts.has(n): l.g._fill_part(n)
	return {"cells": ground.keys() + green.keys() + hills.keys(), "rooms": rooms.keys()}
