extends RefCounted
# AN OWN WORLD (user 2027-01-01: "Raumeditor fuers Remake ... grosse Gebiete, aehnlich wie die ganze Insel", "den spaeter auch User benutzen koennen sollen"; no tie to the classic game).
# One land without rooms: every cell (16 units) has a height, a kind of ground and flags; what is drawn and where he walks is reckoned from that (world_land.gd, world_play.gd).  So a whole island is 7 MB in memory,
# a brush over thousands of cells takes some milliseconds and a step back only keeps the blocks it touched.
# Here: the data, what can be done with them, undo / redo, the file.  No pictures, no buttons (world_editor.gd).
# A world is ONE file, worlds/<name>.lkworld beside the saves (a zip: world.json + ground.bin), so that it can be given to somebody else.
const Where := preload("res://where.gd")
const CELL := 16.0
const BLOCK := 32                      # cells: what is kept for a step back and set up anew together
const SEA := 0.0
const BOTTOM := -40.0                  # of the sea
const TOP := 60                        # steps over the sea
const KINDS := ["Grass", "Path", "Sand", "Rock", "Paving"]
const PAINT := [Color(0, 0, 0, 0), Color(1, 0, 0, 0), Color(0, 1, 0, 0), Color(0, 1, 1, 0), Color(1, 0, 1, 0)]      # as the ground of the island (landscape.gd SHADER)
enum {LEVEL = 1, SHUT = 2, OPEN = 4}   # flags: flat to its edge (a step), else soft to its neighbours; shut / open by hand
const SIZES := {"Small": Vector2i(256, 256), "Medium": Vector2i(512, 512), "Large": Vector2i(960, 704), "Whole island": Vector2i(1408, 960)}      # the island of the game = 1402 x 972

var file := ""
var name := "New World"
var size := Vector2i(256, 256)
var high := PackedFloat32Array()       # a number each cell, row by row
var kind := PackedByteArray()
var flags := PackedByteArray()
var things := {}                       # block -> [[file, x, y, over the ground, turn, size], ..]; a seventh value = 1: over the sea instead (bridges)
var beings := {}                       # block -> [{"is": "person" | "foe", "file", "x", "y", "turn", "name"; person: "mode" (stand, stroll, roam), "range" (cells), "says": [pages]; foe: "type"}, ..]  (looks and values: things.json Figures / Enemies)
#                                        chests (2027-01-02): {"is": "chest", "file", "x", "y", "turn", "name", "id" (its 'opened' mark, never given twice), "item" (menu.gd THINGS / RINGS key, "life_stock", "gold", "" = empty), "gold", "switch" (-1 = always there), "show_when" ("on" / "off")}
#                                        doors of houses (made when the window of a door is opened the first time): {"is": "door", "file" (the house), "x", "y" (its cell), "room" (the one behind it), "switch", "show_when" (open while on / off)}
#                                        {"is": "crate", "file", "x", "y", "turn", "name"}: lifted, carried, thrown; {"is": "ladder", "file", "x", "y" (its foot), "turn" (away from the wall), "switch", "show_when"} (ladders.gd)
#                                        floor switches: {"is": "plate", "file", "x", "y", "name", "switch" (the one it turns), "kind" ("stays" on, "while" pressed, "toggle")}
var switches: Array = []               # the names of the switches of this world (as in the classic room editor, 'like the RPG Maker'); the number of one = its place here
var next_id := 1                       # of the next chest
var rooms: Array = []                  # own rooms (room_data.gd, own_room.gd): {"id", "name", "from", "pieces", "beings", "next_chest"}; a door takes one by its id (being "door": "own")
var next_room := 1
var start := Vector2.ZERO              # units
var music := "19"                     # number of the piece (songs.gd PIECES)
var saved := true                      # nothing changed since

# ---- new, read, written ---------------------------------------------------------------------------------------------------------------------------------------------------
static func folder() -> String: return Where.data().path_join("worlds")
static func list() -> Array:           # files, the one used last first
	var out := []
	if DirAccess.dir_exists_absolute(folder()):
		for f in DirAccess.get_files_at(folder()): if f.ends_with(".lkworld"): out.append(folder().path_join(f))
	out.sort_custom(func(a, b): return FileAccess.get_modified_time(a) > FileAccess.get_modified_time(b))
	return out
