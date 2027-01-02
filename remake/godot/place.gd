extends "res://massan.gd"
# A place Nigel can leave for another one (2026-12-22): walks him through the passage, fades to black and changes the scene.
# What has to survive the change (where he comes from, hearts, music position, the rest of a test script) travels as meta data of the root.
# village.gd = Massan with the cave open, training.gd = the training ground behind it. massan.gd itself is unchanged.
const GAUGED := ["magic_sword", "thunder_sword", "ice_sword", "gaia_sword"]      # swords that take a charge
const FADE := 14                      # passes to black (24 until 2026-12-26: shorter changes of room)
const Hud := preload("res://hud.gd")
var hud: Control

var journey := {}
func _led() -> bool: return walk_left > 0 or leaving != ""
var walk_left := 0                    # passes Nigel still walks by himself
var walk_dir := Vector2.ZERO          # height map direction of that walk
var leaving := ""                     # scene to open, "" = staying
var left := 0
var armed := true                     # the passage works only after Nigel has stepped away from it
var veil: ColorRect
var dark := 0.0

const Saves := preload("res://saves.gd")
const Menu := preload("res://menu.gd")
var SAVE_FILE: String:                # the slot that is played (saves.gd), written by the Record Book in the church (shop.gd _save_game)
	get: return Saves.file(get_tree())

# Places without a charge mechanic still show the equipped sword's normal sweep.
func _tint_arc(mi: MeshInstance3D) -> void:
	preload("res://wardrobe.gd").tint_stroke(mi, journey.get("sword", ""), false)

func _test_run() -> bool:
	for k in ["SHOT", "INPUT", "START", "ROOM", "OUT", "DUN", "ROBOT"]:
		if OS.get_environment("LANDSTALKER_GODOT_" + k) != "":
			return true
	return false

func _take_journey() -> void:
	Menu.use_settings()
	cam_speed = Menu.camera()
	free_cam = Menu.free_camera(_test_run())
	jump_sound = bool(Menu.settings().get("jump_sound", true))
	drop_shadow = bool(Menu.settings().get("drop_shadow", true))
	live_gaia = bool(Menu.settings().get("live_gaia", true))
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
	if OS.get_environment("LANDSTALKER_GODOT_LIFE") != "" and not journey.has("life"):      # test aid: so many hearts more than the four at the start
		journey.life = int(OS.get_environment("LANDSTALKER_GODOT_LIFE"))
	if OS.get_environment("LANDSTALKER_GODOT_ARMOUR") != "":      # test aid: what he wears at the start, e.g. steel_breast
		journey.armour = OS.get_environment("LANDSTALKER_GODOT_ARMOUR")
	# test aid: which parts of the fight feel are on, e.g. "hit,early,step,dodge,run,shake,rumble" or "old" for none (massan.gd `feel`)
	var parts := OS.get_environment("LANDSTALKER_GODOT_FEEL")
	if journey.has("feel"):
		feel = journey.feel
	elif parts != "":
		for k in feel:
			feel[k] = parts.split(",").has(k)
	elif not _test_run() and Menu.settings().get("rumble", false): feel.rumble = true
	var cl := CanvasLayer.new()
	cl.layer = 5
	add_child(cl)
	veil = ColorRect.new()
	veil.color = Color(0, 0, 0, 0)
	veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	veil.set_anchors_preset(Control.PRESET_FULL_RECT)
	cl.add_child(veil)
	for k in OS.get_environment("LANDSTALKER_GODOT_FLAGS").split(",", false):      # test aid: story flags that are set at the start, e.g. "0.0,2.1"
		if not journey.has("from"):
			_set_flag(k)
	var hl := CanvasLayer.new()           # the HUD (hud.gd), under the veil so it fades with the picture
	hl.layer = 3
	add_child(hl)
	hud = Hud.new()
	hl.add_child(hud)

func _setup_audio(base: String) -> void:
	super(base)
	for n in ["door", "fall", "gate"]:
		var w := base.path_join("sounds/%s.wav" % n)
		if not FileAccess.file_exists(w): continue
		var pl := AudioStreamPlayer.new()
		pl.stream = _wav(w)
		pl.volume_db = 4.0
		add_child(pl)
		sfx[n] = pl

