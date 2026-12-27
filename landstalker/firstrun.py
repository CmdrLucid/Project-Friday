#!/usr/bin/env python3
"""Project-Friday launcher: asks for YOUR Landstalker ROM, builds the game from it on the first start (progress
window), then starts it. Nothing ROM-derived is part of the release; everything is generated into the user's data
folder and is tied to the ROM's SHA-1. The ROM must be present at EVERY start (it is checked each time).

  python3 firstrun.py [--rom FILE] [--rebuild] [--cc "zig cc"] [--no-gui] [--build-only] [-- game args]

Environment: LANDSTALKER_ROM, LANDSTALKER_DATA (data folder), SDL2_CFLAGS / SDL2_LIBS, CC.
Folder layout next to this file (release):  tools/ docs/symbols.json docs/ENTITIES.md docs/ROOMS.md recomp.json src/main.c vendor/genrecomp/
                                            vendor/zig/zig (optional, else a system compiler is used)
"""
import glob, hashlib, json, os, re, shlex, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
WIN = os.name == "nt"
os.environ.setdefault("PYTHONUTF8", "1")      # the patch tools read / write UTF-8 sources (the Windows default would be cp1252)


def q(path):
    """quote a path for a command string that shlex.split(posix) parses later (forward slashes also work on Windows)"""
    return '"%s"' % path.replace("\\", "/") if WIN else shlex.quote(path)


def rmtree(path):
    def onerr(fn, p, exc):          # read-only files on Windows
        try:
            os.chmod(p, 0o700)
            fn(p)
        except OSError:
            pass
    shutil.rmtree(path, onerror=onerr)
NAME = "Project-Friday"
# SHA-1 of the ROM version this project is built and tested for (2 MB Genesis dump, as used on the Steam Deck)
KNOWN_ROMS = {"24345e29427b000b90df778965dd8834300a9dde": "Landstalker (Mega Drive, USA)",
              "9fbadc86319936855831ecd096d82d716b304215": "Landstalker (Mega Drive, Europe)"}   # Europe = US code with 50 Hz timing constants (HANDOFF 0a120)
DEFAULT_DATA = (
    os.path.join(os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Local"), "Project-Friday") if WIN else
    os.path.join(os.environ.get("XDG_DATA_HOME") or os.path.join(os.path.expanduser("~"), ".local", "share"), "project-friday"))
# BUILD FOLDER CHOICE (GitHub #26, paul-met 2026-11-28: the ~1 GB build should not have to sit on the system drive): the chosen folder is remembered in a
# small text file in the program's own folder (next to the AppImage file for an AppImage, whose own folder is a read-only mount), never elsewhere.
# The build always goes into our own sub folder BUILD_SUB of the chosen folder, so removing it (uninstaller, change of folder) never touches the player's files.
BUILD_SUB = "Project-Friday-Build"
# ONE-FILE exe (Windows, packaging/launcher_win.c PF_ONEFILE, 2026-12-04): the launcher unpacked this package into %LOCALAPPDATA%\Project-Friday\app
# and set PF_ONEFILE = the path of the exe; like the AppImage, everything the player sees or chooses lives NEXT TO THAT EXE.
APP_FILE = os.environ.get("APPIMAGE") or os.environ.get("PF_ONEFILE")
LOCFILE = (os.path.join(os.path.dirname(os.path.abspath(APP_FILE)), "Project-Friday build folder.txt") if APP_FILE
           else os.path.join(HERE, "build_folder.txt"))


def read_locfile():
    try:
        raw = open(LOCFILE, "rb").read()
        txt = raw.decode("utf-16") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else raw.decode("utf-8-sig")   # Windows: UTF-16LE + BOM (the uninstaller reads it with FileReadUTF16LE)
        for ln in txt.splitlines():
            ln = ln.strip()
            if ln and os.path.isabs(ln):
                return ln
    except Exception:
        pass
    return None


# RECOMPLAUNCHER (GitHub #29, PsxMicha 2026-12-01; packaging/recomplauncher.json): only when RecompLauncher starts us (RECOMPLAUNCHER=1 and
# RECOMPLAUNCHER_DATA = its folder for everything a game writes) build, saves and mods go into that folder.  It unpacks the AppImage (APPIMAGE is
# not set), so the places 'next to the AppImage' would be between the program files, which every update replaces.  Settings stay in ~/.landstalker_*.
# LANDSTALKER_DATA is set for modlayer.py too (same rule there) and skips the build folder question; a value set by the player wins.
RL_DATA = os.environ.get("RECOMPLAUNCHER_DATA") if os.environ.get("RECOMPLAUNCHER") == "1" else None
if RL_DATA:
    os.environ.setdefault("LANDSTALKER_DATA", os.path.abspath(RL_DATA))
DATA = os.environ.get("LANDSTALKER_DATA") or read_locfile() or DEFAULT_DATA
CONFIG = os.path.join(DATA, "config.json")
NOTICE = ("Project-Friday builds the game on your computer from your own Landstalker ROM.\n"
          "The built game is derived from that ROM: do not give it (or the ROM) to anyone else.")


# ---------------------------------------------------------------- user interface (zenity / console)
def win_open_dialog(title):
    """Standard Windows 'Open file' dialog through ctypes (comdlg32): works on Windows and in Wine / Proton, needs no PowerShell."""
    import ctypes
    from ctypes import wintypes as w

    class OPENFILENAMEW(ctypes.Structure):
        _fields_ = [("lStructSize", w.DWORD), ("hwndOwner", w.HWND), ("hInstance", w.HINSTANCE), ("lpstrFilter", w.LPCWSTR),
                    ("lpstrCustomFilter", w.LPWSTR), ("nMaxCustFilter", w.DWORD), ("nFilterIndex", w.DWORD), ("lpstrFile", w.LPWSTR),
                    ("nMaxFile", w.DWORD), ("lpstrFileTitle", w.LPWSTR), ("nMaxFileTitle", w.DWORD), ("lpstrInitialDir", w.LPCWSTR),
                    ("lpstrTitle", w.LPCWSTR), ("Flags", w.DWORD), ("nFileOffset", w.WORD), ("nFileExtension", w.WORD),
                    ("lpstrDefExt", w.LPCWSTR), ("lCustData", w.LPARAM), ("lpfnHook", ctypes.c_void_p), ("lpTemplateName", w.LPCWSTR),
                    ("pvReserved", ctypes.c_void_p), ("dwReserved", w.DWORD), ("FlagsEx", w.DWORD)]
    buf = ctypes.create_unicode_buffer(32768)
    flt = "Mega Drive ROM (*.md;*.bin;*.gen)\0*.md;*.bin;*.gen\0All files (*.*)\0*.*\0"
    ofn = OPENFILENAMEW()
    ofn.lStructSize = ctypes.sizeof(OPENFILENAMEW)
    ofn.lpstrFilter = flt
    ofn.nFilterIndex = 1
    ofn.lpstrFile = ctypes.cast(buf, w.LPWSTR)
    ofn.nMaxFile = len(buf)
    ofn.lpstrTitle = title
    ofn.Flags = 0x00001000 | 0x00000800 | 0x00080000 | 0x00000008     # FILEMUSTEXIST | PATHMUSTEXIST | EXPLORER | NOCHANGEDIR
    if ctypes.windll.comdlg32.GetOpenFileNameW(ctypes.byref(ofn)):
        return buf.value
    return None


def win_message(text, error):
    import ctypes
    ctypes.windll.user32.MessageBoxW(0, text, NAME, 0x10 if error else 0x40)


class Ui:
    def __init__(self, gui):
        if WIN:   # native dialogs (ctypes), progress as text in the console window
            self.gui = bool(gui)
        else:
            self.gui = gui and bool(shutil.which("zenity")) and bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))
        self.proc = None
        self.t0 = time.time()

    def _ps(self, script, **env):
        e = dict(os.environ, **env)
        return subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-STA", "-Command",
                               "Add-Type -AssemblyName System.Windows.Forms; " + script], capture_output=True, text=True, env=e)

    def _box(self, text, icon):
        if WIN:
            try:
                win_message(text, icon == "Error")
            except Exception:
                self._ps("[void][System.Windows.Forms.MessageBox]::Show($env:PF_MSG, 'Project-Friday', 'OK', '%s')" % icon, PF_MSG=text)
        else:
            subprocess.run(["zenity", "--error" if icon == "Error" else "--info", "--no-markup", "--width=480", "--title=" + NAME, "--text=" + text])

    def say(self, text):
        print(text, flush=True)

    def error(self, text):
        print("ERROR: " + text, file=sys.stderr, flush=True)
        if self.gui:
            self._box(text, "Error")

    def info(self, text):
        print(text, flush=True)
        if self.gui:
            self._box(text, "Information")

    def yesno(self, text):
        """True = yes.  Windows: MessageBox (ctypes); Linux: zenity --question; console: y / n (no input = yes)"""
        print(text, flush=True)
        if self.gui and WIN:
            try:
                import ctypes
                return ctypes.windll.user32.MessageBoxW(0, text, NAME, 0x4 | 0x20) == 6   # MB_YESNO | MB_ICONQUESTION -> IDYES
            except Exception:
                r = self._ps("$r = [System.Windows.Forms.MessageBox]::Show($env:PF_MSG, 'Project-Friday', 'YesNo', 'Question'); [Console]::Out.Write($r)", PF_MSG=text)
                return r.stdout.strip() != "No"
        if self.gui:
            return subprocess.run(["zenity", "--question", "--no-markup", "--width=520", "--title=" + NAME, "--text=" + text]).returncode == 0
        try:
            return input("[Y/n] ").strip().lower() not in ("n", "no")
        except EOFError:
            return True

    def ask_folder(self, title):
        if self.gui and WIN:
            r = self._ps("$f = New-Object System.Windows.Forms.FolderBrowserDialog; $f.Description = $env:PF_MSG; $f.ShowNewFolderButton = $true; "
                         "if ($f.ShowDialog() -eq 'OK') { [Console]::Out.Write($f.SelectedPath) }", PF_MSG=title)
            return r.stdout.strip() or None
        if self.gui:
            r = subprocess.run(["zenity", "--file-selection", "--directory", "--title=" + title], capture_output=True, text=True)
            return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else None
        try:
            return input(title + ": ").strip() or None
        except EOFError:
            return None

    def ask_rom(self, why):
        self.say(why)
        if self.gui:   # user 2026-11-28 (AppImage test): after the folder choice the bare file window looked like 'the folder was not taken'
            self._box("Build folder: " + DATA + "\n\n" + why + "\nIn the file window that opens now, select your Landstalker ROM file "
                      "(a 2 MB .md / .bin / .gen dump).", "Information")
        if self.gui and WIN:
            try:
                return win_open_dialog("Select your Landstalker ROM (.md / .bin / .gen)")
            except Exception as e:     # ctypes missing or the dialog failed: PowerShell, then the console prompt
                print("file dialog failed (%s), trying PowerShell" % e, file=sys.stderr)
            r = self._ps("$f = New-Object System.Windows.Forms.OpenFileDialog; $f.Title = 'Select your Landstalker ROM (.md / .bin / .gen)'; "
                         "$f.Filter = 'Mega Drive ROM (*.md;*.bin;*.gen)|*.md;*.bin;*.gen|All files (*.*)|*.*'; "
                         "if ($f.ShowDialog() -eq 'OK') { [Console]::Out.Write($f.FileName) }")
            return r.stdout.strip() or None
        if self.gui:
            r = subprocess.run(["zenity", "--file-selection", "--title=Select your Landstalker ROM (.md / .bin / .gen)"],
                               capture_output=True, text=True)
            return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else None
        try:
            return input("Path to your Landstalker ROM: ").strip() or None
        except EOFError:
            return None

    def progress_open(self, title):
        if self.gui and not WIN:
            self.proc = subprocess.Popen(
                ["zenity", "--progress", "--no-markup", "--width=480", "--title=" + NAME, "--text=" + title,
                 "--percentage=0", "--auto-close"], stdin=subprocess.PIPE, text=True)

    def progress(self, pct, text):
        pct = max(0, min(100, int(pct)))
        line = "%3d%%  %s" % (pct, text)
        if self.proc:
            try:
                self.proc.stdin.write("%d\n# %s\n" % (pct, text))
                self.proc.stdin.flush()
            except (BrokenPipeError, ValueError):
                raise Cancelled()
            if self.proc.poll() is not None:
                raise Cancelled()
        elif RL_DATA:   # the line format RecompLauncher reads
            print("progress %.2f %s" % (pct / 100.0, " ".join(str(text).split())), flush=True)
        else:
            print("\r" + line[:100].ljust(100), end="" if pct < 100 else "\n", flush=True)

    def progress_close(self):
        if self.proc:
            try:
                self.proc.stdin.close()
            except Exception:
                pass
            self.proc.wait()
            self.proc = None


