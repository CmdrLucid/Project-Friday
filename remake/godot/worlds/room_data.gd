extends "res://worlds/world.gd"
# The data of an own room for its editor (room_editor.gd), in the shape of a world so that the editor of worlds, its cards and its windows (world_windows.gd: figures, chests) work inside too.
# An own room (world.gd "rooms", 2027-01-02): {"id", "name", "from" (the room of the game whose shell, walls and walk map it has), "pieces" (furniture: file, x, y, z, yaw, size; "orig" = the number of the piece in the room of the game it
# was copied from), "beings" (figures and chests as in a world: world.gd beings), "next_chest"}.  Undo / redo keep the whole room before each step (a room is small).
var room := {}
var g                                  # own_room.gd: the walk map (cells), the shell
var inner := Rect2i()                  # the cells inside the walls
var pending = null                     # begin(): null = no step open, "" = nothing kept yet, else the room before the step

func setup(r: Dictionary, scene, names: Array) -> void:
	room = r
	g = scene
	switches = names
	name = str(r.get("name", "Room"))
	next_id = int(r.get("next_chest", 1))
	var b: Array = scene.spec.inner
	inner = Rect2i(floori(b[0] / 16.0), floori(b[1] / 16.0), ceili((b[2] - b[0]) / 16.0), ceili((b[3] - b[1]) / 16.0))
	saved = true

func has(c: Vector2i) -> bool: return inner.has_point(c)
func inside(c: Vector2i) -> bool: return inner.has_point(c)
func level(c: Vector2i) -> float: return g._floor(c.x * 16.0 + 8.0, c.y * 16.0 + 8.0)      # the floor of the room, not what stands on it (a tall piece is 1000 high in the walk map: the lens flew up into the dark)
func wet(_c: Vector2i) -> bool: return false
func ground(_c: Vector2i) -> int: return 0
func flag(_c: Vector2i) -> int: return LEVEL
func near(_at: Vector2, _far: float) -> Array: return []      # no things of a world in a room
func within(_where: Dictionary) -> Array: return []
func write() -> bool:                  # the room goes back to the world with the journey (own_room.gd _pack)
	room.name = name
	room.next_chest = next_id
	saved = true
	return true

# ---- undo -----------------------------------------------------------------------------------------------------------------------------------------------------------------
func begin() -> void: if pending == null: pending = ""
func _keep() -> void:                  # before a change
	if pending == null or pending == "": pending = JSON.stringify(room)
func end() -> bool:
	var s = pending
	pending = null
	if s == null or s == "": return false
	log_.append(s)
	back_.clear()
	if log_.size() > STEPS: log_.pop_front()
	saved = false
	return true
func undo() -> bool:
	if log_.is_empty(): return false
	back_.append(JSON.stringify(room))
	_lay_back(log_.pop_back())
	return true
func redo() -> bool:
	if back_.is_empty(): return false
	log_.append(JSON.stringify(room))
	_lay_back(back_.pop_back())
	return true
func _lay_back(s: String) -> void:     # the same Dictionary (own_room.gd holds it), its content as it was
	var d: Dictionary = JSON.parse_string(s)
	room.clear()
	room.merge(d)
	for q in room.get("beings", []): for k in ["type", "id", "switch", "gold", "range"]: if q.has(k): q[k] = int(q[k])      # JSON knows no whole numbers
	for e in room.get("pieces", []): if e.has("orig"): e.orig = int(e.orig)
	saved = false

# ---- figures, chests ------------------------------------------------------------------------------------------------------------------------------------------------------
func _all() -> Array:
	if not room.has("beings"): room.beings = []
	return room.beings
func be(q: Dictionary) -> void:
	if not inside(cell_of(float(q.x), float(q.y))): return
	_keep()
	_all().append(q)
func unbe(q: Dictionary) -> void:
	_keep()
	_all().erase(q)
func being_at(c: Vector2i):
	for q in _all(): if cell_of(float(q.x), float(q.y)) == c: return q
	return null
func change(q: Dictionary) -> Dictionary:
	_keep()
	saved = false
	return q
func beings_near(at: Vector2, far: float) -> Array: return _all().filter(func(q): return Vector2(q.x, q.y).distance_to(at) <= far)

# ---- furniture ------------------------------------------------------------------------------------------------------------------------------------------------------------
func put_piece(e: Dictionary) -> void:
	_keep()
	if not room.has("pieces"): room.pieces = []
	room.pieces.append(e)
func take_piece(e: Dictionary) -> void:
	_keep()
	room.pieces.erase(e)
func piece_at(at: Vector2, far := 14.0):      # the nearest piece whose foot is that near, or null
	var best = null
	for e in room.get("pieces", []):
		var d := Vector2(e.x, e.y).distance_to(at)
		if d < far:
			far = d
			best = e
	return best
