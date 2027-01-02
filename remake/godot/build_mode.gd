extends CanvasLayer
# BUILD MODE (user 2027-01-01: 'gibt es einen Level-Editor, in dem ich Hoehen, kleine Anpassungen selbst machen kann?'): the land changed from inside the game, with the controller.  A click of the left stick or the menu, Options.
# The game stands still; a cursor goes over the cells of the whole land, whichever room they belong to.  Height: a cell up or down by a step.  Hills: a round soft brush that raises, lowers or levels the land.  Ground: grass, path, sand, rock.  Things: plants, fences, signposts .. lifted, copied, turned,
# put down, taken away, new ones from a window with pictures.  Ways: a cell that is shut or open.
# Every change is there at once: it goes into the hand layer over the finished land (hand.gd), nothing is built anew.  What can be done and taken back: land_edit.gd; here are only buttons and pictures.
# In a dungeon (inside_edit.gd) only its things: platforms, crates, balls, switches, chests, enemies; L1 / R1 = lower / higher, a line shows the way a platform goes.  Houses and shops: not yet.
# R3 lays the picture of the original over it (drawn from the player's own ROM by tools/orig_room.py, kept in his data folder, never in git): half, whole, off.  Start: borders of the rooms with their numbers.
# Only where the repository is (not in the package for players) and only in the landscape.
const Look := preload("res://look.gd")
const Pad := preload("res://pad.gd")
const Where := preload("res://where.gd")
const Edit := preload("res://land_edit.gd")
const Hand := preload("res://hand.gd")
const Inside := preload("res://inside_edit.gd")
const TOOLS := ["Height", "Hills", "Ground", "Things", "Ways"]
enum {HEIGHT, HILLS, GROUND, THINGS, WAYS}
const KINDS := ["g", "d", "s", "r"]        # as land_edit.gd
const KIND_NAMES := {"g": "Grass", "d": "Path", "s": "Sand", "r": "Rock", "w": "Water", "p": "Paving"}
const KIND_COLOURS := {"g": Color(0.30, 0.66, 0.22), "d": Color(0.80, 0.55, 0.32), "s": Color(0.93, 0.84, 0.58), "r": Color(0.56, 0.47, 0.37)}
const PLATE := 15.0                        # how far round the cursor shut cells are shown, in cells

var g: Node                                # the place (route.gd)
var r = null                               # what can be changed: land_edit.gd, in a dungeon inside_edit.gd
var inside := false
var at := Vector2.ZERO                     # the cursor, units of the map
var cell := Vector2i.ZERO
var here := {}                             # what is at the cursor: {"kind", "level", "walk", "thing", "room"}
var tool := 0
var kind := 0                              # Ground: the chosen one
var level := 1e9                           # Height: the height that X lays everywhere, 1e9 = none yet
var pick := 0                              # Things: number in choices
var choices: Array = []                    # Things: the files that can be placed
var choosing := false                      # Things: the window with all things is open
static var pics := {}                      # file -> picture of the thing for that window
var studio: SubViewport                    # takes these pictures
var held := {}                             # the thing in hand: {"file", "turn", "size", "up", "node", "tall", "moved": it was lifted}
var panel := -1                            # Start: the chosen row, -1 = shut
var say := ""
var say_t := 0.0
var zoom := 1.5
var z := 0.0                               # height the lens looks at, goes after the cursor
var t := 0.0
var step_t := 0.0
var stick_was := Vector2.ZERO
var by_keys := false
var shown_t := 0.0
var laying := false                        # X is down since it was pressed with Height or Ground
var mark: MeshInstance3D                   # the cursor
var face: Control

static func possible(place: Node) -> bool:
	if place.has_method("open_editor"): return not place.get_tree().root.has_meta("own_played")      # an own world has an editor of its own (worlds/), for players too, but not while it is played from the list of worlds
	if Where.exported() or not "scape" in place: return false
	if place.scape == null: return place.has_method("_add_thing") and "box" in place and place.data.has("as_made")
	return place.scape.has(place.number) and place.scape.hand != null and place.has_method("_fill_part")
func _off() -> Vector3: return Vector3.ZERO if inside else g.scape.off
func _sea(c: Vector2i) -> float: return -1e9 if inside else g.scape.hand.sea(c)
func _in(c: Vector2i) -> bool: return Rect2(g.box[0] - 32.0, g.box[1] - 32.0, g.box[2] - g.box[0] + 64.0, g.box[3] - g.box[1] + 64.0).has_point(Vector2(c) * 16.0 + Vector2(8, 8)) if inside else g.scape.hand.inside(c)
func _ground(c: Vector2i) -> float: return maxf(here.level, _sea(c))

func _ready() -> void:
	layer = 21
	process_mode = Node.PROCESS_MODE_ALWAYS
	inside = g.scape == null
	r = Inside.new() if inside else Edit.new()
	if inside: tool = THINGS
	r.begin(g)
	at = Vector2(g.pos.x + _off().x, g.pos.y + _off().y)
	cell = Vector2i((at / 16.0).floor())
	mark = _sheet_for(g.world)
	sheet = Control.new()
	sheet.set_anchors_preset(Control.PRESET_FULL_RECT)
	sheet.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sheet.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	sheet.draw.connect(_paint_sheet)
	add_child(sheet)
	face = Control.new()
	face.set_anchors_preset(Control.PRESET_FULL_RECT)
	face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	face.draw.connect(_paint)
	add_child(face)
	g.hud.visible = false
	get_tree().paused = true
	Look.sound(get_tree(), "menu_open")
	_look_at_cell()
	z = here.level

static func _sheet_for(into: Node) -> MeshInstance3D:      # also worlds/world_editor.gd
	var m := MeshInstance3D.new()
	var p := StandardMaterial3D.new()
	p.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	p.vertex_color_use_as_albedo = true
	p.vertex_color_is_srgb = true
	p.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	p.cull_mode = BaseMaterial3D.CULL_DISABLED
	p.no_depth_test = true
	p.render_priority = 2
	m.material_override = p
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	into.add_child(m)
	return m

func _spot_of(x: float, y: float, h: float) -> Vector3: return g._at(x - _off().x, y - _off().y, h - _off().z)

func _look_at_cell() -> void:                # asked only when the cursor or the land has changed
	here = {"kind": r.kind(cell), "level": r.level(cell), "walk": r.walk(cell), "thing": _aim(), "room": r.owner(cell)}
	_show_mark()

# ---- changing: land_edit.gd does it --------------------------------------------------------------------------------------------------------------------------------------------
func _done(ok: bool, s := "") -> bool:        # after every change
	if not ok:
		if r.why != "": _tell(r.why)
		return false
	_look_at_cell()
	if s != "": _tell(s)
	return true

