extends "res://areas/nole.gd"
# KING NOLE'S LABYRINTH (355 .. 423; facts, flags and state: remake/lib/areas/labyrinth.md, rooms: remake/lib/areas/labyrinth.py, stone: remake/lib/labyrinthkit.py).
func _init() -> void:
	super()
	fighters.merge({6: "orc", 25: "monsters/Ninja_Violet.glb", 37: "monsters/Mummy_Red.glb", 43: "monsters/Skeleton_Green.glb", 130: "slime", 131: "slime", 151: "monsters/Spectre_Purple.glb"}, true)

func _version_beside(n: int) -> int: return n

func _update_label() -> void:
	super()
	if label != null and label.text != "": label.text = label.text.replace("Noles Hoehle", "Labyrinth")
