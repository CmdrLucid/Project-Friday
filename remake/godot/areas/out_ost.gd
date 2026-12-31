extends "res://outside.gd"
# Outdoors, area EAST: Helga's swamp (443 444 441), the back court of Mercator (639), the woods and the Greenmaze (460, 500 .. 573).  Story, scenes, special things of these rooms (notes: remake/lib/areas/ost.md).
# THINGS OUTDOORS WITH THE PROGRAMS OF THE ORIGINAL: what a room of this area holds beside enemies, chests, signs and trees (platforms, crates, balls, switches, statues, people) comes with its program from the
# player's ROM (tools/story_rooms.py, rooms with "story" in remake/rooms/land_<area>.json -> rooms/story.json) and is played by acts.gd.  Their pictures stand in the land for good (`stands`), so nothing appears out of nothing at a border.
const FORMS := {17: "massan_household/Vase", 19: "shrine_movers/Ball_Small", 20: "shrine_movers/Ball_Large", 21: "shrine_movers/Platform_Drip", 22: "shrine_movers/Crate_Iron", 73: "shrine_movers/Spike_Ball_Small", 74: "shrine_movers/Spike_Ball_Large",
	76: "shrine_movers/Platform_Wood", 84: "shrine_movers/Switch_Square", 85: "shrine_movers/Switch_Round", 89: "shrine_movers/Platform_Earth"}
const ROLLS := [19, 20, 74]                # their models turn about the middle
const FLOATS := [21, 76, 89, 90, 93]       # the zero of these models is where he stands
var stands := {}                           # [room, number of the thing] -> its picture in the land
var stood := {}                            # the same -> where a platform was when he left: it goes on from there

# The land stays while he is in a house or a cave, this script does not: whoever came out again found every platform and crate without its picture (the picture stood still, the platform moved unseen, no crate could be
# lifted; user 2026-12-27, 443).  So the land itself remembers which picture belongs to which thing.
func _build_landscape() -> void:
	stands = scape.own.stands
	stood = scape.own.stood
	groves = scape.own.groves
	if scape.own.stone != null and is_instance_valid(scape.own.stone): stone = scape.own.stone
	super()

func _things_of(k: int) -> Array:
	return _story_of(k).get("things", []).filter(func(t): return FORMS.has(int(t.type)))

func _fill_part(k: int) -> void:
	super(k)
	for f in _book(k).data.get("trees", []):
		if _tree_flag(k, f): continue
		var n := _model(assets_base, {"file": TREE})
		if n == null: continue
		scape.parts[k].add_child(n)
		var by: Vector3 = scape.shift(k)
		n.position = _at(f.at[0] + by.x, f.at[1] + by.y, f.at[2] + by.z) - scape.root.position
		groves[[k, int(f.i)]] = n
	if k == 564 and not _stone_gone():
		stone = _model(assets_base, {"file": "sun_lantern/Sun_Stone.glb"})
		scape.own.stone = stone
		if stone != null:
			scape.parts[k].add_child(stone)
			var on: Vector3 = scape.shift(k)
			stone.position = _at(STONE.x + on.x, STONE.y + on.y, STONE.z + on.z) - scape.root.position
	var gone := {}
	for h in _story_of(k).get("hide", []): if _hidden_by(h): gone[int(h[0])] = true
	for t in _things_of(k):
		var n := _model(assets_base, {"file": FORMS[int(t.type)] + ".glb"})
		if n == null: continue
		var holder := Node3D.new()
		scape.parts[k].add_child(holder)
		holder.add_child(n)
		n.position.y = -float(t.tall) / 2.0 if int(t.type) == 74 else -BALL_R[int(t.type)] if int(t.type) in ROLLS else float(t.tall) if int(t.type) in FLOATS else 0.0
		if int(t.type) in [84, 85]:
			var on := _model(assets_base, {"file": FORMS[int(t.type)] + "_On.glb"})
			on.visible = false
			holder.add_child(on)
		var to: Vector3 = scape.shift(k)
		holder.position = _at(t.x + to.x, t.y + to.y, t.z + to.z + (float(t.tall) / 2.0 if int(t.type) in ROLLS else 0.0)) - scape.root.position
		holder.visible = not gone.has(int(t.i)) and not t.get("hidden", false)
		stands[[k, int(t.i)]] = holder

