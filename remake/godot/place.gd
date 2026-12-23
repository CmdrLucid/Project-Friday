extends "res://massan.gd"
# A place Nigel can leave for another one (2026-12-22): walks him through the passage, fades to black and changes the scene.
# What has to survive the change (where he comes from, hearts, music position, the rest of a test script) travels as meta data of the root.
# village.gd = Massan with the cave open, training.gd = the training ground behind it. massan.gd itself is unchanged.
const FADE := 24                      # passes to black
const Hud := preload("res://hud.gd")
var hud: Control

var journey := {}
var walk_left := 0                    # passes Nigel still walks by himself
var walk_dir := Vector2.ZERO          # height map direction of that walk
var leaving := ""                     # scene to open, "" = staying
var left := 0
var armed := true                     # the passage works only after Nigel has stepped away from it
var veil: ColorRect
var dark := 0.0

const Saves := preload("res://saves.gd")
const Pause := preload("res://pause.gd")
var SAVE_FILE: String:                # the slot that is played (saves.gd), written by the Record Book in the church (shop.gd _save_game)
	get: return Saves.path(Saves.current(get_tree()))

func _test_run() -> bool:
	for k in ["SHOT", "INPUT", "START", "ROOM"]:
		if OS.get_environment("LANDSTALKER_GODOT_" + k) != "":
			return true
	return false

func _take_journey() -> void:
	Saves.adopt_old()
	if get_tree().root.has_meta("journey"):
		journey = get_tree().root.get_meta("journey")
		get_tree().root.remove_meta("journey")
	elif not _test_run() and FileAccess.file_exists(SAVE_FILE):
		# a fresh start with a record: everything as it was written, and Nigel starts in that church (as the original)
		var j = JSON.parse_string(FileAccess.get_file_as_string(SAVE_FILE))
		if j is Dictionary:
			journey = j
			journey.from_save = true
	var bag := OS.get_environment("LANDSTALKER_GODOT_BAG")   # test aid: things in the bag at the start, e.g. "ekeeke:3"
	if bag != "" and not journey.has("bag"):
		journey.bag = {}
		for e in bag.split(","):
			journey.bag[e.get_slice(":", 0)] = int(e.get_slice(":", 1))
	if OS.get_environment("LANDSTALKER_GODOT_GOLD") != "" and not journey.has("gold"):      # test aid: golds at the start
		journey.gold = int(OS.get_environment("LANDSTALKER_GODOT_GOLD"))
	if OS.get_environment("LANDSTALKER_GODOT_ARMOUR") != "":      # test aid: what he wears at the start, e.g. steel_breast
		journey.armour = OS.get_environment("LANDSTALKER_GODOT_ARMOUR")
	# test aid: which parts of the fight feel are on, e.g. "hit,early,step,dodge,run,shake,rumble" or "old" for none (massan.gd `feel`)
	var parts := OS.get_environment("LANDSTALKER_GODOT_FEEL")
	if journey.has("feel"):
		feel = journey.feel
	elif parts != "":
		for k in feel:
			feel[k] = parts.split(",").has(k)
	var cl := CanvasLayer.new()
	cl.layer = 5
	add_child(cl)
	veil = ColorRect.new()
	veil.color = Color(0, 0, 0, 0)
	veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	veil.set_anchors_preset(Control.PRESET_FULL_RECT)
	cl.add_child(veil)
	var hl := CanvasLayer.new()           # the HUD (hud.gd), under the veil so it fades with the picture
	hl.layer = 3
	add_child(hl)
	hud = Hud.new()
	hl.add_child(hud)

func _setup_audio(base: String) -> void:
	super(base)
	var w := base.path_join("sounds/door.wav")
	if FileAccess.file_exists(w):
		var pl := AudioStreamPlayer.new()
		pl.stream = AudioStreamWAV.load_from_file(w)
		pl.volume_db = 4.0
		add_child(pl)
		sfx["door"] = pl

