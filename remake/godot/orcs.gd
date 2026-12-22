extends "res://training.gd"
# Orc ground (2026-12-22, user: a room of its own beside the slimes, three orcs): through the gate in the west fence of the training ground.
# Numbers of the original (EnemyStats $01B6F0, read from the ROM): type 4 yellow health 4 gold 2 attack 2, type 5 dark red 5 / 4 / 4,
# type 6 light red 8 / 6 / 6. Hits needed = health as with the slimes (one original stroke = 256 + 0..95). The blow takes HALF the original
# attack (attack x 128 of 1024): the original subtracts the armour, Nigel has none here, and the light red one would end 4 hearts at once.
# Behaviour: own, not read from EnemyAI_Orc1 $1A4CD6 yet: he notices Nigel, stamps towards him, only one blows at a time, the wind-up of
# the clip Attack (35 passes) is the warning. Last hit: clip Fall (knees, face down, flat on the belly), a dust cloud rises where he lies,
# he is gone in it and the money bag is left (user 2026-12-22).
const ORC_FILES := {4: "Orc_yellow", 5: "Orc_dark_red", 6: "Orc_light_red"}
const ORC_STATS := {4: {"health": 4, "power": 2, "gold": 2}, 5: {"health": 5, "power": 4, "gold": 4}, 6: {"health": 8, "power": 6, "gold": 6}}
const ORC_PLACES := [[4, 11, 6], [5, 17, 12], [6, 9, 13]]
const ORC_LONG := {"Stand": 120.0, "Walk": 74.0, "Attack": 96.0, "Hit": 36.0, "Fall": 150.0}
const BLOW_AT := 47.0                 # attack_hit_frame of the GLB: the blade lands
const TURN_UNTIL := 30.0              # he turns to Nigel during the wind-up until then, after that the blow is settled
const BLOW_BOX := {"back": 4.0, "front": 44.0, "side": 18.0}
const ORC_SPEED := 0.30               # units per pass; the clip walks 9.09 units in 74 frames, so it plays 2.4 times as fast
const STRIDE := 9.09 / 74.0
const ORC_NOTICE := 170.0
const BLOW_FROM := 38.0               # so near he starts the blow
const FLAT := 104.0                   # Fall: he lies flat
const CLOUD_AT := 100.0               # the dust rises as he hits the floor flat
const GONE_AT := 22.0                 # passes into the cloud when he is no longer there
const BAG_AT := 44.0                  # passes into the cloud when the bag is seen
const ORC_AGAIN := 900                # passes until a fallen orc comes back

class Cloud extends Node3D:
	# a big dust cloud that rises and thins out (the small one of impact.gd is for steps and blows)
	const LONG := 80.0
	const PUFFS := 18
	var t := 999.0
	var puffs := MultiMesh.new()
	var mat := StandardMaterial3D.new()
	var kind: Array[Vector4] = []      # turn, reach, size, rise
	func _init() -> void:
		var q := QuadMesh.new()
		q.size = Vector2(2.0, 2.0)
		puffs.transform_format = MultiMesh.TRANSFORM_3D
		puffs.mesh = q
		puffs.instance_count = PUFFS
		var g := Gradient.new()
		g.set_color(0, Color(1, 1, 1, 0.9))
		g.set_color(1, Color(1, 1, 1, 0.0))
		g.add_point(0.5, Color(1, 1, 1, 0.5))
		var tex := GradientTexture2D.new()
		tex.gradient = g
		tex.fill = GradientTexture2D.FILL_RADIAL
		tex.fill_from = Vector2(0.5, 0.5)
		tex.fill_to = Vector2(1.0, 0.5)
		mat.albedo_texture = tex
		mat.albedo_color = Color(0.93, 0.80, 0.60, 0.95)
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
		mat.billboard_keep_scale = true
		mat.proximity_fade_enabled = true
		mat.proximity_fade_distance = 0.12
		var inst := MultiMeshInstance3D.new()
		inst.multimesh = puffs
		inst.material_override = mat
		inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		inst.custom_aabb = AABB(Vector3.ONE * -60.0, Vector3.ONE * 120.0)
		add_child(inst)
		visible = false
	func start(at: Vector3, chance: RandomNumberGenerator) -> void:
		position = at
		t = 0.0
		kind.clear()
		for i in PUFFS:
			var inner := i % 3 == 0
			kind.append(Vector4(TAU * (i + chance.randf_range(-0.35, 0.35)) / PUFFS, chance.randf_range(2.0, 8.0) if inner else chance.randf_range(12.0, 24.0),
				chance.randf_range(8.0, 11.0) if inner else chance.randf_range(5.0, 8.0), chance.randf_range(10.0, 20.0) if inner else chance.randf_range(3.0, 9.0)))
		tick()
	func tick() -> void:
		t += 1.0
		visible = t < LONG
		if not visible:
			return
		var part := clampf(t / LONG, 0.0, 1.0)
		var way := 1.0 - pow(1.0 - part, 3.0)
		mat.albedo_color.a = 0.95 * smoothstep(0.0, 0.06, part) * (1.0 - smoothstep(0.35, 1.0, part))
		for i in kind.size():
			var size: float = kind[i].z * lerpf(0.55, 1.6, way)
			var out := Vector3(sin(kind[i].x), 0, cos(kind[i].x)) * lerpf(3.0, kind[i].y, way)
			puffs.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3(size, size * 0.8, size)), out + Vector3.UP * (size * 0.6 + kind[i].w * way)))