func _story_thing(_base: String, t: Dictionary) -> void:      # acts.gd _setup_story: no person
	if not FORMS.has(int(t.type)): return
	var p := Vector3(t.x, t.y, t.z)
	var ty := int(t.type)
	var d := {"kind": "thing", "i": int(t.i), "type": ty, "pos": p, "prev": p, "home": p, "start": p, "half": float(t.half), "tall": float(t.tall), "height": float(t.tall), "dir": int(t.dir), "face": 0.0, "speed": float(t.speed), "prog": t.prog, "pc": 0, "left": -1.0,
		"on": not t.get("hidden", false), "show": 0.0 if t.get("hidden", false) else 1.0, "gone": false, "foe": ty in [73, 74], "stats": t.get("stats", [0, 1, 0]), "grav": not t.get("fly", false) and ty in [17, 18, 19, 20, 22], "fall": 0, "act": "", "lift": ty in [17, 22], "door": false, "lock": "",
		"was_hidden": t.get("hidden", false), "pressed": false, "flash": 0, "talk": -1, "talking": false, "mode": "thing", "node": stands.get([number, int(t.i)]), "in_land": true}
	if d.node == null or not is_instance_valid(d.node): d.erase("node")
	var was = stood.get([number, d.i])
	if was != null and ty in FLOATS and not t.prog.any(func(c): return c[0] in ["HideSprite", "WaitForCondition"]):
		d.pos = was[0]
		d.prev = d.pos
		d.dir = was[1]
		d.pc = was[2]
		d.left = was[3]
	if d.has("node") and d.node.get_child_count() > 1:
		d.node.get_child(0).visible = true
		d.node.get_child(1).visible = false
	things.append(d)
	slot[d.i] = d

func _move_on(to: int) -> void:
	if not carry.is_empty(): return
	for d in things:
		if d.get("in_land", false):
			stood[[number, d.i]] = [d.pos, d.dir, d.pc, d.left]
			d.erase("node")                    # its picture stays where it is
	super(to)

func _liftables() -> Array:
	return things.filter(func(d): return d.lift and d.on and d.has("node") and is_instance_valid(d.node))

func _lay_spot(p: Vector2, w: Dictionary) -> Variant:      # as in dungeon.gd
	var z := -99.0
	var r: float = w.half - 1.5
	for o in [Vector2(-r, -r), Vector2(r, -r), Vector2(-r, r), Vector2(r, r)]:
		var c = cells.get(Vector2i(floori((p.x + o.x) / 16.0), floori((p.y + o.y) / 16.0)))
		if c == null or c[1]: return null
		z = maxf(z, c[0])
	for o in things:
		if o != w and o.on and o.act == "" and absf(p.x - o.pos.x) < o.half + w.half - 1.0 and absf(p.y - o.pos.y) < o.half + w.half - 1.0 and o.pos.z < pos.z + 20.0: z = maxf(z, o.pos.z + o.tall)
	return z

func _process(dt: float) -> void:
	super(dt)
	var part := Engine.get_physics_interpolation_fraction()
	for d in things:
		if not d.get("in_land", false) or not d.has("node") or not is_instance_valid(d.node) or d.act == "held": continue
		var p: Vector3 = d.prev.lerp(d.pos, part)
		d.node.visible = d.show > 0.01 and (d.flash == 0 or d.flash % 4 < 2)
		if not d.node.visible: continue
		d.node.global_position = world.to_global(_at(p.x, p.y, p.z + (d.tall / 2.0 if d.type in ROLLS else 0.0)))
		if not d.type in ROLLS: d.node.rotation.y = d.face

# ---- the swamp (443 444): wading costs a heart every second (HandleFloorSwamp, gamelogic4.asm: strength $0100 while he stands on it, as spikes) -----------------------------------------------
var mud := {}
func _add_people(base: String) -> void:
	mud = {}
	for c in data.get("mud", []): mud[Vector2i(int(c[0]), int(c[1]))] = true
	ladders = []
	for l in data.get("ladders", []):      # "dx" / "dy" = a vine of the Greenmaze, "dir" = a real ladder (711, out of the well)
		var way: Array = l.dir if l.has("dir") else [l.dx, l.dy]
		var e := {"x": float(l.x), "y": float(l.y), "dir": [int(way[0]), int(way[1])], "low": float(l.low), "top": float(l.top), "edge": float(l.get("edge", 10.0))}
		if not l.has("dir"): e["vine"] = true
		else: e["tip"] = float(l.top) + 1.0      # the well of Verla: its posts end at the rim
		ladders.append(e)
	pits = {}
	for q in data.get("pits", []): for c in q.cells: pits[Vector2i(int(c[0]), int(c[1]))] = int(q.to)
	super(base)
	if number == 561: talk_table[0] = {"lines": ["04B4"]}      # Old Gol, the keeper (his words hang on the Sun Stone: _gol)
	_add_trees(base)

func _update_npcs() -> void:
	super()
	_update_maze()
	if not mud.is_empty() and grounded and talk_mode == "" and pos.z < 1.0 and mud.has(Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))):
		_hurt({"pos": pos + Vector3(sin(facing), cos(facing), 0) * 4.0, "type": -16, "kind": "thing", "stats": [0, 1, 0]})

