extends Control
const Pad := preload("res://pad.gd")       # the controller that is being used
# The first picture of the remake: the file select of the classic game again (user 2026-12-23), with the four slots of the remake (saves.gd).
# Bar below: Start, Copy, Delete (the three words of the original) and Title; left / right picks, A goes on to the slots: the chosen one stays bright and Nigel walks in it, the others go dark; B goes back.
# Watched in the original (HandleGameStartInput $00FF0E, 2026-12-27): whenever another slot is picked he strikes once and walks on.  Chosen: the other windows and the bar fade away, the chosen one glides to the middle in 36 passes
# (2 and 1 pixels a pass) while he walks on, at pass 70 he strikes ($51), then he STANDS, at pass 120 it goes dark and the game is loaded; any button cuts it short.  He wears what the slot has (sub_FAF0: the colours of its sword and harness).
# Measures = pixels of the original picture (320 x 224), u = pixels here per pixel there; letters, windows, hearts, arrow and sounds: look.gd.
# Test aids: LANDSTALKER_GODOT_SLOTKEYS="right,ok,..." (up down left right ok back, one every 12 frames), LANDSTALKER_GODOT_SHOT=file[,frame] (several frames: file_<frame>.png each).
const Saves := preload("res://saves.gd")
const Look := preload("res://look.gd")
const Wardrobe := preload("res://wardrobe.gd")
const GLIDE := 0.6
const STRIKE := 70.0 / 60.0
const DARK := 2.25                    # a little later than there (2.0): our stroke with the way back into the scabbard is longer
const NIGEL := "nigel_study/charm01/Nigel.glb"        # massan.gd NIGEL
const WORDS := [["Start", 36.0], ["Copy", 82.0], ["Delete", 121.0], ["Worlds", 171.0], ["Editor", 221.0], ["Title", 268.0]]      # word, left end; Editor (2027-01-01) = own worlds, as in the bar of the classic file select
const WHITE := Color(0.93, 0.93, 0.93)
const GREY := Color(0.50, 0.50, 0.50)

var saves: Array[Dictionary] = []
var word := 0                         # of the bar
var sel := 0                          # slot
var step := "bar"                     # bar, slot (choose one), copy (where to), sure (delete: no / yes)
var from_slot := 0
var yes := false
var t := 0.0
var going := 0.0
var held := {}
var keys: PackedStringArray = []
var frame := 0
var shot: PackedStringArray = []
var top: Control                      # what moves: the arrow and the fade
var walker: TextureRect
var view: SubViewport
var figure: Node3D
var mover: AnimationPlayer
var trail: Array = []
var wears := "?"
var struck := false                   # the stroke of the choice

func _ready() -> void:
	var at := OS.get_environment("LANDSTALKER_GODOT_SCENE")      # test aid: the exported program starts in another scene, e.g. route.tscn (its command line takes none)
	if at != "" and not get_tree().root.has_meta("scene_aid"):
		get_tree().root.set_meta("scene_aid", true)
		hide()
		set_process(false)                 # nothing of this screen exists yet: the exported program crashes on a null where the editor only prints an error
		set_physics_process(false)
		set_process_input(false)
		get_tree().change_scene_to_file.call_deferred("res://" + at)
		return
	set_anchors_preset(Control.PRESET_FULL_RECT)
	Saves.adopt_old()
	preload("res://menu.gd").use_settings()
	for i in Saves.COUNT:
		saves.append(Saves.read(i + 1))
	for k in ["own_save", "own_played"]: if get_tree().root.has_meta(k): get_tree().root.remove_meta(k)      # back from an own world
	word = int(get_tree().root.get_meta("file_word", 0))
	if get_tree().root.has_meta("file_word"): get_tree().root.remove_meta("file_word")
	sel = clampi(int(get_tree().root.get_meta("slot", 1)) - 1, 0, Saves.COUNT - 1)
	if get_tree().root.has_meta("journey"):
		get_tree().root.remove_meta("journey")
	keys = OS.get_environment("LANDSTALKER_GODOT_SLOTKEYS").split(",", false)
	shot = OS.get_environment("LANDSTALKER_GODOT_SHOT").split(",", false)
	_nigel()
	top = Control.new()
	top.draw.connect(_draw_top)
	add_child(top)
	get_viewport().size_changed.connect(queue_redraw)

