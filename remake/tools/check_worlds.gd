extends SceneTree
# check_worlds.gd: own worlds (godot/worlds/world.gd) without a picture: brushes, filling, things, people and enemies, a hundred random steps back and again, file written and read.  Writes only into LANDSTALKER_REMAKE_DATA (set it!).
# LANDSTALKER_REMAKE_DATA=DIR godot --headless --path remake/godot -s ../tools/check_worlds.gd
const World := preload("res://worlds/world.gd")
var bad := 0
func ok(b: bool, s: String) -> void:
	if not b: bad += 1
	print("ok    " if b else "FAIL  ", s)
func state(w) -> Array: return [w.high.duplicate(), w.kind.duplicate(), w.flags.duplicate(), things(w), folk(w)]
func folk(w) -> Array:
	var l := []
	for b in w.beings: for q in w.beings[b]: l.append(JSON.stringify(q, "", true))
	l.sort()
	return l
func things(w) -> Array:
	var l := []
	for b in w.things: l.append_array(w.things[b])
	l.sort()
	return l
func _init() -> void:
	if OS.get_environment("LANDSTALKER_REMAKE_DATA") == "":
		print("set LANDSTALKER_REMAKE_DATA to an empty folder")
		quit(1)
		return
	var w = World.fresh("Check", Vector2i(256, 256), true)
	ok(w.same(Vector2i(128, 128), false).size() > 300 and w.same(Vector2i(128, 128), false).size() < 500, "the first island is filled as one")
	ok(w.box(Vector2i(10, 10), Vector2i(5, 12)).size() == 18, "rectangle from any corner")
	ok(w.brush(Vector2(100, 100), 1.0).size() == 1 and w.brush(Vector2(1000, 1000), 3.0).size() in [5, 9], "small brushes: %d" % w.brush(Vector2(1000, 1000), 3.0).size())
	var dice := RandomNumberGenerator.new()
	dice.seed = 5
	var states := [state(w)]
	for i in 100:
		w.begin()
		var at := Vector2(dice.randf_range(200, 3800), dice.randf_range(200, 3800))
		var area: Dictionary = w.brush(at, dice.randi_range(1, 50))
		match i % 11:
			0: w.lay(area, dice.randi_range(0, 9))
			1: w.raise(area, 1)
			2: w.raise(area, -1)
			3: w.heave(area, 12.0)
			4: w.smooth(area)
			5: w.flatten(area, 48.0)
			6: w.paint(area, dice.randi_range(0, 4), 2)
			7: w.way(area, World.SHUT)
			8: for k in 20: w.put("massan_square/Pine.glb", at.x + k * 9.0, at.y, 0.0, k, 1.0)
			9:
				for k in 3: w.be({"is": "person", "file": "townsfolk/Boy.glb", "x": floorf(at.x / 16.0 + k) * 16.0 + 8.0, "y": floorf(at.y / 16.0) * 16.0 + 8.0, "turn": 90.0, "mode": "stroll", "says": ["Hello %d" % i]})
				w.be({"is": "foe", "file": "slime/Slime.glb", "type": 61, "x": floorf(at.x / 16.0) * 16.0 + 8.0, "y": floorf(at.y / 16.0 + 2) * 16.0 + 8.0, "turn": 0.0})
				var sw: int = w.new_switch() if i % 3 == 0 or w.switches.is_empty() else w.switches.size() - 1      # chests and floor switches (2027-01-02)
				w.be({"is": "chest", "file": "massan_household/Chest.glb", "x": floorf(at.x / 16.0 + 1) * 16.0 + 8.0, "y": floorf(at.y / 16.0 + 2) * 16.0 + 8.0, "turn": 90.0, "name": "", "id": w.next_id, "item": "gold", "gold": 150, "switch": sw, "show_when": "off" if i % 2 else "on"})
				w.next_id += 1
				w.be({"is": "plate", "file": "shrine_movers/Switch_Round.glb", "x": floorf(at.x / 16.0 + 2) * 16.0 + 8.0, "y": floorf(at.y / 16.0 + 2) * 16.0 + 8.0, "turn": 0.0, "name": "", "switch": sw, "kind": "toggle"})
			10:
				for q in w.beings_near(at, 2000.0).slice(0, 2):
					if q.is == "person":
						var c: Dictionary = w.change(q)
						c.says.append("more %d" % i)
					elif q.is == "chest":
						var c: Dictionary = w.change(q)
						c.item = "ekeeke"
						c.gold = 0
					else: w.unbe(q)
		if i % 20 == 19: for q in w.near(at, 400.0): w.take(q)
		if w.end(): states.append(state(w))
	ok(w.log_.size() == states.size() - 1, "%d steps" % w.log_.size())
	var good := true
	for i in range(states.size() - 2, -1, -1): good = w.undo() and state(w) == states[i] and good
	ok(good and not w.undo(), "all taken back, one by one")
	for i in range(1, states.size()): good = w.redo() and state(w) == states[i] and good
	ok(good and not w.redo(), "all done again")
	w.rooms.append({"id": w.next_room, "name": "Check room", "from": 593, "pieces": [{"file": "massan_furniture/Jar.glb", "x": 88.0, "y": 41.0, "z": 0.0, "yaw": 20.0, "orig": 1}], "beings": [{"is": "chest", "file": "massan_household/Chest.glb", "x": 120.0, "y": 56.0, "turn": 0.0, "name": "", "id": 1, "item": "gold", "gold": 150, "switch": -1}], "next_chest": 2})      # an own room (2027-01-02)
	w.next_room += 1
	ok(w.write() and w.saved, "written: " + w.file)
	var r = World.read(w.file)
	ok(r != null and state(r) == state(w) and r.name == "Check" and r.start == w.start and r.switches == w.switches and r.next_id == w.next_id and JSON.stringify(r.rooms) == JSON.stringify(w.rooms) and r.next_room == w.next_room, "read again, the same (%d people, %d enemies, %d chests, %d floor switches, %d switches, %d rooms)" % [w.count_beings().x, w.count_beings().y, w.count_of("chest"), w.count_of("plate"), w.switches.size(), w.rooms.size()])
	var one = w.beings_near(Vector2(2000, 2000), 9999.0)[0]
	ok(w.being_at(World.cell_of(one.x, one.y)) == one and w.being_at(Vector2i(0, 0)) == null, "who stands in a cell")
	for i in 14:
		w.saved = false
		w.write()
	ok(World.list().size() == 1, "one world in the list")
	var f := FileAccess.open(World.folder().path_join("Broken.lkworld"), FileAccess.WRITE)
	f.store_string("no world")
	f.close()
	ok(World.read(World.folder().path_join("Broken.lkworld")) == null, "a broken file is no world")
	var t0 := Time.get_ticks_msec()
	var big = World.fresh("Big", World.SIZES["Whole island"], false)
	big.begin()
	big.heave(big.brush(Vector2(big.size) * 8.0, 80.0), 9.0)
	big.end()
	var t1 := Time.get_ticks_msec()
	big.write()
	print("whole island: made and one hill %d ms, written %d ms, %d kB" % [t1 - t0, Time.get_ticks_msec() - t1, FileAccess.get_file_as_bytes(big.file).size() / 1024])
	print("check_worlds: %d faults" % bad)
	quit(1 if bad else 0)
