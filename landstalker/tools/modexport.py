#!/usr/bin/env python3
"""modexport.py MODS_DIR [--songs]: packs the player's own mods into ONE file to pass on (Mod Workshop page 'Mods', MOD_WORKSHOP_PLAN 6; user 2026-12-02
'wie kriegen wir die Datei ggf. retour? die Export-Funktion bräuchte es nach wie vor').

    <mods>/export/Project-Friday-Mods-YYYY-MM-DD_HHMM.zip  with  lang/<code>.json (own texts and names), music/music.json, README.txt
    --songs: also the song files music.json names (the player's own files; music rights are theirs: off by default)
Only the player's own files from the mods folder: no ROM data (the language files hold only the texts the player typed), no reports, no backups, no temporary files.
Prints 'modexport: <path>' (the Mod Workshop shows it).  Writes only inside the mods folder."""
import json, os, sys, time, zipfile

README = """Project-Friday mod (made with the Mod Workshop)

How to use it: unzip it into your Project-Friday 'Mods' folder (the folder with lang/ and music/ inside,
Options > Mods shows where it is), then start the game. Own texts are in lang/<language>.json, songs in music/.
It contains no game data: only the texts and songs of the person who made it.
"""


def export(mods, songs=False):
    mods = os.path.abspath(mods); files = []
    ld = os.path.join(mods, "lang")
    if os.path.isdir(ld):
        for f in sorted(os.listdir(ld)):
            p = os.path.join(ld, f)
            if f.endswith(".json") and not f.endswith(".report.json") and os.path.isfile(p) and not os.path.islink(p):
                try: json.load(open(p, encoding="utf-8-sig"))
                except (OSError, ValueError): print("modexport: %s is damaged, left out" % p); continue
                files.append((p, "lang/" + f))
    md = os.path.join(mods, "music"); mj = os.path.join(md, "music.json")
    if os.path.isfile(mj):
        files.append((mj, "music/music.json"))
        if songs:
            try: pieces = json.load(open(mj, encoding="utf-8-sig")).get("pieces", {})
            except (OSError, ValueError): pieces = {}
            seen = set()
            for e in (pieces.values() if isinstance(pieces, dict) else []):
                f = e.get("file") if isinstance(e, dict) else e if isinstance(e, str) else None
                if not f or os.path.basename(f) != f or f in seen: continue
                p = os.path.join(md, f)
                if os.path.isfile(p) and not os.path.islink(p) and os.path.dirname(os.path.realpath(p)) == os.path.realpath(md): files.append((p, "music/" + f)); seen.add(f)
    if not files:
        print("modexport: nothing to export (no own texts, no music.json)"); return 1
    out = os.path.join(mods, "export"); os.makedirs(out, exist_ok=True)
    path = os.path.join(out, time.strftime("Project-Friday-Mods-%Y-%m-%d_%H%M") + ("-with-songs" if songs else "") + ".zip")
    tmp = path + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("README.txt", README)
        for p, arc in files: z.write(p, arc)
    os.replace(tmp, path)
    print("modexport: %d files" % len(files))
    print("modexport: %s" % path)
    return 0


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if not a: sys.exit(__doc__)
    sys.exit(export(a[0], "--songs" in sys.argv))
