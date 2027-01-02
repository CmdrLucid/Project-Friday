extends "res://dungeon.gd"
# THE THIEVES' HIDEOUT (rooms 184..226; facts, state and flags: remake/lib/areas/thieves.md, rooms: remake/lib/areas/thieves.py).  The programs of the original run in acts.gd; here is what they need besides:
# ladders and a vine that lead into the next room, lifts, the raft, balls that follow him (FollowNoJump), the slab of the goddess (219: flag 0.3, the water is gone), the floor that breaks (203: 11.2), scenes.
const KIN := {186: 185, 193: 192, 208: 207, 220: 219, 225: 224}      # versions of one room: a way that leads to one leads to the other
const LOOKS := {   # as OTHER in route.gd
	163: {"pace": 0.0, "from": -99.0, "high": 36.0, "notice": 0.0}}         # a statue that can be broken
const LINES := {      # scenes of the hideout: message numbers (lang/en_tone.json); CSA_0018 .. CSA_0078 in dialogueactions.asm
	24: {"lines": ["0566"], "yes": ["0567"], "no": ["0568"]}, 31: {"lines": ["0569"]}, 32: {"lines": ["056A"]}, 103: {"lines": ["056B", "056C"]}, 104: {"lines": ["0579"]}, 1040: {"lines": ["057A", "057B", "057C", "057D", "057E", "057F", "0580", "0581", "0582", "0583"]},
	114: {"lines": ["0584"]}, 115: {"lines": ["0585", "0586", "0587", "0588", "0589", "058A"]}, 116: {"lines": ["058B", "058C"]}, 117: {"lines": ["058D"]}, 118: {"lines": ["058E", "058F", "0590", "0591", "0592"]}}
var after := Callable()               # what happens when a scene has been read to the end
var to_rail := ""                     # climbs into the next room: "up", "down"
var lift_up := false
var lids: Array = []
var lid_t := -1
var out_there: Node3D                 # 226

func _init() -> void:
	forms[78] = "thieves_things/Body"
	forms[113] = "thieves_things/Platform_Plank"
	fighters[29] = "monsters/Knight_Teal.glb"
	fighters[30] = "monsters/Knight_White.glb"
	fighters[57] = "monsters/Giant_Violet.glb"
	fighters[163] = "monsters/Golem_White.glb"

func _kin(n: int) -> int: return KIN.get(n, n)

# ---- the room ----------------------------------------------------------------------------------------------------------
func _read_room() -> void:
	super()
	for c in data.cells:
		var k := Vector2i(int(c[0]), int(c[1]))
		if c[5] == "o":                     # also the cell of a ladder in the hole
			floor_kind[k] = 7
			cells[k] = [-72.0, false]
		elif c[5] == "^" and int(c[4]) == 0x10: floor_kind[k] = 0x10
	if number == 203 and _flag("11.2"): _open_floor()
	for e in data.things:
		if int(e.type) == 163: e.stats = [1, 0, 1]
		if int(e.type) == 139: e.type = 119      # looks like the others and cannot be broken either (its record is not hostile)
	ladders = []
	for l in data.get("ladders", []):
		ladders.append({"x": float(l.x), "y": float(l.y), "dir": [int(l.dx), 0], "low": float(l.low), "top": float(l.top), "up": int(l.up), "down": int(l.down), "vine": bool(l.vine), "near": float(l.get("near", 2.0))})

func _open_sky() -> bool: return number == 226
func _built(n: int) -> bool: return n != 226 and super(n)      # its ground is an outdoor one, the room itself is one of ours

func _build_environment() -> void:
	super()
	if not data.get("green", false): return
	for n in get_children():                 # the green rooms have the light of the waterfall shrine
		if n is WorldEnvironment:
			n.environment.ambient_light_color = Color(0.60, 0.70, 0.82)
			n.environment.ambient_light_energy = 0.46
		elif n is DirectionalLight3D: n.light_color = Color(0.90, 0.95, 1.0)

func _build_training() -> Array:
	var items := super()
	if number == 226: _headland(items)
	_hang_lids()
	_candles()
	return items

