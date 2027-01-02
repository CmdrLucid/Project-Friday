extends "res://room.gd"
# Things to carry, and what the counter does with them (user 2026-12-22: as in the original, not by a menu). Rules read in the game code:
#   coming in through the door   the keeper's greeting                                   (CheckShopSteal $009BD0)
#   lifting a ware               what it is and what it costs                            (EB_ShopItem -> ShopPrice)
#   setting it on the counter    the question: buy / stay the night / see the map        (floor type $0E, HandleShopInteraction, HandleInnStay $025044, HandleMap $0250B2)
#   setting it down elsewhere    nothing
#   going out with it            'that belongs to the shop', the ware stays here; without it a goodbye
# Prices: ItemProperties $029304 x the factor of the shop / 16 (ShopTable). Texts: lang/en_tone.json. Rooms: "shop" in rooms/room<N>.json.
# X lifts, sets down and talks. Nigel's clips PickUp, Carry, CarryWalk, CarryJump, PutDown (palms03, putdown01, carryjump01) hold the carried at the bone "Load base".
const NAMES := {"ekeeke": "EkeEke", "life_stock": "Life Stock", "register": "the Hotel Register", "map": "the Island Map",
	"detox_grass": "Detox Grass", "gaia_statue": "the Statue of Gaia", "golden_statue": "the Golden Statue", "steel_breast": "the Steel Breast", "dahl": "Dahl", "restoration": "Restoration",
	"mind_repair": "Mind Repair", "anti_paralyze": "Anti Paralyze", "spell_book": "the Pink Book", "short_cake": "the Bunny Suit", "oracle_stone": "Bunny-chan", "death_statue": "the Death Statue",
	"record": "the Record Book", "detox": "the Detox Book", "anticurse": "the Anti-Curse Book", "awakening": "the Book of Awakening"}
const DEALS := {   # message ids: show = lifted, ask = on the counter, yes, poor = not enough golds, no, after
	"sale": {"show": ["0050"], "ask": ["0051"], "yes": ["0052"], "poor": ["0053"], "no": ["0054"]},
	"night": {"show": ["0078"], "ask": ["0079"], "yes": ["007A"], "poor": ["007C"], "no": ["007D"], "after": ["007B"]},
	"map": {"show": ["007E"], "ask": ["007F"], "yes": [], "poor": [], "no": []},
	# the church books (shoptable_specialitems: Detox / Anti-Curse / Awakening book, HandleStatusCure $024F60; Record book, RequestGameSaveMsg ..
	# ConfirmGameStopMsg). Poison, curse and hallucination: place.gd ILL; else the priest says what the original says then (no treatment needed).
	"detox": {"show": ["005C"], "ask": ["0065"]}, "curse": {"show": ["0066"], "ask": ["006A"]}, "awake": {"show": ["006B"], "ask": ["006F"]},
	"record": {"show": ["0070"], "ask": ["0071"], "yes": ["0072", "0073"], "poor": ["0072", "0073"], "no": ["0074"]},
	"continue": {"ask": ["0075"], "yes": ["0076"], "no": ["0077"]}}
var deals := DEALS                    # the texts of this keeper: "deals" in rooms/room<N>.json, else Massan's
# Things without a price that he lifts, sets down and throws: "lift" in rooms/room<N>.json (user 2026-12-22: the ochre vase of 594 and 600).
# As in the original (ProcessActionButton $0066AC, EB_B10, EB_SpecialAnimation): X on the ground sets down, X in a JUMP throws, farther with the stick held;
# what flies against a wall, furniture or a person bursts if it is a vase. It is back when he enters the room again.
const Shards := preload("res://vase.gd")
const Impact := preload("res://impact.gd")
const Island := preload("res://island.gd")
const FLY_NEAR := [8, 4, 4, 4, 4, 4, 4, 4, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1]      # SpeedTable of the ROM, units per pass; first part = stick at rest
const FLY_FAR := [8, 8, 8, 8, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1]
const THROW_FROM := 12.0              # clip Throw: wind-up, the hands let go at 28, arms down at 44
const THROW_OFF := 28.0
const THROW_END := 62.0
const POT := 7.0                      # half of its box
const POT_HIGH := 16.0
var throw_f := -1.0
var throw_far := false
var heaps: Array = []
var puff: Node3D
const CURE := 10
const BOOK_HEALS := {"curse": ["cursed", 50], "awake": ["confused", 50]}      # what the other two books cure, golds (ItemProperties $029304)
const BOOKS := ["detox", "curse", "awake", "record"]
const PURSE := 200                    # golds at the start, until enemies leave their money bags
const ARM := 15.0                   # from his middle to the ware
const BENCH := 16.0
# Off a bench the clip PickUp is entered where the palms are as high as the bench (pass 55); before that he bends into this pose.
const BEND := 16
const GRASP_AT := 55.0
const LIFT_END := 93.0
const LAY_AT := 35.0                  # PutDown: palms as high as the bench
const LAY_FROM := 8.0

