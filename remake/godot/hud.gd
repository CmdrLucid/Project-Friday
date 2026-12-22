extends Control
# The remake's HUD (2026-12-22, user: the modern HUD of the pixel game, in HD, on panels in the darker see-through purple of the text boxes).
# Top left: life as the game's tiered hearts (one big, then four medium, then two rows of five small ones, landstalker/docs/HUD_IDEAS.md)
# and the numbers 'now/max' as the modern HUD shows them (GetHealthDisplayValues $00F416: whole hearts). Bottom right: the golds.
# place.gd makes one for every place and feeds it each frame (life in hearts, max hearts, golds).
const BOX := Color(0x26 / 255.0, 0x13 / 255.0, 0x4c / 255.0, 0.84)   # massan.gd BOX_COLOUR, the text boxes
const RIM := Color(0.62, 0.54, 0.86, 0.85)
const TEXT := Color(0.85, 0.85, 0.85)
const RED := Color(0.93, 0.20, 0.24)
const EMPTY := Color(0.30, 0.13, 0.22, 0.95)
const OUTLINE := Color(0.97, 0.95, 0.98)

var life := 4.0
var life_max := 4
var gold := 0
var font: Font
var eke := 0
var icons := {}                       # Sword, EkeEke: HD renders of our own models (recipes/hud_icons.py), local assets

const DISC := 40.0                    # radius of a disc

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	font = ThemeDB.fallback_font
	var base := OS.get_environment("LANDSTALKER_REMAKE_ASSETS")
	if base == "":
		base = OS.get_environment("HOME") + "/.landstalker_remake/assets"
	for n in ["Sword", "EkeEke"]:
		var img := Image.load_from_file(base.path_join("hud/%s.png" % n))
		if img:
			icons[n] = ImageTexture.create_from_image(img)

func show_values(now: float, most: int, golds: int) -> void:
	if is_equal_approx(now, life) and most == life_max and golds == gold:
		return
	life = now
	life_max = most
	gold = golds
	queue_redraw()

func show_items(ekes: int) -> void:
	if ekes != eke:
		eke = ekes
		queue_redraw()

