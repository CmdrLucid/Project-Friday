extends RefCounted
# ACTING (user 2026-12-24: 'dass die Charaktere keine Mimik oder Gestik haben ... geht in 2D, wirkt in 3D aber schlecht'): what a figure does with eyes, mouth, brows, head, back and arms on top of its clip.
# One of these per figure.  before() must run before the clip moves the skeleton on, after(dt) behind it; everything is laid over the clip and taken off again, the models' clips stay as they are.
#   look = place in the world it looks at (INF = straight on); mood = wanted values of the keys of tools/face_shapes.py; say(text, seconds) moves the mouth by the vowels of the text; play(name, seconds, towards) = a gesture
# Goals of the hands: from the shoulder, in lengths of the arm: x outwards, y up, z forwards (c = x from the middle of the body); twist = palm turned up.
const CHEST := ["Body", "Chest"]
const ARMS := [["Upper arm.", "Forearm.", "Hand."], ["Upper.", "Fore.", "Hand."], ["Upper.", "Fore.", "Paw."]]
const REACH_YAW := 1.15                   # so far head and back turn together; for more the figure has to turn itself
const REACH_UP := 0.62
var sk: Skeleton3D
var head := -1
var jaw := -1
var chest := -1
var arms := {}
var keys := {}                            # name -> [[mesh, index], ..]
var saved := {}                           # bone -> local pose before set_bone_global_pose changes all three components
var saved_keys := []
var look := Vector3.INF
var hold := 1.0                           # how much of the look (0 while it runs)
var mood := {}
var mood_now := {}
var yaw := 0.0
var up := 0.0
var clock := 0.0
var words := []                           # [from, to, how wide] in seconds
var said := 0.0
var wide := 0.0
var beats := 0.0
var act := ""                             # the gesture that plays
var act_t := 0.0
var act_long := 1.0
var act_at := Vector3.INF
var blink_t := 9.0
var next_blink := 2.0
var seated := false                       # only face and head move (the rider on the bird holds on)
var own_lids := false                     # its clip blinks by itself
var seed_ := 0.0

func setup(root: Node) -> bool:
	var s := root.find_children("*", "Skeleton3D", true, false)
	if s.is_empty(): return false
	sk = s[0]
	head = sk.find_bone("Head")
	jaw = sk.find_bone("Jaw")
	for n in CHEST: chest = maxi(chest, sk.find_bone(n))
	if head < 0 or chest < 0: return false
	for names in ARMS:
		for side in ["L", "R"]:
			var b := [sk.find_bone(names[0] + side), sk.find_bone(names[1] + side), sk.find_bone(names[2] + side)]
			if b.min() >= 0: arms[side] = b
	for m in root.find_children("*", "MeshInstance3D", true, false):
		for i in m.get_blend_shape_count():
			var k := str(m.mesh.get_blend_shape_name(i))
			if not keys.has(k): keys[k] = []
			keys[k].append([m, i])
	own_lids = sk.find_bone("Lids") >= 0 or sk.find_bone("Lid.L") >= 0
	seed_ = fposmod(sk.get_instance_id() * 0.37, 7.0)
	next_blink = 1.0 + fposmod(seed_, 2.0)
	return true

# ---- speaking -------------------------------------------------------------------------------------------------------------
static func syllables(text: String) -> Array:      # [length, how wide the mouth opens] one after the other, in tenths
	var r := []
	var t := text.to_lower()
	var i := 0
	while i < t.length():
		var c := t[i]
		if c in "aeiouy":
			var o: float = {"a": 1.0, "o": 0.95, "e": 0.72, "u": 0.62, "i": 0.55, "y": 0.5}[c]
			while i + 1 < t.length() and t[i + 1] in "aeiouy": i += 1
			r.append([1.45, o])
		elif c in ".!?": r.append([2.6, 0.0])
		elif c in ",:;": r.append([1.5, 0.0])
		i += 1
	return r