func _power(d: Dictionary) -> int:         # balls of spikes, the swamp: strength of the ROM's table, one = one heart (as in dungeon.gd)
	return int(d.stats[1]) * 256 if d.kind == "thing" else super(d)

# the heap of bones in the swamp (443) and its ghosts: route.gd (_fill_nests)

# ---- the Greenmaze ------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# Flags of the original (g_AdditionalFlags): 34.0 the dance of the gnomes (563), 34.1 34.2 the one that jumps out (560, 562), 34.4 34.5 the two on the ledge (567: he pushes him off, then the hint), 34.6 hint (567),
# 34.7 the one nobody sees (567: Restoration); 36.0 the hurt dog got an EkeEke, 36.1 36.2 36.3 he leads the way (560), 36.4 whistle from Cutter, 36.5 Cutter is gone from his place, 36.6 Friday's idea with the whistle (564),
# 38.0 the whistle was heard, Cutter fells the four trees; 38.2 the Sun Stone is his; 40.5 Kayla, Ink and Wally lost in the maze (567); 13.4 13.5 all enemies of 565 / 568 beaten; 50.6 the switch of 566 stays down
const WHISTLE_AT := Rect2(35, 18, 4, 4)      # 564, cells: before the trees (ItemUseEinsteinWhistle: x $2F .. $32, y $1E .. $21)
const RANDOM_1 := ["0708", "0709", "070A", "070B"]
const RANDOM_2 := ["070C", "070D", "070E", "070F"]
var pits := {}                              # cells of a hole in the ground -> room below
var falls_to := -1
var spins := {}                             # gnome -> passes of its turn: they come and go spinning

func _ready() -> void:
	PEOPLE.merge({132: ["game/near/castle_folk/Gnome.glb", 22], 77: ["massan_animals/Dog_Hurt.glb", 10], 146: ["", 16]}, true)
	super()

func _cell() -> Vector2i: return Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))
func _condition(n: int, d: Dictionary) -> bool:
	var c := _cell()
	var in_: bool = walk_left == 0 and leaving == "" and talk_mode == ""
	match n:
		80: return in_ and c.y == 30 and c.x in [26, 27, 28]      # 563 (the original asks for one cell of the lane; here he may walk beside it)
		81: return in_ and c.x == 26 and c.y in [33, 34, 35] and pos.x >= 26 * 16 + 8      # 560
		82: return in_ and c.x >= 32 and c.y == 25              # 562
		83: return in_ and c == Vector2i(22, 25) and pos.y >= 25 * 16 + 7 and grounded      # 567, on the ledge
		84: return in_ and c.x == 43 and c.y in [8, 9, 10] and pos.z > 80.0      # 567
		85: return in_ and c == Vector2i(43, 13) and pos.x >= 43 * 16 + 6
		86: return in_ and c.x in [34, 35, 36] and c.y in [9, 10]      # 560, before the hurt dog
		87: return not (c.x in range(27, 47) and c.y in [9, 10])
		88: return vel.length() > 0.1
		89: return in_ and c.x == 23 and c.y in [9, 10]
		90: return in_ and c.y == 18 and c.x in [17, 18, 19]
		94: return in_ and c.x == 35 and c.y in range(18, 22)
		95: return range(4).all(func(k): return temp.has("1.%d" % k))
		96: return not _flag("38.2") and _bag("sun_stone") > 0
		100: return in_ and c.x == 21 and c.y in [47, 48]
	return super(n, d)

func _any_way(d: Dictionary) -> int:         # 563: the gnomes hop away where there is meadow, not into the rock; here it is chance in the original too
	if number != 563: return super(d)
	var best := -1
	var to := 0
	for k in range(chance.randi_range(0, 3), 7):
		var free := 0
		for q in range(1, 10):
			var c = cells.get(Vector2i(floori(d.pos.x / 16.0 + DIRS[k % 4].x * q), floori(d.pos.y / 16.0 + DIRS[k % 4].y * q)))
			if c == null or c[1]: break
			free = q
		if free > best:
			best = free
			to = k % 4
	return to - int(d.dir)

func _add_person(base: String, e: Dictionary) -> void:
	if number == 563:                         # two hops, then they fade: the third led through the trees and the rock beside the meadow
		e = e.duplicate(true)
		var hops := false
		for c in e.get("prog", []):
			if c[0] == "RepeatBegin" and int(c[1]) == 3:
				c[1] = 2
				hops = true
			elif hops and c[0] == "MoveNoClip": c[1] = 18
	super(base, e)

