extends "res://main.gd"
# Massan (room 592) playable, step 2 of the Godot front end (2026-12-21).
# Builds the village from the local asset layout (massan_square/MassanTerrain.json, written by recipes/massan_terrain.py)
# and lets Nigel walk on the ORIGINAL height map (rooms/room592_cells.json, written by tools/room_cells.py from the
# user's ROM). Walk rules = the walk demo of 2026-10-27 (remake/play/play.js): 15 x 15 box, 1.5 units per pass.
# Going up a step requires a jump.
# Units: game units inside `world` (scaled 1 / 16), metres outside. Game x = east, game y = south = Godot +z.

var ORIGIN := Vector2(256, 304)       # (moves on with the room in a landscape, route.gd _move_on: the world itself never moves) layout origin in height map units (massan_terrain.py ORIGIN)
var FLOOR := 64.0                     # height 0 of the height map = z 64 in the models
const SPEED := 1.5                    # units per pass at full stick (user 2026-12-21: 1.3 a little slow, the original 2.0 (RAM dumps) too fast for the 3D figure)
const NIGEL := "nigel_study/charm01/Nigel.glb"  # recipes/nigel/moves01.py (run, jumps, sword) + look01.py (golden hilt, lighter hair, collar) + idle01.py (Idle) + charm01.py (painted shadow, amber eyes, contrast; default since 2026-12-22)
var nigel := NIGEL
const FRIDAY := "friday/anim02/Friday.glb"       # recipes/friday, shape by Codex (model02); she lives in the backpack and only shows herself in Nigel's Idle (user 2026-12-22)
const SPRINT := 1.5                     # times as fast while R2 / Ctrl is held: the pace of the classic game with Smooth Scrolling (user 2026-12-25)
const RUN_ANIM := SPEED * 20.0 / 30.0  # moves01: a footfall covers 30 units in 20 frames at 60 fps (user 2026-12-21: 20 units still too short)
const JUMP_UP := [4, 4, 3, 3, 3, 2, 2, 2, 2, 1, 1, 1]                      # JumpAcceleration $00400C (ROM)
const FALL_DOWN := [1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 4, 4, 4, 5, 6, 7, 8]       # FallAcceleration $0032B4 (ROM), 8 = cap
# Player sword, 60 Hz. The original starts on 1, attacks on 5..19 and clears on 20.
# The same clock runs on both sides of takeoff and landing. cut_f samples the art,
# independent of the hit clock, including the longer cosmetic return to the scabbard.
const SWING := 20
const HIT_FROM := 5
const CUTS := {"Slash": {"down": 46, "end": 60, "arc": Vector2(4.5, 19.6), "stroke": "Wide"}}
const EARLY := 7                      # remember one press near the end, never repeat a held button
const EARLY_JUMP := 8
const STEP_GAP := 21.0
const SPEED_UP := 0.30                # change of speed per pass: five passes to full speed
const SLOW_DOWN := 0.38
# people painted by recipes/massan_contrast.py (clean pale muzzles, livelier eyes, soft folds); the originals stay in their own folders
const NPC_MODELS := {"guard": "massan_contrast/massan_bear01/Massan.glb", "villager": "massan_contrast/massan_villager/Massan.glb", "woman": "massan_contrast/massan_woman/ochre/Massan.glb",
	"child": "massan_contrast/massan_child/Massan_Kind.glb", "dog": "massan_animals/Dog.glb", "chicken": "massan_animals/Chicken.glb",
	"pockets": "game/near/pockets/Pockets.glb",   # static model (recipes/pockets.py), bedrooms of the inn (600)
	"priest": "game/near/priest/Priest.glb"}   # static model (recipes/priest.py), stands behind the lectern of the church
const TALK := {   # entity dialogue index -> message ids at the FIRST visit (US script, progress 0 of HandleProgressDependentDialogue;
	# room 592's speakers from the table at $0256D6: 0 = $82, 1 = $83, 2 = $84 (watchman), 3 = $85 (woman), 4 = $04 (dog), 6 = $87 (hen), 7 = $89, 8 = $00; texts in disassembly code/script/en/characters)
	0: {"lines": ["019A"]}, 1: {"lines": ["019E", "019F", "01A0"]}, 2: {"lines": ["01A2"]},
	3: {"lines": ["01A5", "01A6"], "yes": ["01A7"], "no": ["01A8", "01A9"]},
	4: {"lines": ["01AD"]}, 6: {"lines": ["01B9"]}, 7: {"lines": ["01C1"]}, 8: {"lines": ["0148"]}}
var talk_table := TALK                 # room.gd puts the speakers of its room here
const BOX_COLOUR := preload("res://look.gd").BOX      # the original purple (user 2027-01-01: text boxes and menu; from 2026-12-21 on it was darkened by half)
const TEXT_COLOUR := Color(0xd8 / 255.0, 0xd8 / 255.0, 0xd8 / 255.0)
const MUSIC_PIECE := "1"              # Massan's piece in Mods/music/music.json (user 2026-12-21: Bustling Street)
const HALF := 7.0                     # half of the 15 x 15 box
const DOOR_NAMES := {Vector2i(10, 17): "house A", Vector2i(25, 23): "house B", Vector2i(15, 8): "house C",
	Vector2i(15, 11): "house D", Vector2i(24, 6): "house E", Vector2i(24, 10): "house F", Vector2i(15, 4): "the inn (G)",
	Vector2i(3, 21): "the cave", Vector2i(3, 22): "the cave", Vector2i(21, 37): "the south exit", Vector2i(22, 37): "the south exit"}
const ONCE := ["Idle", "Jump", "LeapL", "LeapR", "Slash", "SlashBack", "SlashDown", "Hit", "Death", "PickUp", "PutDown", "Throw", "CarryJump"]

var cells_file := "rooms/room592_cells.json"   # route.gd: the map of its own room
var cells := {}                       # Vector2i -> [h, blocked]
var hero: Node3D
var hero_ap: AnimationPlayer
var pos := Vector3.ZERO               # Nigel in height map units: x, y, z (z 0 = height 0)
var prev_pos := Vector3.ZERO          # position of the previous logic pass (drawing interpolates)
var jump_i := -1                      # rising step (-1 = not rising)
var fall_i := 0                       # falling step (0 = on the ground)
var landing := 0                      # frames of the stationary landing still to show
var cam_z := 0.0                      # camera height: never follows a jump (user 2026-12-21), glides to a new floor after landing
var dof: CameraAttributesPractical
var grounded := true                  # Nigel stands on the floor (set by the logic pass; the top of a jump is NOT ground)
var leapt := false                    # he is in the air because he jumped (not because he walked off a ledge), until he stands again
var jump_held := false
# Zero-based samples in the 60 fps jump clips (Jump standing, LeapL / LeapR running). Their airborne section was
# authored against the same 12 steps up and 12 steps down as this room.
const TAKEOFF := 12
const APEX := 24
const TOUCHDOWN := 36
const RECOVERY := 13
const RUN_CYCLE := 40.0               # Run: left foot lands at 0, right foot at 20
const RUN_BLEND := 4                   # ticks before touchdown
var jump_frame := 0.0
var ticks_to_land := 0
var slash_held := false
var cut := ""                         # sword clip in progress (CUTS), "" = sword at rest
var cut_f := 0.0                      # its pass
var feel := {"direct": true, "hit": true, "early": true, "step": true, "dodge": true, "run": true, "narrow": true, "shake": true, "rumble": false}      # rumble = the pad shakes too, off by default (user 2026-12-22: not needed, optional)
var vel := Vector2.ZERO               # units per pass on the map
var recoil_left := 0                  # forced movement after an enemy hit (training.gd)
var recoil_step := Vector2.ZERO
var swing_tick := 0                        # 1..20 for a player stroke, 0 for other actions
var draw_from := 0.0
var slash_wish := 0                   # passes a press is still remembered
var jump_wish := 0
var step_len := 0.0                   # the step of the present stroke and its passes
var clank_f := -1                     # passes since the blade met a wall, -1 = it did not
# Idle with Friday: marks and seat of recipes/friday/peek_times.py (Blender space of Nigel's rest pose)
const PEEK_IN := 60.0                 # from here on she can be seen
const PEEK_OUT := 384.0               # she ducks away
const PEEK_GONE := 404.0
const PEEK_HIP := Vector3(-1.96, 2.50, 17.09)
const PEEK_TURN := -100.0
const PEEK_SCALE := 0.76             # her one size: peeking, crawling out, flying
const PEEK_HIPS := 5.8               # her hip joint above her soles
var friday: Node3D
var friday_ap: AnimationPlayer
var flap_parts := []                  # [mesh, shape, value] of Nigel's 'Flap lift'
var flyer: Node3D                     # Friday outside: a second copy with wings, legs and tail (Y / R calls her, user 2026-12-22; she never comes by herself)
var flyer_ap: AnimationPlayer
var fly_mode := ""                    # "", "call" (waits until she is down), "out", "hover", "back"
var fly_t := 0.0
var fly_beat := 0.0                   # pass of the clip Fly, runs on through every change so that the wings never skip
var fly_home := false                 # called back: she leaves at the right moment of her wing beat
var fly_pos := Vector3.ZERO           # Godot axes, game units (as hero.position)
var fly_vel := Vector3.ZERO
var fly_from := Vector3.ZERO
var fly_face := 0.0
var fly_held := false
var fly_test := false                 # button 4 of the input script
var fly_at := Transform3D.IDENTITY    # her place while she goes along with Nigel, as if he stood at `pos`
var fly_near := 0.0                   # 1 = on the pack: placed with Nigel when he is drawn (_place_flyer), 0 = free
# her tail on the pack: slides in and out as in Nigel's Idle (its passes), with time to turn round inside (user 2026-12-22: 'der kommt zu schnell')
const TAIL_FROM := 24.0
const TAIL_GONE := 52.0
const TAIL_BACK := 410.0
const TAIL_DONE := 462.0
const TURN_ROUND := 80                # passes between her hands gone and the tail coming out
var tail_f := -1.0                    # pass of the Idle the tail shows, -1 = the running clip has it
var tail_turn := 0
var flap_push := {}                   # clip -> how far her head pushes the flap up, every 2nd pass (recipes/friday/flap.py, measured)
const FLAP_AJAR := 0.10                 # the flap stands open by this much while she is busy
const OUT_WAIT := 26.0                # passes until the pack is open
const OUT_REL := 62.0                 # clip Out: she crawls until here (in the space of her seat), then the game carries her
const OUT_END := 100.0                # the clip has become pass 0 of Fly
const FLIGHT := 46.0                  # passes from the pack to her place
const IN_PRE := 26.0                  # clip In: she is carried until here, then she dives in head first (user 2026-12-23), in the space of her seat turned round
const IN_END := 134.0                 # her tail has run over the lip behind her and hangs still
const IN_LEGS := 114.0                # her feet are down in the bag
const IN_DEEP := 100.0                # from here on only her legs are left in sight
const IN_AWAY := Vector3(0, 4.50, -7.16)
const OUT_AWAY := Vector3(0, 5.00, 3.64)   # body point at the release, from the hips at rest (anim02.py prints it, Blender (x, y, z) -> (x, z, -y))
const BODY := Vector3(0, PEEK_HIPS, 0)
var friday_f := -1.0                  # her pass in the clip Peek, -1 = in the pack
var idle_wait := 420                  # passes without input until the next Idle
var idle_left := 420
var air_clip := "Jump"                # Jump, or LeapL / LeapR out of a run
var skel: Skeleton3D
var upper := {}                       # sword clip -> its tracks above the hips (see _overlay)
var ease_from := []                   # pose at the start of a cut, melts away over ease_n passes
var ease_i := 0
var ease_n := 0
var ease_upper := false
var npcs: Array[Dictionary] = []      # Massan's people from the ROM's room sprite table (tools/room_cells.py 'entities')
var arc_root: Node3D
var arc_position := -1
var arc_rotation := -1
var arc: Array[MeshInstance3D] = []  # the approved Blender sword trail (recipes/nigel/slash_arc_export.py)
var texts := {}                      # lang/en_tone.json strings (English in the tone of the Japanese original)
var names := {}
var talk_box: PanelContainer
var talk_label: Label
var talk_marks: Control                # the arrow for the next text, Yes and No
var talk_queue: Array = []
var talk_entry := {}
var talk_npc := {}
var talk_text := ""
var talk_shown := 0
var talk_mode := ""                    # "" / type / wait / choice
var talk_yes := true
var talk_asked := false
var act_held := false
var x_held := false                   # the talk / hands button alone: it counts while the jump button is still down (the throw, user 2026-12-22)
var x_role := ""
var free_cam := true                    # false = the camera of the original (menu.gd Options, row Freecam; place.gd reads it)
var cam_speed := 1.0                   # the right stick, menu.gd Options
var music: AudioStreamPlayer
var sfx := {}                         # name -> AudioStreamPlayer (original effects, tools/game_sounds.py)
var clip := ""
var facing := 0.0
var help: Label
var script_steps: Array = []          # test aid LANDSTALKER_GODOT_INPUT
var pass_no := 0
var testing := false                  # test pictures / input scripts: real pad and keys are ignored

func _scene_items(base: String, missing: Array) -> Dictionary:      # what stands in the place: items (file, pos in cells, height, yaw, scale), start = where Nigel stands; route.gd has its own
	var start := Vector2(112, 356)
	var layout_path := base.path_join("massan_square/MassanTerrain.json")
	if not FileAccess.file_exists(layout_path):
		missing.append(layout_path)
	var items := []
	# Both pieces share the layout origin. MassanPlateau already includes the south bank.
	for name in ["MassanPlateau", "MassanRidge", "Steps"]:   # Steps = the approved log-stump stairs (recipes/massan_steps.py)
		items.append({"file": "massan_square/%s.glb" % name, "pos": Vector2.ZERO, "height": 0.0, "yaw": 0.0, "anim": ""})
	if FileAccess.file_exists(layout_path):
		for e in JSON.parse_string(FileAccess.get_file_as_string(layout_path)):
			var name: String = e[0]
			if name == "Nigel":
				start = Vector2(e[1], e[2]) + ORIGIN
				facing = deg_to_rad(e[4])
				continue
			var file := ("massan_homes/%s.glb" if name.begins_with("Massan_") else "massan_square/%s.glb") % name
			items.append({"file": file, "pos": Vector2(e[1], e[2]) / CELL, "height": e[3] / CELL, "yaw": float(e[4]), "anim": ""})
	# user 2026-12-21: close the palisade behind the inn (G); the original leaves cells 16..19 of the north row open
	for x in range(16, 20):
		items.append({"file": "massan_square/%s.glb" % ("FenceB" if x % 2 else "Fence"), "pos": Vector2(x * 16 + 8 - ORIGIN.x, 40 - ORIGIN.y) / CELL, "height": 96.0 / CELL, "yaw": 180.0, "anim": ""})
	for k in 2:                               # two sacred trees shut the cave in the west until the axe magic fells them (entities 6, 7 of room 592; user 2026-12-24)
		items.append({"file": "massan_square/Sacred_Tree.glb", "pos": Vector2(72.0 - ORIGIN.x, 344.0 + 16.0 * k - ORIGIN.y) / CELL, "height": FLOOR / CELL, "yaw": 130.0 * k, "anim": ""})
	return {"items": items, "start": start}

