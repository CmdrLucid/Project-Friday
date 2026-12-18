# More than 15 fighting enemies in own rooms ("Durchwechseln", user 2026-12-15)

User decision (HANDOFF 0a700, 'Weg 1'): every placed enemy moves and attacks every frame with the ORIGINAL enemy code; no own enemy
logic (exactness, and no game code in git). The game has 16 entity slots of $80 bytes at $FF5400 (slot 0 = Nigel, list end = the
first slot whose X byte has bit 7 set). Our own table holds every enemy; within ONE frame the enemies are swapped through slots 1..15
in PAGES and the per-group parts of GameLoop run once per page.

## What the game does per frame (survey 2026-12-15, Sonnet agent, disassembly static reading)

GameLoop $001788 (gamelogic1.asm:22) order and classification:

| call | what | runs |
|---|---|---|
| ProcessFloorType, ProcessControlScript, menu / debug / ladder | player, scripts | once |
| ProcessActionButton $... | pick up / talk / chest, loop 1..15 | once (resident page) |
| HandleDirectionalInput | player move; CheckForCollision / CollisionDetect scan all resident slots (enemies are solid) | once (resident page) |
| j_HandleAttack $010348 -> HandleAttack $015C1C | sword vs slots 1..15 (Flags2 & $82 == $80 = live enemy); damage, death mark (Flags4 bit 2), hit flicker; byte_FF1157 latch (Gaia / charged), g_SwordCharge = 4, charged shot spawn (free slot) | PER PAGE, side effects once |
| sub_10358 -> sub_16220 | dying -> drop IN PLACE (money bag / item box / HideSprite), RNG | per page |
| sub_24F4 | who stands on whom (SpriteUnderneath +30, entity-vs-entity), player on enemy = contact damage | per page |
| sub_21DE | gravity / floor per slot | per page |
| j_UpdateEntities $010300 | AI (BehaviourLUTPtr +32), enemy attack box vs player -> byte_FF1143 / Player_AttackStrength (latched), projectile spawns (sub_19288 free slot) | per page |
| sub_2540 | clear stale SpriteUnderneath | per page |
| sub_1858, sub_17EE | player riding a platform (Player_SpriteUnderneath) | once |
| sub_103D8 -> sub_190D4 | riders follow their supporter | per page |
| sub_1034C -> sub_16420 | APPLY damage to Nigel (byte_FF1143), invulnerability byte_FF1142 | once (after all pages) |
| sub_7274 | player animation | once |
| j_UpdateFrames $010310 | QueuedAction -> AnimationIndex / Frame, Unk0A bit 7 (reload tiles) | per page |
| LoadSprites $00401C | SAT buffer, visible list $FF11DE, per-slot cache $FF1400 + idx * $40, tile DMA (TileSource assigned at room load) | once (resident page); the own renderer draws the other pages itself |
| HUD, scroll, status (sub_10380) | | once |

RAM tied to a slot index outside the slot: $FF1400 + idx * $40 (sprite part cache), $FF11DE visible list (rebuilt every frame),
VRAM tiles per slot (TileSource +06, assigned at room load), SpriteUnderneath +30 / TileCopySource +71 / script BehavParam = offsets
of OTHER slots.

## Design (LK_OWNFOE v4)

* PAGES: an own room with more fighting enemies (waves included) than fit one page uses pages of at most 12 enemies (3 slots stay free
  for projectiles / the charged shot); a page = a full copy of slots 1..15 ($780 bytes) + its $FF1400 cache part ($3C0 bytes).
  Membership is fixed (enemy i is always in page i / 12, same slot): slot links inside a page stay valid.
* LOADING: InitialiseSprites once per page (each call gets that page's records through the stand-in room's offset word as in v1); the
  slots are copied into the page after each call; the resident page is loaded last.
* PER FRAME: each per-page routine is wrapped (func_table): for every non-resident page: page in, original, page out; then the resident
  page runs last and stays in the slots. HandleAttack: globals byte_FF1157 / g_SwordCharge / byte_FF113F as before the first call for
  every page, the state after the resident page's call is kept; a charged shot spawned by a non-resident page call is removed.
