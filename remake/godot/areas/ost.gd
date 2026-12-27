extends "res://areas/mir.gd"
# THE CAVES OF THE WOODS (area "ost": remake/lib/areas/ost.py, facts and state: ost.md): 645 the tunnel from the fountain of Mercator to the wood, 574 .. 591 the tunnels under the Greenmaze.
# Warp plates as in Mir's tower (its script does them).  Here: the holes of the maze end in 575 576 580 584 and a vine leads up again (RoomClimbDestination $00A35A), rolled up vines that fall down once he stands at
# their edge (580 581 589 590, flags 33.1 .. 33.4, TileSwap 1), the statue of the goddess and the golem that steps aside (576: switch, flag 14.2).
const VINE := "ost_things/Vine.glb"
func _init() -> void:
	super()
	key_door = "shrine_movers/Door_Shrine.glb"
	PEOPLE.merge({119: ["game/near/monsters/Golem_Green.glb", 36]}, true)

func _music_piece() -> String: return _piece_of(int(data.get("music", 1)))

func _build_environment() -> void:
	super()
	for n in get_children():
		if n is WorldEnvironment:
			n.environment.background_color = Color(0.010, 0.014, 0.006)
			n.environment.fog_light_color = n.environment.background_color
			n.environment.ambient_light_color = Color(0.86, 0.92, 0.70)
			n.environment.ambient_light_energy = 0.50
		elif n is DirectionalLight3D: n.light_color = Color(1.0, 0.95, 0.80)

func _build_training() -> Array:
	var items := super()
	_hang_vines()
	return items

var rolls := {}
func _hang_vines() -> void:
	ladders = ladders.filter(func(l): return not l.has("flag"))
	for l in data.get("ladders", []):
		if not l.has("flag"): continue
		if _flag(l.flag):
			ladders.append(l)
			if l.has("hung"): continue
			l.hung = true
			var z: float = l.low
			while z < l.top - 1.0:              # pieces of 64
				var n := _model(assets_base, {"file": VINE})
				if n == null: break
				world.add_child(n)
				n.position = _at(l.x - l.dir[0] * 1.5, l.y - l.dir[1] * 1.5, z)
				n.rotation.y = PI / 2 if l.dir[0] != 0 else 0.0
				n.scale.y = minf(64.0, l.top - z) / 64.0
				z += 64.0
			if rolls.has(l.flag): rolls[l.flag].visible = false
		elif not rolls.has(l.flag):
			var n := _model(assets_base, {"file": "ost_things/Vine_Roll.glb"})
			if n == null: continue
			world.add_child(n)
			n.position = _at(l.x + l.dir[0] * 8.0, l.y + l.dir[1] * 8.0, l.top)
			rolls[l.flag] = n

func _condition(n: int, d: Dictionary) -> bool:
	var c := Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))
	match n:
		92: return grounded and c == Vector2i(5, 33)
		93: return grounded and c == Vector2i(12, 10)
	return super(n, d)

func _tile_swap(n: int, d: Dictionary) -> void:
	if not number in [580, 581, 589, 590]:
		super(n, d)
		return
	_play("drop")
	_hang_vines()

# ---- up the vine into the open, down through the hole ----
var climbs_out := false
func _made(_l: Dictionary) -> Array: return IRON
func _climbing(d: Vector2, jump: bool) -> bool:
	if leaving != "" and not rail.is_empty(): return _climb_away()
	var r := super(d, jump)
	if r and climb_way == "climb" and not rail.is_empty() and leaving == "" and int(rail.get("up", -1)) >= 0 and pos.z > rail.top - 60.0 and d.dot(Vector2(rail.dir[0], rail.dir[1])) > 0.3:
		climbs_out = true
		to_out = int(rail.up)
		_leave("res://route.tscn", Vector2.ZERO)
		walk_left = 0
	return r

func _exits() -> void:
	if rail.is_empty(): super()

func _pack() -> Dictionary:
	var j := super()
	j.erase("vine")
	if climbs_out: j.vine = true
	return j
