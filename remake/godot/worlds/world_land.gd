extends "res://landscape.gd"
# The picture of an own world (world.gd): its cells become the two pictures the ground of the island is drawn from (landscape.gd), its things stand in blocks of 32 x 32 cells.  A change only touches its own cells and blocks.
# The heights are reckoned by the engine (Image.resize), not point by point in the script: a whole island takes half a second, a brush of 60 cells some milliseconds.
const World := preload("res://worlds/world.gd")
const Edit := preload("res://land_edit.gd")
const ROOM := 9000                     # the number of the one place a world is
var w: World
var edge: Image                        # cells that are flat to their edge (shader "steps")
var edge_tex: ImageTexture
const FINE_PAINT := 4                  # points of the ground picture a cell
var blocks := {}                       # block -> Node3D
var shut := {}                         # block -> {cell: height nobody gets over, or the top one may stand on}
class Tell extends "res://land_edit.gd":
	func box_of(f: String) -> AABB: return Kit.box(f) if Kit.is_house(f) else super(f)
const Kit := preload("res://worlds/house_kit.gd")
var tell := Tell.new()                 # how large a thing is, which cells it takes up

static func of_world(world: World):
	var l = load("res://worlds/world_land.gd").new()
	l.w = world
	l.info = {"res": 4, "x": 0, "y": 0, "w": world.size.x * 4, "h": world.size.y * 4, "sea": World.SEA, "rooms": {str(ROOM): [0, 0, 0]}, "plants": {"pine": [], "shrub": [], "rock": [], "reed": [], "dead": []}, "maze": [], "boxes": {str(ROOM): [0, world.size.x - 1, 0, world.size.y - 1]}}
	l.info.paint = Image.create_empty(world.size.x * FINE_PAINT, world.size.y * FINE_PAINT, false, Image.FORMAT_RGBA8)
	l.heights = Image.create_empty(world.size.x * 4, world.size.y * 4, false, Image.FORMAT_RH)
	l.edge = Image.create_empty(world.size.x, world.size.y, false, Image.FORMAT_R8)
	l._reckon(Rect2i(Vector2i.ZERO, world.size))
	return l

static var table_ := PackedColorArray()
func _reckon(r: Rect2i) -> void:       # the pictures of these cells
	var all := Rect2i(Vector2i.ZERO, w.size)
	r = r.intersection(all)
	if not r.has_area(): return
	var big := r.grow(1).intersection(all)
	var h := Image.create_from_data(big.size.x, big.size.y, false, Image.FORMAT_RF, w.part(w.high, big).to_byte_array())
	var hard := h.duplicate() as Image
	hard.resize(big.size.x * 4, big.size.y * 4, Image.INTERPOLATE_NEAREST)
	h.resize(big.size.x * 4, big.size.y * 4, Image.INTERPOLATE_BILINEAR)
	var fl := w.part_b(w.flags, big)
	var kd := w.part_b(w.kind, big)
	var n := fl.size()
	var two := PackedByteArray()           # brightness, alpha: the mask wants the alpha
	two.resize(n * 2)
	var one := PackedByteArray()
	one.resize(n)
	var col := PackedByteArray()
	col.resize(n * 4)
	for i in n:
		if fl[i] & World.LEVEL:
			two[i * 2 + 1] = 255
			one[i] = 255
		match kd[i]:
			1: col[i * 4] = 255
			2: col[i * 4 + 1] = 255
			3:
				col[i * 4 + 1] = 255
				col[i * 4 + 2] = 255
			4:
				col[i * 4] = 255
				col[i * 4 + 2] = 255
	var mask := Image.create_from_data(big.size.x, big.size.y, false, Image.FORMAT_LA8, two)
	mask.resize(big.size.x * 4, big.size.y * 4, Image.INTERPOLATE_NEAREST)
	h.blit_rect_mask(hard, mask, Rect2i(Vector2i.ZERO, big.size * 4), Vector2i.ZERO)
	h.convert(Image.FORMAT_RH)
	var from := r.position - big.position
	heights.blit_rect(h, Rect2i(from * 4, r.size * 4), r.position * 4)
	edge.blit_rect(Image.create_from_data(big.size.x, big.size.y, false, Image.FORMAT_R8, one), Rect2i(from, r.size), r.position)
	var c := Image.create_from_data(big.size.x, big.size.y, false, Image.FORMAT_RGBA8, col)
	c.resize(big.size.x * FINE_PAINT, big.size.y * FINE_PAINT, Image.INTERPOLATE_BILINEAR)      # round corners instead of saw teeth, straight borders stay on the line of the cells
	c.adjust_bcs(1.0, 2.6, 1.0)
	info.paint.blit_rect(c, Rect2i(from * FINE_PAINT, r.size * FINE_PAINT), r.position * FINE_PAINT)