class Cancelled(Exception):
    pass


# ---------------------------------------------------------------- helpers
def sha1(path):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_config():
    try:
        return json.load(open(CONFIG))
    except Exception:
        return {}


def save_config(cfg):
    os.makedirs(DATA, exist_ok=True)
    json.dump(cfg, open(CONFIG, "w"), indent=1)


def check_rom(path):
    """-> (sha1, None) or (None, reason)"""
    if not path or not os.path.isfile(path):
        return None, "File not found: %s" % path
    size = os.path.getsize(path)
    if size != 2 * 1024 * 1024:
        return None, "This is not the expected ROM (size %d bytes, expected 2097152). Raw .md / .bin / .gen dumps only; .smd or zip files must be converted / unpacked first." % size
    h = sha1(path)
    if h not in KNOWN_ROMS:
        return None, "This ROM is not the version Project-Friday supports (SHA-1 %s)." % h
    return h, None


def set_data(path):
    global DATA, CONFIG
    DATA = path
    CONFIG = os.path.join(DATA, "config.json")


def writable_dir(path):
    try:
        os.makedirs(path, exist_ok=True)
        t = os.path.join(path, "pf_write_test.tmp")
        open(t, "w").write("x")
        os.remove(t)
        return True
    except Exception:
        return False


def use_build_folder(ui, target):
    """switch to the build folder `target` (None = the standard folder): remember it in LOCFILE, take the settings (ROM path) along,
    offer to delete the old built game.  -> True when switched."""
    old = DATA
    new = target or DEFAULT_DATA
    if os.path.normcase(os.path.abspath(new)) == os.path.normcase(os.path.abspath(old)):
        if target is None and os.path.isfile(LOCFILE):
            try: os.remove(LOCFILE)
            except Exception: pass
        return True
    if not writable_dir(new):
        ui.error("Cannot write to this folder:\n" + new + "\n\nPlease pick another one.")
        return False
    try:
        if target is None:
            if os.path.isfile(LOCFILE):
                os.remove(LOCFILE)
        else:
            open(LOCFILE, "w", encoding="utf-16" if WIN else "utf-8").write(new + "\n")   # "utf-16" writes the BOM (little endian on Windows)
    except Exception as e:
        ui.error("Cannot remember the build folder (no write access to %s: %s).\nStart the program once with --build-folder DIR "
                 "or set LANDSTALKER_DATA instead." % (LOCFILE, e))
        return False
    cfg = load_config()                    # settings of the old folder (ROM path, notice shown) come along
    set_data(new)
    if cfg and not os.path.isfile(CONFIG):
        save_config(cfg)
    oldb = os.path.join(old, "builds")
    if os.path.isdir(oldb) and ui.yesno("The game will be built again in:\n" + new + "\n\nDelete the old built game (about 1 GB) in:\n" + old + " ?"):
        for sub in ("builds", "selftest-build"):
            if os.path.isdir(os.path.join(old, sub)):
                rmtree(os.path.join(old, sub))
        for f in ("config.json",):
            try: os.remove(os.path.join(old, f))
            except Exception: pass
        try: os.rmdir(old)                     # only if nothing else is left in it
        except Exception: pass
    return True


