extends "res://areas/labyrinth.gd"
# KING NOLE'S PALACE (115 .. 138) and the halls of the teleporter (170 in King Nole's cave, 173 in Kazalt); facts: remake/lib/areas/palace.md, kazalt.md; stone and gold: remake/lib/palacekit.py.
func _build_environment() -> void:
	super()
	for n in get_children():
		if n is WorldEnvironment:
			n.environment.background_color = Color(0.006, 0.005, 0.004)
			n.environment.ambient_light_color = Color(0.92, 0.80, 0.62)
			n.environment.ambient_light_energy = 0.62
			n.environment.fog_light_color = n.environment.background_color
		elif n is DirectionalLight3D:
			n.light_color = Color(1.0, 0.90, 0.70)
			n.light_energy = 1.0

func _update_label() -> void:
	super()
	if label != null and label.text != "": label.text = label.text.replace("Labyrinth", "Palast")
