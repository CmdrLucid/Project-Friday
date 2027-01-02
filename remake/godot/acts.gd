extends "res://place.gd"
# The behaviour programs of the original (RunSpriteBehaviour, spritebehaviours.asm), one command after the other, for everything that acts by itself: gates, switches, platforms, balls in the shrines
# (dungeon.gd) and the people of the story (rooms/story.json, tools/story_rooms.py).  A program is a list of [command, numbers]; a GoTo names its target in that list.
# Nigel walks 1.5 units per pass here and 2.0 in the original: TEMPO slows everything that moves or waits by the same share, so gaps, timers and balls are as hard as there.
const TEMPO := 0.75
const DIRS := [Vector2(0, -1), Vector2(1, 0), Vector2(0, 1), Vector2(-1, 0)]      # the original's NE SE SW NW
var PEOPLE := {2: ["massan_contrast/massan_villager/Massan.glb", 32], 71: ["massan_contrast/massan_woman/ochre/Massan.glb", 32], 64: ["massan_contrast/massan_villager/gumi/Gumi.glb", 32], 65: ["massan_contrast/massan_child/gumi/Gumi_Kind.glb", 21], 14: ["massan_animals/Dog.glb", 16], 15: ["massan_animals/Chicken.glb", 12],
	1: ["game/near/old_man/OldMan.glb", 30], 47: ["massan_contrast/massan_child/Massan_Kind.glb", 21], 49: ["game/near/massan_contrast/massan_woman/Gumi.glb", 32], 66: ["shrine_folk/Fara_Stake.glb", 38], 67: ["shrine_folk/Gumi_Praying.glb", 26],
	107: ["game/near/townsfolk/Woman_Blond.glb", 32], 79: ["game/near/townsfolk/Woman_Brown.glb", 32], 12: ["game/near/townsfolk/Woman_Red.glb", 32], 11: ["game/near/townsfolk/Man_Red.glb", 32], 50: ["game/near/castle_folk/Soldier.glb", 34], 52: ["game/near/castle_folk/Dexter.glb", 34],
	110: ["game/near/castle_folk/Arthur.glb", 34], 112: ["game/near/duke/Duke.glb", 34], 133: ["game/near/castle_folk/Zak.glb", 38], 82: ["game/near/ink/Ink.glb", 27], 106: ["game/near/wally/Wally.glb", 33], 111: ["game/near/castle_folk/Kayla_Bath.glb", 20], 81: ["", 16],
	3: ["game/near/townsfolk/Boy.glb", 22], 13: ["game/near/townsfolk/Girl.glb", 22], 121: ["game/near/townsfolk/Sailor.glb", 32], 122: ["game/near/pockets/Pockets.glb", 32], 119: ["game/near/monsters/Golem_Green.glb", 36], 35: ["game/near/monsters/Mummy_White.glb", 32], 37: ["game/near/monsters/Mummy_Red.glb", 32], 118: ["game/near/castle_folk/Lara.glb", 30], 105: ["game/near/kayla/Kayla.glb", 32], 80: ["game/near/townsfolk/Man_Brown.glb", 32], 115: ["game/near/townsfolk/Old_Man_Yellow.glb", 30], 147: ["game/near/monsters/Golem_White.glb", 36],
	63: ["game/near/townsfolk/Old_Woman.glb", 28], 48: ["game/near/castle_folk/Dwarf.glb", 34], 72: ["game/near/castle_folk/Dwarf_Woman.glb", 34], 132: ["game/near/castle_folk/Gnome.glb", 34], 53: ["nole_things/Raft.glb", 8], 158: ["game/near/duke/Duke.glb", 34]}      # Destel; the duke on his rafts (488, 525)
const AREAS := ["thieves", "kerker", "mir", "verla", "ost", "destel", "brunnen", "see", "mine", "tibor", "klein"]      # remake/lib/areas/__init__.py
var data := {}                        # of the room (route.gd, dungeon.gd)
var number := 0
var things: Array[Dictionary] = []    # everything but fighters and people, in the order of the ROM where it matters (slot)
var slot := {}                        # number of the entity -> its dictionary (things, foes, people)
var temp := {}                        # flags 1.x: only while he is in the room
var held := false                     # a scene holds Nigel
var play: Array = []                  # and leads him: castle.gd _playback
var play_jump := false
var people: Array[Dictionary] = []
var story_room := -1                  # its number in the story (601 to 603 are one place)
const BALL_R := {19: 7.5, 20: 13.5}      # radius of the models: they turn about their own middle and touch the ground
const ROCK := 98                      # the boulders of the landslide (449)

func _hurt(_d: Dictionary) -> bool:        # training.gd
	return false

func _act(_d: Dictionary, _what: String) -> void:      # training.gd
	pass

func _quake() -> void:                     # dungeon.gd: the ground rumbles
	pass

const BALLS := [19, 20, 73, 74]          # they hurt him from above too: nobody stands on them (the original takes a heart and throws him off; user 2026-12-30)
func _fighters() -> Array:                 # training.gd: its foes
	return []

# ---- bodies ------------------------------------------------------------------------------------------------------------
func _npc_at(x: float, y: float, z: float, me: Dictionary):
	for d in things:
		if d == me or not d.on or d.act != "" or me.is_empty() and _passes(d):
			continue
		var r: float = d.half + HALF
		if absf(x - d.pos.x) < r and absf(y - d.pos.y) < r and z < d.pos.z + d.tall - d.get("step", 4.0) and z + me.get("height", 32.0) > d.pos.z + 0.01:
			return d
	if not me.is_empty(): return super(x, y, z, me)
	if held: return null                      # a scene leads him: nobody is in his way (they hung on each other and the scene stood still, user 2026-12-25)
	var who = super(x, y, z, me)
	if who != null and pos.z < who.pos.z + who.height and Vector2(x - who.pos.x, y - who.pos.y).length() > Vector2(pos.x - who.pos.x, pos.y - who.pos.y).length() and absf(pos.x - who.pos.x) < 15.0 and absf(pos.y - who.pos.y) < 15.0: return null      # somebody stands in him: he can always go away from him
	return who

func _on_heads() -> bool: return not held      # nor does he climb on their heads in a scene

func _ground_at(x: float, y: float, z: float, airborne: bool):
	var g = super(x, y, z, airborne)
	if g == null:
		return null
	for d in things:
		if d.on and d.act == "" and absf(x - d.pos.x) < d.half + HALF and absf(y - d.pos.y) < d.half + HALF:
			var top: float = d.pos.z + d.tall
			if top <= z + d.get("step", 4.0) + 0.01 and d.pos.z < z + 0.01:
				g = maxf(g, top)
	return g

func _rides(d: Dictionary) -> bool:       # Nigel stands on it
	return absf(pos.x - d.pos.x) < d.half + HALF and absf(pos.y - d.pos.y) < d.half + HALF and absf(pos.z - d.pos.z - d.tall) < 1.2 and jump_i < 0

func _on_top(d: Dictionary) -> bool:
	if _rides(d):
		return true
	for o in things:
		if o.lift and o.act == "" and absf(o.pos.x - d.pos.x) < o.half + d.half - 2.0 and absf(o.pos.y - d.pos.y) < o.half + d.half - 2.0 and absf(o.pos.z - d.pos.z - d.tall) < 1.2:
			return true
	for o in _fighters():                 # any figure counts (TA_01 $010FBA asks SpriteUnderneath of all sixteen): in 27 of the swamp shrine an orc has to hold the switch while Nigel goes through the gate (user 2026-12-24)
		if not _out(o) and absf(o.pos.x - d.pos.x) < 7.5 + d.half and absf(o.pos.y - d.pos.y) < 7.5 + d.half and o.pos.z > d.pos.z - 1.0 and o.pos.z < d.pos.z + d.tall + 1.2:
			return true
	return false

# It rises under his feet: that lifts him and never stops it (platforms of speed 2 stood still as soon as he was on them, and a second one beside it that met him from below, 230, user 2027-01-01)
func _from_below(d: Dictionary) -> bool: return d.kind == "thing" and not d.foe and absf(pos.x - d.pos.x) < d.half + HALF and absf(pos.y - d.pos.y) < d.half + HALF and d.pos.z + d.tall < pos.z + 1.2
var taken_by := Vector2.ZERO                # by how much something has taken him along in this pass already
var taken_at := -1
var blocker := {}                          # the thing _free_for last found in the way
func _free_for(d: Dictionary, p: Vector3) -> String:      # "" = free, else what is in the way
	var r: float = d.half - 1.0
	for o in [Vector2(-r, -r), Vector2(r, -r), Vector2(-r, r), Vector2(r, r)]:
		var c = cells.get(Vector2i(floori((p.x + o.x) / 16.0), floori((p.y + o.y) / 16.0)))
		if c == null or c[0] > p.z + 0.01:
			return "wall"
	if absf(p.x - pos.x) < d.half + HALF and absf(p.y - pos.y) < d.half + HALF and p.z < pos.z + 30.0 and p.z + d.tall > pos.z + 1.2 and not (p.z > d.pos.z and _from_below(d)):
		return "nigel"
	for o in things:
		if o != d and o.on and o.act == "" and o.tall > 3.0 and absf(p.x - o.pos.x) < o.half + d.half - 1.0 and absf(p.y - o.pos.y) < o.half + d.half - 1.0 and p.z < o.pos.z + o.tall - 0.05 and p.z + d.tall > o.pos.z + 0.05:
			blocker = o
			return "thing"
	if d.kind == "person" and not d.get("ghost", false):      # people stand in each other's way, as there (CollisionDetect asks all sixteen): the guard of the banquet (85) stops at the duke instead of running on to the far wall (user 2026-12-27)
		for o in npcs:
			if o == d or o.get("ghost", false) or o.get("gone", false) or not o.has("height"): continue
			var far := maxf(absf(p.x - o.pos.x), absf(p.y - o.pos.y))
			if far < d.half + 7.99 and p.z < o.pos.z + o.height - 0.05 and p.z + d.tall > o.pos.z + 0.05 and far < maxf(absf(d.pos.x - o.pos.x), absf(d.pos.y - o.pos.y)):
				blocker = o
				return "person"
	return ""

