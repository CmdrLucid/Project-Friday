#!/usr/bin/env python3
"""story_rooms.py -> ~/.landstalker_remake/assets/rooms/story.json (LOCAL, read from the user's ROM, never in git): what the story changes in rooms the remake already has: people that come and go with the story
flags, their behaviour programs, and what everybody says at each stage of the story.   Read by godot/acts.gd (_setup_story, _story_talk).
  room -> things   people (and the rocks of 449) played by their program (as in dungeon_room.py)      hide   story rules [entity, [[byte, bit, wanted] ..], from here on]
          spots    place of every person of the room by number, so that the people the room already has can be hidden
          talk     {stage: {dialogue number: {lines, yes, no, act, item, once = flags this talk sets, alt = [[flags], entry that holds once they are set]}}}, only stages where it changes.  ALL built rooms, all
                   30 stages of the original (user 2026-12-24: 'Beachte auch, wie sich die Texte der Bewohner je nach Story Flag aendern'): later chapters only have to set their flags
  stages           [flag, stage] of the original, highest first (GetFlagProgress, scriptflagcheck.asm)"""
import glob, json, os, re, sys
if os.environ.get("PYTHONHASHSEED") != "0": os.environ["PYTHONHASHSEED"] = "0"; os.execv(sys.executable, [sys.executable] + sys.argv)      # same result on every machine: the order of sets of text depends on this seed (found 2026-12-25: one cell of 636 changed from run to run)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dungeon_room as D, furnish, room_talk
HERE = os.path.dirname(os.path.abspath(__file__)); LOCAL = os.path.join((os.environ.get("LANDSTALKER_REMAKE_ASSETS") or os.path.expanduser("~/.landstalker_remake/assets")), "rooms/")
ACTORS = {424: [0], 425: [0, 2, 3, 4], 592: [8], 601: range(9), 602: [0, 1, 2, 3], 603: range(5), 433: [0, 1], 449: range(7),
          680: [3], 707: [0, 1], 708: [0], 710: [0, 1], 55: [6], 51: [0, 11], 59: [8], 86: [3], 94: [1], 97: [0, 1, 2], 98: [0, 1, 2], 100: [0, 1, 2], 101: [0], 85: range(10), 83: [0, 1, 2], 52: [0], 56: [2, 6], 60: [2]}      # who is played by his program; the others stay as the room has them
# the outdoor rooms of Mercator (user 2026-12-26): everybody comes from the version of the room the story asks for (table $00A3D8, godot/mercator.gd VERSIONS); all versions share the list of speakers of the first
VERSIONS = {630: [631, 632], 633: [634, 635], 641: [642, 643, 644]}; BASE = {v: r for r, V in VERSIONS.items() for v in V}
OUT_NEW = {454, 475, 638} | set(VERSIONS) | set(BASE)
for r_ in [454, 475, 638] + list(VERSIONS) + list(BASE): ACTORS[r_] = [8, 10] if r_ == 475 else range(16)
# area verla (lib/areas/verla.md): the pier of Mercator with the ship (493: 494 once the lighthouse is lit again, 496 without the ship), the ship on its way (497, 495), Verla under the soldiers / freed (711 / 712), the shore
_V = {493: [494, 496], 711: [712]}; VERSIONS.update(_V); _B = {v: r for r, V in _V.items() for v in V}; BASE.update(_B); OUT_NEW |= set(_V) | set(_B) | {495, 497}
_H = {n + 1: n for n in (713, 715, 717, 719, 722, 724)}; BASE.update(_H); ACTORS[723] = range(3)      # its houses once the town is free; 723: the present for him
for r_ in [495, 497] + list(_V) + list(_B): ACTORS[r_] = range(16)
# rooms under the open sky whose things (platforms, crates, balls, switches) and people play by the programs of the original: "story" in remake/rooms/land_<area>.json (godot/areas/out_ost.gd _story_thing)
# Ryuma while the Sun Stone is stolen (611), the lantern of its lighthouse without it and with it again (628, 629: the keeper's scene, castle.gd _lantern)
BASE.update({611: 610, 628: 627, 629: 627}); OUT_NEW.add(611); ACTORS.update({611: range(16), 628: [0], 629: [0]})
LAND_STORY = sorted({int(n) for f in glob.glob(os.path.join(HERE, "..", "rooms", "land_*.json")) for n in json.load(open(f)).get("story", [])}); OUT_NEW |= set(LAND_STORY); ACTORS.update({r_: range(16) for r_ in LAND_STORY})
DESTEL = [488, 525, 726, 486, 492, 730, 731, 735]; ACTORS.update({488: range(1, 11), 525: range(10), 726: range(6), 486: [1], 492: [2, 3]})      # the duke on his rafts, the village, Zak (godot/areas/out_destel.gd)
ACTORS[480] = range(5)      # Helga and her dog, the two after her end (area tibor)
PLAYED = DESTEL + [611, 628, 629, 454, 475, 638, 495, 497, 723] + list(VERSIONS) + list(BASE) + [32, 424, 425, 592, 593, 594, 595, 596, 597, 598, 599, 600, 601, 602, 603, 604, 605, 606, 607, 433, 449, 680, 707, 708, 710, 55, 51, 59, 86, 94, 97, 98, 100, 101, 85, 83, 52, 53, 54, 56, 57, 58, 60, 61, 62, 685, 480] + LAND_STORY      # people come and go here
ROOMS = sorted(set(PLAYED) | set(_H) | {180, 28} | {int(re.search(r"(\d+)\.json", f)[1]) for f in glob.glob(os.path.join(HERE, "..", "godot", "rooms", "room*.json")) + glob.glob(LOCAL + "out*.json")})
ACTS = {13, 41, 250, 209, 210, 221, 223} | set(range(56, 102))      # scenes the remake has: the voyage to Verla (209, 210), the girl there (223); the landslide; Madame Yard's, the castle and its banquet (godot/castle.gd)
ACT = 13                                                                       # the one scene that begins with a talk (449, the landslide)

