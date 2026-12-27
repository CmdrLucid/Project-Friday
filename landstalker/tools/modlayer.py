#!/usr/bin/env python3
"""modlayer.py: the MOD LAYER (2026-11-22, user: natives should correct texts without editing our JSON; 'auf einer Modding-Ebene').

Where mods live (v3 2026-11-22 night, user: NOTHING outside the Project-Friday folder, nothing placed or fetched elsewhere unasked):
    Windows ZIP:        <unzipped folder>\\Mods\\
    Windows installer:  <install folder>\\Mods\\  (%LOCALAPPDATA%\\Programs\\Project-Friday; the uninstaller leaves it: RMDir of a non-empty folder)
    AppImage:           'Project-Friday Mods' next to the AppImage file (the folder the player put it in)
    Deck dev build:     landstalker/Mods/ in the repository (git-ignored)
    firstrun.py sets LANDSTALKER_MODS for the packages (mods_for_app()); without it: <this tools folder>/../Mods.
    inside:             Mod Workshop.html (the editor, ONE file with its data: sandboxed browsers such as the Deck's Flatpak Chrome /
                        Firefox may read only the file that was opened) and lang/
Layer 1 = language: lang/<code>.json holds ONLY the changed texts, in the blocks of lang/<code>.json, as plain strings:
    {"meta": {"code": "ru", "format": 1}, "strings": {"02E4": "..."}, "names": {"menu:02": "..."},
     "item_dialog": {"item:00": "..."}, "map_areas": {"SWAMP_SHRINE": "..."}, "ui_text": {"Widescreen": "..."}}
The page saves straight into that folder where the browser allows it (Chrome / Edge: folder chosen once) or offers a download that the
player moves into lang/ himself (Firefox).  tools/langbuild.py mixes the mods in when it builds a language (apply(); a refused text keeps
the current translation, lang/<code>.report.json); sync() = rebuild the changed languages + rewrite the page (firstrun.py at every start).
No game data in a mod file: only the modder's own text.

    python3 tools/modlayer.py sync ROM LANG_SRC OUT_LANG     rebuild languages whose mod changed + rewrite the page (what a start does)
    python3 tools/modlayer.py where                          print the mods folder"""
import hashlib, json, os, subprocess, sys

LANG_BLOCKS = ("strings", "names", "item_dialog")     # entries {"h": hash of the English source, "t": text}
NESTED = {"ending_jp": ("ending_jp", "strings"), "items_jp": ("items_jp", "strings"), "items_jp_names": ("items_jp", "names")}   # (2026-12-10) sub-blocks of a language file: Ending = Original (LK_ENDING v1), Items = Japanese lines / names (LK_JPITEMS); mod file: flat {id: text} like 'strings'
LANG_NESTED = tuple(NESTED)
LANG_PLAIN = ("map_areas", "ui_text", "friday", "charnames")   # plain strings (our own keys, no English source); friday = Friday hints {hint id: gentle text} (lang/friday_hints.json); charnames = MOD LAYER 2 character names {names.json key: name} (Names = Localized only)


def data_dir():
    """the launcher's data folder (same rule as firstrun.py DATA)"""
    if os.environ.get("LANDSTALKER_DATA"): return os.environ["LANDSTALKER_DATA"]
    if os.name == "nt":
        return os.path.join(os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Local"), "Project-Friday")
    return os.path.join(os.environ.get("XDG_DATA_HOME") or os.path.join(os.path.expanduser("~"), ".local", "share"), "project-friday")


MODS_NAME = "Mods"                    # inside the Project-Friday folder (ZIP / installer / dev repository)
APPIMAGE_MODS = "Project-Friday Mods"  # next to the AppImage file / the Windows one-file exe
PAGE_NAME = "Mod Workshop.html"


def mods_for_app(app_dir):
    """the mods folder of a package whose files lie in app_dir (firstrun.py HERE): next to the AppImage file for an AppImage (its own
    folder is a read-only mount), else <app_dir>/Mods"""
    app_file = os.environ.get("APPIMAGE") or os.environ.get("PF_ONEFILE")   # PF_ONEFILE: the Windows one-file exe (packaging/launcher_win.c), same rule
    if app_file: return os.path.join(os.path.dirname(os.path.abspath(app_file)), APPIMAGE_MODS)
    return os.path.join(app_dir, MODS_NAME)


def mods_dir():
    return os.environ.get("LANDSTALKER_MODS") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), MODS_NAME)


