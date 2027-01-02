extends "res://dungeon.gd"
# AN OWN ROOM OF A DUNGEON (2027-01-02, user: 'die naechsten Schritte dort direkt machen'): as own_room.gd, but floor, walls, light and doors are those of a room of a shrine (dungeon.gd), and Nigel fights here: enemies, chests, floor
# switches, figures and furniture are our own (crowd.gd, pieces.gd), every door leads where the editor says: another own room, out into the world, or it is shut; it may wait for a switch or until all enemies are beaten (a grate).
# Nothing of the story of that room comes along (things, programs, flags, tablets).
# journey: "own_room" as in own_room.gd, "from_own" = the own room he comes from (-1 = from outside), "world_door" = where the world goes on.
const Crowd := preload("res://worlds/crowd.gd")
const Pieces := preload("res://worlds/pieces.gd")
const WorldPlay := preload("res://worlds/world_play.gd")
const World := WorldPlay.World
const LEADS := 7000                    # the doors lead to the made-up room LEADS + k: route.gd finds the door, _leave here knows where it goes
const SORTS := [
	["Swamp shrine", [0, 2, 4, 5, 6, 7, 8, 10, 12, 17, 19, 22, 24, 25]],
	["Caves: the thieves' hideout", [186, 189, 190, 191, 192, 193, 194, 195, 198, 203, 205, 206, 210, 212, 213, 214, 217, 219, 220, 221, 224]],
	["Caves: under the well", [270, 273, 274, 278, 283, 284, 285, 286, 287, 288]],
	["Caves: the mines", [228, 229, 234, 236, 238, 240, 241, 242, 245, 246, 247, 250, 252, 254, 255, 256, 258, 266, 267]],
	["Caves: tunnels and others", [576, 155, 156, 161, 162, 171, 172, 737, 739]],
	["Castle dungeon and crypt", [37, 45, 48, 72, 79, 82, 64, 84, 90, 91, 92, 108, 646, 648, 650, 651, 653]],
	["The tower", [756, 758, 760, 761, 762, 765, 766, 771, 774, 778, 780, 784]],
	["Lake shrine", [294, 298, 300, 301, 302, 303, 304, 306, 307, 308, 311, 314, 317, 318, 319, 323, 326, 328, 331, 334, 335, 336, 339, 341, 342, 344, 345, 347, 348, 352, 354]],
	["Labyrinth and palace", [355, 364, 368, 372, 377, 378, 381, 386, 394, 395, 396, 397, 410, 411, 415, 416, 422, 119, 127, 129, 135, 170]]]      # what "New room" offers, by area: every door can be reached from every other, no pits, no lava, nothing that only lives from its puzzle; the same floor only once (chosen by script 2027-01-02, seen in pictures)
var own := {}
var room := {}
var spec := {}                         # what the room editor asks: inner
var base_cells := {}                   # the walk map without our furniture
var piece_nodes: Array = []
var hidden_piece = null                # the piece the editor has in hand
var kept_data = null                   # the editor's steps back (room_data.gd), kept over a test
var editor = null
var game_title := ""
var cast_ = Crowd.new(self)
var all_doors: Array = []                   # every door of the room of the game, data.exits only those that are in use
var grates := {}                       # door -> its grate
var goes_to := -3                      # the own room he goes into, -1 = out

static func title_of(d: Dictionary) -> String:      # size and on which sides its doors are, as the facings of the editor call them
	var at := []
	for e in d.exits: if not {"N": "NE", "E": "SE", "S": "SW", "W": "NW"}[e.side] in at: at.append({"N": "NE", "E": "SE", "S": "SW", "W": "NW"}[e.side])
	return "%d x %d, %s %s" % [int(d.box[2]), int(d.box[3]), "door" if d.exits.size() == 1 else "%d doors" % d.exits.size(), " ".join(at)]
