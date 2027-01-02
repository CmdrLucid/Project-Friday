extends "res://forms_fx.gd"
# FIRE OF THE BOSSES (user 2027-01-02: Ifrit 'sollte auch wirklich brennen' and is a ball of fire when he changes his place; Gola's breath 'sollte mehr nach Feuer ausschauen', the glowing balls were no threat).
# The same tongues of flame as the breath of Nigel's dragon (forms_fx.gd puff 0), here without a figure of its own: a room makes one, hangs it below itself and says with `each` what burns, once per pass.
#   flames = Flames.new(); add_child(flames); flames.begin(world, ground, Callable)
#   burn(body, much)         a figure whose skin burns, body = skin_of(model)        comet(shot, big)   a shot of mir.gd _fire turned into a flying mass of fire (what hits stays shot.pos)
#   jet(from, to, n, full, far)   breath out of a mouth, per pass                          burst(at, n, big)  it flares up                  ball_of(parent)    Ifrit's ball with his face
# Places are global here, lengths units of the height map.
var ground := -1e5
var each := Callable()
var lights: Array = []
var shots: Array = []                   # {s, was, big, t}

# The cloudy noise is read from a small picture made once, not reckoned anew for every point (12 to 16 rounds of it each): many flames lie over one another, and the breath cost 15 of 66 pictures a second (Deck, 2027-01-02)
const CLOUD := """
uniform sampler2D cloud : filter_linear_mipmap, repeat_enable;
float fbm(vec2 p) { return textureLod(cloud, p / 16.0, 0.0).r; }
"""
static var cloud: ImageTexture
static func _clouded(m: ShaderMaterial) -> ShaderMaterial:
	if cloud == null:
		var n := FastNoiseLite.new()
		n.noise_type = FastNoiseLite.TYPE_VALUE
		n.fractal_type = FastNoiseLite.FRACTAL_FBM
		n.fractal_octaves = 4
		n.fractal_lacunarity = 2.0
		n.frequency = 1.0 / 16.0           # 256 points = 16 units of fire.gd's fbm
		n.seed = 4
		var i := n.get_seamless_image(256, 256, false, false, 0.15, false)
		cloud = ImageTexture.create_from_image(i)
	m.set_shader_parameter("cloud", cloud)
	return m

const SKIN := """
uniform float strong = 1.0;
uniform float unit = 16.0;
void fragment() {                      // fire runs up over his skin, his outline glows
	vec3 w = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz * unit;
	vec2 p = vec2((w.x - w.z) * 0.11, w.y * 0.075 - TIME * 1.5);
	float n = fbm(p + 1.3 * vec2(fbm(p * 1.3 + 3.0), fbm(p * 1.2 + 8.0)));
	float rim = pow(1.0 - clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0), 2.2);
	float h = smoothstep(0.50, 0.80, n);
	ALBEDO = fire(0.18 + h * 0.60 + rim * 0.35);
	ALPHA = clamp(h * 0.42 + rim * (0.25 + 0.75 * n), 0.0, 1.0) * strong;
}
"""
const BALL := """
shader_type spatial;
render_mode unshaded, fog_disabled, cull_back, shadows_disabled;
uniform float face = 1.0;             // 0 = only a ball of fire (shots)
varying vec3 q;
%s
float n3(vec3 p) { return fbm(p.xy * 1.9 + p.z * 1.7) * 0.5 + fbm(p.zy * 1.7 - p.x * 1.9 + 7.0) * 0.5; }
void vertex() {                        // the crown and the back of the ball flicker, the face keeps its shape
	q = normalize(VERTEX);
	float lick = n3(q * 1.5 + vec3(0.0, -TIME * 2.1, 0.0));
	float loose = smoothstep(-0.2, 1.0, q.y) * 0.9 + smoothstep(0.1, 1.0, -q.z) * 0.7 + 0.12;
	VERTEX *= 1.0 + loose * (lick - 0.42) * mix(0.50, 0.95, face);
}
void fragment() {
	float n = n3(q * 1.35 + vec3(0.0, -TIME * 0.95, TIME * 0.2));
	float fine = n3(q * 3.3 + vec3(3.0, -TIME * 1.7, 0.0));
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 1.5);
	float heat = 0.66 + (n - 0.5) * 2.0 + (fine - 0.5) * 1.3 - rim * 0.60;
	if (face > 0.5 && q.z > 0.0) {       // his face as in the drawing: a dark mask in the glow, eyes and mouth burn in it
		vec2 p = q.xy + vec2(fine - 0.5, n - 0.5) * 0.10;
		vec2 m = vec2(abs(p.x), p.y);
		float mask = 1.0 - smoothstep(0.62, 1.10, length((p - vec2(0.0, -0.04)) / vec2(0.66, 0.58)) + (fine - 0.5) * 0.9);
		mask = max(mask, (1.0 - smoothstep(0.05, 0.13, abs(m.y - 0.24 - (m.x - 0.20) * 0.85))) * smoothstep(0.08, 0.16, m.x) * (1.0 - smoothstep(0.46, 0.66, m.x)));      // brows that run up into horns
		heat = mix(heat, 0.02 + 0.30 * smoothstep(0.50, 0.75, fine), mask * smoothstep(0.10, 0.40, q.z));
		vec2 e = m - vec2(0.25, 0.06);
		float eye = (1.0 - smoothstep(0.75, 1.15, length(e / vec2(0.155, 0.105)))) * smoothstep(0.02, -0.03, e.y - e.x * 0.75);      // slits, their inner corners low
		float line = abs(m.y + 0.33 - m.x * m.x * 0.9 - (abs(fract(m.x * 5.0) - 0.5) - 0.25) * 0.13);
		float mouth = (1.0 - smoothstep(0.020, 0.060, line)) * (1.0 - smoothstep(0.26, 0.36, m.x));
		heat = mix(heat, 1.16, max(eye, mouth * 0.85) * smoothstep(0.2, 0.5, q.z));
	}
	vec3 c = fire(clamp(heat, 0.0, 1.16));
	ALBEDO = c;
}
"""
static var skins: Shader
static var puffs: Shader
static var balls: Shader

