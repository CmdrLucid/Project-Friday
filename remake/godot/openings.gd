extends RefCounted
# Ways into the rock outdoors (2026-12-31, user: 'Steinboegen bei den Eingaengen, die wir eigentlich entfernt haben und echte Eingaenge gemacht haben'): no built arch stands before the rock any more, the opening is cut
# out of the land itself and a short way of the same rock leads into the dark.  rooms/openings.json: room -> [x, y, z of the threshold, yaw (0 looks south, 90 east, 180 north, 270 west), half its width, height], measured on
# the drawings; only 426 has a built arch there too.  Used by landscape.gd build(): only the pieces of ground with an opening in them get the material that cuts, nothing more is reckoned for the rest of the land.
const CUT_IN := """
uniform vec4 hole_at[40];      // place on the map (x, height, y), yaw in quarters
uniform vec2 hole_by[40];      // half the width, height
uniform int hole_n = 0;
bool cut(vec3 at) {
	for (int i = 0; i < hole_n; i++) {
		vec3 d = at - hole_at[i].xyz;
		if (d.y < 0.6 || d.y > hole_by[i].y || abs(d.x) + abs(d.z) > 90.0) { continue; }
		int k = int(hole_at[i].w + 0.5);
		float side = k == 0 || k == 2 ? d.x : d.z;
		float deep = k == 0 ? -d.z : k == 1 ? -d.x : k == 2 ? d.z : d.x;
		if (deep < -18.0 || deep > 44.0) { continue; }
		float w = hole_by[i].x;
		float up = max(d.y - (hole_by[i].y - w), 0.0);
		if (side * side + up * up < w * w) { return true; }
	}
	return false;
}
"""
const WAY_IN := """
shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;
HEAD
varying vec3 p;
varying vec3 wn;
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz * 16.0;
	p = vec3(w.x + origin.x, w.y + lift - origin.y, w.z + origin.z);
	wn = NORMAL;
}
void fragment() {
	vec2 q = p.xz;
	float sea = sea_at(q);
	vec3 dx = dFdx(p);
	vec3 dy = dFdy(p);
	vec3 n = normalize(wn);
	float steep = 1.0;
	float side = p.x + p.z;
	float bare = 1.0;
	vec4 c = texture(paint, (q - zero) / span);
	vec3 meadow = vec3(0.16, 0.36, 0.08);
	vec3 col = vec3(0.0);
	ROCK
	if (COLOR.g > 0.5) { col = textureGrad(dirt, q / 128.0, dx.xz / 128.0, dy.xz / 128.0).rgb; }
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	ALBEDO = col * cloud(q) * COLOR.r * COLOR.r;
	ROUGHNESS = 1.0;
}
"""
const INTO := [Vector3(0, 0, -1), Vector3(-1, 0, 0), Vector3(0, 0, 1), Vector3(1, 0, 0)]
# out from the outline, in from the face of the rock, light: a round lip, then walls that run into the dark
const RINGS := [[3.5, 1.4, 1.0], [1.0, -0.7, 1.0], [-0.6, 0.6, 1.0], [-1.5, 3.0, 0.80], [-2.0, 7.0, 0.50], [-2.2, 12.0, 0.24], [-2.4, 19.0, 0.06], [-2.6, 40.0, 0.0]]      # black soon, as drawn: an entrance as light as the rock round it was overlooked (425, user 2027-01-01)
var land
var cut_ground: ShaderMaterial = null
var holes: Array = []                    # [place on the map, yaw in quarters, half width, height]

func _init(l) -> void:
	land = l
	var list = JSON.parse_string(FileAccess.get_file_as_string("res://rooms/openings.json"))
	if int(l.info.res) != 4 or not list is Dictionary: return      # the island only
	for k in list:
		if not l.info.rooms.has(k): continue
		var r: Array = l.info.rooms[k]
		for o in list[k]: holes.append([Vector3(o[0] + r[0], o[2] + r[2], o[1] + r[1]), int(o[3]) / 90 % 4, float(o[4]), float(o[5])])
	if holes.is_empty(): return
	_materials()
	_tell_holes()
	for h in holes: _way_in(h, way)

const MOST := 40                         # as in CUT_IN
var way: ShaderMaterial = null
func _tell_holes() -> void:
	var at := PackedVector4Array()
	var by := PackedVector2Array()
	for h in holes.slice(0, MOST):
		at.append(Vector4(h[0].x, h[0].y, h[0].z, h[1]))
		by.append(Vector2(h[2], h[3]))
	at.resize(MOST)
	by.resize(MOST)
	cut_ground.set_shader_parameter("hole_at", at)
	cut_ground.set_shader_parameter("hole_by", by)
	cut_ground.set_shader_parameter("hole_n", mini(holes.size(), MOST))
func _materials() -> void:               # the ground that is cut, the rock of the ways in
	var l = land
	var code: String = l.ground.shader.code
	cut_ground = l.ground.duplicate()
	cut_ground.shader = Shader.new()
	cut_ground.shader.code = code.replace("void vertex() {", CUT_IN + "void vertex() {").replace("void fragment() {", "void fragment() {\n\tif (cut(p)) { discard; }")
	l.mats.append(cut_ground)
	l.air.append(cut_ground)
	way = l.ground.duplicate()
	way.shader = Shader.new()
	var from := code.find("vec3 a = abs(n);")
	var till := code.find("col = mix(col, stone, bare);", from)
	var head := code.find("uniform sampler2D high")
	var stone := code.substr(from, till + 28 - from) + "\n\trn = rn * 2.0 - 1.0;\n\tvec3 t = normalize(cross(vec3(0.0, 1.0, 0.0), n) + vec3(0.0001));\n\tn = normalize(n + (t * rn.x + cross(n, t) * rn.y) * 0.9);"
	way.shader.code = WAY_IN.replace("HEAD", code.substr(head, code.find("varying float tread;") - head)).replace("ROCK", stone)
	l.mats.append(way)

