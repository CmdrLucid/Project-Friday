extends "res://worlds/world_editor.gd"
# THE EDITOR OF AN OWN ROOM (2027-01-02, stage 1 of own rooms): furniture, figures with text, chests, floor switches and, in a dungeon, enemies in a room whose shell, walls and walk map come from a room of the game (own_room.gd,
# own_dungeon.gd).  Its doors have an orange frame: A on one = its window (where it leads, what it waits for).
# The editor of worlds with other cards and a room instead of the land (room_data.gd): the same buttons, cursor, cards, windows of a figure / chest, undo / redo; names as in the classic room editor.
# A sets, X erases, L2 / R2 turn (furniture by 45 degrees, figures and chests to the four facings), L1 / R1 the height of the piece in hand (on tables, shelves, walls), Y: the Picker takes a piece up to move it;
# Start = test the room from the cursor (a click of the left stick leads back), L3 menu: name of the room, back to the world (it is kept there and the world is saved).
const RoomData := preload("res://worlds/room_data.gd")
const BuildMode := preload("res://build_mode.gd")
const Land_ := preload("res://worlds/world_land.gd")
const SORTS := {"Furniture": ["castle_furniture", "town_furniture", "massan_furniture", "massan_household", "massan_inn_church", "kado", "gumi_things", "destel_things", "shrine_movers"],
	"Decoration": ["massan_deco", "room_things", "small_things", "sculptures", "massan_angel", "massan_stone", "klein_things", "kerker_things", "sun_lantern"], "Lamps & walls": ["lamps", "wall_things", "wall_openings"]}
const UP := 4.0                        # one press of L1 / R1 lifts the piece so far
static var cards_ := {}                # the furniture of all rooms of the game, by sort
static var hang_ := {}                 # what hangs on walls in the rooms of the game: model -> [so far before the wall, so high]
const WALL_YAW := {"N": 0.0, "W": 90.0, "S": 180.0, "E": 270.0}      # measured 2027-01-02: everything on a wall looks straight into the room, most of it 0.4 before it
var moving = null                      # the piece the Picker took up: {"e": the piece, "at": cursor, "step": .., "over": its height over the floor}; it stays in the room (unseen) until A sets it down, B or another card leaves it where it was

class Floor:                           # what the editor of worlds asks its land, in a room
	var e
	func _init(editor) -> void: e = editor
	func send() -> void: pass
	func refresh() -> void: pass
	func follow(_a, _b) -> void: pass
	func under(x: float, y: float) -> float: return e.g._floor(x, y) + (0.0 if e.beings() else e.lift())
	func walk_at(c: Vector2i) -> Array:
		var q = e.g.cells.get(c)
		return [q[0], q[1], false] if q != null else [1000.0, true, false]
	func door_of(_f, _at, _turn, _wide) -> Dictionary: return {}

func lift() -> float: return moving.over if moving != null and step == moving.step else step * UP
func dungeon() -> bool: return str(g.room.get("kind", "")) == "dungeon"
func _kept_as() -> String: return "dungeon" if dungeon() else "room"
static var room_plan_used := 0
func _plan_taken() -> void: room_plan_used += 1
func _ready() -> void:
	layer = 21
	process_mode = Node.PROCESS_MODE_ALWAYS
	if not g.own.has("switches"): g.own.switches = []
	if g.kept_data == null:                # after a test the steps can still be taken back
		g.kept_data = RoomData.new()
		g.kept_data.setup(g.room, g, g.own.switches)
	w = g.kept_data
	land = Floor.new(self)
	things = _cards()
	groups = [["Inside", "Furniture"], ["Inside", "Decoration"], ["Inside", "Lamps & walls"], ["Beings", "Figures"], ["Things", "Chests"], ["Things", "Crates & jars"], ["Things", "Ladders"], ["Logic", "Triggers"]]
	if dungeon(): groups.insert(4, ["Beings", "Enemies"])      # nobody fights in a house
	group = 0
	windows = load("res://worlds/room_windows.gd").new()
	windows.e = self
	step = 0
	zoom = 0.9
	_recall()
	mark = BuildMode._sheet_for(g.world)
	cell = Vector2i(-99, -99)
	go(Vector2(g.pos.x, g.pos.y))
	z = w.level(cell)
	face = Control.new()
	face.set_anchors_preset(Control.PRESET_FULL_RECT)
	face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	face.draw.connect(_paint)
	add_child(face)
	if g.hud != null: g.hud.visible = false
	g.hero.visible = false
	get_tree().paused = true
	clear_veil()
	Look.sound(get_tree(), "menu_open")
	plan = Array(OS.get_environment("LANDSTALKER_GODOT_ROOMPLAN").split(",", false)).slice(room_plan_used)      # test aid: the steps in the editor of a room (as LANDSTALKER_GODOT_WORLDPLAN)
	plan_n = 0
	g.rebuild()                            # every chest is seen in the editor
	_in_hand()
	_show_mark()
	_take_pictures()