func _hang_lids() -> void:
	for k in 8:
		var p := "dungeon_rooms/Dun%d_Lid%d.glb" % [number, k]
		if not FileAccess.file_exists(assets_base.path_join(p)) or _flag("11.2"): break
		var n := _model(assets_base, {"file": p})
		if n:
			n.position = _at(0, 0, 0)
			world.add_child(n)
			lids.append(n)

func _candles() -> void:                     # belong to their wall: gone with it before the camera
	for c in data.get("candles", []):
		var n := _model(assets_base, {"file": "thieves_things/Wall_Candle.glb"})
		if n == null: break
		var t: float = c[2] * 16.0
		n.position = _at(t, c[1] * 16.0, c[3]) if c[0] == "N" else _at(c[1] * 16.0, t, c[3])
		n.rotation.y = 0.0 if c[0] == "N" else PI / 2
		world.add_child(n)
		on_walls.append([n, c[4]])

func _room_vars() -> Array: return super() + ["on_walls", "lids", "lid_t"]
func _set_up_beside() -> void:
	_candles()
	_hang_lids()

# the grey and the green rooms have their own light: where they share a cave it changes softly when he goes over
var mood := []
func _light_of(green: bool) -> Array: return [Color(0.60, 0.70, 0.82), 0.46, Color(0.90, 0.95, 1.0)] if green else [_c(cave.look.ambient), 0.42, _c(cave.look.sun)]
static func _c(a: Array) -> Color: return Color(a[0], a[1], a[2])
func _went_over(_from: int) -> void: mood = _light_of(data.get("green", false))
func _show_mood(dt: float) -> void:
	if mood.is_empty(): return
	var f := clampf(dt * 1.8, 0.0, 1.0)
	for n in get_children():
		if n is WorldEnvironment:
			n.environment.ambient_light_color = n.environment.ambient_light_color.lerp(mood[0], f)
			n.environment.ambient_light_energy = lerpf(n.environment.ambient_light_energy, mood[1], f)
		elif n is DirectionalLight3D: n.light_color = n.light_color.lerp(mood[2], f)

const DOOR := Vector3(80, 184, 64)
var door_slab: Node3D
func _headland(items: Array) -> void:      # 226: ground, trees and sea of the outdoor rooms, the door of the treasure room in the rock
	Slime.sunny = true
	var out: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(_out_path(226)))
	items.append({"file": "outdoor_ground/Out226.glb", "at": Vector2.ZERO, "yaw": 0.0})
	for i in out.items: items.append({"file": i[0], "at": Vector2(i[1], i[2]), "low": float(i[3]), "yaw": float(i[4]), "size": float(i[5])})
	for f in ["Treasure_Gate", "Treasure_Gate_Slab"]:
		var n := _model(assets_base, {"file": "thieves_things/%s.glb" % f})
		if n == null: continue
		world.add_child(n)
		n.position = _at(DOOR.x + 9.0, DOOR.y, DOOR.z)      # the broken rock stands out that far
		n.rotation.y = PI / 2
		if f == "Treasure_Gate_Slab": door_slab = n
		for m in n.find_children("*", "MeshInstance3D", true, false):
			for i in m.mesh.get_surface_count():
				var a = m.mesh.surface_get_material(i)
				if a is BaseMaterial3D and a.resource_name == "tgate_dark": a.cull_mode = BaseMaterial3D.CULL_DISABLED      # the dark behind the arch
	if _flag("11.1"): door_slab.visible = false
	else:
		for y in [10, 11, 12]: cells[Vector2i(5, y)] = [64.0, true]

var on_walls: Array = []
func _show_walls(dt: float) -> void:
	super(dt)
	if cave != null and cave.look.get("keep", 0) == 0:      # a wall seen from behind is clear, but its upper stones hung in the air (188, user 2027-01-02)
		for w in walls.values():
			var on: bool = (cam.global_position - w.at).dot(w.to) > 0.0
			w.seen = 1.0 if on else 0.0
			for m in w.parts: if is_instance_valid(m): m.visible = on
	for q in on_walls: q[0].visible = not walls.has(q[1]) or walls[q[1]].seen > 0.5

