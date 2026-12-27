extends CanvasLayer
const Pad := preload("res://pad.gd")       # the controller that is being used
# The menu of the remake (user 2026-12-25: 'gerne angelehnt am Original, aber moderner'): Start / Esc.  As in the classic game a purple window with two columns and below it the bar Use / Equip / Options, golden corners round what is chosen
# and a line that says what it does.  New: our own 3D things instead of the pixel icons, the chosen one large and turning, at Equip Nigel himself in what he wears, the game darkened and blurred behind it.
# pad: stick / d-pad moves, A / X = ok, B = back, L1 / R1 = other page, Y = put the thing on a quick disc (up, right, off).   keys: arrows / WASD, Enter, Backspace, Q / E, F; Esc closes.
# place.gd opens it; `g` = the place, which knows the bag (journey.bag), uses the things (_quick) and has the armours (ARMOURS).
const Saves := preload("res://saves.gd")
const Look := preload("res://look.gd")
const PAGES := ["Use", "Equip", "Options"]
# in the order of the original: name, model, what it does
const THINGS := {
	"ekeeke": ["EkeEke", "massan_items/EkeEke.glb", "Restores HP, Friday revives you"], "dahl": ["Dahl", "room_things/Dahl.glb", "Restores HP completely"],
	"detox_grass": ["Detox Grass", "room_things/Detox_Grass.glb", "Cures poison"], "golden_statue": ["Golden Statue", "room_things/Golden_Statue.glb", "Fills the sword meter for a while"],
	"mind_repair": ["Mind Repair", "brunnen_things/Mind_Repair.glb", "Cures confusion"], "restoration": ["Restoration", "destel_things/Restoration.glb", "Cures every bad condition"], "gaia_statue": ["Statue of Gaia", "room_things/Gaia_Statue.glb", "Earthquake hits monsters nearby"], "key": ["Key", "shrine_key/Key.glb", "Opens locked doors"],
	"idol_stone": ["Idol Stone", "gumi_things/Idol_Stone.glb", "Opens the Swamp Shrine door"], "garlic": ["Garlic", "mir_things/Garlic.glb", "Makes Miro run from Nigel"],
	"armlet": ["Armlet", "kerker_things/Armlet.glb", "Breaks the Mir Tower barrier"], "red_jewel": ["Red Jewel", "mir_things/Purple_Jewel.glb", "Jewel for the Gola Eye"],
	"purple_jewel": ["Purple Jewel", "mir_things/Purple_Jewel.glb", "Jewel for the Gola Eye"], "lithograph": ["Lithograph", "thieves_things/Lithograph.glb", "Shows where the 5 jewels are"],
	"gola_eye": ["Eye of Gola", "", "For the goddess under the bridge"],
	"lantern": ["Lantern", "labyrinth_items/Lantern.glb", "Lights up a dark room for good"], "logs": ["Logs", "labyrinth_items/Logs.glb", "Make a raft on the river of the labyrinth"],
	"gola_nail": ["Gola's Nail", "labyrinth_items/Gola_Nail.glb", "One of three parts of Gola"], "gola_horn": ["Gola's Horn", "labyrinth_items/Gola_Horn.glb", "One of three parts of Gola"], "gola_fang": ["Gola's Fang", "labyrinth_items/Gola_Fang.glb", "One of three parts of Gola"],
	"venus_stone": ["Venus Stone", "labyrinth_items/Venus_Stone.glb", "A magic ring"],
	"anti_paralyze": ["Anti Paralyze", "klein_things/Anti_Paralyze.glb", "Cures paralysis"], "short_cake": ["Bunny Suit", "klein_things/Bunny_Suit.glb", "A present for Friday: she loves it or not"], "spell_book": ["Pink Book", "klein_things/Pink_Book.glb", "Not for children"],
	"death_statue": ["Death Statue", "klein_things/Death_Statue.glb", "Something baffling happens"], "oracle_stone": ["Bunny-chan", "klein_things/Bunny_Chan.glb", "Tells how much of the island you know"],
	"buyer_card": ["Buyer Card", "klein_things/Buyer_Card.glb", "Opens the storehouse at the docks"], "casino_ticket": ["Casino Ticket", "klein_things/Casino_Ticket.glb", "One visit to the Casino Arthurlier"],
	"blue_ribbon": ["Blue Ribbon", "blue_ribbon/Blue_Ribbon.glb", "Somebody dropped it at the castle"],
	"pawn_ticket": ["Pawn Ticket", "klein_things/Casino_Ticket.glb", "Turns Nigel's hearts into golds, once"],
	"safety_pass": ["Safety Pass", "", "Allows entry to Mercator"],
	"axe_magic": ["Axe Magic", "", "Lets the sword cut sacred trees"], "whistle": ["Einstein Whistle", "", "Lets Nigel talk with dogs"],
	"sun_stone": ["Sun Stone", "sun_lantern/Sun_Stone.glb", "The light of the lighthouse"], "saturn_stone": ["Saturn Stone", "", "A magic ring"]}
