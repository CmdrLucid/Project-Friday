#!/usr/bin/env python3
"""Compile + link the game WITHOUT cmake / make (for the release launcher, works with `zig cc`, gcc or clang).

Same sources, defines and flags as CMakeLists.txt + .deps/genrecomp/CMakeLists.txt, only the build driver differs:
  python3 tools/zigbuild.py [--cc "zig cc"] [--out build_zig] [--extra "-fsanitize=undefined -g"] [--jobs N] [--sdl-cflags "..."] [--sdl-libs "..."]

Environment: CC (default: "zig cc" if `zig` is on PATH, else cc), SDL2_CFLAGS / SDL2_LIBS (default: sdl2-config).
Output: <out>/landstalker (objects in <out>/obj, rebuilt only when a source or header is newer).
Progress lines: `PROGRESS done total name` on stdout (the launcher turns them into the progress bar).
"""
import argparse, glob, os, re, shlex, shutil, subprocess, sys, threading
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GR = os.path.join(ROOT, ".deps", "genrecomp")
GPGX = os.path.join(GR, "ext", "Genesis-Plus-GX", "core")

# keep in sync with .deps/genrecomp/CMakeLists.txt (checked by --check-list)
GPGX_SRC = """genesis system io_ctrl loadrom mem68k membnk memz80 state vdp_ctrl vdp_render
m68k/m68kcpu m68k/s68kcpu z80/z80 sound/blip_buf sound/eq sound/psg sound/sound sound/ym2612 sound/ym2413
sound/ym3438 sound/opll cart_hw/md_cart cart_hw/sms_cart cart_hw/sram cart_hw/eeprom_93c cart_hw/eeprom_i2c
cart_hw/eeprom_spi cart_hw/flash_cfi cart_hw/ggenie cart_hw/areplay cart_hw/megasd cart_hw/yx5200
cart_hw/svp/svp cart_hw/svp/ssp16 input_hw/input input_hw/gamepad input_hw/activator input_hw/graphic_board
input_hw/lightgun input_hw/mouse input_hw/paddle input_hw/smash input_hw/sportspad input_hw/teamplayer
input_hw/terebi_oekaki input_hw/xe_1ap cd_hw/cdc cd_hw/cdd cd_hw/gfx cd_hw/pcm cd_hw/scd cd_hw/cd_cart""".split()
GR_SRC = "genrecomp m68k bus func_table lk_symtab io platform_sdl input".split()
DEFS = ["-DHAVE_NO_SPRITE_LIMIT", "-DLSB_FIRST", "-DUSE_32BPP_RENDERING"]
INC_SUB = ["", "m68k", "z80", "sound", "cart_hw", "cart_hw/svp", "cd_hw", "input_hw", "ntsc", "sound/minimp3"]


# CACHE LIMITS (user 2026-12-01: 36 GB of zig cache on the Deck, players must not get that either; nothing here touches the game, saves or mods).
# zig never cleans its global cache and one compile of vdp_render.c leaves 300 MB in it.  Its index (h/) refers to the stored files (o/), so single
# files are never removed: above the limit the WHOLE folder is emptied after the build (our own object cache keeps the next build fast).
def prune_files(files, limit):
    """remove the files used longest ago (mtime) until the rest fits into `limit` bytes"""
    fs = []
    for f in files:
        try:
            st = os.stat(f); fs.append((st.st_mtime, st.st_size, f))
        except OSError:
            pass
    tot = sum(f[1] for f in fs)
    for mt, sz, f in sorted(fs):
        if tot <= limit:
            break
        try:
            os.remove(f); tot -= sz
        except OSError:
            pass
    return tot


def zig_cache_use(zc):
    """mark the zig cache as in use by this build -> the mark file (next to the cache), None if that is not possible"""
    mark = "%s.use-%d" % (zc, os.getpid())
    try:
        os.makedirs(os.path.dirname(zc), exist_ok=True)
        open(mark, "w").close()
        return mark
    except OSError:
        return None