func _undo() -> void:
	if not held.is_empty(): _let_go()          # first what he has in hand goes back
	else: _done(r.undo(), "Taken back")
func _redo() -> void:
	if not held.is_empty(): _let_go()
	_done(r.redo(), "Done again")
var b_t := -1.0                              # B is down for so long; a short press takes back, a long one does again, step by step (user 2027-01-01)
var b_again := 0.0                           # the next one comes then
func _tend_back(dt: float) -> void:
	if b_t < 0.0: return
	if not (_down(JOY_BUTTON_B, KEY_Z) or Input.is_key_pressed(KEY_BACKSPACE)):
		if b_again == 0.0: _undo()
		b_t = -1.0
		return
	b_t += dt
	if b_t < 0.45 or b_t < b_again: return
	b_again = b_t + 0.45
	_redo()

func _raise(ok: bool) -> void:
	if _done(ok): level = here.level

# ---- things -------------------------------------------------------------------------------------------------------------------------------------------------------------
func _spot() -> Vector2:                     # where the thing in hand would stand: all that is solid in the middle of a cell, flowers and the like on a fourth of it
	return Vector2(cell) * 16.0 + Vector2(8, 8) if Hand.PLANTS.values().has(held.file) or r.solid(held.file) else (at / 4.0).round() * 4.0      # what shuts its cell stands in the middle of it, else he would walk into one half and hang at the other

func _aim() -> Dictionary:
	var a := deg_to_rad(g.yaw)
	return r.aimed(at, Vector2(sin(a), cos(a)))

func _take_hand(file: String, turn: float, size: float, up: float, moved: bool) -> bool:
	_empty_hand()
	var m: Node3D = g._model(g.assets_base, {"file": file})
	if m == null:
		_tell("This model is missing")
		return false
	g.world.add_child(m)
	m.transform = Transform3D(Basis().scaled(Vector3.ONE * size), Vector3.ZERO)
	var box := []
	_box_of(m, Transform3D(Basis().scaled(Vector3.ONE * size), Vector3.ZERO), box)
	held = {"file": file, "turn": turn, "size": size, "up": up, "node": m, "moved": moved, "tall": 16.0 if box.is_empty() else maxf(0.0, box[0].end.y)}
	return true

func _empty_hand() -> void:
	if not held.is_empty(): held.node.queue_free()
	held = {}
func _take_inside(q: Dictionary, moved: bool) -> bool:      # in a dungeon: it keeps its height, not the one over the floor
	_empty_hand()
	var m: Node3D = r.model(q.type)
	if m == null and q.get("i", -1) >= 0 and r.seen.has(q.i): m = r.seen[q.i].node.duplicate()
	if m == null:
		_tell("This model is missing")
		return false
	g.world.add_child(m)
	m.visible = true
	held = {"file": q.file, "type": q.type, "like": q.get("i", -1), "turn": 0.0, "size": 1.0, "up": 0.0, "high": q.z, "node": m, "moved": moved, "tall": q.tall, "half": q.half, "at": Vector2(q.x, q.y), "from": at}
	return true
func _inside_spot() -> Vector3:              # it goes as far as the cursor does, in quarters of a cell
	var p: Vector2 = held.at + ((at - held.from) / 4.0).round() * 4.0
	return Vector3(p.x, p.y, held.high)

func _let_go() -> void:                      # a thing that was lifted goes back to where it was
	var moved: bool = held.moved
	_empty_hand()
	if moved: _done(r.undo(true))

func _lift() -> void:
	var q: Dictionary = _aim()
	if not r.movable(q): return _tell(r.why)
	if inside:
		if _take_inside(q, true): _done(r.take_away(q))
		return Look.sound(get_tree(), "select")
	var over: float = q.z - r.level(Edit.cell_of(q.x, q.y))
	if not _take_hand(q.file, q.turn, q.size, over, true): return
	_done(r.take_away(q))
	Look.sound(get_tree(), "select")

func _put() -> void:
	var b := held
	if inside:
		if not _done(r.place(b.type, b.like, _inside_spot(), b.moved)): return
		if b.moved: _empty_hand()
		return Look.sound(get_tree(), "select")
	if not _done(r.place(b.file, _spot(), b.up, b.turn, b.size, b.tall, b.moved)): return
	if b.moved: _empty_hand()                 # a new one stays in hand, for the next of its kind
	Look.sound(get_tree(), "select")

func _delete() -> void:
	if not held.is_empty():
		var what: String = r.name_of(held.file)
		var moved: bool = held.moved
		_empty_hand()                         # it was taken out of the land when it was lifted
		if moved: _tell("%s taken away" % what)
		return
	var q: Dictionary = _aim()
	_done(r.take_away(q), "" if q.is_empty() else "%s taken away" % r.name_of(q.file))

func _copy() -> void:                         # the pipette (user 2027-01-01): one more of what stands at the cursor, as large, turned and high as it
	var q: Dictionary = _aim()
	if not r.movable(q): return _tell(r.why)
	if not held.is_empty(): _let_go()
	if inside:
		if _take_inside(q, false): _tell("%s copied" % q.file)
		return Look.sound(get_tree(), "select")
	if not _take_hand(q.file, q.turn, q.size, q.z - r.level(Edit.cell_of(q.x, q.y)), false): return
	if not q.file in choices: choices.append(q.file)
	pick = choices.find(q.file)
	_tell("%s copied" % Edit.name_of(q.file))
	Look.sound(get_tree(), "select")

func _stand(m: Node3D, q: Array) -> void:
	m.position = _spot_of(q[1], q[2], q[3])
	m.rotation_degrees.y = float(q[4])
	m.scale = Vector3.ONE * float(q[5])

# ---- the window with all things, each with its picture ------------------------------------------------------------------------------------------------------------------
const WIDE := 7                              # things in a row
const ROWS := 4                              # rows that are seen
func _open_choice() -> void:
	if not held.is_empty(): _let_go()
	if choices.is_empty():                    # the list, then what else stands round here
		choices = Edit.things().map(func(q): return q.file) if not inside else Inside.NEW.filter(func(k): return g.forms.has(k)).map(func(k): return g.forms[k] + ".glb")
	if not inside: for q in r.things_near(at, 300.0): if not q.file in choices and not Edit.fixed(q.file): choices.append(q.file)
	choosing = true
	step_t = 0.3
	stick_was = _dir()
	Look.sound(get_tree(), "menu_open")
	if studio == null or choices.any(func(f): return not pics.has(f)): _take_pictures()