func _leave_sound() -> String:        # room.gd, dungeon.gd: "fall" when he leaves through a hole, "" when something carries him
	return "door"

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
	if music and journey.has("music") and journey.get("piece", "1") == _music_piece():
		music.seek(journey.music)
	if journey.has("steps"):
		script_steps = journey.steps

func _leave(scene: String, dir: Vector2) -> void:
	leaving = scene
	if testing: print("leave: sound '%s'%s" % [_leave_sound(), "" if sfx.has(_leave_sound()) or _leave_sound() == "" else " MISSING"])
	_play(_leave_sound())      # $54 SND_Fall in a pit (HandleFloorPit $00634A), else the room change sound $55 (WarpToRoom $00620E), before the fade as there
	left = 0
	walk_dir = dir
	walk_left = FADE + 10

const WorldSave := preload("res://worlds/world_save.gd")
func _quits() -> void:                # menu.gd, File Select and Quit: an own world that is played remembers where he was; the game itself only knows the Record Books
	if not get_tree().root.has_meta("own_played") or leaving != "" or "health" in self and int(get("health")) <= 0: return
	var j := _pack()
	_place_in_world(j)
	WorldSave.keep(get_tree(), j)
func _place_in_world(_j: Dictionary) -> void: pass      # worlds/world_play.gd; in a house and in a room it is the door he came in by (journey "world_door")
func _going() -> void: pass          # right before the scene changes (route.gd: the land comes along)

func _may_sprint() -> bool: return walk_left <= 0 and leaving == ""

func _stick() -> Vector2:
	if walk_left > 0:
		# a direction on the map in the terms of the camera stick (reverse of _physics_process)
		var a := deg_to_rad(yaw)
		return Vector2(walk_dir.dot(Vector2(cos(a), -sin(a))), -walk_dir.dot(Vector2(-sin(a), -cos(a))))
	return super()

func _pack() -> Dictionary:
	var j := {"feel": feel}
	for k in ["chests", "bag", "life", "gold", "bought", "hearts", "armour", "own", "ring", "sword", "charge", "golden", "boots", "seen", "quick", "time", "flags", "greenpea", "hens", "poison", "confused", "cursed", "paralysed"]:   # flags = what has happened for good (swamp_gate); opened chests, things found, life stocks: until the game is closed (no saving yet)
		if journey.has(k):
			j[k] = journey[k]
	if music and music.playing:
		j.music = music.get_playback_position()
		j.piece = _music_piece()
	if not script_steps.is_empty() and not get_tree().root.has_meta("robot"):
		j.steps = script_steps
	return j

# ---- Quick Items (user 2026-12-22: d-pad UP / RIGHT, the discs a triangle as in the modern HUD; B is the dodge and Y Friday in the remake; keys 1 / 2) ----
const QUICK := ["ekeeke", ""]          # what lies on up / right at the start; the menu changes it (journey.quick)
const HUD_PICS := {"ekeeke": "EkeEke", "idol_stone": "Idol_Stone", "garlic": "Garlic", "key": "Key"}
func _quick_list() -> Array: return journey.get("quick", QUICK)
func _quick_put(item: String) -> String:      # menu.gd, Y: on the free disc or the right one, then it changes places with the other, then off
	var q: Array = _quick_list().duplicate()
	var now := q.find(item)
	if now < 0:
		now = 0 if q[0] == "" else 1
		q[now] = item
	elif now == 1: q = [q[1], q[0]]
	else: q[0] = ""
	journey.quick = q
	return ["Off the quick buttons", "On the upper quick button", "On the right quick button"][q.find(item) + 1]

