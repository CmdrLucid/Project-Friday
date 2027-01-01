extends Node
# Nigel's wooden magic staff (recipes/magic_staff.py) and his clips with it (recipes/nigel_staff.py): put into any Nigel at run time, his own model file is not touched.  In no room yet; shown by forms_view.tscn with FORM_NIGEL=1.
#   var st = preload("res://staff.gd").new(); hero.add_child(st); st.give(hero)        -> his AnimationPlayer knows StaffStand, StaffWalk, StaffRun (loops) and StaffRaise (110 pictures: 40 on the ground, 64 up, 104 he changes)
#   st.shine(front, strong, colour)      light in the gaps of the wood: front 0 = foot .. 1 = rolled up tip, so far it has come
const LIGHT := """
shader_type spatial;
render_mode unshaded, fog_disabled, blend_add, depth_draw_never, shadows_disabled;
uniform vec4 tint : source_color = vec4(1.0);
uniform float front = 0.0;
uniform float strong = 0.0;
void fragment() {                       // UV.x = how far along the limb, UV.y = how deep in a gap
	float come = 1.0 - smoothstep(front - 0.05, front + 0.012, UV.x);
	float off = (UV.x - front) / 0.022;
	float crest = exp(-off * off);             // no pow of something negative: that is no number and burns white
	float tip = smoothstep(0.965, 1.0, UV.x) * smoothstep(0.95, 1.0, front);
	float roll = smoothstep(0.55, 0.78, UV.x);
	float beat = 0.85 + 0.15 * sin(TIME * 9.0 - UV.x * 40.0);
	float k = (pow(clamp(UV.y, 0.0, 1.0), 1.4) * come * mix(0.30, 1.5, roll) * beat + crest * 0.75 + tip * 1.1 + come * roll * 0.10) * strong;
	ALBEDO = mix(tint.rgb, vec3(1.0), clamp(k - 0.75, 0.0, 0.8)) * k * 1.7;
}
"""
var skel: Skeleton3D
var model: Node3D
var light := ShaderMaterial.new()
const GRIP := 1.0                           # the fist of the sword; that the fingers lie round the thicker wood is in the clips (bone Curl.R)

func give(hero: Node3D) -> bool:
	var base: String = preload("res://where.gd").assets()
	skel = hero.find_children("*", "Skeleton3D", true, false).front()
	var ap: AnimationPlayer = hero.find_children("*", "AnimationPlayer", true, false).front()
	var moves := _load(base.path_join("game/near/nigel_study/staff01/Staff_Moves.glb"))
	model = _load(base.path_join("magic_staff/Magic_Staff.glb"))
	if moves == null or model == null: return false
	if skel.find_bone("Staff") < 0: skel.add_bone("Staff")
	var hold := BoneAttachment3D.new()
	skel.add_child(hold)
	hold.bone_name = "Staff"
	hold.add_child(model)
	model.scale = Vector3.ONE / (skel.get_parent() as Node3D).scale.x      # his root node is larger than one, the staff has its true size already
	var way := ""                           # how his own clips name his bones
	var own := ap.get_animation("Stand")
	for i in own.get_track_count():
		if own.track_get_path(i).get_subname_count() > 0 and skel.find_bone(own.track_get_path(i).get_subname(0)) >= 0: way = String(own.track_get_path(i).get_concatenated_names())
	var from: AnimationPlayer = moves.find_children("*", "AnimationPlayer", true, false).front()
	var lib := ap.get_animation_library("")
	for c in from.get_animation_list():
		var a: Animation = from.get_animation(c).duplicate()
		for i in range(a.get_track_count() - 1, -1, -1):
			var p := a.track_get_path(i)
			if p.get_subname_count() == 0: a.remove_track(i)
			else: a.track_set_path(i, NodePath(way + ":" + String(p.get_subname(0))))
		for i in own.get_track_count():             # the keys of his face and glove, as he stands; the fist round the wood, for the thrust his brows and the sleeve of the raised arm
			if own.track_get_type(i) != Animation.TYPE_BLEND_SHAPE: continue
			var n := a.add_track(Animation.TYPE_BLEND_SHAPE)
			var key := String(own.track_get_path(i).get_concatenated_subnames())
			a.track_set_path(n, own.track_get_path(i))
			a.blend_shape_track_insert_key(n, 0.0, GRIP if key == "Sword grip" else 0.0)
			if c == "StaffRaise" and key in ["Determined", "Sleeve lift.R"]:
				a.blend_shape_track_insert_key(n, 0.70 if key == "Determined" else 0.90, 0.0)
				a.blend_shape_track_insert_key(n, 1.05, 1.0 if key == "Determined" else 0.8)
		a.loop_mode = Animation.LOOP_NONE if c == "StaffRaise" else Animation.LOOP_LINEAR
		if not lib.has_animation(c): lib.add_animation(c, a)
	moves.free()
	light.shader = Shader.new()
	light.shader.code = LIGHT
	for m: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false): m.material_overlay = light
	if model is MeshInstance3D: model.material_overlay = light
	for m in [model] + model.find_children("*", "MeshInstance3D", true, false):
		if m is MeshInstance3D: m.mesh.surface_get_material(0).vertex_color_use_as_albedo = true      # its colours lie on the points
	return true

static func _load(file: String) -> Node3D:
	if not FileAccess.file_exists(file): return null
	var d := GLTFDocument.new()
	var s := GLTFState.new()
	if d.append_from_file(file, s) != OK: return null
	return d.generate_scene(s, 60, false, false)      # no track may be dropped because it stands still

func shine(front: float, strong: float, colour: Color) -> void:
	light.set_shader_parameter("front", front)
	light.set_shader_parameter("strong", strong)
	light.set_shader_parameter("tint", colour)
func roll_at() -> Vector3: return model.global_transform * Vector3(1.55, 31.2, 0.0)      # the middle of the roll
func foot_at() -> Vector3: return model.global_transform.origin
