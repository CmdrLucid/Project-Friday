extends "res://areas/palace.gd"
# Fahl's hall (house 676) while he fights (CSA_0030 .. 0033): he turns into fifty monsters one after the other (FahlEnemyList, data.duel of dun676.json from tools/duel_room.py).  One hit and it is over; after 5 10 20 30 40 he offers
# golds for stopping, all fifty bring the Pawn Ticket (28.4).  klein_house.gd leads here and he goes back there at the end.  Nothing he loses here counts: his hearts are given back.
const PRIZES := {5: [["05B6", "05B7", "05B8"], 25], 10: [["05BB", "05BC", "05BD"], 50], 20: [["05BE", "05BF"], 100], 30: [["05C0", "05C1"], 200], 40: [["05C2", "05C3"], 400]}
const MIDDLE := Vector2(176, 144)
const OPPOSITE := Vector2(264, 144)
var fahl: Node3D
var fahl_ap: AnimationPlayer
var fahl_at := Vector3(176, 144, 0)
var fahl_face := PI / 2
var beaten := 0
var state := "stands"
var clock_ := 60.0
var hit := false
var shell_walls := {}

func _read_room() -> void:
	super()
	fighters.merge({29: "monsters/Knight_Teal.glb"}, true)

func _build_environment() -> void:         # the light of the houses
	super()
	for n in get_children():
		if n is WorldEnvironment:
			n.environment.ambient_light_color = Color(0.86, 0.80, 0.74)
			n.environment.ambient_light_energy = 0.55
		elif n is DirectionalLight3D: n.light_color = Color(1.0, 0.93, 0.80)

func _build_training() -> Array:
	for part in ["Floor", "WallN", "WallW", "WallS", "WallE"]:
		var n := _model(assets_base, {"file": "town_rooms/Room676_%s.glb" % part})
		if n == null: continue
		world.add_child(n)
		n.position = _at(0, 0, 0)
		if part == "Floor": continue
		var s: String = part[4]
		walls[s] = {"parts": [], "seen": 1.0, "to": {"N": Vector3(0, 0, 1), "S": Vector3(0, 0, -1), "W": Vector3(1, 0, 0), "E": Vector3(-1, 0, 0)}[s], "at": (_at(box[0], box[1], 0) if s in ["N", "W"] else _at(box[2], box[3], 0)) / CELL}
		for m in _meshes(n):
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			walls[s].parts.append(m)
	for p in data.props:
		var n := _model(assets_base, {"file": p[0]})
		if n == null: continue
		world.add_child(n)
		n.position = _at(p[1], p[2], p[3])
		n.rotation_degrees.y = float(p[4])
		n.scale = Vector3.ONE * float(p[5])
		if str(p[6]) != "" and walls.has(p[6]): walls[p[6]].parts.append_array(_meshes(n))
	fahl = _model(assets_base, {"file": "old_man/OldMan.glb"})
	world.add_child(fahl)
	fahl_ap = _find_player(fahl)
	if fahl_ap:
		for c in fahl_ap.get_animation_list(): fahl_ap.get_animation(c).loop_mode = Animation.LOOP_LINEAR
		fahl_ap.play("Stand")
	return []

func _marks_the_way() -> bool: return false
func _music_piece() -> String: return _piece_of(3)      # the music of the house goes on, as in the original
func _open_menu() -> void: pass            # g_LockPlayerActions bit 2
func _drop_bag(_at_: Vector3, _worth: int, _turn: float) -> void: pass

func _arrive_here() -> void:
	pos = Vector3(OPPOSITE.x, OPPOSITE.y, 0)
	prev_pos = pos
	facing = -PI / 2
	walk_left = 0
	dist = 17.0                              # as in the house
	target = _hero_point()
	beaten = int(OS.get_environment("LANDSTALKER_GODOT_DUEL")) if OS.get_environment("LANDSTALKER_GODOT_DUEL") != "" else 0      # test aid: so many of Fahl's fifty monsters are beaten already

func _speaker(id: String) -> String:
	return "Fahl: " if id >= "05AA" and id <= "05C8" else super(id)

func _with(id: String, number: int) -> String:
	texts[id] = {"t": str(texts.get(id, {}).get("t", "")).replace("{Number}", str(number))}
	return id

