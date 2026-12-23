extends "res://lock.gd"
# An outdoor room on the way (2026-12-23), 424 = the first one after Massan.  Everything comes from the user's ROM through tools/outdoor_room.py (rooms/out<N>.json: plants, things,
# exits, place on the world map) and recipes/outdoor_ground.py (outdoor_ground/Out<N>.glb); walked on the original height map (rooms/room<N>_cells.json) as Massan.
# Change of room = the fade of place.gd.  Later without fade (user 2026-12-23: 'jetzt mit Blende, spaeter nahtlos'): data.world is the room's place in cells on one common map.
var number := 424
var data := {}
var told := false

func _path(n: int) -> String:
	var base := OS.get_environment("LANDSTALKER_REMAKE_ASSETS")
	return (base if base != "" else OS.get_environment("HOME") + "/.landstalker_remake/assets").path_join("rooms/out%d.json" % n)

func _built(n: int) -> bool:
	return FileAccess.file_exists(_path(n)) and FileAccess.file_exists(_path(n).get_base_dir().path_join("../outdoor_ground/Out%d.glb" % _ground_of(n)))

func _ground_of(n: int) -> int:        # several rooms share one map
	var d = JSON.parse_string(FileAccess.get_file_as_string(_path(n)))
	return int(d.ground_of) if d is Dictionary else n

func _ready() -> void:
	_take_journey()
	var pick := OS.get_environment("LANDSTALKER_GODOT_OUT")      # test aid: outdoor room to start in
	number = int(journey.get("out", int(pick) if pick != "" else 424))
	data = JSON.parse_string(FileAccess.get_file_as_string(_path(number)))
	cells_file = "rooms/room%d_cells.json" % number
	super()
	var from := 592 if journey.get("from", "") == "massan" else int(str(journey.get("from", "out0")).trim_prefix("out"))
	for e in data.exits:
		if int(e.to) == from:
			_arrive(Vector2(e.at[0], e.at[1]), Vector2(e.dir[0], e.dir[1]), 34)
			pos.z = float(e.z)
			prev_pos = pos
			cam_z = pos.z
			_place_hero()
			target = _hero_point()
			break

func _build_ground() -> void:          # far below: what one sees between the trees of the ring
	super()
	(world.get_child(world.get_child_count() - 1) as Node3D).position.y = FLOOR - 34.0

func _scene_items(_base: String, _missing: Array) -> Dictionary:
	var items := [{"file": "outdoor_ground/Out%d.glb" % int(data.ground_of), "pos": -ORIGIN / CELL, "height": FLOOR / CELL, "yaw": 0.0, "anim": ""}]
	for i in data.items:
		items.append({"file": i[0], "pos": (Vector2(i[1], i[2]) - ORIGIN) / CELL, "height": (FLOOR + i[3]) / CELL, "yaw": float(i[4]), "scale": float(i[5]), "anim": ""})
	var e: Dictionary = data.exits[0]
	return {"items": items, "start": Vector2(e.at[0], e.at[1]) + Vector2(e.dir[0], e.dir[1]) * 40.0}

func _setup_npcs(_base: String, _cells_path: String) -> void:      # people and enemies of the way: next stage
	pass

func _pack() -> Dictionary:
	var j := super()
	j.from = "out%d" % number
	if to_out > 0:
		j.out = to_out
	j.merge({"hearts": journey.get("hearts", 4.0)})
	return j

var to_out := 0
func _physics_process(dt: float) -> void:
	super(dt)
	var at := Vector2(pos.x, pos.y)
	var in_exit := false
	for e in data.exits:
		if not Rect2(e.zone[0], e.zone[1], e.zone[2], e.zone[3]).has_point(at):
			continue
		in_exit = true
		if not armed or leaving != "" or walk_left > 0:
			continue
		var out := -Vector2(e.dir[0], e.dir[1])
		if int(e.to) == 592:
			to_out = 0
			_leave("res://village.tscn", out)
		elif _built(int(e.to)):
			to_out = int(e.to)
			_leave("res://route.tscn", out)
		elif not told:
			told = true
			_say("Hier geht es spaeter weiter (Raum %d)." % int(e.to))
			print("route: room %d is not built yet" % int(e.to))
	if not in_exit and walk_left == 0:
		if not armed:
			print("route: %d free at (%.0f, %.0f, %.0f)" % [number, pos.x, pos.y, pos.z])
		armed = true
		told = false
