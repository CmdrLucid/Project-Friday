extends "res://areas/nole.gd"
# KING NOLE'S LABYRINTH (355 .. 423; facts, flags and state: remake/lib/areas/labyrinth.md, rooms: remake/lib/areas/labyrinth.py, stone: remake/lib/labyrinthkit.py).
# Here: ice that carries him off (HandleIceNE .. NW $0065A0), dark rooms and the Lantern (LightableRooms $008800), the logs that become rafts (ItemUseLogs $008A4A), conditions 119 .. 134, things that lie about, the kinds of enemies that only live here.
const ICE := {0x2A: Vector2(0, -1), 0x2B: Vector2(1, 0), 0x2C: Vector2(0, 1), 0x2D: Vector2(-1, 0)}
const RAFT_AT := {406: [Vector2i(32, 34), 104.0, "43.0"], 409: [Vector2i(8, 5), 56.0, "43.1"]}      # corner of the two by two cells where the logs are laid down (RAM cells minus 12)
var lamp_k := 1.0                      # 0 = dark, 1 = lit
var lamp_was: Array = []

func _init() -> void:
	super()
	fighters.merge({144: "monsters/Bone_Heap.glb", 145: "monsters/Bone_Heap.glb", 6: "orc", 25: "monsters/Ninja_Violet.glb", 37: "monsters/Mummy_Red.glb", 43: "monsters/Skeleton_Green.glb", 130: "slime", 131: "slime", 151: "monsters/Spectre_Purple.glb"}, true)
	forms.merge({113: "thieves_things/Platform_Plank", 114: "shrine_movers/Platform_Earth", 17: "massan_furniture/Jar", 75: "massan_square/Sacred_Tree"}, true)
	LIES_MORE.merge({196: ["gaia_sword", "labyrinth_items/Gaia_Sword.glb", "Found the Gaia Sword.", 1.0], 198: ["iron_boots", "labyrinth_items/Iron_Boots.glb", "Found the Iron Boots. Put on, they carry Nigel over spikes unharmed.", 1.0],
		200: ["spike_boots", "labyrinth_items/Spike_Boots.glb", "Found the Spike Boots. Put on, they do not slip on ice.", 1.0], 204: ["hyper_breast", "nigel_armours/Hyper_Breast.glb", "Found the Hyper Breast.", 0.9],
		208: ["venus_stone", "labyrinth_items/Venus_Stone.glb", "Found the Venus Stone.", 0.8], 239: ["logs", "labyrinth_items/Logs.glb", "Got logs.", 0.9]}, true)

	LOOK.merge({159: LOOK[0], 157: {"pace": 0.75, "from": 34.0, "high": 34.0, "notice": 999.0}, 160: {"pace": 0.0, "from": 0.0, "high": 40.0, "notice": 999.0}}, true)
	BOSS.merge({159: "miro", 157: "spinner", 160: "ifrit"}, true)
	PEOPLE.merge({159: PEOPLE[0], 157: ["game/near/monsters/Spinner_White.glb", 34], 160: ["labyrinth_things/Ifrit.glb", 40]}, true)

func _version_beside(n: int) -> int: return n

func _read_room() -> void:
	super()
	for q in data.get("statues", []): if number == 373: cells[Vector2i(int(q[0]), int(q[1]))] = [64.0, true]
	for q in data.get("reds", []) + data.get("rocks", []):      # fields of red stones beside the way (palace), masses of rock (labyrinth): nobody walks there
		var k := Vector2i(int(q[0]), int(q[1]))
		if not passage.has(k): cells[k] = [float(q[2]) * 16.0, true]      # below some of them the way through a door runs (126 137 138)


func _add_person(base: String, e: Dictionary) -> void:
	if int(e.type) < 130 or not BOSS.has(int(e.type)): return super(base, e)
	var before := foes.size()
	_add_boss(base, e)
	if foes.size() > before: _set_boss(foes[-1])

func _update_label() -> void:
	super()
	if label != null and label.text != "": label.text = label.text.replace("Noles Hoehle", "Labyrinth")

func _cell_here() -> Vector2i: return Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))

# The hatches are one cell wide, his box nearly as wide: he goes down as soon as he stands over one (there his place snaps to the middle of the cell)
func _stair_reach() -> float: return 40.0

# ---- ice ----------------------------------------------------------------------------------------------------------------------------------------------------------------
func _guide(mv: Vector2) -> Vector2:
	if grounded and not held and leaving == "" and walk_left == 0 and jump_i < 0 and journey.get("boots", "") != "spike_boots":
		var k: int = floor_kind.get(_cell_here(), 0)
		if ICE.has(k) and absf(pos.z - float(cells[_cell_here()][0])) < 1.0: return ICE[k]
	return super(mv)

# ---- dark rooms -----------------------------------------------------------------------------------------------------------------------------------------------------------
func _is_dark() -> bool: return str(data.get("dark", "")) != "" and not _flag(str(data.dark))

func _show_light() -> void:
	for q in lamp_was: if is_instance_valid(q[0]): q[0].set(q[1], q[2] * lerpf(0.07, 1.0, lamp_k))
	if cave != null and cave.root != null:
		for m in cave.mats: if m is ShaderMaterial: m.set_shader_parameter("lit", lerpf(0.10, 1.0, lamp_k))

func _use_here(item: String) -> bool:
	if item == "lantern":
		if not _is_dark(): return false
		_set_flag(str(data.dark))
		_play("magic")
		print("labyrinth: the lantern lights room %d" % number)
		return true
	if item == "logs" and RAFT_AT.has(number):
		var q: Array = RAFT_AT[number]
		var c: Vector2i = _cell_here() - q[0]
		if c.x < 0 or c.x > 1 or c.y < 0 or c.y > 1 or _flag(q[2]): return false
		_bag("logs", -1)
		_set_flag(q[2])
		_play("drop")
		print("labyrinth: logs laid down in room %d" % number)
		return true
	return false

