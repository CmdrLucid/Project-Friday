extends RefCounted
# The games in the houses of Mercator (user 2026-12-27: 'dann 2 direkt dran'; what each does in the original: remake/GAPS.md, lib/areas/klein.md).  castle.gd makes one of these for its room, asks `talk` when he speaks to somebody
# and calls `step` every pass.  Speeds are those of the programs, TEMPO as everywhere (the original moves its things 60 times a second, the remake counts passes of 4 / 3).
#   672 Greenpea's ball game: 50 golds, over the counter on to a moving plate, 50 / 100 / 400; who has won 1600 is thrown out          694 / 709 the jars of the old woman: all seven on the furniture, 2 golds (3.2 3.3)
#   681 the skeleton gets a thrashing (20.3)   704 the drink that comes up through the floor (41.2): small scenes
#   664 roulette: he rides the ball, red plates win 200          665 the race: he rides behind one of four runners, 200          666 chicken toss: into the well in 30 seconds, 5 golds each, record
const TEMPO := 0.75
const Way := [Vector2(0, -1), Vector2(1, 0), Vector2(0, 1), Vector2(-1, 0)]      # as DIRS in acts.gd
const HERE := [664, 665, 666, 672, 681, 694, 704, 709]
const BANNED := 1600

var g                                     # the room (castle.gd)
var paid := false
var stage := ""                           # what the game is doing
var t := 0.0
var rng := RandomNumberGenerator.new()
var ball: Dictionary = {}
var plates: Array = []
var runners: Array = []
var hens: Array = []
var her: Dictionary = {}
var hits := 0
var mine := -1                            # the board he stands on
var rounds: Array = []                    # of the roulette: [speed, sides]
var dir := 2
var left := 0.0
var cell := Vector2i.ZERO
var road: Array = []

func setup(room) -> void:
	g = room
	rng.randomize()
	var s := OS.get_environment("LANDSTALKER_GODOT_LUCK")      # test aid: a fixed seed for the games of Mercator (games.gd)
	if s != "": rng.seed = int(s)
	if int(g.number) == 694 and str(g.journey.get("from", "")).begins_with("out"): g.journey.get("flags", {}).erase("3.3")      # whoever comes from the street finds the jars scattered again (630 .. 632: ClearFlag 3.3)
	match int(g.number):
		664: ball = g.wares.filter(func(w): return w.item == "ball")[0]
		665: _set_race()
		666: _set_hens()
		672: _set_plates()
	if not ball.is_empty(): ball.fixed = true

func _node(file: String) -> Node3D:
	var n = g._model(g._assets(), {"file": file})
	if n != null: g.world.add_child(n)
	return n

func _board() -> Node3D:                    # its model hangs below its zero
	var n := Node3D.new()
	g.world.add_child(n)
	var m = g._model(g._assets(), {"file": "thieves_things/Platform_Plank.glb"})
	if m != null:
		n.add_child(m)
		m.position.y = 8.0
	return n

func _say(id: String, number := -1) -> String:      # a message with its number filled in
	if number >= 0:
		var raw: String = g.texts.get(id, {}).get("raw", g.texts.get(id, {}).get("t", ""))
		g.texts[id] = {"t": raw.replace("{Number}", str(number)), "raw": raw}
	return id

func _pay(golds: int) -> bool:
	if int(g.journey.get("gold", 200)) < golds: return false
	g.journey.gold = int(g.journey.get("gold", 200)) - golds
	return true

func _win(golds: int) -> void:
	g.journey.gold = mini(9999, int(g.journey.get("gold", 200)) + golds)
	g._play("found")
	print("games: %d golds won in room %d" % [golds, g.number])

func _hold(on: bool) -> void:
	g.held = on
	g.walk_to = Vector2.INF
	g.vel = Vector2.ZERO

