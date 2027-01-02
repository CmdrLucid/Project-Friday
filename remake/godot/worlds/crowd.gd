extends RefCounted
# Who and what stands in an own world or an own room (world.gd beings): figures, enemies, chests, floor switches, and the switches themselves.  One code for the land (world_play.gd), a dungeon room (own_dungeon.gd) and, for the floor
# switches, a room of a house (own_room.gd); g = that scene.  Taken out of world_play.gd on 2027-01-02, when enemies and floor switches came into own rooms.
# Set up by the same code as on the island (route.gd _one_person, _spawn_foe): the people talk and walk, the enemies fight as there.  Outdoors only those near him are there (near the cursor while the editor is open), so a world may have as
# many as it likes: set up at NEAR_IN, taken away beyond NEAR_OUT; beaten ones stand again once he has been far away, in a room when he comes in again, as in the original.
const World := preload("res://worlds/world.gd")
const Land := preload("res://worlds/world_land.gd")
const Menu_ := preload("res://menu.gd")
const Hands := preload("res://hands.gd")
const NEAR_IN := 40.0 * 16.0
const NEAR_OUT := 48.0 * 16.0
var g
var live := {}                         # str(being) -> [being, its figure (people / foes entry) or thing]
var at_ := Vector2(INF, INF)
var talk_n := 1000                     # talk numbers of the people of the world
var own_lines := {}                    # "W<talk>_<line>" -> what he or she says
var plates: Array = []
var sw_lit := {}                       # switch -> true: turned on by a floor switch that stays on or toggles
var sw_held := {}                      # switch -> true: held down just now by a floor switch 'only while pressed'
var lit_was := {}
var nr := 5000                         # slots of the things of the world
static var kinds_ := {}                # model -> its line of things.json

func _init(scene) -> void: g = scene
static func kind_of(q: Dictionary) -> Array:
	if kinds_.is_empty():
		var l: Dictionary = Land.list()
		for e in l.Figures: kinds_["person " + e[1]] = e
		for e in l.Enemies: kinds_["foe %s %d" % [e[1], e[2]]] = e
		for e in l.Chests: kinds_["chest " + e[1]] = e
		for e in l.Triggers: kinds_["plate " + e[1]] = e
		for e in l["Crates & jars"]: kinds_["crate " + e[1]] = e
		for e in l.Ladders: kinds_["ladder " + e[1]] = e
	if q.is in ["chest", "plate", "crate", "ladder"]: return kinds_.get("%s %s" % [q.is, q.file], [])
	return kinds_.get("foe %s %d" % [q.file, int(q.get("type", 0))] if q.is == "foe" else "person " + str(q.get("file", "")), [])

func set_up(l: Array, keep_: Array) -> void:      # l = who is to be there, keep_ = who may stay
	var keep := {}
	for q in keep_: keep[str(q)] = q
	for k in live.keys():
		if keep.has(k) or live[k][1].get("act", "") == "held": continue      # what he carries goes along
		gone(live[k][1])
		live.erase(k)
	for q in l:
		var k := str(q)
		if live.has(k) or q.is == "door": continue
		var d := rise(q)
		if not d.is_empty(): live[k] = [q, d]
func clear() -> void:
	for k in live.keys(): gone(live[k][1])
	live.clear()