# ---- coming in ---------------------------------------------------------------------------------------------------------
func _arrive_here() -> void:
	if journey.has("rail") and not ladders.is_empty():      # on the ladder, from the room above or below
		var l: Dictionary = ladders[0]
		var up: bool = journey.rail == "up"
		var s := _ladder_spot(l, STAND)
		_arrive(s, Vector2(l.dir[0], l.dir[1]), 0)
		pos.z = l.top - 62.0 if up and l.up < 0 else l.low + 40.0 if up else l.top - 70.0 if l.down < 0 else l.top - 50.0
		prev_pos = pos
		_grip(l, "climb")
		return
	if journey.has("stand"):                  # the room was loaded again by a scene: he stands where he stood
		var s: Array = journey.stand
		_arrive(Vector2(s[0], s[1]), Vector2(sin(s[3]), cos(s[3])), 0)
		pos.z = s[2]
		prev_pos = pos
		return
	if journey.has("lift"):                   # the board carries him up into the room above
		var d := _lift_board()
		if not d.is_empty():
			_arrive(Vector2(d.pos.x, d.pos.y), Vector2(0, 1), 0)
			pos.z = d.pos.z + d.tall
			prev_pos = pos
			return
	var from := int(str(journey.get("from", "out0")).trim_prefix("out").trim_prefix("dun"))
	if from == 183 and slot.has(5):
		_come_by_raft()
		return
	if from > 0 and not data.exits.any(func(e): return int(e.to) == from):
		for e in data.exits:
			if _kin(int(e.to)) == _kin(from): journey.from = "dun%d" % int(e.to)
	if int(data.base) == 185 and slot.has(5): _vanish(slot[5], true)      # DoCustomRoomActions: only one of the two rafts is there
	super()

func _pack() -> Dictionary:
	var j := super()
	for k in ["rail", "lift", "stand"]: j.erase(k)
	if stand_again: j.stand = [pos.x, pos.y, pos.z, facing]
	if leaving == scene_file_path and to_dun < 0 and to_out <= 0:      # he was beaten: again the way he came in, also by the vine, the ladder or the lift
		for k in ["rail", "lift"]:
			if journey.has(k): j[k] = journey[k]
	if to_rail != "": j.rail = to_rail
	if lift_up: j.lift = true
	return j

func _go(to: int, way := Vector2.ZERO) -> void:
	to_dun = to
	_leave(Areas.scene(to), way)
	walk_left = 0 if way == Vector2.ZERO else walk_left

func _exits() -> void:
	if held or not rail.is_empty() or leaving != "": return
	if number == 224 and not _flag("4.1") and pos.x > data.exits[0].at[0] - 10.0 and talk_mode == "" and walk_left == 0 and armed:      # TA_17: the lithograph is still in its chest, they call him back (CSA_001F)
		pos.x -= 6.0
		facing = -PI / 2
		_scene(31, {})
		return
	for e in data.exits:                    # to the south and east the way out begins one cell before the wall, the gate hangs behind that: shut is shut
		if Rect2(e.zone[0], e.zone[1], e.zone[2], e.zone[3]).has_point(Vector2(pos.x, pos.y)) and things.any(func(d): return d.door and d.on and not d.gone and absf(d.pos.x - e.at[0]) < 40.0 and absf(d.pos.y - e.at[1]) < 40.0 and absf(d.pos.z - e.z) < 24.0): return
	super()

# ---- ladders and the vine: climb.gd, over the edge of the picture into the next room -----------------------------------
func _made(l: Dictionary) -> Array: return [-8.0, 0.0, 6.8, -1.0] if number in [185, 186] else IRON      # 185 186: before the moss of the wall, the plane is that of the rungs
func _climbing(d: Vector2, jump: bool) -> bool:
	if leaving != "" and not rail.is_empty(): return _climb_away()
	var r := super(d, jump)
	if r and climb_way == "climb" and not rail.is_empty() and leaving == "":
		if int(rail.get("up", -1)) >= 0 and pos.z > rail.top - 40.0 and d.dot(Vector2(rail.dir[0], rail.dir[1])) > 0.3:
			to_rail = "up"
			_go(int(rail.up))
		elif int(rail.get("down", -1)) >= 0 and pos.z < rail.low + (120.0 if rail.top < 100.0 else 24.0) and d.dot(Vector2(rail.dir[0], rail.dir[1])) < -0.3:
			to_rail = "down"
			_go(int(rail.down))
	return r

