extends "res://areas/labyrinth.gd"
# KING NOLE'S PALACE (115 .. 138) and the halls of the teleporter (170 in King Nole's cave, 173 in Kazalt); facts: remake/lib/areas/palace.md, kazalt.md; stone and gold: remake/lib/palacekit.py.
# ---- the hall of the teleporter (170, once, flag 39.1): the duke makes Princess Lara sing and is off to Kazalt; Lara thanks her knight, Friday loses her temper, Moralis and the maid fetch the princess ----
# Programs 642 .. 645 of the original; HiCutscene n = CSA_0100 + n; places watched in the running original (Nigel 214, 232).
const TELE := {0: ["07A5", "07A6"], 1: ["07A7", "07A8"], 2: ["07A9", "07AA", "07AB"], 3: ["07AC", "07AD", "07AE", "07AF"], 4: ["07B1", "07B2"], 5: ["07B3", "07B4", "07B5", "07B6", "07B7", "07B8", "07B9", "07BA", "07BB", "07BC", "07BD", "07BE"], 6: ["07B0"],
	7: ["07BF", "07C0", "07C1", "07C2", "07C3", "07C4", "07C5"], 8: ["07C6", "07C7"], 9: ["07C8", "07C9", "07CA"]}
const WHO_SAYS := {"Duke": ["07A3", "07A4", "07A5", "07A6", "07A7", "07A8", "07AA", "07AB", "07B0"], "Lara": ["07A9", "07AC", "07AD", "07AE", "07AF", "07B1", "07B2", "07B3", "07B4", "07B5", "07B6", "07B7", "07B8", "07BC", "07BE", "07BF", "07C1", "07C2", "07C3", "07C5"],
	"Friday": ["07B9", "07BA", "07BB", "07BD", "07C8", "07C9", "07CA"], "Moralis": ["07C0", "07C4", "07C6", "07C7"]}
func _init() -> void:
	super()
	PEOPLE[128] = ["game/near/castle_folk/Moralis.glb", 34]
	PEOPLE[112] = ["game/near/duke/Duke.glb", 34]
	fighters.merge({171: "monsters/Quake_Gold.glb"}, true)
	BOSS[170] = "spinner"
	LOOK[170] = LOOK[157]
	PEOPLE[170] = ["game/near/monsters/Spinner_Red.glb", 34]

func _friday_line(id: String) -> bool:
	return id in WHO_SAYS.Friday or super(id)

func _speaker(id: String) -> String:
	for w in WHO_SAYS: if id in WHO_SAYS[w]: return w + "\n"
	return super(id)

func _scene(n: int, d: Dictionary) -> void:
	if n != 255: return super(n, d)
	print("palace: scene 255")
	_say_then(["07A3", "07A4"], d)

func _playback(n: int) -> void:
	if n == 46 and number == 170:             # he runs after the duke round the corner, as recorded there (measured 2026-12-31); straight across the hall he walked over the bosses
		behind = [Vector2(232, 328), Vector2(232, 244), Vector2(214, 232)]
		walk_to = Vector2(368, 328)
	else: super(n)

var behind: Array = []
func _led_there() -> void:
	if number == 170 and not behind.is_empty():
		walk_to = behind.pop_front()
		if behind.is_empty(): walk_face = PI / 2
		return
	super()

func _free_for(d: Dictionary, p: Vector3) -> String:      # nobody walks over the red bosses: there they turn, as in the original
	if number == 170 and d.kind == "person" and p.x < 440.0:
		if p.y < 184.0: return "wall"           # the way of the door behind the hall is no floor for them: the duke stood four cells deep in it (measured beside the original 2026-12-31)
		for o in [Vector2(-7.9, -7.9), Vector2(7.9, -7.9), Vector2(-7.9, 7.9), Vector2(7.9, 7.9)]:
			var c = cells.get(Vector2i(floori((p.x + o.x) / 16.0), floori((p.y + o.y) / 16.0)))
			if c != null and c[1]: return "wall"
	return super(d, p)

