extends "res://areas/mine.gd"
# THE SMALL GAPS OF THE EARLY GAME (area "klein"; facts, flags and state: remake/lib/areas/klein.md, rooms: remake/lib/areas/klein.py):
# 803 .. 807 the cave behind Massan with the Fireproof Boots, 532 the tunnel to the Greenmaze, 663 .. 666 the Casino Arthurlier below the well of Mercator.
func _init() -> void:
	super()
	LIES_MORE[197] = ["fireproof_boots", "brunnen_things/Fireproof_Boots.glb", "Found the Fireproof Boots. Put on, they carry Nigel over lava unharmed.", 1.0]      # 192 + item 5
	fighters[28] = "monsters/Lizard_Blue.glb"

func _update_label() -> void:
	super()
	if label != null and label.text != "": label.text = label.text.replace("Mine", "Hoehle")

func _condition(n: int, d: Dictionary) -> bool:
	if n == 91: return grounded and number == 532 and Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0)) == Vector2i(43, 14)      # TA_5B: at the edge, the vine rolls down
	return super(n, d)

func _tile_swap(n: int, d: Dictionary) -> void:
	if number != 532: return super(n, d)
	_play("drop")
	_hang_vines()

# ---- ladders that lead into the room above or below (803 804 805: RoomClimbDestination / RoomFallDestination) ----------------------------------------------------
var rail_to := ""
func _made(l: Dictionary) -> Array: return [minf(float(l.top), 240.0) - float(l.top) + 16.0, 2.2, 6.8, -1.0]      # recipes/areas/klein.py
func _climbing(d: Vector2, jump: bool) -> bool:
	if leaving != "" and not rail.is_empty(): return _climb_away()
	if not rail.is_empty() and climb_way == "climb" and not number in [663]:
		var push := d.dot(Vector2(rail.dir[0], rail.dir[1]))
		if int(rail.get("up", -1)) >= 803 and pos.z > float(rail.top) - 64.0 and push > 0.3: return _climb_to(int(rail.up), "up")
		if int(rail.get("down", -1)) >= 803 and pos.z < float(rail.low) + 45.0 and push < -0.3: return _climb_to(int(rail.down), "down")
	return super(d, jump)

func _climb_to(n: int, way: String) -> bool:
	rail_to = way
	to_dun = n
	_leave(Areas.scene(n), Vector2.ZERO)
	walk_left = 0
	return true

func _pack() -> Dictionary:
	var j := super()
	j.erase("rail")
	if rail_to != "": j.rail = rail_to
	return j

func _arrive_here() -> void:
	var from := int(str(journey.get("from", "")).trim_prefix("dun"))
	if journey.has("rail"):
		for l in ladders:
			if int(l.down if journey.rail == "up" else l.up) != from: continue
			var s := _ladder_spot(l, STAND)
			_arrive(s, Vector2(l.dir[0], l.dir[1]), 0)
			pos.z = float(l.low) + 50.0 if journey.rail == "up" else float(l.top) - 72.0
			prev_pos = pos
			_grip(l, "climb")
			hangs_at = pos.z
			return
	super()
	if journey.has("fall"): hangs_at = pos.z

# route.gd _ready sets everybody on the floor once the room stands; here he goes on falling (804 -> 803: only who steers south in the air reaches the ledge with the way to the switch) or hangs on the ladder
var hangs_at := INF
func _shape_here() -> void:
	super()
	if hangs_at == INF: return
	pos.z = hangs_at
	hangs_at = INF
	if rail.is_empty(): grounded = false
	prev_pos = pos
	cam_z = pos.z
	_place_hero()
	target = _hero_point()
	_update_camera()