static func _cards() -> Dictionary:
	if cards_.is_empty():
		var seen := {}
		var hung := {}
		for f in DirAccess.get_files_at("res://rooms"):
			if not (f.begins_with("room") and f.ends_with(".json")): continue
			var d = JSON.parse_string(FileAccess.get_file_as_string("res://rooms/" + f))
			if not d is Dictionary: continue
			for e in d.get("pieces", []):
				seen[str(e.file)] = true
				if not e.has("wall") or not d.has("inner"): continue
				var way: Array = _walls_of(d).get(str(e.wall), [])
				if way.is_empty(): continue
				var far: float = (float(e.x if way[0] in ["W", "E"] else e.y) - way[1]) * (1.0 if way[0] in ["W", "N"] else -1.0)
				if not hung.has(e.file): hung[e.file] = [[], []]
				hung[e.file][0].append(far)
				hung[e.file][1].append(float(e.get("z", 0.0)))
		for f in hung:
			for l in hung[f]: l.sort()
			hang_[f] = [clampf(hung[f][0][hung[f][0].size() / 2], 0.0, 4.0), hung[f][1][hung[f][1].size() / 2]]
		for k in SORTS: cards_[k] = []
		var l := seen.keys()
		l.sort()
		for f in l:
			if f.get_file().begins_with("Chest"): continue      # chests have their own cards
			for k in SORTS:
				if f.get_slice("/", 0) in SORTS[k]: cards_[k].append([f.get_file().get_basename().replace("_", " "), f])
	var t := cards_.duplicate()
	t.merge({"Figures": Land_.list().Figures, "Chests": Land_.list().Chests, "Enemies": Land_.list().Enemies, "Triggers": Land_.list().Triggers, "Crates & jars": Land_.list()["Crates & jars"], "Ladders": Land_.list().Ladders, "deck": {}, "step": {}, "afloat": [], "scatter": []})
	return t

static func _walls_of(d: Dictionary) -> Dictionary:      # name of the wall (room.gd walls) -> [side, its line, from, to]
	var b: Array = d.inner
	if not d.has("runs"): return {"N": ["N", float(b[1]), float(b[0]), float(b[2])], "W": ["W", float(b[0]), float(b[1]), float(b[3])], "S": ["S", float(b[3]), float(b[0]), float(b[2])], "E": ["E", float(b[2]), float(b[1]), float(b[3])]}
	var out := {}
	for i in d.runs.size(): out["r%d" % i] = [str(d.runs[i][0]), float(d.runs[i][1]), float(d.runs[i][2]), float(d.runs[i][3])]
	return out
func _hang(f: String) -> Dictionary:   # something for the wall near a wall: hangs on it, looks into the room ({} = stands free)
	if not hang_.has(f): return {}
	var best := {}
	var near_ := 26.0
	var all := _walls_of(g.spec)
	for k in all:
		var q: Array = all[k]
		var side: bool = q[0] in ["W", "E"]
		var along := at.y if side else at.x
		var far: float = absf((at.x if side else at.y) - q[1])
		if far >= near_ or along < q[2] - 2.0 or along > q[3] + 2.0: continue
		near_ = far
		var line: float = q[1] + hang_[f][0] * (1.0 if q[0] in ["W", "N"] else -1.0)
		var a := roundf(along / 4.0) * 4.0
		best = {"wall": k, "at": Vector2(line, a) if side else Vector2(a, line), "yaw": WALL_YAW[q[0]]}
	return best
