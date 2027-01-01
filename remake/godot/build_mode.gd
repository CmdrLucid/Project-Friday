extends CanvasLayer
# BUILD MODE (user 2027-01-01: 'gibt es einen Level-Editor, in dem ich Hoehen, kleine Anpassungen selbst machen kann?'): small changes of an outdoor room from inside the game, with the controller.  Menu, page Options, row Build Mode.
# The game stands still; a cursor goes over the cells of the room.  Height: a cell up or down by a step.  Ground: grass, path, sand, rock.  Things: plants, fences, signposts .. lifted, turned, put down, taken away, new ones.
# Ways: a cell that is shut or open.  Things move at once, heights and ground are shown as plates in their place; "Save and build" hands the changes to tools/build_apply.py (room files, then the land round the room, about a minute)
# and the room is loaded again.  Only where the repository and its tools are (not in the package for players) and only in rooms of the landscape.
const Look := preload("res://look.gd")
const Pad := preload("res://pad.gd")
const Where := preload("res://where.gd")
const Edit := preload("res://room_edit.gd")
const TOOLS := ["Height", "Ground", "Things", "Ways"]
const KINDS := Edit.KINDS
const KIND_NAMES := {"g": "Grass", "d": "Path", "s": "Sand", "r": "Rock", "w": "Water", "k": "Quay"}
const KIND_COLOURS := {"g": Color(0.30, 0.66, 0.22), "d": Color(0.80, 0.55, 0.32), "s": Color(0.93, 0.84, 0.58), "r": Color(0.56, 0.47, 0.37), "w": Color(0.15, 0.35, 0.85), "k": Color(0.50, 0.52, 0.56)}
const PLATE := 15.0                        # how far round the cursor shut cells are shown, in cells

var g: Node                                # the place (route.gd)
var n := 0
var r := Edit.new()                        # the room as it is being changed
var at := Vector2.ZERO                     # the cursor, units of the room
var cell := Vector2i.ZERO
var tool := 0
var kind := 0                              # Ground: the chosen one
var level := 1000                          # Height: the height that X lays everywhere, 1000 = none yet
var pick := 0                              # Things: number in Edit.things()
var held := {}                             # the thing in hand: {"k" number in items or -1, "file", "turn", "size", "up", "node"}
var panel := -1                            # Start: the chosen row, -1 = shut
var building := 0                          # the process that builds, 0 = none
var built_t := 0.0
var build_text := ""
var say := ""
var say_t := 0.0
var zoom := 1.5
var z := 0.0                               # height the lens looks at, goes after the cursor
var t := 0.0
var step_t := 0.0
var stick_was := Vector2.ZERO
var by_keys := false
var laying := false                        # X is down since it was pressed with Height or Ground
var flat: MeshInstance3D                   # plates of the changed cells
var mark: MeshInstance3D                   # the cursor
var nodes := {}                            # number in items -> the model that is shown for it
var gone := {}                             # number in items -> [[group, number in it, where it stood]]: plants of the land that are hidden
var face: Control
var books_items: Array = []

static func possible(place: Node) -> bool:
	if Where.exported() or not "scape" in place or place.scape == null or not place.scape.has(place.number) or not place.has_method("_fill_part"): return false
	return Edit.exists(place.number)

func _ready() -> void:
	layer = 21
	process_mode = Node.PROCESS_MODE_ALWAYS
	n = g.number
	r.land = g.scape.lies
	r.read(n)
	books_items = g._book(n).data.items
	at = Vector2(g.pos.x, g.pos.y)
	at = at.clamp(Vector2(r.low) * 16.0 + Vector2(8, 8), Vector2(r.high) * 16.0 + Vector2(8, 8))
	cell = Vector2i((at / 16.0).floor())
	z = r.top(cell)
	flat = _sheet(false)
	mark = _sheet(true)
	face = Control.new()
	face.set_anchors_preset(Control.PRESET_FULL_RECT)
	face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	face.draw.connect(_paint)
	add_child(face)
	g.hud.visible = false
	get_tree().paused = true
	Look.sound(get_tree(), "menu_open")
	_show_cells()

