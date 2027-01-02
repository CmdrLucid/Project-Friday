# TRANSLATION - style guide for the German text and the English 'original tone' text (2026-11-13)

Technique: `docs/TEXT_LAYER.md` (hooks, language file format, langbuild). This file = HOW we write.
Our own text only: no Japanese / German / English ROM text is copied into git (names are the exception: they are needed as data).

## 1. Decisions (user, 2026-11-13)
- Languages: **Deutsch** (`lang/de.json`) and later **English (original tone)** (`lang/en_tone.json`, a separate menu language; the original English stays the untouched default).
- **Tone and personality come from the JAPANESE original** (the first version of the game); content and the split into strings follow the English release, because the game calls the English string ids. Free translation is fine when the feeling stays; not 1:1.
- **Names**: German = the names of the German release 'Die Schätze von König Nolo' (Niels, Flora, Nolo, Herzog / Dux, Merkator, Kasalt, Zack, Juna, Geier, Taler ...); English = the English release names. Option **Names: Localized / Japanese** (LK_LGNAMES v1) swaps in the Japanese originals (Ryle, Kara, Goose ...), table `lang/names.json`.
- **Mixed case** (the German release printed dialogue in capitals only, its font had no lower case); capitals only where the English uses them (shouts, signs).
- **No dialect** in German (the Japanese villagers of Massan speak a strong rural dialect; maybe later a separate fun variant). Old men may sound old-fashioned.
- **System texts**: take the cheekier Japanese variants where they fit better (e.g. trying to make Friday WEAR an item, the island progress told by 'Bunny-chan').

## 2. Characters (from reading the Japanese text; how they should sound)
| Character | Japanese original | English release | German direction |
|---|---|---|---|
| Friday / Flora | childlike, girlish, very emotional; easily offended, jealous, sulks and sticks her tongue out; hates being called 'little one' ('My name is Friday!'); calls the hero by his plain name | tough, sassy American ('The name's Friday, sister!'), outbursts toned down | spontaneous, cheeky, emotional; 'Bäh!', 'Hmpf!', 'Niels, du Blödmann!' allowed; never cool-adult |
| Nigel / Niels | silent hero; others' forms of address show the relation (Mr, young master, big brother, little one) | almost always just 'Nigel' | keep the relation in the address: 'Herr Niels', 'junger Herr', 'großer Bruder', 'Kleiner' |
| Duke Mercator / Herzog | theatrical, condescending, constant creepy chuckle, talks down to the hero | arrogant, chuckle mostly gone | 'Hehehe...', gönnerhaft ('mein lieber Niels'), theatralisch |
| Kayla | diva, high lady laugh 'Ohohoho', calls the hero 'sonny', shrill tantrums | sassy, less over the top | 'Ohohoho!', 'Kleiner', zickig ('Wie ätzend! Kiiih!') |
| Wally / Ink | comic echo duo ('Miss Kayla is beautiful~' / '...beautiful~') | same | keep the echo, drawn-out endings |
| Massan villagers | rural dialect, the boy calls the hero 'big brother' | plain | plain, warm, simple words; the boy says 'großer Bruder' |
| old men (priests, mayors, Gol) | old-man speech, formal address | neutral | gemütlich-altmodisch ('junger Freund', 'so ist es') |
| court people (castle) | very polite | 'thy' style | 'Ihr / Euch / Euer' to the hero |
Everyone else: du to Niels, Sie / Ihr only for nobles and formal staff.

## 3. Glossary (German)
gold = Taler; Duke = Herzog (speaker name Dux); Mercator = Merkator; Kazalt = Kasalt; King Nole = König Nolo; Greenmaze = Grünes Labyrinth; Lake Shrine = Seeschrein; Mir's Tower = Mirs Turm; Swamp Shrine = Sumpfschrein; Pockets = Geier; Teller = Wahrsager; Butler = Diener; Cutter = Waldstein; Royal Guard = Königliche Wache; Princess Lara of Maple = Prinzessin Lara von Ahorn; Greenpea's Playhouse = Grihnpies Spielhaus; Orc King = Ork-König; Twinkle Village = Zwinkerdorf; Diet Dahl = Diät-Dahl; Ekenol Punch = Ekenol-Punsch; Casino Arthurlier = Arthurisches Kasino; lithograph = Steintafel; Golan / Gola Emerald = Golan-Smaragd; Gehenna's Gatekeepers = Torwächter der Hölle; crypt names: Betty Ross, Ruby Stille, Hans Luftläufer, Maria Hysteria, Tim Hell, Lars E., Dirk der Dunkle, Wodini, Sack und Gasse (German release); Dahl = Dahl; EkeEke = Eke-Eke; items: `lang/de.json` names (the German release's item names).

