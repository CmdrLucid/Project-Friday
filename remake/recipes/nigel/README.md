# Nigel model and animation recipes

These Blender 5.2 scripts preserve the steps that produced the 16-clip study through 2026-12-21.
The working files and previews on the Deck are under `~/.landstalker_remake/assets/nigel_study/`.
Rebuilding writes to the separate `~/.landstalker_remake/assets/nigel_rebuild/` directory.
The input and output paths in the table are relative to that directory.

First build the room 71 prop with `python3 remake/tools/build_asset.py barrel_c` from the repository root.
The set-down script uses the resulting `~/.landstalker_remake/assets/barrel_c/barrel_c.blend`.
Run the scripts in order in fresh Blender processes, opening each indicated input before running the script.
A step also renders its own previews and may take several minutes. Only advance after Blender exits successfully.
In the run step the optional argument `-- --export-only` skips preview rendering. In the first jump step use `-- --build-only` for the same purpose.

| Blender script | Input | Saved scene |
| --- | --- | --- |
| trek3.py | Factory startup | trek3/Nigel.blend |
| walk01.py | trek3/Nigel.blend | walk01/Nigel_Walk.blend |
| run02.py | walk01/Nigel_Walk.blend | run02/Nigel_Run.blend |
| jump01.py | run02/Nigel_Run.blend | jump01/Nigel_Jump.blend |
| stand01.py | jump01/Nigel_Jump.blend | stand01/Nigel.blend |
| slash05.py | stand01/Nigel.blend | slash05/Nigel.blend |
| cuirass03.py | slash05/Nigel.blend | cuirass03/Nigel.blend |
| putdown01.py | cuirass03/Nigel.blend | putdown01/Nigel.blend |
| carryjump01.py | putdown01/Nigel.blend | carryjump01/Nigel.blend |
| climb01.py | carryjump01/Nigel.blend | climb01/Nigel.blend |
| impact01.py | climb01/Nigel.blend | impact01/Nigel.blend |
| review01.py | impact01/Nigel.blend | review01/Nigel.blend |
| fit01.py | review01/Nigel.blend | fit01/Nigel.blend |
| belt01.py | fit01/Nigel.blend | belt01/Nigel.blend |
| friday01.py | belt01/Nigel.blend | friday01/Nigel.blend |
| outfit01.py | friday01/Nigel.blend | outfit01/Nigel.blend |
| shoulder01.py | outfit01/Nigel.blend | shoulder01/Nigel.blend |
| strike01.py | shoulder01/Nigel.blend | strike01/Nigel.blend |
| strike02.py | strike01/Nigel.blend | strike02/Nigel.blend |
| jump02.py | strike02/Nigel.blend | jump02/Nigel.blend |
| hit02.py | jump02/Nigel.blend | hit02/Nigel.blend |
| palms01.py | hit02/Nigel.blend | palms01/Nigel.blend |
| palms02.py | palms01/Nigel.blend | palms02/Nigel.blend |
| palms03.py | palms02/Nigel.blend | palms03/Nigel.blend |
| hilt01.py | palms03/Nigel.blend | hilt01/Nigel.blend |
| shoulder02.py | hilt01/Nigel.blend | shoulder02/Nigel.blend |
| run03.py | shoulder02/Nigel.blend | run03/Nigel.blend |
| moves01.py | run03/Nigel.blend | moves01/Nigel.blend |
| look01.py | moves01/Nigel.blend | look01/Nigel.blend |
| idle01.py | look01/Nigel.blend | idle01/Nigel.blend |

