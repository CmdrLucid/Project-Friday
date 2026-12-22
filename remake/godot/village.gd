extends "res://place.gd"
# Massan with its cave open. User 2026-12-22: the cave leads to the training ground for now (in the original it does not).
const CAVE := Rect2(48, 330, 13, 44)  # height map units: cells (3, 21) and (3, 22)

func _ready() -> void:
	_take_journey()
	super()
	if journey.has("from"):
		_arrive(Vector2(58, 352), Vector2(1, 0), 30)

func _pack() -> Dictionary:
	var j := super()
	j.from = "massan"
	j.merge({"hearts": journey.get("hearts", 4.0)})
	return j

func _physics_process(dt: float) -> void:
	super(dt)
	var inside := CAVE.has_point(Vector2(pos.x, pos.y)) and pos.z < 8.0
	if not inside and pos.x > 76.0:
		armed = true
	elif inside and armed and leaving == "":
		_leave("res://training.tscn", Vector2(-1, 0))
