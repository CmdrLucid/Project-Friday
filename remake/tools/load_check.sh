#!/bin/bash
# load_check.sh [GODOT FOLDER] : loads every script and scene of the remake once (10 s).  Run it before every push that touches remake/godot: a new function name in massan.gd or dungeon.gd can clash with one in areas/
# (2026-12-28: _cell; Mercator and other outdoor areas did not load for hours, no dungeon test noticed).  Exit 1 = something does not load.
cd "${1:-$(dirname "$0")/../godot}" || exit 1
T=$(mktemp -d); cat > "$T/all.gd" <<'G'
extends SceneTree
func _init():
	var bad := 0
	var n := 0
	for d in ["res://", "res://areas/", "res://worlds/"]:
		for f in DirAccess.get_files_at(d):
			if not f.ends_with(".gd") and not f.ends_with(".tscn"): continue
			n += 1
			var r = load(d + f)
			if r == null or r is GDScript and not r.can_instantiate():
				bad += 1
				print("LOAD FAIL ", d + f)
	print("loaded %d files, %d bad" % [n, bad])
	quit()
G
O=$(timeout 180 "${LANDSTALKER_GODOT:-$HOME/.local/bin/godot}" --headless --path . --script "$T/all.gd" 2>&1); rm -rf "$T"
echo "$O" | grep -E 'LOAD FAIL|loaded [0-9]|Parse Error' | sort -u; echo "$O" | grep -qE 'loaded [0-9]+ files, 0 bad'
