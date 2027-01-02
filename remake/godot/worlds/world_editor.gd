extends CanvasLayer
# THE EDITOR OF OWN WORLDS, laid out and handled as the room editor of the classic game (user 2027-01-01: "Orientiere dich am Room Editor vom Classic-Modus"; landstalker/docs/ROOM_EDITOR_PLAN.md): a large picture of the land,
# on the right one line with the category and its cards, below what the buttons do.  A sets, X erases, Y changes the tool (held = the wheel), L1 / R1 = height, Select = all cards, Start = test.
# Made for large areas: brushes up to 80 cells, rectangles, filling, forests sown with the brush, the lens goes far back, R3 = map of the whole world.
# B takes back, B held does again (as in the Build Mode).  What can be done with the land: world.gd; its picture: world_land.gd; here only buttons, windows and the cursor.
const World := preload("res://worlds/world.gd")
const Pad := preload("res://pad.gd")
const Look := preload("res://look.gd")
const TOOLS := ["Pen", "Rectangle", "Fill", "Eraser", "Picker"]
const WHEEL := ["Pen", "Rectangle", "Fill", "Eraser", "Picker", "Undo"]      # as the wheel of the classic editor: Undo = one step back when it is let go
const WITH_DOOR := ["Build a house", "Houses", "Large buildings", "Entrances"]
const MOUTH := "opening/Cave_Mouth.glb"      # world_openings.gd: cut into the rock
enum {PEN, RECT, FILL, ERASER, PICKER}
const GROUPS := [["Terrain", "Heights"], ["Terrain", "Grounds"], ["Terrain", "Ways"], ["Things", "Trees & plants"], ["Things", "Flowers"], ["Things", "Rocks"], ["Things", "Build a house"], ["Things", "Houses"], ["Things", "Large buildings"], ["Things", "Entrances"], ["Things", "Walls & gates"], ["Things", "Bridges & piers"], ["Things", "Objects"], ["Things", "Chests"], ["Things", "Crates & jars"], ["Things", "Ladders"], ["Beings", "Figures"], ["Beings", "Enemies"], ["Logic", "Triggers"]]      # groups and the names of figures, enemies, tools, windows as in the classic room editor (user 2027-01-02)
const HEIGHTS := ["Level", "Step up", "Step down", "Hill", "Dip", "Smooth", "Flatten", "Make steps", "Water"]
const HELP := {"Level": "Lays the chosen height (L1 / R1)", "Step up": "One step higher", "Step down": "One step lower", "Hill": "Soft hill, hold to let it grow", "Dip": "Soft hollow, hold to let it sink", "Smooth": "Takes the edges off",
	"Flatten": "Draws all towards the chosen height", "Make steps": "Soft land becomes steps to jump on", "Water": "Open sea", "Grass": "On water: new land at the chosen height", "Path": "On water: new land at the chosen height", "Sand": "On water: new land at the chosen height",
	"Rock": "On water: new land at the chosen height", "Paving": "On water: new land at the chosen height", "Shut": "Nobody can walk here", "Open": "Can be walked on, whatever stands there", "As it is": "Steps, things and water decide"}
const WAYS := ["Shut", "Open", "As it is"]
const FACINGS := {180: "NE", 90: "SE", 0: "SW", 270: "NW"}      # turn of a figure -> the facing of the game (route.gd: direction = 2 - face / 90 degrees)
const SLOW := ["Hill", "Dip", "Smooth", "Flatten"]      # go on as long as the button is held
const BACK := Color("1b1e2a")
const PANEL := Color("272b3d")
const CARD := Color("323750")
const GOLD := Color("f2c84b")
const TXT := Color("e8eaf2")
const DIM := Color("9aa0b8")
const WIDTH := 316.0                   # of the column on the right
const ROW := 46.0                      # of the lines above and below

var g: Node                            # world_play.gd
var drawn := preload("res://worlds/house_hand.gd").new()      # houses of any size
var w: World
var land                               # world_land.gd
var things := {}                       # worlds/things.json
var at := Vector2.ZERO                 # the cursor, units
var cell := Vector2i.ZERO
var tool := PEN
var group := 1
var pick := {}                         # group -> its chosen card
var step := 1                          # the chosen height, steps over the sea
var wide := 3.0                        # the brush, cells across
var turn := 0.0                        # of the thing in hand
var large := 1.0                       # its size
var zoom := 1.6
var z := 16.0
var t := 0.0
var say := ""
var say_t := 0.0
var face: Control
var mark: MeshInstance3D
var ghost: Node3D                      # the thing in hand
var ghost_of := ""
var ghost_key := ""                    # ghost_of, the slimes with their colour
var windows = null                     # world_windows.gd: menu, list of worlds, settings, map
var in_cards := false                  # Select: the d-pad goes over the cards
var by_keys := false
var mode := ""                         # a stroke that is being made: "set" or "erase"
var done_cells := {}                   # cells this stroke has changed already
var beat := 0.0
var corner = null                      # Rectangle: its first corner
var wheel := -1                        # the tool under the stick, -1 = the wheel is shut
var y_t := -1.0
var b_t := -1.0
var b_again := 0.0
var stick_was := Vector2.ZERO
var step_t := 0.0
var send_t := 0.0
var fast := 1.0
var dice := RandomNumberGenerator.new()
var took := 0.0
var filled := 0                        # cells of the last filling
var haze: Environment = null
var held = null                        # "Move elsewhere" in the window of a figure, chest or floor switch: it stays where it is until A sets it down elsewhere
static var kept := {}                  # "world" / "room" -> what was chosen when the editor was left for a test: card, tool, brush, lens stay (2027-01-02)
const KEEP := ["group", "pick", "tool", "step", "wide", "turn", "zoom"]
func _kept_as() -> String: return "world"
func _recall() -> void:
	for k in kept.get(_kept_as(), {}): set(k, kept[_kept_as()][k])
	group = clampi(group, 0, groups.size() - 1)
func _exit_tree() -> void:
	if w == null: return
	var l := {}
	for k in KEEP: l[k] = get(k)
	kept[_kept_as()] = l

func _init() -> void: drawn.e = self
func save() -> bool: return w.write()
func _notification(what: int) -> void:      # the game is closed while the editor is open: what is not saved yet is saved (the states before the last ten saves are kept beside it)
	if what == NOTIFICATION_WM_CLOSE_REQUEST and w != null and not w.saved:
		if w.step_ != null: w.end()
		save()
func _ready() -> void:
	layer = 21
	process_mode = Node.PROCESS_MODE_ALWAYS
	w = g.own
	land = g.scape
	things = land.list()
	windows = load("res://worlds/world_windows.gd").new()
	windows.e = self
	at = Vector2(g.pos.x, g.pos.y)
	cell = World.cell_of(at.x, at.y)
	z = maxf(0.0, w.level(cell))
	step = maxi(1, roundi(z / 16.0))
	_recall()
	mark = preload("res://build_mode.gd")._sheet_for(g.world)
	face = Control.new()
	face.set_anchors_preset(Control.PRESET_FULL_RECT)
	face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	face.draw.connect(_paint)
	add_child(face)
	g.hud.visible = false
	if "note" in g and g.note != null: g.note.text = ""
	g.hero.visible = false                 # the green ring shows where he begins
	for we in g.find_children("*", "WorldEnvironment", true, false):      # from far away everything lay in the haze
		if we.environment.fog_enabled: haze = we.environment
	if haze != null: haze.fog_enabled = false
	get_tree().paused = true
	clear_veil()
	Look.sound(get_tree(), "menu_open")
	_in_hand()
	_show_mark()
	_take_pictures()
	plan = plan.slice(plan_used)
func clear_veil() -> void:             # a scene begins black and fades in while it runs; the editor stops it (out of a room it stayed black)
	if "veil" in g and g.veil != null:
		g.dark = 0.0
		g.veil.color.a = 0.0

# ---- what is chosen -----------------------------------------------------------------------------------------------------------------------------------------------------------
func cards() -> Array:                 # names of the cards of the category
	match groups[group][1]:
		"Heights": return HEIGHTS
		"Grounds": return World.KINDS
		"Ways": return WAYS
	return things[groups[group][1]].map(func(q): return q[0])
