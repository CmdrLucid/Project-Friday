extends "res://areas/brunnen.gd"
# THE LAKE SHRINE FROM INSIDE (rooms 291 .. 354; facts, flags and state: remake/lib/areas/see.md, rooms: remake/lib/areas/see.py).  The programs of the original run in acts.gd; warp plates are Mir's (mir.gd: 305 - 334),
# plates, enemies that wait and the goddess come from the well (brunnen.gd).  Here: golems of stone one can stand on (they are things, not people), the four that carry him round (301 332 351), balls on their heads (323),
# guards that wake with a flag (306 339), the unicorns and the duke on their way (308 293 333), the three unicorns (346), the duke's fight and Zak (348), things that lie about (318 333 344), the Record Book (305).
const STONE := {119: 188, 146: 189, 147: 190, 148: 191, 139: 188}      # a golem that is no enemy: a thing of its own number
const GOLEM := {188: "game/near/monsters/Golem_Green", 189: "game/near/monsters/Golem_Green", 190: "game/near/monsters/Golem_White", 191: "game/near/monsters/Golem_Gold"}
const LIES := {192: ["ekeeke", "massan_items/EkeEke.glb", "Found EkeEke.", 0.62], 194: ["ice_sword", "see_things/Ice_Sword.glb", "Found the Ice Sword.", 1.0], 203: ["shell_breast", "nigel_armours/Shell_Breast.glb", "Found the Shell Breast.", 0.9],
	227: ["record", "massan_items/Book_Record.glb", "", 0.9]}
var LIES_MORE := {}                     # an area that builds on this one: more of them (mine.gd)
const LOOK_SEE := {
	147: {"pace": 0.6, "from": 32.0, "high": 36.0, "notice": 220.0, "see": [160.0, 96.0, 96.0], "rate": {"Attack": 1.3}, "strikes": [["Attack", 0.0, 32.0, 16.0, 1.0, ""]]},
	# EnemyAI_Duke $1ACAB4 (watched state by state 2026-12-31): he guards half of the time (126 of 1000 in every pass within 80, 40 passes long, nothing harms him then), runs at him with the sword from 80 .. 112 (40 passes twice as fast), steps in with a stroke from
	# 32 .. 48, near he always strikes, half of the time out of a hop; his sword harms almost at once (no windup) and for 24 passes, reach 41
	112: {"pace": 0.75, "from": 34.0, "high": 34.0, "notice": 400.0, "see": [400.0, 400.0, 400.0], "lasts": 32.0, "strikes": [["Rush", 80.0, 112.0, 16.0, 0.087, "long"], ["Block", 0.0, 80.0, 16.0, 0.126, ""], ["Attack", 32.0, 48.0, 8.0, 0.044, "step"], ["Attack", 0.0, 40.0, 8.0, 1.0, [["hop", 0.5], ["step", 1.0]]]]}}
const DUKE := 112
var finds: Array = []
var priest_said := false

func _init() -> void:
	super()
	for t in STONE: PEOPLE.erase(t)
	PEOPLE[40] = ["game/near/monsters/Unicorn_Green.glb", 34]      # the unicorn troopers of the scenes
	for t in GOLEM: forms[t] = GOLEM[t]
	forms.merge({114: "shrine_movers/Platform_Stone", 22: "shrine_movers/Crate_Iron"}, true)
	fighters.merge({144: "monsters/Bone_Heap.glb", 145: "monsters/Bone_Heap.glb", 6: "orc", 8: "monsters/Worm_Red.glb", 24: "monsters/Ninja_Red.glb", 30: "monsters/Knight_White.glb", 40: "monsters/Unicorn_Green.glb", 45: "monsters/Mimic_Brown.glb", 56: "monsters/Mushroom_Black.glb", 60: "slime", 130: "slime",
		131: "slime", 139: "monsters/Golem_Green.glb", 146: "monsters/Golem_Green.glb", 147: "monsters/Golem_White.glb", 148: "monsters/Golem_Gold.glb", 112: "duke/Duke.glb"}, true)

func _room_vars() -> Array: return super() + ["finds"]

func under_floor(_n: int) -> Array: return []      # the rooms are built whole as drawn, with their own water (338 342) over black

