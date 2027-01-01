extends "res://dungeon.gd"
# MIR TOWER, rooms 750..784 (area "mir": remake/lib/areas/__init__.py; facts, addresses and state: remake/lib/areas/mir.md).
# The programs of the original run in acts.gd; here is what only this tower has: warp plates, lifts between two rooms, ladders, Mir's voice at the signs and his false walls, the garlic, the chests that are
# monsters, Miro who looks like Nigel, the priest's goods and the two fights at the top.

var LOOK := {   # as OTHER in route.gd: units per pass, distance he strikes from, height, sees him from
	0: {"pace": 0.75, "from": 34.0, "high": 32.0, "notice": 999.0},       # Miro
	124: {"pace": 1.1, "from": 0.0, "high": 40.0, "notice": 999.0}}         # Mir
var BOSS := {0: "miro", 124: "mir"}      # type -> whose fight (labyrinth.gd has more)
func _made(_l: Dictionary) -> Array: return [5.0, 2.0, 7.2, -1.0]      # lib/mirkit.py ladder
const LIFT_UP := {755: [751, 178.0], 759: [764, 160.0]}      # RoomClimbDestination $00A35A: standing on the lift, higher than the walls (g_RoomMaxHeight): the room above
const HIS := "game/near/castle_folk/Mir.glb"
const HIM := "game/near/nigel_study/charm01/Nigel.glb"

func _init() -> void:
	key_door = "mir_things/Key_Door.glb"
	forms.merge({134: "mir_things/Barrier"})
	fighters.merge({35: "monsters/Mummy_White.glb", 38: "monsters/Unicorn_Blue.glb", 41: "monsters/Skeleton_White.glb", 44: "monsters/Mimic_Black.glb", 55: "monsters/Mushroom_Red.glb", 57: "monsters/Giant_Violet.glb", 149: "monsters/Spectre_Gray.glb"})
	PEOPLE.merge({0: [HIM, 32], 123: ["game/near/castle_folk/Skeleton_Priest.glb", 32], 124: [HIS, 40]})

func _music_piece() -> String:
	return "2"                            # RoomMusicLUT $002A32 [4] = $02 SND_MusicDungeon

# ---- the room -------------------------------------------------------------------------------------------------------------------------------------------------------
func _room_vars() -> Array: return super() + ["pads", "on_pad", "raw", "goods"]
var pads: Array = []                      # [middle, room it leads to]
var on_pad := true                        # he has not stepped off since he came
var raw := {}

func _read_room() -> void:
	super()
	raw = JSON.parse_string(FileAccess.get_file_as_string(_path(number)))
	var real := {}
	for c in raw.cells: real[Vector2i(int(c[0]), int(c[1]))] = true
	for k in data.exits.size():
		var e: Dictionary = data.exits[k]
		var o: Dictionary = raw.exits[k]
		if o.get("pad", false):            # a warp plate in the floor, no way through a wall
			var c := Vector2i(int(o.cells[0][0]), int(o.cells[0][1]))
			for i in range(1, 4):
				if not real.has(c + Vector2i(0, i)): cells.erase(c + Vector2i(0, i))
			pads.append([Vector2(c.x * 16.0 + 8.0, c.y * 16.0 + 8.0), int(e.to), float(e.z)])
			e.zone = [-9999.0, -9999.0, 1.0, 1.0]
			e.dir = [0.0, 1.0]
			e.passes = 0
			e.stairs = 1
			e.pad = true
			e.at = [c.x * 16.0 + 8.0, c.y * 16.0 + 8.0]      # on the plate itself, not where a door in the wall behind it would be (170 -> 173)
		if o.get("oneway", false):         # shut from this side: he only comes in here (754 from 751)
			e.zone = [-9999.0, -9999.0, 1.0, 1.0]
			e.oneway = true
			if o.has("sill"): e.sill = float(o.sill)      # so high in the wall lies its threshold: he drops in (775)
			var off: Vector2i = {"N": Vector2i(0, -1), "E": Vector2i(1, 0), "S": Vector2i(0, 1), "W": Vector2i(-1, 0)}[o.side]      # no floor behind it: he walked into the wall under the opening (231, user 2027-01-01)
			for c in o.cells:
				for i in range(1, 4):
					var q := Vector2i(int(c[0]), int(c[1])) + off * i
					if not real.has(q): cells.erase(q)
		elif int(o.stairs) == 0:           # 763: the door opens on to a ledge one cell deep, he must not walk over its edge as he comes in
			var into := Vector2i(e.dir[0], e.dir[1])
			for c in o.cells:
				var n := Vector2i(int(c[0]), int(c[1])) + into
				if not cells.has(n) or cells[n][1] or cells[n][0] < float(e.z) - 8.0: e.passes = 21 if o.side in ["N", "W"] else mini(e.passes, 12)
	for l in data.get("ladders", []):
		var b := Vector2i(floori((l.x + l.dir[0] * 24.0) / 16.0), floori((l.y + l.dir[1] * 24.0) / 16.0))
		if not cells.has(b) or cells[b][1] or cells[b][0] > l.top: l.edge = 8.6      # 757: a wall stands one cell behind the edge, his box is 14 wide
		ladders.append(l)

func _build_environment() -> void:
	super()
	var low := 1e9
	for c in data.cells: low = minf(low, float(c[2]) * 16.0)
	for n in get_children():
		if n is WorldEnvironment:
			var e: Environment = n.environment
			e.background_color = Color(0.004, 0.006, 0.014)
			e.ambient_light_color = Color(0.66, 0.76, 0.96)
			e.ambient_light_energy = 0.44
			e.fog_enabled = true                # the pits go down into the dark
			e.fog_light_color = e.background_color
			e.fog_density = 0.0
			e.fog_height = _at(0, 0, low - 22.0).y / CELL
			e.fog_height_density = 0.42
		elif n is DirectionalLight3D:
			n.light_color = Color(0.82, 0.90, 1.0)
			n.light_energy = 0.75

func _build_training() -> Array:
	var items := super()
	for d in data.decor:                   # torches belong to their wall: they go when it goes
		if d[0] != "torch": continue
		var n := _model(assets_base, {"file": "mir_things/Torch.glb"})
		if n == null: break
		var along: float = d[3]
		n.position = _at(along, d[2] * 16.0, d[4]) if d[1] == "N" else _at(d[2] * 16.0, along, d[4])
		n.rotation.y = 0.0 if d[1] == "N" else PI / 2
		world.add_child(n)
		var part := {}
		for r in data.runs:                  # the names count the runs of a side (recipes/areas/mir.py)
			part[r[0]] = int(part.get(r[0], 0)) + 1
			var name_: String = r[0] + (str(part[r[0]]) if part[r[0]] > 1 else "")
			if r[0] == d[1] and int(r[1]) == int(d[2]) and along >= r[2] * 16.0 and along <= r[3] * 16.0 and walls.has(name_):
				for m in _meshes(n): walls[name_].parts.append(m)
	return items

# A block 32 high is too high for a jump of 28 (JumpAcceleration $00400C); the 4 units of help for steps would let him up
func _too_high(x: float, y: float, z: float) -> bool:
	for d in things:
		if d.type == 83 and d.on and absf(x - d.pos.x) < d.half + HALF and absf(y - d.pos.y) < d.half + HALF and z < d.pos.z + d.tall - 1.0 and z > d.pos.z - 20.0: return true
	return false

