extends "res://areas/thieves_out.gd"
# An own world is played: everything Nigel can do outdoors, without the rooms and the story of the game.  The cells he walks on are those round him (WINDOW), they go along with him, so a own may be as large as it likes.
# The editor (world_editor.gd) stands in the same scene: "Test" lets him go, a click of the left stick brings it back.
const World := preload("res://worlds/world.gd")
const Land := preload("res://worlds/world_land.gd")
const ROOM := Land.ROOM
const WINDOW := 44                     # cells round him
static var own: World = null         # the one that is open
static var edit := true                # the editor opens first
var back_in := {}                      # out of a house of this world (journey "world_door"): where its door is, the switches, which world
var window := Vector2i(1 << 20, 0)     # the cell in its middle
var ground_soft := {}
var editor: Node = null

func _start_room() -> int:
	name = "World"
	if get_tree().root.has_meta("journey"): back_in = get_tree().root.get_meta("journey").get("world_door", {})
	if not back_in.is_empty() and (own == null or own.file != str(back_in.file)):      # the house lay in this world (the script may have been forgotten while he was inside)
		own = World.read(str(back_in.file))
	for k in back_in.get("lit", {}): sw_lit[int(k)] = true
	var rb: Dictionary = get_tree().root.get_meta("journey").get("room_back", {}) if get_tree().root.has_meta("journey") else {}
	if not rb.is_empty() and own != null and own.file == str(rb.file):      # out of an own room that was changed: it is kept in the world, the world is saved
		var r: Dictionary = rb.data
		World.fix_room(r)
		var old = own.room_of(int(rb.id))
		if old != null: own.rooms[own.rooms.find(old)] = r
		own.switches = Array(rb.get("switches", own.switches)).map(func(v): return str(v))
		own.saved = false
		if not own.write(): print("world: the room could not be saved")
	if own == null:
		var f := OS.get_environment("LANDSTALKER_GODOT_WORLD")      # test aid: this world file, or small / medium / large / island = a new one
		if f.ends_with(".lkworld"): own = World.read(f)
		elif f != "": own = World.fresh("Test", World.SIZES.values()[maxi(0, ["small", "medium", "large", "island"].find(f))], false)
		if own == null:
			var l := World.list()
			if not l.is_empty(): own = World.read(l[0])
		if own == null: own = World.fresh("My World", World.SIZES.Medium, true)
	return ROOM
func _path(n: int) -> String: return "" if n == ROOM else super(n)
func _read_room() -> void:
	data = {"room": ROOM, "ground_of": 0, "items": [], "exits": [], "houses": [], "people": [], "foes": [], "trees": [], "way": [], "soft": [], "skip": [], "talk": {}, "ground": [], "inner": [0, own.size.x - 1, 0, own.size.y - 1], "town": false, "moat": false,
		"swamp": false, "world": [0, 0], "music": 3, "bridge": [], "extra_cells": [], "fixed": []}
	Landscape.last = null              # the island of the game goes, or the world that was open before
	books[ROOM] = {"data": data, "cells": {}, "raw": {}, "soft": ground_soft, "state": true, "beyond": {}}
func _state_of(_n: int) -> bool: return true
func _built_file(n: int) -> bool: return n == ROOM
func _book(n: int) -> Dictionary: return books[ROOM] if n == ROOM else super(n)
func _items_of(_k: int) -> Array: return []
func _land(): return Land.of_world(own)
func _build_landscape() -> void:
	super()
	scape.fill_all()
func _build_training() -> Array:
	books[ROOM].cells = {}
	var at := _first_at()
	_go_along(World.cell_of(at.x, at.y), true)
	var items := super()
	_go_along(World.cell_of(at.x, at.y), true)      # now the things are there too
	crowd(at, true)
	return items
