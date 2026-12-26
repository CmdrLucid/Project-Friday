extends Node3D
# The heap of earth of a worm that goes under (user 2026-12-24; in the original a small mound with a tail wanders to the place where it comes up again, then earth flies): a round heap of clods that travels,
# a trail of low humps that sink back, clods thrown up at both ends. Places in units of the map node (parent = world).
const LONG := 85.0                    # passes until a hump of the trail is level again
var heap := Node3D.new()
var humps: Array = []
var bits: Array = []
var last := Vector3.INF
var up := 0.0                         # 0 level ground .. 1 full heap
var t := 0.0
var was := Vector3.INF
var now := Vector3.INF
var busy := 0.0
static var earth: Array = []

func _init() -> void:
	if earth.is_empty():
		for c in [Color(0.42, 0.26, 0.11), Color(0.33, 0.20, 0.08), Color(0.52, 0.34, 0.15)]:
			var m := StandardMaterial3D.new()
			m.albedo_color = c
			m.roughness = 1.0
			earth.append(m)
	add_child(heap)
	var r := RandomNumberGenerator.new()
	r.seed = 7
	heap.add_child(_clod(Vector3(0, -2.2, 0), 7.4, 0, 0.78))
	for i in 15:
		var a := i * 2.39996
		var far := r.randf_range(2.0, 7.4)
		heap.add_child(_clod(Vector3(cos(a) * far, 2.9 - far * 0.42, sin(a) * far), r.randf_range(1.3, 2.7), i % 3, 0.8))
	heap.visible = false

func _clod(at: Vector3, r: float, k: int, flat := 1.0) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	var m := SphereMesh.new()
	m.radius = r
	m.height = 2.0 * r * flat
	m.radial_segments = 10
	m.rings = 6
	m.material = earth[k]
	n.mesh = m
	n.position = at
	n.rotation = Vector3(at.x, at.y * 2.0, at.z)
	return n

func burst(at: Vector3, r: RandomNumberGenerator, n := 14) -> void:
	for i in n:
		var c := _clod(at + Vector3(r.randf_range(-4, 4), 1.0, r.randf_range(-4, 4)), r.randf_range(0.6, 1.5), i % 3)
		add_child(c)
		bits.append({"node": c, "v": Vector3(r.randf_range(-0.7, 0.7), r.randf_range(1.0, 2.1), r.randf_range(-0.7, 0.7)), "f": 0})

func still(at: Vector3) -> void:            # a mound in a room next to his: it only lies there
	position = at
	for h in humps: h.node.queue_free()
	humps.clear()
	for b in bits: b.node.queue_free()
	bits.clear()
	now = Vector3.INF
	heap.position = Vector3.ZERO
	heap.scale = Vector3.ONE
	heap.visible = true

func _process(_dt: float) -> void:
	if heap.visible and now != Vector3.INF: heap.position = was.lerp(now, Engine.get_physics_interpolation_fraction())

func step(at: Vector3, under: bool, way: Vector3) -> void:      # once per pass; under = it is on its way
	t += 1.0
	up = move_toward(up, 1.0 if under else 0.0, 0.07)
	heap.visible = up > 0.01
	# no shaking (user 2026-12-26: 'zittert der Haufen stark'; it swung nine times a second): the earth only swells slowly, more while it travels; _process draws it between two passes
	was = now if now != Vector3.INF and now.distance_to(at) < 12.0 else at + Vector3(0, -7.0 * (1.0 - up), 0)
	now = at + Vector3(0, -7.0 * (1.0 - up), 0)
	busy = move_toward(busy, 1.0 if way.length() > 0.1 else 0.0, 0.05)
	var swell := (0.012 + 0.022 * busy) * sin(t * 0.085)
	heap.scale = Vector3(1.0 - swell, 1.0 + 1.6 * swell, 1.0 - swell)
	if under and (last == Vector3.INF or last.distance_to(at) > 5.0):
		last = at
		var n := Node3D.new()
		for i in 4:
			n.add_child(_clod(Vector3(sin(i * 2.1 + t) * 2.6, 0.2, cos(i * 1.7 + t) * 2.6) - way * i * 0.8, 2.6 - i * 0.35, (i + int(t)) % 3, 0.6))
		n.position = at - way * 5.0
		add_child(n)
		humps.append({"node": n, "f": 0.0})
	if not under:
		last = Vector3.INF
	for h in humps.duplicate():
		h.f += 1.0
		h.node.position.y = at.y - 3.4 * smoothstep(0.25, 1.0, h.f / LONG)
		if h.f > LONG:
			h.node.queue_free()
			humps.erase(h)
	for b in bits.duplicate():
		b.f += 1
		b.v.y -= 0.075
		b.node.position += b.v
		if b.node.position.y < at.y - 1.0:
			b.node.queue_free()
			bits.erase(b)
