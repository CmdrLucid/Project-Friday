extends RefCounted
# CHANGING THE THINGS OF A DUNGEON: platforms, crates, balls, switches, chests, enemies (user 2027-01-01: 'das waere auch gut, wenn ich solche Plattformen anders platzieren koennte').  The counterpart of land_edit.gd for inside rooms, same
# names, so that build_mode.gd can use either; the result is the part "inside" of the hand layer (hand.gd).  Floors and walls of a dungeon are models built before: they are not changed here.
const Hand := preload("res://hand.gd")
const NAMES := {18: "Chest", 19: "Ball", 20: "Large ball", 21: "Yellow platform", 22: "Crate", 73: "Spiked ball", 74: "Large spiked ball", 76: "Wooden platform", 84: "Square switch", 85: "Switch", 89: "Earth platform", 90: "Stone platform", 93: "Large stone platform", 113: "Small wooden platform", 114: "Dark platform"}
const NEW := [21, 76, 89, 90, 22, 73, 74, 19]
const STEP := 8.0                          # by so much a thing goes up or down
var g: Node
var first := {}
var log_: Array = []
var back_: Array = []                      # for redo, as land_edit.gd
var why := ""
var took := 0.0
var seen := {}                             # number -> {"node", "off": from its place to that of its model, "was": where it was when the room stood still, "d": the thing of the room or null}

func begin(place: Node) -> void:
	g = place
	first = Hand.all().duplicate(true)
	for d in _all():
		if d.get("node") == null or d.get("gone", false) or int(d.type) == 81: continue
		seen[int(d.i)] = {"node": d.node, "off": d.node.position - g._at(d.pos.x, d.pos.y, d.pos.z), "was": d.pos, "d": d}
	for c in g.get("chests"):
		var d: Dictionary = c.get("at", {}) if c.get("at") is Dictionary else {}
		if d.has("i") and c.get("box") is Node3D: seen[int(d.i)] = {"node": c.box, "off": c.box.position - g._at(d.pos.x, d.pos.y, d.pos.z), "was": d.pos, "d": d}
	_show()
func _all() -> Array:
	var l: Array = g.things.duplicate()
	for d in g.foes: if d.has("i"): l.append(d)
	return l
func now() -> Dictionary:                    # number -> its entry as it is to be
	var out := {}
	for t in Hand.things_of(g.number, g.data.as_made): out[int(t.i)] = t
	return out
func _show() -> void:                        # everything at the place it starts from
	var l := now()
	for i in seen:
		if not is_instance_valid(seen[i].node): continue
		seen[i].node.visible = l.has(i)
		if l.has(i): seen[i].node.position = g._at(float(l[i].x), float(l[i].y), float(l[i].z)) + seen[i].off
	for i in l:
		if seen.has(i) or i < 300: continue
		var n := model(int(l[i].type))
		if n == null: continue
		g.world.add_child(n)
		n.position = g._at(float(l[i].x), float(l[i].y), float(l[i].z))
		seen[i] = {"node": n, "off": Vector3.ZERO, "was": Vector3.ZERO, "d": null}
func model(t: int) -> Node3D:                # as dungeon.gd _add_thing sets it up
	if not g.forms.has(t): return null
	var n: Node3D = g._model(g.assets_base, {"file": g.forms[t] + ".glb"})
	if n == null: return null
	var w: Array = Hand.NEW_INSIDE.get(t, [8, 16, false])
	n.position.y = float(w[1]) if t in [21, 76, 89, 90, 93, 113, 114] else 0.0
	var h := Node3D.new()
	h.add_child(n)
	return h

static func name_of(f: String) -> String: return f
func _name(t: Dictionary) -> String:
	var k := int(t.type)
	if NAMES.has(k): return NAMES[k]
	for l in [g.fighters, g.PEOPLE, g.forms]:
		if not l.has(k): continue
		var f: String = str(l[k][0] if l[k] is Array else l[k]).get_file().get_basename().replace("_", " ")
		if f != "": return f.capitalize()
	return "Thing %d" % k
static func cell_of(x: float, y: float) -> Vector2i: return Vector2i(floori(x / 16.0), floori(y / 16.0))
func owner(_c: Vector2i) -> int: return g.number
func walk(c: Vector2i) -> Variant:
	var q = g.cells.get(c)
	return null if q == null else [q[0], q[1]]