func _in_choice(k: String) -> void:
	match k:
		"x":
			choosing = false
			if inside:
				var kd: int = Inside.NEW.filter(func(v): return g.forms.has(v))[pick]
				_take_inside({"file": Inside.NAMES[kd], "type": kd, "x": at.x, "y": at.y, "z": here.level + (16.0 if kd in [21, 76, 89, 90] else 0.0), "tall": float(Hand.NEW_INSIDE[kd][1]), "half": float(Hand.NEW_INSIDE[kd][0])}, false)
			else: _take_hand(choices[pick], 0.0, 1.0, 0.0, false)
			Look.sound(get_tree(), "select")
		"b", "y", "a", "start":
			choosing = false
			Look.sound(get_tree(), "move")
func _choose(w: Vector2) -> void:
	var to := pick + int(w.x) + int(w.y) * WIDE
	if w.y > 0 and to >= choices.size() and pick / WIDE < (choices.size() - 1) / WIDE: to = choices.size() - 1
	if to < 0 or to >= choices.size(): return
	pick = to
	Look.sound(get_tree(), "move")

static func _box_of(m: Node, to: Transform3D, box: Array) -> void:
	if m is VisualInstance3D:
		var b: AABB = to * m.get_aabb()
		if box.is_empty(): box.append(b)
		else: box[0] = box[0].merge(b)
	for c in m.get_children(): _box_of(c, to * c.transform if c is Node3D else to, box)

static func _studio_for(into: Node) -> SubViewport:      # where the pictures of things are taken; also worlds/world_editor.gd
	var studio_ := SubViewport.new()
	studio_.size = Vector2i(224, 176)
	studio_.own_world_3d = true
	studio_.transparent_bg = true
	studio_.msaa_3d = Viewport.MSAA_4X
	studio_.render_target_update_mode = SubViewport.UPDATE_DISABLED
	into.add_child(studio_)
	var e := WorldEnvironment.new()
	e.environment = Environment.new()
	e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.environment.ambient_light_color = Color(0.80, 0.85, 1.0)
	e.environment.ambient_light_energy = 0.75
	studio_.add_child(e)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, 10, 0)
	sun.light_energy = 1.2
	studio_.add_child(sun)
	var lens := Camera3D.new()
	lens.name = "Lens"
	lens.projection = Camera3D.PROJECTION_ORTHOGONAL
	studio_.add_child(lens)
	lens.current = true
	return studio_
static func _portrait(studio_: SubViewport, m: Node3D) -> Texture2D:      # null = nothing to be seen, or the studio is gone
	studio_.add_child(m)
	var box := []
	_box_of(m, m.transform, box)
	if box.is_empty(): return null
	var lens: Camera3D = studio_.get_node("Lens")
	var b: AABB = box[0]
	lens.basis = Basis.from_euler(Vector3(deg_to_rad(-30), deg_to_rad(45), 0))
	lens.position = b.get_center() + lens.basis.z * (b.size.length() + 2.0)
	lens.far = b.size.length() * 3.0 + 10.0
	var half := Vector2.ZERO
	for i in 8:
		var p := lens.basis.inverse() * (b.get_endpoint(i) - b.get_center())
		half = half.max(Vector2(absf(p.x), absf(p.y)))
	lens.size = 2.1 * maxf(half.y, half.x * 176.0 / 224.0)
	studio_.render_target_update_mode = SubViewport.UPDATE_ONCE
	await RenderingServer.frame_post_draw
	return ImageTexture.create_from_image(studio_.get_texture().get_image()) if is_instance_valid(studio_) and studio_.is_inside_tree() else null
func _take_pictures() -> void:               # one a picture of the game, seen as in the game; kept until it is left
	if studio != null: studio.queue_free()
	studio = _studio_for(self)
	var own := studio
	for f in choices:
		if pics.has(f): continue
		var m: Node3D = g._model(g.assets_base, {"file": f})
		if m == null: continue
		var pic = await _portrait(own, m)
		if not is_inside_tree() or own != studio: return
		if pic != null: pics[f] = pic
		m.queue_free()
		await get_tree().process_frame
		if not is_inside_tree() or own != studio: return

func _paint_choice() -> void:
	var size := face.size
	var w := Vector2(154, 128)
	var rows := mini(ROWS, (choices.size() - 1) / WIDE + 1)
	var box := Rect2(size.x / 2.0 - w.x * WIDE / 2.0 - 20.0, 146.0, w.x * WIDE + 40.0, rows * w.y + 30.0)
	Look.window(face, box, 2.0, true, true)
	var top := clampi(pick / WIDE - ROWS + 1, 0, maxi(0, (choices.size() - 1) / WIDE + 1 - ROWS))
	if pick / WIDE >= ROWS - 1 and pick / WIDE < (choices.size() - 1) / WIDE: top += 1
	for i in range(top * WIDE, mini(choices.size(), (top + rows) * WIDE)):
		var p := box.position + Vector2(20, 15) + Vector2(i % WIDE, i / WIDE - top) * w
		var b := StyleBoxFlat.new()
		b.bg_color = Color(0.55, 0.40, 0.95, 0.55) if i == pick else Color(1, 1, 1, 0.05)
		b.border_color = GOLD
		b.set_border_width_all(3 if i == pick else 0)
		b.set_corner_radius_all(10)
		face.draw_style_box(b, Rect2(p + Vector2(3, 3), w - Vector2(6, 6)))
		if pics.has(choices[i]): face.draw_texture_rect(pics[choices[i]], Rect2(p + Vector2(7, 9), Vector2(140, 110)), false)

# ---- cursor ----------------------------------------------------------------------------------------------------------------------------------------------------------
func _quad(s: SurfaceTool, p: Array, col: Color) -> void:
	for k in [0, 1, 2, 0, 2, 3]:
		s.set_color(col)
		s.add_vertex(p[k])
func _plate(s: SurfaceTool, c: Vector2i, h: float, col: Color, rim := 0.0) -> void:
	var x := c.x * 16.0
	var y := c.y * 16.0
	_quad(s, [_spot_of(x + rim, y + rim, h), _spot_of(x + 16.0 - rim, y + rim, h), _spot_of(x + 16.0 - rim, y + 16.0 - rim, h), _spot_of(x + rim, y + 16.0 - rim, h)], col)
func _frame(s: SurfaceTool, c: Vector2i, h: float, col: Color, wide := 1.2) -> void:
	var x := c.x * 16.0
	var y := c.y * 16.0
	for e in [[x, y, x + 16.0, y + wide], [x, y + 16.0 - wide, x + 16.0, y + 16.0], [x, y, x + wide, y + 16.0], [x + 16.0 - wide, y, x + 16.0, y + 16.0]]:
		_quad(s, [_spot_of(e[0], e[1], h), _spot_of(e[2], e[1], h), _spot_of(e[2], e[3], h), _spot_of(e[0], e[3], h)], col)