func _build_training() -> Array:
	var plane := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(90, 90) * CELL
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = GROUND            # trodden circle, the path comes from the gate in the east
	pm.material = m
	plane.mesh = pm
	plane.position.y = FLOOR
	world.add_child(plane)
	var items := []
	var fence := func(at: Vector2, yaw: float, n: int): items.append({"file": "massan_square/%s.glb" % ("FenceB" if n % 2 else "Fence"), "at": at, "yaw": yaw})
	for x in range(4, 24):
		fence.call(Vector2(x * 16 + 8, 24), 0.0, x)
		fence.call(Vector2(x * 16 + 8, 296), 180.0, x)
	for y in range(2, 18):
		fence.call(Vector2(56, y * 16 + 8), 90.0, y)
		if y not in [9, 10]:              # the gate back to the slimes
			fence.call(Vector2(392, y * 16 + 8), -90.0, y)
	items.append({"file": "massan_square/FenceCorner.glb", "at": Vector2(56, 296), "yaw": -90.0})
	items.append({"file": "massan_square/FenceCorner.glb", "at": Vector2(56, 24), "yaw": 180.0})
	items.append({"file": "massan_square/FenceCorner.glb", "at": Vector2(392, 24), "yaw": 90.0})
	items.append({"file": "massan_square/FenceCorner.glb", "at": Vector2(392, 296), "yaw": 0.0})
	var r := RandomNumberGenerator.new()
	r.seed = 23
	for p in [[1, 1], [0.2, 4.4], [1.5, 7.6], [-0.4, 10.8], [1.1, 13.4], [0.3, 16.4], [1.6, 19.2], [4.2, -1.3], [7, -0.5], [10, -1.7], [13.2, -0.6], [16, -1.6], [19, -0.5], [22.4, -1.8], [25.8, 0.6],
			[3.4, 20.8], [6.6, 20.2], [9.4, 21.5], [12.2, 20.4], [15, 21.3], [18, 20.5], [21.2, 21.4], [24.6, 20.6], [26.4, 3.4], [27.4, 6.2], [26.6, 13.6], [27.6, 16.8], [25.9, 18.6],
			[-2.6, 2], [-3, 7.6], [-2.4, 13.4], [-1.8, 19.8], [30, 2], [31, 8], [30.4, 12.8], [29.6, 17.4]]:
		items.append({"file": "massan_square/Pine.glb", "at": Vector2(p[0], p[1]) * 16, "yaw": r.randf_range(0, 360), "size": r.randf_range(1.15, 1.75)})
	for x in range(-4, 34):
		for y in range(-4, 24):
			var inside := x >= 4 and x <= 23 and y >= 2 and y <= 17
			cells[Vector2i(x, y)] = [0.0 if inside else 80.0, not inside]
	for x in range(24, 30):
		for y in [9, 10]:
			cells[Vector2i(x, y)] = [0.0, false]
	for c in [[5, 3], [6, 3], [22, 16], [21, 16], [22, 15], [5, 16], [14, 3], [15, 3]]:
		items.append({"file": SHRUB, "at": Vector2(c[0] * 16 + 8, c[1] * 16 + 8), "yaw": 0.0, "pos": Vector2(c[0], c[1])})
		cells[Vector2i(c[0], c[1])] = [16.0, true]
	_mark_hedges(items.filter(func(e): return e.file == SHRUB))
	for c in [[21, 3], [6, 15]]:
		items.append({"file": "massan_square/Pine.glb", "at": Vector2(c[0] * 16 + 8, c[1] * 16 + 8), "yaw": r.randf_range(0, 360)})
		cells[Vector2i(c[0], c[1])] = [48.0, true]
	return items