func hand_turn() -> float: return super() if beings() and Ladders.KINDS.has(ghost_of) else fposmod(turn + float(_hang(file()).get("yaw", 0.0)), 360.0) if not beings() else turn
func choose(to_group: int, to_card: int) -> void:
	var was := file() if not beings() else ""
	_leave_it()
	super(to_group, to_card)
	var f := file() if not beings() else ""
	if f == was: return
	if hang_.has(f): step = clampi(roundi(hang_[f][1] / UP), 0, 24)      # as high as it hangs in the rooms of the game
	elif hang_.has(was): step = 0
func _leave_it() -> void:              # the piece that was taken up is where it was
	if moving == null: return
	moving = null
	g.hidden_piece = null
	g.rebuild()
func back(again: bool) -> void:
	if moving != null:
		_leave_it()
		tool = PICKER
		_in_hand()
		return tell("It stays where it is")
	super(again)
func _piece_here():                    # the piece at the cursor: the nearest foot (what hangs outside the walls counts at the edge), else what the cursor is on
	var r: Rect2i = w.inner
	var low := Vector2(r.position) * 16.0 + Vector2(4, 4)
	var high := Vector2(r.end) * 16.0 - Vector2(4, 4)
	var best = null
	var far := 14.0
	for e in g.room.pieces:
		var d := Vector2(e.x, e.y).clamp(low, high).distance_to(at)
		if d >= far: continue
		far = d
		best = e
	if best != null: return best
	var small := INF
	for e in g.room.pieces:
		var b: AABB = g._box(str(e.file))
		var s := float(e.get("size", 1.0))
		var l: Vector2 = Land_.turned(at - Vector2(e.x, e.y), -float(e.get("yaw", 0.0))) / s
		if l.x < b.position.x or l.x > b.end.x or l.y < b.position.z or l.y > b.end.z or b.size.x * b.size.z * s * s >= small: continue
		small = b.size.x * b.size.z * s * s
		best = e
	return best

# ---- setting, erasing, moving ---------------------------------------------------------------------------------------------------------------------------------------------------
func spot() -> Vector2:                # furniture in steps of 4 units, as free as the rooms of the game; what was taken up and not moved stands exactly where it was
	if beings(): return Vector2(cell) * 16.0 + Vector2(8, 8)
	if moving != null and at.distance_to(moving.at) < 1.0: return Vector2(moving.e.x, moving.e.y)
	var h := _hang(file())
	return h.at if not h.is_empty() else (at / 4.0).round() * 4.0
func _where() -> Dictionary: return {cell: 1.0}
func _lay(_where_: Dictionary) -> void:
	if beings(): return _set_being()
	if not done_cells.is_empty(): return
	done_cells[cell] = true
	var p := spot()
	if not g.base_cells.has(cell) and not (moving != null and p == Vector2(moving.e.x, moving.e.y)): return tell("There is no floor here")      # a room need not be a rectangle: behind its walls lies nothing
	var e: Dictionary = {"file": file()} if moving == null else moving.e.duplicate(true)
	e.merge({"x": p.x, "y": p.y, "z": g._floor(p.x, p.y) + lift(), "yaw": hand_turn()}, true)
	if moving != null and p == Vector2(moving.e.x, moving.e.y): e.merge({"x": moving.e.x, "y": moving.e.y}, true)      # not one rounding farther each time
	var h := _hang(file())                 # on this wall: goes with it when it makes way for the lens, and the floor before it stays free
	if h.is_empty() and not (moving != null and p == Vector2(moving.e.x, moving.e.y)): e.erase("wall")
	elif not h.is_empty(): e.wall = h.wall
	if absf(large - 1.0) > 0.01: e.size = large
	if moving != null:
		w.take_piece(moving.e)
		moving = null
		g.hidden_piece = null
		tool = PICKER                      # the next one can be taken up at once
	elif g.room.pieces.any(func(o): return o.file == e.file and Vector2(o.x, o.y).distance_to(p) < 1.0 and absf(float(o.get("z", 0.0)) - e.z) < 1.0): return tell("It stands here already")
	w.put_piece(e)
	if tool == PICKER: _in_hand()