func _gust_stops(p: Vector3) -> bool:      # training.gd: the whirlwind of the Ice Sword
	for o in things:
		if o.on and o.act == "" and o.tall > 3.0 and absf(p.x - o.pos.x) < o.half + 6.0 and absf(p.y - o.pos.y) < o.half + 6.0 and p.z < o.pos.z + o.tall - 4.0 and p.z + 16.0 > o.pos.z + 0.05: return true
	return super(p)

func _under(d: Dictionary, p: Vector3) -> float:           # what it would fall on
	var g := -80.0
	var r: float = d.half - 1.0
	for o in [Vector2(-r, -r), Vector2(r, -r), Vector2(-r, r), Vector2(r, r)]:
		var c = cells.get(Vector2i(floori((p.x + o.x) / 16.0), floori((p.y + o.y) / 16.0)))
		if c != null and c[0] <= p.z + 0.01:
			g = maxf(g, c[0])
	for o in things:
		if o != d and o.on and o.act == "" and absf(p.x - o.pos.x) < o.half + d.half - 1.0 and absf(p.y - o.pos.y) < o.half + d.half - 1.0 and o.pos.z + o.tall <= p.z + 0.05:
			g = maxf(g, o.pos.z + o.tall)
	if int(d.get("type", 0)) in BALLS and d.kind == "thing":      # it falls on heads, not into them (81: Kayla, Ink and Wally; in the original it turns back 40 above their floor, user 2026-12-30)
		for o in people:
			if o.on and not o.get("ghost", false) and absf(p.x - o.pos.x) < o.half + d.half - 1.0 and absf(p.y - o.pos.y) < o.half + d.half - 1.0 and o.pos.z + o.height <= p.z + 0.05: g = maxf(g, o.pos.z + o.height)
	return g

func _shift(d: Dictionary, v: Vector3) -> bool:            # one step of a thing; whoever stands on it goes along
	var hit := _free_for(d, d.pos + v)
	if hit != "":
		if hit == "nigel" and d.foe:
			_hurt(d)
		return false
	var nigel: bool = d.kind == "thing" and _rides(d)
	var under_him: bool = v.z > 0.0 and _from_below(d)
	var load := []
	for o in things:
		if o.lift and o.act == "" and o != d and absf(o.pos.x - d.pos.x) < o.half + d.half - 2.0 and absf(o.pos.y - d.pos.y) < o.half + d.half - 2.0 and absf(o.pos.z - d.pos.z - d.tall) < 1.2:
			load.append(o)
	var stands := -1e9                        # what else is under him and as high: he goes down only with the last of them
	if nigel and v.z < 0.0:
		for o in things: if o != d and o.on and not o.gone and o.tall > 3.0 and _rides(o): stands = maxf(stands, o.pos.z + o.tall)
	d.pos += v
	for o in load:
		o.pos += v
	if nigel:
		if taken_at != Engine.get_physics_frames():
			taken_at = Engine.get_physics_frames()
			taken_by = Vector2.ZERO
		if absf(v.x) + absf(v.y) > 0.0:       # on two platforms side by side he goes as far as one of them, not twice as far (231)
			var go := Vector2(v.x, v.y)
			var rest := go - taken_by if go.dot(taken_by) > 0.0 else go
			if go.dot(taken_by) > 0.0 and rest.dot(go) <= 0.0: rest = Vector2.ZERO
			taken_by += rest
			v = Vector3(rest.x, rest.y, v.z)
		var x := pos.x + v.x
		var y := pos.y + v.y
		if v.x != 0.0 and _ground_at(x, pos.y, pos.z + maxf(v.z, 0.0), true) != null and _npc_at(x, pos.y, pos.z, {}) == null: pos.x = x
		if v.y != 0.0 and _ground_at(pos.x, y, pos.z + maxf(v.z, 0.0), true) != null and _npc_at(pos.x, y, pos.z, {}) == null: pos.y = y
		if v.z < 0.0: pos.z = maxf(pos.z + v.z, stands)
	if under_him: pos.z = maxf(pos.z, d.pos.z + d.tall)
	return true

# ---- the programs -------------------------------------------------------------------------------------------------------
func _fl(b: int, bit: int) -> bool:
	return temp.has("%d.%d" % [b, bit]) if b == 1 else _flag("%d.%d" % [b, bit])

func _put_flag(b: int, bit: int, set: bool) -> void:
	var k := "%d.%d" % [b, bit]
	if b == 1:
		if set: temp[k] = true
		else: temp.erase(k)
	elif set:
		_set_flag(k)
	elif journey.has("flags"):
		journey.flags.erase(k)

func _floor_of_old() -> float: return 0.0      # castle.gd: so much higher the floor lies in the original

func _alive() -> int:
	return _fighters().filter(func(f): return not f.get("calm", false) and not _out(f)).size()

func _out(f: Dictionary) -> bool:         # beaten
	return f.act in ["Fall", "Gone", "Burst", "Born"]

func _slot_beaten(i: int) -> bool:
	return not slot.has(i) or (slot[i].has("health") and _out(slot[i])) or _flag("10.3")

func _condition(n: int, d: Dictionary) -> bool:
	var c := Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))
	match n:
		0: return _all_give_way()                                                  # 159: the ground gives way, the ball rolls
		1: return _on_top(d)
		30: return not _on_top(d)
		2: return _alive() == 0
		3, 4, 5: return _slot_beaten(n + 2)
		98: return _alive() > 0
		7: return c.y in [3, 4] and grounded                                       # 424: just out of Massan
		9: return c.y >= 36 and grounded                                          # 592: just back in Massan
		10: return c.y in [9, 10, 11] and cos(facing) < -0.5 and _flag("2.2") and not _flag("2.3") and not _flag("2.4")
		11: return c == Vector2i(10, 28) and _flag("2.2") and not _flag("2.4")
		12: return c == Vector2i(12, 28) and grounded and walk_to == Vector2.INF
		8: return not _flag("2.1") and c.x >= 40 and absi(c.y - 17) <= 1      # room 180: before the old man
		25: return c.x >= 32 and c.y == 21 and grounded                          # 602: Pockets gets a fright
		13: return c.y <= 22 and pos.z >= 31.0
		14: return c.x >= 16 and c.x <= 18 and c.y >= 7 and c.y <= 10 and pos.z > 47.0 and grounded
	return false

# 159, TA_00 $010F56: as soon as ONE of the six plates has lost its hold all six lose it in the same pass, else the ball hangs on those he did not tread on (user 2026-12-27; seen in the running original: all six at 71, 64)
func _all_give_way() -> bool:
	var six := range(6).filter(func(i): return slot.has(i) and slot[i].type == 21)
	if not six.any(func(i): return slot[i].grav): return false
	for i in six: slot[i].grav = true
	return true