func talk(who: Dictionary) -> bool:
	if int(who.get("talk", -1)) != 0: return false
	match int(g.number):
		664: return _host(who, ["0809", "080A", "080B", "080C"], 50)
		665: return _host(who, ["0819", "081A", "081B", "081C"], 50)
		666: return _host(who, ["0813", "0814", _say("0815", int(g.journey.get("hens", 0))), "0816", "0817"], 20)
		672: return _greenpea(who)
		694: return _granny(who)
	return false

func _host(who: Dictionary, ask: Array, golds: int) -> bool:      # XS_0122: the three games of the casino
	if stage == "over":                   # ball, runners and hens are where they came to rest: she sets it all up again
		_again()
	elif paid:
		g._say_lines(["080D"], who)
		return true
	g._say_lines(ask, who, func():
		if not g.talk_yes: g._say_lines(["080F"], who)
		elif not _pay(golds): g._say_lines(["080E"], who)
		else:
			paid = true
			g._say_lines(["080D"], who), {"yes": [], "no": []})
	return true

func _again() -> void:
	stage = ""
	paid = false
	t = 0.0
	match int(g.number):
		664:
			ball.at = ball.home
			g._place_ware(ball)
		665:
			for r in runners:
				r.d.pos.x = r.x0
				r.d.prev = r.d.pos
				r.node.position = g._at(r.x0 + 16.0, r.d.pos.y, 0.0)
		666:
			for h in hens: _hen_home(h)

func _result(golds: int) -> void:
	stage = "over"
	paid = false
	_hold(false)
	var who: Dictionary = g.npcs[0]
	if golds <= 0: g._say_lines(["0812"], who)
	else: g._say_lines(["0810"], who, func():
		_win(golds)
		g._say_lines(["0811"], who))

func stands_on(p: Vector2, z: float, from: Vector2) -> Variant:      # the boards of the race: their top, null = none here, -1 = they are in the way
	for r in runners:
		var c := Vector2(r.d.pos.x + 16.0, r.d.pos.y)
		if absf(p.x - c.x) > 14.0 or absf(p.y - c.y) > 14.0: continue
		if z >= BOARD - 0.5: return BOARD
		if absf(from.x - c.x) > 14.0 or absf(from.y - c.y) > 14.0: return -1.0
	return null

func step() -> void:
	match int(g.number):
		664: _roulette()
		665: _race()
		666: _toss()
		672: _throwing()
		709: _jars()
		681: _thrashing()
		704: _served()

func clock() -> Array: return [stage, t]

# ---- 672: Greenpea ------------------------------------------------------------------------------------------------------------------------------------------------
const PRIZE := [50, 100, 400]
func _set_plates() -> void:
	ball = g.wares.filter(func(w): return w.item == "ball")[0]
	for q in [[72, 168, 24, 1.0, 48, 32], [72, 104, 24, 2.0, 48, 32], [72, 136, 0, 4.0, 48, 32]]:      # the program counts passes: 48 x 1, 24 x 2, 12 x 4 = always 48 along and 32 across
		var n := _board()
		var w := {"item": "plate", "node": n, "size": 1.0, "high": 8.0, "fixed": true, "solid": false, "home": Vector3(q[0], q[1], q[2]), "at": Vector3(q[0], q[1], q[2]), "home_turn": 0.0, "turn": 0.0, "act": "lies", "f": 0.0, "speed": q[3], "legs": [q[4], q[5]], "leg": 0, "done": 0.0}
		plates.append(w)
		g.wares.append(w)
		g._place_ware(w)

func _greenpea(who: Dictionary) -> bool:
	if int(g.journey.get("greenpea", 0)) >= BANNED:
		g._say_lines(["05D6"] if stage == "out" else ["05D5"], who)
		stage = "out"
		return true
	if paid or stage == "over":
		g._say_lines(["0352", "0353"], who)
		return true
	g._say_lines(["05C9", _say("05CA", 50)], who, func():
		if not g.talk_yes: g._say_lines(["05CD"], who)
		elif not _pay(50): g._say_lines(["05CC"], who)
		else: g._say_lines(["05CB"], who, func():
			paid = true
			ball.fixed = false
			g._say_lines(["05CE", "05CF", "05D0", "05D1"] if g.talk_yes else ["05D2"], who), {"yes": [], "no": []}), {"yes": [], "no": []})
	return true

