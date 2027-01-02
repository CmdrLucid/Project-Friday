extends RefCounted
# What the enemies of the original can do beside walking and striking (EnemyAI_* read and watched frame by frame in the running original, 2026-12-26; user: 'mach die offenen Punkte').  g = the place (route.gd), d = the enemy.
#   Block          the duke: again and again for 40 passes; knights: only while Nigel strikes, the blade across, nothing hurts them (EnemyAI_Knight1 $1A6EE4 state $22)
#   Unwind Heap Rise   mummies fall into a heap of bandages, lie in wait and wind themselves up again when he is within 48 (EnemyAI_Mummy1 $1A7B08 state $22)
#   Grab           mummies: a quarter of a heart every 41 passes as long as he stays before them (state $24, no pose of its own); the arms round him are OURS (user 2026-12-26: 'lass mal, find ich ggf. gut')
#   Guard Dodge    unicorns: sway three or four cells away while he looks at them; jump back from his stroke (EnemyAI_Unicorn1 $1A8B40 states $20 $22)
#   Pounce OnHead  chests with a mouth jump on his head and bite, damage and interval depend on colour, until he walks out from under them (EnemyAI_Mimic1 $1A9B4E states $21 $23)
#   Vanish Hidden Appear  spectres go out of sight, come up to him and are there again;  Cast: a shot (EnemyAI_Spectre1 $1AD352)
#   Leap           a jump over two cells (giants, orcs.gd has its own)
const TIME := 0.75
const OWN := ["Pause", "Feint", "Block", "Unwind", "Grab", "Pounce", "Vanish", "Cast", "Leap", "Flee", "Rush", "Spring"]
const FREE := ["Pause", "Feint", "Block", "Unwind", "Vanish", "Flee"]      # no strikes: they do not wait for the others
const Spores := preload("res://spores.gd")
const DOWN := 24.0
const UP := 16.0
const FADE := 12.0
const ON_HEAD := 15.0                 # so high its feet are when the mouth has his head: the legs hang down on him

static func striking(g) -> bool:      # the sword is on its way (Player_Action bits 8 to 10); the clip goes on after that, until the blade is back
	return g._swinging() or g.stab_f >= 0.0 if g._direct() else g.cut != "" or g.stab_f >= 0.0
static func looks_at(g, to: Vector2) -> bool: return absf(angle_difference(g.facing, atan2(-to.x, -to.y))) < 0.87

static func safe(d: Dictionary) -> bool:      # no target now
	return d.act in ["Heap", "Hidden", "Dodge"] or d.act in ["Unwind", "Vanish"] and d.f > 6.0 or d.act in ["Rise", "Appear"] and d.f < 8.0

static func drain(g, d: Dictionary, n: int) -> void:      # RemoveHealth: neither his armour nor the time after a hit helps
	g.health = maxi(0, g.health - n)
	g._play("hurt")
	g._show_hearts()
	g._blow(0, 0.03, 0.4, 0.3, 0.12)
	if g.testing: print("pass %d drained by type %d, hearts %.2f" % [g.pass_no, d.type, g.health / 256.0])

static func tick(g, d: Dictionary) -> void:      # every pass, whatever it does
	if not d.has("wisp") or not d.wisp.visible: return
	var w: Node3D = d.wisp
	d.wisp_f += 1
	d.wisp_at += Vector3(d.wisp_dir.x, d.wisp_dir.y, 0.0) * 3.0
	var p: Vector3 = d.wisp_at
	w.position = g._at(p.x, p.y, p.z)
	w.scale = Vector3.ONE * (1.0 + 0.16 * sin(d.wisp_f * 0.6))
	var floor_ = g._cell_top(p.x, p.y)
	var hit: bool = absf(p.x - g.pos.x) < 11.0 and absf(p.y - g.pos.y) < 11.0 and p.z > g.pos.z - 4.0 and p.z < g.pos.z + 34.0
	if hit and g._untouchable():
		g._narrow(d)
		hit = false
	elif hit: g._hurt(d)
	if hit or d.wisp_f > 110 or floor_ == null or floor_ > p.z:
		g.impact.dust(w.position)
		w.visible = false

