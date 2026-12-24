extends "res://orcs.gd"
# An outdoor room on the way (2026-12-23), 424 = the first one after Massan; towns too.  Everything comes from the user's ROM through tools/outdoor_room.py (rooms/out<N>.json: plants, things, people,
# enemies with their values, exits, place on the world map) and recipes/outdoor_ground.py (outdoor_ground/Out<N>.glb); walked on the original height map (rooms/room<N>_cells.json) as Massan.
# Change of room = the fade of place.gd.  Later without fade (user 2026-12-23: 'jetzt mit Blende, spaeter nahtlos'): data.world is the room's place in cells on one common map.
# Fights: slimes and orcs of training.gd / orcs.gd; every other enemy (kind "foe") by _move_other below: walks up, winds up, strikes at the pass hit_at of its clip.  They keep to the height they stand on.
const OTHER := {   # units per pass, distance he strikes from, reach ahead / to the sides, height, sees him from
	54: {"pace": 0.42, "from": 26.0, "front": 32.0, "side": 15.0, "high": 28.0, "notice": 130.0},      # mushroom
	57: {"pace": 0.40, "from": 38.0, "front": 48.0, "side": 20.0, "high": 40.0, "notice": 170.0},      # giant
	7: {"pace": 0.0, "from": 120.0, "front": 0.0, "side": 0.0, "high": 26.0, "notice": 150.0}}         # worm: spits, then comes up somewhere else
const SHOT_PACE := 1.9
var told := false
var to_out := 0
var to_room := 0                       # the house he goes into
var stay := false                       # the same place again, changed by the story
var to_dun := -1                       # the room of a shrine he goes into
var which := 0                         # several passages may lead to the same room: the how manieth
var shots: Array[Dictionary] = []

func _path(n: int) -> String:          # dungeon.gd: its own
	return _out_path(n)

func _out_path(n: int) -> String:
	var base := OS.get_environment("LANDSTALKER_REMAKE_ASSETS")
	return (base if base != "" else OS.get_environment("HOME") + "/.landstalker_remake/assets").path_join("rooms/out%d.json" % n)

func _built(n: int) -> bool:
	if not FileAccess.file_exists(_out_path(n)):
		return false
	var d = JSON.parse_string(FileAccess.get_file_as_string(_out_path(n)))      # several rooms share one ground
	return d is Dictionary and FileAccess.file_exists(_out_path(n).get_base_dir().path_join("../outdoor_ground/Out%d.glb" % int(d.ground_of)))

func _dun_built(n: int) -> bool:         # a room of a shrine (dungeon.gd)
	var f := _out_path(n).get_base_dir().path_join("dun%d.json" % n)
	return FileAccess.file_exists(f) and FileAccess.file_exists(f.get_base_dir().path_join("../dungeon_rooms/Dun%d_Floor.glb" % n))

func _start_room() -> int:
	name = "Route"
	if get_tree().root.has_meta("journey"):
		return int(get_tree().root.get_meta("journey").get("out", 424))
	if OS.get_environment("LANDSTALKER_GODOT_OUT") != "":      # test aid: outdoor room to start in
		return int(OS.get_environment("LANDSTALKER_GODOT_OUT"))
	return 424

func _read_room() -> void:
	data = JSON.parse_string(FileAccess.get_file_as_string(_path(number)))

func _ready() -> void:
	number = _start_room()
	_read_room()
	super()
	_setup_gate()
	if shot.is_empty():
		yaw = 45.0
	var g = _ground_at(pos.x, pos.y, 999.0, true)
	if g != null:
		pos.z = g
	prev_pos = pos
	cam_z = pos.z
	_place_hero()
	target = _hero_point()
	_update_camera()
	print("route: room %d, %d people, %d enemies" % [number, people.size(), foes.size()])

