extends RefCounted
# Which scene shows a room of the inside maps (dun<N>.json), one per area (remake/lib/areas/__init__.py).  OPEN = the game leads there; a closed area is still being built: only the test aid LANDSTALKER_GODOT_AREAS=1 goes in.
const LIST := {
	"thieves": [[184, 226]],
	"kerker": [[34, 37], [93, 93], [104, 110], [640, 640], [646, 659]],
	"mir": [[750, 784]],
}
const OUT := {183: "res://areas/thieves_out.tscn"}      # outdoor rooms with a scene of their own
const OPEN := []

static func area(n: int) -> String:
	for a in LIST:
		for r in LIST[a]:
			if n >= r[0] and n <= r[1]:
				return a
	return ""

static func scene(n: int) -> String:
	var a := area(n)
	return "res://dungeon.tscn" if a == "" else "res://areas/%s.tscn" % a

static func open(n: int) -> bool:
	var a := area(n)
	return a == "" or a in OPEN or OS.get_environment("LANDSTALKER_GODOT_AREAS") != ""      # test aid: also into areas that are still being built

static func out_scene(n: int) -> String:   # which scene shows an outdoor room (out<N>.json)
	return OUT.get(n, "res://route.tscn")
