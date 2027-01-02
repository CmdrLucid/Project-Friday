extends "res://orcs.gd"
# An outdoor room on the way (2026-12-23), 424 = the first one after Massan; towns too.  Everything comes from the user's ROM through tools/outdoor_room.py (rooms/out<N>.json: plants, things, people,
# enemies with their values, exits, place on the world map) and recipes/outdoor_ground.py (outdoor_ground/Out<N>.glb); walked on the original height map (rooms/room<N>_cells.json) as Massan.
# Change of room = the fade of place.gd.  Later without fade (user 2026-12-23: 'jetzt mit Blende, spaeter nahtlos'): data.world is the room's place in cells on one common map.
# Fights: slimes and orcs of training.gd / orcs.gd; every other enemy (kind "foe") by _move_other below: walks up, winds up, strikes at the pass hit_at of its clip.  They keep to the height they stand on.
# Each room supplies health, strength and loot. Combat choices belong to the actual
# enemy type even when two colours use the same model or animation lengths.
const OTHER := {
	7: {"pace": 0.75, "from": 24.0, "high": 26.0, "notice": 150.0, "see": [80, 16, 32], "rate": {"Attack": 1.5}, "worm": true, "strikes": WORM},
	8: {"pace": 0.75, "from": 24.0, "high": 26.0, "notice": 150.0, "see": [80, 16, 32], "rate": {"Attack": 1.5}, "worm": true, "strikes": WORM},
	9: {"pace": 0.75, "from": 24.0, "high": 26.0, "notice": 150.0, "see": [80, 16, 32], "rate": {"Attack": 1.5}, "worm": true, "strikes": WORM},
	23: {"pace": 0.75, "from": 26.0, "high": 30.0, "notice": 170.0, "see": [96.0, 48.0, 64.0], "rate": {"Attack": 1.6}, "strikes": NINJA},
	24: {"pace": 0.75, "from": 26.0, "high": 30.0, "notice": 170.0, "see": [96.0, 48.0, 64.0], "rate": {"Attack": 1.6}, "strikes": NINJA_RED},
	25: {"pace": 0.75, "from": 26.0, "high": 30.0, "notice": 170.0, "see": [96.0, 48.0, 64.0], "rate": {"Attack": 1.6}, "strikes": NINJA_LAST},
	26: {"pace": 0.75, "from": 30.0, "high": 32.0, "notice": 170.0, "see": [96.0, 48.0, 64.0], "rate": {"Attack": 1.65}, "strikes": LIZARD},
	27: {"pace": 0.75, "from": 30.0, "high": 32.0, "notice": 170.0, "see": [96.0, 48.0, 64.0], "rate": {"Attack": 1.65}, "strikes": LIZARD_SECOND},
	28: {"pace": 0.75, "from": 30.0, "high": 32.0, "notice": 170.0, "see": [96.0, 48.0, 64.0], "rate": {"Attack": 1.65}, "strikes": LIZARD_BLUE},
	29: {"pace": 0.75, "from": 32.0, "high": 34.0, "notice": 220.0, "see": [96.0, 16.0, 48.0], "rate": {"Attack": 1.7}, "strikes": KNIGHT},
	30: {"pace": 0.75, "from": 32.0, "high": 34.0, "notice": 220.0, "see": [96.0, 16.0, 48.0], "rate": {"Attack": 1.7}, "strikes": WHITE_KNIGHT},
	31: {"pace": 0.75, "from": 32.0, "high": 34.0, "notice": 220.0, "see": [96.0, 16.0, 48.0], "rate": {"Attack": 1.7}, "strikes": GOLD_KNIGHT},
	32: {"pace": 0.75, "from": 20.0, "high": 20.0, "notice": 170.0, "see": [160.0, 160.0, 160.0], "rate": {"Attack": 1.6}, "strikes": GHOST},
	35: {"pace": 0.75, "from": 25.0, "high": 32.0, "notice": 150.0, "see": [112.0, 48.0, 48.0], "rate": {"Attack": 1.85}, "strikes": MUMMY},
	36: {"pace": 0.75, "from": 25.0, "high": 32.0, "notice": 260.0, "see": [112.0, 48.0, 48.0], "rate": {"Attack": 1.85}, "strikes": GREEN_MUMMY},
	37: {"pace": 0.75, "from": 25.0, "high": 32.0, "notice": 260.0, "see": [112.0, 48.0, 48.0], "rate": {"Attack": 1.85}, "strikes": RED_MUMMY},
	38: {"pace": 0.75, "from": 32.0, "high": 34.0, "notice": 190.0, "see": [96.0, 48.0, 64.0], "mind": "unicorn", "strikes": []},
	39: {"pace": 0.75, "from": 32.0, "high": 34.0, "notice": 190.0, "see": [96.0, 48.0, 64.0], "mind": "unicorn", "strikes": []},
	40: {"pace": 0.75, "from": 32.0, "high": 34.0, "notice": 260.0, "see": [96.0, 48.0, 64.0], "mind": "unicorn", "strikes": []},
	41: {"pace": 0.75, "from": 30.0, "high": 30.0, "notice": 170.0, "see": [96.0, 48.0, 64.0], "rate": {"Attack": 1.5}, "strikes": SKELETON},
	42: {"pace": 0.75, "from": 30.0, "high": 30.0, "notice": 170.0, "see": [96.0, 48.0, 64.0], "rate": {"Attack": 1.5}, "strikes": VIOLET_SKELETON},
	43: {"pace": 0.75, "from": 30.0, "high": 30.0, "notice": 170.0, "see": [96.0, 48.0, 64.0], "rate": {"Attack": 1.5}, "strikes": LAST_SKELETON},
	44: {"pace": 0.75, "from": 32.0, "high": 28.0, "notice": 190.0, "see": [80, 16, 32], "strikes": MIMIC},
	45: {"pace": 0.75, "from": 32.0, "high": 28.0, "notice": 190.0, "see": [80, 16, 32], "strikes": BROWN_MIMIC},
	46: {"pace": 0.75, "from": 32.0, "high": 28.0, "notice": 190.0, "see": [80, 16, 32], "strikes": BLUE_MIMIC},
	54: {"pace": 0.75, "from": 24.0, "high": 28.0, "notice": 130.0, "see": [80, 16, 32], "rate": {"Attack": 1.5}, "strikes": MUSHROOM},
	55: {"pace": 0.75, "from": 24.0, "high": 28.0, "notice": 130.0, "see": [80, 16, 32], "rate": {"Attack": 1.5}, "strikes": RED_MUSHROOM},
	56: {"pace": 0.75, "from": 24.0, "high": 28.0, "notice": 130.0, "see": [80, 16, 32], "rate": {"Attack": 1.5}, "strikes": BLACK_MUSHROOM},
	57: {"pace": 0.75, "from": 38.0, "high": 40.0, "notice": 170.0, "see": [96.0, 48.0, 64.0], "rate": {"Attack": 1.9}, "strikes": GIANT},
	58: {"pace": 0.75, "from": 38.0, "high": 40.0, "notice": 170.0, "see": [96.0, 48.0, 64.0], "rate": {"Attack": 1.9}, "strikes": SECOND_GIANT},
	59: {"pace": 0.75, "from": 38.0, "high": 40.0, "notice": 170.0, "see": [96.0, 48.0, 64.0], "rate": {"Attack": 1.9}, "strikes": BLACK_GIANT},
	133: {"pace": 0.75, "from": 38.0, "high": 40.0, "notice": 170.0, "see": [96.0, 48.0, 64.0], "rate": {"Attack": 1.9}, "strikes": ZAK_MOVES},
	136: {"pace": 0.75, "from": 26.0, "high": 32.0, "notice": 260.0, "see": [256.0, 256.0, 256.0], "rate": {"Attack": 1.5}, "strikes": MAGE},
	137: {"pace": 0.75, "from": 26.0, "high": 32.0, "notice": 260.0, "see": [256.0, 256.0, 256.0], "rate": {"Attack": 1.5}, "strikes": MAGE},
	138: {"pace": 0.75, "from": 26.0, "high": 32.0, "notice": 260.0, "see": [256.0, 256.0, 256.0], "rate": {"Attack": 1.5}, "strikes": MAGE},
	143: {"pace": 0.0, "from": 0.0, "high": 12.0, "notice": 0.0, "see": [0.0, 0.0, 0.0], "strikes": []},
	144: {"pace": 0.0, "from": 0.0, "high": 12.0, "notice": 0.0, "see": [0.0, 0.0, 0.0], "strikes": []},
	145: {"pace": 0.0, "from": 0.0, "high": 12.0, "notice": 0.0, "see": [0.0, 0.0, 0.0], "strikes": []},
	149: {"pace": 0.75, "from": 24.0, "high": 26.0, "notice": 230.0, "see": [96.0, 32.0, 48.0], "rate": {"Attack": 1.45}, "strikes": SPECTRE},
	150: {"pace": 0.75, "from": 24.0, "high": 26.0, "notice": 230.0, "see": [96.0, 32.0, 48.0], "rate": {"Attack": 1.45}, "strikes": SECOND_SPECTRE},
	151: {"pace": 0.75, "from": 24.0, "high": 26.0, "notice": 230.0, "see": [96.0, 32.0, 48.0], "rate": {"Attack": 1.45}, "strikes": LAST_SPECTRE}}

# In priority order: action, near/far along the facing axis, half width, probability
# per decision and motion (or cumulative alternatives). Inclusive random comparisons
# include zero, e.g. 0..18 out of 1000. A normal close attack uses a strict threshold.
const MUMMY := [["Pause",64,80,16,0.019,""], ["Flee",48,72,16,0.013,""], ["Unwind",40,56,16,0.021,""], ["Attack",0,24,8,1,[["",0.8],["!Grab",1]]]]
const GREEN_MUMMY := [["Pause",64,80,16,0.019,""], ["Rush",56,72,16,0.026,""], ["Unwind",40,56,16,0.031,""], ["Attack",0,24,8,1,[["",0.6],["!Grab",1]]]]
const RED_MUMMY := [["Pause",64,80,16,0.019,""], ["Pause",64,80,16,0.032,"rush"], ["Rush",56,72,16,0.019,""], ["Attack",0,24,8,1,[["",0.4],["!Grab",1]]]]
const MIMIC := [["Pounce",-32,32,32,0.401,""]]
const BROWN_MIMIC := [["Pounce",0,80,32,0.041,""]]
const BLUE_MIMIC := [["Pounce",0,80,32,0.081,""]]

const KNIGHT := [["Pause",64,72,16,0.038,""], ["Flee",48,56,8,0.026,""], ["Block",0,40,16,0.151,""], ["Attack",0,32,8,1,[["hop",0.3],["",1]]]]
const WHITE_KNIGHT := [["Pause",64,72,16,0.026,""], ["Attack",24,48,8,0.026,"leap"], ["Block",0,48,16,0.151,""], ["Attack",0,32,8,1,[["hop",0.2],["",1]]]]
# The gold one answers EVERY stroke of Nigel from 32 to 56 away: behind its dice (0..18 of 1000) the jump is missing in the ROM ($1A73CC); seen in the running original too, 27 of 28 (2027-01-02).  How long its guard holds: minds.gd _guard_left
const GOLD_KNIGHT := [["Attack",48,64,16,0.019,"leap"], ["Block",32,56,8,1,"leap"], ["Attack",0,48,16,0.076,"step"], ["Attack",0,40,8,1,[["hop",0.1],["",1]]]]
const SKELETON := [["Rush",96,144,16,0.037,""], ["Attack",48,64,16,0.037,"leap"], ["Lunge",40,72,8,0.037,""], ["Attack",0,32,8,1,[["",0.6],["hop",1]]]]
const VIOLET_SKELETON := [["Rush",80,112,16,0.063,"jump"], ["Block",0,80,16,0.061,""], ["Lunge",32,48,8,0.019,""], ["Attack",0,40,8,1,[["leap",0.4],["step",1]]]]
const LAST_SKELETON := [["Rush",80,112,16,0.087,"long"], ["Block",0,80,16,0.126,""], ["Lunge",32,48,8,0.044,""], ["Attack",0,40,8,1,[["leap",0.5],["step",1]]]]

const GIANT := [["Pause",72,80,32,0.026,""], ["Leap",64,88,32,0.009,""], ["Attack",32,56,16,0.005,"step"], ["Attack",0,40,16,1,[["",0.7],["slow",1]]]]
const SECOND_GIANT := [["Rush",72,96,32,0.009,""], ["Leap",64,88,32,0.013,""], ["Attack",0,56,16,0.004,"step"], ["Attack",0,40,16,1,[["",0.4],["slow",1]]]]
const BLACK_GIANT := [["Rush",64,88,16,0.009,"long"], ["Leap",56,72,16,0.019,""], ["Attack",0,56,16,0.006,"step"], ["Attack",0,40,16,1,[["",0.5],["slow",1]]]]
const ZAK_MOVES := [["Attack",48,96,16,0.013,"leap"], ["Attack",-32,64,16,0.013,"step"], ["Attack",0,32,8,1,[["",0.5],["hop",1]]]]      # EnemyAI_Zak states $21 .. $24; he also throws his axe and dives: areas/out_destel.gd
const LIZARD := [["Pause",64,72,16,0.013,""], ["Leap",56,80,16,0.026,""], ["Attack",48,64,16,0.019,"step"], ["Attack",0,32,16,1,[["",0.6],["long",1]]]]
const LIZARD_SECOND := [["Pause",64,72,16,0.007,""], ["Rush",48,80,16,0.019,""], ["Attack",48,64,16,0.026,"leap"], ["Attack",0,32,16,1,[["",0.5],["step",1]]]]
const LIZARD_BLUE := [["Rush",48,80,40,0.051,"fast"], ["Attack",48,64,40,0.032,"leap"], ["Attack",48,64,16,0.032,"step"], ["Attack",0,32,16,1,[["",0.4],["step",1]]]]
const NINJA := [["Feint",56,64,32,0.038,""], ["Flee",48,56,56,0.013,""], ["Attack",-48,48,48,0.019,"leap"], ["Attack",0,22,16,1,[["step",0.4],["",1]]]]
const NINJA_RED := [["Feint",56,64,32,0.038,""], ["Flee",48,56,56,0.013,""], ["Vanish",-56,56,56,0.013,"flank"], ["Attack",-48,48,48,1,[["leap",0.5],["step",1]]]]
const NINJA_LAST := [["Feint",56,64,32,0.026,""], ["Vanish",48,56,56,0.019,"behind"], ["Vanish",48,56,56,0.019,"front"], ["Attack",-48,48,48,1,[["leap",0.7],["step",1]]]]

const WORM := [["Attack",0,24,8,1,""]]
const MUSHROOM := [["Pause",48,56,16,0.026,""], ["Spore",24,32,16,0.051,""], ["Attack",0,24,8,1,[["",0.5],["step",1]]]]
const RED_MUSHROOM := [["Pause",48,56,16,0.013,""], ["Spore",24,32,16,0.063,""], ["Attack",0,24,8,1,[["",0.6],["step",1]]]]
const BLACK_MUSHROOM := [["Pause",48,56,16,0.013,""], ["Spore",24,32,16,0.088,""], ["Attack",0,24,8,1,[["",0.7],["step",1]]]]
const MAGE := [["Cast",72,96,16,1,""]]
const SPECTRE := [["Vanish",-48,112,32,0.009,""], ["Cast",-72,96,16,0.013,""], ["Attack",0,24,8,0.8,""]]
const SECOND_SPECTRE := [["Vanish",-48,112,32,0.019,""], ["Cast",-72,96,16,0.017,""], ["Attack",0,24,8,0.8,""]]
const LAST_SPECTRE := [["Vanish",-48,112,32,0.033,""], ["Cast",-72,96,16,0.026,""], ["Attack",0,24,8,0.8,""]]
const GHOST := [["Attack", 0.0, 22.0, 11.0, 1.0, ""]]
const Spores := preload("res://spores.gd")
const Minds := preload("res://minds.gd")
var told := false
var to_out := 0
var to_room := 0                       # the house he goes into
var stay := false                       # the same place again, changed by the story
var to_dun := -1                       # the room of a shrine he goes into
var which := 0                         # several passages may lead to the same room: the how manieth

func _path(n: int) -> String:          # dungeon.gd: its own
	return _out_path(n)

func _out_path(n: int) -> String:
	return preload("res://where.gd").assets().path_join("rooms/out%d.json" % n)

static var built_ := {}                # asked in every pass for every exit: reading the files each time took 10 ms (630, 2026-12-25)
func _built(n: int) -> bool:
	if not built_.has(n): built_[n] = _built_file(n)
	return built_[n]
func _built_file(n: int) -> bool:
	if not FileAccess.file_exists(_out_path(n)):
		return false
	if Landscape.covers(n, assets_base if assets_base != "" else preload("res://where.gd").assets()): return true      # its ground is the land, no file of its own (592)
	var d = JSON.parse_string(FileAccess.get_file_as_string(_out_path(n)))      # several rooms share one ground
	return d is Dictionary and FileAccess.file_exists(_out_path(n).get_base_dir().path_join("../outdoor_ground/Out%d.glb" % int(d.ground_of)))

const Areas := preload("res://areas.gd")
func _variant(n: int) -> int:             # the version of an inside room the story asks for (table $00A3D8, dungeon_room.py "variants")
	var f := _out_path(n).get_base_dir().path_join("dun%d.json" % n)
	var d = JSON.parse_string(FileAccess.get_file_as_string(f)) if FileAccess.file_exists(f) else null
	var to := n
	for v in d.get("variants", []) if d is Dictionary else []:
		if _flag(v[1]) and FileAccess.file_exists(f.get_base_dir().path_join("dun%d.json" % int(v[0]))): to = int(v[0])
	return to

func _dun_built(n: int) -> bool:         # a room of a shrine (dungeon.gd)
	if not Areas.open(n): return false
	var f := _out_path(n).get_base_dir().path_join("dun%d.json" % n)
	return FileAccess.file_exists(f) and FileAccess.file_exists(f.get_base_dir().path_join("../%s/Dun%d_Floor.glb" % [Areas.folder(n), Areas.form(n)]))

func _start_room() -> int:
	name = "Route"
	if get_tree().root.has_meta("journey"):
		return int(get_tree().root.get_meta("journey").get("out", 424))
	if OS.get_environment("LANDSTALKER_GODOT_OUT") != "":      # test aid: outdoor room to start in
		return int(OS.get_environment("LANDSTALKER_GODOT_OUT"))
	return 424

func _read_room() -> void:
	data = JSON.parse_string(FileAccess.get_file_as_string(_path(number)))

