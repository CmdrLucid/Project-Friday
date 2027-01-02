extends "res://areas/thieves_out.gd"
# An own world is played: everything Nigel can do outdoors, without the rooms and the story of the game.  The cells he walks on are those round him (WINDOW), they go along with him, so a own may be as large as it likes.
# The editor (world_editor.gd) stands in the same scene: "Test" lets him go, a click of the left stick brings it back.
const World := preload("res://worlds/world.gd")
const Land := preload("res://worlds/world_land.gd")
const ROOM := Land.ROOM
const WINDOW := 44                     # cells round him
static var own: World = null         # the one that is open
static var edit := true                # the editor opens first
var window := Vector2i(1 << 20, 0)     # the cell in its middle
var ground_soft := {}
var editor: Node = null

func _start_room() -> int:
	name = "World"
	if own == null:
		var f := OS.get_environment("LANDSTALKER_GODOT_WORLD")      # test aid: this world file, or small / medium / large / island = a new one
		if f.ends_with(".lkworld"): own = World.read(f)
		elif f != "": own = World.fresh("Test", World.SIZES.values()[maxi(0, ["small", "medium", "large", "island"].find(f))], false)
		if own == null:
			var l := World.list()
			if not l.is_empty(): own = World.read(l[0])
		if own == null: own = World.fresh("My World", World.SIZES.Medium, true)
	return ROOM
func _path(n: int) -> String: return "" if n == ROOM else super(n)
func _read_room() -> void:
	data = {"room": ROOM, "ground_of": 0, "items": [], "exits": [], "houses": [], "people": [], "foes": [], "trees": [], "way": [], "soft": [], "skip": [], "talk": {}, "ground": [], "inner": [0, own.size.x - 1, 0, own.size.y - 1], "town": false, "moat": false,
		"swamp": false, "world": [0, 0], "music": 3, "bridge": [], "extra_cells": [], "fixed": []}
	Landscape.last = null              # the island of the game goes, or the world that was open before
	books[ROOM] = {"data": data, "cells": {}, "raw": {}, "soft": ground_soft, "state": true, "beyond": {}}
func _state_of(_n: int) -> bool: return true
func _built_file(n: int) -> bool: return n == ROOM
func _book(n: int) -> Dictionary: return books[ROOM] if n == ROOM else super(n)
func _items_of(_k: int) -> Array: return []
func _land(): return Land.of_world(own)
func _build_landscape() -> void:
	super()
	scape.fill_all()
func _build_training() -> Array:
	books[ROOM].cells = {}
	_go_along(World.cell_of(own.start.x, own.start.y), true)
	var items := super()
	_go_along(World.cell_of(own.start.x, own.start.y), true)      # now the things are there too
	crowd(own.start, true)
	return items
func _arrive_here() -> void:
	pos = Vector3(own.start.x, own.start.y, 0)
	prev_pos = pos
func _over_the_border() -> int: return 0
func _music_piece() -> String: return own.music
func _exits() -> void: pass

func _one(c: Vector2i) -> void:
	if scape == null:
		cells[c] = [own.level(c), false]
		return
	var q: Array = scape.walk_at(c)
	cells[c] = [q[0], q[1]]
	if q[2]: ground_soft[c] = true
	else: ground_soft.erase(c)
func _go_along(c: Vector2i, anew := false) -> void:
	if c == window and not anew: return
	var new := Rect2i(c - Vector2i(WINDOW, WINDOW), Vector2i(WINDOW, WINDOW) * 2 + Vector2i.ONE)
	var old := Rect2i(window - Vector2i(WINDOW, WINDOW), new.size)
	window = c
	if anew or not new.intersects(old):
		cells.clear()
		ground_soft.clear()
		old = Rect2i()
	else:
		for y in range(old.position.y, old.end.y):
			if y >= new.position.y and y < new.end.y and new.position.x == old.position.x: continue
			for x in range(old.position.x, old.end.x):
				if new.has_point(Vector2i(x, y)): continue
				cells.erase(Vector2i(x, y))
				ground_soft.erase(Vector2i(x, y))
	for y in range(new.position.y, new.end.y):
		if y >= old.position.y and y < old.end.y and new.position.x == old.position.x: continue
		for x in range(new.position.x, new.end.x): if not old.has_point(Vector2i(x, y)): _one(Vector2i(x, y))
func _physics_process(dt: float) -> void:
	_go_along(World.cell_of(pos.x, pos.y))
	crowd(Vector2(pos.x, pos.y))
	super(dt)

# ---- the editor -----------------------------------------------------------------------------------------------------------------------------------------------------------
func _ready() -> void:
	super()
	if edit: open_editor.call_deferred()
func open_editor() -> void:
	if editor != null and is_instance_valid(editor): return
	editor = load("res://worlds/world_editor.gd").new()
	editor.g = self
	add_child(editor)
