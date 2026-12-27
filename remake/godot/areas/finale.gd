extends "res://areas/palace.gd"
# THE WAY TO KING NOLE: 114 the hall of glass, 421 the endless stairway, 111 the platform where Nole waits, 112 Gola, 113 the end (facts, times and places: remake/lib/areas/finale.md; rooms: lib/areas/finale.py, pieces: recipes/finale_things.py).
const HEAPS := [[60, 560, "C", 1.3], [250, 520, "A", 1.0], [420, 470, "B", 1.2], [560, 380, "C", 1.2], [500, 160, "A", 1.4], [420, 20, "C", 1.4], [250, -20, "B", 1.4], [110, 130, "C", 1.3], [20, 300, "A", 1.3], [140, 400, "B", 1.1], [330, 420, "C", 1.1], [640, 260, "B", 1.3], [600, 560, "A", 1.3], [330, 700, "C", 1.4], [140, 720, "A", 1.3], [480, 640, "B", 1.2], [20, 40, "B", 1.4], [660, 60, "C", 1.3]]
const POLES := [[8.0, 8.0], [8.0, 14.0], [8.0, 20.0], [26.0, 26.0], [8.0, 32.0], [14.0, 32.0], [26.0, 32.0], [26.0, 38.0], [45.0, 44.0]]      # 114: the pillars of the map (height 15); the ones of the drawing that stand in the corners of the path are ours
const UP := Vector3(-272, 448, -112)   # HandleNoleStaircase $006482: from the top of one flight to the foot of the next, 17 cells west, 28 south, 7 steps down
var flights: Array = []                # 421: the steps of each flight
var flight := 0                        # 0 = the first (east), 2 = the last

func _room_vars() -> Array: return super() + ["flights", "flight", "said", "free_f", "shine", "shown", "dragon_in", "burnt", "over", "rain", "riches", "ending", "trunk", "hold", "neck", "neck_mats", "arms"]

func _build_environment() -> void:
	super()
	for n in get_children():
		if n is WorldEnvironment:
			var e: Environment = n.environment
			e.background_mode = Environment.BG_COLOR
			e.background_color = Color(0.004, 0.006, 0.014) if number >= 114 else Color(0.010, 0.006, 0.004)
			e.ambient_light_color = Color(0.55, 0.78, 0.95) if number >= 114 else Color(0.92, 0.78, 0.58)
			e.ambient_light_energy = 0.62 if number >= 114 else 0.66
			e.glow_enabled = true
			e.fog_enabled = true
			e.fog_height_density = 0.0       # else the flights of the stairway would get darker downwards and the gold would drown
			e.fog_light_color = Color(0.02, 0.06, 0.12) if number >= 114 else Color(0.05, 0.030, 0.010)
			e.fog_density = 0.012 if number >= 114 else 0.004
		elif n is DirectionalLight3D:
			n.light_color = Color(0.75, 0.90, 1.0) if number >= 114 else Color(1.0, 0.86, 0.62)
			n.light_energy = 1.0

func _put(file: String, p: Vector3, size := 1.0, turn := 0.0) -> Node3D:
	var n := _model(assets_base, {"file": "finale_things/%s.glb" % file})
	if n == null: return null
	world.add_child(n)
	n.position = _at(p.x, p.y, p.z)
	n.scale = Vector3.ONE * size
	n.rotation.y = turn
	return n

func _spawn_foes(base: String) -> void:
	super(base)
	if number == 111:                         # room for him on the wooden platform before the pillar
		for x in [17, 18, 19]: for y in [37, 38]: cells[Vector2i(x, y)] = [48.0, false]
	if number < 114:
		riches = []
		if number < 113:                      # in the last room it is gone
			for i in HEAPS.size():
				var h := _put("Gold_Heap_" + HEAPS[i][2], Vector3(HEAPS[i][0], HEAPS[i][1], -190.0), HEAPS[i][3], i * 1.7)
				if h != null:
					h.set_meta("foot", h.position.y)
					riches.append(h)
		for s in [Vector3(300, 420, -120), Vector3(120, 300, -120), Vector3(480, 300, -120), Vector3(300, 60, -120)]:      # the gold shines up at the masonry
			var l := OmniLight3D.new()
			l.light_color = Color(1.0, 0.72, 0.22)
			l.light_energy = 5.0
			l.omni_range = 17.0
			l.position = _at(s.x, s.y, s.z)
			world.add_child(l)
	elif number == 114:
		for p in POLES:
			_put("Pillar_Glass", Vector3(p[0] * 16.0 + 8.0, p[1] * 16.0 + 8.0, -160.0))
			_put("Pillar_Foot", Vector3(p[0] * 16.0 + 8.0, p[1] * 16.0 + 8.0, 0.0))
	else: _lay_flights()

# ---- 421: the same flight three times, one sees no end ------------------------------------------------------------------------------------------------------------------------------
func _lay_flights() -> void:
	flights = [[], [], []]
	for f in 3:
		for k in range(-7, 16):               # step k: its front edge at row 46 - 4 k, on height k
			if f == 0 and k < 0 or f == 2 and k > 8: continue
			var n := _put("Stair_Step", Vector3((45.5 - 17.0 * f) * 16.0, (46.0 - 4.0 * k) * 16.0, 16.0 * k))
			if n != null: flights[f].append(n)
	var gate := _put("Stair_Gate", Vector3(11.5 * 16.0, 9.0 * 16.0 + 4.0, 144.0))
	if gate != null: flights[2].append(gate)
	for s in [["Gate_Leaf_L", -19.0], ["Gate_Leaf_R", 19.0]]:
		var n := _put(s[0], Vector3(11.5 * 16.0 + s[1], 9.0 * 16.0 + 4.0, 144.0))
		if n != null: flights[2].append(n)
	flight = clampi(roundi((45.0 - pos.x / 16.0) / 17.0), 0, 2)
	_show_flight()

func _show_flight() -> void:
	for f in 3: for n in flights[f]: n.visible = f == flight

