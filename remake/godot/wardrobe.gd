extends RefCounted
# Dresses a figure of Nigel that is NOT the one being played (menu.gd, slots.gd): harness, boots and the colour of the blade, as place.gd `_wear`, shoes.gd and fire.gd `dress` do it in the game.
# Can be called again with other things: what he wore before comes off.  load() and not preload: place.gd itself uses the menu.
const Shoes := preload("res://shoes.gd")

static func _glb(rel: String) -> Node3D:
	var base: String = preload("res://where.gd").assets()
	for f in [base.path_join("game/near").path_join(rel), base.path_join(rel)]:
		if not FileAccess.file_exists(f): continue
		var doc := GLTFDocument.new()
		var st := GLTFState.new()
		if doc.append_from_file(f, st, 8) == OK: return doc.generate_scene(st, 60.0, false, false) as Node3D
	return null

static func dress(n: Node3D, armour: String, boots: String, sword: String) -> void:
	var place: Dictionary = load("res://place.gd").get_script_constant_map()
	var skels := n.find_children("*", "Skeleton3D", true, false)
	if skels.is_empty(): return
	var sk: Skeleton3D = skels[0]
	Shoes.dress(n, boots != "", boots if boots != "" else "healing_boots")
	for c in sk.get_children(): if c.has_meta("harness"): c.free()
	var plate: Node3D = _glb(place.ARMOURS[armour].file) if place.ARMOURS.has(armour) else null
	for m in n.find_children("*", "MeshInstance3D", true, false):
		if String(m.name).contains("Leather cuirass"): m.visible = plate == null
	if plate:
		var on := BoneAttachment3D.new()
		on.set_meta("harness", true)
		on.bone_name = "Body"
		sk.add_child(on)
		on.add_child(plate)
		plate.transform = sk.get_bone_global_rest(sk.find_bone("Body")).affine_inverse() * Transform3D(Basis.from_scale(Vector3.ONE / place.ARMOUR_SHOP), place.ARMOUR_BASE)
	_blade(n, sword)

static func kind(sword: String) -> String:      # fire, bolt, ice; "" = plain steel
	return load("res://training.gd").get_script_constant_map().KINDS_OF_SWORD.get(sword, [""])[0]

static func _blade(n: Node3D, sword: String) -> void:
	var fire: Dictionary = load("res://fire.gd").get_script_constant_map()
	var k := kind(sword)
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		if m.has_meta("harness") or m.mesh == null: continue
		for i in m.mesh.get_surface_count():
			var own: Material = m.mesh.surface_get_material(i)
			if own == null or not own.resource_name in fire.BLADE or not own is BaseMaterial3D: continue
			if k == "":
				m.set_surface_override_material(i, null)
				continue
			var p := own.duplicate() as BaseMaterial3D
			var edge: bool = own.resource_name in ["Bright edge", "Silver bevel"]
			var d: Array = fire.DRESS[k]
			p.albedo_texture = null
			p.albedo_color = d[0] if edge else d[1]
			p.metallic = 0.35
			p.roughness = 0.28
			p.emission_enabled = true
			p.emission = d[2] if edge else d[3]
			p.emission_energy_multiplier = 0.25
			m.set_surface_override_material(i, p)

# ---- Sword trails for play and file selection ----
static func arcs(n: Node3D) -> Array:
	var look: Dictionary = load("res://massan.gd").get_script_constant_map()
	var a := _glb("nigel_study/charm01/SlashArc.glb")
	if a == null: return []
	n.add_child(a)
	var sh := Shader.new()
	sh.code = look.ARC_SHADER
	var all: Array = []
	for mi: MeshInstance3D in a.find_children("* stroke*", "MeshInstance3D", true, false):
		var m := ShaderMaterial.new()
		m.shader = sh
		m.set_shader_parameter("wash", int(mi.name.right(1)) == 4)
		mi.material_override = m
		mi.visible = false
		if str(mi.name).begins_with("Wide"): all.append(mi)
	return all

static func tint(all: Array, sword: String) -> void:
	for mi in all: tint_stroke(mi, sword, false)