# ---- lifts: the small board of 188 goes up through the hole of 199 ($0F elevator, room climb table) -----------------------
func _lift_board() -> Dictionary:
	for d in things:
		if d.type == 113 and number in [188, 199]: return d
	return {}

func _update_lift() -> void:
	if number != 188 or leaving != "": return
	var d := _lift_board()
	if not d.is_empty() and _rides(d) and pos.z > 100.0:
		lift_up = true
		_go(199)

# ---- the raft to and from Ryuma (185 / 186; the way out there: thieves_out.gd) ------------------------------------------
var raft_out := false
func _come_by_raft() -> void:
	var r: Dictionary = slot[5]
	if slot.has(7): _vanish(slot[7], true)
	_arrive(Vector2(r.pos.x, r.pos.y), Vector2(0, -1), 0)
	pos.z = r.pos.z + r.tall
	prev_pos = pos
	held = true

func _update_raft() -> void:
	if int(data.base) != 185 or leaving != "": return
	for i in [5, 7]:
		if slot.has(i) and not slot[i].gone and raft_out and slot[i].pos.y > 27.0 * 16.0:
			to_out = 183
			to_dun = -1
			_leave(Areas.out_scene(183), Vector2.ZERO)
			walk_left = 0

# ---- programs: what acts.gd does not know --------------------------------------------------------------------------------
func _run(d: Dictionary) -> void:
	var prog: Array = d.script if d.has("script") else d.get("prog", [])
	if d.pc < prog.size() and prog[d.pc][0] == "GoTo" and prog[int(prog[d.pc][1])][0] in ["FollowNoJump", "FollowJump"]:      # else acts.gd jumps there and passes over the command it does not know: the balls aimed at him only once (user 2026-12-25)
		d.pc = int(prog[d.pc][1])
	if d.pc < prog.size():
		var c: Array = prog[d.pc]
		if c[0] in ["FollowNoJump", "FollowJump"] and d.kind == "thing":      # EB_FollowPlayer: turns to him along the longer side and goes so many passes
			if d.left < 0.0:
				d.left = maxf(float(c[1]) - 1.0, 1.0)      # the count is taken down before the step
				_choose_way(d)
			var part := minf(TEMPO, d.left)
			var v: Vector3 = Vector3(DIRS[d.dir].x, DIRS[d.dir].y, 0) * d.speed * part
			if _shift(d, v): _roll(d, v)
			d.left -= part
			if d.left <= 0.001:
				d.left = -1.0
				d.pc += 1
			return
		if c[0] == "MoveUntilCollision" and number == 204 and d.type in [19, 73]:      # Nigel is a wall for them like any other: they turn off, they do not wait for him
			if _free_for(d, d.pos + Vector3(DIRS[d.dir].x, DIRS[d.dir].y, 0) * d.speed * TEMPO) == "nigel":
				if d.foe: _hurt(d)
				d.jam = 0
				d.pc += 1
				return
		if c[0] == "MoveNoClip" and d.type == 53 and _rides(d):      # the raft takes him along
			var before: Vector3 = d.pos
			super(d)
			pos += d.pos - before
			return
	super(d)