func _climb_on() -> void:
	if number != 421 or leaving != "" or flights.is_empty(): return
	var f := clampi(roundi((45.0 - pos.x / 16.0) / 17.0), 0, 2)
	if f < 2 and pos.y < 13.5 * 16.0: _next_flight(UP)
	elif f > 0 and pos.y > 41.9 * 16.0: _next_flight(-UP)
	elif f != flight:
		flight = f
		_show_flight()

func _next_flight(by: Vector3) -> void:   # unseen: the steps look the same there, the camera goes with him
	pos += by
	prev_pos += by
	flight += 1 if by.x < 0.0 else -1
	_show_flight()
	_camera_with(by)
	print("finale: flight %d" % flight)

func _camera_with(by: Vector3) -> void:
	var w := _at(by.x, by.y, by.z) - _at(0, 0, 0)
	for q in ["cam_at", "cam_target", "cam_goal", "cam_pos", "look_at_point"]:
		var v = get(q)
		if v is Vector3: set(q, v + w)

func _physics_process(dt: float) -> void:
	super(dt)
	_climb_on()
	_update_shine()
	_update_arena()
	_update_end()

# ---- who speaks ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
const LAST := {76: ["085E"], 78: ["085F", "0860", "0861"], 80: ["0862"], 81: ["0863", "0864", "0865", "0866", "0867", "0868", "0869"], 83: ["086A"]}
const END := ["086B", "086C", "086D", "086E", "086F", "0870", "0871", "0872", "0873", "0874", "0875", "0876", "0877", "0878", "0879", "087A", "087B", "087C"]
const OF_THEM := {"Nole": ["085F", "0860", "0861", "0862"], "Duke": ["0863", "0864", "0865", "0866", "0867", "0868", "0869", "086A"], "Nigel": ["0870", "0872", "0876", "0877", "0878", "087B"], "Friday": ["086B", "086C", "086D", "086E", "086F", "0871", "0873", "0874", "0875", "0879", "087A", "087C"]}
func _init() -> void:
	super()
	LOOK.merge({165: {"pace": 0.75, "from": 0.0, "front": 42.0, "side": 17.0, "high": 49.0, "notice": 999.0}, 162: {"pace": 0.0, "from": 0.0, "front": 0.0, "side": 0.0, "high": 40.0, "notice": 999.0}}, true)
	BOSS.merge({165: "nole", 162: "gola"}, true)
	PEOPLE.merge({165: ["game/near/nole/Nole.glb", 49], 162: ["game/near/monsters/Gola.glb", 40]}, true)

func _speaker(id: String) -> String:
	for w in OF_THEM: if id in OF_THEM[w]: return w + "\n"
	return super(id)

func _next_message() -> void:
	if not talk_queue.is_empty() and talk_queue[0] in OF_THEM.Friday and flyer != null and fly_mode == "" and not friday_out:
		friday_out = true
		friday_t = 0
		talk_mode = "friday"
		talk_box.visible = false
		_call_friday()
		return
	super()

var said := -1
var free_f := 0                        # passes since Nole is gone and Nigel is free
func _command(c: Array, d: Dictionary) -> bool:
	if c[0] != "HiCutscene": return super(c, d)
	var n := int(c[1])
	if not LAST.has(n):
		match n:
			77: _to_arena()
			84: _the_end()
			85, 86:                              # beaten: hidden at once
				for f in foes: if f.get("boss", "") in ["nole", "gola"] and not f.gone: _boss_goes(f)
		return false
	if said == n:
		if talk_mode != "": return true
		said = -1
		if n == 76: shine = 0
		elif n == 81:                         # CSA_0151: over to the dragon
			_white()
			_to_room(112)
		elif n == 83:                         # the dragon's fire takes the duke
			burnt = 1
		return false
	if said >= 0 or talk_mode != "": return true
	if n == 83 and dragon_in < 150.0: return true      # first he comes up behind the platform
	said = n
	held = true
	print("finale: scene %d in room %d" % [n, number])
	var who: Dictionary = {}
	for p in people: if p.type == 112 and n in [81, 83]: who = p
	if n == 83: _breath_on(who)
	_say_then(LAST[n], who)
	return true

func _condition(n: int, d: Dictionary) -> bool:
	match n:
		135: return slot.has(2) and slot[2].get("health", 1 << 20) < 100 * 256
		136:                                      # the original waits until he walks to the north west; whoever does not find out is fetched after a while (ours)
			free_f += 1
			return grounded and (_cell_here().x in [16, 17] and _cell_here().y in [10, 11, 12] or free_f > 420)
		137: return slot.has(1) and slot[1].get("health", 1 << 20) < 100 * 256
		138: return grounded and cut == "" and hurt_f < 0.0
	return super(n, d)

func _white() -> void:
	_play("warp")
	flash_t = 0.0

# ---- 421: the three things of Gola shine, the gate opens ---------------------------------------------------------------------------------------------------------------------
var shine := -1
var shown: Array = []
func _add_thing(base: String, e: Dictionary) -> void:
	if number == 421 and int(e.type) >= 247:
		var n := _model(base, {"file": "labyrinth_items/%s.glb" % ["Gola_Nail", "Gola_Horn", "Gola_Fang"][int(e.type) - 247]})
		if n != null:
			var h := Node3D.new()
			h.add_child(n)
			world.add_child(h)
			h.visible = false
			shown.append(h)
		return
	if number == 111 and int(e.type) == 81: return
	super(base, e)

