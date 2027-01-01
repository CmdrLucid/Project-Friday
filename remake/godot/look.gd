extends RefCounted
# Things every picture of the remake draws the same way (HUD, save slots, pause box), after the classic game (user 2026-12-23: 'Herzen anzeigen wie im Classic-Modus, generell').
# u = pixels here per pixel of the original.

const RED := Color(0.86, 0.08, 0.13)
const LIGHT := Color(1.0, 0.55, 0.68)
const RIM := Color(0.97, 0.95, 0.97)
const EMPTY := Color(0.04, 0.02, 0.05)
const BOX := Color(0x44 / 255.0, 0x22 / 255.0, 0x88 / 255.0, 0.96)   # the purple of the original for text boxes and menu (user 2027-01-01)
const DARK := Color(0.03, 0.01, 0.06, 0.80)

static func assets() -> String:
	return preload("res://where.gd").assets()

static func _heart(ci: CanvasItem, c: Vector2, r: float, full: bool) -> void:
	var pts := PackedVector2Array()
	for k in 40:
		var a := TAU * k / 40.0
		pts.append(Vector2(16.0 * pow(sin(a), 3), -(13.0 * cos(a) - 5.0 * cos(2 * a) - 2.0 * cos(3 * a) - cos(4 * a))) / 16.0)
	var at := func(s: float) -> PackedVector2Array: return Transform2D(0.0, Vector2(s, s), 0.0, c) * pts
	var ring: PackedVector2Array = at.call(r * 1.16)
	ci.draw_colored_polygon(ring, RIM)
	ring.append(ring[0])
	ci.draw_polyline(ring, RIM, 1.0, true)
	ci.draw_colored_polygon(at.call(r * 0.90), RED if full else EMPTY)
	if full:                             # the light side of the original's hearts: upper left
		ci.draw_circle(c + Vector2(-r * 0.42, -r * 0.32), r * 0.20, LIGHT, true, -1, true)

# The tiers of the original bar (UpdateBigHeartHUD $016A2E, UpdateMediumHeartHUD $016A66, UpdateSmallHeartHUD $016B2E):
# up to 10 hearts two rows of five small ones; every further ten one medium heart left of them, filled from the right, at most four, overlapping;
# from 51 on one big heart (50) at the very left.  The small ones show what is left of the last ten.  Black = empty.  Returns the width.
static func hearts(ci: CanvasItem, at: Vector2, u: float, life: float, most: int) -> float:
	var now := clampi(ceili(life - 0.001), 0, most)
	var rest := now - 50 if now > 50 else now
	var all: Array = []                  # centre, radius, filled
	var x := 0.0
	if most > 50:
		all.append([Vector2(x + 8.0, 7.0), 6.9, now > 50])
		x += 18.0
	var n := clampi((most - 1) / 10, 0, 4)
	var full := clampi((rest - 1) / 10, 0, n)
	for i in n:
		all.append([Vector2(x + 6.5 + i * 8.0, 6.6), 5.6, i >= n - full])
	if n > 0:
		x += 8.0 * (n - 1) + 14.0
	var small := (rest - 1) % 10 + 1 if rest > 0 else 0
	for i in mini(most, 10):
		all.append([Vector2(x + 4.0 + (i % 5) * 8.0, 3.4 + (i / 5) * 7.2), 3.2, i < small])
	x += 8.0 * mini(most, 5)
	for h in all:                        # one dark edge under all of them, as the modern HUD has instead of a box
		var p := PackedVector2Array()
		for k in 40:
			var a := TAU * k / 40.0
			p.append(at + (h[0] as Vector2) * u + Vector2(16.0 * pow(sin(a), 3), -(13.0 * cos(a) - 5.0 * cos(2 * a) - 2.0 * cos(3 * a) - cos(4 * a))) / 16.0 * (h[1] * u * 1.16 + u))
		ci.draw_colored_polygon(p, DARK)
	for h in all:
		_heart(ci, at + (h[0] as Vector2) * u, h[1] * u, h[2])
	return x * u

static func hearts_left(most: int) -> float:            # width of the tiers left of the small hearts, in pixels of the original
	return (18.0 if most > 50 else 0.0) + (8.0 * (clampi((most - 1) / 10, 1, 4) - 1) + 14.0 if most > 10 else 0.0)

static func hearts_high(most: int, u: float) -> float:   # height of the block, to centre a text beside it
	return (14.0 if most > 5 else 7.0) * u

static var _font := {}