static func _wisp(g, d: Dictionary) -> void:
	if not d.has("wisp"):
		if Spores.shader == null:
			Spores.shader = Shader.new()
			Spores.shader.code = Spores.SHADER
		var n := Node3D.new()
		for e in [[9.0, Color(0.55, 0.62, 1.0, 0.55)], [5.0, Color(0.80, 0.86, 1.0, 0.9)], [2.6, Color(1.4, 1.4, 1.5, 1.0)]]:
			var mm := MultiMesh.new()
			var q := QuadMesh.new()
			q.size = Vector2(2.0, 2.0)
			var m := ShaderMaterial.new()
			m.shader = Spores.shader
			q.material = m
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_colors = true
			mm.mesh = q
			mm.instance_count = 1
			mm.set_instance_transform(0, Transform3D(Basis().scaled(Vector3.ONE * e[0]), Vector3.ZERO))
			mm.set_instance_color(0, e[1])
			var i := MultiMeshInstance3D.new()
			i.multimesh = mm
			i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			n.add_child(i)
		g.world.add_child(n)
		d.wisp = n
	d.wisp_f = 0
	d.wisp_dir = Vector2(sin(d.face), cos(d.face))
	d.wisp_at = Vector3(d.pos.x + d.wisp_dir.x * 12.0, d.pos.y + d.wisp_dir.y * 12.0, d.floor + 16.0)
	d.wisp.position = g._at(d.wisp_at.x, d.wisp_at.y, d.wisp_at.z)
	d.wisp.visible = true
	g._play("magic")

static func _gone(g, d: Dictionary) -> void: g.npcs.erase(d)
static func _back(g, d: Dictionary) -> void: if not d in g.npcs: g.npcs.append(d)
static func _turn(d: Dictionary, to: Vector2, k := 0.14) -> void: d.face = lerp_angle(d.face, atan2(to.x, to.y), k)

static func can(g, d: Dictionary, what: String) -> bool:      # besides distance and dice
	if what == "Block":
		if d.type in [43, 112]: return true
		if d.type == 42: return _opposed(g, d)
		if d.type in [29, 30, 31]: return striking(g)
		return striking(g) and looks_at(g, Vector2(g.pos.x - d.pos.x, g.pos.y - d.pos.y))
	if what == "Cast": return not d.has("wisp") or not d.wisp.visible
	return true

# The gold knight does not set its counter (+0D) back when it guards (EnemyAI_Knight3 $1A73B0; the other two do): a guard lasts only what a blow cut short has left of the 23 passes.
# After a blow that ran its full length nothing is left: it leaps at him all the same, but the blade is not across ("Spring").
static func _guard_left(d: Dictionary) -> int: return maxi(0, 23 - int(d.get("guard_n", 0)))
static func gold_act(d: Dictionary, what: String) -> String:
	if d.act == "Attack": d.guard_n = int(d.f)
	elif d.act == "Block": d.guard_n = mini(23, int(d.get("guard_n", 0)) + int(d.f))
	return "Spring" if what == "Block" and _guard_left(d) < 2 else what

