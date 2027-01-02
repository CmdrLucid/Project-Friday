extends CanvasLayer
const Pad := preload("res://pad.gd")       # the controller that is being used
# The menu of the remake (user 2026-12-25: 'gerne angelehnt am Original, aber moderner'): Start / Esc.  The purple windows and golden corners of the classic game, our own 3D things instead of the pixel icons, the chosen one large and
# turning, at Equip Nigel himself in what he wears, the game blurred behind it.  Since 2026-12-27 (user) the pages Use / Equip / Options are tabs above the list and the hand is in the list at once; supplies left, treasures right.
# pad: stick / d-pad moves, X = ok, B and A = back as in the classic menu ($00D3C6: there the jump button A leaves, the sword button X uses), L1 / R1 = other page, Y = put the thing on a quick disc (up, right, off).
# keys: arrows / WASD, Enter, Backspace, Q / E, F; Esc closes.
# place.gd opens it; `g` = the place, which knows the bag (journey.bag), uses the things (_quick) and has the armours (ARMOURS).
const Saves := preload("res://saves.gd")
const Look := preload("res://look.gd")
const PAGES := ["Use", "Equip", "Options", "Mods"]
const Songs := preload("res://songs.gd")
# in the order of the original: name, model, what it does
const THINGS := {
	"ekeeke": ["EkeEke", "massan_items/EkeEke.glb", "Restores HP, Friday revives you"], "dahl": ["Dahl", "room_things/Dahl.glb", "Restores HP completely"],
	"detox_grass": ["Detox Grass", "room_things/Detox_Grass.glb", "Cures poison"], "golden_statue": ["Golden Statue", "room_things/Golden_Statue.glb", "Fills the sword meter for a while"],
	"mind_repair": ["Mind Repair", "brunnen_things/Mind_Repair.glb", "Cures confusion"], "restoration": ["Restoration", "destel_things/Restoration.glb", "Cures poison, confusion and paralysis"], "gaia_statue": ["Statue of Gaia", "room_things/Gaia_Statue.glb", "Earthquake hits every enemy of the room"], "key": ["Key", "shrine_key/Key.glb", "Opens locked doors"],
	"idol_stone": ["Idol Stone", "gumi_things/Idol_Stone.glb", "Opens the Swamp Shrine door"], "garlic": ["Garlic", "mir_things/Garlic.glb", "Makes Miro run from Nigel"],
	"armlet": ["Armlet", "kerker_things/Armlet.glb", "Breaks the Mir Tower barrier"], "red_jewel": ["Red Jewel", "mir_things/Red_Jewel.glb", "Jewel for the Gola Eye"],
	"purple_jewel": ["Purple Jewel", "mir_things/Purple_Jewel.glb", "Jewel for the Gola Eye"], "lithograph": ["Lithograph", "thieves_things/Lithograph.glb", "Shows where the 5 jewels are"],
	"gola_eye": ["Eye of Gola", "labyrinth_items/Gola_Eye.glb", "For the goddess under the bridge"],
	"lantern": ["Lantern", "labyrinth_items/Lantern.glb", "Lights up a dark room for good"], "logs": ["Logs", "labyrinth_items/Logs.glb", "Make a raft on the river of the labyrinth"],
	"gola_nail": ["Gola's Nail", "labyrinth_items/Gola_Nail.glb", "One of three parts of Gola"], "gola_horn": ["Gola's Horn", "labyrinth_items/Gola_Horn.glb", "One of three parts of Gola"], "gola_fang": ["Gola's Fang", "labyrinth_items/Gola_Fang.glb", "One of three parts of Gola"],
	"venus_stone": ["Venus Stone", "labyrinth_items/Venus_Stone.glb", "A magic ring"],
	"anti_paralyze": ["Anti Paralyze", "klein_things/Anti_Paralyze.glb", "Cures paralysis"], "short_cake": ["Bunny Suit", "klein_things/Bunny_Suit.glb", "A present for Friday: she loves it or not"], "spell_book": ["Pink Book", "klein_things/Pink_Book.glb", "Not for children"],
	"death_statue": ["Death Statue", "klein_things/Death_Statue.glb", "Something baffling happens"], "oracle_stone": ["Bunny-chan", "klein_things/Bunny_Chan.glb", "Tells how much of the island you know"],
	"buyer_card": ["Buyer Card", "klein_things/Buyer_Card.glb", "Opens the storehouse at the docks"], "casino_ticket": ["Casino Ticket", "klein_things/Casino_Ticket.glb", "One visit to the Casino Arthurlier"],
	"blue_ribbon": ["Blue Ribbon", "blue_ribbon/Blue_Ribbon.glb", "Somebody dropped it at the castle"],
	"pawn_ticket": ["Pawn Ticket", "klein_things/Pawn_Ticket.glb", "Turns Nigel's hearts into golds, once"],
	"safety_pass": ["Safety Pass", "safety_pass/Safety_Pass.glb", "Allows entry to Mercator"],
	"axe_magic": ["Axe Magic", "ost_things/Axe_Magic.glb", "Lets the sword cut sacred trees"], "whistle": ["Einstein Whistle", "ost_things/Whistle.glb", "Lets Nigel talk with dogs"],
	"magic_staff": ["Magic Staff", "Heart of Diamond/Magic_Staff_Item.glb", "Rolls up small and hangs on Nigel's belt"],      # only in own worlds (staff.gd)
	"sun_stone": ["Sun Stone", "sun_lantern/Sun_Stone.glb", "The light of the lighthouse"], "saturn_stone": ["Saturn Stone", "", "A magic ring"]}
