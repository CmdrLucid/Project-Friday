extends Node3D
const Pad := preload("res://pad.gd")       # the controller that is being used
# Project-Friday remake, Godot front end step 1 (2026-12-20, user: 'mach mal Schritt 1'):
# a viewer for the finished style-C models (Massan house, Massan villagers, Nigel with his 16 clips)
# on a meadow, warm sun with soft shadows, free orbit camera (the remake camera turns freely, user 2026-12-20).
# No game link yet. The models are loaded at run time from the player's own folder (never in git):
#   $LANDSTALKER_REMAKE_ASSETS or ~/.landstalker_remake/assets
# Sizes: the models are built in game units (16 per cell, Nigel ~32 high); the world root is scaled 1/16
# so one cell = one metre for the camera, shadows and fog.
# Test aid: LANDSTALKER_GODOT_SHOT=<file.png>[,frames[,yaw[,pitch[,dist[,clip]]]]] renders, saves one picture and quits.

const CELL := 16.0

# what stands where (cells, relative to the house centre; yaw in degrees; anim = clip to loop)
const LAYOUT := [
	{"file": "massan_house/massan_house_A.glb", "pos": Vector2(0, 0), "yaw": 0.0, "anim": "", "centre": true, "house": true},
	{"file": "nigel_study/shoulder02/Nigel.glb", "pos": Vector2(1.0, 4.2), "yaw": 20.0, "anim": "Stand", "hero": true},
	{"file": "massan_villager/Massan.glb", "pos": Vector2(-2.2, 3.8), "yaw": 40.0, "anim": "Stand"},
	{"file": "massan_woman/ochre/Massan.glb", "pos": Vector2(3.4, 2.6), "yaw": -40.0, "anim": "Stand"},
	{"file": "massan_child/Massan_Kind.glb", "pos": Vector2(-0.8, 5.4), "yaw": 10.0, "anim": "Walk"},
	{"file": "massan_bear01/Massan.glb", "pos": Vector2(4.2, -1.0), "yaw": -70.0, "anim": "Walk"},
]

var world: Node3D
var cam: Camera3D
var yaw := 35.0
var pitch := -32.0
var dist := 13.0
var target := Vector3(0.6, 1.2, 1.6)
var hero_player: AnimationPlayer
var hero_clips: PackedStringArray = []
var hero_clip := 0
var label: Label
var shot := {}
var frame := 0
var dragging := false

# Use the same skeleton, animation player and expression tracks at both distances.
# Keep the study and its cache separate. Settings: auto (default), study, near, far.
var detail_mode := OS.get_environment("LANDSTALKER_GODOT_DETAIL")
var detail_pairs: Array[Dictionary] = []
var prop_scenes: Dictionary = {}
static var kept := {}                  # models that stay in memory from one place to the next (the landscape: crossing into the neighbouring room must not stop the picture), path -> PackedScene
static var keep := false                # route.gd: on while he walks in a landscape
const KEEP_MOST := 200
static var warming := 0
func _warm(path: String) -> void:      # reads a model beside the game (a thread) into `kept`; only what is in the cache already
	if kept.has(path) or not FileAccess.file_exists(path): return
	var cpath := _cache_dir() + "/" + _cache_key(path)
	if not FileAccess.file_exists(cpath) or FileAccess.get_modified_time(cpath) < FileAccess.get_modified_time(path): return
	if ResourceLoader.load_threaded_request(cpath, "", false, ResourceLoader.CACHE_MODE_IGNORE) != OK: return
	kept[path] = null
	warming += 1
	jobs_[path] = cpath
static var jobs_ := {}                 # model -> its file in the cache, being read
static func take_jobs() -> void:       # route.gd, every pass: what is ready goes into `kept`; one a pass
	for path in jobs_:
		var how := ResourceLoader.load_threaded_get_status(jobs_[path])
		if how == ResourceLoader.THREAD_LOAD_IN_PROGRESS: continue
		var ps = ResourceLoader.load_threaded_get(jobs_[path]) if how == ResourceLoader.THREAD_LOAD_LOADED else null
		jobs_.erase(path)
		warming -= 1
		kept.erase(path)
		if ps is PackedScene: _keep(path, ps)
		return
static var wavs := {}                  # sounds read once: every change of room read them all anew (0.12 s)
static func _wav(file: String) -> AudioStreamWAV:
	if not wavs.has(file): wavs[file] = AudioStreamWAV.load_from_file(file)
	return wavs[file]