# true = that is all it does in this pass
static func move(g, d: Dictionary, to: Vector2) -> bool:
	var far := to.length()
	match d.act:
		"Pause":
			if d.f >= 32:
				g._act(d, "Rush" if d["with"] == "rush" else "Stand")
				d.wait = 0
		"Feint":
			var a: Vector2 = g._ahead(d, to)
			if d.f >= 128 or a.x < 56 or a.x > 64 or a.y > 32:
				g._act(d, "Stand")
				d.wait = 0
		"Block", "Spring":
			if not g._direct(): _turn(d, to, 0.2)
			if d.type == 31:
				var u := minf(1, d.f / 23.0)
				d.pos.z = g.LEAP_HIGH * 4.0 * u * (1.0 - u)
				d.air = u < 1
				g._slide(d, d.dir * TIME)
			if d.f >= (40 if d.type in [42, 43, 112] else 23 if d.type != 31 or d.act == "Spring" else _guard_left(d)):
				g._act(d, "Stand")
				d.wait = 0
		"Unwind":
			if d.f >= DOWN:
				_gone(g, d)
				g._act(d, "Heap")
		"Heap":
			if g._awake(d, to, 48.0, 48.0, 48.0) and maxf(absf(to.x), absf(to.y)) <= 48.0 and far > 17.0 and g._npc_at(d.pos.x, d.pos.y, d.floor, d) == null:
				_back(g, d)
				d.face = atan2(to.x, to.y)
				g._act(d, "Rise")
		"Rise":
			if d.f >= UP:
				g._act(d, "Stand")
				d.wait = 2
		"Grab":
			var a: Vector2 = g._ahead(d, to)
			if a.x < -9 or a.x > 21 or a.y > 9 or g.pos.z < d.floor or g.pos.z > d.floor + 33 or not _can_hold(g):
				g._act(d, "Stand")
				d.wait = 0
			elif int(d.f) % 41 == 1:
				drain(g, d, 64)
				if d.f == 1: g._play("throw")
		"Guard":
			var span := maxf(absf(to.x), absf(to.y))
			if span <= 48 or span > 64 or not _opposed(g, d):
				g._act(d, "Stand")
				d.wait = 0
			elif int(d.f) % 16 == 0 and g.dice.randi_range(0, 99) < FOLLOW[d.type - 38]:
				g._act(d, "Pursue")
		"Pursue":
			_turn(d, to, 0.2)
			if g._slide(d, to.normalized() * TIME): d.walk_f += TIME / d.stride
			if d.f >= 16:
				g._act(d, "Stand")
				d.wait = 0
		"Dodge":
			g._slide(d, -Vector2(sin(d.face), cos(d.face)) * 2.0)
			d.walk_f -= 1.0 / float(d.get("stride", 0.42))
			if d.f >= 16:
				g._act(d, "Stand")
				d.wait = 0
		"Leap":      # look.leap = [passes in the air, height, passes it stays down after landing] for one with a jump of its own (Quake)
			var own: Array = d.look.get("leap", [g.LEAP_LONG, g.LEAP_HIGH, 0.0])
			var u: float = minf(1.0, d.f / own[0])
			d.air = u < 1.0
			d.pos.z = own[1] * 4.0 * u * (1.0 - u)
			if u < 1.0: g._slide(d, d.dir * TIME)
			if d.type == 59 and u >= 0.5: g._strikes_him(d)
			if d.f == own[0]:
				g._play("land")
				g.impact.dust(g._at(d.pos.x, d.pos.y, d.floor))
			if d.f >= own[0] + own[2]:
				d.pos.z = 0.0
				g._act(d, "Stand")
				d.wait = 6
		"Pounce":
			_pounce(g, d, to)
		"OnHead":
			var i: int = d.type - 44
			if not _can_hold(g) or not g.grounded or not _over_head(g, d, to):
				_fall_off(g, d)
			else:
				d.pos.z = g.pos.z - d.floor + ON_HEAD + 1.2 * absf(sin(d.f * 0.35))
				d.air = true
				if int(d.f) % BITE_PERIOD[i] == 1: drain(g, d, 256 * (i + 1))
		"Escape":
			var u := minf(1.0, d.f / 32.0)
			d.pos.z = d.escape_z * (1.0 - u) + 60.0 * u * (1.0 - u)
			d.air = u < 1.0
			if u >= 1 or not g._slide(d, d.dir * (3.0 if d.type == 45 else 6.0)):
				g._act(d, "Stand")
				d.wait = 0
		"Vanish":
			if d.f >= FADE:
				_gone(g, d)
				d.node.visible = false
				g._act(d, "Hidden")
		"Hidden":
			if d.type in [24, 25, 136, 137, 138]:
				_relocate(g, d)
				return true
			_turn(d, to, 0.3)
			if far > 26.0: g._slide(d, to.normalized() * TIME * 1.3)
			var a: Vector2 = g._ahead(d, to)
			var reveal: bool = a.x >= 0 and a.x <= 96 and a.y <= 32 and g.dice.randi_range(0, 999) <= 6
			if (reveal or d.f >= 40.0) and far > 18.0 and g._npc_at(d.pos.x, d.pos.y, d.floor, d) == null:
				_back(g, d)
				d.node.visible = true
				g._act(d, "Appear")
		"Appear":
			_turn(d, to, 0.3)
			if d.f >= FADE:
				if d.type in [136, 137, 138] and can(g, d, "Cast"):
					g._commit_face(d)
					g._act(d, "Cast")
				else:
					g._act(d, "Stand")
					d.wait = 6
		"Cast":
			if d.f < 50.0 and not g._direct(): _turn(d, to, 0.1)
			if d.f == (45 if g._direct() else 60): _wisp(g, d)
			if d.f >= (70 if g._direct() else 92):
				g._act(d, "Stand")
				d.wait = 0 if g._direct() else 10
		_: return false
	return true

static func _can_hold(g) -> bool:
	return g.health > 0 and g.leaving == "" and not g._untouchable()

