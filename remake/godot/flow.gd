extends RefCounted
# Falling water and lava (2026-12-23): a model whose material is named flow_water / flow_lava (recipes/big_things.py) gets this moving picture instead of its still one.
# main.gd _lit calls fit() for every model it loads, as lamp.gd.
const CODE := """
shader_type spatial;
render_mode cull_disabled;
uniform vec3 deep : source_color;
uniform vec3 mid : source_color;
uniform vec3 light : source_color;
uniform float glow;
uniform float speed;
uniform float rough;
float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h21(i), h21(i + vec2(1.0, 0.0)), f.x), mix(h21(i + vec2(0.0, 1.0)), h21(i + vec2(1.0, 1.0)), f.x), f.y);
}
void vertex() {       // the skin of the fall breathes a little
	VERTEX += NORMAL * 0.5 * sin(UV.x * 21.0 + UV.y * 9.0 + TIME * speed * 3.0);
}
void fragment() {
	// UV: 1 = 32 units across, 1 = 64 units up. Long strands that run down, two layers at different speeds, bright foam where they meet
	float t = TIME * speed;
	vec2 p = vec2(UV.x * 9.0, -UV.y * 5.0);
	float bend = noise(vec2(UV.x * 4.0, UV.y * 5.0 + t * 0.6)) * 0.9;
	float a = noise(vec2(p.x + bend, p.y * 0.55 - t * 1.5));
	float b = noise(vec2(p.x * 2.1 - bend, p.y * 0.9 - t * 2.2 + 7.0));
	float body = a * 0.65 + b * 0.35;
	float foam = smoothstep(0.60, 0.82, noise(vec2(p.x * 1.7 + bend, p.y * 1.3 - t * 1.9 + 3.0)) * 0.6 + b * 0.5);
	vec3 c = mix(deep, mid, smoothstep(0.22, 0.62, body));
	c = mix(c, light, foam * 0.85);
	ALBEDO = c;
	EMISSION = c * glow * (0.55 + 0.9 * body);
	ROUGHNESS = mix(rough, 0.7, foam);
}
"""
const LOOK := {
	"flow_water": {"deep": Color(0.05, 0.16, 0.55), "mid": Color(0.16, 0.40, 0.92), "light": Color(0.90, 0.96, 1.0), "glow": 0.10, "speed": 1.0, "rough": 0.12},
	"flow_lava": {"deep": Color(0.62, 0.05, 0.01), "mid": Color(1.0, 0.34, 0.03), "light": Color(1.0, 0.85, 0.36), "glow": 1.1, "speed": 0.32, "rough": 0.6}}