func _run(d: Dictionary) -> void:          # one pass of its program
	var beat := _tempo()
	var prog: Array = d.script if d.has("script") else d.prog
	for step in 40:
		if d.pc >= prog.size() or d.get("gone", false):
			return
		var c: Array = prog[d.pc]
		if step > 0 and c[0] == "HiCutscene": return      # a scene always begins a pass: see.gd and mine.gd look for it there (else its words were passed over)
		var n: float = c[1] if c.size() > 1 else 0.0
		var pace: float = d.speed * beat
		var way: Vector2 = DIRS[d.dir_nr if d.has("dir_nr") else d.dir]
		match c[0]:
			"Pause":
				if n == 0.0 and d.pc == prog.size() - 1:
					return
				d.left = n if d.left < 0.0 else d.left - beat
				if d.left > 0.0:
					return
			"MoveRelative", "MoveNoClip", "MoveTimed":
				if d.left < 0.0: d.left = n
				var part := minf(beat, d.left)
				if d.speed <= 0.0:                    # Freeze ($01822A): he stands and only the time runs (Ludwig at the piano walked out of the room, user 2026-12-27)
					if d.kind != "person" and c[0] != "MoveTimed": return
					_walks(d, false)
					d.left -= part
					if d.left > 0.001: return
					d.pc += 1
					d.left = -1.0
					continue
				var v: Vector3 = Vector3(way.x, way.y, 0) * d.speed * part
				if d.kind == "person":
					_walks(d, true)
					if not d.get("stiff", false): d.face = atan2(way.x, way.y)      # he had turned to Nigel for a talk
				if c[0] == "MoveNoClip":
					d.pos += v
				elif c[0] == "MoveTimed": _shift(d, v)      # EB_MoveTimed $017B12: the clock runs on, whether he gets forward or not
				elif not _shift(d, v):
					d.jam = int(d.get("jam", 0)) + 1      # a person in a scene does not wait for ever behind somebody
					if d.kind != "person" or d.jam < 14 or blocker.get("type", 0) == ROCK and _free_for(d, d.pos + v) == "thing": return      # a boulder is pushed, not walked through: they wait until it rolls (449, user 2026-12-25)
					d.pos += v
				else: d.jam = 0
				_roll(d, v)
				d.left -= part
				if d.left > 0.001:
					return
				_walks(d, false)
			"MoveUntilCollision":
				var v: Vector3 = Vector3(way.x, way.y, 0) * pace
				if _shift(d, v):
					_roll(d, v)
					return
				if _free_for(d, d.pos + v) == "nigel":
					d.jam = int(d.get("jam", 0)) + 1
					if d.kind != "person" or d.jam < 14: return
				d.jam = 0
				for k in 5:                     # up to the wall, to the unit
					v *= 0.5
					_shift(d, v)
			"MoveUpRelative", "MoveDownRelative":
				if d.left < 0.0: d.left = n
				if d.speed <= 0.0:
					return
				var part := minf(beat, d.left)
				if not _shift(d, Vector3(0, 0, d.speed * part * (1.0 if c[0] == "MoveUpRelative" else -1.0))):
					return
				d.left -= part
				if d.left > 0.001:
					return
			"MoveUpAbs", "MoveDownAbs", "MoveUpToInit":
				var goal: float = d.home.z if c[0] == "MoveUpToInit" else n
				var v: float = clampf(goal - d.pos.z, -pace, pace)
				if absf(v) > 0.001:
					_shift(d, Vector3(0, 0, v))
					return
			"MoveDownUntilCollision":
				var g := _under(d, d.pos)
				if d.pos.z > g + 0.01:
					if d.foe and absf(d.pos.x - pos.x) < d.half + HALF - 2.0 and absf(d.pos.y - pos.y) < d.half + HALF - 2.0 and d.pos.z < pos.z + 34.0 and d.pos.z > pos.z:
						_hurt(d)
						d.pos.z = maxf(g, d.pos.z - pace)
						return
					_shift(d, Vector3(0, 0, maxf(g - d.pos.z, -pace)))
					return
			"GoTo":
				d.pc = int(n)
				d.left = -1.0
				if step > 30: return
				continue
			"TurnCW", "SetDirCW", "TurnCWImm": _turn(d, 1)
			"TurnCCW", "SetDirCCW", "TurnCCWImm": _turn(d, 3)
			"Turn180", "SetDir180", "SetDir180Imm": _turn(d, 2)
			"TurnNE", "TurnNEImm", "SetDirNE", "SetDirNEImm": _turn(d, 0 - _dir(d))
			"TurnSE", "TurnSEImm", "SetDirSE", "SetDirSEImm": _turn(d, 1 - _dir(d))
			"TurnSW", "TurnSWImm", "SetDirSW", "SetDirSWImm": _turn(d, 2 - _dir(d))
			"TurnNW", "TurnNWImm", "SetDirNW", "SetDirNWImm": _turn(d, 3 - _dir(d))
			"TurnRandom": _turn(d, chance.randi_range(0, 3))
			"MoveRandomTime":                   # so many passes, walls do not stop the clock (EB_MoveRandomTime: least, most)
				if c.size() > 2:
					if d.left < 0.0: d.left = float(chance.randi_range(int(n), int(c[2])))
					if d.speed > 0.0:
						if d.kind == "person": _walks(d, true)
						_shift(d, Vector3(way.x, way.y, 0) * d.speed * beat)
						d.left -= beat
						if d.left > 0.001: return
						_walks(d, false)
			"SetTarget": d.target = Vector2(n * 256.0 + float(c[2]) - 192.0, float(c[3]) * 256.0 + float(c[4]) - 192.0)
			"MoveToTarget":
				var rest: Vector2 = d.get("target", Vector2(d.pos.x, d.pos.y)) - Vector2(d.pos.x, d.pos.y)
				if rest.length() > 0.5 and d.speed > 0.0:
					var go := rest.limit_length(pace)
					d.pos += Vector3(go.x, go.y, 0)
					return
			"TileSwap": _tile_swap(int(n), d)
			"Jump":                             # only from the ground: Ink and Wally hopped higher and higher (100) and away over the furniture and the walls (user 2026-12-27)
				if d.get("hop", -1) < 0:
					d.hop = 0
					d.home.z = d.pos.z
				elif d.hop >= 16 and (d.get("kind", "") == "foe" or d.get("grav", false)):      # one hop after the other: the next begins on the ground under him (563: every second hop of the gnomes was lost, they slid along instead; the original bounces)
					var on = _cell_top(d.pos.x, d.pos.y)
					d.hop = 0
					if on != null and absf(float(on) - d.home.z) < 20.0: d.home.z = float(on)
			"MoveToXY":                         # game cells; the map begins at 12
				d.pos = Vector3((n - 12.0) * 16.0 + 8.0, (c[2] - 12.0) * 16.0 + 8.0, d.pos.z)
				d.prev = d.pos
				if d.kind == "person" and not d.has("unseen"): _parked(d)      # sent away again (the dwarf of 415)
			"MoveToZ":
				d.pos.z = n - _floor_of_old()
				d.prev = d.pos
			"DisableRotation": d.stiff = true
			"EnableRotation":
				d.stiff = false
				_turn(d, 0)
			"PlaybackInput":                    # 11: down from the ledge into the circle of the ritual (601)
				held = true
				if n == 11.0: walk_to = Vector2(200, 456)
				elif not _at_start(int(n)): return      # the scene waits until he stands where the walk begins
				else: _playback(int(n))
			"RotatePlayer":
				facing = atan2(DIRS[int(n)].x, DIRS[int(n)].y)
				_faced_by(facing)
			"DisableWalkBack": d.stiff = true
			"EnableWalkBack": d.stiff = false
			"TurnRandomImm": _turn(d, _any_way(d))
			"MakeInvisible":
				d.erase("unseen")
				if d.has("node"): d.node.visible = false
			"PrintText": _caption(int(n) * 256 + int(c[2]))
			"RepeatBegin": d.rounds = int(n) - 4 if number == 85 else int(n)      # Ludwig at the piano: 18 rounds there; a round takes a third longer here, 14 are as long as his piece (83 s)
			"RepeatEnd":
				d.rounds = int(d.get("rounds", 1)) - 1
				if number == 85 and (Input.is_action_pressed("ui_accept") or _piece_over()): d.rounds = 0      # who has heard enough holds the button; and when the piece is over he gets up (he sat on in silence, user 2026-12-27)
				if d.rounds > 0:
					var back := int(d.pc)
					while back > 0 and prog[back][0] != "RepeatBegin": back -= 1
					d.pc = back
			"Freeze": d.speed = 0.0
			"Speed1": d.speed = 1.0
			"Speed2": d.speed = 2.0
			"Speed3": d.speed = 4.0
			"Speed4": d.speed = 8.0
			"EnableGravity": d.grav = true
			"DisableGravity":
				d.grav = false
				d.foot = false
			"ShowWhenClear":
				if _in_box(d):
					return
				if not d.on:
					d.on = true
					if d.door: _play("gate")
			"MakeVisible": d.on = true
			"Hide": d.on = false
			"DecayFlash":
				_decay(d)
				d.dissolves = true
			"HideSprite":
				_vanish(d)
				return
			"ResetToInit":
				d.pos = d.home
				d.prev = d.home
				d.fall = 0
				if d.has("dir0"): d.dir = d.dir0      # InitRotAndSize ($0183..); so far only where it was looked at (134)
			"SetFlag": _put_flag(int(c[1]), int(c[2]), true)
			"ClearFlag": _put_flag(int(c[1]), int(c[2]), false)
			"WaitFlagSet":
				if not _fl(int(c[1]), int(c[2])): return
			"WaitFlagClear":
				if _fl(int(c[1]), int(c[2])): return
			"SetEntitySpeed":
				if slot.has(int(c[1])): slot[int(c[1])].speed = float([0, 1, 2, 4, 8][int(c[2])])
			"ActivateSwitch": _press(d, true)
			"ResetSwitch": _press(d, false)
			"PlaySound" when SCENE_SONGS.has(int(n)): _scene_song(str(int(n)), int(n) == 47)
			"PlaySound": _play({88: "gate", 116: "secret", 73: "bump", 84: "fall"}.get(int(n), ""))
			"WaitForCondition":
				if not _condition(int(n), d): return
				if n == 0.0 and d.type == 20:
					_quake()
			"Pause4s":
				held = true
				walk_to = Vector2.INF
				_stand_ready()
			"ResetPlayback": held = false
			"TriggerCutscene":
				d.pc += 1
				_scene(int(n), d)
				return
			"MakeHostile" when d.kind == "thing": d.foe = true
			"MakeHostile":
				for k in range(int(d.pc) + 1, prog.size()):      # what the scene still does before he fights
					if prog[k][0] == "ResetPlayback": held = false
					elif prog[k][0] == "SetFlag": _put_flag(int(prog[k][1]), int(prog[k][2]), true)
					elif prog[k][0] == "PlaySound" and SCENE_SONGS.has(int(prog[k][1])): _scene_song(str(int(prog[k][1])), true)      # 492: only then the music of the fight
					else: break
				d.erase("script")
				d.home = Vector3(d.pos.x, d.pos.y, 0)
				_act(d, "Stand")
				return
			_:
				if _command(c, d): return         # what only one area needs (areas/<name>.gd)
		d.pc += 1
		d.left = -1.0

# Who waits beside the map for his part (his first move is MoveToXY, or he stands at a place below zero) is not seen there from the land or the cave around, only once he is in the room: the four dogs of 560 stood
# on the meadow behind the maze (user 2026-12-31).  Who only stands off the walk map (the duke on his raft, 488) stays to be seen.
func _parked(d: Dictionary) -> void:
	if d.get("node") == null or not d.node.visible or _cell_top(d.pos.x, d.pos.y) != null: return
	var first := ""
	for c in d.get("prog", []): if first == "" and str(c[0]).begins_with("Move"): first = c[0]
	if first != "MoveToXY" and d.pos.x >= 0.0 and d.pos.y >= 0.0: return
	d.node.visible = false
	d.unseen = true

func _any_way(_d: Dictionary) -> int: return chance.randi_range(0, 3)
func _bottomless(_d: Dictionary) -> bool: return false      # castle.gd: he hangs over the open trap door
func _piece_over() -> bool: return false      # castle.gd: the music of the scene has come to its end
func _command(_c: Array, _d: Dictionary) -> bool:      # true = not finished in this pass
	return false

func _playback(_n: int) -> void:          # castle.gd: a way of Nigel's that the original has recorded
	pass

func _faced_by(_a: float) -> void: pass     # castle.gd
func _at_start(_n: int) -> bool: return true      # castle.gd
func _stand_ready() -> void: pass         # castle.gd: a scene has taken him, he goes to the place it needs

func _tempo() -> float: return TEMPO      # castle.gd: scenes in which he walks behind somebody go at the pace of a walk

func _caption(_n: int) -> void:            # castle.gd: a line of Kayla's song
	pass

func _tile_swap(_n: int, _d: Dictionary) -> void:      # an area: a piece of the room looks and stands different from now on
	pass

