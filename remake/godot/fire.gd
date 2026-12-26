extends Node3D
# The fire of the Magic Sword.  First version (single little flames) turned down by the user 2026-12-26, with three pictures of what he wants: ONE sheet of fire behind the blade, its heart blinding, torn into
# streaks at its end, thick clouds of flame along the outer edge, fine sparks; and an enemy that is hit stands in a PILLAR of flame, only his black shape to be seen in it (as in the original: MagicSwordGfx).
#   sheet   ribbon between the way of the guard and the way of the tip, 15 passes      edge   ribbon along the way of the tip that always faces the lens, 27 passes, billows outwards and up
#   puffs   a few large clouds of fire along the edge, and the sparks                   blade  the burning blade while it is charged
#   pillars two layers of fire behind and before the enemy, he himself painted black
# Second look the same day: 'zu heftig, dezenter, aehnlich wie im Original' = our Sword Effects of the classic game (landstalker/tools/patch_swordfx.py): the arc of the sword in warm colours and a few embers that
# rise; only the charged stroke has the sheet of fire, thin, with a narrow rim of flames, no clouds; the pillar is little higher than the enemy.
# It goes by passes like impact.gd, training.gd feeds it.  Also the red of the blade itself (SwordPalSwaps $007900: the two colours of the blade become an orange red and a red).
const MOST := 260
const NOISE := """
float hash(vec2 p) { p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float fbm(vec2 p) {
	float v = 0.0, a = 0.5;
	for (int k = 0; k < 4; k++) { v += a * noise(p); p = p * 2.13 + vec2(3.7, 9.1); a *= 0.5; }
	return v / 0.9375;
}
vec3 fire(float h) {                  // 0 = edge, 1 = heart
	vec3 c = mix(vec3(0.50, 0.008, 0.0), vec3(0.95, 0.085, 0.004), smoothstep(0.0, 0.30, h));
	c = mix(c, vec3(1.15, 0.30, 0.012), smoothstep(0.24, 0.56, h));
	c = mix(c, vec3(1.35, 0.74, 0.07), smoothstep(0.52, 0.84, h));
	return mix(c, vec3(1.9, 1.55, 0.62), smoothstep(0.84, 1.18, h));
}
"""
const MODE := "shader_type spatial;\nrender_mode unshaded, %s, depth_draw_never, cull_disabled, shadows_disabled;\n"
const SHEET := """
uniform float great = 1.0;
void fragment() {                     // UV.x = age, UV.y = guard 0 .. tip 1, UV2.x = way behind it
	float y = UV.y, age = UV.x;
	float n = noise(vec2(UV2.x * 0.040, y * 8.0)) * 0.6 + noise(vec2(UV2.x * 0.11 + 7.0, y * 21.0)) * 0.4;      // long threads along the way
	float body = smoothstep(0.0, 0.42, y) * (1.0 - smoothstep(0.90, 1.0, y));
	float left = 1.0 - age;
	float a = smoothstep(age * 1.25 - 0.25, age * 1.25 + 0.05, n * 0.62 + body * 0.42) * smoothstep(0.0, 0.10, y) * (1.0 - smoothstep(0.93, 1.0, y));
	float h = left * (0.55 + 0.62 * body) + (n - 0.5) * 0.95;
	ALBEDO = fire(mix(0.12 + 0.42 * h, h, great));
	ALPHA = clamp(a, 0.0, 1.0) * mix(0.78, 0.72, great) * (1.0 - smoothstep(0.82, 1.0, age));
}
"""
const HALO := """
void fragment() {
	float y = UV.y;
	float a = smoothstep(0.0, 0.5, y) * (1.0 - smoothstep(0.5, 1.0, y)) * pow(1.0 - UV.x, 1.6);
	ALBEDO = vec3(1.0, 0.20, 0.03);
	ALPHA = a * 0.12;
}
"""
const EDGE := """
varying float wide;
void vertex() {                       // NORMAL = along the way, TANGENT = away from him, UV.y = across, UV2 = age, how wide
	vec3 look = normalize(CAMERA_POSITION_WORLD - VERTEX);
	vec3 side = normalize(cross(NORMAL, look) + vec3(1e-5));
	if (dot(side, TANGENT.xyz) < 0.0) side = -side;
	side = normalize(side + vec3(0.0, 0.35, 0.0));
	VERTEX += side * UV2.y * (UV.y * 1.45 - 0.45) + look * 1.5;
}
void fragment() {
	float y = UV.y * 1.45 - 0.45, age = UV2.x;
	vec2 p = vec2(UV.x * 0.024, y * 1.25 - age * 1.5);
	vec2 q = vec2(fbm(p + vec2(0.0, 3.1)), fbm(p * 1.3 + vec2(5.2, 1.3)));
	float n = fbm(p * 1.6 + q * 1.7);
	float d = y < 0.0 ? 1.0 + y / 0.45 : 1.0 - y;
	float h = d * 0.95 + (n - 0.5) * 2.1 - age * 0.90 - 0.06;
	h *= COLOR.a;                       // thins out at both ends of the ribbon
	ALBEDO = fire(h * 0.92 + 0.10);
	ALPHA = smoothstep(0.02, 0.26, h) * 0.80;
}
"""
const PUFF := """
varying flat vec4 own;              // age 0..1, number of its own, 1 = spark, strength
void vertex() {
	own = INSTANCE_CUSTOM;
	vec3 at = MODEL_MATRIX[3].xyz;
	vec2 size = vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz));
	vec3 look = normalize(CAMERA_POSITION_WORLD - at);
	vec3 up = normalize(MODEL_MATRIX[1].xyz);
	vec3 side = normalize(cross(up, look) + vec3(1e-4, 0.0, 0.0));
	up = own.z > 0.5 ? up : normalize(cross(look, side));
	vec3 p = at + side * VERTEX.x * size.x + up * VERTEX.y * size.y + look * size.x * 0.4;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(p, 1.0);
}
void fragment() {
	vec2 q = (UV - 0.5) * 2.0;
	q.y = -q.y;
	if (own.z > 0.5) {
		float d = 1.0 - smoothstep(0.1, 1.0, length(q));
		ALBEDO = mix(vec3(1.0, 0.24, 0.03), vec3(2.4, 1.7, 0.7), d);
		ALPHA = d * own.w;
	} else {
		vec2 p = q * 1.45 + vec2(own.y * 41.0, own.y * 17.0 - own.x * 1.5);
		vec2 w = vec2(fbm(p + 2.7), fbm(p * 1.2 + vec2(8.3, 2.8)));
		float n = fbm(p * 1.5 + w * 1.9);
		float h = (1.0 - length(q)) * 0.80 + (n - 0.5) * 2.6 - own.x * 0.95 - 0.02;
		h -= smoothstep(0.80, 1.0, length(q)) * 2.0;
		ALBEDO = fire(h * 0.95 + 0.06);
		ALPHA = smoothstep(0.02, 0.22, h) * own.w;
	}
}
"""
const FLAME := """
uniform float strength = 0.0;
uniform vec3 foot;
uniform vec3 tip;
uniform float wide = 4.0;
void vertex() {                       // a flat card along the blade, turned to the lens
	vec3 along = tip - foot;
	vec3 mid = foot + along * (UV.x * 1.28 - 0.08);
	vec3 look = normalize(CAMERA_POSITION_WORLD - mid);
	vec3 side = normalize(cross(along, look) + vec3(1e-5));
	if (side.y < 0.0) side = -side;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(mid + side * wide * (UV.y * 2.0 - 0.72) + look * 0.8, 1.0);
}
void fragment() {
	float x = UV.x, y = UV.y * 2.0 - 0.72;
	vec2 p = vec2(x * 3.6 - TIME * 3.4, y * 0.9 - TIME * 1.1);
	float n = fbm(p + 1.6 * vec2(fbm(p * 1.4 + 4.0), fbm(p * 1.2 + 9.0)));
	float d = y < 0.0 ? 1.0 + y / 0.55 : 1.0 - y * 0.95;
	float h = d * 1.0 + (n - 0.5) * 1.7 - smoothstep(0.72, 1.0, x) * 0.9 - (1.0 - smoothstep(0.0, 0.10, x)) - (1.0 - strength);
	ALBEDO = fire(h * 0.9 + 0.12);
	ALPHA = smoothstep(0.03, 0.30, h) * 0.72;
}
"""
const PILLAR := """
uniform vec3 at;
uniform float wide = 30.0;
uniform float high = 60.0;
uniform float shift = 0.0;            // before (+) or behind (-) the enemy
uniform float life = 0.0;             // 0 .. 1
uniform float seed = 0.0;
uniform float front = 0.0;
uniform float beat = 0.0;
void vertex() {
	vec3 look = CAMERA_POSITION_WORLD - at;
	look.y = 0.0;
	look = normalize(look);
	vec3 side = vec3(look.z, 0.0, -look.x);
	vec3 p = at + side * (UV.x - 0.5) * wide + vec3(0.0, (1.0 - UV.y) * high - 0.075 * high, 0.0);
	p += normalize(CAMERA_POSITION_WORLD - p) * shift;      // nearer to the lens or farther on the same line of sight: it stays where it stands in the picture
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(p, 1.0);
}
void fragment() {
	float x = (UV.x - 0.5) * 2.0, y = 1.0 - UV.y;
	float grown = smoothstep(-0.03, 0.10, life), gone = smoothstep(0.74, 1.0, life);
	vec2 p = vec2(x * 1.9 + seed, y * 4.2 - beat * 0.13);
	vec2 w = vec2(fbm(p * vec2(1.3, 1.0) + 3.3), fbm(p + vec2(7.7, 1.9)));
	float n = fbm(p * vec2(1.4, 0.95) + w * 1.35);
	float shape = 1.0 - abs(x + (n - 0.5) * 0.55 * (0.3 + y)) / (mix(0.92, 0.50, y) * mix(0.62, 1.0, smoothstep(0.0, 0.16, y)));      // broad at the foot, a little narrower above
	float top = (y - 1.02 * grown) * 2.2;
	float h = shape * 1.20 + 0.10 + (n - 0.5) * (1.5 + 1.2 * y) - max(0.0, top + 0.70) * 0.80 - gone * 1.5 - (1.0 - smoothstep(0.0, 0.05, y)) * (0.35 + n) - smoothstep(0.70, 1.0, y) * 1.7 - smoothstep(0.80, 1.0, abs(x)) * 1.2;
	float a = smoothstep(0.02, 0.20, h);
	if (front > 0.5) {                  // before him: tongues from the ground and at the sides, the middle stays open for his shape
		float open_ = (1.0 - smoothstep(0.34, 0.80, abs(x))) * smoothstep(0.03, 0.15, y) * (1.0 - smoothstep(0.50, 0.72, y));
		a *= 1.0 - open_ * (0.93 - 0.60 * smoothstep(0.60, 0.72, n));
	}
	ALBEDO = fire(0.10 + h * 0.46 + (n - 0.5) * 1.15);
	ALPHA = a * 0.90;
}
"""
const BLADE := ["Blue steel", "Bright edge", "Fuller", "Silver bevel"]
const LONG := 16.0                   # the blade in the units of his bones, from the guard to the tip

