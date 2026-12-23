# Friday

Nigel's companion, built from code in Blender 5.2 (user 2026-12-22). References: the user's concept art and sprite graphic 99 (entity type 97, six flying frames, `SpriteGfxIdxLookup` $01ABF2 holds pairs of graphic, type).

| Script | Input | Output (`~/.landstalker_remake/assets/`) |
| --- | --- | --- |
| model01.py | factory startup | friday/model01/Friday.blend |
| anim01.py | friday/model01/Friday.blend | friday/anim01/Friday.blend, Friday.glb |
| **model02.py** (Codex) | factory startup | friday/model02/Friday.blend + the static game GLB |
| **anim02.py** | friday/model02/Friday.blend | friday/anim02/Friday.blend, Friday.glb (loaded by the game) |
| **flap.py** | nigel_study/idle01/Nigel.blend + anim02 | friday/anim02/flap.json (how far her head pushes the flap up) |
| ../nigel/idle01.py | nigel_study/look01/Nigel.blend | nigel_study/idle01/ (Nigel.blend, Nigel.glb, SlashArc.glb) |

- Rules by the user: she does NOT fly beside Nigel all the time. Normally only her tail hangs out of the backpack. She flies for certain actions later (hint, healing, story). Whenever she is outside, the tail on the pack must be hidden (`FridayTail` in Nigel's model).
- Look (second round, user 2026-12-22): the first face was flat and only angry, a second one had hollow cheeks. Now full young cheeks, real eyeballs with lids, one raised brow, a lopsided laugh with two fangs. Colours after five drawings by the user and the ROM sprite: violet-black hair, green sash, leg warmers and inner side of the wings.
- Nigel's Idle (8 seconds): the tail slips into the pack. Like a child at a railing (user) she first feels for the edge with one hand, then the other, pulls herself up until the eyes look over it, slips, comes up again and grins over the edge. Nigel turns his head, she winks and waves with her fingers, drops, the fingers go last, the tail comes back. The marks, her seat and the measured edge are in `peek_times.py`, shared by both recipes and copied to the PEEK constants in `godot/massan.gd`.
- Meshes: `Friday` (skin, face, hair, bodice), `Friday legs` (with the skirt), `Friday wings`, `Friday tail`. In the pack only the first one is shown, scaled by 0.62.
- Shape keys: `Blink.L`, `Blink.R`, `Ears back` (tucked in for the pack: ears against the hair, horns shorter, otherwise they cut through the flap). Nigel's `Flap lift` also moves the lining, the wall and the piping of the bag out of her way.
- Clips: `Fly` (loop, 48 passes, not used in the game yet) and `Peek` (480 passes, runs in step with Nigel's Idle).
- Full size 11 units to the top of the hair, Nigel has 31.7.

## The valid figure since 2026-12-22: model02 (Codex) + anim02

- User: 'am Friday-Modell von Codex wuerde ich nichts mehr aendern ... einfach nur die Bewegungen und das Blinzeln ergaenzen'. So `anim02.py` adds only bones, the shape keys `Blink.L` / `Blink.R` and the clips `Fly` / `Out` / `Peek`; it stops if one point of the rest shape differs from model02. model01 / anim01 are history (their seat numbers are now inside anim01).
- model02 consists of separate pieces, `rule()` gives each piece its bones by group, size and place. A new model02 with other pieces fails at the `eye pieces` check first.
- Blink: the eyes are patches lying on the skin. The key pushes them and the upper lash down to 16 % above the lower lid, the skin behind is the closed lid. No extra geometry.
- Ears and hanging hair have own bones (`Ear.L/.R`, `Lock.L/.R` = side locks, `Hair` = back), no shape key 'Ears back' any more. In the pack the ears lie back and the side locks fall into the bag.
- **The mouth of the pack** (user 2026-12-22: arms and head came through the SIDE of the pack; 'warum misst du die Oeffnung nicht?'). The bag of look01 is a stack of closed cushions without any opening, and the old 'edge' was the top of the side pocket. Now `../nigel/idle01.py` builds one: with `Flap lift` the cushions sink away inside `MOUTH` (peek_times.py), the own mesh `Pack mouth` shows collar, rolled lip, dark inside, a leather panel on Nigel's side and a curtain against daylight. The lip stands still, only the cushions sink (own property `Mouth`), once at the start and once at the end; before (user: 'flackert') the pack opened and closed three times in one Idle. The flap (`Flap`) stops below Nigel's collar. When Nigel walks off in the middle, `_pose_friday` in massan.gd keeps the pack open until she is down and then closes it softly. Closed, everything lies hidden under the lining, the pack looks as before.
- Her wrists lie on that lip (`RIM`), the fingers bend down outside, the head is behind it. All numbers come from `MOUTH` / `lip_z`; move the mouth and she moves along (HIP by hand). PEEK_* in `godot/massan.gd` are copies.
- One size everywhere, 0.76 (peek, crawl, flight); the body leans back 20 degrees from the neck down (`LEAN`), the head stays upright; when she hides, the hips move up under the chest (`tuck`), else they stick out of the bottom.
- `tools/game_figures.py` keeps `Pack mouth` whole and gives the flap 900 + 600 triangles.
- Fly: the wing arms may only come up to about 4 degrees above rest, else they cut the hair; the outer sails carry the beat.
- The tail on the pack (`FridayTail` in Nigel's model) is her own tail since 2026-12-22 (`own_tail` in `../nigel/idle01.py`): the mesh of model02 in size `SCALE`, laid along the bones of the hanging tail; only the inner end is cut off. Before it was a separate part, 60 .. 70 % thicker (user saw it). `tools/game_figures.py` keeps it whole BY MESH NAME: a leftover old mesh turned it into `FridayTail.001` and it was thinned to a ribbon.
- **The way home is HEAD FIRST** (user 2026-12-23: 'mehr Sinn machen, sie fliegt mit dem Kopf voraus rein und dann bleibt der Schwanz auch gleich heraushaengend'; before, clip In backed in feet first and the tail had to come out again after 80 passes). In = 118 passes in the space of `SEAT_IN` (her seat turned by half a circle): 0..26 carried, hands on the lip, head under the flap, in up to the belly, stuck and kicking (passes 70..90), slides in, feet last.
  - The tail is laid from its TIP backwards along `TAIL_WAY` (read from `godot/massan.gd`), so it ends exactly like `FridayTail` on the pack (arrow 0.03 units beside it) and the game swaps the two unseen. Change `TAIL_WAY` / `TAIL_TWIST` -> run anim02.py again. anim02.py therefore needs `nigel_study/idle01/Nigel.blend`.
  - Folded wings are 0.58 of their size (scale keys of `Wing.L/.R`), else they cut the flap; `_flyer_clip` resets the bones when the clip changes.
  - From pass 100 (`IN_DEEP`) only legs and tail are drawn, the head would come out of the bottom of the bag.