# EB_FollowPlayerNoJump $018340 / EB_MoveToTargetPosition $018360, read in the original and compared with it frame by frame (room 204, 2026-12-25).  He goes on along the axis he looks along while that brings him nearer,
# else he turns to the other axis; within 15 units on both axes he wants AWAY.  Something low before him (a board that has come up, a step) makes him wait, only something high makes him turn.
func _choose_way(d: Dictionary) -> void:
	var dx := int(roundf(d.pos.x)) - int(roundf(pos.x))
	var dy := int(roundf(d.pos.y)) - int(roundf(pos.y))
	var x := -1 if dx == 0 else 3 if dx > 0 else 1      # the way nearer to him on each axis, -1 = he is there
	var y := -1 if dy == 0 else 0 if dy > 0 else 2
	if absi(dx) & 255 <= 15 and absi(dy) & 255 <= 15:
		if x >= 0: x = (x + 2) % 4
		if y >= 0: y = (y + 2) % 4
	var now := int(d.dir)
	var ahead := x if now % 2 == 1 else y
	var other := y if now % 2 == 1 else x
	var ways := []
	var waits := true                        # a low thing before the FIRST way: he stays as he is
	if ahead == now:
		if other < 0: other = 2 if now % 2 == 1 else 3
		ways = [now, other, (other + 2) % 4, (now + 2) % 4]
	elif ahead < 0:
		if other < 0: return
		ways = [other, now, (other + 2) % 4, (now + 2) % 4]
	else:
		waits = false
		if other < 0: other = (0 if now % 2 == 1 else 1) + 2 * (randi() % 2)
		ways = [other, now, (now + 2) % 4, (other + 2) % 4]
	for k in ways.size():
		d.dir = ways[k]
		var to := Vector3(DIRS[d.dir].x, DIRS[d.dir].y, 0) * maxf(d.speed * TEMPO, 0.5)
		var hit := _free_for(d, d.pos + to)
		if hit == "": return
		if k == 0 and waits:
			if hit == "thing" and blocker.pos.z + blocker.tall - d.pos.z <= 16.0: return
			var c = _cell_top(d.pos.x + DIRS[d.dir].x * (d.half + 2.0), d.pos.y + DIRS[d.dir].y * (d.half + 2.0))
			if hit == "wall" and c != null and c > d.pos.z and c - d.pos.z <= 16.0: return

func _stone_door(n: Node, base: String) -> void:      # the two key doors are slabs of stone in the original, violet in 197 and blue grey in 217, no wood
	var paint := preload("res://terrain_paint.gd")
	var m := StandardMaterial3D.new()
	m.albedo_texture = paint.picture(base, "pale")
	m.normal_enabled = true
	m.normal_texture = paint.picture(base, "ledge_n")
	m.normal_scale = 0.35
	m.albedo_color = Color(.50, .55, 1.05) if number == 197 else Color(.62, .82, .86)
	m.uv1_triplanar = true
	m.uv1_scale = Vector3.ONE * .35
	m.roughness = .9
	for g in _meshes(n):
		for i in g.mesh.get_surface_count():
			var a = g.mesh.surface_get_material(i)
			if a != null and a.resource_name.begins_with("shrine_log"): g.set_surface_override_material(i, m)
func _add_thing(base: String, e: Dictionary) -> void:
	super(base, e)
	if int(e.type) == 108 and not things.is_empty() and things[-1].get("node") != null: _stone_door(things[-1].node, base)
	if e.get("bare", false) and slot[int(e.i)].has("node"): slot[int(e.i)].node.get_child(0).visible = false
	if int(e.type) == 113 and slot[int(e.i)].has("node"): slot[int(e.i)].node.get_child(0).position.y = float(e.tall)      # its zero is where he stands
	if int(e.type) == 20 and number == 206: slot[int(e.i)].half = 12.0      # the way between the rolling balls is just as wide as he is (y 144 to 160); on the free stick of the remake it gets a little air
	if int(e.type) == 73 and number == 216: slot[int(e.i)].half = 6.0        # the same: out over the pit it lies edge to edge with the stairs
	if int(e.type) == 73 and not e.fly and slot.has(int(e.i)): slot[int(e.i)].grav = true      # 204: the spiked ball rolls after him too