const SHEET_LIFE := 11.0
const EDGE_LIFE := 15.0
var many := MultiMesh.new()
var bits: Array = []                  # [place, way, age, life, size, spark, number, strength, rises]
var way: Array = []                   # the way of the blade: [guard, tip, age, how far, stroke, away from him, charged]
var far := 0.0
var stroke := 0
var was_cutting := false
var sheet := ImmediateMesh.new()
var halo := ImmediateMesh.new()
var edge := ImmediateMesh.new()
var sheet_look: ShaderMaterial
var flame: MeshInstance3D
var flame_look: ShaderMaterial
var burn_up := 0.0
var pillars: Array = []               # {d, f, life, back, front, was}
var lamp := OmniLight3D.new()
var chance := RandomNumberGenerator.new()
var shine := 0.0
var want := 0.0
var last_tip := Vector3.INF
var last_foot := Vector3.INF
var was_full := false
var dressed: Array = []               # [mesh, surface, its own paint]
var paints: Array[BaseMaterial3D] = []
var whoosh := AudioStreamPlayer.new()
var kindle := AudioStreamPlayer.new()
static var made := {}                 # one shader each for all places

static func _look(name: String, blend := "blend_mix") -> ShaderMaterial:
	if not made.has(name):
		var sh := Shader.new()
		sh.code = MODE % blend + NOISE + {"sheet": SHEET, "halo": HALO, "edge": EDGE, "puff": PUFF, "flame": FLAME, "pillar": PILLAR}[name]
		made[name] = sh
	var m := ShaderMaterial.new()
	m.shader = made[name]
	return m

