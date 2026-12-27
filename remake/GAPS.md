# What the remake still lacks (audit of 2026-12-27 against the ROM)

Compared: all 816 rooms, the flags of all programs, 298 scenes, 2098 lines (1976 are in the remake). Damage: health / attack / gold of the enemies in 111 .. 138 and 355 .. 423, the defence table and the formulas are those of the ROM.

| what | rooms | lines | state |
|---|---|---|---|
| Fahl's contest (beat one monster after the other without being hit, for gold) | 676 | 05AB .. 05C8 | not built, he only greets (furnish.py SAYS) |
| Greenpea's ball game | 672 | 05C9 .. 05D6 | not built, she only greets |
| The old woman's jars | 694 709 (670 705) | 05D7 .. 05DF | not built, flags 3.2 3.3 |
| Casino Arthurlier: roulette, race, toss | 664 665 666 | 080C .. 081C | put off by the user (2026-12-26), hooks in klein_house.gd |
| Curse and hallucination, their cure in the church | churches | 0067 .. 0069, 006C .. 006E | not built (shop.gd) |
| Purin at Madame Yard's | flags 5.2 5.7, scenes 47 48 | 0595 .. 0599 | not built |
| The boy who borrows gold and pays back double | 631, scenes 106 107, flag 20.4 | 0662 .. 0665 | not built |
| The skeleton in the menagerie | 681, scene 105, flag 20.3 | 065F .. 0661 | not built |
| The ribbon that falls down | 32, scenes 111 112 | 065D 065E | not built |
| Dahl machine in the inn | 704, scenes 299 300, flag 41.2 | 0805 .. 0807 | not built |
| Second pier of Mercator | 544 | - | room not built |
| Outside of King Nole's cave (end of the raft) | 498 | - | room not built |
| Lake shrine with magma (version of 523) | 524 | - | not built |

Single lines whose place is not settled: 0082 00BB 00EF .. 00F8 0260 0318 .. 031C 03E4 03E5 050D 0535 0537 0552 059E 059F 05EE 07A2 0852 0857 .. 085D (some may be unused in the original).
Rooms left out on purpose: 139 .. 141 143 (intro has its own scene), 260 261 (lifts go through). The other missing numbers are versions of built rooms.
The scenes were compared by name, not played one by one. That this is not enough showed at once: the words of 62 .. 66 (rooms 269 293 308 333) were in the code but passed over in play, repaired on 2026-12-27 (acts.gd: a HiCutscene always begins a pass); and the three unicorns of 386 stood there as people instead of enemies (see.gd).
