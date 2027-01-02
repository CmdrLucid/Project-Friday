extends "res://training.gd"
# Orc ground (2026-12-22, user: a room of its own beside the slimes, three orcs): through the gate in the west fence of the training ground.
# Numbers of the original (EnemyStats $01B6F0, read from the ROM): type 4 yellow health 4 gold 2 attack 2, type 5 dark red 5 / 4 / 4,
# type 6 light red 8 / 6 / 6. Hits needed = health as with the slimes (one original stroke = 256 + 0..95). The blow uses the original strength
# (attack x 256 before armour).
# Behaviour since 2026-12-26 from EnemyAI_Orc1 $1A4CD6 / 2 / 3 (user: 'Orks sind auch zu langsam'): runs at him, blows standing, with a step or (yellow) a jump,
# leaps from two cells away, now and then runs off a little. Only the older combat mode limits simultaneous attacks. Direct checks passes 15..30. The previous mode checks once at 27. Last hit: clip Fall (knees, face down, flat on the belly), a dust cloud rises where he lies,
# he is gone in it and the money bag is left (user 2026-12-22).
const ORC_FILES := {4: "Orc_yellow", 5: "Orc_dark_red", 6: "Orc_light_red"}
const ORC_STATS := {4: {"health": 4, "power": 2, "gold": 2}, 5: {"health": 5, "power": 4, "gold": 4}, 6: {"health": 8, "power": 6, "gold": 6}}
const ORC_PLACES := [[4, 11, 6], [5, 17, 12], [6, 9, 13]]
const ORC_LONG := {"Stand": 120.0, "Walk": 74.0, "Run": 40.0, "Attack": 96.0, "Hit": 36.0, "Fall": 150.0}
const BLOW_AT := 47.0                 # attack_hit_frame of the GLB: the blade lands
const TURN_UNTIL := 30.0              # he turns to Nigel during the wind-up until then, after that the blow is settled
const ORC_SPEED := 0.75               # units per pass, half of Nigel's as in the original (0.30 until 2026-12-26)
const RUN_STRIDE := 2.0 * 4.8 / 0.49 / 40.0      # units per frame of the clip Run (orc_moves.py RUN_REACH, RUN_PLANT)
const ORC_RATE := 1.8                 # the clip Attack plays so much faster
const AT_ONCE := 2                    # so many may strike at the same time
const LEAP_LONG := 44.0               # passes of a jump (33 there)
const LEAP_HIGH := 26.0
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

func _spawn_foes(base: String) -> void:
	for p in ORC_PLACES:
		_new_orc(base, p[0], Vector3(p[1] * 16 + 8, p[2] * 16 + 8, 0))
	var t := OS.get_environment("LANDSTALKER_GODOT_ORCFALL")   # test aid: the first orc falls at this pass (pictures of the fall)
	if t != "":
		foes[0]["fall_at"] = int(t)

