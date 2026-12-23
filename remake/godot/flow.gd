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

static func fit(model: Node3D) -> void:
	for m in model.find_children("*", "MeshInstance3D", true, false):
		if m.mesh == null:
			continue
		for i in m.mesh.get_surface_count():
			var old: Material = m.mesh.surface_get_material(i)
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
