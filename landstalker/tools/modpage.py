#!/usr/bin/env python3
"""modpage.py ROM LANG_SRC [MODS_DIR]: writes the MOD WORKSHOP page into the user's mods folder (MOD LAYER, 2026-11-22; user: 'die HTML-Seite im
Mod-Folder zum Aufrufen', and NO local server on the player's computer).

    <mods>/Mod Workshop.html      the editor (tools/modpage.html, opened with a double click, works from the disk) WITH its data inside (v2
                                  2026-11-22 night: a separate workshop/data.js was invisible to the Deck's sandboxed Flatpak browsers, they
                                  may read only the opened file): per language id, current translation, the user's mod texts and the last
                                  build's refused list, plus the original English decoded from the user's OWN ROM (stays on this computer, never shipped)
The page keeps unsaved edits in the browser and saves <mods>/lang/<code>.json (Chrome / Edge: folder chosen once) or as a download the player
moves there (Firefox); the next start rebuilds that language (tools/modlayer.py sync).  Rewritten only when an input changed (stamp in line 2 of the page)."""
import json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import modlayer   # noqa: E402

SKIP = ("friday_hints.json", "names.json", "en_items.json", "en_ending.json", "ja_map.json")
BLOCK_ORDER = ("names", "map_areas", "item_dialog", "strings", "ui_text")   # + "friday" (Friday hints) + "charnames" (MOD LAYER 2, own navigation entry)



def ui_keys():
    """tools/ui_keys.json (tools/uikeys.py): every UI text the game translates; [] when the file is missing (an old install)"""
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui_keys.json")
    try: return json.load(open(p, encoding="utf-8"))
    except (OSError, ValueError): return []

def inputs(src, mods, rom):
    fs = [rom, os.path.join(HERE, "modpage.html"), os.path.join(HERE, "ui_keys.json")] + [os.path.join(src, f) for f in sorted(os.listdir(src)) if f.endswith(".json")]
    ml = os.path.join(mods, "lang")
    if os.path.isdir(ml): fs += [os.path.join(ml, f) for f in sorted(os.listdir(ml))]
    return "|".join("%s:%d" % (os.path.basename(f), int(os.path.getmtime(f))) for f in fs if os.path.isfile(f))


def font_chars(lang, code):
    """the letters the game's text font has for this language (a hint on the page while typing; the build decides: langbuild text_trial)"""
    import langbuild as lb, stringdump as sd
    base = lang.get("meta", {}).get("names", code[:2]); ch = set(sd.MAIN) | {" ", "~"}
    if base in lb.ACCENTS: ch |= set(lb.ACCENTS[base][0])
    elif base not in lb.WIDE_LANGS: ch |= set(lb.EXTRA_DE)   # (de / English; not ru / uk / ko: 'ä' is refused there)
    if base in lb.WIDE_LANGS:
        for cp in range(0x400, 0x500):
            try:
                if any(lb.cyr_glyph_rows(chr(cp))): ch.add(chr(cp))
            except Exception: pass
    return "".join(sorted(ch))   # (Korean: + all Hangul syllables, 'hangul' in the page data)


