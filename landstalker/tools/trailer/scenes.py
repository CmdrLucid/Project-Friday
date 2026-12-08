# Trailer 2.0 scenes (see shoot.py). base: a user recording that loads its save (input prefix up to 'cut'); at = warp frame (default cut + 40);
# input = (frame relative to 'at', keys); keep = (first, last) frame relative to 'at'; opts = option files in the isolated HOME (.landstalker_<k>).
BASES = {
    "now": {"rec": "20261117_0811", "cut": 250},     # Mercator 700 at frame 240, the user's progress of 2026-11-17
    "lit": {"rec": "20261103_1803", "cut": 2040},    # the lightedges sweep base
}
ORIG = {"lighting": "0", "hud": "0", "swordfx": "0", "bootcol": "0", "daynight": "0"}
DAY = {"LANDSTALKER_DAYLEN": "100000"}          # time of day stands still (with LANDSTALKER_DAYTIME)
WALK = [(60, "R"), (250, "D"), (330, "L"), (520, "U"), (600, "R"), (700, "")]   # a loop in Massan (x 21..40, y 38..41)
# directions with the user's key file: D / R = +X, U / L = -X, DL = +Y, UR = -Y (shoot.py check.chk columns 3 / 4)
# every scene: warp at 'at', the light settles ~2 s (no shadow build-up on screen), Nigel moves only inside free cells (shoot.py reports STUCK AT WALL)
SCENES = {
    "castle":   {"warp": "55:48,17", "keep": (130, 330), "input": [(170, "L"), (238, "")], "note": "castle entrance hall 55: along the arched wall towards the guards"},
    "church":   {"warp": "700", "keep": (120, 330), "input": [(170, "R"), (225, "")]},
    "lava":     {"warp": "267:13,58", "keep": (120, 420), "input": [(150, "U"), (362, "")]},
    "water":    {"warp": "474:32,28", "keep": (120, 360), "input": [(150, "DL"), (205, "")], "env": dict(DAY, LANDSTALKER_DAYTIME="10.5"), "note": "Verla shore pier: water in front of Nigel = his reflection is on the water"},
    "beach":    {"rec": "20261117_1210", "keep": (2150, 2700), "wide": 19, "size": "1920x1200", "vf": "crop=1916:1078:0:61,scale=1920:1080", "note": "user recording 2026-11-17: beach room 455, Nigel in the shallow water = reflection (user pick)"},
    "castle2":  {"rec": "20261117_1209", "keep": (1800, 2010), "wide": 19, "size": "1920x1200", "vf": "crop=1916:1078:0:61,scale=1920:1080", "note": "user recording 2026-11-17: castle main hall 62, last run top-left -> bottom-right facing the camera (user pick for Dynamic Lighting)"},
    "sun":      {"warp": "592:22,38", "keep": (120, 330), "input": [(150, "R"), (290, "")], "env": dict(DAY, LANDSTALKER_DAYTIME="16.5")},
    "m_night":  {"warp": "592:22,38", "keep": (120, 400), "input": [(150, "R"), (290, "")], "env": dict(DAY, LANDSTALKER_DAYTIME="22.5")},
    "tlapse":   {"warp": "632", "keep": (40, 560), "input": [], "env": {"LANDSTALKER_DAYTIME": "14.8", "LANDSTALKER_DAYLEN": "0.5"}},
}
# swords: the same input twice (swordfx 0 | 1) for the split screen; Quick Equip by test aid (hold R2 = EQHOLD, direction taps = EQDIR frame:dir 0 up 1 right 2 down 3 left)
SW_EQ = "r+150-r+175,r+420-r+445,r+690-r+715,r+960-r+985"
SW_SEGS = [200, 530, 860, 1190]   # per sword: Quick Equip one step LEFT at s, charged swing at s+170, plain swing at s+250
SCENES["swords_o"] = {"warp": "95:18,33", "keep": (120, 1520), "input": [(140, 'D'), (144, ''), (370, 'C'), (374, ''), (450, 'C'), (454, ''), (700, 'C'), (704, ''), (780, 'C'), (784, ''), (1030, 'C'), (1034, ''), (1110, 'C'), (1114, ''), (1360, 'C'), (1364, ''), (1440, 'C'), (1444, '')], "opts": dict(ORIG, hud="1"),
                     "env": {"LANDSTALKER_EQHOLD": "r+200-r+225,r+530-r+555,r+860-r+885,r+1190-r+1215", "LANDSTALKER_EQDIR": "r+205:0,r+215:3,r+535:0,r+545:3,r+865:0,r+875:3,r+1195:0,r+1205:3,r+1211:3"}}