func _room_vars() -> Array: return OF_A_ROOM      # dungeon.gd: more
func _look_from() -> float: return 999.0      # from how high the ground under him is sought when he comes in; below -9000 = he stays where he is and drops
func _ready() -> void:
	for v in _room_vars():
		var w = get(v)
		fresh[v] = w.duplicate() if w is Dictionary or w is Array else w
	number = _start_room()
	_read_room()
	Kept.keep = Landscape.covers(number, preload("res://where.gd").assets())
	super()
	_setup_gate()
	if shot.is_empty():
		yaw = 45.0
	var g = _ground_at(pos.x, pos.y, _look_from(), true) if _look_from() > -9000.0 else null
	if g != null:
		pos.z = g
	prev_pos = pos
	cam_z = pos.z
	_place_hero()
	target = _hero_point()
	_update_camera()
	if scape != null and OS.get_environment("LANDSTALKER_GODOT_WALKCHECK") != "": _walk_check(OS.get_environment("LANDSTALKER_GODOT_WALKCHECK"))
	_shape_here()
	print("route: room %d, %d people, %d enemies" % [number, people.size(), foes.size()])

# Gumi before the ritual (601): two bears and the fence shut the way.  Over the rocks beside them one got past it in jumps (user 2026-12-24); in the original a blocked cell is shut at every height.
func _guarded(x: float, y: float) -> bool:
	if number != 601 or _flag("2.4") or not slot.has(0) or slot[0].get("gone", false): return false
	for d in [Vector2(-HALF, -HALF), Vector2(HALF, -HALF), Vector2(-HALF, HALF), Vector2(HALF, HALF)]:
		var c := Vector2i(floori((x + d.x) / 16.0), floori((y + d.y) / 16.0))
		if c.y >= 8 and c.y <= 17 and c.x >= 28 and c.x <= 31 or c.y == 17 and c.x >= 32: return true
	return false

func _ground_at(x: float, y: float, z: float, airborne: bool):
	if _guarded(x, y) and not _guarded(pos.x, pos.y): return null
	var mid := Vector2i(floori(x / 16.0), floori(y / 16.0))
	var soft: Dictionary = books[number].get("soft", {}) if scape != null and books.has(number) else {}
	var sill := 0.0 if airborne or z > 900.0 else SILL      # a rise nobody sees is walked over: from the land (15.6) onto the drawbridge (16) he hung (630, user 2026-12-27)
	if not soft.has(mid): return super(x, y, z + sill, airborne)
	# The drawn land carries him: a bank of one step is walked up and down (user 2026-12-26: 'manchmal haengt man am Weg, obwohl es aussieht, als waere da ganz normaler Boden'); higher ones stay as they were
	var g := -1e9
	var on_blocked := _blocked_under(pos.x, pos.y)
	for d in [Vector2(-HALF, -HALF), Vector2(HALF, -HALF), Vector2(-HALF, HALF), Vector2(HALF, HALF)]:
		var k := Vector2i(floori((x + d.x) / 16.0), floori((y + d.y) / 16.0))
		var c = cells.get(k)
		if c == null: return null
		if soft.has(k) and not c[1]:
			if c[0] > z + BANK: return null
			continue
		if c[0] > z + sill + 0.01 or c[1] and not airborne and not on_blocked: return null
		g = maxf(g, c[0])
	var land: float = scape.lies(x, y)
	if land > z + 9.0 and z < 900.0: return null
	g = maxf(g, land)
	for d in npcs if _on_heads() else []:
		if absf(x - d.pos.x) < 15.0 and absf(y - d.pos.y) < 15.0 and z >= d.pos.z + d.height: g = maxf(g, d.pos.z + d.height)
	for d in things:                       # as in acts.gd
		if d.on and d.act == "" and absf(x - d.pos.x) < d.half + HALF and absf(y - d.pos.y) < d.half + HALF and d.pos.z + d.tall <= z + d.get("step", 4.0) + 0.01 and d.pos.z < z + 0.01: g = maxf(g, d.pos.z + d.tall)
	return g

func _rock_ground(x: float, y: float) -> Variant:      # training.gd: the stones of the Gaia effect
	var g = super(x, y)
	return g if g == null or scape == null or not books.has(number) else maxf(g, scape.lies(x, y))

const BANK := 17.0
const SILL := 3.0
func _blade_stops(at: Vector2) -> bool:      # a bank of the land that is walked up is no wall for the sword
	var k := Vector2i(floori(at.x / 16.0), floori(at.y / 16.0))
	if scape != null and books.has(number) and books[number].get("soft", {}).has(k) and cells.has(k) and not cells[k][1] and cells[k][0] <= pos.z + BANK: return false
	return super(at)
const BUSH_HIGH := 14.6
const FIR_HIGH := 1000.0
func _glides(ground: float) -> bool:       # down a bank he walks, he does not fall
	if scape == null or not grounded or jump_i >= 0 or pos.z - ground > 7.0 or not books.has(number): return false
	return books[number].get("soft", {}).has(Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0)))

# ---- the landscape (2026-12-25, trial: 438 439 610 183): landscape.gd + tools/landscape.py; the neighbours are seen where they lie, the sea goes on to the horizon ----
const Landscape := preload("res://landscape.gd")
const Hand := preload("res://hand.gd")
const Kept := preload("res://main.gd")
var scape = null
const GROUND_OF_ROOM := ["Rock_Shelf.glb", "Pine.glb", "Shrub.glb", "Church_Path.glb", "Sea_128.glb"]      # what the landscape brings itself
func _of_ground(file: String) -> bool: return GROUND_OF_ROOM.any(func(e): return file.ends_with(e))

func _build_landscape() -> void:
	if scape.ready_made():                 # it came along from the scene before
		scape.take(self)
		return
	scape.build(self)
	_sea_to_horizon(float(scape.info.sea) - scape.off.z)
	for k in scape.info.rooms: _book(int(k))      # all maps are read now, none while he walks
	for k in scape.info.rooms:
		for i in _items_of(int(k)): if i[1] is String: _land_form(i[0])
	for k in scape.info.rooms: _fill_part(int(k))      # all houses and things of the whole land stand from the start (+ 0.5 s once, 90 MB, no picture slower): nothing comes one by one while he walks (user 2026-12-25: 'viel Pop-in')
	scape._settle()

# The things of one room (houses, signposts, bridges ..) stand in the land for good, whichever room he is in.  What the story has changed in them: `state`.
func _near_file(f: String) -> String:
	var p := assets_base.path_join("game/near").path_join(f)
	return p if FileAccess.file_exists(p) else assets_base.path_join(f)

# test aid LANDSTALKER_GODOT_WALKCHECK=FILE: from the middle of every cell he can stand on to the four beside it, in steps of 2 units as he walks; writes where he hangs [room, x, y, dx, dy, how far, height there, height here]
func _walk_check(file: String) -> void:
	var out := []
	var was := [number, pos, cells, data, scape.off]
	for n in scape.info.rooms:
		number = int(n)
		var r: Array = scape.info.rooms[n]
		scape.off = Vector3(r[0], r[1], r[2])
		data = _book(number).data
		cells = _book(number).cells
		var soft: Dictionary = books[number].get("soft", {})
		for c in cells:
			if cells[c][1] or books[number].get("beyond", {}).has(c): continue
			for d in [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]:
				pos = Vector3(c.x * 16.0 + 8.0, c.y * 16.0 + 8.0, 0)
				pos.z = scape.lies(pos.x, pos.y) if soft.has(c) else cells[c][0]
				var from := pos.z
				for k in 8:
					var g = _ground_at(pos.x + d.x * 2.0, pos.y + d.y * 2.0, pos.z, false)
					if g == null:
						out.append([number, c.x, c.y, int(d.x), int(d.y), k, scape.lies(c.x * 16.0 + 8.0 + d.x * 16.0, c.y * 16.0 + 8.0 + d.y * 16.0), from])
						break
					pos += Vector3(d.x * 2.0, d.y * 2.0, 0)
					pos.z = minf(pos.z, g) if g < pos.z else g
	number = was[0]
	pos = was[1]
	cells = was[2]
	data = was[3]
	scape.off = was[4]
	var f := FileAccess.open(file, FileAccess.WRITE)
	f.store_string(JSON.stringify(out))
	print("walkcheck: %d places" % out.size())

func _state_of(n: int) -> bool: return _flag("0.0") if n == 425 else _flag("2.4") if n == 601 else true

func _items_of(k: int) -> Array:
	var list: Array = Hand.things_over(scape, k, _book(k).data.items).filter(func(i): return not _of_ground(str(i[0])))
	if k == 601 and not _flag("2.4"):     # the way behind the tavern goes round the two guards: a fence there as long as they stand (_guarded), no wall that nobody sees
		list.append(["massan_square/FenceB.glb", 452, 280, 96.0, 90.0, 1.0])
	for b in _book(k).data.get("baked", []): list.append([b[0], b[1], b[2], b[3], b[4], 1.0])      # quay and cobbles of the harbour
	var same := {}                       # what stands there often is drawn in one go: [file, "many", places]
	for i in list:
		if not same.has(i[0]): same[i[0]] = []
		same[i[0]].append(i)
	var out := []
	for f in same:
		if same[f].size() >= 6: out.append([f, "many", same[f]])
		else: out.append_array(same[f])
	return out

static var land_forms := {}                 # file -> [[mesh, its place in the model, material, small, casts a shadow]]: made while loading, copying a mesh takes too long while he walks
func _land_form(file: String) -> Array:
	if land_forms.has(file): return land_forms[file]
	land_forms[file] = []
	var one := _model(assets_base, {"file": file})
	if one == null: return []
	world.add_child(one)
	if scape.WALLS.any(func(w): return file.contains(w)): scape.open_walls(one)
	var flat: bool = ["Cobble", "Reeds", "Slab", "Sand_"].any(func(w): return file.contains(w))      # no shadow worth its price
	for m: MeshInstance3D in one.find_children("*", "MeshInstance3D", true, false):
		var mesh: Mesh = m.mesh
		var paint: Material = m.material_override
		if range(mesh.get_surface_count()).any(func(q): return m.get_surface_override_material(q) != null):
			if mesh.get_surface_count() == 1: paint = m.get_active_material(0)
			else:
				mesh = mesh.duplicate()
				for q in mesh.get_surface_count(): mesh.surface_set_material(q, m.get_active_material(q))
		land_forms[file].append([mesh, world.global_transform.affine_inverse() * m.global_transform, paint, mesh.get_aabb().get_longest_axis_size() < 45.0, not flat])
	world.remove_child(one)
	one.queue_free()
	return land_forms[file]

func _put_many(k: int, file: String, places: Array) -> void:
	var to: Vector3 = scape.shift(k)
	var spots: Array = places.map(func(i): return Transform3D(Basis(Vector3.UP, deg_to_rad(float(i[4]))).scaled(Vector3.ONE * float(i[5])), _at(i[1] + to.x, i[2] + to.y, i[3] + to.z) - scape.root.position))
	for f in _land_form(file):
		var groups: Dictionary = scape._sorted(spots, 224.0 if f[3] else 448.0)
		for g in groups:
			var inst: MultiMeshInstance3D = scape._group([f[0], f[1], f[2], 0.0, 220.0 if f[3] else 0.0, GeometryInstance3D.SHADOW_CASTING_SETTING_ON if f[4] else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF], groups[g])
			scape.root.remove_child(inst)
			scape.parts[k].add_child(inst)
			if scape.WALLS.any(func(w): return file.contains(w)): scape.wall_boxes[inst] = true

func _put_item(k: int, i: Array) -> void:
	if not scape.parts.has(k): return
	var things_: Node3D = scape.parts[k]
	var to: Vector3 = scape.shift(k)
	if i[1] is String:
		_put_many(k, i[0], i[2])
		return
	if k == 425 and not _flag("0.0") and str(i[0]).ends_with("Log_Bridge.glb"):
		_broken_bridge(Vector2(i[1] + to.x, i[2] + to.y), things_)
		return
	var n := _model(assets_base, {"file": i[0]})
	if n == null: return
	things_.add_child(n)
	n.set_meta("file", str(i[0]))         # door.gd reads it
	if str(i[0]).begins_with("greenmaze_things/"):      # pieces of the cliffs: the very stone of the land (recipes/greenmaze_things.py)
		for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
			for q in m.mesh.get_surface_count():
				var own: Material = m.mesh.surface_get_material(q)
				if own != null and own.resource_name.begins_with("route_rock_land"): m.set_surface_override_material(q, scape._stone())
	if scape.WALLS.any(func(w): return str(i[0]).contains(w)): scape.open_walls(n)
	n.position = _at(i[1] + to.x, i[2] + to.y, i[3] + to.z) - scape.root.position
	n.rotation_degrees.y = i[4]
	n.scale = Vector3.ONE * float(i[5])
	for l in n.find_children("*", "OmniLight3D", true, false):
		l.distance_fade_enabled = true
		l.distance_fade_begin = 60.0         # the lens goes back 40 m
		l.distance_fade_length = 20.0

func _fill_part(k: int) -> void:
	if scape.parts.has(k): scape.parts[k].queue_free()
	var things_ := Node3D.new()
	scape.root.add_child(things_)
	scape.parts[k] = things_
	scape.states[k] = _state_of(k)
	var to: Vector3 = scape.shift(k)
	for i in _items_of(k): _put_item(k, i)
	if k == 426: Plunge.brook(self, things_, to)

var sun_far: DirectionalLight3D = null
func _lighter() -> void:               # what costs much and is not seen in a wide landscape (measured 2026-12-25 in 439: 38 -> 60 pictures a second together with the grass in tiles)
	for we in find_children("*", "WorldEnvironment", true, false): we.camera_attributes = null      # blur of the distance: the haze does it
	dof = null
	# 2026-12-25, 451: MSAA 2x -> SMAA + 3 ms (and no white rims round the grass before water), no ambient occlusion + 2 ms (no difference to be seen out here), ground shader + 4 ms: 46 -> 69
	RenderingServer.directional_shadow_atlas_set_size(4096, true)
	RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_LOW)
	get_viewport().msaa_3d = Viewport.MSAA_DISABLED
	get_viewport().screen_space_aa = Viewport.SCREEN_SPACE_AA_SMAA
	for we in find_children("*", "WorldEnvironment", true, false): we.environment.ssao_enabled = false
	for l in find_children("*", "DirectionalLight3D", true, false):
		l.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
		l.directional_shadow_split_1 = 0.38
		l.directional_shadow_max_distance = 46.0
		if l.shadow_enabled: sun_far = l

func _heavier() -> void:               # back to the settings of the project for the rooms without landscape (they outlast a change of the scene)
	RenderingServer.environment_set_ssao_quality(RenderingServer.ENV_SSAO_QUALITY_MEDIUM, true, 0.5, 2, 50, 300)
	RenderingServer.directional_shadow_atlas_set_size(ProjectSettings.get_setting("rendering/lights_and_shadows/directional_shadow/size"), true)
	RenderingServer.directional_soft_shadow_filter_set_quality(ProjectSettings.get_setting("rendering/lights_and_shadows/directional_shadow/soft_shadow_filter_quality"))
	get_viewport().msaa_3d = ProjectSettings.get_setting("rendering/anti_aliasing/quality/msaa_3d")
	get_viewport().screen_space_aa = ProjectSettings.get_setting("rendering/anti_aliasing/quality/screen_space_aa")

func _exit_tree() -> void:
	doors.finish()
	for p in song_jobs: WorkerThreadPool.wait_for_task_completion(song_jobs[p])
	song_jobs.clear()
	if scape != null: _heavier()

func _going() -> void:                 # place.gd, right before the scene changes
	doors.shut()
	if scape != null: scape.release()

# ---- house doors that swing open (door.gd); the way in begins REST passes later, as in the original ----
const Door := preload("res://door.gd")
static var doors := Door.new()         # the houses stay when he goes in, so do their doors
var door_wait := -1
var door_of := {}
func _tend_doors() -> void:
	doors.tend(self)
	if door_wait < 0: return
	door_wait -= 1
	if door_wait < 0:
		to_room = int(door_of.room)
		_leave("res://room.tscn", -Vector2(door_of.dir[0], door_of.dir[1]))

func _stick() -> Vector2:
	return Vector2.ZERO if door_wait >= 0 else super()
func _buttons() -> Array:
	var b: Array = super()
	return b.map(func(_x): return false) if door_wait >= 0 else b

# ---- one land without borders (user 2026-12-25: 'es sollte einfach keinen Wechsel geben, das Ganze ist eine Landschaft') ----
# The scene, Nigel, the camera, the land and all things in it stay as they are; only the counting moves on: number, data and cells of the room, the zero point (ORIGIN, FLOOR) and who lives there.
# Everybody in the neighbouring rooms is there before (`folk`: pictures that stand and breathe); when he comes over, the living ones take their places one after the other, and those of the room behind him become pictures.
# Whom he has beaten stays away until he has been two rooms further.
static var books := {}                 # room -> {"data", "cells", "state"}, read once
var came_from := 0
# He must never hang in the air (user 2026-12-26: 'springen und springen, komme nur immer hoeher'): where no cell of the room he is counted in lies under him he could stand on nothing and jump on.
# First the neighbour whose ground it is takes over, else he is back where he last stood.
var good_at := Vector3.INF
var no_ground := 0
func _never_in_the_air() -> void:
	if scape == null or leaving != "" or held or walk_left > 0: return
	if _ground_at(pos.x, pos.y, pos.z + 0.5, true) != null:
		no_ground = 0
		if grounded: good_at = pos
		return
	# a corner of him against a bank beside him is no hole: at the next jump he is above it.  A hole is: no cell under a corner at any height, or he has already climbed by it
	if _ground_at(pos.x, pos.y, 998.0, true) != null and (good_at == Vector3.INF or pos.z < good_at.z + 40.0):
		no_ground += 1
		if no_ground < 6 or not grounded: return
		no_ground = 0
		var top := -1e9                    # walking does not free him there, every step is barred (user 2026-12-26: 'laeuft auf der Stelle'): he steps up on the bank, if it is no higher than a jump
		for d in [Vector2(-HALF, -HALF), Vector2(HALF, -HALF), Vector2(-HALF, HALF), Vector2(HALF, HALF)]:
			top = maxf(top, cells[Vector2i(floori((pos.x + d.x) / 16.0), floori((pos.y + d.y) / 16.0))][0])
		if top > pos.z and top <= pos.z + 28.0:
			print("route: up on the bank in %d at (%.0f, %.0f), %.0f to %.0f" % [number, pos.x, pos.y, pos.z, top])
			pos.z = top
		return
	no_ground += 1
	if no_ground < 6: return
	no_ground = 0
	var w: Vector3 = pos + scape.shift(number)
	for to in scape.info.rooms:
		var n := int(to)
		if n == number or not _built(n) or sham != null and n in OUT_OF_TOWN or n == 31 and _gate_shut(): continue
		var q: Vector3 = w - scape.shift(n)
		if absf(q.x) > 1600.0 or absf(q.y) > 1600.0: continue
		var c = _book(n).cells.get(Vector2i(floori(q.x / 16.0), floori(q.y / 16.0)))
		if c != null and not c[1] and c[0] <= q.z + 20.0 and books[n].get("beyond", {}).get(Vector2i(floori(q.x / 16.0), floori(q.y / 16.0)), n) == n:
			print("route: over the ground of %d, counted in %d" % [n, number])
			came_from = 0
			_move_on(n)
			return
	if good_at != Vector3.INF:
		print("route: no ground in %d at (%.0f, %.0f), back to (%.0f, %.0f)" % [number, pos.x, pos.y, good_at.x, good_at.y])
		pos = good_at
		prev_pos = pos
		jump_i = -1
