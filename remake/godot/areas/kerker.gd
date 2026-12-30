extends "res://dungeon.gd"
# Area "kerker": the crypt of Mercator (646..659), the dungeon under the castle (36 37 93 104..110 640) and its tower (34 35).  What is where: rooms/dun<N>.json (lib/areas/kerker.py), state and facts: lib/areas/kerker.md.
var bowls: Array = []                 # [burning, out] of the great bowls beside the altars


const LOOKS := {}                          # how they fight: route.gd OTHER
const TOWER := {35: -430.0, 34: -170.0}      # how far the court lies below the zero of the two rooms on the tower
const SIGNS := {0x22: 4, 0x23: 5, 0x24: 6, 0x25: 7}      # floor types of tablets 5 to 8 (647)
const EVIL := Vector3(-64, 0, 0)      # 651: the mummy is 'beside itself': what is seen stands four cells beside the body (CSA_00E8 moves its hit box)
const WHO := {"Dexter": ["0763", "0764", "0765", "0766", "0767"], "Zak": ["042F", "0430", "0431", "0432", "0433", "0434", "06CB", "06CC", "06CD", "06CE", "06CF", "06D2", "06D4", "06D5"], "Lara": ["06D0", "06D1", "06D3", "06D6", "06D7"], "Guard": ["06CA", "06C8", "06C9"], "Kayla": ["06BC"], "Wally": ["06BD"], "Ink": ["06BE"], "Maid": ["06C3", "06C4", "06C5", "06C6", "06C7"], "Moralis": ["06BF", "06C0", "06C1", "06C2", "06E4", "06E5", "06E6", "06E7", "06E8", "06E9", "06EA", "06EB", "06EC"], "Arthur": ["06D8", "06D9", "06DA", "06DB", "06DC", "06DD", "06DE", "06DF", "06E0", "06E1", "06E2", "06E3"],
	"Spirit": ["0669", "066A", "066B", "066C", "066D", "066E", "066F", "0670", "0671", "0672", "0673", "0674", "0675", "0676", "0677", "0678", "0679", "067A", "067B", "067C", "067D", "067E", "0768", "0769"]}
# ways of Nigel's that the original has recorded (InputPlayback $01086A): [0 north, 1 east, 2 south, 3 west, passes of 2 units] | ["jump"]
const PLAY := {33: [[1, 20]], 34: [[0, 8], ["jump"], [3, 33]], 38: [[2, 9]], 39: [[2, 9]], 40: [[1, 25]], 42: [[3, 9]]}
func _room_vars() -> Array: return super() + ["bowls"]
func _joined(e: Dictionary) -> bool:      # the last riddle is solved: 647 is loaded anew, only then the ferryman comes (_spawn_foes)
	return super(e) and not (int(e.to) == 647 and _solved_all() and not _flag("22.3"))
# All chambers of the crypt hang on the hall (user 2026-12-27: 'du kannst die doch nebeneinander legen'): where the zero of each lies, seen from that of 647.  In the map of the original neighbours stand in each other:
# those are not shown together (STANDS_IN); the three behind the lower doors lie inside the terrace of the hall, there nothing else is shown.
const LIES := {647: Vector3.ZERO, 646: Vector3(-16, -112, 112), 655: Vector3(-192, 144, 112), 653: Vector3(-192, 352, 112), 648: Vector3(-336, 528, 32), 656: Vector3(-192, 32, 112), 654: Vector3(-192, 256, 112), 652: Vector3(-192, 512, 32),
	657: Vector3(-112, 320, 32), 658: Vector3(-112, 208, 32), 659: Vector3(-112, 96, 32)}
const STANDS_IN := {656: [655], 654: [655, 653], 652: [648, 653]}
const ONLY_NEAR := [656, 654, 652, 657, 658, 659]      # shown only while he is in them
func _overlaps() -> bool: return LIES.has(number)
func _rooms_beside() -> Array:
	if not JOIN or not LIES.has(number) or _solved_all() and not _flag("22.3") and number != 647: return super()
	cave.info.apart = 1
	var out := []
	for n in LIES:
		if n == number: continue
		var by: Vector3 = LIES[n] - LIES[number]
		out.append([n, by.x, by.y, by.z])
	return out
func _door_deep(e: Dictionary) -> float: return 0.5 if number == 647 and int(e.to) in NO_WAY_SEEN else 8.0      # behind the lower doors the walk map of the hall ends at the upper gallery
func _show_rooms() -> void:
	for n in holders:
		var on: bool = n == number or (number not in NO_WAY_SEEN and not n in ONLY_NEAR and not n in STANDS_IN.get(number, []))
		for h in holders[n]: if is_instance_valid(h): h.visible = on

func _ready() -> void:
	super()
	_show_rooms()

func _went_over(_from: int) -> void:
	_show_rooms()
	if number == 647: _show_bowls()        # the bowls of a chamber go out when its riddle is solved
var way_on: Array = []
var then_do := Callable()             # what happens when the talk is over
var puffs: Array = []

func _init() -> void:
	fighters.merge({6: "orc", 62: "slime", 41: "monsters/Skeleton_White.glb", 36: "monsters/Mummy_Green.glb", 29: "monsters/Knight_Teal.glb", 30: "monsters/Knight_White.glb"}, true)
	fighters.merge({38: "monsters/Unicorn_Blue.glb", 139: "monsters/Golem_Green.glb"}, true)
	forms.merge({135: "kerker_things/Fireball", 113: "thieves_things/Platform_Plank", 17: "massan_household/Vase"}, true)      # one cell wide as drawn; Platform_Wood is two (81 82, user 2026-12-30)
	key_door = "kerker_things/Gate_Locked.glb"      # only 38 > 37 has one
	PEOPLE[128] = ["game/near/castle_folk/Moralis.glb", 32]

const DUNGEON := [34, 35, 36, 37, 93, 104, 105, 106, 107, 108, 109, 110, 640, 646, 647, 648, 649, 650, 651, 652, 653, 654, 655, 656, 657, 658, 659]      # the rest of this area is the castle of Mercator: Friday shows no way there
func _marks_the_way() -> bool: return number in DUNGEON

const CLIMB := {92: 81, 82: 49}          # the boards rise through the hole of the room above (RoomClimb)
var to_lift := false
func _lift_board() -> Dictionary:
	for d in things: if d.type == 113: return d
	return {}

