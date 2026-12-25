extends RefCounted
# WHO SOUNDS HOW WHILE HE SPEAKS (user 2026-12-25: 'Charaktere haben generell noch nicht ihren eigenen Sprachsound').  The original has a sound for every figure (SpriteIdToTalkSfx $0290CA: sprite, sound; here SPRITE)
# and for the special ones that speak without a figure (SpecialCharacterSfxList $02913E: Nigel, Friday, Mir, orc king .. ; here NAME).  The sounds themselves are recorded from the player's own game (tools/game_sounds.py --voices).
# OUR OWN CHOICE is only PITCH: many share a sound there (women, men, soldiers and the duke all $48; old man and Kayla $46), so they speak a little higher or lower by kind.
const SPRITE := {1: 0x46, 2: 0x48, 3: 0x45, 11: 0x48, 12: 0x47, 13: 0x45, 14: 0x46, 15: 0x45, 16: 0x48, 47: 0x45, 48: 0x47, 49: 0x49, 50: 0x48, 51: 0x4A, 52: 0x48, 63: 0x47, 64: 0x49, 65: 0x45, 66: 0x48, 67: 0x49, 68: 0x48, 69: 0x48, 70: 0x5B, 71: 0x48, 72: 0x46,
	77: 0x51, 78: 0x51, 79: 0x48, 80: 0x49, 82: 0x55, 105: 0x46, 106: 0x45, 107: 0x47, 109: 0x4A, 110: 0x49, 111: 0x46, 112: 0x48, 115: 0x46, 116: 0x49, 117: 0x48, 118: 0x45, 121: 0x4A, 122: 0x49, 123: 0x51, 124: 0x6A, 128: 0x46, 132: 0x47, 133: 0x41}
const FIGURE := {"OldMan": 1, "massan_villager/Massan": 2, "Boy": 3, "Man_Red": 11, "Woman_Red": 12, "Girl": 13, "Dog": 14, "Chicken": 15, "Priest": 16, "massan_child/Massan_Kind": 47, "massan_woman/Gumi": 49, "Soldier": 50, "Shopkeeper": 51, "Dexter": 52, "Old_Woman": 63,
	"gumi/Gumi": 64, "Gumi_Kind": 65, "Fara_Stake": 66, "Gumi_Praying": 67, "ochre/Massan": 71, "Woman_Brown": 79, "Man_Brown": 80, "Ink": 82, "Kayla": 105, "Wally": 106, "Woman_Blond": 107, "Arthur": 110, "Kayla_Bath": 111, "Duke": 112, "Old_Man_Yellow": 115, "Man_Blue": 116, "Cook": 117,
	"Lara": 118, "Sailor": 121, "Pockets": 122, "Skeleton_White": 123, "Zak": 133}
const NAME := {"nigel": 0x47, "friday": 0x69, "miro": 0x51, "tibor": 0x6B, "orc king": 0x58, "spinner": 0x5B, "pixie": 0x42, "trixie": 0x43, "nole": 0x72, "fahl": 0x46}      # $1000 + 0 1 2 8 3 10 11 12 13 14
const PERSON := {"kayla": 105, "wally": 106, "ink": 82, "linda": 107, "julie": 107, "arthur": 110, "butler": 1, "duke": 112, "ludwig": 11, "maid": 79, "guard": 50, "fortune teller": 63, "shopkeeper": 51, "owner": 51, "dexter": 52, "zak": 133, "lara": 118, "moralis": 128, "mir": 124, "fara": 66, "pockets": 122}
const PITCH := {1: 0.88, 115: 0.84, 63: 0.86, 105: 1.12, 111: 1.12, 107: 1.08, 12: 1.14, 79: 1.2, 71: 1.18, 49: 1.22, 13: 1.1, 47: 0.92, 65: 0.86, 106: 0.8, 118: 0.9, 112: 0.86, 16: 0.92, 52: 0.9, 117: 1.06, 110: 0.9, 122: 1.12, 64: 0.94, 67: 1.1, 66: 1.24, 121: 0.94, "nigel": 0.96}

# [sound, pitch] of a line; name = what stands before it, npc = whom he talks to; [] = nobody speaks (signs, messages)
static func of(name: String, npc: Dictionary) -> Array:
	var who := name.strip_edges().trim_suffix(":").to_lower()
	if NAME.has(who): return [NAME[who], PITCH.get(who, 1.0)]
	var t: int = PERSON.get(who, -1)
	if t < 0:
		if npc.is_empty() or npc.get("kind", "") == "thing": return []
		t = int(npc.get("type", -1))
		if not SPRITE.has(t) and npc.has("node") and is_instance_valid(npc.node): t = _figure(npc.node.get_meta("file", ""))
		if t < 0: t = {"dog": 14, "chicken": 15}.get(npc.get("kind", ""), -1)
	return [SPRITE.get(t, 0x48), PITCH.get(t, 1.0)]

static func _figure(file: String) -> int:
	var best := -1
	var far := 0
	for f in FIGURE:                          # the longest name that fits: Gumi is three different figures
		if file.ends_with("/" + f + ".glb") and f.length() > far:
			best = FIGURE[f]
			far = f.length()
	return best

static var kept := {}
static func sound(folder: String, id: int) -> AudioStream:
	if not kept.has(id):
		var f := folder.path_join("sounds/voice_%02x.wav" % id)
		kept[id] = AudioStreamWAV.load_from_file(f) if FileAccess.file_exists(f) else null
	return kept[id]
