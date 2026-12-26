extends Control
# THE ISLAND MAP: the inn's map with Friday over the place where he is, and the line of dots of the ship's voyage (DisplayIslandMap $03E654; user 2026-12-26).
# Picture: assets/island_map/Island.png (recipes/island_map.py, made of our own models).  All places below in the pixels of that picture at 1280 x 800; the screen of the original (rows 24..223) x 4.
#   use: var m := Island.new(); m.open("Massan") / m.voyage(1 or 2); every pass m.step(button); m.done = it is dark again
# As in the original: Friday comes in on a spiral (radius 200, 4 less every pass, at last 8; half as high as wide), 64 passes a round; the name is there for 48 passes and gone for 16; a button sends her out the same way.
# Voyage Mercator -> Verla: 14 dots, each grows in 4 steps of 4 + 6 + 8 + 20 passes; part 1 = the first seven (then the scene on the ship, room 497), part 2 = those seven are there, the rest follows (then room 495, the harbour of Verla).
# Our own: she stands over OUR villages (Massan and Gumi lie a little farther inland than drawn), the name stands under them.
# Look at it alone: res://island.tscn, LANDSTALKER_GODOT_ISLAND = name of a place, voyage1 or voyage2; LANDSTALKER_GODOT_ISLANDSHOT = folder for pictures (every 20 passes)
const Look := preload("res://look.gd")
const Where := preload("res://where.gd")
const INNS := {598: "Massan", 608: "Gumi", 623: "Ryuma", 701: "Mercator", 719: "Verla", 729: "Destel"}      # IslandMapLocations $029536
const PLACES := {   # Friday, middle of the name
	"Massan": [Vector2(956, 214), Vector2(1010, 338)], "Gumi": [Vector2(1102, 356), Vector2(1140, 512)], "Ryuma": [Vector2(988, 498), Vector2(1000, 664)],
	"Mercator": [Vector2(712, 322), Vector2(712, 506)], "Verla": [Vector2(310, 402), Vector2(310, 548)], "Destel": [Vector2(288, 190), Vector2(288, 318)]}
const DOTS := [Vector2(172, 123), Vector2(180, 131), Vector2(186, 140), Vector2(187, 153), Vector2(180, 163), Vector2(171, 171), Vector2(157, 173), Vector2(144, 173), Vector2(127, 171), Vector2(115, 166), Vector2(102, 161), Vector2(83, 155), Vector2(70, 147), Vector2(59, 139)]      # byte_3ED46, on the screen 16 lower
const GROW := [4, 6, 8, 20]           # byte_3ED3C
const ROUND := 64.0
const FADE := 28

var picture: Texture2D
var place := ""
var part := 0                         # of the voyage
var f := 0
var out_f := -1                       # passes since the button
var wide := 200.0                     # radius of her way
var angle := 0.0
var done := false
var eye: SubViewport
var her: Node3D
var her_ap: AnimationPlayer
var solo := false
var shots := ""

static func there() -> bool:
	return FileAccess.file_exists(Where.assets().path_join("island_map/Island.png"))

func _start() -> bool:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)      # it is in the tree already: the anchors alone would keep the size 0
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	modulate.a = 0.0
	var img := Image.load_from_file(Where.assets().path_join("island_map/Island.png"))
	if img == null:
		done = true
		return false
	img.generate_mipmaps()
	picture = ImageTexture.create_from_image(img)
	return true

func open(name_: String) -> void:
	place = name_
	if not _start() or not PLACES.has(place): return
	var file := Where.assets().path_join("friday/anim02/Friday.glb")
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if not FileAccess.file_exists(file) or doc.append_from_file(file, state) != OK: return
	her = doc.generate_scene(state)
	eye = SubViewport.new()
	eye.size = Vector2i(320, 320)
	eye.own_world_3d = true
	eye.transparent_bg = true
	eye.msaa_3d = Viewport.MSAA_4X
	eye.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var we := WorldEnvironment.new()
	we.environment = Environment.new()
	we.environment.background_mode = Environment.BG_CLEAR_COLOR
	we.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	we.environment.ambient_light_color = Color(0.80, 0.86, 1.0)
	we.environment.ambient_light_energy = 1.0
	eye.add_child(we)
	var sun := DirectionalLight3D.new()      # from the upper left as on the picture
	sun.rotation_degrees = Vector3(-40, -35, 0)
	sun.light_energy = 1.9
	sun.light_color = Color(1.0, 0.95, 0.85)
	eye.add_child(sun)
	eye.add_child(her)
	var cam := Camera3D.new()
	cam.name = "Eye"
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	eye.add_child(cam)
	add_child(eye)
	for n in her.find_children("*", "AnimationPlayer", true, false): her_ap = n
	if her_ap and her_ap.has_animation("Fly"):
		her_ap.get_animation("Fly").loop_mode = Animation.LOOP_LINEAR
		her_ap.play("Fly")
	_aim.call_deferred(cam)

