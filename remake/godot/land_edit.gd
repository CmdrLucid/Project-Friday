extends RefCounted
# CHANGING THE LAND: what can be done to ground, ways and things, and taking it back.  No button is read here and nothing is painted on the screen, so that several front ends can use it: the Build Mode in the game (build_mode.gd) and
# later a whole room editor for the remake (user 2027-01-01: free, for larger areas, without any tie to the classic game).  The result is the hand layer, hand.gd; places in cells / units of the whole map.
# The list of things to place: rooms/build_things.json.
const Hand := preload("res://hand.gd")
const KINDS := ["g", "d", "s", "r"]        # grounds that can be laid
const HIGHEST := 60                        # steps over the sea
const NOBODY := 1000.0                     # so high counts what nobody may stand on (as route.gd FIR_HIGH)
static var list_: Array = []
static var fixed_: Array = []

var g: Node                                # the place (route.gd)
var l                                      # its land
var h                                      # its hand layer
var first := {}                            # the layer when he began
var took := 0.0                            # ms the last change needed (test aid)
var log_: Array = []                       # the layer before every step
var why := ""                              # why the last change was not made
var houses := {}                           # room -> its cells a house stands on
var places := {}                           # room -> its box on the map, in cells

static func _list() -> void:
	if not list_.is_empty(): return
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://rooms/build_things.json"))
	list_ = d.things
	fixed_ = d.fixed
static func things() -> Array:               # [{"name", "file", "solid"}]
	_list()
	return list_
static func fixed(f: String) -> bool:
	_list()
	return fixed_.any(func(w): return f.contains(w))
static func name_of(f: String) -> String:
	for q in things(): if q.file == f: return q.name
	return f.get_file().get_basename().replace("_", " ")
static func cell_of(x: float, y: float) -> Vector2i: return Vector2i(floori(x / 16.0), floori(y / 16.0))

func begin(place: Node) -> void:
	g = place
	l = g.scape
	h = l.hand
	first = Hand.all().duplicate(true)
	for n in l.info.rooms: places[int(n)] = Hand.box_of(l, int(n))

# ---- what is there -------------------------------------------------------------------------------------------------------------------------------------------------------
func owner(c: Vector2i) -> int:              # the room a place belongs to, or the nearest one
	var best := 1e9
	var n: int = g.number
	for k in places:
		if not places[k].has_point(c): continue
		if g._book(k).cells.has(c - Hand._from(l, k)) and not g.books[k].get("beyond", {}).has(c - Hand._from(l, k)): return k
	for k in places:
		var b: Rect2i = places[k]
		var d := Vector2(c).distance_to(Vector2(c.clamp(b.position, b.end - Vector2i.ONE)))
		if d < best:
			best = d
			n = k
	return n
func walk(c: Vector2i) -> Variant:                      # [height he stands at, shut], null = no ground he walks on
	if Hand.all().walk.has(c): return Hand.all().walk[c]
	for k in places:
		if not places[k].grow(16).has_point(c): continue
		var q = g._book(k).cells.get(c - Hand._from(l, k))
		if q != null: return [q[0] + float(l.info.rooms[str(k)][2]), q[1]]
	return null
func level(c: Vector2i) -> float:            # height of the ground
	var d: Dictionary = Hand.all().ground
	if d.has(c) and d[c][0] != null: return d[c][0]
	var m: float = h.middle(c)
	var w: Variant = walk(c)
	return w[0] if w != null and not w[1] and absf(w[0] - m) < 6.0 else m
func kind(c: Vector2i) -> String:
	var d: Dictionary = Hand.all().ground
	return d[c][1] if d.has(c) and d[c][1] != "" else h.kind(c)
func house(c: Vector2i) -> bool:
	for k in places:
		if not places[k].has_point(c): continue
		if _houses(k).has(c): return true
	return false
func _houses(k: int) -> Dictionary:
	if not houses.has(k):
		houses[k] = {}
		var d = JSON.parse_string(FileAccess.get_file_as_string(g.assets_base.path_join("rooms/room%d_cells.json" % k)))
		if d is Dictionary: for q in d.cells: if q.size() > 4 and str(q[4]) == "house": houses[k][Vector2i(int(q[0]), int(q[1])) + Hand._from(l, k)] = true
	return houses[k]
