extends Node3D
# What a narrow escape looks like (own idea, 2026-12-22; rules in training.gd): cool edges of the picture while the enemies are slow, a glow on the
# blade while the next hit counts double, a small own chime (made here, not from the game).
const EDGE := """
shader_type canvas_item;
render_mode blend_mul;                // tints, never milky
uniform float much = 0.0;
void fragment() {
	float d = length((UV - 0.5) * vec2(1.25, 1.1));
	COLOR = vec4(mix(vec3(1.0), vec3(0.16, 0.34, 0.86), much * smoothstep(0.26, 0.80, d)), 1.0);
}
"""
var edge := ColorRect.new()
var edge_mat := ShaderMaterial.new()
var glow: Array[MeshInstance3D] = []
var chime := AudioStreamPlayer.new()
var much := 0.0
var lit := 0.0
var t := 0.0

func _init() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 0                       # under hearts and texts
	add_child(layer)
	var sh := Shader.new()
	sh.code = EDGE
	edge_mat.shader = sh
	edge.material = edge_mat
	edge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	edge.set_anchors_preset(Control.PRESET_FULL_RECT)
	edge.visible = false
	layer.add_child(edge)
	var data := PackedByteArray()
	var n := 15435
	data.resize(n * 2)
	for i in n:
		var s := i / 22050.0
		var v := sin(TAU * 1174.7 * s) * exp(-s * 7.0) + 0.6 * sin(TAU * 1760.0 * s) * exp(-s * 9.0) * smoothstep(0.04, 0.05, s) + 0.25 * sin(TAU * 2349.3 * s) * exp(-s * 14.0)
		data.encode_s16(i * 2, int(clampf(v * 0.4 * smoothstep(0.0, 0.004, s), -1.0, 1.0) * 32000.0))
	var w := AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS
	w.mix_rate = 22050
	w.data = data
	chime.stream = w
	chime.volume_db = -7.0
	add_child(chime)

func start() -> void:
	chime.play()

func tick(slow: bool, ready: bool, skel: Skeleton3D, arc_shader: String) -> void:
	t += 1.0
	much = move_toward(much, 0.85 if slow else 0.0, 0.12 if slow else 0.035)
	edge.visible = much > 0.0
	edge_mat.set_shader_parameter("much", much)
	lit = move_toward(lit, 1.0 if ready else 0.0, 0.12)
	if lit > 0.0 and glow.is_empty() and skel != null:
		var sh := Shader.new()
		sh.code = arc_shader
		for i in 2:
			var ball := SphereMesh.new()
			ball.radius = 0.5
			ball.height = 1.0
			ball.radial_segments = 12
			ball.rings = 12
			var m := ShaderMaterial.new()
			m.shader = sh
			m.set_shader_parameter("col", Vector3(0.20, 0.62, 1.0))
			m.set_shader_parameter("strength", 2.2)
			var mi := MeshInstance3D.new()
			mi.mesh = ball
			mi.material_override = m
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			skel.add_child(mi)
			glow.append(mi)
	for i in glow.size():
		glow[i].visible = lit > 0.0
		if lit <= 0.0:
			continue
		var blade := skel.get_bone_global_pose(skel.find_bone("Blade")).orthonormalized()
		var beat := 0.5 + 0.5 * sin(t * 0.22)
		var wide: float = [2.6, 4.6][i] + 0.4 * beat
		glow[i].transform = blade * Transform3D(Basis.from_scale(Vector3(wide, [15.5, 17.0][i], wide * 0.55)), Vector3(0, 8.2, 0))
		(glow[i].material_override as ShaderMaterial).set_shader_parameter("opacity", lit * [0.60, 0.26][i] * lerpf(0.75, 1.0, beat))
