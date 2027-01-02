#!/usr/bin/env python3
"""game_models.py collect | install [--force] | check : the finished GAME MODELS in git (remake/models/) <-> the local asset folder.

User 2026-12-22: the game models the remake uses go into git, they are our own creations; no distance models (game/far, not used any more), no studies.
collect = local -> git (after a figure got its OK), install = git -> local (a fresh machine; existing files that differ stay, --force overwrites them), check = compare.
FIXED LIST on purpose, never a whole folder. Not in it and never to be added:
  - nigel_study/held01 (the user's own likeness, private)
  - massan_square/MassanPlateau, MassanRidge, Steps + MassanTerrain.json (built from the height map of the user's ROM: recipes/massan_terrain.py, massan_steps.py), room data, sounds"""
import os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); GIT = os.path.join(HERE, '..', 'models')
LOCAL = os.environ.get('LANDSTALKER_REMAKE_ASSETS') or os.path.expanduser('~/.landstalker_remake/assets')
N = 'game/near/'
FILES = [N + 'nigel_study/charm01/Nigel.glb', N + 'nigel_study/charm01/SlashArc.glb', 'friday/anim02/Friday.glb', 'friday/anim02/flap.json', N + 'slime/Slime.glb', N + 'old_man/OldMan.glb']
FILES += [N + 'massan_contrast/' + f for f in ('massan_bear01/Massan.glb', 'massan_villager/Massan.glb', 'massan_villager/ochre/Massan_Ocker.glb', 'massan_villager/gumi/Gumi.glb',
                                               'massan_woman/Gumi.glb', 'massan_woman/ochre/Massan.glb', 'massan_child/Massan_Kind.glb', 'massan_child/gumi/Gumi_Kind.glb')]
