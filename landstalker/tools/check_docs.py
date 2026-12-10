#!/usr/bin/env python3
"""Doc/symbol consistency check (no ROM needed). Run before every commit on dev (a git hook and CI call it too).

ERRORS (exit 1):
  * docs/symbols.json is not valid, has a duplicate address, an entry without addr/name/kind/note/confidence,
    or an address/name pair that is malformed
  * a docs/*.md mentions a NAMED address ("RunTextCmd $0253F8" / "$0253F8 (RunTextCmd)") whose address is not in symbols.json
  * the same name is used in symbols.json for two different addresses
WARNINGS (only printed with -v or --all): bare addresses in the docs that have no symbol (very many are mid-function labels, so not an error).

Why: the Symbol rule (INDEX.md) says every learned address gets a human name in symbols.json in the same commit.
usage: python3 tools/check_docs.py [-v] [--all]
"""
import json, os, re, sys

here = os.path.dirname(os.path.abspath(__file__))
docs = os.path.join(here, "..", "docs")
verbose = "-v" in sys.argv or "--all" in sys.argv
errors, warns = [], []

def norm(h):
    return int(h, 16) | (0xFF0000 if len(h) == 6 and int(h, 16) >= 0xFF0000 else 0)

try:
    data = json.load(open(os.path.join(docs, "symbols.json")))
except Exception as e:
    print("ERROR: docs/symbols.json is not valid JSON:", e); sys.exit(1)

# canonical format (sorted by address, one entry per line, tools/symfile.py): keeps grep / sym.py / git diffs usable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import symfile
    if open(os.path.join(docs, "symbols.json")).read() != symfile.dumps(data):
        errors.append("symbols.json is not in the canonical format (sorted by address, one entry per line) -> run: python3 tools/symfile.py")
except ImportError:
    pass

addr_of, names = {}, {}
for i, s in enumerate(data.get("symbols", [])):
    miss = [k for k in ("addr", "name", "kind", "note", "confidence") if not s.get(k)]
    if miss:
        errors.append(f"symbols.json entry {i} ({s.get('name') or s.get('addr')}): missing {miss}"); continue
    if not re.fullmatch(r"0x[0-9A-Fa-f]{6}", s["addr"]):
        errors.append(f"symbols.json {s['name']}: addr {s['addr']} is not 0xXXXXXX (6 hex digits)"); continue
    a = int(s["addr"], 16)
    if a in addr_of:
        errors.append(f"symbols.json: duplicate address {s['addr']} ({addr_of[a]} and {s['name']})")
    addr_of[a] = s["name"]
    names.setdefault(s["name"], []).append(s["addr"])
for n, l in names.items():
    if len(l) > 1:
        errors.append(f"symbols.json: name {n} used for several addresses {l}")

ident = r"[A-Za-z_][A-Za-z0-9_]{3,}"
p1 = re.compile(rf"\b({ident})\s*\(?\$([0-9A-Fa-f]{{4,6}})\b")
p2 = re.compile(rf"\$([0-9A-Fa-f]{{4,6}})\s*\(\s*({ident})\s*[:,)]")
bare = re.compile(r"\$([0-9A-Fa-f]{4,6})\b")

def looks_like_symbol(n):
    if n.startswith(("LANDSTALKER_", "sub_", "loc_", "lk_", "GENRECOMP_")) or n.isupper() or n.islower():
        return False
    return bool(re.search(r"[a-z]", n) and re.search(r"[A-Z]", n[1:]) or "_" in n and re.search(r"[A-Z]", n))

named_missing = {}
bare_missing = {}
for fn in sorted(os.listdir(docs)):
    if not fn.endswith(".md") or fn == "DEBUGGING_INDEX.md": continue
    for ln, line in enumerate(open(os.path.join(docs, fn), encoding="utf-8"), 1):
        for m in list(p1.finditer(line)):
            n, h = m.group(1), m.group(2)
            if looks_like_symbol(n) and norm(h) not in addr_of:
                named_missing.setdefault((norm(h), n), []).append(f"{fn}:{ln}")
        for m in p2.finditer(line):
            h, n = m.group(1), m.group(2)
            if looks_like_symbol(n) and norm(h) not in addr_of:
                named_missing.setdefault((norm(h), n), []).append(f"{fn}:{ln}")
        for m in bare.finditer(line):
            a = norm(m.group(1))
            if a not in addr_of and (a < 0x200000 or 0xFF0000 <= a):
                bare_missing.setdefault(a, []).append(f"{fn}:{ln}")

for (a, n), where in sorted(named_missing.items()):
    errors.append(f"docs name {n} at ${a:06X} is not in symbols.json (first seen {where[0]})")