var wares: Array[Dictionary] = []     # item, node, home, at (height map, z), turn, act: lies / held / given / gone
var carried: Dictionary = {}
var load_act := ""                    # lift, hold, lower
var load_f := 0.0
var load_low := false                 # from / to the floor he stands on, else a bench
var load_from := Vector3.ZERO         # height map place before the lift / after setting down
var load_turn := 0.0
var load_bone := -1
var deal := ""                        # the question that is open: sale, night, map
var deal_ware: Dictionary = {}
var greeted := false
var going: Array = []                 # scene and direction he leaves to when the keeper has spoken
var rest_f := -1
var rest_long := 200
var sheet: Control
var purse: Purse

class Purse extends Control:
	var golds := 0
	func _draw() -> void:
		var f := ThemeDB.fallback_font
		var t := "%d" % golds
		var w := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 30).x
		var c := Vector2(size.x - 34.0, size.y - 34.0)
		draw_circle(c + Vector2(1.5, 2), 14.0, Color(0, 0, 0, 0.45), true, -1, true)
		draw_circle(c, 14.0, Color(0.55, 0.33, 0.06), true, -1, true)
		draw_circle(c, 12.2, Color(0.98, 0.78, 0.22), true, -1, true)
		draw_circle(c, 8.6, Color(0.87, 0.60, 0.12), true, -1, true)
		draw_circle(c + Vector2(-0.6, -0.8), 7.4, Color(0.98, 0.80, 0.28), true, -1, true)
		draw_string_outline(f, c + Vector2(-24.0 - w, 11), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 30, 7, Color(0.10, 0.05, 0.12, 0.85))
		draw_string(f, c + Vector2(-24.0 - w, 11), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 30, Color(1.0, 0.95, 0.82))

func _ready() -> void:
	super()
	load_bone = skel.find_bone("Load base")
	if hero_ap.has_animation("CarryJump"):
		_flatten_jump(hero_ap.get_animation("CarryJump"))
		if skel.get_bone_parent(load_bone) == -1:
			_flatten_load(hero_ap.get_animation("CarryJump"))
	_setup_lifts()
	if not spec.has("shop"):
		return
	deals = DEALS.duplicate()
	deals.merge(spec.shop.get("deals", {}), true)
	var base: String = preload("res://where.gd").assets()
	for e in spec.shop.wares:
		if journey.get("bought", []).has(_ware_key(e)) or not _on_sale(e):      # when = only from this flag of the story on (719)
			continue
		var n := _model(base, {"file": e.file})
		if n == null:
			push_warning("missing ware " + e.file)
			continue
		world.add_child(n)
		n.scale = Vector3.ONE * e.get("size", 1.0)
		var w := {"item": e.item, "deal": e.deal, "price": int(e.price), "once": e.get("once", false), "key": _ware_key(e), "node": n, "size": e.get("size", 1.0),
			"home": Vector3(e.x, e.y, e.z), "at": Vector3(e.x, e.y, e.z), "home_turn": deg_to_rad(e.yaw), "turn": deg_to_rad(e.yaw), "act": "lies", "f": 0.0}
		wares.append(w)
		_place_ware(w)
	if not journey.has("gold"):
		journey.gold = PURSE
	var cl := CanvasLayer.new()
	cl.layer = 1
	add_child(cl)
	purse = Purse.new()
	purse.golds = journey.gold
	purse.set_anchors_preset(Control.PRESET_FULL_RECT)
	purse.mouse_filter = Control.MOUSE_FILTER_IGNORE
	purse.visible = false                # the HUD (hud.gd) shows the golds now
	cl.add_child(purse)
	var w := base.path_join("sounds/rest.wav")          # the inn's piece of the original ($06)
	if FileAccess.file_exists(w):
		var pl := AudioStreamPlayer.new()
		pl.stream = _wav(w)
		pl.volume_db = -2.0
		add_child(pl)
		sfx["rest"] = pl
		rest_long = int(pl.stream.get_length() * 60.0) + 20
	greeted = not (spec.shop.get("rooms", false) or journey.get("from", "").begins_with("massan") or journey.get("from", "").begins_with("out"))       # only when he comes in from outside

func _on_sale(e: Dictionary) -> bool:      # "when" = only from this flag (or these) of the story on, "until" = up to then (660 695)
	var those := func(k: String) -> Array: return e[k] if e.get(k) is Array else [e[k]] if e.has(k) else []
	return those.call("when").all(func(f): return _flag(str(f))) and not those.call("until").any(func(f): return _flag(str(f)))

func _assets() -> String:
	return preload("res://where.gd").assets()

