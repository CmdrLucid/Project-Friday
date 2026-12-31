extends "res://areas/out_destel.gd"
# MERCATOR OUTDOORS AFTER THE ORIGINAL (user 2026-12-26: 'der Story-Ablauf in Mercator ist noch nicht richtig ... check mit dem Original').  Who stands where when, and what everybody does, comes from the ROM
# (tools/story_rooms.py -> rooms/story.json, played by acts.gd); here are the versions of the rooms, the places that start something (TA_1B .. TA_3B) and the scenes (CSA_0028 .. CSA_0042, 0086, 0087 of dialogueactions.asm).
#   454  the two guards at the town gate: no pass (flag 4.3, from the mayor of Ryuma) = they send him away; with it one of them wants 200 golds, yes or no, then the gate is his (4.7)
#   630  Julie's admirer on the wall (5.0); the guards of the castle (3.5)      633  two boys come out of the menagerie (5.1)
#   638  the place at the fountain: turned away at the castle (25.0) and at Madame Yard's (24.6) he meets the girl there (5.4, acts.gd); she talks, Arthur comes out, bribes his guard and goes to Madame Yard's (5.5).
#        Then a guest at Madame Yard's (680) tells of the fortune teller (5.6), and only then she works her spell (685, castle.gd)
#   641  the harbour: until the night at the castle is over (20.0) an old man stands on the pier, no merchant, no sailors
#   610  Ryuma: from 32.5 on the people of 611; its lighthouse is dark until the Sun Stone is back (38.1), see castle.gd _lantern
#        its dark version (643, from 32.5 until 38.1) is NO night: the Sun Stone of the lighthouse in Ryuma is stolen, the light is missing (user 2026-12-26).  Only its people are played so far, the darkness is not built
#   475  the magic whirlwind before Mir's tower: only with the armlet (31) in, once the duke has sent him there (20.6); it is gone for good then (22.4)
const VERSIONS := {630: [[632, "32.5"], [631, "20.0"]], 633: [[635, "32.5"], [634, "20.0"]], 641: [[644, "38.1"], [643, "32.5"], [642, "20.0"]]}      # table $00A3D8, latest first
func _chapter(n: int) -> int:
	if n == 610 and _flag("32.5") and not _story_of(611).is_empty(): return 611      # Ryuma: 611 from 32.5 on (table $00A3D8)
	for v in VERSIONS.get(n, []): if _flag(v[1]) and not _story_of(v[0]).is_empty(): return v[0]
	return super(n)
func _all_played(n: int) -> bool: return n == 610 and _chapter(n) == 611 or not _story_of(n).is_empty() and (VERSIONS.has(n) or n in [454, 638]) or super(n)

# ---- what is said, and what comes after it ------------------------------------------------------------------------------
var then_do := Callable()
func _lines(lines: Array, d: Dictionary, then := Callable(), more := {}) -> void:
	talk_npc = d if d.has("node") and not d.get("ghost", false) else {}
	if not talk_npc.is_empty():
		talk_npc.talking = true
		if d.get("ap"): _walks(d, false)
	talk_entry = {"lines": lines}
	talk_entry.merge(more)
	talk_queue = lines.duplicate()
	talk_asked = false
	then_do = then
	_next_message()

func _next_message() -> void:
	var said := talk_entry
	var who := talk_npc
	super()
	if talk_mode != "": return
	if then_do.is_valid():
		var f := then_do
		then_do = Callable()
		f.call()
		return
	for a in said.get("act", []):              # a talk that starts a scene (the girl at the fountain and Julie have no line of their own, only that)
		if int(a) in [16, 41, 47, 57, 106, 109, 239, 250]: _scene(int(a), who)

func _number(line: String, n: int) -> void:
	texts[line] = {"t": str(texts.get(line, {}).get("t", "")).replace("{Number}", str(n))}

# ---- the places ---------------------------------------------------------------------------------------------------------
func _condition(n: int, d: Dictionary) -> bool:
	var c := Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))
	var in_: bool = walk_left == 0 and leaving == "" and talk_mode == ""
	match n:
		27: return in_ and c.x <= 8 and c.y >= 19 and c.y <= 24 and pos.x > 100.0      # 454: before the gate (the original asks for one cell; here he may come along the wall)
		28: return in_ and c.y <= 3 and c.x in [25, 26, 27, 28]                        # 630: before the castle
		29: return in_ and c.x in [25, 26, 27] and c.y in [38, 39, 40]                 # 633
		59: return in_ and c.x in [8, 9, 10, 11] and c.y in [14, 15]                   # 475: before the door of the tower
	return super(n, d)

