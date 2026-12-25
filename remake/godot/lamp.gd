extends Node3D
# Flames and light of a model that burns (user 2026-12-22: torches and the like give light wherever they are placed). The model says where:
# empty nodes Fire_0, Candle_0 .., Jewel_0, Lantern_0 (and Light_0 = the lamp not at the flame but there) in the GLB, their scale = size in game units (remake/recipes/lamps.py, lib/gameprop.py export).
# main.gd _model calls fit() for every model it loads, so nothing has to be switched on where the thing is placed.
const KINDS := {
	"Fire": {"colour": Color(1.0, 0.62, 0.30), "wild": 1.0},
	"Candle": {"colour": Color(1.0, 0.74, 0.42), "wild": 0.22},
	"Jewel": {"colour": Color(1.0, 0.20, 0.14), "wild": 0.0},
	"Blue": {"colour": Color(0.45, 0.68, 1.0), "wild": 0.0},
	"Lava": {"colour": Color(1.0, 0.36, 0.08), "wild": 0.0},
	"Sun": {"colour": Color(1.0, 0.76, 0.42), "wild": 0.0},      # the Sun Stone: size 6 = lying alone, 20 = in the lighthouse, 40 = in the lantern room
	"Lantern": {"colour": Color(1.0, 0.72, 0.36), "wild": 0.0}}
const LAMPS := 32                     # render layer: a stand throws no shadow in the light of a fire (its own bowl would darken the whole floor), but in the sun
const SHADOWS := 2                    # so many fires of a place throw shadows, every one costs a picture of the room from six sides
static var burning := 0
const APART := 40.0                   # game units: flames closer than this are one light (hearth, stove, candlestick)
const INTO := {"N": Vector3(0, 0, 1), "S": Vector3(0, 0, -1), "W": Vector3(1, 0, 0), "E": Vector3(-1, 0, 0)}      # from a wall of a dungeon (Dun18_WallW) into its room

var light := OmniLight3D.new()
var strong := 0.0
var home := Vector3.ZERO
var way := 0.0                        # how far the light wanders, game units
var t := 0.0