if verbose:
    print(f"bare addresses in docs without a symbol: {len(bare_missing)} (informational)")
    if "--all" in sys.argv:
        for a in sorted(bare_missing): print(f"  ${a:06X}  {bare_missing[a][0]}")

up = os.path.join(docs, "unknowns.json")
if os.path.exists(up):
    _ul = json.load(open(up)).get("unknowns", [])
    unk = {int(u["addr"], 16) for u in _ul}
    _settled = ("not-an-address", "range", "stack", "field", "inside-symbol", "data", "log-artifact")    # same list as tools/unknowns.py SETTLED
    _open = sum(1 for u in _ul if u.get("class") not in _settled)
    stale = sorted(a for a in unk if a in addr_of)
    print(f"unknowns.json: {_open} open unknown addresses ({len(unk) - _open} settled: understood, not nameable)" + (f"; {len(stale)} are now named in symbols.json -> run: python3 tools/unknowns.py sync" if stale else ""))
# portability lint (GitHub issue #3, 2026-10-25): C code inside the patch tools must compile with MinGW too; the 2-argument POSIX mkdir broke the first Windows build of v1.0.0
import glob as _glob
for _f in sorted(_glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "*.py")) + _glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "*.c"))):
    for _n, _l in enumerate(open(_f, errors="replace"), 1):
        if re.search(r"(?<![_\w])mkdir\([^;)]*,\s*0[0-7]{3}\)", _l) and "lk_mkdir" not in _l and "return mkdir" not in _l and "mkdir(dir, 0755);" not in _l:
            errors.append(f"{os.path.basename(_f)}:{_n}: POSIX mkdir(path, mode) does not compile on Windows (MinGW): use lk_mkdir(path) (tools/patch_shot.py)")
import subprocess as _sp   # 2026-11-12: the Contents blocks of HANDOFF / INDEX / LESSONS must be current (tools/make_toc.py; the pre-commit hook refreshes them)
_r = _sp.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_toc.py"), "--check"], capture_output=True, text=True)
if _r.returncode: errors.append("Contents block stale: " + _r.stdout.strip().replace("\n", "; "))
# 2026-11-23 (GitHub #18: 'modern' was missing in every language): every language has every UI text the code translates (tools/ui_keys.json,
# written by tools/uikeys.py --write from the patched code; verify_build.sh warns when the list is stale)
_L = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lang")
_K = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui_keys.json")
if os.path.isfile(_K):
    _keys = set(json.load(open(_K, encoding="utf-8")))
    for _f in sorted(os.listdir(_L)):
        if not _f.endswith(".json") or _f in ("names.json", "friday_hints.json", "en_items.json", "en_ending.json", "en_tone.json"): continue
        _miss = sorted(_keys - set((json.load(open(os.path.join(_L, _f), encoding="utf-8")).get("ui_text") or {})))
        if _miss: errors.append(f"lang/{_f}: {len(_miss)} UI texts not translated (python3 tools/uikeys.py lists them): {_miss[:5]}")
# 2026-12-02 (release check: the AppImage lacked tools/modws + tools/musicmod and the first build stopped): every tools/ sub folder a tool loads
# (os.path.join(HERE, "<dir>", ...)) must be copied by both package scripts (packaging/make_appimage.py, make_windows_zip.py: the 'for sub in (...)' list)
_T = os.path.dirname(os.path.abspath(__file__)); _need = set()
for _f in _glob.glob(os.path.join(_T, "*.py")):
    for _d in re.findall(r'os\.path\.join\(HERE, "([A-Za-z0-9_]+)"', open(_f, errors="replace").read()):
        if os.path.isdir(os.path.join(_T, _d)): _need.add(_d)
for _pk in ("packaging/make_appimage.py", "packaging/make_windows_zip.py", "firstrun.py"):   # firstrun.py copies them into the build folder (TOOL_SUBDIRS)
    _src = open(os.path.join(_T, "..", _pk), errors="replace").read(); _m = re.search(r'TOOL_SUBDIRS = \(([^)]*)\)', _src) or re.search(r'for sub in \(("worldmap"[^)]*)\)', _src)
    _have = set(re.findall(r'"([^"]+)"', _m.group(1))) if _m else set()
    if _need - _have: errors.append(f"{_pk}: tools sub folders {sorted(_need - _have)} are used by the tools but not copied into the package (add them to its 'for sub in (...)' list)")
print(f"symbols.json: {len(addr_of)} entries; named-but-missing: {len(named_missing)}; errors: {len(errors)}")
for e in errors: print("ERROR:", e)
if errors:
    print("-> add the entries to docs/symbols.json (INDEX.md 'Symbol rule'), then rerun.")
sys.exit(1 if errors else 0)
