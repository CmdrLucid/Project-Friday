# Achievements: BUILT 2026-12-10 (LK_ACH v1, tools/patch_achieve.py + tools/achieve/achieve.c; INDEX status 2026-12-10 night)

## DIRECTION (user 2026-12-01, after the first check)
"RetroAchievements wird mir so kompliziert, da sehe ich jetzt eher unsere eigenen im Spiel, aber trotzdem sollten wir uns die von RecompLauncher vielleicht noch ansehen."
-> **Our own achievements in the game first; the same events can also go to RecompLauncher (Recomp Achievements).** RetroAchievements stays below as a note only.

## DECISIONS (user 2026-12-10)
- Stored **for the whole profile** (all save slots together, like Steam), not per save.
- The easier-difficulty mark of a save locks **only the challenges** (four hearts, time, no Quick Load); story / collection achievements still count.
- **Retroactive:** loading a save where an event already happened unlocks it at once (challenges only from a New Game).
- Treasure hunter = **all chests** opened.
- Draft list (14) in the chat of 2026-12-10: Brueckenbauer (BRIDGE_TO_GUMI_REPAIRED), Ehrengast (ASSISTED_TO_MERCATOR_BANQUET), Ausbruch (Mercator dungeon), Goldener Ritter
  (VERLA_GOLDEN_KNIGHT_KILLED), Lila Juwel (TOOK_PURPLE_JEWEL_IN_MIR_TOWER), Seeschrein (FINISHED_LAKE_SHRINE), Marley (MARLEY_KILLED), Landstalker (ending), all Life Stocks,
  all chests, 5000 gold, four hearts, time challenge, no Quick Load. Open: the time limit (speedrun.com any% US record 1:43:14 by Sagaz, a normal first run is far longer), extra ideas.