func _ready() -> void:
	if detail_mode == "":
		detail_mode = "near"   # user 2026-12-21: no distance models in Massan (they pop when walking closer)
	_parse_shot()
	_build_environment()
	_build_sky()
	world = Node3D.new()
	world.scale = Vector3.ONE / CELL
	add_child(world)
	_build_ground()
	var base: String = preload("res://where.gd").assets()
	var missing := []
	var start := Vector2(112, 356)
	var cells_path := base.path_join(cells_file)
	if not FileAccess.file_exists(cells_path):
		missing.append(cells_path)
	var scene := _scene_items(base, missing)
	var items: Array = scene.items
	start = scene.get("start", start)
	_mark_hedges(items)
	for e in items:
		var n := _model(base, e)
		if n == null:
			if not missing.has(e.file):
				missing.append(e.file)
			continue
		n.position = Vector3(e.pos.x * CELL, e.height * CELL, e.pos.y * CELL)
		n.rotation_degrees.y = e.yaw
		n.scale *= float(e.get("scale", 1.0))
		world.add_child(n)
		for key in e.get("joins", []):
			for part in n.find_children("*", "MeshInstance3D", true, false):
				var inst := part as MeshInstance3D
				var index := inst.find_blend_shape_by_name(key)
				if index != -1:
					inst.set_blend_shape_value(index, 1.0)
	if FileAccess.file_exists(cells_path):
		var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(cells_path))
		for c in data.cells:
			cells[Vector2i(int(c[0]), int(c[1]))] = [int(c[2]) * 16.0, int(c[3]) != 0]
		for x in (range(16, 20) if cells_file.contains("592") else []):   # the closed palisade gap (see above) is a wall
			var k := Vector2i(x, 2)
			if cells.has(k):
				cells[k] = [cells[k][0] + 64.0, true]
	if OS.get_environment("LANDSTALKER_GODOT_NIGEL") != "":   # another figure for comparison, folder in nigel_study (idle01 = Nigel before the new colours)
		nigel = "nigel_study/%s/Nigel.glb" % OS.get_environment("LANDSTALKER_GODOT_NIGEL")
	hero = _model(base, {"file": nigel})
	if hero:
		world.add_child(hero)
		hero_ap = _find_player(hero)
		if OS.get_environment("LANDSTALKER_GODOT_COLLAR") == "0":   # look at Nigel without the raised collar
			for n in hero.find_children("Raised collar*", "MeshInstance3D", true, false):
				(n as MeshInstance3D).visible = false
		if hero_ap:
			for c in hero_ap.get_animation_list():
				hero_ap.get_animation(c).loop_mode = Animation.LOOP_NONE if c in ONCE else Animation.LOOP_LINEAR
			for c in ["Jump", "LeapL", "LeapR"]:
				_flatten_jump(hero_ap.get_animation(c) if hero_ap.has_animation(c) else null)
			hero_ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL   # advanced once per logic pass (_pose_hero), then the sword arm is laid over it
			_setup_upper()
			_setup_friday(base)
	else:
		missing.append(nigel)
	var s := OS.get_environment("LANDSTALKER_GODOT_START")   # test aid: start cell "x,y" of the height map
	if s != "":
		var p := s.split(",")
		start = Vector2(float(p[0]) * 16 + 8, float(p[1]) * 16 + 8)
	pos = Vector3(start.x, start.y, 0)
	var g = _ground_at(pos.x, pos.y, 999.0, true)
	pos.z = g if g != null else 0.0
	prev_pos = pos
	cam_z = pos.z
	_parse_input_script()
	testing = shot.has("file") or not script_steps.is_empty()
	if shot.has("file"):
		Engine.max_physics_steps_per_frame = 1   # test pictures: exactly one logic pass per drawn frame (hidden windows draw ~1 fps)
	yaw = 45.0
	pitch = -34.0
	dist = 12.0
	if shot.has("file"):
		var p := OS.get_environment("LANDSTALKER_GODOT_SHOT").split(",")
		if p.size() > 2: yaw = float(p[2])
		if p.size() > 3: pitch = float(p[3])
		if p.size() > 4: dist = float(p[4])
	target = _hero_point()
	cam = Camera3D.new()
	cam.fov = 40.0
	cam.near = 0.05
	cam.far = 400.0
	add_child(cam)
	_build_ui(missing, base)
	help = label
	help.visible = false                  # user 2026-12-22: no help text in Massan; Select / H shows it
	_place_hero()
	_setup_arc(base)
	_setup_npcs(base, cells_path)
	_setup_audio(base)
	_setup_talk()
	_update_camera()
	_update_label()
	print("massan: %d models, %d cells, start (%.0f, %.0f, %.0f), in after %d ms" % [items.size(), cells.size(), pos.x, pos.y, pos.z, Time.get_ticks_msec()])

func _flatten_jump(anim: Animation) -> void:
	# Strip just the baked flight. Clamping to the standing height also
	# removes the push through the toes and changes where the boots land.
	if anim == null or anim.has_meta("flat"):      # a model kept in memory (main.gd kept): done once
		return
	anim.set_meta("flat", true)
	for t in anim.get_track_count():
		if anim.track_get_type(t) != Animation.TYPE_POSITION_3D or not str(anim.track_get_path(t)).ends_with("Hips"):
			continue
		for k in anim.track_get_key_count(t):
			var f := roundi(anim.track_get_key_time(t, k) * 60.0)
			var steps := mini(f - TAKEOFF, TOUCHDOWN - f)
			if steps <= 0:
				continue
			var v: Vector3 = anim.track_get_key_value(t, k)
			for i in steps:
				v.y -= JUMP_UP[i]
			anim.track_set_key_value(t, k, v)
		break

func _flatten_load(anim: Animation) -> void:      # the bone of the load has the flight baked in like the hips (massan.gd _flatten_jump)
	if anim.has_meta("flat_load"): return
	anim.set_meta("flat_load", true)
	for t in anim.get_track_count():
		if anim.track_get_type(t) != Animation.TYPE_POSITION_3D or not str(anim.track_get_path(t)).ends_with("Load base"):
			continue
		for k in anim.track_get_key_count(t):
			var f := roundi(anim.track_get_key_time(t, k) * 60.0)
			var v: Vector3 = anim.track_get_key_value(t, k)
			for i in clampi(mini(f - TAKEOFF, TOUCHDOWN - f), 0, JUMP_UP.size()):
				v.y -= JUMP_UP[i]
			anim.track_set_key_value(t, k, v)

func _fall_pose(clearance: float) -> float:
	# Re-evaluate the distance to the floor when moving onto a terrace.
	# Reach the contact pose earlier on a high step and later on a drop.
	ticks_to_land = 0
	while clearance > 0.01:
		clearance -= FALL_DOWN[mini(fall_i + ticks_to_land, FALL_DOWN.size() - 1)]
		ticks_to_land += 1
	var phase := float(fall_i) / (fall_i + ticks_to_land)
	return maxf(jump_frame, lerpf(APEX, TOUCHDOWN, phase))

# ---- walking on the height map --------------------------------------------------------------------------------------
# Rules (user 2026-12-21 + ROM): no step up while walking, a step (also the small stairs) needs a jump; the jump rises
# by JumpAcceleration $00400C (12 passes, 28 units), falling uses FallAcceleration $0032B4 (HandleJump_Step $003FD4,
# TestForFalling $003266). Blocked cells are columns of their height: entered only from the air or from another
# blocked cell, never by walking on the ground (bush tops can be reached by jumping, houses / cliffs are too high).
func _on_heads() -> bool: return true      # acts.gd
func _runs() -> bool: return true          # acts.gd: a scene leads him at a walk

# ---- sprint (user 2026-12-25, as in the classic game on R2): only running on the ground with free hands; a jump keeps its own length, as there, so no way opens that was shut -------
var sprint_test := false               # robot.gd
var sprint := 0.0                      # 0 .. 1, eased: how much of it is seen
func _sprint_button() -> bool:
	return sprint_test if testing else Input.is_key_pressed(KEY_CTRL) or Pad.axis(JOY_AXIS_TRIGGER_RIGHT) > 0.3
func _may_sprint() -> bool: return true    # place.gd: not while the game walks him
func _sprints(d: Vector2) -> bool:
	return d.length() > 0.6 and grounded and jump_i < 0 and not _swinging() and talk_mode == "" and _runs() and load_free() and _load_pace() >= 1.0 and not _fighting() and not _busy() and _may_sprint() and _sprint_button()

func _pose_sprint(w: float) -> void:   # over the clip Run: leans into it, longer steps, wider arms
	for b in [["Thigh.L", 1.34], ["Thigh.R", 1.34], ["Shin.L", 1.16], ["Shin.R", 1.16], ["Upper arm.L", 1.45], ["Upper arm.R", 1.45]]:
		var i := skel.find_bone(b[0])
		var rest := skel.get_bone_rest(i).basis.get_rotation_quaternion()
		var turn := (rest.inverse() * skel.get_bone_pose_rotation(i)).normalized()
		if turn.w < 0.0: turn = -turn
		var a := turn.get_angle()
		if a < 0.001: continue
		skel.set_bone_pose_rotation(i, (rest * Quaternion(turn.get_axis(), a * lerpf(1.0, b[1], w))).normalized())
	for b in [["Body", 17.0], ["Head", -11.0]]:      # his eyes stay on the way
		var i := skel.find_bone(b[0])
		var up := skel.get_bone_global_pose(skel.get_bone_parent(i)).basis.get_rotation_quaternion()
		var lean := Quaternion(Vector3.RIGHT, deg_to_rad(b[1] * w))
		skel.set_bone_pose_rotation(i, (up.inverse() * lean * up * skel.get_bone_pose_rotation(i)).normalized())

func _floor_of(k: Vector2i): return cells.get(k)      # dungeon.gd: the floor of the next room goes on without a wall
func _ground_at(x: float, y: float, z: float, airborne: bool):
	# highest top under the 15 x 15 box, or null if a corner is too high / not enterable
	var g := -1e9
	var on_blocked := _blocked_under(pos.x, pos.y)
	for d in [Vector2(-HALF, -HALF), Vector2(HALF, -HALF), Vector2(-HALF, HALF), Vector2(HALF, HALF)]:
		var c = _floor_of(Vector2i(floori((x + d.x) / 16.0), floori((y + d.y) / 16.0)))
		if c == null or c[0] > z + 0.01:
			return null
		if c[1] and not airborne and not on_blocked:
			return null
		g = max(g, c[0])
	# Every person and animal can be landed on, like in the original (user 2026-12-21: from a bush onto a bear; bears
	# were skipped before, so Nigel fell into the model and stuck). Their top is a floor while Nigel is above it.
	for d in npcs if _on_heads() else []:
		if absf(x - d.pos.x) < 15.0 and absf(y - d.pos.y) < 15.0:
			var top: float = d.pos.z + d.height
			if z >= top:
				g = maxf(g, top)
	return g

# Passages ONE cell wide (two rows of trees in the Greenmaze, user 2026-12-23: he must be able to walk through): the box is 14 wide, the gap 16, so without help
# the stick has to hit the middle to a unit. Whoever walks against the edge beside such a gap is led into its middle; nothing changes at any other corner.
const LANE_REACH := 10.0              # so far beside the middle he is still led in
const LANE_PACE := 1.2                # sideways, units per pass at full stick
var lane_help := OS.get_environment("LANDSTALKER_GODOT_LANE") != "0"   # test aid: 0 = without this help

func _lane_open(c: Vector2i) -> bool:
	var k = _floor_of(c)
	return k != null and not k[1] and k[0] <= pos.z + 0.01

func _lane_shift(d: Vector2) -> Vector2:
	var along_x := absf(d.x) >= absf(d.y)
	var ahead := d.x if along_x else d.y
	var beside := d.y if along_x else d.x
	if absf(ahead) < 0.3 or absf(beside) > 0.8 * absf(ahead):
		return Vector2.ZERO
	var step := signf(ahead) * 2.0
	if _ground_at(pos.x + (step if along_x else 0.0), pos.y + (0.0 if along_x else step), pos.z, false) != null:
		return Vector2.ZERO               # the way is free
	var front := floori(((pos.x if along_x else pos.y) + signf(ahead) * (HALF + 2.0)) / 16.0)
	var at := pos.y if along_x else pos.x
	var best := 1e9
	for i: int in [-1, 0, 1]:
		var c: int = floori(at / 16.0) + i
		var way: float = c * 16.0 + 8.0 - at
		var cell := func(k: int): return Vector2i(front, k) if along_x else Vector2i(k, front)
		if absf(way) <= LANE_REACH and absf(way) < absf(best) and _lane_open(cell.call(c)) and not _lane_open(cell.call(c - 1)) and not _lane_open(cell.call(c + 1)):
			best = way
	if absf(best) > LANE_REACH or absf(best) < 0.01:
		return Vector2.ZERO
	var go := clampf(best, -LANE_PACE * d.length(), LANE_PACE * d.length())
	var to := Vector2(0.0, go) if along_x else Vector2(go, 0.0)
	return to if _ground_at(pos.x + to.x, pos.y + to.y, pos.z, false) != null and _npc_at(pos.x + to.x, pos.y + to.y, pos.z, {}) == null else Vector2.ZERO

func _glides(_ground: float) -> bool: return false      # route.gd: down a bank of the land

func _blocked_under(x: float, y: float) -> bool:
	# Nigel stands on a blocked cell (a bush top) with ANY corner of his box: he may walk on along the bushes and walk
	# off their edge (user 2026-12-21: he hung at the edge while his centre was already over the lower ground)
	for d in [Vector2(-HALF, -HALF), Vector2(HALF, -HALF), Vector2(-HALF, HALF), Vector2(HALF, HALF)]:
		var c = _floor_of(Vector2i(floori((x + d.x) / 16.0), floori((y + d.y) / 16.0)))
		if c != null and c[1] and absf(pos.z - c[0]) < 0.01:
			return true
	return false

func _stick() -> Vector2:
	if testing:
		return Vector2.ZERO
	var mv := Vector2(Pad.axis(JOY_AXIS_LEFT_X), Pad.axis(JOY_AXIS_LEFT_Y))
	if mv.length() < 0.2:
		mv = Vector2.ZERO
	# the d-pad does not walk (user 2026-12-22): up / right are the Quick Items (place.gd)
	if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT): mv.x -= 1
	if Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT): mv.x += 1
	if Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP): mv.y -= 1
	if Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN): mv.y += 1
	return mv.limit_length(1.0)

func _buttons() -> Array:
	# [jump, sword, talk]. X is both (user 2026-12-22): talk in front of a person, else the sword; what a press means is settled when it starts.
	if testing:
		return [false, false, false]
	var x := Pad.pressed(JOY_BUTTON_X)
	if not x:
		x_role = ""
	elif x_role == "":
		x_role = "talk" if talk_mode != "" or _hands_full() or (not _fighting() and _person_ahead()) else "sword"
	return [Input.is_key_pressed(KEY_SPACE) or Pad.pressed(JOY_BUTTON_A),
		Input.is_key_pressed(KEY_F) or x_role == "sword",
		Input.is_key_pressed(KEY_T) or Input.is_key_pressed(KEY_ENTER) or x_role == "talk"]

func _ill(_what: String) -> bool: return false      # place.gd: a bad condition that works right now

func _guide(mv: Vector2) -> Vector2:     # lock.gd: the stick means towards / around the enemy
	return mv

# ---- something in his hands: shop.gd ----
const AIR := ["Jump", "LeapL", "LeapR", "CarryJump"]
func _hands_full() -> bool:           # shop.gd, hands.gd: he carries something, X is for the hands, also with an enemy locked on
	return false

func _load_busy() -> bool:            # he lifts or sets down
	return false

func _load_pace() -> float:
	return 1.0

func _load_clip(want: String) -> String:
	return want

func _load_frame() -> float:
	return 0.0

func _air_clip(name: String) -> String:
	return name

func _led() -> bool: return false     # place.gd, acts.gd: a scene (or a door) leads him, X speaks to nobody meanwhile (user 2026-12-27)

func _busy() -> bool:                 # lock.gd: a dodge or stab
	return false

func _cut_goal() -> Vector2:          # way to the enemy a stroke is meant for, ZERO = none
	return Vector2.ZERO

func _note(jump: bool, slash: bool) -> void:
	# a new press is remembered for some passes (feel.early), else it counts in this pass only
	if jump and not jump_held:
		jump_wish = EARLY_JUMP if feel.early else 1
	if _direct():
		# ProcessActionButton releases the mask on button-up and consumes the
		# next press only when a cut actually starts. No queued tap after release.
		slash_held = slash_held and slash
		slash_wish = 1 if slash and not slash_held else 0
	else:
		if slash and not slash_held: slash_wish = EARLY if feel.early else 1
		slash_held = slash
	jump_held = jump

# Sample the existing rig and trail together. The edge clears on pass 5,
# sweeps quickly through the target and holds the follow-through before guard.
const DIRECT_POSES := [8.0, 10.0, 12.5, 15.0, 17.0, 18.5, 19.5, 20.0, 20.5, 21.0, 21.5, 22.5, 24.0, 26.5, 29.0, 30.8]
var direct_cut := false
var combat_motion := false

func _direct() -> bool:
	return feel.get("direct", true)      # older journeys have no switch

func _in_combat() -> bool:
	return _swinging() or _fighting() or recoil_left > 0

func _swing_pose(t: int) -> float:
	# Hand on hilt -> edge clear -> broad sweep -> return to guard. A drawn
	# blade skips the draw, never the first four passes of the hit clock.
	if t <= HIT_FROM:
		return lerpf(draw_from, 8.0, float(t - 1) / (HIT_FROM - 1))
	if direct_cut:
		return DIRECT_POSES[t - HIT_FROM]
	if t <= 10:
		return lerpf(8.0, 14.0, (t - 5) / 5.0)
	if t <= 15:
		return lerpf(14.0, 21.0, (t - 10) / 5.0)
	return lerpf(21.0, 30.8, (t - 15) / 5.0)

func _swinging() -> bool:
	return cut == "Slash" and swing_tick > 0

