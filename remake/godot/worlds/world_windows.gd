extends RefCounted
# The windows of the editor of own worlds (world_editor.gd): menu, list of the worlds, a new world, settings of this one, a question, the map.
# As decided for the classic editor: one setting a line, its name on the left, < value > on the right, the help of the chosen line below.
const World := preload("res://worlds/world.gd")
const Look := preload("res://look.gd")
const Songs := preload("res://songs.gd")
var e                                  # world_editor.gd
var what := ""                         # "" none, menu, worlds, new, settings, sure, map
var row := 0
var typing := false                    # the name is being written on a keyboard
var files: Array = []                  # worlds: [file, name, size, when]
var new_size := 1
var new_land := 0
var ask := {}                          # sure: {"text", "rows": [[name, what then]], "back": window}
var chart: ImageTexture                # map: the world from above
var aim := Vector2.ZERO                # map: where the cross is, cells
var being := {}                        # being: the figure or enemy of the window (world.gd beings)
var line := -1                         # being: what is written: -1 the name, 0 .. the text pages
# The window of a figure / enemy as in the classic room editor (tools/modws/roomed.c, 'the FIGURE window'): one setting a line, label left, < value > right, the help below;
# Name, Facing, Movement (enemies: Behaviour), Walk range, the text pages 1 .. 8 and '+ New page', Delete figure / Delete enemy, Done.
const PAGES := 8                       # RE_FPG there
const FACING := ["NE", "SE", "SW", "NW"]
const TURN := [180.0, 90.0, 0.0, 270.0]      # world_editor.gd FACINGS

func open(k: String) -> void:
	what = k
	row = 0
	typing = false
	match k:
		"worlds": _read_list()
		"map": _draw_map()
	Look.sound(e.get_tree(), "menu_open")
func shut() -> void:
	what = ""
	typing = false
	Look.sound(e.get_tree(), "move")

func rows() -> Array:                  # [name, value or null, help]
	var w: World = e.w
	match what:
		"menu": return [["Go on building", null, ""], ["Test here", null, "Saves the world, Nigel stands at the cursor. A click of the left stick leads back here"], ["Save", null, "The states before the last ten saves are kept too"], ["Start point here", null, "Where Nigel begins in this world"],
			["World settings", null, "Name and music"], ["Rooms", null, "Own rooms, for the doors of the houses"], ["Worlds", null, "Another world, a new one, copy or delete"], ["Leave the editor", null, "To the file select"]]
		"rooms": return w.rooms.map(func(r): return [str(r.name), "from " + (_room_name(int(r.from)) if str(r.get("kind", "")) != "dungeon" else "a dungeon or cave"), "A edits it, X deletes it. A door leads into it: A on the door of a house, Inside"]) + [["New room", null, "The walls, floor and light of a room of the game, a house or a dungeon; what is in it is yours"]]
		"kinds": return _sorts().map(func(s): return [s, "%d rooms" % _templates().filter(func(q): return q[3] == s).size(), "Figures, chests, shelves: a house" if s == HOUSES else "Enemies can stand here"])
		"templates": return _shown_ones().map(func(q): return [q[1], "room %d" % q[0], "Walls, floor and light come from this room of the game"])
		"settings": return [["Name", w.name + ("_" if typing else ""), "A, then write on a keyboard (Steam button + X shows one), Enter ends"], ["Music", _song(), "Heard while this world is played"], ["Size", "%d x %d cells" % [w.size.x, w.size.y], "Chosen when a world is made"], ["Things", str(w.things.values().reduce(func(a, b): return a + b.size(), 0)), "So many things stand here"], ["People, enemies", "%d, %d" % [w.count_beings().x, w.count_beings().y], "So many stand in this world"]]
		"new": return [["Size", "%s  (%d x %d)" % [World.SIZES.keys()[new_size], World.SIZES.values()[new_size].x, World.SIZES.values()[new_size].y], "In cells. The island of the game has 1402 x 972"], ["Begin with", ["Open sea", "Meadow"][new_land], "Open sea has a small piece of meadow in the middle"], ["Make this world", null, ""]]
		"worlds": return files.map(func(f): return [f[1], "%d x %d" % [f[2].x, f[2].y], f[3]]) + [["New world", null, "Small up to a whole island"]]
		"sure": return ask.rows.map(func(q): return [q[0], null, ""])
		"being": return _being_rows()
		"house": return _house_rows()
	return []
# A house he drew out (house_hand.gd): every change is one step back; its north corner stays where it is
const Kit := preload("res://worlds/house_kit.gd")
var home: Array = []                   # house: the thing
func open_house(q: Array) -> void:
	open("house")
	home = q
func _house_rows() -> Array:
	var h := Kit.read(home[0])
	return [["Kind", Kit.KINDS[h.kind].name, "Log house, hut of Destel or town house", "style"], ["Width", "%d cells" % h.w, "Along its south-west side", "w"], ["Depth", "%d cells" % h.d, "Along its south-east side", "d"], ["Floors", str(h.h), "One to three", "h"],
		["Move elsewhere", null, "It hangs at the cursor, A sets it down with the rooms behind its doors", "carry"], ["Take away", null, "", "delete"], ["Done", null, "", "done"]]
