extends Node3D
# Light, fire, wind and lightning of Nigel's three transformations (user 2027-01-02: fire breath, gust, lightning, glow while he changes).  The bodies are Heart of Diamond/*.glb (recipes/nigel_forms_moves.py), their clips say when:
# the numbers in step() are pictures (1/60 s) of those clips.  In no room yet; shown by forms_view.tscn.
#   var fx = preload("res://forms_fx.gd").new(); parent.add_child(fx); fx.setup(figure, "bird" | "dragon" | "beast")
#   once per pass: fx.step(name of the clip, picture of the clip)      it goes on by itself when the clip is over (pass "" then)
# Everything lies in the world, not on the figure: what has left him stays behind.  Lengths are units of the height map times the size of the figure.
const Fire := preload("res://fire.gd")
const MOST := 620
const TINT := {"bird": Color(0.55, 0.86, 1.0), "dragon": Color(1.0, 0.45, 0.12), "beast": Color(0.62, 0.58, 1.0)}
const PUFF := """
varying flat vec4 own;   // age 0..1, seed, kind, strength
varying flat vec4 tint;
void vertex() {
	own = INSTANCE_CUSTOM; tint = COLOR;
	vec3 at = MODEL_MATRIX[3].xyz;
	float size = length(MODEL_MATRIX[0].xyz);
	float a = own.y * 6.283 + own.x * (own.y - 0.5) * 2.4;
	vec2 v = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * VERTEX.xy * size;
	vec3 look = normalize(CAMERA_POSITION_WORLD - at);
	vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), look) + vec3(1e-4, 0.0, 0.0));
	if (own.z > 2.5 && own.z < 3.5) {             // a feather: tumbles, no round puff
		float f = own.x * 13.0 + own.y * 40.0;
		v = vec2(VERTEX.x * size * (0.25 + 0.75 * abs(cos(f))), VERTEX.y * size);
		v = mat2(vec2(cos(a * 2.0), sin(a * 2.0)), vec2(-sin(a * 2.0), cos(a * 2.0))) * v;
	}
	vec3 over = cross(look, side);
	if (own.z < 0.5) {                            // a tongue of flame lies along its way
		vec3 along = MODEL_MATRIX[1].xyz;
		vec3 flat_ = along - look * dot(along, look);
		float long_ = max(length(flat_), size);
		over = length(flat_) > 1e-3 ? normalize(flat_) : over;
		side = normalize(cross(over, look));
		v = VERTEX.xy * vec2(size, long_);
	}
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(at + side * v.x + over * v.y, 1.0);
}
void fragment() {
	vec2 q = (UV - 0.5) * 2.0;
	float r = length(q);
	if (own.z < 0.5) {                            // a ball of flame: bright heart, torn edge, eaten from outside as it grows old
		vec2 p = q * vec2(1.25, 0.95) + own.y * 37.0;
		vec2 w = vec2(fbm(p + vec2(0.0, own.x * 1.9)), fbm(p * 1.3 + 5.2));
		float n = fbm(p * 1.1 + w * 1.5 + vec2(0.0, own.x * 2.6));
		float h = (1.0 - r) * 1.15 + (n - 0.5) * 1.75 - own.x * own.x * 0.95;
		float a = smoothstep(0.0, 0.62, h) * own.w * smoothstep(0.0, 0.08, own.x) * (1.0 - smoothstep(0.62, 1.0, own.x));
		ALBEDO = fire(0.10 + h * 0.78 - own.x * 0.34) * a * 0.62;
		ALPHA = a * 0.42;
	} else if (own.z < 1.5) {                     // dust and breath of wind: soft, thin
		vec2 p = q * 1.5 + own.y * 31.0;
		float n = fbm(p + 1.3 * vec2(fbm(p + own.x * 0.8), fbm(p + 7.1)));
		float h = (1.0 - r) * 1.0 + (n - 0.55) * 1.5;
		ALBEDO = tint.rgb;
		ALPHA = smoothstep(0.0, 1.0, h) * (1.0 - smoothstep(0.55, 1.0, r)) * own.w * smoothstep(0.0, 0.12, own.x) * (1.0 - smoothstep(0.25, 1.0, own.x));
		ALBEDO *= ALPHA;
	} else if (own.z < 2.5) {                     // spark, mote of light
		float d = 1.0 - smoothstep(0.0, 1.0, r);
		ALBEDO = mix(tint.rgb * 1.3, vec3(2.2), d * d * d);
		ALPHA = d * d * own.w * (1.0 - smoothstep(0.55, 1.0, own.x));
		ALBEDO *= ALPHA;
		ALPHA *= 0.35;
	} else {                                      // feather
		float w = 0.34 * sqrt(max(0.0, 1.0 - q.y * q.y)) * (0.75 + 0.25 * q.y);
		ALBEDO = mix(tint.rgb, vec3(0.95, 0.98, 1.0), smoothstep(0.03, 0.0, abs(q.x)) * 0.8 + 0.25 * q.y);
		ALPHA = smoothstep(w, w - 0.06, abs(q.x)) * own.w * (1.0 - smoothstep(0.7, 1.0, own.x));
		ALBEDO *= ALPHA;
	}
}
"""
const WIND := """
uniform float life = 0.0;
uniform float seed = 0.0;
uniform vec4 tint : source_color = vec4(0.8, 0.95, 1.0, 1.0);
uniform float strong = 1.0;
uniform float closed = 0.0;            // 1 = a whole ring, no ends
void fragment() {                      // UV.x along the bow, UV.y from its lower to its upper edge
	float ends = mix(smoothstep(0.0, 0.30, UV.x) * smoothstep(1.0, 0.70, UV.x), 1.0, closed);
	float y = UV.y;
	float n = fbm(vec2(UV.x * 5.0 + seed + life * 1.6, y * 15.0 + seed * 3.0));
	float streak = smoothstep(0.42, 0.80, n) + 0.55 * smoothstep(0.30, 0.02, abs(y - 0.5 - 0.10 * sin(UV.x * 7.0 + seed)));
	float body = smoothstep(0.0, 0.35, y) * smoothstep(1.0, 0.55, y);
	ALBEDO = mix(tint.rgb, vec3(1.0), 0.45 * streak);
	ALPHA = ends * body * streak * 0.62 * strong * smoothstep(0.0, 0.12, life) * pow(1.0 - life, 1.3);
}
"""
const GLOW := """
uniform vec4 tint : source_color = vec4(1.0);
uniform float strong = 1.0;
void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz;
	vec3 look = normalize(CAMERA_POSITION_WORLD - at);
	vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), look));
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(at + (side * VERTEX.x + cross(look, side) * VERTEX.y) * length(MODEL_MATRIX[0].xyz), 1.0);
}
void fragment() {
	float r = length(UV - 0.5) * 2.0;
	float g = pow(clamp(1.0 - r, 0.0, 1.0), 2.2);
	ALBEDO = mix(tint.rgb, vec3(1.0), g * 0.8);
	ALPHA = g * strong;
}
"""
const SHEEN := """
uniform vec4 tint : source_color = vec4(1.0);
uniform float strong = 0.0;
void fragment() {                      // he himself turns into light while he changes
	float rim = pow(1.0 - clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0), 1.5);
	ALBEDO = mix(tint.rgb * 1.7, vec3(1.5, 1.45, 1.35), clamp(strong * 0.80 - 1.3 * rim, 0.0, 1.0));
	ALPHA = clamp(strong * 1.15 - 0.15 + rim * strong, 0.0, 1.0);
}
"""
# what is heard: clip -> [picture, file below forms_sounds/, louder or softer in dB]; loops pass their pictures again every round.  recipes/forms_sounds.py; over the bus Effects, so his volume in the options counts
const SOUNDS := {
	"bird": {"Appear": [[0, "bird_appear", 0], [29, "bird_cry", 0]], "Ability": [[20, "bird_gust", -1], [45, "bird_gust", 2]], "Leap": [[28, "bird_flap", 0], [46, "bird_flap", -1], [67, "bird_cry", 0], [72, "bird_dive", 0], [99, "bird_land", 0]],
		"Attack": [[14, "bird_peck", 0]], "Hit": [[0, "bird_hurt", 0]], "Fly": [[2, "bird_flap", -2]]},
	"dragon": {"Appear": [[0, "dragon_appear", 0], [29, "dragon_roar", 2]], "Ability": [[6, "dragon_inhale", 0], [45, "dragon_fire", 0]], "Leap": [[33, "dragon_flap", 0], [53, "dragon_flap", -1], [50, "dragon_roar", 2], [83, "dragon_land", 1]],
		"Attack": [[14, "dragon_swipe", 0], [30, "dragon_swipe", 0]], "Hit": [[0, "dragon_hurt", 0]], "Walk": [[1, "dragon_step", -2], [28, "dragon_step", -2]], "Run": [[1, "dragon_step", 1], [17, "dragon_step", 1]]},
	"beast": {"Appear": [[0, "beast_appear", 0], [29, "beast_roar", 2]], "Ability": [[7, "beast_scrape", 0], [5, "beast_charge", -2], [20, "beast_scrape", 0], [26, "beast_growl", 0], [53, "beast_ram", 1], [58, "beast_snarl", 1]], "Leap": [[26, "beast_growl", 0], [46, "beast_snarl", 1], [80, "beast_strike", 2]],
		"Attack": [[10, "beast_growl", -2], [16, "beast_swipe", 0]], "Hit": [[0, "beast_hurt", 0]], "Walk": [[1, "beast_step", -5], [14, "beast_step", -5], [29, "beast_step", -5], [42, "beast_step", -5]], "Run": [[1, "beast_step", 1], [3, "beast_step", 0], [15, "beast_step", 1], [18, "beast_step", 0]]}}