const BITE_PERIOD := [31, 31, 11]
# One roll upon reaching head height. The comparisons are inclusive on a 0..99
# roll. Retrying every pass over Nigel would turn the rare bites into common ones.
const LAST_BITE_ROLL := [99, 10, 5]
static func _over_head(g, d: Dictionary, to: Vector2) -> bool:
	var a: Vector2 = g._ahead(d, to)
	return a.x >= 0 and a.x <= 16 and a.y <= 8

static func _pounce(g, d: Dictionary, to: Vector2) -> void:
	if d.f < 9: return
	var u := minf(1, (d.f - 9.0) / 32.0)
	var top: float = g.pos.z - d.floor + ON_HEAD
	d.air = true
	d.pos.z = 4.0 * 38.0 * u * (1.0 - u)
	# Keep the direction chosen on takeoff. Stop above the target rather
	# than following it through a turn or steering onto a higher platform.
	var step: Vector2 = d.dir * [1.0, 2.0, 4.0][d.type - 44]
	if not _over_head(g, d, to):
		g._slide(d, step)
	var offset := Vector2(g.pos.x - d.pos.x, g.pos.y - d.pos.y)
	if u >= 0.5 and d.pos.z >= top and d.pos.z < top + 32 and _over_head(g, d, offset):
		if not _can_hold(g) or not g.grounded:
			_fall_off(g, d)
		elif g.dice.randi_range(0, 99) <= LAST_BITE_ROLL[d.type - 44]:
			d.pos.z = top
			_gone(g, d)
			g._act(d, "OnHead")
		else:
			d.escape_z = d.pos.z
			d.dir = -d.dir
			g._act(d, "Escape")
	elif u >= 1.0: _fall_off(g, d)

static func _fall_off(g, d: Dictionary) -> void:
	var away := Vector2(d.pos.x - g.pos.x, d.pos.y - g.pos.y)
	d.push = (away.normalized() if away.length() > 1.0 else Vector2(sin(g.facing), cos(g.facing))) * 16.0
	_back(g, d)
	g._act(d, "Stand")
	d.wait = 34

const FOLLOW := [80, 50, 30]
const DODGE := [30, 50, 80]
static func _opposed(g, d: Dictionary) -> bool:
	return absf(angle_difference(snappedf(d.face, PI / 2), snappedf(g.facing, PI / 2))) > PI * 0.75

static func guards(g, d: Dictionary, to: Vector2) -> void:
	if g.safe > 0 or not striking(g): return
	if d.look.get("mind", "") == "unicorn":
		unicorn(g, d, to, true)
	elif d.type in [29, 30, 31] and absf(g.pos.z - d.floor) <= 10:
		var a: Vector2 = g._ahead(d, to)
		for m in d.look.strikes:
			if m[0] == "Block" and a.x >= m[1] and a.x <= m[2] and a.y <= m[3] and g.dice.randf() < m[4]:
				g._commit_face(d)
				d.dir = Vector2(sin(d.face), cos(d.face))
				g._act(d, "Block")
				return

static func unicorn(g, d: Dictionary, to: Vector2, defend_only := false) -> bool:
	var a: Vector2 = g._ahead(d, to)
	var span := maxf(absf(a.x), a.y)
	var eye := _opposed(g, d)
	if eye and span > 48 and span <= 64 and not defend_only:
		g._commit_face(d)
		g._act(d, "Pursue" if g.dice.randi_range(0, 99) <= FOLLOW[d.type - 38] else "Guard")
		return true
	if a.x < 0 or a.x > 40 or a.y > 16: return false
	if eye and striking(g) and g.dice.randi_range(0, 99) <= DODGE[d.type - 38]:
		g._commit_face(d)
		g._act(d, "Dodge")
		return true
	var advance := eye and not striking(g)
	if defend_only or not advance and a.x > 32: return false
	if not g._direct() and g._striking() >= g.AT_ONCE: return false
	g._commit_face(d)
	d["with"] = "" if advance else "still"
	g._act(d, "Lunge")
	return true

# Hooded mages choose a cast or a change of position once per 60 passes.
static func mage(g, d: Dictionary, a: Vector2) -> bool:
	d.mage_tick = int(d.get("mage_tick", 0)) + 1
	if d.mage_tick < 60 and g.only_move == "": return false
	d.mage_tick = 0
	var cast: Array = d.look.strikes[0]
	if a.x >= cast[1] and a.x <= cast[2] and a.y <= cast[3] and can(g, d, "Cast"):
		g._commit_face(d)
		g._act(d, "Cast")
		return true
	var chance: int = 200 + (d.type - 136) * 100
	if g.dice.randi_range(0, 999) <= chance: d["with"] = "front"
	elif g.dice.randi_range(0, 999) <= chance or g.only_move == "Vanish": d["with"] = "behind"
	else: return false
	g._act(d, "Vanish")
	return true