func _build_training() -> Array:
	var cells_path := assets_base.path_join("rooms/room%d_cells.json" % number)
	if FileAccess.file_exists(cells_path):
		for c in JSON.parse_string(FileAccess.get_file_as_string(cells_path)).cells:
			cells[Vector2i(int(c[0]), int(c[1]))] = [int(c[2]) * 16.0, int(c[3]) != 0]
	var broken := number == 425 and not _flag("0.0")
	for c in data.get("extra_cells", []) if not broken else []:      # the mended bridge
		cells[Vector2i(int(c[0]), int(c[1]))] = [int(c[2]) * 16.0, false]
	for c in data.get("soft", []):            # beds of flowers
		cells[Vector2i(int(c[0]), int(c[1]))] = [c[2] * 16.0, false]
	for c in data.get("way", []):             # the path outside the map, up to where it leaves the lawn
		var k := Vector2i(int(c[0]), int(c[1]))
		if not cells.has(k): cells[k] = [c[2] * 16.0, false]
	_build_ground()                    # far below: what one sees between the trees of the ring
	(world.get_child(world.get_child_count() - 1) as Node3D).position.y = FLOOR - 34.0
	if data.get("docks", false):       # open sea to the horizon: the plate would shine through it
		(world.get_child(world.get_child_count() - 1) as Node3D).visible = false
	var items := [{"file": "outdoor_ground/Out%d.glb" % int(data.ground_of), "at": Vector2.ZERO, "yaw": 0.0}]
	for i in data.items:
		if broken and str(i[0]).ends_with("Log_Bridge.glb"):
			_broken_bridge(Vector2(i[1], i[2]))
			continue
		items.append({"file": i[0], "at": Vector2(i[1], i[2]), "low": float(i[3]), "yaw": float(i[4]), "size": float(i[5]), "pos": (Vector2(i[1], i[2]) - ORIGIN) / CELL, "height": (FLOOR + i[3]) / CELL})
	# trees on a high cliff throw no shadow: the cliff itself throws none, so single spots without a tree lay on the paths below (user 2026-12-24)
	var tops := {}
	for g in data.get("ground", []):
		tops[Vector2i(int(g[0]), int(g[1]))] = float(g[3]) * 16.0
	for e in items:
		if not str(e.file).ends_with("Pine.glb") or float(e.get("low", 0.0)) < 40.0:
			continue
		var c := Vector2i(floori(e.at.x / 16.0), floori(e.at.y / 16.0))
		for a in range(-10, 11, 2):
			for b in range(-10, 11, 2):
				if e.low - tops.get(c + Vector2i(a, b), 999.0) > 72.0: e.shade = false
	_mark_hedges(items.filter(func(e): return e.file == SHRUB))
	return items

func _broken_bridge(at: Vector2) -> void:      # smashed by the people of Gumi: what is left of it hangs from both banks into the water
	for s in [-1.0, 1.0]:
		var n := _model(assets_base, {"file": "outdoor_things2/Log_Bridge.glb"})
		if n:
			world.add_child(n)
			n.scale = Vector3(1, 1, 0.36)
			n.position = _at(at.x + s * 1.5, at.y + s * 19.0, -4.0)
			n.rotation = Vector3(-s * 0.42, s * 0.06, s * 0.05)

# ---- coming and going --------------------------------------------------------------------------------------------------
func _arrive_here() -> void:
	if number == 426 and journey.get("ride", false):
		_start_splash()
		return
	if number == 148 and not journey.has("at") and str(journey.get("from", "")) != "dun149":      # the bird lets go of him
		pos = Vector3(328, 424, 176)
		prev_pos = pos
		grounded = false
		facing = -PI / 2
		dark = 1.0
		if journey.has("bird") or journey.get("from", "") == "" and not _flag("0.5"): bird_t = 0      # also when the launcher starts here
		return
	if journey.has("at"):                     # a scene changed the place, he stands where he stood
		_arrive(Vector2(journey.at[0], journey.at[1]), Vector2(sin(journey.at[2]), cos(journey.at[2])), 0)
		return
	if str(journey.get("from", "")).begins_with("room"):      # out of a house
		for h in data.get("houses", []):
			if "room%d" % int(h.room) == journey.from:
				_arrive(Vector2(h.cell[0] * 16.0 + 8.0, h.cell[1] * 16.0 + 8.0), Vector2(h.dir[0], h.dir[1]), 22)
				return
	var from := 592 if journey.get("from", "") == "massan" else int(str(journey.get("from", "out0")).trim_prefix("out").trim_prefix("dun"))
	var k := int(journey.get("which", 0))
	var found = null
	for e in data.exits:
		if int(e.to) == from:
			found = e
			k -= 1
			if k < 0: break
	if found == null:
		var e: Dictionary = data.exits[0]
		pos = Vector3(e.at[0] + e.dir[0] * 40.0, e.at[1] + e.dir[1] * 40.0, 0)
		prev_pos = pos
		armed = false
		if journey.is_empty():
			return
		dark = 1.0
		return
	_arrive(Vector2(found.at[0], found.at[1]), Vector2(found.dir[0], found.dir[1]), 34)

func _pack() -> Dictionary:
	var j := super()
	j.from = "out%d" % number
	j.out = to_out if to_out > 0 else number
	if to_dun >= 0:
		j.dun = to_dun
	j.which = which
	j.erase("ride")
	j.erase("bird")
	if splash_t >= 0: j.wake = true
	if stay: j.at = [pos.x, pos.y, facing]
	if to_room != 0:
		j.room = to_room
	return j