func _process(dt: float) -> void:
	super(dt)
	if slot.has(0) and slot[0].has("lean") and slot[0].get("node") != null: slot[0].node.rotation = slot[0].lean

func _physics_process(dt: float) -> void:
	super(dt)
	_update_ride()
	if number == 413 and leaving == "": _over_the_piles()
	var want := 0.0 if _is_dark() else 1.0
	if absf(lamp_k - want) > 0.001 or Engine.get_physics_frames() % 60 == 0:
		lamp_k = move_toward(lamp_k, want, 0.02) if Engine.get_physics_frames() > 30 else want
		_show_light()

# ---- conditions (TA_77 .. TA_86, triggeractions.asm; cells = RAM cells minus 12) ------------------------------------------------------------------------------------------
func _condition(n: int, d: Dictionary) -> bool:
	var c := _cell_here()
	if n in [1, 30] and d.type in [84, 85] and things.any(func(o): return o.type in [19, 73, 74, 189, 190] and o.on and _ball_on(o, d)): return n == 1      # 413: the balls press the plates he has piled up under them
	match n:
		119: return _flag("41.5") and not _flag("43.1") and c.x == 8 and _bag("logs") < 2
		120: return _bag("lantern") > 0
		121: return c.x in [34, 35] and c.y in [34, 35] and absf(pos.z - 104.0) < 1.0 and grounded
		122: return c.x in [10, 11] and c.y in [5, 6] and absf(pos.z - 56.0) < 1.0 and grounded
		123: return absf(pos.z - 64.0) < 1.0
		124: return c.x == 21
		125: return slot.has(2) and slot[2].get("health", 1 << 20) < 100 * 256
		126: return c.y == 13
		127: return slot.has(1) and slot[1].get("health", 1 << 20) < 100 * 256
		129, 130, 131: return _slot_beaten(n - 129)
		134: return c.x < 13 and c.y == 10 and _bag("gola_nail") > 0 and _bag("gola_horn") > 0 and _bag("gola_fang") > 0
	return super(n, d)

# ---- scenes (HiCutscene n = CSA_0100 + n) ---------------------------------------------------------------------------------------------------------------------------------
const TOLD := {57: ["0827"], 58: ["0830", "0831", "0832", "0833", "0834"], 60: ["082C", "082D"], 61: ["082E", "082F"], 67: ["0841", "0842"], 69: ["0843"], 71: ["0844", "0845", "0846"], 72: ["0847", "0848"], 76: ["085E"]}
const SPOKEN := {"Friday": ["082C", "082E", "0830", "0832", "0834"], "Nigel": ["082D", "082F", "0831", "0833"], "Spinner": ["0841", "0842", "0843"], "Miro": ["0844", "0845", "0846", "0847", "0848"]}
var telling := -1                      # the scene being told: its program waits until the last word
func _made(_l: Dictionary) -> Array: return [18.0, 2.2, 6.8, -1.0]      # its ladders and those of the palace stand out 14 more (recipes/areas/labyrinth.py, palace.py)

func _friday_line(id: String) -> bool:
	return id in SPOKEN.Friday or super(id)

func _speaker(id: String) -> String:
	for w in SPOKEN: if id in SPOKEN[w]: return w + "\n"
	return super(id)

func _command(c: Array, d: Dictionary) -> bool:
	if c[0] in ["MoveDownTimed", "MoveUpTimed"]:      # so many passes, whatever is in the way does not stop the clock (as tibor.gd): the lids over the hatches of 379, 386
		if d.left < 0.0: d.left = float(c[1])
		var part := minf(_tempo(), d.left)
		_shift(d, Vector3(0, 0, d.speed * part * (1.0 if c[0] == "MoveUpTimed" else -1.0)))
		d.left -= part
		return d.left > 0.001
	if c[0] != "HiCutscene" or not TOLD.has(int(c[1])): return super(c, d)
	var n := int(c[1])
	if telling == n:
		if talk_mode != "": return true
		telling = -1
		if n in [69, 72]: _boss_leaves()
		return false
	if telling >= 0 or talk_mode != "": return true      # one after the other
	telling = n
	print("labyrinth: scene %d in room %d" % [n, number])
	var who: Dictionary = {}
	for f in foes: if f.get("boss", "") != "" and n in [67, 69, 71, 72]: who = f
	if n in [69, 72]:                         # beaten: the last words, face to face
		for f in fire: f.node.queue_free()
		fire.clear()
		if not who.is_empty():
			who.act = "Beaten"
			who.calm = true
			who.hop_t = -1.0
	if not who.is_empty():
		who.face = atan2(pos.x - who.pos.x, pos.y - who.pos.y)
		facing = atan2(who.pos.x - pos.x, who.pos.y - pos.y)
	_say_then(TOLD[n], who)
	return true

func _boss_leaves() -> void:
	for f in foes:
		if f.get("boss", "") in ["spinner", "miro"] and not f.gone:
			impact.dust(Vector3(f.pos.x - ORIGIN.x, FLOOR + f.pos.z + 10.0, f.pos.y - ORIGIN.y))
			_play("mir_warp")
			_vanish(f, true)

# ---- warp plates in the floor ---------------------------------------------------------------------------------------------------------------------------------------------
var plates: Array = []                 # [node, place in pads, opened by]
const OPENS := {404: "56.5", 410: "56.0", 406: "56.0", 359: "never"}      # the plate only lies there once the boss is beaten (TileSwap 1; the one of 406 leads to 411 behind the Spinner)
const SQUARE := [404, 410, 422]
const PLATE := {170: "Pad_Hall", 173: "Pad_Hall", 114: "Pad_Nole", 421: "Pad_Nole"}
func _room_vars() -> Array: return super() + ["plates", "flames"]
func _spawn_foes(base: String) -> void:
	super(base)
	_water_things()
	plates = []
	if number in SQUARE:                     # four plates side by side, two exits: the two beside them lead there too
		for p in pads.duplicate(): pads.append([p[0] + Vector2(16, 0), p[1], p[2]])
	for p in pads:
		var n := _model(base, {"file": "labyrinth_things/%s.glb" % PLATE.get(number, "Pad_Labyrinth" if number >= 355 else "Pad_Palace")})
		if n == null: continue
		world.add_child(n)
		n.position = _at(p[0].x, p[0].y, p[2])
		plates.append([n, p[0]])