def choose_build_folder(ui):
    """the question at the first start (and with --choose-build-folder)"""
    for _ in range(3):
        if ui.yesno("Project-Friday builds the game from your ROM on this computer. The built game needs about 1 GB.\n\n"
                    "Use the standard folder?\n" + DEFAULT_DATA + "\n\nYes = standard folder\nNo = choose another folder (a sub folder '"
                    + BUILD_SUB + "' is made in it)"):
            return use_build_folder(ui, None)
        p = ui.ask_folder("Choose the folder for the built game (about 1 GB)")
        if not p:
            continue
        p = os.path.abspath(p)
        if os.path.basename(os.path.normpath(p)) != BUILD_SUB:
            p = os.path.join(p, BUILD_SUB)
        if use_build_folder(ui, p):
            return True
    return use_build_folder(ui, None)


def find_rom(ui, args, cfg):
    cands = [args.rom, os.environ.get("LANDSTALKER_ROM"), cfg.get("rom")]
    for c in cands:
        if c:
            h, why = check_rom(c)
            if h:
                if cfg.get("rom") != os.path.abspath(c):
                    cfg["rom"] = os.path.abspath(c)
                    save_config(cfg)
                return c, h
            ui.say("ROM %s: %s" % (c, why))
            if c == args.rom:
                ui.error(why)
                return None, None
    why = "Please select your Landstalker ROM file."
    for _ in range(3):
        p = ui.ask_rom(why)
        if not p:
            return None, None
        h, why2 = check_rom(p)
        if h:
            cfg["rom"] = os.path.abspath(p)
            save_config(cfg)
            return p, h
        ui.error(why2)
        why = "Please select the correct ROM file."
    return None, None


# ---------------------------------------------------------------- RecompLauncher (GitHub #29), all of it only with RL_DATA
def rl_ready_file():
    """'prepare.done' of recomplauncher.json: a fixed name (the build folder's name changes with every version)"""
    return os.path.join(os.path.abspath(RL_DATA), "ready.txt")


def rl_mods(old):
    """mods folder <data>/Mods; mods from the former place (`old`) are copied once, the originals stay"""
    if os.environ.get("LANDSTALKER_MODS"):
        return
    new = os.path.join(os.path.abspath(RL_DATA), "Mods")
    if not os.path.isdir(new) and os.path.isdir(old):
        tmp = new + ".part"
        try:
            if os.path.isdir(tmp):
                rmtree(tmp)
            shutil.copytree(old, tmp)
            os.replace(tmp, new)
        except Exception as e:
            print("Mods could not be copied from %s (%s), that folder stays in use." % (old, e), file=sys.stderr, flush=True)
            os.environ["LANDSTALKER_MODS"] = old
            return
    os.environ["LANDSTALKER_MODS"] = new


def rl_saves(rom, rom_sha):
    """battery save in <data>/saves (one fixed name per ROM version, so renaming / moving the ROM keeps it); the Friday file and the quick
    saves follow its name (lk_sram_file).  Saves next to the ROM are copied only while the new place has none: nothing is overwritten,
    the originals stay.  If copying fails the old place stays in use (a half copied set would hide the player's save)."""
    if os.environ.get("LANDSTALKER_SAVE"):
        return
    d = os.path.join(os.path.abspath(RL_DATA), "saves")
    stem = "landstalker-" + ("europe" if "Europe" in KNOWN_ROMS[rom_sha] else "usa")
    old_dir, old_stem = os.path.dirname(os.path.abspath(rom)), os.path.splitext(os.path.basename(rom))[0]
    own = re.compile(r"\.(srm|srm\.friday|qs[0-3](-[2-4])?)$")
    tmp = os.path.join(os.path.abspath(RL_DATA), "saves.part")
    try:
        os.makedirs(d, exist_ok=True)
        if not any(f.startswith(stem + ".") for f in os.listdir(d)):
            todo = [f[len(old_stem):] for f in sorted(os.listdir(old_dir)) if f.startswith(old_stem) and own.match(f[len(old_stem):])]
            if os.path.isdir(tmp):
                rmtree(tmp)
            os.makedirs(tmp)
            for x in todo:
                shutil.copy2(os.path.join(old_dir, old_stem + x), os.path.join(tmp, stem + x))
            done = []
            try:
                for x in todo:
                    os.replace(os.path.join(tmp, stem + x), os.path.join(d, stem + x))
                    done.append(x)
            except Exception:
                for x in done:      # only our own fresh copies
                    os.remove(os.path.join(d, stem + x))
                raise
            rmtree(tmp)
            if todo:
                print("Copied %d save file(s) from %s" % (len(todo), old_dir), flush=True)
    except Exception as e:
        print("Saves could not be copied (%s), the place next to the ROM stays in use." % e, file=sys.stderr, flush=True)
        return
    os.environ["LANDSTALKER_SAVE"] = os.path.join(d, stem + ".srm")


TOOL_SUBDIRS = ("worldmap", "modws", "musicmod", "rashader", "achieve")   # tools/ sub folders the build reads (tools/check_docs.py checks this list and the package scripts against the tools)


def build_id(rom_sha):
    """Changes whenever the build inputs change (patches, symbols, seeds, genrecomp revision, ROM)."""
    h = hashlib.sha1(rom_sha.encode())
    files = [os.path.join(HERE, "recomp.json"), os.path.join(HERE, "docs", "symbols.json"), os.path.join(HERE, "docs", "ENTITIES.md"), os.path.join(HERE, "docs", "ROOMS.md"), os.path.join(HERE, "src", "main.c"),
             os.path.join(HERE, "build.sh"), os.path.join(HERE, "vendor", "genrecomp", "VENDOR_REVISION.txt")]
    files += sorted(os.path.join(HERE, "tools", f) for f in os.listdir(os.path.join(HERE, "tools")) if f.endswith((".py", ".c", ".h", ".json", ".sh")))
    for sub in TOOL_SUBDIRS:   # the tools sub folders are build inputs too (a changed modws.c must rebuild)
        wm = os.path.join(HERE, "tools", sub)
        if os.path.isdir(wm):
            files += sorted(os.path.join(wm, f) for f in os.listdir(wm) if f.endswith((".py", ".c", ".h", ".json")))
    if os.path.isdir(os.path.join(HERE, "lang")):
        files += sorted(os.path.join(HERE, "lang", f) for f in os.listdir(os.path.join(HERE, "lang")) if f.endswith((".json", ".dat")))
    for dp, dn, fn in sorted(os.walk(os.path.join(HERE, "data"))):   # v1.9.1: the light data (light_proxies.json, proxies/*.obj, object_blocks.json) is a build input too
        dn.sort(); files += [os.path.join(dp, f) for f in sorted(fn)]
    for f in files:
        if os.path.isfile(f):
            h.update(os.path.basename(f).encode())
            h.update(open(f, "rb").read())
    return h.hexdigest()[:12]


def pick_compiler(args):
    if args.cc:
        return args.cc
    if os.environ.get("CC"):
        return os.environ["CC"]
    z = os.path.join(HERE, "vendor", "zig", "zig.exe" if WIN else "zig")
    if os.path.isfile(z):
        return q(z) + " cc" + (" -target x86_64-windows-gnu" if WIN else "")
    if shutil.which("zig"):
        return "zig cc" + (" -target x86_64-windows-gnu" if WIN else "")
    for c in ("cc", "gcc", "clang"):
        if shutil.which(c):
            return c
    return None