func _exits() -> void:
	var at := Vector2(pos.x, pos.y)
	var in_exit := false
	var count := {}
	for e in data.exits:
		var to := int(e.to)
		count[to] = int(count.get(to, -1)) + 1
		if not Rect2(e.zone[0], e.zone[1], e.zone[2], e.zone[3]).has_point(at):
			continue
		in_exit = true
		if not armed or leaving != "" or walk_left > 0:
			continue
		var out := -Vector2(e.dir[0], e.dir[1])
		which = count[to]
		if to == 592:
			to_out = 0
			_leave("res://village.tscn", out)
		elif _built(to):
			to_out = to
			_leave("res://route.tscn", out)
		elif _dun_built(to):
			to_dun = to
			_leave("res://dungeon.tscn", out)
		elif not told:
			told = true
			_say("Hier geht es spaeter weiter (Raum %d)." % to)
			print("route: room %d is not built yet" % to)
	for h in data.get("houses", []):      # a house door: the inner half of its cell
		if int(h.room) == 592: continue   # Massan is no house: its way is in the exits
		var c := Vector2(h.cell[0] * 16.0 + 8.0, h.cell[1] * 16.0 + 8.0) - at
		if absf(c.x) > 10.0 or absf(c.y) > 10.0 or absf(pos.z - h.z) > 8.0:
			continue
		in_exit = true
		if armed and leaving == "" and walk_left == 0 and c.dot(Vector2(h.dir[0], h.dir[1])) > -3.0:
			if FileAccess.file_exists("res://rooms/room%d.json" % int(h.room)):
				to_room = int(h.room)
				_leave("res://room.tscn", -Vector2(h.dir[0], h.dir[1]))
			elif not told:
				told = true
				print("route: house %d is not built yet" % int(h.room))
	if not in_exit and walk_left == 0:
		if not armed:
			print("route: %d free at (%.0f, %.0f, %.0f)" % [number, pos.x, pos.y, pos.z])
		armed = true
		told = false

func _update_label() -> void:
	if label != null:
		label.text = "" if shot.size() > 0 else "Raum %d  Feld %d, %d  Hoehe %d  %d fps" % [number, floori(pos.x / 16.0), floori(pos.y / 16.0), int(pos.z), Engine.get_frames_per_second()]

# ---- the stone gate of the swamp shrine (433) --------------------------------------------------------------------------
# Original (ItemUseIdolStone $008AC4, PostUseIdolStone $008C8E): the Idol Stone works only here, player x <= 15, y 25..27 in game cells = x <= 3, y 13..15 on our map; rumble $59, the door opens in two steps and stays open (g_Flags bit 6).
const GATE := Vector3(37.0, 232.0, 16.0)
const GATE_CELLS := [Vector2i(1, 13), Vector2i(1, 14), Vector2i(1, 15), Vector2i(2, 13), Vector2i(2, 14), Vector2i(2, 15)]
var gate: Node3D
var gate_t := -1                       # passes since the stone was used
var gate_test := -1

func _at(x: float, y: float, z: float) -> Vector3:
	return Vector3(x - ORIGIN.x, FLOOR + z, y - ORIGIN.y)

func _gate_open() -> bool:
	return journey.get("flags", {}).has("swamp_gate")

func _setup_gate() -> void:
	if number != 433:
		return
	for f in ["Stone_Gate", "Stone_Gate_Slab"]:
		var n := _model(assets_base, {"file": "swamp_things/%s.glb" % f})
		if n == null:
			continue
		world.add_child(n)
		n.position = _at(GATE.x, GATE.y, GATE.z)
		n.rotation.y = PI / 2
		if f == "Stone_Gate_Slab":
			gate = n
	if gate and _gate_open():
		gate.visible = false
	_bar_gate(not _gate_open())
	print("route: the gate of the swamp shrine is %s here" % ("open" if _gate_open() else "shut"))
	if OS.get_environment("LANDSTALKER_GODOT_IDOL") != "":      # test aid: uses the stone after so many passes
		gate_test = int(OS.get_environment("LANDSTALKER_GODOT_IDOL"))

func _bar_gate(shut: bool) -> void:
	for c in GATE_CELLS:
		cells[c] = [16.0, shut]

func _use_idol() -> bool:
	var c := Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))
	if number != 433 or _gate_open() or gate_t >= 0 or c.x > 4 or c.y < 13 or c.y > 15:      # his box ends 8 before the slab: one cell more than in the original
		return false
	gate_t = 0
	print("route: Idol Stone used at (%d, %d)" % [c.x, c.y])
	return true

func _move_gate() -> void:
	if gate_test >= 0:
		gate_test -= 1
		if gate_test < 0:
			_use_idol()
	if gate_t < 0 or gate == null:
		return
	if gate_t == 0:                       # one rumble of 2 s, two steps half a second apart as in the original
		_play("rumble")
	if feel.shake and gate_t < 112:
		shake = 0.05
		shake_t = 0.0
	var k := smoothstep(4.0, 46.0, float(gate_t)) * 0.5 + smoothstep(62.0, 112.0, float(gate_t)) * 0.5
	gate.position = _at(GATE.x, GATE.y, GATE.z - 40.5 * k)
	gate_t += 1
	if gate_t > 116:
		gate_t = -1
		gate.visible = false
		_bar_gate(false)
		var f: Dictionary = journey.get("flags", {})
		f["swamp_gate"] = true
		journey.flags = f
		print("route: the gate of the swamp shrine is open")