# ---- the scenes ---------------------------------------------------------------------------------------------------------
const PRICE := 200
const GIFT := 250
func _scene(n: int, d: Dictionary) -> void:
	match n:
		40:
			var other: Dictionary = slot.get(1, d)
			if not _flag("4.3"):
				_lines(["0270"], other, func(): _lines(["0273"], d, func(): held = false))
				return
			_number("05A4", PRICE)
			var pays: Array = ["05A5", "05A6", "05A7"] if gold >= PRICE else ["05A8"]
			_lines(["05A0", "05A1", "05A2", "05A3", "05A4"], other, func():
				if talk_yes:
					gold -= mini(gold, PRICE)
					_play("gold")
				_play("gate")
				_set_flag("4.7"), {"yes": pays, "no": ["05A9"]})
		41:                                   # Julie; he looks up to the wall
			_set_flag("5.0")
			held = true
			_lines(["059A"], d)
		42: _lines(["059B", "059C"], d)
		43: _lines(["059D"], d)
		44, 45: _play("door")                 # a door opens for them
		46: _lines(["0593"], d, func(): _lines(["0594"], slot.get(9, d)))
		16:                                   # CSA_0010 (Massan, 592): Friday comes out, scolds him and spins him round
			_set_flag("24.0")
			held = true
			_lines(["0535"], d, func():
				if flyer != null: _friday_is_out()
				texts["MASSAN_F"] = {"t": "{=friday}: " + str(texts.get("0536", {}).get("t", ""))}
				_lines(["MASSAN_F"], {}, func():
					_play("magic" if sfx.has("magic") else "secret")
					spun = d
					d.talking = true
					purin_spin = 54))
		47:                                   # CSA_002F: Purin would like him for a friend; if he says yes Friday works a spell, he purin_spin round and is one heart poorer
			_lines(["0595", "0596"], d, func():
				if not talk_yes:
					_lines(["0597"], d)
					return
				_set_flag("5.2")
				texts["PURIN_F"] = {"t": "{=friday}: " + str(texts.get("0598", {}).get("t", ""))}
				held = true
				if flyer != null: _friday_is_out()
				_lines(["PURIN_F"], {}, func():
					_play("magic" if sfx.has("magic") else "secret")
					purin_spin = 50), {"yes": [], "no": []})
		57: _lines(["05E1", "05E2"], d, func(): _put_flag(1, 0, true))
		59: _lines(["05E3"], d, func(): _lines(["05E4"], slot.get(2, d)))
		60:
			_number("05E6", GIFT)
			_lines(["05E5"], d, func():
				_play("gold")
				_lines(["05E6"], {}, func(): _lines(["05E7"], d, func(): _lines(["05E8"], slot.get(2, d)))))
		66: _lines(["05E9"], d)
		106:                                  # 631: lend him 100 golds and wait (26.2), his program goes in at the door of Greenpea's and comes out again; asked only once (20.4)
			_set_flag("20.4")
			_number("0662", 100)
			_lines(["0662"], d, func():
				if not talk_yes or gold < 100:
					_lines(["0663"], d)
					return
				gold -= 100
				_play("gold")
				_set_flag("26.2")
				_lines(["0664"], d, func(): _put_flag(1, 0, true)), {"yes": [], "no": []})
		107:
			_number("0665", 200)
			_lines(["0665"], d, func():
				gold = mini(9999, gold + 200)
				_play("found"))
		108: _play("throw")
		109:                                  # 642: the sailor before the storehouse; with the Buyer Card (42.2) he makes room (20.5, then his program)
			_lines(["0666" if _flag("42.3") else "0667", "0668"], d, func(): _put_flag(1, 0, true))
		110:                                  # CSA_006E: aside, not where Nigel stands
			d.dir = posmod(roundi((PI - facing) / (PI / 2.0)), 4) ^ 1
			_play("throw")
		239:                                  # CSA_00EF: 'Company, salute!', then their programs of 631 go on: they make room
			held = true
			_lines(["03B8"], d, func(): _set_flag("42.1"))
		134:                                  # it throws him back
			_play("throw")
			_lines(["067F"], {}, func():
				held = true
				blown = 26)
		135:
			texts["0680"] = {"t": str(texts.get("0680", {}).get("t", "")).replace("{Item}", "Armlet")}
			_lines(["0680"], {}, func():
				_bag("armlet", -1)
				_play("magic" if sfx.has("magic") else "secret"))
		_: super(n, d)

func _add_person(base: String, e: Dictionary) -> void:
	if number == 641 and int(e.type) == 121 and e.get("talk") != null and int(e.talk) == 7 and _flag("20.5"):      # DoCustomRoomActions _Next10: he stands beside the steps from then on
		e = e.duplicate()
		e.x = 296
		e.y = 232
	super(base, e)

