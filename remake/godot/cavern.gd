extends RefCounted
# The great cave round the rooms of a shrine (2026-12-25; files: tools/cavern.py): rock lifted by the graphics chip from a picture of heights as in landscape.gd, a lake that glows from below, falls, dripstones, mushrooms that shine, vines, shafts of
# light, mist over the water, drops.  The floor of the room, every way and everything that plays stay as they are; the walls of boulders give way to the cave (dungeon.gd).   Test aid LANDSTALKER_GODOT_CAVE=0 = the rooms as before.
const Flow := preload("res://flow.gd")
var info: Dictionary
var heights: Image
var g: Node
var root: Node3D
var mats: Array = []                   # must know where he and the lens are
var bowls: Array = []                 # [node, place]: they sink with their rock
var streams: Array = []               # [node, fall]
var near_him: OmniLight3D

static func file_of(room: int, assets: String) -> String: return assets.path_join("cavern/dun%d.json" % room)
static func covers(room: int, assets: String) -> bool: return OS.get_environment("LANDSTALKER_GODOT_CAVE") != "0" and FileAccess.file_exists(file_of(room, assets))

const COMMON := """
uniform sampler2D crag : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D crag_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D soft_noise : filter_linear_mipmap, repeat_enable;
uniform vec3 him;        // units of the room, y up
uniform vec3 lens;
uniform float lake;
uniform float mossy = 1.0;
float web(vec2 q) {      // the net of light the water throws on the rock
	vec2 a = q / 46.0 + vec2(TIME * 0.05, TIME * 0.035);
	vec2 b = q / 38.0 - vec2(TIME * 0.045, TIME * 0.06);
	float n = abs(texture(soft_noise, a).r - 0.5) + abs(texture(soft_noise, b + 0.3).r - 0.5);
	return pow(clamp(1.0 - n * 5.0, 0.0, 1.0), 2.0);
}
vec3 rock_at(vec3 p, vec3 n, out vec3 bump, out float wet) {
	vec3 k = pow(abs(n), vec3(4.0));
	k /= k.x + k.y + k.z;
	float s = 118.0;
	vec2 f = vec2(1.0, -1.0);
	vec3 c = texture(crag, p.zy * f / s).rgb * k.x + texture(crag, p.xy * f / s).rgb * k.z + texture(crag, p.xz / s).rgb * k.y;
	bump = texture(crag_n, p.zy * f / s).xyz * k.x + texture(crag_n, p.xy * f / s).xyz * k.z + texture(crag_n, p.xz / s).xyz * k.y;
	vec3 wide = texture(crag, p.zy * f / 370.0 + 0.31).rgb * k.x + texture(crag, p.xy * f / 370.0 + 0.17).rgb * k.z + c * k.y;      // no pattern of equal stones on the great walls
	c = mix(c, wide, 0.55);
	bump = mix(bump, vec3(0.5, 0.5, 1.0), 0.25);
	float grey = dot(c, vec3(0.33, 0.45, 0.22));
	float side = p.x + p.z;
	float runs = textureLod(soft_noise, vec2(side / 210.0, p.y / 1700.0), 0.0).r;
	float layer = textureLod(soft_noise, vec2(side / 1500.0, p.y / 190.0), 0.0).r;
	c = mix(c, vec3(grey) * vec3(0.92, 1.06, 1.10), 0.45);
	c *= mix(0.70, 1.25, smoothstep(0.36, 0.64, layer)) * mix(0.72, 1.10, smoothstep(0.34, 0.60, runs));
	float moss = smoothstep(0.42, 0.62, textureLod(soft_noise, p.xz / 330.0 + p.y / 900.0, 0.0).r + (n.y - 0.72) * 0.55) * smoothstep(lake + 6.0, lake + 26.0, p.y) * smoothstep(190.0, 80.0, p.y) * mossy;
	c = mix(c, vec3(0.085, 0.165, 0.050) * (0.6 + 1.5 * grey), moss * 0.70);
	wet = smoothstep(0.52, 0.36, runs) * (1.0 - moss);
	c *= mix(1.0, 0.62, smoothstep(lake + 10.0, lake + 1.0, p.y));       // dark where the water stands
	return c;
}
vec3 shine(vec3 p, vec3 n, vec3 c) {      // what comes up from the lake
	float low = smoothstep(120.0, 0.0, p.y - lake);
	vec3 teal = vec3(0.05, 0.62, 0.66);
	return teal * c * low * low * (0.55 + 0.45 * max(0.0, -n.y + 0.6)) * 1.5 + teal * web(p.xz + p.y * 0.8) * low * low * 0.16;
}
float hush(float y) { return mix(1.0, 0.10, smoothstep(120.0, 270.0, y)); }      // up there it is dark
float low_way(vec2 q) {     // how high rock may stand here without hiding him: it sinks softly along the line from the lens to him (limit() below = the same for the bowls of fire)
	vec2 way = him.xz - lens.xz;
	float t = clamp(dot(q - lens.xz, way) / max(dot(way, way), 0.01), 0.0, 1.0);
	float line = max(him.y - 32.0, mix(lens.y, him.y, t) - 52.0);
	float off = smoothstep(80.0, 190.0, distance(q, lens.xz + way * t));
	return line + 420.0 * off * off;
}
"""
const ROCK := """
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
uniform sampler2D high : filter_linear, repeat_disable;
uniform vec2 zero;
uniform vec2 span;
uniform vec3 origin;     // units of the world's zero in the room
COMMON
varying vec3 p;
float height(vec2 q) {
	vec2 h = textureLod(high, (q - zero) / span, 0.0).rg;      // r = the rock, g = what carries the room never sinks lower
	return max(min(h.r, low_way(q)), h.g);
}
void vertex() {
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
	vec3 m = normalize(n + (t * bump.x + cross(n, t) * bump.y) * 0.9);
	NORMAL = normalize((VIEW_MATRIX * vec4(m, 0.0)).xyz);
	float dark = hush(p.y) * smoothstep(-130.0, -45.0, p.y);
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
	vec3 foot = MODEL_MATRIX[3].xyz * 16.0 + vec3(origin.x, -origin.y, origin.z);
	float tall = length(MODEL_MATRIX[1].xyz) * 16.0;
	if (MODEL_MATRIX[1].y > 0.0) {      // what stands on the rock sinks with it and shrinks away
		float low = low_way(foot.xz);
		VERTEX *= clamp((low - foot.y) / tall, 0.0, 1.0);
	} else { VERTEX *= clamp((low_way(foot.xz) - foot.y + tall) / tall, 0.0, 1.0); }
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
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(n + (t * bump.x + cross(n, t) * bump.y) * 0.7), 0.0)).xyz);
	ALBEDO = c * hush(p.y * 0.8);
	EMISSION = shine(p, n, c);
	ROUGHNESS = 0.45;
	SPECULAR = 0.5;
}
"""
const CAPS := """
shader_type spatial;
render_mode cull_disabled, diffuse_burley;
uniform vec3 origin;
COMMON
varying vec3 p;
varying vec3 tint;
varying float top;
void vertex() {
	vec3 foot = MODEL_MATRIX[3].xyz * 16.0 + vec3(origin.x, -origin.y, origin.z);
	float sink = MODEL_MATRIX[1].y > 0.0 ? min(0.0, low_way(foot.xz) - foot.y) : 0.0;      // what stands on the rock sinks with it
	VERTEX.y += sink / 16.0 / length(MODEL_MATRIX[1].xyz);
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz * 16.0;
	p = vec3(w.x + origin.x, w.y - origin.y, w.z + origin.z);
	vec3 at = MODEL_MATRIX[3].xyz;
	float a = fract(sin(dot(floor(at.xz * 7.0), vec2(12.9898, 78.233))) * 43758.5453);
	tint = a < 0.62 ? vec3(0.04, 0.72, 0.62) : a < 0.86 ? vec3(0.10, 0.36, 0.95) : vec3(0.58, 0.20, 0.95);
	tint *= 0.75 + 0.25 * sin(TIME * (0.5 + a) + a * 30.0);
	top = COLOR.r;
}
void fragment() {
	ALBEDO = mix(vec3(0.55, 0.60, 0.52), tint * 0.6 + 0.15, top);
	EMISSION = tint * mix(0.06, 0.85, top);
	ROUGHNESS = 0.6;
	BACKLIGHT = tint * 0.3;
}
"""
const VINE := """
shader_type spatial;
render_mode cull_disabled, diffuse_burley;
uniform vec3 origin;
COMMON
varying vec3 p;
varying float down;
varying float sway;
void vertex() {
	vec3 foot = MODEL_MATRIX[3].xyz * 16.0 + vec3(origin.x, -origin.y, origin.z);
	VERTEX *= clamp(1.0 - (foot.y - low_way(foot.xz)) / 30.0, 0.0, 1.0);
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz * 16.0;
	p = vec3(w.x + origin.x, w.y - origin.y, w.z + origin.z);
	vec3 at = MODEL_MATRIX[3].xyz;
	down = UV.y;
	sway = fract(at.x * 3.7 + at.z * 1.9);
	VERTEX.x += sin(TIME * 0.9 + sway * 20.0 + UV.y * 3.0) * 0.10 * UV.y;
	VERTEX.z += cos(TIME * 0.7 + sway * 14.0 + UV.y * 2.0) * 0.06 * UV.y;
}
void fragment() {
	ALBEDO = mix(vec3(0.050, 0.13, 0.035), vec3(0.14, 0.30, 0.07), COLOR.r) * mix(0.55, 1.0, down) * (0.8 + 0.4 * sway);
	ROUGHNESS = 0.8;
	BACKLIGHT = vec3(0.05, 0.10, 0.02);
}
"""
const SHAFT := """
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;
uniform sampler2D soft_noise : filter_linear_mipmap, repeat_enable;
uniform float strong = 0.2;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;
void fragment() {
	float edge = pow(abs(dot(normalize(NORMAL), normalize(VIEW))), 1.8);
	float dust = texture(soft_noise, vec2(UV.x * 2.0 + TIME * 0.006, UV.y * 0.35 - TIME * 0.012)).r;
	float rays = texture(soft_noise, vec2(UV.x * 5.0 + TIME * 0.004, 0.37)).r;
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depth_tex, SCREEN_UV).r, 1.0);
	float soft = clamp((VERTEX.z - v.z / v.w) * 0.6, 0.0, 1.0);
	ALBEDO = vec3(0.66, 0.90, 0.95) * edge * soft * (0.45 + 0.9 * dust) * (0.35 + 1.1 * smoothstep(0.35, 0.65, rays)) * strong * smoothstep(1.0, 0.72, UV.y) * smoothstep(0.0, 0.18, UV.y) * smoothstep(3.0, 20.0, -VERTEX.z);
}
"""
const MIST := """
shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled;
uniform sampler2D soft_noise : filter_linear_mipmap, repeat_enable;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;
uniform float way = 1.0;
uniform float thick = 0.3;
varying vec3 at;
void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float a = texture(soft_noise, at.xz / 26.0 + vec2(TIME * 0.006, TIME * 0.004) * way).r;
	float b = texture(soft_noise, at.xz / 11.0 - vec2(TIME * 0.011, -TIME * 0.007) * way).r;
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depth_tex, SCREEN_UV).r, 1.0);
	float soft = clamp((VERTEX.z - v.z / v.w) * 1.1, 0.0, 1.0);
	ALBEDO = vec3(0.16, 0.40, 0.43);
	ALPHA = smoothstep(0.42, 0.72, a * 0.62 + b * 0.38) * thick * soft;
}
"""

