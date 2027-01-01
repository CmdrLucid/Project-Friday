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
	_place_hero()
	target = _hero_point()
	_update_camera()