static func _letters() -> Dictionary:    # the game's letters (tools/game_font.py): per letter [stroke ends, joints], in pixels of the original, base line at 0
	if _font.is_empty():
		var j = JSON.parse_string(FileAccess.get_file_as_string(assets().path_join("font/main.json"))) if FileAccess.file_exists(assets().path_join("font/main.json")) else null
		_font[" "] = [PackedVector2Array(), PackedVector2Array(), 0, 4]
		for ch in (j if j is Dictionary else {}):
			var on := {}
			var low := 99
			var high := 0
			for p in j[ch]:
				on[Vector2i(int(p[0]), int(p[1]))] = true
				low = mini(low, int(p[0]))
				high = maxi(high, int(p[0]))
			var pad := maxi(0, (7 - (high - low + 1)) / 2)
			var mid := Vector2(0.5 - low + pad, -10.5)      # narrow letters stand in the middle of their 8 pixels
			var ends := PackedVector2Array()
			var joints := {}
			for d: Vector2i in [Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1), Vector2i(-1, 1)]:
				var next := func(p: Vector2i) -> bool:      # corners only where no straight way joins them
					return on.has(p) and on.has(p + d) and (d.x == 0 or d.y == 0 or not (on.has(p + Vector2i(d.x, 0)) or on.has(p + Vector2i(0, d.y))))
				for p: Vector2i in on:       # whole runs as one stroke, else the line looks beaded
					if next.call(p) and not next.call(p - d):
						var q := p
						while next.call(q): q += d
						for e in [p, q]:
							ends.append(Vector2(e) + mid)
							joints[e] = true
			for p: Vector2i in on:
				if not ends.has(Vector2(p) + mid) and ends.is_empty(): joints[p] = true
			var dots := PackedVector2Array()
			for p in joints: dots.append(Vector2(p) + mid)
			_font[ch] = [ends, dots, pad, high - low + 1]
	return _font

# How wide a text is with pitch 0.
static func wide(s: String, u: float) -> float:
	var f := _letters()
	if f.size() < 2: return ThemeDB.fallback_font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, roundi(13.0 * u)).x
	var x := 0.0
	for ch in s: x += (f.get(ch, f[" "])[3] + 2.0) * u
	return maxf(0.0, x - 2.0 * u)

# Text in the game's letters, drawn as smooth round strokes one original pixel wide; at = left end of the base line, 8 pixels per letter as in the classic menus; pitch 0 = every letter as wide as it is and two pixels between them (menu.gd: at 8 the w touches its neighbours).
static func text(ci: CanvasItem, at: Vector2, s: String, u: float, col := Color(0.93, 0.93, 0.93), stretch := Vector2.ONE, pitch := 8.0) -> void:
	var f := _letters()
	if f.size() < 2:                     # no letters exported on this computer
		ci.draw_string(ThemeDB.fallback_font, at, s, HORIZONTAL_ALIGNMENT_LEFT, -1, roundi(13.0 * u * stretch.y), col)
		return
	var along := 0.0
	for i in s.length():
		var g: Array = f.get(s[i], f[" "])
		var x := Transform2D(0.0, stretch * u, 0.0, at + Vector2((i * pitch if pitch > 0.0 else along - g[2]) * u, 0))
		along += g[3] + 2.0
		if g[0].size() > 0:
			ci.draw_multiline(x * (g[0] as PackedVector2Array), col, u, true)
		for p in x * (g[1] as PackedVector2Array):
			ci.draw_circle(p, u * 0.46, col, true, -1, true)

# The window of the classic menus: purple, a black line, a white rim with round corners; off = the dark one of a slot that is not chosen; box = the darker see-through purple of the text boxes.
static func window(ci: CanvasItem, r: Rect2, u: float, on := true, box := false) -> void:
	for k in [[0.0, Color(0.93, 0.93, 0.93) if on else Color(0.50, 0.50, 0.50), 3.0, 2.0], [2.0, Color.BLACK, 1.8, 1.0], [3.0, BOX if box else Color(0x44 / 255.0, 0x22 / 255.0, 0x88 / 255.0) if on else Color(0.02, 0.01, 0.10), 1.2, 0.0]]:
		var sb := StyleBoxFlat.new()
		sb.bg_color = k[1]
		sb.set_corner_radius_all(roundi(k[2] * u))
		sb.corner_detail = 8
		if box and k[3] > 0.0:           # only the rim, else its white shines through the purple
			sb.draw_center = false
			sb.border_color = k[1]
			sb.set_border_width_all(ceili(k[3] * u))
		ci.draw_style_box(sb, r.grow(-k[0] * u))

# The selection arrow of the classic game (RightArrowGfx $0249B4: 15 x 9 pixels, a notch at the back); tip = its right end.  It blinks, 16 pictures on, 16 off.
static func arrow(ci: CanvasItem, tip: Vector2, u: float, t: float) -> void:
	if fmod(t, 32.0 / 60.0) >= 16.0 / 60.0:
		return
	var p := PackedVector2Array([Vector2(-15, -4.5), Vector2(0, 0), Vector2(-15, 4.5), Vector2(-11, 0)])
	for i in 4:
		p[i] = tip + p[i] * u
	ci.draw_colored_polygon(p, Color(0.96, 0.96, 0.96))
	p.append(p[0])
	ci.draw_polyline(p, Color(0.96, 0.96, 0.96), 1.0, true)

# The cursor sounds of the classic menus ($42 move, $43 select; tools/game_sounds.py), played by a node that outlives a change of the scene.
static func sound(tree: SceneTree, name: String) -> void:
	var f := assets().path_join("sounds/%s.wav" % name)
	if not FileAccess.file_exists(f):
		return
	var p := AudioStreamPlayer.new()
	p.stream = AudioStreamWAV.load_from_file(f)
	p.process_mode = Node.PROCESS_MODE_ALWAYS
	p.volume_db = -4.0
	p.finished.connect(p.queue_free)
	tree.root.add_child(p)
	p.play()