* RESIDENT PAGE: chosen once per frame (first wrapped call) = the page with the live enemy nearest to Nigel; it is in the slots for the
  once-per-frame code (player collision, pick-up of its money bags, LoadSprites).
* DRAWING: the own renderer (vdp_render.c lk_o_sprites) draws the entities of the other pages from the pages (ROM frames from graphic /
  animation / frame as for every entity, screen position from the world position like its 'inF' path), with the own colours (v2).
* NOT YET: enemies of different pages may overlap each other; player collision / stand-on only against the resident page; item-box
  uniqueness and ghost generators see one page.

## Status 2026-12-15 (LK_OWNFOE v4, headless + dummy-window pictures, NOT played)

* DONE: pages of 12 (up to 6 = 72 fighting enemies), one InitialiseSprites call per page + sub_1038E (-> sub_19AC8: centre, hit box,
  height map offset) for every enemy of the page (without it the pages not in the slots had centre 0 = not drawable, no sword box);
  the 8 per-page parts wrapped (lk_fo_run; HandleAttack globals as planned); home page = nearest live enemy; the renderer draws the
  other pages (lk_fo_extra -> a copy of the pass state with the enemy in slot 1, lk_o_formula + lk_o_entload + lk_o_sprpiece,
  priority forced to front: their $FF1400 part is only filled by LoadSprites for the slots; own rooms hide figures by the depth rule).
  Verified (lktest/figcat/foe r24.json / r24b.json, LANDSTALKER_OWNFOE_LOG): 24 enemies in 2 pages, both pages move every frame,
  the home page's enemies hit Nigel (63 -> 56 over 1000 frames), the other page's orcs are drawn and walk up to Nigel.
* Test aids: LANDSTALKER_OWNFOE_LOG (pages, renderer counts), LANDSTALKER_OWNFOE_NOEXTRA (other pages not drawn),
  LANDSTALKER_OWNFOE_FRONT (other pages always in front).
* OPEN: waves in rooms with pages (not loaded yet); enemies of different pages overlap each other; Nigel collides / stands only with
  the home page; light + shadows for the other pages' enemies; the draw order between pages (first drawn wins); performance on the Deck
  (user's own test); the extras block sits inside the entity loop of lk_o_sprites (drawn once per figure: correct but wasteful, move it
  after the loop).

## Status 2026-12-15 later (LK_OWNFOE v5, headless, NOT played)

* WAVES WITH PAGES: the "wave" enemies are loaded first (InitialiseSprites in batches of 12 + sub_1038E) into a waiting pool
  (lk_fo_wv / lk_fo_wc); per page slot lk_fo_pt keeps the type of OUR fighting enemy; once per frame (after the animation part)
  every one that is hidden / at X $7F / another type (money bag) counts as defeated, and as many waves go into free page slots
  (the list end while k < 13, so 2 slots stay free, or a hidden slot = the game's own free-slot rule). Verified (r24w.json: 20 + 4
  waves): the 4 waves came into pages 0 / 1 after defeats. Note: with the Gaia sword's charged swing (loc_160B6 = hit ALL enemies)
  the other pages' enemies are hit too (globals restored per page), as the original hits every enemy of the room. [WRONG, fixed in v13:
  HitAll hits only enemies ON SCREEN (+0E), and LK_GAIA blocked the later pages; see 'Status 2026-12-16 afternoon'.]
* NO OVERLAP BETWEEN PAGES: while a page's AI runs (j_UpdateEntities wrapper) and while Nigel moves (HandleDirectionalInput $0018C4,
  wrapped after LK_ORLADDER), every cell touched by the 16 x 16 box of a live enemy of the OTHER pages is raised by 2 and blocked
  ($4000) in g_HeightMap, restored right after. Measured (r24o.json, 24 orcs chasing Nigel, LANDSTALKER_OWNFOE_LOG 'same cell across
  pages', 17 samples over 1300 frames): 0 with the block vs 1-3 without (LANDSTALKER_OWNFOE_NOBLOCK); the first version (one cell
  per enemy) still left 1-2. The orcs still reach and hit Nigel (63 -> 56).
* OPEN (then): draw order between pages (DONE v6 below), light + shadows for the other pages, the extras block inside the entity loop (DONE v6), Deck performance.

