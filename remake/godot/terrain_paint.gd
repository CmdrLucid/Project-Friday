extends RefCounted
# Indoor terrain for embedded materials and the cave shaders.
# The scene cache, including older rooms, keeps the original meshes and material names.
const WALLS := {
	"cave_kit/cave_crag": "cave", "cave_kit/cave_crag_mine": "mine", "cave_kit/cave_crag_lava": "lava",
	"labyrinth_things/lab_rock_kaz": "kaz",
}

# Colour, relief, optional tint for a local palette. The mine also applies its own green in dungeon.gd.
const SURFACES := {
	"cave_bare_0": ["cave", "cave_n"], "cave_bare_1": ["cave", "cave_n", Color(.94, .94, .92)],
	"cave_bare_2": ["cave", "cave_n", Color(1.05, 1.08, 1.04)], "cave_bare_3": ["cave", "cave_n", Color(.91, 1.04, .91)],
	"cave_ledge": ["cave", "cave_n"],      # the stone under a wall candle (cavekit.candle_ledge)
	"cave_crag": ["ledge", "ledge_n"], "cave_crag_dark": ["ledge", "ledge_n"], "cave_plates": ["flags", "flags_n"],
	"cave_crag_dry": ["ochre", "ledge_n"], "cave_crag_hot": ["brick_red", "ledge_n"],
	"mine_earth": ["earth", "earth_n"], "mine_earth_hot": ["rose", "earth_n"],
	"lab_rock_kaz": ["kaz", "cave_n"],
	"kaz_earth": ["earth", "earth_n", Color(.90, .98, .81)],
	"nole_floor": ["marl", "earth_n"], "nole_block": ["pale", "ledge_n"],
	"nole_wall": ["rust", "cave_n"], "nole_earth": ["clay", "earth_n"],
	"th_wall": ["rust", "cave_n"], "th_floor": ["marl", "earth_n", Color(.68, .71, .99)],
	"th_block": ["pale", "ledge_n", Color(.76, .76, 1.18)], "th_earth": ["clay", "earth_n", Color(.5, 1.12, .74)],
	"cave_moss": ["rust", "cave_n", Color(.75, .88, .85)], "cave_red": ["lava", "mine_n", Color(1.18, 1.25, 1.5)],
	"ground_grey": ["marl", "earth_n"], "bank_grey": ["ochre", "ledge_n"],
	"ground_red": ["rose", "earth_n", Color(1.09, 1, .8)], "bank_red": ["brick_red", "ledge_n"],
}
const WELL := {"th_wall": ["well_rock", "mine_n", Color(1.25, 1.10, .98)], "cave_plank": ["", "", Color(.42, .56, .50)], "th_plank": ["", "", Color(.42, .56, .50)], "cave_crag": ["blue", "ledge_n"], "cave_crag_dark": ["blue", "ledge_n"], "cave_plates": ["well", "flags_n"]}
# The thieves' hideout in the colours of the original (measured on the ROM pictures 2027-01-02): olive and teal rock with gold moss, violet stone, dark green ground, green boulders. No picture of its own: "" = the paint of the model, only toned.
const HIDEOUT := {
	"th_wall": ["moss_rock", "mine_n", Color(.96, .93, 1.18)], "th_floor": ["marl", "earth_n", Color(.64, .67, 1.05)],
	"th_block": ["pale", "ledge_n", Color(.66, .70, 1.16)], "th_earth": ["moss_earth", "earth_n", Color(1.0, .98, 1.12)],
	"cave_bare_0": ["cave", "cave_n", Color(.84, 1.12, .78)], "cave_ledge": ["cave", "cave_n", Color(.84, 1.12, .78)], "cave_bare_1": ["cave", "cave_n", Color(.78, .98, .68)],
	"cave_bare_2": ["cave", "cave_n", Color(.94, 1.28, .90)], "cave_bare_3": ["cave", "cave_n", Color(.82, 1.06, .74)],
	"cave_plates": ["cobble", "cobble_n"], "cave_crag": ["cobble_pale", "cobble_n"], "cave_crag_dark": ["cobble_pale", "cobble_n"],
	"th_brick": ["", "", Color(.66, .74, .70)], "th_plank": ["", "", Color(.60, .74, .74)],
}
# the cave of Massan: green boulders and grey blue stone, as the green rooms of the hideout
const GROTTO := {
	"cave_bare_0": ["cave", "cave_n", Color(.84, 1.12, .78)], "cave_ledge": ["cave", "cave_n", Color(.84, 1.12, .78)], "cave_bare_1": ["cave", "cave_n", Color(.78, .98, .68)], "cave_bare_2": ["cave", "cave_n", Color(.94, 1.28, .90)], "cave_bare_3": ["cave", "cave_n", Color(.82, 1.06, .74)],
	"cave_plates": ["cobble", "cobble_n"], "cave_crag": ["cobble_pale", "cobble_n"], "cave_crag_dark": ["cobble_pale", "cobble_n"], "th_wall": ["olive_rock", "mine_n"], "tun_wall": ["olive_rock", "mine_n", Color(1.15, 1.12, 1.0)], "tun_face": ["olive_rock", "mine_n"], "tun_side": ["olive_rock", "mine_n"],
}
# King Nole's labyrinth keeps its own stone, only darker (user 2027-01-02: "wirkt bei uns zu hell / freundlich"; measured: floor 23,85,41, lit rock 16,58,94 with half of it 0,36,36, hot rock 36,0,0 / 144,0,0).  The rock round the rooms: cavern.gd GLOOM.
const LABYRINTH := {
	"lab_rock": ["", "", Color(.68, .78, .62)], "lab_edge0": ["", "", Color(.58, .70, .66)], "lab_edge1": ["", "", Color(.58, .70, .66)], "lab_moss": ["", "", Color(.74, .68, .84)], "lab_spike": ["", "", Color(.74, .82, .84)],
	"lab_rock_hot": ["", "", Color(.68, .52, .50)], "lab_edge0_hot": ["", "", Color(.72, .56, .50)], "lab_edge1_hot": ["", "", Color(.72, .56, .50)], "lab_moss_hot": ["", "", Color(1.25, .84, .62)],
}
# the waterfall shrine 174 .. 182 (user 2027-01-02): the green boulders behind, cobbles on the ground, the same stones paler on every upright face, cream beads along the edges
const FALL := {
	"cave_bare_0": ["cave", "cave_n", Color(.84, 1.12, .78)], "cave_ledge": ["cave", "cave_n", Color(.84, 1.12, .78)], "cave_bare_1": ["cave", "cave_n", Color(.78, .98, .68)], "cave_bare_2": ["cave", "cave_n", Color(.94, 1.28, .90)], "cave_bare_3": ["cave", "cave_n", Color(.82, 1.06, .74)],      # the same wall as in the hideout, the cave of Massan and the lake shrine (user: "die Wand haben wir schon als Textur")
	"cave_plates": ["cobble", "cobble_n"], "cave_crag": ["cobble_pale", "cobble_n"], "cave_crag_dark": ["cobble_pale", "cobble_n"],
	"cave_bare_4": ["", "", Color(2.5, 1.55, 1.30)], "cave_bare_5": ["", "", Color(2.25, 1.42, 1.16)],
}
static func own_area(number: int, area: String) -> String: return "fall" if number >= 174 and number <= 182 else area
static func _own(area: String) -> Dictionary: return FALL if area == "fall" else HIDEOUT if area == "thieves" else WELL if area == "brunnen" else GROTTO if area in ["klein", "see"] else LABYRINTH if area == "labyrinth" else {}
static var textures := {}
# Exits reuse the floor paint. Keep it alive while Godot retires the previous room (370 to 377).
static var materials := {}

