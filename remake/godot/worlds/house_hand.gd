extends RefCounted
# The category "Build a house" of the editor of own worlds (2027-01-02, user: "sodass ich die Hausart einfach beliebig aufziehen kann"), handled as the tab Houses of the classic room editor (tools/modws/roomed.c):
# a kind of house is drawn out on the ground from corner to corner (A held, or A on two corners), L1 / R1 floors; A on a house = its window (size, floors, kind, move, take away);
# It is walls and roof, nothing in them comes by itself.  Door, the windows (each goes into every house) and the signs: A before a wall sets one, A again takes it away (a door: its window, where it leads), X takes away.  What a house is: house_kit.gd.
const World := preload("res://worlds/world.gd")
const Kit := preload("res://worlds/house_kit.gd")
const Look := preload("res://look.gd")
const GROUP := "Build a house"
var e                                    # world_editor.gd
var corner = null                        # its first corner, while it is drawn out
var hold := false                        # A is still down since the first corner
var carry = null                         # "Move elsewhere": this house hangs at the cursor
static var floors := 1                  # stays for the next time, also after a test
var storey := 0                          # of the window or sign in hand
var shown := ""                          # the ghost that stands there now
var spoke := false

func on() -> bool: return e.groups[e.group][1] == GROUP
func part() -> String: return Kit.PARTS.get(e.file(), "")      # "" = a kind of house is in hand
func kind() -> String: return str(Kit.read(e.file()).get("kind", "town"))
func busy() -> bool: return corner != null or carry != null
func cancel() -> bool:
	if not busy(): return false
	corner = null
	carry = null
	hold = false
	return true

# ---- where -------------------------------------------------------------------------------------------------------------------------------------------------------------------
func rect() -> Rect2i:                   # the cells of the house that is being drawn out (or carried)
	if carry != null:
		var h := Kit.read(carry[0])
		return Rect2i(e.cell - Vector2i(h.w / 2, h.d / 2), Vector2i(h.w, h.d))
	var a: Vector2i = corner if corner != null else e.cell
	var d: Vector2i = e.cell - a
	var size := Vector2i(clampi(absi(d.x) + 1, Kit.LEAST, Kit.MOST), clampi(absi(d.y) + 1, Kit.LEAST, Kit.MOST))
	return Rect2i(Vector2i(a.x if d.x >= 0 else a.x - size.x + 1, a.y if d.y >= 0 else a.y - size.y + 1), size)
func file_now() -> String:
	if carry != null: return carry[0]
	var r := rect()
	return "house/%s/%dx%dx%d/plain.glb" % [kind(), r.size.x, r.size.y, floors]
static func middle(r: Rect2i) -> Vector2: return (Vector2(r.position) + Vector2(r.size) / 2.0) * 16.0
static func cells_of(q: Array) -> Rect2i:      # the cells a house stands on
	var h := Kit.read(q[0])
	return Rect2i(Vector2i(roundi(q[1] / 16.0 - h.w / 2.0), roundi(q[2] / 16.0 - h.d / 2.0)), Vector2i(h.w, h.d))
func here() -> Array:                    # the house over the cursor, [] = none
	for q in e.w.near(e.at, 300.0): if Kit.is_house(q[0]) and not Kit.read(q[0]).is_empty() and cells_of(q).has_point(e.cell): return q
	return []
func wall() -> Array:                    # [house, wall, cell of it] the cursor stands at (before it, or on its edge)
	var mid := Vector2(e.cell) * 16.0 + Vector2(8, 8)
	var a := deg_to_rad(e.g.yaw)
	var best := []
	for q in e.w.near(e.at, 300.0):
		if not Kit.is_house(q[0]) or Kit.read(q[0]).is_empty(): continue
		var p := Kit.wall_at(Kit.read(q[0]), mid - Vector2(q[1], q[2]), Vector2(sin(a), cos(a)))
		if p.is_empty(): continue
		best = [q, p[0], p[1]]
		if cells_of(q).has_point(e.cell): break
	return best
