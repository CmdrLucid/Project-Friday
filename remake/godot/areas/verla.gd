extends "res://areas/thieves.gd"
# THE CAVES BEHIND MIR'S TOWER (facts, flags: remake/lib/areas/verla.md, rooms: remake/lib/areas/verla.py): 466 = the tunnel 459 .. 463, shut by a boulder until the mines are free (40.0), 462 = Twinkle, the home of the fairies below 461.
# Rock, light and ladders are those of the green rooms of the thieves' hideout (thieves.gd).
const FAIRY := 97
const EKEEKE := 192
const SISTER := ["Rose", "Sky"]
# the four openings of the drawing are the doors of the fairies (recipes/twinkle_things.py; the hollows in the rock: tools/cavern.py NICHES): who lives there, place, turn, colour of the lamp
const HOUSES := [["Rose", Vector3(96, 242, 48), 90.0, Color(1.0, 0.50, 0.68)], ["Gold", Vector3(96, 316, 48), 90.0, Color(1.0, 0.80, 0.42)], ["Sky", Vector3(130, 192, 48), 0.0, Color(0.50, 0.76, 1.0)], ["Leaf", Vector3(206, 192, 48), 0.0, Color(0.66, 0.96, 0.52)]]
func _init() -> void:
	super()
	forms[98] = "road_things/Landslide_Rock"
	forms[EKEEKE] = "massan_items/EkeEke"
	fighters[56] = "monsters/Mushroom_Black.glb"
	fighters[31] = "monsters/Knight_Gold.glb"
	PEOPLE[FAIRY] = ["friday/anim02/Friday.glb", 14]

func _add_person(base: String, e: Dictionary) -> void:
	var plain: Array = PEOPLE[FAIRY]
	var own := "friday/anim02/Fairy_%s.glb" % SISTER[int(e.i) % 2]
	if int(e.type) == FAIRY and FileAccess.file_exists(base.path_join(own)): PEOPLE[FAIRY] = [own, 14]      # each with colours of her own (tools/fairy_colours.py)
	super(base, e)
	PEOPLE[FAIRY] = plain
	if int(e.type) != FAIRY or not slot.has(int(e.i)): return
	var d: Dictionary = slot[int(e.i)]        # she hangs in the air, wings beating
	if d.ap and d.ap.has_animation("Fly"):
		d.clip = "Fly"
		d.ap.play("Fly")
		d.ap.seek(chance.randf() * 0.4, true)
	var glow := OmniLight3D.new()             # a little light of her own, else she is lost before the dark rock
	glow.light_color = [Color(1.0, 0.74, 0.84), Color(0.72, 0.86, 1.0)][int(e.i) % 2]
	glow.light_energy = 1.1
	glow.omni_range = 2.6
	d.node.scale = Vector3.ONE * 1.25       # a little bigger than Friday: they hang high over his head
	d.pos.x = [116.0, 130.0][int(e.i) % 2]  # each before her own door
	d.pos.y = [242.0, 212.0][int(e.i) % 2]
	d.prev = d.pos
	d.home = d.pos
	d.node.add_child(glow)
	d.half = 7.0
	d.prog = [["Pause", 0]]

func _at_ear(f: Callable):                 # they hover over the ledge above his head: he speaks to them from below
	var high := {}
	for d in people:
		if d.type == FAIRY and d.pos.z - pos.z < 90.0:
			high[d.i] = d.pos.z
			d.pos.z = pos.z
	var r = f.call()
	for d in people: if high.has(d.i): d.pos.z = high[d.i]
	return r
func _try_talk() -> void:
	for k in SECOND_TIME if number == 462 else {}: if _flag(SECOND_TIME[k][0]) and talk_mode == "": talk_table[k] = {"lines": [SECOND_TIME[k][1]]}
	_at_ear(func(): super._try_talk())
	if number == 462 and not talk_npc.is_empty() and SECOND_TIME.has(int(talk_npc.get("talk", -1))): _set_flag(SECOND_TIME[int(talk_npc.talk)][0])
const SECOND_TIME := {0: ["28.5", "0852"], 1: ["28.6", "0857"]}      # what the sisters say from the second time on (CS_013D, CS_013E)
func _person_ahead() -> bool: return _at_ear(func(): return super._person_ahead())

func _walks(d: Dictionary, yes: bool) -> void:
	if d.get("type", 0) != FAIRY: super(d, yes)

func _add_thing(base: String, e: Dictionary) -> void:
	if int(e.type) != EKEEKE:
		super(base, e)
		return
	# Three EkeEke lie on the ground, nobody asks for golds.  As in the original he picks them up with both hands, and they lie there again whenever he comes back (user 2026-12-27); until then he took them by walking over them, once and for all
	super(base, e)
	if not slot.has(int(e.i)): return
	var d: Dictionary = slot[int(e.i)]
	d.lift = true
	if d.has("node"): d.node.scale = Vector3.ONE * 0.62