FILES += [N + 'massan_animals/%s.glb' % f for f in ('Dog', 'Dog_Hurt', 'Chicken')] + [N + 'massan_homes/Massan_%s.glb' % c for c in 'ABCDEFG']
FILES += [N + 'massan_square/%s.glb' % f for f in ('Bear', 'Pine', 'Shrub', 'Fence', 'FenceB', 'FenceCorner', 'FenceEndL', 'FenceEndR')]
FILES += ['money_bag/MoneyBag.glb']
# room 593, the first furnished interior (user 2026-12-22: 'sieht sehr, sehr gut aus'); the shell is built from measured numbers in the recipe, not from the ROM
FILES += ['massan_rooms/Room593_%s.glb' % f for f in ('Floor', 'WallN', 'WallW', 'WallS', 'WallE')] + ['massan_stone/Boulder.glb', 'massan_inn_church/Mat_64.glb']
FILES += ['massan_furniture/%s.glb' % f for f in ('Straw_Bed', 'Jar', 'Shelf', 'Sack', 'Fire_Pit')]
FILES += ['massan_deco/%s.glb' % f for f in ('Flask_Blue', 'Wooden_Figure', 'Glass_Ball', 'Fringe_Hanging', 'Spears', 'Rope_Garland', 'Shield_Round', 'Paper_Note', 'Painted_Cloth', 'Mask')]
# rooms 594 595 599 with their chests (user 2026-12-22: 'Ja, wie von dir geschrieben')
FILES += ['massan_rooms/Room%d_%s.glb' % (r, f) for r in (594, 595) for f in ('Floor', 'WallN', 'WallW', 'WallS', 'WallE')] + ['massan_household/%s.glb' % f for f in ('Chest', 'Chest_Lid', 'Vase', 'Spear_Single')]
FILES += ['massan_furniture/Plank_Chest.glb', 'massan_deco/Stone_Idol.glb', 'massan_inn_church/Mat_48.glb', 'massan_items/EkeEke.glb', 'massan_items/Life_Stock.glb']
# shop, church, inn (user 2026-12-22: 'das sieht alles super aus')
FILES += ['massan_angel/Angel_Statue.glb']
FILES += ['massan_deco/%s.glb' % f for f in ('Axe', 'Church_Window', 'Desk_Bell', 'Flower_Vase', 'Metal_Plate', 'Shield_Planks')]
FILES += ['massan_furniture/%s.glb' % f for f in ('Low_Shelf_1', 'Low_Shelf_3', 'Low_Table', 'Plank_Bench_5', 'Shelf_Tall')]
FILES += ['massan_household/%s.glb' % f for f in ('Angel_Stage', 'Spear_Bar', 'Spear_Short')]
FILES += ['massan_inn_church/%s.glb' % f for f in ('Book_Bench_2', 'Book_Bench_3', 'Carpet_Church', 'Counter', 'Lectern', 'Log_Stairs', 'Mat_Bedroom', 'Mat_Counter', 'Plank_Bench_4', 'Plank_Box_1', 'Rug_Inn')]
FILES += ['massan_items/%s.glb' % f for f in ('Book_AntiCurse', 'Book_Awakening', 'Book_Detox', 'Book_Record', 'Hotel_Register', 'Island_Map')]
FILES += ['massan_rooms/%s.glb' % f for f in ('Room596_Floor', 'Room596_WallN', 'Room596_WallW', 'Room596_WallS', 'Room596_WallE', 'Room597_Floor', 'Room597_WallN', 'Room597_WallW', 'Room597_WallS', 'Room597_WallE', 'Room598_Floor', 'Room598_WallN', 'Room598_WallW', 'Room598_WallS', 'Room598_WallE', 'Room600_Floor', 'Room600_WallN', 'Room600_WallW', 'Room600_WallS', 'Room600_WallE', 'Room600_Steps')]
# the priest of the churches, standing in church 597 (user 2026-12-22: 'Ja, nimm ihn in die Spielmodelle auf')
FILES += [N + 'priest/Priest.glb']
# Pockets in the inn 600, with Stand and Walk (user 2026-12-22: 'Jo, kannst du aufnehmen')
FILES += [N + 'pockets/Pockets.glb']
# HD icons of the HUD discs, rendered from our own models by recipes/hud_icons.py (user 2026-12-22: 'Yep')
FILES += ['hud/Sword.png', 'hud/EkeEke.png']
# small objects from the room editor's cut-outs + the vase in pieces (user 2026-12-22: 'Sehr gut. Mach bitte weiter mit 3D-Modellen')
FILES += ['vase_shards/Vase_Shards.glb'] + ['lamps/%s.glb' % f for f in ('Brazier', 'Brazier_Tall', 'Fire_Chalice', 'Fire_Cup', 'Cauldron', 'Lamp_Jewel', 'Wall_Candles', 'Wall_Lantern', 'Candelabra', 'Candle_Dish')]
FILES += ['wall_things/%s.glb' % f for f in ('Painting', 'Landscape', 'Picture_Small', 'Banner_Tail', 'Pan', 'Axes_Crossed', 'Spear_Rack_Wall', 'Gold_Crest', 'Wall_Rug', 'Banner_Crest', 'Banner_Violet', 'Banner_Striped', 'Emblem', 'Skull_Chain', 'Shield_Metal', 'Wall_Shelf', 'Curtain')]
FILES += ['small_things/%s.glb' % f for f in ('Barrel', 'Stool', 'Crystal_Ball', 'Crystal', 'Skull', 'Bones', 'Bollard')]
# furniture of town and castle, garden, stone and dungeon pieces (user 2026-12-23: 'Sieht alles gut aus')
FILES += ['town_furniture/%s.glb' % f for f in ('Table', 'Table_Long', 'Table_Small', 'Table_Laid', 'Table_Ship', 'Table_Cloth', 'Bed', 'Bunk', 'Wardrobe', 'Bookcase', 'Bookcase_Tall', 'Bookcase_Long', 'Bookcase_Low', 'Drawers', 'Drawers_Tall', 'Drawers_Books', 'Glass_Cabinet', 'Plate_Rack', 'Spear_Rack', 'Counter_High', 'Low_Box', 'Hearth', 'Oven', 'Altar', 'Pew', 'Bed_Stone', 'Bunk_Log', 'Bench_Log', 'Shop_Counter', 'Bench', 'Vase_Green', 'Pot_Big', 'Jewel_Frame', 'Wood_Box')]
FILES += ['castle_furniture/%s.glb' % f for f in ('Bookcase_Castle', 'Wardrobe_Castle', 'Wardrobe_Grand', 'Sideboard_Low', 'Sideboard', 'Plate_Cupboard', 'Dresser', 'Library_Shelf', 'Pool', 'Spear_Rack_Long', 'Bed_Castle', 'Bed_Grand', 'Bed_Guard', 'Armchair', 'Sofa_Castle', 'Sofa_Corner', 'Stool_Castle', 'Dressing_Table', 'Fireplace_Clock', 'Nightstand', 'Nightstand_Small', 'Hotplate', 'Kitchen_Counter', 'Grill', 'Stove', 'Table_Gold', 'Table_Gold_Side', 'Banquet', 'Banquet_Laid', 'Plank_Crate', 'Railing', 'Grand_Piano')]
FILES += ['outdoor_things/%s.glb' % f for f in ('Well_Square', 'Well_Round', 'Planter', 'Tulip_Row', 'Dog_House', 'Reed_Tuft', 'Garden_Fir', 'Log_Store', 'Jetty_Logs', 'Log_Bridge_Short', 'Pit_Rim', 'Stone_Step', 'Stone_Step_Edge', 'Granite_Block', 'Mossy_Cube', 'Stone_Face', 'Shrine_Pillar', 'Slab_Stack', 'Slab_Step', 'Carved_Pier', 'Palace_Podium', 'Crystal_Block_1', 'Crystal_Block_2', 'Crystal_Block_3', 'Light_Pillar', 'Palace_Column', 'Palace_Gallery')]
# sculptures (user 2026-12-23, two marks worked in) and the statue of the Duke cast from his figure (user: 'Passt so, ja')
FILES += ['sculptures/%s.glb' % f for f in ('Dragon_Fire', 'Dragon_Orb', 'Knight', 'Armour_Stand', 'Eye_Hand')] + ['duke_statue/Duke_Statue.glb']
# windows / doors and the big pieces (user 2026-12-23: 'passen')
FILES += ['wall_openings/%s.glb' % f for f in ('Door_Castle', 'Drain_Grate', 'Gate_Castle', 'Slit_Shrine', 'Slit_Stone', 'Wall_Breach', 'Window_Arched', 'Window_Bars', 'Window_Castle', 'Window_House', 'Window_Shop', 'Window_Slit', 'Window_Stained')]
FILES += ['big_things/%s.glb' % f for f in ('Big_Tree', 'Fire_Demon', 'Great_Rug', 'Lava_Fall', 'Lighthouse', 'Rampart_Tower', 'Tree_House', 'Water_Fall')]
# the Duke with his clips and his chair, Sun Stone and lantern, the towns (user 2026-12-23: 'Ja, passt alles')
FILES += [N + 'duke/Duke.glb', 'duke_chair/Duke_Chair.glb', 'big_things/Lighthouse_Dark.glb'] + ['sun_lantern/%s.glb' % f for f in ('Sun_Stone', 'Lantern_Whole', 'Lantern_Broken', 'Lantern_Room', 'Lantern_Room_Broken')]
FILES += ['town_houses/%s.glb' % f for f in ('House_Mercator_1', 'House_Mercator_2', 'House_Mercator_3', 'House_Mercator_4', 'House_Mercator_5', 'House_Mercator_6', 'House_Mercator_7', 'House_Mercator_8', 'House_Mercator_9', 'House_Ryuma_Fr', 'House_Ryuma_Hill', 'House_Ryuma_Left', 'House_Ryuma_Pb', 'House_Ryuma_Pf', 'House_Ryuma_Right', 'House_Verla_B', 'House_Verla_C', 'House_Verla_D', 'House_Verla_E')]
FILES += ['town_things/%s.glb' % f for f in ('Church', 'Church_Path', 'Drawbridge', 'Flower_Patch', 'Flower_Row', 'Tulip_Bed', 'Fountain_Lady', 'Fountain_Lady_Left')]
# Kayla with Stand, Walk, Jump, Whip (user 2026-12-23: 'Passt ja')
FILES += [N + 'kayla/Kayla.glb']
# harbour of Mercator (user 2026-12-23: 'passt' to all of it except the figurehead; the ship waits for the new one)
FILES += ['harbour_things/%s.glb' % f for f in ('Dock_Hut', 'Dock_Crate', 'Crate_Shed', 'Pier_Straight', 'Pier_Short', 'Pier_End')]
FILES += ['ship/Ship.glb']      # with the new figurehead (user 2026-12-23: 'yes passt gut')
# its ground (user 2026-12-23: 'passt so ja'); the sea and the bare earth get their look from godot/flow.gd
FILES += ['harbour_ground/%s.glb' % f for f in ('Cobble_64', 'Cobble_16', 'Quay_64', 'Quay_16', 'Quay_Corner', 'Sand_Small', 'Sand_Big', 'Sea_128')]
# Mir and Lara after the drawings of the manual (user OK 2026-12-24 'passt so')
FILES += [N + 'castle_folk/%s.glb' % f for f in ('Mir', 'Lara')]
# Destel, fitted cloth caps with the existing Stand and Walk clips (2026-12-27)
FILES += [N + 'castle_folk/%s.glb' % f for f in ('Dwarf', 'Dwarf_Woman')]
# Zak after the two official drawings, with the axe he throws (user 2026-12-23: 'passt')
FILES += [N + 'castle_folk/%s.glb' % f for f in ('Zak', 'Zak_Axe')]
# the four harnesses Nigel wears, built on his body (user 2026-12-23: 'much better', 'Das ist viel besser')
FILES += ['steel_breast/Steel_Breast.glb'] + ['nigel_armours/%s.glb' % f for f in ('Chrome_Breast', 'Shell_Breast', 'Hyper_Breast')]
# the waterfall shrine in our own stone (user 2026-12-24: 'passt so ja'); the rooms themselves are built from the ROM's map and stay local
FILES += ['cave_kit/Cave_%s.glb' % f for f in ('Block_48', 'Block_Gold', 'Bridge', 'Fall', 'Fall_High', 'Fall_Small', 'Floor_64', 'Mouth', 'Pillar_16', 'Scree_1', 'Scree_2', 'Stairs', 'Wall_96', 'Wall_Candle')] + ['dungeon_rooms/cave_%s_h.png' % f for f in ('plates', 'crag')]
# the two stone figures on the square of Gumi and the tower below the lantern room (user 2026-12-24: 'ja')
FILES += ['gumi_things/Stone_Totem.glb', 'big_things/Lighthouse_Trunk.glb']
# the houses of eastern Mercator, with the new doors of all town houses (user 2026-12-24: 'ja passt')
FILES += ['mercator_east/House_East_%s.glb' % f for f in 'ABCDEFG']
# the boulder of the landslide on the way to Ryuma (user 2026-12-24: 'passt')
FILES += ['road_things/Landslide_Rock.glb']
# start of the game and opening (user 2026-12-24: 'sieht soweit gut aus'): raft, altar, cave mouth, island, houses of Kalva, sacred tree.  NOT the golden idol (he works on it again later); the stages of Jypta follow the ROM's map and stay local
FILES += ['nole_things/Raft.glb', 'nole_things/Altar.glb', 'swamp_things/Cave_Arch_Ochre.glb', 'intro_stages/Island.glb', N + 'massan_square/Sacred_Tree.glb'] + ['dock_buildings/Kalva_%s.glb' % f for f in ('House', 'Tower', 'Corner', 'Long')]
FILES += [N + 'big_bird/Big_Bird.glb']      # beak rebuilt 2026-12-24
# user 2026-12-24 'Modelle passen so, nimm sie in die Sicherung auf': goat's head of Jypta, gates that stay when a wall fades
FILES += ['intro_stages/Jypta_Goat.glb'] + ['door_arches/Arch_%s.glb' % f for f in ('Cave', 'Nole', 'Keep', 'Mir')]
FILES += [N + 'monsters/Golem_Green_Shards.glb']      # the guards of Jypta crumble (user 2026-12-24: 'das Zerfallen passt')
# session of 2026-12-24 (user: 'ja, in die Sicherung damit'): castle of Mercator from outside and its left court, Kayla in the bath, mushrooms asleep and waddling, mirrored log house of Gumi, Wally and Ink;
# Nigel, Kayla, the old man and Friday (above) have their moving faces since then.  The ROOMS of the castle are rebuilt from lib/castle_rooms_data.py and stay local like those of the towns
FILES += ['castle_front/%s.glb' % f for f in ('Castle_Front', 'Block_Wall', 'Pale_Slab')] + ['castle_court/%s.glb' % f for f in ('Castle_Court', 'Court_Seat')]
FILES += [N + 'castle_folk/Kayla_Bath.glb', N + 'massan_homes/Massan_M.glb', N + 'wally/Wally.glb', N + 'ink/Ink.glb']
FILES += ['mushroom_buds/Buds_%s.glb' % c for c in ('Green', 'Red', 'Black')] + [N + 'monsters/Mushroom_%s.glb' % c for c in ('Green', 'Red', 'Black')]
# the four areas of 2026-12-24: thieves' hideout, crypt and dungeon of Mercator, Mir Tower (user: 'Neue Modelle freigegeben'); the rooms themselves follow the ROM's map and stay local
FILES += ['thieves_things/%s.glb' % f for f in ('Body', 'Dark_Mouth', 'Lithograph', 'Platform_Plank', 'Raft_Dock', 'Treasure_Gate', 'Treasure_Gate_Slab', 'Wall_Candle')]
FILES += ['kerker_things/%s.glb' % f for f in ('Armlet', 'Bowl_Cold', 'Bowl_Fire', 'Far_Pine', 'Fireball', 'Gate_Crypt', 'Gate_Locked', 'Hatch_Open', 'Hatch_Shut', 'Ladder_Tower', 'Shackles', 'Throne_Pit')]
FILES += ['mir_things/%s.glb' % f for f in ('Barrier', 'Curtain', 'Garlic', 'Holy_Sign', 'Key_Door', 'Purple_Jewel', 'Red_Jewel', 'Rug', 'Shelf_32', 'Shelf_48', 'Shelf_80', 'Torch')] + ['mir_tower/Mir_Tower.glb', 'hud/Garlic.png']
# way to Mir's tower: north gate 637 and rocky arch 636 (user 2026-12-25: 'Modelle, okay')
FILES += ['north_gate/%s.glb' % f for f in ('North_Tower_S', 'North_Tower_N', 'Wall_Tower', 'Rock_Bridge')]
# the wall of Mercator (630 633 636) and the gate 454 / 637 (user 2026-12-25: 'die zwei Sachen auch noch in die Sicherung')
FILES += ['city_wall/%s.glb' % f for f in ('City_Wall_16', 'City_Wall_64', 'City_Wall_Holes', 'City_Wall_Corner', 'City_Tower', 'City_Gate', 'Bridge_Apron')] + ['gate_wall/%s.glb' % f for f in ('Guard_Gate', 'Guard_Tower', 'Guard_Wall_A', 'Guard_Wall_B')]
# HEART OF DIAMOND: one folder for what belongs to the new worlds (user 2027-01-02: 'stabmodell + neu erstellte gegner und figuren + Vogel, Feuerdrache und Donnerbiest bitte in einen Unterordner namens Heart of Diamond').
# The staff (recipes/magic_staff.py, magic_staff_roll.py = rolled up, as a thing of the menu; pack_straps.py = loop on the belt; nigel_staff.py = Nigel's clips with it), his three transformations (nigel_forms.py, nigel_forms_moves.py),
# the 14 figures and enemies after the drawings (recipes/drawn/)
HEART = 'Heart of Diamond/'
FILES += [HEART + '%s.glb' % f for f in ('Magic_Staff', 'Magic_Staff_Roll', 'Magic_Staff_Item', 'Staff_Loop', 'Staff_Moves', 'NorthwindBird', 'FireDragon', 'ThunderBeast',
    'Duke_Burnt', 'Kayla_Outfit', 'Zak_Armour', 'Ice_Princess', 'Kuriru', 'Dwarf_Elder', 'Demon_King', 'Dagger_Runner', 'Takeout', 'Mud_Eel', 'Mute', 'Busy_Foot', 'Harpy_Drawn', 'Pale_Wasp')]
