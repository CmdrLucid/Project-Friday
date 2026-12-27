extends RefCounted
# The Healing Boots on Nigel's own feet (user 2026-12-26: 'muss man dann auch an Nigel sehen'): his boots are surfaces of their own in his model, by material.  While he wears the others, a second mesh on the same
# bones shows the same leather parts in the colours of the item (recipes/brunnen_things.py), the old surfaces are not drawn.  His model stays as it is.
static func _above(name: String, p: Vector3) -> bool:      # units of his model, front = +z: which part of the boot this is
	match name:
		"Cognac toe": return not (p.y < 2.75 and p.z > 0.0 or p.y < 3.7 and p.z < 0.0)      # below = toe cap and heel, above = facings beside the laces and cuff
		"Bridle leather": return p.y > 3.15     # strap | tongue
	return p.y > 2.0
const STEEL := Color(0.557, 0.604, 0.620)
const LIGHT := Color(0.808, 0.831, 0.839)
const GREEN := Color(0.173, 0.690, 0.086)
const DEEP := Color(0.039, 0.306, 0.165)
const VIOLET := Color(0.243, 0.118, 0.408)
const LACE := Color(0.894, 0.902, 0.878)
# material of his boot -> [colour below, colour above, how rough]
const PARTS := {"Oiled calfskin": [STEEL, STEEL, 0.45], "Cognac toe": [GREEN, LIGHT, 0.30], "Bridle leather": [DEEP, VIOLET, 0.60], "Rubbed edges": [LIGHT, LIGHT, 0.45], "sole": [DEEP, VIOLET, 0.70], "rubber": [DEEP, DEEP, 0.70],
	"lace": [LACE, LACE, 0.70], "steel": [LIGHT, LIGHT, 0.35], "gun": [STEEL, STEEL, 0.40]}
# the Fireproof Boots (item 5): blue all over, violet below and inside
const BLUE := Color(0.385, 0.385, 0.910)
const PALE := Color(0.575, 0.575, 0.980)
const NIGHT := Color(0.157, 0.070, 0.360)
const FIRE := {"Oiled calfskin": [BLUE, BLUE, 0.45], "Cognac toe": [PALE, PALE, 0.28], "Bridle leather": [NIGHT, NIGHT, 0.60], "Rubbed edges": [PALE, PALE, 0.45], "sole": [NIGHT, NIGHT, 0.70], "rubber": [NIGHT, NIGHT, 0.70],
	"lace": [LACE, LACE, 0.70], "steel": [LIGHT, LIGHT, 0.35], "gun": [BLUE, BLUE, 0.40]}
# Iron Boots (item 6) and Spike Boots (item 8): the colours of recipes/labyrinth_items.py
const IRON := {"Oiled calfskin": [Color(0.10, 0.105, 0.13), Color(0.10, 0.105, 0.13), 0.45], "Cognac toe": [Color(0.22, 0.24, 0.29), Color(0.43, 0.47, 0.52), 0.28], "Bridle leather": [Color(0.05, 0.055, 0.075), Color(0.04, 0.02, 0.012), 0.60], "Rubbed edges": [Color(0.43, 0.47, 0.52), Color(0.43, 0.47, 0.52), 0.40],
	"sole": [Color(0.02, 0.022, 0.03), Color(0.04, 0.02, 0.012), 0.70], "rubber": [Color(0.02, 0.022, 0.03), Color(0.02, 0.022, 0.03), 0.8], "lace": [Color(0.30, 0.20, 0.07), Color(0.30, 0.20, 0.07), 0.70], "steel": [LIGHT, LIGHT, 0.35], "gun": [STEEL, STEEL, 0.40]}