func _solid(_p: Vector3) -> bool:
	return false                          # no rock here

var bags: Array[Dictionary] = []

func _spawn_foes(base: String) -> void:
	for p in ORC_PLACES:
		_new_orc(base, p[0], Vector3(p[1] * 16 + 8, p[2] * 16 + 8, 0))
	var t := OS.get_environment("LANDSTALKER_GODOT_ORCFALL")   # test aid: the first orc falls at this pass (pictures of the fall)
	if t != "":
		foes[0]["fall_at"] = int(t)

func _new_orc(base: String, kind: int, at: Vector3) -> void:
	var n := _load_glb(base.path_join("game/near/orc/%s.glb" % ORC_FILES[kind]))
	if n == null:
		return
	world.add_child(n)
	var ap := _find_player(n)
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var cloud := Cloud.new()
	world.add_child(cloud)
	var bag := _load_glb(base.path_join("money_bag/MoneyBag.glb"))
	if bag:
		world.add_child(bag)
		bag.visible = false
	var d := {"node": n, "ap": ap, "cloud": cloud, "bag": bag, "type": kind, "kind": "orc", "mode": "orc", "talk": -1, "talking": false, "height": 30.0,
		"pos": at, "prev": at, "home": at, "face": -PI / 2 + dice.randf_range(-0.8, 0.8), "health": 0, "act": "", "f": 0.0, "wait": 0, "dir": Vector2.ZERO,
		"push": Vector2.ZERO, "struck": -1, "since": 999, "tired": 0, "walk_f": 0.0, "chase": false, "fall_at": -1}
	foes.append(d)
	_wake(d)

func _wake(d: Dictionary) -> void:
	if d.kind != "orc":
		super(d)
		return
	d.health = ORC_STATS[d.type].health * 256
	d.node.visible = true
	d.since = 999
	_act(d, "Stand")
	npcs.append(d)

func _arrive_here() -> void:
	_arrive(Vector2(420, 160), Vector2(-1, 0), 30)   # through the gate in the east fence

func _pack() -> Dictionary:
	var j := super()
	j.from = "orcs"
	return j

func _power(d: Dictionary) -> int:
	return ORC_STATS[d.type].power * 128 if d.kind == "orc" else super(d)

func _down(d: Dictionary) -> bool:
	return d.act in ["Fall", "Gone", "Born"] or super(d)

func _act(d: Dictionary, what: String) -> void:
	if d.kind != "orc":
		super(d, what)
		return
	d.act = what
	d.f = 0.0
	if what == "Stand":
		d.wait = dice.randi_range(20, 60) if d.chase else dice.randi_range(60, 160)
	if what in ["Hit", "Fall"]:
		d.push *= 0.4                     # heavy: a blow moves him less than a slime

func _fell(d: Dictionary) -> void:
	if d.kind != "orc":
		super(d)
		return
	_act(d, "Fall")
	npcs.erase(d)

func _struck_look(d: Dictionary) -> void:
	if d.kind != "orc":
		super(d)
		return
	d.ap.play("Fall" if d.act == "Fall" else "Hit")
	d.ap.seek(3.0 / 60.0, true)

