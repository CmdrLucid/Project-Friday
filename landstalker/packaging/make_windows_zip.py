#!/usr/bin/env python3
"""Builds the Windows release package Project-Friday-windows-x64.zip (cross-built on Linux, e.g. in GitHub Actions).
Like the AppImage it contains NOTHING from the game or generated from it: launcher exe, bundled Python (embeddable), patch tools,
pristine genrecomp / Genesis Plus GX sources, a C compiler (zig for Windows), the SDL2 MinGW development files + SDL2.dll, the capstone wheel
and the licence texts. The game is built on the user's PC from the user's own ROM (firstrun.py), the result is tied to that ROM.

  python3 packaging/make_windows_zip.py [--out DIR] [--installer]

Also builds Project-Friday-Setup.exe (packaging/installer_win.nsi, same files) when makensis (NSIS) is installed; --installer makes it required.

Needs network on the build machine (everything is downloaded once into ~/.cache/project-friday-build)."""
import argparse, glob, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, urllib.request, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from make_appimage import fetch, get_zig, copy, CACHE, ZIG_VERSION   # noqa: E402

PY_VERSION = "3.13.5"
PY_EMBED = "https://www.python.org/ftp/python/%s/python-%s-embed-amd64.zip" % (PY_VERSION, PY_VERSION)
SDL_VERSION = "2.32.10"
SDL_URL = "https://github.com/libsdl-org/SDL/releases/download/release-%s/SDL2-devel-%s-mingw.tar.gz" % (SDL_VERSION, SDL_VERSION)
CAPSTONE = "capstone==5.0.6"
NUMPY = "numpy==2.2.6"          # only with --remake
MINIZ_VERSION = "3.0.2"   # unzip code of the one-file exe (packaging/launcher_win.c PF_ONEFILE), MIT
MINIZ_URL = "https://github.com/richgel999/miniz/releases/download/%s/miniz-%s.zip" % (MINIZ_VERSION, MINIZ_VERSION)
MINIZ_SHA256 = "ada38db0b703a56d3dd6d57bf84a9c5d664921d870d8fea4db153979fb5332c5"
LIBRA_URL = "https://github.com/SnowflakePowered/librashader/releases/download/librashader-v0.6.2/librashader-x86_64-windows-0.6.1-optimized.zip"   # RetroArch slang shaders (MPL-2.0); ABI 2 / API 2 like the Linux build (2026-12-10)
LIBRA_SHA256 = "b6a294f4d454df78edafa6819f5e1688d2d3153d7f4a7e495d6a3afbb5bf5f16"
ONEFILE = "Project-Friday-windows-x64.exe"   # the one-file exe (user 2026-12-04: one exe for everything; GitHub #30 a portable version)


