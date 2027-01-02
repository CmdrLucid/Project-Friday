extends "res://climb.gd"
# Training ground behind Massan's cave (2026-12-22, own design, not a room of the original): sword practice against slimes.
# Numbers of the original (read from the ROM / disassembly): hits needed = health / damage (_stroke_power: grows with his hearts); at 4 hearts one stroke does
# 256 + 0..95 (CalculatePlayerDamageOutput, defence of the slimes is eaten by the minimum), white slime 2 x 256, blue 4 x 256,
# brown 6 x 256 (EnemyStats $01B6F0); a touch takes strength x 256 + 0..95 of 1024 (4 hearts), then 63 passes of protection.
const Slime := preload("res://slime.gd")
const STROKES := {
	"Slash": {"at": HIT_FROM, "end": SWING, "back": 8.0, "front": 32.0, "side": 16.0},
	"Stab": {"at": 10, "end": 14, "back": 6.0, "front": 54.0, "side": 11.0}}
const STATS := {60: {"health": 2, "power": 1, "gold": 1}, 61: {"health": 4, "power": 2, "gold": 2}, 62: {"health": 6, "power": 3, "gold": 3}, 129: {"health": 8, "power": 5, "gold": 4}, 130: {"health": 8, "power": 7, "gold": 5}, 131: {"health": 7, "power": 9, "gold": 6}}   # gold of EnemyStats: the money bag
const DEFENCE := {   # of every enemy that can be hurt (EnemyStats $01B6F0, third byte), by type: half hearts taken off each stroke, see _stroke_power
	0: 6, 4: 5, 5: 14, 6: 19, 7: 9, 8: 22, 9: 25, 23: 18, 24: 20, 25: 23, 26: 17, 27: 29, 28: 33, 29: 16, 30: 17, 31: 26,
	32: 1, 33: 3, 34: 5, 35: 25, 36: 30, 37: 35, 38: 7, 39: 14, 40: 17, 41: 10, 42: 17, 43: 29, 44: 8, 45: 16, 46: 19, 54: 7,
	55: 13, 56: 21, 57: 9, 58: 19, 59: 25, 60: 3, 61: 3, 62: 7, 75: 0, 110: 15, 112: 15, 124: 5, 125: 7, 126: 11, 127: 15, 129: 18,
	130: 22, 131: 30, 133: 13, 136: 5, 137: 5, 138: 5, 139: 1, 143: 50, 144: 50, 146: 99, 147: 60, 149: 6, 150: 12, 151: 20, 157: 22, 159: 20,
	160: 25, 162: 31, 165: 31, 167: 15, 170: 23, 171: 15}
const PLACES := [[60, 10, 6], [60, 8, 12], [60, 15, 14], [61, 13, 9], [61, 18, 5], [62, 7, 9]]
const HEARTS := 4
const SAFE := 63
# Ordinary nonlethal sword hits in the original (behaviours 10..13).
# Nigel's damage playback adds one more step out and one back.
const RECOIL_STEPS := 16
const RECOIL_SPEED := 2.0
# So long an ordinary enemy is helpless: the sixteen steps back and no pass more. Its script ends with LoadSpecialAI ($2B), EnemyAI_*_B puts it straight into the chase, so it guards or winds up
# a blow while Nigel is still coming (user 2027-01-02: 'ich kann jeden der Gegner stun locken'; until then the clip Hit of 28 to 36 passes and a rest of 8 to 30 more).
const REELS := float(RECOIL_STEPS)
static func _reel_ends(d: Dictionary, long: float) -> bool: return d.f >= (REELS if d.get("reels", false) else long)
static func _reel_frame(d: Dictionary, now: float, long: float) -> float: return remap(minf(now, REELS), 0.0, REELS, 3.0, long - 0.5) if d.get("reels", false) else now      # the whole clip in the shorter time
const CAVE := Rect2(419, 138, 40, 44)
const START := Vector2(431, 160)      # in the cave mouth
const LENGTH := {"Stand": 96, "Walk": 44, "Wobble": 64, "Jump": 68, "Hit": 34, "Burst": 12}
const WINDUP := 25.0                  # passes a slime crouches before it jumps
const NOTICE := 140.0                # a slime this near goes for Nigel (user 2026-12-22: more aggressive; 170 with short rests was too much)
const ATTACKERS := 1                 # so many may jump at the same time
const AGAIN := 420                    # passes until a popped slime comes back

var foes: Array[Dictionary] = []
var dice := RandomNumberGenerator.new()
var health := HEARTS * 256
var safe := 0
var hurt_f := -1.0
var hurt_push := Vector2.ZERO         # separate impulses from the floor and traps
var hurt_tracks := []
var stroke_id := 0
var stroke_cut := ""
var stroke_f := 0.0
var row: Hearts
var frozen := 0                       # passes the place still stands after a hit (feel.hit)
var only_two := false                 # the stop is for him and those his blow meets (d.stop) alone, the other enemies, sparks and the lens go on (user 2026-12-28: 'Local Hitstop'); false = all of them (the ground trembles, brunnen.gd)
const WHITE := 0.1                    # seconds a struck enemy fades back from white after the stop (user 2026-12-28: 'white flash .. 1.0 to 0.0 over 0.1 seconds')
const WHITE_AT := 0.9
var shake := 0.0                      # metres, dies away
var shake_t := 0.0
var impact: Impact
const Impact := preload("res://impact.gd")
# Narrow escape (user 2026-12-22, own idea): he sidesteps or jumps back and the attack goes through the place he just left (or through him while nothing
# can hurt him), at most NARROW passes after the dodge began. Then his next stroke that hits counts double (first sword) or the blade takes half of its charge (Magic Sword).
# The slow time of the enemies that belonged to it is off (user 2026-12-26); SLOW_LONG = 72 passes brings it back.
const NARROW := 18
const SLOW_LONG := 0                  # passes, the rest of the dodge included
const SLOW_BY := 3                    # one pass of an enemy in so many of Nigel
const READY_LONG := 100               # so long the double hit waits
var dodge_at := Vector3.ZERO
var dodge_since := 999
var slow := 0
var slow_k := 0                       # passes since the enemies' last one
var ready_left := 0
var ready_id := -1                    # the stroke that uses it up (it may hit several)
var focus := preload("res://focus.gd").new()
var gold := 0                         # money bags picked up (orcs.gd), kept on the way between the places
var gold_label: Label
var bags: Array[Dictionary] = []      # money bags on the ground (user 2026-12-22: slimes drop them too): node, pos, gold, f, taken
var bag_model: Node3D                 # loaded once, copied for every bag
var assets_base := ""

class Hearts extends Control:
	var value := 4.0
	var count := 4
	func _draw() -> void:
		for i in count:
			var c := Vector2(30 + i * 40, 30)
			_heart(c, 17.0, Color(0.12, 0.05, 0.10, 0.75), 1.0)
			_heart(c, 13.5, Color(0.36, 0.16, 0.20, 0.9), 1.0)
			_heart(c, 13.5, Color(0.93, 0.20, 0.24), clampf(value - i, 0.0, 1.0))
	func _heart(c: Vector2, r: float, col: Color, part: float) -> void:
		if part <= 0.02:
			return
		var pts := PackedVector2Array()
		for k in 40:
			var a := TAU * k / 40.0
			pts.append(c + Vector2(16.0 * pow(sin(a), 3), -(13.0 * cos(a) - 5.0 * cos(2 * a) - 2.0 * cos(3 * a) - cos(4 * a))) * r / 16.0)
		if part < 1.0:   # filled from the left
			var cutter := PackedVector2Array([c + Vector2(-r - 2, -r - 4), c + Vector2(-r + 2 * r * part, -r - 4), c + Vector2(-r + 2 * r * part, r + 4), c + Vector2(-r - 2, r + 4)])
			for poly in Geometry2D.intersect_polygons(pts, cutter):
				draw_colored_polygon(poly, col)
		else:
			draw_colored_polygon(pts, col)

const GROUND := """
shader_type spatial;
varying vec2 at;
uniform float west_gate = 0.0;
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
}
float fbm(vec2 p) { return 0.5 * noise(p) + 0.3 * noise(p * 2.1 + 3.7) + 0.2 * noise(p * 4.3 + 9.1); }
void vertex() { at = VERTEX.xz / 16.0 + vec2(16.0, 19.0); }   // cells of the height map
void fragment() {
	// a trodden circle and the path from the cave, painted like the village: soft patches, no pixels
	float w = fbm(at * 0.9) - 0.5;
	float ring = length((at - vec2(13.0, 10.0)) / vec2(8.6, 6.4)) + w * 0.42;
	float path = max(abs(at.y - 10.0) / 1.7, step(at.x, 13.0) * 9.0) + w * 0.9;
	if (west_gate > 0.5) path = min(path, max(abs(at.y - 10.0) / 1.7, step(5.0, at.x) * 9.0) + w * 0.9);   // to the gate in the west fence
	float earth = 1.0 - smoothstep(0.93, 1.03, min(ring, path));
	vec3 grass = mix(vec3(0.075, 0.22, 0.030), vec3(0.155, 0.335, 0.050), fbm(at * vec2(1.6, 1.2) + 5.0));
	vec3 sand = mix(vec3(0.36, 0.175, 0.055), vec3(0.545, 0.305, 0.115), fbm(at * vec2(1.3, 2.6)));
	sand *= 0.93 + 0.14 * noise(at * 11.0);
	float rim = smoothstep(0.80, 0.97, min(ring, path)) * earth;
	ALBEDO = mix(grass, sand * (1.0 - 0.18 * rim), earth);
	ROUGHNESS = 1.0;
	SPECULAR = 0.1;
}
"""

