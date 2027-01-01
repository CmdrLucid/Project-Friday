extends RefCounted
# The landscape round the outdoor rooms (2026-12-25; files: tools/landscape.py): one picture of heights, one of paint.  Flat grids of four finenesses lie over the land in tiles; the graphics chip lifts their points to the heights, so hills cost
# almost no work for the processor, and what is far away is coarse.  A plant has ONE form for all distances (user 2026-12-25: no low poly pines far away, nothing that pops up): all of them stand there from the start, in groups, so that only what is in the picture costs anything.  All rooms of a landscape lie in it; `room` = the one he is in, its zero is the zero of the world.
const TILE := 256.0                    # units a tile
const FINE := [[64, 1, 0.0, 30.0], [32, 1, 30.0, 62.0], [32, 2, 62.0, 130.0], [32, 4, 130.0, 0.0]]      # points a side, tiles a side, seen from .. to (metres = cells).  Every place is covered by exactly one of them: a big piece breaks into four smaller ones when he comes near (_choose)
const SKIRT := 90.0                    # closes the seams between fine and coarse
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
uniform sampler2D level : filter_linear, repeat_disable;      // height of the water: the original has another one in every region, so it changes slowly over the island
uniform vec4 level_box;      // corner and size on the map
float sea_at(vec2 q) { return textureLod(level, (q - level_box.xy) / level_box.zw, 0.0).r; }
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
uniform vec3 origin;
uniform vec3 hero;       // his place in units of the room
uniform vec2 trail;      // where he was a moment ago: a soft spring runs after him.  From there to him = the way his legs just brushed through the grass, how fast and in which direction; nothing of it is left when he stands
uniform vec2 middle;     // of the patch
uniform vec3 eye;        // the lens
uniform float space;     // units between two tufts
uniform float reach_in;  // the patch begins / ends here (units from him)
uniform float reach;
uniform float tall;
uniform bool flower;
AIRMEADOW
//TILTH_IN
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
	float sea = sea_at(q);
	float gx = height(q + vec2(4.0, 0.0)) - height(q - vec2(4.0, 0.0));
	float gz = height(q + vec2(0.0, 4.0)) - height(q - vec2(0.0, 4.0));
	float grow = smoothstep(0.42, 0.20, k.r) * smoothstep(0.35, 0.10, k.g) * smoothstep(0.62, 0.42, length(vec2(gx, gz)) / 8.0) * step(sea + 6.0, h) * (1.0 - k.b);
	float lush = textureLod(soft_noise, q / 420.0, 0.0).r;       // high and low meadow in patches
	float d = distance(q, middle);
	grow *= smoothstep(reach, reach * 0.80, d) * smoothstep(reach_in * 0.86, reach_in, d + 0.001);
	grow *= smoothstep(26.0, 60.0, distance(vec3(q.x, h - lift, q.y), eye));      // no blade right before the lens
	float kind = textureLod(soft_noise, q / 260.0 + 0.37, 0.0).r;
	if (flower) { grow *= smoothstep(0.52, 0.60, kind) * step(0.35, c) * (1.0 - k.a * 0.6) * step(k.b, 0.3); }
	else { grow *= mix(1.0, 0.55, k.a); }
	float clump = textureLod(soft_noise, q / 74.0, 0.0).r;      // tufts stand together, between them it is short
	float size = grow * mix(0.62, 1.25, smoothstep(0.35, 0.65, lush)) * mix(0.55, 1.30, smoothstep(0.36, 0.62, clump)) * (0.75 + 0.50 * c);
	if (flower) { size = grow * (0.8 + 0.5 * c); }
	//TILTH_SIZE
	if (size < 0.12) { VERTEX = vec3(0.0, -99999.0, 0.0) ; }
	else {
		float turn = a * 6.2832;
		vec3 v = VERTEX;
		v.xz = mat2(vec2(cos(turn), sin(turn)), vec2(-sin(turn), cos(turn))) * v.xz;
		up = UV.y;
		v *= vec3(mix(1.0, size, 0.5), size * tall, mix(1.0, size, 0.5));
		float w = gust(q);
		vec2 bend = vec2(0.85, 0.35) * (w * 1.7 - 0.45 + 0.13 * sin(TIME * 2.9 + a * 6.0 + q.x * 0.08)) * tall * size * 0.75 * up * up;
		// brushed by his legs: only what stands right beside the way he just went leans a little with him and to its side, and swings back when the spring has caught up (no ring round him, user 2026-12-25)
		vec2 along = hero.xz - trail;
		float went = length(along);
		if (went > 0.4) {
			vec2 dir = along / went;
			vec2 to = q - trail;
			float t = clamp(dot(to, dir), 0.0, went);
			float beside = dot(to - dir * t, vec2(-dir.y, dir.x));
			float near = smoothstep(9.5, 2.5, length(to - dir * t)) * smoothstep(0.0, 9.0, went) * smoothstep(16.0, 8.0, abs(h - lift - hero.y));
			bend += (dir * 0.55 + vec2(-dir.y, dir.x) * clamp(beside / 5.0, -1.0, 1.0) * 0.45) * near * min(v.y, 6.0) * 0.62 * up;
			v.y *= 1.0 - near * 0.12 * up;
		}
		v.xz += bend;
		VERTEX = v + vec3(q.x - MODEL_MATRIX[3].x * 16.0 - origin.x, h - lift + origin.y - MODEL_MATRIX[3].y * 16.0 - 0.4, q.y - MODEL_MATRIX[3].z * 16.0 - origin.z);
		NORMAL = normalize(vec3(-gx, 13.0, -gz) + vec3(v.x, 0.0, v.z) * 0.25);
		vec3 m = meadow_at(q, k.a);
		//TILTH_BLADE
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
uniform vec3 eye;
uniform float until;      // metres: so far away it has shrunk to nothing (0 = never): every single one by its own distance, no group that comes or goes at once
uniform float vary = 1.0; // how different their colours are
uniform float deep = 0.0; // how much darker it is below its crown
uniform float high = 36.0;
AIRMEADOW
varying float shade;
varying vec3 hue;
void vertex() {
	vec3 root = MODEL_MATRIX[3].xyz * 16.0;
	vec2 q = root.xz + origin.xz;
	float w = gust(q);
	float y = max(0.0, (MODEL_MATRIX * vec4(VERTEX, 1.0)).y * 16.0 - root.y);
	vec3 push = vec3(0.8, 0.0, 0.35) * (w * 2.0 - 0.5 + 0.35 * sin(TIME * 1.7 + q.x * 0.05 + q.y * 0.03)) * pow(y / 50.0, 1.6) * 2.3;
	VERTEX += transpose(mat3(MODEL_MATRIX)) * (push / 16.0) / dot(MODEL_MATRIX[0].xyz, MODEL_MATRIX[0].xyz);      // (all three sides are scaled alike)
	shade = cloud(q);
	float a = fract(sin(dot(floor(q), vec2(12.9898, 78.233))) * 43758.5453);
	shade *= 1.0 - deep * smoothstep(0.9, 0.3, VERTEX.y / high);
	hue = mix(vec3(1.0), mix(vec3(0.84, 0.96, 0.92), vec3(1.16, 1.06, 0.80), a), vary);
	if (until > 0.0) { VERTEX *= smoothstep(until, until * 0.72, distance(q, eye.xz) / 16.0); }
}
void fragment() {      // a fir stays whole, also right before the lens and in the Greenmaze (user 2026-12-29: 'diesen Effekt, wo die Tannen verschwinden, wenn Nigel nah dran ist, bitte weg'; before, it dissolved and opened a window round him)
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
	vec3 v = VERTEX * size * (gull ? smoothstep(6.0, 14.0, distance((MODEL_MATRIX * vec4(at, 1.0)).xyz, CAMERA_POSITION_WORLD)) : 1.0);      // none right before the lens
	VERTEX = at + go * v.z + side * v.x * cos(beat) + vec3(0.0, abs(v.x) * sin(beat) + v.y, 0.0);
	tint = gull ? mix(vec3(0.96), vec3(0.45, 0.48, 0.55), smoothstep(0.6, 1.0, abs(UV.x))) : a < 0.4 ? vec3(0.98, 0.86, 0.25) : a < 0.7 ? vec3(0.95, 0.95, 0.98) : vec3(0.35, 0.55, 0.95);
	if (!gull) { tint *= mix(1.0, 0.62, smoothstep(0.5, 0.8, UV.x)); }
}
void fragment() { ALBEDO = tint * 0.92; }
"""

# A wall between the lens and him (the city wall south of the castle, the towers of the gates) opens softly round the line of sight
const WINDOW := """
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D relief : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 tone : source_color = vec4(1.0);
uniform float rough = 0.9;
uniform float bumps = 0.0;
uniform vec3 him;        // metres of the world
uniform vec3 lens;
uniform float window = 1.0;    // 0 = no wall stands between the lens and him (_wall_before)
uniform float shut = 0.0;      // he and the lens stand before the front: nothing opens
varying vec3 at;
void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 way = him - lens;
	float t = dot(at - lens, way) / max(dot(way, way), 0.01);
	float off = distance(at, lens + way * t);
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float hides = abs(n.y) > 0.5 ? 1.0 : smoothstep(0.25, -0.15, dot(him.xz - at.xz, n.xz));      // the wall he stands BEFORE stays whole (user 2026-12-27)
	float open = max(smoothstep(4.6, 2.6, off) * smoothstep(0.97, 0.90, t) * (1.0 - shut) * window * hides, smoothstep(5.0, 2.0, distance(at, lens)));      // and nothing of it right before the lens
	float dots = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
	if (open > dots) { discard; }
	ALBEDO = texture(skin, UV).rgb * tone.rgb;
	if (bumps > 0.0) { NORMAL_MAP = texture(relief, UV).rgb; NORMAL_MAP_DEPTH = bumps; }
	ROUGHNESS = rough;
	SPECULAR = 0.3;
}
"""
static var windows := {}               # material -> its copy with the window
static var window_code: Shader
const FRONT := 306.0                   # units: where the front of the castle ends towards the garden (31)
const WALLS := ["City_", "Wall_Tower", "Guard_", "North_Tower", "Castle_Front", "Castle_Court", "Maze_Tunnel"]      # high walls only: a house with a hole shows that nothing is in it (user 2026-12-25)
func windowed(old: Material) -> Material:
	if not old is BaseMaterial3D or old.albedo_texture == null or old.emission_enabled or old.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED: return old
	if not windows.has(old):
		if window_code == null:
			window_code = Shader.new()
			window_code.code = WINDOW
		var w := ShaderMaterial.new()
		w.shader = window_code
		w.set_shader_parameter("skin", old.albedo_texture)
		w.set_shader_parameter("tone", old.albedo_color)
		w.set_shader_parameter("rough", old.roughness)
		if old.normal_enabled and old.normal_texture != null:
			w.set_shader_parameter("relief", old.normal_texture)
			w.set_shader_parameter("bumps", old.normal_scale)
		windows[old] = w
	return windows[old]
var wall_open := 0.0
var wall_seen := false
static var wall_boxes := {}            # MeshInstance3D or MultiMeshInstance3D -> true
func _wall_before() -> bool:           # does a wall stand between the lens and him?  Head, middle and feet are looked at
	var lens: Vector3 = g.cam.global_position
	for m in wall_boxes.keys():
		if not is_instance_valid(m):
			wall_boxes.erase(m)
			continue
		if not m.is_inside_tree(): continue
		var places := [m.global_transform]
		var box: AABB = m.mesh.get_aabb() if m is MeshInstance3D else m.multimesh.mesh.get_aabb()
		if m is MultiMeshInstance3D: places = range(m.multimesh.instance_count).map(func(i): return m.global_transform * m.multimesh.get_instance_transform(i))
		for p: Transform3D in places:
			if (p * box.get_center()).distance_to(g.hero.global_position) > 45.0: continue
			var back := p.affine_inverse()
			for up in [0.2, 1.0, 1.8]:
				if box.intersects_segment(back * lens, back * (g.hero.global_position + Vector3(0, up, 0))) != null: return true
	return false
func open_walls(n: Node3D) -> void:
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		wall_boxes[m] = true
		for i in m.mesh.get_surface_count(): m.set_surface_override_material(i, windowed(m.get_active_material(i)))

const SHADER := """
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
uniform sampler2D high : filter_linear, repeat_disable;
uniform sampler2D paint : filter_linear, repeat_disable;
uniform sampler2D grass : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D pave : source_color, filter_linear_mipmap_anisotropic, repeat_enable;      // paint: way and bare rock together = paving (castle, north gate)
uniform sampler2D dirt : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D sand : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec2 zero;       // map units of the corner of the picture, seen from the room's zero
uniform vec2 span;       // units
uniform float lift;      // height of the room's zero in the world
uniform vec3 origin;     // units of the world's zero in the room (ORIGIN.x, FLOOR, ORIGIN.y)
AIRMEADOW
//TILTH_IN
uniform vec3 hero;       // his place on the map: the pieces of ground are chosen by the distance from him (_choose)
uniform sampler2D steps : filter_nearest, repeat_disable;
varying float tread;
varying vec3 p;          // place in units, x east, y up (world height), z south
float height(vec2 q) { return textureLod(high, (q - zero) / span, 0.0).r; }
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX.x, 0.0, VERTEX.z, 1.0)).xyz * 16.0;
	vec2 q = w.xz + origin.xz;
	float h = height(q);
	// before a piece is changed for one with half as many points its own points have moved onto the lines of the coarse net: nobody sees the change
	float m = UV.y > 0.0 ? smoothstep(UV.y * 0.62, UV.y - 8.0, distance(q, hero.xz) / 16.0) : 0.0;
	if (m > 0.0) {
		vec2 odd = mod(round(VERTEX.xz / UV.x), 2.0);
		if (odd.x + odd.y > 0.5) {
			vec2 o = (odd.x * odd.y > 0.5 ? vec2(1.0, -1.0) : odd) * UV.x;
			h = mix(h, 0.5 * (height(q + o) + height(q - o)), m);
		}
	}
	// Keep the samples of the flat top, but move the inner rows closer to
	// the riser. Grid lines on cell boundaries stay in place. Fade with LOD.
	tread = 0.0;
	if (UV.x < 5.0 && m < 1.0) {
		tread = textureLod(steps, (q - zero) / span, 0.0).r * (1.0 - m);
		vec2 local = mod(round(q / 4.0), 4.0);
		vec2 shift = (local - 2.0) * mod(local, 2.0) * 2.5 * tread;
		q += shift;
		VERTEX.xz += shift;
	}
	h -= VERTEX.y;                       // VERTEX.y = the skirt under the edge, closes the seams between coarse and fine
	p = vec3(q.x, h, q.y);
	VERTEX.y = h - lift + origin.y - MODEL_MATRIX[3].y * 16.0;
}
float soft(vec2 q) { return texture(grass, q).g; }
void fragment() {
	float far = length(VERTEX);
	float e = mix(3.0, 14.0, smoothstep(20.0, 160.0, far));
	vec2 q = p.xz;
	float sea = sea_at(q);
	float gx = height(q + vec2(e, 0.0)) - height(q - vec2(e, 0.0));
	float gz = height(q + vec2(0.0, e)) - height(q - vec2(0.0, e));
	vec3 n = normalize(vec3(-gx, 2.0 * e, -gz));
	vec3 dx = dFdx(p);
	vec3 dy = dFdy(p);
	vec3 face = cross(dx, dy);
	if (tread > 0.0 && abs(face.y) > 0.000001) {
		face = normalize(face * sign(face.y));
		n = normalize(mix(n, face, 0.86 * tread));
	}
	if (tread > 0.0) n = normalize(mix(n, vec3(0.0, 1.0, 0.0), tread * smoothstep(0.50, 0.66, n.y)));      // the small bevel along the edge of a step belongs to its top: no stripe of pale rock that catches the light
	vec4 c = texture(paint, (q - zero) / span);
	float big = soft(q / 900.0) * 0.6 + soft(q.yx / 370.0) * 0.4;      // slow change of colour, so nothing looks tiled
	float steep = 1.0 - n.y;
	float bare = smoothstep(0.17, 0.34, steep + (big - 0.45) * 0.22 + c.b * 0.10);
	float ledge = smoothstep(0.35, 0.65, min(c.g, c.b)) * (1.0 - c.r);      // sand and stone at once = a ledge inside a wall of rock (landscape.py "ledges"): drawn bare, no strip of lawn in the cliff
	c.g *= 1.0 - ledge;
	c.b *= 1.0 - ledge;
	bare = max(bare, ledge);
	bare *= 1.0 - smoothstep(0.55, 0.95, c.r) * (1.0 - smoothstep(0.28, 0.42, steep)) * step(c.b, 0.5);      // a way that climbs stays a way, no bare rock across it (stairs of 468, 2026-12-26)
	float side = p.x + p.z;
	// every kind of ground is reckoned only where it shows (measured 2026-12-25: the ground was the dearest part of the picture); the gradients are taken outside of the branches
	vec3 col = vec3(0.0);
	vec3 meadow = vec3(0.16, 0.36, 0.08);
	if (bare < 0.99) {
		meadow = mix(textureGrad(grass, q / 128.0, dx.xz / 128.0, dy.xz / 128.0).rgb, textureGrad(grass, q.yx / 410.0, dx.zx / 410.0, dy.zx / 410.0).rgb, 0.35);
		meadow *= mix(vec3(0.80, 0.90, 0.72), vec3(1.18, 1.10, 0.86), smoothstep(0.30, 0.62, big));
		meadow = mix(meadow, meadow * vec3(0.55, 0.66, 0.50), c.a * 0.75);      // floor of the woods
		//TILTH_GROUND
		col = meadow;
		if (c.r > 0.004) {
			vec3 floor_ = c.b < 0.5 ? textureGrad(dirt, q / 128.0, dx.xz / 128.0, dy.xz / 128.0).rgb : textureGrad(pave, q / 128.0, dx.xz / 128.0, dy.xz / 128.0).rgb;
			col = mix(col, floor_, c.r * (1.0 - bare * 0.7));
			// (a pale worn lip before every drop until 2027-01-01, user: 'dieser helle Streifen am Rand des Weges sollte generell auch weg')
		}
		if (c.g > 0.004) { col = mix(col, textureGrad(sand, q / 160.0, dx.xz / 160.0, dy.xz / 160.0).rgb * mix(vec3(0.62, 0.58, 0.50), vec3(1.0), smoothstep(sea + 1.0, sea + 9.0, p.y)), c.g); }      // wet at the water's edge
	}
	if (bare > 0.01) {
		vec3 a = abs(n);
		vec3 k = pow(a, vec3(4.0));
		k /= k.x + k.y + k.z;
		k = max(k - 0.08, 0.0);      // a side that hardly counts is left out
		k /= k.x + k.y + k.z;
		float s = 150.0;
		vec2 f = vec2(1.0, -1.0);
		vec3 stone = vec3(0.0);
		vec3 rn = vec3(0.0);
		if (k.x > 0.0) {
			stone += k.x * mix(textureGrad(rock, p.zy * f / s, dx.zy * f / s, dy.zy * f / s).rgb, textureGrad(rock, p.zy * f / 610.0, dx.zy * f / 610.0, dy.zy * f / 610.0).rgb, 0.45);
			rn += k.x * textureGrad(rock_n, p.zy * f / s, dx.zy * f / s, dy.zy * f / s).xyz;
		}
		if (k.z > 0.0) {
			stone += k.z * mix(textureGrad(rock, p.xy * f / s, dx.xy * f / s, dy.xy * f / s).rgb, textureGrad(rock, p.xy * f / 610.0, dx.xy * f / 610.0, dy.xy * f / 610.0).rgb, 0.45);
			rn += k.z * textureGrad(rock_n, p.xy * f / s, dx.xy * f / s, dy.xy * f / s).xyz;
		}
		if (k.y > 0.0) {
			stone += k.y * textureGrad(rock, q / s, dx.xz / s, dy.xz / s).rgb;
			rn += k.y * textureGrad(rock_n, q / s, dx.xz / s, dy.xz / s).xyz;
		}
		float layer = textureLod(soft_noise, vec2(side / 1900.0, p.y / 210.0), 0.0).r;      // layers of the rock, lying
		float runs = textureLod(soft_noise, vec2(side / 170.0, p.y / 1500.0), 0.0).r;       // dark runs of the rain, upright
		float grey = dot(stone, vec3(0.34, 0.45, 0.21));
		stone = mix(stone, vec3(grey) * vec3(1.12, 1.0, 0.80), 0.14 + 0.26 * smoothstep(0.35, 0.65, layer));
		stone *= mix(0.72, 1.22, smoothstep(0.32, 0.66, layer)) * mix(0.80, 1.08, smoothstep(0.34, 0.60, runs));
		stone = mix(stone, stone * vec3(0.80, 0.84, 0.92) * 1.12, c.b);
		stone = mix(stone * vec3(0.50, 0.50, 0.46), stone, smoothstep(sea + 1.0, sea + 14.0, p.y));      // dark where the waves reach
		float moss = smoothstep(0.50, 0.68, textureLod(grass, vec2(side, p.y * 2.0) / 260.0, 3.0).g + (0.5 - steep) * 0.35) * smoothstep(sea + 20.0, sea + 60.0, p.y) * (1.0 - c.b);
		stone = mix(stone, meadow * vec3(0.70, 0.74, 0.58), moss * 0.7);
		col = mix(col, stone, bare);
		rn = rn * 2.0 - 1.0;
		vec3 t = normalize(cross(vec3(0.0, 0.0, 1.0), n) + vec3(0.0001));
		vec3 b = cross(n, t);
		n = normalize(n + (t * rn.x + b * rn.y) * bare * 0.9);
	}
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	ALBEDO = col * cloud(q);
	ROUGHNESS = mix(0.95, 0.80, bare);
	SPECULAR = 0.22;
}
"""

# fields (2026-12-25, only a land that brings info.tilth: a picture with the colour of the crops, A = how much; godot/kalva.gd): the lines are put in at the marks, all other lands keep their shaders as they are
const TILTH := {"//TILTH_IN": "uniform sampler2D tilth : source_color, filter_linear, repeat_disable;",
	"//TILTH_SIZE": "vec4 crop = textureLod(tilth, uv, 0.0);\n\tif (flower) { size *= smoothstep(0.35, 0.1, crop.a); } else { size = mix(size, grow * (0.95 + 0.35 * c), crop.a); }",
	"//TILTH_BLADE": "m = mix(m, crop.rgb * 0.80, crop.a);",
	"//TILTH_GROUND": "vec4 crop = textureLod(tilth, (q - zero) / span, 0.0);\n\tmeadow = mix(meadow, crop.rgb * (0.55 + 1.1 * dot(textureGrad(grass, q / 128.0, dx.xz / 128.0, dy.xz / 128.0).rgb, vec3(0.4))) * mix(0.86, 1.10, big), crop.a);"}
func _tilled(code: String) -> String:
	if info.has("tilth"):
		for k in TILTH: code = code.replace(k, TILTH[k])
	return code
static func from_dir(dir: String, name: String, room: int):      # a land that is no part of the game's map (the film)
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(dir.path_join(name + ".json")))
	var l = load("res://landscape.gd").new()
	l.info = d
	l.heights = Image.create_from_data(int(d.w), int(d.h), false, Image.FORMAT_RH, FileAccess.get_file_as_bytes(dir.path_join(name + ".bin")))
	l.off = Vector3(d.rooms[str(room)][0], d.rooms[str(room)][1], d.rooms[str(room)][2])
	l.info.paint = Image.load_from_file(dir.path_join(name + ".png"))
	if FileAccess.file_exists(dir.path_join(name + "_felder.png")): l.info.tilth = Image.load_from_file(dir.path_join(name + "_felder.png"))
	return l

static var index := {}                  # room -> file, read once
static func covers(room: int, assets: String) -> bool:
	if OS.get_environment("LANDSTALKER_GODOT_LAND") == "0": return false
	if index.is_empty():
		var dir := assets.path_join("landscape")
		if DirAccess.dir_exists_absolute(dir):
			for f in DirAccess.get_files_at(dir):
				if not f.ends_with(".json"): continue
				var d = JSON.parse_string(FileAccess.get_file_as_string(dir.path_join(f)))
				if d is Dictionary:
					for k in d.rooms: index[int(k)] = f
	return index.has(room)
static func of(room: int, assets: String):
	if not covers(room, assets): return null      # test aid: LAND=0 = the single room as before
	var dir := assets.path_join("landscape")
	if last != null and last.ready_made() and last.has(room):      # he comes from a neighbouring room, or out of one of its houses
		var r: Array = last.info.rooms[str(room)]
		last.off = Vector3(r[0], r[1], r[2])
		return last
	for f in [index[room]]:
		var d = JSON.parse_string(FileAccess.get_file_as_string(dir.path_join(f)))
		if d is Dictionary and d.rooms.has(str(room)):
			if last != null and last.ready_made() and last.root.get_parent() == null: last.drop()      # another land: the old one goes
			var l = load("res://landscape.gd").new()
			l.info = d
			var raw := FileAccess.get_file_as_bytes(dir.path_join(f.replace(".json", ".bin")))
			l.heights = Image.create_from_data(int(d.w), int(d.h), false, Image.FORMAT_RH, raw)
			l.off = Vector3(d.rooms[str(room)][0], d.rooms[str(room)][1], d.rooms[str(room)][2])
			if FileAccess.file_exists(dir.path_join(f.replace(".json", ".walk"))): l.walk = JSON.parse_string(FileAccess.get_file_as_string(dir.path_join(f.replace(".json", ".walk"))))
			l.info.paint = Image.load_from_file(dir.path_join(f.replace(".json", ".png")))
			if f == "insel.json":
				l._restore_steps()
				l._maze_paths()
				l._seat_maze_firs()
			l._bushes_on_their_cells()
			return l
	return null

# Earlier islands sometimes baked the top of a hedge into the lawn or
# placed a fir on the same square. Keep the low plant and its landing together.
func _maze_hedges() -> Dictionary:
	var rows: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://rooms/maze_hedges.json"))
	var hedges := {}
	for key in rows:
		if not info.rooms.has(key) or not walk.has(key): continue
		var r: Array = info.rooms[key]
		var base := Vector2i(r[0], r[1]) / 16
		var changes := {}
		for c in walk[key].set:
			if int(c[4]) == int(key): changes[Vector2i(c[0], c[1])] = c
		for row in rows[key]:
			var k := Vector2i(row[0], row[1])
			var centre := (base + k) * 16 + Vector2i(8, 8)
			var floor_z := float(row[2]) + float(r[2])
			hedges[base + k] = floor_z
			if absf(lies(centre.x - off.x, centre.y - off.y) + off.z - floor_z) > 6.0:
				var at := ((base + k) * 16 - Vector2i(info.x, info.y)) / 4
				heights.fill_rect(Rect2i(at, Vector2i(4, 4)), Color(floor_z, 0, 0))
			if changes.has(k) and absf(changes[k][2] - row[2] - 16.0) > 3.0:
				changes[k][2] = row[2] + 16.0
	return hedges

func _plant_cell(plant: Array) -> Vector2i:
	return Vector2i(floori(plant[0] / 16.0), floori(plant[1] / 16.0))

# Never open a gap in a planted row beside a path. Deep in the forest
# keep the island builder's thinning for the frame rate.
var maze_firs := {}
func _seat_maze_firs() -> void:
	if int(info.res) != 4: return
	var rows: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://rooms/maze_firs.json"))
	var hedges := _maze_hedges()
	for tree in info.plants.pine:
		var cell := _plant_cell(tree)
		if not hedges.has(cell): firs_[cell] = tree
	for key in rows:
		if not info.rooms.has(key): continue
		var r: Array = info.rooms[key]
		var base := Vector2i(r[0], r[1]) / 16
		for run in rows[key]:
			for x in range(int(run[1]), int(run[2]) + 1):
				var cell := base + Vector2i(x, run[0])
				if not firs_.has(cell):
					if int(run[3]) == 0: continue
					# The old island omitted trees on cells once treated as lawn.
					var added := [0, 0, 0, posmod(cell.x * 73 + cell.y * 151, 360), 1.0, 2]
					firs_[cell] = added
					info.plants.pine.append(added)
				maze_firs[cell] = true
				var tree: Array = firs_[cell]
				# At the centre the fine mesh has a vertex sampling the four
				# inner heights. The old planting pass preceded the final banks.
				var centre := cell * 16 + Vector2i(8, 8)
				var z := lies(centre.x - off.x, centre.y - off.y) + off.z
				tree[0] = centre.x
				tree[1] = centre.y
				tree[2] = z - 1.5
	# Keep one tree per protected cell without thinning any other forest.
	info.plants.pine = info.plants.pine.filter(func(tree):
		var cell := _plant_cell(tree)
		return not hedges.has(cell) and (not maze_firs.has(cell) or is_same(firs_[cell], tree)))
	var present := {}
	var shrubs := []
	for bush in info.plants.shrub:
		var cell := _plant_cell(bush)
		if maze_firs.has(cell) or present.has(cell): continue
		if hedges.has(cell):
			present[cell] = true
			if absf(bush[2] - hedges[cell]) > 6.0: bush[2] = hedges[cell] - 0.6
		shrubs.append(bush)
	for cell in hedges:
		if present.has(cell): continue
		shrubs.append([cell.x * 16 + 8, cell.y * 16 + 8, hedges[cell] - 0.6, posmod(cell.x * 73 + cell.y * 151, 360), 1.0])
	info.plants.shrub = shrubs

# Greenmaze keeps its own planting and raised banks. Fill the missing dirt
# on open path cells after loading the island, leaving sand and paving alone.
func _maze_paths() -> void:
	if int(info.res) != 4: return
	var paths: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://rooms/maze_paths.json"))
	var paint: Image = info.paint
	for key in paths:
		if not info.rooms.has(key): continue
		var r: Array = info.rooms[key]
		var base := (Vector2i(r[0], r[1]) - Vector2i(info.x, info.y)) / 4
		for row in paths[key]:
			var at := base + Vector2i(row[0], row[1]) * 4
			for y in 4:
				for x in 4:
					var c := paint.get_pixel(at.x + x, at.y + y)
					if c.b >= 0.49 or c.g >= 0.5: continue
					c.r = float(row[2])
					paint.set_pixel(at.x + x, at.y + y, c)

# World cell -> top, shared by both sides of a room join. The old island can
# have a ramp in both its height image and its walk overrides. Restore both.
var jump_steps := {}
func _restore_steps() -> void:
	if walk.is_empty() or int(info.res) != 4: return
	var steps: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://rooms/jump_steps.json"))
	for key in steps:
		if not walk.has(key) or not info.rooms.has(key): continue
		var r: Array = info.rooms[key]
		var w: Dictionary = walk[key]
		var ramps := {}
		for c in w.set:
			if int(c[3]) == 0 and int(c[4]) == int(key): ramps[Vector2i(c[0], c[1])] = true
		for row in steps[key]:
			var cell := Vector2i(row[0], row[1])
			# The surrounding ring belongs here only where the ramp spread into it.
			if row.size() > 3 and not ramps.has(cell): continue
			var i := cell.x - int(w.x)
			var j := cell.y - int(w.y)
			if j < 0 or j >= w.soft.size() or i < 0 or i >= w.soft[j].length() or w.soft[j][i] != "1": continue
			var origin := Vector2i(r[0], r[1]) + cell * 16
			var at := (origin - Vector2i(info.x, info.y)) / 4
			var top := float(r[2]) + float(row[2])
			jump_steps[origin / 16] = top
			heights.fill_rect(Rect2i(at, Vector2i(4, 4)), Color(top, 0, 0))

# A bush shuts the whole cell it stands on, but it was planted up to half a cell beside the middle: at its empty side he hung on nothing, and jumped upon it he stood in the air (630 at 45, 30; every third bush of the
# island, user 2026-12-27).  So it stands within two units of the middle of its cell.  Done when the land is read: the island need not be built anew.
const BESIDE := 2.0
# cells of the map (16 units, the whole island) on which a fir stands: nobody ever stands on one (user 2026-12-27: 'auf Tannen soll man nicht laufen koennen'), bushes he may jump on
var firs_ := {}
func fir_at(k: Vector2i) -> bool:
	if firs_.is_empty():
		for q in info.plants.get("pine", []): firs_[Vector2i(floori(q[0] / 16.0), floori(q[1] / 16.0))] = true
	return firs_.has(k)

# rooms/bushes.json: cells that are shut in the map of the original although nothing was drawn there (tools/find_unseen.py --bushes): [x, y, height of the ground] by room
static var bushes_ = null
static func more_bushes() -> Dictionary:
	if bushes_ == null: bushes_ = JSON.parse_string(FileAccess.get_file_as_string("res://rooms/bushes.json")) if FileAccess.file_exists("res://rooms/bushes.json") else {}
	return bushes_
# rooms/open_cells.json: shut in the map of the original, nothing drawn there and nothing of ours either: open (tools/find_unseen.py --bushes, user 2026-12-31: bushes beside every door of Mercator that the original does not have)
static var open_ = null
static func open_cells() -> Dictionary:
	if open_ == null: open_ = JSON.parse_string(FileAccess.get_file_as_string("res://rooms/open_cells.json")) if FileAccess.file_exists("res://rooms/open_cells.json") else {}
	return open_
func _bushes_on_their_cells() -> void:
	var shut := {}                          # cell of the world -> true
	for n in walk:
		if not info.rooms.has(n): continue
		var r: Array = info.rooms[n]
		for c in walk[n].get("set", []):
			if int(c[3]) != 0: shut[Vector2i(int(c[0]) + roundi(r[0] / 16.0), int(c[1]) + roundi(r[1] / 16.0))] = true
	for n in more_bushes():
		if not info.rooms.has(n): continue
		var r: Array = info.rooms[n]
		for c in more_bushes()[n]:
			var x: float = c[0] * 16.0 + 8.0
			var y: float = c[1] * 16.0 + 8.0
			info.plants.shrub.append([x + r[0], y + r[1], float(c[2]) + r[2] - 0.6, posmod(int(c[0]) * 73 + int(c[1]) * 151, 360), 0.92 + 0.02 * posmod(int(c[0]) + int(c[1]) * 3, 7)])
	var moved := 0
	for q in info.plants.get("shrub", []):
		var own_ := Vector2i(floori(q[0] / 16.0), floori(q[1] / 16.0))
		var at := Vector2.INF
		var near := 14.0
		for y in range(-1, 2):              # its own cell first, else the shut one beside it that it was meant for
			for x in range(-1, 2):
				var c := own_ + Vector2i(x, y)
				if not shut.has(c): continue
				var m := (Vector2(c) + Vector2(0.5, 0.5)) * 16.0
				var far := maxf(absf(m.x - q[0]), absf(m.y - q[1])) - (4.0 if c == own_ else 0.0)
				if far < near:
					near = far
					at = m
		if at == Vector2.INF: continue
		var x2 := clampf(q[0], at.x - BESIDE, at.x + BESIDE)
		var y2 := clampf(q[1], at.y - BESIDE, at.y + BESIDE)
		if absf(x2 - q[0]) + absf(y2 - q[1]) < 0.01: continue
		q[2] += lies(x2 - off.x, y2 - off.y) - lies(q[0] - off.x, q[1] - off.y)
		q[0] = x2
		q[1] = y2
		moved += 1
	print("landscape: %d bushes set on their cells" % moved)

func drop() -> void:
	for n in [root, flies, gulls] + flocks.map(func(f): return f[0]): if n != null and is_instance_valid(n): n.queue_free()
	root = null

func height(x: float, y: float) -> float:      # of the room's units
	var i := clampi(int((x + off.x - info.x) / info.res), 0, int(info.w) - 1)
	var j := clampi(int((y + off.y - info.y) / info.res), 0, int(info.h) - 1)
	return heights.get_pixel(i, j).r - off.z

var walk := {}                         # room -> what tools/landscape.py found out about walking there ("set", "soft"; route.gd _cells_of, outside.gd _ground_at)
func lies(x: float, y: float) -> float:      # the drawn land between its points, of the room's units
	var u: float = (x + off.x - info.x) / info.res - 0.5
	var v: float = (y + off.y - info.y) / info.res - 0.5
	var i := clampi(floori(u), 0, int(info.w) - 2)
	var j := clampi(floori(v), 0, int(info.h) - 2)
	u = clampf(u - i, 0.0, 1.0)
	v = clampf(v - j, 0.0, 1.0)
	return lerpf(lerpf(heights.get_pixel(i, j).r, heights.get_pixel(i + 1, j).r, u), lerpf(heights.get_pixel(i, j + 1).r, heights.get_pixel(i + 1, j + 1).r, u), v) - off.z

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

func _grid(n: int, wide: float, to: float) -> ArrayMesh:       # n x n quads over a tile, round the edge a skirt; `to` = metres where the next coarser one follows
	var st := PackedVector3Array()
	var uv := PackedVector2Array()
	var ix := PackedInt32Array()
	var s := wide / n
	for j in n + 3:
		for i in n + 3:
			var x := clampi(i - 1, 0, n)
			var y := clampi(j - 1, 0, n)
			st.append(Vector3(x * s, 0.0 if x == i - 1 and y == j - 1 else SKIRT, y * s))
			uv.append(Vector2(s, to))
	for j in n + 2:
		for i in n + 2:
			var a := j * (n + 3) + i
			ix.append_array(PackedInt32Array([a, a + 1, a + n + 3, a + 1, a + n + 4, a + n + 3]))
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = st
	arr[Mesh.ARRAY_TEX_UV] = uv
	arr[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m

var levels: Image
var level_box := Vector4(-1e6, -1e6, 2e6, 2e6)
func _level() -> ImageTexture:
	if info.has("level"):
		var l: Dictionary = info.level
		levels = Image.create_from_data(int(l.w), int(l.h), false, Image.FORMAT_RF, PackedFloat32Array(l.data).to_byte_array())
		level_box = Vector4(l.x, l.y, l.w * l.res, l.h * l.res)
	else:
		levels = Image.create_from_data(1, 1, false, Image.FORMAT_RF, PackedFloat32Array([info.sea]).to_byte_array())
	var both := PackedFloat32Array()      # height, swamp
	var green: Array = info.level.get("swamp", []) if info.has("level") else []
	var high_ := levels.get_data().to_float32_array()
	for i in high_.size(): both.append_array(PackedFloat32Array([high_[i], green[i] if i < green.size() else 0.0]))
	return ImageTexture.create_from_image(Image.create_from_data(levels.get_width(), levels.get_height(), false, Image.FORMAT_RGF, both.to_byte_array()))
func sea_level(x: float, y: float) -> float:      # on the map
	return levels.get_pixel(clampi(int((x - level_box.x) / level_box.z * levels.get_width()), 0, levels.get_width() - 1), clampi(int((y - level_box.y) / level_box.w * levels.get_height()), 0, levels.get_height() - 1)).r

var common := {}
# ---- the land stays when he goes on into the next room of it (user 2026-12-25: no fade between them): all of it hangs under `root`, which moves over to the next scene; the shaders reckon in units of the common map
static var last = null
var root: Node3D
var built := Vector3.ZERO              # where the zero of the map lay in the world when it was built (ORIGIN, FLOOR, off)
var mats: Array = []                   # every shader that must know where the room lies
var states := {}                       # room -> what the story had changed when they were set up (route.gd _state_of)
var parts := {}                        # room -> its houses and things as neighbours see them
var own := {"stands": {}, "stood": {}, "groves": {}, "stone": null}      # which picture in the land belongs to which thing: stays with the land while he is in a house or cave (areas/out_ost.gd)

var shrubs := {}                       # Vector2i (512 units) -> bushes
func shrubs_near(low: Vector2, size: Vector2) -> Array:
	if shrubs.is_empty():
		for q in info.plants.shrub:
			var k := Vector2i(floori(q[0] / 512.0), floori(q[1] / 512.0))
			if not shrubs.has(k): shrubs[k] = []
			shrubs[k].append(q)
	var out := []
	for y in range(floori(low.y / 512.0), floori((low.y + size.y) / 512.0) + 1):
		for x in range(floori(low.x / 512.0), floori((low.x + size.x) / 512.0) + 1): out.append_array(shrubs.get(Vector2i(x, y), []))
	return out

func ready_made() -> bool: return root != null and is_instance_valid(root)
func release() -> void:                # before the scene goes
	if not ready_made(): return
	for n in [root, flies, gulls] + flocks.map(func(f): return f[0]):
		if n != null and n.get_parent() != null: n.get_parent().remove_child(n)

func _settle() -> void:                # where the land lies, seen from this room
	root.position = built - _zero()
	for m in mats:
		m.set_shader_parameter("origin", Vector3(g.ORIGIN.x + off.x, g.FLOOR, g.ORIGIN.y + off.y))
		m.set_shader_parameter("lift", off.z)
		m.set_shader_parameter("drift", Vector2(g.ORIGIN.x + off.x, g.ORIGIN.y + off.y))

func _zero() -> Vector3: return Vector3(g.ORIGIN.x + off.x, off.z - g.FLOOR, g.ORIGIN.y + off.y)

func take(place: Node) -> void:        # the land of the scene before
	g = place
	g.world.add_child(root)
	for n in [flies, gulls] + flocks.map(func(f): return f[0]): if n != null: g.add_child(n)
	_settle()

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

# The playable terrain keeps its sampled heights. Give only the drawing a flat
# tread right up to a step. Linear sampling leaves a small bevel between cells.
func _terrace_surface(mask: Image) -> Image:
	if walk.is_empty() or int(info.res) != 4: return heights
	for cell in jump_steps:
		var pixel: Vector2i = cell - Vector2i(info.x, info.y) / 16
		mask.set_pixelv(pixel, Color.WHITE)
	var edges: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://rooms/terraces.json"))
	var occupied := {}
	for group in info.plants.values():
		for plant in group:
			occupied[Vector2i(floori(plant[0] / 16.0), floori(plant[1] / 16.0))] = true
	var surface := Image.new()
	surface.copy_from(heights)
	var count := 0
	for key in edges:
		if not info.rooms.has(key): continue
		var r: Array = info.rooms[key]
		for edge in edges[key]:
			var x := int(r[0]) + int(edge[0]) * 16
			var y := int(r[1]) + int(edge[1]) * 16
			if occupied.has(Vector2i(x >> 4, y >> 4)): continue
			var at := Vector2i((x - int(info.x)) >> 2, (y - int(info.y)) >> 2)
			if at.x < 0 or at.y < 0 or at.x + 4 > heights.get_width() or at.y + 4 > heights.get_height(): continue
			var top := float(r[2]) + float(edge[2])
			# Skip a changed floor, a slope or a recess in the loaded island.
			var middle := heights.get_pixelv(at + Vector2i(1, 1)).r + heights.get_pixelv(at + Vector2i(2, 1)).r
			middle += heights.get_pixelv(at + Vector2i(1, 2)).r + heights.get_pixelv(at + Vector2i(2, 2)).r
			if edge.size() > 3:
				# Finish the flat path across the join with the rounded bank.
				# Do not fill a deep recess or cut into a higher wall.
				var fits := true
				for j in 4:
					for i in 4:
						var delta := heights.get_pixel(at.x + i, at.y + j).r - top
						if delta < -12.0 or delta > 4.0: fits = false
				if not fits: continue
			elif absf(middle * 0.25 - top) > 3.0: continue
			surface.fill_rect(Rect2i(at, Vector2i(4, 4)), Color(top, 0, 0))
			mask.set_pixelv(at / 4, Color.WHITE)
			count += 1
	# Every other edge between two cells he can stand on, in all rooms, towns
	# and swamp too (user 2026-12-31: 'kantiger Look').  Flat to the edge where
	# three quarters of the cell already lie as high as he stands; the rest is
	# the rounded bank.  Whatever is steeper there (mouth of a cave) stays.
	var stood: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://rooms/edges.json"))
	for key in stood:
		if not info.rooms.has(key): continue
		var r: Array = info.rooms[key]
		for row in stood[key]:
			var cell := Vector2i(int(r[0]) >> 4, int(r[1]) >> 4) + Vector2i(row[0], row[1])
			if occupied.has(cell): continue
			var at := cell * 4 - Vector2i(info.x, info.y) / 4
			if at.x < 0 or at.y < 0 or at.x + 4 > heights.get_width() or at.y + 4 > heights.get_height(): continue
			var top := float(r[2]) + float(row[2])
			var level := 0
			var steep := false
			for j in 4:
				for i in 4:
					var off_ := surface.get_pixel(at.x + i, at.y + j).r - top
					if absf(off_) < 3.0: level += 1
					steep = steep or off_ > 30.0      # rock over it: the mouth of a cave
			if row.size() < 4 and (steep or level < 6): continue
			surface.fill_rect(Rect2i(at, Vector2i(4, 4)), Color(top, 0, 0))
			# Steps of stone with a free side: no earth between their stones.
			if row.size() > 4: surface.fill_rect(Rect2i(at + Vector2i(2, 1), Vector2i(2, 3)), Color(top - float(row[4]), 0, 0))
			mask.set_pixelv(at / 4, Color.WHITE)
			count += 1
	print("landscape: %d terrace cells" % count)
	return surface

func build(place: Node) -> void:
	g = place
	built = _zero()
	mats = []
	states = {}
	air = []
	carpets = []
	parts = {}
	trees = {}
	grids = []
	common = {}
	root = Node3D.new()
	g.world.add_child(root)
	last = self
	var mat := ShaderMaterial.new()
	mat.shader = Shader.new()
	mat.shader.code = _tilled(SHADER.replace("AIRMEADOW", AIR))
	var zero := Vector2(info.x, info.y)      # of the common map
	var mask := Image.create_empty(ceili(info.w / 4.0), ceili(info.h / 4.0), false, Image.FORMAT_R8)
	var surface := _terrace_surface(mask)
	mat.set_shader_parameter("steps", ImageTexture.create_from_image(mask))
	for q in [["high", ImageTexture.create_from_image(surface)], ["paint", ImageTexture.create_from_image(info.paint)], ["grass", _tex("town_grass.png")], ["dirt", _tex("town_dirt.png")], ["pave", _tex("court_pave.png")], ["sand", _tex("beach_sand.png")], ["rock", _tex("route_rock.png")],
			["rock_n", _tex("route_rock_n.png", true)], ["zero", zero], ["span", Vector2(info.w, info.h) * info.res], ["lift", off.z], ["level", _level()], ["level_box", level_box], ["origin", Vector3(g.ORIGIN.x + off.x, g.FLOOR, g.ORIGIN.y + off.y)], ["soft_noise", _noise()]]:
		mat.set_shader_parameter(q[0], q[1])
		common[q[0]] = q[1]
	if info.has("tilth"):
		common.tilth = ImageTexture.create_from_image(info.tilth)
		mat.set_shader_parameter("tilth", common.tilth)
	mats.append(mat)
	ground = mat
	air.append(mat)
	openings = preload("res://openings.gd").new(self)      # ways into the rock: cut out of the ground, no arch before it
	for f in FINE: grids.append(_grid(f[0], TILE * f[1], f[3]))
	# lowest and highest place of every tile, so that what lies behind the lens is not drawn
	var wide := int(TILE / info.res)
	tiles = Vector2i(ceili(float(info.w) / wide), ceili(float(info.h) / wide))
	lows.resize(tiles.x * tiles.y)
	highs.resize(tiles.x * tiles.y)
	if info.has("lows") and info.lows.size() == tiles.x * tiles.y:      # reckoned from every point of the picture (tools/landscape.py)
		for i in lows.size():
			lows[i] = info.lows[i] - 8.0
			highs[i] = info.highs[i] + 8.0
	else: for ty in tiles.y:
		for tx in tiles.x:
			var a := 1e9
			var b := -1e9
			for v in 8:
				for u in 8:
					var h := heights.get_pixel(mini(tx * wide + u * wide / 7, int(info.w) - 1), mini(ty * wide + v * wide / 7, int(info.h) - 1)).r
					a = minf(a, h)
					b = maxf(b, h)
			lows[ty * tiles.x + tx] = a - 40.0
			highs[ty * tiles.x + tx] = b + 40.0
	pool = [[], [], [], []]
	shown = {}
	to_lay = []
	to_go = []
	fresh_ = []
	pool_at = Vector2i(-999, -999)
	_plants()
	# grass: fine and thick round him, further out fewer, wider tufts; the last = flowers
	for c in info.get("carpets", [[3.9, 0.0, 165.0, 5.8, 3], [7.2, 150.0, 350.0, 6.4, 2], [14.5, 320.0, 760.0, 7.2, 1], [12.0, 0.0, 360.0, 7.2, 0]]): _carpet(c[0], c[1], c[2], c[3], c[4])
	_flyers()

var ground: ShaderMaterial
var openings = null
var grids: Array = []
var tiles: Vector2i
var lows := PackedFloat32Array()
var highs := PackedFloat32Array()
var pool: Array = []                   # pieces that are free now, per fineness
var shown := {}                        # Vector3i(fineness, x, y) -> piece
var pool_at := Vector2i(-999, -999)
func _lay(k: int, at: Vector2i) -> MeshInstance3D:      # a piece of ground of fineness k in the place of tile `at`
	var n: int = FINE[k][1]
	var a := 1e9
	var b := -1e9
	for y in range(at.y, mini(tiles.y, at.y + n)):
		for x in range(at.x, mini(tiles.x, at.x + n)):
			a = minf(a, lows[y * tiles.x + x])
			b = maxf(b, highs[y * tiles.x + x])
	if b < sea_level(info.x + (at.x + n * 0.5) * TILE, info.y + (at.y + n * 0.5) * TILE) - 60.0: return null      # deep water: nothing of the ground is seen
	var m: MeshInstance3D = pool[k].pop_back() if not pool[k].is_empty() else null
	if m == null:
		m = MeshInstance3D.new()
		m.mesh = grids[k]
		m.material_override = ground
		if k > 2 or info.get("flat", false): m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(m)
	m.material_override = openings.of(Vector2(info.x, info.y) + Vector2(at) * TILE, TILE * n)
	m.visible = true
	m.position = Vector3(info.x + at.x * TILE - built.x, 0, info.y + at.y * TILE - built.z)
	m.custom_aabb = AABB(Vector3(0, a - built.y, 0), Vector3(TILE * n, b - a, TILE * n))
	return m

func _choose(k: int, at: Vector2i, here: Vector2, want: Dictionary) -> void:
	if at.x >= tiles.x or at.y >= tiles.y: return
	var wide: float = TILE * FINE[k][1]
	var low := Vector2(info.x, info.y) + Vector2(at) * TILE
	var d := here.distance_to(here.clamp(low, low + Vector2(wide, wide))) / 16.0
	if k == 0 or d >= FINE[k][2]:
		want[Vector3i(k, at.x, at.y)] = true
		return
	var half: int = FINE[k - 1][1]
	for y in range(at.y, at.y + FINE[k][1], half):
		for x in range(at.x, at.x + FINE[k][1], half): _choose(k - 1, Vector2i(x, y), here, want)

func _lay_tiles(at: Vector3) -> void:
	var here := Vector2(at.x + off.x, at.y + off.y)
	var c := Vector2i((here / 64.0).floor())
	if c == pool_at:
		if not to_lay.is_empty(): _lay_some(6)      # a few a picture, and only when all lie the old ones go: no hole
		return
	_lay_some(999)
	pool_at = c
	var want := {}
	for y in range(0, tiles.y, 4):
		for x in range(0, tiles.x, 4): _choose(3, Vector2i(x, y), here, want)
	for k in shown: if not want.has(k): to_go.append(k)
	for k in want: if not shown.has(k): to_lay.append(k)
	if shown.is_empty(): _lay_some(99999)

var to_lay: Array = []
var to_go: Array = []
func _lay_some(n: int) -> void:
	while n > 0 and not to_lay.is_empty():
		var k: Vector3i = to_lay.pop_back()
		shown[k] = _lay(k.x, Vector2i(k.y, k.z))
		if shown[k] != null: shown[k].visible = to_lay.is_empty()
		fresh_.append(k)
		n -= 1
	if not to_lay.is_empty(): return
	for k in fresh_: if shown.get(k) != null: shown[k].visible = true
	fresh_.clear()
	for k in to_go:
		if shown.get(k) != null:
			shown[k].visible = false
			pool[k.x].append(shown[k])
		shown.erase(k)
	to_go.clear()
var fresh_: Array = []

func _plants() -> void:
	for k in FORMS:
		if info.plants.get(k, []).is_empty(): continue
		many(k, info.plants[k].filter(func(i): return openings.holes.is_empty() or not openings.in_the_way(i[0], i[1], i[2])).map(func(i): return Transform3D(Basis(Vector3.UP, deg_to_rad(float(i[3]))).scaled(Vector3.ONE * float(i[4])), g._at(i[0] - off.x, i[1] - off.y, i[2] - off.z))))

# The same thing many times: groups that stand still, all from the start.  `until` = metres where it has shrunk to nothing (0 = seen to the end of the world)
const WIDE := 448.0
const FORMS := {"pine": ["plants_land/Pine.glb", "massan_square/Pine.glb", 0.0, 1.0], "shrub": ["plants_land/Shrub.glb", "massan_square/Shrub.glb", 240.0, 0.35], "rock": ["plants_land/Boulder.glb", "massan_stone/Boulder.glb", 260.0, 0.0],
	"reed": ["", "swamp_things/Swamp_Reeds_16.glb", 0.0, 0.0], "dead": ["", "swamp_things/Dead_Tree_1.glb", 0.0, 0.0]}      # the one form (recipes/massan_square.py -- land, massan_stone.py ONLY=land), the model of the rooms if it is missing, until, different colours
func many(kind: String, spots: Array) -> void:
	var f: Array = FORMS[kind]
	var file: String = f[0] if f[0] != "" and FileAccess.file_exists(g.assets_base.path_join(f[0])) else f[1]
	var made := []                       # [mesh, own place in the model, material, from, to, shadow]
	var shade: String = file.replace(".glb", "_Shade.glb") if file == f[0] and kind != "rock" else ""      # its shadow is thrown by a body of far fewer faces
	for q in [file, shade]:
		if q == "": continue
		var one: Node3D = g._load_glb(g.assets_base.path_join(q)) if file == f[0] else g._model(g.assets_base, {"file": q})
		if one == null: continue
		g.world.add_child(one)
		var throws := GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if q != file else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if kind == "reed" or shade != "" else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		for m: MeshInstance3D in one.find_children("*", "MeshInstance3D", true, false):
			var paint: Material = m.get_active_material(0)
			if q != file: paint = made[0][2]      # the same paint: a tree that opens round him must not leave its shadow behind
			elif kind == "rock": paint = _stone()
			elif kind in ["pine", "shrub"]: paint = _tree(paint, f[2], f[3], kind == "shrub")
			else: paint = _see_through(paint)
			made.append([m.mesh, g.world.global_transform.affine_inverse() * m.global_transform, paint, 0.0, f[2] + WIDE / 16.0 if f[2] > 0.0 else 0.0, throws])
		g.world.remove_child(one)
		one.queue_free()
	var groups := _sorted(spots, WIDE)
	for w in made: for k in groups: _group(w, groups[k])

func _sorted(spots: Array, side: float) -> Dictionary:
	var out := {}
	for q: Transform3D in spots:
		var k := Vector2i(floori(q.origin.x / side), floori(q.origin.z / side))
		if not out.has(k): out[k] = []
		out[k].append(q)
	return out

func _group(what: Array, spots: Array) -> MultiMeshInstance3D:
	var mid := Vector3.ZERO
	for q in spots: mid += q.origin / spots.size()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = what[0]
	mm.instance_count = spots.size()
	var data := PackedFloat32Array()
	data.resize(spots.size() * 12)
	for i in spots.size():
		var t: Transform3D = spots[i] * what[1]
		var o := t.origin - mid
		var b := t.basis
		var k := i * 12
		data[k] = b.x.x; data[k + 1] = b.y.x; data[k + 2] = b.z.x; data[k + 3] = o.x
		data[k + 4] = b.x.y; data[k + 5] = b.y.y; data[k + 6] = b.z.y; data[k + 7] = o.y
		data[k + 8] = b.x.z; data[k + 9] = b.y.z; data[k + 10] = b.z.z; data[k + 11] = o.z
	mm.buffer = data
	var inst := MultiMeshInstance3D.new()
	inst.multimesh = mm
	inst.position = mid
	if what[2] != null: inst.material_override = what[2]
	inst.visibility_range_begin = what[3]
	inst.visibility_range_end = what[4]
	inst.cast_shadow = what[5]
	root.add_child(inst)
	return inst

func _see_through(old: Material) -> Material:      # what stands right before the lens dissolves instead of hiding everything
	if not old is BaseMaterial3D: return old
	var own := old.duplicate() as BaseMaterial3D
	own.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_DITHER
	own.distance_fade_min_distance = 1.0
	own.distance_fade_max_distance = 7.0
	return own

var trees := {}
func _tree(old: Material, until: float, vary: float, bush: bool) -> Material:      # the paint of the model, with wind, shadows of clouds and a hue of its own for every tree
	if not old is BaseMaterial3D or old.albedo_texture == null: return old
	if not trees.has(old.albedo_texture):
		var w := ShaderMaterial.new()
		w.shader = Shader.new()
		w.shader.code = TREE.replace("AIRMEADOW", AIR)
		w.set_shader_parameter("skin", old.albedo_texture)
		for k in ["origin", "soft_noise", "level", "level_box"]: w.set_shader_parameter(k, common[k])
		w.set_shader_parameter("until", until)
		w.set_shader_parameter("vary", vary)
		if bush:
			w.set_shader_parameter("deep", 0.30)
			w.set_shader_parameter("high", 18.0)
		mats.append(w)
		air.append(w)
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
	m.shader.code = _tilled(BLADES.replace("AIRMEADOW", AIR + MEADOW))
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
	root.add_child(all)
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
		inst.custom_aabb = AABB(Vector3((k.x - 0.5) * side - 20.0, -900, (k.y - 0.5) * side - 20.0), Vector3(side + 40.0, 2400, side + 40.0))
		all.add_child(inst)
	air.append(m)
	mats.append(m)
	carpets.append([all, space])

var trail := Vector2(1e9, 1e9)         # map units (BLADES)
func follow(at: Vector3, eye: Vector3) -> void:      # route.gd, every picture: his drawn place and that of the lens, in units
	_lay_tiles(at)
	if g.get("cam") != null and g.get("hero") != null:      # the town of the opening (kalva.gd) has neither
		for w in windows.values():
			w.set_shader_parameter("him", g.hero.global_position + Vector3(0, 1.2, 0))
			w.set_shader_parameter("lens", g.cam.global_position)
			w.set_shader_parameter("window", wall_open)
		if Engine.get_process_frames() % 6 == 0: wall_seen = _wall_before()
		wall_open = move_toward(wall_open, 1.0 if wall_seen else 0.0, g.get_process_delta_time() * 5.0)
		if info.rooms.has("31"):            # the front of the castle, seen from the garden
			var y: float = info.rooms["31"][1] + FRONT - off.y
			var before := at.y > y and eye.y > y
			for old in windows: if str(old.resource_name).begins_with("palace_"): windows[old].set_shader_parameter("shut", 1.0 if before else 0.0)
	var now := Vector2(at.x + off.x, at.y + off.y)
	trail = now if trail.distance_to(now) > 60.0 else trail.lerp(now, 1.0 - exp(-g.get_process_delta_time() * 7.0))
	var mid := at.lerp(eye, 0.42)
	for m in air: 
		m.set_shader_parameter("hero", Vector3(at.x + off.x, at.z, at.y + off.y))
		m.set_shader_parameter("trail", trail)
		m.set_shader_parameter("middle", Vector2(mid.x + off.x, mid.y + off.y))
		m.set_shader_parameter("eye", Vector3(eye.x + off.x, eye.z, eye.y + off.y))
	for c in carpets:                     # the shader finds the cell from the place, so the patch must lie on the grid of the map's units
		var q := Vector2(roundf((mid.x + off.x) / c[1]) * c[1] - off.x, roundf((mid.y + off.y) / c[1]) * c[1] - off.y)
		c[0].position = Vector3(q.x - g.ORIGIN.x, at.z + g.FLOOR, q.y - g.ORIGIN.y) - root.position
	if flies and (flies_at.x > 1e8 or flies.global_position.distance_to(Vector3(at.x - g.ORIGIN.x, at.z + g.FLOOR, at.y - g.ORIGIN.y) / 16.0) > 16.0):
		flies.global_position = Vector3(at.x - g.ORIGIN.x, at.z + g.FLOOR + 8.0, at.y - g.ORIGIN.y) / 16.0
		flies_at = Vector2(at.x, at.y)
		flies.visible = _meadow(at.x, at.y)
	for f in flocks: f[0].global_position = Vector3(f[1].x - off.x - g.ORIGIN.x, f[1].z - off.z + g.FLOOR, f[1].y - off.y - g.ORIGIN.y) / 16.0      # every flock has its own piece of coast and stays there
	if gulls: gulls.global_position = Vector3(at.x - g.ORIGIN.x, (sea_level(at.x + off.x, at.y + off.y) - off.z + g.FLOOR + 210.0), at.y - g.ORIGIN.y) / 16.0

var flies: MultiMeshInstance3D
var flies_at := Vector2(1e9, 1e9)
func _meadow(x: float, y: float) -> bool:      # butterflies fly over land only: beside the pier of Verla they looked like tiny gulls over the sea (user 2027-01-01)
	for k in 17:
		var p := Vector2(x, y) + (Vector2.ZERO if k == 0 else Vector2.from_angle(k * TAU / 8.0) * (90.0 if k < 9 else 170.0))
		if height(p.x, p.y) + off.z < sea_level(p.x + off.x, p.y + off.y) + 1.0: return false
	return true
var gulls: MultiMeshInstance3D       # the one flock of the film (kalva.gd says where)
var flocks: Array = []               # [node, home on the map (units; z = height)]
func _flyers() -> void:                # gulls over the coast, butterflies where he stays: they fly by themselves on the chip
	for gull in [true, false]:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		if not gull:                       # two round pairs of wings, no long body
			for s in [-1.0, 1.0]:
				for w in [[0.62, 0.42, 0.50, 0.95], [0.46, -0.44, 0.36, 2.2]]:      # middle across, along, size, turn
					for k in 10:
						for q in [-1.0, k, k + 1]:
							var a: float = q * TAU / 10.0
							var v := Vector2(w[0], w[1]) + (Vector2.ZERO if q < 0.0 else Vector2(cos(a) * w[2] * 1.15, sin(a) * w[2] * 0.85).rotated(w[3] - 1.2))
							st.set_uv(Vector2(0.0 if q < 0.0 else 0.8, 0))
							st.set_normal(Vector3.UP)
							st.add_vertex(Vector3(maxf(v.x, 0.02) * s, 0.0, v.y))
		else:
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
		if not gull: flies = inst
		elif not info.has("level"): gulls = inst
		else:
			flocks = []
			var homes := _coast()
			for k in homes.size():
				var one: MultiMeshInstance3D = inst if k == 0 else inst.duplicate()
				if k > 0: g.add_child(one)
				one.visibility_range_end = 170.0
				flocks.append([one, homes[k]])
			if homes.is_empty(): inst.queue_free()

func _coast() -> Array:                 # homes of the gulls: open sea as far as they fly (WINGS: up to 1.6 x 17 m), land within sight; none over a town, a moat, a lake (user 2026-12-25: 'nur am Hafen')
	var out := []
	var all := Rect2(info.x, info.y, info.w * info.res, info.h * info.res)
	var wet := func(p: Vector2) -> bool: return not all.has_point(p) or height(p.x - off.x, p.y - off.y) + off.z < sea_level(p.x, p.y) - 4.0
	for y in range(0, int(info.h) * int(info.res), 256):
		for x in range(0, int(info.w) * int(info.res), 256):
			var q := Vector2(info.x + x, info.y + y)
			if not wet.call(q) or out.any(func(o): return Vector2(o.x, o.y).distance_to(q) < 1500.0): continue
			var free := true
			var land := false
			for k in 12:
				var d := Vector2.from_angle(k * TAU / 12.0)
				for r in [440.0, 330.0, 220.0, 110.0]: free = free and wet.call(q + d * r)
				if not free: break
				land = land or not wet.call(q + d * 520.0) or not wet.call(q + d * 640.0)
			if free and land: out.append(Vector3(q.x, q.y, sea_level(q.x, q.y) + 210.0))
	return out
