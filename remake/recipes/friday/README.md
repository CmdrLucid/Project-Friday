# Friday

Nigel's companion, built from code in Blender 5.2 (user 2026-12-22). References: the user's concept art and sprite graphic 99 (entity type 97, six flying frames, `SpriteGfxIdxLookup` $01ABF2 holds pairs of graphic, type).

| Script | Input | Output (`~/.landstalker_remake/assets/`) |
| --- | --- | --- |
| model01.py | factory startup | friday/model01/Friday.blend |
| anim01.py | friday/model01/Friday.blend | friday/anim01/Friday.blend, Friday.glb |
| ../nigel/idle01.py | nigel_study/look01/Nigel.blend | nigel_study/idle01/ (Nigel.blend, Nigel.glb, SlashArc.glb) |

- Rules by the user: she does NOT fly beside Nigel all the time. Normally only her tail hangs out of the backpack. She flies for certain actions later (hint, healing, story). Whenever she is outside, the tail on the pack must be hidden (`FridayTail` in Nigel's model).
- Nigel's Idle (8 seconds): the tail slips into the pack, she looks out of the gap, holds on to the edge, Nigel turns his head, she waves and ducks away, the tail comes back. The marks and her seat are in `peek_times.py`, shared by both recipes and copied to the PEEK constants in `godot/massan.gd`.
- Meshes: `Friday` (skin, face, hair, bodice), `Friday legs` (with the skirt), `Friday wings`, `Friday tail`. In the pack only the first one is shown, scaled by 0.62.
- Clips: `Fly` (loop, 48 passes, not used in the game yet) and `Peek` (480 passes, runs in step with Nigel's Idle). Shape key `Blink`.
- Full size 11 units to the top of the hair, Nigel has 31.7.