func _run(d: Dictionary) -> void:          # a board that comes down waits above his head
	if d.get("type", 0) == 113 and d.pc < d.prog.size() and str(d.prog[d.pc][0]).begins_with("MoveDown") and pos.z < d.pos.z - 1.0 and pos.z + 36.0 > d.pos.z and absf(pos.x - d.pos.x) < d.half + 7.0 and absf(pos.y - d.pos.y) < d.half + 7.0: return
	if number == 40 and d.get("type", 0) == 85 and temp.has("1.0") and d.left > 0.0: d.left += TEMPO * 0.28      # the gate stays open for 750 passes: at our jumps the way up over all the steps would only just fail
	if number == 647 and d.get("type", 0) == 53 and held and d.pc < d.prog.size() and d.prog[d.pc][0] == "MoveNoClip" and d.pos == d.home and not _rides(d):      # the ferry waits until he is on it: it left while he still came (he walks slower here than there) and he fell into the lake (user 2026-12-27)
		if way_on.is_empty() and walk_to == Vector2.INF:
			pos = Vector3(d.pos.x, d.pos.y, d.pos.z + d.tall)
			prev_pos = pos
			vel = Vector2.ZERO
			grounded = true
		return
	super(d)

var floor_board: Node3D
func _board_waits() -> void:              # 82
	if number != 82 or not is_instance_valid(floor_board) or not slot.has(0): return
	var d: Dictionary = slot[0]
	if not d.on:
		d.pos.z = 0.0
		d.prev = d.pos
	floor_board.visible = d.show < 0.9
func _update_lift() -> void:
	_board_waits()
	if not CLIMB.has(number) or leaving != "" or not grounded: return
	var d := _lift_board()
	if d.is_empty() or not d.on or not _rides(d) or pos.z < 78.0: return
	to_lift = true
	to_dun = CLIMB[number]
	_leave(Areas.scene(to_dun), Vector2.ZERO)
	walk_left = 0

# room -> [the room below, how much lower its zero lies, the hole (x0, y0, x1, y1), height of the floor it is cut in]
const UNDER := {104: [90, -80.0, [192, 224, 320, 304], 16.0], 105: [104, -144.0, [240, 224, 320, 288], 32.0]}
func _floor_below(u: Array) -> void:      # as room.gd _build_below: drawn only where the eye reaches it through the hole
	var sh := Shader.new()
	sh.code = load("res://room.gd").get_script_constant_map().BELOW
	var files := []
	for k in ["Floor", "WallN", "WallW"]: files.append(["dungeon_rooms/Dun%d_%s.glb" % [u[0], k], 0.0, 0.0, 0.0, 0.0, 1.0])
	var d = JSON.parse_string(FileAccess.get_file_as_string(assets_base.path_join("rooms/dun%d.json" % u[0])))
	if d is Dictionary: files.append_array(d.get("props", []))
	var a := _at(u[2][0], u[2][1], u[3]) / CELL
	var b := _at(u[2][2], u[2][3], u[3]) / CELL
	for q in files:
		var m := _model(assets_base, {"file": q[0]})
		if m == null: continue
		world.add_child(m)
		m.position = _at(q[1], q[2], q[3] + u[1])
		m.rotation_degrees.y = q[4]
		m.scale = Vector3.ONE * (q[5] if q.size() > 5 else 1.0)
		for g in _meshes(m):
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			for i in g.mesh.get_surface_count():
				var old: Material = g.get_active_material(i)
				var sm := ShaderMaterial.new()
				sm.shader = sh
				sm.set_shader_parameter("hole", Vector4(a.x, a.z, b.x, b.z))
				sm.set_shader_parameter("top", a.y)
				if old is BaseMaterial3D:
					sm.set_shader_parameter("tint", old.albedo_color)
					if old.albedo_texture: sm.set_shader_parameter("pic", old.albedo_texture)
				g.set_surface_override_material(i, sm)

func _build_training() -> Array:
	for b in data.get("bowls", []):       # they go out when the riddle of the chamber is solved (CSA_007B)
		var pair := []
		for file in ["Bowl_Fire", "Bowl_Cold"]:
			var n := _model(assets_base, {"file": "kerker_things/%s.glb" % file})
			if n == null: continue
			n.position = _at(b[0], b[1], b[2])
			world.add_child(n)
			pair.append(n)
		if pair.size() == 2: bowls.append(pair)
	_show_bowls()
	var there := world.get_children()
	var items := super()
	if data.has("lift"):                  # 64 79 84: walls and floor of a castle room begin at its main floor
		for n in world.get_children(): if not n in there: n.position.y += float(data.lift)
		for w in walls.values(): w.at.y += float(data.lift) / CELL
	if UNDER.has(number): _floor_below(UNDER[number])
	if number == 82:                      # the board lies in the floor before the riddle is solved, as drawn; it is the lift itself, which then rises from there (user 2026-12-30)
		floor_board = _model(assets_base, {"file": "thieves_things/Platform_Plank.glb"})
		if floor_board != null:
			world.add_child(floor_board)
			floor_board.position = _at(264.0, 248.0, 0.3)
	if TOWER.has(number):                 # the court far below: room 32 as it is walked on, at the same place of the map
		var d = JSON.parse_string(FileAccess.get_file_as_string(_out_path(32)))
		if d is Dictionary:
			items.append({"file": "outdoor_ground/Out%d.glb" % int(d.ground_of), "at": Vector2.ZERO, "low": TOWER[number], "yaw": 0.0, "size": 1.0})
			for i in d.items: items.append({"file": i[0], "at": Vector2(i[1], i[2]), "low": float(i[3]) + TOWER[number], "yaw": float(i[4]), "size": float(i[5]), "shade": false})
	for h in data.get("hung", []):        # candles, windows, pictures: they fade with their wall
		var n := _model(assets_base, {"file": h[0]})
		if n == null:
			print("kerker: %s is missing" % h[0])
			continue
		n.position = _at(h[2], h[3], h[4])
		n.rotation.y = deg_to_rad(h[5])
		if h[6] is Array: n.scale = Vector3(h[6][0], h[6][1], h[6][2])
		else: n.scale = Vector3.ONE * h[6]
		world.add_child(n)
		if walls.has(h[1]): walls[h[1]].parts.append_array(_meshes(n))
	if TOWER.has(number): _forest(TOWER[number])
	return items

func _forest(low: float) -> void:         # woods round the castle as far as he can see
	var g := MeshInstance3D.new()
	var q := PlaneMesh.new()
	q.size = Vector2(5200, 5200)
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.11, 0.30, 0.17)
	m.roughness = 1.0
	q.material = m
	g.mesh = q
	g.position = _at(370, 220, low - 40.0)
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	world.add_child(g)
	var pine := _model(assets_base, {"file": "kerker_things/Far_Pine.glb"})
	if pine == null: return
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var spots: Array[Transform3D] = []
	for a in range(-46, 47):
		for b in range(-46, 47):
			var x := 370.0 + a * 40.0 + rng.randf_range(-14, 14)
			var y := 330.0 + b * 40.0 + rng.randf_range(-14, 14)
			if x > 40.0 and x < 900.0 and y > -120.0 and y < 900.0 or Vector2(x - 370, y - 330).length() > 1850.0: continue
			spots.append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU) * Basis.from_scale(Vector3.ONE * rng.randf_range(0.85, 1.35)), _at(x, y, low - 40.0)))
	for part in _meshes(pine):
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = part.mesh
		mm.instance_count = spots.size()
		for i in spots.size(): mm.set_instance_transform(i, spots[i])
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		world.add_child(mi)
	pine.queue_free()

