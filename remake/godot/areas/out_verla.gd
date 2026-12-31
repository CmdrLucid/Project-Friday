extends "res://areas/out_ost.gd"
# Outdoors, area VERLA (2026-12-26; facts, flags and open points: remake/lib/areas/verla.md): the voyage from Mercator, the town under the soldiers and freed (711 / 712), the shore (474 467 543), the way to the mines (468 .. 470),
# the mountains behind Mir's tower (459 461 463).  Who stands where and what he does comes from the ROM (rooms/story.json, tools/story_rooms.py); here are the versions, the places that start something (TA_61) and the scenes
# (CSA_00D1 .. CSA_00D6, CSA_00DF of dialogueactions.asm).
#   641  the sailor before the pier (644, once the lighthouse is lit again: 38.1) asks whether he wants to come along: yes = 27.1 and 43.4, he makes room.  Before that nobody gets on to the pier
#   493  the ship: before 38.1 nobody is on board, then the sailor at the bow (494) sails when spoken to: map with the first half of the dots, 40.4, the ship at sea (497), the other half, the pier of Verla (495), then 543 without the ship.
#        From 40.4 on the pier of Mercator is empty (496)
#   711  the soldiers have the town: at the crossing three white knights attack him (condition 97), all beaten = 38.3.  Nobody else is about.  Freed (40.0, Marley beaten in the mines) = 712: three people, the Thunder Sword in the well
const Isle := preload("res://island.gd")
const TOWNS := {493: [[496, "40.4"], [494, "38.1"]], 711: [[712, "40.0"]]}      # table $00A3D8, latest first
const SHIPS := [495, 497]                 # rooms of the voyage only, no part of the land
const WHITE_KNIGHT_ := 30
func _chapter(n: int) -> int:
	for v in TOWNS.get(n, []): if _flag(v[1]) and not _story_of(v[0]).is_empty(): return v[0]
	return super(n)
func _all_played(n: int) -> bool: return TOWNS.has(n) or n in SHIPS or super(n)

# ---- the room as the story has it -----------------------------------------------------------------------------------------
func _ship_gone() -> bool: return _flag("40.4")
func _state_of(n: int) -> bool: return not _ship_gone() if n == 493 else not _flag("40.0") if n == 459 else super(n)
func _items_of(k: int) -> Array:
	var list: Array = super(k)
	if k == 459 and _flag("40.0"): return list.filter(func(i): return not str(i[0]).contains("Landslide_Rock"))      # the tunnel to Verla is open
	return list.filter(func(i): return not str(i[0]).contains("Ship.glb") and not str(i[0]).contains("Dock_Crate")) if k == 493 and _ship_gone() else list
func _cells_of(n: int, d: Dictionary) -> Dictionary:
	var c: Dictionary = super(n, d)
	if n == 493 and _ship_gone():
		for k: Vector2i in c.keys(): if k.x < 32 or k.y > 28: c.erase(k)
		for y in [27, 28]: c[Vector2i(32, y)] = [0.0, false]
	return c

# On the way between two rooms its middle alone is the border: the land gives the strip of way to one of the two rooms (tools/landscape.py), so that room began before the middle and he was counted there, back and there again
const LAND := [459, 461, 463, 467, 474, 468, 469, 470, 528, 529, 530, 531, 711, 543]
func _over_the_border() -> int:
	var to: int = super()
	if to == 0 or not (number in LAND and to in LAND): return to
	for e in data.exits:
		if int(e.to) != to: continue
		var way := Vector2(e.dir[0], e.dir[1])
		var by := Vector2(pos.x - e.at[0], pos.y - e.at[1])
		if by.dot(way) > -8.0 and absf(by.dot(way.orthogonal())) < maxf(minf(e.zone[2], e.zone[3]) / 2.0, 24.0) + 20.0: return 0
	return to

func _arrive_here() -> void:
	if number == 461 and str(journey.get("from", "")) == "dun462" and not journey.has("at"):      # up the ladder out of the fairies' cave: one cell of room beside the hole, the wood begins right behind it
		_arrive(Vector2(456, 521), Vector2(1, 0), 10)
		return
	super()

func _add_people(base: String) -> void:
	for f in folk.get(number, []).filter(func(f): return f.foe and int(f.k) >= 500): _let_go(f)      # knights he ran away from: they come again from the beginning
	if folk.has(number): folk[number] = folk[number].filter(func(f): return not (f.foe and int(f.k) >= 500))
	super(base)

func _add_person(base: String, e: Dictionary) -> void:
	if number == 711 and int(e.type) == WHITE_KNIGHT_:
		_add_knight(base, e)
		return
	if number == 641 and int(e.type) == 121 and int(e.talk) == 12:      # before the pier: he steps aside so far that there is room for him (there 8 units, here 16)
		e = e.duplicate(true)
		for c in e.prog: if c[0] == "MoveRelative": c[1] = 8
	super(base, e)