func things_near(at: Vector2, far: float) -> Array:      # {"file", "x", "y", "z", "turn", "size", "room", "put" number or -1, "plant" true / false}
	var out := []
	var c0 := cell_of(at.x - far, at.y - far)
	var c1 := cell_of(at.x + far, at.y + far)
	for y in range(c0.y, c1.y + 1):
		for x in range(c0.x, c1.x + 1):
			for q in h.plants_now(Vector2i(x, y)):
				var p: Array = q[1]
				if Vector2(p[0], p[1]).distance_to(at) <= far: out.append({"file": Hand.PLANTS[q[0]], "x": float(p[0]), "y": float(p[1]), "z": float(p[2]), "turn": float(p[3]), "size": float(p[4]), "room": -1, "put": q[2], "plant": true})
	var d := Hand.all()
	for i in d.put.size():
		var q: Array = d.put[i]
		if not Hand.PLANTS.values().has(q[0]) and Vector2(q[1], q[2]).distance_to(at) <= far: out.append({"file": q[0], "x": float(q[1]), "y": float(q[2]), "z": float(q[3]), "turn": float(q[4]), "size": float(q[5]), "room": int(q[7]), "put": i, "plant": false})
	for k in places:
		if not places[k].grow(8).has_point(cell_of(at.x, at.y)): continue
		var r: Array = l.info.rooms[str(k)]
		for i in g._book(k).data.items:
			if i[1] is String or g._of_ground(str(i[0])): continue
			if Vector2(i[1] + r[0], i[2] + r[1]).distance_to(at) > far or d.gone.any(func(q): return int(q[0]) == k and q[1] == i[0] and absf(q[2] - i[1]) < 1.0 and absf(q[3] - i[2]) < 1.0): continue
			out.append({"file": str(i[0]), "x": float(i[1]) + r[0], "y": float(i[2]) + r[1], "z": float(i[3]) + r[2], "turn": float(i[4]), "size": float(i[5]), "room": k, "put": -1, "plant": false, "own": [float(i[1]), float(i[2])]})
	return out
func near(at: Vector2) -> Dictionary:        # the nearest thing, {} = none
	var best := {}
	var d := 1e9
	for q in things_near(at, 20.0):
		var k := Vector2(q.x, q.y).distance_to(at)
		if k < d:
			d = k
			best = q
	return best
func solid(f: String) -> bool:
	for q in things(): if q.file == f: return q.solid
	return not ["Flower", "Tulip", "Reeds", "Step"].any(func(w): return f.contains(w))

# ---- changing it ------------------------------------------------------------------------------------------------------------------------------------------------------------
func _no(s: String) -> bool:
	why = s
	return false
func _step() -> void:                        # a step that can be taken back
	why = ""
	log_.append(Hand.all().duplicate(true))
	if log_.size() > 300: log_.pop_front()
func _end() -> bool:
	var t := Time.get_ticks_usec()
	h.refresh(log_[-1])
	took = (Time.get_ticks_usec() - t) / 1000.0
	return true
func undo() -> bool:
	if log_.is_empty(): return _no("Nothing to take back")
	why = ""
	_to(log_.pop_back())
	return true
func _to(d: Dictionary) -> void:
	var was := Hand.all()
	Hand.data_ = d
	h.refresh(was)
func changed() -> bool: return not log_.is_empty() and Hand.text(Hand.all()) != Hand.text(first)

func _somebody(c: Vector2i) -> bool:
	for n in g.npcs:
		if n is Dictionary and n.has("pos") and cell_of(n.pos.x + l.off.x, n.pos.y + l.off.y) == c: return true
	return false