const USABLE := ["ekeeke", "dahl", "idol_stone", "garlic", "detox_grass", "restoration", "golden_statue", "gaia_statue", "whistle", "short_cake", "spell_book", "oracle_stone", "death_statue", "lantern", "logs", "gola_eye", "pawn_ticket", "mind_repair", "anti_paralyze"]      # what place.gd _quick knows; the others tell that nothing happens
const WORLD := ["idol_stone", "garlic", "gaia_statue", "whistle", "lantern", "logs", "gola_eye"]                         # work on the world: the menu closes first
const ARMOUR_NAMES := {"": ["Leather Breast", ""], "steel_breast": ["Steel Breast", "Takes 1/10 off every blow"], "chrome_breast": ["Chrome Breast", "Takes 1/5 off every blow"],
	"shell_breast": ["Shell Breast", "Takes 3/10 off every blow"], "hyper_breast": ["Hyper Breast", "Takes half off every blow"]}
const SETTINGS := "settings.json"
const VIOLET := Color(0x44 / 255.0, 0x22 / 255.0, 0x88 / 255.0)
const GOLD := Color(0.98, 0.80, 0.30)
const BLUR := """
shader_type canvas_item;
uniform sampler2D pic : hint_screen_texture, filter_linear_mipmap;
uniform float open = 0.0;
void fragment() {
	vec3 c = textureLod(pic, SCREEN_UV, 2.6 * open).rgb;
	COLOR = vec4(c * mix(1.0, 0.42, open), 1.0);
}
"""
var g: Node                            # the place
var page := 0
var inside := false                    # in the list (true) or on the bar (false)
var at := [0, 1, 0]                    # chosen entry of each page
var top := 0                           # first row that is seen (Use)
var t := 0.0
var open := 0.0
var say := ""                          # one line instead of the help (nothing happens ..)
var say_t := 0.0
var held := Vector2i.ZERO
var again := 0.0
var face: Control
var back: ColorRect
var pics := {}                         # model file -> texture of a SubViewport
var big: SubViewport                   # the large picture right
var big_what := "?"
var turner: Node3D
var glide := Rect2()                   # where the golden corners are now

class Face extends Control:
	var menu
	func _draw() -> void: menu._paint(self)

static func settings_file() -> String: return preload("res://where.gd").data().path_join(SETTINGS)
static func settings() -> Dictionary:
	var j = JSON.parse_string(FileAccess.get_file_as_string(settings_file())) if FileAccess.file_exists(settings_file()) else null
	return j if j is Dictionary else {}
static func use_settings() -> void:    # place.gd at the start of every place
	AudioServer.set_bus_volume_db(0, linear_to_db(maxf(float(settings().get("sound", 10)) / 10.0, 0.0001)))
static func keep(k: String, v) -> void:
	var s := settings()
	s[k] = v
	DirAccess.make_dir_recursive_absolute(settings_file().get_base_dir())
	var f := FileAccess.open(settings_file(), FileAccess.WRITE)
	if f: f.store_string(JSON.stringify(s))

func _ready() -> void:
	layer = 20
	process_mode = Node.PROCESS_MODE_ALWAYS
	back = ColorRect.new()
	back.set_anchors_preset(Control.PRESET_FULL_RECT)
	back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = BLUR
	back.material = m
	add_child(back)
	big = _stage(Vector2i(560, 760), true)
	face = Face.new()
	face.menu = self
	face.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(face)
	get_tree().paused = true
	for id in _mine(): _picture(THINGS[id][1], id)
	for a in g.ARMOURS: if a in _armours(): _picture(g.ARMOURS[a].file, "")
	for x in [1, 2, 3, 4]: if _has_boots(x): _picture(["brunnen_things/Healing_Boots", "brunnen_things/Fireproof_Boots", "labyrinth_items/Iron_Boots", "labyrinth_items/Spike_Boots"][x - 1] + ".glb", "")
	if g.journey.get("ring", "") != "": _picture("destel_things/%s_Stone.glb" % ("Moon" if g.journey.ring == "moon_stone" else "Mars"), "")
	_show_big()

# ---- what he has --------------------------------------------------------------------------------------------------------
func _mine() -> Array:
	var bag: Dictionary = g.journey.get("bag", {})
	return THINGS.keys().filter(func(k): return int(bag.get(k, 0)) > 0)

func _armours() -> Array:
	return [""] + g.ARMOURS.keys().filter(func(k): return k in g.journey.get("own", []) or k == g.journey.get("armour", ""))

func _rows() -> Array:                 # the page Options
	return ["Continue", "Sound", "Full Screen", "File Select", "Title" if Saves.can_go_back() else "Quit"]

