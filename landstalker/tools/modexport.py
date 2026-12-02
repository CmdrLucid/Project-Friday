#!/usr/bin/env python3
"""modexport.py MODS_DIR: packs the player's own TEXTS into ONE file to pass on (Mod Workshop page 'Mods', MOD_WORKSHOP_PLAN 6; user 2026-12-02
'wie kriegen wir die Datei ggf. retour? die Export-Funktion bräuchte es nach wie vor').

    <mods>/export/Project-Friday-Texts-YYYY-MM-DD_HHMM.zip  with  lang/<code>.json (own texts and names) and README.txt
    Texts only (user 2026-12-02: 'Songs nicht, es geht mir nur um die Texte'): no music.json, no songs.
Only the player's own files from the mods folder: no ROM data (the language files hold only the texts the player typed), no reports, no backups, no temporary files.
Prints 'modexport: <path>' and 'modexport-file: <path>' (the Mod Workshop reads the second).  Writes only inside the mods folder."""
import json, os, sys, time, zipfile

README = """Project-Friday mod (made with the Mod Workshop)

How to use it: unzip it into your Project-Friday 'Mods' folder (the folder with lang/ and music/ inside,
Options > Mods shows where it is), then start the game. Own texts are in lang/<language>.json.
It contains no game data: only the texts of the person who made it.
"""


def export(mods):
    mods = os.path.abspath(mods); files = []
    ld = os.path.join(mods, "lang")
    if os.path.isdir(ld):
        for f in sorted(os.listdir(ld)):
            p = os.path.join(ld, f)
            if f.endswith(".json") and not f.endswith(".report.json") and os.path.isfile(p) and not os.path.islink(p):
                try: json.load(open(p, encoding="utf-8-sig"))
                except (OSError, ValueError): print("modexport: %s is damaged, left out" % p); continue
                files.append((p, "lang/" + f))
    if not files:
        print("modexport: nothing to export (no own texts)"); return 1
    out = os.path.join(mods, "export"); os.makedirs(out, exist_ok=True)
    path = os.path.join(out, time.strftime("Project-Friday-Texts-%Y-%m-%d_%H%M") + ".zip")
    tmp = path + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("README.txt", README)
        for p, arc in files: z.write(p, arc)
    os.replace(tmp, path)
    print("modexport: %d files" % len(files))
    print("modexport: %s" % path)
    print("modexport-file: %s" % path)   # the Mod Workshop reads this line (any path form, Windows too)
    return 0


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if not a: sys.exit(__doc__)
    sys.exit(export(a[0]))