SCENES["swords_n"] = dict(SCENES["swords_o"], opts={"swordfx": "1"})
SCENES["lava_off"] = dict(SCENES["lava"], opts={"lighting": "0"})   # spike ball shadow bug: the same run without light
SCENES["lava_chip"] = dict(SCENES["lava"], opts={"lighting": "0"}, env={"LANDSTALKER_OWN": "0", "LANDSTALKER_OWN_NOCHIP": "0"})
# boot colours: Quick Equip DOWN (boots) one step LEFT every 130 frames, Nigel faces the camera in the quiet room 95
SCENES["boots"] = {"warp": "95:18,33", "keep": (180, 720), "input": [(140, 'D'), (144, '')], "opts": {"bootcol": "1"},
                  "env": {"LANDSTALKER_EQHOLD": "r+200-r+225,r+330-r+355,r+460-r+485,r+590-r+615", "LANDSTALKER_EQDIR": "r+205:2,r+215:3,r+335:2,r+345:3,r+465:2,r+475:3,r+595:2,r+605:3"}}
SCENES["fftest"] = {"warp": "458", "keep": (120, 600), "input": [], "env": dict(DAY, LANDSTALKER_DAYTIME="23")}
SCENES["fridaytest"] = {"warp": "632", "keep": (120, 700), "input": [(180, "M"), (184, ""), (300, "C"), (304, ""), (400, "C"), (404, ""), (500, "C"), (504, "")], "opts": {"friday": "1"}}
SCENES["talktest"] = {"warp": "700", "keep": (120, 700), "input": [(160, "U"), (163, ""), (180, "C"), (184, ""), (330, "C"), (334, "")], "opts": {"lang": "de"}}
SCENES["priest"] = {"rec": "20261117_0810", "keep": (240, 1680), "wide": 19, "size": "1920x1200", "vf": "crop=1916:1078:0:61,scale=1920:1080"}
for _l in ("en", "de", "en_tone", "fr", "ko", "ja"):   # languages montage: the priest's first text box (user rec_20261117_0810, box opens ~640)
    SCENES["lang_" + _l] = dict(SCENES["priest"], keep=(600, 800), opts={"lang": _l}, vf="crop=1916:1078:0:121,scale=1920:1080")   # cut only at the top: the box's last line sits in the bottom 61 px