func _build_training() -> Array:
	var items := super()
	for c in data.get("candles", []):          # as tibor.gd: they belong to their wall and go with it
		var n := _model(assets_base, {"file": "thieves_things/Wall_Candle.glb"})
		if n == null: break
		var t: float = c[2] * 16.0
		n.position = _at(t, c[1] * 16.0, c[3]) if c[0] == "N" else _at(c[1] * 16.0, t, c[3])
		n.rotation.y = 0.0 if c[0] == "N" else PI / 2
		world.add_child(n)
		if walls.has(c[4]): walls[c[4]].parts.append_array(_meshes(n))
	return items

func _read_room() -> void:
	super()
	for e in data.things:
		var t := int(e.type)
		if STONE.has(t) and t != 139 and not e.foe and not _wakes_later(e): e.type = STONE[t]
		if t == 139 and not e.foe: e.type = STONE[t]      # a hostile one (310 321 324, labyrinth 365 385) is an enemy with one heart: dungeon.gd BREAKS
	if number == 348 and _flag("42.5"): data.things = []

func _wakes_later(e: Dictionary) -> bool: return e.prog.any(func(c): return c[0] == "MakeHostile")

func _build_environment() -> void:
	super()
	if cave != null: return
	for n in get_children():                 # the light of the waterfall shrine
		if n is WorldEnvironment:
			n.environment.ambient_light_color = Color(0.60, 0.70, 0.82)
			n.environment.ambient_light_energy = 0.46
		elif n is DirectionalLight3D: n.light_color = Color(0.90, 0.95, 1.0)

func _update_label() -> void:
	super()
	if label != null and label.text != "": label.text = label.text.replace("Brunnen", "Seeschrein")

# the lights of the original's walls are bowls of fire on posts now: tools/cavern.py

# ---- things ------------------------------------------------------------------------------------------------------------------------------
func _add_thing(base: String, e: Dictionary) -> void:
	var t := int(e.type)
	if (LIES.has(t) or LIES_MORE.has(t)):
		_lay_out(base, e)
		return
	super(base, e)
	if not slot.has(int(e.i)): return
	var d: Dictionary = slot[int(e.i)]
	if GOLEM.has(t) and d.has("node"):       # as hewn: he stands still, one may stand on his head
		d.face = atan2(DIRS[int(e.dir)].x, DIRS[int(e.dir)].y)
		var ap := _find_player(d.node)
		if ap and ap.has_animation("Stand"):
			ap.play("Stand")
			ap.seek(0.0, true)
			ap.pause()
	if t == 19 and e.lift: d.merge({"lift": true, "grav": true}, true)

func _lay_out(base: String, e: Dictionary) -> void:
	var g: Array = LIES.get(int(e.type), LIES_MORE.get(int(e.type)))
	var key := "see_%d_%d" % [int(data.get("base", number)), int(e.i)]
	if _flag(key) or ARMOURS.has(g[0]) and g[0] in journey.get("own", []) or g[0] == "ice_sword" and _bag("ice_sword") > 0: return
	var n := _model(base, {"file": g[1]})
	if n == null: return
	world.add_child(n)
	n.scale = Vector3.ONE * g[3]
	n.position = _at(e.x, e.y, e.z)
	finds.append({"node": n, "at": Vector3(e.x, e.y, e.z), "what": g, "key": key})

func _update_npcs() -> void:
	super()
	if talk_mode != "" or held or not grounded or leaving != "" or walk_left > 0: return
	for q in finds:
		if Vector2(pos.x - q.at.x, pos.y - q.at.y).length() > 14.0 or absf(pos.z - q.at.z) > 20.0:
			q.erase("asked")
			continue
		if q.what[0] == "record":              # the Record Book of the dead priest: the journey is written down
			if q.get("asked", false): return
			q.asked = true
			_ask_words("Record your journey in the book?", func(yes: bool):
				if yes: _record())
			return
		finds.erase(q)
		q.node.queue_free()
		_play("found")
		if ARMOURS.has(q.what[0]):
			var own: Array = journey.get("own", [])
			own.append(q.what[0])
			journey.own = own
		else: _give(q.what[0])
		_set_flag(q.key)
		_say(q.what[2])
		print("see: took %s" % q.what[0])
		return

# ---- conditions ------------------------------------------------------------------------------------------------------------------------------
func _condition(n: int, d: Dictionary) -> bool:
	match n:
		45: return grounded and things.any(func(q): return q.on and q.type != 81 and _rides(q))      # TA_2D: he stands on something that moves
		6: return not _on_top(d)
		107: return not rival_.is_empty() and rival_.health < 100 * 256
		108: return true
	return super(n, d)

