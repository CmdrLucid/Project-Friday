extends "res://castle.gd"
# AN OWN ROOM OF AN OWN WORLD (2027-01-02, stage 1 of own rooms, user: 'wie im classic room maker muss ich die moeglichkeit haben meinen eigenen raum als ziel zu waehlen').
# Shell, walls, windows, light and walk map are those of a room of the game ("from", a room with a door to the outside); furniture, figures and chests are our own (world.gd "rooms", room_data.gd).
# Nothing of the story of that room comes along: no people of the game, no scenes, no stairs into other rooms, no shop.  The door leads back into the world (room.gd, journey "world_door").
# journey "own_room": {"file" (the world), "id", "data" (the room), "switches" (names of the switches of the world), "edit" (the editor opens at once)}.
const RoomData := preload("res://worlds/room_data.gd")
const WorldPlay := preload("res://worlds/world_play.gd")
const World := WorldPlay.World
const Crowd := preload("res://worlds/crowd.gd")
const Pieces := preload("res://worlds/pieces.gd")
const Dungeon := preload("res://worlds/own_dungeon.gd")
const DROP := ["chests", "take", "ways", "arrive", "shop", "later", "lift", "game", "fall", "hole", "rope", "signs", "open", "behind", "solid", "town", "view", "still"]      # what belongs to the story of the room of the game
var own := {}
var room := {}
var from_game: Array = []              # the furniture of the room of the game, as in its file
var base_cells := {}                   # its walk map
var piece_nodes: Array = []
var made: Array = []                   # the figures and chests: [being, npc Dictionary or Chest]
var own_lines := {}                    # "R<talk>_<page>" -> what is said
var editor = null
var game_title := ""                   # of the room of the game whose walls it has
var talk_n := 1000
var from := 0                          # number of the room of the game whose walls it has
var kept_data = null                   # the editor's steps back (room_data.gd), kept over a test
var hidden_piece = null                # the piece the editor has in hand
var cast_ = Crowd.new(self)             # the floor switches, and what the switches of the world are (figures and chests are made here as in every house)
var doors_ := []                       # the door to the outside and the stairs to other rooms of the room of the game: {"rect", "dir", "z", "in": how he comes in by it}
var goes_to := -3                      # the own room he goes into, -1 = out
var assets_base: String = preload("res://where.gd").assets()      # as route.gd: the editor of worlds looks its models up there

func _fit_spec() -> void:              # not castle.gd's: what it changes belongs to the story
	from = number
	own = journey.get("own_room", {})
	room = own.get("data", {})
	if not room.has("pieces"): room.pieces = []
	if not room.has("beings"): room.beings = []
	from_game = spec.get("pieces", [])
	spec.pieces = []
	spec.people = []
	spec.talk = {}
	_read_doors()
	for k in DROP: spec.erase(k)
	for k in journey.get("world_door", {}).get("lit", {}): cast_.sw_lit[int(k)] = true
	spec.ways = []                         # those in use: _fit_doors
	spec.in = doors_[_came_by()].in
	game_title = str(spec.get("title", ""))
	spec.title = str(room.get("name", game_title))
func _setup_story(_base: String, _room: int) -> void: pass      # no scenes of the room of the game
func _setup_npcs(_base: String, _cells_path: String) -> void:      # after the walk map is read: our furniture, figures, chests
	_fill_gaps()
	base_cells = cells.duplicate(true)
	number = 100000 + int(room.get("id", 0))      # from here on no room of the game: no small game, no scene, no arrows to stairs that lead nowhere (2027-01-02: the games of Mercator started in their rooms)
	rebuild()