func _decay(d: Dictionary) -> void:        # flickers away
	d.on = false
	d.flash = 20

func _dir(d: Dictionary) -> int:           # fighters keep a way of their own in dir
	return int(d.dir_nr) if d.has("dir_nr") else int(d.dir)

func _give(item: String) -> void:         # into the bag, without a chest
	var bag: Dictionary = journey.get("bag", {})
	bag[item] = int(bag.get(item, 0)) + 1
	journey.bag = bag

func _turn(d: Dictionary, by: int) -> void:
	if d.has("dir_nr"):
		d.dir_nr = posmod(int(d.dir_nr) + by, 4)
		d.face = atan2(DIRS[d.dir_nr].x, DIRS[d.dir_nr].y)
		return
	d.dir = posmod(int(d.dir) + by, 4)
	if d.kind == "person" and not d.get("stiff", false):
		d.face = atan2(DIRS[d.dir].x, DIRS[d.dir].y)

func _walks(d: Dictionary, yes: bool) -> void:
	if d.kind == "person" and d.ap:
		var want := "Walk" if yes and d.ap.has_animation("Walk") else "Stand"
		if want != d.clip and d.ap.has_animation(want):
			d.clip = want
			d.ap.play(want, 0.15)
		if d.clip == want: d.ap.speed_scale = clampf(d.speed * _tempo() / 1.2, 0.8, 1.8) if want == "Walk" else 1.0      # as in the opening
	elif d.has("script"):
		d.act = "Walk" if yes else "Stand"
		d.f = 0.0
		d.walk_f += 1.0

func _roll(d: Dictionary, v: Vector3) -> void:
	if d.kind == "thing" and d.type in [19, 20] and d.has("node"):
		var axis := Vector3(v.y, 0, -v.x).normalized()
		if axis.length() > 0.5:
			d.node.basis = Basis(axis, v.length() / BALL_R[d.type]) * d.node.basis

func _in_box(d: Dictionary) -> bool:
	if absf(pos.x - d.pos.x) < d.half + HALF + 0.5 and absf(pos.y - d.pos.y) < d.half + HALF + 0.5 and pos.z < d.pos.z + d.tall and pos.z + 30.0 > d.pos.z:
		return true
	if walk_left > 0 and d.door:
		return true
	for f in _fighters():
		if not _out(f) and absf(f.pos.x - d.pos.x) < d.half + 8.0 and absf(f.pos.y - d.pos.y) < d.half + 8.0:
			return true
	return false

func _press(d: Dictionary, down: bool) -> void:
	if d.pressed == down or not d.has("node"):
		return
	d.pressed = down
	if d.node.get_child_count() > 1:
		(d.node.get_child(0) as Node3D).visible = not down
		(d.node.get_child(1) as Node3D).visible = down
	if down: _play("switch")

func _vanish(d: Dictionary, at_once := false) -> void:
	d.on = false
	d.gone = true
	if at_once: d.show = 0.0
	if d.kind == "person":
		npcs.erase(d)
		people.erase(d)
		if at_once or d.get("dissolves", false) or not _fades(d): d.node.queue_free()      # who dissolves in a cloud (Dexter, the mummies of the crypt) is gone with it
	elif d.door and not at_once and d.lock == "":
		_play("gate")

# ---- the original takes a figure away on the spot when its part is over (HideSprite): it fades there in a moment.  From 2026-12-27 to 30 its picture walked on to the nearest door instead; that led people through
# scenes, back to Nigel and into walls, taken out again (user 2026-12-30: 'fuehrt zu mehr Problemen als Loesungen').  Nobody is led anywhere the original does not lead him --------------------------------------
const FADES := 14.0                      # passes
var walkers: Array = []                  # who fades just now: [figure, passes (below 0: he waits), what comes then, way per pass]

# who leaves a scene through the trees (Kayla, Ink and Wally in 567, the gnomes of 563) walked on through the trunks to be seen: he fades where the wood begins and is there again when he comes out of it (2026-12-31)
func _in_the_wood(d: Dictionary) -> void:
	var c = cells.get(Vector2i(floori(d.pos.x / 16.0), floori(d.pos.y / 16.0)))
	var was: float = d.get("wood", 0.0)
	var now := move_toward(was, 1.0 if c != null and c[1] and c[0] > d.pos.z + 500.0 else 0.0, 1.0 / FADES)
	if now == was: return
	d.wood = now
	if d.has("node") and is_instance_valid(d.node): for m in d.node.find_children("*", "GeometryInstance3D", true, false): m.transparency = now

func _fades(d: Dictionary, then := Callable(), late := 0, way := Vector2.ZERO) -> bool:      # late = passes before it begins; false = there is nothing to be seen of him
	if walkers.any(func(w): return is_same(w[0], d)): return true
	if not d.has("node") or not is_instance_valid(d.node) or not d.node.visible or d.get("wood", 0.0) > 0.9: return false
	walkers.append([d, -late, then, way])
	return true

func _fade_out() -> void:                # one pass
	for w in walkers.duplicate():
		var d: Dictionary = w[0]
		if is_instance_valid(d.node):
			d.prev = d.pos
			w[1] += 1
			if w[1] < 0: continue
			d.pos += Vector3(w[3].x, w[3].y, 0)
			for m in d.node.find_children("*", "GeometryInstance3D", true, false): m.transparency = clampf(w[1] / FADES, 0.0, 1.0)
			if w[1] < FADES: continue
			d.node.queue_free()
		walkers.erase(w)
		if w[2].is_valid(): w[2].call()

func _gravity(d: Dictionary) -> void:
	var g := _under(d, d.pos)
	if d.pos.z <= g + 0.01:
		d.fall = 0
		return
	var fast: float = FALL_DOWN[mini(d.fall, FALL_DOWN.size() - 1)]
	d.fall += 1
	var z := maxf(g, d.pos.z - fast)
	if absf(d.pos.x - pos.x) < d.half + HALF - 2.0 and absf(d.pos.y - pos.y) < d.half + HALF - 2.0 and z < pos.z + 30.0 and d.pos.z >= pos.z + 24.0:
		if d.foe: _hurt(d)
		return                                # it lies on his head until he steps aside
	d.pos.z = z
	if z <= g + 0.01:
		d.fall = 0
		if d.type == 18: _play("land")      # nothing else is heard when it comes down by itself: $63 belongs to his hands alone (ProcessActionButton); what crashes says so in its program ($58)  (user 2026-12-24)

func _fly_on(d: Dictionary) -> void:        # thrown
	d.fall += 1
	var p: Vector3 = d.pos + Vector3(d.way.x, d.way.y, 0)
	var r: float = d.half - 1.0
	for o in [Vector2(-r, -r), Vector2(r, -r), Vector2(-r, r), Vector2(r, r)]:
		var c = cells.get(Vector2i(floori((p.x + o.x) / 16.0), floori((p.y + o.y) / 16.0)))
		if c == null or c[0] > d.pos.z + 0.01:
			if d.way != Vector2.ZERO: _hits_wall(d)
			d.way = Vector2.ZERO
			p = d.pos
	if not d.on or d.act != "flies": return      # it burst
	d.pos = p
	var g := _under(d, d.pos)
	d.pos.z = maxf(g, d.pos.z - minf(maxf(d.fall - 3.0, 0.0) * 0.35, 7.0))
	if d.pos.z <= g + 0.01:
		d.act = ""
		d.fall = 0
		d.home = d.pos

func _hits_wall(_d: Dictionary) -> void:      # hands.gd: a thrown thing meets a wall
	pass

# Platforms that fall under him (WaitForCondition 1 .. HideSprite: 123 125 202 263 272 275 280 292 312 322 393 755) are back after BACK passes, at their place and as before.  In the original only when he comes into
# the room anew: whoever had used them up was stuck there (263, user 2027-01-01: "sollten nach ner Weile wiederkommen")
const BACK := 300
func _falls_for_good(d: Dictionary) -> bool:
	if d.get("foe", false) or not d.has("prog") or d.prog.size() < 4 or d.prog[-1][0] != "HideSprite": return false
	return d.prog.any(func(c): return c[0] == "WaitForCondition" and int(c[1]) == 1)
func _comes_back(d: Dictionary) -> void:
	d.away = int(d.get("away", 0)) + 1
	if d.away < BACK: return
	if absf(pos.x - d.home.x) < d.half + HALF + 4.0 and absf(pos.y - d.home.y) < d.half + HALF + 4.0: return      # not into him, nor under his feet
	d.away = 0
	d.gone = false
	d.on = true
	d.show = 0.0
	d.grav = false
	d.fall = 0
	d.pos = d.home
	d.prev = d.home
	d.pc = d.prog.find(d.prog.filter(func(c): return c[0] == "WaitForCondition")[0])
	d.left = -1.0