static func _keep(path: String, ps: PackedScene) -> void:
	if not keep: return
	if kept.size() >= KEEP_MOST: kept.erase(kept.keys()[0])
	kept[path] = ps

const SHRUB := "massan_square/Shrub.glb"

func _bank_layout() -> Array:
	# The model ends at the room boundary. Place the fence and actor separately.
	var items := [
		{"file": "massan_square/SouthBank.glb", "pos": Vector2.ZERO, "yaw": 0.0},
		{"file": "nigel_study/shoulder02/Nigel.glb", "pos": Vector2(7, -14) / CELL, "height": 4.0, "yaw": -15.0, "anim": "Stand", "hero": true}
	]
	for side in [-1, 1]:
		for i in 6:
			var suffix := "B" if i % 2 else ""
			if i == 0:
				suffix = "EndR" if side < 0 else "EndL"
			items.append({"file": "massan_square/Fence" + suffix + ".glb", "pos": Vector2(side * (2.5 + i), -4.5), "height": 4.0, "yaw": 0.0})
	return items

func _fence_layout() -> Array:
	# Entrance on the south side. Four open cells separate the two end pieces.
	var items := [{"file": "nigel_study/shoulder02/Nigel.glb", "pos": Vector2.ZERO, "yaw": 15.0, "anim": "Stand", "hero": true}]
	for side in [-1, 1]:
		var end := "EndL" if side == 1 else "EndR"
		for i in 3:
			var suffix: String = [end, "", "B"][i]
			items.append({"file": "massan_square/Fence" + suffix + ".glb", "pos": Vector2(side * (2.5 + i), 0), "yaw": 0.0})
	items.append({"file": "massan_square/FenceCorner.glb", "pos": Vector2(5.5, 0), "yaw": 0.0})
	for i in 3:
		var suffix: String = ["", "B", "EndR"][i]
		items.append({"file": "massan_square/Fence" + suffix + ".glb", "pos": Vector2(5.5, -1 - i), "yaw": 90.0})
	return items

func _square_layout() -> Array:
	# LANDSTALKER_GODOT_SQUARE=1 shows the square props at their exported heights.
	var items := [
		{"file": SHRUB, "pos": Vector2(-3.05, 1.65), "yaw": -26.0},
		{"file": "massan_square/Pine.glb", "pos": Vector2(-3, 0), "yaw": 20.0},
		{"file": "massan_square/Bear.glb", "pos": Vector2(0, -0.5), "yaw": 0.0},
		{"file": "massan_villager/Massan.glb", "pos": Vector2(-1.5, 0.45), "yaw": 28.0, "anim": "Stand"},
		{"file": "nigel_study/shoulder02/Nigel.glb", "pos": Vector2(2, 0.5), "yaw": -32.0, "anim": "Stand", "hero": true, "height": 1.0},
	]
	for x in [1.5, 2.5, 3.5]:
		for z in [0, 1]:
			items.append({"file": SHRUB, "pos": Vector2(x, z), "yaw": 90.0 * (x - 1.5 + 2*z)})
	_mark_hedges(items)
	return items

func _mark_hedges(items: Array) -> void:
	# Use cardinal neighbours on the same floor. A decoration standing alone
	# (e.g. by house A) keeps its natural crown and has no walkable cell.
	var shrubs := {}
	for item in items:
		if item.file == SHRUB:
			var p: Vector2 = item.pos
			shrubs[Vector3(p.x, item.get("height", 0.0), p.y)] = item
	var directions := [Vector3.RIGHT, Vector3.BACK, Vector3.LEFT, Vector3.FORWARD]
	var shapes := ["JoinEast", "JoinSouth", "JoinWest", "JoinNorth"]
	for pos in shrubs:
		var bush: Dictionary = shrubs[pos]
		# A positive quarter turn maps local east to world north.
		var turns := roundi(bush.yaw / 90.0)
		var joins := []
		for i in 4:
			if shrubs.has(pos + directions[posmod(i - turns, 4)]):
				joins.append(shapes[i])
		if not joins.is_empty():
			joins.append("Hedge")
		bush.joins = joins

func _add_bush_surface(model: Node3D) -> void:
	# One room cell per bush. The rounded sprays overhang this level top.
	var body := StaticBody3D.new()
	body.name = "BushSurface"
	var shape := CollisionShape3D.new()
	var cell := BoxShape3D.new()
	cell.size = Vector3.ONE * CELL
	shape.shape = cell
	shape.position.y = CELL * 0.5
	body.add_child(shape)
	model.add_child(body)