const USABLE := ["ekeeke", "dahl", "idol_stone", "garlic", "detox_grass", "restoration", "golden_statue", "gaia_statue", "whistle", "short_cake", "spell_book", "oracle_stone", "death_statue", "lantern", "logs", "gola_eye", "pawn_ticket", "mind_repair", "anti_paralyze"]      # what place.gd _quick knows; the others tell that nothing happens
const WORLD := ["idol_stone", "garlic", "gaia_statue", "whistle", "lantern", "logs", "gola_eye"]                         # work on the world: the menu closes first
const SUPPLIES := ["ekeeke", "dahl", "detox_grass", "golden_statue", "mind_repair", "restoration", "gaia_statue", "anti_paralyze", "key", "logs", "casino_ticket", "short_cake", "spell_book", "death_statue"]      # used up: left column with their number; the rest are treasures
const RINGS := ["mars_stone", "moon_stone", "saturn_stone", "venus_stone"]      # chosen at Equip
const RING_NAMES := {"mars_stone": "Mars Stone", "moon_stone": "Moon Stone", "saturn_stone": "Saturn Stone", "venus_stone": "Venus Stone"}
const RING_FILES := {"mars_stone": "destel_things/Mars_Stone.glb", "moon_stone": "destel_things/Moon_Stone.glb", "saturn_stone": "ost_things/Ring_Saturn.glb", "venus_stone": "labyrinth_items/Venus_Stone.glb"}
const ROWS := 5                         # rows of a column that are seen
const ARMOUR_NAMES := {"": ["Leather Breast", ""], "steel_breast": ["Steel Breast", "Takes 1/10 off every blow"], "chrome_breast": ["Chrome Breast", "Takes 1/5 off every blow"],
	"shell_breast": ["Shell Breast", "Takes 3/10 off every blow"], "hyper_breast": ["Hyper Breast", "Takes half off every blow"]}
const Flat := preload("res://flat.gd")
const SETTINGS := "settings.json"
const GOLD := Color(0.98, 0.80, 0.30)
const BLUR := """
shader_type canvas_item;
uniform sampler2D pic : hint_screen_texture, filter_linear_mipmap;
uniform float open = 0.0;
void fragment() {
	vec3 c = textureLod(pic, SCREEN_UV, 2.6 * open).rgb;
	COLOR = vec4(c * mix(1.0, 0.62, open), 1.0);
}
"""
var g: Node                            # the place
var page := 0
var at := [0, 1, 0, 0]                    # chosen entry of each page; Use: the column (0 supplies, 1 treasures)
var row := [0, 0]                      # Use: chosen row of each column
var top := [0, 0]                      # and the first one that is seen
var by_keys := false                   # the last press came from the keyboard: its keys are named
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
static var heard := false
static var shown := false
static func use_settings() -> void:    # place.gd at the start of every place, slots.gd
	Flat.on = Flat.wanted()
	var s := settings()
	for k in ["music", "effects"]:         # "sound" = the one loudness of before 2026-12-27
		var bus := AudioServer.get_bus_index(k.capitalize())
		if bus > 0: AudioServer.set_bus_volume_db(bus, linear_to_db(maxf(float(s.get(k, s.get("sound", 10))) / 10.0, 0.0001)))
	if not heard:                          # whatever makes a sound and is not music (those players say so themselves) is an effect
		heard = true
		(Engine.get_main_loop() as SceneTree).node_added.connect(func(n: Node) -> void:
			if (n is AudioStreamPlayer or n is AudioStreamPlayer3D) and n.bus == &"Master": n.bus = &"Effects")
	if not shown:                          # once in a run; what was never chosen stays as the program was started
		shown = true
		if s.has("display"): use_display()
		elif s.has("height"): use_height()
static func free_camera(test := false) -> bool:      # off = angle and distance of the original, he can only turn it (user 2026-12-29); test runs keep the free one, their recipes name angles
	var e := OS.get_environment("LANDSTALKER_GODOT_FREECAM")      # test aid: 0 = camera of the original, 1 = free camera, whatever the settings say
	return e == "1" if e != "" else test or bool(settings().get("free_camera", false))
static func camera() -> float: return float(settings().get("camera", 5)) / 5.0
# Window / Borderless / Full Screen, and how fine the picture is: in a window its size, else the 3D picture is drawn smaller and enlarged (FSR), the writing stays sharp
const DISPLAYS := ["Window", "Borderless", "Full Screen"]
const MODES := [DisplayServer.WINDOW_MODE_WINDOWED, DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]
static func display() -> int:            # what was chosen (in game mode, gamescope, the window never says that it is full), else as the program was started
	return clampi(int(settings().get("display", maxi(0, MODES.find(DisplayServer.window_get_mode())))), 0, 2)
static func use_display() -> void:
	DisplayServer.window_set_mode(MODES[clampi(int(settings().get("display", 0)), 0, 2)])
	use_height.call_deferred()
static func screen() -> Vector2i: return DisplayServer.screen_get_size(DisplayServer.window_get_current_screen())
static func heights() -> Array:
	var h: Array = [540, 600, 720, 800, 900, 1080, 1440, 1800].filter(func(x): return x < screen().y)
	return h + [screen().y]
static func height() -> int:            # the one of the list that is meant
	var want := int(settings().get("height", DisplayServer.window_get_size().y if display() == 0 else screen().y))
	return heights().reduce(func(a, b): return a if absi(a - want) <= absi(b - want) else b)
static func size_of(h: int) -> Vector2i: return Vector2i(roundi(float(screen().x) * h / screen().y), h)
static func use_height() -> void:
	var root := (Engine.get_main_loop() as SceneTree).root
	var part := 1.0
	if display() == 0:
		if settings().has("height"):
			var size := size_of(height())
			DisplayServer.window_set_size(size)
			DisplayServer.window_set_position(DisplayServer.screen_get_position(DisplayServer.window_get_current_screen()) + (screen() - size) / 2)
	else: part = float(height()) / screen().y
	root.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR if part < 0.999 else Viewport.SCALING_3D_MODE_BILINEAR
	root.scaling_3d_scale = part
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
	Look.sound(get_tree(), "menu_open")
	for id in _mine(): _picture(THINGS[id][1], id)
	for a in g.ARMOURS: if a in _armours(): _picture(g.ARMOURS[a].file, "")
	for x in 5: if _has_boots(x): _picture(BOOT_FILES[x], "")
	for k in RINGS: if _has_ring(k): _picture(RING_FILES[k], "")
	if _side(0).is_empty(): at[0] = 1
	_show_big()

