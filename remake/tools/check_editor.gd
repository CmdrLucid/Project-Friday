extends SceneTree
# check_editor.gd: the editors of own worlds and own rooms (godot/worlds/) used as a player does, through their buttons (press), without a picture; every line "ok" or "FAIL".  Run it after every change in godot/worlds/.
# LANDSTALKER_REMAKE_DATA=DIR LANDSTALKER_GODOT_SAVES=DIR godot --headless --audio-driver Dummy --path remake/godot -s ../tools/check_editor.gd      (both folders empty, never the user's own; cut off as every test)
# CHECK=world,room,play,hands,list,templates,monkey (default: all; list = file select, Worlds: played without the editor, kept, gone on, begun anew, a slot of the game untouched; hands = ladders and crates outdoors, in a dungeon, in a house; more = what chests hold, talks, real presses of a controller, in and out between editor, test and play; doors = in and out by every door of every room, 20 minutes, only when named, FROM / TO = rooms of the list; play = robot.gd walks through doors, over floor switches and fights), MONKEY=n presses at random (default 3000), SEED=n
const World := preload("res://worlds/world.gd")
var bad := 0
var e                                  # the editor that is open
var g                                  # its scene
var Play: GDScript
func ok(b: bool, s: String) -> void:
	if not b: bad += 1
	print("ok    " if b else "FAIL  ", s)
func wait(n := 1) -> void: for i in n: await process_frame
func open(limit := 900) -> bool:       # until an editor is open
	for i in limit:
		await process_frame
		var s = current_scene
		if s != null and s.is_node_ready() and "editor" in s and s.editor != null and is_instance_valid(s.editor) and s.editor.is_node_ready() and not s.editor.is_queued_for_deletion():
			g = s
			e = s.editor
			await wait(2)
			return true
	return false
func put_at(c: Vector2i) -> void: e.go(Vector2(c) * 16.0 + Vector2(8, 8))
func set_() -> void:                   # A, let go
	e.press("a")
	if e.mode != "": e._finish()
func erase_() -> void:
	e.press("x")
	if e.mode != "": e._finish()
func group_of(s: String) -> int:
	for i in e.groups.size(): if e.groups[i][1] == s: return i
	return -1
func card_of(s: String, name: String) -> void:
	e.choose(group_of(s), 0)
	e.choose(group_of(s), maxi(0, e.cards().find(name)))
func shut() -> void:
	for i in 6: if e.windows.what != "": e.windows.press("b")
func row_of(s: String) -> bool:        # the line of the open window that begins so
	var l: Array = e.windows.rows()
	for i in l.size():
		if str(l[i][0]).begins_with(s):
			e.windows.row = i
			return true
	return false
func things() -> int: return e.w.things.values().reduce(func(a, b): return a + b.size(), 0)

func _init() -> void: go.call_deferred()
func go() -> void:
	if OS.get_environment("LANDSTALKER_REMAKE_DATA") == "" or OS.get_environment("LANDSTALKER_GODOT_SAVES") == "":
		print("set LANDSTALKER_REMAKE_DATA and LANDSTALKER_GODOT_SAVES to empty folders")
		return quit(1)
	Play = load("res://worlds/world_play.gd")
	Play.own = World.fresh("Check", Vector2i(256, 256), false)
	change_scene_to_file("res://worlds/world_play.tscn")
	if not await open(): return fail_all("the editor does not open")
	var todo := OS.get_environment("CHECK").split(",", false)
	for k in ["world", "room", "play", "hands", "list", "more", "houses", "houses2", "templates", "monkey", "doors"]:
		if not todo.is_empty() and not k in todo or todo.is_empty() and k == "doors": continue
		print("--- " + k)
		await call("check_" + k)
	print("--- %d faults" % bad)
	quit(1 if bad > 0 else 0)
func fail_all(s: String) -> void:
	print("FAIL  ", s)
	quit(1)

# ---- the editor of a world ---------------------------------------------------------------------------------------------------------------------------------------------------
func check_world() -> void:
	var t: Dictionary = e.things
	var gone := []
	var base: String = g.assets_base
	for k in t:
		if not t[k] is Array or k in ["afloat", "scatter"]: continue
		for q in t[k]: if q[1] != e.MOUTH and not q[1].begins_with("ladder/") and not q[1].begins_with("house/") and not q[1].begins_with("house_part/") and not FileAccess.file_exists(base.path_join(q[1])) and not FileAccess.file_exists(base.path_join("game/near").path_join(q[1])): gone.append(q[1])
	ok(gone.is_empty(), "every card has its model %s" % [gone])
	# every thing once, with its step back
	var c := Vector2i(30, 30)
	var n0 := things()
	var tried := 0
	for i in range(3, e.groups.size()):
		if e.ONE_A_CELL.has(e.groups[i][1]) or e.groups[i][1] == "Build a house": continue
		for k in t[e.groups[i][1]].size():
			if t[e.groups[i][1]][k][1] == e.MOUTH: continue      # needs a rock wall
			e.choose(i, k)
			e.wide = 1.0
			e._in_hand()
			put_at(c)
			set_()
			tried += 1
			if things() != n0 + tried:
				ok(false, "%s can be set" % e.card())
				tried = things() - n0
			c.x += 14
			if c.x > 220: c = Vector2i(30, c.y + 14)
	ok(tried > 90, "%d things set" % tried)
	for i in tried: e.back(false)
	ok(things() == n0, "all taken back")
	# the size of a picked thing must not stay for the next one
	e.w.begin()
	e.w.put("massan_square/Pine.glb", 60 * 16 + 8, 60 * 16 + 8, 0.0, 33.0, 1.2)
	e.w.end()
	e.land.refresh()
	put_at(Vector2i(60, 60))
	e.choose(group_of("Trees & plants"), 0)
	e.tool = e.PICKER
	e.press("a")
	ok(absf(e.large - 1.2) < 0.01, "the Picker takes the size along")
	card_of("Houses", "Massan A")
	ok(absf(e.large - 1.0) < 0.01 and int(e.turn) % 45 == 0, "another card: its own size and a straight turn (%.2f, %.0f)" % [e.large, e.turn])
	# the same thing twice on the same spot
	put_at(Vector2i(90, 90))
	e.turn = 0.0
	e.large = 1.0
	card_of("Objects", "Signpost")
	n0 = things()
	set_()
	set_()
	ok(things() == n0 + 1, "the same thing is not set twice on one spot (%d)" % (things() - n0))
	# a house is set once a press, also when the cursor moves on with A held
	card_of("Houses", "Massan A")
	put_at(Vector2i(110, 90))
	n0 = things()
	e.press("a")
	for i in 6:
		put_at(Vector2i(111 + i, 90))
		if e.mode != "": e._work()
	if e.mode != "": e._finish()
	ok(things() == n0 + 1, "a house: one a press (%d)" % (things() - n0))
	# Rectangle and Fill with a thing that is not sown: set as with the Pen
	card_of("Objects", "Crate")
	e.tool = e.RECT
	put_at(Vector2i(130, 130))
	n0 = things()
	set_()
	ok(things() == n0 + 1, "Rectangle with a single thing sets it at once (%d)" % (things() - n0))
	e.tool = e.PEN
	# figures: text, height under the feet, undo, door
	card_of("Figures", "Villager")
	put_at(Vector2i(70, 70))
	set_()
	var q = e.w.being_at(Vector2i(70, 70))
	ok(q != null and q.is == "person", "a figure stands")
	e.press("a")
	ok(e.windows.what == "being" and row_of("+ New page"), "A on it: its window")
	e.press("a")
	for ch in "Grüße, Nigel": e.windows.letter(key(ch))
	e.press("b")
	ok(e.w.being_at(Vector2i(70, 70)).says == ["Grüße, Nigel"], "its first page %s" % [e.w.being_at(Vector2i(70, 70)).get("says")])
	shut()
	card_of("Heights", "Level")
	e.step = 6
	e.wide = 5.0
	put_at(Vector2i(70, 70))
	set_()
	await wait(3)
	var l: Array = g.live.values().filter(func(v): return int(v[0].x) / 16 == 70 and int(v[0].y) / 16 == 70)
	ok(l.size() == 1 and absf(l[0][1].pos.z - 96.0) < 1.0, "land raised under a figure: it stands on it (%s)" % [l[0][1].pos.z if not l.is_empty() else "gone"])
	e.step = 1
	set_()
	# moving a figure with all it says
	card_of("Figures", "Villager")
	put_at(Vector2i(70, 70))
	e.press("a")
	row_of("Move elsewhere")
	e.press("a")
	ok(e.held != null and e.windows.what == "", "its window, Move: it hangs at the cursor")
	put_at(Vector2i(74, 72))
	set_()
	var moved = e.w.being_at(Vector2i(74, 72))
	ok(moved != null and moved.get("says", []) == ["Grüße, Nigel"] and e.w.being_at(Vector2i(70, 70)) == null, "A sets it down with its text")
	shut()
	e.tool = e.PEN
	# a chest: moved it stays the same chest (its mark), a new one gets a new mark
	card_of("Chests", "Wooden")
	put_at(Vector2i(76, 76))
	set_()
	ok(e.windows.what == "being", "a new chest opens its window")
	shut()
	var id: int = e.w.being_at(Vector2i(76, 76)).id
	put_at(Vector2i(78, 76))
	set_()
	shut()
	ok(e.w.being_at(Vector2i(78, 76)).id != id, "every chest its own mark")
	# the door of a house
	card_of("Houses", "Massan A")
	e.turn = 0.0
	put_at(Vector2i(150, 90))
	set_()
	var door := Vector2i(-1, -1)
	for v in e.w.near(Vector2(150, 90) * 16.0, 200.0):
		var dd: Dictionary = e.land.door_of(v[0], Vector2(v[1], v[2]), v[4], v[5])
		if not dd.is_empty(): door = dd.cell
	ok(door.x > 0, "the house has a door")
	put_at(door)
	var steps: int = e.w.log_.size()
	e.press("a")
	ok(e.windows.what == "being" and e.windows.title() == "Door", "A on the door: its window")
	shut()
	ok(e.w.log_.size() == steps, "only looking at the window of a door is no step to take back")
	e.press("a")
	row_of("Opens while")
	e.windows.move(Vector2(1, 0))
	e.windows.move(Vector2(1, 0))
	shut()
	ok(e.w.being_at(door) != null and int(e.w.being_at(door).switch) >= 0, "the door waits for a switch")
	put_at(Vector2i(150, 90))
	e.wide = 1.0
	erase_()
	ok(e.w.being_at(door) == null, "the house gone, its door gone too")
	e.back(false)
	ok(e.w.being_at(door) != null, "taken back: both there again")
	# a ladder needs a wall, and goes with it; a crate stands anywhere
	card_of("Ladders", "Ladder, iron")
	put_at(Vector2i(180, 180))
	set_()
	ok(e.w.being_at(Vector2i(180, 180)) == null, "no ladder on flat land")
	card_of("Heights", "Level")
	e.step = 6
	e.tool = e.RECT
	put_at(Vector2i(170, 172))
	e.press("a")
	put_at(Vector2i(186, 179))
	e.press("a")
	e.tool = e.PEN
	card_of("Ladders", "Ladder, iron")
	put_at(Vector2i(180, 180))
	set_()
	ok(e.w.being_at(Vector2i(180, 180)) != null and g.ladders.size() == 1 and g.ladders[0].top == 96.0 and g.ladders[0].low == 16.0, "a ladder at the wall, as high as it is (%s)" % [g.ladders])
	e.press("a")
	ok(e.windows.what == "being" and row_of("Appears while"), "A on it: its window")
	shut()
	card_of("Heights", "Level")
	e.step = 4
	e.tool = e.RECT
	put_at(Vector2i(170, 172))
	e.press("a")
	put_at(Vector2i(186, 179))
	e.press("a")
	ok(g.ladders.size() == 1 and g.ladders[0].top == 64.0, "the wall lower: the ladder shorter (%s)" % [g.ladders])
	e.step = 1
	put_at(Vector2i(170, 172))
	e.press("a")
	put_at(Vector2i(186, 179))
	e.press("a")
	ok(g.ladders.is_empty() and e.w.being_at(Vector2i(180, 180)) == null, "no wall, no ladder")
	e.back(false)
	ok(g.ladders.size() == 1 and g.ladders[0].top == 64.0, "taken back: both there")
	e.tool = e.PEN
	card_of("Crates & jars", "Crate")
	put_at(Vector2i(190, 190))
	set_()
	ok(e.w.being_at(Vector2i(190, 190)).is == "crate" and e.windows.what == "", "a crate stands")
	# ways in without a house: a cave mouth is cut into a rock wall
	n0 = things()
	card_of("Entrances", "Cave mouth")
	put_at(Vector2i(200, 200))
	set_()
	ok(things() == n0, "no cave mouth on flat land")
	card_of("Heights", "Level")
	e.step = 5
	e.tool = e.RECT
	put_at(Vector2i(195, 190))
	e.press("a")
	put_at(Vector2i(205, 199))
	e.press("a")
	e.tool = e.PEN
	card_of("Entrances", "Cave mouth")
	put_at(Vector2i(200, 200))
	set_()
	ok(things() == n0 + 1 and e.land.openings.holes.size() == 1 and not e.land.walk_at(Vector2i(200, 199))[1] and e.land.walk_at(Vector2i(200, 199))[0] == 16.0 and e.land.walk_at(Vector2i(199, 199))[0] == 80.0, "before a rock wall: a mouth, one can go in")
	e.press("a")
	ok(e.windows.title() == "Door" and e.windows.rows()[0][1] == "Nowhere yet", "A before it: where it leads (%s)" % [e.windows.rows()[0][1]])
	shut()
	e.press("a")
	row_of("New room behind it")
	e.press("a")
	ok(e.windows.what == "kinds", "its window, New room behind it: what kind")
	e.press("b")
	ok(e.windows.what == "being" and e.windows.title() == "Door", "B: the window of the door again")
	row_of("New room behind it")
	e.press("a")
	e.windows.row = e.windows._sorts().find("Caves: the mines")
	e.press("a")
	e.press("a")
	ok(await open() and "room" in g and g.room.get("kind", "") == "dungeon", "a cave of the mines")
	ok(await to_world(), "back to the world")
	ok(int(e.w.door_at(Vector2i(200, 199)).own) == int(e.w.rooms[-1].id) and e.land.openings.holes.size() == 1, "the mouth leads into it")
	card_of("Heights", "Level")
	e.step = 1
	e.wide = 9.0
	put_at(Vector2i(200, 196))
	set_()
	ok(things() == n0 and e.land.openings.holes.is_empty(), "its rock dug away: the mouth is gone too")
	e.back(false)
	ok(things() == n0 + 1 and e.land.openings.holes.size() == 1, "taken back: both there again")
	e.wide = 1.0
	for v in ["Rock with a hole", "Great tree", "Hatch"]:
		card_of("Entrances", v)
		put_at(Vector2i(215, 215))
		set_()
		var q2: Array = e.w.near(Vector2(215, 215) * 16.0, 60.0)
		var d2: Dictionary = e.land.door_of(q2[0][0], Vector2(q2[0][1], q2[0][2]), q2[0][4], q2[0][5]) if not q2.is_empty() else {}
		ok(not d2.is_empty() and absf(d2.out.x) + absf(d2.out.y) == 1.0 and not e.land.walk_at(d2.cell)[1] and not e.land.walk_at(d2.cell + Vector2i(d2.out))[1], "%s: its door can be reached (%s)" % [v, d2])
		e.back(false)
	# a name must not be empty
	e.press("l3")
	row_of("World settings")
	e.press("a")
	e.windows.row = 0
	e.press("a")
	for i in 40: e.windows.letter(key("", KEY_BACKSPACE))
	e.press("b")
	shut()
	ok(e.w.name.strip_edges() != "", "a world is never without a name")
	e.w.name = "Check"
	# a stroke that is still going on when another button is pressed
	card_of("Grounds", "Path")
	put_at(Vector2i(100, 100))
	e.press("a")
	e.press("l3")
	ok(e.mode == "" and e.w.step_ == null, "the menu ends a stroke")
	shut()
	if e.mode != "": e._finish()
	# test and back: what was chosen stays, undo goes on
	card_of("Flowers", "Tulips")
	e.zoom = 2.5
	e.wide = 9.0
	steps = e.w.log_.size()
	put_at(Vector2i(100, 120))
	e.press("start")
	await wait(20)
	ok(g.editor == null and not paused, "Start: Nigel goes")
	ok(World.read(e.w.file) != null if is_instance_valid(e) else World.list().size() > 0, "the world was saved")
	g.open_editor()
	ok(await open(), "the editor opens again")
	ok(e.card() == "Tulips" and absf(e.zoom - 2.5) < 0.01 and absf(e.wide - 9.0) < 0.01, "card, brush and lens are as before the test (%s, %.1f, %.0f)" % [e.card(), e.zoom, e.wide])
	ok(e.w.log_.size() == steps, "the steps can still be taken back")
	# a file somebody else made wrongly
	var d := World.folder().path_join("odd.lkworld")
	var z := ZIPPacker.new()
	z.open(d)
	z.start_file("world.json")
	z.write_file(JSON.stringify({"size": [64, 64], "beings": [{"file": "townsfolk/Boy.glb", "x": 90, "y": 90}, {"is": "person", "file": "nobody.glb", "x": 200, "y": 200}], "things": [["nothing.glb", 100, 100, 0, 0, 1]], "rooms": [{"id": 1, "from": 593}]}).to_utf8_buffer())
	z.close_file()
	z.start_file("ground.bin")
	var h := PackedFloat32Array()
	h.resize(4096)
	h.fill(16.0)
	var b := PackedByteArray()
	b.resize(8192)
	b.fill(77)
	z.write_file(h.to_byte_array() + b)
	z.close_file()
	z.close()
	var odd = World.read(d)
	ok(odd != null and odd.beings_near(Vector2(90, 90), 20.0).is_empty() and odd.ground(Vector2i(5, 5)) < World.KINDS.size() and odd.room_of(1).pieces == [], "a file with faults does no harm")
	DirAccess.remove_absolute(d)