func _sheet(before_all: bool) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	var p := StandardMaterial3D.new()
	p.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	p.vertex_color_use_as_albedo = true
	p.vertex_color_is_srgb = true
	p.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA if before_all else BaseMaterial3D.TRANSPARENCY_DISABLED
	p.cull_mode = BaseMaterial3D.CULL_DISABLED
	p.no_depth_test = before_all
	p.render_priority = 2 if before_all else 1
	m.material_override = p
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	g.world.add_child(m)
	return m

# ---- changing: room_edit.gd does it, here it is shown ------------------------------------------------------------------------------------------------------------------------
func _done(ok: bool, s := "") -> bool:        # after every change
	if not ok:
		if r.why != "": _tell(r.why)
		return false
	_show_items(r.touched)
	_show_cells()
	if s != "": _tell(s)
	return true

func _undo() -> void:
	if not held.is_empty(): _drop_hand()       # first what he has in hand goes back
	else: _done(r.undo(), "Taken back")

func _raise(c: Vector2i, to: float) -> void:
	if _done(r.set_height(c, to)): level = int(roundf(to))

# ---- things -------------------------------------------------------------------------------------------------------------------------------------------------------------
static func _plant(file: String) -> bool: return file.ends_with("massan_square/Pine.glb") or file.ends_with("massan_square/Shrub.glb")

func _spot() -> Vector2:                     # where the thing in hand would stand: plants in the middle of a cell, others on a fourth of it
	return Vector2(cell) * 16.0 + Vector2(8, 8) if _plant(held.file) else (at / 4.0).round() * 4.0

func _lift() -> void:
	var k := r.near(at)
	if not r.movable(k): return _tell(r.why)
	var q: Array = r.items[k].now
	_take_hand(k, str(q[0]), float(q[4]), float(q[5]), float(q[3]) - r.top(Edit.cell_of(q)))
	if held.is_empty(): return
	_show_items([k])
	Look.sound(get_tree(), "select")

func _take_hand(k: int, file: String, turn: float, size: float, up: float) -> void:
	_empty_hand()
	var m: Node3D = g._model(g.assets_base, {"file": file})
	if m == null: return _tell("This model is missing")
	g.world.add_child(m)
	m.scale = Vector3.ONE * size
	held = {"k": k, "file": file, "turn": turn, "size": size, "up": up, "node": m}

func _empty_hand() -> void:
	if not held.is_empty(): held.node.queue_free()
	held = {}
func _drop_hand() -> void:                   # back to where it was
	var k: int = held.k
	_empty_hand()
	if k >= 0: _show_items([k])

func _put() -> void:
	var h := held
	if not r.place(h.k, h.file, _spot(), h.up, h.turn, h.size): return _tell(r.why)
	if h.k >= 0: _empty_hand()                # a new one stays in hand, for the next of its kind
	_done(true)
	Look.sound(get_tree(), "select")

func _delete() -> void:
	if not held.is_empty() and held.k < 0: return _empty_hand()
	var k: int = held.k if not held.is_empty() else r.near(at)
	_empty_hand()
	var what: String = Edit.name_of(r.items[k].now[0]) if k >= 0 else ""
	_done(r.take_away(k), "%s taken away" % what)

func _next_new(way: int) -> void:
	if not held.is_empty() and held.k >= 0: _drop_hand()
	var l := Edit.things()
	if not held.is_empty(): pick = posmod(pick + way, l.size())
	_take_hand(-1, l[pick].file, 0.0, 1.0, 0.0)

# What is seen of the things.  Plants are drawn by the land in large groups: one that is moved is hidden there and stands as a model of its own; all others are set up anew with the things of the room.
func _now(k: int): return null if not held.is_empty() and held.k == k else r.items[k].now      # what is in hand is gone from its place
func _show_items(l: Array) -> void:
	var rest := false
	for k in l:
		if nodes.has(k):
			nodes[k].queue_free()
			nodes.erase(k)
		if k >= r.items.size():
			rest = true
			continue
		var i: Dictionary = r.items[k]
		var now = _now(k)
		if not _plant(str((i.now if i.now != null else i.was if i.was != null else [""])[0])):
			rest = true
			continue
		_hide(k, now != i.was)
		if now == null or now == i.was: continue
		var m: Node3D = g._model(g.assets_base, {"file": str(now[0])})
		if m == null: continue
		g.world.add_child(m)
		_stand(m, now)
		nodes[k] = m
	if rest: _others()