# ---- what he has --------------------------------------------------------------------------------------------------------
func _mine() -> Array:
	var bag: Dictionary = g.journey.get("bag", {})
	return THINGS.keys().filter(func(k): return int(bag.get(k, 0)) > 0 and not k in RINGS)

func _side(c: int) -> Array: return _mine().filter(func(k): return (k in SUPPLIES) == (c == 0))
func _chosen() -> String:              # the thing his hand is on
	var l := _side(at[0])
	return l[clampi(row[at[0]], 0, l.size() - 1)] if not l.is_empty() else ""
func _has_ring(k: String) -> bool: return int(g.journey.get("bag", {}).get(k, 0)) > 0 or g.journey.get("ring", "") == k

func _armours() -> Array:
	return [""] + g.ARMOURS.keys().filter(func(k): return k in g.journey.get("own", []) or k == g.journey.get("armour", ""))

const BuildMode := preload("res://build_mode.gd")
func _rows() -> Array:                 # the page Options
	return ["Continue", "Music", "Effects", "Jump Sound", "Display", "Resolution", "Camera", "Freecam", "Classic Heights", "Drop Shadow", "Gaia Effect", "Vibration"] + (["Build Mode"] if BuildMode.possible(g) else []) + ["File Select", "Title" if Saves.can_go_back() else "Quit"]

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

func _load(file: String) -> Node3D:
	if file == "": return null
	return g._model(preload("res://where.gd").assets(), {"file": file})

func _jewel_light(v: SubViewport, n: Node3D, id: String) -> void:
	if id not in ["red_jewel", "purple_jewel"]: return
	# Keep the halo behind the entire cut, including the tip nearest the camera.
	# It belongs to the item but stays still as the facets turn.
	var halo := Sprite3D.new()
	var glow := GradientTexture2D.new()
	glow.fill = GradientTexture2D.FILL_RADIAL
	glow.fill_from = Vector2(0.5, 0.5)
	glow.fill_to = Vector2(1.0, 0.5)
	glow.gradient = Gradient.new()
	glow.gradient.offsets = PackedFloat32Array([0.0, 0.39, 0.70, 1.0])
	glow.gradient.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, .9), Color(.79, .92, 1, .42), Color(.65, .81, 1, 0)])
	halo.texture = glow
	halo.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	halo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	halo.pixel_size = 14.0 / glow.width
	halo.top_level = true
	n.add_child(halo)
	var eye: Camera3D = v.get_node("Eye")
	halo.global_position = eye.global_transform * Vector3(0, 0, -8.0 * eye.size)

func _picture(file: String, id: String) -> void:
	var key := file + id
	if file == "" or pics.has(key): return
	var n := _load(file)
	if n == null: return
	var v := _stage(Vector2i(168, 168), false)
	v.add_child(n)
	if id == "blue_ribbon" or id.begins_with("gola_"):
		n.rotation.x = -0.32
	else:
		n.rotation.y = -0.30 if id == "axe_magic" else 0.45
	var margin := 1.02 if id == "lithograph" else 0.86
	if id in ["red_jewel", "purple_jewel"]: margin = 1.14
	_aim(v, _box(n), margin)
	_jewel_light(v, n, id)
	pics[key] = v.get_texture()

func _show_big() -> void:              # right: the chosen thing, or Nigel as he is dressed
	var what := ""
	if page == 0:
		what = "item " + _chosen() if _chosen() != "" else "none"
	elif page == 3: what = "none"
	elif page == 1: what = "nigel " + str(_shown_armour()) + "|" + str(g.journey.get("boots", "")) + "|" + str(g.journey.get("sword", ""))
	else: what = "nigel " + str(g.journey.get("armour", "")) + "|" + str(g.journey.get("boots", "")) + "|" + str(g.journey.get("sword", ""))
	if what == big_what: return
	big_what = what
	if turner: turner.queue_free()
	turner = Node3D.new()
	big.add_child(turner)
	if what.begins_with("item "):
		var id := what.trim_prefix("item ")
		var n := _load(THINGS[id][1])
		if n == null: return
		turner.add_child(n)
		if id == "blue_ribbon" or id.begins_with("gola_"): n.rotation.x = -0.30
		var b := _box(n)
		n.position = -b.get_center()
		_aim(big, AABB(-b.size / 2.0, b.size), 1.35)
		_jewel_light(big, n, id)
		back_off = 1.0
	elif what.begins_with("nigel "):
		var n: Node3D = g._model(preload("res://where.gd").assets(), {"file": g.nigel})
		if n == null: return
		turner.add_child(n)
		_dress(n, what.trim_prefix("nigel ").get_slice("|", 0))
		var ap: AnimationPlayer = g._find_player(n)
		if ap and ap.has_animation("Stand"):
			ap.get_animation("Stand").loop_mode = Animation.LOOP_LINEAR
			ap.play("Stand")
		mover = ap
		_aim(big, AABB(Vector3(-11, -1.2, -9), Vector3(22, 34, 18)), 0.96)
	near = (big.get_node("Eye") as Camera3D).size

var mover: AnimationPlayer             # Nigel in the menu
var hop := -1.0
var near := 30.0                       # how much the camera of the large picture sees
var back_off := 1.0
func _pleased(sword: bool) -> void:     # he has put something on: a stroke with the new sword, else a small hop
	if not is_instance_valid(mover): return
	if not sword:
		hop = 0.0
		return
	mover.play("SlashDown", 0.08)          # from above: the sideways stroke leaves the picture
	mover.queue("Stand")

func _dress(n: Node3D, what: String) -> void: preload("res://wardrobe.gd").dress(n, what, g.journey.get("boots", ""), g.journey.get("sword", ""), preload("res://staff.gd").found(g.journey))

func _shown_armour() -> String:
	var l := _slots()
	return l[clampi(at[1] - 1, 0, 4)] if page == 1 and eq == 1 and l[clampi(at[1] - 1, 0, 4)] in _armours() else g.journey.get("armour", "")

func _slots() -> Array: return [""] + g.ARMOURS.keys()