func _ground_at(x: float, y: float, z: float, airborne: bool):
	return null if _too_high(x, y, z) and not _too_high(pos.x, pos.y, pos.z) else super(x, y, z, airborne)

func _exits() -> void:
	var at := Vector2(pos.x, pos.y)
	var c := Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))
	if leaving == "" and walk_left == 0 and not held:
		var here := false
		for p in pads:
			if absf(at.x - p[0].x) < 9.0 and absf(at.y - p[0].y) < 9.0 and absf(pos.z - p[2]) < 3.0:
				here = true
				if not on_pad and grounded and jump_i < 0:
					on_pad = true
					_warp(p[1])
					return
		if not here and grounded and not pads.any(func(p): return absf(at.x - p[0].x) < 9.0 and absf(at.y - p[0].y) < 9.0): on_pad = false      # 122: he arrives on a board over the plate that melts away under him
		var lift_: Dictionary = {}
		for d in things:
			if d.on and d.type == 76 and _rides(d): lift_ = d
		if not lift_.is_empty():
			if floor_kind.get(c, 0) == 7 and pos.z < 1.5 and int(data.fall) >= 0:      # HandleFloorPit $00634A: down to the ground of the pit on the lift: the room below
				to_fall = true
				to_dun = int(data.fall)
				_leave(Areas.scene(to_dun), Vector2.ZERO)
				return
			if LIFT_UP.has(number) and pos.z > LIFT_UP[number][1]:
				to_dun = LIFT_UP[number][0]
				rises = true
				_leave(Areas.scene(to_dun), Vector2.ZERO)
				return
	super()

var rises := false
var flash: ColorRect
var flash_t := -1.0
func _warp(to: int) -> void:
	_play("warp")
	print("mir: warp plate to %d" % to)
	flash_t = 0.0
	to_dun = to
	leaving = Areas.scene(to)
	left = 0
	walk_dir = Vector2.ZERO
	walk_left = FADE + 10

func _light(col: Color) -> void:
	if flash == null:
		var cl := CanvasLayer.new()
		cl.layer = 4
		add_child(cl)
		flash = ColorRect.new()
		flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
		flash.set_anchors_preset(Control.PRESET_FULL_RECT)
		cl.add_child(flash)
	flash.color = col

func _pack() -> Dictionary:
	var j := super()
	if rises: j.rise = [pos.x, pos.y]
	j.erase("cell")
	var n := which                          # the place in the next room that belongs to this way out: two rooms may have two ways between them (751 and 754)
	for o in raw.exits:
		if int(o.to) != to_dun or o.get("oneway", false): continue
		if o.get("pad", false) or n == 0:
			if o.has("there"): j.cell = o.there      # the rooms of King Nole's cave have none: the door itself is the place (dungeon.gd)
			break
		n -= 1
	if thrown: j.thrown = true
	if sent_out: j.at = [168.0, 264.0, 0.0]
	if journey.has("see_end"): j.see_end = true
	return j

func _arrive_here() -> void:
	on_pad = true
	if number == 784 and journey.has("see_end"):      # Mir has fetched him out of the lake shrine (348, CSA_00F6)
		_arrive(Vector2(184, 200), Vector2(0, -1), 0)
		return
	if journey.has("rise"):                 # up out of the floor on the lift
		var f: Array = journey.rise
		journey.erase("rise")
		_arrive(Vector2(f[0], f[1]), Vector2(0, 1), 0)
		for d in things:
			if d.type == 76 and absf(d.pos.x - f[0]) < 24.0 and absf(d.pos.y - f[1]) < 24.0:
				d.pos.z = maxf(d.home.z, 0.0)
				d.prev = d.pos
				pos.z = d.pos.z + d.tall
		prev_pos = pos
		return
	if journey.has("cell") and journey.has("from"):
		var to := int(str(journey.from).trim_prefix("dun").trim_prefix("out"))
		var k := 0
		for o in raw.exits:
			if int(o.to) != to: continue
			if o.cells.any(func(q): return absf(q[0] - journey.cell[0]) < 1.5 and absf(q[1] - journey.cell[1]) < 1.5): journey.which = k
			k += 1
	super()

# ---- figures ------------------------------------------------------------------------------------------------------------------------------------------------------
func _spawn_foes(base: String) -> void:
	super(base)
	for n in ["warp", "mir_warp", "skeleton_talk"]:
		var w := base.path_join("sounds/%s.wav" % n)
		if FileAccess.file_exists(w):
			var pl := AudioStreamPlayer.new()
			pl.stream = _wav(w)
			pl.volume_db = 2.0
			add_child(pl)
			sfx[n] = pl
	if TABLES.has(number): _setup_goods(base)
	if number == 779 and not _flag("23.3"):      # Miro has not shut it yet
		for d in things:
			if d.i >= 100:
				d.on = false
				d.show = 0.0
				d.was_hidden = true

func _add_person(base: String, e: Dictionary) -> void:
	var t := int(e.type)
	if t == 124 and number != 784: return        # only his voice: he stands outside of the room
	if t == 124 and e.i == 3 or t == 0 and number == 782: return _add_boss(base, e)
	if t == 0: e.grav = true
	super(base, e)
	if t == 0 and slot.has(int(e.i)):            # one like Nigel
		var d: Dictionary = slot[int(e.i)]
		d.stride = 10.0
		if number in [758, 762, 779, 783]: d.half = 8.0
	if t == 124 and slot.has(int(e.i)): _float(slot[int(e.i)])

func _add_thing(base: String, e: Dictionary) -> void:
	if int(e.type) >= 192: return                 # the priest's goods: _setup_goods
	super(base, e)

func _add_fighter(base: String, e: Dictionary) -> void:
	var before := foes.size()
	super(base, e)
	if foes.size() == before: return
	var d: Dictionary = foes[-1]
	if LOOK.has(d.type) and d.kind == "foe":
		d.look = LOOK[d.type]
		d.height = d.look.high
	if d.type in [44, 45, 46]: _disguise(base, d, e)
	if d.type == 55 and not e.prog.is_empty() and e.prog[0][0] == "WaitFlagSet":      # 766: they sleep until he steps on the switch
		d.calm = true
		d.by_flag = "%d.%d" % [e.prog[0][1], e.prog[0][2]]

func _out(f: Dictionary) -> bool:
	return super(f)

func _move_foe(d: Dictionary, to: Vector2) -> void:
	if d.has("by_flag"):
		var on: bool = temp.has(d.by_flag)
		if d.calm == on:
			d.calm = not on
			if on and d.has("buds") and d.act == "Asleep": _act(d, "Wakes")
			if not on and d.act in ["Stand", "Walk", "Attack"]: _act(d, "Dozes")
	if d.get("boss", "") != "" and d.drop == 0.0:
		_boss(d, to)
		return
	if d.has("box"):                          # still a chest
		if _wakes(d, to): _open_up(d)
		return
	if d.type in [44, 45, 46] and d.act in ["Stand", "Walk"] and d.chase and to.length() > 128.0:      # far away it is a chest again ($1A9B9E)
		var hp: int = d.health
		var ahead := Vector2(sin(d.face), cos(d.face))
		for k in 4: if DIRS[k].dot(ahead) > 0.7: d.dir_nr = k
		_disguise(assets_base, d, {"dir": d.dir_nr})
		d.health = hp
		d.chase = false
		d.struck = -1
		_act(d, "Stand")
		return
	super(d, to)
	if d.type == 149 and d.has("node") and not _out(d): d.pos.z = d.floor + 7.0 + 3.0 * sin(d.f * 0.09 + d.i)      # it hovers