func _terrace_surface(mask: Image) -> Image:
	mask.copy_from(edge)
	return heights

func build(place: Node) -> void:
	super(place)
	edge_tex = hand.steps
	tell.g = place
	tell.l = self
	tell.boxes.merge(FEET, true)
	openings = Openings.new(self)

var wait_ground := false               # the graphics chip does not have the newest pictures yet
func refresh() -> void:                # after a change: w.new_ground, w.new_blocks
	if w.new_ground.has_area():
		_reckon(w.new_ground.grow(1))
		_measure(w.new_ground.grow(1))
		wait_ground = true
		w.new_ground = Rect2i()
	for b in w.new_blocks: fill(b)
	if not w.new_blocks.is_empty() and not mouths.is_empty() or mouths_new: lay_mouths()
	if w.new_blocks.keys().any(func(b): return w.things.get(b, []).any(func(q): return Kit.is_house(q[0]))): _forget_houses()
	w.new_blocks = {}
func send() -> void:                   # whole pictures: some milliseconds for a small world, 60 for a whole island; so not more often than needed (world_editor.gd)
	if not wait_ground: return
	wait_ground = false
	common.high.update(heights)
	common.paint.update(info.paint)
	edge_tex.update(edge)
func _measure(r: Rect2i) -> void:      # lowest and highest place of the tiles, else what was raised is not drawn from every side
	var a := r.position / 16
	var b := (r.end - Vector2i.ONE) / 16
	for ty in range(maxi(0, a.y), mini(tiles.y - 1, b.y) + 1):
		for tx in range(maxi(0, a.x), mini(tiles.x - 1, b.x) + 1):
			var l := w.part(w.high, Rect2i(tx * 16, ty * 16, 16, 16).intersection(Rect2i(Vector2i.ZERO, w.size)))
			l.sort()
			var i := ty * tiles.x + tx
			lows[i] = l[0] - 40.0
			highs[i] = l[-1] + 40.0
	for k in shown:
		var n: int = FINE[k.x][1]
		if not Rect2i(k.y, k.z, n, n).intersects(Rect2i(a, b - a + Vector2i.ONE)): continue
		if shown[k] != null: pool[k.x].append(shown[k])      # laid again: a piece of deep sea had no ground at all
		shown[k] = _lay(k.x, Vector2i(k.y, k.z))

# ---- things ---------------------------------------------------------------------------------------------------------------------------------------------------------------
static var kinds_ := {"massan_square/Pine.glb": "pine", "massan_square/Shrub.glb": "shrub", "massan_stone/Boulder.glb": "rock", "swamp_things/Swamp_Reeds_16.glb": "reed", "swamp_things/Dead_Tree_1.glb": "dead"}
var forms_ := {}                       # file -> [[mesh, own place, material, from, to, shadow], ..]
func _form(f: String) -> Array:
	if forms_.has(f): return forms_[f]
	if kinds_.has(f): forms_[f] = _form_of(kinds_[f])
	else: forms_[f] = g._land_form(f).map(func(q): return [q[0], q[1], q[2], 0.0, 220.0 if q[3] else 0.0, GeometryInstance3D.SHADOW_CASTING_SETTING_ON if q[4] else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF])
	return forms_[f]