func _update_shine() -> void:
	if number != 421 or shine < 0: return
	shine += 1
	held = true
	for i in shown.size():
		var k := clampf((shine - 90.0 * i) / 40.0, 0.0, 1.0)
		var n: Node3D = shown[i]
		n.visible = k > 0.0
		var a := i * TAU / 3.0 + shine * 0.02
		n.position = _at(pos.x + cos(a) * 26.0, pos.y + sin(a) * 26.0, pos.z + 34.0 + 14.0 * k + 2.0 * sin(shine * 0.05 + i))
		n.rotation.y = shine * 0.05
		n.scale = Vector3.ONE * k * (1.2 + 0.25 * maxf(0.0, sin((shine - 90.0 * i) * 0.12)) * float(shine < 90 * i + 90))
		if shine == 90 * i + 6:
			_play("magic")
			impact.burst(n.position, Vector3.UP, 2.2)
	if shine == 290: _play("gate")
	if flights.size() == 3 and flights[2].size() > 3 and shine > 290:
		var w := smoothstep(290.0, 400.0, shine)
		flights[2][-2].rotation.y = 1.9 * w
		flights[2][-1].rotation.y = -1.9 * w
	if shine == 420:
		shine = -2
		_to_arena()

func _to_arena() -> void:
	if leaving != "": return
	_white()
	_to_room(111)

# ---- 111 / 112 / 113: how he comes there ------------------------------------------------------------------------------------------------------------------------------------------
func _arrive_here() -> void:
	super()
	said = -1
	free_f = 0
	if number == 111 and journey.get("from", "") != "":
		pos = Vector3(18.5 * 16.0, 41.0 * 16.0, 64.0)
		facing = PI
	elif number in [112, 113]:
		pos = Vector3(286, 181, 64) if number == 112 else Vector3(286, 230, 64)
		facing = PI if number == 112 else 0.0
	else: return
	prev_pos = pos
	cam_z = pos.z

func _free_for(d: Dictionary, p: Vector3) -> String:      # the wooden platform floats to the edge
	if number == 111 and d.type == 76: return "" if p.y > 369.0 else "wall"
	if number in [111, 112] and d.type == 112: return ""
	return super(d, p)

func _playback(n: int) -> void:
	if n == 59: walk_to = Vector2(296.0, 322.0)
	else: super(n)

# ---- King Nole (EnemyAI_Nole $1AE87C, read and watched; one step a picture there, its passes times 4 / 3 here).  He walks after Nigel; 40 .. 160 before him he sends a blade of light, 48 .. 72 he leaps with a stroke, near he strikes; now and
# then he turns into light and comes back out of it beside Nigel.  Under 100 of his 200 the duke steps in.
const FIELD := Rect2(200, 152, 192, 192)
func _set_boss(d: Dictionary) -> void:
	super(d)
	if d.boss == "nole": d.half = 9.0
	if d.boss == "gola":
		d.half = 16.0
		d.up = 1.0                            # 1 = high over the platform, 0 = his head hangs over the edge
		d.rim = "N"
		d.script = d.script.filter(func(c): return c[0] != "MoveDownAbs")      # he comes down in his own way (_update_arena)
		d.pos = Vector3(286, 158, 74)
		d.act = "Script"

func _down(d: Dictionary) -> bool:
	if d.get("boss", "") == "nole": return d.act in ["Rise", "Above", "Land", "Gone", "Beaten", "Script"]
	if d.get("boss", "") == "gola": return d.up > 0.35 or d.act in ["Gone", "Beaten", "Script"]
	return super(d)

func _act(d: Dictionary, what: String) -> void:
	if d.get("boss", "") in ["nole", "gola"]:
		if d.act in ["Beaten", "Gone"]: return
		if what == "Hit": d.hit_f = 0.0
		elif what == "Stand":
			d.act = "Walk" if d.boss == "nole" else "Lurk"
			d.f = 0.0
		return
	super(d, what)

func _boss(d: Dictionary, to: Vector2) -> void:
	if not d.boss in ["nole", "gola"]: return super(d, to)
	d.hit_f = d.get("hit_f", 99.0) + 1.0
	d.walking = false
	if d.has("script"):
		var was: Vector3 = d.pos
		if not d.script.is_empty(): _run_boss(d)
		if d.boss == "nole":
			d.walking = d.pos.distance_to(was) > 0.05
			d.pos.z = 64.0
			if d.walking: d.walk_f += 1.0
		return
	if d.act in ["Beaten", "Gone"]: return
	if d.boss == "nole": _nole(d, to)
	else: _gola(d, to)

func _boss_goes(d: Dictionary) -> void:
	for f in fire: f.node.queue_free()
	fire.clear()
	d.calm = true
	d.act = "Beaten"
	d.f = 0.0
	_play("mir_warp")
	held = true

func _nole(d: Dictionary, to: Vector2) -> void:
	var way := _straight(to)
	var ahead := to.dot(way)
	var side := absf(to.cross(way))
	d.floor = 64.0
	match d.act:
		"Walk", "Stand", "Hit":
			d.face = lerp_angle(d.face, atan2(way.x, way.y), 0.2)
			d.wait = maxi(0, d.wait - 1)
			if d.wait == 0:
				if dice.randf() < 0.012:
					_play("mir_warp")
					return _goes(d, "Rise", way)
				if side <= 16.0 and ahead >= 40.0 and ahead <= 160.0 and dice.randf() < 0.05: return _lines_up(d, "Blade", way)
				if side <= 16.0 and ahead >= 34.0 and ahead <= 72.0 and dice.randf() < 0.03: return _lines_up(d, "Lunge", way)
				if side <= 14.0 and ahead <= 40.0: return _lines_up(d, "Blow", way)
			if to.length() > 26.0: d.walking = _step_boss(d, way * 0.75)
			if d.walking: d.walk_f += 1.0
		"Rise":
			if d.f >= 26.0: _goes(d, "Above", way)
		"Above":
			if d.f >= 34.0 and dice.randf() < 0.23:
				var far := float(dice.randi_range(3, 9)) * 16.0 * (1.0 if dice.randf() < 0.5 else -1.0)
				var p := Vector2(pos.x, pos.y) + (Vector2(far, 0) if dice.randf() < 0.5 else Vector2(0, far))
				if FIELD.has_point(p):
					d.pos = Vector3(p.x, p.y, 64.0)
					d.prev = d.pos
					d.face = atan2(pos.x - p.x, pos.y - p.y)
					_play("mir_warp")
					_goes(d, "Land", way)
		"Land":
			if d.f >= 26.0:
				_goes(d, "Walk", way)
				d.wait = 10
		"Blade":
			if d.f == 26.0: _blade(d, d.go)
			if d.f >= 46.0:
				_goes(d, "Walk", way)
				d.wait = 14
		"Lunge", "Blow":
			if d.act == "Lunge" and d.f < 24.0: _step_boss(d, d.go * 1.6)
			if d.f == 20.0: _play("sword")
			if d.f >= 22.0 and d.f < 32.0 and not d.get("done", false) and safe == 0 and _reaches(d, pos, {"back": -6.0, "front": 42.0, "side": 18.0}):
				d.done = true
				if _untouchable(): _narrow(d)
				else: _hurt(d)
			if d.f >= 46.0:
				_goes(d, "Walk", way)
				d.wait = 10