func say(text: String, seconds: float) -> void:
	words = []
	said = 0.0
	var s := syllables(text)
	var sum := 0.0
	for q in s: sum += q[0]
	if sum <= 0.0: return
	var k := minf(0.112, seconds * 0.92 / sum)      # a calm pace, faster only when the line is gone sooner
	var t := 0.08
	for q in s:
		if q[1] > 0.0: words.append([t, t + q[0] * k, q[1]])
		t += q[0] * k

func hush() -> void: words = []
func speaking() -> bool: return not words.is_empty() and said < words[-1][1]

func play(name: String, seconds := 1.6, at := Vector3.INF) -> void:
	act = name
	act_t = 0.0
	act_long = seconds
	act_at = at

# ---- over the clip --------------------------------------------------------------------------------------------------------
func before() -> void:
	for b in saved:
		sk.set_bone_pose_position(b, saved[b][0])
		sk.set_bone_pose_rotation(b, saved[b][1])
		sk.set_bone_pose_scale(b, saved[b][2])
	saved.clear()
	for q in saved_keys:
		if is_instance_valid(q[0]): q[0].set_blend_shape_value(q[1], q[2])
	saved_keys = []

func _keep(b: int) -> void:
	if not saved.has(b): saved[b] = [sk.get_bone_pose_position(b), sk.get_bone_pose_rotation(b), sk.get_bone_pose_scale(b)]

func _turn(b: int, r: Basis) -> void:     # about its own joint, in the space of the figure
	_keep(b)
	var g := sk.get_bone_global_pose(b)
	sk.set_bone_global_pose(b, Transform3D(r * g.basis, g.origin))

func _key(name: String, v: float, over := false) -> void:
	for q in keys.get(name, []):
		var is_: float = q[0].get_blend_shape_value(q[1])
		saved_keys.append([q[0], q[1], is_])
		q[0].set_blend_shape_value(q[1], v if over else clampf(is_ + v, 0.0, 1.0))

func after(dt: float) -> void:
	clock += dt
	said += dt
	act_t += dt
	# where it looks
	var w := Vector2.ZERO
	if look != Vector3.INF and hold > 0.0:
		var h := sk.get_bone_global_pose(head).origin + Vector3(0, 3, 0)
		var d := sk.global_transform.affine_inverse() * look - h
		w = Vector2(atan2(d.x, d.z), atan2(d.y, Vector2(d.x, d.z).length()))
		if absf(w.x) > 2.5: w.x = signf(yaw if absf(yaw) > 0.05 else w.x) * REACH_YAW      # right behind it: it does not swing from one shoulder to the other
		w = Vector2(clampf(w.x, -REACH_YAW, REACH_YAW), clampf(w.y, -REACH_UP, REACH_UP)) * hold
	if absf(w.x - yaw) > 0.45 and blink_t > 0.9: blink_t = 0.0      # eyes close for a moment when the head swings round
	var k := 1.0 - exp(-dt * 6.5)
	yaw = lerpf(yaw, w.x, k)
	up = lerpf(up, w.y, k)
	# mouth
	var o := 0.0
	for q in words:
		if said >= q[0] and said < q[1]: o = q[2] * pow(sin(PI * (said - q[0]) / (q[1] - q[0])), 0.7)
	wide = lerpf(wide, o, 1.0 - exp(-dt * 26.0))
	beats = lerpf(beats, 1.0 if speaking() else 0.0, 1.0 - exp(-dt * 5.0))
	var g := _gesture()
	# back and head; whoever speaks moves a little with his words
	var t := clock + seed_
	var lively := 0.055 * beats
	if not seated: _turn(chest, Basis(Vector3.UP, yaw * 0.28 + g.turn + lively * 0.5 * sin(t * 2.3)) * Basis(Vector3.RIGHT, g.lean - up * 0.12))
	_turn(head, Basis(Vector3.UP, yaw * 0.72 + g.shake + lively * sin(t * 3.1)) * Basis(Vector3.RIGHT, g.nod - up * 0.88 + lively * sin(t * 5.3) - 0.05 * wide * beats) * Basis(Vector3.BACK, g.tilt + lively * 0.8 * sin(t * 1.9)))
	for side in ({} if seated else g.arms):
		g.arms[side].w *= hold            # on the run the arms belong to the run
		if arms.has(side): _arm(side, g.arms[side])
	# face
	for m in mood: if not mood_now.has(m): mood_now[m] = 0.0
	for m in mood_now:
		mood_now[m] = lerpf(mood_now[m], mood.get(m, 0.0), 1.0 - exp(-dt * 9.0))
		if mood_now[m] > 0.004: _key(m, mood_now[m])
	for q in g.keys: _key(q, g.keys[q])
	if wide > 0.004 and jaw >= 0 and not keys.has("Talk"):
		_turn(jaw, Basis(Vector3.RIGHT, 0.19 * wide))
	if wide > 0.004: _key("Talk", wide * g.loud * (1.0 - 0.72 * minf(1.0, mood_now.get("Determined", 0.0) * 1.3)), true)      # Nigel angry: the plain line, hardly open (user)
	blink_t += dt
	next_blink -= dt
	if next_blink < 0.0:
		next_blink = 2.0 + 2.6 * absf(sin(t * 12.9898))
		blink_t = 0.0
	var shut := 1.0 - absf(blink_t - 0.075) / 0.075 if blink_t < 0.15 else 0.0
	if shut > 0.0 and not own_lids and not g.keys.has("Shut"):
		shut *= 1.0 - clampf(_value("Resting face"), 0.0, 1.0)      # Nigel's calm or sleeping face has let the lids down already: twice tears the lashes over the cheeks
		for e in ["Eyes shut", "Shut", "Blink.L", "Blink.R"]: _key(e, shut)

