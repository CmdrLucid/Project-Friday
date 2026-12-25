extends RefCounted
# The landscape round the outdoor rooms (2026-12-25; files: tools/landscape.py): one picture of heights, one of paint.  Flat grids of four finenesses lie over the land in tiles; the graphics chip lifts their points to the heights, so hills cost
# almost no work for the processor, and what is far away is coarse.  Plants are drawn in groups (three finenesses).  All rooms of a landscape lie in it; `room` = the one he is in, its zero is the zero of the world.
const TILE := 256.0                    # units a tile
const FINE := [[64, 0.0, 30.0], [32, 30.0, 62.0], [16, 62.0, 130.0], [8, 130.0, 0.0]]      # points a side, seen from .. to (metres = cells)
const PATCH := 224.0
const NEAR_TO := 13.0                 # metres from the lens: the good model of a plant (5800 triangles a pine), then the simple one (900), far away a cone (48)
var info: Dictionary
var heights: Image
var off := Vector3.ZERO                # zero of the room in the world (units)
var g: Node                            # the place (route.gd)
static var textures := {}
var air: Array[ShaderMaterial] = []    # all that must know where he is (grass bends before him)
var carpets: Array = []                # grass and flowers: patches that go along with him, [node, spacing]

# shared by ground, grass and trees: shadows of clouds that drift over the land, and the wind that runs through it in gusts
const AIR := """
uniform sampler2D soft_noise : filter_linear_mipmap, repeat_enable;
float cloud(vec2 q) {
	float c = texture(soft_noise, q / 2600.0 + TIME * vec2(0.0042, 0.0018)).r * 0.65 + texture(soft_noise, q / 1100.0 + TIME * vec2(0.0060, 0.0031)).r * 0.35;
	return mix(0.66, 1.0, smoothstep(0.40, 0.56, c));
}
float gust(vec2 q) { return texture(soft_noise, q / 620.0 - TIME * vec2(0.075, 0.030)).r; }
"""
const MEADOW := """
vec3 meadow_at(vec2 q, float wood) {
	float big = textureLod(grass, q / 900.0, 2.0).g * 0.6 + textureLod(grass, q.yx / 370.0, 2.0).g * 0.4;
	vec3 m = textureLod(grass, q / 128.0, 3.0).rgb;
	m *= mix(vec3(0.80, 0.90, 0.72), vec3(1.18, 1.10, 0.86), smoothstep(0.30, 0.62, big));
	return mix(m, m * vec3(0.55, 0.66, 0.50), wood * 0.75);
}
"""
const BLADES := """
shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;
uniform sampler2D high : filter_linear, repeat_disable;
uniform sampler2D paint : filter_linear, repeat_disable;
uniform sampler2D grass : source_color, filter_linear_mipmap, repeat_enable;
uniform vec2 zero;
uniform vec2 span;
uniform float lift;
uniform float sea;
uniform vec3 origin;
uniform vec3 hero;       // his place in units of the room
uniform vec2 middle;     // of the patch
uniform vec3 eye;        // the lens
uniform float space;     // units between two tufts
uniform float reach_in;  // the patch begins / ends here (units from him)
uniform float reach;
uniform float tall;
uniform bool flower;
AIRMEADOW
varying vec3 tint;
varying float up;
float h21(vec2 p) { p = fract(p * vec2(0.1234, 0.3456)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float height(vec2 q) { return textureLod(high, (q - zero) / span, 0.0).r; }
void vertex() {
	vec2 cell = floor((MODEL_MATRIX[3].xz * 16.0 + origin.xz) / space + 0.5);
	vec2 id = mod(cell, 4096.0);
	float a = h21(id + 1.7);
	float b = h21(id.yx + 9.2);
	float c = h21(id + 33.1);
	vec2 q = (cell + (vec2(a, b) - 0.5) * 0.95) * space;
	vec2 uv = (q - zero) / span;
	vec4 k = textureLod(paint, uv, 0.0);
	float h = height(q);
	float gx = height(q + vec2(4.0, 0.0)) - height(q - vec2(4.0, 0.0));
	float gz = height(q + vec2(0.0, 4.0)) - height(q - vec2(0.0, 4.0));
	float grow = smoothstep(0.42, 0.20, k.r) * smoothstep(0.35, 0.10, k.g) * smoothstep(0.62, 0.42, length(vec2(gx, gz)) / 8.0) * step(sea + 6.0, h) * (1.0 - k.b);
	float lush = textureLod(soft_noise, q / 420.0, 0.0).r;       // high and low meadow in patches
	float d = distance(q, middle);
	grow *= smoothstep(reach, reach * 0.80, d) * smoothstep(reach_in * 0.86, reach_in, d + 0.001);
	grow *= smoothstep(26.0, 60.0, distance(vec3(q.x, h - lift, q.y), eye));      // no blade right before the lens
	float kind = textureLod(soft_noise, q / 260.0 + 0.37, 0.0).r;
	if (flower) { grow *= smoothstep(0.52, 0.60, kind) * step(0.35, c) * (1.0 - k.a * 0.6); }
	else { grow *= mix(1.0, 0.55, k.a); }
	float clump = textureLod(soft_noise, q / 74.0, 0.0).r;      // tufts stand together, between them it is short
	float size = grow * mix(0.62, 1.25, smoothstep(0.35, 0.65, lush)) * mix(0.55, 1.30, smoothstep(0.36, 0.62, clump)) * (0.75 + 0.50 * c);
	if (flower) { size = grow * (0.8 + 0.5 * c); }
	if (size < 0.12) { VERTEX = vec3(0.0, -99999.0, 0.0) ; }
	else {
		float turn = a * 6.2832;
		vec3 v = VERTEX;
		v.xz = mat2(vec2(cos(turn), sin(turn)), vec2(-sin(turn), cos(turn))) * v.xz;
		up = UV.y;
		v *= vec3(mix(1.0, size, 0.5), size * tall, mix(1.0, size, 0.5));
		float w = gust(q);
		vec2 bend = vec2(0.85, 0.35) * (w * 1.7 - 0.45 + 0.13 * sin(TIME * 2.9 + a * 6.0 + q.x * 0.08)) * tall * size * 0.75 * up * up;
		vec2 away = q - hero.xz;
		float near = smoothstep(17.0, 5.0, length(away)) * step(abs(h - lift - hero.y), 14.0);      // it makes way for him
		bend += normalize(away + 0.001) * near * v.y * 0.95 * up;
		v.y *= 1.0 - near * 0.45 * up;
		v.xz += bend;
		VERTEX = v + vec3(q.x - MODEL_MATRIX[3].x * 16.0 - origin.x, h - lift + origin.y - MODEL_MATRIX[3].y * 16.0 - 0.4, q.y - MODEL_MATRIX[3].z * 16.0 - origin.z);
		NORMAL = normalize(vec3(-gx, 13.0, -gz) + vec3(v.x, 0.0, v.z) * 0.25);
		vec3 m = meadow_at(q, k.a);
		if (flower && COLOR.r > 0.5) {
			float t = textureLod(soft_noise, q.yx / 520.0 + 0.11, 0.0).r + (c - 0.5) * 0.10;
			m = t < 0.44 ? vec3(0.95, 0.80, 0.14) : t < 0.50 ? vec3(0.93, 0.93, 0.90) : t < 0.56 ? vec3(0.88, 0.22, 0.12) : vec3(0.44, 0.34, 0.86);
			m = COLOR.g > 0.5 ? vec3(0.90, 0.62, 0.08) : m;
		} else { m = mix(m * 0.74, m * mix(vec3(1.42, 1.46, 1.00), vec3(1.78, 1.52, 0.92), smoothstep(0.42, 0.66, lush) * 0.6 + b * 0.4) + vec3(0.015, 0.025, 0.0), up * up) * (0.92 + 0.18 * c) * (0.90 + 0.42 * smoothstep(0.45, 0.75, w) * up); }      // the gust runs over the meadow as a light wave
		tint = m * cloud(q);
	}
}
void fragment() {
	if (!FRONT_FACING) { NORMAL = -NORMAL; }
	NORMAL = normalize(mix(NORMAL, (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz, 0.65));
	ALBEDO = tint;
	ROUGHNESS = 0.9;
	BACKLIGHT = tint * 0.35 * up;
}
"""
const TREE := """
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
uniform sampler2D skin : source_color, filter_linear_mipmap, repeat_enable;
uniform vec3 origin;
AIRMEADOW
varying float shade;
varying vec3 hue;
varying float gone;
void vertex() {
	vec3 root = MODEL_MATRIX[3].xyz * 16.0;
	vec2 q = root.xz + origin.xz;
	float w = gust(q);
	float y = max(0.0, (MODEL_MATRIX * vec4(VERTEX, 1.0)).y * 16.0 - root.y);
	vec3 push = vec3(0.8, 0.0, 0.35) * (w * 2.0 - 0.5 + 0.35 * sin(TIME * 1.7 + q.x * 0.05 + q.y * 0.03)) * pow(y / 50.0, 1.6) * 2.3;
	VERTEX += inverse(mat3(MODEL_MATRIX)) * (push / 16.0);
	shade = cloud(q);
	float a = fract(sin(dot(floor(q), vec2(12.9898, 78.233))) * 43758.5453);
	hue = mix(vec3(0.84, 0.96, 0.92), vec3(1.16, 1.06, 0.80), a);
}
void fragment() {
	float far = length(VERTEX);
	float dots = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
	if (smoothstep(1.0, 7.0, far) < dots) { discard; }      // a tree right before the lens dissolves
	ALBEDO = texture(skin, UV).rgb * hue * shade;
	ROUGHNESS = 0.9;
	SPECULAR = 0.2;
}
"""
const WINGS := """
shader_type spatial;
render_mode cull_disabled, unshaded, shadows_disabled;
uniform float flap = 7.0;
uniform float ring = 20.0;       // metres
uniform float size = 1.0;
uniform bool gull;
varying vec3 tint;
void vertex() {
	float a = fract(sin(float(INSTANCE_ID) * 12.9898) * 43758.5453);
	float b = fract(sin(float(INSTANCE_ID) * 78.233) * 43758.5453);
	float t = TIME * (gull ? 0.16 + 0.10 * a : 0.9 + 0.8 * a) + a * 40.0;
	vec3 at = gull ? vec3(cos(t) * ring * (0.6 + b), 2.5 * sin(t * 1.7 + b * 6.0), sin(t) * ring * (0.5 + a)) : vec3(sin(t) + 0.5 * sin(t * 2.3 + b * 9.0), 0.35 + 0.28 * sin(t * 3.1 + a * 7.0), cos(t * 0.8) + 0.4 * sin(t * 1.9)) * vec3(1.6, 1.0, 1.6);
	float e = 0.02;
	vec3 go = gull ? vec3(-sin(t) * (0.6 + b), 0.0, cos(t) * (0.5 + a)) : vec3(cos(t) + 1.15 * cos(t * 2.3 + b * 9.0), 0.0, -0.8 * sin(t * 0.8) + 0.76 * cos(t * 1.9));
	go = normalize(go + vec3(0.0001));
	vec3 side = vec3(-go.z, 0.0, go.x);
	float beat = gull ? 0.25 + 0.55 * sin(TIME * flap + a * 20.0) * smoothstep(-0.2, 0.6, sin(TIME * 0.7 + b * 20.0)) : 0.9 * sin(TIME * flap * (1.0 + a) + a * 20.0) + 0.4;
	vec3 v = VERTEX * size;
	VERTEX = at + go * v.z + side * v.x * cos(beat) + vec3(0.0, abs(v.x) * sin(beat) + v.y, 0.0);
	tint = gull ? mix(vec3(0.96), vec3(0.45, 0.48, 0.55), smoothstep(0.6, 1.0, abs(UV.x))) : a < 0.4 ? vec3(0.98, 0.86, 0.25) : a < 0.7 ? vec3(0.95, 0.95, 0.98) : vec3(0.35, 0.55, 0.95);
}
void fragment() { ALBEDO = tint * 0.92; }
"""

