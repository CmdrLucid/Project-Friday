extends "res://climb.gd"
# A room of a house from inside (2026-12-22, first one: 593 = house A of Massan). Everything that differs from room to room is in rooms/room<N>.json;
# the walk data comes from tools/room_cells.py <N> (the user's ROM, local). Which room: journey "room", for tests LANDSTALKER_GODOT_ROOM=<N>.
# The original always looks from the south east and has only the two walls at the back. Here the camera turns freely: all four walls exist and
# the ones between the camera and the room fade out, with everything that hangs on them.
const FADE_WALL := 5.0                # per second
const FIRE := 4.4
const FIRE_ONLY := 2                  # render layers: the pit itself throws no shadow in its own light (the lamp is inside the pot), round stand-ins for the stones do
const STONES := 4
const FIGURES := 16                   # people and Nigel: the face light below shines on them only
const NO_BEAM := 8                    # things that stand right before a window (the church books): no shadow in the window light, the sun still sees them

const Chest := preload("res://chest.gd")
const ITEMS := {"ekeeke": {"file": "massan_items/EkeEke.glb", "text": "Found EkeEke."},           # string $11 of the original: "Found <item>."
	"life_stock": {"file": "massan_items/Life_Stock.glb", "text": "Found Life Stock."},
	"idol_stone": {"file": "gumi_things/Idol_Stone.glb", "text": "Found Idol Stone."}, "dahl": {"file": "room_things/Dahl.glb", "text": "Found Dahl."}}

# ---- people of the rooms made by tools/furnish.py: "people" in the JSON (model, place, face, how it moves, talk number); the rooms of Massan take theirs from the room table (massan.gd) ----
func _setup_npcs(base: String, cells_path: String) -> void:
	if not spec.has("people"):
		super(base, cells_path)
		return
	if OS.get_environment("LANDSTALKER_GODOT_EMPTY") != "":
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = number
	for e in spec.people:
		var n := _model(base, {"file": e.file})
		if n == null:
			push_warning("missing figure " + e.file)
			continue
		world.add_child(n)
		var ap := _find_player(n)
		if ap:
			for c in ap.get_animation_list():
				ap.get_animation(c).loop_mode = Animation.LOOP_LINEAR
			ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_PHYSICS
			if ap.has_animation("Stand"):
				ap.play("Stand")
				ap.seek(rng.randf() * ap.get_animation("Stand").length, true)
		var p := Vector3(e.x, e.y, e.z)
		var d := {"node": n, "ap": ap, "pos": p, "prev": p, "home": p, "face": deg_to_rad(e.face), "mode": e.mode, "clip": "Stand", "talk": int(e.talk), "talking": false,
			"speed": 0.45 + 0.25 * float(e.speed), "target": p, "wait": rng.randi_range(30, 180), "rng": rng, "height": float(e.tall), "kind": "person", "lie": e.get("lie", false)}
		npcs.append(d)
		_place_npc(d, 1.0)

func _place_npc(d: Dictionary, dt: float) -> void:
	super(d, dt)
	if d.get("lie", false):               # in bed, on his back; the place is the middle of the bed, d.face turns the head to the pillow
		d.node.rotation = Vector3(-PI / 2, d.face, 0)
		d.node.position += Vector3(sin(d.face), 0, cos(d.face)) * 23.0 + Vector3(0, 3.5, 0)


var twin := ""
var version := 0                      # number of the room as it is later in the story (castle.gd)
var to_room := 0                      # the room behind the stairs he is taking
const Areas := preload("res://areas.gd")
var to_dun := -1                      # a room of the inside maps (dungeon.gd) he goes into
func _rooms() -> String:
	return preload("res://where.gd").assets().path_join("rooms")
var chests: Array = []
var taking: Chest = null
var hush := 0                         # passes the room music stays quiet for the piece of the chest
var spec := {}
var walls := {}                       # "N" .. -> {parts: meshes, seen: 0..1, at: point on the wall, to: direction into the room}
var fire: OmniLight3D
var fire_t := 0.0
var embers: OmniLight3D
var beams: Array[ShaderMaterial] = []
var beam_side: Array[String] = []
var middle := Vector3.ZERO            # of the room, metres

var light_off := OS.get_environment("LANDSTALKER_GODOT_LIGHTOFF").split(",")   # test aid: leave out lights to find a fault (sun, ssao, lamp, shaft, dust, day, fire)

func _build_light() -> void:
	RenderingServer.positional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM)   # soft edge of the sunbeam: with few samples it fell apart into stripes
	# warm light from the south east above (there is no roof, as in the original), glow from the fire pit, a little daylight through the door
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.014, 0.010, 0.009) if not spec.get("open", false) else Color(0.52, 0.68, 0.86)      # open: under the sky (lantern of the lighthouse)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.70, 0.66, 0.70)
	env.ambient_light_energy = 0.36
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_white = 6.0
	env.ssao_enabled = not light_off.has("ssao")
	env.ssao_radius = 0.6
	env.ssao_intensity = 2.0
	env.glow_enabled = true
	env.glow_intensity = 0.35
	env.glow_bloom = 0.04
	env.adjustment_enabled = true
	env.adjustment_contrast = 1.12
	env.adjustment_saturation = _colour() * 0.96      # warm light on brown wood is strong by itself
	var we := WorldEnvironment.new()
	we.environment = env
	var attr := CameraAttributesPractical.new()
	attr.dof_blur_far_enabled = true
	attr.dof_blur_amount = 0.05
	we.camera_attributes = attr
	add_child(we)
	if spec.has("view"):                       # high up under the sky: the town lies below
		env.background_mode = Environment.BG_SKY
		env.sky = Sky.new()
		attr.dof_blur_far_enabled = false
		_build_sky()
		env.fog_enabled = true
		env.fog_light_color = Color(0.66, 0.78, 0.92)
		env.fog_density = 0.0016
		env.fog_sky_affect = 0.0
	var sun := DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.90, 0.76)
	sun.light_energy = 0.85 if spec.has("fire") else 1.25   # without a fire the daylight has to do more
	sun.shadow_enabled = not light_off.has("sunshadow")
	sun.light_angular_distance = 0.0
	sun.directional_shadow_max_distance = 40.0
	sun.shadow_blur = 2.5
	sun.shadow_bias = 0.03
	sun.shadow_normal_bias = 1.0
	sun.rotation_degrees = Vector3(-54, 24, 0)
	sun.shadow_caster_mask = 0xFFFFF & ~STONES
	sun.visible = not light_off.has("sun")
	add_child(sun)
	if spec.has("fire"):
		fire = OmniLight3D.new()
		fire.light_color = Color(1.0, 0.60, 0.30)
		fire.light_energy = FIRE
		fire.omni_range = 8.0
		fire.omni_attenuation = 1.0
		fire.shadow_caster_mask = 0xFFFFF & ~FIRE_ONLY
		fire.shadow_enabled = true
		fire.shadow_blur = 2.0
		fire.position = _at(spec.fire[0], spec.fire[2], spec.fire[1])
		world.add_child(fire)
		_stones()
		embers = OmniLight3D.new()         # the embers under the pot: a small light without shadow on stones and pot
		embers.light_color = Color(1.0, 0.36, 0.10)
		embers.omni_range = 1.9
		embers.position = _at(spec.fire[0], spec.fire[2], 4.0)
		world.add_child(embers)
	var sunny := {}
	for w in spec.get("windows", []):          # a sixth entry = strength of the sun, 0 = leaves, but no sun from that side
		var part: float = w[5] if w.size() > 5 else 1.0
		if part > 0.0:
			if not sunny.has(w[0]): sunny[w[0]] = []
			sunny[w[0]].append([w, part])
	if WINDOW_LIGHT:
		for side in sunny:
			_sunbeam(side, sunny[side])
	if not spec.has("out"):
		return
	var o: Array = spec.out.rect
	var day := SpotLight3D.new()
	day.light_color = Color(0.86, 0.93, 1.0)
	day.light_energy = 3.0
	day.spot_range = 7.0
	day.spot_angle = 38.0
	day.spot_attenuation = 0.8
	day.shadow_enabled = false
	day.visible = not light_off.has("day")
	var to := Vector2(spec.out.dir[0], spec.out.dir[1])
	var c := Vector2(o[0] + o[2] / 2.0, o[1] + o[3] / 2.0) + to * 30.0
	add_child(day)
	day.look_at_from_position(_at(c.x, c.y, 58.0) / CELL, _at(c.x - to.x * 62.0, c.y - to.y * 62.0, 0.0) / CELL, Vector3.UP)

