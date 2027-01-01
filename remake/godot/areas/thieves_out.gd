extends "res://mercator.gd"
# The top script of all outdoor rooms (route.tscn; one scene for all since 2026-12-25, he walks from room to room without a change of scene).  Its own part = outside of the thieves' hideout: 183 = the landing stage of Ryuma with the rafts.  Facts and flags: remake/lib/areas/thieves.md.
# Dexter bars the stage until the men of 622 send him (4.0).  Standing on the raft Friday asks (CSA_0016), it carries him into the cave (185) and back; once Kayla comes by raft with Ink and Wally (scenes 36 .. 39, flag 4.6).
const LINES := {22: {"lines": ["0563"], "yes": ["0564"], "no": ["0565"]}, 220: {"lines": ["0560"], "yes": ["0561"], "no": ["0562"]}, 36: {"lines": ["0571"]}, 37: {"lines": ["0572", "0573", "0574"]}, 38: {"lines": ["0575", "0576", "0577"]}, 39: {"lines": ["0578"]}}
const RAFT := 53
const LIFT := 4.0                         # the rafts float: the model (nole_things/Raft.glb) reaches 3.5 below its foot and the water lies at 1.2, its logs were half under water (user 2026-12-25: 'durch das Floss durch')
var kayla_hidden := false                 # Kayla's raft waits out of sight until she comes (condition 26, user 2026-12-25: 'sehe Kayla und Co. schon, bevor ihr Auftritt ist')
var after := Callable()
var sails := 0                            # 1 = off to the cave
var asked := false

func _add_person(base: String, e: Dictionary) -> void:
	if int(e.type) != RAFT or number != 183:
		super(base, e)
		return
	var p := Vector3(e.x, e.y, e.z + LIFT)
	var d := {"kind": "thing", "i": int(e.i), "type": RAFT, "pos": p, "prev": p, "home": p, "half": 16.0, "tall": 8.0, "height": 8.0, "dir": int(e.dir), "face": 0.0, "speed": float(e.speed), "prog": e.prog, "pc": 0, "left": -1.0,
		"on": true, "show": 1.0, "gone": false, "foe": false, "stats": [0, 1, 0], "grav": false, "fall": 0, "act": "", "lift": false, "door": false, "lock": "", "pressed": false, "flash": 0, "talk": -1, "talking": false, "mode": "thing", "shift": Vector3.ZERO}
	var n := _model(base, {"file": "nole_things/Raft.glb"})
	if n:
		world.add_child(n)
		d.node = n
	things.append(d)
	slot[d.i] = d

func _setup_story(base: String, room: int) -> void:
	super(base, room)
	if number != 183: return
	var back: bool = str(journey.get("from", "")).begins_with("dun")
	_away(1 if back else 3)               # DoCustomRoomActions: only one raft is there, the one he comes with or the one that waits
	for i in [5, 6, 7]:                    # Kayla, Ink and Wally stand on their raft
		if slot.has(i):
			slot[i].stiff = true
			slot[i].pos.z += LIFT
			slot[i].home.z += LIFT
	if slot.has(4) and slot[4].on and not _flag("4.6"):
		kayla_hidden = true
		for i in [4, 5, 6, 7]:
			if slot.has(i) and slot[i].has("node"): slot[i].node.visible = false
	for y in [25, 26]:                      # room for him on the water under the raft; only where it lies
		for x in [27, 28]: cells[Vector2i(x, y)] = [0.0, false]
	cells[Vector2i(27, 27)] = [16.0, false]
	cells[Vector2i(27, 28)] = [16.0, false]
	cells[Vector2i(28, 27)] = [16.0, true]

func _away(i: int) -> void:
	if slot.has(i):
		slot[i].on = false
		slot[i].gone = true
		if slot[i].has("node"): slot[i].node.visible = false