const SHADER := """
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
uniform sampler2D high : filter_linear, repeat_disable;
uniform sampler2D paint : filter_linear, repeat_disable;
uniform sampler2D grass : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D dirt : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D sand : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec2 zero;       // map units of the corner of the picture, seen from the room's zero
uniform vec2 span;       // units
uniform float lift;      // height of the room's zero in the world
uniform float sea;
uniform vec3 origin;     // units of the world's zero in the room (ORIGIN.x, FLOOR, ORIGIN.y)
AIRMEADOW
varying vec3 p;          // place in units, x east, y up (world height), z south
float height(vec2 q) { return textureLod(high, (q - zero) / span, 0.0).r; }
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX.x, 0.0, VERTEX.z, 1.0)).xyz * 16.0;
	vec2 q = w.xz + origin.xz;
	float h = height(q) - VERTEX.y;      // VERTEX.y = the skirt under the edge, closes the seams between coarse and fine
	p = vec3(q.x, h, q.y);
	VERTEX.y = h - lift + origin.y;
}
float soft(vec2 q) { return texture(grass, q).g; }
void fragment() {
	float far = length(VERTEX);
	float e = mix(3.0, 14.0, smoothstep(20.0, 160.0, far));
	vec2 q = p.xz;
	float gx = height(q + vec2(e, 0.0)) - height(q - vec2(e, 0.0));
	float gz = height(q + vec2(0.0, e)) - height(q - vec2(0.0, e));
	vec3 n = normalize(vec3(-gx, 2.0 * e, -gz));
	vec4 c = texture(paint, (q - zero) / span);
	float big = soft(q / 900.0) * 0.6 + soft(q.yx / 370.0) * 0.4;      // slow change of colour, so nothing looks tiled
	vec3 meadow = texture(grass, q / 128.0).rgb;
	meadow = mix(meadow, texture(grass, q.yx / 410.0).rgb, 0.35);
	meadow *= mix(vec3(0.80, 0.90, 0.72), vec3(1.18, 1.10, 0.86), smoothstep(0.30, 0.62, big));
	meadow = mix(meadow, meadow * vec3(0.55, 0.66, 0.50), c.a * 0.75);      // floor of the woods
	vec3 way = texture(dirt, q / 128.0).rgb;
	vec3 shore = texture(sand, q / 160.0).rgb * mix(vec3(0.62, 0.58, 0.50), vec3(1.0), smoothstep(sea + 1.0, sea + 9.0, p.y));      // wet at the water's edge
	vec3 a = abs(n);
	vec3 k = pow(a, vec3(4.0));
	k /= k.x + k.y + k.z;
	float s = 150.0;
	vec2 u = p.zy * vec2(1.0, -1.0);
	vec2 v = p.xy * vec2(1.0, -1.0);
	vec3 stone = texture(rock, u / s).rgb * k.x + texture(rock, v / s).rgb * k.z + texture(rock, q / s).rgb * k.y;
	vec3 wide = texture(rock, u / 610.0).rgb * k.x + texture(rock, v / 610.0).rgb * k.z + stone * k.y;
	float side = p.x + p.z;
	float layer = texture(soft_noise, vec2(side / 1900.0, p.y / 210.0)).r;      // layers of the rock, lying
	float runs = texture(soft_noise, vec2(side / 170.0, p.y / 1500.0)).r;       // dark runs of the rain, upright
	stone = mix(stone, wide, 0.45);
	float grey = dot(stone, vec3(0.34, 0.45, 0.21));
	stone = mix(stone, vec3(grey) * vec3(1.12, 1.0, 0.80), 0.14 + 0.26 * smoothstep(0.35, 0.65, layer));
	stone *= mix(0.72, 1.22, smoothstep(0.32, 0.66, layer)) * mix(0.80, 1.08, smoothstep(0.34, 0.60, runs));
	stone = mix(stone, stone * vec3(0.80, 0.84, 0.92) * 1.12, c.b);
	stone = mix(stone * vec3(0.50, 0.50, 0.46), stone, smoothstep(sea + 1.0, sea + 14.0, p.y));      // dark where the waves reach
	float steep = 1.0 - n.y;
	float bare = smoothstep(0.17, 0.34, steep + (big - 0.45) * 0.22 + c.b * 0.10);
	float moss = smoothstep(0.50, 0.68, soft(vec2(side, p.y * 2.0) / 260.0) + (0.5 - steep) * 0.35) * smoothstep(sea + 20.0, sea + 60.0, p.y) * (1.0 - c.b);
	stone = mix(stone, meadow * vec3(0.70, 0.74, 0.58), moss * 0.7);
	vec3 col = mix(meadow, way, c.r * (1.0 - bare * 0.7));
	col = mix(col, shore, c.g);
	col = mix(col, stone, bare);
	vec3 rn = (texture(rock_n, p.zy * vec2(1.0, -1.0) / s).xyz * k.x + texture(rock_n, p.xy * vec2(1.0, -1.0) / s).xyz * k.z + texture(rock_n, q / s).xyz * k.y) * 2.0 - 1.0;
	vec3 t = normalize(cross(vec3(0.0, 0.0, 1.0), n) + vec3(0.0001));
	vec3 b = cross(n, t);
	n = normalize(n + (t * rn.x + b * rn.y) * bare * 0.9);
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	ALBEDO = col * cloud(q);
	ROUGHNESS = mix(0.95, 0.80, bare);
	SPECULAR = 0.22;
}
"""

