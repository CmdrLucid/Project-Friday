extends "res://areas/ost.gd"
# THE WELL OF DESTEL (rooms 270 .. 290; facts, flags and state: remake/lib/areas/brunnen.md, rooms: remake/lib/areas/brunnen.py).  Vines that lead out into the open come from ost.gd.
# Here: down the well (726 -> 271) and the hole of 545, the ghosts of 270 that come again and again, enemies that wait in the niches of 284 / 286 until he stands on the plate, the four plates of 274, Pockets (281),
# Quake (288) with the Healing Boots, the goddess (290).
const GODDESS := 0x2E
const WELL_GHOST := 34
const QUAKE := 167
const BOOTS := 199
const STUN := 83.0 / 0.75               # after the stillness Nigel cannot walk for 83 passes there, if he stood on the ground (InputPlayback 8, measured in the running original)
const STILL := 128                      # vsyncs everything stands still while the picture trembles, after the blow and after the leap (sub_1AEE66: 8 steps of 16, 9 .. 2 pixels)
const QUAKE_AIR := 32.0               # passes of his leap (24 there)
const QUAKE_BACK := 32.0              # so far a stroke throws him back
const LOOK_HERE := {
	34: {"pace": 0.75, "from": 20.0, "front": 24.0, "side": 12.0, "high": 20.0, "notice": 300.0, "see": [300.0, 300.0, 300.0], "rate": {"Attack": 1.6}, "strikes": [["Attack", 0.0, 22.0, 11.0, 1.0, ""]]},
	59: {"pace": 0.75, "from": 38.0, "front": 48.0, "side": 18.0, "high": 40.0, "notice": 170.0, "see": [96.0, 48.0, 64.0], "rate": {"Attack": 1.9}, "strikes": [["Leap", 64.0, 88.0, 32.0, 0.008, ""], ["Attack", 32.0, 56.0, 16.0, 0.004, "step"], ["Attack", 0.0, 40.0, 16.0, 1.0, [["", 0.7], ["slow", 1.0]]]]},
	# EnemyAI_StoneWarrior (read and watched in the running original 2026-12-26): he stands until Nigel is 96 before, 32 behind or 48 beside him, then follows for good; 48 .. 128 away 7 of 1000 a blow on the ground,
	# near and before him half leaps, half blows.  Struck while he walks he is thrown back 32 and leaps at Nigel at once; in the air nothing harms him, and who is under him is hurt.
	167: {"pace": 0.75, "from": 40.0, "front": 48.0, "side": 18.0, "high": 46.0, "notice": 260.0, "see": [96.0, 32.0, 48.0], "rate": {"Attack": 1.0}, "leap": [QUAKE_AIR, 28.0, 28.0],
		"strikes": [["Attack", 48.0, 128.0, 128.0, 0.007, ""], ["Leap", 0.0, 42.0, 18.0, 0.5, ""], ["Attack", 0.0, 42.0, 18.0, 1.0, ""]]}}
var stun := 0.0
var tremor := 0
var blessed := false

func _init() -> void:
	super()
	key_door = "shrine_movers/Door_Shrine.glb"
	PEOPLE.erase(81)                        # here plates one stands on (274, 284, 286), not somebody unseen who runs a scene
	forms.merge({113: "thieves_things/Platform_Plank", 17: "massan_household/Vase"}, true)
	fighters.merge({129: "slime", 34: "monsters/Ghost_Blue.glb", 27: "monsters/Lizard_Red.glb", 39: "monsters/Unicorn_Red.glb", 23: "monsters/Ninja_Black.glb", 55: "monsters/Mushroom_Red.glb", 59: "monsters/Giant_Black.glb",
		42: "monsters/Skeleton_Violet.glb", 31: "monsters/Knight_Gold.glb", 150: "monsters/Spectre_Orange.glb", 167: "monsters/Quake_Grey.glb"}, true)

func _room_vars() -> Array: return super() + ["boots", "blessed"]

func _build_environment() -> void:
	super()
	if cave != null: return
	for n in get_children():
		if n is WorldEnvironment:
			n.environment.background_color = Color(0.004, 0.008, 0.014)
			n.environment.fog_light_color = n.environment.background_color
			n.environment.ambient_light_color = Color(0.66, 0.80, 0.98)
			n.environment.ambient_light_energy = 0.50
		elif n is DirectionalLight3D: n.light_color = Color(0.86, 0.94, 1.0)

func _update_label() -> void:
	super()
	if label != null and label.text != "": label.text = label.text.replace("Mir", "Brunnen")