const Lamp := preload("res://lamp.gd")
const Flow := preload("res://flow.gd")
func _lit(n: Node3D) -> Node3D:       # what burns brings its flames and its light along, water and lava flow
	if n != null:
		Lamp.fit(n)
		Flow.fit(n)
	return n

func _model(base: String, entry: Dictionary) -> Node3D:
	var n := _open_model(base, entry)
	if n: n.set_meta("file", entry["file"])      # voices.gd: who it is
	return n

func _open_model(base: String, entry: Dictionary) -> Node3D:
	var rel: String = entry["file"]
	var original := base.path_join(rel)
	# LANDSTALKER_GODOT_HOUSE selects a single building for preview. The study keeps its room-space origin.
	var house: bool = entry.get("house", false)
	if house:
		var variant := OS.get_environment("LANDSTALKER_GODOT_HOUSE")
		if variant not in ["A", "B", "C", "D", "E", "F", "G"]:
			variant = "A"
		rel = "massan_homes/Massan_" + variant + ".glb"
	var near_path := base.path_join("game/near").path_join(rel)
	var far_path := base.path_join("game/far").path_join(rel)
	if (detail_mode == "study" and not rel.begins_with("massan_square/") and not rel.begins_with("massan_animals/")) or not FileAccess.file_exists(near_path):
		return _lit(_load_glb(original))
	if not house and FileAccess.file_exists(original) and FileAccess.get_modified_time(original) > FileAccess.get_modified_time(near_path):
		push_warning("Study updated, rebuild game models for " + rel)
		return _lit(_load_glb(original))
	var near_model := _load_glb(near_path)
	if near_model == null:
		push_warning("Using study for " + rel)
		return _lit(_load_glb(original))
	if house:
		near_model.set_meta("centred_house", true)
	if detail_mode == "near" or not FileAccess.file_exists(far_path):
		return _lit(near_model)
	if FileAccess.get_modified_time(far_path) < FileAccess.get_modified_time(near_path):
		return _lit(near_model)
	var far_model := _load_glb(far_path)
	if far_model == null:
		return _lit(near_model)
	var parts := []
	var valid := true
	for item in near_model.find_children("*", "MeshInstance3D", true, false):
		var inst := item as MeshInstance3D
		var other := far_model.get_node_or_null(near_model.get_path_to(inst)) as MeshInstance3D
		if other == null or not other.mesh or not inst.mesh or inst.get_blend_shape_count() != other.get_blend_shape_count():
			valid = false
			break
		for i in inst.get_blend_shape_count():
			if inst.mesh.get_blend_shape_name(i) != other.mesh.get_blend_shape_name(i):
				valid = false
				break
		parts.append([inst, inst.mesh, other.mesh])
	far_model.free()
	if valid and not parts.is_empty():
		detail_pairs.append({"model":near_model, "parts":parts, "far":false})
	else:
		push_warning("Incompatible distance model for " + rel)
	return near_model

func _update_detail() -> void:
	for pair in detail_pairs:
		var model: Node3D = pair.model
		var distance := cam.global_position.distance_to(model.global_position + Vector3.UP)
		# Different thresholds prevent repeated swaps at the boundary.
		var distant := detail_mode == "far" or distance > (19.0 if pair.far else 22.0)
		if distant == pair.far:
			continue
		pair.far = distant
		for part in pair.parts:
			var inst: MeshInstance3D = part[0]
			var values: Array[float] = []
			for i in inst.get_blend_shape_count():
				values.append(inst.get_blend_shape_value(i))
			inst.mesh = part[2] if distant else part[1]
			for i in values.size():
				inst.set_blend_shape_value(i, values[i])