func _command(c: Array, d: Dictionary) -> bool:
	match c[0]:
		"SpinAppear", "SpinDisappear":
			var come: bool = c[0] == "SpinAppear"
			if not spins.has(d.i):
				spins[d.i] = 0
				if come: _play("magic" if sfx.has("magic") else "secret")
				if d.has("node"): d.node.visible = true
			spins[d.i] += 1
			var u: float = spins[d.i] / 36.0
			d.face += 0.5 * (1.0 - u if come else u)
			if d.has("node"): d.node.scale = Vector3.ONE * clampf(u if come else 1.0 - u, 0.02, 1.0)
			if u < 1.0: return true
			spins.erase(d.i)
			if d.has("node"):
				d.node.scale = Vector3.ONE
				d.node.visible = come
			if come: d.face = atan2(DIRS[int(d.dir)].x, DIRS[int(d.dir)].y)
			return false
	return super(c, d)

func _playback(n: int) -> void:              # ways of Nigel's that the original has recorded (InputPlayback $01086A: 41 = 98 units south, 18 east; 43 = 50 south; 44 = 18 east, 34 south)
	var to: Vector2 = {41: Vector2(18, 98), 43: Vector2(0, 50), 44: Vector2(18, 34)}.get(n, Vector2.INF)
	if to == Vector2.INF:
		super(n)
		return
	if n == 43:                               # the push: over the edge
		pushed = 26
		return
	walk_to = Vector2(pos.x, pos.y) + to
	if n == 41:                               # the very place of the original, right before the firs, looking at the dance (measured 2026-12-31)
		walk_to = Vector2(458, 566)
		walk_face = PI / 2
	if n == 44:
		walk_to = Vector2(minf(walk_to.x, 38.5 * 16.0), clampf(walk_to.y, 20.0 * 16.0, 21.5 * 16.0))
		walk_face = PI

var pushed := 0
func _says_on(lines: Array, d: Dictionary, then := Callable(), more := {}) -> void: call("_lines", lines, d, then, more)      # mercator.gd
func _chain(parts: Array, end := Callable()) -> void:      # what several say one after the other: [lines, number of the speaker (-1 = Friday, Nigel, a voice)] or a Callable
	if parts.is_empty():
		if end.is_valid(): end.call()
		return
	var p = parts[0]
	var rest := parts.slice(1)
	if p is Callable:
		p.call()
		_chain(rest, end)
		return
	_says_on(p[0], slot.get(int(p[1]), {}) if int(p[1]) >= 0 else {}, func(): _chain(rest, end))

func _scene(n: int, d: Dictionary) -> void:
	var me := int(d.get("i", -1))
	match n:
		184:                                  # the lens looks over his shoulder at the dance; from its usual place the gnomes were out of the picture (2026-12-31)
			cam_scene = Vector2(-100, -34)
			_says_on(["06ED", "06EE"], d)
		185: _says_on(["06EF", "06F0", "06F1"], d)
		186: _says_on([RANDOM_1[chance.randi_range(0, 3)]], d)
		187: _says_on([RANDOM_2[chance.randi_range(0, 3)]], d)
		189:
			pos.y = minf(pos.y, 407.5)      # the gnome stands right before him, in his way when he hops up
			_says_on(["0710"], d)
		190: _says_on(["0711", "0712"], d)
		191: _says_on(["0713", "0714", "0715"], d)
		192: _says_on(["0716", "0717", "0718"], d)
		193:                                  # he stands in the hedge and is not seen
			texts["071C"] = {"t": str(texts.get("071C", {}).get("t", "")).replace("{Item}", "Restoration")}
			if int(journey.get("bag", {}).get("restoration", 0)) >= 9: _chain([[["0719", "071A", "071B"], -1], [["071E"], -1]])
			else: _chain([[["0719", "071A", "071B"], -1], [["071C"], -1], _gets.bind("restoration"), [["071D"], -1]])
		194: _hurt_dog(d)
		195: _says_on(["06F6", "06F7"], {})
		196: _chain([[["06F8"], me], [["06F9"], -1]])
		197: _says_on(["06FD"], d)
		198: _whistle(d)
		200: _idea()
		201: _says_on(["072D"], {})
		202: _chain([[["072E"], 8], [["072F", "0730"], 7]])
		203: _chain([[["0731"], 7], [["0732"], 8], [["0733"], 7], [["0734"], -1], [["0735"], 8]])
		224: _chain([[["076A", "076B", "076C"], me], _whip.bind(d), [["076D"], 12], [["076E"], 13], [["076F"], me]])
		_: super(n, d)

func _gets(item: String) -> void:
	_bag(item, 1)
	_play("found")

func _whip(d: Dictionary) -> void:
	_play("sword")
	if d.get("ap") and d.ap.has_animation("Whip"):
		d.ap.play("Whip", 0.1)
		d.clip = "Whip"

