extends SceneTree
# Godot --headless --path remake/godot --script ../tools/check_firs.gd
func _initialize() -> void:
	var game = load("res://route.gd").new()
	game.assets_base = preload("res://where.gd").assets()
	var land = preload("res://landscape.gd").of(560, game.assets_base)
	game.scape = land
	var failed := 0
	var seen := {}
	var closed := 0
	var rows = JSON.parse_string(FileAccess.get_file_as_string("res://rooms/maze_firs.json"))
	for key in rows:
		var n := int(key)
		game.number = n
		land.off = land.shift(n) + land.off
		var base := Vector2i(land.off.x, land.off.y) / 16
		game.cells = game._book(n).cells
		for run in rows[key]:
			for x in range(int(run[1]), int(run[2])+1):
				var k := Vector2i(x, run[0])
				if not land.fir_at(k + base): continue
				var p := k * 16 + Vector2i(8, 8)
				game.pos = Vector3(p.x, p.y, 0.0)
				if not game.cells[k][1] or game._ground_at(p.x, p.y, 500.0, true) != null:
					print("OPEN ", n, " ", k)
					failed += 1
				closed += 1
	for tree in land.info.plants.pine:
		var k := Vector2i(floori(tree[0]/16.0), floori(tree[1]/16.0))
		if not land.maze_firs.has(k): continue
		var sink: float = land.lies(tree[0]-land.off.x, tree[1]-land.off.y) + land.off.z - tree[2]
		if seen.has(k) or absf(sink - 1.5) > 0.01 or tree[0] != k.x*16+8 or tree[1] != k.y*16+8:
			print("ROOT ", k, " ", sink)
			failed += 1
		seen[k] = true
	print("Greenmaze firs ", closed, " unique ", seen.size(), " failures ", failed)
	game.focus.free()
	game.free()
	quit(1 if failed or not closed or closed != seen.size() else 0)