func _show_foe(d: Dictionary, now: float) -> void:
	if d.get("boss", "") != "": return _show_boss(d)
	super(d, now)

func _down(d: Dictionary) -> bool:
	if d.get("boss", "") != "": return d.act in ["Gone", "Beaten", "Script"]
	return super(d)

# chests that are none (EnemyAI_Mimic1_A $1A9B08: wakes when Nigel is in the box before it: 80 ahead, 16 behind, 32 to the sides)
func _disguise(base: String, d: Dictionary, e: Dictionary) -> void:
	var c := Chest.new()
	world.add_child(c)
	c.setup(_model(base, {"file": "massan_household/Chest.glb"}), _model(base, {"file": "massan_household/Chest_Lid.glb"}), Node3D.new(), "", false, false)
	c.position = _at(d.pos.x, d.pos.y, d.pos.z)
	c.rotation.y = PI / 2 if int(e.dir) % 2 else 0.0
	d.box = c
	d.node.visible = false
	d.health = d.stats[0] * 256

func _wakes(d: Dictionary, to: Vector2) -> bool:
	if leaving != "" or walk_left > 0 or talk_mode != "" or absf(pos.z - d.floor) > 24.0: return false
	var way: Vector2 = DIRS[d.dir_nr]
	var ahead := to.dot(way)
	return d.struck >= 0 and d.since < 9 or ahead >= -16.0 and ahead <= 80.0 and absf(to.cross(way)) <= 32.0

func _open_up(d: Dictionary) -> void:
	d.box.queue_free()
	d.erase("box")
	d.node.visible = true
	d.chase = true
	_play("bump")
	_act(d, "Stand")
	d.wait = 12

# ---- conditions (TA_3C .. TA_47, triggeractions.asm; game cells = ours + 12) ----------------------------------------------------------------------------------------
func _condition(n: int, d: Dictionary) -> bool:
	var c := Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))
	match n:
		60: return temp.has("1.0") or _flag("22.7")
		61: return c.y == 5 and fposmod(pos.y, 16.0) > 8.0
		62: return c.y == 13 and grounded
		63: return absf(pos.z - 32.0) < 0.6 and grounded
		64: return c.x == 11 and c.y <= 9
		65: return c.x == 8 and c.y <= 10
		66: return c.x <= 11 and c.y <= 13
		67: return slot.has(8) and slot[8].get("health", 1 << 20) < 100 * 256
		68: return slot.has(3) and slot[3].get("health", 1 << 20) < 100 * 256
		69: return _bag("purple_jewel") > 0
		70: return c.x in [37, 38, 39] and c.y in [15, 16, 17]
		71: return not (c.x in [37, 38, 39] and c.y in [15, 16, 17])
	return super(n, d)

# ---- commands that only this tower uses ------------------------------------------------------------------------------------------------------------------------------
func _command(c: Array, d: Dictionary) -> bool:
	match c[0]:
		"SetTarget": d.goal2 = Vector2(c[1] * 256 + c[2] - 192, c[3] * 256 + c[4] - 192)
		"MoveToTarget":
			var to: Vector2 = d.goal2 - Vector2(d.pos.x, d.pos.y)
			if to.length() < 1.2: return false
			var v := to.limit_length(maxf(1.0, d.speed) * TEMPO)
			d.pos += Vector3(v.x, v.y, 0)
			d.face = lerp_angle(d.face, atan2(to.x, to.y), 0.3)
			d.walking = true
			return true
		"UpdateFacing": d.face = atan2(pos.x - d.pos.x, pos.y - d.pos.y)
	return false

func _tile_swap(n: int, d: Dictionary) -> void:
	super(n, d)
	if number == 779 and n == 1:              # he shuts the door behind him, it locks
		for t in things:
			if t.i >= 100: t.on = true

func _vanish(d: Dictionary, at_once := false) -> void:
	if d.get("boss", "") != "":               # up the stairs and away
		d.on = false
		d.gone = true
		d.act = "Gone"
		d.script = []
		npcs.erase(d)
		return
	if d.type == 0 and not at_once and not d.get("gone", false):      # Miro runs on the way he was going and is gone; never back to Nigel (758, user 2026-12-30)
		var way: Vector2 = DIRS[int(d.dir)]
		d.on = false
		d.gone = true
		npcs.erase(d)
		people.erase(d)
		_fades(d, Callable(), 0, way * maxf(1.15, d.speed))
		return
	if d.type == 134 and not at_once: _play("mir_warp")      # the false wall melts away
	super(d, at_once)

# ---- Mir's voice at the signs (CSA_0088 .. 008A, CS_0143) and what is said -------------------------------------------------------------------------------------------------
const MIR := ["0681", "0682", "0683", "0684", "0685", "0686", "0687", "068A", "068B", "068C", "068D", "068E", "0692", "0693", "0694", "0696", "0697", "0699", "069A", "069B", "069C", "069E", "069F", "06A0", "06A2", "06A3", "06A4", "012C", "012D", "012E", "012F", "0130", "0131", "0132", "0133", "013E", "04AF"]
const MIRO := ["0688", "0689"]
const HERS := ["068F", "0690", "0691", "0698", "069D", "06A1"]
const MINE := ["0695"]
const SIGNS := {751: {0: ["0681", [], ["0682"], "22.5"], 1: ["0683", [], ["0684"], "22.6"], 2: ["0685", ["0686"], ["0687"], "22.7"]}, 757: {0: ["013E", [], [], "56.7"]}}      # question, after Yes, after No, flag for Yes
var asked: Array = []
var then_ := Callable()

func _friday_line(id: String) -> bool:
	return id in HERS or super(id)

func _speaker(id: String) -> String:
	if id in MIR: return "Mir\n"
	if id in MIRO: return "Miro\n"
	if id in HERS: return "Friday\n"
	if id in MINE: return "Nigel\n"
	return super(id)

func _try_talk() -> void:
	if _sign_ahead() and carry_act == "" and SIGNS.has(number):
		var k: int = (floor_kind[Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))] - 1) & 3
		if SIGNS[number].has(k):
			var s: Array = SIGNS[number][k]
			_ask_him(s[0], s[1], s[2], func(yes: bool):
				if yes: _set_flag(s[3])
				elif number == 751 and k < 2: temp["1.0"] = true)      # No: the gate behind him opens again (CSA_0088, 0089; not the third, CSA_008A)
			return
	super()

func _ask_him(q: String, yes: Array, no: Array, f: Callable) -> void:
	talk_npc = {}
	talk_entry = {"lines": [q], "yes": yes, "no": no}
	talk_queue = [q]
	talk_asked = false
	then_ = f
	_next_message()

func _sign_ahead() -> bool:
	if super(): return true
	var k: int = floor_kind.get(Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0)), 0)
	if not grounded or k < 0x11 or k > 0x18 or not SIGNS.has(number) or not SIGNS[number].has((k - 1) & 3): return false
	return sin(facing) < -0.6 if k > 0x14 else cos(facing) < -0.6