func _others() -> void:
	g._book(n).data.items = range(r.items.size()).map(_now).filter(func(q): return q != null)
	g._fill_part(n)

func _stand(m: Node3D, q: Array) -> void:
	m.position = g._at(q[1], q[2], q[3])
	m.rotation_degrees.y = float(q[4])
	m.scale = Vector3.ONE * float(q[5])

func _hide(k: int, on: bool) -> void:        # the plant of the land that belongs to this entry of the room file
	var was = r.items[k].was
	if was == null: return
	if on and not gone.has(k):
		gone[k] = []
		var home := Vector3(float(was[1]) + g.scape.off.x - g.scape.built.x, 0, float(was[2]) + g.scape.off.y - g.scape.built.z)
		var half: float = g.scape.WIDE
		for m in g.scape.root.get_children():
			if not m is MultiMeshInstance3D or absf(m.position.x - home.x) > half or absf(m.position.z - home.z) > half: continue
			var mm: MultiMesh = m.multimesh
			for j in mm.instance_count:
				var w := mm.get_instance_transform(j)
				if Vector2(w.origin.x + m.position.x - home.x, w.origin.z + m.position.z - home.z).length() > 9.0: continue
				gone[k].append([m, j, w])
				mm.set_instance_transform(j, Transform3D(Basis().scaled(Vector3.ONE * 0.0001), w.origin - Vector3(0, 4000, 0)))
	elif not on and gone.has(k):
		for q in gone[k]: if is_instance_valid(q[0]): q[0].multimesh.set_instance_transform(q[1], q[2])
		gone.erase(k)

# ---- plates and cursor ---------------------------------------------------------------------------------------------------------------------------------------------------
func _quad(s: SurfaceTool, p: Array, col: Color) -> void:
	for k in [0, 1, 2, 0, 2, 3]:
		s.set_color(col)
		s.add_vertex(p[k])
func _plate(s: SurfaceTool, c: Vector2i, h: float, col: Color, rim := 0.0) -> void:
	var x := c.x * 16.0
	var y := c.y * 16.0
	_quad(s, [g._at(x + rim, y + rim, h), g._at(x + 16.0 - rim, y + rim, h), g._at(x + 16.0 - rim, y + 16.0 - rim, h), g._at(x + rim, y + 16.0 - rim, h)], col)
func _frame(s: SurfaceTool, c: Vector2i, h: float, col: Color, wide := 1.2) -> void:
	var x := c.x * 16.0
	var y := c.y * 16.0
	for r in [[x, y, x + 16.0, y + wide], [x, y + 16.0 - wide, x + 16.0, y + 16.0], [x, y, x + wide, y + 16.0], [x + 16.0 - wide, y, x + 16.0, y + 16.0]]:
		_quad(s, [g._at(r[0], r[1], h), g._at(r[2], r[1], h), g._at(r[2], r[3], h), g._at(r[0], r[3], h)], col)

func _show_cells() -> void:
	var ground := r.ground
	var first_g := r.first_g
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var some := false
	for c: Vector2i in first_g:
		if first_g[c] == ground[c]: continue
		some = true
		var col: Color = KIND_COLOURS[ground[c][0]]
		var h: float = ground[c][1] * 16.0 + 0.8
		var was: float = first_g[c][1] * 16.0
		if h < was: continue                   # below the land of now: the other sheet shows it
		_plate(s, c, h, col, 0.3)
		_frame(s, c, h + 0.1, col.darkened(0.25), 0.7)
		var side := Color(KIND_COLOURS.r, 0.97)
		var x := c.x * 16.0
		var y := c.y * 16.0
		if h > was + 1.0:
			for e in [[x, y, x + 16.0, y], [x + 16.0, y, x + 16.0, y + 16.0], [x + 16.0, y + 16.0, x, y + 16.0], [x, y + 16.0, x, y]]:
				_quad(s, [g._at(e[0], e[1], h), g._at(e[2], e[3], h), g._at(e[2], e[3], was - 2.0), g._at(e[0], e[1], was - 2.0)], side.darkened(0.0 if e[1] == e[3] else 0.18))
	flat.mesh = s.commit() if some else null
	_show_mark()

