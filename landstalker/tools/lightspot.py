#!/usr/bin/env python3
"""lightspot.py OUTDIR ROOM:X.ss,Y.ss[,ZZZZ] [ROOM:X.ss,Y.ss ...] [--hours 9,15,22] [--off] [--crop U0,V0,U1,V1[,SCALE]]
QUICK LIGHT PICTURES (2026-12-04, user: 'schneller pruefen auf Lichtformen und Schatten'): Nigel is warped straight to each spot (room + X.sub, Y.sub [+ Z hex]
exactly as the coordinate overlay / a recording's .chk print them) and ONE GPU picture per spot and hour is saved (hidden window, the light the user sees):
OUTDIR/<room>_<spot>_h<hour>.png (960 x 600) and with --crop also an enlarged crop ..._crop.png (picture pixels of the 960 x 600 shot, default scale 3).
--off: also a picture with Lighting Off (..._off.png) for comparison.  No recording replay to the place: the replay prefix of rec_20261103_1803 (the same as
tools/lightedges.py, ~35 s real time) and then the warps (16 per run, 160 frames each).  Hours run in parallel (LIGHTSPOT_JOBS, default 3).
With LANDSTALKER_LIGHTDATA=<file> (tools/lightquick.sh writes it) the pictures show the light data of that file: a shape change without a build.
PARKED MODE (seconds per picture instead of minutes): 'lightspot.py OUTDIR ROOM:X.ss,Y.ss[,Z] --park [--hours ..] [--crop ..]' starts one hidden game per hour that
warps to the spot and STAYS there with LANDSTALKER_LIGHTDATA (default ~/Project-Friday-Test/lktest/lightquick/light.bin) and LANDSTALKER_LIGHTDATA_SHOT=60:
after every change of the light data file each game writes a picture 60 frames later.  'lightspot.py OUTDIR --grab' (tools/lightquick.sh does it when
LIGHTSPOT_PARK=OUTDIR is set) waits for those pictures -> OUTDIR/now_h<hour>.png (+ _crop.png); 'lightspot.py OUTDIR --stop' ends the games.
Other LANDSTALKER_* variables of the caller are passed on (test aids).  LIGHTSPOT_BIN = another binary.  Local test aid: the pictures are ROM-derived (never commit)."""
import os, subprocess, sys, struct, zlib

REC = os.path.expanduser("~/Project-Friday-Test/aufnahmen/rec_20261103_1803"); T = "20261103_1803"
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ROM = "/home/deck/Documents/NonSteamGames/landstalker/landstalker.md"

def png_read(p):
    d = open(p, "rb").read(); i = 8; idat = b""
    while i < len(d):
        n, = struct.unpack(">I", d[i:i + 4]); t = d[i + 4:i + 8]; c = d[i + 8:i + 8 + n]; i += 12 + n
        if t == b"IHDR": w, h, bd, ct = struct.unpack(">IIBB", c[:10])
        elif t == b"IDAT": idat += c
    ch = {2: 3, 6: 4}[ct]; raw = zlib.decompress(idat); s = w * ch; out = bytearray(); prev = bytearray(s); p = 0
    for y in range(h):
        f = raw[p]; line = bytearray(raw[p + 1:p + 1 + s]); p += 1 + s
        for x in range(s):
            a = line[x - ch] if x >= ch else 0; b = prev[x]; c = prev[x - ch] if x >= ch else 0
            if f == 1: line[x] = (line[x] + a) & 255
            elif f == 2: line[x] = (line[x] + b) & 255
            elif f == 3: line[x] = (line[x] + (a + b) // 2) & 255
            elif f == 4:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c); pr = a if pa <= pb and pa <= pc else (b if pb <= pc else c); line[x] = (line[x] + pr) & 255
        out += line; prev = line
    return w, h, ch, out

