extends "res://areas/out_verla.gd"
# Outdoors, area DESTEL: from the mines to Destel (472 .. 482, 726), the lake and the shrine, the mountains (483 .. 518).  Story, scenes, special things of these rooms.  Facts and flags: remake/lib/areas/destel.md.
# Room file (rooms/out<N>.json), what only these rooms have:
#   "streams"  {"line": [[x, y, z] ..], "wide": half}   water that runs above the sea of the land (brooks in Destel, the river to the Kelketo fall); its bed lies in the cells
#   "pools"    [x, y, x, y, z]   a lake above the sea of the land: one level sheet, the land rises through it at its shores (the lake of the shrine: 488 .. 525)
#   "spans"    [x, y, height]   cells that carry him over water: bridges, landing stage.   "late" [x, y, height]: the same, but only from flag 39.2 on (523: the lava)
#   "falls"    {"at": [x, y, top], "to": bottom, "dir": [dx, dy], "wide": half, "look": "lava"}   where it goes over an edge
#   "fixed" kinds   mover {path: [[x, y, z, pause] ..], speed}: a platform on its way, round and round;  sink {low, speed, back}: goes down as soon as he stands on it, up again when he has left it (back);
#                   lever {} a round switch that shows the things of kind "shy" for a moment (503);  statue {file, tall}: a body
# Scenes: 488 the duke on his rafts (flag 40.7), 525 he lands at the lake shrine (42.0), 486 Zak on the bridge (42.7), 492 the fight with Zak (39.0).
const DUKE_RAFTS := {488: {6: 1, 7: 4, 8: 2, 9: 5, 10: 3}, 525: {5: 0, 6: 1, 7: 2, 8: 3, 9: 4}}      # who stands on which raft
const RAFT_FLOATS := 5.0

# ---- water of our own ------------------------------------------------------------------------------------------------------
func _fill_part(k: int) -> void:
	super(k)
	var d: Dictionary = _book(k).data
	if k == 523 and _flag("39.2"): _put_item(k, ["destel_things/Lava_Bridge.glb", 0.0, 0.0, 0.0, 0.0, 1.0])
	if not d.has("streams") and not d.has("falls") and not d.has("pools"): return
	var into: Node3D = scape.parts[k]
	var by: Vector3 = scape.shift(k)
	for s in d.get("streams", []): _stream(into, by, s)
	for s in d.get("falls", []): _falls_down(into, by, s)
	for s in d.get("pools", []):
		var a := Vector3(s[0], s[1], s[4]) + by
		var b := Vector3(s[2], s[3], s[4]) + by
		_sheet(into, [[_at(b.x, a.y, a.z), _at(a.x, a.y, a.z)], [_at(b.x, b.y, a.z), _at(a.x, b.y, a.z)]], [[Vector2(0.62, 0.42), Vector2(0.62, 0.42)], [Vector2(0.62, 0.42), Vector2(0.62, 0.42)]], "flow_sea", Vector3.UP)

func _state_of(n: int) -> bool: return _flag("39.2") if n == 523 else super(n)

func _cells_of(n: int, d: Dictionary) -> Dictionary:
	var out: Dictionary = super(n, d)
	for c in d.get("spans", []) + (d.get("late", []) if _flag("39.2") else []):
		var k := Vector2i(int(c[0]), int(c[1]))
		out[k] = [float(c[2]) * 16.0, false]
		if books.has(n): books[n].get("soft", {}).erase(k)
	return out

func _sheet(into: Node3D, rows: Array, uvs: Array, name_: String, up: Vector3) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in rows.size() - 1:
		for j in rows[i].size() - 1:
			for q in [[i, j], [i + 1, j], [i, j + 1], [i, j + 1], [i + 1, j], [i + 1, j + 1]]:
				st.set_normal(up)
				st.set_uv(uvs[q[0]][q[1]])
				st.add_vertex(rows[q[0]][q[1]])
	var mat := StandardMaterial3D.new()
	mat.resource_name = name_
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	st.set_material(mat)
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	var n := Node3D.new()
	n.add_child(m)
	into.add_child(n)
	n.position = -scape.root.position
	Flow.fit(n)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if name_ == "flow_brook":                 # its bed lies close below: the shader reckons depth from what is behind it, a shallow brook would be nothing but foam
		if brook_code == null:
			brook_code = Shader.new()
			brook_code.code = Flow.SEA.replace("float deep = max(0.0, at.y - behind.y);", "float deep = 12.0;")
		var w := ShaderMaterial.new()
		w.shader = brook_code
		for q in [["deep_c", Color(0.04, 0.22, 0.50)], ["mid_c", Color(0.10, 0.40, 0.72)], ["swell_c", Color(0.16, 0.48, 0.76)], ["glint_c", Color(0.55, 0.86, 1.0)], ["calm", 0.12], ["current", 22.0]]: w.set_shader_parameter(q[0], q[1])
		m.set_surface_override_material(0, w)

