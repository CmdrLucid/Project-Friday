extends Node3D
# WHAT AILS NIGEL, SEEN OVER HIS HEAD (LoadStatusGfx $016E5A, pictures StatusAnimData $016F02): poison = bubbles that rise and burst, confusion = two chicks that run round his head, paralysis = a speech bubble with "!" by
# turns with sparks round him, curse = a little reaper with his scythe.  As there only one at a time, the worst first: curse, paralysis, confusion, poison.  place.gd _ill_works says which.
const ORDER := ["cursed", "paralysed", "confused", "poison"]
const CARD := """
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
varying flat vec4 own;                 // age, kind: 0 bubble 1 speech bubble, seed, strength
void vertex() {
	own = INSTANCE_CUSTOM;
	vec3 at = MODEL_MATRIX[3].xyz;
	float size = length(MODEL_MATRIX[0].xyz);
	vec3 look = normalize(CAMERA_POSITION_WORLD - at);
	vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), look) + vec3(1e-5, 0.0, 0.0));
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(at + (side * VERTEX.x + cross(look, side) * VERTEX.y) * size, 1.0);
}
float block(vec2 p, vec2 h, float r) { vec2 d = abs(p) - h + r; return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0) - r; }
void fragment() {
	vec2 p = vec2(UV.x - 0.5, 0.5 - UV.y) * 2.0;
	float soft = fwidth(p.x) * 1.3, r = length(p);
	if (own.y < 0.5) {
		if (own.x < 0.80) {               // a bubble: clear, a bright rim, light at the upper right, as drawn
			float rim = smoothstep(0.52, 0.80, r) * (1.0 - smoothstep(0.86 - soft, 0.86 + soft, r));
			float shine = 1.0 - smoothstep(0.10, 0.26, length(p - vec2(0.30, 0.34)));
			float low = 1.0 - smoothstep(0.05, 0.34, length((p + vec2(0.30, 0.38)) * vec2(1.0, 1.5)));
			ALBEDO = mix(vec3(0.62, 0.50, 0.86), vec3(1.15, 1.12, 1.25), max(rim * 0.8, shine));
			ALPHA = clamp(rim * 0.95 + shine + low * 0.35 + 0.16 * (1.0 - step(0.84, r)), 0.0, 1.0) * own.w;
		} else {                          // it bursts: eight strokes fly apart
			float k = (own.x - 0.80) / 0.20;
			float a = atan(p.y, p.x) + 0.39;
			float turn = abs(fract(a / 6.2831853 * 8.0) - 0.5) * 6.2831853 / 8.0 * r;
			float from = mix(0.45, 0.80, k);
			float d = max(turn - 0.05, abs(r - from - 0.08) - 0.10 * (1.0 - 0.5 * k));
			ALBEDO = vec3(1.1, 1.06, 1.25);
			ALPHA = (1.0 - smoothstep(-soft, soft, d)) * (1.0 - k * k) * own.w;
		}
	} else {                              // "!"
		float d = length(p * vec2(0.92, 1.22) - vec2(0.0, 0.20)) - 0.80;
		vec2 t = p - vec2(0.02, -0.66);
		d = min(d, max(abs(t.x + t.y * 0.12) - 0.20 * clamp((t.y + 0.26) / 0.42, 0.0, 1.0), abs(t.y) - 0.26));
		float mark = min(block(p - vec2(0.0, 0.30), vec2(0.115 + 0.03 * p.y, 0.27), 0.08), length(p - vec2(0.0, -0.16)) - 0.125);
		vec3 c = mix(vec3(0.16, 0.14, 0.20), vec3(0.98, 0.97, 0.95), 1.0 - smoothstep(-0.085 - soft, -0.085 + soft, d));
		ALBEDO = mix(c, vec3(0.015, 0.012, 0.02), 1.0 - smoothstep(-soft, soft, mark));
		ALPHA = (1.0 - smoothstep(-soft, soft, d)) * own.w;
	}
}
"""
static var card: Shader
var now := ""
var f := 0.0
var cards := MultiMesh.new()
var bubbles: Array = []                # [angle, far, age, life, size]
var chicks: Array = []                 # {node, legs}
var reaper: Node3D
var sparks := ImmediateMesh.new()
var chance := RandomNumberGenerator.new()

