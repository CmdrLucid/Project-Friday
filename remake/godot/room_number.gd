extends Label
# The number of the room in big figures over the line of text on Select / H (user 2027-01-02: "Raumnummern bei Select bitte groesser anzeigen, ich seh's nicht, wenn ich das Steam Deck am Fernseher gedockt habe").
# A child of that line (main.gd _build_ui): shown and hidden with it.
var of: Node                            # the scene: `number` (dungeons, outdoors), `room_id` (houses)
func _init(scene: Node) -> void:
	of = scene
	add_theme_font_size_override("font_size", 84)
	add_theme_color_override("font_color", Color(1.0, 0.93, 0.70))
	add_theme_color_override("font_outline_color", Color(0.05, 0.03, 0.10))
	add_theme_constant_override("outline_size", 18)
	grow_vertical = Control.GROW_DIRECTION_BEGIN
	offset_top = 2.0
	offset_bottom = 2.0

func _process(_dt: float) -> void:
	var t := ""
	for k in ["number", "room_id"]:
		var v = of.get(k)
		if v != null and (v is int or v is float) and int(v) > 0: t = "Raum %d" % int(v)
	var line := get_parent() as Label
	if line != null and line.text == "": t = ""
	if text != t: text = t
