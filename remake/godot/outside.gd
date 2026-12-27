extends "res://hands.gd"
# The outdoor rooms with hands (2026-12-25): chests that open, signposts that can be read, and a body for what stands there (signposts, statue of the goddess, sacred trees: he walked through them, user 2026-12-25).
# rooms/out<N>.json "fixed": {"kind": "chest" | "sign" | "body" | "switch" | "board", "at": [x, y, z], ...}: chest: dir, content, nr (as in the shrines); sign: line (number of the text in the player's game);
# body: half, tall; switch and board (464): the board shows when the switch is stepped on and goes up and down between "low" and its place.   The models of signs, statues and trees are ordinary items.
const SIGN_HALF := 5.0
const SIGN_TALL := 34.0
const REST := 20                      # passes the board waits at each end
var signs: Array = []                 # {"pos", "line"}
var boards: Array = []
var steps: Array = []                 # 430, the way up to Kado: stones that hang in the air ("stone"), one that glides to and fro ("glide", MoveUntilCollision / Turn180), a ball of spikes that goes up and down ("spikes")

func _add_people(base: String) -> void:
	steps.clear()
	to_come = []
	fought = false
	super(base)
	var k := 200                          # slots of our own, behind those of the original
	for f in data.get("fixed", []):
		if f.has("flag") and not _flag(str(f.flag)): continue      # only from this flag of the story on (712: the sword in the well of the freed town)
		if f.has("until") and _flag(str(f.until)): continue      # or only until then (459: the boulder before the tunnel)
		if on_the_way and f.kind == "chest": late.append(_fix.bind(base, f, k))      # one after the other in the next passes, their pictures stand there already
		else: _fix(base, f, k)
		k += 1
	if scape != null:                     # a bush on the lawn he walks on stops him and carries him when he jumps onto it (user 2026-12-25); closed cells and those as high as the bush need nothing
		k = 400
		for q in scape.shrubs_near(Vector2(scape.off.x, scape.off.y) - Vector2(200, 200), Vector2(1400, 1400)):
			var x: float = q[0] - scape.off.x
			var y: float = q[1] - scape.off.y
			var c = cells.get(Vector2i(floori(x / 16.0), floori(y / 16.0)))
			if c == null or c[1] or absf(c[0] - (q[2] - scape.off.z)) > 6.0: continue
			_fix(base, {"kind": "body", "at": [x, y, c[0]], "half": 6.0 * q[4], "tall": 16.0}, k)
			k += 1

# chests that are not there yet, "shows": "foes" = once all enemies are down (571), "14.2" = with this flag, set by a switch (566), "step" = once he stands on the place "step" [x, y, z of his feet]
# (592: on the head of the stone bear of Massan, from the head of a villager or a bear on the dog; hidden switch 81 of the original, flag 1.0, so it is hidden again when he comes back)
var to_come: Array = []                     # [base, entry, number]
var fought := false
func _wait_for_chests() -> void:
	if to_come.is_empty() or talk_mode != "": return
	if _alive() > 0: fought = true
	for q in to_come.duplicate():
		var f: Dictionary = q[1]
		var how := str(f.shows)
		if (fought and _alive() == 0) if how == "foes" else (grounded and Vector2(pos.x - f.step[0], pos.y - f.step[1]).length() < 14.0 and absf(pos.z - f.step[2]) < 1.5) if how == "step" else _flag(how):
			to_come.erase(q)
			_fix(q[0], f.merged({"shows": ""}, true), q[2])
			_play("secret")