# ---- small stages for the 3D pictures -------------------------------------------------------------------------------------
func _stage(size: Vector2i, always: bool) -> SubViewport:
	var v := SubViewport.new()
	v.size = size
	v.own_world_3d = true
	v.transparent_bg = true
	v.msaa_3d = Viewport.MSAA_4X
	v.render_target_update_mode = SubViewport.UPDATE_ALWAYS if always else SubViewport.UPDATE_ONCE
	var we := WorldEnvironment.new()
	we.environment = Environment.new()
	we.environment.background_mode = Environment.BG_CLEAR_COLOR
	we.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	we.environment.ambient_light_color = Color(0.80, 0.78, 0.95)
	we.environment.ambient_light_energy = 0.55
	we.environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	v.add_child(we)
	for l in [[Vector3(-38, -32, 0), 1.35, Color(1.0, 0.95, 0.86)], [Vector3(-12, 140, 0), 0.55, Color(0.70, 0.66, 1.0)]]:      # warm from the upper left as on the icons, a violet edge from behind
		var s := DirectionalLight3D.new()
		s.rotation_degrees = l[0]
		s.light_energy = l[1]
		s.light_color = l[2]
		v.add_child(s)
	var c := Camera3D.new()
	c.name = "Eye"
	c.projection = Camera3D.PROJECTION_ORTHOGONAL
	v.add_child(c)
	add_child(v)
	return v

func _box(n: Node3D) -> AABB:
	var b := AABB()
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		if not m.visible: continue
		var q := m.global_transform * m.get_aabb()
		b = q if b.size == Vector3.ZERO else b.merge(q)
	return b

func _aim(v: SubViewport, b: AABB, room := 1.12) -> void:
	var c: Camera3D = v.get_node("Eye")
	var aspect := float(v.size.x) / v.size.y
	var wide := Vector2(b.size.x, b.size.z).length()
	c.size = maxf(b.size.y * 1.04, wide / aspect) * room
	c.far = c.size * 20.0
	c.look_at_from_position(b.get_center() + Vector3(0, 0.42, 1.0).normalized() * c.size * 6.0, b.get_center())

func _load(file: String, id: String) -> Node3D:
	if file == "": return null
	var n: Node3D = g._model(preload("res://where.gd").assets(), {"file": file})
	if n and id == "red_jewel":            # the same stone in red
		for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
			for i in m.mesh.get_surface_count():
				var mat = m.get_active_material(i)
				if mat is BaseMaterial3D:
					var own := mat.duplicate() as BaseMaterial3D
					own.albedo_texture = null
					own.albedo_color = Color(0.86, 0.05, 0.10)
					own.emission = Color(0.55, 0.0, 0.03)
					m.set_surface_override_material(i, own)
	return n

func _picture(file: String, id: String) -> void:
	var key := file + id
	if file == "" or pics.has(key): return
	var n := _load(file, id)
	if n == null: return
	var v := _stage(Vector2i(168, 168), false)
	v.add_child(n)
	n.rotation.y = 0.45
	_aim(v, _box(n), 0.86)
	pics[key] = v.get_texture()

func _show_big() -> void:              # right: the chosen thing, or Nigel as he is dressed
	var what := ""
	if page == 0:
		var l := _mine()
		what = "item " + str(l[at[0]]) if not l.is_empty() and at[0] < l.size() else "none"
	elif page == 1: what = "nigel " + str(_shown_armour()) + "|" + str(g.journey.get("boots", ""))
	else: what = "nigel " + str(g.journey.get("armour", "")) + "|" + str(g.journey.get("boots", ""))
	if what == big_what: return
	big_what = what
	if turner: turner.queue_free()
	turner = Node3D.new()
	big.add_child(turner)
	if what.begins_with("item "):
		var id := what.trim_prefix("item ")
		var n := _load(THINGS[id][1], id)
		if n == null: return
		turner.add_child(n)
		var b := _box(n)
		n.position = -b.get_center()
		_aim(big, AABB(-b.size / 2.0, b.size), 1.35)
	elif what.begins_with("nigel "):
		var n: Node3D = g._model(preload("res://where.gd").assets(), {"file": g.nigel})
		if n == null: return
		turner.add_child(n)
		_dress(n, what.trim_prefix("nigel ").get_slice("|", 0))
		var ap: AnimationPlayer = g._find_player(n)
		if ap and ap.has_animation("Stand"):
			ap.get_animation("Stand").loop_mode = Animation.LOOP_LINEAR
			ap.play("Stand")
		_aim(big, AABB(Vector3(-11, -1.2, -9), Vector3(22, 34, 18)), 0.96)

func _dress(n: Node3D, what: String) -> void:      # as place.gd _wear, on the figure of the menu
	if g.journey.get("boots", "") != "": preload("res://shoes.gd").dress(n, true, g.journey.boots)
	if not g.ARMOURS.has(what): return
	var sk: Skeleton3D = n.find_children("*", "Skeleton3D", true, false)[0]
	var a: Node3D = g._model(preload("res://where.gd").assets(), {"file": g.ARMOURS[what].file})
	if a == null: return
	for m in n.find_children("*", "MeshInstance3D", true, false):
		if String(m.name).contains("Leather cuirass"): m.visible = false
	var on := BoneAttachment3D.new()
	on.bone_name = "Body"
	sk.add_child(on)
	on.add_child(a)
	a.transform = sk.get_bone_global_rest(sk.find_bone("Body")).affine_inverse() * Transform3D(Basis.from_scale(Vector3.ONE / g.ARMOUR_SHOP), g.ARMOUR_BASE)

func _shown_armour() -> String:
	var l := _slots()
	return l[clampi(at[1] - 1, 0, 4)] if inside and l[clampi(at[1] - 1, 0, 4)] in _armours() else g.journey.get("armour", "")

