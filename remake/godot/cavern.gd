extends RefCounted
# The great cave round the rooms of a shrine (2026-12-25; files: tools/cavern.py): rock lifted by the graphics chip from a picture of heights as in landscape.gd, a lake that glows from below, falls, dripstones, mushrooms that shine, vines, shafts of
# light, mist over the water, drops.  The floor of the room, every way and everything that plays stay as they are; the walls of boulders give way to the cave (dungeon.gd).   Test aid LANDSTALKER_GODOT_CAVE=0 = the rooms as before.
const Flow := preload("res://flow.gd")
var info: Dictionary
var look := {}                         # colours and kinds of the place (tools/cavern.py LOOKS); empty = the waterfall shrine
var heights: Image
var g: Node
var root: Node3D
var mats: Array = []                   # must know where he and the lens are
var started := false
var wander: Array = []                # [light, home, phase]
var arches: Array = []                # [mesh, wall runs west - east, plane, side of the room, seen]
var falls: Array = []                 # [node, place on the map]: one right before the lens thins out
var org := Vector2.ZERO               # where this cave was built: stays when he goes on into the room beside it (dungeon.gd _step_over)
var flo := 0.0
var near_him: OmniLight3D
var its_walls := {}                    # of its room (dungeon.gd walls): a vault goes with its wall

static func file_of(room: int, assets: String) -> String: return assets.path_join("cavern/dun%d.json" % int(preload("res://areas.gd").LATE.get(room, room)))
static func covers(room: int, assets: String) -> bool: return OS.get_environment("LANDSTALKER_GODOT_CAVE") != "0" and FileAccess.file_exists(file_of(room, assets))

static var books := {}                 # what tools/cavern.py wrote, the last few rooms
static func _book(file: String) -> Dictionary:
	if not books.has(file):
		if books.size() > 14: books.erase(books.keys()[0])
		books[file] = JSON.parse_string(FileAccess.get_file_as_string(file))
	return books[file]
static func _look(room: int, assets: String) -> Dictionary: return _book(file_of(room, assets)).get("look", {})
static func walk(room: int, assets: String) -> Array: return _book(file_of(room, assets)).get("walk", []) if covers(room, assets) else []
static var cut_meshes := {}            # floor file + surface -> what is left of it
static var strips := {}
static func _rim_stone(c: Array, p0: Vector3, p1: Vector3, p2: Vector3) -> bool:      # the little stones along the edge of the floor: not across the way out
	var ns: bool = c[4] == "S"
	for p in [p0, p1, p2]:
		var a: float = p.x if ns else p.z
		var out: float = p.z - c[1] if ns else p.x - c[0]
		if a < c[6] or a > c[7] or out < -9.0 or out > 9.0 or absf(p.y - c[8]) > 7.0: return false
	return maxf(p0.distance_to(p1), maxf(p1.distance_to(p2), p2.distance_to(p0))) < 14.0

static func _narrow(c: Array) -> Array:
	if c.size() < 6 or not strips.has(c[5]): return c
	var q: Array = strips[c[5]]
	return [q[1] - 0.5, c[1], q[2] + 0.5, c[3], c[4]] if c[4] == "S" else [c[0], q[1] - 0.5, c[2], q[2] + 0.5, c[4]]

static func cut_floor(n: Node3D, room: int, assets: String, more: Array = []) -> void:      # the pieces of way behind doors that lie in the floor of the next room now (cavern.py cuts): two faces in one place flickered
	if not covers(room, assets): return
	var rects: Array = _book(file_of(room, assets)).get("cuts", []) + more
	if rects.is_empty(): return
	var no := 0
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		var rel := Transform3D.IDENTITY
		var k: Node = m
		while k != n and k is Node3D:
			rel = (k as Node3D).transform * rel
			k = k.get_parent()
		no += 1
		for c in more:                       # how wide the room's own piece of way really is: only that much is cut, the edge beside it stays whole
			if strips.has(c[5]) and strips[c[5]][0] != no: continue
			var a := 1e9
			var b := -1e9
			for i in m.mesh.get_surface_count():
				for p: Vector3 in m.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]:
					p = rel * p
					if p.x < c[0] or p.x > c[2] or p.z < c[1] or p.z > c[3] or (p.z - c[1] if c[4] == "S" else p.x - c[0]) < 9.0: continue
					a = minf(a, p.x if c[4] == "S" else p.z)
					b = maxf(b, p.x if c[4] == "S" else p.z)
			if b > a: strips[c[5]] = [no, a, b]
		var box: AABB = rel * m.mesh.get_aabb()
		var near: Array = rects.map(_narrow).filter(func(c): return box.position.x < c[2] and box.end.x > c[0] and box.position.z < c[3] and box.end.z > c[1])
		if near.is_empty(): continue
		var key := "%d/%s/%d" % [room, n.get_meta("file", ""), no] # 177 uses different floors before and after the stair opens
		if not cut_meshes.has(key):
			var out := ArrayMesh.new()
			for i in m.mesh.get_surface_count():
				var arr: Array = m.mesh.surface_get_arrays(i)
				var v: PackedVector3Array = rel * (arr[Mesh.ARRAY_VERTEX] as PackedVector3Array)
				var ix: PackedInt32Array = arr[Mesh.ARRAY_INDEX] if arr[Mesh.ARRAY_INDEX] != null else PackedInt32Array(range(v.size()))
				var inside := PackedByteArray()
				inside.resize(v.size())
				for r in near.size():
					var c: Array = near[r]
					var x0: float = c[0] - 0.6
					var x1: float = c[2] + 0.6
					var y0: float = c[1] - 0.6
					var y1: float = c[3] + 0.6
					for j in v.size(): if v[j].x > x0 and v[j].x < x1 and v[j].z > y0 and v[j].z < y1: inside[j] |= 1 << r
				var keep := PackedInt32Array()
				for t in range(0, ix.size(), 3):
					var all_: int = inside[ix[t]] & inside[ix[t + 1]] & inside[ix[t + 2]]
					if more.size() > 0 and more.any(func(c): return _rim_stone(c, v[ix[t]], v[ix[t + 1]], v[ix[t + 2]])): continue
					if all_ != 0:                    # the face of the floor itself on the line of the door stays
						var c: Array = near[0]
						for r in near.size(): if all_ >> r & 1: c = near[r]
						var mid := (v[ix[t]] + v[ix[t + 1]] + v[ix[t + 2]]) / 3.0
						var out_: float = {"N": c[3] - mid.z, "S": mid.z - c[1], "W": c[2] - mid.x, "E": mid.x - c[0]}[c[4]]
						if out_ > 0.7: continue
					keep.append(ix[t])
					keep.append(ix[t + 1])
					keep.append(ix[t + 2])
				if keep.is_empty(): keep = PackedInt32Array([0, 0, 0])      # an empty piece keeps its place: else the stuffs behind it moved up by one (167: the water lay on the pale stones, the river was flat, 2026-12-30)
				var back := rel.affine_inverse()
				var own: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
				for j in v.size():               # stones that reach over the line end at it
					if inside[j] == 0: continue
					var p := v[j]
					for r in near.size():
						if not (inside[j] >> r & 1): continue
						var c: Array = near[r]
						match str(c[4]):
							"N": p.z = c[3]
							"S": p.z = c[1]
							"W": p.x = c[2]
							"E": p.x = c[0]
					own[j] = back * p
				arr[Mesh.ARRAY_VERTEX] = own
				arr[Mesh.ARRAY_INDEX] = keep
				out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
				out.surface_set_material(out.get_surface_count() - 1, m.mesh.surface_get_material(i))
			if cut_meshes.size() > 60: cut_meshes.clear()
			cut_meshes[key] = out
		m.mesh = cut_meshes[key]
# floors that hang in the air as drawn: without the walls below them, which stood before the way behind (281: a third of the lower way was hidden, user's camera of the original; measured for all caves with
# lktest/uebergang/verdeckt.py, 2026-12-30): room -> [west, north, east, south, height, how far north the walls below go]
const HANGS := {281: [[448.0, 320.0, 544.0, 384.0, 192.0, 290.0]]}
const LIP := 26.0
func hang(n: Node3D) -> void:
	for q in HANGS.get(int(g.number), []):
		var stone: Material = null
		for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
			var rel := Transform3D.IDENTITY
			var k: Node = m
			while k != n and k is Node3D:
				rel = (k as Node3D).transform * rel
				k = k.get_parent()
			var out := ArrayMesh.new()
			for i in m.mesh.get_surface_count():
				var arr: Array = m.mesh.surface_get_arrays(i)
				var v: PackedVector3Array = rel * (arr[Mesh.ARRAY_VERTEX] as PackedVector3Array)
				var ix: PackedInt32Array = arr[Mesh.ARRAY_INDEX] if arr[Mesh.ARRAY_INDEX] != null else PackedInt32Array(range(v.size()))
				var keep := PackedInt32Array()
				for t in range(0, ix.size(), 3):
					var low := 1e9
					var in_ := true
					for o in 3:
						var p := v[ix[t + o]]
						low = minf(low, p.y)
						if p.x < q[0] - 4.0 or p.x > q[2] + 4.0 or p.z < q[5] - 4.0 or p.z > q[3] + 4.0: in_ = false
					if in_ and low < q[4] - 12.0:
						if stone == null: stone = m.get_active_material(i)
						continue
					keep.append_array([ix[t], ix[t + 1], ix[t + 2]])
				if keep.is_empty(): keep = PackedInt32Array([0, 0, 0])      # an empty piece keeps its place: else the stuffs behind it moved up by one (167: the water lay on the pale stones, the river was flat, 2026-12-30)
				arr[Mesh.ARRAY_INDEX] = keep
				out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
				out.surface_set_material(out.get_surface_count() - 1, m.mesh.surface_get_material(i))
			m.mesh = out
		if stone == null: continue
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var c := [Vector2(q[0], q[1]), Vector2(q[2], q[1]), Vector2(q[2], q[3]), Vector2(q[0], q[3])]
		for k in 4:
			var a: Vector2 = c[k]
			var b: Vector2 = c[(k + 1) % 4]
			_both_uv(st, [Vector3(a.x, a.y, q[4] - 0.5), Vector3(b.x, b.y, q[4] - 0.5), Vector3(b.x, b.y, q[4] - LIP), Vector3(a.x, a.y, q[4] - LIP)], [Vector3.FORWARD, Vector3.RIGHT, Vector3.BACK, Vector3.LEFT][k], true, [1.0, 1.0])
		for y in range(int(q[1] / 16.0), int(q[3] / 16.0)):      # what stands on it (steps) keeps its four sides
			for x in range(int(q[0] / 16.0), int(q[2] / 16.0)):
				var top = g._cell_top(x * 16.0 + 8.0, y * 16.0 + 8.0)
				if top == null or top < q[4] + 4.0: continue
				var x0 := x * 16.0 + 0.4
				var y0 := y * 16.0 + 0.4
				var d := [Vector2(x0, y0), Vector2(x0 + 15.2, y0), Vector2(x0 + 15.2, y0 + 15.2), Vector2(x0, y0 + 15.2)]
				for k in 4:
					var a: Vector2 = d[k]
					var b: Vector2 = d[(k + 1) % 4]
					_both_uv(st, [Vector3(a.x, a.y, top - 0.5), Vector3(b.x, b.y, top - 0.5), Vector3(b.x, b.y, q[4] - 1.0), Vector3(a.x, a.y, q[4] - 1.0)], [Vector3.FORWARD, Vector3.RIGHT, Vector3.BACK, Vector3.LEFT][k], true, [1.0, 1.0])
		st.generate_tangents()
		var l := MeshInstance3D.new()
		l.mesh = st.commit()
		l.mesh.surface_set_material(0, stone)
		g.world.add_child(l)
static func slabs(room: int, assets: String) -> Array: return _book(file_of(room, assets)).get("slabs", []) if covers(room, assets) else []
static func keeps(room: int, assets: String) -> bool: return _look(room, assets).get("keep", 0) != 0      # the drawn walls stay
static func own_water(room: int, assets: String) -> bool: return _look(room, assets).is_empty()            # the lake takes the place of the water of the room