func _build_training() -> Array:
	var plane := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(90, 90) * CELL
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = GROUND
	pm.material = m
	plane.mesh = pm
	plane.position.y = FLOOR
	world.add_child(plane)
	var items := [{"file": "massan_square/MassanRidge.glb", "at": Vector2(224, 208), "yaw": 180.0, "low": -FLOOR}]   # Massan's own rock, turned: the cave opens to the west here
	for x in range(4, 25):
		items.append({"file": "massan_square/%s.glb" % ("FenceB" if x % 2 else "Fence"), "at": Vector2(x * 16 + 8, 24), "yaw": 0.0})
	for x in range(4, 21):
		items.append({"file": "massan_square/%s.glb" % ("FenceB" if x % 2 else "Fence"), "at": Vector2(x * 16 + 8, 296), "yaw": 180.0})
	m.set_shader_parameter("west_gate", 1.0)
	for y in range(2, 18):
		if y in [9, 10]:
			continue                      # the gate to the orcs (user 2026-12-22: a room of their own beside this one)
		items.append({"file": "massan_square/%s.glb" % ("FenceB" if y % 2 else "Fence"), "at": Vector2(56, y * 16 + 8), "yaw": 90.0})
	items.append({"file": "massan_square/FenceCorner.glb", "at": Vector2(56, 296), "yaw": -90.0})
	items.append({"file": "massan_square/FenceCorner.glb", "at": Vector2(56, 24), "yaw": 180.0})
	var r := RandomNumberGenerator.new()
	r.seed = 11
	for p in [[1, 1], [0, 4], [1.4, 6.6], [1.2, 13.2], [0.2, 15.6], [1.6, 18.6], [4, -1.4], [6.6, -0.6], [9.6, -1.8], [12, -0.7], [14.8, -1.5], [17.4, -0.6], [19.6, -2.2],
			[3.6, 21], [6.4, 20.4], [9, 21.6], [11.8, 20.3], [14.4, 21.4], [17, 20.5], [-2.6, 2], [-3, 7.6], [-2.4, 13.4], [-1.8, 19.8]]:
		items.append({"file": "massan_square/Pine.glb", "at": Vector2(p[0], p[1]) * 16, "yaw": r.randf_range(0, 360), "size": r.randf_range(1.15, 1.75)})
	for x in range(-4, 30):
		for y in range(-4, 24):
			cells[Vector2i(x, y)] = [0.0 if x >= 4 and x <= 23 and y >= 2 and y <= 17 else 80.0, not (x >= 4 and x <= 23 and y >= 2 and y <= 17)]
	for x in [24, 25, 26, 27, 28]:
		for y in [9, 10]:
			cells[Vector2i(x, y)] = [0.0, false]
	for y in range(3, 17):
		cells[Vector2i(24, y)] = [0.0, false]
	for x in range(-4, 4):
		for y in [9, 10]:
			cells[Vector2i(x, y)] = [0.0, false]
	for c in [[5, 3], [6, 3], [5, 4], [22, 15], [23, 15], [23, 14], [5, 16], [20, 3]]:
		items.append({"file": SHRUB, "at": Vector2(c[0] * 16 + 8, c[1] * 16 + 8), "yaw": 0.0, "pos": Vector2(c[0], c[1])})
		cells[Vector2i(c[0], c[1])] = [16.0, true]
	_mark_hedges(items.filter(func(e): return e.file == SHRUB))
	for c in [[22, 3], [6, 15]]:
		items.append({"file": "massan_square/Pine.glb", "at": Vector2(c[0] * 16 + 8, c[1] * 16 + 8), "yaw": r.randf_range(0, 360)})
		cells[Vector2i(c[0], c[1])] = [48.0, true]
	return items