func _sword_pass(d: Vector2, jumping: bool) -> void:
	if cut == "":
		swing_tick = 0
	elif _swinging() and swing_tick < SWING:
		swing_tick += 1
		cut_f = _swing_pose(swing_tick)
		if swing_tick >= HIT_FROM and not _led():
			var far := _blade_meets()
			if far == INF: far = _blade_beside()
			if far < INF: _clank(far)
	elif clank_f >= 0:
		cut_f = BOUNCE[clank_f]
		clank_f += 1
		if clank_f == 1: _clank_sparks()      # now the drawn blade is where it stops
		if clank_f >= BOUNCE.size():
			clank_f = -1
			cut = ""
	else:
		swing_tick = 0
		cut_f += 1.0
		if cut_f > CUTS[cut]["end"]:
			cut = ""
	if slash_wish > 0 and not _swinging() and not _busy() and hero_ap and hero_ap.has_animation("Slash"):
		if grounded and not jumping and _wants_special():
			_special()
		else:
			if d.length() > 0.01 and not _fighting():
				facing = atan2(d.x, d.y)
			draw_from = 4.0 if cut != "" and cut_f < 40.0 else _draw_from()
			direct_cut = _direct()
			_start_cut("Slash", draw_from, 2 if direct_cut else 3)
			swing_tick = 1
			ease_upper = not grounded or jumping
			# A small step only towards a locked enemy. Never steer or
			# brake a jump, including when both buttons arrive together.
			if grounded and not jumping:
				vel = Vector2.ZERO
				if not direct_cut and feel.step and _fighting():
					step_len = clampf(_cut_goal().length() - STEP_GAP, 0.0, 8.0)
		if _direct(): slash_held = true
		slash_wish = 0
	slash_wish = maxi(0, slash_wish - 1)

# ---- the blade meets a wall (user 2027-01-02: 'stoppt der Schwertschlag und es ertoent ein klirrendes Geraeusch') --------------
# As in the original: UpdateSwordChargeLevel $006B30 asks CheckPlayerFrontBlocked $006BC0 on the passes 5 .. 19 of every stroke, also in the air. Ground ahead of him that is higher than his feet = SND_SwordHit $52
# and the stroke is over at once, it hurts nobody; he may walk and strike again. Only the height map counts there (walls, trees, rocks, furniture, steps), no figures, crates or doors that are things of their own.
# Different here: he turns freely, so the line of the blade is asked too.
const BLADE := 22                      # from his middle. There 23, but his box is 15 wide there and 14 here: an enemy between him and the wall can be struck
const BOUNCE := [6.8, 6.8, 6.6, 6.2, 5.8, 5.6, 5.5, 5.5, 5.5, 5.5, 5.5, 5.5, 5.5, 5.5]      # passes of the clip: the blade stands still where it has just reached the wall (at 8 it is through a fence), springs back, lock.gd lifts it into the guard
func _blade_stops(at: Vector2) -> bool:
	var c = _floor_of(Vector2i(floori(at.x / 16.0), floori(at.y / 16.0)))
	return c != null and c[0] > pos.z + 4.0

func _blade_line(way: Vector2, sides: Array) -> float:
	for far in range(8, BLADE + 1, 2):
		for o in sides:
			if _blade_stops(Vector2(pos.x, pos.y) + way * far + Vector2(-way.y, way.x) * o): return far
	return INF

func _blade_meets() -> float:          # how far before him, INF = nothing in the way
	clank_at = Vector2.INF
	if _blade_stops(Vector2(pos.x, pos.y)): return INF      # his own cell is the block over a door (dungeon.gd _look_from): the map says nothing about what is before him
	var way := Vector2(sin(facing), cos(facing))
	var axis := Vector2(signf(way.x), 0.0) if absf(way.x) >= absf(way.y) else Vector2(0.0, signf(way.y))
	var square := way.dot(axis) > 0.9
	var far := _blade_line(way, [0.0])
	if square: far = minf(far, _blade_line(axis, [-6.9, 0.0, 6.9]))
	if far < INF or _drawn_walls().is_empty(): return far
	far = _blade_wall(way, 0.0)
	if square: for o in [-6.0, 0.0, 6.0]: far = minf(far, _blade_wall(axis, o))
	return far

# The box of the original reaches 16 to one side as well, over its whole length: always the side that faces the viewer there (+X for NE / SW, +Y for SE / NW). So the sword catches in a narrow row of firs, whoever
# stands before him (user 2027-01-02: 'zwischen 2 Tannen in einer engen Tannenreihe bleibt das Schwert im Original auch haengen'; first left out here). Only the height map: void has no height there.
var clank_at := Vector2.INF              # where the thing beside him begins, for the sparks; INF = before him
func _blade_beside() -> float:
	if _blade_stops(Vector2(pos.x, pos.y)): return INF
	var way := Vector2(sin(facing), cos(facing))
	var axis := Vector2(signf(way.x), 0.0) if absf(way.x) >= absf(way.y) else Vector2(0.0, signf(way.y))
	if way.dot(axis) <= 0.9: return INF
	var side := Vector2(0.0, 1.0) if axis.x != 0.0 else Vector2(1.0, 0.0)
	for off: float in [9.0, 12.0, 17.0, float(BLADE)]:
		for far: float in [8.0, 15.0, float(BLADE), 0.0, -6.9]:
			var at := Vector2(pos.x, pos.y) + axis * far + side * off
			if not _blade_stops(at): continue
			clank_at = at
			return maxf(far, 0.0)
	return INF

# The outer walls of most dungeons are no ground at all in the map (void $4000, height 0), the original has no clank there. User 2027-01-02: every wall that is drawn shall clank. So the models are asked:
# where the map ends before him, does a wall that is to be seen stand there? Doors are holes in them, the black in the south and east has none.
func _drawn_walls() -> Array: return []      # room.gd, dungeon.gd: [{parts: meshes, seen: 0..1}]
func _ready_walls() -> void:             # once on arrival: the first question of each model costs up to 40 ms, later ones nothing
	for w in _drawn_walls(): for m in w.parts: if is_instance_valid(m) and m is MeshInstance3D and m.mesh != null: m.mesh.generate_triangle_mesh()
func _blade_wall(way: Vector2, aside: float) -> float:
	var from := Vector2(pos.x, pos.y) + Vector2(-way.y, way.x) * aside
	var far := 8
	while far <= BLADE and _floor_of(Vector2i(floori((from.x + way.x * far) / 16.0), floori((from.y + way.y * far) / 16.0))) != null: far += 2
	if far > BLADE: return INF
	var till := from + way * (far + 10.0)      # the stones of some walls begin a little behind the edge of the floor
	var a := world.to_global(Vector3(from.x - ORIGIN.x, FLOOR + pos.z + 12.0, from.y - ORIGIN.y))
	var b := world.to_global(Vector3(till.x - ORIGIN.x, FLOOR + pos.z + 12.0, till.y - ORIGIN.y))
	for w in _drawn_walls():
		if w.get("seen", 1.0) < 0.5: continue
		for m in w.parts:
			if not is_instance_valid(m) or not m is MeshInstance3D or m.mesh == null or not m.is_visible_in_tree(): continue
			var to: Transform3D = m.global_transform.affine_inverse()
			if not m.get_aabb().grow(0.01).intersects_segment(to * a, to * b): continue
			var tri: TriangleMesh = m.mesh.generate_triangle_mesh()
			var hit: Dictionary = tri.intersect_segment(to * a, to * b) if tri != null else {}
			if not hit.is_empty() and hit.normal.dot(to.basis * (b - a)) < 0.0: return far      # not the back of a wall that belongs to the room beyond
	return INF

func _clank(far: float) -> void:
	swing_tick = 0
	step_len = 0.0
	clank_f = 0
	cut_f = BOUNCE[0]
	_play("clang")
	if testing: print("massan: pass %d the blade meets a wall %.0f ahead at (%.1f, %.1f, %.1f)" % [pass_no, far, pos.x, pos.y, pos.z])

func _clank_sparks() -> void: pass      # training.gd

func _wants_special() -> bool:        # lock.gd: the stick asks for the stab instead of a stroke
	return false

func _special() -> void:              # lock.gd: starts it, ends the stroke before
	pass

func _step_done(t: float) -> float:
	return smoothstep(1.0, HIT_FROM + 1.0, t)

func _draw_from() -> float:           # lock.gd: with the sword in his hand the cut starts without the draw
	return 0.0

func _fighting() -> bool:             # lock.gd: an enemy is locked on, X always strikes
	return false

func _zoom() -> float:
	# L1 out, R1 in (user 2026-12-22: L2 is the lock-on alone, R2 stays free)
	return float(Pad.pressed(JOY_BUTTON_RIGHT_SHOULDER)) - float(Pad.pressed(JOY_BUTTON_LEFT_SHOULDER))

func _carrier():
	# the person / animal Nigel stands on (his feet on its top, boxes overlapping)
	for d in npcs:
		if absf(pos.x - d.pos.x) < 15.0 and absf(pos.y - d.pos.y) < 15.0 and absf(pos.z - (d.pos.z + d.height)) < 0.01:
			return d
	return null

func _physics_process(_dt: float) -> void:
	pass_no += 1
	if grounded: floor_z = pos.z         # _lift_camera: a step he only touches counts too
	prev_pos = pos
	# ride along: standing on someone who walks moves Nigel with them (user 2026-12-21; like the original)
	var carrier = _carrier()
	if carrier != null and jump_i < 0:
		var step: Vector3 = carrier.pos - carrier.prev
		if step.length() > 0.0 and _ground_at(pos.x + step.x, pos.y + step.y, pos.z, true) != null:
			pos += Vector3(step.x, step.y, 0.0)
	var mv := _stick()
	var pressed := _buttons()
	var jump: bool = pressed[0]
	var slash: bool = pressed[1]
	var act: bool = pressed[2]
	if not script_steps.is_empty():
		var st: Array = script_steps[0]
		mv = _guide(Vector2(st[1], st[2]))
		jump = st[3] in [1, 6, 7]                # 6 = jump still held while the hands button is pressed, as on the pad
		slash = st[3] in [2, 7]          # 7 = jump and sword together
		act = st[3] in [3, 6]
		fly_test = st[3] == 4
		st[0] -= 1
		if st[0] <= 0:
			script_steps.pop_front()
			var on = _carrier()
			var guard := ""
			for d in npcs:
				if d.mode == "patrol":
					guard = " guard (%.1f, %.1f)" % [d.pos.x, d.pos.y]
			print("massan: pass %d at (%.1f, %.1f, %.1f) cell (%d, %d)%s%s" % [pass_no, pos.x, pos.y, pos.z, floori(pos.x / 16), floori(pos.y / 16), " on " + on.kind if on != null else "", guard])
	if _ill("paralysed"):                    # ProcessControlScript $0017C6: nothing but Start gets through
		mv = Vector2.ZERO
		jump = false
		slash = false
		act = false
	elif _ill("confused"): mv = -mv          # HandleDirectionalControl: every direction is the opposite one
	if _ill("cursed"): slash = false         # ProcessActionButton: he cannot draw his sword
	if recoil_left > 0:
		if _led() or talk_mode != "":
			recoil_left = 0
		else:
			mv = Vector2.ZERO
			act = false
			jump = false
			slash = false
			jump_wish = 0
			slash_wish = 0
	var call_her := fly_test if testing else (Input.is_key_pressed(KEY_R) or Pad.pressed(JOY_BUTTON_Y))
	if call_her and not fly_held:
		_friday_button()
	fly_held = call_her
	var raw_any := act or jump
	var press := raw_any and not act_held
	if talk_mode != "":
		_update_talk(press, mv)
		jump_held = true
		mv = Vector2.ZERO
		jump = false
		slash = false
		jump_wish = 0
		slash_wish = 0
	elif act and not x_held and not _led():
		_try_talk()
	act_held = raw_any
	x_held = act
	# camera relative: stick up = away from the camera
	var a := deg_to_rad(yaw)
	var fwd := Vector2(-sin(a), -cos(a))
	var right := Vector2(cos(a), -sin(a))
	var d := right * mv.x - fwd * mv.y
	var moving := d.length() > 0.01
	var airborne := not grounded
	if _climbing(d, jump):                   # climb.gd: this pass belongs to the ladder
		_note(false, false)
		jump_held = jump
		_pass_done()
		return
	_note(jump, slash)
	var jumping := jump_wish > 0 and grounded and not _busy() and not _load_busy()
	var sprint_launch := jumping and moving and _sprints(d)
	_sword_pass(d, jumping)
	if airborne or jumping:
		step_len = 0.0
	if _swinging() and step_len > 0.0 and swing_tick <= HIT_FROM + 1:
		var step := step_len * (_step_done(swing_tick) - _step_done(swing_tick - 1)) * Vector2(sin(facing), cos(facing))
		if _ground_at(pos.x + step.x, pos.y, pos.z, airborne) != null and _npc_at(pos.x + step.x, pos.y, pos.z, {}) == null:
			pos.x += step.x
		if _ground_at(pos.x, pos.y + step.y, pos.z, airborne) != null and _npc_at(pos.x, pos.y + step.y, pos.z, {}) == null:
			pos.y += step.y
	var locked := (_swinging() and grounded and not jumping) or _load_busy()
	if locked:
		moving = false
	var fast := sprint_launch or (moving and _sprints(d))
	sprint = move_toward(sprint, 1.0 if fast else 0.0, 0.10)
	combat_motion = _direct() and not _led() and talk_mode == "" and not _hands_full() and _in_combat()
	var goal_v := d * SPEED * _load_pace() * (SPRINT if fast else 1.0) if moving else Vector2.ZERO
	if airborne and gap_pace > 1.0: goal_v = d.normalized() * SPEED * gap_pace if d.length() > 0.5 else goal_v
	elif not airborne: gap_pace = 1.0
	if not feel.run or (combat_motion and grounded and not jumping and not fast):
		vel = goal_v
	else:
		vel = vel.move_toward(goal_v, (0.8 if airborne and gap_pace > 1.0 else SPEED_UP) if moving else SLOW_DOWN)
	if lane_help and moving and not airborne:
		var over := _lane_shift(d)
		if over != Vector2.ZERO:
			pos.x += over.x
			pos.y += over.y
			vel = Vector2(vel.x, 0.0) if over.x == 0.0 else Vector2(0.0, vel.y)
	if recoil_left > 0:
		# The last step faces back towards the attacker. Use the same walls,
		# ledges and occupants as walking, without acceleration or coasting.
		vel = -recoil_step if recoil_left == 1 else recoil_step
	# Only a real step can make contact. _npc_at also serves pathfinding and placement.
	var blocked_by = null
	if vel.length() > 0.001:
		for axis in 2:
			if vel[axis] == 0.0: continue
			var target := pos
			target[axis] += vel[axis]
			if _ground_at(target.x, target.y, pos.z, airborne) != null:
				var who = _npc_at(target.x, target.y, pos.z, {})
				if who == null:
					pos[axis] = target[axis]
					continue
				if recoil_left == 0 and who.get("kind", "") in ["foe", "orc", "slime"]:
					blocked_by = who
			if absf(vel[axis]) > SPEED:
				target[axis] = pos[axis] + vel[axis] * 0.4
				if _ground_at(target.x, target.y, pos.z, airborne) != null and _npc_at(target.x, target.y, pos.z, {}) == null:
					pos[axis] = target[axis]
			vel[axis] = 0.0
	if recoil_left > 0:
		recoil_left -= 1
		vel = Vector2.ZERO
	if moving:
		facing = atan2(d.x, d.y)
	var g = _ground_at(pos.x, pos.y, pos.z, true)
	if g == null:                            # at the very edge of the map the rounding of his place puts a corner over it: he 'stood' in the air and climbed into the sky jump by jump (601, 2026-12-24)
		for o in [Vector2(-0.02, 0), Vector2(0.02, 0), Vector2(0, -0.02), Vector2(0, 0.02), Vector2(-0.02, -0.02), Vector2(0.02, -0.02), Vector2(-0.02, 0.02), Vector2(0.02, 0.02)]:
			g = _ground_at(pos.x + o.x, pos.y + o.y, pos.z, true)
			if g != null:
				pos.x += o.x
				pos.y += o.y
				break
	var ground: float = g if g != null else pos.z
	var landed := false
	if jumping:
		jump_wish = 0
		air_clip = _air_clip(_leap_side() if moving and d.length() > 0.6 else "Jump")
		jump_i = 0
		fall_i = 0
		leapt = true
		gap_pace = _over_gap(d) if moving and d.length() > 0.7 and load_free() else 1.0
		if jump_sound: _play("jump")   # the original jump sound $53 (user 2026-12-21: now with it, first only the landing)
	jump_wish = maxi(0, jump_wish - 1)
	if jump_i >= 0:
		pos.z += JUMP_UP[jump_i]
		jump_i += 1
		jump_frame = TAKEOFF + jump_i
		if jump_i >= JUMP_UP.size():
			jump_i = -1
	elif pos.z > ground + 0.01 and not _glides(ground):
		pos.z = max(ground, pos.z - FALL_DOWN[min(fall_i, FALL_DOWN.size() - 1)])
		fall_i += 1
		if not airborne:
			jump_frame = 29.0  # walking off a ledge skips the upward poses
			air_clip = _air_clip(_leap_side() if moving and d.length() > 0.6 else "Jump")
		jump_frame = _fall_pose(pos.z - ground)
		if pos.z <= ground + 0.01:
			landed = true
			fall_i = 0
	else:
		pos.z = ground
		fall_i = 0
	grounded = jump_i < 0 and pos.z <= ground + 0.01
	if grounded: leapt = false
	# At the apex both step counters are inactive for one tick. Stay airborne
	# until there is actual contact, including when a new input arrives there.
	if landed:
		_play("land")
		landing = RECOVERY
	elif landing > 0:
		landing -= 1
	if moving or not grounded or (locked and swing_tick == 1):
		landing = 0

	# Blend into the incoming stride before impact. If input stops, the
	# stationary landing remains available, even on the last airborne tick.
	var running := d.length() > 0.6
	var running_in := running and fall_i > 0 and ticks_to_land <= RUN_BLEND and _runs()
	var want := "Stand"
	# Start a planted stance only for a ground strike. Keep the landing
	# under an airborne stroke, even if its hit window runs past contact.
	if cut != "" and grounded and not _load_busy() and (swing_tick == 1 or (clip == cut and not moving)):
		want = cut
	elif not grounded and not running_in:
		want = air_clip
	elif landing > 0:
		want = "Jump"
	elif moving:
		want = "Run" if running and _runs() else "Walk"
	elif hero_ap and hero_ap.has_animation("Idle") and talk_mode == "" and fly_mode == "":   # called while she peeks: the scene ends, she ducks and comes out
		idle_left -= 1
		if clip == "Idle" and hero_ap.current_animation_position < hero_ap.current_animation_length - 0.02:
			want = "Idle"
		elif idle_left <= 0 and clip == "Stand":
			want = "Idle"
	if tail_f >= 0.0 and clip != "Idle":
		idle_left = maxi(idle_left, 120)      # she is still turning round in there
	if want not in ["Stand", "Idle"] or talk_mode != "":
		idle_left = idle_wait
	elif clip == "Idle" and want == "Stand":
		idle_left = 600 + randi() % 480      # the next time not before ten seconds
	want = _load_clip(want)
	if hero_ap:
		if want != clip and hero_ap.has_animation(want):
			hero_ap.speed_scale = 1.0
			if want in CUTS or want in ["PickUp", "PutDown"]:
				hero_ap.play(want, 0.0, 0.0)     # posed below from cut_f, eased in by _pose_hero
			elif want in AIR:
				# Hold only this clip. The mixer clock must keep advancing for
				# the takeoff blend from the current stride to finish.
				hero_ap.play(want, 0.055, 0.0)
			elif clip in AIR and want == "Run":
				hero_ap.play(want, RUN_BLEND / 60.0)
				# The player advances once on this tick as well.
				var lead := ticks_to_land + 1 if running_in else 1
				var stride := RUN_ANIM * clampf(vel.length() / SPEED, 0.45 * d.length(), 1.0) * lerpf(1.0, 1.28, sprint)
				# LeapL comes down on the left foot (Run 0), LeapR and Jump on the right one (20)
				hero_ap.seek(fposmod((0.0 if clip == "LeapL" else RUN_CYCLE / 2.0) - lead * stride, RUN_CYCLE) / 60.0, true)
			else:
				hero_ap.play(want, 0.5 if clip in ["Death", "Sleep"] and want == "Stand" else 0.12)      # he gets up
			clip = want
		if clip in CUTS:
			hero_ap.seek(cut_f / 60.0, true)
		elif clip in ["PickUp", "PutDown"]:
			hero_ap.seek(_load_frame() / 60.0, true)
		elif clip in AIR:
			var f := jump_frame if not grounded else float(TOUCHDOWN + RECOVERY - landing)
			hero_ap.seek(f / 60.0, true)
		elif moving:
			var pace := clampf(vel.length() / SPEED, 0.45 * d.length(), 1.0) if feel.run else d.length()
			hero_ap.speed_scale = RUN_ANIM * pace * lerpf(1.0, 1.28, sprint) if clip == "Run" else clampf(pace / 0.6, 0.5, 1.65 if clip == "CarryWalk" else 1.35) * (2.1 if clip == "CarryWalk" else 1.4)
		else:
			hero_ap.speed_scale = 1.0
		_pose_hero()
	_walk_contact(blocked_by)
	_pass_done()

