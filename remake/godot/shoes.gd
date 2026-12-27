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
const IRON := {"Oiled calfskin": [Color(0.074, 0.184, 0.190), Color(0.074, 0.184, 0.190), 0.42], "Cognac toe": [Color(0.311, 0.410, 0.421), Color(0.737, 0.767, 0.767), 0.28], "Bridle leather": [Color(0.006, 0.004, 0.013), Color(0.021, 0.004, 0.087), 0.60], "Rubbed edges": [Color(0.737, 0.767, 0.767), Color(0.737, 0.767, 0.767), 0.40],
	"sole": [Color(0.006, 0.004, 0.013), Color(0.021, 0.004, 0.087), 0.70], "rubber": [Color(0.006, 0.004, 0.013), Color(0.006, 0.004, 0.013), 0.80], "lace": [Color(0.030, 0.008, 0.106), Color(0.030, 0.008, 0.106), 0.70], "steel": [LIGHT, LIGHT, 0.35], "gun": [STEEL, STEEL, 0.40]}
const SNOW := {"Oiled calfskin": [Color(0.004, 0.003, 0.007), Color(0.004, 0.003, 0.007), 0.42], "Cognac toe": [Color(0.009, 0.008, 0.019), Color(0.028, 0.006, 0.106), 0.28], "Bridle leather": [Color(0.051, 0.128, 0.139), Color(0.002, 0.001, 0.005), 0.60], "Rubbed edges": [Color(0.028, 0.006, 0.106), Color(0.028, 0.006, 0.106), 0.40],
	"sole": [Color(0.051, 0.128, 0.139), Color(0.002, 0.001, 0.005), 0.70], "rubber": [Color(0.051, 0.128, 0.139), Color(0.051, 0.128, 0.139), 0.80], "lace": [Color(0.560, 0.586, 0.612), Color(0.560, 0.586, 0.612), 0.70], "steel": [LIGHT, LIGHT, 0.35], "gun": [STEEL, STEEL, 0.40]}
const NAME := "HealingBoots"
static var none: ShaderMaterial

static func _cuff(at: PackedVector3Array, from: PackedInt32Array) -> Dictionary:      # the corners of the turned down cuff = the piece of this leather that reaches the top.  Healing Boots: only the cuff is light, the green runs
	var up := {}                      # through from the toe up beside the laces (user 2026-12-27: "zu wenig gruen", as the colour of the Fireproof Boots does)
	var key := func(i: int) -> Vector3: return at[i].snapped(Vector3.ONE * 0.002)
	var root := func(k: Vector3) -> Vector3:
		while up[k] != k: k = up[k]
		return k
	for i in from: up[key.call(i)] = key.call(i)
	for k in range(0, from.size(), 3):
		for q in [1, 2]:
			var a: Vector3 = root.call(key.call(from[k]))
			var b: Vector3 = root.call(key.call(from[k + q]))
			if a != b: up[a] = b
	var top := {}
	for i in from: if at[i].y > 7.2: top[root.call(key.call(i))] = true
	var out := {}
	for i in from: if top.has(root.call(key.call(i))): out[i] = true
	return out

static func dress(figure: Node3D, on: bool, which := "healing_boots") -> int:      # how many parts were put on
	if figure == null: return 0
	var n := 0
	for m in figure.find_children("*", "MeshInstance3D", true, false):
		if not is_instance_valid(m): continue      # the boots of before, taken off in this very loop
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
			var cuff := _cuff(at, a[Mesh.ARRAY_INDEX]) if which == "healing_boots" and name == "Cognac toe" else {}
			for high in 2:
				var idx := PackedInt32Array()
				var from: PackedInt32Array = a[Mesh.ARRAY_INDEX]
				for k in range(0, from.size(), 3):
					var over := cuff.has(from[k]) if not cuff.is_empty() else _above(name, (at[from[k]] + at[from[k + 1]] + at[from[k + 2]]) / 3.0)
					if int(over) == high: idx.append_array([from[k], from[k + 1], from[k + 2]])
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
				mat.metallic = 0.85 if which == "iron_boots" and name in ["Oiled calfskin", "Cognac toe", "Rubbed edges"] else 0.0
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