func _init() -> void:
	if card == null:
		card = Shader.new()
		card.code = CARD
	var q := QuadMesh.new()
	q.size = Vector2(2, 2)
	cards.transform_format = MultiMesh.TRANSFORM_3D
	cards.use_custom_data = true
	cards.mesh = q
	cards.instance_count = 8
	cards.visible_instance_count = 0
	var n := MultiMeshInstance3D.new()
	n.multimesh = cards
	var m := ShaderMaterial.new()
	m.shader = card
	m.render_priority = 5
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.custom_aabb = AABB(Vector3.ONE * -80.0, Vector3.ONE * 160.0)
	add_child(n)
	var z := MeshInstance3D.new()
	z.mesh = sparks
	var l := StandardMaterial3D.new()
	l.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	l.albedo_color = Color(1.5, 1.5, 1.9)
	l.cull_mode = BaseMaterial3D.CULL_DISABLED
	z.material_override = l
	z.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	z.custom_aabb = AABB(Vector3.ONE * -80.0, Vector3.ONE * 160.0)
	add_child(z)

static func worst(j: Dictionary) -> String:
	for k in ORDER: if j.has(k): return k
	return ""

# ---- forms: round bodies, built here (they are small and always move) ------------------------------------------------------------------
static func _look(c: Color, rough := 0.75) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = rough
	m.vertex_color_use_as_albedo = true
	return m

func _blob(into: Node3D, m: Material, at: Vector3, size: Vector3, shape := Callable(), turn := Vector3.ZERO) -> MeshInstance3D:      # a ball, each of its points moved by `shape`
	var s := SphereMesh.new()
	s.radius = 1.0
	s.height = 2.0
	s.radial_segments = 20
	s.rings = 12
	var mesh: Mesh = s
	if shape.is_valid():
		var a := s.get_mesh_arrays()
		var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var c := PackedColorArray()
		for i in v.size():
			c.append(Color.WHITE.darkened(0.38 * smoothstep(0.1, -1.0, v[i].y)))
			v[i] = shape.call(v[i])
		a[Mesh.ARRAY_VERTEX] = v
		a[Mesh.ARRAY_COLOR] = c
		a[Mesh.ARRAY_TANGENT] = null
		var st := SurfaceTool.new()
		st.create_from_arrays(a)
		st.generate_normals()
		mesh = st.commit()
	var n := MeshInstance3D.new()
	n.mesh = mesh
	n.material_override = m
	n.position = at
	n.scale = size
	n.rotation = turn
	into.add_child(n)
	return n

func _rod(into: Node3D, m: Material, a: Vector3, b: Vector3, thick: float) -> MeshInstance3D:
	var c := CapsuleMesh.new()
	c.radius = thick
	c.height = a.distance_to(b) + thick * 2.0
	c.radial_segments = 8
	c.rings = 3
	var n := MeshInstance3D.new()
	n.mesh = c
	n.material_override = m
	n.position = (a + b) / 2.0
	var up := (b - a).normalized()
	var side := up.cross(Vector3(0.3, 0.1, 0.94)).normalized()
	n.basis = Basis(side, up, side.cross(up))
	into.add_child(n)
	return n

func _chick() -> Dictionary:             # looks along +z; 9 high
	var n := Node3D.new()
	add_child(n)
	var fluff := _look(Color(1.0, 0.66, 0.14))
	var dark := _look(Color(0.05, 0.035, 0.03), 0.5)
	var white := _look(Color(0.97, 0.96, 0.92), 0.4)
	var body := Node3D.new()
	n.add_child(body)
	_blob(body, fluff, Vector3(0, 4.9, 0), Vector3(2.7, 3.5, 2.8), func(p: Vector3): return Vector3(p.x * (1.0 - 0.16 * p.y), p.y, p.z * (1.0 - 0.10 * p.y) + 0.14 * p.y - 0.10 * maxf(0.0, -p.y)))
	for s in [-1.0, 1.0]:
		_blob(body, fluff, Vector3(2.55 * s, 4.2, -0.3), Vector3(0.55, 1.15, 1.5), func(p: Vector3): return p, Vector3(0.5, 0, 0.18 * s))      # wings
		_blob(body, white, Vector3(1.15 * s, 6.3, 2.15), Vector3(0.78, 1.0, 0.55), Callable(), Vector3(-0.15, 0.42 * s, 0))
		_blob(body, dark, Vector3(1.12 * s, 6.25, 2.62), Vector3(0.40, 0.60, 0.26), Callable(), Vector3(-0.15, 0.42 * s, 0))
	_blob(body, _look(Color(0.93, 0.34, 0.05), 0.5), Vector3(0, 5.35, 3.0), Vector3(0.72, 0.55, 1.15), func(p: Vector3): return Vector3(p.x * (1.0 - 0.55 * maxf(0.0, p.z)), p.y * (1.0 - 0.6 * maxf(0.0, p.z)), p.z))
	_blob(body, fluff, Vector3(0, 8.45, -0.1), Vector3(0.35, 0.95, 0.35), func(p: Vector3): return p, Vector3(-0.5, 0, 0))      # a tuft
	var legs := []
	for s in [-1.0, 1.0]:
		var leg := Node3D.new()
		leg.position = Vector3(1.05 * s, 2.2, 0)
		n.add_child(leg)
		_rod(leg, dark, Vector3.ZERO, Vector3(0, -1.9, 0), 0.26)
		for t in [-0.5, 0.0, 0.5]: _rod(leg, dark, Vector3(0, -1.9, -0.1), Vector3(sin(t) * 1.25, -1.95, cos(t) * 1.25), 0.22)
		legs.append(leg)
	return {"node": n, "legs": legs, "body": body}