func _hurt_dog(d: Dictionary) -> void:        # CSA_00C2, CS_00A5: yes, or no and once more; without an EkeEke in the bag she sends him to get one
	for l in ["06F4", "06FC"]: texts[l] = {"t": str(texts.get(l, {}).get("t", "")).replace("{Item}", "EkeEke")}
	facing = atan2(d.pos.x - pos.x, d.pos.y - pos.y)
	var ask := {"yes": [], "no": []}
	_says_on(["06F2", "06F3", "06F4"], {}, func():
		if talk_yes:
			_heal_dog(d)
			return
		_says_on(["06FA"], {}, _second_answer.bind(d), ask), ask)

func _second_answer(d: Dictionary) -> void:
	if talk_yes: _heal_dog(d)
	else: _says_on(["06FB"], {})

func _heal_dog(d: Dictionary) -> void:
	if int(journey.get("bag", {}).get("ekeeke", 0)) <= 0:
		_says_on(["06FC"], {})
		return
	_says_on(["06F5"], {}, func():
		_bag("ekeeke", -1)
		_play("heal")
		_set_flag("36.0")
		_vanish(d))

func _whistle(_d: Dictionary) -> void:         # Cutter gives Nigel the whistle (CSA_00C6)
	texts["0702"] = {"t": str(texts.get("0702", {}).get("t", "")).replace("{Item}", "Einstein Whistle")}
	_chain([[["06FE"], 1], [["06FF"], -1], [["0700"], 1], [["0701"], -1], [["0702"], 1], _gets.bind("whistle"), [["0703"], 1], [["0704"], -1], [["0705", "0706"], 8], [["0707"], 1]], func():
		_set_flag("36.4")
		_put_flag(1, 0, true))

func _idea() -> void:                         # 564, before the trees (CSA_00C8): only who has the whistle gets the idea
	texts["071F"] = {"t": str(texts.get("071F", {}).get("t", "")).replace("{Item}", "Sun Stone")}
	if int(journey.get("bag", {}).get("whistle", 0)) <= 0:
		_says_on(["071F", "0720", "0726"], {})
		return
	_says_on(["071F", "0720", "0721", "0722", "0723", "0724", "0725"], {}, func(): _set_flag("36.6"))

func _gol(d: Dictionary) -> void:              # CS_003A: first who he is (flag 26.7), then his hint about the woods; with the stone in the bag he offers his place
	for l in ["04B2", "04BA", "04BB"]: texts[l] = {"t": str(texts.get(l, {}).get("t", "")).replace("{Item}", "Sun Stone")}
	if int(journey.get("bag", {}).get("sun_stone", 0)) > 0 or _flag("38.2"):
		_says_on(["04BB", "04BC"], d)
		return
	var first := ["04B4"] if _flag("26.7") else ["04B0", "04B1", "04B2", "04B3", "04B4"]
	_set_flag("26.7")
	_says_on(first, d, Callable(), {"yes": ["04B5", "04B6", "04B7", "04B8", "04B9", "04BA"], "no": ["04BA"]})

# Record pickup immediately. Condition 96 also covers older saves with the stone in the bag.
const STONE := Vector3(568, 168, 16)
var stone: Node3D
func _stone_gone() -> bool: return _flag("38.2") or int(journey.get("bag", {}).get("sun_stone", 0)) > 0

# Cutter and Einstein wait for the persistent whistle flag. Only start their
# programs on the visit when they can still hear it for the first time.
func _story_of(room: int) -> Dictionary:
	var story := super(room)
	if room != 564 or story.is_empty() or not (_flag("38.0") or _stone_gone()): return story
	var visit := story.duplicate()
	visit.things = story.things.filter(func(t): return int(t.i) not in [6, 7, 8])
	return visit

func _stone_in_reach(touch: bool) -> bool:
	if number != 564 or _stone_gone() or talk_mode != "" or held or not grounded or not carry_free(): return false
	var to_stone := Vector2(STONE.x - pos.x, STONE.y - pos.y)
	# Between the two pillars. On contact facing does not matter. The
	# action button also reaches from the neighbouring tile in the aisle.
	if absf(pos.z - STONE.z) > 8.0 or absf(to_stone.y) > 12.0: return false
	if to_stone.length() > 13.0:
		if touch or to_stone.length() > 25.0: return false
		if to_stone.dot(Vector2(sin(facing), cos(facing))) <= 0.0: return false
	return true

func _person_ahead() -> bool:
	return _stone_in_reach(false) or super()

func _pick_stone(touch := false) -> bool:
	if not _stone_in_reach(touch): return false
	if is_instance_valid(stone):
		_begin_lift({"node": stone, "pos": STONE, "face": stone.rotation.y, "type": 222})
	else:
		_found_stone()
	return true

func _found_stone() -> void:
	_gets("sun_stone")
	_set_flag("38.2")
	texts["found_sun_stone"] = {"t": "Found Sun Stone."}
	_says_on(["found_sun_stone"], {}, func():
		if is_instance_valid(stone): stone.visible = false
		carry = {}
		carry_act = "")