# ---- picture ------------------------------------------------------------------------------------------------------------
var plan: Array = Array(OS.get_environment("LANDSTALKER_GODOT_MENU").split(",", false))      # test aid: presses one after the other (up down left right ok back quick next prev close), "shot:name" = a picture in the folder of LANDSTALKER_GODOT_ROBOTDIR
var plan_n := 0
var plan_step := maxi(1, int(OS.get_environment("LANDSTALKER_GODOT_MENU_STEP"))) if OS.get_environment("LANDSTALKER_GODOT_MENU_STEP") != "" else 24      # test aid: passes between two presses of LANDSTALKER_GODOT_MENU
func _follow_plan() -> void:
	plan_n += 1
	if plan.is_empty() or plan_n < 40 or plan_n % plan_step != 0: return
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
		if big_what.begins_with("item gola_") or big_what in ["item axe_magic", "item lithograph", "item safety_pass", "item whistle", "item blue_ribbon"]:      # keep their decorated faces in sight
			turner.rotation.y = 0.38 * sin(t * 0.8)
		else:
			turner.rotation.y = 0.35 + (t * 0.9 if big_what.begins_with("item ") else 0.30 * sin(t * 0.8))
		if hop >= 0.0: hop += dt / 0.34
		turner.position.y = 2.6 * sin(PI * minf(hop, 1.0)) if hop >= 0.0 else 0.0
		if hop >= 1.0: hop = -1.0
		var far := 1.42 if is_instance_valid(mover) and mover.current_animation == "SlashDown" else 1.0      # one step back, so that feet and blade stay in the picture
		back_off = lerpf(back_off, far, 1.0 - exp(-dt * (16.0 if far > 1.0 else 6.0)))
		(big.get_node("Eye") as Camera3D).size = near * back_off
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
	var w := Look.hearts(ci, Vector2(70, 24), 3.6, v[0], v[1])
	Look.text(ci, Vector2(70 + w + 16, 58), "%d/%d" % [ceili(v[0] - 0.001), v[1]], 2.4, Color(0.93, 0.93, 0.93), Vector2.ONE, 0.0)
	var golds := "%d" % v[2]
	Look.text(ci, Vector2(1170 - Look.wide(golds, 2.4), 58), golds, 2.4, Color(1.0, 0.93, 0.72), Vector2.ONE, 0.0)
	_coin(ci, Vector2(1194, 46))
	_tabs(ci)
	Look.window(ci, Rect2(60, 126, 760, 500), 3.0, true, true)
	Look.window(ci, Rect2(836, 126, 384, 500), 3.0, true, true)
	Look.window(ci, Rect2(60, 640, 1160, 112), 3.0, true, true)
	_glow(ci, Vector2(1028, 366), 176.0)
	ci.draw_texture_rect(big.get_texture(), Rect2(850, 136, 356, 480), false)
	var goal := Rect2()
	match page:
		0: goal = _paint_use(ci)
		1: goal = _paint_equip(ci)
		2: _paint_options(ci)
		3: _paint_mods(ci)
	if goal.size.x > 0.0:
		glide = goal if glide.size.x == 0.0 else Rect2(glide.position.lerp(goal.position, 0.35), glide.size.lerp(goal.size, 0.35))
		_corners(ci, glide)
	else: glide = Rect2()
	_paint_help(ci)

func _tabs(ci: Control) -> void:        # the four pages, L1 / R1 at both ends
	_button(ci, Vector2(92, 101), "Q" if by_keys else "L1")
	for i in PAGES.size():
		var r := Rect2(126 + i * 149, 82, 142, 40)
		var s := StyleBoxFlat.new()
		s.bg_color = Color(0.36, 0.24, 0.66, 0.95) if i == page else Color(Look.BOX, 0.70)
		s.border_color = Color(0.93, 0.93, 0.93) if i == page else Color(0.55, 0.45, 0.85, 0.45)
		s.set_border_width_all(3 if i == page else 2)
		s.set_corner_radius_all(12)
		ci.draw_style_box(s, r)
		Look.text(ci, Vector2(r.get_center().x - Look.wide(PAGES[i], 2.2) / 2.0, 111), PAGES[i], 2.2, Color.WHITE if i == page else Color(0.72, 0.64, 0.93), Vector2.ONE, 0.0)
	_button(ci, Vector2(746, 101), "E" if by_keys else "R1")

func _button(ci: Control, c: Vector2, what: String) -> float:      # a button of the pad or a key, c = its middle; returns its width
	var w := maxf(30.0, Look.wide(what, 1.5) + 18.0)
	var r := Rect2(c - Vector2(w, 30) / 2.0, Vector2(w, 30))
	for q in [[0.0, Color(0.92, 0.92, 0.95)], [2.0, Color(0.30, 0.26, 0.42)]]:
		var s := StyleBoxFlat.new()
		s.bg_color = q[1]
		s.set_corner_radius_all(roundi((7.0 if by_keys or what.length() > 1 else 15.0) - q[0]))
		ci.draw_style_box(s, r.grow(-q[0]))
	Look.text(ci, Vector2(c.x - Look.wide(what, 1.5) / 2.0, c.y + 8.0), what, 1.5, Color.WHITE, Vector2.ONE, 0.0)
	return w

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