var came_at := Vector2.INF
var go_on := 0                         # the room he is about to enter
var folk := {}                         # room -> [{"nodes", "ap", "e", "foe", "k"}]
var left_alive := {}                   # room -> numbers of the enemies that were still standing when he left
var coming: Array = []                 # [number, entry] of the enemies that still have to take their places
var beyond: Array = []                 # pictures still to be made: [room, entry, "foe" | "one" | "chest", number]
var beyond_wait := 40
static var songs := {}                 # piece -> [stream, loudness], loaded beside the game
static var song_jobs := {}

func _book(n: int) -> Dictionary:
	if not books.has(n):
		var d = JSON.parse_string(FileAccess.get_file_as_string(_out_path(n)))
		books[n] = {"data": d}
	if not books[n].has("cells") or books[n].state != _state_of(n):
		_raw(n)
		books[n].cells = _shared(n)
	return books[n]

func _raw(n: int) -> Dictionary:       # what the room itself knows of the ground
	if not books.has(n): books[n] = {"data": JSON.parse_string(FileAccess.get_file_as_string(_out_path(n)))}
	if not books[n].has("raw") or books[n].state != _state_of(n):
		books[n].state = _state_of(n)
		books[n].raw = _cells_of(n, books[n].data)
		books[n].line = books[n].get("beyond", {}).duplicate()
		books[n].line_soft = books[n].get("soft", {}).duplicate()
		for k in books: if n in books[k].get("with", []): books[k].erase("cells")      # who shares its ground reads it again
	return books[n].raw

# Round every border both rooms know the same ground (user 2026-12-26: 'unsichtbare Wand', then up into the sky jump by jump): the strip of the neighbour in rooms/insel.walk is narrow and in some 900 cells the neighbour itself had no ground there.
# Only near places where one can cross anyway (buckets of 8 cells and those round them, more than the 110 units of _over_the_border), so no new way comes into being.
func _shared(n: int) -> Dictionary:
	var out: Dictionary = books[n].raw.duplicate()
	if scape == null or not scape.has(n): return out
	var own: Array = scape.info.rooms[str(n)]
	var line: Dictionary = books[n].get("line", {})      # the strip as the file has it
	var with := {}
	for e in books[n].data.exits: if scape.has(int(e.to)): with[int(e.to)] = true
	for k in line: if scape.has(line[k]): with[line[k]] = true
	books[n].beyond = line.duplicate()
	books[n].soft = books[n].get("line_soft", {}).duplicate()
	books[n]["with"] = with.keys()
	for m in with:
		if m == n or m in [31, 32] or n in [31, 32] or not FileAccess.file_exists(_out_path(m)): continue      # the castle: gate and guards decide, as in tools/landscape.py
		var theirs := _raw(m)
		var other: Array = scape.info.rooms[str(m)]
		var by := Vector2i(roundi((other[0] - own[0]) / 16.0), roundi((other[1] - own[1]) / 16.0))
		var dz: float = other[2] - own[2]
		var near := {}
		var mark := func(c: Vector2i) -> void:
			var b := Vector2i(c.x >> 3, c.y >> 3)
			if near.has(b) and near[b]: return
			for y in range(-1, 2): for x in range(-1, 2): if not near.has(b + Vector2i(x, y)): near[b + Vector2i(x, y)] = false
			near[b] = true
		var line_m: Dictionary = books[m].get("line", {})
		for k in line: if line[k] == m: mark.call(k)
		for k in line_m: if line_m[k] == n: mark.call(k + by)
		for e in books[n].data.exits: if int(e.to) == m: mark.call(Vector2i(floori(e.at[0] / 16.0), floori(e.at[1] / 16.0)))
		for k in theirs:
			var c: Vector2i = k + by
			if out.has(c) or not near.has(Vector2i(c.x >> 3, c.y >> 3)): continue
			out[c] = [theirs[k][0] + dz, theirs[k][1]]
			var whose: int = line_m.get(k, m)
			if whose != n: books[n].beyond[c] = whose
			if books[m].get("line_soft", {}).has(k): books[n].soft[c] = true
	return out

func _cells_of(n: int, d: Dictionary) -> Dictionary:
	var out := {}
	var cells_path := assets_base.path_join("rooms/room%d_cells.json" % n)
	if FileAccess.file_exists(cells_path):
		for c in JSON.parse_string(FileAccess.get_file_as_string(cells_path)).cells:
			out[Vector2i(int(c[0]), int(c[1]))] = [int(c[2]) * 16.0, int(c[3]) != 0]
	var broken := n == 425 and not _flag("0.0")
	for c in d.get("extra_cells", []) if not broken else []:      # the mended bridge
		out[Vector2i(int(c[0]), int(c[1]))] = [int(c[2]) * 16.0, false]
	for c in d.get("soft", []):            # beds of flowers
		out[Vector2i(int(c[0]), int(c[1]))] = [c[2] * 16.0, false]
	for q in d.get("shafts", []):          # the well: one drops into the dark, as deep as he can still climb out by a jump
		for c in q.cells: out[Vector2i(int(c[0]), int(c[1]))] = [float(q.floor), false]
	for c in d.get("way", []):             # the path outside the map, up to where it leaves the lawn
		var k := Vector2i(int(c[0]), int(c[1]))
		if not out.has(k): out[k] = [c[2] * 16.0, false]
	if scape != null and scape.has(n):     # the piece of way beyond the border as the neighbour has it: some passages of the original lie half a cell beside each other (450 / 448), he would stand on nothing after the border
		var own: Array = scape.info.rooms[str(n)]
		for e in d.exits:
			if not scape.has(int(e.to)): continue
			var other: Array = scape.info.rooms[str(int(e.to))]
			if not books.has(int(e.to)): books[int(e.to)] = {"data": JSON.parse_string(FileAccess.get_file_as_string(_out_path(int(e.to))))}
			for c in books[int(e.to)].data.get("way", []):
				var k := Vector2i(int(c[0]) + roundi((other[0] - own[0]) / 16.0), int(c[1]) + roundi((other[1] - own[1]) / 16.0))
				if not out.has(k): out[k] = [c[2] * 16.0 + other[2] - own[2], false]
		var walk: Dictionary = scape.walk.get(str(n), {})      # the meadow beside the room, bushes and stones as high as they are drawn (tools/landscape.py)
		var beyond_ := {}
		for c in walk.get("set", []):
			var k := Vector2i(int(c[0]), int(c[1]))
			out[k] = [float(c[2]), int(c[3]) != 0]
			if int(c[4]) != n: beyond_[k] = int(c[4])
		var firs := {}                         # as high as the sky: no jump ends on a fir.  In a room that is a maze (land_<area>.json) also where a fir of the drawing was left out behind the first row, he would stand on nothing
		var thick := {}
		if scape.info.get("maze", []).any(func(v): return int(v) == n): for i in d.items: if str(i[0]).ends_with("/Pine.glb"): thick[Vector2i(floori(i[1] / 16.0), floori(i[2] / 16.0))] = true
		var from := Vector2i(roundi(own[0] / 16.0), roundi(own[1] / 16.0))
		# Old flower-bed overrides can reopen a planted cell. Close it before
		# neighbouring bushes are checked for a walkable ledge.
		for k in out:
			if scape.maze_firs.has(k + from):
				out[k][1] = true
				firs[k] = true
			elif out[k][1] and (thick.has(k) or scape.fir_at(k + from)):
				firs[k] = true
		# a bush or stone one step below a ledge, its top as high as the ledge: he walks on over it.  It was shut, he hung at the edge of a meadow and saw nothing there (user 2026-12-27; 680 places, tools/find_unseen.py)
		for again in 3:                       # rows of them, one after the other
			for c in walk.get("set", []):
				var k := Vector2i(int(c[0]), int(c[1]))
				if int(c[3]) == 0 or not out[k][1] or firs.has(k): continue
				for w in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
					var q = out.get(k + w)
					if q != null and not q[1] and absf(q[0] - float(c[2])) < 3.0:
						out[k] = [float(c[2]), false]
						break
		# the Greenmaze: a drawn bush that is a STEP of a way (one step higher ground on one side, one step lower on the other) is walked over as in the original; it was shut, he hung at the end of the lane of 563 and no scene could lead him out (2026-12-31)
		if not thick.is_empty():
			var steps := []
			for c in walk.get("set", []):
				var k := Vector2i(int(c[0]), int(c[1]))
				if int(c[3]) == 0 or not out[k][1] or firs.has(k): continue
				var up := false
				var down := false
				for w in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
					var q = out.get(k + w)
					if q == null or q[1]: continue
					up = up or absf(q[0] - float(c[2]) - 16.0) < 3.0
					down = down or absf(float(c[2]) - 16.0 - q[0]) < 3.0
				if up and down: steps.append(k)
			for k in steps: out[k] = [roundf(out[k][0] / 16.0) * 16.0, false]
			if not steps.is_empty(): print("route: %d bushes on the ways of %d are steps %s" % [steps.size(), n, steps.slice(0, 12)])
		for c in Landscape.open_cells().get(str(n), []): out[Vector2i(int(c[0]), int(c[1]))] = [float(c[2]), false]
		for c in Landscape.more_bushes().get(str(n), []): out[Vector2i(int(c[0]), int(c[1]))] = [float(c[2]) + BUSH_HIGH, true]      # shut in the map of the original, nothing was drawn there: a bush now
		for k in firs: out[k] = [out[k][0] + FIR_HIGH, true]
		books[n].beyond = beyond_
		var soft := {}
		for y in walk.get("soft", []).size():
			var row: String = walk.soft[y]
			for x in row.length(): if row[x] == "1": soft[Vector2i(int(walk.x) + x, int(walk.y) + y)] = true
		# Use the ordinary box collision on actual steps, also when the same
		# ground is loaded through a neighbouring room. Never open a blocked cell.
		for k in out:
			if not out[k][1] and scape.jump_steps.has(k + from):
				out[k] = [scape.jump_steps[k + from] - own[2], false]
				soft.erase(k)
		Hand.walk_over(scape, n, out, soft)      # changed by hand (Build Mode)
		books[n].soft = soft
	return out

func _over_the_border() -> int:        # the neighbouring room whose land he has just entered (8 units beyond the middle of the passage, so turning round on the spot does not count to and fro)
	if scape == null or leaving != "" or walk_left > 0 or not grounded or talk_mode != "" or held or not carry_free(): return 0
	for e in data.exits:
		if not scape.has(int(e.to)) or not _built(int(e.to)) or int(e.to) == 31 and _gate_shut() or sham != null and int(e.to) in OUT_OF_TOWN: continue
		if (Vector2(pos.x, pos.y) - Vector2(e.at[0], e.at[1])).dot(Vector2(e.dir[0], e.dir[1])) > -8.0 or not Rect2(e.zone[0], e.zone[1], e.zone[2], e.zone[3]).grow(14.0).has_point(Vector2(pos.x, pos.y)): continue
		return int(e.to)
	var c := Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))      # over the meadow, beside the way
	if books.has(number) and books[number].get("beyond", {}).has(c):
		var to: int = books[number].beyond[c]
		if to == came_from and Vector2(pos.x, pos.y).distance_to(came_at) < 110.0: return 0      # just come from there: the two rooms do not always agree on the border, he would go to and fro on one spot (454 / 633)
		if data.exits.any(func(e): return int(e.to) == to and (Rect2(e.zone[0], e.zone[1], e.zone[2], e.zone[3]).grow(14.0).has_point(Vector2(pos.x, pos.y)) or _before(e))): return 0      # in the passage itself its middle counts
		if scape.has(to) and _built(to) and not (sham != null and to in OUT_OF_TOWN): return to
	return 0

func _before(e: Dictionary) -> bool:      # on the way to the middle of the passage (its room side, up to seven cells): 564 / 572 the strip of the land gave that piece to the neighbour, he went over, back and over again
	var by := Vector2(pos.x, pos.y) - Vector2(e.at[0], e.at[1])
	var dir := Vector2(e.dir[0], e.dir[1])
	return by.dot(dir) > -10.0 and by.dot(dir) < 112.0 and absf(by.dot(Vector2(-dir.y, dir.x))) < 34.0

func carry_free() -> bool: return true      # hands.gd

# In the shape of Pockets he does not get out of Mercator: Friday stops him at the gates (user 2026-12-25: 'dass einen Friday aufhaelt'; our own scene and lines, in the original he just loses the shape outside)
const OUT_OF_TOWN := {454: 74.0, 457: 24.0}      # so far before the border she stops him: inside, some steps before the gate (gates at 704 in 633, 48 in 637)
var stop_n := 0                        # 1 = she speaks, 2 = he goes a few steps back
var stop_dir := Vector2.ZERO
var stop_in := false                   # she sat in the pack before
func _stopped_at_gate() -> void:
	if stop_n == 1:
		if talk_mode != "": return
		stop_n = 2
		hover_at = Vector3.INF
		fly_look = NAN
		if stop_in: _call_friday()
		walk_dir = stop_dir
		walk_left = 24
		return
	if stop_n == 2:
		if walk_left <= 0: stop_n = 0
		return
	if sham == null or leaving != "" or walk_left > 0 or not grounded or talk_mode != "" or held: return
	for e in data.exits:
		if not OUT_OF_TOWN.has(int(e.to)): continue
		var dir := Vector2(e.dir[0], e.dir[1])
		var by := Vector2(pos.x, pos.y) - Vector2(e.at[0], e.at[1])
		if by.dot(dir) > OUT_OF_TOWN[int(e.to)] or absf(by.dot(Vector2(-dir.y, dir.x))) > 46.0: continue
		stop_n = 1
		stop_dir = dir
		stop_in = fly_mode in ["", "back", "call"]
		if flyer != null:
			if fly_mode != "hover": _friday_is_out()
			hover_at = Vector3(pos.x - dir.x * 22.0, pos.y - dir.y * 22.0, pos.z + 30.0)      # right in his way
			fly_look = atan2(dir.x, dir.y)
		vel = Vector2.ZERO
		facing = atan2(-dir.x, -dir.y)
		texts["FRI_GATE1"] = {"t": "Stop right there, Nigel! You can't go outside looking like that!"}
		texts["FRI_GATE2"] = {"t": "Weren't we on our way to Madame Yard's? Come on, back into town!"}
		talk_npc = {}
		talk_entry = {"lines": ["FRI_GATE1", "FRI_GATE2"]}
		talk_queue = talk_entry.lines.duplicate()
		talk_asked = false
		print("route: Friday stops him at the gate to %d" % int(e.to))
		_next_message()
		return

const OutArrow := preload("res://stair_arrow.gd")
var holes_shown := {}                  # rooms whose holes in the ground have their arrow already (460 461): they stay when he goes on, as all things of the land do
func _hole_arrows() -> void:
	if holes_shown.has(number): return
	holes_shown[number] = true
	for q in OutArrow.places(number): OutArrow.put(world, _at(q[0], q[1], float(q[2]) + OutArrow.DOWN), false)

func _physics_process(dt: float) -> void:
	if go_on > 0:
		came_from = number
		_move_on(go_on)
		came_at = Vector2(pos.x, pos.y)
		go_on = 0
	elif scape != null:
		take_jobs()
		_settle_in()
		_look_beyond()
		_never_in_the_air()
		_hole_arrows()
	_tend_doors()
	super(dt)
	_stopped_at_gate()

# what belongs to a room only, as it is before anything happens (taken from the scene before it is filled, _ready)
const OF_A_ROOM := ["slot", "temp", "play", "play_jump", "story_room", "blocker", "walk_to", "cam_near", "cam_scene", "walk_face", "after_talk", "chests", "taking", "opened_now", "signs", "boards", "ladders", "rail",
			"told", "to_out", "to_room", "stay", "to_dun", "which", "gate", "gate_t", "ways", "ways_at", "ways_z", "relief", "lock", "kayla_hidden", "after", "sails", "asked", "on_raft", "watch", "yaw_before"]