func _command(c: Array, d: Dictionary) -> bool:
	if c[0] == "NudgeUp":                     # 292: the stone in the middle comes up a little and closes the hole
		if d.pos.z >= d.home.z + 0.9: return false
		_shift(d, Vector3(0, 0, 0.25))
		return true
	return super(c, d)

func _run(d: Dictionary) -> void:          # HiCutscene n = scene 256 + n
	var prog: Array = d.script if d.has("script") else d.get("prog", [])
	if int(d.get("pc", 0)) < prog.size() and prog[d.pc][0] == "HiCutscene" and int(prog[d.pc][1]) in [12, 63, 64, 65, 66]:
		if talk_mode != "": return
		var n := int(prog[d.pc][1])
		d.pc += 1
		d.left = -1.0
		match n:
			12:                                    # CSA_010C: whoever is an enemy in this room is none any more (304)
				for f in foes: f.calm = true
			63: _say_then(["0835", "0836", "0837", "0838"], d)
			64: _say_then(["0839"], d)
			65: _say_then(["083A", "083B", "083C", "083D", "083E"], d)
			66: _say_then(["083F", "0840"], d)
		return
	super(d)

# ---- enemies ---------------------------------------------------------------------------------------------------------------------------------
func _add_fighter(base: String, e: Dictionary) -> void:
	if int(e.type) == 40 and number != 346 and not e.foe:      # the unicorns of the scenes walk as people (those of 386 in the labyrinth are enemies from the start)
		_add_person(base, e)
		return
	if int(e.type) == DUKE and not e.foe:
		_add_person(base, e)
		return
	var before := foes.size()
	super(base, e)
	if foes.size() == before: return
	var d: Dictionary = foes[-1]
	if LOOK_SEE.has(d.type) or d.type in [146, 148]:
		d.look = LOOK_SEE.get(d.type, LOOK_SEE[147])
		d.height = d.look.high
	if d.has("perch"):                        # 306 339: they stand on the floor like statues until the flag comes, and again when it goes
		var g = _cell_top(e.x, e.y)
		if g != null and (absf(float(g) - float(e.z)) < 2.0 or number < 270 or number > 290):      # only in the well (284 286) they leap out of niches; the golem of 138 stands on his ledge
			d.floor = float(g)
			d.pos.z = d.floor
			d.prev = d.pos
			d.erase("perch")
			d.calm = true
			d.asleep = "%d.%d" % [e.prog[0][1], e.prog[0][2]]
	if d.type == DUKE: _duke_ready(d)
	if d.type == 40 and number == 346:         # 346: quiet for four seconds, then three unicorns come down from the ceiling (Pause 20, Pause4s, sound 84, EnableGravity) and fight at once; until then nobody sees them (user 2026-12-26: 'warum schweben da Einhoerner?')
		d.calm = false
		d.above = 260.0

func _is_set(f: String) -> bool: return temp.has(f) or _flag(f)
func _move_foe(d: Dictionary, to: Vector2) -> void:
	if d.has("asleep"):
		var on := _is_set(d.asleep)
		if d.calm == on:
			d.calm = not on
			_act(d, "Stand")
			d.wait = 10
		if not on:
			d.prev = d.pos
			return
	if d.get("spared", false): return
	if d.has("above"):
		d.above -= 1.0
		d.prev = d.pos
		if d.above > 0.0: return
		d.erase("above")
		if d == foes.filter(func(f): return f.type == 40)[0]: _play("fall")
	super(d, to)
	if d.type == DUKE and d.act == "Attack" and d.f == 1.0: _play("sword")

func _draw_foe(d: Dictionary, p: Vector3) -> void:
	super(d, p)
	if d.type == 40 and d.has("node") and not _out(d): d.node.visible = not d.has("above")
	if d.has("above") and d.get("shade") is Node3D: d.shade.visible = false

func _down(d: Dictionary) -> bool: return d.has("above") or d.get("asleep", "") != "" and d.calm or d.get("spared", false) or super(d)

# ---- 348: the duke; beaten below 100 of his strength he gives in, Zak carries Nigel and Friday away from him: Mir's room (CSA_00F2 .. 00F6), flag 42.5 ----------------------------------------
var rival_ := {}
var duel := -1
func _duke_ready(d: Dictionary) -> void:
	rival_ = d
	d.calm = true
	duel = 0

func _fell(d: Dictionary) -> void:
	if d.get("type", 0) == DUKE and d.has("look"):
		d.health = maxi(d.health, 256)
		return
	super(d)

