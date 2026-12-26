extends Control
# The remake's HUD (2026-12-22, user: the modern HUD of the pixel game, in HD; since 2026-12-23 hearts and golds without a box, as there).
# Top left: life as the game's tiered hearts (look.gd: small ones up to 10, one medium heart for every further ten, a big one for 50; landstalker/docs/HUD_IDEAS.md)
# and the numbers 'now/max' as the modern HUD shows them (GetHealthDisplayValues $00F416: whole hearts). Bottom right: the golds with a money bag, in the shrines the keys above them.
# place.gd makes one for every place and feeds it each frame (life in hearts, max hearts, golds).
const BOX := Color(0x26 / 255.0, 0x13 / 255.0, 0x4c / 255.0, 0.84)   # massan.gd BOX_COLOUR, the text boxes
const RIM := Color(0.62, 0.54, 0.86, 0.85)
const TEXT := Color(0.85, 0.85, 0.85)
const Look := preload("res://look.gd")

var life := 4.0
var life_max := 4
var gold := 0
var font: Font
var eke := 0
var tight := {}                       # the part of the picture that is not empty
var icons := {}                       # Sword, EkeEke: HD renders of our own models (recipes/hud_icons.py), local assets

const DISC := 40.0                    # radius of a disc

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	font = ThemeDB.fallback_font
	var base: String = preload("res://where.gd").assets()
	for n in ["Sword", "EkeEke", "Idol_Stone", "Garlic", "Key_Flat", "Money_Bag"]:
		var img := Image.load_from_file(base.path_join("hud/%s.png" % n))
		if img:
			tight[n] = Rect2(img.get_used_rect())
			img.generate_mipmaps()
			icons[n] = ImageTexture.create_from_image(img)

var poison := 0                       # how many hearts it will still take
var flash := 0.0                      # violet over the picture when it bites
var poison_t := 0.0
func show_poison(n: int) -> void:
	if n == 0 and poison == 0 and flash <= 0.0: return
	poison = n
	poison_t += 1.0 / 60.0
	flash = maxf(0.0, flash - 0.05)
	queue_redraw()

func show_values(now: float, most: int, golds: int) -> void:
	if is_equal_approx(now, life) and most == life_max and golds == gold:
		return
	life = now
	life_max = most
	gold = golds
	queue_redraw()

var keys := -1                         # keys in the bag, shown in the shrines (as the modern HUD of the classic game, patch_autokey.py); -1 = no line
func show_keys(n: int) -> void:
	if n != keys:
		keys = n
		queue_redraw()

var second := ""                       # what lies on the right disc
var first := "EkeEke"                  # what lies on the upper one
var second_n := 0
func show_items(ekes: int, right := "", up := "EkeEke", right_n := 0) -> void:
	if ekes != eke or right != second or up != first or right_n != second_n:
		eke = ekes
		second = right
		first = up
		second_n = right_n
		for n in [up, right]: _need(n)
		queue_redraw()

const Menu := preload("res://menu.gd")
func _need(id: String) -> void:         # a thing without a rendered picture: one is made of its model once
	if id == "" or icons.has(id) or not Menu.THINGS.has(id) or Menu.THINGS[id][1] == "" or get_node_or_null("../..") == null: return
	var g := get_parent()
	while g != null and not g.has_method("_quick_list"): g = g.get_parent()
	if g == null: return
	var m = Menu.new()
	m.g = g
	var v: SubViewport = m._stage(Vector2i(168, 168), false)
	m.remove_child(v)
	add_child(v)
	var n: Node3D = m._load(Menu.THINGS[id][1], id)
	if n:
		v.add_child(n)
		n.rotation.y = 0.45
		m._aim(v, m._box(n))
		icons[id] = v.get_texture()
	m.free()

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

func _text(at: Vector2, t: String, size: int, col := TEXT) -> void:
	draw_string_outline(font, at, t, HORIZONTAL_ALIGNMENT_LEFT, -1, size, 7, Color(0.08, 0.03, 0.12, 0.9))
	draw_string(font, at, t, HORIZONTAL_ALIGNMENT_LEFT, -1, size, col)