func _arrive_here() -> void:
	if journey.get("vine", false):              # up the vine out of the well (271 -> 726, 290 -> 545): he stands beside the hole
		for q in data.get("shafts", []):
			if "dun%d" % int(q.to) != str(journey.get("from", "")): continue
			journey.erase("vine")
			var low := Vector2(1e9, 1e9)
			var high := Vector2(-1e9, -1e9)
			for c in q.cells:
				low = low.min(Vector2(c[0], c[1]) * 16.0)
				high = high.max(Vector2(c[0] + 1, c[1] + 1) * 16.0)
			_arrive(Vector2((low.x + high.x) / 2.0, high.y + 12.0), Vector2(0, 1), 0)
			return
	if number == 183 and str(journey.get("from", "")).begins_with("dun"):
		pos = Vector3(448, 72, 8)
		prev_pos = pos
		facing = 0.0
		dark = 1.0
		held = true
		armed = false
		on_raft = 3
		return
	super()
var on_raft := -1                         # the raft that carries him now

func _condition(n: int, d: Dictionary) -> bool:
	if number == 183:
		var r := _raft_here()
		match n:
			18: return pos.z > 14.0 and grounded and not _on_raft(r)
			16: return _on_raft(r) and grounded and absf(pos.x - r.pos.x) < 9.0 and absf(pos.y - r.pos.y) < 9.0
			17: return grounded and vel.length() < 0.1
			26:
				if floori(pos.x / 16.0) == 24 and grounded: _scene_song("22")
				return floori(pos.x / 16.0) == 24 and grounded      # TA_1A: Player_X = $24 (the map begins at 12): on the FIRST way to the raft they drift past
	return super(n, d)

func _raft_here() -> Dictionary:
	if number != 183: return {}
	for i in [1, 3]:
		if slot.has(i) and slot[i].on: return slot[i]
	return {}

func _on_raft(r: Dictionary) -> bool: return not r.is_empty() and _rides(r)

func _run(d: Dictionary) -> void:
	if d.type == RAFT and d.pc < d.prog.size() and d.prog[d.pc][0] == "MoveNoClip":
		var before: Vector3 = d.pos
		var with_him: bool = on_raft == d.i or _rides(d)
		if with_him: on_raft = d.i
		super(d)
		var v: Vector3 = d.pos - before
		if with_him: pos += v
		if d.i == 4:
			for i in [5, 6, 7]:
				if slot.has(i) and not slot[i].gone: slot[i].pos += v
		return
	super(d)

func _tell(d: Dictionary, e: Dictionary, then := Callable()) -> void:
	talk_npc = d if d.get("kind", "") == "person" and not d.get("ghost", false) else {}
	if not talk_npc.is_empty(): d.talking = true
	after = then
	talk_entry = e
	talk_queue = e.lines.duplicate()
	talk_asked = false
	_next_message()

func _next_message() -> void:
	super()
	if talk_mode == "" and after.is_valid():
		var f := after
		after = Callable()
		f.call()

func _scene(n: int, d: Dictionary) -> void:
	if number != 183:
		super(n, d)
		return
	print("story: scene %d in %d" % [n, number])
	match n:
		25: pass
		26: on_raft = -1
		22:
			_tell({}, LINES[220 if not _flag("cave_seen") else 22], func():
				if talk_yes:
					_set_flag("cave_seen")
					sails = 1
					on_raft = 1 if slot[1].on else 3
					_put_flag(1, 0, true)
				else: held = false)
		36, 37, 38, 39:
			watch = n < 39
			if n == 36: yaw_before = yaw
			_tell(slot.get({36: 5, 37: 5, 38: 5, 39: 5}[n], d), LINES[n])
		_: super(n, d)

func _exits() -> void:
	if held: return
	if _step_later(): return
	super()