func _ready() -> void:
	_parse_shot()
	_build_environment()
	world = Node3D.new()
	world.scale = Vector3.ONE / CELL
	add_child(world)
	_build_ground()
	var base: String = preload("res://where.gd").assets()
	var missing := []
	# LANDSTALKER_GODOT_SQUARE selects the square (1), fence, rock or bank preview.
	var square := OS.get_environment("LANDSTALKER_GODOT_SQUARE")
	var layout := LAYOUT
	if square == "bank":
		layout = _bank_layout()
		target = Vector3(0, 2.45, -1.32)
		if shot.is_empty():
			dist = 16.8
			yaw = 16
			pitch = -22
	elif square == "rock":
		layout = [
			{"file": "massan_square/WestRock.glb", "pos": Vector2.ZERO, "yaw": 0.0},
			{"file": "massan_square/Pine.glb", "pos": Vector2(-44, 27) / CELL, "yaw": 0.0},
			{"file": "nigel_study/shoulder02/Nigel.glb", "pos": Vector2(31, 34) / CELL, "yaw": -12.0, "anim": "Stand", "hero": true},
		]
		target = Vector3(-0.25, 2.25, 0.375)
		if shot.is_empty():
			dist = 11.4
			yaw = 18
			pitch = -18
	elif square == "fence":
		layout = _fence_layout()
		target = Vector3(0.65, 0.95, -0.8)
		if shot.is_empty():
			dist = 10.5
			yaw = 17
			pitch = -18
	elif square == "1":
		layout = _square_layout()
		target = Vector3(0.25, 1.3, 0.25)
		if shot.is_empty():
			dist = 8.5
			yaw = 14
			pitch = -19
	var show := OS.get_environment("LANDSTALKER_GODOT_SHOW")   # test aid: JSON {"items": [{"file", "x", "y" (cells), "yaw", "height" (cells), "anim"}], "target": [x, y, z]} = any models on the meadow
	if show != "":
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(show))
		layout = []
		for i in d["items"]:
			layout.append({"file": i["file"], "pos": Vector2(i["x"], i["y"]), "yaw": float(i.get("yaw", 0)), "height": float(i.get("height", 0)), "anim": i.get("anim", "")})
		target = Vector3(d["target"][0], d["target"][1], d["target"][2])
	for e in layout:
		var n := _model(base, e)
		if n == null:
			missing.append(e["file"])
			continue
		n.position = Vector3(e["pos"].x * CELL, e.get("height", 0.0) * CELL, e["pos"].y * CELL)
		if e.get("centre", false) and not n.has_meta("centred_house"):   # models built at their place in the room (e.g. massan_house_vc): put the footprint centre on pos
			var bb := _aabb(n, Transform3D.IDENTITY)
			n.position -= Vector3(bb.get_center().x, 0, bb.get_center().z)
		n.rotation_degrees.y = e["yaw"]
		world.add_child(n)
		if e.has("joins") and not e.joins.is_empty():
			for part in n.find_children("*", "MeshInstance3D", true, false):
				var inst := part as MeshInstance3D
				for key in e.joins:
					var index := inst.find_blend_shape_by_name(key)
					if index != -1:
						inst.set_blend_shape_value(index, 1.0)
					else:
						push_warning("Rebuild Shrub.glb with the missing shape " + key)
			_add_bush_surface(n)
		var ap := _find_player(n)
		if ap:
			for c in ap.get_animation_list():
				ap.get_animation(c).loop_mode = Animation.LOOP_LINEAR
			if e["anim"] != "" and ap.has_animation(e["anim"]):
				ap.play(e["anim"])
		if n.has_meta("centred_house") and OS.get_environment("LANDSTALKER_GODOT_HOUSE") == "G" and shot.is_empty():
			# Frame the entire 15-course inn, including the ridge.
			target = Vector3(0, 4.0, 0)
			dist = 17.0
		if e.get("hero", false) and ap:
			hero_player = ap
			hero_clips = ap.get_animation_list()
			hero_clip = max(0, hero_clips.find("Stand"))
	cam = Camera3D.new()
	cam.fov = 40.0
	cam.near = 0.05
	cam.far = 400.0
	add_child(cam)
	_build_ui(missing, base)
	if shot.has("clip") and hero_player and hero_player.has_animation(shot["clip"]):
		hero_clip = hero_clips.find(shot["clip"])
		hero_player.play(shot["clip"])
	_update_camera()
	_update_label()
	print("godot viewer: models in after %d ms, %d distance pairs" % [Time.get_ticks_msec(), detail_pairs.size()])

func _parse_shot() -> void:
	var s := OS.get_environment("LANDSTALKER_GODOT_SHOT")
	if s == "":
		return
	var p := s.split(",")
	shot["file"] = p[0]
	shot["frames"] = int(p[1]) if p.size() > 1 else 90
	if p.size() > 2: yaw = float(p[2])
	if p.size() > 3: pitch = float(p[3])
	if p.size() > 4: dist = float(p[4])
	if p.size() > 5: shot["clip"] = p[5]

