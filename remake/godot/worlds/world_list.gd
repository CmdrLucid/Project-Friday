extends Control
# File select, "Worlds" (2027-01-02, user: own worlds 'die spaeter auch User benutzen koennen sollen'): the own worlds to play, without the editor.  Looks like the file select: letters, windows and arrow from look.gd, measures = pixels of the
# original picture (320 x 224).  A plays on where he was (world_save.gd) or begins, X begins anew (asks first), B back.  Worlds of others: put the .lkworld file into the folder worlds.
const Pad := preload("res://pad.gd")
const Look := preload("res://look.gd")
const World := preload("res://worlds/world.gd")
const Save := preload("res://worlds/world_save.gd")
const WHITE := Color(0.93, 0.93, 0.93)
const GREY := Color(0.58, 0.56, 0.66)
const GOLD := Color(0.97, 0.80, 0.32)
const ROWS := 6
var worlds: Array = []                 # [file, name, size, save]
var row := 0
var ask := false                       # begin anew?
var yes := false
var broken := ""
var t := 0.0
var held := {}
var gone := false

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	preload("res://menu.gd").use_settings()
	for f in World.list():
		var z := ZIPReader.new()
		if z.open(f) != OK: continue
		var d = JSON.parse_string(z.read_file("world.json").get_string_from_utf8()) if z.file_exists("world.json") else null
		z.close()
		if d is Dictionary and d.get("size") is Array and d.size.size() == 2: worlds.append([f, str(d.get("name", "World")), Vector2i(int(d.size[0]), int(d.size[1])), Save.read(f)])
	var last := str(get_tree().root.get_meta("world_row", ""))
	for i in worlds.size(): if worlds[i][0] == last: row = i
	get_viewport().size_changed.connect(queue_redraw)
func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventJoypadButton and Pad.mine(ev) and ev.pressed:
		key({JOY_BUTTON_DPAD_UP: "up", JOY_BUTTON_DPAD_DOWN: "down", JOY_BUTTON_DPAD_LEFT: "left", JOY_BUTTON_DPAD_RIGHT: "right", JOY_BUTTON_A: "ok", JOY_BUTTON_START: "ok", JOY_BUTTON_X: "anew", JOY_BUTTON_B: "back"}.get(ev.button_index, ""))
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		key({KEY_UP: "up", KEY_DOWN: "down", KEY_LEFT: "left", KEY_RIGHT: "right", KEY_W: "up", KEY_S: "down", KEY_A: "left", KEY_D: "right", KEY_ENTER: "ok", KEY_SPACE: "ok", KEY_X: "anew", KEY_ESCAPE: "back", KEY_BACKSPACE: "back"}.get(ev.keycode, ""))
	elif ev is InputEventJoypadMotion and Pad.mine(ev) and ev.axis in [JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y]:
		var was: int = held.get(ev.axis, 0)
		var now := 1 if ev.axis_value > 0.6 else -1 if ev.axis_value < -0.6 else 0 if absf(ev.axis_value) < 0.35 else was
		held[ev.axis] = now
		if now != was and now != 0: key(("right" if now > 0 else "left") if ev.axis == JOY_AXIS_LEFT_X else ("down" if now > 0 else "up"))
func key(k: String) -> void:
	if k == "" or gone: return
	t = 0.0
	broken = ""
	queue_redraw()
	if ask:
		match k:
			"left", "right", "up", "down": yes = not yes
			"back": ask = false
			"ok":
				ask = false
				if yes: return _play(true)
		return Look.sound(get_tree(), "move")
	match k:
		"back":
			gone = true
			get_tree().root.set_meta("file_word", 3)
			get_tree().change_scene_to_file.call_deferred("res://slots.tscn")
		"up", "down": if not worlds.is_empty(): row = posmod(row + (1 if k == "down" else -1), worlds.size())
		"ok": if not worlds.is_empty(): return _play(false)
		"anew": if not worlds.is_empty() and not worlds[row][3].is_empty():
			ask = true
			yes = false
		_: return
	Look.sound(get_tree(), "move")
