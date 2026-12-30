extends "res://shop.gd"
# THE STORY IN MERCATOR (user 2026-12-24): the fortune teller makes Nigel look like Pockets so that Madame Yard's lets him in, General Arthur is found out there and invites him; the castle, the duke's audience, Kayla in her
# bath, the banquet, the night.  Who moves when comes from the behaviour programs of the original (rooms/story.json, played by acts.gd); here are its scenes (what is said and what happens then, CSA_003A .. CSA_0063 of
# dialogueactions.asm), the recorded walks of Nigel (InputPlayback $01085E), the places that start something (TA_23 .. TA_2A) and the looks and gestures (acting.gd).
# Flags: 5.6 Linda has sent him away, 3.4 he looks like Pockets, 3.6 Friday broke in, 3.5 Arthur's invitation, 18.1 greeted by the duke, 18.0 a maid leads him, 18.2 his room, 18.3 Arthur sends him to the banquet, 18.5 Kayla, 18.6 called to the banquet, 18.4 banquet over, 20.0 the night over.
# Test aids: LANDSTALKER_GODOT_FLAGS=5.6,3.4 ... (flags at the start), LANDSTALKER_GODOT_ROOM.
const LINES := {58: ["0621"], 61: ["05EA", "05EB"], 62: ["05EF", "05F0", "05F1", "05F2"], 63: ["05F3"], 64: ["05F4"], 65: ["05F5"], 67: ["05F6"], 68: ["0603"], 69: ["0604"], 70: ["0605", "0606"], 71: ["0607", "0608"],
	74: ["0609", "060A", "060B", "060C", "060D", "060E", "060F", "0610"], 75: ["0611", "0612", "0613"], 76: ["0614", "0615"], 77: ["0616"], 78: ["0617", "0618", "0619", "061A", "061B", "061C", "061D", "061E", "061F"], 80: ["0620"], 81: ["0622"],
	82: ["0623", "0625", "0626"], 84: ["062B"], 90: ["0630", "0631"], 92: ["0643", "0644"], 93: ["0645"], 96: ["0646", "0647", "0648", "0649", "064A"], 97: ["064B", "064C", "064D", "064E"], 100: ["065B"], 101: ["065C"], 221: ["075F", "0760"]}      # 221: Verla, room 723: the sword they found lies in the well
const DUKE := {156: ["06A5", "06A6"], 158: ["06A7", "06A8"], 159: ["06A9", "06AA", "06AB", "06AC"], 160: ["06AD", "06AE", "06AF", "06B0", "06B1", "06B2", "06B3", "06B4"], 161: ["06B5", "06B6", "06B7"], 162: ["06B8", "06B9"], 163: ["06BA", "06BB"]}      # 53, back from Mir's tower: the duke drops them all
const PIT := Rect2(256, 224, 64, 64)      # 53: the floor before the throne that opens (TileSwap 1)
const WHO := {"Helga": ["07CC"], "Marty": ["07CB"], "Kayla": ["06AD", "06AE", "06AF", "06B0", "06B3", "06B4", "06B7"], "Wally": ["06B1", "06B5"], "Ink": ["06B2", "06B6"], "Linda": ["05F3", "05F4", "05F5", "05F6", "05F9", "05FC", "05FD", "05FE", "05FF", "0600"], "friday": ["05F7", "05F8", "05FA", "05FB", "0601", "0602", "0629", "062A", "062C", "062F", "064F", "0650", "0651", "0653", "0654", "0655", "0656", "0658", "0659", "065A"],
	"arthur": ["0603", "0604", "0605", "0607", "0608", "060A", "060B", "060C", "060D", "060E", "060F", "0610", "0611", "0613", "0622", "0623", "0624", "0625", "0626"], "julie": ["0606", "0609"], "nigel": ["0612", "0652", "0657"], "Butler": ["0614", "0615", "0616"],
	"Duke": ["06A7", "06A8", "06A9", "06AA", "06AB", "06AC", "06B8", "06B9", "06BB", "0617", "0618", "0619", "061A", "061B", "061C", "061D", "061E", "061F", "0632", "0633", "0634", "0635", "0636", "0637", "0638", "0639", "063A", "063B", "063C", "063D", "063E", "063F", "0640", "0641", "0642", "0643", "0644", "0646", "0649", "064A", "064B", "064C", "064D", "064E"],
	"kayla": ["0627", "0628", "062D", "062E"], "ludwig": ["0645", "0647", "0648"], "Maid": ["0620", "0621", "062B", "0630", "0631", "065B"], "Guard": ["065C"], "Fortune teller": ["05EA", "05EB", "05EC", "05ED"], "Shopkeeper": []}