func _load_glb(path: String) -> Node3D:
	# Repeated props share their mesh and texture even on the first import.
	var reusable := path.contains("/massan_square/")
	if kept.get(path) != null:
		var there: PackedScene = kept[path]
		kept.erase(path)                 # used last = thrown out last
		kept[path] = there
		return there.instantiate()
	if prop_scenes.has(path):
		return prop_scenes[path].instantiate()
	# a glb is read once and kept as a Godot scene in ~/.landstalker_remake/godot_cache;
	# the cache is used while it is newer than the glb
	if not FileAccess.file_exists(path):
		push_warning("missing model: " + path)
		return null
	var cdir := _cache_dir()
	var cpath := cdir + "/" + _cache_key(path)
	if FileAccess.file_exists(cpath) and FileAccess.get_modified_time(cpath) >= FileAccess.get_modified_time(path):
		var ps := ResourceLoader.load(cpath, "", ResourceLoader.CACHE_MODE_IGNORE) as PackedScene
		if ps:
			_keep(path, ps)
			if reusable:
				prop_scenes[path] = ps
			return ps.instantiate() as Node3D
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	# 8 = EditorSceneFormatImporter.IMPORT_GENERATE_TANGENT_ARRAYS: our glb files carry no tangents, without them a normal map (walls, rock, floors) is lit from random sides
	if doc.append_from_file(path, st, 8) != OK:
		push_warning("cannot read: " + path)
		return null
	_drop_false_relief(st)
	# A constant bone track can reset the previous clip's pose (e.g. the sword after Slash).
	var n := doc.generate_scene(st, 60.0, false, false) as Node3D
	if n:
		_own(n, n)
		_share_textures(n, cdir, n.find_children("*", "Skeleton3D", true, false).is_empty())
		var pk := PackedScene.new()
		if pk.pack(n) == OK:
			ResourceSaver.save(pk, cpath, ResourceSaver.FLAG_COMPRESS)
		if reusable:
			prop_scenes[path] = pk
	return n

# Version of the cached scenes: v2 (2026-12-25) keeps every picture ONCE in godot_cache/tex (packed, without loss) and the scenes, packed as well, point to it.
# Before, each scene carried its own unpacked copies (a 5 MB room became 35 to 42 MB; the folder had grown to 8.8 GB). Files of older versions are deleted once.
# v3 (2026-12-27): the pictures of things carry smaller copies of themselves (_share_material).  Each version has a FOLDER of its own (godot_cache/v3): an older copy of the game
# that still runs somewhere deletes strange files in godot_cache itself, not in a folder below it.
const CACHE_V := "v3"
func _cache_key(path: String) -> String:
	return path.replace(preload("res://where.gd").assets(), "/.landstalker_remake/assets").replace(preload("res://where.gd").home(), "").replace("/", "_").replace(":", "").replace(".glb", ".scn")
var _cache_clean := false

func _cache_dir() -> String:
	var cdir := OS.get_environment("LANDSTALKER_GODOT_CACHE")      # test aid: a cache folder of its own (empty = ~/.landstalker_remake/godot_cache)
	if cdir == "":
		cdir = preload("res://where.gd").data().path_join("godot_cache")
	var mine := cdir.path_join(CACHE_V)
	if not _cache_clean:
		_cache_clean = true
		for f in DirAccess.get_files_at(cdir) if DirAccess.dir_exists_absolute(cdir) else PackedStringArray():      # v2 lay in the folder itself: first the scenes, then the pictures they point to
			if f.ends_with(".scn"): DirAccess.remove_absolute(cdir.path_join(f))
		for f in DirAccess.get_files_at(cdir + "/tex") if DirAccess.dir_exists_absolute(cdir + "/tex") else PackedStringArray():
			if f.ends_with(".res"): DirAccess.remove_absolute(cdir.path_join("tex").path_join(f))
	DirAccess.make_dir_recursive_absolute(mine + "/tex")
	return mine

func _share_textures(n: Node, cdir: String, calm: bool) -> void:
	if n is MeshInstance3D:
		var mi := n as MeshInstance3D
		if mi.material_override is BaseMaterial3D:
			_share_material(mi.material_override as BaseMaterial3D, cdir, calm)
		if mi.mesh:
			for i in mi.mesh.get_surface_count():
				if mi.mesh.surface_get_material(i) is BaseMaterial3D:
					_share_material(mi.mesh.surface_get_material(i) as BaseMaterial3D, cdir, calm)
			for i in mi.get_surface_override_material_count():
				if mi.get_surface_override_material(i) is BaseMaterial3D:
					_share_material(mi.get_surface_override_material(i) as BaseMaterial3D, cdir, calm)
	for c in n.get_children():
		_share_textures(c, cdir, calm)