func _walk_contact(_blocker) -> void:      # training.gd, after facing, recoil and landing are settled
	pass

func _climbing(_d: Vector2, _jump: bool) -> bool:     # climb.gd
	return false

func _pass_done() -> void:            # what every logic pass ends with
	_update_arc()
	_update_npcs()
	_update_label()
	var seq := OS.get_environment("LANDSTALKER_GODOT_SEQ")   # test aid: folder, one picture per logic pass (with LANDSTALKER_GODOT_INPUT)
	if seq != "" and pass_no > 1:
		get_viewport().get_texture().get_image().save_png(seq.path_join("p%03d.png" % (pass_no - 1)))
	if shot.has("file") and script_steps.is_empty():
		frame += 1
		if frame >= shot["frames"]:
			var img := get_viewport().get_texture().get_image()
			img.save_png(shot["file"])
			print("massan: picture ", shot["file"])
			get_tree().quit()

# ---- sword over legs ---------------------------------------------------------------------------------------------------
func _snap(blend: int) -> void:       # the pose of this moment melts into the next ones
	ease_from = []
	for b in skel.get_bone_count():
		ease_from.append([skel.get_bone_pose_position(b), skel.get_bone_pose_rotation(b)])
	ease_i = 0
	ease_n = blend
	ease_upper = false

func _start_cut(name: String, f: float, blend: int, quiet := false) -> void:
	cut = name
	cut_f = f
	swing_tick = 0
	step_len = 0.0
	clank_f = -1
	_snap(blend)
	if not quiet:
		_play("sword")

func _leap_side() -> String:
	# the leg that is about to swing through leads the jump; without a run (or on old models) the plain choice
	if not hero_ap or not hero_ap.has_animation("LeapL"):
		return "Jump"
	var p := fposmod(hero_ap.current_animation_position * 60.0, RUN_CYCLE) if clip == "Run" else 28.0
	# Match the nearer of the two launch strides (Run frames 28 and 8).
	return "LeapL" if p >= 18.0 and p < 38.0 else "LeapR"

func _setup_upper() -> void:
	skel = hero.find_children("*", "Skeleton3D", true, false)[0]
	for c in CUTS:
		upper[c] = _upper_tracks(c)

func _upper_tracks(c: String) -> Array:      # of a clip: everything above the hips
	var list := []
	if not hero_ap.has_animation(c):
		return list
	var root := hero_ap.get_node(hero_ap.root_node)
	var a := hero_ap.get_animation(c)
	for t in a.get_track_count():
		var path := a.track_get_path(t)
		var part := path.get_concatenated_subnames()
		var kind := a.track_get_type(t)
		if kind == Animation.TYPE_BLEND_SHAPE:
			var mesh := root.get_node_or_null(NodePath(path.get_concatenated_names())) as MeshInstance3D
			if mesh and mesh.find_blend_shape_by_name(part) >= 0:
				list.append([t, kind, mesh, mesh.find_blend_shape_by_name(part)])
		elif kind in [Animation.TYPE_POSITION_3D, Animation.TYPE_ROTATION_3D]:
			var legs := part.begins_with("Hips") or part.begins_with("Thigh") or part.begins_with("Shin") or part.begins_with("Boot") or part.begins_with("Load")
			if not legs and skel.find_bone(part) >= 0:
				list.append([t, kind, null, skel.find_bone(part)])
	return list

func _over_legs() -> void:            # shop.gd: the throw
	pass

func _overlay(w: float, what := cut, pass_f := cut_f) -> void:
	# the sword clip on everything above the hips: hand, blade and scabbard hang on the hips together, so they stay in step over any legs
	var a := hero_ap.get_animation(what)
	var time := pass_f / 60.0
	for e in upper[what]:
		if e[1] == Animation.TYPE_ROTATION_3D:
			skel.set_bone_pose_rotation(e[3], skel.get_bone_pose_rotation(e[3]).slerp(a.rotation_track_interpolate(e[0], time), w))
		elif e[1] == Animation.TYPE_POSITION_3D:
			skel.set_bone_pose_position(e[3], skel.get_bone_pose_position(e[3]).lerp(a.position_track_interpolate(e[0], time), w))
		else:
			e[2].set_blend_shape_value(e[3], lerpf(e[2].get_blend_shape_value(e[3]), a.blend_shape_track_interpolate(e[0], time), w))

func _setup_friday(base: String) -> void:
	if OS.get_environment("LANDSTALKER_GODOT_IDLE") != "":   # test aid: passes until the Idle starts
		idle_wait = int(OS.get_environment("LANDSTALKER_GODOT_IDLE"))
		idle_left = idle_wait
	if not hero_ap.has_animation("Idle") or skel.find_bone("Pack") < 0:
		return
	for n in hero.find_children("*", "MeshInstance3D", true, false):
		var shape := (n as MeshInstance3D).find_blend_shape_by_name("Flap lift")
		if shape >= 0:
			flap_parts.append([n, shape, FLAP_AJAR])
	friday = _model(base, {"file": FRIDAY})
	if friday == null:
		return
	friday_ap = _find_player(friday)
	friday_ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for n in friday.find_children("*", "MeshInstance3D", true, false):   # in the pack only head, arms and bodice
		var mesh_name := str(n.name).to_lower()
		if mesh_name.contains("legs") or mesh_name.contains("wings") or mesh_name.contains("tail"):
			(n as MeshInstance3D).visible = false
	# seat = T(hip) * Rz(turn) * S * T(-her hips), Blender axes (x, y, z) -> Godot (x, z, -y)
	var hip := Vector3(PEEK_HIP.x, PEEK_HIP.z, -PEEK_HIP.y)
	var seat := Transform3D(Basis(Vector3.UP, deg_to_rad(PEEK_TURN)).scaled(Vector3.ONE * PEEK_SCALE), hip)
	seat = seat * Transform3D(Basis(), Vector3(0, -PEEK_HIPS, 0.05))
	var hold := BoneAttachment3D.new()
	skel.add_child(hold)
	hold.bone_name = "Pack"
	hold.add_child(friday)
	friday.transform = skel.get_bone_global_rest(skel.find_bone("Pack")).affine_inverse() * seat
	friday.visible = false
	var pushed = JSON.parse_string(FileAccess.get_file_as_string(base.path_join("friday/anim02/flap.json")))
	if pushed is Dictionary:
		flap_push = pushed
	flyer = _model(base, {"file": FRIDAY})
	flyer_ap = _find_player(flyer) if flyer else null
	if flyer_ap == null or not flyer_ap.has_animation("Out"):
		flyer = null
		return
	flyer_ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	flyer.visible = false
	world.add_child(flyer)

# ---- scenes with her (user 2026-12-24) ------------------------------------------------------------------------------------
var without_her := false              # the opening: he has not met her yet, nothing of her on the pack
var hover_at := Vector3.INF           # a scene gives her another place than beside him (height map units: x, y, z)
var fly_look := NAN                   # a scene turns her that way while she hovers
var magic = null                      # her healing (impact.gd Magic)
var magic_t := -1.0
const MAGIC_LONG := 150.0
func _friday_is_out() -> void:        # a scene begins with her beside him
	if flyer == null:
		return
	without_her = false
	fly_mode = "hover"
	fly_home = false
	fly_t = 0.0
	fly_near = 0.0
	tail_f = TAIL_GONE
	tail_turn = TURN_ROUND
	tail_slide = 1.0
	tail_loose = 0.0
	fly_pos = _hover_place() + Vector3(0, PEEK_HIPS * PEEK_SCALE, 0)
	fly_vel = Vector3.ZERO
	fly_face = facing + 0.55
	flyer.visible = true

func _heal_magic(on: Vector3) -> void:      # on = the middle of him who is healed (height map units).  Poses of the original ($63, animation 8): hands before the chest, both arms high, a sweep down while light falls on him
	if flyer == null or fly_mode != "hover":
		return
	magic = load("res://impact.gd").Magic.new()
	world.add_child(magic)
	magic.position = Vector3(on.x - ORIGIN.x, on.z + FLOOR, on.y - ORIGIN.y)
	magic_t = 0.0

func _fly_bone(sk: Skeleton3D, bone: String, way: Vector3, w: float) -> void:      # turns a bone of hers so that it points along `way` (her own space)
	var i := sk.find_bone(bone)
	var g := sk.get_bone_global_pose(i)
	var to := Quaternion(g.basis.y.normalized(), way.normalized())
	sk.set_bone_global_pose(i, Transform3D(Basis(Quaternion.IDENTITY.slerp(to, w)) * g.basis, g.origin))

func _pose_magic() -> void:
	if magic_t < 0.0:
		return
	magic_t += 1.0
	var t := magic_t
	if t == 44.0: _play("magic")
	magic.tick(t - 40.0)
	var sk: Skeleton3D = flyer.find_children("*", "Skeleton3D", true, false)[0]
	var chest := smoothstep(0.0, 12.0, t) * (1.0 - smoothstep(16.0, 34.0, t))
	var high := smoothstep(16.0, 34.0, t) * (1.0 - smoothstep(44.0, 54.0, t))
	var low := smoothstep(44.0, 54.0, t) * (1.0 - smoothstep(118.0, 142.0, t))
	for s in [["L", 1.0], ["R", -1.0]]:
		var x: float = s[1]
		var up := Vector3(x * 0.55, -0.75, 0.35) * chest + Vector3(x * 0.42, 0.95, 0.12) * high + Vector3(x * 0.80, -0.30, 0.62) * low
		var fore := Vector3(-x * 0.62, 0.55, 0.55) * chest + Vector3(-x * 0.40, 0.95, 0.08) * high + Vector3(x * 0.45, -0.42, 0.80) * low
		var w := chest + high + low
		if up.length() < 0.05: continue
		_fly_bone(sk, "Upper arm." + s[0], up, w)
		_fly_bone(sk, "Forearm." + s[0], fore, w)
		_fly_bone(sk, "Hand." + s[0], fore, w * 0.8)
	_fly_bone(sk, "Head", Vector3(0, 1.0, -0.30) * high + Vector3(0, 1.0, 0.34) * low + Vector3(0, 1, 0) * (chest + 0.01), high + low)
	flyer.transform = flyer.transform.translated(Vector3(0, 3.0 * high - 1.0 * chest, 0))
	var turn := TAU * smoothstep(20.0, 58.0, t)      # once round her own axis as she swings
	flyer.transform = flyer.transform * Transform3D(Basis(Vector3.UP, turn), Vector3.ZERO)
	if t >= MAGIC_LONG:
		magic.queue_free()
		magic = null
		magic_t = -1.0

func _friday_button() -> void:        # dungeon.gd
	_call_friday()

func _call_friday() -> void:
	if flyer == null or without_her:
		return
	if fly_mode == "":
		fly_mode = "call"
	elif fly_mode == "hover":
		fly_home = true

func _hover_place() -> Vector3:           # over Nigel's right shoulder, a little in front
	if hover_at != Vector3.INF:
		return Vector3(hover_at.x - ORIGIN.x, hover_at.z + FLOOR, hover_at.y - ORIGIN.y)
	var f := Vector3(sin(facing), 0, cos(facing))
	return Vector3(pos.x - ORIGIN.x, pos.z + FLOOR + 20.0, pos.y - ORIGIN.y) + Vector3(-f.z, 0, f.x) * 15.0 + f * 4.0

func _fly_seat() -> Transform3D:
	# her seat where the pack is now. Not friday.global_transform: the BoneAttachment3D is one pass late, while Nigel ran she hung outside behind the pack
	var seat := world.global_transform.affine_inverse() * skel.global_transform * skel.get_bone_global_pose(skel.find_bone("Pack")) * friday.transform
	if fly_mode == "back":                # she comes head first: half a turn about her own axis (SEAT_IN in recipes/friday/peek_times.py)
		seat = seat * Transform3D(Basis(Vector3.UP, PI), Vector3(0, 0, -0.10))
	return seat

func _hero_logic() -> Vector3:            # where he stands after this pass; he is drawn between the last two (_place_hero)
	return Vector3(pos.x - ORIGIN.x, pos.z + FLOOR, pos.y - ORIGIN.y)

func _place_flyer() -> void:              # after Nigel has his place in the picture
	if flyer == null or not flyer.visible or fly_near <= 0.0:
		return
	if fly_near >= 1.0:
		flyer.transform = _fly_seat()
	else:                                 # just off the pack or just before it
		flyer.transform = fly_at.translated((hero.position - _hero_logic()) * fly_near)