# ---- the ladder between 93 and 106: climb.gd, over the edge of the picture into the next room (as in the thieves' hideout) ------------------
var to_rail := ""
var ladder_node: Node3D
func _read_room() -> void:
	super()
	if number == 106:                     # the cell of the ladder in the hole
		floor_kind[Vector2i(21, 23)] = 7
		cells[Vector2i(21, 23)] = [-72.0, false]
	_hang_ladder.call_deferred()

func _made(l: Dictionary) -> Array: return [3.0, 2.4, 6.8, fposmod(float(l.top) - 212.0 - float(l.low) + 1.0, 5.0) - 1.0]      # Ladder_Tower: its rungs begin 212 below the top
func _hang_ladder() -> void:
	ladders = []
	for l in data.get("ladders", []):
		if l.flag != "" and not _flag(l.flag): continue
		ladders.append({"x": float(l.x), "y": float(l.y), "dir": [int(l.dx), 0], "low": float(l.low), "top": float(l.top), "up": int(l.up), "down": int(l.down)})
		if ladder_node != null: continue
		ladder_node = _model(assets_base, {"file": "kerker_things/Ladder_Tower.glb"})
		if ladder_node == null: continue
		world.add_child(ladder_node)
		ladder_node.position = _at(float(l.x), float(l.y), float(l.top) - 216.0)
		ladder_node.rotation.y = PI / 2
		if number == 93: walls.W.parts.append_array(_meshes(ladder_node))

func _climbing(d: Vector2, jump: bool) -> bool:
	if leaving != "" and not rail.is_empty(): return _climb_away()
	var r := super(d, jump)
	if r and climb_way == "climb" and not rail.is_empty() and leaving == "":
		var push := d.dot(Vector2(rail.dir[0], rail.dir[1]))
		if int(rail.get("up", -1)) >= 0 and pos.z > rail.top - 40.0 and push > 0.3: _next_rail("up", int(rail.up))
		elif int(rail.get("down", -1)) >= 0 and pos.z < rail.low + 24.0 and push < -0.3: _next_rail("down", int(rail.down))
	return r

func _next_rail(way: String, to: int) -> void:
	to_rail = way
	to_dun = to
	_leave(Areas.scene(to), Vector2.ZERO)
	walk_left = 0

func _exits() -> void:
	if not rail.is_empty(): return
	if number in [81, 49] and not _lift_board().is_empty() and _rides(_lift_board()): return      # the board below the floor carries him, he does not fall
	super()

func _pack() -> Dictionary:
	var j := super()
	j.erase("rail")
	j.erase("lift")
	if to_lift: j.lift = true
	if number in [84, 79, 64]: j.from = "room%d" % int(data.base)
	if to_rail != "": j.rail = to_rail
	return j

func _strike_armour() -> void:            # 93: 'slash the armour, again and again' (combat.asm, near HandleAttack_CheckEnemyHitC $015D24: a stroke at something that cannot be hurt sets 40.3)
	if number != 93 or stroke_cut == "" or not _flag("32.6") or _flag("40.2") or _flag("40.3") or stroke_f < 6.0: return
	var to := Vector2(344 - pos.x, 296 - pos.y)
	if to.length() > 40.0 or to.normalized().dot(Vector2(sin(facing), cos(facing))) < 0.5: return
	_play("clang")                        # steel on steel, SND_SwordHit $52 as there (user 2026-12-30: the sound was that of a hit enemy)
	_set_flag("40.3")

func _arrive_here() -> void:
	if journey.has("rail"):
		_hang_ladder()
		if not ladders.is_empty():
			var l: Dictionary = ladders[0]
			_arrive(_ladder_spot(l, STAND), Vector2(l.dir[0], l.dir[1]), 0)
			pos.z = l.low + 40.0 if journey.rail == "up" else l.top - 50.0
			prev_pos = pos
			_grip(l, "climb")
			return
	if journey.has("lift") and not _lift_board().is_empty():      # on the board, from the room below
		var d := _lift_board()
		_arrive(Vector2(d.pos.x, d.pos.y), Vector2(0, 1), 0)
		d.pos.z = -44.0
		d.pc = 2                              # on its way up: MoveUpRelative 48, then again from the start
		d.left = 44.0
		pos.z = d.pos.z + d.tall
		prev_pos = pos
		return
	super()
	if number == 93 and str(journey.get("from", "")) == "room83":      # up the steps and out of the hatch
		pos = Vector3(416, 336, 16)
		prev_pos = pos
		walk_left = 10

func _solved() -> bool:
	return str(data.get("riddle", "")) != "" and _flag(data.riddle)

func _show_bowls() -> void:
	for p in bowls:
		p[0].visible = not _solved()
		p[1].visible = _solved()

# ---- light: the olive stone stays olive, the cobbles neutral ------------------------------------------------------------------------------
func _build_environment() -> void:
	super()
	var we: WorldEnvironment = find_children("*", "WorldEnvironment", true, false).back()
	we.environment.ambient_light_color = Color(0.78, 0.76, 0.72)
	we.environment.ambient_light_energy = 0.36
	var sun: DirectionalLight3D = find_children("*", "DirectionalLight3D", true, false).back()
	sun.light_color = Color(1.0, 0.95, 0.86)
	sun.light_energy = 0.80
	if TOWER.has(number):                 # outside, high above everything
		var env := we.environment
		env.background_color = Color(0.50, 0.68, 0.90)
		env.ambient_light_color = Color(0.80, 0.88, 1.0)
		env.ambient_light_energy = 0.55
		env.fog_enabled = true
		env.fog_light_color = Color(0.62, 0.76, 0.92)
		env.fog_density = 0.0016
		sun.light_energy = 1.35
		sun.light_color = Color(1.0, 0.96, 0.88)
		sun.directional_shadow_max_distance = 90.0

func _music_piece() -> String:
	return _piece_of(int(data.get("music", 1)))

# ---- who and what is there ------------------------------------------------------------------------------------------------------
func _solved_all() -> bool:
	return range(8).all(func(k): return _flag("21.%d" % k))

