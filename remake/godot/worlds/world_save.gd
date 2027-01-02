extends RefCounted
# What is remembered of an own world that is played (2027-01-02, file select, "Worlds"): one file a world, worlds/saves/<name>.json: the journey (bag, golds, hearts, chests, flags ..) and journey "world_door": where he goes on, with the switches.
# Own worlds need no Record Book: it is written at every door (place.gd), every half minute outdoors (world_play.gd) and when the menu leads out (place.gd _quits).  The slots of the game are never touched: root meta "own_save" = this file,
# saves.gd file() gives it to everything that writes a save; "own_played" = played from the list, without the editor.  A test from the editor writes, if at all, into test.json.
const World := preload("res://worlds/world.gd")
static func folder() -> String: return World.folder().path_join("saves")
static func path(world: String, test := false) -> String: return folder().path_join("_test.json" if test else world.get_file().get_basename() + ".json")
static func read(world: String) -> Dictionary:
	if not FileAccess.file_exists(path(world)): return {}
	var j = JSON.parse_string(FileAccess.get_file_as_string(path(world)))
	return j if j is Dictionary else {}
static func keep(tree: SceneTree, journey: Dictionary) -> void:
	var f := str(tree.root.get_meta("own_save", ""))
	if f == "" or not journey.has("world_door"): return
	var j := journey.duplicate(true)
	for k in ["own_room", "from_own", "room", "out", "dun", "from", "which", "fall", "steps", "music", "piece", "feel"]: j.erase(k)
	DirAccess.make_dir_recursive_absolute(folder())
	var a := FileAccess.open(f + ".new", FileAccess.WRITE)
	if a == null: return
	a.store_string(JSON.stringify(j))
	var good := a.get_error() == OK
	a.close()
	if good: DirAccess.rename_absolute(f + ".new", f)      # never a broken one over a good one
static func forget(world: String) -> void: DirAccess.remove_absolute(path(world))
static func begin(tree: SceneTree, world: String, anew := false) -> bool:      # into this world, where he was or from its start
	var Play = load("res://worlds/world_play.gd")
	var w = World.read(world)
	if w == null: return false
	if anew: forget(world)
	var j := read(world)
	for k in ["own_room", "from_own", "room", "out", "dun", "from"]: j.erase(k)
	if j.has("world_door"):
		j.world_door.file = world          # the folder may lie elsewhere now
		j.world_door.erase("edit")
	if j.has("hearts"): j.hearts = maxf(float(j.hearts), (4 + int(j.get("life", 0))) / 2.0)      # he may have left with his last half heart
	Play.own = w
	Play.edit = false
	tree.root.set_meta("journey", j)
	tree.root.set_meta("own_played", true)
	tree.root.set_meta("file_word", 3)     # the file select stands on "Worlds" when he comes back
	tree.change_scene_to_file.call_deferred("res://worlds/world_play.tscn")
	return true