func _physics_process(dt: float) -> void:
	super(dt)
	if number != 348 or duel < 0 or rival_.is_empty() or leaving != "" or walk_left > 0 or talk_mode != "": return
	if duel == 0:
		duel = 1
		rival_.face = atan2(pos.x - rival_.pos.x, pos.y - rival_.pos.y)
		_say_then(["0779", "077A"], {}, func(): duel = 2)
	elif duel == 2:
		duel = 3
		rival_.calm = false
		rival_.chase = true
		_scene_song("47", true)
		print("see: the duke fights, health %d" % (int(rival_.health) / 256))
	elif duel == 3 and rival_.health < 100 * 256:
		duel = 4
		rival_.calm = true
		rival_.spared = true
		rival_.act = "Stand"
		rival_.f = 0.0
		held = true
		for c in things: if c.type == 18: c.grav = true      # his chests come down (57.5)
		_say_then(["077B"], {}, func(): duel = 5)
	elif duel == 5:
		duel = 6
		_say_then(["077C", "077D", "077E", "077F"], {}, func(): duel = 7)
	elif duel == 7:
		duel = 8
		held = false
		_set_flag("42.5")
		_set_life(_hud_values()[1])
		print("see: the duke is beaten, on to Mir")
		journey.see_end = true
		to_dun = 784
		_leave(Areas.scene(784), Vector2.ZERO)

func _act(d: Dictionary, what: String) -> void:
	if d.get("type", 0) == DUKE and d.has("look") and what == "Hit":      # a boss, as Quake: no stroke stops his own, and he flinches only now and then
		if d.act in ["Attack", "Block"] or pass_no - int(d.get("flinched", -999)) < 150: return
		d.flinched = pass_no
	super(d, what)

func _show_foe(d: Dictionary, now: float) -> void:      # his sword comes down while he runs
	super(d, now)
	if d.get("type", 0) != DUKE or d.act != "Rush" or now < 10.0 or not d.has("ap"): return
	d.ap.play("Attack")
	d.ap.seek(clampf(remap(now, 10.0, 17.0, 2.0, d.hit_at) if now < 17.0 else d.hit_at + (now - 17.0) * 0.25, 0.0, d.long.Attack - 0.5) / 60.0, true)

func _reach_up() -> float: return 40.0       # 323 330: he sets the balls and the crate on the heads of the golems (36 high), there the load leaves his hands above his own head

# 331: four plates in pits, three worms and he himself.  There they wander till they fall into one, and none jumps out again; here they come after him under the ground, so he leads them over the pits:
# one falls into each and stays on its plate.
const PIT := 20.0
func _climbs(d: Dictionary) -> bool: return super(d) if number != 331 else d.floor > PIT and d.push.length() < 0.6
func _door_room() -> float: return 6.0 if number == 331 else -1000.0 if number == 348 else 34.0      # 331: else the four passages shut the ways to the pits; 348: the duke may step into the doorway, else he stood wedged at its corner and only guarded while Nigel stood beside it
func _pit_plate(x: float, y: float) -> Dictionary:
	for t in things: if t.type == 81 and absf(t.pos.x - x) < 24.0 and absf(t.pos.y - y) < 24.0: return t
	return {}
func _slide(d: Dictionary, v: Vector2) -> bool:
	if number != 331 or not d.has("floor"): return super(d, v)
	var p := _pit_plate(d.pos.x + v.x, d.pos.y + v.y)
	if d.floor < PIT:                       # it lies on its plate
		if not p.is_empty():
			d.pos.x = move_toward(d.pos.x, p.pos.x, 0.5)
			d.pos.y = move_toward(d.pos.y, p.pos.y, 0.5)
		return false
	var taken := not p.is_empty() and foes.any(func(o): return o != d and not _out(o) and o.get("floor", 99.0) < PIT and _pit_plate(o.pos.x, o.pos.y) == p)
	if taken:                               # round it
		var off := Vector2(d.pos.x - p.pos.x, d.pos.y - p.pos.y)
		if off.dot(v) <= 0.0: v = (off if off.length() > 1.0 else -v).normalized().rotated(1.2) * v.length()
	elif not p.is_empty() and _cell_top(d.pos.x, d.pos.y) == 16.0: v = Vector2(p.pos.x - d.pos.x, p.pos.y - d.pos.y).limit_length(maxf(v.length(), 0.5))      # over the edge already: it goes down
	var went: bool = super(d, v)
	if taken and d.has("new_floor"):        # three came over it together: only the first one falls in
		d.erase("new_floor")
		d.erase("hop_n")
	return went
