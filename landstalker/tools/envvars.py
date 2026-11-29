#!/usr/bin/env python3
"""envvars.py: the ONE list of all switches (environment variables LANDSTALKER_* / GENRECOMP_*) and settings files (~/.landstalker_*) the game and its
tools read, generated from the code itself (user 2026-11-29: 'die Testschalter an einer Stelle, leicht wiederzufinden').
  python3 tools/envvars.py              rewrite docs/ENV_VARS.md
  python3 tools/envvars.py --check      exit 1 if docs/ENV_VARS.md is not current (the pre-commit hook regenerates it)
  python3 tools/envvars.py TEXT [...]   search: every switch whose name or description contains all TEXT words (case-insensitive), one line each
A switch counts when the code READS it: getenv("NAME") in C (also inside the patch scripts' C strings), os.environ.get / os.environ[...] / os.getenv in Python.
The description is the comment on the line that reads it (C /* ... */ or Python #), else the first other line of that file that names it (docstring / comment).
'docs:' lists the doc files that mention the name (details there: sed / grep for it)."""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                      # landstalker/
REPO = os.path.dirname(ROOT)
OUT = os.path.join(ROOT, "docs", "ENV_VARS.md")
NAME = r"(?:LANDSTALKER|GENRECOMP)_[A-Z0-9_]+"
READ = [re.compile(r'getenv\(\s*\\?"(' + NAME + r')\\?"'), re.compile(r'os\.environ\.get\(\s*["\'](' + NAME + r')["\']'),
        re.compile(r'os\.environ\[\s*["\'](' + NAME + r')["\']\s*\]'), re.compile(r'os\.getenv\(\s*["\'](' + NAME + r')["\']')]
SETF = re.compile(r'\.landstalker_[a-z0-9_]+')

def sources():
    dirs = [os.path.join(ROOT, d) for d in ("tools", "src", "packaging")] + [ROOT, os.path.join(REPO, "remake", "tools")]
    seen = set()
    for d in dirs:
        if not os.path.isdir(d): continue
        top = d == ROOT
        for dp, dn, fn in os.walk(d):
            dn[:] = [x for x in dn if not x.startswith(".") and x not in ("__pycache__", "recomp", "build")]
            for f in sorted(fn):
                if f.endswith((".py", ".c", ".h", ".sh")) and f != "envvars.py":
                    p = os.path.join(dp, f)
                    if p not in seen: seen.add(p); yield p
            if top: break

def clean(t):
    t = t.replace('\\n', ' ').replace('\\"', '"').replace('%%', '%')
    t = re.sub(r'\s+', ' ', t).strip(' "\';')
    return t[:320] + (" ..." if len(t) > 320 else "")

def comment_after(line, pos):
    rest = line[pos:]
    m = re.search(r'/\*(.*?)(\*/|$)', rest)
    if m and m.group(1).strip(): return clean(m.group(1))
    m = re.search(r'(?<![:"\'\\])#\s+(.*)$', rest)
    if m: return clean(m.group(1))
    m = re.search(r'/\*(.*?)\*/', line)   # a comment earlier on the same line
    if m and m.group(1).strip(): return clean(m.group(1))
    return ""

def mention(lines, name, skip):
    rx = re.compile(r'(?<![A-Z0-9_])' + re.escape(name) + r'(?![A-Z0-9_])')
    for i, l in enumerate(lines):
        if i in skip: continue
        m = rx.search(l)
        if not m: continue
        k = m.start(); a = 0 if k < 80 else l.rfind(' ', 0, k - 40) + 1
        return clean(l[a:k + 260])
    return ""

def scan():
    env, sett = {}, {}
    for p in sources():
        try: lines = open(p, encoding="utf-8", errors="replace").read().split("\n")
        except OSError: continue
        rel = os.path.relpath(p, REPO).replace("landstalker/", "", 1)
        reads = {}
        for i, l in enumerate(lines):
            for rx in READ:
                for m in rx.finditer(l):
                    reads.setdefault(m.group(1), []).append((i, m.end()))
            for m in SETF.finditer(l):
                s = sett.setdefault(m.group(0), {"files": set(), "desc": ""}); s["files"].add(rel)
                if not s["desc"]: s["desc"] = comment_after(l, m.end())
        for n, where in reads.items():
            e = env.setdefault(n, {"files": [], "desc": ""})
            if rel not in e["files"]: e["files"].append(rel)
            if not e["desc"]:
                for i, pos in where:
                    d = comment_after(lines[i], pos)
                    if d: e["desc"] = d; break
            if not e["desc"]: e["desc"] = mention(lines, n, {i for i, _ in where})
    return env, sett

def docs_index():   # doc file -> set of the switch names it mentions (one regex pass per file)
    dd = os.path.join(ROOT, "docs"); out = {}; rx = re.compile(NAME)
    for f in sorted(os.listdir(dd)):
        if f.endswith(".md") and f != "ENV_VARS.md": out[f[:-3]] = set(rx.findall(open(os.path.join(dd, f), encoding="utf-8", errors="replace").read()))
    p = os.path.join(REPO, "README.md")
    if os.path.exists(p): out["README(top)"] = set(rx.findall(open(p, encoding="utf-8", errors="replace").read()))
    return out

def lines_for(env, sett):
    di = docs_index(); L = []
    for n in sorted(env):
        e = env[n]; d = [k for k, t in di.items() if n in t]
        tag = " **(test aid)**" if "test aid" in e["desc"].lower() else ""
        L.append("- `%s`%s (%s) - %s%s" % (n, tag, ", ".join(e["files"][:4]) + (" +%d" % (len(e["files"]) - 4) if len(e["files"]) > 4 else ""), e["desc"] or "(no comment at the read)", (" [docs: " + ", ".join(d[:6]) + "]") if d else ""))
    S = []
    for n in sorted(sett):
        s = sett[n]; S.append("- `~/%s` (%s) - %s" % (n, ", ".join(sorted(s["files"])[:3]), s["desc"] or "-"))
    return L, S

def render():
    env, sett = scan(); L, S = lines_for(env, sett)
    head = ["# ENV_VARS: every switch the game and the tools read (GENERATED by tools/envvars.py, do not edit by hand)", "",
            "Generated from the code (the place that reads a switch); refreshed by the pre-commit hook. Search: `python3 tools/envvars.py WORD [WORD ...]`",
            "(name or description, all words), or grep this file. A description is the code comment at the read; `docs:` names the doc files with more about it.",
            "Test aids change nothing unless set. Settings of the options menu live in the `~/.landstalker_*` files (second list; the env var of the same option wins).", "",
            "## Environment variables (%d)" % len(L), ""]
    return "\n".join(head + L + ["", "## Settings files in the home / data folder (%d)" % len(S), ""] + S) + "\n"

def main():
    a = sys.argv[1:]
    if a and a[0] == "--check":
        cur = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if cur != render(): print("envvars: docs/ENV_VARS.md is not current (python3 tools/envvars.py)"); sys.exit(1)
        print("envvars: docs/ENV_VARS.md current"); return
    if a:
        words = [w.lower() for w in a]; txt = render().split("\n"); n = 0
        for l in txt:
            if l.startswith("- ") and all(w in l.lower() for w in words): print(l[:600]); n += 1
        print("-- %d hit(s)" % n); return
    t = render(); open(OUT, "w", encoding="utf-8").write(t)
    print("envvars: docs/ENV_VARS.md written (%d switches, %d settings files)" % (t.count("\n- `") - t.count("\n- `~/"), t.count("\n- `~/")))

if __name__ == "__main__":
    main()