static func picture(base: String, key: String) -> Texture2D:
	var path := base.path_join("terrain_paint/" + key + ".png")
	if not textures.has(path):
		textures[path] = null
		if FileAccess.file_exists(path):
			var img := Image.load_from_file(path)
			if img != null:
				img.generate_mipmaps(key.ends_with("_n"))
				textures[path] = ImageTexture.create_from_image(img)
	return textures[path]

static func dress(meshes: Array, base: String, area: String) -> void:
	# Even the entrance in 362 keeps its original rock and earth. It shares names with Kazalt.
	for m: MeshInstance3D in meshes:
		if m.mesh == null: continue
		for i in m.mesh.get_surface_count():
			var old := m.get_active_material(i) as StandardMaterial3D
			if old == null: continue
			var key := old.resource_name
			if not _own(area).has(key) and (area == "labyrinth" or not SURFACES.has(key)): continue
			var pair: Array = _own(area).get(key, SURFACES.get(key, []))
			if pair[0] == "":
				if not materials.has([area, key]):
					var toned := old.duplicate() as StandardMaterial3D
					toned.resource_name = key
					toned.albedo_color *= pair[2]
					materials[[area, key]] = toned
				m.set_surface_override_material(i, materials[[area, key]])
				continue
			var colour := picture(base, pair[0])
			var normal := picture(base, pair[1])
			if colour == null or normal == null: continue
			var variant := [base, area, key, old.albedo_color, old.normal_scale, old.uv1_scale, old.uv1_offset, old.uv1_triplanar, old.cull_mode]
			if materials.has(variant):
				m.set_surface_override_material(i, materials[variant])
				continue
			var paint := old.duplicate() as StandardMaterial3D
			paint.resource_name = key
			paint.albedo_texture = colour
			paint.normal_texture = normal
			paint.normal_enabled = true
			paint.heightmap_enabled = false  # old cobble depth belongs to the old joints
			paint.heightmap_texture = null
			paint.roughness = .94
			if pair.size() > 2: paint.albedo_color *= pair[2]
			if key.begins_with("cave_bare_") or key == "cave_ledge":
				paint.uv1_scale = Vector3.ONE * .125  # separate boulders use 16 units per repeat
				if area == "brunnen": paint.albedo_color *= Color(1.04, 1.12, .92)
			elif area == "destel":
				paint.uv1_scale = Vector3.ONE * .25  # 32 units per old tile
			elif key in ["th_floor", "nole_floor", "nole_earth", "th_earth"] or pair[0].begins_with("cobble"):
				# Carry the tread onto rolled rims whose old UVs start over on each side.
				paint.uv1_triplanar = true
				paint.uv1_world_triplanar = true
				paint.uv1_scale = Vector3.ONE * .125
			materials[variant] = paint
			m.set_surface_override_material(i, paint)