func key(l: Array) -> String: return "%s%d.%d" % [l[1], l[2], 0 if part() == "d" else storey]
func why_not(r: Rect2i, but = null) -> String:      # "" = a house can stand here
	var w: World = e.w
	for c in [r.position, r.end - Vector2i.ONE]: if not w.inside(c): return "The world ends here"
	if r.has_point(World.cell_of(w.start.x, w.start.y)): return "Nigel begins here (menu: Start point here)"
	var mid := middle(r)
	for q in w.beings_near(mid, 260.0): if q.is != "door" and r.has_point(World.cell_of(q.x, q.y)): return "Somebody or something stands here"
	for q in w.near(mid, 520.0):
		if but != null and is_same(q, but) or q[0] in e.things.scatter or e.high_up(q[0]) or not e.land.tell.solid(q[0]): continue
		if Kit.is_house(q[0]):
			if cells_of(q).intersects(r): return "Another house stands here"
		elif Vector2(q[1], q[2]).distance_to(mid) < 480.0 and e.land.tell.cells_under({"file": q[0], "x": q[1], "y": q[2], "turn": q[4], "size": q[5]}).any(func(c): return r.has_point(c)): return "Something stands here"
	for q in w.near(mid, 520.0):
		if but == null or not is_same(q, but): for dd in e.land.doors_of(q[0], Vector2(q[1], q[2]), q[4], q[5]): if r.has_point(dd.cell): return "A door must stay free"
	return ""
func before(c: Vector2i, high: float, own := Rect2i()) -> String:      # "" = somebody can come to a door through this cell; own = the cells of the house itself where it stood until now
	var w: World = e.w
	if not w.inside(c) or w.wet(c): return "Water is before the door"
	if absf(w.level(c) - high) > 17.0: return "The ground before the door is not level"
	if not own.has_point(c) and e.land.walk_at(c)[1]: return "Nobody can stand before the door"
	return ""
func doors_free(f: String, at: Vector2, high: float, own := Rect2i()) -> String:
	for v in Kit.doors(f):
		var no := before(World.cell_of(at.x + v[0].x, at.y + v[0].y), high, own)
		if no != "": return no
	return ""

# ---- buttons -----------------------------------------------------------------------------------------------------------------------------------------------------------------
func press(what: String) -> void:
	if what == "erase": return erase()
	if carry != null: return put_down()
	if part() != "": return set_part()
	if corner != null: return draw_out()
	var q := here()
	if not q.is_empty(): return e.windows.open_house(q)
	if not e.w.inside(e.cell): return e.tell("The world ends here")
	if e.w.wet(e.cell): return e.tell("Not into the water")
	corner = e.cell
	hold = true
	Look.sound(e.get_tree(), "move")
	e._show_mark()
func erase() -> void:
	if cancel(): return e._show_mark()
	if part() == "":
		var q := here()
		if q.is_empty(): return e.tell("No house here")
		return step(func(): e._take(q))
	var l := wall()
	if l.is_empty(): return e.tell("No wall here")
	var h: Dictionary = Kit.read(l[0][0])
	if not h.parts.has(key(l)): return e.tell("Nothing is in this wall here")
	_parts(l[0], func(p): p.erase(key(l)))
func set_part() -> void:
	var l := wall()
	if l.is_empty(): return e.tell("Stand before the wall of a house you drew out")
	var h: Dictionary = Kit.read(l[0][0])
	var k := key(l)
	var was: String = h.parts.get(k, "")
	if was == part():                      # again: a door opens its window, everything else goes
		if was == "d": return e._open_being(e._door_of(l[0], k))
		return _parts(l[0], func(p): p.erase(k))
	if was == "d": return e.tell("A door is here. X takes it away")
	var no := Kit.why_not(h, l[1], l[2], int(k.get_slice(".", 1)), part())
	if no == "" and part() == "d":
		var s: Array = Kit.SIDES[l[1]]
		var p: Vector3 = s[1] * Kit.along(h, l[1], l[2]) + s[0] * (8.0 * (h.d if l[1] in ["S", "N"] else h.w) + 8.0)
		var c := World.cell_of(l[0][1] + p.x, l[0][2] + p.z)
		no = before(c, e.w.level(World.cell_of(l[0][1], l[0][2])))
		if no == "" and e.w.near(Vector2(c) * 16.0, 400.0).any(func(q): return e.land.doors_of(q[0], Vector2(q[1], q[2]), q[4], q[5]).any(func(dd): return dd.cell == c)): no = "The door of another house is here"
	if no != "": return e.tell(no)
	var what := part()
	_parts(l[0], func(p): p[k] = what)
	e._used()
	if what == "d": e.tell("A again: where it leads")