func _house_step(d: int) -> void:
	var h: Dictionary = Kit.read(home[0]).duplicate(true)
	var k: String = _house_rows()[row][3]
	var f: String = home[0]
	match k:
		"style":
			h.kind = Kit.KINDS.keys()[posmod(Kit.KINDS.keys().find(h.kind) + d, Kit.KINDS.size())]
			f = Kit.file_of(Kit.read(Kit.file_of(h)))      # a log house has no window at its corner
		"w": f = Kit.sized(f, h.w + d, h.d, h.h)
		"d": f = Kit.sized(f, h.w, h.d + d, h.h)
		"h": f = Kit.sized(f, h.w, h.d, h.h + d)
		_: return
	if f == home[0]: return
	var r: Rect2i = e.drawn.cells_of(home)
	var n := Kit.read(f)
	r.size = Vector2i(n.w, n.d)
	var no: String = e.drawn.why_not(r, home)
	if no == "": no = e.drawn.doors_free(f, e.drawn.middle(r), e.w.level(World.cell_of(home[1], home[2])), e.drawn.cells_of(home))
	if no != "": return e.tell(no)
	home = e.drawn.change(home, f, e.drawn.middle(r))
func _press_house(k: String) -> void:
	match k:
		"b", "l3": shut()
		"x": _house_end("delete")
		"a": _house_end(_house_rows()[row][3])
func _house_end(k: String) -> void:
	match k:
		"carry":
			shut()
			e.drawn.take_up(home)
		"delete":
			var q := home
			shut()
			e.drawn.step(func(): e._take(q))
			e.tell("Taken away")
		"done": shut()
		_: move(Vector2(1, 0))
func _foe() -> bool: return being.get("is", "") == "foe"
func _is() -> String: return str(being.get("is", ""))
# Chests and floor switches (2027-01-02) as in the classic room editor: a chest: Name, Facing, Content, Gold, Appears while; a floor switch: Name, Kind (Stays on / Only while pressed / Toggles), Switch.
# The switch chooser as re_sw_step there: (no switch) -> each switch (a chest: 'is on', 'is off') -> 'New switch' makes one; going back never makes one.  A on a chosen switch: its name is written.
const Menu := preload("res://menu.gd")
const KINDS := {"stays": "Stays on", "while": "Only while pressed", "toggle": "Toggles"}
static func contents() -> Array:       # what a chest can hold: gold, the things and rings of the menu that have a model, a life stock, nothing
	var l := ["gold"]
	for k in Menu.THINGS: if str(Menu.THINGS[k][1]) != "": l.append(k)
	for k in Menu.RINGS: if Menu.RING_FILES.has(k) and not k in l: l.append(k)
	return l + ["life_stock", ""]
static func content_name(k: String) -> String:
	if Menu.THINGS.has(k): return Menu.THINGS[k][0]
	return Menu.RING_NAMES.get(k, {"gold": "Gold", "life_stock": "Life Stock", "": "Empty"}.get(k, k))
func _sw_choices() -> Array:           # [switch, show_when] in the order of the chooser; [-2, ""] = New switch
	var l := [[-1, ""]] + ([[-1, "clear"]] if _on_off() and _can_clear() else [])
	for n in e.w.switches.size():
		if _on_off(): l.append_array([[n, "on"], [n, "off"]])
		else: l.append([n, ""])
	return l + [[-2, ""]]
func _can_clear() -> bool: return false      # room_windows.gd
func _on_off() -> bool: return _is() in ["chest", "door", "ladder"]      # waits for a switch on or off (a floor switch only names one)
func _sw_now() -> Array: return [int(being.get("switch", -1)), str(being.get("show_when", "on")) if _on_off() and (int(being.get("switch", -1)) >= 0 or str(being.get("show_when", "on")) == "clear") else ""]
func _sw_text() -> String:
	var n := int(being.get("switch", -1))
	if typing and line == -2: return _shown(e.w.switch_name(n), -2)
	if n < 0 and str(being.get("show_when", "on")) == "clear": return "All enemies are beaten"
	if n < 0: return "(always)" if _on_off() else "(no switch)"
	return e.w.switch_name(n) + (" is off" if str(being.get("show_when", "on")) == "off" else " is on" if _on_off() else "")
func _gold_step(d: int) -> void:       # re_goldstep: 10s below 100, 50s below 1000, then 500s and 1000s
	var g := int(being.get("gold", 0))
	var st := 10 if g < 100 else 50 if g < 1000 else 500 if g < 10000 else 1000
	being.gold = clampi(g + d * st, 1, 30000)
func _animal() -> bool: return str(being.get("mode", "")) == "roam"      # dog, hen: their own way of running about
func _pages() -> Array: return being.get("says", [])
func _shown(v: String, i: int) -> String:      # a line of the window: the end while it is written
	if typing and line == i: return ("…" + v.right(33) if v.length() > 34 else v) + "_"
	return v.left(33) + "…" if v.length() > 34 else v