const BUTLER := ["06A5", "06A6"]
const TYPES := {"Linda": 107, "arthur": 110, "julie": 107, "Butler": 1, "Duke": 112, "kayla": 111, "ludwig": 11, "Fortune teller": 63}
# the walks: [0 = to the north (-y), 1 = east, 2 = south, 3 = west, "jump", "sword", "hold", "rest" = stands so long; passes of the original, 2 units each]
# 16: he stays behind Arthur until that one has stepped aside, as there by the collision of the two; 17: he goes ahead into the room (72 to 138), Arthur behind him to 120, Julie locks the door at 72 (measured in the running original 2026-12-27; before he stood on the wrong side of Arthur, user)
const PLAY := {35: [[0, 145], ["jump", 1], [0, 33], [3, 25]], 36: [[0, 145], ["jump", 1], [0, 33], [3, 33]], 37: [[1, 25]], 3: [[2, 18]], 15: [[2, 37]], 16: [["rest", 18], [0, 16], ["rest", 32], [0, 56], [1, 24]], 17: [[1, 33]], 18: [["sword", 1]], 19: [["jump", 1], [0, 72]], 20: [[0, 57], ["jump", 1], [0, 73]], 21: [[0, 145], ["jump", 1], [0, 33]], 22: [[0, 57], [1, 9]],
	23: [[2, 41], [3, 65], [2, 33], [3, 41], [0, 125], [1, 17], [0, 17]], 24: [[0, 25], [1, 81], [0, 121]], 25: [[0, 9], [1, 33], [2, 157], [3, 57]], 26: [[3, 57]], 27: [[1, 49]], 28: [[1, 17]], 29: [[2, 54], [3, 25]], 30: [[3, 33], [0, 65], [1, 9]], 31: [[3, 32], [0, 41], ["jump", 1], [0, 12], [3, 12], [2, 2]], 32: [["jump", 1], [3, 26], [2, 9]], 33: [[1, 20]]}
# where he stands in the original when a room begins with a walk: he is set down there, in the dark, else he stood in front of the one he follows (Arthur in 710, the butler: they walked through him, user 2026-12-25)
const FROM := {53: Vector2(288, 616), 59: Vector2(320, 440), 51: Vector2(288, 616), 60: Vector2(320, 200), 61: Vector2(320, 440), 86: Vector2(56, 376), 94: Vector2(72, 120), 97: Vector2(232, 120), 100: Vector2(40, 88), 710: Vector2(72, 104), 55: Vector2(384, 206), 57: Vector2(384, 206), 85: Vector2(168, 246)}
# and where the other walks begin: he goes there first, the scene waits for him
const START := {707: {15: Vector2(104, 174), 16: Vector2(104, 248)}, 52: {3: Vector2(288, 584)}, 83: {22: Vector2(182, 200)}, 98: {29: Vector2(200, 28)}, 101: {27: Vector2(152, 80)}}
const ENDS := [15, 16, 19, 20, 22, 23, 24, 25, 26, 27, 32]      # after these the original gives him back his controls ($80 at the end); all others hold him until the program says so (time $FE)
const WALK := 0.55                        # units per pass and unit of speed in a led scene: he and the one he follows both walk
const LATER_MUSIC := {51: 7, 55: 7, 59: 7}
const SONG := {4: "♪ Kayla ... Kayla ... ♪", 5: "♪ La la la ... ♪", 6: "♪ The most beautiful thief of all ... ♪", 7: "♪ Ohohohoho! ♪",
	8: "♪ Gold in every pocket ... ♪", 9: "♪ Jewels in every shoe ... ♪", 10: "♪ La la la! ♪", 11: "♪ Kayla takes them all! ♪", 34: "♪ Ohoho! Ohoho! ♪", 35: "♪ And the treasure, too! ♪"}      # our own words; the original shows lines of its song there

var then_do := Callable()                 # what happens when the talk is over
var points: Array = []                    # of the walk: ["go", place, passes] | ["jump"] | ["sword"] | ["hold"]
var night: ColorRect
var night_to := 0.0
var show_t := -1                          # passes of a scene of our own
var show_what := ""
var song_label: Label

func _fit_spec() -> void:
	if spec.has("shop") and spec.shop.has("needs") and not _flag(str(spec.shop.needs)): spec.erase("shop")      # 695: closed until then
	if number == 627: _lantern()
	for l in spec.get("later", []):
		if _flag(l.flag):
			version = int(l.room)
			spec.people = l.people
			spec.talk = l.talk
			if l.has("shop"): spec.shop.merge(l.shop, true)      # 719: the keeper is well again
			break

func _story_talk(_room: int) -> bool: return super(number)      # all versions of a room share their list of speakers

func _ready() -> void:
	super()
	var cl := CanvasLayer.new()
	cl.layer = 0
	add_child(cl)
	night = ColorRect.new()
	night.color = Color(0.0, 0.0, 0.01, 0.0)
	night.set_anchors_preset(Control.PRESET_FULL_RECT)
	night.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cl.add_child(night)
	song_label = Label.new()
	song_label.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	song_label.offset_top = -150.0
	song_label.offset_bottom = -80.0
	song_label.add_theme_font_size_override("font_size", 40)
	song_label.add_theme_constant_override("outline_size", 14)
	song_label.add_theme_color_override("font_color", Color(1.0, 0.86, 0.92))
	song_label.add_theme_color_override("font_outline_color", Color(0.30, 0.08, 0.22))
	song_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	song_label.visible = false
	cl.add_child(song_label)
	if number in Games.HERE:
		games = Games.new()
		games.setup(self)
	_shape_here()
	_helga_door()
	if version == 628 and _flag("38.2"): held = true      # the keeper comes to him (PlaybackInput of the original: he waits)
	if version == 629 and journey.has("again_at"):
		held = true
		veil.color = Color(1, 1, 1, veil.color.a)
		_put_flag(1, 0, true)
	if journey.get("faint", false): _in_bed("called")
	elif journey.get("morning", false): _in_bed("morning")

