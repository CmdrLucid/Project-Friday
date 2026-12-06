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