func _unhandled_input(ev: InputEvent) -> void:
	if (ev is InputEventJoypadButton and Pad.mine(ev) and ev.pressed and ev.button_index == JOY_BUTTON_START) or (ev is InputEventKey and ev.pressed and not ev.echo and ev.keycode == KEY_ESCAPE):
		if leaving == "":
			_open_menu()
		get_viewport().set_input_as_handled()
		return
	if ev is InputEventJoypadButton and Pad.mine(ev) and ev.pressed and ev.button_index == JOY_BUTTON_LEFT_STICK and leaving == "" and talk_mode == "" and script_steps.is_empty() and BuildMode.possible(self):
		_open_build()                      # a click of the left stick (user 2027-01-01), where a room can be changed
		get_viewport().set_input_as_handled()
		return
	var k := -1
	if ev is InputEventJoypadButton and Pad.mine(ev) and ev.pressed:
		k = 0 if ev.button_index == JOY_BUTTON_DPAD_UP else 1 if ev.button_index == JOY_BUTTON_DPAD_RIGHT else -1
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		k = 0 if ev.keycode == KEY_1 else 1 if ev.keycode == KEY_2 else -1
	if k >= 0 and talk_mode == "" and leaving == "":
		_quick(_slot(k))
	super(ev)

const BuildMode := preload("res://build_mode.gd")
func _open_build() -> void:            # also menu.gd, row Build Mode
	if not BuildMode.possible(self): return
	var m := BuildMode.new()
	m.g = self
	add_child(m)
func _open_menu() -> void:
	var m := Menu.new()
	m.g = self
	add_child(m)

func _slot(k: int) -> String:           # the free disc holds the Idol Stone until it has opened the gate of the swamp shrine
	if _quick_list()[k] == "" and k == 1 and int(journey.get("bag", {}).get("idol_stone", 0)) > 0 and not journey.get("flags", {}).has("swamp_gate"):
		return "idol_stone"
	return _quick_list()[k]

# ---- story (2026-12-23): the flags of the original (g_Flags $FF1000, "byte.bit" as in landstalker/docs/FLAGS.md) that stay for good, kept in journey.flags ----
func _flag(k: String) -> bool:
	return journey.get("flags", {}).has("swamp_gate" if k == "0.6" else k)

func _set_flag(k: String) -> void:
	var f: Dictionary = journey.get("flags", {})
	f["swamp_gate" if k == "0.6" else k] = true
	journey.flags = f
	print("story: flag %s" % k)

func _use_idol() -> bool:               # route.gd: before the gate in 433
	return false

func _gust_stops(_p: Vector3) -> bool: return false      # training.gd: ground and people; acts.gd: things
func _use_here(_item: String) -> bool: return false      # King Nole's labyrinth (areas/labyrinth.gd): lantern, logs
func _gaia() -> bool: return false     # training.gd: enemies in the room; areas/destel.gd: the lava before the Lake Shrine

# The four bad conditions of the original (AddStatusEffect $01776C): poison (training.gd), confusion (he walks the other way round, until it is cured), curse (he cannot draw his sword, until it is cured), paralysis (20 seconds, or a blow wakes
# him).  Black mushrooms (56) give all of them; the priest cures the first three, 10 / 50 / 50 golds.  The Mars Stone keeps poison and paralysis away, the Moon Stone the other two.
const ILL := ["poison", "paralysed", "confused", "cursed"]
const CURES := {"mind_repair": ["confused"], "anti_paralyze": ["paralysed"], "detox_grass": ["poison"], "restoration": ["poison", "confused", "paralysed"]}      # the curse only the priest or the Anti-Curse Book lifts (ItemUseRestoration $008A12 clears 0 1 2; user 2027-01-02: as in the original)
const NUMB := 1600                        # passes ($04B0 = 1200 pictures there)
func _ill(what: String) -> bool:          # does it work on him now (not in a scene that leads him)
	return journey.has(what) and talk_mode == "" and walk_left == 0 and not ("held" in self and get("held"))

func _strike_ill(what: String) -> void:
	var ring: String = journey.get("ring", "")
	if ring == "mars_stone" and what in ["poison", "paralysed"] or ring == "moon_stone" and what in ["confused", "cursed"]: return
	if what == "poison":
		if has_method("_poisoned"): call("_poisoned")
		return
	journey[what] = {"n": NUMB, "blows": 0} if what == "paralysed" else true
	_play("poison")
	if testing: print("ill: %s" % what)

func _ill_works() -> void:
	if journey.has("paralysed") and _ill("paralysed"):
		journey.paralysed.n = int(journey.paralysed.n) - 1
		if int(journey.paralysed.n) <= 0: journey.erase("paralysed")
	_show_ails()
	if hud: hud.show_ill(["Paralysed"] if journey.has("paralysed") else [], journey.has("confused"), journey.has("cursed"))