var fresh := {}
func _move_on(to: int) -> void:
	var t := Time.get_ticks_usec()
	var from := number
	var by: Vector3 = scape.shift(to)
	var flat := Vector2(by.x, by.y)
	# who stays behind
	var stay_: Array = []
	var alive: Array = []
	for d in foes:
		if d.health > 0 and d.act != "Fall" and d.act != "Gone":
			alive.append(int(d.get("k", -1)))
			if d.has("look") and d.look.get("worm", false):      # of a worm only its mound is seen
				_earth(d).still(_at(d.pos.x, d.pos.y, d.floor))
				d.node.queue_free()
				if d.has("cloud"): d.cloud.queue_free()
				stay_.append({"nodes": [d.earth], "ap": null, "foe": true, "k": int(d.get("k", -1))})
				continue
			var nodes: Array = [d.node]
			if d.has("parts"): Minds._fade(d, 1.0)
			d.node.visible = true
			d.node.scale = Vector3.ONE
			if d.has("buds"): nodes.append(d.buds)
			stay_.append({"nodes": nodes, "ap": d.ap, "foe": true, "k": int(d.get("k", -1))})
			d.ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_IDLE
			_breathe(d.ap)
		else:
			d.node.queue_free()
			if d.has("buds"): d.buds.queue_free()
		for k in ["cloud", "pop", "spores", "heap", "wisp", "earth"]: if d.has(k): d[k].queue_free()
	for c in coming: alive.append(c[0])      # he only ran through
	coming.clear()
	# as in the original every room is filled anew when he comes in: who was beaten stands again once he has left the room (user 2026-12-31: 'mach es wie im original'); left_alive stays empty
	var kept_: Array = foes.map(func(d): return d.node)
	for q in late: q.call()              # he ran through before all stood
	late.clear()
	for d in people + things:
		if not d.has("node") or d.node == null or d.node in kept_: continue
		kept_.append(d.node)
		d.node.remove_meta("taken")
		stay_.append({"nodes": [d.node], "ap": d.get("ap"), "foe": false, "k": -1, "chest": d.get("type", 0) == 18 and d.kind == "thing"})
	folk[from] = folk.get(from, []) + stay_
	# the next room
	var t0 := Time.get_ticks_usec()
	for v in fresh:
		var w = fresh[v]
		set(v, w.duplicate() if w is Dictionary or w is Array else w)
	var t2 := Time.get_ticks_usec()
	foes.clear()
	people.clear()
	things.clear()
	npcs.clear()
	var before := _music_piece()
	number = to
	var b := _book(to)
	data = b.data
	cells = b.cells.duplicate()
	journey.from = "out%d" % from
	for k in ["ride", "bird", "at", "fall", "which"]: journey.erase(k)
	ORIGIN -= flat
	FLOOR += by.z
	pos -= by
	prev_pos -= by
	good_at -= by
	cam_z -= by.z
	lock_at -= by
	dodge_at -= by
	for g in bags: g.pos -= by
	scape.off += by
	armed = true
	var t1 := Time.get_ticks_usec()
	ready_ones.clear()                    # who stands there as a picture already becomes the person
	for f in folk.get(to, []):
		if not f.foe and f.get("file", "") != "" and is_instance_valid(f.nodes[0]):
			if not ready_ones.has(f.file): ready_ones[f.file] = []
			ready_ones[f.file].append(f.nodes[0])
	on_the_way = true
	late.clear()
	_add_people(assets_base)
	on_the_way = false
	ready_ones.clear()
	_setup_gate()
	for f in folk.get(to, []).filter(func(f): return not f.foe and not f.get("chest", false)): _let_go(f)
	var k := 0
	for e in data.get("foes", []) if OS.get_environment("LANDSTALKER_GODOT_EMPTY") == "" else []:
		if not left_alive.has(to) or k in left_alive[to]: coming.append([k, e])
		k += 1
	left_alive.erase(to)
	folk[to] = folk.get(to, []).filter(func(f): return f.foe or f.get("chest", false))
	for n in left_alive.keys():
		if not _beside(n): left_alive.erase(n)
	beyond.clear()
	beyond_wait = 20
	var k_ := 0                           # who was beaten in the room he left stands there again at his place right away, so nobody appears when he comes back (user 2026-12-31)
	for e in _book(from).data.get("foes", []) if OS.get_environment("LANDSTALKER_GODOT_EMPTY") == "" and from != to and _beside(from) else []:
		if not k_ in alive: beyond.append([from, e, "foe", k_])
		k_ += 1
	if _music_piece() != before: _change_song(before)
	_shape_here()
	print("route: on into %d at (%.0f, %.0f), %.1f ms (behind %.1f, new %.1f, book %.1f, people %.1f)" % [number, pos.x, pos.y, (Time.get_ticks_usec() - t) / 1000.0, (t0 - t) / 1000.0, (t2 - t0) / 1000.0, (t1 - t2) / 1000.0, (Time.get_ticks_usec() - t1) / 1000.0])

# Beaten enemies stay down while he is in the room; they stand again once he has left it, as in the original (_move_on).  Only the ghosts of a heap of bones come back by themselves, as in the original (CheckRespawnGhost).
func _back_by_time(d: Dictionary) -> bool: return int(d.get("type", -1)) in NEST_GHOSTS

func _beside(n: int) -> bool: return n == number or data.exits.any(func(e): return int(e.to) == n)

func _let_go(f: Dictionary) -> void:
	for n in f.nodes: if is_instance_valid(n) and not n.has_meta("taken"): n.queue_free()

var ready_ones := {}                   # file -> figures
func _model(base: String, entry: Dictionary) -> Node3D:
	if ready_ones.has(entry.file) and not ready_ones[entry.file].is_empty():
		var n: Node3D = ready_ones[entry.file].pop_back()
		n.get_parent().remove_child(n)
		n.set_meta("taken", true)
		n.set_meta("file", entry.file)
		n.visible = true
		var ap := _find_player(n)
		if ap: ap.active = true
		return n
	return super(base, entry)

var on_the_way := false
var late: Array = []                   # what is set up one after the other in the passes after a border (chests)
func _settle_in() -> void:             # one enemy a pass takes his place, his picture goes in the same moment
	if not late.is_empty() and pass_no % 3 == 0:
		late.pop_front().call()
		if late.is_empty():
			for f in folk.get(number, []).filter(func(f): return f.get("chest", false)):
				_let_go(f)
				folk[number].erase(f)
	if coming.is_empty() or pass_no % 2 == 1: return
	var c: Array = coming.pop_front()
	var was := {}
	for f in folk.get(number, []):
		if f.foe and f.k == c[0] and is_instance_valid(f.nodes[0]): was = f
	var at := Vector3.INF
	var face := 0.0
	if not was.is_empty():
		folk[number].erase(was)
		at = was.nodes[0].position
		face = was.nodes[0].rotation.y
		was.nodes[0].visible = true
		if was.ap != null: was.ap.active = true
		if c[1][0] in ["slime", "orc"] or not BUDS.has(int(c[1][1])) and not int(c[1][1]) in WORMS: stand_in = was.nodes[0]
		else: _let_go(was)                 # mushrooms: the picture is only the three buds
	_spawn_foe(assets_base, c[1], c[0])
	stand_in = null
	if at != Vector3.INF and not foes.is_empty() and foes[-1].k == c[0] and foes[-1].act != "Asleep" and _cell_top(at.x + ORIGIN.x, at.z + ORIGIN.y) != null:      # where he stood when he was left
		foes[-1].pos = Vector3(at.x + ORIGIN.x, at.z + ORIGIN.y, at.y - FLOOR)
		foes[-1].prev = foes[-1].pos
		foes[-1].face = face

# Who is about in the rooms next to his: seen from here, they stand where he will meet them.  One after the other while he walks, which also brings their models into memory.
func _look_beyond() -> void:
	if pass_no % 20 == 0: _wake_beyond()
	if beyond_wait > 0:
		beyond_wait -= 1
		if beyond_wait > 0 or OS.get_environment("LANDSTALKER_GODOT_EMPTY") != "": return
		for n in folk.keys():
			if _beside(n) or n == number: continue
			for f in folk[n]: for q in f.nodes: if is_instance_valid(q): _melt(q, false)
			folk.erase(n)
		for e in data.exits:
			var to := int(e.to)
			if not scape.has(to) or not _built(to): continue
			beyond.append([to, null, "book", 0])
			if folk.has(to): continue
			folk[to] = []
			var d: Dictionary = _book(to).data
			var k := 0
			for f in d.get("foes", []):
				if not left_alive.has(to) or k in left_alive[to]: beyond.append([to, f, "foe", k])
				k += 1
			if _story_of(to if to != 601 else 601 if not _flag("2.4") else 602 if not _flag("2.5") else 603).is_empty():
				for f in d.get("people", []): beyond.append([to, f, "one", -1])
			else: beyond.append([to, null, "story", -1])
			for f in d.get("fixed", []): if f.kind == "chest" and (not f.has("shows") or str(f.shows) not in ["foes", "step"] and _flag(str(f.shows))): beyond.append([to, f, "chest", -1])
		return
	if beyond.is_empty() or pass_no % 9 != 0: return
	var b: Array = beyond.pop_front()
	var to: int = b[0]
	if b[2] == "book":
		if scape.parts.has(to) and scape.states.get(to, true) != _state_of(to): _fill_part(to)
		var d: Dictionary = _book(to).data
		_fetch_song(_next_piece(to))
		if to == 433: for f in ["Stone_Gate", "Stone_Gate_Slab"]: _warm(_near_file("swamp_things/%s.glb" % f))
		for f in d.get("foes", []):
			_warm(assets_base.path_join("game/near/slime/Slime.glb" if f[0] == "slime" else "game/near/orc/%s.glb" % ORC_FILES[int(f[1])] if f[0] == "orc" else "game/near/%s" % f[0]))
			if BUDS.has(int(f[1])): _warm(_near_file("mushroom_buds/Buds_%s.glb" % BUDS[int(f[1])]))
		for f in d.get("people", []): _warm(_near_file(f[0]))
		for f in ["massan_household/Chest.glb", "massan_household/Chest_Lid.glb"]: _warm(_near_file(f))
		for t in _story_of(to).get("things", []): if PEOPLE.has(int(t.type)) and PEOPLE[int(t.type)][0] != "": _warm(_near_file(PEOPLE[int(t.type)][0]))
		return
	if warming > 0:                        # first all models are in memory
		beyond.push_front(b)
		return
	var by: Vector3 = scape.shift(to)
	if b[2] == "story":
		_story_beyond(to, by)
		return
	var e = b[1]
	if b[2] == "one": _picture(to, _model(assets_base, {"file": e[0]}), Vector3(e[1], e[2], e[3]) + by, float(e[4]), false, -1, str(e[0]))
	elif b[2] == "chest":
		var n := _model(assets_base, {"file": "massan_household/Chest.glb"})
		var lid := _model(assets_base, {"file": "massan_household/Chest_Lid.glb"})
		if n == null or lid == null: return
		var both := Node3D.new()
		var known: String = journey.get("chests", {}).get("shrine/%d" % int(f_nr(e)), "")
		both.set_script(Chest_)
		world.add_child(both)
		both.setup(n, lid, Node3D.new(), "", known == "empty" or int(e.content) == 63, known == "open")
		_picture(to, both, Vector3(e.at[0], e.at[1], e.at[2]) + by, PI / 2 if int(e.get("dir", 0)) % 2 else 0.0, false, -1)
		folk[to][-1].chest = true
	else:
		var n: Node3D
		if e[0] == "slime":
			n = _load_glb(assets_base.path_join("game/near/slime/Slime.glb"))
			if n: n.set_meta("seen", Slime.dress(n, int(e[1])))
		elif e[0] == "orc": n = _load_glb(assets_base.path_join("game/near/orc/%s.glb" % ORC_FILES[int(e[1])]))
		elif BUDS.has(int(e[1])):
			_load_glb(assets_base.path_join("game/near/%s" % e[0])).free()      # into memory
			n = _model(assets_base, {"file": "mushroom_buds/Buds_%s.glb" % BUDS[int(e[1])]})
		elif int(e[1]) in WORMS:
			_load_glb(assets_base.path_join("game/near/%s" % e[0])).free()
			n = Burrow.new()
			n.still(Vector3.ZERO)
		else: n = _load_glb(assets_base.path_join("game/near/%s" % e[0]))
		_picture(to, n, Vector3(e[2], e[3], e[4]) + by, float(e[5]), true, b[3])

const Chest_ := preload("res://chest.gd")
func f_nr(e: Dictionary) -> int: return int(e.nr)

func _story_beyond(to: int, by: Vector3) -> void:      # the people of a room with a program stand where it begins
	var s := _story_of(_chapter(to))
	var gone := {}
	for h in s.hide: if _hidden_by(h): gone[int(h[0])] = true
	for t in s.things:
		if gone.has(int(t.i)) or not PEOPLE.has(int(t.type)) or PEOPLE[int(t.type)][0] == "": continue
		beyond.push_front([to, [PEOPLE[int(t.type)][0], t.x, t.y, t.z, [PI, PI / 2, 0.0, -PI / 2][int(t.dir) % 4]], "one", -1])
	for e in _book(to).data.get("people", []) if not _all_played(to) else []:      # the others, unless the story hides or plays them
		var out := false
		for k in s.spots:
			if absf(e[1] - s.spots[k][0]) < 9.0 and absf(e[2] - s.spots[k][1]) < 9.0 and (gone.has(int(k)) or s.things.any(func(t): return int(t.i) == int(k))): out = true
		if not out: beyond.push_front([to, e, "one", -1])

func _picture(room: int, n: Node3D, at: Vector3, face: float, foe: bool, k: int, file := "") -> void:
	if n == null: return
	if n.get_parent() == null: world.add_child(n)
	n.position = _at(at.x, at.y, at.z)
	n.rotation.y = face
	if pass_no > 60: _melt(n, true)
	var ap := _find_player(n)
	if ap != null: _breathe(ap)
	folk[room].append({"nodes": [n], "ap": ap, "foe": foe, "k": k, "file": file})

func _melt(n: Node3D, come: bool) -> void:      # who comes into sight or goes out of it far away fades
	var parts := n.find_children("*", "GeometryInstance3D", true, false)
	var t := create_tween()
	t.tween_method(func(v): for m in parts: if is_instance_valid(m): m.transparency = v, 1.0 if come else 0.0, 0.0 if come else 1.0, 0.7)
	if not come: t.tween_callback(func(): if is_instance_valid(n): n.queue_free())

func _breathe(ap: AnimationPlayer) -> void:
	for c in ["Stand", "Idle", "Crawl"]:
		if ap.has_animation(c):
			ap.get_animation(c).loop_mode = Animation.LOOP_LINEAR
			ap.play(c, 0.2)
			ap.seek(dice.randf() * ap.get_animation(c).length, true)
			return

func _wake_beyond() -> void:           # only who is near enough to be seen moves and is drawn
	for n in folk:
		for f in folk[n]:
			if not is_instance_valid(f.nodes[0]): continue
			var far: float = f.nodes[0].position.distance_to(hero.position) / 16.0
			var near: bool = far < 50.0
			if n != number: f.nodes[0].visible = far < 130.0 and not (f.nodes.size() > 1 and f.nodes[1].visible)
			if f.ap != null and is_instance_valid(f.ap): f.ap.active = near and not cam.is_position_behind(f.nodes[0].global_position)

func _next_piece(n: int) -> String:
	var own := number
	var d = data
	number = n
	data = _book(n).data
	var p := _music_piece()
	number = own
	data = d
	return p

func _fetch_song(p: String) -> void:   # read beside the game: a piece is some megabytes
	if songs.has(p) or song_jobs.has(p) or shot.has("file"): return
	var base := assets_base
	song_jobs[p] = WorkerThreadPool.add_task(func(): _put_song.call_deferred(p, _song(base, p)))
static func _put_song(p: String, s: Array) -> void:
	songs[p] = s
	if song_jobs.has(p):
		WorkerThreadPool.wait_for_task_completion(song_jobs[p])
		song_jobs.erase(p)

func _songs_new() -> void:
	songs.clear()
	super()
	if music != null:
		songs[_music_piece()] = [music.stream, music.volume_db]
		music_db = music.volume_db

func _change_song(_before: String) -> void:      # the old piece dies away, then the new one begins
	var p := _music_piece()
	var old := music
	music = null
	if old != null:
		var tw := create_tween()
		tw.tween_property(old, "volume_db", -46.0, 0.9)
		tw.tween_callback(old.queue_free)
	_fetch_song(p)
	var wait := create_tween()
	wait.tween_interval(0.8)
	wait.tween_callback(_start_song.bind(p))
func _start_song(p: String) -> void:
	if p != _music_piece() or music != null: return
	if not songs.has(p):
		if song_jobs.has(p): get_tree().create_timer(0.3).timeout.connect(_start_song.bind(p))
		return
	if songs[p].is_empty(): return
	music = AudioStreamPlayer.new()
	music.bus = "Music"
	music.stream = songs[p][0]
	music.volume_db = songs[p][1]
	music_db = songs[p][1]
	add_child(music)
	music.play()

func _haze(we: WorldEnvironment) -> void:      # far hills turn to the colour of the air
	var e := we.environment
	e.fog_enabled = true
	e.fog_light_color = Color(0.66, 0.79, 0.95)
	e.fog_light_energy = 0.95
	e.fog_density = 0.0024
	e.fog_aerial_perspective = 0.35
	e.fog_sky_affect = 0.0

func _sea_to_horizon(z: float) -> void:      # one water plane, the shader of the harbour (flow.gd)
	var from := _model(assets_base, {"file": "harbour_ground/Sea_128.glb"})
	if from == null: return
	for m: MeshInstance3D in from.find_children("*", "MeshInstance3D", true, false):
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var many := 72
		var mid: Vector2 = Vector2(scape.info.x + scape.info.w * scape.info.res / 2.0, scape.info.y + scape.info.h * scape.info.res / 2.0) - Vector2(scape.off.x, scape.off.y)
		var half: Vector2 = Vector2(scape.info.w, scape.info.h) * scape.info.res / 2.0 + Vector2(6600, 6600)
		for y in many:
			for x in many:
				for q in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
					var p: Vector2 = mid + ((Vector2(x, y) + q) / many * 2.0 - Vector2.ONE) * half
					st.set_normal(Vector3.UP)
					st.set_uv(Vector2(0.5, 0.5))
					st.add_vertex(Vector3(p.x, 0, p.y))
		var n := MeshInstance3D.new()
		n.mesh = st.commit()
		var blue := (m.get_active_material(0) as ShaderMaterial).duplicate() as ShaderMaterial      # the strong blue the coast of Ryuma had (flow_moat), with the swell of the open sea
		for c in [["deep_c", Color(0.03, 0.15, 0.48)], ["mid_c", Color(0.07, 0.29, 0.70)], ["swell_c", Color(0.10, 0.36, 0.76)], ["glint_c", Color(0.45, 0.76, 1.0)], ["calm", 0.6], ["level", scape.common.level], ["level_box", scape.level_box], ["level_base", float(scape.info.sea)]]: blue.set_shader_parameter(c[0], c[1])
		n.material_override = blue
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		scape.root.add_child(n)
		scape.mats.append(blue)
		n.position = _at(0, 0, z)
		break
	from.queue_free()

func _land(): return Landscape.of(number, assets_base)      # worlds/world_play.gd: an own world
func _build_training() -> Array:
	scape = _land()
	Slime.sunny = true
	cells = _book(number).cells.duplicate()
	var broken := number == 425 and not _flag("0.0")
	_build_ground()                    # far below: what one sees between the trees of the ring
	(world.get_child(world.get_child_count() - 1) as Node3D).position.y = FLOOR - 34.0
	if data.get("docks", false):       # open sea to the horizon: the plate would shine through it
		(world.get_child(world.get_child_count() - 1) as Node3D).visible = false
	var items := [{"file": "outdoor_ground/Out%d.glb" % int(data.ground_of), "at": Vector2.ZERO, "yaw": 0.0}]
	if scape != null:
		items.clear()
		(world.get_child(world.get_child_count() - 1) as Node3D).visible = false      # the green plate
		_build_landscape()
		for we in find_children("*", "WorldEnvironment", true, false): _haze(we)
		_lighter()
	for i in data.items if scape == null else []:
		if broken and str(i[0]).ends_with("Log_Bridge.glb"):
			_broken_bridge(Vector2(i[1], i[2]), world)
			continue
		items.append({"file": i[0], "at": Vector2(i[1], i[2]), "low": float(i[3]), "yaw": float(i[4]), "size": float(i[5]), "pos": (Vector2(i[1], i[2]) - ORIGIN) / CELL, "height": (FLOOR + i[3]) / CELL})
	if scape == null and number == 601 and not _flag("2.4"):     # the way behind the tavern goes round the two guards: a fence there as long as they stand (_guarded), no wall that nobody sees
		items.append({"file": "massan_square/FenceB.glb", "at": Vector2(452, 280), "low": 96.0, "yaw": 90.0, "size": 1.0, "pos": (Vector2(452, 280) - ORIGIN) / CELL, "height": (FLOOR + 96.0) / CELL})
	# trees on a high cliff throw no shadow: the cliff itself throws none, so single spots without a tree lay on the paths below (user 2026-12-24)
	var tops := {}
	for g in data.get("ground", []):
		tops[Vector2i(int(g[0]), int(g[1]))] = float(g[3]) * 16.0
	for e in items:
		if not str(e.file).ends_with("Pine.glb") or float(e.get("low", 0.0)) < 40.0:
			continue
		var c := Vector2i(floori(e.at.x / 16.0), floori(e.at.y / 16.0))
		for a in range(-10, 11, 2):
			for b in range(-10, 11, 2):
				if e.low - tops.get(c + Vector2i(a, b), 999.0) > 72.0: e.shade = false
	_mark_hedges(items.filter(func(e): return e.file == SHRUB))
	return items

