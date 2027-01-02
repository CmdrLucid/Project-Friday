extends "res://areas/thieves_out.gd"
# An own world is played: everything Nigel can do outdoors, without the rooms and the story of the game.  The cells he walks on are those round him (WINDOW), they go along with him, so a own may be as large as it likes.
# The editor (world_editor.gd) stands in the same scene: "Test" lets him go, a click of the left stick brings it back.
const World := preload("res://worlds/world.gd")
const Land := preload("res://worlds/world_land.gd")
const Kit := preload("res://worlds/house_kit.gd")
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
	var top := get_tree().root
	if not top.has_meta("journey"): top.set_meta("journey", {})      # never the game of a slot (2027-01-02: a test began with the things of slot 1)
	if get_tree().root.has_meta("journey"): back_in = get_tree().root.get_meta("journey").get("world_door", {})
	if not back_in.is_empty() and (own == null or own.file != str(back_in.file)):      # the house lay in this world (the script may have been forgotten while he was inside)
		own = World.read(str(back_in.file))
	for k in back_in.get("lit", {}): cast_.sw_lit[int(k)] = true
	if own == null:
		var f := OS.get_environment("LANDSTALKER_GODOT_WORLD")      # test aid: this world file, or small / medium / large / island = a new one
		if f.ends_with(".lkworld"): own = World.read(f)
		elif f != "": own = World.fresh("Test", World.SIZES.values()[maxi(0, ["small", "medium", "large", "island"].find(f))], false)
		if own == null:
			var l := World.list()
			if not l.is_empty(): own = World.read(l[0])
		if own == null: own = World.fresh("My World", World.SIZES.Medium, true)
	top.set_meta("own_save", WorldSave.path(own.file, edit))      # a Record Book in one of its churches writes there, never into a slot of the game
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
	_go_along(World.cell_of(at.x, at.y), true)      # now the things are there too; who stands there comes in _add_people
	return items
func _first_at() -> Vector2: return Vector2(back_in.at[0], back_in.at[1]) if not back_in.is_empty() else own.start
func _arrive_here() -> void:
	if not back_in.is_empty() and back_in.get("edit", false):      # out of the editor of a room: at the cursor, the editor opens
		pos = Vector3(back_in.at[0], back_in.at[1], 0)
		prev_pos = pos
		return
	if not back_in.is_empty() and back_in.get("here", false):      # where he was when it was left
		var c := World.cell_of(back_in.at[0], back_in.at[1])
		var at := Vector2(back_in.at[0], back_in.at[1]) if own.inside(c) and not scape.walk_at(c)[1] else own.start      # the world was changed since
		pos = Vector3(at.x, at.y, 0)
		facing = float(back_in.get("face", 0.0))
		prev_pos = pos
		_go_along(World.cell_of(at.x, at.y), true)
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
		if h.any and grounded and absf(pos.z - h.z) < 8.0 and maxf(absf(c.x), absf(c.y)) < 9.0:      # a hatch: from every side
			to_room = int(h.room)
			_leave("res://room.tscn", Vector2.ZERO)
			return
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
	_keep_now_and_then()
	if editor == null and talk_mode == "":
		if cast_.update(): _doors_near(cast_.at_)      # a door may open or shut with it
		cast_.update_chests()
		cast_.update_ladders()

# ---- the editor -----------------------------------------------------------------------------------------------------------------------------------------------------------
func _ready() -> void:
	super()
	cast_.sounds(["lift", "throw", "drop", "smash", "secret", "switch"])
	if edit and (back_in.is_empty() or back_in.get("edit", false)): open_editor.call_deferred()      # out of the editor of a room: back into the editor of the world
func open_editor() -> void:
	if editor != null and is_instance_valid(editor): return
	editor = load("res://worlds/world_editor.gd").new()
	editor.g = self
	add_child(editor)
	cast_.all_seen()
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
	cast_.restart("world/")
	crowd(at, true)
	_place_hero()
	target = _hero_point()
	_update_camera()

# ---- figures, enemies, chests, floor switches: crowd.gd ------------------------------------------------------------------------------------------------------------------------
const Crowd := preload("res://worlds/crowd.gd")
const NEAR_IN := Crowd.NEAR_IN
var cast_ = Crowd.new(self)
var live: Dictionary:
	get: return cast_.live
static func kind_of(q: Dictionary) -> Array: return Crowd.kind_of(q)
func crowd(at: Vector2, anew := false) -> void:
	if not anew and at.distance_to(cast_.at_) < 24.0: return
	cast_.at_ = at
	cast_.set_up(own.beings_near(at, Crowd.NEAR_IN), own.beings_near(at, Crowd.NEAR_OUT))
	_doors_near(at)
func settle_crowd() -> void: cast_.settle()
func _walk(c: Vector2i) -> Array: return scape.walk_at(c)
func _add_people(base: String) -> void:      # areas/out_ost.gd empties the list of ladders here
	super(base)
	talk_table = {}                        # the one from before is that of Massan and cannot be written (2027-01-02: a figure with a text near the start did not appear when its world was opened)
	crowd(_first_at(), true)
func _made(l: Dictionary) -> Array: return Crowd.Ladders.MADE if l.get("own", false) else super(l)
func _process(dt: float) -> void:
	super(dt)
	cast_.draw_crates()