func key(ch: String, code := KEY_NONE) -> InputEventKey:
	var ev := InputEventKey.new()
	ev.pressed = true
	ev.keycode = code
	if ch != "": ev.unicode = ch.unicode_at(0)
	return ev

# ---- the editor of a room ----------------------------------------------------------------------------------------------------------------------------------------------------
func new_room(from: int, kind := "") -> bool:      # menu, Rooms, New room
	e.press("l3")
	row_of("Rooms")
	e.press("a")
	row_of("New room")
	e.press("a")
	var l: Array = e.windows._templates().filter(func(q): return q[0] == from and q[2] == kind)
	if l.is_empty() or e.windows.what != "kinds": return false
	e.windows.row = e.windows._sorts().find(l[0][3])
	e.press("a")
	e.windows.row = e.windows._shown_ones().find(l[0])
	if e.windows.plan_of(from, kind) == null: ok(false, "room %d has a plan" % from)
	e.press("a")
	return await open() and "room" in g and not g.room.is_empty() and int(g.room.from) == from
func to_world() -> bool:
	e.press("l3")
	row_of("Back to the world")
	e.press("a")
	return await open() and "own" in g and g.own is World
func check_room() -> void:
	ok(await new_room(593), "a new room from House A")
	# where a piece of furniture was taken away the floor is floor
	var tall_: Dictionary = g.room.pieces.filter(func(p): return not p.has("wall") and float(p.get("z", 0.0)) < 1.0 and g._box(p.file).end.y > 12.0 and g._foot_cells(p).any(func(c): return g.base_cells.has(c) and g.base_cells[c][1]))[0]
	var tc: Vector2i = g._foot_cells(tall_).filter(func(c): return g.base_cells.has(c) and g.base_cells[c][1])[0]
	ok(g._floor(tc.x * 16.0 + 8.0, tc.y * 16.0 + 8.0) < 1.0, "under furniture lies the floor, not its top")
	e.w.begin()
	e.w.take_piece(tall_)
	e.w.end()
	g.rebuild()
	card_of("Figures", "Villager")
	put_at(tc)
	set_()
	ok(g.npcs.size() == 1 and g.npcs[0].pos.z < 1.0, "a figure where %s was stands on the floor (%s)" % [tall_.file, g.npcs.map(func(d): return d.pos.z)])
	e.back(false)
	e.back(false)
	var id: int = g.room.id
	var n: int = g.room.pieces.size()
	ok(n > 10, "%d pieces to begin with" % n)
	# a piece taken up and set down at the same place is the same piece
	var was: String = JSON.stringify(g.room.pieces.filter(func(p): return p.has("wall"))[0], "", true)
	var wall: Dictionary = JSON.parse_string(was)
	e.tool = e.PICKER
	e.go(Vector2(wall.x, wall.y))
	e.press("a")
	ok(e.moving != null and g.room.pieces.size() == n, "a hanging on the wall can be taken up")
	set_()
	var now: Array = g.room.pieces.filter(func(p): return p.file == wall.file and p.get("wall", "") == wall.wall)
	ok(g.room.pieces.size() == n and not now.is_empty() and absf(float(now[-1].get("z", 0.0)) - float(wall.get("z", 0.0))) < 0.1 and Vector2(now[-1].x, now[-1].y).distance_to(Vector2(wall.x, wall.y)) < 4.0, "set down again: as high, on its wall as before (%s, was %s)" % [now[-1] if not now.is_empty() else "no wall", wall])
	ok(now[-1].size() == wall.size() and wall.keys().all(func(k): return now[-1].has(k) and (now[-1][k] == wall[k] if wall[k] is String else absf(float(now[-1][k]) - float(wall[k])) < 0.001)), "it is the same piece in every value")
	# something new for the wall hangs on it by itself
	card_of("Lamps & walls", "Painting")
	e.tool = e.PEN
	e.turn = 0.0
	e.go(Vector2(g.spec.inner[0] + 9.0, g.spec.inner[1] + 60.0))
	set_()
	var hung: Dictionary = g.room.pieces[-1]
	ok(hung.file.contains("Painting") and hung.get("wall", "") == "W" and absf(hung.x - g.spec.inner[0]) < 1.5 and hung.yaw == 90.0 and hung.z > 4.0, "a picture hangs on the wall by itself: %s" % [hung])
	e.back(false)
	card_of("Furniture", e.things["Furniture"][0][0])
	ok(e.step == 0, "furniture after it stands on the floor again")
	# taken up and not set down: it must not be lost
	e.tool = e.PICKER
	e.go(Vector2(g.room.pieces[0].x, g.room.pieces[0].y))
	var what: String = e._piece_here().file
	n = g.room.pieces.size()
	e.press("a")
	e.choose(1, 2)
	ok(g.room.pieces.size() == n and g.room.pieces.any(func(p): return p.file == what), "another card with a piece in hand: the piece goes back")
	# a chest, tested twice
	card_of("Chests", "Wooden")
	var free := Vector2i(-1, -1)
	for y in range(e.w.inner.position.y + 2, e.w.inner.end.y - 1):
		for x in range(e.w.inner.position.x + 2, e.w.inner.end.x - 1): if free.x < 0 and not e.land.walk_at(Vector2i(x, y))[1] and not e.land.walk_at(Vector2i(x, y + 1))[1]: free = Vector2i(x, y)
	put_at(free)
	set_()
	shut()
	ok(g.chests.size() == 1, "a chest stands")
	var steps: int = e.w.log_.size()
	put_at(free + Vector2i(0, 1))
	e.press("start")
	await wait(20)
	ok(g.editor == null, "Start: Nigel goes")
	var kept = World.read(Play.own.file)
	ok(kept != null and kept.room_of(id) != null and kept.room_of(id).beings.size() == 1, "a test keeps the room in the file of the world")
	g.chests[0].open()
	g._remember(g.chests[0], "empty")
	g.open_editor()
	ok(await open(), "the editor opens again")
	ok(e.w.log_.size() == steps, "the steps can still be taken back (%d of %d)" % [e.w.log_.size(), steps])
	ok(e.card() == "Wooden", "the card is as before the test")
	put_at(free + Vector2i(0, 1))
	e.press("start")
	await wait(5)
	ok(g.chests[0].state == "closed", "the next test: the chest is full again (%s)" % g.chests[0].state)
	g.open_editor()
	await open()
	# the cursor on a shut cell: the nearest free one
	put_at(free)
	e.press("start")
	await wait(5)
	ok(g.editor == null, "Start on a shut cell: the nearest free one")
	if g.editor == null:
		g.open_editor()
		await open()
	# name
	e.press("l3")
	row_of("Name")
	e.press("a")
	for i in 40: e.windows.letter(key("", KEY_BACKSPACE))
	e.press("b")
	shut()
	ok(e.w.name.strip_edges() != "", "a room is never without a name")
	# its door, a floor switch
	var dc: Vector2i = g.room_doors()[0][1][0]
	e.tool = e.PEN
	card_of("Furniture", e.things["Furniture"][0][0])
	put_at(dc)
	steps = e.w.log_.size()
	e.press("a")
	ok(e.windows.title() == "Door" and str(e.windows.rows()[0][1]).begins_with("Outside"), "A before the door: its window, it leads outside")
	shut()
	ok(e.w.log_.size() == steps, "only looked at: no step")
	card_of("Triggers", "Round")
	put_at(free + Vector2i(0, 1))
	set_()
	ok(e.windows.what == "being" and g.cast_.plates.size() == 1, "a floor switch in a room, its window")
	shut()
	ok(await to_world(), "back to the world")
	ok(e.w.room_of(id) != null and e.w.room_of(id).beings.size() == 2, "the room is kept there, also what came after the last test")      # the chest and the floor switch
	# a dungeon: enemies, a door to the other room that waits until they are beaten
	ok(await new_room(0, "dungeon"), "a new room from a dungeon with four doors")
	ok(g.room_doors().size() == 4 and g.grates.size() == 3, "four doors, three lead nowhere yet")
	card_of("Enemies", "Orc, yellow")
	e.tool = e.PEN
	put_at(Vector2i(14, 14))
	set_()
	ok(g.foes.size() == 1, "an orc stands")
	card_of("Furniture", "Crate Iron")
	e.go(Vector2(180, 180))
	set_()
	ok(g.room.pieces.size() == 1 and g.room.pieces[0].z == 32.0 and g.cells[Vector2i(11, 11)][1], "a crate stands on the floor and in the way")
	put_at(g.room_doors()[1][1][0])
	e.press("a")
	ok(e.windows.rows()[0][1] == "Shut" and e.windows.rows()[1][1] == "-", "the second door is shut")
	e.windows.row = 0
	e.windows.move(Vector2(1, 0))
	e.windows.move(Vector2(1, 0))
	ok(str(e.windows.rows()[0][1]).begins_with("My room"), "it leads into the other room: %s" % e.windows.rows()[0][1])
	e.windows.row = 1
	e.windows.move(Vector2(1, 0))
	ok(e.windows.rows()[1][1] == "All enemies are beaten", "it waits until they are beaten")
	shut()
	var q_ = g.room.beings.filter(func(v): return v.is == "door")
	ok(q_.size() == 1 and q_[0].to > 0 and q_[0].show_when == "clear" and g.grates[1].on, "a grate hangs in it")
	for i in 3: e.back(false)
	ok(g.room.beings.filter(func(v): return v.is == "door").is_empty(), "three steps back: as before")
	for i in 3: e.back(true)
	ok(g.room.beings.filter(func(v): return v.is == "door").size() == 1, "and done again")
	put_at(Vector2i(16, 18))
	e.press("start")
	await wait(30)
	ok(g.editor == null and g.foes.size() == 1 and g.grates[1].on, "Start: he is in it, the orc too")
	g.open_editor()
	ok(await open() and await to_world(), "and back to the world")
# ---- played: a house in the world, behind it a room with two doors, a dungeon with enemies, a floor switch, a chest and grates, a second one behind it, and out again ------------------
var robot
func do(jobs: String, seconds := 40.0) -> bool:      # true = done in time
	var here = current_scene
	robot.jobs = Array(jobs.split(";", false))
	robot.n = 0
	robot.stuck = 0
	var end := Time.get_ticks_msec() + int(seconds * 1000.0)
	while not robot.jobs.is_empty() and Time.get_ticks_msec() < end: await physics_frame
	return robot.jobs.is_empty()
