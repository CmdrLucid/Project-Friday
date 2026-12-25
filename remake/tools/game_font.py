#!/usr/bin/env python3
"""game_font.py [ROM]  -- the game's own letters for the Godot front end, from the user's ROM (local only, never in git): ~/.landstalker_remake/assets/font/main.json.
MainFont ($022E84 -> $02A884): 30 bytes per letter = 15 rows of a word, the 12 high bits are the pixels (landstalker/tools/romtext.py).
The file lists the set pixels of each letter; godot/look.gd draws them as smooth round strokes at any size."""
import json, os, struct, sys

CODES = {**{str(i): 1 + i for i in range(10)}, **{chr(65 + i): 11 + i for i in range(26)}, **{chr(97 + i): 37 + i for i in range(26)},
         "*": 63, ".": 64, ",": 65, "?": 66, "!": 67, "/": 68, ":": 71, "-": 72, "'": 73, "%": 75, "&": 77, "(": 78, ")": 79}

def main():
    rom = open(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("R_ROM") or os.path.expanduser("~/Documents/NonSteamGames/landstalker/landstalker.md"), "rb").read()
    base = struct.unpack(">I", rom[0x22E84:0x22E88])[0]
    out = {}
    for ch, code in CODES.items():
        rows = struct.unpack(">15H", rom[base + 30 * code:base + 30 * code + 30])
        out[ch] = [[x, y] for y, v in enumerate(rows) for x in range(12) if v & (0x8000 >> x)]
    path = os.path.join((os.environ.get("LANDSTALKER_REMAKE_ASSETS") or os.path.expanduser("~/.landstalker_remake/assets")), "font/main.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(out, open(path, "w"))
    print(f"game_font: {len(out)} letters -> {path}")

main()
