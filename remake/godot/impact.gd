extends Node3D
# What a hit throws off (fight feel, 2026-12-22): a soft flash and some sparks away from the blade, gone after LIFE passes.
# Everything follows from the time since the hit; it goes on while the place is frozen (training.gd).
const LIFE := 15.0
const COUNT := 11

class Burst extends Node3D:
	var t := 99.0
	var power := 1.0
	var sparks := MultiMesh.new()
	var ways: Array[Vector3] = []
	var sizes: Array[float] = []
	var flash: MeshInstance3D
	var flash_mat: StandardMaterial3D

	func _init() -> void:
		var drop := SphereMesh.new()      # long thin drops, round like the rest of the world
		drop.radius = 0.5
		drop.height = 1.0
		drop.radial_segments = 8
		drop.rings = 4
		sparks.transform_format = MultiMesh.TRANSFORM_3D
		sparks.mesh = drop
		sparks.instance_count = COUNT
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_color = Color(1.9, 1.55, 0.85)
		var inst := MultiMeshInstance3D.new()
		inst.multimesh = sparks
		inst.material_override = m
		inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		inst.custom_aabb = AABB(Vector3.ONE * -60.0, Vector3.ONE * 120.0)
		add_child(inst)
		flash = MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2.ONE
		flash.mesh = q
		flash_mat = StandardMaterial3D.new()
		flash_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		flash_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		flash_mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		flash_mat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
		flash_mat.billboard_keep_scale = true
		flash_mat.no_depth_test = true
		var g := Gradient.new()
		g.set_color(0, Color(1.0, 0.95, 0.80, 0.95))
		g.set_color(1, Color(1.0, 0.75, 0.40, 0.0))
		var tex := GradientTexture2D.new()
		tex.gradient = g
		tex.fill = GradientTexture2D.FILL_RADIAL
		tex.fill_from = Vector2(0.5, 0.5)
		tex.fill_to = Vector2(1.0, 0.5)
		flash_mat.albedo_texture = tex
		flash.material_override = flash_mat
		flash.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(flash)
		visible = false

	func start(at: Vector3, away: Vector3, much: float, chance: RandomNumberGenerator) -> void:
		position = at
		power = much
		t = 0.0
		ways.clear()
		sizes.clear()
		for i in COUNT:
			var turn := deg_to_rad(-80.0 + 160.0 * (i + chance.randf()) / COUNT)
			ways.append((away.rotated(Vector3.UP, turn) + Vector3.UP * chance.randf_range(0.1, 1.1)).normalized() * chance.randf_range(1.3, 2.7))
			sizes.append(chance.randf_range(0.6, 1.0))
		show_now()

	func show_now() -> void:
		visible = t < LIFE
		if not visible:
			return
		var reach := (1.0 - pow(0.82, t)) / 0.18
		for i in COUNT:
			var p := ways[i] * reach * power + Vector3.DOWN * 0.045 * t * t
			var v := ways[i] * pow(0.82, t) * power + Vector3.DOWN * 0.09 * t
			var up := v.normalized()
			var side := up.cross(Vector3(0.31, 0.12, 0.94)).normalized()
			var thin: float = maxf(0.02, sizes[i] * power * (1.0 - smoothstep(5.0, LIFE, t)))
			var long: float = thin * (1.0 + minf(v.length() * 2.2, 5.0))
			sparks.set_instance_transform(i, Transform3D(Basis(side * thin, up * long, side.cross(up) * thin), p))
		flash.visible = t < 6.0
		flash.scale = Vector3.ONE * power * lerpf(13.0, 24.0, minf(t / 5.0, 1.0))
		flash_mat.albedo_color = Color(1, 1, 1, 0.9 * (1.0 - smoothstep(1.0, 6.0, t)))

class Dust extends Node3D:
	# soft puffs that roll outwards over the ground
	const LONG := 26.0
	const PUFFS := 10
	var t := 99.0
	var puffs := MultiMesh.new()
	var mat := StandardMaterial3D.new()
	var kind: Array[Vector3] = []      # turn, reach, size

	func _init() -> void:
		var q := QuadMesh.new()
		q.size = Vector2(2.0, 2.0)
		puffs.transform_format = MultiMesh.TRANSFORM_3D
		puffs.mesh = q
		puffs.instance_count = PUFFS
		var g := Gradient.new()            # soft all round, no edge (balls looked like soap bubbles)
		g.set_color(0, Color(1, 1, 1, 0.85))
		g.set_color(1, Color(1, 1, 1, 0.0))
		g.add_point(0.45, Color(1, 1, 1, 0.45))
		var tex := GradientTexture2D.new()
		tex.gradient = g
		tex.fill = GradientTexture2D.FILL_RADIAL
		tex.fill_from = Vector2(0.5, 0.5)
		tex.fill_to = Vector2(1.0, 0.5)
		mat.albedo_texture = tex
		mat.albedo_color = Color(0.98, 0.86, 0.66, 0.9)
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
		mat.billboard_keep_scale = true
		mat.proximity_fade_enabled = true
		mat.proximity_fade_distance = 0.12
		var inst := MultiMeshInstance3D.new()
		inst.multimesh = puffs
		inst.material_override = mat
		inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		inst.custom_aabb = AABB(Vector3.ONE * -40.0, Vector3.ONE * 80.0)
		add_child(inst)
		visible = false

	func start(at: Vector3, chance: RandomNumberGenerator) -> void:
		position = at
		t = 0.0
		kind.clear()
		for i in PUFFS:
			kind.append(Vector3(TAU * (i + chance.randf_range(-0.3, 0.3)) / PUFFS, chance.randf_range(12.0, 19.0), chance.randf_range(3.6, 5.6)))
		show_now()

	func show_now() -> void:
		visible = t < LONG
		var part := clampf(t / LONG, 0.0, 1.0)
		var way := 1.0 - pow(1.0 - part, 3.0)
		mat.albedo_color.a = 0.95 * (1.0 - smoothstep(0.25, 1.0, part))
		for i in kind.size():
			var size: float = kind[i].z * lerpf(0.6, 1.5, way)
			var out := Vector3(sin(kind[i].x), 0, cos(kind[i].x)) * lerpf(4.0, kind[i].y, way)
			puffs.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3(size, size * 0.72, size)), out + Vector3.UP * (size * 0.70 + 2.5 * way)))

var cloud := Dust.new()
var pool: Array[Burst] = []
var chance := RandomNumberGenerator.new()

func _init() -> void:
	chance.seed = 5
	add_child(cloud)
	for i in 4:
		pool.append(Burst.new())
		add_child(pool[i])

func burst(at: Vector3, away: Vector3, power: float) -> void:
	var oldest := pool[0]
	for b in pool:
		if b.t > oldest.t:
			oldest = b
	oldest.start(at, away, power, chance)

func dust(at: Vector3) -> void:
	cloud.start(at, chance)

func tick() -> void:
	if cloud.t < Dust.LONG:
		cloud.t += 1.0
		cloud.show_now()
	for b in pool:
		if b.t < LIFE:
			b.t += 1.0
			b.show_now()