func _say_then(lines: Array, who: Dictionary, f := Callable()) -> void:
	talk_npc = who
	if not who.is_empty(): who.talking = true
	talk_entry = {"lines": lines}
	talk_queue = lines.duplicate()
	talk_asked = false
	then_ = f
	_next_message()

func _next_message() -> void:
	super()
	if talk_mode == "" and then_.is_valid():
		var f := then_
		then_ = Callable()
		if talk_entry.has("yes"): f.call(talk_yes)
		else: f.call()

# ---- scenes (TriggerCutscene; CSA_008B .. 009B) -----------------------------------------------------------------------------------------------------------------------------
var thrown := false
func _scene(n: int, d: Dictionary) -> void:
	if n < 139 or n > 155:
		super(n, d)
		return
	print("mir: scene %d" % n)
	match n:
		139:                                     # 758: Miro swings his sword ..
			_play("sword")
			_swing(d)
		140:                                     # .. and Nigel is thrown back down the stairs, one heart poorer (CSA_008C)
			if health > 256: health -= 256
			_show_hearts()
			_play("hurt")
			safe = SAFE
			hurt_f = 0.0
			_throw_out()
		141, 142: pass
		143:                                     # the rest of this program is his: he runs off
			var m: Dictionary = slot.get(1, {})
			if not m.is_empty():
				m.prog = d.prog.slice(d.pc)
				m.pc = 0
				m.left = -1.0
				m.stiff = false
				facing = atan2(m.pos.x - pos.x, m.pos.y - pos.y)
			d.prog = [["Pause", 0]]
			d.pc = 0
		144: _say_then(["0688"], d)
		145: _say_then(["0689"], d)
		146: _say_then(["068A"], d)
		147: _say_then(["068B", "068C"], d)
		148: _say_then(["068D", "068E", "068F", "0690", "0691", "0692"], d)
		149, 151: pass
		150:                                     # 782: he has had enough
			var m: Dictionary = slot.get(8, {})
			if not m.is_empty(): _gives_up(m, d.prog.slice(d.pc + 1))
			d.prog = [["Pause", 0]]
			d.pc = 0
		152: _beaten_mir()
		153: pass
		154:                                     # down to the ground before the tower
			_play("mir_warp")
			held = true
			to_warp = 40
		155: _ask_him("06A4", [], [], func(yes: bool): if yes: temp["1.0"] = true)

func _throw_out() -> void:
	for e in data.exits:
		if int(e.to) == 751:
			held = false
			thrown = true
			to_dun = 751
			_leave(Areas.scene(751), Vector2(0, -1))

var to_warp := -1
func _update_warp() -> void:
	if to_warp < 0 or talk_mode != "": return
	to_warp -= 1
	flash_t = maxf(flash_t, 0.0)
	if to_warp == 0:
		to_warp = -1
		held = false
		if _built(475):
			journey.at = [10 * 16.0 + 8.0, 16 * 16.0 + 8.0, 0.0]      # CSA_009A: game cell $16, $1C, he looks south
			to_out = 475
			_leave("res://route.tscn", Vector2.ZERO)
			walk_left = 0
		else:
			_say("Hier geht es spaeter weiter (Raum 475).")
			to_dun = 751
			_leave(Areas.scene(751), Vector2.ZERO)

# ---- the garlic (ItemUseGarlic $008832: room 758, y <= 17 of the game's cells) -----------------------------------------------------------------------------------------------
func _slot(k: int) -> String:
	if _quick_list()[k] == "" and k == 1 and _bag("garlic") > 0 and not _flag("23.0"): return "garlic"
	return super(k)

func _quick(item: String) -> void:
	if item != "garlic":
		super(item)
		return
	if number == 758 and floori(pos.y / 16.0) <= 5 and grounded and not held and leaving == "":
		_play("found")
		_set_flag("23.0")
		print("mir: garlic used")
	else:
		_say("Der Knoblauch riecht streng. Hier nuetzt er nichts.")

# ---- one pass --------------------------------------------------------------------------------------------------------------------------------------------------------------
var sent_out := false
func _after_the_lake() -> void:             # his thanks, the Axe Magic, and he stands before the tower (475)
	journey.erase("see_end")
	var mir := {}
	for q in people: if q.type == 124: mir = q
	_say_then(["0780", "0781", "0782", "0783", "0784", "0785"], mir, func():
		if _bag("axe_magic") == 0: _give("axe_magic")
		_play("found")
		_say_then(["0786", "0787", "0788", "0789"], mir, func():
			sent_out = true
			to_out = 475
			to_dun = -1
			_play("warp")
			_leave("res://route.tscn", Vector2.ZERO)))

func _update_npcs() -> void:
	super()
	if number == 784 and journey.has("see_end") and talk_mode == "" and leaving == "" and walk_left == 0 and dark < 0.1: _after_the_lake()
	_update_warp()
	_update_goods()
	_move_fire()

func _process(dt: float) -> void:
	super(dt)
	if flash_t >= 0.0:
		flash_t += dt
		var a := smoothstep(0.0, 0.25, flash_t) * (1.0 - smoothstep(0.55, 1.1, flash_t))
		_light(Color(0.75, 0.88, 1.0, 0.85 * a))
		if flash_t > 1.2: flash_t = -1.0

func _update_label() -> void:
	super()
	if label != null and label.text != "": label.text = label.text.replace("Schrein", "Mir")

# ---- Miro and Mir -----------------------------------------------------------------------------------------------------------------------------------------------------------
func _float(_d: Dictionary) -> void:
	pass

func _swing(d: Dictionary) -> void:
	if d.ap and d.ap.has_animation("Slash"):
		d.ap.play("Slash", 0.05, 1.6)
		d.clip = "Slash"

func _add_boss(base: String, e: Dictionary) -> void:
	var t := int(e.type)
	var n := _model(base, {"file": PEOPLE[t][0]})
	if n == null: return
	world.add_child(n)
	var ap := _find_player(n)
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var long := {}
	for c in ap.get_animation_list(): long[c] = ap.get_animation(c).length * 60.0
	var cloud := Cloud.new()
	world.add_child(cloud)
	cloud.t = 999.0
	var p := Vector3(e.x, e.y, e.z)
	var d := {"node": n, "ap": ap, "cloud": cloud, "long": long, "look": LOOK[t], "hit_at": 8.0, "stats": e.stats, "type": t, "kind": "foe", "mode": "foe", "boss": BOSS[t], "talk": -1, "talking": false, "height": LOOK[t].high, "tall": LOOK[t].high,
		"pos": p, "prev": p, "home": p, "face": atan2(DIRS[int(e.dir)].x, DIRS[int(e.dir)].y), "health": e.stats[0] * 256, "act": "Script", "f": 0.0, "wait": 0, "dir": int(e.dir), "dir_nr": int(e.dir), "push": Vector2.ZERO, "struck": -1, "since": 999, "tired": 0, "walk_f": 0.0, "chase": false,
		"fall_at": -1, "spat": 0, "floor": float(e.z), "rel": 0.0, "drop": 0.0, "fall_n": 0, "half": 8.0, "calm": false, "rooted": false, "script": e.prog, "pc": 0, "left": -1.0, "speed": float(e.speed), "i": int(e.i), "on": true, "show": 1.0, "gone": false, "hop_t": -1.0, "hop_way": Vector2.ZERO, "walking": false}
	foes.append(d)
	slot[d.i] = d
	npcs.append(d)
	n.rotation.y = d.face

