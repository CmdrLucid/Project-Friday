extends "res://areas/palace.gd"
# KAZALT (737) and the grove before it (739): a town deep under the earth (facts: remake/lib/areas/kazalt.md; ground: remake/lib/areas/kazalt.py; houses: remake/lib/kazalt_rooms_data.py, room.gd).
func _music_piece() -> String: return _piece_of(int(data.get("music", 14)))

func _build_environment() -> void:       # not the light of the palace
	super()
	if Cavern.covers(number, _out_path(1).get_base_dir().get_base_dir()):
		for n in get_children():
			if n is WorldEnvironment:
				n.environment.ambient_light_color = Color(0.88, 0.86, 0.70)
				n.environment.ambient_light_energy = 0.75

func _update_label() -> void:
	super()
	if label != null and label.text != "": label.text = label.text.replace("Palast", "Kazalt")
