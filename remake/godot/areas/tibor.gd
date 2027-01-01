extends "res://areas/mine.gd"
# TIBOR, THE TREES OF HIS SONS AND HELGA'S TUNNELS (facts, flags and state: remake/lib/areas/tibor.md, rooms: remake/lib/areas/tibor.py).
#   533, 510 .. 513, 534 .. 539   the clearings: the trunk is shut or open (TileSwap 1).  533 opens once the lithograph has been seen (4.1), a son once Tibor is healed (36.7) AND both of the pair have been found
#   808 .. 815                    inside Tibor: lifts between the floors (HandleFloorElevator $006388 up, HandleFloorPit $00634A down), the knight of 809 = his pain, afterwards nobody fights here any more
#   479, 785 .. 802               Helga's cellar and tunnels, Nigel is a dog there (what the dog is: acts.gd _into_dog)
const TREE_AT := Vector2(300, 280)          # middle of the trunk; its doorway looks to the east, on cell (20, 17)
const DOORWAY := Vector2(328, 280)
const HEALED := "36.7"
const PAIR := {510: "35.1", 511: "35.0", 512: "35.3", 534: "35.2", 537: "35.5", 539: "35.4", 513: "35.7", 536: "35.6", 535: "37.1", 538: "37.0"}      # found flag of the partner; the own one: data.found
const HELGAS := ["07CD", "07CE", "07CF", "07D0", "07D1", "07D2"]
const TIBORS := ["07D4", "07D5", "07D6", "07D7", "07D8", "07D9", "07DA", "07DB", "07DC"]

func _init() -> void:
	super()
	key_door = "shrine_movers/Door_Shrine.glb"
	LIES_MORE[207] = ["saturn_stone", "ost_things/Ring_Saturn.glb", "Found the Saturn Stone.", 1.0]      # 192 + item $0F, on the table of 479
	fighters.merge({32: "monsters/Ghost_Gray.glb", 31: "monsters/Knight_Gold.glb", 143: "monsters/Bone_Heap.glb"}, true)

func _is_tree() -> bool: return data.has("tree")
func _is_inside() -> bool: return data.has("climb") and not data.has("helga")
func _room_vars() -> Array: return super() + ["trunks", "tree_open"]

func _music_piece() -> String:              # room music 7: RoomMusicLUT $002A32 [7] = $1D SND_MusicTreeWarp
	if number >= 785 or number == 479: return super()
	return "29" if FileAccess.file_exists(preload("res://where.gd").assets().path_join("music/29.wav")) else "3"

func _update_label() -> void:
	super()
	if label != null and label.text != "": label.text = label.text.replace("Mine", "Tibor" if number == 533 or _is_inside() else "Reisebaum" if _is_tree() else "Helga")

# ---- light ---------------------------------------------------------------------------------------------------------------------------------------------------
func _build_environment() -> void:
	super()
	if not _is_tree() and not _is_inside(): return
	for n in get_children():
		if n is WorldEnvironment:
			var e: Environment = n.environment
			e.background_color = Color(0.006, 0.010, 0.008) if _is_tree() else Color(0.010, 0.005, 0.004)
			e.fog_light_color = e.background_color
			e.ambient_light_color = Color(0.80, 0.90, 0.80) if _is_tree() else Color(0.98, 0.80, 0.64)
			e.ambient_light_energy = 0.62 if _is_tree() else 0.52
		elif n is DirectionalLight3D:
			n.light_color = Color(1.0, 0.95, 0.82)
			n.light_energy = 1.25 if _is_tree() else 1.0

# ---- the trees ----------------------------------------------------------------------------------------------------------------------------------------------
var trunks := {}                          # false: shut, true: open
var tree_open := false
func _should_open() -> bool: return _flag("4.1") if number == 533 else _flag(HEALED) and _flag(str(data.found)) and _flag(PAIR[number])

func _read_room() -> void:
	super()
	if not _is_tree(): return
	for e in data.exits:
		if e.side != "W": continue
		e.hole = [308.0, 272.0, 16.0, 16.0]      # not by its zone: _into_trunk
		e.zone = [-9999.0, -9999.0, 1.0, 1.0]