# Linear colours from the inside out. The bright edge and the three short
# impressions stay distinct even where the thinner strokes cross pale ground.
# Each row holds the wash, rim, edge, echoes, tip and fine lines.
const SWEEP := {
	"": [Vector3(0.24, 0.34, 0.48), Vector3(0.82, 1.16, 1.52), Vector3(2.6, 2.95, 3.2),
		Vector3(1.9, 2.3, 2.65), Vector3(2.34, 2.65, 2.85), Vector3(1.88, 1.96, 2.0)],
	"magic_sword": [Vector3(0.90, 0.012, 0.002), Vector3(1.75, 0.125, 0.006), Vector3(3.2, 1.36, 0.30),
		Vector3(2.6, 1.36, 0.36), Vector3(3.2, 2.752, 1.44), Vector3(2.0, 0.96, 0.18)],
	"ice_sword": [Vector3(0.014, 0.29, 0.88), Vector3(0.065, 1.03, 1.88), Vector3(0.67, 2.45, 3.3),
		Vector3(0.54, 2.12, 2.9), Vector3(1.92, 3.0, 3.2), Vector3(0.38, 1.47, 2.0)],
	"thunder_sword": [Vector3(0.15, 0.035, 0.88), Vector3(0.49, 0.245, 1.95), Vector3(1.74, 1.28, 3.4),
		Vector3(1.42, 1.14, 3.25), Vector3(2.68, 2.5, 3.2), Vector3(0.85, 0.68, 2.0)],
	"gaia_sword": [Vector3(0.028, 0.47, 0.042), Vector3(0.23, 1.29, 0.074), Vector3(1.53, 3.0, 0.55),
		Vector3(1.14, 2.55, 0.47), Vector3(2.4, 3.2, 1.68), Vector3(0.83, 1.88, 0.36)]
}
const SWEEP_OPACITY := [1.0, 0.36, 0.14, 0.08]
const CHARGED_OPACITY := [0.89, 0.71, 0.62, 0.49, 0.16]
const CHARGED_HUES := {
	"magic_sword": [Color(1.0, 0.05, 0.01), Color(1.0, 0.10, 0.015), Color(1.0, 0.26, 0.04)],
	"thunder_sword": [Color(0.42, 0.40, 1.0), Color(0.30, 0.26, 1.0), Color(0.62, 0.62, 1.0)],
	"ice_sword": [Color(0.40, 0.80, 1.0), Color(0.26, 0.68, 0.95), Color(0.62, 0.92, 1.0)],
	"gaia_sword": [Color(0.42, 0.90, 0.34), Color(0.22, 0.66, 0.20), Color(0.74, 1.0, 0.56)]
}

static func tint_stroke(mi: MeshInstance3D, sword: String, charged: bool) -> void:
	var j := int(mi.name.right(1))
	var m := mi.material_override as ShaderMaterial
	if charged and CHARGED_HUES.has(sword):
		var hue: Array = CHARGED_HUES[sword]
		var c: Color = hue[0] if j == 4 else hue[1] if j % 2 == 0 else hue[2]
		m.set_shader_parameter("wide_sweep", false)
		m.set_shader_parameter("col", Vector3(c.r, c.g, c.b))
		m.set_shader_parameter("strength", 1.25 if j == 4 else 1.7)
		m.set_shader_parameter("opacity", minf(0.96, CHARGED_OPACITY[j] * 1.3))
		return
	var colors: Array = SWEEP.get(sword, SWEEP[""])
	m.set_shader_parameter("wide_sweep", j == 4)
	m.set_shader_parameter("strength", 1.0)
	if j == 4:
		m.set_shader_parameter("col", colors[0])
		m.set_shader_parameter("rim_color", colors[1])
		m.set_shader_parameter("edge_color", colors[2])
		m.set_shader_parameter("echo_color", colors[3])
	else:
		m.set_shader_parameter("col", colors[4] if j == 0 else colors[5])
		m.set_shader_parameter("opacity", SWEEP_OPACITY[j])

static func pose_stroke(mi: MeshInstance3D, f: float) -> void:
	# Follow the baked fan as it opens and closes. Avoid stretching the folded mesh at either end.
	if mi.name.ends_with("4"):
		var spread := smoothstep(5.0, 8.0, f) * (1.0 - smoothstep(15.0, 19.0, f))
		mi.material_override.set_shader_parameter("spread", spread)
	for i in mi.get_blend_shape_count():
		var t := int(mi.mesh.get_blend_shape_name(i))
		mi.set_blend_shape_value(i, maxf(0.0, 1.0 - absf(f - t)))

static func sweep(all: Array, f: float) -> void:      # f = pass of the clip Slash (60 a second), -1 = none
	for mi in all:
		mi.visible = f > 4.5 and f < 19.6
		if mi.visible: pose_stroke(mi, f)