func _update_things() -> void:
	for d in things + people:
		d.prev = d.pos
	for d in things:
		if d.gone:
			d.show = move_toward(d.show, 0.0, 0.045)
			if _falls_for_good(d): _comes_back(d)
			continue
		if d.act == "flies":
			_fly_on(d)
			continue
		if d.act == "held":
			continue
		if d.grav: _gravity(d)
		_run(d)
		d.show = move_toward(d.show, 1.0 if d.on else 0.0, 0.07)
		d.flash = maxi(0, d.flash - 1)
		if d.foe and d.on and absf(pos.x - d.pos.x) < d.half + HALF + 1.6 and absf(pos.y - d.pos.y) < d.half + HALF + 1.6 and pos.z < d.pos.z + d.tall + (1.2 if int(d.type) in BALLS else -3.0) and pos.z + 30.0 > d.pos.z:
			_hurt(d)
	for d in people.duplicate():
		if d.has("prog"):
			if d.get("hop", -1) >= 0:             # a hop of the dance
				d.hop += TEMPO if d.grav else 1.0      # as long as his way under it: the duke came down before the step and walked into it (53, user 2026-12-30)
				var arc := sin(PI * minf(d.hop / 26.0, 1.0))
				if d.grav:                        # onto a rock
					var g := _under(d, d.pos)
					d.pos.z = maxf(g, d.home.z + 24.0 * arc)
					if d.hop > 13 and d.pos.z <= g + 0.01: d.hop = -1
				else:
					d.pos.z = d.home.z + (10.0 if number == 601 else 24.0) * arc      # 24 as in the original (170: Lara stamps her foot); the ritual of Gumi stays as it was approved
				if d.hop >= 26: d.hop = -1
			elif d.grav:
				var g := _under(d, d.pos)
				if g <= -80.0: g = -900.0 if _bottomless(d) else d.pos.z        # waiting outside the room (98: the two behind the door)
				d.fall = d.fall + 1 if d.pos.z > g + 0.01 else 0
				d.pos.z = maxf(g, d.pos.z - FALL_DOWN[mini(d.fall, FALL_DOWN.size() - 1)])
				var up = _cell_top(d.pos.x, d.pos.y) if d.get("foot", false) else null      # he goes on over a step without a hop: up with him, not through it
				if up != null and up > d.pos.z and up <= d.pos.z + 20.0: d.pos.z = minf(up, d.pos.z + 2.0)
			_run(d)
			if not d.has("unseen"): _in_the_wood(d)
			if d.has("unseen") and _cell_top(d.pos.x, d.pos.y) != null:
				d.erase("unseen")
				if is_instance_valid(d.node): d.node.visible = true

func _update_person(d: Dictionary) -> void:
	if not d.has("prog"):
		super(d)

func _add_person(base: String, e: Dictionary) -> void:
	var t := int(e.type)
	if PEOPLE[t][0] == "":                    # nobody to be seen, only a program that runs the scene
		var q := Vector3(e.x, e.y, e.z)
		var u := {"kind": "person", "i": int(e.i), "type": t, "node": Node3D.new(), "ap": null, "clip": "Stand", "pos": q, "prev": q, "home": q, "half": 0.0, "tall": 0.0, "height": 0.0, "dir": 0, "speed": 1.0, "prog": e.prog, "pc": 0, "left": -1.0, "on": true, "show": 1.0,
			"gone": false, "foe": false, "grav": false, "fall": 0, "act": "", "lift": false, "door": false, "lock": "", "talk": -1, "talking": false, "mode": "stand", "stride": 1.0, "face": 0.0, "direction": 0, "flash": 0, "ghost": true}
		world.add_child(u.node)
		people.append(u)
		slot[u.i] = u
		return
	var n := _model(base, {"file": PEOPLE[t][0]})
	if n == null:
		push_warning("dungeon: missing " + PEOPLE[t][0])
		return
	world.add_child(n)
	var ap := _find_player(n)
	if ap:
		for c in ap.get_animation_list():
			ap.get_animation(c).loop_mode = Animation.LOOP_LINEAR
		ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_PHYSICS
		var first: String = "Stand" if ap.has_animation("Stand") else "Pray"
		if ap.has_animation(first):
			ap.play(first)
			ap.seek(chance.randf() * ap.get_animation(first).length, true)
			if t in [119, 147]:               # statues
				ap.seek(0.0, true)
				ap.pause()
	# weight as in the original: everybody but who carries its mark "flies" (dungeon records have it; the ghosts of 293 walked on over the step through the air, the hops of 802 were a third as high, 2026-12-31); not Fara at the stake (66), Kayla in her bath (111)
	var heavy: bool = bool(e.get("grav", not e.get("fly", true) and not t in [66, 111, 119, 147]))
	var p := Vector3(e.x, e.y, e.z)
	var d := {"kind": "person", "i": int(e.i), "type": t, "node": n, "ap": ap, "clip": "Stand", "pos": p, "prev": p, "home": p, "half": float(e.half), "tall": float(PEOPLE[t][1]), "height": float(PEOPLE[t][1]), "dir": int(e.dir), "speed": float(e.speed), "prog": e.prog,
		"pc": 0, "left": -1.0, "on": true, "show": 1.0, "gone": false, "foe": false, "grav": heavy, "foot": heavy, "fall": 0, "act": "", "lift": false, "door": false, "lock": "", "talk": int(e.talk) if e.get("talk") != null else -1, "talking": false, "mode": "stand", "wait": 0, "rng": chance,
		"stride": 12.8, "face": 0.0, "direction": int(e.dir), "flash": 0}
	d.face = atan2(DIRS[d.dir].x, DIRS[d.dir].y)
	n.rotation.y = d.face
	people.append(d)
	npcs.append(d)
	slot[d.i] = d


# ---- the story of the first chapter -------------------------------------------------------------------------------------
# Flags of the original: 2.0 the bear told of the broken bridge (424), 2.1 met Prospero, 0.0 talked to him (the bears mend the bridge, Fara is kidnapped), 2.2 the mayor told it (592),
# 2.3 Friday saw the byroad, 2.4 the ritual in Gumi, 0.6 the gate of the swamp shrine, 2.5 Fara is free.
const STAGES := [["4.2", 5], ["2.5", 4], ["2.4", 3], ["0.0", 2], ["2.0", 1]]      # scriptflagcheck.asm
const SCENES := {1: ["0538", "0539"], 2: ["053A", "053B"], 3: ["054A", "054B", "054C"], 4: ["054D"], 5: ["054E", "054F"], 6: ["0550", "0551"], 9: ["0553", "0554"], 11: ["0555"], 12: ["0556", "0557"], 13: ["0558", "0559"], 14: ["055A", "055B"], 15: ["055C"], 17: ["052D"], 21: ["055F"], 33: ["056D", "056E"], 34: ["056F", "0570"], 18: ["052E"], 19: ["052F"], 28: ["0530"], 128: ["0531"], 29: ["0532", "0533", "0534"], 284: ["07FE", "07FF", "0800", "0801", "0802", "0803", "0804"]}      # message numbers (lang/en_tone.json)
const FREE_WALK := ["2.0", "2.1", "0.0", "2.2", "2.3", "2.4", "2.5", "4.2", "4.4", "2.6"]      # 4.2 the mayor of Massan has thanked him, 4.4 Pockets seen in Gumi, 2.6 the landslide is cleared
const HER_LINES := ["0560", "0563", "0566", "0569", "0579", "052D", "0531", "0534", "0536", "0540", "0548", "054D", "054E", "0800", "0801", "0803", "0849", "084A", "084B", "06F2", "06F5", "06F6", "06F9", "06FA", "06FB", "06FC", "06FF", "0701", "0704", "071F", "0721", "0722", "0723", "0726", "072D", "0734", "0775", "0778"]      # her lines: she comes out of the pack for them (user 2026-12-24)
var friday_out := false                   # she came for a talk and goes home after it
var friday_t := 0
var walk_to := Vector2.INF                # a scene walks Nigel there
var cam_near := 0.0                       # and how near it comes (0 = as it is)
var cam_scene := Vector2.INF              # yaw, pitch of a scene
var walk_face := INF                      # and how he stands then
var after_talk := ""                      # flag that is set when the talk is over
var chance := RandomNumberGenerator.new()
static var story_book = null

func _take_journey() -> void:
	super()
	var known: Dictionary = journey.get("flags", {})
	if journey.has("from_save"): known.erase("as_dog")      # a journey that is read in again: he is himself (there the shape is no flag, only in the memory)
	if known.has("story"):
		if not known.has("road"):             # saved before the landslide was there: whoever is beyond it has the way free
			known["road"] = true
			var at := int(journey.get("out", 0)) if int(journey.get("out", 0)) > 0 else int(journey.get("room", 0))
			if at in range(445, 457) and not at in [449, 452, 453] or at >= 610:
				known["2.6"] = true
				if known.has("2.5"): known["4.2"] = true
			journey.flags = known
		return
	known["road"] = true
	# a start without the story: a new game begins it; a test start or a save from before it walks freely through what was open then
	var free := []
	if journey.has("from_save") or journey.has("out") or journey.has("from"):
		var beyond: bool = known.has("swamp_gate") or int(journey.get("room", 0)) > 609 or int(journey.get("bag", {}).get("idol_stone", 0)) > 0
		var home: bool = int(journey.get("room", 0)) in range(593, 601)      # recorded in Massan: the story begins now
		free = FREE_WALK if beyond else [] if home else ["2.0", "2.1", "0.0", "2.2"]
	elif _test_run() and OS.get_environment("LANDSTALKER_GODOT_FLAGS") == "":
		free = FREE_WALK
	for k in free:
		known[k] = true
	known["story"] = true
	journey.flags = known

func _stage() -> int:
	for s in _story_of(-1).get("list", STAGES):
		if _flag(s[0]):
			return int(s[1])
	return 0

func _story_of(room: int) -> Dictionary:
	if story_book == null:
		var f: String = preload("res://where.gd").assets().path_join("rooms/story.json")
		story_book = JSON.parse_string(FileAccess.get_file_as_string(f)) if FileAccess.file_exists(f) else {}
		for a in AREAS:                       # the areas have files of their own (story_rooms.py --area)
			var g := f.get_base_dir().path_join("story_%s.json" % a)
			var more = JSON.parse_string(FileAccess.get_file_as_string(g)) if FileAccess.file_exists(g) else null
			if more is Dictionary:
				for k in more:
					if k != "stages": story_book[k] = more[k]
	if room < 0:                              # all 30 stages of the original
		return {"list": story_book.stages} if story_book.has("stages") else {}
	return story_book.get(str(room), {})

func _story_talk(room: int) -> bool:       # what the people say now; the table holds what differs, the rest stays as the room has it
	story_room = room
	var t: Dictionary = _story_of(room).get("talk", {})
	var best := {}
	var till := -1
	for k in t:
		if int(k) <= _stage() and int(k) > till:
			till = int(k)
			best = t[k]
	if best.is_empty():
		return false
	var now := {}
	for k in talk_table:
		now[int(k)] = talk_table[k]
	for k in best:
		var e: Dictionary = best[k]
		for a in best[k].get("alt", []):      # most flags first: 'already spoken to', 'has it already'
			if a[0].all(func(f): return _flag(f)):
				e = a[1]
				break
		now[int(k)] = e
	_quest_talk(room, now)
	talk_table = now
	return true