func _setup_lifts() -> void:
	upper["Throw"] = _upper_tracks("Throw")
	for name in ["lift", "throw", "drop", "smash"]:
		var w := _assets().path_join("sounds/%s.wav" % name)
		if FileAccess.file_exists(w):
			var pl := AudioStreamPlayer.new()
			pl.stream = _wav(w)
			pl.volume_db = 6.0
			add_child(pl)
			sfx[name] = pl
	for e in spec.get("lift", []):
		var n := _model(_assets(), {"file": e.file})
		if n == null:
			push_warning("missing model " + e.file)
			continue
		world.add_child(n)
		var at := Vector3(e.x, e.y, e.get("z", 0.0))
		var w := {"item": e.item, "node": n, "size": 1.0, "pot": true, "file": str(e.file), "home": at, "at": at, "home_turn": deg_to_rad(e.yaw), "turn": deg_to_rad(e.yaw), "act": "lies", "f": 0.0}
		wares.append(w)
		_place_ware(w)

# Everything that lies there is firm, the goods of a shop too (user 2027-01-02: 'im Original sind Gegenstaende fest'): measured in the running original (517 526): box 15 x 15, Flags1 0, Nigel stands still 16 before its
# middle. So he also stands right for lifting it.
func _pot_at(x: float, y: float) -> Dictionary:   # a vase or ware in the way of the box of a person
	var best := {}
	for w in wares:
		if w.get("solid", true) and w.act == "lies" and absf(x - w.at.x) < HALF + POT and absf(y - w.at.y) < HALF + POT and (best.is_empty() or w.at.z > best.at.z):
			best = w                         # of a pile the upper one
	return best

func _pot_on(w: Dictionary) -> bool:      # another thing stands on it, be it with its edge only
	return wares.any(func(o): return not is_same(o, w) and o.act == "lies" and _covers(o, w.at.x, w.at.y) and absf(o.at.z - w.at.z - _high(w)) < 2.0)

func _covers(o: Dictionary, x: float, y: float) -> bool:
	return absf(o.at.x - x) < 2.0 * POT - 1.0 and absf(o.at.y - y) < 2.0 * POT - 1.0

func _high(w: Dictionary) -> float:       # vases and balls as in the original, the goods of a shop as high as they are drawn
	if w.has("pot"): return POT_HIGH
	if not w.has("high"):
		var top := 0.0
		for m in w.node.find_children("*", "MeshInstance3D", true, false):
			var b: AABB = (w.node.global_transform.affine_inverse() * m.global_transform) * m.get_aabb()
			top = maxf(top, b.end.y * w.size)
		w.high = clampf(top, 3.0, 18.0)
	return w.high

func _ground_at(x: float, y: float, z: float, airborne: bool):
	var g = super(x, y, z, airborne)
	if g == null:
		return null
	var w := _pot_at(x, y)
	if w.is_empty() or w.at.z + _high(w) <= g:
		return g
	var off := Vector2(x - w.at.x, y - w.at.y).length()
	if z >= w.at.z + _high(w) - 0.01:                # he stands on it, as in the original; only with the edge of his box over it he comes down beside it
		return w.at.z + _high(w) if off < 10.5 else g
	if z + 30.0 < w.at.z:
		return g
	var same := _pot_at(pos.x, pos.y)                # already in its box (came down beside it): only outwards
	return g if not same.is_empty() and off >= Vector2(pos.x - w.at.x, pos.y - w.at.y).length() - 0.001 else null

func _npc_free(d: Dictionary, x: float, y: float) -> bool:
	return _pot_at(x, y).is_empty() and super(d, x, y)

# ---- throwing ------------------------------------------------------------------------------------------------------------
func _throw() -> void:
	load_act = "throw"
	throw_f = THROW_FROM
	throw_far = _stick().length() > 0.3 or (not script_steps.is_empty() and Vector2(script_steps[0][1], script_steps[0][2]).length() > 0.3)
	air_clip = "Jump"
	_snap(3)

func _update_throw() -> void:
	if not thrown_on.is_empty() and grounded and talk_mode == "" and leaving == "" and load_act == "":
		var w := thrown_on
		thrown_on = {}
		if w.act == "lies": _ask(w)
	if throw_f < 0.0:
		return
	throw_f += 1.6
	if throw_f >= THROW_OFF and not carried.is_empty():
		var w := carried
		var p: Vector3 = w.node.position - _at(0, 0, 0)
		w.at = Vector3(p.x, p.z, p.y)
		w.act = "fly"
		w.f = 0
		w.fall = 0
		w.dir = Vector2(sin(facing), cos(facing))
		w.table = FLY_FAR if throw_far else FLY_NEAR
		w.turn = w.node.rotation.y
		carried = {}
		load_act = ""
		_play("throw")
	if throw_f >= THROW_END:
		throw_f = -1.0

func _over_legs() -> void:                # massan.gd: the arms throw, the legs go on with the jump
	if throw_f >= 0.0:
		_overlay(1.0 - smoothstep(42.0, THROW_END, throw_f), "Throw", throw_f)