static var brook_code: Shader
func _stream(into: Node3D, by: Vector3, s: Dictionary) -> void:
	var line := []                            # points every 12 units, bends rounded
	for i in s.line.size() - 1:
		var a := Vector3(s.line[i][0], s.line[i][1], s.line[i][2])
		var b := Vector3(s.line[i + 1][0], s.line[i + 1][1], s.line[i + 1][2])
		var n := maxi(1, int(a.distance_to(b) / 12.0))
		for k in n: line.append(a.lerp(b, float(k) / n))
		if i == s.line.size() - 2: line.append(b)
	var rows := []
	var uvs := []
	for i in line.size():
		var t: Vector3 = line[mini(i + 1, line.size() - 1)] - line[maxi(i - 1, 0)]
		var way := Vector2(t.x, t.y).normalized()
		var side := Vector2(-way.y, way.x)
		var w: float = float(s.wide) * (1.0 + 0.05 * sin(i * 1.9))
		var p: Vector3 = line[i] + by
		rows.append([-1.0, -0.33, 0.33, 1.0].map(func(u): return _at(p.x + side.x * w * u, p.y + side.y * w * u, p.z)))
		var run := Vector2(0.5 + way.x * 0.5, 0.5 + way.y * 0.5)      # flow.gd: the way the water runs
		uvs.append([run, run, run, run])
	_sheet(into, rows, uvs, "flow_brook", Vector3.UP)

func _falls_down(into: Node3D, by: Vector3, s: Dictionary) -> void:
	var at := Vector3(s.at[0], s.at[1], s.at[2]) + by
	var out := Vector2(s.dir[0], s.dir[1])
	var side := Vector2(-out.y, out.x)
	var w: float = float(s.wide)
	var tall: float = at.z - (float(s.to) + by.z)
	var hot: bool = str(s.get("look", "")) == "lava"
	for layer in [[0.0, 1.0, "flow_lava" if hot else "flow_water"]] if hot else [[0.0, 1.0, "flow_water"], [4.0, 0.9, "flow_veil"]]:
		var rows := []
		var uvs := []
		var n := maxi(4, int(tall / 10.0))
		for i in n + 1:
			var u := float(i) / n
			var ahead: float = layer[0] + 2.0 + 9.0 * (1.0 - exp(-u * tall / 26.0))      # it leaves the edge in a bow
			var row := []
			var uv := []
			for j in 7:
				var v := j / 3.0 - 1.0
				var x: float = at.x + side.x * w * v * layer[1] + out.x * (ahead + 2.0 * (1.0 - v * v))
				var y: float = at.y + side.y * w * v * layer[1] + out.y * (ahead + 2.0 * (1.0 - v * v))
				row.append(_at(x, y, at.z - tall * u + (1.0 if i == 0 else 0.0)))
				uv.append(Vector2((v + 1.0) * w / 32.0, -tall * u / 64.0))
			rows.append(row)
			uvs.append(uv)
		_sheet(into, rows, uvs, layer[2], Vector3(out.x, 0.0, out.y))

# ---- platforms on their way ------------------------------------------------------------------------------------------------
var movers: Array = []
var lit := -1                             # 503: passes since the switch was pressed

func _add_people(base: String) -> void:
	movers.clear()
	lit = -1
	super(base)
	if number == 525 or number == 488: _ready_rafts()
	if number == 486 or number == 492: _ready_zak()
	if number == 486: _ready_goddess(base)

# ---- the goddess under the bridge (486): with the Eye of Gola she moves aside, below her is the way into King Nole's cave (ItemUseGolasEye $00892E, program 627: 16 steps of one unit to the west); 148 is its other end ----
const HATCH := {486: [Vector2i(43, 33), 32.0, 148], 148: [Vector2i(16, 31), 160.0, 486]}
var goddess: Node3D
var goddess_t := -1.0                      # units she has moved, -1 = stands
var off_hatch := false                     # he has stood beside it since he came
func _items_of(k: int) -> Array:
	var list: Array = super(k)
	return list.filter(func(i): return not str(i[0]).contains("Angel_Statue")) if k == 486 else list

func _read_room() -> void:
	super()
	if number == 148 and _flag("42.6"):      # there she stands aside already
		for i in data.items: if str(i[0]).contains("Angel_Statue"): i[1] = 248
		for f in data.get("fixed", []): if str(f.kind) == "body": f.at[0] = 248

