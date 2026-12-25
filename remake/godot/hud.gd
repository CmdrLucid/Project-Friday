extends Control
# The remake's HUD (2026-12-22, user: the modern HUD of the pixel game, in HD; since 2026-12-23 hearts and golds without a box, as there).
# Top left: life as the game's tiered hearts (look.gd: small ones up to 10, one medium heart for every further ten, a big one for 50; landstalker/docs/HUD_IDEAS.md)
# and the numbers 'now/max' as the modern HUD shows them (GetHealthDisplayValues $00F416: whole hearts). Bottom right: the golds.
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
var icons := {}                       # Sword, EkeEke: HD renders of our own models (recipes/hud_icons.py), local assets

const DISC := 40.0                    # radius of a disc

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	font = ThemeDB.fallback_font
	var base: String = preload("res://where.gd").assets()
	for n in ["Sword", "EkeEke", "Idol_Stone", "Key", "Garlic"]:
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
	# ---- life, top left: no box (user 2026-12-23), the tiers of the classic game (look.gd) ----
	var w := Look.hearts(self, Vector2(22, 20), 3.6, life, life_max)
	_text(Vector2(22 + w + 14.0, 22 + Look.hearts_high(life_max, 3.6) / 2.0 + 7.0), "%d/%d" % [ceili(life - 0.001), life_max], 26)
	# ---- discs, top right (modern HUD: sword left, the item beside it) ----
	var vw := get_viewport_rect().size.x
	# the triangle of the modern HUD (patch_modernhud.py: sword left, Quick 1 on top, Quick 2 right, 16 px apart at radius 10)
	var mid := Vector2(vw - 142.0, 138.0)
	var step := DISC * 2.25               # user 2026-12-22: a little apart, the discs must not touch
	var lift := -DISC * 0.75              # user 2026-12-22: left and right a little higher
	_disc(mid + Vector2(-step, lift), "Sword", "X", -1)
	_disc(mid + Vector2(step, lift), second, ">", second_n if second == "EkeEke" or second_n > 1 else -1)             # Quick 2, d-pad right (place.gd _slot): the Idol Stone while it is needed
	_disc(mid + Vector2(0, -step), first, "^", eke if first != "" else -1)         # Quick 1, d-pad up (place.gd QUICK), dim when none is left
	# ---- golds, bottom right, no box either ----
	var g := "%d" % gold
	var gw := font.get_string_size(g, HORIZONTAL_ALIGNMENT_LEFT, -1, 30).x
	var vs := get_viewport_rect().size      # the control's own size is not set under a CanvasLayer at once
	var c := Vector2(vs.x - 40.0, vs.y - 42.0)
	draw_circle(c, 16.5, Color(0.03, 0.01, 0.06, 0.80), true, -1, true)
	draw_circle(c, 14.0, Color(0.55, 0.33, 0.06), true, -1, true)
	draw_circle(c, 12.2, Color(0.98, 0.78, 0.22), true, -1, true)
	draw_circle(c, 8.6, Color(0.87, 0.60, 0.12), true, -1, true)
	draw_circle(c + Vector2(-0.6, -0.8), 7.4, Color(0.98, 0.80, 0.28), true, -1, true)
	_text(Vector2(c.x - 28.0 - gw, c.y + 11.0), g, 30, Color(1.0, 0.95, 0.82))
	if keys >= 0:                          # one line above the golds, the key right of its number like the coin
		var k := "%d" % keys
		var kw := font.get_string_size(k, HORIZONTAL_ALIGNMENT_LEFT, -1, 30).x
		if icons.has("Key"):
			draw_texture_rect(icons["Key"], Rect2(c + Vector2(-22.0, -66.0), Vector2(44, 44)), false)
		_text(Vector2(c.x - 28.0 - kw, c.y - 33.0), k, 30, Color(0.90, 0.94, 1.0))