static func fresh(called: String, wide: Vector2i, as_sea: bool):      # open sea with a piece of meadow in the middle, or all meadow
	var w = load("res://worlds/world.gd").new()
	w.name = called
	w.size = wide
	var n := wide.x * wide.y
	w.high.resize(n)
	w.kind.resize(n)
	w.flags.resize(n)
	w.high.fill(BOTTOM if as_sea else 16.0)
	w.flags.fill(LEVEL)
	w.start = Vector2(wide) * CELL / 2.0
	if as_sea:
		var mid := Vector2(wide) / 2.0
		for y in range(int(mid.y) - 12, int(mid.y) + 12):
			for x in range(int(mid.x) - 12, int(mid.x) + 12):
				if Vector2(x + 0.5, y + 0.5).distance_to(mid) < 11.0: w.high[y * wide.x + x] = 16.0
	w.file = w._free_file(called)
	w.saved = false
	return w
func _free_file(called: String) -> String:
	var base := ""
	for i in called.length(): base += called[i] if called[i].to_lower() in "abcdefghijklmnopqrstuvwxyz0123456789" else "_"
	var f := folder().path_join(base + ".lkworld")
	var k := 2
	while FileAccess.file_exists(f):
		f = folder().path_join("%s_%d.lkworld" % [base, k])
		k += 1
	return f
static func read(path: String):        # null = not a world
	var z := ZIPReader.new()
	if z.open(path) != OK: return null
	var d = JSON.parse_string(z.read_file("world.json").get_string_from_utf8())
	var raw := z.read_file("ground.bin")
	z.close()
	if not d is Dictionary or not d.get("size") is Array: return null
	var w = load("res://worlds/world.gd").new()
	w.file = path
	w.name = str(d.get("name", "World"))
	w.size = Vector2i(clampi(int(d.size[0]), 64, 2048), clampi(int(d.size[1]), 64, 2048))
	var n: int = w.size.x * w.size.y
	if raw.size() != n * 6: return null
	w.high = raw.slice(0, n * 4).to_float32_array()
	w.kind = raw.slice(n * 4, n * 5)
	w.flags = raw.slice(n * 5)
	for q in d.get("things", []):
		if not q is Array or q.size() < 6 or not q.slice(1, 6).all(func(v): return v is float): continue
		w._put(str(q[0]), float(q[1]), float(q[2]), float(q[3]), float(q[4]), float(q[5]), q.size() > 6)
	for q in d.get("beings", []):
		if not q is Dictionary or not q.get("is") in ["person", "foe", "chest", "plate", "door", "crate", "ladder"] or not q.has("file") or not q.get("x") is float or not q.get("y") is float: continue      # a file somebody else made may have faults
		for k in ["type", "id", "switch", "gold", "room", "own", "range"]: if q.has(k): q[k] = int(q[k])      # JSON knows no whole numbers
		w._be(q)
	var at: Array = d.get("start", [w.size.x * 8.0, w.size.y * 8.0])
	w.start = Vector2(at[0], at[1])
	w.music = str(d.get("music", "19"))
	w.switches = Array(d.get("switches", [])).map(func(v): return str(v))
	w.next_id = int(d.get("next_id", 1))
	w.rooms = Array(d.get("rooms", [])).filter(func(r): return r is Dictionary and r.has("id") and r.has("from"))
	for r in w.rooms: fix_room(r)
	w.next_room = int(d.get("next_room", 1))
	return w
func write() -> bool:
	DirAccess.make_dir_recursive_absolute(folder())
	var all := []
	for b in things: all.append_array(things[b])
	var folk := []
	for b in beings: folk.append_array(beings[b])
	var z := ZIPPacker.new()
	if z.open(file + ".new") != OK: return false
	z.start_file("world.json")
	z.write_file(JSON.stringify({"format": 1, "name": name, "size": [size.x, size.y], "start": [start.x, start.y], "music": music, "things": all, "beings": folk, "switches": switches, "next_id": next_id, "rooms": rooms, "next_room": next_room}).to_utf8_buffer())
	z.close_file()
	z.start_file("ground.bin")
	z.write_file(high.to_byte_array() + kind + flags)
	z.close_file()
	z.close()
	if read(file + ".new") == null: return false      # never over a good one with a broken one (disk full)
	if not FileAccess.file_exists(file): DirAccess.remove_absolute(folder().path_join("saves/" + file.get_file().get_basename() + ".json"))      # a new world: what was remembered of one that had this file before does not count (world_save.gd; 2027-01-02)
	_keep_old()
	if DirAccess.rename_absolute(file + ".new", file) != OK: return false
	saved = true
	return true