func _build_training() -> Array:
	var items := super()
	for c in data.get("candles", []):          # 786: they belong to their wall and go with it
		var n := _model(assets_base, {"file": "thieves_things/Wall_Candle.glb"})
		if n == null: break
		var t: float = c[2] * 16.0
		n.position = _at(t, c[1] * 16.0, c[3]) if c[0] == "N" else _at(c[1] * 16.0, t, c[3])
		n.rotation.y = 0.0 if c[0] == "N" else PI / 2
		world.add_child(n)
		if walls.has(c[4]): walls[c[4]].parts.append_array(_meshes(n))
	if _is_tree():
		for open in [false, true]:
			var n := _model(assets_base, {"file": "game/near/trees/%s_%s.glb" % [data.tree, "Open" if open else "Closed"]})
			if n == null: continue
			world.add_child(n)
			n.position = _at(TREE_AT.x, TREE_AT.y, 0.0)
			n.rotation.y = deg_to_rad(31.0)      # its doorway looks 59 degrees round from the south in the file, here to the east
			trunks[open] = n
			_opens(n)
		tree_open = _should_open()
		_show_trunk()
		print("tibor: the tree of %d is %s" % [number, "open" if tree_open else "shut"])
	return items

# The crown reaches far over the clearing: he is looked at from below its edge, and whatever of it comes between the lens and him opens round the line of sight (the same picture as landscape.gd WINDOW, wider)
const CROWN := """
shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 tone : source_color = vec4(1.0);
uniform float rough = 0.85;
uniform vec3 him;
uniform vec3 lens;
varying vec3 at;
void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 way = him - lens;
	float t = dot(at - lens, way) / max(dot(way, way), 0.01);
	float open = max(smoothstep(6.0, 3.6, distance(at, lens + way * t)) * smoothstep(0.98, 0.90, t), smoothstep(6.5, 3.5, distance(at, lens)));
	float dots = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
	if (open > dots) { discard; }
	ALBEDO = texture(skin, UV).rgb * tone.rgb;
	ROUGHNESS = rough;
	SPECULAR = 0.3;
	if (!FRONT_FACING) { NORMAL = -NORMAL; ALBEDO *= 0.8; }
}
"""
static var crown_code: Shader
static var crowns := {}                    # material of the model -> its copy that opens
func _opens(n: Node3D) -> void:
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var old: Material = m.get_active_material(i)
			if not old is BaseMaterial3D or old.albedo_texture == null: continue
			if not crowns.has(old):
				if crown_code == null:
					crown_code = Shader.new()
					crown_code.code = CROWN
				var w := ShaderMaterial.new()
				w.shader = crown_code
				w.set_shader_parameter("skin", old.albedo_texture)
				w.set_shader_parameter("tone", old.albedo_color)
				w.set_shader_parameter("rough", old.roughness)
				crowns[old] = w
			m.set_surface_override_material(i, crowns[old])

func _ready() -> void:
	super()
	if _is_tree() and free_cam and OS.get_environment("LANDSTALKER_GODOT_SHOT") == "":
		yaw = 66.0
		pitch = -21.0
		dist = 19.0

func _process(dt: float) -> void:
	super(dt)
	if not _is_tree() or hero == null or cam == null: return
	for w in crowns.values():
		w.set_shader_parameter("him", hero.global_position + Vector3(0, 1.0, 0))
		w.set_shader_parameter("lens", cam.global_position)

func _show_trunk() -> void:
	for k in trunks: trunks[k].visible = k == tree_open

func _tile_swap(n: int, d: Dictionary) -> void:      # the last condition came true while he stands before it
	if not _is_tree():
		super(n, d)
		return
	if tree_open or not _should_open(): return
	tree_open = true
	_show_trunk()
	_play("secret")
	print("tibor: the tree of %d opens" % number)

func _into_trunk() -> bool:                 # he walks west into the doorway
	if not tree_open or not armed or leaving != "" or walk_left > 0 or held or talk_mode != "" or not grounded: return false
	if pos.x > 329.0 or pos.x < 318.0 or absf(pos.y - DOORWAY.y) > 9.0 or sin(facing) > -0.7 or prev_pos.x - pos.x < -0.01: return false
	if number == 533 and slot.has(0) and int(slot[0].pc) == 0: return false      # first he speaks
	for e in data.exits:
		if e.side != "W": continue
		if number == 533:
			which = 0
			to_dun = int(e.to)
			_leave(Areas.scene(to_dun), Vector2(-1, 0))
		else:
			_warp(int(e.to))
			walk_dir = Vector2(-1, 0)
			print("tibor: from the tree of %d to %d" % [number, int(e.to)])
		return true
	return false