func _nigel() -> void:                # the real figure, walking on the spot
	view = SubViewport.new()
	view.own_world_3d = true
	view.transparent_bg = true
	view.msaa_3d = Viewport.MSAA_4X
	view.size = Vector2i(960, 720)      # 96 x 72 pixels of the original round him: the stroke reaches over the writing
	add_child(view)
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	var f := Look.assets().path_join("game/near").path_join(NIGEL)      # as main.gd _model
	if not FileAccess.file_exists(f): f = Look.assets().path_join(NIGEL)
	if not FileAccess.file_exists(f) or doc.append_from_file(f, st, 8) != OK:
		return
	var n := doc.generate_scene(st, 60.0, false, false) as Node3D
	view.add_child(n)
	figure = n
	n.rotation_degrees.y = 38.0
	for a: AnimationPlayer in n.find_children("*", "AnimationPlayer", true, false):
		if a.has_animation("Walk"):
			a.get_animation("Walk").loop_mode = Animation.LOOP_LINEAR
			a.play("Walk", -1, 1.0)
			if a.has_animation("Stand"): a.get_animation("Stand").loop_mode = Animation.LOOP_LINEAR
			mover = a
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	view.add_child(cam)
	var box := AABB()
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		var b := m.global_transform * m.get_aabb()
		box = b if box.size == Vector3.ZERO else box.merge(b)
	var c := box.get_center()
	cam.size = box.size.y * 1.12 * 72.0 / 42.67
	trail = Wardrobe.arcs(n)
	cam.far = box.size.y * 10.0
	cam.look_at_from_position(c + Vector3(0, 1.2, 4) * box.size.y, c)      # far enough away that nothing of him is cut off
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-40, 35, 0)
	sun.light_energy = 1.25
	view.add_child(sun)
	var we := WorldEnvironment.new()
	we.environment = Environment.new()
	we.environment.background_mode = Environment.BG_COLOR
	we.environment.background_color = Color(0, 0, 0, 0)
	we.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	we.environment.ambient_light_color = Color(0.80, 0.78, 0.95)
	we.environment.ambient_light_energy = 0.65
	view.add_child(we)
	walker = TextureRect.new()
	walker.texture = view.get_texture()
	walker.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	walker.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	walker.visible = false
	add_child(walker)

func _clothes() -> void:              # he wears what the chosen slot has
	if figure == null: return
	var s := saves[sel]
	var now := [str(s.get("armour", "")), str(s.get("boots", "")), str(s.get("sword", "")), preload("res://staff.gd").found(s)]
	if str(now) == wears: return
	wears = str(now)
	Wardrobe.dress(figure, now[0], now[1], now[2], now[3])
	Wardrobe.tint(trail, now[2])

func _stroke(then: String) -> void:
	if mover == null or not mover.has_animation("Slash"): return
	mover.clear_queue()
	if mover.current_animation == "Slash": mover.stop(true)      # he still strikes for the slot before: play() alone would only let that one run on, and there was no stroke for this one (user 2026-12-27)
	mover.play("Slash", 0.05, 1.25)
	mover.seek(0.0, true)
	mover.set_meta("then", then)

func _moves() -> void:
	if mover == null: return
	var on := mover.current_animation == "Slash"
	Wardrobe.sweep(trail, mover.current_animation_position * 60.0 if on else -1.0)
	if mover.has_meta("then") and (not on or mover.current_animation_position > 0.97):
		var then: String = mover.get_meta("then")
		mover.remove_meta("then")
		mover.play(then, 0.12)

func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventJoypadButton and Pad.mine(ev) and ev.pressed:
		_key({JOY_BUTTON_DPAD_UP: "up", JOY_BUTTON_DPAD_DOWN: "down", JOY_BUTTON_DPAD_LEFT: "left", JOY_BUTTON_DPAD_RIGHT: "right", JOY_BUTTON_A: "ok", JOY_BUTTON_X: "ok", JOY_BUTTON_START: "ok", JOY_BUTTON_B: "back"}.get(ev.button_index, ""))
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		_key({KEY_UP: "up", KEY_DOWN: "down", KEY_LEFT: "left", KEY_RIGHT: "right", KEY_W: "up", KEY_S: "down", KEY_A: "left", KEY_D: "right", KEY_ENTER: "ok", KEY_SPACE: "ok", KEY_ESCAPE: "back", KEY_BACKSPACE: "back"}.get(ev.keycode, ""))
	elif ev is InputEventJoypadMotion and Pad.mine(ev) and ev.axis in [JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y]:
		var was: int = held.get(ev.axis, 0)
		var now := 1 if ev.axis_value > 0.6 else -1 if ev.axis_value < -0.6 else 0 if absf(ev.axis_value) < 0.35 else was
		held[ev.axis] = now
		if now != was and now != 0:
			_key(("right" if now > 0 else "left") if ev.axis == JOY_AXIS_LEFT_X else ("down" if now > 0 else "up"))

