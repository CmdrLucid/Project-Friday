extends "res://lock.gd"
# Massan with its cave open. User 2026-12-22: the cave leads to the training ground for now (in the original it does not).
const CAVE := Rect2(48, 330, 13, 44)  # height map units: cells (3, 21) and (3, 22)
const SOUTH := Rect2(330, 607, 44, 40)       # the south exit, the end of the tongue (cells 21 / 22, 38; user 2026-12-24: change of room only there): out to room 424 (route.gd)
# Houses that can be entered: room behind the door -> the door cell, where he comes out and the way out of the house (height map units / directions)
const HOUSES := {
	593: {"door": Rect2(158, 270, 17, 20), "at": Vector2(168, 280), "dir": Vector2(1, 0), "z": 0.0, "cell": Vector2i(10, 17)},     # house A
	595: {"door": Rect2(238, 126, 17, 20), "at": Vector2(248, 136), "dir": Vector2(1, 0), "z": 32.0, "cell": Vector2i(15, 8)},     # house C
	594: {"door": Rect2(238, 174, 17, 20), "at": Vector2(248, 184), "dir": Vector2(1, 0), "z": 32.0, "cell": Vector2i(15, 11)},    # house D
	599: {"door": Rect2(382, 94, 17, 20), "at": Vector2(392, 104), "dir": Vector2(1, 0), "z": 32.0, "cell": Vector2i(24, 6)},      # house E
	596: {"door": Rect2(382, 158, 17, 20), "at": Vector2(392, 168), "dir": Vector2(1, 0), "z": 32.0, "cell": Vector2i(24, 10)},    # the shop
	598: {"door": Rect2(238, 62, 17, 20), "at": Vector2(248, 72), "dir": Vector2(1, 0), "z": 32.0, "cell": Vector2i(15, 4)},       # the inn
	597: {"door": Rect2(398, 366, 20, 17), "at": Vector2(408, 376), "dir": Vector2(0, 1), "z": 0.0, "cell": Vector2i(25, 23)}}     # the church

var to_room := 0

func _ready() -> void:
	_take_journey()
	if journey.get("from_save", false):        # the game was recorded in a church: go there first
		journey.erase("from_save")
		if journey.has("dun"):                # recorded in a dungeon (the dead priest in Mir's tower)
			get_tree().root.set_meta("journey", journey)
			get_tree().change_scene_to_file.call_deferred(preload("res://areas.gd").scene(int(journey.dun)))
			return
		get_tree().root.set_meta("journey", journey)
		get_tree().change_scene_to_file.call_deferred("res://room.tscn")
		return
	if not journey.has("from") and not _test_run() and not journey.has("room") and _intro_here():      # a new game begins on the mountain (2026-12-24)
		if _film_here():
			get_tree().change_scene_to_file.call_deferred("res://intro.tscn")
			return
		get_tree().root.set_meta("journey", {"out": 148, "flags": {"story": true, "road": true}})
		get_tree().change_scene_to_file.call_deferred("res://route.tscn")
		return
	if preload("res://landscape.gd").covers(592, preload("res://where.gd").assets()):      # the village is a part of the island (2026-12-25): the outdoor scene shows it; this one only shows the way
		journey.out = 592
		get_tree().root.set_meta("journey", journey)
		get_tree().change_scene_to_file.call_deferred("res://route.tscn")
		return
	super()
	for n in HOUSES:
		if journey.get("from", "") == "room%d" % n:
			_arrive(HOUSES[n].at, HOUSES[n].dir, 22)
			pos.z = HOUSES[n].z
			prev_pos = pos
			cam_z = pos.z
			_place_hero()
			target = _hero_point()
			return
	if journey.get("from", "") == "out424":
		_arrive(Vector2(352, 612), Vector2(0, -1), 40)
		return
	if journey.has("from"):
		_arrive(Vector2(104, 356), Vector2(1, 0), 10)

func _intro_here() -> bool:                # built on this machine? (tools/outdoor_room.py 148, dungeon_room.py 149 .. 169)
	var a: String = preload("res://where.gd").assets()
	return ["outdoor_ground/Out148.glb", "dungeon_rooms/Dun149_Floor.glb", "dungeon_rooms/Dun169_Floor.glb", "nole_things/Raft.glb"].all(func(f): return FileAccess.file_exists(a.path_join(f)))

func _film_here() -> bool:                 # the opening itself: intro.gd
	var a: String = preload("res://where.gd").assets()
	return ["rooms/intro.json", "intro_stages/Jypta_Out.glb", "intro_stages/Jypta_Deep.glb", "intro_stages/Jypta_Vault.glb", "outdoor_ground/Out142.glb"].all(func(f): return FileAccess.file_exists(a.path_join(f)))

func _setup_npcs(base: String, cells_path: String) -> void:
	super(base, cells_path)
	number = 592
	for k in [Vector2i(4, 21), Vector2i(4, 22)]: cells[k] = [0.0, true]      # the sacred trees
	_setup_story(base, 592)

func _pack() -> Dictionary:
	var j := super()
	j.from = "massan"
	if leaving == "res://route.tscn":
		j.out = 424
	if to_room != 0:
		j.room = to_room
	j.merge({"hearts": journey.get("hearts", 4.0)})
	return j

func _open_house(cell: Vector2i) -> bool:
	return HOUSES.values().any(func(h): return h.cell == cell)

func _physics_process(dt: float) -> void:
	if world == null:                     # on the way into the church of the record
		return
	super(dt)
	var at := Vector2(pos.x, pos.y)
	var inside := CAVE.has_point(at) and pos.z < 8.0
	var house := 0
	for n in HOUSES:
		if HOUSES[n].door.has_point(at) and absf(pos.z - HOUSES[n].z) < 8.0:
			house = n
	if SOUTH.has_point(at):
		if armed and leaving == "" and walk_left == 0:
			_leave("res://route.tscn", Vector2(0, 1))
	elif not inside and house == 0 and pos.x > 76.0:
		armed = true
	elif house != 0 and armed and leaving == "" and walk_left == 0:
		to_room = house
		_leave("res://room.tscn", -HOUSES[house].dir)
	elif inside and armed and leaving == "":
		_leave("res://training.tscn", Vector2(-1, 0))