func _lines_up(d: Dictionary, what: String, way: Vector2) -> void:
	_goes(d, what, way)
	d.face = atan2(way.x, way.y)

const ARC := """
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float outer = 1.0 - smoothstep(0.90, 0.98, length(p));
	float inner = smoothstep(0.86, 0.98, length(p - vec2(0.0, 0.30)));
	float k = outer * inner * smoothstep(0.55, -0.2, p.y);
	ALBEDO = mix(vec3(0.35, 0.65, 1.0), vec3(1.0, 1.0, 0.92), smoothstep(0.2, 0.9, k)) * 2.2;
	ALPHA = k;
}
"""
func _blade(d: Dictionary, way: Vector2) -> void:      # the crescent of light that leaves his halberd (8 units a picture there)
	var n := Node3D.new()
	var q := MeshInstance3D.new()
	var m := PlaneMesh.new()
	m.size = Vector2(44, 44)
	q.mesh = m
	var w := ShaderMaterial.new()
	w.shader = Shader.new()
	w.shader.code = ARC
	q.material_override = w
	q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(q)
	q.rotation = Vector3(0.0, atan2(way.x, way.y) + PI, 0.0)
	var l := OmniLight3D.new()
	l.light_color = Color(0.6, 0.8, 1.0)
	l.light_energy = 2.0
	l.omni_range = 4.0
	n.add_child(l)
	world.add_child(n)
	_play("magic")
	var from := d.duplicate()
	from.stats = [d.stats[0], 30, 0]
	fire.append({"of": d, "node": n, "pos": Vector3(d.pos.x + way.x * 18.0, d.pos.y + way.y * 18.0, 86.0), "way": way * 2.0, "f": 0, "from": from})

# ---- Gola (EnemyAI_Gola $1AEED8): the dragon hangs behind the platform, his claws in its edge; his head comes down over the north or the west edge where Nigel stands, spits, and goes up again.  Only down there it can be struck.
const HIGH := 150.0
var dragon_in := 0.0
var burnt := 0
var view := Vector3.ZERO               # how he had the camera: yaw, pitch, distance
var view_back := 1.0
var over := false
func _gola(d: Dictionary, to: Vector2) -> void:
	var into := Vector2(0, 1) if d.rim == "N" else Vector2(1, 0)      # from the edge on to the platform
	match d.act:
		"Lurk", "Walk", "Stand", "Hit":       # low: what now?
			d.wait = maxi(0, d.wait - 1)
			if d.wait > 0: return
			var k := dice.randf()
			if d.get("spat", 0) >= 5 or k > 0.90:
				d.spat = 0
				_play("mir_warp")
				return _goes(d, "Up", into)
			d.spat = int(d.get("spat", 0)) + 1
			_goes(d, "Fan" if k < 0.45 else "Ball" if k < 0.80 else "Stream", into)
		"Fan":
			if d.f == 26.0: for a in [0.0, 0.75, -0.75]: _spit(d, into, a)
			if d.f >= 52.0: _rests(d, into)
		"Ball":                                    # the head follows him along the edge
			_slides(d, 1.5)
			if d.f == 22.0: _spit(d, into, 0.0)
			if d.f >= 44.0: _rests(d, into)
		"Stream":
			_slides(d, 0.5)
			if d.f >= 24.0 and d.f < 72.0 and int(d.f) % 8 == 0: _spit(d, into, dice.randf_range(-0.12, 0.12))
			if d.f >= 88.0: _rests(d, into)
		"Up":
			d.up = smoothstep(0.0, 90.0, d.f)
			if d.f >= 96.0: _goes(d, "Stomp" if dice.randf() < 0.45 else "Dive", into)
		"Stomp":                                   # he shakes the platform: whoever stands on it is thrown up
			if d.f == 20.0:
				_play("rumble" if sfx.has("rumble") else "land")
				_quake()
				_blow(4, 0.30, 0.7, 1.0, 0.4)
				if grounded and safe == 0:
					hurt_push = Vector2(dice.randf_range(-1, 1), dice.randf_range(-1, 1)).normalized() * 12.0
			if d.f >= 60.0: _goes(d, "Dive", into)
		"Dive":
			if d.f == 1.0:
				d.rim = "N" if dice.randf() < 0.5 else "W"
				_to_edge(d)
				_play("fall")
			if d.f < 40.0: _slides(d, 1.2)
			d.up = 1.0 - smoothstep(20.0, 96.0, d.f)
			if d.f > 70.0 and d.f < 98.0 and safe == 0 and absf(d.pos.x - pos.x) < 24.0 and absf(d.pos.y - pos.y) < 26.0:
				if _untouchable(): _narrow(d)
				else: _hurt(d)
			if d.f == 92.0:
				_quake()
				_play("land")
			if d.f >= 98.0: _rests(d, into)

func _rests(d: Dictionary, into: Vector2) -> void:
	_goes(d, "Lurk", into)
	d.wait = 22                               # there he goes on at once: nobody would get a stroke in (ours)