func _cloth(into: Node3D, m: Material, way: Array) -> void:      # a tube along [place, half width, half depth], with folds that grow towards the hem
	var n := way.size()
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var long := 24
	var round_ := 30
	var at := func(u: float, k: int) -> Array:
		var x := u * (n - 1)
		var i := mini(int(x), n - 2)
		var t := x - i
		var p0: Array = way[maxi(i - 1, 0)]
		var p1: Array = way[i]
		var p2: Array = way[i + 1]
		var p3: Array = way[mini(i + 2, n - 1)]
		var mid: Vector3 = p1[0].cubic_interpolate(p2[0], p0[0], p3[0], t)
		var a := TAU * k / round_
		var fold: float = 1.0 + 0.13 * u * u * sin(a * 6.0 + 0.8) + 0.05 * u * sin(a * 11.0)
		var w: float = maxf(0.0, cubic_interpolate(p1[1], p2[1], p0[1], p3[1], t)) * fold
		var d: float = maxf(0.0, cubic_interpolate(p1[2], p2[2], p0[2], p3[2], t)) * fold
		return [mid + Vector3(cos(a) * w, 0, sin(a) * d), Color.WHITE.darkened(clampf(0.45 * u + (1.0 - fold) * 1.6, 0.0, 0.7))]
	for i in long + 1: for k in round_ + 1:
		var q: Array = at.call(float(i) / long, k)
		st.set_color(q[1])
		st.add_vertex(q[0])
	for i in long: for k in round_:
		var p := i * (round_ + 1) + k
		for v in [p, p + 1, p + round_ + 1, p + 1, p + round_ + 2, p + round_ + 1]: st.add_index(v)
	st.generate_normals()
	var o := MeshInstance3D.new()
	o.mesh = st.commit()
	o.material_override = m
	into.add_child(o)