func level(c: Vector2i) -> float:
	var q = g.cells.get(c)
	return 0.0 if q == null else maxf(q[0], -40.0)
func kind(_c: Vector2i) -> String: return ""
func things_near(at: Vector2, far: float) -> Array:
	var out := []
	var l := now()
	for i in l:
		var t: Dictionary = l[i]
		if int(t.type) == 81 or not seen.has(i) or Vector2(t.x, t.y).distance_to(at) > far + float(t.half): continue
		out.append({"file": _name(t), "i": i, "type": int(t.type), "x": float(t.x), "y": float(t.y), "z": float(t.z), "half": float(t.half), "tall": float(t.tall), "turn": 0.0, "size": 1.0, "plant": false, "put": -1, "prog": t.get("prog", []), "dir": int(t.get("dir", 0)), "speed": float(t.get("speed", 0))})
	return out
func aimed(at: Vector2, lens: Vector2) -> Dictionary:      # the thing whose picture the cursor lies on, the foremost first; else one right beside it
	var best := {}
	for q in things_near(at + lens * 60.0, 220.0):
		for k in 7:
			var z: float = q.z + q.tall * k / 6.0 - level(cell_of(at.x, at.y))
			var p := at + lens * z * 1.41
			if absf(p.x - q.x) <= q.half + 1.0 and absf(p.y - q.y) <= q.half + 1.0:
				if best.is_empty() or Vector2(q.x, q.y).dot(lens) + q.z > Vector2(best.x, best.y).dot(lens) + best.z: best = q
				break
	if not best.is_empty(): return best
	var d := 20.0
	for q in things_near(at, 20.0):
		var k := Vector2(q.x, q.y).distance_to(at)
		if k < d:
			d = k
			best = q
	return best
func way_of(q: Dictionary) -> Array:         # where its program takes it: points, to be drawn
	var p := Vector3(q.x, q.y, q.z)
	var home := p
	var out := [p]
	var dir: int = q.dir
	if q.speed <= 0.0: return out
	for c in q.prog:
		var n: float = float(c[1]) if c.size() > 1 and not c[1] is String else 0.0
		match str(c[0]):
			"MoveRelative", "MoveNoClip", "MoveTimed": p += Vector3(g.DIRS[dir].x, g.DIRS[dir].y, 0) * n
			"MoveUpRelative": p.z += n
			"MoveDownRelative": p.z -= n
			"MoveUpAbs", "MoveDownAbs", "MoveToZ": p.z = n
			"MoveUpToInit": p.z = home.z
			"TurnCW", "SetDirCW", "TurnCWImm": dir = posmod(dir + 1, 4)
			"TurnCCW", "SetDirCCW", "TurnCCWImm": dir = posmod(dir + 3, 4)
			"Turn180", "SetDir180", "SetDir180Imm": dir = posmod(dir + 2, 4)
			"TurnNE", "TurnNEImm", "SetDirNE", "SetDirNEImm": dir = 0
			"TurnSE", "TurnSEImm", "SetDirSE", "SetDirSEImm": dir = 1
			"TurnSW", "TurnSWImm", "SetDirSW", "SetDirSWImm": dir = 2
			"TurnNW", "TurnNWImm", "SetDirNW", "SetDirNWImm": dir = 3
		if p != out[-1]: out.append(p)
		if out.size() > 24: break
	return out

func _no(s: String) -> bool:
	why = s
	return false
func movable(q: Dictionary) -> bool:
	if q.is_empty(): return _no("Nothing stands here")
	if q.type in g.GATES: return _no("Doors and gates belong to the room")
	return true
func _step() -> void:
	why = ""
	log_.append(Hand.all().duplicate(true))
	back_.clear()
	if log_.size() > 300: log_.pop_front()
func _drop(i: int) -> void: Hand.all().inside = Hand.all().inside.filter(func(q): return int(q[0]) != g.number or int(q[1]) != i)
func take_away(q: Dictionary) -> bool:
	if not movable(q): return false
	_step()
	var old: Array = Hand.all().inside.filter(func(e): return int(e[0]) == g.number and int(e[1]) == q.i)
	_drop(q.i)
	if q.i < 300: Hand.all().inside.append([g.number, q.i, -1, null, null, null, -1])
	lifted = old[0] if not old.is_empty() and q.i >= 300 else [g.number, q.i, -1, q.x, q.y, q.z, -1]
	_show()
	return true
