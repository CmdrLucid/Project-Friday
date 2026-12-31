extends SceneTree
# godot --headless --path remake/godot --script ../tools/check_steps.gd
# Exercise the real floor queries, without NPCs, against the installed island.
const Land := preload("res://landscape.gd")
var game
var failed := 0
var tested := 0
var flat := 0
var maze := 0

func check_step(a: Vector2i, b: Vector2i, z: float) -> void:
	var start := Vector2(a) * 16.0 + Vector2(8, 8)
	var direction := Vector2(b - a)
	game.pos = Vector3(start.x, start.y, z)
	var end := start + direction * 16.0
	var walk := start + direction * 2.0
	var okay: bool = game._ground_at(walk.x, walk.y, z, false) == null
	var distance := 0.0
	var height := z
	for rise in game.JUMP_UP:
		height += rise
		var point := start + direction * minf(distance + game.SPEED, 16.0)
		if game._ground_at(point.x, point.y, height, true) != null:
			distance = minf(distance + game.SPEED, 16.0)
	for fall in game.FALL_DOWN:
		var point := start + direction * minf(distance + game.SPEED, 16.0)
		if game._ground_at(point.x, point.y, height, true) == null: break
		distance = minf(distance + game.SPEED, 16.0)
		height -= fall
		if height <= z + 16.0: break
	var landing = game._ground_at(end.x, end.y, z + 16.0, true)
	if not okay or distance < 16.0 or landing == null or absf(landing - z - 16.0) > 0.1:
		if failed < 15: print("FAIL ", game.number, " ", a, " -> ", b, " blocked ", okay, " distance ", distance, " floor ", landing, " wanted ", z+16)
		failed += 1
	tested += 1

# The approach in Ryuma used to sink into the bank at (22,41),
# making a second step that was not there in collision.
func check_approach(land) -> void:
	var mask := Image.create_empty(int(land.info.w) / 4, int(land.info.h) / 4, false, Image.FORMAT_R8)
	var surface: Image = land._terrace_surface(mask)
	var r: Array = land.info.rooms["610"]
	var base := (Vector2i(r[0], r[1]) - Vector2i(land.info.x, land.info.y)) / 4
	for y in range(40 * 4, 42 * 4):
		for x in range(18 * 4, 24 * 4):
			var top := 32.0 if x < 20 * 4 else 16.0
			if absf(surface.get_pixelv(base + Vector2i(x, y)).r - float(r[2]) - top) > 0.1:
				printerr("Broken approach in Ryuma at ", x, ",", y)
				failed += 1
				return

func _initialize() -> void:
	game = load("res://route.gd").new()
	game.assets_base = preload("res://where.gd").assets()
	game.scape = Land.of(610, game.assets_base)
	check_approach(game.scape)
	game.journey = {"flags":{"0.0":true, "2.4":true}}
	var steps = JSON.parse_string(FileAccess.get_file_as_string("res://rooms/jump_steps.json"))
	for key in steps:
		var n := int(key)
		game.number = n
		game.scape.off = game.scape.shift(n) + game.scape.off
		game.cells = game._book(n).cells
		var floor := {}
		for row in steps[key]:
			if row.size() == 3: floor[Vector2i(row[0], row[1])] = float(row[2])
		var before := tested
		var raw := {}
		for c in JSON.parse_string(FileAccess.get_file_as_string(game.assets_base.path_join("rooms/room%d_cells.json" % n))).cells:
			if int(c[3]) == 0: raw[Vector2i(c[0], c[1])] = float(c[2]) * 16.0
		for a in floor:
			for dir in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
				var b: Vector2i = a + dir
				if raw.get(b) == floor[a] and game.cells.has(b) and not game.cells[b][1] and not game.cells[a][1]:
					var start := Vector2(a) * 16.0 + Vector2(8, 8)
					var z: float = floor[a]
					for i in range(1, 17):
						var point := start + Vector2(dir) * i
						game.pos = Vector3(point.x-dir.x, point.y-dir.y, z)
						var ground = game._ground_at(point.x, point.y, z, false)
						if ground == null:
							if flat < 15: print("FLAT ", n, " ", a, " -> ", b, " step ", i, " at ", z, " to ", game.cells[b])
							flat += 1
							break
						z = ground
				if floor.get(b) != floor[a] + 16.0: continue
				if game.cells[a][1] or game.cells[b][1]: continue
				check_step(a, b, floor[a])
		if n >= 556 and n <= 573: maze += tested - before
		if n in [610, 592, 183]: print(n, " tested ", tested-before)
	print("Greenmaze steps ", maze)
	print("Steps ", tested, " failures ", failed)
	print("Flat warnings ", flat)
	game.focus.free()
	game.free()
	quit(1 if failed or flat or not maze else 0)