func _paint_use(ci: Control) -> Rect2:
	var goal := Rect2()
	for c in 2:
		var l := _side(c)
		var x := 84 + c * 366
		Look.text(ci, Vector2(x, 160), ["Supplies", "Treasures"][c], 1.6, Color(0.72, 0.64, 0.93), Vector2.ONE, 0.0)
		ci.draw_line(Vector2(x, 169), Vector2(x + 340, 169), Color(0.55, 0.45, 0.85, 0.45), 2.0)
		if l.is_empty(): Look.text(ci, Vector2(x, 212), "Nothing yet", 2.0, Color(0.60, 0.54, 0.78), Vector2.ONE, 0.0)
		for i in range(top[c], mini(l.size(), top[c] + ROWS)):
			var o := Vector2(x, 178 + (i - top[c]) * 87)
			var r := Rect2(o, Vector2(80, 80))
			var on: bool = c == at[0] and i == row[c]
			if on:
				_bar(ci, Rect2(o + Vector2(-6, -3), Vector2(350, 86)))
				goal = r
			_icon(ci, str(THINGS[l[i]][1]) + str(l[i]), r)
			var n := int(g.journey.bag[l[i]])
			var q: int = g._quick_list().find(l[i])
			var low: bool = c == 0 or n > 1 or q >= 0      # a second line below the name
			Look.text(ci, o + Vector2(94, 38 if low else 53), THINGS[l[i]][0], 2.1, Color.WHITE if on else Color(0.90, 0.89, 0.95), Vector2.ONE, 0.0)
			if c == 0 or n > 1: Look.text(ci, o + Vector2(94, 70), "x%d" % n, 1.9, GOLD, Vector2.ONE, 0.0)
			if q >= 0: _disc(ci, o + Vector2(168 if c == 0 or n > 1 else 108, 60), q)
		if top[c] > 0: _tri(ci, Vector2(x + 328, 155), -1)
		if l.size() > top[c] + ROWS: _tri(ci, Vector2(x + 328, 610), 1)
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
const BOOT_FILES := ["brunnen_things/Leather_Boots.glb", "brunnen_things/Healing_Boots.glb", "brunnen_things/Fireproof_Boots.glb", "labyrinth_items/Iron_Boots.glb", "labyrinth_items/Spike_Boots.glb"]      # recipes/worn_boots.py
func _has_boots(x: int) -> bool: return x == 0 or x < BOOTS.size() and int(g.journey.get("bag", {}).get(BOOTS.keys()[x], 0)) > 0
const SWORDS := {"": "Broad Sword", "magic_sword": "Magic Sword", "thunder_sword": "Thunder Sword", "ice_sword": "Ice Sword", "gaia_sword": "Gaia Sword"}
const SWORD_HUES := [Color.WHITE, Color(1.6, 0.52, 0.40), Color(0.75, 0.75, 1.7), Color(0.70, 1.25, 1.45), Color(0.80, 1.5, 0.70)]
func _has_sword(x: int) -> bool: return x == 0 or x < SWORDS.size() and int(g.journey.get("bag", {}).get(SWORDS.keys()[x], 0)) > 0
func _has(y: int, x: int) -> bool:      # Equip: row, place
	match y:
		0: return _has_sword(x)
		1: return _slots()[x] in _armours()
		2: return _has_boots(x)
	return x < RINGS.size() and _has_ring(RINGS[x])
func _worn(y: int, x: int) -> bool:
	if not _has(y, x): return false
	match y:
		0: return SWORDS.keys()[x] == g.journey.get("sword", "")
		1: return _slots()[x] == g.journey.get("armour", "")
		2: return BOOTS.keys()[x] == g.journey.get("boots", "")
	return RINGS[x] == g.journey.get("ring", "")

func _paint_equip(ci: Control) -> Rect2:
	var goal := Rect2()
	for y in 4:
		var o := Vector2(84, 148 + y * 118)
		var name: String = [SWORDS[g.journey.get("sword", "")], ARMOUR_NAMES[_shown_armour()][0], BOOTS[g.journey.get("boots", "")], RING_NAMES.get(g.journey.get("ring", ""), "None")][y]
		var words := name.split(" ")
		for j in words.size(): Look.text(ci, o + Vector2(0, 42 + j * 30 + (15 if words.size() == 1 else 0)), words[j], 2.0, Color(0.93, 0.93, 0.93), Vector2.ONE, 0.0)
		for x in 5 if y < 3 else RINGS.size():
			var r := Rect2(o + Vector2(168 + x * 108, 0), Vector2(100, 100))
			var on := _worn(y, x)
			var s := StyleBoxFlat.new()
			s.bg_color = Color(0.58, 0.44, 0.95, 0.42) if on else Color(0.10, 0.03, 0.26, 0.55)
			s.border_color = GOLD if on else Color(0.55, 0.45, 0.85, 0.45)
			s.set_border_width_all(3 if on else 2)
			s.set_corner_radius_all(14)
			s.anti_aliasing_size = 1.0
			ci.draw_style_box(s, r)
			if y == eq and x == at[1] - 1: goal = r
			if not _has(y, x): ci.draw_circle(r.get_center(), 5.0, Color(0.55, 0.45, 0.85, 0.40), true, -1, true)
			elif y == 0 and g.hud and g.hud.icons.has("Sword"): ci.draw_texture_rect(g.hud.icons["Sword"], r.grow(-4), false, SWORD_HUES[x])
			elif y == 1 and x > 0: _icon(ci, g.ARMOURS[_slots()[x]].file, r.grow(-8))
			elif y == 3: _icon(ci, RING_FILES[RINGS[x]], r.grow(-8))
			elif y == 2: _icon(ci, BOOT_FILES[x], r.grow(-8))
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
			m.visible = String(m.name).contains("Leather cuirass") or String(m.name).contains("Pack straps")
		_aim(v, _box(n), 0.92)
		pics[key] = v.get_texture()
	ci.draw_texture_rect(pics[key], r.grow(-6), false)

func _paint_options(ci: Control) -> void:
	var rows := _rows()
	for i in rows.size():
		var o := Vector2(120, 166 + i * (37 if rows.size() < 14 else 34 if rows.size() < 15 else 31))      # fourteen rows, with the Build Mode fifteen
		var on: bool = i == at[2]
		if on: _bar(ci, Rect2(80, o.y - 32, 720, 42))
		Look.text(ci, o, rows[i], 2.3, Color.WHITE if on else Color(0.90, 0.89, 0.95), Vector2.ONE, 0.0)
		var v := ""
		match rows[i]:
			"Music", "Effects", "Camera": _steps(ci, Vector2(430, o.y), _level(rows[i]))
			"Display": v = DISPLAYS[display()]
			"Resolution":
				var z := size_of(height())
				v = "%d x %d" % [z.x, z.y]
			"Vibration": v = "On" if g.feel.rumble else "Off"
			"Freecam": v = "On" if g.free_cam else "Off"
			"Classic Heights": v = "On" if Flat.on else "Off"
			"Jump Sound": v = "On" if g.jump_sound else "Off"
			"Drop Shadow": v = "On" if g.drop_shadow else "Off"
			"Gaia Effect": v = "Live" if g.live_gaia else "Original"
		if v != "": Look.text(ci, Vector2(430, o.y), v, 2.3, GOLD, Vector2.ONE, 0.0)
		if on and (v != "" or rows[i] in LEVELS):      # can be turned with left / right
			for d in [-1, 1]:
				var c := Vector2(408 if d < 0 else 780, o.y - 12)
				ci.draw_colored_polygon(PackedVector2Array([c + Vector2(6 * d, 0), c + Vector2(-5 * d, -9), c + Vector2(-5 * d, 9)]), Color.WHITE)

