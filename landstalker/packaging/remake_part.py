#!/usr/bin/env python3
"""remake_part.py OUT linux|windows [--pack FILE]  -- the folder remake/ of a package (make_appimage.py / make_windows_zip.py --remake): the exported program (Godot with its export templates; GODOT = the program, default 'godot'),
remake.pack (models and rooms, remake/tools/ship.py; needs numpy; made once into dist/remake.pack and used again while nothing changed) and src/ = what firstrun.py prepare_remake needs to make the rest from the player's own ROM.
No ROM data: the same files as in git."""
import glob, hashlib, os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, "..", "..")); R = os.path.join(ROOT, "remake")
PRESET = {"linux": ("Linux", "Project-Friday-Remake.x86_64"), "windows": ("Windows", "Project-Friday-Remake.exe")}

def state():
    """changes when a model, a room or the packing changes"""
    h = hashlib.sha1(open(os.path.join(R, "tools", "ship.py"), "rb").read())
    for d in ("models", "room_models"):
        for w, dn, fs in sorted(os.walk(os.path.join(R, d))):
            dn.sort()
            for f in sorted(fs): p = os.path.join(w, f); h.update(os.path.relpath(p, R).encode()); h.update(open(p, "rb").read())
    return h.hexdigest()

def pack(dst):
    keep = os.path.join(HERE, "..", "dist", "remake.pack"); now = state(); note = keep + ".state"
    if not (os.path.isfile(keep) and os.path.isfile(note) and open(note).read() == now):
        os.makedirs(os.path.dirname(keep), exist_ok=True); print("remake_part: packing models and rooms (10 to 30 minutes) ...", flush=True)
        subprocess.check_call([sys.executable, os.path.join(R, "tools", "ship.py"), "pack", keep]); open(note, "w").write(now)
    shutil.copyfile(keep, dst)

def source(dst):
    for pat in ("tools/*.py", "lib/**/*.py", "rooms/*.json", "godot/rooms/*.json", "godot/intro.gd"):
        for p in glob.glob(os.path.join(R, pat), recursive=True):
            q = os.path.join(dst, os.path.relpath(p, R)); os.makedirs(os.path.dirname(q), exist_ok=True); shutil.copyfile(p, q)

def export(dst, system):
    """from a copy: Godot writes its helper files (.uid, .godot) into the project"""
    name, file = PRESET[system]; tmp = os.path.join(HERE, "..", "dist", "godot_" + system)
    if os.path.isdir(tmp): shutil.rmtree(tmp)
    shutil.copytree(os.path.join(R, "godot"), tmp, ignore=shutil.ignore_patterns(".godot", "export", "*.uid")); out = os.path.join(os.path.abspath(dst), file)
    r = subprocess.run([os.environ.get("GODOT", "godot"), "--headless", "--path", tmp, "--export-release", name, out], capture_output=True, text=True, errors="replace")      # GODOT = the Godot program for the packages (default: godot on the search path)
    if not os.path.isfile(out) or os.path.getsize(out) < 50e6: sys.exit("remake_part: the export did not work\n" + (r.stdout + r.stderr)[-2000:])
    shutil.rmtree(tmp); os.chmod(out, 0o755)

def make(out, system, packed=None):
    os.makedirs(out, exist_ok=True); export(out, system); shutil.copyfile(packed, os.path.join(out, "remake.pack")) if packed else pack(os.path.join(out, "remake.pack")); source(os.path.join(out, "src"))
    print("remake_part: %s, %.0f MB" % (out, sum(os.path.getsize(os.path.join(w, f)) for w, _, fs in os.walk(out) for f in fs) / 1e6))

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) not in (2, 4) or a[1] not in PRESET: sys.exit(__doc__)
    make(a[0], a[1], a[3] if len(a) == 4 else None)