const OLDS := 10
func _keep_old() -> void:              # the states before the last saves: worlds/before/<name>_<time>.lkworld
	if not FileAccess.file_exists(file): return
	var dir := folder().path_join("before")
	DirAccess.make_dir_recursive_absolute(dir)
	var base := file.get_file().get_basename() + "__"
	var old := Array(DirAccess.get_files_at(dir)).filter(func(f): return f.begins_with(base))
	old.sort()
	for f in old.slice(0, maxi(0, old.size() - OLDS + 1)): DirAccess.remove_absolute(dir.path_join(f))
	DirAccess.rename_absolute(file, dir.path_join(base + Time.get_datetime_string_from_system().replace(":", "") + ".lkworld"))

# ---- asked ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
func has(c: Vector2i) -> bool: return c.x >= 0 and c.y >= 0 and c.x < size.x and c.y < size.y
func inside(c: Vector2i) -> bool: return c.x >= 2 and c.y >= 2 and c.x < size.x - 2 and c.y < size.y - 2      # the rim stays sea or whatever it is
func level(c: Vector2i) -> float: return high[c.y * size.x + c.x] if has(c) else BOTTOM
func wet(c: Vector2i) -> bool: return level(c) <= SEA + 1.0
func ground(c: Vector2i) -> int: return mini(kind[c.y * size.x + c.x], KINDS.size() - 1) if has(c) else 0
func flag(c: Vector2i) -> int: return flags[c.y * size.x + c.x] if has(c) else LEVEL
static func cell_of(x: float, y: float) -> Vector2i: return Vector2i(floori(x / CELL), floori(y / CELL))
static func block_of(c: Vector2i) -> Vector2i: return Vector2i(floori(float(c.x) / BLOCK), floori(float(c.y) / BLOCK))
func part(a: PackedFloat32Array, r: Rect2i) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	for y in range(r.position.y, r.end.y): out.append_array(a.slice(y * size.x + r.position.x, y * size.x + r.end.x))
	return out
func part_b(a: PackedByteArray, r: Rect2i) -> PackedByteArray:
	var out := PackedByteArray()
	for y in range(r.position.y, r.end.y): out.append_array(a.slice(y * size.x + r.position.x, y * size.x + r.end.x))
	return out

# ---- steps that can be taken back and done again -----------------------------------------------------------------------------------------------------------------------------
var log_: Array = []                   # a step = {block: its state before}
var back_: Array = []                  # the same for redo
var step_ = null                       # the one that is being made
var new_ground := Rect2i()             # cells that must be drawn anew
var new_blocks := {}                   # blocks whose things must be set up anew
const STEPS := 200
func begin() -> void: if step_ == null: step_ = {}
func end() -> bool:                    # true = something was changed
	var s = step_
	step_ = null
	if s == null or s.is_empty(): return false
	log_.append(s)
	back_.clear()
	if log_.size() > STEPS: log_.pop_front()
	saved = false
	return true
func _box(b: Vector2i) -> Rect2i: return Rect2i(b * BLOCK, Vector2i(BLOCK, BLOCK)).intersection(Rect2i(Vector2i.ZERO, size))
func _state(b: Vector2i) -> Array:
	var r := _box(b)
	return [part(high, r), part_b(kind, r), part_b(flags, r), things.get(b, []).duplicate(), beings.get(b, []).duplicate(true)]
func _touch(c: Vector2i) -> void:      # before a cell or a thing in it is changed
	var b := block_of(c)
	if not step_.has(b): step_[b] = _state(b)
func _dirty(c: Vector2i) -> void:
	var r := Rect2i(c, Vector2i.ONE)
	new_ground = r if not new_ground.has_area() else new_ground.merge(r)
	new_blocks[block_of(c)] = true