func _add_fighter(base: String, e: Dictionary) -> void:
	var before := foes.size()
	super(base, e)
	if foes.size() == before: return
	var d: Dictionary = foes[-1]
	if LOOKS.has(int(e.type)) and d.has("look"): d.look = LOOKS[int(e.type)]
	d.height = d.look.high if d.has("look") else d.height
	if int(e.type) == 163:
		d.stats = [1, 0, 1]
		d.health = 256
		d.act = "Stand"
		for m in d.node.find_children("*", "MeshInstance3D", true, false):      # the rosy one among the green
			for i in m.mesh.get_surface_count():
				var s = m.mesh.surface_get_material(i)
				if s is BaseMaterial3D:
					s = s.duplicate()
					s.albedo_color = Color(1.0, 0.62, 0.66)
					m.set_surface_override_material(i, s)

func _move_foe(d: Dictionary, to: Vector2) -> void:
	if int(d.type) == 163 and d.act in ["Stand", "Walk", "Attack", "Hit"]:      # a statue
		d.act = "Stand"
		d.push = Vector2.ZERO
		return
	super(d, to)

func _show_foe(d: Dictionary, now: float) -> void:
	super(d, 0.0 if int(d.type) == 163 and d.act == "Stand" else now)

func _power(d: Dictionary) -> int:
	return int(d.stats[1]) * 256 if d.kind == "foe" else super(d)

# ---- the dead men of 210 and 221: he bends over them (message $0138) -------------------------------------------------------
func _body_ahead() -> bool:
	var front := Vector2(pos.x + sin(facing) * 18.0, pos.y + cos(facing) * 18.0)
	return things.any(func(d): return d.type == 78 and absf(d.pos.x - front.x) < 14.0 and absf(d.pos.y - front.y) < 14.0 and absf(d.pos.z - pos.z) < 24.0)

func _person_ahead() -> bool: return super() or _body_ahead()

func _try_talk() -> void:
	super()
	if talk_mode == "" and _body_ahead(): _tell({}, {"lines": ["0138"]})

# A switch is down from the moment a ball TOUCHES it until it has left it (TA_01 $010FBA: the thing that carries the ball); where the ball still lies on a board as well, the board carries it.
# Measured in the running original, room 204: pressed / let go 14.5 beside its middle.  Before, only in the very middle: the boards came up too late and fell too early, the balls ran on (user 2026-12-25).
const TOUCH := 14.5
func _lies_on(o: Dictionary, d: Dictionary) -> bool:
	var under := func(q: Dictionary) -> bool: return absf(o.pos.x - q.pos.x) < TOUCH and absf(o.pos.y - q.pos.y) < TOUCH and absf(o.pos.z - q.pos.z - q.tall) < 1.5
	return under.call(d) and not things.any(func(q): return q.type == 21 and q.on and under.call(q))

# ---- conditions (ProcessTriggerAction, triggeractions.asm; there the map begins at 12) -------------------------------------
func _condition(n: int, d: Dictionary) -> bool:
	var c := Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))
	match n:
		1, 30: if d.type in [84, 85] and things.any(func(o): return o.type in [19, 73] and o.on and _lies_on(o, d)): return n == 1      # 204: a ball rolls onto it
		19: return c.y <= 20
		20: return c.x in [40, 41] and grounded and slot.has(7) and _rides(slot[7] if not slot[7].gone else slot[5]) and absf(pos.y - 352.0) < 8.0
		21: return grounded and vel.length() < 0.1
		22: return c == Vector2i(12, 13) and grounded and pos.x < 200.0      # 219: before the goddess, close to her
		23: return false                       # 224: see _exits_of_224
		24: return c.x < 16
		43: return walk_left == 0 and dark < 0.5
		44: return slot.has(0) and chests.any(func(q): return q.at == slot[0] and q.box.state == "empty") and talk_mode == "" and taking.is_empty()
	return super(n, d)

