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
const FLOATS := 5.0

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

func _remember(c: Dictionary, how: String) -> void:
	super(c, how)
	if not str(c.key).begins_with("lying/") or how != "empty": return
	c.at.on = false
	if c.box.item == "mars_stone": journey.ring = "mars_stone"      # there is only one ring yet: he wears it at once

func _fix(base: String, f: Dictionary, nr: int) -> void:
	var kind := str(f.kind)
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
		slot[raft].pos.z = LAKE + FLOATS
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
	super()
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

func _condition(n: int, d: Dictionary) -> bool:
	var c := Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))
	var in_: bool = walk_left == 0 and leaving == "" and talk_mode == "" and grounded
	match n:
		103: return in_ and number == 488 and c.x in [31, 32] and c.y in [10, 11]                  # 488: at the end of the landing stage
		104: return in_ and number == 525 and pos.z > 235.0 and c.x >= 36 and c.y <= 32           # 525: on top of the rock
		109: return in_ and number == 486 and c.x >= 29 and c.y == 33 and pos.z > 235.0           # 486: under way on the bridge
		110: return slot.has(3) and slot[3].has("health") and slot[3].health < 0x6400
	return super(n, d)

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
		_: super(n, d)