static func of(room: int, assets: String):
	var dir := assets.path_join("landscape")
	if OS.get_environment("LANDSTALKER_GODOT_LAND") == "0" or not DirAccess.dir_exists_absolute(dir): return null      # test aid: LAND=0 = the single room as before
	for f in DirAccess.get_files_at(dir):
		if not f.ends_with(".json"): continue
		var d = JSON.parse_string(FileAccess.get_file_as_string(dir.path_join(f)))
		if d is Dictionary and d.rooms.has(str(room)):
			var l = load("res://landscape.gd").new()
			l.info = d
			var raw := FileAccess.get_file_as_bytes(dir.path_join(f.replace(".json", ".bin")))
			l.heights = Image.create_from_data(int(d.w), int(d.h), false, Image.FORMAT_RH, raw)
			l.off = Vector3(d.rooms[str(room)][0], d.rooms[str(room)][1], d.rooms[str(room)][2])
			l.info.paint = Image.load_from_file(dir.path_join(f.replace(".json", ".png")))
			return l
	return null

func height(x: float, y: float) -> float:      # of the room's units
	var i := clampi(int((x + off.x - info.x) / info.res), 0, int(info.w) - 1)
	var j := clampi(int((y + off.y - info.y) / info.res), 0, int(info.h) - 1)
	return heights.get_pixel(i, j).r - off.z