func into(what: String, limit := 900) -> bool:      # until this scene stands and he may walk
	for i in limit:
		await physics_frame
		var s_ = current_scene
		if s_ != null and s_.is_node_ready() and s_.scene_file_path.contains(what) and s_.leaving == "" and s_.walk_left == 0 and s_.dark < 0.1 and s_ != g:
			g = s_
			await wait(8)                  # robot.gd drops a "door:" that is there when it sees a new scene
			print("world: in at (%.0f, %.0f, %.0f)" % [g.pos.x, g.pos.y, g.pos.z])
			return true
	return false
func cells_(at: Array) -> String: return "%.2f,%.2f" % [at[0] / 16.0, at[1] / 16.0]
func way_out(k: int) -> Array:         # the middle of a door of a dungeon
	for q in g.all_doors: if int(q.k) == k: return q.at
	return []
func door_by(side: String) -> int:
	for q in g.all_doors: if q.side == side: return int(q.k)
	return -1
func check_play() -> void:
	var w = World.fresh("Play", Vector2i(256, 256), false)
	w.begin()
	w.put("massan_homes/Massan_A.glb", 128 * 16 + 8, 120 * 16 + 8, 0.0, 0.0, 1.0)
	w.end()
	w.switches = ["Bridge"]
	# the doors of the dungeon 0: W 0, N 1, E 2, S 3
	w.rooms = [{"id": 1, "name": "Hall", "from": 691, "pieces": [], "beings": [{"is": "door", "k": 1, "x": 24.0, "y": 104.0, "to": 2, "switch": -1}, {"is": "person", "file": "townsfolk/Boy.glb", "x": 72.0, "y": 72.0, "turn": 0.0, "mode": "stand", "says": ["Hello"]}], "next_chest": 1},
		{"id": 2, "name": "Cellar", "from": 0, "kind": "dungeon", "pieces": [{"file": "shrine_movers/Crate_Iron.glb", "x": 168.0, "y": 168.0, "z": 32.0, "yaw": 0.0}], "beings": [
			{"is": "door", "k": 0, "x": 120.0, "y": 216.0, "to": -2, "switch": -1}, {"is": "door", "k": 3, "x": 216.0, "y": 344.0, "to": 1, "switch": -1}, {"is": "door", "k": 1, "x": 216.0, "y": 120.0, "to": 3, "switch": -1, "show_when": "clear"}, {"is": "door", "k": 2, "x": 360.0, "y": 216.0, "to": -1, "switch": 0, "show_when": "on"},
			{"is": "foe", "file": "slime/Slime.glb", "type": 60, "x": 184.0, "y": 200.0, "turn": 0.0}, {"is": "foe", "file": "orc/Orc_yellow.glb", "type": 4, "x": 264.0, "y": 184.0, "turn": 0.0},
			{"is": "plate", "file": "shrine_movers/Switch_Round.glb", "x": 280.0, "y": 280.0, "turn": 0.0, "switch": 0, "kind": "stays"},
			{"is": "chest", "file": "massan_household/Chest.glb", "x": 152.0, "y": 280.0, "turn": 90.0, "id": 1, "item": "gold", "gold": 150, "switch": -1, "show_when": "clear"}], "next_chest": 2},
		{"id": 3, "name": "Behind", "from": 8, "kind": "dungeon", "pieces": [], "beings": [{"is": "door", "k": 0, "x": 216.0, "y": 344.0, "to": 2, "switch": -1}], "next_chest": 1}]
	w.next_room = 4
	var dd: Dictionary = preload("res://worlds/world_land.gd").door_of("massan_homes/Massan_A.glb", Vector2(128 * 16 + 8, 120 * 16 + 8), 0.0, 1.0)
	w.be({"is": "door", "file": "massan_homes/Massan_A.glb", "x": dd.cell.x * 16.0 + 8.0, "y": dd.cell.y * 16.0 + 8.0, "room": 593, "own": 1, "switch": -1}) if w.step_ != null else w._be({"is": "door", "file": "massan_homes/Massan_A.glb", "x": dd.cell.x * 16.0 + 8.0, "y": dd.cell.y * 16.0 + 8.0, "room": 593, "own": 1, "switch": -1})
	w.start = Vector2(dd.cell) * 16.0 + Vector2(8, 8) + dd.out * 64.0
	ok(w.write(), "a world with three rooms")
	robot = load("res://robot.gd").new()
	root.set_meta("robot", robot)
	Play.own = w
	Play.edit = false
	paused = false
	change_scene_to_file("res://worlds/world_play.tscn")
	if not await into("world_play"): return ok(false, "the world is played")
	await do("door:%.1f,%.1f" % [dd.cell.x + 0.5, dd.cell.y + 0.5])
	if not await into("own_room"): return ok(false, "through the door of the house into my room (%s)" % g.pos)
	ok(g.room.id == 1 and g.npcs.size() == 1, "through the door of the house into my room")
	await do("go:3.5,6.5;door:-0.6,6.5")
	if not await into("own_dungeon"): return ok(false, "by its second door into the dungeon (%s)" % g.pos)
	ok(g.room.id == 2 and absf(g.pos.x - 224.0) < 24.0 and g.pos.y > 290.0, "by its second door into the dungeon, in by the door that leads back (%.0f, %.0f)" % [g.pos.x, g.pos.y])
	await wait(90)
	var n_: int = door_by("N")
	var e_: int = door_by("E")
	var w_: int = door_by("W")
	ok(g.foes.size() == 2 and g.grates[n_].on and g.grates[e_].on and g.grates[w_].on and not g.grates.has(door_by("S")), "two enemies, three doors shut, the one he came by open")
	ok(not g.chests[0].box.visible and g.cells[Vector2i(10, 10)][1], "no chest yet, the crate stands in the way")
	await do("way:17.5,17.5", 30.0)
	await wait(20)
	ok(g.cast_.switch_on(0) and not g.grates[e_].on and g.grates[n_].on, "on the floor switch: the grate in the east goes up")
	robot.tough = true
	await do("fight:6000", 110.0)
	robot.tough = false
	await wait(60)
	ok(g.cast_.all_beaten() and not g.grates[n_].on and g.chests[0].box.visible, "both beaten: the grate in the north goes up, the chest is there")
	var purse: int = g.gold
	await do("way:10.5,17.5;push:W,10;act;wait:200", 30.0)
	ok(g.gold >= purse + 150 and g.gold < purse + 160, "150 golds out of the chest (%d, he at %.1f, %.1f)" % [g.gold - purse, g.pos.x / 16.0, g.pos.y / 16.0])
	await do("way:14,9;door:%s" % cells_(way_out(n_)), 30.0)
	if not await into("own_dungeon"): return ok(false, "north into the next dungeon (%s)" % g.pos)
	ok(g.room.id == 3 and g.pos.y > 290.0, "north into the next dungeon")
	await wait(30)
	await do("go:14,19;door:%s" % cells_(way_out(door_by("S"))), 30.0)
	if not await into("own_dungeon"): return ok(false, "and back (%s)" % g.pos)
	await wait(90)
	n_ = door_by("N")
	e_ = door_by("E")
	ok(g.room.id == 2 and g.pos.y < 190.0 and g.foes.size() == 2 and not g.grates[e_].on, "back in by the north door: the enemies stand again, the switch is still on")
	ok(g.chests[0].box.state == "empty", "the chest stays empty")
	robot.god = true
	await do("way:19,14;door:%s" % cells_(way_out(e_)), 40.0)
	if not await into("world_play"): return ok(false, "east out into the world (%s)" % g.pos)
	ok(Vector2(g.pos.x, g.pos.y).distance_to(Vector2(dd.cell) * 16.0) < 70.0, "east out into the world, before the house")
	# the other ways in: a cave mouth, the great tree, a hatch
	for v in [["opening/Cave_Mouth.glb", 90.0, "N"], ["game/near/trees/Warp_Open.glb", 315.0, "N"], ["kerker_things/Hatch_Open.glb", 0.0, "W"]]:
		var x = World.fresh("Ways", Vector2i(256, 256), false)
		x.begin()
		x.lay(x.box(Vector2i(100, 100), Vector2i(110, 120)), 5)
		var c := Vector2i(110, 110) if v[0].contains("Cave") else Vector2i(140, 110)
		var d3: Dictionary = preload("res://worlds/world_land.gd").door_of(v[0], Vector2(c) * 16.0 + Vector2(8, 8), v[1], 1.0)
		x.put(v[0], c.x * 16.0 + 8.0, c.y * 16.0 + 8.0, 16.0 if v[0].contains("Cave") else 0.0, v[1], 1.0, v[0].contains("Cave"))
		x.be({"is": "door", "file": v[0], "x": d3.cell.x * 16.0 + 8.0, "y": d3.cell.y * 16.0 + 8.0, "room": 0, "own": 1, "switch": -1})
		x.end()
		x.rooms = [{"id": 1, "name": "Cave", "from": 228, "kind": "dungeon", "pieces": [], "beings": [], "next_chest": 1}]
		x.start = Vector2(d3.cell) * 16.0 + Vector2(8, 8) + d3.out * 60.0
		x.write()
		Play.own = x
		Play.edit = false
		g = null
		if root.has_meta("journey"): root.remove_meta("journey")
		change_scene_to_file("res://worlds/world_play.tscn")
		if not await into("world_play"): return ok(false, "%s: the world" % v[0])
		await do("door:%.1f,%.1f" % [d3.cell.x + 0.5, d3.cell.y + 0.5])
		if not await into("own_dungeon"):
			ok(false, "%s leads in (%s)" % [v[0], g.pos])
			continue
		var k1: int = g.first_door()
		var q3: Dictionary = g.all_doors[k1]
		await do("go:%.1f,%.1f;door:%s" % [(q3.at[0] + q3.dir[0] * 50.0) / 16.0, (q3.at[1] + q3.dir[1] * 50.0) / 16.0, cells_(q3.at)])
		if not await into("world_play"): return ok(false, "%s and out again (%s)" % [v[0], g.pos])
		ok(Vector2(g.pos.x, g.pos.y).distance_to(Vector2(d3.cell) * 16.0 + Vector2(8, 8)) < 60.0, "%s leads in and out again" % v[0])
	# falls in the dungeon while testing: the editor of that room
	root.remove_meta("robot")
	Play.edit = true
	g.open_editor()
	ok(await open(), "the editor again")
# ---- ladders and crates, with his real hands and feet -------------------------------------------------------------------------------------------------------------------------------
func at_(c: Vector2i, away := Vector2.ZERO) -> String: return "%.2f,%.2f" % [c.x + 0.5 + away.x, c.y + 0.5 + away.y]
func side_of(d: Vector2i) -> String: return {Vector2i(0, -1): "N", Vector2i(0, 1): "S", Vector2i(1, 0): "E", Vector2i(-1, 0): "W"}[d]
func climb_it(c: Vector2i, turn: float, where: String) -> void:      # up and down the ladder in this cell
	var out: Vector2i = preload("res://worlds/ladders.gd").OUT[int(turn / 90.0) % 4]
	var l: Dictionary = {}
	for v in g.ladders: if absf(v.x - c.x * 16.0 - 8.0) < 9.0 and absf(v.y - c.y * 16.0 - 8.0) < 9.0: l = v
	if l.is_empty(): return ok(false, where + ": the ladder is there")
	g.set_down(Vector2(c + out) * 16.0 + Vector2(8, 8))
	await wait(10)
	var low: float = g.pos.z
	await do("push:%s,%d" % [side_of(-out), int((l.top - l.low) * 2.0) + 90], 40.0)
	ok(absf(g.pos.z - l.top) < 1.0 and g.rail.is_empty(), "%s: up the ladder, %.0f to %.0f (he at %.0f)" % [where, l.low, l.top, g.pos.z])
	await do("push:%s,%d" % [side_of(out), int((l.top - l.low) * 2.0) + 110], 40.0)
	ok(absf(g.pos.z - low) < 1.0 and g.rail.is_empty(), "%s: and down again (he at %.0f)" % [where, g.pos.z])
func carry_it(c: Vector2i, plate: Vector2i, where: String) -> void:      # the crate north of him onto the floor switch north of him
	g.set_down(Vector2(c + Vector2i(0, 2)) * 16.0 + Vector2(8, 8))
	await wait(5)
	await do("push:N,14;act;wait:110", 20.0)
	var holds: bool = g.carry_act == "hold" if "carry_act" in g else g.load_act == "hold"
	ok(holds, "%s: he lifts it" % where)
	if not holds: print("FAIL  he (%.1f, %.1f, %.0f) %s crate %s things %s" % [g.pos.x / 16.0, g.pos.y / 16.0, g.pos.z, rad_to_deg(g.facing), c, g.things.map(func(d): return [d.type, d.pos]) if not "load_act" in g else g.wares.map(func(d): return [d.act, d.at])])
	await do("go:%s;go:%s;act;wait:130" % [at_(plate, Vector2(0, 2.2)), at_(plate, Vector2(0, 1.2))], 30.0)
	await do("push:S,24;wait:5", 10.0)      # not he himself stands on it
	ok(g.cast_.switch_on(0) and (g.carry_act if "carry_act" in g else g.load_act) == "", "%s: set down on the floor switch, it stays pressed" % where)
	if not g.cast_.switch_on(0) or (g.carry_act if "carry_act" in g else g.load_act) != "": print("FAIL  he (%.1f, %.1f, %.0f) %s plate %s things %s" % [g.pos.x / 16.0, g.pos.y / 16.0, g.pos.z, rad_to_deg(g.facing), plate, g.things.map(func(d): return [d.type, d.pos, d.act]) if not "load_act" in g else g.wares.map(func(d): return [d.act, d.at])])