func _broken_bridge(at: Vector2, into: Node3D) -> void:      # smashed by the people of Gumi: what is left of it hangs from both banks into the water
	for s in [-1.0, 1.0]:
		var n := _model(assets_base, {"file": "outdoor_things2/Log_Bridge.glb"})
		if n:
			into.add_child(n)
			n.scale = Vector3(1, 1, 0.36)
			n.position = _at(at.x + s * 1.5, at.y + s * 19.0, -4.0)
			n.rotation = Vector3(-s * 0.42, s * 0.06, s * 0.05)

# ---- coming and going --------------------------------------------------------------------------------------------------
func _arrive_here() -> void:
	if number == 426 and scape == null: Plunge.brook(self, world, Vector3.ZERO)
	if number == 426 and (journey.get("ride", false) or OS.get_environment("LANDSTALKER_GODOT_SPLASH") != ""):      # test aid: down the waterfall at once
		_start_splash()
		return
	if number == 148 and not journey.has("at") and str(journey.get("from", "")) != "dun149":      # the bird lets go of him
		pos = Vector3(328, 424, 176)
		prev_pos = pos
		grounded = false
		facing = -PI / 2
		dark = 1.0
		if journey.has("bird") or journey.get("from", "") == "" and not _flag("0.5"): bird_t = 0      # also when the launcher starts here
		return
	if journey.has("fall"):                   # from above, at the same place of the map (34: off the tower of the castle)
		_arrive(Vector2(journey.fall[0], journey.fall[1]), Vector2(0, 1), 0)
		pos.z = 190.0
		prev_pos = pos
		grounded = false
		return
	if journey.has("at"):                     # a scene changed the place, he stands where he stood
		_arrive(Vector2(journey.at[0], journey.at[1]), Vector2(sin(journey.at[2]), cos(journey.at[2])), 0)
		return
	if str(journey.get("from", "")).begins_with("room"):      # out of a house
		for h in data.get("houses", []):
			if "room%d" % int(h.room) == journey.from:
				_arrive(Vector2(h.cell[0] * 16.0 + 8.0, h.cell[1] * 16.0 + 8.0), Vector2(h.dir[0], h.dir[1]), 22)
				return
	if number == 592 and not str(journey.get("from", "")).begins_with("out"):      # a new day, or out of the cave
		_arrive(Vector2(104, 356), Vector2(1, 0), 10)
		return
	var from := 592 if journey.get("from", "") == "massan" else int(str(journey.get("from", "out0")).trim_prefix("out").trim_prefix("dun"))
	var k := int(journey.get("which", 0))
	var found = null
	for e in data.exits:
		if int(e.to) == from:
			found = e
			k -= 1
			if k < 0: break
	if found == null and data.exits.is_empty():      # rooms of scenes have no way out (142 226 495 497): somewhere on the ground
		for c in cells: if not cells[c][1]: pos = Vector3(c.x * 16.0 + 8.0, c.y * 16.0 + 8.0, cells[c][0])
		prev_pos = pos
		return
	if found == null:
		var e: Dictionary = data.exits[0]
		pos = Vector3(e.at[0] + e.dir[0] * 40.0, e.at[1] + e.dir[1] * 40.0, 0)
		prev_pos = pos
		armed = false
		if journey.is_empty():
			return
		dark = 1.0
		return
	var out_at := Vector2(found.at[0], found.at[1])
	var out_dir := Vector2(found.dir[0], found.dir[1])
	var on = _cell_top(out_at.x, out_at.y)
	var ledge: bool = on != null and float(on) < float(found.get("z", 0)) - 8.0 and _cell_top(out_at.x - out_dir.x * 14.0, out_at.y - out_dir.y * 14.0) != null      # a ledge one cell wide before the hole (486): he stays on it
	_arrive(out_at - out_dir * 14.0 if ledge else out_at, out_dir, 0 if ledge else 34)
	if float(found.get("z", 0)) > pos.z:      # on the threshold itself: out of 590 he stood 16 deep in the ground of 562, a fir stops him there after a few steps (2026-12-31)
		pos.z = float(found.z)
		prev_pos = pos
		cam_z = pos.z

func _pack() -> Dictionary:
	var j := super()
	j.from = "out%d" % number
	j.out = to_out if to_out > 0 else number
	if to_dun >= 0:
		j.dun = _variant(to_dun)
	j.which = which
	j.erase("ride")
	j.erase("bird")
	if splash_t >= 0: j.wake = true
	if stay: j.at = [pos.x, pos.y, facing]
	if to_room != 0:
		j.room = to_room
		if not shaft_at.is_empty(): j.fall = shaft_at
	return j

var shaft_at: Array = []                  # where he lands in the room below a shaft
# The great trees (warp trees and Tibor): in the original one walks under the crown from the south or the east, which lies behind the trunk for our lens.  Here he goes in from every side, as soon as he walks towards the trunk
# (user 2026-12-29: 'grosse Warpbaeume und Tibor sollte man von jedem Winkel aus betreten koennen').  He comes out where the original puts him, on the side that lies nearest to his way in.
const TRUNKS := {"game/near/trees/Forest_Tree.glb": 31.0, "game/near/trees/Forest_Large.glb": 50.0}      # so near its middle he stands at the bark
var tree_ways := {}                       # room -> [[middle, z, radius, [[number in data.exits, how manieth to that room], ..]], ..]
func _tree_ways() -> Array:
	if not tree_ways.has(number):
		var out := []
		for i in data.get("items", []):
			if not TRUNKS.has(str(i[0])): continue
			var ways_ := []
			var count := {}
			for k in data.exits.size():
				var e: Dictionary = data.exits[k]
				count[int(e.to)] = int(count.get(int(e.to), -1)) + 1
				if Vector2(e.at[0] - i[1], e.at[1] - i[2]).length() < 60.0: ways_.append([k, count[int(e.to)]])
			if not ways_.is_empty(): out.append([Vector2(i[1], i[2]), float(i[3]), TRUNKS[str(i[0])], ways_])
		tree_ways[number] = out
	return tree_ways[number]
func _into_tree(at: Vector2) -> bool:      # true = he stands at a trunk
	for t in _tree_ways():
		var to: Vector2 = t[0] - at
		if to.length() > t[2] * 1.9 or absf(pos.z - t[1]) > 20.0: continue
		var stands := Vector2(pos.x - prev_pos.x, pos.y - prev_pos.y).length() < 0.4      # the cells of the trunk hold him farther out on one side
		if to.length() > t[2] and not stands: continue
		if not armed or leaving != "" or walk_left > 0 or held or vel.length() < 0.3 or vel.normalized().dot(to.normalized()) < 0.6: return to.length() < t[2]
		var best: Array = t[3][0]
		for w in t[3]:
			var e: Dictionary = data.exits[w[0]]
			var b: Dictionary = data.exits[best[0]]
			if (Vector2(e.at[0], e.at[1]) - at).length() < (Vector2(b.at[0], b.at[1]) - at).length(): best = w
		var into := int(data.exits[best[0]].to)
		if not _dun_built(into): return true
		which = best[1]
		to_dun = into
		_leave(Areas.scene(_variant(into)), to.normalized())
		return true
	return false
func _turns_back(_e: Dictionary, _at_: Vector2) -> bool: return false      # dungeon.gd
func _joined(_e: Dictionary) -> bool: return false      # dungeon.gd: the room beside this one is there already
func _exits() -> void:
	if door_wait >= 0: return
	go_on = _over_the_border()
	if go_on > 0: return
	var at := Vector2(pos.x, pos.y)
	var in_exit := false
	var count := {}
	for e in data.exits:
		var to := int(e.to)
		count[to] = int(count.get(to, -1)) + 1
		if scape != null and scape.has(to) and not (to == 31 and _gate_shut()): continue      # _over_the_border
		if _joined(e): continue
		if not Rect2(e.zone[0], e.zone[1], e.zone[2], e.zone[3]).has_point(at):
			continue
		in_exit = true
		if not (armed or _turns_back(e, at)) or leaving != "" or walk_left > 0:
			continue
		var out := -Vector2(e.dir[0], e.dir[1])
		which = count[to]
		if to == 592:
			to_out = 0
			_leave("res://village.tscn", out)
		elif to == 31 and _gate_shut():       # he got past them somehow
			pos.y += 6.0
			if _barred() and _stage() == 23:
				if talk_mode == "" and slot.has(2): _scene(239, slot[2])      # they salute him, as if he had spoken to them
			elif not told:
				told = true
				talk_npc = {}
				talk_entry = {"lines": ["03B7"] if _barred() else ["03BB", "03BC"]}
				talk_queue = talk_entry.lines.duplicate()
				talk_asked = false
				_next_message()
		elif _built(to):
			to_out = to
			_leave(Areas.out_scene(to), out)
		elif _dun_built(to):
			to_dun = to
			_leave(Areas.scene(_variant(to)), out)      # the version of the room may belong to another area (King Nole's cave the second time)
		elif Areas.played(_out_path(1).get_base_dir(), to, _flag) > 0:
			to_dun = Areas.played(_out_path(1).get_base_dir(), to, _flag)
			_leave(Areas.scene(to_dun), out)
		elif FileAccess.file_exists("res://rooms/room%d.json" % to):      # out of a room of dungeon.gd into a house or the castle
			to_out = 0
			to_room = to
			_leave("res://room.tscn", out)
		elif not told:
			told = true
			_say("Hier geht es spaeter weiter (Raum %d)." % to)
			print("route: room %d is not built yet" % to)
	if _into_tree(at): in_exit = true
	for h in data.get("houses", []):      # a house door: the inner half of its cell
		if int(h.room) == 592: continue   # Massan is no house: its way is in the exits
		var c := Vector2(h.cell[0] * 16.0 + 8.0, h.cell[1] * 16.0 + 8.0) - at
		var w := _door_span(h)
		var beside := -c.dot(Vector2(absf(h.dir[1]), absf(h.dir[0])))
		if absf(c.dot(Vector2(h.dir[0], h.dir[1]))) > 10.0 or absf(beside - w.x) > w.y + 2.0 or absf(pos.z - h.z) > 8.0:
			continue
		in_exit = true
		if not held and (vel.length() < 0.3 or vel.normalized().dot(-Vector2(h.dir[0], h.dir[1])) < 0.6): continue      # he goes in only when he walks towards the door, not when he passes along the house (user 2026-12-27: 'unabsichtliches Betreten')
		if armed and leaving == "" and walk_left == 0 and c.dot(Vector2(h.dir[0], h.dir[1])) > -3.0:
			if FileAccess.file_exists("res://rooms/room%d.json" % int(h.room)):
				if h.has("opens") and scape != null:
					door_of = h
					door_wait = Door.REST
					_play("gate")
					doors.open(h)
					return
				to_room = int(h.room)
				_leave("res://room.tscn", -Vector2(h.dir[0], h.dir[1]))
			elif not told:
				told = true
				print("route: house %d is not built yet" % int(h.room))
	for q in data.get("shafts", []):      # down the well (RoomFallDestination $00A1A8: 630 -> 663, back up by the rope); 663 is a house room; where nothing is built he stands in the dark and climbs out again
		if not grounded or absf(pos.z - float(q.floor)) > 0.5: continue
		var here := Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))
		if not q.cells.any(func(c): return absi(int(c[0]) - here.x) <= 1 and absi(int(c[1]) - here.y) <= 1): continue      # in the shaft itself: in Destel a step of the stairs is as high as the floor of the well, he fell from there into the cave (user 2027-01-02)
		in_exit = true
		if not armed or leaving != "" or walk_left > 0: continue
		if _dun_built(int(q.to)):
			to_dun = int(q.to)
			_leave(Areas.scene(to_dun), Vector2.ZERO)
		elif q.has("at") and FileAccess.file_exists("res://rooms/room%d.json" % int(q.to)):
			to_out = 0
			to_room = int(q.to)
			shaft_at = q.at
			_leave("res://room.tscn", Vector2.ZERO)
		elif not told:
			told = true
			_say("Hier geht es spaeter weiter (Raum %d)." % int(q.to))
	if not in_exit and walk_left == 0:
		if not armed:
			print("route: %d free at (%.0f, %.0f, %.0f)" % [number, pos.x, pos.y, pos.z])
		armed = true
		told = false

func _update_label() -> void:
	if label != null:
		label.text = "" if shot.size() > 0 else "Raum %d  Feld %d, %d  Hoehe %d  %d fps" % [number, floori(pos.x / 16.0), floori(pos.y / 16.0), int(pos.z), Engine.get_frames_per_second()]

# ---- the stone gate of the swamp shrine (433) --------------------------------------------------------------------------
# Original (ItemUseIdolStone $008AC4, PostUseIdolStone $008C8E): the Idol Stone works only here, player x <= 15, y 25..27 in game cells = x <= 3, y 13..15 on our map; rumble $59, the door opens in two steps and stays open (g_Flags bit 6).
const GATE := Vector3(37.0, 232.0, 16.0)
const GATE_CELLS := [Vector2i(1, 13), Vector2i(1, 14), Vector2i(1, 15), Vector2i(2, 13), Vector2i(2, 14), Vector2i(2, 15)]
var gate: Node3D
var gate_t := -1                       # passes since the stone was used
var gate_test := -1

func _at(x: float, y: float, z: float) -> Vector3:
	return Vector3(x - ORIGIN.x, FLOOR + z, y - ORIGIN.y)

func _gate_open() -> bool:
	return journey.get("flags", {}).has("swamp_gate")

# What is done once stays done, also when he closes the game without the Record Book (user 2026-12-25: 'das Sumpftor sollte offen bleiben, nachdem man ihn einmal verwendet hat'): written into the slot at once, nothing else of it changes
func _note_for_good(flag: String) -> void:
	if _test_run() or not FileAccess.file_exists(SAVE_FILE): return
	var j = JSON.parse_string(FileAccess.get_file_as_string(SAVE_FILE))
	if not j is Dictionary: return
	var known: Dictionary = j.get("flags", {})
	known[flag] = true
	j.flags = known
	var f := FileAccess.open(SAVE_FILE, FileAccess.WRITE)
	if f: f.store_string(JSON.stringify(j))

var gate_things: Array = []
func _setup_gate() -> void:
	if number != 433:
		return
	for n in gate_things: if is_instance_valid(n): n.queue_free()      # he comes back
	gate_things.clear()
	for f in ["Stone_Gate", "Stone_Gate_Slab"]:
		var n := _model(assets_base, {"file": "swamp_things/%s.glb" % f})
		if n == null:
			continue
		world.add_child(n)
		n.position = _at(GATE.x, GATE.y, GATE.z)
		n.rotation.y = PI / 2
		gate_things.append(n)
		if f == "Stone_Gate_Slab":
			gate = n
	if gate and _gate_open():
		gate.visible = false
	_bar_gate(not _gate_open())
	print("route: the gate of the swamp shrine is %s here" % ("open" if _gate_open() else "shut"))
	if OS.get_environment("LANDSTALKER_GODOT_IDOL") != "":      # test aid: uses the stone after so many passes
		gate_test = int(OS.get_environment("LANDSTALKER_GODOT_IDOL"))

func _bar_gate(shut: bool) -> void:
	for c in GATE_CELLS:
		cells[c] = [16.0, shut]

func _use_idol() -> bool:
	var c := Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))
	if number != 433 or _gate_open() or gate_t >= 0 or c.x > 4 or c.y < 13 or c.y > 15:      # his box ends 8 before the slab: one cell more than in the original
		return false
	gate_t = 0
	print("route: Idol Stone used at (%d, %d)" % [c.x, c.y])
	return true

func _move_gate() -> void:
	if gate_test >= 0:
		gate_test -= 1
		if gate_test < 0:
			_use_idol()
	if gate_t < 0 or gate == null:
		return
	if gate_t == 0:                       # one rumble of 2 s, two steps half a second apart as in the original
		_play("rumble")
	if feel.shake and gate_t < 112:
		shake = 0.05
		shake_t = 0.0
	var k := smoothstep(4.0, 46.0, float(gate_t)) * 0.5 + smoothstep(62.0, 112.0, float(gate_t)) * 0.5
	gate.position = _at(GATE.x, GATE.y, GATE.z - 40.5 * k)
	gate_t += 1
	if gate_t > 116:
		gate_t = -1
		gate.visible = false
		_bar_gate(false)
		var f: Dictionary = journey.get("flags", {})
		f["swamp_gate"] = true
		journey.flags = f
		_note_for_good("swamp_gate")
		print("route: the gate of the swamp shrine is open")

# ---- the start of the game (2026-12-24) --------------------------------------------------------------------------------
# 148: the ledge where the bird has set him down; before the cave Friday comes out of the pack (condition 15, flag 0.5).  426: he comes down the waterfall on the raft, Fara finds him (programs of raft
# and Fara as in the ROM; where he lies on the path before the fence is ours).  Afterwards room 593, the bed (room.gd _update_wake).
const Plunge := preload("res://plunge.gd")
const LIES_AT := Vector2(306, 408)
var splash_t := -1
var plunge: Node3D                        # the fall itself
func _pose_hero() -> void:
	super()
	if is_instance_valid(plunge): plunge.pose(splash_t)

func _start_splash() -> void:
	splash_t = 0
	held = true
	walk_left = 0
	cam_scene = Vector2(62, -24)
	if free_cam:
		yaw = 62.0
		pitch = -24.0
	for d in npcs.duplicate():
		d.node.visible = false
	plunge = Plunge.new()
	add_child(plunge)
	plunge.start(self, LIES_AT)

var hitch := OS.get_environment("LANDSTALKER_GODOT_HITCH")      # test aid: prints every picture that took longer than so many milliseconds
var hitch_at := 0
var gpu_ms: Array = []
func _flat_sheet() -> SubViewport:           # flat.gd: with Classic Heights the scene is drawn there
	var f := get_node_or_null("/root/Flat")
	return f.sheet if f != null else null
func _middle(a: Array) -> float:
	var b := a.duplicate()
	b.sort()
	return b[b.size() / 2] if not b.is_empty() else 0.0