func _slots() -> Array: return [""] + g.ARMOURS.keys()

# ---- picture ------------------------------------------------------------------------------------------------------------
var plan: Array = Array(OS.get_environment("LANDSTALKER_GODOT_MENU").split(",", false))      # test aid: presses one after the other (up down left right ok back quick next prev close), "shot:name" = a picture in the folder of LANDSTALKER_GODOT_ROBOTDIR
var plan_n := 0
func _follow_plan() -> void:
	plan_n += 1
	if plan.is_empty() or plan_n < 40 or plan_n % 24 != 0: return
	var k: String = plan.pop_front()
	if k.begins_with("shot:"): get_viewport().get_texture().get_image().save_png(OS.get_environment("LANDSTALKER_GODOT_ROBOTDIR").path_join(k.substr(5) + ".png"))
	else: press(k)

func _process(dt: float) -> void:
	_follow_plan()
	t += dt
	open = minf(1.0, open + dt * 6.0)
	say_t = maxf(0.0, say_t - dt)
	(back.material as ShaderMaterial).set_shader_parameter("open", smoothstep(0.0, 1.0, open))
	if is_instance_valid(turner):
		turner.rotation.y = 0.35 + (t * 0.9 if big_what.begins_with("item ") else 0.30 * sin(t * 0.8))
	if held != Vector2i.ZERO:              # stick or key held: goes on
		again -= dt
		if again <= 0.0:
			again = 0.11
			press({Vector2i.UP: "up", Vector2i.DOWN: "down", Vector2i.LEFT: "left", Vector2i.RIGHT: "right"}[held])
	face.queue_redraw()

func _paint(ci: Control) -> void:
	var size := ci.get_viewport_rect().size
	var k := minf(size.x / 1280.0, size.y / 800.0)
	var off := (size - Vector2(1280, 800) * k) / 2.0 + Vector2(0, (1.0 - smoothstep(0.0, 1.0, open)) * 46.0 * k)
	ci.modulate.a = smoothstep(0.0, 1.0, open)
	ci.draw_set_transform(off, 0.0, Vector2(k, k))
	var v: Array = g._hud_values()
	var w := Look.hearts(ci, Vector2(70, 38), 3.6, v[0], v[1])
	Look.text(ci, Vector2(70 + w + 16, 72), "%d/%d" % [ceili(v[0] - 0.001), v[1]], 2.4)
	var golds := "%d" % v[2]
	Look.text(ci, Vector2(1176 - golds.length() * 19.2, 72), golds, 2.4, Color(1.0, 0.93, 0.72))
	_coin(ci, Vector2(1194, 60))
	Look.window(ci, Rect2(60, 100, 760, 500), 3.0)
	Look.window(ci, Rect2(836, 100, 384, 500), 3.0)
	Look.window(ci, Rect2(60, 616, 1160, 118), 3.0)
	_glow(ci, Vector2(1028, 340), 176.0)
	var tex := big.get_texture()
	ci.draw_texture_rect(tex, Rect2(850, 110, 356, 480), false)
	if big_what == "item safety_pass": _sheet(ci, Rect2(918, 215, 220, 270))
	var goal := Rect2()
	match page:
		0: goal = _paint_use(ci)
		1: goal = _paint_equip(ci)
		2: goal = _paint_options(ci)
	if inside and goal.size.x > 0.0:
		glide = goal if glide.size.x == 0.0 else Rect2(glide.position.lerp(goal.position, 0.35), glide.size.lerp(goal.size, 0.35))
		_corners(ci, glide)
	else: glide = Rect2()
	_paint_bar(ci)

func _coin(ci: Control, c: Vector2) -> void:
	for q in [[15.0, Color(0.03, 0.01, 0.06, 0.8)], [13.0, Color(0.55, 0.33, 0.06)], [11.4, Color(0.98, 0.78, 0.22)], [8.0, Color(0.87, 0.60, 0.12)], [6.8, Color(0.98, 0.80, 0.28)]]: ci.draw_circle(c, q[0], q[1], true, -1, true)

func _glow(ci: Control, c: Vector2, r: float) -> void:      # a soft light behind the large thing
	for i in 14: ci.draw_circle(c, r * (1.0 - i / 14.0), Color(0.62, 0.48, 1.0, 0.022), true, -1, true)

func _corners(ci: Control, r: Rect2) -> void:      # the golden corners of the original, drawn as smooth scrolls that breathe
	var b := r.grow(3.0 + 2.0 * sin(t * 5.0))
	for c in [[b.position, Vector2(1, 1)], [Vector2(b.end.x, b.position.y), Vector2(-1, 1)], [b.end, Vector2(-1, -1)], [Vector2(b.position.x, b.end.y), Vector2(1, -1)]]:
		var o: Vector2 = c[0]
		var d: Vector2 = c[1]
		for q in [[7.0, Color(0.20, 0.09, 0.02)], [4.0, GOLD]]:
			var p := PackedVector2Array()
			for i in 13:                       # from one arm round the corner to the other, both ends rolled in
				var a := PI / 2.0 * i / 12.0
				p.append(o + Vector2(9.0 - 9.0 * sin(a), 9.0 - 9.0 * cos(a)) * d)
			var line := PackedVector2Array([o + Vector2(26, 5) * d, o + Vector2(28, 1) * d, o + Vector2(23, -1) * d])
			line.append_array(PackedVector2Array([o + Vector2(9, 0) * d]))
			ci.draw_polyline(line, q[1], q[0], true)
			ci.draw_polyline(p, q[1], q[0], true)
			ci.draw_polyline(PackedVector2Array([o + Vector2(0, 9) * d, o + Vector2(-1, 23) * d, o + Vector2(1, 28) * d, o + Vector2(5, 26) * d]), q[1], q[0], true)