func _update_flyer() -> void:
	if flyer == null:
		return
	if fly_mode == "call" and clip != "Idle" and friday_f < 0.0:
		fly_mode = "out"
		fly_t = 16.0 if tail_f >= TAIL_GONE and tail_f < TAIL_BACK else 0.0   # she is inside already, no tail to pull in
	if fly_mode != "":
		idle_left = idle_wait             # no peeking while she is outside
	var inside := fly_mode in ["", "call"]
	if inside:
		flyer.visible = false
		return
	if fly_home and fly_mode == "hover" and int(fly_beat) % 24 == int(24.0 - (FLIGHT - IN_PRE)):   # clip In begins with the wings of pass 0
		fly_home = false
		fly_mode = "back"
		fly_t = 0.0
		fly_from = fly_pos - _hover_place() - Vector3(0, PEEK_HIPS * PEEK_SCALE, 0)   # goes along when Nigel runs
	fly_t += 1.0
	var goal := _hover_place() + Vector3(0, PEEK_HIPS * PEEK_SCALE, 0)   # where her body belongs
	var f := -1.0                         # pass of the way out: up to OUT_REL crawling, then flying
	if fly_mode == "out":
		f = fly_t - OUT_WAIT
		if f >= OUT_REL + FLIGHT:
			fly_mode = "hover"
			fly_t = 0.0
			f = -1.0
		elif f < 0.0:                     # still inside, she pulls her tail in
			flyer.visible = false
			return
	elif fly_mode == "back":
		goal += fly_from
	var seat := _fly_seat().translated(_hero_logic() - hero.position)
	fly_near = 0.0
	var before := fly_pos
	var turn := Basis.IDENTITY
	if fly_mode == "hover" and hover_at != Vector3.INF and fly_pos.distance_to(goal) > 50.0:      # a long way: at her own pace
		fly_pos = fly_pos.move_toward(goal, lerpf(fly_vel.length(), 4.2, 0.1) + 0.1)
	elif fly_mode == "hover":
		fly_pos = fly_pos.lerp(goal + (Vector3(pos.x - prev_pos.x, 0, pos.y - prev_pos.y) * 9.0 if hover_at == Vector3.INF else Vector3.ZERO), 0.085)   # looks ahead, else she hangs in Nigel's hair when he runs
	elif fly_mode == "back" and fly_t >= FLIGHT:
		flyer.visible = true
		flyer.transform = seat
		fly_near = 1.0
		fly_pos = seat * (BODY + IN_AWAY)
		_flyer_clip("In", fly_t - FLIGHT + IN_PRE)
		if fly_t >= FLIGHT + IN_END - IN_PRE:      # her tail hangs out already, exactly where the tail on the pack hangs: from the next pass on that one is seen
			fly_mode = ""
			tail_f = -1.0
			tail_turn = 0
			tail_slide = 0.0
			tail_loose = 0.0
		return
	elif f >= 0.0 and f <= OUT_REL:       # on the pack: exactly in its space, the hands stay on the lip
		flyer.visible = true
		flyer.transform = seat
		fly_near = 1.0
		fly_pos = seat * (BODY + OUT_AWAY)
		fly_vel = Vector3.ZERO
		fly_face = seat.basis.get_euler().y
		_flyer_clip("Out", f)
		return
	var w := 1.0
	var away := IN_AWAY if fly_mode == "back" else OUT_AWAY
	if fly_mode == "back":
		f = OUT_REL + FLIGHT - fly_t
	if f > OUT_REL:                       # a bow out to the side and up, never through the flap or Nigel's hair
		w = (f - OUT_REL) / FLIGHT
		w = lerpf(w, smoothstep(0.0, 1.0, w), 0.45)
		var h := Vector3(sin(facing), 0, cos(facing))
		var side := Vector3(-h.z, 0, h.x)
		var from := seat * (BODY + away)
		fly_pos = from.bezier_interpolate(from + side * 13.0 - h * 4.0 + Vector3(0, 2.0, 0), goal + side * 6.0 - h * 7.0 - Vector3(0, 3.0, 0), goal, w)
	fly_vel = fly_vel.lerp(fly_pos - before, 0.2)
	var look := facing + 0.55 if fly_vel.length() < 0.5 or fly_mode == "back" else atan2(fly_vel.x, fly_vel.z)   # beside him half turned to him, on the way where she flies
	if fly_mode == "hover" and not is_nan(fly_look) and fly_vel.length() < 1.5: look = fly_look
	fly_face = lerp_angle(fly_face, look, 0.12)
	turn = Basis(Vector3.UP, fly_face) * Basis(Vector3.RIGHT, clampf(Vector2(fly_vel.x, fly_vel.z).length() * 0.28, 0.0, 0.5))
	if f > OUT_REL:
		turn = seat.basis.orthonormalized().slerp(turn.orthonormalized(), smoothstep(0.0, 0.6, w))
	turn = turn * Basis.from_scale(Vector3.ONE * PEEK_SCALE)
	var body := BODY
	var landing := fly_mode == "back" and fly_t > FLIGHT - IN_PRE
	if landing or (fly_mode == "out" and f > OUT_REL and f < OUT_END):
		body += away
	flyer.visible = true
	flyer.transform = Transform3D(turn, fly_pos - turn * body)
	fly_at = flyer.transform
	fly_near = minf(1.0 - w, 0.999) if fly_mode != "hover" else 0.0
	if landing:
		_flyer_clip("In", fly_t - FLIGHT + IN_PRE)
	elif fly_mode == "out" and f > OUT_REL and f < OUT_END:
		_flyer_clip("Out", f)
	else:
		fly_beat = 0.0 if fly_mode == "out" and f <= OUT_END else fmod(fly_beat + 1.0, 48.0)
		_flyer_clip("Fly", fly_beat)
		_pose_magic()

func _flyer_clip(name: String, f: float) -> void:
	if flyer_ap.current_animation != name:
		for k in flyer.find_children("*", "Skeleton3D", true, false):      # only In makes the folded wings smaller
			(k as Skeleton3D).reset_bone_poses()
		flyer_ap.play(name, 0.0, 0.0)
	flyer_ap.seek(maxf(f, 0.0) / 60.0, true)
	for n in flyer.find_children("*", "MeshInstance3D", true, false):   # deep in the bag nobody sees them, but they would stick out of the bottom (measured)
		var part := str(n.name).to_lower()
		n.visible = name != "Out" or not ((part.contains("legs") and f < 30.0) or (part.contains("wings") and f < 12.0))
		if name == "In" and not part.contains("tail"):      # sunk into the bag: out of sight, else they come out of its bottom
			n.visible = f < (IN_LEGS if part.contains("legs") else IN_DEEP)

func _update_tail() -> bool:
	if without_her:
		tail_slide = 1.0
		_drape_tail(-1.0)
		return false
	var peeking := friday_f >= TAIL_GONE and friday_f <= PEEK_GONE
	var outside := fly_mode in ["out", "hover", "back"]
	if peeking or outside:
		tail_turn = TURN_ROUND
		if peeking:
			tail_f = TAIL_GONE
		elif tail_f < 0.0:
			tail_f = TAIL_FROM
		elif tail_f >= TAIL_BACK:         # called again while it comes out: back in from there
			tail_f = lerpf(TAIL_GONE, TAIL_FROM, clampf((tail_f - TAIL_BACK) / 26.0, 0.0, 1.0))
		else:
			tail_f = minf(tail_f + 1.7, TAIL_GONE)
	elif tail_f >= TAIL_BACK:
		tail_f += 1.0
		if tail_f > TAIL_DONE:
			tail_f = -1.0
	elif tail_f >= 0.0:
		tail_f = minf(tail_f + 1.7, TAIL_GONE)
		tail_turn -= 1
		if tail_turn <= 0:
			tail_f = TAIL_BACK
	var t := tail_f if tail_f >= 0.0 else friday_f if clip == "Idle" else -1.0
	tail_slide = move_toward(tail_slide, _tail_gone(t), 0.16)
	tail_loose = move_toward(tail_loose, 0.0 if clip == "Idle" or tail_slide > 0.01 else 1.0, 0.08)
	_drape_tail(t)
	return tail_f >= 0.0 and tail_f < TAIL_BACK + 30.0 and not peeking and not outside

# The tail hangs OVER THE LIP of the opening (user 2026-12-22: it floated beside it, its cut end in sight; the clips still have the way out of the
# closed pack). Here its way in the pack's rest space (x, height, -depth): up out of the dark, joint TAIL_LIP on the leather lip, down onto the edge of
# the side pocket and along it. Lip and pocket measured on the mesh: lip centre x -3.08, height 19.42, thick 0.10; pocket x -4.10 below 18.4.
const TAIL_LIP := 3
const TAIL_WAY := [Vector3(2.7, 16.3, -2.6), Vector3(1.0, 16.1, -2.5), Vector3(-0.6, 15.9, -2.5), Vector3(-1.5, 16.4, -2.7), Vector3(-2.05, 17.5, -2.72),
	Vector3(-2.52, 18.6, -2.68), Vector3(-2.80, 19.28, -2.65), Vector3(-3.10, 19.72, -2.62), Vector3(-3.50, 19.58, -2.62), Vector3(-3.92, 19.10, -2.66),
	Vector3(-4.20, 18.55, -2.74), Vector3(-4.27, 17.95, -2.88), Vector3(-4.25, 17.35, -3.03), Vector3(-4.24, 16.75, -3.08), Vector3(-4.28, 16.2, -2.98), Vector3(-4.42, 15.7, -2.82)]
const TAIL_THICK := 0.13
var tail_slide := 0.0                 # 0 = hangs out, 1 = all inside
var tail_loose := 1.0                 # how much of the clip's swing the free end takes
var tail_bones := PackedInt32Array()
var tail_rest: Array[Transform3D] = []      # in the skeleton's rest, the last one is the tip
var tail_still: Array[Vector3] = []   # the joints in the first pass of Stand, pack's rest space
var tail_len := PackedFloat32Array()  # joint i from joint 0 along the tail
const TAIL_TWIST := -0.85              # turns the arrow flat against the pocket
var tail_line := PackedVector3Array() # TAIL_WAY, dense
var tail_at := PackedFloat32Array()
var tail_zero := 0.0                  # place of joint 0 on it

func _tail_gone(t: float) -> float:
	# the marks of the Idle (recipes/nigel/idle01.py `gone`): in, a small jerk outwards before each move
	if t < TAIL_FROM or t > TAIL_BACK + 26.0:
		return 0.0
	if t < TAIL_FROM + 8.0:
		return -0.03 * smoothstep(TAIL_FROM, TAIL_FROM + 8.0, t)
	if t < TAIL_BACK:
		return lerpf(-0.03, 1.0, smoothstep(TAIL_FROM + 8.0, TAIL_FROM + 26.0, t))
	return 1.0 - smoothstep(TAIL_BACK + 2.0, TAIL_BACK + 26.0, t)

func _tail_point(s: float) -> Vector3:
	s = clampf(s, 0.0, tail_at[-1])
	var i := clampi(tail_at.bsearch(s) - 1, 0, tail_at.size() - 2)
	return tail_line[i].lerp(tail_line[i + 1], (s - tail_at[i]) / maxf(1e-5, tail_at[i + 1] - tail_at[i]))

func _tail_side(p: Vector3) -> float:
	# the outermost x the middle of the tail may have here
	var x := -3.19
	if p.y < 18.9:
		x = lerpf(-4.10, -3.90, smoothstep(18.3, 18.9, p.y))
		x = lerpf(x, -3.05, smoothstep(3.5, 4.1, -p.z))
	return x - TAIL_THICK

func _setup_tail() -> void:
	for i in 11:
		var b := skel.find_bone("Friday.%02d" % i)
		tail_bones.append(b if b >= 0 else skel.find_bone("Friday_%02d" % i))
		tail_rest.append(skel.get_bone_global_rest(tail_bones[i]))
	var last := tail_rest[10]
	tail_rest.append(Transform3D(last.basis, last.origin + last.basis.y.normalized() * 0.70))
	var a := hero_ap.get_animation("Stand")
	var still := Transform3D(skel.get_bone_global_rest(skel.find_bone("Pack")))
	for i in 11:
		var own := skel.get_bone_rest(tail_bones[i])
		for t in a.get_track_count():
			if a.track_get_path(t).get_subname_count() > 0 and skel.find_bone(a.track_get_path(t).get_subname(0)) == tail_bones[i]:
				if a.track_get_type(t) == Animation.TYPE_ROTATION_3D:
					own.basis = Basis(a.rotation_track_interpolate(t, 0.0))
				elif a.track_get_type(t) == Animation.TYPE_POSITION_3D:
					own.origin = a.position_track_interpolate(t, 0.0)
		still = still * own
		tail_still.append(still.origin)
	tail_still.append(still * Vector3(0, 0.70, 0))
	tail_len.append(0.0)
	for i in 11:
		tail_len.append(tail_len[i] + tail_rest[i].origin.distance_to(tail_rest[i + 1].origin))
	var lip := 0.0
	for i in TAIL_WAY.size() - 1:
		for k in 16:
			var p: Vector3 = TAIL_WAY[i].cubic_interpolate(TAIL_WAY[i + 1], TAIL_WAY[maxi(0, i - 1)], TAIL_WAY[mini(TAIL_WAY.size() - 1, i + 2)], k / 16.0)
			tail_at.append(0.0 if tail_line.is_empty() else tail_at[-1] + tail_line[-1].distance_to(p))
			tail_line.append(p)
			if i == 7 and k == 0:
				lip = tail_at[-1]
	tail_zero = lip - tail_len[TAIL_LIP]

func _drape_tail(t: float) -> void:
	if tail_rest.is_empty():
		_setup_tail()
	var pack := skel.find_bone("Pack")
	var pack_pose := skel.get_bone_global_pose(pack)
	var space := pack_pose * skel.get_bone_global_rest(pack).affine_inverse()
	# the swing of the clip, seen from the joint on the lip
	var swing: Array[Vector3] = []
	var back := space.affine_inverse()
	for i in 11:
		swing.append(back * skel.get_bone_global_pose(tail_bones[i]).origin - tail_still[i])
	swing.append(back * (skel.get_bone_global_pose(tail_bones[10]) * Vector3(0, 0.70, 0)) - tail_still[11])
	var p: Array[Vector3] = []
	for i in 12:
		p.append(_tail_point(tail_zero + tail_len[i] - tail_slide * (tail_len[11] + 0.9)))
	var span := []
	for i in 11:
		span.append(p[i].distance_to(p[i + 1]))
	var wig := 0.0
	if t >= 0.0:                          # a wiggle before it goes in and after it came out
		wig = sin(t * 0.75) * 0.35 * smoothstep(TAIL_FROM - 10.0, TAIL_FROM - 2.0, t) * (1.0 - smoothstep(TAIL_FROM + 4.0, TAIL_FROM + 14.0, t))
		wig += sin(t * 0.6) * 0.4 * smoothstep(TAIL_BACK + 12.0, TAIL_BACK + 18.0, t) * (1.0 - smoothstep(TAIL_BACK + 24.0, TAIL_BACK + 46.0, t))
	if tail_slide < 0.5:
		for i in range(TAIL_LIP + 1, 12):
			var free := smoothstep(TAIL_LIP, 9.0, i)
			var q := p[i] + (swing[i] - swing[TAIL_LIP]) * free * tail_loose + Vector3(0, 0, -wig * 0.12 * (i - TAIL_LIP))
			q.x = minf(q.x, maxf(_tail_side(q), p[i].x))
			p[i] = p[i - 1] + (q - p[i - 1]).normalized() * span[i - 1]
			p[i].x = minf(p[i].x, maxf(_tail_side(p[i]), _tail_point(tail_zero + tail_len[i]).x)) if tail_slide < 0.01 else p[i].x
	# every bone along its piece; the roll is carried from joint to joint
	var turn := Quaternion.IDENTITY
	var parent := pack_pose
	for i in 11:
		var way := (p[i + 1] - p[i]).normalized() if p[i].distance_to(p[i + 1]) > 0.01 else turn * tail_rest[i].basis.y.normalized()
		turn = (Quaternion((turn * tail_rest[i].basis.y).normalized(), way) * turn).normalized()
		var roll := Quaternion(way, TAIL_TWIST * smoothstep(TAIL_LIP, 10.0, i))
		var pose := space * Transform3D(Basis(roll * turn) * tail_rest[i].basis.orthonormalized(), p[i])
		var own := parent.affine_inverse() * pose
		skel.set_bone_pose_position(tail_bones[i], own.origin)
		skel.set_bone_pose_rotation(tail_bones[i], own.basis.get_rotation_quaternion())
		parent = pose
	skel.set_bone_pose_scale(tail_bones[0], Vector3.ONE * (0.01 if tail_slide >= 0.999 else 1.0))      # all in the bag: gone

func _pushed(name: String, f: float) -> float:
	var t: Array = flap_push.get(name, [])
	return float(t[clampi(roundi(f / 2.0), 0, t.size() - 1)]) if not t.is_empty() and f >= 0.0 else 0.0