func _first_at() -> Vector2: return Vector2(back_in.at[0], back_in.at[1]) if not back_in.is_empty() else own.start
func _arrive_here() -> void:
	if not back_in.is_empty() and back_in.get("edit", false):      # out of the editor of a room: at the cursor, the editor opens
		pos = Vector3(back_in.at[0], back_in.at[1], 0)
		prev_pos = pos
		return
	if not back_in.is_empty():             # out of a house: he comes out of its door, as on the island (route.gd)
		_arrive(_first_at(), Vector2(back_in.dir[0], back_in.dir[1]), 22)
		return
	pos = Vector3(own.start.x, own.start.y, 0)
	prev_pos = pos
func _over_the_border() -> int: return 0
func _music_piece() -> String: return own.music
func _exits() -> void:                 # no ways to other rooms (data.exits is empty), but the doors of the houses (data.houses, _doors_near)
	super()
	# route.gd leads him in only while he moves towards the door.  Here the cell behind a door is a wall of the house: who stands in the doorway when a switch opens it, or stops there, presses the stick against the door and stays
	# still; he goes in when he looks at the door and pushes (2027-01-02, found in a scripted run)
	if leaving != "" or walk_left > 0 or not armed or _stick().length() < 0.3: return
	for h in data.houses:
		var d := Vector2(h.dir[0], h.dir[1])
		var c := Vector2(h.cell[0] * 16.0 + 8.0 - pos.x, h.cell[1] * 16.0 + 8.0 - pos.y)
		if absf(c.dot(d)) > 10.0 or absf(c.dot(Vector2(absf(d.y), absf(d.x)))) > 10.0 or absf(pos.z - h.z) > 8.0 or Vector2(sin(facing), cos(facing)).dot(-d) < 0.7: continue
		to_room = int(h.room)
		_leave("res://room.tscn", -d)
		return

func _one(c: Vector2i) -> void:
	if scape == null:
		cells[c] = [own.level(c), false]
		return
	var q: Array = scape.walk_at(c)
	cells[c] = [q[0], q[1]]
	if q[2]: ground_soft[c] = true
	else: ground_soft.erase(c)
func _go_along(c: Vector2i, anew := false) -> void:
	if c == window and not anew: return
	var new := Rect2i(c - Vector2i(WINDOW, WINDOW), Vector2i(WINDOW, WINDOW) * 2 + Vector2i.ONE)
	var old := Rect2i(window - Vector2i(WINDOW, WINDOW), new.size)
	window = c
	if anew or not new.intersects(old):
		cells.clear()
		ground_soft.clear()
		old = Rect2i()
	else:
		for y in range(old.position.y, old.end.y):
			if y >= new.position.y and y < new.end.y and new.position.x == old.position.x: continue
			for x in range(old.position.x, old.end.x):
				if new.has_point(Vector2i(x, y)): continue
				cells.erase(Vector2i(x, y))
				ground_soft.erase(Vector2i(x, y))
	for y in range(new.position.y, new.end.y):
		if y >= old.position.y and y < old.end.y and new.position.x == old.position.x: continue
		for x in range(new.position.x, new.end.x): if not old.has_point(Vector2i(x, y)): _one(Vector2i(x, y))
func _physics_process(dt: float) -> void:
	_go_along(World.cell_of(pos.x, pos.y))
	crowd(Vector2(pos.x, pos.y))
	super(dt)
	if editor == null and talk_mode == "": _update_plates()

# ---- the editor -----------------------------------------------------------------------------------------------------------------------------------------------------------
func _ready() -> void:
	super()
	if edit and (back_in.is_empty() or back_in.get("edit", false)): open_editor.call_deferred()      # out of the editor of a room: back into the editor of the world
func open_editor() -> void:
	if editor != null and is_instance_valid(editor): return
	editor = load("res://worlds/world_editor.gd").new()
	editor.g = self
	add_child(editor)
	for c in chests:                       # in the editor every chest is seen, whatever its switch
		c.at.on = true
		c.box.visible = true