func card() -> String: return cards()[mini(pick.get(group, 0), cards().size() - 1)]
func file() -> String: return things[groups[group][1]][mini(pick.get(group, 0), cards().size() - 1)][1] if not terrain() else ""
func sown() -> bool: return file() in things.scatter and (wide > 1.5 or tool in [RECT, FILL])
func height() -> float: return step * World.CELL if step > 0 else World.BOTTOM
var groups: Array = GROUPS              # the room editor (room_editor.gd) has its own
func terrain() -> bool: return groups[group][0] == "Terrain"      # heights, grounds, ways: no things, no pictures
const ONE_A_CELL := {"Figures": "person", "Enemies": "foe", "Chests": "chest", "Crates & jars": "crate", "Ladders": "ladder", "Triggers": "plate"}      # set one at a time, one a cell, each with its window (world.gd beings); the group of each
func beings() -> bool: return ONE_A_CELL.has(groups[group][1])
func choose(to_group: int, to_card: int) -> void:
	var was_group := group
	group = posmod(to_group, groups.size())
	var was: int = pick.get(group, -1)
	pick[group] = clampi(to_card, 0, cards().size() - 1)
	corner = null
	held = null
	drawn.cancel()
	large = 1.0                            # the size of a thing the Picker took does not stay for the next card (2027-01-02: houses came 1.2 times as large after a fir)
	if not terrain() and things.get("usual", {}).has(file()):
		large = things.usual[file()][0]
		if was != pick[group] or group != was_group: turn = things.usual[file()][1]
	elif was != pick[group] or int(turn) % 45 != 0: turn = fposmod(snappedf(turn, 90.0 if beings() else 45.0), 360.0)
	_in_hand()
	_take_pictures()
	_show_mark()
func _in_hand() -> void:               # the thing hangs at the cursor
	if drawn.on(): return drawn.ghost()
	drawn.shown = ""
	var f := file() if not sown() and tool in [PEN] else ""
	var key := pic_of(things[groups[group][1]][mini(pick.get(group, 0), cards().size() - 1)]) if f != "" and beings() else f
	if key == ghost_key and (ghost != null or f == ""): return
	ghost_key = key
	if ghost != null: ghost.queue_free()
	ghost = null
	ghost_of = f
	if f == "": return
	ghost = g._model(g.assets_base, {"file": f})
	if ghost == null: return tell("This model is missing")
	if beings(): _dress(ghost, things[groups[group][1]][mini(pick.get(group, 0), cards().size() - 1)])
	g.world.add_child(ghost)
func tell(s: String) -> void:
	say = s
	say_t = 2.4

# ---- setting and erasing ------------------------------------------------------------------------------------------------------------------------------------------------------
func _where() -> Dictionary:
	match tool:
		RECT: return w.box(corner if corner != null else cell, cell)
		FILL:
			var all := w.same(cell, group != 0)
			filled = all.size()
			return all
	return w.brush(at, wide)
func _lay(where: Dictionary) -> void:
	var c := card()
	match group:
		0: pass
		1: w.paint(where, World.KINDS.find(c), step)
		2: w.way(where, [World.SHUT, World.OPEN, 0][WAYS.find(c)])
		_: _place(where)
	match c:
		"Level": w.lay(where, step)
		"Water": w.lay(where, 0)
		"Step up", "Step down":            # a cell once a stroke
			var new := {}
			for q in where: if not done_cells.has(q): new[q] = 1.0
			done_cells.merge(new)
			w.raise(new, 1 if c == "Step up" else -1)
		"Hill": w.heave(where, 3.0 if tool == PEN else 16.0)
		"Dip": w.heave(where, -3.0 if tool == PEN else -16.0)
		"Smooth": w.smooth(where)
		"Flatten": w.flatten(where, height())
		"Make steps": w.steps(where)
func _place(where: Dictionary) -> void:
	var f := file()
	if beings(): return _set_being()
	if sown():                             # a wood, a meadow of flowers: loose rows, never two in one cell
		var apart := 2
		for c in where:
			if done_cells.has(c) or w.wet(c) and not f.contains("Reeds") or land.taken(c): continue      # a wood grows round a house, not through it
			done_cells[c] = true
			if posmod(c.x + (c.y / apart % 2), apart) != 0 or c.y % apart != 0 or dice.randf() < 0.22: continue
			if not w.near(Vector2(c) * 16.0 + Vector2(8, 8), 15.0).is_empty(): continue
			w.put(f, c.x * 16.0 + 8.0 + dice.randf_range(-2, 2), c.y * 16.0 + 8.0 + dice.randf_range(-2, 2), 0.0, dice.randf_range(0, 360), dice.randf_range(0.88, 1.22))
		return
	if done_cells.has(cell) or not done_cells.is_empty() and groups[group][1] in WITH_DOOR: return      # a house: one a press, a row of houses is never meant
	done_cells[cell] = true
	if not w.inside(cell): return tell("The world ends here")
	if f == MOUTH: return _set_mouth()
	if not high_up(f) and not drawn.here().is_empty(): return tell("A house stands here")
	var p := spot()
	if w.near(p, 0.6).any(func(q): return q[0] == f and (not high_up(f) or absf(q[3] - height_of(f)) < 1.0)): return tell("It stands here already")
	if high_up(f): return w.put(f, p.x, p.y, height_of(f), turn, large, true)
	if w.wet(cell) and not ["Reeds", "Stumps", "Dead_", "Boulder", "Bollard"].any(func(v): return f.contains(v)): return tell("Not into the water")
	w.put(f, p.x, p.y, 0.0, turn, large)
	if f.contains("Hatch"):                # no grass grows through it
		var bare := {}
		for c in w.box(cell - Vector2i.ONE, cell + Vector2i.ONE): if w.ground(c) == 0 and not w.wet(c) and absf(w.level(c) - w.level(cell)) < 1.0: bare[c] = 1.0
		w.paint(bare, 1, step)
func _set_mouth() -> void:
	var m: Dictionary = land.Openings.place(w, cell, turn)
	if m.is_empty(): return tell("It needs a rock wall, three steps high")
	if w.within({m.cell: 1.0}).any(func(q): return q[0] == MOUTH): return tell("It stands here already")
	if land.mouths.values().reduce(func(a, l): return a + l.size(), 0) >= land.Openings.MOST: return tell("No more than %d cave mouths in one world" % land.Openings.MOST)
	w.put(MOUTH, m.cell.x * 16.0 + 8.0, m.cell.y * 16.0 + 8.0, m.z, m.turn, 1.0, true)
	tell("A before it: where it leads")
func _set_being() -> void:             # one a press, in the middle of the cell, not in the water, not where nobody can stand
	if not done_cells.is_empty(): return
	done_cells[cell] = true
	if not w.inside(cell): return tell("The world ends here")
	if held != null: return _set_held()
	if w.being_at(cell) != null: return
	if not _door_here().is_empty(): return tell("A door must stay free")
	var here: Array = land.walk_at(cell)
	if w.wet(cell): return tell("Not into the water")
	if here[1]: return tell("Nobody can stand here")
	var e: Array = things[groups[group][1]][mini(pick.get(group, 0), cards().size() - 1)]
	if ONE_A_CELL[groups[group][1]] == "ladder" and _ladder_turn() < 0.0: return tell("It needs a wall of two steps or more")
	var q := {"is": ONE_A_CELL[groups[group][1]], "file": e[1], "x": cell.x * 16.0 + 8.0, "y": cell.y * 16.0 + 8.0, "turn": snappedf(turn, 90.0), "name": ""}
	match q.is:
		"foe": q.type = int(e[2])
		"person":
			q.mode = e[4]
			q.range = 2
			q.says = []
		"ladder": q.merge({"turn": _ladder_turn(), "switch": -1}, true)
		"chest":                           # as a new chest of the classic room editor: EkeEke in it, always there; its mark is never given again (saves remember it)
			q.merge({"id": w.next_id, "item": "ekeeke", "gold": 0, "switch": -1})
			w.next_id += 1
		"plate":                           # a new floor switch turns the newest switch on (made for the chest set just before, as a rule), or a new one; its window opens (roomed.c: 'Floor switch set: jumping onto it turns its switch on')
			q.merge({"switch": w.switches.size() - 1 if not w.switches.is_empty() else w.new_switch(), "kind": "stays"})
	w.be(q)
	if q.is in ["chest", "plate"]: open_after = q
func _set_held() -> void:              # "Move elsewhere": it goes to this cell with its name, text, content and mark; one step back
	var q: Dictionary = held
	if q.is == "ladder" and _ladder_turn() < 0.0: return tell("It needs a wall of two steps or more")
	if w.being_at(cell) != null and w.being_at(cell) != q: return tell("Somebody stands here already")
	if not _door_here().is_empty(): return tell("A door must stay free")
	if w.wet(cell): return tell("Not into the water")
	if land.walk_at(cell)[1] and World.cell_of(q.x, q.y) != cell: return tell("Nobody can stand here")
	held = null
	var to := q.duplicate(true)
	to.x = cell.x * 16.0 + 8.0
	to.y = cell.y * 16.0 + 8.0
	to.turn = snappedf(turn, 90.0) if q.is != "ladder" else _ladder_turn()
	w.unbe(q)
	w.be(to)
	tell("Moved")