func _being_rows() -> Array:           # [label, value or null, help, kind]; kind: name, facing, move, range, page, new, delete, done
	var out := [["Name", _shown(str(being.get("name", "")), -1) if typing and line == -1 or str(being.get("name", "")) != "" else "-", "Used to find it again", "name"],
		["Facing", FACING[maxi(0, TURN.find(snappedf(float(being.get("turn", 0.0)), 90.0)))], "", "facing"]]
	if _is() == "door":                    # the door of a house: which room is behind it, when it opens
		var rooms: Array = _rooms()
		var v := _inside()
		return [["Inside", _room_text(v), "The room behind this door: of the game, or one of yours." + (" < > chooses." if rooms.size() > 1 else ""), "room"], ["New room behind it", null, "Choose its walls, then furnish it. This door leads into it", "make"],
			["Opens while", _sw_text(), "Always, or only while a switch is on / off. A: its name", "switch"], ["Done", null, "", "done"]]
	if _is() == "plate":
		out = [out[0], ["Kind", KINDS.get(str(being.get("kind", "stays")), "Stays on"), {"stays": "Once somebody stands on it, its switch stays on.", "while": "Its switch is on only as long as somebody stands on it.", "toggle": "Each step onto it turns its switch on or off."}.get(str(being.get("kind", "stays")), ""), "kind"],
			["Switch", _sw_text(), "Chests can wait for this switch. A: its name", "switch"]]
	elif _is() == "chest":
		out.append(["Content", content_name(str(being.get("item", ""))), "What Nigel finds in it.", "content"])
		out.append(["Gold", str(int(being.get("gold", 0))) if being.get("item", "") == "gold" else "-", "How many golds lie in it.", "gold"])
		out.append(["Appears while", _sw_text(), "Always, or only while a switch is on / off. A: its name", "switch"])
	elif _is() == "crate": pass
	elif _is() == "ladder": out = [out[0], ["Appears while", _sw_text(), "Always, or only while a switch is on / off. A: its name", "switch"]]
	elif _foe():
		out.append(["Behaviour", "Fights", "Fights: it attacks.", "move"])
	else:
		out.append(["Movement", "Stands still" if being.get("mode", "stand") == "stand" else "Walks around", "Stands still or walks around inside its walk range.", "move"])
		out.append(["Walk range", "-" if _animal() or being.get("mode", "stand") == "stand" else str(int(being.get("range", 2))), "How many cells around its place it walks." if not _animal() else "Animals run about in their own way.", "range"])
		for i in _pages().size(): out.append([str(i + 1), _shown(str(_pages()[i]), i), "What it says, one text box per page.", "page"])
		if _pages().size() < PAGES: out.append(["+ New page" if not (typing and line == _pages().size()) else str(_pages().size() + 1), _shown("", _pages().size()) if typing and line == _pages().size() else null, "What it says, one text box per page.", "new"])
	out.append(["Move elsewhere", null, "It hangs at the cursor, A sets it down with all it says and holds.", "carry"])
	out.append([{"foe": "Delete enemy", "chest": "Delete chest", "plate": "Delete floor switch", "crate": "Take away", "ladder": "Take away"}.get(_is(), "Delete figure"), null, "", "delete"])
	out.append(["Done", null, "", "done"])
	return out
func title() -> String: return {"menu": "World editor", "settings": "World settings", "new": "New world", "worlds": "Worlds", "sure": ask.get("text", ""), "being": _being_name(), "rooms": "Rooms", "kinds": "New room: what kind?", "templates": sort, "house": "House"}.get(what, "")
func _rooms() -> Array: return ([0] if Array(e.land.houses().get(str(being.get("file", "")), {}).get("rooms", [])).is_empty() else []) + Array(e.land.houses().get(str(being.get("file", "")), {}).get("rooms", [])).map(func(v): return int(v)) + e.w.rooms.map(func(r): return -int(r.id))      # the rooms of the game behind this door (JSON: 613.0, find() would not see 613), then the own rooms (as -id)
func _room_text(v: int) -> String:
	if v < 0: return "My room: " + str(e.w.room_of(-v).name)
	return _room_name(v) if v > 0 else "Nowhere yet"
func _inside() -> int: return -int(being.own) if being.has("own") and e.w.room_of(int(being.own)) != null else int(being.get("room", 0))
static var templates_: Array = []
static func _templates() -> Array:     # the rooms of the game with a door to the outside: [number, title], by title
	if templates_.is_empty():
		for f in DirAccess.get_files_at("res://rooms"):
			if not (f.begins_with("room") and f.ends_with(".json")): continue
			var d = JSON.parse_string(FileAccess.get_file_as_string("res://rooms/" + f))
			if d is Dictionary and (d.has("out") or not d.get("ways", []).is_empty()) and d.has("inner"): templates_.append([int(f.trim_prefix("room").trim_suffix(".json")), str(d.get("title", f)), "", HOUSES])
		templates_.sort_custom(func(a, b): return a[1] < b[1] if a[1] != b[1] else a[0] < b[0])
		var Dungeon = load("res://worlds/own_dungeon.gd")
		var all := []
		for s in Dungeon.SORTS:            # the dungeons and caves first, by area, in it from small to large
			var l := []
			for n in s[1]:
				var d = JSON.parse_string(FileAccess.get_file_as_string(preload("res://where.gd").assets().path_join("rooms/dun%d.json" % n)))
				if d is Dictionary: l.append([n, Dungeon.title_of(d), "dungeon", s[0], int(d.box[2]) * int(d.box[3])])
			l.sort_custom(func(a, b): return a[4] < b[4] if a[4] != b[4] else a[0] < b[0])
			all += l
		templates_ = all + templates_
	return templates_
const HOUSES := "Houses and castle"
var make_for := {}                     # the door a new room is made for
var sort := HOUSES                     # templates: which of them are shown
static func _sorts() -> Array:
	var l := []
	for q in _templates(): if not q[3] in l: l.append(q[3])
	return l