static var shader: Shader
# A clear jet of water (2026-12-23, fountain lady of room 638): material flow_stream on a tube, v runs with the water; the empty node Splash_0 = where it hits: rings on the water and drops that jump up
const STREAM := """
shader_type spatial;
render_mode cull_disabled, depth_draw_always, shadows_disabled;
float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h21(i), h21(i + vec2(1.0, 0.0)), f.x), mix(h21(i + vec2(0.0, 1.0)), h21(i + vec2(1.0, 1.0)), f.x), f.y);
}
float ring(vec2 p) { return mix(noise(p), noise(p - vec2(8.0, 0.0)), smoothstep(6.0, 8.0, p.x)); }      // closes round the jet
varying float way;
void vertex() {       // the longer it falls, the more the jet trembles and swells in knots that travel down
	way = UV.y;
	float a = UV.x * 6.2832;
	float knots = sin(UV.y * 17.0 - TIME * 21.0) * 0.5 + sin(UV.y * 29.0 - TIME * 33.0 + a) * 0.3;
	VERTEX += NORMAL * knots * 0.20 * smoothstep(0.35, 2.6, UV.y);
	VERTEX.x += sin(UV.y * 5.0 - TIME * 9.0) * 0.10 * smoothstep(0.6, 2.8, UV.y);
}
void fragment() {
	float u = UV.x * 8.0;
	float t = TIME * 3.4;
	float a = ring(vec2(u, UV.y * 1.6 - t));                                  // long strands
	float b = ring(vec2(mod(u + 3.0, 8.0), UV.y * 4.5 - t * 1.9));            // small bright flakes
	float strand = smoothstep(0.45, 0.80, a);
	float flake = smoothstep(0.66, 0.90, b) * smoothstep(0.2, 1.6, way);
	float rim = pow(1.0 - abs(dot(normalize(NORMAL), normalize(VIEW))), 1.6);
	ALBEDO = mix(vec3(0.30, 0.56, 0.78), vec3(0.94, 0.98, 1.0), clamp(strand * 0.45 + flake + rim * 0.65, 0.0, 1.0));
	ALPHA = clamp(0.20 + strand * 0.22 + flake * 0.55 + rim * 0.55, 0.0, 0.92);
	ROUGHNESS = 0.04; SPECULAR = 0.8;
	EMISSION = ALBEDO * 0.06;
}
"""
const RINGS := """
shader_type spatial;
render_mode cull_disabled, depth_draw_never, shadows_disabled;
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float wob = sin(atan(p.y, p.x) * 5.0 + TIME * 2.0) * 0.012;
	float w = 0.0;
	for (int i = 0; i < 3; i++) {
		float k = fract(TIME * 0.62 + float(i) / 3.0);
		w += smoothstep(0.055, 0.0, abs(r + wob - k)) * (1.0 - k) * (1.0 - k);
	}
	float churn = smoothstep(0.24, 0.05, r) * (0.55 + 0.45 * sin(TIME * 23.0 + r * 60.0));
	ALBEDO = vec3(0.92, 0.97, 1.0);
	ALPHA = clamp(w * 0.8 + churn * 0.6, 0.0, 0.9) * smoothstep(1.0, 0.85, r);
	ROUGHNESS = 0.1;
}
"""
# The waterfalls of the shrines (2026-12-23, lib/cavekit.py waterfall; user on the first ribbon: 'sieht noch nicht so gut aus'): four materials for one fall.  UV: 1 = 32 units across, 1 = 64 units of the water's way, v grows downwards.
# flow_fall = the full sheet, flow_veil = loose ribbons before it, flow_spray = domes of spray at the foot, flow_foam = foam that runs outwards on the water.
const FALL := """
shader_type spatial;
//MODE
uniform int part;
uniform vec3 seer = vec3(0.0, -9999.0, 0.0);      // where he stands in the world: a fall between the lens and him opens (192: it hid him wholly)
varying vec3 world_at;
varying vec2 q;            // x across, y = the way of the water down (glb files turn v round)
varying vec3 pos;
float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h21(i), h21(i + vec2(1.0, 0.0)), f.x), mix(h21(i + vec2(0.0, 1.0)), h21(i + vec2(1.0, 1.0)), f.x), f.y);
}
// strands: the water falls faster and faster, so the marks get longer on their way down
float way(float v) { return 2.6 * sqrt(v + 0.06); }
float strands(vec2 uv) {
	float w = way(uv.y);
	float t = TIME;
	float bend = (noise(vec2(uv.x * 5.0, w * 1.4 - t * 1.1)) - 0.5) * 0.10;
	float a = noise(vec2((uv.x + bend) * 13.0, w * 1.7 - t * 2.3));
	float b = noise(vec2((uv.x + bend) * 31.0 + 7.0, w * 2.9 - t * 3.7));
	float c = noise(vec2(uv.x * 74.0 + 3.0, w * 5.2 - t * 5.6));
	return a * 0.48 + b * 0.32 + c * 0.20;
}
void vertex() {
	q = vec2(UV.x, 1.0 - UV.y);
	pos = VERTEX;
	if (part == 0) { VERTEX += NORMAL * (noise(vec2(q.x * 9.0, way(q.y) * 2.2 - TIME * 2.6)) - 0.5) * 1.3 * smoothstep(0.15, 0.6, q.y); }
	if (part == 1) { VERTEX += NORMAL * (noise(vec2(q.x * 3.0, way(q.y) * 2.0 - TIME * 2.9)) - 0.4) * 1.8; VERTEX.x += (noise(vec2(floor(q.x) * 5.3, way(q.y) * 1.5 - TIME * 1.9)) - 0.5) * 1.6; }
	if (part == 2) { VERTEX += NORMAL * (noise(vec2(q.x * 3.0, q.y * 2.0 - TIME * 1.6)) - 0.3) * 3.2; }
	world_at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	float t = TIME;
	if (seer.y > -9000.0) {
		vec3 see = seer + vec3(0.0, 1.0, 0.0) - CAMERA_POSITION_WORLD;
		float on = clamp(dot(world_at - CAMERA_POSITION_WORLD, see) / max(dot(see, see), 0.01), 0.0, 1.0);
		float open = (1.0 - smoothstep(2.4, 3.8, distance(world_at, CAMERA_POSITION_WORLD + see * on))) * (1.0 - smoothstep(0.93, 1.0, on));
		if (open > fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))))) { discard; }
	}
	SPECULAR = 0.6;
	if (part == 0) {
		float s = strands(q);
		float e = 0.012;
		float slope = strands(q + vec2(e, 0.0)) - s;
		float air = smoothstep(0.1, 1.5, q.y);                                  // more and more air in it
		vec3 c = mix(vec3(0.010, 0.085, 0.20), vec3(0.06, 0.34, 0.56), smoothstep(0.28, 0.60, s));
		float white = smoothstep(0.62 - 0.12 * air, 0.80 - 0.08 * air, s);
		c = mix(c, vec3(0.86, 0.95, 1.0), white * (0.55 + 0.35 * air));
		float lip = smoothstep(0.30, 0.16, abs(q.y - 0.26));                      // the bright edge where it tips over
		c = mix(c, vec3(0.45, 0.74, 0.90), lip * 0.35 * smoothstep(0.35, 0.7, s));
		ALBEDO = c;
		NORMAL = normalize(NORMAL + TANGENT * slope * -5.0);
		ROUGHNESS = mix(0.24, 0.6, white);
		SPECULAR = 0.35;
		EMISSION = c * (0.05 + 0.10 * white);
	}
	if (part == 1) {
		float x = fract(q.x);
		vec2 o = vec2(q.x * 0.16 + floor(q.x) * 0.37, q.y);
		float s = strands(o);
		float side = smoothstep(0.0, 0.34, x) * smoothstep(1.0, 0.66, x);
		ALBEDO = mix(vec3(0.40, 0.70, 0.88), vec3(0.95, 0.99, 1.0), smoothstep(0.45, 0.72, s));
		ALPHA = side * smoothstep(0.42, 0.74, s) * 0.85;
		ROUGHNESS = 0.3;
		EMISSION = ALBEDO * 0.08;
	}
	if (part == 2) {          // spray: soft clouds that rise and thin out
		float a = noise(vec2(pos.x * 0.17 + pos.z * 0.11, pos.y * 0.20 - t * 1.5));
		float b = noise(vec2(pos.x * 0.43 + 9.0, pos.y * 0.46 + pos.z * 0.3 - t * 2.3));
		float c = noise(vec2(pos.x * 1.1 + 4.0, pos.y * 1.1 - t * 3.6));
		float s = a * 0.5 + b * 0.32 + c * 0.18;
		ALBEDO = vec3(0.91, 0.97, 1.0);
		ALPHA = smoothstep(0.22 + 0.42 * q.y, 0.95, s) * pow(clamp(1.0 - q.y, 0.0, 1.0), 0.8) * 0.80 * smoothstep(0.0, 0.7, abs(dot(normalize(NORMAL), normalize(VIEW))));
		ROUGHNESS = 1.0;
		EMISSION = ALBEDO * 0.10;
	}
	if (part == 3) {          // foam on the water: boils under the fall, breaks into flakes and rings further out
		float w = 1.0 - q.y;
		float a = noise(vec2(q.x * 9.0, w * 4.0 - t * 0.9));
		float b = noise(vec2(q.x * 23.0 + 3.0, w * 9.0 - t * 1.3));
		float c = noise(pos.xz * 0.9 + vec2(t * 0.7, -t * 0.5));
		float s = a * 0.40 + b * 0.32 + c * 0.28;
		ALBEDO = mix(vec3(0.62, 0.84, 0.94), vec3(0.95, 0.99, 1.0), smoothstep(0.5, 0.7, s));
		ALPHA = smoothstep(0.34 + 0.34 * w, 0.62 + 0.30 * w, s) * smoothstep(1.0, 0.72, w) * 0.85;
		ROUGHNESS = 0.6;
	}
}
"""
const FALLS := ["flow_fall", "flow_veil", "flow_spray", "flow_foam"]
static var falls: Array[Shader] = []
static var fall_mats: Array = []        # weak: the falls that are there at the moment
static func _fall(part: int) -> ShaderMaterial:
	if falls.is_empty():
		for k in 4:
			var h := Shader.new()
			h.code = FALL.replace("//MODE", "render_mode cull_disabled;" if k == 0 else "render_mode cull_disabled, depth_draw_never, shadows_disabled;")
			falls.append(h)
	var m := ShaderMaterial.new()
	m.shader = falls[part]
	m.set_shader_parameter("part", part)
	m.render_priority = part
	fall_mats = fall_mats.filter(func(w): return w.get_ref() != null)
	fall_mats.append(weakref(m))
	return m