# their sounds, reckoned by recipes/forms_sounds.py, nothing of the original (user 2027-01-02: bird 'schon perfekt', 'Drache und Biest passen')
FILES += ['forms_sounds/%s.wav' % f for f in ('beast_appear', 'beast_charge', 'beast_growl', 'beast_hurt', 'beast_ram', 'beast_roar', 'beast_scrape', 'beast_snarl', 'beast_step', 'beast_strike', 'beast_swipe', 'bird_appear', 'bird_cry', 'bird_dive', 'bird_flap', 'bird_gust', 'bird_hurt', 'bird_land', 'bird_peck', 'dragon_appear', 'dragon_fire', 'dragon_flap', 'dragon_hurt', 'dragon_inhale', 'dragon_land', 'dragon_roar', 'dragon_step', 'dragon_swipe', 'staff_lift', 'staff_light', 'staff_thud')]
FILES += [N + 'monsters/Ghost_%s.glb' % c for c in ('Gray', 'Green', 'Blue')]
FILES += [N + 'monsters/Quake_%s.glb' % c for c in ('Grey', 'Gold')]      # animated (recipes/quake_moves.py), room 288
# Keep the new rigged Quake models separate from the animated files loaded in the well.
FILES += [N + 'monsters/quake03/Quake_%s.glb' % c for c in ('Grey', 'Gold')]
FILES += ['klein_things/%s.glb' % f for f in ('Anti_Paralyze', 'Bunny_Chan', 'Bunny_Suit', 'Buyer_Card', 'Casino_Ticket', 'Pawn_Ticket', 'Death_Statue', 'Pink_Book')]      # user 2026-12-27
FILES += [N + 'trees/%s.glb' % f for f in ('Forest_Tree', 'Forest_Large', 'Tibor_Closed', 'Tibor_Open', 'Warp_Closed', 'Warp_Open')]
# Twinkle, the home of the fairies, and Friday's two sisters (462; user 2026-12-27: '1 ja')
FILES += ['twinkle_things/Twinkle_Hole.glb'] + ['twinkle_things/Fairy_House_%s.glb' % c for c in ('Rose', 'Sky', 'Gold', 'Leaf')] + ['friday/anim02/Fairy_%s.glb' % c for c in ('Rose', 'Sky')]
# Codex's figures of 2026-12-26 / 27 with our clips (tools/codex_faces.py, codex_colours.py, gola_moves.py, recipes/codex_figures.py; user 2026-12-27: 'ja', they may be public).  Colours that stand in no room yet go along
FILES += [N + 'townsfolk/%s.glb' % f for f in ('Man_Red', 'Man_Blue', 'Man_Brown', 'Cook', 'Sailor', 'Woman_Red', 'Woman_Blond', 'Woman_Brown', 'Old_Man_Yellow', 'Old_Woman')]
FILES += [N + 'monsters/%s_%s.glb' % (f, c) for f, cs in (('Skeleton', ('White', 'Green', 'Violet')), ('Lizard', ('Green', 'Red', 'Blue')), ('Ninja', ('Black', 'Red', 'Violet')), ('Golem', ('Green', 'White', 'Gold')),
          ('Unicorn', ('Blue', 'Red', 'Green')), ('Spectre', ('Gray', 'Orange', 'Purple')), ('Spinner', ('Red', 'White'))) for c in cs] + [N + 'monsters/Gola.glb', 'labyrinth_things/Ifrit.glb']