func _to_edge(d: Dictionary) -> void:
	if d.rim == "N": d.pos = Vector3(clampf(pos.x, 290.0, 376.0), 160.0, 74.0)
	else: d.pos = Vector3(208.0, clampf(pos.y, 176.0, 232.0), 74.0)
	d.prev = d.pos

func _slides(d: Dictionary, v: float) -> void:
	if d.rim == "N": d.pos.x = move_toward(d.pos.x, clampf(pos.x, 290.0, 376.0), v)
	else: d.pos.y = move_toward(d.pos.y, clampf(pos.y, 176.0, 232.0), v)

func _spit(d: Dictionary, way: Vector2, aslant: float) -> void:
	_fire(d, way * 100.0)
	var s: Dictionary = fire[-1]
	s.way = way + Vector2(-way.y, way.x) * aslant
	s.pos = Vector3(d.pos.x + way.x * 26.0, d.pos.y + way.y * 26.0, 84.0)
	s.from.stats = [d.stats[0], 20, 0]
	s.node.scale = Vector3.ONE * 1.3
	s.node.rotation.y = atan2(s.way.x, s.way.y) - atan2(way.x, way.y)

func _show_boss(d: Dictionary) -> void:
	if not d.boss in ["nole", "gola"]: return super(d)
	var clip := "Stand"
	var f := fposmod(Engine.get_physics_frames() * 1.0, d.long.Stand)
	d.node.visible = d.act != "Gone"
	if d.boss == "nole":
		match d.act:
			"Blade", "Lunge", "Blow": clip = "Attack"; f = remap(d.f, 0.0, 46.0, 4.0, d.long.Attack - 1.0)
			"Rise": clip = "Teleport_Out"; f = d.f * 1.8
			"Land": clip = "Teleport_In"; f = d.f * 1.8
			"Above": d.node.visible = false
			"Beaten":
				clip = "Teleport_Out"
				f = d.f
				d.node.visible = d.f < 47.0
			_: if d.walking: clip = "Walk"; f = fposmod(d.walk_f, d.long.Walk)
		if d.act == "Script" and d.has("script") and int(d.pc) < 4: d.node.visible = said == 78 and talk_queue.is_empty()
	else:
		match d.act:
			"Fan": clip = "Attack"; f = remap(d.f, 0.0, 52.0, 6.0, 90.0)
			"Ball": clip = "Breath"; f = remap(d.f, 0.0, 44.0, 14.0, 100.0)
			"Stream": clip = "Breath"; f = d.f * 1.6 if d.f < 28.0 else 45.0 + 8.0 * sin(d.f * 0.3) if d.f < 72.0 else 45.0 + (d.f - 72.0) * 3.0
			_: if said == 83: clip = "Breath"; f = fposmod(Engine.get_physics_frames() * 1.0, 60.0)
		if d.hit_f < 26.0: clip = "Hit"; f = d.hit_f * 1.2
	d.ap.play(clip)
	d.ap.seek(clampf(f, 0.0, d.long[clip] - 0.5) / 60.0, true)

# How he is put together (user 2026-12-27: he holds on with his claws and has his tail round the platform, that shows how big he is): the trunk of the model sits still behind the north west corner, two hands hold the north and the west edge,
# the tail lies over the east edge (finale_things/Gola_Claw, Gola_Tail); only the head of a second copy of the model comes down, on a long neck that is laid anew in every picture.
const BIG := 1.45
const TRUNK := 1.75                     # the trunk: chest and shoulders rise right behind the north corner (drawing of room 112)
const HEAD_BONES := ["Head", "Jaw", "Fin.L", "Fin.R", "Lid.L", "Lid.R"]
const GONE_BONES := {"UpperArm.L": "UpperArm.L", "UpperArm.R": "UpperArm.R", "N1": "N0", "N2": "N0", "N3": "N0", "N4": "N0", "Head": "N0", "Jaw": "N0", "Fin.L": "N0", "Fin.R": "N0", "Lid.L": "N0", "Lid.R": "N0", "Forearm.L": "UpperArm.L", "Claws.L": "UpperArm.L", "Forearm.R": "UpperArm.R", "Claws.R": "UpperArm.R"}
var trunk := {}                        # node, player, skeleton of the still body
var hold: Array = []                   # hands and tail
var neck: MeshInstance3D
var neck_mats: Array = []
var arms: Array = []                   # his left, his right: from the shoulder over the elbow to the wrist
func _find_skeleton(n: Node) -> Skeleton3D:
	for s in n.find_children("*", "Skeleton3D", true, false): return s
	return null

func _set_up_dragon(d: Dictionary) -> void:
	d.bones = _find_skeleton(d.node)
	d.node.scale = Vector3.ONE * BIG
	var n := _model(assets_base, {"file": "game/near/monsters/Gola.glb"})
	world.add_child(n)
	n.scale = Vector3.ONE * TRUNK
	n.rotation.y = PI / 4.0
	n.position = _at(214, 166, 22)
	var ap := _find_player(n)
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	trunk = {"node": n, "ap": ap, "bones": _find_skeleton(n), "foot": n.position}
	hold = []
	for q in [["Gola_Claw", Vector3(238, 146, 64), 0.30], ["Gola_Claw", Vector3(193, 282, 64), PI / 2.0 - 0.12], ["Gola_Tail", Vector3(400, 144, 64), 0.0]]:
		var h := _put(q[0], q[1], 1.0, q[2])
		if h == null: continue
		h.set_meta("foot", h.position)
		hold.append(h)
		if q[0] == "Gola_Tail":
			neck_mats = [null, null]
			for m in h.find_children("*", "MeshInstance3D", true, false):
				for i in m.mesh.get_surface_count():
					var w: Material = m.mesh.surface_get_material(i)
					if w.resource_name == "gola_scales": neck_mats[0] = w
					elif w.resource_name == "gola_belly": neck_mats[1] = w
	neck = MeshInstance3D.new()
	world.add_child(neck)
	arms = [MeshInstance3D.new(), MeshInstance3D.new()]
	for m in arms: world.add_child(m)