func _fill_gaps() -> void:             # cells the walk map of the room of the game leaves out in the middle of its floor (under the fire of house A): shut like the furniture on them, free when that goes (2027-01-02); what touches the rim is the void behind its walls
	var b: Array = spec.inner
	var r := Rect2i(floori(b[0] / 16.0), floori(b[1] / 16.0), ceili((b[2] - b[0]) / 16.0), ceili((b[3] - b[1]) / 16.0))
	var done := {}
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			if cells.has(Vector2i(x, y)) or done.has(Vector2i(x, y)): continue
			var l := [Vector2i(x, y)]
			done[l[0]] = true
			var rim := false
			var i := 0
			while i < l.size():
				var c: Vector2i = l[i]
				i += 1
				for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
					if not r.has_point(c + d): rim = true
					elif not cells.has(c + d) and not done.has(c + d):
						done[c + d] = true
						l.append(c + d)
			if not rim: for c in l: cells[c] = [16.0, true]
func _music_piece() -> String:         # as in the room whose walls it has
	var n := number
	number = from
	var s := super()
	number = n
	return s
func _setup_chests(base: String, missing: Array) -> void:
	super(base, missing)
	for k in ["switch", "secret"]:          # floor switches, a chest that comes
		var f := base.path_join("sounds/%s.wav" % k)
		if sfx.has(k) or not FileAccess.file_exists(f): continue
		var pl := AudioStreamPlayer.new()
		pl.stream = _wav(f)
		pl.volume_db = 3.0
		add_child(pl)
		sfx[k] = pl
	var w := base.path_join("sounds/found.wav")
	if not sfx.has("found") and FileAccess.file_exists(w):      # room.gd makes the sound only when the room has chests at the start; here they may come with the editor
		var pl := AudioStreamPlayer.new()
		pl.stream = _wav(w)
		pl.volume_db = -2.0
		add_child(pl)
		sfx["found"] = pl
func _ready() -> void:
	super()
	cast_.ladders_again()
	if own.get("edit", false): open_editor.call_deferred()

# ---- building what is ours ------------------------------------------------------------------------------------------------------------------------------------------------
func crowd(_at: Vector2, anew := false) -> void: if anew: rebuild()      # as world_play.gd: the windows of the editor call it after a change
static func kind_of(q: Dictionary) -> Array: return Crowd.kind_of(q)
func _stand_at(x: float, y: float) -> float: return _floor(x, y)
func _walk(c: Vector2i) -> Array: return cells.get(c, [1000.0, true])
func _made(l: Dictionary) -> Array: return Crowd.Ladders.MADE if l.get("own", false) else super(l)
func _model(base: String, entry: Dictionary) -> Node3D: return Crowd.Ladders.picture(entry.file) if Crowd.Ladders.KINDS.has(str(entry.file)) else super(base, entry)
func _ware(q: Dictionary):                   # a crate or a vase, for the hands of shop.gd
	var n := _model(assets_base, {"file": q.file})
	if n == null: return null
	world.add_child(n)
	var at := Vector3(q.x, q.y, _floor(q.x, q.y))
	var a := deg_to_rad(float(q.get("turn", 0.0)))
	var w := {"item": "vase", "node": n, "size": 1.0, "pot": true, "file": str(q.file), "home": at, "at": at, "home_turn": a, "turn": a, "act": "lies", "f": 0.0}
	wares.append(w)
	_place_ware(w)
	return w
func _on_top(d: Dictionary) -> bool:         # a floor switch: also a crate that stands on it
	return super(d) or wares.any(func(w): return w.act == "lies" and absf(w.at.x - d.pos.x) < 14.0 and absf(w.at.y - d.pos.y) < 14.0 and w.at.z < d.pos.z + d.tall + 1.2 and w.at.z > d.pos.z - 1.0)
