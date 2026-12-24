extends "res://dungeon.gd"
# MIR TOWER, rooms 750..784 (area "mir": remake/lib/areas/__init__.py; facts and state: remake/lib/areas/mir.md).

func _init() -> void:
	forms[-1] = "mir_things/Torch"

# ---- light: blue night, warm torches --------------------------------------------------------------------------------------------------------------------------------
func _build_environment() -> void:
	super()
	var low := 1e9
	for c in data.cells: low = minf(low, float(c[2]) * 16.0)
	for n in get_children():
		if n is WorldEnvironment:
			var e: Environment = n.environment
			e.background_color = Color(0.004, 0.006, 0.014)
			e.ambient_light_color = Color(0.66, 0.76, 0.96)
			e.ambient_light_energy = 0.44
			e.fog_enabled = true                # the pits go down into the dark
			e.fog_light_color = e.background_color
			e.fog_density = 0.0
			e.fog_height = _at(0, 0, low - 22.0).y / CELL
			e.fog_height_density = 0.42
		elif n is DirectionalLight3D:
			n.light_color = Color(0.82, 0.90, 1.0)
			n.light_energy = 0.75

func _build_training() -> Array:
	var items := super()
	for k in data.runs.size():             # torches belong to their wall: they go when it goes
		pass
	for d in data.decor:
		if d[0] != "torch": continue
		var n := _model(assets_base, {"file": "mir_things/Torch.glb"})
		if n == null: break
		var along: float = d[3]
		n.position = _at(along, d[2] * 16.0, d[4]) if d[1] == "N" else _at(d[2] * 16.0, along, d[4])
		n.rotation.y = 0.0 if d[1] == "N" else PI / 2
		world.add_child(n)
		var w = null
		var part := {}
		for r in data.runs:                  # Wall names count the runs of a side (recipes/areas/mir.py)
			part[r[0]] = int(part.get(r[0], 0)) + 1
			if r[0] == d[1] and int(r[1]) == int(d[2]) and along >= r[2] * 16.0 and along <= r[3] * 16.0:
				w = walls.get(r[0] + (str(part[r[0]]) if part[r[0]] > 1 else ""))
		if w != null:
			for m in _meshes(n): w.parts.append(m)
	return items