func _icon(ci: Control, key: String, r: Rect2, id := "") -> void:
	if pics.has(key): ci.draw_texture_rect(pics[key], r, false)
	else:                                  # no model yet: a sheet with a seal
		var s := StyleBoxFlat.new()
		s.bg_color = Color(0.93, 0.86, 0.68)
		s.set_corner_radius_all(5)
		ci.draw_style_box(s, r.grow_individual(-18, -10, -18, -10))
		for i in 3: ci.draw_line(r.position + Vector2(28, 26 + i * 9), r.position + Vector2(r.size.x - 28, 26 + i * 9), Color(0.45, 0.34, 0.22), 2.5, true)
		ci.draw_circle(r.position + r.size * Vector2(0.62, 0.72), 7.0, Color(0.75, 0.10, 0.12), true, -1, true)

func _sheet(ci: Control, r: Rect2) -> void:      # the pass large: a sheet with a red seal (no model yet)
	var s := StyleBoxFlat.new()
	s.bg_color = Color(0.93, 0.86, 0.68)
	s.border_color = Color(0.70, 0.56, 0.34)
	s.set_border_width_all(5)
	s.set_corner_radius_all(10)
	s.shadow_color = Color(0, 0, 0, 0.35)
	s.shadow_size = 10
	ci.draw_style_box(s, r)
	for i in 6: ci.draw_line(r.position + Vector2(34, 58 + i * 24), r.position + Vector2(r.size.x - (34 if i < 5 else 90), 58 + i * 24), Color(0.45, 0.34, 0.22), 4.0, true)
	for q in [[27.0, Color(0.55, 0.05, 0.08)], [23.0, Color(0.80, 0.12, 0.14)], [13.0, Color(0.62, 0.07, 0.10)]]: ci.draw_circle(r.end - Vector2(56, 52), q[0], q[1], true, -1, true)

func _paint_use(ci: Control) -> Rect2:
	var l := _mine()
	var goal := Rect2()
	if l.is_empty(): Look.text(ci, Vector2(250, 356), "The bag is empty", 2.6, Color(0.75, 0.70, 0.90))
	for i in l.size():
		var row: int = i / 2 - top
		if row < 0 or row > 4: continue
		var o := Vector2(84 + (i % 2) * 366, 116 + row * 95)
		var r := Rect2(o, Vector2(84, 84))
		if inside and i == at[0]:
			_bar(ci, Rect2(o + Vector2(-6, -3), Vector2(350, 90)))
			goal = r
		_icon(ci, str(THINGS[l[i]][1]) + str(l[i]), r)
		Look.text(ci, o + Vector2(98, 47), THINGS[l[i]][0], 2.1, Color.WHITE if inside and i == at[0] else Color(0.90, 0.89, 0.95), Vector2.ONE, 7.4)
		var n := int(g.journey.bag[l[i]])
		Look.text(ci, o + Vector2(98, 78), "x%d" % n, 1.9, GOLD)
		var q: int = g._quick_list().find(l[i])
		if q >= 0: _disc(ci, o + Vector2(172, 68), q)
	if top > 0: _tri(ci, Vector2(440, 108), -1)
	if (l.size() + 1) / 2 - top > 5: _tri(ci, Vector2(440, 590), 1)
	return goal

func _bar(ci: Control, r: Rect2) -> void:
	var s := StyleBoxFlat.new()
	s.bg_color = Color(0.55, 0.40, 0.95, 0.38)
	s.set_corner_radius_all(12)
	ci.draw_style_box(s, r)

func _tri(ci: Control, c: Vector2, way: int) -> void:
	var y := 3.0 * sin(t * 6.0)
	ci.draw_colored_polygon(PackedVector2Array([c + Vector2(-13, -7 * way + y), c + Vector2(13, -7 * way + y), c + Vector2(0, 9 * way + y)]), Color.WHITE)

func _disc(ci: Control, c: Vector2, k: int) -> void:      # it lies on a quick disc: which one
	ci.draw_circle(c, 14.0, Color(0.92, 0.92, 0.95), true, -1, true)
	ci.draw_circle(c, 12.0, Color(0.30, 0.26, 0.42), true, -1, true)
	var d := Vector2.UP if k == 0 else Vector2.RIGHT
	var q := d.orthogonal()
	ci.draw_colored_polygon(PackedVector2Array([c + d * 7.0, c - d * 4.5 + q * 6.5, c - d * 4.5 - q * 6.5]), Color.WHITE)

