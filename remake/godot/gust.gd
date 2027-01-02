extends Node3D
# THE WHIRLWIND OF THE ICE SWORD: the charged stroke sends it straight ahead (HandleAttack $01616E: figure 120, the whirlwind that also stands before Mir's tower).
# Only the picture is here; training.gd (_send_gust, _move_gusts) moves it and knows whom it strikes.
const HIGH := 34.0
const WIND := """
shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled;
uniform float turn = 1.0;
uniform float there = 0.0;            // 0 = not yet or no more, 1 = whole
uniform float tall = 34.0;
varying float up;
varying vec2 round_it;
void vertex() {
	up = VERTEX.y / tall + 0.5;       // not UV.y: the side of a CylinderMesh only has half of it
	round_it = VERTEX.xz;
	float a = TIME * 10.0 * turn + up * 5.0;
	VERTEX.xz += vec2(sin(a), cos(a)) * 1.5 * up;
}
void fragment() {
	float u = atan(round_it.y, round_it.x);
	float band = sin(u - TIME * 11.0 * turn + up * 19.0 + 0.5 * sin(u * 2.0 + up * 5.0)) * 0.5 + 0.5;      // bands that wind up round it
	float fine = sin(u * 3.0 - TIME * 17.0 * turn + up * 41.0) * 0.5 + 0.5;
	float s = smoothstep(0.48, 0.82, band * 0.76 + fine * 0.24);
	ALBEDO = mix(vec3(0.03, 0.17, 0.52), vec3(0.55, 0.86, 1.0), s);
	ALPHA = (0.20 + 0.48 * s) * smoothstep(0.0, 0.07, up) * smoothstep(1.0, 0.82, up) * there;
}
"""
static var wind: Shader
var looks: Array[ShaderMaterial] = []
var shards: Array = []                 # [node, angle, height, speed]
var lamp := OmniLight3D.new()
var f := 0.0
var ends := -1.0                       # passes since it met something

func _init() -> void:
	if wind == null:
		wind = Shader.new()
		wind.code = WIND
	for k in 3:
		var c := CylinderMesh.new()
		c.bottom_radius = 1.6 + 1.3 * k
		c.top_radius = 7.5 + 2.6 * k
		c.height = HIGH * (1.0 - 0.10 * k)
		c.radial_segments = 24
		c.rings = 12
		c.cap_top = false
		c.cap_bottom = false
		var m := ShaderMaterial.new()
		m.shader = wind
		m.set_shader_parameter("turn", 1.0 - 0.26 * k)
		m.set_shader_parameter("tall", c.height)
		looks.append(m)
		var n := MeshInstance3D.new()
		n.mesh = c
		n.material_override = m
		n.position.y = c.height / 2.0
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(n)
	var ice := StandardMaterial3D.new()
	ice.albedo_color = Color(0.72, 0.92, 1.0)
	ice.roughness = 0.08
	ice.metallic_specular = 0.9
	ice.emission_enabled = true
	ice.emission = Color(0.05, 0.20, 0.32)
	for k in 9:                            # splinters of ice go round in it
		var n := MeshInstance3D.new()
		n.mesh = preload("res://fire.gd")._crystal(0.5 + 0.08 * (k % 4), 2.4 + 0.5 * (k % 3), 50 + k)
		n.material_override = ice
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(n)
		shards.append([n, TAU * k / 9.0, HIGH * (0.14 + 0.085 * k), 0.34 - 0.018 * k])
	lamp.light_color = Color(0.50, 0.82, 1.0)
	lamp.shadow_enabled = false
	lamp.position.y = HIGH * 0.5
	add_child(lamp)
	step()

func step() -> bool:                       # one pass; false = gone
	f += 1.0
	if ends >= 0.0: ends += 1.0
	var there := smoothstep(0.0, 7.0, f) * (1.0 - smoothstep(0.0, 12.0, ends))
	for m in looks: m.set_shader_parameter("there", there)
	scale = Vector3(lerpf(0.35, 1.0, there), lerpf(0.5, 1.0, there), lerpf(0.35, 1.0, there))
	for s in shards:
		s[1] += s[3]
		var up: float = s[2] / HIGH
		s[0].position = Vector3(cos(s[1]), 0, sin(s[1])) * (2.0 + 8.0 * up) + Vector3.UP * s[2]
		s[0].rotation = Vector3(0.7, -s[1], 0.9)
	lamp.light_energy = 0.6 * there
	lamp.omni_range = 46.0 * (global_basis.get_scale().y if is_inside_tree() else 1.0)
	return ends < 12.0