func set_height(c: Vector2i, to: float, stepping := false) -> bool:      # a cell, where he walks on it and what stands on it
	if not h.inside(c): return _no("The map ends here")
	if house(c): return _no("A house stands here")
	if _somebody(c): return _no("Somebody stands here")
	var was := level(c)
	var wet: bool = kind(c) == "w"
	to = clampf(to, h.sea(c) - 26.0, roundf(h.sea(c) / 16.0) * 16.0 + HIGHEST * 16.0)
	if wet and walk(c) != null and not walk(c)[1] and walk(c)[0] > was + 8.0: return _no("A bridge lies here")
	if wet and to < h.sea(c): return _no("This is water already" if stepping else "")
	if absf(to - was) < 0.5: return _no("" if not stepping else "No further")
	var on := things_near(Vector2(c) * 16.0 + Vector2(8, 8), 11.5).filter(func(q): return cell_of(q.x, q.y) == c)
	to = snappedf(to, 0.01)
	_step()
	var d := Hand.all()
	var dry: bool = to > h.sea(c) + 1.0
	d.ground[c] = [to, "g" if wet and dry else d.ground[c][1] if d.ground.has(c) else ""]
	var w: Variant = walk(c)
	if not dry: d.walk[c] = [to + NOBODY, true, false]
	elif wet: d.walk[c] = [to, false, false]
	elif w != null: d.walk[c] = [w[0] + to - was if w[1] else to, w[1], false]
	for k in Hand.ROUND:                     # the ground beside it is level up to the step: there he stands as high as it is drawn
		var b: Vector2i = c + k
		if k == Vector2i.ZERO or d.walk.has(b) or not h.inside(b): continue
		var v: Variant = walk(b)
		var f: float = h.flat(b)
		if v != null and not v[1] and f > -1e8 and absf(v[0] - f) < 6.0: d.walk[b] = [f if absf(v[0] - f) > 3.0 else v[0], false, false]
	for q in on:
		if fixed(q.file): continue
		_out(q)
		_in(q.file, q.x, q.y, q.z + to - was, q.turn, q.size, c)
	return _end()

func up(c: Vector2i) -> bool: return set_height(c, floorf((h.sea(c) + 1.0 if kind(c) == "w" else level(c)) / 16.0 + 1.01) * 16.0, true)      # out of the water: the first step over it
func down(c: Vector2i) -> bool:
	var to := ceilf(level(c) / 16.0 - 1.01) * 16.0
	return set_height(c, to if to > h.sea(c) + 1.0 else h.sea(c) - 26.0, true)      # below the last step: water

func set_kind(c: Vector2i, k: String) -> bool:
	if not h.inside(c): return _no("The map ends here")
	if kind(c) == "w": return _no("Water: first raise it")
	if kind(c) == k: return _no("")
	_step()
	var d: Dictionary = Hand.all().ground
	d[c] = [d[c][0] if d.has(c) else null, k]
	return _end()

func set_shut(c: Vector2i, on: bool) -> bool:
	if not h.inside(c): return _no("The map ends here")
	var w: Variant = walk(c)
	if (w == null or w[1]) == on: return _no("")
	if not on and kind(c) == "w": return _no("Water: first raise it")
	_step()
	Hand.all().walk[c] = [level(c) + (NOBODY if on else 0.0), on, not on and h.flat(c) < -1e8]      # on a slope the land itself carries him
	return _end()