static func _relocate(g, d: Dictionary) -> void:
	if d.f < 8: return
	var mage_type: bool = d.type in [136, 137, 138]
	var facing := snappedf(g.facing, PI / 2)
	var step := Vector2(sin(facing), cos(facing)).round()
	if d["with"] == "behind": step = -step
	var dest := Vector2(g.pos.x, g.pos.y) + step * (104 if mage_type else 24)
	var here := Vector2(d.pos.x, d.pos.y)
	# New positions must be valid in this room. Fall back to the last safe
	# spot if the intended landing would put the enemy inside a wall.
	for at in [dest, here, here + step * 24, here - step * 24]:
		if Vector2(g.pos.x, g.pos.y).distance_to(at) < 17: continue
		if g._foe_top(at.x, at.y) != d.floor or g._npc_at(at.x, at.y, d.floor, d) != null: continue
		if at != here and not g._slide(d, at - here): continue
		d.face = atan2(g.pos.x - d.pos.x, g.pos.y - d.pos.y)
		d.prev = Vector3(d.pos.x, d.pos.y, d.floor)
		_back(g, d)
		d.node.visible = true
		g._act(d, "Appear")
		return

# ---- what is seen ----------------------------------------------------------------------------------------------------------------------------------------------------
static func clip(act: String) -> String:
	return {"Spring": "Walk", "Escape": "Walk", "Pause": "Stand", "Feint": "Stand", "Pursue": "Walk", "Unwind": "Stand", "Heap": "Stand", "Rise": "Stand", "Guard": "Stand", "Dodge": "Walk", "Leap": "Walk", "Pounce": "Attack", "OnHead": "Attack", "Vanish": "Stand", "Hidden": "Stand", "Appear": "Stand"}.get(act, act)

static func frame(act: String, now: float) -> float:      # of the clip, -1 = as usual
	match act:
		"Grab": return 10.0 * now if now < 1.0 else 10.0 + fposmod(now - 1.0, 41.0) * 36.0 / 41.0
		"Pounce": return minf(now * 0.75, 30.0)
		"OnHead": return 32.0 + 8.0 * sin(now * 0.35)
		"Guard": return 45.0 + 45.0 * sin(now * 0.3)
	return -1.0

static func _fade(d: Dictionary, k: float) -> void:
	if not d.has("parts"): d.parts = d.node.find_children("*", "GeometryInstance3D", true, false)
	for m in d.parts: m.transparency = 1.0 - k

const HEAPS := {35: "White", 36: "Green", 37: "Red"}
static func draw(g, d: Dictionary, p: Vector3) -> bool:      # true = the size of the figure is set here
	if d.act in ["Vanish", "Appear"]: _fade(d, clampf(1.0 - d.f / FADE if d.act == "Vanish" else d.f / FADE, 0.0, 1.0))
	elif d.has("parts") and d.act != "Hidden": _fade(d, 1.0)
	if not HEAPS.has(d.type): return false
	var k := 0.0                              # 0 = it stands, 1 = the heap
	match d.act:
		"Unwind": k = d.f / DOWN
		"Heap": k = 1.0
		"Rise": k = 1.0 - d.f / UP
	if k <= 0.0:
		if d.has("heap"): d.heap.visible = false
		return false
	if not d.has("heap"):
		d.heap = g._model(g.assets_base, {"file": "mummy_heap/Heap_%s.glb" % HEAPS[d.type]})
		if d.heap == null:
			d.erase("heap")
			return false
		g.world.add_child(d.heap)
	k = clampf(k, 0.0, 1.0)
	var low := smoothstep(0.0, 0.85, k)
	d.node.visible = k < 0.9
	d.node.scale = Vector3(1.0 + 0.25 * low, maxf(1.0 - low, 0.04), 1.0 + 0.25 * low)      # it turns while the bandages run down
	d.node.rotation.y = d.face + 5.0 * low
	d.heap.visible = k > 0.15
	d.heap.position = g._at(p.x, p.y, d.floor)
	d.heap.rotation.y = d.face - 2.0 * (1.0 - k)
	d.heap.scale = Vector3.ONE * maxf(0.05, smoothstep(0.1, 0.95, k)) * (1.0 + (0.03 * sin(d.f * 0.08) if d.act == "Heap" else 0.0))
	return true