func _pack() -> Dictionary:
	var j := super()
	for k in ["faint", "morning"]: j.erase(k)
	if warp.size() > 0:
		j.room = warp[0]
		j[warp[1]] = true
	if stay_at.size() > 0: j.again_at = stay_at
	return j

func _speaker(id: String) -> String:
	if id in BUTLER: return "Butler: "
	for who in WHO:
		if id in WHO[who]: return (names[who].get("en", who) if names.has(who) else who) + ": "
	return super(id)

# ---- his shape ------------------------------------------------------------------------------------------------------------
func _note(jump: bool, slash: bool) -> void:
	super(jump, slash and sham == null)      # as Pockets he has no sword

# ---- the recorded walks ---------------------------------------------------------------------------------------------------
func _here() -> int: return version if version > 0 else number

func _playback(n: int) -> void:
	if version == 53 and n == 37:         # the soldiers push him over the edge
		dropped = 0
		return
	turn_to = INF
	to_start = -1
	var here := _here()
	var at := _start_of(n)
	if at == Vector2.INF: at = Vector2(pos.x, pos.y)
	if here == 97 and n == 31:            # to his bed for the night: round the foot of it and up from the side
		_walk_these([["go", Vector2(136, 112)], ["go", Vector2(136, 44)], ["jump"], ["go", Vector2(114, 44)]])
		return
	var way := []
	var up := n in [23, 24]                # stairs all the way; else he gets up a step only by the jump of the recording (he had walked up onto the table of 98)
	for s in PLAY.get(n, []):
		if s[0] is String:
			way.append(s.duplicate())
			if s[0] == "jump": up = true
		else:
			at = _as_far(at, DIRS[s[0]], 2.0 * float(s[1]), up)
			way.append(["go", at])
			if not n in [23, 24]: up = false
	_walk_these(way)
	last_walk = n
	opening = false
	print("led: walk %d in %d from (%.0f, %.0f) %s" % [n, here, pos.x, pos.y, way.map(func(q): return q[1] if q.size() > 1 else q[0])])

func _as_far(at: Vector2, way: Vector2, far: float, up := true) -> Vector2:      # there he often walks on against a wall until the time is over
	var g = _box_top(at)
	var z: float = g if g != null else pos.z
	for i in int(far):
		var t = _box_top(at + way)
		if t == null or t > z + (HOP_UP if up else 1.0): break
		z = t
		at += way
	return at

func _walk_these(way: Array) -> void:
	points = way + [["hold"]]
	play = points

func _start_of(n: int) -> Vector2:
	var s: Dictionary = START.get(_here(), {})
	return s[n] if s.has(n) else FROM[_here()] if opening else Vector2.INF

func _join(n: int) -> Vector2:            # nearest place of the first piece of the walk
	var s := _start_of(n)
	if s == Vector2.INF or not PLAY.has(n): return s
	for w in PLAY[n]:
		if not w[0] is String: return Geometry2D.get_closest_point_to_segment(Vector2(pos.x, pos.y), s, s + DIRS[w[0]] * 2.0 * float(w[1]))
	return s

func _faced_by(a: float) -> void: turn_to = a
var to_start := -1                        # the walk whose beginning he goes to
var last_walk := -1
var turn_to := INF                        # RotatePlayer while he still walks: how he stands in the end
func _at_start(n: int) -> bool:
	if to_start != n:
		var on := _join(n)
		if on == Vector2.INF or on.distance_to(Vector2(pos.x, pos.y)) < 2.0: return true
		to_start = n
		_walk_these([["go", on]])
	return points.size() == 1

func _stand_ready() -> void:              # the scene has him: he goes at once to where its walk will begin
	points = []
	play = []
	turn_to = INF
	last_walk = -1
	for d in people:
		if not d.has("prog"): continue
		for k in range(int(d.pc), d.prog.size()):
			if d.prog[k][0] == "PlaybackInput" and START.get(_here(), {}).has(int(d.prog[k][1])):
				_walk_these([["go", _start_of(int(d.prog[k][1]))]])
				return

func _opening_walk() -> void:             # first pass in the room
	if not FROM.has(_here()) or journey.has("again_at") or lying != "" or not journey.has("from") and OS.get_environment("LANDSTALKER_GODOT_START") != "": return
	if not people.any(func(d): return d.has("prog") and d.prog.any(func(c): return c[0] == "PlaybackInput" and PLAY.has(int(c[1])) or c[0] == "TriggerCutscene" and int(c[1]) == 157)): return
	var f: Vector2 = FROM[_here()]
	var g = _cell_top(f.x, f.y)
	pos = Vector3(f.x, f.y, g if g != null else pos.z)
	prev_pos = pos
	cam_z = pos.z
	walk_left = 0
	var d: Vector2 = {55: Vector2(0, -1), 57: Vector2(0, -1)}.get(_here(), walk_dir)
	facing = atan2(d.x, d.y)
	target = _hero_point()
	_place_hero()
	opening = true