func _key(k: String) -> void:
	if going > 0.0 and k in ["ok", "back"]: going = maxf(going, DARK)      # cut short
	if k == "" or going > 0.0:
		return
	var was := [word, sel, step, yes]
	var done := _do(k)
	if k == "ok" and done:
		Look.sound(get_tree(), "select")
	elif [word, sel, step, yes] != was:
		Look.sound(get_tree(), "move")
	if step != "bar" and (was[1] != sel or was[2] == "bar"): _clothes()
	if step in ["slot", "copy"] and was[1] != sel: _stroke("Walk")
	t = 0.0                              # the arrow shows at once
	queue_redraw()

func _do(k: String) -> bool:             # false: A does nothing here (an empty slot to copy or delete)
	match step:
		"bar":
			match k:
				"left": word = posmod(word - 1, WORDS.size())
				"right": word = posmod(word + 1, WORDS.size())
				"back": Saves.leave(get_tree())
				"ok":
					if word == 5: Saves.leave(get_tree())
					elif word == 3: get_tree().change_scene_to_file.call_deferred("res://worlds/world_list.tscn")      # play an own world
					elif word == 4:
						var play = load("res://worlds/world_play.gd")
						play.own = null            # the world used last
						play.edit = true
						get_tree().change_scene_to_file.call_deferred("res://worlds/world_play.tscn")
					else: step = "slot"
		"slot", "copy":
			match k:
				"left", "right": sel ^= 1     # two by two, as the windows stand
				"up", "down": sel ^= 2
				"back":
					if step == "copy": sel = from_slot
					step = "slot" if step == "copy" else "bar"
				"ok":
					if step == "copy":
						if sel == from_slot or not saves[sel].is_empty(): return false      # never over a game: delete it first
						DirAccess.copy_absolute(Saves.path(from_slot + 1), Saves.path(sel + 1))
						saves[sel] = Saves.read(sel + 1)
						step = "bar"
					elif word == 0:
						get_tree().root.set_meta("slot", sel + 1)
						going = 0.001
					elif saves[sel].is_empty(): return false
					elif word == 1:
						from_slot = sel
						step = "copy"
					else:
						step = "sure"
						yes = false
		"sure":
			match k:
				"left", "right": yes = not yes
				"back": step = "slot"
				"ok":
					if yes:
						DirAccess.remove_absolute(Saves.path(sel + 1))
						saves[sel] = {}
					step = "bar"
	return true

func _process(dt: float) -> void:
	t += dt
	frame += 1
	if not keys.is_empty() and frame % 12 == 0:
		_key(keys[0])
		keys.remove_at(0)
	if going > 0.0:
		going += dt
		queue_redraw()
		if not struck and going >= STRIKE and going < DARK:
			struck = true
			_stroke("Stand")
			_sword_sound()
		if going > DARK + 0.4:
			set_process(false)
			get_tree().change_scene_to_file.call_deferred("res://village.tscn")
	var at := shot.slice(1) if shot.size() > 1 else PackedStringArray(["60"])
	if not shot.is_empty() and str(frame) in at:
		var name := shot[0] if at.size() == 1 else shot[0].get_basename() + "_%s.png" % frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(name)
		if name == shot[0] or at[-1] in name: get_tree().quit()
	_moves()
	top.queue_redraw()

func _sword_sound() -> void:
	var f := Look.assets().path_join("sounds/sword.wav")
	if not FileAccess.file_exists(f): return
	var p := AudioStreamPlayer.new()
	p.stream = AudioStreamWAV.load_from_file(f)
	p.volume_db = 6.0                    # as massan.gd: the captures are quiet
	add_child(p)
	p.play()

func _unit() -> float:
	var s := get_viewport_rect().size
	return minf(s.x / 320.0, s.y / 224.0)

func _at(x: float, y: float) -> Vector2:                # a place in the original picture
	var s := get_viewport_rect().size
	var u := _unit()
	return Vector2((s.x - 320.0 * u) / 2.0 + x * u, (s.y - 224.0 * u) / 2.0 + y * u)

func _corner(i: int) -> Vector2:
	return Vector2(17.0 + 144.0 * (i & 1), 9.0 + 80.0 * (i >> 1))

func _glided() -> Vector2:            # how far the chosen window has gone to the middle
	var c := _corner(sel)
	return (Vector2(89, 45) - c) * clampf(going / GLIDE, 0.0, 1.0)