SCENES["maptest"] = {"warp": "166", "keep": (150, 150), "input": [], "env": {"LANDSTALKER_MAPSHOT": "r+150", "LANDSTALKER_OSHOT_SIZE": "1920x1080"}}
SCENES["map_a"] = dict(SCENES["maptest"])
SCENES["map_b"] = dict(SCENES["maptest"], env=dict(SCENES["maptest"]["env"], LANDSTALKER_MAPSHOT_SEL="171"))
SCENES["map_c"] = dict(SCENES["maptest"], env=dict(SCENES["maptest"]["env"], LANDSTALKER_MAPSHOT_SEL="171", LANDSTALKER_MAPSHOT_FLAG="171"))
SCENES["sprint"] = {"warp": "632:22,40", "keep": (120, 320), "input": [(150, "D"), (280, "")], "env": dict(DAY, LANDSTALKER_DAYTIME="11", LANDSTALKER_SPRINTHOLD="r+150-r+280")}
SCENES["sun_hud0"] = dict(SCENES["sun"], opts={"hud": "0"})
SCENES["friday"] = dict(SCENES["fridaytest"], keep=(120, 420))
SCENES["title_de"] = {"rec": "20261117_0810", "keep": (10, 300), "wide": 19, "size": "1920x1200", "vf": "crop=1916:1078:0:61,scale=1920:1080", "opts": {"lang": "de"}}
# user 2026-11-17: Modern HUD on another scene (old HUD long enough), particles as one feature with several kinds
SCENES["hud_o"] = {"warp": "632:30,40", "keep": (120, 480), "input": [(150, "D"), (300, "")], "opts": {"hud": "0"}, "env": dict(DAY, LANDSTALKER_DAYTIME="11")}
SCENES["hud_n"] = dict(SCENES["hud_o"], opts={"hud": "1"})
SCENES["leaves"] = {"warp": "458", "keep": (120, 420), "input": [], "env": dict(DAY, LANDSTALKER_DAYTIME="12")}
SCENES["drops"] = {"warp": "283", "keep": (120, 420), "input": []}
SCENES["drops178"] = {"warp": "178", "keep": (120, 420), "input": []}
for _n in ("leaves", "fftest", "castle2", "lava", "drops", "drops178"):   # particle finder: the same scene without particles (diff = where they fly)
    SCENES[_n + "_np"] = dict(SCENES[_n], env=dict(SCENES[_n].get("env", {}), LANDSTALKER_AMBIENT="0"))

# ---------------------------------------------------------------- Trailer 3 (2026-12-06, user: '2.0 trailer with ALL additions over the original', new song
# 'Treasure Hunter Nigel'; output TRAILER_OUT=~/.landstalker_trailer/v3, render3.py). Names t3_*; every scene re-shot with the current light.
BASES["late"] = {"rec": "20261206_1856", "cut": 250}   # Mercator 700 at frame 120..240, the user's progress of 2026-12-06 (map: many rooms visited)
def _day(h):
    return dict(DAY, LANDSTALKER_DAYTIME=str(h))