func _play(anew: bool) -> void:
	Look.sound(get_tree(), "select")
	get_tree().root.set_meta("world_row", worlds[row][0])
	if Save.begin(get_tree(), worlds[row][0], anew): gone = true
	else: broken = "This world cannot be read"
func _process(dt: float) -> void:
	t += dt
	queue_redraw()

func _unit() -> float: return minf(get_viewport_rect().size.x / 320.0, get_viewport_rect().size.y / 224.0)
func _at(x: float, y: float) -> Vector2:
	var s := get_viewport_rect().size
	return Vector2((s.x - 320.0 * _unit()) / 2.0 + x * _unit(), (s.y - 224.0 * _unit()) / 2.0 + y * _unit())
func _text(x: float, y: float, s: String, z: float, col: Color, right := false, most := 999.0) -> void:      # right = x is its right end
	var u := _unit() * z
	for q in [["ä", "ae"], ["ö", "oe"], ["ü", "ue"], ["Ä", "Ae"], ["Ö", "Oe"], ["Ü", "Ue"], ["ß", "ss"], ["_", "-"]]: s = s.replace(q[0], q[1])      # the letters of the game have none
	while s.length() > 2 and Look.wide(s, u) > most * _unit(): s = s.left(-2).strip_edges() + "."
	Look.text(self, _at(x, y) - Vector2(Look.wide(s, u) if right else 0.0, 0.0), s, u, col, Vector2.ONE, 0.0)
func _draw() -> void:
	var u := _unit()
	draw_rect(get_viewport_rect(), Color.BLACK)
	Look.window(self, Rect2(_at(17, 9), Vector2(286, 158) * u), u, true, true)
	_text(30, 28, "Own Worlds", 1.05, GOLD)
	if worlds.is_empty():
		_text(30, 62, "There is no world here yet.", 0.85, WHITE)
		_text(30, 82, "Make one with Editor, one step back.", 0.75, GREY)
		_text(30, 98, "Worlds of others go into the folder worlds.", 0.75, GREY)
	var top := clampi(row - ROWS + 2, 0, maxi(0, worlds.size() - ROWS))
	for i in range(top, mini(worlds.size(), top + ROWS)):
		var y := 50.0 + (i - top) * 19.5
		var w: Array = worlds[i]
		var on := i == row
		if on: draw_rect(Rect2(_at(24, y - 12.5), Vector2(272, 18) * u), Color(1, 1, 1, 0.13))
		_text(40, y, w[1], 0.9, WHITE if on else GREY, false, 130.0)
		var s: Dictionary = w[3]
		if s.is_empty(): _text(290, y, "New", 0.8, GOLD if on else GREY, true)
		else:
			var m := int(float(s.get("time", 0.0)) / 60.0)
			var most := 4 + int(s.get("life", 0))
			_text(290, y, "%d/%d HP   %d G   %d:%02d" % [ceili(float(s.get("hearts", most)) - 0.001), most, int(s.get("gold", 200)), m / 60, m % 60], 0.72, WHITE if on else GREY, true)
		if on and not ask: Look.arrow(self, _at(37.5, y - 4.0), u, t)
	if top > 0: _text(160, 38, "...", 0.8, GREY)
	if top + ROWS < worlds.size(): _text(160, 163, "...", 0.8, GREY)
	Look.window(self, Rect2(_at(17, 177), Vector2(286, 30) * u), u, true, true)
	if ask:
		_text(32, 195, "Begin anew?", 0.9, WHITE)
		_text(174, 195, "No", 0.9, WHITE)
		_text(232, 195, "Yes", 0.9, WHITE)
		Look.arrow(self, _at(230.5 if yes else 172.5, 190.5), u, t)
	elif broken != "": _text(32, 195, broken, 0.85, GOLD)
	else:
		var l := [] if worlds.is_empty() else [["A", "Go on" if not worlds[row][3].is_empty() else "Play"]] + ([["X", "Begin anew"]] if not worlds[row][3].is_empty() else [])
		var x := 32.0
		for q in l + [["B", "Back"]]:
			_text(x, 195, q[0], 0.85, GOLD)
			_text(x + 13.0, 195, q[1], 0.85, WHITE)
			x += 30.0 + Look.wide(q[1], 0.85)
