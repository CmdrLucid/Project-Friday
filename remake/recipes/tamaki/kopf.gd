extends SceneTree
func _init():
	var w := Node3D.new(); root.add_child(w)
	var e := WorldEnvironment.new(); e.environment = Environment.new(); e.environment.background_mode = Environment.BG_COLOR; e.environment.background_color = Color(0.35,0.4,0.45); e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.environment.ambient_light_color = Color(1,1,1); e.environment.ambient_light_energy = 0.55 if OS.get_environment("LICHT") == "" else 0.45; w.add_child(e)
	var s := DirectionalLight3D.new(); s.rotation_degrees = Vector3(-58,-60 if OS.get_environment("LICHT") != "" else -35,0) if OS.get_environment("LICHT") != "" else Vector3(-45,-35,0); s.light_energy = 1.5 if OS.get_environment("LICHT") != "" else 1.2; s.directional_shadow_max_distance = 600.0; s.shadow_enabled = true; w.add_child(s)
	if OS.get_environment("NURFARBE") != "": root.debug_draw = Viewport.DEBUG_DRAW_UNSHADED
	if OS.get_environment("NORMALEN") != "": root.debug_draw = Viewport.DEBUG_DRAW_NORMAL_BUFFER
	if OS.get_environment("OHNE") != "": s.shadow_enabled = false
	var L := OS.get_environment("LISTE").split(",")
	var per := int(OS.get_environment("JE")) if OS.get_environment("JE") != "" else 9
	for k in L.size():
		var d := GLTFDocument.new(); var t := GLTFState.new()
		if d.append_from_file(L[k], t) != OK: print("fehlt ", L[k]); continue
		var n: Node3D = d.generate_scene(t); w.add_child(n)
		n.position = Vector3((k % per - (per - 1) / 2.0) * (26.0 if OS.get_environment("KOPF") == "" else float(OS.get_environment("WEIT")) if OS.get_environment("WEIT") != "" else 15.0), -(k / per) * 44.0, 0); n.rotation_degrees.y = float(OS.get_environment("DREH")) if OS.get_environment("DREH") != "" else 20.0
		var kl := OS.get_environment("KLEID").split(",")      # armour:boots of each figure, as the game dresses him
		if k < kl.size() and kl[k] != "": load("res://wardrobe.gd").dress(n, kl[k].split(":")[0], kl[k].split(":")[1], "")
		var a := n.find_children("*", "AnimationPlayer", true, false)
		var c := OS.get_environment("CLIP") if OS.get_environment("CLIP") != "" else "Stand"
		if not a.is_empty() and not a[0].has_animation(c): c = "Run" if a[0].has_animation("Run") else a[0].get_animation_list()[0]
		if not a.is_empty(): a[0].play(c); a[0].seek(float(OS.get_environment("ZEIT")) if OS.get_environment("ZEIT") != "" else 0.0, true); a[0].pause()
		var ta := OS.get_environment("TASTE").split(",")      # keys of the face for each figure: "Eyes shut=1" (several with +)
		if k < ta.size() and ta[k] != "":
			for m in n.find_children("*", "MeshInstance3D", true, false):
				for q in ta[k].split("+"):
					var at: int = m.find_blend_shape_by_name(q.get_slice("=", 0)) if m.mesh is ArrayMesh else -1
					if at >= 0: m.set_blend_shape_value(at, float(q.get_slice("=", 1)))
	var rows := (L.size() + per - 1) / per
	var cam := Camera3D.new(); w.add_child(cam); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.keep_aspect = Camera3D.KEEP_WIDTH; cam.size = per * 26.0 + 4.0 if OS.get_environment("KOPF") == "" else per * float(OS.get_environment("WEIT") if OS.get_environment("WEIT") != "" else "15.0"); cam.far = 2000; cam.look_at_from_position(Vector3(0, 16.0 - (rows - 1) * 22.0 + 30.0, 400), Vector3(0, 16.0 - (rows - 1) * 22.0, 0)); cam.make_current()
	if OS.get_environment("KOPF") != "": cam.look_at_from_position(Vector3(0, float(OS.get_environment("AUGE")) if OS.get_environment("AUGE") != "" else 60.0, 400), Vector3(0, float(OS.get_environment("HOCH")) if OS.get_environment("HOCH") != "" else 25.5, 0))
	for i in 12: await process_frame
	root.get_texture().get_image().save_png(OS.get_environment("OUTPNG")); quit()
