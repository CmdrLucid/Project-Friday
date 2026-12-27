extends RefCounted
# Which scene shows a room of the inside maps (dun<N>.json), one per area (remake/lib/areas/__init__.py).  OPEN = the game leads there; a closed area is still being built: only the test aid LANDSTALKER_GODOT_AREAS=1 goes in.
const LIST := {
	"thieves": [[184, 226]],
	"kerker": [[34, 50], [72, 72], [76, 76], [79, 82], [64, 64], [84, 84], [90, 93], [104, 110], [640, 640], [646, 659]],
	"mir": [[750, 784]],
	"verla": [[462, 462], [466, 466], [722, 722]],
	"ost": [[645, 645], [574, 591]],
	"destel": [[522, 522], [546, 555]],
	"brunnen": [[270, 290]],
	"see": [[291, 354]],
	"mine": [[227, 269], [471, 471]],
	"tibor": [[510, 513], [533, 539], [808, 815], [479, 479], [785, 802]],
	"klein": [[532, 532], [803, 807]],
	"finale": [[111, 114], [421, 421]],
	"labyrinth": [[355, 420], [422, 423], [738, 738]],
	"palace": [[115, 138], [170, 170], [173, 173]],
	"kazalt": [[737, 737], [739, 739]],
	"nole": [[145, 145], [147, 147], [150, 150], [152, 152], [154, 156], [158, 158], [160, 162], [164, 164], [166, 166], [171, 172]],
}
const PARTS := {"kerker": {"crypt": [646, 659]}}      # a part of an area that may be opened by itself: OPEN takes the name of the area or of the part
const OUT := {}                       # outdoor rooms with a scene of their own (none since 2026-12-25)
const OPEN := ["thieves", "kerker", "mir", "ost", "verla", "destel", "brunnen", "see", "mine", "tibor", "klein", "nole", "labyrinth", "palace", "kazalt", "finale"]

const PLAYED := {83: [84, "32.5"], 78: [79, "32.5"], 63: [64, "32.5"]}     # rooms of the castle that become rooms with enemies: [number, flag]
static func played(rooms: String, n: int, flag: Callable) -> int:      # 0 = still the house
	return int(PLAYED[n][0]) if PLAYED.has(n) and flag.call(PLAYED[n][1]) and built(rooms, int(PLAYED[n][0])) else 0

static func area(n: int) -> String:
	for a in LIST:
		for r in LIST[a]:
			if n >= r[0] and n <= r[1]:
				return a
	return ""

static func folder(n: int) -> String: return {"ost": "ost_rooms", "brunnen": "brunnen_rooms", "see": "see_rooms", "mine": "mine_rooms", "tibor": "tibor_rooms", "klein": "klein_rooms", "labyrinth": "labyrinth_rooms", "palace": "palace_rooms", "finale": "finale_rooms", "kazalt": "kazalt_rooms"}.get(area(n), "dungeon_rooms")      # where the floor and the walls of a room lie (area ost: recipes/ost_rooms.py)

const LATE := {150: 149, 152: 151, 154: 153, 158: 157, 145: 144, 147: 146, 160: 159, 164: 163, 166: 165}      # King Nole's cave the second time: the same floor and walls
static func form(n: int) -> int: return LATE[n] if LATE.has(n) else 510 if n in [511, 512, 513, 534, 535, 536, 537, 538, 539] else n      # the ten trees of Tibor's sons stand on one and the same ground (area tibor): one model

static func scene(n: int) -> String:
	var a := area(n)
	return "res://dungeon.tscn" if a == "" else "res://areas/%s.tscn" % a

static func open(n: int) -> bool:
	var a := area(n)
	for p in PARTS.get(a, {}):
		if p in OPEN and n >= PARTS[a][p][0] and n <= PARTS[a][p][1]: return true
	return a == "" or a in OPEN or OS.get_environment("LANDSTALKER_GODOT_AREAS") != ""      # test aid: also into areas that are still being built

# for the houses (room.gd): is this inside room built, and which version of it does the story ask for (route.gd has the same for itself)
static func built(rooms: String, n: int) -> bool:
	return open(n) and FileAccess.file_exists(rooms.path_join("dun%d.json" % n)) and FileAccess.file_exists(rooms.path_join("../%s/Dun%d_Floor.glb" % [folder(n), form(n)]))

static func variant(rooms: String, n: int, flag: Callable) -> int:
	var d = JSON.parse_string(FileAccess.get_file_as_string(rooms.path_join("dun%d.json" % n)))
	var to := n
	for v in d.get("variants", []) if d is Dictionary else []:
		if flag.call(v[1]) and FileAccess.file_exists(rooms.path_join("dun%d.json" % int(v[0]))): to = int(v[0])
	return to

static func out_scene(n: int) -> String:   # which scene shows an outdoor room (out<N>.json)
	return OUT.get(n, "res://route.tscn")
