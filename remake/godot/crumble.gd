extends Node3D
# A figure of stone goes to pieces (recipes/golem_shards.py: the standing golem as solid lumps), as the guards in the opening (intro.gd _crumble): from where it was struck the lumps come loose one after the other, fall, lie a moment and go to dust.
const GROUND := 15.0                   # so far from its middle there is ground for certain: beyond it the lumps fall on, its island ends there
var lumps: Array = []
var f := 0
var model: Node3D

func start(m: Node3D, figure: Node3D, front: Vector3) -> void:
	model = m
	transform = figure.transform
	scale = Vector3.ONE
	add_child(m)
	var r := RandomNumberGenerator.new()
	r.seed = 139
	var from := (basis.inverse() * front).normalized()
	for n in m.find_children("*", "MeshInstance3D", true, false):
		for small in 2:                    # each lump and a splinter of it
			var o: MeshInstance3D = n if small == 0 else n.duplicate()
			if small == 1: n.get_parent().add_child(o)
			var size: float = o.get_aabb().size.length() * 0.28
			if small == 1:
				o.scale = Vector3.ONE * r.randf_range(0.22, 0.42)
				size *= o.scale.x
				o.visible = false
			var c: Vector3 = o.position
			var out := Vector3(c.x, 0, c.z).normalized()
			lumps.append({"node": o, "p": c, "size": size, "wait": 1.0 + c.distance_to(from * 7.0 + Vector3(0, 17, 0)) * 0.55 + r.randf_range(0, 3), "v": -from * r.randf_range(0.1, 0.6) + out * r.randf_range(0.15, 0.75) + Vector3.UP * r.randf_range(0.1, 0.9),
				"axis": Vector3(r.randf_range(-1, 1), r.randf_range(-1, 1), r.randf_range(-1, 1)).normalized(), "spin": r.randf_range(0.04, 0.20), "life": r.randf_range(40, 72), "scale": o.scale.x, "basis": Basis.IDENTITY})

func _physics_process(_dt: float) -> void:
	f += 1
	var left := false
	for q in lumps:
		if f < q.wait:
			left = true
			if q.scale == 1.0: q.node.position = q.p + Vector3(sin(f * 2.1 + q.wait), 0, cos(f * 1.7)) * 0.12
			continue
		q.node.visible = true
		q.v.y -= 0.21
		q.p += q.v
		q.basis = Basis(q.axis, q.spin) * q.basis
		if q.p.y < q.size and q.p.y > q.size - 6.0 and q.v.y < 0.0 and absf(q.p.x) < GROUND and absf(q.p.z) < GROUND:
			q.p.y = q.size
			q.v = Vector3(q.v.x * 0.55, -q.v.y * 0.24 if q.v.y < -0.8 else 0.0, q.v.z * 0.55)
			q.spin *= 0.45
		var old := smoothstep(q.life, q.life + 26.0, f - q.wait)
		q.node.transform = Transform3D(q.basis.scaled(Vector3.ONE * maxf(q.scale * (1.0 - old), 0.001)), q.p - Vector3(0, q.size * old, 0))
		if old >= 1.0: q.node.visible = false
		else: left = true
	if not left: queue_free()
