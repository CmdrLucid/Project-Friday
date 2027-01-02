extends RefCounted
# Test aid LANDSTALKER_GODOT_ROBOT: plays by commands instead of fixed passes, through any number of rooms (the rest of the list travels as meta data of the root).  Separated by ";":
#   go:x,y       walks to the place (cells of the height map, 14.5 = middle of cell 14), jumps when he hangs before a step; "FAIL" after 1200 passes
#   run:x,y      like go, but takes a step at once by jumping: stairs against the clock
#   door:x,y     like go, done as soon as he leaves the room
#   way:x,y      as go, but finds the way over the cells of the map (goes round corners and pits)
#   exit:n       by way to the door that leads to room n      pad:n   to the warp plate to room n (Mir Tower)
#   hop:x,y      like go, but jumps at once at every step
#   jump:x,y     takes off at once and steers there        push:N|E|S|W,n   walks against something for n passes      act   the hands button      wait:n
#   kill         every fighter falls                       give:item,n      puts things into the bag                  say   prints where he is, bag, flags, things that are not as at the start
#   kill:n       only number n of the room               slash   one stroke of the sword      throw   jumps and throws what he carries
#   airslash:n   jumps on the spot and strikes n passes later      face:g   looks that way at once (0 south, 90 east, 180 north, 270 west)
#   strict       from now on the first FAIL closes the game
#   god          nothing hurts him any more, also in the next rooms      mortal       takes it back      tough = blows reach him (enemies need that to strike at all: with god they never do), but his hearts are full again at once
#   fight:n      goes to the nearest enemy and strikes, with the real buttons, until all are down (at most n passes, 3000)      life:n   so many hearts more than the four of the start      use:n   the quick button n (place.gd QUICK)      quick:item   uses this thing
#   duel:n,stand   n passes of pressing the sword all the time against the nearest enemy, which is healed again each time; with stand he only turns, else he goes after it. One line DUEL [..] per pass, to be laid beside the original
#   poison       he is poisoned from now on      dies   his last heart is gone      land:x,y,r   prints the walk map and the drawn land round a cell
#   film:name,n,k   k pictures, one every n passes, also in the middle of scenes
#   when:i,x,y,z,r   waits until thing i is that near to a place (cells, z in units; r in units) and keeps still: platforms, balls; several at once with +
#   menu         opens the menu (menu.gd, LANDSTALKER_GODOT_MENU = presses)
#   cam:yaw,pitch,dist,n   moves the camera there evenly in n passes ("-" = stays as it is), he goes on with nothing      frame:text   prints the number of the picture (with --write-movie: where something begins, lktest tools for things that jump)
#   cells        writes the heights the game walks on (tools/way_check.py)
#   borders      walks over every open border between this room and those beside it, there and back (caves whose rooms go into each other)
#   build        opens the Build Mode (LANDSTALKER_GODOT_BUILD)
#   tall         prints how far every figure is stretched
#   goods        prints whether every ware of a shop can be walked to and lifted
#   walls        prints where the sword clanks at the edge of the map
#   song         prints which music is to be heard
#   shot:name    a picture beside the log (folder of LANDSTALKER_GODOT_ROBOTDIR)       end   closes the game
# LANDSTALKER_GODOT_STRICT=1 ends the run at the first FAIL.  LANDSTALKER_GODOT_TRACE=1 prints his place every four passes.
# Texts are clicked away by themselves.  Every room change is printed.
var jobs: Array = []
var n := 0
var stuck := 0
var last := Vector2.INF
var talk_n := 0
var strict := false
var roam_way := Vector2.ZERO
var roam_low := 0
var hasty := OS.get_environment("LANDSTALKER_GODOT_HASTY") != ""      # go / way jump at once when he hangs before a step (the runs of Mir Tower), else after a moment (all others)
var god := false
var tough := false
var hunt: Array = []
var duel_near := false
var duel_way := Vector2.ZERO
var cam_from := []
var gone := 0                          # the scene he is leaving
var scene := 0
var scene_of := 0

static func make(tree: SceneTree):
	var r = null
	if tree.root.has_meta("robot"):
		r = tree.root.get_meta("robot")
	elif OS.get_environment("LANDSTALKER_GODOT_ROBOT") != "":
		r = new()
		r.jobs = Array(OS.get_environment("LANDSTALKER_GODOT_ROBOT").split(";", false))
		tree.root.set_meta("robot", r)
	return r

func _steps(g, way: Vector2, button: int) -> void:      # a direction on the map in the terms of the camera stick
	var a := deg_to_rad(g.yaw)
	way = way.normalized() if way.length() > 0.01 else Vector2.ZERO
	g.script_steps = [[9, way.dot(Vector2(cos(a), -sin(a))), -way.dot(Vector2(-sin(a), -cos(a))), button]]

var film := []                         # film:name,every,count = pictures at a fixed beat, also while a scene holds him
var trace_n := 0
func _trace(g, every: int) -> void:      # LANDSTALKER_GODOT_SCENETRACE=n: everybody of the room every n passes as one line, to be laid beside the original (tools/scene_compare.py)
	trace_n += 1
	if trace_n % every != 0 or not "slot" in g: return
	var who := {}
	for i in g.slot:
		var d: Dictionary = g.slot[i]
		if d.get("gone", false) or not d.has("pos"): continue
		who[str(i)] = [d.get("type", -1), snappedf(d.pos.x, 0.1), snappedf(d.pos.y, 0.1), snappedf(d.pos.z, 0.1), (int(d.dir) if d.get("dir") is int or d.get("dir") is float else -1), snappedf(rad_to_deg(d.get("face", 0.0)), 1.0), int(d.get("pc", -1)), bool(d.get("on", true)) and (not d.has("node") or not is_instance_valid(d.node) or d.node.visible)]
	var bare: Array = g.things.filter(func(d): return d.get("on", true) and not d.get("gone", false) and not int(d.type) in [0, 81] and (not d.has("node") or not is_instance_valid(d.node))).map(func(d): return [int(d.i), int(d.type)])
	if not bare.is_empty(): print("UNSEEN %d %s" % [int(g.number), bare])      # moves or stands in the way without a picture
	for d in g._fighters():                 # alive, in the room and not to be seen
		if g._out(d) or str(d.act) == "Asleep" or d.get("waits", false) or d.get("veiled", false) or not d.has("node") or not is_instance_valid(d.node) or d.node.is_visible_in_tree(): continue
		if g._cell_top(d.pos.x, d.pos.y) != null: print("HIDDEN %d type %d act %s at (%.0f, %.0f, %.0f)" % [int(g.number), int(d.type), str(d.act), d.pos.x, d.pos.y, d.pos.z])
	if "blaze" in g and g.blaze != null and g.blaze.black != null:      # alive again and still painted black
		for d in g._fighters():
			if g._out(d) or int(d.get("burn", 0)) > 0 or not d.has("node"): continue
			if d.node.find_children("*", "MeshInstance3D", true, false).any(func(m): return m.material_override == g.blaze.black or m.material_override != null and m.material_override == g.blaze.frozen_look): print("BURNT %d type %d act %s health %d" % [int(g.number), int(d.type), str(d.act), int(d.health)])
	for d in g.people:
		if d.get("ghost", false) or not d.node.visible: continue
		var on = g._cell_top(d.pos.x, d.pos.y)
		if on == null: print("OUTSIDE %d person %d type %d pc %d at (%.0f, %.0f, %.0f)" % [int(g.number), int(d.i), int(d.type), int(d.pc), d.pos.x, d.pos.y, d.pos.z])
		elif d.pos.z > on + 60.0: print("HIGH %d person %d type %d pc %d %.0f over %.0f" % [int(g.number), int(d.i), int(d.type), int(d.pc), d.pos.z, on])
	_seats(g)
	print("TRACE " + JSON.stringify([trace_n, int(g.number), [snappedf(g.pos.x, 0.1), snappedf(g.pos.y, 0.1), snappedf(g.pos.z, 0.1), snappedf(rad_to_deg(g.facing), 1.0)], bool(g.held), g.talk_mode, who]))
