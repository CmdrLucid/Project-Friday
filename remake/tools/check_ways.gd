extends SceneTree
# godot --headless --path remake/godot --script ../tools/check_ways.gd
# Is the drawn ground as wide as the way?  (user 2027-01-01: 'Der Weg noch duenner in der Mitte', the join of 610 with the road north of it.)
# NECK = at a way out of a room: the level ground across the way, measured every 4 units from 14 cells inside to 14 cells outside; a place
#        that is narrower by a cell and a half than what comes before AND after it.  Width counts up to 6 cells to each side.
# GONE = a cell he can walk on of which a quarter or more has no ground (things he walks on, bridges, have none at all: not counted).
# Writes the places to WAYS_OUT (json).
const Land := preload("res://landscape.gd")
const FAR := 14
var surface: Image
var info: Dictionary
func at(p: Vector2) -> float:      # drawn height in the world, units
	var x := clampi(int((p.x - info.x) / 4.0), 0, surface.get_width() - 1)
	var y := clampi(int((p.y - info.y) / 4.0), 0, surface.get_height() - 1)
	return surface.get_pixel(x, y).r
func _initialize() -> void:
	var game = load("res://route.gd").new()
	game.assets_base = preload("res://where.gd").assets()
	game.scape = Land.of(610, game.assets_base)
	game.journey = {"flags": {"0.0": true, "2.4": true}}
	var land = game.scape
	info = land.info
	var mask := Image.create_empty(int(info.w) / 4, int(info.h) / 4, false, Image.FORMAT_R8)
	surface = land._terrace_surface(mask)
	var out := {"neck": [], "gone": []}
	var seen := {}
	var joins := {}
	var rooms: Array = info.rooms.keys()
	rooms.sort_custom(func(a, b): return int(a) < int(b))
	for key in rooms:
		var n := int(key)
		if not FileAccess.file_exists(game.assets_base.path_join("rooms/out%d.json" % n)): continue
		game.number = n
		land.off = land.shift(n) + land.off
		var book: Dictionary = game._book(n)
		var r: Array = info.rooms[key]
		var base := Vector2(r[0], r[1])
		# ways out
		for e in book.data.exits:
			if not info.rooms.has(str(int(e.to))) or e.get("door", false): continue
			var dir := Vector2(e.dir[0], e.dir[1])
			if dir.length() < 0.5: continue
			var side := Vector2(-dir.y, dir.x)
			var mid := Vector2(e.at[0], e.at[1]) + base
			var tag := Vector2i(mid / 48.0)
			if joins.has(tag): continue
			joins[tag] = true
			var wide := []
			var ends := []
			var centre := mid
			for s in range(-FAR * 4, FAR * 4 + 1):
				var c: Vector2 = mid + dir * s * 4.0
				# the walk map tells how high the way is there
				var cell := Vector2i(floori((c.x - base.x) / 16.0), floori((c.y - base.y) / 16.0))
				var z = null
				for w in [0, 1, -1]:
					var q = book.cells.get(cell + Vector2i(side) * w)
					if q != null and not q[1]:
						z = float(q[0]) + float(r[2])
						break
				if z == null:
					wide.append(-1.0)
					ends.append([])
					continue
				var l := 0
				while l < 24 and absf(at(c - side * (l * 4.0 + 2.0)) - z) < 9.0: l += 1
				var m := 0
				while m < 24 and absf(at(c + side * (m * 4.0 + 2.0)) - z) < 9.0: m += 1
				wide.append((l + m) * 4.0)
				ends.append([l, m])
			var worst := 0.0
			var place := 0
			for i in range(6, wide.size() - 6):
				if wide[i] < 0.0: continue
				var before := 0.0
				var after := 0.0
				for j in range(i - 16, i - 3): if j >= 0: before = maxf(before, wide[j])
				for j in range(i + 4, i + 17): if j < wide.size(): after = maxf(after, wide[j])
				var less: float = minf(before, after) - wide[i]
				if less > worst:
					worst = less
					place = i
			if OS.get_environment("WAYS_SHOW") == "%d" % n: print("PROFILE %d -> %d at %s dir %s: %s" % [n, int(e.to), e.at, e.dir, " ".join(wide.map(func(v): return str(int(v))))])      # test aid: the widths at the ways out of this room
			if worst >= 24.0:
				var c: Vector2 = (mid + dir * (place - FAR * 4) * 4.0 - base) / 16.0
				print("NECK %d -> %d at %.1f,%.1f: %d units wide, %d less than on both sides" % [n, int(e.to), c.x, c.y, int(wide[place]), int(worst)])
				out.neck.append([n, int(e.to), snappedf(c.x, 0.1), snappedf(c.y, 0.1), wide[place], worst])
		# ground under every cell
		for k in book.cells:
			if book.cells[k][1]: continue
			var world: Vector2i = k + Vector2i(roundi(base.x / 16.0), roundi(base.y / 16.0))
			if seen.has(world): continue
			seen[world] = true
			var z: float = float(book.cells[k][0]) + float(r[2])
			var miss := 0
			for j in 4:
				for i in 4: if at(Vector2(world) * 16.0 + Vector2(i, j) * 4.0 + Vector2(2, 2)) < z - 7.0: miss += 1
			if miss >= 4 and miss < 15: out.gone.append([n, k.x, k.y, miss])
	var per := {}
	for g in out.gone: per[g[0]] = per.get(g[0], 0) + 1
	print("check_ways: %d joins, %d necks; cells with a quarter or more missing %d: %s" % [joins.size(), out.neck.size(), out.gone.size(), per])
	var to := OS.get_environment("WAYS_OUT")
	if to != "": FileAccess.open(to, FileAccess.WRITE).store_string(JSON.stringify(out))
	game.focus.free()
	game.free()
	quit()