func _ready_goddess(base: String) -> void:
	goddess = _model(base, {"file": "massan_angel/Angel_Statue.glb"})
	if goddess == null: return
	world.add_child(goddess)
	goddess.rotation_degrees.y = 90.0
	goddess_t = 16.0 if _flag("42.6") else -1.0
	var hole := MeshInstance3D.new()
	var q := PlaneMesh.new()
	q.size = Vector2(15.0, 15.0)
	hole.mesh = q
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.004, 0.005, 0.006)
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	hole.material_override = m
	world.add_child(hole)
	hole.position = _at(696.0, 536.0, 33.0)
	_put_goddess()

func _put_goddess() -> void:
	var x := 696.0 - maxf(goddess_t, 0.0)
	goddess.position = _at(x, 536.0, 32.6)
	for d in things: if d.get("kind", "") == "thing" and absf(d.home.x - 696.0) < 1.0 and absf(d.home.y - 536.0) < 1.0: d.pos.x = x

func _use_here(item: String) -> bool:
	var c := Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))
	if item != "gola_eye" or number != 486 or _flag("42.6") or c.x < 42 or c.x > 45 or c.y < 31 or c.y > 35 or absf(pos.z - 32.0) > 1.0: return super(item)
	_set_flag("42.6")
	_play("rumble")
	goddess_t = 0.0
	print("destel: the Eye of Gola moves the goddess")
	return true

func _step_goddess() -> void:
	if goddess != null and goddess_t >= 0.0 and goddess_t < 16.0:
		goddess_t = minf(16.0, goddess_t + 0.25)
		_put_goddess()
	if not HATCH.has(number) or not _flag("42.6") or number == 486 and goddess_t < 16.0 or leaving != "" or walk_left > 0 or talk_mode != "" or held: return
	var h: Array = HATCH[number]
	var on := absf(pos.x - h[0].x * 16.0 - 8.0) < 7.0 and absf(pos.y - h[0].y * 16.0 - 8.0) < 7.0 and absf(pos.z - h[1]) < 3.0 and grounded
	if not on: off_hatch = true
	elif off_hatch:
		off_hatch = false
		to_out = int(h[2])
		_leave(Areas.out_scene(to_out), Vector2.ZERO)
		walk_left = 0

func _arrive_here() -> void:
	if HATCH.has(number) and str(journey.get("from", "")) == "out%d" % int(HATCH[number][2]) and not journey.has("at"):
		_arrive(Vector2(HATCH[number][0].x * 16.0 + 8.0, HATCH[number][0].y * 16.0 + 10.0), Vector2(0, 1), 0)
		pos.z = HATCH[number][1]
		prev_pos = pos
		off_hatch = false
		return
	super()

func _remember(c: Dictionary, how: String) -> void:
	super(c, how)
	if not str(c.key).begins_with("lying/") or how != "empty": return
	c.at.on = false
	if c.box.item == "mars_stone": journey.ring = "mars_stone"      # there is only one ring yet: he wears it at once

