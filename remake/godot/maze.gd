extends "res://training.gd"
# Trial for the Greenmaze (2026-12-23, own plan, not a room of the original): rows of pines with passages one cell wide, to feel whether Nigel gets through.
# Start: godot --path remake/godot res://maze.tscn      T = pine, . = free, N = Nigel's start
const PLAN := [
	"TTTTTTTTTTTTTTTTTTTT",
	"TTTTTTTTTTTTTTTTTTTT",
	"TT....TTTTTTTT....TT",
	"TT................TT",
	"TT....TTTTTTTT....TT",
	"TT....TTTTTTTT....TT",
	"TTT.TTTTTTTTTTT.TTTT",
	"TTT.TTTTTTTTTTT.TTTT",
	"TTT.TTTTT....TT.TTTT",
	"TTT..........TT.TTTT",
	"TTT.TTTTT....TT.TTTT",
	"TTT.TTTTTT.TTTT.TTTT",
	"TTT.TTTTTT.TTTT.TTTT",
	"TT....TTTT......  TT",
	"TT....TTTTTTTTT...TT",
	"TT.N..............TT",
	"TT....TTTTTTTTT...TT",
	"TTTTTTTTTTTTTTTTTTTT",
	"TTTTTTTTTTTTTTTTTTTT"]

func _build_training() -> Array:
	var plane := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(90, 90) * CELL
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = GROUND.replace("float earth = ", "float earth = 0.0 * ")
	pm.material = m
	plane.mesh = pm
	plane.position.y = FLOOR
	world.add_child(plane)
	var items := []
	var r := RandomNumberGenerator.new()
	r.seed = 5
	for y in PLAN.size():
		for x in PLAN[y].length():
			var c: String = PLAN[y][x]
			cells[Vector2i(x, y)] = [48.0 if c == "T" else 0.0, c == "T"]
			if c == "T":
				items.append({"file": "massan_square/Pine.glb", "at": Vector2(x * 16 + 8, y * 16 + 8), "yaw": r.randf_range(0, 360)})
	return items

func _spawn_foes(_base: String) -> void:
	pass

func _arrive_here() -> void:
	for y in PLAN.size():
		var x: int = PLAN[y].find("N")
		if x >= 0:
			pos = Vector3(x * 16 + 8, y * 16 + 8, 0)
	prev_pos = pos
	target = _hero_point()

func _exits() -> void:
	pass                                  # no gates here