var opening := false                      # the room begins with a walk that has not begun yet
func _tempo() -> float: return WALK if held and version != 53 and number not in [98, 100] and not play.is_empty() and show_t < 0 else super()
func _led_pace() -> float: return 2.0 * _tempo() / SPEED if to_start < 0 and not points.is_empty() else super()

func _led_to() -> Vector2:
	if points.is_empty(): return super()
	return points[0][1] if points[0][0] == "go" else Vector2.INF

func _led_there() -> void:
	if points.is_empty():
		super()
		return
	points.pop_front()
	if points.size() == 1:
		vel = Vector2.ZERO
		if turn_to != INF: facing = turn_to
		if last_walk in ENDS and to_start < 0 and not people.any(func(d): return d.has("prog") and d.prog.slice(int(d.pc)).any(func(c): return c[0] == "ResetPlayback")): _free()

func _scene_clock() -> Array: return super() + (games.clock() if games != null else [])
func _ground_at(x: float, y: float, z: float, airborne: bool):
	var f = super(x, y, z, airborne)
	if games == null or f == null: return f
	var b = games.stands_on(Vector2(x, y), z, Vector2(pos.x, pos.y))
	return f if b == null else null if b < 0.0 else maxf(f, b)

func _end_scene() -> void:
	super()
	points = []
	song_label.visible = false
	_piece("")

func _no_door(c: Vector2i) -> bool:
	for w in ([spec.out] if spec.has("out") else []) + spec.get("ways", []):
		if Rect2(w.rect[0], w.rect[1], w.rect[2], w.rect[3]).has_point(Vector2(c) * 16.0 + Vector2(8, 8)): return false
	return true

func _walk_on() -> void:                  # one pass: what he does between the ways
	if points.is_empty() or walk_left > 0 or talk_mode != "" or leaving != "": return
	if points[0][0] == "rest":
		points[0][1] -= _tempo()
		if points[0][1] > 0.0: return
	elif points[0][0] == "jump": play_jump = true
	elif points[0][0] == "sword":
		if sham == null: _start_cut("Slash", 0.0, 4)
	else: return
	points.pop_front()

# ---- what starts a scene --------------------------------------------------------------------------------------------------
var people_time := 0
func _condition(n: int, d: Dictionary) -> bool:
	var c := Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))
	var in_: bool = walk_left == 0 and leaving == "" and talk_mode == ""
	match n:
		72: return points.size() == 1 and points[0][0] == "hold" and talk_mode == ""      # 53: he stands before the duke
		35: return in_ and c.y <= 11                                              # 707: up the hall instead of into Linda's room
		36: return in_ and c.y in [14, 15, 16]                                    # 707: out of her room again
		37: return in_ and c.y <= 12                                              # 55: just inside the castle
		38: return in_ and c.x <= 10                                              # 101
		39: return in_ and c.x in [12, 13] and c.y <= 2                           # 98: at the door of the bath
		40: return in_ and c.y <= 15                                              # 85
		41: return in_ and c.x <= 12                                              # 97, after the banquet
		42: return in_ and c.x <= 10 and c.y in [5, 6]
	return super(n, d)

const Games := preload("res://games.gd")
var games = null                          # what is played in this house (664 .. 666 672 694 709)
const Klein := preload("res://klein_house.gd")      # the closed shop and the wholesaler of Mercator, the casino
func _person_ahead() -> bool: return Klein.sign_ahead(self) != "" or super()
func _try_talk() -> void:
	last_npc = {}
	if Klein.read_sign(self): return
	super()
	if talk_npc.is_empty() and (last_npc.is_empty() or not talk_entry.get("lines", []).is_empty()): return      # who has no line of his own, only a scene (Arthur in 83), was forgotten here: his scene never came
	var who: Dictionary = last_npc if talk_npc.is_empty() else talk_npc
	if Klein.talk(self, who): return
	if number == 477:
		_kado(who)
		return
	var acts: Array = talk_entry.get("act", []).map(func(v): return int(v))
	if number == 680 and who.talk == 0 and sham != null: acts = [62]
	if number == 685 and who.talk == 0 and _flag("5.6") and not _flag("3.4") and not _flag("3.5"):
		if ILL.any(func(k): return journey.has(k)):      # the fortune teller: first to the church
			_say_lines(["05EE"], who)
			return
		acts = [61]
	if version == 52 and who.get("type", 0) == 79 and not temp.has("1.0"): acts = [80]      # the maid at the door
	for a in acts:
		if LINES.has(a):
			var d := who
			talk_queue = []
			talk_mode = ""
			talk_box.visible = false
			for f in talk_entry.get("once", []): _set_flag(f)
			_scene(a, d)
			return

