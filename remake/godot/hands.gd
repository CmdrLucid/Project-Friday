extends "res://route.gd"
# What Nigel does with his hands outside the houses (2026-12-23, first used in the shrines, dungeon.gd): opening chests and lifting, carrying, setting down and throwing things that can stand on a switch.
# Chests as in room.gd (chest.gd, X opens and takes), carrying with the clips of shop.gd (PickUp, Carry, CarryWalk, PutDown).
# A thing he can lift is a Dictionary with node, pos, half, tall and act ("" = stands by itself, "held", "flies"); dungeon.gd moves it when it stands.
const Chest := preload("res://chest.gd")
const ITEMS := {"ekeeke": {"file": "massan_items/EkeEke.glb", "text": "Found EkeEke."}, "life_stock": {"file": "massan_items/Life_Stock.glb", "text": "Found Life Stock."}, "key": {"file": "shrine_key/Key.glb", "text": "Found a key."},
	"armlet": {"file": "kerker_things/Armlet.glb", "text": "Found the Armlet."}, "gold": {"file": "money_bag/MoneyBag.glb", "text": "Found %d golds."}, "detox_grass": {"file": "room_things/Detox_Grass.glb", "text": "Found Detox Grass."}, "gaia_statue": {"file": "room_things/Gaia_Statue.glb", "text": "Found the Statue of Gaia."},
	"golden_statue": {"file": "room_things/Golden_Statue.glb", "text": "Found the Golden Statue."}, "lithograph": {"file": "thieves_things/Lithograph.glb", "text": "Found the Lithograph."}}
const GOLDS := {58: 5, 59: 20, 60: 50, 61: 200}      # GoldAmounts $007116
const CONTENT := {0: "ekeeke", 18: "detox_grass", 19: "gaia_statue", 20: "golden_statue", 31: "armlet", 39: "lithograph", 50: "key", 62: "life_stock"}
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

# ---- chests ------------------------------------------------------------------------------------------------------------
func _add_chest(d: Dictionary, content: int, nr: int) -> void:
	var item: String = CONTENT.get(content, "gold" if GOLDS.has(content) else "")
	var parts := []
	for file in ["massan_household/Chest.glb", "massan_household/Chest_Lid.glb", ITEMS[item].file if item != "" else ""]:
		var n := _model(assets_base, {"file": file}) if file != "" else null
		parts.append(n if n else Node3D.new())
	var c := Chest.new()
	world.add_child(c)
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
		if c.box.state != "empty" and c.box.visible and absf(p.x - front.x) < 14.0 and absf(p.y - front.y) < 14.0 and absf(pos.z - p.z) < 8.0 and grounded:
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
	var front := Vector2(pos.x, pos.y) + Vector2(sin(facing), cos(facing)) * ARMS
	var best := {}
	var near := 12.0
	for w in _liftables():
		var d := Vector2(w.pos.x, w.pos.y) - front
		var h: float = w.pos.z - pos.z
		if w.act == "" and h > -4.0 and h < 18.0 and d.length() < near:
			near = d.length()
			best = w
	return best

func _person_ahead() -> bool:             # X is for the hands now, not for the sword
	return carry_act != "" or not _chest_ahead().is_empty() or not _lift_ahead().is_empty() or super()

func _try_talk() -> void:
	if carry_act == "hold":
		if grounded:
			_lay_down()
		else:
			_throw_it()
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
		return
	super()

func _lay_spot(_p: Vector2, _w: Dictionary) -> Variant:      # height at which the thing would stand there, null = no room (dungeon.gd)
	return null

func _lay_down() -> void:
	facing = roundf(facing / (PI / 2.0)) * PI / 2.0
	var p: Vector2 = Vector2(pos.x, pos.y) + Vector2(sin(facing), cos(facing)) * (HALF + carry.half + 1.0)
	var z: Variant = _lay_spot(p, carry)
	if z == null or z - pos.z > 18.0 or z - pos.z < -4.0:
		return
	carry_act = "lower"
	carry_f = 0.0
	carry_low = z - pos.z < 6.0
	carry_from = Vector3(p.x, p.y, z)
	vel = Vector2.ZERO
	_snap(8)

func _throw_it() -> void:
	carry.act = "flies"
	carry.pos = Vector3(pos.x, pos.y, pos.z + 34.0)
	carry.prev = carry.pos
	carry.way = Vector2(sin(facing), cos(facing)) * 2.2
	carry.fall = 0
	carry.face = facing
	carry = {}
	carry_act = ""
	_play("throw")
	_snap(10)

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
	return 0.62 if carry_act == "hold" else super()

func _load_clip(want: String) -> String:
	match carry_act:
		"lift": return "PickUp"
		"lower": return "PutDown"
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
	carry.node.global_position = rest.lerp(bone, _carry_part())
	carry.node.rotation.y = hero.rotation.y + (carry_turn * (1.0 - _carry_part()) if carry_act == "lift" else 0.0)