func has(room: int) -> bool: return info.rooms.has(str(room))
func shift(room: int) -> Vector3:      # where another room lies, seen from this one
	var r: Array = info.rooms[str(room)]
	return Vector3(r[0], r[1], r[2]) - off

func _tex(file: String, linear := false) -> Texture2D:
	if not textures.has(file):
		var img := Image.load_from_file(g.assets_base.path_join("outdoor_ground/" + file))
		if img == null: return null
		img.generate_mipmaps(linear)
		textures[file] = ImageTexture.create_from_image(img)
	return textures[file]

func _grid(n: int) -> ArrayMesh:       # n x n quads over a tile, round the edge a skirt
	var st := PackedVector3Array()
	var ix := PackedInt32Array()
	var s := TILE / n
	for j in n + 3:
		for i in n + 3:
			var x := clampi(i - 1, 0, n)
			var y := clampi(j - 1, 0, n)
			st.append(Vector3(x * s, 0.0 if x == i - 1 and y == j - 1 else 26.0, y * s))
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

var common := {}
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

func build(place: Node) -> void:
	g = place
	var world: Node3D = g.world
	var mat := ShaderMaterial.new()
	mat.shader = Shader.new()
	mat.shader.code = SHADER.replace("AIRMEADOW", AIR)
	var zero := Vector2(info.x - off.x, info.y - off.y)
	for q in [["high", ImageTexture.create_from_image(heights)], ["paint", ImageTexture.create_from_image(info.paint)], ["grass", _tex("town_grass.png")], ["dirt", _tex("town_dirt.png")], ["sand", _tex("beach_sand.png")], ["rock", _tex("route_rock.png")],
			["rock_n", _tex("route_rock_n.png", true)], ["zero", zero], ["span", Vector2(info.w, info.h) * info.res], ["lift", off.z], ["sea", info.sea], ["origin", Vector3(g.ORIGIN.x, g.FLOOR, g.ORIGIN.y)], ["soft_noise", _noise()]]:
		mat.set_shader_parameter(q[0], q[1])
		common[q[0]] = q[1]
	var grids := FINE.map(func(f): return _grid(f[0]))
	var wide := int(TILE / info.res)
	var low := heights.duplicate() as Image
	for ty in range(0, int(info.h), wide):
		for tx in range(0, int(info.w), wide):
			var a := 1e9
			var b := -1e9
			for j in range(ty, mini(ty + wide + 1, int(info.h)), 4):
				for i in range(tx, mini(tx + wide + 1, int(info.w)), 4):
					var h := low.get_pixel(i, j).r
					a = minf(a, h)
					b = maxf(b, h)
			if b < info.sea - 34.0: continue      # deep water: nothing of the ground is seen
			for k in FINE.size():
				var m := MeshInstance3D.new()
				m.mesh = grids[k]
				m.material_override = mat
				m.position = Vector3(zero.x + tx * info.res - g.ORIGIN.x, 0, zero.y + ty * info.res - g.ORIGIN.y)
				m.custom_aabb = AABB(Vector3(0, a - off.z + g.FLOOR - 30.0, 0), Vector3(TILE, b - a + 60.0, TILE))
				m.visibility_range_begin = FINE[k][1]
				m.visibility_range_end = FINE[k][2]
				if k > 1: m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				world.add_child(m)
	_plants()
	_carpet(3.8, 0.0, 190.0, 5.8, 3)      # grass: fine and thick round him, further out fewer, wider tufts
	_carpet(6.8, 172.0, 420.0, 6.2, 2)
	_carpet(13.0, 385.0, 860.0, 6.8, 1)
	_carpet(12.0, 0.0, 420.0, 7.2, 0)      # flowers
	_flyers()