func _story_thing(base: String, t: Dictionary) -> void:      # the knights are no "people": since the things of the land have programs too (out_ost.gd) they were passed over, nobody attacked and 38.3 was never set (2026-12-31)
	if number == 711 and int(t.type) == WHITE_KNIGHT_: _add_knight(base, t)
	else: super(base, t)

# They come out of the houses only once (user 2026-12-31: 'im Original tun sie das nur einmal', here they came again after every house he went into):
# once they are out they stand outside at the end of their walk, ready to fight, every time he comes back, until all three are beaten (38.3).  Kept while the game runs.
static var knights_out := false
func _walked_out(e: Dictionary) -> Array:      # where his program leaves him: [place, way]
	var p := Vector3(float(e.x), float(e.y), float(e.get("z", 0.0)))
	var way := int(e.dir)
	for c in e.prog:
		match c[0]:
			"MoveToXY": p = Vector3((float(c[1]) - 12.0) * 16.0 + 8.0, (float(c[2]) - 12.0) * 16.0 + 8.0, p.z)
			"MoveToZ": p.z = float(c[1])
			"MoveNoClip", "MoveRelative": p += Vector3(DIRS[way].x, DIRS[way].y, 0.0) * float(c[1])
			"TurnNEImm", "TurnNE": way = 0
			"TurnSEImm", "TurnSE": way = 1
			"TurnSWImm", "TurnSW": way = 2
			"TurnNWImm", "TurnNW": way = 3
			"MakeHostile": break
	return [p, way]

func _add_knight(base: String, e: Dictionary) -> void:      # a fighter with a program of his own until it makes him hostile; till then he waits deep below, his program puts him where he comes from
	if _flag("38.3"): return      # all three beaten: none of them comes again (user 2026-12-31; the room's hide list named only the first, two came back)
	if knights_out:
		var end := _walked_out(e)
		var at: Vector3 = end[0]
		var was := foes.size()
		_new_other(base, ["monsters/Knight_White.glb", WHITE_KNIGHT_, at.x, at.y, at.z, 0.0, e.stats[0], e.stats[1], e.stats[2]], at)
		if foes.size() == was: return
		var k: Dictionary = foes[-1]
		k.merge({"i": int(e.i), "k": 500 + int(e.i), "dir_nr": int(end[1]), "speed": float(e.speed), "half": 8.0, "tall": 34.0, "floor": at.z, "calm": false, "script": [], "pc": 0, "left": -1.0}, true)
		k.face = atan2(DIRS[k.dir_nr].x, DIRS[k.dir_nr].y)
		if k.has("cloud"): k.cloud.t = 999.0
		slot[k.i] = k
		return
	var before := foes.size()
	_new_other(base, ["monsters/Knight_White.glb", WHITE_KNIGHT_, e.x, e.y, 0.0, 0.0, e.stats[0], e.stats[1], e.stats[2]], Vector3(e.x, e.y, -600.0))
	if foes.size() == before: return
	var d: Dictionary = foes[-1]
	d.merge({"i": int(e.i), "k": 500 + int(e.i), "dir_nr": int(e.dir), "speed": float(e.speed), "half": 8.0, "tall": 34.0, "floor": -600.0, "rel": 0.0, "calm": true, "script": e.prog, "pc": 0, "left": -1.0}, true)
	if d.has("cloud"): d.cloud.t = 999.0
	slot[d.i] = d

func _down(d: Dictionary) -> bool: return d.has("script") and not d.script.is_empty() or super(d)
func _move_foe(d: Dictionary, to: Vector2) -> void:
	if not d.has("script") or d.script.is_empty():
		super(d, to)
		return
	var was: Vector3 = d.pos
	_run(d)
	var g = _cell_top(d.pos.x, d.pos.y)
	if d.pos.z > -300.0 and g != null: d.pos.z = g if absf(g - d.pos.z) < 4.0 or was.z < -300.0 else d.pos.z + clampf(g - d.pos.z, -4.0, 4.0)      # down the stairs
	d.floor = d.pos.z
	if was.z < -300.0: d.prev = d.pos
	if not d.has("script"):
		d.script = []
		d.calm = false
		d.k = 500 + int(d.i)
		if number == 711: knights_out = true
	elif Vector2(d.pos.x - was.x, d.pos.y - was.y).length() > 0.05:
		d.act = "Walk"
		d.walk_f += 1.0
	elif d.act == "Walk": d.act = "Stand"

# ---- the places -----------------------------------------------------------------------------------------------------------
func _condition(n: int, d: Dictionary) -> bool:
	if n == 97:                               # TA_61: at the crossing, at the top of the steps from the shore
		var c := Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))
		return number == 711 and c.x in [20, 21] and c.y == 28 and grounded and walk_left == 0 and leaving == "" and talk_mode == ""
	return super(n, d)