var lifted: Array = []                     # what was taken up last
func place(new_type: int, like: int, p: Vector3, same_step: bool) -> bool:      # same_step = the one lifted just before goes there; else a new one: like = made after that number, with its way
	if g.cells.is_empty() or p.x < g.box[0] - 32.0 or p.y < g.box[1] - 32.0 or p.x > g.box[2] + 32.0 or p.y > g.box[3] + 32.0: return _no("Outside of the room")
	if not same_step: _step()
	why = ""
	var at := [snappedf(p.x, 0.5), snappedf(p.y, 0.5), snappedf(p.z, 0.5)]
	if same_step:
		_drop(int(lifted[1]))
		Hand.all().inside.append([g.number, int(lifted[1]), int(lifted[2])] + at + [int(lifted[6])])
	else:
		var i := 300
		for q in Hand.all().inside: if int(q[0]) == g.number: i = maxi(i, int(q[1]) + 1)
		if like >= 300:                      # after one that was placed here: as that one was made
			for q in Hand.all().inside: if int(q[0]) == g.number and int(q[1]) == like: like = int(q[6])
		Hand.all().inside.append([g.number, i, new_type] + at + [like])
	_show()
	return true
func undo(for_good := false) -> bool:
	if log_.is_empty(): return _no("Nothing to take back")
	why = ""
	if not for_good: back_.append(Hand.all())
	Hand.data_ = log_.pop_back()
	_show()
	return true
func redo() -> bool:
	if back_.is_empty(): return _no("Nothing to do again")
	why = ""
	log_.append(Hand.all())
	Hand.data_ = back_.pop_back()
	_show()
	return true
func changed() -> bool: return not log_.is_empty() and Hand.text(Hand.all()) != Hand.text(first)

const Land := preload("res://land_edit.gd")
func save() -> void:
	Land.keep(first)
	Hand.store()
	first = Hand.all().duplicate(true)
	log_.clear()
	back_.clear()
func back_to_last() -> bool:
	var d = Land.last_kept()
	if d == null: return _no("Nothing was saved before")
	Hand.data_ = d
	Hand.store()
	first = Hand.all().duplicate(true)
	log_.clear()
	back_.clear()
	_show()
	return true
func drop_all() -> void:
	Hand.data_ = first.duplicate(true)
	log_.clear()
	back_.clear()
	_show()
func without(n: int) -> bool:
	if not Hand.all().inside.any(func(q): return int(q[0]) == n): return _no("Nothing of yours in this room")
	_step()
	Hand.all().inside = Hand.all().inside.filter(func(q): return int(q[0]) != n)
	_show()
	return true
func stand_up() -> void:                     # the room goes on: what was not touched where it was, the rest from its new place on
	var l := now()
	for i in seen:
		var s: Dictionary = seen[i]
		if s.d == null:
			s.node.queue_free()
			if l.has(i): g._add_thing(g.assets_base, l[i])
			continue
		var d: Dictionary = s.d
		if not l.has(i):
			if d.get("kind", "") == "thing":
				d.gone = true
				d.on = false
			else:                            # an enemy: it never was here
				g.foes.erase(d)
				g.slot.erase(i)
			s.node.visible = false
			continue
		var to := Vector3(l[i].x, l[i].y, l[i].z)
		if to == d.get("start", d.get("home", to)) and not d.get("gone", false) and not d.has("by_hand"):
			s.node.position = g._at(s.was.x, s.was.y, s.was.z) + s.off
			continue
		d.by_hand = true
		if d.has("gone") and d.get("kind", "") == "thing" and d.gone:
			d.gone = false
			d.on = not bool(l[i].get("hidden", false))
		for k in ["pos", "prev", "home", "start"]: if d.get(k) is Vector3: d[k] = to
		if d.has("prog"): d.prog = l[i].get("prog", d.prog)
		if d.has("pc"): d.pc = 0
		if d.has("left"): d.left = -1.0
		if d.get("dir") is int: d.dir = int(l[i].get("dir", d.dir))
		if d.get("floor") is float: d.floor = to.z
	g.data.things = l.values()
