extends RefCounted
# OWN SONGS in the remake (user 2026-12-27: 'mit meinen eigenen Stuecken wie im Classic Mode unter Mods bei der Musik im Menue'): the same folder and the same files as the Mod Workshop of the classic game, so a choice made here
# holds there too and the other way round:  Mods/music/<any names>.mp3 .ogg .wav,  Mods/music/music.json {"pieces": {"1": {"file", "volume", "loop_start", "loop_end"}}},  Mods/switches.json {"music": true} = all own songs on / off.
# Used by massan.gd _song (places), castle.gd _piece (scenes) and menu.gd (page Mods).
const Where := preload("res://where.gd")
# what the remake plays, with the names of the workshop (landstalker/tools/modws/modws.c lk_ws_pieces)
const PIECES := [[19, "Overworld 1"], [18, "Overworld 2"], [1, "Town"], [36, "Happy Village"], [35, "Evil Village"], [20, "Empty Town"], [21, "Twinkle Village"], [33, "Church"], [3, "Cave"], [2, "Dungeon"], [10, "Crypt"], [37, "Palace 1"], [38, "Palace 2"], [39, "Map"], [43, "Labyrinth"], [42, "Kazalt"], [34, "Final Room"], [41, "Final Boss"], [29, "Tree Warp"], [44, "Piano"], [22, "Kayla"], [47, "Boss"], [31, "Duke Chase"], [14, "Harbour"], [45, "Final Cutscene"], [27, "Ending"], [40, "Friday Cutscene"]]
const TYPES := ["mp3", "ogg", "wav"]
const MOST := 64 << 20                  # bytes, as tools/musicmod.py

static func folder() -> String: return Where.mods().path_join("music")
static func _read(f: String) -> Dictionary:
	var d = JSON.parse_string(FileAccess.get_file_as_string(f)) if FileAccess.file_exists(f) else null
	return d if d is Dictionary else {}
static func _write(f: String, d: Dictionary) -> bool:      # beside it first: a full disk must not cost the old file
	DirAccess.make_dir_recursive_absolute(f.get_base_dir())
	var o := FileAccess.open(f + ".new", FileAccess.WRITE)
	if o == null: return false
	o.store_string(JSON.stringify(d, " ") + "\n")
	o.close()
	return DirAccess.rename_absolute(f + ".new", f) == OK

static func on() -> bool: return bool(_read(Where.mods().path_join("switches.json")).get("music", true))
static func switch(v: bool) -> bool:
	var f := Where.mods().path_join("switches.json")
	var d := _read(f)
	d["music"] = v
	return _write(f, d)

static func found() -> Array:            # the songs in the folder, by name
	var l: Array = []
	if DirAccess.dir_exists_absolute(folder()):
		for f in DirAccess.get_files_at(folder()):
			if f.get_extension().to_lower() in TYPES: l.append(f)
	l.sort_custom(func(a, b): return a.naturalnocasecmp_to(b) < 0)
	return l

static func _key(pieces: Dictionary, n: int) -> String:      # "19" or "0x13"
	for k in pieces:
		if (String(k).hex_to_int() if String(k).begins_with("0x") else int(k)) == n: return k
	return ""
static func chosen(n: int) -> Dictionary:      # the entry of a piece, {} = the original
	var p = _read(folder().path_join("music.json")).get("pieces", {})
	var e = p.get(_key(p, n), {}) if p is Dictionary else {}
	return e if e is Dictionary and String(e.get("file", "")) != "" else {}
static func choose(n: int, file: String, volume := -1) -> bool:      # "" = the original again
	var f := folder().path_join("music.json")
	var d := _read(f)
	if not d.get("pieces") is Dictionary: d["pieces"] = {}
	var k := _key(d.pieces, n)
	var old: Dictionary = d.pieces[k] if k != "" and d.pieces[k] is Dictionary else {}
	if k != "": d.pieces.erase(k)
	if file != "":
		var same: bool = old.get("file", "") == file      # its loop belongs to the song
		d.pieces[str(n)] = {"file": file, "volume": volume if volume >= 0 else int(old.get("volume", 100)), "loop_start": old.get("loop_start", 0.0) if same else 0.0, "loop_end": old.get("loop_end", 0.0) if same else 0.0}
	return _write(f, d)

static func own(n: int) -> Array:        # [stream, loudness] of the own song, [] = none, switched off or not to be read
	var e := chosen(n)
	if e.is_empty() or not on(): return []
	var s := load_song(String(e.file), float(e.get("loop_start", 0.0)), float(e.get("loop_end", 0.0)))
	if s: print("music: %d own song %s" % [n, e.file])
	return [s, loud(float(e.get("volume", 100)))] if s else []
static func loud(volume: float) -> float: return linear_to_db(clampf(volume, 1.0, 200.0) / 100.0) - 6.0
static func load_song(file: String, from := 0.0, to := 0.0) -> AudioStream:
	var f := folder().path_join(file)
	if file != file.get_file() or not file.get_extension().to_lower() in TYPES or not FileAccess.file_exists(f): return null      # only plain names inside the folder
	var o := FileAccess.open(f, FileAccess.READ)
	if o == null or o.get_length() > MOST: return null
	o.close()
	match file.get_extension().to_lower():
		"wav":
			var w := AudioStreamWAV.load_from_file(f)
			if w:
				w.loop_mode = AudioStreamWAV.LOOP_FORWARD
				w.loop_begin = int(from * w.mix_rate)
				w.loop_end = int((to if to > from else w.get_length()) * w.mix_rate)
			return w
		"mp3": return _again(AudioStreamMP3.load_from_file(f), from)
	return _again(AudioStreamOggVorbis.load_from_file(f), from)
static func _again(s: AudioStream, from: float) -> AudioStream:      # MP3 and OGG: the end of a loop is the end of the file
	if s:
		s.set("loop", true)
		s.set("loop_offset", from)
	return s

static func is_once(base: String, n: int) -> bool:      # a piece that has an end (jingles, the piano, the names at the end)
	var e = _read(base.path_join("music/music.json")).get(str(n))
	return e is Dictionary and e.get("once", false)
static func original(base: String, n: int) -> Array:      # recorded from the player's game (tools/game_music.py)
	var d := base.path_join("music")
	var e = _read(d.path_join("music.json")).get(str(n))
	if not e is Dictionary or not FileAccess.file_exists(d.path_join(e.file)): return []
	var w := AudioStreamWAV.load_from_file(d.path_join(e.file))
	if w == null: return []
	w.loop_mode = AudioStreamWAV.LOOP_DISABLED if e.get("once", false) else AudioStreamWAV.LOOP_FORWARD      # the piece at the piano has an end
	w.loop_begin = int(e.loop_begin)
	w.loop_end = int(e.loop_end)
	print("music: %d original" % n)
	return [w, -7.0]
