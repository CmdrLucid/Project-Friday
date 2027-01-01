extends Node3D
# Down the waterfall (426, start of the game; user 2026-12-24: 'der Fall vom Wasserfall runter ist noch nicht gut').  The raft comes over the edge of the cliff, tips, he loses his footing and
# falls beside it, legs and arms going, the camera falls with him; only the raft hits the pool. He lands directly on the path.
# route.gd calls step() once per pass and draw() once per picture; everything follows from the time t in passes, so both agree.  Lengths are units of the height map.
const LIP := Vector3(246, 400, 322)       # where the water leaves the cliff
const TIP := 34.0                         # passes until the raft tips over
const HIT := 128.0                        # the raft reaches the pool
const DOWN := 144.0                       # he hits the path, already face down
const REST := 166.0
const FREE := 300.0                       # the camera is the game's own again
var g                                     # route.gd
var lies := Vector2.ZERO
var raft: Node3D
var size := Vector3.ONE
var faces: Array = []
var trail: CPUParticles3D
var from_cam := Transform3D.IDENTITY

func start(owner_, lies_at: Vector2) -> void:
	g = owner_
	lies = lies_at
	raft = g._model(g.assets_base, {"file": "nole_things/Raft.glb"})
	if raft: g.world.add_child(raft)
	size = g.hero.scale
	for m in g.hero.find_children("*", "MeshInstance3D", true, false):
		var k: int = m.find_blend_shape_by_name("Gasp") if m.mesh is ArrayMesh else -1
		if k >= 0: faces.append([m, k])
	trail = _drops(90, 0.9, 10.0, 40.0, 0.9)
	trail.one_shot = false
	trail.gravity /= g.CELL                       # the drops he loses stay behind in the air: no local places, so their lengths are those of the picture
	trail.scale_amount_min /= g.CELL
	trail.scale_amount_max /= g.CELL
	trail.emitting = true
	step(0)

# ---- where everything is at the time t ---------------------------------------------------------------------------------
func _fall(t: float) -> float:             # how deep below the edge
	var s := clampf((t - TIP) / (HIT - TIP), 0.0, 1.0)
	return LIP.z * (0.12 * s + 0.88 * s * s)

func him(t: float) -> Vector3:
	if t < TIP:                               # he rides on the raft over the edge
		return Vector3(lerpf(LIP.x - 34.0, LIP.x + 10.0, t / TIP), LIP.y, LIP.z + 8.0)
	var u := clampf((t - TIP) / (DOWN - TIP), 0.0, 1.0)
	var edge := Vector2(LIP.x + 10.0, LIP.y)
	var path := edge.lerp(lies, u)
	return Vector3(path.x, path.y, (LIP.z + 8.0) * (1.0 - u * u))

func _turn(t: float) -> Basis:
	var tilt := smoothstep(TIP - 16.0, TIP + 4.0, t)
	var loose := smoothstep(TIP, TIP + 24.0, t)
	var settle := 1.0 - smoothstep(DOWN - 26.0, DOWN, t)
	var pitch := (0.27 * tilt - 0.55 * loose + 0.7 * smoothstep(TIP + 36.0, DOWN - 16.0, t)) * settle
	var roll := 0.21 * sin((t - TIP) * 0.09) * loose * settle
	return Basis(Vector3.UP, g.facing) * Basis(Vector3.RIGHT, pitch) * Basis(Vector3.BACK, roll)

# Once per pose, after the base clip. Reach for balance, kick, then brace for impact.
func pose(t: float) -> void:
	var w := smoothstep(TIP - 12.0, TIP + 12.0, t) * (1.0 - smoothstep(DOWN - 29.0, DOWN - 9.0, t))
	if w <= 0.0: return
	var sk: Skeleton3D = g.skel
	for side in [".L", ".R"]:
		var sign_ := 1.0 if side == ".L" else -1.0
		var beat := sign_ * sin((t - TIP) * 0.19)
		var arm := sk.find_bone("Upper arm" + side)
		var parent := sk.get_bone_global_pose(sk.get_bone_parent(arm)).basis
		var reach := Quaternion((parent.inverse() * Vector3.BACK).normalized(), sign_ * (1.38 + 0.52 * beat) * w)
		sk.set_bone_pose_rotation(arm, reach * sk.get_bone_pose_rotation(arm))
		g._pitch_limb(arm, -0.46 * w)
		g._pitch_limb(sk.find_bone("Thigh" + side), (-0.35 + 0.48 * beat) * w)
		g._pitch_limb(sk.find_bone("Shin" + side), (0.83 - 0.35 * beat) * w)
	g._pitch_limb(sk.find_bone("Head"), 0.36 * w)

