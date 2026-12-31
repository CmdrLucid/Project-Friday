extends SceneTree
# From the repository root, run Godot with --headless --path remake/godot
# --script ../tools/check_foes.gd. No rooms, models or save data required.
const Minds := preload("res://minds.gd")
class Dust:
	func tick() -> void: pass

var arena
var failures := 0

func check(ok: bool, label: String) -> void:
	if not ok:
		failures += 1
		printerr("FAIL ", label)

func foe(t: int) -> Dictionary:
	return {"cloud":Dust.new(), "height":30.0, "rel":0.0, "type":t, "kind":"foe", "act":"Stand", "floor":0.0, "pos":Vector3.ZERO, "face":0.0,
		"dir":Vector2.ZERO, "chase":true, "f":0.0, "wait":0, "walk_f":0.0, "look":arena.OTHER[t],
		"long":{"Attack":90, "Lunge":45, "Block":23, "Spore":70}, "push":Vector2.ZERO}

func hold(d: Dictionary, to: Vector2, period: int, damage: int) -> void:
	arena.health = 10000
	var act: String = d.act
	for tick in range(1, period * 2 + 2):
		d.f = float(tick)
		Minds.move(arena, d, to)
		if d.act != act or arena.health != 10000 - damage * (1 + (tick - 1) / period):
			check(false, "%s type %d pass %d" % [act, d.type, tick])
			return
	Minds.move(arena, d, Vector2(10, 15))
	check(d.act == "Stand", "release on sidestep")
	arena.npcs.clear()

func mummies() -> void:
	for t in [35, 36, 37]:
		var d := foe(t)
		var count := 0
		for i in 4000:
			arena._begin(d, Vector2(0, 20))
			if d.act == "Grab": count += 1
		print("mummy ", t, " grabs ", count, "/4000")
		check(absf(count / 4000.0 - (t - 34) * 0.2) < 0.03, "grab choice")
		check(not arena._begin(d, Vector2(9, 20)), "outside side")
		check(not arena._begin(d, Vector2(0, 25)), "outside front")
		for i in 4:
			d.face = i * PI / 2.0
			check(arena._begin(d, Vector2(8, 24).rotated(-d.face).round()), "inclusive edge")
		d.face = 0.0
		arena.pos.z = 16
		check(arena._begin(d, Vector2(8, 24)), "one step up")
		arena.pos.z = -1
		check(not arena._begin(d, Vector2(0, 20)), "below mummy")
		arena.pos.z = 0
		arena._act(d, "Grab")
		hold(d, Vector2(9, 21), 41, 64)
		arena.only_move = "Unwind"
		check(arena._begin(d, Vector2(0, 46)) == (t != 37), "bandages")
		arena.only_move = ""
		arena._act(d, "Attack")
		check(d.window == Vector2i(15, 30), "ordinary attack window")
		for n in range(1, 10):
			d.f = n
			arena._move_other(d, Vector2(25, 0))
		check(d.face == 0.0, "strike stays aimed")
	var red := foe(37)
	arena._begin(red, Vector2(0, 20))
	var charging := false
	for i in 2000:
		if arena._begin(red, Vector2(0, 68)) and red.act == "Pause" and red["with"] == "rush":
			charging = true
			break
	check(charging, "red can wait before rushing")
	red.f = 32
	Minds.move(arena, red, Vector2(0, 68))
	check(red.act == "Rush", "red charges after pause")

func mimics() -> void:
	for t in [44, 45, 46]:
		var bites := 0
		var distance: int = 26 if t == 44 else 40
		arena.pos = Vector3(0, distance, 0)
		arena.health = 10000
		for i in 1000:
			var d := foe(t)
			arena.only_move = "Pounce"
			if not arena._begin(d, Vector2(0, distance)):
				check(false, "pounce starts")
				break
			for n in range(1, 42):
				d.f = n
				Minds.move(arena, d, Vector2(0, distance - d.pos.y))
				if d.act != "Pounce": break
			if d.act == "OnHead":
				if bites == 0: hold(d, Vector2(0, distance - d.pos.y), 11 if t == 46 else 31, (t - 43) * 256)
				bites += 1
			elif d.act != "Escape":
				check(false, "no bite or retreat")
				break
		print("mimic ",t," bites ",bites,"/1000")
		check(absf(bites / 1000.0 - [1.0, 0.11, 0.06][t - 44]) < 0.035, "bite choice")
		arena.only_move = ""
	arena.pos = Vector3.ZERO