def build(rom, src, mods):
    import re
    import stringdump as sd
    en_all = sd.decode_all(open(rom, "rb").read())
    import fridaylang
    import langbuild
    en, langs, used, fen = {}, [], set(), {}
    files = [f for f in sorted(os.listdir(src)) if f.endswith(".json") and f not in SKIP]
    alls = {f[:-5]: json.load(open(os.path.join(src, f), encoding="utf-8")) for f in files}
    # every language lists every moddable entry (user 2026-11-22: English (JP) translates only dialogue, its filters for menus / map areas /
    # options were empty): names / ui_text = the keys any language translates, map_areas = langbuild.MAP_AREAS; an entry the language does not
    # translate shows the original English (current text empty), a mod text is taken by langbuild like any other
    ref = {"names": sorted({k for l in alls.values() for k in (l.get("names") or {})}),
           "ui_text": list(dict.fromkeys(ui_keys() + [k for l in alls.values() for k in (l.get("ui_text") or {})])),   # 2026-11-23 (GitHub #18): + every key the code translates (tools/ui_keys.json), not only keys some language already has
           "map_areas": [k for k, _ in langbuild.MAP_AREAS]}
    for code, lang in alls.items():
        rows = []
        for blk in BLOCK_ORDER:
            cur = lang.get(blk) or {}
            if blk in ("names", "item_dialog", "strings"):
                keys = list(cur.keys())
                if blk == "strings": keys = sorted(set(keys) | {k for k in en_all if re.fullmatch(r"[0-9A-F]{4}", k)})
                if blk == "names": keys = keys + [k for k in ref["names"] if k not in cur and k not in (lang.get("item_dialog") or {}) and k in en_all]
                for k in keys:
                    e = cur.get(k); rows.append([blk, k, e["t"] if e else ""]); used.add(k)
            else:
                for k, t in cur.items(): rows.append([blk, k, t])
                for k in ref[blk]:
                    if k not in cur: rows.append([blk, k, ""])
        for blk in modlayer.LANG_NESTED:   # (2026-12-10) Ending = Original (ending_jp), Items = Japanese (items_jp lines / items_jp_names): only the entries the language has
            for k, e in sorted(modlayer.block_dict(lang, blk).items()): rows.append([blk, k, e.get("t", "")])
        if code in ("de",) + tuple(fridaylang.NAME):   # MOD LAYER v1: the Friday hints (gentle level, the one the game shows); English reference = our own English hint
            for h in fridaylang.hints():
                t = h.get(code); rows.append(["friday", h.get("id", ""), t[0] if isinstance(t, list) and t else ""]); fen[h.get("id", "")] = (h.get("en") or [""])[0]
        if not code.startswith("ja"):   # MOD LAYER 2 (user 2026-11-22): character names per language, Names = Localized only; current = this language's name (lang/names.json, falls back to English)
            nb = lang.get("meta", {}).get("names", code[:2])
            for k, e in langbuild.load_names().items(): rows.append(["charnames", k, e.get(nb, e["en"])])
        rp = os.path.join(mods, "lang", code + ".report.json")
        try: rep = json.load(open(rp, encoding="utf-8")).get("refused", []) if os.path.isfile(rp) else []
        except (OSError, ValueError): rep = []
        mp = modlayer.lang_mod_path(code); mms = int(os.path.getmtime(mp) * 1000) if os.path.isfile(mp) else 0   # GitHub #18: the page compares the browser's last save with the mod file's age
        langs.append({"code": code, "name": lang.get("meta", {}).get("name", code), "rows": rows, "mod": modlayer.load_lang_mod(code), "modMs": mms, "refused": rep, "chars": font_chars(lang, code), "hangul": lang.get("meta", {}).get("names", code[:2]) == "ko"})
    for k in used:
        if k in en_all: en[k] = en_all[k]
    nen = {}   # (2026-12-10) originals of the sub-blocks: our English Original ending (lang/en_ending.json) and the English of the Japanese items (lang/en_items.json); else the ROM's English
    for f in ("en_ending.json", "en_items.json"):
        try: ej = json.load(open(os.path.join(src, f), encoding="utf-8"))
        except (OSError, ValueError): continue
        for blk in modlayer.LANG_NESTED:
            for k, e in modlayer.block_dict(ej, blk).items(): nen[blk + "/" + k] = e.get("t", "")
    for lg in langs:
        for blk, k, _t in lg["rows"]:
            if blk in modlayer.NESTED and blk + "/" + k not in nen: nen[blk + "/" + k] = en_all.get(k, "")
    return {"generated": time.strftime("%Y-%m-%d %H:%M"), "genMs": int(time.time() * 1000), "mods": os.path.abspath(mods), "modsName": os.path.basename(os.path.abspath(mods)), "en": en, "nen": nen, "fen": fen, "men": dict(langbuild.MAP_AREAS), "cen": {k: [e["en"], e["jp"]] for k, e in langbuild.load_names().items()}, "codes": sorted(set(langbuild.CTL) | set(langbuild.NAMECTL)), "nameMax": langbuild.NAME_MAX, "ignored": sorted(f for f in (os.listdir(os.path.join(mods, "lang")) if os.path.isdir(os.path.join(mods, "lang")) else []) if not f.endswith(".report.json") and not f.endswith(".tmp") and not (f.endswith(".json") and f[:-5] in alls)), "languages": langs,
            "layout": ["NewLine", "SoftNewLine", "Pause1s", "Pause1sOrInput", "Pause1_5sOrInput", "Pause2sOrInput", "BreakSpace", "BreakPoint", "Hyphen"]}


def main():
    if len(sys.argv) < 3: sys.exit(__doc__)
    rom, src = sys.argv[1], sys.argv[2]
    mods = sys.argv[3] if len(sys.argv) > 3 else modlayer.mods_dir()
    os.makedirs(os.path.join(mods, "lang"), exist_ok=True)
    stamp = "<!-- PF_STAMP " + inputs(src, mods, rom) + " -->"
    page = os.path.join(mods, modlayer.PAGE_NAME)
    try:
        with open(page, encoding="utf-8") as f:
            if f.readline() and f.readline().strip() == stamp: return 0
    except OSError: pass
    data = build(rom, src, mods)
    html = open(os.path.join(HERE, "modpage.html"), encoding="utf-8").read()
    js = "<script>window.PF_DATA = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";</script>"
    assert "<!--PF_DATA-->" in html and html.startswith("<!doctype html>\n")
    html = html.replace("<!doctype html>\n", "<!doctype html>\n" + stamp + "\n", 1).replace("<!--PF_DATA-->", js, 1)
    tmp = page + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: f.write(html)
    os.replace(tmp, page)
    print("modpage: %s (%d languages, %d KB)" % (page, len(data["languages"]), os.path.getsize(page) // 1024))
    return 0


if __name__ == "__main__":
    sys.exit(main())