func _make_reaper() -> Node3D:           # looks along +z, 15 high, hovers; as drawn: a hood with a peak, a skull, the cloak blows away to a tail, the scythe before him
	var n := Node3D.new()
	add_child(n)
	var cloth := _look(Color(0.23, 0.225, 0.27), 0.9)
	cloth.cull_mode = BaseMaterial3D.CULL_DISABLED
	var dark := _look(Color(0.008, 0.007, 0.012), 1.0)
	var bone := _look(Color(0.90, 0.88, 0.80), 0.55)
	_cloth(n, cloth, [[Vector3(0, 9.0, -0.3), 1.2, 1.2], [Vector3(0, 7.4, -0.2), 3.3, 2.7], [Vector3(0.1, 5.0, -0.4), 3.5, 2.9], [Vector3(0.9, 2.6, -1.4), 2.9, 2.4], [Vector3(2.6, 0.6, -3.0), 1.7, 1.5], [Vector3(5.0, 0.2, -4.6), 0.15, 0.15]])
	_blob(n, cloth, Vector3(0, 10.2, -0.5), Vector3(3.9, 3.9, 3.7), func(p: Vector3):      # the hood, its peak falls back
		var up := maxf(0.0, p.y)
		return Vector3(p.x * (1.0 - 0.30 * up * up), p.y + 0.50 * up * up * up, p.z - 0.62 * up * up))
	var rim := TorusMesh.new()
	rim.inner_radius = 2.45
	rim.outer_radius = 3.45
	rim.rings = 28
	rim.ring_segments = 12
	var r := MeshInstance3D.new()
	r.mesh = rim
	r.material_override = cloth
	r.position = Vector3(0, 10.0, 1.9)
	r.rotation = Vector3(PI / 2 - 0.10, 0, 0)
	r.scale = Vector3(1.0, 1.25, 1.14)
	n.add_child(r)
	_blob(n, dark, Vector3(0, 10.0, 1.1), Vector3(2.75, 3.05, 1.6))
	_blob(n, bone, Vector3(0, 10.55, 2.1), Vector3(2.15, 1.95, 1.75))
	_blob(n, bone, Vector3(0, 8.95, 2.7), Vector3(1.35, 0.95, 1.05))
	for s in [-1.0, 1.0]:
		_blob(n, dark, Vector3(0.88 * s, 10.35, 3.50), Vector3(0.66, 0.74, 0.50), Callable(), Vector3(0, 0.38 * s, 0.30 * s))
		_rod(n, dark, Vector3(0.30 * s, 8.55, 3.68), Vector3(0.30 * s, 9.1, 3.72), 0.08)
	_rod(n, dark, Vector3(-0.75, 8.82, 3.58), Vector3(0.75, 8.82, 3.58), 0.06)
	_blob(n, dark, Vector3(0, 9.62, 3.78), Vector3(0.24, 0.32, 0.18))
	for s in [-1.0, 1.0]:                     # sleeves and hands on the shaft
		var hand := Vector3(4.35, 5.4, 4.1) if s > 0.0 else Vector3(3.95, 8.0, 4.35)
		var from := Vector3(2.7 * s, 7.2, 0.6)
		_cloth(n, cloth, [[from, 0.9, 0.9], [from.lerp(hand, 0.55) + Vector3(0, 0.3, 0.5), 1.05, 1.0], [from.lerp(hand, 0.88), 1.25, 1.2]] if s > 0.0 else [[from, 0.8, 0.8], [Vector3(-0.6, 6.9, 3.6), 0.95, 0.9], [Vector3(2.9, 7.7, 4.2), 1.1, 1.0]])
		_blob(n, bone, hand, Vector3(0.66, 0.60, 0.70))
	_rod(n, _look(Color(0.34, 0.19, 0.08)), Vector3(4.7, 0.6, 3.9), Vector3(3.3, 15.0, 4.7), 0.34)
	var st := SurfaceTool.new()               # the blade: a sickle that sweeps over his hood and down before it, thick at its back
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var far := 20
	for i in far:
		var q := []
		for k in [i, i + 1]:
			var t: float = float(k) / far
			var a := lerpf(1.42, 3.35, t)
			var out := Vector3(cos(a) * 1.18, sin(a) * 0.86, 0.0)
			var back := Vector3(2.3, 9.0, 4.8) + out * 7.0
			q.append([back, back - out.normalized() * 2.0 * pow(1.0 - t, 0.6) * (0.65 + 0.35 * minf(1.0, t * 6.0)), 0.30 * (1.0 - t)])
		var o0 := Vector3(0, 0, q[0][2])
		var o1 := Vector3(0, 0, q[1][2])
		for v in [q[0][0] + o0, q[1][0] + o1, q[1][1], q[0][0] + o0, q[1][1], q[0][1], q[0][0] - o0, q[1][1], q[1][0] - o1, q[0][0] - o0, q[0][1], q[1][1], q[0][0] + o0, q[1][0] - o1, q[1][0] + o1, q[0][0] + o0, q[0][0] - o0, q[1][0] - o1]: st.add_vertex(v)
	st.generate_normals()
	var steel := StandardMaterial3D.new()
	steel.albedo_color = Color(0.86, 0.89, 0.95)
	steel.metallic = 0.25
	steel.roughness = 0.3
	steel.cull_mode = BaseMaterial3D.CULL_DISABLED
	var b := MeshInstance3D.new()
	b.mesh = st.commit()
	b.material_override = steel
	n.add_child(b)
	return n