func _arrive(at: Vector2, dir: Vector2, passes: int) -> void:
	# out of the dark: Nigel stands in the cave and walks out
	pos = Vector3(at.x, at.y, 0)
	prev_pos = pos
	cam_z = 0.0
	facing = atan2(dir.x, dir.y)
	walk_dir = dir
	walk_left = passes
	armed = false
	dark = 1.0
	veil.color.a = 1.0
	_place_hero()
	target = _hero_point()
	if music and journey.has("music"):
		music.seek(journey.music)
	if journey.has("steps"):
		script_steps = journey.steps

func _leave(scene: String, dir: Vector2) -> void:
	leaving = scene
	_play("door")                       # the original's room change sound $55 (WarpToRoom $00620E), before the fade as there
	left = 0
	walk_dir = dir
	walk_left = FADE + 10

func _stick() -> Vector2:
	if walk_left > 0:
		# a direction on the map in the terms of the camera stick (reverse of _physics_process)
		var a := deg_to_rad(yaw)
		return Vector2(walk_dir.dot(Vector2(cos(a), -sin(a))), -walk_dir.dot(Vector2(-sin(a), -cos(a))))
	return super()

func _pack() -> Dictionary:
	var j := {"feel": feel}
	for k in ["chests", "bag", "life", "gold", "bought", "hearts", "armour", "time"]:   # opened chests, things found, life stocks: until the game is closed (no saving yet)
		if journey.has(k):
			j[k] = journey[k]
	if music and music.playing:
		j.music = music.get_playback_position()
	if not script_steps.is_empty():
		j.steps = script_steps
	return j

# ---- Quick Items (user 2026-12-22: d-pad UP / RIGHT, the discs a triangle as in the modern HUD; B is the dodge and Y Friday in the remake; keys 1 / 2) ----
const QUICK := ["ekeeke", ""]          # what lies on up / right; no inventory menu yet to change it

func _unhandled_input(ev: InputEvent) -> void:
	if (ev is InputEventJoypadButton and ev.pressed and ev.button_index == JOY_BUTTON_START) or (ev is InputEventKey and ev.pressed and not ev.echo and ev.keycode == KEY_ESCAPE):
		if leaving == "":
			add_child(Pause.new())
		get_viewport().set_input_as_handled()
		return
	var k := -1
	if ev is InputEventJoypadButton and ev.pressed:
		k = 0 if ev.button_index == JOY_BUTTON_DPAD_UP else 1 if ev.button_index == JOY_BUTTON_DPAD_RIGHT else -1
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		k = 0 if ev.keycode == KEY_1 else 1 if ev.keycode == KEY_2 else -1
	if k >= 0 and talk_mode == "" and leaving == "":
		_quick(QUICK[k])
	super(ev)

func _quick(item: String) -> void:
	var bag: Dictionary = journey.get("bag", {})
	if item == "" or int(bag.get(item, 0)) <= 0:
		return
	if item == "ekeeke":
		# ItemUseEkeEke / EkeEkeHealthRecover $0086FA: half the max life, at least 10 hearts, then SND_HealthRecover2 $5A (used even when full, as there)
		var v := _hud_values()
		_set_life(minf(v[1], v[0] + maxf(v[1] / 2.0, 10.0)))
		bag.ekeeke = int(bag.ekeeke) - 1
		journey.bag = bag
		_play("heal")
		print("quick: EkeEke eaten, %d left" % bag.ekeeke)

func _process(dt: float) -> void:
	super(dt)
	journey.time = float(journey.get("time", 0.0)) + dt      # play time, shown in the save slots

func _set_life(hearts: float) -> void:   # training.gd keeps its own health
	journey.hearts = hearts

func _max_hearts() -> int:               # 4 at the start, one more per Life Stock
	return 4 + int(journey.get("life", 0))

func _hud_values() -> Array:            # life in hearts, max hearts, golds; training.gd has its own
	var most := _max_hearts()
	return [float(journey.get("hearts", most)), most, int(journey.get("gold", 200))]

