extends CanvasLayer
# Heights as drawn in the classic game (menu Options, row "Classic Heights", user 2027-01-01: "Die Hoehen wirken rund 20 Prozent groesser ... laesst sich da irgendwas tun?").
# The original draws 16 units of height as 16 points, a lens at its angle (30 degrees) shows them as 19.6: every step, wall and house looked a fifth too tall.
# So the PICTURE is pressed together along the vertical of the world, nothing else: map, jumps, hits and the camera of the scripts know nothing of it.
# How: the engine straightens every camera, a pressed one cannot be handed to it.  But the picture of a pressed world is the picture of the true one seen more steeply, drawn on a sheet that is
# higher and squeezed when it is shown (a 3 x 3 matrix = upright triangle x turn).  The true scene is drawn by a lens of its own into that sheet (same world, same settings), the sheet lies under all
# writing; off = the sheet is gone and everything is drawn as before.
# Figures keep their size: whatever has a skeleton is stretched by as much as the picture is pressed.
const PRESS := 0.8165                 # 1 / (sqrt(2) * cos(30 degrees))
static var on := true                 # the switch
var active := false                   # the switch, and the place can be shown so
var bones: Array = []                 # [skeleton, its own scale, its own place]
var stretched := false
var sheet: SubViewport
var lens: Camera3D
var shown: TextureRect

func _enter_tree() -> void:
	layer = -128                       # under everything that is written or painted
	process_mode = Node.PROCESS_MODE_ALWAYS
	process_priority = 10000           # after everything that moves figures and camera
	get_tree().node_added.connect(_came)
	RenderingServer.frame_pre_draw.connect(_aim)

static func wanted() -> bool:
	var e := OS.get_environment("LANDSTALKER_GODOT_FLAT")      # test aid: 0 = heights as a lens sees them, 1 = as drawn in the classic game, whatever the settings say
	return e == "1" if e != "" else bool(preload("res://menu.gd").settings().get("classic_heights", true))

func _came(n: Node) -> void:
	# the slimes are the only living ones without bones
	if n.has_meta("rides"): return        # hangs on a figure that is stretched itself (staff.gd)
	if (n is Skeleton3D or n is MeshInstance3D and String(n.name).begins_with("Slime")) and n.get_viewport() == get_tree().root:
		# its own measures are written on it: a figure that comes into the tree again, or a copy of one, may be stretched already and was stretched once more (user 2027-01-01: villagers pulled long)
		if not n.has_meta("own_size"): n.set_meta("own_size", [n.scale, n.position])
		else:                              # it was out of the tree while the switch was turned
			n.scale = n.get_meta("own_size")[0]
			n.position = n.get_meta("own_size")[1]
		if not n.has_meta("flat_id") or n.get_meta("flat_id") != n.get_instance_id():
			n.set_meta("flat_id", n.get_instance_id())
			bones.append([n, n.get_meta("own_size")[0], n.get_meta("own_size")[1]])

func _can(cam: Camera3D) -> bool:      # a tilted horizon or a painted background behind the scene (the lookouts) cannot be shown on the sheet
	if cam == null or cam.projection == Camera3D.PROJECTION_FRUSTUM or absf(cam.global_basis.x.normalized().y) > 0.01: return false
	var e := get_viewport().find_world_3d().environment
	return e == null or e.background_mode != Environment.BG_CANVAS

func _process(_dt: float) -> void:
	var root := get_tree().root
	var cam := root.get_camera_3d()
	active = on and _can(cam)
	if active and sheet == null: _open()
	elif not active and sheet != null: _shut()
	if active or stretched: _stretch()

func _stretch() -> void:
	var left: Array = []
	for b in bones:
		if not is_instance_valid(b[0]): continue
		left.append(b)
		var sk: Node3D = b[0]
		if not sk.is_inside_tree(): continue
		var up := 1.0
		var p := sk.get_parent() as Node3D
		if active and p != null:
			# only as far as it stands upright; what it sits on (Friday on the pack) may be stretched already
			var q := p.global_basis
			var wide := maxf(q.x.length(), 0.000001)
			up = lerpf(1.0, 1.0 / PRESS, absf(q.y.normalized().y)) / clampf(q.y.length() / wide, 1.0, 1.0 / PRESS)
		sk.scale = b[1] * Vector3(1, up, 1)
		sk.position = b[2] * Vector3(1, up, 1)
	bones = left
	stretched = active