func _open_build() -> void: open_editor()
func set_down(at: Vector2) -> void:    # Nigel stands here now
	_go_along(World.cell_of(at.x, at.y), true)
	pos = Vector3(at.x, at.y, 0)
	var h = _ground_at(at.x, at.y, 999.0, true)
	pos.z = h if h != null else maxf(0.0, scape.under(at.x, at.y))
	prev_pos = pos
	vel = Vector2.ZERO
	grounded = true
	good_at = pos
	cam_z = pos.z
	health = roundi(_max_hearts() * 256)
	_restart_things()
	crowd(at, true)
	_place_hero()
	target = _hero_point()
	_update_camera()

# ---- figures and enemies (world.gd beings, their looks and values in things.json Figures / Enemies; names as in the classic room editor) -------------------------------------------------------------------------
# Only those whose place lies near him are there (near the cursor while the editor is open), so a world may have as many as it likes: set up at NEAR_IN, taken away beyond NEAR_OUT.
# Set up by the same code as on the island (route.gd _one_person, _spawn_foe): the people talk and walk, the enemies fight as there.  Beaten ones stand again once he has been far away, as in the original.
const Menu_ := preload("res://menu.gd")
const NEAR_IN := 40.0 * 16.0
const NEAR_OUT := 48.0 * 16.0
var live := {}                         # str(being) -> [being, its figure (people / foes entry)]
var crowd_at := Vector2(INF, INF)
var talk_n := 1000                     # talk numbers of the people of the world
var own_lines := {}                    # "W<talk>_<line>" -> what he or she says
static var kinds_ := {}                # model -> its line of things.json
func crowd(at: Vector2, anew := false) -> void:
	if not anew and at.distance_to(crowd_at) < 24.0: return
	crowd_at = at
	var keep := {}
	for q in own.beings_near(at, NEAR_OUT): keep[str(q)] = q
	for k in live.keys():
		if keep.has(k): continue
		_gone(live[k][1])
		live.erase(k)
	for q in own.beings_near(at, NEAR_IN):
		var k := str(q)
		if live.has(k): continue
		var d := _rise(q)
		if not d.is_empty(): live[k] = [q, d]
	_doors_near(at)
# ---- houses (2027-01-02): a house of worlds/houses.json has a door; route.gd leads him in (data "houses", room.tscn) and room.gd back out into this world (journey "world_door") ---------------------------
func _doors_near(at: Vector2) -> void:
	var l := []
	for q in own.near(at, NEAR_IN):
		var dd: Dictionary = Land.door_of(q[0], Vector2(q[1], q[2]), q[4], q[5])
		if dd.is_empty(): continue
		var set = own.door_at(dd.cell)      # the window of the door: another room, opens only with a switch
		if set != null:
			if int(set.get("switch", -1)) >= 0 and switch_on(int(set.switch)) != (str(set.get("show_when", "on")) != "off"): continue      # shut now: he stands in the doorway, nothing happens
			dd.room = int(set.get("room", dd.room))
			if set.has("own") and own.room_of(int(set.own)) != null: dd.own = int(set.own)
		l.append({"own": dd.get("own", -1), "room": int(own.room_of(dd.own).from) if dd.has("own") else dd.room, "cell": [dd.cell.x, dd.cell.y], "dir": [dd.out.x, dd.out.y], "z": scape.stand(q) + dd.up if scape != null else dd.up})
	data.houses = l
var own_going := -1                    # the own room behind the door he goes through
func _leave(scene: String, dir: Vector2) -> void:
	own_going = -1
	if scene == "res://room.tscn" and to_room != 0:
		for h in data.houses:
			if int(h.get("own", -1)) >= 0 and int(h.room) == to_room and Vector2(h.cell[0] * 16.0 + 8.0 - pos.x, h.cell[1] * 16.0 + 8.0 - pos.y).length() < 40.0:
				own_going = int(h.own)
				scene = "res://worlds/own_room.tscn"
				break
	super(scene, dir)