# ---- the start of the game (2026-12-24) --------------------------------------------------------------------------------
# 148: the ledge where the bird has set him down; before the cave Friday comes out of the pack (condition 15, flag 0.5).  426: he comes down the waterfall on the raft, Fara finds him (programs of raft
# and Fara as in the ROM; where he lies on the path before the fence is ours).  Afterwards room 593, the bed (room.gd _update_wake).
const FALL_AT := Vector3(240, 400, 236)
const LIES_AT := Vector2(306, 408)
var splash_t := -1
var splash_raft: Node3D
func _start_splash() -> void:
	splash_t = 0
	held = true
	walk_left = 0
	pos = FALL_AT + Vector3(0, 0, 8)
	prev_pos = pos
	facing = PI / 2
	grounded = false
	cam_scene = Vector2(62, -24)
	yaw = 62.0
	pitch = -24.0
	for d in npcs.duplicate():
		d.node.visible = false
	splash_raft = _model(assets_base, {"file": "nole_things/Raft.glb"})
	if splash_raft:
		world.add_child(splash_raft)
		splash_raft.rotation.y = PI / 2

var bird_t := -1
var big_bird: Node3D
func _update_big_bird() -> void:         # it has set him down and flies off; then the two quarrel about the fare (CSA_011C)
	if bird_t < 0: return
	if bird_t == 0:
		_friday_is_out()                      # she came beside him, not in the pack; after the quarrel she flies in ($31 at the end of CSA_011C)
		big_bird = _model(assets_base, {"file": "big_bird/Big_Bird.glb"})
		if big_bird:
			world.add_child(big_bird)
			var ap := _find_player(big_bird)
			if ap:
				ap.get_animation("Flap").loop_mode = Animation.LOOP_LINEAR
				ap.play("Flap", -1, 1.5)
		held = true
	bird_t += 1
	if big_bird:
		var k := bird_t / 60.0
		big_bird.position = _at(328.0 + 26.0 * k * k + 10.0 * k, 424.0 + 60.0 * k + 34.0 * k * k, 214.0 + 26.0 * k + 9.0 * k * k)
		big_bird.rotation = Vector3(-0.22, atan2(26.0 * k * 2.0 + 10.0, 60.0 + 68.0 * k), 0.12 * sin(k * 2.0))
		if bird_t > 420:
			big_bird.queue_free()
			big_bird = null
	if bird_t == 110: _scene(284, {})
	elif bird_t == 111 and fly_mode == "hover": friday_out = true
	if bird_t > 420 or bird_t > 115 and talk_mode == "" and big_bird == null: bird_t = -1
	if bird_t > 115 and talk_mode == "": held = false

func _update_start() -> void:
	if talk_mode == "" or bird_t < 110: _update_big_bird()
	if number == 148 and not _flag("0.5") and not held and talk_mode == "" and floori(pos.x / 16.0) <= 18 and floori(pos.y / 16.0) in [21, 22] and grounded:
		_scene(17, {})
		_set_flag("0.5")
	if splash_t < 0 or talk_mode != "":
		return
	splash_t += 1
	var t := splash_t
	if t <= 52:                               # over the edge and down
		pos = FALL_AT + Vector3(0, 0, 8.0 - FALL_AT.z * pow(t / 52.0, 2.0))
		facing += 0.03
	elif t <= 92:                             # thrown out of the pool
		if t == 53:
			_play("land")
			shake = 0.08
			shake_t = 0.0
		var k := (t - 52) / 40.0
		pos = Vector3(lerpf(FALL_AT.x, LIES_AT.x, k), lerpf(FALL_AT.y, LIES_AT.y, k), 8.0 * (1.0 - k) + 34.0 * sin(PI * k))
		if t == 80: lying = "Death"
	elif t == 93:
		pos = Vector3(LIES_AT.x, LIES_AT.y, 0)
		grounded = true
		_play("land")
	elif t == 200:                            # Fara comes along the path
		_add_person(assets_base, {"i": 1, "type": 47, "x": 312.0, "y": 232.0, "z": 0.0, "half": 8, "dir": 2, "speed": 1.0, "talk": -1,
			"prog": [["MoveRelative", 72], ["Pause", 12], ["TriggerCutscene", 18], ["Speed2"], ["MoveTimed", 36], ["Pause", 30], ["TriggerCutscene", 19], ["TurnNEImm"], ["Speed3"], ["MoveNoClip", 50], ["SetFlag", 1, 7], ["Pause", 0]]})
	elif t > 200 and leaving == "" and (_fl(1, 7) or t > 1400):
		to_room = 593
		_leave("res://room.tscn", Vector2(0, -1))
		walk_left = 0
	if t < 93: vel = Vector2.ZERO
	if splash_raft:
		splash_raft.visible = t < 150
		splash_raft.position = _at(FALL_AT.x, FALL_AT.y, maxf(pos.z - 8.0, 0.0) if t <= 52 else -10.0 * smoothstep(52.0, 150.0, float(t)))