func _tell(d: Dictionary, e: Dictionary, then := Callable()) -> void:
	talk_npc = d if d.has("node") and d.kind == "person" and not d.get("ghost", false) else {}
	if not talk_npc.is_empty():
		d.talking = true
		_walks(d, false)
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
	print("story: scene %d in %d" % [n, number])
	match n:
		23, 25, 26, 27: pass                   # TileSwap: the raft lies there / is gone
		24: _tell({}, LINES[24], _answer)
		30: _water_gone()
		102: _break_floor()
		104: _tell({}, LINES[104], _show_lithograph)
		31: _tell(slot.get(5, d), LINES[31])
		113: _scene_song("22")
		116:
			texts["058B"] = {"t": str(texts.get("058B", {}).get("t", "")).replace("{Item}", "Lithograph")}
			_tell(slot.get(5, d), LINES[116])
		118: _tell(d, LINES[118], func(): _bag("lithograph", -1))
		_:
			if LINES.has(n): _tell(slot.get(5, d) if n == 103 else d, LINES[n])
			else: super(n, d)

func _answer() -> void:                       # back to Ryuma?
	if talk_yes:
		raft_out = true
		_put_flag(1, 0, true)
	else: held = false

# ---- 219: her slab shuts the brook, the whole hideout runs dry (CSA_001E: flag 0.3, the room is loaded again) ---------------
func _water_gone() -> void:
	_set_flag("0.3")
	_play("secret")
	_quake()
	stand_again = true
	_go(220)

var stand_again := false
func _process(dt: float) -> void:
	super(dt)
	if lid_t >= 0: _draw_lids()
	_show_mood(dt)

# ---- 203: the floor in the middle breaks away -------------------------------------------------------------------------------
# ---- colours of this place: read on the original's pictures; the models are shared with other places -------------------------
const TINT := {190: [Color(0.62, 0.77, 0.83), Color(0.90, 0.99, 1.0)], 191: [Color(0.62, 0.77, 0.83), Color(0.90, 0.99, 1.0)], 197: [Color.WHITE, Color(0.90, 0.99, 1.0)]}      # floor, wall in the light: slate blue in the cells and before the key door
func _tints() -> void:
	for m in world.find_children("*", "MeshInstance3D", true, false):
		if m.mesh == null: continue
		var room := number
		var up: Node = m
		while up != null and up != world:      # a floor of a room beside this one
			if up.has_meta("room"): room = up.get_meta("room")
			up = up.get_parent()
		for i in m.mesh.get_surface_count():
			var o = m.get_surface_override_material(i)
			if o is ShaderMaterial and m.mesh.surface_get_material(i) != null and m.mesh.surface_get_material(i).resource_name == "flow_nole":      # clearer than the river under King Nole's cave
				o.set_shader_parameter("deep_c", Color(0.010, 0.190, 0.225))
				o.set_shader_parameter("mid_c", Color(0.020, 0.330, 0.375))
				o.set_shader_parameter("swell_c", Color(0.050, 0.430, 0.480))
			if TINT.has(room):
				var a = m.get_active_material(i)
				if a is BaseMaterial3D and a.resource_name in ["th_floor", "th_block"]:
					a = a.duplicate()
					a.albedo_color *= TINT[room][0 if a.resource_name == "th_floor" else 1]
					m.set_surface_override_material(i, a)

func _statue(n: Node3D) -> void:             # the golems stand here as dark glossy stone: deep green, blue black in the shade, hard white lights
	for m in n.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var a = m.mesh.surface_get_material(i)
			if a is BaseMaterial3D:
				a = a.duplicate()
				a.albedo_color = Color(0.70, 0.76, 0.68)
				a.roughness = 0.30
				a.metallic_specular = 0.8
				m.set_surface_override_material(i, a)

func _ready() -> void:
	super()
	var c = cells.get(Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0)))
	if c != null and not held and rail.is_empty() and not journey.has("stand") and not journey.has("lift") and pos.z > c[0] + 20.0:      # 195, 212: he came in on top of the ball or the gate that hangs in the doorway
		pos.z = c[0]
		prev_pos = pos
		cam_z = pos.z
	_tints()
	if number == 226: _open_sea()

