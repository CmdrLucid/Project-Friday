# Nigel model and animation recipes

These Blender 5.2 scripts preserve the steps that produced the 16-clip study on 2026-12-18.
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

The current character export is `hit02/Nigel.glb`. The matching scene opens on Stand.
In Blender, select the armature and toggle the custom property `FridayInPack`. It defaults to true.
The GLB has a separate skinned mesh node named `FridayTail`. Hide that node when Friday leaves the pack and show it when she returns.
The tail joints follow Pack. All clips keep their tail motion while the node is invisible. The leather flap remains visible in both states.
The standalone study has no gameplay event binding yet.
The leather loop moves with the sheath. Its inner attachment follows the waist belt. Slash keeps the drawn blade in the right hand and drives the Determined expression during the cut.
In Carry, CarryWalk and CarryJump the barrel is parented to Hand.R. Use the existing Carried barrel in these actions.
Do not add a second barrel or reuse the traveling preview from carryjump01. For external playback use the matching
CarryWalk.json or CarryJump.json at 60 fps. Both give the barrel base in character space. Apply actor travel once
to both the model and the barrel. In Blender the visibility drivers also switch the mouth droplets on for Hit.
The fit01 step checks ear clearance and compares hand positions with review01 for each frame of the six barrel actions.
In hit02, Hit opens the mouth with Gasp on the character and the skinned Mouth interior mesh. The forward spray is a Blender preview effect. The character export includes the ear and sleeve shape keys.
Death falls forward. Sleep loops on the back over 3.6 seconds.
The sword trail, carried barrel, ladder and white hit particles are preview elements. For motion distances, timing,
user feedback, sprite references and the separate barrel track see [MODELS.md](../../MODELS.md).
The two jump scripts interpolate the vertical path between key poses. All 25 vertical samples match the local studies.