func rebuild() -> void:
	var base: String = preload("res://where.gd").assets()
	for n in piece_nodes: if is_instance_valid(n): n.free()
	piece_nodes.clear()
	for w in walls.values(): w.parts = w.parts.filter(func(m): return is_instance_valid(m))
	for m in made:
		var d = m[1]
		if d is Dictionary:
			npcs.erase(d)
			for i in range(wares.size() - 1, -1, -1): if is_same(wares[i], d): wares.remove_at(i)
			if is_instance_valid(d.node): d.node.free()
		elif is_instance_valid(d):
			chests.erase(d)
			d.free()
	made.clear()
	carried = {}
	load_act = ""
	taking = null
	opened_now = null
	var missing := []
	for e in room.pieces: piece_nodes.append(_own_piece(base, e, missing) if not is_same(e, hidden_piece) else null)
	_recell()
	_set_fire()
	cast_.clear()
	cast_.set_up(room.beings.filter(func(q): return q.is in ["plate", "ladder"]), [])
	for q in room.beings:
		if q.is == "person": made.append([q, _person(base, q)])
		elif q.is == "chest": made.append([q, _chest(base, q)])
		elif q.is == "crate": made.append([q, _ware(q)])
	made = made.filter(func(m): return m[1] != null)
	_see_chests()
	_fit_doors()
var from_fire = null
var fire_at := Vector2.ZERO
func _set_fire() -> void:                    # the glow goes with the fire place, and out with it
	if not spec.has("fire"): return
	if from_fire == null:
		from_fire = spec.fire.duplicate()
		fire_at = Vector2(from_fire[0], from_fire[2])
	var pits: Array = room.pieces.filter(func(e): return str(e.file).ends_with("Fire_Pit.glb"))
	for l in [fire, embers]: if l != null: l.visible = not pits.is_empty()
	if not pits.is_empty(): spec.fire = [pits[0].x, from_fire[1], pits[0].y]
	if pits.is_empty(): return
	var by := Vector3(spec.fire[0] - fire_at.x, 0, spec.fire[2] - fire_at.y)      # the unseen stones that throw its shadows
	if by != Vector3.ZERO: for n in world.get_children(): if n is MeshInstance3D and n.layers == STONES: n.position += by
	fire_at = Vector2(spec.fire[0], spec.fire[2])
	if fire != null: fire.position = _at(spec.fire[0], spec.fire[2], spec.fire[1])
	if embers != null: embers.position = _at(spec.fire[0], spec.fire[2], 4.0)
func _own_piece(base: String, e: Dictionary, missing: Array) -> Node3D:      # as room.gd _build_room
	var n := Pieces.set_up(self, e)
	if n == null:
		missing.append(e.file)
		return null
	if not e.get("beam", true):
		for m in _meshes(n): m.layers = NO_BEAM
	if str(e.file).ends_with("Fire_Pit.glb"):
		for m in _meshes(n):
			m.layers = FIRE_ONLY
			for i in m.mesh.get_surface_count():
				var mat: Material = m.mesh.surface_get_material(i)
				if mat and mat.resource_name == "ember":
					mat = mat.duplicate()
					mat.emission_enabled = true
					mat.emission = Color(1.0, 0.30, 0.06)
					mat.emission_energy_multiplier = 3.2
					m.set_surface_override_material(i, mat)
	return n
var floors := {}                             # cell -> its floor, without the furniture of the room of the game: its walk map has the top of a table as the height there, a figure set where the table had been hung in the air (2027-01-02)
func _floor(x: float, y: float) -> float:
	var c := Vector2i(floori(x / 16.0), floori(y / 16.0))
	return floors[c] if floors.has(c) else float(base_cells[c][0]) if base_cells.has(c) else 0.0
