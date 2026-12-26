extends "res://outside.gd"
# Outdoors, area EAST: Helga's swamp (443 444 441), the back court of Mercator (639), the woods and the Greenmaze (460, 500 .. 573).  Story, scenes, special things of these rooms (notes: remake/lib/areas/ost.md).
# THINGS OUTDOORS WITH THE PROGRAMS OF THE ORIGINAL: what a room of this area holds beside enemies, chests, signs and trees (platforms, crates, balls, switches, statues, people) comes with its program from the
# player's ROM (tools/story_rooms.py, rooms with "story" in remake/rooms/land_<area>.json -> rooms/story.json) and is played by acts.gd.  Their pictures stand in the land for good (`stands`), so nothing appears out of nothing at a border.
const FORMS := {17: "massan_household/Vase", 19: "shrine_movers/Ball_Small", 20: "shrine_movers/Ball_Large", 21: "shrine_movers/Platform_Drip", 22: "shrine_movers/Crate_Iron", 73: "shrine_movers/Spike_Ball_Small", 74: "shrine_movers/Spike_Ball_Large",
	76: "shrine_movers/Platform_Wood", 84: "shrine_movers/Switch_Square", 85: "shrine_movers/Switch_Round", 89: "shrine_movers/Platform_Earth"}
const ROLLS := [19, 20, 74]                # their models turn about the middle
const FLOATS := [21, 76, 89, 90, 93]       # the zero of these models is where he stands
var stands := {}                           # [room, number of the thing] -> its picture in the land
var stood := {}                            # the same -> where a platform was when he left: it goes on from there

func _things_of(k: int) -> Array:
	return _story_of(k).get("things", []).filter(func(t): return FORMS.has(int(t.type)))

func _fill_part(k: int) -> void:
	super(k)
	var gone := {}
	for h in _story_of(k).get("hide", []): if _hidden_by(h): gone[int(h[0])] = true
	for t in _things_of(k):
		var n := _model(assets_base, {"file": FORMS[int(t.type)] + ".glb"})
		if n == null: continue
		var holder := Node3D.new()
		scape.parts[k].add_child(holder)
		holder.add_child(n)
		n.position.y = -float(t.tall) / 2.0 if int(t.type) == 74 else -BALL_R[int(t.type)] if int(t.type) in ROLLS else float(t.tall) if int(t.type) in FLOATS else 0.0
		if int(t.type) in [84, 85]:
			var on := _model(assets_base, {"file": FORMS[int(t.type)] + "_On.glb"})
			on.visible = false
			holder.add_child(on)
		var to: Vector3 = scape.shift(k)
		holder.position = _at(t.x + to.x, t.y + to.y, t.z + to.z + (float(t.tall) / 2.0 if int(t.type) in ROLLS else 0.0)) - scape.root.position
		holder.visible = not gone.has(int(t.i)) and not t.get("hidden", false)
		stands[[k, int(t.i)]] = holder

func _story_thing(_base: String, t: Dictionary) -> void:      # acts.gd _setup_story: no person
	if not FORMS.has(int(t.type)): return
	var p := Vector3(t.x, t.y, t.z)
	var ty := int(t.type)
	var d := {"kind": "thing", "i": int(t.i), "type": ty, "pos": p, "prev": p, "home": p, "start": p, "half": float(t.half), "tall": float(t.tall), "height": float(t.tall), "dir": int(t.dir), "face": 0.0, "speed": float(t.speed), "prog": t.prog, "pc": 0, "left": -1.0,
		"on": not t.get("hidden", false), "show": 0.0 if t.get("hidden", false) else 1.0, "gone": false, "foe": ty in [73, 74], "stats": t.get("stats", [0, 1, 0]), "grav": not t.get("fly", false) and ty in [17, 18, 19, 20, 22], "fall": 0, "act": "", "lift": ty in [17, 22], "door": false, "lock": "",
		"was_hidden": t.get("hidden", false), "pressed": false, "flash": 0, "talk": -1, "talking": false, "mode": "thing", "node": stands.get([number, int(t.i)]), "in_land": true}
	if d.node == null: d.erase("node")
	var was = stood.get([number, d.i])
	if was != null and ty in FLOATS and not t.prog.any(func(c): return c[0] in ["HideSprite", "WaitForCondition"]):
		d.pos = was[0]
		d.prev = d.pos
		d.dir = was[1]
		d.pc = was[2]
		d.left = was[3]
	if d.has("node") and d.node.get_child_count() > 1:
		d.node.get_child(0).visible = true
		d.node.get_child(1).visible = false
	things.append(d)
	slot[d.i] = d

