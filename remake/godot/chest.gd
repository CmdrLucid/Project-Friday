extends Node3D
# A treasure chest (recipes/massan_household.py: box and lid are two models, the lid turns about the back edge).
# User 2026-12-22: X in front of it opens it, what it holds lies in it and is picked up with X again. Contents as in the original (ChestContents $09EABE).
const HINGE := Vector3(0, 11, -6)     # model space: back edge of the box
const WIDE := 74.0                    # degrees: further, and the lid would go into the wall behind
const OPEN_LONG := 34.0               # passes
const RISE := 44.0
const GONE := 14.0

var state := "closed"                 # closed, opening, open (something in it), rising, shown, going, empty
var item := ""
var f := 0.0
var lid: Node3D
var thing: Node3D
var glow: OmniLight3D
var to := Vector3.ZERO                # place over Nigel's head, in the space of the parent
var home := Transform3D.IDENTITY
var small := 0.52                     # size of the thing inside its chest
var big := 0.72                       # and over his head
var bare := false                     # no chest: the thing lies there by itself (the Idol Stone in Gumi, room 605)

func setup(box: Node3D, top: Node3D, inside: Node3D, what: String, taken: bool, opened: bool) -> void:
	item = what
	add_child(box)
	lid = Node3D.new()
	lid.position = HINGE
	add_child(lid)
	lid.add_child(top)
	top.position = -HINGE
	glow = OmniLight3D.new()
	glow.light_color = Color(1.0, 0.80, 0.42)
	glow.light_energy = 0.0
	glow.omni_range = 2.4
	glow.position = Vector3(0, 12, 1)
	add_child(glow)
	thing = inside
	add_child(thing)
	thing.position = Vector3(0, 1.4, 0)
	thing.scale = Vector3.ONE * 0.52
	home = thing.transform
	state = "empty" if taken else "open" if opened else "closed"
	thing.visible = state == "open"
	_lid(1.0 if state != "closed" else 0.0)

func setup_empty() -> void:                # emptied by somebody else: stands open
	state = "empty"
	thing.visible = false
	_lid(1.0)

func setup_bare(what_node: Node3D, what: String, taken: bool) -> void:
	item = what
	bare = true
	small = 1.0
	big = 0.85
	thing = what_node
	add_child(thing)
	home = thing.transform
	state = "empty" if taken else "open"
	thing.visible = not taken
	glow = OmniLight3D.new()
	glow.light_energy = 0.0
	add_child(glow)

func _lid(k: float) -> void:
	lid.rotation_degrees.x = -WIDE * k
	glow.light_energy = 0.0 if state == "empty" else 0.8 * k

func open() -> void:
	state = "opening"
	f = 0.0
	thing.visible = true

func take(over_head: Vector3) -> void:     # in the space of the parent
	state = "rising"
	f = 0.0
	to = transform.affine_inverse() * over_head
	home = thing.transform

func done() -> void:
	state = "going"
	f = 0.0

func step() -> void:                  # once per logic pass
	f += 1.0
	match state:
		"opening":
			var t := minf(f / OPEN_LONG, 1.0)
			_lid(1.0 - pow(1.0 - t, 3.0) * cos(t * 7.0) if t < 1.0 else 1.0)      # swings up, a little bounce at the end
			if t >= 1.0:
				state = "open"
		"rising":
			var t := smoothstep(0.0, 1.0, minf(f / RISE, 1.0))
			var way := home.origin.lerp(to, t)
			way.y = lerpf(home.origin.y, to.y, 1.0 - pow(1.0 - minf(f / RISE, 1.0), 2.4))      # first up, out of the box, then over to him
			thing.position = way
			thing.scale = Vector3.ONE * lerpf(small, big, t)
			thing.rotation.y = t * TAU
			glow.light_energy = 0.0 if bare else 0.8 * (1.0 - t)
			if f >= RISE:
				state = "shown"
		"shown":
			thing.rotation.y += 0.022
			thing.position.y = to.y + 0.7 * sin(f * 0.05)
		"going":
			var t := minf(f / GONE, 1.0)
			thing.scale = Vector3.ONE * big * (1.0 - t * t) + Vector3.ONE * 0.001
			thing.position.y = to.y - 13.0 * t * t
			if t >= 1.0:
				thing.visible = false
				state = "empty"