func check_hands() -> void:
	var L = preload("res://worlds/ladders.gd")
	var crate := func(f: String, c: Vector2i) -> Dictionary: return {"is": "crate", "file": f, "x": c.x * 16.0 + 8.0, "y": c.y * 16.0 + 8.0, "turn": 0.0, "name": ""}
	var plate := func(c: Vector2i) -> Dictionary: return {"is": "plate", "file": "shrine_movers/Switch_Round.glb", "x": c.x * 16.0 + 8.0, "y": c.y * 16.0 + 8.0, "turn": 0.0, "name": "", "switch": 0, "kind": "while"}
	var ladder := func(c: Vector2i, t: float) -> Dictionary: return {"is": "ladder", "file": "ladder/Iron.glb", "x": c.x * 16.0 + 8.0, "y": c.y * 16.0 + 8.0, "turn": t, "name": "", "switch": -1}
	var w = World.fresh("Hands", Vector2i(256, 256), false)
	w.switches = ["One"]
	w.begin()
	w.lay(w.box(Vector2i(110, 100), Vector2i(120, 110)), 6)
	w.be(ladder.call(Vector2i(115, 111), 0.0))
	w.be(ladder.call(Vector2i(121, 105), 90.0))
	w.be(crate.call("harbour_things/Dock_Crate.glb", Vector2i(130, 130)))
	w.be(plate.call(Vector2i(134, 126)))
	w.end()
	w.start = Vector2(128 * 16 + 8, 128 * 16 + 8)
	w.write()
	robot = load("res://robot.gd").new()
	root.set_meta("robot", robot)
	Play.own = w
	Play.edit = false
	paused = false
	g = null
	if root.has_meta("journey"): root.remove_meta("journey")
	change_scene_to_file("res://worlds/world_play.tscn")
	if not await into("world_play"): return ok(false, "the world")
	await climb_it(Vector2i(115, 111), 0.0, "outdoors")
	await climb_it(Vector2i(121, 105), 90.0, "outdoors, looking east")
	await carry_it(Vector2i(130, 130), Vector2i(134, 126), "outdoors")
	# a room of every kind with a wall high enough and free floor for the rest
	for q in [[229, "dungeon", "the mines"], [7, "dungeon", "the shrine"], [598, "", "a house"], [676, "", "another house"]]:
		w.rooms = [{"id": 1, "name": "R", "from": q[0], "pieces": [], "beings": [], "next_chest": 1}]
		if q[1] != "": w.rooms[0].kind = q[1]
		for pass_ in 2:
			w.write()
			Play.own = w
			var j := {"world_door": {"file": w.file, "at": [2000, 2000], "dir": [0, 1], "lit": {}}}
			w.lead_into(j, 1, false)
			root.set_meta("journey", j)
			g = null
			change_scene_to_file(World.scene_of(w.rooms[0]))
			if not await into("own_"): return ok(false, "%s opens" % q[2])
			if pass_ == 1: break
			# where: seen from the walk map
			var b: Array = w.rooms[0].beings
			var in_: Array = g.spec.inner
			var free := func(c: Vector2i) -> bool: return g.base_cells.has(c) and not g._walk(c)[1] and Rect2(in_[0], in_[1], in_[2] - in_[0], in_[3] - in_[1]).has_point(Vector2(c) * 16.0 + Vector2(8, 8))
			var all: Array = g.base_cells.keys().filter(free)
			all.sort()
			for c in all:
				var t: float = L.turn_for(g._walk, c, 0.0)
				if t < 0.0 or not free.call(c + L.OUT[int(t / 90.0) % 4]) or not free.call(c - L.OUT[int(t / 90.0) % 4]) or absf(g._walk(c + L.OUT[int(t / 90.0) % 4])[0] - g._walk(c)[0]) > 1.0: continue
				b.append(ladder.call(c, t))
				break
			for c in all:
				var z: float = g._walk(c)[0]
				if range(0, 7).all(func(k): return range(-1, 2).all(func(x): return free.call(c + Vector2i(x, -k)) and g._walk(c + Vector2i(x, -k))[0] == z)) and not b.any(func(v): return Vector2(v.x / 16.0, v.y / 16.0).distance_to(Vector2(c)) < 8.0):
					b.append(crate.call("massan_household/Vase.glb" if q[1] == "" else "shrine_movers/Crate_Iron.glb", c - Vector2i(0, 2)))
					b.append(plate.call(c - Vector2i(0, 6)))
					break
		for v in w.rooms[0].beings:
			var c := Vector2i(int(v.x) / 16, int(v.y) / 16)
			if v.is == "ladder": await climb_it(c, v.turn, q[2])
			elif v.is == "crate": await carry_it(c, c - Vector2i(0, 4), q[2])
		print("--- %s: %s" % [q[2], w.rooms[0].beings.map(func(v): return v.is)])
	root.remove_meta("robot")
	Play.edit = true
	change_scene_to_file("res://slots.tscn")
	await is_at("slots")
	while current_scene.word != 4: current_scene._key("right")
	current_scene._key("ok")
	ok(await open(), "the editor again")
func is_at(what: String, limit := 600) -> bool:
	for i in limit:
		await process_frame
		if current_scene != null and current_scene.is_node_ready() and current_scene.scene_file_path.contains(what): return true
	return false
func check_list() -> void:
	# a slot of the game, which no own world may read or change
	var slot := '{"armour":"steel_breast","bag":{"garlic":3},"gold":777,"room":597}'
	var sf := OS.get_environment("LANDSTALKER_GODOT_SAVES").path_join("save1.json")
	var a := FileAccess.open(sf, FileAccess.WRITE)
	a.store_string(slot)
	a.close()
	var w = World.fresh("Wälder", Vector2i(256, 256), false)
	w.begin()
	w.put("town_things/Church.glb", 128 * 16 + 8, 110 * 16 + 8, 0.0, 0.0, 1.0)
	w.be({"is": "chest", "file": "massan_household/Chest.glb", "x": 150 * 16 + 8.0, "y": 150 * 16 + 8.0, "turn": 0.0, "name": "", "id": 1, "item": "gold", "gold": 50, "switch": -1})
	w.end()
	w.start = Vector2(140 * 16 + 8, 140 * 16 + 8)
	w.write()
	DirAccess.remove_absolute(World.folder().path_join("saves/" + w.file.get_file().get_basename() + ".json"))
	paused = false
	if root.has_meta("journey"): root.remove_meta("journey")
	change_scene_to_file("res://slots.tscn")
	ok(await is_at("slots"), "the file select")
	for k in ["right", "right", "right", "ok"]: current_scene._key(k)
	ok(await is_at("world_list"), "Worlds: the list")
	var l = current_scene
	for i in l.worlds.size(): if l.worlds[i][1] == "Wälder": l.row = i
	ok(l.worlds[l.row][3].is_empty(), "this world is new")
	robot = load("res://robot.gd").new()
	root.set_meta("robot", robot)
	g = null
	l.key("ok")
	if not await into("world_play"): return ok(false, "it is played")
	ok(g.editor == null and Vector2(g.pos.x, g.pos.y).distance_to(w.start) < 20.0 and g.gold == 200 and int(g.journey.get("bag", {}).get("garlic", 0)) == 0, "from its start, with nothing of the game in the slot (%d golds)" % g.gold)
	ok(not preload("res://build_mode.gd").possible(g), "no editor while it is played")
	g.chests[0].gold = 50
	g.gold += 50
	g._remember(g.chests[0], "empty")
	g.journey.get_or_add("bag", {})["ekeeke"] = 2
	await do("way:144,146")
	var was := Vector2(g.pos.x, g.pos.y)
	g._quits()
	change_scene_to_file("res://slots.tscn")
	ok(await is_at("slots") and current_scene.word == 3 and not root.has_meta("own_save"), "out: the file select stands on Worlds")
	current_scene._key("ok")
	await is_at("world_list")
	l = current_scene
	ok(l.worlds[l.row][1] == "Wälder" and int(l.worlds[l.row][3].get("gold", 0)) == 250, "the list shows how far he is (%s)" % [l.worlds[l.row][3].get("gold")])
	g = null
	l.key("ok")
	if not await into("world_play"): return ok(false, "on in it")
	ok(Vector2(g.pos.x, g.pos.y).distance_to(was) < 6.0 and g.gold == 250 and int(g.journey.bag.ekeeke) == 2, "on where he was, with what he had")
	ok(g.chests.is_empty() or g.chests[0].box.state == "empty", "the chest stays empty")
	# the church of the game behind a door: its Record Book writes into the file of the world
	var dd: Dictionary = preload("res://worlds/world_land.gd").door_of("town_things/Church.glb", Vector2(128 * 16 + 8, 110 * 16 + 8), 0.0, 1.0)
	g.set_down(Vector2(dd.cell) * 16.0 + Vector2(8, 8) + dd.out * 40.0)
	await do("door:%.1f,%.1f" % [dd.cell.x + 0.5, dd.cell.y + 0.5])
	if not await into("room.tscn"): return ok(false, "into the church (%s)" % g.pos)
	g.journey.gold = 260
	g._save_game()
	ok(FileAccess.get_file_as_string(sf) == slot, "the Record Book of a church in an own world leaves the slot of the game alone")
	var s2: Dictionary = preload("res://worlds/world_save.gd").read(w.file)
	ok(int(s2.get("gold", 0)) == 260 and s2.has("world_door"), "it writes into the file of the world")
	change_scene_to_file("res://worlds/world_list.tscn")
	await is_at("world_list")
	g = null
	current_scene.key("ok")
	if not await into("world_play"): return ok(false, "on after the church")
	ok(Vector2(g.pos.x, g.pos.y).distance_to(Vector2(dd.cell) * 16.0 + Vector2(8, 8)) < 60.0 and g.gold == 260, "on before the church")
	# falls: the file select, what was kept is still there
	g._quits()
	g.journey.bag.ekeeke = 0
	g.health = 0
	ok(await is_at("slots", 1500), "falls: the file select")
	current_scene._key("ok")
	await is_at("world_list")
	current_scene.key("anew")
	ok(current_scene.ask and not current_scene.yes, "X: begin anew? No")
	current_scene.key("right")
	g = null
	current_scene.key("ok")
	if not await into("world_play"): return ok(false, "begun anew")
	ok(Vector2(g.pos.x, g.pos.y).distance_to(w.start) < 20.0 and g.gold == 200, "begun anew: from the start, nothing in the bag")
	ok(FileAccess.get_file_as_string(sf) == slot, "the slot of the game is as it was")
	root.remove_meta("robot")
	# the game itself from its slot, as before
	change_scene_to_file("res://slots.tscn")
	await is_at("slots")
	for k in ["left", "left", "left", "ok", "ok"]: current_scene._key(k)
	ok(await is_at("room.tscn", 1500) and int(current_scene.journey.get("gold", 0)) == 777 and current_scene.number == 597 and current_scene.SAVE_FILE == sf, "Start, slot 1: the game with its own save, in its church")
	# and the editor again
	change_scene_to_file("res://slots.tscn")
	await is_at("slots")
	while current_scene.word != 4: current_scene._key("right")
	current_scene._key("ok")
	ok(await open() and not root.has_meta("own_played"), "Editor in the bar: the editor")
func check_templates() -> void:        # every room of the game as walls: loads, every piece can be taken up, back
	var l: Array = e.windows._templates().duplicate()
	var far := []
	var no_card := []
	var bare := []
	var no_door := []
	var no_model := []
	for q in l:
		if not await new_room(q[0], q[2]):
			ok(false, "room %d %s opens" % [q[0], q[1]])
			if not await open(): return
			if "room" in g and not g.room.is_empty(): await to_world()
			shut()
			continue
		for p in g.room.pieces.duplicate():
			e.go(Vector2(p.x, p.y))
			if e._piece_here() == null: far.append("%d %s" % [q[0], p.file])
			var has := false
			for i in 3: has = has or e.things[e.groups[i][1]].any(func(v): return v[1] == p.file)
			if not has and not p.file in no_card and not p.file.begins_with("massan_rooms/"): no_card.append(p.file)
		for i in g.room.pieces.size(): if g.piece_nodes[i] == null: no_model.append(g.room.pieces[i].file)
		var some: bool = false
		for c in g.cells: some = some or e.w.has(c) and not g.cells[c][1]
		if not some: ok(false, "room %d has floor to stand on" % q[0])
		for d in g.room_doors():
			var there_ := false
			for c in d[1]:
				e.go(Vector2(c) * 16.0 + Vector2(8, 8))
				there_ = there_ or int(e._door_here().get("k", -1)) == d[0]
			if not there_: no_door.append("%d door %d %s" % [q[0], d[0], g.room_doors()])
		var on_top: Array = g.room.pieces.filter(func(p): return not p.has("wall") and float(p.get("z", 0.0)) - g._floor(p.x, p.y) > -900.0 and g.room.pieces.any(func(o): return o != p and not o.has("wall") and float(o.get("z", 0.0)) < float(p.get("z", 0.0)) - 5.0 and g._box(o.file).end.y > 6.0 and Vector2i(int(p.x) / 16, int(p.y) / 16) in g._foot_cells(o)))
		for p in on_top: g.room.pieces.erase(p)      # what stands on a table goes, the table stays in the way
		g.rebuild()
		for p in on_top:
			var c := Vector2i(int(p.x) / 16, int(p.y) / 16)
			if g.base_cells.has(c) and g.base_cells[c][1] and not g.cells[c][1]: bare.append("%d %s" % [q[0], p.file])
		if not await to_world(): return ok(false, "back from %d" % q[0])
	ok(far.is_empty(), "every piece can be reached with the cursor: %s" % [far.slice(0, 12)])
	ok(no_door.is_empty(), "every door can be reached with the cursor: %s" % [no_door.slice(0, 20)])
	ok(bare.is_empty(), "what stood on furniture is taken away, the furniture stays in the way: %s" % [bare.slice(0, 12)])
	ok(no_card.is_empty(), "every piece has a card: %s" % [no_card.slice(0, 12)])
	ok(no_model.is_empty(), "every piece has a model: %s" % [no_model.slice(0, 12)])
	print("--- %d rooms as walls" % l.size())