func _plates_open() -> bool: return not OPENS.has(number) or _flag(OPENS[number])

func _exits() -> void:
	var open := _plates_open()
	for q in plates: if is_instance_valid(q[0]): q[0].visible = open
	if not open: on_pad = true                # nothing to step on yet
	super()

# ---- the three guardians: numbers of the original (EnemyAI_Spinner $1AE15C, EnemyAI_Ifrit $1AE3C2; watched in the running game 2026-12-27: one step of them per picture), its passes times 4 / 3 because Nigel is slower here (TEMPO)
const CORNERS := [Vector2(248, 280), Vector2(360, 280), Vector2(248, 392), Vector2(360, 392)]      # IfritCoordinates $1AE672
func _set_boss(d: Dictionary) -> void:
	if d.boss == "miro": return
	d.half = 10.0
	if d.type == 170:                        # hostile at once, no words
		d.erase("script")
		d.act = "Walk"
	if d.boss == "ifrit":
		d.erase("script")
		d.act = "Sink"                        # he begins with that
		d.floor = d.pos.z
		_burns(d)

func _alive() -> int:                     # they count here: gates and chests wait for them
	return super() + _trees() + (foes.filter(func(f): return f.get("boss", "") != "" and not _out(f) and not f.get("calm", false)).size())

func _down(d: Dictionary) -> bool:
	if d.get("boss", "") == "ifrit": return d.act in ["Sink", "Dash", "Beaten", "Gone"]
	return super(d)

func _parried(d: Dictionary) -> bool: return d.get("boss", "") == "spinner" and d.act in ["Curl", "Roll", "Run", "Leap", "Strike"] or super(d)      # Flags4 bit 0: he can be struck while he walks and when he has run into the wall

func _act(d: Dictionary, what: String) -> void:
	if d.get("boss", "") in ["ifrit", "spinner"]:
		if d.act in ["Beaten", "Gone"]: return
		if what == "Hit":                     # a blow does not stop them; Ifrit melts away after each (EnemyAI_Ifrit_B)
			d.hit_f = 0.0
			d.hurt_ = true
		elif what == "Stand":                 # MakeHostile: the words are said
			d.act = "Walk"
			d.f = 0.0
		return
	super(d, what)

func _fell(d: Dictionary) -> void:
	if d.get("boss", "") == "ifrit":
		d.act = "Beaten"
		d.f = 0.0
		d.health = 0
		_quake()
		_play("foe_hit")
		return
	if d.get("type", 0) == 170:               # the red one of the palace has nothing to say: he bursts
		d.act = "Beaten"
		d.health = 0
		for i in 4: impact.burst(_at(d.pos.x + dice.randf_range(-8, 8), d.pos.y + dice.randf_range(-8, 8), d.pos.z + 8.0 + i * 8.0), Vector3(0, 1, 0), 2.0)
		_play("smash")
		_vanish(d, true)
		return
	super(d)

func _boss(d: Dictionary, to: Vector2) -> void:
	d.hit_f = d.get("hit_f", 99.0) + 1.0
	if d.boss == "ifrit": _ifrit(d, to)
	elif d.boss == "spinner" and not d.has("script") and d.act != "Beaten":
		d.walking = false
		if d.hop_t >= 0.0: d.hop_t += 1.0
		_spinner(d, to)
		var arc := 27.0 * sin(PI * minf(d.hop_t / 26.0, 1.0)) if d.hop_t >= 0.0 else 0.0
		if d.hop_t >= 26.0: d.hop_t = -1.0
		d.floor = move_toward(d.floor, _boss_floor(d), 4.0)
		d.pos.z = d.floor + arc
		if d.walking: d.walk_f += 1.0
	else: super(d, to)

func _touches(d: Dictionary, r: float) -> void:
	if safe == 0 and absf(d.pos.x - pos.x) < r and absf(d.pos.y - pos.y) < r and pos.z < d.pos.z + 30.0 and pos.z > d.pos.z - 24.0:
		if _untouchable(): _narrow(d)
		else: _hurt(d)