const LEVELS := {"Music": "music", "Effects": "effects", "Camera": "camera"}
func _level(k: String) -> int: return int(settings().get(LEVELS[k], 5 if k == "Camera" else settings().get("sound", 10)))
func _steps(ci: Control, o: Vector2, n: int) -> void:
	for j in 10:
		var s := StyleBoxFlat.new()
		s.bg_color = GOLD if j < n else Color(0.10, 0.03, 0.26, 0.7)
		s.set_corner_radius_all(4)
		ci.draw_style_box(s, Rect2(o.x + j * 28, o.y - 20 - j * 1.1, 20, 16 + j * 2.2))

func _help() -> String:
	if say_t > 0.0: return say
	if page == 3: return _help_mods()
	var x: int = at[1] - 1
	if page == 0: return THINGS[_chosen()][2] if _chosen() != "" else "The bag is empty"
	if page == 1:
		if not _has(eq, x): return "Not found yet"
		match eq:
			0: return ["The sword he came with", "Burns the enemy when charged", "Strikes the enemy with lightning when charged", "Sends out a whirlwind of ice when charged", "Shakes the ground when charged"][x]
			1: return ARMOUR_NAMES[_shown_armour()][1] if _shown_armour() != "" else "What Nigel set out in"
			2: return ["What Nigel set out in", "Heal Nigel while he walks", "Carry Nigel over lava unharmed", "Carry Nigel over spikes unharmed", "Do not slip on ice"][x]
		return ["Keeps poison and paralysis away", "Keeps confusion and curses away", "The sword charges twice as fast", "The sword charges three times as fast"][x]
	return {"Continue": "Back to the game", "Music": "How loud the music is", "Effects": "How loud voices and effects are", "Display": "A window, borderless or the full screen",
		"Resolution": "Smaller runs faster, larger looks finer", "Camera": "How fast the right stick turns the view", "Freecam": "Off: view of the classic game, turn it and zoom out", "Classic Heights": "Steps, walls and houses as low as drawn in the classic game", "Drop Shadow": "A round shadow under Nigel shows where he lands", "Gaia Effect": "Original: all stands still while the stones fall", "Vibration": "The controller shakes when a blow lands", "Jump Sound": "The sound when Nigel jumps, as in the classic game",
		"Build Mode": "Change this room yourself, also with a click of the left stick", "File Select": "To the four save slots, what is not saved is lost"}.get(_rows()[at[2]], "Leave the remake, what is not saved is lost")

func _paint_help(ci: Control) -> void:
	var s := _help()
	Look.text(ci, Vector2(640 - Look.wide(s, 2.5) / 2.0, 690), s, 2.5, Color(0.93, 0.93, 0.93), Vector2.ONE, 0.0)
	var l := [["X", "Enter", ["Use", "Wear", "Choose", "Choose" if at[3] == 0 else ("Stop" if heard_now >= 0 else "Listen")][page]], ["B", "Back", "Back"]]
	if page == 0: l.insert(1, ["Y", "F", "Quick button"])
	if page == 0 and _chosen() == "": l = [l[2]]
	if page == 3 and at[3] > 0 and not Songs.chosen(Songs.PIECES[at[3] - 1][0]).is_empty(): l.insert(1, ["Y", "F", "Volume"])
	var name := func(q: Array) -> String: return q[1] if by_keys else q[0]
	var all := -34.0
	for q in l: all += maxf(30.0, Look.wide(name.call(q), 1.5) + 18.0) + 10.0 + Look.wide(q[2], 1.7) + 34.0
	var x := 640.0 - all / 2.0
	for q in l:
		var w := maxf(30.0, Look.wide(name.call(q), 1.5) + 18.0)
		_button(ci, Vector2(x + w / 2.0, 722), name.call(q))
		Look.text(ci, Vector2(x + w + 10.0, 731), q[2], 1.7, Color(0.78, 0.72, 0.95), Vector2.ONE, 0.0)
		x += w + 10.0 + Look.wide(q[2], 1.7) + 34.0

# ---- hands --------------------------------------------------------------------------------------------------------------
func _input(ev: InputEvent) -> void:
	var k := ""
	if ev is InputEventKey or ev is InputEventJoypadButton: by_keys = ev is InputEventKey
	if ev is InputEventJoypadButton and Pad.mine(ev):
		var way: Vector2i = {JOY_BUTTON_DPAD_UP: Vector2i.UP, JOY_BUTTON_DPAD_DOWN: Vector2i.DOWN, JOY_BUTTON_DPAD_LEFT: Vector2i.LEFT, JOY_BUTTON_DPAD_RIGHT: Vector2i.RIGHT}.get(ev.button_index, Vector2i.ZERO)
		if way != Vector2i.ZERO: _hold(way if ev.pressed else Vector2i.ZERO)
		elif ev.pressed: k = {JOY_BUTTON_X: "ok", JOY_BUTTON_A: "back", JOY_BUTTON_B: "back", JOY_BUTTON_START: "close", JOY_BUTTON_Y: "quick", JOY_BUTTON_LEFT_SHOULDER: "prev", JOY_BUTTON_RIGHT_SHOULDER: "next"}.get(ev.button_index, "")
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
	var before := [page, at.duplicate(), row.duplicate(), eq]
	if k in ["close", "back"]: _close(); return
	if k in ["prev", "next"]: page = posmod(page + (1 if k == "next" else -1), PAGES.size())
	else:
		match page:
			0: _in_use(k)
			1: _in_equip(k)
			2: _in_options(k)
			3: _in_mods(k)
	if is_queued_for_deletion(): return
	if _side(at[0]).is_empty() and not _side(1 - at[0]).is_empty(): at[0] = 1 - at[0]      # the last one of a column is used up
	for c in 2:
		row[c] = clampi(row[c], 0, maxi(0, _side(c).size() - 1))
		top[c] = clampi(top[c], maxi(0, row[c] - ROWS + 1), row[c])
	if page != 3 and heard_now >= 0: _listen(-1)
	if before != [page, at, row, eq]:
		if not big_what.begins_with("item "): t = 0.0
		Look.sound(get_tree(), "move")
		if k != "ok": say_t = 0.0
	_show_big()