var blown := 0
var wind_gone := 0.0
func _update_npcs() -> void:
	super()
	if is_instance_valid(wind) and _flag("22.4"):      # it dies down in 1.4 s once the armlet was held up (a tween did not run here: the wind stayed, user 2026-12-30)
		wind_gone = minf(1.0, wind_gone + 1.0 / 84.0)
		for n in wind.get_children(): n.material_override.set_shader_parameter("gone", wind_gone)
		if wind_gone >= 1.0:
			wind.queue_free()
			wind = null
	if blown > 0:                             # out of the wind, a few steps south
		blown -= 1
		var to := pos.y + 2.4
		if _ground_at(pos.x, to, pos.z, true) != null: pos.y = to
		if blown == 0: held = false

func _exits() -> void:
	if number == 475 and not _flag("22.4"):   # nobody gets past the wind
		for e in data.exits:
			if int(e.to) == 751 and Rect2(e.zone[0], e.zone[1], e.zone[2], e.zone[3]).grow(4.0).has_point(Vector2(pos.x, pos.y)):
				pos.y += 3.0
				return
	super()

# ---- things of our own: the back door of the castle (638), the whirlwind (475) ----------------------------------------------
var back_door: Node3D
var wind: Node3D
func _put_item(k: int, i: Array) -> void:      # they stand in the land like everything else, to be seen from the rooms around
	super(k, i)
	if not scape.parts.has(k): return
	if k == 638 and str(i[0]).contains("Door_Castle"): back_door = scape.parts[k].get_child(-1)
	if k == 475 and str(i[0]).contains("Mir_Tower") and not _flag("22.4"): _whirl(scape.parts[k], scape.shift(k))
	if k == 475 and str(i[0]).contains("Mir_Tower"): _dark_door(scape.parts[k], scape.shift(k))

func _dark_door(part: Node3D, by: Vector3) -> void:      # the tower is hollow: through its door the meadow was seen inside (user 2026-12-30); dark as every way in (door of 751: x 145..177, y 196..224, floor 32)
	var n := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = Vector3(32, 72, 24)
	n.mesh = b
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color(0, 0, 0)
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	part.add_child(n)
	n.position = _at(161 + by.x, 202 + by.y, 14 + 36 + by.z) - scape.root.position      # behind the face of the wall (y 214): only seen through the arch

func _add_people(base: String) -> void:
	super(base)
	blown = 0
	if number in [630, 633, 641, 638] and not _flag("4.7"): _set_flag("4.7")      # he is inside already (a game from before the guards had their say)

func _tile_swap(n: int, d: Dictionary) -> void:
	if number != 638 or not n in [2, 3] or not is_instance_valid(back_door):
		super(n, d)
		return
	var t := create_tween()                   # it swings open, behind Arthur's man it falls shut again
	t.tween_property(back_door, "rotation:y", PI / 2 + (1.9 if n == 2 else 0.0), 0.45)

const WIND := """
shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled;
uniform float turn = 1.0;
uniform float gone = 0.0;
void vertex() {
	float a = TIME * 9.0 * turn + VERTEX.y * 1.6;
	VERTEX.x += sin(a) * 0.10 * (0.4 + VERTEX.y);
	VERTEX.z += cos(a) * 0.10 * (0.4 + VERTEX.y);
}
void fragment() {
	float u = UV.x * 6.2831853 * 2.0 + TIME * 11.0 * turn;
	float band = sin(u + UV.y * 13.0) * 0.5 + 0.5;
	float fine = sin(u * 3.0 - UV.y * 31.0) * 0.5 + 0.5;
	float s = smoothstep(0.42, 0.72, band * 0.75 + fine * 0.25);
	ALBEDO = mix(vec3(0.10, 0.26, 0.66), vec3(0.86, 0.95, 1.0), s);
	ALPHA = (0.30 + 0.45 * s) * smoothstep(0.0, 0.16, UV.y) * smoothstep(1.0, 0.80, UV.y) * (1.0 - gone);
}
"""
func _whirl(part: Node3D, by: Vector3) -> void:
	wind = Node3D.new()
	part.add_child(wind)
	wind.position = _at(161 + by.x, 238 + by.y, 32 + by.z) - scape.root.position
	wind.scale = Vector3.ONE * 15.0
	var sh := Shader.new()
	sh.code = WIND
	for k in 3:
		var c := CylinderMesh.new()
		c.bottom_radius = 0.28 + 0.16 * k
		c.top_radius = 0.85 + 0.30 * k
		c.height = 3.3
		c.radial_segments = 28
		c.rings = 14
		c.cap_top = false
		c.cap_bottom = false
		var n := MeshInstance3D.new()
		n.mesh = c
		var m := ShaderMaterial.new()
		m.shader = sh
		m.set_shader_parameter("turn", 1.0 - 0.27 * k)
		n.material_override = m
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		wind.add_child(n)
		n.position.y = 1.65

func _set_flag(k: String) -> void:
	super(k)

