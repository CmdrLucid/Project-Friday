# where.gd -- the one place that knows the folders of the remake (2026-12-25; before that 30 places built the paths themselves).
# On the Deck: everything as always, ~/.landstalker_remake and the repository.  In the exported program (players, Linux and Windows): beside the program; the starter (landstalker/firstrun.py) can set each folder.
# use: const Where := preload("res://where.gd"), then Where.assets() ...
extends RefCounted

static func _env(key: String) -> String:
	return OS.get_environment(key).replace("\\", "/")

static func exported() -> bool:             # the finished program, not the repository
	return OS.has_feature("template")

static func home() -> String:
	var h := _env("HOME")
	return h if h != "" else _env("USERPROFILE")

static func beside() -> String:             # the folder of the exported program
	return OS.get_executable_path().get_base_dir()

static func data() -> String:               # saves and cache: written
	var d := _env("LANDSTALKER_REMAKE_DATA")      # LANDSTALKER_REMAKE_DATA = folder for the saves and the cache of the remake (default ~/.landstalker_remake, in the exported program data/ beside it)
	if d != "": return d
	return beside().path_join("data") if exported() else home() + "/.landstalker_remake"

static func assets() -> String:             # models, rooms, music, sounds: only read
	var a := _env("LANDSTALKER_REMAKE_ASSETS")
	if a != "": return a
	return beside().path_join("assets") if exported() else home() + "/.landstalker_remake/assets"

static func _game(sub: String) -> String:   # a folder of the classic game
	return beside().path_join(sub) if exported() else ProjectSettings.globalize_path("res://").path_join("../../landstalker").path_join(sub).simplify_path()

static func lang() -> String:
	var l := _env("LANDSTALKER_REMAKE_LANG")      # LANDSTALKER_REMAKE_LANG = folder with en_tone.json and names.json (default landstalker/lang, in the exported program lang/ beside it)
	return l if l != "" else _game("lang")

static func mods() -> String:               # own songs
	var m := _env("LANDSTALKER_GODOT_MODS")
	return m if m != "" else _game("Mods")
