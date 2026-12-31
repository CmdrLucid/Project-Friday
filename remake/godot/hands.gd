extends "res://route.gd"
# What Nigel does with his hands outside the houses (2026-12-23, first used in the shrines, dungeon.gd): opening chests and lifting, carrying, setting down and throwing things that can stand on a switch.
# Chests as in room.gd (chest.gd, X opens and takes), carrying with the clips of shop.gd (PickUp, Carry, CarryWalk, PutDown).
# A thing he can lift is a Dictionary with node, pos, half, tall and act ("" = stands by itself, "held", "flies"); dungeon.gd moves it when it stands.
const Chest := preload("res://chest.gd")
const ITEMS := {"ekeeke": {"file": "massan_items/EkeEke.glb", "text": "Found EkeEke."}, "life_stock": {"file": "massan_items/Life_Stock.glb", "text": "Found Life Stock."}, "key": {"file": "shrine_key/Key.glb", "text": "Found a key."},
	"armlet": {"file": "kerker_things/Armlet.glb", "text": "Found the Armlet."}, "gold": {"file": "money_bag/MoneyBag.glb", "text": "Found %d golds."}, "detox_grass": {"file": "room_things/Detox_Grass.glb", "text": "Found Detox Grass."}, "restoration": {"file": "destel_things/Restoration.glb", "text": "Found Restoration."}, "moon_stone": {"file": "destel_things/Moon_Stone.glb", "text": "Found the Moon Stone."}, "mars_stone": {"file": "destel_things/Mars_Stone.glb", "text": "Found the Mars Stone."}, "gaia_statue": {"file": "room_things/Gaia_Statue.glb", "text": "Found the Statue of Gaia."},
	"golden_statue": {"file": "room_things/Golden_Statue.glb", "text": "Found the Golden Statue."}, "lithograph": {"file": "thieves_things/Lithograph.glb", "text": "Found the Lithograph."}, "dahl": {"file": "room_things/Dahl.glb", "text": "Found Dahl."},
	"mind_repair": {"file": "brunnen_things/Mind_Repair.glb", "text": "Found Mind Repair."},
	"lantern": {"file": "labyrinth_items/Lantern.glb", "text": "Found the Lantern."}, "garlic": {"file": "mir_things/Garlic.glb", "text": "Found garlic."},
	"gola_nail": {"file": "labyrinth_items/Gola_Nail.glb", "text": "Found Gola's Nail."}, "gola_horn": {"file": "labyrinth_items/Gola_Horn.glb", "text": "Found Gola's Horn."}, "gola_fang": {"file": "labyrinth_items/Gola_Fang.glb", "text": "Found Gola's Fang."},
	"thunder_sword": {"file": "verla_things/Thunder_Sword.glb", "text": "Found the Thunder Sword."}}
const GOLDS := {58: 5, 59: 20, 60: 50, 61: 200}      # GoldAmounts $007116
const CONTENT := {0: "ekeeke", 3: "thunder_sword", 18: "detox_grass", 19: "gaia_statue", 20: "golden_statue", 21: "mind_repair", 26: "lantern", 27: "garlic", 55: "gola_nail", 56: "gola_horn", 57: "gola_fang", 31: "armlet", 39: "lithograph", 45: "dahl", 46: "restoration", 50: "key", 62: "life_stock"}
const ARMS := 15.0                   # from his middle to the thing
const BEND_LONG := 16.0
const HANDS_AT := 55.0
const LIFTED := 93.0
const LAY_START := 8.0
const LAID := 35.0
var chests: Array[Dictionary] = []    # {"at": thing, "box": Chest, "key", "gold"}
var taking := {}
var opened_now := {}
var carry := {}
var carry_act := ""                   # lift, hold, lower
var carry_f := 0.0
var carry_low := true                 # from the floor, else from a block as high as a bench
var carry_from := Vector3.ZERO
var carry_turn := 0.0
var carry_bone := -1
# Throwing as in shop.gd (user 2026-12-24: 'wie bei den Vasen'): X in a jump, farther with the stick held; the arms swing with clip Throw.  A vase bursts on a wall, a crate stays whole (it has to stand on switches).
const Shards := preload("res://vase.gd")
const NEAR := [8, 4, 4, 4, 4, 4, 4, 4, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1]      # SpeedTable of the ROM, units per pass; stick at rest
const FAR := [8, 8, 8, 8, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1]
const LET_GO := 28.0
const ARMS_DOWN := 62.0
const VASE := 17
const REACH_UP := 18.0                # so much higher than his feet he can set a thing down: on another one
var swing := -1.0
var swing_far := false
var heaps: Array = []
var puff: Node3D