func _show_mark() -> void:
	var ground := r.ground
	var first_g := r.first_g
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for c: Vector2i in first_g:                          # what was lowered, seen through the land
		if ground[c][1] < first_g[c][1] - 0.05:
			_plate(s, c, ground[c][1] * 16.0 + 0.8, Color(KIND_COLOURS[ground[c][0]], 0.62), 0.3)
			_frame(s, c, ground[c][1] * 16.0 + 0.9, Color(0.1, 0.1, 0.3, 0.8), 0.7)
	if tool == 3:
		for c: Vector2i in r.cells:
			if r.cells[c][1] != 0 and absi(c.x - cell.x) < PLATE and absi(c.y - cell.y) < PLATE: _plate(s, c, r.cells[c][0] * 16.0 + 1.0, Color(0.95, 0.12, 0.10, 0.42), 0.8)
	_frame(s, cell, r.top(cell) + 1.2, Color(0.15, 0.05, 0.35, 0.95), 2.6)
	_frame(s, cell, r.top(cell) + 1.3, Color(1.0, 0.86, 0.30, 1.0), 1.5)
	mark.mesh = s.commit()

# ---- every picture -------------------------------------------------------------------------------------------------------------------------------------------------------
func _process(dt: float) -> void:
	t += dt
	say_t = maxf(0.0, say_t - dt)
	if building != 0: _watch(dt)
	elif panel < 0: _move(dt)
	if building == 0:
		var rx := Pad.axis(JOY_AXIS_RIGHT_X)
		var ry := Pad.axis(JOY_AXIS_RIGHT_Y)
		if absf(rx) > 0.15: g.yaw -= rx * 120.0 * g.cam_speed * dt
		if absf(ry) > 0.15: zoom = clampf(zoom * (1.0 + ry * 1.2 * dt), 0.8, 2.5)
	z = lerpf(z, r.top(cell), clampf(dt * 6.0, 0.0, 1.0))
	_look()
	if not held.is_empty():
		var p := _spot()
		_stand(held.node, [held.file, p.x, p.y, r.top(Vector2i((p / 16.0).floor())) + held.up + 3.0 + 1.5 * sin(t * 5.0), held.turn, held.size])
	face.queue_redraw()
	_follow_plan()

func _look() -> void:                        # the lens of the original, on the cursor
	var cam: Camera3D = g.cam
	g.target = Vector3(at.x - g.ORIGIN.x, z + g.FLOOR, at.y - g.ORIGIN.y) / g.CELL
	var b := Basis.from_euler(Vector3(deg_to_rad(g.OLD_PITCH), deg_to_rad(g.yaw), 0))
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = g.OLD_HIGH * zoom
	cam.transform = Transform3D(b, g.target + b * Vector3(0, 0, g.OLD_BACK + 8.6 * maxf(0.0, zoom - 1.0)))
	if g.dof: g.dof.dof_blur_far_enabled = false
	g.scape.follow(Vector3(at.x, at.y, z), Vector3(cam.position.x * 16.0 + g.ORIGIN.x, cam.position.z * 16.0 + g.ORIGIN.y, cam.position.y * 16.0 - g.FLOOR))