func _move_on(to: int) -> void:
	if not carry.is_empty(): return
	for d in things:
		if d.get("in_land", false):
			stood[[number, d.i]] = [d.pos, d.dir, d.pc, d.left]
			d.erase("node")                    # its picture stays where it is
	super(to)

func _liftables() -> Array:
	return things.filter(func(d): return d.lift and d.on and d.has("node"))

func _lay_spot(p: Vector2, w: Dictionary) -> Variant:      # as in dungeon.gd
	var z := -99.0
	var r: float = w.half - 1.5
	for o in [Vector2(-r, -r), Vector2(r, -r), Vector2(-r, r), Vector2(r, r)]:
		var c = cells.get(Vector2i(floori((p.x + o.x) / 16.0), floori((p.y + o.y) / 16.0)))
		if c == null or c[1]: return null
		z = maxf(z, c[0])
	for o in things:
		if o != w and o.on and o.act == "" and absf(p.x - o.pos.x) < o.half + w.half - 1.0 and absf(p.y - o.pos.y) < o.half + w.half - 1.0 and o.pos.z < pos.z + 20.0: z = maxf(z, o.pos.z + o.tall)
	return z

func _process(dt: float) -> void:
	super(dt)
	var part := Engine.get_physics_interpolation_fraction()
	for d in things:
		if not d.get("in_land", false) or not d.has("node") or not is_instance_valid(d.node) or d.act == "held": continue
		var p: Vector3 = d.prev.lerp(d.pos, part)
		d.node.visible = d.show > 0.01 and (d.flash == 0 or d.flash % 4 < 2)
		if not d.node.visible: continue
		d.node.global_position = world.to_global(_at(p.x, p.y, p.z + (d.tall / 2.0 if d.type in ROLLS else 0.0)))
		if not d.type in ROLLS: d.node.rotation.y = d.face

# ---- the swamp (443 444): wading costs half a heart every second (HandleFloorSwamp, gamelogic4.asm: strength $0100 while he stands on it, as spikes) -----------------------------------------------
var mud := {}
func _add_people(base: String) -> void:
	mud = {}
	for c in data.get("mud", []): mud[Vector2i(int(c[0]), int(c[1]))] = true
	super(base)

func _update_npcs() -> void:
	super()
	if not mud.is_empty() and grounded and talk_mode == "" and pos.z < 1.0 and mud.has(Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))):
		_hurt({"pos": pos + Vector3(sin(facing), cos(facing), 0) * 4.0, "type": -16, "kind": "thing", "stats": [0, 1, 0]})

func _power(d: Dictionary) -> int:         # balls of spikes, the swamp: strength of the ROM's table, one = half a heart (as in dungeon.gd)
	return int(d.stats[1]) * 128 if d.kind == "thing" else super(d)

# ---- the heap of bones in the swamp (443, type 143): ghosts come out of it as long as it lies there (CheckRespawnGhost, ghostgen.asm); it does nothing itself -------------------------------
const HEAP := 143
const GHOST_TYPES := [32, 33, 34]
const GHOST_AGAIN := 70.0                  # passes until the next one comes out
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

func _move_other(d: Dictionary, to: Vector2) -> void:
	if d.type == HEAP:
		if d.act in ["Stand", "Walk", "Born"] or d.act == "Gone":
			if d.act != "Gone": d.act = "Stand"
			return
	elif d.type in GHOST_TYPES and d.act == "Gone":
		var heaps_: Array = foes.filter(func(o): return o.type == HEAP)
		if heaps_.any(func(o): return not _out(o)):
			if d.f >= GHOST_AGAIN and d.f < ORC_AGAIN: d.f = ORC_AGAIN
		elif not heaps_.is_empty(): return
	super(d, to)