func _part(mesh: Mesh, m: ShaderMaterial, order: int) -> MeshInstance3D:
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
	chance.seed = 77
	sheet_look = _look("sheet")
	_part(halo, _look("halo", "blend_add"), 1)
	_part(edge, _look("edge"), 2)
	_part(sheet, sheet_look, 3)
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_custom_data = true
	many.mesh = q
	many.instance_count = MOST
	many.visible_instance_count = 0
	var inst := MultiMeshInstance3D.new()
	inst.multimesh = many
	inst.material_override = _look("puff")
	inst.material_override.render_priority = 4
	inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	inst.custom_aabb = AABB(Vector3.ONE * -1e5, Vector3.ONE * 2e5)
	add_child(inst)
	flame_look = _look("flame")
	var card := QuadMesh.new()
	card.subdivide_width = 6
	flame = _part(card, flame_look, 5)
	flame.visible = false
	lamp.light_color = Color(1.0, 0.50, 0.18)
	lamp.light_energy = 0.0
	lamp.visible = false
	lamp.shadow_enabled = false
	add_child(lamp)
	whoosh.stream = _roar(0.75, 1.0)
	whoosh.volume_db = -9.0
	add_child(whoosh)
	kindle.stream = _roar(0.42, 0.45)
	kindle.volume_db = -12.0
	add_child(kindle)

