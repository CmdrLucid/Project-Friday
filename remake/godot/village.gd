extends "res://lock.gd"
# Massan with its cave open. User 2026-12-22: the cave leads to the training ground for now (in the original it does not).
const CAVE := Rect2(48, 330, 13, 44)  # height map units: cells (3, 21) and (3, 22)
# Houses that can be entered: room behind the door -> the door cell, where he comes out and the way out of the house (height map units / directions)
const HOUSES := {593: {"door": Rect2(158, 270, 17, 20), "at": Vector2(168, 280), "dir": Vector2(1, 0)}}

var to_room := 0

func _ready() -> void:
	_take_journey()
	super()
	for n in HOUSES:
		if journey.get("from", "") == "room%d" % n:
			_arrive(HOUSES[n].at, HOUSES[n].dir, 22)
			return
	if journey.has("from"):
		_arrive(Vector2(58, 352), Vector2(1, 0), 30)

func _pack() -> Dictionary:
	var j := super()
	j.from = "massan"
	if to_room != 0:
		j.room = to_room
	j.merge({"hearts": journey.get("hearts", 4.0)})
	return j

func _physics_process(dt: float) -> void:
	super(dt)
	var at := Vector2(pos.x, pos.y)
	var inside := CAVE.has_point(at) and pos.z < 8.0
	var house := 0
	for n in HOUSES:
		if HOUSES[n].door.has_point(at) and pos.z < 8.0:
			house = n
	if not inside and house == 0 and pos.x > 76.0:
		armed = true
	elif house != 0 and armed and leaving == "" and walk_left == 0:
		to_room = house
		_leave("res://room.tscn", -HOUSES[house].dir)
	elif inside and armed and leaving == "":
		_leave("res://training.tscn", Vector2(-1, 0))
