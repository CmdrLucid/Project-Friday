extends Node3D
# Test aid for acting.gd: one figure close up, still pictures of its face and gestures.  ACT_FILE = model below game/near, ACT_OUT = picture path, ACT_VIEW = yaw,height,distance, ACT_SHAPES = name=value,..  ACT_AT=x,y,z = the place in the middle of the picture, ACT_BONES=1 prints the skeleton
func _ready() -> void:
	var base := OS.get_environment("HOME").path_join(".landstalker_remake/assets/game/near")
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	var path := base.path_join(OS.get_environment("ACT_FILE"))
	if not FileAccess.file_exists(path): path = base.get_base_dir().get_base_dir().path_join(OS.get_environment("ACT_FILE"))      # a study without a game copy
	doc.append_from_file(path, st)
	var n := doc.generate_scene(st)
	add_child(n)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.45, 0.55, 0.62)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.8, 0.85, 0.95)
	env.environment.ambient_light_energy = 0.6
	env.environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-35, 30, 0)
	sun.shadow_enabled = true
	add_child(sun)
	var ap: AnimationPlayer = n.find_children("*", "AnimationPlayer", true, false).front()
	if ap and ap.has_animation("Stand"):
		ap.play("Stand")
		ap.seek(0.0, true)
		ap.pause()
	elif ap and ap.has_animation("Fly"):
		ap.play("Fly")
		ap.seek(0.3, true)
		ap.pause()
	for sk in n.find_children("*", "Skeleton3D", true, false):
		if OS.get_environment("ACT_BONES") != "":
			for b in sk.get_bone_count():
				var g: Transform3D = sk.get_bone_global_rest(b)
				print("bone %-14s parent %-12s at %s  y %s z %s" % [sk.get_bone_name(b), sk.get_bone_name(sk.get_bone_parent(b)) if sk.get_bone_parent(b) >= 0 else "-", g.origin.snapped(Vector3.ONE * 0.1), g.basis.y.snapped(Vector3.ONE * 0.01), g.basis.z.snapped(Vector3.ONE * 0.01)])
	for q in OS.get_environment("ACT_SHAPES").split(",", false):
		for m in n.find_children("*", "MeshInstance3D", true, false):
			var i: int = m.find_blend_shape_by_name(q.get_slice("=", 0))
			if i >= 0: m.set_blend_shape_value(i, float(q.get_slice("=", 1)))
	var g := OS.get_environment("ACT_PLAY").split(",", false)      # gesture,second,yaw of the look,height of the look
	if g.size() > 0:
		var who = preload("res://acting.gd").new()
		if who.setup(n):
			var a := deg_to_rad(float(g[2])) if g.size() > 2 else 0.0
			if g.size() > 2: who.look = Vector3(sin(a) * 40, float(g[3]), cos(a) * 40)
			who.play(g[0], 2.5, who.look)
			for i in int(float(g[1]) * 60.0):
				who.before()
				who.after(1.0 / 60.0)
	var v := OS.get_environment("ACT_VIEW").split_floats(",")
	var cam := Camera3D.new()
	cam.fov = 26
	add_child(cam)
	var a := deg_to_rad(v[0])
	var at := Vector3(0, v[1], 0)
	var spot := OS.get_environment("ACT_AT").split_floats(",", false)      # another place to look at: x, y, z
	if spot.size() == 3: at = Vector3(spot[0], spot[1], spot[2])
	cam.look_at_from_position(at + Vector3(sin(a), v[3] if v.size() > 3 else 0.10, cos(a)) * v[2], at)
	for i in 6: await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(OS.get_environment("ACT_OUT"))
	get_tree().quit()