# Helga's quest is a chapter of its own (GetFlagProgress, third list: 36.4, 39.4, 39.7): the girl in the shape of a dog in Massan (CS_0004), her Marty in the hut (CS_003C); area tibor
func _quest_talk(room: int, now: Dictionary) -> void:
	for k in now:                         # Ludwig (CS_001A_1): whoever does not want to hear it hears it all the same
		if now[k] is Dictionary and now[k].get("lines", []) == ["0316", "0317"]: now[k] = {"lines": ["0316", "0317"], "yes": ["0318", "0319", "031A", "031B"], "no": ["031C", "0318", "0319", "031A", "031B"]}
	if room == 592 and _flag("36.4"): now[4] = {"lines": ["01AE", "01AF", "01B0", "01B1", "01B2", "01B3"], "set": ["39.4"]}
	if room == 592 and not _flag("24.0") and _stage() < 2: now[0] = {"lines": [], "act": [16]}      # Massan: he asks for the little missy, Friday hears it (CS_0082, user 2026-12-27)
	if room == 633 and not _flag("5.2") and _stage() in range(9, 12): now[8] = {"lines": [], "act": [47]}      # Purin in the street, until she is at home in 680 (5.5): CS_001D
	if room == 631: now[15] = {"lines": ["03E5" if _flag("26.2") else "03E4"]} if _flag("20.4") else {"lines": [], "act": [106]}      # who borrows 100 golds and brings back twice as many (CS_00F4)
	if room == 631 and _stage() == 23 and not _flag("42.1"):      # back from Mir's tower: the first word to one of the two guards of the castle and they step aside (CS_00E5_2, CS_00E6_2)
		for k in [8, 9]: now[k] = {"lines": [], "act": [239], "set": ["27.4"]}
	if room != 480: return
	if _flag("36.4"): now[1] = {"lines": ["04C5" if _flag("39.7") else "04C4" if _flag("39.4") else "04C6"]}
	if _flag("39.7"): now[2] = {"lines": ["01B5", "01B6", "01B7"]} if _flag("28.2") else {"lines": ["01B4"], "set": ["28.2"]}

func _set_flag(k: String) -> void:
	super(k)
	if k in ["24.6", "25.0"] and _flag("24.6") and _flag("25.0") and not _flag("5.4"):      # turned away at the castle and at Madame Yard's: now the girl stands at the fountain (CS_0016_3, CS_00E5_3)
		_set_flag("5.4")
		return
	if story_room >= 0: _story_talk(story_room)      # from now on they say something else

const TALK_ITEMS := {0: "EkeEke", 30: "Sun Stone", 51: "Safety Pass"}      # what {Item} means in their words
func _try_talk() -> void:
	for e in talk_table.values():
		if e is Dictionary and TALK_ITEMS.has(int(e.get("item", -1))):
			for l in e.lines: texts[l] = {"t": str(texts.get(l, {}).get("t", "")).replace("{Item}", TALK_ITEMS[int(e.item)])}
	super()
	if talk_npc.is_empty():
		return
	if story_room == 593 and talk_npc.talk == 0 and _stage() == 4:      # the mayor's thanks: the Red Jewel, now the bears clear the road
		after_talk = "4.2"
	# Ryuma and the thieves (area thieves): 610 the man behind the wall has overheard them (CSA_0014), then he runs through the town (flag 2.7); 622 the mayor thanks Nigel (CSA_0021) and fetches the pass (CSA_0022: 4.3)
	if story_room == 610 and talk_npc.get("i", -1) == 2 and talk_npc.has("prog") and _flag("4.2") and not _flag("2.7"): _says(["055D", "055E"], "1.0")
	if story_room == 622 and talk_npc.talk == 3 and _flag("4.1") and not _flag("4.3"): _says(SCENES[33], "1.0")

func _says(lines: Array, then: String) -> void:
	talk_entry = {"lines": lines}
	talk_queue = lines.duplicate()
	talk_asked = false
	after_talk = then
	_next_message()

func _hidden_by(rule: Array) -> bool:
	for f in rule[1]:
		if _flag("%d.%d" % [f[0], f[1]]) != (int(f[2]) != 0):
			return false
	return true

func _setup_story(base: String, room: int) -> void:      # after the room has its own people
	var s := _story_of(room)
	if s.is_empty() or OS.get_environment("LANDSTALKER_GODOT_EMPTY") != "":
		return
	var gone := {}
	for h in s.hide:
		if _hidden_by(h):
			gone[int(h[0])] = true
	var played := {}
	for t in s.things:
		played[int(t.i)] = true
	for d in npcs.duplicate():               # whoever is not there now, or is played by his program
		for k in s.spots:
			if (gone.has(int(k)) or played.has(int(k))) and absf(d.home.x - s.spots[k][0]) < 9.0 and absf(d.home.y - s.spots[k][1]) < 9.0:
				npcs.erase(d)
				people.erase(d)
				d.node.queue_free()
				break
	for t in s.things:
		if int(t.type) == ROCK:
			_add_rock(base, t)
		elif not PEOPLE.has(int(t.type)):          # outdoors things with a program (areas/out_ost.gd)
			if not gone.has(int(t.i)): _story_thing(base, t)
		elif not gone.has(int(t.i)):
			# everybody in a scene stands on the ground, as in the original: the duke left over the stairs in the air (user 2026-12-25).  Not those a program lifts itself (Fara at the stake)
			# who has his weight switched off and on by the program has it until then (53: Kayla, Ink and Wally came in high in the air, user 2026-12-30)
			# and everybody the original itself lets stand on the ground (no flag "flies"): MoveToZ only says how high he appears; the dog of 560 ran on at 48 over the steps down to the wood (user 2026-12-31)
			t.grav = (not t.get("fly", false) or t.prog.any(func(c): return c[0] == "DisableGravity") or not t.prog.any(func(c): return c[0] in ["MoveUpRelative", "MoveDownRelative", "MoveUpAbs", "MoveDownAbs", "MoveToZ"])) and not int(t.type) in [53, 66, 111]
			_add_person(base, t)
			if slot.has(int(t.i)): slot[int(t.i)].foot = t.grav
			var g = _cell_top(t.x, t.y)
			if slot.has(int(t.i)) and g != null:
				slot[int(t.i)].pos.z = g
				slot[int(t.i)].home.z = g
			if slot.has(int(t.i)): _parked(slot[int(t.i)])
	if room == 449 and not _flag("2.6") and _flag("24.3"):      # left before the rocks were moved: it begins again
		journey.flags.erase("24.3")
	_story_talk(room)
	print("story: room %d, stage %d, %d play, %d hidden" % [room, _stage(), people.size(), gone.size()])

func _story_thing(_base: String, _t: Dictionary) -> void: pass      # areas/out_ost.gd

func _add_rock(base: String, e: Dictionary) -> void:
	var p := Vector3(e.x, e.y, e.z)
	var prog: Array = e.prog
	if prog.size() > 1 and _flag("2.6"):       # pushed into the gap for good
		p = Vector3(p.x - 48.0, p.y, 0)
		prog = [["Pause", 0]]
	var d := {"kind": "thing", "i": int(e.i), "type": ROCK, "pos": p, "prev": p, "home": p, "half": float(e.half), "tall": float(e.tall), "height": float(e.tall), "dir": int(e.dir), "face": 0.0, "speed": float(e.speed), "prog": prog, "pc": 0, "left": -1.0,
		"on": true, "show": 1.0, "gone": false, "foe": false, "stats": [0, 1, 0], "grav": prog.size() > 1, "fall": 0, "act": "", "lift": false, "door": false, "lock": "", "pressed": false, "flash": 0, "talk": -1, "talking": false, "mode": "thing"}
	things.append(d)
	slot[d.i] = d
	var n := _model(base, {"file": "road_things/Landslide_Rock.glb"})
	if n:
		world.add_child(n)
		n.rotation.y = [0.0, 2.1, 3.9, 5.3][things.size() % 4]
		d.node = n

func _process(dt: float) -> void:
	if dialogue: dialogue.restore()
	if cam_scene != Vector2.INF:               # a scene turns the camera to where it can be seen; afterwards it is his again
		var k := 1.0 - exp(-dt * 2.2)
		if free_cam:                             # the camera of the original does not move in a scene
			yaw += wrapf(cam_scene.x - yaw, -180.0, 180.0) * k
			pitch += (cam_scene.y - pitch) * k
		if free_cam and cam_near > 0.0: dist += (cam_near - dist) * k
		if not held and talk_mode == "": cam_scene = Vector2.INF
	super(dt)
	_draw_rocks()
	for w in walkers: if is_instance_valid(w[0].node): _place_person(w[0], dt)

func _draw_rocks() -> void:
	for d in things:
		if d.type == ROCK and d.has("node"):
			var p: Vector3 = d.prev.lerp(d.pos, Engine.get_physics_interpolation_fraction())
			d.node.position = Vector3(p.x - ORIGIN.x, p.z + FLOOR, p.y - ORIGIN.y)

var robot = null                           # test aid (robot.gd)
var robot_asked := false
func _physics_process(dt: float) -> void:
	if dialogue: dialogue.restore()
	if not robot_asked:
		robot_asked = true
		robot = load("res://robot.gd").make(get_tree())
	if robot != null: robot.tick(self)
	_lead_on()
	_scene_song_watch()
	super(dt)
	_fade_out()
	if friday_out and talk_mode == "":
		if fly_mode == "hover":
			_call_friday()                     # home into the pack
			friday_out = false
		elif fly_mode in ["", "back"]:
			friday_out = false