# ---- armour (user 2026-12-23: the iron harness of the shop is the upgrade of the leather one Nigel wears, and he shall wear exactly that one) -----
# His model is not changed: the leather harness is hidden and the ware itself (recipes/steel_breast.py) hangs on the bone of his chest, fitted to the measure of the leather one.
# ArmourDefence $00770E of the original: enemy damage x 0.9 with it (training.gd _hurt).
const ARMOURS := {"steel_breast": {"share": 0.9, "file": "steel_breast/Steel_Breast.glb", "size": Vector3(1.09, 1.02, 1.22), "shift": Vector3(-0.06, 0, 0.10)}}      # a little wider than the leather: the shirt came through at armpit and ribs
var worn := ""

func _armour_share() -> float:
	return ARMOURS[worn].share if ARMOURS.has(worn) else 1.0

func _bounds(n: Node3D) -> AABB:                  # of all meshes below n, in the space of n
	var box := AABB()
	var first := true
	for m in n.find_children("*", "MeshInstance3D", true, false):
		var t := Transform3D.IDENTITY
		var k: Node = m
		while k != n:
			t = (k as Node3D).transform * t
			k = k.get_parent()
		var b: AABB = t * m.mesh.get_aabb()
		box = b if first else box.merge(b)
		first = false
	return box

func _wear(what: String) -> void:
	worn = what
	if hero == null or not ARMOURS.has(what):
		return
	var leather: MeshInstance3D = null
	for m in hero.find_children("*", "MeshInstance3D", true, false):
		if String(m.name).contains("Leather cuirass"):
			leather = m
	var bones: Skeleton3D = skel
	var chest := bones.find_bone("Body") if bones else -1
	var base := OS.get_environment("LANDSTALKER_REMAKE_ASSETS")
	var n := _model(base if base != "" else OS.get_environment("HOME") + "/.landstalker_remake/assets", {"file": ARMOURS[what].file})
	if leather == null or chest < 0 or n == null:
		push_warning("armour: the figure has no leather harness or chest bone")
		return
	var want: AABB = leather.mesh.get_aabb()       # lies in the space of the skeleton at rest
	var have := _bounds(n)
	var k: Vector3 = want.size / have.size * ARMOURS[what].size
	var hook := BoneAttachment3D.new()
	hook.bone_name = "Body"
	bones.add_child(hook)
	hook.add_child(n)
	var place := Transform3D(Basis.from_scale(k), want.get_center() + ARMOURS[what].shift - have.get_center() * k)
	n.transform = bones.get_bone_global_rest(chest).affine_inverse() * place
	leather.visible = false
	for m in n.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var mat: Material = m.get_active_material(i)
			if mat is BaseMaterial3D and self.get("spec") != null:      # inside: no cast shadows on figures (room.gd _face_light)
				var own := mat.duplicate() as BaseMaterial3D
				own.disable_receive_shadows = true
				m.set_surface_override_material(i, own)

func _physics_process(dt: float) -> void:
	super(dt)
	if worn != journey.get("armour", ""):
		_wear(journey.get("armour", ""))
	if hud:
		var v := _hud_values()
		hud.show_values(v[0], v[1], v[2])
		hud.show_items(int(journey.get("bag", {}).get(QUICK[0], 0)))
	if walk_left > 0:
		walk_left -= 1
	if leaving != "":
		left += 1
		if left == FADE + 4:
			get_tree().root.set_meta("journey", _pack())
			get_tree().change_scene_to_file.call_deferred(leaving)
	dark = clampf(dark + (1.0 if leaving != "" else -1.0) / FADE, 0.0, 1.0)
	veil.color.a = smoothstep(0.0, 1.0, dark)
	if music:
		music.volume_db = lerpf(_music_db(), _music_db() - 14.0, dark)

var music_db := INF
func _music_db() -> float:
	if music_db == INF:
		music_db = music.volume_db
	return music_db