func _open_build() -> void: open_editor()
func set_down(at: Vector2) -> void:    # Nigel stands here now
	_go_along(World.cell_of(at.x, at.y), true)
	pos = Vector3(at.x, at.y, 0)
	var h = _ground_at(at.x, at.y, 999.0, true)
	pos.z = h if h != null else maxf(0.0, scape.under(at.x, at.y))
	prev_pos = pos
	vel = Vector2.ZERO
	grounded = true
	good_at = pos
	cam_z = pos.z
	health = roundi(_max_hearts() * 256)
	crowd(at, true)
	_place_hero()
	target = _hero_point()
	_update_camera()

# ---- figures and enemies (world.gd beings, their looks and values in things.json Figures / Enemies; names as in the classic room editor) -------------------------------------------------------------------------
# Only those whose place lies near him are there (near the cursor while the editor is open), so a world may have as many as it likes: set up at NEAR_IN, taken away beyond NEAR_OUT.
# Set up by the same code as on the island (route.gd _one_person, _spawn_foe): the people talk and walk, the enemies fight as there.  Beaten ones stand again once he has been far away, as in the original.
const NEAR_IN := 40.0 * 16.0
const NEAR_OUT := 48.0 * 16.0
var live := {}                         # str(being) -> [being, its figure (people / foes entry)]
var crowd_at := Vector2(INF, INF)
var talk_n := 1000                     # talk numbers of the people of the world
var own_lines := {}                    # "W<talk>_<line>" -> what he or she says
static var kinds_ := {}                # model -> its line of things.json
func crowd(at: Vector2, anew := false) -> void:
	if not anew and at.distance_to(crowd_at) < 24.0: return
	crowd_at = at
	var keep := {}
	for q in own.beings_near(at, NEAR_OUT): keep[str(q)] = q
	for k in live.keys():
		if keep.has(k): continue
		_gone(live[k][1])
		live.erase(k)
	for q in own.beings_near(at, NEAR_IN):
		var k := str(q)
		if live.has(k): continue
		var d := _rise(q)
		if not d.is_empty(): live[k] = [q, d]
static func kind_of(q: Dictionary) -> Array:
	if kinds_.is_empty():
		var l: Dictionary = Land.list()
		for e in l.Figures: kinds_["person " + e[1]] = e
		for e in l.Enemies: kinds_["foe %s %d" % [e[1], e[2]]] = e
	return kinds_.get("foe %s %d" % [q.file, int(q.get("type", 0))] if q.is == "foe" else "person " + q.file, [])
func _rise(q: Dictionary) -> Dictionary:
	var e := kind_of(q)
	if e.is_empty(): return {}
	var x := float(q.x)
	var y := float(q.y)
	var w: Array = scape.walk_at(World.cell_of(x, y))
	var h: float = w[0] if not w[1] and not w[2] else maxf(World.SEA, scape.under(x, y))
	var face := deg_to_rad(float(q.get("turn", 0.0)))
	var d := {}
	if q.is == "foe":
		var f: String = e[1]
		var before := foes.size()
		_spawn_foe(assets_base, ["slime" if f.begins_with("slime/") else "orc" if f.begins_with("orc/") else f, e[2], x, y, h, face] + e[3], 1000 + live.size())
		if foes.size() == before: return {}
		d = foes[-1]
	else:
		var says: Array = q.get("says", []).filter(func(v): return str(v).strip_edges() != "")
		var talk := -1
		if not says.is_empty():
			talk_n += 1
			talk = talk_n
			var ids := []
			for i in says.size():
				ids.append("W%d_%d" % [talk, i])
				own_lines[ids[-1]] = str(says[i]).strip_edges()
			talk_table[talk] = {"lines": ids}
		var mode := str(q.get("mode", e[4]))
		d = _one_person(assets_base, [e[1], x, y, h, face, mode, float(e[2]), float(e[3]) if mode != "stand" else 0.0, posmod(roundi(2.0 - face * 2.0 / PI), 4), talk])
		if d.is_empty(): return {}
		d.range = int(q.get("range", 2))
		people.append(d)
		npcs.append(d)
	d.node.position = _at(x, y, h)         # at once: while the editor is open nothing moves
	d.node.rotation.y = face
	var ap: AnimationPlayer = d.get("ap")
	if ap != null and d.kind != "person":
		for c in ["Stand", "Idle", "Walk"]:
			if ap.has_animation(c):
				ap.play(c)
				ap.seek(0.0, true)
				break
	return d
func _gone(d: Dictionary) -> void:
	people.erase(d)
	npcs.erase(d)
	foes.erase(d)
	if lock == d: lock = {}
	if talk_npc == d:
		talk_npc = {}
		talk_mode = ""
		talk_box.visible = false
	for k in ["node", "cloud", "pop", "spores", "heap", "wisp", "earth", "buds"]:
		if d.get(k) is Node and is_instance_valid(d[k]): d[k].queue_free()
func _message(id: String) -> String: return own_lines[id] if own_lines.has(id) else super(id)

func _lies() -> void:                  # falls while testing: no game over, back to the editor, hearts full
	if down_t >= 0 and edit and her_t0 < 0 and int(journey.get("bag", {}).get("ekeeke", 0)) <= 0 and down_t >= DARK_AT:
		down_t = -1
		lying = ""
		held = false
		dark = 0.0
		open_editor()
		return
	super()