func _pose_friday() -> void:
	if friday == null:
		return
	if clip == "Idle":
		friday_f = hero_ap.current_animation_position * 60.0
	elif friday_f >= 0.0:                 # Nigel moves on: she ducks at once
		friday_f = maxf(friday_f + 1.0, PEEK_OUT - 2.0) if friday_f > PEEK_IN else -1.0
	if friday_f > PEEK_GONE + 2.0 and clip != "Idle":
		friday_f = -1.0
	friday.visible = friday_f >= PEEK_IN + 2.0 and friday_f <= PEEK_GONE
	var hold := _update_tail()             # she turns round inside, the tail slides out: the pack stays a little open
	# the opening is always there (user 2026-12-22), nothing opens or closes; the flap lies ajar and goes up only as far as her head pushes it
	var want := FLAP_AJAR
	if hold and tail_turn > 14 and tail_turn < 54:
		want += 0.05 * absf(sin(tail_turn * 0.16))   # something moves in there
	if friday.visible:
		want = maxf(want, _pushed("Peek", friday_f))
	elif fly_mode == "out":
		want = maxf(want, _pushed("Out", minf(fly_t - OUT_WAIT, 56.0)) if fly_t < OUT_WAIT + OUT_REL + 10.0 else 0.0)
	elif fly_mode == "back":
		want = maxf(want, _pushed("In", fly_t - FLIGHT + IN_PRE) if fly_t > FLIGHT - 14.0 else 0.0)
	for e in flap_parts:
		if str(e[0].name).to_lower().contains("flap"):
			e[2] = move_toward(e[2], want, 0.05)
			e[0].set_blend_shape_value(e[1], e[2])
		else:
			e[0].set_blend_shape_value(e[1], 1.0)
	if friday.visible:
		if friday_ap.current_animation != "Peek":
			friday_ap.play("Peek", 0.0, 0.0)
		friday_ap.seek(friday_f / 60.0, true)

func _pose_leap() -> void:
	# Keep the stride at both contacts. Drive the front knee first, fold
	# the heel under it, then reach for the floor. Keep the arms closer
	# to the line of travel than the wide balancing pose in the study.
	var t := jump_frame
	var lift := smoothstep(TAKEOFF, 19.0, t) * (1.0 - smoothstep(24.0, 34.0, t))
	var tuck := smoothstep(15.0, 23.0, t) * (1.0 - smoothstep(25.0, 34.0, t))
	var lead := ".L" if clip == "LeapL" else ".R"
	for side in [".L", ".R"]:
		var front: bool = side == lead
		var thigh := skel.find_bone("Thigh" + side)
		var shin := skel.find_bone("Shin" + side)
		var boot := skel.find_bone("Boot" + side)
		var knee := -0.12 * lift if front else -0.37 * tuck
		var fold := 0.52 * tuck if front else 0.48 * tuck
		_pitch_limb(thigh, knee)
		_pitch_limb(shin, fold)
		_pitch_limb(boot, -0.65 * (knee + fold))
		var arm := skel.find_bone("Upper arm" + side)
		var q := skel.get_bone_pose_rotation(arm)
		var rest := skel.get_bone_rest(arm).basis.get_rotation_quaternion()
		skel.set_bone_pose_rotation(arm, q.slerp(rest, 0.32 * tuck))
	_pitch_limb(skel.find_bone("Body"), 0.12 * lift)
	_pitch_limb(skel.find_bone("Head"), -0.10 * lift)

func _pitch_limb(b: int, angle: float) -> void:
	var parent := skel.get_bone_global_pose(skel.get_bone_parent(b)).basis.get_rotation_quaternion()
	var delta := Quaternion(parent.inverse() * Vector3.RIGHT, angle)
	skel.set_bone_pose_rotation(b, (delta * skel.get_bone_pose_rotation(b)).normalized())

func _pose_hero() -> void:
	hero_ap.advance(1.0 / 60.0)
	if clip in ["LeapL", "LeapR"]: _pose_leap()
	if sprint > 0.01 and clip == "Run": _pose_sprint(smoothstep(0.0, 1.0, sprint))
	if cut != "" and clip != cut:
		_overlay(1.0 - smoothstep(CUTS[cut]["down"] + 1.0, CUTS[cut]["end"], cut_f))
	_over_legs()
	_pose_friday()
	_update_flyer()
	if ease_i < ease_n:
		ease_i += 1
		var w := smoothstep(0.0, 1.0, float(ease_i) / ease_n)
		for b in skel.get_bone_count():
			if ease_upper and (skel.get_bone_name(b) == "Hips" or skel.get_bone_name(b).left(5) in ["Thigh", "Shin.", "Boot."]):
				continue
			skel.set_bone_pose_position(b, ease_from[b][0].lerp(skel.get_bone_pose_position(b), w))
			skel.set_bone_pose_rotation(b, ease_from[b][1].slerp(skel.get_bone_pose_rotation(b), w))

func _place_hero(dt: float = 1.0) -> void:
	# drawn between the last two logic passes, so the picture is smooth at any frame rate
	if hero:
		var p := _drawn_pos()
		hero.position = Vector3(p.x - ORIGIN.x, p.z + FLOOR, p.y - ORIGIN.y)
		# A turn and a cut on the same pass must point where the strike lands.
		if combat_motion and _swinging():
			hero.rotation.y = facing
		else:
			hero.rotation.y = lerp_angle(hero.rotation.y, facing, clampf(dt * (45.0 if combat_motion else 18.0), 0.0, 1.0))
		_place_flyer()
		shade.step(self, p, dt)

# Nigel runs 1.5 units per pass here and 2 in the original, but a jump lasts as long as there: every wide jump was a quarter shorter (user 2026-12-24: the chest across the gap in room 182 could not be reached).
# So a jump that leads over a gap goes as fast as it must to reach the other side, at most as fast as in the original; all other jumps stay as they are.
const SPEED_OF_OLD := 2.05
const GAP_SPEED := 2.6             # over a gap of up to three cells he reaches the other side from anywhere on the rock, also from standing (201: a rock one cell deep, user 2026-12-25 'ein bisschen zu weit'); wider gaps only as in the original, so no riddle can be jumped over
const GAP_NARROW := 36.0                  # units of his way without ground: three cells less his own width
var gap_pace := 1.0
func load_free() -> bool:              # shop.gd: nothing in his hands
	return get("load_act") == null or get("load_act") == ""

func _air_passes(h: float) -> int:     # until he is down again at h above the take-off
	var z := 0.0
	for up in JUMP_UP: z += up
	var n := JUMP_UP.size()
	for k in 40:
		if z <= h: break
		z -= FALL_DOWN[mini(k, FALL_DOWN.size() - 1)]
		n += 1
	return n

func _over_gap(d: Vector2) -> float:
	var u := d.normalized()
	var gap := false
	var low := 1e9
	var first := 0
	for s in range(4, 66):
		var g = _ground_at(pos.x + u.x * s, pos.y + u.y * s, pos.z + 27.9, true)
		if g == null: return 1.0
		if g < pos.z - 17.0 and (not gap or g < low + 20.0 or g < pos.z - 48.0):
			if not gap: first = s
			gap = true
			low = minf(low, g)
		elif gap:                            # the other side may lie lower than he, as long as it stands out of the gap (229: from the crate over the edge of the highest platform down to the chests, 32 lower: no help, a quarter too short, user 2027-01-01)
			var need: float = (s + 2.5) / float(_air_passes(g - pos.z))
			return maxf(1.0, need / SPEED) if need <= (GAP_SPEED if s - first <= GAP_NARROW else 2.2 if g < pos.z - 17.0 else SPEED_OF_OLD) else 1.0      # 2.2: there he need not stand on the last unit of the crate; without the crate over the edge it stays too far
	return 1.0

func _drawn_pos() -> Vector3:
	return prev_pos.lerp(pos, Engine.get_physics_interpolation_fraction())

func _hero_point() -> Vector3:
	var p := _drawn_pos()
	return Vector3(p.x - ORIGIN.x, FLOOR + 20.0 + cam_z, p.y - ORIGIN.y) / CELL

# ---- sword arc: the approved 'Wide arc' of the Blender study (slash05, user 2026-12-17), exported with its shape keys -----
const ARC_SHADER := """
shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never, shadows_disabled;
uniform vec3 col;
uniform float strength;
uniform float opacity;
uniform bool wash;
uniform vec3 rim_color;
uniform vec3 edge_color;
uniform vec3 echo_color;
uniform float spread = 0.0;
uniform float sweep_frame = 0.0;
uniform int element = 0; // 0 steel, 1 fire, 2 ice, 3 thunder, 4 Gaia
uniform bool charged = false;
""" + preload("res://fire.gd").NOISE + preload("res://fire.gd").FIRE_COLOR + """
void vertex() {
	// In the local Slash pose the tip swings from +70 to -142 degrees.
	// Open up the part already swept, keeping the live blade and hilt in place.
	if (sweep_frame > 4.5) {
		vec2 p = VERTEX.xz;
		float r = max(length(p), 0.001);
		float angle = atan(p.x, p.y);
		float front = clamp((7.0 - sweep_frame) * 0.52, -2.35, 1.24);
		float past = smoothstep(0.0, 1.25, angle - front);
		float tail = smoothstep(0.0, 1.22, angle);
		float open = past * smoothstep(5.0, 13.0, r);
		angle += 0.54 * tail * open;
		r += open * (4.8 + 1.8 * tail);
		VERTEX.xz = vec2(sin(angle), cos(angle)) * r;
		VERTEX.y -= 3.05 * open;
	}
	if (wash) {
		float inner = smoothstep(0.28, 1.0, UV.y) * smoothstep(0.0, 0.45, UV.x);
		VERTEX.xz *= 1.0 - 0.44 * spread * inner * (1.0 - smoothstep(0.86, 1.0, UV.x));
	}
}
float slash_echo(float x, float y, float at, float width) {
	float t = clamp((y - 0.04) / 0.72, 0.0, 1.0);
	float arc = at - 0.08 * t + 0.013 * sin(t * 3.14159);
	float d = abs(x - arc);
	float aa = max(fwidth(d), 0.0001);
	float taper = 4.0 * t * (1.0 - t);
	return (1.0 - smoothstep(0.0, width * taper + aa, d)) * smoothstep(0.0, 0.32, taper);
}
// Lightning is tied to the pose clock, so a paused swing holds its pattern.
float hash1(float n) { return fract(sin(n * 71.53 + 3.64) * 1743.25); }
float bolt(float x, float y, float seed, float height, float amp) {
	float k = floor(x);
	float h = mix(hash1(k + seed), hash1(k + 1.0 + seed), fract(x));
	float d = abs(y - height - amp * (h - 0.5));
	return 1.0 - smoothstep(0.009, 0.024 + 0.6 * fwidth(d), d);
}
// Two nearest crystal centres give the facets and a thin crack at their boundary.
vec2 frost(vec2 p) {
	p.x += p.y * 0.39;
	vec2 cell = floor(p);
	vec2 uv = fract(p);
	float first = 8.0, second = 8.0, shine = 0.0;
	for (int i = -1; i <= 1; i++) {
		for (int j = -1; j <= 1; j++) {
			vec2 off = vec2(float(i), float(j));
			float seed = dot(cell + off, vec2(1.0, 37.0));
			vec2 d = off + 0.12 + 0.76 * vec2(hash1(seed), hash1(seed + 83.0)) - uv;
			float l = dot(d, d);
			if (l < first) {
				second = first;
				first = l;
				shine = clamp(hash1(seed + 147.0) + d.y * 0.46, 0.0, 1.0);
			} else {
				second = min(second, l);
			}
		}
	}
	float crack = second - first;
	return vec2(shine, 1.0 - smoothstep(0.0, 0.05 + 0.75 * fwidth(crack), crack));
}
void fragment() {
	ALBEDO = col * strength;
	ALPHA = opacity;
	float y = 1.0 - UV.y;
	if (wash) {
		// Grow the bright part inward from the tip. Both ends taper along the baked sweep.
		float x = UV.x;
		float taper = smoothstep(0.0, 0.30, x) * (1.0 - smoothstep(0.82, 1.0, x));
		float rim = smoothstep(0.97 - 0.47 * taper, 1.0 - 0.24 * taper, y);
		float light = smoothstep(0.99 - 0.23 * taper, 1.0 - 0.09 * taper, y);
		ALBEDO = mix(col, rim_color, rim);
		ALBEDO = mix(ALBEDO, edge_color, light);
		ALPHA = (0.64 * smoothstep(0.24, 0.82, y) + 0.35 * rim) * smoothstep(0.0, 0.16, x);
		// Brief blade impressions inside the arc, from the heel towards the rim.
		float echo = max(slash_echo(x, y, 0.43, 0.019), slash_echo(x, y, 0.62, 0.021));
		echo = max(echo, slash_echo(x, y, 0.81, 0.023));
		ALBEDO = mix(ALBEDO, echo_color, spread * echo);
		ALPHA = max(ALPHA, spread * (0.25 * taper * smoothstep(0.0, 0.22, y) + 0.75 * echo));
		float power = charged ? 1.0 : 0.0;
		float band = taper * spread * smoothstep(0.02, 0.27, y);
		if (element == 2) {
			vec2 ice = frost(vec2(x * 22.0, y * 2.6));
			float ice_weight = band * (0.44 + 0.54 * power);
			vec3 tint = mix(vec3(0.025, 0.28, 0.77), vec3(0.84, 1.86, 2.35), ice.x);
			ALBEDO = mix(ALBEDO, tint + vec3(1.0, 1.45, 1.6) * ice.y, ice_weight * (1.0 - light) * (1.0 - 0.75 * echo));
			ALPHA = max(ALPHA, ice_weight * (0.52 + 0.38 * ice.x + 0.18 * ice.y));
		} else if (element == 3) {
			float seed = floor(sweep_frame * 0.5);
			float spark = bolt(x * 41.0, y, seed, 0.71, 0.39);
			spark = max(spark, bolt(x * 32.0, y, seed + 19.0, 0.45, 0.62) * (0.33 + 0.67 * power));
			if (charged) {
				float fork = bolt(x * 58.0, y, seed + 75.0, 0.57, 0.75);
				spark = max(spark, 0.80 * fork);
			}
			spark *= band;
			ALBEDO += vec3(2.4, 2.55, 3.4) * spark;
			ALPHA = max(ALPHA * (0.86 + 0.14 * power), spark);
		} else if (element == 4) {
			ALPHA *= 0.78 + 0.22 * power;
			ALBEDO += vec3(0.15, 0.77, 0.27) * power * band;
		} else if (element == 1 && charged) {
			// Flame tongues curl in from the rim on the same surface as the blade impressions.
			vec2 uv = vec2(22.0 * x + 2.8 * y - 0.21 * sweep_frame, 3.2 * y + 0.18 * sweep_frame);
			float curl = noise(uv * 0.63);
			float heat = fbm(uv + vec2(1.7 * curl, -curl)) + 0.24 * (curl - 0.5);
			float h = 0.87 * y + 1.65 * (heat - 0.42);
			float flame = band * smoothstep(0.08, 0.44, h);
			ALBEDO = mix(ALBEDO, fire(h) * 1.38, flame * (1.0 - light) * (1.0 - 0.83 * echo));
			ALPHA = max(ALPHA, 0.91 * flame);
		}
	}
}
"""