# ---- the scenes -----------------------------------------------------------------------------------------------------------
func _next_message() -> void:
	var said := talk_entry
	var who := talk_npc
	super()
	if talk_mode != "": return
	for a in said.get("act", []):              # a talk that has no line of its own, only a scene
		if int(a) in [209, 210, 223]: _scene(int(a), who)

func _tells(lines: Array, d: Dictionary, then := Callable(), more := {}) -> void: call("_lines", lines, d, then, more)      # mercator.gd
var her_t := -1                           # 712: until Friday has shot out of the pack
var her := {}
func _scene(n: int, d: Dictionary) -> void:
	match n:
		209:
			if cos(facing) < -0.7 and pos.y > d.pos.y: _tells(["074B"], d)      # he comes from the ship already
			else: _tells(["0748", "0749"], d, func():
				if talk_yes:
					_set_flag("27.1")
					_put_flag(43, 4, true), {"yes": ["074A"], "no": ["074C"]})
		210: _tells(["0744"], d, func():
				_scene_song("12")
				_sail(1))
		211: _sail(2)
		213: _tells(["0745", "0746"], d)
		214: _tells(["0747"], d, func(): _carried(543, Vector3(536, 456, -PI / 2)))
		212:                                  # one comes out of the house beside the way
			for h in data.get("houses", []): if int(h.room) == 713: doors.open(h)
			_play("gate")
			_tells(["074F"], {})
		223: _tells(["0761"], d, func():
				her = d
				her_t = 0
				held = true
				friday_out = true
				friday_t = 0
				_call_friday())
		_: super(n, d)

func _playback(n: int) -> void:
	if number == 495 and n == 45: walk_to = Vector2(536, 456)      # over the rail on to the pier
	else: super(n)

# ---- the voyage (DisplayIslandMap 0 and 1) ----------------------------------------------------------------------------------
var isle = null
var isle_part := 0
var land_at := []                         # where he is after it: x, y, how he stands
func _sail(part: int) -> void:
	held = true
	isle_part = part
	var over := CanvasLayer.new()
	over.layer = 90
	var black := ColorRect.new()
	black.color = Color(0, 0, 0, 0)
	black.set_anchors_preset(Control.PRESET_FULL_RECT)
	over.add_child(black)
	isle = Isle.new()
	over.add_child(isle)
	add_child(over)
	isle.voyage(part)
	isle.set_meta("black", black)
	print("story: the voyage, part %d" % part)

func _carried(to: int, at: Vector3) -> void:
	land_at = [at.x, at.y, at.z]
	to_out = to
	held = true
	_leave(scene_file_path, Vector2.ZERO)
	walk_left = 0

func _scene_clock() -> Array: return super() + [isle.f if isle != null else 0, her_t]      # the map counts by itself: the scene does not stand still

func _leave(scene: String, dir: Vector2) -> void:      # the golden knight has the house 722 until he is beaten (38.4)
	if to_room == 722 and not _flag("38.4") and not _flag("40.0") and _dun_built(722):
		to_room = 0
		to_dun = 722
		scene = Areas.scene(722)
	super(scene, dir)

func _leave_sound() -> String: return "" if land_at.size() > 0 else super()
func _pack() -> Dictionary:
	var j := super()
	if land_at.size() > 0: j.at = land_at
	return j

var twinkle_t := 0
func _update_npcs() -> void:
	super()
	if number == 461 and not _flag("56.3") and talk_mode == "" and leaving == "" and walk_left == 0 and grounded:      # CSA_0149: Friday knows the wood, her home is near
		twinkle_t += 1
		if twinkle_t > 70:
			_set_flag("56.3")
			_tells(["0849"], {})
	if her_t >= 0 and talk_mode == "":
		her_t += 1
		if her_t > 50:
			her_t = -1
			held = false
			_tells(["0762"], her)

func _physics_process(dt: float) -> void:
	super(dt)
	if isle == null or leaving != "": return
	isle.step(false)
	isle.get_meta("black").color.a = minf(1.0, float(isle.f) / 28.0)
	if not isle.done: return
	if isle_part == 1:
		_set_flag("40.4")
		_carried(497, Vector3(440, 392, 0.0))
	else: _carried(495, Vector3(424, 552, 0.0))
	if veil: veil.color.a = 1.0

# ---- the second music of the land since the voyage (LoadRoomMusic $0029E8) ------------------------------------------------------
static var second := -1                   # is that piece there (tools/game_music.py, ONLY=18)
func _piece_of(byte: int) -> String:
	if byte & 31 == 2 and _flag("40.4"):
		if second < 0: second = 1 if FileAccess.file_exists(preload("res://where.gd").assets().path_join("music/18.wav")) else 0
		if second == 1: return "18"
	return super(byte)
