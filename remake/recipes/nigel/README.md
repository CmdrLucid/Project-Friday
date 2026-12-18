# Nigel model and animation recipes

These Blender 5.2 scripts preserve the steps that produced the 15-clip study on 2026-12-18.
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

The final character export is `impact01/Nigel.glb`. The active Blender action also shows the hit and fall in sequence.
The sword trail, carried barrel, ladder and white hit particles are preview elements. For motion distances, timing,
user feedback, sprite references and the separate barrel track see [MODELS.md](../../MODELS.md).
The two jump scripts interpolate the vertical path between key poses. All 25 vertical samples match the local studies.
