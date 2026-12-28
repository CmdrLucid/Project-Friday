#!/bin/bash
# Build the recompiled Landstalker from a ROM you own.
# Usage: ./build.sh path/to/your.rom   (.bin / .md; de-interleave .smd first)
set -euo pipefail
cd "$(dirname "$0")"

ROM="${1:?usage: ./build.sh path/to/your.rom}"
[ -f "$ROM" ] || { echo "ROM not found: $ROM" >&2; exit 1; }

mkdir -p .deps
if [ ! -d .deps/genrecomp ]; then
    git clone --recursive https://github.com/sp00nznet/genrecomp .deps/genrecomp
fi
# The GPGX core is a submodule: make sure it is really checked out (an interrupted/non-recursive clone leaves it empty)
git -C .deps/genrecomp submodule update --init --recursive
[ -f .deps/genrecomp/ext/Genesis-Plus-GX/core/vdp_render.c ] || { echo "ERROR: GPGX submodule missing in .deps/genrecomp (rm -rf .deps and rebuild)" >&2; exit 1; }
# Always patch a pristine genrecomp: every patch skips itself when its marker is already present, so an
# UPDATED patch would silently never be applied to the copy left in .deps by an earlier build.
git -C .deps/genrecomp checkout -q -- . 
git -C .deps/genrecomp submodule foreach --recursive --quiet 'git checkout -q -- .' || true

# Landstalker has more functions than genrecomp's default 4096-slot table
sed -i 's/#define FUNC_TABLE_SIZE  4096/#define FUNC_TABLE_SIZE  16384/' .deps/genrecomp/src/func_table.c

# genrecomp's window texture swaps red/blue; the chip renders XRGB
sed -i 's/SDL_PIXELFORMAT_RGBX8888/SDL_PIXELFORMAT_ARGB8888/' .deps/genrecomp/src/platform_sdl.c

# GENRECOMP_ASCII="300,1000" prints those frames as a letter grid (both the
# reference runner and the recompiled build go through platform_present_frame)
python3 - <<'PY'
p = ".deps/genrecomp/src/platform_sdl.c"
s = open(p).read()
if "LANDSTALKER_ASCII" not in s:
    m = "void platform_present_frame(const uint8_t *framebuffer) {\n"
    assert m in s, "platform_sdl.c layout changed"
    block = open("tools/ascii_patch.c").read()
    s = s.replace(m, m + block, 1)
    open(p, "w").write(s)
PY

python3 -c "import capstone" 2>/dev/null || pip install capstone

# Game controller input + GENRECOMP_AUDIO_DEBUG probe
python3 tools/patch_runtime.py .deps/genrecomp
# VDP arrays aligned to 64 bytes: clang (zig cc) assumes 16 and crashed in vectorised code (tools/patch_align.py)
python3 tools/patch_align.py .deps/genrecomp
# ROM load: GPGX passes char extension[4], genrecomp's load_archive wrote 16 bytes into it (stack overflow, compiler dependent; found by gcc -fsanitize=address; tools/patch_osdext.py)
python3 tools/patch_osdext.py .deps/genrecomp
# Record (GENRECOMP_INPUTLOG) / replay (GENRECOMP_INPUTSCRIPT) controller input
python3 tools/patch_inputlog.py .deps/genrecomp
# checkpoint lines every 120 frames (GENRECOMP_CHECKLOG=file) to find where a replay leaves the live recording, see tools/patch_checklog.py
python3 tools/patch_checklog.py .deps/genrecomp

# Draw each scanline as it passes and fire HInt (raster effects, text boxes)
python3 tools/patch_perline.py .deps/genrecomp
# Latch screen height/width from the VDP registers each frame (was stuck at 192 lines)
python3 tools/patch_viewport.py .deps/genrecomp
python3 tools/patch_linelog.py .deps/genrecomp
python3 tools/patch_watchdog.py .deps/genrecomp
python3 tools/patch_watchfold.py .deps/genrecomp
python3 tools/patch_guard.py .deps/genrecomp

# Fix: follow jmp stubs the game writes into RAM (JmpInstr1 = $FF1850)
python3 tools/patch_ramstub.py .deps/genrecomp

# Fix: RTS that returns to an outer caller (dropped return address) unwinds C frames
python3 tools/patch_unwind.py .deps/genrecomp
python3 tools/patch_calltrace.py .deps/genrecomp
python3 tools/patch_interp.py .deps/genrecomp
python3 tools/patch_fmclamp.py .deps/genrecomp
python3 tools/patch_irqdelay.py .deps/genrecomp
python3 tools/patch_sram.py .deps/genrecomp

# Fix: call targets the analyzer never decoded were silently dropped (e.g. $002458)
python3 tools/patch_gencross.py .deps/genrecomp/tools/recompiler

# Fix: trap handlers that read inline data words (sound / text IDs)
python3 tools/patch_trap.py .deps/genrecomp/tools/recompiler
python3 tools/patch_calldata.py .deps/genrecomp/tools/recompiler

# Fix: memory-destination RMW ops with (An)+ / -(An) never updated An
python3 tools/patch_generate.py .deps/genrecomp/tools/recompiler/generate.py

# Fix: absolute short addresses ($XXXX.w) are sign-extended on the 68000 (found by tools/insnfuzz)
python3 tools/patch_absw.py .deps/genrecomp/tools/recompiler/generate.py