var seats := {}                         # who -> [reason, since when]: only what lasts is told
func _seats(g) -> void:                 # a figure to be seen that hangs in the air, sinks into the floor or stands in a wall (user 2026-12-31: something of that kind in every scene)
	var all: Array = g.people.filter(func(d): return not d.get("ghost", false) and d.has("node") and is_instance_valid(d.node) and d.node.is_visible_in_tree())
	for d in all + [{"i": -1, "type": 0, "pos": g.pos, "half": 8.0, "pc": 0}]:
		var c = g.cells.get(Vector2i(floori(d.pos.x / 16.0), floori(d.pos.y / 16.0)))
		var g_: float = g._under(d.merged({"kind": "person"}), d.pos + Vector3(0, 0, 4.0)) if g.has_method("_under") else -80.0
		var why := ""
		if d.pos.x < 0.0 or d.pos.y < 0.0: pass
		elif c != null and float(c[0]) > d.pos.z + 6.0: why = "IN THE GROUND %.0f under" % (float(c[0]) - d.pos.z)
		elif c == null and g_ <= -80.0: why = "OFF THE MAP"
		elif d.pos.z > g_ + 5.0: why = "IN THE AIR %.0f over" % (d.pos.z - g_)
		elif c != null and c[1] and d.pos.z < float(c[0]) + 1.0 and int(d.i) >= 0: why = "ON A SHUT CELL"
		var k := "%d.%d" % [int(g.number), int(d.i)]
		var short := why.get_slice(" ", 0) + why.get_slice(" ", 1) + why.get_slice(" ", 2)
		if why == "" or not seats.has(k) or seats[k][0] != short:
			seats[k] = [short, trace_n]
			continue
		if trace_n - seats[k][1] in range(24, 24 + int(OS.get_environment("LANDSTALKER_GODOT_SCENETRACE"))): print("SEAT %d who %s type %d pc %d pass %d at (%.0f, %.0f, %.0f) %s" % [int(g.number), "Nigel" if int(d.i) < 0 else str(d.i), int(d.type), int(d.get("pc", -1)), trace_n, d.pos.x, d.pos.y, d.pos.z, why])