func _plants() -> void:
	var files := {"pine": "massan_square/Pine.glb", "shrub": "massan_square/Shrub.glb", "rock": "outdoor_things/Granite_Block.glb"}
	files.rock = "massan_stone/Boulder.glb"
	for k in files:
		var spots := []
		for i in info.plants[k]: spots.append(Transform3D(Basis(Vector3.UP, deg_to_rad(float(i[3]))).scaled(Vector3.ONE * float(i[4])), g._at(i[0] - off.x, i[1] - off.y, i[2] - off.z)))
		many(files[k], spots, k == "pine")

func _cone() -> Mesh:                  # a pine from far away: three rings, 48 triangles
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for r in [[4.0, 24.0, 13.0], [16.0, 36.0, 10.0], [28.0, 50.0, 6.5]]:
		for i in 8:
			var a := TAU * i / 8.0
			var b := TAU * (i + 1) / 8.0
			for v in [[a, r[2], r[0]], [0.0, 0.0, r[1]], [b, r[2], r[0]]]:
				st.set_normal(Vector3(cos((a + b) / 2.0), 0.55, sin((a + b) / 2.0)).normalized())
				st.set_color(Color(0.05, 0.27, 0.16).lerp(Color(0.16, 0.50, 0.27), 1.0 if v[1] == 0.0 else 0.0))
				st.add_vertex(Vector3(cos(v[0]) * v[1], v[2], sin(v[0]) * v[1]))
	var m := st.commit()
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.roughness = 1.0
	m.surface_set_material(0, mat)
	return m