# ---- Kado (477, CS_0039): he gives Nigel the Magic Sword, flag 27.7; later he tells of the other ones, 28.3.  Nigel wears it when the player puts it on (menu, Equip), as in the original ----
var gift: Node3D
var gift_f := 0
func _kado(who: Dictionary) -> void:
	if _flag("27.7"):
		var two := str(texts.get("073E", {}).get("t", "")).split("{Item}")
		if two.size() == 3: texts["073E"] = {"t": two[0] + "Thunder Sword" + two[1] + "Sword of Ice" + two[2]}
		if _flag("28.3"): _say_lines(["073B"], who)
		else:
			_set_flag("28.3")
			_say_lines(["073C", "073D", "073E", "073F"], who)
		return
	_say_lines(["0736", "0737", "0738"], who, func():
		_set_flag("27.7")
		var bag: Dictionary = journey.get_or_add("bag", {})
		bag["magic_sword"] = 1
		texts["found_magic_sword"] = {"t": "Received the Magic Sword!"}
		var n := _model(preload("res://where.gd").assets(), {"file": "kado/Magic_Sword.glb"})
		gift = Node3D.new()
		world.add_child(gift)
		if n: gift.add_child(n)
		gift_f = 0
		hush = 130
		_play("found")
		_say_lines(["found_magic_sword"], {"ghost": true}, func():
			if gift: gift.queue_free()
			gift = null
			_say_lines(["0739", "073A", "073B"], who)))

func _show_gift() -> void:                # over his head, turning slowly
	if gift == null: return
	gift_f += 1
	var up := smoothstep(0.0, 26.0, float(gift_f))
	gift.position = _at(pos.x, pos.y, pos.z + lerpf(26.0, 36.0, up) + 0.8 * sin(gift_f * 0.06))
	gift.rotation.y = gift_f * 0.035
	gift.scale = Vector3.ONE * maxf(0.02, up)

# ---- the scenes ------------------------------------------------------------------------------------------------------------
func _say_lines(lines: Array, d: Dictionary, then := Callable(), more := {}) -> void:
	talk_npc = d if not d.get("ghost", false) else {}
	if not talk_npc.is_empty(): talk_npc.talking = true
	talk_entry = {"lines": lines}
	talk_entry.merge(more)
	talk_queue = lines.duplicate()
	talk_asked = false
	then_do = then
	_next_message()

var last_npc := {}
func _next_message() -> void:
	if not talk_npc.is_empty(): last_npc = talk_npc
	super()
	if talk_mode == "" and then_do.is_valid():
		var f := then_do
		then_do = Callable()
		f.call()

func _her() -> void:                      # she comes out of the pack for a scene
	if fly_mode in ["", "back"] and flyer != null:
		_friday_is_out()
		friday_out = false

# ---- 480: Helga (CSA_0124: the dog warns him, she laughs; CSA_0125: he is a dog; TileSwap 1: the hatch opens and she goes down; 39.6).  The door behind him is shut from 39.4 until she is beaten (39.7); area tibor ----
var shut_door: Node3D
func _command(c: Array, d: Dictionary) -> bool:
	if number == 480 and c[0] == "HiCutscene":
		print("dog: scene %d" % (256 + int(c[1])))
		if int(c[1]) == 36: _says(["07CB", "07CC"], "")
		elif int(c[1]) == 37: _into_dog()
		return false
	return super(c, d)
func _run(d: Dictionary) -> void:
	if number == 480 and int(d.get("pc", 0)) == 0 and (walk_left > 0 or pos.x > 204.0): return      # first he is inside, then the door falls shut behind him
	super(d)
func _helga_door() -> void:
	if number != 480 or not _flag("39.4") or _flag("39.7"): return
	spec.out.flag = "39.7"
	shut_door = _model(_assets(), {"file": "wall_openings/Door_Castle.glb"})
	if shut_door:
		world.add_child(shut_door)
		shut_door.position = _at(spec.inner[2] - 2.0, 120.0, 0.0)
		shut_door.rotation.y = -PI / 2

func _tile_swap(n: int, d: Dictionary) -> void:
	if number == 480 and n == 1:
		var h := _model(_assets(), {"file": "kerker_things/Hatch_Open.glb"})
		if h:
			world.add_child(h)
			h.position = _at(96.0, 168.0, 0.0)
		_play("gate")
		return
	if version != 53 or n != 1:
		super(n, d)
		return
	for x in range(16, 20): for y in range(14, 18): cells[Vector2i(x, y)] = [-90.0, false]
	trap = preload("res://trapdoor.gd").open(world, PIT, 16.0, ORIGIN, FLOOR)      # the carpet itself splits and hangs down into a real shaft (before: a plate with a frame of stone, wider than the carpet, user 2026-12-30)
	_play("gate")
	for i in [8, 9, 10]:                  # Kayla, Wally and Ink hang in the air for a moment, then they are gone
		if slot.has(i): for c in slot[i].prog: if c[0] == "MoveNoClip" and int(c[1]) == 30: c[0] = "Pause"