The current character export is `idle01/Nigel.glb` (2026-12-22, review open) with `idle01/SlashArc.glb` for the three sword trails. idle01.py adds the clip Idle and the shape key Flap lift for [Friday's peek](../friday/README.md). look01.py adds the hilt, hair colour and collar from the user's concept art and keeps all clips. moves01.py replaces Run, Jump and Slash and adds LeapL, LeapR, SlashBack and SlashDown; mesh, rig and the other 13 clips are identical to run03 (compared channel by channel). `-- --only Run,Slash --no-export` builds single clips for a quick look. slash_arc_export.py belongs to the older shoulder02 trail.
The export before that is `run03/Nigel.glb`. The last step writes next to the input folder, so opening the study master writes to `nigel_study/run03/`. Keep the barrel tracks in shoulder02. They are unchanged. See the [game export instructions](../../godot/README.md#game-figures-2026-12-21). The matching scene opens on Stand.
In Blender, select the armature and toggle the custom property `FridayInPack`. It defaults to true.
The GLB has a separate skinned mesh node named `FridayTail`. Hide that node when Friday leaves the pack and show it when she returns.
The tail joints follow Pack. All clips keep their tail motion while the node is invisible. The leather flap remains visible in both states.
The standalone study has no gameplay event binding yet.
The leather loop moves with the sheath. Its inner attachment follows the waist belt. Slash keeps the drawn blade in the right hand and drives the Determined expression during the cut.
In Carry, CarryWalk, CarryJump, PickUp, PutDown and Throw, the Blender preview barrel follows the Load base bone.
Use this bone in the GLB to place the centre of a flat prop base. The Palm support shape fits the lower hoop of barrel_c.
Adjust the finger curl and hand spacing for props of different widths. The throw includes preview flight after release at frame 29.
For external playback each of these six clips also has a matching JSON file with the same transforms at 60 fps in Blender character space.
Choose one source of transforms and apply actor travel once. Running palms01.py, palms02.py, palms03.py, hilt01.py or shoulder02.py with `-- --check` renders stills in place of the export.
The palms02 step reads the five unchanged prop tracks from palms01 and updates PutDown.json to match the new lowering motion.
The palms03 step adapts the PutDown grip to the faster PickUp motion and preserves all six prop tracks.
The hilt01 step adds a chestnut brown chape and adjusts the sword and left elbow in PickUp and PutDown. The hand and barrel paths stay in place.
The shoulder02 step keeps the shoulder seams close to the shirt as the arms move between Stand and Carry in both directions.
The visibility drivers switch the mouth droplets on for Hit.
The fit01 step checks ear clearance and compares hand positions with review01 for each frame of the six barrel actions.
In shoulder02, Hit opens the mouth with Gasp on the character and the skinned Mouth interior mesh. The forward spray is a Blender preview effect. The character export includes the ear and sleeve shape keys.
Death falls forward. Sleep loops on the back over 3.6 seconds.
The sword trail, carried barrel, ladder and white hit particles are preview elements. For motion distances, timing,
user feedback, sprite references and the separate barrel tracks see [MODELS.md](../../MODELS.md).
The two jump scripts interpolate the vertical path between key poses. All 25 vertical samples match the local studies.

## charm01.py: the current Nigel (user 2026-12-22: 'wird der neue Standard')

User on Nigel's missing charm: no bigger boots, no other stance or run ('funktioniert im Sprite, aber nicht in 3D'); yes to the shadow under the fringe with the eyes shining out and to stronger contrast; from the sheet he picked face 2 with colours b. Input `idle01/Nigel.blend`, output `charm01/`; idle01 is the step before (`LANDSTALKER_GODOT_NIGEL=idle01` shows it, read-only copy in `nigel_study/SICHERUNG_2026-12-22`). Same shape, bones and clips.

- Tones per material group in `TONES` (multiply, saturation, value, roughness, dark folds). Textures are copied and repainted.
- One painted vertex colour `Charm`: folds (rays, 1.6 units), the fringe shadow (rays towards a light high in front, only forehead, brows and sockets, never the cheeks), amber iris with a light lower half, lid shadow on the white.
- Blender 5.2's glTF exporter wrote that colour list as plain white (ACTIVE and NAME), so the recipe puts COLOR_0 into the file itself and checks it.
- Build: `idle01.py`, then `charm01.py`, then `tools/game_figures.py`, then copy `SlashArc.glb` next to the game GLB.
- The dotted shadow under the fringe (user) was the sun of the scene (`light_angular_distance`), not the paint: fixed in `godot/main.gd` for both figures.
- Second round the same day (user: a dark stroke at the right sideburn, face and figure a little too dark, 'prinzipiell viel besser'): hidden points under other locks were pitch black and shone through at the edges, so hair has a floor of 0.72; lighter tones for hair, leather and shirt; the fringe shadow is lighter and stays off the temples.
- **Village too milky** (user: 'staerkere Kontraste wuerden dem Spiel insgesamt gut tun'): `_look` in `godot/main.gd`, step 2 is the default since the user's OK, `LANDSTALKER_GODOT_LOOK=0..3` compares: less sky light, stronger sun, contrast and saturation. Measured in the picture of the square: spread of the lightness 0.161 (now) / 0.177 / 0.193 / 0.211, saturation 0.41 / 0.47 / 0.52 / 0.57.

## Straight knees and the shirt collar (user 2026-12-23)

- **Run, LeapL, LeapR (moves01.py):** 'die Knie wirken, von hinten und vorne betrachtet, komisch nach aussen gerichtet'. Measured: the knee stood up to 2.1 units beside the line hip - ankle, the thigh leaned out by 31 degrees (Walk: 0.6 / 11). Cause: `swing_leg` only knew the ankle's distance from the middle; the more the leg is folded, the further that pushed the knee outwards (twice as far as the ankle), and the shortest turn (`aim`) rolled the shin on top. Now the knee has its own place (`kx`), thigh and shin turn round one true hinge (`hinged`), and the 18.6 degrees the mesh's boots and knees look outwards at rest (`TOES`) are taken back to 5 .. 7 while he runs. Result 0.45 units / 9 degrees. Only the six leg tracks of these three clips differ, compared channel by channel. Jump, Slash.. still use the old rule (`kx=None`).
- **Shirt with a turned-up collar (look01.py), user OK 2026-12-23 ('Oh ja, das ist viel besser so').** After the official picture (`figuren_vorlagen/nigel_friday_titelbild.jpg`, local). What did NOT work, in his words: too far behind him ('die Haare muessten drueber liegen'), closed in front ('ein Hemdkragen geht nach vorne nicht zu'), another colour inside, folded down ('aber Stehkragen'), and a well shaped collar SET ON the old round neck ('wirkt aufgesetzt, dran geklebt').
  - Shirt and collar are ONE cloth: it starts under the leather and under the sleeves, follows the chest, bends softly up into the collar and is open in a slit; one rolled hem runs from the foot of the slit up and round the whole collar without a break. The old neck binding (cuirass mesh) and the top ring of the old shirt are deleted, a patch of skin fills the slit. The mesh keeps the old name `Raised collar` (game_figures.py, massan.gd know it).
  - The free edge goes with the bone Head, that pull must end exactly at the neck: ending too high the hem gets steps when he bends forward, too low the slit tears open when he turns his head.
  - Checked over 14 clips (crossing faces): chin 0 except while carrying (hidden under the chin).
- **Rolled-up sleeves (look01.py `cuff`, 2026-12-23; user asked for them after the artwork; slim version + colour user OK 2026-12-23 'passt so ja').** Before: three soft rings one above the other, white. In the official picture it is ONE broad piece turned up over the green sleeve: a free edge that stands off a little and is not level, folds that run SLANTING and die out, blue-grey. The first new version was right in form but 'fast ein bisschen zu dick fuer unser Modell'; now its radius is at most 2.06 units from the arm's axis (the old rings 2.21 / 2.33, the thick version about 2.25). `OUT` = the outline, `F_` = the folds, `inside()` keeps it off everything below. The meshes keep their names (`Sleeve folds.L / .R`, mesh `Rolled cuffs`), the 21 clips are unchanged. Colour of sleeves AND trousers (user: 'mach das mit der Hose noch'): one blue-grey cloth as drawn; `charm01.py` had taken nearly all colour out of both. Measured in the artwork: trousers a0aec8 (saturation .18 to .20), sleeves acb5cb (.13 to .15); in the sunny village now .21 / .14 (middle / light) and .12 / .10, before .08 / .03 and .02 / .01. The game's sun bleaches light cloth: judge the tone in Godot, not in Blender. The private figure keeps the old sleeves and trousers for now (user: 'vergiss meine eigene erstmal').
- **Bare arm (charm01.py 'one bare arm', 2026-12-24):** the dark under-sleeve below the cuffs (it flashed out when he runs) is replaced by ONE skin-coloured tube from the sleeve into the glove (`Bare arm.L / .R`, material `Arm skin`, kept whole by game_figures.py). User: no elbow to be seen, cuff unchanged. Steps after a rebuild: `charm01.py`, `game_figures.py`, then `tools/face_shapes.py nigel`.
- **Shoulders (charm01.py + tools/game_figures.py, 2026-12-23):** under each sleeve sits a ball that belongs to the body (`Armhole.L / .R`); it shows with nearly every move of the arm, so it must look like the shirt. It was painted dark (it is hidden at rest) and thinned from 624 to 86 triangles: a dark patch with a jagged edge. Now no dark paint and 400 triangles, the sleeves are finer too.
