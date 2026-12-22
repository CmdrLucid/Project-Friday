extends Node3D
# The pieces of a vase that met a wall (recipes/vase_shards.py: 16 shards that make up the whole pot). The original shows three pictures of ten
# passes - cracks open, pieces in the air, a heap - and lets the heap flicker away (EB_SpecialAnimation $018D88). Here every piece flies by itself,
# bounces, lies down on its inside and shrinks away. One step per logic pass; places in the space of the parent (game units).
const DROP := 0.17
const LIE := 95                       # passes until the heap goes
const GONE := 26

var ground: Callable                  # (x, z of this space) -> floor height there, null = wall
var parts: Array[Dictionary] = []
var f := 0

func setup(model: Node3D, at: Vector3, turn: float, way: Vector3, floor_at: Callable) -> void:
	# way = flight at the moment of the hit, units per pass
	ground = floor_at
	var chance := RandomNumberGenerator.new()
	chance.seed = int(at.x * 7.0 + at.z * 13.0)
	var spin := Basis(Vector3.UP, turn)
	for m in model.find_children("*", "MeshInstance3D", true, false):
		var from: Vector3 = m.position
		m.owner = null
		m.get_parent().remove_child(m)
		add_child(m)
		var foot := from.y < 2.6
		var out := Vector3(from.x, 0, from.z)
		var skin: Vector3 = Vector3.DOWN if foot else (out.normalized() + Vector3.UP * clampf((from.y - 6.0) * 0.06, -0.3, 0.5)).normalized()
		var low := 0.0                    # how far it reaches below its middle when it lies on its inside
		for v in m.mesh.get_faces():
			low = minf(low, v.dot(skin))
		var push := spin * out.normalized() * chance.randf_range(0.12, 0.50) if not foot else Vector3.ZERO
		push += -way * chance.randf_range(0.04, 0.16) + Vector3.UP * chance.randf_range(0.2, 1.5) * (0.35 if foot else 1.0)
		parts.append({"n": m, "at": at + spin * from, "v": push, "b": spin, "skin": skin, "low": -low,
			"axis": Vector3(chance.randf_range(-1, 1), chance.randf_range(-0.4, 0.4), chance.randf_range(-1, 1)).normalized(), "w": chance.randf_range(0.05, 0.20) * (0.3 if foot else 1.0), "down": false})
	_show()

func step() -> bool:                  # false = nothing left
	f += 1
	for p in parts:
		if p.v != Vector3.ZERO:
			var next: Vector3 = p.at + p.v
			if ground.call(next.x, p.at.z) == null or ground.call(next.x, p.at.z) > p.at.y + 1.0:
				p.v.x *= -0.35
			if ground.call(p.at.x, next.z) == null or ground.call(p.at.x, next.z) > p.at.y + 1.0:
				p.v.z *= -0.35
			p.v.y -= DROP
			p.at += p.v
			var g = ground.call(p.at.x, p.at.z)
			var rest: float = (g if g != null else p.at.y - 9.0) + p.low
			if p.at.y <= rest:
				p.at.y = rest
				p.down = true
				p.v = Vector3(p.v.x * 0.55, -p.v.y * 0.28, p.v.z * 0.55) if p.v.length() > 0.55 else Vector3.ZERO
				p.w *= 0.4
			p.b = Basis(p.axis, p.w) * p.b
		if p.down:                       # it tips over until it lies on its inside
			var up: Vector3 = p.b * p.skin
			var want := Vector3.UP if p.skin != Vector3.DOWN else Vector3.DOWN
			var axis := up.cross(want)
			if axis.length() > 0.001:
				p.b = (Basis(axis.normalized(), up.angle_to(want) * 0.22) * p.b).orthonormalized()
	_show()
	return f < LIE + GONE

func _show() -> void:
	var k := smoothstep(0.0, 1.0, float(f - LIE) / GONE)
	for p in parts:
		p.n.transform = Transform3D(p.b * Basis.from_scale(Vector3.ONE * maxf(1.0 - k, 0.001)), p.at + Vector3.DOWN * k * p.low)