func _roar(long: float, deep: float) -> AudioStreamWAV:      # fire that flares up: soft noise, made here, not from the game
	var n := int(22050 * long)
	var data := PackedByteArray()
	data.resize(n * 2)
	var r := RandomNumberGenerator.new()
	r.seed = 9
	var a := 0.0
	var b := 0.0
	for i in n:
		var s := i / 22050.0 / long
		var v := r.randf_range(-1.0, 1.0)
		a += (v - a) * lerpf(0.10, 0.32, sin(PI * s)) * (1.4 - 0.5 * deep)
		b += (a - b) * 0.35
		var crack := v * 0.35 if r.randf() < 0.0016 else 0.0
		data.encode_s16(i * 2, int(clampf((b * 2.6 + crack) * smoothstep(0.0, 0.10, s) * pow(1.0 - s, 1.5), -1.0, 1.0) * 30000.0))
	var w := AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS
	w.mix_rate = 22050
	w.data = data
	return w

func _add(at: Vector3, way: Vector3, life: float, size: float, spark := false, strength := 1.0, rises := 0.02) -> void:
	if bits.size() >= MOST: bits.pop_front()
	bits.append([at, way, 0.0, life, size, spark, chance.randf(), strength, rises])

func _ball() -> Vector3: return Vector3(chance.randf_range(-1, 1), chance.randf_range(-1, 1), chance.randf_range(-1, 1))

# ---- the blade ------------------------------------------------------------------------------------------------------------
func dress(hero: Node3D, on: bool) -> void:
	for e in dressed: if is_instance_valid(e[0]): e[0].set_surface_override_material(e[1], e[2])
	dressed.clear()
	paints.clear()
	if not on or hero == null: return
	for m: MeshInstance3D in hero.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var own: Material = m.mesh.surface_get_material(i)
			if own == null or not own.resource_name in BLADE: continue
			var now: Material = m.get_active_material(i)
			if not now is BaseMaterial3D: continue
			var p := now.duplicate() as BaseMaterial3D
			var edge: bool = own.resource_name in ["Bright edge", "Silver bevel"]
			p.albedo_texture = null
			p.albedo_color = Color(0.93, 0.36, 0.20) if edge else Color(0.74, 0.085, 0.065)
			p.metallic = 0.35
			p.roughness = 0.28
			p.emission_enabled = true
			p.emission = Color(1.0, 0.34, 0.08) if edge else Color(0.95, 0.10, 0.03)
			p.emission_energy_multiplier = 0.25
			dressed.append([m, i, m.get_surface_override_material(i)])
			m.set_surface_override_material(i, p)
			paints.append(p)