# Walks after Nigel; 64 .. 160 before him he curls up and rolls until something stops him; 32 .. 80 a run, 32 .. 48 a leap, both with a stroke; near he strikes again and again; when Nigel swings his sword he hops back
func _spinner(d: Dictionary, to: Vector2) -> void:
	var way := _straight(to)
	var ahead := to.dot(way)
	var side := absf(to.cross(way))
	match d.act:
		"Walk", "Stand", "Hit":
			d.face = lerp_angle(d.face, atan2(way.x, way.y), 0.25)
			d.wait = maxi(0, d.wait - 1)
			if d.wait == 0:
				if side <= 16.0 and ahead >= 64.0 and ahead <= 160.0: return _goes(d, "Curl", way)
				if side <= 16.0 and ahead >= 32.0 and ahead <= 80.0 and dice.randf() < 0.019: return _goes(d, "Run", way)
				if side <= 16.0 and ahead >= 32.0 and ahead <= 48.0 and dice.randf() < 0.012:
					d.hop_t = 0.0
					_play("jump")
					return _goes(d, "Leap", way)
				if side <= 8.0 and ahead <= 32.0: return _goes(d, "Strike", way)
				if cut != "" and cut_f < 4.0 and side <= 18.0 and ahead <= 64.0:
					d.hop_t = 0.0
					_play("jump")
					return _goes(d, "Back", -way)
			d.walking = _step_boss(d, way * 0.75)
			if not d.walking: d.walking = _step_boss(d, Vector2(signf(to.x), 0) * 0.75 if way.x == 0.0 else Vector2(0, signf(to.y)) * 0.75)
		"Curl":
			if d.f == 12.0: _play("sword")
			if d.f >= 27.0: _goes(d, "Roll", d.go)
		"Roll":
			_touches(d, 25.0)
			if int(d.f) % 9 == 0: impact.dust(Vector3(d.pos.x - ORIGIN.x, FLOOR + d.floor, d.pos.y - ORIGIN.y))
			if not _step_boss(d, d.go * 6.0) or d.f > 90.0:
				_blow(3, 0.10, 0.3, 0.5, 0.12)
				_play("land")
				_goes(d, "Walk", way)
				d.wait = 20                       # own: a moment to breathe, there he goes on at once
		"Back":
			_step_boss(d, d.go * 0.9)
			if d.f >= 32.0: _goes(d, "Walk", way)
		"Run", "Leap", "Strike":
			if d.act != "Strike" and d.f < 20.0: _step_boss(d, d.go * (1.5 if d.act == "Run" else 0.75))
			if d.f == 7.0: _play("sword")
			if d.f >= 13.0 and d.f < 19.0 and not d.get("done", false):
				if safe == 0 and _reaches(d, pos):
					d.done = true
					if _untouchable(): _narrow(d)
					else: _hurt(d)
			if d.f >= 27.0:
				_goes(d, "Walk", way)
				d.wait = 6

func _goes(d: Dictionary, what: String, way: Vector2) -> void:
	if testing: print("BOSS %d %s, health %d" % [pass_no, what, int(d.health) / 256])
	d.act = what
	d.f = 0.0
	d.go = way
	d.done = false
	if what in ["Curl", "Run", "Leap", "Strike"]: d.face = atan2(way.x, way.y)

# He stands on one of four corners and hardly rests: of a hundred steps ten are a flight along the edge to the next corner (when he looks that way), eighteen he melts into the ground and rises somewhere else, half a single ball of
# fire along one of the four directions, the rest three balls that fan out (B65, B66: aslant).  Unhurt while he flies or melts.
func _ifrit(d: Dictionary, to: Vector2) -> void:
	var way := _straight(to)
	if only_act != "" and d.act in ["Walk", "Stand", "Hit"]:
		if only_act != "Dash": return _goes(d, only_act, way)
		for c in CORNERS:
			var far := (c - Vector2(d.pos.x, d.pos.y)) as Vector2
			if absf(far.length() - 112.0) < 8.0: return _goes(d, "Dash", far / 112.0)
	if d.get("hurt_", false) and d.hit_f >= 14.0 and d.act in ["Walk", "Stand", "Hit", "Shot", "Three"]:
		d.hurt_ = false
		return _goes(d, "Sink", way)
	match d.act:
		"Walk", "Stand", "Hit":
			var k := dice.randi_range(0, 99)
			d.go = way
			if k < 10:
				var ahead: Vector2 = Vector2(d.pos.x, d.pos.y) + Vector2(roundf(sin(d.face)), roundf(cos(d.face))) * 112.0
				for c in CORNERS: if c.distance_to(ahead) < 8.0: return _goes(d, "Dash", (ahead - Vector2(d.pos.x, d.pos.y)) / 112.0)
			if dice.randi_range(0, 99) <= 20: return _goes(d, "Sink", way)
			d.face = atan2(way.x, way.y)
			_goes(d, "Shot" if dice.randi_range(0, 99) < 75 else "Three", way)
		"Sink":
			if d.f == 2.0: _play("magic")
			if d.f == 20.0:
				var here := Vector2(d.pos.x, d.pos.y)
				var c: Vector2 = CORNERS[dice.randi_range(0, 3)]
				if c.distance_to(here) < 8.0: c = CORNERS[(CORNERS.find(c) + 1) % 4]
				flames.ring(_in_world(d.pos.x, d.pos.y, d.floor), 13.0, 14)      # where he was it burns on for a moment
				d.pos.x = c.x
				d.pos.y = c.y
				d.prev = d.pos
			if d.f == 27.0: d.face = atan2(way.x, way.y)
			if d.f >= 40.0: _goes(d, "Walk", way)
		"Dash":
			if d.f == 20.0: _play("magic")
			if d.f > 20.0 and d.f <= 38.0:
				d.pos.x += d.go.x * 112.0 / 18.0
				d.pos.y += d.go.y * 112.0 / 18.0
				_touches(d, 22.0)
			if d.f >= 52.0:
				for c in CORNERS: if c.distance_to(Vector2(d.pos.x, d.pos.y)) < 10.0: d.pos = Vector3(c.x, c.y, d.pos.z)
				_goes(d, "Walk", way)
		"Shot":
			if d.f == 13.0: _flame(d, d.go, 0.0)
			if d.f >= 28.0: _goes(d, "Walk", way)
		"Three":
			if d.f == 21.0: for a in [0.0, 1.0, -1.0]: _flame(d, d.go, a)
			if d.f >= 43.0: _goes(d, "Walk", way)
		"Beaten":                                  # he burns out and sinks into the lava
			for f in fire: f.f = 999
			if int(d.f) % 14 == 1: flames.burst(_in_world(d.pos.x, d.pos.y, d.pos.z + 34.0 - d.f * 0.3), 10, 1.0)
			if int(d.f) % 4 == 0: flames.smoke(_in_world(d.pos.x, d.pos.y, d.pos.z + 20.0), 1)
			if d.f >= 100.0: _vanish(d, true)
	d.floor = 48.0
	d.pos.z = d.floor + (16.0 if d.act == "Dash" and d.f > 19.0 and d.f < 39.0 else 0.0)