const Ails := preload("res://ails.gd")
var ails: Node3D
func _show_ails() -> void:               # over his head, one pass
	var what: String = Ails.worst(journey) if hero != null and skel != null and hero.is_visible_in_tree() else ""
	if ails == null:
		if what == "": return
		ails = Ails.new()
		world.add_child(ails)
	ails.step(what, facing)

func _place_ails() -> void:              # with the picture, he moves between two passes
	if ails == null or not ails.visible or skel == null: return
	ails.global_position = (skel.global_transform * skel.get_bone_global_pose(skel.find_bone("Head"))).origin

func _quick(item: String) -> void:
	var bag: Dictionary = journey.get("bag", {})
	if item == "" or int(bag.get(item, 0)) <= 0:
		return
	if item == "idol_stone":
		if not _use_idol():
			_play("move")                   # nothing happens anywhere else (ItemUseIdolStone $008AC4)
		return
	if item == "dahl":                       # all hearts at once (item 45 of the original)
		_set_life(_hud_values()[1])
		bag.dahl = int(bag.dahl) - 1
		journey.bag = bag
		_play("heal")
		print("quick: Dahl drunk, %d left" % bag.dahl)
	if CURES.has(item):
		var gone: Array = CURES[item].filter(func(k): return journey.has(k))
		if gone.is_empty():
			_play("move")
			return
		for k in gone: journey.erase(k)
		bag[item] = int(bag[item]) - 1
		journey.bag = bag
		_play("heal")
		return
	if item in ["detox_grass", "restoration"]:      # ItemUseDetoxGrass $008718; ItemUseRestoration: all three conditions, of which the remake knows the poison
		if not journey.has("poison"):
			_play("move")
			return
		journey.erase("poison")
		bag[item] = int(bag[item]) - 1
		journey.bag = bag
		_play("heal")
		return
	if item == "gaia_statue":                # ItemUseGaiaStatue: it is only used up where something happens
		if _gaia():
			bag.gaia_statue = int(bag.gaia_statue) - 1
			journey.bag = bag
		else: _play("move")
		return
	if item == "pawn_ticket":                # ItemUsePawnTicket $0088CC: once (57.7), every heart he has becomes 10 golds, hardly one stays
		var has: Dictionary = journey.get_or_add("flags", {})
		var hearts: int = floori(_hud_values()[0])
		if has.has("57.7") or hearts < 1:
			_play("move")
			return
		has["57.7"] = 1
		_set_life(255.0 / 256.0)
		var purse_ := mini(9999, int(_hud_values()[2]) + 10 * hearts)
		journey.gold = purse_
		if "gold" in self: set("gold", purse_)
		_play("heal")
		return
	if item == "golden_statue":              # ItemUseGoldenStatue: 600 passes with a full charge; without a sword that can be charged it is not wasted
		if not GAUGED.has(journey.get("sword", "")):
			_play("move")
			return
		journey.golden = 600
		bag.golden_statue = int(bag.golden_statue) - 1
		journey.bag = bag
		_play("magic")
		return
	if item in ["short_cake", "spell_book", "oracle_stone", "death_statue"]:
		_odd_thing(item, bag)
		return
	if item in ["lantern", "logs", "gola_eye"]:
		if not _use_here(item): _play("move")
		return
	if not item in Menu.USABLE: _play("move")      # nothing happens
	if item == "ekeeke":
		# ItemUseEkeEke / EkeEkeHealthRecover $0086FA: half the max life, at least 10 hearts, then SND_HealthRecover2 $5A (used even when full, as there)
		var v := _hud_values()
		_set_life(minf(v[1], v[0] + maxf(v[1] / 2.0, 10.0)))
		bag.ekeeke = int(bag.ekeeke) - 1
		journey.bag = bag
		_play("heal")
		print("quick: EkeEke eaten, %d left" % bag.ekeeke)