func _throwing() -> void:
	for p in plates:
		var go: float = p.speed * TEMPO
		var on: bool = ball.act == "lies" and absf(ball.at.z - p.at.z - 8.0) < 1.0 and g._covers(p, ball.at.x, ball.at.y)
		while go > 0.0:
			var way: Vector2 = Way[[1, 0, 3, 2][p.leg]]
			var part := minf(go, float(p.legs[p.leg % 2]) - p.done)
			p.at += Vector3(way.x, way.y, 0) * part
			if on: ball.at += Vector3(way.x, way.y, 0) * part
			p.done += part
			go -= part
			if p.done >= float(p.legs[p.leg % 2]) - 0.001:
				p.done = 0.0
				p.leg = (p.leg + 1) % 4
		g._place_ware(p)
		if on: g._place_ware(ball)
	if not paid or ball.act != "lies" or g.talk_mode != "": return
	var under := -1
	for i in 3: if absf(ball.at.z - plates[i].at.z - 8.0) < 1.0 and g._covers(plates[i], ball.at.x, ball.at.y): under = i
	var lost: bool = under < 0 and ball.at.x < 152.0 and ball.at.z < 4.0
	t = t + 1.0 if under >= 0 or lost else 0.0
	if t < 27.0: return
	t = 0.0
	paid = false
	stage = "over"
	ball.fixed = true
	if lost: g._say_lines(["05D4"], g.npcs[0])
	else:
		g.journey.greenpea = int(g.journey.get("greenpea", 0)) + PRIZE[under]
		_win(PRIZE[under])
		g._say_lines([_say("05D3", PRIZE[under])], g.npcs[0])

# ---- 694 / 709: the jars ------------------------------------------------------------------------------------------------------------------------------------------
const SHELVES := [Vector2i(21, 15), Vector2i(22, 15), Vector2i(23, 15), Vector2i(24, 15), Vector2i(16, 20), Vector2i(17, 20), Vector2i(24, 23)]      # floor type $0E: bookcase, chest of drawers, stool
func _granny(who: Dictionary) -> bool:    # CS_00D0
	if g._flag("3.3"): g._say_lines(["05DE", "05DF"], who)
	elif g._flag("3.2"): g._say_lines(["05E0"], who)
	else: g._say_lines(["05D7", "05D8"], who, func():
		if g.talk_yes:
			g._set_flag("3.2")
			g._say_lines(["05D9", "05DA"], who)
		else: g._say_lines(["05DB"], who), {"yes": [], "no": []})
	return true

func _jars() -> void:
	if stage == "" and g._flag("3.2") and not g._flag("3.3"):
		var pots: Array = g.wares.filter(func(w): return w.item == "vase")
		if pots.size() < 7 or not pots.all(func(w): return w.act == "lies" and Vector2i(floori(w.at.x / 16.0), floori(w.at.y / 16.0)) in SHELVES and absf(w.at.z - float(g._floor_under(w.at.x, w.at.y))) < 1.0): return      # TA_22: every one lies on such a cell, none on another
		if not g.grounded or g.walk_left > 0: return
		_hold(true)
		stage = "comes"
		t = 0.0
		her = {"node": _node("townsfolk/Old_Woman.glb"), "pos": Vector3(280, 264, -16), "prev": Vector3(280, 264, -16), "home": Vector3(280, 264, 0), "face": -PI / 2, "mode": "game", "clip": "Stand", "talk": -1, "talking": false,
			"speed": 1.0, "target": Vector3.ZERO, "wait": 0, "rng": rng, "height": 28.0, "kind": "person", "lie": false}
		her.ap = g._find_player(her.node)
		if her.ap:
			for c in her.ap.get_animation_list(): her.ap.get_animation(c).loop_mode = Animation.LOOP_LINEAR
			her.ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_PHYSICS
		g.npcs.append(her)
		road = [Vector2(264, 264), Vector2(264, 296)]
		g._play("secret")
	elif stage == "comes":
		t += 1.0
		her.prev = her.pos
		her.pos.z = minf(0.0, her.pos.z + 0.5)
		var goal: Vector2 = road[0] if not road.is_empty() else Vector2(g.pos.x, g.pos.y)
		var to := goal - Vector2(her.pos.x, her.pos.y)
		if to.length() > (1.0 if not road.is_empty() else 22.0) and t < 600.0:
			var st := to.normalized() * minf(TEMPO, to.length())
			her.pos += Vector3(st.x, st.y, 0)
			her.face = atan2(st.x, st.y)
			_clip(her, "Walk")
		elif not road.is_empty(): road.pop_front()
		else:
			stage = "thanks"
			_clip(her, "Stand")
			g.facing = atan2(her.pos.x - g.pos.x, her.pos.y - g.pos.y)
			g._say_lines(["05DC"], her, func():
				_win(2)
				g._say_lines(["05DD"], her, func():
					g._set_flag("3.3")
					_hold(false)))