const WINDOW_LIGHT := false          # user 2026-12-22: 'vergiss das Fensterlicht' (stripes, then laser beams to the wall): no lamp, shafts or dust through the windows
const BEAM := 0.42                    # user 2026-12-22: soft edges, no hard shape (the first one was cut out like a board)
const SLOPE := 12.0                   # degrees the light falls through a window (user 2026-12-22: the shutter hangs from the top and stands out below, light can only come in flat under it; was 36)
const BEAM_HEAD := """
uniform vec3 holes[6];  // middles of the openings, metres
uniform float parts[6]; // strength of each
uniform int count;
uniform vec3 way;       // direction of the light
uniform vec3 into;      // direction into the room
uniform vec2 span;      // half width, half height
uniform float bottom;   // floor, metres
uniform float strength;
float lit(vec3 p) {     // 0..1 inside the beam: the place is pushed back along the light onto the opening
	float t = dot(p - holes[0], into) / dot(way, into);
	if (t < 0.0) { return 0.0; }
	vec3 q = p - way * t - holes[0];
	vec3 side = cross(into, vec3(0.0, 1.0, 0.0));
	float sum = 0.0;
	float wide = 1.0 + t * 0.16;                       // the edges melt away on the way to the floor
	for (int i = 0; i < count; i++) {
		vec2 at = vec2(dot(q - (holes[i] - holes[0]), side), q.y) / span;
		vec2 r = vec2(at.x, (at.y + 0.25) / 0.85) / wide;
		sum += parts[i] * exp(-2.1 * dot(r, r));
	}
	return sum / wide * smoothstep(0.0, 0.7, t) * exp(-t * 0.30) * smoothstep(-0.05, 0.45, p.y - bottom);
}
"""
const SHAFT := """
shader_type spatial;
render_mode unshaded, blend_add, cull_front, depth_draw_never, depth_test_disabled, shadows_disabled;
uniform sampler2D depth : hint_depth_texture, filter_nearest;
uniform vec3 low;
uniform vec3 high;
uniform float steps;
%s
void fragment() {
	// a walk through the beam from the eye to the first solid thing: soft from every side, no visible faces
	vec3 at = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 eye = CAMERA_POSITION_WORLD;
	vec4 s = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depth, SCREEN_UV).r, 1.0);
	float solid = length(s.xyz / s.w);
	vec3 ray = normalize(at - eye);
	vec3 a = (low - eye) / ray;
	vec3 b = (high - eye) / ray;
	vec3 mi = min(a, b);
	float from = max(max(max(mi.x, mi.y), mi.z), 0.0);
	float to = min(length(at - eye), solid);
	float sum = 0.0;
	float n = steps;
	float shift = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
	if (to > from) {
		for (float i = 0.0; i < n; i += 1.0) { sum += lit(eye + ray * mix(from, to, (i + shift) / n)); }
		sum *= (to - from) / n;
	}
	ALBEDO = vec3(1.0, 0.84, 0.56);
	ALPHA = clamp(sum * strength, 0.0, 0.6);
}
"""
const DUST := """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled;
%s
varying float glow;
void vertex() {
	vec4 k = INSTANCE_CUSTOM;                     // four random numbers per speck
	vec3 p = MODEL_MATRIX[3].xyz + 0.16 * vec3(sin(TIME * (0.11 + 0.10 * k.x) + k.y * 40.0), sin(TIME * (0.09 + 0.08 * k.z) + k.x * 40.0), sin(TIME * (0.10 + 0.09 * k.y) + k.w * 40.0));
	glow = lit(p) * (0.6 + 0.4 * sin(TIME * (0.5 + k.w) + k.z * 30.0));
	float r = 0.007 + 0.008 * k.w;
	VERTEX = (VIEW_MATRIX * vec4(p, 1.0)).xyz + vec3(VERTEX.xy * r, 0.0);
	POSITION = PROJECTION_MATRIX * vec4(VERTEX, 1.0);
}
void fragment() {
	ALBEDO = vec3(1.0, 0.94, 0.80);
	ALPHA = clamp(glow * (1.0 - smoothstep(0.3, 1.0, length(UV * 2.0 - 1.0))) * strength * 2.6, 0.0, 0.9);
}
"""

func _stones() -> void:
	# round stand-ins for the stones of the pit (massan_furniture.py: four corners at 13.5, two between them), seen by the fire light only
	for k in 4:
		for t in [-0.36, 0.36, 1.0]:
			var p := Vector2(t * 13.5, 13.5 * 0.98).rotated(TAU * k / 4.0)
			var s := SphereMesh.new()
			s.radius = 3.7 if t == 1.0 else 2.7
			s.height = s.radius * 2.0
			var n := MeshInstance3D.new()
			n.mesh = s
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			n.layers = STONES
			n.position = _at(spec.fire[0] + p.x, spec.fire[2] + p.y, 2.4)
			world.add_child(n)

func _six(list: Array):                # a shader array of fixed length
	var l := list.duplicate()
	while l.size() < 6:
		l.append(l[0])
	return PackedVector3Array(l) if l[0] is Vector3 else PackedFloat32Array(l)

func _hole(w: Array) -> Vector3:      # middle of a window on the inner face of its wall, metres
	var b: Array = spec.inner
	var along: float = (w[1] + w[2]) / 2.0
	var up: float = (w[3] + w[4]) / 2.0
	return (_at(b[0] if w[0] == "W" else b[2], along, up) if w[0] in ["W", "E"] else _at(along, b[1] if w[0] == "N" else b[3], up)) / CELL

