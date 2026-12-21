extends "res://massan.gd"
# YouTube footage of the Massan remake (user 2026-12-21): a scripted run through the village, rendered with Godot's Movie Maker
# at a fixed 60 fps in 1920 x 1080 (the window may be smaller: the root viewport renders at content_scale_size):
#   godot --path remake/godot res://movie.tscn --write-movie OUT.avi --fixed-fps 60
# Music is left out here (the cut adds 'Bustling Street' over the whole video); the original effects (speech blips, sword,
# landing) are in the AVI's sound. The camera eases towards the wish of each phase; Nigel gets his stick / buttons from the director.

const CENTRE := Vector3(-0.5, 4.0, 6.0)        # over the square (Godot metres)
var dir_i := 0                                  # current director step
var dir_t := 0                                  # passes spent in it
var phase := "orbit"
var cam_want := {"target": CENTRE, "yaw": 30.0, "pitch": -38.0, "dist": 34.0}
var cam_cur := {}
var total := 0
var hd: SubViewport                   # the 1920 x 1080 picture (the Deck screen limits the window and so the Movie Maker picture)
var hd_cam: Camera3D
var hd_dir := OS.get_environment("LANDSTALKER_GODOT_FRAMES")   # folder for the HD frames (f00000.jpg ...); the AVI gives the sound
var hd_n := 0

# director: [kind, args...]   goto / jumpto = world point (height map units), wait = passes, press = act button,
# right = stick right on the Yes / No choice, slash, phase = camera wish, end
var SCRIPT := [
	["phase", "orbit"], ["wait", 330],
	["phase", "swoop"], ["wait", 210],
	["phase", "walk"], ["goto", 220.0, 330.0], ["goto", 248.0, 290.0], ["goto", 248.0, 270.0],
	["jumpto", 248.0, 250.0], ["wait", 20], ["goto", 248.0, 246.0], ["wait", 20],
	# talk: 01A5, 01A6 (question), the Yes / No choice opens on the next press, Yes -> 01A7, close
	["phase", "talk"], ["wait", 40], ["press"], ["wait", 170], ["press"], ["wait", 100], ["press"], ["wait", 60], ["press"],
	["wait", 130], ["press"], ["wait", 30],
	["phase", "slash"], ["face", 0.0, 1.0], ["wait", 30], ["slash"], ["wait", 70],
	["phase", "walk"], ["jumpto", 248.0, 275.0], ["wait", 15], ["goto", 230.0, 330.0], ["goto", 200.0, 352.0],
	["phase", "finale"], ["wait", 420], ["end"],
]

func _ready() -> void:
	super()
	hd = SubViewport.new()
	hd.size = Vector2i(1920, 1080)
	hd.world_3d = get_viewport().world_3d
	hd.msaa_3d = Viewport.MSAA_4X
	hd.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(hd)
	hd_cam = Camera3D.new()
	hd.add_child(hd_cam)
	hd_cam.current = true
	talk_box.get_parent().reparent(hd)          # the text box is drawn into the HD picture
	if hd_dir != "":
		DirAccess.make_dir_recursive_absolute(hd_dir)
		RenderingServer.frame_post_draw.connect(_save_hd)
	label.visible = false
	testing = true
	if music:
		music.stop()
	talk_label.add_theme_font_size_override("font_size", 50)
	cam_cur = cam_want.duplicate()
	pos = Vector3(15 * 16 + 8, 24 * 16 + 8, 0)    # Nigel starts on the square, north of the statue
	var g = _ground_at(pos.x, pos.y, 999.0, true)
	pos.z = g if g != null else 0.0
	prev_pos = pos
	cam_z = pos.z
	facing = 0.0