func _show_mark() -> void:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	if tool == WAYS:                              # red = ground beside ways he cannot step on
		for y in range(-PLATE, PLATE + 1):
			for x in range(-PLATE, PLATE + 1):
				var c := cell + Vector2i(x, y)
				if not _in(c): continue
				var w = r.walk(c)
				if (w == null or w[1]) and g.scape.hand.middle(c) > g.scape.hand.sea(c): _plate(s, c, maxf(g.scape.hand.middle(c), g.scape.hand.sea(c)) + 1.0, Color(0.95, 0.12, 0.10, 0.36), 0.8)
	if tool == HILLS:                          # the rim of the brush, lying on the land
		var was := Vector3.INF
		for i in 65:
			var p := at + Vector2.from_angle(i * TAU / 64.0) * brush * 16.0
			if brush < 1.5: break                # one cell: the cursor says it
			var c := Edit.cell_of(p.x, p.y)
			var v := _spot_of(p.x, p.y, (maxf(g.scape.lies(p.x - g.scape.off.x, p.y - g.scape.off.y) + g.scape.off.z, g.scape.hand.sea(c)) if g.scape.hand.inside(c) else here.level) + 2.0)
			if was != Vector3.INF: for w in [[3.2, Color(0.15, 0.05, 0.35, 0.9)], [1.6, Color(1.0, 0.86, 0.30)]]: _quad(s, [was + Vector3(0, w[0], 0), v + Vector3(0, w[0], 0), v, was], w[1])
			was = v
	if tool == THINGS and held.is_empty() and not here.thing.is_empty():      # round the foot of what is meant
		var q: Dictionary = here.thing
		var b: AABB = AABB(Vector3(-7, 0, -7), Vector3(14, 1, 14)) if q.plant else AABB(Vector3(-q.half, 0, -q.half), Vector3(q.half, 1, q.half) * 2.0) if inside else r.box_of(q.file).grow(1.0)
		var was := Vector3.INF
		for p in [Vector2(b.position.x, b.position.z), Vector2(b.end.x, b.position.z), Vector2(b.end.x, b.end.z), Vector2(b.position.x, b.end.z), Vector2(b.position.x, b.position.z)]:
			var w: Vector2 = Vector2(q.x, q.y) + (p * q.size).rotated(-deg_to_rad(q.turn))
			var v := _spot_of(w.x, w.y, q.z + 2.0 + (q.tall if inside else 0.0))
			if was != Vector3.INF: for e in [[3.0, Color(0.05, 0.15, 0.30, 0.9)], [1.6, Color(0.55, 0.90, 1.0) if (not q.type in g.GATES if inside else not Edit.fixed(q.file)) else Color(1.0, 0.45, 0.35)]]: _quad(s, [was + Vector3(0, e[0], 0), v + Vector3(0, e[0], 0), v, was], e[1])
			was = v
		if inside: _path(s, r.way_of(q), q.tall)
	if inside and not held.is_empty():         # a plumb line down to the floor, and its way from here
		var p := _inside_spot()
		for e in [Vector3(0.8, 0, 0), Vector3(0, 0, 0.8)]: _quad(s, [_spot_of(p.x, p.y, here.level) - e, _spot_of(p.x, p.y, here.level) + e, _spot_of(p.x, p.y, p.z) + e, _spot_of(p.x, p.y, p.z) - e], Color(1.0, 0.86, 0.30, 0.9))
		if held.like >= 0:
			var l: Dictionary = r.now()
			var src: Dictionary = l.get(held.like, {})
			if src.is_empty(): for t_ in g.data.as_made: if int(t_.i) == held.like: src = t_
			if not src.is_empty():
				var m: Dictionary = Hand._moved(src, p.x, p.y, p.z)
				_path(s, r.way_of({"x": p.x, "y": p.y, "z": p.z, "dir": int(m.get("dir", 0)), "speed": float(m.get("speed", 0)), "prog": m.get("prog", [])}), held.tall)
	if borders and not inside: _show_borders(s)
	var h: float = _ground(cell)
	_frame(s, cell, h + 1.2, Color(0.15, 0.05, 0.35, 0.95), 2.6)
	_frame(s, cell, h + 1.3, Color(1.0, 0.86, 0.30, 1.0), 1.5)
	mark.mesh = s.commit()

func _path(s: SurfaceTool, l: Array, tall: float) -> void:
	for i in range(1, l.size()):
		var a := _spot_of(l[i - 1].x, l[i - 1].y, l[i - 1].z + tall)
		var b := _spot_of(l[i].x, l[i].y, l[i].z + tall)
		var side := Vector3(0.9, 0, -0.9) if absf(a.y - b.y) > 0.1 else Vector3(0, 1.1, 0)
		_quad(s, [a - side, b - side, b + side, a + side], Color(0.55, 0.90, 1.0, 0.95))

# ---- borders of the rooms -------------------------------------------------------------------------------------------------------------------------------------------------
var borders := false
var owners := {}                             # cell -> its room, asked once
var names := {}                              # room -> [sum of its places, how many] round the cursor: where its number is written
const ROUND_BY := 26
func _owner(c: Vector2i) -> int:
	if not owners.has(c): owners[c] = r.owner(c)
	return owners[c]
func _show_borders(s: SurfaceTool) -> void:
	names = {}
	for y in range(-ROUND_BY, ROUND_BY + 1):
		for x in range(-ROUND_BY, ROUND_BY + 1):
			var c := cell + Vector2i(x, y)
			if absi(x) + absi(y) > ROUND_BY + 8 or not _in(c): continue
			var n := _owner(c)
			if not names.has(n): names[n] = [Vector2.ZERO, 0]
			names[n][0] += Vector2(c)
			names[n][1] += 1
			for w in [Vector2i(1, 0), Vector2i(0, 1)]:
				if not _in(c + w) or _owner(c + w) == n: continue
				var h: float = maxf(maxf(g.scape.hand.middle(c), g.scape.hand.middle(c + w)), _sea(c)) + 1.5
				var a := Vector2(c + w) * 16.0
				var b := a + (Vector2(0, 16) if w.x == 1 else Vector2(16, 0))
				var t_ := Vector2(1.3, 0) if w.x == 1 else Vector2(0, 1.3)
				_quad(s, [_spot_of(a.x - t_.x, a.y - t_.y, h), _spot_of(b.x - t_.x, b.y - t_.y, h), _spot_of(b.x + t_.x, b.y + t_.y, h), _spot_of(a.x + t_.x, a.y + t_.y, h)], Color(1.0, 0.35, 0.85, 0.95))

# ---- the picture of the original -----------------------------------------------------------------------------------------------------------------------------------------
var orig := 0                                # 0 off, 1 half, 2 whole
var sheet: Control
static var originals := {}                   # room -> its picture, null = being drawn
var drawing := {}                            # room -> the process that draws it
func _scale_now() -> float: return 0.70711 * face.size.y / (g.cam.size * 16.0)      # pixels of the screen for a pixel of the original
func _on_screen(x: float, y: float, h: float) -> Vector2:      # a place of the map, seen from the side of the original
	var d := Vector3(x - at.x, y - at.y, h - z)
	return face.size / 2.0 + Vector2(d.x - d.y, (d.x + d.y) / 2.0 - d.z) * _scale_now()
