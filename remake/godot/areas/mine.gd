extends "res://areas/see.gd"
# THE MINES OF VERLA (rooms 227 .. 269, 471; facts, flags and state: remake/lib/areas/mine.md, rooms: remake/lib/areas/mine.py).  Hot and dry: tools/cavern.py looks "mine" and "lava".  The programs of the original run in acts.gd.
# Here: lava one can stand on (five hearts, unless he wears the Fireproof Boots out of the cave of Massan, 807), the Chrome Breast (263), three switches that open doors far away (15.0 249 -> 250, 15.1 231 -> 240, 15.2 258 -> 266), the two shafts with a lift
# (outside 529 - 245, 257 - 262), the three foremen with their prisoners (255 Slasher, 242 Dex, 269 Marley).
const LAVA := 0x29
const FOREMAN := 31
const LOOK_MINE := {
	33: {"pace": 0.75, "from": 20.0, "high": 20.0, "notice": 170.0, "see": [160.0, 160.0, 160.0], "rate": {"Attack": 1.6}, "strikes": [["Attack", 0.0, 22.0, 11.0, 1.0, ""]]}}
const SAYS := {216: ["0750", "0751", "0752", "0753"], 217: ["0754", "0755", "0756"], 318: ["0757"], 218: ["074F"], 219: ["0758", "0759", "075A", "075B"], 220: ["075C", "075D"]}      # numbers of the lines only: CSA_00D8 .. 00DC, 013E
var safe_on := Vector3.INF             # the last firm ground beside the lava

func _init() -> void:
	super()
	LIES_MORE[202] = ["chrome_breast", "nigel_armours/Chrome_Breast.glb", "Found the Chrome Breast.", 0.9]      # 192 + item $0A
	forms.merge({205: "mine_things/Cave_In"}, true)
	fighters.merge({5: "orc", 26: "monsters/Lizard_Green.glb", 27: "monsters/Lizard_Red.glb", 33: "monsters/Ghost_Green.glb", 36: "monsters/Mummy_Green.glb", 38: "monsters/Unicorn_Blue.glb", 39: "monsters/Unicorn_Red.glb", 58: "monsters/Giant_Brown.glb",
		143: "monsters/Bone_Heap.glb"}, true)

func _read_room() -> void:                # a door high in the wall he only comes out of (231 from 232, as 775 in Mir's tower)
	super()
	var raw: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(_path(number)))
	for k in mini(data.exits.size(), raw.exits.size()):
		if not raw.exits[k].get("oneway", false): continue
		data.exits[k].zone = [-9999.0, -9999.0, 1.0, 1.0]
		data.exits[k].oneway = true
		data.exits[k].sill = float(raw.exits[k].sill)

func _update_label() -> void:
	super()
	if label != null and label.text != "": label.text = label.text.replace("Seeschrein", "Mine")

# ---- the glowing surface: one with the lake of lava round the room (cavern.gd) ----------------------------------------------------------------------------
func _build_training() -> Array:
	var items := super()
	_lava_floor()
	return items
func _set_up_beside() -> void:
	super()
	_lava_floor()
func _lava_floor() -> void:
	if cave == null: return
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 0
	for c in data.cells:
		if int(c[4]) != LAVA: continue
		n += 1
		for q in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
			st.set_normal(Vector3.UP)
			st.add_vertex(_at((c[0] + q.x) * 16.0, (c[1] + q.y) * 16.0, float(c[2]) * 16.0 + 1.0))
	if n == 0: return
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	m.material_override = cave.lava(1.0)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	world.add_child(m)

func _physics_process(dt: float) -> void:
	super(dt)
	if leaving != "" or walk_left > 0 or talk_mode != "" or held or not grounded: return
	var c := Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))
	if floor_kind.get(c, 0) != LAVA or pos.z > float(cells[c][0]) + 1.0:
		if floor_kind.get(c, 0) != LAVA: safe_on = pos
		return
	if _lava_proof(): return
	_hurt({"pos": pos, "type": -16, "kind": "thing", "stats": [0, 5, 0]})      # HandleLava: strength $0500, and he is thrown back to where he stood
	if safe_on != Vector3.INF and health > 0:
		pos = safe_on
		prev_pos = pos
		cam_z = pos.z

func _went_over(from: int) -> void:
	super(from)
	safe_on = Vector3.INF                    # measured in the room he has left

# ---- the lifts ----------------------------------------------------------------------------------------------------------------------------------------------
var by_lift := ""                      # what the next room is told: vine = he comes up beside the hole outside, lift = he stands on the lift below
func _made(_l: Dictionary) -> Array: return [18.0, 2.2, 6.8, -1.0]      # its iron ladders stand out far
func _pack() -> Dictionary:
	var j := super()
	j.erase("lift")
	if by_lift != "": j[by_lift] = true
	return j
func _lift() -> Dictionary: return slot.get(0, {}) if number in [245, 257, 262] else {}
func _exits() -> void:
	var l := _lift()
	if not l.is_empty() and leaving == "" and _rides(l):
		if number == 245 and pos.z > 196.0:         # up into the wood road (529), beside the hole
			by_lift = "vine"
			to_out = 529
			_leave("res://route.tscn", Vector2.ZERO)
			return
		if number == 262 and pos.z > 196.0:
			by_lift = "lift"
			to_dun = 257
			_leave(Areas.scene(257), Vector2.ZERO)
			return
		if number == 257 and journey.get("lift", false):      # just come up out of the depth on it
			if pos.z > 24.0: journey.erase("lift")
			return
	super()