func _spawn_foes(base: String) -> void:
	if number == 50: fighters[35] = "monsters/Mummy_White.glb"      # the same figure is the ferryman of 647
	super(base)
	if texts.has("06DF"): texts["06DF"].t = texts["06DF"].t.replace("{Item}", "Sun Stone")
	if number == 84 and _flag("32.6") and slot.has(0): talk_table[2] = {"lines": ["06E0"]}
	if number == 38:                      # the door of bars to the stairs stands in the inner wall
		for d in things:
			if int(d.i) < 100: continue
			d.pos.x = 302.0
			d.prev = d.pos
			d.home = d.pos
	if number in [647, 649] and bar_gates.is_empty(): _hang_gates(base)
	if number == 647:                     # CustomRoomActions1 $019B62: the ferryman comes when all eight riddles are solved; which of the two landing stages depends on where he comes from
		talk_table[8] = {"lines": ["0670", "0671"], "yes": ["0673"], "no": ["0672"], "act": [129]}
		var far: bool = str(journey.get("from", "")) == "dun649" or float(OS.get_environment("LANDSTALKER_GODOT_START").get_slice(",", 0)) >= 21.0
		if _solved_all(): _set_flag("22.3")
		for i in ([0, 1] if far else [2, 3] if not _flag("20.6") else [1]) if _solved_all() else [1]:
			if slot.has(i):
				var q: Dictionary = slot[i]
				_vanish(q, true)
				if q.kind == "thing" and q.has("node"): q.node.visible = false
				slot.erase(i)
	if number == 650 and not _flag("7.3"):
		var e: Dictionary = data.exits.filter(func(q): return int(q.to) == 651)[0]
		_add_thing(base, {"i": 90, "type": 103, "x": e.at[0], "y": box[1] - 16.0, "z": e.z, "dir": 0, "speed": 0, "half": 16, "tall": 56, "foe": false, "lift": false, "fly": true, "hidden": false, "prog": [["Pause", 0]]})
		slot[90].shift = Vector3(0, 8, 0)      # it is seen where it was; what stops him ends at the wall: the ball of fire comes only when he stands in the row of cells before the gate, and of that .8 units were left (user 2026-12-27)
	if number == 91 and not _flag("12.2"):      # bars in the way to 92 until the two knights are beaten
		_add_thing(base, {"i": 90, "type": 103, "x": box[0] - 8.0, "y": 248.0, "z": 0.0, "dir": 3, "speed": 0, "half": 16, "tall": 56, "foe": false, "lift": false, "fly": true, "hidden": false, "prog": [["Pause", 0]]})
	if number == 44 and not _flag("32.7"):      # nobody knows of this way until Moralis comes through it
		_add_thing(base, {"i": 90, "type": 103, "x": 56.0, "y": box[1] - 8.0, "z": 0.0, "dir": 0, "speed": 0, "half": 16, "tall": 56, "foe": false, "lift": false, "fly": true, "hidden": false, "prog": [["Pause", 0]]})
	if number == 651 and _flag("20.6") and slot.has(1): _settle(slot[1])      # the chest stands where it fell

func _to_stone(_d: Dictionary) -> void:
	pass

# People stand and walk on the ground here too, as in the original (measured in the running game: Dexter comes down the steps of 650 to the floor and runs burning through the room; here he stayed 32 up in the air and stuck at the
# gate; the mummy stood 8 above its raft, user 2026-12-27)
func _add_person(base: String, e: Dictionary) -> void:
	super(base, e)
	if not slot.has(int(e.i)) or slot[int(e.i)].kind != "person" or e.get("fly", false): return
	slot[int(e.i)].grav = true
	slot[int(e.i)].foot = true

func _add_thing(base: String, e: Dictionary) -> void:
	super(base, e)
	if int(e.type) == 17 and slot.has(int(e.i)): slot[int(e.i)].grav = true
	if e.lift and slot.has(int(e.i)): slot[int(e.i)].lift = true      # here he also lifts the ball (659) and the switch (658)

func _add_chest(d: Dictionary, content: int, nr: int) -> void:
	super(d, content, nr)
	if number == 657 and journey.get("chests", {}).get(chests[-1].key, "") == "":      # 187 .. 190: empty, but shut: whoever opens one has lost (the ones of the thieves stand open)
		chests[-1].box.state = "closed"
		chests[-1].box._lid(0.0)

func _fly_on(d: Dictionary) -> void:      # what he throws hits like a stroke of the sword (659: 'with a boulder in her hands')
	super(d)
	if d.act not in ["flies", ""]: return      # burst on a wall
	if d.has("hits_n") and d.hits_n == d.fall - 1:
		d.hits_n = d.fall
		return
	for f in foes:
		if _out(f) or f.get("waits", false) or f.get("calm", false) or absf(f.pos.x - d.pos.x) > d.half + 10.0 or absf(f.pos.y - d.pos.y) > d.half + 10.0 or f.pos.z > d.pos.z + d.tall or f.pos.z + 34.0 < d.pos.z: continue
		d.hits_n = d.fall
		f.health -= _stroke_power(f)
		f.since = 0
		var away: Vector2 = d.way.normalized() if d.way != Vector2.ZERO else Vector2(f.pos.x - d.pos.x, f.pos.y - d.pos.y).normalized()
		f.push = away * 14.0
		f.face = atan2(-away.x, -away.y)
		_play("foe_hit")
		if testing: print("kerker: thrown thing hits %d, health left %d" % [f.i, f.health])
		if f.health <= 0: _fell(f)
		else: _act(f, "Hit")
		_struck_look(f)
		_hits_wall(d)
		d.way = Vector2.ZERO
		return

# What the words of a riddle speak of, as there: the original gives the figures of a room their colours by the palette line of their record, not by their type.  655: the second slime is not blue but red (Nigel's
# line), the third yellow; 652: 'Dirk the Dark' has bones of dark brown (the line of the room), the other three are white (user 2026-12-27)
func _riddle_colours(d: Dictionary) -> void:
	if number == 655 and d.type in [61, 62] and d.get("seen") != null:
		var c: Array = {61: [Color("e8503c"), Color("8c1818")], 62: [Color("f0cc3c"), Color("a06810")]}[d.type]
		var mats: Array = [(d.seen as MeshInstance3D).get_surface_override_material(0)]
		if d.get("pop") != null: for m in d.pop.find_children("*", "GeometryInstance3D", true, false): mats.append(m.material_override)
		for m in mats:
			if m is ShaderMaterial:
				m.set_shader_parameter("light", c[0])
				m.set_shader_parameter("dark", c[1])
	if number == 652 and int(d.i) == 0:
		for m: MeshInstance3D in d.node.find_children("*", "MeshInstance3D", true, false):
			if m.mesh == null: continue
			for i in m.mesh.get_surface_count():
				var own: Material = m.mesh.surface_get_material(i)
				if not own is BaseMaterial3D or own.resource_name.begins_with("Weapon"): continue
				var dark := own.duplicate() as BaseMaterial3D
				dark.albedo_color = Color(0.24, 0.15, 0.10)
				m.set_surface_override_material(i, dark)