func _draw() -> void:
	var u := _unit()
	draw_rect(get_viewport_rect(), Color.BLACK)
	for i in Saves.COUNT: if going == 0.0 or i != sel: _slot(i)
	_bar(u)
	if going > 0.0:
		Look.arrow(self, _at(WORDS[word][1] - 1.5, 190.5), u * 0.62, 0.0)
		draw_rect(Rect2(Vector2.ZERO, Vector2(get_viewport_rect().size.x, _at(0, 171).y)), Color(0, 0, 0, clampf(going / 0.65, 0.0, 1.0)))
		draw_rect(Rect2(Vector2(0, _at(0, 171).y), get_viewport_rect().size), Color(0, 0, 0, clampf(going / 0.95, 0.0, 1.0)))
		var o := _corner(sel) + _glided()
		draw_rect(Rect2(_at(o.x + 1, o.y + 1), Vector2(140, 76) * u), Color.BLACK)      # his window is see-through: nothing of the others under it
		_slot(sel)
	if walker:
		walker.visible = step != "bar"
		var o := _corner(sel) + _glided() + Vector2(4.0, 25.0) - Vector2(32, 12)
		walker.position = _at(o.x, o.y)
		walker.size = Vector2(96, 72) * u

func _slot(i: int) -> void:
	var u := _unit()
	var on := step == "bar" or i == sel or (step == "copy" and i == from_slot)
	var o := _corner(i) + (_glided() if i == sel else Vector2.ZERO)
	var col := WHITE if on else GREY
	Look.window(self, Rect2(_at(o.x, o.y), Vector2(142, 78) * u), u, on, on)
	var put := func(right: float, y: float, s: String, stretch := Vector2.ONE, pitch := 8.0):      # right end, base line
		Look.text(self, _at(o.x + right - s.length() * pitch, o.y + y), s, u, col, stretch, pitch)
	put.call(20.5, 21.0, "No", Vector2(0.85, 0.85), 6.3)
	put.call(24.4, 21.0, ".", Vector2(0.85, 0.85), 5.0)
	put.call(31.0, 21.0, str(i + 1), Vector2(1.0, 1.25))
	var s := saves[i]
	if s.is_empty():
		put.call(131.0, 66.0, "New Game")
		return
	var most := 4 + int(s.get("life", 0))
	var now := float(s.get("hearts", most))
	Look.hearts(self, _at(o.x + 95.0 - Look.hearts_left(most), o.y + 7.5), u, now, most)
	put.call(44.0, 37.0, "HP", Vector2(0.95, 0.82), 7.0)
	put.call(87.0, 37.0, "%2d/%2d" % [ceili(now - 0.001), most], Vector2(1.0, 1.25))
	put.call(127.0, 37.0, str(int(s.get("gold", 0))), Vector2(1.0, 1.25))
	put.call(134.5, 37.0, "G", Vector2(0.95, 0.66), 7.0)
	put.call(76.5, 53.0, "TIME", Vector2(0.78, 0.82), 5.4)
	var m := int(float(s.get("time", 0.0)) / 60.0)
	put.call(135.0, 53.0, "%d:%02d" % [m / 60, m % 60], Vector2(1.0, 1.25))
	put.call(131.0, 66.0, Saves.place_name(int(s.get("room", 597))) if not s.has("dun") else "Mir Tower")
	if not on:                           # the hearts go dark with their window
		draw_rect(Rect2(_at(o.x + 36, o.y + 6), Vector2(101, 17) * u), Color(0.02, 0.01, 0.10, 0.5))

func _bar(u: float) -> void:
	Look.window(self, Rect2(_at(17, 177), Vector2(286, 30) * u), u, true, true)
	if step == "sure":
		Look.text(self, _at(32, 195), "Delete No.%d?" % (sel + 1), u, WHITE)
		Look.text(self, _at(174, 195), "No", u, WHITE)
		Look.text(self, _at(232, 195), "Yes", u, WHITE)
	elif step == "copy":
		Look.text(self, _at(WORDS[1][1], 195), "Copy No.%d to" % (from_slot + 1), u, WHITE)
	else:
		for w in WORDS:
			Look.text(self, _at(w[1], 195), "Quit" if w[0] == "Title" and not Saves.can_go_back() else w[0], u * 0.80, WHITE, Vector2.ONE, 0.0 if w[0] == "Worlds" else 8.0)      # six words: smaller, else the arrow lies on the word before

func _draw_top() -> void:
	var u := _unit()
	var x: float = (232.0 if yes else 174.0) if step == "sure" else WORDS[word][1]
	if going == 0.0: Look.arrow(top, _at(x - 1.5, 190.5), u if step == "sure" else u * 0.62, t if step in ["bar", "sure"] else 0.0)      # it stands still while a slot is chosen
	if going > 0.0:
		top.draw_rect(get_viewport_rect(), Color(0, 0, 0, smoothstep(DARK, DARK + 0.35, going)))