var trap = null
func _bottomless(d: Dictionary) -> bool: return trap != null and PIT.grow(-2.0).has_point(Vector2(d.pos.x, d.pos.y))
func _floor_of_old() -> float: return 96.0 if version == 53 else 0.0
var dropped := -1
func _drop() -> void:                     # over the edge and down
	if dropped < 0 or leaving != "": return
	dropped += 1
	if pos.x < PIT.position.x + 26.0: pos.x += 1.5
	else: pos.z -= minf(1.0 + 0.35 * dropped, 9.0)
	if pos.x > PIT.position.x + 24.0 and grounded:
		grounded = false
		dropped = 1

func _fall_through() -> void:
	_drop()
	super()
	if version == 53 and pos.z < -40.0 and leaving == "":      # through three floors down to the two knights of the dungeon (40, 80, 91)
		falling = true
		to_room = 0
		to_dun = 40
		_leave(Areas.scene(40), Vector2.ZERO)

func _scene(n: int, d: Dictionary) -> void:
	if n in [206, 207, 208]:
		_light_scene(n, d)
		return
	if n == 157 and version == 53 or DUKE.has(n):
		print("story: scene %d in room %d" % [n, version])
		if n == 157:
			held = true
			_playback(35 if pos.x < 288.0 else 36)
		else:
			if n == 163:                  # CSA_00A3: both jewels are taken from him
				_play("die")              # his cry, $65 as in the running original (user 2026-12-30: it was missing)
				var bag: Dictionary = journey.get("bag", {})
				for j in ["red_jewel", "purple_jewel"]: bag.erase(j)
				journey.bag = bag
			_say_lines(DUKE[n], d)
		return
	if not (LINES.has(n) or n in [66, 72, 73, 79, 83, 85, 86, 87, 88, 89, 91, 94, 95, 98, 99]):
		super(n, d)
		return
	print("story: scene %d in room %d" % [n, number])
	match n:
		61: _say_lines(LINES[n], d, func(): _begin("spell"))
		62: _say_lines(LINES[n], d, func(): _put_flag(1, 0, true))
		67: _say_lines(LINES[n], d, func(): _begin("friday"))
		72, 73:
			_play("sword")
			if d.has("node"): d.lunge = 14
		71:                                   # he had looked back to the door; the stroke is meant for Arthur
			turn_to = atan2(d.pos.x - pos.x, d.pos.y - pos.y)
			facing = turn_to
			_say_lines(LINES[n], d)
		74:
			_say_lines(LINES[n], d)
		75: _say_lines(LINES[n], d, func():   # he makes room, Arthur goes out by the door (there he vanishes in the middle of the room)
			if pos.x < d.pos.x:
				_walk_these([["go", Vector2(88, 86)]])
				turn_to = 0.0
			for k in range(int(d.pc), d.prog.size()):
				if d.prog[k][0] == "MoveNoClip": d.prog[k] = ["MoveNoClip", d.pos.x - 42.0])
		79:                                   # the duke has gone: the same room a little later
			_set_flag("18.1")
			var stay: Array = spec.get("later", []).filter(func(l): return l.flag == "18.1").map(func(l): return l.people)
			var late := 0
			for o in npcs.duplicate():        # and his guard behind him: who is not there any more in the room of afterwards
				if stay.is_empty() or is_same(o, d) or o.has("prog") or stay[0].any(func(q): return absf(q.x - o.home.x) < 20.0 and absf(q.y - o.home.y) < 20.0): continue
				o.half = 8.0
				if _fades(o, Callable(), late):
					npcs.erase(o)
					late += 6
			if not _fades(d, func():
					held = false
					_stay_here()):
				held = false
				_stay_here()
		80, 81: _say_lines(LINES[n], d, func(): _put_flag(1, 0, true))
		82: _say_lines(LINES[n], d, func():
			_set_flag("18.3")
			held = false
			points = []
			play = [])
		83: _say_lines(["0627", "0628"], d, func():
			if talk_yes:
				_her()
				_say_lines(["0629", "062A"], {}, func(): _begin("angry"))
			else: _say_lines(["062D", "062E"], d, func(): _playback(27)), {"yes": [], "no": []})
		85:
			_her()
			_say_lines(["062F"] if _flag("18.7") else ["062C"], {}, func(): friday_out = true)
		86: _warp(97, "faint")
		87: _begin("bumped")
		88:
			song_label.visible = true
			_piece("kayla")
		89:
			song_label.visible = false
			_piece("")
		91: _duke_asks(d)
		94:
			show_what = "piano"
			_piece("piano")
		95: _piece("")
		98:
			_her()
			_say_lines(["064F"], {}, func():
				if talk_yes:
					_playback(31)
					_put_flag(1, 0, true)
				else: _say_lines(["0650"], {}, func():
					friday_out = true
					held = false), {"yes": [], "no": []})
		99: _begin("night")
		66: pass
		_: _say_lines(LINES[n], d)

func _duke_asks(d: Dictionary) -> void:
	_say_lines(["0632", "0633", "0634", "0635", "0636", "0637", "0638", "0639", "063A", "063B"], d, func():
		if talk_yes: _duke_asks(d)
		else: _say_lines(["063C", "063D", "063E", "063F", "0640", "0641", "0642"], d), {"yes": [], "no": []})