func _condition(n: int, d: Dictionary) -> bool:
	if n == 1 and number == 802 and int(d.i) == 0:      # TA_01 counts every figure; here only she treads on it
		var h := _her_at(d.pos)
		return not h.is_empty() and h.get("hop", -1) < 0 and Vector2(h.pos.x - d.pos.x, h.pos.y - d.pos.y).length() < 11.0
	if n == 112: return grounded and walk_left == 0 and leaving == "" and Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0)) == Vector2i(20, 17) and sin(facing) < -0.7      # TA_70: before the trunk, looking at it
	return super(n, d)

func _friday_line(id: String) -> bool: return id == "07D3" or super(id)

func _speaker(id: String) -> String: return "Tibor\n" if id in TIBORS else "Helga\n" if id in HELGAS else "Friday\n" if id == "07D3" else super(id)

func _spoken(n: int, d: Dictionary) -> void:           # HiCutscene n = scene 256 + n
	print("tibor: scene %d, healed %s, lithograph %s" % [256 + n, _flag(HEALED), _flag("4.1")])
	match n:
		10: _say_then(["07D7"] if _flag(HEALED) else ["07D5", "07D6"] if _flag("4.1") else ["07D4"], {})      # CSA_010A
		11: _say_then(["07D8", "07D9", "07DA", "07DB", "07DC"], {})      # CSA_010B
		38: _say_then(["07CD", "07CE", "07CF"], d)      # CSA_0126 .. 0128: Helga in her cave
		39: _say_then(["07D0", "07D1"], d)
		40: _say_then(["07D2"], slot.get(3, {}))
		41:                                            # CSA_0129: her spell is broken
			_no_dog()
			_say_then(["07D3"], {})

# ---- 802: she jumps on the wrong switch, the ball that was meant for him bounces on her head --------------------------------------------------------------------------------
func _her_at(p: Vector3) -> Dictionary:
	for q in people: if q.type == 63 and absf(q.pos.x - p.x) < 14.0 and absf(q.pos.y - p.y) < 14.0: return q
	return {}
func _under(d: Dictionary, p: Vector3) -> float:
	var g := super(d, p)
	if number == 802 and d.type == 74:
		var h := _her_at(p)
		if not h.is_empty(): g = maxf(g, h.pos.z + h.tall)
	return g

func _command(c: Array, d: Dictionary) -> bool:
	if c[0] == "HiCutscene" and int(c[1]) in [10, 11, 38, 39, 40, 41]:      # the program goes on when all is said (nothing moves meanwhile: acts.gd _update_acts)
		d.said = not d.get("said", false)
		if d.said: _spoken(int(c[1]), d)
		return d.said
	if c[0] in ["MoveDownTimed", "MoveUpTimed"]:      # 797: so many passes, whatever is in the way does not stop the clock (EB_MoveDownTimed)
		if d.left < 0.0: d.left = float(c[1])
		var part := minf(_tempo(), d.left)
		_shift(d, Vector3(0, 0, d.speed * part * (1.0 if c[0] == "MoveUpTimed" else -1.0)))
		d.left -= part
		return d.left > 0.001
	return super(c, d)

# ---- inside ---------------------------------------------------------------------------------------------------------------------------------------------------
const ELEVATOR := 0x0F
func _exits() -> void:
	if _is_tree() and _into_trunk(): return
	if _lift_up(): return
	super()

func _lift_up() -> bool:                    # on a lift, higher than the walls of the room (g_RoomMaxHeight), over a cell of the elevator's kind: the room above
	var to := int(data.get("climb", -1))
	if to < 0 or leaving != "" or walk_left > 0 or pos.z <= float(data.box[4]) or not floor_kind.get(Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0)), 0) in [7, ELEVATOR]: return false      # HandleFloorPit goes on into the elevator
	if not things.any(func(d): return d.on and d.type == 76 and _rides(d)): return false
	rises = true
	to_dun = to
	_leave(Areas.scene(to), Vector2.ZERO)
	return true

func _spawn_foes(base: String) -> void:
	if _is_inside() and _flag(HEALED):         # DoCustomRoomActions _Next23 / ContinueTreeWarpCheck: with the music of the trees every enemy is hidden from now on
		data.things = data.things.filter(func(e): return not fighters.has(int(e.type)))
	super(base)