func tick(g) -> void:
	g.testing = true
	if OS.get_environment("LANDSTALKER_GODOT_SCENETRACE") != "": _trace(g, int(OS.get_environment("LANDSTALKER_GODOT_SCENETRACE")))
	if god and "safe" in g and g.safe < 1000: g.safe = 1 << 30
	if tough: g.health = g._max_hearts() * 256
	if not jobs.is_empty() and jobs[0].begins_with("film:"):
		var a: String = jobs[0].get_slice(":", 1)
		film = [a.get_slice(",", 0), int(a.get_slice(",", 1)), int(a.get_slice(",", 2)), 0]
		_done(g, "")
	if film.size() > 0:
		film[3] += 1
		if film[3] % film[1] == 0 and film[2] > 0:
			film[2] -= 1
			g.get_viewport().get_texture().get_image().save_png(OS.get_environment("LANDSTALKER_GODOT_ROBOTDIR").path_join("%s_%02d.png" % [film[0], film[3] / film[1]]))
	var new_here: bool = scene != 0 and scene != g.get_instance_id() + (int(g.number) if "number" in g else 0) and gone != g.get_instance_id() and gone != scene_of      # route.gd _move_on: the next room without a change of scene
	scene = g.get_instance_id() + (int(g.number) if "number" in g else 0)
	scene_of = g.get_instance_id()
	if g.leaving != "" and gone != g.get_instance_id() or new_here:
		if not new_here: gone = g.get_instance_id()
		while not jobs.is_empty() and jobs[0].ends_with(",w"): _done(g, "")      # the rest of a way of the room he leaves
		if hasty and jobs.size() > 1 and jobs[0].begins_with("push:") and jobs[1].begins_with("door:"): _done(g, "")      # through the door while he still pushed
		if not jobs.is_empty() and (jobs[0].begins_with("door:") or jobs[0].begins_with("out:") or jobs[0].begins_with("ride:")): _done(g, "")
	if g.leaving != "" or g.walk_left > 0 or g.dark > 0.5:
		_steps(g, g.walk_dir if hasty and g.walk_left > 0 and g.leaving == "" else Vector2.ZERO, 0)
		stuck = 0
		return
	if g.talk_mode != "":
		talk_n += 1
		var no := OS.get_environment("LANDSTALKER_GODOT_NO")      # words of a question he answers with No, parted by |
		if no != "" and g.talk_mode == "choice" and Array(no.split("|")).any(func(w): return g.talk_text.contains(w)): g.talk_yes = false
		_steps(g, Vector2.ZERO, 3 if talk_n % 8 == 0 else 0)
		if g.talk_mode == "wait" and talk_n % 8 == 0 and OS.get_environment("LANDSTALKER_GODOT_TALKSHOT") != "":      # test aid: a picture at every line that is said (TALKSHOT = name)
			g.get_viewport().get_texture().get_image().save_png(OS.get_environment("LANDSTALKER_GODOT_ROBOTDIR").path_join("%s_%06d.png" % [OS.get_environment("LANDSTALKER_GODOT_TALKSHOT"), Engine.get_physics_frames()]))
		if g.talk_mode == "wait" and talk_n % 8 == 0: print("robot: text ", g.talk_text.left(70), "  [voice %02x x %.2f]" % g.voice if not g.voice.is_empty() else "")
		return
	if g.held:                            # a scene walks him
		if OS.get_environment("LANDSTALKER_GODOT_TRACE") != "" and g.pass_no % 10 == 0:      # in a scene also where everybody is, how he stands (degrees) and his clip
			print("led: %d he (%.0f, %.0f, %.0f) %s %.0f | %s" % [g.pass_no, g.pos.x, g.pos.y, g.pos.z, g.clip, rad_to_deg(g.facing), " ".join(g.people.filter(func(p): return p.has("prog")).map(func(p): return "%d(%.0f, %.0f, %.0f)%s" % [p.i, p.pos.x, p.pos.y, p.pos.z, p.clip.left(1)]))])
		g.script_steps = []
		return
	if jobs.is_empty():
		_steps(g, Vector2.ZERO, 0)
		return
	var job: String = jobs[0]
	if OS.get_environment("LANDSTALKER_GODOT_TRACE") != "" and g.pass_no % 4 == 0: print("trace: %d %s (%.2f, %.2f, %.0f)" % [g.pass_no, job, g.pos.x / 16.0, g.pos.y / 16.0, g.pos.z])
	var what := job.get_slice(":", 0).replace("door", "go").replace("hop", "go")
	var arg := job.get_slice(":", 1)
	n += 1
	var at := Vector2(g.pos.x, g.pos.y)
	match what:
		"go", "jump", "run":
			var to := Vector2(float(arg.get_slice(",", 0)), float(arg.get_slice(",", 1))) * 16.0 - at
			if to.length() < 3.0 and g.grounded:
				_done(g, "")
				return
			if n > 1200:
				_done(g, "FAIL ")
				return
			stuck = stuck + 1 if last.distance_to(at) < 0.3 else 0
			last = at
			var b := 0
			if g.grounded and (what == "jump" and n == 4 or (stuck > 1 and stuck % 5 < 3 if hasty else stuck > 6 and stuck % 16 < 3) or job.begins_with("hop") and stuck > 1 and stuck % 16 < 3 or what == "run" and stuck > 0 and stuck % 5 < 3): b = 1
			_steps(g, to if to.length() >= 2.0 else Vector2.ZERO, b)
		"leap":                           # leap:x,y,line: runs there and takes off when his way crosses the line (y, or x when it begins with x) in cells
			var to := Vector2(float(arg.get_slice(",", 0)), float(arg.get_slice(",", 1))) * 16.0 - at
			var ln := arg.get_slice(",", 2)
			var on_x := ln.begins_with("x")
			var mark := float(ln.trim_prefix("x")) * 16.0
			var here := at.x if on_x else at.y
			var goes: float = signf(to.x if on_x else to.y)
			_steps(g, to if to.length() >= 2.0 else Vector2.ZERO, 1 if (here - mark) * goes >= 0.0 and n < 1000 else 0)
			if (here - mark) * goes >= 0.0 and n < 1000: n = 1000
			if n > 1000 and g.grounded and n > 1008: _done(g, "leap done ")
			elif n > 1200 or n > 400 and n < 1000: _done(g, "FAIL ")
		"wares":                          # where the things of a house lie (vases, ball)
			print("robot: wares ", " ".join(g.wares.map(func(w): return "%s(%.0f, %.0f, %.0f)" % [w.act, w.at.x, w.at.y, w.at.z])))
			_done(g, "")
		"hens":                           # hens:n  666: catches hens and throws them into the well until n are in or the time is over (games.gd)
			var q = g.games
			if q.hits >= int(arg) or q.stage == "over" or n > 4000:
				_done(g, "%d hens after %d " % [q.hits, n])
				return
			if n % 60 == 0 and OS.get_environment("LANDSTALKER_GODOT_TRACE") != "": print("hens: %d he (%.0f, %.0f, %.0f) %s | %s" % [n, at.x, at.y, g.pos.z, g.load_act, " ".join(q.hens.map(func(h): return "%s%s(%.0f, %.0f, %.0f)" % [h.act, "+" if h.in else "-", h.at.x, h.at.y, h.at.z]))])
			if g.load_act == "hold":
				var to := Vector2(578, 672) - at
				if g.grounded and to.length() > 4.0: _steps(g, to, 0)
				elif g.grounded: _steps(g, Vector2(-1, 0), 1)
				else: _steps(g, Vector2(-1, 0), 3 if g.pos.z > 14.0 else 0)
				return
			var best = null
			for h in q.hens: if h.act == "lies" and h.in and h.at.x > 540.0 and (best == null or Vector2(h.at.x, h.at.y).distance_to(at) < Vector2(best.at.x, best.at.y).distance_to(at)): best = h
			if best == null or g.load_act != "": _steps(g, Vector2.ZERO, 0)
			else: _steps(g, Vector2(best.at.x, best.at.y) - at, 3 if n % 6 < 2 and Vector2(best.at.x, best.at.y).distance_to(at) < 26.0 else 0)
		"board":                          # board:i,reach  waits until thing i comes that near (units), jumps on to it; ashore:x,y,reach the same to a place (cells): from one moving platform to the next (126)
			var d = g.slot.get(int(arg.get_slice(",", 0)))
			var to := Vector2(d.pos.x, d.pos.y) - at if d != null else Vector2.ZERO
			if d != null and g.grounded and to.length() > last.x + 0.05 and not g._rides(d): to = to.normalized() * 999.0      # it goes away: the next time round
			else: last = Vector2(to.length(), 0)
			if to.length() > 900.0: last = Vector2((Vector2(d.pos.x, d.pos.y) - at).length(), 0)
			if d != null and g.grounded and g._rides(d) and to.length() < 7.0: _done(g, "aboard after %d " % n)
			elif d == null or n > 3000: _done(g, "FAIL ")
			else:
				if to.length() < 50.0 and n % 4 == 0 and OS.get_environment("LANDSTALKER_GODOT_TRACE") != "": print("board: %d he (%.0f, %.0f, %.0f) %s it (%.0f, %.0f)" % [n, at.x, at.y, g.pos.z, g.grounded, d.pos.x, d.pos.y])
				_steps(g, to if not g.grounded or to.length() < float(arg.get_slice(",", 1)) else Vector2.ZERO, 1 if g.grounded and not g._rides(d) and d.on and to.length() < float(arg.get_slice(",", 1)) else 0)
		"ashore":
			var to := Vector2(float(arg.get_slice(",", 0)), float(arg.get_slice(",", 1))) * 16.0 - at
			if to.length() < 6.0 and g.grounded: _done(g, "")
			elif n > 3000: _done(g, "FAIL ")
			else: _steps(g, to if not g.grounded or to.length() < float(arg.get_slice(",", 2)) else Vector2.ZERO, 1 if g.grounded and to.length() < float(arg.get_slice(",", 2)) and n % 3 == 0 else 0)
		"push":
			_steps(g, {"N": Vector2(0, -1), "E": Vector2(1, 0), "S": Vector2(0, 1), "W": Vector2(-1, 0)}[arg.get_slice(",", 0)], 0)
			if n >= int(arg.get_slice(",", 1)): _done(g, "")
		"out":                            # out:W  pushes until he leaves the room (ladders)
			_steps(g, {"N": Vector2(0, -1), "E": Vector2(1, 0), "S": Vector2(0, 1), "W": Vector2(-1, 0)}[arg], 0)
			if n > 2000: _done(g, "FAIL ")
		"menu":                           # opens the menu; LANDSTALKER_GODOT_MENU says what is pressed in it
			g._open_menu()
			_done(g, "")
		"sprint":                         # sprint:1 / sprint:0  holds R2 from now on
			g.sprint_test = arg == "1"
			_done(g, "")
		"pad" when not arg.is_valid_int():                            # pad:X  presses this button on the controller itself, on the way a player's press takes (_buttons decides what X means; 'act' goes past that: Friday at the door could not be spoken to, no test saw it)
			var ev := InputEventJoypadButton.new()
			ev.button_index = {"A": JOY_BUTTON_A, "B": JOY_BUTTON_B, "X": JOY_BUTTON_X, "Y": JOY_BUTTON_Y, "SELECT": JOY_BUTTON_BACK, "L3": JOY_BUTTON_LEFT_STICK}[arg]
			ev.pressed = n < 4
			g.testing = false
			g.script_steps = []
			if n == 1 or n == 4: Input.parse_input_event(ev)
			if n > 8:
				print("robot: pad %s -> %s" % [arg, "talk: " + g.talk_text.left(50) if g.talk_mode != "" else "sword" if g.cut != "" else "nothing"])
				g.testing = true
				_done(g, "")
		"act":
			_steps(g, Vector2.ZERO, 3 if n < 3 else 0)
			if n > 12 and not g._load_busy(): _done(g, "")
		"film":
			film = [arg.get_slice(",", 0), int(arg.get_slice(",", 1)), int(arg.get_slice(",", 2)), 0]
			_done(g, "")
		"throw":                          # jumps on the spot and lets go of what he carries
			_steps(g, Vector2.ZERO, 1 if n < 3 else 3 if n > 7 and n < 11 else 0)
			if n > 40 and g.grounded: _done(g, "")
		"slash":                          # one stroke of the sword
			_steps(g, Vector2.ZERO, 2 if n < 3 else 0)
			if n > 40: _done(g, "")
		"airslash":                       # airslash:n  jumps on the spot and strikes n passes later
			var late := int(arg)
			_steps(g, Vector2.ZERO, 1 if n < 3 else 2 if n >= 3 + late and n < 6 + late else 0)
			if n > 50 and g.grounded: _done(g, "")
		"face":                           # face:270  looks that way at once (0 = south, 90 = east)
			g.facing = deg_to_rad(float(arg))
			_steps(g, Vector2.ZERO, 0)
			if n > 2: _done(g, "")
		"roam":                           # roam:passes,seed  runs and jumps about at random and tells where the ground is missing under him (test for borders and holes)
			if n <= 1:
				seed(int(arg.get_slice(",", 1)) + 1)
				roam_low = 0
			if n % 45 == 1: roam_way = Vector2.from_angle(randi_range(0, 7) * PI / 4)
			_steps(g, roam_way, 1 if randi() % 28 == 0 else 0)
			if g._ground_at(g.pos.x, g.pos.y, g.pos.z + 0.5, true) == null: roam_low += 1
			else: roam_low = 0
			if roam_low == 25: print("robot: NO GROUND in room %d at (%.1f, %.1f, %.0f), came from %s" % [g.number, at.x / 16.0, at.y / 16.0, g.pos.z, str(g.get("came_from"))])
			if n >= int(arg.get_slice(",", 0)): _done(g, "")
		"evade":                          # evade:passes  aims at and goes to the nearest enemy and sidesteps when it strikes (narrow escapes: 'narrow escape' in the log)
			var best = null
			for f in g._fighters():
				if g._out(f) or f.get("health", 1) <= 0: continue
				if best == null or Vector2(f.pos.x, f.pos.y).distance_to(at) < Vector2(best.pos.x, best.pos.y).distance_to(at): best = f
			if best == null or n >= int(arg):
				_done(g, "")
				return
			var to := Vector2(best.pos.x, best.pos.y) - at
			stuck = maxi(0, stuck - 1)
			if g.lock_script.size() != 2: g.lock_script = PackedStringArray(["0", "999999999"])      # a sidestep needs a target
			if stuck == 0 and to.length() < 60.0 and (best.act == "Jump" and best.f >= g.WINDUP - 10.0 + n / 60 % 5 * 3 and best.f < g.WINDUP + 12.0 or best.act == "Attack" and best.f >= float(8 + n / 60 % 5 * 5)): stuck = 60      # the moment differs, one of them is right
			if stuck == 60: print("robot: sidesteps, type %d %s f %.0f, %.0f away, lock %s sidestep %.0f" % [best.type, best.act, best.f, to.length(), not g.lock.is_empty(), g.evade_f])
			if stuck > 54: g.script_steps = [[9, 1.0, 0.0, 5]]
			else: _steps(g, to if to.length() > 26.0 else Vector2.ZERO, 0)
		"wait":
			_steps(g, Vector2.ZERO, 0)
			if n >= int(arg): _done(g, "")
		"recorded":                       # writes the journey as the Record Book does, forgets everything, reads the file and is in the same inside room again: what a save keeps
			var j: Dictionary = g._pack()
			for k in ["feel", "music", "steps", "from"]: j.erase(k)
			j.dun = g.number
			j.from_save = true
			var f := FileAccess.open(g.SAVE_FILE, FileAccess.WRITE)
			f.store_string(JSON.stringify(j, "  "))
			f.close()
			_done(g, "")
			g.get_tree().root.set_meta("journey", JSON.parse_string(FileAccess.get_file_as_string(g.SAVE_FILE)))
			g.get_tree().change_scene_to_file.call_deferred(g.scene_file_path)
		"ride":                           # ride:n  stands still on a lift until he is in another room (at most n passes)
			_steps(g, Vector2.ZERO, 0)
			if n >= int(arg): _done(g, "FAIL ")
		"when":
			_steps(g, Vector2.ZERO, 0)
			var all := Array(arg.split("+")).all(func(q):
				var w := Array(q.split(",")).map(func(v): return float(v))
				return g.slot.has(int(w[0])) and g.slot[int(w[0])].pos.distance_to(Vector3(w[1] * 16.0, w[2] * 16.0, w[3])) <= w[4])
			if all: _done(g, "")
			elif n > 12000: _done(g, "FAIL ")
		"kill":
			for f in g._fighters():
				if job.contains(":") and f.get("i", -1) != int(arg): continue      # kill:n = only number n of the room
				if not g._out(f) and not f.get("calm", false) and (not f.has("script") or f.script.is_empty()):
					f.health = 0
					g._fell(f)
			_done(g, "")
		"give":
			var bag: Dictionary = g.journey.get("bag", {})
			bag[arg.get_slice(",", 0)] = int(arg.get_slice(",", 1))
			g.journey.bag = bag
			_done(g, "")
		"item":                           # item:gaia_statue  uses this thing of the bag at once, as if it lay on a quick button
			g._quick(arg)
			_done(g, "")
		"blade":                          # blade:0.9  the Magic Sword in his hand, charged so far; blade:600 = with the Golden Statue for so many passes
			var which := arg.get_slice(",", 1) if arg.contains(",") else "magic_sword"      # blade:1,ice_sword
			g.journey.get_or_add("bag", {})[which] = 1
			g.journey.sword = which
			g.journey.charge = int(12800.0 * minf(1.0, float(arg)))
			if float(arg) > 1.0: g.journey.golden = int(arg)
			_done(g, "")
		"until":                          # until:1.0,6000  stands still until this flag of the room is set (an enemy treads on the switch)
			_steps(g, Vector2.ZERO, 0)
			if g.temp.has(arg.get_slice(",", 0)): _done(g, "after %d passes " % n)
			elif n > int(arg.get_slice(",", 1)): _done(g, "FAIL ")
		"foes":                           # where they are
			print("robot: foes ", g._fighters().map(func(f): return "%s %s (%.1f %.1f %.0f)" % [f.get("i", "-"), f.act, f.pos.x / 16.0, f.pos.y / 16.0, f.pos.z]))
			_done(g, "")
		"purse":                          # purse:300  so many golds in his purse
			g.gold = int(arg)
			_done(g, "")
		"flag":                           # flag:21.0  sets a flag of the story now, as if it had just happened
			g._set_flag(arg)
			_done(g, "")
		"strict":
			strict = true
			_done(g, "")
		"god":                            # nothing hurts him from now on
			god = true
			_done(g, "")
		"tough":
			tough = true
			g.journey.life = 60
			_done(g, "")
		"mortal":
			god = false
			tough = false
			if "safe" in g: g.safe = 0
			_done(g, "")
		"ill":                            # ill:confused / cursed / paralysed / poison: strikes him with it (place.gd ILL)
			g._strike_ill(arg)
			_done(g, "")
		"cure":                           # cure:mind_repair: uses it as from a quick button
			g._quick(arg)
			_done(g, "")
		"land":                           # land:x,y,r  the cells round a place: walk height (# = shut, ~ = the drawn land carries him) and the height of the drawn land
			var c0 := Vector2i(int(arg.get_slice(",", 0)), int(arg.get_slice(",", 1)))
			var r_ := int(arg.get_slice(",", 2))
			for y in range(c0.y - r_, c0.y + r_ + 1):
				var row := "LAND %3d:" % y
				for x in range(c0.x - r_, c0.x + r_ + 1):
					var c = g.cells.get(Vector2i(x, y))
					row += " %5s%s/%-4.0f" % ["-" if c == null else str(snappedf(c[0], 0.1)), "" if c == null else "#" if c[1] else "~" if g.books[g.number].get("soft", {}).has(Vector2i(x, y)) else " ", g.scape.lies(x * 16.0 + 8.0, y * 16.0 + 8.0)]
				print(row)
			for d in g.things + g.npcs: if absf(d.pos.x / 16.0 - c0.x) < r_ and absf(d.pos.y / 16.0 - c0.y) < r_: print("LAND thing ", d.get("type"), " ", d.pos, " tall ", d.get("tall", d.get("height")))
			_done(g, "")
		"dies":
			g.health = 0
			g._show_hearts()
			_done(g, "")
		"poison":                         # poisoned from now on (training.gd)
			g.journey.poison = {"left": 8, "n": 0}
			_done(g, "")
		"life":
			g.journey.life = int(arg)
			g.health = g._max_hearts() * 256
			g._show_hearts()
			_done(g, "")
		"exit":                           # exit:n = the door to room n, found by himself; exit:n,k = the how manieth of several
			var nth := int(arg.get_slice(",", 1)) if arg.contains(",") else 0
			if "spec" in g:                  # a house: its one door
				var o: Array = g.spec.get("out", {}).get("rect", [])
				if o.is_empty(): _done(g, "FAIL no door ")
				else: jobs[0] = "door:%.2f,%.2f" % [(o[0] + o[2] / 2.0) / 16.0, (o[1] + o[3] / 2.0) / 16.0]
				return
			for e in g.data.exits:
				if int(e.to) == int(arg.get_slice(",", 0)):
					nth -= 1
					if nth >= 0: continue
				if int(e.to) == int(arg.get_slice(",", 0)) and (e.zone[0] > -9000.0 or e.has("hole")):
					var zone: Array = e.get("hole", e.zone)
					var on: float = 1.3 + 0.5 * g._own_way(e) if g.has_method("_joined") and g._joined(e) else 0.5      # into a room that is set up beside: a few steps more, the change is at 8 units behind the door
					jobs[0] = "way:%.2f,%.2f" % [e.at[0] / 16.0 - 0.01, e.at[1] / 16.0]
					jobs.insert(1, "door:%.2f,%.2f" % [(zone[0] + zone[2] / 2.0) / 16.0 - e.dir[0] * on, (zone[1] + zone[3] / 2.0) / 16.0 - e.dir[1] * on])
					n = 0
					return
			_done(g, "FAIL no door ")
		"pad":                            # pad:n = the plate that leads to room n (Mir Tower), found by himself
			for p in g.get("pads"):
				if p[1] == int(arg): jobs[0] = "way:%.1f,%.1f" % [p[0].x / 16.0, p[0].y / 16.0]
			if jobs[0] == job: _done(g, "FAIL no plate ")
		"way":                            # finds the way over the cells himself: steps up of at most 16 units, down of any height, no pits, no plates or doors on the way
			var road := _road(g, Vector2i(floori(float(arg.get_slice(",", 0))), floori(float(arg.get_slice(",", 1)))))
			if road.is_empty():
				_done(g, "FAIL no way ")
				return
			_done(g, "")
			for i in range(road.size() - 1, 0, -1):
				if i == road.size() - 1 or road[i + 1] - road[i] != road[i] - road[i - 1]: jobs.push_front("go:%s,%s" % ([arg.get_slice(",", 0), arg.get_slice(",", 1)] if i == road.size() - 1 else [road[i].x + 0.5, road[i].y + 0.5]) + ",w")
		"use":                            # what lies on the quick button n (0 up, 1 = the thing of the place), as if pressed
			g._quick(g._slot(int(arg)))
			_done(g, "")
		"quick":                          # quick:item  uses it as if it lay on a quick button
			g._quick(arg)
			_done(g, "")
		"fight":
			var best = null
			for f in g._fighters():
				if g._out(f) or f.get("calm", false) or f.get("health", 1) <= 0 or not f.get("script", []).is_empty(): continue
				if best == null or Vector2(f.pos.x, f.pos.y).distance_to(at) < Vector2(best.pos.x, best.pos.y).distance_to(at): best = f
			if best == null or n > (int(arg) if job.contains(":") else 3000):
				_done(g, "all down after %d passes, hearts %.2f, " % [n, g._hud_values()[0]] if best == null else "FAIL ")
				return
			var to := Vector2(best.pos.x, best.pos.y) - at
			stuck = stuck + 1 if last.distance_to(at) < 0.3 else 0
			last = at
			if to.length() < 11.0: _steps(g, Vector2(1, 0) if int(n / 60.0) % 2 else Vector2(0, 1), 0)      # he stands on it
			elif to.length() < 34.0 and absf(best.pos.z - g.pos.z) < 26.0: _steps(g, to if n % 14 < 7 else Vector2.ZERO, 2 if n % 14 in [5, 6] else 0)
			else:
				if n % 12 == 1: hunt = _road(g, Vector2i(floori(best.pos.x / 16.0), floori(best.pos.y / 16.0)))
				while hunt.size() > 2 and at.distance_to((Vector2(hunt[1]) + Vector2(0.5, 0.5)) * 16.0) < 4.0: hunt.pop_front()
				if hunt.size() > 2: to = (Vector2(hunt[1]) + Vector2(0.5, 0.5)) * 16.0 - at
				_steps(g, to, 1 if stuck > 6 and stuck % 16 < 3 else 0)
		"duel":                           # the same way of playing as the closed loop over the original (2027-01-02, user: 'ich kann jeden Gegner stun locken')
			var best = null
			for f in g._fighters():
				if g._out(f) or f.get("calm", false) or f.get("health", 1) <= 0: continue
				if best == null or Vector2(f.pos.x, f.pos.y).distance_to(at) < Vector2(best.pos.x, best.pos.y).distance_to(at): best = f
			if best == null or n > int(arg.get_slice(",", 0)):
				_done(g, "" if best != null else "FAIL nobody left ")
				return
			best.health = 63 * 256
			var to := Vector2(best.pos.x, best.pos.y) - at
			var far := maxf(absf(to.x), absf(to.y))
			var off := minf(absf(to.x), absf(to.y))
			var along := Vector2(signf(to.x), 0) if absf(to.x) >= absf(to.y) else Vector2(0, signf(to.y))
			var press: bool = n % 10 < 5
			if n % 10 == 0 or duel_way == Vector2.ZERO:      # settled for ten passes, as there: he walks up to 15 units further than he would have to
				duel_near = far <= 40.0 and off <= 10.0
				duel_way = along if off <= 10.0 or far >= 40.0 else Vector2(0, signf(to.y)) if along.y == 0.0 else Vector2(signf(to.x), 0)
			if arg.ends_with("stand"):
				var turned: bool = absf(angle_difference(g.facing, atan2(along.x, along.y))) < 0.4
				_steps(g, Vector2.ZERO if turned else along, 2 if turned and press else 0)
			else: _steps(g, duel_way, 2 if press and duel_near else 0)
			print("DUEL ", JSON.stringify([g.pass_no, snappedf(to.x, 0.1), snappedf(to.y, 0.1), best.act, best.f, g.swing_tick, g.safe, best.get("struck", -1), best.get("with", ""), snappedf(at.x, 0.1), snappedf(at.y, 0.1), g.hero.visible]))
		"unlock":                          # opens every door, gate and grate of this room and of those beside it
			var all: Array = g.things.duplicate()
			for k in g.get("rooms_here") if "rooms_here" in g else {}: all.append_array(g.rooms_here[k].things)
			for d in all:
				if not d.get("door", false) and not int(d.type) in [56, 81, 103, 104, 108, 199]: continue
				d.on = false
				d.gone = true
				d.prog = []
			_done(g, "")
		"golems":                         # which stone golems stand here and in the rooms beside this one, and are they seen?
			var sets := {g.number: [g.things, g.npcs, g.foes]}
			for k in g.get("rooms_here") if "rooms_here" in g else {}: sets[k] = [g.rooms_here[k].things, g.rooms_here[k].npcs, g.rooms_here[k].foes]
			for k in sets:
				for l in sets[k]:
					for d in l: if int(d.type) in [119, 139, 146, 147, 148, 188, 189, 190, 191]: print("GOLEM %d i %d type %d at %s seen %s" % [k, int(d.get("i", -1)), int(d.type), d.pos, d.get("node") != null and d.node.is_visible_in_tree()])
			_done(g, "")
		"borders":                        # over every open border of this room and back, cell by cell (dungeon.gd next_cells): BORDER n: ok .., and one line for each that fails
			_borders(g)
		"exits":
			for e in g.data.exits: print("EXIT %d at %s zone %s dir %s z %s joined %s" % [int(e.to), e.at, e.zone, e.dir, e.z, g._joined(e)])
			_done(g, "")
		"cells":                          # the heights the game walks on, land and all: <ROBOTDIR>/cells_<room>.json [x, y, z, shut] (tools/way_check.py)
			var tops := {}
			if "scape" in g and g.scape != null: for c in g.scape.walk.get(str(g.number), {}).get("set", []): if int(c[3]) != 0 and not _by_hand(g, Vector2i(int(c[0]), int(c[1]))): tops[Vector2i(int(c[0]), int(c[1]))] = true
			var all := []
			for c: Vector2i in g.cells: all.append([c.x, c.y, snappedf(g.cells[c][0], 0.1), int(g.cells[c][1] and not tops.has(c))])
			var f := FileAccess.open(OS.get_environment("LANDSTALKER_GODOT_ROBOTDIR").path_join("cells_%d.json" % g.number), FileAccess.WRITE)
			f.store_string(JSON.stringify(all))
			f.close()
			_done(g, "")
		"say":
			var moved := []
			for d in g.things:
				if d.on != (not d.get("was_hidden", false)) or d.gone or d.pressed or d.pos.distance_to(d.get("start", d.pos)) > 1.0:
					moved.append("%d%s%s(%.0f,%.0f,%.0f)" % [d.i, "-" if not d.on else "", "*" if d.pressed else "", d.pos.x, d.pos.y, d.pos.z])
			for d in g.get("people") if g.get("people") else []:      # people that walk in a scene: p<i>(x,y,z)
				if d.has("pos") and d.has("i") and d.pos.distance_to(d.get("start", d.pos)) > 1.0:
					moved.append("p%d(%.0f,%.0f,%.0f)" % [d.i, d.pos.x, d.pos.y, d.pos.z])
			if g.journey.get("sword", "") != "": print("robot: sword %s, charge %d" % [g.journey.sword, int(g.journey.get("charge", 0))])
			print("robot: %s%s room %d at (%.1f, %.1f, %.0f) pass %d bag %s temp %s things %s alive %d hearts %.2f flags %s" % ["as Pockets " if g.get("sham") != null else "", g.get("carry_act") if g.get("carry_act") else "", g.number, at.x / 16.0, at.y / 16.0, g.pos.z, g.pass_no, g.journey.get("bag", {}), g.temp.keys(), " ".join(moved), g._alive(), g._hud_values()[0], g.journey.get("flags", {}).keys()])
			_done(g, "")
		"yaw":                            # turns the camera
			g.yaw = float(arg)
			_done(g, "")
		"cam":                            # looks round evenly: things that jump while only the camera moves
			_steps(g, Vector2.ZERO, 0)
			if n == 1: cam_from = [g.yaw, g.pitch, g.dist]
			var u := minf(1.0, n / maxf(1.0, float(arg.get_slice(",", 3))))
			for i in 3:
				var to: String = arg.get_slice(",", i)
				if to != "-": g.set(["yaw", "pitch", "dist"][i], lerpf(cam_from[i], float(to), u))
			if u >= 1.0: _done(g, "")
		"frame":
			print("robot: frame %d %s in room %d at (%.1f, %.1f)" % [Engine.get_frames_drawn(), arg, g.number, at.x / 16.0, at.y / 16.0])
			_done(g, "")
		"foes":                           # where the enemies are
			print("robot: foes of %d, he %.1f %.1f %.0f: %s" % [g.number, at.x / 16.0, at.y / 16.0, g.pos.z, " ".join(g._fighters().map(func(f): return "%d:%s(%.1f,%.1f,%.0f)" % [f.type, f.act, f.pos.x / 16.0, f.pos.y / 16.0, f.pos.z]))])
			_done(g, "")
		"tall":                           # how far every figure is stretched (flat.gd): 1.22 with Classic Heights, 1.00 without
			var l := {}
			for k in g.get_tree().root.find_children("*", "Skeleton3D", true, false):
				var v := snappedf(k.global_basis.y.length() / maxf(k.global_basis.x.length(), 0.000001), 0.01)
				if not l.has(v): l[v] = []
				l[v].append(str(k.get_parent().name) if k.get_parent() else "-")
			for v in l: print("robot: tall %.2f: %d %s" % [v, l[v].size(), l[v].slice(0, 5)])
			_done(g, "")
		"build":                          # the Build Mode (build_mode.gd), LANDSTALKER_GODOT_BUILD = its steps
			g._open_build()
			_done(g, "")
		"song":                           # which music is to be heard right now: of the place (and silent or not), of the scene
			var m = g.get("music")
			var o = g.get("over_song")
			print("robot: song in %d: place %s %s at %.1f, scene '%s' at %.1f" % [g.number, g._music_piece(), "-" if m == null else "silent" if m.stream_paused else "plays", 0.0 if m == null else m.get_playback_position(), g.get("over_id"), 0.0 if o == null else o.get_playback_position()])
			_done(g, "")
		"goods":                          # can he walk to every ware of the shop and lift it, and to which share of the floor at all?  GOODS room places reached / without the goods, and those out of reach
			var start: Vector3 = g.pos
			var turned: float = g.facing
			var reach := func() -> Dictionary:
				var seen := {Vector2i(roundi(start.x), roundi(start.y)): start.z}
				var todo := [Vector2i(roundi(start.x), roundi(start.y))]
				while not todo.is_empty():
					var c: Vector2i = todo.pop_back()
					g.pos = Vector3(c.x, c.y, seen[c])
					for o in [Vector2i(2, 0), Vector2i(-2, 0), Vector2i(0, 2), Vector2i(0, -2)]:
						if seen.has(c + o): continue
						var h = g._ground_at(c.x + o.x, c.y + o.y, seen[c], false)
						if h == null: continue
						seen[c + o] = h
						todo.append(c + o)
				return seen
			var firm: Dictionary = reach.call()
			var far := []
			var open_ := 0
			for w in g.wares:
				if w.act != "lies" or w.get("fixed", false) or not w.node.visible: continue
				var ok := false
				for c in firm:
					if ok or absf(c.x - w.at.x) > 30.0 or absf(c.y - w.at.y) > 30.0: continue
					g.pos = Vector3(c.x, c.y, firm[c])
					g.facing = atan2(signf(w.at.x - c.x) if absf(w.at.x - c.x) >= absf(w.at.y - c.y) else 0.0, signf(w.at.y - c.y) if absf(w.at.x - c.x) < absf(w.at.y - c.y) else 0.0)
					ok = is_same(g._ware_ahead(), w)
				if ok: open_ += 1
				else: far.append([w.item, w.at])
			for w in g.wares: w.solid = false
			var free_: Dictionary = reach.call()
			for w in g.wares: w.erase("solid")
			g.pos = start
			g.facing = turned
			print("GOODS %d floor %d of %d, in reach %d, out of reach %s" % [int(g.number), firm.size(), free_.size(), open_, far])
			_done(g, "")
		"walls":                          # where does the sword clank (massan.gd _blade_meets)?  From every free cell at the edge of the map towards the edge: WALLS room side clanks/edges, and the silent ones in the north and west
			var was: Array = [g.pos, g.facing]
			var sums := {}
			var still := {"N": [], "W": [], "S": [], "E": []}
			for c: Vector2i in g.cells:
				if g.cells[c][1]: continue
				for s in [["N", Vector2i(0, -1)], ["W", Vector2i(-1, 0)], ["S", Vector2i(0, 1)], ["E", Vector2i(1, 0)]]:
					if g._floor_of(c + s[1]) != null: continue
					g.pos = Vector3(c.x * 16.0 + 8.0, c.y * 16.0 + 8.0, g.cells[c][0])
					g.facing = atan2(s[1].x, s[1].y)
					var t: Array = sums.get_or_add(s[0], [0, 0])
					t[1] += 1
					if g._blade_meets() < INF: t[0] += 1
					else: still[s[0]].append([c.x, c.y])
			g.pos = was[0]
			g.facing = was[1]
			print("WALLS %d %s silent N %s W %s" % [int(g.number) if "number" in g else 0, sums, still.N, still.W])
			_done(g, "")
		"shot":
			g.get_viewport().get_texture().get_image().save_png(OS.get_environment("LANDSTALKER_GODOT_ROBOTDIR").path_join(arg + ".png"))
			_done(g, "")
		"end":
			g.get_tree().quit()
		_:
			_done(g, "unknown ")