func edit_room(id: int, at: Vector2) -> void:      # the editor of worlds, menu, Rooms: into the editor of this room; back out at the cursor, into the editor of the world
	var r = own.room_of(id)
	if r == null: return
	if not own.write(): return editor.tell("Could not be saved, is the disk full?")
	var j := _pack()
	j.room = int(r.from)
	j.from = "out%d" % number
	j.own_room = {"file": own.file, "id": id, "data": r.duplicate(true), "switches": own.switches.duplicate(), "edit": true}
	j.world_door = {"file": own.file, "at": [at.x, at.y], "dir": [0, 1], "lit": {}, "edit": true}
	get_tree().paused = false
	get_tree().root.set_meta("journey", j)
	get_tree().change_scene_to_file("res://worlds/own_room.tscn")
func _pack() -> Dictionary:
	var j := super()
	j.erase("world_door")
	j.erase("own_room")
	j.erase("room_back")
	if own_going >= 0 and own.room_of(own_going) != null: j.own_room = {"file": own.file, "id": own_going, "data": own.room_of(own_going).duplicate(true), "switches": own.switches.duplicate()}
	if to_room != 0:                       # into a house: where to come out again
		for h in data.houses:
			if int(h.room) != to_room or Vector2(h.cell[0] * 16.0 + 8.0 - pos.x, h.cell[1] * 16.0 + 8.0 - pos.y).length() > 40.0: continue
			var on := {}
			for k in sw_lit: if sw_lit[k]: on[str(k)] = true
			j.world_door = {"file": own.file, "at": [h.cell[0] * 16.0 + 8.0, h.cell[1] * 16.0 + 8.0], "dir": h.dir, "lit": on}
			break
	return j
static func kind_of(q: Dictionary) -> Array:
	if kinds_.is_empty():
		var l: Dictionary = Land.list()
		for e in l.Figures: kinds_["person " + e[1]] = e
		for e in l.Enemies: kinds_["foe %s %d" % [e[1], e[2]]] = e
		for e in l.Chests: kinds_["chest " + e[1]] = e
		for e in l.Triggers: kinds_["plate " + e[1]] = e
	if q.is in ["chest", "plate"]: return kinds_.get("%s %s" % [q.is, q.file], [])
	return kinds_.get("foe %s %d" % [q.file, int(q.get("type", 0))] if q.is == "foe" else "person " + q.file, [])
func _rise(q: Dictionary) -> Dictionary:
	var e := kind_of(q)
	if e.is_empty(): return {}
	var x := float(q.x)
	var y := float(q.y)
	var h := _stand_at(x, y)
	var face := deg_to_rad(float(q.get("turn", 0.0)))
	var d := {}
	if q.is in ["chest", "plate"]: return _thing_of(q, Vector3(x, y, h), face)
	if q.is == "foe":
		var f: String = e[1]
		var before := foes.size()
		_spawn_foe(assets_base, ["slime" if f.begins_with("slime/") else "orc" if f.begins_with("orc/") else f, e[2], x, y, h, face] + e[3], 1000 + live.size())
		if foes.size() == before: return {}
		d = foes[-1]
	else:
		var says: Array = q.get("says", []).filter(func(v): return str(v).strip_edges() != "")
		var talk := -1
		if not says.is_empty():
			talk_n += 1
			talk = talk_n
			var ids := []
			for i in says.size():
				ids.append("W%d_%d" % [talk, i])
				own_lines[ids[-1]] = str(says[i]).strip_edges()
			talk_table[talk] = {"lines": ids}
		var mode := str(q.get("mode", e[4]))
		d = _one_person(assets_base, [e[1], x, y, h, face, mode, float(e[2]), float(e[3]) if mode != "stand" else 0.0, posmod(roundi(2.0 - face * 2.0 / PI), 4), talk])
		if d.is_empty(): return {}
		d.range = int(q.get("range", 2))
		people.append(d)
		npcs.append(d)
	d.node.position = _at(x, y, h)         # at once: while the editor is open nothing moves
	d.node.rotation.y = face
	var ap: AnimationPlayer = d.get("ap")
	if ap != null and d.kind != "person":
		for c in ["Stand", "Idle", "Walk"]:
			if ap.has_animation(c):
				ap.play(c)
				ap.seek(0.0, true)
				break
	return d