func rise(q: Dictionary) -> Dictionary:
	var e := kind_of(q)
	if e.is_empty(): return {}
	var x := float(q.x)
	var y := float(q.y)
	var h: float = g._stand_at(x, y)
	var face := deg_to_rad(float(q.get("turn", 0.0)))
	var d := {}
	if q.is in ["chest", "plate"]: return thing_of(q, Vector3(x, y, h), face)
	if q.is == "crate": return crate_of(q, int(e[2]), Vector3(x, y, h), face)
	if q.is == "ladder": return ladder_of(q)
	if q.is == "foe":
		var f: String = e[1]
		var before: int = g.foes.size()
		g._spawn_foe(g.assets_base, ["slime" if f.begins_with("slime/") else "orc" if f.begins_with("orc/") else f, e[2], x, y, h, face] + e[3], 1000 + live.size())
		if g.foes.size() == before: return {}
		d = g.foes[-1]
		if g.has_method("_foe_more"): d.merge(g._foe_more())      # what the scene wants to find in its fighters
	else:
		var says: Array = q.get("says", []).filter(func(v): return str(v).strip_edges() != "")
		var talk := -1
		if not says.is_empty():
			talk_n += 1
			talk = talk_n
			var ids := []
			for i in says.size():
				ids.append("W%d_%d" % [talk, i])
				own_lines[ids[-1]] = str(says[i]).strip_edges()
			g.talk_table[talk] = {"lines": ids}
		var mode := str(q.get("mode", e[4]))
		d = g._one_person(g.assets_base, [e[1], x, y, h, face, mode, float(e[2]), float(e[3]) if mode != "stand" else 0.0, posmod(roundi(2.0 - face * 2.0 / PI), 4), talk])
		if d.is_empty(): return {}
		d.range = int(q.get("range", 2))
		g.people.append(d)
		g.npcs.append(d)
	d.node.position = g._at(x, y, h)       # at once: while the editor is open nothing moves
	d.node.rotation.y = face
	var ap: AnimationPlayer = d.get("ap")
	if ap != null and d.kind != "person":
		for c in ["Stand", "Idle", "Walk"]:
			if ap.has_animation(c):
				ap.play(c)
				ap.seek(0.0, true)
				break
	return d
# ---- crates and vases: things that are lifted (type 22, 17 = bursts), by hands.gd; in a house shop.gd has hands of its own (own_room.gd) ---------------------------------------------------
func crate_of(q: Dictionary, type: int, p: Vector3, face: float) -> Dictionary:
	var n: Node3D = g._model(g.assets_base, {"file": q.file})
	if n == null: return {}
	nr += 1
	var holder := Node3D.new()
	g.world.add_child(holder)
	holder.add_child(n)
	var d := {"kind": "thing", "i": nr, "type": type, "pos": p, "prev": p, "home": p, "half": 8.0, "tall": 16.0, "height": 16.0, "dir": 0, "face": face, "speed": 1.0, "prog": [["Pause", 0]], "pc": 0, "left": -1.0, "on": true, "show": 1.0, "gone": false, "foe": false,
		"stats": [0, 1, 0], "grav": true, "fall": 0, "act": "", "lift": true, "door": false, "lock": "", "pressed": false, "flash": 0, "talk": -1, "talking": false, "mode": "thing", "q": q, "node": holder}
	g.things.append(d)
	holder.position = g._at(p.x, p.y, p.z)
	holder.rotation.y = face
	return d
func draw_crates() -> void:            # outdoors nobody draws things that move by themselves (dungeon.gd _draw_things does)
	var part := Engine.get_physics_interpolation_fraction()
	for v in live.values():
		var d: Dictionary = v[1]
		if v[0].is != "crate" or d.act == "held" or d.gone or not is_instance_valid(d.node): continue
		var p: Vector3 = d.prev.lerp(d.pos, part)
		d.node.position = g._at(p.x, p.y, p.z)
		d.node.rotation.y = d.face
func sounds(names: Array) -> void:
	for n in names:
		var f: String = g.assets_base.path_join("sounds/%s.wav" % n)
		if g.sfx.has(n) or not FileAccess.file_exists(f): continue
		var pl := AudioStreamPlayer.new()
		pl.stream = g._wav(f)
		pl.volume_db = 3.0
		g.add_child(pl)
		g.sfx[n] = pl
# ---- ladders (ladders.gd) ---------------------------------------------------------------------------------------------------------------------------------------------------------
const Ladders := preload("res://worlds/ladders.gd")
func ladder_of(q: Dictionary) -> Dictionary:
	var h := Ladders.at_wall(g._walk, World.cell_of(float(q.x), float(q.y)), float(q.get("turn", 0.0)))
	if h.is_empty(): return {}
	var n := Ladders.build(str(q.file), h[1] - h[0])
	g.world.add_child(n)
	n.position = g._at(float(q.x), float(q.y), h[0])
	n.rotation_degrees.y = float(q.get("turn", 0.0))
	var d := {"node": n, "ladder": Ladders.rail(q, h), "kind": "ladder", "on": false}
	_show_ladder(q, d)
	return d
func _show_ladder(q: Dictionary, d: Dictionary) -> bool:      # it may wait for a switch, or until all enemies are beaten
	var want := there(q)
	d.node.visible = want
	if d.on == want or not want and is_same(g.rail, d.ladder): return false      # not from under his hands
	d.on = want
	if want: g.ladders.append(d.ladder)
	else: g.ladders.erase(d.ladder)
	return true