# ---- in and out ---------------------------------------------------------------------------------------------------------------------------
func _arrive_here() -> void:
	var from := str(journey.get("from", ""))
	if not journey.has("fall") and not ladders.is_empty() and (number == 271 and from == "out726" or number == 290 and from == "out545"):      # down the shaft, beside the vine
		var l: Dictionary = ladders[-1]
		_arrive(Vector2(l.x + l.dir[0] * -24.0, l.y + l.dir[1] * -24.0), Vector2(-l.dir[0], -l.dir[1]), 0)
		pos.z = float(l.low) + 150.0
		prev_pos = pos
		grounded = false
		return
	super()

# ---- who fights here --------------------------------------------------------------------------------------------------------------------------
func _add_fighter(base: String, e: Dictionary) -> void:
	var before := foes.size()
	super(base, e)
	if foes.size() == before: return
	var d: Dictionary = foes[-1]
	if LOOK_HERE.has(d.type):
		d.look = LOOK_HERE[d.type]
		d.height = d.look.high
	if not e.prog.is_empty() and e.prog[0][0] == "WaitFlagSet":      # up in his niche until the plate is pressed (284, 286)
		d.calm = true
		d.perch = Vector3(e.x, e.y, e.z)
		d.drop = 0.0
		d.rooted = false

const NICHE_LEAP := 34.0
func _move_foe(d: Dictionary, to: Vector2) -> void:
	if d.has("perch"):
		d.prev = d.pos
		var goal := Vector2(d.perch.x, d.perch.y)      # over the spikes on to the middle floor
		if d.perch.x < box[0]: goal.x = box[0] + 40.0
		else: goal.y = box[1] + 40.0
		if not temp.has("1.0") and not d.has("leap"):
			d.act = "Stand"
			d.f += 1.0
			d.face = atan2(goal.x - d.perch.x, goal.y - d.perch.y)
			return
		if not d.has("leap"): _play("jump")
		d.leap = float(d.get("leap", -float(int(d.i) % 4) * 9.0)) + 1.0
		var t := clampf(d.leap / NICHE_LEAP, 0.0, 1.0)
		var low = _cell_top(goal.x, goal.y)
		var z := float(low if low != null else 112.0)
		var p := goal * t + Vector2(d.perch.x, d.perch.y) * (1.0 - t)
		d.pos = Vector3(p.x, p.y, lerpf(d.perch.z, z, t * t) + 22.0 * 4.0 * t * (1.0 - t) * 0.6)
		if t >= 1.0:
			d.erase("perch")
			d.calm = false
			d.floor = z
			d.pos.z = 0.0
			d.home = Vector3(goal.x, goal.y, 0.0)
			d.prev = d.pos
			_play("land")
			_act(d, "Stand")
			d.wait = 10
		return
	if d.type == WELL_GHOST and d.act == "Gone" and d.f >= 70.0 and d.f < ORC_AGAIN: d.f = ORC_AGAIN      # CheckRespawnGhost: their maker stands out of reach, so they come for ever
	var was: String = d.act
	super(d, to)
	if d.type == QUAKE: _quakes(d, was, to)

func _show_foe(d: Dictionary, now: float) -> void:
	super(d, now)
	if d.has("perch") and d.has("node"): d.node.position = _at(lerpf(d.prev.x, d.pos.x, now), lerpf(d.prev.y, d.pos.y, now), lerpf(d.prev.z, d.pos.z, now))

func _down(d: Dictionary) -> bool: return d.has("perch") or d.type == QUAKE and d.act == "Leap" and d.f < QUAKE_AIR or super(d)      # in the air nothing harms him (Flags4 bit 0)

func _begin(d: Dictionary, to: Vector2) -> bool:      # his arena goes down in steps of 16: he strikes at Nigel one or two steps above or below him too (there the box of the blow is 128 high)
	if d.type != QUAKE or absf(pos.z - d.floor) > 34.0: return super(d, to)
	var was: float = d.floor
	d.floor = pos.z
	var r := super(d, to)
	d.floor = was
	return r

func _act(d: Dictionary, what: String) -> void:
	if d.get("type", 0) == QUAKE and d.has("look"):
		if what == "Hit":                      # neither a stroke of his nor a leap is stopped by one of Nigel's
			if d.act in ["Attack", "Leap"]:
				d.push = Vector2.ZERO
				return
			d.push = Vector2(d.pos.x - pos.x, d.pos.y - pos.y).normalized() * QUAKE_BACK
		if testing and what in ["Attack", "Leap", "Hit"]: print("quake: %s, health %d" % [what, int(d.health) / 256])
	super(d, what)