# The sea (2026-12-23, harbour of Mercator): material flow_sea on a flat piece (recipes/harbour_ground.py Sea_128). Everything is reckoned from the place in the world, so pieces join without a seam.
# Colours and the short level glints after the drawing of 641; foam wherever something stands in the water (depth picture); near the wall one sees a little way down.
const SEA := """
shader_type spatial;
render_mode cull_back, depth_draw_always, specular_schlick_ggx;
uniform vec3 deep_c : source_color = vec3(0.053, 0.283, 0.403);
uniform vec3 mid_c : source_color = vec3(0.160, 0.424, 0.537);
uniform vec3 swell_c : source_color = vec3(0.206, 0.485, 0.576);
uniform vec3 glint_c : source_color = vec3(0.349, 0.808, 0.955);
uniform float current = 0.0;          // brooks: units per second along the bed (direction in the UVs, lib/groundkit.py current); 0 = standing water
uniform float calm = 1.0;             // 1 = open sea, less = moat, pond
uniform sampler2D level : filter_linear, repeat_disable;
uniform vec4 level_box;               // z > 0: the height of the water changes over the map (landscape.gd)
uniform float level_base = 0.0;
uniform vec2 drift = vec2(0.0);       // units: the place on the common map (landscape.gd), so the waves go on where the next room begins
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap, repeat_disable;
varying vec3 at;            // place in units of the game (16 = one cell)
varying vec2 along;
varying float unit;         // size of such a unit in the world
varying float marsh;        // 1 = the dull green water of the swamp (landscape.gd level)
float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h21(i), h21(i + vec2(1.0, 0.0)), f.x), mix(h21(i + vec2(0.0, 1.0)), h21(i + vec2(1.0, 1.0)), f.x), f.y);
}
float swell(vec2 p) {       // long low waves
	return sin(p.y * 0.105 + sin(p.x * 0.031) * 1.3 + TIME * 0.80) * 0.55 + sin(p.y * 0.061 - p.x * 0.043 + TIME * 0.57) * 0.45;
}
float ripple(vec2 p) {      // small ones, drawn out along the crests
	return noise(vec2(p.x * 0.085 + TIME * 0.20, p.y * 0.30 + TIME * 0.85)) * 0.6 + noise(vec2(p.x * 0.19 - TIME * 0.32, p.y * 0.62 - TIME * 0.62)) * 0.4;
}
vec2 turned(vec2 q) { return vec2(q.x - q.y, q.x + q.y) * 0.70711; }     // crests run level across the picture as drawn
vec2 glints(vec2 p) {
	float glint = 0.0;
	float spark = 0.0;
	for (int k = 0; k < 2; k++) {
		vec2 q = p / vec2(17.0, 8.5) + float(k) * vec2(0.5, 0.37) + vec2(TIME * 0.030, TIME * 0.045);
		vec2 f = floor(q);
		float a = h21(f + float(k) * 7.0);
		vec2 o = (fract(q) - vec2(0.30 + 0.40 * a, 0.30 + 0.40 * h21(f + 3.1))) * vec2(17.0, 8.5);
		o.y += sin(o.x * 0.7 + a * 6.0) * 0.35;
		float on = smoothstep(0.25, 0.8, sin(TIME * (0.7 + a) + a * 40.0));
		float len = 1.6 + 2.6 * h21(f + 9.7);
		glint += on * smoothstep(1.0, 0.55, length(vec2(o.x / len, o.y / 0.50)));
		spark += on * smoothstep(0.42, 0.12, length(o - vec2(len + 0.9, -0.7)));
	}
	return vec2(glint, spark);
}
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	unit = length(MODEL_MATRIX[0].xyz);
	at = w / unit + vec3(drift.x, 0.0, drift.y);
	along = UV * 2.0 - 1.0;
	marsh = 0.0;
	VERTEX.y += swell(turned(at.xz)) * 0.55 * calm;
	if (level_box.z > 0.0) {
		vec2 l = textureLod(level, (at.xz - level_box.xy) / level_box.zw, 0.0).rg;
		float up = l.x - level_base;
		marsh = l.y;
		VERTEX.y += up;
		at.y += up;      // the foam is reckoned from it
	}
}
void fragment() {
	vec3 deep_ = mix(deep_c, vec3(0.0052, 0.0194, 0.0124), marsh);
	vec3 mid_ = mix(mid_c, vec3(0.0137, 0.0467, 0.0246), marsh);
	vec3 swell_ = mix(swell_c, vec3(0.0194, 0.0685, 0.0509), marsh);
	vec3 glint_ = mix(glint_c, vec3(0.0946, 0.3185, 0.8880), marsh);
	vec2 p = turned(at.xz);
	float s = swell(p);
	float e = 0.9;
	// a current: the picture is carried along the bed, twice, half a round apart, and each copy is faded out while it jumps back
	float flows = current * length(along);
	float beat = TIME * 0.38;
	float a0 = fract(beat);
	float a1 = fract(beat + 0.5);
	float turn = abs(a0 * 2.0 - 1.0);
	vec2 q0 = at.xz - along * current * (a0 - 0.5) / 0.38;
	vec2 q1 = at.xz - along * current * (a1 - 0.5) / 0.38;
	vec2 p0 = turned(q0);
	vec2 p1 = turned(q1);
	float r0 = ripple(p0);
	vec2 g = vec2(ripple(p0 + vec2(e, 0.0)) - r0, ripple(p0 + vec2(0.0, e)) - r0) / e;
	if (flows > 0.0) {
		float r1 = ripple(p1);
		g = mix(g, vec2(ripple(p1 + vec2(e, 0.0)) - r1, ripple(p1 + vec2(0.0, e)) - r1) / e, turn);
		r0 = mix(r0, r1, turn);
	}
	g += vec2(0.0, swell(p + vec2(0.0, e)) - s) / e * 0.35;
	g = vec2(g.x + g.y, g.y - g.x) * 0.70711;                               // back into the world
	float dist = length(VERTEX);
	vec3 n = normalize(vec3(-g.x * 0.62, 1.0, -g.y * 0.62));
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	// what lies behind the water: how far below its surface
	vec2 bend = g * 0.010 / max(1.0, dist * 0.10);
	float d = texture(depth_tex, SCREEN_UV + bend).r;
	vec4 v = INV_PROJECTION_MATRIX * vec4((SCREEN_UV + bend) * 2.0 - 1.0, d, 1.0);
	v.xyz /= v.w;
	if (v.z > VERTEX.z) {                                                    // something before the water: do not mirror it into it
		bend = vec2(0.0);
		d = texture(depth_tex, SCREEN_UV).r;
		v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, d, 1.0);
		v.xyz /= v.w;
	}
	vec3 behind = (INV_VIEW_MATRIX * vec4(v.xyz, 1.0)).xyz / unit;
	float deep = max(0.0, at.y - behind.y);
	// the two blues of the drawing in level bands
	float band = smoothstep(0.30, 0.74, r0 + s * 0.06);
	vec3 c = mix(deep_, mid_, band);
	c = mix(c, swell_, smoothstep(0.45, 1.0, s) * 0.35);
	// short glints, each in its own field, come and go
	vec2 lights = glints(p0);
	if (flows > 0.0) { lights = mix(lights, glints(p1), turn); }
	float glint = lights.x;
	float spark = lights.y;
	float near = smoothstep(60.0, 18.0, dist);
	c = mix(c, glint_, clamp(glint, 0.0, 1.0) * 0.80 * near);
	c = mix(c, vec3(0.80, 0.92, 0.96), clamp(spark, 0.0, 1.0) * 0.6 * near);
	vec3 below = texture(screen_tex, SCREEN_UV + bend).rgb * vec3(0.50, 0.80, 0.88);
	c = mix(below, c, smoothstep(0.0, 13.0, deep) * 0.75 + 0.25);
	// foam: a light line at the wall that breathes, loose flakes before it
	float lap = 0.7 + 0.8 * calm + 0.9 * calm * sin(TIME * 1.15 + noise(at.xz * 0.09) * 6.0) + 0.5 * s;
	float flakes = noise(q0 * 0.55 + vec2(TIME * 0.45, -TIME * 0.32)) * 0.6 + noise(q0 * 1.35 - TIME * 0.35) * 0.4;
	if (flows > 0.0) { flakes = mix(flakes, noise(q1 * 0.55 + vec2(TIME * 0.45, -TIME * 0.32)) * 0.6 + noise(q1 * 1.35 - TIME * 0.35) * 0.4, turn); }
	float foam = smoothstep(lap, lap * 0.45, deep + (flakes - 0.5) * 1.6);
	foam = max(foam, smoothstep(0.58, 0.72, flakes) * smoothstep(5.5 + lap, 1.0, deep) * 0.75);
	c = mix(c, vec3(0.62, 0.86, 0.93), clamp(foam, 0.0, 1.0) * 0.88);
	ALBEDO = c * 0.66;                      // part of the colour shines by itself: the shadow of the ship stays blue-green water, no violet hole
	EMISSION = c * 0.30;
	ROUGHNESS = mix(0.24, 0.8, clamp(foam, 0.0, 1.0));
	SPECULAR = 0.26;
}
"""
# Bare earth between the cobbles of the harbour (2026-12-23): material harbour_earth, UV.x = how high the earth stands, `heights` = height of the cobbles, laid on by the place in the world exactly as they are
const EARTH := """
shader_type spatial;
render_mode depth_draw_never, shadows_disabled;
uniform sampler2D earth : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D heights : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 w;
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float h = texture(heights, w.xz * 0.25).r;
	vec3 c = texture(earth, w.xz * 0.5).rgb;
	float grain = dot(c, vec3(0.4)) - 0.12;
	float over = UV.x + grain * 0.35 * smoothstep(0.0, 0.3, UV.x) - h;      // earth above the stone here
	ALPHA = smoothstep(-0.03, 0.05, over) * smoothstep(0.02, 0.16, UV.x);
	float e = 0.004;                                                       // small bumps from the picture itself
	float gx = dot(texture(earth, w.xz * 0.5 + vec2(e, 0.0)).rgb - c, vec3(0.6));
	float gz = dot(texture(earth, w.xz * 0.5 + vec2(0.0, e)).rgb - c, vec3(0.6));
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(-gx * 3.0, 1.0, -gz * 3.0)), 0.0)).xyz);
	ALBEDO = c * mix(0.45, 1.0, smoothstep(0.0, 0.45, over));              // damp and dark where it touches the stones
	ROUGHNESS = 1.0;
	SPECULAR = 0.1;
}
"""
const WORLD := {"harbour_cobble": 0.25, "city_brick": 0.25, "city_brick_wet": 0.25, "town_dirt": 0.125, "town_grass": 0.125, "route_rock": 0.125, "route_rock_deep": 0.125, "beach_sand": 0.125}      # pictures per cell of the world: 0.25 = one picture on 4 cells (64 units)
static var earth: Shader
static var sea: Shader
static var stream: Shader
static var rings: Shader