func _original(n: int) -> Texture2D:
	var f := Where.data().path_join("originals/%d.png" % n)
	if originals.get(n) == null and not drawing.has(n):
		if FileAccess.file_exists(f): originals[n] = ImageTexture.create_from_image(Image.load_from_file(f))
		else: drawing[n] = OS.create_process("env", ["-u", "LD_LIBRARY_PATH", "-u", "LD_PRELOAD", "python3", "-B", ProjectSettings.globalize_path("res://").path_join("../tools/orig_room.py").simplify_path(), str(n)])
	if drawing.has(n) and not OS.is_process_running(drawing[n]):
		drawing.erase(n)
		if FileAccess.file_exists(f): originals[n] = ImageTexture.create_from_image(Image.load_from_file(f))
		else:
			_tell("No picture of the original for room %d" % n)
			orig = 0
	return originals.get(n)
func _paint_sheet() -> void:
	if orig == 0: return
	var n: int = here.room
	var t_ := _original(n)
	if t_ == null: return
	var o := Vector3.ZERO if inside else Vector3(g.scape.info.rooms[str(n)][0], g.scape.info.rooms[str(n)][1], g.scape.info.rooms[str(n)][2])
	var zero := _on_screen(o.x, o.y, o.z)
	var k := _scale_now()
	sheet.draw_texture_rect(t_, Rect2(zero - Vector2(1184.0, 192.0) * k, t_.get_size() * k), false, Color(1, 1, 1, 0.55 if orig == 1 else 1.0))
func _turn_original() -> void:
	orig = (orig + 1) % 3
	if orig > 0: g.yaw = 45.0                  # only from there do the two fit
	_tell(["Without the original", "The original, half", "The original"][orig])

# ---- every picture -------------------------------------------------------------------------------------------------------------------------------------------------------
func _process(dt: float) -> void:
	t += dt
	say_t = maxf(0.0, say_t - dt)
	if choosing:
		var w := _dir()
		if _again(w, dt, 0.11): _choose(w)
	elif panel < 0:
		_move(dt)
		_tend_back(dt)
	if not choosing:
		var rx := Pad.axis(JOY_AXIS_RIGHT_X)
		var ry := Pad.axis(JOY_AXIS_RIGHT_Y)
		if absf(rx) > 0.15 and orig == 0: g.yaw -= rx * 120.0 * g.cam_speed * dt
		if absf(ry) > 0.15: zoom = clampf(zoom * (1.0 + ry * 1.2 * dt), 0.8, 2.5)
	shown_t += dt
	if shown_t > 0.15 or not laying:           # while he draws the ground follows some times a second
		if not inside: g.scape.hand.show()
		shown_t = 0.0
	z = lerpf(z, _ground(cell), clampf(dt * 6.0, 0.0, 1.0))
	_look()
	if not held.is_empty():
		var p := _spot() if not inside else Vector2.ZERO
		if inside:
			var q := _inside_spot()
			held.node.position = _spot_of(q.x, q.y, q.z + 0.6 * sin(t * 5.0))
			if Engine.get_process_frames() % 3 == 0: _show_mark()
		else: _stand(held.node, [held.file, p.x, p.y, _ground(cell) + held.up + 3.0 + 1.5 * sin(t * 5.0), held.turn, held.size])
	sheet.queue_redraw()
	face.queue_redraw()
	_follow_plan()

func _look() -> void:                        # the lens of the original, on the cursor
	var cam: Camera3D = g.cam
	var off := _off()
	g.target = Vector3(at.x - off.x - g.ORIGIN.x, z - off.z + g.FLOOR, at.y - off.y - g.ORIGIN.y) / g.CELL
	var b := Basis.from_euler(Vector3(deg_to_rad(g.OLD_PITCH), deg_to_rad(g.yaw), 0))
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = g.OLD_HIGH * zoom
	cam.transform = Transform3D(b, g.target + b * Vector3(0, 0, g.OLD_BACK + 8.6 * maxf(0.0, zoom - 1.0)))
	if g.dof: g.dof.dof_blur_far_enabled = false
	if not inside: g.scape.follow(Vector3(at.x - off.x, at.y - off.y, z - off.z), Vector3(cam.position.x * 16.0 + g.ORIGIN.x, cam.position.z * 16.0 + g.ORIGIN.y, cam.position.y * 16.0 - g.FLOOR))

func _move(dt: float) -> void:
	var s := Vector2(Pad.axis(JOY_AXIS_LEFT_X), Pad.axis(JOY_AXIS_LEFT_Y))
	s += Vector2(int(Input.is_key_pressed(KEY_D)) - int(Input.is_key_pressed(KEY_A)), int(Input.is_key_pressed(KEY_S)) - int(Input.is_key_pressed(KEY_W)))
	var a := deg_to_rad(g.yaw)
	if s.length() > 0.25:
		var v := Vector2(cos(a), -sin(a)) * s.x - Vector2(-sin(a), -cos(a)) * s.y
		_go(at + v.limit_length(1.0) * 130.0 * dt)
	var w := _dir()                            # d-pad: cell by cell, along the lines of the room as in the original: up = up and to the right
	if _again(w, dt, 0.09): _step(Vector2(w.x - w.y, w.x + w.y))
	if not _down(JOY_BUTTON_X, KEY_ENTER): laying = false
	if laying: _hold()
	if heave != "":                            # it grows as long as the button is held
		if not _down({"y": JOY_BUTTON_Y, "a": JOY_BUTTON_A, "x": JOY_BUTTON_X}[heave], {"y": KEY_R, "a": KEY_F, "x": KEY_ENTER}[heave]): heave = ""
		else:
			heave_t -= dt
			if heave_t <= 0.0:
				heave_t = 0.14
				_heave(true)

func _dir() -> Vector2:
	if _down(JOY_BUTTON_DPAD_UP, KEY_UP): return Vector2(0, -1)
	if _down(JOY_BUTTON_DPAD_DOWN, KEY_DOWN): return Vector2(0, 1)
	if _down(JOY_BUTTON_DPAD_RIGHT, KEY_RIGHT): return Vector2(1, 0)
	if _down(JOY_BUTTON_DPAD_LEFT, KEY_LEFT): return Vector2(-1, 0)
	if not choosing: return Vector2.ZERO
	var s := Vector2(Pad.axis(JOY_AXIS_LEFT_X), Pad.axis(JOY_AXIS_LEFT_Y))      # in the window of the things the stick steps too
	if s.length() < 0.5: return Vector2.ZERO
	return Vector2(signf(s.x), 0) if absf(s.x) > absf(s.y) else Vector2(0, signf(s.y))