func _fix(base: String, f: Dictionary, nr: int) -> void:
	var how := str(f.get("shows", ""))
	if how != "" and (how in ["foes", "step"] or not _flag(how)):
		to_come.append([base, f, nr])
		return
	var p := Vector3(f.at[0], f.at[1], f.at[2])
	var kind := str(f.kind)
	var half: float = {"chest": 8.0, "sign": SIGN_HALF, "switch": 8.0, "board": 8.0}.get(kind, float(f.get("half", 8.0)))
	var tall: float = {"chest": 16.0, "sign": SIGN_TALL, "switch": 2.0, "board": 16.0}.get(kind, float(f.get("tall", 48.0)))
	var d := {"kind": "thing", "i": nr, "type": {"chest": 18, "switch": 84, "board": 89}.get(kind, 0), "pos": p, "prev": p, "home": p, "half": half, "tall": tall, "height": tall, "dir": int(f.get("dir", 0)), "face": 0.0, "speed": 1.0, "prog": [["Pause", 0]], "pc": 0,
		"left": -1.0, "on": true, "show": 1.0, "gone": false, "foe": false, "stats": [0, 1, 0], "grav": false, "fall": 0, "act": "", "lift": false, "door": false, "lock": "", "pressed": false, "flash": 0, "talk": -1, "talking": false, "mode": "thing"}
	things.append(d)
	slot[nr] = d
	match kind:
		"chest":
			_add_chest(d, int(f.content), int(f.nr))
			d.node.position = _at(p.x, p.y, p.z)
			d.node.rotation.y = PI / 2 if d.dir % 2 else 0.0
		"stone", "glide", "spikes":
			d.node = Node3D.new()             # its picture stands in the land for good (items of the room), to be seen from the rooms before and behind
			world.add_child(d.node)
			d.fly = true
			if kind != "spikes": d.step = 8.5      # a stone half a step higher than the one beside it: he walks up, no jump round the corner (user 2026-12-26, 430)
			d.type = {"stone": 21, "glide": 89, "spikes": 73}[kind]
			if kind == "stone": return
			d.to = Vector3(f.to[0], f.to[1], f.to[2]) if kind == "glide" else Vector3(p.x, p.y, float(f.low))
			d.back = false
			if kind == "spikes":
				d.foe = true
				d.stats = [255, 2, 0]
			d.key = [number, nr]
			d.up = tall if kind == "glide" else 0.0
			d.land = land_movers.get([number, roundi(p.x), roundi(p.y)])
			if step_was.has(d.key):           # it goes on where he left it
				d.pos = step_was[d.key][0]
				d.prev = d.pos
				d.back = step_was[d.key][1]
			steps.append(d)
		"sign":
			signs.append({"pos": p, "line": str(f.line)})
		"switch", "board":
			var holder := Node3D.new()
			world.add_child(holder)
			d.node = holder
			for file in (["Switch_Round", "Switch_Round_On"] if f.has("round") else ["Switch_Square", "Switch_Square_On"] if kind == "switch" else [str(f.file)]):
				var n := _model(base, {"file": "shrine_movers/%s.glb" % file})
				if n == null: continue
				holder.add_child(n)
				if kind == "board": n.position.y = tall
				elif holder.get_child_count() > 1: n.visible = false
			holder.position = _at(p.x, p.y, p.z)
			if kind == "board":
				d.on = false
				d.low = float(f.low)
				d.way = -1.0
				d.rest = 0
				d.still = f.has("shown")       # 461: it hangs there for all to see and only begins to move with the switch
				d.on = d.still
				holder.visible = d.still
			boards.append(d)

func _update_npcs() -> void:
	_wait_for_chests()
	_update_carry()
	_update_chests()
	super()
	if talk_mode == "":
		_update_boards()
		_update_steps()

var land_movers := {}                 # [room, x, y] -> the picture of what moves (430)
var step_was := {}
func _put_item(k: int, i: Array) -> void:
	super(k, i)
	if not i[1] is String and scape.parts.has(k) and str(i[0]).get_file() in ["Platform_Earth.glb", "Spike_Ball_Small.glb"]: land_movers[[k, roundi(i[1]), roundi(i[2])]] = scape.parts[k].get_child(-1)

