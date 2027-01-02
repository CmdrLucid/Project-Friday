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
	"cave_crag": ["ledge", "ledge_n"], "cave_plates": ["flags", "flags_n"],
	"cave_crag_dry": ["ochre", "ledge_n"], "cave_crag_hot": ["brick_red", "ledge_n"],
	"mine_earth": ["earth", "earth_n"], "mine_earth_hot": ["rose", "earth_n"],
	"lab_rock_kaz": ["kaz", "cave_n"],
	"kaz_earth": ["earth", "earth_n", Color(.90, .98, .81)],
	"nole_floor": ["marl", "earth_n"], "nole_block": ["pale", "ledge_n"],
	"nole_wall": ["rust", "cave_n"], "nole_earth": ["clay", "earth_n"],
	"th_wall": ["rust", "cave_n"], "th_floor": ["marl", "earth_n", Color(.68, .71, .99)],
	"th_block": ["pale", "ledge_n", Color(.76, .76, 1.18)], "th_earth": ["clay", "earth_n", Color(.5, 1.12, .74)],
	"cave_moss": ["rust", "cave_n", Color(.75, .88, .85)], "cave_red": ["lava", "cave_n", Color(1.18, 1.25, 1.5)],
	"ground_grey": ["marl", "earth_n"], "bank_grey": ["ochre", "ledge_n"],
	"ground_red": ["rose", "earth_n", Color(1.09, 1, .8)], "bank_red": ["brick_red", "ledge_n"],
}
const WELL := {"cave_crag": ["blue", "ledge_n"], "cave_plates": ["well", "flags_n"]}
# The thieves' hideout in the colours of the original (measured on the ROM pictures 2027-01-02): olive and teal rock with gold moss, violet stone, dark green ground, green boulders. No picture of its own: "" = the paint of the model, only toned.
const HIDEOUT := {
	"th_wall": ["moss_rock", "cave_n", Color(.96, .93, 1.18)], "th_floor": ["marl", "earth_n", Color(.64, .67, 1.05)],
	"th_block": ["pale", "ledge_n", Color(.66, .70, 1.16)], "th_earth": ["moss_earth", "earth_n", Color(1.0, .98, 1.12)],
	"cave_bare_0": ["cave", "cave_n", Color(.72, 1.02, .84)], "cave_bare_1": ["cave", "cave_n", Color(.58, .92, .70)],
	"cave_bare_2": ["cave", "cave_n", Color(.80, 1.18, .94)], "cave_bare_3": ["cave", "cave_n", Color(.64, .98, .70)],
	"cave_crag_dark": ["ledge", "ledge_n", Color(.46, .66, .66)], "cave_plates": ["flags", "flags_n", Color(.84, .94, .98)],
	"th_brick": ["", "", Color(.66, .74, .70)], "th_plank": ["", "", Color(.60, .74, .74)],
}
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
	if area == "labyrinth": return
	for m: MeshInstance3D in meshes:
		if m.mesh == null: continue
		for i in m.mesh.get_surface_count():
			var old := m.get_active_material(i) as StandardMaterial3D
			if old == null: continue
			var key := old.resource_name
			if not SURFACES.has(key) and not (area == "thieves" and HIDEOUT.has(key)): continue
			var pair: Array = WELL[key] if area == "brunnen" and WELL.has(key) else HIDEOUT[key] if area == "thieves" and HIDEOUT.has(key) else SURFACES[key]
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
			if key.begins_with("cave_bare_"):
				paint.uv1_scale = Vector3.ONE * .125  # separate boulders use 16 units per repeat
				if area == "brunnen": paint.albedo_color *= Color(1.04, 1.12, .92)
			elif area == "destel":
				paint.uv1_scale = Vector3.ONE * .25  # 32 units per old tile
			elif key in ["th_floor", "nole_floor", "nole_earth", "th_earth"]:
				# Carry the tread onto rolled rims whose old UVs start over on each side.
				paint.uv1_triplanar = true
				paint.uv1_world_triplanar = true
				paint.uv1_scale = Vector3.ONE * .125
			materials[variant] = paint
			m.set_surface_override_material(i, paint)