func _alive() -> int:                        # Miro himself does not count: he waits until the others are beaten
	return super() - (foes.filter(func(f): return f.get("boss", "") != "" and not _out(f) and not f.get("calm", false)).size())

func _boss_floor(d: Dictionary) -> float:
	var g = _cell_top(d.pos.x, d.pos.y)
	return float(g) if g != null and g > -40.0 else d.floor

func _step_boss(d: Dictionary, v: Vector2) -> bool:      # over steps up to 24 units, never into a wall or a pit
	var ok := true
	for ax in 2:
		var x: float = d.pos.x + (v.x if ax == 0 else 0.0)
		var y: float = d.pos.y + (v.y if ax == 1 else 0.0)
		if (v.x if ax == 0 else v.y) == 0.0: continue
		var free := true
		for o in [Vector2(-7, -7), Vector2(7, -7), Vector2(-7, 7), Vector2(7, 7)]:
			var t = _cell_top(x + o.x, y + o.y)
			if t == null or t < -40.0 or t - d.floor > 24.0: free = false
		if free and absf(x - pos.x) < 14.0 and absf(y - pos.y) < 14.0 and absf(pos.z - d.pos.z) < 28.0 and Vector2(x - pos.x, y - pos.y).length() < Vector2(d.pos.x - pos.x, d.pos.y - pos.y).length():
			_contact_damage(d)
			free = false
		if free:
			d.pos.x = x
			d.pos.y = y
		else: ok = false
	return ok

func _boss(d: Dictionary, to: Vector2) -> void:
	d.walking = false
	if d.hop_t >= 0.0: d.hop_t += 1.0
	if d.has("script"):
		var was: Vector3 = d.pos
		if d.script.is_empty(): return
		d.act = "Script"
		_run_boss(d)
		d.walking = Vector2(d.pos.x - was.x, d.pos.y - was.y).length() > 0.05
		if d.walking and not d.get("stiff", false): d.face = lerp_angle(d.face, atan2(d.pos.x - was.x, d.pos.y - was.y), 0.3)
	elif d.act == "Beaten": pass
	elif d.boss == "miro": _miro(d, to)
	else: _mir(d, to)
	var g := _boss_floor(d)
	if d.get("script", []).is_empty() or Rect2(box[0], box[1], box[2] - box[0], box[3] - box[1]).has_point(Vector2(d.pos.x, d.pos.y)): d.floor = move_toward(d.floor, g, 3.2 if g < d.floor else 5.0)
	var arc := 0.0
	if d.hop_t >= 0.0:
		arc = 24.0 * sin(PI * minf(d.hop_t / 26.0, 1.0))
		if d.hop_t >= 26.0: d.hop_t = -1.0
	d.pos.z = d.floor + arc + (4.0 + 1.6 * sin(Engine.get_physics_frames() * 0.05) if d.boss == "mir" else 0.0)
	if d.walking: d.walk_f += 1.0

func _run_boss(d: Dictionary) -> void:        # acts.gd reads d.dir as a number here
	if d.dir is Vector2: d.dir = d.dir_nr
	_run(d)
	if d.get("hop", -1) == 0:                  # acts.gd "Jump"
		d.hop = -1
		d.hop_t = 0.0
		_play("jump")

# Miro (EnemyAI_Miro_A $1ABC16): walks after Nigel; 80 .. 112 away he now and then rushes and leaps at him with a stroke, 40 .. 64 away he leaps, 64 .. 80 away he may stand still and wait for him (60 passes there), nearer than 56
# he may stand and lash out again and again (60 passes, a stroke in 16); near he strikes three times.  Chances: 10, 26, 13, 8 of 1000 a pass there, times 3 / 4 here.  When Nigel swings his sword he
# hops back out of its reach (90 of 100).  Beaten when 25 of his 125 are gone (condition 67).
func _miro(d: Dictionary, to: Vector2) -> void:
	var far := to.length()
	d.f += 0.0
	match d.act:
		"Stand", "Walk":
			d.act = "Walk"
			if d.f < 2.0 and d.wait > 0: d.wait = 0
			d.wait = maxi(0, d.wait - 1)
			if far < 64.0 and cut != "" and cut_f < 4.0 and stab_f < 0.0 and dice.randf() < 0.9 and d.get("back_n", 0) <= 0 and to.normalized().dot(Vector2(sin(facing), cos(facing))) < -0.5:
				d.act = "Back"
				d.f = 0.0
				d.hop_t = 0.0
				d.back_n = 2                      # not for ever: he would never be hit
				_play("jump")
				return
			var ahead := to.dot(_straight(to))
			var side := absf(to.cross(_straight(to)))
			if d.wait == 0 and (ahead >= 64.0 and ahead <= 80.0 and side <= 32.0 and dice.randf() < 0.0098 or ahead <= 56.0 and side <= 24.0 and dice.randf() < 0.006):
				d.act = "Lurk" if ahead > 60.0 else "Whirl"
				d.f = 0.0
				return
			if far < 38.0 and d.wait == 0:
				d.act = "Strike"
				d.f = 0.0
				d.n = 3
				d.round = 0
				return
			if d.wait == 0 and side <= 24.0 and (ahead >= 80.0 and ahead <= 112.0 and dice.randf() < 0.0075 or ahead >= 40.0 and ahead <= 64.0 and dice.randf() < 0.0195):
				d.act = "Leap"
				d.f = 0.0
				d.hop_way = to.normalized()
				d.far = far
				return
			var way := _by_steps(d, to).normalized() if absf(pos.z - d.floor) > 6.0 else to.normalized()
			if far > 30.0: d.walking = _step_boss(d, way * LOOK[0].pace)
			d.face = lerp_angle(d.face, atan2(way.x, way.y), 0.16)
		"Back":
			if d.f == 24.0: d.act = "Walk"; d.wait = 14
			_step_boss(d, -to.normalized() * 1.9)
			d.face = lerp_angle(d.face, atan2(to.x, to.y), 0.3)
		"Leap":                                    # a run up, then through the air, the sword comes down when he lands
			if d.f < 14.0:
				if d.far > 72.0: d.walking = _step_boss(d, d.hop_way * 1.8)
			elif d.f == 14.0:
				d.hop_t = 0.0
				_play("jump")
			elif d.f < 38.0: _step_boss(d, d.hop_way * 1.7)
			elif d.f == 38.0:
				_play("sword")
				d.act = "Strike"
				d.f = 2.0
				d.n = 0                           # one stroke out of the leap
				d.round = 0
			d.face = lerp_angle(d.face, atan2(d.hop_way.x, d.hop_way.y), 0.3)
		"Lurk", "Whirl":                           # he stands; in a whirl one stroke every 21 passes
			var beat := fposmod(d.f, 21.0)
			if d.act == "Lurk" or beat < 5.0 or beat > 16.0: d.face = lerp_angle(d.face, atan2(to.x, to.y), 0.3)
			if d.act == "Whirl":
				d.n = 3 - int(d.f / 21.0) % 3
				if beat == 2.0: _play("sword")
				if beat == 7.0: _hits(d)
			if d.f >= 80.0:
				d.act = "Walk"
				d.f = 2.0
				d.wait = 0
		"Strike":                                  # three rounds of 56 passes there (behaviour $181: stand 16, go after him 40): he stays at Nigel's heels, strikes as soon as a blow can harm, again and again
			d.round = int(d.get("round", 0)) + 1
			d.face = lerp_angle(d.face, atan2(to.x, to.y), 0.3 if d.f < 6.0 or d.f > 21.0 else 0.05)
			if d.f == 3.0: _play("sword")
			if d.f == 7.0: _hits(d)
			if d.round % 75 > 21 and d.f > 16.0 and far > 26.0: d.walking = _step_boss(d, to.normalized() * LOOK[0].pace)
			if d.f >= 28.0 and safe == 0 and far < 40.0 and d.n > 0: d.f = 0.0
			if d.f >= 30.0 and d.n <= 0 or d.round >= 225 or far > 90.0 and d.f > 30.0:
				d.back_n = maxi(0, int(d.get("back_n", 0)) - 1)
				d.act = "Walk"
				d.f = 2.0
				d.wait = 12
		"Hit":
			if d.f >= 20.0:
				d.act = "Walk"
				d.wait = 10
				d.back_n = maxi(0, int(d.get("back_n", 0)) - 1)
	d.pos.z = d.floor