const Ladders := preload("res://worlds/ladders.gd")
func _ladder_turn() -> float: return Ladders.turn_for(land.walk_at, cell, turn)      # -1 = no wall here
func move_being(q: Dictionary) -> void:      # its window, "Move elsewhere": the card of its kind in hand, A sets it down, B leaves it where it was
	var k := 0
	for i in groups.size(): if ONE_A_CELL.get(groups[i][1], "") == q.is: k = i
	tool = PEN
	choose(k, maxi(0, things[groups[k][1]].find(g.kind_of(q))))
	turn = float(q.get("turn", 0.0))
	held = q
	tell("A sets it down, B leaves it where it was")
var open_after = null                  # the window of what was just set, once the stroke is done
func _door_here(make := false) -> Dictionary:      # A on the door of a house (the orange cell): its window; the settings are a being "door" in that cell (undo, file), made the first time
	var q = w.door_at(cell)
	if q != null: return q
	for t in w.near(at, 260.0):
		for dd in land.doors_of(t[0], Vector2(t[1], t[2]), t[4], t[5]):
			if dd.cell != cell and not (t[0] == MOUTH and dd.cell + Vector2i(dd.out) == cell): continue      # a cave mouth: also from the cell before the rock
			return _settings(t[0], dd) if make else {"is": "door"}
	return {}
func _door_of(t: Array, key_: String) -> Dictionary:      # of a house he drew out: the settings of this door
	for dd in land.doors_of(t[0], Vector2(t[1], t[2]), t[4], t[5]): if dd.key == key_: return _settings(t[0], dd)
	return {}
func _settings(f: String, dd: Dictionary) -> Dictionary:
	return w.door_at(dd.cell) if w.door_at(dd.cell) != null else {"is": "door", "file": f, "x": dd.cell.x * 16.0 + 8.0, "y": dd.cell.y * 16.0 + 8.0, "room": dd.room, "switch": -1}      # kept with the first change in its window (world_windows.gd _change), only looking is no step
func _open_being(q: Dictionary) -> void:      # as A on a figure in the classic room editor: its window
	if mode != "": _finish()
	windows.open_being(q)
func pic_of(q: Array) -> String: return q[1] + ("#%d" % int(q[2]) if q[1].begins_with("slime/") else "")      # the slimes are one model in five colours
func _dress(m: Node3D, q: Array) -> void:
	if q.size() > 2 and q[1].begins_with("slime/"): preload("res://slime.gd").dress(m, int(q[2]))
	if q[1].ends_with("/Chest.glb"):       # a chest is box and lid (chest.gd)
		var lid: Node3D = g._model(g.assets_base, {"file": q[1].get_base_dir().path_join("Chest_Lid.glb")})
		if lid != null: m.add_child(lid)
func hand_turn() -> float:            # of the thing at the cursor; the room editor turns what hangs on a wall with the wall
	if Ladders.KINDS.has(ghost_of): return _ladder_turn() if _ladder_turn() >= 0.0 else turn
	if ghost_of != MOUTH: return turn
	var m: Dictionary = land.Openings.place(w, cell, turn)
	return m.turn if not m.is_empty() else turn
func high_up(f: String) -> bool: return things.deck.has(f) or f in things.afloat      # stands at the chosen height, whatever is below
func height_of(f: String) -> float: return maxf(0.0, step * World.CELL) - float(things.deck.get(f, 0)) + (1.5 if f.contains("Log_") else 0.0)      # 1.5: as the log bridges of the island lie
func ghost_high(p: Vector2) -> float:
	if ghost_of == MOUTH:
		var m: Dictionary = land.Openings.place(w, cell, turn)
		return m.z if not m.is_empty() else maxf(0.0, w.level(cell))
	return height_of(ghost_of) if high_up(ghost_of) else maxf(0.0, land.under(p.x, p.y))
func spot() -> Vector2:                # bridges and steps: their edges on the lines of the cells, everything else in the middle of one
	var f := file()
	if f == MOUTH:
		var m: Dictionary = land.Openings.place(w, cell, turn)
		return Vector2(m.cell if not m.is_empty() else cell) * 16.0 + Vector2(8, 8)
	var dd: Dictionary = land.door_of(f, Vector2(cell) * 16.0 + Vector2(8, 8), turn, large)
	if not dd.is_empty():                  # a house that can be entered: moved so far that its door lies in the middle of a cell, as on the island
		return Vector2(cell) * 16.0 + Vector2(8, 8) + Vector2(dd.cell) * 16.0 + Vector2(8, 8) - dd.at
	if not (things.deck.has(f) or things.step.has(f)): return Vector2(cell) * 16.0 + Vector2(8, 8)
	var b: AABB = land.tell.box_of(f)
	var long := Vector2i(roundi(b.size.x / 16.0), roundi(b.size.z / 16.0))
	if int(turn) % 180 != 0: long = Vector2i(long.y, long.x)
	return Vector2(cell) * 16.0 + Vector2(0 if long.x % 2 == 0 else 8, 0 if long.y % 2 == 0 else 8)
func _erase(where: Dictionary) -> void:
	match group:
		0: w.lay(where, 0)
		1: w.paint(where.keys().filter(func(c): return not w.wet(c)).reduce(func(d, c): d[c] = 1.0; return d, {}), 0, 1)
		2: w.way(where, 0)
		_ when beings():                   # what belongs to this group: people and enemies together, chests, floor switches
			var of: Array = ["person", "foe"] if groups[group][0] == "Beings" else [ONE_A_CELL[groups[group][1]]]
			for q in w.beings_near(at, wide * 8.0 + 12.0): if q.is in of and (where.has(World.cell_of(q.x, q.y)) or Vector2(q.x, q.y).distance_to(at) < 10.0): w.unbe(q)
		_:
			for q in w.within(where): _take(q)
			if wide < 1.5 and tool != RECT:      # a large thing: it is enough to be on it
				for q in w.near(at, 260.0): if land.tell.over({"file": q[0], "x": q[1], "y": q[2], "turn": q[4], "size": q[5]}, at): _take(q)
func _take(q: Array) -> void:          # a thing goes; a house takes the settings of its door along
	for dd in land.doors_of(q[0], Vector2(q[1], q[2]), q[4], q[5]): if w.door_at(dd.cell) != null: w.unbe(w.door_at(dd.cell))
	w.take(q)
func _work() -> void:                  # one beat of a stroke
	var t0 := Time.get_ticks_usec()
	w.begin()
	if mode == "erase": _erase(_where())
	else: _lay(_where())
	land.refresh()
	if beings(): g.crowd(at, true)
	took = (Time.get_ticks_usec() - t0) / 1000.0
	_show_mark()
func press_set(what: String) -> void:
	if tool == PICKER and what == "set": return _picked()
	if mode != "": return
	if beings() and tool in [RECT, FILL]: tool = PEN
	if drawn.on():
		if tool in [RECT, FILL]: tool = PEN
		if what == "set" and tool == PEN and not drawn.busy() and drawn.part() == "" and not _door_here().is_empty(): return _open_being(_door_here(true))
		return drawn.press("erase" if tool == ERASER else what)
	if what == "set" and tool in [RECT, FILL] and not terrain() and not file() in things.scatter: tool = PEN      # a single thing: no corners (2027-01-02)
	if beings() and held == null and what == "set" and tool == PEN and w.being_at(cell) != null and w.being_at(cell).is != "door": return _open_being(w.being_at(cell))
	if groups[group][1] in WITH_DOOR and what == "set" and tool == PEN and not _door_here().is_empty(): return _open_being(_door_here(true))
	if tool == ERASER: what = "erase"
	if what == "erase": held = null
	if tool == RECT:
		if corner == null:
			corner = cell
			Look.sound(get_tree(), "move")
			return _show_mark()
	mode = what
	done_cells = {}
	beat = 0.30
	_work()
	if tool in [RECT, FILL]: _finish()
	if open_after != null:
		var q = open_after
		open_after = null
		_open_being(q)
	if tool == FILL and filled >= World.MOST: tell("Very large: press again to go on")
func _fallen() -> void:                # the ground was changed: the rock round a cave mouth is gone, then the mouth too, in the same step; nor does a ladder stand without its wall
	if not land.has_method("lost_mouths") or w.step_ == null: return
	for q in land.lost_mouths(): _take(q)
	for b in w.step_.keys(): for q in w.beings.get(b, []).duplicate(): if q.is == "ladder" and Ladders.at_wall(land.walk_at, World.cell_of(q.x, q.y), float(q.turn)).is_empty(): w.unbe(q)