def sync(rom, src, outdir):
    """what a start does: rebuild every language whose mod file is newer than its built file, or whose mod file was removed since it was
    built with one (<code>.modded from langbuild) (langbuild --only, ~3 s each), then rewrite the workshop page (tools/modpage.py, only when an input changed)"""
    here = os.path.dirname(os.path.abspath(__file__))
    for sub in ("lang", "music", "sounds", "import", "export", "shaders", "textures", "animations"):   # animations: own sheets <id>.png (tools/animmodpack.py)   # shaders: RetroArch slang presets (tools/patch_rashader.py)   # GitHub #30: the player finds the folders the docs name instead of making them (wrong place)
        try:
            os.makedirs(os.path.join(mods_dir(), sub), exist_ok=True)
        except OSError:
            pass
    ml = os.path.join(mods_dir(), "lang")
    todo = []
    if os.path.isdir(ml) and switches()["texts"]:   # own texts switched off (Mod Workshop): no language is built with its mod; the loop below rebuilds those that were
        for f in sorted(os.listdir(ml)):
            code = f[:-5] if f.endswith(".json") and not f.endswith(".report.json") else ""
            out = os.path.join(outdir, code + ".bin")
            if code == "ja":   # Japanese is built from the player's Japanese ROM by tools/jplang.py (Mod Workshop 2026-12-02)
                mk = os.path.join(outdir, "ja.modded")
                try: built = open(mk, encoding="utf-8").read().split("\n")[1].strip()
                except (OSError, IndexError): built = None
                if built != mod_hash("ja"): todo.append("ja")
                continue
            if not code or not os.path.isfile(os.path.join(src, f)):
                if not f.endswith(".report.json") and not f.endswith(".tmp"): print("modlayer: %s in %s is not a mod file of a language (ignored; the file must be named <language>.json, e.g. ru.json)" % (f, ml))
                continue
            mk = os.path.join(outdir, code + ".modded")
            try: built = open(mk, encoding="utf-8").read().split("\n")[1].strip()
            except (OSError, IndexError): built = None
            if not os.path.isfile(out) or built != mod_hash(code): todo.append(code)   # content, not date
    if os.path.isdir(outdir):   # a language built with a mod whose file is gone now (the player deleted it): back to the plain translation (langbuild <code>.modded)
        for f in sorted(os.listdir(outdir)):
            if f.endswith(".modded") and not build_has_mod(f[:-7]) and f[:-7] not in todo: todo.append(f[:-7])
    if todo: print("step: own texts", flush=True)
    for code in todo:
        cmd = [sys.executable, os.path.join(here, "jplang.py"), rom, outdir] if code == "ja" else [sys.executable, os.path.join(here, "langbuild.py"), rom, src, outdir, "--only", code]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        print("modlayer: rebuilt %s (exit %d)" % (code, r.returncode)); sys.stdout.write(r.stdout[-2000:])
    print("step: Mod Workshop page", flush=True)
    r = subprocess.run([sys.executable, os.path.join(here, "modpage.py"), rom, src, mods_dir()], capture_output=True, text=True, timeout=120)
    sys.stdout.write(r.stdout[-2000:] + r.stderr[-2000:])
    print("step: Mod Workshop data", flush=True)
    r = subprocess.run([sys.executable, os.path.join(here, "modwsdata.py"), rom, src, outdir, mods_dir()], capture_output=True, text=True, timeout=120)   # the in-game Mod Workshop's data (outdir/modws.dat, only when an input changed)
    sys.stdout.write(r.stdout[-2000:] + r.stderr[-2000:])
    print("step: textures", flush=True)
    r = subprocess.run([sys.executable, os.path.join(here, "texmodpack.py"), outdir, mods_dir(), rom], capture_output=True, text=True, timeout=600)   # texture mods (<mods>/textures/**/<key>.png -> outdir/texmods.dat, tools/patch_texmod.py)
    sys.stdout.write(r.stdout[-2000:] + r.stderr[-2000:])
    print("step: animations", flush=True)
    r = subprocess.run([sys.executable, os.path.join(here, "animmodpack.py"), outdir, mods_dir(), rom], capture_output=True, text=True, timeout=120)   # animation mods (<mods>/animations/<id>.png -> outdir/animmods.dat, tools/patch_animmod.py)
    sys.stdout.write(r.stdout[-2000:] + r.stderr[-2000:])
    print("step: music", flush=True)
    r = subprocess.run([sys.executable, os.path.join(here, "musicmod.py"), outdir, mods_dir()], capture_output=True, text=True, timeout=60)   # own songs (<mods>/music/music.json -> outdir/musicmod.dat)
    sys.stdout.write(r.stdout[-2000:] + r.stderr[-2000:])