const VOLUME := -7.0                    # the files are loud and clean; this brings them beside the sounds of the game (rumble, foe_hit)
static var heard := {}                  # file -> its stream, read once
var mouths: Array = []                  # players; a new sound takes a free one
static var made := {}
var who: Node3D
var kind := ""
var skel: Skeleton3D
var home := {}                          # bone -> its rest, upside down: bone pose * home = how the flesh round it has moved
var bits: Array = []                    # [place, way, age, life, size, size at the end, kind, tint, strength, rise, drag, seed]
var many := MultiMesh.new()
var rings: Array = []                   # wind: {n, m, age, life, way, from, to}
var bolts: Array = []                   # {ways, age, life, s}
var zig := ImmediateMesh.new()
var bolt_maker                          # fire.gd knows how lightning runs
var glow: MeshInstance3D
var glow_look: ShaderMaterial
var lamp := OmniLight3D.new()
var shine := 0.0
var sheen: ShaderMaterial
var chance := RandomNumberGenerator.new()
var last := ""
var last_at := -1.0
var size_ := 1.0

static func _look(name: String, blend := "blend_mix") -> ShaderMaterial:      # blend_premul_alpha: flames add up, dust covers
	if not made.has(name):
		var sh := Shader.new()
		# fog would lie on the empty part of every card
		sh.code = (Fire.MODE % blend).replace("unshaded,", "unshaded, fog_disabled,") + \
			 Fire.NOISE + Fire.FIRE_COLOR + {"puff": PUFF, "wind": WIND, "glow": GLOW, "sheen": SHEEN}[name]
		if name == "glow": sh.code = sh.code.replace("depth_draw_never,", "depth_draw_never, depth_test_disabled,")
		if name == "sheen": sh.code = sh.code.replace("cull_disabled", "cull_back")
		made[name] = sh
	var m := ShaderMaterial.new()
	m.shader = made[name]
	return m

