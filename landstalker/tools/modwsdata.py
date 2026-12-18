#!/usr/bin/env python3
"""modwsdata.py ROM LANG_SRC OUT_LANG [MODS_DIR]: the data of the in-game MOD WORKSHOP (docs/MOD_WORKSHOP_PLAN.md, tools/patch_modws.py) -> OUT_LANG/modws.dat.

Same content as the HTML page (tools/modpage.py build(): per language every moddable entry with its current text and the player's mod text,
the original English decoded from the player's OWN ROM), written where the built languages lie (build/lang): LOCAL ONLY, never shipped,
never in git, never in a mod.  Rewritten only when an input changed (stamp in line 1).  tools/modlayer.py sync calls it at every start.
Format (UTF-8 lines, fields split by TAB; inside a field \\n = new line, \\t = tab, \\\\ = backslash):
    PFWS1 <stamp>
    P <mods folder>                                   where the game saves the player's texts (<mods>/lang/<code>.json)
    B <python> <tools> <ROM> <lang src> <out>         how the game runs tools/langbuild.py for 'Apply' (no restart)
    U <lang code> <English UI word> <translation>     the workshop's own words (tools/modws/ui.json)
    T <lang code> <English UI word> <translation>     the options menu words of lang/<code>.json ui_text in UTF-8 (the shader bar's rows / help)
    E <key> <English>                                 originals of strings / names / item_dialog (the ROM); key 'block/id' = a sub-block (ending_jp, items_jp, items_jp_names: our English)
    F <hint id> <English>   M <area key> <English>   C <name key> <English> <Japanese>     originals of Friday hints, map areas, character names (+ the Japanese original)
    L <code> <name> <mod file age ms>                 a language; its rows follow:
    R <block> <key> <current text> <mod text>         (ui_text: the key is the English original)
    X <block> <key> <why>                             refused by the last build of this language (<mods>/lang/<code>.report.json)
    S <music|texts|textures> <0|1>                           the Mods page switches (<mods>/switches.json, tools/modlayer.py switches)
    S anim:<id> <0|1>                                        the Animations page switches (switches.json "animations", ids of tools/animmodpack.py ANIMS)"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def esc(t):
    return str(t).replace("\\", "\\\\").replace("\t", "\\t").replace("\r", "").replace("\n", "\\n")


def anim_ids():
    """the replaceable animations (tools/animmodpack.py ANIMS)"""
    try:
        import animmodpack
        return [a[0] for a in animmodpack.ANIMS]
    except ImportError: return []


def ui_words():
    try: return json.load(open(os.path.join(HERE, "modws", "ui.json"), encoding="utf-8"))
    except (OSError, ValueError): return {}


def write(rom, src, outdir, mods):
    import modpage, modlayer
    jr = [os.path.join(os.path.dirname(os.path.abspath(rom)), f) for f in sorted(os.listdir(os.path.dirname(os.path.abspath(rom)))) if f.lower().endswith((".md", ".bin", ".gen"))] if os.path.isdir(os.path.dirname(os.path.abspath(rom))) else []
    stamp = modpage.inputs(src, mods, rom) + "|roms:%d" % sum(int(os.path.getmtime(f)) for f in jr) + "|me:%d" % int(os.path.getmtime(os.path.abspath(__file__))) + "|sw:%s" % json.dumps(modlayer.switches(mods), sort_keys=True) + "|ui:%d" % int(os.path.getmtime(os.path.join(HERE, "modws", "ui.json")) if os.path.isfile(os.path.join(HERE, "modws", "ui.json")) else 0)
    out = os.path.join(outdir, "modws.dat")
    try:
        with open(out, encoding="utf-8") as f:
            if f.readline().rstrip("\n") == "PFWS1 " + esc(stamp): return 0
    except OSError: pass
    d = modpage.build(rom, src, mods)
    L = ["PFWS1 " + esc(stamp), "P\t" + esc(os.path.abspath(mods)),   # P = the mods folder (the game saves <mods>/lang/<code>.json there)
         "S\tmusic\t%d" % modlayer.switches(mods)["music"], "S\ttexts\t%d" % modlayer.switches(mods)["texts"], "S\ttextures\t%d" % modlayer.switches(mods)["textures"], *["S\tanim:%s\t%d" % (aid, modlayer.switches(mods)["animations"].get(aid, True)) for aid in anim_ids()],   # S = the Mods page switches (<mods>/switches.json)
         "B\t%s\t%s\t%s\t%s\t%s" % (esc(sys.executable), esc(HERE), esc(os.path.abspath(rom)), esc(os.path.abspath(src)), esc(os.path.abspath(outdir)))]   # B = how the game rebuilds a language for 'Apply' (python, tools, ROM, lang sources, built languages)
    for k, tr in sorted(ui_words().items()):
        if k.startswith("_"): continue
        for code, t in sorted(tr.items()): L.append("U\t%s\t%s\t%s" % (esc(code), esc(k), esc(t)))
    for code in sorted(f[:-5] for f in os.listdir(src) if f.endswith(".json")):   # (2026-12-10) T = the options menu words per language in UTF-8 (the shader bar showed the menu font's bytes: 'R?hren')
        try: lj = json.load(open(os.path.join(src, code + ".json"), encoding="utf-8"))
        except (OSError, ValueError): continue
        if code == "ja_map": code = "ja"
        for k, t in sorted((lj.get("ui_text") or {}).items()):
            if isinstance(t, str): L.append("T\t%s\t%s\t%s" % (esc(code), esc(k), esc(t)))
    for k, t in sorted(d["en"].items()): L.append("E\t%s\t%s" % (esc(k), esc(t)))
    for k, t in sorted(d.get("nen", {}).items()): L.append("E\t%s\t%s" % (esc(k), esc(t)))   # (2026-12-10) originals of the sub-blocks, key 'block/id' (ending_jp/086B, items_jp/0010, items_jp_names/item:36)
    for k, t in sorted(d["fen"].items()): L.append("F\t%s\t%s" % (esc(k), esc(t)))
    for k, t in d["men"].items(): L.append("M\t%s\t%s" % (esc(k), esc(t)))
    for k, t in d["cen"].items(): L.append("C\t%s\t%s\t%s" % (esc(k), esc(t[0]), esc(t[1])))   # (2026-12-18) + the Japanese original name (the room editor's hero name when Options > Names = Japanese)
    for lg in d["languages"]:
        mod = lg.get("mod") or {}
        L.append("L\t%s\t%s\t%d" % (esc(lg["code"]), esc(lg["name"]), lg.get("modMs", 0)))
        for blk, key, cur in lg["rows"]:
            m = (mod.get(blk) or {}).get(key, "") if isinstance(mod.get(blk), dict) else ""
            L.append("R\t%s\t%s\t%s\t%s" % (esc(blk), esc(key), esc(cur), esc(m if isinstance(m, str) else "")))
        for r in lg.get("refused") or []:
            if isinstance(r, dict) and r.get("key"): L.append("X\t%s\t%s\t%s" % (esc(r.get("block", "")), esc(r["key"]), esc(r.get("why", ""))))
    try:   # Japanese (2026-12-02): the texts of the player's Japanese ROM (tools/jplang.py), dialogue only; own texts in the same form ('|' line, '#' page)
        import jplang, modlayer
        jt = jplang.current_blocks(rom)
    except Exception as e: print("modwsdata: Japanese not available (%s)" % e); jt = {}
    if jt:
        jm = modlayer.load_lang_mod("ja")
        L.append("L\tja\t日本語\t0")
        for blk in ("strings", "ending_jp", "names", "map_areas", "ui_text", "friday"):   # dialogue, the Original ending (2026-12-10), names, map areas, menu words, Friday hints
            jst = jm.get(blk) if isinstance(jm.get(blk), dict) else {}
            order = (lambda k: ({"special": 0, "char": 1, "item": 2, "menu": 3}.get(k.split(":")[0], 4), k)) if blk == "names" else None   # names: the main characters (special) first
            for k in sorted(jt.get(blk, {}), key=order): L.append("R\t%s\t%s\t%s\t%s" % (blk, esc(k), esc(jt[blk][k]), esc(jst.get(k, "") if isinstance(jst.get(k, ""), str) else "")))
        rp = os.path.join(mods, "lang", "ja.report.json")
        try: rep = json.load(open(rp, encoding="utf-8")).get("refused", []) if os.path.isfile(rp) else []
        except (OSError, ValueError): rep = []
        for r in rep:
            if isinstance(r, dict) and r.get("key"): L.append("X\t%s\t%s\t%s" % (esc(r.get("block", "")), esc(r["key"]), esc(r.get("why", ""))))
    os.makedirs(outdir, exist_ok=True)
    tmp = out + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f: f.write("\n".join(L) + "\n")   # newline: Windows wrote '\r\n' and the game read '\r' into every last field (mods folder, own texts; Windows test 2026-12-02)
    os.replace(tmp, out)
    print("modwsdata: %s (%d languages, %d lines, %d KB)" % (out, len(d["languages"]), len(L), os.path.getsize(out) // 1024))
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 4: sys.exit(__doc__)
    import modlayer
    sys.exit(write(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else modlayer.mods_dir()))