func _shown_ones() -> Array: return _templates().filter(func(q): return q[3] == sort)
static var plans := {}                 # kind + number -> the floor plan
static func plan_of(n: int, kind: String) -> ImageTexture:      # its floor from above, higher = lighter, furniture dark, doors orange
	var key := "%s%d" % [kind, n]
	if plans.has(key): return plans[key]
	plans[key] = null
	var base: String = preload("res://where.gd").assets()
	var d = JSON.parse_string(FileAccess.get_file_as_string(base.path_join("rooms/%s%d%s.json" % ["dun" if kind == "dungeon" else "room", n, "" if kind == "dungeon" else "_cells"])))
	if not d is Dictionary or d.get("cells", []).is_empty(): return null
	var doors := {}
	if kind == "dungeon": for e in d.exits: for c in e.cells: doors[Vector2i(int(c[0]), int(c[1]))] = true
	else:
		var s: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://rooms/room%d.json" % n))
		for w in ([s.out] if s.has("out") else []) + s.get("ways", []):
			if not w.has("rect"): continue
			var to := Vector2(w.dir[0], w.dir[1])
			var mid := Vector2(w.rect[0] + w.rect[2] / 2.0, w.rect[1] + w.rect[3] / 2.0)
			for far in 5: doors[Vector2i(((mid - to * 16.0 * far) / 16.0).floor())] = far
	var r := Rect2i(Vector2i(int(d.cells[0][0]), int(d.cells[0][1])), Vector2i.ONE)
	var top := 1.0
	for c in d.cells:
		r = r.merge(Rect2i(Vector2i(int(c[0]), int(c[1])), Vector2i.ONE))
		if int(c[2]) < 30: top = maxf(top, float(c[2]))
	var img := Image.create_empty(r.size.x, r.size.y, false, Image.FORMAT_RGBA8)
	var here := {}
	for c in d.cells:
		here[Vector2i(int(c[0]), int(c[1]))] = true
		var v := 0.50 + 0.45 * clampf(float(c[2]) / top, 0.0, 1.0)
		img.set_pixel(int(c[0]) - r.position.x, int(c[1]) - r.position.y, Color(v, v * 0.94, v * 0.80) if int(c[3]) == 0 else Color(0.33, 0.25, 0.20))
	for c in doors:
		if not here.has(c): continue
		if doors[c] is int and range(doors[c]).any(func(k): return doors.keys().any(func(o): return doors[o] is int and doors[o] == k and here.has(o) and absi(o.x - c.x) + absi(o.y - c.y) == doors[c] - k)): continue      # of a house only the first cell with floor before the door
		img.set_pixelv(c - r.position, Color(1.0, 0.55, 0.15))
	img.resize(r.size.x * 12, r.size.y * 12, Image.INTERPOLATE_NEAREST)      # sharp cells
	plans[key] = ImageTexture.create_from_image(img)
	return plans[key]
func _paint_plan() -> void:            # beside the list: the plan of the chosen room, turned as it is seen
	var f: Control = e.face
	var q: Array = _shown_ones()[row]
	var t: ImageTexture = plan_of(q[0], q[2])
	var r := Rect2(664.0, e.ROW + 60.0, f.size.x - 688.0, f.size.y - e.ROW * 2.0 - 120.0)
	e.plate(r, e.PANEL, e.CARD, 12)
	if t == null: return
	var s := Vector2(t.get_size()) / 12.0
	var k := minf(minf((r.size.x - 60.0) / (s.x + s.y) / 0.70711, (r.size.y - 90.0) / (s.x + s.y) / 0.35355), 26.0)
	f.draw_set_transform_matrix(Transform2D(Vector2(0.70711, 0.35355) * k, Vector2(-0.70711, 0.35355) * k, r.get_center()) * Transform2D(0.0, -s / 2.0))
	f.draw_texture_rect(t, Rect2(Vector2.ZERO, s), false)
	f.draw_set_transform_matrix(Transform2D.IDENTITY)
	e.text(Vector2(r.position.x + 20, r.end.y - 18), "Orange = doors, lighter = higher", 14, e.DIM)
static func _room_name(n: int) -> String:
	var d = JSON.parse_string(FileAccess.get_file_as_string("res://rooms/room%d.json" % n))
	return str(d.get("title", "Room %d" % n)) if d is Dictionary else "Room %d" % n
func _being_name() -> String:
	if _is() == "door": return "Door"
	if _is() == "chest": return "Chest"
	if _is() == "plate": return "Floor switch (%s)" % ("square" if str(being.file).contains("Square") else "round")
	var k: Array = e.g.kind_of(being) if not being.is_empty() else []
	return k[0] if not k.is_empty() else "Person"
func keys() -> Array:
	match what:
		"map": return [["Stick", "Arrows", "Move"], ["A", "Enter", "Go there"], ["B", "Z", "Back"]]
		"worlds": return [["A", "Enter", "Open"], ["Y", "Tab", "Copy"], ["X", "X", "Delete"], ["B", "Z", "Back"]] if row < files.size() else [["A", "Enter", "Choose"], ["B", "Z", "Back"]]
		"templates": return [["L1 R1", "Q E", "Ten lines"], ["A", "Enter", "Choose"], ["B", "Z", "Back"]]
		"rooms": return [["A", "Enter", "Edit"], ["X", "X", "Delete"], ["B", "Z", "Back"]] if row < e.w.rooms.size() else [["A", "Enter", "Choose"], ["B", "Z", "Back"]]
		"settings", "new": return [["D-pad", "Arrows", "Change"], ["A", "Enter", "Choose"], ["B", "Z", "Back"]]
		"house": return [["<>", "<>", "Change"], ["A", "Enter", "Choose"], ["X", "X", "Take away"], ["B", "Z", "Done"]]
		"being": return [["Keyboard", "Keys", "Write"], ["Enter", "Enter", "Keep"]] if typing else [["<>", "<>", "Change"], ["A", "Enter", "Edit"], ["X", "X", "Delete"], ["B", "Z", "Done"]]      # wkeys of the classic room editor
	return [["A", "Enter", "Choose"], ["B", "Z", "Back"]]