func _pot_blocked(x: float, y: float, z: float) -> bool:
	for d in [Vector2(-POT, -POT), Vector2(POT, -POT), Vector2(-POT, POT), Vector2(POT, POT)]:
		var c = cells.get(Vector2i(floori((x + d.x) / 16.0), floori((y + d.y) / 16.0)))
		if c == null or c[0] > z + 0.01:
			return true
	for d in npcs:
		if Vector2(d.pos.x - x, d.pos.y - y).length() < 12.0 and z < d.pos.z + d.height and z + POT_HIGH > d.pos.z:
			return true
	for w in wares:
		if w.act == "lies" and absf(w.at.x - x) < 12.0 and absf(w.at.y - y) < 12.0 and z < w.at.z + _high(w) - 0.5 and z + 14.0 > w.at.z:
			return true
	return false

func _floor_under(x: float, y: float):
	var c = cells.get(Vector2i(floori(x / 16.0), floori(y / 16.0)))
	return null if c == null else c[0]

var thrown_on := {}                       # what he has thrown onto the counter: asked for as soon as he stands
func _update_flight(w: Dictionary) -> void:
	var speed: float = w.table[w.f] if w.f < w.table.size() else 0.0
	w.f += 1
	for i in 4:
		var n: Vector2 = Vector2(w.at.x, w.at.y) + w.dir * speed / 4.0
		if _pot_blocked(n.x, n.y, w.at.z):
			if str(w.get("file", "")).contains("Vase"):
				_burst(w, w.dir * speed)
				return
			w.table = []                      # what does not break comes down there
			break
		w.at.x = n.x
		w.at.y = n.y
	var g := -99.0
	for d in [Vector2(-POT, -POT), Vector2(POT, -POT), Vector2(-POT, POT), Vector2(POT, POT)]:
		var h = _floor_under(w.at.x + d.x, w.at.y + d.y)
		if h != null:
			g = maxf(g, h)
	for o in wares:                          # onto another one, also with its edge only
		if not is_same(o, w) and o.act == "lies" and _covers(o, w.at.x, w.at.y) and o.at.z + _high(o) <= w.at.z + 0.5: g = maxf(g, o.at.z + _high(o))
	if w.f > 3 or jump_i < 0:               # the first passes it goes up with him
		w.at.z -= FALL_DOWN[mini(w.fall, FALL_DOWN.size() - 1)]
		w.fall += 1
	if w.at.z <= g:
		w.at.z = g + 0.1
		w.act = "lies"
		if spec.has("shop") and w.has("deal") and w.at.z > 8.0:      # thrown onto the counter: the keeper asks as if he had set it down, in churches for the books too (user 2026-12-27: so in the original)
			var c: Array = spec.shop.counter
			if Rect2(c[0], c[1], c[2], c[3]).grow(2.0).has_point(Vector2(w.at.x, w.at.y)): thrown_on = w
	_place_ware(w)
	w.node.rotation.y = w.turn

func _burst(w: Dictionary, way: Vector2) -> void:
	w.act = "gone"
	w.node.visible = false
	_play("smash")
	var m := _model(_assets(), {"file": "vase_shards/Vase_Shards.glb"})
	if m == null:
		return
	var s := Shards.new()
	world.add_child(s)
	s.setup(m, _at(w.at.x, w.at.y, w.at.z), w.turn, Vector3(way.x, 0, way.y) * 0.5, func(x: float, z: float):
		var h = _floor_under(x + ORIGIN.x, z + ORIGIN.y)
		return null if h == null else h + FLOOR)
	m.free()
	heaps.append(s)
	if puff == null:
		puff = Impact.new()
		world.add_child(puff)
	puff.dust(_at(w.at.x, w.at.y, w.at.z + 2.0))
	print("room %d: %s burst at (%.0f, %.0f, %.0f)" % [number, w.item, w.at.x, w.at.y, w.at.z])

func _ware_key(e: Dictionary) -> String:
	return "%d/%s/%d" % [number, e.item, int(e.x)]

func _place_ware(w: Dictionary) -> void:
	w.node.position = _at(w.at.x, w.at.y, w.at.z)
	w.node.rotation.y = w.turn
	w.node.scale = Vector3.ONE * w.size

# ---- lifting and setting down ------------------------------------------------------------------------------------------
func _ahead(far: float) -> Vector2:
	return Vector2(pos.x, pos.y) + Vector2(sin(facing), cos(facing)) * far

func _ware_ahead() -> Dictionary:
	if sham != null: return {}             # as Pockets he picks nothing up (g_LockPlayerActions bit 0)
	var front := _ahead(ARM)
	var best := {}
	var near := 11.0
	for w in wares:
		var d := Vector2(w.at.x, w.at.y) - front
		var h: float = w.at.z - pos.z
		if w.act == "lies" and h > -1.0 and h < BENCH + 2.0 and d.length() < near and not w.get("fixed", false) and not _pot_on(w):
			near = d.length()
			best = w
	return best

func _hands_full() -> bool:
	return load_act != ""

func _person_ahead() -> bool:             # X is for the hands now, not for the sword
	return load_act != "" or not _ware_ahead().is_empty() or _over_counter() or super()