func _fix(base: String, f: Dictionary, nr: int) -> void:
	var kind := str(f.kind)
	if number == 148 and kind == "body" and _flag("42.6"):      # she stands aside here too (the hatch below her)
		f = f.duplicate(true)
		f.at[0] = 246
	if kind == "lying":                       # a thing that lies about: X takes it like the content of a chest
		super(base, {"kind": "body", "at": f.at, "half": 5.0, "tall": 4.0}, nr)
		var one := _model(base, {"file": ITEMS[f.item].file})
		var box := Chest.new()
		world.add_child(box)
		var key := "lying/%d/%d" % [number, nr]
		var gone: bool = journey.get("chests", {}).get(key, "") == "empty"
		box.setup_bare(one if one else Node3D.new(), f.item, gone)
		box.position = _at(f.at[0], f.at[1], f.at[2])
		slot[nr].node = box
		if gone: slot[nr].on = false
		chests.append({"at": slot[nr], "box": box, "key": key, "gold": 0})
		texts["found_" + f.item] = {"t": ITEMS[f.item].text}
		return
	if not kind in ["mover", "sink", "lever", "shy", "statue"]:
		super(base, f, nr)
		return
	super(base, {"kind": "body", "at": f.at, "half": f.get("half", 8.0), "tall": f.get("tall", 16.0)}, nr)
	var d: Dictionary = slot[nr]
	if kind == "statue": return
	d.type = {"mover": 21, "sink": 21, "lever": 85, "shy": 113}[kind]
	d.fly = true
	d.node = Node3D.new()
	world.add_child(d.node)
	d.mover = kind
	d.pace = float(f.get("speed", 1.0))
	d.up = d.tall
	d.step = 8.5
	d.key = [number, nr]
	d.land = land_movers.get([number, roundi(f.at[0]), roundi(f.at[1])])
	if kind in ["mover", "sink"] and not is_instance_valid(d.land):      # no picture of it among the things of the land (473 478 502 503: it drove, but nobody saw it and he could not get on; user 2027-01-02)
		d.land = _model(base, {"file": "shrine_movers/%s.glb" % str(f.get("file", "Platform_Earth"))})
		if d.land != null:
			if f.has("size"): d.land.scale = Vector3.ONE * float(f.size)
			d.node.add_child(d.land)
			d.land.global_position = world.to_global(_at(d.pos.x, d.pos.y, d.pos.z + d.up))
	match kind:
		"mover":
			d.path = f.path
			d.leg = 0
			d.rest = 0.0
			if step_was.has(d.key):          # it goes on where he left it
				d.pos = step_was[d.key][0]
				d.prev = d.pos
				d.leg = step_was[d.key][1]
		"sink":
			d.low = float(f.low)
			d.again = bool(f.get("back", 0))
			d.state = 0
		"lever":
			d.half = 8.0
			for file in ["Switch_Round", "Switch_Round_On"]:
				var n := _model(base, {"file": "shrine_movers/%s.glb" % file})
				if n == null: continue
				d.node.add_child(n)
				if d.node.get_child_count() > 1: n.visible = false
			d.node.position = _at(d.pos.x, d.pos.y, d.pos.z)
		"shy":
			d.on = false
			var n := _model(base, {"file": "shrine_movers/%s.glb" % str(f.get("file", "Platform_Wood"))})
			if n:
				n.position.y = d.tall
				if f.has("size"): n.scale = Vector3.ONE * float(f.size)
				d.node.add_child(n)
			d.node.position = _at(d.pos.x, d.pos.y, d.pos.z)
			d.node.visible = false
	movers.append(d)

func _update_steps() -> void:
	super()
	for d in movers:
		d.prev = d.pos
		match d.mover:
			"mover":
				step_was[d.key] = [d.pos, d.leg]
				if d.rest > 0.0:
					d.rest -= TEMPO
					continue
				var leg: Array = d.path[d.leg]
				var way: Vector3 = Vector3(leg[0], leg[1], leg[2]) - d.pos
				if way.length() < 0.01:
					d.rest = float(leg[3]) if leg.size() > 3 else 0.0
					d.leg = (d.leg + 1) % d.path.size()
					continue
				_shift(d, way.limit_length(TEMPO * d.pace))      # he is in its way: it waits
			"sink":
				match d.state:
					0: if _on_top(d): d.state = 1
					1:
						if d.pos.z <= d.low + 0.01: d.state = 2
						else: _shift(d, Vector3(0, 0, maxf(d.low - d.pos.z, -TEMPO * d.pace)))
					2: if d.again and not _on_top(d): d.state = 3
					3:
						if d.pos.z >= d.home.z - 0.01: d.state = 0
						else: _shift(d, Vector3(0, 0, minf(d.home.z - d.pos.z, TEMPO * d.pace)))
			"lever":
				if lit < 0 and _on_top(d):
					lit = 0
					_press(d, true)
			"shy":
				if lit >= 53 and not d.on and not _in_box(d):      # 40 passes there, a third more here (TEMPO)
					d.on = true
					d.node.visible = true
				elif d.on and lit >= 107:
					d.on = false
					d.node.visible = false
	if lit >= 0:
		lit += 1
		if lit > 107:
			lit = -1
			for d in movers: if d.mover == "lever": _press(d, false)

func _process(dt: float) -> void:
	super(dt)
	for d in movers:
		if not d.mover in ["mover", "sink"] or not is_instance_valid(d.land): continue
		var q: Vector3 = d.prev.lerp(d.pos, Engine.get_physics_interpolation_fraction())
		d.land.global_position = world.to_global(_at(q.x, q.y, q.z + d.up))