const LINES := ["Sword", "Breast", "Boots", "Ring"]
var eq := 1                           # the row he is in: 0 swords, 1 harnesses, 2 boots
const BOOTS := {"": "Leather Boots", "healing_boots": "Healing Boots", "fireproof_boots": "Fireproof Boots", "iron_boots": "Iron Boots", "spike_boots": "Spike Boots"}
func _has_boots(x: int) -> bool: return x == 0 or x < BOOTS.size() and int(g.journey.get("bag", {}).get(BOOTS.keys()[x], 0)) > 0
const SWORDS := {"": "Broad Sword", "magic_sword": "Magic Sword", "thunder_sword": "Thunder Sword", "ice_sword": "Ice Sword", "gaia_sword": "Gaia Sword"}
const SWORD_HUES := [Color.WHITE, Color(1.6, 0.52, 0.40), Color(0.75, 0.75, 1.7), Color(0.70, 1.25, 1.45), Color(0.80, 1.5, 0.70)]
func _has_sword(x: int) -> bool: return x == 0 or x < SWORDS.size() and int(g.journey.get("bag", {}).get(SWORDS.keys()[x], 0)) > 0
func _paint_equip(ci: Control) -> Rect2:
	var goal := Rect2()
	var own := _armours()
	for y in 4:
		var o := Vector2(84, 122 + y * 118)
		var name: String = [SWORDS[g.journey.get("sword", "")], ARMOUR_NAMES[_shown_armour()][0], BOOTS[g.journey.get("boots", "")], {"mars_stone": "Mars Stone", "moon_stone": "Moon Stone"}.get(g.journey.get("ring", ""), "None")][y]
		for j in name.split(" ").size(): Look.text(ci, o + Vector2(0, 42 + j * 30), name.split(" ")[j], 2.0)
		for x in 5:
			var r := Rect2(o + Vector2(168 + x * 108, 0), Vector2(100, 100))
			var has: bool = x == 0 and (y < 3 or g.journey.get("ring", "") != "") or y == 1 and _slots()[x] in own or y == 0 and _has_sword(x) or y == 2 and _has_boots(x)
			var on: bool = has and (y != 1 or _slots()[x] == g.journey.get("armour", "")) and (y != 0 or SWORDS.keys()[x] == g.journey.get("sword", "")) and (y != 2 or BOOTS.keys()[x] == g.journey.get("boots", ""))
			var s := StyleBoxFlat.new()
			s.bg_color = Color(0.58, 0.44, 0.95, 0.42) if on else Color(0.10, 0.03, 0.26, 0.55)
			s.border_color = GOLD if on else Color(0.55, 0.45, 0.85, 0.45)
			s.set_border_width_all(3 if on else 2)
			s.set_corner_radius_all(14)
			s.anti_aliasing_size = 1.0
			ci.draw_style_box(s, r)
			if inside and y == eq and x == at[1] - 1: goal = r
			if not has: ci.draw_circle(r.get_center(), 5.0, Color(0.55, 0.45, 0.85, 0.40), true, -1, true)
			elif y == 0 and g.hud and g.hud.icons.has("Sword"): ci.draw_texture_rect(g.hud.icons["Sword"], r.grow(-4), false, SWORD_HUES[x])
			elif y == 1 and x > 0: _icon(ci, g.ARMOURS[_slots()[x]].file, r.grow(-8))
			elif y == 3: _icon(ci, "destel_things/%s_Stone.glb" % ("Moon" if g.journey.get("ring", "") == "moon_stone" else "Mars"), r.grow(-8))
			elif y == 2 and x > 0: _icon(ci, ["brunnen_things/Healing_Boots", "brunnen_things/Fireproof_Boots", "labyrinth_items/Iron_Boots", "labyrinth_items/Spike_Boots"][x - 1] + ".glb", r.grow(-8))
			else: _leather(ci, r, y)
	return goal

func _leather(ci: Control, r: Rect2, y: int) -> void:      # what Nigel wears from the start: cut out of his own figure
	var key := "leather%d" % y
	if not pics.has(key):
		var n: Node3D = g._model(preload("res://where.gd").assets(), {"file": g.nigel})
		var v := _stage(Vector2i(200, 200), false)
		v.add_child(n)
		n.rotation.y = 0.45
		for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
			if y == 1: m.visible = String(m.name).contains("Leather cuirass") or String(m.name).contains("Pack straps")
			elif String(m.name).contains("Bare arm") or String(m.name).contains("cuffs"): m.visible = false
		if y == 1: _aim(v, _box(n), 0.92)
		else: _aim(v, AABB(Vector3(-5.2, 0, -2.6), Vector3(10.4, 7.0, 6.0)), 0.98)      # his feet
		pics[key] = v.get_texture()
	ci.draw_texture_rect(pics[key], r.grow(-6), false)