# the overview of 158 models (user 2026-12-27: 'A, B, C, F, G Freigabe, H bis auf 158 und 150, Rest Freigabe'); Gaia_Statue, Golden_Statue and EkeEke (above) = Codex's new ones of the same day.
# Second forms after his marks (user the same day: 'ja'): healing grass, logs, boots (recipes/worn_boots.py), stairs with their railing, palace door.
FILES += ['thieves_things/Lithograph_Scene.png']      # companion to the approved relief, scene 104 of room 224
FILES += ['room_things/Detox_Grass.glb', 'labyrinth_items/Logs.glb', 'finale_things/Stair_Step.glb', 'palace_things/Door_Palace.glb', 'palace_things/Door_Demon.glb'] + ['brunnen_things/%s_Boots.glb' % f for f in ('Leather', 'Healing', 'Fireproof')] + ['labyrinth_items/%s_Boots.glb' % f for f in ('Iron', 'Spike')]
FILES += [N + 'monsters/%s.glb' % f for f in ('Giant_Black', 'Giant_Brown', 'Giant_Violet', 'Knight_Gold', 'Knight_Teal', 'Knight_White', 'Mimic_Black', 'Mimic_Blue', 'Mimic_Brown', 'Mummy_Green', 'Mummy_Red', 'Mummy_White', 'Bone_Heap', 'Bone_Heap_Green', 'Bone_Heap_Violet', 'Hood_Mage_Green', 'Hood_Mage_Red', 'Hood_Mage_Yellow', 'Worm_Blue', 'Worm_Green', 'Worm_Red',)]
FILES += ['mummy_heap/%s.glb' % f for f in ('Heap_Green', 'Heap_Red', 'Heap_White',)]
FILES += [N + 'orc/%s.glb' % f for f in ('Orc_dark_red', 'Orc_light_red', 'Orc_yellow',)]
FILES += [N + 'castle_folk/%s.glb' % f for f in ('Arthur', 'Dexter', 'Gnome', 'Moralis', 'Shopkeeper', 'Skeleton_Priest', 'Soldier',)]
FILES += [N + 'nole/%s.glb' % f for f in ('Nole',)]
FILES += [N + 'townsfolk/%s.glb' % f for f in ('Boy', 'Girl',)]
FILES += ['shrine_folk/%s.glb' % f for f in ('Fara_Stake', 'Gumi_Praying',)]
FILES += ['blue_ribbon/%s.glb' % f for f in ('Blue_Ribbon',)]
FILES += ['brunnen_things/%s.glb' % f for f in ('Mind_Repair',)]
FILES += ['kado/%s.glb' % f for f in ('Magic_Sword', 'Shield_Gem', 'Spear_Pair', 'Step_Stone', 'Sword_Rack',)]
FILES += ['labyrinth_items/%s.glb' % f for f in ('Gaia_Sword', 'Gola_Eye', 'Gola_Fang', 'Gola_Horn', 'Gola_Nail', 'Lantern', 'Venus_Stone',)]
FILES += ['room_things/%s.glb' % f for f in ('Dahl', 'Armour_Heap', 'Ball', 'Bottle_Tall', 'Cello', 'Disc', 'Gaia_Statue', 'Golden_Statue', 'Jar_Green', 'Jar_Olive', 'Nail_Board', 'Note_Framed', 'Note_Framed_Red', 'Plates', 'Shelf_Plank', 'Sun_Cloth', 'Tapestry', 'Vent_Grid', 'Vent_Strip', 'Window_Low', 'Window_Three',)]
FILES += ['see_things/%s.glb' % f for f in ('Ice_Sword',)]
FILES += ['shrine_key/%s.glb' % f for f in ('Key',)]
FILES += ['gumi_things/%s.glb' % f for f in ('Bunk_Bed', 'Bunk_Ladder', 'Idol_Stone', 'Low_Shelf_2', 'Mat_32x48', 'Mat_64x48', 'Shelf_48',)]
FILES += ['massan_deco/%s.glb' % f for f in ('Bowl', 'Hanging_Fern',)]
FILES += ['shrine_kit/%s.glb' % f for f in ('Demon_Emblem', 'Log_Stairs',)]
FILES += ['shrine_movers/%s.glb' % f for f in ('Ball_Large', 'Ball_Small', 'Block_Great', 'Crate_Iron', 'Door_Locked', 'Door_Shrine', 'Iron_Gate', 'Platform_Drip', 'Platform_Earth', 'Platform_Stone', 'Platform_Stone_Large', 'Platform_Wood', 'Raft', 'Spike_Ball_Large', 'Spike_Ball_Small', 'Switch_Round', 'Switch_Round_On', 'Switch_Square', 'Switch_Square_On',)]
FILES += ['dock_buildings/%s.glb' % f for f in ('Dock_Bollard', 'Storehouse_A', 'Storehouse_B',)]
FILES += [N + 'massan_square/%s.glb' % f for f in ('SouthBank', 'WestRock',)]
FILES += ['outdoor_things2/%s.glb' % f for f in ('Log_Bridge', 'Signpost',)]
FILES += ['plants_land/%s.glb' % f for f in ('Boulder', 'Pine', 'Shrub',)]
FILES += ['swamp_things/%s.glb' % f for f in ('Boardwalk_32', 'Boardwalk_48', 'Boardwalk_96', 'Cave_Arch', 'Dead_Stumps', 'Dead_Tree_1', 'Dead_Tree_2', 'Dead_Tree_3', 'Fence_Rustic', 'Gate_Recess', 'Paving', 'Rock_Face', 'Rock_Shelf', 'Stone_Gate', 'Stone_Gate_Open', 'Stone_Gate_Slab', 'Swamp_Reeds_16',)]
FILES += ['town_houses/%s.glb' % f for f in ('House_Ryuma_Kado',)]
FILES += ['finale_things/%s.glb' % f for f in ('Gate_Leaf_L', 'Gate_Leaf_R', 'Gola_Claw', 'Gola_Tail', 'Gold_Heap_A', 'Gold_Heap_B', 'Gold_Heap_C', 'Pillar_Foot', 'Pillar_Glass', 'Stair_Gate',)]
FILES += ['labyrinth_things/%s.glb' % f for f in ('Arch_Kazalt', 'Arch_Labyrinth', 'Arch_Labyrinth_Hot', 'Pad_Labyrinth',)]
FILES += ['mine_things/%s.glb' % f for f in ('Arch_Mine', 'Cave_In',)]
FILES += ['palace_things/%s.glb' % f for f in ('Arch_Palace',)]
FILES += ['hud/%s.png' % f for f in ('Idol_Stone', 'Key', 'Key_Flat', 'Money_Bag')]
# Opening stages and the approved serpent idol carried by Nigel in room 141.
FILES += ['intro_stages/Jypta_%s.glb' % f for f in ('Out', 'Deep', 'Vault', 'Idol')]
# pictures the game reads by itself: rock of the caves (godot/cavern.gd), the old map on the counter (shop.gd); found by the trial as a new player, 2026-12-27
FILES += ['cave_kit/cave_crag.png', 'cave_kit/cave_crag_n.png', 'massan_items/Map_face.png']
FILES += ['cave_kit/cave_crag_%s.png' % k for k in ('mine', 'mine_n', 'lava', 'lava_n')]      # the rock of the mines in the colours of the original (tools/cave_colours.py, 2026-12-30)
FILES += ['island_map/Island.png']      # the island as seen in the inns, rendered of our models (user 2026-12-27: 'ja', though its coast follows the drawing of the original)
# names the game puts together itself (lktest/paket/namen.py, 2026-12-27; without lab_rock the labyrinth had white walls): rock of labyrinth / Kazalt, relief of the caves (flow.gd RELIEF), shadow bodies of the plants, steps of Massan (user: ja)
FILES += ['labyrinth_things/lab_rock%s%s.png' % (k, n) for k in ('', '_hot', '_kaz') for n in ('', '_n')] + ['dungeon_rooms/cave_%s_h.png' % k for k in ('floor', 'block', 'rock', 'moss', 'course')]
FILES += ['plants_land/%s_Shade.glb' % k for k in ('Pine', 'Shrub')] + [N + 'massan_square/Steps.glb']
FILES += ['labyrinth_things/Pad_%s.glb' % f for f in ('Palace', 'Hall', 'Nole')]      # warp plates after their drawings, with the new Pad_Labyrinth (2026-12-27)
FILES += ['kazalt_door/Door_Kazalt_%s.glb' % f for f in 'NW']      # battered metal doors of the houses of Kazalt (user 2026-12-30: 'ja die passt so')
FILES += ['greenmaze_things/Maze_%s.glb' % f for f in ('Cave', 'Fall', 'Hollow', 'Mouth', 'Plaza', 'Shaft', 'Slabs', 'Stack', 'Stool', 'Swamp', 'Tunnel', 'Well')]      # Greenmaze as drawn (user 2026-12-27: 'modelle passen'; Stack, Stool of 560 and Well of 567: OK 2026-12-31; Hollow, Dog_Hurt, bridge and wall of 486: 'ja passt so' the same day)
FILES += ['swamp_things/Cliff_Way.glb']      # 148: the way into the cave without a built arch, seen by the user while it was built (2026-12-31)
# Shared terrain paint is separate from cached room geometry (recipes/terrain_paint.py).
FILES += ['terrain_paint/%s.png' % name for name in (
    'cave_n', 'mine', 'lava', 'rust', 'cave', 'kaz',
    'ledge', 'ledge_n', 'blue', 'ochre', 'brick_red', 'pale', 'earth', 'earth_n', 'rose',
    'clay', 'marl', 'well', 'flags', 'flags_n', 'moss_rock', 'moss_earth', 'well_rock', 'olive_rock', 'cobble', 'cobble_n', 'cobble_pale', 'mine_n', 'mine_h', 'lava_flow')]