func _hits(d: Dictionary) -> void:
	if _reaches(d, pos):
		if _untouchable(): _narrow(d)
		elif _hurt(d): d.tired = 60

# Mir (EnemyAI_Mir_A $1ABF36): nearer than 96 he draws back, farther than 112 he comes closer; between the two he stops, lifts his hand and sends a ball of fire after 15 passes, 30 long
# (in the original along one of the four directions).  Beaten when 28 of his 128 are gone (condition 68).
# How he runs (EB_B33, loc_183C2): straight along one of the four directions, on until it is blocked, then along the other one that leads away; in a corner he is caught and does not cast: there Nigel reaches him.
# Own: after three blows in the corner he shoots out of it past Nigel (there he trembles to and fro and gets out by chance).
func _mir_runs(d: Dictionary, to: Vector2) -> void:
	var ways := [Vector2(-signf(to.x) if to.x != 0.0 else 1.0, 0.0), Vector2(0.0, -signf(to.y) if to.y != 0.0 else 1.0)]
	if d.get("run", Vector2.ZERO) == ways[1]: ways.reverse()
	for w in ways:
		var was: Vector3 = d.pos
		if _step_boss(d, w * MIR_PACE) and (d.pos.x != was.x or d.pos.y != was.y):
			d.run = w
			d.walking = true
			d.blows = 0
			return
	if int(d.get("blows", 0)) < 3: return
	for w in [-ways[1], -ways[0]] if absf(to.x) > absf(to.y) == (ways[0].x != 0.0) else [-ways[0], -ways[1]]:      # first the way that does not lead straight into him
		if _step_boss(d, w * MIR_PACE):
			d.run = w
			d.dash = 34
			d.blows = 0
			return

const MIR_PACE := 3.0                 # speed 4 there, twice as fast as Nigel (watched 2026-12-26; 1.15 until then)
func _mir(d: Dictionary, to: Vector2) -> void:
	var near := maxf(absf(to.x), absf(to.y))
	match d.act:
		"Stand", "Walk":
			d.act = "Walk"
			d.face = lerp_angle(d.face, atan2(to.x, to.y), 0.14)
			if int(d.get("dash", 0)) > 0:         # out of the corner, past him
				d.dash = int(d.dash) - 1
				d.walking = _step_boss(d, d.run * MIR_PACE)
				if not d.walking: d.dash = 0
			elif near < 96.0: _mir_runs(d, to)
			elif near > 112.0: d.walking = _step_boss(d, to.normalized() * MIR_PACE)
			else:
				d.act = "Cast"
				d.f = 0.0
				d.corner = 0
		"Cast":
			if d.f <= 14.0: d.aim = _straight(to)      # he turns to the line on which the ball will fly: it can be seen before
			d.face = lerp_angle(d.face, atan2(d.aim.x, d.aim.y), 0.3)
			if d.f == 20.0: _fire(d, d.aim)
			if d.f >= 41.0: d.act = "Walk"
		"Hit":
			if d.f >= 20.0: d.act = "Walk"

func _straight(to: Vector2) -> Vector2:      # $1AC010: only along the four directions, also when Nigel stands beside that line (watched: who stands 13 beside it is never hit)
	return Vector2(signf(to.x), 0.0) if absf(to.x) > absf(to.y) else Vector2(0.0, signf(to.y))

const FLAMES := """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, cull_back;
varying vec3 q;
void vertex() {
	q = normalize(VERTEX);
	float t = TIME * 9.0;
	float back = smoothstep(-0.2, 1.0, -q.z);
	float lick = 0.5 + 0.5 * sin(q.x * 7.0 + t) * sin(q.y * 6.0 - t * 1.3);
	VERTEX.z -= back * back * (9.0 + 9.0 * lick);
	VERTEX.xy *= 1.0 - 0.55 * back + 0.12 * lick;
}
void fragment() {
	float t = TIME * 7.0;
	float rim = pow(clamp(dot(NORMAL, VIEW), 0.0, 1.0), 1.4);
	float n = 0.55 + 0.45 * sin(q.x * 9.0 + t) * sin(q.y * 8.0 - t * 0.8 + q.z * 5.0);
	float back = smoothstep(-0.3, 1.0, -q.z);
	ALBEDO = mix(vec3(1.0, 0.62, 0.16), vec3(0.95, 0.16, 0.02), back) * 1.5;
	ALPHA = rim * n * (0.95 - 0.5 * back);
}
"""
var fire: Array[Dictionary] = []
func _fire(d: Dictionary, to: Vector2) -> void:
	var way := _straight(to)
	var n := MeshInstance3D.new()
	var m := SphereMesh.new()
	m.radius = 4.4
	m.height = 8.8
	m.radial_segments = 16
	m.rings = 8
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(1.0, 0.78, 0.42)
	mat.emission_enabled = true
	mat.emission = Color(1.0, 0.46, 0.10)
	mat.emission_energy_multiplier = 3.0
	m.material = mat
	n.mesh = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var l := OmniLight3D.new()
	l.light_color = Color(1.0, 0.55, 0.22)
	l.light_energy = 2.2
	l.omni_range = 4.0
	n.add_child(l)
	var halo := MeshInstance3D.new()         # flames round the ball (Mir's own balls stay as they were approved)
	var hm := SphereMesh.new()
	hm.radius = 7.4
	hm.height = 14.8
	hm.radial_segments = 24
	hm.rings = 12
	var fm := ShaderMaterial.new()
	fm.shader = Shader.new()
	fm.shader.code = FLAMES
	hm.material = fm
	halo.mesh = hm
	halo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if d.boss != "mir": n.add_child(halo)
	else: halo.free()
	if d.boss != "mir": halo.rotation.y = atan2(way.x, way.y)
	world.add_child(n)
	_play("magic")
	var ball := d.duplicate()
	ball.stats = [d.stats[0], 3, d.stats[2]]      # AttackStrength $0300 of the ball ($1AC0EC), Mir himself has 2
	fire.append({"of": d, "node": n, "pos": Vector3(d.pos.x + way.x * 14.0, d.pos.y + way.y * 14.0, d.floor + 20.0), "way": way, "f": 0, "from": ball})