func many(file: String, spots: Array, tall := false) -> void:      # the same thing many times, in groups; near the good model, then the simple one, far away a cone
	var world: Node3D = g.world
	var groups := {}
	for s: Transform3D in spots:
		var k := Vector2i(floori(s.origin.x / PATCH), floori(s.origin.z / PATCH))
		if not groups.has(k): groups[k] = []
		groups[k].append(s)
	var simple: String = g.assets_base.path_join("game/far").path_join(file)
	var easy := FileAccess.file_exists(simple)
	var steps := [[g._model(g.assets_base, {"file": file}), 0.0, NEAR_TO if easy else 90.0]]
	if easy:
		steps.append([g._load_glb(simple), NEAR_TO, 52.0 if tall else 90.0])
		steps.append([g._load_glb(simple), 0.0, 40.0, true])      # only its shadow, for near and middle
	if tall:
		var c := MeshInstance3D.new()
		c.mesh = _cone()
		var h := Node3D.new()
		h.add_child(c)
		steps.append([h, 52.0, 0.0])
	for n in steps.size():
		var one: Node3D = steps[n][0]
		if one == null: continue
		world.add_child(one)
		for m: MeshInstance3D in one.find_children("*", "MeshInstance3D", true, false):
			var own := world.global_transform.affine_inverse() * m.global_transform
			for k in groups:
				var mid := Vector3.ZERO
				for s in groups[k]: mid += s.origin / groups[k].size()
				var mm := MultiMesh.new()
				mm.transform_format = MultiMesh.TRANSFORM_3D
				mm.mesh = m.mesh
				mm.instance_count = groups[k].size()
				for i in groups[k].size(): mm.set_instance_transform(i, Transform3D(Basis(), -mid) * groups[k][i] * own)
				var inst := MultiMeshInstance3D.new()
				inst.multimesh = mm
				inst.position = mid
				for q in m.get_surface_override_material_count():
					if m.get_surface_override_material(q) != null: inst.material_override = m.get_surface_override_material(q)
				var dark: bool = steps[n].size() > 3
				if tall and n < steps.size() - 1: inst.material_override = _tree(inst, m)
				elif n == 0: _see_through(inst, m)
				if file.contains("Boulder"): inst.material_override = _stone()
				inst.visibility_range_begin = steps[n][1]
				inst.visibility_range_end = steps[n][2]
				if easy: inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if dark else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				world.add_child(inst)
		world.remove_child(one)
		one.queue_free()

func _see_through(inst: MultiMeshInstance3D, m: MeshInstance3D) -> void:      # a tree right before the lens dissolves instead of hiding everything
	var mat = inst.material_override if inst.material_override != null else m.mesh.surface_get_material(0)
	if not mat is BaseMaterial3D: return
	var own := mat.duplicate() as BaseMaterial3D
	own.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_DITHER
	own.distance_fade_min_distance = 1.0
	own.distance_fade_max_distance = 7.0
	inst.material_override = own

var trees := {}
func _tree(inst: MultiMeshInstance3D, m: MeshInstance3D) -> Material:      # the paint of the model, with wind, shadows of clouds and a hue of its own for every tree
	var old = inst.material_override if inst.material_override != null else m.mesh.surface_get_material(0)
	if not old is BaseMaterial3D or old.albedo_texture == null: return old
	if not trees.has(old.albedo_texture):
		var w := ShaderMaterial.new()
		w.shader = Shader.new()
		w.shader.code = TREE.replace("AIRMEADOW", AIR)
		w.set_shader_parameter("skin", old.albedo_texture)
		for k in ["origin", "soft_noise"]: w.set_shader_parameter(k, common[k])
		trees[old.albedo_texture] = w
	return trees[old.albedo_texture]

