extends "res://areas/nole.gd"
# KING NOLE'S LABYRINTH (355 .. 423; facts, flags and state: remake/lib/areas/labyrinth.md, rooms: remake/lib/areas/labyrinth.py, stone: remake/lib/labyrinthkit.py).
# Here: ice that carries him off (HandleIceNE .. NW $0065A0), dark rooms and the Lantern (LightableRooms $008800), the logs that become rafts (ItemUseLogs $008A4A), conditions 119 .. 134, things that lie about, the kinds of enemies that only live here.
const ICE := {0x2A: Vector2(0, -1), 0x2B: Vector2(1, 0), 0x2C: Vector2(0, 1), 0x2D: Vector2(-1, 0)}
const SAME := {43: 42, 25: 23, 37: 36, 28: 27, 151: 149}      # fights as that kind, with its own values from the room
const RAFT_AT := {406: [Vector2i(32, 34), 104.0, "43.0"], 409: [Vector2i(8, 5), 56.0, "43.1"]}      # corner of the two by two cells where the logs are laid down (RAM cells minus 12)
var lamp_k := 1.0                      # 0 = dark, 1 = lit
var lamp_was: Array = []

func _init() -> void:
	super()
	fighters.merge({6: "orc", 25: "monsters/Ninja_Violet.glb", 37: "monsters/Mummy_Red.glb", 43: "monsters/Skeleton_Green.glb", 130: "slime", 131: "slime", 151: "monsters/Spectre_Purple.glb"}, true)
	forms.merge({113: "shrine_movers/Platform_Wood", 114: "shrine_movers/Platform_Earth", 17: "massan_furniture/Jar"}, true)
	LIES_MORE.merge({196: ["gaia_sword", "labyrinth_items/Gaia_Sword.glb", "Found the Gaia Sword.", 1.0], 198: ["iron_boots", "labyrinth_items/Iron_Boots.glb", "Found the Iron Boots. Put on, they carry Nigel over spikes unharmed.", 1.0],
		200: ["spike_boots", "labyrinth_items/Spike_Boots.glb", "Found the Spike Boots. Put on, they do not slip on ice.", 1.0], 204: ["hyper_breast", "nigel_armours/Hyper_Breast.glb", "Found the Hyper Breast.", 0.9],
		208: ["venus_stone", "labyrinth_items/Venus_Stone.glb", "Found the Venus Stone.", 0.8], 239: ["logs", "labyrinth_items/Logs.glb", "Got logs.", 0.9]}, true)

	LOOK.merge({159: LOOK[0], 157: {"pace": 0.75, "from": 34.0, "front": 32.0, "side": 16.0, "high": 34.0, "notice": 999.0}, 160: {"pace": 0.0, "from": 0.0, "front": 0.0, "side": 0.0, "high": 40.0, "notice": 999.0}}, true)
	BOSS.merge({159: "miro", 157: "spinner", 160: "ifrit"}, true)
	PEOPLE.merge({159: PEOPLE[0], 157: ["game/near/monsters/Spinner_White.glb", 34], 160: ["labyrinth_things/Ifrit.glb", 40]}, true)

func _version_beside(n: int) -> int: return n

func _add_person(base: String, e: Dictionary) -> void:
	if not int(e.type) in [157, 159, 160]: return super(base, e)
	var before := foes.size()
	_add_boss(base, e)
	if foes.size() > before: _set_boss(foes[-1])

func _add_fighter(base: String, e: Dictionary) -> void:
	var before := foes.size()
	super(base, e)
	if foes.size() == before: return
	var d: Dictionary = foes[-1]
	if SAME.has(d.type): d.look = OTHER[SAME[d.type]]
	elif d.type == 46:
		d.look = LOOK_NOLE[46]
		_disguise(base, d, e)

func _update_label() -> void:
	super()
	if label != null and label.text != "": label.text = label.text.replace("Noles Hoehle", "Labyrinth")

func _cell_here() -> Vector2i: return Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))

# The hatches are one cell wide, his box nearly as wide: he goes down as soon as he stands over one (there his place snaps to the middle of the cell)
func _down_in(e: Dictionary) -> bool:
	return pos.z < float(e.z) + 7.0 or pos.z < float(e.z) + 40.0 and not things.any(func(q): return q.on and q.act == "" and _rides(q)) and Rect2(e.hole[0], e.hole[1], e.hole[2], e.hole[3]).has_point(Vector2(pos.x, pos.y))

# ---- ice ----------------------------------------------------------------------------------------------------------------------------------------------------------------
func _guide(mv: Vector2) -> Vector2:
	if grounded and not held and leaving == "" and walk_left == 0 and jump_i < 0 and journey.get("boots", "") != "spike_boots":
		var k: int = floor_kind.get(_cell_here(), 0)
		if ICE.has(k) and absf(pos.z - float(cells[_cell_here()][0])) < 1.0: return ICE[k]
	return super(mv)

# ---- dark rooms -----------------------------------------------------------------------------------------------------------------------------------------------------------
func _is_dark() -> bool: return str(data.get("dark", "")) != "" and not _flag(str(data.dark))

func _build_environment() -> void:
	super()
	lamp_was = []
	for n in get_children():
		if n is WorldEnvironment: lamp_was.append([n.environment, "ambient_light_energy", n.environment.ambient_light_energy])
		elif n is DirectionalLight3D: lamp_was.append([n, "light_energy", n.light_energy])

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