func _shown(mesh: Mesh, m: Material, order: int) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = mesh
	n.material_override = m
	m.render_priority = order
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.custom_aabb = AABB(Vector3.ONE * -1e5, Vector3.ONE * 2e5)
	add_child(n)
	return n

func _init() -> void:
	top_level = true
	chance.seed = 5
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_custom_data = true
	many.use_colors = true
	many.mesh = q
	many.instance_count = MOST
	many.visible_instance_count = 0
	var inst := MultiMeshInstance3D.new()
	inst.multimesh = many
	inst.material_override = _look("puff", "blend_premul_alpha")
	inst.material_override.render_priority = 4
	inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	inst.custom_aabb = AABB(Vector3.ONE * -1e5, Vector3.ONE * 2e5)
	add_child(inst)
	var z := StandardMaterial3D.new()
	z.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	z.vertex_color_use_as_albedo = true
	z.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	z.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	z.cull_mode = BaseMaterial3D.CULL_DISABLED
	z.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	_shown(zig, z, 6)
	glow_look = _look("glow", "blend_add")
	glow = _shown(q, glow_look, 3)
	glow.visible = false
	lamp.light_energy = 0.0
	lamp.visible = false
	add_child(lamp)
	bolt_maker = Fire.new()
	bolt_maker.visible = false
	add_child(bolt_maker)

func setup(figure: Node3D, form: String) -> void:
	who = figure
	kind = form
	skel = figure.find_children("*", "Skeleton3D", true, false).front()
	for b in skel.get_bone_count(): home[skel.get_bone_name(b)] = skel.get_bone_global_rest(b).affine_inverse()
	sheen = _look("sheen")
	sheen.set_shader_parameter("tint", TINT[form])
	lamp.light_color = TINT[form]
	for c in SOUNDS[form].values(): for q in c: _heard(q[1])      # read now, not in the middle of a blow
	_look("wind", "blend_add")
	for i in 4:                             # the players too: the first picture of a clip shall not pay for all this
		var m := AudioStreamPlayer.new()
		if AudioServer.get_bus_index("Effects") >= 0: m.bus = "Effects"
		add_child(m)
		mouths.append(m)
	if form == "bird":
		for h in range(1, 13): for w in range(4, 12): _bow(snappedf(h * 0.05, 0.05), snappedf(w * 0.3, 0.3))

# a point of the model (height map units, x = his left, y up, z ahead) where the bone has carried it
func _frame(bone: String) -> Transform3D: return skel.global_transform * skel.get_bone_global_pose(skel.find_bone(bone)) * home[bone]
func spot(bone: String, p: Vector3) -> Vector3: return _frame(bone) * p
func way(bone: String, d: Vector3) -> Vector3: return (spot(bone, d) - spot(bone, Vector3.ZERO)).normalized()
func _ball() -> Vector3: return Vector3(chance.randf_range(-1, 1), chance.randf_range(-1, 1), chance.randf_range(-1, 1))
static func _heard(name: String) -> AudioStreamWAV:
	if not heard.has(name):
		var file: String = preload("res://where.gd").assets().path_join("forms_sounds/%s.wav" % name)
		heard[name] = AudioStreamWAV.load_from_file(file) if FileAccess.file_exists(file) else null
	return heard[name]