func _try_talk() -> void:
	if _pick_stone(): return
	super()
	if number == 561 and not talk_npc.is_empty() and int(talk_npc.get("talk", -1)) == 0 and talk_mode != "": _gol(talk_npc)
	if number == 560 and not talk_npc.is_empty() and int(talk_npc.get("i", -1)) == 1 and not _flag("36.4") and talk_mode != "": _whistle(talk_npc)

func _quick(item: String) -> void:
	if item != "whistle":
		super(item)
		return
	if int(journey.get("bag", {}).get("whistle", 0)) <= 0: return
	if number != 564 or _flag("38.0") or not WHISTLE_AT.has_point(Vector2(_cell())) or talk_mode != "" or held:
		_play("move")
		return
	held = true
	_play("whistle" if sfx.has("whistle") else "secret")      # there the picture changes to Cutter's place (560) while they speak; here they are only heard, in the distance
	get_tree().create_timer(1.6).timeout.connect(func(): _says_on(["0727", "0728", "0729", "072A", "072B", "072C"], {}, func():
		_set_flag("38.0")))

func _update_maze() -> void:
	_back_door()
	if number == 564:
		_felling()
		if carry_act == "hold" and carry.get("type") == 222:
			if not _stone_gone(): _found_stone()
		else:
			_pick_stone(true)
	if pushed > 0:
		pushed -= 1
		pos.y = minf(pos.y + 2.0, 455.0)          # into the lower lane, not into the hedge behind it
		if pushed == 0: _play("hurt")

# enemies that stay beaten for good once all of them are down ("foes_until": flag set by a program of the room: 565, 568); chests that come only then: outside.gd
func _alive() -> int: return super() + coming.size()      # who still has to take his place counts as well
func _book(n: int) -> Dictionary:
	var b: Dictionary = super(n)
	if b.data is Dictionary and b.data.has("foes_until") and _flag(str(b.data.foes_until)) and not b.data.foes.is_empty() and n != number: b.data.foes = []
	return b

func _exits() -> void:
	if _by_door(): return
	if not pits.is_empty() and leaving == "" and walk_left == 0 and grounded and rail.is_empty() and pits.has(_cell()) and pos.z <= float(cells[_cell()][0]) + 0.5:
		var to: int = pits[_cell()]
		if _dun_built(to):
			falls_to = to
			to_dun = to
			_leave(Areas.scene(to), Vector2.ZERO)
			return
	super()

func _arrive_here() -> void:                 # up the vine out of a cave: he stands at the edge of the hole
	if journey.get("vine", false) and not data.get("ladders", []).is_empty():
		journey.erase("vine")
		var l: Dictionary = data.ladders[0]
		_arrive(Vector2(l.x + l.dx * 10.0, l.y + l.dy * 10.0), Vector2(l.dx, l.dy), 0)
		pos.z = l.top
		prev_pos = pos
		return
	super()

func _pack() -> Dictionary:
	var j := super()
	j.erase("vine")
	if falls_to >= 0: j.fall = [pos.x, pos.y]
	falls_to = -1
	return j

# ---- sacred trees (75): only a sword with the Axe Magic cuts them (460 the way north, 570 the way south, 592 the cave of Massan); those of 564 are felled by Cutter; flags 46.5 46.6 47.2 .. 47.6 (table SacredTreeFlags) ------------------------------
const TREE := "massan_square/Sacred_Tree.glb"
var groves := {}                            # [room, number] -> its picture in the land
func _tree_flag(k: int, f: Dictionary) -> bool: return _flag(str(f.flag)) or k == 564 and _flag("38.0") and not held
func _add_trees(_base: String) -> void:
	for f in data.get("trees", []):
		if _tree_flag(number, f): continue
		var p := Vector3(f.at[0], f.at[1], f.at[2])
		var d := {"kind": "thing", "i": 300 + int(f.i), "type": 75, "pos": p, "prev": p, "home": p, "half": 8.0, "tall": 64.0, "height": 64.0, "dir": 0, "face": 0.0, "speed": 0.0, "prog": [["Pause", 0]], "pc": 0, "left": -1.0, "on": true, "show": 1.0, "gone": false, "foe": false, "stats": [1, 0, 0],
			"grav": false, "fall": 0, "act": "", "lift": false, "door": false, "lock": str(f.flag), "pressed": false, "flash": 0, "talk": -1, "talking": false, "mode": "thing", "tree": int(f.i)}
		things.append(d)
		slot[d.i] = d

func _fell_tree(d: Dictionary) -> void:
	if d.gone: return
	d.on = false
	d.gone = true
	_set_flag(d.lock)
	_play("smash")
	var n: Node3D = groves.get([number, d.tree])
	if n != null and is_instance_valid(n):
		var t := create_tween()
		t.tween_property(n, "rotation:x", 1.45, 0.7).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		t.tween_property(n, "scale", Vector3.ONE * 0.02, 0.5)
		t.tween_callback(func(): if is_instance_valid(n): n.visible = false)

