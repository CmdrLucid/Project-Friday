extends SceneTree
# godot --headless --path remake/godot --script ../tools/check_edges.gd
# Every step of the original between two cells he can stand on, against the
# island as it is loaded: does he have to jump there, and is the drawn ground
# flat up to the edge?  One line a room: rises = pairs of cells one level
# apart, soft = he walks up without a jump, high = two levels or more and yet
# he walks up, round = cells at an edge whose drawn top is off by more than 4
# units.  Writes places to EDGES_OUT (json).
const Land := preload("res://landscape.gd")
const SIDES := [Vector2i.RIGHT, Vector2i.DOWN, Vector2i.LEFT, Vector2i.UP]
func _initialize() -> void:
	var game = load("res://route.gd").new()
	game.assets_base = preload("res://where.gd").assets()
	game.scape = Land.of(610, game.assets_base)
	game.journey = {"flags": {"0.0": true, "2.4": true}}
	var land = game.scape
	var info: Dictionary = land.info
	var mask := Image.create_empty(int(info.w) / 4, int(info.h) / 4, false, Image.FORMAT_R8)
	var surface: Image = land._terrace_surface(mask)
	var out := {}
	var sum := [0, 0, 0, 0, 0]
	var rooms: Array = info.rooms.keys()
	rooms.sort_custom(func(a, b): return int(a) < int(b))
	for key in rooms:
		var n := int(key)
		var file: String = game.assets_base.path_join("rooms/room%d_cells.json" % n)
		if not FileAccess.file_exists(file): continue
		game.number = n
		land.off = land.shift(n) + land.off
		game.cells = game._book(n).cells
		var raw := {}
		for c in JSON.parse_string(FileAccess.get_file_as_string(file)).cells:
			if int(c[3]) == 0: raw[Vector2i(c[0], c[1])] = float(c[2]) * 16.0
		var ground := {}
		var room = JSON.parse_string(FileAccess.get_file_as_string(game.assets_base.path_join("rooms/out%d.json" % n)))
		for c in room.ground: ground[Vector2i(c[0], c[1])] = [c[2], float(c[3]) * 16.0]
		for c in room.get("soft", []): raw.erase(Vector2i(c[0], c[1]))      # flowers he wades through
		var r: Array = info.rooms[key]
		var base := (Vector2i(r[0], r[1]) - Vector2i(info.x, info.y)) / 4
		var rises := 0
		var soft := []
		var high := []
		var round := []
		var at_edge := {}
		for a in raw:
			if not ground.has(a) or ground[a][1] != raw[a] or not ground[a][0] in ["g", "d", "r"]: continue
			for dir in SIDES:
				var b: Vector2i = a + dir
				if not raw.has(b) or not ground.has(b) or ground[b][1] != raw[b] or not ground[b][0] in ["g", "d", "r"]: continue
				var d: float = raw[b] - raw[a]
				if absf(d) < 15.0: continue
				at_edge[a] = true
				if d < 0.0 or not game.cells.has(a) or not game.cells.has(b) or game.cells[a][1] or game.cells[b][1]: continue
				rises += 1
				var z: float = raw[a]
				var start := Vector2(a) * 16.0 + Vector2(8, 8)
				var up := true
				for i in range(1, 17):
					var p := start + Vector2(dir) * i
					game.pos = Vector3(p.x - dir.x, p.y - dir.y, z)
					var f = game._ground_at(p.x, p.y, z, false)
					if f == null:
						up = false
						break
					z = f
				if up: (soft if d < 17.0 else high).append([a.x, a.y, b.x, b.y, d])
		for a in at_edge:
			var worst := 0.0
			for j in 4:
				for i in 4: worst = maxf(worst, absf(surface.get_pixelv(base + a * 4 + Vector2i(i, j)).r - float(r[2]) - raw[a]))
			if worst > 4.0: round.append([a.x, a.y, snappedf(worst, 0.1)])
		if rises > 0 or not round.is_empty(): print("%4d rises %3d soft %3d high %3d edge cells %3d round %3d" % [n, rises, soft.size(), high.size(), at_edge.size(), round.size()])
		out[key] = {"soft": soft, "high": high, "round": round}
		var v := [rises, soft.size(), high.size(), at_edge.size(), round.size()]
		for i in 5: sum[i] += v[i]
	print("check_edges: rises %d, soft %d, high %d, edge cells %d, round %d" % sum)
	var to := OS.get_environment("EDGES_OUT")
	if to != "": FileAccess.open(to, FileAccess.WRITE).store_string(JSON.stringify(out))
	game.focus.free()
	game.free()
	quit()