def get_zig_windows():
    idx = json.load(urllib.request.urlopen("https://ziglang.org/download/index.json"))
    t = idx[ZIG_VERSION]["x86_64-windows"]
    f = fetch(t["tarball"], os.path.join(CACHE, os.path.basename(t["tarball"])))
    if hashlib.sha256(open(f, "rb").read()).hexdigest() != t["shasum"]:
        os.remove(f)
        sys.exit("zig (windows) checksum mismatch")
    d = os.path.join(CACHE, "zig-windows-" + ZIG_VERSION)
    if not os.path.isdir(d):
        with zipfile.ZipFile(f) as z:
            z.extractall(CACHE)
        os.rename(os.path.join(CACHE, "zig-x86_64-windows-" + ZIG_VERSION), d)
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "dist"))
    ap.add_argument("--installer", action="store_true", help="fail when makensis is missing (release builds)")
    ap.add_argument("--remake", action="store_true", help="also numpy for the ROM tools of the 3D remake (remake/tools: dock_room, furnish, area motifs); off for the classic release (HANDOFF -523)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    if not (os.environ.get("CI") and os.path.isfile(os.path.join(ROOT, "vendor", "genrecomp", "CMakeLists.txt"))):
        subprocess.check_call([sys.executable, os.path.join(ROOT, "tools", "make_vendor.py")])
    zig_linux = get_zig()
    zig_win = get_zig_windows()
    pyzip = fetch(PY_EMBED, os.path.join(CACHE, os.path.basename(PY_EMBED)))
    sdl_tar = fetch(SDL_URL, os.path.join(CACHE, os.path.basename(SDL_URL)))
    mzip = fetch(MINIZ_URL, os.path.join(CACHE, os.path.basename(MINIZ_URL)))
    lzip = fetch(LIBRA_URL, os.path.join(CACHE, os.path.basename(LIBRA_URL)))
    if hashlib.sha256(open(lzip, "rb").read()).hexdigest() != LIBRA_SHA256: sys.exit("librashader download: wrong checksum")
    if hashlib.sha256(open(mzip, "rb").read()).hexdigest() != MINIZ_SHA256:
        sys.exit("miniz download has the wrong checksum: " + mzip)
    mzdir = os.path.join(CACHE, "miniz-" + MINIZ_VERSION)
    with zipfile.ZipFile(mzip) as z:
        z.extractall(mzdir)

    pkg = os.path.join(a.out, "Project-Friday")
    if os.path.isdir(pkg):
        shutil.rmtree(pkg)
    os.makedirs(pkg)

    # launcher + build inputs (no ROM, nothing generated)
    for f in ("firstrun.py", "build.sh", "recomp.json"):
        copy(os.path.join(ROOT, f), os.path.join(pkg, f))
    copy(os.path.join(HERE, "recomplauncher.json"), os.path.join(pkg, "recomplauncher.json"))   # GitHub #29: next to Project-Friday.exe
    copy(os.path.join(ROOT, "src", "main.c"), os.path.join(pkg, "src", "main.c"))
    copy(os.path.join(ROOT, "docs", "symbols.json"), os.path.join(pkg, "docs", "symbols.json"))
    copy(os.path.join(ROOT, "docs", "ENTITIES.md"), os.path.join(pkg, "docs", "ENTITIES.md"))   # read by tools/patch_shadow.py (entity names -> figure table); missing = the first start fails (found by the AppImage first-run test 2026-10-25)
    copy(os.path.join(ROOT, "docs", "ROOMS.md"), os.path.join(pkg, "docs", "ROOMS.md"))   # read by tools/roommap.py (room names -> map areas)
    for dp, dn, fn in sorted(os.walk(os.path.join(ROOT, "data"))):   # our own data read at build time (light proxy corrections + Blender shapes, tools/patch_lights.py)
        for f in sorted(fn):
            if f.endswith((".json", ".obj")):
                rel = os.path.relpath(os.path.join(dp, f), ROOT); copy(os.path.join(ROOT, rel), os.path.join(pkg, rel))
    for dp, dn, fn in sorted(os.walk(os.path.join(ROOT, "roomkit"))):   # the room editor's recipes (grounds, wall sets, elements): firstrun.py cuts the room kit catalogue from the player's ROM with tools/roomkit_cat.py
        for f in sorted(fn):
            if f.endswith(".json"):
                rel = os.path.relpath(os.path.join(dp, f), ROOT); copy(os.path.join(ROOT, rel), os.path.join(pkg, rel))
    for f in sorted(os.listdir(os.path.join(ROOT, "lang"))):   # translations (our own text, tools/langbuild.py builds them on the player's machine)
        if f.endswith(".json") or f in ("ko_glyphs.dat", "ko_glyphs7.dat", "ws_galmuri11.dat", "ja_glyphs7.dat", "OFL-Galmuri.txt", "OFL-NotoSansCJK.txt", "OFL-NotoSans.txt", "ws_aa1.dat", "ws_aa2.dat", "ws_aa3.dat", "ws_aa4.dat", "cyr_glyphs.dat", "cyr_glyphs7.dat", "CC0-PublicPixel.txt"):   # + LK_LGCYR v1 (Russian / Ukrainian: Galmuri 11 OFL + Public Pixel CC0)   # LK_LGKO v1: the Hangul font (Galmuri 11, OFL) for the Korean language
            copy(os.path.join(ROOT, "lang", f), os.path.join(pkg, "lang", f))
    for f in sorted(os.listdir(os.path.join(ROOT, "tools"))):
        p = os.path.join(ROOT, "tools", f)
        if os.path.isfile(p) and f.endswith((".py", ".c", ".h", ".json", ".sh", ".html")):
            copy(p, os.path.join(pkg, "tools", f))
    for sub in ("worldmap", "modws", "musicmod", "rashader", "achieve"):   # worldmap: the world map code + its hand data (tools/worldmap.py; from Project Tuesday by opojp, MIT); modws: the Mod Workshop page code + its words (patch_modws.py, modwsdata.py); musicmod: own songs (patch_musicmod.py) - modws / musicmod were missing = the build stopped (package test 2026-12-02)
        for f in sorted(os.listdir(os.path.join(ROOT, "tools", sub))):
            p = os.path.join(ROOT, "tools", sub, f)
            if os.path.isfile(p) and f.endswith((".py", ".c", ".h", ".json", ".txt")):
                copy(p, os.path.join(pkg, "tools", sub, f))
    shutil.copytree(os.path.join(ROOT, "vendor", "genrecomp"), os.path.join(pkg, "vendor", "genrecomp"))
    shutil.copytree(zig_win, os.path.join(pkg, "vendor", "zig"))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import zig_trim; zig_trim.trim(os.path.join(pkg, "vendor", "zig"), "windows")      # BSD / WASI / exotic CPUs out, Windows / Linux (Android) / macOS stay (user 2026-12-25)

    # SDL2 MinGW development files: headers, import / main libraries, SDL2.dll, licence
    with tarfile.open(sdl_tar) as t:
        t.extractall(os.path.join(CACHE, "sdl2-mingw-" + SDL_VERSION), filter="data")
    sdl_root = os.path.join(CACHE, "sdl2-mingw-" + SDL_VERSION, "SDL2-" + SDL_VERSION)
    mg = os.path.join(sdl_root, "x86_64-w64-mingw32")
    vs = os.path.join(pkg, "vendor", "sdl2")
    shutil.copytree(os.path.join(mg, "include"), os.path.join(vs, "include"))
    os.makedirs(os.path.join(vs, "lib"))
    os.makedirs(os.path.join(vs, "bin"))
    for f in ("libSDL2main.a", "libSDL2.dll.a"):
        shutil.copy2(os.path.join(mg, "lib", f), os.path.join(vs, "lib", f))
    shutil.copy2(os.path.join(mg, "bin", "SDL2.dll"), os.path.join(vs, "bin", "SDL2.dll"))
    os.makedirs(os.path.join(pkg, "vendor", "librashader"))   # RetroArch slang shaders: firstrun.py copies the dll next to the game
    with zipfile.ZipFile(lzip) as z: open(os.path.join(pkg, "vendor", "librashader", "librashader.dll"), "wb").write(z.read("librashader.dll"))

    # bundled Python (embeddable) + capstone: without python3xx._pth the script folder is on sys.path (the tools import their neighbours)
    py = os.path.join(pkg, "python")
    with zipfile.ZipFile(pyzip) as z:
        z.extractall(py)
    for f in glob.glob(os.path.join(py, "python*._pth")):
        os.remove(f)
    wheels = os.path.join(CACHE, "wheels-win")
    os.makedirs(wheels, exist_ok=True)
    if not glob.glob(os.path.join(wheels, "capstone-*.whl")):
        subprocess.check_call([sys.executable, "-m", "pip", "download", "--quiet", "--no-deps", "--platform", "win_amd64", "--python-version", "3.13",
                               "--only-binary=:all:", "-d", wheels, CAPSTONE])
    whl = glob.glob(os.path.join(wheels, "capstone-*.whl"))[0]
    sp = os.path.join(py, "Lib", "site-packages")
    os.makedirs(sp, exist_ok=True)
    with zipfile.ZipFile(whl) as z:
        z.extractall(sp)
    if a.remake:                           # numpy for the remake's ROM tools (user 2026-12-25: bundle it for Windows and Linux); its licence goes with it
        if not glob.glob(os.path.join(wheels, "numpy-*.whl")):
            subprocess.check_call([sys.executable, "-m", "pip", "download", "--quiet", "--no-deps", "--platform", "win_amd64", "--python-version", "3.13",
                                   "--only-binary=:all:", "-d", wheels, NUMPY])
        with zipfile.ZipFile(glob.glob(os.path.join(wheels, "numpy-*.whl"))[0]) as z:
            z.extractall(sp)
        import remake_part; remake_part.make(os.path.join(pkg, "remake"), "windows")

    # licences + notices
    lic = os.path.join(pkg, "licenses")
    os.makedirs(lic)
    gr = os.path.join(ROOT, "vendor", "genrecomp")
    copy(os.path.join(gr, "LICENSE"), os.path.join(lic, "genrecomp-LICENSE-MIT.txt"))
    copy(os.path.join(gr, "ext", "Genesis-Plus-GX", "LICENSE.txt"), os.path.join(lic, "Genesis-Plus-GX-LICENSE.txt"))
    copy(os.path.join(gr, "ext", "Genesis-Plus-GX", "core", "sound", "tremor", "COPYING"), os.path.join(lic, "Tremor-OGG-decoder-LICENSE-BSD.txt"))   # LK_MUSICMOD v3: own songs as OGG
    copy(os.path.join(gr, "ext", "Genesis-Plus-GX", "core", "sound", "minimp3", "LICENSE.txt"), os.path.join(lic, "minimp3-LICENSE-CC0.txt"))   # own songs as MP3
    copy(os.path.join(gr, "ext", "Genesis-Plus-GX", "core", "m68k", "m68k.h"), os.path.join(lic, "Musashi-header-with-licence.h.txt"))
    copy(os.path.join(zig_win, "LICENSE"), os.path.join(lic, "zig-LICENSE-MIT.txt"))
    copy(os.path.join(sdl_root, "LICENSE.txt"), os.path.join(lic, "SDL2-LICENSE-zlib.txt"))
    copy(os.path.join(ROOT, "tools", "rashader", "LICENSE-librashader-MPL-2.0.txt"), os.path.join(lic, "librashader-LICENSE-MPL-2.0.txt"))   # vendor/librashader (github.com/SnowflakePowered/librashader)
    copy(os.path.join(mzdir, "LICENSE"), os.path.join(lic, "miniz-LICENSE-MIT.txt"))   # the launcher's unzip code (one-file exe)
    for n in glob.glob(os.path.join(sp, "capstone-*.dist-info", "LICENSE*")):
        copy(n, os.path.join(lic, "capstone-LICENSE-BSD.txt"))
    if a.remake:                           # licences of what the remake brings along: Godot (MIT, with its parts), numpy (BSD, from its wheel)
        import zipfile as zf_
        with zf_.ZipFile(sorted(glob.glob(os.path.join(wheels, "numpy-*.whl")))[0]) as z:
            open(os.path.join(lic, "numpy-LICENSE-BSD.txt"), "wb").write(z.read(next(n for n in z.namelist() if n.endswith(".dist-info/LICENSE.txt"))))
        copy(os.path.join(HERE, "Godot-LICENSE-MIT.txt"), os.path.join(lic, "Godot-LICENSE-MIT.txt"))
    pylic = os.path.join(py, "LICENSE.txt")
    if os.path.isfile(pylic):
        copy(pylic, os.path.join(lic, "Python-LICENSE-PSF.txt"))
    copy(os.path.join(ROOT, "..", "README.md"), os.path.join(lic, "Project-Friday-README.md"))
    copy(os.path.join(ROOT, "..", "LICENSE"), os.path.join(lic, "Project-Friday-LICENSE-MIT.txt"))
    copy(os.path.join(ROOT, "tools", "worldmap", "LICENSE_ProjectTuesday.txt"), os.path.join(lic, "ProjectTuesday-map-LICENSE-MIT.txt"))   # the world map code (tools/worldmap/, by opojp)
    copy(os.path.join(ROOT, "lang", "OFL-Galmuri.txt"), os.path.join(lic, "Galmuri-font-LICENSE-OFL.txt"))   # the Hangul font of the Korean language (release 2.0 check)
    copy(os.path.join(ROOT, "lang", "CC0-PublicPixel.txt"), os.path.join(lic, "PublicPixel-font-LICENSE-CC0.txt"))   # LK_LGCYR v1: the 8x8 Cyrillic menu letters of Russian / Ukrainian
    copy(os.path.join(ROOT, "lang", "OFL-NotoSansCJK.txt"), os.path.join(lic, "NotoSansCJK-LICENSE-OFL.txt"))   # glyphs of the Korean / Japanese title subtitle (tools/titlefont.py)
    copy(os.path.join(ROOT, "lang", "OFL-NotoSans.txt"), os.path.join(lic, "NotoSans-LICENSE-OFL.txt"))   # the smooth font of the room editor (tools/wsfont_aa.py)
    notice = (
        "Project-Friday release package (Windows, 64 bit)\n\n"
        "This package contains NO ROM, NO game data and NO code generated from the game. On the first start the launcher\n"
        "builds the game on YOUR computer from YOUR OWN Landstalker ROM (a few minutes, once). The result is derived from that ROM:\n"
        "do not give it (or the ROM) to anyone else.\n\n"
        "Non-commercial use only: Genesis Plus GX and Musashi are free for non-commercial use only.\n"
        "Complete source of everything in this package: this folder (launcher, patches, tools, vendor\\genrecomp = genrecomp + Genesis Plus GX\n"
        "unmodified; our changes are the tools\\patch_*.py files, applied on your machine) and https://github.com/cmdrlucid/Project-Friday\n"
        "Bundled: Python (embeddable, PSF licence), zig (MIT, C compiler), SDL2 (zlib), capstone (BSD), miniz (MIT, in the launcher), librashader (MPL-2.0, RetroArch shaders).\n\n"
        "Start: double-click Project-Friday.exe. On the first start it asks where the built game (about 1 GB) should go: the standard folder\n"
        "C:\\Users\\<your name>\\AppData\\Local\\Project-Friday or a folder you choose (a sub folder Project-Friday-Build is made there; the choice is kept in\n"
        "build_folder.txt in this folder). Change it later with 'Change build folder.bat' (or Project-Friday.exe --choose-build-folder).\n"
        "Built game, settings and the remembered ROM path live in that folder (delete it to start fresh).\n")
    open(os.path.join(lic, "NOTICE.txt"), "w", newline="\r\n").write(notice)
    open(os.path.join(pkg, "README.txt"), "w", newline="\r\n").write(notice)
    open(os.path.join(pkg, "Change build folder.bat"), "w", newline="\r\n").write('@echo off\n"%~dp0Project-Friday.exe" --choose-build-folder\n')   # GitHub #26
    for need in ("genrecomp-LICENSE-MIT.txt", "Genesis-Plus-GX-LICENSE.txt", "Musashi-header-with-licence.h.txt", "zig-LICENSE-MIT.txt",
                 "SDL2-LICENSE-zlib.txt", "miniz-LICENSE-MIT.txt", "capstone-LICENSE-BSD.txt", "Project-Friday-LICENSE-MIT.txt", "Galmuri-font-LICENSE-OFL.txt", "NOTICE.txt"):
        if not os.path.isfile(os.path.join(lic, need)):
            sys.exit("licence file missing in the package: " + need)

    # launcher exe (cross-compiled with the Linux zig)
    zig = os.path.join(zig_linux, "zig")
    subprocess.check_call([zig, "cc", "-target", "x86_64-windows-gnu", "-municode", "-O2", "-DPF_ONEFILE", "-I", mzdir, "-o", os.path.join(pkg, "Project-Friday.exe"),
                           os.path.join(HERE, "launcher_win.c"), os.path.join(mzdir, "miniz.c")], env=dict(os.environ, ZIG_GLOBAL_CACHE_DIR=os.path.join(CACHE, "zigcache")))
    # (the same launcher in the zip / installer: without the appended trailer it starts python\ next to itself as before)

    pdb = os.path.join(pkg, "Project-Friday.pdb")      # debug symbols of the launcher: not needed
    if os.path.isfile(pdb):
        os.remove(pdb)

    # zip (folder Project-Friday/ inside)
    out = os.path.join(a.out, "Project-Friday-windows-x64.zip")
    if os.path.isfile(out):
        os.remove(out)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for r, _, fs in os.walk(pkg):
            for f in fs:
                full = os.path.join(r, f)
                z.write(full, os.path.join("Project-Friday", os.path.relpath(full, pkg)))
    print("built", out, "%.0f MB" % (os.path.getsize(out) / 1e6))

    # one-file exe = the launcher + this zip + trailer (uint64 zip size, 16 hex chars payload id, magic); the launcher unpacks it once per id
    one = os.path.join(a.out, ONEFILE)
    zb = open(out, "rb").read()
    pid = hashlib.sha256(zb).hexdigest()[:16].encode()
    with open(one, "wb") as f:
        f.write(open(os.path.join(pkg, "Project-Friday.exe"), "rb").read()); f.write(zb)
        f.write(len(zb).to_bytes(8, "little")); f.write(pid); f.write(b"PFONEFL1")
    print("built", one, "%.0f MB" % (os.path.getsize(one) / 1e6), "payload", pid.decode())

    # installer exe (user 2026-11-19: one exe instead of a zip; same files as the zip): NSIS makensis (apt-get install nsis)
    setup = os.path.join(a.out, "Project-Friday-Setup.exe")
    if os.path.isfile(setup):
        os.remove(setup)
    mk = shutil.which("makensis")
    if mk:
        ver = os.environ.get("GITHUB_REF_NAME", "dev")
        subprocess.check_call([mk, "-V2", "-DSRC=" + pkg, "-DOUTFILE=" + setup, "-DVERSION=" + ver, os.path.join(HERE, "installer_win.nsi")])
        print("built", setup, "%.0f MB" % (os.path.getsize(setup) / 1e6))
    elif a.installer:
        sys.exit("makensis not found (apt-get install nsis): no Project-Friday-Setup.exe")
    else:
        print("makensis not found: zip only (no Project-Friday-Setup.exe)")
    shutil.rmtree(pkg)


if __name__ == "__main__":
    main()
