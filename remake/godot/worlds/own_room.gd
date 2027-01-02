extends "res://castle.gd"
# AN OWN ROOM OF AN OWN WORLD (2027-01-02, stage 1 of own rooms, user: 'wie im classic room maker muss ich die moeglichkeit haben meinen eigenen raum als ziel zu waehlen').
# Shell, walls, windows, light and walk map are those of a room of the game ("from", a room with a door to the outside); furniture, figures and chests are our own (world.gd "rooms", room_data.gd).
# Nothing of the story of that room comes along: no people of the game, no scenes, no stairs into other rooms, no shop.  The door leads back into the world (room.gd, journey "world_door").
# journey "own_room": {"file" (the world), "id", "data" (the room), "switches" (names of the switches of the world), "edit" (the editor opens at once)}.
const RoomData := preload("res://worlds/room_data.gd")
const WorldPlay := preload("res://worlds/world_play.gd")
const Menu_ := preload("res://menu.gd")
const Hands := preload("res://hands.gd")
const DROP := ["chests", "take", "ways", "arrive", "shop", "later", "lift", "game", "fall", "hole", "rope", "signs", "open", "behind", "solid", "ladder", "town", "view", "still"]      # what belongs to the story of the room of the game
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
static var boxes := {}                 # model -> AABB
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
	for k in DROP: spec.erase(k)
	game_title = str(spec.get("title", ""))
	spec.title = str(room.get("name", game_title))
func _setup_story(_base: String, _room: int) -> void: pass      # no scenes of the room of the game
func _setup_npcs(_base: String, _cells_path: String) -> void:      # after the walk map is read: our furniture, figures, chests
	base_cells = cells.duplicate(true)
	number = 100000 + int(room.get("id", 0))      # from here on no room of the game: no small game, no scene, no arrows to stairs that lead nowhere (2027-01-02: the games of Mercator started in their rooms)
	rebuild()
func _music_piece() -> String:         # as in the room whose walls it has
	var n := number
	number = from
	var s := super()
	number = n
	return s
func _setup_chests(base: String, missing: Array) -> void:
	super(base, missing)
	var w := base.path_join("sounds/found.wav")
	if not sfx.has("found") and FileAccess.file_exists(w):      # room.gd makes the sound only when the room has chests at the start; here they may come with the editor
		var pl := AudioStreamPlayer.new()
		pl.stream = _wav(w)
		pl.volume_db = -2.0
		add_child(pl)
		sfx["found"] = pl
func _ready() -> void:
	super()
	if own.get("edit", false): open_editor.call_deferred()

# ---- building what is ours ------------------------------------------------------------------------------------------------------------------------------------------------
func crowd(_at: Vector2, anew := false) -> void: if anew: rebuild()      # as world_play.gd: the windows of the editor call it after a change
static func kind_of(q: Dictionary) -> Array: return WorldPlay.kind_of(q)
func rebuild() -> void:
	var base: String = preload("res://where.gd").assets()
	for n in piece_nodes: if is_instance_valid(n): n.free()
	piece_nodes.clear()
	for w in walls.values(): w.parts = w.parts.filter(func(m): return is_instance_valid(m))
	for m in made:
		var d = m[1]
		if d is Dictionary:
			npcs.erase(d)
			if is_instance_valid(d.node): d.node.free()
		elif is_instance_valid(d):
			chests.erase(d)
			d.free()
	made.clear()
	taking = null
	opened_now = null
	var missing := []
	for e in room.pieces: piece_nodes.append(_own_piece(base, e, missing) if not is_same(e, hidden_piece) else null)
	_recell()
	for q in room.beings:
		if q.is == "person": made.append([q, _person(base, q)])
		elif q.is == "chest": made.append([q, _chest(base, q)])
	made = made.filter(func(m): return m[1] != null)