# ---- chests ------------------------------------------------------------------------------------------------------------
const SAME_CHEST := {51: 50}          # 208 is 207 without the water; the original counts its chest as another one (EkeEke twice), here it is the same chest (user 2026-12-25)
func _add_chest(d: Dictionary, content: int, nr: int) -> void:
	var item: String = CONTENT.get(content, "gold" if GOLDS.has(content) else "")
	var parts := []
	for file in ["massan_household/Chest.glb", "massan_household/Chest_Lid.glb", ITEMS[item].file if item != "" else ""]:
		var n := _model(assets_base, {"file": file}) if file != "" else null
		parts.append(n if n else Node3D.new())
	var c := Chest.new()
	world.add_child(c)
	nr = SAME_CHEST.get(nr, nr)
	var key := "shrine/%d" % nr           # the number of the chest in the whole game (ChestContents $09EABE)
	var was: String = journey.get("chests", {}).get(key, "")
	c.setup(parts[0], parts[1], parts[2], item, was == "empty", was == "open")
	if content == 63: c.setup_empty()      # nothing in it from the start (thieves 186, 225)
	d.node = c
	chests.append({"at": d, "box": c, "key": key, "gold": GOLDS.get(content, 0)})
	texts["found_" + item] = {"t": ITEMS[item].text} if item != "" else {"t": "The chest is empty."}

func _chest_ahead() -> Dictionary:
	var front := Vector2(pos.x, pos.y) + Vector2(sin(facing), cos(facing)) * 16.0
	for c in chests:
		var p: Vector3 = c.at.pos
		if c.box.state != "empty" and c.box.visible and absf(p.x - front.x) < 14.0 and absf(p.y - front.y) < 14.0 and pos.z < p.z + 14.0 and pos.z + 33.0 > p.z and grounded:      # as CheckOpenChest $007052: his body and the chest overlap in height, so from a step below too (275); at 32 below there he has to hop for it (314 335), here he need not
			return c
	return {}

func _remember(c: Dictionary, how: String) -> void:
	var known: Dictionary = journey.get("chests", {})
	known[c.key] = how
	journey.chests = known

func _take(c: Dictionary) -> void:
	taking = c
	c.box.take(_at(pos.x, pos.y, pos.z + 38.0))
	_play("found")
	talk_npc = {}
	if c.gold > 0:
		texts["found_gold"] = {"t": ITEMS.gold.text % c.gold}
	talk_entry = {"lines": ["found_" + c.box.item]}
	talk_queue = talk_entry.lines.duplicate()
	talk_asked = false
	_next_message()

func _update_chests() -> void:
	for c in chests:
		c.box.step()
	if not opened_now.is_empty() and opened_now.box.state != "opening":
		if opened_now.box.state == "open" and talk_mode == "" and taking.is_empty():
			_take(opened_now)
		opened_now = {}
	if taking.is_empty() or talk_mode != "" or taking.box.state != "shown":
		return
	taking.box.done()
	_remember(taking, "empty")
	var item: String = taking.box.item
	if item == "life_stock":
		journey.life = int(journey.get("life", 0)) + 1      # one more heart, filled
		health += 256
		_show_hearts()
	elif item == "gold":
		gold += taking.gold
		_play("gold")
	elif item != "":
		_bag(item, 1)
	print("hands: took %s, bag %s, life stocks %d, gold %d" % [item, journey.get("bag", {}), journey.get("life", 0), gold])
	taking = {}

func _bag(item: String, more := 0) -> int:
	var bag: Dictionary = journey.get("bag", {})
	if more != 0:
		bag[item] = int(bag.get(item, 0)) + more
		journey.bag = bag
	return int(bag.get(item, 0))

func _play(name: String) -> void:
	if name == "talk" and talk_npc.is_empty():
		return                             # nobody speaks: no voice under the message of a chest
	super(name)

# ---- lifting -----------------------------------------------------------------------------------------------------------
func _liftables() -> Array:               # dungeon.gd
	return []

func _lift_ahead() -> Dictionary:
	if sham != null: return {}             # as Pockets he picks nothing up (g_LockPlayerActions bit 0)
	var front := Vector2(pos.x, pos.y) + Vector2(sin(facing), cos(facing)) * ARMS
	var best := {}
	var near := 12.0
	for w in _liftables():
		var d := Vector2(w.pos.x, w.pos.y) - front
		var h: float = w.pos.z - pos.z
		if w.act == "" and h > -4.0 and h < 18.0 and d.length() < near and not _loaded(w):
			near = d.length()
			best = w
	return best

func _loaded(w: Dictionary) -> bool:      # another one stands on it: the upper one first
	return _liftables().any(func(o): return not is_same(o, w) and o.act == "" and absf(o.pos.x - w.pos.x) < o.half + w.half - 1.0 and absf(o.pos.y - w.pos.y) < o.half + w.half - 1.0 and absf(o.pos.z - w.pos.z - w.tall) < 2.0)