func _flame(d: Dictionary, way: Vector2, aslant: float) -> void:
	_fire(d, way * 100.0)
	var s: Dictionary = fire[-1]
	s.way = way + Vector2(-way.y, way.x) * aslant      # as fast ahead as the straight one, and one unit aside for each ahead
	s.pos += Vector3(s.way.x - way.x, s.way.y - way.y, 0) * 14.0
	s.pos.z = d.floor + 32.0
	s.from.stats = [d.stats[0], 15, 0]        # AttackStrength $0F00
	s.node.rotation.y = atan2(s.way.x, s.way.y) - atan2(way.x, way.y)
	s.node.position = _at(s.pos.x, s.pos.y, s.pos.z)
	flames.comet(s, 12.0)

# ---- his fire (flames.gd).  In the original he draws himself together for a flight, hangs over his pool like a mushroom, IS a ball of fire with his face (pictures 3, 4, 5 of animation 2 / 3, then 6 / 7 while he flies), and comes out of it again
# the same way; when he melts only a heap of embers is left for a moment (picture 6 of 2 / 3).  (looked at 2027-01-02, user: 'wenn er wechselt, ist er ein Feuerball')
const Flames := preload("res://flames.gd")
const FIRE_R := 16.0                   # 34 picture points wide there, he himself 42
var flames: Node3D
var only_act := OS.get_environment("LANDSTALKER_GODOT_BOSSACT")      # test aid: Ifrit / Gola do only this one thing (Dash, Sink, Shot, Three / Fan, Ball, Stream)
func _in_world(x: float, y: float, z: float) -> Vector3: return world.global_transform * _at(x, y, z)

func _light_fire(low: float) -> void:
	if flames != null and is_instance_valid(flames): return
	flames = Flames.new()
	world.add_child(flames)
	flames.begin(world, _in_world(0, 0, low).y, _all_burns)

func _burns(d: Dictionary) -> void:
	_light_fire(d.floor)
	d.skin = flames.skin_of(d.node, func(bone: String, _at_: Vector3, out: Vector3) -> bool: return bone == "Head" and out.z > 0.1)
	d.ball = flames.ball_of(world)

func _balled(d: Dictionary) -> float: return smoothstep(5.0, 19.0, d.f) * (1.0 - smoothstep(39.0, 51.0, d.f)) if d.act == "Dash" else 0.0      # 0 = himself, 1 = a ball

func _all_burns() -> void:
	for d in foes:
		if d.get("boss", "") != "ifrit" or not d.has("skin"): continue
		if d.act == "Gone" or not is_instance_valid(d.node) or not d.node.visible and _balled(d) == 0.0:
			d.ball.visible = false
			continue
		var k: float = d.get("sunk", 0.0)
		var b := _balled(d)
		var foot := _in_world(d.pos.x, d.pos.y, d.floor)
		flames.burn(d.skin, (2.0 if d.act == "Beaten" else 1.0) * (1.0 - k) * (1.0 - b))
		if d.act == "Dash":
			if b > 0.15:                          # the edge of the ball is fire, in flight it is torn off behind him
				var go := Vector3(d.go.x, 0, d.go.y) if d.f > 20.0 and d.f <= 38.0 else Vector3.ZERO
				var at: Vector3 = d.ball.global_position
				for i in int(11.0 * b):
					var out: Vector3 = flames._ball().normalized()
					if out.dot(Vector3(d.go.x, 0, d.go.y)) > 0.55: continue      # his face stays free
					flames.puff(0, at + out * FIRE_R * 0.98 * b * flames.size_, out * 0.16 + Vector3.UP * 0.45 + go * chance_(0.6, 2.6), chance_(14, 30), 12.0 * b, chance_(14, 22) * b, Color.WHITE, 1.0, 0.014, 0.03)
				flames.embers(at, 1, 0.7)
				flames.flash(at, 0.55 * b, 62)
			if d.f < 20.0 or d.f > 38.0: flames.ring(foot, 15.0, 2, 0.6)
			if d.f == 19.0: flames.burst(_in_world(d.pos.x, d.pos.y, d.floor + 24.0), 14, 0.9)
			if d.f == 40.0:
				flames.burst(_in_world(d.pos.x, d.pos.y, d.floor + 14.0), 18, 1.1, 1.3)
				flames.ring(foot, 22.0, 14, 0.8)
		elif d.act == "Sink":                     # the bath of fire swallows him: it splashes up round him, closes over him, and throws him out somewhere else
			if d.f < 20.0 or d.f > 22.0: flames.ring(foot, 20.0 - 8.0 * k, 3, 0.5 + 0.5 * k)
			if d.f == 9.0: flames.splash(foot, 20, 1.0)
			if d.f == 17.0: flames.splash(foot, 12, 0.7)
			if d.f == 26.0: flames.splash(foot, 24, 1.3)
			if int(d.f) % 2 == 0: flames.embers(foot + Vector3.UP * 4.0 * flames.size_, 1, 0.6)
		else: flames.ring(foot, 17.0, 1, 0.4)

func chance_(a: float, b: float) -> float: return flames.chance.randf_range(a, b)      # not `dice`: looks must not change what he does