func _open_sea() -> void:                    # 226: the water goes on to the horizon
	for m in world.find_children("*", "MeshInstance3D", true, false):
		if m.mesh == null: continue
		for i in m.mesh.get_surface_count():
			var o = m.get_surface_override_material(i)
			if o is ShaderMaterial and m.mesh.surface_get_material(i).resource_name.begins_with("flow_"):
				var st := SurfaceTool.new()
				st.begin(Mesh.PRIMITIVE_TRIANGLES)
				for q in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, -1), Vector2(1, 1), Vector2(-1, 1)]:
					st.set_normal(Vector3.UP)
					st.set_uv(Vector2(0.5, 0.5))
					st.add_vertex(Vector3(q.x * 9000.0, 0, q.y * 9000.0))
				var n := MeshInstance3D.new()
				n.mesh = st.commit()
				n.material_override = o
				n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				world.add_child(n)
				n.position = _at(0, 0, -9.0 * 16.0 - 19.5)
				return

func _add_person(base: String, e: Dictionary) -> void:
	super(base, e)
	if int(e.type) == 119 and slot.has(int(e.i)): _statue(slot[int(e.i)].node)

const HOLE := [8, 8, 14, 15]
func _open_floor() -> void:
	for x in range(HOLE[0], HOLE[2]):
		for y in range(HOLE[1], HOLE[3]):
			floor_kind[Vector2i(x, y)] = 7
			cells[Vector2i(x, y)] = [-72.0, false]

func _break_floor() -> void:
	lid_t = 0
	_play("rumble")

func _draw_lids() -> void:
	for k in lids.size():
		var t := maxf(0.0, lid_t - 40.0 - 5.0 * k)
		var n: Node3D = lids[k]
		n.position = _at(0, 0, -0.10 * t * t) + (Vector3(0.5 * sin(lid_t * 1.7 + k), 0, 0.5 * cos(lid_t * 1.9 + k)) if t == 0.0 else Vector3.ZERO)
		n.visible = t < 60.0

func _update_npcs() -> void:
	super()
	if lid_t >= 0:
		lid_t += 1
		if lid_t < 100: _quake()
		if lid_t == 58:
			_open_floor()
			_play("fall")
	_update_lift()
	_update_raft()
	if door_slab and door_slab.visible and _flag("11.1"):      # the guard is beaten: it goes up into the rock
		door_slab.position.y += 0.7
		_quake()
		if door_slab.position.y > _at(0, 0, DOOR.z + 50.0).y:
			door_slab.visible = false
			for y in [10, 11, 12]: cells[Vector2i(5, y)] = [64.0, false]

# The complete relief is above the last 26% of the picture, where the dialogue goes.
func _fit_lithograph(screen: ColorRect, picture: TextureRect) -> void:
	var h := minf(screen.size.y, maxf(1.0, screen.size.y - 205.0) / 0.74)
	h = minf(h, screen.size.x / picture.texture.get_size().aspect())
	picture.size = Vector2(h * picture.texture.get_size().aspect(), h)
	picture.position.x = (screen.size.x - picture.size.x) * 0.5

func _show_lithograph() -> void:
	var screen := ColorRect.new()
	screen.name = "Lithograph"
	screen.color = Color("0d0c19")
	screen.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var layer := talk_box.get_parent()
	layer.add_child(screen)
	layer.move_child(screen, talk_box.get_index())
	screen.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var path := preload("res://where.gd").assets().path_join("thieves_things/Lithograph_Scene.png")
	var image := Image.load_from_file(path) if FileAccess.file_exists(path) else null
	var had_hud := hud != null and hud.visible
	if image != null and not image.is_empty():
		if had_hud: hud.hide()
		var picture := TextureRect.new()
		picture.texture = ImageTexture.create_from_image(image)
		picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
		screen.add_child(picture)
		screen.resized.connect(_fit_lithograph.bind(screen, picture))
		_fit_lithograph(screen, picture)
	else:
		screen.hide()
	_tell({}, LINES[1040], func():
		screen.hide()
		screen.queue_free()
		if had_hud: hud.show()
		_set_flag("4.1")
		stand_again = true
		_go(225))

func _under(d: Dictionary, p: Vector3) -> float:      # a pit is a cell of height 0 in the map: the spiked balls of 202 turn there
	var g := super(d, p)
	return maxf(g, 0.0) if int(d.type) == 73 and p.z >= 0.0 else g