# ---- people ------------------------------------------------------------------------------------------------------------
func _add_people(base: String) -> void:
	var chapter := number if number != 601 else 601 if not _flag("2.4") else 602 if not _flag("2.5") else 603      # Gumi: the ritual, afterwards, Fara is free
	if not _story_of(chapter).is_empty():
		_setup_story(base, chapter)
		return
	talk_table = {}
	for k in data.get("talk", {}):
		talk_table[int(k)] = data.talk[k]
	for e in data.get("people", []):
		var n := _model(base, {"file": e[0]})
		if n == null:
			continue
		world.add_child(n)
		var ap := _find_player(n)
		if ap:
			for c in ap.get_animation_list():
				ap.get_animation(c).loop_mode = Animation.LOOP_LINEAR
			ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_PHYSICS
			if ap.has_animation("Stand"):
				ap.play("Stand")
				ap.seek(dice.randf() * ap.get_animation("Stand").length, true)
		var p := Vector3(e[1], e[2], e[3])
		var d := {"node": n, "ap": ap, "pos": p, "prev": p, "home": p, "face": float(e[4]), "mode": e[5], "clip": "Stand", "talk": int(e[9]) if e.size() > 9 else -1, "talking": false, "speed": float(e[7]) * (0.75 if e[5] == "roam" else 1.0),
			"target": p, "wait": dice.randi_range(30, 180), "rng": dice, "height": float(e[6]), "kind": "person", "stride": 12.8 if float(e[6]) > 14.0 else 9.6, "direction": int(e[8])}
		people.append(d)
		npcs.append(d)
		n.rotation.y = d.face

func _place_npc(d: Dictionary, dt: float) -> void:
	if d.kind == "person":
		_place_person(d, dt)

func _update_npcs() -> void:
	_update_acts()
	_update_start()
	for d in people:
		_update_person(d)
	super()
	_move_shots()
	_move_gate()

# ---- enemies -----------------------------------------------------------------------------------------------------------
func _spawn_foes(base: String) -> void:
	_add_people(base)
	if OS.get_environment("LANDSTALKER_GODOT_EMPTY") != "":
		return
	for e in data.get("foes", []):
		var at := Vector3(e[2], e[3], 0)
		var before := foes.size()
		match e[0]:
			"slime": _new_foe(base, int(e[1]), at)
			"orc": _new_orc(base, int(e[1]), at)
			_: _new_other(base, e, at)
		if foes.size() > before:
			var d: Dictionary = foes[-1]
			d.floor = float(e[4])
			d.pos.z = d.floor
			d.prev = d.pos
			d.rel = 0.0
			d.face = float(e[5])
			if d.has("cloud"):
				d.cloud.t = 999.0

func _new_other(base: String, e: Array, at: Vector3) -> void:
	var n := _load_glb(base.path_join("game/near/%s" % e[0]))
	if n == null:
		return
	world.add_child(n)
	var ap := _find_player(n)
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var long := {}
	for c in ap.get_animation_list():
		long[c] = ap.get_animation(c).length * 60.0
	var cloud := Cloud.new()
	world.add_child(cloud)
	var x: Dictionary = n.get_meta("extras", {})
	for k in n.find_children("*", "Node", true, false):
		if k.has_meta("extras"): x = x.merged(k.get_meta("extras"))
	var look: Dictionary = OTHER.get(int(e[1]), OTHER[54])
	var d := {"node": n, "ap": ap, "cloud": cloud, "long": long, "look": look, "hit_at": float(x.get("hit_at", x.get("spit_at", 0.5))) * 60.0, "stats": [int(e[6]), int(e[7]), int(e[8])], "type": int(e[1]), "kind": "foe", "mode": "foe",
		"talk": -1, "talking": false, "height": look.high, "pos": at, "prev": at, "home": at, "face": 0.0, "health": 0, "act": "", "f": 0.0, "wait": 0, "dir": Vector2.ZERO, "push": Vector2.ZERO, "struck": -1, "since": 999, "tired": 0,
		"walk_f": 0.0, "chase": false, "fall_at": -1, "spat": 0}
	foes.append(d)
	_wake(d)

func _wake(d: Dictionary) -> void:
	if d.kind != "foe":
		super(d)
		return
	d.health = d.stats[0] * 256
	d.node.visible = true
	d.since = 999
	_act(d, "Stand")
	npcs.append(d)

func _power(d: Dictionary) -> int:
	return d.stats[1] * 128 if d.kind == "foe" else super(d)

func _down(d: Dictionary) -> bool:
	return d.act in ["Go_Down", "Under", "Come_Up"] or super(d)

func _act(d: Dictionary, what: String) -> void:
	if d.kind != "foe":
		super(d, what)
		return
	d.act = what
	d.f = 0.0
	if what == "Stand":
		d.wait = dice.randi_range(20, 60) if d.chase else dice.randi_range(60, 160)
	if d.look.pace == 0.0:
		d.push = Vector2.ZERO             # rooted in the ground

func _fell(d: Dictionary) -> void:
	if d.kind != "foe":
		super(d)
		return
	_act(d, "Fall")
	npcs.erase(d)

func _struck_look(d: Dictionary) -> void:
	if d.kind != "foe":
		super(d)
		return
	d.ap.play("Hit")
	d.ap.seek(3.0 / 60.0, true)

