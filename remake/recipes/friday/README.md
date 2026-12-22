# Friday

Nigel's companion, built from code in Blender 5.2 (user 2026-12-22). References: the user's concept art and sprite graphic 99 (entity type 97, six flying frames, `SpriteGfxIdxLookup` $01ABF2 holds pairs of graphic, type).

| Script | Input | Output (`~/.landstalker_remake/assets/`) |
| --- | --- | --- |
| model01.py | factory startup | friday/model01/Friday.blend |
| anim01.py | friday/model01/Friday.blend | friday/anim01/Friday.blend, Friday.glb |
| ../nigel/idle01.py | nigel_study/look01/Nigel.blend | nigel_study/idle01/ (Nigel.blend, Nigel.glb, SlashArc.glb) |

- Rules by the user: she does NOT fly beside Nigel all the time. Normally only her tail hangs out of the backpack. She flies for certain actions later (hint, healing, story). Whenever she is outside, the tail on the pack must be hidden (`FridayTail` in Nigel's model).
- Look (second round, user 2026-12-22): the first face was flat and only angry, a second one had hollow cheeks. Now full young cheeks, real eyeballs with lids, one raised brow, a lopsided laugh with two fangs. Colours after five drawings by the user and the ROM sprite: violet-black hair, green sash, leg warmers and inner side of the wings.
- Nigel's Idle (8 seconds): the tail slips into the pack. Like a child at a railing (user) she first feels for the edge with one hand, then the other, pulls herself up until the eyes look over it, slips, comes up again and grins over the edge. Nigel turns his head, she winks and waves with her fingers, drops, the fingers go last, the tail comes back. The marks, her seat and the measured edge are in `peek_times.py`, shared by both recipes and copied to the PEEK constants in `godot/massan.gd`.
- Meshes: `Friday` (skin, face, hair, bodice), `Friday legs` (with the skirt), `Friday wings`, `Friday tail`. In the pack only the first one is shown, scaled by 0.62.
- Shape keys: `Blink.L`, `Blink.R`, `Ears back` (tucked in for the pack: ears against the hair, horns shorter, otherwise they cut through the flap). Nigel's `Flap lift` also moves the lining, the wall and the piping of the bag out of her way.
- Clips: `Fly` (loop, 48 passes, not used in the game yet) and `Peek` (480 passes, runs in step with Nigel's Idle).
- Full size 11 units to the top of the hair, Nigel has 31.7.