func step(t: int) -> void:
	var p := him(t)
	g.prev_pos = him(maxf(t - 1.0, 0.0))
	g.pos = p
	g.vel = Vector2.ZERO
	g.facing = PI / 2
	g.grounded = t >= int(DOWN)
	# The prone clip takes 30 passes to touch down.
	g.lying = "Stand" if t < DOWN - 29.0 else "Death"
	if t == int(TIP) - 6: g._play("fall")
	elif t == int(HIT):
		_splash(Vector3(LIP.x + 8.0, LIP.y - 4.0, 2.0))
	elif t == int(DOWN):
		trail.emitting = false
		g._play("land")
		g.shake = 0.05
		g.shake_t = 0.0
		var d = g.Impact.Dust.new()
		g.world.add_child(d)
		d.start(g._at(lies.x, lies.y, 1.0), RandomNumberGenerator.new())
	elif t == int(FREE) - 1: queue_free()

func draw(t: float) -> void:
	var p := him(t)
	var b := _turn(t)
	var mid := Vector3(0, 13.0, 0)                 # he turns about his middle, not about his feet
	var foot: Vector3 = g._at(p.x, p.y, p.z)
	g.hero.transform = Transform3D(b.scaled(size), foot + mid - b * mid)
	for f in faces: f[0].set_blend_shape_value(f[1], smoothstep(TIP - 12.0, TIP + 4.0, t) * (1.0 - smoothstep(DOWN - 20.0, DOWN, t)))
	trail.position = foot + mid
	trail.visible = t > TIP
	if raft:
		var s := maxf(t - TIP, 0.0)
		var tip := -1.45 * smoothstep(0.0, 40.0, s) - 0.05 * sin(s * 0.13)
		var z := LIP.z - _fall(t + 2.0) if t < HIT else -14.0 * smoothstep(HIT + 4.0, HIT + 60.0, t) + 5.0 * absf(sin((t - HIT) * 0.09)) * exp(-(t - HIT) / 26.0)
		if t >= HIT: tip = lerpf(-1.45, -0.25, smoothstep(HIT, HIT + 16.0, t))
		raft.position = g._at(him(minf(t, TIP)).x - 2.0 * smoothstep(0.0, 30.0, s), LIP.y - 4.0 * smoothstep(0.0, 60.0, s), z)
		raft.basis = Basis(Vector3.BACK, tip) * Basis(Vector3.UP, PI / 2 + 0.25 * sin(s * 0.02))
		raft.visible = t < HIT + 60.0
	# the camera: above the edge, down with him a little later than he, at last over the path
	var down := smoothstep(TIP - 4.0, TIP + 34.0, t)
	var end := smoothstep(DOWN - 20.0, DOWN + 6.0, t)
	var late := him(maxf(t - 5.0 * down * (1.0 - end), 0.0))
	var aim := Vector3(lerpf(LIP.x + 6.0, late.x, down), late.y, maxf(late.z + 14.0, 26.0))
	aim = aim.lerp(Vector3(lies.x - 12.0, lies.y, 16.0), end)
	var yaw := lerpf(lerpf(38.0, 46.0, down), 62.0, smoothstep(DOWN, REST + 30.0, t))
	var pitch := lerpf(lerpf(-14.0, -38.0, down), -24.0, end)
	var far := lerpf(lerpf(8.5, 10.5, down), 12.5, end)
	var e := Basis.from_euler(Vector3(deg_to_rad(pitch), deg_to_rad(yaw), 0))
	var own: Transform3D = g.cam.global_transform
	var at := Transform3D(e, Vector3(aim.x - g.ORIGIN.x, g.FLOOR + aim.z, aim.y - g.ORIGIN.y) / g.CELL + e * Vector3(0, 0, far))
	if t > DOWN and t < DOWN + 16.0: at.origin += e * Vector3(sin(t * 2.3), cos(t * 1.9), 0) * 0.07 * (1.0 - (t - DOWN) / 16.0)
	g.cam.global_transform = at.interpolate_with(own, smoothstep(REST + 20.0, FREE, t))
	if g.dof: g.dof.dof_blur_far_distance = lerpf(60.0, g.dof.dof_blur_far_distance, smoothstep(REST + 20.0, FREE, t))
	if t >= DOWN: g.cam_z = 0.0

# ---- water -------------------------------------------------------------------------------------------------------------
func _drops(many: int, long: float, slow: float, fast: float, big: float) -> CPUParticles3D:
	var c := CPUParticles3D.new()
	var m := SphereMesh.new()
	m.radius = 0.5
	m.height = 1.25
	m.radial_segments = 7
	m.rings = 4
	var s := StandardMaterial3D.new()
	s.albedo_color = Color(0.86, 0.95, 1.0, 0.85)
	s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	s.roughness = 0.05
	s.emission_enabled = true
	s.emission = Color(0.30, 0.42, 0.50)
	m.material = s
	c.mesh = m
	c.amount = many
	c.lifetime = long
	c.lifetime_randomness = 0.4
	c.emitting = false
	c.local_coords = big != 0.9
	c.one_shot = true
	c.explosiveness = 0.0
	c.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	c.emission_sphere_radius = 7.0
	c.direction = Vector3.UP
	c.spread = 180.0
	c.initial_velocity_min = slow
	c.initial_velocity_max = fast
	c.gravity = Vector3(0, -150, 0)
	c.scale_amount_min = 0.6 * big
	c.scale_amount_max = 1.7 * big
	c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	g.world.add_child(c)
	return c