# drawn = the blade is out of the scabbard; cutting = it is swung; great = this stroke has the whole charge
func tick(skel: Skeleton3D, on: bool, full: bool, drawn: bool, cutting: bool, great: bool) -> void:
	want = 0.0
	if on and skel != null and skel.is_inside_tree():
		var b: Transform3D = skel.global_transform * skel.get_bone_global_pose(skel.find_bone("Blade"))
		var s := b.basis.get_scale().y
		var foot := b * Vector3(0, 1.5, 0)
		var tip := b * Vector3(0, LONG, 0)
		if last_tip == Vector3.INF or last_tip.distance_to(tip) > 60.0 * s:
			last_tip = tip
			last_foot = foot
		if full and not was_full:             # the charge is there: it flares up once, also in the scabbard
			for i in 12: _add(foot.lerp(tip, chance.randf() * (1.0 if drawn else 0.25)) + _ball() * 0.8 * s, _ball() * 0.22 * s + Vector3.UP * 0.16 * s, chance.randf_range(16, 34), chance.randf_range(0.35, 0.7) * s, true, 1.0, 0.004 * s)
			kindle.play()
		if cutting:
			if not was_cutting: stroke += 1
			var mid: Vector3 = skel.global_position
			var away := tip - mid
			away.y *= 0.25
			far += last_tip.distance_to(tip) / s
			if great: way.append([foot + (tip - foot) * 0.30, foot + (tip - foot) * 1.03, 0.0, far, stroke, away.normalized(), great, s])
			for i in (3 if great else 2):       # embers come off the arc and rise, yellow, orange, red
				_add(last_tip.lerp(tip, chance.randf()).lerp(foot, chance.randf_range(0.0, 0.35)) + _ball() * 0.4 * s, Vector3.UP * chance.randf_range(0.10, 0.20) * s + _ball() * 0.05 * s, chance.randf_range(14, 28), chance.randf_range(0.34, 0.56) * s, true, 1.0, 0.002 * s)
			want = 1.0 if great else 0.3
		elif full and drawn:
			want = 0.5
			if chance.randf() < 0.22: _add(foot.lerp(tip, chance.randf()) + _ball() * 0.6 * s, Vector3.UP * chance.randf_range(0.06, 0.16) * s + _ball() * 0.05 * s, chance.randf_range(16, 34), chance.randf_range(0.14, 0.26) * s, true, 1.0, 0.001 * s)
		elif full and chance.randf() < 0.16:  # in the scabbard: now and then a spark at the guard
			_add(foot + _ball() * 0.7 * s, _ball() * 0.05 * s + Vector3.UP * 0.12 * s, chance.randf_range(18, 32), chance.randf_range(0.20, 0.34) * s, true, 0.9, 0.0)
			want = 0.35
		was_cutting = cutting
		burn_up = move_toward(burn_up, 1.0 if (full and drawn) or (great and cutting) else 0.0, 0.10)
		flame.visible = burn_up > 0.01
		if flame.visible:
			flame_look.set_shader_parameter("foot", foot)
			flame_look.set_shader_parameter("tip", tip)
			flame_look.set_shader_parameter("wide", 2.1 * s)
			flame_look.set_shader_parameter("strength", burn_up)
		last_tip = tip
		last_foot = foot
		lamp.position = foot.lerp(tip, 0.6)
		lamp.omni_range = 26.0 * s
		var warm := 0.25 + (0.9 + 0.3 * sin(Time.get_ticks_msec() * 0.011) if full else 0.0) + (1.0 if great and cutting else 0.0)
		for p in paints: p.emission_energy_multiplier = lerpf(p.emission_energy_multiplier, warm, 0.2)
	else:
		last_tip = Vector3.INF
		flame.visible = false
		was_cutting = false
	was_full = full and on
	shine = lerpf(shine, want, 0.25)
	lamp.visible = shine > 0.03
	lamp.light_energy = shine * chance.randf_range(0.85, 1.1)

