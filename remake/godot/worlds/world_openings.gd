extends "res://openings.gd"
# Cave mouths of an own world (2027-01-02, user: a way into a dungeon without a house): cut into the rock of the land exactly as on the island (openings.gd), but they can be set, taken away and the land round them changed while the editor is open.
# A mouth is a thing of the world, file MOUTH: x, y = the middle of its cell INSIDE the rock, the height of its threshold over the sea, turn (0 looks south, 90 east, 180 north, 270 west).
const World := preload("res://worlds/world.gd")
const MOUTH := "opening/Cave_Mouth.glb"      # no file: world_play.gd _model makes what hangs at the cursor and the picture of its card
const HALF := 12.0
const TALL := 44.0
const ROCK := 48.0                       # so high the rock must be over the threshold
const OUT := [Vector2i(0, 1), Vector2i(1, 0), Vector2i(0, -1), Vector2i(-1, 0)]
var made := {}                           # what it is and how the land lies round it -> its way in

func _init(l) -> void:
	super(l)
	if cut_ground == null: _materials()
static func fits(w: World, front: Vector2i, turn: float) -> bool:      # a mouth in the rock behind this cell
	var out: Vector2i = OUT[posmod(roundi(turn / 90.0), 4)]
	var side := Vector2i(out.y, out.x)
	if not w.inside(front) or w.wet(front): return false
	var z := w.level(front)
	for deep in range(1, 4):
		for s in [-1, 0, 1]:
			var c: Vector2i = front - out * deep + side * s
			if not w.inside(c) or w.level(c) < z + ROCK - 0.5: return false
	return true
static func place(w: World, c: Vector2i, turn: float) -> Dictionary:      # the mouth for the cell under the cursor (before the rock, or on its edge): {} = no rock wall there; the chosen facing first, then the others
	for k in [0, 90, 270, 180]:
		var t := fposmod(snappedf(turn, 90.0) + k, 360.0)
		var out: Vector2i = OUT[posmod(roundi(t / 90.0), 4)]
		for front in [c, c + out]: if fits(w, front, t): return {"cell": front - out, "turn": t, "z": w.level(front)}
	return {}
static func stands(w: World, q: Array) -> bool:      # is its rock still there, and the land before it as high as its threshold?
	var front: Vector2i = World.cell_of(q[1], q[2]) + OUT[posmod(roundi(q[4] / 90.0), 4)]
	return fits(w, front, q[4]) and absf(w.level(front) - q[3]) < 1.0
func lay(mouths: Array) -> void:         # these are in the land now
	var w: World = land.w
	holes.clear()
	var keep := {}
	for q in mouths:
		if holes.size() >= MOST or not stands(w, q): continue
		var k := posmod(roundi(q[4] / 90.0), 4)
		var h := [Vector3(q[1] + OUT[k].x * 8.0, q[3], q[2] + OUT[k].y * 8.0), k, HALF, TALL]
		holes.append(h)
		var c := World.cell_of(q[1], q[2])
		var key := str(h) + str(w.part(w.high, Rect2i(c - Vector2i(4, 4), Vector2i(9, 9)).intersection(Rect2i(Vector2i.ZERO, w.size)))).md5_text()
		keep[key] = made[key] if made.has(key) else _way_in(h, way)
	for key in made: if not keep.has(key): made[key].queue_free()
	made = keep
	_tell_holes()
	for k in land.shown:                  # the pieces of ground that lie there already
		if land.shown[k] != null: land.shown[k].material_override = of(Vector2(land.info.x, land.info.y) + Vector2(k.y, k.z) * land.TILE, land.TILE * land.FINE[k.x][1])
static func picture() -> Node3D:         # for the cursor and the card: the outline of the mouth, dark inside
	var st := SurfaceTool.new()
	var mesh := ArrayMesh.new()
	for part in 2:
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(0.015, 0.013, 0.012) if part == 0 else Color(0.66, 0.50, 0.33)
		mat.roughness = 1.0
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		st.set_material(mat)
		var line := [Vector2(-HALF, 0)]
		for i in 13: line.append(Vector2(-HALF * cos(PI * i / 12.0), TALL - HALF + HALF * sin(PI * i / 12.0)))
		line.append(Vector2(HALF, 0))
		for i in line.size() - 1:
			var a: Vector2 = line[i]
			var b: Vector2 = line[i + 1]
			if part == 0: for v in [Vector2(0, 0), a, b]: st.add_vertex(Vector3(v.x, v.y, 9.0))
			else:
				var oa := a + (a - Vector2(0, minf(a.y, TALL - HALF))).normalized() * 5.0
				var ob := b + (b - Vector2(0, minf(b.y, TALL - HALF))).normalized() * 5.0
				for v in [a, oa, b, b, oa, ob]: st.add_vertex(Vector3(v.x, v.y, 10.5))
				for v in [Vector3(oa.x, oa.y, 10.5), Vector3(oa.x, oa.y, 2), Vector3(ob.x, ob.y, 10.5), Vector3(ob.x, ob.y, 10.5), Vector3(oa.x, oa.y, 2), Vector3(ob.x, ob.y, 2)]: st.add_vertex(v)
		st.generate_normals()
		st.commit(mesh)
	var m := MeshInstance3D.new()
	m.mesh = mesh
	var n := Node3D.new()
	n.add_child(m)
	return n
