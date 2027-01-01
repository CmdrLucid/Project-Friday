extends RefCounted
# ROOM EDIT: the working copy of one outdoor room while it is being changed: ground, cells to walk on, things; every change can be taken back.  Nothing is drawn here and no button is read, so that several front ends
# can use it: the Build Mode in the game (build_mode.gd) and later a whole room editor for the remake like the one of the classic game (user 2027-01-01).  What goes to disk is `edits()`, tools/build_apply.py works it in.
# The list of things to place is a file of its own, rooms/build_things.json.  How a room editor would be built on it: remake/LAND.md, "Build Mode".
const KINDS := ["g", "d", "s", "r"]        # grounds that may be laid; w = water, k = quay stay as they are
const HIGHEST := 40                        # steps
static var list_: Array = []
static var fixed_: Array = []

var room := 0
var ground := {}                           # cell -> [kind, height in steps]
var cells := {}                            # cell -> [height, shut]
var built := {}                            # cells a house stands on
var items: Array = []                      # {"i": number in the room file or -1, "was": entry, "now": entry or null}; entry = [file, x, y, z, turn, size]
var low := Vector2i(9999, 9999)
var high := Vector2i(-9999, -9999)
var first_g := {}                          # cells that were changed -> what they were
var first_c := {}
var log_: Array = []                       # one entry a step: {"g", "c", "items"} as it was before
var land: Callable                         # (x, y) -> height of the land in units, for cells without a height of their own
var why := ""                              # why the last change was not made
var touched: Array = []                    # numbers in items that look different after the last change

static func file(n: int, what: String) -> String: return ProjectSettings.globalize_path("res://").path_join("../rooms").simplify_path().path_join(what % n)
static func exists(n: int) -> bool: return FileAccess.file_exists(file(n, "out%d.json")) and FileAccess.file_exists(file(n, "room%d_cells.json"))
static func _list() -> void:
	if not list_.is_empty(): return
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://rooms/build_things.json"))
	list_ = d.things
	fixed_ = d.fixed
static func things() -> Array:               # [{"name", "file", "solid"}]
	_list()
	return list_
static func fixed(f: String) -> bool:
	_list()
	return fixed_.any(func(w): return f.contains(w))
static func solid(f: String) -> bool:
	for q in things(): if q.file == f: return q.solid
	return true
static func name_of(f: String) -> String:
	for q in things(): if q.file == f: return q.name
	return f.get_file().get_basename().replace("_", " ")
static func cell_of(q: Array) -> Vector2i: return Vector2i(floori(q[1] / 16.0), floori(q[2] / 16.0))

func read(n: int) -> void:
	room = n
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(file(n, "out%d.json")))
	for q in d.ground:
		var c := Vector2i(int(q[0]), int(q[1]))
		ground[c] = [str(q[2]), float(q[3])]
		low = low.min(c)
		high = high.max(c)
	for q in JSON.parse_string(FileAccess.get_file_as_string(file(n, "room%d_cells.json"))).cells:
		cells[Vector2i(int(q[0]), int(q[1]))] = [float(q[2]), int(q[3])]
		if q.size() > 4 and str(q[4]) == "house": built[Vector2i(int(q[0]), int(q[1]))] = true
	for i in d.items.size(): items.append({"i": i, "was": d.items[i], "now": d.items[i]})

func top(c: Vector2i) -> float:              # height of a cell in units
	if ground.has(c) and ground[c][0] != "w": return ground[c][1] * 16.0
	if cells.has(c): return cells[c][0] * 16.0
	return land.call(c.x * 16.0 + 8.0, c.y * 16.0 + 8.0) if land.is_valid() else 0.0

func changes() -> int:
	var k := 0
	for c in first_g: if first_g[c] != ground[c]: k += 1
	for c in first_c: if first_c[c] != cells[c] and not (first_g.has(c) and first_g[c] != ground[c]): k += 1
	for i in items: if i.now != i.was: k += 1
	return k

func edits() -> Dictionary:                  # what tools/build_apply.py reads
	var e := {"room": room, "ground": [], "cells": [], "items": []}
	for c in first_g: if first_g[c] != ground[c]: e.ground.append([c.x, c.y, ground[c][0], ground[c][1]])
	for c in first_c: if first_c[c] != cells[c]: e.cells.append([c.x, c.y, cells[c][0], cells[c][1]])
	for i in items: if i.now != i.was: e.items.append({"i": i.i, "was": i.was, "now": i.now})
	return e

func _begin() -> void:
	why = ""
	touched = []
	log_.append({"g": {}, "c": {}, "items": {}, "size": items.size()})