func _person(base: String, q: Dictionary):      # as room.gd _setup_npcs, the values of the figure from things.json
	var e := kind_of(q)
	if e.is_empty(): return null
	var n := _model(base, {"file": e[1]})
	if n == null: return null
	world.add_child(n)
	var ap := _find_player(n)
	if ap:
		for c in ap.get_animation_list(): ap.get_animation(c).loop_mode = Animation.LOOP_LINEAR
		ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_PHYSICS
		if ap.has_animation("Stand"): ap.play("Stand")
	var talk := -1
	var says: Array = q.get("says", []).filter(func(v): return str(v).strip_edges() != "")
	if not says.is_empty():
		talk_n += 1
		talk = talk_n
		var ids := []
		for i in says.size():
			ids.append("R%d_%d" % [talk, i])
			own_lines[ids[-1]] = str(says[i]).strip_edges()
		talk_table[talk] = {"lines": ids}
	var p := Vector3(q.x, q.y, _floor(q.x, q.y))
	var rng := RandomNumberGenerator.new()
	rng.seed = int(q.x * 31.0 + q.y)
	var mode := str(q.get("mode", e[4]))
	var d := {"node": n, "ap": ap, "pos": p, "prev": p, "home": p, "face": deg_to_rad(float(q.get("turn", 0.0))), "mode": mode, "clip": "Stand", "talk": talk, "talking": false,
		"speed": float(e[3]) if mode != "stand" else 0.0, "target": p, "wait": rng.randi_range(30, 180), "rng": rng, "height": float(e[2]), "kind": "person", "range": int(q.get("range", 2))}
	npcs.append(d)
	_place_npc(d, 1.0)
	return d
func _chest(base: String, q: Dictionary):     # as room.gd _setup_chests, the contents as in a world (world_play.gd _thing_of)
	var item := str(q.get("item", ""))
	var inside: String = Crowd.inside_of(item)
	var parts := []
	for f in [q.file, str(q.file).get_base_dir().path_join("Chest_Lid.glb"), inside]:
		var n := _model(base, {"file": f}) if f != "" else null
		parts.append(n if n else Node3D.new())
	var c := Chest.new()
	world.add_child(c)
	c.set_meta("id", int(q.get("id", 0)))
	c.set_meta("gold", int(q.get("gold", 0)))
	chests.append(c)
	var was: String = journey.get("chests", {}).get(_chest_key(chests.size() - 1), "")
	c.setup(parts[0], parts[1], parts[2], item if inside != "" else "", was == "empty", was == "open")
	var z := _floor(q.x, q.y)
	c.position = _at(q.x, q.y, z)
	c.rotation_degrees.y = float(q.get("turn", 0.0))
	c.set_meta("at", Vector2(q.x, q.y))
	c.set_meta("z", z)
	Crowd.name_texts(texts, item)
	if item == "gold": texts["found_gold"] = {"t": "Found %d golds." % int(q.get("gold", 0))}
	c.set_meta("q", q)
	return c

# ---- the walk map: what the room of the game had under its furniture goes with it, what we set stands in the way ------------------------------------------------------------------------
func _recell() -> void:
	cells = base_cells.duplicate(true)
	var keep := {}
	for e in room.pieces: if e.has("orig") and int(e.orig) < from_game.size() and _same(e, from_game[int(e.orig)]): keep[int(e.orig)] = true
	var inner: Array = spec.inner
	var free := Rect2(inner[0], inner[1], inner[2] - inner[0], inner[3] - inner[1])
	var under := {}                        # cells where furniture of the room still stands: a jar taken from the table leaves the table
	var bare := {}                         # cell -> the height of its floor
	floors.clear()
	for i in from_game.size():
		var o: Dictionary = from_game[i]
		if o.has("wall"): continue             # on a wall, not on the floor
		if keep.has(i):
			if _box(str(o.file)).end.y * float(o.get("size", 1.0)) > 6.0: for c in _foot_cells(o): under[c] = true      # a carpet keeps nothing shut
			continue
		for c in _foot_cells(o): if base_cells.has(c): bare[c] = minf(float(o.get("z", 0.0)), bare.get(c, INF))
	for i in from_game.size():             # and what the walk map has shut at its edge because of it
		for c in _edge_cells().get(i, []):
			if keep.has(i): under[c] = true
			else: bare[c] = minf(float(from_game[i].get("z", 0.0)), bare.get(c, INF))
	for c in bare: if not under.has(c):
		cells[c] = [bare[c], false]
		floors[c] = bare[c]
	for i in keep:                         # what still stands there: the floor is where it stands
		var o: Dictionary = from_game[i]
		if o.has("wall"): continue
		for c in _foot_cells(o): if base_cells.has(c) and base_cells[c][1]: floors[c] = minf(float(o.get("z", 0.0)), floors.get(c, INF))
	for e in room.pieces:
		if e.has("orig") and keep.has(int(e.orig)) or e.has("wall"): continue
		var b := _box(str(e.file))
		var tall: float = b.end.y * float(e.get("size", 1.0))
		var top: float = float(e.get("z", 0.0)) + (1000.0 if tall > 24.0 else tall)
		for c in _foot_cells(e): if free.has_point(Vector2(c) * 16.0 + Vector2(8, 8)): cells[c] = [maxf(top, cells.get(c, [0.0])[0]), true]
