extends Node3D
# Blade, particles and impacts. The charged flame and the other elements
# follow the same animated arc in massan.gd. Only the Magic Sword burns.
# training.gd advances these effects once per pass, as for impact.gd.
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
# Only the Magic Sword uses billowing fire. The other elements use the
# animated cut in massan.gd, blade highlights and their own particles here.
const FIRE_COLOR := """
vec3 fire(float h) {                  // 0 = edge, 1 = heart
	vec3 c = mix(vec3(0.50, 0.008, 0.0), vec3(0.95, 0.085, 0.004), smoothstep(0.0, 0.30, h));
	c = mix(c, vec3(1.15, 0.30, 0.012), smoothstep(0.24, 0.56, h));
	c = mix(c, vec3(1.35, 0.74, 0.07), smoothstep(0.52, 0.84, h));
	return mix(c, vec3(1.9, 1.55, 0.62), smoothstep(0.84, 1.18, h));
}
"""
const SPARK_KIND := {"fire": 1, "ice": 2, "bolt": 3, "gaia": 4}
# blade: edge, flat, glow of the edge, glow of the flat, lamp; lift = how its sparks move: embers rise, frost sinks
const DRESS := {"fire": [Color(0.93, 0.36, 0.20), Color(0.74, 0.085, 0.065), Color(1.0, 0.34, 0.08), Color(0.95, 0.10, 0.03), Color(1.0, 0.50, 0.18), 1.0],
	"bolt": [Color(0.40, 0.42, 0.98), Color(0.88, 0.90, 0.98), Color(0.34, 0.32, 1.0), Color(0.50, 0.50, 1.0), Color(0.55, 0.55, 1.0), 0.25],
	"ice": [Color(0.94, 0.98, 1.0), Color(0.56, 0.78, 0.86), Color(0.45, 0.85, 1.0), Color(0.22, 0.60, 0.85), Color(0.50, 0.82, 1.0), -0.45],
	"gaia": [Color(0.70, 1.0, 0.68), Color(0.19, 0.70, 0.36), Color(0.52, 1.0, 0.56), Color(0.10, 0.78, 0.28), Color(0.43, 1.0, 0.53), 1.0]}