func _in_blow(d: Dictionary, at: Vector3) -> bool:
	var ahead := Vector2(sin(d.face), cos(d.face))
	var to := Vector2(at.x - d.pos.x, at.y - d.pos.y)
	return to.dot(ahead) > BLOW_BOX.back and to.dot(ahead) < BLOW_BOX.front and absf(to.cross(ahead)) < BLOW_BOX.side and at.z < d.pos.z + 24.0

func _move_foe(d: Dictionary, to: Vector2) -> void:
	if d.kind != "orc":
		super(d, to)
		return
	if d.fall_at >= 0 and pass_no >= d.fall_at and not _down(d):
		d.fall_at = -1
		d.health = 0
		_fell(d)
	var near := to.length() < ORC_NOTICE and leaving == "" and walk_left == 0
	match d.act:
		"Stand":
			d.face = lerp_angle(d.face, atan2(to.x, to.y), 0.06) if near else d.face
			d.wait -= 1
			if d.wait <= 0:
				var busy := foes.filter(func(o): return o.act == "Attack").size()
				d.chase = near
				if near and to.length() < BLOW_FROM + 6.0 and busy < ATTACKERS:
					_act(d, "Attack")
				elif near and to.length() >= BLOW_FROM:
					d.dir = to.normalized().rotated(dice.randf_range(-0.3, 0.3))
					_act(d, "Walk")
				elif near:
					_act(d, "Stand")              # someone else blows: he waits his turn, facing Nigel
				elif dice.randf() < 0.6:
					d.dir = Vector2.from_angle(dice.randi_range(0, 7) * PI / 4)
					_act(d, "Walk")
				else:
					_act(d, "Stand")
		"Walk":
			if d.chase:
				d.dir = d.dir.lerp(to.normalized(), 0.05).normalized()
			d.face = lerp_angle(d.face, atan2(d.dir.x, d.dir.y), 0.08)
			if _slide(d, d.dir * ORC_SPEED):
				d.walk_f += ORC_SPEED / STRIDE
			elif not d.chase:
				_act(d, "Stand")
			var busy := foes.filter(func(o): return o.act == "Attack").size()
			if (d.chase and to.length() < BLOW_FROM) or (d.chase and busy >= ATTACKERS and to.length() < 70.0) or d.f >= (200 if d.chase else 140) or (not near and d.chase):
				_act(d, "Stand")
				d.wait = 0 if busy < ATTACKERS else d.wait
		"Attack":
			if d.f < TURN_UNTIL:
				d.face = lerp_angle(d.face, atan2(to.x, to.y), 0.16)
			if d.f == BLOW_AT:
				impact.dust(Vector3(d.pos.x + sin(d.face) * 26.0 - ORIGIN.x, FLOOR, d.pos.y + cos(d.face) * 26.0 - ORIGIN.y))
				_blow(0, 0.03, 0.2, 0.4, 0.1)
				_play("land")
				if dodge_since <= NARROW and _in_blow(d, dodge_at):
					_narrow(d)                    # he rolled out of the place the axe now hits
				if _in_blow(d, pos):
					if _untouchable():
						_narrow(d)
					elif _hurt(d):
						d.tired = 60
			if d.f >= ORC_LONG.Attack:
				_act(d, "Stand")
				d.wait = dice.randi_range(40, 90)  # catches his breath: time for Nigel to strike
		"Hit":
			if d.f >= ORC_LONG.Hit:
				_act(d, "Stand")
				d.wait = dice.randi_range(8, 30)
		"Fall":
			if d.f == 76.0:
				_play("land")                     # the face hits the floor
				_blow(0, 0.03, 0.2, 0.3, 0.1)
			if d.f == CLOUD_AT:
				d.cloud.start(Vector3(d.pos.x - ORIGIN.x, FLOOR, d.pos.y - ORIGIN.y), dice)
				_play("foe_die")
				_blow(0, 0.05, 0.3, 0.5, 0.15)
			if d.f >= CLOUD_AT + GONE_AT:
				d.node.visible = false
			if d.f == CLOUD_AT + BAG_AT and d.bag:
				d.bag.visible = true
				d.bag_pos = d.pos + Vector3(sin(d.face) * 10.0, cos(d.face) * 10.0, 0)   # where his belly lay
				d.bag_f = 0.0
			if d.f >= CLOUD_AT + BAG_AT:
				d.act = "Gone"
		"Gone":
			if d.f >= ORC_AGAIN and Vector2(d.home.x - pos.x, d.home.y - pos.y).length() > 80.0 and _npc_at(d.home.x, d.home.y, 0.0, d) == null:
				d.pos = d.home
				d.prev = d.home
				d.cloud.start(Vector3(d.pos.x - ORIGIN.x, FLOOR, d.pos.y - ORIGIN.y), dice)
				_wake(d)
				d.act = "Born"
		"Born":
			if d.f >= 40: _act(d, "Stand")
	d.cloud.tick()
	_move_bag(d)