func diagonal() -> void:
	for offset in [Vector2(16, 16), Vector2(18, 9), Vector2(-14, -16), Vector2(-11, 19)]:
		var d := foe(35)
		arena.pos = Vector3(offset.x, offset.y, 0)
		for i in 65:
			var to: Vector2 = offset - Vector2(d.pos.x, d.pos.y)
			arena._as_there(d, to)
			if d.act in ["Grab", "Attack"]: break
		check(d.act in ["Grab", "Attack"], "approach %s" % offset)
	arena.pos = Vector3.ZERO

func specials() -> void:
	for t in [136, 137, 138]:
		var mage := foe(t)
		for i in 59:
			check(not arena._begin(mage, Vector2(0, 80)), "mage waits")
		check(arena._begin(mage, Vector2(0, 80)) and mage.act == "Cast", "mage casts in lane")
		mage.mage_tick = 59
		mage.act = "Stand"
		arena._begin(mage, Vector2(0, 70))
		check(mage.act != "Cast", "mage outside lane")
	for t in [149, 150, 151]:
		var ghost := foe(t)
		var count := 0
		for i in 10000:
			if arena._begin(ghost, Vector2(0, 100)) and ghost.act == "Vanish": count += 1
		check(absi(count - [90, 190, 330][t - 149]) < 60, "spectre choice")
	for t in [23, 24, 25, 26, 27, 28]:
		var d := foe(t)
		check(arena._begin(d, Vector2(0, 20)) and d.act == "Attack", "ninja or lizard melee")
	for t in [44, 45, 46]:
		var d := foe(t)
		arena.only_move = "Pounce"
		arena.pos = Vector3(12, 16, 0)
		arena._begin(d, Vector2(12, 16))
		for n in range(1, 42):
			d.f = n
			Minds.move(arena, d, Vector2(12, 16 - d.pos.y))
			if d.act != "Pounce": break
		check(d.act == "Stand", "sidestep prevents bite")
	arena.pos = Vector3.ZERO
	arena.only_move = ""

func other_foes() -> void:
	arena.facing = PI
	arena.cut = "Attack"
	for t in [38, 39, 40]:
		var d := foe(t)
		var count := 0
		for i in 4000:
			arena._begin(d, Vector2(0, 24))
			if d.act == "Dodge": count += 1
		print("unicorn ", t, " dodges ", count, "/4000")
		check(absf(count / 4000.0 - [0.31, 0.51, 0.81][t - 38]) < 0.03, "dodge choice")
	arena.cut = ""
	for t in [57, 58, 59]:
		var d := foe(t)
		var slow_count := 0
		for i in 4000:
			arena._begin(d, Vector2(0, 24))
			if d["with"] == "slow": slow_count += 1
		check(absf(slow_count / 4000.0 - [0.3, 0.6, 0.5][t - 57]) < 0.03, "giant choice")
	for pair in [[29,32],[30,32],[31,40],[41,32],[42,40],[43,40],[23,22],[54,24],[55,24],[56,24],[7,24],[8,24],[9,24]]:
		var d := foe(pair[0])
		check(arena._begin(d, Vector2(8, pair[1])), "attack boundary %d" % pair[0])
	for t in [4, 5, 6]:
		var d := {"type":t,"chase":false,"face":0.0}
		var rear: int = (t - 2) * 16
		check(arena._orc_awake(d, Vector2(48, -rear)), "orc sees edge")
		check(not arena._orc_awake(d, Vector2(48, -rear-1)), "orc rear")
	arena.foes.append({"act":"Attack"})
	arena.foes.append({"act":"Leap"})
	check(arena._begin(foe(35), Vector2(0, 20)), "third attacker")
	arena.safe = 1
	check(not arena._begin(foe(35), Vector2(0, 20)), "respects protection")
	arena.safe = 0
	arena.feel.direct = false
	check(not arena._begin(foe(35), Vector2(0, 20)), "alternate combat cap")

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	arena = load("res://route.gd").new()
	arena.row = arena.Hearts.new()
	arena.data.exits = []
	for x in range(-10, 11):
		for y in range(-10, 11):
			arena.cells[Vector2i(x, y)] = [0.0, false]
	arena.dice.seed = 86571
	arena.pos = Vector3.ZERO
	arena.grounded = true
	arena.feel.direct = true
	arena.feel.hit = false
	mummies()
	mimics()
	diagonal()
	specials()
	other_foes()
	arena.row.free()
	arena.focus.free()
	arena.free()
	print("combat checks, failures ", failures)
	quit(1 if failures else 0)