func _over_counter() -> bool:             # the keeper listens across the counter
	if not spec.has("shop") or npcs.is_empty():
		return false
	var c: Array = spec.shop.counter
	var front := _ahead(14.0)
	return Rect2(c[0], c[1], c[2], c[3]).has_point(front) and Vector2(npcs[0].pos.x, npcs[0].pos.y).distance_to(front) < 44.0

func _try_talk() -> void:
	if load_act == "hold":
		if not grounded:
			_throw()
		else:
			_set_down()
		return
	if load_act != "":
		return
	var w := _ware_ahead()
	if not w.is_empty():
		if grounded:
			_lift(w)
		return
	super()
	if talk_mode == "" and _over_counter() and _chest_ahead() == null:
		_keeper_says(talk_table[npcs[0].talk].lines)

func _lift(w: Dictionary) -> void:
	carried = w
	w.act = "held"
	load_act = "lift"
	load_f = 0.0
	load_low = w.at.z - pos.z < 4.0
	load_from = w.at
	facing = atan2(w.at.x - pos.x, w.at.y - pos.y)
	load_turn = angle_difference(facing, w.turn)
	vel = Vector2.ZERO
	_snap(BEND)

func _set_down() -> void:
	if not grounded:
		return
	facing = roundf(facing / (PI / 2.0)) * PI / 2.0      # square to the bench
	var p := _ahead(ARM)
	if spec.has("shop"):
		var c: Array = spec.shop.counter
		if Rect2(c[0], c[1], c[2], c[3]).has_point(p):   # wholly on it
			p = Vector2(clampf(p.x, c[0] + minf(8.0, c[2] / 2.0), c[0] + c[2] - minf(8.0, c[2] / 2.0)), clampf(p.y, c[1] + minf(8.0, c[3] / 2.0), c[1] + c[3] - minf(8.0, c[3] / 2.0)))
	for w in wares:                          # nearly over the middle of another one: exactly
		if not is_same(w, carried) and w.act == "lies" and absf(w.at.x - p.x) < 2.6 and absf(w.at.y - p.y) < 2.6: p = Vector2(w.at.x, w.at.y)
	var top := -99.0
	for d in [Vector2(-5, -5), Vector2(5, -5), Vector2(-5, 5), Vector2(5, 5)]:
		var cell = cells.get(Vector2i(floori((p.x + d.x) / 16.0), floori((p.y + d.y) / 16.0)))
		if cell == null: return              # in the wall
		top = maxf(top, cell[0])
	for w in wares:                          # on whatever lies there, also with its edge only: stairs of vases (user 2026-12-24)
		if not is_same(w, carried) and w.act == "lies" and _covers(w, p.x, p.y): top = maxf(top, w.at.z + _high(w))
	var h: float = top - pos.z
	if h > BENCH + 2.0: return
	carried.falls = h < -1.0                # he stands on something himself and there is nothing before him: it falls
	if carried.falls: h = 0.0
	top = pos.z + h
	for d in npcs:
		if Vector2(d.pos.x - p.x, d.pos.y - p.y).length() < 13.0:
			return
	load_act = "lower"
	load_f = 0.0
	load_low = h < 4.0
	load_from = Vector3(p.x, p.y, top + (0.1 if top == floorf(top) else 0.0))
	vel = Vector2.ZERO
	_snap(8)

func _load_frame() -> float:              # pass of the clip that is shown
	if load_act == "lift":
		return minf(14.0 + load_f * 1.25, LIFT_END) if load_low else GRASP_AT + maxf(0.0, load_f - BEND) * 1.1
	return minf(LAY_FROM + load_f * 1.25, 114.0) if load_low else minf(LAY_FROM + load_f, LAY_AT)

func _in_hands() -> float:                # 0 = at its place, 1 = at the palms
	var f := _load_frame()
	if load_act == "lift":
		return smoothstep(30.0, 40.0, f) if load_low else smoothstep(BEND * 0.55, BEND + 10.0, load_f)
	if load_act == "lower":
		return 1.0 - (smoothstep(60.0, 80.0, f) if load_low else smoothstep(20.0, LAY_AT, f))
	return 1.0

func _update_load() -> void:
	if load_act == "":
		return
	var before := _in_hands()
	load_f += 1.0
	if load_act == "lift" and before <= 0.0 and _in_hands() > 0.0:
		_play("lift")                        # CheckPickUpEntity $006CB0: $5D SND_JumpLand; here when his hands take hold
	if load_act == "lift" and _load_frame() >= LIFT_END:
		load_act = "hold"
		if spec.has("shop") and carried.has("deal"):
			_keeper_says(deals[carried.deal].show, carried)
	elif load_act == "lower" and (load_f >= LAY_AT - LAY_FROM + 3.0 if not load_low else _load_frame() >= 84.0) and carried.act == "held":
		carried.act = "lies"
		carried.at = load_from
		carried.turn = facing
		_place_ware(carried)
		_play("drop" if sfx.has("drop") else "land")
		var c: Array = spec.shop.counter if spec.has("shop") else [0, 0, 0, 0]
		if not carried.has("deal") or carried.at.z < 8.0: carried.solid = true
		if carried.get("falls", false):
			carried.act = "fly"
			carried.f = 99
			carried.fall = 0
			carried.dir = Vector2.ZERO
			carried.table = []
		var there: bool = Rect2(c[0], c[1], c[2], c[3]).has_point(Vector2(carried.at.x, carried.at.y)) and carried.at.z > 8.0
		if not load_low:
			load_act = ""
			_snap(18)
		if there and carried.has("deal"):
			_ask(carried)
	elif load_act == "lower" and load_low and _load_frame() >= 114.0:
		load_act = ""
		_snap(6)
	if load_act == "":
		carried = {}