func _swap(s: Dictionary) -> Dictionary:      # lays these states, gives back what was there
	var was := {}
	for b in s:
		was[b] = _state(b)
		var r := _box(b)
		var q: Array = s[b]
		for y in r.size.y:
			for x in r.size.x:
				var i := (r.position.y + y) * size.x + r.position.x + x
				var k := y * r.size.x + x
				high[i] = q[0][k]
				kind[i] = q[1][k]
				flags[i] = q[2][k]
		things[b] = q[3].duplicate()
		beings[b] = q[4].duplicate(true)
		new_ground = r if not new_ground.has_area() else new_ground.merge(r)
		new_blocks[b] = true
	saved = false
	return was
func undo() -> bool:
	if log_.is_empty(): return false
	back_.append(_swap(log_.pop_back()))
	return true
func redo() -> bool:
	if back_.is_empty(): return false
	log_.append(_swap(back_.pop_back()))
	return true

# ---- the ground.  `where` = {cell: how much, 0 .. 1} (a brush, a rectangle, an area that was filled) -----------------------------------------------------------------------
func brush(at: Vector2, wide: float) -> Dictionary:      # wide = cells across; 1 = the cell itself
	var out := {}
	var mid := cell_of(at.x, at.y)
	if wide < 1.5:
		if inside(mid): out[mid] = 1.0
		return out
	var half := wide / 2.0
	var p := at / CELL
	if int(wide) % 2 == 1: p = Vector2(mid) + Vector2(0.5, 0.5)
	else: p = p.round()
	for y in range(floori(p.y - half), ceili(p.y + half)):
		for x in range(floori(p.x - half), ceili(p.x + half)):
			var c := Vector2i(x, y)
			var far := (Vector2(c) + Vector2(0.5, 0.5)).distance_to(p) / half
			if far < 1.0 and inside(c): out[c] = 0.5 + 0.5 * cos(PI * far)
	return out
func box(a: Vector2i, b: Vector2i) -> Dictionary:
	var out := {}
	for y in range(mini(a.y, b.y), maxi(a.y, b.y) + 1):
		for x in range(mini(a.x, b.x), maxi(a.x, b.x) + 1): if inside(Vector2i(x, y)): out[Vector2i(x, y)] = 1.0
	return out
const MOST := 150000                   # cells that are filled at once
func same(c: Vector2i, by_kind: bool) -> Dictionary:      # everything that hangs together with this cell: as high, and of its ground if by_kind
	var out := {}
	if not inside(c): return out
	var h := level(c)
	var k := ground(c)
	var wet_ := wet(c)
	var open := [c]
	out[c] = 1.0
	var i := 0                             # the nearest first, so a very large area is filled round him
	while i < open.size() and out.size() < MOST:
		var q: Vector2i = open[i]
		i += 1
		for w in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var n: Vector2i = q + w
			if out.has(n) or not inside(n) or wet(n) != wet_ or not wet_ and (absf(level(n) - h) > 2.0 or by_kind and ground(n) != k): continue
			out[n] = 1.0
			open.append(n)
	return out

func _lift_to(c: Vector2i, h: float, soft := false) -> bool:
	var i := c.y * size.x + c.x
	h = clampf(h, BOTTOM, TOP * CELL)
	var f := flags[i] & ~LEVEL | (0 if soft else LEVEL)
	if absf(high[i] - h) < 0.02 and f == flags[i]: return false
	_touch(c)
	if high[i] <= SEA + 1.0 and h > SEA + 1.0: kind[i] = 0      # out of the water: meadow
	high[i] = h
	flags[i] = f
	_dirty(c)
	return true
func lay(where: Dictionary, step: int) -> void:      # level, so many steps over the sea; 0 = water
	for c in where: _lift_to(c, step * CELL if step > 0 else BOTTOM)
func raise(where: Dictionary, by: int) -> void:      # a step up or down
	for c in where:
		var s := floorf(maxf(level(c), 0.0) / CELL + 1.01) if by > 0 else ceilf(level(c) / CELL - 1.01)
		_lift_to(c, s * CELL if s > 0.0 else BOTTOM)
func heave(where: Dictionary, by: float) -> void:      # a hill: soft, more in the middle
	for c in where:
		var h: float = level(c) + by * where[c]
		if by < 0.0 and wet(c): continue
		_lift_to(c, h if h > SEA + 1.0 else BOTTOM if by < 0.0 else h, true)