# ---- the gates of the chambers (647): shut as drawn there, each swings open when he walks up to it and falls shut behind him (user 2026-12-27: all doors stood open, and behind three of them one saw a wall) ----
const NO_WAY_SEEN := [657, 658, 659]      # their doors lie in the lower terrace: the stone of it stood in the opening, here it is dark
var bar_gates: Array = []                 # [node, place in the picture, how far open 0 .. 1, does it open]
func _hang_gates(base: String) -> void:
	for e in data.exits:
		if e.side != "W" or int(e.to) in [646, 647, 649]: continue
		var n := _model(base, {"file": "kerker_things/Gate_Crypt.glb"})
		if n == null: return
		world.add_child(n)
		var line: float = 160.0 if number == 649 else 192.0 if int(e.to) in NO_WAY_SEEN else 112.0
		var y: float = floorf(float(e.at[1]) / 16.0) * 16.0
		n.position = _at(line + (0.9 if int(e.to) in NO_WAY_SEEN else -2.5), y + 1.0, float(e.z))
		n.rotation.y = -PI / 2
		bar_gates.append([n, _at(line, y + 8.0, float(e.z)), 0.0, false])
		if int(e.to) in NO_WAY_SEEN:
			var q := MeshInstance3D.new()
			q.mesh = QuadMesh.new()
			q.mesh.size = Vector2(14.0, 40.0)
			var m := StandardMaterial3D.new()
			m.albedo_color = Color(0.01, 0.01, 0.012)
			m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			q.material_override = m
			q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			world.add_child(q)
			q.position = _at(line - 0.6, y + 8.0, float(e.z) + 20.0)
			q.rotation.y = PI / 2

func _swing_gates() -> void:
	if bar_gates.is_empty(): return
	var him := _at(pos.x, pos.y, pos.z)
	for g in bar_gates:
		if not is_instance_valid(g[0]): continue
		var to: Vector3 = g[1] - him
		var beside := absf(to.z)
		var before := -to.x                   # so far before the gate, minus = behind it
		var near := absf(to.y) < 24.0 and beside < 13.0 and absf(before) < 34.0
		var opens: bool = near and (g[3] or before < 10.0 or vel.x < -0.4 or walk_left > 0)
		if opens and not g[3] and g[2] < 0.3 and leaving == "": _play("gate")
		g[3] = opens
		g[0].visible = number in [647, 649] or before < 30.0 and beside < 40.0 and absf(to.y) < 24.0 and before > -400.0      # from inside a chamber the wall they hang in is cut away: only its own
		g[2] = move_toward(g[2], 1.0 if opens else 0.0, 0.07)
		g[0].rotation.y = -PI / 2 - 1.42 * smoothstep(0.0, 1.0, g[2])

# 648 (Whodini): the way goes THROUGH the wall behind the tablet: it never goes away wholly before the lens, else nobody understands the riddle (user 2026-12-27)
func _least_seen(w: Dictionary) -> float:
	var those: Dictionary = walls if number == 648 else rooms_here[648].walls if rooms_here.has(648) else {}
	return 0.55 if those.has("W") and is_same(those.W, w) else super(w)

func _add_fighter(base: String, e: Dictionary) -> void:
	super(base, e)
	if foes.is_empty() or foes[-1].get("i", -1) != int(e.i): return
	var d: Dictionary = foes[-1]
	d.merge({"tall": 34.0, "foe": false})      # acts.gd asks for them when he walks in a scene
	if LOOKS.has(d.type): d.look = LOOKS[d.type]
	_riddle_colours(d)
	if d.type == 139:                     # 49: one of the four golems of stone can be broken, that opens the gate
		d.rooted = true
		d.chase = false
		d.look = {"pace": 0.0, "from": 0.0, "high": 0.0, "notice": 0.0}
	if not e.foe and e.prog.any(func(c): return c[0] == "MakeHostile"):      # he waits for his scene, up under the ceiling or far away
		d.script = e.prog.duplicate()
		d.pc = 0
		d.calm = true
		d.waits = true
		d.rooted = false
		d.drop = 0.0
		d.grav = not e.fly
		d.veiled = e.prog[0][0] == "MakeInvisible"

func _move_foe(d: Dictionary, to: Vector2) -> void:
	if not d.get("waits", false):
		super(d, to)
		return
	d.prev = d.pos
	_run(d)
	var went := Vector2(d.pos.x - d.prev.x, d.pos.y - d.prev.y).length()      # he walks while his program moves him, he glided (90 104 105, user 2026-12-30); a leap to the place he comes from is no step
	if d.has("script") and not (d.act == "Attack" and d.f < d.long.get("Attack", 0.0)):
		if went > 0.05 and went < 12.0:
			d.act = "Walk"
			d.walk_f += went / 0.42
		elif d.act in ["Walk", "Attack"]: d.act = "Stand"
	if d.has("script") and d.pc < d.script.size() and d.script[d.pc][0] == "MoveTimed" and d.pos == d.prev and d.left > 0.0:      # against a wall the clock runs on (EB_MoveTimed)
		d.left -= TEMPO
		if d.left <= 0.0:
			d.pc += 1
			d.left = -1.0
	var g = _cell_top(d.pos.x, d.pos.y)
	if d.has("script"):
		g = _under(d, d.pos)
		if d.get("grav", false) and g > -80.0 and d.pos.z > g:
			d.fall_n += 1
			d.pos.z = maxf(g, d.pos.z - FALL_DOWN[mini(d.fall_n, FALL_DOWN.size() - 1)])
		d.f += 1.0
		return
	d.script = []                           # now he fights
	d.waits = false
	d.calm = false
	d.chase = true
	d.veiled = false
	d.node.visible = true                 # he hung unseen under the ceiling and stayed unseen while he fought (655, user 2026-12-27)
	d.floor = g if g != null else d.floor
	d.home = Vector3(d.pos.x, d.pos.y, 0)
	d.drop = maxf(0.0, d.pos.z - d.floor)
	d.fall_n = 0
	print("kerker: %d (type %d) fights" % [d.i, d.type])

func _show_foe(d: Dictionary, now: float) -> void:
	super(d, now)
	if d.get("waits", false): d.node.visible = not d.veiled and d.pos.z < float(data.box[4]) + 20.0 and Rect2(box[0] - 26.0, box[1] - 26.0, box[2] - box[0] + 52.0, box[3] - box[1] + 52.0).has_point(Vector2(d.pos.x, d.pos.y))      # outside the walls nobody is seen

func _draw_foe(d: Dictionary, p: Vector3) -> void:
	super(d, p)
	if d.get("aside", false):
		d.node.position = _at(p.x + EVIL.x, p.y + EVIL.y, p.z)
		if not d.has("shade"):                # 'aside the shadow': its shadow lies where it really is
			d.shade = Decal.new()
			d.shade.size = Vector3(1.9, 1.2, 1.9)
			var g := GradientTexture2D.new()
			g.gradient = Gradient.new()
			g.gradient.set_color(0, Color(0, 0, 0, 0.85))
			g.gradient.set_color(1, Color(0, 0, 0, 0.0))
			g.fill = GradientTexture2D.FILL_RADIAL
			g.fill_from = Vector2(0.5, 0.5)
			g.fill_to = Vector2(1.0, 0.5)
			d.shade.texture_albedo = g
			world.add_child(d.shade)
		d.shade.position = _at(p.x, p.y, p.z)
		d.shade.visible = not _out(d)