func _again(w: Vector2, dt: float, every: float) -> bool:      # a step now?  At once, and again and again while it is held
	var go := w != Vector2.ZERO and (w != stick_was or step_t <= 0.0)
	if w == Vector2.ZERO: step_t = 0.0
	elif go: step_t = 0.28 if w != stick_was else every
	step_t -= dt
	stick_was = w
	return go

func _down(b: int, k: int) -> bool: return Pad.pressed(b) or Input.is_key_pressed(k)
func _step(w: Vector2) -> void:
	var a := deg_to_rad(g.yaw)
	var v := Vector2(cos(a), -sin(a)) * w.x - Vector2(-sin(a), -cos(a)) * w.y
	var d := Vector2(signf(v.x), 0) if absf(v.x) > absf(v.y) else Vector2(0, signf(v.y))
	_go((Vector2(cell) + Vector2(0.5, 0.5) + d) * 16.0)

func _go(to: Vector2) -> void:
	var c := Vector2i((to / 16.0).floor())
	if not _in(c): return
	at = to
	if c == cell:
		if tool == THINGS:
			here.thing = _aim()
			_show_mark()
		elif tool == HILLS: _show_mark()
		return
	cell = c
	_look_at_cell()

func _hold() -> void:                        # X is down: lays height or ground wherever the cursor goes
	match tool:
		HEIGHT: if level < 1e8 and absf(here.level - level) > 0.5: _done(r.set_height(cell, level))
		GROUND: if here.kind != KINDS[kind]: _done(r.set_kind(cell, KINDS[kind]))

# ---- hands ---------------------------------------------------------------------------------------------------------------------------------------------------------------
func _input(ev: InputEvent) -> void:
	var k := ""
	if ev is InputEventKey or ev is InputEventJoypadButton: by_keys = ev is InputEventKey
	if ev is InputEventJoypadButton and Pad.mine(ev) and ev.pressed:
		k = {JOY_BUTTON_X: "x", JOY_BUTTON_Y: "y", JOY_BUTTON_A: "a", JOY_BUTTON_B: "b", JOY_BUTTON_START: "start", JOY_BUTTON_LEFT_SHOULDER: "l", JOY_BUTTON_RIGHT_SHOULDER: "r", JOY_BUTTON_BACK: "take", JOY_BUTTON_LEFT_STICK: "stick", JOY_BUTTON_RIGHT_STICK: "original",
			JOY_BUTTON_DPAD_UP: "up", JOY_BUTTON_DPAD_DOWN: "down"}.get(ev.button_index, "")
	elif ev is InputEventJoypadMotion and Pad.mine(ev) and ev.axis in [JOY_AXIS_TRIGGER_LEFT, JOY_AXIS_TRIGGER_RIGHT]:
		var side: int = 0 if ev.axis == JOY_AXIS_TRIGGER_LEFT else 1
		if ev.axis_value > 0.6 and not pulled[side]: k = ["turn-", "turn+"][side]
		if ev.axis_value > 0.6 or ev.axis_value < 0.3: pulled[side] = ev.axis_value > 0.6
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		k = {KEY_ENTER: "x", KEY_R: "y", KEY_F: "a", KEY_Z: "b", KEY_BACKSPACE: "b", KEY_Y: "redo", KEY_ESCAPE: "start", KEY_Q: "l", KEY_E: "r", KEY_T: "take", KEY_O: "original", KEY_1: "turn-", KEY_2: "turn+", KEY_UP: "up", KEY_DOWN: "down"}.get(ev.keycode, "")
	get_viewport().set_input_as_handled()
	press(k)
var pulled := [false, false]

func press(k: String) -> void:
	if k == "" or is_queued_for_deletion(): return
	if k == "stick":                         # the click that opened it: what was done stays, out again
		if panel < 0 and not choosing: return _leave(true)
		k = "start"
	if k == "original": return _turn_original()
	if panel >= 0: return _in_panel(k)
	if choosing: return _in_choice(k)
	match k:
		"start":
			if not held.is_empty(): _let_go()
			panel = 0
			Look.sound(get_tree(), "select")
		"b":
			if not held.is_empty(): _undo()
			else:
				b_t = 0.0
				b_again = 0.0
		"redo": _redo()
		"l", "r" when inside:                    # the thing in hand, or the one at the cursor, lower or higher
			if held.is_empty():
				_lift()
				if held.is_empty(): return
			held.high += Inside.STEP * (1.0 if k == "r" else -1.0)
			_show_mark()
		"l", "r":
			if not held.is_empty(): _let_go()
			tool = posmod(tool + (1 if k == "r" else -1), TOOLS.size())
			hill_to = INF
			Look.sound(get_tree(), "move")
			_show_mark()
		"up", "down": pass                       # the cursor, _move
		_:
			if k == "x": laying = tool in [HEIGHT, GROUND]
			match tool:
				HEIGHT: _height(k)
				HILLS: _hills(k)
				GROUND: _kind(k)
				THINGS: _things(k)
				WAYS: if k == "x": _done(r.set_shut(cell, here.walk != null and not here.walk[1]))

func _height(k: String) -> void:
	match k:
		"y": _raise(r.up(cell))
		"a": _raise(r.down(cell))
		"take":
			level = here.level
			_tell("X lays this height")
		"x":
			if level > 1e8: _tell("First raise, lower or pick a height")
			else: _done(r.set_height(cell, level))

var brush := 5.0                            # Hills: cells from the middle to the rim
var hill_to := INF                          # Hills: the height X levels to, INF = that of the way beside it
var heave := ""                             # Hills: the button that is held
var heave_t := 0.0
func _hills(k: String) -> void:
	match k:
		"y", "a", "x":
			heave = k
			heave_t = 0.30
			_heave(false)
		"take":
			hill_to = g.scape.hand.middle(cell)
			_tell("X levels to this height")
		"turn-", "turn+":
			brush = clampf(brush + (1.0 if k == "turn+" else -1.0), 1.0, 14.0)
			_show_mark()
func _heave(go_on: bool) -> void:
	_done(r.hill(at, brush, {"y": 16.0, "a": -16.0, "x": 0.0}[heave], hill_to if heave == "x" else null, go_on))

func _kind(k: String) -> void:
	match k:
		"x": _done(r.set_kind(cell, KINDS[kind]))
		"y": kind = posmod(kind + 1, KINDS.size())
		"a": kind = posmod(kind - 1, KINDS.size())
		"take": if here.kind in KINDS: kind = KINDS.find(here.kind)