func smooth(where: Dictionary) -> void:      # towards the mean of the neighbours
	var new := {}
	for c in where:
		if wet(c): continue
		var sum := 0.0
		var n := 0.0
		for y in range(-2, 3):
			for x in range(-2, 3):
				if wet(c + Vector2i(x, y)): continue
				sum += level(c + Vector2i(x, y))
				n += 1.0
		new[c] = lerpf(level(c), sum / n, 0.6 * where[c])
	for c in new: _lift_to(c, new[c], true)
func flatten(where: Dictionary, to: float) -> void:      # towards this height, level at the end
	for c in where:
		var h := lerpf(level(c), to, 0.25 + 0.5 * where[c])
		_lift_to(c, to if absf(h - to) < 2.5 else h, absf(h - to) >= 2.5)
func steps(where: Dictionary) -> void:      # soft land becomes steps one can jump
	for c in where: if not wet(c): _lift_to(c, maxf(1.0, roundf(level(c) / CELL)) * CELL)
func paint(where: Dictionary, k: int, step: int) -> void:      # water becomes land of this ground, as high as it is set
	for c in where:
		var i: int = c.y * size.x + c.x
		if wet(c): _lift_to(c, maxi(1, step) * CELL)
		if kind[i] == k: continue
		_touch(c)
		kind[i] = k
		_dirty(c)
func way(where: Dictionary, what: int) -> void:      # SHUT, OPEN, 0 = as the land is
	for c in where:
		var i: int = c.y * size.x + c.x
		var f := flags[i] & LEVEL | what
		if f == flags[i]: continue
		_touch(c)
		flags[i] = f
		_dirty(c)

# ---- things --------------------------------------------------------------------------------------------------------------------------------------------------------------------
func _put(f: String, x: float, y: float, over: float, turn: float, wide: float, fixed := false) -> void:
	var b := block_of(cell_of(x, y))
	if not things.has(b): things[b] = []
	things[b].append([f, snappedf(x, 0.01), snappedf(y, 0.01), snappedf(over, 0.01), fposmod(turn, 360.0), snappedf(wide, 0.001)] + ([1] if fixed else []))
func put(f: String, x: float, y: float, over: float, turn: float, wide: float, fixed := false) -> void:
	var c := cell_of(x, y)
	if not inside(c): return
	_touch(c)
	_put(f, x, y, over, turn, wide, fixed)
	_dirty(c)
func take(q: Array) -> void:
	var c := cell_of(q[1], q[2])
	_touch(c)
	var l: Array = things.get(block_of(c), [])
	var i := l.find(q)
	if i >= 0: l.remove_at(i)
	_dirty(c)
func near(at: Vector2, far: float) -> Array:
	var out := []
	var a := block_of(cell_of(at.x - far, at.y - far))
	var b := block_of(cell_of(at.x + far, at.y + far))
	for y in range(a.y, b.y + 1):
		for x in range(a.x, b.x + 1):
			for q in things.get(Vector2i(x, y), []): if Vector2(q[1], q[2]).distance_to(at) <= far: out.append(q)
	return out
func within(where: Dictionary) -> Array:      # the things whose foot stands in these cells
	var out := []
	var blocks := {}
	for c in where: blocks[block_of(c)] = true
	for b in blocks: for q in things.get(b, []): if where.has(cell_of(q[1], q[2])): out.append(q)
	return out

# ---- people and enemies (one a cell; what they are is in things.json, here only where, which and what they say) -----------------------------------------------------------------
func _be(q: Dictionary) -> void:
	var b := block_of(cell_of(float(q.x), float(q.y)))
	if not beings.has(b): beings[b] = []
	beings[b].append(q)
func be(q: Dictionary) -> void:
	var c := cell_of(float(q.x), float(q.y))
	if not inside(c): return
	_touch(c)
	_be(q)
	_dirty(c)
func unbe(q: Dictionary) -> void:
	var c := cell_of(float(q.x), float(q.y))
	_touch(c)
	var l: Array = beings.get(block_of(c), [])
	var i := l.find(q)
	if i >= 0: l.remove_at(i)
	_dirty(c)
func being_at(c: Vector2i):            # who stands in this cell, or null
	for q in beings.get(block_of(c), []): if cell_of(float(q.x), float(q.y)) == c: return q
	return null
