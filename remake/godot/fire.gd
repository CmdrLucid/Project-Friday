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
"""
# Three kinds (user 2026-12-26: 'Blitze- und Eiseffekt aehnlich wie beim Feuerschwert, Treffereffekt jeweils anschauen'): fire = Magic Sword, bolt = Thunder Sword, ice = Ice Sword.  What an enemy shows is taken from the
# pictures of the original (ThunderSwordGfx $007DB5: a jagged wreath of lightning, in it by turns his SKELETON and his black shape; IceSwordGfx $0081A0: crystals of ice grow out of the ground round him).
const HUES := {"fire": """
vec3 fire(float h) {                  // 0 = edge, 1 = heart
	vec3 c = mix(vec3(0.50, 0.008, 0.0), vec3(0.95, 0.085, 0.004), smoothstep(0.0, 0.30, h));
	c = mix(c, vec3(1.15, 0.30, 0.012), smoothstep(0.24, 0.56, h));
	c = mix(c, vec3(1.35, 0.74, 0.07), smoothstep(0.52, 0.84, h));
	return mix(c, vec3(1.9, 1.55, 0.62), smoothstep(0.84, 1.18, h));
}
""", "bolt": """
vec3 fire(float h) {
	vec3 c = mix(vec3(0.05, 0.02, 0.34), vec3(0.20, 0.13, 0.95), smoothstep(0.0, 0.30, h));
	c = mix(c, vec3(0.42, 0.42, 1.35), smoothstep(0.24, 0.56, h));
	c = mix(c, vec3(0.95, 1.00, 1.55), smoothstep(0.52, 0.84, h));
	return mix(c, vec3(1.9, 1.9, 2.0), smoothstep(0.84, 1.18, h));
}
""", "ice": """
vec3 fire(float h) {
	vec3 c = mix(vec3(0.01, 0.07, 0.22), vec3(0.05, 0.30, 0.62), smoothstep(0.0, 0.30, h));
	c = mix(c, vec3(0.24, 0.66, 0.95), smoothstep(0.24, 0.56, h));
	c = mix(c, vec3(0.62, 1.00, 1.20), smoothstep(0.52, 0.84, h));
	return mix(c, vec3(1.45, 1.65, 1.75), smoothstep(0.84, 1.18, h));
}
"""}
const SPARKS := {"fire": "mix(vec3(1.0, 0.24, 0.03), vec3(2.4, 1.7, 0.7), d)", "bolt": "mix(vec3(0.25, 0.20, 1.2), vec3(1.9, 1.9, 2.4), d)", "ice": "mix(vec3(0.20, 0.60, 0.95), vec3(1.7, 2.0, 2.2), d)"}
const HALOS := {"fire": "vec3(1.0, 0.20, 0.03)", "bolt": "vec3(0.28, 0.24, 1.0)", "ice": "vec3(0.14, 0.52, 0.85)"}
# blade: edge, flat, glow of the edge, glow of the flat, lamp; lift = how its sparks move: embers rise, frost sinks
const DRESS := {"fire": [Color(0.93, 0.36, 0.20), Color(0.74, 0.085, 0.065), Color(1.0, 0.34, 0.08), Color(0.95, 0.10, 0.03), Color(1.0, 0.50, 0.18), 1.0],
	"bolt": [Color(0.40, 0.42, 0.98), Color(0.88, 0.90, 0.98), Color(0.34, 0.32, 1.0), Color(0.50, 0.50, 1.0), Color(0.55, 0.55, 1.0), 0.25],
	"ice": [Color(0.94, 0.98, 1.0), Color(0.56, 0.78, 0.86), Color(0.45, 0.85, 1.0), Color(0.22, 0.60, 0.85), Color(0.50, 0.82, 1.0), -0.45]}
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
	ALBEDO = HALO;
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
		ALBEDO = SPARK;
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
const SHOCK := """
uniform vec3 at;
uniform float wide = 30.0;
uniform float high = 60.0;
uniform float shift = 0.0;
uniform float life = 0.0;
uniform float beat = 0.0;
void vertex() {                       // a card that faces the lens, behind him
	vec3 look = CAMERA_POSITION_WORLD - at;
	look.y = 0.0;
	look = normalize(look);
	vec3 side = vec3(look.z, 0.0, -look.x);
	vec3 p = at + side * (UV.x - 0.5) * wide + vec3(0.0, (1.0 - UV.y) * high - 0.12 * high, 0.0);
	p += normalize(CAMERA_POSITION_WORLD - p) * shift;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(p, 1.0);
}
void fragment() {                     // only a soft glow that flickers with the bolts (a drawn wreath of teeth looked like a star of a comic, not like lightning: user 2026-12-26)
	vec2 q = vec2((UV.x - 0.5) * 2.0, (0.52 - UV.y) * 2.0);
	float r = length(q);
	float flick = 0.55 + 0.45 * hash(vec2(floor(beat / 3.0), 7.0));
	float g = pow(clamp(1.0 - r, 0.0, 1.0), 1.8);
	ALBEDO = mix(vec3(0.10, 0.08, 0.85), vec3(0.55, 0.60, 1.6), g);
	ALPHA = g * 0.62 * flick * (1.0 - smoothstep(0.78, 1.0, life));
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
var zig := ImmediateMesh.new()
var zig_look: StandardMaterial3D
var zig_on := 0.0
var zig_n := 0
var skeleton := Callable()             # makes a skeleton for the enemy the lightning goes through (training.gd)
var chance := RandomNumberGenerator.new()
var shine := 0.0
var want := 0.0
var last_tip := Vector3.INF
var last_foot := Vector3.INF
var was_full := false
var dressed: Array = []               # [mesh, surface, its own paint]
var paints: Array[BaseMaterial3D] = []
var whoosh := AudioStreamPlayer.new()
static var made := {}                 # one shader each for all places

var kind := "fire"
var looks: Array = []                 # [material, name, blend] of the parts that stay
static func _code(name: String, blend: String, k: String) -> Shader:
	var key := name + " " + k
	if not made.has(key):
		var sh := Shader.new()
		var text: String = {"sheet": SHEET, "halo": HALO, "edge": EDGE, "puff": PUFF, "flame": FLAME, "pillar": PILLAR, "shock": SHOCK}[name]
		sh.code = MODE % blend + NOISE + HUES[k] + text.replace("ALBEDO = SPARK;", "ALBEDO = %s;" % SPARKS[k]).replace("ALBEDO = HALO;", "ALBEDO = %s;" % HALOS[k])
		made[key] = sh
	return made[key]
func _look(name: String, blend := "blend_mix", stays := false) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = _code(name, blend, kind)
	if stays: looks.append([m, name, blend])
	return m
func be(k: String) -> void:            # another sword in his hand
	if k == kind or not HUES.has(k): return
	kind = k
	for l in looks: l[0].shader = _code(l[1], l[2], k)
	lamp.light_color = DRESS[k][4]
	was_full = true                      # it does not flare up for the change

func _part(mesh: Mesh, m: Material, order: int) -> MeshInstance3D:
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
	sheet_look = _look("sheet", "blend_mix", true)
	_part(halo, _look("halo", "blend_add", true), 1)
	_part(edge, _look("edge", "blend_mix", true), 2)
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
	inst.material_override = _look("puff", "blend_mix", true)
	inst.material_override.render_priority = 4
	inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	inst.custom_aabb = AABB(Vector3.ONE * -1e5, Vector3.ONE * 2e5)
	add_child(inst)
	var z := StandardMaterial3D.new()
	zig_look = z
	z.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	z.vertex_color_use_as_albedo = true
	z.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	z.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	z.cull_mode = BaseMaterial3D.CULL_DISABLED
	z.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	var zn := MeshInstance3D.new()
	zn.mesh = zig
	zn.material_override = z
	zn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	zn.custom_aabb = AABB(Vector3.ONE * -1e5, Vector3.ONE * 2e5)
	add_child(zn)
	flame_look = _look("flame", "blend_mix", true)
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
	var lift: float = DRESS[kind][5]
	if lift < 1.0: way.y *= lift
	bits.append([at, way, 0.0, life, size, spark, chance.randf(), strength, rises * lift])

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
			p.albedo_color = DRESS[kind][0] if edge else DRESS[kind][1]
			p.metallic = 0.35
			p.roughness = 0.28
			p.emission_enabled = true
			p.emission = DRESS[kind][2] if edge else DRESS[kind][3]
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
		if full and not was_full:             # the charge is there: it flares up once, also in the scabbard; no sound (user 2026-12-26)
			for i in 12: _add(foot.lerp(tip, chance.randf() * (1.0 if drawn else 0.25)) + _ball() * 0.8 * s, _ball() * 0.22 * s + Vector3.UP * 0.16 * s, chance.randf_range(16, 34), chance.randf_range(0.35, 0.7) * s, true, 1.0, 0.004 * s)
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
		zig_on = (1.0 if great or full else 0.45) if kind == "bolt" and (cutting or full and (drawn or chance.randf() < 0.05)) else 0.0
		_zigzag(foot, tip, s)
		flame.visible = burn_up > 0.01 and kind != "bolt"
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
		zig.clear_surfaces()
		was_cutting = false
	was_full = full and on
	shine = lerpf(shine, want, 0.25)
	lamp.visible = shine > 0.03
	lamp.light_energy = shine * chance.randf_range(0.85, 1.1)

func _strip(points: Array, wide: float, col: Color, into: ImmediateMesh = zig) -> void:      # a thin band that faces the lens
	var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
	if cam == null or points.size() < 2: return
	into.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for k in points.size():
		var along: Vector3 = points[mini(k + 1, points.size() - 1)] - points[maxi(k - 1, 0)]
		var side := along.cross(cam.global_position - points[k]).normalized() * wide * (1.0 - 0.75 * float(k) / points.size())
		for q in [-1.0, 1.0]:
			into.surface_set_color(col)
			into.surface_add_vertex(points[k] + side * q)
	into.surface_end()

func _glowing(points: Array, s: float, k: float, into: ImmediateMesh) -> void:      # wide faint light, blue light, white core
	_strip(points, 1.00 * s, Color(0.10, 0.08, 0.80, 0.30 * k), into)
	_strip(points, 0.42 * s, Color(0.34, 0.34, 1.0, 0.75 * k), into)
	_strip(points, 0.17 * s, Color(1.0, 1.0, 1.0, k), into)

func _bolt_way(a: Vector3, b: Vector3, off: float, n: int) -> Array:      # halved again and again, each time knocked aside less: long and short kinks as in a real one
	var o := [a, b]
	var much := off
	while o.size() <= n:
		var next := [o[0]]
		for k in o.size() - 1:
			var dir: Vector3 = o[k + 1] - o[k]
			next.append(o[k] + dir * chance.randf_range(0.35, 0.65) + dir.cross(_ball()).normalized() * much * chance.randf_range(0.4, 1.0))
			next.append(o[k + 1])
		o = next
		much *= 0.55
	return o

var zig_ways: Array = []
func _zigzag(foot: Vector3, tip: Vector3, s: float) -> void:      # short bolts that jump off the blade, others every three passes
	zig.clear_surfaces()
	if zig_on <= 0.0: return
	zig_n += 1
	if zig_n % 3 == 1:
		zig_ways.clear()
		zig_ways.append(_bolt_way(foot, tip, 1.5 * s, 8))
		for k in (3 if zig_on >= 1.0 else 1):
			var from := foot.lerp(tip, chance.randf_range(0.3, 1.0))
			zig_ways.append(_bolt_way(from, from + (_ball().normalized() * chance.randf_range(3.0, 6.5) + (tip - foot).normalized() / s * 2.0) * s, 1.5 * s, 7))
	for w in zig_ways:
		_glowing(w, s * 0.8, zig_on, zig)

# ---- the enemy under the Ice Sword: crystals round him, he himself pale blue in them; at the end they burst
static var ice_look: StandardMaterial3D
static var frozen_look: StandardMaterial3D
static func _crystal(wide: float, high: float, seed_: int) -> ArrayMesh:      # six sides, a slanted point
	var r := RandomNumberGenerator.new()
	r.seed = seed_
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var low := []
	var top := []
	for k in 6:
		var a := TAU * k / 6.0 + r.randf_range(-0.16, 0.16)
		var w := wide * r.randf_range(0.82, 1.12)
		low.append(Vector3(cos(a) * w * 0.86, 0, sin(a) * w * 0.86))
		top.append(Vector3(cos(a) * w, high * r.randf_range(0.58, 0.76), sin(a) * w))
	var end := Vector3(r.randf_range(-0.3, 0.3) * wide, high, r.randf_range(-0.3, 0.3) * wide)
	for k in 6:
		var n := (k + 1) % 6
		for v in [low[k], top[k], top[n], low[k], top[n], low[n], top[k], end, top[n]]: st.add_vertex(v)
	st.generate_normals()
	return st.commit()

func _ice_strike(p: Dictionary, half: float, tall: float) -> void:
	if ice_look == null:
		ice_look = StandardMaterial3D.new()
		ice_look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		ice_look.albedo_color = Color(0.62, 0.86, 1.0, 0.30)
		ice_look.roughness = 0.06
		ice_look.metallic_specular = 0.9
		ice_look.rim_enabled = true
		ice_look.rim = 0.9
		ice_look.rim_tint = 0.2
		ice_look.emission_enabled = true
		ice_look.emission = Color(0.10, 0.32, 0.48)
		ice_look.emission_energy_multiplier = 0.35
		ice_look.cull_mode = BaseMaterial3D.CULL_DISABLED
		frozen_look = StandardMaterial3D.new()
		frozen_look.albedo_color = Color(0.07, 0.20, 0.40)
		frozen_look.roughness = 0.25
		frozen_look.emission_enabled = true
		frozen_look.emission = Color(0.01, 0.05, 0.12)
	p.ice = Node3D.new()
	add_child(p.ice)
	for k in 13:                           # as drawn: two tall ones side by side, lower ones round them
		var big := k < 3
		var a := TAU * (k / 3.0 if big else k / 10.0) + chance.randf_range(-0.2, 0.2)
		var far_ := half * (0.55 if big else chance.randf_range(0.95, 1.35))
		var c := MeshInstance3D.new()
		c.mesh = _crystal(half * (0.62 if big else chance.randf_range(0.24, 0.40)), tall * (chance.randf_range(1.05, 1.35) if big else chance.randf_range(0.38, 0.80)), chance.randi())
		c.material_override = ice_look
		c.position = Vector3(cos(a), 0, sin(a)) * far_
		c.rotation = Vector3(sin(a) * (0.05 if big else 0.26), 0, -cos(a) * (0.05 if big else 0.26))
		c.set_meta("late", 0.0 if big else chance.randf_range(0.0, 5.0))
		c.scale = Vector3(1, 0.01, 1)
		c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		p.ice.add_child(c)

func _bolt_strike(p: Dictionary, half: float, tall: float) -> void:
	var m := _look("shock", "blend_add")
	m.set_shader_parameter("wide", half * 6.6)
	m.set_shader_parameter("high", tall * 1.8)
	m.set_shader_parameter("shift", -half * 1.2)
	p.back = _part(QuadMesh.new(), m, 5)
	p.arcs = ImmediateMesh.new()
	var look: StandardMaterial3D = zig_look.duplicate()
	look.render_priority = 7
	p.arcs_node = _part(p.arcs, look, 0)
	p.half = half
	p.tall = tall
	if not skeleton.is_valid(): return
	var b: Node3D = skeleton.call()
	if b == null: return
	if b.get_parent() == null: add_child(b)
	for ap in b.find_children("*", "AnimationPlayer", true, false):
		if ap.has_animation("Hit"):           # shaken by the shock
			ap.play("Hit")
			ap.speed_scale = 0.5
	var white := StandardMaterial3D.new()
	white.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	white.albedo_color = Color(1.0, 1.0, 1.0)
	white.no_depth_test = true            # it shines through him
	white.render_priority = 6
	var high := 0.0
	for n: MeshInstance3D in b.find_children("*", "MeshInstance3D", true, false):
		if n.name in ["Shade", "Contact", "Glow"]:
			n.visible = false
			continue
		n.material_override = white
		high = maxf(high, n.get_aabb().end.y)
	b.set_meta("size", tall / maxf(high, 0.01))
	p.bones = b

# ---- the enemy: a pillar of flame, he himself a black shape in it -----------------------------------------------------------------
static var black: StandardMaterial3D
var fallen: Array = []                  # pillars of those who died in them
func strike(d: Dictionary, model: Node3D, at: Vector3, away: Vector3, half: float, tall: float, passes: int) -> void:
	whoosh.pitch_scale = {"fire": 1.0, "bolt": 2.6, "ice": 1.7}[kind]
	whoosh.play()
	for i in 9: _add(at + Vector3.UP * tall * chance.randf(), (away * chance.randf_range(0.0, 1.2) + _ball() + Vector3.UP * 1.1) * tall * 0.042, chance.randf_range(24, 52), chance.randf_range(0.016, 0.032) * tall, true, 1.0, -0.0009 * tall)
	for p in pillars:
		if is_same(p.d, d):               # he burns already: it flares up again
			p.f = minf(p.f, p.life * 0.14)
			p.life = passes
			return
	for q in fallen.duplicate():          # struck again before he had them back
		if not is_same(q.d, d): continue
		for w in q.was: if is_instance_valid(w[0]): w[0].material_override = w[1]
		fallen.erase(q)
	var p := {"d": d, "f": 0.0, "life": float(passes), "at": at, "was": [], "model": model, "size": tall / 30.0, "kind": kind, "dark": 1}
	if kind == "ice": _ice_strike(p, half, tall)
	elif kind == "bolt": _bolt_strike(p, half, tall)
	for front in (2 if kind == "fire" else 0):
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
			n.material_override = frozen_look if kind == "ice" else black
	pillars.append(p)

func _pillars_step() -> void:
	for p in pillars.duplicate():
		p.f += 1.0
		var k: float = p.f / p.life
		if p.d.has("fire_at"): p.at = p.d.fire_at
		if p.kind == "bolt": _shock(p, k)
		elif p.kind == "ice": _frost(p, k)
		for n in [p.get("back"), p.get("front")]:
			if n == null: continue
			n.material_override.set_shader_parameter("at", p.at)
			n.material_override.set_shader_parameter("life", k)
			n.material_override.set_shader_parameter("beat", p.f + 40.0)
		if k > 0.80 and not p.was.is_empty() and float(p.d.get("health", 1)) > 0.0:                   # the flames go down: he has his colours again (if he still stands)
			for w in p.was: if is_instance_valid(w[0]): w[0].material_override = w[1]
			p.was = []
		if chance.randf() < 0.25 * (1.0 - k): _add(p.at + Vector3(chance.randf_range(-8, 8), chance.randf_range(0, 40), chance.randf_range(-8, 8)) * p.size, (Vector3.UP * chance.randf_range(0.5, 1.2) + _ball() * 0.3) * p.size, chance.randf_range(20, 44), chance.randf_range(0.6, 1.1) * p.size, true, 1.0, 0.004 * p.size)
		if k >= 1.0:
			for n in [p.get("back"), p.get("front"), p.get("bones"), p.get("ice"), p.get("arcs_node")]:
				if n != null: n.queue_free()
			pillars.erase(p)
			if not p.was.is_empty(): fallen.append(p)
	for p in fallen.duplicate():           # who fell by it was painted black (or frozen) for good and came back like that (user 2026-12-27: a black slime): he has his colours again as soon as he lives again
		if float(p.d.get("health", 1)) <= 0.0: continue
		for w in p.was: if is_instance_valid(w[0]): w[0].material_override = w[1]
		fallen.erase(p)

func _lightning(p: Dictionary, k: float) -> void:      # arcs that run over him and leap off him, branched, others every three passes, sometimes none for a moment
	if int(p.f) % 3 == 1 or not p.has("ways"):
		p.ways = []
		if chance.randf() < 0.88:
			for i in 3:                       # over the body, from one side of him to the other
				var a := chance.randf() * TAU
				var low := Vector3(cos(a) * p.half * 0.9, p.tall * chance.randf_range(0.0, 0.35), sin(a) * p.half * 0.9)
				p.ways.append([_bolt_way(low, Vector3(-low.x, p.tall * chance.randf_range(0.65, 1.05), -low.z), p.half * 0.75, 12), 1.0])
			for i in chance.randi_range(4, 6):      # off him into the air and to the ground
				var a := chance.randf() * TAU
				var from := Vector3(cos(a) * p.half * 0.5, p.tall * chance.randf_range(0.25, 0.95), sin(a) * p.half * 0.5)
				var out: Vector3 = Vector3(cos(a), chance.randf_range(-0.5, 1.1), sin(a)).normalized() * p.tall * chance.randf_range(0.45, 0.95)
				var to: Vector3 = from + out
				to.y = maxf(to.y, 0.4)
				var w := _bolt_way(from, to, p.tall * 0.16, 12)
				p.ways.append([w, 0.9])
				for n in chance.randi_range(1, 2):      # branches
					var at: int = chance.randi_range(3, w.size() - 4)
					p.ways.append([_bolt_way(w[at], w[at] + (out.normalized() + _ball() * 0.9).normalized() * p.tall * chance.randf_range(0.15, 0.32), p.tall * 0.07, 6), 0.55])
	p.arcs.clear_surfaces()
	var fade := (1.0 - smoothstep(0.75, 1.0, k)) * (1.0 if int(p.f) % 3 != 0 else 0.55)
	if fade < 0.02: return
	for w in p.ways: _glowing(w[0].map(func(v): return v + p.at), p.size * (0.55 + 0.75 * w[1]), fade * w[1], p.arcs)

func _shock(p: Dictionary, k: float) -> void:      # by turns: his bones white in the black shape, only the black shape
	_lightning(p, k)
	if not p.has("bones"): return
	var b: Node3D = p.bones
	b.visible = int(p.f / 5.0) % 2 == 0 and k < 0.8
	b.global_transform = Transform3D(Basis(Vector3.UP, float(p.d.get("face", 0.0))).scaled(Vector3.ONE * b.get_meta("size")), p.at)

func _frost(p: Dictionary, k: float) -> void:
	p.ice.global_position = p.at
	for c in p.ice.get_children():
		var t := clampf((p.f - float(c.get_meta("late"))) / 9.0, 0.0, 1.0)
		c.scale = Vector3(lerpf(0.5, 1.0, t), maxf(0.01, t * t * (3.0 - 2.0 * t)), lerpf(0.5, 1.0, t)) * (1.0 if k < 0.86 else maxf(0.01, 1.0 - (k - 0.86) / 0.14))
	if p.f == floorf(p.life * 0.86):
		for i in 16: _add(p.at + Vector3(chance.randf_range(-10, 10), chance.randf_range(2, 34), chance.randf_range(-10, 10)) * p.size, (_ball() * 1.3 + Vector3.UP * -0.5) * p.size, chance.randf_range(14, 30), chance.randf_range(0.5, 1.1) * p.size, true, 1.0, 0.03)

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
