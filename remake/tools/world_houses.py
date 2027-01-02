#!/usr/bin/env python3
"""world_houses.py: the doors of the houses an own world can have (godot/worlds/houses.json), read from our room files (rooms/out<N>.json).
For every house model of godot/worlds/things.json (Houses, Large buildings) the door of the same model on the island: where it lies from the
model's foot (units, in the model's own turn), the way out, how much higher than the foot, and the room behind it (godot/rooms/room<N>.json).
A door belongs to the nearest house model of its room (at most 100 units from its foot, on the level of the foot: checked in pictures 2027-01-02) (the same model stands in
several towns: every room behind the same door is kept, the first is the one a new house gets).  Run it again when a room or things.json changes.
"""
import json, glob, math, os
R = os.path.join(os.path.dirname(__file__), '..')
things = json.load(open(os.path.join(R, 'godot/worlds/things.json')))
models = {q[1]: q[0] for k in ['Houses', 'Large buildings'] for q in things[k]}
found = {}
for f in sorted(glob.glob(os.path.join(R, 'rooms/out*.json'))):
    d = json.load(open(f))
    its = [i for i in d.get('items', []) if isinstance(i[0], str) and i[0] in models]
    for h in d.get('houses', []):
        room = int(h['room'])
        if room == 592 or not its or not os.path.exists(os.path.join(R, 'godot/rooms/room%d.json' % room)): continue
        cx, cy = h['cell'][0] * 16 + 8, h['cell'][1] * 16 + 8
        i = min(its, key=lambda i: (i[1] - cx) ** 2 + (i[2] - cy) ** 2)
        far = math.hypot(i[1] - cx, i[2] - cy)
        if far > 100 or h['z'] != i[3]: continue      # farther: the door of another house (Destel D got that of 733); higher than the foot: the stairs are part of the model and shut (castle front, storehouse of the docks)
        a = math.radians(i[4]); wx, wy = cx - i[1], cy - i[2]; dx, dy = h['dir']
        door = [round(wx * math.cos(a) - wy * math.sin(a)), round(wx * math.sin(a) + wy * math.cos(a))]
        way = [round(dx * math.cos(a) - dy * math.sin(a)), round(dx * math.sin(a) + dy * math.cos(a))]
        found.setdefault(i[0], []).append({"door": door, "out": way, "up": int(h['z'] - i[3]), "room": room, "far": round(far)})
out = {}
for m, l in found.items():
    l.sort(key=lambda e: e['far'])
    best = l[0]
    out[m] = {"door": best['door'], "out": best['out'], "up": best['up'], "rooms": [e['room'] for e in l if e['door'] == best['door'] and e['out'] == best['out'] and e['up'] == best['up']]}
json.dump({"about": "made by remake/tools/world_houses.py: house model -> its door (units from the foot, in the model's turn), the way out, how much higher than the foot, the rooms behind that door on the island (the first for a new house)", "houses": out},
          open(os.path.join(R, 'godot/worlds/houses.json'), 'w'), indent=0)
for m in models: print('%-18s %s' % (models[m], out.get(m, '-')))