func _own_piece(base: String, e: Dictionary, missing: Array) -> Node3D:      # as room.gd _build_room
	var n := _put(base, e.file, missing)
	if n == null: return null
	n.position = _at(e.x, e.y, e.get("z", 0.0))
	n.rotation_degrees.y = e.get("yaw", 0.0)
	n.scale = Vector3.ONE * e.get("size", 1.0)
	if e.has("stretch"): n.scale = Vector3(e.stretch[0], e.stretch[1], e.stretch[2])
	if e.has("wall") and walls.has(e.wall): walls[e.wall].parts.append_array(_meshes(n))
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
func _floor(x: float, y: float) -> float:
	var c := Vector2i(floori(x / 16.0), floori(y / 16.0))
	return float(base_cells[c][0]) if base_cells.has(c) else 0.0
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
	var inside := ""
	if Menu_.THINGS.has(item): inside = str(Menu_.THINGS[item][1])
	elif Menu_.RING_FILES.has(item): inside = Menu_.RING_FILES[item]
	elif Hands.ITEMS.has(item): inside = Hands.ITEMS[item].file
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
	var called := str(Menu_.THINGS[item][0]) if Menu_.THINGS.has(item) else str(Menu_.RING_NAMES.get(item, ""))
	if item == "life_stock": texts["found_life_stock"] = {"t": "Found Life Stock."}
	elif item == "gold": texts["found_gold"] = {"t": "Found %d golds." % int(q.get("gold", 0))}
	elif called != "": texts["found_" + item] = {"t": "Found %s." % called}
	texts["found_"] = {"t": "The chest is empty."}
	var n := int(q.get("switch", -1))         # waits for a switch of the world (on / off as it was outside)
	c.visible = n < 0 or editor != null or journey.get("world_door", {}).get("lit", {}).has(str(n)) == (str(q.get("show_when", "on")) != "off")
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
	for i in from_game.size():
		var o: Dictionary = from_game[i]
		if o.has("wall"): continue             # on a wall, not on the floor
		if keep.has(i):
			if _box(str(o.file)).end.y * float(o.get("size", 1.0)) > 6.0: for c in _foot_cells(o): under[c] = true      # a carpet keeps nothing shut
			continue
		for c in _foot_cells(o): if base_cells.has(c): bare[c] = minf(float(o.get("z", 0.0)), bare.get(c, INF))
	for c in bare: if not under.has(c): cells[c] = [bare[c], false]
	for e in room.pieces:
		if e.has("orig") and keep.has(int(e.orig)) or e.has("wall"): continue
		var b := _box(str(e.file))
		var tall: float = b.end.y * float(e.get("size", 1.0))
		var top: float = float(e.get("z", 0.0)) + (1000.0 if tall > 24.0 else tall)
		for c in _foot_cells(e): if free.has_point(Vector2(c) * 16.0 + Vector2(8, 8)): cells[c] = [maxf(top, cells.get(c, [0.0])[0]), true]
	for q in room.beings: if q.is == "chest": cells[Vector2i(floori(q.x / 16.0), floori(q.y / 16.0))] = [_floor(q.x, q.y) + 16.0, true]      # as the 'solid' of room.gd
func _same(a: Dictionary, b: Dictionary) -> bool: return a.file == b.file and absf(float(a.x) - float(b.x)) < 0.5 and absf(float(a.y) - float(b.y)) < 0.5 and absf(float(a.get("yaw", 0.0)) - float(b.get("yaw", 0.0))) < 0.5 and absf(float(a.get("z", 0.0)) - float(b.get("z", 0.0))) < 0.5
func _foot_cells(e: Dictionary) -> Array:         # the cells whose middle lies under the foot of the piece
	var b := _box(str(e.file))
	var s := float(e.get("size", 1.0))
	var a := deg_to_rad(float(e.get("yaw", 0.0)))
	var out := []
	var far := ceili(maxf(b.size.x, b.size.z) * s / 16.0) + 1
	var c0 := Vector2i(floori(e.x / 16.0), floori(e.y / 16.0))
	for y in range(-far, far + 1):
		for x in range(-far, far + 1):
			var c := c0 + Vector2i(x, y)
			var d := Vector2(c) * 16.0 + Vector2(8, 8) - Vector2(e.x, e.y)
			var l := Vector2(d.x * cos(a) - d.y * sin(a), d.x * sin(a) + d.y * cos(a)) / s      # into the turn of the model (the inverse of world_land.gd turned)
			if l.x > b.position.x + 2.0 and l.x < b.end.x - 2.0 and l.y > b.position.z + 2.0 and l.y < b.end.z - 2.0: out.append(c)
	return out
func _box(f: String) -> AABB:
	if not boxes.has(f):
		var m: Node3D = _model(preload("res://where.gd").assets(), {"file": f})
		var out := []
		if m != null:
			_grow(m, Transform3D.IDENTITY, out)
			m.free()
		boxes[f] = AABB(Vector3(-6, 0, -6), Vector3(12, 16, 12)) if out.is_empty() else out[0]
	return boxes[f]
func _grow(m: Node, to: Transform3D, out: Array) -> void:
	if m is VisualInstance3D:
		var b: AABB = to * m.get_aabb()
		if out.is_empty(): out.append(b)
		else: out[0] = out[0].merge(b)
	for c in m.get_children(): _grow(c, to * c.transform if c is Node3D else to, out)

# ---- playing ----------------------------------------------------------------------------------------------------------------------------------------------------------------------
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
			journey.gold = int(journey.get("gold", 0)) + int(taking.get_meta("gold", 0))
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
	j.erase("own_room")
	j.erase("room_back")
	if own.get("edit", false): j.room_back = {"file": own.get("file", ""), "id": int(room.get("id", 0)), "data": room, "switches": own.get("switches", [])}      # what was changed goes back into the world
	return j
func keep_room() -> bool:                    # the editor: this room goes into the file of its world
	var o = WorldPlay.own
	if o == null or o.file != str(own.get("file", "")): o = WorldPlay.World.read(str(own.get("file", "")))
	if o == null or o.room_of(int(room.get("id", 0))) == null: return false
	WorldPlay.own = o
	o.rooms[o.rooms.find(o.room_of(int(room.id)))] = room.duplicate(true)
	o.switches = Array(own.get("switches", o.switches)).duplicate()
	return o.write()
func set_down(at: Vector2) -> void:          # the editor: Nigel stands here now; every chest of the room is full again
	var mine := _chest_key(-1).get_base_dir() + "/"
	for k in journey.get("chests", {}).keys(): if str(k).begins_with(mine): journey.chests.erase(k)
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
func back_to_world() -> void:                # the editor: save and back to the world, where the editor of the world opens again
	if editor != null and is_instance_valid(editor): editor.close()
	_leave("res://worlds/world_play.tscn", Vector2.ZERO)
