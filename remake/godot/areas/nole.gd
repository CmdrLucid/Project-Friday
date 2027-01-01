extends "res://areas/klein.gd"
# KING NOLE'S CAVE THE SECOND TIME (145 147 150 152 154 158 160 164 166 and the lizards' caves 161 162; facts: remake/lib/areas/kazalt.md): from the Eye of Gola on (flag 42.6) the rooms of the opening have enemies and gates.
# Floor and walls are those of the first rooms (areas.gd LATE).
const HEAP_GREY := 144                 # a heap of bones as 143, the blue ghosts come out of it (158)

func _init() -> void:
	super()
	fighters.merge({28: "monsters/Lizard_Blue.glb", 31: "monsters/Knight_Gold.glb", 34: "monsters/Ghost_Blue.glb", 42: "monsters/Skeleton_Violet.glb", 46: "monsters/Mimic_Blue.glb", 56: "monsters/Mushroom_Black.glb", 59: "monsters/Giant_Black.glb",
		137: "monsters/Hood_Mage_Yellow.glb", 144: "monsters/Bone_Heap_Violet.glb"}, true)

# The rooms beside this one and behind its doors in the same version: they share one cave (cavern.py GROUPS), and a door must know the number that stands behind it.  155 and 156 have no second version, but late neighbours.
func _version_beside(n: int) -> int:
	if not _flag("42.6") and not Areas.LATE.has(number): return n
	for v in Areas.LATE: if int(Areas.LATE[v]) == n: return int(v)
	return n

func _read_room() -> void:
	super()
	if not data.has("decor"): data.decor = []
	_doors_late()

func _doors_late() -> void:
	for e in data.exits: e.to = _version_beside(int(e.to))

func _spawn_foes(base: String) -> void:      # once more: a start by hand sets the flags only after the room is read
	_doors_late()
	super(base)
	_lay_plates(base)

func _update_label() -> void:
	super()
	if label != null and label.text != "": label.text = label.text.replace("Hoehle", "Noles Hoehle")

# ---- warp plates of 171 and 172: laid down by the story (RoomGfxSwapFlags $004FEA): the one to the north gate of Mercator once Lara is free, those to the three guardians once each is beaten.
# Before 2027-01-01 nothing was to be seen there and the ways were open from the beginning.
const PLATES_LATER := {171: {637: "39.1"}, 172: {422: "56.2", 410: "56.0", 404: "56.5"}}
func _lay_plates(base: String) -> void:
	if not PLATES_LATER.has(number): return
	pads = pads.filter(func(p): return _flag(PLATES_LATER[number].get(int(p[1]), "")))
	for p in pads.duplicate(): pads.append([p[0] + Vector2(16, 0), p[1], p[2]])      # two by two cells
	for p in pads:
		var n := _model(base, {"file": "labyrinth_things/Pad_Nole.glb"})
		if n == null: continue
		world.add_child(n)
		n.position = _at(p[0].x, p[0].y, p[2])

func _warp(to: int) -> void:
	super(to)
	if to == 637:                            # up into the open
		to_dun = -1
		to_out = to
		leaving = "res://route.tscn"