# ---- the enemy: a pillar of flame, he himself a black shape in it -----------------------------------------------------------------
static var black: StandardMaterial3D
func strike(d: Dictionary, model: Node3D, at: Vector3, away: Vector3, half: float, tall: float, passes: int) -> void:
	whoosh.play()
	for i in 9: _add(at + Vector3.UP * tall * chance.randf(), (away * chance.randf_range(0.0, 1.2) + _ball() + Vector3.UP * 1.1) * tall * 0.042, chance.randf_range(24, 52), chance.randf_range(0.016, 0.032) * tall, true, 1.0, -0.0009 * tall)
	for p in pillars:
		if is_same(p.d, d):               # he burns already: it flares up again
			p.f = minf(p.f, p.life * 0.14)
			p.life = passes
			return
	var p := {"d": d, "f": 0.0, "life": float(passes), "at": at, "was": [], "model": model, "size": tall / 30.0}
	for front in 2:
		var m := _look("pillar")
		m.set_shader_parameter("front", float(front))
		m.set_shader_parameter("shift", half * (1.9 if front == 1 else -1.9))
		m.set_shader_parameter("wide", half * (3.7 if front == 0 else 3.4))
		m.set_shader_parameter("high", tall * (2.15 if front == 0 else 1.8))
		m.set_shader_parameter("seed", chance.randf() * 50.0)
		p["front" if front == 1 else "back"] = _part(QuadMesh.new(), m, 6 if front == 1 else 5)      # after the water, that would lie over it
	if black == null:
		black = StandardMaterial3D.new()
		black.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		black.albedo_color = Color(0.012, 0.006, 0.006)
	if is_instance_valid(model):
		for n: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
			if n.name in ["Shade", "Contact", "Glow"]: continue
			p.was.append([n, n.material_override, n.transparency])
			n.material_override = black
	pillars.append(p)

func _pillars_step() -> void:
	for p in pillars.duplicate():
		p.f += 1.0
		var k: float = p.f / p.life
		if p.d.has("fire_at"): p.at = p.d.fire_at
		for n in [p.back, p.front]:
			n.material_override.set_shader_parameter("at", p.at)
			n.material_override.set_shader_parameter("life", k)
			n.material_override.set_shader_parameter("beat", p.f + 40.0)
		if k > 0.80 and not p.was.is_empty() and float(p.d.get("health", 1)) > 0.0:                   # the flames go down: he has his colours again (if he still stands)
			for w in p.was: if is_instance_valid(w[0]): w[0].material_override = w[1]
			p.was = []
		if chance.randf() < 0.25 * (1.0 - k): _add(p.at + Vector3(chance.randf_range(-8, 8), chance.randf_range(0, 40), chance.randf_range(-8, 8)) * p.size, (Vector3.UP * chance.randf_range(0.5, 1.2) + _ball() * 0.3) * p.size, chance.randf_range(20, 44), chance.randf_range(0.6, 1.1) * p.size, true, 1.0, 0.004 * p.size)
		if k >= 1.0:
			p.back.queue_free()
			p.front.queue_free()
			pillars.erase(p)

# ---- the ribbons ------------------------------------------------------------------------------------------------------------
func _smooth(a: Vector3, b: Vector3, c: Vector3, e: Vector3, t: float) -> Vector3: return 0.5 * (2.0 * b + (c - a) * t + (2.0 * a - 5.0 * b + 4.0 * c - e) * t * t + (3.0 * b - a - 3.0 * c + e) * t * t * t)
func _ribbons() -> void:
	sheet.clear_surfaces()
	halo.clear_surfaces()
	edge.clear_surfaces()
	var left: Array = []
	for w in way:
		w[2] += 1.0
		if w[2] < EDGE_LIFE: left.append(w)
	way = left
	var i := 0
	while i < way.size():                 # one stroke after the other
		var j := i
		while j + 1 < way.size() and way[j + 1][4] == way[i][4]: j += 1
		if j - i >= 1: _ribbon(way.slice(i, j + 1))
		i = j + 1