func _value(name: String) -> float:      # how far this key of the face stands now
	var v := 0.0
	for q in keys.get(name, []): v = maxf(v, q[0].get_blend_shape_value(q[1]))
	return v

func _arm(side: String, q: Dictionary) -> void:
	var b: Array = arms[side]
	var w: float = q.w
	if w <= 0.002: return
	var x := 1.0 if side == "L" else -1.0
	var frame := sk.get_bone_global_pose(chest).basis.orthonormalized() * sk.get_bone_global_rest(chest).basis.orthonormalized().inverse()
	var a := sk.get_bone_global_pose(b[0]).origin
	var l1 := sk.get_bone_rest(b[1]).origin.length()
	var l2 := sk.get_bone_rest(b[2]).origin.length()
	var goal: Vector3
	if q.has("at"): goal = q.at
	else:
		var v: Vector3 = q.to * (l1 + l2)
		goal = a + frame * Vector3(x * v.x, v.y, v.z)
		if q.get("c", false): goal = (a + frame * Vector3(-x * sk.get_bone_global_rest(b[0]).origin.x * x, 0, 0)) + frame * Vector3(x * v.x, v.y, v.z)
	var pole: Vector3 = frame * (Vector3(x, 1, 1) * q.get("pole", Vector3(0.55, -1.0, -0.45)))
	var old := []
	for i in b:
		_keep(i)
		old.append(sk.get_bone_pose_rotation(i))
	var d := goal - a
	var far := clampf(d.length(), absf(l1 - l2) + 0.1, (l1 + l2) * 0.985)
	d = d.normalized()
	var p := (pole - d * pole.dot(d)).normalized()
	var m := (l1 * l1 + far * far - l2 * l2) / (2.0 * far)
	var mid := a + d * m + p * sqrt(maxf(0.0, l1 * l1 - m * m))
	var wrist := a + d * far
	var twist: float = x * q.get("twist", 0.0)
	var fore := (wrist - mid).normalized()
	_aim(b[0], a, mid - a, 0.0)
	_aim(b[1], mid, fore, twist * 0.35)
	_aim(b[2], wrist, (fore + frame * (Vector3(x, 1, 1) * q.get("hand", Vector3.ZERO))).normalized(), twist)
	for i in 3: sk.set_bone_pose_rotation(b[i], old[i].slerp(sk.get_bone_pose_rotation(b[i]), w))