func _disc(c: Vector2, icon: String, badge: String, count: int) -> void:
	# a round disc in the text box purple with the light rim; the icon lies on it, the button name as a small badge, the count below right
	draw_circle(c + Vector2(2, 3), DISC + 3.0, Color(0, 0, 0, 0.3), true, -1, true)
	draw_circle(c, DISC + 3.0, RIM, true, -1, true)
	draw_circle(c, DISC, BOX, true, -1, true)
	if icons.has(icon):
		var s := DISC * 1.95
		draw_texture_rect(icons[icon], Rect2(c - Vector2(s, s) / 2.0, Vector2(s, s)), false, Color(1, 1, 1, 0.35 if count == 0 else 1.0))
	if badge != "":
		var b := c + Vector2(-DISC * 0.78, DISC * 0.72)
		draw_circle(b, 13.0, Color(0.92, 0.92, 0.95), true, -1, true)
		draw_circle(b, 11.0, Color(0.36, 0.36, 0.42), true, -1, true)
		if badge in ["<", ">", "^"]:         # d-pad direction: a small arrow
			var d: Vector2 = {"<": Vector2.LEFT, ">": Vector2.RIGHT, "^": Vector2.UP}[badge]
			var q := d.orthogonal()
			draw_colored_polygon(PackedVector2Array([b + d * 6.0, b - d * 4.0 + q * 6.0, b - d * 4.0 - q * 6.0]), Color(1, 1, 1))
		else:
			var w := font.get_string_size(badge, HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x
			draw_string(font, b + Vector2(-w / 2.0, 6.5), badge, HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color(1, 1, 1))
	if count >= 0:
		_text(c + Vector2(DISC * 0.32, DISC + 6.0), "%d" % count, 26)

func _panel(r: Rect2) -> void:
	var sb := StyleBoxFlat.new()
	sb.bg_color = BOX
	sb.border_color = RIM
	sb.set_border_width_all(3)
	sb.set_corner_radius_all(14)
	sb.shadow_color = Color(0, 0, 0, 0.3)
	sb.shadow_size = 6
	draw_style_box(sb, r)

func _heart_points(c: Vector2, r: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for k in 48:
		var a := TAU * k / 48.0
		pts.append(c + Vector2(16.0 * pow(sin(a), 3), -(13.0 * cos(a) - 5.0 * cos(2 * a) - 2.0 * cos(3 * a) - cos(4 * a))) * r / 16.0)
	return pts

func _heart(c: Vector2, r: float, part: float) -> void:
	# white rim and a dark shadow to the lower right as the original tiles have, filled from the left
	draw_colored_polygon(_heart_points(c + Vector2(r * 0.10, r * 0.12), r * 1.16), Color(0, 0, 0, 0.55))
	draw_colored_polygon(_heart_points(c, r * 1.16), OUTLINE)
	var body := _heart_points(c, r)
	draw_colored_polygon(body, EMPTY)
	if part <= 0.01:
		return
	if part >= 0.99:
		draw_colored_polygon(body, RED)
	else:
		var cut := PackedVector2Array([c + Vector2(-r * 1.3, -r * 1.4), c + Vector2(-r * 1.3 + 2.6 * r * part, -r * 1.4), c + Vector2(-r * 1.3 + 2.6 * r * part, r * 1.4), c + Vector2(-r * 1.3, r * 1.4)])
		for poly in Geometry2D.intersect_polygons(body, cut):
			draw_colored_polygon(poly, RED)
	# a small light on the upper left lobe
	draw_circle(c + Vector2(-r * 0.42, -r * 0.30), r * 0.17, Color(1, 1, 1, 0.55 if part >= 0.5 else 0.0))

func _text(at: Vector2, t: String, size: int, col := TEXT) -> void:
	draw_string_outline(font, at, t, HORIZONTAL_ALIGNMENT_LEFT, -1, size, 7, Color(0.08, 0.03, 0.12, 0.9))
	draw_string(font, at, t, HORIZONTAL_ALIGNMENT_LEFT, -1, size, col)

func _draw() -> void:
	# ---- life, top left ----
	var places: Array = []             # centre, radius per heart, in the original's order
	var x := 46.0
	places.append([Vector2(x, 50), 22.0])
	x += 40.0
	for i in range(1, mini(life_max, 5)):
		places.append([Vector2(x, 52), 15.5])
		x += 34.0
	if life_max > 5:
		var x0 := x - 2.0
		for i in range(5, mini(life_max, 15)):
			var k := i - 5
			places.append([Vector2(x0 + (k % 5) * 22.0, 38.0 + (k / 5) * 24.0), 9.5])
		x = x0 + mini(life_max - 5, 5) * 22.0 + 4.0
	var shown := "%d/%d" % [ceili(life - 0.001), life_max]
	var w := font.get_string_size(shown, HORIZONTAL_ALIGNMENT_LEFT, -1, 28).x
	_panel(Rect2(14, 14, x - 14.0 + w + 26.0, 74))
	for i in places.size():
		_heart(places[i][0], places[i][1], clampf(life - i, 0.0, 1.0))
	_text(Vector2(x + 10.0, 62), shown, 28)
	# ---- discs, top right (modern HUD: sword left, the item beside it) ----
	var vw := get_viewport_rect().size.x
	# the triangle of the modern HUD (patch_modernhud.py: sword left, Quick 1 on top, Quick 2 right, 16 px apart at radius 10)
	var mid := Vector2(vw - 142.0, 138.0)
	var step := DISC * 2.25               # user 2026-12-22: a little apart, the discs must not touch
	var lift := -DISC * 0.75              # user 2026-12-22: left and right a little higher
	_disc(mid + Vector2(-step, lift), "Sword", "X", -1)
	_disc(mid + Vector2(step, lift), "", ">", -1)                 # Quick 2, d-pad right: free for now
	_disc(mid + Vector2(0, -step), "EkeEke", "^", eke)         # Quick 1, d-pad up (place.gd QUICK), dim when none is left
	# ---- golds, bottom right ----
	var g := "%d" % gold
	var gw := font.get_string_size(g, HORIZONTAL_ALIGNMENT_LEFT, -1, 30).x
	var vs := get_viewport_rect().size      # the control's own size is not set under a CanvasLayer at once
	var r := Rect2(vs.x - gw - 92.0, vs.y - 78.0, gw + 78.0, 62)
	_panel(r)
	var c := Vector2(r.end.x - 34.0, r.position.y + 31.0)
	draw_circle(c + Vector2(1.5, 2), 14.0, Color(0, 0, 0, 0.45), true, -1, true)
	draw_circle(c, 14.0, Color(0.55, 0.33, 0.06), true, -1, true)
	draw_circle(c, 12.2, Color(0.98, 0.78, 0.22), true, -1, true)
	draw_circle(c, 8.6, Color(0.87, 0.60, 0.12), true, -1, true)
	draw_circle(c + Vector2(-0.6, -0.8), 7.4, Color(0.98, 0.80, 0.28), true, -1, true)
	_text(Vector2(r.position.x + 16.0, r.position.y + 42.0), g, 30, Color(1.0, 0.95, 0.82))
