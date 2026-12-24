extends Node3D
# Which way did I come from?  (user 2026-12-24: a room with four doors that all look alike; the picture of the original stands still, here he turns the camera and is lost.)
# Behind him his own dusty footprints lead in from the door he came through, and a warm light lies on its threshold.  A door in a wall that is not drawn (the near walls are left out) shows as a pale light on the floor,
# so every way out can be seen from every side.  dungeon.gd: start() when he has come in, tick() once per picture.
var g                                     # dungeon.gd
var spots: Array = []                     # [mesh, wall it belongs to, he came in here]
var prints: Array = []
static var sole: ImageTexture
static var shine: GradientTexture2D

func _pic() -> void:
	if sole: return
	var im := Image.create(32, 64, false, Image.FORMAT_RGBA8)      # a boot: sole and heel
	for y in 64:
		for x in 32:
			var a := Vector2((x - 16.5) / 11.0, (y - 21.0) / 19.0).length()
			var b := Vector2((x - 15.0) / 8.0, (y - 53.0) / 8.5).length()
			var v := maxf(1.0 - smoothstep(0.80, 1.0, a), 1.0 - smoothstep(0.75, 1.0, b))
			im.set_pixel(x, y, Color(1, 1, 1, v))
	im.generate_mipmaps()
	sole = ImageTexture.create_from_image(im)
	var c := Gradient.new()
	c.set_color(0, Color(1, 1, 1, 1))
	c.set_color(1, Color(1, 1, 1, 0))
	c.add_point(0.45, Color(1, 1, 1, 0.55))
	shine = GradientTexture2D.new()
	shine.gradient = c
	shine.fill = GradientTexture2D.FILL_RADIAL
	shine.fill_from = Vector2(0.5, 0.5)
	shine.fill_to = Vector2(1.0, 0.5)

func _flat(tex: Texture2D, size: Vector2, col: Color, at: Vector3, turn: float, light: bool) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	var q := PlaneMesh.new()
	q.size = size
	var s := StandardMaterial3D.new()
	s.albedo_texture = tex
	s.albedo_color = col
	s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED if light else BaseMaterial3D.SHADING_MODE_PER_PIXEL
	if light: s.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	s.roughness = 1.0
	s.render_priority = 1
	q.material = s
	m.mesh = q
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)
	m.position = at
	m.rotation.y = turn
	return m

func start(owner_, came: Variant) -> void:
	g = owner_
	_pic()
	for e in g.data.exits:
		var to := Vector2(e.dir[0], e.dir[1])
		var at := Vector2(e.at[0], e.at[1])
		var here: bool = came != null and e == came
		if int(e.stairs) == 0: at = _edge(at, to) + to * 13.0
		var wide: float = maxf(e.zone[2], e.zone[3]) if int(e.stairs) == 0 else 28.0
		var size := Vector2(30.0, wide + 14.0) if to.x != 0.0 else Vector2(wide + 14.0, 30.0)
		var m := _flat(shine, size, Color(1.0, 0.66, 0.28) if here else Color(0.52, 0.66, 0.92), g._at(at.x, at.y, float(e.z) + 0.55), 0.0, true)
		var side := "N" if to.y > 0 else "S" if to.y < 0 else "W" if to.x > 0 else "E"
		spots.append([m, side, here])
		if not here: continue
		var across := Vector2(-to.y, to.x)
		for k in 7:
			var p := at + to * (10.0 * k - 6.0) + across * (3.4 if k % 2 else -3.4)
			var c = g.cells.get(Vector2i(floori(p.x / 16.0), floori(p.y / 16.0)))
			if c == null or c[1] or absf(c[0] - float(e.z)) > 0.1: break
			var f := _flat(sole, Vector2(5.0, 10.0), Color(0.86, 0.74, 0.52, 0.62 * (1.0 - k / 9.0)), g._at(p.x, p.y, float(e.z) + 0.75), atan2(-to.x, -to.y) + (0.12 if k % 2 else -0.12), false)
			prints.append(f)

func _edge(at: Vector2, to: Vector2) -> Vector2:      # where the way through the wall comes out into the room
	var b: Array = g.box
	if to.x > 0: return Vector2(maxf(at.x, b[0]) if at.x < b[0] + 24.0 else at.x, at.y)
	if to.x < 0: return Vector2(minf(at.x, b[2]) if at.x > b[2] - 24.0 else at.x, at.y)
	if to.y > 0: return Vector2(at.x, maxf(at.y, b[1]) if at.y < b[1] + 24.0 else at.y)
	return Vector2(at.x, minf(at.y, b[3]) if at.y > b[3] - 24.0 else at.y)

func tick() -> void:
	var beat := 0.9 + 0.1 * sin(Time.get_ticks_msec() * 0.0022)
	for s in spots:
		var seen: float = g.walls[s[1]].seen if g.walls.has(s[1]) else 1.0
		var a: float = lerpf(0.42, 0.24, seen) if s[2] else 0.34 * (1.0 - seen)
		s[0].visible = a > 0.01
		(s[0].mesh as PlaneMesh).material.albedo_color.a = a * beat