func _road(g, goal: Vector2i) -> Array:      # cells from where he is to the goal, [] = there is none
	var kinds: Dictionary = g.floor_kind if "floor_kind" in g else {}
	var doors: Array = g.data.get("exits", []).map(func(e): return Rect2(e.get("hole", e.zone)[0], e.get("hole", e.zone)[1], e.zone[2], e.zone[3])) if "data" in g else []
	if "data" in g: for h in g.data.get("houses", []): if h.has("cell"): doors.append(Rect2(h.cell[0] * 16.0, h.cell[1] * 16.0, 16.0, 16.0).grow(3.0))      # not into a house on the way
	var here := Vector2i(floori(g.pos.x / 16.0), floori(g.pos.y / 16.0))
	var from := {here: here}
	var tops := {}                        # bushes and stones he gets on to by a jump (walk map of the land)
	if "scape" in g and g.scape != null: for c in g.scape.walk.get(str(g.number), {}).get("set", []): if int(c[3]) != 0 and not _by_hand(g, Vector2i(int(c[0]), int(c[1]))): tops[Vector2i(int(c[0]), int(c[1]))] = true
	var line := [here] if g.cells.has(here) else []
	while not line.is_empty() and not from.has(goal):
		var c: Vector2i = line.pop_front()
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var q: Vector2i = c + d
			if from.has(q) or not g.cells.has(q) or g.cells[q][1] and not tops.has(q) or g.cells[q][0] < -40.0 or g.cells[q][0] > g.cells[c][0] + 17.0 or q != goal and (kinds.get(q, 0) in [5, 6, 7, 8] or doors.any(func(r): return r.has_point(Vector2(q) * 16.0 + Vector2(8, 8)))): continue
			if g.things.any(func(t): return t.on and not t.gone and t.half > 0.0 and t.has("node") and absf(t.pos.x - q.x * 16.0 - 8.0) < t.half + 5.0 and absf(t.pos.y - q.y * 16.0 - 8.0) < t.half + 5.0 and t.speed == 0.0 and t.pos.z + t.tall > g.cells[q][0] + 17.0): continue
			from[q] = c
			line.append(q)
	if not from.has(goal) or not g.cells.has(here):
		var best := here
		for q in from: if (q - goal).length() < (best - goal).length(): best = q
		print("robot: the way ends at %s (z %s), %d cells reached" % [best, g.cells.get(best), from.size()])
		return []
	var road := [goal]
	while road[0] != here: road.push_front(from[road[0]])
	return road