func _in_use(k: String) -> void:
	var c: int = at[0]
	var id := _chosen()
	match k:
		"left", "right":
			var to := 0 if k == "left" else 1
			if to != c and not _side(to).is_empty():      # straight across, on the same line of the picture
				row[to] = clampi(top[to] + row[c] - top[c], 0, _side(to).size() - 1)
				at[0] = to
		"up": row[c] = maxi(0, row[c] - 1)
		"down": row[c] = mini(maxi(0, _side(c).size() - 1), row[c] + 1)
		"quick": if id != "": _tell(g._quick_put(id))
		"ok" when id != "":
			if not id in USABLE: _tell("Nothing happens here"); Look.sound(get_tree(), "move")
			elif id in WORLD:
				_close()
				g._quick(id)
			else:
				g._quick(id)
				_tell(g.item_says if g.item_says != "" else "%s used" % THINGS[id][0])
				g.item_says = ""

func _in_equip(k: String) -> void:
	var x: int = at[1] - 1
	match k:
		"left": at[1] = maxi(1, at[1] - 1)
		"right": at[1] = mini(5 if eq < 3 else RINGS.size(), at[1] + 1)
		"up": eq = maxi(0, eq - 1)
		"down":
			eq = mini(3, eq + 1)
			if eq == 3: at[1] = mini(at[1], RINGS.size())
		"ok":
			if not _has(eq, x):
				_tell("Not found yet")
				Look.sound(get_tree(), "move")
				return
			var new := not _worn(eq, x)
			match eq:
				0:
					if new: g.journey.charge = 0      # as the original: the charge begins anew (inventory1.asm)
					g.journey.sword = SWORDS.keys()[x]
					_tell(SWORDS[g.journey.sword] + " in hand")
				1:
					g.journey.armour = _slots()[x]
					g._wear(_slots()[x])
					_tell(ARMOUR_NAMES[_slots()[x]][0] + " put on")
				2:
					g.journey.boots = BOOTS.keys()[x]
					_tell(BOOTS[g.journey.boots] + " put on")
				3:
					g.journey.ring = RINGS[x]
					_tell(RING_NAMES[RINGS[x]] + " put on")
			Look.sound(get_tree(), "select")
			_show_big()                        # boots: a new figure, then he is pleased
			if new: _pleased(eq == 0)

func _in_options(k: String) -> void:
	var what: String = _rows()[at[2]]
	var way := -1 if k == "left" else 1
	match k:
		"up": at[2] = maxi(0, at[2] - 1)
		"down": at[2] = mini(_rows().size() - 1, at[2] + 1)
		"left", "right", "ok":
			if what in LEVELS:
				if k == "ok": return
				keep(LEVELS[what], clampi(_level(what) + way, 1 if what == "Camera" else 0, 10))
				use_settings()
				g.cam_speed = camera()
			elif what == "Display":
				keep("display", posmod(display() + way, 3))
				use_display()
			elif what == "Resolution":
				var h := heights()
				keep("height", h[posmod(h.find(height()) + way, h.size())])
				use_height()
			elif what == "Jump Sound":
				g.jump_sound = not g.jump_sound
				keep("jump_sound", g.jump_sound)
				if g.jump_sound: Look.sound(get_tree(), "jump")
			elif what == "Drop Shadow":
				g.drop_shadow = not g.drop_shadow
				keep("drop_shadow", g.drop_shadow)
			elif what == "Gaia Effect":
				g.live_gaia = not g.live_gaia
				keep("live_gaia", g.live_gaia)
			elif what == "Freecam":
				g.free_cam = not g.free_cam
				keep("free_camera", g.free_cam)
				g._update_camera()
			elif what == "Classic Heights":
				Flat.on = not Flat.on
				keep("classic_heights", Flat.on)
			elif what == "Vibration":
				g.feel.rumble = not g.feel.rumble
				if g.feel.rumble: g.feel.shake = true
				keep("rumble", g.feel.rumble)
				if g.feel.rumble: Input.start_joy_vibration(Pad.now(), 0.5, 0.6, 0.25)
			elif k != "ok": return
			else:
				Look.sound(get_tree(), "select")
				match what:
					"Continue": _close()
					"Build Mode":
						_close()
						g._open_build()
					"File Select":
						g._quits()
						get_tree().paused = false
						get_tree().change_scene_to_file.call_deferred("res://slots.tscn")
					"Title", "Quit":
						g._quits()
						get_tree().paused = false
						Saves.leave(get_tree())
				return
			Look.sound(get_tree(), "move")

# ---- page Mods: own songs, the same files as the Mod Workshop of the classic game (songs.gd) ----
var songs_changed := false
var listen: AudioStreamPlayer
var heard_now := -1                     # the piece that is being listened to
var picks := {}                         # piece -> its entry, read when the page is opened and after a change (it is painted every pass)
var files: Array = []
var own_on := true
var top_song := 0

func _read_songs() -> void:
	files = Songs.found()
	own_on = Songs.on()
	for p in Songs.PIECES: picks[p[0]] = Songs.chosen(p[0])

func _short(s: String, z: float, most: float) -> String:      # as much of a name as there is room
	if Look.wide(s, z) <= most: return s
	while s.length() > 1 and Look.wide(s + "...", z) > most: s = s.left(-1)
	return s.strip_edges() + "..."