func _shrink(sk: Skeleton3D, keep: Callable, to: Callable) -> void:      # what is not wanted of the model shrinks to a point
	var were := []
	for i in sk.get_bone_count(): were.append(sk.get_bone_global_pose(i))
	for i in sk.get_bone_count():
		if keep.call(sk.get_bone_name(i)): sk.set_bone_global_pose(i, were[i])
		else: sk.set_bone_global_pose(i, Transform3D(were[i].basis.orthonormalized() * Basis.from_scale(Vector3.ONE * 0.03), were[to.call(sk, i)].origin))

func _draw_foe(d: Dictionary, p: Vector3) -> void:
	super(d, p)
	if d.get("boss", "") != "gola": return
	if not d.has("bones"): _set_up_dragon(d)
	var t := Engine.get_physics_frames() * 1.0
	var gone_ := pow(clampf((d.f - 50.0) / 190.0, 0.0, 1.0), 2.0) * 460.0 if d.act == "Beaten" else 0.0
	trunk.ap.play("Stand")
	trunk.ap.seek(fposmod(t, 230.0) / 60.0, true)
	_shrink(trunk.bones, func(n: String): return not GONE_BONES.has(n) and not n.begins_with("Tail"), func(sk, i): return sk.find_bone(GONE_BONES.get(sk.get_bone_name(i), "Tail00")))
	_shrink(d.bones, func(n: String): return n in HEAD_BONES, func(sk, _i): return sk.find_bone("Head"))
	var head: Vector3 = d.bones.get_bone_global_pose(d.bones.find_bone("Head")).origin
	var turn := 0.0 if d.rim == "N" else PI / 2.0
	d.yaw = lerp_angle(d.get("yaw", turn), turn, 0.10)
	d.nod = lerpf(d.get("nod", 0.0), -0.25 * d.up, 0.1)
	d.node.rotation = Vector3(d.nod, d.yaw, 0.0)
	d.node.scale = Vector3.ONE * BIG
	var sway := Vector3(sin(t * 0.02) * 3.0, sin(t * 0.031) * 3.0, 0.0)
	if d.act == "Beaten": sway = Vector3(sin(t * 0.23) * 14.0, 40.0 * smoothstep(0.0, 40.0, d.f), 0.0)      # he rears up once more, then his hands slip
	var goal := _at(p.x + sway.x, p.y - (20.0 if d.rim == "N" else 0.0), p.z + 34.0 + HIGH * d.up + sway.y - gone_) + (_at(-20, 0, 0) - _at(0, 0, 0) if d.rim == "W" else Vector3.ZERO)
	if not d.has("glide"): d.glide = goal
	d.glide = d.glide.lerp(goal, 0.16)        # the head never jumps from one edge to the other
	var in_node: Vector3 = d.node.global_transform.affine_inverse() * (d.bones.global_transform * head)
	d.node.position = d.glide - Basis.from_euler(d.node.rotation) * in_node * BIG
	d.node.visible = gone_ < 400.0
	var down_ := Vector3(0, gone_ / 16.0, 0) * _unit()
	var shake := Vector3.ZERO if d.act != "Stomp" else Vector3(0, 0.25 * absf(sin(d.f * 0.5)), 0) * float(d.f < 26.0) * _unit()
	trunk.node.position = trunk.foot - down_ - Vector3(0, 1, 0) * _unit() * 9.0 * (1.0 - smoothstep(0.0, 140.0, dragon_in))
	for h in hold: h.position = h.get_meta("foot") - down_ + shake
	_lay_neck(_bone_at("N0"), d.glide, Basis.from_euler(d.node.rotation) * Vector3(0, 0, 1))
	_lay_arms()
	neck.visible = d.node.visible

func _bone_at(name_: String) -> Vector3: return world.global_transform.affine_inverse() * (trunk.bones.global_transform * trunk.bones.get_bone_global_pose(trunk.bones.find_bone(name_)).origin)

func _lay_neck(from: Vector3, to: Vector3, look_: Vector3) -> void:
	var u := _unit() / 16.0
	var b := from + Vector3(0.45, 1.0, 0.45).normalized() * 105.0 * u
	var c := to - look_ * 62.0 * u + Vector3(0, 46.0 * u, 0)
	var e := to - look_ * 4.0 * u
	var pts := PackedVector3Array()
	var r := PackedFloat32Array()
	for i in 27:
		pts.append(from.bezier_interpolate(b, c, e, i / 26.0))
		r.append(lerpf(34.0, 17.0, pow(i / 26.0, 0.8)))
	_limb(neck, pts, r, Vector3.UP)

func _lay_arms() -> void:                 # the right one is stretched far out to the west edge, the left one is bent, its hand stands before his chest
	for i in 2:
		var h: Node3D = hold[i]
		var from := _bone_at("UpperArm.L" if i == 0 else "UpperArm.R")
		var wrist := h.position + h.basis * Vector3(0, 28, -26)
		var before := h.position + h.basis * Vector3(0, 40, -40)
		var out_ := Vector3(0.7071, 0, -0.7071) * (1.0 if i == 0 else -1.0)      # away from his side
		var elbow := from.lerp(before, 0.52) + (out_ * 34.0 + Vector3(0, 4, 0) if i == 0 else out_ * 6.0 + Vector3(0, 16, 0))
		var knots := [from - out_ * 14.0, from + out_ * 4.0 + Vector3(0, 3, 0), from.lerp(elbow, 0.5) + Vector3(0, 5, 0), elbow, elbow.lerp(before, 0.42) + Vector3(0, 3, 0), before, wrist]
		var wide := [24.0, 30.0, 27.0, 18.5, 23.0, 14.5, 11.5]
		var pts := PackedVector3Array()
		var r := PackedFloat32Array()
		for k in knots.size() - 1:
			for q in 5:
				var t := q / 5.0
				pts.append(knots[k].cubic_interpolate(knots[k + 1], knots[maxi(k - 1, 0)], knots[mini(k + 2, knots.size() - 1)], t))
				r.append(lerpf(wide[k], wide[k + 1], smoothstep(0.0, 1.0, t)))
		pts.append(knots[-1])
		r.append(wide[-1])
		_limb(arms[i], pts, r, Vector3(-0.35, 0.8, -0.35))