# Fixes found by tools/insnfuzz: cmpm/bcd temporaries, ASL overflow flag, ROX carry, capstone roxr.b, movem addressing modes
python3 tools/patch_insnfix.py .deps/genrecomp

# 68000 instruction timing (per-block bus_add_cycles from the Musashi opcode table, data-dependent mul/div, DRAM refresh);
# must run after the other bus.c / generate.py patches. LANDSTALKER_OLDTIMING=1 at run time = old model.
python3 tools/patch_timing.py .deps/genrecomp
# --ram-dump of the recompiled build at the END of each frame (like genrecomp_ref), so ref-vs-rec dumps are comparable
python3 tools/patch_dumpwrap.py .deps/genrecomp
# genrecomp_ref loads the same battery save (read-only) so replays from a save compare equal
python3 tools/patch_refsram.py .deps/genrecomp
# frame pacing diagnostics: LANDSTALKER_FRAMESTAT=1 (per-second wall-clock frame statistics), LANDSTALKER_NOSYNC=1 (vsync only, A/B)
python3 tools/patch_framestat.py .deps/genrecomp
# display pipeline: scaling modes (pad L1 / F1), CRT filter (pad R1 / F2), on-screen hint, settings in ~/.landstalker_display
python3 tools/patch_display.py .deps/genrecomp
# widescreen experiment: LANDSTALKER_WIDE=16|32|48 renders 352|384|416 px wide pictures (default 0 = unchanged), see tools/patch_wide.py
python3 tools/patch_wide.py .deps/genrecomp
# screenshot dump: LANDSTALKER_SHOT=frame,frame,.. [LANDSTALKER_SHOT_DIR, LANDSTALKER_SHOT_SCALE] writes PNGs of the final picture (tools/patch_shot.py)
python3 tools/patch_shot.py .deps/genrecomp
# full-height picture: map in the bottom band (pad R2 / F4, LANDSTALKER_TALL=0|1), see tools/patch_tall.py (needs patch_wide + patch_shot)
python3 tools/patch_tall.py .deps/genrecomp
# recordings: LANDSTALKER_LOCKDISPLAY=1 freezes widescreen width / full height (needs patch_wide + patch_tall), see tools/patch_lockdisplay.py
python3 tools/patch_lockdisplay.py .deps/genrecomp
# coordinate debug overlay (pad R4 / F5, LANDSTALKER_COORDS=1, LANDSTALKER_COORDS_LOG=N), see tools/patch_coords.py
python3 tools/patch_coords.py .deps/genrecomp
# borderless windowed fullscreen (pad L4 / F11 / Alt+Enter, saved in ~/.landstalker_fullscreen), see tools/patch_fullscreen.py
python3 tools/patch_fullscreen.py .deps/genrecomp
# test aid: LANDSTALKER_GOTO="603:37.02,36.02" walks Nigel to coordinates (headless tests), see tools/patch_goto.py
python3 tools/patch_goto.py .deps/genrecomp
# Options tab in the Start menu (third choice next to Use / Equip, built from the game's own text/tile routines), see tools/patch_options.py
python3 tools/patch_options.py .deps/genrecomp
# Gameplay option 'Shadow': ground shadow under Nigel / airborne entities, picture only (tools/patch_shadow.py; needs patch_options.py first)
python3 tools/patch_shadow.py .deps/genrecomp
# Gameplay option 'Quick Items': pad Y / B use assigned items, cells in the HUD bar (tools/patch_quick.py; needs patch_options.py and patch_shadow.py first)
python3 tools/patch_quick.py .deps/genrecomp
# Project-Friday branding on the title screen (tools/patch_overlay.py; needs patch_quick.py first)
python3 tools/patch_overlay.py .deps/genrecomp
# Fast forward on R2 / Tab (hold) + Gameplay option; frees L1 / R1 / L2 / R2 from display functions (tools/patch_ffwd.py; needs the display / options patches first)
python3 tools/patch_ffwd.py .deps/genrecomp
# Quick save / quick load anywhere (hidden fifth slot, the game's own save routines; tools/patch_quicksave.py; needs patch_ffwd.py first)
python3 tools/patch_quicksave.py .deps/genrecomp
# Quick Equip: hold R2 (binding 'Quick Equip') + direction changes sword / armour / boots / ring (tools/patch_equip.py; needs patch_quick.py and patch_quicksave.py first)
python3 tools/patch_equip.py .deps/genrecomp
# Difficulty options: damage taken / enemy HP (tools/patch_difficulty.py; needs patch_options.py and patch_quicksave.py first)
python3 tools/patch_difficulty.py .deps/genrecomp
# Optional fix 'Ride Objects': Nigel is carried by an object standing on a moving platform (tools/patch_carry.py; needs patch_difficulty.py first)
python3 tools/patch_carry.py .deps/genrecomp
# Fix: the golem statues of INTRO_141 ran LoadSpecialAI for ever (sprite id not in EnemyTable; tools/patch_enemyai.py; needs patch_carry.py first)
python3 tools/patch_enemyai.py .deps/genrecomp
# Optional 'Gaia Effect' (Live): the falling rocks of the Gaia statue / sword no longer freeze the game (tools/patch_gaia.py; needs patch_carry.py first)
python3 tools/patch_gaia.py .deps/genrecomp
# Optional 'Item Info': description of the item under the cursor in the Start menu (tools/patch_iteminfo.py; needs patch_options.py and patch_carry.py first)
python3 tools/patch_iteminfo.py .deps/genrecomp
# Optional 'Buy Quantity': choose how many consumables to buy at once in shops (tools/patch_buyqty.py; needs patch_iteminfo.py first)
python3 tools/patch_buyqty.py .deps/genrecomp
# Optional 'Map Behind Text': the map shows through the transparent pixels of the dialogue window instead of black (tools/patch_tbox.py; needs patch_wide.py)
python3 tools/patch_tbox.py .deps/genrecomp
# Key bindings for pad + keyboard (tools/patch_keys.py; replaces the fixed button / key lines of input.c, needs all input patches before it)
python3 tools/patch_keys.py .deps/genrecomp
# Quick save / load in input recordings: LANDSTALKER_QSLOG writes them, LANDSTALKER_QSPLAY replays them at the input poll (tools/patch_qsrec.py; needs patch_keys.py)
python3 tools/patch_qsrec.py .deps/genrecomp
# Sprint: hold the binding 'Sprint' (R2 / Left Shift) = step 4 instead of 2 on the ground; presses recorded like quick save (tools/patch_sprint.py; needs patch_keys / qsrec / equip)
python3 tools/patch_sprint.py .deps/genrecomp
# Controller polling on its own thread (Steam Deck HIDAPI stall every 3.4 s = micro stutter, tools/patch_padthread.py)
python3 tools/patch_padthread.py .deps/genrecomp
# Model view (block grid, entity boxes; R3 / F7 / LANDSTALKER_MODEL=1, tools/patch_model.py; needs patch_overlay.py and patch_keys.py first)
python3 tools/patch_model.py .deps/genrecomp
# Own text box tiles: mirror of the game's text buffer built by an own glyph printer (tools/patch_owntext.py; needs patch_buyqty.py first)
python3 tools/patch_owntext.py .deps/genrecomp
# Own renderer: RAM snapshot right after the VBlank handler = what the VDP shows next (tools/patch_ownvb.py; needs patch_owntext.py first)
python3 tools/patch_ownvb.py .deps/genrecomp
# Own renderer stage 2: complete mirror of all VDP memory writes (data port, DMA fill / copy; tools/patch_vdpmirror.py; needs patch_ownvb.py first)
python3 tools/patch_vdpmirror.py .deps/genrecomp
# Own renderer stage 2 groundwork: origin (ROM block + tile index) of tile graphics by content hash (tools/patch_gfxorg.py; needs patch_ownvb.py first)
python3 tools/patch_gfxorg.py .deps/genrecomp
# Own renderer, compare mode (LANDSTALKER_OWN=1 / 2, tools/patch_own.py; needs patch_shadow.py first)
python3 tools/patch_own.py .deps/genrecomp
# Stage 3 groundwork: ROM room decoder (C port of romroom.py) + per frame model, read only, check with LANDSTALKER_SMODEL_CHECK=1 (tools/patch_roommodel.py; needs patch_own.py first)
python3 tools/patch_roommodel.py .deps/genrecomp
# HD graphics, display side: HD picture from the compositor's n x n blocks, optional and Off by default (tools/patch_hd.py; needs patch_shot.py and patch_own.py first)
python3 tools/patch_hd.py .deps/genrecomp
# 3D room: Options > Video > 3D Room, the room as a 3D scene, camera on the right stick (tools/patch_room3d.py + tools/room3d_game.c; needs patch_hd.py first)
python3 tools/patch_room3d.py .deps/genrecomp
# test aid: LANDSTALKER_WARP="610:12.08,20.04" puts Nigel into a room at a spot (headless tests), see tools/patch_warp.py
python3 tools/patch_warp.py .deps/genrecomp
# Own rooms with own room numbers 816..1023: LANDSTALKER_OWNROOM=<file.lkroom or folder> (tools/ownroom_export.py) (tools/patch_ownroom.py; needs patch_own.py + patch_warp.py first; inert without the switch)
python3 tools/patch_ownroom.py .deps/genrecomp
# Fighting enemies in own rooms: the game's own entity loader runs them (tools/patch_ownfoe.py; after patch_ownroom.py; inert without own rooms with fighting enemies)
python3 tools/patch_ownfoe.py .deps/genrecomp
# audio capture: LANDSTALKER_WAV=file.wav (recompiled build and genrecomp_ref), compare with tools/wavcmp.py (tools/patch_wav.py)
python3 tools/patch_wav.py .deps/genrecomp
# audio buffer: ~3 frames of prefill + overflow valve against crackle (tools/patch_audiobuf.py, LANDSTALKER_AUDIO_PREFILL / _MAXQ)
python3 tools/patch_audiobuf.py .deps/genrecomp
# focus pause: no focus / minimized = game and audio paused (issue #9, tools/patch_focuspause.py, LANDSTALKER_NOFOCUSPAUSE=1 = off)
python3 tools/patch_focuspause.py .deps/genrecomp
# video standard: force NTSC / 60 Hz for every ROM, region stays auto (a Europe ROM was PAL = 20 % too fast; tools/patch_region.py, LANDSTALKER_PAL=1 = auto-detect)
python3 tools/patch_region.py .deps/genrecomp
# text layer runtime: language binary (tools/langbuild.py), translated strings / names / font (tools/patch_lang.py, docs/TEXT_LAYER.md)
python3 tools/patch_lang.py .deps/genrecomp
# Own figures of own rooms in the game: drawn from their own colours, hidden by scenery / figures in front, talk with the editor's pages (tools/patch_ownfig.py; needs patch_lang.py + patch_ownroom.py first; inert outside own rooms)
python3 tools/patch_ownfig.py .deps/genrecomp
# Scenes (cutscenes) in own rooms: <rooms>/scenes/scene_<n>.json, over several rooms (tools/patch_ownscene.py; after patch_ownfoe.py + patch_ownfig.py)
python3 tools/patch_ownscene.py .deps/genrecomp
# Friday Hints: Select = Friday says where to go next (game's story stage GetFlagProgress + our texts lang/friday_hints.json, text box of the chest messages; tools/patch_friday.py; needs patch_lang / patch_options)
python3 tools/patch_friday.py .deps/genrecomp
# sound diagnostics + separate music / effect volumes (tools/patch_sndsep.py, LANDSTALKER_SNDLOG / LANDSTALKER_ZRAMDUMP)
python3 tools/patch_sndsep.py .deps/genrecomp
# sound step S0: golden trace of everything that reaches the sound chips and the Z80 mailbox (tools/patch_sndtrace.py, LANDSTALKER_SNDTRACE)
python3 tools/patch_sndtrace.py .deps/genrecomp
# sound step 4: the recompiled Z80 driver in shadow mode (tools/z80recomp.py makes core/z80drv_gen.c FROM THE ROM, never committed; tools/patch_sndnative.py, env LANDSTALKER_SND_SHADOW=1)
python3 tools/z80recomp.py "$ROM" .deps/genrecomp/ext/Genesis-Plus-GX/core/z80drv_gen.c
python3 tools/patch_sndnative.py .deps/genrecomp
# own sound clock while fast forwarding: music at normal speed (GitHub issue #11 part 2; tools/patch_sndclock.py, env LANDSTALKER_SNDCLOCK=0 = off)
python3 tools/patch_sndclock.py .deps/genrecomp
# own sound chips next to GPGX's (PSG first; LANDSTALKER_CHIPS=gpgx = the old way; tools/patch_chips.py, docs/SOUND_PLAN.md section 9)
python3 tools/patch_chips.py .deps/genrecomp
# own sound mixer (YM2612 sync / BUSY / frame flush / resampled output; LANDSTALKER_MIX=gpgx = the old glue; tools/patch_mix.py + tools/lksnd_mix.c, docs/SOUND_PLAN.md section 10)
python3 tools/patch_mix.py .deps/genrecomp
# diagnostics: LANDSTALKER_VDPLOG=1 lists which game function writes which tile columns of the scroll planes (widescreen work)
python3 tools/patch_vdplog.py .deps/genrecomp
# names (from docs/symbols.json) in the console diagnostics: call stack, interp:, no function, RTS to, CALLTRACE (tools/patch_symnames.py; LANDSTALKER_NONAMES=1 = off)
python3 tools/patch_symnames.py .deps/genrecomp
# timing step T0: golden time trace of every clock relevant event (tools/patch_timetrace.py, env LANDSTALKER_TIMETRACE=file, inert without it; docs/TIMING_PLAN.md)
python3 tools/patch_timetrace.py .deps/genrecomp
# timing step T1: one door per GPGX clock access (lk_t_* in bus.c) + LANDSTALKER_TIMEDOORS counters + CYCSTAT expected-cycles fix (tools/patch_timedoors.py; no behaviour change)
python3 tools/patch_timedoors.py .deps/genrecomp
# timing step T2: our own clock state (struct lk_clk) is the master of the line loop, GPGX globals written from it / read back after every door; LANDSTALKER_TIME_SHADOW compare, LANDSTALKER_TIMING=gpgx rollback (tools/patch_timestate.py; no behaviour change)
python3 tools/patch_timestate.py .deps/genrecomp
# timing step T3: the VDP port timing is ours (status / HV counter / DMA chunk timing / FIFO stall computed in bus.c lk_v_* from lk_clk and own tables; GPGX's code = LANDSTALKER_TIMING=gpgx + LANDSTALKER_TIME_SHADOW compare) (tools/patch_vdptime.py; no behaviour change)
python3 tools/patch_vdptime.py .deps/genrecomp
# timing step T4: the Z80 bus timing is ours (Z80 access wait on the 68K bus, Z80 wait during a DMA, BUSREQ / RESET handshake copied into bus.c lk_z_*; guarded by a fingerprint of GPGX's functions) (tools/patch_z80time.py; no behaviour change)
python3 tools/patch_z80time.py .deps/genrecomp
# timing step T5: the pad TH latency deadline + its frame-end rebase are ours (lk_p_lat in bus.c; GPGX's gamepad Latency = mirror for rollback / shadow) (tools/patch_padtime.py; no behaviour change)
python3 tools/patch_padtime.py .deps/genrecomp
# timing step T6: the power-on time state is ours (lk_time_power_on after system_reset, compared once with GPGX's reset values) (tools/patch_starttime.py; no behaviour change)
python3 tools/patch_starttime.py .deps/genrecomp
# timing phase 2 measurement: lag frames per room (LANDSTALKER_LAGSTAT=file; inert without it) (tools/patch_lagstat.py)
python3 tools/patch_lagstat.py .deps/genrecomp
# timing phase 2 option: LANDSTALKER_VDPWAIT=0 = the 68K does not wait for the VDP (DMA / FIFO stall off); off by default = bit exact (tools/patch_vdpwait.py)
python3 tools/patch_vdpwait.py .deps/genrecomp
# timing phase 2 option: LANDSTALKER_NATIVEPACE=1 = the frame waits for the game's main loop (no lost passes in busy rooms); off by default = bit exact (tools/patch_nativepace.py)
python3 tools/patch_nativepace.py .deps/genrecomp
# Modern HUD: Options > Video > HUD Original / Modern (option 41, ~/.landstalker_hud); picture only, Original = bit exact (tools/patch_modernhud.py; needs patch_own / quick / keys / options)
python3 tools/patch_modernhud.py .deps/genrecomp
# Sprint animation: Nigel's walk frames turned into the sprint pose (variant G) while Sprint moves him; picture only (tools/patch_sprintanim.py; needs patch_own / patch_sprint)
python3 tools/patch_sprintanim.py .deps/genrecomp
# Smooth sub-pixel scrolling PROTOTYPE: quarter line blend of the room while the camera moves by odd steps, sprint 1.5 x; Off by default (LANDSTALKER_SMOOTH=1 / ~/.landstalker_smooth; tools/patch_subpix.py; needs patch_own / patch_sprint / patch_sprintanim)
python3 tools/patch_subpix.py .deps/genrecomp
# Sword effects: tinted swing arc + small particles per sword (Magic embers, Ice frost, Thunder bolts, Gaia green motes); Off by default (Options > Video > Sword Effects, LANDSTALKER_SWORDFX; tools/patch_swordfx.py; needs patch_own / patch_modernhud)
python3 tools/patch_swordfx.py .deps/genrecomp
# Lighting: flames light the room from the height map geometry, figures cast shadows; Off by default (Options > Graphics > Lighting, LANDSTALKER_LIGHTING; tools/patch_lights.py; needs patch_own / patch_modernhud / patch_swordfx)
python3 tools/patch_lights.py .deps/genrecomp
# Boot colours: Nigel's boots drawn in the equipped boots' colour (only the boot pixels of his poses); Off by default (Options > Graphics > Boot Colors, LANDSTALKER_BOOTCOL; tools/patch_bootcol.py; needs patch_own / patch_swordfx / patch_lights)
python3 tools/patch_bootcol.py .deps/genrecomp
# Enemy Dissolve: defeated enemies burst into particles in their own colours; On by default (Options > Graphics > Enemy Dissolve, LANDSTALKER_DISSOLVE; tools/patch_dissolve.py; needs patch_own / patch_swordfx / patch_lights)
python3 tools/patch_dissolve.py .deps/genrecomp
# Heat Haze: the air above lava, fireplaces and castle standing torches wobbles; On by default (Options > Graphics > Heat Haze, LANDSTALKER_HAZE; tools/patch_haze.py; needs patch_own / patch_subpix / patch_modernhud / patch_dissolve)
python3 tools/patch_haze.py .deps/genrecomp
# Water Reflections: calmer water colour + the figures mirrored on the water; On by default (Options > Graphics > Water Reflections, LANDSTALKER_WATER; tools/patch_water.py; needs patch_own / patch_lights / patch_haze)
python3 tools/patch_water.py .deps/genrecomp
# Cloud Shadows: soft cloud shadows drift over outdoor maps; On by default (Options > Graphics > Cloud Shadows, LANDSTALKER_CLOUDS; tools/patch_clouds.py; needs patch_own / patch_water)
python3 tools/patch_clouds.py .deps/genrecomp
# GPU Filters: scaling + display filters (CRT, CRT Pro, ...) as one OpenGL shader in SDL's GL context, CPU path as fallback; On by default (Options > Display > GPU Filters, LANDSTALKER_GPU; tools/patch_gpu.py)
python3 tools/patch_gpu.py .deps/genrecomp
# GPU lighting (stage GL1 = harness only, nothing changes for the player): LANDSTALKER_GPULT=2 lights the recorded unlit map picture on the GPU and compares with the CPU (tools/patch_gpulight.py; needs patch_lights / patch_bootcol / patch_gpu)
python3 tools/patch_gpulight.py .deps/genrecomp
# test aid: LANDSTALKER_WINSIZE=WxH window size at start (trailer footage in full HD with LANDSTALKER_HIDDEN=1), see tools/patch_winsize.py
python3 tools/patch_winsize.py .deps/genrecomp
# the window remembers its size / position (~/.landstalker_window, GitHub #25), see tools/patch_winmem.py
python3 tools/patch_winmem.py .deps/genrecomp
# Picture composition on the GPU, STEP 4 stage 4a = compare harness only, nothing changes for the player: LANDSTALKER_GPUCOMP=2 composes the map lines on the GPU and compares with lk_own_row (tools/patch_gpucomp.py; needs patch_own / patch_gpu / patch_gpulight)
python3 tools/patch_gpucomp.py .deps/genrecomp
# Own rooms, late part: their lines stay on the CPU picture path (tools/patch_ownroom.py late; after patch_gpucomp.py)
python3 tools/patch_ownroom.py .deps/genrecomp late
# Own figures, late part: lit as figures + their shadows (tools/patch_ownfig.py late; after patch_gpulight.py)
python3 tools/patch_ownfig.py .deps/genrecomp late
# Fighting enemies, late part: in own rooms overlapping figures are drawn by depth (tools/patch_ownfoe.py late; after the light patches)
python3 tools/patch_ownfoe.py .deps/genrecomp late
# Light of a new room prepared in the black frames of the room change (LK_GL5PRE v1, LANDSTALKER_GL5_PRE=0 = old; tools/patch_lightpre.py; needs patch_gpucomp)
python3 tools/patch_lightpre.py .deps/genrecomp
# Texture mods: whole room blocks replaced from <exe dir>/lang/texmods.dat (tools/texmodpack.py from <mods>/textures), CPU + GPU picture, inert without the file (LK_TEXMOD v1, tools/patch_texmod.py; after patch_gpucomp / ownroom / lightpre)
python3 tools/patch_texmod.py .deps/genrecomp
# Animation mods: Nigel - Sprint (and later more) drawn from the player's sheet <mods>/animations/<id>.png via <exe dir>/lang/animmods.dat (tools/animmodpack.py), inert without the file (LK_ANIMMOD v1, tools/patch_animmod.py; needs patch_texmod / patch_sprintanim / patch_bootcol)
python3 tools/patch_animmod.py .deps/genrecomp
# De-Dither on the GPU: the smoothing as a shader pass after the GPU composition, the GPU lines stay on (LK_DDGPU v1, tools/patch_ddgpu.py; CPU de-dither = fallback)
python3 tools/patch_ddgpu.py .deps/genrecomp
# Shader warm-up before the title (LK_SHWARM v1, user 2026-11-11: loading a save froze ~18 s while the GPU light shaders compiled on a cold driver cache): all big GPU programs compiled at the first frame, loading screen 'PREPARING LIGHTING' only when it takes longer than 0.25 s (tools/patch_shaderwarm.py; LANDSTALKER_SHWARM=0 = off)
python3 tools/patch_shaderwarm.py .deps/genrecomp
# The GPU light is set up in the first present (not in the first lit frame), Windows: ask for the fast graphics card, console line with the card (LK_GPUSTART v1, tools/patch_gpustart.py; needs patch_shaderwarm + patch_lightpre)
python3 tools/patch_gpustart.py .deps/genrecomp
# Room map: binding Map (pad L4, key M) = schematic map of the current area over the paused game (data: tools/roommap.py -> build/roommap; tools/patch_roommap.py, docs/MAP.md)
python3 tools/patch_roommap.py .deps/genrecomp
# World map: the Map binding opens the isometric map of all visited rooms (tools/patch_worldmap.py; data from tools/worldmap.py; needs patch_roommap)
python3 tools/patch_worldmap.py .deps/genrecomp
# Music goes on while the map is open: sound-only frames in the game's frame structure (tools/patch_mapmusic.py, LANDSTALKER_MAPMUSIC=0 = silent map)
python3 tools/patch_mapmusic.py .deps/genrecomp
# Mod Workshop step 2: a test page that only shows texts in the game font / Galmuri 11 / DotGothic16 (tools/patch_modws.py; only with LANDSTALKER_WSTEST=1 + F8, docs/MOD_WORKSHOP_PLAN.md)
python3 tools/patch_modws.py .deps/genrecomp
# Keyboard directions rebindable + one-press WASD layout (Options > Keybindings; tools/patch_kbdir.py, needs patch_options / patch_keys / patch_roommap)
python3 tools/patch_kbdir.py .deps/genrecomp
# Kayla's bath scene of the Japanese version (Options > Language / Region > Bath Scene; tools/patch_bath.py, needs patch_options / patch_friday)
python3 tools/patch_bath.py .deps/genrecomp
# German intro captions (Language = Deutsch: the wording of the German release; tools/patch_introde.py, needs patch_lang / patch_bath)
python3 tools/patch_introde.py .deps/genrecomp
# Options page 'Language / Region' (Language, Names, Items, Bath Scene; tools/patch_langpage.py, needs patch_kbdir / patch_bath)
python3 tools/patch_langpage.py .deps/genrecomp
# Alternate D-pad layout: Up / Down / Left / Right = the diagonal axes (Options > Movement > D-Pad, default Original = bit exact; GitHub #22; tools/patch_altpad.py, needs patch_bath / patch_langpage)
python3 tools/patch_altpad.py .deps/genrecomp
# Jump / landing sound on / off: Options > Audio > Jump Sound / Landing Sound (ids 65 / 66, default On = bit exact; tools/patch_jumpsnd.py, needs patch_altpad)
python3 tools/patch_jumpsnd.py menu .deps/genrecomp
# Nigel centred with Full Height: Options > Display > Centered View (id 67, default On since 2026-11-26, Off = original camera; camera offset at the room load + strips above; tools/patch_centre.py, needs patch_wide / patch_tall / patch_altpad)
python3 tools/patch_centre.py .deps/genrecomp
# Key comfort: key doors open when Nigel pushes against them with a key (Options > Comfort > Auto Key Doors, id 68, 0 = original) + the key count in the Modern HUD in dungeons (tools/patch_autokey.py; needs patch_quick / roommap / modernhud / centre)
python3 tools/patch_autokey.py .deps/genrecomp
# Options > Mods opens the Mod Workshop (root row above Quit Game, both option menus; tools/patch_modwsmenu.py, after the other menu patches)
python3 tools/patch_modwsmenu.py .deps/genrecomp
# xBR smoothing: Options > Display > xBR (id 69, after Filter; GitHub #31; the shader is in patch_gpu.py LK_GPU v3; GPU only, ~/.landstalker_xbr, default Off)
python3 tools/patch_xbr.py .deps/genrecomp
# RetroArch slang shaders: Options > Display > RetroArch Shader (id 70, after xBR; presets from <mods>/shaders, run by librashader loaded at run time; tools/patch_rashader.py, tools/get_librashader.sh)
python3 tools/patch_rashader.py .deps/genrecomp
# Texture mods, late part: RetroArch presets get the HD picture of the texture mods (tools/patch_texmod.py late; after patch_rashader.py)
python3 tools/patch_texmod.py .deps/genrecomp late
# Own achievements: 16 for the profile (~/.landstalker_achievements), message + sound, Options > Comfort rows 71..73 (tools/patch_achieve.py, tools/achieve/achieve.c, docs/ACHIEVEMENTS_IDEAS.md)
python3 tools/patch_achieve.py .deps/genrecomp
# The two endings: Options > Language / Region > Ending  Original (treasure lost, JP / DE; default) / Alternate (US / UK: 'We're rich', gold counted) (id 74; tools/patch_ending.py, langbuild block 'ending_jp')
python3 tools/patch_ending.py .deps/genrecomp
# Cheats: Options > Cheats (page 9, ids 75..95; the switches live in the save, a run with cheats unlocks no achievements; GitHub #37; tools/patch_cheats.py, right after patch_ending.py)
python3 tools/patch_cheats.py .deps/genrecomp
# Own songs instead of the game music: <mods>/music/music.json -> build/lang/musicmod.dat (tools/musicmod.py at every start), player tools/musicmod/musicmod.c (tools/patch_musicmod.py; LANDSTALKER_MUSICMOD=0 = off)
python3 tools/patch_musicmod.py .deps/genrecomp
# Quick Items in the Start menu: Modern HUD keeps the two quick discs in the menu; the assigned item's icon flies into its button (Classic + Modern; tools/patch_quickfly.py)
python3 tools/patch_quickfly.py .deps/genrecomp
# a night at the inn ends in the morning: Day / Night clock -> 07:00 at the fade-in after HandleInnStay (GitHub #24; tools/patch_innmorning.py, needs patch_lights / patch_altpad)
python3 tools/patch_innmorning.py .deps/genrecomp
# Options menu in Korean / Japanese (escaped UI text + Galmuri 7 glyph table from tools/uiwide.py; tools/patch_uiwide.py, needs patch_lang / patch_options / patch_iteminfo)
python3 tools/patch_uiwide.py .deps/genrecomp
# Title screen subtitle in the language (own lettering tools/titlefont.py; tools/patch_titlesub.py, needs patch_overlay / patch_lang)
python3 tools/patch_titlesub.py .deps/genrecomp
# CLASSIC / REMAKE (WIP) in place of PROJECT FRIDAY when the 3D remake is on this computer (tools/patch_titlepick.py; needs patch_overlay / patch_titlesub)
python3 tools/patch_titlepick.py .deps/genrecomp
# Hint font (on-screen messages, quick-equip overlay, room map hint) in Cyrillic / Hangul / kana: the language's own glyphs instead of the English text (tools/patch_osdwide.py, GitHub #18; needs patch_uiwide and the drawers' patches)
python3 tools/patch_osdwide.py .deps/genrecomp
# Help line of the selected row in the file select options window, shown in the bar under it (tools/patch_fshelp.py; needs patch_options / patch_uiwide)
python3 tools/patch_fshelp.py .deps/genrecomp
# Start menu bar: a description / option help alone, centred, without the words and the divider (tools/patch_iicenter.py; runs after patch_iteminfo / patch_uiwide)
python3 tools/patch_iicenter.py .deps/genrecomp
# Our own menu texts never start the speech blips (a colon does in the game's text engine; tools/patch_uitalk.py, needs all print loops above)
python3 tools/patch_uitalk.py .deps/genrecomp
# VDP data path step 3.0: path counters in vdp_ctrl.c (LANDSTALKER_VDPCOUNT=file; inert without it; tools/patch_vdpcount.py, docs/SOUND_PLAN.md section 12)
python3 tools/patch_vdpcount.py .deps/genrecomp
# VDP data path of our own (data / control port, registers, DMA; default ours, LANDSTALKER_VDP=gpgx = GPGX's decode, =check = both compared; tools/patch_vdpport.py + tools/lkvdp.c, docs/SOUND_PLAN.md section 12)
python3 tools/patch_vdpport.py .deps/genrecomp
# System start of our own (step 4: gen_reset / io_reset; default ours since step 4.4, LANDSTALKER_BOOT=gpgx = GPGX's start, =check = both compared; tools/patch_boot.py + tools/lkboot.c, docs/SOUND_PLAN.md section 13)
python3 tools/patch_boot.py .deps/genrecomp
# The old renderer's line work off where our renderer draws (step 5.1; default off since LK_CHIPLINE v2, LANDSTALKER_CHIPLINE=1 = rollback; tools/patch_chipline.py, docs/SOUND_PLAN.md section 14)
python3 tools/patch_chipline.py .deps/genrecomp
# Quick save as a real SAVE STATE (whole machine at a GameLoop pass start, own file per file slot; LANDSTALKER_QSTATE=0 = old quick save only; tools/patch_savestate.py; needs quicksave / qsrec / chips / vdpport)
python3 tools/patch_savestate.py .deps/genrecomp
# Save State picker: hold the Save / Load State button = 4 boxes with pictures in a cross (like Quick Equip), the game stands still, A = save / load (tools/patch_statepick.py; needs savestate / qsrec / keys / equip / display / osdwide)
python3 tools/patch_statepick.py .deps/genrecomp