func sound(name: String, db := 0.0) -> void:
	if _heard(name) == null: return
	var free_: AudioStreamPlayer = null
	for m in mouths: if not m.playing: free_ = m
	if free_ == null:
		if mouths.size() >= 10: return
		free_ = AudioStreamPlayer.new()
		if AudioServer.get_bus_index("Effects") >= 0: free_.bus = "Effects"
		add_child(free_)
		mouths.append(free_)
	free_.stream = heard[name]
	free_.volume_db = VOLUME + db
	free_.pitch_scale = chance.randf_range(0.96, 1.04)
	free_.play()

func _floor() -> float: return who.global_position.y

func puff(k: int, at: Vector3, v: Vector3, life: float, from: float, to: float, tint := Color.WHITE, strength := 1.0, rise := 0.0, drag := 0.0) -> void:
	if bits.size() >= MOST: bits.pop_front()
	bits.append([at, v * size_, 0.0, life, from * size_, to * size_, k, tint, strength, rise * size_, drag, chance.randf()])

static var bows := {}                   # the same bow is used again: nine new ones in one pass could be felt
static func _bow(high: float, span: float) -> ArrayMesh:
	var key := Vector2(high, span)
	if bows.has(key): return bows[key]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for i in 41:
		var u := i / 40.0
		var a := (u - 0.5) * span
		for v in [0.0, 1.0]:
			st.set_uv(Vector2(u, v))
			st.add_vertex(Vector3(sin(a), (v - 0.5) * high, cos(a)))
	bows[key] = st.commit()
	return bows[key]

func wind(at: Vector3, yaw: float, go: Vector3, wide: float, high: float, span: float, from: float, to: float, life: float, strong := 1.0, lean := 0.0) -> void:
	var bow := _bow(snappedf(high, 0.05), snappedf(span, 0.3) if span < 6.2 else TAU)
	var m := _look("wind", "blend_add")
	m.set_shader_parameter("tint", Color(0.66, 0.88, 1.0))
	m.set_shader_parameter("seed", chance.randf() * 20.0)
	m.set_shader_parameter("strong", strong)
	m.set_shader_parameter("closed", 1.0 if span > 6.2 else 0.0)
	var n := _shown(bow, m, 5)
	n.position = at
	n.rotation = Vector3(lean, yaw, 0)
	rings.append({"n": n, "m": m, "age": 0.0, "life": life, "way": go * size_, "from": from * size_, "to": to * size_})

func bolt(a: Vector3, b: Vector3, off: float, life: float, thick: float, twigs := 2, on := "") -> void:
	var ways := [bolt_maker._bolt_way(a, b, off * size_, 16)]
	for i in twigs:
		var main: Array = ways[0]
		var p: Vector3 = main[chance.randi_range(main.size() / 4, main.size() - 2)]
		ways.append(bolt_maker._bolt_way(p, p + ((b - a).normalized() * 0.6 + _ball().normalized()) * (b - a).length() * chance.randf_range(0.18, 0.38), off * 0.5 * size_, 7))
	var ends := [a, b, off]
	if on != "":                          # it is kept in the rest pose of that bone and goes along with every turn of it
		var back := _frame(on).affine_inverse()
		for w in ways: for i in w.size(): w[i] = back * w[i]
		ends = [back * a, back * b, off]
	bolts.append({"ways": ways, "age": 0.0, "life": life, "s": thick * size_, "ends": ends, "on": on})

func flash(at: Vector3, much: float, wide: float) -> void:
	shine = maxf(shine, much)
	lamp.position = at
	lamp.omni_range = wide * 2.4 * size_
	glow.position = at
	glow.scale = Vector3.ONE * wide * size_

func _dust(at: Vector3, n: int, out: float, tint: Color, from := 4.0, to := 15.0, strength := 0.42) -> void:
	for i in n:
		var a := TAU * (i + chance.randf()) / n
		var d := Vector3(cos(a), 0, sin(a))
		puff(1, at + d * 5.0 * size_ + Vector3.UP * 1.5 * size_, d * out * chance.randf_range(0.6, 1.15) + Vector3.UP * chance.randf_range(0.02, 0.14), chance.randf_range(34, 60), from, to * chance.randf_range(0.7, 1.2), tint, strength, 0.0, 0.055)