func _start_room() -> int:
	name = "Dungeon"
	var j: Dictionary = get_tree().root.get_meta("journey") if get_tree().root.has_meta("journey") else {}
	own = j.get("own_room", {})
	room = own.get("data", {})
	World.fix_room(room)
	for k in j.get("world_door", {}).get("lit", {}): cast_.sw_lit[int(k)] = true
	return int(room.get("from", 0))
func _read_room() -> void:
	super()
	for k in ["things", "hide", "held", "unlock", "as_made"]: data[k] = []
	data.talk = {}
	data.fall = -1
	ladders = []                           # those that are drawn in the room itself
	for l in data.get("ladders", []):
		if str(l.get("flag", "")) != "" or int(l.get("up", -1)) >= 0 or int(l.get("down", -1)) >= 0: continue      # into another room of the game
		ladders.append({"x": float(l.x), "y": float(l.y), "dir": [int(l.dir[0]), int(l.dir[1])] if l.has("dir") else [int(l.get("dx", 0)), int(l.get("dy", 0))], "low": float(l.low), "top": float(l.top), "vine": bool(l.get("vine", false)), "edge": float(l.get("edge", 10.0))})
	for q in SORTS: if number in q[1]: game_title = q[0]
	spec = {"inner": box.duplicate()}
	all_doors = data.exits.duplicate()
	var plates_: Array = JSON.parse_string(FileAccess.get_file_as_string(_path(number))).exits
	for k in all_doors.size():
		all_doors[k].k = k
		all_doors[k].to = LEADS + k
		all_doors[k].key = false
		var raw: Dictionary = plates_[k] if k < plates_.size() else {}
		if raw.get("pad", false):              # a warp plate works on its own cell and he stands on it when he comes (the areas have a script for it)
			var c: Array = raw.cells[0]
			all_doors[k].merge({"pad": true, "at": [c[0] * 16.0 + 8.0, c[1] * 16.0 + 8.0], "zone": [c[0] * 16.0 + 3.0, c[1] * 16.0 + 3.0, 10.0, 10.0], "passes": 0}, true)
func _spawn_foes(base: String) -> void:
	super(base)
	base_cells = cells.duplicate(true)
	rebuild()
func _ready() -> void:
	super()
	if own.get("edit", false): open_editor.call_deferred()
# The light of its area, and what hangs on its walls there (the scripts in areas/ do it for the game; their puzzles, lifts and bosses stay out)
const LIGHT := {"brunnen": [Color(0.66, 0.80, 0.98), 0.50, Color(0.86, 0.94, 1.0), 0.95, Color(0.004, 0.008, 0.014)], "see": [Color(0.60, 0.70, 0.82), 0.46, Color(0.90, 0.95, 1.0), 0.95, null], "ost": [Color(0.86, 0.92, 0.70), 0.50, Color(1.0, 0.95, 0.80), 0.95, Color(0.010, 0.014, 0.006)],
	"palace": [Color(0.92, 0.80, 0.62), 0.62, Color(1.0, 0.90, 0.70), 1.0, Color(0.006, 0.005, 0.004)], "kazalt": [Color(0.88, 0.86, 0.70), 0.75, null, 0.0, null], "kerker": [Color(0.78, 0.76, 0.72), 0.36, Color(1.0, 0.95, 0.86), 0.80, null], "mir": [Color(0.66, 0.76, 0.96), 0.44, Color(0.82, 0.90, 1.0), 0.75, Color(0.004, 0.006, 0.014)],
	"green": [Color(0.60, 0.70, 0.82), 0.46, Color(0.90, 0.95, 1.0), 0.95, null]}      # as _build_environment there: light from all sides, how strong, the sun, how strong, the dark round the room
func _build_environment() -> void:
	super()
	var area := str(data.get("area", ""))
	if data.get("green", false): area = "green"
	if not LIGHT.has(area) or area in ["brunnen", "see"] and cave != null: return
	var l: Array = LIGHT[area]
	for n in get_children():
		if n is WorldEnvironment:
			n.environment.ambient_light_color = l[0]
			n.environment.ambient_light_energy = l[1]
			if l[4] != null:
				n.environment.background_color = l[4]
				n.environment.fog_light_color = l[4]
		elif n is DirectionalLight3D and l[2] != null:
			n.light_color = l[2]
			n.light_energy = l[3]