func _move_bag(d: Dictionary) -> void:
	if not d.has("bag_f") or d.bag == null or not d.bag.visible:
		return
	d.bag_f += 1.0
	var p: Vector3 = d.bag_pos
	var t: float = d.bag_f
	if d.has("taken"):
		# picked up: up and away, smaller
		var k := clampf((t - d.taken) / 18.0, 0.0, 1.0)
		d.bag.position = Vector3(p.x - ORIGIN.x, FLOOR + 30.0 * k, p.y - ORIGIN.y)
		d.bag.scale = Vector3.ONE * (1.0 - k)
		if k >= 1.0:
			d.bag.visible = false
			d.erase("taken")
			d.erase("bag_f")
		return
	var hop := 10.0 * maxf(0.0, sin(clampf(t / 22.0, 0.0, 1.0) * PI)) + 3.0 * maxf(0.0, sin(clampf((t - 22.0) / 12.0, 0.0, 1.0) * PI))
	d.bag.position = Vector3(p.x - ORIGIN.x, FLOOR + hop, p.y - ORIGIN.y)
	d.bag.scale = Vector3.ONE * (0.4 + 0.6 * smoothstep(0.0, 10.0, t))
	d.bag.rotation.y = d.face + 0.4
	if t > 20.0 and absf(p.x - pos.x) < 14.0 and absf(p.y - pos.y) < 14.0 and pos.z < 20.0:
		d.taken = t
		gold += ORC_STATS[d.type].gold
		_play("foe_hit")
		_show_hearts()
		if testing:
			print("orcs: pass %d bag of type %d taken, gold %d" % [pass_no, d.type, gold])

func _show_foe(d: Dictionary, now: float) -> void:
	if d.kind != "orc":
		super(d, now)
		return
	var clip: String = "Stand" if d.act in ["Born", "Gone"] else d.act
	var f: float
	match clip:
		"Stand": f = fposmod(now, ORC_LONG.Stand)
		"Walk": f = fposmod(d.walk_f, ORC_LONG.Walk)
		_: f = minf(now, ORC_LONG[clip])
	d.ap.play(clip)
	d.ap.seek(f / 60.0, true)

func _draw_foe(d: Dictionary, _p: Vector3) -> void:
	if d.kind != "orc":
		super(d, _p)
		return
	var s := 1.0
	if d.act == "Born":
		s = smoothstep(4.0, 30.0, d.f) * 0.98 + 0.02
	elif d.act == "Fall" and d.f > CLOUD_AT:
		s = 1.0 - 0.5 * smoothstep(CLOUD_AT + 6.0, CLOUD_AT + GONE_AT, d.f)   # sinks away inside the cloud
	d.node.scale = Vector3.ONE * s

func _exits() -> void:
	if pos.x < 380.0:
		armed = true
	elif pos.x > 400.0 and armed:
		_leave("res://training.tscn", Vector2(1, 0))

func _update_label() -> void:
	if label == null:
		return
	super()
	if label.text != "":
		label.text = label.text.replace("Training ground", "Orc ground").replace("Through the cave: back to Massan", "Through the gate in the east: back to the slimes")