static func _splash(model: Node3D, at: Transform3D) -> void:
	if rings == null:
		rings = Shader.new()
		rings.code = RINGS
	var q := PlaneMesh.new()
	q.size = Vector2(22, 22)
	var rm := ShaderMaterial.new()
	rm.shader = rings
	q.material = rm
	var n := MeshInstance3D.new()
	n.mesh = q
	n.position = at.origin + Vector3(0, 0.75, 0)
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	model.add_child(n)
	var drop := SphereMesh.new()
	drop.radius = 0.30
	drop.height = 0.75
	drop.radial_segments = 6
	drop.rings = 3
	var dm := StandardMaterial3D.new()
	dm.albedo_color = Color(0.86, 0.95, 1.0, 0.75)
	dm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	dm.roughness = 0.05
	drop.material = dm
	var c := CPUParticles3D.new()
	c.mesh = drop
	c.amount = 34
	c.lifetime = 0.55
	c.lifetime_randomness = 0.4
	c.local_coords = true                # everything in the units of the model
	c.position = at.origin + Vector3(0, 0.6, 0)
	c.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	c.emission_sphere_radius = 0.7
	c.direction = Vector3.UP
	c.spread = 42.0
	c.initial_velocity_min = 10.0
	c.initial_velocity_max = 24.0
	c.gravity = Vector3(0, -78, 0)
	c.scale_amount_min = 0.5
	c.scale_amount_max = 1.2
	c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	c.preprocess = 1.0
	model.add_child(c)