# A hill (user 2027-01-01: 'die Huegel der Insel erhoehen / niedriger machen, nicht nur den Boden'): a soft round brush.  by = units higher / lower in the middle, or to = the height everything is drawn towards.
# Ways, houses and the mouths of caves stay as they are: raised land slopes down towards a way, lowered land goes no deeper than the way beside it, so neither walls nor ditches are left over there.
var mouths = null                          # places of what belongs to a room and is no house: nothing moves round them
func hill(at: Vector2, wide: float, by: float, to = null, go_on := false) -> bool:      # wide = cells from the middle to the rim; go_on = the button is held: one step together with the one before
	var mid := cell_of(at.x, at.y)
	if not h.inside(mid): return _no("The map ends here")
	var reach := ceili(wide)
	var box := Rect2i(mid - Vector2i(reach, reach), Vector2i(reach, reach) * 2 + Vector2i.ONE)
	if mouths == null:
		mouths = []
		for k in places:
			var r: Array = l.info.rooms[str(k)]
			for i in g._book(k).data.items: if not i[1] is String and fixed(str(i[0])): mouths.append(Vector2i(floori((i[1] + r[0]) / 16.0), floori((i[2] + r[1]) / 16.0)))
	var safe_ := {}                          # cell -> height of what must stay
	var d := Hand.all()
	var around := box.grow(4)
	for k in places:
		if not places[k].grow(16).intersects(around): continue
		var from := Hand._from(l, k)
		var z: float = l.info.rooms[str(k)][2]
		var cells: Dictionary = g._book(k).cells
		var built := _houses(k)
		for y in range(around.position.y, around.end.y):
			for x in range(around.position.x, around.end.x):
				var c := Vector2i(x, y)
				var q = cells.get(c - from)
				if q != null and not q[1] and not d.walk.has(c): safe_[c] = q[0] + z
				elif built.has(c): safe_[c] = h.middle(c)
	for y in range(around.position.y, around.end.y):
		for x in range(around.position.x, around.end.x): if d.walk.has(Vector2i(x, y)) and not d.walk[Vector2i(x, y)][1]: safe_[Vector2i(x, y)] = d.walk[Vector2i(x, y)][0]
	for p in mouths:
		if not around.grow(3).has_point(p): continue
		for y in range(-3, 4): for x in range(-3, 4): if not safe_.has(p + Vector2i(x, y)) and h.inside(p + Vector2i(x, y)): safe_[p + Vector2i(x, y)] = h.middle(p + Vector2i(x, y))
	var new := {}
	for y in range(box.position.y, box.end.y):
		for x in range(box.position.x, box.end.x):
			var c := Vector2i(x, y)
			var far := (Vector2(c) + Vector2(0.5, 0.5)).distance_to(at / 16.0) / wide
			if far >= 1.0 or safe_.has(c) or not h.inside(c): continue
			var w := 0.5 + 0.5 * cos(PI * far)
			var near_ := 9.0                       # cells to the next thing that stays
			var low: float = h.sea(c) + 3.0
			for b in range(-3, 4):
				for a in range(-3, 4):
					var q = safe_.get(c + Vector2i(a, b))
					if q == null: continue
					var e := Vector2(a, b).length()
					if e < near_:
						near_ = e
						low = q
			var now: float = h.middle(c)
			var go: float = now + by * w if to == null else lerpf(now, to, 0.35 * w)
			if go > now: go = now + (go - now) * smoothstep(0.0, 3.6, near_)
			else: go = maxf(go, minf(now, low))
			if absf(go - now) > 0.04: new[c] = go - now
	if new.is_empty(): return _no("Ways and houses stay as they are" if safe_.has(mid) else "")
	var was := d.duplicate(true)
	if not go_on: _step()
	why = ""
	for c in new:
		if d.ground.has(c) and d.ground[c][0] != null: d.ground[c] = [d.ground[c][0] + new[c], d.ground[c][1]]
		else: d.hill[c] = float(d.hill.get(c, 0.0)) + new[c]
		if d.walk.has(c): d.walk[c] = [d.walk[c][0] + new[c], d.walk[c][1], d.walk[c][2]]
		for k in Hand.ROUND: if safe_.has(c + k) and not d.hill.has(c + k): d.hill[c + k] = 0.0
	d.put = d.put.map(func(q):
		var c := cell_of(q[1], q[2])
		if not new.has(c): return q
		var o: Array = q.duplicate()
		o[3] = snappedf(q[3] + new[c], 0.01)
		return o)
	var t := Time.get_ticks_usec()
	h.refresh(was)
	took = (Time.get_ticks_usec() - t) / 1000.0
	return true

func _out(q: Dictionary) -> void:            # a thing goes
	var d := Hand.all()
	if q.put >= 0:
		for i in d.put.size():               # its number may have changed since
			if d.put[i][0] == q.file and absf(d.put[i][1] - q.x) < 0.01 and absf(d.put[i][2] - q.y) < 0.01:
				d.put.remove_at(i)
				break
	elif q.plant: d.bare[cell_of(q.x, q.y)] = true
	else: d.gone.append([q.room, q.file, q.own[0], q.own[1]])
func _in(f: String, x: float, y: float, z: float, turn: float, size: float, c: Vector2i) -> void:
	Hand.all().put.append([f, snappedf(x, 0.01), snappedf(y, 0.01), snappedf(z, 0.01), fposmod(turn, 360.0), snappedf(size, 0.001), solid(f), owner(c)])

func movable(q: Dictionary) -> bool:
	if q.is_empty(): return _no("Nothing stands here")
	if fixed(q.file): return _no("%s belongs to the room" % name_of(q.file))
	return true
func take_away(q: Dictionary) -> bool:
	if not movable(q): return false
	_step()
	_out(q)
	var c := cell_of(q.x, q.y)
	var w: Variant = walk(c)
	if solid(q.file) and w != null and w[1] and kind(c) != "w" and not things_near(Vector2(c) * 16.0 + Vector2(8, 8), 11.5).any(func(p): return solid(p.file) and cell_of(p.x, p.y) == c): Hand.all().walk[c] = [level(c), false, false]      # nothing solid stands there any more: he can walk
	return _end()
