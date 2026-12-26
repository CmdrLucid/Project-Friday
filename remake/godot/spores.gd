extends Node3D
# The spores of a mushroom (user 2026-12-26: 'den Pilzen fehlt ihre Sporen-Attacke'; the first ones, little balls, looked like 'feste Blasen, Partikel waeren besser'): a puff of soft haze and very fine
# glowing dust that bursts out all round it, drifts, sinks and thins out (original: EnemyAI_Mushroom1 $1AA7C2 state $22).  Places in units of the map node (parent = world);
# reach(f) = how far it has come after f passes, the harm in route.gd goes by the same number.
const WIDE := 60.0
const LONG := 92
const DUST := 300
const HAZE := 30
const SHADER := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform sampler2D depth : hint_depth_texture, filter_linear_mipmap;
uniform float soft = 0.25;
varying vec4 tint;
void vertex() {
	tint = COLOR;
	float s = length(MODEL_MATRIX[0].xyz);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * s, INV_VIEW_MATRIX[1] * s, INV_VIEW_MATRIX[2] * s, MODEL_MATRIX[3]);
}
void fragment() {
	float r = length(UV * 2.0 - 1.0);
	float a = pow(clamp(1.0 - r, 0.0, 1.0), 1.6);
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depth, SCREEN_UV).r, 1.0);
	float near = clamp((VERTEX.z - v.z / v.w) / soft, 0.0, 1.0);
	ALBEDO = tint.rgb;
	ALPHA = a * tint.a * near;
}
"""
static var shader: Shader
var t := 999
var way: Array[Vector4] = []              # turn, share of the reach, height, size
var dust := MultiMesh.new()
var haze := MultiMesh.new()

static func reach(f: float) -> float:
	return WIDE * (1.0 - exp(-maxf(f, 0.0) / 11.0))

func _init() -> void:
	if shader == null:
		shader = Shader.new()
		shader.code = SHADER
	for e in [[haze, HAZE, 0.6], [dust, DUST, 0.05]]:
		var q := QuadMesh.new()
		q.size = Vector2(2.0, 2.0)
		var m := ShaderMaterial.new()
		m.shader = shader
		m.set_shader_parameter("soft", e[2])
		q.material = m
		e[0].transform_format = MultiMesh.TRANSFORM_3D
		e[0].use_colors = true
		e[0].mesh = q
		e[0].instance_count = e[1]
		var n := MultiMeshInstance3D.new()
		n.multimesh = e[0]
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.custom_aabb = AABB(Vector3(-80, -4, -80), Vector3(160, 70, 160))
		add_child(n)
	visible = false

func start(at: Vector3, r: RandomNumberGenerator) -> void:
	position = at
	t = 0
	visible = true
	way.clear()
	for i in DUST + HAZE:
		way.append(Vector4(r.randf() * TAU, sqrt(r.randf_range(0.02, 1.0)), r.randf_range(2.0, 30.0), r.randf()))
	tick()

func tick() -> void:                      # once per pass
	if t > LONG:
		visible = false
		return
	var far := reach(t)
	var gone := smoothstep(LONG * 0.35, LONG, t)
	for i in DUST + HAZE:
		var w := way[i]
		var misty := i >= DUST
		var out := far * w.y * (0.86 if misty else 1.0)
		var turn := w.x + 0.0035 * t * (1.0 if i % 2 == 0 else -1.0) + 0.05 * sin(t * 0.07 + i)
		var high := lerpf(20.0, w.z * (0.6 if misty else 1.0), smoothstep(0.0, 16.0, t)) - 7.0 * smoothstep(20.0, LONG, t) + 1.4 * sin(t * 0.09 + i * 1.7)
		var big := lerpf(5.0, 9.0 + 7.0 * w.w, smoothstep(0.0, 40.0, t)) if misty else 0.45 + 0.65 * w.w * w.w
		var thick := smoothstep(0.0, 4.0, t) * (1.0 - gone) * (0.34 if misty else (0.55 + 0.45 * sin(t * 0.21 + i * 2.3)) * (1.0 if w.w > gone * 0.8 else 0.4))
		var mm := haze if misty else dust
		var k := i - DUST if misty else i
		mm.set_instance_transform(k, Transform3D(Basis().scaled(Vector3.ONE * big), Vector3(cos(turn) * out, maxf(high, 1.0), sin(turn) * out)))
		mm.set_instance_color(k, Color(0.95, 0.83, 0.36, thick) if misty else Color(1.0, 0.92, 0.52, thick))
	t += 1