# ---- what else can go wrong ----------------------------------------------------------------------------------------------------------------------------------------------------------
func button(b: int, held := 4) -> void:      # a real press of the controller
	var ev := InputEventJoypadButton.new()
	ev.button_index = b as JoyButton
	ev.pressed = true
	Input.parse_input_event(ev)
	await create_timer(held / 60.0, true).timeout
	var u := ev.duplicate()
	u.pressed = false
	Input.parse_input_event(u)
	await wait(3)
func stick(x: float, y: float) -> void:
	for i in 2:
		var ev := InputEventJoypadMotion.new()
		ev.axis = i as JoyAxis
		ev.axis_value = [x, y][i]
		Input.parse_input_event(ev)
func own_scene(w, id: int, edit := false) -> bool:      # straight into a room of this world
	Play.own = w
	var j := {"world_door": {"file": w.file, "at": [w.start.x, w.start.y], "dir": [0, 1], "lit": {}}}
	w.lead_into(j, id, edit)
	root.set_meta("journey", j)
	g = null
	paused = false
	change_scene_to_file(World.scene_of(w.room_of(id)))
	return await into("own_")
func to_editor() -> bool:
	if root.has_meta("robot"): root.remove_meta("robot")
	Play.edit = true
	paused = false
	change_scene_to_file("res://slots.tscn")
	await is_at("slots")
	while current_scene.word != 4: current_scene._key("right")
	current_scene._key("ok")
	return await open()
func check_more() -> void:
	# real buttons: A held paints on, B short / held, Y wheel, d-pad, Select, L3, triggers
	ok(await to_editor(), "the editor")
	card_of("Grounds", "Path")
	e.tool = e.PEN
	e.wide = 1.0
	put_at(Vector2i(100, 100) if e.w.size.x > 120 else Vector2i(40, 40))
	var c: Vector2i = e.cell
	var n: int = e.w.log_.size()
	var ev := InputEventJoypadButton.new()
	ev.button_index = JOY_BUTTON_A
	ev.pressed = true
	Input.parse_input_event(ev)
	await wait(4)
	stick(0.0, 1.0)
	await create_timer(0.8, true).timeout
	stick(0.0, 0.0)
	ev = ev.duplicate()
	ev.pressed = false
	Input.parse_input_event(ev)
	await wait(4)
	ok(e.w.log_.size() == n + 1 and e.w.ground(c) == 1 and e.cell != c and e.w.ground(e.cell) == 1 and e.mode == "", "A held and the stick: one stroke of path, one step (%d, %s to %s)" % [e.w.log_.size() - n, c, e.cell])
	await button(JOY_BUTTON_B)
	ok(e.w.log_.size() == n and e.w.ground(c) == 0, "B: taken back")
	await button(JOY_BUTTON_B, 40)
	ok(e.w.log_.size() == n + 1, "B held: done again (%d)" % (e.w.log_.size() - n))
	await button(JOY_BUTTON_Y)
	ok(e.tool == e.RECT, "Y: the next tool")
	stick(0.0, -1.0)
	ev = InputEventJoypadButton.new()
	ev.button_index = JOY_BUTTON_Y
	ev.pressed = true
	Input.parse_input_event(ev)
	await create_timer(0.6, true).timeout
	ev = ev.duplicate()
	ev.pressed = false
	Input.parse_input_event(ev)
	stick(0.0, 0.0)
	await wait(4)
	ok(e.tool == e.PEN and e.wheel == -1, "Y held and the stick up: the wheel, Pen")
	await button(JOY_BUTTON_BACK)
	ok(e.in_cards, "Select: the cards")
	var was: int = e.pick.get(e.group, 0)
	await button(JOY_BUTTON_DPAD_RIGHT)
	ok(e.all_card == was + 1 and e.pick[e.group] == was, "d-pad: the next card, not taken yet")
	await button(JOY_BUTTON_A)
	ok(not e.in_cards and e.pick[e.group] == was + 1, "A: taken")
	# Show all: another category, B leaves all as it was, Recent, the wheel with Undo
	var g0: int = e.group
	var p0: int = e.pick[e.group]
	await button(JOY_BUTTON_BACK)
	for i in 3: await button(JOY_BUTTON_RIGHT_SHOULDER)
	ok(e.all_group == g0 + 3 and e.group == g0, "R1: another category is shown, the one in hand stays")
	await button(JOY_BUTTON_DPAD_DOWN)
	await button(JOY_BUTTON_B)
	ok(not e.in_cards and e.group == g0 and e.pick[g0] == p0 and e.w.log_.size() == n + 1, "B: nothing has changed, nothing taken back")
	card_of("Flowers", "Tulips")
	e.wide = 1.0
	put_at(c)
	set_()
	card_of("Grounds", "Sand")
	put_at(c + Vector2i(1, 1))
	set_()
	ok(e.recent().slice(0, 2) == [["Grounds", 2], ["Flowers", 2]], "Recent: what was set last stands first (%s)" % [e.recent()])
	await button(JOY_BUTTON_BACK)
	print("--- page of %s, %d cards a row" % [e.face.size, e._all_cols()])
	for i in 6: if not e.in_recent: await button(JOY_BUTTON_DPAD_UP)      # without a picture the window may be narrow
	ok(e.in_recent and e.all_card < e.recent().size(), "up from the first row: Recent")
	while e.all_card > 0: e._card_step(Vector2(-1, 0))
	await button(JOY_BUTTON_DPAD_RIGHT)
	await button(JOY_BUTTON_A)
	ok(e.card() == "Tulips" and not e.in_cards, "A: the one used before is in hand again (%s)" % e.card())
	var most_ := true
	for k in e.groups.size():              # every card can be reached and is in sight
		e.choose(k, 0)
		e.press("select")
		for i in e.cards_of(k).size():
			e.all_card = i
			e._follow_all()
			most_ = most_ and i / e._all_cols() >= e.all_top and i / e._all_cols() < e.all_top + e._all_rows()
		e.all_card = 0
		e._follow_all()
		for i in 60: e._card_step(Vector2(0, 1))
		most_ = most_ and e.all_card / e._all_cols() == (e.cards_of(k).size() - 1) / e._all_cols()
		e.press("b")
	ok(most_, "every card of every category comes into sight")
	card_of("Flowers", "Tulips")
	var n1: int = e.w.log_.size()
	stick(-0.87, -0.5)
	ev = InputEventJoypadButton.new()
	ev.button_index = JOY_BUTTON_Y
	ev.pressed = true
	Input.parse_input_event(ev)
	await create_timer(0.6, true).timeout
	ok(e.wheel == 5, "Y held, the stick up to the left: Undo in the wheel (%d)" % e.wheel)
	ev = ev.duplicate()
	ev.pressed = false
	Input.parse_input_event(ev)
	stick(0.0, 0.0)
	await wait(4)
	ok(e.w.log_.size() == n1 - 1 and e.tool == e.PEN and e.wheel == -1, "let go: one step back, the tool stays")
	e.back(true)
	c = e.cell
	card_of("Grounds", "Path")
	put_at(c)
	n = e.w.log_.size() - 1
	c = e.cell
	await button(JOY_BUTTON_DPAD_RIGHT)
	ok(absi(e.cell.x - c.x) + absi(e.cell.y - c.y) == 1, "d-pad: one cell")
	await button(JOY_BUTTON_LEFT_STICK)
	ok(e.windows.what == "menu", "L3: the menu")
	await button(JOY_BUTTON_DPAD_DOWN)
	ok(e.windows.row == 1, "down: the next line")
	await button(JOY_BUTTON_B)
	ok(e.windows.what == "" and e.w.log_.size() == n + 1, "B: shut, nothing taken back behind it")
	await button(JOY_BUTTON_START)
	await wait(20)
	if g.editor != null: print("FAIL  says '%s', window '%s', cell %s %s" % [e.say, e.windows.what, e.cell, e.land.walk_at(e.cell)])
	ok(g.editor == null, "Start: test")
	await button(JOY_BUTTON_LEFT_STICK)
	ok(await open(), "a click of the left stick: back")
	# a deleted world leaves no save for the next one of the same file
	var d = World.fresh("Gone", Vector2i(64, 64), false)
	d.write()
	DirAccess.make_dir_recursive_absolute(World.folder().path_join("saves"))
	var Save = preload("res://worlds/world_save.gd")
	var f := FileAccess.open(Save.path(d.file), FileAccess.WRITE)
	f.store_string('{"gold":999}')
	f.close()
	e.press("l3")
	row_of("Worlds")
	e.press("a")
	if not row_of("Gone"): print("FAIL  window '%s' %s" % [e.windows.what, e.windows.rows().map(func(v): return v[0])])
	ok(row_of("Gone"), "the world is in the list")
	e.press("x")
	row_of("Delete")
	e.press("a")
	shut()
	ok(not FileAccess.file_exists(d.file), "deleted")
	d = World.fresh("Gone", Vector2i(64, 64), false)
	d.write()
	ok(Save.read(d.file).is_empty(), "a new world of the same name begins new")
	# a copy is a world of its own
	e.press("l3")
	row_of("Worlds")
	e.press("a")
	row_of("Gone")
	e.press("y")
	shut()
	var names: Array = World.list().map(func(v): return World.read(v).name)
	ok("Gone 2" in names, "Y: a copy (%s)" % [names])
	# what chests hold, in all three kinds of places
	var W_ = preload("res://worlds/world_windows.gd")
	var all: Array = W_.contents()
	var w = World.fresh("More", Vector2i(256, 256), false)
	w.rooms = [{"id": 1, "name": "H", "from": 593, "pieces": [], "beings": [], "next_chest": 1}, {"id": 2, "name": "D", "from": 0, "kind": "dungeon", "pieces": [], "beings": [], "next_chest": 1}]
	w.next_room = 3
	w.start = Vector2(128 * 16 + 8, 128 * 16 + 8)
	w.begin()
	w.be({"is": "person", "file": "townsfolk/Boy.glb", "x": 128 * 16 + 8.0, "y": 125 * 16 + 8.0, "turn": 0.0, "mode": "stand", "says": ["Grüße, Nigel! Schön, dass du da bist.", "Second page"], "name": ""})
	w.end()
	for r in w.rooms:
		var at: Vector2i = Vector2i(5, 5) if r.id == 1 else Vector2i(14, 14)
		r.beings.append({"is": "person", "file": "townsfolk/Boy.glb", "x": at.x * 16.0 + 8.0, "y": at.y * 16.0 + 8.0, "turn": 0.0, "mode": "stand", "says": ["Grüße, Nigel! Schön, dass du da bist.", "Second page"], "name": ""})
	w.write()
	Play.edit = false
	robot = load("res://robot.gd").new()
	root.set_meta("robot", robot)
	for where in ["world", "house", "dungeon"]:
		if where == "world":
			Play.own = w
			g = null
			paused = false
			if root.has_meta("journey"): root.remove_meta("journey")
			change_scene_to_file("res://worlds/world_play.tscn")
			if not await into("world_play"): return ok(false, "the world")
		elif not await own_scene(w, 1 if where == "house" else 2): return ok(false, "the " + where)
		var npc: Dictionary = g.npcs.filter(func(v): return v.get("talk", -1) >= 1000)[0]
		g.set_down(Vector2(npc.pos.x, npc.pos.y + 32.0))
		await wait(6)
		npc = g.npcs.filter(func(v): return v.get("talk", -1) >= 1000)[0]
		var said := []
		robot.jobs = ["push:N,12", "act", "wait:20"]
		robot.n = 0
		for i in 900:
			await physics_frame
			var now: String = str(g.talk_text) if g.talk_mode != "" else ""
			if now != "" and (said.is_empty() or said[-1] != now): said.append(now)
			if robot.jobs.is_empty(): break
		if said.is_empty(): print("FAIL  he %s %s, figures %s, ahead %s" % [g.pos, rad_to_deg(g.facing), g.npcs.map(func(v): return [v.pos, v.get("talk")]), g._person_ahead()])
		ok(said.size() == 2 and said[0].contains("Grüße") and said[1].contains("Second"), "%s: he speaks with the figure, two pages (%s)" % [where, said])
		var bad_ := []
		for k in all:
			var q := {"is": "chest", "file": "massan_household/Chest.glb", "x": npc.pos.x, "y": npc.pos.y, "turn": 0.0, "name": "", "id": 7, "item": k, "gold": 120 if k == "gold" else 0, "switch": -1}
			g.journey.chests = {}
			if where == "world":
				for o in w.beings_near(Vector2(npc.pos.x, npc.pos.y), 20.0): w.beings[World.block_of(World.cell_of(o.x, o.y))].erase(o)
				w._be(q)
			else: g.room.beings = [q]
			g.set_down(Vector2(npc.pos.x, npc.pos.y + 30.0))
			await wait(3)
			var gold_: int = g.gold if "gold" in g else int(g.journey.get("gold", 200))
			var bag_: int = int(g.journey.get("bag", {}).get(k, 0))
			var life_: int = int(g.journey.get("life", 0))
			await do("push:N,10;act;wait:60", 12.0)
			if k == "gold" and g.journey.get("chests", {}).is_empty(): print("FAIL  %s: he %s %s, chests %s, ahead %s, mode '%s'" % [where, g.pos, rad_to_deg(g.facing), g.chests.map(func(v): return [v.get_meta("at"), v.state, v.visible] if where == "house" else v.at.pos), g._chest_ahead(), g.talk_mode], " cells ", range(5, 9).map(func(y): return g.cells.get(Vector2i(5, y))), " ground ", g._ground_at(g.pos.x, g.pos.y - 3.0, g.pos.z, false), " npc ", g._npc_at(g.pos.x, g.pos.y - 3.0, g.pos.z, {}), " held ", g.held, " load '", g.load_act if "load_act" in g else "", "' wares ", g.wares.size() if "wares" in g else 0, " robot ", robot.jobs, " ", g.leaving, g.walk_left)
			for i in 500:
				await physics_frame
				if g.talk_mode == "" and (g.chests.is_empty() or (g.chests[0].box if where != "house" else g.chests[0]).state in ["empty", "closed"]): break
			var right: bool = (g.gold if "gold" in g else int(g.journey.get("gold", 200))) == gold_ + 120 if k == "gold" else int(g.journey.get("life", 0)) == life_ + 1 if k == "life_stock" else true if k == "" else int(g.journey.get("bag", {}).get(k, 0)) == bag_ + 1
			if not right or str(g.journey.get("chests", {}).values()) != '["empty"]': bad_.append("%s %s" % [k, g.journey.get("chests", {}).values()])
		ok(bad_.is_empty(), "%s: %d kinds of things out of a chest %s" % [where, all.size(), bad_])
	# left inside a dungeon while it is played: on before the way in; falls there: the file select
	root.set_meta("own_played", true)
	root.set_meta("own_save", Save.path(w.file))
	g._quits()
	ok(Save.read(w.file).has("world_door"), "left in a dungeon: remembered")
	g.journey.get_or_add("bag", {})["ekeeke"] = 0
	g.health = 0
	ok(await is_at("slots", 3000), "falls in a dungeon while it is played: the file select")
	# tested from the editor of the world through a door, then the editor of the room, then back: the editor of the world
	w = World.fresh("Ways", Vector2i(256, 256), false)
	w.begin()
	w.put("massan_homes/Massan_A.glb", 128 * 16 + 8, 120 * 16 + 8, 0.0, 0.0, 1.0)
	w.end()
	var dd: Dictionary = preload("res://worlds/world_land.gd").door_of("massan_homes/Massan_A.glb", Vector2(128 * 16 + 8, 120 * 16 + 8), 0.0, 1.0)
	w._be({"is": "door", "file": "massan_homes/Massan_A.glb", "x": dd.cell.x * 16.0 + 8.0, "y": dd.cell.y * 16.0 + 8.0, "room": 593, "own": 1, "switch": -1})
	w.rooms = [{"id": 1, "name": "H", "from": 593, "pieces": [], "beings": [], "next_chest": 1}]
	w.next_room = 2
	w.start = Vector2(dd.cell) * 16.0 + Vector2(8, 8) + dd.out * 64.0
	w.write()
	Play.own = w
	Play.edit = true
	if root.has_meta("journey"): root.remove_meta("journey")
	change_scene_to_file("res://worlds/world_play.tscn")
	await open()
	e.press("start")
	await wait(10)
	robot.god = false
	g.robot = robot
	g.robot_asked = true
	await do("door:%.1f,%.1f" % [dd.cell.x + 0.5, dd.cell.y + 0.5])
	if not await into("own_room"): return ok(false, "through the door while testing")
	g.open_editor()
	ok(await open() and "room" in g, "in the room a click of the stick opens its editor")
	card_of("Chests", "Wooden")
	put_at(Vector2i(5, 5))
	set_()
	shut()
	if g.room.beings.is_empty(): print("FAIL  nothing set: '%s' %s %s" % [e.say, e.cell, e.land.walk_at(e.cell)])
	root.remove_meta("robot")
	ok(await to_world(), "back to the world opens the editor of the world")
	ok(e.w.room_of(1).beings.size() == 1, "what was set in the room is kept")
	# every kind of change, without a test between, is there again: in the world and in its file
	ok(await new_room(0, "dungeon"), "a dungeon")
	var id: int = g.room.id
	card_of("Enemies", "Orc, yellow")
	put_at(Vector2i(12, 12))
	set_()
	card_of("Ladders", "Ladder, iron")
	card_of("Crates & jars", "Vase")
	put_at(Vector2i(14, 12))
	set_()
	card_of("Furniture", "Crate Iron")
	e.go(Vector2(260, 260))
	set_()
	put_at(g.room_doors()[2][1][0])
	e.press("a")
	row_of("Leads to")
	e.windows.move(Vector2(1, 0))
	row_of("Opens while")
	for i in 20:
		if int(e.windows.being.get("switch", -1)) >= 0: break
		e.windows.move(Vector2(1, 0))
	shut()
	e.press("l3")
	row_of("Name")
	e.press("a")
	for i in 30: e.windows.letter(key("", KEY_BACKSPACE))
	for ch in "Cellar": e.windows.letter(key(ch))
	e.press("b")
	shut()
	var made_: String = JSON.stringify(g.room, "", true)
	ok(await to_world(), "back")
	var there_ = e.w.room_of(id)
	var file_ = World.read(e.w.file).room_of(id)
	ok(there_.name == "Cellar" and there_.beings.size() == 3 and there_.pieces.size() == 1 and e.w.switches.size() == 1, "name, orc, vase, crate, door and switch are kept (%s, %d, %d, %s)" % [there_.name, there_.beings.size(), there_.pieces.size(), e.w.switches])
	ok(file_ != null and JSON.stringify(file_, "", true).length() == JSON.stringify(there_, "", true).length() and file_.name == "Cellar", "and they are in the file")
	card_of("Heights", "Level")
	e.step = 9
	put_at(Vector2i(60, 60))
	set_()
	ok(not e.w.saved, "not saved")
	e.notification(Node.NOTIFICATION_WM_CLOSE_REQUEST)
	ok(World.read(e.w.file).level(Vector2i(60, 60)) == 144.0, "the game closed while the editor is open: saved")
	e.g.edit_room(id, e.at)
	ok(await open() and g.room.name == "Cellar" and g.foes.size() == 1 and g.grates.has(2), "opened again: all there")
	ok(await to_world(), "back again")