func _show_boss(d: Dictionary) -> void:
	if d.boss == "miro": return super(d)
	var clip := "Stand"
	var f := fposmod(Engine.get_physics_frames() * 1.0, d.long.Stand)
	if d.boss == "spinner":
		match d.act:
			"Curl": clip = "Attack"; f = minf(d.f * 0.6, 12.0)
			"Roll": clip = "Attack"; f = 12.0 + fposmod(d.f * 4.0, 80.0)
			"Run", "Leap", "Strike": clip = "Attack"; f = 13.0 * sin(PI * clampf((d.f - 3.0) / 22.0, 0.0, 1.0))
			_:
				if d.hop_t < 0.0 and d.walking: clip = "Walk"; f = fposmod(d.walk_f, d.long.Walk)
	else:
		match d.act:
			"Shot": clip = "Attack"; f = remap(d.f, 0.0, 13.0, 16.0, 44.0) if d.f < 13.0 else remap(d.f, 13.0, 28.0, 44.0, 74.0)
			"Three": clip = "Attack"; f = remap(d.f, 0.0, 21.0, 6.0, 44.0) if d.f < 21.0 else remap(d.f, 21.0, 43.0, 44.0, 77.0)
			"Beaten": clip = "Hit"; f = 10.0
			"Sink": if d.f < 20.0: clip = "Attack"; f = remap(d.f, 0.0, 19.0, 16.0, 40.0)      # arms up, and down he goes
		d.sunk = pow(clampf((d.f - 3.0) / 16.0, 0.0, 1.0), 1.7) * (1.0 - smoothstep(24.0, 37.0, d.f)) if d.act == "Sink" else clampf(d.f / 100.0, 0.0, 1.0) if d.act == "Beaten" else 0.0
	if d.get("hit_f", 99.0) < 14.0 and clip in ["Stand", "Walk"]: clip = "Hit"; f = d.hit_f
	d.ap.play(clip)
	d.ap.seek(minf(f, d.long[clip] - 0.5) / 60.0, true)

func _draw_foe(d: Dictionary, p: Vector3) -> void:
	super(d, p)
	if d.get("boss", "") == "ifrit" and d.node.visible:
		var k: float = d.get("sunk", 0.0)
		d.node.scale = Vector3(1.0 - k * 0.18, 1.0 + 0.10 * sin(PI * k), 1.0 - k * 0.18)      # he dives into the bath of lava he stands in: the lava hides what is under it (user 2027-01-02: 'taucht noch nicht gut ab ins Flammenbad'; before he was pressed flat)
		d.node.position.y -= k * 56.0
		d.node.visible = k < 0.99 and d.act != "Gone"
	if d.has("ball"):
		var b := _balled(d)
		d.ball.visible = b > 0.03 and d.act != "Gone"
		if b > 0.0:                               # himself: drawn up into the ball; the ball: swells before his chest, a hop in flight
			var u := clampf((d.f - 20.0) / 18.0, 0.0, 1.0)
			var high := 27.0 - 5.0 * b + 7.0 * sin(PI * u)
			var left := 1.0 - smoothstep(0.25, 0.95, b)
			d.node.scale = Vector3(maxf(0.03, left * (1.0 - 0.35 * b)), maxf(0.03, 1.0 - 0.9 * smoothstep(0.35, 1.0, b)), maxf(0.03, left * (1.0 - 0.35 * b)))
			d.node.position.y = FLOOR + d.floor + high * (1.0 - d.node.scale.y)
			d.node.visible = b < 0.96
			d.ball.position = _at(p.x, p.y, d.floor + high)
			var eye: Vector3 = cam.global_position - d.ball.global_position
			d.ball.rotation.y = lerp_angle(atan2(d.go.x, d.go.y), atan2(eye.x, eye.z), 0.55)      # he looks where he flies, but one is to see his face
			d.ball.scale = Vector3.ONE * FIRE_R * smoothstep(0.0, 1.0, b) * (1.0 + 0.04 * sin(Engine.get_physics_frames() * 0.5))
		else: d.node.visible = d.act != "Gone"

# ---- the river: two rafts of logs carry him from 406 over the falls (407) to the island (408), and from 409 into the whirl and down to the Spinner (410) -----------------------------
# In the original the programs only push the raft on until it falls through the floor of the room (HiCutscene 59: FallRate 16); here the same way, with the water under it.
const RAFTS := {406: {"open": [Vector2i(34, 34), Vector2i(34, 35), Vector2i(35, 34), Vector2i(35, 35)], "z": 96.0, "to": 407}, 409: {"open": [Vector2i(10, 5), Vector2i(10, 6), Vector2i(11, 5), Vector2i(11, 6)], "z": 48.0, "to": 410}}
const ISLAND := Vector2(512, 736)      # 408: beside the island
var ride: Dictionary = {}              # the raft that carries him now, "t" = passes

func _tile_swap(n: int, d: Dictionary) -> void:
	super(n, d)
	if not RAFTS.has(number) or d.type != 53: return
	if n == 1:                                # the raft lies there: he can step on to it
		for c in RAFTS[number].open: cells[c] = [RAFTS[number].z, false]
	else: _ride_on(d)

func _ride_on(d: Dictionary) -> void:
	d.prog = [["Pause", 0]]
	d.pc = 0
	d.left = -1.0
	ride = {"raft": d, "t": 0, "v": 0.0, "at": Vector2(d.pos.x, d.pos.y)}
	held = true
	facing = 0.0
	print("labyrinth: the raft carries him, room %d" % number)

func _arrive_here() -> void:
	super()
	ride = {}
	if number == 414 and _flag("41.4") and slot.has(0):      # DoCustomRoomActions: he has long stepped aside
		slot[0].pos = Vector3(184, 200, 32)
		slot[0].prev = slot[0].pos
	if not slot.has(0) or slot[0].get("type", 0) != 53: return
	var r: Dictionary = slot[0]
	if number == 407:
		r.pos = Vector3(548, 652, 250)
		_ride_on(r)
		_carry(r)
	elif number == 408 and not _flag("43.2"):
		r.pos = Vector3(ISLAND.x, ISLAND.y, 300)
		_ride_on(r)
		ride.v = 5.0
		_carry(r)

func _carry(r: Dictionary) -> void:
	pos = Vector3(r.pos.x, r.pos.y, r.pos.z + r.tall)
	grounded = true
	if number in [407, 408] and ride.t < 2: prev_pos = pos

func _to_room(n: int) -> void:
	to_dun = n
	_leave(Areas.scene(n), Vector2.ZERO)