BLOCKED = ('held', 'far/', 'MassanPlateau', 'MassanRidge', 'MassanTerrain')

# the outdoor areas of 2026-12-26: woods and Greenmaze, Verla, Destel (user the same day: 'neue Einzelmodelle schonmal hoch'; NOT looked at by him yet, what he does not like is changed later)
FILES += ['safety_pass/Safety_Pass.glb']
FILES += ['ost_things/%s.glb' % f for f in ('Axe_Magic', 'Cloth_Blue', 'Field_Helga', 'Fire_Ring', 'Fountain_Dry', 'Ring_Saturn', 'Vine', 'Vine_Roll', 'Whistle')] + ['verla_things/%s.glb' % f for f in ('Cave_Arch_High', 'Thunder_Sword', 'Well_Verla')]
FILES += ['house_kit/House_Kit.glb']      # doors, windows, signs, posts and materials of the houses of any size in own worlds (recipes/house_kit.py, 2027-01-02)
FILES += ['destel_things/%s.glb' % f for f in ('Bed_176x64', 'Bed_32x144', 'Bed_48x128', 'Bed_64x96', 'Bed_80x112', 'Bed_80x80', 'Bed_96x64', 'Hide_Grey', 'House_Destel_A', 'House_Destel_B', 'House_Destel_C', 'House_Destel_C2', 'House_Destel_D', 'House_Destel_D2', 'House_Destel_E',
    'Inn_Destel', 'Ladder_96', 'Lake_Shrine', 'Lava_Bridge', 'Ledge_517', 'Mars_Stone', 'Moon_Stone', 'Nole_Arcade', 'Nole_Stage', 'Nole_Wall', 'Plank_Bed', 'Restoration', 'Stair_Posts', 'Straw_Seat', 'Vine_Shaft', 'Well_Destel')]