const SMALLEST := 64                   # pixels: smaller pictures are plain colours side by side, their small copies would mix them
# calm = the pictures get smaller and smaller copies (mipmaps).  The glb reader makes none: the brick walls of Mercator glittered and swam in patterns from afar (seen in the teaser, 2026-12-27).
# Not for figures (their pictures hold face, cloth and hair side by side) and not for leaves cut out by transparency (they would get thin far away).
func _share_material(m: BaseMaterial3D, cdir: String, calm: bool) -> void:
	calm = calm and m.transparency == BaseMaterial3D.TRANSPARENCY_DISABLED and m.texture_filter in [BaseMaterial3D.TEXTURE_FILTER_LINEAR, BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS]
	if calm: m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	for k in BaseMaterial3D.TEXTURE_MAX:
		var t := m.get_texture(k)
		if t == null or t.resource_path != "":
			continue
		var img := t.get_image()
		if img == null:
			continue
		var hc := HashingContext.new()
		hc.start(HashingContext.HASH_MD5)
		hc.update(img.get_data())
		var small := calm and mini(img.get_width(), img.get_height()) >= SMALLEST and not img.has_mipmaps() and not img.is_compressed()
		var relief := k == BaseMaterial3D.TEXTURE_NORMAL
		var tp := cdir.path_join("tex/%s_%dx%d_%d%s.res" % [hc.finish().hex_encode(), img.get_width(), img.get_height(), img.get_format(), ("n" if relief else "s") if small else ""])
		if not FileAccess.file_exists(tp):
			if small: img.generate_mipmaps(relief)
			ResourceSaver.save(ImageTexture.create_from_image(img), tp, ResourceSaver.FLAG_COMPRESS)
		var r := ResourceLoader.load(tp) as Texture2D
		if r:
			m.set_texture(k, r)

func _drop_false_relief(st: GLTFState) -> void:
	# The bears and villagers (recipes/massan_bear01.py and its children) use their colour picture as height of a bump node; Blender's exporter
	# then writes the COLOUR picture as normal map. Read as directions it lights fur and cloth from wrong sides (user 2026-12-23: dark blotches on faces and shoulders).
	var mats: Array = st.materials
	var j: Array = st.json.get("materials", [])
	var tex: Array = st.json.get("textures", [])
	for i in mini(mats.size(), j.size()):
		var c = j[i].get("pbrMetallicRoughness", {}).get("baseColorTexture")
		var n = j[i].get("normalTexture")
		if c != null and n != null and tex[int(c.index)].get("source") == tex[int(n.index)].get("source") and mats[i] is BaseMaterial3D:
			(mats[i] as BaseMaterial3D).normal_enabled = false
			(mats[i] as BaseMaterial3D).normal_texture = null

func _own(root: Node, n: Node) -> void:
	for c in n.get_children():
		c.owner = root
		_own(root, c)

func _aabb(n: Node, xf: Transform3D) -> AABB:
	var r := AABB()
	var first := true
	var t := xf
	if n is Node3D:
		t = xf * (n as Node3D).transform
	if n is MeshInstance3D and (n as MeshInstance3D).mesh:
		r = t * (n as MeshInstance3D).mesh.get_aabb()
		first = false
	for c in n.get_children():
		var b := _aabb(c, t)
		if b.size != Vector3.ZERO:
			r = b if first else r.merge(b)
			first = false
	return r

func _find_player(n: Node) -> AnimationPlayer:
	if n is AnimationPlayer:
		return n
	for c in n.get_children():
		var r := _find_player(c)
		if r:
			return r
	return null