func _physics_process(dt: float) -> void:
	super(dt)
	var want := 0.0 if _is_dark() else 1.0
	if absf(lamp_k - want) > 0.001 or Engine.get_physics_frames() % 60 == 0:
		lamp_k = move_toward(lamp_k, want, 0.02) if Engine.get_physics_frames() > 30 else want
		_show_light()

# ---- conditions (TA_77 .. TA_86, triggeractions.asm; cells = RAM cells minus 12) ------------------------------------------------------------------------------------------
func _condition(n: int, d: Dictionary) -> bool:
	var c := _cell_here()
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
const TOLD := {57: ["0827"], 58: ["0830", "0831", "0832", "0833", "0834"], 60: ["082C", "082D"], 61: ["082E", "082F"], 63: ["0835", "0836", "0837", "0838"], 67: ["0841", "0842"], 69: ["0843"], 71: ["0844", "0845", "0846"], 72: ["0847", "0848"], 76: ["085E"]}
const SPOKEN := {"Friday": ["082C", "082E", "0830", "0832", "0834"], "Nigel": ["082D", "082F", "0831", "0833"], "Spinner": ["0841", "0842", "0843"], "Miro": ["0844", "0845", "0846", "0847", "0848"], "Unicorn": ["0835", "0836", "0837", "0838"]}
var telling := -1                      # the scene being told: its program waits until the last word
func _speaker(id: String) -> String:
	for w in SPOKEN: if id in SPOKEN[w]: return w + "\n"
	return super(id)

func _next_message() -> void:
	if not talk_queue.is_empty() and talk_queue[0] in SPOKEN.Friday and flyer != null and fly_mode == "" and not friday_out:
		friday_out = true                      # first she comes out of the pack (as mir.gd)
		friday_t = 0
		talk_mode = "friday"
		talk_box.visible = false
		_call_friday()
		return
	super()

func _command(c: Array, d: Dictionary) -> bool:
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
const OPENS := {404: "56.5", 410: "56.0", 406: "56.0"}      # the plate only lies there once the boss is beaten (TileSwap 1; the one of 406 leads to 411 behind the Spinner)
func _room_vars() -> Array: return super() + ["plates"]
func _spawn_foes(base: String) -> void:
	super(base)
	plates = []
	for p in pads:
		var n := _model(base, {"file": "labyrinth_things/Pad_Labyrinth.glb"})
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
	if d.boss == "ifrit":
		d.erase("script")
		d.act = "Sink"                        # he begins with that
		d.floor = d.pos.z

func _alive() -> int:                     # they count here: gates and chests wait for them
	return super() + (foes.filter(func(f): return f.get("boss", "") != "" and not _out(f) and not f.get("calm", false)).size())

func _down(d: Dictionary) -> bool:
	if d.get("boss", "") == "ifrit": return d.act in ["Sink", "Dash", "Beaten", "Gone"]
	return super(d)

func _parried(d: Dictionary) -> bool: return d.get("boss", "") == "spinner" and d.act in ["Curl", "Roll"] or super(d)

func _act(d: Dictionary, what: String) -> void:
	if d.get("boss", "") in ["ifrit", "spinner"]:
		if d.act in ["Beaten", "Gone"]: return
		if what == "Hit": d.hit_f = 0.0       # a blow does not stop them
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
				if side <= 16.0 and ahead <= 34.0: return _goes(d, "Strike", way)
				if cut != "" and cut_f < 4.0 and side <= 18.0 and ahead <= 64.0 and dice.randf() < 0.5:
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
				if safe == 0 and _reaches(d, pos, {"back": -6.0, "front": 33.0, "side": 16.0}):
					d.done = true
					if _untouchable(): _narrow(d)
					else: _hurt(d)
			if d.f >= 27.0:
				_goes(d, "Walk", way)
				d.wait = 6

func _goes(d: Dictionary, what: String, way: Vector2) -> void:
	d.act = what
	d.f = 0.0
	d.go = way
	d.done = false
	if what in ["Curl", "Run", "Leap", "Strike"]: d.face = atan2(way.x, way.y)

# He stands on one of four corners and hardly rests: of a hundred steps ten are a flight along the edge to the next corner (when he looks that way), eighteen he melts into the ground and rises somewhere else, half a single ball of
# fire along one of the four directions, the rest three balls that fan out (B65, B66: aslant).  Unhurt while he flies or melts.
func _ifrit(d: Dictionary, to: Vector2) -> void:
	var way := _straight(to)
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
			if int(d.f) % 14 == 1: impact.burst(_at(d.pos.x, d.pos.y, d.pos.z + 34.0 - d.f * 0.25), Vector3(0, 1, 0), 1.8)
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
		d.sunk = smoothstep(4.0, 19.0, d.f) * (1.0 - smoothstep(24.0, 39.0, d.f)) if d.act == "Sink" else clampf(d.f / 100.0, 0.0, 1.0) if d.act == "Beaten" else 0.0
	if d.get("hit_f", 99.0) < 14.0 and clip in ["Stand", "Walk"]: clip = "Hit"; f = d.hit_f
	d.ap.play(clip)
	d.ap.seek(minf(f, d.long[clip] - 0.5) / 60.0, true)

func _draw_foe(d: Dictionary, p: Vector3) -> void:
	super(d, p)
	if d.get("boss", "") == "ifrit" and d.node.visible:
		var k: float = d.get("sunk", 0.0)
		d.node.scale = Vector3(1.0 + k * 0.25, maxf(0.03, 1.0 - k), 1.0 + k * 0.25)      # he melts into his own pool