func _splash(at: Vector3) -> void:
	for ring in [[150, 34.0, 95.0, 175.0, 1.8], [110, 66.0, 60.0, 130.0, 1.3]]:      # a column in the middle, a crown round it
		var c := _drops(ring[0], 1.25, ring[2], ring[3], ring[4])
		c.position = g._at(at.x, at.y, at.z)
		c.explosiveness = 0.93
		c.emission_sphere_radius = 9.0
		c.spread = ring[1]
		c.gravity = Vector3(0, -250, 0)
		c.emitting = true
		c.finished.connect(c.queue_free)
	var mist := _drops(34, 1.5, 22.0, 62.0, 1.0)      # soft white clouds that rise and melt away
	var q := QuadMesh.new()
	q.size = Vector2(20, 20)
	var s := StandardMaterial3D.new()
	var tex := GradientTexture2D.new()
	var col := Gradient.new()
	col.set_color(0, Color(1, 1, 1, 0.75))
	col.set_color(1, Color(1, 1, 1, 0.0))
	tex.gradient = col
	tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.5)
	tex.fill_to = Vector2(1.0, 0.5)
	s.albedo_texture = tex
	s.albedo_color = Color(0.95, 0.98, 1.0, 0.7)
	s.vertex_color_use_as_albedo = true
	s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	s.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	s.billboard_keep_scale = true
	q.material = s
	mist.mesh = q
	mist.position = g._at(at.x, at.y, at.z + 6.0)
	mist.explosiveness = 0.85
	mist.spread = 75.0
	mist.gravity = Vector3(0, -8, 0)
	mist.damping_min = 25.0
	mist.damping_max = 40.0
	var fade := Gradient.new()
	fade.set_color(0, Color(1, 1, 1, 0.9))
	fade.set_color(1, Color(1, 1, 1, 0.0))
	mist.color_ramp = fade
	var grow := Curve.new()
	grow.max_value = 2.0
	grow.add_point(Vector2(0, 0.5))
	grow.add_point(Vector2(1, 1.8))
	mist.scale_amount_curve = grow
	mist.emitting = true
	mist.finished.connect(mist.queue_free)

# The brook on the cliff the raft comes out of (ours: the original never shows the top)
static func brook(r, into: Node3D, by: Vector3) -> void:      # into = what it hangs under, by = where the room lies seen from the present one
	var back := Vector3.ZERO if into == r.world else -(into.get_parent() as Node3D).position
	for part in [[24.0, 320.35, "bank"], [16.5, 320.7, "flow_brook"]]:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var rows := []
		for i in 25:
			var x := 244.0 - 8.0 * i
			var y := 400.0 + 13.0 * sin(i * 0.42) * smoothstep(1.0, 9.0, float(i))
			var w: float = part[0] * (1.0 + 0.10 * sin(i * 1.7) * smoothstep(1.0, 5.0, float(i)))
			rows.append([r._at(x + by.x, y - w + by.y, part[1] + by.z), r._at(x + by.x, y + w + by.y, part[1] + by.z)])
		for i in 24:
			for k in [[i, 0], [i, 1], [i + 1, 0], [i, 1], [i + 1, 1], [i + 1, 0]]:
				st.set_normal(Vector3.UP)
				st.set_uv(Vector2(1.0, 0.5))      # flow.gd: the way the water runs
				st.add_vertex(rows[k[0]][k[1]])
		var m := MeshInstance3D.new()
		var mat := StandardMaterial3D.new()
		mat.resource_name = part[2]
		mat.albedo_color = Color(0.42, 0.33, 0.19)
		mat.roughness = 1.0
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		st.set_material(mat)
		m.mesh = st.commit()
		var n := Node3D.new()
		n.add_child(m)
		into.add_child(n)
		n.position = back
		if part[2] != "bank":
			r.Flow.fit(n)
			var deep := Shader.new()              # it lies on the lawn, there is no bed under it: as if it were deep, else it is nothing but foam
			deep.code = r.Flow.SEA.replace("float deep = max(0.0, at.y - behind.y);", "float deep = 12.0;")
			var w := ShaderMaterial.new()
			w.shader = deep
			for q in [["deep_c", Color(0.04, 0.27, 0.47)], ["mid_c", Color(0.12, 0.43, 0.62)], ["swell_c", Color(0.18, 0.50, 0.66)], ["glint_c", Color(0.50, 0.86, 1.0)], ["calm", 0.05], ["current", 26.0]]: w.set_shader_parameter(q[0], q[1])
			m.set_surface_override_material(0, w)
	for q in [[50, 372, 1.1], [44, 392, 1.25], [40, 412, 1.15], [48, 432, 1.0], [66, 366, 0.85], [62, 446, 0.95], [82, 442, 0.8]]:      # it comes out of the wood
		var t = r._model(r.assets_base, {"file": "massan_square/Pine.glb"})
		if t:
			into.add_child(t)
			t.position = r._at(q[0] + by.x, q[1] + by.y, 320.0 + by.z) + back
			t.rotation.y = q[0]
			t.scale = Vector3.ONE * q[2]