func _finish() -> void:
	var set_ := mode == "set"
	mode = ""
	corner = null
	if group == 0: _fallen()
	land.refresh()
	if group == 0: g.crowd(at, true)
	if w.end():
		Look.sound(get_tree(), "select")
		if set_: _used()
	if g.has_method("settle_crowd"): g.settle_crowd()
	_show_mark()
func _picked() -> void:                # the pipette: height, ground, thing or being
	if beings() or w.being_at(cell) != null and w.being_at(cell).is != "door" and not terrain():
		var q = w.being_at(cell)
		if q == null: return tell("Nobody stands here")
		var e: Array = g.kind_of(q)
		var k := 0
		for i in groups.size(): if ONE_A_CELL.get(groups[i][1], "") == q.is: k = i
		tool = PEN
		choose(k, maxi(0, things[groups[k][1]].find(e)))
		turn = float(q.get("turn", 0.0))
		return
	if not terrain():
		if not drawn.here().is_empty(): return drawn.picked(drawn.here())
		var l := w.near(at, 40.0).filter(func(q): return Vector2(q[1], q[2]).distance_to(at) < 12.0 or land.tell.over({"file": q[0], "x": q[1], "y": q[2], "turn": q[4], "size": q[5]}, at))
		if l.is_empty(): return tell("Nothing stands here")
		for k in range(3, groups.size()):
			for i in things[groups[k][1]].size():
				if things[groups[k][1]][i][1] != l[0][0]: continue
				wide = 1.0
				tool = PEN
				choose(k, i)
				turn = l[0][4]
				large = l[0][5]
				return
		return
	step = maxi(0, roundi(w.level(cell) / 16.0))
	if group == 1: pick[1] = w.ground(cell)
	tool = PEN
	tell("Height %d, %s" % [step, "water" if w.wet(cell) else World.KINDS[w.ground(cell)]])
	Look.sound(get_tree(), "select")
	_show_mark()
func back(again: bool) -> void:
	if corner != null: corner = null
	elif drawn.cancel(): tell("Taken back")
	elif held != null:
		held = null
		tell("It stays where it is")
	elif w.redo() if again else w.undo():
		land.refresh()
		g.crowd(at, true)
		if g.has_method("settle_crowd"): g.settle_crowd()
		tell("Done again" if again else "Taken back")
		Look.sound(get_tree(), "move")
	else: tell("Nothing to do again" if again else "Nothing to take back")
	_show_mark()

# ---- hands ----------------------------------------------------------------------------------------------------------------------------------------------------------------
var pulled := [false, false]
func _input(ev: InputEvent) -> void:
	var k := ""
	if ev is InputEventKey or ev is InputEventJoypadButton: by_keys = ev is InputEventKey
	if windows.typing and ev is InputEventKey and ev.pressed:
		get_viewport().set_input_as_handled()
		return windows.letter(ev)
	if ev is InputEventJoypadButton and Pad.mine(ev) and ev.pressed:
		k = {JOY_BUTTON_A: "a", JOY_BUTTON_B: "b", JOY_BUTTON_X: "x", JOY_BUTTON_Y: "y", JOY_BUTTON_LEFT_SHOULDER: "l", JOY_BUTTON_RIGHT_SHOULDER: "r", JOY_BUTTON_BACK: "select", JOY_BUTTON_START: "start", JOY_BUTTON_LEFT_STICK: "l3", JOY_BUTTON_RIGHT_STICK: "r3"}.get(ev.button_index, "")
	elif ev is InputEventJoypadMotion and Pad.mine(ev) and ev.axis in [JOY_AXIS_TRIGGER_LEFT, JOY_AXIS_TRIGGER_RIGHT]:
		var side: int = 0 if ev.axis == JOY_AXIS_TRIGGER_LEFT else 1
		if ev.axis_value > 0.6 and not pulled[side]: k = ["l2", "r2"][side]
		if ev.axis_value > 0.6 or ev.axis_value < 0.3: pulled[side] = ev.axis_value > 0.6
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		k = {KEY_ENTER: "a", KEY_SPACE: "a", KEY_X: "x", KEY_DELETE: "x", KEY_TAB: "y", KEY_Z: "b", KEY_BACKSPACE: "b", KEY_Y: "redo", KEY_Q: "l", KEY_E: "r", KEY_1: "l2", KEY_2: "r2", KEY_C: "select", KEY_F5: "start", KEY_ESCAPE: "l3", KEY_M: "r3"}.get(ev.keycode, "")
	get_viewport().set_input_as_handled()
	press(k)
func down(b: int, k: int) -> bool: return Pad.pressed(b) or not windows.typing and Input.is_key_pressed(k)
func press(k: String) -> void:
	if k == "" or is_queued_for_deletion(): return
	if windows.what != "": return windows.press(k)
	if in_cards: return _press_cards(k)
	if mode != "" and k in ["b", "redo", "y", "select", "start", "l3", "r3"]: _finish()      # a stroke that is still going on ends first, else it went on behind the window
	match k:
		"a": press_set("set")
		"x": press_set("erase")
		"y": y_t = 0.0
		"b":
			b_t = 0.0
			b_again = 0.0
		"redo": back(true)
		"l", "r", "l2", "r2" when drawn.on(): drawn.keys(k)
		"l", "r":
			step = clampi(step + (1 if k == "r" else -1), 0, World.TOP)
			Look.sound(get_tree(), "move")
		"l2", "r2":
			if not terrain() and int(things.get("usual", {}).get(file(), [1.0, 0])[1]) % 90 != 0: turn = fposmod(turn + (90.0 if k == "l2" else -90.0), 360.0)      # the great tree: its door looks askew in the model
			elif not terrain() and not file() in things.scatter: turn = fposmod(snappedf(turn, 90.0 if beings() else 45.0) + (1.0 if k == "l2" else -1.0) * (90.0 if beings() else 45.0), 360.0)      # figures: the four facings of the game
			else: wide = clampf(wide + (1.0 if wide < 12 else 4.0 if wide < 40 else 10.0) * (1.0 if k == "r2" else -1.0), 1.0, 80.0)
			_in_hand()
			_show_mark()
		"select":
			_show_all()
		"start": test()
		"l3": windows.open("menu")
		"r3": windows.open("map")
# ---- "Show all" (Select), as in the classic room editor (user 2027-01-02: 'ja 1 und 2 gleich'): every card of a category on one page, above them those used last ("Recent"); L1 / R1 another category, A takes, B leaves all as it was ----
var all_group := 0                     # the category that is shown
var all_card := 0
var in_recent := false                 # the choice stands in the row "Recent"
var all_top := 0                       # first row shown
static var recent_ := {}               # "world" / "room" / "dungeon" -> [[name of the category, card], ..], the last one used first
const RECENT := 10
const CARD_SIZE := Vector2(118, 100)
const GAP := 8.0
func recent() -> Array: return recent_.get(_kept_as(), []).filter(func(q): return groups.any(func(v): return v[1] == q[0]))
func _used() -> void:                  # the card in hand was set: to the front
	var l: Array = recent_.get_or_add(_kept_as(), [])
	var q := [groups[group][1], mini(pick.get(group, 0), cards().size() - 1)]
	l.erase(q)
	l.push_front(q)
	if l.size() > RECENT: l.pop_back()
func cards_of(k: int) -> Array:
	match groups[k][1]:
		"Heights": return HEIGHTS
		"Grounds": return World.KINDS
		"Ways": return WAYS
	return things[groups[k][1]].map(func(q): return q[0])
func _show_all() -> void:
	in_cards = true
	step_t = 0.3
	all_group = group
	all_card = mini(pick.get(group, 0), cards().size() - 1)
	in_recent = false
	all_top = 0
	_follow_all()
	_take_pictures()
	Look.sound(get_tree(), "menu_open")
func _all_cols() -> int: return maxi(1, int((face.size.x - 32.0 + GAP) / (CARD_SIZE.x + GAP)))
func _all_rows() -> int: return maxi(1, int((face.size.y - ROW * 2.0 - 82.0 - (0.0 if recent().is_empty() else 34.0) + GAP) / (CARD_SIZE.y + GAP)) - (0 if recent().is_empty() else 1))
func _all_size() -> Vector2:           # the cards fill the page
	var rows := _all_rows() + (0 if recent().is_empty() else 1)
	return Vector2((face.size.x - 36.0 + GAP) / _all_cols() - GAP, minf(128.0, (face.size.y - ROW * 2.0 - 82.0 - (0.0 if recent().is_empty() else 34.0) + GAP) / rows - GAP))