func _pieces() -> Array: return Songs.PIECES
func _song() -> String:
	for p in _pieces(): if str(p[0]) == e.w.music: return str(p[1])
	return "-"

func _read_list() -> void:
	files = []
	for f in World.list():
		var z := ZIPReader.new()
		if z.open(f) != OK: continue
		var d = JSON.parse_string(z.read_file("world.json").get_string_from_utf8())
		z.close()
		if d is Dictionary and d.get("size") is Array: files.append([f, str(d.name), Vector2i(int(d.size[0]), int(d.size[1])), "Saved " + Time.get_datetime_string_from_unix_time(FileAccess.get_modified_time(f) + Time.get_time_zone_from_system().bias * 60, true).left(16) + ("    open now" if f == e.w.file else "")])

func question(s: String, l: Array, to: String) -> void:
	ask = {"text": s, "rows": l, "back": to}
	open("sure")
func _go(w: World) -> void:            # another world: the scene begins anew
	e.g.get_script().own = w
	e.g.get_script().edit = true
	e.get_tree().paused = false
	e.get_tree().change_scene_to_file("res://worlds/world_play.tscn")
func _leave() -> void:
	e.g.get_script().own = null
	e.get_tree().paused = false
	e.get_tree().change_scene_to_file("res://slots.tscn")
func _first(then: Callable) -> void:      # what is not saved yet
	if e.w.saved: return then.call()
	question("Save \"%s\" first?" % e.w.name, [["Save", func(): if e.w.write(): then.call() else: _failed()], ["Do not save", then], ["Back", func(): shut()]], "menu")
func _failed() -> void:
	shut()
	e.tell("Could not be saved, is the disk full?")

func open_being(q: Dictionary) -> void:
	open("being")
	being = q
func _kind() -> String: return str(_being_rows()[row][3]) if row < _being_rows().size() else ""
func _change() -> void:                # before a change of the figure: one step back takes back all of it
	e.w.begin()
	if _is() == "door" and e.w.door_at(World.cell_of(being.x, being.y)) == null: e.w.be(being)      # the first change at this door (world_editor.gd _door_here)
	being = e.w.change(being)
func _changed() -> void:
	e.w.end()
	e.g.crowd(e.at, true)
func _write(i: int) -> void:           # -1 the name, else a text page (a new one at the end)
	_change()
	if i >= 0:
		var says: Array = being.get("says", []).duplicate()
		if i >= says.size(): says.append("")
		being.says = says
	line = i
	typing = true
func _written() -> void:
	typing = false
	if line == -2:                         # the name of a switch: outside undo, as the names of the classic editor
		var n := int(being.get("switch", -1))
		if n >= 0 and n < e.w.switches.size() and str(e.w.switches[n]).strip_edges() == "": e.w.switches[n] = "Switch %d" % (n + 1)
		e.w.saved = false
		line = -1
		return
	if line >= 0 and str(_pages()[line]).strip_edges() == "": _pages().remove_at(line)      # an empty page goes
	_changed()
func _being_done() -> void:
	if typing: _written()
	being = {}
	shut()
	e.g.crowd(e.at, true)
func press(k: String) -> void:
	if what == "map": return _press_map(k)
	if what == "being": return _press_being(k)
	if what == "house": return _press_house(k)
	match k:
		"b", "l3":
			if typing: _named()
			if what in ["settings", "worlds", "rooms"]: open("menu")
			elif what == "templates":
				open("kinds")
				row = maxi(0, _sorts().find(sort))
			elif what == "kinds" and not make_for.is_empty():
				open("being")
				being = make_for
				make_for = {}
			elif what == "kinds": open("rooms")
			elif what == "new": open("worlds")
			elif what == "sure": open(ask.back)
			else: shut()
			return
		"start": return
		"l", "r", "l2", "r2" when what in ["templates", "rooms", "worlds"]:      # long lists: ten lines at once
			row = clampi(row + (10 if k in ["r", "r2"] else -10), 0, rows().size() - 1)
			return Look.sound(e.get_tree(), "move")
		"x" when what == "worlds" and row < files.size():
			var f: Array = files[row]
			if f[0] == e.w.file: return e.tell("This world is open")
			return question("Delete \"%s\" for good?" % f[1], [["No", func(): open("worlds")], ["Delete", func():
				DirAccess.remove_absolute(f[0])
				open("worlds")]], "worlds")
		"x" when what == "rooms" and row < e.w.rooms.size():
			var r: Dictionary = e.w.rooms[row]
			return question("Delete the room \"%s\" for good?" % r.name, [["No", func(): open("rooms")], ["Delete", func():
				e.w.rooms.erase(r)
				e.w.saved = false
				open("rooms")]], "rooms")
		"y" when what == "worlds" and row < files.size():
			var w = World.read(files[row][0])
			if w == null: return e.tell("This world cannot be read")
			w.name = w.name.left(24) + " 2"
			w.file = w._free_file(w.name)
			if not w.write(): return _failed()
			return open("worlds")
		"a": _take()