var felling := -1.0
func _felling() -> void:                    # Cutter swings his axe: one tree after the other falls (programs 475 .. 478: 0, 45, 90, 135 passes after his flag)
	if felling < 0.0:
		if temp.has("1.1") and not _flag("47.5"): felling = 0.0
		return
	felling += TEMPO
	for q in [[5, 0.0], [4, 45.0], [3, 90.0], [2, 135.0]]:
		if felling > q[1] and slot.has(300 + q[0]): _fell_tree(slot[300 + q[0]])
	if felling > 140.0: felling = -1.0

func _strike() -> void:                    # the stroke of the sword meets a sacred tree
	super()
	if stroke_cut == "" or int(journey.get("bag", {}).get("axe_magic", 0)) <= 0 or not number in [460, 570, 592]: return
	var ahead := Vector2(sin(facing), cos(facing))
	for d in things:
		if d.type != 75 or d.gone or absf(d.pos.z - pos.z) > 30.0: continue
		var to := Vector2(d.pos.x - pos.x, d.pos.y - pos.y)
		if to.dot(ahead) > 0.0 and to.dot(ahead) < 40.0 and absf(to.cross(ahead)) < 16.0: _fell_tree(d)

# ---- Mercator, behind the castle: the back door and the fountain (638), the court with the button (639, 640) -------------------------------------------------------------------------------
# The back door is shut and takes a key, once and for all (floor type $1B, table $0050B8: flag 7.6).  In 640 a button high on the crates (flag 14.1, area kerker): the water of the fountain runs off (RoomGfxSwapFlags $004FEA: room 638,
# flag 14.1), the lady stands between the pillars, two steps lead down to the way into the tunnel (645).
const DRY := [[12, 9, 2], [12, 10, 1], [12, 11, 0], [12, 12, 0], [12, 13, 0], [13, 9, 0], [13, 10, 0], [13, 11, 0], [13, 12, 0], [13, 13, 0], [14, 9, 0], [14, 10, 0], [14, 11, 0], [14, 12, 0], [14, 13, 0], [15, 9, 0], [15, 10, 0], [15, 11, 0], [15, 12, 0], [15, 13, 0], [16, 9, 0], [16, 10, 0], [16, 11, 0], [16, 12, 0], [16, 13, 0], [14, 8, 0]]
var knocks := 0
# The castle wall stood on open ground in two places (checked wall model by wall model against the walk maps, user 2026-12-30: 'Stellen, wo man von aussen noch reinglitschen kann'): the wall north of the way from the
# castle gate to the market, and the west wall behind the castle.  [first, last cell x, first, last y] seen from 630; every room that knows these cells shuts them.
const WALLS_SHUT := [[47, 63, 1, 1], [83, 83, -18, -12]]
const WALL_ROOMS := [630, 633, 638, 454, 31]
func _shut_walls(n: int, out: Dictionary) -> void:
	if not n in WALL_ROOMS or scape == null or not scape.has(n) or not scape.has(630): return
	var a: Array = scape.info.rooms["630"]
	var b: Array = scape.info.rooms[str(n)]
	var by := Vector2i(roundi((a[0] - b[0]) / 16.0), roundi((a[1] - b[1]) / 16.0))
	for w in WALLS_SHUT: for x in range(w[0], w[1] + 1): for y in range(w[2], w[3] + 1): out[Vector2i(x, y) + by] = [208.0 + a[2] - b[2], true]
func _state_of(n: int) -> bool: return _flag("14.1") if n == 638 else super(n)
func _cells_of(n: int, d: Dictionary) -> Dictionary:
	var out: Dictionary = super(n, d)
	if n == 638 and _flag("14.1"): for c in DRY: out[Vector2i(c[0], c[1])] = [c[2] * 16.0, false]
	_shut_walls(n, out)
	return out

func _items_of(k: int) -> Array:
	var list: Array = super(k)
	if k != 638 or not _flag("14.1"): return list
	var out := []
	for i in list:
		if str(i[0]).ends_with("Fountain_Lady.glb") and not i[1] is String: out.append([i[0], 184, 184, 48, i[4], i[5]])
		else: out.append(i)
	out.append(["ost_things/Fountain_Dry.glb", 232, 184, 0, 0.0, 1.0])
	return out