func _load_busy() -> bool:                # massan.gd: he stands still
	return load_act in ["lift", "lower"] or rest_f >= 0

func _load_pace() -> float:
	return 0.999 if load_act == "hold" else 1.0      # hands.gd

func _load_clip(want: String) -> String:
	if load_act == "lift":
		return "PickUp"
	if load_act == "lower":
		return "PutDown"
	if load_act == "hold":
		return {"Stand": "Carry", "Idle": "Carry", "Walk": "CarryWalk", "Run": "CarryWalk"}.get(want, "CarryJump")
	return super(want)

func _air_clip(name: String) -> String:
	return "CarryJump" if load_act == "hold" else name

func _note(jump: bool, slash: bool) -> void:
	super(jump and not _load_busy(), slash and load_act == "" and rest_f < 0)

func _buttons() -> Array:
	var b := super()
	return b if sheet == null else [false, false, false]

func _process(dt: float) -> void:
	super(dt)
	if not carried.is_empty() and carried.act == "held":
		var bone := skel.global_transform * skel.get_bone_global_pose(load_bone).origin
		var k := _in_hands()
		if load_act == "throw":                          # the bone of the load is not part of the arms: between the palms instead
			var hands := (skel.get_bone_global_pose(skel.find_bone("Hand.L")).origin + skel.get_bone_global_pose(skel.find_bone("Hand.R")).origin) / 2.0
			bone = skel.global_transform * (hands + skel.global_transform.basis.inverse() * (Vector3.UP * 0.75 / CELL))
		var rest := _at(load_from.x, load_from.y, load_from.z) / CELL
		carried.node.global_position = rest.lerp(bone, k)
		var turn := load_turn * (1.0 - k) if load_act == "lift" else 0.0
		carried.node.rotation.y = hero.rotation.y + turn
	for w in wares:
		if w.act == "given":                             # bought: over to him and away
			var t := minf(w.f / 26.0, 1.0)
			var goal := hero.position + Vector3(0, 20, 0)
			w.node.position = _at(w.at.x, w.at.y, w.at.z).lerp(goal, smoothstep(0.0, 1.0, t)) + Vector3.UP * 16.0 * sin(PI * t)
			w.node.scale = Vector3.ONE * w.size * (1.0 - smoothstep(0.55, 1.0, t)) + Vector3.ONE * 0.001

# ---- the keeper ----------------------------------------------------------------------------------------------------------
func _message(id: String) -> String:
	if deal_ware.is_empty():
		return super(id)
	var raw: String = texts.get(id, {}).get("t", "")
	texts["#"] = {"t": raw.replace("{Item}", NAMES[deal_ware.item]).replace("{Number}", str(deal_ware.price))}
	return super("#")

func _keeper_says(lines: Array, about := {}, more := {}) -> void:
	if npcs.is_empty():
		return
	var d: Dictionary = npcs[0]
	deal_ware = about
	talk_npc = d
	d.talking = true
	d.face = atan2(pos.x - d.pos.x, pos.y - d.pos.y)
	talk_entry = {"lines": lines}
	talk_entry.merge(more)
	talk_queue = lines.duplicate()
	talk_asked = false
	_next_message()

func _ask(w: Dictionary) -> void:
	var t: Dictionary = deals[w.deal]
	deal = w.deal
	deal_count = 1
	if w.deal in ["curse", "awake"] and journey.has(BOOK_HEALS[w.deal][0]):
		w.price = BOOK_HEALS[w.deal][1]
		for id in ["0067", "006C"]: texts[id] = {"t": str(texts.get(id, {}).get("t", "")).replace("{Number}", str(w.price))}
		_keeper_says(["0067", "0068"] if w.deal == "curse" else ["006C", "006D"], w, {"yes": ["0069" if w.deal == "curse" else "006E"] if journey.gold >= w.price else ["0062", "0064"], "no": ["0063", "0064"]})
		return
	if w.deal == "detox" and journey.has("poison"):      # HandleStatusCure $024F60; the book costs 10 in ItemProperties, 10 is what he asks
		w.price = CURE
		_keeper_says(["005D", "005E"], w, {"yes": ["005F", "0060", "0061"] if journey.gold >= CURE else ["0062", "0064"], "no": ["0063", "0064"]})
		return
	# Buy Quantity as in our original build (tools/patch_buyqty.py, user 2026-12-22: here too): after Yes he says how many,
	# at most min(room left in the bag, golds / price, 9); never for the Life Stock (one heart each) or the inn and the map
	count_max = 1
	if w.deal == "sale" and w.item != "life_stock" and not ARMOURS.has(w.item) and w.price > 0:
		var owned: int = journey.get("bag", {}).get(w.item, 0)
		count_max = mini(mini(BAG_MAX - owned, journey.gold / w.price), BAG_MAX)
	if not t.has("yes"):                  # a book of a cure nobody needs: only the answer
		_keeper_says(t.ask, w)
		return
	var yes: Array = t.yes if journey.gold >= w.price else t.poor
	if count_max > 1:
		yes = ["#count"]
	_keeper_says(t.ask, w, {"yes": yes, "no": t.no})