func _clip(d: Dictionary, what: String) -> void:
	if d.ap == null or d.clip == what or not d.ap.has_animation(what): return
	d.clip = what
	d.ap.play(what, 0.2)

# ---- 664: the ball that rolls round the pool -----------------------------------------------------------------------------------------------------------------------
func _roulette() -> void:
	if not paid and stage == "": return
	if stage == "" and g.grounded and absf(g.pos.z - ball.at.z - 16.0) < 2.0 and Vector2(g.pos.x - ball.at.x, g.pos.y - ball.at.y).length() < 11.0:
		_hold(true)
		stage = "wait"
		t = 40.0
		dir = 2
		rounds = [[1.0, 1], [8.0, rng.randi_range(10, 13)], [4.0, rng.randi_range(2, 4)], [2.0, rng.randi_range(1, 2)], [1.0, -rng.randi_range(1, 8)]]      # sides of the ring at that speed (CSA_012E .. 0130); the last: single cells (0131)
	elif stage == "wait":
		t -= 1.0
		if t <= 0.0: stage = "rolls"
	elif stage == "rolls":
		var go: float = rounds[0][0] * TEMPO
		while go > 0.0 and stage == "rolls":
			var way: Vector2 = Way[dir]
			if left <= 0.0:
				if rounds[0][1] < 0: left = 16.0 * -float(rounds[0][1])
				else: left = _to_corner(way)
			var part := minf(go, left)
			ball.at += Vector3(way.x, way.y, 0) * part
			ball.node.rotate(Vector3(way.y, 0, -way.x).normalized(), part / 8.0)
			left -= part
			go -= part
			if left > 0.001: continue
			left = 0.0
			ball.at = Vector3(roundf((ball.at.x - 8.0) / 16.0) * 16.0 + 8.0, roundf((ball.at.y - 8.0) / 16.0) * 16.0 + 8.0, ball.at.z)
			dir = (dir + 1) % 4
			rounds[0][1] = 0 if rounds[0][1] < 0 else rounds[0][1] - 1
			if rounds[0][1] == 0:
				if rounds[0][0] == 1.0 and rounds.size() == 5:
					stage = "wait"
					t = 60.0
				rounds.pop_front()
				if rounds.is_empty():
					stage = "stops"
					t = 40.0
		ball.node.position = g._at(ball.at.x, ball.at.y, ball.at.z)
		var c := Vector2i(floori(ball.at.x / 16.0), floori(ball.at.y / 16.0))
		if c != cell: g._play("switch")
		cell = c
	elif stage == "stops":
		t -= 1.0
		if t <= 0.0:
			var red: bool = cell.x in [2, 6, 10] and cell.y in [4, 8, 12]
			print("games: the ball stops at %s, red %s" % [cell, red])
			_result(200 if red else 0)
			return
	if stage in ["wait", "rolls", "stops"]:
		g.pos = Vector3(ball.at.x, ball.at.y, ball.at.z + 16.0)
		if stage == "wait": g.prev_pos = g.pos

