#!/usr/bin/env python3
"""Trailer 3 footage finder (2026-12-06, user: 'too many repeated scenes, too often Nigel walks into a wall or a person; use more of the recordings').
Reads the checkpoints of the user's recordings (~/Project-Friday-Test/aufnahmen/rec_*.chk: frame room X Y ... every 120 frames) and lists stretches where
Nigel stays in ONE room and MOVES at every checkpoint (no wall / no dialogue standstill), at least MINLEN frames, one best stretch per room.

  harvest.py [--since 20261117] [--minlen 360] [--maxframe 50000]      -> candidate list (rec, room, frames, distance)
Output is only a list; scenes for shoot.py come from it (scenes.py 'h_<room>'). Recipe only, no ROM data.
"""
import os, sys, glob

REC = os.path.expanduser("~/Project-Friday-Test/aufnahmen")
SKIP = {0, 700, 736}   # boot / save rooms the recordings start in


def hx(v):
    """checkpoint coordinates are hex cell.subcell ('14.EE')"""
    a, _, b = v.partition('.')
    return int(a, 16) + int(b or '0', 16) / 256.0


def arg(n, d):
    return type(d)(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d


def stretches(path, minlen, maxframe):
    rows = []
    for ln in open(path):
        p = ln.split()
        try:
            rows.append((int(p[0]), int(p[1], 10) if p[1].isdigit() else -1, hx(p[2]), hx(p[3])))
        except (ValueError, IndexError):
            pass
    out, i = [], 0
    while i < len(rows) - 1:
        j = i
        while j + 1 < len(rows) and rows[j + 1][1] == rows[i][1] and rows[j + 1][0] <= maxframe:
            a, b = rows[j], rows[j + 1]
            if abs(a[2] - b[2]) + abs(a[3] - b[3]) < 1.0:   # stood still (or pushed a wall) for 2 s
                break
            j += 1
        if rows[i][1] not in SKIP and rows[i][1] >= 0 and rows[j][0] - rows[i][0] >= minlen:
            d = sum(abs(rows[k][2] - rows[k + 1][2]) + abs(rows[k][3] - rows[k + 1][3]) for k in range(i, j))
            out.append((rows[i][1], rows[i][0], rows[j][0], d))
        i = j + 1
    return out


def main():
    since, minlen, maxframe = arg("--since", "20261117"), arg("--minlen", 360), arg("--maxframe", 50000)
    best = {}
    for f in sorted(glob.glob(os.path.join(REC, "rec_*.chk"))):
        rec = os.path.basename(f)[4:-4]
        if rec < since:
            continue
        for room, f0, f1, d in stretches(f, minlen, maxframe):
            score = d + (f1 - f0) / 120.0
            if room not in best or score > best[room][0]:
                best[room] = (score, rec, f0, f1, d)
    for room in sorted(best):
        s, rec, f0, f1, d = best[room]
        print(f"{room:4d}  rec_{rec}  frames {f0:6d}..{f1:6d}  ({(f1 - f0) / 60:4.1f} s, {d:5.1f} cells)")
    print(f"-- {len(best)} rooms", file=sys.stderr)


if __name__ == "__main__":
    main()