## Status 2026-12-15 evening (LK_OWNFOE v6, headless, NOT played)

* DRAW ORDER (user: 'mach mit der Zeichenreihenfolge weiter'): in own rooms a figure pixel that is NEARER (K = (centre x + centre y) / 2
  of the world position, the same K as the scenery rule lk_or_spk) replaces a farther one already drawn; before, the first drawn
  pixel won (the game's sprite table order, which does not know the other pages, and the other pages were drawn last = always behind).
  Effect pieces (K 32767) keep first-wins. Late part of tools/patch_ownfoe.py (build.sh end): the 3 sprite pixel writers' 'already
  drawn' test (LK_LTHIDE form) gets `&& !lk_fo_front(Y, X)`; lk_fo_own = the drawn figures belong to an own room (original rooms
  unchanged). The other pages are now drawn once per frame (after the last figure of the list), not after every figure.
  Verified (rord.json: Nigel + one orc of page 0 behind him + one of page 1 in front): Nigel in front of the orc behind him, the
  front orc over Nigel; Nigel's hurt blink (every other frame, original) made him look missing in single pictures.

## Status 2026-12-15 night (LK_OWNFOE v7, hidden-window GPU pictures, NOT played)

* LIGHT + SHADOWS for the other pages' enemies (user: 'mach mit Licht und Schatten weiter'): while drawing, the 12 nearest to Nigel
  (Manhattan distance of the centres; dropped money bags left out) get light tags 244..255 (game figures 1..16, own figures 200..239,
  statues 240..) on their pixels (lk_lt_ecur); the late part adds them to the light's figure list lk_lt_f (world centre / Z; screen
  anchor through Nigel's world -> screen offset like LK_STATFIG / LK_OWNFIG) while it has room (16). The offset is KEPT from the last
  frame Nigel was in the list: his hurt blink takes him out of the visible list every other frame, and without the kept offset the
  other pages' enemies fell out of the light list in those frames (= flicker). Measured (rord.json, LANDSTALKER_OWNFOE_LOG 'light
  list'): 6 of 6 wanted in every sample after the fix (before: 0 in blink frames). GPU pictures (day + LANDSTALKER_DAYTIME=17.5): the
  other page's orc is lit like the slots' orc. NOT SHOWN: their ground shadows (in this flat test room no figure, not even Nigel,
  casts a visible shadow); to be checked in a room with clear figure shadows. Pixels of other pages' enemies beyond the 12 carry no
  tag (lit like the room, no shadow).
* Test script ~/Project-Friday-Test/lktest/figcat/foe/rungpu.sh (hidden window, Lighting On; LIT=0 = off).

## Status 2026-12-16 (LK_OWNFOE v8 + v9, headless + hidden-window runs on the Deck, NOT played)

* PERFORMANCE (user: 'wissen wir schon wie viele ohne Ruckeln gehen?'): own room 30 x 30 with 0 / 24 / 48 / 72 orcs (perfN.json),
  2100 frames (room from ~957).
  - headless, unpaced (host CPU of the game logic): 11.7 / 12.3 / 12.5 / 12.6 s = +0.56 / 0.70 / 0.79 ms per room frame (of 16.7).
  - hidden window, Lighting On, real time (2100 frames = 35.0 s): 0 = 36.0 s, 24 = 37.5 s, 48 = 39.1 s, 72 = 40.1 s. The cause was NOT
    the Deck: every page run charged Mega Drive cycles, so the EMULATED game loop overran its frame (the original slows down the same
    way when overloaded). v8: the pages not in the slots run with lk_no_charge = 1 (bus.c: no cycles, LK_NCGUARD protects against a
    polling loop); the page in the slots costs what the original's room would. After: 72 = 36.3 s (0 = 36.0 s): 72 enemies run at
    60 frames per second on the Deck (this room, lighting on). Behaviour unchanged (r24o: Nigel 63 -> 55, 0 overlaps).
  - Seen once: a segfault at the END of a hidden-window --frames run (exit() -> xmlCleanupParser while an SDL thread runs, stack only
    passed through lk_fo_run because exit came mid frame): a shutdown race of test runs, not of play. Noted, not chased.