def sdl_flags():
    """-> (cflags, libs) for SDL2: env first, then the headers shipped in vendor/sdl2 + the system's libSDL2-2.0.so.0
    (the dev package with the libSDL2.so symlink is usually missing on user machines), then sdl2-config."""
    if os.environ.get("SDL2_CFLAGS") is not None and os.environ.get("SDL2_LIBS") is not None:
        return os.environ["SDL2_CFLAGS"], os.environ["SDL2_LIBS"]
    inc = os.path.join(HERE, "vendor", "sdl2", "include", "SDL2")
    if WIN:   # MinGW development package of SDL2 (include/SDL2, lib/libSDL2main.a + libSDL2.dll.a, bin/SDL2.dll is copied next to the game)
        if not os.path.isdir(inc):
            raise RuntimeError("vendor/sdl2 is missing in this package")
        ld = os.path.join(HERE, "vendor", "sdl2", "lib")
        return ("-I%s -Dmain=SDL_main" % q(inc),
                "-L%s -lmingw32 %s %s -lm" % (q(ld), q(os.path.join(ld, "libSDL2main.a")), q(os.path.join(ld, "libSDL2.dll.a"))))
    lib = None
    if os.path.isdir(inc):
        try:
            out = subprocess.run(["ldconfig", "-p"], capture_output=True, text=True).stdout
            m = re.search(r"libSDL2-2\.0\.so\.0 .*=> (\S+)", out)
            lib = m.group(1) if m else None
        except OSError:
            pass
        if not lib:
            for d in ("/usr/lib", "/usr/lib64", "/usr/lib/x86_64-linux-gnu", "/lib64", "/lib/x86_64-linux-gnu"):
                if os.path.exists(os.path.join(d, "libSDL2-2.0.so.0")):
                    lib = os.path.join(d, "libSDL2-2.0.so.0")
                    break
        if lib:
            # the parent directory too: SDL_config.h of Debian / Ubuntu includes <SDL2/_real_SDL_config.h>
            return "-I%s -I%s -D_GNU_SOURCE=1 -D_REENTRANT" % (shlex.quote(inc), shlex.quote(os.path.dirname(inc))), shlex.quote(lib)
    if shutil.which("sdl2-config"):
        c = subprocess.check_output(["sdl2-config", "--cflags"], text=True).strip()
        l = subprocess.check_output(["sdl2-config", "--libs"], text=True).strip()
        return c, l
    raise RuntimeError("SDL2 not found: install the SDL2 runtime library (libSDL2-2.0.so.0).")


def patch_steps():
    """The patch / generate commands, read from build.sh so there is ONE list (lines `python3 tools/X args`)."""
    steps = []
    for line in open(os.path.join(HERE, "build.sh"), encoding="utf-8"):
        m = re.match(r'^python3 (tools/\S+\.py)(.*)$', line.rstrip("\n"))
        if not m:
            continue
        rest = re.split(r"\s+(\|\||\|)\s", m.group(2))[0]          # drop `|| echo ...` / `| head`
        script = m.group(1)
        if script in ("tools/symbolize.py", "tools/check_splits.py"):
            continue                                                  # optional diagnostics
        steps.append([script] + shlex.split(rest))
    return steps