func _new_orc(base: String, kind: int, at: Vector3) -> void:
	var n := _foe_model(base.path_join("game/near/orc/%s.glb" % ORC_FILES[kind]))
	if n == null:
		return
	var ap := _find_player(n)
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var cloud := Cloud.new()
	world.add_child(cloud)
	var d := {"node": n, "ap": ap, "cloud": cloud, "type": kind, "kind": "orc", "mode": "orc", "talk": -1, "talking": false, "height": 30.0,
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
	return ORC_STATS[d.type].power * 256 if d.kind == "orc" else super(d)

func _down(d: Dictionary) -> bool:
	return d.act in ["Fall", "Gone", "Born"] or super(d)

func _act(d: Dictionary, what: String) -> void:
	if d.kind != "orc":
		super(d, what)
		return
	d.act = what
	d.f = 0.0
	if what == "Attack": _prepare_blow(d)
	if what == "Stand":
		d.wait = dice.randi_range(2, 8) if d.chase else dice.randi_range(60, 110)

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

# Record both ends once so changing mode cannot restart an attack or skip a hit.
# Zero means to use the previous single contact sample or a special move's own clock.
func _prepare_blow(d: Dictionary) -> void:
	d.connected = false
	d.window = Vector2i.ZERO
	if not _direct(): return
	match int(d.type):
		4, 5, 6, 7, 8, 9, 23, 24, 25, 26, 27, 28, 29, 30, 31, 35, 36, 37, 41, 42, 43, 125, 126, 127, 133, 146, 147, 148, 149, 150, 151:
			d.window = Vector2i(15, 30)
		57, 58, 59:
			d.window = Vector2i(30, 45) if d.get("with", "") == "slow" else Vector2i(15, 30)
		54, 55, 56: d.window = Vector2i(1, 32)
		33, 34: d.window = Vector2i(1, 15)
		112: d.window = Vector2i(5, 24)      # the duke: from the first pass there; the blade is seen coming here

# Map the weapon contact pose onto the first active pass. The rest of the
# animation plays out over the remaining passes, including when the blow misses.
static func _attack_frame(window: Vector2i, now: float, impact_frame: float, end: float) -> float:
	if now <= window.x: return impact_frame * now / window.x
	return remap(now, window.x, window.y, impact_frame, end)

func _test_blow(d: Dictionary, at: float) -> void:
	var window: Vector2i = d.window
	if window.y > 0:
		if d.connected or d.f < window.x or d.f > window.y: return
		if _in_blow(d, pos) and _hurt(d):
			d.connected = true
			d.tired = 60
	elif d.f == at:
		if dodge_since <= NARROW and _in_blow(d, dodge_at):
			_narrow(d)
		if _in_blow(d, pos):
			if _untouchable(): _narrow(d)
			elif _hurt(d): d.tired = 60

func _in_blow(d: Dictionary, at: Vector3) -> bool:
	return at.z < d.pos.z + d.get("rel", 0.0) + 24.0 and _enemy_strike(d, at)

# EnemyAI_StrikeBoxTest. The common blow is 25 forward, 9 back and 9 either side,
# plus Nigel's half width. Test the same area for damage and a narrow escape.
static func _enemy_strike(d: Dictionary, at: Vector3) -> bool:
	var ahead := Vector2(sin(d.face), cos(d.face))
	var to := Vector2(at.x - d.pos.x, at.y - d.pos.y)
	var front := 25.0
	var side := 9.0
	match int(d.type):
		29, 30, 31, 112: front = 41.0  # knights and Duke
		57, 58, 59, 165: front = 33.0  # giants and Nole
		35, 36, 37:
			front = 33.0
			side = 17.0
		0, 159:  # Miro
			front = 33.0
			side = 13.0
		41, 42, 43:
			if d.act == "Lunge" or d.type == 43 and d.act == "Rush": front = 41.0
		26, 27, 28:
			if d.get("with", "") in ["long", "step", "hop", "leap"] or d.act == "Rush": front = 41.0
		33, 34: return _inside_strike(to, ahead, -41.0, 41.0, 25.0, HALF)
		32, 136, 137, 138:  # remake-only close attacks
			var a := to.dot(ahead)
			return a > 0.0 and a < (24.0 if d.type == 32 else 32.0) and absf(to.cross(ahead)) < (12.0 if d.type == 32 else 14.0)
	return _inside_strike(to, ahead, -9.0, front, side, HALF)

# ---- how the original's enemies think (EnemyAI_*, read and watched frame by frame in the running original 2026-12-26) -------------------------------------------------------------
# All of them walk one unit per pass, half as fast as Nigel (2.0 there, 1.5 here: TIME); they notice him in a box before / behind / beside them, then follow him for good.  Every pass they roll the dice for a
# move that fits the distance; near and in front of them they always strike.  While he is still protected after a hit they only follow.
const TIME := 0.75                    # movement scale, never a multiplier on decision probabilities
const LOSES := 290.0                  # farther away they forget him (own: the original forgets with the room)
# The logic tests a rectangle along one of four axes. Round the vector too,
# so a right angle cannot push a point on the edge outside through float error.
func _commit_face(d: Dictionary) -> void:
	if _direct(): d.face = snappedf(d.face, PI / 2.0)

func _approach(d: Dictionary, to: Vector2) -> Vector2:
	if _direct() and to.length() <= 32.0:
		var a := _ahead(d, to)
		if a.x >= 12 and a.y > 8 and minf(absf(to.x), absf(to.y)) > 8:
			# Walk along the obstacle when already touching at a corner.
			if absf(to.x) >= absf(to.y): return Vector2(0, signf(to.y))
			return Vector2(signf(to.x), 0)
	return to.normalized()

func _ahead(d: Dictionary, to: Vector2) -> Vector2:      # x = how far before him, y = how far beside
	var angle := snappedf(d.face, PI / 2.0) if _direct() else float(d.face)
	var f := Vector2(sin(angle), cos(angle))
	if _direct(): f = f.round()
	return Vector2(to.dot(f), absf(to.cross(f)))

func _awake(d: Dictionary, to: Vector2, before: float, behind: float, beside: float) -> bool:
	if leaving != "" or walk_left > 0: return false
	if d.chase: return to.length() < LOSES
	var a := _ahead(d, to)
	return a.x <= before and a.x >= -behind and a.y <= beside

func _striking() -> int:
	return foes.filter(func(o): return o.act in ["Attack", "Lunge", "Leap"]).size()

func _come_down(d: Dictionary) -> void:      # struck or done in the air
	if d.get("air", false) and not d.act in ["Leap", "Attack"]:
		d.pos.z = maxf(0.0, d.pos.z - 2.6)
		if d.pos.z == 0.0: d.air = false

func _orc_awake(d: Dictionary, to: Vector2) -> bool:
	return _awake(d, to, 96, [32, 48, 64][d.type - 4], 48)

func _orc_goes_at_him(d: Dictionary, to: Vector2) -> bool:      # EnemyAI_Orc1 / 2 / 3
	if safe > 0 or not _direct() and _striking() >= AT_ONCE: return false
	var a := _ahead(d, to)
	var span := maxf(absf(a.x), a.y)
	if span > 56 and span <= 80 and dice.randi_range(0, 999) < (13 if d.type == 4 else 9):
		_commit_face(d)
		d.dir = Vector2(sin(d.face), cos(d.face))
		_act(d, "Leap")
		return true
	var outer := absf(a.x) <= 56 and a.y <= 16
	var band := outer and span > (32 if d.type == 6 else 40)
	if band and dice.randi_range(0, 999) < (13 if d.type == 6 else 19):
		if d.type == 4:
			_act(d, "Stand")
			d.wait = 60
			return true
		d["with"] = "step" if d.type == 5 else "leap"
	elif band and (d.type == 6 or span <= 48) and dice.randi_range(0, 999) < (19 if d.type == 5 else 13):
		if d.type != 6:
			d.flee = 32
			_act(d, "Walk")
			return true
		d["with"] = "step"
	elif a.x >= 0 and a.x <= 32 and a.y <= 8:
		var still := dice.randi_range(0, 99) < (60 if d.type == 5 else 50)
		d["with"] = "" if still else ["hop", "step", "leap"][d.type - 4]
	else: return false
	_commit_face(d)
	_act(d, "Attack")
	return true

func _move_foe(d: Dictionary, to: Vector2) -> void:
	if d.kind != "orc":
		super(d, to)
		return
	if d.fall_at >= 0 and pass_no >= d.fall_at and not _down(d):
		d.fall_at = -1
		d.health = 0
		_fell(d)
	_come_down(d)
	match d.act:
		"Stand":
			if _orc_awake(d, to):
				if not d.chase:
					d.chase = true
					d.wait = mini(d.wait, 8)
				d.face = lerp_angle(d.face, atan2(to.x, to.y), 0.14)
				d.wait -= 1
				if d.wait <= 0 and not _orc_goes_at_him(d, to):
					if to.length() > 26.0 or _ahead(d, to).y > 8:
						d.dir = _approach(d, to)
						_act(d, "Walk")
					else:
						d.wait = 3
			else:
				d.chase = false
				d.wait -= 1
				if d.wait <= 0:
					d.dir = Vector2.from_angle(dice.randi_range(0, 3) * PI / 2)      # as in the original: one cell, a rest, another way
					_act(d, "Walk")
		"Walk":
			var went := true
			if d.chase:
				d.flee = maxi(0, int(d.get("flee", 0)) - 1)
				var aim := -to.normalized() if d.flee > 0 else _approach(d, to)
				d.dir = aim if _direct() and to.length() <= 32 else d.dir.lerp(aim, 0.14).normalized()
			d.face = lerp_angle(d.face, atan2(to.x, to.y) if d.chase and d.flee == 0 else atan2(d.dir.x, d.dir.y), 0.2)
			went = _slide(d, d.dir * ORC_SPEED)
			d.walk_f += ORC_SPEED / RUN_STRIDE if went else 0.0
			if d.chase:
				if not _orc_awake(d, to):
					_act(d, "Stand")
				elif d.flee == 0 and _orc_goes_at_him(d, to):
					pass
				elif d.flee == 0 and to.length() < 24.0 and _ahead(d, to).y <= 8:
					_act(d, "Stand")
					d.wait = 3
				elif not went and to.length() > 30.0:      # another one stands in his way: round it
					d.dir = d.dir.rotated(1.1 if int(d.home.x + d.home.y) / 16 % 2 == 0 else -1.1)
			elif d.f >= 16.0 / ORC_SPEED or not went:
				_act(d, "Stand")
		"Leap":                               # a jump at him over two cells
			d.air = true
			d.pos.z = LEAP_HIGH * 4.0 * (d.f / LEAP_LONG) * (1.0 - d.f / LEAP_LONG)
			_slide(d, d.dir * ORC_SPEED)
			d.walk_f += 0.6
			if d.f >= LEAP_LONG:
				d.pos.z = 0.0
				impact.dust(Vector3(d.pos.x - ORIGIN.x, FLOOR + float(d.get("floor", 0.0)), d.pos.y - ORIGIN.y))
				_play("land")
				_act(d, "Stand")
				d.wait = 4
		"Attack":
			var window: Vector2i = d.window
			var at := float(window.x) if window.y > 0 else ceilf(BLOW_AT / ORC_RATE)
			var finish: float = window.y if window.y > 0 else ORC_LONG.Attack / ORC_RATE
			if d.f == maxf(1.0, at - 7.0): _play("sword")      # as the other weapons: the swing, not the sound of landing
			if not _direct() and d.f < TURN_UNTIL / ORC_RATE:
				d.face = lerp_angle(d.face, atan2(to.x, to.y), 0.2)
			if d.get("with", "") == "step" and d.f < at + 4.0:
				_slide(d, Vector2(sin(d.face), cos(d.face)) * ORC_SPEED)
			elif d.get("with", "") in ["hop", "leap"] and d.f > 4.0 and d.f <= minf(finish, 4.0 + LEAP_LONG):
				d.air = true
				var u := (float(d.f) - 4.0) / minf(finish - 4.0, LEAP_LONG)
				d.pos.z = LEAP_HIGH * 0.8 * 4.0 * u * (1.0 - u)
				if d["with"] == "leap": _slide(d, Vector2(sin(d.face), cos(d.face)) * ORC_SPEED)
			if d.f == at:
				impact.dust(Vector3(d.pos.x + sin(d.face) * 26.0 - ORIGIN.x, FLOOR + float(d.get("floor", 0.0)), d.pos.y + cos(d.face) * 26.0 - ORIGIN.y))
				_blow(0, 0.03, 0.2, 0.4, 0.1)
			_test_blow(d, at)
			if d.f >= finish:
				_act(d, "Stand")
				d.wait = 0 if window.y > 0 else dice.randi_range(14, 34)
		"Hit":
			if _reel_ends(d, ORC_LONG.Hit):
				if d.get("reels", false): d.chase = true
				_act(d, "Stand")
				d.wait = 0 if d.get("reels", false) else dice.randi_range(8, 30)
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
			if d.f == CLOUD_AT + BAG_AT:
				_drop_bag(d.pos + Vector3(sin(d.face) * 10.0, cos(d.face) * 10.0, 0), ORC_STATS[d.type].gold, d.face)   # where his belly lay
			if d.f >= CLOUD_AT + BAG_AT:
				d.act = "Gone"
		"Gone":
			if d.f >= ORC_AGAIN and _back_by_time(d) and Vector2(d.home.x - pos.x, d.home.y - pos.y).length() > 80.0 and _npc_at(d.home.x, d.home.y, 0.0, d) == null:
				d.pos = d.home
				d.prev = d.home
				d.cloud.start(Vector3(d.pos.x - ORIGIN.x, FLOOR, d.pos.y - ORIGIN.y), dice)
				_wake(d)
				d.act = "Born"
		"Born":
			if d.f >= 40: _act(d, "Stand")
	d.cloud.tick()

func _show_foe(d: Dictionary, now: float) -> void:
	if d.kind != "orc":
		super(d, now)
		return
	var clip: String = "Stand" if d.act in ["Born", "Gone"] else "Run" if d.act in ["Walk", "Leap"] else d.act
	var f: float
	match clip:
		"Stand": f = fposmod(now, ORC_LONG.Stand)
		"Run": f = fposmod(d.walk_f, ORC_LONG.Run)
		"Attack":
			f = _attack_frame(d.window, now, BLOW_AT, ORC_LONG.Attack) if d.window.y > 0 else minf(now * ORC_RATE, ORC_LONG.Attack)
		"Hit": f = _reel_frame(d, now, ORC_LONG.Hit)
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