# ---- the odd goods of the wholesaler, as the Japanese version has them (user 2026-12-27; names and lines: landstalker/docs/TEXT_LAYER.md section 9; the bag keeps the names of the western version) ----
# spell_book = Pink Book, oracle_stone = Bunny-chan, short_cake = the bunny suit.  item_says = what the menu or the screen says about it.
var item_says := ""
const LUCKY := ["ekeeke", "golden_statue", "gaia_statue", "dahl", "detox_grass", "mind_repair", "restoration", "casino_ticket"]      # DeathStatueItemBonus $0089E0
func _odd_thing(item: String, bag: Dictionary) -> void:
	var last := true                       # it is used up
	var sound := "heal"
	match item:
		"short_cake":                      # PostUseShortcake: one time in two all hearts and nine EkeEke, else hardly a heart and none
			var luck := randi() % 2 == 1
			_set_life(_hud_values()[1] if luck else 255.0 / 256.0)
			bag.ekeeke = 9 if luck else 0
			sound = "heal" if luck else "poison"
			item_says = "Friday loves the suit!" if luck else "Friday is furious!"
		"spell_book":                      # ItemUseSpellbook: read once, then it is gone
			sound = "poison"
			item_says = "It only made Nigel dizzy ..."
		"oracle_stone":                    # ItemUseOracleStone, share of the rooms he has been in (sub_DBC4 $00DBC4: + 3, of 642); he keeps it
			last = false
			sound = "found"
			item_says = "Bunny-chan: you know %d%% of this island!" % mini(100, (journey.get("seen", {}).size() + 3) * 100 / 642)
		"death_statue":                    # ItemUseDeathStatue: of 20 numbers 8 a bad condition (the remake has the poison), 4 all hearts, 8 nine pieces of one thing
			var n := randi() % 20
			item_says = "Something totally baffling happened!"
			if n < 8:
				sound = "poison"
				_strike_ill(ILL[n % 4])
			elif n < 12: _set_life(_hud_values()[1])
			else:
				var gift: String = LUCKY[n - 12]
				bag[gift] = 1 if gift == "casino_ticket" else 9
	if last: bag[item] = int(bag[item]) - 1
	journey.bag = bag
	_play(sound)
	print("quick: %s, %s" % [item, item_says])
	if get_children().any(func(c): return c is Menu and not c.is_queued_for_deletion()): return      # the menu says it
	if has_method("_say"): call("_say", item_says)
	item_says = ""

func _been_here() -> void:                # every room counts once (SetRoomVisited $00293C)
	var n := int(get("number")) if "number" in self else 0
	if n <= 0: return
	var seen: Dictionary = journey.get("seen", {})
	if not seen.has(str(n)):
		seen[str(n)] = 1
		journey.seen = seen

func _process(dt: float) -> void:
	super(dt)
	_place_ails()
	journey.time = float(journey.get("time", 0.0)) + dt      # play time, shown in the save slots

func _set_life(hearts: float) -> void:   # training.gd keeps its own health
	journey.hearts = hearts

func _max_hearts() -> int:               # 4 at the start, one more per Life Stock
	return 4 + int(journey.get("life", 0))

func _hud_values() -> Array:            # life in hearts, max hearts, golds; training.gd has its own
	var most := _max_hearts()
	return [float(journey.get("hearts", most)), most, int(journey.get("gold", 200))]

# ---- armour (user 2026-12-23: the iron harness of the shop is the upgrade of the leather one Nigel wears, and he shall wear exactly that one; then the other three too) -----
# His model is not changed: the leather harness is hidden and the ware itself hangs on the bone of his chest. recipes/steel_breast.py and nigel_armours.py build them ON his body
# (lib/bodyplate.py): the ware is SHOP times as large and stands on BASE, here it is turned back with the same two numbers.
# share = ArmourDefence $00770E of the original: enemy damage x 0.9 / 0.8 / 0.7 / 0.5 (training.gd _hurt).
const ARMOURS := {"steel_breast": {"share": 0.9, "file": "steel_breast/Steel_Breast.glb"}, "chrome_breast": {"share": 0.8, "file": "nigel_armours/Chrome_Breast.glb"},
	"shell_breast": {"share": 0.7, "file": "nigel_armours/Shell_Breast.glb"}, "hyper_breast": {"share": 0.5, "file": "nigel_armours/Hyper_Breast.glb"}}
