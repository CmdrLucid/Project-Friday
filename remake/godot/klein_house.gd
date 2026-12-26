extends RefCounted
# Mercator, what castle.gd asks here (2026-12-26; facts and flags: remake/lib/areas/klein.md):
#   698 / 695  the closed shop: when the ship is in (20.0) its sick keeper wants advice, drugstore (42.3) or odd goods, and gives his Buyer Card (42.2); once everything is ordered at the docks (42.4) he sells it himself
#   51 (54)    General Arthur gives the Casino Ticket (stage 29: 42.5; 27.6 he has told it)          663  the man before the doors lets in who has the ticket (41.3)
#   664 .. 666 the three games of the casino: not built (user 2026-12-26), the women only tell what it is; `game` below is the hook for each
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
		664, 665, 666:
			return int(who.get("talk", -1)) == 0 and game(g, str(g.spec.get("game", "")), who)
	return false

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

# HOOK of the games: "roulette" (664), "race" (665), "toss" (666).  true = the talk is taken over here.  What each needs: klein.md, section Games
static func game(_g, _name: String, _who: Dictionary) -> bool: return false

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