func begin(w: Node3D, low: float, what: Callable) -> void:
	who = w
	kind = "dragon"
	size_ = w.global_transform.basis.get_scale().y
	ground = low
	each = what
	lamp.light_color = Color(1.0, 0.50, 0.18)
	if puffs == null:
		puffs = Shader.new()
		puffs.code = (Fire.MODE % "blend_premul_alpha").replace("unshaded,", "unshaded, fog_disabled,") + CLOUD + Fire.FIRE_COLOR + PUFF.replace("	float r = length(q);\n", "	float r = length(q);\n	if (r > 1.0) discard;\n")
	for c in get_children():
		if c is MultiMeshInstance3D:
			c.material_override = ShaderMaterial.new()
			c.material_override.shader = puffs
			c.material_override.render_priority = 4
			_clouded(c.material_override)
	process_physics_priority = 10        # after the room: its bosses stand where they are in this pass
	for n in ["dragon_fire", "dragon_inhale", "dragon_roar", "dragon_appear"]: _heard(n)

func _floor() -> float: return ground

func _physics_process(_dt: float) -> void:
	if who == null or not is_instance_valid(who): return
	for l in lights:                       # out by itself when nobody feeds it any more
		l.light_energy *= 0.86
		l.visible = l.light_energy > 0.02
	if each.is_valid(): each.call()
	_fly()
	_tick()

# ---- a figure that burns ----------------------------------------------------------------------------------------------------
# points of its skin, each held by the bone that carries it most: [bone, place, way out of the skin]; `no` leaves some out (his face stays free)
func skin_of(model: Node3D, no := Callable(), n := 220) -> Dictionary:
	var m: MeshInstance3D = model.find_children("*", "MeshInstance3D", true, false)[0]
	var sk: Skeleton3D = model.find_children("*", "Skeleton3D", true, false)[0]
	var a := m.mesh.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var out: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
	var b = a[Mesh.ARRAY_BONES]
	var w = a[Mesh.ARRAY_WEIGHTS]
	var per: int = b.size() / v.size()
	var points: Array = []
	for i in n * 3:
		if points.size() >= n: break
		var j := chance.randi_range(0, v.size() - 1)
		var most := j * per
		for k in per: if w[j * per + k] > w[most]: most = j * per + k
		var bind := int(b[most])
		var bone := m.skin.get_bind_bone(bind)
		if bone < 0: bone = sk.find_bone(m.skin.get_bind_name(bind))
		if no.is_valid() and no.call(sk.get_bone_name(bone), v[j], out[j]): continue
		var t := m.skin.get_bind_pose(bind)
		points.append([bone, t * v[j], (t.basis * out[j]).normalized()])
	if skins == null:
		skins = Shader.new()
		skins.code = (Fire.MODE % "blend_add").replace("cull_disabled", "cull_back") + CLOUD + Fire.FIRE_COLOR + SKIN
	var look := ShaderMaterial.new()
	look.shader = skins
	_clouded(look)
	look.set_shader_parameter("unit", 1.0 / size_)
	m.material_overlay = look
	var light := OmniLight3D.new()
	light.light_color = Color(1.0, 0.50, 0.18)
	light.omni_range = 7.0
	light.light_energy = 0.0
	add_child(light)
	lights.append(light)
	return {"model": model, "skel": sk, "points": points, "look": look, "light": light}