func _things(k: String) -> void:
	match k:
		"x":
			if held.is_empty(): _lift()
			else: _put()
		"y": _open_choice()
		"a": _delete()
		"take": _copy()
		"turn-": if not held.is_empty(): held.turn += 45.0
		"turn+": if not held.is_empty(): held.turn -= 45.0

func _rows() -> Array: return ["Go on building", "Save and leave", "Leave without saving", "As before the last save", "Room %d without my changes" % here.room, "Original picture: %s" % ["Off", "Half", "Whole"][orig]] + ([] if inside else ["Room borders: %s" % ("On" if borders else "Off")])
func _in_panel(k: String) -> void:
	match k:
		"up": panel = maxi(0, panel - 1)
		"down": panel = mini(_rows().size() - 1, panel + 1)
		"b", "a", "start": panel = -1
		"x":
			var what := panel
			panel = -1
			match what:
				1: return _leave(true)
				2: return _leave(false)
				3: _done(r.back_to_last(), "As before the last save")
				4: _done(r.without(here.room), "Without your changes, B takes it back")
				5: _turn_original()
				6:
					borders = not borders
					_show_mark()
	Look.sound(get_tree(), "move")

func _tell(s: String) -> void:
	say = s
	say_t = 2.2

func _leave(keep: bool) -> void:
	if not held.is_empty(): _let_go()
	if keep and r.changed(): r.save()
	elif not keep: r.drop_all()
	if not inside: g.scape.hand.show()
	r.stand_up()
	mark.queue_free()
	g.hud.visible = true
	for k in ["jump_held", "act_held", "x_held", "dodge_held"]: if k in g: g.set(k, true)
	if Pad.pressed(JOY_BUTTON_X): g.x_role = "none"
	get_tree().paused = false
	g._update_camera()
	queue_free()

# ---- picture -------------------------------------------------------------------------------------------------------------------------------------------------------------
const WHITE := Color(0.95, 0.95, 0.97)
const PALE := Color(0.80, 0.75, 0.96)
const GOLD := Color(0.98, 0.80, 0.30)
func _hands() -> Array:                      # [button, key, what it does]
	if panel >= 0 or choosing: return [["X", "Enter", "Choose"], ["B", "Z", "Back"]]
	if inside: return ([["X", "Enter", "Lift"], ["Select", "T", "Copy"], ["Y", "R", "New thing"], ["A", "F", "Take away"]] if held.is_empty() else [["X", "Enter", "Put down"], ["L1 R1", "Q E", "Lower / higher"]] + ([["A", "F", "Take away"]] if held.moved else [])) + ([["B", "Z", "Undo, hold: Redo"]] if held.is_empty() else [["B", "Z", "Let go"]]) + [["R3", "O", "Original"], ["Start", "Esc", "More"], ["L3", "Esc", "Done"]]
	var l: Array = [[["Y", "R", "Higher"], ["A", "F", "Lower"], ["X", "Enter", "Lay"], ["Select", "T", "Pick height"]],
		[["Y", "R", "Higher"], ["A", "F", "Lower"], ["X", "Enter", "Flatten" if is_inf(hill_to) else "Level"], ["Select", "T", "Pick height"], ["L2 R2", "1 2", "Size"]],
		[["X", "Enter", "Lay"], ["Y", "R", "Next"], ["Select", "T", "Pick"]],
		[["X", "Enter", "Lift"], ["Select", "T", "Copy"], ["Y", "R", "New thing"], ["A", "F", "Take away"]] if held.is_empty() else [["X", "Enter", "Put down"], ["L2 R2", "1 2", "Turn"]] + ([["A", "F", "Take away"]] if held.moved else [["Select", "T", "Copy"], ["Y", "R", "New thing"]]),
		[["X", "Enter", "Shut / open"]]][tool]
	return l + [["B", "Z", "Undo, hold: Redo" if held.is_empty() else "Let go"], ["R3", "O", "Original"], ["Start", "Esc", "More"], ["L3", "Esc", "Done"]]

func _button(c: Vector2, s: String) -> float:
	var w := maxf(28.0, Look.wide(s, 1.5) + 16.0)
	var b := StyleBoxFlat.new()
	b.bg_color = Color(0.30, 0.26, 0.42)
	b.border_color = WHITE
	b.set_border_width_all(2)
	b.set_corner_radius_all(14)
	face.draw_style_box(b, Rect2(c.x, c.y - 14, w, 28))
	Look.text(face, Vector2(c.x + w / 2.0 - Look.wide(s, 1.5) / 2.0, c.y + 6), s, 1.5, WHITE, Vector2.ONE, 0.0)
	return w

func _row_wide(l: Array, gap: float) -> float:
	var all := -gap
	for q in l: all += maxf(28.0, Look.wide(q[1] if by_keys else q[0], 1.5) + 16.0) + 8.0 + Look.wide(q[2], 1.6) + gap
	return all