# ---------------------------------------------------------------- the build
def build(ui, rom, rom_sha, bid, cc, test=False):
    """test=True (--selftest-build, used by CI on a real Windows runner): no ROM; runs only the patch steps that need neither the ROM nor
    generated code and compiles genrecomp + Genesis Plus GX only (no game), in a throw-away folder."""
    work = os.path.join(DATA, "builds", bid + "-" + rom_sha[:8]) if not test else os.path.join(DATA, "selftest-build")
    exe = os.path.join(work, "out", "landstalker.exe" if os.name == "nt" else "landstalker")
    if not test and os.path.isfile(os.path.join(work, "DONE")) and os.path.isfile(exe):
        return exe
    vendor = os.path.join(HERE, "vendor", "genrecomp")
    if not os.path.isfile(os.path.join(vendor, "CMakeLists.txt")):
        raise RuntimeError("vendor/genrecomp is missing (run tools/make_vendor.py, or use the release package)")
    steps = patch_steps()
    if test:
        steps = [st for st in steps if "$ROM" not in st[1:] and not any(a.startswith("src/recomp") for a in st[1:])]
    n = len(steps)
    # weights (percent): prepare 3, patch/generate chain 57 (the generate step is the long one), compile 40
    ui.progress_open("Building the game from your ROM (first start only, about 5 to 25 minutes) ...")
    if os.path.isdir(work):
        rmtree(work)
    os.makedirs(work)
    log = open(os.path.join(work, "build.log"), "w")

    def run(cmd, label, cwd=work, env=None):
        log.write("\n$ %s\n" % " ".join(cmd))
        log.flush()
        t0 = time.time()
        r = subprocess.run(cmd, cwd=cwd, stdout=log, stderr=subprocess.STDOUT, env=env)
        log.write("## step %s: %.1f s\n" % (label, time.time() - t0))   # timing per step (build speed work 2026-11-28)
        if r.returncode:
            log.close()
            tail = open(os.path.join(work, "build.log")).read()[-1500:]
            raise RuntimeError("Step failed: %s\n\n%s\n\nFull log: %s" % (label, tail, os.path.join(work, "build.log")))

    ui.progress(0, "Preparing sources ...")
    for d in ("tools", "docs"):
        os.makedirs(os.path.join(work, d), exist_ok=True)
    for f in sorted(os.listdir(os.path.join(HERE, "tools"))):
        p = os.path.join(HERE, "tools", f)
        if os.path.isfile(p):
            shutil.copy2(p, os.path.join(work, "tools", f))
    # tools/worldmap (world map code + data, read by patch_worldmap.py / worldmap.py): packaged but not copied until 2026-12-01, every package build
    # stopped at patch_worldmap.py (never released; found by the RecompLauncher test, GitHub #29)
    for sub in TOOL_SUBDIRS:   # (modws / musicmod were missing in the same way: the package test of 2026-12-02 stopped at patch_modws.py)
        shutil.copytree(os.path.join(HERE, "tools", sub), os.path.join(work, "tools", sub), ignore=shutil.ignore_patterns("__pycache__"))
    if os.path.isdir(os.path.join(HERE, "lang")):   # translations (our own text), built by tools/langbuild.py (a step of build.sh) into build/lang
        shutil.copytree(os.path.join(HERE, "lang"), os.path.join(work, "lang"))
    if not os.path.isfile(os.path.join(HERE, "data", "light_proxies.json")):   # v1.9.1 (v1.9.0 bug: data/ was packaged but never copied, the game was built WITHOUT the 3D light shapes)
        raise RuntimeError("The package is incomplete: data/light_proxies.json is missing (" + os.path.join(HERE, "data") + ").")
    if os.path.isdir(os.path.join(HERE, "roomkit")):   # the room editor's recipes (tools/roomkit_cat.py reads tools/../roomkit), 2026-12-12
        shutil.copytree(os.path.join(HERE, "roomkit"), os.path.join(work, "roomkit"))
    shutil.copytree(os.path.join(HERE, "data"), os.path.join(work, "data"))   # read by tools/patch_lights.py (tools/../data): light proxy corrections, Blender shapes, object catalogue
    os.makedirs(os.path.join(work, "build", "lang"), exist_ok=True)
    shutil.copy2(os.path.join(HERE, "docs", "symbols.json"), os.path.join(work, "docs", "symbols.json"))
    shutil.copy2(os.path.join(HERE, "docs", "ENTITIES.md"), os.path.join(work, "docs", "ENTITIES.md"))   # read by tools/patch_shadow.py
    shutil.copy2(os.path.join(HERE, "docs", "ROOMS.md"), os.path.join(work, "docs", "ROOMS.md"))   # read by tools/roommap.py (room names -> map areas)
    shutil.copy2(os.path.join(HERE, "recomp.json"), os.path.join(work, "recomp.json"))
    os.makedirs(os.path.join(work, "src", "recomp"))
    shutil.copy2(os.path.join(HERE, "src", "main.c"), os.path.join(work, "src", "main.c"))
    gr = os.path.join(work, ".deps", "genrecomp")
    shutil.copytree(vendor, gr)
    ui.progress(2, "Preparing genrecomp ...")
    # the three in-place edits of build.sh (kept in sync by hand; verified by comparing the generated tree)
    p = os.path.join(gr, "src", "func_table.c")
    s = open(p).read().replace("#define FUNC_TABLE_SIZE  4096", "#define FUNC_TABLE_SIZE  16384")
    open(p, "w").write(s)
    p = os.path.join(gr, "src", "platform_sdl.c")
    s = open(p).read().replace("SDL_PIXELFORMAT_RGBX8888", "SDL_PIXELFORMAT_ARGB8888")
    if "LANDSTALKER_ASCII" not in s:
        m = "void platform_present_frame(const uint8_t *framebuffer) {\n"
        if m not in s:
            raise RuntimeError("platform_sdl.c layout changed")
        s = s.replace(m, m + open(os.path.join(work, "tools", "ascii_patch.c")).read(), 1)
    open(p, "w").write(s)
    # capstone (python module of the generator): if the system python has none, it goes into OUR data folder (pip --target) and every step gets it on PYTHONPATH.
    # (issue #12, Ubuntu 26.10 / Python 3.14: PEP 668 'externally-managed-environment' refuses `pip install --user`; pip skips that check for --target, and the
    # system python stays untouched on every distribution)
    pylib = os.path.join(DATA, "pylib")
    penv = dict(os.environ)
    if cc:   # tools/worldmap/isomap_cc.py compiles a helper: the package's compiler (an AppImage's is not on its search list; hidden on the Deck by ~/.cache, found 2026-12-01)
        penv.setdefault("TUESDAY_CC", cc)
    penv["PYTHONPATH"] = pylib + (os.pathsep + penv["PYTHONPATH"] if penv.get("PYTHONPATH") else "")
    penv.setdefault("LANDSTALKER_BUILD_CACHE", os.path.join(DATA, "cache"))   # build cache (patch_lights meshes, zigbuild objects): reused by the next build after an update
    if subprocess.run([sys.executable, "-c", "import capstone"], capture_output=True, env=penv).returncode:
        ui.progress(2, "Installing the python module 'capstone' ...")
        wheels = os.path.join(HERE, "vendor", "wheels")
        cmd = [sys.executable, "-m", "pip", "install", "--quiet", "--upgrade", "--target", pylib, "capstone"]
        if os.path.isdir(wheels):
            cmd[5:5] = ["--no-index", "--find-links", wheels]
        # (user report 2026-11-17: a Steam Deck whose system python has NO pip -> '/usr/bin/python3: No module named pip'.) A wheel is a zip that is installed
        # by unpacking it into the target folder (capstone's has no .data part): without a working pip we unpack the bundled wheel ourselves.
        whl = sorted(glob.glob(os.path.join(wheels, "capstone-*.whl"))) if os.path.isdir(wheels) else []
        has_pip = subprocess.run([sys.executable, "-m", "pip", "--version"], capture_output=True).returncode == 0
        if has_pip or not whl:
            try:
                run(cmd, "install capstone")
            except Exception:
                if not whl:
                    raise
                has_pip = False
        if not has_pip and whl:
            import zipfile
            log.write("\n$ unpack %s -> %s (no pip)\n" % (whl[-1], pylib))
            os.makedirs(pylib, exist_ok=True)
            with zipfile.ZipFile(whl[-1]) as z:
                z.extractall(pylib)
            for root, _d, files in os.walk(pylib):
                for f in files:
                    if f.endswith(".so") or ".so." in f:
                        os.chmod(os.path.join(root, f), 0o755)
            if subprocess.run([sys.executable, "-c", "import capstone"], capture_output=True, env=penv).returncode:
                raise RuntimeError("capstone could not be installed (no pip, unpacking the bundled wheel did not help)")
    # the patch / generate chain
    for i, st in enumerate(steps):
        args = [rom if a == "$ROM" else a for a in st[1:]]
        label = os.path.basename(st[0])
        ui.progress(3 + 57.0 * i / n, "Step %d of %d: %s" % (i + 1, n, label))
        run([sys.executable, st[0]] + args, label, env=penv)
    # compile
    env = dict(os.environ)
    env["CC"] = cc
    env["SDL2_CFLAGS"], env["SDL2_LIBS"] = sdl_flags()
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", os.path.join(DATA, "zigcache"))
    env.setdefault("LANDSTALKER_BUILD_CACHE", os.path.join(DATA, "cache"))
    env.setdefault("LANDSTALKER_BUILD_CACHE_MB", "1000")   # players: 1 GB (one build's objects are about 350 MB; the Deck's test builds keep 3 GB); zig cache and light shapes: zigbuild.py run()
    ui.progress(60, "Compiling ...")
    cmd = [sys.executable, os.path.join(work, "tools", "zigbuild.py"), "--cc", cc, "--out", os.path.join(work, "out")] + (["--no-game", "--smoke"] if test else [])
    log.write("\n$ %s\n" % " ".join(cmd))
    log.flush()
    tc0 = time.time()
    pr = subprocess.Popen(cmd, cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)
    for line in pr.stdout:
        log.write(line)
        m = re.match(r"PROGRESS (\d+) (\d+) (\S+)", line)
        if m:
            d, t = int(m.group(1)), max(1, int(m.group(2)))
            ui.progress(60 + 39.0 * d / t, "Compiling %d of %d" % (d, t))
        elif line.startswith("zigbuild: linking"):
            ui.progress(99, "Linking ...")
    if test:
        rc = pr.wait()
        log.close()
        if rc:
            tail = open(os.path.join(work, "build.log")).read()[-1500:]
            raise RuntimeError("Self-test build failed.\n\n%s\n\nFull log: %s" % (tail, os.path.join(work, "build.log")))
        return None
    if pr.wait() or not os.path.isfile(exe):
        log.close()
        tail = open(os.path.join(work, "build.log")).read()[-1500:]
        raise RuntimeError("Compiling failed.\n\n%s\n\nFull log: %s" % (tail, os.path.join(work, "build.log")))
    log.write("## step compile: %.1f s\n" % (time.time() - tc0))
    log.close()
    if WIN:   # the game needs SDL2.dll next to it
        shutil.copy2(os.path.join(HERE, "vendor", "sdl2", "bin", "SDL2.dll"), os.path.join(work, "out", "SDL2.dll"))
    lra = os.path.join(HERE, "vendor", "librashader", "librashader.dll" if WIN else "librashader.so")   # RetroArch slang shaders (tools/patch_rashader.py loads it from the game's folder; without it the option offers only Off)
    if os.path.isfile(lra): shutil.copy2(lra, os.path.join(work, "out", os.path.basename(lra)))
    if os.path.isdir(os.path.join(work, "build", "lang")):   # the language files stay next to the program (<exe dir>/lang)
        shutil.copytree(os.path.join(work, "build", "lang"), os.path.join(work, "out", "lang"))
    if os.path.isdir(os.path.join(work, "build", "roommap")):   # room map data (tools/roommap.py), <exe dir>/roommap
        shutil.copytree(os.path.join(work, "build", "roommap"), os.path.join(work, "out", "roommap"))
    if os.path.isdir(os.path.join(work, "build", "worldmap")):   # world map data (tools/worldmap.py), <exe dir>/worldmap: only what the game reads
        os.makedirs(os.path.join(work, "out", "worldmap"), exist_ok=True)
        for n in ("map.bin", "layout.map", "layout_overworld.map", "layout_overworld.map.bake", "rooms.txt"):
            if os.path.isfile(os.path.join(work, "build", "worldmap", n)):
                shutil.copy2(os.path.join(work, "build", "worldmap", n), os.path.join(work, "out", "worldmap", n))
    if os.path.isdir(os.path.join(work, "roomkit")):   # own rooms / the room editor (user 2026-12-12: players see the Rooms tab with its grounds): the room kit catalogue
        ui.progress(97, "Room kit for the room editor (about a minute) ...")   # cut from THIS player's ROM, <exe dir>/roomkit.cat; without it the game runs, the editor has no grounds
        try:
            with open(os.path.join(work, "build.log"), "a") as log:
                r = subprocess.run([sys.executable, os.path.join(work, "tools", "roomkit_cat.py"), rom, os.path.join(work, "out", "roomkit.cat")], cwd=work, stdout=log, stderr=subprocess.STDOUT, env=penv)
            if r.returncode: print("firstrun: the room kit catalogue failed (see build.log); the game runs without it")
        except Exception as e:
            print("firstrun: the room kit catalogue failed:", e)
    # the generated sources are no longer needed: keep only the program (saves disk space)
    rmtree(os.path.join(work, "src"))
    rmtree(os.path.join(work, ".deps"))
    rmtree(os.path.join(work, "out", "obj"))
    open(os.path.join(work, "DONE"), "w").write(time.strftime("%Y-%m-%d %H:%M:%S\n"))
    # remove older builds
    bd = os.path.join(DATA, "builds")
    for d in os.listdir(bd):
        if os.path.join(bd, d) != work:
            rmtree(os.path.join(bd, d))
    ui.progress(100, "Done")
    return exe