# ---- in by every door of every room and out again -----------------------------------------------------------------------------------------------------------------------------------
func check_doors() -> void:
	var l: Array = load("res://worlds/world_windows.gd")._templates()
	var a := int(OS.get_environment("FROM"))
	var b := int(OS.get_environment("TO")) if OS.get_environment("TO") != "" else l.size()
	robot = load("res://robot.gd").new()
	robot.god = true
	if root.has_meta("robot"): root.remove_meta("robot")      # he walks in by himself, robot.gd would hold him in the door
	Play.edit = false
	paused = false
	var w = World.fresh("Doors%d" % a, Vector2i(64, 64), false)
	w.rooms = [{"id": 1, "name": "R", "from": 593, "pieces": [], "beings": [], "next_chest": 1}]
	w.write()
	var n := 0
	for i in range(a, mini(b, l.size())):
		var q: Array = l[i]
		var doors := 1
		var k := 0
		while k < doors:
			w.rooms[0] = {"id": 1, "name": "R", "from": q[0], "pieces": [], "beings": [], "next_chest": 1}
			if q[2] != "": w.rooms[0].kind = q[2]
			else:
				var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://rooms/room%d.json" % q[0]))      # furnished as in the game
				for o in d.pieces.size(): if not d.pieces[o].has("when") and not d.pieces[o].has("until"): w.rooms[0].pieces.append(d.pieces[o].merged({"orig": o}))
			for m in 12: w.rooms[0].beings.append({"is": "door", "k": m, "x": 8.0, "y": 8.0, "to": -1 if m == k else -2, "switch": -1})
			Play.own = w
			var j := {"world_door": {"file": w.file, "at": [512, 512], "dir": [0, 1], "lit": {}}}
			w.lead_into(j, 1, false)
			root.set_meta("journey", j)
			g = null
			change_scene_to_file(World.scene_of(w.rooms[0]))
			var name := "%s %d door %d" % ["dungeon" if q[2] != "" else "room", q[0], k]
			if not await into("own_"):
				ok(false, name + ": he cannot get in")
				break
			doors = g.room_doors().size()
			n += 1
			g.robot = robot
			g.robot_asked = true
			robot.gone = 0
			await wait(4)
			var here: Vector3 = g.pos
			var c = g.cells.get(Vector2i(floori(here.x / 16.0), floori(here.y / 16.0)))
			if c == null or here.z < c[0] - 3.0: ok(false, name + ": he stands in the ground at (%.1f, %.1f, %.0f), cell %s" % [here.x / 16.0, here.y / 16.0, here.z, c])
			# a few steps in, then out again
			var way: Vector2
			var at: Vector2
			if q[2] != "":
				var e_: Dictionary = g.all_doors.filter(func(v): return int(v.k) == k)[0]
				way = Vector2(e_.dir[0], e_.dir[1])
				at = Vector2(e_.at[0], e_.at[1])
			else:
				var e_: Dictionary = g.doors_[k]
				way = -Vector2(e_.dir[0], e_.dir[1])
				at = Vector2(e_.rect[0] + e_.rect[2] / 2.0, e_.rect[1] + e_.rect[3] / 2.0)
			var deep: Vector2 = (at + way * 44.0) / 16.0
			await do("go:%.2f,%.2f;wait:3" % [deep.x, deep.y], 4.0)      # jumps up the steps of a stair
			if current_scene != g or g.leaving != "": ok(false, name + ": a step into the room leads out again")
			else:
				var in_: float = (Vector2(g.pos.x, g.pos.y) - at).dot(way)
				await do("door:%.2f,%.2f" % [at.x / 16.0, at.y / 16.0], 5.0)
				if g.leaving == "" and current_scene == g: await do("way:%.2f,%.2f" % [at.x / 16.0, at.y / 16.0], 14.0)      # down a ledge: round by the steps
				if g.leaving == "" and current_scene == g:
					await do("push:%s,60" % side_of(-Vector2i(way)), 10.0)
				for f in 200:
					await physics_frame
					if current_scene != g: break
				if current_scene == g or current_scene == null or not current_scene.scene_file_path.contains("world_play"): ok(false, name + ": he does not get out (he %.1f, %.1f, %.0f, door %.1f, %.1f, %.0f units in)" % [g.pos.x / 16.0, g.pos.y / 16.0, g.pos.z, at.x / 16.0, at.y / 16.0, in_])
			k += 1
	print("--- %d doors of %d rooms" % [n, mini(b, l.size()) - a])

# ---- presses at random: no fault of the script may come (look into the log), undo leads back to the beginning ----------------------------------------------------------------------
# ---- houses drawn out to any size (house_kit.gd, house_hand.gd) -----------------------------------------------------------------------------------------------------------------
func house_at(c: Vector2i) -> Array:
	put_at(c)
	return e.drawn.here()
func draw(kind: String, a: Vector2i, b: Vector2i) -> Array:      # A on two corners
	card_of("Build a house", kind)
	put_at(a)
	e.press("a")
	put_at(b)
	e.press("a")
	return house_at(a)
func press_at(name: String, c: Vector2i, k := "a") -> void:
	card_of("Build a house", name)
	put_at(c)
	e.press(k)