func update_ladders() -> void:
	for v in live.values(): if v[0].is == "ladder" and _show_ladder(v[0], v[1]) and v[1].on: g._play("secret")
func ladders_again() -> void:          # room.gd empties the list while it starts
	for v in live.values(): if v[0].is == "ladder" and v[1].on and not v[1].ladder in g.ladders: g.ladders.append(v[1].ladder)
func settle() -> void:                 # the editor changed the land: who stands there goes up or down with it (2027-01-02: a figure stuck in the hill that was raised under it until the next test)
	for v in live.values():
		if v[0].is != "ladder": continue
		gone(v[1])
		v[1] = ladder_of(v[0])             # as high as its wall is now
	for k in live.keys(): if live[k][1].is_empty(): live.erase(k)
	for v in live.values():
		var d: Dictionary = v[1]
		if v[0].is == "ladder": continue
		var h: float = g._stand_at(float(v[0].x), float(v[0].y))
		if absf(h - d.pos.z) < 0.05: continue
		for k in ["pos", "prev", "home"]: if d.get(k) is Vector3: d[k].z = h
		if d.has("floor"): d.floor = h
		d.node.position = g._at(d.pos.x, d.pos.y, h)
func gone(d: Dictionary) -> void:
	if d.has("ladder"):
		g.ladders.erase(d.ladder)
		if is_instance_valid(d.node): d.node.queue_free()
		return
	if "carry" in g and is_same(g.carry, d):
		g.carry = {}
		g.carry_act = ""
	g.things.erase(d)
	plates.erase(d)
	if "foes" in g:
		for i in range(g.chests.size() - 1, -1, -1):
			if is_same(g.chests[i].at, d):
				if is_same(g.taking, g.chests[i]): g.taking = {}
				if is_same(g.opened_now, g.chests[i]): g.opened_now = {}
				g.chests.remove_at(i)
		g.people.erase(d)
		g.npcs.erase(d)
		g.foes.erase(d)
		if g.lock == d: g.lock = {}
		if g.talk_npc == d:
			g.talk_npc = {}
			g.talk_mode = ""
			g.talk_box.visible = false
	for k in ["node", "cloud", "pop", "spores", "heap", "wisp", "earth", "buds"]:
		if d.get(k) is Node and is_instance_valid(d[k]): d[k].queue_free()

# ---- chests and floor switches (the window: world_windows.gd) -----------------------------------------------------------------------------------------------------------------
# A chest opens as on the island (hands.gd: X opens, the thing is his); its 'opened' mark is journey.chests "world/<file>/<id>".  A floor switch is the thing of the shrines (type 84): anyone standing on it presses it (acts.gd _on_top).
# The switches are on or off in `sw_lit`; a chest or a door with a switch is there / open only while it is on (or off), or ("clear") once all enemies of the room are beaten.  A test from the editor begins with every switch off.
func switch_on(n: int) -> bool: return sw_lit.get(n, false) or sw_held.get(n, false)
func all_beaten() -> bool: return g._fighters().all(func(f): return g._out(f))
func holds(q: Dictionary) -> bool:     # what a chest or a door waits for: has it come?
	if str(q.get("show_when", "on")) == "clear": return all_beaten()
	var n := int(q.get("switch", -1))
	return n < 0 or switch_on(n) == (str(q.get("show_when", "on")) != "off")
func there(q: Dictionary) -> bool: return g.editor != null or holds(q)
static func inside_of(item: String) -> String:      # the model of what lies in a chest
	if Menu_.THINGS.has(item) and str(Menu_.THINGS[item][1]) != "": return str(Menu_.THINGS[item][1])      # the Saturn Stone is among the things without a model and among the rings with one (2027-01-02: its chest was empty)
	if Menu_.RING_FILES.has(item): return Menu_.RING_FILES[item]
	return Hands.ITEMS[item].file if Hands.ITEMS.has(item) else ""
static func name_texts(texts: Dictionary, item: String) -> void:
	var called := str(Menu_.THINGS[item][0]) if Menu_.THINGS.has(item) else str(Menu_.RING_NAMES.get(item, ""))
	if Hands.ITEMS.has(item) and item != "gold": texts["found_" + item] = {"t": Hands.ITEMS[item].text}
	elif called != "": texts["found_" + item] = {"t": "Found %s." % called}
	texts["found_"] = {"t": "The chest is empty."}