func _setup_arc(base: String) -> void:
	if hero == null or not hero_ap or not hero_ap.has_animation("Slash"):
		return
	var n := _load_glb(base.path_join("game/near/nigel_study/charm01/SlashArc.glb"))
	if n == null:
		return
	hero.add_child(n)
	arc_root = n
	var a := hero_ap.get_animation("Slash")
	for track in a.get_track_count():
		if a.track_get_path(track).get_concatenated_subnames() != "Hips": continue
		if a.track_get_type(track) == Animation.TYPE_POSITION_3D: arc_position = track
		if a.track_get_type(track) == Animation.TYPE_ROTATION_3D: arc_rotation = track
	var sh := Shader.new()
	sh.code = ARC_SHADER
	for node in n.find_children("* stroke*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		var j := int(mi.name.right(1))
		var m := ShaderMaterial.new()
		m.shader = sh
		m.set_shader_parameter("wash", j == 4)
		mi.material_override = m
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visible = false
		arc.append(mi)

func _tint_arc(mi: MeshInstance3D) -> void:
	preload("res://wardrobe.gd").tint_stroke(mi, "", false)

func _align_arc() -> void:
	# The trail mesh was baked in the standing cut. The airborne upper
	# body and sword inherit a different hip transform from the jump.
	if not is_instance_valid(arc_root) or cut != "Slash" or cut_f > CUTS[cut].arc.y: return
	arc_root.transform = Transform3D.IDENTITY
	if clip == cut or arc_position < 0 or arc_rotation < 0: return
	var hip := skel.find_bone("Hips")
	var a := hero_ap.get_animation(cut)
	var time := cut_f / 60.0
	var authored := Transform3D(Basis(a.rotation_track_interpolate(arc_rotation, time)), a.position_track_interpolate(arc_position, time))
	var parent := hero.global_transform.affine_inverse() * skel.global_transform
	if skel.get_bone_parent(hip) >= 0:
		parent *= skel.get_bone_global_pose(skel.get_bone_parent(hip))
	arc_root.transform = parent * skel.get_bone_pose(hip) * authored.affine_inverse() * parent.affine_inverse()

func _update_arc() -> void:
	_align_arc()
	# shape key t is fully on at pass t of its clip, linear between neighbours; every cut has its own five strokes
	for mi in arc:
		var on: bool = cut != "" and str(mi.name).begins_with(CUTS[cut]["stroke"])
		if on:
			on = cut_f > CUTS[cut]["arc"].x and cut_f < CUTS[cut]["arc"].y and clank_f < 0
		mi.visible = on
		if not on:
			continue
		_tint_arc(mi)
		preload("res://wardrobe.gd").pose_stroke(mi, cut_f)

# ---- Massan's people: original places and directions (RoomSpriteData $01B932), simple stand-in walking -------------
# behaviour 0 = stands, 1 / 121 = strolls near its place, 46 = the spear guard walking up and down before the south exit.
# Behaviour 4 walks until blocked and then turns at random. Animals use a separate random stream.
func _setup_npcs(base: String, cells_path: String) -> void:
	if not FileAccess.file_exists(cells_path) or OS.get_environment("LANDSTALKER_GODOT_EMPTY") != "":   # test aid EMPTY=1: nobody walks through the picture
		return
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(cells_path))
	var rng := RandomNumberGenerator.new()
	rng.seed = 592
	var animals := RandomNumberGenerator.new()
	animals.seed = 59214
	for e in data.get("entities", []):
		var kind := ""
		if int(e.type) == 2:
			kind = "guard" if int(e.behaviour) == 46 else "villager"
		elif int(e.type) == 71:
			kind = "woman"
		elif int(e.type) == 47:
			kind = "child"
		elif int(e.type) == 14:
			kind = "dog"
		elif int(e.type) == 15:
			kind = "chicken"
		elif int(e.type) == 16:
			kind = "priest"
		elif int(e.type) == 122:
			kind = "pockets"
		if kind == "":
			continue
		var animal := kind in ["dog", "chicken"]
		var stream := animals if animal else rng
		var n := _model(base, {"file": NPC_MODELS[kind]})
		if n == null:
			continue
		world.add_child(n)
		var ap := _find_player(n)
		if ap:
			for c in ap.get_animation_list():
				ap.get_animation(c).loop_mode = Animation.LOOP_LINEAR
			ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_PHYSICS
			if ap.has_animation("Stand"):
				ap.play("Stand")
				ap.seek(stream.randf() * ap.get_animation("Stand").length, true)
		var p := Vector3(float(e.x) * 16.0 + 8.0 + (8.0 if e.half_x else 0.0), float(e.y) * 16.0 + 8.0 + (8.0 if e.half_y else 0.0), 0.0)
		var g = _cell_top(p.x, p.y)
		p.z = g if g != null else float(e.z) * 16.0
		var face: float = [PI, PI / 2, 0.0, -PI / 2][int(e.orient)]   # NE (-y), SE (+x), SW (+y), NW (-x)
		var mode := "stand"
		if kind == "guard":
			mode = "patrol"
		elif animal and int(e.behaviour) == 4:
			mode = "roam"
		elif int(e.behaviour) in [1, 121]:
			mode = "stroll"
		var d := {"node": n, "ap": ap, "pos": p, "prev": p, "home": p, "face": face, "mode": mode, "clip": "Stand", "talk": int(e.dialogue), "talking": false,
			"speed": 0.45 + 0.25 * float(e.speed), "target": p, "wait": stream.randi_range(30, 180), "rng": stream, "height": 32.0, "kind": kind}
		if kind == "child":
			d.height = 21.0
		if animal:
			d.height = 16.0 if kind == "dog" else 12.0
			d.stride = 12.8 if kind == "dog" else 9.6
			d.speed = 0.4 * float(e.speed)
			d.direction = int(e.orient)
			d.wait = 96 if kind == "dog" else 72
		if mode == "patrol":
			d.ends = [Vector2(p.x - 32.0, p.y), Vector2(p.x + 80.0, p.y)]   # up and down the path before the exit gap (cells 20..23)
			d.leg = 1
		npcs.append(d)
		_place_npc(d, 1.0)
	print("massan: %d villagers and animals" % npcs.size())

func _cell_top(x: float, y: float):
	var c = cells.get(Vector2i(floori(x / 16.0), floori(y / 16.0)))
	return null if c == null or c[1] else c[0]

func _npc_free(d: Dictionary, x: float, y: float) -> bool:
	# a person keeps to walkable cells of its own height and does not walk into Nigel or another person
	for o in [Vector2(-HALF, -HALF), Vector2(HALF, -HALF), Vector2(-HALF, HALF), Vector2(HALF, HALF)]:
		var t = _cell_top(x + o.x, y + o.y)
		if t == null or absf(t - d.pos.z) > 0.01:
			return false
	if absf(x - pos.x) < 15.0 and absf(y - pos.y) < 15.0 and pos.z < d.pos.z + d.height:
		return false
	return _npc_at(x, y, d.pos.z, d) == null

func _passes(_d: Dictionary) -> bool: return false      # training.gd
func _npc_at(x: float, y: float, z: float, me: Dictionary):
	for d in npcs:
		if me.is_empty() and _passes(d): continue
		if d != me and absf(x - d.pos.x) < 15.0 and absf(y - d.pos.y) < 15.0 and z < d.pos.z + d.height and z + me.get("height", 32.0) > d.pos.z:
			return d
	return null

func _roam_animal(d: Dictionary) -> bool:
	if d.wait > 0:
		d.wait -= 1
		return false
	var dirs := [Vector2.UP, Vector2.RIGHT, Vector2.DOWN, Vector2.LEFT]
	var st: Vector2 = dirs[d.direction] * d.speed
	if _npc_free(d, d.pos.x + st.x, d.pos.y + st.y):
		d.pos += Vector3(st.x, st.y, 0)
		d.face = atan2(st.x, st.y)
		return true
	var choices: Array[int] = []
	for i in dirs.size():
		var step: Vector2 = dirs[i] * d.speed
		if _npc_free(d, d.pos.x + step.x, d.pos.y + step.y):
			choices.append(i)
	var rng: RandomNumberGenerator = d.rng
	if not choices.is_empty():
		d.direction = choices[rng.randi_range(0, choices.size()-1)]
		var next_dir: Vector2 = dirs[d.direction]
		d.face = atan2(next_dir.x, next_dir.y)
	d.wait = rng.randi_range(78, 162)
	return false

func _update_npcs() -> void:
	for d in npcs:
		_update_person(d)

func _update_person(d: Dictionary) -> void:      # route.gd uses it for the people of the other rooms
	if true:
		d.prev = d.pos
		var moving := false
		if d.talking:
			if d.ap and d.clip != "Stand":
				d.ap.speed_scale = 1.0
				d.ap.play("Stand", 0.2)
				d.clip = "Stand"
			return
		if d.mode == "roam":
			moving = _roam_animal(d)
		elif d.mode == "patrol":
			var goal: Vector2 = d.ends[d.leg]
			var to := goal - Vector2(d.pos.x, d.pos.y)
			if d.wait > 0:
				d.wait -= 1
			elif to.length() < 1.0:
				d.leg = 1 - d.leg
				d.wait = 50
			else:
				var st := to.normalized() * minf(d.speed, to.length())
				if _npc_free(d, d.pos.x + st.x, d.pos.y + st.y):
					d.pos += Vector3(st.x, st.y, 0)
					d.face = atan2(st.x, st.y)
					moving = true
		elif d.mode == "stroll":
			var to := Vector2(d.target.x - d.pos.x, d.target.y - d.pos.y)
			if d.wait > 0:
				d.wait -= 1
			elif to.length() < 1.0:
				var r: RandomNumberGenerator = d.rng
				var k: int = d.get("range", 2)      # cells round its place (own worlds: 'Walk range' as in the classic room editor)
				d.target = d.home + Vector3(r.randi_range(-k, k) * 16.0, r.randi_range(-k, k) * 16.0, 0)
				d.wait = r.randi_range(60, 240)
			else:
				var st := to.normalized() * minf(d.speed, to.length())
				if _npc_free(d, d.pos.x + st.x, d.pos.y + st.y):
					d.pos += Vector3(st.x, st.y, 0)
					d.face = atan2(st.x, st.y)
					moving = true
				else:
					d.target = d.pos
					d.wait = 40
		var want := "Walk" if moving else "Stand"
		if d.ap and want != d.clip and d.ap.has_animation(want):
			var animal: bool = d.mode == "roam"
			d.ap.speed_scale = 1.0
			if moving and animal:
				d.ap.speed_scale = d.speed * 60.0 * d.ap.get_animation(want).length / d.stride
			d.ap.play(want, 0.09 if animal else 0.2)
			d.clip = want

func _place_npc(d: Dictionary, dt: float) -> void:
	_place_person(d, dt)

# Many stand in the last cell before a wall, 8 units from it; the wide ones (dresses, bears) reached into it (user 2026-12-24: 'Charaktere teils in der Wand').  Drawn a little away from it, their place stays.
const ROOMY := 12.0
func _off_wall(p: Vector3, r := ROOMY) -> Vector2:
	var here = _cell_top(p.x, p.y)
	if here == null: return Vector2.ZERO
	var out := Vector2.ZERO
	for i in 2:
		var gap := [0.0, 0.0]
		for s in 2:
			var step: float = r if s else -r
			var t = _cell_top(p.x + (step if i == 0 else 0.0), p.y + (step if i == 1 else 0.0))
			if t == null or t > here + 20.0:
				var c: float = p.x if i == 0 else p.y
				gap[s] = r - ((floorf(c / 16.0) + 1.0) * 16.0 - c if s else c - floorf(c / 16.0) * 16.0)
		if gap[0] > 0.0 and gap[1] <= 0.0: out[i] = gap[0]
		elif gap[1] > 0.0 and gap[0] <= 0.0: out[i] = -gap[1]
	return out

func _place_person(d: Dictionary, dt: float) -> void:
	var p: Vector3 = d.prev.lerp(d.pos, Engine.get_physics_interpolation_fraction())
	if not d.get("lie", false):
		var o := _off_wall(p, ROOMY if d.get("height", 32.0) > 20.0 else 9.0)
		p += Vector3(o.x, o.y, 0)
	d.node.position = Vector3(p.x - ORIGIN.x, p.z + FLOOR, p.y - ORIGIN.y)
	d.node.rotation.y = lerp_angle(d.node.rotation.y, d.face, clampf(dt * 8.0, 0.0, 1.0))

# ---- talking: the people's first-visit lines in English (JP tone), a modern see-through box in the original purple -----
func _setup_talk() -> void:
	var lang: String = preload("res://where.gd").lang()
	var tone = JSON.parse_string(FileAccess.get_file_as_string(lang.path_join("en_tone.json")))
	if tone is Dictionary:
		texts = tone.get("strings", {})
	var nm = JSON.parse_string(FileAccess.get_file_as_string(lang.path_join("names.json")))
	if nm is Dictionary:
		names = nm
	var cl := CanvasLayer.new()
	cl.layer = 2
	add_child(cl)
	talk_box = PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = BOX_COLOUR
	sb.border_color = Color(0.62, 0.54, 0.86, 0.85)
	sb.set_border_width_all(3)
	sb.set_corner_radius_all(14)
	sb.set_content_margin_all(22)
	sb.shadow_color = Color(0, 0, 0, 0.35)
	sb.shadow_size = 8
	talk_box.add_theme_stylebox_override("panel", sb)
	talk_label = Label.new()
	talk_label.add_theme_font_size_override("font_size", 34)
	talk_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	talk_label.add_theme_color_override("font_color", TEXT_COLOUR)
	talk_label.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.6))
	talk_label.add_theme_constant_override("shadow_offset_x", 2)
	talk_label.add_theme_constant_override("shadow_offset_y", 2)
	talk_label.add_theme_constant_override("line_spacing", 6)
	talk_label.size_flags_vertical = Control.SIZE_FILL      # every text begins at the same height, whether it has one line or three
	talk_label.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	talk_label.visible_characters_behavior = TextServer.VC_CHARS_AFTER_SHAPING      # the lines are broken once, for the whole text: no word jumps into the next line while it is written
	talk_box.add_child(talk_label)
	talk_marks = Control.new()            # arrow and Yes / No stand for themselves: as a part of the text the blinking arrow broke the last line anew with every blink (user 2027-01-01)
	talk_marks.mouse_filter = Control.MOUSE_FILTER_IGNORE
	talk_marks.draw.connect(_draw_marks)
	talk_box.add_child(talk_marks)
	talk_box.visible = false
	cl.add_child(talk_box)

# who speaks, as the original writes it before every line of its scenes (user 2026-12-24: something was missing in the talk about the bird); people he talks to himself stand before him and need no name
const SPEAK := {"nigel": ["0530", "07E3", "07E5", "07EC", "07EF", "07F2", "07F4", "07F6", "07F7", "07F9", "07FA", "07FC", "07FD", "07FE", "07FF", "0802", "0804"],
	"friday": ["07E4", "07E9", "07EA", "07EB", "07EE", "07F1", "07F3", "07F5", "07F8", "07FB", "0800", "0801", "0803", "052D", "0531", "0534"],
	"kayla": ["07E6", "07ED", "07F0"], "Fara": ["052E", "052F"], "wally": ["07E7"], "ink": ["07E8"], "Owner": ["07DF", "07E1", "07E2"]}
func _speaker(id: String) -> String:
	if id.begins_with("FRI_"): return (names["friday"].get("en", "Friday") if names.has("friday") else "Friday") + ": "      # lines of our own
	for who in SPEAK:
		if id in SPEAK[who]:
			return (names[who].get("en", who) if names.has(who) else who) + ": "
	return ""

func _message(id: String) -> String:
	var t: String = texts.get(id, {}).get("t", "(" + id + ")")
	var re := RegEx.new()
	re.compile("\\{=([a-z_]+)(:[a-z]+)?\\}")
	for m in re.search_all(t):
		var key := m.get_string(1)
		t = t.replace(m.get_string(), names.get(key, {}).get("en", key.capitalize()))
	# the original breaks lines for its 3 x ~24 character box; the wide box wraps the text itself (user 2026-12-21)
	t = t.replace("{SoftNewLine}", " ").replace("{NewLine}", " ").replace("{BreakSpace}", " ")
	re.compile("\\{[^}]*\\}")
	t = re.sub(t, "", true)
	while t.contains("  "):
		t = t.replace("  ", " ")
	return _speaker(id) + t.strip_edges()

func _try_talk() -> void:
	# the person standing right in front of Nigel (one cell ahead) turns to him and speaks
	var front := Vector2(pos.x, pos.y) + Vector2(sin(facing), cos(facing)) * 18.0
	for d in npcs:
		if talk_table.has(d.talk) and absf(d.pos.x - front.x) < 14.0 and absf(d.pos.y - front.y) < 14.0 and absf(d.pos.z - pos.z) < 24.0:
			talk_npc = d
			d.talking = true
			if not d.get("lie", false): d.face = atan2(pos.x - d.pos.x, pos.y - d.pos.y)      # who lies in bed stays as he lies (user 2026-12-30: they turned to him, bed or not)
			if d.mode == "roam":
				d.direction = posmod(roundi(2.0 - d.face * 2.0 / PI), 4)
			facing = atan2(d.pos.x - pos.x, d.pos.y - pos.y)
			talk_entry = talk_table[d.talk]
			talk_queue = talk_entry.lines.duplicate()
			talk_asked = false
			_next_message()
			return

func _person_ahead() -> bool:
	var front := Vector2(pos.x, pos.y) + Vector2(sin(facing), cos(facing)) * 18.0
	for d in npcs:
		if talk_table.has(d.talk) and absf(d.pos.x - front.x) < 14.0 and absf(d.pos.y - front.y) < 14.0 and absf(d.pos.z - pos.z) < 24.0:
			return true
	return false

func _next_message() -> void:
	if talk_queue.is_empty():
		if talk_entry.has("yes") and not talk_asked:
			talk_asked = true
			talk_mode = "choice"
			talk_yes = true
			_draw_talk()
			return
		talk_mode = ""
		talk_box.visible = false
		if not talk_npc.is_empty():
			talk_npc.talking = false
			talk_npc.wait = 90
		talk_npc = {}
		return
	var id: String = talk_queue.pop_front()
	talk_text = _message(id)
	voice_from = _speaker(id).length()
	voice = Voices.of(_speaker(id), talk_npc)
	talk_shown = 0
	talk_mode = "type"
	talk_box.visible = true
	_draw_talk()

const Voices := preload("res://voices.gd")
var voice: Array = []                     # [sound of the original, pitch] of who speaks now
var voice_from := 0                       # his name in front is not spoken
var voice_out: AudioStreamPlayer
func _speak() -> void:
	if voice.is_empty() or talk_shown <= voice_from: return
	var s := Voices.sound(preload("res://where.gd").assets(), voice[0])
	if s == null:                          # sounds from before the voices (tools/game_sounds.py)
		_play({0x46: "talk_dog", 0x45: "talk_hen"}.get(voice[0], "talk"))
		return
	if voice_out == null:
		voice_out = AudioStreamPlayer.new()
		voice_out.volume_db = 6.0
		add_child(voice_out)
	voice_out.stream = s
	voice_out.pitch_scale = voice[1]
	voice_out.play()