const MODE := "shader_type spatial;\nrender_mode unshaded, %s, depth_draw_never, cull_disabled, shadows_disabled;\n"
const PUFF := """
varying flat vec4 own; // age, seed, element at emission, strength
void vertex() {
	own = INSTANCE_CUSTOM;
	vec3 at = MODEL_MATRIX[3].xyz;
	vec2 size = vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz));
	vec3 look = normalize(CAMERA_POSITION_WORLD - at);
	vec3 up = normalize(MODEL_MATRIX[1].xyz);
	vec3 side = normalize(cross(up, look) + vec3(1e-4, 0.0, 0.0));
	vec3 p = at + side * VERTEX.x * size.x + up * VERTEX.y * size.y + look * size.x * 0.4;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(p, 1.0);
}
void fragment() {
	vec2 q = abs(UV - 0.5) * 2.0;
	float d = 1.0 - smoothstep(0.1, 1.0, length(q));
	if (own.z < 1.5) {
		ALBEDO = mix(vec3(1.0, 0.24, 0.03), vec3(2.4, 1.7, 0.7), d);
	} else if (own.z < 2.5) {
		// Flakes fall, glint and briefly show their four points.
		float glint = pow(abs(cos(own.x * 9.0 + own.y * 6.28)), 4.0);
		float star = max(q.x, q.y) + 4.0 * min(q.x, q.y);
		d = max(d * 0.65, (1.0 - smoothstep(0.3, 1.15, star)) * glint);
		ALBEDO = mix(vec3(0.24, 0.82, 1.5), vec3(2.3), glint);
	} else if (own.z < 3.5) {
		ALBEDO = mix(vec3(0.25, 0.20, 1.2), vec3(1.9, 1.9, 2.4), d);
	} else {
		// Gaia motes drift from pale green to emerald as they rise.
		ALBEDO = mix(vec3(0.94, 2.4, 0.73), vec3(0.03, 0.72, 0.16), smoothstep(0.05, 0.80, own.x));
		d = 1.0 - smoothstep(0.25, 1.0, length(q));
	}
	ALPHA = d * own.w;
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
# The enemy under the Thunder Sword: the drawn skull of the original (SwordGfx Thunder $007DB5), the same for everybody: until 2027-01-02 the bones of our skeleton shone through him, on a mushroom
# that made no sense (user: 'so einen schematischen Totenkopf, wie im Original', 'mehr wie ein Standard-Piratenflaggentotenkopf'): skull with eyes, nose and teeth over two crossed bones,
# small and BLACK with white eyes (colours of the ROM: palette line 2, 1 = light grey, 13 = violet, 14 = white, 15 = black), in the middle of a white discharge with violet edges that covers him ('kleiner, so wie im Original ist das in der Mitte von einem Effekt').
const SKULL := """
uniform vec3 at;
uniform float wide = 20.0;
uniform float up = 20.0;               // its middle over his feet
uniform float shake = 0.0;
uniform float near = 10.0;             // so far before him: he does not cover it, who stands nearer to the lens does
uniform float head = 1.0;              // the skull is to be seen
uniform float beat = 0.0;
uniform float life = 0.0;
void vertex() {
	vec3 mid = at + vec3(0.0, up, 0.0);
	vec3 look = normalize(CAMERA_POSITION_WORLD - mid);
	vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), look) + vec3(1e-5, 0.0, 0.0));
	vec3 over = cross(look, side);
	vec2 q = vec2(UV.x - 0.5, 0.5 - UV.y);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(mid + (side * q.x + over * q.y) * wide + look * near, 1.0);
}
float oval(vec2 p, vec2 r) { return (length(p / r) - 1.0) * min(r.x, r.y); }
float block(vec2 p, vec2 h, float r) { vec2 d = abs(p) - h + r; return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0) - r; }
float melt(float a, float b, float k) { float h = clamp(0.5 + 0.5 * (b - a) / k, 0.0, 1.0); return mix(b, a, h) - k * h * (1.0 - h); }
float bone(vec2 p, float way) {       // a long bone with two knobs at each end
	p = mat2(vec2(0.875, -0.485 * way), vec2(0.485 * way, 0.875)) * p;
	p = abs(p);
	return melt(block(p, vec2(0.98, 0.105), 0.08), length(p - vec2(1.02, 0.125)) - 0.165, 0.05);
}
void fragment() {
	vec2 v = vec2(UV.x - 0.5, 0.5 - UV.y) * 2.0;      // the discharge: bright in the middle, tongues that jump every third pass, thin bolts in them
	float seed = floor(beat / 3.0);
	float r = length(v);
	vec2 to = v / max(r, 0.001);
	float reach = 0.40 + 0.52 * pow(noise(to * 2.6 + seed * 7.13), 1.6) + 0.30 * pow(noise(to * 7.0 + seed * 3.7 + 40.0), 2.0);
	float body = 1.0 - smoothstep(reach * 0.48, reach, r);
	float kink = noise(to * 5.0 + vec2(r * 3.4, seed * 5.3)) + 0.45 * noise(to * 9.0 + vec2(seed * 2.1, r * 9.0));
	float bolt = 0.020 / (abs(kink - 0.72) + 0.020) * (1.0 - smoothstep(reach * 0.85, reach + 0.16, r)) * smoothstep(0.16, 0.34, r);
	float fade = 1.0 - smoothstep(0.74, 0.94, life);
	float cloud = noise(v * 5.0 + seed * 1.7);
	vec3 glow = mix(vec3(0.30, 0.07, 1.30), vec3(1.05, 0.85, 2.30), smoothstep(0.05, 0.45, body));
	glow = mix(glow, vec3(1.9, 1.85, 2.2), smoothstep(0.42, 0.95, body - 0.22 * cloud)) + vec3(1.5, 1.3, 2.2) * clamp(bolt, 0.0, 1.0) * (1.0 - body);
	float glows = clamp(body * 1.30 * head + bolt * mix(0.5, 0.9, head), 0.0, 0.97) * fade * (1.0 - smoothstep(0.86, 1.0, r));
	vec2 p = v * 4.0;                     // the skull fills the middle third
	p += vec2(p.y, -p.x) * shake;
	float m = abs(p.x);
	float soft = fwidth(p.x) * 1.2;
	float d = melt(oval(p - vec2(0.0, 0.58), vec2(0.80, 0.70)), block(p - vec2(0.0, -0.12), vec2(0.46, 0.34), 0.15), 0.14);
	vec2 e = vec2(m - 0.34, p.y - 0.42);
	e = mat2(vec2(0.96, 0.28), vec2(-0.28, 0.96)) * e;
	float holes = oval(e, vec2(0.25, 0.27));
	holes = min(holes, max(m * 1.6 + (p.y - 0.20), -0.02 - p.y) * 0.6);                              // nose
	float teeth = max(abs(p.y + 0.27) - 0.14, min(m, min(abs(m - 0.17), abs(m - 0.33))) - 0.022);
	float skull = max(d, -min(holes, teeth));
	vec2 b = p - vec2(0.0, -0.66);
	float one = bone(b, 1.0), two = bone(b, -1.0);
	vec3 gap = vec3(1.9, 1.85, 2.2), black_ = vec3(0.004, 0.002, 0.008);      // eyes and gaps are the white of the discharge
	vec3 c = gap;
	c = mix(c, black_, 1.0 - smoothstep(-soft, soft, one));
	c = mix(c, gap, 1.0 - smoothstep(0.05 - soft, 0.05 + soft, two));
	c = mix(c, black_, 1.0 - smoothstep(-soft, soft, two));
	c = mix(c, gap, 1.0 - smoothstep(0.07 - soft, 0.07 + soft, d));
	c = mix(c, black_, 1.0 - smoothstep(-soft, soft, skull));
	float there = (1.0 - smoothstep(0.05, 0.09 + soft, min(d, min(one, two)))) * head * fade;
	ALBEDO = mix(glow, c, there);
	ALPHA = max(glows, there);
}
"""
const BLADE := ["Blue steel", "Bright edge", "Fuller", "Silver bevel"]
const LONG := 16.0                   # the blade in the units of his bones, from the guard to the tip

var many := MultiMesh.new()
var bits: Array = []                  # [place, way, age, life, size, element, number, strength, rises]
var was_cutting := false
var flame: MeshInstance3D
var flame_look: ShaderMaterial
var burn_up := 0.0
var pillars: Array = []               # {d, f, life, back, front, was}
var lamp := OmniLight3D.new()
var zig := ImmediateMesh.new()
var zig_look: StandardMaterial3D
var zig_on := 0.0
var zig_n := 0
var chance := RandomNumberGenerator.new()
var shine := 0.0
var want := 0.0
var last_tip := Vector3.INF
var was_full := false
var dressed: Array = []               # [mesh, surface, its own paint]
var paints: Array[BaseMaterial3D] = []
var whoosh := AudioStreamPlayer.new()
static var made := {}                 # one shader each for all places

var kind := "fire"

static func _look(name: String, blend := "blend_mix") -> ShaderMaterial:
	if not made.has(name):
		var sh := Shader.new()
		var text: String = {"puff": PUFF, "flame": FLAME, "pillar": PILLAR, "shock": SHOCK, "skull": SKULL}[name]
		sh.code = MODE % blend + NOISE + FIRE_COLOR + text
		made[name] = sh
	var m := ShaderMaterial.new()
	m.shader = made[name]
	return m

func be(k: String) -> void:
	if k == kind or not DRESS.has(k): return
	kind = k
	zig_ways.clear()
	zig_n = 0
	last_tip = Vector3.INF
	burn_up = 0.0
	lamp.light_color = DRESS[k][4]
	was_full = true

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

func _add(at: Vector3, way: Vector3, life: float, size: float, strength: float, rises: float, source := "") -> void:
	if bits.size() >= MOST: bits.pop_front()
	var element := kind if source == "" else source
	var lift: float = DRESS[element][5]
	if lift < 1.0: way.y *= lift
	bits.append([at, way, 0.0, life, size, SPARK_KIND[element], chance.randf(), strength, rises * lift])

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
	var rests := kind == "bolt" and not cutting      # the Thunder Sword shows its lightning only while he strikes, however much it is charged (user 2027-01-01: the charged effect "auch wenn man es nicht benutzt, den bitte raus"); the gauge tells it
	if on and skel != null and skel.is_inside_tree():
		var b: Transform3D = skel.global_transform * skel.get_bone_global_pose(skel.find_bone("Blade"))
		var s := b.basis.get_scale().y
		var foot := b * Vector3(0, 1.5, 0)
		var tip := b * Vector3(0, LONG, 0)
		if last_tip == Vector3.INF or last_tip.distance_to(tip) > 60.0 * s:
			last_tip = tip
		if full and not was_full and not rests:             # the charge is there: it flares up once, also in the scabbard; no sound (user 2026-12-26)
			for i in 12: _add(foot.lerp(tip, chance.randf() * (1.0 if drawn else 0.25)) + _ball() * 0.8 * s, _ball() * 0.22 * s + Vector3.UP * 0.16 * s, chance.randf_range(16, 34), chance.randf_range(0.35, 0.7) * s, 1.0, 0.004 * s)
		if cutting:
			var count := 3 if great else 2
			if kind == "gaia" and great: count = 5
			for i in count:
				var at := last_tip.lerp(tip, chance.randf()).lerp(foot, chance.randf_range(0.0, 0.35)) + _ball() * 0.4 * s
				var drift := Vector3.UP * chance.randf_range(0.10, 0.20) + _ball() * 0.05
				var size := chance.randf_range(0.34, 0.56)
				if kind == "ice" or kind == "gaia":
					drift *= 1.8
					size *= 2.5 if great else 1.8
				_add(at, drift * s, chance.randf_range(14, 28), size * s, 1.0, 0.002 * s)
			want = 1.0 if great else 0.3
		elif full and drawn and not rests:
			want = 0.5
			if chance.randf() < 0.22: _add(foot.lerp(tip, chance.randf()) + _ball() * 0.6 * s, Vector3.UP * chance.randf_range(0.06, 0.16) * s + _ball() * 0.05 * s, chance.randf_range(16, 34), chance.randf_range(0.14, 0.26) * s, 1.0, 0.001 * s)
		elif full and not rests and chance.randf() < 0.16:  # in the scabbard: now and then a spark at the guard
			_add(foot + _ball() * 0.7 * s, _ball() * 0.05 * s + Vector3.UP * 0.12 * s, chance.randf_range(18, 32), chance.randf_range(0.20, 0.34) * s, 0.9, 0.0)
			want = 0.35
		was_cutting = cutting
		burn_up = move_toward(burn_up, 1.0 if (full and drawn) or (great and cutting) else 0.0, 0.10)
		zig_on = (1.0 if great or full else 0.45) if kind == "bolt" and cutting else 0.0
		_zigzag(foot, tip, s)
		flame.visible = burn_up > 0.01 and kind == "fire"
		if flame.visible:
			flame_look.set_shader_parameter("foot", foot)
			flame_look.set_shader_parameter("tip", tip)
			flame_look.set_shader_parameter("wide", 2.1 * s)
			flame_look.set_shader_parameter("strength", burn_up)
		last_tip = tip
		lamp.position = foot.lerp(tip, 0.6)
		lamp.omni_range = 26.0 * s
		var warm := 0.25 + (0.9 + 0.3 * sin(Time.get_ticks_msec() * 0.011) if full and not rests else 0.0) + (1.0 if great and cutting else 0.0)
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
func _zigzag(foot: Vector3, tip: Vector3, s: float) -> void:      # follow the swing, renew every third pass at rest
	zig.clear_surfaces()
	if zig_on <= 0.0: return
	zig_n += 1
	if was_cutting or zig_n % 3 == 1 or zig_ways.is_empty():
		zig_ways.clear()
		zig_ways.append(_bolt_way(foot, tip, 1.5 * s, 8))
		for k in (3 if zig_on >= 1.0 else 1):
			var from := foot.lerp(tip, chance.randf_range(0.3, 1.0))
			zig_ways.append(_bolt_way(from, from + (_ball().normalized() * chance.randf_range(3.0, 6.5) + (tip - foot).normalized() * 2.0) * s, 1.5 * s, 7))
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
	var skull := _look("skull")
	skull.set_shader_parameter("wide", tall * 1.75)
	skull.set_shader_parameter("up", tall * 0.52)
	skull.set_shader_parameter("near", half * 1.9)
	p.bones = _part(QuadMesh.new(), skull, 6)

# ---- the enemy: a pillar of flame, he himself a black shape in it -----------------------------------------------------------------
static var black: StandardMaterial3D
var fallen: Array = []                  # pillars of those who died in them
func strike(d: Dictionary, model: Node3D, at: Vector3, away: Vector3, half: float, tall: float, passes: int) -> void:
	whoosh.pitch_scale = {"fire": 1.0, "bolt": 2.6, "ice": 1.7, "gaia": 1.25}[kind]
	whoosh.play()
	if kind == "gaia":
		# Keep the victim visible through the upward spray.
		for i in 22:
			var start := at + Vector3(chance.randf_range(-half, half), chance.randf_range(0.0, tall), chance.randf_range(-half, half))
			_add(start, (Vector3.UP * 0.6 + _ball() * 0.21) * tall / 30.0, chance.randf_range(20, 42), tall * 0.056, 1.0, tall * 0.0004)
		return
	for i in 9: _add(at + Vector3.UP * tall * chance.randf(), (away * chance.randf_range(0.0, 1.2) + _ball() + Vector3.UP * 1.1) * tall * 0.042, chance.randf_range(24, 52), chance.randf_range(0.016, 0.032) * tall, 1.0, -0.0009 * tall)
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
		if chance.randf() < 0.25 * (1.0 - k): _add(p.at + Vector3(chance.randf_range(-8, 8), chance.randf_range(0, 40), chance.randf_range(-8, 8)) * p.size, (Vector3.UP * chance.randf_range(0.5, 1.2) + _ball() * 0.3) * p.size, chance.randf_range(20, 44), chance.randf_range(0.6, 1.1) * p.size, 1.0, 0.004 * p.size, p.kind)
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

func _shock(p: Dictionary, k: float) -> void:      # by turns: the white skull in the black shape, only the black shape
	_lightning(p, k)
	if not p.has("bones"): return
	p.bones.material_override.set_shader_parameter("head", 0.0 if int(p.f / 6.0) % 3 == 2 else 1.0)      # now and then his black shape alone, as there
	p.bones.material_override.set_shader_parameter("beat", p.f)
	p.bones.material_override.set_shader_parameter("life", k)
	p.bones.material_override.set_shader_parameter("at", p.at)
	p.bones.material_override.set_shader_parameter("shake", 0.10 if int(p.f / 2.0) % 2 == 0 else -0.10)

func _frost(p: Dictionary, k: float) -> void:
	p.ice.global_position = p.at
	for c in p.ice.get_children():
		var t := clampf((p.f - float(c.get_meta("late"))) / 9.0, 0.0, 1.0)
		c.scale = Vector3(lerpf(0.5, 1.0, t), maxf(0.01, t * t * (3.0 - 2.0 * t)), lerpf(0.5, 1.0, t)) * (1.0 if k < 0.86 else maxf(0.01, 1.0 - (k - 0.86) / 0.14))
	if p.f == floorf(p.life * 0.86):
		for i in 16: _add(p.at + Vector3(chance.randf_range(-10, 10), chance.randf_range(2, 34), chance.randf_range(-10, 10)) * p.size, (_ball() * 1.3 + Vector3.UP * -0.5) * p.size, chance.randf_range(14, 30), chance.randf_range(0.5, 1.1) * p.size, 1.0, 0.03, p.kind)

# ---- all of it, one pass ----------------------------------------------------------------------------------------------------
func step() -> void:
	_pillars_step()
	var k := 0
	var left: Array = []
	for e in bits:
		e[2] += 1.0
		if e[2] >= e[3]: continue
		e[1] = e[1] * 0.94 + Vector3.UP * e[8]
		e[0] += e[1]
		left.append(e)
		var age: float = e[2] / e[3]
		var size: float = e[4] * lerpf(1.0, 0.4, age)
		var up: Vector3 = (e[1].normalized() if e[1].length() > 0.001 else Vector3.UP)
		var side := up.cross(Vector3(0.31, 0.12, 0.94)).normalized()
		many.set_instance_transform(k, Transform3D(Basis(side * size, up * size * (2.2 if e[5] in [1, 3] else 1.0), side.cross(up)), e[0]))
		many.set_instance_custom_data(k, Color(age, e[6], e[5], e[7] * smoothstep(0.0, 0.12, age) * (1.0 - smoothstep(0.75, 1.0, age))))
		k += 1
	bits = left
	many.visible_instance_count = k