const COMMON := """
uniform sampler2D crag : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D crag_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D soft_noise : filter_linear_mipmap, repeat_enable;
uniform vec3 him;        // units of the room, y up
uniform vec3 lens;
uniform float lake;
uniform float mossy = 1.0;
uniform float arid = 0.0;        // 1 = a hot dry place: nothing wet, no net of light from water
uniform vec3 dye = vec3(0.0);    // > 0: the masonry in another colour
varying vec2 lay;                // along the wall and up the curve of a vault; x < -9000 = from the place
uniform float brick = 0.0;       // masonry: units a picture of the texture, 0 = rock
uniform vec3 up_c = vec3(0.05, 0.62, 0.66);      // what shines up from the water
uniform vec3 tint = vec3(1.0);
uniform float ground = 0.0;      // height of the lowest floor
float web(vec2 q) {      // the net of light the water throws on the rock
	vec2 a = q / 46.0 + vec2(TIME * 0.05, TIME * 0.035);
	vec2 b = q / 38.0 - vec2(TIME * 0.045, TIME * 0.06);
	float n = abs(texture(soft_noise, a).r - 0.5) + abs(texture(soft_noise, b + 0.3).r - 0.5);
	return pow(clamp(1.0 - n * 5.0, 0.0, 1.0), 2.0);
}
uniform float plain = 0.0;       // plaster and timber: one colour with stains
uniform float lit = 1.0;         // a dark room before the Lantern (areas/labyrinth.gd)
uniform float wide_mix = 0.55;
uniform float vivid = 0.0;       // the rock keeps the colours of its picture (labyrinth)
uniform vec3 moss_c = vec3(0.085, 0.165, 0.050);
// The rough walls of the mines (lib/craggy.py): one picture on a flat wall looked flat (user 2027-01-02: "wirkt sehr flach").  Depth without a single polygon: the picture is pushed along the line of sight by its height (parallax), great bulges
// lean the surface, hollows lie in the shade, and the normal map is turned the right way (`leaning`; the old frame stood wrong on the walls in the north).
uniform sampler2D crag_h : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float craggy = 0.0;      // depth of the hollows in units, 0 = other rock
vec3 leaning(vec3 n, vec3 bump, float k) {
	vec3 a = abs(n);
	vec3 r = a.y > 0.75 || a.z >= a.x ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 0.0, 1.0);
	vec3 u = a.y > 0.75 ? vec3(0.0, 0.0, -1.0) : vec3(0.0, 1.0, 0.0);
	return normalize(n + (r * bump.x + u * bump.y) * k * 1.5);
}
vec2 sunk(vec2 q, vec2 way, float lod) {      // where the line of sight meets the rock
	way *= min(1.0, 1.6 / max(length(way), 0.001));
	vec2 stride = way * craggy / 118.0 / 9.0;
	float line = 1.0;
	float before = 1.0;
	float h = textureLod(crag_h, q, lod).r;
	for (int i = 0; i < 9 && h < line; i++) {
		q += stride;
		before = line - h;
		line -= 1.0 / 9.0;
		h = textureLod(crag_h, q, lod).r;
	}
	return q - stride * clamp((h - line) / max(h - line + before, 0.001), 0.0, 1.0);
}
vec3 rough_at(vec3 p, vec3 n, out vec3 bump) {
	vec3 a = abs(n);
	vec3 v = normalize(p - lens);
	vec2 q = a.y > 0.75 ? p.xz : a.z >= a.x ? vec2(p.x, -p.y) : vec2(p.z + 47.0, 71.0 - p.y);      // shifted: else the two walls of a corner are each other's mirror image
	vec2 way = a.y > 0.75 ? v.xz / max(abs(v.y), 0.15) : a.z >= a.x ? vec2(v.x, -v.y) / max(abs(v.z), 0.15) : vec2(v.z, -v.y) / max(abs(v.x), 0.15);
	q /= 118.0;
	float lod = max(0.0, log2(max(length(fwidth(p.xz)), fwidth(p.y)) * 0.7 * 512.0 / 118.0));
	q = sunk(q, way, lod);
	vec3 c = textureLod(crag, q, max(0.0, lod - 0.5)).rgb;
	bump = textureLod(crag_n, q, max(0.0, lod - 0.5)).xyz;
	vec2 w = q * 0.27 + 0.31;                 // the same rock four times as great: bulges as wide as he is tall
	float o = textureLod(crag_h, w, 4.0).r;
	vec2 g = vec2(textureLod(crag_h, w + vec2(0.014, 0.0), 4.0).r - o, textureLod(crag_h, w + vec2(0.0, 0.014), 4.0).r - o);
	bump.xy = clamp(bump.xy + vec2(-g.x, g.y) * 2.6, 0.02, 0.98);
	float h = textureLod(crag_h, q, lod).r;
	float over = max(textureLod(crag_h, q + vec2(-0.010, -0.016), lod).r, textureLod(crag_h, q + vec2(-0.019, -0.030), lod + 0.5).r - 0.12);      // what stands between it and the light from the upper left
	return c * mix(0.62, 1.16, smoothstep(0.10, 0.75, h)) * (1.0 - 0.45 * smoothstep(0.05, 0.40, over - h)) * mix(0.74, 1.20, smoothstep(0.25, 0.72, o));
}
vec3 rock_at(vec3 p, vec3 n, out vec3 bump, out float wet) {
	if (craggy > 0.0) {
		vec3 rough = rough_at(p, n, bump);
		wet = 0.0;
		return rough * tint;
	}
	vec3 k = pow(abs(n), vec3(4.0));
	k /= k.x + k.y + k.z;
	if (plain > 0.0) {
		float a = textureLod(soft_noise, p.xy / 60.0 + p.zz / 90.0, 0.0).r;
		float b = textureLod(soft_noise, vec2(p.x + p.z, p.y) / vec2(14.0, 90.0), 0.0).r;
		bump = vec3(0.5, 0.5, 1.0);
		wet = 0.0;
		return dye * (0.45 + 0.65 * a + 0.55 * b);
	}
	if (brick > 0.0) {
		vec2 q = lay.x > -9000.0 ? lay : abs(n.y) > 0.7 ? p.xz : abs(n.x) > abs(n.z) ? p.zy : p.xy;      // courses of cut stone, every second one shifted, no two alike
		float course = brick * 0.5;
		float row = floor(q.y / course);
		float shift = fract(sin(row * 12.9898) * 43758.5453);
		q.x += (mod(row, 2.0) * 0.5 + shift * 0.22) * brick;
		vec2 cell = vec2(floor(q.x / brick), row);
		float g1 = fract(sin(dot(cell, vec2(12.9898, 78.233))) * 43758.5453);
		float g2 = fract(sin(dot(cell, vec2(39.346, 11.135))) * 24634.6345);
		vec2 f = vec2(fract(q.x / brick) * brick, fract(q.y / course) * course);
		float grit = textureLod(soft_noise, q / 34.0, 0.0).r - 0.5;
		float worn = 0.55 + 0.9 * g2 + grit * 1.4;                // width of the rounded edge
		vec2 low = smoothstep(vec2(0.0), vec2(worn), f);
		vec2 high_ = smoothstep(vec2(0.0), vec2(worn), vec2(brick, course) - f);
		float wide = max(fwidth(q.x), fwidth(q.y));               // far away no joints, else they flicker
		float seen = smoothstep(1.6, 0.5, wide);
		float body = mix(0.86, low.x * low.y * high_.x * high_.y, seen);
		vec3 hue = mix(vec3(1.0), vec3(0.86, 1.02, 1.16), g2 * 0.5);
		vec3 m = dye * hue * (0.62 + 0.62 * g1 + grit * 0.9) * mix(0.30, 1.0, body);
		bump = vec3(0.5) + vec3((high_.x - low.x) * 0.38, (high_.y - low.y) * 0.38, 0.5) * vec3(seen, seen, 1.0) + vec3(grit * 0.25, grit * 0.18, 0.0);
		wet = 0.0;
		return m * mix(0.70, 1.12, textureLod(soft_noise, vec2((p.x + p.z) / 700.0, p.y / 500.0), 0.0).r) * tint;
	}
	float s = 118.0;
	vec2 f = vec2(1.0, -1.0);
	vec3 c = texture(crag, p.zy * f / s).rgb * k.x + texture(crag, p.xy * f / s).rgb * k.z + texture(crag, p.xz / s).rgb * k.y;
	bump = texture(crag_n, p.zy * f / s).xyz * k.x + texture(crag_n, p.xy * f / s).xyz * k.z + texture(crag_n, p.xz / s).xyz * k.y;
	vec3 wide = texture(crag, p.zy * f / 370.0 + 0.31).rgb * k.x + texture(crag, p.xy * f / 370.0 + 0.17).rgb * k.z + c * k.y;      // no pattern of equal stones on the great walls
	c = mix(c, wide, wide_mix * (1.0 - 0.45 * vivid));
	bump = mix(bump, vec3(0.5, 0.5, 1.0), 0.25);
	float grey = dot(c, vec3(0.33, 0.45, 0.22));
	float side = p.x + p.z;
	float runs = textureLod(soft_noise, vec2(side / 210.0, p.y / 1700.0), 0.0).r;
	float layer = textureLod(soft_noise, vec2(side / 1500.0, p.y / 190.0), 0.0).r;
	c = mix(c, vec3(grey) * vec3(0.92, 1.06, 1.10), 0.45 * (1.0 - vivid));
	c *= mix(0.70, 1.25, smoothstep(0.36, 0.64, layer)) * mix(0.72, 1.10, smoothstep(0.34, 0.60, runs));
	float moss = smoothstep(0.42, 0.62, textureLod(soft_noise, p.xz / 330.0 + p.y / 900.0, 0.0).r + (n.y - 0.72) * 0.55) * smoothstep(lake + 6.0, lake + 26.0, p.y) * smoothstep(190.0, 80.0, p.y - ground) * mossy;
	c = mix(c, moss_c * (0.6 + 1.5 * grey), moss * 0.70);
	wet = smoothstep(0.52, 0.36, runs) * (1.0 - moss) * (1.0 - arid);
	c *= mix(1.0, 0.62, smoothstep(lake + 10.0, lake + 1.0, p.y) * (1.0 - arid)) * tint;       // dark where the water stands
	return c;
}
vec3 shine(vec3 p, vec3 n, vec3 c) {      // what comes up from the lake
	float low = smoothstep(120.0, 0.0, p.y - lake);
	vec3 teal = up_c;
	return teal * c * low * low * (0.55 + 0.45 * max(0.0, -n.y + 0.6)) * 1.5 + teal * web(p.xz + p.y * 0.8) * smoothstep(30.0, 4.0, p.y - lake) * 0.10 * (1.0 - arid);
}
uniform float tall = 0.0;        // so much higher than the lowest floor the highest one lies (beyond a common room): the dark begins above it (144, 146)
float hush(float y) { return mix(1.0, 0.10, smoothstep(120.0, 270.0, y - ground - tall)); }      // up there it is dark
uniform sampler2D high : filter_linear, repeat_disable;
uniform vec2 zero;
uniform vec2 span;
uniform vec4 box;                // of the room
float height(vec2 q) { return textureLod(high, (q - zero) / span, 0.0).r; }      // the rock never moves (user 2026-12-25); the camera comes nearer instead (_keep_out)
"""
const ROCK := """
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
uniform vec3 origin;     // units of the world's zero in the room
COMMON
varying vec3 p;
void vertex() {
	lay = vec2(-9999.0);
	vec3 w = (MODEL_MATRIX * vec4(VERTEX.x, 0.0, VERTEX.z, 1.0)).xyz * 16.0;
	vec2 q = w.xz + origin.xz;
	float h = height(q) - VERTEX.y;
	p = vec3(q.x, h, q.y);
	VERTEX.y = h + origin.y;
}
void fragment() {
	float e = 3.0;
	float gx = height(p.xz + vec2(e, 0.0)) - height(p.xz - vec2(e, 0.0));
	float gz = height(p.xz + vec2(0.0, e)) - height(p.xz - vec2(0.0, e));
	vec3 n = normalize(vec3(-gx, 2.0 * e, -gz));
	vec3 bump;
	float wet;
	vec3 c = rock_at(p, n, bump, wet);
	bump = bump * 2.0 - 1.0;
	vec3 t = normalize(cross(vec3(0.0, 0.0, 1.0), n) + vec3(0.0001));
	vec3 m = (craggy > 0.0 ? leaning(n, bump, 0.9) : normalize(n + (t * bump.x + cross(n, t) * bump.y) * 0.9));
	NORMAL = normalize((VIEW_MATRIX * vec4(m, 0.0)).xyz);
	float dark = hush(p.y) * smoothstep(lake - 118.0, lake - 33.0, p.y) * lit;
	ALBEDO = c * dark;
	EMISSION = shine(p, m, c) * dark;
	ROUGHNESS = mix(0.86, 0.34, wet);
	SPECULAR = mix(0.25, 0.6, wet);
}
"""
const STONE := """
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
uniform vec3 origin;
COMMON
varying vec3 p;
varying vec3 nw;
void vertex() {
	lay = vec2(-9999.0);
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz * 16.0;
	p = vec3(w.x + origin.x, w.y - origin.y, w.z + origin.z);
	nw = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	vec3 way = him - lens;            // what hangs between the lens and him opens (325: a dripstone hid him wholly)
	float at_ = clamp(dot(p - lens, way) / max(dot(way, way), 1.0), 0.0, 1.0);
	if (max((1.0 - smoothstep(50.0, 75.0, distance(p, lens + way * at_))) * (1.0 - smoothstep(0.93, 1.0, at_)), 1.0 - smoothstep(80.0, 120.0, distance(p, lens))) > fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))))) { discard; }
	vec3 bump;
	float wet;
	vec3 n = normalize(nw);
	vec3 c = rock_at(p, n, bump, wet);
	bump = bump * 2.0 - 1.0;
	vec3 t = normalize(cross(vec3(0.0, 1.0, 0.0), n) + vec3(0.0001));
	NORMAL = normalize((VIEW_MATRIX * vec4((craggy > 0.0 ? leaning(n, bump, 0.7) : normalize(n + (t * bump.x + cross(n, t) * bump.y) * 0.7)), 0.0)).xyz);
	ALBEDO = c * hush(p.y * 0.8);
	EMISSION = shine(p, n, c);
	ROUGHNESS = 0.45;
	SPECULAR = 0.5;
}
"""
const HALL := """
shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
uniform vec3 origin;
uniform float deep_up = 120.0;
uniform float by_place = 0.0;
uniform float high0 = 120.0;      // from here it gets dark
COMMON
varying vec3 p;
varying vec3 nw;
void vertex() {
	lay = by_place > 0.5 ? vec2(-9999.0) : UV;
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz * 16.0;
	p = vec3(w.x + origin.x, w.y - origin.y, w.z + origin.z);
	nw = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	vec3 bump;
	float wet;
	vec3 n = normalize(nw);
	vec3 c = rock_at(p, n, bump, wet);
	bump = bump * 2.0 - 1.0;
	vec3 t = normalize(cross(vec3(0.0, 1.0, 0.0), n) + vec3(0.0001));
	NORMAL = normalize((VIEW_MATRIX * vec4((craggy > 0.0 ? leaning(n, bump, 0.7) : normalize(n + (t * bump.x + cross(n, t) * bump.y) * 0.7)), 0.0)).xyz);
	float out_ = max(max(box.x - p.x, p.x - box.z), max(box.y - p.z, p.z - box.w)) - 14.0;      // it loses itself in the shade: upwards and beyond the ends of the room
	ALBEDO = c * (1.0 - smoothstep(0.0, deep_up, p.y - high0)) * (1.0 - smoothstep(0.0, 110.0, out_)) * smoothstep(-62.0, 4.0, p.y - ground + 6.0);
	EMISSION = vec3(0.0);
	ROUGHNESS = 0.85;
	SPECULAR = 0.25;
}
"""
# Walls of rock of our own (cavern.py "screens"): what would hide him opens before the lens
const SCREEN_WINDOW := """
	vec3 way = him - lens;
	float at_ = dot(p - lens, way) / max(dot(way, way), 1.0);
	float off = distance(p, lens + way * at_);
	float hides = wall.w;             // the wall as a whole: does it stand between them?  Opens and closes slowly (_follow_screens)
	float open = max(smoothstep(50.0, 30.0, off) * smoothstep(0.98, 0.92, at_) * hides, smoothstep(70.0, 30.0, distance(p, lens)));
	if (open > fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))))) { discard; }
"""
var screens: Array = []                # [node, own room, -, its line (direction across it, place), how far it is open, -1 = not set yet]
const WALL_FADE := 0.7                 # seconds
var screen_mat: ShaderMaterial
var stone_mat: ShaderMaterial
func free_cells(n: int) -> Array: return _book(file_of(n, g.assets_base)).get("free", []) if FileAccess.file_exists(file_of(n, g.assets_base)) else []      # cells of the rooms beside it he may walk on to
func open_ways(n: int) -> Array: return _book(file_of(n, g.assets_base)).get("open", []) if FileAccess.file_exists(file_of(n, g.assets_base)) else []

func _more(w: Array) -> float: return 6.0 if int(w[3]) == 0 else 1.0      # a dark niche stays behind the round arch: its corners stood out beside it
func _tall(w: Array) -> float: return 48.0 if int(w[3]) == 0 else 42.0
func _screen(q: Dictionary) -> void:     # a wall of rough rock: side of the room it closes, plane, from a to b, holes [middle, width, floor, 1 = dark], signs [middle, height]
	var ns: bool = q.side in "NS"
	var into := 1.0 if q.side in "NW" else -1.0      # which way the room lies
	var rough := FastNoiseLite.new()
	rough.seed = int(q.own)
	rough.frequency = 0.045
	rough.fractal_octaves = 3
	var thick: float = q.thick
	var lump: bool = q.has("lump")         # a rock of its own beside the floor
	var ridge: bool = q.has("ridge")       # a low wall between two rooms that touch: thin, he walks right beside it
	var swell := 9.0 if lump else clampf(thick * 0.10, 0.9, 3.0) if ridge else 6.0
	var place := func(u: float, v: float, d: float) -> Vector3:      # d = 0 the face to the room .. 1 the back
		var k := 0.0
		if lump or q.has("round"):
			var e := absf((u - (q.a + q.b) * 0.5) / ((q.b - q.a) * 0.5))
			var h := clampf((v - q.low) / (q.top - q.low), 0.0, 1.0)
			u = lerpf(u, (q.a + q.b) * 0.5, 0.20 * smoothstep(0.55, 1.0, h) * e)      # rounded, not a box
			v -= 22.0 * smoothstep(0.45, 1.0, e) * smoothstep(0.6, 1.0, h)
			k = 6.0 * (1.0 - e)
		var o := rough.get_noise_3d(u, v, d * 40.0)
		var o2 := rough.get_noise_3d(u + 300.0, v, d * 40.0)
		var near := 1.0
		if ridge: near = smoothstep(0.0, 12.0, minf(u - q.a, q.b - u))
		if q.has("lintel"): near = 0.0      # small pieces side by side: no swelling, else their edges gape
		for w in q.holes: near = minf(near, smoothstep(0.0, 26.0, maxf(absf(u - w[0]) - w[1] * 0.5 - 6.0, v - w[2] - 50.0)))      # at an opening it is even
		var x: float = q.plane - into * (3.0 + d * thick + (k * d if lump else 0.0)) + into * o * swell * near
		if int(q.joined) == 1 and not ridge and d < 0.5: x = q.plane + into * (1.0 + 2.0 * (o + 1.0) * near)      # wholly before the side of the next room's floor: they cut through each other and flickered (149)
		var y := v + o2 * 7.0 * near
		return g._at(u + o2 * 5.0 * near, x, y) if ns else g._at(x, u + o2 * 5.0 * near, y)
	var free := func(u: float, v: float, d: float) -> bool: return q.holes.any(func(w): return (int(w[3]) == 0 or d < 0.5) and absf(u - w[0]) < w[1] * 0.5 + _more(w) and v > w[2] - 2.0 and v < w[2] + _tall(w))
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(0)
	var quad := func(p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3) -> void:
		for v in [p0, p1, p2, p0, p2, p3]: st.add_vertex(v)
	var us: Array = [q.a]
	while us[-1] < q.b - 0.1: us.append(minf(us[-1] + 9.0, q.b))
	var vs: Array = [q.low]
	while vs[-1] < q.top - 0.1: vs.append(minf(vs[-1] + 9.0, q.top))
	for w in q.holes:                      # edges exactly at an opening
		for u in [w[0] - w[1] * 0.5 - _more(w), w[0] + w[1] * 0.5 + _more(w)]: us.append(u)
		vs.append(w[2] + _tall(w))
		vs.append(w[2] - 2.0)
	us.sort()
	vs.sort()
	for d in [0.0, 1.0]:
		for i in us.size() - 1:
			for j in vs.size() - 1:
				if us[i + 1] - us[i] < 0.01 or vs[j + 1] - vs[j] < 0.01 or free.call((us[i] + us[i + 1]) * 0.5, (vs[j] + vs[j + 1]) * 0.5, d): continue
				var c: Array = [place.call(us[i], vs[j], d), place.call(us[i + 1], vs[j], d), place.call(us[i + 1], vs[j + 1], d), place.call(us[i], vs[j + 1], d)]
				if (d < 0.5) == (ns == (into > 0.0)): quad.call(c[3], c[2], c[1], c[0])
				else: quad.call(c[0], c[1], c[2], c[3])
	var deep := [0.0, 0.33, 0.66, 1.0] if lump else [0.0, 1.0]
	for k in deep.size() - 1:
		for i in us.size() - 1: _both(st, place.call(us[i], q.top, deep[k]), place.call(us[i + 1], q.top, deep[k]), place.call(us[i + 1], q.top, deep[k + 1]), place.call(us[i], q.top, deep[k + 1]), Vector3.UP)
		for u in [q.a, q.b]:
			for j in vs.size() - 1: _both(st, place.call(u, vs[j], deep[k]), place.call(u, vs[j + 1], deep[k]), place.call(u, vs[j + 1], deep[k + 1]), place.call(u, vs[j], deep[k + 1]), (Vector3.RIGHT if ns else Vector3.BACK) * (1.0 if u == q.b else -1.0))
	for w in q.holes:                      # the inside of an opening
		var l: float = w[0] - w[1] * 0.5 - _more(w)
		var r: float = w[0] + w[1] * 0.5 + _more(w)
		for e in [[l, w[2] - 2.0, l, w[2] + _tall(w), Vector3.RIGHT if ns else Vector3.BACK], [r, w[2] - 2.0, r, w[2] + _tall(w), Vector3.LEFT if ns else Vector3.FORWARD], [l, w[2] + _tall(w), r, w[2] + _tall(w), Vector3.DOWN]]:
			_both(st, place.call(e[0], e[1], 0.0), place.call(e[2], e[3], 0.0), place.call(e[2], e[3], 1.0 if int(w[3]) == 0 else 0.8), place.call(e[0], e[1], 1.0 if int(w[3]) == 0 else 0.8), e[4])
	st.index()
	st.generate_normals()
	var n := MeshInstance3D.new()
	n.mesh = st.commit()
	if screen_mat == null:
		screen_mat = _paint(HALL.replace("render_mode cull_disabled", "render_mode cull_back").replace("varying vec3 nw;", "varying vec3 nw;\ninstance uniform vec4 wall = vec4(0.0);").replace("	vec3 c = rock_at", SCREEN_WINDOW + "	vec3 c = rock_at").replace("* (1.0 - smoothstep(0.0, 110.0, out_)) ", "").replace("* smoothstep(-62.0, 4.0, p.y - ground + 6.0)", ""))
		screen_mat.set_shader_parameter("high0", 9999.0)
	n.material_override = screen_mat
	var mid: float = q.plane - into * (3.0 + thick * 0.5)
	var line := Vector3(0, 1, mid) if ns else Vector3(1, 0, mid)
	n.set_instance_shader_parameter("wall", Vector4(line.x, line.y, mid, 0))
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(n)
	screens.append([n, int(q.own), false, line, -1.0])
	for s in q.signs:
		var b := MeshInstance3D.new()
		var plate := BoxMesh.new()
		plate.size = Vector3(20, 17, 2.6)
		b.mesh = plate
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(0.50, 0.50, 0.47)
		m.roughness = 0.8
		b.material_override = m
		n.add_child(b)
		var at := Vector2(s[0], q.plane + into * (6.0 if int(q.joined) == 1 else 3.5)) if ns else Vector2(q.plane + into * (6.0 if int(q.joined) == 1 else 3.5), s[0])
		b.position = g._at(at.x, at.y, s[1])
		b.rotation_degrees.y = (0.0 if into > 0.0 else 180.0) if ns else (90.0 if into > 0.0 else -90.0)
		var face := MeshInstance3D.new()
		var sheet := QuadMesh.new()
		sheet.size = Vector2(17, 14)
		face.mesh = sheet
		var ink := StandardMaterial3D.new()
		ink.albedo_texture = _tex("dungeon_rooms/nole_tablet.png")
		ink.roughness = 0.8
		face.material_override = ink
		face.position.z = 1.45
		b.add_child(face)

func _stone_of_floor() -> Array:         # [top, side] of the floor of this room
	var floor_: Node3D = g._room_part(g.number, "Floor")
	var top: Material = null
	var side: Material = null
	var spare: Material = null
	if floor_ != null:
		for m: MeshInstance3D in floor_.find_children("*", "MeshInstance3D", true, false):
			for i in m.mesh.get_surface_count():
				var q := m.get_active_material(i)      # as it lies in the room: some stones have real depth (flow.gd)
				if q == null: continue
				if spare == null and ["_bank", "_rock"].any(func(w): return q.resource_name.contains(w)): spare = q      # 168: a brook between banks, no floor
				if top == null and ["_floor", "_earth", "_plates", "_moss"].any(func(w): return q.resource_name.contains(w)): top = q
				elif side == null and ["_block", "_wall", "_crag", "lab_rock"].any(func(w): return q.resource_name.contains(w)): side = q
		floor_.queue_free()
	if top == null: top = spare if spare != null else side
	return [top, side if side != null else top]      # 177 has plates only
