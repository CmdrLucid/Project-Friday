extends "res://areas/thieves.gd"
# THE CAVES BEHIND MIR'S TOWER (facts, flags: remake/lib/areas/verla.md, rooms: remake/lib/areas/verla.py): 466 = the tunnel 459 .. 463, shut by a boulder until the mines are free (40.0), 462 = Twinkle, the home of the fairies below 461.
# Rock, light and ladders are those of the green rooms of the thieves' hideout (thieves.gd).
const FAIRY := 97
const EKEEKE := 192
func _init() -> void:
	super()
	forms[98] = "road_things/Landslide_Rock"
	fighters[56] = "monsters/Mushroom_Black.glb"
	PEOPLE[FAIRY] = ["friday/anim02/Friday.glb", 14]

func _add_person(base: String, e: Dictionary) -> void:
	super(base, e)
	if int(e.type) != FAIRY or not slot.has(int(e.i)): return
	var d: Dictionary = slot[int(e.i)]        # she hangs in the air, wings beating
	if d.ap and d.ap.has_animation("Fly"):
		d.clip = "Fly"
		d.ap.play("Fly")
		d.ap.seek(chance.randf() * 0.4, true)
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
func _try_talk() -> void: _at_ear(func(): super._try_talk())
func _person_ahead() -> bool: return _at_ear(func(): return super._person_ahead())

func _walks(d: Dictionary, yes: bool) -> void:
	if d.get("type", 0) != FAIRY: super(d, yes)

func _add_thing(base: String, e: Dictionary) -> void:
	if int(e.type) != EKEEKE:
		super(base, e)
		return
	if _flag("twinkle_%d" % int(e.i)): return      # three EkeEke on the ground, nobody asks for golds
	var n := _model(base, {"file": "massan_items/EkeEke.glb"})
	if n == null: return
	world.add_child(n)
	n.scale = Vector3.ONE * 0.62
	n.position = _at(e.x, e.y, e.z)
	gifts.append([n, Vector2(e.x, e.y), int(e.i)])
var gifts: Array = []

func _update_npcs() -> void:
	super()
	if talk_mode != "" or held: return
	for g in gifts:
		if Vector2(pos.x, pos.y).distance_to(g[1]) > 13.0 or not grounded: continue
		gifts.erase(g)
		g[0].queue_free()
		_set_flag("twinkle_%d" % g[2])
		_give("ekeeke")
		_play("found")
		_say("Found EkeEke.")
		break

# ---- the ladder between 462 and 461 ----------------------------------------------------------------------------------------
func _read_room() -> void:
	super()
	for i in ladders.size(): ladders[i].dir = [int(data.ladders[i].dx), int(data.ladders[i].get("dy", 0))]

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
	if n == 128: return not rail.is_empty() and pos.z > float(rail.top) - 60.0      # TA_80: he climbs out again
	return super(n, d)

func _run(d: Dictionary) -> void:          # HiCutscene n = scene 256 + n
	if number == 462 and d.pc < d.prog.size() and d.prog[d.pc][0] == "HiCutscene":
		var n := int(d.prog[d.pc][1])
		d.pc += 1
		d.left = -1.0
		if n == 74 and not _flag("56.4"): _says(["084A"], "")
		elif n == 75 and not _flag("56.4"): _says(["084B"], "")
		return
	super(d)