func _hurt(d: Dictionary) -> bool:
	var had := health
	var yes: bool = super(d)
	health = had                             # one hit ends the duel, it costs nothing
	_show_hearts()
	if yes and state == "fights": hit = true
	return yes

func _physics_process(dt: float) -> void:
	super(dt)
	if leaving != "" or talk_mode != "": return
	fahl.position = _at(fahl_at.x, fahl_at.y, fahl_at.z)
	fahl.rotation.y = fahl_face
	clock_ -= 1.0
	match state:
		"stands":
			fahl_face = lerp_angle(fahl_face, atan2(pos.x - fahl_at.x, pos.y - fahl_at.y), 0.15)
			if clock_ <= 0.0: _change_to(beaten)
		"fights":
			var d: Dictionary = foes[-1] if not foes.is_empty() else {}
			if hit and hurt_f < 0.0 or hit and clock_ < -400.0:
				_back_to_him(d)
				state = "lost"
				_say_then(["05C7", "05C8"], {}, func(): _go_home(0))
			elif d.is_empty() or d.act == "Gone":
				_back_to_him(d)
				beaten += 1
				print("duel: %d beaten" % beaten)
				state = "stands"
				clock_ = 45.0
				if beaten == 50: _all_fifty()
				elif PRIZES.has(beaten): _offer()

func _puff(p: Vector3) -> void:
	_play("foe_hit")
	for k in 6: impact.dust(_at(p.x + 9.0 * sin(k * 1.05), p.y + 9.0 * cos(k * 1.05), p.z + 6.0 * (k % 3)))

func _change_to(k: int) -> void:
	var e: Array = data.duel[k]
	hit = false
	fahl.visible = false
	_puff(fahl_at)
	var side := pos.x < fahl_at.x
	_add_fighter(assets_base, {"i": k, "type": int(e[0]), "x": fahl_at.x, "y": fahl_at.y, "z": fahl_at.z, "dir": 3 if side else 1, "speed": 1.0, "stats": [e[1], e[2], e[3]], "prog": [["SpecialAI", 0]], "foe": true, "fly": false, "hidden": false})
	state = "fights"
	print("duel: monster %d, type %d" % [k + 1, int(e[0])])

func _back_to_him(d: Dictionary) -> void:   # he is himself again where the monster stood
	if not d.is_empty():
		var g = _cell_top(d.pos.x, d.pos.y)
		fahl_at = Vector3(d.pos.x, d.pos.y, g if g != null else 0.0)
		foes.erase(d)
		npcs.erase(d)
		slot.erase(int(d.get("i", -1)))
		for k in ["node", "shade", "cloud", "pop"]: if d.get(k) is Node: d[k].queue_free()
	lock = {}
	fahl.visible = true
	_puff(fahl_at)

func _offer() -> void:
	var o: Array = PRIZES[beaten]
	var golds: int = o[1]
	var ask: Array = o[0].duplicate()
	for id in ask: _with(id, golds)
	state = "asks"
	_say_then(ask, {}, func(on: bool):
		if on:
			state = "stands"
			clock_ = 45.0
			return
		_say_then([_with("05B9", golds)], {}, func():
			gold = mini(9999, gold + golds)
			_play("found")
			_say_then(["05BA"], {}, func(): _go_home(golds))))
	talk_entry["yes"] = []
	talk_entry["no"] = []

func _all_fifty() -> void:
	state = "asks"
	texts["05C5"] = {"t": str(texts.get("05C5", {}).get("t", "")).replace("{Item}", "my Pawn Ticket")}
	_say_then(["05C4", "05C5"], {}, func():
		_set_flag("28.4")
		_give("pawn_ticket")
		_play("found")
		texts["found_pawn_ticket"] = {"t": "Received the Pawn Ticket!"}
		_say_then(["found_pawn_ticket"], {}, func(): _say_then(["05C6"], {}, func(): _go_home(0))))

func _go_home(golds: int) -> void:
	state = "over"
	print("duel: over after %d, %d golds" % [beaten, golds])
	var j := _pack()
	j.erase("dun")
	j.room = 676
	j.from = "dun676"
	j.again_at = [clampf(pos.x, 160.0, 290.0), pos.y, facing]
	get_tree().root.set_meta("journey", j)
	leaving = "res://room.tscn"
	get_tree().change_scene_to_file.call_deferred("res://room.tscn")