* WAVE APPEAR EFFECT (v9, user idea): a wave enemy blinks for 48 game loop steps when it comes (Flags2 +0C bit 6 = hidden, the bit of
  the game's own blink, toggled every 3 steps, cleared at the end; small rooms in the game loop wrapper, pages after the animation
  part). Pictures (r3.json): lizard + ninja appear blinking.

## Status 2026-12-16 later (LK_OWNFOE v10 / v11, headless pictures, NOT played)

* WAVE APPEAR EFFECT (user: blinking alone 'gefaellt mir noch nicht', chose 'Magisches Funkeln', then: 'sonst mach selbst einen
  Partikeleffekt wie beim Schwert oder Gegner sterben'): a defeated enemy no longer lets the next wave in at once: it SPARKLES first
  for 40 game loop steps (small rooms: state 3; pages: the pool entry is reserved, it goes into a free page slot when the sparkle ends;
  meanwhile it is not in the game: no attack, no hit), then a burst, then it is there with a short blink (18 steps).
  - v10 tried six sprite stars of graphic 104 (the Ifrit's fire star, its LUT colours): big orange fire balls, not 'magic'; graphic
    104 has no small sparkle (its other frames are sword arcs, rings, a puff). Dropped.
  - v11 = own particle effect LK_FOPART v1 (late part, vdp_render.c, built like LK_DISSOLVE: a screen particle buffer mixed into the
    pixel line, with the GPU light form of the dissolve line): per sparkle every frame 6..14 particles (2 x 2 px + a dim cross; gold,
    white, light cyan, deep gold) fly from a ring (26..44 px) to the body middle (16 px above the feet) and get brighter, a soft
    glowing core grows (2 -> 9 px); when it comes, 110 particles burst outwards and fade. Particles hang on the WORLD place (screen point
    recomputed every frame through the camera $FF1200 / $FF1202 with the game's formula incl. its & $7FF: without the mask a place
    up-left of the camera was drawn at y 32840 = invisible).
  - waiting waves of small rooms carry Flags2 bit 6 (hidden) from the load on: the game loop does not run while the room fades in,
    so before they were visible until the first step put the list END mark in front of them.
  - Test aid LANDSTALKER_OWNFOE_WAVETEST=<frame>: from that frame every waiting wave comes as if an enemy had been defeated (pictures
    without fighting: the test save's Gaia sword rains rocks on every charged swing). Pictures: lktest/figcat/foe/partw.png.
  - OPEN: option row for the effect? (memory 'effects optional'): asked the user.

## Status 2026-12-16 evening (LK_OWNFOE v12 = code review of the whole enemy part, user: 'dann Bugpruefung des ganzen Gegner-Teils')

* Shadows of the other pages' enemies CONFIRMED first (user idea: afternoon in-game time): LANDSTALKER_DAYTIME=15, GPU, rsh.json (one
  orc of another page far right): with it in the light list it casts its ground shadow and is lit; with LANDSTALKER_OWNFOE_NOLIGHT=1
  (new test aid) shadow and light are gone (difference picture lktest/figcat/foe/shcmp.png).
* /code-review high over patch_ownfoe.py, ownroom_compose.c, roomed.c, roomkit_cat.py: 5 bugs + 5 nits, ALL fixed:
  1. state of an earlier load survived (an emptied own room got its old pages back): every load resets pages / waves / sparkles first.
  2. records hold 6 bits per cell: enemies at room cells >= 52 were placed wrapped (55 -> game cell 3): after every load the real cell
     goes into slot X / Y / InitX / InitY and sub_1038E recomputes centre / hit box (lk_fo_fixcells). Verified: cell 55,55 -> 67,67, centre 1072.
  3. editor promised 72, arrays held 64 (65..72 vanished): composer / lk_or_t / wave pool 72, composer prints a 'left out' line past 72.
  4. waves were lost when 16 sparkles were active (pool advanced anyway): defeats wait in lk_fo_pend until the sparkle list has room.
  5. small rooms: a wave came back into its OLD slot and overwrote projectiles / Gaia rocks that the game had put there (the list end
     sat on it): a wave now takes a free slot by the game's own rule (list end, or a hidden slot no live enemy of ours holds), its
     record remembers the slot (lk_fo_sl).
  nits: an all-waves room stayed empty (now the first wave comes on entry, editor says so, 8 languages); lk_fo_vent recounted all
  extras per call (now linear, lk_fo_extra continues where it stopped); getenv per enemy and frame in the renderer (cached);
  LANDSTALKER_OWNFOE_FRONT got its comment; $FF1157 named g_GaiaAttackLatch in symbols.json.
* Regression runs after the fixes: small-room waves (r3), only waves (rwave: first comes at 1039), pages + waves (r24w), 24 orcs
  (r24o: Nigel 63 -> 57, 0 overlaps), far cell (rbig).

## Status 2026-12-16 afternoon (LK_OWNFOE v13 = bug test, headless, NOT played)
* All 13 foe rooms rerun (lktest/foebug/suite.sh): no crash; without swings identical to v12. Walk-and-swing runs (walk.sh, walkcheck.py):
  Nigel never stuck between pages.
* BUG: the Gaia / charged swing hit only the page in the slots. (1) HandleAttack_HitAllEnemies $0160B6 skips enemies whose screen
  position +0E is 0 (= off screen); +0E is written only by LoadSprites -> BuildVisibleEntityList $0040F2 -> CheckEntityOnScreen $004144,
  i.e. only for the page in the slots: lk_fo_scrpos computes it the same way (camera $FF1200 / $FF1202, d4 $100, d5 $200,
  a5 = g_VScrollPhase ^ 1) for each page that LoadSprites did not see last frame, and puts the old 4 bytes back after the call.
  (2) LK_GAIA's HandleAttack wrapper lk_h_hatk (tools/patch_gaia.py) turns a charged hit into a plain one while its rocks fall: the
  first page started the rocks, so every later page was blocked; lk_fo_gpass() exempts the other pages of the SAME swing, and
  lk_fo_h_gaia lets GaiaEffect $016712 run once per swing. Off-screen enemies stay unhit, as in the original (user agreed).
  Verified r24o + gaia.txt: 11 + 5 on-screen enemies die at 1540, the 6 off-screen ones live (shots 1600 / 1700).
* Also: own colour tables 16 -> 64 per room; a room without enemies resets them.

## 'Room cleared' (user 2026-12-16; STAGE 1 DONE in LK_OWNFOE v14, see below; chest = later)

User: 'was wir noch brauchen fuer spaeter ist ein Hook fuer alle Gegner der Welle besiegt, damit sich dann z. B. verschlossene Tueren
wieder oeffnen'. Sketch (not started):
* TRIGGER: all fighting enemies of the room defeated, waves included (lk_fo_pt / lk_fo_st already count every defeat; 'cleared' =
  no live enemy of ours left in any page / slot and no wave waiting or sparkling).
* ACTIONS (room file, editor room settings): open a locked exit / door (an exit that stays shut until then), let a chest appear, a
  sound, set a mod flag (later: talk tabs / figures with flags, ROOM_EDITOR_PLAN 'FIGURES' stage 3).
* ORIGINAL to look at first: rooms where a chest appears only after all enemies are defeated (the game's own 'room clear' check,
  chest flags / g_chestCount); reuse its mechanism where possible.
* ORIGINAL (2026-12-16, disassembly): gates / chests that appear after a fight are entities whose behaviour script waits with
  EB_WaitForCondition on trigger TA_02 $010FE8 (no live enemy in slots 1..15), then sets a g_Flags bit; at the next load
  RoomClearFlags $01A9BE hides the room's enemies (CheckFlagsToHideMultipleSprites $01A44C). TA_02 sees only the 15 slots, so own
  rooms count themselves (lk_fo_live: fighting ones, waiting / sparkling waves, every page).
* STAGE 1 (v14): exits "locked": true (editor exit window) -> an original gate on the door cell (103 top edges / 104 bottom edges,
  facing 0 NE / SW, 1 SE / NW; measured on pictures lktest/foebug gates_*.png) + the door cell blocked ($4000) from the first game
  loop step; cleared -> cells restored, gates hidden (X / Y $7F, Flags1 bit 0), bit "clear_flag" set at $FF10A6.. (unused tail of
  g_ChestOpenFlags, saved per slot). Verified headless (lktest/foebug rl.json, lock.sh): Nigel stops at the gate while enemies live
  (lockA), walks out after the last wave died (lockB, room 1024 -> 726), re-entering the cleared room (rl_self.json) loads it without
  enemies and gates (lockC). Test aid LANDSTALKER_OWNFOE_GATES (type:facing per direction).
* LATER (user): a chest appears when cleared (needs chests in own rooms first).
* BUG TEST (v15): gates idle (behaviour 0; their own script opened them when the slots were empty before a wave), shown by us at the first
  loop step; fighting + waves + gates > 15 -> pages; lk_fo_live reads page entities; editor test resets the bit (lk_fo_forget).

## Numbered waves (2026-12-16, LK_OWNFOE v19)
* "wave": 0..9 + "count": 1..20 per fighting figure; composer spreads the count on free cells around it; a wave comes whole when nothing
  of ours lives and nothing sparkles (single path: lk_fo_wnr + states; pages: pool lk_fo_wno / lk_fo_wst + own empty pages for the biggest
  wave, MAXP 8). The one-per-defeat refill (v3 / v5) is gone. Tests: lktest/foebug rwn.json, rwbig.json (WAVETEST), lockB2.

## Trigger areas (2026-12-17/18, LK_OWNFOE v28)
* User: 'when you step on a certain area the doors shut and the fight starts'; general on purpose (other actions later: the ACTIONS list above).
* Room file "triggers": [{"area": [x0, y0, x1, y1], "do": ["fight"]}] (editor cells, game cell = +12, corners inclusive; max 16); composer struct lkr_trig, LKR_TA_FIGHT. A 'fight' area: every fighting enemy's wave +1 (nobody from the start).
* Runtime: lk_fo_hold (set at the room load when a 'fight' area exists and the room is not cleared) blocks waves (lk_fo_step / lk_fo_waves), gates + door cells (lk_fo_lockstep), the clear check; 'after_clear' chests hidden. lk_fo_trigstep (before lk_fo_step) compares Nigel's cell with each area once per visit; 'fight' clears the hold -> gates shut, wave 1 with sparkle. Trigger rooms without locked exits run the clear check too.
* Tests (lktest/mirolauf, tfar / tstart / tband.json, run2.sh / run6.sh INP=walk4.txt): far area = quiet room, gates open; area at the start = fight at once; four band areas = exactly the one walked into fires. Editor: tab 'Triggers' (HANDOFF 0a710).

## Switches (2026-12-18, LK_OWNFOE v29)
* User: 'like the RPG Maker: switches on / off'; floor switches you jump on (brown, then red) that act in this or OTHER rooms. Switch n = bit n (0..207) of the saved pool $FF10A6..$FF10BF (shared with clear_flag bits and chest marks, numbers from <rooms>/marks_used.txt, names in <rooms>/switches.txt).
* Room file: "plates" [{at, kind round | square, switch, hold, do}], exits "switch" + "open_when", chests "switch" + "show_when", areas "switch" + actions switch_on / switch_off (FORMATS 2026-12-18 v29). Composer bits LKR_TA_FIGHT 1, SWON 2, SWOFF 4.
* Floor switch = original entity 85 round_switch (ENTITY_BUTTON) / 84 square_switch (ENTITY_BUTTON_CUBE); template = first original placement (85: room 12 palette line 1, 84: room 21 line 2), behaviour 0, loaded with the chests. Pressed when the player's +30 ($FF5430 PlayerSupportingEntity) = 0x80 * (slot + 1); then facing SW + UpdateEntityFacingAnim $017F0A + the game's switch sound (SND_Switch $6C, inline word at $018C26 inside EB_ActivateSwitch $018C1C); 'hold' plates return to NE as EB_ResetSwitch $018C2C.
* Runtime: lk_fo_lockstep per exit every step (lk_fo_wantshut, gate show / hide, door cell $4000), lk_fo_chupd chests every step, lk_fo_acts actions of areas and plates; a cleared room keeps its switch exits.
* Tests: lktest/schalter (headless, sw2 / sw3 / sw4.json, ja.txt / jb.txt) and regression with mirolauf tfar / tstart / tband: see HANDOFF 0a712. NOT played; room A switch -> room B exit through a real room change not tested. Next wish: action 'Text appears', more actions.