# ---- the duke -------------------------------------------------------------------------------------------------------------
var riders := {}                          # person -> its raft, as long as he stands on it
const LAKE := -64.0                       # 525: the water lies so far below the zero of the room
const ASHORE := [Vector3(0, 232, -48), Vector3(0, 214, -32), Vector3(527, 204, -32), Vector3(527, 186, -16), Vector3(527, 170, 0), Vector3(527, 154, 16), Vector3(527, 117, 16)]      # from the raft over the steps of the shrine to its door (x = 0: where he is)
func _ready_rafts() -> void:
	riders.clear()
	for i in DUKE_RAFTS[number]:
		var raft: int = DUKE_RAFTS[number][i]
		if not slot.has(i) or not slot.has(raft): continue
		riders[i] = raft
		slot[i].stiff = true
		slot[i].grav = false
		slot[raft].stiff = true
		slot[raft].grav = false
		if number != 525: continue
		var sail := []                        # the rafts come in one behind the other and stop bow to stern (there they run against each other)
		for c in slot[raft].prog: sail.append(["MoveNoClip", 160 - 32 * raft] if c[0] == "MoveUntilCollision" else ["MoveNoClip", c[1]] if c[0] == "MoveRelative" else c)
		slot[raft].prog = sail
		slot[raft].pos.z = LAKE + RAFT_FLOATS
		slot[raft].node.visible = false
		slot[i].node.visible = false
		var land := []
		for c in slot[i].prog:
			land.append(c)
			if c[0] == "WaitFlagSet" and int(c[2]) == 6: break
		if raft == 0: land += [["EnableRotation"], ["TurnSW"], ["TriggerCutscene", 236], ["SetFlag", 1, 7], ["Ashore"], ["HideSprite"]]
		else: land += [["WaitFlagSet", 1, 7], ["Pause", 34 * raft], ["Ashore"]] + ([["TriggerCutscene", 237], ["SetFlag", 42, 0], ["ResetPlayback"]] if raft == 4 else []) + [["HideSprite"]]
		slot[i].prog = land

func _command(c: Array, d: Dictionary) -> bool:
	if number == 486 and c[0] == "PlaybackInput": return false      # there he only stays where he is
	if c[0] == "Glide": return not flight.is_empty()
	if c[0] == "Fight":
		_zak_fights(d)
		return false
	if c[0] != "Ashore": return super(c, d)
	if riders.has(d.i):
		riders.erase(d.i)
		d.stiff = false
		d.step_no = 0
	if d.step_no >= ASHORE.size():
		_walks(d, false)
		_play("door")
		return false
	var to: Vector3 = ASHORE[d.step_no]
	if to.x == 0.0: to.x = d.pos.x
	var way: Vector3 = to - d.pos
	var flat := Vector2(way.x, way.y)
	if flat.length() < 1.0:
		d.pos = to
		d.step_no += 1
		return true
	_walks(d, true)
	d.face = atan2(flat.x, flat.y)
	var go := flat.limit_length(TEMPO * 1.2)
	d.pos += Vector3(go.x, go.y, way.z * go.length() / flat.length())
	return true

func _update_npcs() -> void:
	_step_goddess()
	super()
	_fly_zak()
	_step_axe()
	for i in riders.keys():
		if not slot.has(i) or not slot.has(riders[i]) or slot[i].get("gone", false):
			riders.erase(i)
			continue
		var p: Dictionary = slot[i]
		var r: Dictionary = slot[riders[i]]
		if r.get("gone", false):              # out of sight; the duke's program still ends the scene
			if p.pc >= p.prog.size() - 1 or i != 6: _vanish(p, true)
			else: p.node.visible = false
			riders.erase(i)
			continue
		if number == 525:                     # they come into sight one after the other
			r.node.visible = r.pos.x > 100.0
			p.node.visible = r.pos.x > 100.0
		p.pos = r.pos + Vector3(0, 0, 8.0)
		p.prev = r.prev + Vector3(0, 0, 8.0)

# The nook with the chest beside the stairs between 483 and 488 (it lies in 488 on the maps of the original, its ground belongs to 483): the ledge above it and the nook count as 483, or the chest would be a mere picture
const NOOK := Rect2(388, -200, 80, 40)
func _over_the_border() -> int:
	if scape != null and number in [483, 488] and scape.has(483) and scape.has(488) and grounded and leaving == "" and walk_left == 0 and talk_mode == "" and not held:
		var by: Vector3 = scape.shift(483) if number == 488 else Vector3.ZERO
		if NOOK.has_point(Vector2(pos.x - by.x, pos.y - by.y)): return 483 if number == 488 else 0
	return super()

func _chest_ahead() -> Dictionary:       # 483: the shelf with the chest rises towards the rock behind it, he stands up to 13 higher than the chest
	var c := super()
	if not c.is_empty() or number != 483 or not grounded: return c
	var was: float = pos.z
	pos.z = clampf(pos.z, 0.0, 86.0) if absf(pos.z - 86.0) < 9.0 else pos.z
	c = super()
	pos.z = was
	return c

func _condition(n: int, d: Dictionary) -> bool:
	var c := Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))
	var in_: bool = walk_left == 0 and leaving == "" and talk_mode == "" and grounded
	match n:
		103: return in_ and number == 488 and c.x in [31, 32] and c.y in [10, 11]                  # 488: at the end of the landing stage
		104: return in_ and number == 525 and pos.z > 235.0 and c.x >= 36 and c.y <= 32           # 525: on top of the rock
		109: return in_ and number == 486 and c.x >= 29 and c.y == 33 and pos.z > 235.0           # 486: under way on the bridge
		110: return not rival.is_empty() and rival.health < 0x6400      # he gives in long before he falls
	return super(n, d)

