extends SceneTree
# check_editor.gd: the editors of own worlds and own rooms (godot/worlds/) used as a player does, through their buttons (press), without a picture; every line "ok" or "FAIL".  Run it after every change in godot/worlds/.
# LANDSTALKER_REMAKE_DATA=DIR LANDSTALKER_GODOT_SAVES=DIR godot --headless --audio-driver Dummy --path remake/godot -s ../tools/check_editor.gd      (both folders empty, never the user's own; cut off as every test)
# CHECK=world,room,templates,monkey (default: all), MONKEY=n presses at random (default 3000), SEED=n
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
	for k in ["world", "room", "templates", "monkey"]:
		if not todo.is_empty() and not k in todo: continue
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
		for q in t[k]: if not FileAccess.file_exists(base.path_join(q[1])) and not FileAccess.file_exists(base.path_join("game/near").path_join(q[1])): gone.append(q[1])
	ok(gone.is_empty(), "every card has its model %s" % [gone])
	# every thing once, with its step back
	var c := Vector2i(30, 30)
	var n0 := things()
	var tried := 0
	for i in range(3, e.groups.size()):
		if e.ONE_A_CELL.has(e.groups[i][1]): continue
		for k in t[e.groups[i][1]].size():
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
	e.windows.row = 1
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
func new_room(from: int) -> bool:      # menu, Rooms, New room
	e.press("l3")
	row_of("Rooms")
	e.press("a")
	row_of("New room")
	e.press("a")
	var l: Array = e.windows._templates()
	for i in l.size(): if l[i][0] == from: e.windows.row = i
	e.press("a")
	return await open() and "room" in g and not g.room.is_empty() and int(g.room.from) == from
func to_world() -> bool:
	e.press("l3")
	row_of("Back to the world")
	e.press("a")
	return await open() and "own" in g and g.own is World
func check_room() -> void:
	ok(await new_room(593), "a new room from House A")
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
	ok(await to_world(), "back to the world")
	ok(e.w.room_of(id) != null and e.w.room_of(id).beings.size() == 1, "the room is kept there")
func check_templates() -> void:        # every room of the game as walls: loads, every piece can be taken up, back
	var l: Array = e.windows._templates().duplicate()
	var far := []
	var no_card := []
	var bare := []
	var no_model := []
	for q in l:
		if not await new_room(q[0]):
			ok(false, "room %d %s opens" % q)
			if not await open(): return
			continue
		for p in g.room.pieces.duplicate():
			e.go(Vector2(p.x, p.y))
			if e._piece_here() == null: far.append("%d %s" % [q[0], p.file])
			var has := false
			for i in 3: has = has or e.things[e.groups[i][1]].any(func(v): return v[1] == p.file)
			if not has and not p.file in no_card: no_card.append(p.file)
		for i in g.room.pieces.size(): if g.piece_nodes[i] == null: no_model.append(g.room.pieces[i].file)
		var some: bool = false
		for c in g.cells: some = some or e.w.has(c) and not g.cells[c][1]
		if not some: ok(false, "room %d has floor to stand on" % q[0])
		var on_top: Array = g.room.pieces.filter(func(p): return not p.has("wall") and float(p.get("z", 0.0)) - g._floor(p.x, p.y) > -900.0 and g.room.pieces.any(func(o): return o != p and not o.has("wall") and float(o.get("z", 0.0)) < float(p.get("z", 0.0)) - 5.0 and g._box(o.file).end.y > 6.0 and Vector2i(int(p.x) / 16, int(p.y) / 16) in g._foot_cells(o)))
		for p in on_top: g.room.pieces.erase(p)      # what stands on a table goes, the table stays in the way
		g.rebuild()
		for p in on_top:
			var c := Vector2i(int(p.x) / 16, int(p.y) / 16)
			if g.base_cells.has(c) and g.base_cells[c][1] and not g.cells[c][1]: bare.append("%d %s" % [q[0], p.file])
		if not await to_world(): return ok(false, "back from %d" % q[0])
	ok(far.is_empty(), "every piece can be reached with the cursor: %s" % [far.slice(0, 12)])
	ok(bare.is_empty(), "what stood on furniture is taken away, the furniture stays in the way: %s" % [bare.slice(0, 12)])
	ok(no_card.is_empty(), "every piece has a card: %s" % [no_card.slice(0, 12)])
	ok(no_model.is_empty(), "every piece has a model: %s" % [no_model.slice(0, 12)])
	print("--- %d rooms as walls" % l.size())

# ---- presses at random: no fault of the script may come (look into the log), undo leads back to the beginning ----------------------------------------------------------------------
func check_monkey() -> void:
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
			"group": if e.windows.what == "": e.choose(dice.randi() % e.groups.size(), dice.randi() % 40)
			"type": if e.windows.typing: for ch in "Ab 1": e.windows.letter(key(ch))
			"go": if e.windows.what == "": e.go(e.at + Vector2(dice.randf_range(-90, 90), dice.randf_range(-90, 90)))
			"a", "x":
				e.press(k)
				if is_instance_valid(e) and not e.is_queued_for_deletion() and e.mode != "" and dice.randf() < 0.8: e._finish()
			_: e.press(k)
		if i % 4 == 0: await process_frame
	ok(true, "%d presses at random, %d times out of the editor and back" % [n, tests])