func _parts(q: Array, how: Callable) -> void:      # its doors, windows, signs
	var h: Dictionary = Kit.read(q[0]).duplicate(true)
	how.call(h.parts)
	change(q, Kit.file_of(h), Vector2(q[1], q[2]))
func draw_out() -> void:                 # the second corner
	var r := rect()
	var f := file_now()
	var no := why_not(r)
	if no != "": return e.tell(no)
	var high: float = e.w.level(corner)
	corner = null
	hold = false
	step(func():
		_ground(r, high)
		e.w.put(f, middle(r).x, middle(r).y, 0.0, 0.0, 1.0))
	e._used()
	e.tell("Now its door and windows: the next cards")
func put_down() -> void:
	var r := rect()
	var q: Array = carry
	var no := why_not(r, q)
	if no == "" and e.w.wet(e.cell): no = "Not into the water"
	if no == "": no = doors_free(q[0], middle(r), e.w.level(e.cell), cells_of(q))
	if no != "": return e.tell(no)
	carry = null
	change(q, q[0], middle(r), e.w.level(e.cell))
	e.tell("Moved")
func change(q: Array, f: String, at: Vector2, high := NAN) -> Array:      # another size, other doors, another place: one step; what stands behind its doors goes along.  -> the house as it is now
	var w: World = e.w
	var r := cells_of([f, at.x, at.y])
	if is_nan(high): high = w.level(World.cell_of(q[1], q[2]))
	step(func():
		var old := Kit.doors(q[0])
		var new := Kit.doors(f)
		var moved := []
		for i in old.size():
			var d = w.door_at(World.cell_of(q[1] + old[i][0].x, q[2] + old[i][0].y))
			if d == null: continue
			w.unbe(d)
			var to := new.filter(func(n): return n[2] == old[i][2])
			if to.is_empty(): continue
			d = d.duplicate(true)
			var c := World.cell_of(at.x + to[0][0].x, at.y + to[0][0].y)
			d.merge({"x": c.x * 16.0 + 8.0, "y": c.y * 16.0 + 8.0, "file": f}, true)
			moved.append(d)
		w.take(q)
		if f != q[0] or at != Vector2(q[1], q[2]): _ground(r, high)
		w.put(f, at.x, at.y, 0.0, 0.0, 1.0)
		for d in moved: w.be(d))
	var l := w.near(at, 0.6).filter(func(v): return v[0] == f)
	return l[0] if not l.is_empty() else []
func _ground(r: Rect2i, high: float) -> void:      # level under the house, no tree grows through it
	var where: Dictionary = e.w.box(r.position, r.end - Vector2i.ONE)
	for q in e.w.within(where): if q[0] in e.things.scatter: e.w.take(q)
	for c in where: if absf(e.w.level(c) - high) > 0.5: e.w._lift_to(c, high)
func step(what: Callable) -> void:       # one step that can be taken back
	e.w.begin()
	what.call()
	e.land.refresh()
	e._fallen()
	e.land.refresh()
	if e.w.end(): Look.sound(e.get_tree(), "select")
	e.g.crowd(e.at, true)
	e._show_mark()
func keys(k: String) -> void:            # L1 R1 L2 R2
	var by := 1 if k.begins_with("r") else -1
	if part() != "":
		if k in ["l", "r"]: storey = clampi(storey + by, 0, Kit.FLOORS - 1)
	elif carry != null: return
	elif k in ["l", "r"]: floors = clampi(floors + by, 1, Kit.FLOORS)
	if not k in ["l", "r"]: return
	Look.sound(e.get_tree(), "move")
	e._show_mark()