func burn(body: Dictionary, much: float, big := 1.0) -> void:
	if much <= 0.0 or not is_instance_valid(body.model): return
	var sk: Skeleton3D = body.skel
	var to := sk.global_transform
	body.light.visible = true
	body.light.position = body.model.global_position + Vector3.UP * 26.0 * size_
	body.light.light_energy = (1.7 + 0.5 * sin(body.get("t", 0.0) * 0.43) + chance.randf_range(-0.25, 0.25)) * minf(much, 1.5)
	body.t = body.get("t", 0.0) + 1.0
	var n := 4.5 * much
	for i in int(n) + (1 if chance.randf() < fmod(n, 1.0) else 0):
		var q: Array = body.points[chance.randi_range(0, body.points.size() - 1)]
		var at_ := to * sk.get_bone_global_pose(q[0])
		var out: Vector3 = (at_.basis * q[2]).normalized()
		puff(0, at_ * q[1] + out * 0.6 * size_, out * chance.randf_range(0.02, 0.14) + Vector3.UP * chance.randf_range(0.20, 0.55), chance.randf_range(14, 27), chance.randf_range(5.0, 8.0) * big, chance.randf_range(8.0, 13.0) * big, Color.WHITE, 0.95, 0.018, 0.02)
	if chance.randf() < 0.35 * much:
		var q: Array = body.points[chance.randi_range(0, body.points.size() - 1)]
		embers(to * sk.get_bone_global_pose(q[0]) * q[1], 1, 0.35)

func embers(at: Vector3, n: int, fast := 0.8) -> void:
	for i in n: puff(2, at, (_ball() + Vector3.UP * 0.9) * fast * chance.randf_range(0.4, 1.0), chance.randf_range(26, 60), chance.randf_range(1.0, 2.0), 0.4, TINT.dragon, 1.0, 0.008, 0.025)

func ring(at: Vector3, r: float, n: int, high := 0.35, big := 1.0) -> void:      # fire that licks out of the ground round a place
	for i in n:
		var a := chance.randf() * TAU
		var d := Vector3(cos(a), 0, sin(a)) * sqrt(chance.randf())
		puff(0, at + (d * r + Vector3.UP * 1.5) * size_, d * 0.06 + Vector3.UP * chance.randf_range(0.4, 1.0) * high, chance.randf_range(14, 26), 7.0 * big, chance.randf_range(9.0, 15.0) * big, Color.WHITE, 0.95, 0.014, 0.02)

func splash(at: Vector3, n: int, high: float) -> void:      # the bath of fire closes over somebody or throws him out: a crown of flames goes up round him and falls outwards
	for i in n:
		var a := TAU * (i + chance.randf()) / n
		var d := Vector3(cos(a), 0, sin(a))
		puff(0, at + (d * chance.randf_range(8, 14) + Vector3.UP * 2.0) * size_, d * chance.randf_range(0.25, 0.60) + Vector3.UP * chance.randf_range(1.2, 2.2) * high, chance.randf_range(20, 32), 9.0, chance.randf_range(14, 21), Color.WHITE, 1.0, -0.055, 0.015)
	embers(at + Vector3.UP * 4.0 * size_, n / 2, 1.5 * high)
	flash(at + Vector3.UP * 10.0 * size_, 0.7, 50)

func burst(at: Vector3, n: int, big: float, fast := 1.0) -> void:
	for i in n: puff(0, at, (_ball().normalized() + Vector3.UP * 0.35) * chance.randf_range(0.35, 1.0) * fast, chance.randf_range(16, 32), 6.0 * big, chance.randf_range(13, 22) * big, Color.WHITE, 1.0, 0.016, 0.045)
	embers(at, n / 2, 1.2 * fast)
	flash(at, 0.9, 46 * big)

# ---- shots ------------------------------------------------------------------------------------------------------------------
func comet(s: Dictionary, big: float) -> void:
	# One is to see from afar where it flies and step between two of them (user 2027-01-02: 'vielleicht brauchen wir die Kugeln beim Drachen, weil man ansonsten kaum ausweichen kann'): a burning ball as wide as what hits, only a short tail
	s.node.mesh = _ball_mesh(big * 0.62, 0.0)
	for c in s.node.get_children():
		if c is MeshInstance3D: c.queue_free()
		elif c is OmniLight3D:
			c.light_color = Color(1.0, 0.46, 0.14)
			c.light_energy = 2.6
			c.omni_range = 4.0
	shots.append({"s": s, "was": Vector3.INF, "big": big, "way": Vector3.ZERO, "t": 0})