func _erase(_where_: Dictionary) -> void:
	if beings():
		var of: Array = ["person", "foe"] if groups[group][0] == "Beings" else [ONE_A_CELL[groups[group][1]]]
		var l: Array = w.beings_near(at, 12.0).filter(func(q): return q.is in of)
		l.sort_custom(func(a, b): return Vector2(a.x, a.y).distance_to(at) < Vector2(b.x, b.y).distance_to(at))
		if not l.is_empty(): w.unbe(l[0])
		return
	var e = moving.e if moving != null else _piece_here()
	moving = null
	g.hidden_piece = null
	if e != null: w.take_piece(e)
func _work() -> void:
	w.begin()
	if mode == "erase": _erase({})
	else: _lay({})
	g.rebuild()
	_show_mark()
func _picked() -> void:                # the Picker: a figure / chest gives its card; a piece is taken up, it hangs at the cursor and A sets it down again
	var q = w.being_at(cell)
	if q != null:
		for i in groups.size():
			if ONE_A_CELL.get(groups[i][1], "") != q.is: continue
			var e: Array = g.kind_of(q)
			tool = PEN
			choose(i, maxi(0, things[groups[i][1]].find(e)))
			turn = float(q.get("turn", 0.0))
			return
	var e = _piece_here()
	if e == null: return tell("Nothing stands here")
	for i in 3:
		for k in things[groups[i][1]].size():
			if things[groups[i][1]][k][1] != e.file: continue
			tool = PEN
			go(Vector2(e.x, e.y))
			choose(i, k)
			turn = fposmod(float(e.get("yaw", 0.0)) - float(_hang(e.file).get("yaw", 0.0)), 360.0)
			large = float(e.get("size", 1.0))
			var over: float = float(e.get("z", 0.0)) - g._floor(e.x, e.y)
			step = clampi(roundi(over / UP), 0, 24)
			moving = {"e": e, "at": at, "step": step, "over": over}
			g.hidden_piece = e
			g.rebuild()
			return tell("Taken up: A sets it down, B leaves it where it was")
	tell("This piece has no card")
func _door_here(_make := false) -> Dictionary:      # the settings of the door the cursor stands before; those of an untouched one come into the room with the first change (world_windows.gd _change)
	for d in g.room_doors():
		if not cell in d[1]: continue
		var q: Dictionary = World.door_to(g.room, d[0], g.first_door())
		if not q.has("x"): q.merge({"x": d[1][0].x * 16.0 + 8.0, "y": d[1][0].y * 16.0 + 8.0})
		return q
	return {}
func press_set(what: String) -> void:
	if what == "set" and tool == PEN and mode == "" and moving == null and held == null and (not beings() or w.being_at(cell) == null):
		var d := _door_here()
		if not d.is_empty(): return _open_being(d)
	super(what)
func _process(dt: float) -> void:
	super(dt)
	if is_instance_valid(g) and not is_queued_for_deletion(): g.editor_tick(dt)
func press(k: String) -> void:
	if k == "r3": return                   # no map in a room
	if windows.what == "" and not in_cards and k in ["l", "r"]:      # the height of the piece in hand
		step = clampi(step + (1 if k == "r" else -1), 0, 24)
		Look.sound(get_tree(), "move")
		return _show_mark()
	super(k)
func go(to: Vector2) -> void:
	var r: Rect2i = w.inner
	at = to.clamp(Vector2(r.position) * 16.0 + Vector2(4, 4), Vector2(r.end) * 16.0 - Vector2(4, 4))
	var c := World.cell_of(at.x, at.y)
	if c == cell: return
	cell = c
	_show_mark()
func test() -> void:                   # Start: Nigel stands at the cursor, a click of the left stick leads back
	var to := Vector2i(-1, -1)             # the nearest place he can stand, as in the editor of worlds
	var far := INF
	for c in g.cells:
		if not w.inside(c) or g.cells[c][1] or Vector2(c - cell).length() >= far: continue
		far = Vector2(c - cell).length()
		to = c
	if far == INF: return tell("Nobody can stand here")
	if not save(): tell("Could not be saved, is the disk full?")
	var p := Vector2(to) * 16.0 + Vector2(8, 8)
	close()
	g.set_down(p)
func save() -> bool:                   # into the file of the world, not only kept in mind until he goes back there
	_leave_it()
	w.write()
	return g.keep_room()