func _pending() -> bool:                  # somebody still hangs under the ceiling though his moment has come
	return foes.any(func(f): return f.get("waits", false) and (temp.has("1.0") or f.get("grav", false)))
func _beaten(i: int) -> bool: return slot.has(i) and slot[i].has("health") and not slot[i].get("waits", false) and _out(slot[i])
func _fights(i: int) -> bool: return slot.has(i) and slot[i].has("health") and not slot[i].get("waits", false) and not _out(slot[i])

# ---- the conditions of the riddles (TA_30 .. TA_4E, TA_65, TA_66 of triggeractions.asm) ----------------------------------------------
func _condition(n: int, d: Dictionary) -> bool:
	var c := Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))
	var in_: bool = walk_left == 0 and leaving == "" and talk_mode == ""
	match n:
		1: if d.get("ghost", false): return _on_ghost(d)      # an unseen block
		30: if d.get("ghost", false): return not _on_ghost(d)
		72: return way_on.is_empty() and walk_to == Vector2.INF and talk_mode == ""
		73: return in_ and c.x == 19                                                          # 81: Kayla sees him
		79: return in_ and c.y == 5 and grounded and _flag("19.2")      # 44: Moralis comes out of the wall only once he was freed in 42; the original does not ask, he greeted Nigel as an old friend and still sat in 42 (user 2026-12-30: yes)
		74: return in_ and c.y == 5 and grounded                                          # 43, 44: in the middle of the cell
		75: return c.x >= 16 and c.y <= 13 and pos.z > 90.0                                   # 90: on the gallery
		95: return [0, 1, 2, 3].all(func(k): return temp.has("1.%d" % k))                      # 82: all four corners
		2: return _alive() == 0 and not _pending()
		6: return not _on_top(d)
		48: return _beaten(0) and _fights(1) and _fights(2)                                  # 655 white, then blue, then brown
		49: return _beaten(1) and _fights(2)
		50: return _beaten(2)
		51: return jump_i >= 0 or not grounded or stroke_cut != "" or hurt_f >= 0.0           # 654: not a sound
		52: return c == Vector2i(16, 8)                                                       # 653: the end of the stairs nobody sees
		53: return stroke_cut != ""                                                           # 659: without the sword
		54:                                                                                     # 658: beside a light
			if _flag("21.4"): return false
			if c in [Vector2i(7, 11), Vector2i(8, 10), Vector2i(7, 9), Vector2i(7, 7), Vector2i(8, 6), Vector2i(7, 5)]:
				_set_flag("21.4")
				return false
			return true
		55: return chests.any(func(q): return q.box.state != "closed")                         # 657: he has opened one
		56:                                                                                     # 652: who lives by the sword
			if not (_beaten(0) and _fights(1) and _fights(2) and _fights(3)): return false
			for i in [1, 2, 3]: _gone_foe(slot[i])
			return true
		57: return c == Vector2i(27, 49) and absf(pos.z - 24.0) < 1.5 and grounded and in_      # 647: on the raft at the far bank
		58: return _bag("armlet") > 0
		76: return in_ and c.y == 19
		77: return in_ and c.y == 17
		78: return in_ and c.x >= 6 and c.y == 3
		101: return in_ and c.x == 7 and c.y in [7, 8, 9]
		102: return in_ and c.y == 4 and c.x in [9, 10]
	return super(n, d)

func _press(d: Dictionary, on: bool) -> void:
	if d.has("pressed"): super(d, on)

func _on_ghost(d: Dictionary) -> bool:
	var c := Vector2i(floori(d.pos.x / 16.0), floori(d.pos.y / 16.0))
	if c == Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0)) and absf(pos.z - d.pos.z - 16.0) < 2.0 and grounded: return true
	return things.any(func(o): return o.lift and o.act == "" and absf(o.pos.x - d.pos.x) < 14.0 and absf(o.pos.y - d.pos.y) < 14.0 and absf(o.pos.z - d.pos.z - 16.0) < 1.5)

func _gone_foe(f: Dictionary) -> void:    # he dissolves without a fight
	_puff(f.pos)
	if f.get("kind", "") == "slime" or not f.has("cloud"):
		_fell(f)
		return
	f.act = "Gone"
	f.f = 0.0
	f.node.visible = false
	npcs.erase(f)

func _puff(p: Vector3) -> void:
	var c := Cloud.new()
	world.add_child(c)
	c.start(Vector3(p.x - ORIGIN.x, FLOOR + p.z, p.y - ORIGIN.y), dice)
	puffs.append(c)

func _decay(d: Dictionary) -> void:        # comes or goes in a cloud of dust
	if d.get("waits", false) or d.kind == "person":
		if d.get("veiled", true) and (d.kind != "person" or not d.node.visible):
			d.veiled = false
			d.node.visible = true
		_puff(d.pos)
		_play("magic" if sfx.has("magic") else "secret")
		return
	super(d)

func _vanish(d: Dictionary, at_once := false) -> void:
	super(d, at_once)
	if d.kind == "person": slot.erase(d.i)

# ---- tablets and what their words start -------------------------------------------------------------------------------------------
func _sign_nr() -> int:
	var k: int = floor_kind.get(Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0)), 0)
	return (k - 1) & 3 if k >= 0x11 and k <= 0x18 else int(SIGNS.get(k, -1))

func _sign_ahead() -> bool:
	var k: int = floor_kind.get(Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0)), 0)
	if not grounded or _sign_nr() < 0 or not talk_table.has(_sign_nr()): return false
	return sin(facing) < -0.6 if k > 0x14 else cos(facing) < -0.6

func _person_ahead() -> bool:
	if number == 84 and not _flag("32.6"): return _sign_ahead() or _arthur_waits(34.0)      # he is in no list of speakers: X only drew the sword before him, the scene never came (user 2026-12-30)
	return super()

func _arthur_waits(near: float) -> bool:      # 84: the knight is beaten, Arthur has something to say
	return number == 84 and not _flag("32.6") and _alive() == 0 and not _pending() and slot.has(0) and slot[0].pc >= 12 and Vector2(slot[0].pos.x - pos.x, slot[0].pos.y - pos.y).length() < near

var arthur_n := 0
func _arthur_speaks() -> void:            # and he begins by himself as soon as Nigel stands near him in peace
	if number != 84: return
	arthur_n = arthur_n + 1 if _arthur_waits(44.0) and grounded and talk_mode == "" and leaving == "" and walk_left == 0 and not held and not _swinging() else 0
	if arthur_n == 30: _scene(181, slot[0])

func _try_talk() -> void:
	if number == 42 and slot.has(0) and not _flag("19.2") and _chest_ahead().is_empty() and Vector2(slot[0].pos.x - pos.x, slot[0].pos.y - pos.y).length() < 30.0:
		_scene(165, slot[0])
		return
	if number == 84 and not _flag("32.6") and not _sign_ahead():
		if _arthur_waits(34.0): _scene(181, slot[0])
		return
	if _sign_ahead() and carry_act == "":
		_say_lines([], {}, Callable(), talk_table[_sign_nr()])
		return
	super()