func _move(dt: float) -> void:
	var s := Vector2(Pad.axis(JOY_AXIS_LEFT_X), Pad.axis(JOY_AXIS_LEFT_Y))
	s += Vector2(int(Input.is_key_pressed(KEY_D)) - int(Input.is_key_pressed(KEY_A)), int(Input.is_key_pressed(KEY_S)) - int(Input.is_key_pressed(KEY_W)))
	var a := deg_to_rad(g.yaw)
	if s.length() > 0.25:
		var v := Vector2(cos(a), -sin(a)) * s.x - Vector2(-sin(a), -cos(a)) * s.y
		_go(at + v.limit_length(1.0) * 130.0 * dt)
	var w := Vector2.ZERO                      # d-pad: cell by cell, along the lines of the room as in the original: up = up and to the right
	if _down(JOY_BUTTON_DPAD_UP, KEY_UP): w = Vector2(1, -1)
	elif _down(JOY_BUTTON_DPAD_DOWN, KEY_DOWN): w = Vector2(-1, 1)
	elif _down(JOY_BUTTON_DPAD_RIGHT, KEY_RIGHT): w = Vector2(1, 1)
	elif _down(JOY_BUTTON_DPAD_LEFT, KEY_LEFT): w = Vector2(-1, -1)
	if w == Vector2.ZERO: step_t = 0.0
	elif w != stick_was or step_t <= 0.0:
		step_t = 0.28 if w != stick_was else 0.09
		_step(w)
	step_t -= dt
	stick_was = w
	if not _down(JOY_BUTTON_X, KEY_ENTER): laying = false
	if laying: _hold()

func _down(b: int, k: int) -> bool: return Pad.pressed(b) or Input.is_key_pressed(k)
func _step(w: Vector2) -> void:
	var a := deg_to_rad(g.yaw)
	var v := Vector2(cos(a), -sin(a)) * w.x - Vector2(-sin(a), -cos(a)) * w.y
	var d := Vector2(signf(v.x), 0) if absf(v.x) > absf(v.y) else Vector2(0, signf(v.y))
	_go((Vector2(cell) + Vector2(0.5, 0.5) + d) * 16.0)

func _go(to: Vector2) -> void:
	at = to.clamp(Vector2(r.low) * 16.0 + Vector2(1, 1), Vector2(r.high) * 16.0 + Vector2(15, 15))
	var c := Vector2i((at / 16.0).floor())
	if c == cell: return
	cell = c
	_show_mark()

func _hold() -> void:                        # X is down: lays height, ground or a shut cell wherever the cursor goes
	match tool:
		0: if level < 1000 and r.ground.has(cell) and absf(r.ground[cell][1] - level) > 0.01: _raise(cell, level)
		1: _done(r.set_kind(cell, KINDS[kind]))

# ---- hands ---------------------------------------------------------------------------------------------------------------------------------------------------------------
func _input(ev: InputEvent) -> void:
	var k := ""
	if ev is InputEventKey or ev is InputEventJoypadButton: by_keys = ev is InputEventKey
	if ev is InputEventJoypadButton and Pad.mine(ev) and ev.pressed:
		k = {JOY_BUTTON_X: "x", JOY_BUTTON_Y: "y", JOY_BUTTON_A: "a", JOY_BUTTON_B: "b", JOY_BUTTON_START: "start", JOY_BUTTON_LEFT_SHOULDER: "l", JOY_BUTTON_RIGHT_SHOULDER: "r", JOY_BUTTON_BACK: "take", JOY_BUTTON_LEFT_STICK: "stick",
			JOY_BUTTON_DPAD_UP: "up", JOY_BUTTON_DPAD_DOWN: "down"}.get(ev.button_index, "")
	elif ev is InputEventJoypadMotion and Pad.mine(ev) and ev.axis in [JOY_AXIS_TRIGGER_LEFT, JOY_AXIS_TRIGGER_RIGHT]:
		var side: int = 0 if ev.axis == JOY_AXIS_TRIGGER_LEFT else 1
		if ev.axis_value > 0.6 and not pulled[side]: k = ["turn-", "turn+"][side]
		if ev.axis_value > 0.6 or ev.axis_value < 0.3: pulled[side] = ev.axis_value > 0.6
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		k = {KEY_ENTER: "x", KEY_R: "y", KEY_F: "a", KEY_Z: "b", KEY_BACKSPACE: "b", KEY_ESCAPE: "start", KEY_Q: "l", KEY_E: "r", KEY_T: "take", KEY_1: "turn-", KEY_2: "turn+", KEY_UP: "up", KEY_DOWN: "down"}.get(ev.keycode, "")
	get_viewport().set_input_as_handled()
	press(k)
var pulled := [false, false]