# ---- the lighthouse of Ryuma: no light while the Sun Stone is stolen -------------------------------------------------------------------------------------
func _items_of(k: int) -> Array:
	var list: Array = super(k)
	if k != 610 or not _flag("32.5") or _flag("38.1"): return list
	return list.map(func(i):
		if not str(i[0]).ends_with("big_things/Lighthouse.glb"): return i
		var o: Array = i.duplicate()
		o[0] = "big_things/Lighthouse_Dark.glb"
		return o)

# ---- 32: the blue ribbon that falls from the wall into the left court (TA_2F, scenes 111 112, flags 22.0 22.1; in the story it is good for nothing, there as here) ------------------------------------
# The court wall ends at x=320. Centre the bow on the exposed half of the ledge.
const RIBBON := Vector2(328, 360)
var ribbon: Node3D
var spun := {}                            # who else is spun round (Massan)
var purin_spin := 0                            # Purin (633)
var ribbon_z := 0.0
var ribbon_t := -1
func _physics_process(dt: float) -> void:
	super(dt)
	if purin_spin > 0:
		purin_spin -= 1
		if not spun.is_empty():
			spun.face += PI / 2.0 * 0.75
			if purin_spin == 0:
				var who := spun
				spun = {}
				who.face = atan2(pos.x - who.pos.x, pos.y - who.pos.y)
				_lines(["0537"], who, func():
					held = false
					friday_out = false)
			return
		facing += PI / 2.0 * 0.75
		if purin_spin == 0:
			facing = roundf(facing / (PI / 2.0)) * PI / 2.0
			if health > 256: health -= 256
			_play("hurt")
			_show_hearts()
			texts["PURIN_N"] = {"t": "{=nigel}: " + str(texts.get("0599", {}).get("t", ""))}
			_lines(["PURIN_N"], {}, func():
				held = false
				friday_out = false)
	if number == 32: _ribbon()
	elif is_instance_valid(ribbon):
		ribbon.queue_free()
		ribbon = null
		ribbon_t = -1

func _make_ribbon() -> void:
	ribbon = _model(assets_base, {"file": "blue_ribbon/Blue_Ribbon.glb"})
	if ribbon != null: world.add_child(ribbon)
	ribbon_low = 32.0      # top of the stone ledge in castle_court.py

func _land_ribbon() -> void:
	ribbon_z = ribbon_low
	ribbon.rotation = Vector3(-PI / 2 + 0.25, 0.25, 0)
	ribbon.position = _at(RIBBON.x + 1.8, RIBBON.y + 7.0, ribbon_low + 1.0)

func _ribbon() -> void:
	if ribbon_t < 0:
		if _flag("22.1") or leaving != "" or walk_left > 0 or talk_mode != "" or not grounded: return
		if _flag("22.0"):
			_make_ribbon()
			ribbon_t = 1
			if ribbon != null: _land_ribbon()
			return
		if absf(pos.x - 368.0) > 16.0 or absf(pos.y - 336.0) > 16.0: return
		ribbon_t = 0
		held = true
		vel = Vector2.ZERO
		facing = atan2(RIBBON.x - pos.x, RIBBON.y - pos.y)
		texts["RIB_LOOK"] = {"t": "{=friday}: " + str(texts.get("065D", {}).get("t", ""))}
		texts["RIB_IS"] = {"t": "{=friday}: " + str(texts.get("065E", {}).get("t", ""))}
		_lines(["RIB_LOOK"], {}, func():
			_make_ribbon()
			ribbon_z = 130.0
			ribbon_t = 1)
		return
	if ribbon_t == 0 or ribbon == null: return
	ribbon_t += 1
	if ribbon_z > ribbon_low:
		ribbon_z = maxf(ribbon_low, ribbon_z - 0.75)
		var swing_ := (ribbon_z - ribbon_low) / 130.0
		ribbon.position = _at(RIBBON.x + 7.0 * swing_ * (1.0 + sin(ribbon_t * 0.07)), RIBBON.y + 8.0 * swing_ * cos(ribbon_t * 0.05), ribbon_z)
		ribbon.rotation = Vector3(0.5 * swing_ * sin(ribbon_t * 0.09), ribbon_t * 0.02, 0.7 * swing_ * cos(ribbon_t * 0.07))
		if ribbon_z <= ribbon_low:
			_land_ribbon()
			_lines(["RIB_IS"], {}, func():
				held = false
				_set_flag("22.0"))
	elif talk_mode == "" and Vector2(pos.x, pos.y).distance_to(RIBBON) < 18.0:
		ribbon.queue_free()
		ribbon = null
		ribbon_t = -1
		_set_flag("22.1")
		_give("blue_ribbon")
		_play("found")
		texts["found_blue_ribbon"] = {"t": "Found the Blue Ribbon!"}
		_lines(["found_blue_ribbon"], {})
var ribbon_low := 0.0