func _process(dt: float) -> void:
	if hitch == "count" and not gpu_ms.is_empty(): gpu_ms.append(RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()) + (RenderingServer.viewport_get_measured_render_time_gpu(_flat_sheet().get_viewport_rid()) if _flat_sheet() != null else 0.0))
	if hitch == "count" and pass_no % 120 == 0:      # test aid: LANDSTALKER_GODOT_HITCH=count prints what is drawn and what the processor needs
		var P := Performance
		var view := get_viewport().get_viewport_rid()
		if gpu_ms.is_empty(): RenderingServer.viewport_set_measure_render_time(view, true)
		if gpu_ms.is_empty() and _flat_sheet() != null: RenderingServer.viewport_set_measure_render_time(_flat_sheet().get_viewport_rid(), true)
		print("count: %d in %d: draws %d, objects %d, triangles %d, process %.1f ms, physics %.1f ms, nodes %d, lights %d, video %d MB, graphics chip %.2f ms" % [pass_no, number, P.get_monitor(P.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), P.get_monitor(P.RENDER_TOTAL_OBJECTS_IN_FRAME), P.get_monitor(P.RENDER_TOTAL_PRIMITIVES_IN_FRAME), P.get_monitor(P.TIME_PROCESS) * 1000.0, P.get_monitor(P.TIME_PHYSICS_PROCESS) * 1000.0, P.get_monitor(P.OBJECT_NODE_COUNT), world.find_children("*", "OmniLight3D", true, false).size(), P.get_monitor(P.RENDER_VIDEO_MEM_USED) / 1048576.0, _middle(gpu_ms)])
		gpu_ms = [0.0]
	elif hitch != "":
		var now := Time.get_ticks_usec()
		if hitch_at > 0 and now - hitch_at > float(hitch) * 1000.0: print("hitch: %.0f ms in %d at pass %d (%.0f, %.0f)" % [(now - hitch_at) / 1000.0, number, pass_no, pos.x, pos.y])
		hitch_at = now
	super(dt)
	_wear_shape()                          # after he has his place, else the shape is a picture behind
	if plunge and is_instance_valid(plunge) and splash_t >= 0 and hero:
		plunge.draw(maxf(splash_t - 1.0 + Engine.get_physics_interpolation_fraction(), 0.0))

var bird_t := -1
var big_bird: Node3D
func _update_big_bird() -> void:         # it has set him down and flies off; then the two quarrel about the fare (CSA_011C)
	if bird_t < 0: return
	if bird_t == 0:
		_friday_is_out()                      # she came beside him, not in the pack; after the quarrel she flies in ($31 at the end of CSA_011C)
		big_bird = _model(assets_base, {"file": "big_bird/Big_Bird.glb"})
		if big_bird:
			world.add_child(big_bird)
			var ap := _find_player(big_bird)
			if ap:
				ap.get_animation("Flap").loop_mode = Animation.LOOP_LINEAR
				ap.play("Flap", -1, 1.5)
		held = true
	bird_t += 1
	if big_bird:
		var k := bird_t / 60.0
		big_bird.position = _at(328.0 + 26.0 * k * k + 10.0 * k, 424.0 + 60.0 * k + 34.0 * k * k, 214.0 + 26.0 * k + 9.0 * k * k)
		big_bird.rotation = Vector3(-0.22, atan2(26.0 * k * 2.0 + 10.0, 60.0 + 68.0 * k), 0.12 * sin(k * 2.0))
		if bird_t > 420:
			big_bird.queue_free()
			big_bird = null
	if bird_t == 110: _scene(284, {})
	elif bird_t == 111 and fly_mode == "hover": friday_out = true
	if bird_t > 420 or bird_t > 115 and talk_mode == "" and big_bird == null: bird_t = -1
	if bird_t > 115 and talk_mode == "": held = false

func _update_start() -> void:
	if talk_mode == "" or bird_t < 110: _update_big_bird()
	if number == 148 and not _flag("0.5") and not held and talk_mode == "" and floori(pos.x / 16.0) <= 18 and floori(pos.y / 16.0) in [21, 22] and grounded:
		_scene(17, {})
		_set_flag("0.5")
	if splash_t < 0 or talk_mode != "":
		return
	splash_t += 1
	var t := splash_t
	if plunge and is_instance_valid(plunge) and t < 300: plunge.step(t)
	if t == 300:                              # Fara comes along the path
		_add_person(assets_base, {"i": 1, "type": 47, "x": 312.0, "y": 232.0, "z": 0.0, "half": 8, "dir": 2, "speed": 1.0, "talk": -1,
			"prog": [["MoveRelative", 72], ["Pause", 12], ["TriggerCutscene", 18], ["Speed2"], ["MoveTimed", 36], ["Pause", 30], ["TriggerCutscene", 19], ["TurnNEImm"], ["Speed3"], ["MoveNoClip", 50], ["SetFlag", 1, 7], ["Pause", 0]]})
	elif t > 300 and leaving == "" and (_fl(1, 7) or t > 1500):
		to_room = 593
		_leave("res://room.tscn", Vector2(0, -1))
		walk_left = 0

# ---- people ------------------------------------------------------------------------------------------------------------
# The continuous road reaches Massan well south of the old entrance. Meet the
# approaching villager on the path so both fit the fixed camera during scene 3.
const MASSAN_MEETING := Vector2(352, 588)

func _stand_ready() -> void:
	if number == 592 and slot.has(8) and pos.y > MASSAN_MEETING.y:
		walk_left = 0
		walk_to = MASSAN_MEETING
		walk_face = PI
	else:
		super()

func _led_pace() -> float:
	return 1.0 if number == 592 and walk_to == MASSAN_MEETING else super()

func _add_people(base: String) -> void:
	var chapter := _chapter(number)
	var told_: bool = not _story_of(chapter).is_empty()
	if told_ and (number == 601 or _all_played(number)):      # there all of them belong to the chapter
		_setup_story(base, chapter)
		return
	talk_table = {}
	for k in data.get("talk", {}):
		talk_table[int(k)] = data.talk[k]
	for e in data.get("people", []):
		var d := _one_person(base, e)
		if d.is_empty():
			continue
		if _gate_shut() and not _barred() and d.talk in [8, 9]:      # no invitation yet: the two guards stand in the way, side by side
			d.pos.x = 445.0 if d.talk == 8 else 419.0
			d.prev = d.pos
			d.home = d.pos
			d.target = d.pos
		if number == 32 and d.talk == 0 and str(journey.get("from", "")) == "room70":      # she keeps guests from the kitchen door; who comes out of it finds her beside it
			d.pos = Vector3(540, 264, 0)
			d.prev = d.pos
			d.home = d.pos
			d.target = d.pos
		people.append(d)
		npcs.append(d)
		d.node.rotation.y = d.face
	if told_: _setup_story(base, chapter)      # whom the story moves or hides, and what they say now (without this no town had its people: story.json knows the words of all of them)

func _one_person(base: String, e: Array) -> Dictionary:      # [file, x, y, z, face, mode, height, speed, direction, talk]; own worlds (worlds/world_play.gd) set theirs up with it too
	var n := _model(base, {"file": e[0]})
	if n == null:
		return {}
	world.add_child(n)
	var ap := _find_player(n)
	if ap:
		for c in ap.get_animation_list():
			ap.get_animation(c).loop_mode = Animation.LOOP_LINEAR
		ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_PHYSICS
		if ap.has_animation("Stand"):
			ap.play("Stand")
			ap.seek(dice.randf() * ap.get_animation("Stand").length, true)
	var p := Vector3(e[1], e[2], e[3])
	var d := {"node": n, "ap": ap, "pos": p, "prev": p, "home": p, "face": float(e[4]), "mode": e[5], "clip": "Stand", "talk": int(e[9]) if e.size() > 9 else -1, "talking": false, "speed": float(e[7]) * (0.75 if e[5] == "roam" else 1.0),
		"target": p, "wait": dice.randi_range(30, 180), "rng": dice, "height": float(e[6]), "kind": "person", "stride": 12.8 if float(e[6]) > 14.0 else 9.6, "direction": int(e[8])}
	return d

func _chapter(n: int) -> int:             # which version of the room the story is in; Gumi: the ritual, afterwards, Fara is free
	return n if n != 601 else 601 if not _flag("2.4") else 602 if not _flag("2.5") else 603
func _all_played(_n: int) -> bool: return false      # mercator.gd

func _gate_shut() -> bool:                 # the town gate of the castle opens with Arthur's word (flag 3.5; words of the original 03B5 / 03B6, 03BB / 03BD)
	return number == 630 and (not _flag("3.5") or _barred())
func _barred() -> bool:                    # from the night in the castle until they salute him the guards stand in the gate (their programs in 631); beside the right one he slipped into the garden, whose border lies on that spot (user 2026-12-30)
	return _flag("20.0") and not _flag("32.5") and not _flag("42.1")

func _place_npc(d: Dictionary, dt: float) -> void:
	if d.kind == "person":
		_place_person(d, dt)

func _update_npcs() -> void:
	_update_acts()
	_update_start()
	for d in people:
		_update_person(d)
	super()
	_move_gate()

# ---- enemies -----------------------------------------------------------------------------------------------------------
func _spawn_foes(base: String) -> void:
	_add_people(base)
	if OS.get_environment("LANDSTALKER_GODOT_EMPTY") != "":
		return
	var k := 0
	for e in data.get("foes", []):
		_spawn_foe(base, e, k)
		k += 1

func _spawn_foe(base: String, e: Array, k: int) -> void:
	var at := Vector3(e[2], e[3], 0)
	var before := foes.size()
	match e[0]:
		"slime": _new_foe(base, int(e[1]), at)
		"orc": _new_orc(base, int(e[1]), at)
		_: _new_other(base, e, at)
	if foes.size() > before:
		var d: Dictionary = foes[-1]
		d.k = k
		d.floor = float(e[4])
		d.pos.z = d.floor
		d.prev = d.pos
		d.rel = 0.0
		d.face = float(e[5])
		d.calm = e.size() > 9 and str(e[9]) == "calm"      # not hostile in the original's list of things (mushrooms that only look like the others: 427, 458)
		if d.has("cloud"):
			d.cloud.t = 999.0

func _new_other(base: String, e: Array, at: Vector3) -> void:
	var n := _foe_model(base.path_join("game/near/%s" % e[0]))
	if n == null:
		return
	var ap := _find_player(n)
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var long := {}
	for c in ap.get_animation_list():
		long[c] = ap.get_animation(c).length * 60.0
	var cloud := Cloud.new()
	world.add_child(cloud)
	var x: Dictionary = n.get_meta("extras", {})
	for k in n.find_children("*", "Node", true, false):
		if k.has_meta("extras"): x = x.merged(k.get_meta("extras"))
	var look: Dictionary = OTHER.get(int(e[1]), OTHER[54])
	var d := {"node": n, "ap": ap, "cloud": cloud, "long": long, "look": look, "hit_at": float(x.get("hit_at", 0.5)) * 60.0, "stats": [int(e[6]), int(e[7]), int(e[8])], "type": int(e[1]), "kind": "foe", "mode": "foe",
		"talk": -1, "talking": false, "height": look.high, "pos": at, "prev": at, "home": at, "face": 0.0, "health": 0, "act": "", "f": 0.0, "wait": 0, "dir": Vector2.ZERO, "push": Vector2.ZERO, "struck": -1, "since": 999, "tired": 0,
		"walk_f": 0.0, "chase": false, "fall_at": -1, "stride": float(x.get("ground_units_per_second", 25.0)) / 60.0}
	foes.append(d)
	_wake(d)

# Mushrooms sleep as three little ones close together until he comes near, spring up, and now and then sink back when he stays a little away (original EnemyAI_Mushroom1_A $1AA77C: wakes at 80 units, goes under
# between 56 and 64, chance 25 of 1000 per pass, comes up again nearer than 56; the clip has 24 passes there).  Some never wake: they only look like the others (user 2026-12-24).
const BUDS := {54: "Green", 55: "Red", 56: "Black"}
const GROWS := 30.0
func _buds(d: Dictionary) -> void:
	if not BUDS.has(d.type) or d.has("buds"): return
	var n := _model(assets_base, {"file": "mushroom_buds/Buds_%s.glb" % BUDS[d.type]})
	if n == null: return
	world.add_child(n)
	n.rotation.y = dice.randf() * TAU
	d.buds = n
	d.tall = d.height
	d.height = 9.0
	d.act = "Asleep"
	d.f = 0.0
	d.wait = 0

func _doze(d: Dictionary, to: Vector2) -> bool:      # true = that is all it does now
	if not d.has("buds"): return false
	d.height = 9.0 if d.act == "Asleep" else d.tall
	match d.act:
		"Asleep":
			if d.get("calm", false): return true
			var again: bool = d.wait > 0
			var range_back := 56 if d.type == 54 else 32
			var wake: bool = maxf(absf(to.x), absf(to.y)) <= range_back and dice.randi_range(0, 999) < [26, 19, 38][d.type - 54] if again else _awake(d, to, 80, 16, 32)
			if leaving == "" and walk_left == 0 and absf(pos.z - d.floor) < 40.0 and wake:
				_act(d, "Wakes")
			return true
		"Wakes":
			d.face = lerp_angle(d.face, atan2(to.x, to.y), 0.2)
			if d.f >= GROWS:
				_act(d, "Stand")
				d.wait = 14
			return true
		"Dozes":
			if d.f >= GROWS:
				_act(d, "Asleep")
				d.wait = 1
			return true
		"Stand", "Walk":
			var far := maxf(absf(to.x), absf(to.y))
			var sleep_here := far > 56 and far <= 64 if d.type == 54 else far <= 32
			if d.chase and safe == 0 and sleep_here and dice.randi_range(0, 999) < [26, 19, 38][d.type - 54]:
				_act(d, "Dozes")
				return true
	return false

func _show_buds(d: Dictionary, p: Vector3) -> void:
	var k := 0.0                              # 0 = the little ones, 1 = the mushroom
	match d.act:
		"Asleep": k = 0.0
		"Wakes": k = d.f / GROWS
		"Dozes": k = 1.0 - d.f / GROWS
		_: k = 1.0
	k = clampf(k, 0.0, 1.0)
	d.buds.visible = k < 0.42
	d.buds.position = _at(p.x, p.y, p.z)
	d.buds.scale = Vector3.ONE * (1.0 - 0.75 * smoothstep(0.1, 0.42, k)) * (1.0 + 0.07 * sin(d.f * 1.3) * (1.0 if d.act == "Wakes" and d.f < 10.0 else 0.0))
	if d.act in ["Asleep", "Wakes", "Dozes"]:
		var g := smoothstep(0.25, 0.85, k) * (1.0 + 0.14 * sin(PI * smoothstep(0.7, 1.0, k)))      # springs up a little too high
		d.node.visible = k > 0.25
		d.node.scale = Vector3(lerpf(0.75, 1.0, k), 1.0, lerpf(0.75, 1.0, k)) * maxf(g, 0.02)

func _wake(d: Dictionary) -> void:
	if d.has("floor"):                        # it may have followed him to another height
		var g = _cell_top(d.home.x, d.home.y)
		if g != null: d.floor = g
		d.erase("hop_n")
	if d.kind != "foe":
		super(d)
		return
	d.health = d.stats[0] * 256
	d.node.visible = true
	d.since = 999
	_act(d, "Stand")
	npcs.append(d)
	if d.has("buds"):                         # come back after a while: asleep again
		d.act = "Asleep"
		d.wait = 0
	else: _buds(d)
	if d.look.get("worm", false): _hide(d)

func _power(d: Dictionary) -> int:      # CalculateEnemyDamageOutput $0165D2: attack x Player_Defence, $100 with the first clothes = whole hearts (halved until 2026-12-26 by a wrong guess; user: full for all enemies)
	return d.stats[1] * 256 if d.kind == "foe" else super(d)

func _down(d: Dictionary) -> bool:
	return d.act in ["Go_Down", "Under", "Come_Up", "Asleep", "Wakes", "Dozes"] or d.kind == "foe" and Minds.safe(d) or super(d)

func _act(d: Dictionary, what: String) -> void:
	if d.kind != "foe":
		super(d, what)
		return
	if d.type == 31: what = Minds.gold_act(d, what)
	d.act = what
	d.f = 0.0
	if what == "Attack": _prepare_blow(d)
	if what == "Stand" and d.type in [136, 137, 138]: d.mage_tick = 0
	elif what == "Lunge":
		d.rush_ticks = (16 if d.look.get("mind", "") == "unicorn" else 15) if _direct() else 0
	if what == "Stand":
		d.wait = dice.randi_range(20, 60) if d.chase else dice.randi_range(60, 160)
	if d.look.pace == 0.0:
		d.push = Vector2.ZERO             # rooted in the ground
	d.done = false

func _fell(d: Dictionary) -> void:
	if d.kind != "foe":
		super(d)
		return
	_act(d, "Fall")
	npcs.erase(d)

func _struck_look(d: Dictionary) -> void:
	if d.kind != "foe":
		super(d)
		return
	d.ap.play("Hit")
	d.ap.seek(3.0 / 60.0, true)

func _slide(d: Dictionary, v: Vector2) -> bool:
	# as training.gd, on any floor: the enemy keeps to cells of the height it stands on.  d.rel: inside _move_foe its z counts from that floor
	if d.kind == "foe" and d.look.pace == 0.0:
		return false
	var x: float = d.pos.x + v.x
	var y: float = d.pos.y + v.y
	var z: float = d.pos.z + d.rel
	if _blocked_by_nigel(d, x, y, z): return false
	var top := -999.0
	for o in [Vector2(-HALF, -HALF), Vector2(HALF, -HALF), Vector2(-HALF, HALF), Vector2(HALF, HALF)]:
		var t = _foe_top(x + o.x, y + o.y)
		if t == null or t - d.floor > FOE_UP or t - d.floor < -FOE_DOWN or absf(t - d.floor) > 0.01 and not _climbs(d):
			return false
		top = maxf(top, t)
	for e in data.exits:                  # the passages stay free
		if Rect2(e.zone[0], e.zone[1], e.zone[2], e.zone[3]).grow(_door_room()).has_point(Vector2(x, y)):
			return false
	if _npc_at(x, y, maxf(z, top) if top > d.floor else z, d) != null:
		return false
	d.pos.x = x
	d.pos.y = y
	if absf(top - d.floor) > 0.01:            # up a step in a hop, down in a drop: the floor changes at once, what is drawn follows
		d.hop_from = d.floor + d.get("lag", 0.0) - top
		d.hop_n = 0
		d.new_floor = top
	return true

