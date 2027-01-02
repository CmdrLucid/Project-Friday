extends "res://worlds/world_windows.gd"
# The windows of the editor of an own room (room_editor.gd): the windows of a figure and of a chest as in a world; its own menu (name of the room, test, back to the world).
func rows() -> Array:
	if what == "menu": return [["Go on building", null, ""], ["Test here", null, "Nigel stands at the cursor. A click of the left stick leads back here"],
		["Name", e.w.name + ("_" if typing else ""), "A, then write on a keyboard (Steam button + X shows one), Enter ends"], ["Back to the world", null, "The room is kept in the world, the world is saved"]]
	return super()
func title() -> String: return "Room editor" if what == "menu" else super()
func _take() -> void:
	if what != "menu": return super()
	Look.sound(e.get_tree(), "select")
	match row:
		0: shut()
		1:
			shut()
			e.test()
		2: typing = not typing
		3:
			shut()
			e.g.back_to_world()