func _add_thing(base: String, e: Dictionary) -> void:
	if number == 236 and _flag("40.0") and int(e.i) < 2:       # DoCustomRoomActions _Next17: Marley is beaten, the two golems before the way to Destel stand beside it
		e = e.duplicate()
		e.y = [88, 152][int(e.i)]
	if number == 242 and _flag("38.7") and int(e.i) == 0:      # _Next24: Dex' chest stays there for whoever left without its key
		e = e.duplicate()
		e.hidden = false
		e.prog = [["Pause", 0]]
	super(base, e)
	if number == 242 and int(e.i) == -1 and slot.has(-1): for c in slot[-1].node.get_children(): c.visible = false      # bars nobody sees: it is rock (cavern.gd secret)
	if number == 257 and int(e.type) == 76 and journey.get("lift", false) and slot.has(int(e.i)):
		var d: Dictionary = slot[int(e.i)]
		d.pos.z = -70.0
		d.prev = d.pos
		d.pc = 6                              # MoveUpAbs 24
		d.left = -1.0

func _arrive_here() -> void:
	if number == 257 and journey.get("lift", false): _stand(Vector3(240, 208, -62))
	elif number == 245 and str(journey.get("from", "")) == "out529": _stand(Vector3(272, 208, 224))
	else:
		journey.erase("lift")
		super()
func _stand(at: Vector3) -> void:
	journey.erase("fall")
	pos = at
	prev_pos = pos
	facing = 0.0
	grounded = true
	cam_z = pos.z

# ---- the foremen: a walk, some words, then the fight; whoever is held stands behind them ------------------------------------------------------------------------
func _add_fighter(base: String, e: Dictionary) -> void:
	super(base, e)
	if foes.is_empty(): return
	var d: Dictionary = foes[-1]
	if LOOK_MINE.has(d.type):
		d.look = LOOK_MINE[d.type]
		d.height = d.look.high
	if d.type != FOREMAN or e.foe: return
	d.script = e.prog
	d.pc = 0
	d.left = -1.0
	d.rooted = false
	d.erase("perch")

func _move_foe(d: Dictionary, to: Vector2) -> void:
	var led: bool = d.type == FOREMAN and d.has("script") and not d.script.is_empty()
	var was := Vector2(d.pos.x, d.pos.y)
	super(d, to)
	if led: _walks_led(d, was)
	if led and d.get("script", []).is_empty():
		d.calm = false
		var on = _cell_top(d.pos.x, d.pos.y)
		if on != null:                       # he fights on the floor he has come down to
			d.floor = float(on)
			d.drop = maxf(0.0, d.pos.z - d.floor)
			d.fall_n = 0
		print("mine: the foreman of %d fights" % number)

# His program only moves him: he slid along without a step and went on through the air where the platform ends (255, 269; user 2027-01-01).  The same as in kerker.gd
func _walks_led(d: Dictionary, was: Vector2) -> void:
	var went := Vector2(d.pos.x, d.pos.y).distance_to(was)
	if not (d.act == "Attack" and d.f < d.long.get("Attack", 0.0)):
		if went > 0.05 and went < 12.0:
			d.act = "Walk"
			d.walk_f += went / 0.42
		elif d.act in ["Walk", "Attack"]: d.act = "Stand"
	d.f += 1.0
	if d.get("hop", -1) >= 0: return
	var on = _cell_top(d.pos.x, d.pos.y)
	if on == null or d.pos.z <= float(on):
		d.fall_n = 0
		return
	d.fall_n += 1
	d.pos.z = maxf(float(on), d.pos.z - FALL_DOWN[mini(d.fall_n, FALL_DOWN.size() - 1)])
	if d.pos.z <= float(on): _play("land")

func _scene(n: int, d: Dictionary) -> void:
	if SAYS.has(n): _say_then(SAYS[n], d)
	else: super(n, d)
func _run(d: Dictionary) -> void:
	var prog: Array = d.script if d.has("script") else d.get("prog", [])
	if int(d.get("pc", 0)) < prog.size() and prog[d.pc][0] == "HiCutscene" and int(prog[d.pc][1]) == 62:
		if talk_mode != "": return
		d.pc += 1
		d.left = -1.0
		_say_then(SAYS[318], d)
		return
	super(d)

func _condition(n: int, d: Dictionary) -> bool:
	if n == 114: return _bag("key") > 0        # TA_72: he has the key of the chest
	return super(n, d)

func _tile_swap(n: int, d: Dictionary) -> void:      # 242: the prisoner opens the way through the rock
	if number == 242 and slot.has(-1):
		_vanish(slot[-1])
		if cave != null and cave.secret != null and is_instance_valid(cave.secret): cave.secret.queue_free()
		_play("gate")
	else: super(n, d)

# the heap of bones of 247 and its ghosts: route.gd (_fill_nests)