_RP = {"wide": 19, "size": "1920x1200", "vf": "crop=1916:1078:0:61,scale=1920:1080"}   # user replays (recorded at WIDE 19 / TALL 1)
SCENES.update({
    # opening: the same walk as the 1992 original (4:3, original HUD, no light) and as 2.0
    "t3_open_o": {"warp": "632:30,40", "keep": (120, 520), "input": [(150, "D"), (330, "L"), (420, "")], "opts": dict(ORIG, smooth="0", clouds="0", water="0", haze="0"), "wide": 0, "tall": 0, "env": _day(17.2)},
    "t3_open_n": {"warp": "632:30,40", "keep": (120, 520), "input": [(150, "D"), (330, "L"), (420, "")], "env": _day(17.2)},
    "t3_castle": dict(SCENES["castle2"], rec="20261117_1209"),
    "t3_shrine": {"warp": "763", "keep": (120, 400), "input": [(150, "D"), (260, "")], "base": "late"},
    "t3_dungeon": {"warp": "655", "keep": (120, 400), "input": [(150, "R"), (250, "")], "base": "late"},
    "t3_inn": {"warp": "622", "keep": (120, 400), "input": [(150, "DL"), (210, "")], "base": "late"},
    "t3_lava": dict(SCENES["lava"]),
    "t3_sun": dict(SCENES["sun"], env=_day(17.0)),
    "t3_tlapse": dict(SCENES["tlapse"]),
    "t3_verla_n": {"warp": "610", "keep": (120, 420), "input": [(150, "U"), (260, "")], "env": _day(22.5), "base": "late"},
    "t3_destel_n": {"warp": "726", "keep": (120, 420), "input": [(150, "L"), (260, "")], "env": _day(22.0), "base": "late"},
    "t3_falls": {"warp": "207", "keep": (120, 400), "input": [(150, "DL"), (230, "")], "env": _day(10.5), "base": "late"},
    "t3_coast": {"warp": "183", "keep": (120, 400), "input": [(150, "UR"), (240, "")], "env": _day(17.6), "base": "late"},
    "t3_forest": {"warp": "567", "keep": (120, 400), "input": [(150, "D"), (250, "")], "env": _day(16.0), "base": "late"},
    "t3_ff": dict(SCENES["fftest"], keep=(120, 480)),
    "t3_fight": {"warp": "446", "keep": (100, 560), "base": "late", "env": _day(22.5),
                 "input": [(130, "C"), (134, ""), (190, "C"), (194, ""), (250, "C"), (254, ""), (310, "C"), (314, ""), (370, "C"), (374, ""), (430, "C"), (434, ""), (490, "C"), (494, "")]},
    "t3_beach": dict(SCENES["beach"]),
    "t3_ship": dict(_RP, rec="20261204_1342", keep=(1500, 2900)),
    "t3_destel_r": dict(_RP, rec="20261206_1803", keep=(480, 840)),
    "t3_bath": dict(_RP, rec="20261120_0537", keep=(11900, 12600)),
    "t3_friday": dict(SCENES["friday"], base="late"),
    "t3_swords_o": dict(SCENES["swords_o"]),
    "t3_swords_n": dict(SCENES["swords_n"]),
    "t3_boots": dict(SCENES["boots"]),
    "t3_hud_o": dict(SCENES["hud_o"]),
    "t3_hud_n": dict(SCENES["hud_n"]),
    "t3_sprint": dict(SCENES["sprint"]),
    "t3_drops": dict(SCENES["drops"]),
    "t3_leaves": dict(SCENES["leaves"]),
    "t3_map": {"warp": "700", "base": "late", "keep": (150, 150), "input": [], "env": {"LANDSTALKER_MAPSHOT": "r+150", "LANDSTALKER_OSHOT_SIZE": "1920x1080"}},
    "t3_ws_texts": {"warp": "700", "base": "late", "keep": (150, 150), "input": [], "env": {"LANDSTALKER_WSSHOT": "r+150", "LANDSTALKER_OSHOT_SIZE": "1920x1080", "LANDSTALKER_WSSHOT_TAB": "1", "LANDSTALKER_WSSHOT_SEL": "3"}},
    "t3_ws_names": {"warp": "700", "base": "late", "keep": (150, 150), "input": [], "env": {"LANDSTALKER_WSSHOT": "r+150", "LANDSTALKER_OSHOT_SIZE": "1920x1080", "LANDSTALKER_WSSHOT_TAB": "2"}},
    "t3_ws_music": {"warp": "700", "base": "late", "keep": (150, 150), "input": [], "env": {"LANDSTALKER_WSSHOT": "r+150", "LANDSTALKER_OSHOT_SIZE": "1920x1080", "LANDSTALKER_WSSHOT_TAB": "0"}},
})
for _l in ("en", "de", "en_tone", "fr", "es", "it", "ru", "uk", "ko", "ja"):
    SCENES["t3_lang_" + _l] = dict(SCENES["lang_en"], opts={"lang": _l})
# save states: save into slots 1..3 in three rooms (picker: hold S, direction, A), then in a fourth room open the LOAD picker and load slot 1
_ST = [("763", "U"), ("207", "R"), ("610", "D")]
_sp = []
for _i, (_r, _d) in enumerate(_ST):
    _a = 300 * _i
    _sp += ["r+%d-r+%d:S" % (_a + 160, _a + 200), "r+%d-r+%d:%s" % (_a + 185, _a + 190, _d), "r+%d:A" % (_a + 195)]
_sp += ["r+1060-r+1200:L", "r+1110-r+1114:R", "r+1135-r+1139:D", "r+1160-r+1164:U", "r+1185:A"]
SCENES["t3_states"] = {"warp": ";".join(r for r, _ in _ST) + ";632", "base": "late", "keep": (1000, 1400), "input": [],
                       "env": {"LANDSTALKER_WARP_AT": "r+0,r+300,r+600,r+900", "LANDSTALKER_SPSIM": ",".join(_sp), "LANDSTALKER_DAYTIME": "21", "LANDSTALKER_DAYLEN": "100000"}}