var edge_cells = null                        # number of a piece of the room of the game -> cells it only reaches with its edge, shut in the walk map because of it: as high as it, nothing else there
func _edge_cells() -> Dictionary:            # (2027-01-02: where a counter had been, one could not walk past its ends)
	if edge_cells != null: return edge_cells
	edge_cells = {}
	var full := {}
	for o in from_game: if not o.has("wall"): for c in _foot_cells(o): full[c] = true
	for c in base_cells:
		if not base_cells[c][1] or full.has(c): continue
		var best := -1
		var near := 8.6                        # its box reaches into this cell
		for i in from_game.size():
			var o: Dictionary = from_game[i]
			var b := _box(str(o.file))
			var s := float(o.get("size", 1.0))
			var top := float(o.get("z", 0.0)) + b.end.y * s
			if o.has("wall") or b.end.y * s < 6.0 or absf(top - float(base_cells[c][0])) > 20.0: continue
			var p: Vector2 = preload("res://worlds/world_land.gd").turned(Vector2(c) * 16.0 + Vector2(8, 8) - Vector2(o.x, o.y), -float(o.get("yaw", 0.0))) / s
			var far := Vector2(maxf(maxf(b.position.x - p.x, p.x - b.end.x), 0.0), maxf(maxf(b.position.z - p.y, p.y - b.end.z), 0.0)).length() * s
			if far >= near: continue
			near = far
			best = i
		if best < 0: continue
		if not edge_cells.has(best): edge_cells[best] = []
		edge_cells[best].append(c)
	return edge_cells
func _same(a: Dictionary, b: Dictionary) -> bool: return a.file == b.file and absf(float(a.x) - float(b.x)) < 0.5 and absf(float(a.y) - float(b.y)) < 0.5 and absf(float(a.get("yaw", 0.0)) - float(b.get("yaw", 0.0))) < 0.5 and absf(float(a.get("z", 0.0)) - float(b.get("z", 0.0))) < 0.5
func _foot_cells(e: Dictionary) -> Array: return Pieces.foot_cells(self, e)
func _box(f: String) -> AABB: return Pieces.box(self, f)
func _see_chests(tell_ := false) -> void:      # a chest that waits for a switch of the world comes and goes with it, and stands in the way only while it is there
	for c in chests:
		if not c.has_meta("q"): continue
		var q: Dictionary = c.get_meta("q")
		var want: bool = cast_.there(q)
		if tell_ and (c.visible == want or c.state in ["opening", "rising", "shown", "going"]): continue
		c.visible = want
		var at := Vector2i(floori(q.x / 16.0), floori(q.y / 16.0))
		cells[at] = [_floor(q.x, q.y) + 16.0, true] if want else base_cells.get(at, [0.0, false]).duplicate()      # as the 'solid' of room.gd
		if tell_ and want: _play("secret")

