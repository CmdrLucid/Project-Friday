extends "res://areas/nole.gd"
# KING NOLE'S LABYRINTH (355 .. 423; facts, flags and state: remake/lib/areas/labyrinth.md, rooms: remake/lib/areas/labyrinth.py, stone: remake/lib/labyrinthkit.py).
# Here: ice that carries him off (HandleIceNE .. NW $0065A0), dark rooms and the Lantern (LightableRooms $008800), the logs that become rafts (ItemUseLogs $008A4A), conditions 119 .. 134, things that lie about, the kinds of enemies that only live here.
const ICE := {0x2A: Vector2(0, -1), 0x2B: Vector2(1, 0), 0x2C: Vector2(0, 1), 0x2D: Vector2(-1, 0)}
const SAME := {43: 42, 25: 23, 37: 36, 28: 27, 151: 149}      # fights as that kind, with its own values from the room
const RAFT_AT := {406: [Vector2i(32, 34), 104.0, "43.0"], 409: [Vector2i(8, 5), 56.0, "43.1"]}      # corner of the two by two cells where the logs are laid down (RAM cells minus 12)
var lamp_k := 1.0                      # 0 = dark, 1 = lit
var lamp_was: Array = []

func _init() -> void:
	super()
	fighters.merge({6: "orc", 25: "monsters/Ninja_Violet.glb", 37: "monsters/Mummy_Red.glb", 43: "monsters/Skeleton_Green.glb", 130: "slime", 131: "slime", 151: "monsters/Spectre_Purple.glb"}, true)
	forms.merge({113: "shrine_movers/Platform_Wood", 114: "shrine_movers/Platform_Earth", 17: "massan_furniture/Jar"}, true)
	LIES_MORE.merge({196: ["gaia_sword", "labyrinth_items/Gaia_Sword.glb", "Found the Gaia Sword.", 1.0], 198: ["iron_boots", "labyrinth_items/Iron_Boots.glb", "Found the Iron Boots. Put on, they carry Nigel over spikes unharmed.", 1.0],
		200: ["spike_boots", "labyrinth_items/Spike_Boots.glb", "Found the Spike Boots. Put on, they do not slip on ice.", 1.0], 204: ["hyper_breast", "nigel_armours/Hyper_Breast.glb", "Found the Hyper Breast.", 0.9],
		208: ["venus_stone", "labyrinth_items/Venus_Stone.glb", "Found the Venus Stone.", 0.8], 239: ["logs", "labyrinth_items/Logs.glb", "Got logs.", 0.9]}, true)

func _version_beside(n: int) -> int: return n

func _read_room() -> void:
	super()
	data.things = data.things.filter(func(e): return int(e.type) != 157 and int(e.type) != 160 and int(e.type) != 159 or FIGHTS.has(int(e.type)))
const FIGHTS := {}                     # the bosses whose fight is built: 160 Ifrit, 157 Spinner, 159 Miro

func _add_fighter(base: String, e: Dictionary) -> void:
	var before := foes.size()
	super(base, e)
	if foes.size() == before: return
	var d: Dictionary = foes[-1]
	if SAME.has(d.type): d.look = OTHER[SAME[d.type]]
	elif d.type == 46:
		d.look = LOOK_NOLE[46]
		_disguise(base, d, e)

func _update_label() -> void:
	super()
	if label != null and label.text != "": label.text = label.text.replace("Noles Hoehle", "Labyrinth")

func _cell_here() -> Vector2i: return Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))

# The hatches are one cell wide, his box nearly as wide: he goes down as soon as he stands over one (there his place snaps to the middle of the cell)
func _down_in(e: Dictionary) -> bool:
	return pos.z < float(e.z) + 7.0 or pos.z < float(e.z) + 40.0 and not things.any(func(q): return q.on and q.act == "" and _rides(q)) and Rect2(e.hole[0], e.hole[1], e.hole[2], e.hole[3]).has_point(Vector2(pos.x, pos.y))

# ---- ice ----------------------------------------------------------------------------------------------------------------------------------------------------------------
func _guide(mv: Vector2) -> Vector2:
	if grounded and not held and leaving == "" and walk_left == 0 and jump_i < 0 and journey.get("boots", "") != "spike_boots":
		var k: int = floor_kind.get(_cell_here(), 0)
		if ICE.has(k) and absf(pos.z - float(cells[_cell_here()][0])) < 1.0: return ICE[k]
	return super(mv)

# ---- dark rooms -----------------------------------------------------------------------------------------------------------------------------------------------------------
func _is_dark() -> bool: return str(data.get("dark", "")) != "" and not _flag(str(data.dark))

func _build_environment() -> void:
	super()
	lamp_was = []
	for n in get_children():
		if n is WorldEnvironment: lamp_was.append([n.environment, "ambient_light_energy", n.environment.ambient_light_energy])
		elif n is DirectionalLight3D: lamp_was.append([n, "light_energy", n.light_energy])

func _show_light() -> void:
	for q in lamp_was: if is_instance_valid(q[0]): q[0].set(q[1], q[2] * lerpf(0.07, 1.0, lamp_k))
	if cave != null and cave.root != null:
		for m in cave.mats: if m is ShaderMaterial: m.set_shader_parameter("lit", lerpf(0.10, 1.0, lamp_k))

func _use_here(item: String) -> bool:
	if item == "lantern":
		if not _is_dark(): return false
		_set_flag(str(data.dark))
		_play("magic")
		print("labyrinth: the lantern lights room %d" % number)
		return true
	if item == "logs" and RAFT_AT.has(number):
		var q: Array = RAFT_AT[number]
		var c: Vector2i = _cell_here() - q[0]
		if c.x < 0 or c.x > 1 or c.y < 0 or c.y > 1 or _flag(q[2]): return false
		_bag("logs", -1)
		_set_flag(q[2])
		_play("drop")
		print("labyrinth: logs laid down in room %d" % number)
		return true
	return false

func _physics_process(dt: float) -> void:
	super(dt)
	var want := 0.0 if _is_dark() else 1.0
	if absf(lamp_k - want) > 0.001 or Engine.get_physics_frames() % 60 == 0:
		lamp_k = move_toward(lamp_k, want, 0.02) if Engine.get_physics_frames() > 30 else want
		_show_light()

# ---- conditions (TA_77 .. TA_86, triggeractions.asm; cells = RAM cells minus 12) ------------------------------------------------------------------------------------------
func _condition(n: int, d: Dictionary) -> bool:
	var c := _cell_here()
	match n:
		119: return _flag("41.5") and not _flag("43.1") and c.x == 8 and _bag("logs") < 2
		120: return _bag("lantern") > 0
		121: return c.x in [34, 35] and c.y in [34, 35] and absf(pos.z - 104.0) < 1.0 and grounded
		122: return c.x in [10, 11] and c.y in [5, 6] and absf(pos.z - 56.0) < 1.0 and grounded
		123: return absf(pos.z - 64.0) < 1.0
		124: return c.x == 21
		125: return slot.has(2) and slot[2].get("health", 1 << 20) < 100 * 256
		126: return c.y == 13
		127: return slot.has(1) and slot[1].get("health", 1 << 20) < 100 * 256
		129, 130, 131: return _slot_beaten(n - 129)
		134: return c.x < 13 and c.y == 10 and _bag("gola_nail") > 0 and _bag("gola_horn") > 0 and _bag("gola_fang") > 0
	return super(n, d)