func _build_training() -> Array:
	for b in data.get("bowls", []): _hang("kerker_things/Bowl_Fire.glb", _at(b[0], b[1], b[2]), 0.0, "")
	var items := super()
	for h in data.get("hung", []):         # the castle: [file, wall, x, y, z, turn, size]
		var n := _hang(h[0], _at(h[2], h[3], h[4]), float(h[5]), str(h[1]))
		if n != null: n.scale = Vector3(h[6][0], h[6][1], h[6][2]) if h[6] is Array else Vector3.ONE * h[6]
	for c in data.get("candles", []): _hang("thieves_things/Wall_Candle.glb", _at(c[2] * 16.0, c[1] * 16.0, c[3]) if c[0] == "N" else _at(c[1] * 16.0, c[2] * 16.0, c[3]), 0.0 if c[0] == "N" else 90.0, str(c[4]))
	for d in data.get("decor", []):        # the tower: [what, side, line, along, z]
		if d[0] == "torch": _hang("mir_things/Torch.glb", _at(d[3], d[2] * 16.0, d[4]) if d[1] == "N" else _at(d[2] * 16.0, d[3], d[4]), 0.0 if d[1] == "N" else 90.0, str(d[1]))
	return items
func _hang(f: String, at: Vector3, turn_: float, wall: String) -> Node3D:
	var n := _model(assets_base, {"file": f})
	if n == null: return null
	world.add_child(n)
	n.position = at
	n.rotation_degrees.y = turn_
	if walls.has(wall): walls[wall].parts.append_array(_meshes(n))      # goes with its wall
	return n
func _story_talk(_room: int) -> bool: return false
func _setup_story(_base: String, _room: int) -> void: pass
func _marks_the_way() -> bool: return false      # Friday gives no hints of the game here
func _rooms_beside() -> Array: return []
func _push_doors() -> void: pass       # no keys: a grate opens by itself
func _foe_more() -> Dictionary: return {"drop": 0.0, "fall_n": 0, "half": 8.0, "calm": false, "rooted": false, "i": 900, "dir_nr": 0, "pc": 1, "left": -1.0, "speed": 1.0}      # what _add_fighter gives those of the ROM

# ---- building what is ours ------------------------------------------------------------------------------------------------------------------------------------------------
var live: Dictionary:
	get: return cast_.live
static func kind_of(q: Dictionary) -> Array: return Crowd.kind_of(q)
func crowd(_at: Vector2, anew := false) -> void: if anew: rebuild()
func _floor(x: float, y: float) -> float:
	var c := Vector2i(floori(x / 16.0), floori(y / 16.0))
	return float(base_cells[c][0]) if base_cells.has(c) else 0.0
func _stand_at(x: float, y: float) -> float: return _floor(x, y)
func _walk(c: Vector2i) -> Array: return cells.get(c, [1000.0, true])
const MADE_IN := {"mine": [18.0, 2.2, 6.8, -1.0], "labyrinth": [18.0, 2.2, 6.8, -1.0], "palace": [18.0, 2.2, 6.8, -1.0], "mir": [5.0, 2.0, 7.2, -1.0]}      # how the ladders of an area are drawn (its script, _made)
func _made(l: Dictionary) -> Array: return Crowd.Ladders.MADE if l.get("own", false) else MADE_IN.get(str(data.get("area", "")), IRON)
func _model(base: String, entry: Dictionary) -> Node3D: return Crowd.Ladders.picture(entry.file) if Crowd.Ladders.KINDS.has(str(entry.file)) else super(base, entry)
func _chest_mark(id: int) -> String: return "world/%s/r%d/%d" % [str(own.get("file", "")).get_file().get_basename(), int(room.get("id", 0)), id]
func _box(f: String) -> AABB: return Pieces.box(self, f)
func _foot_cells(e: Dictionary) -> Array: return Pieces.foot_cells(self, e)
func rebuild() -> void:
	for n in piece_nodes: if is_instance_valid(n): n.free()
	piece_nodes.clear()
	for w in walls.values(): w.parts = w.parts.filter(func(m): return is_instance_valid(m))
	for e in room.pieces: piece_nodes.append(Pieces.set_up(self, e) if not is_same(e, hidden_piece) else null)
	for c in base_cells: cells[c] = base_cells[c].duplicate()
	for e in room.pieces:
		if e.has("wall"): continue
		var s: Array = Pieces.stands(self, e)
		for c in s[0]: if base_cells.has(c): cells[c] = [maxf(s[1], cells[c][0]), true]
	cast_.clear()
	cast_.set_up(room.beings, [])
	_fit_doors(true)
	if editor != null:
		cast_.all_seen()
		_draw_things()