static var stone: StandardMaterial3D
func _stone() -> Material:
	if stone == null:
		stone = StandardMaterial3D.new()
		stone.albedo_texture = _tex("route_rock.png")
		stone.normal_enabled = true
		stone.normal_texture = _tex("route_rock_n.png", true)
		stone.uv1_triplanar = true
		stone.uv1_world_triplanar = true
		stone.uv1_scale = Vector3.ONE * 0.11
		stone.roughness = 0.85
	return stone

func _tuft(kind: int) -> ArrayMesh:      # 3 = near: five blades of three bends, 2 = four blades of two, 1 = three wide ones; 0 = a flower: stem and head of six petals
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var put := func(v: Vector3, up: float, c := Color(0, 0, 0)) -> void:
		st.set_color(c)
		st.set_uv(Vector2(0, up))
		st.set_normal(Vector3.UP)
		st.add_vertex(v)
	var rng := RandomNumberGenerator.new()
	rng.seed = 4 + kind
	for i in ([1, 3, 4, 5][kind] as int):
		var a := i * 2.39996 + rng.randf() * 0.5
		var out := Vector3(cos(a), 0, sin(a))
		var foot := out * (0.0 if kind == 0 else rng.randf_range(0.2, [0.0, 4.2, 2.4, 1.35][kind]))
		var side := Vector3(-sin(a), 0, cos(a)) * ([0.20, 1.05, 0.52, 0.30][kind] as float)
		var h := 1.0 if kind == 0 else rng.randf_range(0.62, 1.12)
		var lean := out * (0.1 if kind == 0 else rng.randf_range(0.9, 2.6))
		var n: int = [1, 1, 1, 2][kind]
		var rows := []
		for k in n + 1:
			var u := float(k) / (n + 1)
			var mid := foot + lean * u * u + Vector3.UP * h * (1.0 - pow(1.0 - u, 1.55)) * 0.98
			rows.append([mid - side * (1.0 - u * 0.75), mid + side * (1.0 - u * 0.75), u])
		var tip := foot + lean + Vector3.UP * h * 0.98
		for k in n:
			for q in [[rows[k], 0], [rows[k], 1], [rows[k + 1], 0], [rows[k], 1], [rows[k + 1], 1], [rows[k + 1], 0]]: put.call(q[0][q[1]], q[0][2])
		for q in [[rows[n][0], rows[n][2]], [rows[n][1], rows[n][2]], [tip, 1.0]]: put.call(q[0], q[1])
	if kind == 0:
		for i in 6:
			var a := TAU * i / 6.0
			var b := TAU * (i + 1) / 6.0
			var m := (a + b) / 2.0
			for v in [Vector3(0, 0.98, 0), Vector3(cos(a) * 0.95, 1.0, sin(a) * 0.95), Vector3(cos(m) * 1.7, 0.99, sin(m) * 1.7), Vector3(0, 0.98, 0), Vector3(cos(m) * 1.7, 0.99, sin(m) * 1.7), Vector3(cos(b) * 0.95, 1.0, sin(b) * 0.95)]: put.call(v, 1.0, Color(1, 0, 0))
			for v in [Vector3(0, 1.14, 0), Vector3(cos(a) * 0.45, 1.06, sin(a) * 0.45), Vector3(cos(b) * 0.45, 1.06, sin(b) * 0.45)]: put.call(v, 1.0, Color(1, 1, 0))
	return st.commit()

