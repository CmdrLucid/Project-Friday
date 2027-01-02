# remake/godot - Godot front end (step 1: model viewer, 2026-12-20)

Start on the Deck (Godot 4.7.2 in `~/.local/bin/godot`):

    cd ~/ProjectL/remake/godot && godot --path .

- Shows the finished style-C models on a meadow: Massan house, Massan villagers (bear, woman, child), Nigel with his 16 clips. Warm sun, soft shadows, AO, a little depth of field. No game link yet (step 3 of the plan in `remake/README.md`).
- Controls: right stick / mouse drag = turn the camera freely, L2 / R2 or wheel = zoom, left stick / WASD = move, A / Space = Nigel's next clip, B / Backspace = previous, Start / Esc = quit.
- Models are read at run time from `$LANDSTALKER_REMAKE_ASSETS` or `~/.landstalker_remake/assets`. The finished game models are in git (`remake/models/`, `python3 remake/tools/game_models.py install`); the terrain (`recipes/massan_terrain.py`, `massan_steps.py`), room data and sounds are built locally from the user's ROM. Godot caches each GLB separately in `~/.landstalker_remake/godot_cache` and rebuilds the scene when the GLB is newer.
- Layout (which model where): `LAYOUT` at the top of `main.gd`.
- Test aid: `LANDSTALKER_GODOT_SHOT=<file.png>[,frames[,yaw[,pitch[,dist[,clip]]]]]` renders, saves one picture and quits. A window that is not visible runs at about 1 frame per second (compositor throttling), so keep `frames` small (5..10).
- Jump blending (2026-12-21). Keep the player's `speed_scale` at 1.0 and set only the current clip's custom speed to zero with `play("Jump", 0.055, 0.0)`. Seeking the clip then works while the mixer advances the takeoff blend. Freezing the whole player also freezes the blend.
- Known: glb files exported from procedural Blender materials (e.g. `massan_house_vc`) arrive white; their materials must be baked to textures before export (open point).

## Massan playable (step 2, 2026-12-21)