func close() -> void:                  # every way out of the editor keeps what was made (2027-01-02: "Back to the world" lost all since the last test)
	_leave_it()
	if not w.saved and not save(): print("world: the room could not be saved")
	super()

# ---- the picture ----------------------------------------------------------------------------------------------------------------------------------------------------------------
func _show_mark() -> void:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var line := 0.9 + 0.55 * zoom
	var h: float = g._floor(cell.x * 16.0 + 8.0, cell.y * 16.0 + 8.0) + 1.5
	var p := Vector2(cell) * 16.0
	for q in [[line * 1.7, Color(0.10, 0.06, 0.20, 0.95)], [line * 0.8, Color.WHITE]]:
		var th: float = q[0]
		for r in [Rect2(p, Vector2(16, th)), Rect2(p + Vector2(0, 16 - th), Vector2(16, th)), Rect2(p, Vector2(th, 16)), Rect2(p + Vector2(16 - th, 0), Vector2(th, 16))]:
			_quad(s, [g._at(r.position.x, r.position.y, h), g._at(r.end.x, r.position.y, h), g._at(r.end.x, r.end.y, h), g._at(r.position.x, r.end.y, h)], q[1])
	for d in g.room_doors():                    # the doors: an orange frame
		for c in d[1]:
			var z_: float = g._floor(c.x * 16.0 + 8.0, c.y * 16.0 + 8.0) + 1.3
			var o := Vector2(c) * 16.0
			for r in [Rect2(o, Vector2(16, line)), Rect2(o + Vector2(0, 16 - line), Vector2(16, line)), Rect2(o, Vector2(line, 16)), Rect2(o + Vector2(16 - line, 0), Vector2(line, 16))]:
				_quad(s, [g._at(r.position.x, r.position.y, z_), g._at(r.end.x, r.position.y, z_), g._at(r.end.x, r.end.y, z_), g._at(r.position.x, r.end.y, z_)], Color(1.0, 0.55, 0.15))
	if not beings():                       # where the piece will stand
		var o := spot()
		_quad(s, [g._at(o.x - 2, o.y - 2, h + 0.2), g._at(o.x + 2, o.y - 2, h + 0.2), g._at(o.x + 2, o.y + 2, h + 0.2), g._at(o.x - 2, o.y + 2, h + 0.2)], Color(1.0, 0.86, 0.30))
	mark.mesh = s.commit()