const ROOF := """
shader_type spatial;
render_mode unshaded, cull_front, depth_draw_never, shadows_disabled, fog_disabled;
uniform sampler2D soft_noise : filter_linear_mipmap, repeat_enable;
varying vec3 d;
void vertex() { d = normalize(VERTEX); }
void fragment() {      // the far rock of the cave, only just to be seen: folds that hang down, darker the higher
	vec3 n = normalize(d);
	float a = atan(n.x, n.z) / 6.2831853;
	float fold = texture(soft_noise, vec2(a * 5.0, n.y * 0.5)).r;
	float fine = texture(soft_noise, vec2(a * 17.0, n.y * 2.2 + 0.4)).r;
	float rock = smoothstep(0.30, 0.72, fold * 0.65 + fine * 0.35);
	ALBEDO = vec3(0.020, 0.105, 0.125) * mix(0.30, 1.0, rock) * mix(1.0, 0.16, smoothstep(0.0, 0.62, n.y));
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
func _tex(file: String, linear := false) -> Texture2D:
	if not pictures.has(file):
		var img := Image.load_from_file(g.assets_base.path_join(file))
		if img == null: return null
		img.generate_mipmaps(linear)
		pictures[file] = ImageTexture.create_from_image(img)
	return pictures[file]

static var programs := {}
func _paint(code: String) -> ShaderMaterial:
	if not programs.has(code):
		programs[code] = Shader.new()
		programs[code].code = code.replace("COMMON", COMMON)
	var m := ShaderMaterial.new()
	m.shader = programs[code]
	for q in [["crag", _tex("cave_kit/cave_crag.png")], ["crag_n", _tex("cave_kit/cave_crag_n.png", true)], ["soft_noise", _noise()], ["lake", info.lake], ["origin", Vector3(g.ORIGIN.x, g.FLOOR, g.ORIGIN.y)]]: m.set_shader_parameter(q[0], q[1])
	if code.contains("COMMON"): mats.append(m)
	return m

func build(owner_: Node) -> void:
	g = owner_
	info = JSON.parse_string(FileAccess.get_file_as_string(file_of(g.number, g.assets_base)))
	heights = Image.create_from_data(int(info.w), int(info.h), false, Image.FORMAT_RGH, FileAccess.get_file_as_bytes(file_of(g.number, g.assets_base).replace(".json", ".bin")))
	root = Node3D.new()
	g.world.add_child(root)
	_rock()
	_lake()
	for q in info.falls: _fall(q)
	_stones()
	_mushrooms()
	_vines()
	for q in info.shafts: _shaft(q)
	_mist()
	_roof()
	_air()
	var warm := OmniLight3D.new()       # a little light goes with him, so he stands out from the cold stone
	warm.light_color = Color(1.0, 0.84, 0.62)
	warm.light_energy = 1.5
	warm.omni_range = 5.6
	warm.light_specular = 0.1
	warm.position = Vector3(0, 34, 0)
	near_him = warm
	g.world.add_child(warm)
	for p in info.posts:
		var n: Node3D = g._model(g.assets_base, {"file": "lamps/Fire_Cup.glb"})
		if n == null: continue
		root.add_child(n)
		n.position = g._at(p[0], p[1], p[2])
		bowls.append([n, p])
		for l in n.find_children("*", "OmniLight3D", true, false): l.omni_range += 3.5
		for l in n.get_children(): if "strong" in l: l.strong *= 2.1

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
	for q in [["high", ImageTexture.create_from_image(heights)], ["zero", Vector2(info.x, info.y)], ["span", Vector2(info.w, info.h) * info.res]]: mat.set_shader_parameter(q[0], q[1])
	var fine := _grid(64, 256.0)
	var rough := _grid(32, 256.0)
	var mid := Rect2(info.box[0], info.box[1], info.box[2] - info.box[0], info.box[3] - info.box[1]).grow(170.0)
	for y in range(0, int(info.h), 64):
		for x in range(0, int(info.w), 64):
			var low := 1e9
			var top := -1e9
			for j in range(0, 65, 8):
				for i in range(0, 65, 8):
					var h := heights.get_pixel(mini(x + i, int(info.w) - 1), mini(y + j, int(info.h) - 1)).r
					low = minf(low, h)
					top = maxf(top, h)
			var at := Vector2(info.x + x * info.res, info.y + y * info.res)
			var m := MeshInstance3D.new()
			m.mesh = fine if mid.intersects(Rect2(at, Vector2(256, 256))) else rough
			m.material_override = mat
			m.position = Vector3(at.x - g.ORIGIN.x, 0, at.y - g.ORIGIN.y)
			m.custom_aabb = AABB(Vector3(0, low - 70.0 + g.FLOOR, 0), Vector3(256, top - low + 110.0, 256))
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			root.add_child(m)

func _lake() -> void:                  # the shader of the harbour (flow.gd); no water where a pit of the room goes down
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rows: Array = info.water
	for y in rows.size():
		var x := 0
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
	for c in [["deep_c", Color(0.015, 0.20, 0.27)], ["mid_c", Color(0.035, 0.40, 0.45)], ["swell_c", Color(0.07, 0.52, 0.55)], ["glint_c", Color(0.55, 1.0, 0.95)], ["calm", 0.22]]: w.set_shader_parameter(c[0], c[1])
	n.material_override = w
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(n)

func _fall(q: Dictionary) -> void:
	var n: Node3D = g._model(g.assets_base, {"file": "cave_kit/Cave_Fall_High.glb"})
	if n == null: return
	root.add_child(n)
	n.position = g._at(q.x, q.y, info.lake)
	n.rotation_degrees.y = q.yaw
	n.scale = Vector3(q.size, (q.top - info.lake) / 338.0, q.size)
	streams.append([n, q])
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
	_many(st.commit(), spots, _paint(CAPS))
	var near: Array = info.glow.duplicate()
	near.sort_custom(func(a, b): return Vector2(a[0], a[1]).distance_to(mid) < Vector2(b[0], b[1]).distance_to(mid))
	var lit := []
	for q in near:                       # some of them light what stands round them
		if lit.size() >= 9: break
		if lit.any(func(p): return Vector2(p[0], p[1]).distance_to(Vector2(q[0], q[1])) < 95.0): continue
		lit.append(q)
		var l := OmniLight3D.new()
		l.light_color = Color(0.20, 0.90, 0.85)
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
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.position = g._at(q[0], q[1], 0)
	root.add_child(n)
	var l := SpotLight3D.new()
	l.light_color = Color(0.74, 0.94, 1.0)
	l.light_energy = 6.0 * float(q[2])
	l.spot_range = 26.0
	l.spot_angle = 11.0
	l.spot_angle_attenuation = 0.7
	l.spot_attenuation = 0.35
	root.add_child(l)
	l.position = n.position + top
	l.look_at_from_position(l.global_position, root.to_global(n.position), Vector3.RIGHT)

func _mist() -> void:
	for k in 2:
		var p := PlaneMesh.new()
		p.size = Vector2(info.w, info.h) * info.res
		var n := MeshInstance3D.new()
		n.mesh = p
		var m := _paint(MIST)
		m.set_shader_parameter("way", 1.0 if k == 0 else -0.7)
		m.set_shader_parameter("thick", [0.34, 0.20][k])
		n.material_override = m
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.position = Vector3(info.x + info.w * info.res / 2.0 - g.ORIGIN.x, info.lake + g.FLOOR + [5.0, 12.0][k], info.y + info.h * info.res / 2.0 - g.ORIGIN.y)
		root.add_child(n)

func _roof() -> void:
	var b := SphereMesh.new()
	b.radius = 1500.0
	b.height = 3000.0
	b.radial_segments = 32
	b.rings = 16
	var n := MeshInstance3D.new()
	n.mesh = b
	n.material_override = _paint(ROOF)
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.position = g._at((info.box[0] + info.box[2]) / 2.0, (info.box[1] + info.box[3]) / 2.0, 0.0)
	root.add_child(n)

func _air() -> void:                     # small lights that drift, drops from the roof
	var wide := Vector3((info.box[2] - info.box[0]) / 2.0 + 90.0, 60.0, (info.box[3] - info.box[1]) / 2.0 + 90.0) / 16.0
	var mid: Vector3 = g._at((info.box[0] + info.box[2]) / 2.0, (info.box[1] + info.box[3]) / 2.0, 60.0) / 16.0
	for drops in [false, true]:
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
		q.size = Vector2(0.018, 0.30) if drops else Vector2(0.055, 0.055)
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y if drops else BaseMaterial3D.BILLBOARD_ENABLED
		m.albedo_color = Color(0.55, 0.85, 0.95, 0.55) if drops else Color(0.55, 1.0, 0.85, 0.9)
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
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

func follow() -> void:                   # every picture
	if g.hero == null or g.cam == null: return
	var h: Vector3 = g.hero.position
	var c: Vector3 = g.cam.position * 16.0
	near_him.position = h + Vector3(6, 40, 14)
	var him := Vector3(h.x + g.ORIGIN.x, h.y - g.FLOOR + 18.0, h.z + g.ORIGIN.y)
	var lens := Vector3(c.x + g.ORIGIN.x, c.y - g.FLOOR, c.z + g.ORIGIN.y)
	for m in mats:
		m.set_shader_parameter("him", him)
		m.set_shader_parameter("lens", lens)
	for b in bowls: b[0].position = g._at(b[1][0], b[1][1], minf(b[1][2], _limit(Vector2(b[1][0], b[1][1]), him, lens)))
	for f in streams:
		var tall: float = minf(f[1].top, _limit(Vector2(f[1].x, f[1].y), him, lens)) - info.lake
		f[0].visible = tall > 14.0
		f[0].scale.y = maxf(tall, 1.0) / 338.0

func _limit(q: Vector2, him: Vector3, lens: Vector3) -> float:      # = low_way of the shader
	var from := Vector2(lens.x, lens.z)
	var way := Vector2(him.x, him.z) - from
	var t := clampf((q - from).dot(way) / maxf(way.length_squared(), 0.01), 0.0, 1.0)
	var off := smoothstep(80.0, 190.0, q.distance_to(from + way * t))
	return maxf(him.y - 32.0, lerpf(lens.y, him.y, t) - 52.0) + 420.0 * off * off

func settings(on: bool) -> void:       # as outdoors (route.gd _lighter): smooth edges for half the price
	var v := g.get_viewport()
	v.msaa_3d = Viewport.MSAA_DISABLED if on else ProjectSettings.get_setting("rendering/anti_aliasing/quality/msaa_3d")
	v.screen_space_aa = Viewport.SCREEN_SPACE_AA_SMAA if on else ProjectSettings.get_setting("rendering/anti_aliasing/quality/screen_space_aa")

static func light(env: Environment, sun: DirectionalLight3D) -> void:      # instead of the light of dungeon.gd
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