# ---- doors: the one to the outside and the stairs to other rooms of the room of the game; each leads where the editor says (world.gd door_to) -----------------------------------------
func _read_doors() -> void:
	if spec.has("out") and spec.out.has("rect"): doors_.append({"rect": spec.out.rect, "dir": spec.out.dir, "z": spec.out.get("z", [-4.0, 8.0]), "in": spec.in})
	for w in spec.get("ways", []):
		if not w.has("rect"): continue
		var back: Dictionary = spec.get("arrive", {}).get(("dun%d" % int(w.dun)) if w.has("dun") else "room%d%s" % [int(w.get("room", 0)), w.get("twin", "")], {})
		if back.is_empty() and doors_.is_empty() and spec.has("in"): back = spec["in"]      # upstairs in the inn: only one way in (2027-01-02: he walked against the step and was out again)
		if back.is_empty(): back = {"at": [w.rect[0] + w.rect[2] / 2.0, w.rect[1] + w.rect[3] / 2.0], "dir": [-w.dir[0], -w.dir[1]], "passes": 24}
		doors_.append({"rect": w.rect, "dir": w.dir, "z": w.get("z", [-4.0, 8.0]), "in": back})
func first_door() -> int: return 0
func room_doors() -> Array:                       # for the editor: [which, its cells]: the floor before it, a door lies in the wall
	var b: Array = spec.inner
	var l := []
	for k in doors_.size():
		var r := Rect2(doors_[k].rect[0], doors_[k].rect[1], doors_[k].rect[2], doors_[k].rect[3])
		var d := Vector2(doors_[k].dir[0], doors_[k].dir[1])
		var out := []
		for far in range(-1, 6):             # from behind the door into the room, the first row with floor
			for side in [0.25, 0.75]:
				var p := r.position + r.size * (Vector2(0.5, side) if d.x != 0 else Vector2(side, 0.5)) - d * 16.0 * far
				var c := Vector2i(floori(p.x / 16.0), floori(p.y / 16.0))
				if Rect2(b[0], b[1], b[2] - b[0], b[3] - b[1]).has_point(p) and base_cells.has(c) and not c in out: out.append(c)
			if not out.is_empty(): break
		l.append([k, out])
	return l
func _the_world() -> World:
	var f := str(own.get("file", ""))
	if WorldPlay.own == null or WorldPlay.own.file != f: WorldPlay.own = World.read(f)
	return WorldPlay.own
func _target(k: int) -> Dictionary:
	var q: Dictionary = World.door_to(room, k, 0)
	if int(q.to) >= 0 and (_the_world() == null or _the_world().room_of(int(q.to)) == null): return q.merged({"to": -2}, true)      # that room was deleted
	return q
func _came_by() -> int:
	for k in doors_.size(): if int(_target(k).to) == int(journey.get("from_own", -1)): return k
	return 0
func _fit_doors() -> void:                   # room.gd leads him out by spec.out and spec.ways: only what is open just now
	var l := []
	for k in doors_.size():
		var q := _target(k)
		if int(q.to) != -2 and cast_.holds(q): l.append({"rect": doors_[k].rect, "dir": doors_[k].dir, "z": doors_[k].z, "scene": "res://worlds/world_play.tscn", "k": k})
	spec.ways = l
	if spec.has("out") and spec.out.has("rect"): spec.out.rect = [-9999.0, -9999.0, 1.0, 1.0]      # the opening with its daylight stays, the way is in the list
func _leave(scene: String, dir: Vector2) -> void:
	goes_to = -1
	for w in spec.ways:
		if scene == w.scene and Rect2(w.rect[0], w.rect[1], w.rect[2], w.rect[3]).has_point(Vector2(pos.x, pos.y)) and Vector2(w.dir[0], w.dir[1]) == dir: goes_to = int(_target(w.k).to)
	if goes_to >= 0: scene = World.scene_of(_the_world().room_of(goes_to))
	super(scene, dir)