func _hands_full() -> bool:
	return carry_act != ""

func _person_ahead() -> bool:             # X is for the hands now, not for the sword
	return carry_act != "" or not _chest_ahead().is_empty() or not _lift_ahead().is_empty() or super()

func _try_talk() -> void:
	if carry_act == "hold":
		if grounded:
			_lay_down()
		else:
			_wind_up()
		return
	if carry_act != "":
		return
	var c := _chest_ahead()
	if not c.is_empty():
		if c.box.state == "closed":
			c.box.open()
			_remember(c, "open")
			opened_now = c
		elif c.box.state == "open":
			_take(c)
		return
	var w := _lift_ahead()
	if not w.is_empty() and grounded:
		_begin_lift(w)
		return
	super()

func _begin_lift(w: Dictionary) -> void:
	carry = w
	w.act = "held"
	carry_act = "lift"
	carry_f = 0.0
	carry_low = w.pos.z - pos.z < 6.0
	carry_from = w.pos
	facing = atan2(w.pos.x - pos.x, w.pos.y - pos.y)
	carry_turn = angle_difference(facing, w.face)
	vel = Vector2.ZERO
	_snap(16)

func _lay_spot(_p: Vector2, _w: Dictionary) -> Variant:      # height at which the thing would stand there, null = no room (dungeon.gd)
	return null

func _reach_up() -> float: return REACH_UP      # areas: the heads of the golems in the lake shrine
func _lay_down() -> void:
	facing = roundf(facing / (PI / 2.0)) * PI / 2.0
	# As in the original he lets go of it before him and it lies on whatever is below, also with its edge only: so stairs are built (user 2026-12-24).  From on top of one thing to the next: what finds nothing below falls.
	var p: Vector2 = Vector2(pos.x, pos.y) + Vector2(sin(facing), cos(facing)) * (HALF + carry.half + 0.1)
	for o in _liftables():                # nearly over the middle of another one: exactly
		if not is_same(o, carry) and o.act == "" and absf(o.pos.x - p.x) < 2.6 and absf(o.pos.y - p.y) < 2.6: p = Vector2(o.pos.x, o.pos.y)
	var z: Variant = _lay_spot(p, carry)
	if z == null or z - pos.z > _reach_up():
		return
	if z - pos.z < -4.0:
		z = pos.z
		carry.grav = true
	carry_act = "lower"
	carry_f = 0.0
	carry_low = z - pos.z < 6.0
	carry_from = Vector3(p.x, p.y, z)
	vel = Vector2.ZERO
	_snap(8)

func _wind_up() -> void:
	if not upper.has("Throw"): upper["Throw"] = _upper_tracks("Throw")
	carry_act = "throw"
	swing = 12.0
	swing_far = _stick().length() > 0.3 or (not script_steps.is_empty() and Vector2(script_steps[0][1], script_steps[0][2]).length() > 0.3)
	air_clip = "Jump"
	_snap(3)

func _update_swing() -> void:
	if swing < 0.0: return
	swing += 1.6
	if swing >= LET_GO and carry_act == "throw": _throw_it()
	if swing >= ARMS_DOWN: swing = -1.0

func _over_legs() -> void:                # massan.gd: the arms throw, the legs go on with the jump
	if swing >= 0.0: _overlay(1.0 - smoothstep(42.0, ARMS_DOWN, swing), "Throw", swing)

func _fly_on(d: Dictionary) -> void:
	var table: Array = d.get("table", [])
	if d.way != Vector2.ZERO and not table.is_empty():
		var fast: float = table[d.fall] if d.fall < table.size() else 0.0
		d.way = d.way.normalized() * maxf(fast, 0.001)
		var n: Vector3 = d.pos + Vector3(d.way.x, d.way.y, 0)
		for o in _liftables():             # another one in the way: it stops there and comes down before it
			if not is_same(o, d) and o.act == "" and absf(o.pos.x - n.x) < o.half + d.half - 2.0 and absf(o.pos.y - n.y) < o.half + d.half - 2.0 and n.z < o.pos.z + o.tall - 1.0 and n.z + d.tall > o.pos.z + 1.0:
				_hits_wall(d)
				d.way = Vector2.ZERO
				if d.act != "flies": return
				break
	super(d)