# trailer 3 fixes after the first probes (2026-12-06): longer opening walk, the shrine mummies as the fight (they come to Nigel), overlays by window picture
_OPEN = [(150, "D"), (330, "L"), (385, "U"), (560, "R"), (640, "")]
SCENES["t3_open_o"].update(keep=(120, 900), input=_OPEN)
SCENES["t3_open_n"].update(keep=(120, 900), input=_OPEN)
SCENES["t3_coast"].pop("base")
SCENES["t3_fight"] = {"warp": "763", "base": "late", "keep": (100, 700),
                      "input": [(130, "DL"), (134, "")] + [(f, c) for k in range(14) for f, c in ((160 + 38 * k, "C"), (164 + 38 * k, ""))]}
SCENES["t3_qe"] = dict(SCENES["swords_n"], win=True)
SCENES["t3_states"]["win"] = True
for _n in ("t3_ws_texts", "t3_ws_names", "t3_ws_music"):
    SCENES[_n]["env"]["LANDSTALKER_WSSHOT_LANG"] = "en_tone"   # the workshop lists translations only (English = the ROM): the English (JP tone) page reads in English
SCENES["t3_bath"] = dict(_RP, rec="20261121_2208", keep=(8900, 9700))   # rec_20261120_0537 desyncs at frame 960 on the current build; 2208: room 101 at 9000..9720

# trailer 3, second cut (2026-12-06, user: 'too many repeats, too often Nigel walks into a wall or a person, use more recordings'): real play from the user's
# recordings, one stretch per room where Nigel moves at every checkpoint (harvest.py). HARVEST[rec] = [(room, first frame), ..]; each part = 360 frames.
# shoot.py harvest REC [REC..]: ONE replay per recording (LANDSTALKER_FFWD_RANGES = 4x between the parts), clips h_<room>.mp4
HLEN = 360
HARVEST = {   # from harvest.py --since 20261118 (the middle of each stretch; rec_20261117_1737 desyncs on the current build)
    "20261119_1209": [(5, 4560)],
    "20261119_2212": [(183, 2700), (185, 6960), (192, 9780), (195, 10740), (216, 12060), (220, 14100), (204, 33720)],
    "20261120_0918": [(592, 12540)],
    "20261121_2208": [(98, 8220), (83, 12180), (32, 36300)],
    "20261122_2223": [(657, 8880), (647, 17040)],
    "20261126_1957": [(737, 1440)],
    "20261128_1023": [(459, 6300), (458, 8220)],
    "20261128_2013": [(712, 2340), (468, 4320), (469, 5220), (481, 13500)],
    "20261128_2211": [(629, 7620)],
    "20261128_2215": [(611, 5640)],
    "20261129_0604": [(464, 5880), (465, 10440), (475, 14760), (755, 21060), (750, 27720), (759, 33000)],
    "20261129_0802": [(761, 7980), (776, 11280), (772, 14520), (777, 23760), (784, 30540)],
    "20261129_1043": [(82, 7440), (40, 8520), (50, 16440)],
    "20261202_0521": [(571, 9900), (566, 13860), (563, 17640), (560, 30540), (565, 33780)],
    "20261203_1853": [(564, 1980), (562, 4740), (568, 29640), (583, 36540)],
    "20261204_0722": [(425, 1440), (452, 5400), (445, 9900)],
    "20261205_2041": [(711, 9660)],
    "20261206_0637": [(252, 22440), (231, 36420), (235, 39960), (239, 43560), (241, 48240)],
    "20261206_1803": [(482, 1380), (726, 6720)],
    "20261206_1856": [(483, 2040), (490, 9480), (525, 12000)],
}
for _rec, _parts in HARVEST.items():
    for _room, _f in _parts:
        SCENES["h_%d" % _room] = dict(_RP, rec=_rec, keep=(_f, _f + HLEN - 1))
