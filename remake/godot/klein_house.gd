extends RefCounted
# Mercator, what castle.gd asks here (2026-12-26; facts and flags: remake/lib/areas/klein.md):
#   698 / 695  the closed shop: when the ship is in (20.0) its sick keeper wants advice, drugstore (42.3) or odd goods, and gives his Buyer Card (42.2); once everything is ordered at the docks (42.4) he sells it himself
#   51 (54)    General Arthur gives the Casino Ticket (stage 29: 42.5; 27.6 he has told it)          663  the man before the doors lets in who has the ticket (41.3)
#   664 .. 666 the three games of the casino, 672 694 the other games: games.gd
static func _item(g, name: String, said: String, then := Callable()) -> void:
	g._give(name)
	g._play("found")
	g.texts["found_" + name] = {"t": "Received the %s!" % said}
	g._say_lines(["found_" + name], {"ghost": true}, then)

static func _has(g, name: String) -> bool: return int(g.journey.get("bag", {}).get(name, 0)) > 0

static func talk(g, who: Dictionary) -> bool:
	match int(g.number):
		698:
			if int(who.get("talk", -1)) != 0 or not g._flag("20.0") or g._flag("38.1") or g._flag("42.4"): return false
			if g._flag("42.2"): g._say_lines(["02E2"], who)
			else: g._say_lines(["02D3", "02D4", "02D5"], who, func(): if g.talk_yes: _advice(g, who, []), {"yes": [], "no": ["02D6"]})
			return true
		695:
			if not g._flag("42.4"): return false
			g._say_lines(["02E8"] if g._flag("27.5") else ["02E3", "02E4", "02E5", "02E6", "02E7"], who)
			g._set_flag("27.5")
			return true
		51:
			if int(who.get("talk", -1)) != 10 or not g._flag("42.5"): return false
			var has: bool = _has(g, "casino_ticket")
			if g._flag("27.6"):
				if has or g._flag("41.3"): g._say_lines(["049C"], who)      # the original gives a second one to whoever has none; the door stays open once it is, so it is of no use then
				else: g._say_lines(["049D"], who, func(): _item(g, "casino_ticket", "Casino Ticket"))
				return true
			g._set_flag("27.6")
			g._say_lines(["0495", "0496", "0497", "0498", "0499", "049A", "049B"], who, func(): _item(g, "casino_ticket", "Casino Ticket", func(): g._say_lines(["049C"], who)))
			return true
		663:
			if int(who.get("talk", -1)) != 0 or not g._flag("42.5"): return false      # before that: no way, for nobody
			if g._flag("41.3"): g._say_lines(["0820"], who)
			elif _has(g, "casino_ticket"):
				g._say_lines(["081E", "081F"], who, func():
					if not g.talk_yes: return
					g.journey.bag.casino_ticket = int(g.journey.bag.casino_ticket) - 1
					g._set_flag("41.3"), {"yes": ["0820"], "no": ["0821"]})
			else:
				g.texts["0822"] = {"t": str(g.texts.get("0822", {}).get("t", "")).replace("{Item}", "a Casino Ticket")}
				g._say_lines(["0822"], who)
			return true
		676: return _fahl(g, who)
		622:                                  # the mayor of Ryuma asks twice (CS_00A6_1, _2)
			if int(who.get("talk", -1)) != 2 or g._stage() != 6: return false
			var both := {"yes": [], "no": []}
			g._say_lines(["025A", "025B"], who, func():
				if g.talk_yes:
					g._set_flag("4.0")
					g._say_lines(["025C", "025D"], who)
				else: g._say_lines(["025E", "025F"], who, func():
					if g.talk_yes:
						g._set_flag("4.0")
						g._say_lines(["025D"], who)
					else: g._say_lines(["0260"], who), both), both)
			return true
		704:                                  # the guest upstairs orders with the new machine (stage 29), it brings one drink and breaks (41.2)
			if int(who.get("talk", -1)) != 0 or g._stage() < 29 or who.get("lie", false): return false
			if g._flag("41.2"): g._say_lines(["0807"], who)
			else: g._say_lines(["0805"], who, func():
				g._set_flag("41.2")
				g.games.serves())
			return true
		664, 665, 666, 672, 694: return g.games != null and g.games.talk(who)      # games.gd
	return false

# Fahl (676): 20 golds, then the room becomes areas/duel.gd (scene 48, XS_0037)
static func _fahl(g, who: Dictionary) -> bool:
	if int(who.get("talk", -1)) != 0: return false
	if g._flag("28.4"):
		g._say_lines(["05C6"], who)
		return true
	g.texts["05AC"] = {"t": str(g.texts.get("05AC", {}).get("t", "")).replace("{Number}", "20")}
	var both := {"yes": [], "no": []}
	g._say_lines(["05AA", "05AB"], who, func():
		if not g.talk_yes: g._say_lines(["05AE"], who)
		else: g._say_lines(["05AC"], who, func():
			if not g.talk_yes: g._say_lines(["05AE"], who)
			elif int(g.journey.get("gold", 200)) < 20: g._say_lines(["05AD"], who)
			else:
				g.journey.gold = int(g.journey.get("gold", 200)) - 20
				g._say_lines(["05AF"], who, func(): g._say_lines(["05B0", "05B1", "05B2", "05B3", "05B4"] if g.talk_yes else ["05B5"], who, func():
					g.to_dun = 676
					g._leave("res://areas/duel.tscn", Vector2.ZERO)), both), both), both)
	return true

static func _advice(g, who: Dictionary, before: Array) -> void:      # CS_00C0_3: he asks until he hears yes once
	g._say_lines(before + ["02D7"], who, func():
		if g.talk_yes:
			g._set_flag("42.3")
			_card(g, who, "02DC")
			return
		g._say_lines(["02D8"], who, func():
			if g.talk_yes: _card(g, who, "02DD")
			else: _advice(g, who, ["02D9", "02DA", "02DB"]), {"yes": [], "no": []}), {"yes": [], "no": []})

static func _card(g, who: Dictionary, line: String) -> void:
	g._say_lines([line, "02DE", "02DF", "02E0", "02E1"], who, func():
		g._set_flag("42.2")
		_item(g, "buyer_card", "Buyer Card"))

# ---- the boards beside the doors of 663 (floor types $16 .. $18: a cell before a board on the west wall) -----------------------------------------------------------------
static func sign_ahead(g) -> String:
	if not g.spec.has("signs") or not g.grounded or sin(g.facing) > -0.6: return ""
	for s in g.spec.signs:
		if absf(g.pos.y - s[1] * 16.0 - 8.0) < 11.0 and g.pos.x < s[0] * 16.0 + 18.0: return str(s[2])
	return ""

static func read_sign(g) -> bool:
	var k := sign_ahead(g)
	if k == "" or not g.talk_table.has(int(k)): return false
	g._say_lines(g.talk_table[int(k)].lines, {"ghost": true})
	return true