func _done(g, note: String) -> void:
	if note != "": print("robot: %s%s in room %d at (%.1f, %.1f, %.0f)" % [note, jobs[0], g.number, g.pos.x / 16.0, g.pos.y / 16.0, g.pos.z])
	jobs.pop_front()
	if note.begins_with("FAIL") and not note.contains("fight") and (strict or OS.get_environment("LANDSTALKER_GODOT_STRICT") != ""): jobs = ["say", "end"]      # a long way: the rest makes no sense
	n = 0
	stuck = 0
	_steps(g, Vector2.ZERO, 0)

var seams := []                        # [own cell, way, room beyond]
var seam_home := 0
var seam_ok := 0
func _borders(g) -> void:
	if n == 1:
		seam_home = g.number
		seam_ok = 0
		seams = []
		for c: Vector2i in g.next_cells:
			for w: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				var own = g.cells.get(c - w)
				var there = g._floor_of(c)
				if not Rect2(g.box[0], g.box[1], g.box[2] - g.box[0], g.box[3] - g.box[1]).has_point(Vector2(c - w) * 16.0 + Vector2(8, 8)): continue      # the floor of a way through a door
				if g.next_cells.has(c - w) or g.passage.has(c - w) or own == null or own[1] or there == null or there[1] or there[0] > own[0] + 0.1: continue
				if g._npc_at((c.x - w.x) * 16.0 + 8.0, (c.y - w.y) * 16.0 + 8.0, own[0], {}) == null: seams.append([c - w, w, g.next_cells[c], own[0], there[0]])
	var k := (n - 1) / 110
	if k >= seams.size():
		_done(g, "borders of %d: %d of %d ok; " % [seam_home, seam_ok, seams.size()])
		return
	var s: Array = seams[k]
	var i := (n - 1) % 110
	if i == 0:
		if g.number != seam_home: g._go_over(seam_home, Vector2.ZERO, true)
		g.pos = Vector3(s[0].x * 16.0 + 8.0, s[0].y * 16.0 + 8.0, s[3])
		g.prev_pos = g.pos
		g.vel = Vector2.ZERO
	var to := Vector2(s[1])
	if g.leaving != "" or not g.number in [seam_home, s[2]]:
		print("BORDER FAIL %d cell %s way %s: led elsewhere, %d %s" % [seam_home, s[0], s[1], g.number, g.leaving])
		n += 109 - i
		return
	if i == 36:
		s.append(int(g.number))
		if g.number != s[2]: print("BORDER FAIL %d -> %d from cell %s way %s: in %d at (%.1f, %.1f, %.0f) blocks %s" % [seam_home, s[2], s[0], s[1], g.number, g.pos.x / 16.0, g.pos.y / 16.0, g.pos.z, g._npc_at(g.pos.x + to.x * 3.0, g.pos.y + to.y * 3.0, g.pos.z, {})])
	if i == 109:
		if s[-1] == s[2] and (g.number == seam_home or s[3] > s[4]): seam_ok += 1
		elif s[-1] == s[2]: print("BORDER FAIL back %d <- %d at cell %s way %s: in %d at (%.1f, %.1f, %.0f) blocks %s" % [seam_home, s[2], s[0], s[1], g.number, g.pos.x / 16.0, g.pos.y / 16.0, g.pos.z, g._npc_at(g.pos.x - to.x * 3.0, g.pos.y - to.y * 3.0, g.pos.z, {})])
	_steps(g, (to if g.number == seam_home else Vector2.ZERO) if i < 36 else -to if i < 100 and g.number != seam_home else Vector2.ZERO, 1 if i >= 36 and i < 90 and g.number != seam_home and i % 3 == 0 else 0)

static func _by_hand(g: Node, c: Vector2i) -> bool:      # changed in the Build Mode: hand.gd says what is there
	var h = load("res://hand.gd")
	return h.all().walk.has(c + h._from(g.scape, g.number))