# Expand seeds that land in a bra.w jump table into the whole table
python3 tools/expand_seeds.py "$ROM" recomp.json

# Seed every script entry point (cutscene + character script tables) so the interpreter fallback is not needed for scripts
python3 tools/script_tables.py "$ROM" recomp.json

# Human-readable names for ROM addresses (local file docs/symbols_auto.json, not committed); failure is not fatal
python3 tools/symbolize.py "$ROM" || echo "symbolize: skipped"

# 1. 68000 -> C (output stays local; it is derived from your ROM)
python3 tools/seed_missing.py "$ROM" recomp.json .deps/genrecomp/tools/recompiler/generate.py src/recomp

# 1b. widescreen: entities in the margins get sprite entries (no pop-in), patches the GENERATED sub_004144, see tools/patch_sprcull.py
python3 tools/patch_sprcull.py src/recomp

# 1b2. speech blips on/off option: skips the talk-sound trap in $023104 (tools/patch_talk.py; must run before rename_generated)
python3 tools/patch_talk.py src/recomp
# jump / landing sound option: guards the jump / landing sound traps ($003FCA jump, $0021A0 landing; tools/patch_jumpsnd.py; before rename_generated)
python3 tools/patch_jumpsnd.py gen src/recomp
# Yes / No prompt layout from the language file (tools/patch_yesno.py, docs/TEXT_LAYER.md; must run before rename_generated)
python3 tools/patch_yesno.py src/recomp