const Staff := preload("res://staff.gd")
const ARMOUR_SHOP := 2.7
const ARMOUR_BASE := Vector3(0, 14.55, 0.35)
var worn := ""
var harness: BoneAttachment3D

func _armour_share() -> float:
	return ARMOURS[worn].share if ARMOURS.has(worn) else 1.0

func _wear(what: String) -> void:
	worn = what
	if testing: print("harness: '%s', boots '%s'" % [worn, shod])
	if hero == null:
		return
	if harness:
		harness.queue_free()
		harness = null
	var leather: MeshInstance3D = null
	for m in hero.find_children("*", "MeshInstance3D", true, false):
		if String(m.name).contains("Leather cuirass"):
			leather = m
	if leather:
		leather.visible = true
	load("res://wardrobe.gd").straps(hero, ARMOURS.has(what))
	if not ARMOURS.has(what):
		return
	var bones: Skeleton3D = skel
	var chest := bones.find_bone("Body") if bones else -1
	var n := _model(preload("res://where.gd").assets(), {"file": ARMOURS[what].file})
	if leather == null or chest < 0 or n == null:
		push_warning("armour: the figure has no leather harness or chest bone, or the model is missing")
		return
	harness = BoneAttachment3D.new()
	harness.bone_name = "Body"
	bones.add_child(harness)
	harness.add_child(n)
	n.transform = bones.get_bone_global_rest(chest).affine_inverse() * Transform3D(Basis.from_scale(Vector3.ONE / ARMOUR_SHOP), ARMOUR_BASE)
	leather.visible = false
	for m in n.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var mat: Material = m.get_active_material(i)
			if mat is BaseMaterial3D and self.get("spec") != null:      # inside: no cast shadows on figures (room.gd _face_light)
				var own := mat.duplicate() as BaseMaterial3D
				own.disable_receive_shadows = true
				m.set_surface_override_material(i, own)

var shod := ""                         # which boots of the bag he wears
var shod_on: Node3D                    # the figure they are on
func _shoes() -> void:
	var want: String = journey.get("boots", "")
	if hero == null or want == shod and (shod_on == hero or want == ""): return
	shod = want
	shod_on = hero
	var n: int = preload("res://shoes.gd").dress(hero, want != "", want)
	if testing: print("boots: %s, %d parts" % [want, n])

var staff_on: Node3D                   # the figure that has the magic staff on his belt
func _staff() -> void:                 # the wooden magic staff, a small snail on his belt once he has found it (staff.gd)
	if hero == null: return
	var has: bool = Staff.found(journey)
	if has == (staff_on == hero): return
	staff_on = hero if has else null
	Staff.wear(hero, has)

func _physics_process(dt: float) -> void:
	super(dt)
	_been_here()
	_ill_works()
	_shoes()
	_staff()
	if worn != journey.get("armour", ""):
		var own: Array = journey.get("own", [])      # every armour he ever wore stays his (menu.gd)
		for a in [worn, journey.get("armour", "")]:
			if a != "" and not a in own: own.append(a)
		journey.own = own
		_wear(journey.get("armour", ""))
	if hud:
		var v := _hud_values()
		hud.show_values(v[0], v[1], v[2])
		hud.show_sword(str(journey.get("sword", "")), float(journey.get("charge", 0)) / 12800.0)
		hud.show_dog(journey.get("flags", {}).has("as_dog"))
		hud.show_poison(int(journey.poison.left) if journey.has("poison") else 0)
		hud.show_items(int(journey.get("bag", {}).get(_slot(0), 0)), HUD_PICS.get(_slot(1), _slot(1)), HUD_PICS.get(_slot(0), _slot(0)), int(journey.get("bag", {}).get(_slot(1), 0)))
	if walk_left > 0:
		walk_left -= 1
	if leaving != "":
		left += 1
		if left == FADE + 4:
			get_tree().root.set_meta("journey", _pack())
			_going()
			if get_tree().root.has_meta("own_played"): WorldSave.keep(get_tree(), get_tree().root.get_meta("journey"))      # an own world remembers by itself at every door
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