func _ready() -> void:
	_take_journey()
	detail_mode = "near" if detail_mode == "" else detail_mode
	_parse_shot()
	_build_environment()
	_build_sky()
	world = Node3D.new()
	world.scale = Vector3.ONE / CELL
	add_child(world)
	var base: String = preload("res://where.gd").assets()
	assets_base = base
	var missing := []
	for e in _build_training():
		var n := _model(base, e)
		if n == null:
			if not missing.has(e.file): missing.append(e.file)
			continue
		n.position = Vector3(e.at.x - ORIGIN.x, FLOOR + e.get("low", 0.0), e.at.y - ORIGIN.y)
		n.rotation_degrees.y = e.yaw
		n.scale = Vector3.ONE * e.get("size", 1.0)
		world.add_child(n)
		if not e.get("shade", true):
			for m in n.find_children("*", "MeshInstance3D", true, false):
				(m as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for key in e.get("joins", []):
			for part in n.find_children("*", "MeshInstance3D", true, false):
				var index := (part as MeshInstance3D).find_blend_shape_by_name(key)
				if index != -1:
					(part as MeshInstance3D).set_blend_shape_value(index, 1.0)
	# Nigel: the same steps as in massan.gd's _ready
	hero = _model(base, {"file": nigel})
	world.add_child(hero)
	hero_ap = _find_player(hero)
	for c in hero_ap.get_animation_list():
		hero_ap.get_animation(c).loop_mode = Animation.LOOP_NONE if c in ONCE else Animation.LOOP_LINEAR
	for c in ["Jump", "LeapL", "LeapR"]:
		_flatten_jump(hero_ap.get_animation(c) if hero_ap.has_animation(c) else null)
	if hero_ap.has_animation("CarryJump"):    # with a crate he rose twice as high as he should: once in the clip, once in the game (user 2026-12-24)
		_flatten_jump(hero_ap.get_animation("CarryJump"))
		_flatten_load(hero_ap.get_animation("CarryJump"))
	hero_ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	_setup_upper()
	_setup_friday(base)
	_setup_hurt()
	impact = Impact.new()
	world.add_child(impact)
	add_child(focus)
	_parse_input_script()
	testing = shot.has("file") or not script_steps.is_empty()
	if shot.has("file"):
		Engine.max_physics_steps_per_frame = 1
	yaw = -45.0
	pitch = -34.0
	dist = 12.0
	if shot.has("file"):
		var p := OS.get_environment("LANDSTALKER_GODOT_SHOT").split(",")
		if p.size() > 2: yaw = float(p[2])
		if p.size() > 3: pitch = float(p[3])
		if p.size() > 4: dist = float(p[4])
	cam = Camera3D.new()
	cam.fov = 40.0
	cam.near = 0.05
	cam.far = 400.0
	add_child(cam)
	_build_ui(missing, base)
	help = label
	help.visible = false                  # user 2026-12-22: no text here; Select / H shows it
	var cl := CanvasLayer.new()
	add_child(cl)
	row = Hearts.new()                    # the old row: replaced by the HUD of place.gd, kept hidden
	row.count = HEARTS
	row.visible = false
	cl.add_child(row)
	_setup_arc(base)
	_setup_audio(base)
	for name in ["foe_hit", "foe_die", "die", "hurt", "gold", "found", "heal", "clang", "poison", "throw", "magic", "rumble"]:   # the original effects $67 (EnemyHit1), $66 (EnemyDie1), $61 (NigelHit1), $6A (PickupMoney), tools/game_sounds.py
		var w := base.path_join("sounds/%s.wav" % name)
		if FileAccess.file_exists(w):
			var pl := AudioStreamPlayer.new()
			pl.stream = _wav(w)
			pl.volume_db = 1.0
			pl.max_polyphony = 3
			add_child(pl)
			sfx[name] = pl
	_setup_talk()
	dice.seed = 60 if testing else int(Time.get_unix_time_from_system())
	_spawn_foes(base)
	health = roundi(float(journey.get("hearts", _max_hearts())) * 256)
	gold = int(journey.get("gold", 200))       # the same purse as the shop (shop.gd PURSE) until the game saves
	_arrive_here()
	var s := OS.get_environment("LANDSTALKER_GODOT_START")
	if s != "" and not journey.has("from"):
		pos = Vector3(float(s.get_slice(",", 0)) * 16 + 8, float(s.get_slice(",", 1)) * 16 + 8, 0)
		prev_pos = pos
		walk_left = 0
		target = _hero_point()
	gold_label = Label.new()
	gold_label.position = Vector2(14, 52)
	gold_label.add_theme_font_size_override("font_size", 22)
	gold_label.add_theme_color_override("font_color", Color(1.0, 0.86, 0.35))
	gold_label.add_theme_color_override("font_outline_color", Color(0.1, 0.05, 0.08))
	gold_label.add_theme_constant_override("outline_size", 6)
	gold_label.visible = false            # the HUD shows the golds
	cl.add_child(gold_label)
	_show_hearts()
	_update_camera()
	_update_label()
	print("%s: %d enemies, in after %d ms" % [name.to_lower(), foes.size(), Time.get_ticks_msec()])

func _spawn_foes(base: String) -> void:
	for p in PLACES:
		_new_foe(base, p[0], Vector3(p[1] * 16 + 8, p[2] * 16 + 8, 0))

func _arrive_here() -> void:
	if journey.get("from", "") == "orcs":
		_arrive(Vector2(40, 160), Vector2(1, 0), 30)      # through the gate in the west fence
	else:
		_arrive(START, Vector2(-1, 0), 34)

func _down(d: Dictionary) -> bool:        # popped, falling or not back yet: no target, cannot be hit
	return d.act in ["Burst", "Born", "Fall", "Gone"]

func _power(d: Dictionary) -> int:
	return STATS[d.type].power * 256

# CalculatePlayerDamageOutput $01657E of the original: Nigel's strength is a quarter of his MOST hearts (not of those he has left), less the defence of the
# enemy, at least one heart; 256 = one heart, chance adds up to 95 for each.  4 hearts = 1, 8 = 2, 12 = 3 ..,
# before the defence: felt with more than 2 x defence + 4 hearts: white slime (3) from 11 on, yellow orc (5) from 15, dark red one (14) from 33.
func _stroke_power(d: Dictionary) -> int:
	var power := maxi(256, _max_hearts() * 64 - int(DEFENCE.get(int(d.type), 0)) * 128)
	return power + (power >> 8) * dice.randi_range(0, 95)

func _pack() -> Dictionary:
	var j := super()
	j.from = "training"
	j.hearts = health / 256.0
	j.gold = gold
	return j

func _hud_values() -> Array:
	return [health / 256.0, _max_hearts(), gold]

func _set_life(hearts: float) -> void:
	health = roundi(hearts * 256)
	_show_hearts()

func _show_hearts() -> void:
	row.value = health / 256.0
	row.queue_redraw()
	if gold_label:
		gold_label.text = "" if gold == 0 else "%d gold" % gold

func _update_label() -> void:
	if label == null:
		return
	var extra := "" if _direct() else "\nlocked: stick forward + sword: stab   B / C + stick back: somersault, aside: sidestep\nhold L2 / Shift: lock on (right stick / Tab: next one)"
	label.text = "" if shot.size() > 0 else "Training ground  %d fps\nLeft stick / WASD: walk   A / Space: jump   X / F: sword on the ground or in the air%s\nL1 R1 / wheel: zoom   Y / R: Friday\nThrough the cave: back to Massan   Select / H: hide this   Start / Esc: quit" % [Engine.get_frames_per_second(), extra]
	if label.text != "":
		label.text += _feel_line()

# ---- slimes ----------------------------------------------------------------------------------------------------------
func _solid(p: Vector3) -> bool:
	# the turned rock: east face about x 25, it comes forward beside the fences (measured on the model)
	return p.z < 190.0 and (p.x > 400.0 or (p.y > 288.0 and p.x > 312.0) or (p.y < 14.0 and p.x > 334.0))

func _fighters() -> Array:
	return foes

func _in_combat() -> bool:
	if super(): return true
	# Respond before the first swing too, but leave traversal and bystanders alone.
	for enemy in foes:
		if not (enemy.get("chase", false) or enemy.act in ["Attack", "Lunge", "Jump", "Strike"]): continue
		if not _down(enemy) and pos.distance_squared_to(enemy.pos) <= 64.0 * 64.0: return true
	return false

func _targets() -> Array:
	return foes.filter(func(d): return not _down(d))

var stand_in: Node3D                   # route.gd: the picture of this enemy that already stands there becomes the enemy
func _foe_model(path: String) -> Node3D:
	var n := stand_in if stand_in != null else _load_glb(path)
	stand_in = null
	if n != null and n.get_parent() == null: world.add_child(n)
	return n

func _new_foe(base: String, kind: int, at: Vector3) -> void:
	var n := _foe_model(base.path_join("game/near/slime/Slime.glb"))
	if n == null:
		return
	var seen: MeshInstance3D = n.get_meta("seen") if n.has_meta("seen") else Slime.dress(n, kind)
	n.set_meta("seen", seen)              # stays behind as a picture when Nigel crosses the border, becomes the enemy again when he comes back: dressed once only
	var ap := _find_player(n)
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var pop = Slime.Pop.new(kind, foes.size() + 3)
	world.add_child(pop)
	pop.visible = false
	# the keys massan.gd's collision needs: pos, prev, height, kind, mode, talk, talking
	var d := {"node": n, "ap": ap, "seen": seen, "pop": pop, "type": kind, "kind": "slime", "mode": "slime", "talk": -1, "talking": false, "height": 12.0,
		"pos": at, "prev": at, "home": at, "face": dice.randf() * TAU, "health": 0, "act": "", "f": 0.0, "wait": 0, "dir": Vector2.ZERO, "push": Vector2.ZERO, "struck": -1, "since": 999, "tired": 0}
	foes.append(d)
	_wake(d)

func _change_combat() -> void:
	super()
	dodge_since = 999
	ready_left = 0
	ready_id = -1
	slow = 0

func _dodged() -> void:
	dodge_at = pos
	dodge_since = 0

func _narrow(d: Dictionary) -> void:
	if _direct() or not feel.narrow or dodge_since > NARROW or slow > 0 or safe > 0 or leaving != "":
		return
	dodge_since = 999
	if _magic_sword():                     # with it no slow time and no double hit, the blade takes the fire at once (user 2026-12-26): two escapes fill it
		if int(journey.get("golden", 0)) <= 0: journey.charge = mini(CHARGED, _charge() + ESCAPE_FILLS)
		if testing: print("training: pass %d narrow escape from type %d, charge %d" % [pass_no, d.type, _charge()])
		return
	slow = SLOW_LONG
	slow_k = 0
	ready_left = READY_LONG
	ready_id = -1
	focus.start()
	if testing:
		print("training: pass %d narrow escape from type %d" % [pass_no, d.type])

func _wake(d: Dictionary) -> void:
	d.health = STATS[d.type].health * 256
	d.node.visible = true
	d.since = 999
	Slime.tune(d.seen, "fade", 1.0)
	Slime.tune(d.seen, "flash", 0.0)
	_act(d, "Stand")
	npcs.append(d)

func _act(d: Dictionary, what: String) -> void:
	d.act = what
	d.f = 0.0
	if what == "Stand":
		var near := Vector2(pos.x - d.pos.x, pos.y - d.pos.y).length() < NOTICE
		d.wait = dice.randi_range(34, 100) if near else dice.randi_range(40, 130)

# Jump contact includes both outer edges. Keep the existing walking clearance.
static func _slime_contact(x: float, y: float, at: Vector3, strikes: bool) -> bool:
	var gap := maxf(absf(x - at.x), absf(y - at.y))
	return gap <= HALF * 2.0 if strikes else gap < HALF * 2.0

func _walk_contact(blocker) -> void:
	if not _direct() or safe > 0 or foes.is_empty(): return
	if blocker != null: _contact_damage(blocker, true)
	if grounded and safe == 0 and _on_heads():
		var under = _carrier()
		if under != null: _contact_damage(under, true)

func _contact_damage(d: Dictionary, walked := false) -> bool:
	if not _direct() or safe > 0 or health <= 0 or _led() or talk_mode != "": return false
	if d.get("kind", "") not in ["foe", "orc", "slime"] or d.get("health", 0) <= 0: return false
	if d.get("calm", false) or d.get("waits", false) or d.has("box") or _down(d) or _power(d) <= 0: return false
	var heading := facing
	if not _hurt(d): return false
	# Walking into a hostile body keeps Nigel facing along his own step.
	if walked and recoil_left > 0:
		facing = heading
		recoil_step = -Vector2(sin(heading), cos(heading)) * RECOIL_SPEED
	return true

func _blocked_by_nigel(d: Dictionary, x: float, y: float, z: float) -> bool:
	var strikes: bool = d.act == "Jump" and d.f > WINDUP
	if strikes and _slime_contact(x, y, dodge_at, true) and z < dodge_at.z + 30.0:
		_narrow(d)
	if not _slime_contact(x, y, pos, strikes) or pos.z >= z + d.height or z >= pos.z + 30.0:
		return false
	if strikes and _untouchable(): _narrow(d)
	var hit := _contact_damage(d) if _direct() else strikes and _hurt(d)
	if hit and strikes:
		d.push = Vector2(d.pos.x - pos.x, d.pos.y - pos.y).normalized() * 26.0
		d.tired = 150
	return true

func _slide(d: Dictionary, v: Vector2) -> bool:
	var x: float = d.pos.x + v.x
	var y: float = d.pos.y + v.y
	if _blocked_by_nigel(d, x, y, d.pos.z): return false
	for o in [Vector2(-HALF, -HALF), Vector2(HALF, -HALF), Vector2(-HALF, HALF), Vector2(HALF, HALF)]:
		var t = _cell_top(x + o.x, y + o.y)
		if t == null or t > 0.01 or x > 388.0:   # the cave mouth stays free
			return false
	if _npc_at(x, y, d.pos.z, d) != null:
		return false
	d.pos.x = x
	d.pos.y = y
	return true

func _update_npcs() -> void:
	dodge_since += 1
	slow = maxi(0, slow - 1)
	slow_k = (slow_k + 1) % SLOW_BY if slow > 0 else 0
	if down_t >= 0:                       # he lies there: they wait
		for d in foes:
			d.prev = d.pos
			_show_foe(d, d.f)
	elif slow_k == 0:
		_move_foes()
	else:
		for d in foes:
			_show_foe(d, d.f - 1.0 + (slow_k + 1.0) / SLOW_BY if d.f >= 1.0 else d.f)
	ready_left = maxi(0, ready_left - 1)
	_strike()
	_goes_off()
	_move_gusts()
	_fire_works()
	if ready_id >= 0 and ready_id != stroke_id:
		ready_left = 0
		ready_id = -1
	focus.tick(slow > 0, ready_left > 0 and ready_id < 0, skel, ARC_SHADER)
	_move_bags()
	_poison_works()
	_boots_heal()
	_heal_or_fall()

# ---- money bags ------------------------------------------------------------------------------------------------------
func _drop_bag(at: Vector3, worth: int, turn: float) -> void:
	if worth <= 0: return                  # loc_162D8: who has no gold leaves nothing (the statues of 321 365 385 left an empty bag)
	if bag_model == null:
		bag_model = _load_glb(assets_base.path_join("money_bag/MoneyBag.glb"))
		if bag_model == null:
			return
		bag_model.visible = false
		world.add_child(bag_model)
	var n := bag_model.duplicate() as Node3D
	n.visible = true
	world.add_child(n)
	bags.append({"node": n, "pos": at, "gold": worth, "f": 0.0, "taken": -1.0, "turn": turn + 0.4})
	_move_bags(false)

func _move_bags(step := true) -> void:
	for b in bags.duplicate():
		if step:
			b.f += 1.0
		var p: Vector3 = b.pos
		var n: Node3D = b.node
		var t: float = b.f
		if b.taken >= 0.0:            # picked up: up and away, smaller
			var k := clampf((t - b.taken) / 18.0, 0.0, 1.0)
			n.position = Vector3(p.x - ORIGIN.x, FLOOR + p.z + 30.0 * k, p.y - ORIGIN.y)
			n.scale = Vector3.ONE * maxf(0.01, 1.0 - k)
			if k >= 1.0:
				n.queue_free()
				bags.erase(b)
			continue
		var hop := 10.0 * maxf(0.0, sin(clampf(t / 22.0, 0.0, 1.0) * PI)) + 3.0 * maxf(0.0, sin(clampf((t - 22.0) / 12.0, 0.0, 1.0) * PI))
		n.position = Vector3(p.x - ORIGIN.x, FLOOR + p.z + hop, p.y - ORIGIN.y)
		n.scale = Vector3.ONE * (0.4 + 0.6 * smoothstep(0.0, 10.0, t))
		n.rotation.y = b.turn
		if t > 20.0 and absf(p.x - pos.x) < 14.0 and absf(p.y - pos.y) < 14.0 and pos.z < p.z + 20.0 and leaving == "":
			b.taken = t
			gold += b.gold
			_play("gold")
			_show_hearts()
			if testing:
				print("training: pass %d bag of %d gold taken, gold %d" % [pass_no, b.gold, gold])

func _move_foes() -> void:
	for d in foes:
		d.prev = d.pos
		if d.get("stop", false): continue
		if d.get("recoil_hold", 0) > 0:
			d.recoil_hold -= 1
			continue
		d.since += 1
		d.tired -= 1
		d.f += 1.0
		# A thrown object or a scripted move can replace the sword impulse.
		if d.get("recoil_left", 0) > 0 and not is_equal_approx(d.push.length(), RECOIL_SPEED):
			d.recoil_left = 0
		if d.get("recoil_left", 0) > 0:
			_slide(d, d.push)
			d.recoil_left -= 1
			if d.recoil_left == 0: d.push = Vector2.ZERO
		elif d.push.length() > 0.05:
			_slide(d, d.push * 0.22)
			d.push *= 0.78
		var to := Vector2(pos.x - d.pos.x, pos.y - d.pos.y)
		_move_foe(d, to)
		_show_foe(d, d.f if slow == 0 else maxf(0.0, d.f - 1.0 + 1.0 / SLOW_BY))

func _move_foe(d: Dictionary, to: Vector2) -> void:
		var flash := 0.18 * (1.0 - smoothstep(0.0, 6.0, d.since))
		Slime.tune(d.seen, "flash", flash)
		match d.act:
			"Stand":
				d.wait -= 1 if d.tired <= 0 else 0
				if d.wait <= 0:
					# Bubble1 (white) only wanders in the original, Bubble2 / 3 also jump at Nigel. Here all of them attack, the white ones less often.
					var near := to.length() < NOTICE and leaving == "" and walk_left == 0
					var busy := foes.filter(func(o): return o.act == "Jump").size()
					var chance := dice.randf()
					if near and to.length() < 112.0 and busy < ATTACKERS and chance < (0.25 if d.type == 60 else 0.52):
						d.dir = to.normalized()
						_act(d, "Jump")
					elif near and chance < 0.80:
						d.dir = to.normalized().rotated(dice.randf_range(-0.5, 0.5))      # closes in, not all on one line
						_act(d, "Walk")
					elif chance < 0.75:
						d.dir = Vector2.from_angle(dice.randi_range(0, 3) * PI / 2)
						_act(d, "Walk")
					else:
						_act(d, "Wobble")
			"Walk":
				d.face = lerp_angle(d.face, atan2(d.dir.x, d.dir.y), 0.18)
				d.f += 1.0                    # twice the speed of the study: 14 units in 44 passes
				_slide(d, d.dir * 7.0 / 22.0)
				if d.f >= 88 or (to.length() < 34.0 and d.dir.dot(to) > 0.0):      # close enough, it does not crawl into him
					_act(d, "Stand")
			"Wobble":
				if d.f >= 64: _act(d, "Stand")
			"Jump":
				# The study's crouch takes 13 passes, too short to answer (user 2026-12-22: Nigel shall dodge). Here WINDUP: it goes
				# down slowly and still turns to Nigel, for the last part its direction is settled.
				if d.f < WINDUP * 0.7:
					d.dir = to.normalized()
				d.face = lerp_angle(d.face, atan2(d.dir.x, d.dir.y), 0.25)
				var t := clampf((d.f - WINDUP) / 31.0, 0.0, 1.0)
				d.pos.z = 64.0 * t * (1.0 - t)
				if t > 0.0 and t < 1.0:
					_slide(d, d.dir * 1.35)
				if d.f >= 55 + WINDUP: _act(d, "Stand")
			"Hit":
				d.pos.z = maxf(0.0, d.pos.z - 3.0)
				if d.f >= 34: _act(d, "Stand")
			"Burst":
				d.pos.z = maxf(0.0, d.pos.z - 3.0)
				Slime.tune(d.seen, "fade", 1.0 - smoothstep(9.0, 13.0, d.f))
				if d.f == 9.0:
					_play("foe_die")
				if d.f == 12.0:
					_drop_bag(Vector3(d.pos.x, d.pos.y, 0.0), STATS[d.type].gold, d.face)
				if d.f >= 13:
					d.node.visible = false
				d.pop.position = Vector3(d.pos.x - ORIGIN.x, FLOOR + d.pos.z, d.pos.y - ORIGIN.y)
				d.pop.show_at(d.f - 9.0)
				if d.f >= AGAIN and _back_by_time(d) and Vector2(d.home.x - pos.x, d.home.y - pos.y).length() > 40.0 and _npc_at(d.home.x, d.home.y, 0.0, d) == null:
					d.pos = d.home
					d.prev = d.home
					_wake(d)
					d.act = "Born"
			"Born":
				if d.f >= 30: _act(d, "Stand")

# a beaten enemy comes back after a while on his own: on the training ground yes; route.gd (all rooms of the game) no, there only when Nigel has left the room (user 2026-12-31)
func _back_by_time(_d: Dictionary) -> bool: return true

func _show_foe(d: Dictionary, now: float) -> void:
	var show: String = "Stand" if d.act == "Born" else d.act
	var f: float = minf(now, 12.0) if show == "Burst" else fposmod(now, LENGTH[show]) if show in ["Stand", "Walk"] else minf(now, LENGTH[show])
	if show == "Jump":
		f = now * 13.0 / WINDUP if now < WINDUP else minf(now - WINDUP + 13.0, 68.0)
	d.ap.play(show)
	d.ap.seek(f / 60.0, true)
	Slime.follow(d.seen)

func _place_npc(d: Dictionary, _dt: float) -> void:
	pass                                  # slimes are drawn in _process below, popped ones are no longer in `npcs`

func _process(dt: float) -> void:
	shake_t += dt
	super(dt)
	for d in foes:
		_fade_white(d, dt)
		var part := Engine.get_physics_interpolation_fraction() if frozen == 0 or only_two and slow == 0 and not d.get("stop", false) else 1.0
		var p: Vector3 = d.prev.lerp(d.pos, part if slow == 0 else (slow_k + part) / SLOW_BY)      # one slow step is spread over its passes
		d.node.position = Vector3(p.x - ORIGIN.x, p.z + FLOOR, p.y - ORIGIN.y)
		if frozen > 0 and d.get("stop", false):   # it trembles under the blow while everything stands
			d.node.position += Vector3(cos(d.face), 0, -sin(d.face)) * (0.8 if frozen % 2 else -0.8)
		d.node.rotation.y = d.face
		_draw_foe(d, p)

func _draw_foe(d: Dictionary, p: Vector3) -> void:
		Slime.ground(d.node, p.z, 1.0 - smoothstep(4.0, 13.0, d.f) if d.act == "Burst" else 1.0)
		d.node.scale = Vector3.ONE * (smoothstep(0.0, 26.0, d.f) * 0.98 + 0.02 if d.act == "Born" else 1.0)

# ---- fighting ----------------------------------------------------------------------------------------------------------
func _parried(_d: Dictionary) -> bool: return false      # route.gd: knights

# ---- poison (AddStatusEffect $01776C, ProcessPlayerStatus $016602): a heart at the first step and then every 128 passes in which he walks, eight times; Detox Grass or a priest takes it away -----
const POISON_STEP := 170              # passes of walking (128 there)
func _poisoned() -> void:
	if journey.get("ring", "") == "mars_stone": return      # worn, the ring of 483 keeps poison away, as in AddStatusEffect
	journey.poison = {"left": 8, "n": 0}
	_play("poison")
	_blow(4, 0.05, 0.4, 0.5, 0.2)
	if testing: print("training: pass %d poisoned" % pass_no)

func _poison_works() -> void:
	if not journey.has("poison") or leaving != "" or talk_mode != "" or walk_left > 0 or health <= 0 or Vector2(pos.x - prev_pos.x, pos.y - prev_pos.y).length() < 0.3: return
	if int(journey.poison.n) % POISON_STEP == 0:
		health = maxi(0, health - 256)
		journey.poison.left = int(journey.poison.left) - 1
		_play("poison")
		if hud: hud.flash = 1.0
		_show_hearts()
		if testing: print("training: pass %d poison, hearts %.2f, %d to come" % [pass_no, health / 256.0, journey.poison.left])
	journey.poison.n = int(journey.poison.n) + 1
	if int(journey.poison.left) <= 0: journey.erase("poison")

# The Healing Boots (Quake's treasure, room 288): a heart every 256 passes he walks (combat.asm, g_StepCounter; not while he is poisoned); here he walks slower, so 341.  Only while he wears them (menu, page Equip, row Boots: journey.boots)
# The Fireproof Boots (cave of Massan, room 807): as HandleLava $006446, floor $29 does nothing to him while he wears them.  All floors of lava one can step on: 251 263 264 (areas/mine.gd), 522 (areas/destel.gd)
func _lava_proof() -> bool: return journey.get("boots", "") == "fireproof_boots"

var heal_n := 0
func _boots_heal() -> void:
	if journey.get("boots", "") != "healing_boots" or journey.has("poison") or leaving != "" or talk_mode != "" or walk_left > 0 or health <= 0 or not grounded or Vector2(pos.x - prev_pos.x, pos.y - prev_pos.y).length() < 0.3: return
	heal_n += 1
	if heal_n < 341: return
	heal_n = 0
	var v := _hud_values()
	if v[0] < v[1]:
		_set_life(minf(v[1], v[0] + 1.0))
		_play("heal")
		if testing: print("training: pass %d the boots heal, hearts %.2f" % [pass_no, health / 256.0])

# ---- the Magic Sword (gift of Kado, room 477; user 2026-12-26) -----------------------------------------------------------------
# As the original: the charge grows by $20 in every pass up to $3200 (IncrementSwordCharge $017858: 400 passes), every stroke takes all of it; a stroke with the full charge does x $1C0 / $100 of
# the damage (MagicSwordBoost $0165C8) and the enemy burns.  While the Golden Statue works (600 passes, ItemUseGoldenStatue) nothing is taken.
const Fire := preload("res://fire.gd")
const CHARGED := 12800
const KINDS_OF_SWORD := {"magic_sword": ["fire", 1.75], "thunder_sword": ["bolt", 2.0], "ice_sword": ["ice", 1.5], "gaia_sword": ["gaia", 1.25]}      # MagicSwordBoost $0165C8 by the number of the sword: $1C0 $180 $200 $140
const ESCAPE_FILLS := 6400            # a narrow escape: half of the charge = 200 passes of waiting
const BURNS := 52
var blaze: Node3D
var fire_id := -1                     # the stroke that carries the charge
var fire_dress := ""
func _magic_sword() -> bool: return KINDS_OF_SWORD.has(journey.get("sword", ""))      # a sword that takes a charge
func _charge() -> int: return int(journey.get("charge", 0))

func _swing_begins() -> void:
	if not _magic_sword(): return
	if _charge() >= CHARGED: fire_id = stroke_id
	if int(journey.get("golden", 0)) <= 0: journey.charge = 0

func _fire_works() -> void:
	var on := _magic_sword()
	if blaze == null:
		if not on: return
		blaze = Fire.new()
		world.add_child(blaze)
	if fire_dress != journey.get("sword", "") + worn:
		fire_dress = journey.get("sword", "") + worn
		if on: blaze.be(KINDS_OF_SWORD[journey.sword][0])
		blaze.dress(hero, on)
	var cutting := _swinging() or stab_f >= 0.0
	var swings: bool = stab_f >= 6.0 and stab_f < 18.0 or cut != "" and clank_f < 0 and stab_f < 0.0 and cut_f > CUTS[cut]["arc"].x - 1.0 and cut_f < CUTS[cut]["arc"].y      # the blade is on its way, not on the way out of the scabbard
	if on and talk_mode == "" and not cutting:
		if int(journey.get("golden", 0)) > 0:
			journey.golden = int(journey.golden) - 1
			journey.charge = CHARGED
		else: journey.charge = mini(CHARGED, _charge() + {"venus_stone": 96, "saturn_stone": 64}.get(journey.get("ring", ""), 32))      # IncrementSwordCharge $017858
	var great := on and cutting and fire_id == stroke_id
	blaze.tick(skel, on and hero != null and hero.visible, on and _charge() >= CHARGED, swings or sword != "" and not cutting, swings and not sword_away, great)
	for d in foes:
		if int(d.get("burn", 0)) <= 0: continue
		d.burn = int(d.burn) - 1
		d.fire_at = world.to_global(Vector3(d.pos.x - ORIGIN.x, FLOOR + d.pos.z, d.pos.y - ORIGIN.y))
		if d.act in ["Fall", "Burst"] and int(d.burn) > 30: d.f = minf(d.f, 1.0)      # he burns first, then nothing is left of him but the cloud
	blaze.step()

# ---- what a charged blade does besides its blow (HandleAttack $015C1C, in pass 11 of the stroke, on the ground and in the air; only while an enemy is in the room that can be struck) ----
# Gaia Sword: every enemy of the room is struck, wherever he stands, and stones fall (gaia.gd); the Statue of Gaia does the same.  Ice Sword: a whirlwind flies ahead and strikes the first one it meets.
const Gaia := preload("res://gaia.gd")
const Gust := preload("res://gust.gd")
const GOES_OFF := 11.0
const GUST_PACE := 3.0                  # 4 a picture there, times 3 / 4 as everything here (acts.gd TEMPO)
const GUST_LONG := 48                   # passes: from him to 160 ahead, as far as there
const GUST_UP := 16.0                   # so high over his feet: it flies over what is lower, who jumps sends it higher
const GUST_TALL := 16.0
var rocks: Node3D
var gusts: Array = []                   # {node, pos, way, n, stroke, room, met}
var magic_id := -1

func _hostile() -> Array: return foes.filter(func(d): return not _down(d) and not d.get("calm", false) and not d.get("waits", false))      # sub_16076
func _rocks_fall() -> bool: return live_gaia and is_instance_valid(rocks) and rocks.falls()

func _goes_off() -> void:
	if fire_id != stroke_id or magic_id == stroke_id or stroke_cut == "" or stroke_f < GOES_OFF or not _magic_sword(): return
	magic_id = stroke_id
	var kind: String = KINDS_OF_SWORD[journey.sword][0]
	if not kind in ["gaia", "ice"] or _hostile().is_empty(): return
	if kind == "ice": _send_gust()
	elif not _rocks_fall(): _gaia_strikes(true)      # as in the classic game: no second quake while the stones fall

func _gaia() -> bool:                    # place.gd: the Statue of Gaia; false = it is not used up
	if _rocks_fall() or _hostile().is_empty(): return false
	_gaia_strikes(false)
	return true

func _gaia_strikes(by_sword: bool) -> void:
	var n := 0
	for d in _hostile():
		if _parried(d) or by_sword and d.struck == stroke_id: continue      # the blade had him already
		if by_sword: d.struck = stroke_id
		_magic_blow(d, KINDS_OF_SWORD.gaia_sword[1], -Vector2(sin(d.face), cos(d.face)), "gaia")
		n += 1
	print("training: pass %d Gaia strikes %d enemies, %s" % [pass_no, n, "live" if live_gaia else "everything stands"])
	_stones_fall()

func _stones_fall() -> void:
	_play("rumble")
	shake = 0.09
	shake_t = 0.0
	if feel.rumble and not testing: Input.start_joy_vibration(Pad.now(), 0.7, 0.5, 0.6)
	if is_instance_valid(rocks): rocks.queue_free()
	rocks = Gaia.new()
	world.add_child(rocks)
	rocks.start(self, live_gaia, 60 + pass_no if testing else dice.randi())

func _rock_ground(x: float, y: float) -> Variant:      # where a stone lands (route.gd: on the drawn land)
	var c = _floor_of(Vector2i(floori(x / 16.0), floori(y / 16.0)))
	return null if c == null else c[0]

# A blow without the blade: damage, reaction and looks as in _strike.
func _magic_blow(d: Dictionary, times: float, away: Vector2, kind: String) -> void:
	d.health -= roundi(_stroke_power(d) * times)
	d.since = 0
	var regular: bool = d.get("boss", "") == "" and d.type not in [112, 167]
	d.recoil_left = 0
	d.push = Vector2.ZERO if regular else away * 7.0
	d.face = atan2(-away.x, -away.y)
	_play("foe_hit")
	if testing: print("training: pass %d %s strikes type %d at (%.1f, %.1f), health left %d" % [pass_no, kind, d.type, d.pos.x / 16.0, d.pos.y / 16.0, d.health])
	if d.health <= 0: _fell(d)
	else:
		if regular:
			d.push = away * RECOIL_SPEED
			d.recoil_left = RECOIL_STEPS
		d.reels = regular and _direct() and d.type != 133
		_act(d, "Hit")
		if d.push == Vector2.ZERO or d.act != "Hit": d.recoil_left = 0
	if not feel.hit: return
	d.recoil_hold = 2
	_struck_look(d)
	_turn_white(d)
	if blaze != null and blaze.kind == kind:
		d.burn = BURNS
		d.fire_at = world.to_global(Vector3(d.pos.x - ORIGIN.x, FLOOR + d.pos.z, d.pos.y - ORIGIN.y))
		blaze.strike(d, d.get("node"), d.fire_at, Vector3(away.x, 0, away.y), 11.0 * world.global_basis.get_scale().y, clampf(float(d.get("height", 30.0)), 26.0, 60.0) * world.global_basis.get_scale().y, BURNS)

func _send_gust() -> void:
	var way := _gust_aim(Vector2(sin(facing), cos(facing)))
	var n := Gust.new()
	world.add_child(n)
	gusts.append({"node": n, "pos": Vector3(pos.x + way.x * 16.0, pos.y + way.y * 16.0, pos.z + GUST_UP), "way": way, "n": 0, "stroke": stroke_id, "room": get("number"), "met": ""})
	_show_gust(gusts[-1])
	if blaze != null:
		blaze.whoosh.pitch_scale = 0.8
		blaze.whoosh.play()
	if testing: print("training: pass %d the whirlwind goes off at (%.1f, %.1f, %.0f)" % [pass_no, pos.x / 16.0, pos.y / 16.0, pos.z + GUST_UP])

# The original knows four directions, he turns freely here: one he looks at almost exactly is met (the statues on their islands stand 130 away).
func _gust_aim(way: Vector2) -> Vector2:
	var best := deg_to_rad(16.0)
	var to := way
	for d in _hostile():
		var v := Vector2(d.pos.x - pos.x, d.pos.y - pos.y)
		if v.length() < 24.0 or v.length() > 168.0 or not _gust_high(d, pos.z + GUST_UP): continue
		var off := absf(way.angle_to(v))
		if off >= best: continue
		best = off
		to = v.normalized()
	return to

# The balls beside the statues of 321 365 385 are as high as it flies: only who jumps gets it over them.  8 to spare above (it is drawn down to 12 below its box): every stroke of a jump meets the statue, there it was a matter of two passes.
func _gust_high(d: Dictionary, z: float) -> bool: return z < d.pos.z + d.get("height", 30.0) + 8.0 and z + GUST_TALL > d.pos.z
func _gust_stops(p: Vector3) -> bool:    # ground that is higher, nothing at all, people (acts.gd: things)
	for o in [Vector2(-6, -6), Vector2(6, -6), Vector2(-6, 6), Vector2(6, 6)]:
		var c = _floor_of(Vector2i(floori((p.x + o.x) / 16.0), floori((p.y + o.y) / 16.0)))
		if c == null or c[0] > p.z + 0.01: return true
	for d in npcs:
		if d in foes or not d.has("height") or not d.has("pos"): continue
		if absf(p.x - d.pos.x) < 14.0 and absf(p.y - d.pos.y) < 14.0 and p.z < d.pos.z + d.height and p.z + GUST_TALL > d.pos.z: return true
	return super(p)

func _move_gusts() -> void:              # one pass
	for q in gusts.duplicate():
		if q.met == "":
			q.n += 1
			q.pos += Vector3(q.way.x, q.way.y, 0.0) * GUST_PACE
			if q.room != get("number"): q.met = "border"
			elif q.n >= GUST_LONG: q.met = "end"
			else: _gust_meets(q)
			if q.met != "":
				q.node.ends = 0.0
				if testing: print("training: pass %d the whirlwind is over: %s at (%.1f, %.1f, %.0f)" % [pass_no, q.met, q.pos.x / 16.0, q.pos.y / 16.0, q.pos.z])
		if q.room == get("number"): _show_gust(q)
		if not q.node.step():
			q.node.queue_free()
			gusts.erase(q)

func _gust_meets(q: Dictionary) -> void:
	for d in _hostile():
		if d.struck == q.stroke or not _gust_high(d, q.pos.z): continue      # the blade had him: it goes on through him
		var reach := 7.0 + maxf(_target_half(d.type), 7.0)
		if absf(d.pos.x - q.pos.x) >= reach or absf(d.pos.y - q.pos.y) >= reach: continue
		q.met = "type %d" % d.type
		d.struck = q.stroke
		if _parried(d): _play("clang")
		else: _magic_blow(d, KINDS_OF_SWORD.ice_sword[1], q.way, "ice")
		return
	if _gust_stops(q.pos): q.met = "in the way"

func _show_gust(q: Dictionary) -> void:
	q.node.position = Vector3(q.pos.x - ORIGIN.x, FLOOR + q.pos.z - 12.0, q.pos.y - ORIGIN.y)
	if blaze == null or q.met != "": return
	var s := world.global_basis.get_scale().y
	for i in 2: blaze._add(q.node.global_position + (blaze._ball() * Vector3(8, 0, 8) + Vector3.UP * blaze.chance.randf_range(2.0, 32.0)) * s, (blaze._ball() * 0.5 - Vector3(q.way.x, 0.2, q.way.y) * 0.5) * s, blaze.chance.randf_range(14, 30), blaze.chance.randf_range(0.8, 1.6) * s, 1.0, 0.002 * s, "ice")

func _tint_arc(mi: MeshInstance3D) -> void:
	preload("res://wardrobe.gd").tint_stroke(mi, journey.get("sword", ""), fire_id == stroke_id)

# Inclusive horizontal bounds in the attacker's frame. Allow for rounding when turning.
static func _inside_strike(to: Vector2, ahead: Vector2, back: float, front: float, side: float, half_width: float) -> bool:
	var along := to.dot(ahead)
	var margin := half_width + 0.0001
	return along >= back - margin and along <= front + margin and absf(to.cross(ahead)) <= side + margin

# Distance from centre to last occupied unit, independent of the visible model.
static func _target_half(kind: int) -> float:
	match kind:
		32, 33, 34: return 5.0
		29, 30, 31, 57, 58, 59, 157, 170: return 9.0
		143, 144, 145, 160, 165, 167, 171: return 11.0
		162: return 15.0
		_: return HALF

# A foe who stands nearer than the wall is struck, not the wall (massan.gd _clank).
func _blade_meets() -> float:
	var far := super()
	if far == INF: return far
	var ahead := Vector2(sin(facing), cos(facing))
	var s: Dictionary = STROKES["Slash"]
	for d in foes:
		if _down(d) or pos.z >= d.pos.z + d.get("height", 30.0) or pos.z + 31.0 < d.pos.z: continue
		var to := Vector2(d.pos.x - pos.x, d.pos.y - pos.y)
		var half := _target_half(d.type)
		if to.dot(ahead) - half < far - 4.0 and _inside_strike(to, ahead, s.back, s.front, s.side, half): return INF
	return far

func _clank_sparks() -> void:          # where the drawn blade goes into the wall, a little before it
	if not feel.hit or impact == null or skel == null: return
	var b: Transform3D = world.global_transform.affine_inverse() * skel.global_transform * skel.get_bone_global_pose(skel.find_bone("Blade"))
	var at := b * Vector3(0, Fire.LONG, 0)
	if clank_at != Vector2.INF:          # something beside him: in a narrow row that of the two the blade is at
		var here := Vector2(pos.x, pos.y)
		var ahead := Vector2(sin(facing), cos(facing))
		var other := here + 2.0 * (clank_at - here).dot(ahead) * ahead - (clank_at - here)
		var tip := Vector2(at.x + ORIGIN.x, at.z + ORIGIN.y)
		var from := other if _blade_stops(other) and tip.distance_to(other) < tip.distance_to(clank_at) else clank_at
		at = Vector3(from.x - ORIGIN.x, at.y, from.y - ORIGIN.y)
	for i in range(3, int(Fire.LONG) + 1):
		var p := b * Vector3(0, i, 0)
		var m := Vector2(p.x + ORIGIN.x, p.z + ORIGIN.y)
		if not _blade_stops(m) and _floor_of(Vector2i(floori(m.x / 16.0), floori(m.y / 16.0))) != null: continue
		at = p
		break
	var back := Vector3(-sin(facing), 0, -cos(facing))
	impact.burst(at + back * 1.5, back, 0.8, true)
	_blow(0, 0.018, 0.2, 0.3, 0.06)

func _strike() -> void:
	var now := "Stab" if stab_f >= 0.0 else "Slash" if _swinging() else ""
	var f := stab_f if now == "Stab" else float(swing_tick)
	if now != stroke_cut or f < stroke_f:
		stroke_id += 1
		if now != "": _swing_begins()
		if now == "Slash" and grounded and not direct_cut: _aim()
	stroke_cut = now
	stroke_f = f
	if now == "":
		return
	var s: Dictionary = STROKES[now]
	if f < s.at or f >= s.end:
		return
	var ahead := Vector2(sin(facing), cos(facing))
	var hits := 0
	var fallen := 0
	var twice := not _direct() and ready_left > 0 and ready_id in [-1, stroke_id]
	for d in foes:
		if _down(d) or d.struck == stroke_id:
			continue
		var to := Vector2(d.pos.x - pos.x, d.pos.y - pos.y)
		var width := _target_half(d.type) if now == "Slash" else 0.0  # Stab already uses centre distances
		if not _inside_strike(to, ahead, s.back, s.front, s.side, width):
			continue
		# HandleAttack checks vertical overlap. The sword can pass over a low foe.
		if pos.z >= d.pos.z + d.get("height", 30.0) or pos.z + 31.0 < d.pos.z:
			continue
		d.struck = stroke_id
		if _parried(d):
			_play("clang")
			hits += 1
			var back := to.normalized() if to.length() > 1.0 else ahead
			impact.burst(Vector3(d.pos.x - back.x * 9.0 - ORIGIN.x, FLOOR + d.pos.z + 20.0, d.pos.y - back.y * 9.0 - ORIGIN.y), Vector3(-back.x, 0, -back.y), 1.3)
			if testing: print("training: pass %d %s parried by type %d" % [pass_no, now, d.type])
			continue
		var burning := fire_id == stroke_id and _magic_sword()
		d.health -= roundi(_stroke_power(d) * (KINDS_OF_SWORD[journey.sword][1] if burning else 1.0) * (2.0 if twice else 1.0))
		d.since = 0
		var away := to.normalized() if to.length() > 1.0 else ahead
		hits += 1
		# Keep scripted boss reactions separate. A killing blow starts the
		# death animation directly, without a second trip across the floor.
		var regular: bool = d.get("boss", "") == "" and d.type not in [112, 167]  # Duke, Quake
		d.recoil_left = 0
		d.push = Vector2.ZERO if regular else away * (16.0 if now == "Stab" else 7.0)
		d.face = atan2(-away.x, -away.y)      # the clips Hit and Burst take the blow from the front
		_play("foe_hit")
		if testing:
			print("training: pass %d %s hits type %d%s, health left %d" % [pass_no, now, d.type, (" twice" if twice else "") + (" burning" if burning else ""), d.health])
		if d.health <= 0:
			_fell(d)
			fallen += 1
		else:
			if regular:
				d.push = ahead * RECOIL_SPEED
				d.recoil_left = RECOIL_STEPS
			d.reels = regular and _direct() and d.type != 133      # Zak staggers in his own time (out_destel.gd)
			_act(d, "Hit")
			if d.push == Vector2.ZERO or d.act != "Hit": d.recoil_left = 0
		if feel.hit:                      # seen during the freeze: struck shape, flash, sparks
			if now == "Stab":
				d.stop = true
				only_two = true
			else:
				d.recoil_hold = 2      # the victim pauses, the sword and jump clocks keep running
			_struck_look(d)
			_turn_white(d)
			if burning:
				d.burn = BURNS
				d.fire_at = world.to_global(Vector3(d.pos.x - ORIGIN.x, FLOOR + d.pos.z, d.pos.y - ORIGIN.y))
				blaze.strike(d, d.get("node"), d.fire_at, Vector3(away.x, 0, away.y), 11.0 * world.global_basis.get_scale().y, clampf(float(d.get("height", 30.0)), 26.0, 60.0) * world.global_basis.get_scale().y, BURNS)
			impact.burst(Vector3(d.pos.x - away.x * 7.0 - ORIGIN.x, FLOOR + d.pos.z + 8.0, d.pos.y - away.y * 7.0 - ORIGIN.y), Vector3(away.x, 0, away.y), 1.2 * (1.35 if twice else 1.0))
	if hits > 0:
		if twice:
			ready_id = stroke_id
		_blow(6 if now == "Stab" else 0, 0.065 if fallen > 0 else 0.035, 0.4, 0.55, 0.10)

func _physics_process(dt: float) -> void:
	impact.tick()
	if frozen > 0 and blaze: blaze.step()
	if frozen > 0:
		frozen -= 1
		prev_pos = pos                    # nothing glides on between two passes
		for d in foes:
			if slow == 0:
				d.prev = d.pos
		if not testing and feel.early:    # a tap during the freeze is not lost
			var b := _buttons()
			_note(b[0], b[1])
		if only_two and slow == 0 and down_t < 0: _move_foes()
		if testing and OS.get_environment("LANDSTALKER_GODOT_STOPS") != "": print("stop: %d left, %s" % [frozen, " ".join(foes.map(func(d): return "%s%s %.1f (%.1f %.1f)" % ["*" if d.get("stop", false) else "", d.act, d.f, d.pos.x, d.pos.y]))])      # test aid: who stands in the stop of a blow, who goes on
		if frozen == 0: _stop_over()
		return
	super(dt)

func _stop_over() -> void:
	only_two = false
	for d in foes: d.stop = false

# The white shape of a struck enemy: a thin layer over its own materials (material_overlay), so it is the same for every model.  Slimes sway in a shader of their own, they turn white there.
const WHITE_CODE := """
shader_type spatial;
render_mode unshaded, blend_mix, cull_back, depth_draw_never, shadows_disabled, fog_disabled;
uniform float flash_amount = 0.0;
void fragment() {
	ALBEDO = vec3(1.0);
	ALPHA = flash_amount;
}
"""
static var white_shader: Shader
func _turn_white(d: Dictionary) -> void:
	if d.get("node") == null: return
	d.white = 1.0
	if d.get("seen") is MeshInstance3D: return
	if not d.has("white_mat"):
		if white_shader == null:
			white_shader = Shader.new()
			white_shader.code = WHITE_CODE
		d.white_mat = ShaderMaterial.new()
		d.white_mat.shader = white_shader
	d.white_on = d.node.find_children("*", "MeshInstance3D", true, false)
	for m in d.white_on: m.material_overlay = d.white_mat
	d.white_mat.set_shader_parameter("flash_amount", WHITE_AT)

func _fade_white(d: Dictionary, dt: float) -> void:
	if d.get("white", 0.0) <= 0.0: return
	if not d.get("stop", false): d.white = maxf(0.0, d.white - dt / WHITE)
	if d.get("seen") is MeshInstance3D:
		Slime.tune(d.seen, "flash", 0.85 * d.white)
		return
	d.white_mat.set_shader_parameter("flash_amount", WHITE_AT * d.white)
	if d.white <= 0.0:
		for m in d.white_on: if is_instance_valid(m): m.material_overlay = null

func _fell(d: Dictionary) -> void:
	_act(d, "Burst")
	npcs.erase(d)

func _struck_look(d: Dictionary) -> void:
	d.ap.play("Hit")
	d.ap.seek(3.0 / 60.0, true)
	Slime.follow(d.seen)
	Slime.tune(d.seen, "flash", 0.30)

func _blow(passes: int, kick: float, weak: float, strong: float, time: float) -> void:
	if feel.hit:
		frozen = maxi(frozen, passes)
		if feel.shake:
			shake = kick
			shake_t = 0.0
			if feel.rumble and not testing:
				Input.start_joy_vibration(Pad.now(), weak, strong, time)

func _update_camera() -> void:
	super()
	var k := shake * exp(-shake_t * 11.0)
	cam.h_offset = k * sin(shake_t * 61.0 + 0.9) if k > 0.001 else 0.0
	cam.v_offset = k * 0.8 * sin(shake_t * 47.0 + 1.6) if k > 0.001 else 0.0

func _aim() -> void:
	# a stroke turns Nigel towards the nearest slime roughly ahead of him (up to 50 degrees)
	if not lock.is_empty():
		return                            # lock.gd keeps him turned to that one
	var d := _aimed()
	if not d.is_empty():
		facing = atan2(_flat(d).x, _flat(d).y)

func _aimed(reach := 56.0) -> Dictionary:
	var best := reach
	var who := {}
	for d in foes:
		var to := Vector2(d.pos.x - pos.x, d.pos.y - pos.y)
		if _down(d) or to.length() >= best or absf(angle_difference(facing, atan2(to.x, to.y))) > deg_to_rad(50.0):
			continue
		best = to.length()
		who = d
	return who

# As long as he blinks after a hit (63 passes) he walks THROUGH whatever is hostile, as in the original: HandleDirectionalControl asks sub_3058 instead of CollisionDetect while the counter $FF1142 runs, and that one leaves out
# everything with the sign of an enemy.  Here they stood in his way all the time and had him in a corner (user 2027-01-01: 'die Iframes sind generell noch nicht beruecksichtigt')
func _passes(d: Dictionary) -> bool:
	return safe > 0 and down_t < 0 and (d.get("kind", "") in ["foe", "orc", "slime"] or d.get("kind", "") == "thing" and d.get("foe", false)) and not d.get("calm", false)

# The floor itself hurts him (lava): he stays where he is and can go on, every 64 passes the next blow; who walks is thrown back by two cells against his own steps (RAM trace of 263, 2027-01-01)
func _floor_hurts(power: int) -> void:
	var step := vel
	if not _hurt({"pos": pos, "type": -16, "kind": "thing", "stats": [0, power, 0]}): return
	hurt_push = Vector2.ZERO
	if health > 0 and step.length() > 0.3:
		recoil_step = -step.normalized() * RECOIL_SPEED
		recoil_left = RECOIL_STEPS - 2
		vel = Vector2.ZERO
		step_len = 0.0

func _hurt(d: Dictionary) -> bool:
	if safe > 0 or leaving != "" or walk_left > 0 or _untouchable() or frozen > 0 and only_two:      # while he stands in the stop of his own blow nobody else gets him
		return false
	var power := _power(d)
	health = maxi(0, health - roundi((power + dice.randi_range(0, 95) * power / 256) * _armour_share()))
	if journey.has("paralysed"):             # sub_16420: a blow may wake him, the third one does
		var k := mini(2, int(journey.paralysed.blows))
		journey.paralysed.blows = k + 1
		if dice.randi_range(0, 2 - k) == 0: journey.erase("paralysed")
	safe = SAFE
	hurt_f = 0.0
	var away := Vector2(pos.x - d.pos.x, pos.y - d.pos.y).normalized()
	if d.get("kind", "") == "thing" or not rail.is_empty():
		# on a ball of spikes that lies still he is not thrown off: in the original he stands there, flinches once a second and can jump on (229: over the ball on the yellow platform to the chests, RAM trace 2027-01-01)
		hurt_push = Vector2.ZERO if int(d.get("type", 0)) in [19, 20, 73, 74] and pos.z >= d.pos.z + d.tall - 1.5 and float(d.get("speed", 1.0)) <= 0.0 else away * 16.0
	elif health > 0:
		if away == Vector2.ZERO: away = -Vector2(sin(facing), cos(facing))
		recoil_step = away * RECOIL_SPEED
		recoil_left = RECOIL_STEPS + 2
		hurt_push = Vector2.ZERO
		vel = Vector2.ZERO
		step_len = 0.0
		flip_f = -1.0
		evade_f = -1.0
		stab_f = -1.0
		facing = atan2(-away.x, -away.y)
	_play("hurt")
	if feel.hit and d.has("since"):
		d.stop = true
		only_two = true
	_blow(4, 0.09, 0.6, 0.8, 0.22)
	_show_hearts()
	if testing:
		print("training: pass %d Nigel hit by type %d, hearts %.2f" % [pass_no, d.type, health / 256.0])
	return true

# ---- the last heart is gone (LoadPlayerSpecialAnimation $010ACE, OnFaint): he falls and lies there, everything stands still; with an EkeEke in the bag Friday comes out of the pack, does her magic, he has half of
# his most hearts again (at least ten) and gets up.  Until 2026-12-27 the hearts were simply full again with the sound of a chest (user).  Without an EkeEke: game over, back to the save slots.
const LIES_FOR := 95                          # passes until she comes
const DARK_AT := 150                       # and until it gets dark when nobody comes (as there)
const FADES_OUT := 80
const BLACK := 180
var game_over := false
var down_t := -1
var her_t0 := -1                          # pass in which her magic began
func _goes_down() -> void:
	down_t = 0
	her_t0 = -1
	hurt_f = -1.0
	hurt_push = Vector2.ZERO
	recoil_left = 0
	vel = Vector2.ZERO
	cut = ""
	held = true
	lying = "Death"
	_play("die" if sfx.has("die") else "fall")
	if testing: print("training: pass %d Nigel falls, %d EkeEke" % [pass_no, int(journey.get("bag", {}).get("ekeeke", 0))])

func _lies() -> void:                      # one pass
	if down_t < 0 or leaving != "": return
	down_t += 1
	safe = maxi(safe, 2)                  # nobody strikes him meanwhile
	still_n = 0                           # no scene that got stuck (acts.gd _watch_scene)
	var ekes := int(journey.get("bag", {}).get("ekeeke", 0))
	if her_t0 < 0 and ekes <= 0:
		if down_t < DARK_AT or game_over: return
		dark = minf(1.0, float(down_t - DARK_AT) / FADES_OUT + 1.0 / FADE)      # place.gd takes 1 / FADE of it away in every pass
		if down_t < DARK_AT + FADES_OUT + BLACK: return
		game_over = true                       # GameOver $0004DC: the picture and the music die away, three seconds black, then the save slots; what was not saved is lost (user 2026-12-27: 'game over')
		if testing: print("training: pass %d game over, slot %d" % [pass_no, preload("res://saves.gd").current(get_tree())])
		get_tree().change_scene_to_file.call_deferred("res://slots.tscn")
		return
	if down_t == LIES_FOR and flyer != null and not without_her and fly_mode == "": _call_friday()
	if her_t0 < 0:
		if down_t < LIES_FOR or flyer != null and not without_her and fly_mode != "hover" and down_t < LIES_FOR + 200: return
		her_t0 = down_t
		_heal_magic(Vector3(pos.x, pos.y, pos.z + 6.0))
		journey.bag.ekeeke = ekes - 1
		return
	if down_t == her_t0 + 70:
		health = roundi(minf(_max_hearts(), maxf(_max_hearts() / 2.0, 10.0)) * 256)      # EkeEkeHealthRecover $0086FA
		_play("heal")
		_show_hearts()
	if down_t == her_t0 + 100: lying = ""
	if down_t < her_t0 + int(MAGIC_LONG): return
	if testing: print("training: pass %d Friday has healed him, hearts %.2f, %d EkeEke left" % [pass_no, health / 256.0, int(journey.bag.ekeeke)])
	down_t = -1
	held = false
	safe = SAFE
	if fly_mode == "hover": _call_friday()      # home into the pack

func _heal_or_fall() -> void:
	_lies()
	safe = maxi(0, safe - 1)
	if hero:
		hero.visible = safe == 0 or (safe / 4) % 2 == 0 or safe > SAFE - RECOIL_STEPS or down_t >= 0      # blinks as soon as he is no longer thrown back, 47 of the 63 passes (ProcessPlayerDamage $016420: from $11 to $3F; until 2027-01-02 only after the clip Hit, 28 passes)
	if hurt_push.length() > 0.1:
		var v := hurt_push * 0.2
		hurt_push *= 0.8
		if _ground_at(pos.x + v.x, pos.y, pos.z, true) != null and _npc_at(pos.x + v.x, pos.y, pos.z, {}) == null: pos.x += v.x
		if _ground_at(pos.x, pos.y + v.y, pos.z, true) != null and _npc_at(pos.x, pos.y + v.y, pos.z, {}) == null: pos.y += v.y
	if health <= 0 and leaving == "" and down_t < 0: _goes_down()
	if leaving == "":
		_exits()

func _exits() -> void:
		var inside := CAVE.has_point(Vector2(pos.x, pos.y))
		if not inside and pos.x < 404.0 and pos.x > 70.0:
			armed = true
		elif inside and armed:
			_leave("res://village.tscn", Vector2(1, 0))
		elif pos.x < 46.0 and armed:
			_leave("res://orcs.tscn", Vector2(-1, 0))

# Nigel's clip Hit over whatever he is doing
func _setup_hurt() -> void:
	if not hero_ap.has_animation("Hit"):
		return
	var a := hero_ap.get_animation("Hit")
	for t in a.get_track_count():
		var b := skel.find_bone(a.track_get_path(t).get_concatenated_subnames())
		if b >= 0 and skel.get_bone_name(b) != "Blade" and not skel.get_bone_name(b).begins_with("Friday") and a.track_get_type(t) in [Animation.TYPE_POSITION_3D, Animation.TYPE_ROTATION_3D]:
			hurt_tracks.append([t, a.track_get_type(t), b])

func _pose_hero() -> void:
	super()
	if hurt_f < 0.0:
		return
	hurt_f += 1.0
	if hurt_f > 34.0 or cut != "":
		hurt_f = -1.0
		return
	var w := smoothstep(0.0, 3.0, hurt_f) * (1.0 - smoothstep(22.0, 34.0, hurt_f))
	var a := hero_ap.get_animation("Hit")
	for e in hurt_tracks:
		if e[1] == Animation.TYPE_ROTATION_3D:
			skel.set_bone_pose_rotation(e[2], skel.get_bone_pose_rotation(e[2]).slerp(a.rotation_track_interpolate(e[0], hurt_f / 60.0), w))
		else:
			skel.set_bone_pose_position(e[2], skel.get_bone_pose_position(e[2]).lerp(a.position_track_interpolate(e[0], hurt_f / 60.0), w))
	if sword == "ready":
		_hold_blade(1.0)