func _carpet(space: float, from: float, to: float, tall: float, kind: int) -> void:      # a square patch of tufts that goes along with him in steps of its own spacing; the chip puts each on the ground, what stands on ways, rock or sand is left out
	var n := int(ceil(to / space))
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = BLADES.replace("AIRMEADOW", AIR + MEADOW)
	for k in common: m.set_shader_parameter(k, common[k])
	for q in [["space", space], ["reach_in", from], ["reach", to], ["tall", tall], ["flower", kind == 0]]: m.set_shader_parameter(q[0], q[1])
	var tuft := _tuft(kind)
	var parts := {}                       # in tiles: what lies behind the lens is not reckoned
	var side := maxf(to * 2.0 / 7.0, space * 4.0)
	for j in range(-n, n + 1):
		for i in range(-n, n + 1):
			var r := Vector2(i, j).length() * space
			if r > to + space or r < from * 0.84 - space: continue
			var k := Vector2i(floori((i * space + side * 0.5) / side), floori((j * space + side * 0.5) / side))
			if not parts.has(k): parts[k] = []
			parts[k].append(Vector2(i, j) * space)
	var all := Node3D.new()
	g.world.add_child(all)
	for k in parts:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = tuft
		mm.instance_count = parts[k].size()
		for i in parts[k].size(): mm.set_instance_transform(i, Transform3D(Basis(), Vector3(parts[k][i].x, 0, parts[k][i].y)))
		var inst := MultiMeshInstance3D.new()
		inst.multimesh = mm
		inst.material_override = m
		inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		inst.custom_aabb = AABB(Vector3((k.x - 0.5) * side - 20.0, -300, (k.y - 0.5) * side - 20.0), Vector3(side + 40.0, 600, side + 40.0))
		all.add_child(inst)
	air.append(m)
	carpets.append([all, space])

func follow(at: Vector3, eye: Vector3) -> void:      # route.gd, every picture: his drawn place and that of the lens, in units
	var mid := at.lerp(eye, 0.42)
	for m in air: 
		m.set_shader_parameter("hero", Vector3(at.x, at.z, at.y))
		m.set_shader_parameter("middle", Vector2(mid.x, mid.y))
		m.set_shader_parameter("eye", Vector3(eye.x, eye.z, eye.y))
	for c in carpets:                     # the shader finds the cell from the place, so the patch must lie on the grid of the room's units
		var q := Vector2(roundf(mid.x / c[1]) * c[1], roundf(mid.y / c[1]) * c[1])
		c[0].position = Vector3(q.x - g.ORIGIN.x, at.z + g.FLOOR, q.y - g.ORIGIN.y)
	if flies: flies.global_position = Vector3(at.x - g.ORIGIN.x, at.z + g.FLOOR + 8.0, at.y - g.ORIGIN.y) / 16.0 if flies.global_position.distance_to(Vector3(at.x - g.ORIGIN.x, at.z + g.FLOOR, at.y - g.ORIGIN.y) / 16.0) > 16.0 else flies.global_position
	if gulls: gulls.global_position = Vector3(at.x - g.ORIGIN.x, (info.sea - off.z + g.FLOOR + 210.0), at.y - g.ORIGIN.y) / 16.0

var flies: MultiMeshInstance3D
var gulls: MultiMeshInstance3D
func _flyers() -> void:                # gulls over the coast, butterflies where he stays: they fly by themselves on the chip
	for gull in [true, false]:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for s in [-1.0, 1.0]:
			for v in [[0.0, 0.0, 0.22], [s * 0.55, 0.06, 0.10], [0.0, 0.0, -0.18], [s * 0.55, 0.06, 0.10], [s * 1.0, 0.0, -0.16], [0.0, 0.0, -0.18]]:
				st.set_uv(Vector2(v[0], 0))
				st.set_normal(Vector3.UP)
				st.add_vertex(Vector3(v[0], v[1], v[2]))
		for v in [[-0.09, 0, 0.2], [0.09, 0, 0.2], [0, 0.02, 0.55], [-0.09, 0, -0.2], [0.09, 0, -0.2], [0, 0.02, -0.5], [-0.09, 0, 0.2], [0.09, 0, -0.2], [-0.09, 0, -0.2], [-0.09, 0, 0.2], [0.09, 0, 0.2], [0.09, 0, -0.2]]:
			st.set_uv(Vector2.ZERO)
			st.set_normal(Vector3.UP)
			st.add_vertex(Vector3(v[0], v[1], v[2]))
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = st.commit()
		mm.instance_count = 9 if gull else 7
		for i in mm.instance_count: mm.set_instance_transform(i, Transform3D(Basis(), Vector3.ZERO if gull else Vector3(sin(i * 2.4) * (2.0 + i), 0, cos(i * 2.4) * (2.0 + i))))
		var m := ShaderMaterial.new()
		m.shader = Shader.new()
		m.shader.code = WINGS
		for q in [["gull", gull], ["size", 0.85 if gull else 0.16], ["flap", 7.0 if gull else 17.0], ["ring", 17.0]]: m.set_shader_parameter(q[0], q[1])
		var inst := MultiMeshInstance3D.new()
		inst.multimesh = mm
		inst.material_override = m
		inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		inst.custom_aabb = AABB(Vector3(-40, -20, -40), Vector3(80, 40, 80))
		g.add_child(inst)                 # in metres, not in the units of the world
		if gull: gulls = inst
		else: flies = inst