# ---- what the story brings later in two rooms under the open sky (RoomGfxSwapFlags $004FEA, missing until 2027-01-01) -------------------------------------------------------
# 637: a warp plate between the firs before the north gate, to 171, once Lara is free (39.1).  515: a vine lies rolled up at the edge of the step; whoever stands there makes it fall, from then on it hangs (56.1).
const PLATE := Vector3(80, 176, 32)
const VINE := {"x": 264.0, "y": 256.0, "dir": [0, -1], "low": 16.0, "top": 64.0, "edge": 10.0, "vine": true}
var on_plate := true                     # he has not stepped off since he came
var roll: Node3D
func _add_people(base: String) -> void:
	super(base)
	roll = null
	on_plate = true
	if number == 637 and _flag("39.1"):
		for x in [-8.0, 8.0]:
			for y in [-8.0, 8.0]:
				var n := _model(base, {"file": "labyrinth_things/Pad_Nole.glb"})
				if n == null: continue
				world.add_child(n)
				n.position = _at(PLATE.x + x, PLATE.y + y, PLATE.z)
	if number == 515:
		if _flag("56.1"): _hang_vine(base)
		else:
			roll = _model(base, {"file": "ost_things/Vine_Roll.glb"})
			if roll != null:
				world.add_child(roll)
				roll.position = _at(VINE.x, VINE.y - 8.0, VINE.top)

func _hang_vine(base: String) -> void:
	ladders.append(VINE.duplicate())
	var n := _model(base, {"file": "ost_things/Vine.glb"})
	if n == null: return
	world.add_child(n)
	n.position = _at(VINE.x, VINE.y + 1.5, VINE.low)
	n.scale.y = (VINE.top - VINE.low) / 64.0

func _step_later() -> bool:
	if leaving != "" or walk_left > 0 or not grounded: return false
	if number == 515 and roll != null and Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0)) == Vector2i(16, 15) and pos.z > 60.0:
		roll.visible = false
		roll = null
		_set_flag("56.1")
		_play("drop")
		_hang_vine(assets_base)
	if number == 637 and _flag("39.1"):
		var here := absf(pos.x - PLATE.x) < 16.0 and absf(pos.y - PLATE.y) < 16.0 and absf(pos.z - PLATE.z) < 3.0
		if not here: on_plate = false
		elif not on_plate:
			on_plate = true
			_play("warp")
			to_dun = 171
			_leave(Areas.scene(171), Vector2.ZERO)
			return true
	return false

func _update_npcs() -> void:
	super()
	if sails == 1 and leaving == "" and on_raft >= 0 and pos.y < 7.5 * 16.0:
		to_dun = 185
		_leave(Areas.scene(185), Vector2.ZERO)
		walk_left = 0

func _pack() -> Dictionary:
	var j := super()
	if sails == 1 and to_dun >= 0: j.from = "out183"
	return j

var watch := false                       # the camera turns to Kayla's raft: it passes in the south, behind the back of the usual view
var yaw_before := 1000.0
func _process(dt: float) -> void:
	if number != 183:
		super(dt)
		return
	if free_cam and yaw_before < 999.0 and slot.has(4):
		var to := Vector2(slot[4].pos.x - pos.x, slot[4].pos.y - pos.y)
		var want := rad_to_deg(atan2(-to.x, -to.y)) if watch or talk_mode != "" else yaw_before
		yaw = rad_to_deg(lerp_angle(deg_to_rad(yaw), deg_to_rad(want), minf(1.0, dt * 2.5)))
		if not watch and talk_mode == "" and absf(angle_difference(deg_to_rad(yaw), deg_to_rad(yaw_before))) < 0.02: yaw_before = 1000.0
	super(dt)
	if kayla_hidden and slot.has(4) and int(slot[4].pc) >= 2:      # TA_1A met: they drift past behind his back (the camera turns to them for scene 36)
		kayla_hidden = false
		for i in [4, 5, 6, 7]:
			if slot.has(i) and slot[i].has("node") and not slot[i].gone: slot[i].node.visible = true
	for d in things:
		if d.type == RAFT and d.has("node") and not d.on: d.node.visible = false      # HideSprite at the end of Kayla's way: the empty raft is gone too
		if d.type == RAFT and d.has("node") and d.on:
			var p: Vector3 = d.prev.lerp(d.pos, Engine.get_physics_interpolation_fraction())
			d.node.position = _at(p.x, p.y, p.z + 0.5 * sin(Time.get_ticks_msec() * 0.0021 + d.i))