func _named() -> void:                 # the name of the world (the room) is written: never an empty one, its file and the list need it
	typing = false
	e.w.name = e.w.name.strip_edges()
	if e.w.name == "": e.w.name = "World" if e.groups == e.GROUPS else "Room"
func _free_name() -> String:           # of a new world: not one that is there already
	var n := files.size() + 1
	while files.any(func(f): return f[1] == "World %d" % n): n += 1
	return "World %d" % n
func _take() -> void:
	Look.sound(e.get_tree(), "select")
	match what:
		"menu":
			match row:
				0: shut()
				1:
					shut()
					e.test()
				2:
					shut()
					var t0 := Time.get_ticks_msec()
					e.tell("Saved" if e.w.write() else "Could not be saved, is the disk full?")
					print("world: saved in %d ms" % (Time.get_ticks_msec() - t0))
				3:
					if e.land.walk_at(e.cell)[1]: return e.tell("Nobody can stand here")
					e.w.start = Vector2(e.cell) * 16.0 + Vector2(8, 8)
					e.w.saved = false
					shut()
					e.tell("Nigel begins here")
				4: open("settings")
				5: open("rooms")
				6: open("worlds")
				7: _first(_leave)
		"rooms":
			if row < e.w.rooms.size(): return e.g.edit_room(int(e.w.rooms[row].id), e.at)
			open("kinds")
		"kinds":
			sort = _sorts()[row]
			open("templates")
		"templates":                           # a new room: the walls of this room of the game, its furniture to begin with (each piece knows where it came from: own_room.gd frees the floor under what is moved away)
			var q: Array = _shown_ones()[row]
			var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://rooms/room%d.json" % q[0])) if q[2] != "dungeon" else {}
			var pieces := []
			for i in d.get("pieces", []).size():
				var p: Dictionary = d.pieces[i].duplicate(true)
				if p.has("when") or p.has("until"): continue      # stands there only at a point of the story
				p.orig = i
				pieces.append(p)
			var r := {"id": e.w.next_room, "name": "Room %d" % e.w.next_room, "from": q[0], "pieces": pieces, "beings": [], "next_chest": 1}
			if q[2] != "": r.kind = q[2]
			e.w.next_room += 1
			e.w.rooms.append(r)
			e.w.saved = false
			if not make_for.is_empty():        # from the window of a door: it leads there
				being = make_for
				make_for = {}
				_change()
				being.own = int(r.id)
				_changed()
			e.g.edit_room(int(r.id), e.at)
		"settings":
			if row == 0:
				if typing: _named()
				else: typing = true
		"new":
			if row < 2: return move(Vector2(1, 0))
			var w = World.fresh(_free_name(), World.SIZES.values()[new_size], new_land == 0)
			_first(func(): _go(w))
		"worlds":
			if row == files.size(): return open("new")
			if files[row][0] == e.w.file: return shut()
			var w = World.read(files[row][0])
			if w == null: return e.tell("This world cannot be read")
			_first(func(): _go(w))
		"sure": ask.rows[row][1].call()
func _press_being(k: String) -> void:
	if typing:
		if k in ["a", "b", "l3"]: _written()
		return
	match k:
		"b", "l3": _being_done()
		"x" when _kind() == "page":            # deletes this page
			_change()
			_pages().remove_at(int(_being_rows()[row][0]) - 1)
			_changed()
			row = mini(row, _being_rows().size() - 1)
			Look.sound(e.get_tree(), "move")
		"a":
			Look.sound(e.get_tree(), "select")
			match _kind():
				"name": _write(-1)
				"page": _write(int(_being_rows()[row][0]) - 1)
				"new": _write(_pages().size())
				"facing", "move", "range", "kind", "content", "room", "goal": move(Vector2(1, 0))
				"gold": if being.get("item", "") == "gold": move(Vector2(1, 0))
				"switch":
					if int(being.get("switch", -1)) < 0: return move(Vector2(1, 0))
					line = -2
					typing = true
				"make":
					make_for = being
					open("kinds")
				"carry":
					var q := being
					_being_done()
					e.move_being(q)
				"delete":
					e.w.begin()
					e.w.unbe(being)
					e.w.end()
					e.tell("Deleted")
					_being_done()
				"done": _being_done()
