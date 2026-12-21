extends "res://massan.gd"
# Test aid (2026-12-21, user: original left, remake right, same camera): renders Massan with the ORIGINAL projection.
# The room picture maps a point (wx, wy, z) (world units, height map + 12 cells) to U = wx - wy + 1184, V = (wx + wy) / 2 - z
# (docs/FORMATS.md 'Height map = a real height field'). That is an orthographic view along (1, 1, 1) (x east, y south, z up)
# with sqrt(2) pixels per unit across and sqrt(1.5) pixels per unit down: the picture is rendered with the vertical axis
# 1 / 0.866 taller and squashed afterwards (by the caller, see the Godot README).
# LANDSTALKER_GODOT_COMPARE="U0,V0,W,H,SCALE,FILE[,figures]": the window of the room picture, the pixel scale, the output PNG
# (before the squash); 'figures' keeps Nigel and the people (the room picture has none).

var cmp_file := ""
var cmp_frames := 0
var cmp_target := Vector3.ZERO
var cmp_view: SubViewport             # exact picture size, independent of the window (the Deck screen limits the window)
var cmp_cam: Camera3D

func _ready() -> void:
	super()
	var p := OS.get_environment("LANDSTALKER_GODOT_COMPARE").split(",")
	if p.size() < 6:
		push_error("LANDSTALKER_GODOT_COMPARE=U0,V0,W,H,SCALE,FILE")
		get_tree().quit()
		return
	var u0 := float(p[0]); var v0 := float(p[1]); var w := float(p[2]); var h := float(p[3]); var sc := float(p[4])
	cmp_file = p[5]
	var figures := p.size() > 6 and p[6] == "figures"
	if not figures:
		if hero:
			hero.visible = false
		for d in npcs:
			d.node.visible = false
	label.visible = false
	for we in find_children("*", "WorldEnvironment", false, false):
		var attr := (we as WorldEnvironment).camera_attributes as CameraAttributesPractical
		if attr:
			attr.dof_blur_far_enabled = false
		# black like the room picture (a sky in an orthographic view is one colour streak per direction); the
		# ambient light keeps coming from the sky
		var env := (we as WorldEnvironment).environment
		env.background_mode = Environment.BG_COLOR
		env.background_color = Color.BLACK
	for mi in world.get_children():
		if mi is MeshInstance3D and (mi as MeshInstance3D).mesh is PlaneMesh:
			mi.visible = false   # the viewer's helper meadow under the plateau
	dof = null
	# the window centre on the ground plane z = 0 -> world -> height map units -> Godot metres
	var uc := u0 + w / 2.0
	var vc := v0 + h / 2.0
	var wx := vc + (uc - 1184.0) / 2.0
	var wy := vc - (uc - 1184.0) / 2.0
	cmp_target = Vector3(wx - 192.0 - ORIGIN.x, FLOOR, wy - 192.0 - ORIGIN.y) / CELL
	var wr := int(round(w * sc))
	var hr := int(round(h * sc / 0.8660254))
	cmp_view = SubViewport.new()
	cmp_view.size = Vector2i(wr, hr)
	cmp_view.world_3d = get_viewport().world_3d
	cmp_view.msaa_3d = Viewport.MSAA_4X
	cmp_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(cmp_view)
	cmp_cam = Camera3D.new()
	cmp_cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cmp_cam.size = h / (16.0 * sqrt(1.5))
	cmp_cam.near = 0.1
	cmp_cam.far = 300.0
	cmp_view.add_child(cmp_cam)
	cmp_cam.current = true
	print("compare: window %s, render %d x %d, ortho size %.3f m, target %s" % [p, wr, hr, cmp_cam.size, cmp_target])

func _physics_process(_dt: float) -> void:
	pass   # everything stands still

func _process(_dt: float) -> void:
	_update_camera()
	cmp_frames += 1
	if cmp_frames == 40:
		cmp_view.get_texture().get_image().save_png(cmp_file)
		print("compare: picture ", cmp_file)
		get_tree().quit()

func _update_camera() -> void:
	if cmp_cam == null:
		return
	cmp_cam.position = cmp_target + Vector3(1, 1, 1).normalized() * 60.0
	cmp_cam.look_at(cmp_target, Vector3.UP)
