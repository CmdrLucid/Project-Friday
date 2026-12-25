#!/usr/bin/env python3
"""zig_trim.py ZIGDIR linux|windows [--dry]  -- makes the bundled zig of a release package smaller (user 2026-12-25: 'beim Compiler sparen,
aber Dinge fuer Android und Mac drin lassen, vielleicht machen wir da mal einen Release').
The package only ever compiles the game for the player's own system (firstrun.py: native Linux / x86_64-windows-gnu), so the headers and libc
sources of other systems are dead weight.  KEPT always: Linux (x86, x86_64, arm, aarch64: also what Android needs; glibc and musl), macOS (darwin),
compiler_rt, libcxx, std, the zig binary.  DROPPED always: FreeBSD, NetBSD, OpenBSD, WebAssembly / WASI and CPUs no release will ever target
(MIPS, SPARC, PowerPC, s390x, m68k, Hexagon, RISC-V, LoongArch, CSKY, ARC, Xtensa).  Windows headers / mingw: dropped from the LINUX package only."""
import os, re, shutil, sys

GONE_OS = ("freebsd", "netbsd", "openbsd", "wasi", "wasm")
GONE_CPU = ("mips", "sparc", "powerpc", "s390x", "m68k", "hexagon", "riscv", "loongarch", "csky", "arc-", "xtensa")

def gone(name, pkg):
    n = name.lower()
    if any(o in n for o in GONE_OS): return True
    if any(n.startswith(c) for c in GONE_CPU): return True
    if pkg == "linux" and ("windows" in n or n == "mingw"): return True
    return False

def size(p):
    if os.path.isfile(p): return os.path.getsize(p)
    return sum(os.path.getsize(os.path.join(a, f)) for a, _, fs in os.walk(p) for f in fs if not os.path.islink(os.path.join(a, f)))

def trim(z, pkg, dry=False):
    if pkg not in ("linux", "windows"): sys.exit("zig_trim: package must be linux or windows")
    freed = 0; dropped = []
    for sub in ("lib/libc/include", "lib/libc"):
        base = os.path.join(z, sub)
        if not os.path.isdir(base): continue
        for name in sorted(os.listdir(base)):
            p = os.path.join(base, name)
            if not os.path.isdir(p) or name == "include" or not gone(name, pkg): continue
            freed += size(p); dropped.append(sub + "/" + name)
            if not dry: shutil.rmtree(p)
    print("zig_trim %s: %d folders, %.0f MB%s" % (pkg, len(dropped), freed / 1e6, " (dry run)" if dry else ""))
    return dropped

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2: sys.exit(__doc__)
    for d in trim(a[0], a[1], "--dry" in a): print("  -", d) if "--dry" in a else None