# which piece of the original belongs to a room: music byte of the room & 31 -> RoomMusicLUT $002A32; an own song of Mods/music for that number comes first (massan.gd _setup_audio)
const PIECES := {0: "37", 1: "3", 2: "19", 3: "1", 4: "2", 5: "33", 7: "29", 8: "19", 9: "38", 10: "39", 11: "10", 12: "20", 13: "43", 14: "42", 15: "34", 16: "21", 17: "41", 18: ""}      # the whole table (2026-12-27: 187 inside rooms had played the town or the cave): castle, cave, overworld, town, dungeon, church, trees, throne room, palace of Nole, crypt, town under the soldiers, labyrinth, Kazalt, the last rooms, Twinkle, Gola, 18 = silence; 6 = Gumi: $23 while it is possessed, $24 when Fara is free
func _piece_of(byte: int) -> String:
	if byte & 31 == 6:
		return "36" if _flag("2.5") else "35"
	return PIECES.get(byte & 31, "1")

# ---- the music of a scene over that of the place (2026-12-27, user: 'mach die Musik der Szenen noch'): PlaySound of the programs, SND_Music* of the scenes and SPEECHES that begin with a song.  The place is silent
# meanwhile and goes on where it was: after RestoreBGM of the original, when the bosses are beaten, when a piece that has an end is over, when he is somewhere else.  "" = the place again, "-" = silence.
const SCENE_SONGS := [11, 12, 22, 47]      # the duke comes, a prize, Kayla, bosses
const SONG_AT := {"0166": "36", "016D": "36", "016F": "36", "0354": "36", "0355": "36", "0359": "36", "0356": "14", "03C2": "14", "03D5": "14", "03D7": "14",      # who sings: 'GROW!', 'Weigh anchor!' (special character actions 2 and 3)
	"07A3": "31", "07AE": "39", "07B0": "-", "07B1": "", "07C1": "45", "07C6": ""}      # 170: the duke's game of tag, Lara's spell, her knight, back home (XS_00E5 E9 EB F0 F2)
var over_song: AudioStreamPlayer = null
var over_id := ""                         # what plays or is being read
var over_in := -1                         # the room it belongs to
var over_foes := 0                        # 1 = ends with the enemies, 2 = they have been seen
func _scene_song(id: String, foes_ := false) -> void:
	if id == over_id or over_id == "" and id == _music_piece() and id != "-": return
	_scene_song_off()
	if id == "": return
	print("music: scene %s in %d" % [id, number])
	over_id = id
	over_in = number
	over_foes = 1 if foes_ else 0
	if id == "-": return
	var base: String = preload("res://where.gd").assets()
	if over_jobs.has(id): WorkerThreadPool.wait_for_task_completion(over_jobs[id])
	over_jobs[id] = WorkerThreadPool.add_task(_read_scene_song.bind(base, id, get_instance_id()))      # read beside the game: some megabytes
static var over_jobs := {}
static func _read_scene_song(base: String, id: String, who: int) -> void:
	_scene_song_there.call_deferred(id, _song(base, id), Songs.is_once(base, int(id)), who)
static func _scene_song_there(id: String, song: Array, once: bool, who: int) -> void:
	if over_jobs.has(id):
		WorkerThreadPool.wait_for_task_completion(over_jobs[id])
		over_jobs.erase(id)
	var g = instance_from_id(who)
	if g != null and not g.is_queued_for_deletion(): g._scene_song_read(id, song, once)
func _scene_song_read(id: String, song: Array, once: bool) -> void:
	if id != over_id or over_song != null: return
	if song.is_empty():
		over_id = ""
		if music != null: music.stream_paused = false
		return
	if once and song[0].get("loop") != null: song[0].set("loop", false)      # a jingle ends, also when it is an own song
	over_song = AudioStreamPlayer.new()
	over_song.bus = "Music"
	over_song.stream = song[0]
	over_song.volume_db = song[1]
	add_child(over_song)
	over_song.play()
func _scene_song_off() -> void:
	if over_id == "": return
	print("music: scene %s ends" % over_id)
	over_id = ""
	if over_song != null:
		var old := over_song
		over_song = null
		var tw := create_tween()
		tw.tween_property(old, "volume_db", -46.0, 0.7)
		tw.tween_callback(old.queue_free)
	if music != null: music.stream_paused = false
func _scene_song_watch() -> void:
	if over_id == "": return
	if over_foes > 0:
		if _alive() > 0: over_foes = 2
		elif over_foes == 2: return _scene_song_off()
	if number != over_in or over_song != null and not over_song.playing: return _scene_song_off()
	if music != null and not music.stream_paused: music.stream_paused = true

func _update_acts() -> void:
	if talk_mode != "":
		for d in things + people:
			d.prev = d.pos
		return
	_update_things()

func _update_npcs() -> void:               # village and houses; route.gd calls _update_acts itself
	_update_acts()
	super()

func _scene(n: int, d: Dictionary) -> void:
	print("story: scene %d" % n)
	if n == 205 and slot.has(2): slot[2].hop = 0      # 610: he hops to be seen (CSA_00CD)
	if n == 34:
		after_talk = "4.3"
		_give("safety_pass")
	if not SCENES.has(n):
		return
	talk_npc = d
	d.talking = true
	if d.has("ap") and d.kind == "person" and d.ap:
		_walks(d, false)
	talk_entry = {"lines": SCENES[n]}
	talk_queue = SCENES[n].duplicate()
	talk_asked = false
	_next_message()

var dialogue: Node

func _friday_line(id: String) -> bool:
	return id in HER_LINES

func _next_message() -> void:
	if not talk_queue.is_empty() and SONG_AT.has(talk_queue[0]): _scene_song(SONG_AT[talk_queue[0]])
	if not talk_queue.is_empty() and flyer != null and fly_mode == "" and not friday_out and _friday_line(talk_queue[0]):
		friday_out = true                      # first she comes out of the pack, then she speaks
		friday_t = 0
		talk_mode = "friday"
		talk_box.visible = false
		_call_friday()
		return
	var said := talk_entry
	var line := str(talk_queue.front()) if not talk_queue.is_empty() else ""
	super()
	if talk_mode == "type" and line != "":
		if not dialogue:
			dialogue = preload("res://dialogue.gd").new()
			add_child(dialogue)
		dialogue.begin(line)
	if talk_mode != "":
		return
	if after_talk != "":
		var f := after_talk
		after_talk = ""
		if f == "4.2":
			var bag: Dictionary = journey.get("bag", {})
			bag["red_jewel"] = 1
			journey.bag = bag
		_put_flag(int(f.get_slice(".", 0)), int(f.get_slice(".", 1)), true)
	for f in said.get("once", []) + said.get("set", []) + (said.get("yes_set" if talk_yes else "no_set", []) if talk_asked else []):      # spoken to for the first time; flags of the lines themselves (script word $1400)
		_set_flag(f)
	if 13 in said.get("act", []).map(func(v): return int(v)) and not _flag("2.6"):      # 449: the two women thank him and clear the road
		held = true
		walk_to = Vector2(470, 208) if pos.x < 470.0 else Vector2(pos.x, pos.y)
		walk_face = -PI / 2
		cam_scene = Vector2(86, -30)
		_scene(13, slot.get(3, {}))
		after_talk = "1.0"

func _update_talk(press: bool, mv: Vector2) -> void:
	if talk_mode != "friday":
		super(press, mv)
		return
	friday_t += 1
	if fly_mode == "hover" or friday_t > 240:
		_next_message()

var pivot := preload("res://pivot.gd").new()

func _pose_hero() -> void:
	super()
	if held and grounded and clip == "Stand" and lying == "" and cut == "":
		pivot.advance(hero.rotation.y if is_nan(pivot.yaw) else pivot.yaw, facing)
		pivot.pose(self)
	else:
		pivot.clear()

func _place_hero(dt: float = 1.0) -> void:
	super(dt)
	if held and not is_nan(pivot.yaw): hero.rotation.y = pivot.yaw

var lying := ""                           # clip he lies in: Sleep, Death
func _load_clip(want: String) -> String:
	return lying if lying != "" else super(want)

func _stick() -> Vector2:
	if held and walk_left == 0:
		var a := deg_to_rad(yaw)
		return Vector2(way_dir.dot(Vector2(cos(a), -sin(a))), -way_dir.dot(Vector2(-sin(a), -cos(a))))
	return super()

# ---- led by a scene (user 2026-12-25: he had spoken to the maid standing askew to the door, hung at the wall, the controls stayed off): he finds the way round what stands there, hops up a step; if he makes no way for
# 1.5 s he is put where he should be, and a scene in which nothing at all moves any more for 5 s gives him back his controls
const NO_WAY := 90
const NOTHING := 300
var way_dir := Vector2.ZERO
var way_goal := Vector2.INF
var way_road: Array = []                  # the corners on the way there
var way_n := 0                            # passes without getting nearer
var way_all := 0
var way_rest := INF
var still_n := 0
var still_of := 0
func _led_to() -> Vector2: return walk_to
func _led_pace() -> float: return 0.6
func _led_there() -> void:
	walk_to = Vector2.INF
	if walk_face != INF:
		facing = walk_face
		walk_face = INF

func _runs() -> bool: return not (held and walk_left == 0)      # led he walks, as in the opening

func _box_top(p: Vector2):                 # highest cell under his box, null = he cannot stand there
	var t := -1e9
	for o in [Vector2(-HALF, -HALF), Vector2(HALF, -HALF), Vector2(-HALF, HALF), Vector2(HALF, HALF)]:
		var c = cells.get(Vector2i(floori((p.x + o.x) / 16.0), floori((p.y + o.y) / 16.0)))
		if c == null or c[1]: return null
		t = maxf(t, c[0])
	for d in things:
		if d.on and d.get("act", "") == "" and d.tall > 4.0 and absf(p.x - d.pos.x) < d.half + HALF and absf(p.y - d.pos.y) < d.half + HALF and d.pos.z + d.tall > t + 4.0 and d.pos.z < t + 30.0: return null
	return t

const HOP_UP := 17.0
func _line_free(from: Vector2, to: Vector2) -> bool:
	var z := pos.z
	var n := ceili(from.distance_to(to) / 4.0)
	for i in range(1, n + 1):
		var t = _box_top(from.lerp(to, i / float(n)))
		if t == null or t > z + HOP_UP: return false
		z = t
	return true