func move(d: Vector2) -> void:
	if what == "being" and d.x != 0 and not typing and _kind() in ["kind", "content", "gold", "switch", "room"]:
		var k := _kind()
		if k == "room" and _rooms().size() < 2: return
		if k == "gold" and being.get("item", "") != "gold": return
		_change()
		match k:
			"kind":
				var l := KINDS.keys()
				being.kind = l[posmod(l.find(str(being.get("kind", "stays"))) + int(d.x), l.size())]
			"content":
				var l := contents()
				being.item = l[posmod(l.find(str(being.get("item", ""))) + int(d.x), l.size())]
				being.gold = 100 if being.item == "gold" and int(being.get("gold", 0)) <= 0 else int(being.get("gold", 0)) if being.item == "gold" else 0
			"gold": _gold_step(int(d.x))
			"room":
				var l := _rooms()
				var v: int = l[posmod(l.find(_inside()) + int(d.x), l.size())]
				if v < 0: being.own = -v
				else:
					being.erase("own")
					being.room = v
			"switch":
				var l := _sw_choices()
				var i := posmod(maxi(0, l.find(_sw_now())) + int(d.x), l.size())
				if int(d.x) < 0 and i == l.size() - 1: i = l.size() - 2      # going back never makes a new switch
				if l[i][0] == -2:
					being.switch = e.w.new_switch()
					if _on_off(): being.show_when = "on"
					e.tell("New switch made. A writes its name")
				else:
					being.switch = l[i][0]
					if _on_off(): being.show_when = l[i][1] if l[i][1] != "" else "on"
		_changed()
		Look.sound(e.get_tree(), "move")
		return
	if what == "being" and d.x != 0 and not typing and _kind() in ["facing", "move", "range"]:
		var k := _kind()
		if k == "range" and (_animal() or being.get("mode", "stand") == "stand"): return
		if k == "move" and _foe(): return
		_change()
		match k:
			"facing": being.turn = TURN[posmod(maxi(0, TURN.find(snappedf(float(being.get("turn", 0.0)), 90.0))) + int(d.x), 4)]
			"move":                            # animals run about their way, everybody else within the walk range
				var moving := str(being.get("mode", "stand")) == "stand"
				var e_: Array = e.g.kind_of(being)
				being.mode = ("roam" if not e_.is_empty() and e_[4] == "roam" else "stroll") if moving else "stand"
			"range": being.range = clampi(int(being.get("range", 2)) + int(d.x), 1, 9)
		_changed()
		Look.sound(e.get_tree(), "move")
		return
	if what == "map":
		aim = (aim + d * 8.0).clamp(Vector2(3, 3), Vector2(e.w.size) - Vector2(4, 4))
		return
	if typing: return
	if d.y != 0: row = posmod(row + int(d.y), rows().size())
	elif what == "house": _house_step(int(d.x))
	elif what == "new" and row == 0: new_size = posmod(new_size + int(d.x), World.SIZES.size())
	elif what == "new" and row == 1: new_land = 1 - new_land
	elif what == "settings" and row == 1:
		var l := _pieces().map(func(p): return str(p[0]))
		e.w.music = l[posmod(l.find(e.w.music) + int(d.x), l.size())]
		if e.g.has_method("_change_song"): e.g._change_song("")
		e.w.saved = false
	else: return
	Look.sound(e.get_tree(), "move")
func tick(dt: float) -> void:
	if what == "map":
		var s := Vector2(e.Pad.axis(JOY_AXIS_LEFT_X), e.Pad.axis(JOY_AXIS_LEFT_Y))
		if s.length() > 0.2: aim = (aim + s * dt * e.w.size.x * 0.45).clamp(Vector2(3, 3), Vector2(e.w.size) - Vector2(4, 4))
		elif e.again(e.dir(), dt, 0.05): move(e.stick_was)
		return
	var d: Vector2 = e.dir()
	if e.again(d, dt, 0.12): move(d)
func letter(ev: InputEventKey) -> void:      # the name, or what a person says
	if what == "being":
		if ev.keycode in [KEY_ENTER, KEY_ESCAPE, KEY_KP_ENTER]: return _written()
		if line == -2:
			var n := int(being.get("switch", -1))
			if n < 0 or n >= e.w.switches.size(): return
			var t := str(e.w.switches[n])
			if ev.keycode == KEY_BACKSPACE: t = t.left(-1)
			elif ev.unicode >= 32 and t.length() < 24: t += char(ev.unicode)
			e.w.switches[n] = t
			return
		var v: String = str(being.get("name", "")) if line < 0 else str(_pages()[line])
		if ev.keycode == KEY_BACKSPACE: v = v.left(-1)
		elif ev.unicode >= 32 and v.length() < (24 if line < 0 else 160): v += char(ev.unicode)
		if line < 0: being.name = v
		else: _pages()[line] = v
		return
	if ev.keycode in [KEY_ENTER, KEY_ESCAPE, KEY_KP_ENTER]: return _named()
	elif ev.keycode == KEY_BACKSPACE: e.w.name = e.w.name.left(-1)
	elif ev.unicode >= 32 and e.w.name.length() < 28: e.w.name += char(ev.unicode)
	e.w.saved = false

# ---- map -----------------------------------------------------------------------------------------------------------------------------------------------------------------------
func _draw_map() -> void:              # at most 480 points wide
	var w: World = e.w
	aim = Vector2(e.cell)
	var by := maxi(1, ceili(w.size.x / 480.0))
	var n := Vector2i(w.size.x / by, w.size.y / by)
	var img := Image.create_empty(n.x, n.y, false, Image.FORMAT_RGB8)
	var cols := [Color("5aa845"), Color("c48d58"), Color("e6d596"), Color("8b7861"), Color("a3a3a8")]
	for y in n.y:
		for x in n.x:
			var i := y * by * w.size.x + x * by
			var h := w.high[i]
			if h <= World.SEA + 1.0:
				img.set_pixel(x, y, Color("2f62b5"))
				continue
			var slope := h - w.high[maxi(0, i - by * w.size.x - by)]
			img.set_pixel(x, y, (cols[mini(w.kind[i], 4)] as Color) * (0.80 + clampf(h / 480.0, 0.0, 0.35)) * (1.18 if slope > 5.0 else 0.72 if slope < -5.0 else 1.0))
	for b in w.things:
		for q in w.things[b]:
			var p := Vector2i(int(q[1] / 16.0) / by, int(q[2] / 16.0) / by).clamp(Vector2i.ZERO, n - Vector2i.ONE)
			img.set_pixelv(p, Color("1f5d33") if q[0].contains("Pine") or q[0].contains("Shrub") else Color("d8503c") if q[0].contains("ouse") or q[0].contains("massan_homes") else Color("4a4038"))
	for b in w.beings:
		for q in w.beings[b]:
			var p := Vector2i(int(q.x / 16.0) / by, int(q.y / 16.0) / by).clamp(Vector2i.ZERO, n - Vector2i.ONE)
			img.set_pixelv(p, Color("ff3b30") if q.is == "foe" else Color("fff4c8"))
	chart = ImageTexture.create_from_image(img)