func _to_corner(way: Vector2) -> float:   # the ring: cells 2 .. 10, 4 .. 12
	if way.x != 0.0: return absf((168.0 if way.x > 0 else 40.0) - ball.at.x)
	return absf((200.0 if way.y > 0 else 72.0) - ball.at.y)

# ---- 665: the race ------------------------------------------------------------------------------------------------------------------------------------------------
const BOARD := 8.0
const GOAL := 47.9                        # TA_76: the first one in cell 2
func _set_race() -> void:
	for i in range(1, g.npcs.size()):
		var d: Dictionary = g.npcs[i]
		d.mode = "game"
		d.pos.z = 0.0
		var n := _board()
		n.position = g._at(d.pos.x + 16.0, d.pos.y, 0.0)
		runners.append({"d": d, "node": n, "x0": d.pos.x, "left": 0.0, "speed": 1.0})

func _race() -> void:
	for r in runners:
		r.d.prev = r.d.pos
	if stage == "" and paid and g.grounded and g.pos.z >= BOARD - 0.5:
		for i in runners.size(): if absf(g.pos.x - runners[i].d.pos.x - 16.0) < 9.0 and absf(g.pos.y - runners[i].d.pos.y) < 9.0: mine = i
		if mine >= 0:
			_hold(true)
			stage = "ready"
			t = 80.0
			g.facing = -PI / 2
	elif stage == "ready":
		t -= 1.0
		if t <= 0.0:
			stage = "runs"
			g._play("gate")
			for r in runners: r.left = 0.0
	elif stage == "runs":
		t += 1.0
		var first := -1
		for i in runners.size():
			var r: Dictionary = runners[i]
			if r.left <= 0.0:                # CSA_0136: again and again a speed for 1 .. 8 steps
				var k := rng.randi_range(0, 99)
				r.speed = 8.0 if k < 2 else 2.0 if k < 30 else 1.0
				r.left = float(rng.randi_range(1, 8))
			r.left -= 1.0
			r.d.pos.x = maxf(40.0, r.d.pos.x - r.speed * TEMPO)
			r.node.position = g._at(r.d.pos.x + 16.0, r.d.pos.y, 0.0)
			_clip(r.d, "Walk")
			if r.d.ap: r.d.ap.speed_scale = 1.0 + 0.6 * (r.speed - 1.0)
			if r.d.pos.x < GOAL and (first < 0 or r.d.pos.x < runners[first].d.pos.x): first = i
		if first >= 0:
			print("games: runner %d is first, he rides %d" % [first, mine])
			for r in runners:
				_clip(r.d, "Stand")
				if r.d.ap: r.d.ap.speed_scale = 1.0
			g.pos.x = runners[mine].d.pos.x + 16.0
			var won := first == mine
			mine = -1
			_result(200 if won else 0)
			return
	if mine >= 0 and stage in ["ready", "runs"]: g.pos = Vector3(runners[mine].d.pos.x + 16.0, runners[mine].d.pos.y, BOARD)

# ---- 666: hens into the well --------------------------------------------------------------------------------------------------------------------------------------
const TIME := 2400.0                      # 9 x 200 passes of the original
const DOOR := Vector2(600, 640)           # the opening in the wall they come out of
func _set_hens() -> void:
	for q in [[616, 1.0], [584, 1.0], [520, 2.0], [488, 2.0], [456, 2.0], [152, 8.0]]:      # where they start on the ledge behind the wall, how fast they come
		var n := _node("massan_animals/Chicken.glb")
		var w := {"item": "chicken", "node": n, "size": 1.0, "high": 12.0, "solid": true, "home": Vector3(600, q[0], 32), "at": Vector3(600, q[0], 32), "home_turn": 0.0, "turn": 0.0, "act": "lies", "f": 0.0, "speed": q[1], "in": false, "way": 2}
		w.ap = g._find_player(n)
		if w.ap: for c in w.ap.get_animation_list(): w.ap.get_animation(c).loop_mode = Animation.LOOP_LINEAR
		w.clip = ""
		hens.append(w)
		g.wares.append(w)
		_hen_home(w)