func _dir_input() -> Array:
	# [stick x, stick y, button] for this pass (button 1 = jump, 2 = sword, 3 = talk), from a world direction
	var res := [0.0, 0.0, 0]
	if dir_i >= SCRIPT.size():
		return res
	var st: Array = SCRIPT[dir_i]
	var k: String = st[0]
	var done := false
	var want := Vector2.ZERO
	match k:
		"phase":
			phase = st[1]
			done = true
		"wait":
			done = dir_t >= int(st[1])
		"goto", "jumpto":
			var to := Vector2(st[1], st[2]) - Vector2(pos.x, pos.y)
			if to.length() < 1.6 or dir_t > 400:
				done = true
			else:
				want = to.normalized()
				if k == "jumpto" and dir_t == 0:
					res[2] = 1
		"face":
			want = Vector2(st[1], st[2])
			done = dir_t >= 1
		"press":
			res[2] = 3
			done = true
		"right":
			want = Vector2(1, 0)
			res[0] = 1.0
			done = dir_t >= 2
		"slash":
			res[2] = 2
			done = true
		"end":
			get_tree().quit()
	if want != Vector2.ZERO and k != "right":
		var a := deg_to_rad(yaw)
		var right := Vector2(cos(a), -sin(a))
		var fwd := Vector2(-sin(a), -cos(a))
		res[0] = want.dot(right)
		res[1] = -want.dot(fwd)
	dir_t += 1
	if done:
		dir_i += 1
		dir_t = 0
	return res

func _physics_process(dt: float) -> void:
	total += 1
	var inp := _dir_input()
	script_steps = [[1, inp[0], inp[1], inp[2]]]
	super(dt)
	_camera_wish()

func _camera_wish() -> void:
	var hero_pt := _hero_point()
	match phase:
		"orbit":
			cam_want = {"target": CENTRE, "yaw": 20.0 + total * 0.11, "pitch": -36.0, "dist": 32.0}
		"swoop":
			cam_want = {"target": hero_pt, "yaw": 30.0, "pitch": -24.0, "dist": 9.5}
		"walk":
			cam_want = {"target": hero_pt, "yaw": 22.0, "pitch": -22.0, "dist": 9.0}
		"talk":
			var mid := hero_pt
			if not talk_npc.is_empty():
				mid = (hero_pt + talk_npc.node.position / CELL + Vector3(0, 20.0 / CELL, 0)) / 2.0
			cam_want = {"target": mid, "yaw": 62.0, "pitch": -14.0, "dist": 6.5}
		"slash":
			cam_want = {"target": hero_pt, "yaw": 15.0, "pitch": -16.0, "dist": 6.0}
		"finale":
			cam_want = {"target": CENTRE + Vector3(0, 0, -2.0), "yaw": 40.0 - (total % 100000) * 0.0 + dir_t * 0.06, "pitch": -40.0, "dist": 34.0}

func _process(dt: float) -> void:
	for d in npcs:
		_place_npc(d, dt)
	_place_hero(dt)
	var rate: float = {"orbit": 2.0, "swoop": 1.1, "walk": 2.2, "talk": 1.6, "slash": 2.0, "finale": 0.55}.get(phase, 1.5)
	var k := 1.0 - exp(-dt * rate)
	cam_cur.target = (cam_cur.target as Vector3).lerp(cam_want.target, k)
	cam_cur.yaw = lerpf(cam_cur.yaw, cam_want.yaw, k)
	cam_cur.pitch = lerpf(cam_cur.pitch, cam_want.pitch, k)
	cam_cur.dist = lerpf(cam_cur.dist, cam_want.dist, k)
	target = cam_cur.target
	yaw = cam_cur.yaw
	pitch = cam_cur.pitch
	dist = cam_cur.dist
	_update_camera()
	hd_cam.global_transform = cam.global_transform
	hd_cam.fov = cam.fov
	hd_cam.near = cam.near
	hd_cam.far = cam.far

func _save_hd() -> void:
	hd.get_texture().get_image().save_jpg(hd_dir.path_join("f%05d.jpg" % hd_n), 0.95)
	hd_n += 1

func _draw_talk() -> void:
	# the same box, sized for 1080p
	var vs := Vector2(1920, 1080)
	var w := minf(vs.x - 160.0, 1320.0)
	talk_box.size = Vector2(w, 0)
	talk_box.custom_minimum_size = Vector2(w, 240)
	talk_label.custom_minimum_size = Vector2(w - 44.0, 0)
	talk_box.position = Vector2((vs.x - w) / 2.0, vs.y - 300.0)
	var t := talk_text.substr(0, talk_shown)
	if talk_mode == "wait":
		t += "  ▼" if (pass_no / 20) % 2 == 0 else "   "
	elif talk_mode == "choice":
		t = talk_text + "\n" + ("      ▶ Yes          No" if talk_yes else "         Yes       ▶ No")
	talk_label.text = t