func press(k: String) -> void:
	if k == "" or building != 0 or is_queued_for_deletion(): return
	if k == "stick":                         # the click that opened it: out again, with changes he is asked first
		if panel < 0 and r.changes() == 0: return _leave()
		k = "start"
	if panel >= 0: return _in_panel(k)
	match k:
		"start":
			if not held.is_empty(): _drop_hand()
			panel = 0
			Look.sound(get_tree(), "select")
		"b": _undo()
		"l", "r":
			if not held.is_empty(): _drop_hand()
			tool = posmod(tool + (1 if k == "r" else -1), TOOLS.size())
			Look.sound(get_tree(), "move")
			_show_mark()
		"up", "down": pass                       # the cursor, _move
		_:
			if k == "x": laying = tool < 2
			match tool:
				0: _height(k)
				1: _kind(k)
				2: _things(k)
				3: if k in ["x", "y", "a"]: _done(r.set_shut(cell, {"x": 1 - int(r.cells.get(cell, [0, 0])[1]), "y": 0, "a": 1}[k]))

func _height(k: String) -> void:
	match k:
		"y":
			if r.ground.has(cell): _raise(cell, floorf(r.ground[cell][1] + 1.01))
			else: _tell("Here the land goes on by itself")
		"a":
			if r.ground.has(cell): _raise(cell, ceilf(r.ground[cell][1] - 1.01))
			else: _tell("Here the land goes on by itself")
		"take":
			level = int(roundf(r.top(cell) / 16.0))
			_tell("X lays height %d" % level)
		"x":
			if level == 1000: _tell("First raise, lower or take a height")
			else: _raise(cell, level)

func _kind(k: String) -> void:
	match k:
		"x": _done(r.set_kind(cell, KINDS[kind]))
		"y": kind = posmod(kind + 1, KINDS.size())
		"a": kind = posmod(kind - 1, KINDS.size())
		"take": if r.ground.has(cell) and r.ground[cell][0] in KINDS: kind = KINDS.find(r.ground[cell][0])

func _things(k: String) -> void:
	match k:
		"x":
			if held.is_empty(): _lift()
			else: _put()
		"y": _next_new(1)
		"a": _delete()
		"take": if not held.is_empty() and held.k < 0: _next_new(-1)
		"turn-": if not held.is_empty(): held.turn += 45.0
		"turn+": if not held.is_empty(): held.turn -= 45.0

func _rows() -> Array: return ["Go on building", "Save and build", "Take everything back", "As before the last build" if r.changes() == 0 else "As before the last build, %d changes are lost" % r.changes(), "Leave Build Mode" if r.changes() == 0 else "Leave, %d changes are lost" % r.changes()]
func _in_panel(k: String) -> void:
	match k:
		"up": panel = maxi(0, panel - 1)
		"down": panel = mini(_rows().size() - 1, panel + 1)
		"b", "a", "start":
			panel = -1
			return
		"x":
			var what := panel
			panel = -1
			match what:
				1: _save()
				2: while not r.log_.is_empty(): _undo()
				3: _start(["restore", str(n)])
				4: _leave()
	Look.sound(get_tree(), "move")

func _tell(s: String) -> void:
	say = s
	say_t = 2.2

func _clear() -> void:                       # everything as the land shows it
	_empty_hand()
	for k in nodes: nodes[k].queue_free()
	nodes.clear()
	for k in gone.keys(): _hide(k, false)
	flat.queue_free()
	mark.queue_free()

func _leave() -> void:
	var others: bool = r.items.any(func(i): return i.now != i.was and not _plant(str((i.was if i.was != null else i.now)[0])))
	_clear()
	g._book(n).data.items = books_items
	if others: g._fill_part(n)
	g.hud.visible = true
	for k in ["jump_held", "act_held", "x_held", "dodge_held"]: if k in g: g.set(k, true)
	if Pad.pressed(JOY_BUTTON_X): g.x_role = "none"
	get_tree().paused = false
	g._update_camera()
	queue_free()

# ---- saving and building: tools/build_apply.py --------------------------------------------------------------------------------------------------------------------------
func _save() -> void:
	if r.changes() == 0: return _tell("Nothing is changed")
	var f := Where.data().path_join("build_mode/edit.json")
	DirAccess.make_dir_recursive_absolute(f.get_base_dir())
	FileAccess.open(f, FileAccess.WRITE).store_string(JSON.stringify(r.edits()))
	_start([f])