var foam: CPUParticles3D               # white water round the raft
func _spray(at: Vector3, wide: float) -> void:
	if foam == null or not is_instance_valid(foam) or not foam.is_inside_tree():
		foam = CPUParticles3D.new()
		foam.amount = 90
		foam.lifetime = 0.8
		foam.local_coords = false
		foam.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
		foam.direction = Vector3.UP
		foam.spread = 55.0
		foam.gravity = Vector3(0, -5.5, 0)
		foam.initial_velocity_min = 0.8
		foam.initial_velocity_max = 2.4
		foam.scale_amount_min = 0.5
		foam.scale_amount_max = 1.5
		var m := SphereMesh.new()
		m.radius = 0.055
		m.height = 0.11
		m.radial_segments = 8
		m.rings = 4
		var w := StandardMaterial3D.new()
		w.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		w.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		w.albedo_color = Color(0.86, 0.95, 1.0, 0.75)
		w.vertex_color_use_as_albedo = true
		m.material = w
		foam.mesh = m
		var fade := Gradient.new()
		fade.set_color(0, Color(1, 1, 1, 0.9))
		fade.set_color(1, Color(1, 1, 1, 0.0))
		foam.color_ramp = fade
		world.add_child(foam)
	foam.position = Vector3(at.x - ORIGIN.x, FLOOR + at.z, at.y - ORIGIN.y)
	foam.emission_box_extents = Vector3(wide, 1.0, wide)

	foam.emitting = true
	foam_f = 10

var foam_f := 0
const WHIRL := """
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled;
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float a = atan(p.y, p.x);
	float arms = 0.5 + 0.5 * sin(a * 3.0 + 9.0 / (r + 0.18) - TIME * 5.0);
	float fine = 0.5 + 0.5 * sin(a * 7.0 + 16.0 / (r + 0.2) - TIME * 7.5);
	float white = smoothstep(0.45, 0.95, arms) * 0.75 + smoothstep(0.7, 1.0, fine) * 0.4;
	float eye = 1.0 - smoothstep(0.05, 0.34, r);
	ALBEDO = mix(mix(vec3(0.01, 0.05, 0.20), vec3(0.75, 0.92, 1.0), clamp(white, 0.0, 1.0)), vec3(0.0, 0.004, 0.02), eye);
	ALPHA = (1.0 - smoothstep(0.55, 1.0, r)) * max(clamp(white, 0.25, 0.95), eye);
}
"""
func _build_environment() -> void:
	super()
	lamp_was = []
	for n in get_children():
		if n is WorldEnvironment: lamp_was.append([n.environment, "ambient_light_energy", n.environment.ambient_light_energy])
		elif n is DirectionalLight3D: lamp_was.append([n, "light_energy", n.light_energy])

func _water_things() -> void:
	if number == 409:                         # the whirl the second raft goes down in
		var n := MeshInstance3D.new()
		var q := PlaneMesh.new()
		q.size = Vector2(118, 118)
		n.mesh = q
		var m := ShaderMaterial.new()
		m.shader = Shader.new()
		m.shader.code = WHIRL
		n.material_override = m
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		world.add_child(n)
		n.position = _at(176, 472, 46.8)
	if number == 406:                         # the edge of the river: water that goes down all along it
		for i in 7:
			var n := _model(assets_base, {"file": "cave_kit/Cave_Fall_High.glb"})
			if n == null: break
			world.add_child(n)
			n.position = _at(368.0 + i * 64.0, 730.0, -44.0)
			n.scale = Vector3(2.15, 137.0 / 338.0, 1.0)

func _update_ride() -> void:
	foam_f -= 1
	if foam_f == 0 and foam != null and is_instance_valid(foam): foam.emitting = false
	if ride.is_empty() or talk_mode != "": return
	var r: Dictionary = ride.raft
	ride.t += 1
	var t: int = ride.t
	var shots := OS.get_environment("LANDSTALKER_GODOT_RIDESHOT")      # test aid: a picture every so many passes of a raft ride, into the folder of the robot
	if shots != "" and t % int(shots) == 0: get_viewport().get_texture().get_image().save_png(OS.get_environment("LANDSTALKER_GODOT_ROBOTDIR").path_join("ride%d_%03d.png" % [number, t]))
	r.prev = r.pos
	var lean := Vector3(0.03 * sin(t * 0.11), 0, 0.03 * sin(t * 0.083))
	match number:
		406:                                     # down the river, faster and faster, and over the edge
			ride.v = minf(ride.v + 0.022, 3.6)
			r.pos.y += ride.v
			if ride.v > 0.8: _spray(Vector3(r.pos.x, r.pos.y + 14.0, 95.0), 14.0)
			if r.pos.y > 715.0:
				ride.fall = ride.get("fall", 0.0) + 0.16
				r.pos.z -= ride.fall
				lean.x = minf(ride.fall * 0.22, 0.6)
				_spray(Vector3(r.pos.x, r.pos.y, r.pos.z), 20.0)
			if r.pos.z < 60.0 and leaving == "":
				_play("fall")
				_to_room(407)
		407:                                     # before the wall of water
			r.pos.z -= minf(2.0 + t * 0.03, 5.0)
			r.pos.x = 548.0 + 26.0 * sin(t * 0.035)
			r.pos.y = 652.0 + 10.0 * sin(t * 0.05)
			lean = Vector3(0.10 + 0.10 * sin(t * 0.09), 0.16 * sin(t * 0.04), 0.16 * sin(t * 0.07))
			_spray(r.pos, 24.0)
			if r.pos.z < -270.0 and leaving == "": _to_room(408)
		408:
			if not ride.has("down"):
				ride.v = minf(ride.v + 0.05, 7.0)
				r.pos.z = maxf(24.0, r.pos.z - ride.v)
				if r.pos.z <= 24.0:
					ride.down = t
					_play("splash" if sfx.has("splash") else "drop")
					_blow(4, 0.16, 0.5, 0.8, 0.25)
					_spray(Vector3(r.pos.x, r.pos.y, 22.0), 24.0)
					foam_f = 40
			else:
				var k: int = t - ride.down
				r.pos.z = 24.0 - 6.0 * exp(-k * 0.07) * sin(k * 0.22)
				if k > 60:
					r.pos.z = 24.0
					_set_flag("43.2")
					for x in [31, 32]: for y in [45, 46]: cells[Vector2i(x, y)] = [24.0, false]
					held = false
					ride = {}
		409:                                     # round and round, narrower, and down
			if r.pos.y < 440.0:
				ride.v = minf(ride.v + 0.03, 3.4)
				r.pos.y += ride.v
				ride.turn = 0
			else:
				ride.turn += 1
				var k: float = ride.turn / 110.0
				var a: float = ride.turn * (0.05 + k * 0.05)
				var mid := Vector2(176, 472)
				var wide := 32.0 * (1.0 - k)
				r.pos.x = mid.x + sin(a) * wide
				r.pos.y = mid.y - cos(a) * wide
				r.pos.z = 48.0 - 26.0 * k * k
				lean = Vector3(0.05, a, 0.18 * k)
				facing = -a
				_spray(Vector3(r.pos.x, r.pos.y, 46.0), 16.0)
				if k >= 1.0 and leaving == "":
					to_fall = true
					_play("fall")
					_to_room(410)
			if ride.v > 0.8: _spray(Vector3(r.pos.x, r.pos.y + 14.0, 47.0), 14.0)
	if ride.is_empty(): r.lean = Vector3.ZERO
	else: r.lean = lean
	if held: _carry(r)