func _aim(cam: Camera3D) -> void:
	var b := AABB()
	for m: MeshInstance3D in her.find_children("*", "MeshInstance3D", true, false):
		var q := m.global_transform * m.get_aabb()
		b = q if b.size == Vector3.ZERO else b.merge(q)
	cam.size = maxf(b.size.y, Vector2(b.size.x, b.size.z).length()) * 1.25
	cam.far = cam.size * 20.0
	cam.look_at_from_position(b.get_center() + Vector3(0, 0.35, 1.0).normalized() * cam.size * 6.0, b.get_center())

func voyage(part_: int) -> void:
	part = part_
	_start()

func _dots() -> float:                # how many dots there are; the part after the point = how far the last one has grown
	var one := 0
	for g in GROW: one += g
	return (0.0 if part == 1 else 7.0) + float(maxi(f - FADE, 0)) / one

func step(press: bool) -> void:       # one pass
	if done: return
	f += 1
	angle += TAU / ROUND
	if out_f < 0:
		wide = 8.0 if wide < 9.0 else wide - (2.0 if wide < 20.0 else 4.0)
		modulate.a = minf(1.0, float(f) / FADE)
		if (press and part == 0 and f > FADE) or (part > 0 and _dots() >= (7.0 if part == 1 else 14.0)): out_f = 0
	else:
		out_f += 1
		wide += 4.0
		modulate.a = clampf(1.0 - out_f / 48.0, 0.0, 1.0)
		if out_f >= 48: done = true
	if her: her.rotation.y = sin(angle) * -0.5      # she looks where she flies
	queue_redraw()

func _frame() -> Transform2D:         # picture (1280 x 800) -> screen: fills it, what is too much goes above and below
	var k := maxf(size.x / 1280.0, size.y / 800.0)
	return Transform2D(0.0, Vector2(k, k), 0.0, (size - Vector2(1280, 800) * k) / 2.0)

func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color.BLACK)
	if picture == null: return
	var t := _frame()
	var k := t.get_scale().x
	draw_texture_rect(picture, Rect2(t.origin, Vector2(1280, 800) * k), false)
	if part > 0:
		var many := _dots()
		for i in mini(ceili(many), DOTS.size()):
			var g := (many - i) * 38.0
			var r: float = 11.0 if g >= 18.0 else 8.5 if g >= 10.0 else 6.0 if g >= 4.0 else 3.5
			var c: Vector2 = t * ((DOTS[i] + Vector2(4, -4)) * 4.0)
			draw_circle(c + Vector2(1.5, 2.5) * k, (r + 2.5) * k, Color(0.02, 0.05, 0.20, 0.45), true, -1, true)
			draw_circle(c, (r + 2.2) * k, Color(1, 1, 1), true, -1, true)
			draw_circle(c, r * k, Color(0.88, 0.13, 0.10), true, -1, true)
		return
	if not PLACES.has(place): return
	if fmod(f, ROUND) < 48.0:
		var u := 3.3 * k
		var w := place.length() * 8.0 * u
		var at: Vector2 = t * (PLACES[place][1] as Vector2) + Vector2(-w / 2.0, 5.0 * u)
		at.x = clampf(at.x, 8.0 * u, size.x - w - 8.0 * u)
		at.y = clampf(at.y, 16.0 * u, size.y - 8.0 * u)
		for i in 12: Look.text(self, at + Vector2.from_angle(TAU * i / 12.0) * u * 1.15, place, u, Color(0.03, 0.03, 0.14))
		Look.text(self, at, place, u, Color(1, 1, 1))
	if eye:
		var c: Vector2 = PLACES[place][0] + Vector2(cos(angle), sin(angle) * 0.5) * wide * 4.0 * 0.6
		var s := 158.0
		for i in 6: draw_circle(t * c, (22.0 + i * 9.0) * k, Color(1.0, 0.97, 0.80, 0.055), true, -1, true)      # a little light round her, else she is lost before the dark woods
		draw_texture_rect(eye.get_texture(), Rect2(t * (c - Vector2(s, s) / 2.0), Vector2(s, s) * k), false)

# ---- alone, to look at it -------------------------------------------------------------------------------------------------
func _ready() -> void:
	if get_tree().current_scene != self: return
	solo = true
	shots = OS.get_environment("LANDSTALKER_GODOT_ISLANDSHOT")      # LANDSTALKER_GODOT_ISLANDSHOT = folder for pictures of the island map, one every 20 passes
	var what := OS.get_environment("LANDSTALKER_GODOT_ISLAND")      # LANDSTALKER_GODOT_ISLAND = what island.tscn shows: name of a place, voyage1 or voyage2 (default Massan)
	if what.begins_with("voyage"): voyage(int(what.right(1)))
	else: open(what if what != "" else "Massan")

func _physics_process(_dt: float) -> void:
	if not solo: return
	step(Input.is_anything_pressed() or (shots != "" and f >= 190))
	if shots != "" and f % 20 == 0:
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(shots.path_join("bild_%03d.png" % f))
	if done: get_tree().quit()