# 1c. readable names in the generated C: sub_XXXXXX -> Name_XXXXXX from docs/symbols.json (address stays in the name; must run AFTER patch_sprcull; LANDSTALKER_NONAMES_C=1 = off), see tools/rename_generated.py
python3 tools/rename_generated.py src/recomp

# 2. Compile with the SAME compiler as the release packages (user 2026-11-18 after GitHub #21: the Windows zip and the AppImage build with
#    zig cc = clang through tools/zigbuild.py; a memory bug was invisible with gcc and visible with clang). zig: tools/find_zig.py (pinned version,
#    downloaded once into ~/.cache/project-friday-build).  LANDSTALKER_CC=gcc ./build.sh = the old cmake / gcc build as a second check
#    (it also builds build/genrecomp_build/genrecomp_ref for tools/dogscan.sh / funcdiff).
if [ "${LANDSTALKER_CC:-zig}" = gcc ]; then
    echo "== compile: cmake / gcc (LANDSTALKER_CC=gcc)"
    cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
    cmake --build build -j"$(nproc)"
else
    ZIG="$(python3 tools/find_zig.py)"
    echo "== compile: $ZIG cc (like the release packages)"
    export ZIG_GLOBAL_CACHE_DIR="${ZIG_GLOBAL_CACHE_DIR:-$HOME/.cache/project-friday-build/zigcache}"
    mkdir -p build
    python3 tools/zigbuild.py --cc "$ZIG cc" --out build > build/zigbuild.log 2>&1 || { grep -v '^PROGRESS' build/zigbuild.log | tail -30; echo "zig build FAILED (build/zigbuild.log)" >&2; exit 1; }
    grep -v '^PROGRESS' build/zigbuild.log | tail -4
