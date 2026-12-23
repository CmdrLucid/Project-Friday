#!/usr/bin/env python3
"""story_rooms.py -> ~/.landstalker_remake/assets/rooms/story.json (LOCAL, read from the user's ROM, never in git): what the first chapter changes in rooms the remake already has (broken bridge of Massan ..
Fara's rescue): people that come and go with the story flags, their behaviour programs, and what everybody says at each stage of the story.   Read by godot/acts.gd (_setup_story).
  room -> things   people played by their program (as in dungeon_room.py)      hide   story rules [entity, [[byte, bit, wanted] ..], from here on]
          spots    place of every person of the room by number, so that the people the room already has can be hidden      talk   {stage: {dialogue number: {lines, yes, no ..}}}, only where it changes"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dungeon_room as D, room_talk
ACTORS = {424: [0], 425: [0, 2, 3, 4], 592: [8], 601: range(9), 602: [0, 1, 2], 603: range(5), 433: [0, 1]}      # who is played by his program; the others stay as the room has them
ROOMS = [424, 425, 592, 593, 594, 595, 596, 597, 598, 599, 600, 601, 602, 603, 604, 605, 606, 607, 433, 180, 28]
o = {}
for r in ROOMS:
    T = D.things(r) if r not in (180, 28) else []; talk = {}; last = None
    for st in range(6):
        q = {str(k): {a: b for a, b in v.items() if a in ("lines", "yes", "no", "again")} for k, v in room_talk.read(D.rom, r, st).items()}
        if q != last: talk[str(st)] = q; last = q
    o[str(r)] = dict(things=[t for t in T if t["i"] in ACTORS.get(r, [])], hide=D.rules(r)[0], spots={str(t["i"]): [t["x"], t["y"]] for t in T}, talk=talk)
p = os.path.expanduser("~/.landstalker_remake/assets/rooms/story.json"); json.dump(o, open(p, "w")); print("story_rooms: %d rooms -> %s" % (len(o), p))