func _aim(i: int, at: Vector3, way: Vector3, twist: float) -> void:
	var r := sk.get_bone_global_rest(i).basis.orthonormalized()
	var d := way.normalized()
	sk.set_bone_global_pose(i, Transform3D(Basis(d, twist) * Basis(Quaternion(r.y.normalized(), d)) * r, at))

# ---- the gestures ---------------------------------------------------------------------------------------------------------
func _gesture() -> Dictionary:
	var g := {"lean": 0.0, "nod": 0.0, "shake": 0.0, "tilt": 0.0, "turn": 0.0, "loud": 1.0, "arms": {}, "keys": {}}
	if act == "": return g
	var t := act_t
	if t >= act_long:
		act = ""
		return g
	var w := smoothstep(0.0, 0.26, t) * (1.0 - smoothstep(act_long - 0.38, act_long, t))
	var s := sin(t * 9.0)
	match act:
		"shock":                              # starts back, both hands up before him
			var j := w * (1.0 - 0.45 * smoothstep(0.3, 0.9, t))
			g.lean = -0.20 * j
			g.nod = -0.08 * j
			for q in ["L", "R"]: g.arms[q] = {"to": Vector3(0.20, -0.12, 0.62), "w": w, "hand": Vector3(0.1, 1.1, 0.0), "pole": Vector3(0.9, -1.0, -0.2)}
		"plead":                              # hands folded before the breast
			g.lean = 0.10 * w
			g.nod = 0.05 * w + 0.03 * s * w
			g.tilt = 0.08 * w
			for q in ["L", "R"]: g.arms[q] = {"to": Vector3(0.05, -0.22 + 0.02 * s, 0.62), "c": true, "w": w, "hand": Vector3(-0.15, 0.9, 0.1), "pole": Vector3(0.7, -1.0, -0.1)}
		"demand":                             # give it to me: her free hand comes forward, palm up
			g.lean = 0.07 * w
			g.arms["L"] = {"to": Vector3(0.05, -0.20 + 0.03 * s, 0.86), "w": w, "twist": 1.5}
		"point":
			g.lean = 0.07 * w
			var side := "R"
			if act_at != Vector3.INF:
				var d: Vector3 = sk.global_transform.affine_inverse() * act_at
				side = "L" if d.x > 0.0 else "R"
				if arms.has(side):
					var a := sk.get_bone_global_pose(arms[side][0]).origin
					g.arms[side] = {"at": a + (d - a).normalized() * 40.0, "w": w}
			else: g.arms[side] = {"to": Vector3(0.05, 0.05, 0.95), "w": w}
		"fist":                               # now it goes: a fist before the shoulder, two short pulls
			var pull := 0.10 * maxf(0.0, sin(t * 11.0)) * w
			g.nod = 0.5 * pull
			g.arms["R"] = {"to": Vector3(0.18, -0.10 - pull, 0.46), "w": w, "hand": Vector3(0, 0.7, 0), "pole": Vector3(0.7, -1.0, -0.1)}
			g.keys["Sword grip"] = w      # Nigel's closed hand
		"fist_left":                          # Kayla: her right hand holds the whip
			var pull := 0.10 * maxf(0.0, sin(t * 11.0)) * w
			g.lean = 0.08 * w
			g.nod = 0.5 * pull
			g.arms["L"] = {"to": Vector3(0.22, -0.06 - pull, 0.50), "w": w, "hand": Vector3(0, 0.7, 0), "pole": Vector3(0.7, -1.0, -0.1)}
		"hips":
			g.lean = -0.05 * w
			for q in ["L", "R"]: g.arms[q] = {"to": Vector3(0.10, -0.74, 0.12), "w": w, "pole": Vector3(1.0, 0.1, -0.55), "hand": Vector3(-0.8, -0.2, 0.2)}
		"shrug":                              # no idea: open hands beside him, head to one side
			g.tilt = 0.14 * w
			g.nod = -0.05 * w
			for q in ["L", "R"]: g.arms[q] = {"to": Vector3(0.46, -0.42, 0.46), "w": w, "twist": 1.5, "hand": Vector3(0.5, 0.1, 0.0), "pole": Vector3(0.1, -1.0, -0.6)}
		"spread":                             # upset, both arms away from him, shaken with the words
			var b := 0.05 * s * w
			g.lean = 0.10 * w
			for q in ["L", "R"]: g.arms[q] = {"to": Vector3(0.40, -0.22 + b, 0.60), "w": w, "twist": 0.9, "pole": Vector3(0.5, -1.0, -0.4)}
		"chin":                               # thinks it over, hand at the chin
			g.tilt = -0.09 * w
			g.nod = 0.05 * w
			var h := sk.get_bone_global_pose(head)
			g.arms["R"] = {"at": h * Vector3(-0.7, -2.6, 4.7), "w": w, "pole": Vector3(0.35, -1.0, 0.1), "hand": Vector3(0.3, 1.0, 0.0)}
			g.keys["Sword grip"] = 0.8 * w
		"beat":                               # speaks with one hand
			g.arms["R"] = {"to": Vector3(0.12, -0.46 + 0.07 * s, 0.62), "w": w, "twist": 0.8}
			g.nod = 0.04 * s * w
		"thumb":                              # points at himself
			g.lean = -0.06 * w
			g.nod = -0.06 * w
			g.arms["R"] = {"to": Vector3(0.08, -0.26 + 0.02 * s, 0.40), "c": true, "w": w, "hand": Vector3(0.5, 0.2, -0.5), "pole": Vector3(1.0, -0.5, -0.1)}
		"come":                               # follow me: arm up, one sweep forward
			var u := smoothstep(0.25, 0.75, t)
			g.arms["R"] = {"to": Vector3(0.25, 0.62, 0.25).lerp(Vector3(0.10, 0.05, 0.95), u), "w": w}
			g.arms["L"] = {"to": Vector3(0.10, -0.74, 0.12), "w": w, "pole": Vector3(1.0, 0.1, -0.55), "hand": Vector3(-0.8, -0.2, 0.2)}
		"laugh":                              # shoulders and head shake with it
			g.lean = (-0.05 + 0.035 * sin(t * 24.0)) * w
			g.nod = (-0.10 + 0.05 * sin(t * 24.0 + 0.6)) * w
			for q in ["Shut", "Blink.L", "Blink.R", "Smile"]: g.keys[q] = w
		"proud_laugh":                        # Kayla: head back, the back of her hand at her mouth
			g.lean = (-0.12 + 0.03 * sin(t * 22.0)) * w
			g.nod = (-0.18 + 0.04 * sin(t * 22.0 + 0.6)) * w
			var h := sk.get_bone_global_pose(head)
			g.arms["L"] = {"at": h * Vector3(2.7, 1.5, 4.4), "w": w, "pole": Vector3(1.0, -0.8, 0.0), "hand": Vector3(-0.9, 0.5, 0.0)}
		"threat":                             # Wally: the spear goes up and down
			g.lean = 0.08 * w
			g.arms["R"] = {"to": Vector3(0.22, -0.30 + 0.12 * maxf(0.0, s), 0.55), "w": w, "pole": Vector3(0.7, -1.0, -0.4)}
		"yes": g.nod = 0.16 * maxf(0.0, sin(t * 8.0)) * w
		"no": g.shake = 0.26 * sin(t * 9.0) * w
		"duck":                               # the old man is afraid
			g.lean = 0.16 * w
			g.nod = 0.10 * w                  # no trembling: it looked like nodding without end (user 2026-12-24)
		"away":                               # turns up her nose
			g.shake = 0.35 * w
			g.nod = -0.16 * w
			g.tilt = 0.06 * w
	return g