def same(a, b): return os.path.exists(a) and os.path.exists(b) and open(a, 'rb').read() == open(b, 'rb').read()
def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'check'; force = '--force' in sys.argv; bad = 0; total = 0
    if mode not in ('collect', 'install', 'check'): sys.exit(__doc__)
    assert not [f for f in FILES if any(b in f for b in BLOCKED)]
    for f in FILES:
        g, l = os.path.join(GIT, f), os.path.join(LOCAL, f); src, dst = (l, g) if mode == 'collect' else (g, l)
        if mode == 'check':
            if not same(g, l): bad += 1; print('different' if os.path.exists(g) and os.path.exists(l) else 'missing in git' if not os.path.exists(g) else 'missing locally', f)
            continue
        if not os.path.exists(src): bad += 1; print('MISSING', src); continue
        total += os.path.getsize(src)
        if same(src, dst): continue
        if mode == 'install' and os.path.exists(dst) and not force: print('kept (differs, --force overwrites):', f); continue
        os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(src, dst); print(mode, f)
    for d, _, fs in os.walk(GIT):   # nothing else may lie in the git folder
        for x in fs:
            r = os.path.relpath(os.path.join(d, x), GIT)
            if r not in FILES and r != 'README.md': bad += 1; print('NOT ON THE LIST:', r)
    print('game_models %s: %d files, %.1f MB, %d problems' % (mode, len(FILES), total / 1e6, bad)); sys.exit(1 if bad else 0)
if __name__ == '__main__': main()