func _update_npcs() -> void:
	super()
	if carry_act != "hold" or carry.get("type", 0) != EKEEKE or talk_mode != "": return
	var d: Dictionary = carry
	carry = {}
	carry_act = ""
	d.act = ""
	_vanish(d, true)
	if d.has("node"): d.node.visible = false
	things.erase(d)
	slot.erase(d.i)
	journey.get_or_add("bag", {})["ekeeke"] = mini(MOST, int(journey.bag.get("ekeeke", 0)) + 1)
	_play("found")
	_say("Found EkeEke.")
const MOST := 9                        # as many as the bag holds (ItemProperties)

# ---- the ladder between 462 and 461 ----------------------------------------------------------------------------------------
func _read_room() -> void:
	super()
	for i in ladders.size(): ladders[i].dir = [int(data.ladders[i].dx), int(data.ladders[i].get("dy", 0))]

func _made(_l: Dictionary) -> Array: return WOOD

func _go(to: int, way := Vector2.ZERO) -> void:
	if to != 461:
		super(to, way)
		return
	to_out = to
	to_dun = -1
	_leave(Areas.out_scene(to), way)
	walk_left = 0

func _arrive_here() -> void:
	if number == 462 and not journey.has("at"): journey.rail = "down"
	super()

# ---- what the fairies and Friday say (CSA_014A, CSA_014B) ---------------------------------------------------------------------
func _condition(n: int, d: Dictionary) -> bool:
	if n == 99: return floori(pos.y / 16.0) <= 14 and grounded and walk_left == 0
	if n == 128: return not rail.is_empty() and pos.z > float(rail.top) - 60.0      # TA_80: he climbs out again
	return super(n, d)

func _scene(n: int, d: Dictionary) -> void:
	if n == 215: _says(["074F"], "")
	else: super(n, d)

func _run(d: Dictionary) -> void:          # HiCutscene n = scene 256 + n
	if number == 462 and d.pc < d.prog.size() and d.prog[d.pc][0] == "HiCutscene":
		var n := int(d.prog[d.pc][1])
		d.pc += 1
		d.left = -1.0
		if n == 74 and not _flag("56.4"): _says(["084A"], "")
		elif n == 75 and not _flag("56.4"): _says(["084B"], "")
		return
	super(d)

# ---- 722 while the golden knight holds it: the house with its furniture (rooms/room722.json), the fight begins two steps inside (TA_63, CSA_00D7), then 38.4 -------------------------------------------------------
const LADDER_AT := Vector2(344, 192)
func _build_training() -> Array:
	var items := super()
	if number == 462: _doors()
	if number == 462:                         # the ladder up into the wood: three pieces of the bunk bed's ladder, rungs 5 apart all the way
		for k in 3:
			var l := _model(assets_base, {"file": "gumi_things/Bunk_Ladder.glb"})
			if l == null: break
			world.add_child(l)
			l.position = _at(LADDER_AT.x, LADDER_AT.y, 45.0 * k)
	if number != 722: return items
	var j = JSON.parse_string(FileAccess.get_file_as_string("res://rooms/room722.json"))
	for p in j.pieces if j is Dictionary else []:
		var n := _model(assets_base, {"file": p.file})
		if n == null: continue
		world.add_child(n)
		n.position = _at(p.x, p.y, p.get("z", 0.0))
		n.rotation.y = deg_to_rad(p.yaw)
		n.scale = Vector3(p.stretch[0], p.stretch[1], p.stretch[2]) if p.has("stretch") else Vector3.ONE * float(p.get("size", 1.0))
		if p.has("wall"): on_walls.append([n, p.wall])
	return items

func no_arches() -> bool: return number == 722      # marks.gd: inside a house no stone arch at the door (user 2026-12-31: 'Steinbogen am Ausgang, obwohl ich im Inneren eines Hauses bin')

func _doors() -> void:
	for h in HOUSES:
		var n := _model(assets_base, {"file": "twinkle_things/Fairy_House_%s.glb" % h[0]})
		if n == null: continue
		world.add_child(n)
		n.position = _at(h[1].x, h[1].y, h[1].z)
		n.rotation.y = deg_to_rad(h[2])
		for q in [[Vector3(0, 25, 7), 1.0, 3.4, h[3]], [Vector3(0, 12, -5), 0.7, 1.6, Color(1.0, 0.76, 0.42)]]:      # the lamp, and what falls out of the round window
			var l := OmniLight3D.new()
			l.light_color = q[3]
			l.light_energy = q[1]
			l.omni_range = q[2]
			n.add_child(l)
			l.position = q[0]

func _add_fighter(base: String, e: Dictionary) -> void:
	super(base, e)
	if int(e.type) != 31 or foes.is_empty(): return
	var d: Dictionary = foes[-1]
	d.script = e.prog
	d.pc = 0
	d.rooted = false

func _move_foe(d: Dictionary, to: Vector2) -> void:
	var led: bool = d.has("script") and not d.script.is_empty()
	super(d, to)
	if led and d.script.is_empty(): d.calm = false      # from now on he fights

func _pack() -> Dictionary:
	var j := super()
	if number == 722: j.from = "room722"      # out by the door of the house
	return j