# floor and blocks of the waterfall shrine (lib/cavekit.py dome_mat): depth in hundredths of the picture (64 units); the height picture lies beside the room models
const RELIEF := {"cave_floor": 3.6, "cave_block": 3.4, "cave_plates": 1.5, "cave_rock": 1.3, "cave_moss": 1.5, "cave_course": 3.0, "cave_crag": 2.4}
# Flowers (user 2026-12-24: 'die Blumen sollten sich leicht bewegen, wenn man hindurchlaeuft'): stems bend away from Nigel, swing while he walks and come back; a breath of wind always
const FLOWER := """
shader_type spatial;
render_mode cull_disabled;
uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_enable;
uniform vec4 tint : source_color = vec4(1.0);
uniform float tall = 14.0;            // height of the plant in units, the foot stands still
uniform vec4 walker = vec4(0.0, -999.0, 0.0, 0.0);      // his feet in the world
uniform vec2 trail;                   // where they were a moment ago (a soft spring), as in landscape.gd BLADES
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float unit = length(MODEL_MATRIX[1].xyz);
	float bend = pow(clamp((VERTEX.y - 1.4) / tall, 0.0, 1.0), 1.4);
	float own = fract(sin(dot(floor(w.xz / unit / 5.0), vec2(12.9, 78.2))) * 4375.5) * 6.28;      // every bunch in its own time
	vec2 push = vec2(0.0);
	vec2 along = (walker.xz - trail) / unit;      // the way his legs just brushed through: what stands beside it leans with him and swings back, no ring round him (user 2026-12-25: 'sieht komisch aus, wie sich die Blumen um Nigel herum bewegen')
	float went = length(along);
	if (went > 0.4) {
		vec2 dir = along / went;
		vec2 to = (w.xz - trail) / unit;
		float t = clamp(dot(to, dir), 0.0, went);
		float beside = dot(to - dir * t, vec2(-dir.y, dir.x));
		float near = smoothstep(9.5, 2.5, length(to - dir * t)) * smoothstep(0.0, 9.0, went) * step(abs(w.y - walker.y) / unit, 26.0);
		push = (dir * 0.55 + vec2(-dir.y, dir.x) * clamp(beside / 5.0, -1.0, 1.0) * 0.45) * near * 4.2;
	}
	push += vec2(sin(TIME * 1.5 + own + w.x), sin(TIME * 1.1 + own)) * 0.35;
	vec3 off = vec3(push.x, -length(push) * 0.30, push.y) * bend * unit;
	VERTEX += inverse(mat3(MODEL_MATRIX)) * off;
}
void fragment() {
	ALBEDO = texture(tex, UV).rgb * tint.rgb;
	ROUGHNESS = 0.8;
}
"""
static var flower: Shader
static var flora := {}
static var spring := Vector2(1e9, 1e9)
static func walk(at: Vector3, speed: float) -> void:      # massan.gd, every picture
	var here := Vector2(at.x, at.z)
	var tree := Engine.get_main_loop() as SceneTree
	spring = here if spring.distance_to(here) > 4.0 else spring.lerp(here, 1.0 - exp(-tree.root.get_process_delta_time() * 7.0))
	for k in flora:
		flora[k].set_shader_parameter("trail", spring)
		flora[k].set_shader_parameter("walker", Vector4(at.x, at.y, at.z, speed))
	for w in fall_mats: if w.get_ref() != null: w.get_ref().set_shader_parameter("seer", at)