# the stone a way out goes on with: of the walls of the floor round the door that look the same way, one for the front, one for the flanks (149: brown in the east, pale in the south; 195: the first stone of the list was
# a violet block at the other end of the room, user 2026-12-30)
func _stone_beside(ns: bool, u: float, line: float, z: float) -> Array:      # [front, flanks], null = none near
	var much := [{}, {}]                  # stone -> how much of it stands near (area, less with the distance)
	var found := [null, null]
	var block: Material = null
	var floor_: Node3D = g._room_part(g.number, "Floor")
	if floor_ == null: return found
	for m: MeshInstance3D in floor_.find_children("*", "MeshInstance3D", true, false):
		var rel := Transform3D.IDENTITY
		var k: Node = m
		while k != floor_ and k is Node3D:
			rel = (k as Node3D).transform * rel
			k = k.get_parent()
		for i in m.mesh.get_surface_count():
			var mat := m.get_active_material(i)
			if mat == null or not ["_block", "_wall", "_crag", "lab_rock", "th_dark"].any(func(w): return mat.resource_name.contains(w)): continue
			if block == null and mat.resource_name.contains("_block"): block = mat
			var arr: Array = m.mesh.surface_get_arrays(i)
			var v: PackedVector3Array = rel * (arr[Mesh.ARRAY_VERTEX] as PackedVector3Array)
			var q: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]
			var ix: PackedInt32Array = arr[Mesh.ARRAY_INDEX] if arr[Mesh.ARRAY_INDEX] != null else PackedInt32Array(range(v.size()))
			for t in range(0, ix.size(), 3):
				var p := (v[ix[t]] + v[ix[t + 1]] + v[ix[t + 2]]) / 3.0
				if p.y > z - 2.0 or p.y < z - 120.0 or (p.z if ns else p.x) > line + 1.5: continue      # not the room's own piece of way: that has one stone all round
				var n := rel.basis * q[ix[t]]
				var w := 0 if (n.z if ns else n.x) > 0.7 else 1 if (n.x if ns else n.z) > 0.7 else -1      # the flanks in the east and south: those the camera sees
				if w < 0: continue
				var far := absf((p.x if ns else p.z) - u) + absf((p.z if ns else p.x) - line)
				var area := (v[ix[t + 1]] - v[ix[t]]).cross(v[ix[t + 2]] - v[ix[t]]).length()
				much[w][mat] = much[w].get(mat, 0.0) + area / pow(24.0 + far, 2.0)
	for w in 2:
		var most := 0.0
		for mat in much[w]: if much[w][mat] > most:
			most = much[w][mat]
			found[w] = mat
	if found[0] == null and found[1] == null: found = [block, block]      # the rock of the cave stands round it (161 162)
	floor_.queue_free()
	return found
func _skirts() -> void:                  # sides for the thin pieces of way through a door that stand free now (cavern.py skirts)
	var mat: Material = _stone_of_floor()[1]
	if mat == null or info.get("skirts", []).is_empty(): return
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for c in info.skirts:
		for k in 4:
			if float(c[3 + k]) <= 0.0: continue
			var n: Vector2 = [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)][k]
			var mid := Vector2(c[0] * 16.0 + 8.0, c[1] * 16.0 + 8.0) + n * 7.9
			var a := mid + Vector2(-n.y, n.x) * 8.0
			var b := mid - Vector2(-n.y, n.x) * 8.0
			st.set_normal(Vector3(n.x, 0, n.y))
			for q in [[a, 0.4], [b, 0.4], [b, c[3 + k]], [a, 0.4], [b, c[3 + k]], [a, c[3 + k]]]:
				st.set_uv(Vector2(q[0].x + q[0].y, q[1]) / 128.0)
				st.add_vertex(g._at(q[0].x, q[0].y, float(c[2]) - float(q[1])))
	st.generate_tangents()
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	mat = mat.duplicate()
	if mat is BaseMaterial3D: mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.material_override = mat
	root.add_child(m)
func _slabs() -> void:                   # pieces of way of our own between two rooms whose doors do not meet (cavern.py between), of the stone of their floors
	var stone := _stone_of_floor()
	var top: Material = stone[0]
	var side: Material = stone[1]
	var cells := {}
	for c in info.slabs: if int(c[3]) == 0: cells[Vector2i(int(c[0]), int(c[1]))] = float(c[2])
	var tops := SurfaceTool.new()
	var sides := SurfaceTool.new()
	for st in [tops, sides]: st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for c: Vector2i in cells:
		var z: float = cells[c]
		var x0 := c.x * 16.0
		var y0 := c.y * 16.0
		tops.set_normal(Vector3.UP)
		for q in [[0, 0], [16, 0], [16, 16], [0, 0], [16, 16], [0, 16]]:
			tops.set_uv(Vector2(x0 + q[0], y0 + q[1]) / 128.0)
			tops.add_vertex(g._at(x0 + q[0], y0 + q[1], z))
		for e in [[Vector2i(1, 0), 16, 16, 16, 0], [Vector2i(-1, 0), 0, 0, 0, 16], [Vector2i(0, 1), 0, 16, 16, 16], [Vector2i(0, -1), 16, 0, 0, 0]]:
			var deep := 30.0
			if cells.has(c + e[0]):          # a step
				deep = z - float(cells[c + e[0]])
				if deep < 1.0: continue
			sides.set_normal(Vector3(e[0].x, 0, e[0].y))
			for q in [[e[1], e[2], 0], [e[3], e[4], 0], [e[3], e[4], deep], [e[1], e[2], 0], [e[3], e[4], deep], [e[1], e[2], deep]]:
				sides.set_uv(Vector2(x0 + q[0] + y0 + q[1], q[2]) / 128.0)
				sides.add_vertex(g._at(x0 + q[0], y0 + q[1], z - q[2]))
	for p in [[tops, top], [sides, side if side != null else top]]:
		p[0].generate_tangents()
		var n := MeshInstance3D.new()
		n.mesh = p[0].commit()
		var m: Material = p[1].duplicate() if p[1] != null else null
		if m is BaseMaterial3D: m.cull_mode = BaseMaterial3D.CULL_DISABLED
		n.material_override = m
		root.add_child(n)

func _both(st: SurfaceTool, p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3, out_: Vector3) -> void:      # a quad that looks to that side
	var way := (p1 - p0).cross(p2 - p0)
	for v in ([p0, p2, p1, p0, p3, p2] if way.dot(out_) > 0.0 else [p0, p1, p2, p0, p2, p3]): st.add_vertex(v)

var rough: Array = []                  # materials of the rough walls: their depth follows the lens (rough_at)
func _follow_screens() -> void:
	for m in rough: m.set_shader_parameter("lens", g.cam.global_position * 16.0 + Vector3(org.x, -flo, org.y))
	for m in [screen_mat, stone_mat]:
		if m == null: continue
		m.set_shader_parameter("him", (g.hero.global_position + Vector3(0, 1.0, 0)) * 16.0 + Vector3(org.x, -flo, org.y))
		m.set_shader_parameter("lens", g.cam.global_position * 16.0 + Vector3(org.x, -flo, org.y))
	var him := Vector2(g.hero.global_position.x * 16.0 + org.x, g.hero.global_position.z * 16.0 + org.y)
	var lens := Vector2(g.cam.global_position.x * 16.0 + org.x, g.cam.global_position.z * 16.0 + org.y)
	for s in screens:                      # nothing here is switched on or off at once (user 2026-12-28: the wall of 149 was gone hard as soon as he stood in 151: 'Das ist wirklich nicht gut')
		var n := Vector2(s[3].x, s[3].y)
		var between: bool = (him.dot(n) - s[3].z) * signf(lens.dot(n) - s[3].z) < 2.0
		var to := move_toward(s[4], 1.0 if between else 0.0, g.get_process_delta_time() / WALL_FADE) if s[4] >= 0.0 else 1.0 if between else 0.0
		if to == s[4]: continue
		s[4] = to
		s[0].set_instance_shader_parameter("wall", Vector4(n.x, n.y, s[3].z, smoothstep(0.0, 1.0, to)))

const CAPS := """
shader_type spatial;
render_mode cull_disabled, diffuse_burley;
uniform vec3 origin;
COMMON
varying vec3 p;
varying vec3 own;
uniform vec3 cap_a = vec3(0.04, 0.72, 0.62);
uniform vec3 cap_b = vec3(0.10, 0.36, 0.95);
uniform vec3 cap_c = vec3(0.58, 0.20, 0.95);
uniform float glass = 0.0;
varying float top;
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz * 16.0;
	p = vec3(w.x + origin.x, w.y - origin.y, w.z + origin.z);
	vec3 at = MODEL_MATRIX[3].xyz;
	float a = fract(sin(dot(floor(at.xz * 7.0), vec2(12.9898, 78.233))) * 43758.5453);
	own = a < 0.62 ? cap_a : a < 0.86 ? cap_b : cap_c;
	own *= 0.75 + 0.25 * sin(TIME * (0.5 + a) + a * 30.0);
	top = COLOR.r;
}
void fragment() {
	ALBEDO = mix(vec3(0.55, 0.60, 0.52), own * 0.6 + 0.15, top);
	EMISSION = own * mix(0.06, 0.85, top);
	EMISSION *= mix(1.0, 0.25 + 1.1 * pow(1.0 - abs(dot(NORMAL, VIEW)), 1.5), glass);
	ROUGHNESS = mix(0.6, 0.12, glass);
	BACKLIGHT = own * 0.3;
}
"""
const VINE := """
shader_type spatial;
render_mode cull_disabled, diffuse_burley;
uniform vec3 origin;
COMMON
varying vec3 p;
varying float hang;
varying float sway;
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz * 16.0;
	p = vec3(w.x + origin.x, w.y - origin.y, w.z + origin.z);
	vec3 at = MODEL_MATRIX[3].xyz;
	hang = UV.y;
	sway = fract(at.x * 3.7 + at.z * 1.9);
	VERTEX.x += sin(TIME * 0.9 + sway * 20.0 + UV.y * 3.0) * 0.10 * UV.y;
	VERTEX.z += cos(TIME * 0.7 + sway * 14.0 + UV.y * 2.0) * 0.06 * UV.y;
}
void fragment() {
	ALBEDO = mix(vec3(0.050, 0.13, 0.035), vec3(0.14, 0.30, 0.07), COLOR.r) * mix(0.55, 1.0, hang) * (0.8 + 0.4 * sway);
	ROUGHNESS = 0.8;
	BACKLIGHT = vec3(0.05, 0.10, 0.02);
}
"""
const SHAFT := """
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;
uniform sampler2D soft_noise : filter_linear_mipmap, repeat_enable;
uniform float strong = 0.2;
uniform float lost = 0.18;
uniform vec3 shaft_c = vec3(0.66, 0.90, 0.95);
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;
void fragment() {
	float edge = pow(abs(dot(normalize(NORMAL), normalize(VIEW))), 1.8);
	float dust = texture(soft_noise, vec2(UV.x * 2.0 + TIME * 0.006, UV.y * 0.35 - TIME * 0.012)).r;
	float rays = texture(soft_noise, vec2(UV.x * 5.0 + TIME * 0.004, 0.37)).r;
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depth_tex, SCREEN_UV).r, 1.0);
	float soft = clamp((VERTEX.z - v.z / v.w) * 0.6, 0.0, 1.0);
	ALBEDO = shaft_c * edge * soft * (0.45 + 0.9 * dust) * (0.35 + 1.1 * smoothstep(0.35, 0.65, rays)) * strong * smoothstep(1.0, 0.72, UV.y) * smoothstep(0.0, lost, UV.y) * smoothstep(3.0, 20.0, -VERTEX.z);
}
"""
const MIST := """
shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled;
uniform sampler2D soft_noise : filter_linear_mipmap, repeat_enable;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;
uniform float way = 1.0;
uniform float thick = 0.3;
uniform vec3 mist_c = vec3(0.16, 0.40, 0.43);
varying vec3 at;
void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float a = texture(soft_noise, at.xz / 26.0 + vec2(TIME * 0.006, TIME * 0.004) * way).r;
	float b = texture(soft_noise, at.xz / 11.0 - vec2(TIME * 0.011, -TIME * 0.007) * way).r;
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depth_tex, SCREEN_UV).r, 1.0);
	float soft = clamp((VERTEX.z - v.z / v.w) * 1.1, 0.0, 1.0);
	ALBEDO = mist_c;
	ALPHA = smoothstep(0.42, 0.72, a * 0.62 + b * 0.38) * thick * soft;
}
"""

const ROOF := """
shader_type spatial;
render_mode unshaded, cull_front, depth_draw_never, shadows_disabled, fog_disabled;
uniform sampler2D soft_noise : filter_linear_mipmap, repeat_enable;
varying vec3 d;
uniform vec3 roof_c = vec3(0.020, 0.105, 0.125);
void vertex() { d = normalize(VERTEX); }
void fragment() {      // the far rock of the cave, only just to be seen: folds that hang down, darker the higher
	vec3 n = normalize(d);
	float a = atan(n.x, n.z) / 6.2831853;
	float fold = texture(soft_noise, vec2(a * 5.0, n.y * 0.5)).r;
	float fine = texture(soft_noise, vec2(a * 17.0, n.y * 2.2 + 0.4)).r;
	float rock = smoothstep(0.30, 0.72, fold * 0.65 + fine * 0.35);
	ALBEDO = roof_c * mix(0.30, 1.0, rock) * mix(1.0, 0.16, smoothstep(0.0, 0.62, n.y));
}
"""

static var soft: ImageTexture
static func _noise() -> ImageTexture:
	if soft == null:
		var n := FastNoiseLite.new()
		n.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		n.frequency = 0.012
		n.fractal_octaves = 4
		var i := n.get_seamless_image(256, 256)
		i.generate_mipmaps()
		soft = ImageTexture.create_from_image(i)
	return soft
static var pictures := {}
const TerrainPaint := preload("res://terrain_paint.gd")
func _tex(file: String, linear := false) -> Texture2D:
	if not pictures.has(file):
		var img := Image.load_from_file(g.assets_base.path_join(file))
		if img == null: return null
		img.generate_mipmaps(linear)
		pictures[file] = ImageTexture.create_from_image(img)
	return pictures[file]

var high_: ImageTexture
func _high() -> ImageTexture:
	if high_ == null: high_ = ImageTexture.create_from_image(heights)
	return high_
static func _v(a: Array) -> Vector3: return Vector3(a[0], a[1], a[2])
static func _c(a: Array) -> Color: return Color(a[0], a[1], a[2])
static var programs := {}
# The camera of the original does not give way (massan.gd _camera_of_old): turned round, the rock about the room stood before it (175 355).  What lies on the line of sight before the room is left out
const BEFORE_ROOM := """
uniform vec3 old_way = vec3(0.0);      // the way it looks, 0 = the free camera
uniform vec4 old_room = vec4(0.0);     // west, north, east, south
uniform vec2 old_tall = vec2(0.0);     // lowest and highest floor
uniform float void_below = -99999.0;   // as in the original (info "dark"): the rock that fell away behind the room is not drawn, there is black
bool before_room(vec3 at) {
	if (old_way.y == 0.0) { return false; }
	vec3 a = (vec3(old_room.x, old_tall.x, old_room.y) - at) / old_way;
	vec3 b = (vec3(old_room.z, old_tall.y, old_room.w) - at) / old_way;
	vec3 lo = min(a, b);
	vec3 hi = max(a, b);
	float in_ = max(lo.x, max(lo.y, lo.z));
	return in_ > 1.0 && in_ < min(hi.x, min(hi.y, hi.z));
}
"""
var old_way := Vector3(9, 9, 9)
var old_mats := 0
func _open_before() -> void:             # every picture
	var way := Vector3.ZERO
	if g.get("free_cam") == false:
		way = -g.cam.global_basis.z
		for k in 3: if absf(way[k]) < 0.0001: way[k] = 0.0001
	if way.is_equal_approx(old_way) and old_mats == mats.size(): return
	old_way = way
	old_mats = mats.size()
	for m in mats:
		if not m is ShaderMaterial: continue
		m.set_shader_parameter("old_way", way)
		m.set_shader_parameter("old_room", Vector4(info.box[0], info.box[1], info.box[2], info.box[3]))
		m.set_shader_parameter("old_tall", Vector2(float(info.get("low", 0.0)), float(info.get("hi", 0.0)) + 40.0))
func _paint(code: String) -> ShaderMaterial:
	if not programs.has(code):
		programs[code] = Shader.new()
		var whole := code.replace("COMMON", COMMON)
		if code.contains("COMMON") and whole.contains("varying vec3 p;"): whole = whole.replace("varying vec3 p;", BEFORE_ROOM + "varying vec3 p;").replace("void fragment() {", "void fragment() {\n	if (p.y < void_below || !IN_SHADOW_PASS && before_room(p)) { discard; }")
		programs[code].code = whole
	var m := ShaderMaterial.new()
	m.shader = programs[code]
	var stone: String = look.get("crag", "cave_kit/cave_crag")
	var colour: Texture2D
	var relief: Texture2D
	if g.data.get("area", "") != "labyrinth" and TerrainPaint.WALLS.has(stone):
		colour = TerrainPaint.picture(g.assets_base, TerrainPaint.WALLS[stone])
		relief = TerrainPaint.picture(g.assets_base, "mine_n" if TerrainPaint.WALLS[stone] in ["mine", "lava"] else "cave_n")      # round knolls, no slabs
	if colour == null or relief == null:
		colour = _tex(stone + ".png")
		relief = _tex(stone + "_n.png", true)
	else:
		m.set_shader_parameter("wide_mix", 0.18)
		if TerrainPaint.WALLS[stone] in ["mine", "lava"]:
			m.set_shader_parameter("crag_h", TerrainPaint.picture(g.assets_base, "mine_h"))
			m.set_shader_parameter("craggy", 5.0)
			rough.append(m)
	for q in [["crag", colour], ["crag_n", relief], ["soft_noise", _noise()], ["lake", info.lake], ["origin", Vector3(g.ORIGIN.x, g.FLOOR, g.ORIGIN.y)]]: m.set_shader_parameter(q[0], q[1])
	for q in ["up_c", "tint"]:
		if look.has(q): m.set_shader_parameter(q, _v(look[q]))
	if g.data.get("area", "") == "mine" and look.has("up_c"): m.set_shader_parameter("up_c", _v(look.up_c) * 0.42)      # the light from the lava washed the rock out to bright orange; in the drawing its foot is dark (2027-01-02)
	var gloom: Vector3 = GLOOM.get(stone, Vector3.ONE) if g.data.get("area", "") == "labyrinth" else Vector3.ONE
	if gloom != Vector3.ONE: m.set_shader_parameter("tint", (_v(look.tint) if look.has("tint") else Vector3.ONE) * gloom)
	if look.get("dry", 0) != 0: m.set_shader_parameter("arid", 1.0)
	if look.has("moss"): m.set_shader_parameter("mossy", float(look.moss))
	if look.has("crag"):
		m.set_shader_parameter("vivid", 1.0)
	if look.has("moss_c"): m.set_shader_parameter("moss_c", _v(look.moss_c))
	if code.contains("COMMON"):
		for q in [["high", _high()], ["zero", Vector2(info.x, info.y)], ["span", Vector2(info.w, info.h) * info.res], ["box", Vector4(info.box[0], info.box[1], info.box[2], info.box[3])]]: m.set_shader_parameter(q[0], q[1])
	m.set_shader_parameter("ground", float(info.get("low", 0.0)))
	if code.contains("COMMON"): m.set_shader_parameter("tall", maxf(0.0, float(info.get("hi", 0.0)) - float(info.get("low", 0.0)) - 110.0))
	if code.contains("COMMON"): mats.append(m)
	return m