func _start(what: Array) -> void:
	DirAccess.remove_absolute(Where.data().path_join("build_mode/status.json"))
	built_t = 0.0
	build_text = "Saving"
	var tool_ := ProjectSettings.globalize_path("res://").path_join("../tools/build_apply.py").simplify_path()
	building = OS.create_process("env", ["-u", "LD_LIBRARY_PATH", "-u", "LD_PRELOAD", "python3", "-B", tool_] + what)
	if building <= 0:
		building = 0
		_tell("The tools do not start")

func _watch(dt: float) -> void:
	var was := int(built_t * 2.0)
	built_t += dt
	if int(built_t * 2.0) == was: return
	var s = JSON.parse_string(FileAccess.get_file_as_string(Where.data().path_join("build_mode/status.json"))) if FileAccess.file_exists(Where.data().path_join("build_mode/status.json")) else null
	if s is Dictionary:
		build_text = str(s.text)
		if s.state == "done": return _load_again()
		if s.state == "failed":
			building = 0
			say = "Not built: " + build_text
			say_t = 9.0
			return
	if not OS.is_process_running(building):
		building = 0
		say = "Not built: the tool stopped"
		say_t = 9.0

func _load_again() -> void:                  # the land is read anew, he stands where he stood
	var j: Dictionary = g._pack()
	j.erase("dun")
	j.out = n
	j.at = [g.pos.x, g.pos.y, g.facing]
	g.doors.shut()
	g.doors.made.clear()
	g.Landscape.last = null
	g.Landscape.index.clear()
	g.Landscape.open_ = null
	g.books.clear()
	g.built_.clear()
	get_tree().root.set_meta("journey", j)
	get_tree().paused = false
	get_tree().change_scene_to_file.call_deferred(g.scene_file_path)
	building = 0
	if OS.get_environment("LANDSTALKER_GODOT_BUILD") != "": OS.set_environment("LANDSTALKER_GODOT_BUILD", ",".join(plan))      # the steps that are left go on when the mode is opened again
	set_process(false)
	print("build: room %d is loaded again" % n)

# ---- picture -------------------------------------------------------------------------------------------------------------------------------------------------------------
const WHITE := Color(0.95, 0.95, 0.97)
const PALE := Color(0.80, 0.75, 0.96)
const GOLD := Color(0.98, 0.80, 0.30)
func _hands() -> Array:                      # [button, key, what it does]
	if panel >= 0: return [["X", "Enter", "Choose"], ["B", "Z", "Back"]]
	var l: Array = [[["Y", "R", "Higher"], ["A", "F", "Lower"], ["X", "Enter", "Lay height %d" % level if level < 1000 else "Lay"], ["Select", "T", "Take height"]],
		[["X", "Enter", "Lay"], ["Y", "R", "Next"], ["Select", "T", "Take"]],
		[["X", "Enter", "Lift"], ["Y", "R", "New thing"], ["A", "F", "Take away"]] if held.is_empty() else [["X", "Enter", "Put down"], ["L2 R2", "1 2", "Turn"]] + ([["Y", "R", "Next"], ["Select", "T", "Before"]] if held.k < 0 else [["A", "F", "Take away"]]),
		[["X", "Enter", "Shut / open"]]][tool]
	return l + [["B", "Z", "Undo"], ["Start", "Esc", "Save"]]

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

