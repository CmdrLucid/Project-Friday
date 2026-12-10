#!/usr/bin/env python3
"""modimport.py: somebody else's texts into the own mods (Mod Workshop page 'Mods', MOD_WORKSHOP_PLAN 6; user 2026-12-02 'dann Import. Ja, vorher fragen beim Überschreiben').

    modimport.py LANG_SRC MODS list                    -> one line per file found in <mods>/import (.zip from the workshop's export, or loose <code>.json):
        F <TAB> file <TAB> ok|bad <TAB> reason <TAB> detail, or: languages <TAB> new texts <TAB> texts that differ from own ones <TAB> equal ones
    modimport.py LANG_SRC MODS apply FILE replace|keep [ROM OUT] -> merges it into <mods>/lang/<code>.json (keep = own differing texts stay, only new ones come in;
        replace = the imported text wins), moves the file to <mods>/import/imported/, prints 'I <TAB> languages <TAB> taken <TAB> kept own'.
SAFETY (the files come from others): only <mods>/import, plain names, at most 20 files of at most 4 MB, inside a ZIP only lang/<code>.json (anything else is ignored),
known language codes only (lang/<code>.json of the game or 'ja'), only the blocks of the mod format (tools/modlayer.py) with string values; the own file is written
through a temporary file; nothing outside the mods folder is touched.  The texts themselves are checked by the next Apply / start (langbuild / jplang refuse bad ones)."""
import json, os, re, shutil, sys, zipfile

MAXF, MAXSIZE = 20, 4 << 20
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import modlayer   # noqa: E402

BLOCKS = modlayer.LANG_BLOCKS + modlayer.LANG_NESTED + modlayer.LANG_PLAIN


def codes(src):
    return {f[:-5] for f in os.listdir(src) if f.endswith(".json") and f not in ("friday_hints.json", "names.json", "en_items.json", "en_ending.json", "ja_map.json")} | {"ja"}


def read_mods(path, known):
    """-> ({code: mod dict}, problem or None); never raises (one broken file made the whole list empty; review 3, 2026-12-02)"""
    try: return _read_mods(path, known)
    except Exception as e: return {}, "not a readable ZIP file\t%s" % type(e).__name__ if path.lower().endswith(".zip") else "not a valid text file\t%s" % type(e).__name__


def _read_mods(path, known):
    out = {}
    if os.path.getsize(path) > MAXSIZE: return {}, "larger than 4 MB\t"
    def take(code, raw):
        if code not in known: return "unknown language\t%s" % code[:12]
        try: m = json.loads(raw.decode("utf-8-sig"))
        except (ValueError, UnicodeDecodeError): return "not a valid text file\t%s.json" % code
        if not isinstance(m, dict): return "wrong form\t%s.json" % code
        clean = {b: {str(k): v for k, v in m[b].items() if isinstance(v, str) and len(v) <= 2000} for b in BLOCKS if isinstance(m.get(b), dict)}
        clean = {b: v for b, v in clean.items() if v}
        if clean: out[code] = clean
        return None
    if path.lower().endswith(".zip"):
        try: z = zipfile.ZipFile(path)
        except zipfile.BadZipFile: return {}, "not a readable ZIP file\t"
        with z:
            names = [i for i in z.infolist() if i.filename.startswith("lang/") and i.filename.endswith(".json") and i.filename.count("/") == 1 and not i.filename.endswith(".report.json")]
            if len(names) > MAXF: return {}, "too many files\t"
            for i in names:
                if i.file_size > MAXSIZE: return {}, "larger than 4 MB\t%s" % i.filename
                why = take(i.filename[5:-5], z.read(i))
                if why: return {}, why
    elif path.lower().endswith(".json"):
        code = re.sub(r"\s*\(\d+\)$", "", os.path.basename(path)[:-5])   # 'de (1).json' = a browser's second download of de.json
        with open(path, "rb") as fh: why = take(code, fh.read())
        if why: return {}, why
    else: return {}, "only .zip or <language>.json\t"
    if not out: return {}, "no texts inside\t"
    return out, None


def compare(mods):
    """-> (new, differ, equal) against the own files"""
    new = differ = equal = 0
    for code, m in mods.items():
        own = modlayer.load_lang_mod(code)
        for b, d in m.items():
            ob = own.get(b) if isinstance(own.get(b), dict) else {}
            for k, v in d.items():
                if k not in ob or not ob[k]: new += 1
                elif ob[k] == v: equal += 1
                else: differ += 1
    return new, differ, equal


def files(mods):
    d = os.path.join(mods, "import")
    if not os.path.isdir(d): return []
    return [f for f in sorted(os.listdir(d)) if os.path.isfile(os.path.join(d, f)) and not f.startswith(".") and f.lower().endswith((".zip", ".json"))][:MAXF]


def main():
    a = sys.argv[1:]
    if len(a) < 3: sys.exit(__doc__)
    src, mods, cmd = a[0], os.path.abspath(a[1]), a[2]
    os.environ["LANDSTALKER_MODS"] = mods; known = codes(src)
    if cmd == "list":
        for f in files(mods):
            m, why = read_mods(os.path.join(mods, "import", f), known)
            if why: print("F\t%s\tbad\t%s" % (f, why)); continue
            n, dd, e = compare(m); print("F\t%s\tok\t%s\t%d\t%d\t%d" % (f, ",".join(sorted(m)), n, dd, e))
        return 0
    if cmd == "apply" and len(a) in (5, 7):   # (+ ROM OUT: the workshop's data modws.dat is written again afterwards)
        f, how = os.path.basename(a[3]), a[4]
        if f not in files(mods) or how not in ("replace", "keep"): print("E\tno such file\t"); return 1
        p = os.path.join(mods, "import", f); m, why = read_mods(p, known)
        if why: print("E\t%s" % why); return 1
        took = kept = 0
        for code, md in m.items():
            own = modlayer.load_lang_mod(code)
            for b, d in md.items():
                ob = own.setdefault(b, {}) if isinstance(own.get(b, {}), dict) else own.__setitem__(b, {}) or own[b]
                for k, v in d.items():
                    if ob.get(k) and ob[k] != v and how == "keep": kept += 1; continue
                    if ob.get(k) != v: ob[k] = v; took += 1
            modlayer.save_lang_mod(code, own)
        dn = os.path.join(mods, "import", "imported"); os.makedirs(dn, exist_ok=True)
        dst, n = os.path.join(dn, f), 2   # a file of the same name imported before (an updated de.json): keep both (Windows refused the move after the texts were already saved = 'Import failed' although it was done; review 2026-12-02)
        while os.path.exists(dst): b, e = os.path.splitext(f); dst = os.path.join(dn, "%s (%d)%s" % (b, n, e)); n += 1
        shutil.move(p, dst)
        print("I\t%s\t%d\t%d" % (",".join(sorted(m)), took, kept))
        if len(a) == 7:
            import modwsdata
            modwsdata.write(a[5], src, a[6], mods)
        return 0
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main())