var warp: Array = []
var stay_at: Array = []
func _warp(room: int, how: String) -> void:
	warp = [room, how]
	to_room = room
	twin = ""
	_leave("res://room.tscn", Vector2.ZERO)
	walk_left = 0

func _stay_here() -> void:                # the room again as the story has it now, he where he stands
	warp = [number, "again"]
	to_room = number
	stay_at = [pos.x, pos.y, facing]
	_leave("res://room.tscn", Vector2.ZERO)
	walk_left = 0

var own_piece := AudioStreamPlayer.new()
func _piece(what: String) -> void:       # the music of a scene (assets/music, tools/game_music.py), "" = the room's own again
	own_piece.stop()
	hush = 0
	if what == "": return
	var id: String = {"piano": "44", "kayla": "22", "night": "40"}[what]
	var song := _song(_assets(), id)      # an own song of Mods/music, else the original
	if song.is_empty(): return
	if id == "44": song[0].set("loop", false)      # the piano has an end, with an own song too (as the classic game does it)
	own_piece.stream = song[0]
	own_piece.volume_db = song[1] + 1.0
	own_piece.bus = "Music"
	if own_piece.get_parent() == null: add_child(own_piece)
	own_piece.play()
	hush = 1 << 30                            # room.gd: the room's piece is quiet meanwhile

func _piece_over() -> bool: return own_piece.stream != null and not own_piece.playing

func _caption(n: int) -> void:
	song_label.text = SONG.get(n, "")

# ---- moments of our own ----------------------------------------------------------------------------------------------------
var flash: OmniLight3D
var sparks: Node3D
func _begin(what: String) -> void:
	show_what = what
	show_t = 0
	held = true
	points = []
	play = [["hold"]]
	points = play
	if what in ["spell", "friday"]:
		magic = load("res://impact.gd").Magic.new()
		world.add_child(magic)
		magic.position = Vector3(pos.x - ORIGIN.x, pos.z + FLOOR + 16.0, pos.y - ORIGIN.y)
	if what in ["friday", "angry"]: _her()

func _show() -> void:
	if show_t < 0 or talk_mode != "" or leaving != "": return
	show_t += 1
	match show_what:
		"spell":                              # the old woman's spell: light turns round him, then he is somebody else
			facing += 0.16 * smoothstep(0.0, 50.0, show_t) * (1.0 - smoothstep(80.0, 110.0, show_t))
			magic.tick(show_t * 0.8)
			if show_t == 6: _play("magic")
			if show_t == 62:
				_set_flag("3.4")
				_look_like_pockets()
			if show_t >= 120:
				_end_magic()
				_say_lines(["05EC", "05ED"], slot_teller(), func(): _free())
		"friday":                             # she shoots out of the pack, turns him round and round, and the spell is gone
			if show_t == 30: _say_lines(["05F7", "05F8"], {})
			elif show_t > 30 and show_t < 150:
				facing += 0.42
				magic.tick((show_t - 30) * 0.8)
				if show_t % 30 == 2:
					_play("hit")
					hover_at = pos + Vector3(16.0 * sin(show_t * 0.7), 16.0 * cos(show_t * 0.7), 22.0)
				if show_t == 96: _real_again()
			elif show_t == 150:
				_end_magic()
				hover_at = Vector3.INF
				_say_lines(["05F9", "05FA", "05FB", "05FC", "05FD", "05FE", "05FF", "0600", "0601", "0602"], _of_type(107), func():
					friday_out = true
					_set_flag("3.6")
					_free())
		"angry":                              # Kayla's bath: Friday loses her temper, everything goes round
			facing += 0.5
			if show_t % 24 == 4: _play("hit")
			night.color.a = smoothstep(50.0, 90.0, show_t)
			if show_t >= 96: _warp(97, "faint")
		"bumped":                             # Ink and Wally hop through the little room and knock him about
			pos.x = clampf(pos.x + 0.8 * sin(show_t * 0.35), 40.0, 88.0)
			facing += 0.12
			if show_t % 40 == 5: _play("hit")
		"called", "morning":
			pos = bed
			prev_pos = pos
			facing = 0.0
			if show_t == 50 and show_what == "morning":
				lying = ""
				_up_again()
			if show_t == 40 and show_what == "called":
				lying = ""
				_up_again()
		"night":
			night.color.a = smoothstep(20.0, 110.0, show_t) * 0.86
			if show_t == 1:
				lying = "Sleep"
			pos = bed
			prev_pos = pos
			facing = 0.0
			grounded = true
			if show_t == 40: _piece("night")
			if show_t == 60: hover_at = bed + Vector3(4, 24, 13)
			if show_t == 150: _say_lines(["0651", "0652", "0653", "0654", "0655", "0656", "0657"], {})
			elif show_t == 200: _say_lines(["0658", "0659"], {})
			elif show_t == 260: _say_lines(["065A"], {})
			elif show_t > 290:
				night.color.a = lerpf(0.86, 1.0, smoothstep(290.0, 330.0, show_t))
				if show_t == 350:
					journey.hearts = float(_max_hearts())
					_set_flag("20.0")
					_warp(97, "morning")
	if show_what in ["called", "morning"] and show_t > 52: show_t = -1

