extends Node
# The same acting as the opening, after the automatic clips of the people and the manual ones of Nigel and Friday.
const Acting := preload("res://acting.gd")
const Voices := preload("res://voices.gd")
# Extra roles without a unique voice entry. Miro uses Nigel's model in both appearances.
const ROLES := {"miro": [0, 159], "spinner": [157, 170], "nole": [165], "marty": [14], "helga": [63],
	"fara": [47, 66], "kayla": [105, 111], "duke": [112, 158]}
var cast := {}
var speaker: Node3D
var partner: Node3D
var line_id := ""
var waiting := false
var pending := false
var applied := false

func _ready() -> void:
	process_priority = 50
	set_process(false)

func restore() -> void:
	if not applied: return
	for a in cast.values():
		if is_instance_valid(a.sk): a.before()
	applied = false

func _visible(n) -> bool:
	return is_instance_valid(n) and n.is_inside_tree() and n.is_visible_in_tree()

func _person(g, who: String) -> Node3D:
	var npc: Dictionary = g.talk_npc
	var direct = npc.get("node")
	if who == "friday": return g.flyer if g.fly_mode == "hover" else null
	if who == "fahl" and "fahl" in g: return g.fahl
	var kinds: Array = ROLES.get(who, [Voices.PERSON[who]] if Voices.PERSON.has(who) else [])
	if kinds.is_empty():
		if who in Voices.NAME and who != "nigel": return null
		return direct if npc.get("kind") in ["person", "villager", "guard", "child", "woman", "old"] and _visible(direct) else null
	# A scene can be started by somebody other than the speaker.
	var best: Node3D
	var distance := INF
	for d in g.npcs:
		if d.get("kind") == "thing" or not _visible(d.get("node")): continue
		var type := int(d.get("type", -1))
		if type < 0: type = Voices._figure(d.node.get_meta("file", ""))
		if type not in kinds: continue
		if d.node == direct: return direct
		var gap: float = d.pos.distance_squared_to(g.pos)
		if gap < distance:
			best = d.node
			distance = gap
	return best

func begin(id: String) -> void:
	restore()
	var g = get_parent()
	line_id = id
	var who: String = g._speaker(id).strip_edges().trim_suffix(":").to_lower()
	if who == "" and id in g.HER_LINES: who = "friday"
	var other := _person(g, who)
	if who == "nigel" and not other and g.fly_mode == "hover": other = g.flyer
	var hero: Node3D = g.sham if _visible(g.sham) else g.hero
	speaker = hero if who == "nigel" else other
	partner = other if who == "nigel" else hero
	# Some scripts reveal the actor only after queuing the line (Nole's entrance).
	waiting = not _visible(speaker) and who in ["nole", "friday", "duke", "lara", "moralis"]
	if not _visible(speaker) or (g.voice.is_empty() and who == ""):
		cast.clear()
		set_process(waiting)
		return
	for n in cast.keys():
		if not is_instance_valid(n) or n not in [speaker, partner]: cast.erase(n)
	for n in [speaker, partner]:
		if not _visible(n): continue
		if not cast.has(n):
			var a := Acting.new()
			if not a.setup(n): continue
			cast[n] = a
		# Keep the hands on the stake, the bath rim or the weapon.
		cast[n].seated = n == g.sham or (n == other and (who in ["spinner", "nole", "zak", "marty"] or n.get_meta("file", "").get_file() in ["Fara_Stake.glb", "Kayla_Bath.glb"]))
		cast[n].hush()
		cast[n].mood = {}
		cast[n].act = ""
	pending = true
	set_process(true)

func _start(g) -> void:
	pending = false
	var line: String = g.talk_text.substr(g.voice_from).strip_edges()
	var duration := maxf(0.55, line.length() / 60.0)
	var question := line.ends_with("?")
	var emphatic := line.ends_with("!")
	if cast.has(speaker):
		var a = cast[speaker]
		a.say(line, duration)
		if line_id in ["052E", "052F"]:  # Fara finds him on the path
			a.mood = {"Brows up": 0.9}
			a.play("shock" if line_id == "052E" else "plead", 1.4)
		elif question:
			a.mood = {"Brows up": 0.6}
			a.play("shrug", 1.15)
		elif emphatic:
			a.mood = {"Brows down": 0.52, "Determined": 0.26}
			a.play("spread", 1.05)
		elif line.length() >= 26:
			a.mood = {"Brows up": 0.24}
			a.play("beat", clampf(duration, 1.0, 2.2))
		else: a.play("yes", 0.85)
	if cast.has(partner):
		var listener = cast[partner]
		if emphatic: listener.mood = {"Brows up": 0.55, "Gasp": 0.24}
		elif question: listener.play("chin" if partner == g.hero else "yes", 1.25)

func _process(dt: float) -> void:
	var g = get_parent()
	if waiting and g.talk_mode == "type":
		begin(line_id)
		if waiting: return
	if not g.talk_mode in ["type", "wait", "choice"] or not _visible(speaker):
		restore()
		cast.clear()
		set_process(false)
		return
	if pending and g.talk_mode == "type" and g.talk_shown >= g.voice_from: _start(g)
	for n in cast:
		if not _visible(n): continue
		if n == g.hero and (g.lying != "" or g.clip != "Stand" or g.cut != "" or g._hands_full()): continue
		if n == g.flyer and g.fly_mode != "hover": continue
		var a = cast[n]
		var other := partner if n == speaker else speaker
		a.look = Vector3.INF
		if _visible(other):
			if cast.has(other):
				var target = cast[other]
				a.look = target.sk.global_transform * target.sk.get_bone_global_pose(target.head).origin
			else: a.look = other.global_position
		if g.talk_mode != "type":
			a.hush()
			if a.act == "": a.mood = {}
		a.after(dt)
		applied = true