# ---- playing ----------------------------------------------------------------------------------------------------------------------------------------------------------------------
func _physics_process(dt: float) -> void:
	super(dt)
	if editor != null or talk_mode != "" or leaving != "" or cast_.plates.is_empty(): return
	if cast_.update():
		_see_chests(true)
		cast_.update_ladders()
		_fit_doors()
func _chest_key(i: int) -> String:           # the 'opened' mark: world, room, chest
	var id: int = chests[i].get_meta("id", i) if i >= 0 and i < chests.size() else i
	return "world/%s/r%d/%d" % [str(own.get("file", "")).get_file().get_basename(), int(room.get("id", 0)), id]
func _chest_ahead() -> Chest:                # a chest that waits for a switch is not there
	var c := super()
	if c != null and not c.visible:
		for o in chests:
			if o.visible and o != c and o.state != "empty" and (o.get_meta("at") - (Vector2(pos.x, pos.y) + Vector2(sin(facing), cos(facing)) * 16.0)).length() < 14.0: return o
		return null
	return c
func _update_chests() -> void:           # as room.gd, with golds (room.gd knows none)
	for c in chests: c.step()
	if opened_now != null and opened_now.state != "opening":
		if opened_now.state == "open" and talk_mode == "" and taking == null: _take(opened_now)
		opened_now = null
	if taking != null and talk_mode == "" and taking.state == "shown":
		taking.done()
		_remember(taking, "empty")
		if taking.item == "gold":
			journey.gold = int(journey.get("gold", 200)) + int(taking.get_meta("gold", 0))
			if "gold" in self: set("gold", int(journey.gold))
			_play("gold")
		elif taking.item == "life_stock":
			journey.life = journey.get("life", 0) + 1
			if journey.has("hearts"): journey.hearts = float(journey.hearts) + 1.0
		elif taking.item != "":
			if not journey.has("bag"): journey.bag = {}
			journey.bag[taking.item] = journey.bag.get(taking.item, 0) + 1
		print("own room: took %s, bag %s, gold %d" % [taking.item, journey.get("bag", {}), int(journey.get("gold", 0))])
		taking = null
	if hush > 0:
		hush -= 1
		if music: music.volume_db = lerpf(music.volume_db, -60.0, smoothstep(0.0, 25.0, float(hush)))
func _message(id: String) -> String: return own_lines[id] if own_lines.has(id) else super(id)
func _pack() -> Dictionary:
	var j := super()
	Dungeon.pack_on(self, j)
	return j
func keep_room() -> bool: return _the_world() != null and _the_world().keep_room(room, own.get("switches", []))      # the editor: this room goes into the file of its world
func set_down(at: Vector2) -> void:          # the editor: Nigel stands here now; every chest of the room is full again
	cast_.restart(_chest_key(-1).get_base_dir() + "/")
	rebuild()
	pos = Vector3(at.x, at.y, _floor(at.x, at.y))
	prev_pos = pos
	grounded = true
	walk_left = 0
	cam_z = pos.z
	_place_hero()
	target = _hero_point()
	_update_camera()

# ---- the editor ------------------------------------------------------------------------------------------------------------------------------------------------------------------
func open_editor() -> void:
	if editor != null and is_instance_valid(editor): return
	own.edit = true
	editor = load("res://worlds/room_editor.gd").new()
	editor.g = self
	add_child(editor)
func _open_build() -> void: open_editor()     # a click of the left stick, as in the world
func editor_tick(dt: float) -> void: _show_walls(dt)      # the scene stands still while the editor is open: the walls give way to the lens
func back_to_world() -> void:                # the editor: save and back to the world, where the editor of the world opens again (also when he came in by a door in a test: 2027-01-02)
	if journey.has("world_door"): journey.world_door.edit = true
	if editor != null and is_instance_valid(editor): editor.close()
	_leave("res://worlds/world_play.tscn", Vector2.ZERO)