func _paint() -> void:                  # as the editor of worlds, with the words of a room
	var size := face.size
	plate(Rect2(0, 0, size.x, ROW), BACK, Color(0, 0, 0, 0), 0)
	text(Vector2(16, 29), w.name + ("" if w.saved else " *"), 19, GOLD)
	var x := 32.0 + long_(w.name + " *", 19)
	text(Vector2(x, 29), "%d, %d     %s" % [cell.x, cell.y, "walls of: " + g.game_title], 16, DIM)
	x = size.x - 16.0 - long_("Test room", 17)
	text(Vector2(x, 29), "Test room", 17, GOLD)
	var ks := "F5" if by_keys else "Start"
	x -= maxf(24.0, long_(ks, 14) + 14.0) + 8.0
	key(Vector2(x, 23), ks, true)
	for q in [["Redo", not w.back_.is_empty()], ["Undo", not w.log_.is_empty()]]:
		x -= long_(q[0], 16) + 22.0
		text(Vector2(x, 29), q[0], 16, TXT if q[1] else Color(DIM, 0.4))
	var r := Rect2(size.x - WIDTH, ROW, WIDTH, size.y - ROW * 2.0)
	plate(r, PANEL, Color(0, 0, 0, 0), 0)
	plate(Rect2(r.position + Vector2(12, 12), Vector2(WIDTH - 24, 50)), CARD, GOLD if in_cards else Color(0, 0, 0, 0))
	face.draw_rect(Rect2(r.position + Vector2(12, 18), Vector2(4, 38)), GOLD)
	text(r.position + Vector2(28, 31), groups[group][0], 13, DIM)
	text(r.position + Vector2(28, 52), groups[group][1], 19)
	for q in [[WIDTH - 72, "L1" if not by_keys else "Q"], [WIDTH - 44, "R1" if not by_keys else "E"]] if in_cards else []: text(r.position + Vector2(q[0], 43), q[1], 14, GOLD)
	var l := cards()
	var per := _per_row()
	var tall := 92.0
	var wd := (WIDTH - 24.0 - 8.0 * (per - 1)) / per
	var seen := int((r.size.y - 76.0 - 150.0) / (tall + 8.0))
	var mine: int = pick.get(group, 0)
	var top := clampi(mine / per - seen + 2, 0, maxi(0, (l.size() - 1) / per + 1 - seen))
	for i in range(top * per, mini(l.size(), (top + seen) * per)):
		var c := Rect2(r.position + Vector2(12 + (i % per) * (wd + 8.0), 74 + (i / per - top) * (tall + 8.0)), Vector2(wd, tall))
		plate(c, CARD if i != mine else Color("454c70"), GOLD if i == mine else Color(0, 0, 0, 0))
		var pic = pics.get(pic_of(things[groups[group][1]][i]))
		if pic != null: face.draw_texture_rect(pic, Rect2(c.position + Vector2(wd / 2.0 - 44, 3), Vector2(88, 69)), false)
		text(c.position + Vector2(5, tall - 6), l[i], 12, TXT, wd - 8)
	var y := r.end.y - 140.0
	face.draw_line(Vector2(r.position.x + 12, y), Vector2(r.end.x - 12, y), CARD, 2.0)
	for q in [["Height", "-" if beings() else "+%d" % int(lift()), "L1 R1", "Q E"], ["Facing", FACINGS.get(int(snappedf(turn, 90.0)) % 360, "SW"), "L2 R2", "1 2"] if beings() else ["Turn", "%d°" % int(turn), "L2 R2", "1 2"], ["Tool", TOOLS[tool], "Y", "Tab"]]:
		y += 32.0
		text(Vector2(r.position.x + 16, y - 6), q[0], 16, DIM)
		text(Vector2(r.position.x + 90, y - 6), q[1], 17)
		var kk: String = q[3] if by_keys else q[2]
		key(Vector2(r.end.x - 16 - maxf(24.0, long_(kk, 14) + 14.0), y - 12), kk)
	text(Vector2(r.position.x + 16, r.end.y - 14), "A: the window of this door" if not _door_here().is_empty() else {"Chests": "A on a chest: its window", "Figures": "A on a figure: its window", "Enemies": "A on an enemy: its window", "Triggers": "A on a floor switch: its window", "Crates & jars": "He can lift, carry and throw them", "Ladders": "Before a wall of two steps or more"}.get(groups[group][1], "Picker (Y): takes a piece to move it"), 13, DIM, WIDTH - 28)
	plate(Rect2(0, size.y - ROW, size.x, ROW), BACK, Color(0, 0, 0, 0), 0)
	var b := [["A", "Enter", "Set"], ["X", "X", "Erase"], ["Y", "Tab", "Tool, hold: wheel"], ["B", "Z", "Undo, hold: redo"], ["Select", "C", "Cards"], ["L3", "Esc", "Menu"]]
	if tool == PICKER: b[0][2] = "Take"
	elif moving != null or held != null:
		b[0][2] = "Set down"
		b[3][2] = "Leave it"
	elif beings() and w.being_at(cell) != null or tool == PEN and not _door_here().is_empty(): b[0][2] = "Edit"
	if in_cards: b = [["D-pad", "Arrows", "Choose"], ["L1 R1", "Q E", "Category"], ["A", "Enter", "Take"]]
	if windows.what != "": b = windows.keys()
	keys(b, Rect2(16, size.y - ROW, size.x - 32, ROW))
	if wheel >= 0: _paint_wheel(Vector2((size.x - WIDTH) / 2.0, size.y / 2.0))
	if say_t > 0.0 and say != "":
		var ws := long_(say, 18) + 40.0
		plate(Rect2((size.x - WIDTH - ws) / 2.0, size.y - ROW - 62.0, ws, 42.0), BACK, GOLD, 10, 1)
		text(Vector2((size.x - WIDTH - ws) / 2.0 + 20.0, size.y - ROW - 35.0), say, 18)
	if windows.what != "": windows.paint()