func _move_fire() -> void:
	if slow_k != 0 or talk_mode != "": return
	for s in fire.duplicate():
		s.f += 1
		s.pos += Vector3(s.way.x, s.way.y, 0) * 4.0 * TEMPO
		var t = _cell_top(s.pos.x, s.pos.y)
		var hit: bool = absf(s.pos.x - pos.x) < 11.0 and absf(s.pos.y - pos.y) < 11.0 and pos.z < s.pos.z + 4.0 and s.pos.z < pos.z + 34.0
		if hit and _untouchable():
			_narrow(s.from)
			hit = false
		if hit: _hurt(s.from)
		if s.f > 130 or t == null or t > s.pos.z or hit or s.of.act == "Beaten":
			impact.dust(Vector3(s.pos.x - ORIGIN.x, FLOOR + s.pos.z - 8.0, s.pos.y - ORIGIN.y))
			s.node.queue_free()
			fire.erase(s)
			continue
		s.node.position = _at(s.pos.x, s.pos.y, s.pos.z)
		s.node.scale = Vector3.ONE * (1.0 + 0.16 * sin(s.f * 0.8))

func _act(d: Dictionary, what: String) -> void:
	if d.get("boss", "") != "":
		if d.act in ["Beaten", "Script"] and what == "Hit": return
		if d.act in ["Leap", "Back"] and what == "Hit": return      # nothing stops him in the air
		if what == "Hit" and d.boss == "mir": d.blows = int(d.get("blows", 0)) + 1
		d.act = "Walk" if what == "Stand" else what
		d.f = 0.0
		d.hop_t = -1.0 if what == "Hit" else d.hop_t
		return
	super(d, what)

func _fell(d: Dictionary) -> void:
	if d.get("boss", "") != "":               # nobody dies here: he gives up long before
		d.health = maxi(d.health, 256)
		return
	super(d)

func _struck_look(d: Dictionary) -> void:
	if d.get("boss", "") == "": super(d)

func _show_boss(d: Dictionary) -> void:
	var clip := "Stand"
	var f := 0.0
	var beat := fposmod(Engine.get_physics_frames() * 1.0, d.long.Stand)
	if d.boss == "miro":
		match d.act:
			"Strike": clip = ["SlashDown", "SlashBack", "Slash"][clampi(int(d.get("n", 1)) - 1, 0, 2)]; f = minf(d.f + 1.0, 40.0) + (6.0 if clip == "SlashDown" else 0.0)
			"Whirl": clip = ["SlashDown", "SlashBack", "Slash"][clampi(int(d.get("n", 1)) - 1, 0, 2)]; f = fposmod(d.f, 21.0) + 1.0 + (6.0 if clip == "SlashDown" else 0.0)
			"Hit": clip = "Hit"; f = minf(d.f, d.long.Hit - 1.0)
			_:
				if d.hop_t >= 0.0: clip = "Jump"; f = 8.0 + d.hop_t * 1.1
				elif d.walking: clip = "Run" if d.act == "Leap" or d.speed > 1.5 and d.has("script") else "Walk"; f = fposmod(d.walk_f * (1.25 if clip == "Walk" else 1.0), d.long[clip])
				else: f = beat
	else:
		match d.act:
			"Cast": clip = "Cast"; f = clampf(d.f / 46.0, 0.0, 0.99) * d.long.Cast
			_:
				if d.walking: clip = "Walk"; f = fposmod(d.walk_f, d.long.Walk)
				else: f = beat
	d.ap.play(clip)
	d.ap.seek(f / 60.0, true)

func _draw_foe(d: Dictionary, p: Vector3) -> void:
	if d.get("boss", "") != "":
		d.node.visible = d.act != "Gone"
		return
	if d.has("box"):
		d.node.visible = false
		return
	super(d, p)

func _gives_up(m: Dictionary, prog: Array) -> void:      # CSA_0096: he runs up the stairs, hops from step to step and is gone
	m.script = prog.map(func(c): return ["MoveNoClip", c[1]] if c[0] == "MoveRelative" else c)      # up the steps
	m.pc = 0
	m.left = -1.0
	m.act = "Script"
	m.calm = true
	m.hop_t = -1.0
	held = true
	_play("foe_hit")

func _beaten_mir() -> void:                    # CSA_0098: he gives up, Friday comes out; the duke is the villain
	var m: Dictionary = slot.get(3, {})
	for s in fire: s.node.queue_free()
	fire.clear()
	if not m.is_empty():
		m.act = "Beaten"
		m.calm = true
		m.face = atan2(pos.x - m.pos.x, pos.y - m.pos.y)
		facing = atan2(m.pos.x - pos.x, m.pos.y - pos.y)
	_say_then(["0693", "0694", "0695", "0696", "0697", "0698", "0699", "069A", "069B", "069C", "069D", "069E", "069F", "06A0", "06A1", "06A2", "06A3"], m)

# ---- chests: what only lies here --------------------------------------------------------------------------------------------------------------------------------------------
const MORE := {27: ["garlic", "mir_things/Garlic.glb", "Found Garlic."], 19: ["gaia_statue", "room_things/Gaia_Statue.glb", "Found a Gaia Statue."], 42: ["purple_jewel", "mir_things/Purple_Jewel.glb", "Found the Purple Jewel!"], 63: ["nothing", "", "It is empty."]}
func _add_chest(d: Dictionary, content: int, nr: int) -> void:
	if not MORE.has(content):
		super(d, content, nr)
		return
	var m: Array = MORE[content]
	var c := Chest.new()
	world.add_child(c)
	var key := "shrine/%d" % nr
	var was: String = journey.get("chests", {}).get(key, "")
	var thing: Node3D = _model(assets_base, {"file": m[1]}) if m[1] != "" else null
	c.setup(_model(assets_base, {"file": "massan_household/Chest.glb"}), _model(assets_base, {"file": "massan_household/Chest_Lid.glb"}), thing if thing else Node3D.new(), m[0], was == "empty", was == "open")
	d.node = c
	chests.append({"at": d, "box": c, "key": key, "gold": 0})
	texts["found_" + m[0]] = {"t": m[2]}

func _chest_ahead() -> Dictionary:             # 761: the chest stands sunk in a pit that leaves him two units; he may also open it from the edge
	var c := super()
	if number != 761 or not c.is_empty() or not grounded or pos.z > 17.0: return c
	var front := Vector2(pos.x, pos.y) + Vector2(sin(facing), cos(facing)) * 16.0
	for o in chests:
		if o.box.state != "empty" and o.box.visible and absf(o.at.pos.x - front.x) < 10.0 and absf(o.at.pos.y - front.y) < 20.0: return o
	return {}

func _take(c: Dictionary) -> void:
	if c.box.item != "nothing":
		super(c)
		return
	c.box.state = "empty"                       # nothing in it: only the words
	c.box.glow.light_energy = 0.0
	_remember(c, "empty")
	talk_npc = {}
	talk_entry = {"lines": ["found_nothing"]}
	talk_queue = ["found_nothing"]
	talk_asked = false
	_next_message()