func _paint_mods(ci: Control) -> void:
	if picks.is_empty(): _read_songs()
	var n := Songs.PIECES.size() + 1
	top_song = clampi(top_song, maxi(0, at[3] - 8), mini(at[3], maxi(0, n - 9)))
	for k in mini(9, n):
		var i := top_song + k
		var o := Vector2(120, 178 + k * 52)
		var on: bool = i == at[3]
		if on: _bar(ci, Rect2(80, o.y - 36, 720, 50))
		var name: String = "Own Music" if i == 0 else Songs.PIECES[i - 1][1]
		Look.text(ci, o, name, 2.1, Color.WHITE if on else Color(0.90, 0.89, 0.95), Vector2.ONE, 0.0)
		var e: Dictionary = {} if i == 0 else picks[Songs.PIECES[i - 1][0]]
		var v: String = ("On" if own_on else "Off") if i == 0 else ("Original" if e.is_empty() else String(e.file).get_basename())
		Look.text(ci, Vector2(412, o.y), _short(v, 1.8, 344.0), 1.8, (GOLD if own_on else Color(0.62, 0.55, 0.45)) if i == 0 or not e.is_empty() else Color(0.68, 0.62, 0.86), Vector2.ONE, 0.0)
		if on:
			for d in [-1, 1]:
				var c := Vector2(392 if d < 0 else 780, o.y - 12)
				ci.draw_colored_polygon(PackedVector2Array([c + Vector2(6 * d, 0), c + Vector2(-5 * d, -9), c + Vector2(-5 * d, 9)]), Color.WHITE)
	for d in [-1, 1]:                      # more above / below
		if (d < 0 and top_song > 0) or (d > 0 and top_song + 9 < n):
			var c := Vector2(440, 140 if d < 0 else 616)
			ci.draw_colored_polygon(PackedVector2Array([c + Vector2(0, 7 * d), c + Vector2(-10, -5 * d), c + Vector2(10, -5 * d)]), GOLD)
	var mid := func(s: String, y: float, z: float, col: Color): Look.text(ci, Vector2(1028 - Look.wide(s, z) / 2.0, y), s, z, col, Vector2.ONE, 0.0)
	if at[3] == 0:
		mid.call("%d songs found" % files.size() if files.size() != 1 else "1 song found", 340, 2.1, Color.WHITE)
		mid.call("in Mods/music", 380, 1.8, Color(0.72, 0.64, 0.93))
		return
	var e: Dictionary = picks[Songs.PIECES[at[3] - 1][0]]
	mid.call(Songs.PIECES[at[3] - 1][1], 220, 2.4, Color.WHITE)
	mid.call(_short("Original" if e.is_empty() else String(e.file).get_basename(), 1.8, 340.0), 270, 1.8, GOLD if not e.is_empty() else Color(0.72, 0.64, 0.93))
	if not e.is_empty(): mid.call("Volume %d%%" % int(e.get("volume", 100)), 320, 1.8, Color(0.90, 0.89, 0.95))
	if heard_now >= 0:                     # bars that move while something is heard
		for j in 9:
			var h := 14.0 + 46.0 * absf(sin(t * (3.1 + j * 0.37) + j * 1.7))
			ci.draw_rect(Rect2(956 + j * 17, 470 - h, 10, h), GOLD)

func _help_mods() -> String:
	if at[3] == 0: return "Your own songs instead of the original music"
	if files.is_empty(): return "Put MP3, OGG or WAV files into the folder Mods/music"
	return "Left and right choose the song, also for the classic game" if own_on else "Own music is switched off above"

func _in_mods(k: String) -> void:
	if picks.is_empty() or k in ["up", "down"]: _read_songs()
	match k:
		"up", "down":
			at[3] = clampi(at[3] + (1 if k == "down" else -1), 0, Songs.PIECES.size())
			_listen(-1)
			return
	if at[3] == 0:
		if k in ["left", "right", "ok"]:
			if not Songs.switch(not own_on): _tell("Could not be written"); return
			songs_changed = true
			_read_songs()
			Look.sound(get_tree(), "move")
		return
	var n: int = Songs.PIECES[at[3] - 1][0]
	var e: Dictionary = picks[n]
	match k:
		"left", "right":
			if files.is_empty() and e.is_empty(): return
			var l: Array = [""] + files
			var to: String = l[posmod(maxi(0, l.find(e.get("file", ""))) + (1 if k == "right" else -1), l.size())]
			if not Songs.choose(n, to): _tell("Could not be written"); return
			songs_changed = true
			_read_songs()
			Look.sound(get_tree(), "move")
			if heard_now >= 0: _listen(n)
		"quick":
			if e.is_empty(): return
			var v := int(e.get("volume", 100)) + 10
			if not Songs.choose(n, e.file, v if v <= 150 else 50): _tell("Could not be written"); return
			songs_changed = true
			_read_songs()
			if heard_now >= 0 and listen: listen.volume_db = Songs.loud(float(picks[n].volume))
		"ok": _listen(-1 if heard_now >= 0 else n)

func _listen(n: int) -> void:            # -1 = quiet; the music of the place waits with the game
	heard_now = -1
	if listen: listen.stop()
	if n < 0: return
	var e: Dictionary = picks[n]
	var s: Array = Songs.original(preload("res://where.gd").assets(), n) if e.is_empty() else []
	if not e.is_empty():
		var own := Songs.load_song(String(e.file), float(e.get("loop_start", 0.0)), float(e.get("loop_end", 0.0)))
		if own: s = [own, Songs.loud(float(e.get("volume", 100)))]
	if s.is_empty(): _tell("This song cannot be played"); return
	if listen == null:
		listen = AudioStreamPlayer.new()
		listen.bus = "Music"
		add_child(listen)
	listen.stream = s[0]
	listen.volume_db = s[1]
	listen.play()
	heard_now = n

func _close() -> void:                  # the button that is still down must not make him jump, strike or roll
	for k in ["jump_held", "act_held", "x_held", "dodge_held"]: if k in g: g.set(k, true)
	if Pad.pressed(JOY_BUTTON_X): g.x_role = "none"
	get_tree().paused = false
	if songs_changed and g.has_method("_songs_new"): g._songs_new()
	queue_free()