func _hits_wall(d: Dictionary) -> void:
	if d.type != VASE: return
	d.act = "burst"
	d.on = false
	d.gone = true
	d.node.visible = false
	_play("smash")
	var m := _model(assets_base, {"file": "vase_shards/Vase_Shards.glb"})
	if m == null: return
	var s := Shards.new()
	world.add_child(s)
	s.setup(m, _at(d.pos.x, d.pos.y, d.pos.z), d.face, Vector3(d.way.x, 0, d.way.y) * 0.5, func(x: float, z: float):
		var h = _cell_top(x + ORIGIN.x, z + ORIGIN.y)
		return null if h == null else h + FLOOR)
	m.free()
	heaps.append(s)
	if puff == null:
		puff = Impact.new()
		world.add_child(puff)
	puff.dust(_at(d.pos.x, d.pos.y, d.pos.z + 2.0))

func _throw_it() -> void:
	carry.act = "flies"
	carry.table = FAR if swing_far else NEAR
	carry.pos = Vector3(pos.x, pos.y, pos.z + 34.0)
	carry.prev = carry.pos
	carry.way = Vector2(sin(facing), cos(facing)) * 2.2
	carry.fall = 0
	carry.face = facing
	carry = {}
	carry_act = ""
	_play("throw")

func _carry_frame() -> float:
	if carry_act == "lift":
		return minf(14.0 + carry_f * 1.25, LIFTED) if carry_low else HANDS_AT + maxf(0.0, carry_f - BEND_LONG) * 1.1
	return minf(LAY_START + carry_f * 1.25, 114.0) if carry_low else minf(LAY_START + carry_f, LAID)

func _carry_part() -> float:              # 0 = at its place, 1 = at the palms
	var f := _carry_frame()
	if carry_act == "lift":
		return smoothstep(30.0, 40.0, f) if carry_low else smoothstep(BEND_LONG * 0.55, BEND_LONG + 10.0, carry_f)
	if carry_act == "lower":
		return 1.0 - (smoothstep(60.0, 80.0, f) if carry_low else smoothstep(20.0, LAID, f))
	return 1.0

func _update_carry() -> void:
	_update_swing()
	for h in heaps.duplicate():
		if not h.step():
			heaps.erase(h)
			h.queue_free()
	if carry_act == "":
		return
	var before := _carry_part()
	carry_f += 1.0
	if carry_act == "lift":
		if before <= 0.0 and _carry_part() > 0.0:
			_play("lift")
		if _carry_frame() >= LIFTED:
			carry_act = "hold"
	elif carry_act == "lower":
		var there: bool = _carry_frame() >= 84.0 if carry_low else carry_f >= LAID - LAY_START + 3.0
		if there and carry.act == "held":
			carry.act = ""
			carry.pos = carry_from
			carry.prev = carry_from
			carry.home = carry_from
			carry.face = facing
			_play("drop")
			if not carry_low:
				carry_act = ""
				_snap(18)
		elif carry_low and _carry_frame() >= 114.0:
			carry_act = ""
			_snap(6)
	if carry_act == "":
		carry = {}

func _load_busy() -> bool:
	return carry_act in ["lift", "lower"] or super()

func _load_pace() -> float:
	return 0.999 if carry_act == "hold" else super()      # as fast as without, like the original (user 2026-12-27; 0.62 before: the orc of 659 was much harder); below 1 = no sprint, no ladder (climb.gd, massan.gd)

func _load_clip(want: String) -> String:
	match carry_act:
		"lift": return "PickUp"
		"lower": return "PutDown"
		"throw": return super(want)
		"hold": return {"Stand": "Carry", "Idle": "Carry", "Walk": "CarryWalk", "Run": "CarryWalk"}.get(want, "CarryJump")
	return super(want)

func _load_frame() -> float:
	return _carry_frame()

func _air_clip(name: String) -> String:
	return "CarryJump" if carry_act == "hold" else super(name)

func _note(jump: bool, slash: bool) -> void:
	super(jump and not _load_busy(), slash and carry_act == "")

func _process(dt: float) -> void:
	super(dt)
	if carry.is_empty() or carry.act != "held":
		return
	if carry_bone < 0:
		carry_bone = maxi(0, skel.find_bone("Load base"))
	var bone := skel.global_transform * skel.get_bone_global_pose(carry_bone).origin
	var rest := _at(carry_from.x, carry_from.y, carry_from.z) / CELL
	if carry_act == "throw":                # the bone of the load is not part of the arms: between the palms instead
		var palms := (skel.get_bone_global_pose(skel.find_bone("Hand.L")).origin + skel.get_bone_global_pose(skel.find_bone("Hand.R")).origin) / 2.0
		bone = skel.global_transform * (palms + skel.global_transform.basis.inverse() * (Vector3.UP * 0.75 / CELL))
	carry.node.global_position = rest.lerp(bone, _carry_part())
	carry.node.rotation.y = hero.rotation.y + (carry_turn * (1.0 - _carry_part()) if carry_act == "lift" else 0.0)

func carry_free() -> bool: return carry.is_empty()      # he does not go over a border of rooms with a load
