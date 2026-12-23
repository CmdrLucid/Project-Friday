extends CanvasLayer
# Start / Esc in the remake (user 2026-12-23: comes with the choice on the title screen; before, Start ended the program at once): the game stands still, three rows.
const Saves := preload("res://saves.gd")
const Look := preload("res://look.gd")
const ROWS := ["Continue", "File Select", ""]
var sel := 0
var held := 0
var view: View

class View extends Control:
	var sel := 0
	var rows: Array = []
	var t := 0.0
	func _process(dt: float) -> void:
		t += dt
		queue_redraw()
	func _draw() -> void:                 # the window, letters and arrow of the classic menus (look.gd)
		var size := get_viewport_rect().size
		var u := minf(size.x / 320.0, size.y / 224.0)
		var c := size / 2.0
		draw_rect(Rect2(Vector2.ZERO, size), Color(0, 0, 0, 0.45))
		Look.window(self, Rect2(c - Vector2(88, 38) * u, Vector2(176, 76) * u), u)
		for i in rows.size():
			var at := c + Vector2(-60.0, -14.0 + i * 20.0) * u
			Look.text(self, at, rows[i], u)
			if i == sel:
				Look.arrow(self, at + Vector2(-2.5, -4.5) * u, u, t)

func _ready() -> void:
	layer = 20
	process_mode = Node.PROCESS_MODE_ALWAYS
	view = View.new()
	view.set_anchors_preset(Control.PRESET_FULL_RECT)
	view.rows = [ROWS[0], ROWS[1], "Title" if Saves.can_go_back() else "Quit"]
	add_child(view)
	get_tree().paused = true

func _input(ev: InputEvent) -> void:
	var k := ""
	if ev is InputEventJoypadButton and ev.pressed:
		k = {JOY_BUTTON_DPAD_UP: "up", JOY_BUTTON_DPAD_DOWN: "down", JOY_BUTTON_A: "ok", JOY_BUTTON_X: "ok", JOY_BUTTON_B: "close", JOY_BUTTON_START: "close"}.get(ev.button_index, "")
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		k = {KEY_UP: "up", KEY_DOWN: "down", KEY_W: "up", KEY_S: "down", KEY_ENTER: "ok", KEY_SPACE: "ok", KEY_ESCAPE: "close"}.get(ev.keycode, "")
	elif ev is InputEventJoypadMotion and ev.axis == JOY_AXIS_LEFT_Y:
		var now := 1 if ev.axis_value > 0.6 else -1 if ev.axis_value < -0.6 else 0 if absf(ev.axis_value) < 0.35 else held
		if now != held and now != 0: k = "down" if now > 0 else "up"
		held = now
	get_viewport().set_input_as_handled()
	press(k)

func press(k: String) -> void:
	if k in ["up", "down", "ok"]:
		view.t = 0.0                     # the arrow shows at once
		Look.sound(get_tree(), "select" if k == "ok" else "move")
	match k:
		"up": sel = posmod(sel - 1, 3)
		"down": sel = posmod(sel + 1, 3)
		"close": _close()
		"ok":
			match sel:
				0: _close()
				1:
					get_tree().paused = false
					get_tree().change_scene_to_file.call_deferred("res://slots.tscn")
				2:
					get_tree().paused = false
					Saves.leave(get_tree())
	view.sel = sel
	view.queue_redraw()

func _close() -> void:
	get_tree().paused = false
	queue_free()