func _all_y() -> float: return ROW + 74.0 + (0.0 if recent().is_empty() else _all_size().y + 34.0)      # where the grid begins
func _follow_all() -> void:            # the chosen card stays in sight
	var at_ := all_card / _all_cols()
	all_top = clampi(all_top, at_ - _all_rows() + 1, at_)
func _press_cards(k: String) -> void:
	match k:
		"a":
			var q := [groups[all_group][1], all_card]
			if in_recent: q = recent()[mini(all_card, recent().size() - 1)]
			in_cards = false
			for i in groups.size(): if groups[i][1] == q[0]: choose(i, q[1])
			Look.sound(get_tree(), "select")
		"b", "select":
			in_cards = false
			Look.sound(get_tree(), "move")
		"l", "l2", "r", "r2":
			all_group = posmod(all_group + (1 if k in ["r", "r2"] else -1), groups.size())
			all_card = mini(pick.get(all_group, 0), cards_of(all_group).size() - 1)
			in_recent = false
			_follow_all()
			_take_pictures()
			Look.sound(get_tree(), "move")
		"start":
			in_cards = false
			test()
		"l3":
			in_cards = false
			windows.open("menu")
func _card_step(d: Vector2) -> void:
	var n := recent().size() if in_recent else cards_of(all_group).size()
	var per := _all_cols()
	if d.x != 0: all_card = clampi(all_card + int(d.x), 0, n - 1)
	elif in_recent:
		if d.y < 0: return
		in_recent = false                  # down into the grid, the same column
		all_card = mini(all_top * per + all_card, cards_of(all_group).size() - 1)
	elif d.y < 0 and all_card < per:
		if recent().is_empty(): return
		in_recent = true
		all_card = mini(all_card, recent().size() - 1)
	elif d.y < 0: all_card -= per
	elif all_card / per < (n - 1) / per: all_card = mini(all_card + per, n - 1)
	if not in_recent: _follow_all()
	Look.sound(get_tree(), "move")
func _paint_card(c: Rect2, k: int, i: int, on: bool) -> void:      # card i of category k; on = it is the one
	var name := str(cards_of(k)[i])
	plate(c, CARD if not on else Color("454c70"), GOLD if on else Color(0, 0, 0, 0))
	if groups[k][0] != "Terrain":
		var pic = pics.get(pic_of(things[groups[k][1]][i]))
		var high := c.size.y - 23.0
		var wd := high * 88.0 / 69.0
		if pic != null: face.draw_texture_rect(pic, Rect2(c.position + Vector2((c.size.x - wd) / 2.0, 3), Vector2(wd, high)), false)
		var px := 12
		while px > 9 and long_(name, px) > c.size.x - 8.0: px -= 1      # a long name is written smaller, not cut off
		text(c.position + Vector2(5, c.size.y - 6), name, px, TXT, c.size.x - 8)
		return
	var mid := Vector2(c.position.x + 24.0, c.get_center().y) if c.size.y < 70.0 else Vector2(c.get_center().x, c.position.y + 38.0)
	var box := Rect2(mid - Vector2(16, 16), Vector2(32, 32))
	match groups[k][1]:
		"Grounds": plate(box, [Color("4c9a3c"), Color("bd8350"), Color("e6d596"), Color("8b7861"), Color("a3a3a8")][i], Color(0, 0, 0, 0.4), 6, 1)
		"Heights": _sign(mid, name)
		_: plate(box, [Color("c23a33"), Color("4c9a3c"), Color("6f7690")][i], Color(0, 0, 0, 0.4), 6, 1)
	if c.size.y < 70.0: text(c.position + Vector2(48, 33), name, 15)
	else: text(Vector2(c.get_center().x - long_(name, 14) / 2.0, c.end.y - 12), name, 14)
func _paint_all() -> void:
	var size := face.size
	var card_ := _all_size()
	face.draw_rect(Rect2(0, ROW, size.x, size.y - ROW * 2.0), PANEL)
	var x := 16.0                          # the categories, the shown one in gold
	var y := ROW + 9.0
	for i in groups.size():
		var wd := long_(groups[i][1], 14) + 18.0
		if x + wd > size.x - 16.0:
			x = 16.0
			y += 29.0
		plate(Rect2(x, y, wd, 24), GOLD if i == all_group else CARD, Color(0, 0, 0, 0), 7)
		text(Vector2(x + 9, y + 17), groups[i][1], 14, BACK if i == all_group else TXT)
		x += wd + 6.0
	var l := recent()
	if not l.is_empty():
		text(Vector2(16, ROW + 84), "Recent", 14, DIM)
		for i in mini(l.size(), _all_cols()):
			for k in groups.size(): if groups[k][1] == l[i][0]: _paint_card(Rect2(Vector2(16 + i * (card_.x + GAP), ROW + 92), card_), k, l[i][1], in_recent and i == all_card)
	var per := _all_cols()
	var n := cards_of(all_group).size()
	var rows := _all_rows()
	for i in range(all_top * per, mini(n, (all_top + rows) * per)):
		_paint_card(Rect2(Vector2(16 + (i % per) * (card_.x + GAP), _all_y() + (i / per - all_top) * (card_.y + GAP)), card_), all_group, i, not in_recent and i == all_card)
	if n > rows * per:                     # how far down
		var tall := rows * (card_.y + GAP) - GAP
		var all := (n - 1) / per + 1
		face.draw_rect(Rect2(size.x - 9, _all_y(), 4, tall), CARD)
		face.draw_rect(Rect2(size.x - 9, _all_y() + tall * all_top / all, 4, tall * rows / all), GOLD)
func dir() -> Vector2:
	if down(JOY_BUTTON_DPAD_UP, KEY_UP): return Vector2(0, -1)
	if down(JOY_BUTTON_DPAD_DOWN, KEY_DOWN): return Vector2(0, 1)
	if down(JOY_BUTTON_DPAD_RIGHT, KEY_RIGHT): return Vector2(1, 0)
	if down(JOY_BUTTON_DPAD_LEFT, KEY_LEFT): return Vector2(-1, 0)
	if windows.what == "" and not in_cards and wheel < 0: return Vector2.ZERO
	var s := Vector2(Pad.axis(JOY_AXIS_LEFT_X), Pad.axis(JOY_AXIS_LEFT_Y))
	if s.length() < 0.5: return Vector2.ZERO
	return Vector2(signf(s.x), 0) if absf(s.x) > absf(s.y) else Vector2(0, signf(s.y))
func again(d: Vector2, dt: float, every: float) -> bool:
	var go := d != Vector2.ZERO and (d != stick_was or step_t <= 0.0)
	if d == Vector2.ZERO: step_t = 0.0
	elif go: step_t = 0.28 if d != stick_was else every
	step_t -= dt
	stick_was = d
	return go

func _process(dt: float) -> void:
	t += dt
	say_t = maxf(0.0, say_t - dt)
	if windows.what != "": windows.tick(dt)
	elif in_cards:
		var d := dir()
		if again(d, dt, 0.10): _card_step(d)
	else: _hands(dt)
	send_t += dt
	if send_t > 0.12 or mode == "":
		land.send()
		send_t = 0.0
	z = lerpf(z, maxf(0.0, w.level(cell)), clampf(dt * 6.0, 0.0, 1.0))
	g.crowd(at)
	_look()
	if drawn.on(): drawn.ghost()
	if ghost != null:
		ghost.visible = windows.what == "" and not in_cards
		if drawn.on(): pass
		else:
			var p := spot()
			ghost.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(hand_turn())).scaled(Vector3.ONE * large), g._at(p.x, p.y, ghost_high(p) + 2.0 + 1.2 * sin(t * 5.0)))
	face.queue_redraw()
	_follow_plan()