# ---- what belongs to which picture ----------------------------------------------------------------------------------------
func step(clip: String, f: float) -> void:
	size_ = who.global_transform.basis.get_scale().y
	var from := last_at if clip == last and f >= last_at else f - 1.0
	var hit := func(p: float) -> bool: return from < p and f >= p      # also when a pass takes more than one picture
	var light := 0.0
	match clip:
		"Appear": light = _appear(f, hit)
		"Ability": call("_" + kind, f, hit)
		"Leap": _leap(f, hit)
	sheen.set_shader_parameter("strong", light)
	for q in SOUNDS[kind].get(clip, []):
		if hit.call(float(q[0])): sound(q[1], q[2])
	for m: MeshInstance3D in who.find_children("*", "MeshInstance3D", true, false): m.material_overlay = sheen if light > 0.01 else null
	last = clip
	last_at = f
	_tick()

func _appear(f: float, hit: Callable) -> float:
	var c: Color = TINT[kind]
	var foot := who.global_position
	var mid := foot + Vector3.UP * lerpf(5.0, 17.0, smoothstep(8, 26, f)) * size_
	if f < 30.0:                         # it gathers: light is drawn in on a winding way
		flash(mid, lerpf(0.25, 1.0, smoothstep(0, 24, f)), lerpf(26.0, 74.0, smoothstep(6, 26, f)))
		for i in 3:
			var a := f * 0.34 + TAU * i / 3.0
			var r := lerpf(26.0, 9.0, smoothstep(0, 24, f))
			var p := foot + Vector3(cos(a) * r, 2.0 + f * 1.05 + i * 1.5, sin(a) * r) * size_
			var t := Vector3(-sin(a), 0.25, cos(a))
			if kind == "dragon":
				for k in 3: puff(0, p + _ball() * 2.0 * size_, t * 0.8, 20, 6.0, 11.0, c, 0.9, 0.006)
				puff(2, p, t * 0.3 + _ball() * 0.15, 30, 1.6, 0.6, c, 1.0, 0.010)
			elif kind == "bird":
				if int(f) % 3 == i: wind(foot + Vector3.UP * (3.0 + f * 1.0 + chance.randf_range(-2, 5)) * size_, a + PI * 0.5, Vector3.ZERO, 1.0, chance.randf_range(0.12, 0.30), chance.randf_range(1.8, 3.4), r * 1.15, r * 0.75, 16, 0.9, chance.randf_range(-0.22, 0.22))
				puff(2, p + _ball() * 2.0 * size_, t * 0.45, 26, 1.7, 0.5, c)
				if int(f) % 4 == i: puff(3, p, t * 0.7 + Vector3.UP * 0.2, 60, 4.0, 4.0, c.lerp(Color(0.18, 0.42, 0.72), chance.randf() * 0.8), 1.0, -0.004, 0.02)
			else:
				puff(2, p, t * 0.5 + _ball() * 0.2, 22, 2.0, 0.5, c)
		if kind == "beast" and int(f) % 3 == 0:
			var a := chance.randf() * TAU
			bolt(foot + Vector3(cos(a) * 24, 0.5, sin(a) * 24) * size_, mid + _ball() * 3.0 * size_, 5.0, 5, 1.0, 1)
	if hit.call(26.0):                    # and breaks open
		flash(mid, 1.5, 120.0)
		_dust(foot, 20, 1.3, Color(0.80, 0.78, 0.74) if kind != "bird" else Color(0.86, 0.95, 1.0), 5, 18, 0.34)
		for i in 46: puff(2, mid + _ball() * 6.0 * size_, _ball().normalized() * chance.randf_range(0.7, 1.9), chance.randf_range(24, 52), chance.randf_range(1.4, 2.8), 0.4, c, 1.0, -0.006, 0.035)
		if kind == "dragon":
			for i in 60: puff(0, mid + _ball() * 5.0 * size_, _ball().normalized() * chance.randf_range(0.7, 1.5) + Vector3.UP * 0.25, chance.randf_range(18, 32), 10.0, 22.0, c, 1.0, 0.012, 0.05)
		elif kind == "bird":
			wind(foot + Vector3.UP * 12 * size_, 0, Vector3.ZERO, 1.0, 0.55, TAU, 12, 52, 30)
			wind(foot + Vector3.UP * 20 * size_, 1, Vector3.ZERO, 1.0, 0.45, TAU, 8, 40, 26)
			for i in 16: puff(3, mid, _ball().normalized() * chance.randf_range(0.8, 1.6) + Vector3.UP * 0.4, chance.randf_range(60, 110), 4.6, 4.6, c.lerp(Color(0.18, 0.42, 0.72), chance.randf() * 0.8), 1.0, -0.010, 0.04)
		else:
			for i in 9:
				var a := TAU * (i + chance.randf() * 0.6) / 9.0
				bolt(mid, foot + Vector3(cos(a) * 46, 1, sin(a) * 46) * size_, 9.0, chance.randf_range(7, 14), 1.5)
	return 1.0 - smoothstep(25, 44, f)