# ---- up and down after him (user 2026-12-24: 'Gegner muessen auch Treppen runtergehen koennen und hochspringen, um Nigel zu folgen'; original: FollowJump) --------------------------------
const FOE_UP := 24.0                  # one step and a half: what they jump
const FOE_DOWN := 48.0
const HOP := 16.0
func _door_room() -> float: return 34.0      # so far from a passage the enemies stay
func _foe_top(x: float, y: float): return _cell_top(x, y)      # what an enemy can stand on; areas/brunnen.gd: vases and crates too
func _foe_cell(c: Vector2i): return _foe_top(c.x * 16.0 + 8.0, c.y * 16.0 + 8.0)
func _foe_aim(c: Vector2i) -> Vector2: return Vector2(c.x * 16.0 + 8.0, c.y * 16.0 + 8.0)
func _climbs(d: Dictionary) -> bool:      # only after him, not while strolling about: nobody falls down by chance
	return d.push.length() < 0.6 and (d.get("chase", false) or d.kind == "slime" and absf(pos.z - d.floor) > 6.0) and d.act in ["Walk", "Jump"]

func _hop(d: Dictionary) -> float:        # how far it is still above or below its new floor
	if not d.has("hop_n"): return 0.0
	d.hop_n += 1
	var k := minf(d.hop_n / HOP, 1.0)
	if k >= 1.0:
		d.erase("hop_n")
		return 0.0
	return d.hop_from * (1.0 - k) + 9.0 * 4.0 * k * (1.0 - k) if d.hop_from < 0.0 else d.hop_from * (1.0 - k * k)

# The way to Nigel over steps: how many cells it is from each cell, spread from his own over everything they can walk, jump up or drop down
var ways := {}
var ways_at := Vector2i(999, 999)
var ways_z := 0.0
func _spread() -> void:
	var c := Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))
	if c == ways_at and absf(ways_z - pos.z) < 8.0 or not grounded: return
	ways_at = c
	ways_z = pos.z
	ways = {c: 0}
	var edge := [c]
	for n in range(1, 26):
		var next := []
		for q in edge:
			var z = _foe_cell(q)
			if z == null: z = pos.z
			for s in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				var o: Vector2i = q + s
				if ways.has(o): continue
				var t = _foe_cell(o)
				if t == null or z - t > FOE_UP or t - z > FOE_DOWN: continue      # from there to here
				ways[o] = n
				next.append(o)
		edge = next
		if edge.is_empty(): break

func _by_steps(d: Dictionary, to: Vector2) -> Vector2:      # where to go while he stands higher or lower; as long as the way is
	_spread()
	var c := Vector2i(floori(d.pos.x / 16.0), floori(d.pos.y / 16.0))
	if not ways.has(c): return to.normalized() * 400.0 if absf(pos.z - d.floor) > 26.0 else to
	var best: Vector2i = c
	var here = _foe_top(d.pos.x, d.pos.y)
	for s in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
		var o: Vector2i = c + s
		if ways.get(o, 999) < ways[best]:
			var t = _foe_cell(o)
			if t != null and here != null and t - here <= FOE_UP and here - t <= FOE_DOWN: best = o
	if best == c: return to
	var aim := _foe_aim(best)
	var way := Vector2(aim.x - d.pos.x, aim.y - d.pos.y)
	return way.normalized() * maxf(ways[c] * 16.0, 60.0)

func _move_foe(d: Dictionary, to: Vector2) -> void:
	d.pos.z -= d.floor + d.get("lag", 0.0)
	d.rel = d.floor
	var far: bool = to.length() > 420.0 and d.act in ["Stand", "Walk", "Under"]      # out of sight: rests, costs nothing
	# A stair waypoint is a direction for walking, never a target for a grip.
	var above: float = pos.z - d.floor
	var close_mummy: bool = d.type in [35, 36, 37] and above >= 0.0 and above <= 33.0 and to.length() <= 26.0
	if not far and not close_mummy and not d.act in ["Grab", "Pounce", "OnHead"] and absf(pos.z - d.floor) > (6.0 if grounded else 40.0) and to.length() < 200.0:
		to = _by_steps(d, to)             # Nigel is higher or lower: over the steps, if there is a way
	if far:
		pass
	elif d.kind == "foe":
		_move_other(d, to)
	else:
		super(d, to)
	if d.has("new_floor"):
		d.floor = d.new_floor
		d.erase("new_floor")
	d.lag = _hop(d)
	d.pos.z += d.floor + d.lag
	d.rel = 0.0
	if d.has("cloud") and d.cloud.t < 100.0:
		d.cloud.position.y = FLOOR + d.floor
	if d.has("pop") and d.act == "Burst":
		d.pop.position.y = FLOOR + d.pos.z

func _drop_bag(at: Vector3, worth: int, turn: float) -> void:
	var g = _cell_top(at.x, at.y)
	super(Vector3(at.x, at.y, g if g != null else pos.z), worth, turn)

# ---- heaps of bones and their ghosts (types 143 144 145 and 32 33 34; CheckRespawnGhost, ghostgen.asm) ----
# In the original all ghosts of a heap start on one and the same place, but a sprite comes only where nothing stands: so they rise out of it one after the other, float to him, and as long as the heap lies there the beaten ones come
# again.  Here they all stood in the heap and in each other and none could move (user 2026-12-30).
const NESTS := [143, 144, 145]
const NEST_GHOSTS := [32, 33, 34]
const GHOST_SIZE := 0.78                 # about half as high as Nigel (user 2026-12-30)
const NEXT_GHOST := 55                    # passes between two of them
func _foe_model(path: String) -> Node3D:
	var n: Node3D = super(path)
	if n != null and _find_player(n) == null:      # a thing without clips: it only stands
		var ap := AnimationPlayer.new()
		var lib := AnimationLibrary.new()
		for c in ["Stand", "Hit"]:
			var a := Animation.new()
			a.length = 1.0 if c == "Stand" else 0.3
			lib.add_animation(c, a)
		ap.add_animation_library("", lib)
		n.add_child(ap)
	elif n != null and not _find_player(n).has_animation("Hit"):      # the ghosts go up in their own mist
		var ap := _find_player(n)
		ap.get_animation_library("").add_animation("Hit", ap.get_animation("Vanish" if ap.has_animation("Vanish") else "Stand").duplicate())
	return n
func _fill_nests() -> void:
	var nests: Array = foes.filter(func(o): return o.type in NESTS)
	for d in foes:
		if not d.type in NEST_GHOSTS: continue
		if not d.has("small"):
			d.small = true
			d.height *= GHOST_SIZE
		for h in nests:
			if d.has("nest") or Vector2(d.home.x - h.pos.x, d.home.y - h.pos.y).length() > 30.0: continue
			d.nest = h
			d.home = Vector3(h.pos.x, h.pos.y, d.home.z)
			d.node.visible = false
			npcs.erase(d)
			d.act = "Gone"
			d.f = 999.0
func _in_nest(d: Dictionary) -> bool:      # true = it waits in its heap
	if not d.has("nest") or d.act != "Gone": return false
	d.cloud.tick()
	if _out(d.nest) or leaving != "" or d.f < 70.0: return true
	if not d.nest.has("rose"): d.nest.rose = pass_no - NEXT_GHOST + 25      # the first one soon after he came in
	if pass_no - int(d.nest.rose) < NEXT_GHOST: return true
	if absf(pos.x - d.home.x) < 15.0 and absf(pos.y - d.home.y) < 15.0: return true
	if foes.any(func(o): return o != d and o.type in NEST_GHOSTS and not _out(o) and absf(o.pos.x - d.home.x) < 16.0 and absf(o.pos.y - d.home.y) < 16.0): return true
	d.nest.rose = pass_no
	d.pos = d.home
	d.prev = d.home + Vector3(0, 0, d.floor)
	_wake(d)
	d.face = atan2(pos.x - d.pos.x, pos.y - d.pos.y)
	if d.long.has("Appear"): _act(d, "Appear")
	return true

func _npc_at(x: float, y: float, z: float, me: Dictionary):      # a ghost floats out of its heap: that is not in its way
	var who = super(x, y, z, me)
	if who != null and me.get("type", 0) in NEST_GHOSTS and who.get("type", 0) in NESTS:
		for d in npcs:
			if d != me and not d.get("type", 0) in NESTS and absf(x - d.pos.x) < 15.0 and absf(y - d.pos.y) < 15.0 and z < d.pos.z + d.height and z + me.get("height", 32.0) > d.pos.z: return d
		return null
	return who

func _move_other(d: Dictionary, to: Vector2) -> void:
	if d.type in NESTS:                       # it only lies there, and burns up when it is struck
		if d.act in ["Stand", "Walk", "Born", "Gone"]:
			if d.act != "Gone": d.act = "Stand"
			d.cloud.tick()
			return
	if d.type in NEST_GHOSTS and not d.has("small"): _fill_nests()
	if _in_nest(d): return
	if _doze(d, to):
		d.cloud.tick()
		return
	_come_down(d)
	if d.has("spores"): d.spores.tick()
	Minds.tick(self, d)
	if Minds.move(self, d, to):
		d.cloud.tick()
		return
	var near: bool = to.length() < d.look.notice and leaving == "" and walk_left == 0
	var worm: bool = d.look.get("worm", false)
	if worm and d.act != "Under" and d.has("earth"): d.earth.step(_at(d.pos.x, d.pos.y, d.floor), d.act == "Come_Up" and d.f < EARTH_FIRST, Vector3.ZERO)      # clods fall, the mound sinks
	var now: String = d.act
	if d.look.has("strikes") and _as_there(d, to):
		d.cloud.tick()
		return
	if d.act != now:                          # it has just begun something: its first pass is the next one
		d.cloud.tick()
		return
	match d.act:
		"Stand":
			d.face = lerp_angle(d.face, atan2(to.x, to.y), 0.07) if near else d.face
			d.wait -= 1
			if d.wait <= 0:
				var busy := foes.filter(func(o): return o.act == "Attack").size()
				d.chase = near
				if near and to.length() < d.look.from + 6.0 and busy < ATTACKERS:
					_act(d, "Attack")
				elif near and to.length() >= d.look.from:
					d.dir = to.normalized().rotated(dice.randf_range(-0.3, 0.3))
					_act(d, "Walk")
				elif not near and dice.randf() < 0.6:
					d.dir = Vector2.from_angle(dice.randi_range(0, 7) * PI / 4)
					_act(d, "Walk")
				else:
					_act(d, "Stand")
		"Walk":
			if d.chase:
				d.dir = d.dir.lerp(to.normalized(), 0.05).normalized()
			d.face = lerp_angle(d.face, atan2(d.dir.x, d.dir.y), 0.09)
			var pace: float = d.look.pace * (1.0 if d.chase else 0.6)
			if _slide(d, d.dir * pace):
				d.walk_f += pace / float(d.get("stride", 0.42))
			elif not d.chase:
				_act(d, "Stand")
			if (d.chase and to.length() < d.look.from) or d.f >= (220 if d.chase else 130) or (not near and d.chase):
				_act(d, "Stand")
				d.wait = 0 if near else d.wait
		"Attack":
			var rate := _rate(d, "Attack")
			var window: Vector2i = d.window
			var at := float(window.x) if window.y > 0 else ceilf(d.hit_at / rate)
			var finish := float(d.look.get("lasts", window.y)) if window.y > 0 else float(d.long.Attack) / rate
			var air_time := minf(LEAP_LONG, finish) if window.y > 0 else LEAP_LONG
			if d.f == maxf(1.0, at - 7.0) and not d.get("with", "") in ["hop", "leap"]: _play("sword")      # the swing of the weapon; not Nigel's sound of landing (user 2026-12-26: cyclops with their clubs)
			if not _direct() and d.f < at * 0.65:
				d.face = lerp_angle(d.face, atan2(to.x, to.y), 0.16 * rate)
			if d.get("with", "") in ["hop", "leap"]:      # the sabre comes down out of a jump, without Nigel's sound of jumping (user 2026-12-26)
				var u := clampf((d.f + 2.0) / air_time, 0.0, 1.0)
				d.air = true
				d.pos.z = LEAP_HIGH * 4.0 * u * (1.0 - u)
				if d["with"] == "leap" and u < 1.0: _slide(d, Vector2(sin(d.face), cos(d.face)) * d.look.pace)
				if u >= 1.0 and not d.done:
					d.done = true
					_play("land")
			elif d.get("with", "") == "step" and d.f < at + 4.0: _slide(d, Vector2(sin(d.face), cos(d.face)) * d.look.pace)
			if d.f == at and d.type == 57:
				_blow(0, 0.035, 0.2, 0.4, 0.1)
			var hearts_ := health
			_test_blow(d, at)
			if health < hearts_ and d.type in [8, 9]: _worm_bites(d)
			if d.f >= finish and not (d.get("with", "") in ["hop", "leap"] and d.f < air_time):
				_act(d, "Stand")
				if window.y > 0: d.wait = 0
				else: d.wait = dice.randi_range(14, 34) if d.look.has("strikes") else dice.randi_range(45, 95)
		"Hit":
			if _reel_ends(d, d.long.Hit):
				if d.get("reels", false): d.chase = true
				_act(d, "Stand")
				d.wait = 0 if d.get("reels", false) else dice.randi_range(8, 30)
		"Lunge":                              # EnemyAI_Skeleton1 state $22: out of nowhere forward, arm and sabre stretched, and it strikes all the way
			var ticks: int = d.rush_ticks
			if ticks > 0:
				if d.f == 1.0: _play("sword")
				if d.get("with", "") != "still": _slide(d, Vector2(sin(d.face), cos(d.face)) * LUNGE_PACE * 20.0 / ticks)
				_strikes_him(d)
				if d.f >= ticks:
					_act(d, "Stand")
					d.wait = 0
			else:
				if not _direct() and d.f < 6.0: d.face = lerp_angle(d.face, atan2(to.x, to.y), 0.3)
				if d.f == 7.0: _play("sword")
				if d.f > 6.0 and d.f <= 26.0 and d.get("with", "") != "still": _slide(d, Vector2(sin(d.face), cos(d.face)) * LUNGE_PACE)
				if d.f >= 10.0 and d.f <= 28.0: _strikes_him(d)
				if d.f >= d.long.Lunge:
					_act(d, "Stand")
					d.wait = dice.randi_range(34, 60) if d.look.get("mind", "") == "unicorn" else dice.randi_range(10, 26)
		"Rush":
			var duration := 40 if d["with"] in ["jump", "long"] else 28 if d["with"] == "fast" else 24
			var speed: float = 2.0 if _direct() else d.look.pace * 2.0
			if d["with"] == "jump" and d.f > 16:
				var u: float = (d.f - 16.0) / 24.0
				d.air = true
				d.pos.z = LEAP_HIGH * 4.0 * u * (1.0 - u)
			var free := _slide(d, d.dir * speed)
			d.walk_f += speed / float(d.get("stride", 0.42))
			if (d.type == 42 and d.f > 28) or (d.type in [43, 112] and d.f > 16) or (d.type == 28 and d.f > 20):
				_strikes_him(d)
			if d.f >= duration or (not free and not d.get("air", false)):
				_act(d, "Stand")
				d.wait = 0
		"Spore":                              # state $22 of the mushrooms: harm all round it
			if d.f == SPORES_AT:
				if not d.has("spores"):
					d.spores = Spores.new()
					world.add_child(d.spores)
				d.spores.start(_at(d.pos.x, d.pos.y, d.floor), dice)
				_play("foe_die")
			if d.f > SPORES_AT and d.f < SPORES_AT + 34.0 and not d.done and to.length() < Spores.reach(d.f - SPORES_AT) + 6.0 and absf(pos.z - d.floor) < 30.0:
				if _untouchable():
					d.done = true
					_narrow(d)
				elif d.type == 56 and _bad_luck(): d.done = true      # EnemyAI_Mushroom3: of 100 30 poison, 20 paralysis, 15 confusion, 5 a curse, else harm
				elif d.type == 55 and not journey.has("poison") and dice.randf() < 0.4:      # EnemyAI_Mushroom2 $1AAB60: poison instead of harm, 40 of 100
					d.done = true
					_poisoned()
				elif _hurt(d): d.done = true
			if d.f >= d.long.Spore:
				_act(d, "Stand")
				d.wait = dice.randi_range(14, 34)
		"Go_Down":
			if d.f == 6.0: _earth(d).burst(_at(d.pos.x, d.pos.y, d.floor), dice, 10)
			if d.f >= d.long.Go_Down: _hide(d)
		"Under":                              # a mound of earth that wanders about and, when it has noticed him, comes for him (its body box has no height there: nothing can hit it)
			var way := Vector2.ZERO
			if _awake(d, to, d.look.see[0], d.look.see[1], d.look.see[2]):
				d.chase = true
				way = to.normalized()
				var a := _ahead(d, to)
				var far := maxf(absf(to.x), absf(to.y))
				var chance: int = [32, 44, 51][d.type - 7] if far > 40 and far <= 56 else [13, 32, 38][d.type - 7] if far > 24 and far <= 40 else 0
				var close := a.x >= 0 and a.x <= 24 and a.y <= 8
				if safe == 0 and absf(pos.z - d.floor) < 24.0 and (close or chance > 0 and dice.randi_range(0, 999) < chance):
					_act(d, "Come_Up")
					if testing: print("foe %d: Come_Up at %.0f" % [d.type, far])
					_earth(d).burst(_at(d.pos.x, d.pos.y, d.floor), dice)
					d.cloud.tick()
					return
			else:
				d.chase = false
				d.wait -= 1
				if d.wait < -21:
					d.wait = 85
					d.dir = Vector2.from_angle(dice.randi_range(0, 3) * PI / 2)
				if d.wait < 0: way = d.dir
			if way != Vector2.ZERO:
				d.face = lerp_angle(d.face, atan2(way.x, way.y), 0.2)
				if not _slide(d, way * d.look.pace): way = Vector2.ZERO
			_earth(d).step(_at(d.pos.x, d.pos.y, d.floor), true, Vector3(way.x, 0, way.y))
		"Come_Up":                            # earth flies first, then it shoots out
			d.face = lerp_angle(d.face, atan2(to.x, to.y), 0.12)
			if d.f == EARTH_FIRST:
				d.prev = d.pos + Vector3(0, 0, d.floor)
				d.node.visible = true
				npcs.append(d)
				_earth(d).burst(_at(d.pos.x, d.pos.y, d.floor), dice)
				_play("land")
			if d.f >= d.long.Come_Up + EARTH_FIRST:
				_act(d, "Stand")
				d.wait = 1
		"Fall":                           # the clip Hit, then the dust cloud takes it away
			if d.f == 16.0:
				if not d.get("broken", false): d.cloud.start(Vector3(d.pos.x - ORIGIN.x, FLOOR + d.floor, d.pos.y - ORIGIN.y), dice)
				_play("foe_die")
				_blow(0, 0.04, 0.3, 0.5, 0.15)
			if d.f >= 36.0:
				d.node.visible = false
			if d.f == 58.0:
				_drop_bag(d.pos, d.stats[2], d.face)
			if d.f >= 60.0:
				d.act = "Gone"
		"Gone":
			if d.f >= ORC_AGAIN and _back_by_time(d) and Vector2(d.home.x - pos.x, d.home.y - pos.y).length() > 120.0 and _npc_at(d.home.x, d.home.y, d.floor, d) == null:
				d.pos = d.home
				d.prev = d.home + Vector3(0, 0, d.floor)
				_wake(d)
				if not d.has("buds") and not worm: d.act = "Born"
				d.f = 0.0
		"Born":
			if d.f >= 40: _act(d, "Stand")
	d.cloud.tick()