SCENES["_sync2208"] = dict(_RP, rec="20261121_2208", keep=(14500, 14500))   # sync test without fast forward
SCENES["_sync2208f"] = dict(SCENES["_sync2208"], env={"LANDSTALKER_FFWD_RANGES": "30-14400", "LANDSTALKER_SNDCLOCK": "0"})
# second cut: every room only once; the feature scenes leave Massan 632 (it was in 6 shots); the opening path turns BEFORE the walls (check.chk of the first shoot)
_OPEN2 = [(150, "D"), (330, "L"), (380, "U"), (495, "R"), (640, "")]
SCENES["t3_open_o"].update(input=_OPEN2)
SCENES["t3_open_n"].update(input=_OPEN2)
SCENES["t3_tlapse2"] = dict(SCENES["tlapse"], warp="424")
SCENES["t3_hud2_o"] = {"warp": "457", "keep": (120, 420), "input": [(150, "D"), (270, "")], "opts": {"hud": "0"}, "env": _day(11)}
SCENES["t3_hud2_n"] = dict(SCENES["t3_hud2_o"], opts={"hud": "1"})
SCENES["t3_sprint2"] = {"warp": "437", "keep": (120, 320), "input": [(150, "D"), (280, "")], "env": dict(_day(11), LANDSTALKER_SPRINTHOLD="r+150-r+280")}
SCENES["t3_friday2"] = dict(SCENES["friday"], warp="454", keep=(120, 420))
SCENES["t3_states2"] = dict(SCENES["t3_states"], warp="655;207;610;456")
_OPEN3 = [(150, "D"), (330, ""), (345, "U"), (500, "")]   # down and back on the same free path, then stand (the R leg left the room into 635)
SCENES["t3_open_o"].update(input=_OPEN3)
SCENES["t3_open_n"].update(input=_OPEN3)
SCENES["t3_hud2_o"].update(input=[(150, "D"), (240, "")])
SCENES["t3_hud2_n"].update(input=[(150, "D"), (240, "")])
for _n, _w, _d in (("a", "437", "R"), ("b", "437", "DL"), ("c", "458", "D"), ("d", "458", "R")):
    SCENES["t3_sprint_" + _n] = {"warp": _w, "keep": (120, 320), "input": [(150, _d), (280, "")], "env": dict(_day(11), LANDSTALKER_SPRINTHOLD="r+150-r+280")}
SCENES["t3_sprint2"] = dict(SCENES["t3_sprint_b"], input=[(150, "DL"), (230, "")], env=dict(_day(11), LANDSTALKER_SPRINTHOLD="r+150-r+230"))   # 437 down the path, stops at its end
SCENES["t3_hud2_o"].update(input=[(150, "D"), (205, "")])   # D past 205 reaches the exit to 637
SCENES["t3_hud2_n"].update(input=[(150, "D"), (205, "")])
SCENES["t3_open_o"].update(input=[(150, "D"), (330, ""), (345, "U"), (398, "")])   # the village woman blocks the way back at ~406
SCENES["t3_open_n"].update(input=[(150, "D"), (330, ""), (345, "U"), (398, "")])
HARVEST2 = {   # second round (2026-12-07): brighter outdoor rooms for the climax
    "20261121_2219": [(634, 5940), (631, 8640)],
    "20261127_1415": [(456, 1560), (451, 3780), (430, 5820)],
    "20261128_1649": [(484, 4260)],
    "20261128_2013": [(476, 8880)],
    "20261128_2215": [(443, 9060)],
    "20261201_2043": [(635, 10560)],
    "20261202_0521": [(638, 1740), (645, 2400), (556, 3540), (561, 19200)],
    "20261203_1853": [(567, 1080)],
    "20261204_1342": [(494, 1800), (543, 4200)],
    "20261205_2041": [(474, 4740), (721, 11580)],
    "20261206_0637": [(229, 12720)],
    "20261206_0959": [(470, 2700), (472, 4260), (517, 24600), (478, 26280)],
    "20261206_1856": [(488, 14280)],
}
for _rec, _parts in HARVEST2.items():
    for _room, _f in _parts:
        SCENES["h_%d" % _room] = dict(_RP, rec=_rec, keep=(_f, _f + HLEN - 1))