const FLAME := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
uniform float wild;
uniform float seed;
float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h21(i), h21(i + vec2(1.0, 0.0)), f.x), mix(h21(i + vec2(0.0, 1.0)), h21(i + vec2(1.0, 1.0)), f.x), f.y);
}
void vertex() {       // turns to the eye about the upright axis, leaning back a little when seen from above
	vec3 up = normalize(mix(vec3(0.0, 1.0, 0.0), INV_VIEW_MATRIX[1].xyz, 0.35));
	vec3 side = normalize(cross(up, INV_VIEW_MATRIX[2].xyz));
	float s = length(MODEL_MATRIX[0].xyz);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(vec4(side * s, 0.0), vec4(up * s, 0.0), vec4(cross(side, up) * s, 0.0), MODEL_MATRIX[3]);
}
void fragment() {
	vec2 p = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y);
	float time = TIME * mix(0.9, 1.5, wild) + seed * 17.0;
	float sway = (noise(vec2(p.y * 1.3 - time * 1.1, seed * 9.0)) - 0.5) * mix(0.25, 0.75, wild) * p.y;
	float lick = noise(vec2(p.x * 2.6 + seed * 5.0, p.y * 2.0 - time * 2.1)) - 0.5;
	float fine = noise(vec2(p.x * 5.5 - seed, p.y * 3.6 - time * 3.4)) - 0.5;
	float y = clamp(p.y + (lick * 0.62 + fine * 0.22) * wild * (0.25 + p.y), 0.0, 1.0);
	float x = p.x + sway + (lick * 0.35 + fine * 0.15) * wild * p.y;
	// a drop: round below, a point above; a fire has side tongues that come and go
	float w = 1.55 * pow(y + 0.015, 0.42) * pow(1.0 - y, mix(1.05, 0.85, wild));
	float tongue = wild * smoothstep(0.25, 0.75, noise(vec2(p.x * 3.4 + seed * 7.0, time * 0.9))) * 0.30 * (1.0 - p.y);
	float heat = (1.0 - abs(x) / max(w * mix(0.62, 0.86, wild) + tongue, 0.001)) * (1.0 - 0.55 * y);
	heat -= smoothstep(0.62, 1.0, abs(p.x)) + smoothstep(0.72, 1.0, p.y) * 0.9;       // never cut off by the edge of the picture
	vec3 c = mix(vec3(0.62, 0.015, 0.0), vec3(1.0, 0.10, 0.005), smoothstep(0.03, 0.20, heat));      // linear light
	c = mix(c, vec3(1.0, 0.42, 0.02), smoothstep(0.22, 0.40, heat));
	c = mix(c, vec3(1.0, 0.86, 0.42), smoothstep(0.48, 0.74, heat));
	ALBEDO = c * 1.5;
	ALPHA = smoothstep(0.0, 0.10, heat);
}
"""
static var shader: Shader

static func _kind(n: Node) -> String:
	var name := str(n.name)
	var k := name.get_slice("_", 0)
	return k if n.get_class() == "Node3D" and KINDS.has(k) and name.get_slice("_", 1).is_valid_int() else ""

static func fit(model: Node3D) -> void:
	var marks: Array = model.find_children("*_*", "Node3D", true, false).filter(func(n): return _kind(n) != "")
	if marks.is_empty():
		return
	# flames that stand far apart (two torches of one wall) are lights of their own; one light for all hung in the middle between them, on the bare wall (room 18, user 2026-12-25)
	var groups: Array = []
	var frame = load("res://lamp.gd").new()
	for m in marks:
		var at: Vector3 = frame._place_in(model, m).origin
		var mine = null
		for g in groups:
			if g.at.distance_to(at) < APART and _kind(g.marks[0]) == _kind(m):
				mine = g
				break
		if mine == null: groups.append({"at": at, "marks": [m]})
		else: mine.marks.append(m)
	frame.free()
	for g in groups:
		var l = load("res://lamp.gd").new()
		model.add_child(l)
		l._build(model, g.marks, groups.size() == 1)

func _place_in(model: Node3D, n: Node3D) -> Transform3D:
	var x := n.transform
	var up := n.get_parent()
	while up != null and up != model:
		x = (up as Node3D).transform * x
		up = up.get_parent()
	return x

func _build(model: Node3D, marks: Array, alone := true) -> void:
	if shader == null:
		shader = Shader.new()
		shader.code = FLAME
	for m in model.find_children("*", "MeshInstance3D", true, false):
		m.layers = LAMPS
	var kind := _kind(marks[0])
	var size := 0.0                      # of the light: the biggest flame, the others of the same thing add a third (hearth, stove)
	var biggest := 0.0
	for i in marks.size():
		var at := _place_in(model, marks[i])
		var s := at.basis.get_scale().x
		size += s
		biggest = maxf(biggest, s)
		home += at.origin / marks.size()
		if KINDS[kind].wild == 0.0:
			continue
		var q := QuadMesh.new()
		q.size = Vector2(1.35 if KINDS[kind].wild > 0.5 else 0.95, 1.25)
		q.center_offset = Vector3(0, 0.55, 0)
		var mat := ShaderMaterial.new()
		mat.shader = shader
		mat.set_shader_parameter("wild", KINDS[kind].wild)
		mat.set_shader_parameter("seed", fposmod(at.origin.x * 0.37 + at.origin.y * 0.11 + i * 0.29 + model.get_instance_id() % 97 * 0.13, 1.0))
		q.material = mat
		var n := MeshInstance3D.new()
		n.mesh = q
		n.layers = LAMPS
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.position = at.origin
		n.scale = Vector3.ONE * s
		add_child(n)
	light.light_color = KINDS[kind].colour
	light.omni_attenuation = 1.0
	light.shadow_caster_mask = 0xFFFFF & ~LAMPS
	match kind:
		"Fire":
			size = biggest + (size - biggest) / 3.0
			home.y += biggest * 0.5
			strong = 1.5 + 0.13 * size
			light.omni_range = 5.0 + 0.16 * size
			way = 0.35
		"Candle":
			home.y += size / marks.size() * 0.6
			strong = 0.55 + 0.35 * marks.size()
			light.omni_range = 3.2 + 0.35 * marks.size()
			way = 0.08
		"Jewel":
			strong = 1.0
			light.omni_range = 2.6
		"Lava":
			strong = 3.2
			light.omni_range = 8.5
			way = 0.25
		"Blue":
			strong = 1.6
			light.omni_range = 6.0
		"Sun":
			strong = 1.0 + 0.06 * size
			light.omni_range = 3.0 + 0.24 * size
			light.light_specular = 0.0          # else its mirror image hangs in the glass as a small ball
		"Lantern":
			strong = 1.3
			light.omni_range = 4.2
	var spot := model.find_children("Light_*", "Node3D", true, false)      # a hearth: the lamp stands before the opening, inside it would shine through the joints of the stones
	if alone and not spot.is_empty():
		home = _place_in(model, spot[0]).origin
	if kind == "Fire":                     # a torch on a wall: its lamp hangs a little before the wall and reaches the floor, else only a spot on the wall behind it is lit
		for m in model.find_children("Dun*_Wall?*", "MeshInstance3D", true, false):
			home += INTO.get(str(m.name).get_slice("_Wall", 1).left(1), Vector3.ZERO) * 12.0
			strong *= 1.5
			light.omni_range += 3.0
			break
	light.position = home
	light.light_energy = strong
	add_child(light)
	t = float(model.get_instance_id() % 1000)
	if kind == "Fire":
		light.shadow_blur = 2.0
		tree_entered.connect(func():
			burning += 1
			light.shadow_enabled = burning <= SHADOWS)
		tree_exited.connect(func(): burning -= 1)

func _process(dt: float) -> void:
	if way == 0.0:
		return
	t += dt
	light.light_energy = strong * (1.0 + (0.09 * sin(t * 7.3) + 0.07 * sin(t * 11.9 + 1.0) + 0.04 * sin(t * 23.0 + 2.0)) * (1.0 if way > 0.2 else 0.5))
	light.position = home + Vector3(sin(t * 5.1), 0.6 * sin(t * 6.7), cos(t * 4.3)) * way