func _stand_at(x: float, y: float) -> float:      # the height somebody at this place stands at
	var w: Array = scape.walk_at(World.cell_of(x, y))
	return w[0] if not w[1] and not w[2] else maxf(World.SEA, scape.under(x, y))
func _chest_mark(id: int) -> String: return "world/%s/%d" % [own.file.get_file().get_basename(), id]
# ---- houses (2027-01-02): a house of worlds/houses.json has a door; route.gd leads him in (data "houses", room.tscn) and room.gd back out into this world (journey "world_door") ---------------------------
func _doors_near(at: Vector2) -> void:
	var l := []
	for q in own.near(at, NEAR_IN): for dd in Land.doors_of(q[0], Vector2(q[1], q[2]), q[4], q[5]):
		var set = own.door_at(dd.cell)      # the window of the door: another room, opens only with a switch
		if set != null:
			if not cast_.holds(set): continue      # shut now: he stands in the doorway, nothing happens
			dd.room = int(set.get("room", dd.room))
			if set.has("own") and own.room_of(int(set.own)) != null: dd.own = int(set.own)
		if int(dd.room) == 0 and not dd.has("own"): continue      # an entrance that leads nowhere yet
		l.append({"any": dd.any, "own": dd.get("own", -1), "room": own.door_room(dd.own) if dd.has("own") else dd.room, "cell": [dd.cell.x, dd.cell.y], "dir": [dd.out.x, dd.out.y], "z": scape.stand(q) + dd.up if scape != null else dd.up})
	data.houses = l
var own_going := -1                    # the own room behind the door he goes through
func _leave(scene: String, dir: Vector2) -> void:
	own_going = -1
	if scene == "res://room.tscn" and to_room != 0:
		for h in data.houses:
			if int(h.get("own", -1)) >= 0 and int(h.room) == to_room and Vector2(h.cell[0] * 16.0 + 8.0 - pos.x, h.cell[1] * 16.0 + 8.0 - pos.y).length() < 40.0:
				own_going = int(h.own)
				scene = World.scene_of(own.room_of(own_going))
				break
	super(scene, dir)
func edit_room(id: int, at: Vector2) -> void:      # the editor of worlds, menu, Rooms: into the editor of this room; back out at the cursor, into the editor of the world
	var r = own.room_of(id)
	if r == null: return
	if not own.write(): return editor.tell("Could not be saved, is the disk full?")
	var j := _pack()
	j.from = "out%d" % number
	own.lead_into(j, id, true)
	j.world_door = {"file": own.file, "at": [at.x, at.y], "dir": [0, 1], "lit": {}, "edit": true}
	get_tree().paused = false
	get_tree().root.set_meta("journey", j)
	get_tree().change_scene_to_file(World.scene_of(r))
var kept_n := 0
func _keep_now_and_then() -> void:     # played from the list of worlds: every half minute, when he stands and nobody fights him
	kept_n += 1
	if kept_n < 1800 or not get_tree().root.has_meta("own_played") or not grounded or talk_mode != "" or leaving != "" or walk_left > 0 or down_t >= 0 or not lock.is_empty(): return
	if foes.any(func(f): return not _out(f) and Vector2(f.pos.x - pos.x, f.pos.y - pos.y).length() < 160.0): return
	kept_n = 0
	_quits()
func _place_in_world(j: Dictionary) -> void:
	var p: Vector3 = pos if grounded or good_at == Vector3.INF else good_at
	var on := {}
	for k in cast_.sw_lit: if cast_.sw_lit[k]: on[str(k)] = true
	j.world_door = {"file": own.file, "at": [p.x, p.y], "dir": [0, 1], "lit": on, "here": true, "face": facing}
func _pack() -> Dictionary:
	var j := super()
	j.erase("world_door")
	j.erase("own_room")
	j.erase("from_own")
	if own_going >= 0 and own.room_of(own_going) != null: own.lead_into(j, own_going, false)
	if to_room != 0:                       # into a house: where to come out again
		for h in data.houses:
			if int(h.room) != to_room or Vector2(h.cell[0] * 16.0 + 8.0 - pos.x, h.cell[1] * 16.0 + 8.0 - pos.y).length() > 40.0: continue
			var on := {}
			for k in cast_.sw_lit: if cast_.sw_lit[k]: on[str(k)] = true
			j.world_door = {"file": own.file, "at": [h.cell[0] * 16.0 + 8.0, h.cell[1] * 16.0 + 8.0], "dir": h.dir, "lit": on}
			break
	return j
func _model(base: String, entry: Dictionary) -> Node3D:
	if Kit.is_house(str(entry.file)): return Kit.build(self, entry.file)
	if Kit.PARTS.has(str(entry.file)): return Kit.part(self, "town", Kit.PARTS[entry.file])
	return Land.Openings.picture() if str(entry.file) == Land.Openings.MOUTH else Crowd.Ladders.picture(entry.file) if Crowd.Ladders.KINDS.has(str(entry.file)) else super(base, entry)
func _message(id: String) -> String: return cast_.own_lines[id] if cast_.own_lines.has(id) else super(id)

func _lies() -> void:                  # falls while testing: no game over, back to the editor, hearts full
	if down_t >= 0 and edit and her_t0 < 0 and int(journey.get("bag", {}).get("ekeeke", 0)) <= 0 and down_t >= DARK_AT:
		down_t = -1
		lying = ""
		held = false
		dark = 0.0
		open_editor()
		return
	super()