`massan.tscn` / `massan.gd` (extends `main.gd`, reuses its loader, distance models and light) builds room 592 from the local asset layout `massan_square/MassanTerrain.json` (written by `recipes/massan_terrain.py`: houses A..G, pines, shrubs with hedge joins, palisade, statue) plus `MassanPlateau` (including the south bank at x 352 / y 592) and `MassanRidge` (western cliff and cave). Nigel (detailed game version) walks on the ORIGINAL height map: `tools/room_cells.py 592` writes `~/.landstalker_remake/assets/rooms/room592_cells.json` from the user's ROM (local only). Walk rules (user 2026-12-21 + ROM): 15 x 15 box, 1.5 units per pass (60 passes per second), NO step up while walking (the small stairs need a jump), the jump rises by `JumpAcceleration $00400C` (12 passes, 28 units) and falls by `FallAcceleration $0032B4`; blocked cells are columns of their height, entered only from the air or from another blocked cell (bush tops can be jumped on, houses / cliffs are too high). Nigel is drawn between the last two logic passes (smooth at any frame rate); the Jump clip retains the toe push and impact flexion after removing only its baked flight; the sword trail is the approved Blender 'Wide arc' (`recipes/nigel/slash_arc_export.py` -> `game/near/nigel_study/shoulder02/SlashArc.glb`, shape keys driven by the Slash clip time, materials re-made as a shader from `slash05.py`). Sound: the room's music piece from the game's `Mods/music/music.json` (piece 1 = Bustling Street, user 2026-12-21; `LANDSTALKER_GODOT_MODS` = other Mods folder), the original sword swing $51 and landing $5E (no jump sound, user) recorded by `tools/game_sounds.py` into `sounds/` (local only). People (2026-12-21): the room's sprite records from the ROM (`room_cells.py` adds them as `entities`) at their original cells and directions: male bears (type 2) as the unarmed villager, the one with behaviour 46 as the spear watchman walking up and down before the south exit, the woman (type 71) in ochre; behaviour 0 stands, 1 / 121 strolls within two cells of its place (stand-in, the original behaviour scripts are not read yet); people block Nigel. The [hen and dog](#massan-animals) have their own animations. The chest and the two sacred trees before the cave have no model yet. Massan uses NO distance models (user: they pop up when walking closer; `LANDSTALKER_GODOT_DETAIL=auto` brings them back). The sword sound starts with the visible cut (Slash frame 15), not at the button press. Jump measured in the original (replay massan.txt + a jump, `--ram-dump`): z 16 -> 44 in 11 passes, 1 pass at the top, the same way down (23 passes). In this scene the integrator takes 12 ticks up and 12 down over level ground. Talking (2026-12-21): X / Y (keys T / Enter) in front of a person; the first-visit lines of the US script (speakers of room 592 from `RoomDialogueTable $0256D6`, scripts in the disassembly `code/script/en/characters`, progress 0) in English (JP tone) from `landstalker/lang/en_tone.json` with `names.json`; a modern box in the original purple (#482490 from CRAM, 78 % opaque), one character per pass, the original speech blip $48 (`SpriteIdToTalkSfx $0290CA`) on every 2nd character, the woman's Yes / No question. Speed 1.5 units per pass (user: the original 2.0 from the RAM dumps is too fast for the 3D figure, 1.3 a little slow); the Run clip (run03) travels 20 units per 16 animation frames. At 1.5 units per pass Godot plays it at 1.2x, scaled by the stick magnitude. The text box wraps the text itself (the original line breaks were made for its narrow box). The palisade gap behind the inn (north row cells 16..19) is closed (user; walls in the walk data). The separate `SouthBank` study stays out of the scene to avoid overlapping terrain. Doors only show a line in the help text (no interiors, people or game logic yet).

    ~/Project-Friday-Test/hdvenv/bin/python -B remake/tools/game_sounds.py      # once: sword / landing sounds from the user's build + ROM
    flatpak run --command=blender org.blender.Blender -b ~/.landstalker_remake/assets/nigel_study/shoulder02/Nigel.blend --python "$PWD/remake/recipes/nigel/slash_arc_export.py"   # once: sword trail
    ~/Project-Friday-Test/Massan_Godot.sh          # writes the cells file once, then starts the scene
    godot --path remake/godot res://massan.tscn    # same, by hand

Controls: left stick / WASD walk (camera relative), A / Space jump, X / F sword, right stick / mouse drag camera (Options > Freecam off = standard: view of the original, to be turned and zoomed out (never nearer); on: tilt and zoom too; LANDSTALKER_GODOT_FREECAM=0/1 in tests), Q E turn, L1 R1 / wheel zoom, Select / H help, Start / Esc quit. Test aids: `LANDSTALKER_GODOT_SHOT=<png>,passes,yaw,pitch,dist` (picture after the input script), `LANDSTALKER_GODOT_INPUT="passes:mx:my:button;..."` (scripted stick, button 1 = jump, 2 = sword; prints the position after each part; with a SHOT one logic pass per drawn frame), `LANDSTALKER_GODOT_START=x,y` (start cell).

### Idle with Friday (2026-12-22, review open)

After 7 seconds without input (`idle_wait`), later every 10 to 18 seconds, Nigel plays Idle and Friday looks out of the backpack. She hangs on the Pack bone (`_setup_friday`), her clip Peek follows the time of Idle. Any input ends it: she ducks within ten passes, the tail and the flap go back. Test aid: `LANDSTALKER_GODOT_IDLE=20` starts it after 20 passes. Recipes and rules: `../recipes/friday/README.md`.

### Nigel's new moves and look in Massan (2026-12-21, review open)

`massan.gd` loads `game/near/nigel_study/charm01/Nigel.glb` and `SlashArc.glb` (build: `recipes/nigel/moves01.py`, `look01.py`, `idle01.py`, `charm01.py`, then `tools/game_figures.py`, then copy `SlashArc.glb` next to the game GLB). The older `shoulder02` game files stay for the viewer.

- Run: 30 units per footfall in 20 passes, plays 1:1 at full stick (run03: 20 units).
- Jump out of a run: LeapL or LeapR, chosen by the leg that swings through next. Pass 36 of a leap is the contact pose of Run, so Nigel runs on without a break. Jump stays for standing jumps and stationary landings.
- X starts a full-strength slash. Swing timing (2026-12-30) follows the reference game. Pass 1 plays the sound, 5 through 19 can hit, 20 ends the stroke. Each enemy can be struck once. The next stroke can start on pass 21. The three-cut chain is retired. The old clips remain available to the menu and other characters.
- `swing_tick` counts game passes. `_swing_pose` maps them to the Slash clip, with or without the draw. `cut_f` continues through the cosmetic return to the scabbard. During a jump, `_overlay` puts the slash above the moving hips and `_align_arc` carries the trail with them. The animation player advances manually once per pass.
- Test aids for picture sequences: `LANDSTALKER_GODOT_FOLLOW=1` (camera follows with `LANDSTALKER_GODOT_SEQ`), `LANDSTALKER_GODOT_EMPTY=1` (no villagers). `LANDSTALKER_GODOT_COLLAR=0` hides the raised collar.

### Jump playback in Massan

The jump02 clip has a standing wind-up before takeoff. With immediate input the game starts at the push-off, changes knees across the apex and extends the legs for contact. The zero-based source samples at takeoff, apex and contact are 12, 24 and 36. Both step counters are inactive at the apex. Use actual floor contact for airborne state and input gating. Recompute the remaining fall ticks from the current floor height for steps and ledges. Standing landings play the compression and recovery through sample 48, interruptible by movement, another jump or a strike. A running landing blends over the final four ticks to the right foot plant at sample 16 in run03. The camera and travel curves are unchanged.

## Massan terrain

Rebuild from the repository root with the local room data available. The preview loads the exported game models. Add `--bare` after `--terrain` to see the shape without village props, or `--clay` for the four unpainted views.

    flatpak run --command=blender org.blender.Blender -b --factory-startup --python-exit-code 1 -P "$PWD/remake/recipes/massan_terrain.py"
    flatpak run --command=blender org.blender.Blender -b --factory-startup --python-exit-code 1 -P "$PWD/remake/recipes/massan_square_preview.py" -- --terrain

## Game figures (2026-12-21)

Build Nigel's longer run from the preserved shoulder02 scene before exporting him. The new Blender master lives in the adjacent `run03` folder. The game still loads `game/near/nigel_study/shoulder02/Nigel.glb` so old layouts and the sword effect keep working.

    flatpak run --command=blender org.blender.Blender -b --factory-startup ~/.landstalker_remake/assets/nigel_study/shoulder02/Nigel.blend --python-exit-code 1 -P "$PWD/remake/recipes/nigel/run03.py"


From the repository root on the Deck, rebuild Nigel and all eight villagers with the following command. Omit `--all` for Nigel alone. The export needs NumPy, Pillow and the Blender Flatpak's libmeshoptimizer (override its path with `MESHOPT_LIB`). The input list in `tools/game_figures.py` is specific to these Blender exports.

    ~/Project-Friday-Test/hdvenv/bin/python -B remake/tools/game_figures.py --all

The original GLBs and Blender projects stay in place. As of 2026-12-21 the game builders write only the detailed game asset under `game/near/`. Keep the old `game/far/` files as historical versions. They are optional. Leave the figure studies out of the game package.

The viewer loads both meshes when available. It keeps one skeleton and animation player per actor. Beyond 22 metres it swaps to the distant mesh, returning to the close mesh below 19 metres. The switch preserves expression weights. A missing, outdated or unreadable close export falls back to the study. A missing or incompatible distant mesh leaves the close one active. Select `LANDSTALKER_GODOT_DETAIL=study` to compare with the original, or use `near` or `far` to inspect one level. The default is `auto`.

    LANDSTALKER_GODOT_DETAIL=study godot --path remake/godot

Nigel went from 538,074 triangles and 34.86 MB to 29,906 triangles and 4.01 MB close up, plus 16,204 triangles and 2.37 MB at distance. All 16 clips use the same rig with 34 joints. The original 454 per-surface morph entries represent ten named controls, all used across the clips. The exporter retains the original vertex normals and animated deltas, with extra geometry for thin layers. A separate normal map bake would need new UVs where fabric swatches repeat or overlap. See `../MODELS.md` for the villagers and remaining visual differences.


## Massan animals

Preview the animals in the village while placement is under review.

    godot --path remake/godot res://massan.tscn -- --animals

Run from the repository root with Blender 5.2. The second command renders the exported game files. Append `--clay` for four views without paint.

    flatpak run --command=blender org.blender.Blender -b --factory-startup --python-exit-code 1 -P "$PWD/remake/recipes/massan_animals.py"
    flatpak run --command=blender org.blender.Blender -b --factory-startup --python-exit-code 1 -P "$PWD/remake/recipes/massan_square_preview.py" -- --animals

Massan uses the room records for type 14 (dog) and 15 (hen). Both use behaviour 4, walking until blocked and then picking an open direction. The pauses and pace are adapted for the diorama. They share a random stream separate from the villagers. Stand loops over 96 frames and Walk over 16 at 30 fps. Godot scales Walk to travel 12.8 units per dog cycle and 9.6 per hen cycle. Both respond with the first-visit text. Picking up animals is outside this preview.

## Massan buildings (2026-12-20)

The default viewer uses the compact house A in `game/near/massan_homes/Massan_A.glb` and its matching distant mesh under `game/far/`. The origin is at the floor centre. Set `LANDSTALKER_GODOT_HOUSE=B` to preview the south house or use `C` or `D` for the western terrace houses. Use `E` and `F` for the rear and front houses on the eastern terrace, or `LANDSTALKER_GODOT_HOUSE=G` for the tower. Each file embeds seven image swatches, plus one for the blue cloth on G. The old pixel study remains available with `LANDSTALKER_GODOT_DETAIL=study` or if the new close model is missing.

Run from the repository root. Add `-- --B` to either Blender invocation for the long house or `-- --C` or `-- --D` for the terrace pair. Use `-- --E` or `-- --F` for the eastern pair and `-- --G` for the tower. For the preview, use `-- --clay` or `-- --far` for additional views, with the house option after the separator if needed.

    flatpak run --command=blender org.blender.Blender -b --factory-startup --python-exit-code 1 -P "$PWD/remake/recipes/massan_homes.py"
    flatpak run --command=blender org.blender.Blender -b --factory-startup --python-exit-code 1 -P "$PWD/remake/recipes/massan_homes_preview.py"
    LANDSTALKER_GODOT_HOUSE=B godot --path remake/godot

The D and F previews also show their respective neighbours C and E at the measured spacing. With all seven houses built, `-- --G --settlement` renders the group at the room 592 coordinates on a neutral platform. The second render uses the original projection. Use `-- --C --room` for an orthographic comparison with the existing adjacent light meshes, `-- --E --room` for the eastern terrace, or `-- --B --room` for the south house. Use `-- --B --ridge` for a roof detail.

The preview reads the actual exported house and the game version of Nigel. The Blender source and rendered images live in `~/.landstalker_remake/assets/massan_homes/`. The game files are exterior meshes. The dark recess represents the transition into a separate room.

## Massan square props

Run from the repository root. The statue uses the local unarmed villager source in `massan_villager/Massan.blend`. The two plants build independently. The older editor cutouts remain in place.

    flatpak run --command=blender org.blender.Blender -b --factory-startup --python-exit-code 1 -P "$PWD/remake/recipes/massan_square.py"
    flatpak run --command=blender org.blender.Blender -b --factory-startup --python-exit-code 1 -P "$PWD/remake/recipes/massan_square_preview.py" -- --row
    LANDSTALKER_GODOT_SQUARE=1 godot --path remake/godot

Append `-- Pine Shrub` or `-- Bear` to the build command for individual assets. `-- Bear --original-height` writes the taller reference version separately under `massan_square/height_48/`. The game versions live under `game/near/massan_square/` and `game/far/massan_square/`. Ship the two levels of `Pine.glb`, `Shrub.glb` and `Bear.glb`. The previous `Bush.glb` is optional for comparisons.

The preview without arguments compares the plants with Nigel. Use `-- --shrub` for the individual shrub and shape comparison, `-- --ends` for the single shrub next to a row of three, `-- --edges` for two rows with and without Nigel, `-- --row` for the hedge at house B, `-- --bear` for the praying statue next to an adult and `-- --clay` for a turntable of the group. Add `--far` after the separator to check distant meshes or `--original-height` with the bear for the 48-unit comparison. The Godot square layout is a scale preview with Nigel standing at height 16 on four adjoining bushes. The viewer checks for side neighbours one cell away at the same elevation. For connected shrubs, it lowers the centre with `Hedge`, enables only the local `JoinEast/South/West/North` shapes facing a neighbour, and adds a level collision surface one cell high. Keep row rotations in quarter turns. A single GLB per detail level holds all combinations. The viewer owns collision. This does not change the sprite editor or game logic.

To rebuild the earlier hedge, append `-- Bush` to the build command. Use `-- --bush` or `-- --south` for those older previews.

## Modular Massan fence

    flatpak run --command=blender org.blender.Blender -b --factory-startup --python-exit-code 1 -P "$PWD/remake/recipes/massan_fence.py"
    flatpak run --command=blender org.blender.Blender -b --factory-startup --python-exit-code 1 -P "$PWD/remake/recipes/massan_square_preview.py" -- --fence
    LANDSTALKER_GODOT_SQUARE=fence godot --path remake/godot

The five reusable parts live in `game/near/massan_square/` and `game/far/massan_square/`. Place the ground pivots 16 units apart along the fence, one cell in the viewer. Keep all pieces at unit scale. From the outside, the rails face away from you towards local north (Godot -Z). For a straight run, start with `FenceEndL`, repeat `Fence` or `FenceB` as needed, then finish with `FenceEndR`. For a turn, `FenceCorner` connects west to north. Place the next straight one cell north with yaw +90 degrees. Rotate the assembly by quarter turns as needed. The viewer reuses each mesh at both distances and leaves the original room and editor untouched.

## West rock study

    flatpak run --command=blender org.blender.Blender -b --factory-startup --python-exit-code 1 -P "$PWD/remake/recipes/massan_rock.py"
    flatpak run --command=blender org.blender.Blender -b --factory-startup --python-exit-code 1 -P "$PWD/remake/recipes/massan_square_preview.py" -- --rock
    LANDSTALKER_GODOT_SQUARE=rock godot --path remake/godot

Append `--clay` to the preview command for four angles or `--far` for the distant version. The Godot scene places the pine and Nigel at the base of one outcrop. The model stays separate from the room terrain until style review.

## South bank study

    flatpak run --command=blender org.blender.Blender -b --factory-startup --python-exit-code 1 -P "$PWD/remake/recipes/massan_bank.py"
    flatpak run --command=blender org.blender.Blender -b --factory-startup --python-exit-code 1 -P "$PWD/remake/recipes/massan_square_preview.py" -- --bank
    LANDSTALKER_GODOT_SQUARE=bank godot --path remake/godot

The bank uses the existing fence kit and Nigel as separate scale references. Append `--clay` for four views of the terrain alone. The extra sloping track is a Blender-only illustration of a possible connection beyond the south exit. The GLBs and Godot show the cut at the room boundary.

## Light of the village (2026-12-22)

- `_look` in `main.gd`: contrast step 2 is the default (`LANDSTALKER_GODOT_LOOK=0..3` compares).
- `bounce_col` in the sky shader of `massan.gd`: the part of the sky below the horizon gives WARM light, but only in the lighting pass (`AT_CUBEMAP_PASS`), the visible distance stays hazy blue. Before, undersides (muzzles, chins, bellies) got cold blue light and looked dirty once the contrast was stronger (user: 'zu viel Schatten, vor allem unter der Schnauze'). Other rooms need the colour of THEIR ground here (grass, stone, snow).
- The villagers load from `massan_contrast/` (`recipes/massan_contrast.py`: livelier eyes, soft folds, nothing on muzzle and beard), then `tools/game_figures.py --only massan_contrast/...`. The originals stay.

## Friday outside (2026-12-22, review open)

Y / R calls her out of the pack, again sends her back (talking is X / T only since then). She never comes by herself (user). She has ONE size everywhere, 0.76 of her model (`SCALE` in `recipes/friday/peek_times.py` = `PEEK_SCALE`): the user did not like her growing on the way out. `flyer` in `massan.gd` is a second copy of her model:

- Clip `Out`, passes 0 .. 62 (`OUT_REL`): she crawls out in the space of her seat on the Pack bone (hands on the lip, on her belly over it, the legs follow stretched; since 2026-12-24), so it also fits while Nigel runs. Legs / wings are hidden while they are deep in the bag (passes 24 / 12), they would stick out of its bottom.
- Then the game carries her body point (`BODY + OUT_AWAY`, printed by anim02.py) in a bow to her place, `Out` turns into pass 0 of `Fly` by pass 84.
- Back: clip `In` (96 passes, own movement, not `Out` backwards: her legs went through the side pocket). Carried until `IN_PRE`, then in her seat's space: feet stretched back over the lip, she slides in, hands last. She leaves at the moment of her wing beat that ends in pass 0 at the landing (`fly_beat`), so nothing skips.
- While she is out there is no Idle, and the tail on the pack is inside. Called during the peek: she ducks first, then comes. Test aid: button 4 in `LANDSTALKER_GODOT_INPUT`.
- Tail: it follows her own trail (`follow` in anim02.py), also while the game already carries her, so its end leaves the pack through the opening; on the way back it slides in first. `carried` in anim02.py is the same curve as in `_update_flyer`: change both together. Check with `recipes/friday/way_check.py`.
- Her tail on the pack (`_update_tail`): slides in and out along the Idle's own track, sinks to the bottom and is hidden there. After she is in (flight, peek, interrupted peek) it waits `TURN_ROUND` = 80 passes: she has to turn round first (user). The flap twitches a little meanwhile.
- The tail hangs over the lip of the opening (user 2026-12-22: it floated beside it; the clips still lay it out of the closed pack of before). `_drape_tail()` in `massan.gd` lays all 11 joints along `TAIL_WAY` (pack's rest space): up out of the dark, joint 3 on the leather lip, over the edge of the side pocket, arrow flat on it (`TAIL_TWIST`). From the clips it takes only the swing of the free end, kept outside the measured pocket (`_tail_side`); hiding slides it back along the same way (`tail_slide`). The clip Hit no longer moves these bones. Only in the game, the Blender files keep the old line. If the mouth (`peek_times.py`) or the pocket moves, measure again.
- The flap lies on her head (user: 'so viel Abstand, dass das komisch ausschaut'): ajar by `FLAP_AJAR` 0.10 and up only as far as `friday/anim02/flap.json` says, measured per pass by `recipes/friday/flap.py` (run it after every anim02.py). The keys 'Flap' and 'Mouth' in Nigel's clips are not used by the game any more: **the opening is always there** (user), the lip and the dark inside stand still in every clip.
- The straps on the flap are an own mesh, `Pack flap straps` (made in idle01.py): it follows the flap's value. The key of the bag itself always stands at 1.

## Training ground behind the cave (2026-12-22)

`~/Project-Friday-Test/Massan_Godot.sh` (since 2026-12-22 the one launcher for village and training ground, `Massan_Training.sh` is gone) or `godot --path remake/godot res://village.tscn`. Massan as before, but its cave leads to a fenced practice place with slimes (user's wish, own design, in the original the cave goes elsewhere). `massan.gd` itself is unchanged: `place.gd` extends it with the way through a passage (Nigel walks in, original sound `$55` Door, fade, scene change; hearts, music position and a running test script travel along), `village.gd` opens the cave, `training.gd` is the place.

- Numbers of the original, read from the ROM / disassembly: one stroke of Nigel does max health / 4 minus defence, at least 256, plus 0..95 (`CalculatePlayerDamageOutput`). Slimes (`EnemyStats $01B6F0`, health x 256): white 2, blue 4, brown 6, purple 7, yellow and green 8. With 4 hearts that is always 2 strokes for the white, 4 (rarely 3) for the blue one. A touch takes strength x (256 + 0..95) of 1024: about 1 heart from the white, 2 to 2.7 from the blue, 3 or more from the brown one, then 63 passes of protection.
- Both ground and air use the full `_stroke_power`. At four hearts the white slime falls on hit two. A charged sword and the narrow escape bonus still apply to one stroke each.
- On the ground Nigel can turn up to 50 degrees towards the nearest foe. In the air the stick or lock controls his direction. A slash pushes the target 7 units, a stab 16.
- Slimes: white ones crawl and shiver, blue and brown ones also jump at Nigel within 104 units. More active than in the original (2 of 1000 per frame). A popped one comes back after 7 seconds. Without hearts Nigel starts again at the cave with all of them.
- Test aids as in Massan (`LANDSTALKER_GODOT_START`, `_INPUT`, `_SHOT`, `_SEQ`), hits are printed then. A test script goes on after the scene change.
- Measured on the Deck at 1280 x 800 while other programs were busy: 40 to 45 pictures per second, village 31.

## Orc ground (2026-12-22, `orcs.gd` / `orcs.tscn`, user: a room of its own beside the slimes, three orcs; NOT played yet)

Through the gate in the west fence of the training ground (cells x 0..3, y 9..10); back through the gate in the east fence. `orcs.gd` extends `training.gd`, which has hooks for it now (`_spawn_foes`, `_arrive_here`, `_move_foe`, `_show_foe`, `_draw_foe`, `_fell`, `_struck_look`, `_down`, `_power`, `_exits`). One orc of each colour (types 4 / 5 / 6, `game/near/orc/*.glb`, clips Stand / Walk / Attack / Hit / Fall). Numbers from the ROM (`EnemyStats $01B6F0`): health 4 / 5 / 8 strokes, gold 2 / 4 / 6, attack 2 / 4 / 6 = whole hearts as in the original (x 256 since 2026-12-27; before that half, by a wrong guess). Orcs walk at 0.75 units per pass. The close attack starts within 32 units ahead and 8 either side. Its reach is 32 ahead and 16 either side. Direkt checks for contact throughout passes 15 to 30. Bisher checks once on pass 27 and adds a wait. A normal hit plays Hit; the last one Fall: face on the floor at 76, flat at 104, a big dust cloud rises at 100 (class `Cloud`), he sinks and is gone at 122, the money bag hops out where he lay at 144 and waits; walking over it adds the gold (counter under the hearts, kept on the way between the places). A fallen orc comes back after 900 passes in a dust cloud. Test aid: `LANDSTALKER_GODOT_ORCFALL=<pass>` makes the first orc fall at that pass.

    godot --path remake/godot res://orcs.tscn

## Money bags, chests, Buy Quantity, help text (2026-12-22, user wishes, NOT played yet)

- Money bags: `training.gd` `_drop_bag` / `_move_bags`, shared by slimes (gold 1 / 2 / 3 of EnemyStats, the bag hops out when the slime has burst) and orcs. Taking one plays the original $6A SND_PickupMoney (`sounds/gold.wav`, `tools/game_sounds.py`). The purse is the shop's (`journey.gold`, 200 at the start until the game saves).
- Chests (`room.gd`): the content is taken as soon as the lid is up (`opened_now`), no second X.
- Shop (`shop.gd`): Buy Quantity as in our original build (`landstalker/tools/patch_buyqty.py`): after Yes the box asks 'How many?', stick / pad up-right more, down-left fewer, X buys; at most min(9 - owned, golds / price, 9); never for the Life Stock, the inn or the map.
- The help text is hidden in Massan and its rooms by default (Select / H shows it), as on the training ground.
- Window light OFF since 2026-12-22 (user: 'vergiss das Fensterlicht', it gave stripes, then beams like lasers to the wall): `WINDOW_LIGHT := false` in room.gd, the code stays. Earlier the same evening: Light inside (user marks 2026-12-22): the church books stood in the window light and cut it into thin stripes on the floor (`"beam": false` in rooms/room597.json -> layer NO_BEAM, not in the lamp's shadow, the sun still sees them); the window light comes in FLAT under the shutters (SLOPE 12, was 36: a shutter hanging from the top lets no light in from above), so it lies on the opposite wall; figures receive no cast shadows inside (`_face_light`: the mane / fringe shadow was the dark blotch on the faces) and get a weak frontal fill light (layer FIGURES); people who look at a wall or away from the room turn to its middle (`_turn_from_walls`; house A: the ROM says NE for father and child, the running original shows them facing into the room). Test aid `LANDSTALKER_GODOT_LIGHTOFF=sun,ssao,lamp,shaft,dust,day,face`.

## Church books and the record (2026-12-22, user: 'die Buecher ihren richtigen Effekt', NOT played yet)

The four books of church 597 are wares of a church 'shop' (`rooms/room597.json` "shop", counter = the lectern, keeper = the priest). Lifted, the priest names the book; set on the lectern: Detox / Anti-Curse / Awakening say the original 'no treatment needed' lines (0065, 006A, 006F; the remake has no poison, curse or hallucination yet) and the book goes back on its bench. Record Book: 0071 'record now?' -> Yes: 0072, 0073, the game is WRITTEN to `~/.landstalker_remake/save.json` (what `_pack()` carries: gold, bag, life stocks, chests, bought wares, room), then 0075 'carry on?' -> Yes 0076, No 0077 and the game ends (the original goes back to the title); No: 0074. Taking a book out of the church: 005B. A fresh start (no test switches) with a save file starts in that church (`place.gd` `_take_journey`, `village.gd`), as the original loads in the church.

## Start, file select, pause box (2026-12-23, `slots.gd`, `saves.gd`, `pause.gd`, `look.gd`, `../start_remake.sh`)

User: choose Classic / Remake (WIP) on the title screen of the classic game, four save slots, 'wie im Classic-Modus'.
- WAY: title screen (`landstalker/tools/patch_titlepick.py`) -> the classic program ends and becomes `remake/start_remake.sh <its own command line>` -> `slots.tscn` -> the place of the save (empty slot = Massan). 'Title' ends Godot with code 10, then the script starts the classic game again. Without Godot or the script the title shows PROJECT FRIDAY as before.
- `slots.gd` = the classic file select measured on its picture (320 x 224 units): 2 x 2 windows, bar Start / Copy / Delete / Title, the chosen window bright with Nigel walking in it, the others dark. Copy only onto an empty slot, Delete asks (No first).
- `saves.gd`: `~/.landstalker_remake/save1.json` .. `save4.json`; root meta "slot" = the one played (a launcher that starts a place directly: 1). The old `save.json` becomes slot 1 once and stays as `save_before_slots.json`. New key `time` (seconds played).
- `look.gd` = what is drawn everywhere: hearts in the tiers of the original, window, selection arrow, the game's letters as round strokes, cursor sounds $42 / $43. Local assets, once: `python3 remake/tools/game_font.py` (font/main.json) and `game_sounds.py` (move.wav, select.wav; re-running it records ALL sounds anew, a little different each time).
- Start / Esc = pause box (Continue, File Select, Title or Quit).
- Test aids: LANDSTALKER_GODOT_SAVES=folder, LANDSTALKER_GODOT_SLOTKEYS=right,ok,...

## HUD, step 1 (2026-12-22, `hud.gd`, user: the modern HUD of the pixel game in HD, on panels in the text boxes' darker see-through purple)

Every place (place.gd `_take_journey`) has the HUD on canvas layer 3 under the fade: (since 2026-12-23 WITHOUT boxes for hearts and golds, user) top left the tiered hearts (`look.gd`: small up to 10, one medium per further ten, one big for 50; black = empty) with 'now/max', bottom right the golds with a coin. Values per pass from `_hud_values()`: `journey.hearts` (current life, kept between places and in the save) / `_max_hearts()` = 4 + Life Stocks / `journey.gold` (200 at the start); training.gd gives its live `health` and `gold`. A Life Stock adds a filled heart. The old heart row of the training ground and the shop's purse are hidden. Step 2 (2026-12-22): discs top right as in the modern HUD, in the same purple with the light rim: the sword with an 'X' badge, the EkeEke with the count (only when there is one). Icons = HD renders of our own models (`recipes/hud_icons.py`: the blade and hilt of Nigel's game model without the scabbard, and EkeEke.glb; `hud/*.png`, in game_models). EkeEke as in the original: when the hearts reach 0 on the training ground / orc ground and there is one in the bag, it is eaten and the hearts are full. Test aid `LANDSTALKER_GODOT_BAG=ekeeke:3`. Quick Items (user 2026-12-22): on the D-PAD UP / RIGHT (B = dodge and Y = Friday in the remake; keys 1 / 2), the d-pad no longer walks; three discs in the triangle of the modern HUD: sword "X" left, Quick 1 on top (EkeEke, dim at 0), Quick 2 right (free). EkeEke as `ItemUseEkeEke` / `EkeEkeHealthRecover $0086FA`: half the max life, at least 10 hearts, SND_HealthRecover2 $5A (`sounds/heal.wav`), eaten even when full as in the original. `place.gd` QUICK / `_quick` / `_set_life`.

## Direct combat comparison (2026-12-30)
- The default is **Direkt**. Hold L2 and click the right stick, or press 7, to switch between Direkt and Bisher. A brief label identifies the mode. It travels with the party between rooms. For a scripted comparison, leave LANDSTALKER_GODOT_FEEL unset for Direkt or set it to `hit,early,step,dodge,run,narrow,shake` for Bisher.
- Direkt leaves the facing to the player. L2 alone has no effect. No automatic turn or step into range, lock moves, double damage or bonus charge for dodging. Magic swords keep their usual charge. The 20-pass stroke can start on the ground or in flight. Release X and press again for another cut. A second press held through recovery starts the next cut on pass 21. A tap already released during the first cut is gone.
- Ground movement starts, reverses and stops immediately with the sword out or an active threat within four cells. The model turns directly into the stroke. The sweep reaches its follow-through earlier, with the trail following the same pose. Normal exploration, sprint and jump speed are unchanged.
- In Direkt, walking into an active enemy, landing on it or getting bumped by it can cost hearts even between attacks. Contact uses the enemy’s normal strength, Nigel’s armour and the usual protection after a hit. When he runs into a foe he keeps his heading and recoils straight back. Peaceful and defeated creatures are harmless.
- Enemies use their own attack windows. Ordinary orc, knight, skeleton and mummy attacks can hit once on passes 15 through 30. A slow giant blow uses 30 through 45. The orc can start a new move after pass 30. Special boss attacks and spells still use their own timing.
- Charged strokes do more than hurt (pass 11 of the stroke, also in the air, `training.gd` `_goes_off`): the Ice Sword sends a whirlwind ahead (`gust.gd`), the Gaia Sword strikes every enemy of the room while stones fall (`gaia.gd`), as the Statue of Gaia does. Options > Gaia Effect: Live = the game goes on, Original = all stands still (settings.json `live_gaia`).
- All five swords use the same wide sweep. Its tail reaches farther behind the player and three short streaks curve towards the hand. The Broad Sword is silver. A charged Magic Sword fills the sweep with fire. Ice shows cracked blue facets, Thunder has branching lightning and Gaia gives off pale green light. The next uncharged strike returns to the ordinary sweep. Gameplay and the slot preview share the material and pose helpers in wardrobe.gd.

## Lock-on and buttons (Bisher only, 2026-12-22, `lock.gd`, steps confirmed by the user while playing)
Hold L2 to lock on. Friday hovers over the enemy. While locked, B with the stick sideways steps aside and B with the stick back does a somersault.
- Buttons: X = talk in front of a person, else sword, and always the sword while locked (`_buttons()` in `massan.gd`, a press keeps its meaning until released). Y Friday, A jump, B is free for the dodge. L2 held = lock on and nothing else, L1 / R1 = zoom out / in, also while locked (user 2026-12-22; before, L2 / R2 did both), as far as both stay in view. R2 is free (jump attack or shield later). Keys: F sword, T talk, Shift lock, Tab next enemy. `TOGGLE` in `lock.gd` is meant as a later option (user: press on / press off).
- `lock.gd` extends `place.gd`, a scene names its enemies in `_targets()`. Nearest and most ahead wins, right stick aside = neighbour on that side, a beaten enemy hands over to the next one. Up / down on the stick = towards / away, sideways = around the enemy on a circle.
- Sidesteps (`_sidestep()`): the running legs turned aside were not enough for the user, he wanted real steps to the side. Now low and square to the enemy, the leading foot steps out, the other one follows and never crosses it. Computed in the game, no clip: the planted foot goes back with the ground, knees from the leg lengths, arms of Stand lifted into a guard, blended in over 7 passes. 0.58 of the running speed. Towards and away he still runs (up to 60 degrees turned legs, backwards the stride runs in reverse).
- Locking draws the sword. The guard uses sample 30.8 of Slash. The next cut starts from sample 4 and still hits from pass 5. Since 2026-12-30 each slash or stab keeps the sword drawn for 120 passes after it ends. Without a lock the arm lowers over 14 passes, with the point angled down and out. Locking raises it to guard over 7 passes. Sheathing waits for ground contact and at least 45 passes without a lock. A new attack can interrupt sheathing.
- Camera: at most 26 degrees beside the line Nigel - enemy, looks between both, moves back with their distance, and stops in front of rock (`_solid()`, free camera too).
- Shared with the session on Friday (branch `remake-nigel-moves`): `lock.gd` only calls `_call_friday()`, reads `fly_mode` / `fly_pos` / `flyer` and overrides `_hover_place()`. Her clips, the pack and the flight itself stay in `massan.gd` and are not touched here. Keep those names, or change `lock.gd` with them.
- Friday: `_hover_place()` is over the enemy. She needs 2.2 seconds from the pack, until then a small light shows the choice at once. 75 passes after the lock she goes home, if the lock had called her.
- Somersault (`_pose_flip()`, OK by the user): locked, stick back + B (C), nothing in neutral. Table of key poses `FLIP_KEYS`, no clip: crouch, take-off at pass 7, a tight turn about the middle of the weight, feet first at 32, free again at 38. 44 units back, only walkable ground, arc 17 high in the picture (his real height stays), nothing hurts him from pass 2 to 30. The sword stays in his hand. A press is remembered for 9 passes and may end a cut after its lock. Test aid: button 5 in `LANDSTALKER_GODOT_INPUT`.
- Quick sidestep (2026-12-30, `_pose_evade`) travels 24 units along the tangent, keeps the guard facing the target, protects on passes 2 through 10 and allows an attack on pass 14. The trailing foot pushes off, the leading foot plants first. Walking sideways without B still uses `_sidestep`.
- Slimes: within 140 units they rest 34 to 100 passes, come closer to 34 units and jump from 112, one at a time, after 25 passes of crouching (was 13), direction settled for the last third. In Bisher only the jump hurts. In Direkt crawling into Nigel also hurts. After a successful jump attack they bounce back and rest 150 passes more. Scripted 20 seconds in Bisher without fighting gave 5 hits standing still, 2 circling (the first bold version 14 and 8, user: too aggressive), a somersault at the right time avoids the hit.
- Test aid: `LANDSTALKER_GODOT_LOCK=from:to` (passes) holds L2 in a scripted run.

## Fight feel (2026-12-22, `feel` in `massan.gd`, user: 'feels much better')
Both modes share these reach and recoil rules.
- Normal cuts cover 8 to 32 units ahead and 16 either side, plus the target's half width. Against an orc or slime that means 1 to 39 ahead and 23 either side. A knight or giant extends the limit to 41. The extra stab keeps its own range.
- At impact, centre to centre on level ground, an orc or mushroom reaches 32, a giant or mummy 40, a knight 48. Each side reaches 16, or 24 for a mummy. The edge counts. The same test applies to narrow escapes. Movement during windup can bring a target into range.
- On open ground a surviving ordinary enemy slides 16 steps of 2 units along the attack. This includes orcs and applies to cuts and stabs. Nigel takes 17 steps away from an enemy and one back toward it, with movement and new attacks suspended until the last step. Walls and other actors can shorten the trip. The hit pauses below are separate. Bosses, traps and ladder hits retain their individual reactions.
- `hit` holds the target for two passes and keeps sparks, flash and camera feedback. The player keeps moving through a normal hit. Stab and incoming blows retain their pause.

In Bisher the following additional options apply.
- `early` remembers a sword press for seven passes, a jump for eight and a dodge for twelve. Holding X does not auto-repeat.
- `step` allows a ground stroke to close up to eight units towards the locked target.
- `dodge` lets B interrupt a stroke after pass 8.
- `run`: five passes to full speed, four to stand (`SPEED_UP`, `SLOW_DOWN`).
- Switches while playing: R3 (right stick pressed) = all old / new, L3 = shaking of the camera / camera + pad / off, keys 1 to 5 = single parts; the help text shows the state, it survives the cave. Test aid `LANDSTALKER_GODOT_FEEL` = list of parts, or `old`.
- Frame rate on the Deck, 1280 x 800, nothing else busy, no vsync, window covered: training ground 67 to 74, village 76 to 84, in a scripted fight 63 to 71 with the new feel and 57 to 79 with the old one.

## Narrow escape (Bisher only)
- Rule (`_narrow`, `_dodged` in `training.gd`): a sidestep or somersault begins, and at most `NARROW` = 18 passes (0.3 s) later the attack goes through the place he left (`dodge_at`) or through him while nothing can hurt him. Too early or too late: nothing.
- Reward: for `SLOW_LONG` = 72 passes the enemies move only every third pass (positions and poses are spread over the passes, so it stays smooth), Nigel keeps his speed; the next stroke that hits within 100 passes counts double.
- Look and sound (`focus.gd`): cool edges of the picture (multiplied, an overlay looked milky on the sand), blue glow on the blade while the double hit waits, a small chime made in code.
- Switch `narrow` in `feel` (key 6, R3 = all). Off = scripted runs line for line as before.
- IDEA of the user, open: the sword charge of the game shall not fill by time but as a reward (for example by narrow escapes and clean combos). So no hold-to-charge stroke on X.

## Jump attack and stab (2026-12-30, play review pending)
- Jump and sword may be pressed together or in either order. The same 24 passes of flight apply on level ground. An early cut can pass over a low enemy. A late cut continues after landing. Input script button 7 tests both buttons together. `_pose_leap` adds knee drive, heel tuck and a narrower arm swing to LeapL and LeapR. Use the actual stride speed to resume Run.
- In Bisher, while grounded and locked, stick towards the enemy plus X starts a stab. Its first possible hit is on pass 10. Simultaneous jump and sword takes priority.
- ELBOW: user saw at once that the forearm slipped out of the sleeve while drawing back. The joint is not at the origin of the bone `Forearm`: `ELBOW` holds the true point (solved from the approved clips, left over 0.1 units), `_seat_elbow()` must follow every computed turn of a forearm; roll and somersault use it too. `_arm()` = two-bone reach with that joint, the upper arm rolls so that the elbow bends the way it was built, the forearm turns towards the blade's direction so that the wrist only bends (up to 55 degrees).
- The help text in the training ground is hidden (user), Select / H shows it; R3 / L3 then say in one short line what they switched.

## Rooms of the houses (2026-12-22, first one: 593 = house A, review open)
- `room.gd` / `room.tscn`: one scene for all rooms, everything special in `rooms/room<N>.json` (pieces with places in height map units, wall they hang on, way in and out, fire, windows, speakers). Walk data: `python3 remake/tools/room_cells.py <N>` (ROM, local).
- From the village: `HOUSES` in `village.gd` (door cell, place in front of it). Hearts, music and test script travel as with the cave (`place.gd`).
- `windows`: [wall, from, to, z0, z1, strength of the sun (0 = only leaves)], same order as in `massan_rooms.py`; `solid`: cells of things that are entities in the original (chest, vase).
- Stairs: `ways` = zones [x, y, w, h] with a height range that lead to another room, `arrive` = where Nigel appears when he comes from that room (else `in`); `lower` = height of an upper floor in the walk data. Large rooms: `still` (share of the room middle in the camera target), `dist`.
- All sunny windows of one wall share one lamp (mask with several bright spots) and one shaft pass, at most six.
- Carrying and the counter (`shop.gd`, "shop" in the JSON; user 2026-12-22: as in the original, no menu): `wares` lie on benches, X lifts one over the head, X sets it down on a bench, the counter (`counter` = x, y, w, h) or the floor. Texts per deal (`DEALS`: sale, night, map), `hello` / `bye` / `thief` per room. Off a bench the clip PickUp starts at pass 55, PutDown ends at pass 35 (palms 16 high). `gold`, `bag`, `life`, `bought` travel in the journey.
- Chests (`chest.gd`, `chests` in the JSON; user 2026-12-22): X in front opens it, the content lies in it, X again picks it up (it rises over Nigel, the piece $05 of the original, "Found <item>."). Contents = `ChestContents $09EABE` (594 / 599 EkeEke, 595 Life Stock). Opened chests, `bag` and `life` travel in the journey between the scenes, nothing is saved on disk yet; a Life Stock does not add a heart on the training ground yet (`training.gd`, `HEARTS`).
- Camera free: a wall fades out as soon as the camera is on its outer side, with its decoration. Walls cast no shadow, so the light stays the same while turning. The picture stays near the middle of the room and follows Nigel by a third.
- Leaves behind a window are drawn only where the eye passes through the opening (shader `OUTSIDE`), the daylight in the door only while its wall is shown.
- Light: weak warm light from the south east, a lamp in the pot (`FIRE`; the pit throws no shadow in it, 12 round stand-ins for the stones do, render layers `FIRE_ONLY` / `STONES`), flickers a little and moves by a third of a unit. `windows` in the JSON = sunbeam (`_sunbeam`): far spot lamp with a painted soft mask, a shaft (walk through the beam per pixel) and 90 specks of dust, all from the same formula. User: soft, no edges.
- Colours of ALL places: `_colour()` in `main.gd` (0.94, user 2026-12-22: 1.18 was too much); `LANDSTALKER_GODOT_COLOUR=<number>` for comparison.
- Test aid: `LANDSTALKER_GODOT_ROOM=<N>` with `res://room.tscn`; `LANDSTALKER_GODOT_START` / `SHOT` / `INPUT` as in the village.

## The stone gate and the Idol Stone (2026-12-23, `route.gd` _setup_gate, `place.gd` _slot, NOT played yet)
- The free quick disc (d-pad right, key 2) shows the Idol Stone while it is in the bag and the gate of 433 is shut. Used on cells x <= 4, y 13..15 the gate rumbles (`sounds/rumble.wav` = $59), sinks in two steps and stays open; elsewhere only the menu tick sounds. `journey.flags.swamp_gate` goes through `_pack` and the record.
- The doors of the shrines (5, 11, 177) are exits in `lib/wet_rooms.py`; as long as the rooms are not built a note appears.

## Ladders, things without a chest, the false relief (2026-12-23)
- `climb.gd` (between `lock.gd` and `room.gd`): "ladder" in a room JSON = {x, y (plane of the rungs), dir (towards the wall), top, low, post}. Walk against it = up, away from it = down, from the floor above he turns round and climbs down backwards, jump lets go. The pass of the clip follows from his HEIGHT, so hands and boots stay on the rungs; above the last rung the fists hold the ends of the posts from the side, thumb up, and let go when he is above them (`_hold_posts`; where the ends are, how far the rungs stand out and at which heights they lie: `_made(ladder)`, one line per kind of ladder, an area with ladders of its own overrides it; "tip" in a ladder = the end measured. Until 2026-12-27 a fixed 54 held his hands on every higher ladder), then one step on to the floor. The arms at the posts and on a vine (`vine.gd`) come from `arms.gd` (shoulder, elbow, fist on the joints of the approved clips).
- "take" in a room JSON = a thing that lies about and is taken with X like the content of a chest (`chest.gd setup_bare`; Idol Stone in 605). Chests work at any height now.
- DARK BLOTCHES ON THE BEARS (user: 'komische Schatten auf den Figuren'): no shadows. 48 glb files (bears, villagers, children) carry their COLOUR picture as normal map; `main.gd _drop_false_relief` switches that off on loading. Models with a real normal map now get tangents (flag 8). Cache key `relief_`.

## Vase, lamps, more pieces (2026-12-22, NOT played yet)
- `"lift"` in a room JSON: things without a price that Nigel lifts (item, file, x, y, z, yaw); no "solid" cell for them, shop.gd blocks and carries them. X in a jump throws (`_throw`, clip Throw over the legs of the jump, `_update_flight` = SpeedTable of the ROM), `_burst` + `vase.gd` = the shards. Wares of a shop cannot be thrown.
- `lamp.gd`: flame (one quad with a shader, turns to the eye) and light for every model with nodes Fire_0 / Candle_0 / Jewel_0 / Lantern_0. At most two fires of a place throw shadows (`SHADOWS`), candles none.
- Test aid `LANDSTALKER_GODOT_EXTRA=file.json` = {"pieces": [...], "only": true}: more (or only these) pieces in the room, to look at new models.
- Lifting plays $5D (CheckPickUpEntity) when the hands take hold; the hands button counts while the jump button is still held (`x_held`; input script: button 6 = both).
- `flow.gd`: materials named flow_water / flow_lava run down by themselves (shader), called for every model like lamp.gd; lava carries a light (mark Lava_0). Node Light_0 = place of the lamp of a fire.

## The shrines from inside and the story (2026-12-23, NOT played yet)
- Chain of scripts: massan -> place -> **acts** -> lock -> climb / room / shop, village, training -> orcs -> route -> **hands** -> **dungeon**. acts = behaviour programs + story (all places have them), hands = chests + carrying, dungeon = rooms 0..30 and 174..182.
- Local files, once: `tools/dungeon_room.py`, `tools/story_rooms.py`, `ROOM=<n> tools/build_asset.py dungeon_rooms` (Weg_Godot.sh does all of it).
- Story: `journey.flags` holds the original's flags as "byte.bit"; `_stage()` = progress for what people say; `SCENES` = message numbers; `_setup_story(base, room)` puts the players of the story in and takes out who is not there.
- Test aids: `LANDSTALKER_GODOT_DUN=<room>`, `LANDSTALKER_GODOT_FLAGS="2.0,0.0"` (flags at the start; without it a test start counts the whole chapter as done), `LANDSTALKER_GODOT_ROBOT="go:14,12;kill;act;say;end"` (commands: head of robot.gd).
- Original music (2026-12-24): `tools/game_music.py` -> assets/music (local); `_music_piece()` = the sound id, own songs of Mods/music come first.
- Music of the SCENES (2026-12-27, `acts.gd` `_scene_song(id, foes)`, `SCENE_SONGS`, `SONG_AT`): a piece over that of the place, which waits and goes on afterwards. Bosses $2F (111 348 410 417 492, ends when they are beaten), Kayla $16 (53 183 225 567), the duke's chase $1F, Lara's spell $27 and her knight $2D (170), Nole gone $0B (111), last scene $2D and names $1B (113), prize $0C (704, Verla), who sings $24 / $0E (by number of the text). Castle scenes (piano, Kayla, night) stay in `castle.gd _piece`.
- Room JSON (houses): "fall" + "hole" = open shaft into the room below; "view" = an outdoor room as scenery under a high place. Outdoor JSON: "way" = path outside the map, "soft" = flower beds he walks through.

## Page Mods of the menu: own songs (`songs.gd`, `menu.gd` 'page Mods'; user 2026-12-27: 'mit meinen eigenen Stuecken wie im Classic Mode')
- The SAME files as the Mod Workshop of the classic game: `Mods/music/` (MP3, OGG, WAV), `Mods/music/music.json` (piece -> file, volume, loop), `Mods/switches.json` "music". Left / right = song, X = listen, Y = volume (50 to 150 %), first row = all own songs on / off. The place plays the new song when the menu closes (`_songs_new`); the way back to the classic game runs `tools/musicmod.py` (start_remake.sh, firstrun.py play_both), so it holds there at once.
- Scenes too (piano 44, Kayla 22, Friday at night 40: castle.gd `_piece`); the piano plays once. Test aid: LANDSTALKER_GODOT_MENU="prev,down,right,ok,shot:x" with LANDSTALKER_GODOT_MODS = a COPY of the folder.
- The live 19.wav was the user's own song 'Treasure Hunter Nigel' (recorded by mistake 2026-12-24); the original ($13, one round 74.684 s) is in since 2026-12-27, old file `lktest/sicherung/musik_2026-12-27`.

## Teaser (2026-12-27)
`teaser.tscn` / `teaser.gd` = the film 'Project Friday R', a flight over the whole island, no part of the game; started unseen and cut by `remake/tools/teaser.py`. Single pictures: `LANDSTALKER_GODOT_SHOT=folder` with `LANDSTALKER_GODOT_SEQ=seconds,..` or `LANDSTALKER_GODOT_CLOSE=x,y,z,tx,ty,tz,fov;..` (places on the common map). It prints where the lens comes near the ground.

Teaser 2 (2027-01-01): scenes of the game itself, played by the robot. Everything lies in `~/Project-Friday-Test/lktest/teaser2`, nothing of it in git: `go.sh NAME WHERE FLAGS START ROBOT` films one clip (1920 x 1080, 60 a second, effects without music) from a COPY of `godot/` laid over the folder with bwrap, so neither the user's controller nor his files are touched; `schnitt.py` = list of the cuts, on the beat of his song. Things learned: the size of a film is that of `project.godot`, not `--resolution`; always `--quit-after`; `tough` instead of `god` (with `god` Nigel blinks and enemies do not strike); the intro starts in the flight with `LANDSTALKER_GODOT_INTRO=11800`, not before the change of scene.
