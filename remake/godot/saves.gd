# The four save slots of the remake (user 2026-12-23: 'genauso 4 Spielstaende'): ~/.landstalker_remake/save1.json .. save4.json, written by the Record Book of a church (shop.gd _save_game).
# Which one is played = meta "slot" of the root (set by slots.gd); a launcher that starts a place directly plays slot 1.  The one file of before (save.json) becomes slot 1 once.
const COUNT := 4

static func folder() -> String:
	var d := OS.get_environment("LANDSTALKER_GODOT_SAVES")      # test aid: another folder for the save files
	return d if d != "" else preload("res://where.gd").data()

static func path(slot: int) -> String:
	return "%s/save%d.json" % [folder(), slot]

static func adopt_old() -> void:
	var old := folder() + "/save.json"
	if FileAccess.file_exists(old) and not FileAccess.file_exists(path(1)):
		DirAccess.copy_absolute(old, path(1))
		DirAccess.rename_absolute(old, folder() + "/save_before_slots.json")

static func read(slot: int) -> Dictionary:
	if not FileAccess.file_exists(path(slot)):
		return {}
	var j = JSON.parse_string(FileAccess.get_file_as_string(path(slot)))
	return j if j is Dictionary else {}

static func current(tree: SceneTree) -> int:
	return clampi(int(tree.root.get_meta("slot", 1)), 1, COUNT)

static func file(tree: SceneTree) -> String:      # what the game that is played writes into: its slot, in an own world (worlds/world_save.gd) a file of its own, never a slot
	return str(tree.root.get_meta("own_save")) if tree.root.has_meta("own_save") else path(current(tree))

static func place_name(room: int) -> String:      # the town, as the classic file select names it
	for q in [[51, 130, "Mercator"], [601, 609, "Gumi"], [610, 629, "Ryuma"], [630, 710, "Mercator"], [711, 725, "Verla"], [726, 736, "Destel"], [737, 749, "Kazalt"], [750, 800, "Mir Tower"]]:      # by number: the church of Verla was called Massan (user 2027-01-01)
		if room >= q[0] and room <= q[1]: return q[2]
	return "Massan"

static func can_go_back() -> bool:            # started from the title screen of the classic game (remake/start_remake.sh)
	return OS.get_environment("LANDSTALKER_REMAKE_BACK") == "1"

static func leave(tree: SceneTree) -> void:   # code 10 = start_remake.sh opens the title screen again
	tree.quit(10 if can_go_back() else 0)
