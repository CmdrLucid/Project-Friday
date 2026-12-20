# remake/godot - Godot front end (step 1: model viewer, 2026-12-20)

Start on the Deck (Godot 4.7.2 in `~/.local/bin/godot`):

    cd ~/ProjectL/remake/godot && godot --path .

- Shows the finished style-C models on a meadow: Massan house, Massan villagers (bear, woman, child), Nigel with his 16 clips. Warm sun, soft shadows, AO, a little depth of field. No game link yet (step 3 of the plan in `remake/README.md`).
- Controls: right stick / mouse drag = turn the camera freely, L2 / R2 or wheel = zoom, left stick / WASD = move, A / Space = Nigel's next clip, B / Backspace = previous, Start / Esc = quit.
- Models are read at run time from `$LANDSTALKER_REMAKE_ASSETS` or `~/.landstalker_remake/assets` (never in git). The first start reads the glb files (about a minute, Nigel is 35 MB) and keeps Godot scenes in `~/.landstalker_remake/godot_cache`; later starts take about a second (the cache is rebuilt when a glb is newer).
- Layout (which model where): `LAYOUT` at the top of `main.gd`.
- Test aid: `LANDSTALKER_GODOT_SHOT=<file.png>[,frames[,yaw[,pitch[,dist[,clip]]]]]` renders, saves one picture and quits. A window that is not visible runs at about 1 frame per second (compositor throttling), so keep `frames` small (5..10).
- Known: glb files exported from procedural Blender materials (e.g. `massan_house_vc`) arrive white; their materials must be baked to textures before export (open point).

## Open points before more models go into Godot (2026-12-20; the user will do them with Codex)
1. **Game-ready Nigel:** `nigel_study/shoulder02/Nigel.glb` is 34.9 MB = render detail: 538,074 triangles, 309,413 vertices, 13 meshes, 454 morph targets (~20 MB geometry + ~11 MB not attributed by the quick parse, most likely morph buffers); textures only 2.7 MB (19 small PNG), 16 clips 0.9 MB, 34 joints. Typical stylised game hero: 10k..30k triangles, a few MB. Keep the Blender study as the source and export a game version: ~20k..30k triangles (bake the fine detail into normal maps), only the morph targets the clips use, plus a distant LOD. The Massan villagers (~4 MB each) should get the same check.
2. **Materials as image textures:** style-C models with procedural Blender materials (e.g. `massan_house_vc`) arrive WHITE in Godot. The user rebuilds the Massan house with Codex the way Nigel and the villagers are built (image textures in the glb; those arrive correctly in Godot), so no bake step is needed for it; the old `massan_house_A.glb` (pixel textures, study A) stays in the viewer until then.