func in_the_way(x: float, y: float, z: float) -> bool:      # a plant in the opening or right before it
	for h in holes:
		if absf(z - h[0].y) > 60.0 or absf(x - h[0].x) + absf(y - h[0].z) > 90.0: continue
		var d := Vector3(x - h[0].x, 0, y - h[0].z)
		var deep: float = d.dot(INTO[h[1]])
		var side := absf(d.dot(Vector3(-INTO[h[1]].z, 0, INTO[h[1]].x)))
		if deep > -2.0 and deep < 46.0 and side < h[2] + 9.0 or deep > -16.0 and deep <= -2.0 and side < h[2] - 1.0: return true
	return false

func of(from: Vector2, wide: float) -> ShaderMaterial:      # the material of a piece of ground
	for h in holes: if h[0].x > from.x - 60.0 and h[0].x < from.x + wide + 60.0 and h[0].z > from.y - 60.0 and h[0].z < from.y + wide + 60.0: return cut_ground
	return land.ground

func _face(h: Array, right: Vector3, u: float, v: float) -> float:      # how deep the face of the rock lies there
	var d := -16.0
	while d < 36.0:
		var q: Vector3 = h[0] + right * u + INTO[h[1]] * d
		if land.lies(q.x - land.off.x, q.z - land.off.y) + land.off.z >= h[0].y + v: return d
		d += 0.5
	return 0.0

func _way_in(h: Array, mat: Material) -> MeshInstance3D:      # lip, walls and floor: every line begins where the rock really is at that height
	var into: Vector3 = INTO[h[1]]
	var right := Vector3(-into.z, 0, into.x)
	var w: float = h[2]
	var tall: float = h[3]
	var zero: Vector3 = h[0] - land.built
	var line := []                         # the outline, up the one side, round, down the other: [place, direction outward]
	for i in 6: line.append([Vector2(-w, (tall - w) * i / 6.0), Vector2(-1, 0)])
	for i in 17: line.append([Vector2(-w * cos(PI * i / 16.0), tall - w + w * sin(PI * i / 16.0)), Vector2(-cos(PI * i / 16.0), sin(PI * i / 16.0))])
	for i in range(5, -1, -1): line.append([Vector2(w, (tall - w) * i / 6.0), Vector2(1, 0)])
	var last := line.size() - 1
	var fronts := []
	var deepest := 0.0
	for r in RINGS:
		var f := []
		for q in line:
			var o: Vector2 = q[0] + q[1] * r[0]
			f.append(_face(h, right, o.x, maxf(o.y, 1.0)))
			deepest = maxf(deepest, f[-1])
		fronts.append(f)
	var points := []
	for i in RINGS.size():
		var row := []
		for j in line.size():
			var o: Vector2 = line[j][0] + line[j][1] * RINGS[i][0]
			var d: float = lerpf(fronts[i][j], deepest, smoothstep(2.0, 20.0, RINGS[i][1])) + RINGS[i][1]      # deeper in all lines end in one plane
			row.append(zero + right * o.x + Vector3(0, o.y - (2.0 if j == 0 or j == last else 0.0), 0) + into * d)
		points.append(row)
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in RINGS.size() - 1:
		for j in last:
			for c in [[i, j], [i + 1, j], [i, j + 1], [i, j + 1], [i + 1, j], [i + 1, j + 1]]:
				var a: Vector3 = points[mini(c[0] + 1, RINGS.size() - 1)][c[1]] - points[maxi(c[0] - 1, 0)][c[1]]
				var b: Vector3 = points[c[0]][mini(c[1] + 1, last)] - points[c[0]][maxi(c[1] - 1, 0)]
				var n := a.cross(b).normalized()
				var inward: Vector3 = -into if c[0] < 2 else -(right * line[c[1]][1].x + Vector3(0, line[c[1]][1].y, 0))
				tool.set_normal(n if n.dot(inward) > 0.0 else -n)
				tool.set_color(Color(RINGS[c[0]][2], 0, 0))
				tool.add_vertex(points[c[0]][c[1]])
	var floor_ := [[-6.0, 1.0], [3.0, 0.9], [8.0, 0.55], [16.0, 0.2], [24.0, 0.0], [deepest + 40.0, 0.0]]
	for i in floor_.size() - 1:
		for c in [[i, -1], [i + 1, -1], [i, 1], [i, 1], [i + 1, -1], [i + 1, 1]]:
			tool.set_normal(Vector3.UP)
			tool.set_color(Color(floor_[c[0]][1], 1, 0))
			tool.add_vertex(zero + right * c[1] * (w + 0.5) + Vector3(0, 0.35, 0) + into * floor_[c[0]][0])
	var end: Array = points[-1]              # the end: black, no wider than the way itself (a square board stood out behind the thin rock of 561)
	for j in last:
		for v in [end[0], end[j], end[j + 1]]:
			tool.set_normal(-into)
			tool.set_color(Color(0, 0, 0))
			tool.add_vertex(v)
	var m := MeshInstance3D.new()
	m.mesh = tool.commit()
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	land.root.add_child(m)
	return m