# ---- doors --------------------------------------------------------------------------------------------------------------------------------------------------------------------
func _the_world() -> World:            # the one this room lies in
	var f := str(own.get("file", ""))
	if WorldPlay.own == null or WorldPlay.own.file != f: WorldPlay.own = World.read(f)
	return WorldPlay.own
func first_door() -> int:
	for e in all_doors: if int(e.stairs) == 0 and not e.get("pad", false): return int(e.k)
	return 0
func room_doors() -> Array:                 # for the editor: [which, its cells]
	return all_doors.map(func(e): return [int(e.k), e.cells.map(func(c): return Vector2i(int(c[0]), int(c[1])))])
func _target(k: int) -> Dictionary:
	var q: Dictionary = World.door_to(room, k, first_door())
	if int(q.to) >= 0 and (_the_world() == null or _the_world().room_of(int(q.to)) == null): return q.merged({"to": -2}, true)      # that room was deleted
	return q
func _fit_doors(anew := false) -> void:      # which doors can be used just now; the others have a grate (waits for something) or a door (leads nowhere)
	if anew:
		for d in grates.values(): cast_.gone(d)
		grates.clear()
	var l := []
	for e in all_doors:
		var q := _target(e.k)
		var nowhere := int(q.to) == -2
		var open: bool = not nowhere and cast_.holds(q)
		if int(e.stairs) != 0 or e.get("pad", false):      # a stair, a warp plate has no grate: nothing happens on it (2027-01-02: the plates of 171 172 771 had a door in the wall beside them)
			if open: l.append(e)
			continue
		l.append(e)
		if not grates.has(e.k):
			if open and q.get("switch", -1) < 0 and q.get("show_when", "on") != "clear": continue
			grates[e.k] = _grate(e, nowhere)
		var d: Dictionary = grates[e.k]
		var shut_: bool = not open
		if shut_ and not d.on and editor == null and (walk_left > 0 or absf(pos.x - d.pos.x) < 44.0 and absf(pos.y - d.pos.y) < 44.0): continue      # it comes down behind him, not on him
		if d.on != shut_:
			d.on = shut_
			if editor == null: _play("gate")
		d.lock = "own" if d.on else ""     # dungeon.gd _exits: no way through
		if anew and (editor != null or nowhere): d.show = 1.0 if d.on else 0.0
	data.exits = l
func _grate(e: Dictionary, nowhere: bool) -> Dictionary:      # where those of the shrine hang
	var c0: Array = e.cells[0]
	var c1: Array = e.cells[-1]
	var p: Vector2 = {"N": Vector2(e.at[0], c0[1] * 16.0 - 16.0), "S": Vector2(e.at[0], c1[1] * 16.0), "W": Vector2(c0[0] * 16.0 - 16.0, e.at[1]), "E": Vector2(c1[0] * 16.0, e.at[1])}[e.side]      # by its own cells: a door need not be at the edge of the room (397: the door of another way out stood in this one)
	_add_thing(assets_base, {"i": (100 if nowhere else 60) + int(e.k), "type": 108 if nowhere else 104 if e.side in ["N", "W"] else 103, "x": p.x, "y": p.y, "z": e.z, "dir": 0 if e.side in ["N", "S"] else 3, "speed": 0, "half": 16, "tall": 56, "foe": false, "lift": false, "fly": true,
		"hidden": not nowhere, "prog": [["Pause", 0]]})
	return slot[(100 if nowhere else 60) + int(e.k)]