def switches(mods=None):
    """<mods>/switches.json: the Mod Workshop's on / off switches (Mods page; user 2026-12-02 'Musikmods an oder aus, selbiges fuer die Texte'):
    {"music": true, "texts": true, "textures": true, "animations": {"nigel_sprint": true}}; missing / unreadable = everything on (animations: one switch
    per animation id of tools/animmodpack.py ANIMS, page 'Animations').  Off keeps the player's files: only the builds / the game leave them out."""
    try:
        d = json.load(open(os.path.join(mods or mods_dir(), "switches.json"), encoding="utf-8-sig"))
        if not isinstance(d, dict): d = {}
    except (OSError, ValueError): d = {}
    an = d.get("animations") if isinstance(d.get("animations"), dict) else {}
    return {"music": d.get("music", True) is not False, "texts": d.get("texts", True) is not False, "textures": d.get("textures", True) is not False,
            "animations": {k: v is not False for k, v in sorted(an.items()) if isinstance(k, str)}}


def build_lang_mod(code):
    """the language mod a BUILD takes (langbuild / jplang): {} while the own texts are switched off"""
    return load_lang_mod(code) if switches()["texts"] else {}


def build_has_mod(code):
    """a build takes a mod file for code (it exists and the own texts are on)"""
    return switches()["texts"] and os.path.isfile(lang_mod_path(code))


def mod_hash(code):
    """sha1 of the mod file's bytes ('' none): sync rebuilds when it differs from the one the language was built with (a copied / unzipped file keeps an OLD date; test 2026-11-23)"""
    p = lang_mod_path(code)
    try: return hashlib.sha1(open(p, "rb").read()).hexdigest()
    except OSError: return ""


def lang_mod_path(code):
    return os.path.join(mods_dir(), "lang", code + ".json")


READ_ERR = {}   # code -> why the mod file could not be read


def load_lang_mod(code):
    """the language mod of code ({} when there is none or it cannot be read)"""
    p = lang_mod_path(code)
    if not os.path.isfile(p): return {}
    try:
        m = json.load(open(p, encoding="utf-8-sig"))   # utf-8-sig: Windows Notepad writes a BOM (test 2026-11-23: such files were ignored)
        return m if isinstance(m, dict) else {}
    except (OSError, ValueError) as e:
        print("modlayer: %s not read (%s)" % (p, e))
        READ_ERR[code] = str(e)[:200]   # shown on the page (report block 'file'), test 2026-11-23
        return {}