# ---- Zak ------------------------------------------------------------------------------------------------------------------
var flight := {}                          # {d, from, to, n, of, then}: he flies there
var rival: Dictionary = {}                # the enemy he is in 492
func _wings(d: Dictionary) -> void:
	d.soar = true
	if d.clip != "Fly" and d.get("ap") and d.ap.has_animation("Fly"):
		d.ap.get_animation("Fly").loop_mode = Animation.LOOP_LINEAR
		d.ap.play("Fly", 0.2)
		d.clip = "Fly"

func _glide_to(d: Dictionary, to: Vector3, passes: int, then := Callable()) -> void:
	flight = {"d": d, "from": d.pos, "to": to, "n": 0, "of": int(passes / TEMPO), "then": then}
	d.grav = false

func _fly_zak() -> void:
	for i in [1, 3]: if number in [486, 492] and slot.has(i) and slot[i].get("soar", false): _wings(slot[i])
	if flight.is_empty(): return
	var f := flight
	f.n += 1
	f.d.prev = f.d.pos
	f.d.pos = f.from.lerp(f.to, smoothstep(0.0, 1.0, float(f.n) / f.of))
	if f.n < f.of: return
	flight = {}
	if f.then.is_valid(): f.then.call()

func _ready_zak() -> void:                # his programs wait until he has flown where the scene sends him; in 492 the fight begins where he is made hostile
	flight = {}
	rival = {}
	axe = {}
	for i in [1, 2, 3]:
		if not slot.has(i) or slot[i].get("kind", "") != "person": continue
		var prog := []
		for c in slot[i].prog:
			if c[0] in ["PlaySound", "SpecialAI"]: continue
			if c[0] == "MakeHostile":
				prog.append(["Fight"])
				continue
			if number == 492 and c[0] == "MoveNoClip": continue
			prog.append(c)
			if c[0] == "TriggerCutscene" and int(c[1]) in [248, 249, 253, 254]: prog.append(["Glide"])
		if number == 486: prog = prog.filter(func(c): return not (c[0] == "MoveRelative" and int(c[1]) == 12) and not (c[0] == "Pause" and int(c[1]) == 30))
		slot[i].prog = prog

func _zak_fights(d: Dictionary) -> void:
	var before := foes.size()
	_spawn_foe(assets_base, ["castle_folk/Zak.glb", 133, d.pos.x, d.pos.y, d.pos.z, d.face, 220, 15, 30], 900)
	if foes.size() == before: return
	rival = foes[-1]
	_scene_song("47", true)
	d.node.visible = false
	d.on = false
	print("destel: Zak fights, health ", rival.health)
	rival.chase = true
	_act(rival, "Soar")                       # his special program there ($20): he begins with it

# How he fights (EnemyAI_Zak_A $1ACD02, watched state by state in the running original 2026-12-31).  Besides his strokes (route.gd ZAK_MOVES):
#   Throw          64 .. 128 before him, 17 of 1000: he stands, throws the moon axe at pass 15 (harm 20, straight on, 4 units a pass there), has it again and is ready at pass 60
#   Soar, Dive     48 .. 112 away on any side, 17 of 1000, at the beginning and after EVERY blow he took: up 124 units, over Nigel, and down on him.  He keeps over him until 64 or 88 above his head, from there he falls straight:
#                  whoever steps aside then is not hit.  Its times are a third longer here, as Nigel is slower (TEMPO)
const ZAK := 133
const SOARS := 41.0                       # 31 passes there
const SOAR_HIGH := 124.0
const FALLS := 0.30                       # units per pass and pass
const STAGGERS := 20.0
const AXE_FLIES := 3.0
var axe := {}                             # the thrown one: n = node, at, way, f

func _begin(d: Dictionary, to: Vector2) -> bool:
	if d.type != ZAK: return super(d, to)
	if safe > 0 or absf(pos.z - d.floor) > 34.0: return false
	var a := _ahead(d, to)
	var span := maxf(absf(to.x), absf(to.y))
	if a.x >= 64.0 and a.x <= 128.0 and a.y <= 16.0 and axe.is_empty() and (only_move == "Throw" or dice.randf() < 0.017):
		_commit_face(d)
		_act(d, "Throw")
		return true
	if span > 48.0 and span <= 112.0 and (only_move == "Soar" or dice.randf() < 0.017):
		_act(d, "Soar")
		return true
	return super(d, to)