func _slide(d: Dictionary, v: Vector2) -> bool:
	# as training.gd, on any floor: the enemy keeps to cells of the height it stands on.  d.rel: inside _move_foe its z counts from that floor
	if d.kind == "foe" and d.look.pace == 0.0:
		return false
	var x: float = d.pos.x + v.x
	var y: float = d.pos.y + v.y
	var z: float = d.pos.z + d.rel
	var strikes: bool = d.act == "Jump" and d.f > WINDUP
	if strikes and absf(x - dodge_at.x) < 14.0 and absf(y - dodge_at.y) < 14.0 and z < dodge_at.z + 30.0:
		_narrow(d)
	if absf(x - pos.x) < 14.0 and absf(y - pos.y) < 14.0 and pos.z < z + d.height and z < pos.z + 30.0:
		if strikes and _untouchable():
			_narrow(d)
		if strikes and _hurt(d):
			d.push = Vector2(d.pos.x - pos.x, d.pos.y - pos.y).normalized() * 26.0
			d.tired = 150
		return false
	for o in [Vector2(-HALF, -HALF), Vector2(HALF, -HALF), Vector2(-HALF, HALF), Vector2(HALF, HALF)]:
		var t = _cell_top(x + o.x, y + o.y)
		if t == null or absf(t - d.floor) > 0.01:
			return false
	for e in data.exits:                  # the passages stay free
		if Rect2(e.zone[0], e.zone[1], e.zone[2], e.zone[3]).grow(34.0).has_point(Vector2(x, y)):
			return false
	if _npc_at(x, y, z, d) != null:
		return false
	d.pos.x = x
	d.pos.y = y
	return true

func _move_foe(d: Dictionary, to: Vector2) -> void:
	d.pos.z -= d.floor
	d.rel = d.floor
	var far: bool = to.length() > 420.0 and d.act in ["Stand", "Walk"]      # out of sight: rests, costs nothing
	if not far and absf(pos.z - d.floor) > 26.0 and to.length() < 200.0:
		to = to.normalized() * 400.0      # Nigel is a storey above or below: it does not see him
	if far:
		pass
	elif d.kind == "foe":
		_move_other(d, to)
	else:
		super(d, to)
	d.pos.z += d.floor
	d.rel = 0.0
	if d.has("cloud") and d.cloud.t < 100.0:
		d.cloud.position.y = FLOOR + d.floor
	if d.has("pop") and d.act == "Burst":
		d.pop.position.y = FLOOR + d.pos.z

func _drop_bag(at: Vector3, worth: int, turn: float) -> void:
	var g = _cell_top(at.x, at.y)
	super(Vector3(at.x, at.y, g if g != null else pos.z), worth, turn)