# ---- how many (talk mode "count") ------------------------------------------------------------------------------------
const BAG_MAX := 9                    # as many of one item as the original inventory holds
var deal_count := 1
var count_max := 1
var count := 1
var count_stick := 0

func _next_message() -> void:
	if not talk_queue.is_empty() and talk_queue[0] == "#count":
		talk_queue.pop_front()
		talk_mode = "count"
		count = 1
		count_stick = 0
		talk_box.visible = true
		_draw_talk()
		return
	super()

func _update_talk(press: bool, mv: Vector2) -> void:
	if talk_mode != "count":
		super(press, mv)
		return
	var step := 0
	if Input.is_action_just_pressed("ui_up") or Input.is_action_just_pressed("ui_right"):
		step = 1
	elif Input.is_action_just_pressed("ui_down") or Input.is_action_just_pressed("ui_left"):
		step = -1
	var stick := 1 if (mv.y < -0.5 or mv.x > 0.5) else -1 if (mv.y > 0.5 or mv.x < -0.5) else 0
	if stick != 0 and stick != count_stick:
		step = stick
	count_stick = stick
	count = clampi(count + step, 1, count_max)
	if press:
		deal_count = count
		talk_queue = deals.sale.yes.duplicate()
		_next_message()
		return
	_draw_talk()

func _draw_talk() -> void:
	super()
	if talk_mode == "count":
		talk_label.visible_characters = -1
		talk_label.text = "How many?\n\n          \u25c0   %d   \u25b6          %d golds" % [count, count * int(deal_ware.get("price", 0))]

func _save_game() -> void:
	# the Record Book: what _pack() carries between places, written to the slot that is played (saves.gd); it is loaded in this church (place.gd)
	var j := _pack()
	for k in ["feel", "music", "steps", "from"]:
		j.erase(k)
	j.room = number
	var f := FileAccess.open(SAVE_FILE, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(j, "  "))
		print("room %d: game recorded in %s: %s" % [number, SAVE_FILE, j])

func _pay(golds: int) -> void:
	journey.gold -= golds
	purse.golds = journey.gold
	purse.queue_redraw()

func _deal_done() -> void:                # the keeper has said everything about the open question
	var what := deal
	var w := deal_ware
	deal = ""
	if what == "continue":
		if not talk_yes:
			Saves.leave(get_tree())           # as the original: 'then rest up', back to the title (without one the program ends)
		return
	if what in BOOKS:
		_home(w)                              # the book goes back on its bench
		if what == "detox" and journey.has("poison") and talk_yes and journey.gold >= CURE:
			_pay(CURE)
			journey.erase("poison")
			_play("heal")
		if BOOK_HEALS.has(what) and journey.has(BOOK_HEALS[what][0]) and talk_yes and journey.gold >= BOOK_HEALS[what][1]:
			_pay(BOOK_HEALS[what][1])
			journey.erase(BOOK_HEALS[what][0])
			_play("heal")
		if what == "record" and talk_yes:
			_save_game()
			deal = "continue"
			_keeper_says(deals.continue.ask, {}, {"yes": deals.continue.yes, "no": deals.continue.no})
		return
	var n := deal_count if what == "sale" else 1
	deal_count = 1
	if not talk_yes or journey.gold < w.price * n:
		return
	_pay(w.price * n)
	match what:
		"sale":
			w.act = "given"
			w.f = 0.0
			if w.item == "life_stock":
				journey.life = journey.get("life", 0) + 1
				if journey.has("hearts"):
					journey.hearts = float(journey.hearts) + 1.0
			elif ARMOURS.has(w.item):        # he puts it on at once (no equipment menu yet)
				journey.armour = w.item
			else:
				if not journey.has("bag"):
					journey.bag = {}
				journey.bag[w.item] = journey.bag.get(w.item, 0) + n
			if w.once:
				if not journey.has("bought"):
					journey.bought = []
				journey.bought.append(w.key)
		"night":
			rest_f = 0
		"map":
			_show_map()
		"order":                              # 660: nothing is paid, it is sent to the closed shop (695); all four of them ordered = 42.4 (TA_6A)
			w.act = "given"
			w.f = 0.0
			if not wares.any(func(q): return q.get("deal", "") == "order" and q.act in ["lies", "held"]): _set_flag("42.4")
	print("room %d: %s for %d golds, %d left, bag %s, life stocks %d" % [number, w.item, w.price, journey.gold, journey.get("bag", {}), journey.get("life", 0)])

