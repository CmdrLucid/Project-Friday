# Project-Friday (formerly ProjectL; the local folder on the Deck is still ~/ProjectL, GitHub: cmdrlucid/Project-Friday)

`landstalker/` = static recompilation of Landstalker (Mega Drive) for PC/Steam Deck via genrecomp.
**Before doing anything there read `landstalker/docs/HANDOFF.md` (state + next steps + how the user works), then `landstalker/docs/LESSONS.md`, then `landstalker/docs/INDEX.md`** (status, Deck paths, rules, bug catalog,
tool cheat sheet, debug playbook). Details: `landstalker/docs/DEBUGGING.md`.

**LIGHT SHAPES = REAL 3D MODELS, ALWAYS (user said it 3 times, last 2026-11-13):** every light shape / proxy OBJ is a near-final 3D model (Blender clay preview for the user's OK), measured on the drawing; never boxes / prisms / 4 x 4 posts, not even as a first step or because an old proxy was boxes (LESSONS top, tools/check_proxies.py).

**Test / work files on the Deck (user 2026-11-13): NEVER loose in the home folder.** Everything test-related lives in `~/Project-Friday-Test/` (recordings `aufnahmen/`, replays `massan.txt` / `intro.txt`, test shots `lktest/`, `Mockups/`, `remake_tools/`, `hdvenv/`, reference clones `landstalker_disasm/` / `landstalker-lib/`, old copies `ProjectL_alt/` / `ProjectL_eu/` / `ProjectL_Archiv/`, test launch scripts); scratch output in `~/Project-Friday-Test/lktest/<topic>` (not /tmp: 7 GB RAM disk) and delete it when the topic is done. Only `~/Landstalker.sh` (the user's launcher) and the hidden `~/.landstalker_*` settings stay in home.

Hard rules: never commit ROMs, generated C or ROM-derived binaries; user has only a Steam Deck (commands are pasted
into Konsole, always print progress); **branch workflow: all work goes to `dev`; `main` = last state verified on the Deck, merged from `dev` only when the user asks (PR dev -> main)**; (if a session instruction names another branch, merge/rebase it into `dev` at the end); no PR unless asked;
update the Status block in INDEX.md and the bug catalog whenever something is learned.

The interpreter fallback (`tools/patch_interp.py`) is TEMPORARY: it logs every address it runs so we can seed them natively;
the goal is an empty log, then opt-in only (INDEX.md section 1 item 8 + "Interpreter fallback policy").

Symbols: record every learned address with a human name in `landstalker/docs/symbols.json` (see INDEX.md 'Symbol rule'); never document with bare addresses only (future modding goal).
**Look names up with `python3 landstalker/tools/sym.py <addr|text>` (one line per hit; `--near N`, `-v`); never read `symbols.json` whole (5000+ entries, sorted by address, one entry per line). Overview by area: `landstalker/docs/CODE_MAP.md`. **HANDOFF / INDEX / LESSONS / CODE_MAP each start with a generated Contents block with line numbers (`tools/make_toc.py`, kept current by the pre-commit hook): read only that block, then `sed -n 'A,Bp' FILE | cut -c1-800` the lines it names; never these files whole.** Tools that write symbols.json use `tools/symfile.py` (`python3 tools/symfile.py` repairs the format; `check_docs.py` enforces it).**

**Switches (env vars `LANDSTALKER_*` / `GENRECOMP_*`, test aids) and settings files (`~/.landstalker_*`): ONE generated list `landstalker/docs/ENV_VARS.md` (from the code, refreshed by the pre-commit hook); search with `python3 landstalker/tools/envvars.py WORD [WORD ...]`; never hunt for them through HANDOFF / DEBUGGING. A new switch gets a comment at its getenv (that comment is its description).**

Ids (room numbers, entity types, items, story flags) and ROM table addresses: look them up in `landstalker/docs/ROOMS.md`, `ENTITIES.md`, `ITEMS.md`, `FLAGS.md` (from Dinopony/landstalker-lib, see INDEX.md section 6) before guessing; add new sightings there via the import tools.

Releases: tag `v*` on `main` -> GitHub Actions (`.github/workflows/release.yml`) builds `Project-Friday-x86_64.AppImage` (no ROM, nothing generated; the game is built on the user's machine from his own ROM by `landstalker/firstrun.py`); see HANDOFF section 1 + DEBUGGING 'Release session 2026-10-15'. Git: this clone uses the GitHub no-reply e-mail; the repository history was squashed on 2026-10-15 (old copy: `~/Project-Friday-Test/ProjectL_alt`, private, never push). Never commit game code, not even snippets.

Before the last push of a session run `python3 landstalker/tools/check_docs.py -v` (0 errors) and follow the end-of-session checklist in `landstalker/docs/HANDOFF.md` (section 3b). Enable the hook in a fresh clone: `git config core.hooksPath .githooks`.

**`remake/` (since 2026-10-24):** the 3D remake (own assets, later a Godot front end) lives in its own folder; read `remake/README.md`, `remake/ASSETS.md` and `remake/MODELS.md` (every 3D form with its reference in the game) + `remake/MODELING_LESSONS.md` (what we learned modelling) first. Rules: assets one at a time with the user's OK before the next (the gallery is an Artifact page), in git: recipes / helper code / docs and the finished GAME MODELS (user 2026-12-22: 'unsere eigenen Kreationen') = the fixed list of `remake/tools/game_models.py` in `remake/models/` (after a new OK: `game_models.py collect`); studies, distance models (not used any more), previews, room dumps, everything built from the ROM height map (MassanPlateau, MassanRidge, Steps) and the user's own figure (`held*`, private) stay in `~/.landstalker_remake/`, STYLE = 'C' (user 2026-10-25): smooth 'toy diorama' 3D (soft painted materials, rounded shapes, warm light, AO, depth of field; colours / proportions from the original), NOT pixel textures any more (the pixel look of 2026-10-24 was replaced; studies A / B in `remake/ASSETS.md`); figures stay pixel sprite billboards for now, logic changes only in the remake and switchable (remake off = original bit exact).
