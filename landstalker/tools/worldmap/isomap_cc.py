"""The map's C tools (isomap_pix.c, isomap_render.c) built with the staged zig and run (moved here from isomap_layout.py, gone with
the automatic layout).

Android (TUESDAY_LIB_ONLY=1, LIB): an app may not run a program it made (W^X since Android 10), only load a library: a tool is built
as <name>.so and run by this file's --run-lib in its own Python process, so every run starts with fresh globals; set by
BuildActivity, so Android generates the map just like the PC.
"""
import os, subprocess, sys

LIB = os.environ.get("TUESDAY_LIB_ONLY") == "1"


def cc_cmd():
    """the C compiler as an argument list: env TUESDAY_CC (run_friday.py / BuildActivity: '"zig" cc -target ...'), else the zig of
    a release package (Friday's firstrun.py gives its compiler only to the final compile, not to the patch steps: the package's
    vendor/zig next to the bundled python/ that runs us), else the repo's
    staged zig, else zig on PATH"""
    import shlex, shutil
    cc = os.environ.get("TUESDAY_CC")
    if cc:
        return shlex.split(cc, posix=True)
    exe = "zig.exe" if os.name == "nt" else "zig"
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    for z in (os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(sys.executable))), "vendor", "zig", exe),
              os.path.join(root, "build", "friday", "vendor", "zig", exe),
              os.path.join(root, "vendor", "zig", exe),   # Project-Friday: the release package's zig (landstalker/vendor/zig)
              os.path.join(os.path.expanduser("~"), ".cache", "project-friday-build", "zig-0.16.0", exe)):   # Project-Friday: build.sh's pinned zig (tools/find_zig.py)
        if os.path.isfile(z):
            return [z, "cc"]
    if shutil.which("zig"):
        return ["zig", "cc"]
    raise SystemExit("isomap_cc: no C compiler (zig) found: set TUESDAY_CC")


def build_tool(name, out_dir):
    """src/map/<name>.c compiled into out_dir/<name>.exe (LIB: <name>.so) when a source is newer (isomap_render.c includes
    isomap_draw.c). -> the command that runs it (its arguments follow)."""
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, name + ".c")
    deps = [src] + ([os.path.join(here, "isomap_draw.c")] if name == "isomap_render" else [])
    exe = os.path.join(out_dir, name + (".so" if LIB else ".exe"))
    if not (os.path.exists(exe) and all(os.path.getmtime(exe) >= os.path.getmtime(d) for d in deps)):
        cmd = cc_cmd() + ["-O2", "-o", exe, src]
        if LIB:
            cmd += ["-shared", "-fPIC"] + os.environ.get("TUESDAY_LDFLAGS", "").split()
        print("isomap: building " + exe)
        subprocess.check_call(cmd)
    return [sys.executable, os.path.abspath(__file__), "--run-lib", exe] if LIB else [exe]


def run_lib(so, args):
    """--run-lib SO ARGS...: the library's main(argc, argv) in this process (LIB)"""
    import ctypes
    lib = ctypes.CDLL(so)
    av = (ctypes.c_char_p * (len(args) + 2))(*([so.encode()] + [a.encode() for a in args] + [None]))
    lib.main.argtypes = [ctypes.c_int, ctypes.POINTER(ctypes.c_char_p)]
    rc = lib.main(len(args) + 1, av)
    lib.fflush(None)   # (the C library's stdout buffer: piped, it is fully buffered)
    sys.stdout.flush()
    sys.exit(rc)


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] != "--run-lib":
        sys.exit("usage: isomap_cc.py --run-lib SO ARGS...")
    run_lib(sys.argv[2], sys.argv[3:])