func _paint_options(ci: Control) -> Rect2:
	var goal := Rect2()
	var rows := _rows()
	for i in rows.size():
		var o := Vector2(130, 178 + i * 84)
		if inside and i == at[2]:
			_bar(ci, Rect2(100, o.y - 42, 680, 62))
			Look.arrow(ci, o + Vector2(-4, -12), 2.0, t)
		Look.text(ci, o + Vector2(12, 0), rows[i], 2.7)
		if rows[i] == "Sound":
			var n := int(settings().get("sound", 10))
			for j in 10:
				var s := StyleBoxFlat.new()
				s.bg_color = GOLD if j < n else Color(0.10, 0.03, 0.26, 0.7)
				s.set_corner_radius_all(4)
				ci.draw_style_box(s, Rect2(470 + j * 28, o.y - 12 - j * 1.6 - 12, 20, 20 + j * 3.2))
		elif rows[i] == "Full Screen": Look.text(ci, Vector2(470, o.y), "On" if _full() else "Off", 2.7, GOLD)
	return goal

func _full() -> bool: return DisplayServer.window_get_mode() in [DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]

func _help() -> String:
	if say_t > 0.0: return say
	if page == 0:
		var l := _mine()
		return THINGS[l[at[0]]][2] if at[0] < l.size() else ""
	if page == 1 and eq == 0: return ["The sword he came with", "Burns the enemy when charged", "Strikes the enemy with lightning when charged", "Locks the enemy in ice when charged"][at[1] - 1] if at[1] <= 4 and _has_sword(at[1] - 1) else "Not found yet"
	if page == 1 and eq == 2: return ["What Nigel set out in", "Heal Nigel while he walks", "Carry Nigel over lava unharmed", "Carry Nigel over spikes unharmed", "Do not slip on ice"][at[1] - 1] if at[1] <= BOOTS.size() and _has_boots(at[1] - 1) else "Not found yet"
	if page == 1 and not _slots()[at[1] - 1] in _armours(): return "Not found yet"
	if page == 1: return ARMOUR_NAMES[_shown_armour()][1] if _shown_armour() != "" else "What Nigel set out in"
	return ["Back to the game", "How loud everything is", "The whole screen or a window", "To the four save slots, what is not saved is lost", "Leave the remake, what is not saved is lost"][at[2]]

func _middle(ci: Control, y: float, s: String, u: float, col := Color(0.93, 0.93, 0.93)) -> void:
	Look.text(ci, Vector2(640 - s.length() * 7.6 * u / 2.0, y), s, u, col, Vector2.ONE, 7.6)

func _paint_bar(ci: Control) -> void:
	if not inside:
		for i in 3:
			var o := Vector2(190 + i * 350, 688)
			Look.text(ci, o, PAGES[i], 3.2, Color.WHITE if i == page else Color(0.70, 0.62, 0.92))
			if i == page: Look.arrow(ci, o + Vector2(-8, -15), 2.6, t)
	else:
		_middle(ci, 672, _help(), 2.6)
		var h := {0: "A Use    Y Quick button    B Back", 1: "A Wear    B Back", 2: "A Choose    B Back"}[page] as String
		_middle(ci, 712, h, 1.6, Color(0.72, 0.66, 0.92))

# ---- hands --------------------------------------------------------------------------------------------------------------
func _input(ev: InputEvent) -> void:
	var k := ""
	if ev is InputEventJoypadButton and Pad.mine(ev):
		var way: Vector2i = {JOY_BUTTON_DPAD_UP: Vector2i.UP, JOY_BUTTON_DPAD_DOWN: Vector2i.DOWN, JOY_BUTTON_DPAD_LEFT: Vector2i.LEFT, JOY_BUTTON_DPAD_RIGHT: Vector2i.RIGHT}.get(ev.button_index, Vector2i.ZERO)
		if way != Vector2i.ZERO: _hold(way if ev.pressed else Vector2i.ZERO)
		elif ev.pressed: k = {JOY_BUTTON_A: "ok", JOY_BUTTON_X: "ok", JOY_BUTTON_B: "back", JOY_BUTTON_START: "close", JOY_BUTTON_Y: "quick", JOY_BUTTON_LEFT_SHOULDER: "prev", JOY_BUTTON_RIGHT_SHOULDER: "next"}.get(ev.button_index, "")
	elif ev is InputEventKey and not ev.echo:
		var way: Vector2i = {KEY_UP: Vector2i.UP, KEY_W: Vector2i.UP, KEY_DOWN: Vector2i.DOWN, KEY_S: Vector2i.DOWN, KEY_LEFT: Vector2i.LEFT, KEY_A: Vector2i.LEFT, KEY_RIGHT: Vector2i.RIGHT, KEY_D: Vector2i.RIGHT}.get(ev.keycode, Vector2i.ZERO)
		if way != Vector2i.ZERO: _hold(way if ev.pressed else Vector2i.ZERO)
		elif ev.pressed: k = {KEY_ENTER: "ok", KEY_SPACE: "ok", KEY_BACKSPACE: "back", KEY_ESCAPE: "close", KEY_F: "quick", KEY_Q: "prev", KEY_E: "next"}.get(ev.keycode, "")
	elif ev is InputEventJoypadMotion and Pad.mine(ev) and ev.axis in [JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y]:
		var s := Vector2(Pad.axis(JOY_AXIS_LEFT_X), Pad.axis(JOY_AXIS_LEFT_Y))
		var way := Vector2i.ZERO
		if s.length() > (0.6 if held == Vector2i.ZERO else 0.4): way = Vector2i(signi(roundi(s.x * 2)), 0) if absf(s.x) > absf(s.y) else Vector2i(0, signi(roundi(s.y * 2)))
		if way != held: _hold(way)
	get_viewport().set_input_as_handled()
	press(k)