func _struck_look(d: Dictionary) -> void:
	if d.get("type", 0) != QUAKE or d.act == "Hit" or d.act == "Fall": super(d)

func _quakes(d: Dictionary, was: String, to: Vector2) -> void:
	if was == "Hit" and d.act == "Stand" and leaving == "":      # the answer to every stroke that threw him back
		d.dir = to.normalized() if to.length() > 1.0 else Vector2(sin(d.face), cos(d.face))
		d.face = atan2(d.dir.x, d.dir.y)
		_act(d, "Leap")
	if d.act == "Leap":
		if d.f > 4.0 and d.f <= QUAKE_AIR and not d.done and absf(d.pos.x - pos.x) < 21.0 and absf(d.pos.y - pos.y) < 21.0 and pos.z < d.pos.z + d.height and d.pos.z < pos.z + 30.0:
			if _untouchable():
				d.done = true
				_narrow(d)
			elif _hurt(d): d.done = true
		if d.f == QUAKE_AIR: _trembles()
	if d.act != "Attack" or d.f != ceilf(d.hit_at): return
	_trembles()
	impact.dust(_at(d.pos.x + sin(d.face) * 40.0, d.pos.y + cos(d.face) * 40.0, d.floor))
	if grounded and safe == 0 and not _untouchable() and Vector2(d.pos.x - pos.x, d.pos.y - pos.y).length() < 220.0: stun = STUN
	if testing: print("quake: the ground shakes, stun %d" % int(stun))

func _trembles() -> void:
	_quake()
	tremor = STILL
	frozen = STILL                        # training.gd: nothing moves
	only_two = false

func _update_camera() -> void:
	super()
	if tremor > 0 and feel.shake: cam.v_offset = (2.0 + float((tremor - 1) / 16)) / 16.0 * 0.6 * (1.0 if tremor / 2 % 2 == 0 else -0.35)      # up and down as there, a little less wide

func _load_busy() -> bool: return stun > 0.0 or super()
func _guide(mv: Vector2) -> Vector2: return Vector2.ZERO if stun > 0.0 else super(mv)

func _physics_process(dt: float) -> void:
	tremor = maxi(0, tremor - 1)
	var still := frozen > 0
	super(dt)
	if still: return
	stun = maxf(0.0, stun - 1.0) if safe == 0 else 0.0      # a hit wakes him
	if leaving != "" or walk_left > 0 or talk_mode != "" or held or not grounded: return
	var kind: int = floor_kind.get(Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0)), 0)
	if kind != GODDESS: blessed = false
	elif not blessed:
		blessed = true
		var v := _hud_values()
		if v[0] < v[1]:
			_set_life(v[1])
			_play("heal")
			print("brunnen: healed by the goddess")

# ---- plates, Pockets -------------------------------------------------------------------------------------------------------------------------
func _condition(n: int, d: Dictionary) -> bool:
	match n:
		95: return ["1.0", "1.1", "1.2", "1.3"].all(func(f): return temp.has(f))      # TA_5F: all four plates of 274 at once
		115: return grounded and Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0)) == Vector2i(28, 20) and walk_left == 0      # TA_73
	return super(n, d)

func _run(d: Dictionary) -> void:
	if number == 281 and d.get("type", 0) == 122:
		_pockets(d)
		return
	super(d)

var fled := -1.0
func _pockets(d: Dictionary) -> void:      # CSA_012A: he sees Nigel come in, two lines, then he jumps down from the ledge and runs for it
	if fled < 0.0:
		if not _condition(115, d): return
		fled = 0.0
		held = true
		walk_to = Vector2.INF
		d.face = atan2(pos.x - d.pos.x, pos.y - d.pos.y)
		facing = atan2(d.pos.x - pos.x, d.pos.y - pos.y)
		_says(["07DD", "07DE"], "")
		return
	if talk_mode != "": return
	fled += 1.0
	var down := clampf((fled - 22.0) / 34.0, 0.0, 1.0)
	_walks(d, true)
	if fled < 22.0:
		d.pos.y -= 1.0 if d.pos.y > 330.0 else 0.0
		d.pos.x -= 1.4
		d.face = -PI / 2
	else:                                     # over the edge in the north, down into the passage below (192 deep), out by its door in the west
		if fled == 22.0: _play("jump")
		d.face = PI
		d.pos.y = lerpf(d.pos.y, 262.0, 0.09)
		d.pos.z = 192.0 * (1.0 - down * down) + 20.0 * 4.0 * down * (1.0 - down)
		if down >= 1.0:
			d.pos.z = 0.0
			d.face = -PI / 2
			d.pos.x -= 1.8
	if fled == 60.0:
		held = false
		_set_flag("41.1")
	if fled > 170.0: _vanish(d, true)