func _hands(dt: float) -> void:
	if y_t >= 0.0:                         # Y: a tap = the next tool, held = the wheel
		y_t += dt
		var held := down(JOY_BUTTON_Y, KEY_TAB)
		if y_t > 0.25 and held and wheel < 0: wheel = tool
		if wheel >= 0:
			var s := Vector2(Pad.axis(JOY_AXIS_LEFT_X), Pad.axis(JOY_AXIS_LEFT_Y))
			if s.length() < 0.5: s = dir()
			if s.length() > 0.5:
				var best := -2.0
				for i in WHEEL.size():
					var fit := s.normalized().dot(Vector2.from_angle(-PI / 2 + i * TAU / WHEEL.size()))
					if fit > best:
						best = fit
						wheel = i
		if not held and wheel == WHEEL.size() - 1:
			wheel = -1
			y_t = -1.0
			back(false)
		elif not held:
			tool = wheel if wheel >= 0 else (tool + 1) % TOOLS.size()
			wheel = -1
			y_t = -1.0
			corner = null
			Look.sound(get_tree(), "move")
			_in_hand()
			_show_mark()
		return
	if b_t >= 0.0:
		b_t += dt
		if not (down(JOY_BUTTON_B, KEY_Z) or Input.is_key_pressed(KEY_BACKSPACE)):
			if b_again == 0.0: back(false)
			b_t = -1.0
		elif b_t > 0.45 and b_t > b_again:
			b_again = b_t + 0.40
			back(true)
	# the cursor: the stick runs, faster the farther the lens is back and the longer it is held; the d-pad goes cell by cell
	var s := Vector2(Pad.axis(JOY_AXIS_LEFT_X), Pad.axis(JOY_AXIS_LEFT_Y)) + Vector2(int(Input.is_key_pressed(KEY_D)) - int(Input.is_key_pressed(KEY_A)), int(Input.is_key_pressed(KEY_S)) - int(Input.is_key_pressed(KEY_W)))
	var a := deg_to_rad(g.yaw)
	var was := cell
	fast = minf(2.2, fast + dt * 0.9) if s.length() > 0.9 else 1.0
	if s.length() > 0.2: go(at + (Vector2(cos(a), -sin(a)) * s.x - Vector2(-sin(a), -cos(a)) * s.y).limit_length(1.0) * 110.0 * zoom * fast * dt)
	var d := dir()
	if again(d, dt, 0.07):
		var v := Vector2(cos(a), -sin(a)) * (d.x - d.y) - Vector2(-sin(a), -cos(a)) * (d.x + d.y)
		go((Vector2(cell) + Vector2(0.5, 0.5) + (Vector2(signf(v.x), 0) if absf(v.x) > absf(v.y) else Vector2(0, signf(v.y)))) * 16.0)
	var rx := Pad.axis(JOY_AXIS_RIGHT_X)
	var ry := Pad.axis(JOY_AXIS_RIGHT_Y) + 0.8 * (int(Input.is_key_pressed(KEY_MINUS)) - int(Input.is_key_pressed(KEY_PLUS)))
	if absf(rx) > 0.2: g.yaw -= rx * 110.0 * dt
	if absf(ry) > 0.2: zoom = clampf(zoom * (1.0 + ry * 1.6 * dt), 0.7, 14.0)
	drawn.tick(down(JOY_BUTTON_A, KEY_ENTER) or Input.is_key_pressed(KEY_SPACE))
	if mode == "": return
	if not (down(JOY_BUTTON_A, KEY_ENTER) or Input.is_key_pressed(KEY_SPACE) if mode == "set" and tool != ERASER else down(JOY_BUTTON_A, KEY_ENTER) or down(JOY_BUTTON_X, KEY_X) or Input.is_key_pressed(KEY_DELETE)): return _finish()
	beat -= dt
	if cell != was and not (group == 0 and mode == "set" and card() in SLOW) or beat <= 0.0 and group == 0 and mode == "set" and card() in SLOW:
		beat = 0.07
		_work()
func go(to: Vector2) -> void:
	at = to.clamp(Vector2(40, 40), Vector2(w.size) * 16.0 - Vector2(40, 40))
	var c := World.cell_of(at.x, at.y)
	if c == cell: return
	cell = c
	_show_mark()

func test() -> void:                   # as START in the classic editor: what was made is kept and Nigel goes
	var to := cell
	for far in 40:                         # the nearest place he can stand
		for c in w.box(cell - Vector2i(far, far), cell + Vector2i(far, far)):
			if maxi(absi(c.x - cell.x), absi(c.y - cell.y)) == far and not land.walk_at(c)[1]:
				to = c
				far = 99
				break
		if far == 99: break
	if land.walk_at(to)[1]: return tell("Nobody can stand here")
	if not w.saved and not w.write(): tell("Could not be saved")
	g.set_down(Vector2(to) * 16.0 + Vector2(8, 8))
	close()
func close() -> void:
	land.send()
	mark.queue_free()
	if ghost != null: ghost.queue_free()
	if studio != null: studio.queue_free()
	g.hud.visible = true
	g.hero.visible = true
	if haze != null: haze.fog_enabled = true
	for k in ["jump_held", "act_held", "x_held", "dodge_held"]: if k in g: g.set(k, true)
	get_tree().paused = false
	g._update_camera()
	g.editor = null
	queue_free()

# ---- the lens and the cursor ----------------------------------------------------------------------------------------------------------------------------------------------------
func _look() -> void:                  # as in the classic game, over the cursor, which stands in the middle of the free part of the picture
	var cam: Camera3D = g.cam
	var b := Basis.from_euler(Vector3(deg_to_rad(g.OLD_PITCH), deg_to_rad(g.yaw), 0))
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = g.OLD_HIGH * zoom
	g.target = Vector3(at.x - g.ORIGIN.x, z + g.FLOOR, at.y - g.ORIGIN.y) / g.CELL
	var high := maxf(1.0, face.size.y)
	cam.transform = Transform3D(b, g.target + b * Vector3(WIDTH / 2.0 / high * cam.size, 0, g.OLD_BACK + 9.0 * maxf(0.0, zoom - 1.0)))
	cam.far = maxf(cam.far, 60.0 + 40.0 * zoom)
	if g.dof: g.dof.dof_blur_far_enabled = false
	land.follow(Vector3(at.x, at.y, z), Vector3(cam.position.x * 16.0 + g.ORIGIN.x, cam.position.z * 16.0 + g.ORIGIN.y, cam.position.y * 16.0 - g.FLOOR))

func _quad(s: SurfaceTool, p: Array, col: Color) -> void:
	for k in [0, 1, 2, 0, 2, 3]:
		s.set_color(col)
		s.add_vertex(p[k])
func _show_mark() -> void:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var col := Color(1.0, 0.35, 0.30) if tool == ERASER or mode == "erase" else Color(1.0, 0.86, 0.30)
	var line := 0.9 + 0.55 * zoom
	var edge := func(c: Vector2i, d: Vector2i, thick: float, colour: Color, up: float) -> void:
		var h: float = maxf(w.level(c), World.SEA) + up
		var p := Vector2(c) * 16.0
		var r := Rect2(p, Vector2(16, thick)) if d.y < 0 else Rect2(p + Vector2(0, 16 - thick), Vector2(16, thick)) if d.y > 0 else Rect2(p, Vector2(thick, 16)) if d.x < 0 else Rect2(p + Vector2(16 - thick, 0), Vector2(thick, 16))
		_quad(s, [g._at(r.position.x, r.position.y, h), g._at(r.end.x, r.position.y, h), g._at(r.end.x, r.end.y, h), g._at(r.position.x, r.end.y, h)], colour)
	var area := w.box(drawn.rect().position, drawn.rect().end - Vector2i.ONE) if drawn.on() and drawn.busy() else {} if drawn.on() else {} if tool in [FILL, PICKER] or not terrain() and ghost != null and tool == PEN else _where()
	for c in area:
		for d in [Vector2i(0, -1), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(1, 0)]:
			if not area.has(c + d):
				edge.call(c, d, line * 1.7, Color(0.10, 0.06, 0.20, 0.9), 1.2)
				edge.call(c, d, line, col, 1.4)
	if group == 2:                         # what is shut lies in red, round the cursor
		for y in range(-18, 19):
			for x in range(-18, 19):
				var c := cell + Vector2i(x, y)
				if not w.has(c) or w.wet(c) or not land.walk_at(c)[1]: continue
				var p := Vector2(c) * 16.0 + Vector2(1, 1)
				var h := w.level(c) + 1.0
				_quad(s, [g._at(p.x, p.y, h), g._at(p.x + 14, p.y, h), g._at(p.x + 14, p.y + 14, h), g._at(p.x, p.y + 14, h)], Color(0.95, 0.12, 0.10, 0.36))
	if groups[group][1] in WITH_DOOR:      # the doors (houses.json): an orange frame, that of the house in hand too
		var doors := []
		for q in w.near(at, 420.0):
			for dd in land.doors_of(q[0], Vector2(q[1], q[2]), q[4], q[5]): doors.append(dd.cell + (Vector2i(dd.out) if q[0] == MOUTH else Vector2i.ZERO))      # of a cave mouth the cell before the rock
		if drawn.on() and drawn.busy():
			for v in drawn.Kit.doors(drawn.file_now()): doors.append(World.cell_of(drawn.middle(drawn.rect()).x + v[0].x, drawn.middle(drawn.rect()).y + v[0].y))
		elif ghost != null and tool == PEN and ghost_of != MOUTH:
			var dd: Dictionary = land.door_of(ghost_of, spot(), turn, large)
			if not dd.is_empty(): doors.append(dd.cell)
		for c in doors:
			for d in [Vector2i(0, -1), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(1, 0)]: edge.call(c, d, line * 1.6, Color(1.0, 0.55, 0.15), 1.3)
	var home := World.cell_of(w.start.x, w.start.y)
	for d in [Vector2i(0, -1), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(1, 0)]: edge.call(home, d, line * 1.6, Color(0.25, 0.95, 0.40), 1.3)
	for d in [Vector2i(0, -1), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(1, 0)]:
		edge.call(cell, d, line * 1.5, Color(0.10, 0.06, 0.20, 0.95), 1.5)
		edge.call(cell, d, line * 0.8, Color.WHITE, 1.6)
	mark.mesh = s.commit()