func _limb(into: MeshInstance3D, pts: PackedVector3Array, radii: PackedFloat32Array, up_: Vector3) -> void:      # a scaly tube along points: back in blue scales, the underside in violet bands
	const S := 16
	var n := pts.size() - 1
	var parts := [[PackedVector3Array(), PackedVector3Array(), PackedVector2Array(), PackedFloat32Array(), PackedInt32Array()], [PackedVector3Array(), PackedVector3Array(), PackedVector2Array(), PackedFloat32Array(), PackedInt32Array()]]
	var way := 0.0
	var side := Vector3.ZERO
	for i in n + 1:
		var t := (pts[mini(i + 1, n)] - pts[maxi(i - 1, 0)]).normalized()
		if i > 0: way += pts[i].distance_to(pts[i - 1])
		var s := t.cross(up_)
		s = s.normalized() if s.length() > 0.05 else side
		if side != Vector3.ZERO and s.dot(side) < 0.0: s = -s
		side = s
		var w := s.cross(t)
		for q in 2:
			for k in range(5 if q == 0 else 0, (S if q == 0 else 5) + 1):
				var ang := -PI / 2.0 - PI * 5.0 / S + TAU * k / S
				var o := s * cos(ang) + w * sin(ang)
				parts[q][0].append(pts[i] + o * radii[i])
				parts[q][1].append(o)
				parts[q][2].append(Vector2(k * 5.0 / S, way / 40.0) if q == 0 else Vector2(k / 8.0, way / 32.0))
				parts[q][3].append_array([t.x, t.y, t.z, 1.0])
	var mesh := ArrayMesh.new()
	for q in 2:
		var row := S - 5 + 1 if q == 0 else 6
		for i in n:
			for k in row - 1:
				var v := i * row + k
				parts[q][4].append_array([v, v + 1, v + row, v + 1, v + row + 1, v + row])
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = parts[q][0]
		arr[Mesh.ARRAY_NORMAL] = parts[q][1]
		arr[Mesh.ARRAY_TEX_UV] = parts[q][2]
		arr[Mesh.ARRAY_TANGENT] = parts[q][3]
		arr[Mesh.ARRAY_INDEX] = parts[q][4]
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		var m: Material = neck_mats[q]
		if m is BaseMaterial3D and m.cull_mode != BaseMaterial3D.CULL_DISABLED:
			m = m.duplicate()
			m.cull_mode = BaseMaterial3D.CULL_DISABLED
			neck_mats[q] = m
		mesh.surface_set_material(q, m)
	into.mesh = mesh

func _breath_on(who: Dictionary) -> void:      # CSA_0153
	if who.is_empty(): return
	for f in foes:
		if f.get("boss", "") == "gola":
			for a in 5: _spit(f, Vector2(who.pos.x - f.pos.x, who.pos.y - f.pos.y).normalized(), (a - 2) * 0.16)

func _update_arena() -> void:
	if number == 112:
		dragon_in += 1.0
		var whole := rain >= 0
		for f in foes: if f.get("boss", "") == "gola" and (f.has("script") or f.act == "Beaten"): whole = true
		if dragon_in == 1.0: view = Vector3(yaw, pitch, dist)
		if whole and dragon_in > 12.0:            # the lens goes back: only so one sees how big he is (when he comes and when he falls)
			view_back = 0.0
			yaw += wrapf(45.0 - yaw, -180.0, 180.0) * 0.035
			pitch += (-21.0 - pitch) * 0.035
			dist += (34.0 - dist) * 0.035
		elif view_back < 1.0:
			view_back += 1.0 / 80.0
			yaw += wrapf(view.x - yaw, -180.0, 180.0) * 0.08
			pitch += (view.y - pitch) * 0.08
			dist += (view.z - dist) * 0.08
		for f in foes:
			if f.get("boss", "") != "gola": continue
			if f.has("script"):
				held = true
				f.up = 1.0 - smoothstep(20.0, 150.0, dragon_in)
				if dragon_in == 40.0 or dragon_in == 150.0: _quake()
			if f.act == "Beaten": f.f += 1.0
		if burnt > 0:                             # only ash is left of him
			burnt += 1
			for p in people:
				if p.type != 112 or p.get("node") == null: continue
				p.node.scale = Vector3.ONE * clampf(1.0 - burnt / 50.0, 0.02, 1.0)
				if burnt >= 50: p.node.visible = false
				if burnt % 6 == 0 and burnt < 50: impact.burst(_at(p.pos.x, p.pos.y, p.pos.z + 16.0), Vector3.UP, 1.6)
				if burnt == 50: p.on = false
	elif number == 111:
		if over:                                # over there: no way back, once he stands wholly on the platform
			held = true
			walk_to = Vector2(296.0, 322.0)
			if pos.y < 336.0:
				over = false
				walk_to = Vector2.INF
				for x in [17, 18, 19]: for y in range(22, 39): cells.erase(Vector2i(x, y))
		for f in foes: if f.get("boss", "") == "nole" and f.act == "Beaten": f.f += 1.0

# ---- the end (CSA_0154): gold rains down, white light, Friday and Nigel alone on the platform, the scroll_ ---------------------------------------------------------------------------
var rain := -1
var riches: Array = []
var ending := -1
var scroll_: Control
const CAST := ["LANDSTALKER", "The Treasures of King Nole", "", "Nigel", "Friday", "", "Princess Lara", "Duke Mercator", "Kayla", "Ink", "Wally", "Zak", "Fara", "Massan", "Gumi", "Prospero", "Arthur", "Dexter", "Moralis", "Pockets", "Helga", "Cutter", "Tibor", "Mir", "Miro", "Ifrit", "Spinner", "Gola", "King Nole", "", "Remake", "Project Friday", "", "Thank you for playing!"]
func _the_end() -> void:
	_scene_song("-")                      # SND_Stop
	rain = 0
	held = true
	print("finale: the gold rains")