static func _flower(old: StandardMaterial3D, tall: float) -> ShaderMaterial:
	var key := "%s %.0f" % [old.resource_name, tall]
	if not flora.has(key):
		if flower == null:
			flower = Shader.new()
			flower.code = FLOWER
		var f := ShaderMaterial.new()
		f.shader = flower
		f.set_shader_parameter("tex", old.albedo_texture)
		f.set_shader_parameter("tint", old.albedo_color)
		f.set_shader_parameter("tall", tall)
		flora[key] = f
	return flora[key]
static var heights := {}
static func _height(name: String) -> Texture2D:
	if not heights.has(name):
		var f: String = preload("res://where.gd").assets().path_join("dungeon_rooms/%s_h.png" % name)
		heights[name] = null
		if FileAccess.file_exists(f):
			var img := Image.load_from_file(f)
			img.generate_mipmaps()
			heights[name] = ImageTexture.create_from_image(img)
	return heights[name]

static func fit(model: Node3D) -> void:
	for n in model.find_children("Splash_*", "Node3D", true, false):
		if n.get_class() == "Node3D":
			var x: Transform3D = n.transform
			var up: Node = n.get_parent()
			while up != null and up != model:
				x = (up as Node3D).transform * x
				up = up.get_parent()
			_splash(model, x)
	for m in model.find_children("*", "MeshInstance3D", true, false):
		if m.mesh == null:
			continue
		for i in m.mesh.get_surface_count():
			var old: Material = m.mesh.surface_get_material(i)
			if old != null and old.resource_name in FALLS:
				m.set_surface_override_material(i, _fall(FALLS.find(old.resource_name)))
				if old.resource_name != "flow_fall" and m.mesh.get_surface_count() == 1:
					m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				continue
			if old != null and old.resource_name == "flow_stream":
				if stream == null:
					stream = Shader.new()
					stream.code = STREAM
				var j := ShaderMaterial.new()
				j.shader = stream
				m.set_surface_override_material(i, j)
				continue
			if old != null and (old.resource_name == "flow_sea" or old.resource_name in ["flow_moat", "flow_brook", "flow_swamp", "flow_cave", "flow_nole", "flow_crypt", "flow_tunnel", "flow_well"]):
				if sea == null:
					sea = Shader.new()
					sea.code = SEA
				var w := ShaderMaterial.new()
				w.shader = sea
				if old.resource_name == "flow_moat":            # the royal blue of moat and pond in room 632
					w.set_shader_parameter("deep_c", Color(0.03, 0.15, 0.48))
					w.set_shader_parameter("mid_c", Color(0.08, 0.30, 0.74))
					w.set_shader_parameter("swell_c", Color(0.10, 0.36, 0.78))
					w.set_shader_parameter("glint_c", Color(0.45, 0.76, 1.0))
					w.set_shader_parameter("calm", 0.25)
				if old.resource_name == "flow_swamp":           # the swamp before the shrine (431 .. 433): dull green, blue where the sky lies on it
					w.set_shader_parameter("deep_c", Color(0.060, 0.150, 0.115))
					w.set_shader_parameter("mid_c", Color(0.120, 0.240, 0.170))
					w.set_shader_parameter("swell_c", Color(0.150, 0.290, 0.250))
					w.set_shader_parameter("glint_c", Color(0.34, 0.60, 0.95))
					w.set_shader_parameter("calm", 0.12)
				if old.resource_name == "flow_cave":            # deep blue water inside the waterfall shrine
					w.set_shader_parameter("deep_c", Color(0.010, 0.060, 0.150))
					w.set_shader_parameter("mid_c", Color(0.030, 0.170, 0.330))
					w.set_shader_parameter("swell_c", Color(0.050, 0.250, 0.420))
					w.set_shader_parameter("glint_c", Color(0.35, 0.80, 0.95))
					w.set_shader_parameter("calm", 0.25)
				if old.resource_name == "flow_crypt":           # the lake under Mercator (647, 38): slate blue with a touch of violet
					w.set_shader_parameter("deep_c", Color(0.060, 0.110, 0.230))
					w.set_shader_parameter("mid_c", Color(0.170, 0.215, 0.400))
					w.set_shader_parameter("swell_c", Color(0.240, 0.275, 0.470))
					w.set_shader_parameter("glint_c", Color(0.66, 0.70, 0.94))
					w.set_shader_parameter("calm", 0.10)
				if old.resource_name == "flow_nole":            # the river under King Nole's cave: dark teal, fast
					w.set_shader_parameter("deep_c", Color(0.012, 0.085, 0.100))
					w.set_shader_parameter("mid_c", Color(0.030, 0.200, 0.220))
					w.set_shader_parameter("swell_c", Color(0.060, 0.290, 0.310))
					w.set_shader_parameter("glint_c", Color(0.40, 0.82, 0.95))
					w.set_shader_parameter("calm", 0.25)
					w.set_shader_parameter("current", 30.0)
				if old.resource_name == "flow_well":            # the basins in the well of Destel (287 289): royal blue as drawn, calm
					w.set_shader_parameter("deep_c", Color(0.008, 0.055, 0.175))
					w.set_shader_parameter("mid_c", Color(0.022, 0.110, 0.290))
					w.set_shader_parameter("swell_c", Color(0.050, 0.180, 0.370))
					w.set_shader_parameter("glint_c", Color(0.35, 0.75, 0.92))
					w.set_shader_parameter("calm", 0.22)
				if old.resource_name == "flow_tunnel":          # the pools under the Greenmaze (576 583): teal as drawn, measured 0,72,72 / 36,108,144
					w.set_shader_parameter("deep_c", Color(0.012, 0.150, 0.165))
					w.set_shader_parameter("mid_c", Color(0.030, 0.290, 0.330))
					w.set_shader_parameter("swell_c", Color(0.070, 0.400, 0.470))
					w.set_shader_parameter("glint_c", Color(0.45, 0.85, 1.0))
					w.set_shader_parameter("calm", 0.3)
				if old.resource_name == "flow_brook":           # streams between the towns, as drawn in 424
					w.set_shader_parameter("deep_c", Color(0.04, 0.27, 0.47))
					w.set_shader_parameter("mid_c", Color(0.12, 0.43, 0.62))
					w.set_shader_parameter("swell_c", Color(0.18, 0.50, 0.66))
					w.set_shader_parameter("glint_c", Color(0.50, 0.86, 1.0))
					w.set_shader_parameter("calm", 0.3)
					w.set_shader_parameter("current", 17.0)
				m.set_surface_override_material(i, w)
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				continue
			if old is StandardMaterial3D and old.resource_name == "harbour_earth":
				if earth == null:
					earth = Shader.new()
					earth.code = EARTH
				var b := ShaderMaterial.new()
				b.shader = earth
				b.set_shader_parameter("earth", old.albedo_texture)
				b.set_shader_parameter("heights", old.emission_texture)
				m.set_surface_override_material(i, b)
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				continue
			if old is StandardMaterial3D and (old.resource_name.begins_with("tulip_") or old.resource_name.begins_with("bloom_") or old.resource_name.begins_with("heart_") or old.resource_name.begins_with("bed_leaf")):
				m.set_surface_override_material(i, _flower(old, 13.0 if old.resource_name.begins_with("tulip_") else 6.0))
				continue
			if old is StandardMaterial3D and RELIEF.has(old.resource_name) and _height(old.resource_name) != null:      # small round stones with real depth: the gaps lie lower than the stones
				var r: StandardMaterial3D = old.duplicate()
				r.heightmap_enabled = true
				r.heightmap_texture = _height(old.resource_name)
				r.heightmap_scale = RELIEF[old.resource_name]
				r.heightmap_deep_parallax = true
				r.heightmap_min_layers = 6
				r.heightmap_max_layers = 20
				r.resource_name = old.resource_name
				m.set_surface_override_material(i, r)
				continue
			if old is StandardMaterial3D and WORLD.has(old.resource_name):      # laid on by the place in the world: stones run on over every joint, however the piece is turned
				var g: StandardMaterial3D = old.duplicate()
				g.uv1_triplanar = true
				g.uv1_world_triplanar = true
				g.uv1_scale = Vector3.ONE * WORLD[old.resource_name]
				g.resource_name = old.resource_name
				m.set_surface_override_material(i, g)
				continue
			if old == null or not LOOK.has(old.resource_name):
				continue
			if shader == null:
				shader = Shader.new()
				shader.code = CODE
			var s := ShaderMaterial.new()
			s.shader = shader
			for k in LOOK[old.resource_name]:
				s.set_shader_parameter(k, LOOK[old.resource_name][k])
			m.set_surface_override_material(i, s)