def selftest(cc):
    """Compile and link a tiny SDL2 program with exactly the compiler and flags the real build uses (no ROM needed)."""
    import tempfile
    if cc is None:
        print("selftest FAILED: no C compiler found")
        return 1
    cflags, libs = sdl_flags()
    d = tempfile.mkdtemp(prefix="pf-selftest-")
    src, exe = os.path.join(d, "t.c"), os.path.join(d, "t.exe" if WIN else "t")
    if WIN and os.path.isfile(os.path.join(HERE, "vendor", "sdl2", "bin", "SDL2.dll")):
        shutil.copy2(os.path.join(HERE, "vendor", "sdl2", "bin", "SDL2.dll"), os.path.join(d, "SDL2.dll"))
    open(src, "w").write('#include <SDL.h>\nint main(int argc, char *argv[]) { (void)argc; (void)argv; return SDL_MAJOR_VERSION == 2 ? 0 : 1; }\n')   # SDL redefines main to SDL_main (MinGW)
    env = dict(os.environ, ZIG_GLOBAL_CACHE_DIR=os.path.join(d, "zigcache"))
    r = subprocess.run(shlex.split(cc) + shlex.split(cflags) + [src] + shlex.split(libs) + ["-o", exe], capture_output=True, text=True, env=env)
    if r.returncode:
        print("selftest FAILED (compile / link):\n" + r.stderr[-1500:])
        return 1
    if subprocess.run([exe]).returncode:
        print("selftest FAILED (run)")
        return 1
    print("selftest ok: compiler '%s', SDL2 headers and library work" % cc)
    rmtree(d)
    return 0


def smoke_run():
    """CI (--selftest-run, after --selftest-build): start genrecomp with a dummy ROM (no ROM, no game) twice, the second time with an existing
    battery RAM file next to it, in a folder whose name has a space (like a user's 'F:\\PC Rom Mods\\...'). A crash (e.g. 0xC0000005) fails the step."""
    work = os.path.join(DATA, "selftest-build")
    exe = os.path.join(work, "out", "smoke.exe" if WIN else "smoke")
    if not os.path.isfile(exe):
        print("selftest-run FAILED: %s is missing (run --selftest-build first)" % exe)
        return 1
    if WIN:
        shutil.copy2(os.path.join(HERE, "vendor", "sdl2", "bin", "SDL2.dll"), os.path.join(work, "out", "SDL2.dll"))
    d = os.path.join(work, "rom dir")
    os.makedirs(d, exist_ok=True)
    rom, srm = os.path.join(d, "dummy rom.md"), os.path.join(d, "dummy rom.srm")
    subprocess.run([sys.executable, os.path.join(HERE, "tools", "make_dummy_rom.py"), rom], check=True)
    if os.path.isfile(srm):
        os.remove(srm)
    env = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", SDL_RENDER_DRIVER="software")   # CI runners have no GPU
    for n, label in ((1, "first start (no save file)"), (2, "second start (existing save file)")):
        if n == 2:
            open(srm, "wb").write(bytes(range(256)) * 256)
        r = subprocess.run([exe, rom], capture_output=True, text=True, env=env, timeout=120)
        print("--- %s: exit code %d (0x%X)\n%s%s" % (label, r.returncode, r.returncode & 0xFFFFFFFF, r.stdout[-1500:], r.stderr[:3000]))
        if r.returncode or "smoke: ok" not in r.stderr:
            print("selftest-run FAILED at the %s" % label)
            if WIN:   # diagnosis: the load steps one by one
                r = subprocess.run([exe, rom], capture_output=True, text=True, env=dict(env, SMOKE_STEPS="1"), timeout=120)
                print("--- step by step: exit code 0x%X\n%s" % (r.returncode & 0xFFFFFFFF, "\n".join(l for l in r.stderr.splitlines() if l.startswith("smoke:") and not l.startswith("smoke:   "))[:2500]))
                for label2, env2, cwd2, rom2 in (("LANDSTALKER_SAVE set", dict(env, LANDSTALKER_SAVE=os.path.join(d, "x.srm")), None, rom),
                                                 ("relative ROM path", env, d, os.path.basename(rom))):
                    r = subprocess.run([exe, rom2], capture_output=True, text=True, env=env2, cwd=cwd2, timeout=120)
                    print("--- variant %s: exit code 0x%X, %s" % (label2, r.returncode & 0xFFFFFFFF, "ok" if "smoke: ok" in r.stderr else "FAILED"))
            return 1
    print("selftest-run ok: genrecomp starts with a dummy ROM, with and without an existing save file")
    return 0


# ---- the 3D remake in the package (user 2026-12-25: Linux and Windows alike) ----
PICKED_REMAKE = 11     # exit code of the game: REMAKE was picked on the title screen (tools/patch_titlepick.py, LANDSTALKER_REMAKE_WAIT=1)
BACK_TO_TITLE = 10     # exit code of the remake: back to the title screen (remake/godot/saves.gd)


def remake_program():
    """the exported remake of this package, None = a package without it (then nothing changes)"""
    p = os.environ.get("LANDSTALKER_REMAKE_PROGRAM") or os.path.join(HERE, "remake", "Project-Friday-Remake" + (".exe" if WIN else ".x86_64"))      # LANDSTALKER_REMAKE_PROGRAM = the exported 3D remake (default remake/ in the package)
    return p if os.path.isfile(p) else None