func _no_door(_c: Vector2i) -> bool: return true      # castle.gd: a door on the way would take him out of the room

func _road_to(goal: Vector2) -> Array:     # over the cells, then with the corners cut
	var here := Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))
	var end := Vector2i(floori(goal.x / 16.0), floori(goal.y / 16.0))
	var from := {here: here}
	var line := [here]
	var best := here
	while not line.is_empty() and not from.has(end):
		var c: Vector2i = line.pop_front()
		for w in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var q: Vector2i = c + w
			if from.has(q) or q != end and not _no_door(q): continue
			var t = _box_top((Vector2(q) + Vector2(0.5, 0.5)) * 16.0)
			if t == null or t < -60.0 or t > float(cells[c][0] if cells.has(c) else pos.z) + HOP_UP: continue
			from[q] = c
			line.append(q)
			if Vector2(q - end).length() < Vector2(best - end).length(): best = q
	var road := [goal]
	var k: Vector2i = from[end] if from.has(end) and end != here else best
	while k != here:
		road.push_front((Vector2(k) + Vector2(0.5, 0.5)) * 16.0)
		k = from[k]
	road.push_front((Vector2(here) + Vector2(0.5, 0.5)) * 16.0)
	while road.size() > 1 and _line_free(Vector2(pos.x, pos.y), road[1]): road.pop_front()
	return road

func _put_there(goal: Vector2) -> void:
	if _box_top(goal) == null or _box_top(goal) > pos.z + 64.0:      # nobody can stand there (a fir, a rock): he stays at the nearest place he can reach.  563: into a fir, whose cell is a thousand high, up into the sky (user 2026-12-31: 'Figuren, die durch die Gegend schweben')
		var road := _road_to(goal)
		var near: Vector2 = road[road.size() - 2] if road.size() > 1 else Vector2(pos.x, pos.y)
		print("led: nobody can stand at (%.0f, %.0f) in %d, he goes to (%.0f, %.0f)" % [goal.x, goal.y, number, near.x, near.y])
		if near.distance_to(goal) >= Vector2(pos.x, pos.y).distance_to(goal) - 1.0 or _box_top(near) == null:      # he is as near as one can be
			vel = Vector2.ZERO
			_led_there()
			return
		goal = near
	print("led: no way from (%.0f, %.0f) to (%.0f, %.0f) in %d, he is put there" % [pos.x, pos.y, goal.x, goal.y, number])
	var t := -1e9
	for o in [Vector2(-HALF, -HALF), Vector2(HALF, -HALF), Vector2(-HALF, HALF), Vector2(HALF, HALF)]:
		var c = cells.get(Vector2i(floori((goal.x + o.x) / 16.0), floori((goal.y + o.y) / 16.0)))
		if c != null: t = maxf(t, c[0])
	pos = Vector3(goal.x, goal.y, t if t > -60.0 else pos.z)
	vel = Vector2.ZERO
	jump_i = -1

func _lead_on() -> void:                   # one pass, before he moves
	way_dir = Vector2.ZERO
	_watch_scene()
	var goal := _led_to() if held and walk_left == 0 and leaving == "" and talk_mode == "" else Vector2.INF
	if goal == Vector2.INF:
		way_goal = goal
		return
	var at := Vector2(pos.x, pos.y)
	if goal != way_goal:
		way_goal = goal
		way_n = 0
		way_all = 0
		way_rest = INF
		way_road = [goal] if _line_free(at, goal) else _road_to(goal)
	if at.distance_to(goal) < 1.3:
		if _ground_at(goal.x, goal.y, pos.z, true) != null:
			pos.x = goal.x
			pos.y = goal.y
		way_goal = Vector2.INF
		_led_there()
		return
	while way_road.size() > 1 and (at.distance_to(way_road[0]) < 1.5 or _line_free(at, way_road[1])):
		way_road.pop_front()
		if way_rest < 0.0: way_rest = INF
	var rest := at.distance_to(way_road[0])
	for i in range(1, way_road.size()): rest += way_road[i - 1].distance_to(way_road[i])
	way_all += 1
	if rest < way_rest - 0.2:
		way_rest = rest
		way_n = 0
	else: way_n += 1
	if way_rest < 0.0 and way_n == 20: way_n = 21
	if way_n == 20:
		way_road = _road_to(goal)
		way_rest = -1.0                       # from now on only the time counts, until he has come to the next corner
	if way_n >= NO_WAY or way_all > 1500:
		_put_there(goal)
		return
	var to: Vector2 = way_road[0] - at
	var next = _box_top(at + to.normalized() * 6.0)
	if grounded and next != null and next > pos.z + 1.0 and way_n > 1: play_jump = true
	elif grounded:                          # he takes off so early that he comes over the step without a stop, as the one before him does (behind the maid he hung at every stair for a moment, user 2026-12-27)
		var pace := Vector2(pos.x - prev_pos.x, pos.y - prev_pos.y).length()
		var early := minf(3.0 + pace * 8.0, to.length() + 4.0)
		var soon = _box_top(at + to.normalized() * early)
		if pace > 0.4 and soon != null and soon > pos.z + 4.0 and soon <= pos.z + HOP_UP: play_jump = true
	way_dir = to.normalized() * _led_pace()

func _scene_clock() -> Array:              # what a scene counts by itself while nobody moves
	return ["show_t", "to_warp", "splash_t", "bird_t", "wake_t", "zak_step", "zak_n", "way_all"].map(func(k): return get(k)) + walkers.map(func(w): return w[1])

func _watch_scene() -> void:
	if not held or leaving != "" or talk_mode != "" or walk_left > 0:
		still_n = 0
		return
	var now := [pos.snappedf(0.01), snappedf(facing, 0.01), snappedf(yaw, 0.1)] + _scene_clock()
	for d in people + things: now.append_array([d.get("pos"), d.get("pc"), d.get("left"), d.get("hop"), d.get("rounds")])
	for d in _fighters(): now.append(d.pos)
	var h := now.hash()
	still_n = still_n + 1 if h == still_of else 0
	still_of = h
	if still_n >= NOTHING:
		print("led: the scene in %d stands still, he is free again" % number)
		still_n = 0
		_end_scene()

func _end_scene() -> void:
	held = false
	play = []
	walk_to = Vector2.INF
	walk_face = INF

func _led() -> bool: return held or super()

func _load_busy() -> bool:                 # a scene holds him where he stands
	return (held and walk_to == Vector2.INF and walk_left == 0 and play.is_empty()) or super()

func _note(jump: bool, slash: bool) -> void:
	super((jump and not held) or play_jump, slash and not held)
	play_jump = false

# ---- the shape of Pockets the fortune teller gives him (indoors castle.gd, outdoors route.gd): he keeps it until Friday breaks it upstairs at Madame Yard's; and outside the gates of the town (454).  The original (sub_2AF2 $002AF2) already takes it from him in the upper town (630, 638): not here, there it is one town without a door between (user 2026-12-25: 'man darf sie erst verlieren, wenn man oben enttarnt wird')
var sham: Node3D                          # the figure of Pockets he wears
var sham_ap: AnimationPlayer
func _shape_here() -> void:
	if journey.get("flags", {}).has("as_dog"):
		_look_like_dog()
		return
	if not journey.get("flags", {}).has("3.4"): return
	if number == 454: _real_again()
	else: _look_like_pockets()

func _look_like_pockets() -> void: _wear_sham("game/near/pockets/Pockets.glb")

# Helga makes a dog of him (480, CSA_0125) until she is beaten (802, CSA_0129).  g_LockPlayerActions = 7: he picks nothing up, has no sword, no menu; he walks, jumps, opens chests, treads on switches and speaks as ever.
# Out of that part of the island he cannot get: the door of the hut is shut until 39.7.
func _as_dog() -> bool: return sham != null and journey.get("flags", {}).has("as_dog")
func _look_like_dog() -> void:
	_wear_sham("game/near/massan_animals/Dog.glb")
	without_her = true
	if fly_mode != "": _call_friday()
func _into_dog() -> void:
	var f: String = preload("res://where.gd").assets().path_join("sounds/voice_5b.wav")      # SND_DogTransform
	if FileAccess.file_exists(f):
		var pl := AudioStreamPlayer.new()
		pl.stream = _wav(f)
		add_child(pl)
		pl.play()
	print("dog: Nigel is a dog")
	_set_flag("as_dog")
	_look_like_dog()
func _no_dog() -> void:
	print("dog: Nigel is himself again")
	if journey.has("flags"): journey.flags.erase("as_dog")
	if sham != null: sham.queue_free()
	sham = null
	sham_ap = null
	without_her = false
	hero.visible = true
func _open_menu() -> void: if not _as_dog(): super()
func _quick(item: String) -> void: if not _as_dog(): super(item)
func _friday_button() -> void: if not _as_dog(): super()

func _wear_sham(file: String) -> void:      # not `_wear`: that is his harness (place.gd)
	if sham != null: return
	sham = _model(preload("res://where.gd").assets(), {"file": file})
	if sham == null: return
	world.add_child(sham)
	sham_ap = _find_player(sham)
	for c in sham_ap.get_animation_list(): sham_ap.get_animation(c).loop_mode = Animation.LOOP_LINEAR
	sham_ap.play("Stand")

func _real_again() -> void:
	if journey.has("flags"): journey.flags.erase("3.4")
	if sham != null: sham.queue_free()
	sham = null
	sham_ap = null
	hero.visible = true

func _wear_shape() -> void:
	if sham == null: return
	hero.visible = false
	sham.visible = lying == "" and (not "safe" in self or int(get("safe")) <= 0 or int(get("safe")) > 999 or int(get("safe")) % 6 < 3 or not _as_dog())
	sham.transform = hero.transform
	var fast := Vector2(pos.x - prev_pos.x, pos.y - prev_pos.y).length()
	var want := "Walk" if fast > 0.2 else "Stand"
	if sham_ap.current_animation != want: sham_ap.play(want, 0.15)
	sham_ap.speed_scale = clampf(fast / 0.9, 0.8, 1.8) if want == "Walk" else 1.0