func _stand_at(x: float, y: float) -> float:      # what somebody at this place stands on
	var w: Array = scape.walk_at(World.cell_of(x, y))
	return w[0] if not w[1] and not w[2] else maxf(World.SEA, scape.under(x, y))
func settle_crowd() -> void:           # the editor changed the land: who stands there goes up or down with it (2027-01-02: a figure stuck in the hill that was raised under it until the next test)
	for v in live.values():
		var d: Dictionary = v[1]
		var h := _stand_at(float(v[0].x), float(v[0].y))
		if absf(h - d.pos.z) < 0.05: continue
		for k in ["pos", "prev", "home"]: if d.get(k) is Vector3: d[k].z = h
		if d.has("floor"): d.floor = h
		d.node.position = _at(d.pos.x, d.pos.y, h)
func _gone(d: Dictionary) -> void:
	things.erase(d)
	plates.erase(d)
	for i in range(chests.size() - 1, -1, -1):
		if is_same(chests[i].at, d):
			if is_same(taking, chests[i]): taking = {}
			if is_same(opened_now, chests[i]): opened_now = {}
			chests.remove_at(i)
	people.erase(d)
	npcs.erase(d)
	foes.erase(d)
	if lock == d: lock = {}
	if talk_npc == d:
		talk_npc = {}
		talk_mode = ""
		talk_box.visible = false
	for k in ["node", "cloud", "pop", "spores", "heap", "wisp", "earth", "buds"]:
		if d.get(k) is Node and is_instance_valid(d[k]): d[k].queue_free()
# ---- chests and floor switches (2027-01-02; world.gd beings "chest" / "plate", the window in world_windows.gd) -------------------------------------------------------------------------------------------------
# A chest opens as on the island (hands.gd: X opens, the thing is his); its 'opened' mark is journey.chests "world/<file>/<id>".  A floor switch is the thing of the shrines (outside.gd "switch", type 84): anyone standing on it
# presses it (acts.gd _on_top).  The switches of the world are on or off in `sw_lit`; a chest with a switch is there only while it is on (or off).  A test from the editor begins with every switch off and every chest full.
var plates: Array = []
var sw_lit := {}                          # switch -> true: turned on by a floor switch that stays on or toggles
var sw_held := {}                         # switch -> true: held down just now by a floor switch 'only while pressed'
var own_nr := 5000                     # slots of the things of the world
var lit_was := {}
func switch_on(n: int) -> bool: return sw_lit.get(n, false) or sw_held.get(n, false)
func _there(q: Dictionary) -> bool:    # a chest: is it there now?
	var n := int(q.get("switch", -1))
	return n < 0 or editor != null or switch_on(n) == (str(q.get("show_when", "on")) != "off")