func _hen_home(h: Dictionary) -> void:
	h.at = h.home
	h.way = 2
	h.act = "lies"
	h.in = false
	h.fixed = true
	h.node.visible = false
	g._place_ware(h)

func _toss() -> void:
	if stage == "" and paid and g.grounded and Vector2i(floori(g.pos.x / 16.0), floori(g.pos.y / 16.0)) == Vector2i(42, 40):
		_hold(true)
		stage = "ready"
		t = 60.0
		return
	if stage == "ready":
		t -= 1.0
		if t <= 0.0:
			stage = "runs"
			t = TIME
			hits = 0
			g._play("gate")
			_hold(false)
		return
	if stage == "runs":
		t -= 1.0
		if t <= 0.0 and g.grounded and g.load_act in ["", "hold"]:
			g._play("secret")
			stage = "over"
			_hold(true)
			if hits > int(g.journey.get("hens", 0)):
				g.journey.hens = hits
				g._say_lines([_say("0818", hits)], g.npcs[0], _pays)
			else: _pays()
	if stage in ["runs", "over"]: for h in hens: _hen(h)

func _pays() -> void:
	print("games: %d hens in the well" % hits)
	_result(hits * 5)

func _hen(h: Dictionary) -> void:
	if h.act != "lies": return
	if not h.in and h.at.y < 648.0 and h.at.x == 600.0:      # still behind the wall
		if stage != "runs": return
		h.at.y += h.speed * TEMPO
		h.at.z = 32.0
		h.node.visible = h.at.y > 632.0
		if h.at.y >= 648.0:
			h.in = true
			h.fixed = false
		g._place_ware(h)
		return
	var c := Vector2i(floori(h.at.x / 16.0), floori(h.at.y / 16.0))
	if c.x in [31, 32] and c.y in [41, 42] and h.at.z < -20.0:
		if stage == "runs":               # CSA_0157: it counts and comes again
			hits += 1
			g._play("secret")
			print("games: hen %d" % hits)
			_hen_home(h)
		return
	var low = g._floor_under(h.at.x, h.at.y)
	if low != null and h.at.z > low + 0.2:      # down from the ledge
		h.at.z = maxf(low, h.at.z - 2.5)
	var way: Vector2 = Way[h.way]
	var n := Vector2(h.at.x, h.at.y) + way * minf(h.speed, 4.0) * TEMPO
	if _hen_free(h, n): h.at = Vector3(n.x, n.y, h.at.z)
	else:
		h.way = rng.randi_range(0, 3)
		if rng.randf() < 0.25: g._play("talk_hen")
	h.turn = lerp_angle(h.turn, atan2(way.x, way.y), 0.3)
	if h.ap and h.clip != "Walk" and h.ap.has_animation("Walk"):
		h.clip = "Walk"
		h.ap.play("Walk")
	g._place_ware(h)

func _hen_free(h: Dictionary, n: Vector2) -> bool:
	for o in [Vector2(-7, -7), Vector2(7, -7), Vector2(-7, 7), Vector2(7, 7)]:
		var f = g._floor_under(n.x + o.x, n.y + o.y)
		if f == null or f < h.at.z - 20.0: return false      # none falls into the well by itself
		var here = g._floor_under(h.at.x + o.x, h.at.y + o.y)
		if f > h.at.z + 0.5 and not (here != null and here > h.at.z + 0.5): return false      # come down with an edge over the rim: out of it she may
	if absf(n.x - g.pos.x) < 14.0 and absf(n.y - g.pos.y) < 14.0 and g.pos.z < h.at.z + 11.0 and g.pos.z > h.at.z - 20.0: return false      # on top of her he stands in nobody's way
	for w in g.wares: if not is_same(w, h) and w.act == "lies" and w.get("in", true) and absf(w.at.x - n.x) < 14.0 and absf(w.at.y - n.y) < 14.0 and absf(w.at.z - h.at.z) < 12.0 and Vector2(w.at.x - n.x, w.at.y - n.y).length() < Vector2(w.at.x - h.at.x, w.at.y - h.at.y).length(): return false
	return true