func thing_of(q: Dictionary, p: Vector3, face: float) -> Dictionary:
	nr += 1
	var chest: bool = q.is == "chest"
	var d := {"kind": "thing", "i": nr, "type": 18 if chest else 84, "pos": p, "prev": p, "home": p, "half": 8.0, "tall": 16.0 if chest else 2.0, "height": 16.0 if chest else 2.0, "dir": 0, "face": face, "speed": 1.0, "prog": [["Pause", 0]], "pc": 0,
		"left": -1.0, "on": true, "show": 1.0, "gone": false, "foe": false, "stats": [0, 1, 0], "grav": false, "fall": 0, "act": "", "lift": false, "door": false, "lock": "", "pressed": false, "flash": 0, "talk": -1, "talking": false, "mode": "thing", "q": q}
	if chest:
		var item := str(q.get("item", ""))
		var inside := inside_of(item)
		var parts := []
		for f in [q.file, str(q.file).get_base_dir().path_join("Chest_Lid.glb"), inside]:
			var n: Node3D = g._model(g.assets_base, {"file": f}) if f != "" else null
			parts.append(n if n else Node3D.new())
		var c = g.Chest.new()
		g.world.add_child(c)
		var key: String = g._chest_mark(int(q.get("id", 0)))
		var was: String = g.journey.get("chests", {}).get(key, "")
		c.setup(parts[0], parts[1], parts[2], item if inside != "" or item == "gold" else "", was == "empty", was == "open")
		d.node = c
		g.chests.append({"at": d, "box": c, "key": key, "gold": int(q.get("gold", 0)) if item == "gold" else 0, "q": q})
		name_texts(g.texts, item)
		d.on = there(q)
		d.show = 1.0 if d.on else 0.0
		c.visible = d.on
	else:
		var holder := Node3D.new()
		g.world.add_child(holder)
		d.node = holder
		for f in [q.file, str(q.file).replace(".glb", "_On.glb")]:
			var n: Node3D = g._model(g.assets_base, {"file": f})
			if n == null: continue
			holder.add_child(n)
			if holder.get_child_count() > 1: n.visible = false
		d.how = str(q.get("kind", "stays"))
		d.sw = int(q.get("switch", -1))
		d.was = false
		if d.how != "while" and sw_lit.get(d.sw, false): g._press(d, true)      # it stayed down while he was far away
		plates.append(d)
	g.things.append(d)
	d.node.position = g._at(p.x, p.y, p.z)
	d.node.rotation.y = face
	return d
func update() -> bool:                 # one pass: who stands on what; true = a switch has changed
	var now := {}
	for d in plates:
		var on: bool = g._on_top(d)
		match d.how:
			"stays":
				if on and not d.pressed:
					g._press(d, true)
					if d.sw >= 0: sw_lit[d.sw] = true
			"while":
				g._press(d, on)
				if on and d.sw >= 0: now[d.sw] = true
			"toggle":
				if on and not d.was and d.sw >= 0:
					sw_lit[d.sw] = not sw_lit.get(d.sw, false)
					if not sw_lit[d.sw]: g._play("switch")
				g._press(d, sw_lit.get(d.sw, false))
		d.was = on
	var new: bool = sw_held != now or sw_lit != lit_was
	lit_was = sw_lit.duplicate()
	sw_held = now
	return new
func update_chests() -> void:          # they come and go with their switch (hands.gd chests)
	for c in g.chests:
		if not c.has("q"): continue
		var want := there(c.q)
		if c.at.on == want or c.box.state in ["opening", "rising", "shown", "going"]: continue      # what he is taking just now stays
		c.at.on = want
		c.box.visible = want
		if want: g._play("secret")
func all_seen() -> void:
	for v in live.values(): if v[0].is == "ladder": _show_ladder(v[0], v[1])
	_all_chests()
func _all_chests() -> void:               # in the editor every chest is seen, whatever its switch
	for c in g.chests:
		if not c.has("q"): continue
		c.at.on = true
		c.at.show = 1.0
		c.box.visible = true
func restart(marks: String) -> void:   # a test from the editor: switches off, chests full, everybody anew
	sw_lit.clear()
	sw_held.clear()
	var known: Dictionary = g.journey.get("chests", {})
	for k in known.keys(): if str(k).begins_with(marks): known.erase(k)
	g.journey.chests = known
	clear()