func _thing_of(q: Dictionary, p: Vector3, face: float) -> Dictionary:
	own_nr += 1
	var chest: bool = q.is == "chest"
	var d := {"kind": "thing", "i": own_nr, "type": 18 if chest else 84, "pos": p, "prev": p, "home": p, "half": 8.0, "tall": 16.0 if chest else 2.0, "height": 16.0 if chest else 2.0, "dir": 0, "face": face, "speed": 1.0, "prog": [["Pause", 0]], "pc": 0,
		"left": -1.0, "on": true, "show": 1.0, "gone": false, "foe": false, "stats": [0, 1, 0], "grav": false, "fall": 0, "act": "", "lift": false, "door": false, "lock": "", "pressed": false, "flash": 0, "talk": -1, "talking": false, "mode": "thing", "q": q}
	if chest:
		var item := str(q.get("item", ""))
		var inside := ""
		if Menu_.THINGS.has(item): inside = str(Menu_.THINGS[item][1])
		elif Menu_.RING_FILES.has(item): inside = Menu_.RING_FILES[item]
		elif ITEMS.has(item): inside = ITEMS[item].file
		var parts := []
		for f in [q.file, str(q.file).get_base_dir().path_join("Chest_Lid.glb"), inside]:
			var n := _model(assets_base, {"file": f}) if f != "" else null
			parts.append(n if n else Node3D.new())
		var c := Chest.new()
		world.add_child(c)
		var key := "world/%s/%d" % [own.file.get_file().get_basename(), int(q.get("id", 0))]
		var was: String = journey.get("chests", {}).get(key, "")
		c.setup(parts[0], parts[1], parts[2], item if inside != "" or item == "gold" else "", was == "empty", was == "open")
		d.node = c
		chests.append({"at": d, "box": c, "key": key, "gold": int(q.get("gold", 0)) if item == "gold" else 0, "q": q})
		var called := str(Menu_.THINGS[item][0]) if Menu_.THINGS.has(item) else str(Menu_.RING_NAMES.get(item, ""))
		if ITEMS.has(item) and item != "gold": texts["found_" + item] = {"t": ITEMS[item].text}
		elif called != "": texts["found_" + item] = {"t": "Found %s." % called}
		texts["found_"] = {"t": "The chest is empty."}
		d.on = _there(q)
		c.visible = d.on
	else:
		var holder := Node3D.new()
		world.add_child(holder)
		d.node = holder
		for f in [q.file, str(q.file).replace(".glb", "_On.glb")]:
			var n := _model(assets_base, {"file": f})
			if n == null: continue
			holder.add_child(n)
			if holder.get_child_count() > 1: n.visible = false
		d.how = str(q.get("kind", "stays"))
		d.sw = int(q.get("switch", -1))
		d.was = false
		if d.how != "while" and sw_lit.get(d.sw, false): _press(d, true)      # it stayed down while he was far away
		plates.append(d)
	things.append(d)
	d.node.position = _at(p.x, p.y, p.z)
	d.node.rotation.y = face
	return d
func _update_plates() -> void:
	var now := {}
	for d in plates:
		var on := _on_top(d)
		match d.how:
			"stays":
				if on and not d.pressed:
					_press(d, true)
					if d.sw >= 0: sw_lit[d.sw] = true
			"while":
				_press(d, on)
				if on and d.sw >= 0: now[d.sw] = true
			"toggle":
				if on and not d.was and d.sw >= 0:
					sw_lit[d.sw] = not sw_lit.get(d.sw, false)
					if not sw_lit[d.sw]: _play("switch")
				_press(d, sw_lit.get(d.sw, false))
		d.was = on
	if sw_held != now or sw_lit != lit_was: _doors_near(crowd_at)      # a door may open or shut with it
	lit_was = sw_lit.duplicate()
	sw_held = now
	for c in chests:
		var want := _there(c.q)
		if c.at.on == want or c.box.state in ["opening", "rising", "shown", "going"]: continue      # what he is taking just now stays
		c.at.on = want
		c.box.visible = want
		if want: _play("secret")
func _restart_things() -> void:        # a test from the editor: switches off, chests full, everybody anew
	sw_lit.clear()
	sw_held.clear()
	var known: Dictionary = journey.get("chests", {})
	for k in known.keys(): if str(k).begins_with("world/"): known.erase(k)
	journey.chests = known
	for k in live.keys(): _gone(live[k][1])
	live.clear()

func _message(id: String) -> String: return own_lines[id] if own_lines.has(id) else super(id)

func _lies() -> void:                  # falls while testing: no game over, back to the editor, hearts full
	if down_t >= 0 and edit and her_t0 < 0 and int(journey.get("bag", {}).get("ekeeke", 0)) <= 0 and down_t >= DARK_AT:
		down_t = -1
		lying = ""
		held = false
		dark = 0.0
		open_editor()
		return
	super()