func _say_lines(lines: Array, d: Dictionary, then := Callable(), more := {}) -> void:
	talk_npc = d if not d.get("ghost", false) and d.get("kind", "") == "person" else {}
	if not talk_npc.is_empty(): talk_npc.talking = true
	talk_entry = more.duplicate()
	if not lines.is_empty(): talk_entry.lines = lines
	talk_queue = talk_entry.lines.duplicate()
	talk_asked = false
	then_do = then
	_next_message()

func _next_message() -> void:
	var said := talk_entry
	super()
	if talk_mode != "": return
	if then_do.is_valid():
		var f := then_do
		then_do = Callable()
		f.call()
	for a in said.get("act", []): _after(int(a))

func _after(a: int) -> void:              # CSA_0079 .. CSA_0081, CSA_00CC, CSA_00E6: the words of the tablet have been read
	var solved := {122: "21.0", 124: "21.1", 125: "21.3", 126: "21.4", 127: "21.5", 128: "21.6", 204: "21.7", 230: "7.3"}
	print("kerker: words with action %d" % a)
	match a:
		121: _put_flag(1, 0, true)
		122, 124, 125, 128, 204: if not _flag(solved[a]): _put_flag(1, 0, true)
		126, 127: if not _flag(solved[a]): _put_flag(1, 1, true)
		230: if not _flag("7.3"): _put_flag(1, 2, true)
		129: if talk_yes: _put_flag(1, 0, true)

func _speaker(id: String) -> String:
	for who in WHO:
		if id in WHO[who]: return who + ": "
	return super(id)

func _set_flag(k: String) -> void:
	super(k)
	_show_bowls()

# ---- the scenes --------------------------------------------------------------------------------------------------------------------
func _scene(n: int, d: Dictionary) -> void:
	print("kerker: scene %d in room %d" % [n, number])
	match n:
		120: _say_lines(["0669", "066A"], d, func(): if not talk_yes: journey.flags.erase("22.2"), {"yes": ["066B", "066C", "066D", "066E"], "no": ["066F"]})
		123:                                  # the fires go out: solved
			_show_bowls()
			_play("secret")
		130: _say_lines(["0674"], d)
		170, 172: _say_lines(["06CA"], d)    # the knights of the dungeon
		171: _play("door")                    # the door behind him flies open
		131:
			var own: bool = _bag("armlet") > 0
			_say_lines(["0675", "0676"] if own else ["067A", "067B"], d, func():
				if talk_yes: _put_flag(1, 0, true)
				else:
					held = false
					_puff(d.pos)
					_vanish(d), {"yes": ["0678"], "no": ["0677"]} if own else {"yes": ["067D"], "no": ["067C"]})
		132: _say_lines(["0679"] if _bag("armlet") > 0 else ["067E"], d)
		133:
			for i in [0, 1]: if slot.has(i) and not _out(slot[i]): _gone_foe(slot[i])
		173: _say_lines(["06CB", "06CC", "06CD", "06CE", "06CF"], d)      # Zak and the princess (108)
		174: _say_lines(["06D0", "06D1"], d)
		175: _say_lines(["06D2"], d)
		176: _play("door")
		177: _say_lines(["06D3"], d)
		178:                                  # on the tower (35): one step and she falls; then he carries her off through the air (CSA_00B2)
			d.prog = [["WaitFlagSet", 1, 6], ["ResetPlayback"], ["SetFlag", 32, 5], ["HideSprite"]]
			d.pc = 0
			d.left = -1.0
			for i in [0, 1]: if slot.has(i): slot[i].merge({"grav": false, "foot": false}, true)      # they fly
			cam_scene = Vector2(62, -20)
			cam_near = 30.0
			_say_lines(["06D4", "06D5"], d, func(): zak_step = 0)
		164: _say_lines(["06BC", "06BD", "06BE"], {})
		165: _say_lines(["06BF", "06C0", "06C1", "06C2"], d, func(): _set_flag("19.2"))
		166: _say_lines(["06C3"], d)
		167: _say_lines(["06C4", "06C5", "06C6", "06C7"], d)
		168: _say_lines(["06C8"], d)
		169: _say_lines(["06C9"], d)
		183: _say_lines(["06E4", "06E5", "06E6", "06E7", "06E8", "06E9", "06EA", "06EB", "06EC"], d)
		180: _act(d, "Attack")                 # 84: the black knight strikes at Arthur, three times
		181:
			_set_flag("32.6")
			_say_lines(["06D9", "06DA", "06DB", "06DC", "06DD", "06DE", "06DF", "06E0"], d)
		182: _say_lines(["06E1", "06E2", "06E3"], d, func(): held = false)
		222: _say_lines(["06D8"], d)
		225:                                  # Dexter runs burning through the whole room: the lens draws back for it (user 2026-12-27), afterwards it is as near again as he had it
			cam_back = dist
			cam_scene = Vector2(yaw, minf(pitch, -36.0))
			cam_near = maxf(dist, 23.0)
			_say_lines(["0763", "0764"], d)
		226: _say_lines(["0765"], d)
		227: _burn(d)
		228: _say_lines(["0766"], d)
		229: _say_lines(["0767"], d)
		231: d.stats = [255, 2, 0]           # AttackStrength $0100 = one heart
		232:
			d.aside = true
			_say_lines(["0768", "0769"], {})
		_: super(n, d)

func _burn(d: Dictionary) -> void:         # Dexter in flames
	var f := _model(assets_base, {"file": "kerker_things/Fireball.glb"})
	if f and d.has("node"):
		d.node.add_child(f)
		f.position = Vector3(0, 14, 0)
		f.scale = Vector3.ONE * 1.5

# passes, then per pass of the original: up, east, south for Zak | for Lara (ZakLaraCutsceneFlyCmds)
const ZAK_WAY := [[32, Vector3(0, 0, 1), Vector3.ZERO], [16, Vector3(-1, 0, 0), Vector3.ZERO], [8, Vector3(0, 0, 1), Vector3(0, 0, 1)], [48, Vector3(0, 1, 0), Vector3(0, 1, 0)], [48, Vector3(1, 1, 0), Vector3(1, 1, 0)], [24, Vector3(3, 0, 2), Vector3(3, 0, 2)], [10, Vector3(5, 0, 3), Vector3(5, 0, 3)], [60, Vector3(7, 0, 4), Vector3(7, 0, 4)]]
const CarryOff := preload("res://areas/carry_off.gd")
var zak_step := -1
var zak_n := 0.0
var claws: Array = []                 # carry_off.gd on Zak and on Lara
const GRIP := 54.0                    # passes he takes to come down on her and close his claws
var grip := 0.0
var zoom_was := 0.0
func _wide_view() -> void:                # the camera of the original stays where it is, but the two hang at the very edge of its picture: while the scene lasts it shows half as much again
	if number == 35 and held:
		if zoom_was == 0.0: zoom_was = old_zoom
		old_zoom = move_toward(old_zoom, maxf(zoom_was, 1.55), 0.012)
	elif zoom_was > 0.0:
		old_zoom = move_toward(old_zoom, zoom_was, 0.012)
		if old_zoom == zoom_was: zoom_was = 0.0