# ---- small scenes ------------------------------------------------------------------------------------------------------------------------------------------------------
func _person(file: String, p: Vector3, face: float, high: float) -> Dictionary:
	var d := {"node": _node(file), "pos": p, "prev": p, "home": p, "face": face, "mode": "game", "clip": "Stand", "talk": -1, "talking": false, "speed": 1.0, "target": p, "wait": 0, "rng": rng, "height": high, "kind": "person", "lie": false}
	d.ap = g._find_player(d.node)
	if d.ap:
		for c in d.ap.get_animation_list(): d.ap.get_animation(c).loop_mode = Animation.LOOP_LINEAR
		d.ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_PHYSICS
		if d.ap.has_animation("Stand"): d.ap.play("Stand")
	g.npcs.append(d)
	return d

var dexter: Dictionary = {}
func _thrashing() -> void:                # 681: he runs up to it, three blows, three leaps for joy
	if stage == "" and not g._flag("20.3") and g.walk_left == 0 and g.grounded and g.talk_mode == "" and g.pos.y < 224.0:
		for d in g.npcs: if d.talk == 5: dexter = d
		if dexter.is_empty(): return
		stage = "goes"
		dexter.mode = "game"
		t = 0.0
		_hold(true)
	elif stage == "goes":
		dexter.prev = dexter.pos
		dexter.pos.x -= TEMPO
		dexter.face = -PI / 2
		t += TEMPO
		_clip(dexter, "Walk")
		if t < 16.0: return
		_clip(dexter, "Stand")
		stage = "says"
		g._say_lines(["065F", "0660"], dexter, func():
			stage = "hits"
			t = 0.0)
	elif stage == "hits":
		if int(t) % 24 == 0: g._play("foe_hit" if g.sfx.has("foe_hit") else "sword")
		var u := fmod(t, 24.0) / 24.0
		dexter.prev = dexter.pos
		dexter.pos.x = dexter.home.x - 16.0 - 9.0 * sin(PI * minf(1.0, u * 2.0))
		t += 1.0
		if t < 72.0: return
		dexter.pos.x = dexter.home.x - 16.0
		stage = "says"
		g._say_lines(["0661"], dexter, func():
			stage = "leaps"
			t = 0.0)
	elif stage == "leaps":
		if int(t) % 40 == 0: g._play("jump")
		dexter.prev = dexter.pos
		dexter.pos.z = dexter.home.z + 14.0 * maxf(0.0, sin(PI * fmod(t, 40.0) / 26.0) if fmod(t, 40.0) < 26.0 else 0.0)
		t += 1.0
		if t < 120.0: return
		dexter.pos.z = dexter.home.z
		dexter.mode = "stand"
		g._set_flag("20.3")
		stage = "done"
		_hold(false)

var keeper: Dictionary = {}
func serves() -> void:                    # 704: the keeper himself comes up out of the floor with the glass (the hatch is drawn as floor there)
	keeper = _person("castle_folk/Shopkeeper.glb", Vector3(328, 296, -40), 0.0, 33.0)
	stage = "comes"
	t = 60.0
	_hold(true)

func _served() -> void:
	if keeper.is_empty(): return
	keeper.prev = keeper.pos
	keeper.face = atan2(g.pos.x - keeper.pos.x, g.pos.y - keeper.pos.y)
	if stage == "comes":
		t -= 1.0
		if t > 0.0: return
		if t == 0.0: g._scene_song("12")
		keeper.pos.z = minf(0.0, keeper.pos.z + TEMPO)
		if keeper.pos.z >= 0.0:
			stage = "says"
			g._say_lines(["0806"], keeper, func(): stage = "goes")
	elif stage == "goes":
		keeper.pos.z -= TEMPO
		if keeper.pos.z <= -40.0:
			g.npcs.erase(keeper)
			keeper.node.queue_free()
			keeper = {}
			stage = ""
			_hold(false)