func _act(d: Dictionary, what: String) -> void:
	super(d, what)
	if d.get("type", 0) != ZAK: return
	if what == "Hit": d.air = d.pos.z > d.floor      # struck on his way up: he sinks while he staggers
	if testing and what in ["Throw", "Soar", "Dive"]: print("zak: pass %d %s, health %d" % [pass_no, what, int(d.health) / 256])
	if what == "Soar":
		d.up = maxf(0.0, d.pos.z - d.floor)
		d.from_up = d.up
		d.sinks = 0.0
	elif what == "Dive":
		d.lets_go = 64.0 if dice.randf() < 0.5 else 88.0
		_play("fall")

func _down(d: Dictionary) -> bool: return d.get("type", 0) == ZAK and d.act in ["Soar", "Dive"] and d.get("up", 0.0) > 34.0 or super(d)      # out of reach

func _move_foe(d: Dictionary, to: Vector2) -> void:
	if d.get("type", 0) != ZAK or not d.act in ["Throw", "Soar", "Dive"]:
		super(d, to)
		if d.get("type", 0) == ZAK and d.act == "Hit" and d.f >= STAGGERS and rival == d: _act(d, "Soar")
		return
	match d.act:
		"Throw":
			d.pos.z = d.floor
			if d.f == 15.0: _throws_axe(d)
			if d.f >= 60.0:
				_act(d, "Stand")
				d.wait = 0
		"Soar":
			d.up = lerpf(d.from_up, SOAR_HIGH, d.f / SOARS)
			d.face = lerp_angle(d.face, atan2(to.x, to.y), 0.14)
			if int(d.f) % 14 == 7: _play("sword")
			if d.f >= SOARS: _act(d, "Dive")
			d.pos.z = d.floor + d.up
		"Dive":
			d.sinks += FALLS
			var over: bool = d.up > pos.z - d.floor + d.lets_go
			if over and leaving == "":
				var at := Vector2(d.pos.x, d.pos.y).move_toward(Vector2(pos.x, pos.y), 9.0)
				d.pos.x = at.x
				d.pos.y = at.y
				var g = _foe_top(at.x, at.y)
				if g != null and absf(float(g) - d.floor) > 0.01:
					d.up += d.floor - float(g)
					d.floor = float(g)
			d.up = maxf(0.0, d.up - d.sinks)
			d.pos.z = d.floor + d.up
			if not d.done and absf(d.pos.x - pos.x) < 16.0 and absf(d.pos.y - pos.y) < 16.0 and d.pos.z < pos.z + 31.0 and pos.z < d.pos.z + d.height:
				if _untouchable():
					d.done = true
					_narrow(d)
				elif _hurt(d): d.done = true
			if d.up > 0.0: return
			_play("land")
			impact.dust(_at(d.pos.x, d.pos.y, d.floor))
			_blow(0, 0.05, 0.3, 0.5, 0.12)
			var away := Vector2(d.pos.x - pos.x, d.pos.y - pos.y)
			var under := absf(away.x) < 17.0 and absf(away.y) < 17.0
			_act(d, "Stand")
			d.wait = 0
			if under: d.push = (away.normalized() if away.length() > 1.0 else -Vector2(sin(d.face), cos(d.face))) * 7.0      # beside him, not in him

func _throws_axe(d: Dictionary) -> void:
	var n := _model(assets_base, {"file": "game/near/castle_folk/Zak_Axe.glb"})
	if n == null: return
	world.add_child(n)
	var way := Vector2(sin(d.face), cos(d.face))
	axe = {"n": n, "way": way, "at": Vector3(d.pos.x + way.x * 24.0, d.pos.y + way.y * 24.0, d.floor + 17.0), "f": 0, "of": d.duplicate()}
	axe.of.stats = [d.stats[0], 20, 0]        # AttackStrength $1400
	n.position = _at(axe.at.x, axe.at.y, axe.at.z)
	_play("throw")

func _step_axe() -> void:
	if axe.is_empty(): return
	axe.f += 1
	axe.at += Vector3(axe.way.x, axe.way.y, 0.0) * AXE_FLIES
	var p: Vector3 = axe.at
	axe.of.pos = Vector3(p.x - axe.way.x * 8.0, p.y - axe.way.y * 8.0, p.z)      # he is thrown back from the axe
	axe.n.position = _at(p.x, p.y, p.z)
	axe.n.rotation.y -= 0.42
	var ground = _cell_top(p.x, p.y)
	var hit: bool = absf(p.x - pos.x) < 16.0 and absf(p.y - pos.y) < 16.0 and p.z > pos.z - 4.0 and p.z < pos.z + 34.0
	if hit and _untouchable():
		if not axe.has("missed"): _narrow(axe.of)
		axe.missed = true
		hit = false
	elif hit: _hurt(axe.of)
	if not hit and axe.f < 110 and ground != null and ground < p.z and leaving == "" and not rival.is_empty(): return
	if ground != null and not hit: _play("clang")
	impact.dust(_at(p.x, p.y, p.z))
	axe.n.queue_free()
	axe = {}