func _paint() -> void:
	var size := face.size
	Look.window(face, Rect2(24, 18, 620, 112), 2.0, true, true)
	for i in TOOLS.size() if not inside else 0:
		var x := 44.0 + i * 120.0
		if i == tool:
			var b := StyleBoxFlat.new()
			b.bg_color = Color(0.55, 0.40, 0.95, 0.55)
			b.set_corner_radius_all(10)
			face.draw_style_box(b, Rect2(x - 8, 32, 114, 34))
		Look.text(face, Vector2(x, 56), TOOLS[i], 2.0, WHITE if i == tool else PALE, Vector2.ONE, 0.0)
	var k: String = KIND_NAMES.get(here.kind, "")
	var steps: float = (here.level - (0.0 if inside else float(g.scape.info.rooms[str(here.room)][2]))) / 16.0
	if inside: Look.text(face, Vector2(44, 56), "Room %d" % here.room, 2.0, WHITE, Vector2.ONE, 0.0)
	var info := "Room %d   %s   height %s" % [here.room, k, String.num(steps, 1).trim_suffix(".0")]
	if choosing: info = Inside.NAMES[Inside.NEW.filter(func(v): return g.forms.has(v))[pick]] if inside else Edit.name_of(choices[pick])
	elif tool == HILLS: info = "Brush %s   height %s   hold to go on" % ["1 cell" if brush < 1.5 else str(int(brush)), String.num(steps, 1).trim_suffix(".0")]
	elif tool == GROUND:                       # all grounds side by side, the chosen one framed
		info = ""
		for i in KINDS.size():
			var p := Vector2(40 + i * 132, 82)
			var b := StyleBoxFlat.new()
			b.bg_color = KIND_COLOURS[KINDS[i]]
			b.border_color = GOLD if i == kind else Color(0, 0, 0, 0.5)
			b.set_border_width_all(4 if i == kind else 2)
			b.set_corner_radius_all(6)
			face.draw_style_box(b, Rect2(p, Vector2(34, 32)))
			Look.text(face, p + Vector2(44, 23), KIND_NAMES[KINDS[i]], 1.6, WHITE if i == kind else PALE, Vector2.ONE, 0.0)
	elif tool == THINGS: info = "In hand: " + r.name_of(held.file) + ("   height %s" % String.num(held.high / 16.0, 1).trim_suffix(".0") if inside else "") if not held.is_empty() else "Here: " + ("nothing" if here.thing.is_empty() else r.name_of(here.thing.file) + ("   height %s" % String.num(here.thing.z / 16.0, 1).trim_suffix(".0") if inside else ""))
	elif tool == WAYS: info = "Red cells are shut      here: " + ("shut" if here.walk == null or here.walk[1] else "open")
	Look.text(face, Vector2(40, 106), info, 1.8, GOLD if tool in [GROUND, THINGS] else WHITE, Vector2.ONE, 0.0)
	if choosing: _paint_choice()
	if borders and not inside and orig < 2:
		for n in names:
			if names[n][1] < 12: continue
			var c_: Vector2 = names[n][0] / names[n][1]
			var k_: Vector2i = Vector2i(c_)
			var p_ := _on_screen(c_.x * 16.0 + 8.0, c_.y * 16.0 + 8.0, maxf(g.scape.hand.middle(k_), _sea(k_)) if _in(k_) else z)
			Look.text(face, p_ - Vector2(Look.wide(str(n), 2.4) / 2.0, 0), str(n), 2.4, Color(1.0, 0.55, 0.9), Vector2.ONE, 0.0)
	# below: what the buttons do
	var l := _hands()
	var gap := 26.0
	while _row_wide(l, gap) > size.x - 56.0 and gap > 12.0: gap -= 2.0      # many buttons: closer together, then without the one that is in the Start window too
	if _row_wide(l, gap) > size.x - 56.0: l = l.filter(func(q): return q[0] != "R3")
	var all := _row_wide(l, gap)
	Look.window(face, Rect2(size.x / 2.0 - all / 2.0 - 24.0, size.y - 66.0, all + 48.0, 50.0), 2.0, true, true)
	var x := size.x / 2.0 - all / 2.0
	for q in l:
		x += _button(Vector2(x, size.y - 41.0), q[1] if by_keys else q[0]) + 8.0
		Look.text(face, Vector2(x, size.y - 34.0), q[2], 1.6, WHITE, Vector2.ONE, 0.0)
		x += Look.wide(q[2], 1.6) + gap
	var s := say if say_t > 0.0 else ""
	if s != "":
		var w := minf(size.x - 60.0, Look.wide(s, 2.2) + 60.0)
		Look.window(face, Rect2(size.x / 2.0 - w / 2.0, size.y - 140.0, w, 56.0), 2.0, true, true)
		Look.text(face, Vector2(size.x / 2.0 - Look.wide(s, 2.2) / 2.0, size.y - 104.0), s, 2.2, WHITE, Vector2.ONE, 0.0)
	if panel >= 0:
		var rows := _rows()
		var r := Rect2(size.x / 2.0 - 400.0, size.y / 2.0 - 140.0, 800.0, 52.0 + rows.size() * 44.0)
		Look.window(face, r, 2.0, true, true)
		for i in rows.size():
			if i == panel:
				var b := StyleBoxFlat.new()
				b.bg_color = Color(0.55, 0.40, 0.95, 0.55)
				b.set_corner_radius_all(10)
				face.draw_style_box(b, Rect2(r.position.x + 18, r.position.y + 18 + i * 44, r.size.x - 36, 42))
			Look.text(face, r.position + Vector2(36, 48 + i * 44), rows[i], 2.2, WHITE if i == panel else PALE, Vector2.ONE, 0.0)

# ---- test aid ------------------------------------------------------------------------------------------------------------------------------------------------------------
var plan: Array = Array(OS.get_environment("LANDSTALKER_GODOT_BUILD").split(",", false))      # test aid: steps of the Build Mode one after the other: x y a b l r start take turn+ up down left right (the cursor), "cell:x:y", "tool:n", "wait:n", "shot:name" (folder of LANDSTALKER_GODOT_ROBOTDIR), "say", "quit", "pad:button", "heave:y:6" (Hills, held for 6 steps), "new:n" (thing n of the window)
var plan_n := 0
func _follow_plan() -> void:
	plan_n += 1
	if plan.is_empty() or plan_n < 30 or plan_n % 12 != 0: return
	var k: String = plan.pop_front()
	var q := k.split(":")
	match q[0]:
		"cell": _go((Vector2(int(q[1]), int(q[2])) + Vector2(0.5, 0.5)) * 16.0 + Vector2(_off().x, _off().y))
		"tool":
			if not held.is_empty(): _let_go()
			tool = int(q[1])      # 0 Height 1 Hills 2 Ground 3 Things 4 Ways
			_show_mark()
		"wait": plan_n = -int(q[1])
		"shot": get_viewport().get_texture().get_image().save_png(OS.get_environment("LANDSTALKER_GODOT_ROBOTDIR").path_join(q[1] + ".png"))
		"say": print("build: cell %s room %d %s level %.1f walk %s, %d steps, %.0f ms, said '%s', held %s, thing %s" % [cell, here.room, here.kind, here.level, here.walk, r.log_.size(), r.took, say, held.get("file", "-"), here.thing])
		"up", "down", "left", "right":
			if panel >= 0: press(k)
			elif choosing: _choose({"up": Vector2(0, -1), "down": Vector2(0, 1), "left": Vector2(-1, 0), "right": Vector2(1, 0)}[k])
			else: _step({"up": Vector2(1, -1), "down": Vector2(-1, 1), "left": Vector2(-1, -1), "right": Vector2(1, 1)}[k])
		"quit": get_tree().quit()
		"new":                                   # new:n = thing n of the window in hand
			if choices.is_empty(): _open_choice()
			choosing = true
			pick = int(q[1])
			press("x")
			if not inside: print("build: new %d %s box %s solid %s" % [pick, Edit.name_of(held.file), r.box_of(held.file), r.solid(held.file)])
		"heave":                                 # heave:y:6 = held for so many steps
			for i in int(q[2]):
				heave = q[1]
				_heave(i > 0)
			heave = ""
		"pad":                                   # a button of the controller (its number), down and after a while up (pad:1:1000 = a second)
			var e := InputEventJoypadButton.new()
			e.button_index = int(q[1]) as JoyButton
			e.pressed = true
			Input.parse_input_event(e)
			get_tree().create_timer(int(q[2]) / 1000.0 if q.size() > 2 else 0.12, true).timeout.connect(func():
				var u := e.duplicate()
				u.pressed = false
				Input.parse_input_event(u))
		"hold": _hold()
		_: press(k)