## 4. Writing rules (technical)
- Control codes other than layout (`{Speaker}`, `{Item}`, `{Number}`, `{ContinuePrompt}`, `{WaitInput}` ...) must appear as in the English source (langbuild drops the entry otherwise); `{SoftNewLine}`, `{NewLine}`, pauses are free.
- Names of the cast as placeholders: `{=nigel}`, `{=friday}`, `{=kayla:gen}` (German genitive), keys in `lang/names.json`. Place names are written out.
- `~` in a source line = a fixed space (langwrap keeps it, never breaks there): spaced-out letters (King Nole's ghost 0860..0862), signposts with gaps ('↖~GRÜNES~LABYRINTH~~~DORF~MASSAN~↘'), and sign texts whose first line has no speaker name (Mir's tower 012C..0133 carry {Speaker} but print no name: glue the first line, compare with the English widths).
- Line width: continuation lines <= ~250 px of the text font (letters 5..11 px, space 8), the first line after a speaker name shorter (the name and ': ' come first). Aim for <= 3 lines per page; a 4th / 5th line scrolls smoothly (tested 2026-11-13) but should be rare.
- Item sentences: name first, participle after it (`{Item} gefunden.`), no article before an inserted name (TEXT_LAYER section 6).
- Each entry: `"XXXX": {"h": <sha1[:8] of the English source>, "t": "..."}` (the English source: `~/.landstalker_text/strings_us.json`, local).