func _show_foe(d: Dictionary, now: float) -> void:
	if d.get("type", 0) != ZAK or not d.act in ["Throw", "Soar", "Dive", "Attack"]: return super(d, now)
	var clip := "Attack" if d.act in ["Throw", "Attack"] else "Fly"
	var f := 0.0
	match d.act:
		"Throw": f = remap(now, 0.0, 15.0, 4.0, 35.0) if now < 15.0 else remap(now, 15.0, 60.0, 35.0, d.long.Attack - 1.0)      # the axe leaves the hand of the clip at 35, is there again at 87
		"Attack": f = remap(now, 0.0, 15.0, 5.0, 30.0) if now < 15.0 else minf(34.5, remap(now, 15.0, 19.0, 30.0, 34.5)) if now < 23.0 else remap(now, 23.0, 30.0, 34.5, 22.0)      # a stroke: he keeps the axe in his hand
		_: f = fposmod(now * (1.5 if d.act == "Soar" else 0.6), d.long.Fly)
	d.ap.play(clip)
	d.ap.seek(clampf(f, 0.0, d.long[clip] - 0.5) / 60.0, true)

func _zak_down() -> void:
	if rival.is_empty(): return
	var z: Dictionary = slot[3]
	z.pos = Vector3(rival.pos.x, rival.pos.y, rival.floor)
	z.prev = z.pos
	z.face = atan2(pos.x - z.pos.x, pos.y - z.pos.y)
	z.on = true
	z.node.visible = true
	foes.erase(rival)
	rival.node.queue_free()
	if rival.has("cloud"): rival.cloud.queue_free()
	rival = {}

func _duke_says(lines: Array, d: Dictionary, then := Callable()) -> void: call("_lines", lines, d, then)      # mercator.gd
func _scene(n: int, d: Dictionary) -> void:
	match n:
		233:
			cam_scene = Vector2(4, -24)
			_duke_says(["0770", "0771", "0772", "0773", "0774"], d)
		234: if slot.has(2): pass                 # the raft is out of sight
		235:
			cam_scene = Vector2(38, -30)
			_duke_says(["0775"], {})
		236:
			cam_scene = Vector2(24, -26)
			_duke_says(["0776", "0777"], d)
		237: _duke_says(["0778"], {})
		247:                                      # 486: Zak comes over the bridge from the south, 48 above it
			d.stiff = true
			d.grav = false
			d.foot = false
			d.fly = true
			d.pos.z = 288.0
			d.prev = d.pos
			_wings(d)
		248: _duke_says(["078A", "078B", "078C", "078D", "078E"], d, func(): _glide_to(d, d.pos + Vector3(0, 47, -47), 47))
		249:                                      # he shoots at him, stops 40 before him, and flies off when all is said (measured beside the original 2026-12-31; he glided away from him, to the south)
			_glide_to(d, Vector3(504, 576, 241), 20, func(): _duke_says(["078F", "0790", "0791", "0792", "0793"], d, func(): _glide_to(d, d.pos + Vector3(0, 40, 128), 64)))
		250:                                      # 492: he is spoken to
			_duke_says(["0794", "0795"], d, func(): temp["1.0"] = true)
		251: pass
		252:                                      # beaten: he gives the Eye of Gola (flag of the fight 39.0, set by the program)
			_zak_down()
			held = true
			var z: Dictionary = slot[3]
			_duke_says(["0796", "0797"], z, func():
				texts["GOLA"] = {"t": "Got the Eye of Gola."}
				_bag("gola_eye", 1)
				_play("found")
				_duke_says(["GOLA"], {}, func(): _duke_says(["0798", "0799"], z)))
		253:                                      # he takes his place 80 units before him; in the original he walks right through Nigel, here he flies over him (2026-12-31)
			d.face = atan2(pos.x - d.pos.x, pos.y - d.pos.y)
			var to := Vector3(d.pos.x, d.pos.y + 80.0, 144.0)
			_wings(d)
			_glide_to(d, d.pos.lerp(to, 0.5) + Vector3(0, 0, 58), 34, func(): _glide_to(d, to, 34, func():
				d.soar = false
				d.clip = ""
				_walks(d, false)))
		254:
			var z: Dictionary = slot[3]
			_wings(z)
			_glide_to(z, z.pos + Vector3(0, 0, 128), 64, func(): _vanish(z, true))
		_: super(n, d)