def zig_cache_limit(zc, mark, limit):
    """empty the zig cache when it is larger than `limit` bytes.  Only a real folder named zigcache, and never while another build uses it (its
    mark file; one older than 6 hours is left over from an interrupted build)."""
    import time
    if not mark or os.path.basename(zc) != "zigcache" or os.path.islink(zc) or not os.path.isdir(zc):
        return False
    for m in glob.glob(glob.escape(zc) + ".use-*"):
        if m == mark:
            continue
        try:
            if time.time() - os.path.getmtime(m) < 6 * 3600:
                return False
            os.remove(m)
        except OSError:
            return False
    tot = 0
    for dp, dn, fn in os.walk(zc):
        for f in fn:
            try:
                tot += os.lstat(os.path.join(dp, f)).st_size
            except OSError:
                pass
    if tot <= limit:
        return False
    shutil.rmtree(zc, ignore_errors=True)
    print("zigbuild: zig cache emptied (%.1f GB, limit %.1f GB): %s" % (tot / 1e9, limit / 1e9, zc), flush=True)
    return True


def run():
    # without this zig uses ~/.cache/zig, which nothing limits (3 GB from test builds)
    zc = os.path.abspath(os.environ.setdefault("ZIG_GLOBAL_CACHE_DIR", os.path.join(os.path.expanduser("~"), ".cache", "project-friday-build", "zigcache")))
    mark = zig_cache_use(zc)
    try:
        return main()
    finally:
        try:
            cdir = os.environ.get("LANDSTALKER_BUILD_CACHE") or os.path.join(os.path.expanduser("~"), ".cache", "project-friday-build", "cache")
            if cdir != "off":   # light shapes of patch_lights.py (_mcache): a full set is about 540 MB
                prune_files(glob.glob(os.path.join(glob.escape(cdir), "lightmesh", "*.pickle")), int(os.environ.get("LANDSTALKER_MESH_CACHE_MB", "1000")) << 20)   # limit of the light shape cache in MB (default 1000)
            zig_cache_limit(zc, mark, int(os.environ.get("LANDSTALKER_ZIG_CACHE_MB", "1000")) << 20)   # zig's own cache is emptied after a build above this size in MB (default 1000)
        except Exception as e:
            print("zigbuild: cache limit skipped (%s)" % e, flush=True)
        if mark:
            try:
                os.remove(mark)
            except OSError:
                pass