func _dragon(f: float, hit: Callable) -> void:      # draws breath, then a stream of fire from his right to his left
	var mouth := spot("Head", Vector3(0, 28.3, 7.4))
	var d := way("Head", Vector3(0, -0.16, 1))
	if f > 14 and f < 42 and int(f) % 2 == 0:          # embers are sucked in
		var p := mouth + (d + _ball() * 0.7).normalized() * chance.randf_range(12, 20) * size_
		puff(2, p, (mouth - p) / size_ / 20.0, 20, 1.5, 0.5, TINT.dragon)
	if f > 30 and f < 46: flash(mouth, 0.35 * smoothstep(30, 46, f), 20)
	if f >= 46 and f < 104:
		var full := smoothstep(46, 52, f) * (1.0 - smoothstep(98, 104, f))
		for i in int(round(8.0 * full)) + 1:
			var v := (d + _ball() * 0.10).normalized() * chance.randf_range(1.45, 2.05)
			puff(0, mouth + d * chance.randf_range(0.0, 1.8) * size_, v, chance.randf_range(24, 38), 3.0, chance.randf_range(15, 24), TINT.dragon, 1.0, 0.014, 0.020)
		if chance.randf() < 0.8: puff(2, mouth + d * 4 * size_, (d + _ball() * 0.28).normalized() * chance.randf_range(1.2, 2.4), chance.randf_range(30, 60), chance.randf_range(0.9, 1.7), 0.4, TINT.dragon, 1.0, 0.012, 0.03)
		flash(mouth + d * 16 * size_, full * chance.randf_range(0.80, 1.0), 62)
	elif f >= 104 and f < 120 and int(f) % 3 == 0:     # a last wisp
		puff(1, mouth, d * 0.25 + Vector3.UP * 0.10, 40, 1.5, 7.0, Color(0.30, 0.27, 0.26), 0.5, 0.004)

func _bird(f: float, hit: Callable) -> void:        # two gusts
	var ahead := who.global_transform.basis.z.normalized()
	var yaw := atan2(ahead.x, ahead.z)
	var foot := who.global_position
	for b in [[28.0, 1.0], [54.0, 1.25]]:
		if hit.call(b[0]):
			for k in 9:
				var up := 5.0 + 3.6 * k + chance.randf_range(-1.5, 1.5)
				wind(foot + (Vector3.UP * up + ahead * chance.randf_range(-6, 8)) * size_, yaw + chance.randf_range(-0.28, 0.28), ahead * chance.randf_range(1.5, 2.5) * b[1], 1.0, chance.randf_range(0.14, 0.34), chance.randf_range(1.3, 2.2), chance.randf_range(9, 15), chance.randf_range(32, 46) * b[1], chance.randf_range(28, 42), b[1] * 1.1, chance.randf_range(-0.16, 0.16))
			for i in int(16 * b[1]):
				var a := chance.randf_range(-0.95, 0.95)
				var d := ahead.rotated(Vector3.UP, a)
				puff(1, foot + (d * 13 + Vector3.UP * 1.4) * size_, d * chance.randf_range(1.0, 2.1) * b[1] + Vector3.UP * chance.randf_range(0.02, 0.16), chance.randf_range(32, 58), 4, chance.randf_range(12, 20), Color(0.84, 0.90, 0.93), 0.40, 0.0, 0.040)
			for i in 7:
				var d := ahead.rotated(Vector3.UP, chance.randf_range(-0.8, 0.8))
				puff(3, foot + (d * 10 + Vector3.UP * chance.randf_range(10, 26)) * size_, d * chance.randf_range(1.2, 2.2) + _ball() * 0.3, chance.randf_range(60, 100), 4.0, 4.0, TINT.bird.lerp(Color(0.18, 0.42, 0.72), chance.randf() * 0.8), 1.0, -0.008, 0.035)