func _update_end() -> void:
	var shots := OS.get_environment("LANDSTALKER_GODOT_RIDESHOT")      # test aid: a picture every so many passes while a scene of the finale holds him
	if shots != "" and held and number in [112, 113, 421] and Engine.get_physics_frames() % int(shots) == 0: get_viewport().get_texture().get_image().save_png(OS.get_environment("LANDSTALKER_GODOT_ROBOTDIR").path_join("ride%d_%06d.png" % [number, Engine.get_physics_frames()]))
	if rain >= 0:
		rain += 1
		held = true
		if rain == 2:                             # it falls round the platform, past the two, into the deep (user 2026-12-27: 'ringsumher neben der Plattform, sonst passt es nicht zum Ende')
			var m := CylinderMesh.new()
			m.top_radius = 0.13
			m.bottom_radius = 0.13
			m.height = 0.03
			m.radial_segments = 14
			m.rings = 1
			var g_ := StandardMaterial3D.new()
			g_.albedo_color = Color(1.0, 0.76, 0.18)
			g_.metallic = 0.5
			g_.roughness = 0.25
			g_.emission_enabled = true
			g_.emission = Color(0.85, 0.52, 0.08)
			g_.emission_energy_multiplier = 0.8
			m.material = g_
			for q in [[296, 78, 190, 44], [296, 420, 190, 46], [128, 248, 44, 130], [466, 248, 46, 130]]:      # middle and half size of the strip beside each edge
				var c := CPUParticles3D.new()
				c.amount = 420
				c.lifetime = 3.6
				c.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
				c.emission_box_extents = Vector3(q[2], 20, q[3])
				c.direction = Vector3.DOWN
				c.spread = 5.0
				c.gravity = Vector3(0, -6.0, 0)
				c.initial_velocity_min = 1.0
				c.initial_velocity_max = 3.0
				c.angular_velocity_min = -500.0
				c.angular_velocity_max = 500.0
				c.particle_flag_rotate_y = true
				c.mesh = m
				world.add_child(c)
				c.position = _at(q[0], q[1], 330)
		if rain % 9 == 0 and rain < 330: _play("gold")
		for h in riches: h.position.y = h.get_meta("foot") - 170.0 * pow(clampf((rain - 90.0) / 300.0, 0.0, 1.0), 1.6) * _unit() / 16.0      # and the treasure sinks into the earth
		if rain == 420:
			if number == 112: yaw = view.x; pitch = view.y; dist = view.z
			_white()
			_to_room(113)
	if number == 113:
		if ending < 0 and leaving == "":
			ending = 0
			_scene_song("45")
			_last_words()
			held = true
			_say_then(END, {}, func(): ending = 1)
			print("finale: the last words")
		elif ending >= 1:
			ending += 1
			held = true
			_credits(ending)

func _credits(t: int) -> void:
	if scroll_ == null:
		_scene_song("27")
		var l := CanvasLayer.new()
		l.layer = 9
		add_child(l)
		scroll_ = Control.new()
		scroll_.set_anchors_preset(Control.PRESET_FULL_RECT)
		l.add_child(scroll_)
		var dark := ColorRect.new()
		dark.color = Color.BLACK
		dark.set_anchors_preset(Control.PRESET_FULL_RECT)
		scroll_.add_child(dark)
		var text := Label.new()
		text.name = "Names"
		text.text = "\n".join(CAST)
		text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		text.add_theme_font_size_override("font_size", 40)
		text.add_theme_color_override("font_color", Color(1.0, 0.86, 0.48))
		text.size = Vector2(1280, 0)
		scroll_.add_child(text)
		print("finale: the scroll_")
	scroll_.get_child(0).modulate.a = clampf(t / 90.0, 0.0, 1.0)
	var text: Label = scroll_.get_child(1)
	var high := get_viewport().get_visible_rect().size
	text.size.x = high.x
	text.position.y = high.y - maxf(0.0, t - 90.0) * 0.9
	if t == 90 + int((high.y + text.size.y) / 0.9) or t > 120 and Input.is_action_just_pressed("ui_accept"):
		print("finale: the end")
		get_tree().change_scene_to_file("res://slots.tscn")

func _ground_at(x: float, y: float, z: float, airborne: bool):      # 421: he walks up the wide steps without a jump: the last 14 units before a step rise like a ramp
	if number != 421: return super(x, y, z, airborne)
	for o in [Vector2(-7.5, -7.5), Vector2(7.5, -7.5), Vector2(-7.5, 7.5), Vector2(7.5, 7.5)]: if not cells.has(Vector2i(floori((x + o.x) / 16.0), floori((y + o.y) / 16.0))): return null
	var c = cells.get(Vector2i(floori(x / 16.0), floori(y / 16.0)))
	if c == null: return null
	var d := fposmod(y - 736.0, 64.0)
	return float(c[0]) + (16.0 * (1.0 - d / 14.0) if y < 750.0 and d < 14.0 and floori(y / 16.0) > 9 else 0.0)

func _tile_swap(n: int, d: Dictionary) -> void:
	super(n, d)
	if number != 111 or d.type != 76: return
	if n == 8:                                # the platform sets off with him
		held = true
		for x in [17, 18, 19]: for y in range(22, 37): cells[Vector2i(x, y)] = [48.0, false]
	elif n == 3: over = true

func _last_words() -> void:               # the ending of the Japanese original: the treasure is lost (landstalker/lang/en_ending.json)
	var t = JSON.parse_string(FileAccess.get_file_as_string(preload("res://where.gd").lang().path_join("en_ending.json")))
	if t is Dictionary: texts.merge(t.get("ending_jp", {}).get("strings", {}), true)