# ---- Quake's treasure: it comes down on its plate once he is beaten (52.3) --------------------------------------------------------------------------
var boots := {}
func _add_thing(base: String, e: Dictionary) -> void:
	if int(e.type) != BOOTS:
		super(base, e)
		if int(e.type) == VASE and slot.has(int(e.i)): slot[int(e.i)].merge({"lift": true, "grav": true}, true)      # 289: it holds the switch down
		return
	if _bag("healing_boots") > 0: return
	var n := _model(base, {"file": "brunnen_things/Healing_Boots.glb"})
	if n == null: return
	world.add_child(n)
	boots = {"node": n, "at": Vector3(e.x, e.y, e.z)}

func _update_npcs() -> void:
	super()
	_step_moved()
	if number == 274:                         # crates lie on a grid of 8 there: nearly over a hole is over it
		for w in things:
			if w.type != 22 or w.act != "" or w.pos.z < 130.0: continue
			for q in things:
				if q.type == 81 and q.pos.z < 120.0 and absf(q.pos.x - w.pos.x) < 5.0 and absf(q.pos.y - w.pos.y) < 5.0:
					w.pos.x = q.pos.x
					w.pos.y = q.pos.y
	if boots.is_empty(): return
	if slot.has(1): boots.at.z = slot[1].pos.z + slot[1].tall
	boots.node.position = _at(boots.at.x, boots.at.y, boots.at.z)
	if talk_mode != "" or held or absf(pos.x - boots.at.x) > 17.0 or absf(pos.y - boots.at.y) > 17.0 or boots.at.z - pos.z > 24.0 or not grounded: return
	boots.node.queue_free()
	boots = {}
	_give("healing_boots")
	_play("found")
	_say("Found the Healing Boots. Put on, they heal Nigel while he walks.")

func _alive() -> int:                       # those who are on their way down from their niches count too, else the gate would open at once; before the plate they do not, as in the original: the chest of 284 falls down as a bait
	return super() + (foes.filter(func(f): return f.has("perch")).size() if temp.has("1.0") else 0)

# 289 (user 2026-12-26, and so the program of the original): the ledge is 32 high, his jump 28: he sets the vase before it as a step.  The enemies come up after him the same way (sub_18360 behind FollowJump: whatever is at most $10
# high in front of them they jump on, a thing as well as a floor), and one of THEM treads on the switch: the platform to the door is there as long as he stands on it.
var steps_were := []
func _steps_now() -> Array: return things.filter(func(w): return w.lift and w.on and w.act == "" and w.tall <= 16.5)
func _foe_top(x: float, y: float):
	var t = super(x, y)
	if t == null: return t
	for w in _steps_now():
		if absf(x - w.pos.x) <= w.half and absf(y - w.pos.y) <= w.half and w.pos.z >= t - 1.0: t = maxf(t, w.pos.z + w.tall)
	return t
func _step_in(c: Vector2i) -> Dictionary:
	for w in _steps_now():
		if floori(w.pos.x / 16.0) == c.x and floori(w.pos.y / 16.0) == c.y: return w
	return {}
func _foe_cell(c: Vector2i):
	var w := _step_in(c)
	return super(c) if w.is_empty() else w.pos.z + w.tall
func _foe_aim(c: Vector2i) -> Vector2:
	var w := _step_in(c)
	return super(c) if w.is_empty() else Vector2(w.pos.x, w.pos.y)
func _step_moved() -> void:                 # the way over a vase is another one once it stands elsewhere; who stood on it comes down
	var now := _steps_now().map(func(w): return Vector3i(w.pos))
	if now == steps_were: return
	steps_were = now
	ways_at = Vector2i(999, 999)
	for d in foes:
		if not d.has("floor") or d.has("perch") or _out(d): continue
		var top := -999.0
		for o in [Vector2(-HALF, -HALF), Vector2(HALF, -HALF), Vector2(-HALF, HALF), Vector2(HALF, HALF)]:
			var t = _foe_top(d.pos.x + o.x, d.pos.y + o.y)
			if t != null: top = maxf(top, t)
		if top < -900.0 or top > d.floor - 1.0: continue
		d.hop_from = d.floor - top
		d.hop_n = 0
		d.floor = top