func _paint() -> void:
	var size := face.size
	Look.window(face, Rect2(24, 18, 560, 112), 2.0, true, true)
	for i in TOOLS.size():
		var x := 44.0 + i * 132.0
		if i == tool:
			var b := StyleBoxFlat.new()
			b.bg_color = Color(0.55, 0.40, 0.95, 0.55)
			b.set_corner_radius_all(10)
			face.draw_style_box(b, Rect2(x - 8, 32, 124, 34))
		Look.text(face, Vector2(x, 56), TOOLS[i], 2.0, WHITE if i == tool else PALE, Vector2.ONE, 0.0)
	var k: String = KIND_NAMES.get(r.ground[cell][0], "") if r.ground.has(cell) else "Outside"
	var info := "Room %d   %d, %d   %s   height %s" % [n, cell.x, cell.y, k, String.num(r.top(cell) / 16.0, 2).trim_suffix(".0")]
	if tool == 1: info = "Lays: %s      here: %s" % [KIND_NAMES[KINDS[kind]], k]
	elif tool == 2:
		if not held.is_empty(): info = "In hand: " + Edit.name_of(held.file)
		else:
			var q := r.near(at)
			info = "Here: " + (Edit.name_of(r.items[q].now[0]) if q >= 0 else "nothing")
	elif tool == 3: info = "Red cells are shut      here: " + ("outside" if not r.cells.has(cell) else "shut" if r.cells[cell][1] != 0 else "open")
	Look.text(face, Vector2(40, 106), info, 1.8, GOLD if tool in [1, 2] else WHITE, Vector2.ONE, 0.0)
	var c := r.changes()
	if c > 0:
		var k_ := "%d changed" % c
		Look.window(face, Rect2(596, 18, Look.wide(k_, 1.8) + 40.0, 52), 2.0, true, true)
		Look.text(face, Vector2(616, 52), k_, 1.8, GOLD, Vector2.ONE, 0.0)
	# below: what the buttons do
	var l := _hands()
	var all := -26.0
	for q in l: all += maxf(28.0, Look.wide(q[1] if by_keys else q[0], 1.5) + 16.0) + 8.0 + Look.wide(q[2], 1.6) + 26.0
	Look.window(face, Rect2(size.x / 2.0 - all / 2.0 - 24.0, size.y - 66.0, all + 48.0, 50.0), 2.0, true, true)
	var x := size.x / 2.0 - all / 2.0
	for q in l:
		x += _button(Vector2(x, size.y - 41.0), q[1] if by_keys else q[0]) + 8.0
		Look.text(face, Vector2(x, size.y - 34.0), q[2], 1.6, WHITE, Vector2.ONE, 0.0)
		x += Look.wide(q[2], 1.6) + 26.0
	var s := say if say_t > 0.0 and building == 0 else ""
	if building != 0: s = "%s ...  %d s" % [build_text, int(built_t)]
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
var plan: Array = Array(OS.get_environment("LANDSTALKER_GODOT_BUILD").split(",", false))      # test aid: steps of the Build Mode one after the other: x y a b l r start take turn+ up down left right (the cursor), "cell:x:y", "tool:n", "wait:n", "shot:name" (folder of LANDSTALKER_GODOT_ROBOTDIR), "say", "quit", "pad:button"
var plan_n := 0
func _follow_plan() -> void:
	plan_n += 1
	if plan.is_empty() or plan_n < 30 or plan_n % 12 != 0 or building != 0: return
	var k: String = plan.pop_front()
	var q := k.split(":")
	match q[0]:
		"cell": _go((Vector2(int(q[1]), int(q[2])) + Vector2(0.5, 0.5)) * 16.0)
		"tool":
			if not held.is_empty(): _drop_hand()
			tool = int(q[1])
			_show_mark()
		"wait": plan_n = -int(q[1])
		"shot": get_viewport().get_texture().get_image().save_png(OS.get_environment("LANDSTALKER_GODOT_ROBOTDIR").path_join(q[1] + ".png"))
		"say": print("build: cell %s ground %s walk %s, %d changed, said '%s', held %s" % [cell, r.ground.get(cell), r.cells.get(cell), r.changes(), say, held.get("file", "-")])
		"up", "down", "left", "right":
			if panel >= 0: press(k)
			else: _step({"up": Vector2(1, -1), "down": Vector2(-1, 1), "left": Vector2(-1, -1), "right": Vector2(1, 1)}[k])
		"quit": get_tree().quit()
		"pad":                                   # a button of the controller (its number), down and after a while up
			var e := InputEventJoypadButton.new()
			e.button_index = int(q[1]) as JoyButton
			e.pressed = true
			Input.parse_input_event(e)
			get_tree().create_timer(0.12, true).timeout.connect(func():
				var u := e.duplicate()
				u.pressed = false
				Input.parse_input_event(u))
		"hold": _hold()
		_: press(k)