func _hold(way: Vector2i) -> void:
	held = way
	again = 0.38
	if way != Vector2i.ZERO: press({Vector2i.UP: "up", Vector2i.DOWN: "down", Vector2i.LEFT: "left", Vector2i.RIGHT: "right"}[way])

func _tell(s: String) -> void:
	say = s
	say_t = 1.8

func press(k: String) -> void:
	if k == "" or is_queued_for_deletion(): return
	var before := [page, inside, at.duplicate()]
	if k == "close": _close(); return
	if k in ["prev", "next"]:
		page = posmod(page + (1 if k == "next" else -1), 3)
		inside = false if page == 0 and _mine().is_empty() else inside
	elif not inside:
		if k in ["left", "right"]: page = posmod(page + (1 if k == "right" else -1), 3)
		elif k in ["ok", "up"] and not (page == 0 and _mine().is_empty()): inside = true
		elif k == "back": _close(); return
	elif k == "back": inside = false
	else:
		match page:
			0: _in_use(k)
			1: _in_equip(k)
			2: _in_options(k)
	if is_queued_for_deletion(): return
	at[0] = clampi(at[0], 0, maxi(0, _mine().size() - 1))
	if _mine().is_empty() and page == 0: inside = false
	top = clampi(top, at[0] / 2 - 4, at[0] / 2)
	if before != [page, inside, at]:
		t = 0.0 if not big_what.begins_with("item ") else t
		if not k in ["left", "right"] or page != 2: Look.sound(get_tree(), "select" if k == "ok" else "move")
		say_t = 0.0 if k != "ok" else say_t
	_show_big()

func _in_use(k: String) -> void:
	var l := _mine()
	match k:
		"left": if at[0] % 2 == 1: at[0] -= 1
		"right": if at[0] % 2 == 0 and at[0] + 1 < l.size(): at[0] += 1
		"up": if at[0] >= 2: at[0] -= 2
		"down":
			if at[0] + 2 < l.size(): at[0] += 2
			elif at[0] / 2 < (l.size() - 1) / 2: at[0] = l.size() - 1
			else: inside = false              # below the last row lies the bar
		"quick": _tell(g._quick_put(l[at[0]]))
		"ok":
			var id: String = l[at[0]]
			if not id in USABLE: _tell("Nothing happens here"); Look.sound(get_tree(), "move")
			elif id in WORLD:
				_close()
				g._quick(id)
			else:
				g._quick(id)
				_tell(g.item_says if g.item_says != "" else "%s used" % THINGS[id][0])
				g.item_says = ""

func _in_equip(k: String) -> void:      # so far there is only one sword, no ring: swords, armours and boots can be chosen
	match k:
		"left": at[1] = maxi(1, at[1] - 1)
		"right": at[1] = mini(5, at[1] + 1)
		"up": eq = maxi(0, eq - 1)
		"down":
			if eq < 2: eq += 1
			else: inside = false
		"ok" when eq == 0:
			if at[1] <= 4 and _has_sword(at[1] - 1):
				g.journey.sword = SWORDS.keys()[at[1] - 1]
				g.journey.charge = 0          # as the original: the charge begins anew (inventory1.asm)
				Look.sound(get_tree(), "select")
				_tell(SWORDS[g.journey.sword] + " in hand")
			else: _tell("Not found yet")
		"ok" when eq == 2:
			if at[1] <= BOOTS.size() and _has_boots(at[1] - 1):
				g.journey.boots = BOOTS.keys()[at[1] - 1]
				Look.sound(get_tree(), "select")
				_tell(BOOTS[g.journey.boots] + " put on")
			else: _tell("Not found yet")
		"ok":
			var a: String = _slots()[at[1] - 1]
			if a in _armours():
				g.journey.armour = a
				g._wear(a)
				Look.sound(get_tree(), "select")
				_tell(ARMOUR_NAMES[a][0] + " put on")
			else: _tell("Not found yet")

func _in_options(k: String) -> void:
	var row: String = _rows()[at[2]]
	match k:
		"up": at[2] = maxi(0, at[2] - 1)
		"down":
			if at[2] < _rows().size() - 1: at[2] += 1
			else: inside = false
		"left", "right":
			if row == "Sound":
				keep("sound", clampi(int(settings().get("sound", 10)) + (1 if k == "right" else -1), 0, 10))
				use_settings()
				Look.sound(get_tree(), "move")
			elif row == "Full Screen": _in_options("ok")
		"ok":
			match row:
				"Continue": _close()
				"Full Screen": DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if _full() else DisplayServer.WINDOW_MODE_FULLSCREEN)
				"File Select":
					get_tree().paused = false
					get_tree().change_scene_to_file.call_deferred("res://slots.tscn")
				"Title", "Quit":
					get_tree().paused = false
					Saves.leave(get_tree())

func _close() -> void:
	get_tree().paused = false
	queue_free()
