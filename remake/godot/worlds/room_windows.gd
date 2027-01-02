extends "res://worlds/world_windows.gd"
# The windows of the editor of an own room (room_editor.gd): the windows of a figure and of a chest as in a world; its own menu (name of the room, test, back to the world).
func rows() -> Array:
	if what == "menu": return [["Go on building", null, ""], ["Test here", null, "Nigel stands at the cursor. A click of the left stick leads back here"],
		["Name", e.w.name + ("_" if typing else ""), "A, then write on a keyboard (Steam button + X shows one), Enter ends"], ["Save", null, "The room is kept in the file of its world"], ["Back to the world", null, "The room is kept in the world, the world is saved"]]
	return super()
func _can_clear() -> bool: return e.dungeon()      # "all enemies are beaten" is only of use where there are some
func _goal_text() -> String:
	var to := int(being.get("to", -2))
	if to == -1: return "Outside, the world"
	var r = e.g._the_world().room_of(to) if to >= 0 else null
	return "My room: " + str(r.name) if r != null else "Shut"
func _goals() -> Array: return [-1] + e.g._the_world().rooms.filter(func(r): return int(r.id) != int(e.g.room.id)).map(func(r): return int(r.id)) + [-2]
func _being_rows() -> Array:
	if _is() != "door": return super()
	return [["Leads to", _goal_text(), "Out into the world or into another of your rooms (menu of the world, Rooms).", "goal"],
		["Opens while", _sw_text() if int(being.get("to", -2)) != -2 else "-", "What it waits for. A: the name of the switch", "switch"], ["Done", null, "", "done"]]
func move(d: Vector2) -> void:
	if what == "being" and _is() == "door" and d.x != 0 and not typing:
		if _kind() == "switch" and int(being.get("to", -2)) == -2: return
		if _kind() == "goal":
			_change()
			var l := _goals()
			being.to = l[posmod(maxi(0, l.find(int(being.get("to", -2)))) + int(d.x), l.size())]
			_changed()
			Look.sound(e.get_tree(), "move")
			return
	super(d)
func title() -> String: return "Room editor" if what == "menu" else super()
func _take() -> void:
	if what != "menu": return super()
	Look.sound(e.get_tree(), "select")
	match row:
		0: shut()
		1:
			shut()
			e.test()
		2:
			if typing: _named()
			else: typing = true
		3:
			shut()
			e.tell("Saved" if e.save() else "Could not be saved, is the disk full?")
		4:
			shut()
			e.g.back_to_world()