const SNOW := {"Oiled calfskin": [Color(0.76, 0.84, 0.90), Color(0.76, 0.84, 0.90), 0.5], "Cognac toe": [Color(0.19, 0.49, 0.86), Color(0.95, 0.97, 1.0), 0.30], "Bridle leather": [Color(0.04, 0.06, 0.12), Color(0.02, 0.09, 0.31), 0.60], "Rubbed edges": [Color(0.95, 0.97, 1.0), Color(0.95, 0.97, 1.0), 0.45],
	"sole": [Color(0.04, 0.06, 0.12), Color(0.02, 0.09, 0.31), 0.70], "rubber": [Color(0.04, 0.06, 0.12), Color(0.04, 0.06, 0.12), 0.8], "lace": [Color(0.10, 0.31, 0.67), Color(0.10, 0.31, 0.67), 0.70], "steel": [LIGHT, LIGHT, 0.35], "gun": [STEEL, STEEL, 0.40]}
const NAME := "HealingBoots"
static var none: ShaderMaterial

static func dress(figure: Node3D, on: bool, which := "healing_boots") -> int:      # how many parts were put on
	if figure == null: return 0
	var n := 0
	for m in figure.find_children("*", "MeshInstance3D", true, false):
		if m.name == NAME or m.mesh == null or m.skin == null: continue
		var mine: Array = range(m.mesh.get_surface_count()).filter(func(i): return PARTS.has(_name(m, i)))
		if mine.size() < 5: continue           # not the mesh with the boots
		var old: Node = m.get_parent().get_node_or_null(NAME)
		if old: old.free()
		if m.has_meta("boots_were"):
			for i in m.get_meta("boots_were"): m.set_surface_override_material(i, m.get_meta("boots_were")[i])
			m.remove_meta("boots_were")
		if not on: continue
		var made := ArrayMesh.new()
		var were := {}
		for i in mine:
			var a: Array = m.mesh.surface_get_arrays(i)
			var at: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var part: Array = {"fireproof_boots": FIRE, "iron_boots": IRON, "spike_boots": SNOW}.get(which, PARTS)[_name(m, i)]
			var flags := Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS if a[Mesh.ARRAY_BONES].size() == at.size() * 8 else 0
			var name := _name(m, i)
			for high in 2:
				var idx := PackedInt32Array()
				var from: PackedInt32Array = a[Mesh.ARRAY_INDEX]
				for k in range(0, from.size(), 3):
					if int(_above(name, (at[from[k]] + at[from[k + 1]] + at[from[k + 2]]) / 3.0)) == high: idx.append_array([from[k], from[k + 1], from[k + 2]])
				if idx.is_empty(): continue
				var b := a.duplicate()
				b[Mesh.ARRAY_INDEX] = idx
				made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, b, [], {}, flags)
				var was: Material = m.get_active_material(i)
				var mat: BaseMaterial3D = was.duplicate() if was is BaseMaterial3D else StandardMaterial3D.new()
				mat.resource_name = "healing_boot"
				mat.albedo_texture = null
				mat.metallic_texture = null
				mat.roughness_texture = null
				mat.albedo_color = part[high]
				mat.metallic = 0.0
				mat.roughness = part[2]
				made.surface_set_material(made.get_surface_count() - 1, mat)
				n += 1
			were[i] = m.get_surface_override_material(i)
		var s := MeshInstance3D.new()
		s.name = NAME
		s.mesh = made
		s.skin = m.skin
		s.cast_shadow = m.cast_shadow
		s.layers = m.layers
		m.get_parent().add_child(s)
		s.transform = m.transform
		s.skeleton = m.skeleton
		if none == null:
			none = ShaderMaterial.new()
			none.shader = Shader.new()
			none.shader.code = "shader_type spatial;\nrender_mode unshaded;\nvoid vertex() { VERTEX = vec3(0.0); }\nvoid fragment() { discard; }"
		for i in mine: m.set_surface_override_material(i, none)
		m.set_meta("boots_were", were)
	return n

static func _name(m: MeshInstance3D, i: int) -> String:
	var q: Material = m.mesh.surface_get_material(i)
	return q.resource_name if q else ""
