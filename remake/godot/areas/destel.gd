extends "res://dungeon.gd"
# The caves of the lake and of the mountains (522, 546 .. 555; facts and flags: remake/lib/areas/destel.md, rooms: remake/lib/areas/destel.py).
# 522: a Statue of Gaia shakes the cave, the lava outside before the Lake Shrine becomes a bridge (flag 39.2, ItemUseGaiaStatue $008734).  Lava takes five hearts and throws him back (HandleLava), the place before the goddess heals (HandleGoddessStatue).
const LAVA := 0x29
const GODDESS := 0x2E
var safe_at := Vector3.INF            # the last firm ground
var blessed := false

func _init() -> void:
	fighters[27] = "monsters/Lizard_Red.glb"
	fighters[56] = "monsters/Mushroom_Black.glb"

func _read_room() -> void:
	super()
	ladders = []
	if number == 549:
		ladders = [{"x": 264.0, "y": 337.2, "dir": [0, -1], "low": 0.0, "top": 96.0, "tip": 107.0}]
		data.props.append(["destel_things/Ladder_96.glb", 264, 337.2, 0, 0])
	for k in floor_kind:
		if floor_kind[k] == LAVA and cells.has(k) and not cells[k][1]: cells[k] = [cells[k][0] - 5.0, false]

func _spawn_foes(base: String) -> void:   # 553: the Moon Stone lies there without a chest
	super(base)
	if number != 553: return
	var d := {"pos": Vector3(168, 312, _cell_top(168, 312)), "half": 5.0}
	var box := Chest.new()
	world.add_child(box)
	var n := _model(base, {"file": ITEMS.moon_stone.file})
	box.setup_bare(n if n else Node3D.new(), "moon_stone", journey.get("chests", {}).get("lying/553", "") == "empty")
	box.position = _at(d.pos.x, d.pos.y, d.pos.z)
	chests.append({"at": d, "box": box, "key": "lying/553", "gold": 0})
	texts["found_moon_stone"] = {"t": ITEMS.moon_stone.text}

func _remember(c: Dictionary, how: String) -> void:
	super(c, how)
	if str(c.key) == "lying/553" and how == "empty" and journey.get("ring", "") == "": journey.ring = "moon_stone"

func _physics_process(dt: float) -> void:
	super(dt)
	if leaving != "" or walk_left > 0 or talk_mode != "" or held: return
	var kind: int = floor_kind.get(Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0)), 0)
	if not grounded: return
	if kind == LAVA and pos.z < 1.0:
		if _lava_proof(): return
		_hurt({"pos": pos, "type": -16, "kind": "thing", "stats": [0, 5, 0]})
		if safe_at != Vector3.INF:
			pos = safe_at
			prev_pos = pos
			cam_z = pos.z
		return
	safe_at = pos
	if kind != GODDESS: blessed = false
	elif not blessed:
		blessed = true
		var v := _hud_values()
		if v[0] < v[1]:
			_set_life(v[1])
			_play("heal")
			print("destel: healed by the goddess")

func _gaia() -> bool:
	if number != 522 or _flag("39.2"): return super()
	_set_flag("39.2")
	_play("rumble")
	shake = 0.09
	shake_t = 0.0
	return true