def png_write(p, w, h, rgb):
    raw = b"".join(b"\0" + bytes(rgb[3 * w * y:3 * w * (y + 1)]) for y in range(h))
    ck = lambda t, c: struct.pack(">I", len(c)) + t + c + struct.pack(">I", zlib.crc32(t + c) & 0xffffffff)
    open(p, "wb").write(b"\x89PNG\r\n\x1a\n" + ck(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + ck(b"IDAT", zlib.compress(raw, 6)) + ck(b"IEND", b""))

def crop(src, dst, box):
    u0, v0, u1, v1 = box[:4]; k = box[4] if len(box) > 4 else 3
    w, h, ch, px = png_read(src); out = bytearray()
    for y in range(v0, v1):
        row = bytearray()
        for x in range(u0, u1):
            q = (min(max(y, 0), h - 1) * w + min(max(x, 0), w - 1)) * ch; row += px[q:q + 3] * k
        out += row * k
    png_write(dst, (u1 - u0) * k, (v1 - v0) * k, out)

DATA = os.path.expanduser("~/Project-Friday-Test/lktest/lightquick/light.bin")

def grab(out, timeout):
    import glob, json, time
    cfg = json.load(open(os.path.join(out, "park.json"))); data = os.environ.get("LANDSTALKER_LIGHTDATA") or cfg["data"]; t0 = os.path.getmtime(data); end = time.time() + timeout; n = 0
    for hr, d in cfg["runs"]:
        while True:
            new = [f for f in glob.glob(os.path.join(d, "present_*_gpu.png")) if os.path.getmtime(f) > t0]
            if new or time.time() > end: break
            time.sleep(0.5)
        if not new: print("lightspot: no new picture for hour %d (game still running? see %s/out.log)" % (hr, d)); continue
        time.sleep(0.3); dst = os.path.join(out, "now_h%d.png" % hr); os.replace(max(new, key=os.path.getmtime), dst); n += 1
        if cfg.get("crop"): crop(dst, dst[:-4] + "_crop.png", cfg["crop"])
    print("lightspot: %d new pictures: %s/now_h*.png" % (n, out))

def main():
    a = sys.argv[1:]
    if len(a) >= 2 and a[1] == "--grab": return grab(os.path.abspath(a[0]), float(a[a.index("--timeout") + 1]) if "--timeout" in a else 90.0)
    if len(a) >= 2 and a[1] == "--stop":
        for l in open(os.path.join(os.path.abspath(a[0]), "pids")):
            try: os.kill(int(l), 15)
            except (OSError, ValueError): pass
        print("lightspot: parked games stopped"); return
    if len(a) < 2: sys.exit(__doc__)
    out = os.path.abspath(a[0]); spots = [s for s in a[1:] if ":" in s and not s.startswith("--")]
    hours = [int(v) for v in a[a.index("--hours") + 1].split(",")] if "--hours" in a else [15]
    box = [int(v) for v in a[a.index("--crop") + 1].split(",")] if "--crop" in a else None
    lights = (1, 0) if "--off" in a else (1,)
    park = "--park" in a
    assert spots and len(spots) <= (1 if park else 16), "1..16 spots (--park: 1)"
    if park:
        os.environ.setdefault("LANDSTALKER_LIGHTDATA", DATA); os.environ["LANDSTALKER_LIGHTDATA_SHOT"] = "60"; lights = (1,)
    qs = next((l.split("=", 1)[1].strip() for l in open(REC + ".cfg") if "QSPLAY" in l), "")
    warps, ats, shots, names, fr = [], [], [], [], 2100
    for i, s in enumerate(spots):
        room, pos = s.split(":"); p = pos.split(",")
        warps.append("%d:%s,%s%s" % (int(room), p[0], p[1], "," + p[2] if len(p) > 2 else "")); ats.append(str(fr)); shots.append(fr + 100); names.append("%d_%d" % (int(room), i)); fr += 160
    os.makedirs(out, exist_ok=True); procs = []; jobs = int(os.environ.get("LIGHTSPOT_JOBS", "3"))
    print("lightspot: %d spots x %d hours x %d -> %s%s" % (len(spots), len(hours), len(lights), out, "  (light data %s)" % os.environ["LANDSTALKER_LIGHTDATA"] if os.environ.get("LANDSTALKER_LIGHTDATA") else ""), flush=True)
    runs = []
    for hr in hours:
        for light in lights:
            d = os.path.join(out, "run_h%d_%d" % (hr, light)); os.makedirs(os.path.join(d, "home"), exist_ok=True)
            subprocess.run("cp ~/Project-Friday-Test/aufnahmen/opts_%s/.landstalker_* %s/home/ 2>/dev/null; echo %d > %s/home/.landstalker_lighting; echo '0 0 19 1' > %s/home/.landstalker_display; cp ~/Project-Friday-Test/aufnahmen/save_%s.srm %s/s.srm" % (T, d, light, d, d, T, d), shell=True)
            with open(REC + ".txt") as f, open(os.path.join(d, "in.txt"), "w") as o:
                for l in f:
                    if int(l.split()[0]) < 2040: o.write(l)
                o.write("2040 0000\n")
            env = dict(PATH=os.environ["PATH"], HOME=os.path.join(d, "home"), LANDSTALKER_WIDE="19", LANDSTALKER_TALL="1", LANDSTALKER_NATIVEPACE="1",
                       LANDSTALKER_QSPLAY=qs, GENRECOMP_INPUTSCRIPT=os.path.join(d, "in.txt"), LANDSTALKER_SAVE=os.path.join(d, "s.srm"),
                       LANDSTALKER_WARP=";".join(warps), LANDSTALKER_WARP_AT=",".join(ats), LANDSTALKER_SHOT_DIR=d, LANDSTALKER_DAYTIME=str(hr),
                       LANDSTALKER_PRESENT_SHOT=",".join(map(str, shots)), LANDSTALKER_HIDDEN="1", LANDSTALKER_NOFOCUSPAUSE="1", SDL_AUDIODRIVER="dummy")
            env.update({k: os.environ[k] for k in ("DISPLAY", "WAYLAND_DISPLAY", "XDG_RUNTIME_DIR") if k in os.environ})
            env.update({k: v for k, v in os.environ.items() if k.startswith("LANDSTALKER_") and k not in env})
            while len([p for p in procs if p.poll() is None]) >= jobs: [p for p in procs if p.poll() is None][0].wait()
            procs.append(subprocess.Popen([os.environ.get("LIGHTSPOT_BIN") or os.path.join(HERE, "build", "landstalker"), "--frames", str(100000000 if park else fr + 20), ROM], env=env,
                                          stdout=open(os.path.join(d, "out.log"), "w"), stderr=subprocess.STDOUT, cwd=HERE, start_new_session=park))
            runs.append((hr, light, d))
    if park:
        import json, time
        open(os.path.join(out, "pids"), "w").write("".join("%d\n" % p.pid for p in procs))
        json.dump({"runs": [(hr, d) for hr, _, d in runs], "crop": box, "data": os.environ["LANDSTALKER_LIGHTDATA"]}, open(os.path.join(out, "park.json"), "w"))
        print("lightspot: %d games parked at %s (first pictures after ~%d s); now change shapes with LIGHTSPOT_PARK=%s tools/lightquick.sh ...; end: lightspot.py %s --stop" % (len(procs), spots[0], 2 * (fr + 20) // 60, out, out))
        return
    for p in procs: p.wait()
    n = 0
    for hr, light, d in runs:
        for nm, f in zip(names, shots):
            src = os.path.join(d, "present_%06d_gpu.png" % f)
            if not os.path.isfile(src): print("lightspot: missing %s (see %s/out.log)" % (src, d)); continue
            dst = os.path.join(out, "%s_h%d%s.png" % (nm, hr, "" if light else "_off")); os.replace(src, dst); n += 1
            if box: crop(dst, dst[:-4] + "_crop.png", box)
    print("lightspot: %d pictures in %s" % (n, out))

if __name__ == "__main__":
    main()