func _sunbeam(side: String, list: Array) -> void:
	# sunlight through the windows of one wall: soft patches on whatever they meet (ONE far lamp behind a painted mask, people and things throw shadows in it),
	# pale shafts in the air and dust in them.  The shutters hang in the upper half, the light comes in under them.   list = [window, strength]
	var into: Vector3 = {"N": Vector3(0, 0, 1), "S": Vector3(0, 0, -1), "W": Vector3(1, 0, 0), "E": Vector3(-1, 0, 0)}[side]
	var across := into.cross(Vector3.UP)
	var first: Array = list[0][0]
	var span := Vector2(first[2] - first[1], first[4] - first[3]) / 2.0 / CELL
	var holes: Array[Vector3] = []
	var parts: Array[float] = []
	var mid := Vector3.ZERO
	for e in list:
		holes.append(_hole(e[0]))
		parts.append(e[1])
		mid += holes[-1] / list.size()
	var wide := 0.0
	for h in holes:
		wide = maxf(wide, absf((h - mid).dot(across)))
	var way := (into + across * 0.16 + Vector3.DOWN * tan(deg_to_rad(SLOPE))).normalized()
	var lamp := SpotLight3D.new()
	var far := 9.0 + wide * 3.0
	lamp.light_color = Color(1.0, 0.92, 0.74)
	lamp.light_energy = 9.0
	lamp.spot_range = 60.0
	lamp.spot_attenuation = 0.0
	lamp.spot_angle = rad_to_deg(atan((wide + 1.45) / far))
	lamp.spot_angle_attenuation = 0.01
	lamp.shadow_enabled = true                 # the mask works only with it
	lamp.shadow_blur = 2.6
	lamp.shadow_caster_mask = 0xFFFFF & ~STONES & ~NO_BEAM
	lamp.visible = not light_off.has("lamp")
	add_child(lamp)
	lamp.look_at_from_position(mid - way * far, mid, Vector3.UP)
	var n := 192 if holes.size() == 1 else 256
	var img := Image.create(n, n, false, Image.FORMAT_RGB8)
	var t := tan(deg_to_rad(lamp.spot_angle))
	var bs := lamp.global_transform.basis
	var o := lamp.global_position
	for y in n:
		for x in n:
			var ray := (-bs.z + bs.x * t * ((x + 0.5) / n * 2.0 - 1.0) - bs.y * t * ((y + 0.5) / n * 2.0 - 1.0))
			var q := o + ray * ((mid - o).dot(into) / ray.dot(into)) - mid
			var v := q.y / span.y
			if absf(v) > 2.0:
				continue
			var k := 0.0
			for i in holes.size():
				var u := (q - (holes[i] - mid)).dot(across) / span.x
				k += parts[i] * exp(-2.0 * (u * u + pow((v + 0.25) / 0.85, 2.0)))      # no edge anywhere, only a bright middle
			k = clampf(k - 0.02, 0.0, 1.0)
			img.set_pixel(x, y, Color(k, k, k))
	img.generate_mipmaps()
	lamp.light_projector = ImageTexture.create_from_image(img)
	# the shafts: one box round all of them
	var ground := FLOOR / CELL
	var reach := (holes[0].y + span.y - ground) / -way.y
	var box := AABB(holes[0], Vector3.ZERO)
	for hole in holes:
		for su in [-1.0, 1.0]:
			for sv in [-1.0, 1.0]:
				var c: Vector3 = hole + across * span.x * su + Vector3.UP * span.y * sv
				box = box.expand(c).expand(c + way * reach + across * span.x * su * 0.8)
	var low := Vector3(box.position.x, ground, box.position.z)
	var size := box.end - low
	for code in [SHAFT, DUST]:
		var m := ShaderMaterial.new()
		m.shader = Shader.new()
		m.shader.code = code % BEAM_HEAD
		for e in [["holes", _six(holes)], ["parts", _six(parts)], ["count", holes.size()], ["way", way], ["into", into], ["span", span], ["bottom", ground], ["strength", BEAM]]:
			m.set_shader_parameter(e[0], e[1])
		if code == SHAFT:
			m.set_shader_parameter("low", low)
			m.set_shader_parameter("high", box.end)
			m.set_shader_parameter("steps", 9.0 if holes.size() == 1 else 14.0)
			var bm := BoxMesh.new()
			bm.size = size
			bm.material = m
			var mi := MeshInstance3D.new()
			mi.mesh = bm
			mi.position = low + size / 2.0
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.visible = not light_off.has("shaft")
			add_child(mi)
		else:
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_custom_data = true
			var qm := QuadMesh.new()
			qm.size = Vector2(2, 2)
			qm.material = m
			mm.mesh = qm
			mm.instance_count = 90 if holes.size() == 1 else 60 * holes.size()
			var r := RandomNumberGenerator.new()
			r.seed = 5
			for i in mm.instance_count:
				var at := holes[i % holes.size()] + across * span.x * r.randf_range(-0.9, 0.9) + Vector3.UP * span.y * r.randf_range(-0.9, 0.5) + way * r.randf_range(0.1, reach)
				mm.set_instance_transform(i, Transform3D(Basis.IDENTITY, at))
				mm.set_instance_custom_data(i, Color(r.randf(), r.randf(), r.randf(), r.randf()))
			var mi := MultiMeshInstance3D.new()
			mi.multimesh = mm
			mi.custom_aabb = AABB(low, size)
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.visible = not light_off.has("dust")
			add_child(mi)
		beams.append(m)
		beam_side.append(side)