- List settled (user 2026-12-10, 16): the 14 above with ONE time challenge Speedstalker = under 3 hours play time (no second tier), plus Voll geruestet (all swords, armours, boots) and Unverwuestlich (finish without Game Over, a challenge). Dropped: enemy count, Friday hints.
- (user 2026-12-10 night) 'Ohne Netz' renamed **Kein Zurueck / No Turning Back** (sounded like 'no internet'); Achievements Off = still counted quietly, no message / sound, no backlog when switched on again; all four challenges can be done in the first run (New Game, 100 % difficulty the whole run).
- (user 2026-12-10 night) The player must SEE the challenge rule: help line of Damage Taken / Enemy HP says 'Below 100 %: no more challenges' while the value would end them (lk_ach_warn; nothing is lost until the game runs with it: the marks are set only while the game loop runs, so switching back inside the menu is harmless); OSD 'NO MORE CHALLENGES IN THIS RUN' once when it happens; the list shows the running run's state (green 'challenges still possible' / red with the reason) and per open challenge 'still possible' / 'lost'. Tested: New Game from an empty slot (input script) -> 'new tracked run' at frame 689; with '25 50' the OSD shows in the intro and the list says why.
- Look: **B** (dark half-transparent strip with a gold edge, own medal) chosen by the user 2026-12-10. Text box conflict raised by the user: the message must never cover a running text box -> user 2026-12-10: **wait** until no text box / menu / fade runs (the unlock is saved at once, only the message waits; at the next start if the game was closed).
- Sound: **D** (own FM two-note stab in the Mega Drive chip's style, ~1 s) chosen by the user 2026-12-10 out of A bell / B arpeggio / C harp / D FM; made by ~/Project-Friday-Test/Mockups/achievements/toene/mk.py (own synthesis, numpy; local only, the game will synthesise it itself or load it from our folder).
- Mock-ups 1 (A menu box, B dark glass strip with gold edge, C outlined HUD text + medal; own medallion icon): ~/Project-Friday-Test/Mockups/achievements/sheet.png (local, not in git).

## EVENTS (measured 2026-12-10, Sonnet research + lead spot checks in the lordmir disassembly / ROM; Options: Achievements On / Off + sound On / Off, default On)
Story flag n = bit (n & 7) of $FF1000 + (n >> 3) (scriptfuncs_flags.asm ConvertFlagNumberToBit); FLAGS.md byte.bit = $FF1000 + byte, bit. ($FF1001 is a temp byte cleared on every room load.)
| achievement | condition | confidence |
|---|---|---|
| Brueckenbauer | $FF1002 bit 2 | landstalker-lib + room action test |
| Ehrengast | $FF1012 bit 4 (flag $94) | verified (the game's progress table scriptflagcheck.asm) |
| Ausbruch | $FF1020 bit 5 ZAK_FLEW_OFF_MERCATOR_DUNGEON (flag $105, 'escaped; castle invaded') | progress table; set point not seen - check with a recording |
| Goldener Ritter | $FF1026 bit 4 | landstalker-lib only - check with a recording |
| Lila Juwel | $FF1017 bit 6 | landstalker-lib + FRIDAY_HINTS |
| Seeschrein | $FF102A bit 5 (flag $155) | verified |
| Marley | $FF1028 bit 0 (flag $140) | verified |
| Landstalker | entry of PlayEndCredits $09EBE0 (only caller CSA_0154_EndSequence; the debug caller needs debug mode); NO save after the ending (EndGame -> title) | verified |
| Lebenskraft | 73 chest ids with content $3E + the 7 shop sold bits $FF102C bits 0..5, 7 (LifestockSoldFlags $009D18); Kazalt's shop (747) has no flag (unlimited) -> NOT MaxHealth | ROM tables + disassembly |
| Schatzjaeger | all 206 used chest ids in $FF1080.. (207 used, max 221; id 120 = room $188 church in cave never sets its bit -> excluded) | verified (OpenChest $09EB9C) |
| Reich | word $FF120E >= 5000 | verified (AddGold clamps 65535) |
| Voll geruestet | inventory nibbles (id >> 1, even = low) >= 1 for items 1..C (4 swords, 4 boots, 4 armours); latch on first sight | verified |
| Vier Herzen | $FF547E == $03FF at PlayEndCredits (only AddToMaxHealth $017848 adds) | verified |
| Speedstalker | $FF0FE2 g_HourCount < 3 at PlayEndCredits (binary words, VBlank counted incl. menus; restored on load) | verified |
| Kein Zurueck (was Ohne Netz) | own mark: Quick Load used in this run | ours |
| Unverwuestlich | own mark: GameOver $0004DC ran in this run (with EkeEke Friday revives = no game over; after a game over the player reloads a save) | verified |
- PER-SAVE MARKS (run started with our build / easier difficulty used / Quick Load used / Game Over seen): $FF10A0..$FF10BF = tail of g_ChestOpenFlags, never touched by the chest code (bytes 0..27 used), saved with the slot, cleared by New Game. Game over -> file select -> the player loads an older save that lacks the mark: so the Game Over mark must ALSO live outside the save (profile file keyed by a run id stored in the marks bytes).

### The heart challenge: finish the game with the starting hearts
- **Nigel starts with 4 hearts** (user's guess confirmed in the reference code: ClearGameData sets Player_CurrentHealth and Player_MaxHealth to `$03FF`; the HUD shows (value + $100) >> 8 = 4).
- The maximum only grows through AddToMaxHealth (`+$0100` = one heart per Life Stock); the reference code calls it in two places: GetItem (shops, gifts from scripts) and
  CheckOpenChest. No code that lowers it was found (the search covered AddToMaxHealth and direct constant writes, not every possible write).
- So the rule can be simple: **Player_MaxHealth is still `$03FF` when the ending starts.** If that search holds, no mark per save is needed for the HEARTS (the maximum never shrinks). The
  difficulty lock still needs its mark, see below.
- Still to check: is any Life Stock forced (a gift in a script or a chest that must be opened)? Healing (EkeEke, church, inn) does not change the maximum;
  whether healing is allowed is the user's choice (default: allowed, the challenge is about the number of hearts).

### Own achievements in the game
A list of events in our own code (story item, boss, ending, heart challenge, ...), kept with the save slot or for the whole profile (decide), a short message, a page in the menu,
texts in all languages. The difficulty lock is checked before an event counts. Offline, no account, everything switchable.

### The message when one is earned (user 2026-12-01: "wie das zum Beispiel bei Xbox Achievements üblich war. Kleiner Soundeffekt vielleicht auch dazu")
- The kind of message everybody knows, but **our own look and our own sound** (nothing copied from Xbox / Steam: neither form, logo nor sound): a panel in the style of the Modern HUD with an own icon,
  "Achievement unlocked" + its name. It slides in, stays about 4 seconds, slides out. Place: bottom centre (the Modern HUD uses top left / right and bottom right); higher up while a text box is open.
- Several at once: one after the other (queue). During room fades, the Start menu, cutscenes and the ending: wait for a free moment; nothing may be lost when the game is closed
  (the unlock is saved at once, the message can come at the next start). The game never pauses for it.
- Drawn on top like the HUD and marked as HUD for the sprint shift (exact pixels, LK_SSHUD v2 idea: no seam), not lit, sharp, all languages, long names tested. `lk_osd_say` is only a text line: a new drawing is needed.
- Sound: short (about 1 second), own recording / synthesis, mixed with the final output (not through the game's sound driver: that would change its state), Effects volume. Rows in the options:
  messages On / Off, sound On / Off. With RecompLauncher running avoid TWO messages (it shows its own): decide which one shows.
- First step: 2 or 3 pictures (mock-ups) and a few sounds for the user to choose, before any code.

### Recomp Achievements (https://github.com/elripalda/RecompAchievements; README, adding-it.md, parts of SPEC.md and the LICENSE read on 2026-12-01)
- Alpha with testers. A small C99 library (plus cJSON and rcheevos) sends messages to RecompLauncher through a local pipe; the launcher does the rest (message, saving,
  account, leaderboards). Started without RecompLauncher it does nothing, so our own list must work on its own.
- Three kinds: native (Xbox 360), memory rules, and **events from our own code (`rl_ach_event("name")`)**. SPEC.md's console list has NO Mega Drive / Genesis, so memory rules do not seem to
  fit today. Events do: our code decides when an event is sent, so **the difficulty lock and the heart rule work exactly as we want** (locked save = event not sent).
  Ask them which `console` value a Mega Drive events list needs.
- The list is a JSON file they host and check; we send our recomp and the list to them. `"bonus": true` = points, but not needed for Beaten / Mastered: fits the heart challenge.
- Ranked / Casual: call `rl_ach_save_loaded()` after every load and `rl_ach_casual("save_state")` after a quick load (both also in the own list if we want the same rule).
  `voids` in a list only names boot profile settings; our options are not covered by it, use `rl_ach_casual` where needed. Decide about sprint, Auto Key Doors, ...
- Licence: their own one (NOT a standard open source licence). Games may use and ship it free of charge, keeping the licence / notices (also rcheevos and cJSON, MIT).
  Launchers need their written permission. Before adding it: read SPEC.md and the code completely, check the licence together with ours, check the Windows build (zig).

### Suggested order
1. The user picks a first list (about 10 to 15, with the heart challenge). 2. Measure the events and the Life Stock question. 3. Own achievements with the difficulty
lock, off / on in the options. 4. Ask RecompLauncher's developer about a Mega Drive list, then an optional test build that also sends the events. Nothing is built before the user says so.

---
# Earlier note the same day: RetroAchievements (not followed for now)

Date 2026-12-01, dev bba3763. User: "prüfen, ob wir RetroAchievements einbinden können ... Achievements wie 'mit 3 / 4 Herzen durchspielen' sollen nicht
freigeschaltet werden können, wenn die Difficulty vereinfacht wird (Damage Taken oder Enemy HP heruntergesetzt) ... nur mal prüfen und als Idee".
Nothing is built, no account was made, nobody was contacted.

## What was found
- **Library:** rcheevos (MIT licence, v12.5.0 of 2026-09-14), part `rc_client`. It checks the achievements on the console's memory. We provide: reading memory,
  HTTPS requests, login, the messages and the list in the game. (https://github.com/RetroAchievements/rcheevos/wiki/rc_client-integration)
- **Our side fits:** the game keeps the original 68000 work RAM at its original addresses (Player_CurrentHealth $FF543E, Player_MaxHealth $FF547E), so the
  existing conditions can in principle be read unchanged. NOT tested; byte order and game identification (hash of the player's own ROM) must be checked first.
- **A Landstalker set exists** (game 561; story achievements, "Speedstalker" = under 3 hours). Comments there name the US ROM; the German ROM is reported as
  not working. Europe was not checked. The site refuses automated access (403, not worked around): this is from search results, the full list and
  whether it has a heart challenge are not known. The user should look at https://retroachievements.org/game/561.
- **No rule for recompiled games was found.** Ask RetroAchievements BEFORE any work (the user writes; Claude can draft the text).
- **Hardcore** needs their approval (https://docs.retroachievements.org/general/hardcore-compliance-requirements.html), among others:
  - publicly available for at least 6 months (our first public release is v0.3.0 of 2026-10-15, so about mid April 2027 at the earliest),
  - an own, honest user agent; an unknown client's hardcore unlocks are counted as softcore ("Casual" in the newer pages),
  - loading save states always blocked (our Quick Save / Load; creating one is allowed), cheats, rewind, slow motion and memory editors off, recorded input playback
    forbidden (our GENRECOMP_INPUTSCRIPT replays, LANDSTALKER_WARP / GOTO and other test aids: off, also as environment variables),
  - casual -> hardcore only with a full reset, the mode must be visible,
  - offline unlocks queued securely, a list of the achievements in the game, Rich Presence and leaderboards, a privacy policy and the licences. With any commercialisation, shipping
    non-commercial cores (our Genesis Plus GX parts) needs written permission from the rights holders.
- Fast forward is allowed according to the search results of their player rules. Ask them about Sprint, Auto Key Doors, Buy Quantity, Fix Ride Objects, No Sprite Limit, game
  fixes, texts / mods and the difficulty options: these change the game, only they can decide that.

## The user's difficulty rule
- Damage Taken and Enemy HP are OUR settings, not in the game's memory: a set on their site cannot see them. The lock must be in our program.
- **Easier** = Damage Taken below 100 % or Enemy HP below 100 % (patch_difficulty.py). 100 % or harder is fine.
- A check at the moment of the unlock is NOT enough: somebody could play on 25 % and switch back before the last boss. So **each save slot needs a permanent
  mark "played with easier settings"**, set as soon as gameplay runs with them, kept until New Game. It must be stored with the save, also with save states, copied slots and
  backups / cloud saves (otherwise an old save could remove it). A save without any record (played before this feature or in another emulator) counts as unknown = no run achievements.
  Files on the player's computer can be edited: this is a fair play rule, not protection against cheating.
- Two possible rules: (1) strict and simple: a marked save unlocks nothing; (2) only run achievements (hearts, finishing the game) are locked. (2) needs a way to
  block single achievements of their set in `rc_client`; not found yet, and they must agree. Own achievements can do (2) easily.
- If the settings are lowered while RetroAchievements is on: ask first ("no achievements for this save from now on"), never silently.

## The heart achievements (RetroAchievements side; the rule itself is in DIRECTION above)
- **We cannot simply add achievements to their set.** A RetroAchievements developer has to make them under their rules; we can only suggest them.

## Ways (recommended order)
1. **Ask RetroAchievements** whether a recompiled game may connect at all, in casual mode first, and how they see the difficulty rule and our options. No code before the answer.
2. If yes: **prototype in casual mode only**, off by default, with the strict lock. Compare the memory conditions with an emulator on the same save.
3. **Hardcore** later, with their approval and everything above.
4. **Alternative: our own achievements in the game** (chosen by the user, see DIRECTION above).

Privacy: login and network only after the player turned it on; store the login token, never the password, only in our own folder; nothing is sent while it is off.