static func stone_door(meshes: Array, base: String, tone: Color) -> void:      # key doors that are slabs of stone in the original (197 217, the well): the boards of the model get this paint
	var m := StandardMaterial3D.new()
	m.albedo_texture = picture(base, "pale")
	m.normal_enabled = true
	m.normal_texture = picture(base, "ledge_n")
	m.normal_scale = 0.35
	m.albedo_color = tone
	m.uv1_triplanar = true
	m.uv1_scale = Vector3.ONE * .35
	m.roughness = .9
	for g in meshes:
		for i in g.mesh.get_surface_count():
			var a = g.mesh.surface_get_material(i)
			if a != null and a.resource_name.begins_with("shrine_log"): g.set_surface_override_material(i, m)

# The boulder walls of the hideout, the cave of Massan and the lake shrine: in the original every stone is bright green in its middle and runs out into black joints (the darker west wall is only the light of the drawing, no other stone: user 2027-01-02)
# (measured: 36,108,72 and 72,180,108 on 0,0,0; user 2027-01-02: 'bei diesen Waenden muessen wir echt nochmal ueber die Farbe drueber').  Kept in the corners of the stones: how far each looks away from the room.
static var joints := {}
static func boulders(meshes: Array, to: Vector3, key: String) -> void:
	for k in meshes.size():
		var m: MeshInstance3D = meshes[k]
		if m.mesh == null: continue
		var id := "%s/%d" % [key, k]
		var names := range(m.mesh.get_surface_count()).map(func(i): return m.mesh.surface_get_material(i).resource_name if m.mesh.surface_get_material(i) != null else "")
		if not names.any(func(q): return q in ["cave_bare_0", "cave_bare_1", "cave_bare_2", "cave_bare_3"]): continue
		var own := range(names.size()).map(func(i): return m.get_surface_override_material(i))
		if not joints.has(id) or joints[id][0] != m.mesh:
			var turn := m.global_basis.orthonormalized() if m.is_inside_tree() else m.basis.orthonormalized()
			var out := ArrayMesh.new()
			for i in names.size():
				var arr: Array = m.mesh.surface_get_arrays(i)
				if names[i] in ["cave_bare_0", "cave_bare_1", "cave_bare_2", "cave_bare_3"]:
					var tone := PackedColorArray()
					for n: Vector3 in arr[Mesh.ARRAY_NORMAL]:
						var w := turn * n
						var c := lerpf(0.10, 1.0, smoothstep(0.25, 0.97, w.dot(to))) * (1.0 + 0.55 * w.y)      # light from above
						tone.append(Color(c, c, c))
					arr[Mesh.ARRAY_COLOR] = tone
				out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
				out.surface_set_material(i, m.mesh.surface_get_material(i))
			if joints.size() > 60: joints.clear()
			joints[id] = [m.mesh, out]
		m.mesh = joints[id][1]
		for i in names.size():
			var a = own[i] if own[i] != null else m.mesh.surface_get_material(i)
			if names[i] in ["cave_bare_0", "cave_bare_1", "cave_bare_2", "cave_bare_3"] and a is BaseMaterial3D and not a.vertex_color_use_as_albedo:
				if not materials.has([a]):
					var b: BaseMaterial3D = a.duplicate()
					b.vertex_color_use_as_albedo = true
					materials[[a]] = b
				a = materials[[a]]
			if a != null: m.set_surface_override_material(i, a)