static var list_ = null
# ---- houses that can be entered (2027-01-02): worlds/houses.json, made by remake/tools/world_houses.py from the rooms of the island -------------------------------------------------------------
static var houses_ = null
# Ways in that are no house (2027-01-02): no room of the game behind them, they lead into an own room (the window of the door says which); "any" = one steps onto it, from every side
const Openings := preload("res://worlds/world_openings.gd")
const ENTRANCES := {Openings.MOUTH: {"door": [0, 0], "out": [0, 1], "up": 0, "rooms": []}, "greenmaze_things/Maze_Mouth.glb": {"door": [0, 0], "out": [0, 1], "up": 0, "rooms": []},
	"game/near/trees/Warp_Open.glb": {"door": [18.4, 18.4], "out": [0.7071, 0.7071], "up": 0, "rooms": []}, "kerker_things/Hatch_Open.glb": {"door": [0, 0], "out": [1, 0], "up": 0, "rooms": [], "any": true}}
const FEET := {"game/near/trees/Warp_Open.glb": AABB(Vector3(-22, 0, -22), Vector3(44, 150, 44)), "kerker_things/Hatch_Open.glb": AABB(Vector3(-14, 0, -14), Vector3(28, 30, 28))}      # what stands in the way: the trunk, not the crown; of the hatch only its own cell
static func houses() -> Dictionary:
	if houses_ == null:
		houses_ = JSON.parse_string(FileAccess.get_file_as_string("res://worlds/houses.json")).houses
		houses_.merge(ENTRANCES)
	return houses_
static func turned(v: Vector2, turn: float) -> Vector2:      # a point of a model in its turn, as Basis(UP, turn) lays it on the map (x, y)
	var a := deg_to_rad(turn)
	return Vector2(v.x * cos(a) + v.y * sin(a), -v.x * sin(a) + v.y * cos(a))
static func doors_of(f: String, at: Vector2, turn: float, wide: float) -> Array:      # every way in: a house he drew himself may have several
	if Kit.is_house(f): return Kit.doors(f).map(func(q): return {"at": at + q[0], "cell": World.cell_of(at.x + q[0].x, at.y + q[0].y), "out": q[1], "up": 0.0, "room": 0, "any": false, "key": q[2]})
	var dd := door_of(f, at, turn, wide)
	return [dd] if not dd.is_empty() else []
static func door_of(f: String, at: Vector2, turn: float, wide: float) -> Dictionary:      # {} = no way in; else the middle of the door, its cell, the way out, how much higher than the foot, the room behind it
	var h = houses().get(f)
	if h == null: return {}
	var p := at + turned(Vector2(h.door[0], h.door[1]) * wide, turn)
	return {"at": p, "cell": World.cell_of(p.x, p.y), "out": turned(Vector2(h.out[0], h.out[1]), turn).round(), "up": float(h.up) * wide, "room": int(h.rooms[0]) if not h.rooms.is_empty() else 0, "any": h.get("any", false)}      # room 0 = none of the game
static func list() -> Dictionary:      # worlds/things.json
	if list_ == null: list_ = JSON.parse_string(FileAccess.get_file_as_string("res://worlds/things.json"))
	return list_
func stand(q: Array) -> float: return q[3] if q.size() > 6 else maxf(under(q[1], q[2]), World.SEA - 5.0) + q[3]      # its height; in the water only its foot
func under(x: float, y: float) -> float:
	var c := World.cell_of(x, y)
	return w.level(c) if w.flag(c) & World.LEVEL else lies(x - off.x, y - off.y) + off.z
var mouths := {}                       # block -> its cave mouths
var mouths_new := false
func lay_mouths() -> void:
	mouths_new = false
	var l := []
	for b in mouths: l += mouths[b]
	openings.lay(l)
func lost_mouths() -> Array:           # whose rock is gone (world_editor.gd takes them out in the same step)
	var l := []
	for b in mouths: l += mouths[b].filter(func(q): return not Openings.stands(w, q))
	return l
func fill(b: Vector2i) -> void:
	if blocks.has(b) and is_instance_valid(blocks[b]): blocks[b].queue_free()
	blocks.erase(b)
	_shut_of(b)
	var l: Array = w.things.get(b, [])
	var m_ := l.filter(func(q): return q[0] == Openings.MOUTH)
	if mouths.has(b) or not m_.is_empty(): mouths_new = true
	mouths.erase(b)
	if not m_.is_empty():
		mouths[b] = m_
		l = l.filter(func(q): return q[0] != Openings.MOUTH)
	if l.is_empty(): return
	var node := Node3D.new()
	root.add_child(node)
	blocks[b] = node
	var by := {}
	for q in l:
		if not by.has(q[0]): by[q[0]] = []
		by[q[0]].append(Transform3D(Basis(Vector3.UP, deg_to_rad(q[4])).scaled(Vector3.ONE * q[5]), Vector3(q[1] - built.x, stand(q) - built.y, q[2] - built.z)))
	for f in by:
		for form in _form(f):
			var m := _group(form, by[f])
			root.remove_child(m)
			node.add_child(m)