func _open() -> void:
	sheet = SubViewport.new()
	sheet.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	sheet.positional_shadow_atlas_size = get_tree().root.positional_shadow_atlas_size
	sheet.handle_input_locally = false
	add_child(sheet)
	lens = Camera3D.new()
	sheet.add_child(lens)
	lens.current = true
	shown = TextureRect.new()
	shown.texture = sheet.get_texture()
	shown.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	shown.stretch_mode = TextureRect.STRETCH_SCALE
	shown.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	shown.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(shown)
	get_tree().root.disable_3d = true

func _shut() -> void:
	get_tree().root.disable_3d = false
	sheet.queue_free()
	shown.queue_free()
	sheet = null
	lens = null
	shown = null

func _aim() -> void:
	if sheet == null: return
	var root := get_tree().root
	var cam := root.get_camera_3d()
	if cam == null: return
	# the same settings as the window
	for k in ["msaa_3d", "screen_space_aa", "use_taa", "scaling_3d_mode", "scaling_3d_scale", "fsr_sharpness", "use_debanding", "use_occlusion_culling", "mesh_lod_threshold", "anisotropic_filtering_level"]:
		if sheet.get(k) != root.get(k): sheet.set(k, root.get(k))
	if lens.cull_mask != cam.cull_mask: lens.cull_mask = cam.cull_mask
	if lens.environment != cam.environment: lens.environment = cam.environment
	if lens.attributes != cam.attributes: lens.attributes = cam.attributes
	var window := root.get_visible_rect().size
	var flat := cam.projection == Camera3D.PROJECTION_ORTHOGONAL
	var t := cam.get_camera_transform()
	var down := asin(clampf(t.basis.z.y, -1.0, 1.0))      # how steeply it looks down
	# pressed round the height the lens looks at, so that Nigel stays where he is in the picture; the place that owns the lens knows it
	var at: float = (t.origin - t.basis.z * 12.0).y
	var n: Node = cam.get_parent()
	while n != null:
		if n.get("target") is Vector3:
			at = n.get("target").y
			break
		n = n.get_parent()
	t.origin.y = at + (t.origin.y - at) / PRESS
	# up in the picture = a * up of the steeper lens + b * depth of it; depth = m * depth of it
	var steep := atan2(sin(down), PRESS * cos(down)) if flat else atan2(PRESS * sin(down), cos(down))
	var a := PRESS * cos(down) * cos(steep) + sin(down) * sin(steep)
	var b := 0.0 if flat else sin(down) * cos(steep) - PRESS * cos(down) * sin(steep)
	var m := 1.0 if flat else (cos(down) * cos(steep) + PRESS * sin(down) * sin(steep))
	var high := 1.0 / a if flat else 1.0 / PRESS      # the free camera tilts: the sheet is as high as it ever needs to be, what is too much lies outside of the window
	var size := Vector2i(maxi(2, roundi(window.x)), maxi(2, roundi(window.y * high)))
	if sheet.size != size: sheet.size = size
	var tall := float(size.y) / size.x      # of the sheet
	var right := t.basis.x
	var ahead := Vector3(right.z, 0, -right.x).normalized()      # level, away from the lens
	if ahead.dot(-t.basis.z) < 0.0 and absf(down) < 1.5: ahead = -ahead
	var look := ahead * cos(steep) - Vector3.UP * sin(steep)
	var turned := Transform3D(Basis(right, (-look).cross(right), -look), t.origin)
	var id := lens.get_camera_rid()
	RenderingServer.camera_set_transform(id, turned)
	RenderingServer.camera_set_use_vertical_aspect(id, true)      # the width counts
	if flat:
		var wide := cam.size * window.x / window.y
		RenderingServer.camera_set_orthogonal(id, wide, cam.near, cam.far)
		_show(window, (cam.size / a) / (wide * tall))
	else:
		var h := tan(deg_to_rad(cam.fov) * 0.5)
		var near := cam.near / m
		var wide := 2.0 * near * m * h * window.x / window.y
		RenderingServer.camera_set_frustum(id, wide, Vector2(0, -near * b / a), near, cam.far / m)
		_show(window, (2.0 * near * m * h / a) / (wide * tall))

func _show(window: Vector2, part: float) -> void:      # part = how much of the height of the sheet the window shows
	shown.size = Vector2(window.x, window.y / part)
	shown.position = Vector2(0, (window.y - shown.size.y) * 0.5)
