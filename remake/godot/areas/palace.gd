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

func _speaker(id: String) -> String:
	for w in WHO_SAYS: if id in WHO_SAYS[w]: return w + "\n"
	return super(id)

func _scene(n: int, d: Dictionary) -> void:
	if n != 255: return super(n, d)
	print("palace: scene 255")
	_say_then(["07A3", "07A4"], d)

func _playback(n: int) -> void:
	if n == 46 and number == 170: walk_to = Vector2(214.0, 232.0)
	else: super(n)

func _free_for(d: Dictionary, p: Vector3) -> String:      # nobody walks over the red bosses: there they turn, as in the original
	if number == 170 and d.kind == "person" and p.x < 440.0:
		var c = cells.get(Vector2i(floori(p.x / 16.0), floori(p.y / 16.0)))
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