const SPARE := 12                        # houses of earlier sizes that are kept for Undo: every change of a house is a new mesh, a large one has some megabytes
func _house_names() -> Dictionary:
	var l := {}
	for b in w.things: for q in w.things[b]: if Kit.is_house(q[0]): l[q[0]] = true
	return l
func _forget_houses(spare := SPARE) -> void:
	var had: Array = g.land_forms.keys().filter(func(f): return Kit.is_house(f))
	if had.size() <= spare: return
	var used := _house_names()
	had = had.filter(func(f): return not used.has(f))
	for f in had.slice(0, maxi(0, had.size() - spare)):      # the oldest first
		g.land_forms.erase(f)
		forms_.erase(f)
func taken(c: Vector2i) -> bool:       # does something high stand on this cell (a house, a rock)?
	var b := World.block_of(c)
	for y in range(-1, 2):
		for x in range(-1, 2):
			var s = shut.get(b + Vector2i(x, y))
			if s != null and s.has(c) and s[c][1] and s[c][0] >= NOBODY - 100.0: return true
	return false
func fill_all() -> void:
	_forget_houses(0)
	Kit.prepare(g, _house_names().keys().filter(func(f): return not g.land_forms.has(f)))
	for b in w.things: fill(b)
	lay_mouths()

const NOBODY := 1000.0
func _shut_of(b: Vector2i) -> void:
	shut.erase(b)
	var out := {}
	for q in w.things.get(b, []):
		var what := {"file": q[0], "x": q[1], "y": q[2], "turn": q[4], "size": q[5]}
		var deck = list().deck.get(q[0], list().step.get(q[0]))
		if deck != null:                   # he walks on it
			for c in tell.cells_under(what):
				if c != World.cell_of(q[1], q[2]) or tell.over(what, Vector2(c) * 16.0 + Vector2(8, 8)): out[c] = [stand(q) + float(deck) * q[5], false]
			continue
		if q[0] == Openings.MOUTH or not tell.solid(q[0]): continue
		var box: AABB = tell.box_of(q[0])
		var tall := box.end.y * float(q[5])
		if q[0] in preload("res://hand.gd").TOPS: tall = preload("res://hand.gd").TOPS[q[0]] * float(q[5])
		var top: float = stand(q) + (NOBODY if tall > 24.0 or ["Pine.glb", "Stumps", "Signpost"].any(func(v): return q[0].contains(v)) else tall)
		for c in tell.cells_under(what): if not out.has(c) or out[c][1] and out[c][0] < top: out[c] = [top, true]
	for q in w.things.get(b, []):          # the cell of a door stays open, at the height of the door
		for dd in doors_of(q[0], Vector2(q[1], q[2]), q[4], q[5]):
			if Kit.is_house(q[0]) and not out.has(dd.cell): continue      # the free ground before it stays as the land is
			out[dd.cell] = [stand(q) + dd.up, false]
	if not out.is_empty(): shut[b] = out
# where he can walk: [height, shut, the drawn land carries him]; a large thing may reach into the next block
func walk_at(c: Vector2i) -> Array:
	var h := w.level(c)
	if not w.inside(c): return [h + NOBODY, true, false]
	var f := w.flag(c)
	if f & World.SHUT: return [h + NOBODY, true, false]
	if not shut.is_empty():
		var b := World.block_of(c)
		var best = null
		for y in range(-1, 2):
			for x in range(-1, 2):
				var s = shut.get(b + Vector2i(x, y))
				if s != null and s.has(c) and (best == null or not s[c][1] or best[1] and s[c][0] > best[0]): best = s[c]
		if best != null and (not best[1] or not f & World.OPEN): return [best[0], best[1], false]
	if h <= World.SEA + 1.0: return [h + NOBODY, true, false]
	return [h, false, not f & World.LEVEL]

func _flyers() -> void: pass           # the gulls belong to the coast of the game's island