func place(f: String, p: Vector2, over: float, turn: float, size: float, tall: float, same_step := false) -> bool:      # tall = height of the thing; same_step = it was lifted just before, both are one step
	var c := cell_of(p.x, p.y)
	if not h.inside(c): return _no("The map ends here")
	if house(c): return _no("A house stands here")
	if kind(c) == "w" and not ["Reeds", "Stumps", "Dead_", "Boulder", "Bollard"].any(func(w): return f.contains(w)): return _no("Not into the water")
	var was := Hand.all().duplicate(true)
	if not same_step: _step()
	var z := level(c)
	_in(f, p.x, p.y, z + over, turn, size, c)
	if solid(f) and walk(c) != null: Hand.all().walk[c] = [z + (NOBODY if f.ends_with("Pine.glb") or tall > 40.0 else tall), true, false]
	h.refresh(was)
	return true

# ---- keeping it -------------------------------------------------------------------------------------------------------------------------------------------------------------
static func safe() -> String: return preload("res://where.gd").data().path_join("build_mode")
func save() -> void:                         # the state before goes to ~/.landstalker_remake/build_mode, the newest 60 are kept
	DirAccess.make_dir_recursive_absolute(safe())
	var old := Array(DirAccess.get_files_at(safe())).filter(func(f): return f.begins_with("hand_"))
	old.sort()
	for f in old.slice(0, maxi(0, old.size() - 59)): DirAccess.remove_absolute(safe().path_join(f))
	var f := FileAccess.open(safe().path_join("hand_%s.json" % Time.get_datetime_string_from_system().replace(":", "")), FileAccess.WRITE)
	if f: f.store_string(Hand.text(first))
	settle()
	Hand.store()
	first = Hand.all().duplicate(true)
	log_.clear()
func back_to_last() -> bool:                 # as before the last save
	var old := Array(DirAccess.get_files_at(safe())).filter(func(f): return f.begins_with("hand_")) if DirAccess.dir_exists_absolute(safe()) else []
	if old.is_empty(): return _no("Nothing was saved before")
	old.sort()
	_to(Hand.read(safe().path_join(old[-1])))
	DirAccess.remove_absolute(safe().path_join(old[-1]))
	settle()
	Hand.store()
	first = Hand.all().duplicate(true)
	log_.clear()
	return true
func drop_all() -> void:
	_to(first.duplicate(true))
	log_.clear()
	h.set_plants()
func stand_up() -> void:                     # the ground under him may have been raised: he stands on it
	var w = g.cells.get(Vector2i(floori(g.pos.x / 16.0), floori(g.pos.y / 16.0)))
	if w != null and not w[1] and g.pos.z < w[0]: g.pos.z = w[0]
func without(n: int) -> bool:                # everything of ours in this room goes, one step
	var box: Rect2i = places[n]
	_step()
	var d := Hand.all()
	for k in ["ground", "hill", "walk", "bare"]: for c in d[k].keys(): if box.has_point(c): d[k].erase(c)
	d.put = d.put.filter(func(q): return not box.has_point(cell_of(q[1], q[2])))
	d.gone = d.gone.filter(func(q): return int(q[0]) != n)
	if Hand.text(d) == Hand.text(log_[-1]):
		log_.pop_back()
		return _no("Nothing of yours in this room")
	settle()
	return _end()
func settle() -> void:                       # where he walks is reckoned anew for the rooms that were touched
	h.set_plants()
	var old: Dictionary = g._book(g.number).cells.duplicate()
	var d := Hand.all()
	var at := {}
	for w in [first, d]: for c in w.walk: if first.walk.get(c) != d.walk.get(c): at[c] = true
	for w in [first, d]: for c in w.hill: if first.hill.get(c) != d.hill.get(c): at[c] = true
	for w in [first, d]: for c in w.bare: if first.bare.has(c) != d.bare.has(c): at[c] = true
	for w in [first, d]: for q in w.put: if not (w == first and d.put.has(q) or w == d and first.put.has(q)): at[cell_of(q[1], q[2])] = true
	for k in places:
		var b: Rect2i = places[k].grow(16)
		if g.books.has(k) and at.keys().any(func(c): return b.has_point(c)): for w in ["raw", "cells"]: g.books[k].erase(w)
	for k in places: g._book(k)
	var new: Dictionary = g.books[g.number].cells
	for c in new: if old.get(c) != new[c]: g.cells[c] = new[c]
	for c in old: if not new.has(c): g.cells.erase(c)