func _turn_from_walls() -> void:
	# user 2026-12-22: in house A father and child stood with the face to the wall. The ROM gives them NE (orient 0); a sprite seen from
	# behind does not stand out, a 3D face against the logs does. Whoever looks at a wall or a high block right before him turns to the room.
	# Since 2026-12-27 only a WALL counts (nothing one can look over or work at: table, stove, counter), he turns by quarters like everybody in the original, and whoever a program of the story moves keeps the direction it gives him: the guests of the banquet
	# (85) had been turned askew from the table, the people of the castle from the one they speak to (user: 'figuren stehen falsch gedreht').
	var b: Array = spec.inner
	var mid := Vector2((b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0)
	var walled := func(d: Dictionary, way: Vector2) -> bool:
		var ahead := Vector2(d.pos.x, d.pos.y) + way * 20.0
		var t = _cell_top(ahead.x, ahead.y)
		return t == null or t > d.pos.z + 56.0 or not Rect2(b[0], b[1], b[2] - b[0], b[3] - b[1]).has_point(ahead)
	for d in npcs:
		if d.get("lie", false) or d.has("prog"): continue
		if not walled.call(d, Vector2(sin(d.face), cos(d.face))): continue
		var to := (mid - Vector2(d.pos.x, d.pos.y)).normalized()
		var best := -2.0
		var way := Vector2.ZERO
		for q in DIRS:
			if q.dot(to) > best and not walled.call(d, q):
				best = q.dot(to)
				way = q
		if way == Vector2.ZERO: continue
		d.face = atan2(way.x, way.y)
		if d.node: d.node.rotation.y = d.face

func _face_light() -> void:
	# user 2026-12-22: the steep room sun laid the shadow of hair and mane across the faces. A soft light from the eye's side, without
	# shadow and only on the figures (layer FIGURES), fills those halves; walls, floor and their shadows stay as they are.
	if light_off.has("face"):
		return
	var who: Array = [hero] + npcs.map(func(d): return d.node)
	for n in who:
		for m in _meshes(n):
			m.layers |= FIGURES
			# no cast shadows ON the figures (they still throw theirs on the floor): the mane / fringe shadow was the blotch on the faces;
			# the sun still shades them by its angle, so they keep their form
			for i in m.mesh.get_surface_count():
				var mat: Material = m.get_active_material(i)
				if mat is BaseMaterial3D:
					var own := mat.duplicate() as BaseMaterial3D
					own.disable_receive_shadows = true
					m.set_surface_override_material(i, own)
	var fill := DirectionalLight3D.new()
	fill.light_color = Color(1.0, 0.93, 0.84)
	fill.light_energy = FACE_LIGHT
	fill.shadow_enabled = false
	fill.light_cull_mask = FIGURES
	fill.rotation_degrees = Vector3(-12, 0, 0)          # from just above the eye
	cam.add_child(fill)

const FACE_LIGHT := 0.3

func _at(x: float, y: float, z: float) -> Vector3:
	return Vector3(x - ORIGIN.x, FLOOR + z, y - ORIGIN.y)

func _put(base: String, file: String, missing: Array) -> Node3D:
	var n := _model(base, {"file": file})
	if n == null:
		if not missing.has(file): missing.append(file)
		return null
	world.add_child(n)
	return n

func _meshes(n: Node) -> Array:
	var l := n.find_children("*", "MeshInstance3D", true, false)
	if n is MeshInstance3D: l.append(n)
	return l

func _build_room(base: String) -> Array:
	var missing := []
	var b: Array = spec.inner
	middle = _at((b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0, 14.0) / CELL
	var fl: Node3D = null
	if spec.shell != "":
		fl = _put(base, spec.shell + "_Floor.glb", missing)
	if fl: fl.position = _at(0, 0, 0)
	for k in spec.get("runs", []).size():      # the castle: rooms of any outline, every piece of wall fades for itself
		var r: Array = spec.runs[k]
		var x: float = r[1] if r[0] in ["W", "E"] else r[2]
		var y: float = r[1] if r[0] in ["N", "S"] else r[2]
		var e := {"parts": [], "seen": 1.0, "to": {"N": Vector3(0, 0, 1), "S": Vector3(0, 0, -1), "W": Vector3(1, 0, 0), "E": Vector3(-1, 0, 0)}[r[0]], "at": _at(x, y, 0) / CELL}
		walls["r%d" % k] = e
		var w: Node3D = _put(base, spec.shell + "_Run%02d.glb" % k, missing)
		if w == null: continue
		w.position = _at(0, 0, 0)
		for m in _meshes(w):
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			e.parts.append(m)
	for s in ["N", "W", "S", "E"] if not spec.has("runs") else []:
		var to: Vector3 = {"N": Vector3(0, 0, 1), "S": Vector3(0, 0, -1), "W": Vector3(1, 0, 0), "E": Vector3(-1, 0, 0)}[s]
		walls[s] = {"parts": [], "seen": 1.0, "to": to, "at": (_at(b[0], b[1], 0) if s in ["N", "W"] else _at(b[2], b[3], 0)) / CELL}
		var w: Node3D = _put(base, spec.shell + "_Wall" + s + ".glb", missing) if spec.shell != "" else null
		if w:
			w.position = _at(0, 0, 0)
			for m in _meshes(w):
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF     # the light must not change with the camera
				walls[s].parts.append(m)
				_window(m, s)
	if spec.has("hole") and spec.has("fall"): _build_below(base, int(spec.fall), 0.0, number, 0)
	if spec.has("out"):
		_build_doorway()
	for e in spec.pieces:
		if e.has("when") and not _flag(e.when) or e.has("until") and _flag(e.until): continue      # stands there only from / up to a point of the story
		var n := _put(base, e.file, missing)
		if n == null: continue
		n.position = _at(e.x, e.y, e.get("z", 0.0))
		n.rotation_degrees.y = e.yaw
		n.scale = Vector3.ONE * e.get("size", 1.0)
		if e.has("stretch"):
			n.scale = Vector3(e.stretch[0], e.stretch[1], e.stretch[2])
		if e.has("wall"):
			walls[e.wall].parts.append_array(_meshes(n))
		if not e.get("beam", true):     # user 2026-12-22: the books cut the window light into thin stripes on the floor
			for m in _meshes(n):
				m.layers = NO_BEAM
		if e.file.ends_with("Fire_Pit.glb"):
			for m in _meshes(n):
				m.layers = FIRE_ONLY
				for i in m.mesh.get_surface_count():
					var mat: Material = m.mesh.surface_get_material(i)
					if mat and mat.resource_name == "ember":
						mat = mat.duplicate()
						mat.emission_enabled = true
						mat.emission = Color(1.0, 0.30, 0.06)
						mat.emission_energy_multiplier = 3.2
						m.set_surface_override_material(i, mat)
	return missing

# The floors below an open hole (lighthouse of Ryuma; user 2026-12-25: 'sieht nicht nach Loch aus, wo man runterfallen kann'): the real rooms he falls into, seen through the hole only: what a line of sight would reach past its edge is left out
const BELOW := """
shader_type spatial;
render_mode cull_disabled;
uniform sampler2D pic : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D bumps : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 tint : source_color = vec4(1.0);
uniform vec4 hole;      // x, z from, x, z to in the world
uniform float top;
uniform float rough = 0.9;
uniform float bump = 0.0;
uniform float dim = 1.0;
varying vec3 at;
void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 eye = CAMERA_POSITION_WORLD;
	vec3 p = eye + (at - eye) * ((top - eye.y) / (at.y - eye.y));
	if (at.y > top - 0.02 || p.x < hole.x || p.z < hole.y || p.x > hole.z || p.z > hole.w) discard;
	vec3 c = texture(pic, UV).rgb * tint.rgb;
	float deep = clamp((top - at.y) / 12.0, 0.0, 1.0);
	ALBEDO = c * dim * mix(0.75, 0.45, deep);
	ROUGHNESS = rough;
	NORMAL_MAP = texture(bumps, UV).rgb;
	NORMAL_MAP_DEPTH = bump;
	EMISSION = c * dim * mix(0.30, 0.13, deep);
}
"""
static var below_code: Shader
func _build_below(base: String, n: int, low: float, from: int, floors: int) -> void:
	var f := FileAccess.get_file_as_string("res://rooms/room%d.json" % n)
	var s = JSON.parse_string(f) if f != "" else null
	if not s is Dictionary or floors > 1: return
	for w in s.ways:                          # how high the stairs of the lower room lead up to this one
		if int(w.room) == from and s.arrive.has("room%d" % from): low -= float(s.arrive["room%d" % from].z)
	if below_code == null:
		below_code = Shader.new()
		below_code.code = BELOW
	var files := [[s.shell + "_Floor.glb", {}]]
	for k in ["N", "W", "S", "E"]: files.append([s.shell + "_Wall%s.glb" % k, {}])
	for e in s.pieces: files.append([e.file, e])
	var a := _at(spec.hole[0] * 16.0, spec.hole[1] * 16.0, 0.0) / CELL
	var b := _at(spec.hole[2] * 16.0 + 16.0, spec.hole[3] * 16.0 + 16.0, 0.0) / CELL
	for q in files:
		var m := _model(base, {"file": q[0]})
		if m == null: continue
		world.add_child(m)
		var e: Dictionary = q[1]
		m.position = _at(e.get("x", 0.0), e.get("y", 0.0), low + e.get("z", 0.0))
		m.rotation_degrees.y = e.get("yaw", 0.0)
		m.scale = Vector3.ONE * e.get("size", 1.0)
		if e.has("stretch"): m.scale = Vector3(e.stretch[0], e.stretch[1], e.stretch[2])
		for g in _meshes(m):
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			for i in g.mesh.get_surface_count():
				var old: Material = g.get_active_material(i)
				var sm := ShaderMaterial.new()
				sm.shader = below_code
				sm.set_shader_parameter("hole", Vector4(a.x, a.z, b.x, b.z))
				sm.set_shader_parameter("top", a.y)
				sm.set_shader_parameter("dim", 1.0 - 0.35 * floors)
				if old is BaseMaterial3D:
					sm.set_shader_parameter("tint", old.albedo_color)
					if old.albedo_texture: sm.set_shader_parameter("pic", old.albedo_texture)
					sm.set_shader_parameter("rough", old.roughness)
					if old.normal_enabled and old.normal_texture:
						sm.set_shader_parameter("bumps", old.normal_texture)
						sm.set_shader_parameter("bump", old.normal_scale)
				g.set_surface_override_material(i, sm)
	if s.has("fall"): _build_below(base, int(s.fall), low, n, floors + 1)

const DAYLIGHT := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform float seen = 1.0;
void fragment() {
	// bright haze outside: white blue above, warm grass light below, soft at the edge
	ALBEDO = mix(vec3(0.62, 0.72, 0.86), vec3(0.66, 0.60, 0.38), smoothstep(0.45, 1.0, UV.y)) * 1.15;
	ALPHA = seen;
}
"""
var haze: ShaderMaterial

const OUTSIDE := """
shader_type spatial;
render_mode cull_disabled;
// leaves behind a window: drawn only where the eye looks at them through the opening, so nothing sticks out beside the wall
uniform vec4 colour : source_color;
uniform vec3 hole;      // middle of the opening, metres
uniform vec3 into;      // direction into the room
uniform vec2 span;      // half width, half height
void fragment() {
	vec3 at = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 eye = CAMERA_POSITION_WORLD;
	vec3 way = at - eye;
	vec3 p = eye + way * (dot(hole - eye, into) / dot(way, into)) - hole;
	if (abs(p.y) > span.y || abs(dot(p, cross(into, vec3(0.0, 1.0, 0.0)))) > span.x) { discard; }
	ALBEDO = colour.rgb;
	ROUGHNESS = 0.8;
}
"""

func _window(m: MeshInstance3D, side: String) -> void:
	for nr in spec.get("windows", []).size():
		var w: Array = spec.windows[nr]
		if w[0] != side: continue
		var c := _hole(w)
		for i in m.mesh.get_surface_count():
			var old := m.mesh.surface_get_material(i)
			if old and old.resource_name.begins_with("Window%d_leaf_" % nr):
				var sm := ShaderMaterial.new()
				sm.shader = Shader.new()
				sm.shader.code = OUTSIDE
				sm.set_shader_parameter("colour", [Color(0.17, 0.48, 0.15), Color(0.25, 0.59, 0.19), Color(0.11, 0.34, 0.12)][int(old.resource_name.substr(13, 1))])
				sm.set_shader_parameter("hole", c)
				sm.set_shader_parameter("into", walls[side].to)
				sm.set_shader_parameter("span", Vector2((w[2] - w[1]) / 2.0 + 1.0, (w[4] - w[3]) / 2.0 + 1.0) / CELL)
				m.set_surface_override_material(i, sm)

const Arrow := preload("res://stair_arrow.gd")
var stair_arrows: Array = []             # [node, flag that opens the stair or ""]
func _open_arrows() -> void:
	for q in stair_arrows: if q[1] != "": q[0].visible = _flag(q[1])
func _build_doorway() -> void:
	# daylight in the door opening, seen only from inside (it belongs to the wall with the door)
	if spec.out.has("at"): return            # up a rope (663): no door
	var o: Array = spec.out.rect
	var to := Vector2(spec.out.dir[0], spec.out.dir[1])
	var side: String = {Vector2(1, 0): "E", Vector2(-1, 0): "W", Vector2(0, 1): "S", Vector2(0, -1): "N"}[to]
	var q := QuadMesh.new()
	q.size = Vector2(22.0, 38.0)
	haze = ShaderMaterial.new()
	haze.shader = Shader.new()
	haze.shader.code = DAYLIGHT
	q.material = haze
	var n := MeshInstance3D.new()
	n.mesh = q
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	world.add_child(n)
	var b: Array = spec.inner
	var x: float = (b[2] if to.x > 0 else b[0]) + to.x * 9.5 if to.x != 0 else o[0] + o[2] / 2.0
	var y: float = (b[3] if to.y > 0 else b[1]) + to.y * 9.5 if to.y != 0 else o[1] + o[3] / 2.0
	n.position = _at(x, y, 18.5)
	n.rotation.y = atan2(to.x, to.y)
	if spec.has("runs"):
		side = "r%d" % int(spec.out.run)
		var line: float = spec.runs[int(spec.out.run)][1]
		n.position = _at(line + to.x * 9.5 if to.x != 0 else x, line + to.y * 9.5 if to.y != 0 else y, float(spec.out.z[0]) + 8.0 + 22.5)
		q.size = Vector2(33.0, 46.0)
	walls[side].haze = n

func _ready() -> void:
	_take_journey()
	number = int(journey.get("room", 593))
	if OS.get_environment("LANDSTALKER_GODOT_ROOM") != "" and not journey.has("room"):   # test aid: this room when room.tscn is started directly
		number = int(OS.get_environment("LANDSTALKER_GODOT_ROOM"))
	spec = JSON.parse_string(FileAccess.get_file_as_string("res://rooms/room%d.json" % number))
	_fit_spec()
	var extra := OS.get_environment("LANDSTALKER_GODOT_EXTRA")    # test aid: a JSON file {"pieces": [...], "only": true} with more things for this room (only = without its own), to look at new models
	if extra != "":
		var more: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(extra))
		spec.pieces = more.pieces if more.get("only", false) else spec.pieces + more.pieces
	detail_mode = "near" if detail_mode == "" else detail_mode
	_parse_shot()
	world = Node3D.new()
	world.scale = Vector3.ONE / CELL
	add_child(world)
	_build_light()
	var base: String = preload("res://where.gd").assets()
	var missing := _build_room(base)
	if spec.has("view"): _build_view(base)
	var cells_path := base.path_join("rooms/room%d_cells.json" % number)
	if FileAccess.file_exists(cells_path):
		for c in JSON.parse_string(FileAccess.get_file_as_string(cells_path)).cells:
			cells[Vector2i(int(c[0]), int(c[1]))] = [int(c[2]) * 16.0 - spec.get("lower", 0.0), int(c[3]) != 0]      # lower = height of an upper floor
	else:
		missing.append(cells_path)
	if spec.has("hole") and spec.has("fall"):      # the open shaft: he falls into the room below
		for x in range(int(spec.hole[0]), int(spec.hole[2]) + 1):
			for y in range(int(spec.hole[1]), int(spec.hole[3]) + 1):
				cells[Vector2i(x, y)] = [-400.0, false]
	for c in spec.get("solid", []):          # things that are entities in the original (chest, vase): cell x, y, height
		cells[Vector2i(int(c[0]), int(c[1]))] = [float(c[2]), true]
	# Nigel: the same steps as in massan.gd's _ready
	if OS.get_environment("LANDSTALKER_GODOT_NIGEL") != "":
		nigel = "nigel_study/%s/Nigel.glb" % OS.get_environment("LANDSTALKER_GODOT_NIGEL")
	hero = _model(base, {"file": nigel})
	world.add_child(hero)
	hero_ap = _find_player(hero)
	for c in hero_ap.get_animation_list():
		hero_ap.get_animation(c).loop_mode = Animation.LOOP_NONE if c in ONCE else Animation.LOOP_LINEAR
	for c in ["Jump", "LeapL", "LeapR"]:
		_flatten_jump(hero_ap.get_animation(c) if hero_ap.has_animation(c) else null)
	hero_ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	_setup_upper()
	_setup_friday(base)
	_parse_input_script()
	testing = shot.has("file") or not script_steps.is_empty()
	if shot.has("file"):
		Engine.max_physics_steps_per_frame = 1
	yaw = 45.0                            # the side the original looks from
	pitch = -32.0
	dist = spec.get("dist", 15.5)
	if shot.has("file"):
		var p := OS.get_environment("LANDSTALKER_GODOT_SHOT").split(",")
		if p.size() > 2: yaw = float(p[2])
		if p.size() > 3: pitch = float(p[3])
		if p.size() > 4: dist = float(p[4])
	cam = Camera3D.new()
	cam.fov = 40.0
	cam.near = 0.05
	cam.far = 200.0 if not spec.has("view") else 600.0
	add_child(cam)
	_build_ui(missing, base)
	help = label
	help.visible = false                  # user 2026-12-22: no help text in Massan; Select / H shows it
	_setup_arc(base)
	talk_table = {}
	for k in spec.get("talk", {}):
		talk_table[int(k)] = spec.talk[k]
	_setup_npcs(base, cells_path)
	_setup_story(base, version if version > 0 else number)
	_turn_from_walls()
	if number == 593 and not journey.get("wake", false) and (journey.get("up", false) or _flag("0.7")):
		# After the vigil they face into the room, including on later visits.
		for d in npcs:
			if d.get("talk", -1) not in [0, 1]: continue
			d.face = atan2(96.0 - d.pos.x, 112.0 - d.pos.y)
			if d.node: d.node.rotation.y = d.face
	_face_light()
	_setup_audio(base)
	_setup_talk()
	_setup_chests(base, missing)
	ladders = [spec.ladder] if spec.has("ladder") else []
	var i: Dictionary = spec.get("arrive", {}).get(journey.get("from", ""), spec.in)      # from another room (stairs) or through the door
	_arrive(Vector2(i.at[0], i.at[1]), Vector2(i.dir[0], i.dir[1]), int(i.passes))
	pos.z = i.get("z", 0.0)
	if number == 593 and (journey.get("wake", false) or OS.get_environment("LANDSTALKER_GODOT_WAKE") != "" and not journey.has("up")): _start_wake()      # test aid: starts with him in the bed
	elif journey.get("up", false):            # out of bed
		_arrive(Vector2(88, 72), Vector2(0, 1), 0)
		_friday_is_out()
		friday_out = true                  # now she flies home into the pack
	if journey.has("fall"):                    # from above, at the same place of the map
		_arrive(Vector2(journey.fall[0], journey.fall[1]), Vector2(0, 1), 0)
		pos.z = 150.0
		grounded = false
	prev_pos = pos
	cam_z = pos.z
	_place_hero()
	target = _hero_point()
	var s := OS.get_environment("LANDSTALKER_GODOT_START")
	if s != "" and not journey.has("room"):
		pos = Vector3(float(s.get_slice(",", 0)) * 16 + 8, float(s.get_slice(",", 1)) * 16 + 8, float(s.get_slice(",", 2)) if s.get_slice_count(",") > 2 else 0.0)      # "x,y" or "x,y,height"
		cam_z = pos.z
		prev_pos = pos
		walk_left = 0
		dark = 0.0
		target = _hero_point()
	_update_camera()
	for w in walls.values():
		w.seen = 1.0 if _wanted(w) else 0.0
	_show_walls(0.0)
	_update_label()
	for q in Arrow.places(number): stair_arrows.append([Arrow.put(world, _at(q[0], q[1], float(q[2]) + (Arrow.UP if int(q[3]) > 0 else Arrow.DOWN)), int(q[3]) > 0), str(q[4]) if q.size() > 4 else ""])
	_open_arrows()
	_ready_walls()
	print("room %d: %d pieces, %d missing, %d people, in after %d ms" % [number, spec.pieces.size(), missing.size(), npcs.size(), Time.get_ticks_msec()])

# ---- chests ------------------------------------------------------------------------------------------------------------
var opened_now: Chest = null           # a chest whose lid is going up: its content is taken as soon as it is open

func _chest_key(i: int) -> String:
	return "%d/%d" % [number, i]

func _setup_chests(base: String, missing: Array) -> void:
	var known: Dictionary = journey.get("chests", {})
	for e in spec.get("chests", []):
		var parts := []
		for file in ["massan_household/Chest.glb", "massan_household/Chest_Lid.glb", ITEMS[e.item].file]:
			var n := _model(base, {"file": file})
			if n == null:
				missing.append(file)
				n = Node3D.new()
			parts.append(n)
		var c := Chest.new()
		world.add_child(c)
		var was: String = known.get(_chest_key(chests.size()), "")
		c.setup(parts[0], parts[1], parts[2], e.item, was == "empty", was == "open")
		c.position = _at(e.x, e.y, e.get("z", 0.0))
		c.rotation_degrees.y = e.yaw
		c.set_meta("at", Vector2(e.x, e.y))
		c.set_meta("z", float(e.get("z", 0.0)))
		chests.append(c)
		texts["found_" + e.item] = {"t": ITEMS[e.item].text}
	for e in spec.get("take", []):         # a thing that lies about without a chest: X takes it like the content of one
		var n := _model(base, {"file": e.file})
		if n == null:
			missing.append(e.file)
			continue
		var c := Chest.new()
		world.add_child(c)
		c.setup_bare(n, e.item, known.get(_chest_key(chests.size()), "") == "empty")
		c.position = _at(e.x, e.y, e.get("z", 0.0))
		c.rotation_degrees.y = e.yaw
		c.set_meta("at", Vector2(e.x, e.y))
		c.set_meta("z", float(e.get("z", 0.0)))
		chests.append(c)
		texts["found_" + e.item] = {"t": ITEMS[e.item].text}
	var w := base.path_join("sounds/found.wav")          # the piece of the original ($05), tools/game_sounds.py
	if not chests.is_empty() and FileAccess.file_exists(w):
		var pl := AudioStreamPlayer.new()
		pl.stream = _wav(w)
		pl.volume_db = -2.0
		add_child(pl)
		sfx["found"] = pl

func _chest_ahead() -> Chest:
	var front := Vector2(pos.x, pos.y) + Vector2(sin(facing), cos(facing)) * 16.0
	for c in chests:
		var d: Vector2 = c.get_meta("at") - front
		if c.state != "empty" and absf(d.x) < 14.0 and absf(d.y) < 14.0 and absf(pos.z - c.get_meta("z")) < (36.0 if c.bare else 8.0) and grounded:
			return c
	return null

func _person_ahead() -> bool:             # X does not draw the sword in front of a chest
	return _chest_ahead() != null or super()

func _try_talk() -> void:
	var c := _chest_ahead()
	if c == null:
		super()
	elif c.state == "closed":
		c.open()
		_remember(c, "open")
		opened_now = c                    # user 2026-12-22: the thing is his as soon as the lid is up, no second X
	elif c.state == "open":
		_take(c)

func _take(c: Chest) -> void:
		taking = c
		var p := _at(pos.x, pos.y, pos.z + 38.0)
		c.take(p)
		_play("found")
		hush = 130
		talk_npc = {}
		talk_entry = {"lines": ["found_" + c.item]}
		talk_queue = talk_entry.lines.duplicate()
		talk_asked = false
		_next_message()

func _remember(c: Chest, how: String) -> void:
	if not journey.has("chests"):
		journey.chests = {}
	journey.chests[_chest_key(chests.find(c))] = how

func _update_chests() -> void:
	for c in chests:
		c.step()
	if opened_now != null and opened_now.state != "opening":
		if opened_now.state == "open" and talk_mode == "" and taking == null:
			_take(opened_now)
		opened_now = null
	if taking != null and talk_mode == "" and taking.state == "shown":
		taking.done()
		_remember(taking, "empty")
		if taking.item == "life_stock":
			journey.life = journey.get("life", 0) + 1        # one more heart, filled (HUD of place.gd)
			if journey.has("hearts"):
				journey.hearts = float(journey.hearts) + 1.0
		else:
			if not journey.has("bag"):
				journey.bag = {}
			journey.bag[taking.item] = journey.bag.get(taking.item, 0) + 1
		print("room %d: took %s, bag %s, life stocks %d" % [number, taking.item, journey.get("bag", {}), journey.get("life", 0)])
		taking = null
	if hush > 0:
		hush -= 1
		if music:
			music.volume_db = lerpf(music.volume_db, -60.0, smoothstep(0.0, 25.0, float(hush)))

func _play(name: String) -> void:
	if name == "talk" and talk_npc.is_empty():
		return                             # nobody speaks: no voice under the message of a chest
	super(name)

func _fit_spec() -> void:                # castle.gd
	pass

func _pack() -> Dictionary:
	var j := super()
	j.from = "room%d" % number + twin
	j.erase("wake")
	j.erase("up")
	if to_up:
		j.up = true
		j.room = 593
	if to_room != 0:
		j.room = to_room
	if to_dun >= 0: j.dun = Areas.variant(_rooms(), to_dun, _flag)
	if falling: j.fall = [pos.x, pos.y]
	if spec.has("town"):                  # back into the town outside (route.gd)
		j.out = int(spec.town)
	if to_room == 0 and to_dun < 0 and spec.get("out", {}).has("at"): j.at = spec.out.at      # he comes up beside the well (663)
	j.hearts = journey.get("hearts", 4.0)
	if journey.has("world_door"): j.world_door = journey.world_door      # he came from an own world (worlds/world_play.gd)
	return j

# ---- the swords that take a charge, in houses and in the castle too (user 2026-12-27: there he wore the plain sword and the gauge stood still): as training.gd _fire_works, without enemies ----
var blaze: Node3D
var blaze_for := ""
var great_cut := false                    # this stroke has the whole charge
var was_cut := false
func _sword_glows() -> void:
	var kinds: Dictionary = load("res://training.gd").get_script_constant_map().KINDS_OF_SWORD
	var mine := str(journey.get("sword", ""))
	var on := kinds.has(mine)
	if hero == null or blaze == null and not on: return
	if blaze == null:
		blaze = preload("res://fire.gd").new()
		world.add_child(blaze)
	if blaze_for != mine + worn:
		blaze_for = mine + worn
		if on: blaze.be(kinds[mine][0])
		blaze.dress(hero, on)
	var full := 12800
	var cutting := _swinging() or stab_f >= 0.0
	if on and cutting and (not was_cut or swing_tick == 1 or stab_f == 0.0):
		great_cut = int(journey.get("charge", 0)) >= full
		if int(journey.get("golden", 0)) <= 0: journey.charge = 0
	was_cut = cutting
	if on and talk_mode == "" and not cutting:
		if int(journey.get("golden", 0)) > 0:
			journey.golden = int(journey.golden) - 1
			journey.charge = full
		else: journey.charge = mini(full, int(journey.get("charge", 0)) + {"venus_stone": 96, "saturn_stone": 64}.get(journey.get("ring", ""), 32))
	var swings: bool = stab_f >= 6.0 and stab_f < 18.0 or cut != "" and stab_f < 0.0 and cut_f > CUTS[cut]["arc"].x - 1.0 and cut_f < CUTS[cut]["arc"].y
	blaze.tick(skel, on and hero.visible, on and int(journey.get("charge", 0)) >= full, swings or sword != "" and not cutting, swings and not sword_away, on and cutting and great_cut)
	blaze.step()

func _tint_arc(mi: MeshInstance3D) -> void:
	preload("res://wardrobe.gd").tint_stroke(mi, journey.get("sword", ""), great_cut)

# who waits for his part of a scene outside the walls (Ludwig in 85, Ink and Wally in 98) is not seen there, only once he comes in
func _waits_outside() -> void:
	var b: Array = spec.get("inner", [])
	if b.size() < 4: return
	for d in people:
		if d.get("ghost", false) or not d.has("node") or not is_instance_valid(d.node): continue
		var out := not Rect2(b[0] - 12.0, b[1] - 12.0, b[2] - b[0] + 24.0, b[3] - b[1] + 24.0).has_point(Vector2(d.pos.x, d.pos.y))
		if out and not d.has("unseen") and d.node.visible: d.unseen = true
		if d.has("unseen"):
			d.node.visible = not out
			if not out: d.erase("unseen")

func _physics_process(dt: float) -> void:
	_sword_glows()
	super(dt)
	_waits_outside()
	_update_wake()
	_update_chests()
	_fall_through()
	if not stair_arrows.is_empty(): _open_arrows()
	var inside := false
	for w in ([spec.out] if spec.has("out") else []) + spec.get("ways", []):      # the door, stairs to another room
		if w.has("flag") and not _flag(w.flag): continue      # shut until then
		var r: Array = w.rect
		var z: Array = w.get("z", [-4.0, 8.0])
		if Rect2(r[0], r[1], r[2], r[3]).has_point(Vector2(pos.x, pos.y)) and pos.z >= z[0] and pos.z <= z[1]:
			inside = true
			if armed and leaving == "" and walk_left == 0:
				to_room = int(w.get("room", 0))
				twin = w.get("twin", "")      # two doors between the same rooms (the galleries of the castle)
				if w.has("dun"):              # stairs down into a room of dungeon.gd
					if not Areas.built(_rooms(), int(w.dun)): continue
					to_dun = int(w.dun)
					_leave(Areas.scene(to_dun), Vector2(w.dir[0], w.dir[1]))
					continue
				var fought: int = Areas.played(_rooms(), to_room, _flag)
				if fought > 0:
					to_room = 0
					to_dun = fought
					_leave(Areas.scene(fought), Vector2(w.dir[0], w.dir[1]))
					continue
				_leave("res://room.tscn" if to_room != 0 else "res://worlds/world_play.tscn" if journey.has("world_door") else w.scene, Vector2(w.dir[0], w.dir[1]))      # a house of an own world: back into it (2027-01-02)
	if not inside:
		armed = true

var falling := false
func _leave_sound() -> String:
	return "fall" if falling else super()

func _fall_through() -> void:
	if spec.has("fall") and pos.z < -40.0 and leaving == "":
		falling = true
		to_room = int(spec.fall)
		_leave("res://room.tscn", Vector2.ZERO)

# the town below the lantern room (user 2026-12-24: 'wenn man ganz oben ist, sollte man auf Ryuma runtersehen koennen ... statt der ganze Leuchtturm'): the outdoor room as it is walked on, so much larger that
# its lighthouse has the size of this room, its lantern floor under our feet; without people, enemies and shadows
const Lookout := preload("res://lookout.gd")
var lookout: Node3D
func _build_view(base: String) -> void:
	var v: Dictionary = spec.view
	if Lookout.there(base, int(v.out)):      # the island as it is outdoors now
		lookout = Lookout.open(self, base, v)
		for we in find_children("*", "WorldEnvironment", false, false):
			we.environment.background_mode = Environment.BG_CANVAS
			we.environment.background_canvas_max_layer = -20
			we.environment.fog_enabled = false
		return
	var f := base.path_join("rooms/out%d.json" % int(v.out))
	if not FileAccess.file_exists(f):
		return
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(f))
	var town := Node3D.new()
	world.add_child(town)
	town.scale = Vector3.ONE * float(v.size)
	town.position = _at(v.middle[0], v.middle[1], 0.0) - Vector3(v.at[0], v.at[2], v.at[1]) * float(v.size)
	var list: Array = [["outdoor_ground/Out%d.glb" % int(d.ground_of), 0, 0, 0, 0, 1]] + d.items
	for i in list:
		var file: String = i[0]
		if file.get_file().begins_with(v.instead):
			file = v.trunk
		var n := _model(base, {"file": file})
		if n == null:
			continue
		n.position = Vector3(i[1], i[3], i[2])
		n.rotation_degrees.y = i[4]
		n.scale = Vector3.ONE * float(i[5])
		town.add_child(n)
		for m in _meshes(n):
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	print("room %d: %d things of room %d below" % [number, list.size(), int(v.out)])

func _hero_point() -> Vector3:
	# a small room: the picture stays near its middle and follows Nigel only a third of the way (large rooms: "still" in the JSON is smaller)
	return super().lerp(middle + Vector3(0, cam_z / CELL, 0) * 0.5, spec.get("still", 0.65))

func _wanted(w: Dictionary) -> bool:
	if spec.has("behind") and w.has("to") and pos.y < float(spec.behind) and w.to.z > 0.5: return false      # 666: he is in the passage behind the north wall
	return (cam.global_position - w.at).dot(w.to) > 0.0

func _drawn_walls() -> Array: return walls.values()      # massan.gd _blade_wall
func _show_walls(dt: float) -> void:
	for w in walls.values():
		w.seen = move_toward(w.seen, 1.0 if _wanted(w) else 0.0, dt * FADE_WALL)
		for m in w.parts:
			m.visible = w.seen > 0.01
			m.transparency = 1.0 - smoothstep(0.0, 1.0, w.seen)
		if w.has("haze"):
			w.haze.visible = w.seen > 0.01
			haze.set_shader_parameter("seen", smoothstep(0.0, 1.0, w.seen))

func _process(dt: float) -> void:
	super(dt)
	if lookout: lookout.follow(cam)
	if falling and hero: hero.visible = pos.z > -90.0      # out of sight below, else he comes out again under the near edge of the floor
	_show_walls(dt)
	if fire:
		fire_t += dt
		var f := 1.0 + 0.09 * sin(fire_t * 7.3) + 0.07 * sin(fire_t * 11.9 + 1.0) + 0.04 * sin(fire_t * 23.0 + 2.0)
		fire.light_energy = FIRE * f
		embers.light_energy = 2.4 * f
		fire.position = _at(spec.fire[0], spec.fire[2], spec.fire[1]) + Vector3(sin(fire_t * 5.1), 0.6 * sin(fire_t * 6.7), cos(fire_t * 4.3)) * 0.35   # the shadows breathe a little
	for i in beams.size():
		beams[i].set_shader_parameter("strength", BEAM * lerpf(0.3, 1.0, walls[beam_side[i]].seen))

func _update_label() -> void:
	super()
	if label and label.text != "":
		label.text = "%s\n" % spec.title + label.text.get_slice("\n", 1) + "\n" + label.text.get_slice("\n", 2)

const TUNES := {5: [597, 607, 613, 699, 721, 736], 6: [604, 605, 606, 608, 609], 2: [477, 491, 499, 516, 517, 526, 527], 12: [713, 715, 717, 719, 722, 724], 14: [740, 741, 742, 743, 744, 745, 746, 747, 748, 749], 1: [480], 9: [51]}      # music byte of the houses in the ROM (all compared 2026-12-27)
func _music_piece() -> String:              # churches, Gumi, lonely huts, Verla under the soldiers, Kazalt, Helga, throne room; the castle, all others = the towns
	for k in TUNES: if (version if version > 0 else number) in TUNES[k]: return _piece_of(k)
	return _piece_of(0 if spec.get("shell", "").begins_with("castle_rooms") else 3)

# ---- waking up in the mayor's house (593, scenes 28 and 29 of the original): he lies in the bed, Friday sits over him, the mayor comes to the foot of the bed -------------------------------
var wake_t := -1
# Rest on the collision surface. Even half a unit above it triggers a landing each pass.
const BED := Vector3(67.5, 48.5, 16)
const WATCH := Vector3(-2, 11, 13)     # she hovers over the edge of the bed
const HEALS := 256                     # pass of the scene at which her magic begins (sub_1584A after the last words)
# The blanket is lower than the collision surface, with raised straw under his head.
func _place_hero(dt: float = 1.0) -> void:
	super(dt)
	if wake_t >= 0 and hero: hero.position.y -= 2.3

func _pose_hero() -> void:
	super()
	if wake_t >= 0 and clip == "Sleep":
		_pitch_limb(skel.find_bone("Body"), 0.28)

func _start_wake() -> void:
	wake_t = 0
	held = true
	lying = "Sleep"
	pos = BED
	prev_pos = pos
	walk_left = 0
	facing = PI / 2
	cam_scene = Vector2(30, -40)
	cam_near = 6.0
	hover_at = BED + WATCH
	_friday_is_out()                      # she stays outside until she has healed him (original: FridayAnimation 2 = $21 all the time; user 2026-12-24)

func _update_wake() -> void:
	if wake_t < 0 or talk_mode != "" or leaving != "":
		return
	pos = BED
	prev_pos = pos
	grounded = true
	wake_t += 1
	var mayor := {}
	for d in npcs:
		if d.get("talk", -1) == 0: mayor = d
		if wake_t < 176: d.face = PI if d.get("talk", -1) == 0 else PI + 0.4      # both look at the bed
	if wake_t == 130: _scene(28, {})
	elif wake_t == 170: _scene(128, {})
	elif wake_t > 175 and wake_t <= 235 and not mayor.is_empty():      # two steps back and two to the bed
		var k := wake_t - 175
		mayor.pos += Vector3(0, 0.55, 0) if k <= 30 else Vector3(0.55, 0, 0)
		mayor.face = 0.0 if k <= 30 else PI / 2 if k < 58 else PI
	elif wake_t == 250:
		_scene(29, mayor)
	elif wake_t == HEALS:
		hover_at = BED + WATCH + Vector3(6, -5, 4)
		_heal_magic(BED + Vector3(-6, 0, 4))
	elif wake_t == HEALS + int(MAGIC_LONG) + 20:
		_set_flag("0.7")
		_set_flag("0.4")
		to_up = true
		_leave("res://room.tscn", Vector2.ZERO)
		walk_left = 0

var to_up := false