func _ribbon(w: Array) -> void:
	var fine: Array = []                  # [guard, tip, age, how far, away]
	var n := w.size()
	for k in n - 1:
		var a: Array = w[maxi(k - 1, 0)]
		var b: Array = w[k]
		var c: Array = w[k + 1]
		var e: Array = w[mini(k + 2, n - 1)]
		for q in (6 if k < n - 2 else 7):
			var t := q / 6.0
			fine.append([_smooth(a[0], b[0], c[0], e[0], t), _smooth(a[1], b[1], c[1], e[1], t), lerpf(b[2], c[2], t), lerpf(b[3], c[3], t), b[5].lerp(c[5], t).normalized()])
	var great: bool = w[0][6]
	var s: float = w[0][7]
	var long := SHEET_LIFE if great else 9.0
	sheet_look.set_shader_parameter("great", 1.0 if great else 0.0)
	var young := fine.filter(func(f): return f[2] < long)
	if young.size() > 1:
		sheet.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
		for f in young:
			for y in 2:
				sheet.surface_set_uv(Vector2(f[2] / long, y))
				sheet.surface_set_uv2(Vector2(f[3] * 8.0, 0))
				sheet.surface_add_vertex(f[y])
		sheet.surface_end()
	if not great: return
	if young.size() > 1:
		halo.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
		for f in young:
			var out: Vector3 = f[1] - f[0]
			for y in 2:
				halo.surface_set_uv(Vector2(f[2] / long, y))
				halo.surface_add_vertex(f[0] + out * (-0.15 if y == 0 else 1.75))
		halo.surface_end()
	edge.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for k in fine.size():
		var f: Array = fine[k]
		var along: Vector3 = fine[mini(k + 1, fine.size() - 1)][1] - fine[maxi(k - 1, 0)][1]
		if along.length() < 1e-4: along = f[4].cross(Vector3.UP)
		var age: float = f[2] / EDGE_LIFE
		var thin := smoothstep(0.0, 0.10, float(k) / fine.size()) * smoothstep(0.0, 0.05, 1.0 - float(k) / fine.size())
		var at: Vector3 = f[1] + (f[4] * 0.8 + Vector3.UP * 1.4) * s * age
		for y in 2:
			edge.surface_set_color(Color(1, 1, 1, thin))
			edge.surface_set_normal(along.normalized())
			edge.surface_set_tangent(Plane(f[4], 1.0))
			edge.surface_set_uv(Vector2(f[3] * 8.0, y))
			edge.surface_set_uv2(Vector2(age, s * lerpf(1.6, 3.0, smoothstep(0.0, 0.45, age))))
			edge.surface_add_vertex(at)
	edge.surface_end()

# ---- all of it, one pass ----------------------------------------------------------------------------------------------------
func step() -> void:
	_pillars_step()
	_ribbons()
	var k := 0
	var left: Array = []
	for e in bits:
		e[2] += 1.0
		if e[2] >= e[3]: continue
		e[1] = e[1] * 0.94 + Vector3.UP * e[8]
		e[0] += e[1]
		left.append(e)
		var age: float = e[2] / e[3]
		var size: float = e[4] * (lerpf(1.0, 0.4, age) if e[5] else lerpf(0.55, 1.0, smoothstep(0.0, 0.3, age)) * lerpf(1.0, 0.72, smoothstep(0.5, 1.0, age)))
		var up: Vector3 = (e[1].normalized() if e[5] and e[1].length() > 0.001 else Vector3.UP)
		var side := up.cross(Vector3(0.31, 0.12, 0.94)).normalized()
		many.set_instance_transform(k, Transform3D(Basis(side * size, up * size * (2.2 if e[5] else 1.0), side.cross(up)), e[0]))
		many.set_instance_custom_data(k, Color(age, e[6], 1.0 if e[5] else 0.0, e[7] * smoothstep(0.0, 0.12, age) * (1.0 - smoothstep(0.75, 1.0, age))))
		k += 1
	bits = left
	many.visible_instance_count = k