func _update_steps() -> void:
	for d in steps:
		if not d.on or not is_instance_valid(d.node): continue
		step_was[d.key] = [d.pos, d.back]
		d.prev = d.pos
		var goal: Vector3 = d.home if d.back else d.to
		var way: Vector3 = goal - d.pos
		if way.length() < 0.01:
			d.back = not d.back
			continue
		if not _shift(d, way.limit_length(TEMPO)) and d.type == 89: d.back = not d.back      # something in its way: it turns round
		if d.foe and absf(pos.x - d.pos.x) < d.half + HALF - 2.0 and absf(pos.y - d.pos.y) < d.half + HALF - 2.0 and pos.z < d.pos.z + d.tall and pos.z + 30.0 > d.pos.z: _hurt(d)

func _update_boards() -> void:
	for d in boards:
		if d.type == 84:
			if not d.pressed and _on_top(d):
				_press(d, true)
				for b in boards:
					if b.type == 89:
						b.on = true
						b.still = false
						b.node.visible = true
			continue
		if not d.on or d.still: continue
		d.prev = d.pos
		if d.rest > 0:
			d.rest -= 1
			continue
		var to: float = d.low if d.way < 0.0 else d.home.z
		var step := clampf(to - d.pos.z, -TEMPO, TEMPO)
		if absf(step) < 0.01:
			d.way = -d.way
			d.rest = REST
		else:
			_shift(d, Vector3(0, 0, step))      # whoever stands on it goes along; he is in its way below: it waits

func _process(dt: float) -> void:
	super(dt)
	for d in steps:
		if not is_instance_valid(d.node) or not is_instance_valid(d.land): continue
		var q: Vector3 = d.prev.lerp(d.pos, Engine.get_physics_interpolation_fraction())
		d.land.global_position = world.to_global(_at(q.x, q.y, q.z + d.up))
	for d in boards:
		if d.type == 89 and d.on:
			var p: Vector3 = d.prev.lerp(d.pos, Engine.get_physics_interpolation_fraction())
			d.node.position = _at(p.x, p.y, p.z)

# ---- signposts ---------------------------------------------------------------------------------------------------------
func _post_ahead() -> Dictionary:
	if not grounded or carry_act != "": return {}
	for s in signs:
		var to := Vector2(s.pos.x - pos.x, s.pos.y - pos.y)
		if to.length() < 30.0 and absf(s.pos.z - pos.z) < 20.0 and to.normalized().dot(Vector2(sin(facing), cos(facing))) > 0.4: return s
	return {}

func _person_ahead() -> bool:
	return not _post_ahead().is_empty() or super()

func _try_talk() -> void:
	var s := _post_ahead()
	if s.is_empty():
		super()
		return
	facing = atan2(s.pos.x - pos.x, s.pos.y - pos.y)
	texts["SIGN"] = {"t": _turned(str(texts.get(s.line, {}).get("t", "")))}
	talk_npc = {}
	talk_entry = {"lines": ["SIGN"]}
	talk_queue = ["SIGN"]
	talk_asked = false
	_next_message()

# The arrows of the original are meant for its one fixed view (up left = west).  Here the camera turns freely, so every arrow is turned to where that way lies on the screen now.
const OLD := {"↖": Vector2(-1, 0), "↗": Vector2(0, -1), "↘": Vector2(1, 0), "↙": Vector2(0, 1)}
const NOW := ["→", "↗", "↑", "↖", "←", "↙", "↓", "↘"]
func _turned(t: String) -> String:
	var a := deg_to_rad(yaw)
	var fwd := Vector2(-sin(a), -cos(a))
	var right := Vector2(cos(a), -sin(a))
	var out := []
	for line in t.replace("{WaitInput}", "").split("{SoftNewLine}", false):
		var arrow := ""
		var words := ""
		for ch in line:
			if OLD.has(ch): arrow = NOW[posmod(roundi(atan2(OLD[ch].dot(fwd), OLD[ch].dot(right)) / (PI / 4.0)), 8)]
			else: words += ch
		out.append((arrow + "  " if arrow != "" else "") + words.strip_edges())
	return "\n".join(out)