# ---- the gnomes (406 the father, 414 the son, 415) and the sacred trees (362, 415: only a sword with the Axe Magic cuts them) ----------------------------------------------------
func _add_thing(base: String, e: Dictionary) -> void:
	super(base, e)
	if int(e.type) in [17, 84, 85] and e.lift and slot.has(int(e.i)):      # 405, 413: the plates lie loose, he carries and piles them; 126, 127: vases that hold a plate down
		slot[int(e.i)].lift = true
		slot[int(e.i)].grav = true
	if int(e.type) != 75: return
	if not slot.has(int(e.i)): return
	var d: Dictionary = slot[int(e.i)]
	d.trunk = d.get("node")
	d.half = 8.0
	d.tall = 64.0
	d.height = 64.0

func _trees() -> int: return things.filter(func(t): return t.type == 75 and not t.gone).size()

func _strike() -> void:
	super()
	if stroke_cut == "" or int(journey.get("bag", {}).get("axe_magic", 0)) <= 0: return
	var ahead := Vector2(sin(facing), cos(facing))
	for d in things:
		if d.type != 75 or d.gone or absf(d.pos.z - pos.z) > 30.0: continue
		var to := Vector2(d.pos.x - pos.x, d.pos.y - pos.y)
		if to.dot(ahead) <= 0.0 or to.dot(ahead) > 40.0 or absf(to.cross(ahead)) > 16.0: continue
		d.on = false
		d.gone = true
		_play("smash")
		print("labyrinth: a sacred tree falls in room %d, %d left" % [number, _trees()])
		var n: Node3D = d.trunk
		if n == null: continue
		var t := create_tween()
		t.tween_property(n, "rotation:x", 1.45, 0.7).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		t.tween_property(n, "scale", Vector3.ONE * 0.02, 0.5)
		t.tween_callback(func(): if is_instance_valid(n): n.visible = false)

func _person_ahead() -> bool:             # his words are only put together when he is spoken to (_try_talk): X drew the sword before him (found with Arthur's fault in 84, user 2026-12-30)
	if number == 414 and slot.has(0) and not talk_table.has(0): talk_table[0] = {"lines": ["0823", "0824"]}
	return super()
func _try_talk() -> void:
	for k in ["0829", "082A"]: if texts.has(k): texts[k] = {"t": str(texts[k].get("t", "")).replace("{Item}", "Logs")}
	if number == 406 and slot.has(1):         # CS_0142
		talk_table[0] = {"lines": ["0828", "0829"] if not _flag("41.5") else ["082B"] if _flag("43.3") else ["082A"]}
		super()
		if talk_mode != "" and not talk_npc.is_empty(): _set_flag("28.0")
		return
	if number == 414 and slot.has(0):         # XS_012B: once his father has sent Nigel he steps aside
		var first := _flag("28.0") and not _flag("28.1")
		talk_table[0] = {"lines": ["0826"] if _flag("28.1") else ["0825"] if first else ["0823", "0824"]}
		super()
		if first and talk_mode != "" and not talk_npc.is_empty():
			_set_flag("28.1")
			after_talk = "41.4"
		return
	super()

func _free_for(d: Dictionary, p: Vector3) -> String:      # 415: he comes from above and goes back there, outside of the room
	if number == 415 and d.type == 132: return ""
	return super(d, p)

func _playback(n: int) -> void:
	if n == 53: walk_to = Vector2(pos.x + 44.0, pos.y)      # 415: he goes back for the logs
	else: super(n)

func _ball_on(o: Dictionary, d: Dictionary) -> bool:
	return absf(o.pos.x - d.pos.x) < o.half + d.half - 2.0 and absf(o.pos.y - d.pos.y) < o.half + d.half - 2.0 and absf(o.pos.z - d.pos.z - d.tall) < 1.6

func _over_the_piles() -> void:           # a plate laid down where a ball is just coming down: the ball lies on it, it does not stick inside
	for o in things:
		if o.type != 73: continue
		for d in things:
			if d.type == 84 and d.act == "" and absf(o.pos.x - d.pos.x) < 14.0 and absf(o.pos.y - d.pos.y) < 14.0 and o.pos.z < d.pos.z + d.tall and o.pos.z > d.pos.z - 12.0: o.pos.z = d.pos.z + d.tall