var told_n := -1                       # the scene that is being told: its program waits until the last word
func _command(c: Array, d: Dictionary) -> bool:
	if number != 170 or c[0] != "HiCutscene": return super(c, d)
	if told_n == int(c[1]):
		if talk_mode != "" or flash_t >= 0.0: return true
		told_n = -1
		return false
	told_n = int(c[1])
	print("palace: scene %d of 170" % told_n)
	if told_n == 6: _light_of_the_way()
	_say_then(TELE[told_n], d)
	return true

func _update_npcs() -> void:              # who waits for his turn outside the room is not seen
	super()
	if number == 170: for d in people: if d.has("node") and d.node != null: d.node.visible = d.on and d.pos.x < 430.0

func _light_of_the_way() -> void:         # DoVisualEffect 9 / 10: white light, the duke is gone
	_play("warp")
	flash_t = 0.0

func _build_environment() -> void:
	super()
	for n in get_children():
		if n is WorldEnvironment:
			n.environment.background_color = Color(0.006, 0.005, 0.004)
			n.environment.ambient_light_color = Color(0.92, 0.80, 0.62)
			n.environment.ambient_light_energy = 0.62
			n.environment.fog_light_color = n.environment.background_color
		elif n is DirectionalLight3D:
			n.light_color = Color(1.0, 0.90, 0.70)
			n.light_energy = 1.0

func _update_label() -> void:
	super()
	if label != null and label.text != "": label.text = label.text.replace("Labyrinth", "Palast")

# ---- the halls 115 118 .. 121: stone doors with a demon's face slide up (TileSwaps $00512C, six to eight pictures; the last frees the way) ------------------------------------------------
const Marks_ := preload("res://marks.gd")
const DOORS := {115: [118, ""], 118: [119, "53.1"], 119: [120, "52.4"], 120: [121, "52.7"], 121: [114, "52.5"]}      # leads to, flag that keeps it open
var slab: Node3D
var slab_up := -1.0                    # passes since it began to rise
func _room_vars() -> Array: return super() + ["slab", "slab_up"]

func _spawn_foes(base: String) -> void:
	super(base)
	slab = null
	slab_up = -1.0
	if number < 170 and number >= 115: _treasure()
	if not DOORS.has(number) or DOORS[number][1] != "" and _flag(DOORS[number][1]): return
	if str(journey.get("from", "")) == "dun%d" % DOORS[number][0]: return      # he comes back through that very door: it is open, else he stood fast in it (rooms alone again, 2026-12-29)
	if lies_at.get(DOORS[number][0], Vector3.INF) == Vector3.ZERO: return      # set up beside the room behind that door: he has been through it
	for e in data.exits:
		if int(e.to) != DOORS[number][0]: continue
		slab = _model(base, {"file": "palace_things/Door_Palace.glb"})
		if slab == null: return
		world.add_child(slab)
		var a: Vector2 = Marks_.edge(self, e)
		slab.position = _at(a.x, a.y, float(e.z))
		slab.rotation.y = 0.0 if e.dir[1] != 0 else PI / 2
		slab.set_meta("foot", slab.position.y)
		e.free_zone = e.zone
		e.zone = [-9999.0, -9999.0, 1.0, 1.0]
		for k in passage:                     # the room behind it is there already: the shut door really bars the way
			if Vector2(k.x * 16.0 + 8.0 - e.at[0], k.y * 16.0 + 8.0 - e.at[1]).length() < 72.0: cells[k] = [cells[k][0], true]
func _joined(e: Dictionary) -> bool: return not e.has("free_zone") and super(e)

func _tile_swap(n: int, d: Dictionary) -> void:
	super(n, d)
	if slab != null and slab_up < 0.0:
		slab_up = 0.0
		_play("gate")
	elif slab == null and number == 115: held = false      # he came from behind, it is open already

func _update_slab() -> void:
	if slab == null or slab_up < 0.0: return
	slab_up += 1.0
	slab.position.y = float(slab.get_meta("foot")) + 45.0 / 16.0 * smoothstep(0.0, 84.0, slab_up) * _unit()
	if slab_up < 84.0: return
	slab.visible = false
	slab = null
	_play("bump")
	for e in data.exits:
		if e.has("free_zone"):
			e.zone = e.free_zone
			e.erase("free_zone")
			for k in passage: if Vector2(k.x * 16.0 + 8.0 - e.at[0], k.y * 16.0 + 8.0 - e.at[1]).length() < 72.0: cells[k] = [cells[k][0], false]
	if number == 115: held = false