func check_houses() -> void:
	var Kit = load("res://worlds/house_kit.gd")
	Play.own = World.fresh("Houses", Vector2i(256, 256), false)
	Play.edit = true
	paused = false
	change_scene_to_file("res://worlds/world_play.tscn")
	if not await open(): return ok(false, "the editor does not open")
	var w = e.w
	w.start = Vector2(200 * 16 + 8, 200 * 16 + 8)
	var wrong := []                          # every kind, many sizes: a mesh that stays over its ground, faces that look outwards
	for kind in Kit.KINDS:
		for s in [[4, 4, 1], [4, 9, 2], [5, 5, 1], [7, 6, 3], [13, 5, 1], [20, 20, 3]]:
			for look in ["plain", "S1.0d", "E1.0r,N1.0w,S2.0d", "N1.0b,N3.0r,S2.0r,W1.0w"]:
				if look.contains("3.0") and s[0] < 5: continue
				var f := "house/%s/%dx%dx%d/%s.glb" % [kind, s[0], s[1], s[2], look]
				var h: Dictionary = Kit.read(f)
				if Kit.file_of(h) != f and not look.contains(",") or Kit.doors(f).size() != look.count("d"): wrong.append([f, "name"])
				var n: Node3D = Kit.build(g, f)
				var m: Mesh = n.get_child(0).mesh
				var b := m.get_aabb()
				if b.size.x < s[0] * 16.0 - 1.0 or b.size.x > s[0] * 16.0 + 14.0 or b.size.z < s[1] * 16.0 - 1.0 or b.size.z > s[1] * 16.0 + 14.0 or b.position.y < -3.1 or b.get_center().abs().x > 2.0 or b.end.y > Kit.eave(h) + 75.0: wrong.append([f, b])
				var vol := 0.0
				for q in m.get_surface_count():
					var a := m.surface_get_arrays(q)
					var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
					var nn: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
					var ii: PackedInt32Array = a[Mesh.ARRAY_INDEX]
					var back := 0
					for i in range(0, ii.size(), 3):
						var c := (v[ii[i + 2]] - v[ii[i]]).cross(v[ii[i + 1]] - v[ii[i]])
						if c.length() > 0.05 and c.normalized().dot(nn[ii[i]] + nn[ii[i + 1]] + nn[ii[i + 2]]) < -0.3: back += 1
					if back > ii.size() / 3 / 50 + 2: wrong.append([f, str(m.surface_get_material(q).resource_name), "faces the wrong way", back, ii.size() / 3])
				n.free()
	ok(wrong.is_empty(), "three kinds in many sizes %s" % [wrong.slice(0, 6)])
	# drawn out: every direction, as large as drawn, the smallest size
	var n0 := things()
	var q := draw("Town house", Vector2i(30, 30), Vector2i(37, 35))
	ok(not q.is_empty() and q[0] == "house/town/8x6x1/plain.glb" and e.drawn.cells_of(q) == Rect2i(30, 30, 8, 6), "a town house from corner to corner %s" % [q])
	q = draw("Log house", Vector2i(60, 40), Vector2i(53, 32))
	ok(not q.is_empty() and e.drawn.cells_of(q) == Rect2i(53, 32, 8, 9), "drawn the other way %s" % [q])
	q = draw("Hut of Destel", Vector2i(70, 30), Vector2i(71, 30))
	ok(not q.is_empty() and e.drawn.cells_of(q) == Rect2i(70, 30, 4, 4), "never smaller than four cells %s" % [q])
	q = draw("Town house", Vector2i(90, 30), Vector2i(140, 33))
	ok(not q.is_empty() and e.drawn.cells_of(q).size.x == Kit.MOST, "never larger than %d" % Kit.MOST)
	ok(things() == n0 + 4, "four houses")
	card_of("Build a house", "Town house")      # held and let go
	put_at(Vector2i(30, 60))
	e.press("a")
	ok(e.drawn.busy() and things() == n0 + 4, "the first corner sets nothing yet")
	e.press("r")
	put_at(Vector2i(36, 66))
	await wait(3)
	q = house_at(Vector2i(33, 63))
	ok(not q.is_empty() and q[0] == "house/town/7x7x2/plain.glb" and not e.drawn.busy(), "A let go at the second corner, two floors with R1 %s" % [q])
	e.press("l")
	card_of("Build a house", "Log house")
	put_at(Vector2i(60, 60))
	e.press("a")
	put_at(Vector2i(66, 66))
	e.press("b")
	await wait(3)
	ok(things() == n0 + 5 and not e.drawn.busy(), "B leaves it")
	draw("Town house", Vector2i(35, 65), Vector2i(41, 70))
	ok(things() == n0 + 5, "not into another house")
	e.back(false)
	e.press("b")
	card_of("Build a house", "Town house")
	for i in 12: e.back(false)
	ok(things() == n0 and w.log_.is_empty(), "all taken back (%d)" % [things() - n0])
	# ground and trees under it
	card_of("Trees & plants", "Fir")
	e.wide = 1.0
	put_at(Vector2i(33, 33))
	set_()
	card_of("Heights", "Step up")
	put_at(Vector2i(35, 34))
	set_()
	var n1 := things()
	q = draw("Log house", Vector2i(30, 30), Vector2i(36, 36))
	ok(things() == n1 and absf(w.level(Vector2i(35, 34)) - w.level(Vector2i(30, 30))) < 0.5, "the ground under it is level, no tree in it")
	e.back(false)
	ok(w.level(Vector2i(35, 34)) > w.level(Vector2i(30, 30)) + 8.0 and things() == n1 and house_at(Vector2i(31, 31)).is_empty(), "one step back: tree and step stand again")
	# walls: nobody walks through, the door cell is free
	q = draw("Town house", Vector2i(100, 100), Vector2i(107, 105))
	ok(e.land.walk_at(Vector2i(100, 100))[1] and e.land.walk_at(Vector2i(107, 105))[1] and not e.land.walk_at(Vector2i(99, 100))[1] and not e.land.walk_at(Vector2i(108, 105))[1] and not e.land.walk_at(Vector2i(104, 106))[1], "its cells are shut, those round it are free")
	var has := func(k: String) -> String: return Kit.read(house_at(Vector2i(103, 103))[0]).parts.get(k, "")
	ok(Kit.read(house_at(Vector2i(103, 103))[0]).parts.is_empty() and e.land.doors_of(q[0], Vector2(q[1], q[2]), 0.0, 1.0).is_empty(), "no door and no window by itself")
	press_at("Door", Vector2i(104, 106))
	ok(has.call("S4.0") == "d", "its door is set")
	press_at("Window", Vector2i(104, 106))
	ok(has.call("S4.0") == "d", "no window over a door")
	press_at("Window", Vector2i(108, 100))
	ok(has.call("E0.0") == "w" and has.call("S4.0") == "d", "a window in the east wall, the others stay")
	press_at("Window", Vector2i(108, 100))
	ok(has.call("E0.0") == "", "A again takes it away")
	press_at("Round window", Vector2i(108, 101))
	press_at("Destel window", Vector2i(101, 106))
	ok(has.call("E1.0") == "r" and has.call("S1.0") == "b", "the round one and that of Destel in a town house")
	press_at("Window", Vector2i(108, 101))
	ok(has.call("E1.0") == "w", "another window in its place")
	press_at("Inn sign", Vector2i(106, 106))
	ok(has.call("S6.0") == "j", "a sign")
	press_at("Inn sign", Vector2i(106, 106), "x")
	ok(has.call("S6.0") == "", "X takes it away")
	press_at("Door", Vector2i(108, 103))
	ok(has.call("E3.0") == "d" and Kit.doors(house_at(Vector2i(103, 103))[0]).size() == 2, "a second door")
	press_at("Door", Vector2i(108, 103))
	ok(e.windows.what == "being" and e.windows._is() == "door" and row_of("Inside"), "A on it: its window")
	e.windows._change()
	e.windows.being.room = 593
	e.windows._changed()
	shut()
	ok(w.door_at(Vector2i(108, 103)) != null, "what is behind it is kept")
	# its window
	card_of("Build a house", "Town house")
	put_at(Vector2i(102, 102))
	e.press("a")
	ok(e.windows.what == "house", "A on a house: its window")
	for s in [["Width", 1, "9x6x1"], ["Width", -1, "8x6x1"], ["Depth", 1, "8x7x1"], ["Floors", 1, "8x7x2"], ["Floors", 1, "8x7x2"], ["Floors", 1, "8x7x3"]]:
		row_of(s[0])
		if s[2] == "8x7x2" and Kit.read(e.windows.home[0]).h == 2: continue
		e.windows.move(Vector2(s[1], 0))
		ok(e.windows.home[0].contains(s[2]) and e.drawn.cells_of(e.windows.home).position == Vector2i(100, 100), "%s %d: %s" % [s[0], s[1], e.windows.home[0]])
	row_of("Width")
	e.windows.move(Vector2(1, 0))
	ok(w.door_at(Vector2i(109, 103)) != null and w.door_at(Vector2i(108, 103)) == null and int(w.door_at(Vector2i(109, 103)).room) == 593, "one wider: what is behind its door went along")
	row_of("Kind")
	e.windows.move(Vector2(1, 0))
	ok(e.windows.home[0].begins_with("house/log/"), "another kind: %s" % e.windows.home[0])
	ok(Kit.read(e.windows.home[0]).parts.get("S1.0", "") == "b" and Kit.doors(e.windows.home[0]).size() == 2, "its doors and windows stay")
	row_of("Move elsewhere")
	e.windows.press("a")
	ok(e.windows.what == "" and e.drawn.carry != null, "it hangs at the cursor")
	put_at(Vector2i(130, 130))
	e.press("a")
	q = house_at(Vector2i(130, 130))
	ok(not q.is_empty() and house_at(Vector2i(102, 102)).is_empty() and w.door_at(World.cell_of(q[1] + Kit.doors(q[0])[0][0].x, q[2] + Kit.doors(q[0])[0][0].y)) != null, "set down elsewhere with the room behind its door")
	e.tool = e.PICKER
	put_at(Vector2i(130, 130))
	e.press("a")
	ok(e.tool == e.PEN and e.card() == "Log house" and e.drawn.floors == 3, "the picker takes kind and floors")
	e.drawn.floors = 1
	put_at(Vector2i(130, 130))
	e.press("x")
	ok(house_at(Vector2i(130, 130)).is_empty() and w.beings.values().all(func(l): return l.is_empty()), "X takes it away with its doors")
	for i in 60: e.back(false)
	ok(things() == n0 and w.log_.is_empty(), "all taken back again")
	for i in 60: e.back(true)
	ok(house_at(Vector2i(130, 130)).is_empty() and things() == n1, "all done again")
	# file, and through two doors of one house
	q = draw("Town house", Vector2i(120, 100), Vector2i(127, 106))
	press_at("Door", Vector2i(123, 107))
	press_at("Door", Vector2i(128, 103))
	var all := Kit.doors(house_at(Vector2i(122, 102))[0]) as Array
	for i in 2:
		var c := World.cell_of(q[1] + all[i][0].x, q[2] + all[i][0].y)
		press_at("Door", c)
		ok(e.windows.what == "being", "the window of door %d" % i)
		e.windows._change()
		e.windows.being.room = [593, 594][i]
		e.windows._changed()
		shut()
	w.start = Vector2(132 * 16 + 8, 112 * 16 + 8)
	ok(w.write(), "saved")
	var r_ = World.read(w.file)
	ok(r_ != null and r_.things.values().any(func(l): return l.any(func(v): return v[0] == house_at(Vector2i(122, 102))[0])), "its name is in the file")
	robot = load("res://robot.gd").new()
	root.set_meta("robot", robot)
	Play.own = r_
	Play.edit = false
	paused = false
	change_scene_to_file("res://worlds/world_play.tscn")
	if not await into("world_play"): return ok(false, "the world is played")
	for i in 2:
		var out: Vector2 = all[i][1]
		var c := Vector2(World.cell_of(q[1] + all[i][0].x, q[2] + all[i][0].y)) + Vector2(0.5, 0.5)
		g.pos = Vector3(c.x * 16.0 + out.x * 40.0, c.y * 16.0 + out.y * 40.0, g.pos.z)
		await wait(20)
		await do("door:%.1f,%.1f" % [c.x, c.y])
		if not await into("room.tscn"): return ok(false, "in through door %d (%s, %s)" % [i, g.pos, g.data.get("houses")])
		ok(true, "in through door %d" % i)
		var o: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://rooms/room%d.json" % [593, 594][i])).out
		var mid := Vector2(o.rect[0] + o.rect[2] / 2.0, o.rect[1] + o.rect[3] / 2.0) / 16.0
		await do("go:%.2f,%.2f;door:%.2f,%.2f" % [mid.x - o.dir[0] * 3.0, mid.y - o.dir[1] * 3.0, mid.x + o.dir[0], mid.y + o.dir[1]])
		if not await into("world_play"): return ok(false, "out of it again (%s, %s)" % [g.pos, o])
		ok(Vector2(g.pos.x, g.pos.y).distance_to(c * 16.0) < 70.0, "out of it again before the same door (%.0f, %.0f)" % [g.pos.x, g.pos.y])
	root.remove_meta("robot")
func loose_doors() -> Array:            # settings of doors where no door is (any more)
	var l := []
	for b in e.w.beings: for d in e.w.beings[b]:
		if d.is != "door": continue
		var c := World.cell_of(d.x, d.y)
		if not e.w.near(Vector2(d.x, d.y), 400.0).any(func(q): return e.land.doors_of(q[0], Vector2(q[1], q[2]), q[4], q[5]).any(func(dd): return dd.cell == c)): l.append(c)
	return l
func fresh_editor(called: String, size := Vector2i(256, 256)) -> bool:
	if root.has_meta("robot"): root.remove_meta("robot")
	Play.own = World.fresh(called, size, false)
	Play.own.start = Vector2(size) * 16.0 - Vector2(400, 400)
	Play.edit = true
	paused = false
	change_scene_to_file("res://worlds/world_play.tscn")
	return await open()