def win_manifest(a):
    """Windows: a manifest resource with activeCodePage UTF-8 (Windows 10 1903+), so fopen / opendir / mkdir / getenv of the game take UTF-8 paths.
    Without it a folder with a non-ASCII name (user name 'Jürgen' in %LOCALAPPDATA%, a song 'Café.ogg') was a different, wrong path: SDL_GetBasePath,
    the Python tools and the lang files give UTF-8 (shown under Proton 2026-12-02: 'Jürgen' -> 'JÃ¼rgen').  zig cc compiles the .rc itself."""
    if "windows" not in a.cc:
        return []
    d = os.path.join(a.out, "obj"); os.makedirs(d, exist_ok=True)
    mf, rc = os.path.join(d, "lk_utf8.manifest"), os.path.join(d, "lk_utf8.rc")
    with open(mf, "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
                '<assembly manifestVersion="1.0" xmlns="urn:schemas-microsoft-com:asm.v1">\n'
                '  <application xmlns="urn:schemas-microsoft-com:asm.v3">\n'
                '    <windowsSettings>\n'
                '      <activeCodePage xmlns="http://schemas.microsoft.com/SMI/2019/WindowsSettings">UTF-8</activeCodePage>\n'
                '    </windowsSettings>\n'
                '  </application>\n'
                '</assembly>\n')
    with open(rc, "w", encoding="utf-8") as f:   # 1 = CREATEPROCESS_MANIFEST_RESOURCE_ID, 24 = RT_MANIFEST
        f.write('#pragma code_page(65001)\n1 24 "%s"\n' % os.path.abspath(mf).replace("\\", "/"))
    return ["lk_utf8.rc"]   # relative: zig 0.16 says 'FileNotFound' for an .rc outside the working folder (tested 2026-12-02)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cc", default=os.environ.get("CC") or ("zig cc" if shutil.which("zig") else "cc"))
    ap.add_argument("--out", default=os.path.join(ROOT, "build_zig"))
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
    ap.add_argument("--sdl-cflags", default=os.environ.get("SDL2_CFLAGS"))
    ap.add_argument("--sdl-libs", default=os.environ.get("SDL2_LIBS"))
    ap.add_argument("--extra", default="", help="extra compile + link flags for every file, e.g. \"-fsanitize=undefined -g\"")
    ap.add_argument("--extra-gpgx", default="", help="additional flags only for the Genesis Plus GX files (e.g. \"-fno-sanitize=shift\" to skip its known benign shifts)")
    ap.add_argument("--no-game", action="store_true", help="compile genrecomp + Genesis Plus GX only (no generated code, no link): environment check")
    ap.add_argument("--smoke", action="store_true", help="with --no-game: also link <out>/smoke (tools/smoke_main.c: init, load a dummy ROM, run frames; CI smoke test without a ROM)")
    ap.add_argument("--check-list", action="store_true", help="only compare the source list with genrecomp's CMakeLists.txt")
    a = ap.parse_args()

    if a.check_list:
        cm = open(os.path.join(GR, "CMakeLists.txt")).read()
        miss = [s for s in GPGX_SRC if "${GPGX_DIR}/%s.c" % s not in cm]
        miss += [s for s in GR_SRC if "src/%s.c" % s not in cm]
        print("source list differs from CMakeLists.txt:" if miss else "source list ok", miss or "")
        return 1 if miss else 0

    cc = shlex.split(a.cc) + shlex.split(a.extra)
    if not os.path.isdir(GPGX):
        sys.exit("genrecomp not found at %s" % GR)
    sdl_c = shlex.split(a.sdl_cflags if a.sdl_cflags is not None else subprocess.check_output(["sdl2-config", "--cflags"], text=True))
    sdl_l = shlex.split(a.sdl_libs if a.sdl_libs is not None else subprocess.check_output(["sdl2-config", "--libs"], text=True))

    inc_gpgx = ["-I" + os.path.join(GPGX, s).rstrip("/") for s in INC_SUB]
    inc_common = ["-I" + os.path.join(GR, "include"), "-I" + os.path.join(GR, "src"), "-I" + os.path.join(ROOT, "src")]
    jobs = []  # (src, obj, flags)
    O = ["-O3", "-DNDEBUG"]
    for s in GPGX_SRC:
        jobs.append((os.path.join(GPGX, s + ".c"), "gpgx_" + s.replace("/", "_"),
                     O + ["-std=gnu17", "-w"] + shlex.split(a.extra_gpgx) + DEFS + inc_gpgx + ["-I" + os.path.join(GR, "include"), "-I" + os.path.join(GR, "src")] + sdl_c))
    if os.path.isfile(os.path.join(GPGX, "lk_lightdata.c")):   # LK_LTDATAFILE v1 (tools/patch_lights.py): the light shape tables, split off vdp_render.c
        jobs.append((os.path.join(GPGX, "lk_lightdata.c"), "gpgx_lk_lightdata", O + ["-std=gnu17", "-w"]))
    try: _cm = open(os.path.join(GR, "CMakeLists.txt")).read()
    except OSError: _cm = ""
    for _t in sorted(set(re.findall(r"\$\{GPGX_DIR\}/(sound/tremor/\w+)\.c", _cm))):   # LK_MUSICMOD v3 (tools/patch_musicmod.py): the OGG decoder Tremor, when genrecomp's list has it
        jobs.append((os.path.join(GPGX, _t + ".c"), "gpgx_" + _t.replace("/", "_"), O + ["-std=gnu17", "-w"] + DEFS + inc_gpgx))
    if os.path.isfile(os.path.join(GPGX, "lk_spawn.c")):   # LK_MODWS v10 (tools/patch_modws.py): the Mod Workshop runs its helper programs (Linux / Windows)
        jobs.append((os.path.join(GPGX, "lk_spawn.c"), "gpgx_lk_spawn", O + ["-std=gnu17", "-w"]))
    if os.path.isfile(os.path.join(GPGX, "lk_worldmap.c")):   # LK_WMAP v1 (tools/patch_worldmap.py): the world map's drawing (Project Tuesday's isomap_draw.c)
        jobs.append((os.path.join(GPGX, "lk_worldmap.c"), "gpgx_lk_worldmap", O + ["-std=gnu17", "-w"]))
    jobs.append((os.path.join(GR, "src", "osd.c"), "gpgx_osd",
                 O + ["-std=gnu17", "-w"] + DEFS + inc_gpgx + ["-I" + os.path.join(GR, "include"), "-I" + os.path.join(GR, "src")] + sdl_c))
    for s in GR_SRC:
        jobs.append((os.path.join(GR, "src", s + ".c"), "gr_" + s,
                     O + ["-std=gnu17"] + DEFS + inc_gpgx + inc_common + sdl_c))
    recomp = sorted(glob.glob(os.path.join(ROOT, "src", "recomp", "*.c")))
    if not recomp and not a.no_game:
        sys.exit("src/recomp is empty (generate the code first)")
    if not a.no_game:
        for s in [os.path.join(ROOT, "src", "main.c")] + recomp:
            jobs.append((s, "game_" + os.path.basename(s)[:-2], O + inc_common[:0] + inc_gpgx + inc_common + sdl_c))

    objd = os.path.join(a.out, "obj")
    os.makedirs(objd, exist_ok=True)
    stamp = os.path.join(objd, ".flags")          # compiler / flags changed -> everything is rebuilt
    want = a.cc + "|" + a.extra + "|" + a.extra_gpgx
    if not os.path.exists(stamp) or open(stamp).read() != want:
        for f in glob.glob(os.path.join(objd, "*.o")):
            os.remove(f)
        open(stamp, "w").write(want)
    # newest header decides whether everything is rebuilt (headers are few, the generated sources are many)
    hdrs = glob.glob(os.path.join(GPGX, "**", "*.h"), recursive=True) + glob.glob(os.path.join(GR, "src", "*.h")) \
        + glob.glob(os.path.join(GR, "include", "**", "*.h"), recursive=True) + glob.glob(os.path.join(ROOT, "src", "*.h")) \
        + glob.glob(os.path.join(ROOT, "src", "recomp", "*.h"))
    newest_h = max(os.path.getmtime(h) for h in hdrs)

    todo = []
    objs = []
    for src, name, fl in jobs:
        obj = os.path.join(objd, name + ".o")
        objs.append(obj)
        if not os.path.exists(obj) or os.path.getmtime(obj) < max(os.path.getmtime(src), newest_h):
            todo.append((src, obj, fl))
    total, done, lock, errors = len(todo), [0], threading.Lock(), []
    print("zigbuild: %d of %d files to compile with: %s" % (total, len(jobs), a.cc), flush=True)

    # BUILD CACHE (2026-11-28, build speed plan A: the compile took 275 of the build's 712 s, mostly files that did not change since the last build):
    # key = compiler identity + flags + the PREPROCESSED source (-E -P: every header included, no line markers, so the build folder's path does not matter);
    # a hit copies the stored object.  Folder: LANDSTALKER_BUILD_CACHE/obj (firstrun.py: <build folder>/cache) or ~/.cache/project-friday-build/cache/obj;
    # LANDSTALKER_BUILD_CACHE=off = no cache.  Pruned to LANDSTALKER_BUILD_CACHE_MB (default 3000) after the build, oldest first.
    cdir = os.environ.get("LANDSTALKER_BUILD_CACHE") or os.path.join(os.path.expanduser("~"), ".cache", "project-friday-build", "cache")
    ocache = None if cdir == "off" else os.path.join(cdir, "obj")
    ccid = ""
    if ocache:
        try:
            ccid = subprocess.run(cc + ["--version"], capture_output=True, text=True).stdout
        except Exception:
            ocache = None
    hits = [0]

    def ckey(src, fl):
        import hashlib
        nfl = [f.replace(ROOT, "<ROOT>") for f in fl]   # the flags carry the build folder in their -I paths (a new folder per version in firstrun.py): not part of the key
        h = hashlib.sha256((a.cc + "\0" + ccid + "\0" + "\0".join(nfl)).encode())
        pr = subprocess.Popen(cc + fl + ["-E", "-P", src], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        for chunk in iter(lambda: pr.stdout.read(1 << 20), b""):
            h.update(chunk)
        return h.hexdigest() if pr.wait() == 0 else None

    def comp(j):
        src, obj, fl = j
        key = ckey(src, fl) if ocache else None
        cobj = os.path.join(ocache, key[:2], key + ".o") if key else None
        if cobj and os.path.isfile(cobj):
            try:
                shutil.copyfile(cobj, obj); os.utime(cobj)
                with lock:
                    done[0] += 1; hits[0] += 1
                    print("PROGRESS %d %d %s (cached)" % (done[0], total, os.path.basename(src)), flush=True)
                return
            except Exception:
                pass
        for attempt in range(4):   # zig's compile cache can fail (seen under Wine: CacheCheckFailed, no file locking): retry, the last time with a private cache
            env = None
            if attempt == 3 and "CacheCheckFailed" in (r.stderr or ""):
                import tempfile
                pc = tempfile.mkdtemp(prefix="zigcache-")
                env = dict(os.environ, ZIG_LOCAL_CACHE_DIR=pc, ZIG_GLOBAL_CACHE_DIR=pc)
            r = subprocess.run(cc + fl + ["-c", src, "-o", obj], capture_output=True, text=True, env=env)
            if env:
                shutil.rmtree(env["ZIG_LOCAL_CACHE_DIR"], ignore_errors=True)
            if r.returncode == 0:
                break
        if r.returncode == 0 and cobj:
            try:
                os.makedirs(os.path.dirname(cobj), exist_ok=True); tmp = cobj + ".%d.tmp" % threading.get_ident()
                shutil.copyfile(obj, tmp); os.replace(tmp, cobj)
            except Exception:
                pass
        with lock:
            done[0] += 1
            if r.returncode:
                errors.append((src, r.stderr))
            print("PROGRESS %d %d %s" % (done[0], total, os.path.basename(src)), flush=True)

    if todo and "zig" in a.cc:   # warm-up: one serial compile fills zig's global cache (libc headers, runtime) before the parallel ones start (CacheCheckFailed under Wine)
        import tempfile
        wd = tempfile.mkdtemp(prefix="zigwarm-")
        wsrc = os.path.join(wd, "w.c")
        open(wsrc, "w").write("#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n#include <setjmp.h>\n#include <math.h>\nint main(void) { return 0; }\n")
        subprocess.run(cc + O + ["-c", wsrc, "-o", os.path.join(wd, "w.o")], capture_output=True)
        shutil.rmtree(wd, ignore_errors=True)
    with ThreadPoolExecutor(a.jobs) as ex:
        list(ex.map(comp, todo))
    if errors:   # second chance: the failed files one by one (no parallel cache races)
        again = [j for j in todo if any(e[0] == j[0] for e in errors)]
        errors.clear()
        done[0] -= len(again)
        for j in again:
            comp(j)
    if ocache:
        print("zigbuild: %d of %d compiles taken from the build cache %s" % (hits[0], total, ocache), flush=True)
        try:   # prune, oldest (last use) first
            lim = int(os.environ.get("LANDSTALKER_BUILD_CACHE_MB", "3000")) << 20
            prune_files(glob.glob(os.path.join(glob.escape(ocache), "*", "*.o")), lim)
        except Exception:
            pass
    if errors:
        for s, e in errors[:3]:
            print("ERROR compiling %s:\n%s" % (s, e[-1500:]), file=sys.stderr)
        return 1
    if a.no_game:
        print("zigbuild: compiled %d files (genrecomp + Genesis Plus GX, no game)" % len(jobs), flush=True)
        if a.smoke:
            smoke = os.path.join(a.out, "smoke.exe" if "windows" in a.cc or os.name == "nt" else "smoke")
            r = subprocess.run(cc + ["-O1"] + inc_common + sdl_c + [os.path.join(ROOT, "tools", "smoke_main.c")] + objs + sdl_l + ["-lm", "-o", smoke])
            if r.returncode:
                return 1
            print("zigbuild: built", smoke, flush=True)
        return 0
    exe = os.path.join(a.out, "landstalker.exe" if "windows" in a.cc else "landstalker")
    print("zigbuild: linking", flush=True)
    mf = win_manifest(a)   # (zig 0.16 finds an .rc only in the working folder: the link runs in <out>/obj then, every path absolute)
    r = subprocess.run(cc + ["-O3"] + [os.path.abspath(o) for o in objs] + mf + sdl_l + ["-lm", "-o", os.path.abspath(exe)], cwd=os.path.join(a.out, "obj") if mf else None)
    if r.returncode:
        return 1
    print("zigbuild: built", exe, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(run())