func _unit() -> float: return _at(0, 0, 16).y - _at(0, 0, 0).y      # one step of the map in the world

func _physics_process(dt: float) -> void:
	super(dt)
	_update_slab()
	if number == 135 and temp.has("1.0"):
		for f in foes:
			if f.has("bars"):
				f.erase("bars")
				_play("smash")
				_fell(f)

func _condition(n: int, d: Dictionary) -> bool:
	match n:
		132: return _cell_here().x == 9
		133: return _cell_here().x == 5
	return super(n, d)

func _add_thing(base: String, e: Dictionary) -> void:
	if not int(e.type) in [153, 155]: return super(base, e)
	var q := e.duplicate()                    # the red ones roll like the grey ones
	q.type = 19 if int(e.type) == 153 else 20
	super(base, q)
	if not slot.has(int(e.i)) or slot[int(e.i)].get("node") == null: return
	slot[int(e.i)].dir0 = slot[int(e.i)].dir
	for m in slot[int(e.i)].node.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var w: Material = m.mesh.surface_get_material(i)
			if w is BaseMaterial3D:
				w = w.duplicate()
				w.albedo_color = Color(1.0, 0.30, 0.22)
				m.set_surface_override_material(i, w)

func _add_fighter(base: String, e: Dictionary) -> void:
	var before := foes.size()
	super(base, e)
	if number == 135 and int(e.type) == 41 and foes.size() > before:      # no enemy: bones that bar the ladder until the white golem stands on the second plate
		foes[-1].bars = true
		foes[-1].calm = true
		foes[-1].erase("by_flag")
	if int(e.type) == 171 and foes.size() > before:      # Quake again, in gold, with 150 hearts: he fights as the one of the well
		foes[-1].type = 167
		foes[-1].look = LOOK_HERE[167]
		foes[-1].height = LOOK_HERE[167].high

func _try_talk() -> void:                 # 134: the second tablet ("After a great slumber ..") wakes the lifts of 115 123 125 (script $70 sets 56.6)
	super()
	if number == 134 and talk_mode != "" and talk_entry.get("lines", []).has("013C"): _set_flag("56.6")

# ---- the treasure lies in heaps in the deep round the rooms (user 2026-12-27: 'mehr Gold, Juwelen und Prunk') ------------------------------------------------------------------------------
func _treasure() -> void:
	var low := 1e9
	for c in cells: if cells[c][0] > -40.0: low = minf(low, cells[c][0])
	var rnd := RandomNumberGenerator.new()
	rnd.seed = number
	var spots: Array = []
	var x: float = box[0] - 40.0
	while x < box[2] + 90.0:
		spots.append(Vector2(x, box[3] + rnd.randf_range(70.0, 110.0)))
		x += rnd.randf_range(95.0, 130.0)
	var y: float = box[1]
	while y < box[3] + 40.0:
		spots.append(Vector2(box[2] + rnd.randf_range(70.0, 110.0), y))
		y += rnd.randf_range(95.0, 130.0)
	for q in _rooms_beside():              # none in the rooms beside this one
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(assets_base.path_join("rooms/dun%d.json" % int(q[0]))))
		var r := Rect2(d.box[0] * 16.0 + q[1], d.box[1] * 16.0 + q[2], d.box[2] * 16.0, d.box[3] * 16.0).grow(40.0)
		spots = spots.filter(func(p): return not r.has_point(p))
	for i in spots.size():
		var n := _model(assets_base, {"file": "finale_things/Gold_Heap_%s.glb" % ["A", "B", "C"][i % 3]})
		if n == null: return
		world.add_child(n)
		n.position = _at(spots[i].x, spots[i].y, low - 74.0)
		n.scale = Vector3.ONE * rnd.randf_range(1.0, 1.35)
		n.rotation.y = i * 1.9
		if i % 2 == 0:
			var l := OmniLight3D.new()
			l.light_color = Color(1.0, 0.76, 0.30)
			l.light_energy = 2.2
			l.omni_range = 8.0
			l.position = _at(spots[i].x, spots[i].y, low - 20.0)
			world.add_child(l)
