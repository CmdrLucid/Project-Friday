extends RefCounted
# The round shadow on the ground right under Nigel, an aid for jumping (user 2026-12-30): it lies where he would land.  Faint while he stands, clear in the air.  massan.gd _place_hero calls step() for every picture; menu.gd Options, row Drop Shadow.
# A box round the place on the ground; its shader asks the depth picture what lies in it and darkens that, so the shadow follows uneven stone, steps and grass.  A Decal was too pale in the caves: their stone shines a little by itself (EMISSION), a Decal does not reach that.
# The box is a child of the world, whose scale (1 / 16) it needs: with top_level it was 16 times too large and only darkened the whole picture.
const WIDE := 19.0                       # game units; his box is 15 wide: as long as the dark middle touches an edge, he lands on it
const STANDING := 0.30
const FLYING := 0.80
const DEEP := 14.0                       # so far below the ground it runs out, down the face of a ledge
const SHADER := """
shader_type spatial;
render_mode unshaded, blend_mix, cull_front, depth_draw_never, depth_test_disabled, shadows_disabled, fog_disabled;
uniform sampler2D depth : hint_depth_texture, filter_nearest, repeat_disable;
uniform float strong;
uniform float ground;      // height of the ground in the box, 0 = its foot, 1 = its top
varying mat4 to_box;
void vertex() { to_box = inverse(MODEL_MATRIX); }
void fragment() {
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depth, SCREEN_UV).r, 1.0);
	vec3 p = (to_box * INV_VIEW_MATRIX * vec4(v.xyz / v.w, 1.0)).xyz;      // the thing seen there, -0.5 .. 0.5 in the box
	if (abs(p.y) > 0.5) discard;
	float down = 1.0 - smoothstep(0.0, 1.0, (ground - p.y - 0.5) / max(ground, 0.001));
	ALBEDO = vec3(0.0);
	ALPHA = strong * down * (1.0 - smoothstep(0.62, 1.0, length(p.xz) * 2.0));
}
"""
var node: MeshInstance3D
var look: ShaderMaterial
var ground := 0.0
var strong := STANDING

func step(g, p: Vector3, dt: float) -> void:
	var on: bool = g.drop_shadow and g.hero.is_visible_in_tree()
	if on and node == null:
		look = ShaderMaterial.new()
		look.shader = Shader.new()
		look.shader.code = SHADER
		look.render_priority = -20       # before water, mist and effects
		node = MeshInstance3D.new()
		node.name = "DropShadow"
		node.mesh = BoxMesh.new()
		node.material_override = look
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		g.hero.get_parent().add_child(node)
	if node == null: return
	node.visible = on
	if not on: return
	var f = g._ground_at(g.pos.x, g.pos.y, g.pos.z, true)
	ground = minf(f if f != null else ground, p.z)      # null: beside a wall higher than he is just now; the last ground stays
	var high := p.z - ground
	strong = move_toward(strong, lerpf(STANDING, FLYING, smoothstep(1.0, 10.0, high)), dt * 4.0)
	var top := 1.5 + minf(8.0, high * 0.6)      # stones may stick out over the ground, his feet stay clear of it
	node.scale = Vector3(WIDE, top + DEEP, WIDE)
	node.position = Vector3(p.x - g.ORIGIN.x, g.FLOOR + ground + (top - DEEP) / 2.0, p.y - g.ORIGIN.y)
	look.set_shader_parameter("strong", strong)
	look.set_shader_parameter("ground", DEEP / (top + DEEP))