# ---- pictures of the things, one after the other ---------------------------------------------------------------------------------------------------------------------------------
static var pics := {}
func _wants_pictures() -> bool: return in_cards and not recent().is_empty() or groups[all_group if in_cards else group][0] != "Terrain"
var studio: SubViewport = null
var at_work := false
func _take_pictures() -> void:
	if at_work or not _wants_pictures(): return
	at_work = true
	if studio == null:
		studio = preload("res://build_mode.gd")._studio_for(self)
		for i in 3: await get_tree().process_frame      # its first picture was taken before its lens stood where it should: the first card was cut off (2027-01-02)
		if not is_inside_tree(): return
	while true:
		var f := ""
		var q_: Array = []
		var l: Array = things[groups[all_group if in_cards else group][1]] if groups[all_group if in_cards else group][0] != "Terrain" else []
		if in_cards: for v in recent(): if things.has(v[0]): l = [things[v[0]][v[1]]] + l      # "Recent" may show cards of categories nobody has opened yet
		for q in l:
			if not pics.has(pic_of(q)):
				f = pic_of(q)
				q_ = q
				break
		if f == "": break
		pics[f] = null
		var m: Node3D = g._model(g.assets_base, {"file": q_[1]})
		if m != null:
			_dress(m, q_)
			var pic = await preload("res://build_mode.gd")._portrait(studio, m)
			if pic == null or not is_inside_tree(): pics.erase(f)      # left in the middle of it: the next editor takes it (2027-01-02: such a card stayed empty until the game was closed)
			if not is_inside_tree(): return
			pics[f] = pic
			m.queue_free()
		await get_tree().process_frame
		if not is_inside_tree(): return
	at_work = false

# ---- the picture -----------------------------------------------------------------------------------------------------------------------------------------------------------------
var font: Font = ThemeDB.fallback_font
func long_(s: String, px: int) -> float: return font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
func text(p: Vector2, s: String, px := 17, col := TXT, most := -1.0) -> void: face.draw_string(font, p, s, HORIZONTAL_ALIGNMENT_LEFT, most, px, col)
func plate(r: Rect2, col: Color, rim := Color(0, 0, 0, 0), round_ := 8, thick := 2) -> void:
	var b := StyleBoxFlat.new()
	b.bg_color = col
	b.border_color = rim
	b.set_border_width_all(thick if rim.a > 0.0 else 0)
	b.set_corner_radius_all(round_)
	b.anti_aliasing = true
	face.draw_style_box(b, r)
func key(p: Vector2, s: String, gold := false) -> float:      # a button, its width
	var wd := maxf(24.0, long_(s, 14) + 14.0)
	plate(Rect2(p.x, p.y - 12, wd, 24), BACK, GOLD if gold else DIM, 6, 1)
	text(Vector2(p.x + (wd - long_(s, 14)) / 2.0, p.y + 5), s, 14, GOLD if gold else TXT)
	return wd
func keys(l: Array, r: Rect2) -> void:      # [button, key, what]; from the left, closer together when there are many
	var gap := 18.0
	var all := 999999.0
	while gap > 5.0:
		all = 0.0
		for q in l: all += maxf(24.0, long_(q[1] if by_keys else q[0], 14) + 14.0) + 6.0 + long_(q[2], 15) + gap
		if all < r.size.x: break
		gap -= 1.0
	var x := r.position.x
	for q in l:
		x += key(Vector2(x, r.position.y + r.size.y / 2.0), q[1] if by_keys else q[0]) + 6.0
		text(Vector2(x, r.position.y + r.size.y / 2.0 + 5), q[2], 15)
		x += long_(q[2], 15) + gap
func _per_row() -> int: return 3 if not terrain() else 2
func _paint() -> void:
	var size := face.size
	# above: the world, what stands at the cursor
	plate(Rect2(0, 0, size.x, ROW), BACK, Color(0, 0, 0, 0), 0)
	text(Vector2(16, 29), w.name + ("" if w.saved else " *"), 19, GOLD)
	var x := 32.0 + long_(w.name + " *", 19)
	var h := w.level(cell) / 16.0
	text(Vector2(x, 29), "%d, %d     %s     %s" % [cell.x, cell.y, "Water" if w.wet(cell) else World.KINDS[w.ground(cell)], "" if w.wet(cell) else "height " + String.num(h, 1).trim_suffix(".0")], 16, DIM)
	x = size.x - 16.0 - long_("Test world", 17)
	text(Vector2(x, 29), "Test world", 17, GOLD)      # 'Test room' in the classic room editor
	var ks := "F5" if by_keys else "Start"
	x -= maxf(24.0, long_(ks, 14) + 14.0) + 8.0
	key(Vector2(x, 23), ks, true)
	for q in [["Redo", not w.back_.is_empty()], ["Undo", not w.log_.is_empty()]]:
		x -= long_(q[0], 16) + 22.0
		text(Vector2(x, 29), q[0], 16, TXT if q[1] else Color(DIM, 0.4))
	# right: category and cards
	var r := Rect2(size.x - WIDTH, ROW, WIDTH, size.y - ROW * 2.0)
	plate(r, PANEL, Color(0, 0, 0, 0), 0)
	plate(Rect2(r.position + Vector2(12, 12), Vector2(WIDTH - 24, 50)), CARD, GOLD if in_cards else Color(0, 0, 0, 0))
	face.draw_rect(Rect2(r.position + Vector2(12, 18), Vector2(4, 38)), GOLD)
	text(r.position + Vector2(28, 31), groups[group][0], 13, DIM)
	text(r.position + Vector2(28, 52), groups[group][1], 19)
	for q in [[WIDTH - 72, "L1" if not by_keys else "Q"], [WIDTH - 44, "R1" if not by_keys else "E"]] if in_cards else []: text(r.position + Vector2(q[0], 43), q[1], 14, GOLD)
	var l := cards()
	var per := _per_row()
	var tall := 92.0 if not terrain() else 54.0
	var wd := (WIDTH - 24.0 - 8.0 * (per - 1)) / per
	var seen := int((r.size.y - 76.0 - 150.0) / (tall + 8.0))
	var mine: int = pick.get(group, 0)
	var top := clampi(mine / per - seen + 2, 0, maxi(0, (l.size() - 1) / per + 1 - seen))
	for i in range(top * per, mini(l.size(), (top + seen) * per)):
		var c := Rect2(r.position + Vector2(12 + (i % per) * (wd + 8.0), 74 + (i / per - top) * (tall + 8.0)), Vector2(wd, tall))
		_paint_card(c, group, i, i == mine)
	# below the cards: height, brush and tool, always in the same place
	var y := r.end.y - 140.0
	face.draw_line(Vector2(r.position.x + 12, y), Vector2(r.end.x - 12, y), CARD, 2.0)
	var round_: bool = terrain() or file() in things.scatter
	for q in (drawn.lines() + [["Tool", TOOLS[tool], "Y", "Tab"]] if drawn.on() else []) + [["Height", "Water" if step == 0 else str(step), "L1 R1", "Q E"], ["Brush", "1 cell" if wide < 1.5 else "%d cells" % int(wide), "L2 R2", "1 2"] if round_ else ["Facing", FACINGS.get(int(snappedf(turn, 90.0)) % 360, "SW"), "L2 R2", "1 2"] if beings() else ["Turn", "%d°" % int(turn), "L2 R2", "1 2"], ["Tool", TOOLS[tool], "Y", "Tab"]].slice(0, 0 if drawn.on() else 3):
		y += 32.0
		text(Vector2(r.position.x + 16, y - 6), q[0], 16, DIM)
		text(Vector2(r.position.x + 90, y - 6), q[1], 17)
		var kk: String = q[3] if by_keys else q[2]
		key(Vector2(r.end.x - 16 - maxf(24.0, long_(kk, 14) + 14.0), y - 12), kk)
	text(Vector2(r.position.x + 16, r.end.y - 14), drawn.help() if drawn.on() else {"Chests": "A on a chest: its window (content, gold, when it is there)", "Triggers": "A on a floor switch: its window (which switch, how it works)", "Crates & jars": "He can lift, carry and throw them", "Ladders": "Before a wall of two steps or more"}.get(groups[group][1], "A on a figure or enemy: its window") if beings() else HELP.get(card(), "Hold A: sown wherever the brush goes" if sown() else "Stands at the chosen height (L1 / R1)" if not terrain() and high_up(file()) else ("Set before a rock wall, then A: where it leads" if file() == MOUTH else "The orange cell is its door, A on it: its window" if not land.door_of(file(), Vector2.ZERO, 0.0, 1.0).is_empty() else "This one cannot be entered yet") if groups[group][1] in WITH_DOOR else ""), 13, DIM, WIDTH - 28)
	# below: the buttons
	plate(Rect2(0, size.y - ROW, size.x, ROW), BACK, Color(0, 0, 0, 0), 0)
	var b := [["A", "Enter", "Set" if tool != RECT else "First corner" if corner == null else "Second corner"], ["X", "X", "Erase"], ["Y", "Tab", "Tool, hold: wheel"], ["B", "Z", "Undo, hold: redo"], ["Select", "C", "Show all"], ["R3", "M", "Map"], ["L3", "Esc", "Menu"]]
	if tool == PICKER: b[0][2] = "Take"
	elif held != null:
		b[0][2] = "Set down"
		b[3][2] = "Leave it"
	elif beings() and w.being_at(cell) != null: b[0][2] = "Edit"
	elif drawn.on() and tool != ERASER: b[0][2] = drawn.a_word()
	if in_cards: b = [["D-pad", "Arrows", "Choose"], ["L1 R1", "Q E", "Category"], ["A", "Enter", "Take"], ["B", "Z", "Close"]]
	if in_cards: _paint_all()
	if windows.what != "": b = windows.keys()
	keys(b, Rect2(16, size.y - ROW, size.x - 32, ROW))
	if wheel >= 0: _paint_wheel(Vector2((size.x - WIDTH) / 2.0, size.y / 2.0))
	if drawn.on() and drawn.busy():
		var ws := long_(drawn.words(), 20) + 40.0
		plate(Rect2((size.x - WIDTH - ws) / 2.0, ROW + 20.0, ws, 42.0), BACK, GOLD, 10, 1)
		text(Vector2((size.x - WIDTH - ws) / 2.0 + 20.0, ROW + 48.0), drawn.words(), 20, GOLD)
	if say_t > 0.0 and say != "":
		var ws := long_(say, 18) + 40.0
		plate(Rect2((size.x - WIDTH - ws) / 2.0, size.y - ROW - 62.0, ws, 42.0), BACK, GOLD, 10, 1)
		text(Vector2((size.x - WIDTH - ws) / 2.0 + 20.0, size.y - ROW - 35.0), say, 18)
	if windows.what != "": windows.paint()