func _dun_built(n: int) -> bool: return n >= LEADS or super(n)
func _variant(n: int) -> int: return n if n >= LEADS else super(n)
func _leave(scene: String, dir: Vector2) -> void:
	if to_dun >= LEADS:
		goes_to = int(_target(to_dun - LEADS).to)
		to_dun = -1
		scene = "res://worlds/world_play.tscn" if goes_to < 0 else World.scene_of(_the_world().room_of(goes_to))
	super(scene, dir)
func _arrive_here() -> void:
	var from := int(journey.get("from_own", -1))
	var k := first_door()
	for e in all_doors:
		if int(_target(e.k).to) == from:
			k = int(e.k)
			break
	journey.from = "dun%d" % (LEADS + k)
	journey.which = 0
	super()
static func pack_on(g, j: Dictionary) -> void:      # of own rooms: where he goes on, with the switches as they are now
	for k in ["own_room", "from_own"]: j.erase(k)
	if g.journey.has("world_door"):
		j.world_door = g.journey.world_door.duplicate(true)
		j.world_door.lit = {}
		for k in g.cast_.sw_lit: if g.cast_.sw_lit[k]: j.world_door.lit[str(k)] = true
	if g.goes_to >= 0: g._the_world().lead_into(j, g.goes_to, g.own.get("edit", false), int(g.room.id))
func _pack() -> Dictionary:
	var j := super()
	pack_on(self, j)
	return j

# ---- playing ----------------------------------------------------------------------------------------------------------------------------------------------------------------------
func _physics_process(dt: float) -> void:
	super(dt)
	if editor != null or talk_mode != "" or leaving != "": return
	cast_.update()
	cast_.update_chests()
	cast_.update_ladders()
	_fit_doors()
func _message(id: String) -> String: return cast_.own_lines[id] if cast_.own_lines.has(id) else super(id)
func _lies() -> void:                  # falls while testing: no game over, the editor of this room, hearts full
	if down_t >= 0 and WorldPlay.edit and her_t0 < 0 and int(journey.get("bag", {}).get("ekeeke", 0)) <= 0 and down_t >= DARK_AT:
		down_t = -1
		lying = ""
		held = false
		dark = 0.0
		open_editor()
		return
	super()
func set_down(at: Vector2) -> void:    # the editor: Nigel stands here now, everything as at the beginning
	pos = Vector3(at.x, at.y, _floor(at.x, at.y))
	prev_pos = pos
	vel = Vector2.ZERO
	grounded = true
	walk_left = 0
	good_at = pos
	cam_z = pos.z
	came_by = null
	health = roundi(_max_hearts() * 256)
	cast_.restart(_chest_mark(-1).get_base_dir() + "/")
	rebuild()
	_place_hero()
	target = _hero_point()
	_update_camera()

# ---- the editor ------------------------------------------------------------------------------------------------------------------------------------------------------------------
func keep_room() -> bool: return _the_world() != null and _the_world().keep_room(room, own.get("switches", []))
func open_editor() -> void:
	if editor != null and is_instance_valid(editor): return
	own.edit = true
	_show_marks()
	editor = load("res://worlds/room_editor.gd").new()
	editor.g = self
	add_child(editor)
func _open_build() -> void: open_editor()
func editor_tick(dt: float) -> void:   # the scene stands still while the editor is open: walls give way to the lens, grates are drawn
	_show_walls(dt)
	_draw_things()
func back_to_world() -> void:
	if journey.has("world_door"): journey.world_door.edit = true      # the editor of the world opens, also when he came in by a door in a test
	if editor != null and is_instance_valid(editor): editor.close()
	goes_to = -1
	_leave("res://worlds/world_play.tscn", Vector2.ZERO)
