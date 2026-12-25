extends RefCounted
# Which controller counts (2026-12-25; user: docked Deck, desktop mode, an outer controller did nothing): number 0 is always the Deck's own controls there, Steam adds the outer one as number 1 or 2, often twice (the device itself and
# Steam's copy of it).  So: the one that is being used counts, the others are not heard while it is; a press that arrives from two copies counts once.
static var used := 0

static func _busy(d: int) -> bool:
	for b in 15:
		if Input.is_joy_button_pressed(d, b): return true
	for a in 6:
		if absf(Input.get_joy_axis(d, a)) > 0.35: return true
	return false

static func now() -> int:
	if _busy(used): return used
	for d in 8:
		if d != used and _busy(d):
			used = d
			break
	return used

static func pressed(b: int) -> bool: return Input.is_joy_button_pressed(now(), b)
static func axis(a: int) -> float: return Input.get_joy_axis(now(), a)
static func mine(ev: InputEvent) -> bool:      # true for everything that is not a controller
	return not (ev is InputEventJoypadButton or ev is InputEventJoypadMotion) or ev.device == now()