# ---- one pass; head = his head, units of the map, facing = where he looks ----------------------------------------------------------------
func step(what: String, facing: float) -> void:
	if what != now:
		now = what
		f = 0.0
		bubbles.clear()
	visible = now != ""
	if not visible: return
	f += 1.0
	var grown := smoothstep(0.0, 12.0, f)
	var on := 0
	for c in chicks: c.node.visible = now == "confused"
	if reaper: reaper.visible = now == "cursed"
	sparks.clear_surfaces()
	match now:
		"poison":
			if int(f) % 11 == 1: bubbles.append([chance.randf() * TAU, chance.randf_range(2.0, 8.0), 0.0, chance.randf_range(46, 64), chance.randf_range(0.9, 2.5)])
			for b in bubbles.duplicate():
				b[2] += 1.0
				if b[2] >= b[3] or on >= 8:
					bubbles.erase(b)
					continue
				var k: float = b[2] / b[3]
				var p := Vector3(cos(b[0]) * b[1] + sin(b[2] * 0.13 + b[0]) * 1.1, lerpf(-5.0, 16.0, minf(k / 0.8, 1.0)), sin(b[0]) * b[1])
				cards.set_instance_transform(on, Transform3D(Basis.from_scale(Vector3.ONE * b[4] * smoothstep(0.0, 0.2, k) * (1.0 if k < 0.8 else 1.5)), p))
				cards.set_instance_custom_data(on, Color(k, 0.0, b[0], 1.0))
				on += 1
		"confused":
			while chicks.size() < 2: chicks.append(_chick())
			for i in 2:
				var a := f * 0.105 + PI * i
				var c: Dictionary = chicks[i]
				c.node.position = Vector3(sin(a) * 10.5, 5.0 + absf(sin(f * 0.34 + i)) * 1.1, cos(a) * 10.5)
				c.node.rotation = Vector3(0, a + PI / 2, 0)
				c.node.scale = Vector3.ONE * 0.86 * grown
				c.body.rotation = Vector3(0.20, 0, 0.13 * sin(f * 0.34 + i))
				for s in 2: c.legs[s].rotation.x = 0.95 * sin(f * 0.34 + i + PI * s)
		"paralysed":
			var part := fposmod(f, 96.0)
			if part < 44.0:
				var up := smoothstep(0.0, 7.0, part) * (1.0 - smoothstep(38.0, 44.0, part))
				cards.set_instance_transform(0, Transform3D(Basis.from_scale(Vector3.ONE * 6.4 * (up + 0.18 * sin(up * PI))), Vector3(0, 15.5, 0)))
				cards.set_instance_custom_data(0, Color(0.0, 1.0, 0.0, up))
				on = 1
			else: _crackle(int(f) / 4)
		"cursed":
			if reaper == null: reaper = _make_reaper()
			reaper.position = Vector3(sin(f * 0.021) * 2.2, 11.0 + 1.5 * sin(f * 0.052), cos(f * 0.021) * 2.2)
			reaper.rotation = Vector3(0.10 * sin(f * 0.052 + 1.0), facing + 0.35 * sin(f * 0.021), 0.10 * sin(f * 0.037))
			reaper.scale = Vector3.ONE * 0.86 * grown
	cards.visible_instance_count = on

func _crackle(beat: int) -> void:        # little bolts that jump about round him, others every four passes
	var r := RandomNumberGenerator.new()
	r.seed = beat * 7919 + 3
	var cam := get_viewport().get_camera_3d()
	if cam == null: return
	var back := global_transform.affine_inverse()
	var look := (back * cam.global_position).normalized()
	sparks.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 4:
		var a := r.randf() * TAU
		var p := Vector3(cos(a) * r.randf_range(6, 9), r.randf_range(-16, 6), sin(a) * r.randf_range(6, 9))
		var way := Vector3(r.randf_range(-0.6, 0.6), r.randf_range(0.5, 1.0) * (1.0 if r.randf() < 0.5 else -1.0), r.randf_range(-0.6, 0.6)).normalized()
		_jag(p, way, r.randf_range(7.0, 12.0), 0.36, look, r, true)
	sparks.surface_end()

func _jag(p: Vector3, way: Vector3, long: float, thick: float, look: Vector3, r: RandomNumberGenerator, forks: bool) -> void:
	var parts := 6
	var at := p
	for i in parts:
		var to := at + (way + Vector3(r.randf_range(-1, 1), r.randf_range(-1, 1), r.randf_range(-1, 1)) * 0.75).normalized() * long / parts
		var w0 := thick * (1.0 - float(i) / parts)
		var w1 := thick * (1.0 - float(i + 1) / parts)
		var side := (to - at).cross(look).normalized()
		for v in [at - side * w0, at + side * w0, to + side * w1, at - side * w0, to + side * w1, to - side * w1]: sparks.surface_add_vertex(v)
		if forks and i in [1, 3]: _jag(to, (way + Vector3(r.randf_range(-1, 1), r.randf_range(-1, 1), r.randf_range(-1, 1))).normalized(), long * 0.4, thick * 0.6, look, r, false)
		at = to