func _update_talk(press: bool, mv: Vector2) -> void:
	if talk_mode == "type":
		if press:
			talk_shown = talk_text.length()
		else:
			talk_shown += 1                       # one character per pass
			var ch := talk_text.substr(talk_shown - 1, 1)
			if talk_shown % 2 == 0 and ch.strip_edges() != "":
				# the speaker's original blip on every 2nd character (SpriteIdToTalkSfx $0290CA: bears $48, dog $46, hen $45)
				_speak()
		if talk_shown >= talk_text.length():
			talk_mode = "wait"
	elif talk_mode == "wait":
		if press:
			_next_message()
			return
	elif talk_mode == "choice":
		if mv.x < -0.5 or Input.is_action_just_pressed("ui_left"):
			talk_yes = true
		elif mv.x > 0.5 or Input.is_action_just_pressed("ui_right"):
			talk_yes = false
		if press:
			talk_queue = (talk_entry.yes if talk_yes else talk_entry.no).duplicate()
			_next_message()
			return
	_draw_talk()

func _draw_talk() -> void:
	var vs := get_viewport().get_visible_rect().size
	var w := minf(vs.x - 80.0, 860.0)
	talk_box.size = Vector2(w, 0)
	talk_box.custom_minimum_size = Vector2(w, 170)
	talk_label.custom_minimum_size = Vector2(w - 44.0, 0)
	talk_box.position = Vector2((vs.x - w) / 2.0, vs.y - 205.0)
	_fill_talk()

func _fill_talk() -> void:
	var t := talk_text + ("\n " if talk_mode == "choice" else "")      # a line for the answers
	if talk_label.text != t: talk_label.text = t
	talk_label.visible_characters = talk_shown if talk_mode == "type" else -1
	talk_marks.queue_redraw()

func _draw_marks() -> void:
	var s := talk_marks.size
	var px := talk_label.get_theme_font_size("font_size")
	var u := px / 34.0
	var tri := func(c: Vector2, right: bool) -> void:
		var p := PackedVector2Array([Vector2(-7, -10), Vector2(9, 0), Vector2(-7, 10)] if right else [Vector2(-11, -7), Vector2(11, -7), Vector2(0, 8)])
		for k in 2: talk_marks.draw_colored_polygon(Transform2D(0.0, Vector2(u, u), 0.0, c + Vector2(2, 2) * u * (1 - k)) * p, Color(0, 0, 0, 0.6) if k == 0 else TEXT_COLOUR)
	if talk_mode == "wait" and (pass_no / 20) % 2 == 0: tri.call(Vector2(s.x - 8.0 * u, s.y + 6.0 * u), false)      # in the lower right corner, below the last line
	if talk_mode == "choice":
		var f := talk_label.get_theme_font("font")
		for k in 2:
			var at := Vector2((70.0 + 210.0 * k) * u, s.y - 8.0 * u)
			talk_marks.draw_string(f, at + Vector2(2, 2) * u, ["Yes", "No"][k], HORIZONTAL_ALIGNMENT_LEFT, -1, px, Color(0, 0, 0, 0.6))
			talk_marks.draw_string(f, at, ["Yes", "No"][k], HORIZONTAL_ALIGNMENT_LEFT, -1, px, TEXT_COLOUR)
			if (k == 0) == talk_yes: tri.call(at + Vector2(-26, -12) * u, true)

# ---- sky: a painted style-C sky (gradient, soft drifting clouds, sun glow), no image files (user 2026-12-21: skybox) ------
const SKY_SHADER := """
shader_type sky;
uniform vec3 top_col = vec3(0.16, 0.40, 0.88);
uniform vec3 horizon_col = vec3(0.62, 0.78, 0.96);
uniform vec3 haze_col = vec3(0.55, 0.68, 0.82);
uniform vec3 bounce_col = vec3(1.25, 0.95, 0.62);
uniform float cover = 0.48;
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
}
float fbm(vec2 p) {
	float v = 0.0, a = 0.5;
	for (int i = 0; i < 5; i++) { v += a * noise(p); p = p * 2.03 + vec2(1.7, 9.2); a *= 0.5; }
	return v;
}
void sky() {
	vec3 d = EYEDIR;
	float h = d.y;
	vec3 col = mix(horizon_col, top_col, pow(clamp(h, 0.0, 1.0), 0.38));
	if (h < 0.0) {
		col = mix(horizon_col, haze_col, clamp(-h * 3.0, 0.0, 1.0));   // a hazy distance below the plateau, not a ground colour
	}
	if (AT_CUBEMAP_PASS && h < 0.1) {
		col = mix(col, bounce_col, smoothstep(0.1, -0.35, h));        // only for the light: the sunny sand shines back from below, undersides (muzzles, chins, bellies) are warm and not cold blue
	}
	float s = max(dot(d, LIGHT0_DIRECTION), 0.0);
	col += LIGHT0_COLOR * (pow(s, 900.0) * 3.0 + pow(s, 10.0) * 0.18);
	if (h > 0.0 && !AT_CUBEMAP_PASS) {
		vec2 uv = d.xz / (h + 0.15) * 1.3 + vec2(TIME * 0.006, TIME * 0.002);
		float c = fbm(uv * 1.5);
		float m = smoothstep(1.0 - cover - 0.06, 1.0 - cover + 0.14, c) * smoothstep(0.0, 0.15, h);
		float shade = fbm(uv * 1.5 + vec2(0.12, 0.09) + LIGHT0_DIRECTION.xz * 0.06);
		vec3 cloud = mix(vec3(1.25, 1.21, 1.14), vec3(0.78, 0.81, 0.92), smoothstep(0.45, 0.8, shade));
		col = mix(col, cloud, m * 0.95);
	}
	COLOR = col;
}
"""

func _build_sky() -> void:
	for we in find_children("*", "WorldEnvironment", false, false):
		var env: Environment = (we as WorldEnvironment).environment
		var sh := Shader.new()
		sh.code = SKY_SHADER
		var m := ShaderMaterial.new()
		m.shader = sh
		env.sky.sky_material = m
		env.sky.process_mode = Sky.PROCESS_MODE_INCREMENTAL   # the clouds are left out of the lighting pass (AT_CUBEMAP_PASS): cheap on the Deck

# ---- sound: the room's music piece from the user's Mods folder, original effects -------------------------------------
func _music_piece() -> String:        # dungeon.gd: another place, another piece
	return MUSIC_PIECE

# the piece of music of a place: [stream, loudness], [] = none; also called beside the game (route.gd), so nothing of the scene is touched here
const Songs := preload("res://songs.gd")
static func _song(base: String, piece_no: String) -> Array:      # an own song of Mods/music comes first (songs.gd, page Mods of the menu), else the original piece
	var s := Songs.own(int(piece_no))
	return s if not s.is_empty() else Songs.original(base, int(piece_no))

func _songs_new() -> void:                  # another song was chosen in the menu
	songs_read.clear()
	if music != null: music.queue_free()
	music = null
	var song := _kept_song(preload("res://where.gd").assets(), _music_piece())
	if song.is_empty(): return
	music = AudioStreamPlayer.new()
	music.bus = "Music"
	music.stream = song[0]
	music.volume_db = song[1]
	add_child(music)
	music.play()

static var songs_read := {}                 # piece -> its song, read once (the last few)
func _kept_song(base: String, piece: String) -> Array:
	if not songs_read.has(piece):
		if songs_read.size() > 4: songs_read.erase(songs_read.keys()[0])
		songs_read[piece] = _song(base, piece)
	return songs_read[piece]

func _setup_audio(base: String) -> void:
	if music == null and not shot.has("file"):
		var song := _kept_song(base, _music_piece())
		if not song.is_empty():
			music = AudioStreamPlayer.new()
			music.bus = "Music"
			music.stream = song[0]
			music.volume_db = song[1]
			add_child(music)
			music.play()
	for name in ["sword", "land", "talk", "talk_dog", "talk_hen", "jump", "heal", "magic", "die", "clang"]:
		var w := base.path_join("sounds/%s.wav" % name)
		if FileAccess.file_exists(w):
			var pl := AudioStreamPlayer.new()
			pl.stream = _wav(w)
			pl.volume_db = 6.0 if name != "clang" else 1.0      # the captures are quiet (peak about -18 dB); clang as in training.gd
			add_child(pl)
			sfx[name] = pl

static var live_gaia := true             # menu, page Options, row Gaia Effect (place.gd, training.gd): true = the game goes on while the stones fall, false = all stands still, as in the original
static var drop_shadow := true           # menu, page Options, row Drop Shadow (place.gd, shade.gd)
var shade = preload("res://shade.gd").new()
static var jump_sound := true            # menu, page Options, row Jump Sound (place.gd): only his own, not that of others who leap
# The height of the camera follows the floor he last stood on, also while he is in the air: up a flight of stairs in quick jumps he touches each step for one pass only, and it came after him much too late (user 2026-12-27).
# A single jump still does not move it; the farther it is behind, the faster it goes; a deep fall takes it along.
var floor_z := 0.0
func _lift_camera(dt: float) -> void:
	if grounded: floor_z = pos.z
	elif absf(floor_z - pos.z) > 60.0 or pos.z < floor_z - 20.0: floor_z = pos.z
	var far := absf(floor_z - cam_z)
	cam_z = lerpf(cam_z, floor_z, clampf(dt * (4.0 + 5.0 * smoothstep(14.0, 48.0, far)), 0.0, 1.0))
# Seconds of quiet run-up in a sound of the original: left out, so what is heard falls together with what is seen (user 2026-12-28: 'Der Effekt sollte mit dem getroffen Soundeffekt synchron laufen'; measured: $67 is loud only after 50 ms)
const RUN_UP := {"foe_hit": 0.048, "clang": 0.010}
func _play(name: String) -> void:
	if sfx.has(name):
		sfx[name].play(RUN_UP.get(name, 0.0))

# ---- camera and input --------------------------------------------------------------------------------------------
var stir := 0.0                         # how much he stirs the flowers, dies away after he stops
func _process(dt: float) -> void:
	if hero:
		stir = maxf(stir - dt * 1.4, clampf(vel.length() / SPEED, 0.0, 1.0))
		Flow.walk(hero.global_position, stir)
	for d in npcs:
		_place_npc(d, dt)
	if testing:
		_place_hero(dt)
		_lift_camera(1.0 / 60.0)
		target = _hero_point() if OS.get_environment("LANDSTALKER_GODOT_SEQ") == "" or OS.get_environment("LANDSTALKER_GODOT_FOLLOW") != "" else target   # test aid FOLLOW=1: the camera goes along in a picture sequence
		_update_camera()
		return
	var rx := Pad.axis(JOY_AXIS_RIGHT_X)
	var ry := Pad.axis(JOY_AXIS_RIGHT_Y)
	var zt := _zoom()
	if abs(rx) > 0.15: yaw -= rx * 120.0 * cam_speed * dt
	if free_cam and abs(ry) > 0.15: pitch -= ry * 80.0 * cam_speed * dt
	if abs(zt) > 0.1:
		if free_cam: dist *= 1.0 - zt * 1.2 * dt
		else: _zoom_old(1.0 - zt * 1.2 * dt)
	if Input.is_key_pressed(KEY_Q): yaw += 90.0 * dt
	if Input.is_key_pressed(KEY_E): yaw -= 90.0 * dt
	_lift_camera(dt)
	_place_hero(dt)
	target = target.lerp(_hero_point(), clampf(dt * 10.0, 0.0, 1.0))
	_update_camera()

# The camera of the original (user 2026-12-29: 'in den genauen Winkel und die genaue Distanz des Originals .. ich darf sie dann nur drehen').
# Its projection is X = x - y, Y = (x + y) / 2 - z with the camera always on Nigel (FORMATS.md 'Screen projection'): no vanishing point, a cell of the floor is 32 x 16 lines,
# that is a look 30 degrees down with sqrt(2) lines to a unit, 224 lines high; his feet stand 8 lines above the middle.  Compared with the ROM's pictures of 592 and 149: every place
# of the floor lies on the same spot.  (Only upright things are 1.22 as high as drawn: the original presses them flat, no real camera does; 35.26 degrees would mend that and make the floor too steep.  Since 2027-01-01 flat.gd mends it in the picture: menu, Classic Heights.)
# Only the turn (yaw) and how far out (old_zoom, never nearer than the original; user 2026-12-29) can be changed, no hill, wall, enemy or scene moves it.
const OLD_PITCH := -30.0
const OLD_HIGH := 224.0 / (16.0 * 1.4142136)      # metres from the upper to the lower edge of the picture
const OLD_FEET := 8.0 / (16.0 * 1.4142136)
const OLD_BACK := 26.0                 # without a vanishing point this changes no size, only what is cut off before the lens
const OLD_FAR := 2.5                   # so many times as much to be seen at most
static var old_zoom := 1.0             # 1 = the original; stays as he left it from room to room
func _zoom_old(by: float) -> void: old_zoom = clampf(old_zoom * by, 1.0, OLD_FAR)
func _camera_of_old() -> void:
	var p := _drawn_pos()
	target = Vector3(p.x - ORIGIN.x, FLOOR + cam_z, p.y - ORIGIN.y) / CELL
	var b := Basis.from_euler(Vector3(deg_to_rad(OLD_PITCH), deg_to_rad(yaw), 0))
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = OLD_HIGH * old_zoom
	cam.transform = Transform3D(b, target + b * Vector3(0, -OLD_FEET * old_zoom, OLD_BACK + 8.6 * (old_zoom - 1.0)))      # back only as far as the lower edge needs it: the fog of the caves counts from the lens
	if dof: dof.dof_blur_far_enabled = false      # everything is equally sharp, as drawn
	_update_detail()

func _update_camera() -> void:
	if not free_cam:
		if dof == null:
			for we in find_children("*", "WorldEnvironment", false, false): dof = (we as WorldEnvironment).camera_attributes as CameraAttributesPractical
		_camera_of_old()
		return
	if cam.projection != Camera3D.PROJECTION_PERSPECTIVE:      # switched on in the menu
		cam.projection = Camera3D.PROJECTION_PERSPECTIVE
		if dof: dof.dof_blur_far_enabled = true
	pitch = clamp(pitch, -80.0, -8.0)
	dist = clamp(dist, 3.0, 40.0)
	# depth of field starts a little BEHIND Nigel at any zoom (user 2026-12-21: zoomed far out he sat in the blur;
	# main.gd's fixed 30 m start was made for the close viewer)
	if dof == null:
		for we in find_children("*", "WorldEnvironment", false, false):
			dof = (we as WorldEnvironment).camera_attributes as CameraAttributesPractical
	if dof:
		dof.dof_blur_far_distance = dist + 6.0 + dist * 0.4
		dof.dof_blur_far_transition = 10.0 + dist * 0.8
	var b := Basis.from_euler(Vector3(deg_to_rad(pitch), deg_to_rad(yaw), 0))
	cam.position = target + b * Vector3(0, 0, dist)
	cam.look_at(target, Vector3.UP)
	_update_detail()

func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventMouseButton:
		if ev.button_index == MOUSE_BUTTON_LEFT or ev.button_index == MOUSE_BUTTON_RIGHT:
			dragging = ev.pressed
		elif ev.button_index == MOUSE_BUTTON_WHEEL_UP and ev.pressed:
			if free_cam: dist *= 0.9
			else: _zoom_old(0.9)
		elif ev.button_index == MOUSE_BUTTON_WHEEL_DOWN and ev.pressed:
			if free_cam: dist *= 1.1
			else: _zoom_old(1.1)
	elif ev is InputEventMouseMotion and dragging:
		yaw -= ev.relative.x * 0.3
		if free_cam: pitch -= ev.relative.y * 0.3
	elif ev is InputEventJoypadButton and Pad.mine(ev) and ev.pressed:
		match ev.button_index:
			JOY_BUTTON_BACK: help.visible = not help.visible
			JOY_BUTTON_START: get_tree().quit()
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		match ev.keycode:
			KEY_H: help.visible = not help.visible
			KEY_ESCAPE: get_tree().quit()

func _open_house(_cell: Vector2i) -> bool:     # village.gd
	return false

func _update_label() -> void:
	if label == null:
		return
	if shot.size() > 0:
		label.text = ""
		return
	var c := Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))
	var where := ""
	for k in DOOR_NAMES:
		if c.distance_squared_to(k) <= 1:
			where = "\nAt the door of %s" % DOOR_NAMES[k] + ("" if _open_house(k) else " (insides come later)")
			break
	if talk_mode == "" and _person_ahead():
		where += "\nX / T: talk   Y / R: Friday"
	label.text = "Massan  cell %d, %d  height %d  %d fps%s\nLeft stick / WASD: walk   A / Space: jump   X: sword / talk (F / T)   Y / R: Friday\nRight stick / mouse: camera   L1 R1 / wheel: zoom   Select / H: help   Start / Esc: quit" % [c.x, c.y, int(pos.z / 16.0), Engine.get_frames_per_second(), where]

func _parse_input_script() -> void:
	# test aid: LANDSTALKER_GODOT_INPUT="passes:mx:my:button;..." (stick in camera terms, button 1 = jump, 2 = sword; e.g. 120:0:-1:0 = 120 passes up)
	var s := OS.get_environment("LANDSTALKER_GODOT_INPUT")
	if s == "":
		return
	for part in s.split(";"):
		var p := part.split(":")
		if p.size() == 4:
			script_steps.append([int(p[0]), float(p[1]), float(p[2]), int(p[3])])