func _press_map(k: String) -> void:
	match k:
		"a":
			shut()
			e.go((aim.floor() + Vector2(0.5, 0.5)) * 16.0)
			e.z = maxf(0.0, e.w.level(e.cell))
		"b", "r3", "l3": shut()
func _paint_map() -> void:
	var f: Control = e.face
	var free := Rect2(20, e.ROW + 14, f.size.x - 40, f.size.y - e.ROW * 2.0 - 28)
	e.plate(free, e.BACK, e.CARD, 12)
	var s := Vector2(e.w.size)
	# turned by 45 degrees as the land is seen: up in the picture = up on the map
	var k := minf((free.size.x - 60.0) / (s.x + s.y) / 0.70711, (free.size.y - 40.0) / (s.x + s.y) / 0.70711 * 1.9)
	var mid := free.get_center()
	f.draw_set_transform_matrix(Transform2D(Vector2(0.70711, 0.35355) * k, Vector2(-0.70711, 0.35355) * k, mid) * Transform2D(0.0, -s / 2.0))
	f.draw_texture_rect(chart, Rect2(Vector2.ZERO, s), false)
	f.draw_set_transform_matrix(Transform2D.IDENTITY)
	var place := func(c: Vector2) -> Vector2: return mid + Vector2((c.x - s.x / 2.0) - (c.y - s.y / 2.0), ((c.x - s.x / 2.0) + (c.y - s.y / 2.0)) * 0.5) * 0.70711 * k
	var st: Vector2 = place.call(e.w.start / 16.0)
	f.draw_circle(st, 6.0, Color.WHITE)
	f.draw_circle(st, 4.0, Color("3c9a4a"))
	var p: Vector2 = place.call(aim)
	for d in [Vector2(1, 0), Vector2(0, 1)]:
		f.draw_line(p - d * 16.0, p + d * 16.0, e.BACK, 5.0)
		f.draw_line(p - d * 15.0, p + d * 15.0, e.GOLD, 2.0)
	e.text(free.position + Vector2(18, 30), e.w.name, 20, e.GOLD)
	e.text(free.position + Vector2(18, 54), "%d x %d cells    cursor %d, %d" % [e.w.size.x, e.w.size.y, int(aim.x), int(aim.y)], 15, e.DIM)
	e.text(free.position + Vector2(18, 76), "green point = Nigel's start", 14, e.DIM)

func paint() -> void:
	if what == "map": return _paint_map()
	var f: Control = e.face
	f.draw_rect(Rect2(0, e.ROW, f.size.x, f.size.y - e.ROW * 2.0), Color(0.04, 0.05, 0.08, 0.55 if what != "house" else 0.0))
	var l := rows()
	var seen := mini(l.size(), 11)
	var top := clampi(row - seen + 2, 0, maxi(0, l.size() - seen))
	var wd := 620.0 if what != "house" else 500.0
	var r := Rect2((f.size.x - wd) / 2.0, (f.size.y - (118.0 + seen * 44.0)) / 2.0, wd, 118.0 + seen * 44.0)
	if what == "templates":
		r.position.x = 24.0
		_paint_plan()
	if what == "house": r.position.x = f.size.x - wd - 20.0      # beside the house, which changes at once
	e.plate(r, e.PANEL, e.CARD, 12)
	e.text(r.position + Vector2(26, 42), title(), 22, e.GOLD, wd - 50)
	if what == "being": e.text(r.position + Vector2(44 + e.long_(title(), 22), 42), "Cell %d,%d" % [int(being.x) / 16, int(being.y) / 16], 16, e.DIM)      # as in the classic figure window
	for i in range(top, top + seen):
		var y := r.position.y + 64.0 + (i - top) * 44.0
		if i == row:
			f.draw_rect(Rect2(r.position.x + 1, y, wd - 2, 44), Color("3b4362"))
			f.draw_rect(Rect2(r.position.x, y, 4, 44), e.GOLD)
		e.text(Vector2(r.position.x + 26, y + 29), l[i][0], 18, e.TXT, wd * 0.55)
		if l[i][1] == null: continue
		var v: String = l[i][1]
		var change: bool = what == "new" or what == "house" or what == "settings" and i == 1 or what == "being" and l[i].size() > 3 and (l[i][3] in ["facing", "move", "range", "kind", "content", "gold", "switch", "goal"] and l[i][1] != "-" or l[i][3] == "room" and _rooms().size() > 1) and not (l[i][3] == "move" and _foe())
		e.text(Vector2(r.end.x - 48 - e.long_(v, 18), y + 29), v, 18, e.GOLD if i == row else e.DIM)
		if change:
			e.text(Vector2(r.end.x - 68 - e.long_(v, 18), y + 29), "<", 18, e.DIM)
			e.text(Vector2(r.end.x - 36, y + 29), ">", 18, e.DIM)
	if not l.is_empty(): e.text(Vector2(r.position.x + 26, r.end.y - 20), l[row][2], 14, e.DIM, wd - 50)