func change(q: Dictionary) -> Dictionary:      # before a being is changed in place (inside begin / end): the same being after the state of its block was kept
	var c := cell_of(float(q.x), float(q.y))
	var b := block_of(c)
	var i: int = beings.get(b, []).find(q)
	_touch(c)
	_dirty(c)
	saved = false
	return beings[b][i] if i >= 0 else q
func door_at(c: Vector2i):             # the settings of the door in this cell, or null
	for q in beings.get(block_of(c), []): if q.is == "door" and cell_of(float(q.x), float(q.y)) == c: return q
	return null
static func fix_room(r: Dictionary) -> void:      # JSON knows no whole numbers
	for k in ["pieces", "beings"]: if not r.get(k) is Array: r[k] = []
	if not r.has("name"): r.name = "Room %d" % int(r.id)
	for k in ["id", "from", "next_chest"]: if r.has(k): r[k] = int(r[k])
	for e in r.get("pieces", []): if e.has("orig"): e.orig = int(e.orig)
	for q in r.get("beings", []): for k in ["type", "id", "switch", "gold", "range", "k", "to"]: if q.has(k): q[k] = int(q[k])
func room_of(id: int):                 # null = there is none (any more)
	for r in rooms: if int(r.id) == id: return r
	return null
# An own room is a room of a house (own_room.gd) or of a dungeon ("kind": "dungeon", own_dungeon.gd: with enemies).  Its doors are beings {"is": "door", "k" (the how manieth door of the room of the game), "x", "y", "to": an own room,
# -1 = out into the world, -2 = shut, "switch", "show_when" (on, off, clear = all enemies beaten)}; without one the first door leads out and every other is shut (2027-01-02).
static func scene_of(r: Dictionary) -> String: return "res://worlds/own_dungeon.tscn" if str(r.get("kind", "")) == "dungeon" else "res://worlds/own_room.tscn"
func door_room(id: int) -> int:        # what route.gd takes for the room behind a house door: one of the houses, it looks whether that is there
	var r = room_of(id)
	return 593 if r == null or str(r.get("kind", "")) == "dungeon" else int(r.from)
func lead_into(j: Dictionary, id: int, edit: bool, from := -1) -> void:      # the journey into this room; from = the own room he comes from, -1 = from outside
	var r: Dictionary = room_of(id)
	j.room = int(r.from)
	j.own_room = {"file": file, "id": id, "data": r.duplicate(true), "switches": switches.duplicate(), "edit": edit}
	j.from_own = from
func keep_room(r: Dictionary, names: Array) -> bool:      # out of the editor of a room: into the file
	var o = room_of(int(r.get("id", 0)))
	if o == null: return false
	rooms[rooms.find(o)] = r.duplicate(true)
	switches = names.map(func(v): return str(v))
	return write()
static func door_to(r: Dictionary, k: int, first: int) -> Dictionary:      # the settings of door k; first = the door that leads out as long as nobody said otherwise
	for q in r.get("beings", []): if q.is == "door" and int(q.get("k", -1)) == k: return q
	return {"is": "door", "k": k, "to": -1 if k == first else -2, "switch": -1}
func count_of(what: String) -> int:    # chests, plates
	var n := 0
	for b in beings: for q in beings[b]: if q.is == what: n += 1
	return n
func new_switch() -> int:              # its number; the names are kept out of undo, as the classic editor keeps them in switches.txt
	switches.append("Switch %d" % (switches.size() + 1))
	saved = false
	return switches.size() - 1
func switch_name(n: int) -> String: return switches[n] if n >= 0 and n < switches.size() else "(no switch)"
func beings_near(at: Vector2, far: float) -> Array:
	var out := []
	var a := block_of(cell_of(at.x - far, at.y - far))
	var b := block_of(cell_of(at.x + far, at.y + far))
	for y in range(a.y, b.y + 1):
		for x in range(a.x, b.x + 1):
			for q in beings.get(Vector2i(x, y), []): if Vector2(q.x, q.y).distance_to(at) <= far: out.append(q)
	return out
func count_beings() -> Vector2i:       # people, enemies
	var n := Vector2i.ZERO
	for b in beings:
		for q in beings[b]:
			if q.is == "foe": n.y += 1
			elif q.is == "person": n.x += 1
	return n