func take_up(q: Array) -> void:          # its window, "Move elsewhere"
	if not on() or part() != "": e.choose(e.groups.find(e.groups.filter(func(g): return g[1] == GROUP)[0]), maxi(0, Kit.KINDS.keys().find(Kit.read(q[0]).kind)))
	e.tool = e.PEN
	carry = q
	e.tell("A sets it down, B leaves it where it was")
func picked(q: Array) -> void:           # the pipette on a house
	var h: Dictionary = Kit.read(q[0])
	e.tool = e.PEN
	e.choose(e.groups.find(e.groups.filter(func(g): return g[1] == GROUP)[0]), Kit.KINDS.keys().find(h.kind))
	floors = h.h

# ---- every picture -------------------------------------------------------------------------------------------------------------------------------------------------------------
func tick(down: bool) -> void:           # A let go far enough from the first corner: that was the second one
	if not hold or down: return
	hold = false
	if corner != null and maxi(absi(e.cell.x - corner.x), absi(e.cell.y - corner.y)) >= 2: draw_out()
func ghost() -> void:                    # what hangs at the cursor: the house as large as it would become; door, window or sign in the wall
	var f := ""
	var at := Vector3.ZERO
	var turn := 0.0
	if e.tool == e.PEN and part() != "":
		var l := wall()
		if not l.is_empty():
			var h: Dictionary = Kit.read(l[0][0])
			var s: Array = Kit.SIDES[l[1]]
			var p: Vector3 = s[1] * Kit.along(h, l[1], l[2]) + s[0] * (8.0 * (h.d if l[1] in ["S", "N"] else h.w) - Kit.KINDS[h.kind]["in"] + 2.5 + 1.5 * sin(e.t * 5.0))
			f = "%s|%s" % [h.kind, part()]
			at = Vector3(l[0][1] + p.x, l[0][2] + p.z, e.land.stand(l[0]) + (Kit.KINDS[h.kind].high * storey if part() != "d" else 0.0))
			turn = s[2]
	elif busy():
		f = file_now()
		var m := middle(rect())
		at = Vector3(m.x, m.y, maxf(0.0, e.w.level(corner if corner != null else e.cell)) + 1.0)
	if f != shown or f != "" and not is_instance_valid(e.ghost):
		if is_instance_valid(e.ghost): e.ghost.queue_free()
		shown = f
		e.ghost_key = ""
		e.ghost_of = ""
		e.ghost = null
		if f != "": e.ghost = Kit.part(e.g, f.get_slice("|", 0), f.get_slice("|", 1)) if f.contains("|") else Kit.build(e.g, f, true)
		if e.ghost != null: e.g.world.add_child(e.ghost)
	if e.ghost != null: e.ghost.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(turn)), e.g._at(at.x, at.y, at.z))
func words() -> String:                  # over the lower line while it is drawn out
	if not busy(): return ""
	var h := Kit.read(file_now())
	return "%d x %d, %s" % [h.w, h.d, "1 floor" if h.h == 1 else "%d floors" % h.h]
func lines() -> Array:                   # beside the cards: [name, value, button, key]
	if part() != "": return [["Floor", "1" if part() == "d" else str(storey + 1), "L1 R1", "Q E"]]
	return [["Floors", str(floors), "L1 R1", "Q E"]]
func help() -> String:
	if part() == "d": return "Set it before a wall. Again: where it leads"
	if part() != "": return "Set it before a wall. Again: takes it away"
	return "Hold A to draw it out. A on it: change"
func a_word() -> String:
	if carry != null: return "Set down"
	if corner != null: return "Second corner"
	if part() != "":
		var l := wall()
		return "Set" if l.is_empty() or Kit.read(l[0][0]).parts.get(key(l), "") != part() else "Where to" if part() == "d" else "Take away"
	return "First corner" if here().is_empty() else "Change"