def stages():
    """the list of flag words behind the first call in GetFlagProgress: word flag, byte stage, byte 0"""
    a = room_talk.Talk(D.rom); w = a.w; p = next(q for q in range(0x25000, 0x26000, 2) if w(q) == 0x139 and w(q + 2) == 0x1F00); out = []
    while w(p) != 0xFFFF: out.append(["%d.%d" % (w(p) >> 3, w(p) & 7), w(p + 2) >> 8]); p += 4
    return out

def clean(e):
    """a talk that only starts a scene we do not have: what is said afterwards"""
    if e["lines"] or ACTS & set(e.get("act", [])): return e
    for F, v in e.get("alt", []):
        if F == e.get("once") and v["lines"]: return v
    return None

def hidden(r, T):
    """acts.gd takes a rule for one entity only; the rooms of Destel get 'this one and all after it' ($40.7 in 488: the duke, his men, the rafts) as one rule each"""
    H = D.rules(r)[0]
    return H if r not in DESTEL else [[i, F, False] for e, F, rest in H for i in ([t["i"] for t in T if t["i"] >= e] if rest else [e])]

def main():
    global ROOMS, PLAYED
    o = {}; area = sys.argv[sys.argv.index("--area") + 1] if "--area" in sys.argv else None
    if area:                                             # only the rooms of one area -> story_<area>.json (lib/areas)
        import areas; ROOMS = PLAYED = areas.ROOMS[area]; ACTORS.update(areas.of(ROOMS[0]).ACTORS); ROOMS = PLAYED = ROOMS + getattr(areas.of(ROOMS[0]), "ALSO", []); getattr(areas.of(ROOMS[0]), "story", lambda g: None)(globals())      # ALSO: rooms of the land around where the story of the area plays
    for r in ROOMS:
        talk = {}; last = None; own = furnish.SAYS.get(r, {})
        for st in range(32):
            q = {str(k): c for k, c in ((k, clean(v)) for k, v in room_talk.variants(D.rom, BASE.get(r, r), st).items()) if c and k not in own}
            if q != last: talk[str(st)] = q; last = q
        if r not in PLAYED and r not in (180, 28) and len(talk) < 2 and not any("alt" in v for q in talk.values() for v in q.values()): continue      # always the same words
        T = [t for t in D.things(r) if r not in OUT_NEW or t["type"] not in (192, 169, 75, 18, 41, 120, 101, 102) and (t["type"] != 22 or r in LAND_STORY) and not (r in LAND_STORY and t["foe"] and t["type"] not in (73, 74))] if r in PLAYED else []      # 192: the wares of the merchant at the harbour, still missing
        o[str(r)] = dict(things=[t for t in T if t["i"] in ACTORS.get(r, [])], hide=hidden(r, T) if r in PLAYED else [], spots={str(t["i"]): [t["x"], t["y"]] for t in T}, talk=talk)
    o["stages"] = stages(); p = LOCAL + ("story_%s.json" % area if area else "story.json"); json.dump(o, open(p, "w")); print("story_rooms: %d rooms, %d stages -> %s (%d KB)" % (len(o) - 1, len(o["stages"]), p, os.path.getsize(p) // 1024))
if __name__ == "__main__": main()