const Burrow := preload("res://burrow.gd")
const WORMS := [7, 8, 9]
func _earth(d: Dictionary) -> Node3D:
	if not d.has("earth"):
		d.earth = Burrow.new()
		world.add_child(d.earth)
	return d.earth

func _rate(d: Dictionary, clip: String) -> float:      # out of a long jump the blow falls as he comes down
	return 1.0 if clip == "Attack" and d.act == "Attack" and d.get("with", "") == "leap" else float(d.look.get("rate", {}).get(clip, 1.0)) * (0.5 if clip == "Attack" and d.get("with", "") == "slow" else 1.0)

func _hide(d: Dictionary) -> void:           # the worm is under the ground
	d.node.visible = false
	npcs.erase(d)
	_act(d, "Under")
	d.wait = dice.randi_range(10, 80)

const LUNGE_PACE := 1.25
const SPORES_AT := 20.0
const EARTH_FIRST := 14.0
func _strikes_him(d: Dictionary) -> void:      # one harm for one move, also when it lasts
	if d.done: return
	if dodge_since <= NARROW and _reaches(d, dodge_at):
		d.done = true
		_narrow(d)
	elif _reaches(d, pos):
		if _untouchable():
			d.done = true
			_narrow(d)
		elif _hurt(d): d.done = true

var only_move := OS.get_environment("LANDSTALKER_GODOT_MOVE")      # test aid: this move (Unwind, Cast, Vanish, Lunge ..) is made whenever the distance allows it, without dice
func _begin(d: Dictionary, to: Vector2) -> bool:      # one of its moves, if one fits the distance and the dice say so
	if safe > 0: return false
	var dz: float = pos.z - d.floor
	if d.type in [35, 36, 37]:
		if dz < 0 or dz > 33: return false
	elif absf(dz) > (10.0 if grounded else 34.0): return false
	var a := _ahead(d, to)
	if d.look.get("mind", "") == "unicorn": return Minds.unicorn(self, d, to)
	if d.type in [136, 137, 138]: return Minds.mage(self, d, a)
	for m in d.look.strikes:
		if a.x < m[1] or a.x > m[2] or a.y > m[3]: continue
		if not d.long.has(m[0]) and not m[0] in Minds.OWN: continue
		if not _direct() and not m[0] in Minds.FREE and _striking() >= AT_ONCE: continue
		if d.type == 23 and m[1] == -48 and maxf(absf(a.x), a.y) <= 40: continue
		if d.type == 24 and m[1] == -56 and maxf(absf(a.x), a.y) <= 48: continue
		if m[0] in Minds.OWN and not Minds.can(self, d, m[0]): continue
		if m[4] < 1 and m[0] != only_move and dice.randf() >= m[4]: continue
		var what: String = m[0]
		d["with"] = ""
		if m[5] is Array:
			var luck := dice.randf()
			for q in m[5]:
				if luck < q[1]:
					d["with"] = q[0]
					break
			if d["with"].begins_with("!"): what = d["with"].substr(1)
		else: d["with"] = m[5]
		if what == "Flee":
			d.flee = 32 if _direct() else roundi(32.0 / TIME)
			_act(d, "Walk")
			return true
		_commit_face(d)
		if what in ["Rush", "Leap", "Pause", "Pounce"] or d["with"] == "leap":
			d.dir = Vector2(sin(d.face), cos(d.face)) if _direct() else to.normalized()
			if not _direct(): d.face = atan2(to.x, to.y)
		_act(d, what)
		if testing: print("pass %d foe %d: %s %s from %.0f" % [pass_no, d.type, what, d["with"], to.length()])
		return true
	return false

func _as_there(d: Dictionary, to: Vector2) -> bool:      # standing and walking of the enemies with `strikes`; true = that is all for this pass
	if not d.act in ["Stand", "Walk"]: return false
	var see: Array = d.look.see
	var worm: bool = d.look.get("worm", false)
	if not _awake(d, to, see[0], see[1], see[2]):
		d.chase = false
		if worm:
			_act(d, "Go_Down")
			return true
		if d.act == "Walk":
			d.face = lerp_angle(d.face, atan2(d.dir.x, d.dir.y), 0.2)
			if _slide(d, d.dir * d.look.pace): d.walk_f += d.look.pace / float(d.get("stride", 0.42))
			else: d.f = 99.0
			if d.f >= 16.0 / TIME: _act(d, "Stand")
		else:
			d.wait -= 1
			if d.wait <= 0:
				d.dir = Vector2.from_angle(dice.randi_range(0, 3) * PI / 2)
				_act(d, "Walk")
		return true
	if not d.chase:
		d.chase = true
		d.wait = mini(d.wait, 8)
	d.face = lerp_angle(d.face, atan2(to.x, to.y), 0.14)
	if d.act == "Stand" and d.wait > 0:
		d.wait -= 1
		Minds.guards(self, d, to)             # out of breath, but not blind
		return true
	d.flee = maxi(0, int(d.get("flee", 0)) - 1)
	if d.flee == 0 and _begin(d, to): return true
	if d.type in [136, 137, 138]: return true
	var far := to.length()
	if d.flee > 0:                            # turns its back on him and runs a little way off
		d.dir = d.dir.lerp(-to.normalized(), 0.2).normalized()
		d.face = lerp_angle(d.face, atan2(-to.x, -to.y), 0.3)
		if _slide(d, d.dir * d.look.pace): d.walk_f += d.look.pace / float(d.get("stride", 0.42))
		else: d.flee = 0
		return true
	var span := maxf(absf(to.x), absf(to.y))
	if worm and span > 40 and span <= 56 and dice.randi_range(0, 999) < (38 if d.type == 9 else 32):
		_act(d, "Go_Down")
		return true
	# Close the lateral gap too. Stopping at a radius of 21 can strand an
	# attacker diagonally outside its eight-unit lane forever.
	if far > 21.0 or _direct() and _ahead(d, to).y > 8.0:
		var aim := _approach(d, to)
		d.dir = aim if _direct() and far <= 32 else d.dir.lerp(aim, 0.14).normalized()
		if d.act == "Stand" and not worm:
			d.dir = aim
			_act(d, "Walk")
			d.wait = 0
		if _slide(d, d.dir * d.look.pace): d.walk_f += d.look.pace / float(d.get("stride", 0.42))
		elif far > 30.0: d.dir = d.dir.rotated(1.1 if int(d.home.x + d.home.y) / 16 % 2 == 0 else -1.1)      # round the one that stands in its way
	elif d.act == "Walk":
		_act(d, "Stand")
		d.wait = 3
	return true

func _in_blow(d: Dictionary, at: Vector3) -> bool:
	return super(d, at) if d.kind == "orc" else _reaches(d, at)

func _reaches(d: Dictionary, at: Vector3) -> bool:
	return at.z < d.floor + 24.0 and at.z > d.floor - 20.0 and _enemy_strike(d, at)

func _show_foe(d: Dictionary, now: float) -> void:
	if d.kind != "foe":
		super(d, now)
		return
	var clip: String = "Stand" if d.act in ["Born", "Gone", "Under", "Asleep", "Wakes", "Dozes"] else "Hit" if d.act == "Fall" else "Walk" if d.act == "Rush" else "Leap" if d.act == "Leap" and d.long.has("Leap") else Minds.clip(d.act)
	if not d.long.has(clip):
		clip = "Stand"
	var f: float = fposmod(now, d.long.Stand) if clip == "Stand" else fposmod(d.walk_f, d.long.Walk) if clip == "Walk" else minf(maxf(now - EARTH_FIRST, 0.0) if clip == "Come_Up" else now * _rate(d, clip), d.long[clip] - 0.5)
	if clip == "Attack" and d.act == "Attack" and d.window.y > 0:
		f = _attack_frame(d.window, now, d.hit_at, d.long.Attack - 0.5)
	elif clip == "Lunge" and d.act == "Lunge" and d.rush_ticks > 0:
		f = remap(now, 0.0, d.rush_ticks, 6.0, d.long.Lunge - 0.5)
	elif d.act == "Hit" and clip == "Hit": f = minf(_reel_frame(d, now, d.long.Hit), d.long.Hit - 0.5)
	if d.act == "Cast" and clip == "Cast" and _direct(): f = minf(now * 60.0 / 45.0, d.long.Cast - 0.5)
	var own := Minds.frame(d.act, now)
	if own >= 0.0: f = minf(own, d.long[clip] - 0.5)
	d.ap.play(clip)
	d.ap.seek(f / 60.0, true)

func _parried(d: Dictionary) -> bool: return d.kind == "foe" and d.act == "Block" and d.f >= 1.0

func _draw_foe(d: Dictionary, p: Vector3) -> void:
	if d.kind == "slime":
		super(d, p - Vector3(0, 0, d.floor))      # its shadow counts from the floor
	elif d.kind == "orc":
		super(d, p)
	else:
		if d.has("buds"):
			_show_buds(d, p)
			if d.act in ["Asleep", "Wakes", "Dozes"]: return
			d.node.visible = d.act != "Gone" and (d.act != "Fall" or d.f < 36.0)
		if Minds.draw(self, d, p): return
		d.node.scale = Vector3.ONE * (GHOST_SIZE if d.has("small") else 1.0) * (smoothstep(4.0, 30.0, d.f) * 0.98 + 0.02 if d.act == "Born" else 1.0 - 0.45 * smoothstep(18.0, 36.0, d.f) if d.act == "Fall" else 1.0)

func _scene(n: int, d: Dictionary) -> void:
	super(n, d)
	if n == 7:                                # Fara is carried away: Gumi as it is afterwards
		stay = true
		_leave(scene_file_path, Vector2.ZERO)

# ---- the camera stays out of the hills (user 2026-12-24: he could look under the map) ----------------------------------------------------------------------------
# Where a cliff or hill stands between the camera and Nigel it rises until it looks over the edge; the player's own tilt is kept and comes back behind the hill.
const CLEAR := 10.0                    # units above the ground
var relief := {}                       # cell -> height of the ground, the ring round the map too
var lift := 0.0                        # degrees it looks down more than the player set

func _ground_under(p: Vector3):          # p = place in the world, times CELL
	return scape.height(p.x + ORIGIN.x, p.z + ORIGIN.y) if scape != null else relief.get(Vector2i(floori((p.x + ORIGIN.x) / 16.0), floori((p.z + ORIGIN.y) / 16.0)))
func _hill(turn: float, steep: float, soon := Vector3.ZERO) -> float:      # by how many degrees the camera must look down more steeply, so that no ground lies between it and him
	var way := Vector3(sin(deg_to_rad(yaw + turn)), 0.0, cos(deg_to_rad(yaw + turn)))
	var least := steep
	var r := dist * 0.1
	while r < dist * cos(deg_to_rad(least)):
		var p := (target + soon + way * r) * CELL
		var h = _ground_under(p)
		if h != null: least = maxf(least, rad_to_deg(atan2(h + CLEAR + FLOOR - p.y, r * CELL)))
		r += maxf(0.5, dist / 26.0)
	return clampf(least - steep, 0.0, 72.0)
func _in_rock(tilt: float, back: float) -> bool:
	var p := (target + Basis.from_euler(Vector3(deg_to_rad(tilt), deg_to_rad(yaw), 0)) * Vector3(0, 0, back)) * CELL
	var h = _ground_under(p)
	return h != null and p.y - FLOOR < h + 5.0
var near_by := 1000.0                  # metres, how far back the lens may go
func _free_way(turn: float, tilt: float, soon := Vector3.ZERO, room_ := 7.0) -> float:      # how far the ray from him to the lens runs over free ground
	var way := Basis.from_euler(Vector3(deg_to_rad(tilt), deg_to_rad(yaw + turn), 0)) * Vector3(0, 0, 1)
	var back := Vector3(way.x, 0.0, way.z).normalized() * 14.0
	var r := 1.6
	while r < dist + 1.5:
		var p := (target + soon + way * r) * CELL
		var h = _ground_under(p)
		var wall = _ground_under(p + back)      # it keeps off the face of the rock too, not only off its top
		if h != null and p.y - FLOOR < h + room_ or wall != null and p.y - FLOOR < wall: return maxf(1.2, r - 1.2)
		r += 0.5
	return 1000.0
func _update_camera() -> void:
	if scape != null: scape.follow(_drawn_pos(), _drawn_pos() if cam == null else Vector3(cam.position.x * 16.0 + ORIGIN.x, cam.position.z * 16.0 + ORIGIN.y, cam.position.y * 16.0 - FLOOR))
	if not free_cam:                       # no rising, no coming nearer
		super()
		var reach := 60.0 + 17.2 * (old_zoom - 1.0)
		if sun_far != null and absf(sun_far.directional_shadow_max_distance - reach) > 0.2: sun_far.directional_shadow_max_distance = reach
		return
	if relief.is_empty():
		for g in data.get("ground", []):
			relief[Vector2i(int(g[0]), int(g[1]))] = float(g[3]) * 16.0
	var tilt := clampf(pitch, -80.0, -8.0)
	var soon := Vector3(vel.x, 0.0, vel.y) * 24.0 / CELL      # where he will be a moment later
	var need := maxf(_hill(0.0, -tilt), _hill(0.0, -tilt, soon))
	for o in [4.0, 9.0, 15.0, 24.0]:       # what will stand behind him a moment later when the camera turns: it begins to rise before, else it went through the rock (the largest jump of the picture, measured 2026-12-25)
		need = maxf(need, maxf(_hill(o, -tilt), _hill(-o, -tilt)) - o * 1.3)
	need = clampf(need, 0.0, maxf(0.0, tilt + 74.0))
	lift = need if pass_no < 3 else lerpf(lift, need, 0.16 if need > lift else 0.06)
	# right below a high wall no steepness helps: there the lens comes nearer
	var free := dist
	var steep := smoothstep(56.0, 70.0, need - tilt)
	if steep > 0.0:
		free = minf(_free_way(0.0, tilt - need), _free_way(0.0, tilt - need, soon))
		for o in [6.0, 14.0, 24.0, 38.0]: free = minf(free, minf(_free_way(o, tilt - need), _free_way(-o, tilt - need)) + o * 0.24)
		free = lerpf(dist, minf(free, dist), steep)
	near_by = free if pass_no < 3 else lerpf(minf(near_by, dist), free, 0.20 if free < near_by else 0.05)
	if steep > 0.0: near_by = minf(near_by, maxf(2.2, _free_way(0.0, tilt - lift, Vector3.ZERO, 1.0) + 0.8))      # never inside the rock, whatever the player does
	else: while lift < need and _in_rock(tilt - lift, near_by): lift += 1.5
	var far := dist
	dist = maxf(2.2, minf(dist, near_by))
	var own := pitch
	pitch = tilt - lift
	super()
	pitch = own if own >= -80.0 and own <= -8.0 else tilt
	dist = clampf(far, 3.0, 40.0)
	if sun_far != null:                    # the shadows reach as far beyond him as before when the lens goes back
		var reach := 46.0 + maxf(0.0, dist - 14.0)
		if absf(sun_far.directional_shadow_max_distance - reach) > 0.2: sun_far.directional_shadow_max_distance = reach

func _music_piece() -> String:
	return _piece_of(int(data.get("music", 3)))

# ---- doors of houses: as wide as they are ------------------------------------------------------------------------------
# The record of the original names ONE cell, but churches, shrines and the castle have doors two cells wide: who came in by the other half stood in the door and nothing happened (church of Mercator, user 2026-12-25).
func _door_span(h: Dictionary) -> Vector2:      # middle of the opening beside the middle of its cell, half its width (units)
	if h.has("span"): return h.span
	var to := Vector2i(int(h.dir[0]), int(h.dir[1]))
	var side := Vector2i(absi(to.y), absi(to.x))
	var behind := Vector2i(int(h.cell[0]), int(h.cell[1])) - to
	var open := func(k: Vector2i) -> bool: return cells.has(k) and not cells[k][1] and cells[k][0] <= h.z + 1.0
	var lo := -8.0
	var hi := 8.0
	if open.call(behind):
		if open.call(behind + side): hi += 16.0
		if open.call(behind - side): lo -= 16.0
	h.span = Vector2((lo + hi) / 2.0, (hi - lo) / 2.0)
	return h.span

const DOOR_LEAD := 4.0                  # so far beside the opening he is still led in (9 until 2026-12-27: it drew him into houses he only passed, user)
func _lane_shift(d: Vector2) -> Vector2:      # who walks against the frame beside a door slides into the door
	var over := super(d)
	if over != Vector2.ZERO or not armed or leaving != "": return over
	for h in data.get("houses", []):
		if int(h.room) == 592 or absf(pos.z - h.z) > 8.0: continue
		var to := Vector2(h.dir[0], h.dir[1])
		if d.normalized().dot(to) > -0.88: continue
		var side := Vector2(absf(to.y), absf(to.x))
		var rel := Vector2(pos.x - h.cell[0] * 16.0 - 8.0, pos.y - h.cell[1] * 16.0 - 8.0)
		if rel.dot(to) < -8.0 or rel.dot(to) > 14.0: continue
		var w := _door_span(h)
		var off := rel.dot(side) - w.x
		var free := maxf(w.y - HALF, 0.0)      # so far from the middle he still fits
		if absf(off) <= free or absf(off) > w.y + DOOR_LEAD: continue
		var step := side * -signf(off) * minf(1.0, absf(off) - free)
		if _ground_at(pos.x + step.x, pos.y + step.y, pos.z, false) != null: return step
	return over

func _note(jump: bool, slash: bool) -> void:
	super(jump, slash and sham == null)      # as Pockets he has no sword

func _worm_bites(d: Dictionary) -> void:      # besides the harm: the red worm poisons 40 of 100 (EnemyAI_Worm2 $1A5A4E), the blue one 10 and else confuses (EnemyAI_Worm3 $1A5E5C; its paralysis is never reached there: the same number is asked twice)
	var k := dice.randi_range(0, 99)
	var what := ("poison" if k < 40 else "") if d.type == 8 else "poison" if k < 10 else "confused"
	if what != "" and health > 0 and not journey.has(what): _strike_ill(what)

func _bad_luck() -> bool:                 # the spores of the black mushrooms
	var k := dice.randi_range(0, 99)
	var what := "poison" if k < 30 else "paralysed" if k < 50 else "confused" if k < 65 else "cursed" if k < 70 else ""
	if what == "" or journey.has(what): return false
	_strike_ill(what)
	return true