# ---- 775: the dead priest, his goods and the Record Book (shop table $0307: modifier $10 = the prices of the item table $029304: 15 and 20) ---------------------------------------------------------------------------------------
const GOODS := {0: ["ekeeke", "massan_items/EkeEke.glb", "EkeEke", 15, 0.85], 18: ["detox_grass", "room_things/Detox_Grass.glb", "Detox Grass", 20, 0.9], 35: ["record", "massan_items/Book_Record.glb", "Record Book", 0, 0.9]}
const TABLES := {775: Vector2(20 * 16.0 + 8.0, 9 * 16.0 + 8.0), 392: Vector2(51 * 16.0 + 8.0, 31 * 16.0 + 8.0)}      # the priest's table (392: King Nole's labyrinth, only the Record Book, it falls down there with its platform)
var goods: Array = []
func _setup_goods(base: String) -> void:
	for e in data.things:
		var g = GOODS.get(int(e.type) - 192)
		if int(e.type) < 192 or g == null: continue
		var n := _model(base, {"file": g[1]})
		if n == null: continue
		var holder := Node3D.new()
		holder.add_child(n)
		world.add_child(holder)
		n.scale = Vector3.ONE * g[4]
		var p := Vector3(e.x, e.y, e.z)
		var d := {"kind": "thing", "i": int(e.i), "type": 900 + int(e.type), "pos": p, "prev": p, "home": p, "half": 8.0, "tall": 14.0, "height": 14.0, "dir": 0, "face": 0.0, "speed": 0.0, "prog": [["Pause", 0]], "pc": 0, "left": -1.0, "on": true, "show": 1.0, "gone": false, "foe": false, "stats": [0, 1, 0],
			"grav": number == 392, "fall": 0, "act": "", "lift": true, "door": false, "lock": "", "spin": 0.0, "start": p, "was_hidden": false, "pressed": false, "shift": Vector3.ZERO, "flash": 0, "talk": -1, "talking": false, "mode": "thing", "node": holder, "good": g}
		things.append(d)
		slot[d.i] = d
		goods.append(d)

func _priest() -> Dictionary:
	for q in people:
		if q.type == 123: return q
	return {}

func _update_goods() -> void:                    # a thing set down before the priest or on his table: he names the price; otherwise it goes home
	if goods.is_empty() or talk_mode != "": return
	for d in goods:
		if d.act != "" or d.pos.distance_to(d.start) < 1.0: continue
		var there := Vector2(d.pos.x, d.pos.y).distance_to(TABLES[number]) < 30.0
		if not there and number == 392:         # a long way from the platform to the priest: it lies where he puts it
			d.start = d.pos
			continue
		var g: Array = d.good
		if there and g[0] == "record":
			_ask_words("Record your journey in the book?", func(yes: bool):
				if yes:
					_record()
					_sold(d))
		elif there:
			_ask_words("%s... %d golds.........\nBuy it?" % [g[2], g[3]], func(yes: bool):
				if not yes: return
				count_max = mini(9 - _bag(g[0]), gold / int(g[3]))
				if count_max < 1: _say("Dafuer reicht es nicht." if gold < g[3] else "Davon passt nichts mehr in die Tasche.")
				elif count_max == 1: _buy(d, 1)
				else: _how_many(d))
		d.pos = d.start
		d.prev = d.start
		d.fall = 0

func _buy(d: Dictionary, n: int) -> void:
	var g: Array = d.good
	gold -= int(g[3]) * n
	_bag(g[0], n)
	_play("gold")
	_sold(d)
	print("mir: bought %d %s for %d, bag %s, gold %d" % [n, g[0], int(g[3]) * n, journey.get("bag", {}), gold])

func _sold(d: Dictionary) -> void:            # it is gone from the table until he comes in again (user 2026-12-30)
	d.on = false
	d.gone = true
	d.node.visible = false
	goods.erase(d)

# how many, as in the shops (shop.gd "count")
var count := 1
var count_max := 1
var count_stick := 0
var count_of := {}
func _how_many(d: Dictionary) -> void:
	count_of = d
	count = 1
	count_stick = 1
	talk_mode = "count"
	talk_box.visible = true
	_draw_talk()

func _update_talk(press: bool, mv: Vector2) -> void:
	if talk_mode != "count":
		super(press, mv)
		return
	var step := 0
	if Input.is_action_just_pressed("ui_up") or Input.is_action_just_pressed("ui_right"): step = 1
	elif Input.is_action_just_pressed("ui_down") or Input.is_action_just_pressed("ui_left"): step = -1
	var stick := 1 if (mv.y < -0.5 or mv.x > 0.5) else -1 if (mv.y > 0.5 or mv.x < -0.5) else 0
	if stick != 0 and stick != count_stick: step = stick
	count_stick = stick
	count = clampi(count + step, 1, count_max)
	if press:
		var d := count_of
		count_of = {}
		talk_mode = ""
		talk_box.visible = false
		_buy(d, count)
		return
	_draw_talk()

func _draw_talk() -> void:
	super()
	if talk_mode == "count":
		talk_label.visible_characters = -1
		talk_label.text = "How many?\n\n          \u25c0   %d   \u25b6          %d golds" % [count, count * int(count_of.good[3])]

func _ask_words(t: String, f: Callable) -> void:
	texts["#mir"] = {"t": t}
	_ask_him("#mir", [], [], f)

func _leave(scene: String, dir: Vector2) -> void:
	if not carry.is_empty() and carry.has("good"):      # nothing leaves this room unpaid ('Noooo.... Don't take it awaaaaaay......')
		carry.act = ""
		carry.pos = carry.start
		carry.prev = carry.start
		carry = {}
		carry_act = ""
		if dir != Vector2.ZERO and leaving == "":
			pos -= Vector3(dir.x, dir.y, 0) * 6.0
			_say_then(["00EE"], _priest())
			return
	super(scene, dir)

func _record() -> void:                         # as shop.gd _save_game; the record leads back into this room
	var j := _pack()
	for k in ["feel", "music", "steps", "from", "piece"]: j.erase(k)
	j.dun = number
	var f := FileAccess.open(SAVE_FILE, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(j, "  "))
		print("mir: game recorded in %s, room %d" % [SAVE_FILE, number])
		_play("found")

func _over_gap(d: Vector2) -> float:           # massan.gd counts only gaps deeper than a step; here he leaps from a platform over the floor on to a block (750)
	var u := d.normalized()
	var gap := false
	var low := 1e9
	var first := 0
	for s in range(4, 74):
		var g = _ground_at(pos.x + u.x * s, pos.y + u.y * s, pos.z + 27.9, true)
		if g == null: return 1.0
		if g < pos.z - 12.0 and (not gap or g < low + 20.0 or g < pos.z - 48.0):
			if not gap: first = s
			gap = true
			low = minf(low, g)
		elif gap:
			var need: float = (s + 2.5) / float(_air_passes(g - pos.z))
			return maxf(1.0, need / SPEED) if need <= (GAP_SPEED if s - first <= 50.0 else 2.2 if g < pos.z - 17.0 else SPEED_OF_OLD) else 1.0      # 750: 48 units from the platform to the block, 'machbar, aber echt schwierig' (user 2026-12-25)
	return 1.0