func prepare(owner_: Node) -> void:
	g = owner_
	org = g.ORIGIN
	flo = g.FLOOR
	info = _book(file_of(g.number, g.assets_base))
	look = info.get("look", {})
	heights = Image.create_from_data(int(info.w), int(info.h), false, Image.FORMAT_RH, FileAccess.get_file_as_bytes(file_of(g.number, g.assets_base).replace(".json", ".bin")))
	if int(info.get("dome", 0)) == 1:
		_no_stumps()
		_nothing_below()
		if g.number in MINE_BASINS or _whole():
			# Hideout: this rock came up through the floor, as green ground between the spikes (188 194 204 ..) and as a grey block before the slope (192 193).
			# The floor model includes the cliffs around the lava. Keep the
			# back walls, drop the terrain inside the box below the cut.
			if g.number not in MINE_BASINS: heights.fill(Color(info.lake - 400.0, 0, 0))
			var first := Vector2i(int((info.box[0] - info.x) / info.res), int((info.box[1] - info.y) / info.res))
			var last := Vector2i(int((info.box[2] - info.x) / info.res), int((info.box[3] - info.y) / info.res))
			heights.fill_rect(Rect2i(first + Vector2i.ONE, last - first), Color(info.lake - 400.0, 0, 0))

# mine.gd draws these basins on the actual lava cells. A second rectangular
# lake covered the empty corner of the L-shaped hall in 264.
const MINE_BASINS := [251, 263, 264]
const GLOOM := {"labyrinth_things/lab_rock": Vector3(.40, .55, .33), "labyrinth_things/lab_rock_hot": Vector3(.40, .22, .20)}      # the rock round King Nole's labyrinth as dark as its floors' own (terrain_paint.gd LABYRINTH; user 2027-01-02)
func _whole() -> bool: return g.number >= 174 and g.number <= 182 or g.number >= 184 and g.number <= 225 or g.number >= 270 and g.number <= 354 or g.number >= 803 and g.number <= 807 or g.number == 532      # built whole as drawn, with walls: no rock of ours in and under them

func build(owner_: Node) -> void:
	prepare(owner_)
	root = Node3D.new()
	g.world.add_child(root)
	its_walls = g.walls
	if look.get("inside", 0) != 0:      # a built room is a closed room (user 2026-12-25: a cave or a second wall round it looked pasted): its own walls go on and close above it
		if int(info.get("dark", 0)) == 1:      # as in the original (user 2026-12-30): no vault over it, the walls end at their drawn height, black above (the stairs of Mir's tower ran into the vault)
			_warm_light()
			return
		_vaults()
		for q in info.shafts: _shaft(q)
		_air()
		_warm_light()
		return
	if g.number not in [176, 181]: # black shafts between the ledges and around the pillars
		_rock()
		if look.get("cloud", 0) == 0 and info.get("abyss", 0) == 0 and g.number != 177 and g.number not in MINE_BASINS and not (g.number >= 184 and g.number <= 225) and g.number not in [272, 275, 279, 280, 532] and not (g.number >= 291 and g.number <= 354): _lake()      # the hideout stands over black, as drawn
	_wisps()
	_halls()
	for q in info.falls: _fall(q)
	for q in info.get("next", []): _neighbour(q)
	for q in info.get("mouths", []) if int(info.get("dark", 0)) == 0 else []: if _way_of(q) == null: _mouth(q)      # their dark openings belonged to the rock at the doors
	for q in info.get("screens", []) if int(info.get("dark", 0)) == 0 else []: if not _instead(q): _screen(q)      # as in the original no rock before the ways out
	if int(info.get("dark", 0)) == 1:
		_tongues()
		_close_sides()
		_doors_behind()
	if int(info.get("dome", 0)) == 1 and int(info.get("dark", 0)) == 0: _ways_out()      # as in the original no rock with a ragged hole at the doors (user 2026-12-30, circled at 382 / 737): the doors are the openings of the drawn walls
	if info.get("slabs", []).any(func(q): return int(q[3]) == 0): _slabs()      # else they belong to the floor of a room (its cells in rooms/dun<N>.json): the same stones with their cut edges (user 2026-12-27)
	_skirts()
	_stones()
	_mushrooms()
	_vines()
	for q in info.shafts: _shaft(q)
	if int(info.get("dark", 0)) == 1: pass      # as in the original (user 2026-12-30): the room in the black, no mist, embers, drifting lights or drops
	elif look.get("dry", 0) == 0: _mist()
	else: _embers()
	if int(info.get("dark", 0)) == 0: _roof()      # the far cloudy roof round the whole cave; as in the original none (black)
	if int(info.get("dome", 0)) == 1 and DOME_ON: _dome()
	if int(info.get("dark", 0)) == 0: _air()
	_warm_light()
	for p in info.posts:
		if p.size() <= 3 or not g.data.get("candles", []).is_empty(): continue        # (the lake shrine has the candles of the drawing, no silver cups: see.gd) beside the doors: nothing burns there any more (user 2026-12-27: no lanterns on stalagmites, later: no torches on the arches either)
		var n: Node3D = g._model(g.assets_base, {"file": "lamps/Fire_Cup.glb"})
		if n == null: continue
		root.add_child(n)
		n.position = g._at(p[0], p[1], p[2])
		if p.size() > 3: continue        # one of a row along the edge: its own small light is enough
		for l in n.find_children("*", "OmniLight3D", true, false): l.omni_range += 3.5
		for l in n.get_children(): if "strong" in l: l.strong *= 2.1

func _warm_light() -> void:
	var warm := OmniLight3D.new()       # a little light goes with him, so he stands out from the cold stone
	warm.light_color = Color(1.0, 0.84, 0.62)
	warm.light_energy = 1.5
	warm.omni_range = 5.6
	warm.light_specular = 0.1
	warm.position = Vector3(0, 34, 0)
	near_him = warm
	g.world.add_child(warm)

func _nothing_below() -> void:           # nor does the rock of the cave stand up to a floor that hangs (HANGS)
	for q in HANGS.get(int(g.number), []):
		var r := Rect2(q[0] - 12.0, q[1] - 12.0, q[2] - q[0] + 24.0, q[3] - q[1] + 24.0)
		for b in int(info.h):
			for a in int(info.w):
				if r.has_point(Vector2(info.x + a * info.res, info.y + b * info.res)): heights.set_pixel(a, b, Color(minf(heights.get_pixel(a, b).r, float(info.lake) - 40.0), 0, 0))

func _no_stumps() -> void:      # the stumps of rock that once carried the fires beside the doors in the south and east: they stood beside the way out like broken pieces of floor
	var gone: Array = info.posts.filter(func(p): return p.size() <= 3 and (p[0] > info.box[2] or p[1] > info.box[3]))
	if gone.is_empty(): return
	info = info.duplicate()
	for p in gone:
		var ground := 9999.0
		for k in 24: ground = minf(ground, height(p[0] + cos(k * TAU / 24.0) * 27.0, p[1] + sin(k * TAU / 24.0) * 27.0))
		var r := int(26.0 / info.res)
		var i := int((p[0] - info.x) / info.res)
		var j := int((p[1] - info.y) / info.res)
		for b in range(maxi(j - r, 0), mini(j + r + 1, int(info.h))):
			for a in range(maxi(i - r, 0), mini(i + r + 1, int(info.w))):
				var x: float = info.x + a * info.res
				var y: float = info.y + b * info.res
				if x < info.box[2] + 2.0 and y < info.box[3] + 2.0: continue      # under the room it stays
				if heights.get_pixel(a, b).r > ground: heights.set_pixel(a, b, Color(ground, 0, 0))
	for k in ["glow", "up", "vines"]:
		if info.has(k): info[k] = info[k].filter(func(q): return not gone.any(func(p): return Vector2(q[0] - p[0], q[1] - p[1]).length() < 27.0))

func height(x: float, y: float) -> float:
	return heights.get_pixel(clampi(int((x - info.x) / info.res), 0, int(info.w) - 1), clampi(int((y - info.y) / info.res), 0, int(info.h) - 1)).r