const CAP := """
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_always, cull_disabled, shadows_disabled;
void fragment() { ALBEDO = vec3(0.0); ALPHA = 0.0; }
"""
func _put_item(k: int, i: Array) -> void:
	super(k, i)
	if k == 638 and _flag("14.1") and str(i[0]).ends_with("Fountain_Lady.glb") and scape.parts.has(k): _no_jet(scape.parts[k].get_child(-1))
	if k != 638 or not str(i[0]).ends_with("Fountain_Dry.glb") or not scape.parts.has(k): return
	var m := MeshInstance3D.new()              # the water of the land lies in the basin as well: a lid that is not seen keeps it out of the picture (drawn before the water, only its depth)
	var p := PlaneMesh.new()
	p.size = Vector2(80, 80)
	m.mesh = p
	var mat := ShaderMaterial.new()
	mat.shader = Shader.new()
	mat.shader.code = CAP
	mat.render_priority = -100
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	scape.parts[k].get_child(-1).add_child(m)
	m.position.y = 40.5
	_way_into_hill(scape.parts[k].get_child(-1))

# the way into the tunnel (645) at the back of the basin: the earth of the land filled the opening and stood before the foot of the wall, it looked like a wall of rock (user 2026-12-30)
func _way_into_hill(basin: Node3D) -> void:
	var stone: Material = null
	for q: MeshInstance3D in basin.find_children("*", "MeshInstance3D", true, false):
		if stone == null and q.mesh != null and q.mesh.get_surface_count() > 0 and str(q.name).begins_with("Fountain"): stone = q.mesh.surface_get_material(0)
	var black := StandardMaterial3D.new()
	black.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	black.albedo_color = Color(0.008, 0.008, 0.012)
	var put := func(from: Vector3, to: Vector3, mat: Material) -> void:
		var b := MeshInstance3D.new()
		var box := BoxMesh.new()
		box.size = (to - from).abs()
		b.mesh = box
		b.material_override = mat
		b.position = (from + to) / 2.0
		b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		basin.add_child(b)
	put.call(Vector3(-8, 0, -42), Vector3(8, 35.5, -39.2), black)      # x, height, z of the basin; its back wall stands at z -40
	if stone == null: return
	var course: Material = stone.duplicate()
	if course is StandardMaterial3D:
		course.uv1_triplanar = true
		course.uv1_scale = Vector3.ONE / 32.0
	put.call(Vector3(-24, 0, -40), Vector3(-10.6, 13, -37.6), course)      # a course of stones along the foot, over the earth
	put.call(Vector3(10.6, 0, -40), Vector3(40, 13, -37.6), course)
	put.call(Vector3(-11.4, 0, -40), Vector3(-8, 38, -36.8), course)      # jambs and lintel: a way in, to be seen from afar
	put.call(Vector3(8, 0, -40), Vector3(11.4, 38, -36.8), course)
	put.call(Vector3(-12.4, 35.4, -40), Vector3(12.4, 41, -36.4), course)

func _no_jet(lady: Node3D) -> void:       # no water runs any more: her jet (material flow_stream, flow.gd) and its rings go
	for n in lady.find_children("*", "GeometryInstance3D", true, false): if not str(n.name).begins_with("Fountain"): n.visible = false
	for m: MeshInstance3D in lady.find_children("*", "MeshInstance3D", true, false):
		var none := StandardMaterial3D.new()
		none.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		none.albedo_color = Color(0, 0, 0, 0)
		for n in m.mesh.get_surface_count():
			var mat := m.mesh.surface_get_material(n)
			if mat != null and mat.resource_name == "flow_stream":
				m.set_surface_override_material(n, none)

func _back_door() -> void:                  # 638: he pushes against it
	if number != 638 or _flag("7.6") or leaving != "" or walk_left > 0 or talk_mode != "" or not grounded: return
	if pos.x > 106.0 or absf(pos.y - 152.0) > 9.0 or sin(facing) > -0.7 or _stick().length() < 0.3 and script_steps.is_empty():
		knocks = 0
		return
	knocks += 1
	if knocks != 16: return
	if _bag("key") > 0:
		_bag("key", -1)
		_set_flag("7.6")
		_play("gate")
		_tile_swap(2, {})
	else: _say("Verschlossen: hier fehlt ein Schluessel.")

# A way through a door between two rooms of the land that do not touch (638 / 639): with a fade, as into a house ("door" of the exit)
func _over_the_border() -> int:
	for e in data.exits:
		if e.has("door") and Rect2(e.zone[0], e.zone[1], e.zone[2], e.zone[3]).grow(16.0).has_point(Vector2(pos.x, pos.y)): return 0
	return super()
func _by_door() -> bool:
	if leaving != "" or walk_left > 0 or not armed: return false
	for e in data.exits:
		if not e.has("door") or not Rect2(e.zone[0], e.zone[1], e.zone[2], e.zone[3]).has_point(Vector2(pos.x, pos.y)) or number == 638 and not _flag("7.6"): continue
		to_out = int(e.to)
		which = 0
		if number == 638: _tile_swap(2, {})      # it swings open (mercator.gd)
		_leave("res://route.tscn", -Vector2(e.dir[0], e.dir[1]))
		return true
	return false