func _paint_wheel(mid: Vector2) -> void:
	face.draw_circle(mid, 150.0, Color(BACK, 0.92), true, -1.0, true)
	for i in WHEEL.size():
		var p := mid + Vector2.from_angle(-PI / 2 + i * TAU / WHEEL.size()) * 100.0
		face.draw_circle(p, 38.0, GOLD if i == wheel else CARD, true, -1.0, true)
		text(p + Vector2(-long_(WHEEL[i], 14) / 2.0, 5), WHEEL[i], 14, BACK if i == wheel else TXT)
func _sign(p: Vector2, s: String) -> void:      # a small drawing for each of the heights
	var l: Array = {"Level": [[-14, 4], [14, 4]], "Step up": [[-14, 8], [0, 8], [0, -6], [14, -6]], "Step down": [[-14, -6], [0, -6], [0, 8], [14, 8]], "Hill": [[-14, 8], [-8, 5], [-3, -6], [3, -6], [8, 5], [14, 8]], "Dip": [[-14, -6], [-8, -3], [-3, 8], [3, 8], [8, -3], [14, -6]],
		"Smooth": [[-14, 4], [-9, -2], [-4, 0], [2, 3], [8, 0], [14, -4]], "Flatten": [[-14, 2], [14, 2], [14, 5], [-14, 5]], "Make steps": [[-14, 9], [-5, 9], [-5, 1], [5, 1], [5, -7], [14, -7]], "Water": [[-14, 2], [-9, -3], [-4, 2], [1, -3], [6, 2], [11, -3], [14, 0]]}.get(s, [])
	var q := PackedVector2Array()
	for v in l: q.append(p + Vector2(v[0], v[1]))
	if q.size() > 1: face.draw_polyline(q, Color("6fb4ff") if s == "Water" else GOLD, 3.0, true)

# ---- test aid ------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# LANDSTALKER_GODOT_WORLDPLAN = steps of the editor one after the other: a x b redo l r l2 r2 select start l3 r3 (up = let go), up down left right, cell:x:y, line:x:y = drawn to there, group:n, card:n, tool:n, wide:n, step:n, zoom:x, shot:name, say, wait:n, type:text, quit
var plan: Array = Array(OS.get_environment("LANDSTALKER_GODOT_WORLDPLAN").split(",", false))
var plan_n := 0
static var plan_used := 0              # steps taken: an editor made anew (back out of the editor of a room) goes on where the last one stopped
func _plan_taken() -> void: plan_used += 1
func _follow_plan() -> void:
	plan_n += 1
	if plan.is_empty() or plan_n < 30 or plan_n % 6 != 0: return
	var k: String = plan.pop_front()
	_plan_taken()
	var q := k.split(":")
	match q[0]:
		"cell": go((Vector2(int(q[1]), int(q[2])) + Vector2(0.5, 0.5)) * 16.0)
		"line":                                # a stroke from here to there
			mode = "set"
			done_cells = {}
			var to := Vector2(int(q[1]), int(q[2])) * 16.0 + Vector2(8, 8)
			var n := maxi(1, int(at.distance_to(to) / 16.0))
			var from := at
			for i in n + 1:
				go(from.lerp(to, float(i) / n))
				_work()
			_finish()
		"hold":                                # hold:n = so many beats on the spot
			mode = "set"
			done_cells = {}
			for i in int(q[1]): _work()
			_finish()
		"group": choose(int(q[1]), pick.get(int(q[1]), 0))
		"card": choose(group, int(q[1]))
		"tool":
			tool = int(q[1])
			_in_hand()
			_show_mark()
		"wide":
			wide = float(q[1])
			_in_hand()
			_show_mark()
		"step": step = int(q[1])
		"zoom": zoom = float(q[1])
		"yaw": g.yaw = float(q[1])
		"wait": plan_n = -int(q[1])
		"shot": get_viewport().get_texture().get_image().save_png(OS.get_environment("LANDSTALKER_GODOT_ROBOTDIR").path_join(q[1] + ".png"))
		"say": print("world: %s, cell %s level %.1f ground %d walk %s, %d steps back, %d things, last %.1f ms, fps %d, '%s' %s" % [TOOLS[tool], cell, w.level(cell), w.ground(cell), land.walk_at(cell), w.log_.size(), w.things.values().reduce(func(a, b): return a + b.size(), 0), took, Engine.get_frames_per_second(), say, windows.what])
		"up", "down", "left", "right":
			var d: Vector2 = {"up": Vector2(0, -1), "down": Vector2(0, 1), "left": Vector2(-1, 0), "right": Vector2(1, 0)}[q[0]]
			if windows.what != "": windows.move(d)
			elif in_cards: _card_step(d)
		"quit": get_tree().quit()
		"type":                                # type:text = written as on a keyboard (into the open window); no commas, _ = a space
			for ch in k.substr(5).replace("_", " "):
				var ev := InputEventKey.new()
				ev.pressed = true
				ev.unicode = ch.unicode_at(0)
				windows.letter(ev)
		"pad":                                 # pad:n:ms = a real press of button n of the controller; stick:x:y:ms = its left stick
			var ev := InputEventJoypadButton.new()
			ev.button_index = int(q[1]) as JoyButton
			ev.pressed = true
			Input.parse_input_event(ev)
			get_tree().create_timer(int(q[2]) / 1000.0, true).timeout.connect(func():
				var u := ev.duplicate()
				u.pressed = false
				Input.parse_input_event(u))
		"stick":
			for i in 2:
				var ev := InputEventJoypadMotion.new()
				ev.axis = i as JoyAxis
				ev.axis_value = float(q[1 + i])
				Input.parse_input_event(ev)
				get_tree().create_timer(int(q[3]) / 1000.0, true).timeout.connect(func():
					var u := ev.duplicate()
					u.axis_value = 0.0
					Input.parse_input_event(u))
		_: press(k)