func _exit_tree() -> void:
	if zoom_was > 0.0: old_zoom = zoom_was
	super()
func _zak_flies() -> void:
	_wide_view()
	if zak_step < 0 or talk_mode != "" or not slot.has(0) or not slot.has(1): return
	var zak: Dictionary = slot[0]
	var lara: Dictionary = slot[1]
	if zak_step >= ZAK_WAY.size():
		if not temp.has("1.6"): _put_flag(1, 6, true)
		return
	if zak_step == 6 and zak_n == 0.0 and not temp.has("1.7"):
		temp["1.7"] = true
		_say_lines(["06D6", "06D7"], lara)
	if zak_step == 2 and grip < 1.0:      # he hangs over her: down on her, the claws round her arms, and only then up and away with her
		if claws.is_empty():
			claws = [CarryOff.on(zak, "zak"), CarryOff.on(lara, "lara")]
			zak.from = zak.pos
		grip = minf(1.0, grip + 1.0 / GRIP)
		var to: Vector3 = lara.pos + Vector3(sin(lara.face) * CarryOff.APART.z, cos(lara.face) * CarryOff.APART.z, CarryOff.APART.y)
		zak.pos = zak.from.lerp(to, smoothstep(0.0, 1.0, minf(1.0, grip * 1.15)))
		zak.face = lerp_angle(zak.face, lara.face, 0.12)
		for c in claws: c.grip = grip
		if grip == 1.0: _play("lift")
		return
	var f: Array = ZAK_WAY[zak_step]
	var part := minf(TEMPO, f[0] - zak_n)
	zak.pos += f[1] * part
	lara.pos += f[2] * part
	zak_n += part
	var way: Vector2 = Vector2(f[1].x, f[1].y)
	if way.length() > 0.5 and zak_step > 1:
		lara.face = lerp_angle(lara.face, atan2(way.x, way.y), 0.05)
	if not claws.is_empty():               # they turn about her arms
		zak.face = lara.face
		zak.pos = lara.pos + Vector3(sin(lara.face) * CarryOff.APART.z, cos(lara.face) * CarryOff.APART.z, CarryOff.APART.y)
		var v: Vector3 = f[2] * TEMPO
		for c in claws: c.way = Vector3(Vector2(v.x, v.y).dot(Vector2(cos(lara.face), -sin(lara.face))), v.z, Vector2(v.x, v.y).dot(Vector2(sin(lara.face), cos(lara.face))))
	if zak.ap and zak.ap.has_animation("Fly") and zak.clip != "Fly":
		zak.clip = "Fly"
		zak.ap.play("Fly", 0.2)
	if int(zak_n) % 22 == 0 and part == TEMPO and Engine.get_physics_frames() % 3 == 0: _play("throw")
	if zak_n >= f[0] - 0.001:
		zak_step += 1
		zak_n = 0.0

func _tile_swap(n: int, _d: Dictionary) -> void:
	if number == 35 and n == 1: shut_35 = true
	if number == 93 and n == 1:
		_play("gate")
		_hang_ladder.call_deferred()      # 40.2 follows in the same pass
	if number in [91, 44] and n == 1 and slot.has(90): _vanish(slot[90])
	if number == 650 and n == 1 and slot.has(90):
		_puff(slot[90].pos)
		_vanish(slot[90])

var shut_35 := false
func _shut_tower() -> void:               # the door falls shut behind him, as soon as he is out
	if shut_35 and pos.y > 311.0 and walk_left == 0:
		shut_35 = false
		cells[Vector2i(25, 18)] = [192.0, true]
		_add_thing(assets_base, {"i": 91, "type": 103, "x": 408.0, "y": 295.0, "z": 192.0, "dir": 0, "speed": 0, "half": 8, "tall": 40, "foe": false, "lift": false, "fly": true, "hidden": false, "prog": [["Pause", 0]]})
		_play("door")

# ---- recorded ways, the ferry --------------------------------------------------------------------------------------------------------
func _playback(n: int) -> void:
	var at := Vector2(pos.x, pos.y)
	way_on = []
	if number == 647 and n == 33:
		way_on = [Vector2(pos.x, 616)]        # past the ferryman, between the ends of the rail
		at = Vector2(232, 616)
	for s in PLAY.get(n, []):
		if s[0] is String: way_on.append(null)
		else:
			if number == 35:                 # where the original sets him down before the door; he stood in the dark of the doorway all the scene long (user 2026-12-30)
				at = Vector2(408, 316)
				way_on = [at]
			at += DIRS[s[0]] * 2.0 * float(s[1])
			way_on.append(at)
	if n == 40: held = true
	print("kerker: way %d" % n)

func _lead() -> void:
	if held and not way_on.is_empty() and (not shut_35 or way_on.size() > 1) and walk_to == Vector2.INF and talk_mode == "" and walk_left == 0:
		var q = way_on.pop_front()
		if q == null:
			play_jump = true
			if not way_on.is_empty(): walk_to = way_on.pop_front()
		else: walk_to = q

func _update_ride() -> void:               # the raft takes along whoever stands on it, also over what would stop him
	for d in things:
		if d.type != 53: continue
		var by: Vector3 = d.pos - d.prev
		if by == Vector3.ZERO: continue
		if _rides(d): pos += by
		for p in people:
			if p.type == 35 and absf(p.pos.x - d.pos.x) < 24.0 and absf(p.pos.y - d.pos.y) < 24.0: p.pos += by

var cam_back := 0.0
func _update_npcs() -> void:
	if cam_back > 0.0 and not held and talk_mode == "":
		cam_near = 0.0
		dist = move_toward(dist, cam_back, 0.25)
		if dist == cam_back: cam_back = 0.0
	_lead()
	super()
	_zak_flies()
	_arthur_speaks()
	_shut_tower()
	_strike_armour()
	_swing_gates()
	_update_lift()
	if not TOWER.has(number):             # who waits outside the walls is not seen over them (108)
		for p in people:
			var far := not Rect2(box[0] - 26.0, box[1] - 26.0, box[2] - box[0] + 52.0, box[3] - box[1] + 52.0).has_point(Vector2(p.pos.x, p.pos.y))
			if far and p.node.visible:
				p.node.visible = false
				p.off_stage = true
			elif not far and p.get("off_stage", false):
				p.node.visible = true
				p.off_stage = false
	for c in puffs:
		c.tick()
	puffs = puffs.filter(func(c):
		if c.t > 90.0: c.queue_free()
		return c.t <= 90.0)

func _update_label() -> void:
	super()
	if label != null and label.text != "": label.text = label.text.replace("Schrein Raum", "Raum")