func _no(s: String) -> bool:
	why = s
	return false
func _set_ground(c: Vector2i, v: Array) -> void:
	if not log_[-1].g.has(c): log_[-1].g[c] = ground[c]
	if not first_g.has(c): first_g[c] = ground[c]
	ground[c] = v
func _set_cell(c: Vector2i, v: Array) -> void:
	if not cells.has(c): return
	if not log_[-1].c.has(c): log_[-1].c[c] = cells[c]
	if not first_c.has(c): first_c[c] = cells[c]
	cells[c] = v
func _set_item(k: int, now) -> void:
	if k < log_[-1].size and not log_[-1].items.has(k): log_[-1].items[k] = items[k].now
	items[k].now = now
	if not k in touched: touched.append(k)

func undo() -> bool:
	if log_.is_empty(): return _no("Nothing to take back")
	var l: Dictionary = log_.pop_back()
	why = ""
	touched = l.items.keys()
	for c in l.g: ground[c] = l.g[c]
	for c in l.c: cells[c] = l.c[c]
	for k in l.items: items[k].now = l.items[k]
	while items.size() > l.size:
		items.pop_back()
		touched.append(items.size())
	return true

func _ground_ok(c: Vector2i) -> bool:
	if not ground.has(c): return _no("Here the land goes on by itself")
	if not ground[c][0] in KINDS: return _no("Water and quays stay as they are")
	return true

func set_height(c: Vector2i, to: float) -> bool:      # a cell, where he walks on it and what stands on it
	if not _ground_ok(c): return false
	if built.has(c): return _no("A house stands here")
	to = clampf(to, 0.0, HIGHEST)
	var by: float = to - ground[c][1]
	if absf(by) < 0.01: return _no("")
	_begin()
	_set_ground(c, [ground[c][0], to])
	if cells.has(c): _set_cell(c, [roundf(to) if cells[c][1] == 0 else maxf(0.0, roundf(cells[c][0] + by)), cells[c][1]])
	for k in items.size():
		if items[k].now == null or cell_of(items[k].now) != c: continue
		var j: Array = items[k].now.duplicate()
		j[3] = float(j[3]) + by * 16.0
		_set_item(k, j)
	return true

func set_kind(c: Vector2i, kind: String) -> bool:
	if not _ground_ok(c): return false
	if ground[c][0] == kind: return _no("")
	_begin()
	_set_ground(c, [kind, ground[c][1]])
	return true

func set_shut(c: Vector2i, on: int) -> bool:
	if not cells.has(c): return _no("Outside of the room")
	if cells[c][1] == on: return _no("")
	_begin()
	_set_cell(c, [cells[c][0], on])
	return true

func near(at: Vector2, most := 20.0) -> int:   # number of the nearest thing, -1 = none
	var k := -1
	for i in items.size():
		var q = items[i].now
		if q == null: continue
		var d := Vector2(q[1], q[2]).distance_to(at)
		if d < most:
			most = d
			k = i
	return k

func movable(k: int) -> bool:
	if k < 0: return _no("Nothing stands here")
	if fixed(items[k].now[0]): return _no("%s belongs to the room" % name_of(items[k].now[0]))
	return true

func _open(c: Vector2i) -> void:               # where nothing solid stands any more he can walk
	if not cells.has(c): return
	for i in items: if i.now != null and solid(i.now[0]) and cell_of(i.now) == c: return
	_set_cell(c, [roundf(ground[c][1]) if ground.has(c) and ground[c][0] in KINDS else cells[c][0], 0])      # a fir counts as high as it is: he walks on the ground

func place(k: int, f: String, p: Vector2, up: float, turn: float, size: float) -> bool:      # k = -1: a new thing; else this one goes there
	var c := Vector2i((p / 16.0).floor())
	if not ground.has(c): return _no("Outside of the room")
	if built.has(c): return _no("A house stands here")
	if ground[c][0] == "w" and not f.contains("Reeds"): return _no("Not into the water")
	_begin()
	if k < 0:
		k = items.size()
		items.append({"i": -1, "was": null, "now": null})
	else:
		var old: Array = items[k].now
		_set_item(k, null)
		if solid(old[0]): _open(cell_of(old))
	_set_item(k, [f, p.x, p.y, top(c) + up, fposmod(turn, 360.0), size])
	if solid(f) and cells.has(c): _set_cell(c, [cells[c][0], 1])
	return true

func take_away(k: int) -> bool:
	if not movable(k): return false
	_begin()
	var old: Array = items[k].now
	_set_item(k, null)
	if solid(old[0]): _open(cell_of(old))
	return true