func _build_environment() -> void:
	# style C: warm sun, soft shadows, ambient occlusion, gentle glow, a little depth of field
	var env := Environment.new()
	var sky := Sky.new()
	var sm := ProceduralSkyMaterial.new()
	sm.sky_top_color = Color(0.42, 0.62, 0.88)
	sm.sky_horizon_color = Color(0.86, 0.84, 0.76)
	sm.ground_bottom_color = Color(0.30, 0.34, 0.22)
	sm.ground_horizon_color = Color(0.70, 0.72, 0.58)
	sky.sky_material = sm
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.8
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_white = 6.0
	env.ssao_enabled = true
	env.ssao_radius = 0.6
	env.ssao_intensity = 1.6
	env.glow_enabled = true
	env.glow_intensity = 0.35
	env.glow_bloom = 0.05
	var we := WorldEnvironment.new()
	we.environment = env
	var attr := CameraAttributesPractical.new()
	attr.dof_blur_far_enabled = OS.get_environment("LANDSTALKER_GODOT_DOF") != "0"      # test aid: LANDSTALKER_GODOT_DOF=0 = no blur far away, for sharp overview pictures
	attr.dof_blur_far_distance = 30.0
	attr.dof_blur_far_transition = 20.0
	attr.dof_blur_amount = 0.06
	we.camera_attributes = attr
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.9, 0.76)
	sun.light_energy = 1.35
	sun.shadow_enabled = true
	# no sun size: Godot builds that soft edge from scattered samples, close up it was a dotted pattern under Nigel's fringe (user 2026-12-22)
	sun.light_angular_distance = 0.0
	sun.directional_shadow_max_distance = 60.0
	sun.shadow_blur = 2.0
	sun.shadow_bias = 0.03                # small, so that the thin gap under the fringe still gets its shadow
	sun.shadow_normal_bias = 1.0
	sun.rotation_degrees = Vector3(-48, -35, 0)
	add_child(sun)
	_look(env, sun)

func _colour() -> float:
	# strength of the colours, one value for every place (user 2026-12-22, after the first room: 'ein bisschen zu gut gemeint', 1.18 before); the contrast stays
	# LANDSTALKER_GODOT_COLOUR=<number> for comparison
	var pick := OS.get_environment("LANDSTALKER_GODOT_COLOUR")
	return float(pick) if pick != "" else 0.94

func _look(env: Environment, sun: DirectionalLight3D) -> void:
	# against the milky picture: less sky light in the shadows, stronger sun, contrast and colour. Default 2 (user 2026-12-22).
	# LANDSTALKER_GODOT_LOOK=0..3 for comparison: 0 = the pale picture before, 3 = strong
	var pick := OS.get_environment("LANDSTALKER_GODOT_LOOK")
	var n := int(pick) if pick != "" else 2
	if n < 1 or n > 3:
		return
	env.ambient_light_energy = [0.66, 0.56, 0.46][n - 1]
	sun.light_energy = [1.5, 1.65, 1.8][n - 1]
	env.adjustment_enabled = true
	env.adjustment_contrast = [1.08, 1.15, 1.22][n - 1]
	env.adjustment_saturation = _colour() if n == 2 else [1.10, 1.18, 1.26][n - 1]
	env.adjustment_brightness = [1.0, 1.0, 1.02][n - 1]

func _build_ground() -> void:
	var pm := PlaneMesh.new()
	pm.size = Vector2(60, 60) * CELL
	var mat := StandardMaterial3D.new()
	var nt := NoiseTexture2D.new()
	var noise := FastNoiseLite.new()
	noise.frequency = 0.05
	nt.noise = noise
	nt.seamless = true
	var grad := Gradient.new()
	grad.set_color(0, Color(0.30, 0.50, 0.20))
	grad.set_color(1, Color(0.44, 0.64, 0.28))
	nt.color_ramp = grad
	mat.albedo_texture = nt
	mat.uv1_scale = Vector3(14, 14, 1)
	mat.roughness = 1.0
	pm.material = mat
	var mi := MeshInstance3D.new()
	mi.mesh = pm
	world.add_child(mi)

func _build_ui(missing: Array, base: String) -> void:
	var cl := CanvasLayer.new()
	add_child(cl)
	label = Label.new()
	label.anchor_top = 1.0                 # bottom left: at the top the hearts and the sword gauge lay over the room number (user 2027-01-01)
	label.anchor_bottom = 1.0
	label.offset_left = 12.0
	label.offset_top = -10.0
	label.offset_bottom = -10.0
	label.grow_vertical = Control.GROW_DIRECTION_BEGIN      # several lines grow upwards
	label.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8))
	label.add_theme_constant_override("shadow_offset_x", 1)
	label.add_theme_constant_override("shadow_offset_y", 1)
	label.add_theme_font_size_override("font_size", 24)
	label.add_theme_constant_override("outline_size", 6)
	label.add_theme_color_override("font_outline_color", Color(0.05, 0.03, 0.10))
	cl.add_child(label)
	label.add_child(preload("res://room_number.gd").new(self))      # big: to be read on a television
	if missing.size() > 0:
		var w := Label.new()
		w.position = Vector2(12, 740)
		w.add_theme_color_override("font_color", Color(1, 0.5, 0.4))
		w.text = "Missing in " + base + ":\n" + "\n".join(missing)
		cl.add_child(w)