fi

# 3. Languages: every lang/*.json -> build/lang/<code>.bin + index.txt (derived from your ROM's font and text hashes: local only, tools/langbuild.py, docs/TEXT_LAYER.md)
mkdir -p build/lang
python3 tools/langbuild.py "$ROM" lang build/lang
python3 tools/modpage.py "$ROM" lang || echo "modpage: the mod workshop page was not written (not needed for the game)"   # MOD LAYER: landstalker/Mods/Mod Workshop.html (one file with its data; git-ignored)
# Japanese (the original text) only if YOUR Japanese ROM lies next to the ROM: build/lang/ja.bin from it (tools/jplang.py, lang/ja_map.json = which Japanese string belongs to which English id)
python3 tools/jplang.py "$ROM" build/lang
# room map data (areas, floors, room pictures; local only, ~2 min on all cores, skipped when up to date; tools/roommap.py, docs/MAP.md)
python3 tools/roommap.py "$ROM" build/roommap
# world map data (the isometric map of all rooms, code from Project Tuesday by opojp, MIT; local only, ~1 min, skipped when up to date; tools/worldmap.py)
python3 tools/worldmap.py "$ROM" build/worldmap

# generated functions cut off in the middle of an instruction (bogus function starts): informational
python3 tools/check_splits.py "$ROM" src/recomp 2>&1 | head -12 || true

# Room kit catalogue for own rooms (tools/roomkit_cat.py, from YOUR ROM into build/roomkit.cat; only when a recipe changed; about a minute)
if [ ! -f build/roomkit.cat ] || [ -n "$(find roomkit tools/roomkit_cat.py tools/roomkit.py tools/roomkit_border.py tools/romgfx.py tools/roomterrain.py tools/roomstairs.py data/plants.json -newer build/roomkit.cat 2>/dev/null | head -1)" ]; then
    python3 tools/roomkit_cat.py "$ROM" build/roomkit.cat || echo "roomkit_cat: FAILED (own rooms need it; the game runs without)"
fi
# librashader (RetroArch shaders, MPL-2.0) next to the game when tools/get_librashader.sh fetched it; without it the option row only offers Off
if [ -f .deps/librashader/librashader.so ]; then cp -f .deps/librashader/librashader.so build/ && echo "librashader: build/librashader.so"; else echo "librashader: not present (RetroArch shaders off; tools/get_librashader.sh fetches it)"; fi
echo
echo "Built: build/landstalker"
echo "Run:   build/landstalker \"$ROM\""
echo "Smoke: build/landstalker --headless --frames 600 \"$ROM\""