func _fly() -> void:
	for c in shots.duplicate():
		var n = c.s.get("node")
		if not is_instance_valid(n) or n.is_queued_for_deletion():
			if c.was != Vector3.INF: burst(c.was, 12, c.big / 13.0, 0.9)
			shots.erase(c)
			continue
		var at: Vector3 = n.global_position
		if c.was == Vector3.INF: c.was = at
		c.way = (at - c.was) / size_
		c.t += 1
		var big: float = c.big
		for i in 2:                             # flames that lick round the ball and fly along with it
			puff(0, c.was.lerp(at, i / 2.0) + (_ball() * 0.35 - c.way.normalized() * 0.35) * big * size_, c.way * 0.86 + Vector3.UP * 0.12, chance.randf_range(8, 13), big * 1.1, big * 1.3, Color.WHITE, 0.9)
		for i in 2:                             # what the wind tears off: a short tail
			puff(0, c.was.lerp(at, chance.randf()) + (_ball() * 0.25 - c.way.normalized() * 0.6) * big * size_, c.way * chance.randf_range(0.35, 0.65) + _ball() * 0.08, chance.randf_range(11, 20), big * 1.05, big * chance.randf_range(0.6, 1.1), Color.WHITE, 0.9, 0.012, 0.02)
		if chance.randf() < 0.6: puff(2, at, c.way * 0.4 + _ball() * 0.35 + Vector3.UP * 0.2, chance.randf_range(20, 45), chance.randf_range(1.0, 2.0), 0.4, TINT.dragon, 1.0, 0.006, 0.02)
		c.was = at

# ---- breath, one pass of it: a tongue of fire before his lips, `far` long.  It hits nobody, so it must end soon: what hurts are the balls that fly out of it ---------------
func jet(from: Vector3, to: Vector3, n: int, full := 1.0, far := 46.0) -> void:
	var d := (to - from).normalized()
	for i in n:
		var life := chance.randf_range(13, 22)
		puff(0, from + d * chance.randf_range(0.0, 3.0) * size_, (d + _ball() * 0.13).normalized() * far / life * chance.randf_range(0.7, 1.1), life, 8.0, chance.randf_range(22, 34), Color.WHITE, full, 0.016, 0.012)
	if chance.randf() < 0.9: puff(2, from + d * 6.0 * size_, (d + _ball() * 0.3).normalized() * chance.randf_range(1.6, 3.4), chance.randf_range(24, 50), chance.randf_range(1.4, 2.6), 0.5, TINT.dragon, 1.0, 0.010, 0.025)
	flash(from + d * 18.0 * size_, full * chance.randf_range(0.75, 1.0), 80)

func gather(mouth: Vector3, ahead: Vector3, k: float) -> void:      # he draws breath: sparks fly into the mouth, a glow grows in his throat
	for i in 2:
		var p := mouth + (ahead + _ball() * 0.8).normalized() * chance.randf_range(24, 42) * size_
		puff(2, p, (mouth - p) / size_ / 16.0, 16, 2.4, 0.8, TINT.dragon)
	puff(0, mouth, Vector3.UP * 0.1, 8, 5.0 + 9.0 * k, 8.0 + 12.0 * k, Color.WHITE, k)
	flash(mouth, 0.5 * k, 40)

func smoke(at: Vector3, n: int, big := 1.0) -> void:
	for i in n: puff(1, at + _ball() * 5.0 * size_, _ball() * 0.10 + Vector3.UP * chance.randf_range(0.20, 0.45), chance.randf_range(50, 90), 6.0 * big, 22.0 * big, Color(0.10, 0.075, 0.07), 0.55, 0.002, 0.01)

# ---- the ball he turns into ---------------------------------------------------------------------------------------------------
func _ball_mesh(r: float, face: float) -> SphereMesh:
	var m := SphereMesh.new()
	m.radius = r
	m.height = 2.0 * r
	m.radial_segments = 48 if face > 0.0 else 32
	m.rings = 24 if face > 0.0 else 16
	if balls == null:
		balls = Shader.new()
		balls.code = BALL % (CLOUD + Fire.FIRE_COLOR)
	var look := ShaderMaterial.new()
	look.shader = balls
	_clouded(look)
	look.set_shader_parameter("face", face)
	m.material = look
	return m

func ball_of(parent: Node3D) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = _ball_mesh(1.0, 1.0)
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.visible = false
	parent.add_child(n)
	return n