func _horns() -> Array: return [spot("Head", Vector3(7.6, 27.4, 16.4)), spot("Head", Vector3(-7.6, 27.4, 16.4))]
func _beast(f: float, hit: Callable) -> void:       # the charge gathers on the horns, the blow lets it go
	var h := _horns()
	var ahead := who.global_transform.basis.z.normalized()
	var root := spot("Chest", Vector3(0, 17, 4))
	if f > 6 and f < 52:
		var full := smoothstep(6, 34, f)
		if int(f) % 3 == 0: bolt(h[0], h[1], 3.5, 4, 0.55 + 0.5 * full, 1, "Head")
		if int(f) % 4 == 1: bolt(h[chance.randi() % 2], h[0].lerp(h[1], 0.5) + (_ball() * 9 + Vector3.UP * 3) * size_, 3.0, 4, 0.5 + 0.3 * full, 1, "Head")
		if chance.randf() < full: puff(2, h[chance.randi() % 2] + _ball() * 2 * size_, _ball() * 0.35, 18, 1.5, 0.4, TINT.beast)
		flash(h[0].lerp(h[1], 0.5), (0.15 + 0.35 * full) * chance.randf_range(0.7, 1.1), 24 + 16 * full)
		if f > 34:                                         # sparks stay behind while he shoots forward
			for i in 3: puff(2, root + _ball() * 9 * size_, -ahead * 0.3 + _ball() * 0.3, chance.randf_range(16, 30), 1.9, 0.4, TINT.beast)
			if int(f) % 2 == 0: puff(1, who.global_position + (root - who.global_position) * Vector3(1, 0, 1) + (_ball() * 5 * Vector3(1, 0, 1) + Vector3.UP * 2) * size_, Vector3.UP * 0.06, 44, 5, 13, Color(0.72, 0.70, 0.70), 0.34)
	if hit.call(53.0):
		var at: Vector3 = h[0].lerp(h[1], 0.5) + ahead * 4 * size_
		flash(at, 1.7, 110)
		for i in 7:
			var d := ahead.rotated(Vector3.UP, lerpf(-0.95, 0.95, i / 6.0) + chance.randf_range(-0.1, 0.1))
			var end: Vector3 = at + d * chance.randf_range(38, 60) * size_
			end.y = _floor() + chance.randf_range(0.5, 10.0) * size_
			bolt(at, end, 8.0, chance.randf_range(9, 17), 1.55, 3)
		for i in 40: puff(2, at, (ahead * 0.8 + _ball()).normalized() * chance.randf_range(0.8, 2.4), chance.randf_range(18, 44), chance.randf_range(1.4, 2.6), 0.4, TINT.beast, 1.0, -0.012, 0.035)
		_dust(Vector3(at.x, _floor(), at.z), 14, 1.2, Color(0.74, 0.72, 0.72), 5, 17, 0.36)
	if f > 56 and f < 76 and int(f) % 4 == 0: bolt(h[0], h[1] + _ball() * 3 * size_, 3.0, 4, 0.5, 1, "Head")

func _leap(f: float, hit: Callable) -> void:        # where he comes down
	var ahead := who.global_transform.basis.z.normalized()
	if kind == "bird":
		if f > 80 and f < 96 and int(f) % 2 == 0:          # the air tears round him while he falls
			wind(spot("Chest", Vector3(0, 22, 0)), chance.randf() * TAU, Vector3.UP * 0.5, 1.0, chance.randf_range(0.10, 0.22), chance.randf_range(1.6, 3.0), 13, 17, 14, 0.8, chance.randf_range(-0.5, 0.5))
		if hit.call(99.0):
			var at := _under("Root")
			wind(at + Vector3.UP * 3.0 * size_, 0, Vector3.ZERO, 1.0, 0.16, TAU, 10, 66, 32, 1.2)
			for k in 9: wind(at + Vector3.UP * chance.randf_range(2, 15) * size_, chance.randf() * TAU, Vector3.UP * 0.12, 1.0, chance.randf_range(0.10, 0.24), chance.randf_range(1.2, 2.6), 8, chance.randf_range(34, 62), chance.randf_range(22, 38), 1.1, chance.randf_range(-0.18, 0.18))
			_dust(at, 30, 1.9, Color(0.84, 0.90, 0.93), 5, 20, 0.42)
			for i in 12: puff(3, at + Vector3.UP * 14 * size_, _ball() + Vector3.UP * 0.7, chance.randf_range(60, 110), 4.2, 4.2, TINT.bird.lerp(Color(0.18, 0.42, 0.72), chance.randf() * 0.8), 1.0, -0.010, 0.035)
	elif kind == "dragon":
		if f > 58 and f < 84:                              # the claws already burn
			for k in [".L", ".R"]: for q in 3: puff(0, spot("Hand" + k, Vector3(6.6 if k == ".L" else -6.6, 12.6, 5.0)) + _ball() * size_, _ball() * 0.12, 13, 5.0, 8.0, TINT.dragon, 0.95, 0.012)
		if hit.call(84.0):
			var at := _under("Root") + ahead * 4 * size_
			flash(at + Vector3.UP * 10 * size_, 1.5, 110)
			for i in 130:
				var a := TAU * i / 130.0
				var d := Vector3(cos(a), 0, sin(a))
				puff(0, at + (d * 7 + Vector3.UP * 2.5) * size_, d * chance.randf_range(1.5, 2.0) + Vector3.UP * chance.randf_range(0.02, 0.10), chance.randf_range(24, 42), 7.0, chance.randf_range(13, 20), TINT.dragon, 1.0, 0.012, 0.030)
			for i in 30: puff(2, at, _ball().normalized() * chance.randf_range(0.8, 2.0) + Vector3.UP * 0.9, chance.randf_range(36, 70), chance.randf_range(1.0, 2.0), 0.4, TINT.dragon, 1.0, -0.014, 0.02)
			_dust(at, 16, 1.0, Color(0.52, 0.46, 0.42), 6, 19, 0.38)
		if f > 84 and f < 104: flash(_under("Root") + Vector3.UP * 8 * size_, 0.7 * (1.0 - smoothstep(84, 104, f)), 100)
	else:
		if f > 44 and f < 79 and int(f) % 3 == 0:
			var h := _horns()
			bolt(h[0], h[1], 3.5, 4, 0.7, 1, "Head")
		if hit.call(80.0):
			var at := _under("Paw.R").lerp(_under("Paw.L"), 0.5)
			flash(at + Vector3.UP * 12 * size_, 1.7, 120)
			bolt(at + (Vector3.UP * 120 + _ball() * 14) * size_, at, 15.0, 13, 2.6, 5)
			bolt(at + (Vector3.UP * 110 + _ball() * 22) * size_, at, 15.0, 9, 1.6, 4)
			for i in 10:
				var a := TAU * (i + chance.randf() * 0.7) / 10.0
				bolt(at + Vector3.UP * size_, at + Vector3(cos(a) * chance.randf_range(30, 50), 0.8, sin(a) * chance.randf_range(30, 50)) * size_, 7.0, chance.randf_range(10, 19), 1.2, 2)
			for i in 40: puff(2, at, _ball().normalized() * chance.randf_range(0.8, 2.2) + Vector3.UP * 0.6, chance.randf_range(20, 50), chance.randf_range(1.4, 2.6), 0.4, TINT.beast, 1.0, -0.014, 0.03)
			_dust(at, 22, 1.5, Color(0.72, 0.70, 0.72), 6, 19, 0.40)