func _move_other(d: Dictionary, to: Vector2) -> void:
	var near: bool = to.length() < d.look.notice and leaving == "" and walk_left == 0
	var worm: bool = d.look.pace == 0.0
	match d.act:
		"Stand":
			d.face = lerp_angle(d.face, atan2(to.x, to.y), 0.07) if near else d.face
			d.wait -= 1
			if d.wait <= 0:
				var busy := foes.filter(func(o): return o.act == "Attack").size()
				d.chase = near
				if worm and near and d.spat >= 2:
					d.spat = 0
					_act(d, "Go_Down")
				elif near and to.length() < d.look.from + 6.0 and busy < ATTACKERS:
					_act(d, "Attack")
				elif worm:
					_act(d, "Stand")
				elif near and to.length() >= d.look.from:
					d.dir = to.normalized().rotated(dice.randf_range(-0.3, 0.3))
					_act(d, "Walk")
				elif not near and dice.randf() < 0.6:
					d.dir = Vector2.from_angle(dice.randi_range(0, 7) * PI / 4)
					_act(d, "Walk")
				else:
					_act(d, "Stand")
		"Walk":
			if d.chase:
				d.dir = d.dir.lerp(to.normalized(), 0.05).normalized()
			d.face = lerp_angle(d.face, atan2(d.dir.x, d.dir.y), 0.09)
			var pace: float = d.look.pace * (1.0 if d.chase else 0.6)
			if _slide(d, d.dir * pace):
				d.walk_f += 1.0 if d.chase else 0.6
			elif not d.chase:
				_act(d, "Stand")
			if (d.chase and to.length() < d.look.from) or d.f >= (220 if d.chase else 130) or (not near and d.chase):
				_act(d, "Stand")
				d.wait = 0 if near else d.wait
		"Attack":
			if d.f < d.hit_at * 0.65:
				d.face = lerp_angle(d.face, atan2(to.x, to.y), 0.16)
			if d.f == ceilf(d.hit_at):
				if worm:
					d.spat += 1
					_spit(d)
				else:
					_play("land")
					var box := {"back": 0.0, "front": d.look.front, "side": d.look.side}
					if d.type == 57:
						_blow(0, 0.035, 0.2, 0.4, 0.1)
					if dodge_since <= NARROW and _reaches(d, dodge_at, box):
						_narrow(d)
					if _reaches(d, pos, box):
						if _untouchable():
							_narrow(d)
						elif _hurt(d):
							d.tired = 60
			if d.f >= d.long.Attack:
				_act(d, "Stand")
				d.wait = dice.randi_range(45, 95)
		"Hit":
			if d.f >= d.long.Hit:
				_act(d, "Stand")
				d.wait = dice.randi_range(8, 30)
		"Go_Down":
			if d.f == 6.0: _earth(d).burst(_at(d.pos.x, d.pos.y, d.floor), dice, 10)
			if d.f >= d.long.get("Go_Down", 40.0):
				d.node.visible = false
				npcs.erase(d)
				d.goal = _burrow_goal(d)
				_act(d, "Under")
		"Under":
			var rest := Vector2(d.goal.x - d.pos.x, d.goal.y - d.pos.y)
			var step := rest.limit_length(BURROW)
			var t = _cell_top(d.pos.x + step.x * 6.0, d.pos.y + step.y * 6.0) if rest.length() > 6.0 else d.floor
			if rest.length() > 0.6 and t != null and absf(t - d.floor) < 0.01 and d.f < 420:
				d.pos.x += step.x
				d.pos.y += step.y
				d.face = lerp_angle(d.face, atan2(step.x, step.y), 0.2)
				_earth(d).step(_at(d.pos.x, d.pos.y, d.floor), true, Vector3(step.x, 0, step.y).normalized())
			elif d.f > 24 and to.length() > 26.0 and _npc_at(d.pos.x, d.pos.y, d.floor, d) == null:      # never right under his feet
				d.prev = d.pos + Vector3(0, 0, d.floor)
				d.node.visible = true
				npcs.append(d)
				_earth(d).burst(_at(d.pos.x, d.pos.y, d.floor), dice)
				_play("drop")
				_act(d, "Come_Up")
			else:
				_earth(d).step(_at(d.pos.x, d.pos.y, d.floor), true, Vector3.ZERO)
		"Come_Up":
			if d.f >= d.long.get("Come_Up", 40.0): _act(d, "Stand")
		"Fall":                           # the clip Hit, then the dust cloud takes it away
			if d.f == 16.0:
				d.cloud.start(Vector3(d.pos.x - ORIGIN.x, FLOOR + d.floor, d.pos.y - ORIGIN.y), dice)
				_play("foe_die")
				_blow(0, 0.04, 0.3, 0.5, 0.15)
			if d.f >= 36.0:
				d.node.visible = false
			if d.f == 58.0:
				_drop_bag(d.pos, d.stats[2], d.face)
			if d.f >= 60.0:
				d.act = "Gone"
		"Gone":
			if d.f >= ORC_AGAIN and Vector2(d.home.x - pos.x, d.home.y - pos.y).length() > 120.0 and _npc_at(d.home.x, d.home.y, d.floor, d) == null:
				d.pos = d.home
				d.prev = d.home + Vector3(0, 0, d.floor)
				_wake(d)
				d.act = "Born"
				d.f = 0.0
		"Born":
			if d.f >= 40: _act(d, "Stand")
	if worm and d.act != "Under" and d.has("earth"):
		d.earth.step(_at(d.pos.x, d.pos.y, d.floor), false, Vector3.ZERO)
	d.cloud.tick()

const Burrow := preload("res://burrow.gd")
const BURROW := 1.15                   # units per pass under the ground
func _earth(d: Dictionary) -> Node3D:
	if not d.has("earth"):
		d.earth = Burrow.new()
		world.add_child(d.earth)
	return d.earth

func _burrow_goal(d: Dictionary) -> Vector2:      # a free place near its home with open ground on the straight way there, not too near and not right at Nigel
	for i in 24:
		var c := Vector2(d.home.x, d.home.y) + Vector2(dice.randi_range(-4, 4), dice.randi_range(-4, 4)) * 16.0
		var way := c - Vector2(d.pos.x, d.pos.y)
		if way.length() < 40.0 or c.distance_to(Vector2(pos.x, pos.y)) < 34.0:
			continue
		var free := true
		for k in range(1, int(way.length() / 6.0) + 2):
			var q := Vector2(d.pos.x, d.pos.y) + way.normalized() * minf(k * 6.0, way.length())
			var t = _cell_top(q.x, q.y)
			free = free and t != null and absf(t - d.floor) < 0.01
		if free:
			return c
	return Vector2(d.pos.x, d.pos.y)

func _reaches(d: Dictionary, at: Vector3, box: Dictionary) -> bool:
	var ahead := Vector2(sin(d.face), cos(d.face))
	var to := Vector2(at.x - d.pos.x, at.y - d.pos.y)
	return to.dot(ahead) > box.back and to.dot(ahead) < box.front and absf(to.cross(ahead)) < box.side and at.z < d.floor + 24.0 and at.z > d.floor - 20.0