def save_lang_mod(code, mod):
    p = lang_mod_path(code)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    mod = {k: v for k, v in mod.items() if k == "meta" or v}   # empty blocks out
    mod.setdefault("meta", {}).update({"code": code, "format": 1})
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(mod, f, ensure_ascii=False, indent=1, sort_keys=True)
    os.replace(tmp, p)
    return p


def count(mod):
    return sum(len(mod.get(b) or {}) for b in LANG_BLOCKS + LANG_NESTED + LANG_PLAIN)


def block_dict(lang, blk, create=False):
    """the entries of a mod block inside a language file: top-level blocks, or the sub-block of NESTED ({} when missing; create = make it)"""
    if blk in NESTED:
        top, sub = NESTED[blk]
        if create: return lang.setdefault(top, {}).setdefault(sub, {})
        return (lang.get(top) or {}).get(sub) or {}
    return lang.setdefault(blk, {}) if create else lang.get(blk) or {}


def apply(lang, mod, en=None, check=None):
    """lang (a dict of lang/<code>.json) with the mod's texts in place; en = the ROM's English (stringdump.decode_all) for entries that
    are not translated yet (their source hash); check(block, key, text) -> None or the reason a text is refused (the entry then keeps its
    current translation instead of falling back to English).  Returns (texts replaced, [(block, key, reason)] refused)."""
    n, bad = 0, []
    for blk in LANG_BLOCKS:
        if not isinstance(mod.get(blk) or {}, dict): bad.append((blk, "", "not a block of texts (must be {id: text})")); continue   # a list / string block crashed the whole build (test 2026-11-23)
        for k, t in (mod.get(blk) or {}).items():
            if not isinstance(t, str): continue
            why = check(blk, k, t) if check else None
            if why: bad.append((blk, k, why)); continue
            ent = lang.setdefault(blk, {}).get(k)
            if ent is None:
                if en is None or en.get(k) is None: bad.append((blk, k, "no such entry")); continue
                ent = lang[blk][k] = {"h": hashlib.sha1(en[k].encode("utf-8")).hexdigest()[:8]}
            ent["t"] = t; n += 1
    for blk in LANG_NESTED:   # (2026-12-10) only entries the language already has (they carry the hash of their English source)
        if not isinstance(mod.get(blk) or {}, dict): bad.append((blk, "", "not a block of texts (must be {id: text})")); continue
        for k, t in (mod.get(blk) or {}).items():
            if not isinstance(t, str): continue
            why = check(blk, k, t) if check else None
            if why: bad.append((blk, k, why)); continue
            ent = block_dict(lang, blk).get(k)
            if ent is None: bad.append((blk, k, "no such entry")); continue
            ent["t"] = t; n += 1
    for blk in LANG_PLAIN:
        if not isinstance(mod.get(blk) or {}, dict): bad.append((blk, "", "not a block of texts (must be {id: text})")); continue
        for k, t in (mod.get(blk) or {}).items():
            if not isinstance(t, str): continue
            why = check(blk, k, t) if check else None   # MOD LAYER 2: names checked (key known, no codes, length); 2026-11-23: every plain block (codes, length, line breaks, known key)
            if why: bad.append((blk, k, why)); continue
            lang.setdefault(blk, {})[k] = t; n += 1
    return n, bad


def save_report(code, refused):
    """mods/lang/<code>.report.json: the texts the last build refused (shown in the workshop page)"""
    p = os.path.join(mods_dir(), "lang", code + ".report.json")
    if not refused:
        if os.path.isfile(p): os.remove(p)
        return
    json.dump({"refused": [{"block": b, "key": k, "why": w} for b, k, w in refused]}, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def main():
    a = sys.argv[1:]
    if a[:1] == ["where"]: print(mods_dir()); return 0
    if a[:1] == ["sync"] and len(a) == 4: sync(*a[1:]); return 0
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main())