func _draw() -> void:
	if flash > 0.0: draw_rect(Rect2(Vector2.ZERO, get_viewport_rect().size), Color(0.55, 0.20, 0.75, 0.30 * flash))
	# ---- life, top left: no box (user 2026-12-23), the tiers of the classic game (look.gd) ----
	var w := Look.hearts(self, Vector2(22, 20), 3.6, life, life_max)
	var at := Vector2(22 + w + 14.0, 22 + Look.hearts_high(life_max, 3.6) / 2.0 + 7.0)
	var said := "%d/%d" % [ceili(life - 0.001), life_max]
	_text(at, said, 26, Color(0.80, 0.52, 1.0) if poison > 0 else TEXT)
	if poison > 0:                         # poisoned: violet bubbles rise behind the number
		var x := at.x + font.get_string_size(said, HORIZONTAL_ALIGNMENT_LEFT, -1, 26).x + 16.0
		for i in 3:
			var u := fposmod(poison_t * 0.55 + i * 0.37, 1.0)
			var c := Vector2(x + i * 9.0 + 2.0 * sin(poison_t * 3.0 + i * 2.0), at.y + 2.0 - 24.0 * u)
			var r := (3.0 + 2.2 * (i % 2)) * (0.6 + 0.5 * u)
			draw_circle(c, r + 1.5, Color(0.12, 0.02, 0.18, 0.8 * (1.0 - u)), true, -1, true)
			draw_circle(c, r, Color(0.72, 0.36, 0.95, 1.0 - u * u), true, -1, true)
			draw_circle(c - Vector2(r, r) * 0.3, r * 0.3, Color(1, 0.9, 1, 1.0 - u), true, -1, true)
	# ---- discs, top right (modern HUD: sword left, the item beside it) ----
	var vw := get_viewport_rect().size.x
	# the triangle of the modern HUD (patch_modernhud.py: sword left, Quick 1 on top, Quick 2 right, 16 px apart at radius 10)
	var mid := Vector2(vw - 142.0, 138.0)
	var step := DISC * 2.25               # user 2026-12-22: a little apart, the discs must not touch
	var lift := -DISC * 0.75              # user 2026-12-22: left and right a little higher
	_disc(mid + Vector2(-step, lift), "Sword", "X", -1)
	_disc(mid + Vector2(step, lift), second, ">", second_n if second == "EkeEke" or second_n > 1 else -1)             # Quick 2, d-pad right (place.gd _slot): the Idol Stone while it is needed
	_disc(mid + Vector2(0, -step), first, "^", eke if first != "" else -1)         # Quick 1, d-pad up (place.gd QUICK), dim when none is left
	# ---- golds and, in the shrines, keys: bottom right, no box.  As the modern HUD of the classic game (patch_modernhud.py LK_MHBAG, patch_autokey.py; user 2026-12-25): the last digits stand exactly below each other, right of them the money bag / the lying key ----
	var vs := get_viewport_rect().size      # the control's own size is not set under a CanvasLayer at once
	var end := vs.x - 76.0                  # here every number ends, the picture begins 8 further
	_line(end, vs.y - 34.0, "%d" % gold, "Money_Bag", 40.0, Color(1.0, 0.95, 0.82))
	if keys >= 0: _line(end, vs.y - 78.0, "%d" % keys, "Key_Flat", 23.0, Color(0.90, 0.94, 1.0))

const ICON_WIDE := 48.0
func _line(end: float, base: float, t: String, icon: String, high: float, col: Color) -> void:
	_text(Vector2(end - font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 30).x, base), t, 30, col)
	if not icons.has(icon): return
	var tex: Texture2D = icons[icon]
	var used: Rect2 = tight[icon]
	var k := minf(high / used.size.y, ICON_WIDE / used.size.x)
	var size := used.size * k
	var at := Vector2(end + 8.0, base - 11.0 - size.y / 2.0)      # its middle on the middle of the digits
	for a in 12: draw_texture_rect_region(tex, Rect2(at + Vector2.from_angle(TAU * a / 12.0) * 2.4, size), used, Color(0.0, 0.0, 0.0, 0.55))
	draw_texture_rect_region(tex, Rect2(at, size), used)