func _home(w: Dictionary) -> void:
	w.act = "lies"
	w.at = w.home
	w.turn = w.home_turn
	_place_ware(w)

func _show_map() -> void:
	if Island.INNS.has(number) and Island.there():      # the map of the original with Friday over the place (island.gd)
		var isle := Island.new()
		var over := CanvasLayer.new()
		over.layer = 90
		over.add_child(isle)
		add_child(over)
		isle.open(Island.INNS[number])
		sheet = isle
		sheet.set_meta("ware", deal_ware)
		return
	var img := Image.load_from_file(preload("res://where.gd").assets() + "/massan_items/Map_face.png")
	if img == null:
		_home(deal_ware)
		return
	sheet = Control.new()
	sheet.set_anchors_preset(Control.PRESET_FULL_RECT)
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.62)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	sheet.add_child(dim)
	var r := TextureRect.new()
	r.texture = ImageTexture.create_from_image(img)
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	r.set_anchors_preset(Control.PRESET_FULL_RECT)
	r.offset_left = 60
	r.offset_top = 40
	r.offset_right = -60
	r.offset_bottom = -40
	sheet.add_child(r)
	sheet.modulate.a = 0.0
	var cl := CanvasLayer.new()
	cl.layer = 4
	cl.add_child(sheet)
	add_child(cl)
	sheet.set_meta("f", 0)
	sheet.set_meta("ware", deal_ware)

func _update_sheet() -> void:
	var isle := sheet as Island
	var f: int = isle.f + 1 if isle else sheet.get_meta("f") + 1
	if isle == null:
		sheet.set_meta("f", f)
		sheet.modulate.a = minf(1.0, f / 14.0)
	var press := false
	if testing:
		press = f > 60
	else:
		press = Pad.pressed(JOY_BUTTON_X) or Pad.pressed(JOY_BUTTON_A) or Pad.pressed(JOY_BUTTON_B) or Input.is_key_pressed(KEY_T) or Input.is_key_pressed(KEY_SPACE) or Input.is_key_pressed(KEY_ENTER)
	if isle: isle.step(press)
	if isle.done if isle else (f > 30 and press):
		_home(sheet.get_meta("ware"))
		sheet.get_parent().queue_free()
		sheet = null
		act_held = true
		x_held = true
		jump_held = true

func _update_rest() -> void:              # HandleInnStay: dark, the inn's piece, light again; he is well
	rest_f += 1
	if rest_f == 45:
		_play("rest")
		journey.hearts = 4.0
		_home(deal_ware)
	var end := 45 + rest_long
	veil.color.a = maxf(veil.color.a, smoothstep(0.0, 40.0, rest_f) * (1.0 - smoothstep(end, end + 45.0, rest_f)))
	if music:
		music.volume_db = lerpf(_music_db(), -60.0, smoothstep(0.0, 40.0, rest_f) * (1.0 - smoothstep(end, end + 45.0, rest_f)))
	if rest_f >= end + 45:
		rest_f = -1
		_keeper_says(deals.night.after, deal_ware)

func _leave(scene: String, dir: Vector2) -> void:
	if not going.is_empty():
		return                               # she is still speaking
	if spec.has("shop") and (load_act == "hold" or to_room == 0 or spec.shop.get("rooms", false)):      # rooms = the way out of the shop leads into another room of the house (660)
		going = [scene, dir]
		_keeper_says(spec.shop.thief if load_act == "hold" else spec.shop.bye_when[1] if spec.shop.has("bye_when") and _flag(spec.shop.bye_when[0]) else spec.shop.bye)
		return
	super(scene, dir)

func _physics_process(dt: float) -> void:
	_update_load()
	_update_throw()
	super(dt)
	for h in heaps.duplicate():
		if not h.step():
			heaps.erase(h)
			h.queue_free()
	if puff:
		puff.tick()
	for w in wares:
		if w.act == "fly":
			_update_flight(w)
		if w.act == "given":
			w.f += 1.0
			if w.f >= 26.0:
				w.act = "gone"
				w.node.visible = false
	if rest_f >= 0:
		_update_rest()
	if sheet != null:
		_update_sheet()
	if talk_mode != "":
		return
	if deal != "":
		_deal_done()
	elif not going.is_empty() and leaving == "":
		if load_act == "hold":               # the ware stays here
			_home(carried)
			carried = {}
			load_act = ""
			_snap(10)
		var g := going
		super._leave(g[0], g[1])
	elif not greeted and spec.has("shop") and walk_left == 0 and leaving == "":
		greeted = true
		_keeper_says(spec.shop.hello)