func check_houses2() -> void:           # second bug test (2027-01-02): real buttons, edges, water, rock, other things, own rooms behind doors of every side, many houses, damaged files
	var Kit = load("res://worlds/house_kit.gd")
	ok(await fresh_editor("Buttons"), "the editor")
	card_of("Build a house", "Log house")
	put_at(Vector2i(60, 60))
	var n := things()
	Input.parse_input_event(pad(JOY_BUTTON_A, true))
	await wait(4)
	await button(JOY_BUTTON_RIGHT_SHOULDER)
	ok(e.drawn.busy() and e.drawn.floors == 2 and things() == n, "A held, R1: two floors, nothing set yet")
	stick(0.0, 1.0)
	await create_timer(0.9, true).timeout
	stick(0.0, 0.0)
	await wait(4)
	var r: Rect2i = e.drawn.rect()
	Input.parse_input_event(pad(JOY_BUTTON_A, false))
	await wait(4)
	ok(things() == n + 1 and not e.drawn.busy() and r.size.x >= 4 and r.size.y >= 4, "drawn with the stick, A let go: %s" % [r])
	await button(JOY_BUTTON_B)
	ok(things() == n, "B takes it back")
	put_at(Vector2i(60, 60))
	await button(JOY_BUTTON_A)
	ok(e.drawn.busy() and things() == n, "A short: the first corner waits")
	put_at(Vector2i(66, 65))
	await button(JOY_BUTTON_A)
	ok(things() == n + 1 and not e.drawn.busy(), "A short again: the second")
	e.drawn.floors = 1
	put_at(Vector2i(80, 60))
	await button(JOY_BUTTON_A)
	await button(JOY_BUTTON_Y)
	put_at(Vector2i(86, 66))
	await button(JOY_BUTTON_A)
	ok(things() == n + 1 and not e.drawn.busy() or things() == n + 2, "another tool in between does not leave half a house (%s, busy %s)" % [e.TOOLS[e.tool], e.drawn.busy()])
	e.tool = e.PEN
	e.drawn.cancel()
	put_at(Vector2i(90, 90))
	await button(JOY_BUTTON_A)
	await button(JOY_BUTTON_BACK)
	await button(JOY_BUTTON_B)
	ok(not e.in_cards and e.drawn.busy(), "Show all and back: the corner is still there")
	card_of("Trees & plants", "Fir")
	ok(not e.drawn.busy() and e.ghost != null or e.sown(), "another card: no house hangs at the cursor")
	# the edge of the world, water
	card_of("Build a house", "Town house")
	put_at(Vector2i(4, 120))
	e.press("a")
	put_at(Vector2i(2, 124))
	e.press("a")
	ok(house_at(Vector2i(4, 122)).is_empty() or e.drawn.cells_of(house_at(Vector2i(4, 122))).position.x >= 2, "at the edge of the world")
	e.drawn.cancel()
	e.w.begin()
	e.w.lay(e.w.box(Vector2i(20, 90), Vector2i(40, 94)), 0)
	e.w.end()
	e.land.refresh()
	n = things()
	draw("Town house", Vector2i(24, 84), Vector2i(30, 92))
	var q := house_at(Vector2i(25, 85))
	ok(not q.is_empty() and not e.w.wet(Vector2i(27, 92)) and e.w.wet(Vector2i(27, 93)), "a house reaching into the water stands on land of its own")
	press_at("Door", Vector2i(27, 93))
	ok(Kit.doors(house_at(Vector2i(25, 85))[0]).is_empty(), "no door out into the water")
	# other things
	q = draw("Town house", Vector2i(100, 60), Vector2i(106, 66))
	press_at("Door", Vector2i(107, 63))
	draw("Log house", Vector2i(107, 60), Vector2i(112, 66))
	ok(house_at(Vector2i(109, 63)).is_empty(), "no house before the door of another")
	e.drawn.cancel()
	draw("Log house", Vector2i(108, 60), Vector2i(113, 66))
	ok(not house_at(Vector2i(110, 63)).is_empty(), "one cell away it can stand")
	e.drawn.cancel()
	card_of("Build a house", "Town house")
	put_at(Vector2i(103, 63))
	e.press("a")
	row_of("Width")
	e.windows.move(Vector2(1, 0))
	ok(e.drawn.cells_of(house_at(Vector2i(103, 63))).size.x == 7, "nor does it grow into its neighbour or shut its own door")
	shut()
	var trees := func() -> int: return e.w.within(e.w.box(Vector2i(100, 60), Vector2i(106, 66))).filter(func(v): return not Kit.is_house(v[0])).size()
	card_of("Trees & plants", "Fir")
	e.wide = 20.0
	put_at(Vector2i(103, 63))
	set_()
	ok(trees.call() == 0, "a wood that is sown over a house grows round it (%d inside)" % trees.call())
	e.wide = 1.0
	card_of("Objects", e.things["Objects"][0][0])
	put_at(Vector2i(102, 62))
	set_()
	ok(trees.call() == 0, "no thing inside a house")
	# rock with a cave mouth and a ladder: both go when a house levels their rock
	e.w.begin()
	e.w.lay(e.w.box(Vector2i(150, 60), Vector2i(170, 70)), 6)
	e.w.end()
	e.land.refresh()
	card_of("Entrances", "Cave mouth") if "Cave mouth" in e.things["Entrances"].map(func(v): return v[0]) else e.choose(group_of("Entrances"), e.things["Entrances"].map(func(v): return v[1]).find(e.MOUTH))
	put_at(Vector2i(160, 71))
	set_()
	ok(e.land.mouths.size() == 1, "a cave mouth in the rock")
	card_of("Ladders", e.things["Ladders"][0][0])
	put_at(Vector2i(165, 71))
	set_()
	shut()
	ok(e.w.being_at(Vector2i(165, 71)) != null, "a ladder before it")
	draw("Town house", Vector2i(157, 80), Vector2i(168, 84))
	card_of("Build a house", "Town house")
	put_at(Vector2i(160, 82))
	e.press("a")
	row_of("Move elsewhere")
	e.windows.press("a")
	e.back(false)
	draw("Town house", Vector2i(168, 76), Vector2i(157, 66))
	var low := not house_at(Vector2i(160, 74)).is_empty()
	e.back(false) if low else null
	var steps: int = e.w.log_.size()
	e.w.start = Vector2(3000, 3000)
	draw("Town house", Vector2i(157, 74), Vector2i(168, 66))      # its first corner lies on the meadow: the rock under it goes
	if house_at(Vector2i(160, 68)).is_empty(): ok(e.w.being_at(Vector2i(165, 71)) != null, "a ladder in the way: no house (%s)" % e.say)
	e.drawn.cancel()
	card_of("Ladders", e.things["Ladders"][0][0])
	put_at(Vector2i(165, 71))
	erase_()
	ok(e.w.near(Vector2(160 * 16, 70 * 16), 60.0).any(func(v): return v[0] == e.MOUTH) and house_at(Vector2i(160, 68)).is_empty(), "nor on a cave mouth")
	q = draw("Town house", Vector2i(149, 68), Vector2i(160, 65))
	ok(not q.is_empty() and e.land.lost_mouths().is_empty() and e.w.near(Vector2(160 * 16, 70 * 16), 60.0).all(func(v): return v[0] != e.MOUTH), "the rock behind it is gone: no cave mouth without it (%s, %s)" % [q, e.say])
	e.back(false)
	ok(e.w.near(Vector2(160 * 16, 70 * 16), 60.0).any(func(v): return v[0] == e.MOUTH), "one step back: it is there again")
	# meshes that nobody needs any more
	var held := func() -> int: return g.land_forms.keys().filter(func(f): return Kit.is_house(f)).size() + e.land.forms_.keys().filter(func(f): return Kit.is_house(f)).size()
	draw("Log house", Vector2i(180, 180), Vector2i(184, 184))
	card_of("Build a house", "Log house")
	put_at(Vector2i(182, 182))
	e.press("a")
	for i in 30:
		row_of(["Width", "Depth"][i % 2])
		e.windows.move(Vector2(1 if i < 15 else -1, 0))
	shut()
	var used := {}
	for b in e.w.things: for v in e.w.things[b]: if Kit.is_house(v[0]): used[v[0]] = true
	ok(held.call() <= used.size() * 2 + 24, "thirty changes do not keep thirty houses in memory (%d, %d in use)" % [held.call(), used.size()])
	ok(loose_doors().is_empty(), "no settings of doors that are gone %s" % [loose_doors()])
	# own rooms behind doors of every side, every kind, on high ground
	ok(await fresh_editor("Sides"), "a new world")
	var w = e.w
	w.begin()
	w.lay(w.box(Vector2i(40, 40), Vector2i(200, 90)), 5)
	w.end()
	e.land.refresh()
	w.rooms = [{"id": 1, "name": "Hall", "from": 691, "pieces": [], "beings": [], "next_chest": 1}, {"id": 2, "name": "Cellar", "from": 0, "kind": "dungeon", "pieces": [], "beings": [], "next_chest": 1}]
	w.next_room = 3
	var ways := []
	for i in 3:
		var x := 60 + i * 30
		var kind: String = ["Log house", "Hut of Destel", "Town house"][i]
		q = draw(kind, Vector2i(x, 60), Vector2i(x + 6, 65))
		ok(absf(e.land.stand(house_at(Vector2i(x + 2, 62))) - 80.0) < 0.5, "%s on high ground" % kind)
		for d in [Vector2i(x + 3, 66), Vector2i(x + 7, 62), Vector2i(x + 3, 59), Vector2i(x - 1, 62)]:
			press_at("Door", d)
			press_at("Door", d)
			if e.windows.what != "being":
				ok(false, "%s, the door at %s: %s" % [kind, d, e.say])
				continue
			row_of("Inside")
			for k in 1 + (ways.size() % 2): e.windows.move(Vector2(1, 0))
			shut()
			ways.append([d, {Vector2i(x + 3, 66): Vector2(0, 1), Vector2i(x + 7, 62): Vector2(1, 0), Vector2i(x + 3, 59): Vector2(0, -1), Vector2i(x - 1, 62): Vector2(-1, 0)}[d], kind, int(w.door_at(d).get("own", -1)) if w.door_at(d) != null else -9])
	ok(ways.size() == 12 and ways.all(func(v): return v[3] > 0), "twelve doors, each leads into an own room %s" % [ways.map(func(v): return v[3])])
	w.start = Vector2(56 * 16, 75 * 16)
	ok(w.write(), "saved")
	robot = load("res://robot.gd").new()
	root.set_meta("robot", robot)
	Play.own = World.read(w.file)
	Play.edit = false
	paused = false
	change_scene_to_file("res://worlds/world_play.tscn")
	if not await into("world_play"): return ok(false, "the world is played")
	for v in ways:
		var c := Vector2(v[0]) + Vector2(0.5, 0.5)
		g.pos = Vector3((c.x + v[1].x * 2.0) * 16.0, (c.y + v[1].y * 2.0) * 16.0, 80.0)
		await wait(20)
		await do("door:%.1f,%.1f" % [c.x, c.y], 15.0)
		if not await into("own_", 500):
			ok(false, "%s, door to %s: in (he %s, houses %s)" % [v[2], v[1], g.pos, g.data.get("houses")])
			continue
		await wait(20)
		var j := {"world_door": root.get_meta("journey", {}).get("world_door", {}), "from_own": -1}
		if int(g.room.id) != v[3]: ok(false, "%s, door to %s: room %d instead of %d" % [v[2], v[1], g.room.id, v[3]])
		var at: Array = way_out(0) if g.scene_file_path.contains("dungeon") else []
		if at.is_empty():
			var o: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://rooms/room691.json"))
			var o2: Dictionary = o.out if o.has("out") else o.ways[0]
			at = [o2.rect[0] + o2.rect[2] / 2.0 + o2.dir[0] * 8.0, o2.rect[1] + o2.rect[3] / 2.0 + o2.dir[1] * 8.0]
		var in_ := Vector2(g.pos.x, g.pos.y) + (Vector2(g.pos.x, g.pos.y) - Vector2(at[0], at[1])).normalized() * 24.0
		if g.scene_file_path.contains("dungeon"):      # its first door lies in the west
			in_ = Vector2(at[0] + 48.0, at[1])
			at = [at[0] - 16.0, at[1]]
		await do("go:%.2f,%.2f;door:%s" % [in_.x / 16.0, in_.y / 16.0, cells_(at)], 20.0)
		if not await into("world_play", 500):
			ok(false, "%s, door to %s: out again (he %s, door %s)" % [v[2], v[1], g.pos, at])
			Play.own = World.read(w.file)
			change_scene_to_file("res://worlds/world_play.tscn")
			await into("world_play")
			continue
		ok(Vector2(g.pos.x, g.pos.y).distance_to(c * 16.0) < 60.0 and absf(g.pos.z - 80.0) < 1.0 and (Vector2(g.pos.x, g.pos.y) - c * 16.0).dot(v[1]) > -9.0, "%s, door to %s: in and out (%s)" % [v[2], v[1], g.pos])
	root.remove_meta("robot")
	# a damaged or strange file
	ok(await fresh_editor("Strange"), "a new world")
	for f in ["house/town/6x5x2/E9.9w,,S1d,X2.0d,S2.0q,S2.0d,S2.0w.glb", "house/town/99x1x9/plain.glb", "house/castle/5x5x1/plain.glb", "house/town", "house/", "house/log/axbxc/S1.0d.glb", "house/log/5x5/plain.glb", "house_part/Nothing.glb"]:
		e.w._put(f, 128.0 * 16, 128.0 * 16, 0.0, 0.0, 1.0)
	for b in e.w.things: e.land.fill(b)
	ok(Kit.doors("house/town/6x5x2/E9.9w,,S1d,X2.0d,S2.0q,S2.0d,S2.0w.glb").size() == 1 and Kit.read("house/town/99x1x9/plain.glb").w == Kit.MOST and not e.land.walk_at(Vector2i(10, 10))[1], "strange names do no harm")
	card_of("Build a house", "Town house")
	put_at(Vector2i(128, 128))
	e.press("x")
	card_of("Build a house", "Door")
	e.press("a")
	shut()
	# many houses: how long the world takes to open
	ok(await fresh_editor("Town", Vector2i(512, 512)), "a new world")
	w = e.w
	var kinds: Array = Kit.KINDS.keys()
	for i in 60:
		var f := "house/%s/%dx%dx%d/E1.0w,N2.0r,S2.0d.glb" % [kinds[i % 3], 5 + i % 7, 5 + (i * 3) % 5, 1 + i % 2]
		w._put(f, (40 + (i % 10) * 24) * 16.0, (40 + (i / 10) * 24) * 16.0, 0.0, 0.0, 1.0)
	ok(w.write(), "60 houses")
	Play.own = World.read(w.file)
	var t0 := Time.get_ticks_msec()
	paused = false
	change_scene_to_file("res://worlds/world_play.tscn")
	ok(await open(), "open")
	var took := Time.get_ticks_msec() - t0
	ok(took < 4000, "a town of 60 different houses opens in %d ms" % took)
func pad(b: int, on: bool) -> InputEventJoypadButton:
	var ev := InputEventJoypadButton.new()
	ev.button_index = b as JoyButton
	ev.pressed = on
	return ev
func check_monkey() -> void:
	await monkey()
	while e.windows.what != "": e.windows.press("b")
	if not "room" in g or g.room.is_empty(): ok(await new_room(5, "dungeon"), "on in a dungeon")
	await monkey()
func monkey() -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = int(OS.get_environment("SEED")) if OS.get_environment("SEED") != "" else 7
	var n := int(OS.get_environment("MONKEY")) if OS.get_environment("MONKEY") != "" else 3000
	var tests := 0
	var last := []
	for i in n:
		if current_scene == null: await wait(3)
		if e == null or not is_instance_valid(e) or e.is_queued_for_deletion() or current_scene != g:
			tests += 1
			if current_scene != null and current_scene.scene_file_path.contains("slots"):
				Play.own = null
				change_scene_to_file("res://worlds/world_play.tscn")
			elif current_scene != null and "editor" in current_scene and current_scene.is_node_ready() and current_scene.editor == null:
				await wait(10)
				if current_scene != null and "editor" in current_scene and current_scene.editor == null: current_scene.open_editor()
			if not await open(): return ok(false, "the editor is gone after press %d: %s, paused %s, last %s" % [i, current_scene.scene_file_path if current_scene != null else "no scene", paused, last])
		if last.size() > 25: last.pop_front()
		var k: String = ["a", "a", "a", "a", "x", "b", "redo", "l", "r", "l2", "r2", "select", "start", "l3", "l3", "r3", "move", "move", "move", "move", "move", "tool", "group", "type", "go", "go", "go"][dice.randi() % 27]
		if k == "start" and dice.randf() < 0.7: continue
		last.append(k + ("@%s %s %d" % [e.windows.what, e.card(), e.windows.row] if k in ["a", "start"] else ""))
		match k:
			"move":
				var d: Vector2 = [Vector2(0, 1), Vector2(0, -1), Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1)][dice.randi() % 5]
				if e.windows.what != "": e.windows.move(d)
				elif e.in_cards: e._card_step(d)
			"tool": if e.windows.what == "":
				e.tool = dice.randi() % 5
				e._in_hand()
			"group": if e.windows.what == "": e.choose(group_of("Build a house") if group_of("Build a house") >= 0 and dice.randf() < 0.3 else dice.randi() % e.groups.size(), dice.randi() % 40)
			"type": if e.windows.typing: for ch in "Ab 1": e.windows.letter(key(ch))
			"go": if e.windows.what == "": e.go(e.at + Vector2(dice.randf_range(-90, 90), dice.randf_range(-90, 90)))
			"a", "x":
				e.press(k)
				if is_instance_valid(e) and not e.is_queued_for_deletion() and e.mode != "" and dice.randf() < 0.8: e._finish()
			_: e.press(k)
		if i % 4 == 0: await process_frame
	if group_of("Build a house") >= 0: ok(loose_doors().is_empty(), "no settings of doors that are gone %s" % [loose_doors()])
	ok(true, "%d presses at random, %d times out of the editor and back" % [n, tests])