func _under(bone: String) -> Vector3:
	var p := skel.global_transform * skel.get_bone_global_pose(skel.find_bone(bone)).origin
	return Vector3(p.x, _floor(), p.z)

# ---- it goes on by itself ---------------------------------------------------------------------------------------------------
func _tick() -> void:
	var low := _floor()
	var keep: Array = []
	for b in bits:
		b[2] += 1.0
		if b[2] >= b[3]: continue
		b[1] = b[1] * (1.0 - b[10]) + Vector3.UP * b[9]
		b[0] += b[1]
		var half: float = lerpf(b[4], b[5], b[2] / b[3]) * (0.46 if b[6] == 1 else 0.30 if b[6] == 0 else 0.5)
		if b[0].y < low + half:                              # nothing goes through the ground: it spreads
			b[0].y = low + half
			b[1].y = absf(b[1].y) * 0.2
		keep.append(b)
	bits = keep
	var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
	var order := bits
	if cam:                                                # far ones first, they cover each other
		var eye := cam.global_position
		var keys: Array = []                                  # numbers sorted by the engine itself: a function of ours called for every comparison cost more than all the rest of this
		for i in bits.size(): keys.append(Vector2(-eye.distance_squared_to(bits[i][0]), i))
		keys.sort()
		order = keys.map(func(q): return bits[int(q.y)])
	many.visible_instance_count = order.size()
	for i in order.size():
		var b: Array = order[i]
		var u: float = b[2] / b[3]
		var big := lerpf(b[4], b[5], 1.0 - (1.0 - u) * (1.0 - u))
		var turn := Basis.from_scale(Vector3.ONE * big)
		if b[6] == 0 and b[1].length() > 0.01: turn.y = b[1].normalized() * big * (1.0 + minf(1.3, b[1].length() / size_ * 0.9))
		many.set_instance_transform(i, Transform3D(turn, b[0]))
		many.set_instance_custom_data(i, Color(u, b[11], b[6], b[8]))
		many.set_instance_color(i, b[7])
	for r in rings.duplicate():
		r.age += 1.0
		var u: float = r.age / r.life
		if u >= 1.0:
			r.n.queue_free()
			rings.erase(r)
			continue
		var e := 1.0 - (1.0 - u) * (1.0 - u)
		r.n.position += r.way * (1.0 - 0.6 * u)
		r.n.scale = Vector3.ONE * lerpf(r.from, r.to, e)
		r.m.set_shader_parameter("life", u)
	zig.clear_surfaces()
	for w in bolts.duplicate():
		w.age += 1.0
		if w.age >= w.life:
			bolts.erase(w)
			continue
		if int(w.age) % 4 == 0:                            # jumps to another way
			w.ways[0] = bolt_maker._bolt_way(w.ends[0], w.ends[1], w.ends[2] * (size_ if w.on == "" else 1.0), 16)
		var k: float = (1.0 - w.age / w.life) * (1.0 if int(w.age) % 3 != 2 else 0.45)
		for i in w.ways.size():
			var line: Array = w.ways[i]
			if w.on != "":
				var to := _frame(w.on)
				line = line.map(func(q): return to * q)
			bolt_maker._glowing(line, w.s * (1.0 if i == 0 else 0.55), k, zig)
	shine *= 0.86
	glow.visible = shine > 0.02
	lamp.visible = glow.visible
	glow_look.set_shader_parameter("tint", TINT[kind])
	glow_look.set_shader_parameter("strong", minf(shine, 1.0) * 0.40)
	lamp.light_energy = shine * 5.0

func quiet() -> bool: return bits.is_empty() and rings.is_empty() and bolts.is_empty() and shine < 0.02