SCENES["t3_tl_a"] = dict(SCENES["tlapse"], warp="424:28,37")   # 424's centre cell is the big tree's top (user: Nigel stands on the tree)
SCENES["t3_tl_b"] = dict(SCENES["tlapse"], warp="424:21,39")
SCENES["t3_tlapse3"] = dict(SCENES["t3_tl_b"])   # time lapse: Nigel on the grass beside the big tree of 424
# sword light at night at a rock wall (user 2026-12-07: the shrine fight did not show the glow); probes
_SW = [(f, c) for k in range(10) for f, c in ((160 + 40 * k, "C"), (164 + 40 * k, ""))]
for _n, _w in (("a", "465"), ("b", "437"), ("c", "489"), ("d", "447")):
    SCENES["t3_swr_" + _n] = {"warp": _w, "keep": (120, 560), "input": list(_SW), "env": _day(23)}
SCENES["t3_swr_a_o"] = dict(SCENES["t3_swr_a"], opts={"lighting": "0"})   # trailer 3 H (2026-12-08): the same swings with Lighting off = the original, for the off / on wipe
# trailer 3 F (2026-12-07, user: 'SUN SHADOWS IN REAL 3D shows hardly any shadow' = Massan 611 at noon): low sun, long shadows; probes
for _n, _w, _h in (("a", "592:22,38", 17.6), ("b", "632:30,40", 7.6), ("c", "424:21,39", 17.6), ("d", "610", 8.0)):
    SCENES["t3_sh_" + _n] = {"warp": _w, "keep": (120, 400), "input": [(150, "R"), (260, "")], "env": _day(_h)}
for _n in ("a", "b", "c", "d"):
    SCENES["t3_sh_%s_o" % _n] = dict(SCENES["t3_sh_" + _n], opts={"lighting": "0"})
# trailer 3 F: Mod Workshop demo = renaming Nigel on the Names page while typing (LANDSTALKER_WSSHOT_EDIT=1: nothing is saved, the real Mods folder stays untouched)
for _k, _t in enumerate(("H", "He", "Her", "Hero")):
    SCENES["t3_ws_type%d" % _k] = dict(SCENES["t3_ws_names"], env=dict(SCENES["t3_ws_names"]["env"], LANDSTALKER_WSSHOT_SEL="0", LANDSTALKER_WSSHOT_TYPE=_t, LANDSTALKER_WSSHOT_EDIT="1"))
# trailer 3 F (user: option 1): SUN SHADOWS as a light off / on wipe in the Mercator castle court 32 (the tall tower)
SCENES["t3_shw_n"] = {"warp": "32", "keep": (120, 420), "input": [(150, "DL"), (230, "")], "env": _day(12)}
SCENES["t3_shw_o"] = dict(SCENES["t3_shw_n"], opts={"lighting": "0"})
SCENES["t3_shw_n"].update(base="late", input=[(150, "D"), (260, "")])   # the "now" base has Lighting off in its option files
SCENES["t3_shw_o"] = dict(SCENES["t3_shw_n"], opts={"lighting": "0"})
for _n, _w in (("p1", "32:38,42"), ("p2", "32:35,45"), ("p3", "32:40,40")):
    SCENES["t3_shw_" + _n] = dict(SCENES["t3_shw_n"], warp=_w, input=[(150, "U"), (260, "")])
SCENES["t3_shw_n"] = dict(SCENES["t3_shw_p2"])   # 32:35,45 walking -X to the tower (35,33 at rel 246): no wall pushing, tree / crate / tower shadows on the cobbles
SCENES["t3_shw_o"] = dict(SCENES["t3_shw_n"], opts={"lighting": "0"})
# trailer 3 F (user chose option 2): REAL 3D SHADOWS at night = the sword glow throws moving tree shadows while Nigel walks; probes
SCENES["t3_shn_a"] = {"warp": "437", "keep": (120, 420), "input": [(150, "DL"), (230, "")], "env": _day(23)}
SCENES["t3_shn_b"] = {"warp": "437", "keep": (120, 420), "input": [(150, "R"), (260, "")], "env": _day(23)}
SCENES["t3_shn_c"] = {"warp": "447", "keep": (120, 420), "input": [(150, "UR"), (260, "")], "env": _day(23)}
for _n in ("t3_dungeon", "t3_shrine", "t3_inn"):
    SCENES[_n + "_o"] = dict(SCENES[_n], opts={"lighting": "0"})