func _show_foe(d: Dictionary, now: float) -> void:
	if d.kind != "foe":
		super(d, now)
		return
	var clip: String = "Stand" if d.act in ["Born", "Gone", "Under"] else "Hit" if d.act == "Fall" else d.act
	if not d.long.has(clip):
		clip = "Stand"
	var f: float = fposmod(now, d.long.Stand) if clip == "Stand" else fposmod(d.walk_f, d.long.Walk) if clip == "Walk" else minf(now, d.long[clip] - 0.5)
	d.ap.play(clip)
	d.ap.seek(f / 60.0, true)

func _draw_foe(d: Dictionary, p: Vector3) -> void:
	if d.kind == "slime":
		super(d, p - Vector3(0, 0, d.floor))      # its shadow counts from the floor
	elif d.kind == "orc":
		super(d, p)
	else:
		d.node.scale = Vector3.ONE * (smoothstep(4.0, 30.0, d.f) * 0.98 + 0.02 if d.act == "Born" else 1.0 - 0.45 * smoothstep(18.0, 36.0, d.f) if d.act == "Fall" else 1.0)

# ---- what the worms spit ----------------------------------------------------------------------------------------------
func _spit(d: Dictionary) -> void:
	var n := MeshInstance3D.new()
	var m := SphereMesh.new()
	m.radius = 3.4
	m.height = 6.8
	m.radial_segments = 14
	m.rings = 8
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.62, 0.86, 0.24)
	mat.roughness = 0.25
	mat.emission_enabled = true
	mat.emission = Color(0.30, 0.50, 0.08)
	mat.emission_energy_multiplier = 0.6
	m.material = mat
	n.mesh = m
	world.add_child(n)
	var way := Vector2(sin(d.face), cos(d.face))
	shots.append({"node": n, "pos": Vector3(d.pos.x + way.x * 10.0, d.pos.y + way.y * 10.0, d.floor + 17.0), "dir": way, "f": 0, "from": d})
	_play("jump")

func _move_shots() -> void:
	if slow_k != 0:
		return
	for s in shots.duplicate():
		s.f += 1
		s.pos += Vector3(s.dir.x, s.dir.y, -0.10 if s.f > 20 else 0.0) * Vector3(SHOT_PACE, SHOT_PACE, 1.0)
		var t = _cell_top(s.pos.x, s.pos.y)
		var hit: bool = absf(s.pos.x - pos.x) < 10.0 and absf(s.pos.y - pos.y) < 10.0 and pos.z < s.pos.z and s.pos.z < pos.z + 32.0
		if hit and not _untouchable():
			_hurt(s.from)
		if s.f > 95 or t == null or t > s.pos.z or (hit and not _untouchable()):
			impact.dust(Vector3(s.pos.x - ORIGIN.x, FLOOR + s.pos.z - 10.0, s.pos.y - ORIGIN.y))
			s.node.queue_free()
			shots.erase(s)
			continue
		s.node.position = Vector3(s.pos.x - ORIGIN.x, FLOOR + s.pos.z, s.pos.y - ORIGIN.y)
		s.node.scale = Vector3.ONE * (1.0 + 0.12 * sin(s.f * 0.7))

func _scene(n: int, d: Dictionary) -> void:
	super(n, d)
	if n == 7:                                # Fara is carried away: Gumi as it is afterwards
		stay = true
		_leave(scene_file_path, Vector2.ZERO)

# ---- the camera stays out of the hills (user 2026-12-24: he could look under the map) ----------------------------------------------------------------------------
# Where a cliff or hill stands between the camera and Nigel it rises until it looks over the edge; the player's own tilt is kept and comes back behind the hill.
const CLEAR := 10.0                    # units above the ground
var relief := {}                       # cell -> height of the ground, the ring round the map too
var lift := 0.0                        # degrees it looks down more than the player set

func _over_ground(tilt: float) -> bool:
	var b := Basis.from_euler(Vector3(deg_to_rad(clampf(tilt, -80.0, -8.0)), deg_to_rad(yaw), 0))
	for i in range(3, 31):
		var p := (target + b * Vector3(0, 0, dist * i / 30.0)) * CELL
		var h = relief.get(Vector2i(floori((p.x + ORIGIN.x) / 16.0), floori((p.z + ORIGIN.y) / 16.0)))
		if h != null and p.y - FLOOR < h + CLEAR:
			return false
	return true

func _update_camera() -> void:
	if relief.is_empty():
		for g in data.get("ground", []):
			relief[Vector2i(int(g[0]), int(g[1]))] = float(g[3]) * 16.0
	var need := 0.0
	var tilt := clampf(pitch, -80.0, -8.0)
	while need < 72.0 and tilt - need > -80.0 and not _over_ground(tilt - need):
		need += 4.0
	lift = need if pass_no < 3 else lerpf(lift, need, 0.10)
	var own := pitch
	pitch = tilt - lift
	super()
	pitch = own if own >= -80.0 and own <= -8.0 else tilt

func _music_piece() -> String:
	return _piece_of(int(data.get("music", 3)))