func _grid(n: int, wide: float) -> ArrayMesh:
	var st := PackedVector3Array()
	var ix := PackedInt32Array()
	var s := wide / n
	for j in n + 3:
		for i in n + 3:
			var x := clampi(i - 1, 0, n)
			var y := clampi(j - 1, 0, n)
			st.append(Vector3(x * s, 0.0 if x == i - 1 and y == j - 1 else 60.0, y * s))
	for j in n + 2:
		for i in n + 2:
			var a := j * (n + 3) + i
			ix.append_array(PackedInt32Array([a, a + 1, a + n + 3, a + 1, a + n + 4, a + n + 3]))
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = st
	arr[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m

func _rock() -> void:
	var mat := _paint(ROCK)
	if look.get("cloud", 0) != 0: _masonry(mat)
	if int(info.get("dark", 0)) == 1: mat.set_shader_parameter("void_below", float(info.lake) - 200.0)
	var fine := _grid(64, 256.0)
	var rough := _grid(32, 256.0)
	var mid := Rect2(info.box[0], info.box[1], info.box[2] - info.box[0], info.box[3] - info.box[1]).grow(170.0)
	for y in range(0, int(info.h), 64):
		for x in range(0, int(info.w), 64):
			var low := 1e9
			var top := -1e9
			for j in range(0, 65, 2):
				for i in range(0, 65, 2):
					var h := heights.get_pixel(mini(x + i, int(info.w) - 1), mini(y + j, int(info.h) - 1)).r
					low = minf(low, h)
					top = maxf(top, h)
			if int(info.get("dark", 0)) == 1 and top < float(info.lake) - 200.0: continue      # nothing but the fallen away rock
			var at := Vector2(info.x + x * info.res, info.y + y * info.res)
			var m := MeshInstance3D.new()
			m.mesh = fine if mid.intersects(Rect2(at, Vector2(256, 256))) else rough
			m.material_override = mat
			m.position = Vector3(at.x - g.ORIGIN.x, 0, at.y - g.ORIGIN.y)
			m.custom_aabb = AABB(Vector3(0, low - 70.0 + g.FLOOR, 0), Vector3(256, top - low + 110.0, 256))
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			root.add_child(m)

const MOUTH := """
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, fog_disabled;
uniform float day;
uniform vec3 night_c = vec3(0.010, 0.026, 0.030);
void fragment() {      // the opening of the arch: round at the top, dark, or the soft light of the day outside
	vec2 q = vec2((UV.x - 0.5) * 2.0, 1.0 - UV.y);
	float high = 0.56 + 0.44 * sqrt(max(0.0, 1.0 - q.x * q.x));
	if (q.y > high) { discard; }
	float deep = smoothstep(0.0, 0.55, min(1.0 - abs(q.x), high - q.y));
	vec3 night = night_c * (1.0 - deep);
	vec3 light = mix(vec3(0.10, 0.16, 0.15), vec3(0.72, 0.84, 0.80), deep) * mix(1.0, 0.72, q.y);
	ALBEDO = mix(night, light, day);
}
"""
func _mouth(q: Array) -> void:
	var n := MeshInstance3D.new()
	var p := QuadMesh.new()
	var close: bool = q.size() > 6 and int(q[6]) == 1      # cavern.py has set it right behind the arch, because the rock comes that near
	var low := 7.0 if close or str(g.data.get("area", "")) in ["labyrinth", "kazalt"] else 0.0      # their arch of loose lumps is round and thin: the corners stood out above it
	p.size = Vector2(float(q[4]) + 10.0 - low, 54.0 - low)
	n.mesh = p
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = MOUTH
	m.set_shader_parameter("day", float(q[5]))
	if look.get("dry", 0) != 0: m.set_shader_parameter("night_c", Vector3(0.030, 0.016, 0.008))
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(n)
	var near := 11.0 if low > 0.0 and not close else 0.0      # there the rock bulges and closed the way: the dark stands right behind the arch
	n.position = g._at(q[0] + {"E": -near, "W": near}.get(q[3], 0.0), q[1] + {"S": -near, "N": near}.get(q[3], 0.0), q[2] + 26.0 - low * 0.5)
	n.rotation_degrees.y = {"N": 0.0, "S": 180.0, "W": 90.0, "E": -90.0}[q[3]]
	if int(q[5]) == 0: return
	var l := OmniLight3D.new()            # some of the day falls in
	l.light_color = Color(0.90, 0.97, 0.94)
	l.light_energy = 1.1
	l.omni_range = 5.5
	l.position = g._at(q[0] + {"E": -14.0, "W": 14.0}.get(q[3], 0.0), q[1] + {"S": -14.0, "N": 14.0}.get(q[3], 0.0), q[2] + 30.0)
	root.add_child(l)

func _neighbour(q: Array) -> void:       # the room beside this one, where it lies: its floor (people and things come when he is there)
	var n: Node3D = g._room_part(int(q[0]), "Floor")
	if n == null: return
	cut_floor(n, int(q[0]), g.assets_base)
	root.add_child(n)
	n.position = g._at(q[1], q[2], q[3])
	n.set_meta("room", int(q[0]))
	var gone: Array = g.under_floor(int(q[0]))
	for m in n.find_children("*", "MeshInstance3D", true, false):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for i in m.mesh.get_surface_count():
			if m.mesh.surface_get_material(i) != null and m.mesh.surface_get_material(i).resource_name != "" and gone.any(func(t): return m.mesh.surface_get_material(i).resource_name.begins_with(t)): m.set_surface_override_material(i, g._nothing())

func _lake() -> void:                  # the shader of the harbour (flow.gd); no water where a pit of the room goes down
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rows: Array = info.water
	for y in rows.size():
		var x := 0
		# The upper arm of the L-shaped room starts at the inner west wall.
		if g.number == 175 and info.y + y * 16 < 28 * 16: x = int((15 * 16 - info.x) / 16)
		while x < rows[y].length():
			if rows[y][x] != "~":
				x += 1
				continue
			var from := x
			while x < rows[y].length() and rows[y][x] == "~" and x - from < 12: x += 1
			for q in [Vector2(from, y), Vector2(x, y), Vector2(x, y + 1), Vector2(from, y), Vector2(x, y + 1), Vector2(from, y + 1)]:
				st.set_normal(Vector3.UP)
				st.set_uv(Vector2(0.5, 0.5))
				st.add_vertex(Vector3(info.x + q.x * 16.0 - g.ORIGIN.x, info.lake + g.FLOOR, info.y + q.y * 16.0 - g.ORIGIN.y))
	var n := MeshInstance3D.new()
	n.mesh = st.commit()
	if Flow.sea == null:
		Flow.sea = Shader.new()
		Flow.sea.code = Flow.SEA
	var w := ShaderMaterial.new()
	w.shader = Flow.sea
	for c in [["deep_c", Color(0.015, 0.20, 0.27)], ["mid_c", Color(0.035, 0.40, 0.45)], ["swell_c", Color(0.07, 0.52, 0.55)], ["glint_c", Color(0.55, 1.0, 0.95)], ["calm", 0.22]]: w.set_shader_parameter(c[0], _c(look[c[0]]) if look.has(c[0]) else c[1])
	if info.get("name", "") in ["well", "grotto"]:       # blue as drawn (283 805 806); it was black
		for c in [["deep_c", Color(0.008, 0.055, 0.175)], ["mid_c", Color(0.022, 0.110, 0.290)], ["swell_c", Color(0.050, 0.180, 0.370)], ["glint_c", Color(0.35, 0.75, 0.92)]]: w.set_shader_parameter(c[0], c[1])
	if g.number >= 174 and g.number <= 182:              # deep blue and nearly even as drawn: the great light and dark patches made the room restless (user 2027-01-02: "wirkt furchtbar unruhig")
		for c in [["deep_c", Color(0.010, 0.125, 0.235)], ["mid_c", Color(0.018, 0.165, 0.290)], ["swell_c", Color(0.030, 0.210, 0.345)], ["glint_c", Color(0.28, 0.62, 0.78)]]: w.set_shader_parameter(c[0], c[1])
	n.material_override = w if not look.has("lava") else lava(float(look.lava))
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(n)

# ---- lava (mines of Verla): a dark crust that drifts slowly, torn open along glowing seams, here and there a pool that is quite open
const LAVA := """
// As the original draws it (measured 2027-01-02: an even 108,0,0, a quarter of it small curled streaks of 216,72,72, a few sparks): a calm deep red sheet on which the streaks drift and bend slowly (picture: lib/craggy.py lava_map).
// The marbled black and yellow of before was the loudest thing in every room (user: "Lavatextur ist noch nicht gut").
shader_type spatial;
render_mode unshaded, shadows_disabled;
uniform sampler2D soft_noise : filter_linear_mipmap, repeat_enable;
uniform sampler2D flow : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float bright = 1.0;
varying vec3 at;
void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float n(vec2 q) { return texture(soft_noise, q).r; }
void fragment() {
	float t = TIME;
	vec2 p = at.xz / 8.0;                                  // 8 m = 128 units = one picture
	vec2 bend = (vec2(n(at.xz / 17.0 + t * 0.004), n(at.xz / 17.0 + 0.43 - t * 0.0035)) - 0.5) * 0.16;
	vec3 a = texture(flow, p + bend + vec2(t * 0.0030, t * 0.0019)).rgb;
	vec3 b = texture(flow, p.yx * 0.83 - bend * 1.3 + vec2(0.37 - t * 0.0022, 0.11 + t * 0.0027)).rgb;
	float turn = smoothstep(0.35, 0.65, n(at.xz / 26.0 + vec2(t * 0.006, 0.0)));          // one picture goes over into the other: no streak stays for ever
	vec3 m = mix(a, b, turn);
	float glow = 0.85 + 0.15 * sin(t * 0.6 + n(at.xz / 20.0) * 12.0);
	vec3 col = mix(vec3(0.105, 0.002, 0.001), vec3(0.205, 0.006, 0.002), m.b);
	col = mix(col, vec3(0.74, 0.085, 0.030), m.r * 0.88 * glow);
	col = mix(col, vec3(1.05, 0.52, 0.16), m.g * 0.75 * glow);
	ALBEDO = col * mix(0.50, 1.0, bright);
}
"""
static var lava_shader: Shader
func lava(bright: float) -> ShaderMaterial:
	if lava_shader == null:
		lava_shader = Shader.new()
		lava_shader.code = LAVA
	var m := ShaderMaterial.new()
	m.shader = lava_shader
	m.set_shader_parameter("soft_noise", _noise())
	m.set_shader_parameter("flow", TerrainPaint.picture(g.assets_base, "lava_flow"))
	m.set_shader_parameter("bright", bright)
	return m

func _embers() -> void:                  # the glow from below: a few warm lamps over the lava round the room, none of them throws a shadow
	var b: Array = info.box
	var hot: float = look.get("lava", 0.0)
	if hot < 0.9: return
	var spots := []
	for k in 3:
		var u := (k + 0.5) / 3.0
		spots.append_array([Vector2(lerpf(b[0], b[2], u), b[3] + 34.0), Vector2(b[2] + 34.0, lerpf(b[1], b[3], u)), Vector2(lerpf(b[0], b[2], u), b[1] - 30.0)])
	for s in spots:
		var l := OmniLight3D.new()
		l.light_color = Color(1.0, 0.36, 0.09)
		l.light_energy = 1.5
		l.light_specular = 0.2
		l.omni_range = clampf(maxf(b[2] - b[0], b[3] - b[1]) / 16.0 * 0.45, 7.0, 13.0)
		l.position = g._at(s.x, s.y, info.lake + 26.0)
		root.add_child(l)

func _fall(q: Dictionary) -> void:
	var n: Node3D = g._model(g.assets_base, {"file": "cave_kit/Cave_Fall_High.glb"})
	if n == null: return
	root.add_child(n)
	n.position = g._at(q.x, q.y, info.lake)
	n.rotation_degrees.y = q.yaw
	n.scale = Vector3(q.size, (q.top - info.lake) / 338.0, q.size)
	if not q.has("stays"): falls.append([n, Vector2(q.x, q.y)])
	var l := OmniLight3D.new()         # its foot shines
	l.light_color = Color(0.45, 0.90, 0.95)
	l.light_energy = 1.3
	l.omni_range = 7.5
	l.position = g._at(q.x + (34 if q.yaw != 0 else 0), q.y + (34 if q.yaw == 0 else 0), 26.0)
	root.add_child(l)

func _many(mesh: Mesh, spots: Array, mat: Material, shadow := false) -> void:
	if spots.is_empty(): return
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	mm.instance_count = spots.size()
	for i in spots.size(): mm.set_instance_transform(i, spots[i])
	var n := MultiMeshInstance3D.new()
	n.multimesh = mm
	n.material_override = mat
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(n)

func _cone(seed_: int) -> ArrayMesh:      # a dripstone, 1 high and 1 wide: rings that swell and shrink, a little bent
	var r := RandomNumberGenerator.new()
	r.seed = seed_
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(0)
	var rings := 11
	var round_ := 12
	var lean := Vector2(r.randf_range(-0.25, 0.25), r.randf_range(-0.25, 0.25))
	var pts := []
	for j in rings + 1:
		var u := float(j) / rings
		var wide := (0.30 * pow(1.0 - u, 0.8) + 0.70 * pow(1.0 - u, 2.6)) * (1.0 + 0.07 * sin(u * 26.0 + seed_)) + 0.012
		var row := []
		for i in round_:
			var a := TAU * i / round_
			var w := wide * (1.0 + 0.13 * sin(a * 3.0 + seed_ + u * 2.0) + 0.07 * sin(a * 5.0 + seed_ * 2.0))
			row.append(Vector3(cos(a) * w + lean.x * u * u, u, sin(a) * w + lean.y * u * u))
		pts.append(row)
	for j in rings:
		for i in round_:
			var k := (i + 1) % round_
			for v in [pts[j][i], pts[j + 1][i], pts[j][k], pts[j][k], pts[j + 1][i], pts[j + 1][k]]: st.add_vertex(v)
	st.index()
	st.generate_normals()
	return st.commit()

func _stones() -> void:
	var mat := _paint(STONE)
	mat.set_shader_parameter("mossy", 0.0)
	stone_mat = mat
	for kind in 3:
		var spots := []
		for i in range(kind, info.up.size(), 3):
			var q: Array = info.up[i]
			spots.append(Transform3D(Basis(Vector3.UP, deg_to_rad(q[3])) * Basis.from_scale(Vector3(q[4], q[5], q[4])), g._at(q[0], q[1], q[2])))
		for i in range(kind, info.down.size(), 3):
			var q: Array = info.down[i]
			spots.append(Transform3D(Basis(Vector3.RIGHT, PI) * Basis(Vector3.UP, deg_to_rad(q[3])) * Basis.from_scale(Vector3(q[4], q[5], q[4])), g._at(q[0], q[1], q[2])))
		_many(_cone(kind + 3), spots, mat)

func _mushrooms() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var r := RandomNumberGenerator.new()
	r.seed = 12
	for k in 6:
		var at := Vector3(r.randf_range(-5, 5), 0, r.randf_range(-5, 5)) if k > 0 else Vector3.ZERO
		var high := r.randf_range(3.0, 9.5) if k > 0 else 11.0
		var cap := high * r.randf_range(0.34, 0.48)
		var tilt := Vector3(at.x, 0, at.z) * 0.16
		var rows := [[0.0, 0.10 * high, 0.0], [0.6 * high, 0.075 * high, 0.0], [0.80 * high, 0.07 * high, 0.1], [0.74 * high, cap, 0.9], [0.84 * high, cap * 0.92, 1.0], [0.96 * high, cap * 0.55, 1.0], [high, 0.0, 1.0]]
		for j in rows.size() - 1:
			for i in 9:
				var a := TAU * i / 9.0
				var b := TAU * (i + 1) / 9.0
				for v in [[a, j], [a, j + 1], [b, j], [b, j], [a, j + 1], [b, j + 1]]:
					var w: Array = rows[v[1]]
					st.set_color(Color(w[2], 0, 0))
					st.add_vertex(at + tilt * (w[0] / high) + Vector3(cos(v[0]) * w[1], w[0], sin(v[0]) * w[1]))
	st.generate_normals()
	var spots := []
	var mid := Vector2((info.box[0] + info.box[2]) / 2.0, (info.box[1] + info.box[3]) / 2.0)
	for q in info.glow: spots.append(Transform3D(Basis(Vector3.UP, deg_to_rad(q[3])).scaled(Vector3.ONE * q[4]), g._at(q[0], q[1], q[2] - 0.6)))
	var skin := _paint(CAPS)
	if look.has("caps"):
		for k in 3: skin.set_shader_parameter(["cap_a", "cap_b", "cap_c"][k], _v(look.caps[k]))
	if look.get("crystals", 0) != 0: skin.set_shader_parameter("glass", 1.0)
	_many(_crystal() if look.get("crystals", 0) != 0 else st.commit(), spots, skin)
	var near: Array = info.glow.duplicate()
	near.sort_custom(func(a, b): return Vector2(a[0], a[1]).distance_to(mid) < Vector2(b[0], b[1]).distance_to(mid))
	var lit := []
	for q in near:                       # some of them light what stands round them
		if lit.size() >= 9: break
		if lit.any(func(p): return Vector2(p[0], p[1]).distance_to(Vector2(q[0], q[1])) < 95.0): continue
		lit.append(q)
		var l := OmniLight3D.new()
		l.light_color = _c(look.caps[0]) if look.has("caps") else Color(0.20, 0.90, 0.85)
		l.light_energy = 0.9
		l.omni_range = 4.6
		l.position = g._at(q[0], q[1], q[2] + 12.0)
		root.add_child(l)

func _vines() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var r := RandomNumberGenerator.new()
	r.seed = 7
	for k in 6:                          # strings beside each other, pointed leaves on both sides; hangs from y 0 to -1
		var x := r.randf_range(-8.0, 8.0)
		var long := r.randf_range(0.45, 1.0)
		for i in 22:
			var u := (i + r.randf() * 0.6) / 22.0 * long
			for s in [-1.0, 1.0]:
				var tone := r.randf()
				var size := r.randf_range(0.75, 1.15) * (1.15 - 0.5 * u)
				var c := Vector3(x + sin(u * 6.0 + k) * 1.2, -u, 1.0 + k * 0.35)
				var tip := c + Vector3(s * 2.3 * size, -0.040, 0.9)
				var up := c + Vector3(s * 1.3 * size, 0.004, 0.9)
				var low := c + Vector3(s * 0.7 * size, -0.038, 0.5)
				for v in [c, up, tip, c, tip, low]:
					st.set_color(Color(tone, 0, 0))
					st.set_uv(Vector2(0, u))
					st.set_normal(Vector3(s * 0.25, 0.5, 0.8) if v != low else Vector3(s * 0.1, 0.1, 0.95))
					st.add_vertex(v)
	var spots := []
	for q in info.vines: spots.append(Transform3D(Basis(Vector3.UP, deg_to_rad(q[3])) * Basis.from_scale(Vector3(1, q[4], 1)), g._at(q[0], q[1], q[2] + 3.0)))
	_many(st.commit(), spots, _paint(VINE))

func _shaft(q: Array) -> void:           # light falls through a crack high above
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var top := Vector3(-70, 330, -60)
	if look.get("inside", 0) != 0:
		var h := 120.0
		for w in info.get("halls", []): h = maxf(h, w.tops.max() - info.get("low", 0.0))
		top = Vector3(-24, h + 62.0, -20)
	for i in 20:
		var a := TAU * i / 20.0
		var b := TAU * (i + 1) / 20.0
		for v in [[a, 0], [a, 1], [b, 0], [b, 0], [a, 1], [b, 1]]:
			var d := Vector3(cos(v[0]), 0, sin(v[0]))
			st.set_normal(d)
			st.set_uv(Vector2(v[0] / TAU, float(v[1])))
			st.add_vertex(top + d * 12.0 if v[1] == 0 else d * 34.0 + Vector3(0, -14, 0))
	var n := MeshInstance3D.new()
	n.mesh = st.commit()
	var m := _paint(SHAFT)
	m.set_shader_parameter("strong", 0.115 * float(q[2]))
	if look.get("inside", 0) != 0: m.set_shader_parameter("lost", 0.55)
	if look.has("shaft"): m.set_shader_parameter("shaft_c", _v(look.shaft))
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.position = g._at(q[0], q[1], info.get("low", 0.0))
	root.add_child(n)
	var l := SpotLight3D.new()
	l.light_color = _c(look.shaft) if look.has("shaft") else Color(0.74, 0.94, 1.0)
	l.light_energy = 6.0 * float(q[2])
	l.spot_range = 26.0
	l.spot_angle = 11.0
	l.spot_angle_attenuation = 0.7
	l.spot_attenuation = 0.35
	root.add_child(l)
	l.position = n.position + top
	l.look_at_from_position(l.global_position, root.to_global(n.position), Vector3.RIGHT)

func _mist() -> void:
	var sky: bool = look.get("cloud", 0) != 0
	for k in 5 if sky else 2:
		var p := PlaneMesh.new()
		p.size = Vector2(info.w, info.h) * info.res * (2.6 if sky else 1.0)
		var n := MeshInstance3D.new()
		n.mesh = p
		var m := _paint(MIST)
		m.set_shader_parameter("way", 1.0 if k == 0 else -0.7)
		m.set_shader_parameter("thick", [0.34, 0.20][k] if not sky else [1.0, 0.85, 0.65, 0.42, 0.22][k])
		if look.has("mist"): m.set_shader_parameter("mist_c", _v(look.mist) * (0.55 + 0.17 * k if sky else 1.0))
		n.material_override = m
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.position = Vector3(info.x + info.w * info.res / 2.0 - g.ORIGIN.x, info.lake + g.FLOOR + ((95.0 + 28.0 * k if info.get("abyss", 0) != 0 else [5.0, 12.0][k]) if not sky else k * 13.0), info.y + info.h * info.res / 2.0 - g.ORIGIN.y)
		root.add_child(n)

func _roof() -> void:
	var b := SphereMesh.new()
	b.radius = 1500.0
	b.height = 3000.0
	b.radial_segments = 32
	b.rings = 16
	var n := MeshInstance3D.new()
	n.mesh = b
	var m := _paint(ROOF)
	if look.has("roof"): m.set_shader_parameter("roof_c", _v(look.roof))
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.position = g._at((info.box[0] + info.box[2]) / 2.0, (info.box[1] + info.box[3]) / 2.0, 0.0)
	root.add_child(n)

# Every cave is a room of its own under a dome of its own rock (user 2026-12-29: the joined rooms are given up, 'einzelne Raeume mit Kuppeln, in Hoehlen optisch daran angepasst').  Only its inner side is drawn:
# from outside one looks through it, so it never stands between the lens and him.
const DOME := """
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx, shadows_disabled;
uniform vec3 origin;
uniform float top_y = 400.0;
uniform vec4 hall = vec4(0.0);     // middle and half sizes of the dome, 0 = a piece of wall
uniform vec2 spring = vec2(9000.0, 9001.0);
uniform vec2 beyond = vec2(0.0);  // the way out through a piece of wall
COMMON
varying vec3 p;
varying vec3 nw;
void vertex() {
	lay = vec2(-9999.0);
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz * 16.0;
	p = vec3(w.x + origin.x, w.y - origin.y, w.z + origin.z);
	nw = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	// drawn only for a lens on the inner side of this very spot: folds of the rock looked in from outside (155, 190)
	vec2 r_ = (p.xz - hall.xy) / max(hall.zw, vec2(1.0));
	vec3 away = hall.z > 0.0 ? normalize(vec3(sign(r_.x) * pow(abs(r_.x), 9.0) / hall.z, 0.012 * smoothstep(spring.x, spring.y, p.y), sign(r_.y) * pow(abs(r_.y), 9.0) / hall.w) + vec3(0.000001)) : vec3(beyond.x, 0.0, beyond.y);
	if (dot(lens - p, away) > -2.0) { discard; }
	vec3 bump;
	float wet;
	vec3 n = normalize(nw);
	vec3 c = rock_at(p, n, bump, wet);
	bump = bump * 2.0 - 1.0;
	vec3 t = normalize(cross(abs(n.y) > 0.9 ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 1.0, 0.0), n));
	vec3 m = (craggy > 0.0 ? leaning(n, bump, 0.8) : normalize(n + (t * bump.x + cross(n, t) * bump.y) * 0.8));
	NORMAL = normalize((VIEW_MATRIX * vec4(m, 0.0)).xyz);
	float up = clamp((p.y - ground) / max(top_y - ground, 1.0), 0.0, 1.0);
	float dark = mix(1.0, 0.42, smoothstep(0.35, 1.0, up)) * smoothstep(lake - 118.0, lake - 33.0, p.y) * lit;
	ALBEDO = c * dark;
	EMISSION = shine(p, m, c) * dark + c * dark * 0.10 * (0.6 + 0.4 * m.y * -1.0);      // the sun of the room comes from above and never reaches a ceiling
	ROUGHNESS = mix(0.88, 0.5, wet);
	SPECULAR = 0.25;
}
"""
const DOME_ON := false                 # no dome over the caves any more (user 2026-12-30: 'einfach keine Kuppel mehr bitte'; the stairs up ran into its rock, the original shows black beyond the walls); the ways out (_ways_out) stay
const DOME_BACK := 118.0               # so far behind the room (north, west) and before it (south, east) the rock of the dome stands
const DOME_FRONT := 42.0             # near, so the way to the hole is as short as the tongue of floor in the drawing (user 2026-12-29: too long at 74)
const DOME_EDGE := 10.0              # how square it is: at 4 its corners cut off those of a room
func _dome_mid() -> Vector2: return Vector2(info.box[0] + info.box[2] + DOME_FRONT - DOME_BACK, info.box[1] + info.box[3] + DOME_FRONT - DOME_BACK) / 2.0
func _dome_half() -> Vector2: return Vector2(info.box[2] - info.box[0] + DOME_FRONT + DOME_BACK, info.box[3] - info.box[1] + DOME_FRONT + DOME_BACK) / 2.0

# ---- the ways out of a cave (user 2026-12-29: 'auf Ebene der Tueren muss immer eine Wand sein .. oder, mir sofort lieber, optisch aehnlicher zum Original, also gar kein Tor') -------------------------------------------
# As drawn: at the back a ragged dark hole right in the rock, no built arch; in front the floor simply runs on, here as a causeway into a hole in the rock of the dome.  Every hole sits in a piece of wall of its own, whose edges run back into
# the rock, and only the side to the room is drawn, so it never stands between the lens and him.  An arch stays only where a leaf hangs in it (grate, key door): it gets that wall behind it.
const LEAVES := [83, 103, 104, 108, 139, 146, 147, 148]      # grates, locked doors, golems and blocks in a door
var one_sided: Array = []              # materials of dome and walls: must know where the lens is, every picture
var no_arch := {}                      # exits of this room that need none
func _leaf(e: Dictionary) -> bool:
	return bool(e.get("key", false)) or g.data.get("things", []).any(func(t): return int(t.type) in LEAVES and absf(t.x - e.at[0]) < 44.0 and absf(t.y - e.at[1]) < 44.0 and absf(float(t.z) - float(e.z)) < 24.0)
func _level_ways() -> Array: return g.data.exits.filter(func(e): return int(e.stairs) == 0 and not e.get("pad", false))
func _way_of(q: Array):                # the exit a mouth of cavern.py belongs to, null = it stays as it is
	if int(info.get("dome", 0)) != 1 or int(q[5]) == 1: return null
	for e in _level_ways(): if str(e.side) == str(q[3]) and absf((e.at[0] - q[0]) if e.side in ["N", "S"] else (e.at[1] - q[1])) < 20.0 and absf(float(e.z) - float(q[2])) < 4.0: return e
	return null
func _instead(q: Dictionary) -> bool:   # a rock with a way through it that is not needed any more
	if int(info.get("dome", 0)) != 1 or not q.has("lump"): return false
	return q.holes.any(func(w): return _level_ways().any(func(e): return str(e.side) == str(q.side) and absf((e.at[0] if q.side in ["N", "S"] else e.at[1]) - w[0]) < 20.0 and absf(float(e.z) - float(w[2])) < 4.0))
func arch_gone(e: Dictionary) -> bool: return no_arch.has("%s %s %s" % [e.side, e.at[0], e.at[1]])
const BROOK_ENDS := {167: [592.0, 152.0], 168: [784.0, 152.0], 169: [784.0, 152.0]}      # the brook falls over the edge there, as drawn: no piece of floor; the edge and the middle of the brook (three cells wide)
const OPEN_SIDES := {}      # floor models without a side there (x, y to x, y, top; their wall was a piece the cave replaced): one saw under the floor
const BANKS := {165: [240.0, 80.0, 252.0, 352.0, 6.0]}      # the stone edge on the open side of the brook, as drawn (no cells there: nobody walks on it)
func _bank(q: Array) -> void:
	var stone := _stone_of_floor()
	for part in [0, 1]:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		if part == 0:
			_both_uv(st, [Vector3(q[0], q[1], q[4]), Vector3(q[2] - 1.5, q[1], q[4]), Vector3(q[2] - 1.5, q[3], q[4]), Vector3(q[0], q[3], q[4])], Vector3.UP, false, [1.0, 1.0])
			_both_uv(st, [Vector3(q[2] - 1.5, q[1], q[4]), Vector3(q[2], q[1], q[4] - 1.5), Vector3(q[2], q[3], q[4] - 1.5), Vector3(q[2] - 1.5, q[3], q[4])], Vector3(0.7, 0.7, 0.0), false, [1.0, 1.0])
		else:
			_both_uv(st, [Vector3(q[2], q[1], q[4] - 1.5), Vector3(q[2], q[3], q[4] - 1.5), Vector3(q[2], q[3], q[4] - 230.0), Vector3(q[2], q[1], q[4] - 230.0)], Vector3.RIGHT, true, [1.0, 1.0])
			_both_uv(st, [Vector3(q[0], q[1], q[4]), Vector3(q[0], q[3], q[4]), Vector3(q[0], q[3], -4.0), Vector3(q[0], q[1], -4.0)], Vector3.LEFT, true, [1.0, 1.0])
			_both_uv(st, [Vector3(q[0], q[3], q[4]), Vector3(q[2], q[3], q[4]), Vector3(q[2], q[3], q[4] - 230.0), Vector3(q[0], q[3], q[4] - 230.0)], Vector3.BACK, true, [1.0, 1.0])
		st.generate_tangents()
		var n := MeshInstance3D.new()
		n.mesh = st.commit()
		n.mesh.surface_set_material(0, stone[part])
		root.add_child(n)
# The shrine floor ends at the near walls. Once they fade, close the cut right down into the dark, including the open end of the secret stair.
# Where a pool runs to the edge a low wall of the same stones holds the water (it stood there open, later cave rock of another kind was heaped before it: user 2027-01-02).
func _shrine_edges() -> void:
	var st := SurfaceTool.new()
	var rim_ := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	rim_.begin(Mesh.PRIMITIVE_TRIANGLES)
	var held := false
	var pools: bool = g.number in [174, 175, 180]
	for y in range(int(g.box[1] / 16.0), int(g.box[3] / 16.0)):
		for x in range(int(g.box[0] / 16.0), int(g.box[2] / 16.0)):
			var cell = g.cells.get(Vector2i(x, y))
			var wet: bool = pools and (cell == null or cell[1] and cell[0] <= 0.0 and g.number == 180)
			if cell == null and not wet: continue
			var top: float = RIM_TOP if wet else cell[0]
			if g.number == 177 and not g.shut.is_empty(): top = 16.0
			for east in [false, true]:
				var rim: bool = (x + 1) * 16.0 == g.box[2] if east else (y + 1) * 16.0 == g.box[3]
				if not rim:
					if g.number not in [176, 181]: continue
					if g.cells.has(Vector2i(x, y) + (Vector2i.RIGHT if east else Vector2i.DOWN)): continue
				# Continue the internal stone faces where the model stops.
				var p := Vector3(x * 16.0 + 16.0, y * 16.0 + 16.0, top if rim else -30.0)
				var q := p - (Vector3.UP if east else Vector3.RIGHT) * 16.0
				var out := Vector3.RIGHT if east else Vector3.BACK
				_both_uv(st, [p, Vector3(p.x, p.y, -150), Vector3(q.x, q.y, -150), q], out, true, [1.0, 0.0])
				if wet and rim:                # the top of the low wall and its side to the water
					held = true
					var in_ := (Vector3.RIGHT if east else Vector3.UP) * 6.0
					_both_uv(rim_, [p, p - in_, q - in_, q], Vector3.UP, false, [1.0, 1.0])
					_both_uv(st, [p - in_, p - in_ - Vector3(0, 0, 14), q - in_ - Vector3(0, 0, 14), q - in_], -out, true, [0.8, 0.5])
	var stone := _stone_of_floor()
	for s in [[st, stone[1]], [rim_, stone[0]]] if held else [[st, stone[1]]]:
		s[0].generate_tangents()
		var side := MeshInstance3D.new()
		side.mesh = s[0].commit()
		var m: Material = s[1]
		if m is BaseMaterial3D:
			m = m.duplicate()
			m.vertex_color_use_as_albedo = true
		side.material_override = m
		side.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(side)
	if g.number == 180:                    # the way to 181 under the steps: dark, not a look through the hollow building on to the water
		var n := MeshInstance3D.new()
		var black := QuadMesh.new()
		black.size = Vector2(62, 60)
		n.mesh = black
		var dark := StandardMaterial3D.new()
		dark.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		dark.albedo_color = Color.BLACK
		n.material_override = dark
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(n)
		n.position = g._at(26.0 * 16.0 - 3.0, 18.0 * 16.0, 30.0)
		n.rotation.y = PI / 2
const RIM_TOP := -6.0                    # the water stands at -12

func _close_sides() -> void:
	if g.number >= 174 and g.number <= 182: _shrine_edges()
	if BANKS.has(int(g.number)): _bank(BANKS[int(g.number)])
	for q in OPEN_SIDES.get(int(g.number), []):
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		_both_uv(st, [Vector3(q[0], q[1], q[4]), Vector3(q[2], q[3], q[5]), Vector3(q[2], q[3], q[4] - 230.0), Vector3(q[0], q[1], q[4] - 230.0)], Vector3.BACK if q[1] == q[3] else Vector3.RIGHT, true, [1.0, 1.0])
		st.generate_tangents()
		var n := MeshInstance3D.new()
		n.mesh = st.commit()
		n.mesh.surface_set_material(0, _stone_of_floor()[1])
		root.add_child(n)

# How wide the piece of floor before a door is drawn (measured in the ROM picture of all 243, lktest/uebergang/breite.py, 2026-12-30): as wide as the door; in the cave at the start of the game two cells for a door of
# one, and these few are three cells
const WIDER := {165: [163], 200: [196], 299: [298], 313: [314], 333: [346], 337: [354], 338: [341], 388: [393], 403: [404], 806: [807]}
func _strip_wide(e: Dictionary, wide: float) -> float:
	if int(e.to) in WIDER.get(int(g.number), []): return 48.0
	return 32.0 if g.data.style == "nole" and wide < 24.0 else wide
func _edge(e: Dictionary) -> Vector2:      # where the floor of the room ends before this door
	var at: Vector2 = preload("res://marks.gd").edge(g, e)
	var ns: bool = e.side == "S"
	if _in_a_block(e): return Vector2(at.x, e.cells.map(func(c): return c[1] * 16.0).min()) if e.side == "N" else Vector2(e.cells.map(func(c): return c[0] * 16.0).min(), at.y)
	if not _far_in(e, at): return at
	for k in 3:                           # in the middle of a room it was counted from the middle of the door's cell
		var top = g._cell_top(at.x, at.y + 1.0) if ns else g._cell_top(at.x + 1.0, at.y)
		if top == null or top < float(e.z) - 4.0: break
		if ns: at.y = (floorf(at.y / 16.0) + 1.0) * 16.0
		else: at.x = (floorf(at.x / 16.0) + 1.0) * 16.0
	return at
# a door in the north or west in the side of a block in the middle of the room, not in the rock of the cave: its hole lies on that side; it was built a cell and a half deep in the stone, so twelve doors were walled up
# (180 283 315 338 350, the houses of Kazalt 737; 2026-12-30)
func _in_a_block(e: Dictionary) -> bool:
	if not e.side in ["N", "W"]: return false
	var n: bool = e.side == "N"
	var line: float = e.cells.map(func(c): return c[1 if n else 0] * 16.0).min()
	if line - (g.box[1] if n else g.box[0]) <= 20.0: return false
	var mid: float = e.at[0 if n else 1]
	for a in [-32.0, -24.0, 24.0, 32.0]:      # stone really stands beside the way behind it (also where nobody walks), else (281, the stairs of the labyrinth) the hole hung in the air
		for b in [8.0, 24.0]:
			var c = g.cells.get(Vector2i(floori((mid + a) / 16.0), floori((line - b) / 16.0)) if n else Vector2i(floori((line - b) / 16.0), floori((mid + a) / 16.0)))
			if c != null and c[0] > float(e.z) + 30.0: return true
	return false
func _house(e: Dictionary) -> bool: return int(g.number) == 737 and int(e.to) in range(740, 750)      # the doors of Kazalt keep their built arch
func _far_in(e: Dictionary, at: Vector2) -> bool: return e.side in ["S", "E"] and (g.box[3] - at.y if e.side == "S" else g.box[2] - at.x) > FAR_IN
const FAR_IN := 28.0                   # a door farther from the edge of the room than this lies in the middle of the room (238 up on the ledge): one cell of floor and no more, its long side hid the shaft below
const TONGUE := 32.0                 # two cells: measured in the ROM picture of all 243 ways (lktest/kuppeltreppe/zungen/laenge.py, 2026-12-30; one cell was too short, user)
func _tongues() -> void:                 # as in the original: before every way out in the south and east a tongue of floor two cells long, as wide as the door (user 2026-12-30, 155 beside the classic picture)
	for e in _level_ways():
		if not e.side in ["S", "E"]: continue
		var ns: bool = e.side == "S"
		var wide: float = float(e.zone[2]) if ns else float(e.zone[3])
		var u: float = e.at[0] if ns else e.at[1]
		var edge: Vector2 = _edge(e)
		var line: float = edge.y if ns else edge.x
		if BROOK_ENDS.has(int(g.number)):      # 167 168 169: the water falls over the edge, as drawn
			_fall({"x": BROOK_ENDS[int(g.number)][0] + 6.0, "y": BROOK_ENDS[int(g.number)][1], "yaw": 90, "top": float(e.z) + 1.0, "size": 1.5, "stays": true})
			continue
		_causeway(ns, line, line + TONGUE, u, float(e.z), _strip_wide(e, wide), 18.0 if g.number in THIN else maxf(230.0, float(e.z) - float(info.get("low", 0.0)) + 190.0) if _whole() else 230.0)

const THIN := [275, 279, 280, 532]         # the floors of the well that hang free over the dark (recipes/areas/brunnen.py HANG)
const Holes := preload("res://holes.gd")
var secret: MeshInstance3D = null      # rock before a way nobody knows of (242)
func rock_height(x: float, y: float) -> float:      # of the rock of the cave itself
	var i := int((x - float(info.x)) / float(info.res))
	var j := int((y - float(info.y)) / float(info.res))
	return -9999.0 if i < 0 or j < 0 or i >= int(info.w) or j >= int(info.h) else heights.get_pixel(i, j).r
const BLOCKS := {180: [181], 193: [196], 283: [285], 315: [314], 350: [349]}
const UPWARDS := {359: [356, 357], 360: [357, 358], 367: [366, 379], 369: [367], 370: [381], 374: [373], 383: [365], 393: [394], 395: [386], 397: [391], 398: [391], 401: [400], 402: [401], 403: [402], 405: [376], 412: [398], 416: [393], 422: [122, 417], 423: [413], 231: [239], 257: [232]}      # steps that end at the top of the wall (an arrow in the drawing): black beyond, no wall over them
func _doors_behind() -> void:            # the doors in the north and west that no model of a wall has: round openings (holes.gd)
	var bare: bool = str(g.data.get("area", "")) in ["mine", "klein", "labyrinth", "kazalt"] and not _whole()
	var stuff: Material = null
	for e in _level_ways():
		if not e.side in ["N", "W"]: continue
		if not bare and not int(e.to) in BLOCKS.get(int(g.number), []): continue      # a model of the wall has it
		var line: float = _edge(e).y if e.side == "N" else _edge(e).x
		if not bare:
			Holes.painted(self, e, line)
			continue
		if int(e.to) in UPWARDS.get(int(g.number), []): continue
		if stuff == null: stuff = _paint(WALL_PIECE)
		Holes.fill(self, e, stuff, _house(e) and int(e.to) != 749)
		if int(g.number) == 242 and int(e.to) == 243 and not g._flag("39.5"):      # nothing but rock until the prisoner opens the secret way, as drawn (a grate stood there and gave it away, user 2027-01-01)
			secret = Holes.fill(self, e, stuff, true)
		if _house(e) and int(e.to) != 749: Holes.painted(self, e, e.cells.map(func(q): return q[1 if e.side == "N" else 0] * 16.0).min() - 0.6, true)

const WALL_PIECE := """
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx, shadows_disabled;
uniform vec3 origin;
COMMON
varying vec3 p ;      // (written so that _paint leaves out before_room: a drawn wall inside the room is never cut away, 252)
varying vec3 nw;
void vertex() {
	lay = vec2(-9999.0);
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz * 16.0;
	p = vec3(w.x + origin.x, w.y - origin.y, w.z + origin.z);
	nw = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {      // as ROCK, but on a mesh of its own: runs on from the rock beside it without a seam
	vec3 n = normalize(nw);
	vec3 bump;
	float wet;
	vec3 c = rock_at(p, n, bump, wet);
	bump = bump * 2.0 - 1.0;
	vec3 t = normalize(cross(vec3(0.0, 0.0, 1.0), n) + vec3(0.0001));
	vec3 m = (craggy > 0.0 ? leaning(n, bump, 0.9) : normalize(n + (t * bump.x + cross(n, t) * bump.y) * 0.9));
	NORMAL = normalize((VIEW_MATRIX * vec4(m, 0.0)).xyz);
	float dark = hush(p.y) * smoothstep(lake - 118.0, lake - 33.0, p.y) * lit;
	ALBEDO = c * dark;
	EMISSION = shine(p, m, c) * dark;
	ROUGHNESS = mix(0.86, 0.34, wet);
	SPECULAR = mix(0.25, 0.6, wet);
}
"""

func _ways_out() -> void:
	_close_sides()
	for e in _level_ways():
		var ns: bool = e.side in ["N", "S"]
		var back: bool = e.side in ["N", "W"]
		var leaf := _leaf(e) or _house(e)
		if info.get("mouths", []).any(func(q): return int(q[5]) == 1 and str(q[3]) == str(e.side)): continue      # out into the day (177)
		if not leaf: no_arch["%s %s %s" % [e.side, e.at[0], e.at[1]]] = true
		var wide: float = float(e.zone[2]) if ns else float(e.zone[3])
		var u: float = e.at[0] if ns else e.at[1]
		var edge: Vector2 = _edge(e)
		var line: float = edge.y if ns else edge.x
		var out := -1.0 if back else 1.0
		if back and _in_a_block(e): _hole(ns, line + 0.5, out, u, float(e.z), wide, leaf, true)
		elif back: _hole(ns, line + 5.0, out, u, float(e.z), wide, leaf)      # the rock of the cave bulges a little before that line
		elif leaf:                            # the grate hangs at the edge of the floor: the wall stands right there
			_causeway(ns, line, line + 14.0, u, float(e.z), _strip_wide(e, wide))
			_hole(ns, line + 2.0, out, u, float(e.z), wide, true)
		else:
			var wall := _dome_line(ns, u)
			if _far_in(e, preload("res://marks.gd").edge(g, e)) and not BROOK_ENDS.has(int(g.number)):
				_causeway(ns, line, line + 16.0, u, float(e.z), _strip_wide(e, wide), 14.0)
				continue
			wall = maxf(wall - 14.0, line + 18.0)
			if BROOK_ENDS.has(int(g.number)): _fall({"x": BROOK_ENDS[int(g.number)][0] + 6.0, "y": BROOK_ENDS[int(g.number)][1], "yaw": 90, "top": float(e.z) + 1.0, "size": 1.5})
			else: _causeway(ns, line, wall + 16.0, u, float(e.z), _strip_wide(e, wide))
			_hole(ns, wall, out, u, float(e.z), wide, false)

const HOLE_WALL := """
uniform vec4 gap;                // middle along the wall, floor, half width, height of the opening
uniform float across;            // 1 = the wall runs west - east
uniform float on_block = 0.0;    // 1 = a hole in the side of a block: only its rim is rock, its inside black
"""
func _hole(ns: bool, plane: float, out: float, u: float, z: float, wide: float, plain: bool, on_block := false) -> void:      # a piece of rock wall with a ragged hole in it; out = the way out of the room along the axis
	var rough := FastNoiseLite.new()
	rough.seed = 40 + int(g.number) + int(u)
	rough.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	rough.frequency = 0.035
	rough.fractal_octaves = 3
	var broad := wide / 2.0 + (46.0 if out < 0.0 else 150.0 if plain else 62.0)
	var back_by := 46.0 if out < 0.0 else 62.0 if plain else 24.0      # as far as the rock it runs into; in front never steeper than 45 degrees, else its rim is seen from outside (190)
	var dark_at := 2.5 if out < 0.0 else 13.0
	var low := z - 90.0
	var top := z + 128.0
	if out < 0.0:                         # a floor lies over the door: the rock ends under it (737 > 744: it stood up through the way above, 2026-12-30)
		for a in [-40.0, -24.0, -8.0, 8.0, 24.0, 40.0]:
			for b in [8.0, 24.0, 40.0]:
				var over = g._cell_top(u + a, plane - b) if ns else g._cell_top(plane - b, u + a)
				if over != null and over > z + 40.0: top = minf(top, maxf(over - 3.0, z + 60.0))
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	const N := 30
	const M := 34
	var at := func(i: int, j: int) -> Vector3:
		var a := lerpf(-broad, broad, float(i) / N)
		var v := lerpf(low, top, float(j) / M)
		var far := Vector2(maxf(absf(a) - wide / 2.0 - 8.0, 0.0) / (broad - wide / 2.0 - 8.0), maxf(v - z - 56.0, 0.0) / (top - z - 56.0)).length()
		var o := rough.get_noise_2d(a + u, v) * 9.0 * smoothstep(0.0, 0.5, far) + back_by * smoothstep(0.45 if out < 0.0 else 0.15, 1.15, far)      # its rim runs back into the rock
		if on_block: o = 0.0
		return g._at(u + a, plane + out * o, v) if ns else g._at(plane + out * o, u + a, v)
	var flip := ns == (out < 0.0)
	for i in N:
		for j in M:
			var c := [at.call(i, j), at.call(i + 1, j), at.call(i + 1, j + 1), at.call(i, j + 1)]
			for k in ([0, 2, 1, 0, 3, 2] if flip else [0, 1, 2, 0, 2, 3]):
				st.set_smooth_group(0)
				st.add_vertex(c[k])
	st.index()
	st.generate_normals()
	var n := MeshInstance3D.new()
	n.mesh = st.commit()
	var m := _paint(DOME.replace("COMMON", HOLE_WALL + "COMMON").replace("void fragment() {", """void fragment() {
	vec2 q = vec2((across > 0.5 ? p.x : p.z) - gap.x, p.y - gap.y);
	float turn = atan(q.y, q.x);
	float torn = 1.0 + 0.16 * (textureLod(soft_noise, vec2(turn * 0.55, gap.x * 0.013), 0.0).r - 0.5) * 2.0 + 0.07 * sin(turn * 9.0 + gap.x);
	float ring = pow(pow(abs(q.x) / gap.z, 2.6) + pow(max(q.y, 0.0) / gap.w, 2.6), 1.0 / 2.6) / torn;
	if (on_block > 0.5) { if (ring > 1.36 || q.y < 0.0) { discard; } }
	else if (ring < 1.0 && q.y > -7.0) { discard; }
""").replace("float dark = mix(1.0, 0.42,", "float dark = mix(on_block > 0.5 ? 0.0 : 0.12, 1.0, q.y > -7.0 ? smoothstep(1.0, 1.42, ring) : 1.0) * mix(1.0, 0.42,"))
	m.set_shader_parameter("gap", Vector4(u, z, wide / 2.0 + (2.0 if plain else 8.0 if out < 0.0 else 16.0), minf(46.0 if plain else 53.0, (top - z - 4.0) / 1.2)))
	m.set_shader_parameter("on_block", 1.0 if on_block else 0.0)
	m.set_shader_parameter("across", 1.0 if ns else 0.0)
	m.set_shader_parameter("beyond", Vector2(0, out) if ns else Vector2(out, 0))
	one_sided.append(m)
	m.set_shader_parameter("top_y", z + 420.0)
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(n)
	if on_block: return
	var d := MeshInstance3D.new()         # the dark behind it
	var s := QuadMesh.new()
	s.size = Vector2((wide / 2.0 + 8.0) * 2.5 if out < 0.0 else wide + 58.0, minf(92.0, top - z + 20.0))      # no wider than the hole can be: its corners came through the rock as black splinters
	d.mesh = s
	var b := StandardMaterial3D.new()
	b.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	b.albedo_color = Color(0.030, 0.016, 0.008) * 0.4 if look.get("dry", 0) != 0 else Color(0.004, 0.008, 0.010)
	b.albedo_color.a = 1.0
	b.disable_fog = true
	d.material_override = b
	d.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(d)
	d.position = g._at(u, plane + out * dark_at, z - 22.0 + s.size.y / 2.0) if ns else g._at(plane + out * dark_at, u, z - 22.0 + s.size.y / 2.0)
	d.rotation_degrees.y = (0.0 if out < 0.0 else 180.0) if ns else (90.0 if out < 0.0 else -90.0)

func _dome_line(ns: bool, u: float) -> float:      # where the dome stands in the south (ns) or east, at that place along the wall
	var half := _dome_half()
	var mid := _dome_mid()
	var k: float = clampf(absf((u - (mid.x if ns else mid.y)) / (half.x if ns else half.y)), 0.0, 0.97)
	return (mid.y + half.y * pow(1.0 - pow(k, DOME_EDGE), 1.0 / DOME_EDGE)) if ns else (mid.x + half.x * pow(1.0 - pow(k, DOME_EDGE), 1.0 / DOME_EDGE))
func _gates_in_dome() -> Array:
	return _level_ways().filter(func(e): return e.side in ["S", "E"]).map(func(e): return [e.at[0], _dome_line(true, e.at[0])] if e.side == "S" else [_dome_line(false, e.at[1]), e.at[1]])
func _strip_key(ns: bool, u: float) -> String: return "%d %s %d" % [int(g.number), ns, int(u)]
func own_cuts(owner_: Node) -> Array:               # the short pieces of way the floor models have beyond the edge in the south and east: _causeway takes their place
	g = owner_
	if int(_book(file_of(g.number, g.assets_base)).get("dome", 0)) != 1: return []
	var out := []
	for e in _level_ways():
		if e.side in ["N", "W"]: continue
		var at: Vector2 = _edge(e)
		var w: float = (e.zone[2] if e.side == "S" else e.zone[3]) / 2.0 + 26.0      # some are drawn two cells wide
		var half: float = _strip_wide(e, e.zone[2] if e.side == "S" else e.zone[3]) / 2.0 + 1.0
		var key := _strip_key(e.side == "S", e.at[0] if e.side == "S" else e.at[1])
		out.append([e.at[0] - w, at.y, e.at[0] + w, at.y + 60.0, "S", key, e.at[0] - half, e.at[0] + half, float(e.z)] if e.side == "S" else [at.x, e.at[1] - w, at.x + 60.0, e.at[1] + w, "E", key, e.at[1] - half, e.at[1] + half, float(e.z)])
	return out

func _causeway(ns: bool, from: float, to: float, u: float, z: float, wide: float, thick := 230.0) -> void:      # the floor runs on to the hole in the dome, of the stone of this room
	var stone := _stone_of_floor()
	var tops := SurfaceTool.new()
	var sides := SurfaceTool.new()
	var front := SurfaceTool.new()
	for st in [tops, sides, front]: st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var place := func(l: float, a: float, v: float) -> Vector3: return Vector3(u + a, l, v) if ns else Vector3(l, u + a, v)
	# The same sharp rectangle as in the original: straight edges, square corners (user 2026-12-29: 'verzogen im Vergleich zum scharfen Viereck des Originals')
	var out := signf(to - from)
	var gap := from - out
	from -= out * 7.0                # over the strip where the rim stones lay (_rim_stone)
	var half := wide / 2.0
	var high := z + 0.35
	var deep := z - thick
	var on := [1.0, 1.0]
	_both_uv(tops, [place.call(from, -half, high), place.call(from, half, high), place.call(to, half, high), place.call(to, -half, high)], Vector3.UP, false, on)
	for side in [-1.0, 1.0]:
		_both_uv(sides, [place.call(gap, half * side, high), place.call(to, half * side, high), place.call(to, half * side, deep), place.call(gap, half * side, deep)], (Vector3.RIGHT if ns else Vector3.BACK) * side, true, on)
	_both_uv(front, [place.call(to, -half, high), place.call(to, half, high), place.call(to, half, deep), place.call(to, -half, deep)], (Vector3.BACK if ns else Vector3.RIGHT) * out, true, on)
	var was: Array = strips.get(_strip_key(ns, u), [0, u, u])      # where the room's own piece was wider the wall of the room has a gap: closed
	for q in [[was[1] - u - 1.0, -half], [half, was[2] - u + 1.0]]:
		if q[1] > q[0]: _both_uv(front, [place.call(gap, q[0], z), place.call(gap, q[1], z), place.call(gap, q[1], deep), place.call(gap, q[0], deep)], (Vector3.BACK if ns else Vector3.RIGHT) * out, true, on)
	var beside := _stone_beside(ns, u, gap, z)
	for q in [[tops, stone[0]], [sides, beside[1] if beside[1] != null else beside[0] if beside[0] != null else stone[1]], [front, beside[0] if beside[0] != null else stone[1]]]:
		q[0].generate_tangents()
		var n := MeshInstance3D.new()
		n.mesh = q[0].commit()
		var mat: Material = q[1]
		if mat is BaseMaterial3D:
			mat = mat.duplicate()
			mat.cull_mode = BaseMaterial3D.CULL_DISABLED
			mat.vertex_color_use_as_albedo = true
		n.mesh.surface_set_material(0, mat if mat != null else plinth())      # not as an override: some rooms tint their stone afterwards (thieves.gd)
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(n)
func _both_uv(st: SurfaceTool, v: Array, n: Vector3, upright: bool, light_: Array) -> void:      # turned so that its front looks along n; light_ = at its beginning and end along the way
	var q := v.map(func(k): return g._at(k.x, k.y, k.z))
	var front: bool = (q[2] - q[0]).cross(q[1] - q[0]).dot(n) > 0.0
	for o in ([0, 1, 2, 0, 2, 3] if front else [0, 2, 1, 0, 3, 2]):
		var l: float = light_[1 if (o in [1, 2] if upright else o in [2, 3]) else 0]
		st.set_color(Color(l, l, l))
		st.set_normal(n)
		st.set_uv(Vector2(v[o].x + v[o].y, -v[o].z) / 128.0 if upright else Vector2(v[o].x, v[o].y) / 128.0)
		st.add_vertex(q[o])

func _dome() -> void:
	var mid := _dome_mid()
	var half := _dome_half()
	var low: float = minf(float(info.lake) - 24.0, float(info.get("low", 0.0)) - 40.0)
	var spring: float = float(info.get("hi", 96.0)) + 96.0      # up to here the wall stands nearly upright, then it closes
	var rise := clampf(minf(half.x, half.y) * 0.75, 170.0, 330.0)
	var noise := FastNoiseLite.new()
	noise.seed = 7 + g.number
	noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	noise.frequency = 0.0075
	noise.fractal_octaves = 3
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	const ROUND := 96
	const WALL := 8
	const OVER := 20
	var gates := _gates_in_dome()
	var at := func(i: int, j: int) -> Vector3:
		var a := TAU * i / ROUND
		var c := Vector2(cos(a), sin(a))
		var r := pow(pow(absf(c.x), DOME_EDGE) + pow(absf(c.y), DOME_EDGE), -1.0 / DOME_EDGE)      # a square with round corners: the corners of the room stay inside
		var t := maxf(0.0, float(j - WALL) / OVER) * PI / 2.0
		var y := lerpf(low, spring, minf(1.0, float(j) / WALL)) + rise * sin(t)
		var k := cos(t) * lerpf(r, 1.0, t / (PI / 2.0))
		var q := mid + c * half * k
		var n := noise.get_noise_3d(q.x, y, q.y)
		for w in gates: n *= smoothstep(80.0, 190.0, Vector2(q.x - w[0], q.y - w[1]).length())      # even round a way out: the rock bulged before the hole (155, user 2026-12-29)
		q += c * n * (28.0 if c.x + c.y > 0.0 else 44.0) * minf(1.0, cos(t) * 2.0)
		return g._at(q.x, q.y, y + n * 40.0 * sin(t))
	for j in WALL + OVER:
		for i in ROUND:
			var k := (i + 1) % ROUND
			var v := [at.call(i, j), at.call(k, j), at.call(k, j + 1), at.call(i, j + 1)]
			for o in [0, 2, 1, 0, 3, 2] if j < WALL + OVER - 1 else [0, 2, 1]:
				st.set_smooth_group(0)
				st.add_vertex(v[o])
	st.index()
	st.generate_normals()
	var m := _paint(DOME)
	m.set_shader_parameter("top_y", spring + rise)
	m.set_shader_parameter("hall", Vector4(mid.x, mid.y, half.x, half.y))
	one_sided.append(m)
	m.set_shader_parameter("spring", Vector2(spring, spring + rise))
	var n := MeshInstance3D.new()
	n.mesh = st.commit()
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(n)

func _crystal() -> ArrayMesh:            # a bunch of six sided points
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var r := RandomNumberGenerator.new()
	r.seed = 5
	for k in 6:
		var turn := Basis(Vector3(r.randf_range(-1, 1), 0, r.randf_range(-1, 1)).normalized(), r.randf_range(0.15, 0.75) if k > 0 else 0.08)
		var high := r.randf_range(5.0, 11.0) if k > 0 else 16.0
		var wide := high * r.randf_range(0.13, 0.19)
		for i in 6:
			var a := Vector3(cos(TAU * i / 6.0), 0, sin(TAU * i / 6.0)) * wide
			var b := Vector3(cos(TAU * (i + 1) / 6.0), 0, sin(TAU * (i + 1) / 6.0)) * wide
			var up := Vector3(0, high * 0.74, 0)
			for t in [[a * 0.8, a + up, b * 0.8], [b * 0.8, a + up, b + up], [a + up, Vector3(0, high, 0), b + up]]:
				for v in t:
					st.set_color(Color(clampf(v.y / high + 0.25, 0, 1), 0, 0))
					st.add_vertex(turn * v)
	st.generate_normals()
	return st.commit()

func _box(st: SurfaceTool, north: bool, u0: float, u1: float, y0: float, y1: float, p0: float, p1: float) -> void:      # u along the wall, p across it (map units), y up
	if u1 - u0 < 0.2 or y1 - y0 < 0.2: return
	var a: Vector3 = g._at(u0, p0, y0) if north else g._at(p0, u0, y0)
	var b: Vector3 = g._at(u1, p1, y1) if north else g._at(p1, u1, y1)
	var lo := Vector3(minf(a.x, b.x), minf(a.y, b.y), minf(a.z, b.z))
	var hi := Vector3(maxf(a.x, b.x), maxf(a.y, b.y), maxf(a.z, b.z))
	for f in [[Vector3(0, 0, 1), Vector3(1, 0, 0), Vector3(0, 1, 0)], [Vector3(0, 0, -1), Vector3(-1, 0, 0), Vector3(0, 1, 0)], [Vector3(1, 0, 0), Vector3(0, 0, -1), Vector3(0, 1, 0)], [Vector3(-1, 0, 0), Vector3(0, 0, 1), Vector3(0, 1, 0)], [Vector3(0, 1, 0), Vector3(1, 0, 0), Vector3(0, 0, -1)], [Vector3(0, -1, 0), Vector3(1, 0, 0), Vector3(0, 0, 1)]]:
		var mid := (lo + hi) / 2.0
		var half := (hi - lo) / 2.0
		for c in [Vector2(-1, -1), Vector2(-1, 1), Vector2(1, 1), Vector2(-1, -1), Vector2(1, 1), Vector2(1, -1)]:
			st.set_normal(f[0])
			st.set_uv(Vector2(-9999, 0))
			st.add_vertex(mid + (f[0] + f[1] * c.x + f[2] * c.y) * half)

func _halls() -> void:                   # the drawn walls end in one straight line: here the building goes on (gaps bricked up, cornice, a blind arcade above, piers at the ends), so rock never touches a cut edge (user 2026-12-25: 'nicht integriert')
	var halls: Array = info.get("halls", [])
	if halls.is_empty(): return
	var top := -1e9
	for q in halls: top = maxf(top, q.tops.max())
	var r := RandomNumberGenerator.new()
	r.seed = g.number
	var ruin: bool = look.get("cut", 0) == 0
	for q in halls:
		var north: bool = q.wall.begins_with("N")
		var p: float = q.plane
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var n: int = q.tops.size()
		var wide: float = (q.u1 - q.u0) / n
		var i := 0
		while i < n:                       # bricked up to one line
			var k := i
			while k < n and absf(q.tops[k] - q.tops[i]) < 3.0: k += 1
			if top - q.tops[i] > 3.0: _box(st, north, q.u0 + i * wide, q.u0 + k * wide, q.tops[i] - 8.0, top, p - 12.0, p - 0.8)
			i = k
		var from: float = q.u0
		var to: float = q.u1
		var ends := [true, true]          # does another wall go on there?
		for o in halls:
			if o.wall == q.wall: continue
			if o.wall[0] == q.wall[0]:
				if absf(o.u1 - q.u0) < 12.0 and absf(o.plane - p) < 24.0: ends[0] = false
				if absf(o.u0 - q.u1) < 12.0 and absf(o.plane - p) < 24.0: ends[1] = false
			elif absf(o.plane - q.u0) < 24.0 and absf(o.u0 - p) < 24.0:      # the corner of the room
				ends[0] = false
				from = minf(from, o.plane - 14.0)
		for b in [[0.0, 5.0, 4.0], [5.0, 11.0, 9.0], [11.0, 15.0, 6.0]]: _box(st, north, from, to, top + b[0], top + b[1], p - 14.0, p + b[2])
		var bays := maxi(1, roundi((to - from) / 58.0))
		var bay := (to - from) / bays
		for k in bays + 1:
			var x := from + k * bay
			var h := 150.0 if not ruin else r.randf_range(86.0, 165.0)
			_box(st, north, x - 6.0, x + 6.0, top + 15.0, top + h, p - 10.0, p + 3.0)
			_box(st, north, x - 8.0, x + 8.0, top + 15.0, top + 21.0, p - 10.0, p + 5.0)
			if h > 76.0: _box(st, north, x - 8.0, x + 8.0, top + 62.0, top + 67.0, p - 10.0, p + 5.0)
			if k == bays: break
			for e in 4:                     # the wall behind the arches, its upper edge broken
				var z := 150.0 if not ruin else r.randf_range(100.0, 150.0) + 12.0 * float(e % 2)
				_box(st, north, x + e * bay / 4.0, x + (e + 1) * bay / 4.0, top + 15.0, top + z, p - 14.0, p - 6.0)
			var rad := bay / 2.0 - 7.0
			for e in 9:                      # the arch: wedge stones, here small blocks along the bow
				var a := PI * (e + 0.5) / 9.0
				_box(st, north, x + bay / 2.0 - cos(a) * rad - 3.6, x + bay / 2.0 - cos(a) * rad + 3.6, top + 67.0 + sin(a) * rad - 3.6, top + 67.0 + sin(a) * rad + 3.6, p - 8.0, p + 1.0)
		for k in 2:
			if not ends[k]: continue
			var x: float = q.u0 - 11.0 if k == 0 else q.u1 + 11.0
			var foot: float = q.low - 60.0
			_box(st, north, x - 13.0, x + 13.0, foot, top + 158.0, p - 22.0, p + 9.0)
			_box(st, north, x - 16.0, x + 16.0, foot, q.low + 20.0, p - 24.0, p + 13.0)
			_box(st, north, x - 16.0, x + 16.0, top - 2.0, top + 17.0, p - 24.0, p + 13.0)
		var m := MeshInstance3D.new()
		st.index()
		m.mesh = st.commit()
		var mat := _paint(HALL)
		_masonry(mat)
		mat.set_shader_parameter("mossy", 0.0)
		mat.set_shader_parameter("high0", top + 25.0)
		m.material_override = mat
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(m)
		if g.walls.has(q.wall): g.walls[q.wall].parts.append(m)      # it goes with its wall when the camera looks from behind

func _arc(q: Dictionary, x: float, lift: float, a: float, top: float, rad: float) -> Vector3:      # a point of the vault over a wall: x along it, a = angle, lift = how far it stands out of the shell
	var p: float = q.plane + ((rad - (rad - lift) * cos(a)) - 1.0) * (1.0 if q.wall[0] in "NW" else -1.0)
	var y: float = top + (rad - lift) * sin(a)
	return g._at(x, p, y) if q.wall[0] in "NS" else g._at(p, x, y)

func _shell(st: SurfaceTool, q: Dictionary, x0: float, x1: float, lift: float, top: float, rad: float, until: float) -> void:
	var steps := 9
	for j in steps:
		var a := until * j / steps
		var b := until * (j + 1) / steps
		for v in [[x0, a], [x1, a], [x1, b], [x0, a], [x1, b], [x0, b]]:
			var at := _arc(q, v[0], lift, v[1], top, rad)
			var on := _arc(q, v[0], lift + 1.0, v[1], top, rad)
			st.set_normal((on - at).normalized())
			st.set_uv(Vector2(v[0], top + rad * v[1]))
			st.add_vertex(at)
	if lift > 0.0:                         # the two flanks of a rib
		for x in [x0, x1]:
			for j in steps:
				var a := until * j / steps
				var b := until * (j + 1) / steps
				for v in [[0.0, a], [lift, a], [lift, b], [0.0, a], [lift, b], [0.0, b]]:
					st.set_normal((_arc(q, x + (1.0 if x == x1 else -1.0), 0, 0, 0, rad) - _arc(q, x, 0, 0, 0, rad)).normalized())
					st.set_uv(Vector2(-9999, 0))
					st.add_vertex(_arc(q, x, v[0], v[1], top, rad))

func _vaults() -> void:
	var halls: Array = info.get("halls", [])
	if halls.is_empty(): return
	var top := -1e9
	for q in halls: top = maxf(top, q.tops.max())
	var temple: bool = look.get("temple", 0) != 0
	var rad := 96.0
	var open_ := {}
	for c in g.data.cells: if not c[3] and c[4] != 7: open_[Vector2i(int(c[0]), int(c[1]))] = true
	for q in halls:
		var north: bool = q.wall[0] in "NS"
		var p: float = q.plane
		var k_ := 1.0 if q.wall[0] in "NW" else -1.0      # to which side of the wall the room lies
		var shell := SurfaceTool.new()     # the skin: masonry or plaster
		var bones := SurfaceTool.new()     # ribs, rails, posts: timber or cut stone
		var roof := SurfaceTool.new()      # the vault and its ribs by themselves: they give way when the lens is close under them
		var ribs := SurfaceTool.new()
		for st in [shell, bones, roof, ribs]: st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var n: int = q.tops.size()
		var wide: float = (q.u1 - q.u0) / n
		var i := 0
		var gaps := []                     # ways through this wall stay open
		for e in g.data.exits:
			if e.side != q.wall[0]: continue
			var line: float = (e.zone[1] if north else e.zone[0])
			if absf(line - p) > 70.0: continue
			var c: float = e.zone[0] if north else e.zone[1]
			var w: float = e.zone[2] if north else e.zone[3]
			gaps.append([c - 9.0, c + w + 9.0, float(e.z) + 46.0])
		var behind: float = minf(p - 8.0, q.back - 1.0) if k_ > 0.0 else maxf(p + 8.0, q.back + 1.0)
		while i < n:
			var x0: float = q.u0 + i * wide
			var x1 := x0 + wide
			var gap = null
			for e in gaps: if x1 > e[0] and x0 < e[1]: gap = e
			if top - q.tops[i] > 3.0: _box(shell, north, x0, x1, q.tops[i] - 30.0, top, p - 12.0 * k_, p - 0.8 * k_)
			if gap == null: _box(shell, north, x0, x1, q.low - 70.0, top, behind - 6.0 * k_, behind)
			else: _box(shell, north, x0, x1, gap[2], top, behind - 6.0 * k_, behind)
			i += 1
		var from: float = q.u0
		var to: float = q.u1
		var ends := [130.0, 130.0]         # so far the wall goes on beyond its ends: not where another one goes on, not into the room itself
		for o in halls:
			if o.wall == q.wall or o.wall[0] != q.wall[0] or absf(o.plane - p) > 24.0: continue
			if absf(o.u1 - q.u0) < 12.0: ends[0] = 0.0
			if absf(o.u0 - q.u1) < 12.0: ends[1] = 0.0
		for e in 2:
			var t := 10.0
			while t < ends[e]:
				var u: float = q.u0 - t if e == 0 else q.u1 + t
				for deep in [-6.0, 4.0, 20.0, 40.0]:
					var at := Vector2(u, p + deep * k_) if north else Vector2(p + deep * k_, u)
					if open_.has(Vector2i(floori(at.x / 16.0), floori(at.y / 16.0))): ends[e] = maxf(t - 12.0, 0.0)
				for b in info.get("near", []):      # nor into a room beside this one, nor right before or over it: it stood there as a partition wall (647, user 2026-12-26)
					var u0: float = b[0] if north else b[1]
					var u1: float = b[2] if north else b[3]
					var p0: float = b[1] if north else b[0]
					var p1: float = b[3] if north else b[2]
					if u > u0 - 22.0 and u < u1 + 22.0 and p > p0 - 110.0 and p < p1 + 110.0: ends[e] = minf(ends[e], maxf(t - 10.0, 0.0))
				t += 8.0
		if ends[0] > 1.0: _box(shell, north, from - ends[0], from + 0.5, q.low - 70.0, top, p - 12.0 * k_, p - 0.6 * k_)
		if ends[1] > 1.0: _box(shell, north, to - 0.5, to + ends[1], q.low - 70.0, top, p - 12.0 * k_, p - 0.6 * k_)
		from -= ends[0]
		to += ends[1]
		_shell(roof, q, from, to, 0.0, top, rad, 1.30)
		_box(bones, north, from, to, top - 4.0, top + 4.0, p - 4.0 * k_, p + 5.0 * k_)
		if temple: _box(bones, north, from, to, top + 4.0, top + 6.5, p - 4.0 * k_, p + 7.5 * k_)
		var x: float = q.u0 + 24.0
		while x - 48.0 > from + 5.0: x -= 48.0
		while x < to - 5.0:
			_shell(ribs, q, x - 4.0, x + 4.0, 6.0, top + 3.0, rad, 1.30)
			_box(bones, north, x - 6.0, x + 6.0, top - 12.0, top + 5.0, p - 2.0 * k_, p + 8.0 * k_)      # the corbel it springs from
			_box(bones, north, x - 4.0, x + 4.0, top - 18.0, top - 12.0, p - 2.0 * k_, p + 5.0 * k_)
			if x < q.u0 - 6.0 or x > q.u1 + 6.0: _box(bones, north, x - 5.0, x + 5.0, q.low - 70.0, top, p - 2.0 * k_, p + 4.0 * k_)      # posts where nothing is drawn any more
			x += 48.0
		for part in [[shell, false, false], [bones, true, false], [roof, false, true], [ribs, true, true]]:
			var m := MeshInstance3D.new()
			part[0].index()
			m.mesh = part[0].commit()
			var mat := _paint(HALL)
			_masonry(mat)
			if temple:
				mat.set_shader_parameter("plain", 1.0)
				mat.set_shader_parameter("dye", (_v(look.rib) if look.has("rib") else Vector3(0.34, 0.25, 0.085)) if part[1] else _v(look.vault) if part[2] and look.has("vault") else _v(look.dye))
				if look.has("vault") and part[0] == shell: mat.set_shader_parameter("plain", 0.0)      # the palace: golden bricks up to the spring of the vault
			elif part[1]: mat.set_shader_parameter("dye", _v(look.dye) * 1.25)
			mat.set_shader_parameter("mossy", 0.0)
			mat.set_shader_parameter("tint", Vector3.ONE)
			mat.set_shader_parameter("ground", q.low)
			mat.set_shader_parameter("high0", top + 12.0)
			mat.set_shader_parameter("deep_up", 88.0)
			m.material_override = mat
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			root.add_child(m)
			if part[2]: arches.append([m, north, p, k_, 1.0, q.wall])
			elif g.walls.has(q.wall):
				m.set_meta("vault", true)
				g.walls[q.wall].parts.append(m)

func plinth() -> ShaderMaterial:         # the bare sides below a floor: the same masonry, down into the dark
	var mat := _paint(HALL)
	_masonry(mat)
	for q in [["by_place", 1.0], ["mossy", 0.0], ["tint", Vector3.ONE], ["high0", 9999.0]]: mat.set_shader_parameter(q[0], q[1])
	return mat

func _masonry(mat: ShaderMaterial) -> void:
	mat.set_shader_parameter("dye", _v(look.dye))
	mat.set_shader_parameter("brick", 16.0)

func _wisps() -> void:                   # pale lights that wander over the water
	for q in info.get("wisps", []):
		var n := MeshInstance3D.new()
		var b := SphereMesh.new()
		b.radius = 1.7
		b.height = 4.6
		b.radial_segments = 10
		b.rings = 6
		n.mesh = b
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_color = _c(look.caps[wander.size() % 3]) * 1.9
		n.material_override = m
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(n)
		n.position = g._at(q[0], q[1], q[2])
		var l := OmniLight3D.new()
		l.light_color = _c(look.caps[wander.size() % 3])
		l.light_energy = 1.1
		l.omni_range = 6.0
		n.add_child(l)
		wander.append([n, n.position, wander.size() * 1.7])

func _dot() -> Texture2D:
	if not pictures.has("dot"):
		var i := Image.create(32, 32, false, Image.FORMAT_RGBA8)
		for y in 32:
			for x in 32: i.set_pixel(x, y, Color(1, 1, 1, pow(clampf(1.0 - Vector2(x - 15.5, y - 15.5).length() / 15.5, 0.0, 1.0), 1.6)))
		i.generate_mipmaps()
		pictures["dot"] = ImageTexture.create_from_image(i)
	return pictures["dot"]

func _air() -> void:                     # small lights that drift, drops from the roof
	var wide := Vector3((info.box[2] - info.box[0]) / 2.0 + 90.0, 60.0, (info.box[3] - info.box[1]) / 2.0 + 90.0) / 16.0
	var mid: Vector3 = g._at((info.box[0] + info.box[2]) / 2.0, (info.box[1] + info.box[3]) / 2.0, 60.0 + info.get("low", 0.0)) / 16.0
	for drops in ([false, true] if look.get("cloud", 0) == 0 and look.get("dry", 0) == 0 else [false]):
		var c := CPUParticles3D.new()
		c.amount = 26 if drops else 70
		c.lifetime = 1.5 if drops else 9.0
		c.preprocess = 9.0
		c.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
		c.emission_box_extents = Vector3(wide.x, 0.5, wide.z) if drops else wide
		c.direction = Vector3.DOWN if drops else Vector3(0.3, 1, 0.2)
		c.spread = 2.0 if drops else 180.0
		c.gravity = Vector3(0, -9.0, 0) if drops else Vector3(0, 0.015, 0)
		c.initial_velocity_min = 0.0 if drops else 0.05
		c.initial_velocity_max = 0.2 if drops else 0.22
		var q := QuadMesh.new()
		q.size = Vector2(0.018, 0.30) if drops else Vector2(0.085, 0.085)
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y if drops else BaseMaterial3D.BILLBOARD_ENABLED
		m.albedo_color = Color(0.55, 0.85, 0.95, 0.55) if drops or not look.has("dust") else _c(look.dust)
		if not drops and not look.has("dust"): m.albedo_color = Color(0.55, 1.0, 0.85, 0.9)
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		m.albedo_texture = _dot()
		m.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA      # none right before the lens
		m.distance_fade_min_distance = 3.0
		m.distance_fade_max_distance = 7.0
		q.material = m
		c.mesh = q
		if not drops:
			var fade := Curve.new()
			fade.add_point(Vector2(0, 0))
			fade.add_point(Vector2(0.3, 1))
			fade.add_point(Vector2(0.7, 0.9))
			fade.add_point(Vector2(1, 0))
			c.scale_amount_curve = fade
		c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		g.add_child(c)
		c.position = mid + Vector3(0, 9.0 if drops else 0.0, 0)

var behind := [false, false, false, false]      # does the camera look from behind the north, west, south, east side?
var down := Vector4.ZERO
var told := Vector4(-1, 0, 0, 0)
func follow() -> void:                   # every picture
	if g.hero == null or g.cam == null: return
	near_him.position = g.hero.position + Vector3(6, 40, 14)
	near_him.visible = g.cave == self
	if look.get("inside", 0) != 0:
		var at: Vector3 = g.cam.position * 16.0
		for a in arches:
			var deep: float = ((at.z + org.y if a[1] else at.x + org.x) - a[2]) * a[3]
			var want := 1.0 if deep > (118.0 if a[4] < 0.5 else 104.0) and (not its_walls.has(a[5]) or its_walls[a[5]].seen > 0.4) and g.cave == self else 0.0      # the vault of the room beside this one hung before the lens (133, 2026-12-27)
			a[4] = move_toward(a[4], want, g.get_process_delta_time() * 5.0) if started else want
			a[0].visible = a[4] > 0.01
			a[0].transparency = 1.0 - smoothstep(0.0, 1.0, a[4])
		started = true
		return
	_open_before()
	_keep_out()
	_follow_screens()
	for m in one_sided: m.set_shader_parameter("lens", g.cam.global_position * 16.0 + Vector3(org.x, -flo, org.y))
	var c := Vector2(g.cam.position.x * 16.0 + org.x, g.cam.position.z * 16.0 + org.y)
	var h := Vector2(g.hero.global_position.x * 16.0 + org.x, g.hero.global_position.z * 16.0 + org.y)
	for f in falls:
		var clear := 1.0 - smoothstep(60.0, 130.0, c.distance_to(f[1]))
		var t := clampf((f[1] - c).dot(h - c) / maxf((h - c).length_squared(), 1.0), 0.0, 1.0)
		if t < 0.97: clear = maxf(clear, 1.0 - smoothstep(80.0, 110.0, f[1].distance_to(c.lerp(h, t))))      # nor one that falls between the lens and him (192)
		if absf(clear - f[0].get_meta("clear", -1.0)) > 0.01:
			f[0].set_meta("clear", clear)
			for m in f[0].find_children("*", "GeometryInstance3D", true, false):
				m.transparency = clear
				m.visible = clear < 0.98
	if not wander.is_empty():
		var now := Time.get_ticks_msec() / 1000.0
		for w in wander: w[0].position = w[1] + Vector3(sin(now * 0.23 + w[2]) * 26.0, sin(now * 0.9 + w[2] * 2.0) * 4.0, cos(now * 0.17 + w[2] * 1.3) * 26.0)

var near_by := -1.0                    # metres from him to the lens at the moment
func _block_beside(x: float, y: float) -> float:      # how high the floor of a room beside his stands there, in the count of his room
	if not "rooms_here" in g or not g.lies_at.has(g.number) or g.cells.has(Vector2i(floori(x / 16.0), floori(y / 16.0))): return -9999.0
	var top := -9999.0
	for n in g.rooms_here:
		var by: Vector3 = g.lies_at[n] - g.lies_at[g.number]
		var b: Array = g.rooms_here[n].box
		if x - by.x < b[0] or x - by.x >= b[2] or y - by.y < b[1] or y - by.y >= b[3]: continue
		var c = g.rooms_here[n].cells.get(Vector2i(floori((x - by.x) / 16.0), floori((y - by.y) / 16.0)))
		if c != null and not c[1]: top = maxf(top, c[0] + by.z)
	return top
var tilt := 0.0                        # how much steeper the lens looks down, radians
var hid_for := 0.0
func _covered(from: Vector3, way: Vector3, far: float) -> bool: return _block_at(from, way, far) < far      # does a block of floor stand between him and the lens?
func _block_at(from: Vector3, way: Vector3, far: float, start := 0.9) -> float:      # where on that line the first block of floor begins, far = none
	var s := start
	while s < far:
		var p := (from + way * s) * 16.0
		var x: float = p.x + g.ORIGIN.x
		var y: float = p.z + g.ORIGIN.y
		var c = g.cells.get(Vector2i(floori(x / 16.0), floori(y / 16.0)))
		if maxf(c[0] if c != null and not c[1] else -9999.0, _block_beside(x, y)) > p.y - g.FLOOR + 1.0: return s
		s += 0.35
	return far
func _keep_out() -> void:                # the lens never goes into the rock: it comes nearer to him, quickly, and goes back slowly
	if g.get("free_cam") == false: return      # the camera of the original stays where it is
	var from: Vector3 = g.target
	var way: Vector3 = g.cam.position - from
	var far := way.length()
	if far < 0.1: return
	way /= far
	# A high block right before him, on the side of the lens (246 281): he was not to be seen at all.  The lens rises until it looks over the edge
	var dt_: float = g.get_process_delta_time()
	var axis := Vector3(-way.z, 0, way.x)
	axis = Vector3.RIGHT if axis.length() < 0.01 else axis.normalized()
	var steep := asin(clampf(way.y, -1.0, 1.0))
	var want := 0.0
	if _covered(from, way, far):
		want = tilt
		for k in 21:
			want = minf(k * 0.07, maxf(0.0, 1.45 - steep))
			if not _covered(from, way.rotated(axis, want), far):
				want = minf(want + 0.17, maxf(0.0, 1.45 - steep))      # a little more than just over the edge: its stones hid all but his hair (399, 227)
				break
	hid_for = hid_for + dt_ if want > 0.0 else 0.0
	if want > 0.0 and hid_for < 0.25: want = 0.0
	if tilt < 0.0: tilt = want
	tilt = lerpf(tilt, want, clampf(dt_ * (4.0 if want > tilt else 2.2), 0.0, 1.0))
	if tilt > 0.004:
		way = way.rotated(axis, tilt)
		g.cam.position = from + way * far
		g.cam.look_at(from, Vector3.UP)
	var free := far
	if _block_at(from, way, far, far - 0.05) < far: free = maxf(_block_at(from, way, far) - 0.6, 2.6)      # no rise helps, the block is too high and too near: the lens stood in the stone and saw nothing (227, 2026-12-29); it comes before it
	var s := 1.4
	while s < far:
		var p := (from + way * s) * 16.0
		if s < far - 1.0 and g.cells.has(Vector2i(floori((p.x + g.ORIGIN.x) / 16.0), floori((p.z + g.ORIGIN.y) / 16.0))):      # a high step of the room itself is no rock: before it the lens clung to his head (149, 200)
			s += 0.2
			continue
		if height(p.x + org.x, p.z + org.y) > p.y - flo - 7.0:
			free = minf(free, maxf(s - 0.5, 2.6))
			break
		s += 0.2
	var dt: float = g.get_process_delta_time()
	if near_by < 0.0: near_by = free
	elif free < near_by: near_by = lerpf(near_by, free, clampf(dt * 16.0, 0.0, 1.0))
	else: near_by = lerpf(near_by, free, clampf(dt * 2.6, 0.0, 1.0))
	near_by = minf(near_by, far)
	g.cam.position = from + way * near_by

func settings(on: bool) -> void:       # as outdoors (route.gd _lighter): smooth edges for half the price
	var v := g.get_viewport()
	v.msaa_3d = Viewport.MSAA_DISABLED if on else ProjectSettings.get_setting("rendering/anti_aliasing/quality/msaa_3d")
	v.screen_space_aa = Viewport.SCREEN_SPACE_AA_SMAA if on else ProjectSettings.get_setting("rendering/anti_aliasing/quality/screen_space_aa")

static func light(env: Environment, sun: DirectionalLight3D, file: String) -> void:      # instead of the light of dungeon.gd
	var its: Dictionary = _book(file).get("look", {})
	env.background_color = Color(0.010, 0.046, 0.056)
	env.ambient_light_color = Color(0.42, 0.66, 0.74)
	env.ambient_light_energy = 0.42
	env.ssao_enabled = false            # the price of a row of waterfalls, hardly to be seen in here
	env.fog_enabled = true
	env.fog_light_color = Color(0.020, 0.105, 0.125)
	env.fog_light_energy = 1.0
	env.fog_density = 0.011
	env.fog_sky_affect = 0.0
	env.glow_intensity = 0.65
	env.glow_bloom = 0.10
	env.adjustment_contrast = 1.08
	env.adjustment_saturation = 1.10
	sun.light_color = Color(0.74, 0.92, 1.0)
	sun.light_energy = 1.05
	if its.is_empty(): return
	env.background_color = _c(its.dark) if not its.has("inside") else Color(0.004, 0.004, 0.005)
	env.ambient_light_color = _c(its.ambient)
	env.fog_light_color = _c(its.fog)
	sun.light_color = _c(its.sun)
	env.fog_density = 0.013 if its.keep else 0.011
	if its.has("inside"):
		env.fog_density = 0.004
		env.fog_light_color = _c(its.fog) * 0.35
		env.ambient_light_energy = 0.36
	if int(_book(file).get("dark", 0)) == 1:      # as in the original: around the room it is black
		env.background_color = Color(0.004, 0.004, 0.005)
		env.fog_light_color = Color(0, 0, 0)