def start_step(ui, label, cmd, work, limit):
    """one of the steps between the build and the game.  They used to run without a word: 46 s on the first start on the Deck, longer on a Windows PC with a virus
    scanner, and the player looked at an empty console (user report 2026-12-27: 'blank MS-DOS screen').  Now each says what it does; lines 'step: ...' of the tool are
    shown at once, everything goes to start.log.  A step that hangs is stopped after `limit` seconds and the game starts without it."""
    import threading
    ui.say(label)
    t0 = time.time()
    with open(os.path.join(work, "start.log"), "a", encoding="utf-8", errors="replace") as log:
        log.write("\n## %s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), label)); log.flush()
        pr = subprocess.Popen(cmd, cwd=work, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
                              env=dict(os.environ, PYTHONUNBUFFERED="1", PYTHONUTF8="1", LANDSTALKER_TEMPLATES_LATER="1"))
        late = threading.Timer(limit, pr.kill); late.start()
        try:
            for line in pr.stdout:
                log.write(line); log.flush()
                if line.startswith("step: "):
                    ui.say("  " + line[6:].rstrip())
            pr.wait()
        finally:
            late.cancel()
        log.write("## ended with code %s after %.1f s\n" % (pr.returncode, time.time() - t0))


def paint_templates(rom, work):
    """the texture templates for people who make mods (<mods>/textures/materials/_templates): painted beside the running game, nobody waits for them; those that are there already are left alone"""
    tool = os.path.join(work, "tools", "texmatfolder.py")
    if not os.path.isfile(tool):
        return
    env = dict(os.environ, PYTHONUTF8="1"); env.pop("LANDSTALKER_TEMPLATES_LATER", None)
    more = dict(creationflags=0x08000000 | 0x4000) if WIN else dict(preexec_fn=lambda: os.nice(15), start_new_session=True)      # no window of its own, low priority
    with open(os.path.join(work, "templates.log"), "w", encoding="utf-8") as log:
        subprocess.Popen([sys.executable, tool, rom, os.environ["LANDSTALKER_MODS"]], cwd=work, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, env=env, **more)


def need_numpy(log):
    """the ROM tools of the remake need numpy: the system's, else the wheel of the package for this python, unpacked into OUR python folder (as capstone; no pip needed)"""
    pylib = os.path.join(DATA, "pylib")
    env = dict(os.environ); env["PYTHONPATH"] = pylib + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    there = lambda: subprocess.run([sys.executable, "-c", "import numpy"], capture_output=True, env=env).returncode == 0
    if there():
        return env
    import zipfile
    whl = glob.glob(os.path.join(HERE, "vendor", "wheels", "numpy-*-cp%d%d-*.whl" % sys.version_info[:2]))
    if whl:
        log.write("unpack %s -> %s\n" % (whl[0], pylib))
        os.makedirs(pylib, exist_ok=True)
        with zipfile.ZipFile(whl[0]) as z:
            z.extractall(pylib)
    elif subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--target", pylib, "numpy"], stdout=log, stderr=log).returncode:
        raise RuntimeError("The remake needs the python module 'numpy', and this package has none for Python %d.%d. Install it with your system's package manager (python3-numpy)." % sys.version_info[:2])
    if not there():
        raise RuntimeError("The python module 'numpy' could not be loaded, see remake.log.")
    return env


REMAKE_SPACE = 9 << 29     # 4.5 GB: models and rooms unpacked (about 1.8 GB), what is written in between (1.6 GB, removed again), music, sounds


def prepare_remake(ui, rom, exe, env):
    """the first time REMAKE is picked: unpack the models and rooms of the package (remake/remake.pack, remake/tools/ship.py) and make the rest from the player's own ROM (remake/tools/player_data.py: programs of the rooms, texts, letters,
    sounds, music, opening).  Everything goes to <build folder>/remake/.  -> environment of the remake, None = cancelled or failed (then the title screen comes back)"""
    pack = os.path.join(HERE, "remake", "remake.pack")
    if not os.path.isfile(pack):
        return env                      # a source checkout: the remake finds its folders itself (remake/godot/where.gd)
    base = os.path.join(DATA, "remake"); assets = os.path.join(base, "assets"); src = os.path.join(base, "src"); done = os.path.join(base, "DONE")
    out = dict(env, LANDSTALKER_REMAKE_ASSETS=assets, LANDSTALKER_REMAKE_DATA=os.path.join(base, "data"), LANDSTALKER_REMAKE_LANG=os.path.join(HERE, "lang"))
    st = os.stat(pack); state = "%s %d %s" % (os.path.basename(os.path.dirname(os.path.dirname(exe))), st.st_size, sha1(os.path.join(HERE, "remake", "src", "tools", "player_data.py")))
    if os.path.isfile(done) and open(done).read() == state:
        return out
    os.makedirs(assets, exist_ok=True)
    if not os.path.isfile(done) and shutil.disk_usage(base).free < REMAKE_SPACE:
        ui.error("The remake needs about 4.5 GB of free space for the preparation (2 GB of it stay) in\n" + base + "\nOnly %.1f GB are free there." % (shutil.disk_usage(base).free / 1e9))
        return None
    ui.say("Preparing the remake. This happens once and takes 5 to 15 minutes.")
    ui.progress_open("Preparing the remake (once, 5 to 15 minutes) ...")
    pr = None
    try:
        with open(os.path.join(base, "remake.log"), "w", encoding="utf-8", errors="replace") as log:
            penv = need_numpy(log)
            penv.update(LANDSTALKER_REMAKE_ASSETS=assets, R_ROM=rom, LANDSTALKER_BIN=exe, PYTHONUNBUFFERED="1", PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
            rmtree(src) if os.path.isdir(src) else None
            shutil.copytree(os.path.join(HERE, "remake", "src"), os.path.join(src, "remake"))          # the tools look for each other as in the repository: remake/ beside landstalker/
            for d in ("tools", "lang", "docs", "data"):
                if os.path.isdir(os.path.join(HERE, d)):
                    shutil.copytree(os.path.join(HERE, d), os.path.join(src, "landstalker", d))
            tools = os.path.join(src, "remake", "tools")
            for cmd, a, b in (([os.path.join(tools, "ship.py"), "unpack", pack, assets], 0, 15), ([os.path.join(tools, "player_data.py")], 15, 100)):
                log.write("\n$ %s\n" % " ".join(cmd)); log.flush()
                pr = subprocess.Popen([sys.executable] + cmd, cwd=tools, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", env=penv)
                ui.progress(a, "Preparing the remake ...")
                for line in pr.stdout:
                    log.write(line); log.flush()
                    w = line.split(None, 2)
                    if len(w) == 3 and w[0] == "progress" and w[1].isdigit():
                        ui.progress(min(99, a + (b - a) * int(w[1]) / 100.0), w[2].strip())
                if pr.wait():
                    raise RuntimeError("Preparing the remake did not work (step %s).\nDetails: %s" % (os.path.basename(cmd[0]), log.name))
        open(done, "w").write(state)
        rmtree(src)
        ui.progress(100, "Done")
        ui.progress_close()
        return out
    except Cancelled:                   # what is finished stays, the next time it goes on from there
        if pr and pr.poll() is None:
            pr.kill()
        ui.progress_close()
        ui.say("Cancelled, back to the title screen.")
        return None
    except Exception as e:
        if pr and pr.poll() is None:
            pr.kill()
        ui.progress_close()
        ui.error(str(e))
        return None


def play_both(game, cwd, remake, env, ready=None):
    """classic game and remake in turn: each ends with its code when the other one is wanted; no shell script, so the same on Windows.  ready() = prepares the remake, gives its environment or None"""
    env = dict(env, LANDSTALKER_REMAKE_WAIT="1")
    if env.get("LANDSTALKER_MODS"):
        env.setdefault("LANDSTALKER_GODOT_MODS", env["LANDSTALKER_MODS"])
    while True:
        code = subprocess.call(game, env=env, cwd=cwd)
        if code != PICKED_REMAKE:
            return code
        other = ready(env) if ready else env
        if other is None:
            continue
        code = subprocess.call([remake], env=dict(other, LANDSTALKER_REMAKE_BACK="1"), cwd=os.path.dirname(remake))
        if code != BACK_TO_TITLE:
            return code
        try:                            # own songs chosen in the remake (its menu, page Mods) hold in the classic game too, at once
            tool = os.path.join(os.path.dirname(cwd), "tools", "musicmod.py")
            if env.get("LANDSTALKER_MODS") and os.path.isfile(tool):
                subprocess.run([sys.executable, tool, os.path.join(cwd, "lang"), env["LANDSTALKER_MODS"]], timeout=30, capture_output=True)
        except Exception:
            pass


def main():
    # MOD LAYER: the mods folder (next to the AppImage / <app>\Mods) must be known BEFORE the build: the build's langbuild mixes the mods in,
    # and the start only rebuilds languages whose mod is NEWER than the built file, so a build that looked into <work>/Mods ignored the player's
    # old mods after every update (found 2026-11-22 testing the v1.9.11 CI AppImage)
    try:
        sys.path.insert(0, os.path.join(HERE, "tools")); import modlayer
        if RL_DATA:
            rl_mods(modlayer.mods_for_app(HERE))
        os.environ.setdefault("LANDSTALKER_MODS", modlayer.mods_for_app(HERE))
    except Exception:
        pass
    argv = sys.argv[1:]
    game_args = []
    if "--" in argv:
        i = argv.index("--")
        argv, game_args = argv[:i], argv[i + 1:]
    import argparse
    ap = argparse.ArgumentParser(description=NAME + " launcher")
    ap.add_argument("--rom")
    ap.add_argument("--rebuild", action="store_true")
    ap.add_argument("--cc")
    ap.add_argument("--no-gui", action="store_true")
    ap.add_argument("--build-only", action="store_true")
    ap.add_argument("--choose-build-folder", action="store_true", help="ask again where the built game goes (GitHub #26)")
    ap.add_argument("--build-folder", help="put the built game into DIR/%s and remember it" % BUILD_SUB)
    ap.add_argument("--selftest", action="store_true", help="check compiler + SDL2 headers / library without a ROM (used by CI)")
    ap.add_argument("--selftest-run", action="store_true", help="CI: after --selftest-build, start genrecomp with a dummy ROM twice (second time with a save file)")
    ap.add_argument("--selftest-build", action="store_true", help="CI: run the ROM-free patch steps and compile genrecomp + Genesis Plus GX (no ROM, no game)")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest(pick_compiler(args))
    if args.selftest_run:
        return smoke_run()
    if args.selftest_build:
        ui = Ui(False)
        cc = pick_compiler(args)
        if cc is None:
            print("selftest-build FAILED: no C compiler found")
            return 1
        try:
            build(ui, None, "0" * 40, "selftest", cc, test=True)
        except Exception as e:
            print("selftest-build FAILED: " + str(e))
            return 1
        ui.progress_close()
        print("\nselftest-build ok: patch steps and compile of genrecomp + Genesis Plus GX work on this machine")
        return 0
    ui = Ui(not args.no_gui)
    if not os.environ.get("LANDSTALKER_DATA"):   # GitHub #26: where the ~1 GB build goes
        if args.build_folder:
            p = os.path.abspath(args.build_folder)
            if os.path.basename(os.path.normpath(p)) != BUILD_SUB:
                p = os.path.join(p, BUILD_SUB)
            if not use_build_folder(ui, p):
                return 1
        elif args.choose_build_folder or (not os.path.isfile(LOCFILE) and not os.path.isfile(os.path.join(DEFAULT_DATA, "config.json"))
                                          and not os.path.isdir(os.path.join(DEFAULT_DATA, "builds"))):
            choose_build_folder(ui)
    cfg = load_config()
    if not cfg.get("notice_shown"):
        ui.info(NOTICE)
        cfg["notice_shown"] = True
        save_config(cfg)
    rom, rom_sha = find_rom(ui, args, cfg)
    if not rom:
        ui.error("No valid Landstalker ROM was selected, nothing was started. Start the program again and pick your ROM file "
                 "(a raw 2 MB .md / .bin / .gen dump).")
        return 1
    cc = pick_compiler(args)
    bid = build_id(rom_sha)
    try:
        if args.rebuild:
            rmtree(os.path.join(DATA, "builds"))
            if os.path.isdir(os.path.join(DATA, "cache")):
                rmtree(os.path.join(DATA, "cache"))   # a clean rebuild does not reuse cached results
        if cc is None and not os.path.isfile(os.path.join(DATA, "builds", bid + "-" + rom_sha[:8], "DONE")):
            ui.error("No C compiler found (the release package brings its own; for a source checkout install gcc or zig).")
            return 1
        if RL_DATA:
            bdir = os.path.join(DATA, "builds", bid + "-" + rom_sha[:8])
            if os.path.isfile(os.path.join(bdir, "DONE")):
                if args.build_only:
                    print("progress 1 Already built", flush=True)
            elif os.path.isfile(rl_ready_file()):
                os.remove(rl_ready_file())      # gone before the build starts: an interrupted build never looks finished
        exe = build(ui, rom, rom_sha, bid, cc)
        if RL_DATA:
            os.makedirs(os.path.abspath(RL_DATA), exist_ok=True)
            open(rl_ready_file(), "w").write(bid + "-" + rom_sha[:8] + "\n")
    except Cancelled:
        ui.say("Cancelled.")
        return 2
    except Exception as e:
        ui.progress_close()
        ui.error(str(e))
        return 1
    ui.progress_close()
    if args.build_only:
        print("built:", exe)
        return 0
    # Japanese (the original text): made from a Japanese ROM next to the ROM at every start (~2 s), so a ROM added later works without a rebuild and a removed one
    # disappears from the language list (tools/jplang.py; user 2026-11-14)
    work = os.path.dirname(os.path.dirname(exe))
    jt = os.path.join(work, "tools", "jplang.py")
    if os.path.isfile(jt):
        try:
            start_step(ui, "Looking for a Japanese ROM ...", [sys.executable, jt, rom, os.path.join(work, "out", "lang")], work, 120)
        except Exception:
            pass
    # MOD LAYER (user 2026-11-22): mods stay in the Project-Friday folder (ZIP / install folder: Mods\, AppImage: 'Project-Friday Mods' next to
    # the AppImage file; tools/modlayer.py mods_for_app); modlayer.py sync rebuilds every language whose mod is newer than its built file
    # (~3 s) and rewrites 'Mod Workshop.html' there
    ml = os.path.join(work, "tools", "modlayer.py")
    if os.path.isfile(ml):
        try:
            sys.path.insert(0, os.path.dirname(ml)); import modlayer
            os.environ.setdefault("LANDSTALKER_MODS", modlayer.mods_for_app(HERE))   # also seen by the game (env below)
            start_step(ui, "Preparing mods and the Mod Workshop ...",
                       [sys.executable, ml, "sync", rom, os.path.join(work, "lang"), os.path.join(work, "out", "lang")], work, 600)
            paint_templates(rom, work)
        except Exception:
            pass
    if RL_DATA:
        rl_saves(rom, rom_sha)      # only here, not in the setup step: RecompLauncher may put its own backup back before the first start
    ui.say("Starting the game. Its window opens now; this window stays open while you play.")
    env = dict(os.environ)
    env.setdefault("HOME", os.path.expanduser("~"))     # the game keeps its settings in ~/.landstalker_* (Windows: the user profile)
    prog = remake_program()
    if prog:
        return play_both([exe] + game_args + [rom], os.path.dirname(exe), prog, env, lambda e: prepare_remake(ui, rom, exe, e))
    if WIN:
        return subprocess.call([exe] + game_args + [rom], env=env, cwd=os.path.dirname(exe))
    os.execv(exe, [exe] + game_args + [rom])


if __name__ == "__main__":
    sys.exit(main())