## 5. Sources for the translator (local, ROM-derived, never commit)
- English: `~/.landstalker_text/strings_us.json` (tools/stringdump.py).
- Japanese / German release text: `~/Project-Friday-Test/lktest/lang/strings_jp.json`, `strings_de.json` (scratch decoders `tools/jpdump.py` / `tools/dedump.py` there; they read the disassembly's packed assets in `~/Project-Friday-Test/landstalker_disasm`; Japanese voicing marks stand BEFORE the kana in the stream).
- Matching a scene: the string order of JP and EN is similar but not equal (JP 2026 strings, EN 2175: the English split long texts); search by content, `tools/cmp.py` / `align.py` (scratch) pair the script labels.

## 6. Process
Area by area (Massan + Gumi first): read the Japanese scene, note tone / jokes, write the German line and (later) the English 'original tone' line; build; the user plays the area in German and marks what does not fit.

## 7. English (original tone) = `lang/en_tone.json`, menu name 'English (JP)' (done 2026-11-14)
- Since 2026-11-13 night EVERY string is written from the Japanese tone (2110; user: 'genauso gruendlich wie Deutsch'); before only 607 differing ones were listed. Item-dependent lines stay out of the base strings (block items_jp). Sources of the full pass: ~/Project-Friday-Test/lktest/lang/src_en/fullN.py (+ the older blockN.py), tools chkfull.py / chkwrap.py / applyfull.sh there (pages max 3 lines). Names = the English release names (meta names 'en'), Names: Japanese works as for every language.
- Menu name 'English (JP)': 'English (original tone)' is 198 px, the value column of the window menu has 128 px.
- Choices made (Japanese original over the English release): Wally / Ink's echo ('...beautiful~', 'whippy lady'), trying to make Friday WEAR an item, 'Bunny-chan' tells the island progress, the priest's embarrassing secret book (not a spell book), Massan / Gumi / underground folk speak a light country dialect ('ain't', 'ya'), the toothless granny's 'fuga fuga', the Ryuma hotel keeper's 'ya see', drunk Ludwig's 'hic', Madame Yard's = a counseling room for troubled grown-ups (not a ballet studio), Kayla's 'Ohohoho' / 'sonny' / 'Kiiih', the duke's 'kukuku' and 'Nigel, my boy', Mir = the duke's YOUNGER brother, Lara calls Nigel 'big brother' / 'my knight', Fara's 'I wet myself a little' line, the gate chant 'Mar-go Rai-hi ke Mar-go', Friday's 'Bleeeh!', the treasure-sinking ending with 'I'm going! Of course I'm going!'.
- Princess Lara (user 2026-11-29): NOT 'big brother' (the literal onii-chan made her sound like Nigel's sister): 'Mister!' (06D3 06D6 06D7 07B1), 'Sir {=nigel}' once in the tower (07B6, matches her 'my knight'). The children (Massan boy, Purin, the lighthouse girl ...) keep 'big brother'. French: Lara says 'mon prince' everywhere (07B1 / 07B6 had 'grand frère'); de / es / it / ru / uk already 'my prince' (English release); Korean 오라버니 kept (natural for a noble girl).
- Items (LK_JPITEMS v1, TEXT_LAYER section 9): the item-dependent lines (0010, 0019, 001A, 001B, 0080..0086, 087D / 087E) live in each file's block `items_jp` (German: Rosa Heft, Tanga, Bunny-chan, Häschenkostüm; English: Pink Book, T-Back, Bunny-chan, Bunny Suit); the base text matches the original items.
- Kept from the English release on purpose: the crypt riddles (they rhyme and carry the puzzle clues), the frog threat at the underground gate (the Japanese threatens to undress the princess), the farmer's song, the Orc King joke of the gardener (the Japanese line is an untranslatable pun).
- Workflow as for German, sources in ~/Project-Friday-Test/lktest/lang/src_en/blockN.py, `tools/apply.sh N en_tone`.

## 8. French = `lang/fr.json`, menu name 'Francais' (done 2026-11-13)
- Same rule as German / English (JP): tone from the Japanese, content / split from the English release; names and terms of the French release 'Le Tresor du Roi Nole' (Ryle = {=nigel} via names.json 'fr', Duc, Ors, Petit Pois, Labyrinthe Vert, item names like 'Epee Magique'). 'tu' by default, 'vous' for nobles, castle and formal shop staff; Massan / Gumi folk light popular speech; Friday childlike ('Beeh!'); Kayla 'Ohohoho', 'mon petit', 'Kiiih!'; the Duke 'Kukuku', 'mon cher {=nigel}'.
- Accents: LK_LGFR v1 (tools/langbuild.py): e-acute e-grave e-circ e-diaer a-grave a-circ u-grave u-circ u-diaer o-circ i-circ i-diaer c-cedilla + capitals E-acute E-grave E-circ A-grave O-circ C-cedilla; no oe ligature, no other capitals with accents (write A / U / I). Own UI text only e-acute e-grave a-grave e-circ c-cedilla o-circ a-circ (bytes $80..$86).
- No space before ! ? : ; (the wrap would orphan the mark). Item sentences without an article before {Item} ('Trouve: {Item}.').
- Sources and tools (local): ~/Project-Friday-Test/lktest/lang/work_fr/ (RULES.md, glossary.txt, blockN.txt), src_fr/fullN.py, extra_fr.json (names / UI / items_jp), tools chkfull_fr.py / chkwrap_fr.py / applyfull_fr.sh, French release text strings_fr.json (frdump.py; apostrophes lost in that decode).

## 9. Korean = `lang/ko.json`, menu name 'Korean' (done 2026-11-13)
- Translated from the JAPANESE original (user: word order, speech levels and forms of address carry over); content / split from the English release like every language. Names = the Japanese originals in Hangul (names.json 'ko'); particles after a placeholder are chosen for the Korean name (라일이 / 라일을); no particle directly after {Item} ('{Item}, 손에 넣었다.').
- Voices: villagers plain with a light country flavour (~구먼, ~여); old men 하게체; staff 합니다 / 해요체 with '{=nigel} 님'; Friday 반말 ('메롱!'); the Duke '쿠쿠쿠', '{=nigel} 군'; Kayla '오호호호', '꼬마', '끼이익!'; the Massan boy says 형. Gold = 금화 ... 닢. Places: 메르카토르, 류마, 마산, 구미, 바라, 데스텔, 그린메이즈, 미르의 탑.
- Characters: Hangul + the game's ASCII glyphs and arrows; no '~' (fixed space of langwrap), no '…', no Hanja.
- Font: Galmuri 11 (SIL OFL 1.1, lang/OFL-Galmuri.txt), lang/ko_glyphs.dat from tools/kofont.py (needs Galmuri11.bdf from the Galmuri release, kept locally in ~/Project-Friday-Test/lktest/ko/).
- Sources and tools (local): ~/Project-Friday-Test/lktest/lang/work_ko/ (RULES.md, jp_names.txt, blockN.txt), src_ko/fullN.py, extra_ko.json, tools chkfull_ko.py / chkwrap_ko.py / applyfull_ko.sh.
- Start menu item lists: Korean (LK_LGKOMENU v1: Galmuri 7, lang/ko_glyphs7.dat, virtual tiles drawn by the own renderer). Our options pages, help lines and the Start menu bar are Korean since 2026-11-14 (LK_UIWIDE v1, Galmuri 7 / text font); still English: Yes / No and the overlay / OSD messages.

- 2026-11-14 (release 2.0): options menu in Korean and Japanese (LK_UIWIDE v1, tools/uiwide.py + patch_uiwide.py; texts lang/ko.json / lang/ja_map.json 'ui_text', kana only for Japanese, Galmuri 7 kana lang/ja_glyphs7.dat). Friday hints in fr / ko / ja (tools/fridaylang.py). German intro captions (patch_introde.py).
- File select / menu names (2026-11-22): names menu:02..28 from the Japanese original's menu strings (はじめから = 처음부터, save places 'X の教会' = 'X 교회', Kazalt = 카자르트); 00 / 01 stay English (one-letter labels).

## 10. Spanish = `lang/es.json`, menu name 'Espanol' (2026-11-22)
- Same rule: tone from the Japanese, content / split from the English release. Names = the fan translation 'landstalker-es v1' (SetzerGabiani / Paspallas, 2018; only the NAMES were read, user 2026-11-22: 'nichts direkt uebernehmen, nur die Namen'): speakers (Alcalde, Sacerdote, Posadero, Duenyo ...), Duque, Rey Orco, Jefe, item names (Espada Magica, Silbato Einstein ...); that patch used the JAPANESE items (Revista Porno, Tanga, Conejita Oraculo, Traje de Conejita) -> our block items_jp; the base names of those four are ours (Libro de Hechizos, Papeleta de Empenyo, Piedra Oraculo, Pastelito). Cast placeholders resolve to the English names (Nigel, Friday ...).
- Accents: LK_LGES v1 (tools/langbuild.py ACCENTS 'es'): a-e-i-o-u acute, n-tilde, u-diaeresis, inverted ? and !, capitals A E I O U acute, N-tilde, U-diaeresis (Ñ capital: one-row tilde). Own UI text only á é í ó ú ñ ¿ (bytes $80..$86). 'tu' by default, 'usted' for court / formal staff; Wally / Ink drawn-out vowels (NEVER '~' = fixed space).
- Sources and tools (local): ~/Project-Friday-Test/lktest/lang_es/ (mkwork.py worksheets EN / JP / DE / FR, work_es/RULES.md + glossary.txt, src_es/fullNN.json from 11 Sonnet agents + ui_text / map_areas / items_jp / friday_hints, chk.py, apply.sh); fan names ~/Project-Friday-Test/lktest/fanpatches/fan_names_aligned.json (es / it / ru, read from the patched ROM copies; never commit).
- Title subtitle 'LOS TESOROS DEL REY NOLE' (our own lettering, tools/titlefont.py; letter Y added).

## 11. Italian = `lang/it.json`, menu name 'Italiano' (2026-11-22)
- Same rule and pipeline as Spanish (section 10; worksheets work_it/, src_it/, 11 + 1 Sonnet agents, chk.py it, apply.sh it). Names = the fan translation 'Landstalker-ita v1.0' (2006): speakers (Capovillaggio, Prete, Locandiere, Mercante ...), Duca, Re Orco, Boss, item names (Spada di Fuoco, Fischietto di Einstein ...; that patch kept the English-release items, so our block items_jp holds our own Japanese-item names: Rivista Rosa, Perizoma, Coniglietta, Costume da Coniglietta). Places: Tempio del Lago / della Palude / della Cascata, Labirinto Verde, Torre di Mir (the patch's own terms).
- Accents: LK_LGES v1 ACCENTS 'it': à è é ì ò ù í ó ú î + À È É Ì Ò Ù; own UI text only à è é ì ò ù È. 'tu' by default, 'Lei' / 'Voi' for court and formal staff.
- Title subtitle 'I TESORI DI RE NOLE' (our own lettering).

- **Colons (LK_LGQCOLON v1, 2026-11-30, GitHub #28):** a colon (glyph $47) starts the speech blips. Translators and modders may use colons freely: tools/langbuild.py swaps them for a silent twin (same picture) in every text whose English source has neither {Speaker} nor a colon.

- **UI texts (2026-11-30):** colons are silent here too (LK_UITALK v1). Not available: ; = and quotes, capital accents in fr / es (write ETAT, VACIO), the apostrophe in the on-screen messages. Help line: at most about 274 px, measure it. SABR = the four initials of this language's words for sword, armour, boots, ring, never a word.

## 12. Russian = `lang/ru.json`, menu name 'Russkiy' (2026-11-22)
- Same rule and pipeline as es / it (work_ru/, src_ru/, 11 + 1 Sonnet agents; block 04 (0351..0418) first read only EN / DE, revised with the JP lines 2026-11-22 (104 entries)). Names = the Russian fan translation 2.0 (speakers Староста, Священник, Хозяин ..., Герцог, Король-Орк, Босс, Волчок = Spinner, Найджел, Фрайди, Ике-Ике, item names; places Риума, Башня Мира, Озёрное Святилище); names.json 'ru'. Placeholders print the nominative only: sentences are built around it ('Получено: {Item}.', 'предмет "{Item}"').
- Fonts (user 2026-11-22: two fonts like the original game): dialogue = Galmuri 11 Cyrillic (OFL), 8x8 menu / options = Public Pixel (GGBotNet, CC0, lang/CC0-PublicPixel.txt); tools/cyrfont.py -> lang/cyr_glyphs.dat / cyr_glyphs7.dat (shipped). Technique LK_LGCYR v1: the Korean 'wide' path (version 4 file, 16-bit codes, uiwide UI text, KOMN menu trailer) for ru / uk; KOMN item names in TWO rows ($FFFF = next row, patch_lang.py), split at the name's {BreakSpace} / {BreakPoint} / {Hyphen}; codes $80..$86 not used for Cyrillic (UI accent bytes: gap in the help line). Title subtitle stays English (our title lettering has no Cyrillic yet).
- Title subtitle 'СОКРОВИЩА КОРОЛЯ НОУЛА' (LK_TSCYR v1, 2026-11-22, our own Cyrillic capitals in tools/titlefont.py: С О К Р В А Н Т Е reuse the Latin masks, Б И Л У Я Щ drawn new; Щ has a 2-row tail below the line, so that text is 22 rows high).
- 2026-11-30 native speaker revision (paul-met, GitHub #18, HANDOFF 0a572): full words instead of abbreviations; innkeepers 'Трактирщик / Трактирщица' (owners 'Хозяин'), 'солнечный кристалл', the four equipment stones = 'Кольцо ...', Life Stock = 'Ячейка здоровья', item names with a small second word. Kept ours: '(Language)', 'Литография', 'Ноул', {=einstein}. Help lines up to about 274 px; the 8x8 menu / help font has no quotes, ; or =; SABR = four initials of the equipment words, not a word.
- 2026-12-26 third revision (paul-met, HANDOFF 0a833): item names that fit into 9 tiles have no {BreakSpace} (one menu row); 'К выбору слота' for To File Select.

## 13. Ukrainian = `lang/uk.json`, menu name 'Ukrainska' (2026-11-22)
- Same pipeline as Russian (work_uk / src_uk, chk.py uk = Ukrainian letters only, no ы э ъ ё). NAMES ARE OURS (no fan translation): derived from the Russian fan names / the Japanese originals (Найджел, Фрайді, Кейла, Воллі, Дзиґа = Spinner, Іке-Іке, Ріума, Вежа Міра, speakers Господар / Господиня / Власник / Мер / Ворожка ...); the user cannot judge them: NATIVE SPEAKER FEEDBACK NEEDED (user 2026-11-22). Fara = Фера everywhere.
- Same fonts as Russian (і ї є ґ in Galmuri 11 and Public Pixel). The runtime language list held 8 entries (English + 7): raised to 16 (patch_lang.py) because ru / uk / ja made 10.
- Title subtitle 'СКАРБИ КОРОЛЯ НОУЛА' (LK_TSCYR v1, same letters as Russian).

## 14. Brazilian Portuguese = `lang/pt.json`, menu name 'Portugues' (2026-12-30)
- Same rule as Spanish / Italian: content / split from the English release, tone after our own Spanish text (which follows the Japanese). Every dialogue line is ours (made with Claude). A Brazilian fan translation (probably Monkey's Traduções v1.0; no permission asked) gave NAMES and item terms (Prefeito, Padre, Cartomante, Mordomo, Chefe, Colete ..., Pedra de ..., Cristal Vital). Afterwards it was read next to ours (2112 lines) only to find mistakes: the English text decided and the 46 corrections were written fresh, no line was copied. Cast names = the English release.
- Brazilian, not European, Portuguese: 'você' by default, 'o senhor / a senhora' and 'Vossa Alteza' for court people. Kayla 'Ohohoho', 'garotinho', 'Kiiih!'; the Duke 'Kukuku', 'meu caro {=nigel}'; children say 'irmãozão', Lara 'meu príncipe'. Item sentences without an article before {Item} ('Encontrou: {Item}.').
- Accents: LK_LGPT v1 (tools/langbuild.py ACCENTS 'pt'): ã ç á é í ó ê õ ú â ô à + É Ã Ç Á Ó Ê Í. There is no capital Ú Â Ô Õ À (19 free codes): reword or write without the accent. Own UI text has all twelve lower case accents: bytes $87..$8B (codes $75, $76, $56..$58) were added to lk_chr (tools/patch_options.py); Cyrillic therefore keeps clear of $80..$8B.
- Title subtitle 'OS TESOUROS DO REI NOLE' (our own lettering, existing letters).

## Ending = Original (block `ending_jp`, 2026-12-10, LK_ENDING v1)
- Options > Language / Region > Ending: Original (default) shows the Japanese story (the treasure sinks into the depths, no gold) instead of the English release's 'We're rich'. Every language file has a block `ending_jp` with strings 086B..0875 (written with `tools/langwrap.py ROM lang/xx.json src.json --ending-jp`; same hash / control codes as the English source); English: `lang/en_ending.json`; Japanese: `lang/ja_map.json` block `ending_jp` = the Japanese ROM strings 2010..2018 (086F own line), and the normal 086B..0875 of ja are own kana lines for Alternate. German follows the German ROM (05CA..05D2). Translated by Claude from the Japanese ROM: a native speaker may polish them. Option words: ui_text keys 'Ending', 'Original ending', 'Alternate ending' (own keys: 'Alternate' of id 64 means 'diagonal' in Japanese) and the two help lines.