func _update_label() -> void:
	if shot.size() > 0:
		label.text = ""
		return
	var clip: String = hero_clips[hero_clip] if hero_clips.size() > 0 else "-"
	label.text = "Nigel: %s  (%d / %d)\nA / Space: next clip   B / Backspace: previous\nRight stick / mouse drag: turn the camera   L2 R2 / wheel: zoom   left stick / WASD: move\nStart / Esc: quit" % [clip, hero_clip + 1, hero_clips.size()]

func _next_clip(d: int) -> void:
	if hero_player == null or hero_clips.size() == 0:
		return
	hero_clip = (hero_clip + d + hero_clips.size()) % hero_clips.size()
	hero_player.play(hero_clips[hero_clip], 0.2)
	_update_label()

func _update_camera() -> void:
	pitch = clamp(pitch, -85.0, -5.0)
	dist = clamp(dist, 3.0, 60.0)
	var b := Basis.from_euler(Vector3(deg_to_rad(pitch), deg_to_rad(yaw), 0))
	cam.position = target + b * Vector3(0, 0, dist)
	cam.look_at(target, Vector3.UP)
	_update_detail()

func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventMouseButton:
		if ev.button_index == MOUSE_BUTTON_LEFT or ev.button_index == MOUSE_BUTTON_RIGHT:
			dragging = ev.pressed
		elif ev.button_index == MOUSE_BUTTON_WHEEL_UP and ev.pressed:
			dist *= 0.9
		elif ev.button_index == MOUSE_BUTTON_WHEEL_DOWN and ev.pressed:
			dist *= 1.1
	elif ev is InputEventMouseMotion and dragging:
		yaw -= ev.relative.x * 0.3
		pitch -= ev.relative.y * 0.3
	elif ev is InputEventJoypadButton and Pad.mine(ev) and ev.pressed:
		match ev.button_index:
			JOY_BUTTON_A: _next_clip(1)
			JOY_BUTTON_B: _next_clip(-1)
			JOY_BUTTON_START: get_tree().quit()
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		match ev.keycode:
			KEY_SPACE: _next_clip(1)
			KEY_BACKSPACE: _next_clip(-1)
			KEY_ESCAPE: get_tree().quit()

func _process(dt: float) -> void:
	# pad: right stick turns, left stick moves the look point, triggers zoom
	var rx := Pad.axis(JOY_AXIS_RIGHT_X)
	var ry := Pad.axis(JOY_AXIS_RIGHT_Y)
	var lx := Pad.axis(JOY_AXIS_LEFT_X)
	var ly := Pad.axis(JOY_AXIS_LEFT_Y)
	var zt := Pad.axis(JOY_AXIS_TRIGGER_RIGHT) - Pad.axis(JOY_AXIS_TRIGGER_LEFT)
	if abs(rx) > 0.15: yaw -= rx * 120.0 * dt
	if abs(ry) > 0.15: pitch -= ry * 80.0 * dt
	if abs(zt) > 0.1: dist *= 1.0 - zt * 1.2 * dt
	var mv := Vector2(lx if abs(lx) > 0.15 else 0.0, ly if abs(ly) > 0.15 else 0.0)
	if Input.is_key_pressed(KEY_A): mv.x -= 1
	if Input.is_key_pressed(KEY_D): mv.x += 1
	if Input.is_key_pressed(KEY_W): mv.y -= 1
	if Input.is_key_pressed(KEY_S): mv.y += 1
	if mv.length() > 0:
		var fwd := Vector3(-sin(deg_to_rad(yaw)), 0, -cos(deg_to_rad(yaw)))
		var right := Vector3(cos(deg_to_rad(yaw)), 0, -sin(deg_to_rad(yaw)))
		target += (right * mv.x - fwd * mv.y) * 6.0 * dt
	_update_camera()
	if shot.size() > 0:
		frame += 1
		if frame % 30 == 0:
			print("godot viewer: frame %d at %d ms" % [frame, Time.get_ticks_msec()])
		if frame == shot["frames"]:
			var img := get_viewport().get_texture().get_image()
			img.save_png(shot["file"])
			print("godot viewer: picture ", shot["file"])
			get_tree().quit()