func _end_magic() -> void:
	if magic: magic.queue_free()
	magic = null
	magic_t = -1.0

func _free() -> void:
	show_t = -1
	show_what = ""
	held = false
	points = []
	play = []

func slot_teller() -> Dictionary: return _of_type(-1)
func _of_type(t: int) -> Dictionary:
	for d in npcs:
		if d.get("type", -2) == t or t == -1 and d.get("talk", -1) == 0: return d
	for d in npcs:
		if t == 107: return d
	return {}

var bed := Vector3(112, 44, 14.5)         # the first bed of his room (97)
func _in_bed(how: String) -> void:
	lying = "Sleep"
	pos = bed
	prev_pos = pos
	walk_left = 0
	show_what = how
	show_t = 0
	grounded = true
	facing = 0.0
	cam_z = 0.0
	target = _hero_point()
	if how == "called": held = true

func _up_again() -> void:
	pos = Vector3(112, 76, 0)
	prev_pos = pos
	facing = 0.0
	if show_what == "morning": _free()
	else: show_t = -1

# ---- every pass -------------------------------------------------------------------------------------------------------------
var again_done := false
func _physics_process(dt: float) -> void:
	_show_gift()
	_show_stone()
	if not again_done:
		again_done = true
		if journey.has("again_at"):
			pos = Vector3(journey.again_at[0], journey.again_at[1], 0)
			var g = _cell_top(pos.x, pos.y)
			if g != null: pos.z = g
			facing = journey.again_at[2]
			prev_pos = pos
			walk_left = 0
			cam_z = pos.z
			journey.erase("again_at")
	if people_time == 0: _opening_walk()
	people_time += 1
	_walk_on()
	super(dt)
	if games != null and leaving == "": games.step()
	_show()
	for d in people:
		if d.get("lunge", 0) > 0:
			d.lunge -= 1
			d.node.position += Vector3(sin(d.face), 0, cos(d.face)) * 6.0 * sin(PI * d.lunge / 14.0)

func _process(dt: float) -> void:
	super(dt)
	_wear_shape()

# ---- the lantern of the lighthouse of Ryuma (627; without the Sun Stone 628, from 32.5; with it again 629, from 38.1): CSA_00CE, 00CF, 00D0 ------------------------------
# He comes up with the stone out of the Greenmaze (38.2): the keeper walks to him, takes it, sets it into the lantern; white light, it burns again (38.1).  Now the sailor of Mercator sails to Verla (areas/out_verla.gd).
func _lantern() -> void:
	if _flag("38.1"):
		version = 629
		spec.people = []
		spec.chests = [{"x": 280, "y": 152, "z": 0, "yaw": 0, "item": "life_stock"}]      # chest 184
		spec.solid = [[17, 9, 16]]
	elif _flag("32.5"):
		version = 628
		spec.people = []
		for p in spec.pieces: if str(p.file).ends_with("Lantern_Room.glb"): p.file = "sun_lantern/Lantern_Room_Broken.glb"

var stone: Node3D
var stone_f := -1
func _light_scene(n: int, d: Dictionary) -> void:
	print("story: scene %d in room %d" % [n, version])
	match n:
		206:                                  # he holds it up; then the keeper has it
			texts["0740"] = {"t": str(texts.get("0740", {}).get("t", "")).replace("{Item}", "Sun Stone")}
			stone = _model(_assets(), {"file": "sun_lantern/Sun_Stone.glb"})
			if stone:
				world.add_child(stone)
				stone_f = 0
				_play("found")
			_say_lines(["0740"], d, func(): stone_f = 1000)
		207: _say_lines(["0741"], d, func():
				var bag: Dictionary = journey.get("bag", {})
				bag.erase("sun_stone")
				journey.bag = bag
				_set_flag("38.1")
				_play("secret")
				veil.color = Color(1, 1, 1, 0)
				if stone: stone.visible = false
				_stay_here())
		208: _say_lines(["0742", "0743"], d, func(): held = false)

func _show_stone() -> void:
	if stone == null or stone_f < 0: return
	stone_f += 1
	var keeper: Dictionary = slot.get(0, {})
	if stone_f < 1000 or keeper.is_empty():      # over Nigel's head
		stone.position = _at(pos.x, pos.y, pos.z + lerpf(26.0, 38.0, smoothstep(0.0, 24.0, float(stone_f))))
		stone.scale = Vector3.ONE * 0.62 * maxf(0.02, smoothstep(0.0, 18.0, float(stone_f)))
	else:                                     # before the keeper's chest, he carries it to the lantern
		var to := _at(keeper.pos.x + sin(keeper.face) * 9.0, keeper.pos.y + cos(keeper.face) * 9.0, keeper.pos.z + 12.0)
		stone.position = stone.position.lerp(to, clampf(float(stone_f - 1000) / 20.0, 0.15, 1.0))
	stone.rotation.y += 0.03
