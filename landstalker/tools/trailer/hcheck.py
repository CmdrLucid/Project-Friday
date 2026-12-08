#!/usr/bin/env python3
"""Check harvested parts (shoot.py harvest) for what the user dislikes: Nigel pushing a wall / a person (direction held, position unchanged) and the
wrong room (a desynced replay). Reads the replay's own checkpoints (work/h_<rec>/check.chk, every 4 frames) and its input (input.txt).
  hcheck.py [REC ..]   -> one line per part: room ok?, % of the part with a held direction but no movement, longest such run (frames)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scenes import HARVEST, HARVEST2, HLEN  # noqa
HARVEST = dict(HARVEST, **{k: HARVEST.get(k, []) + v for k, v in HARVEST2.items()})

OUT = os.environ.get("TRAILER_OUT", os.path.expanduser("~/.landstalker_trailer/v3"))


def hx(v):
    """checkpoint coordinates are hex cell.subcell ('14.EE')"""
    a, _, b = v.partition('.')
    return int(a, 16) + int(b or '0', 16) / 256.0


def main():
    for rec in (sys.argv[1:] or list(HARVEST)):
        d = os.path.join(OUT, "work", "h_" + rec)
        if not os.path.exists(os.path.join(d, "check.chk")):
            continue
        pos = {}
        for ln in open(os.path.join(d, "check.chk")):
            p = ln.split()
            pos[int(p[0])] = (p[1], hx(p[2]), hx(p[3]))
        keys, cur = {}, 0
        ev = sorted((int(a), int(b, 16)) for a, b in (l.split() for l in open(os.path.join(d, "input.txt")) if len(l.split()) == 2))
        k = 0
        for f in range(0, max(pos) + 1):
            while k < len(ev) and ev[k][0] <= f:
                cur = ev[k][1]; k += 1
            keys[f] = cur
        for room, f0 in sorted(HARVEST[rec], key=lambda p: p[1]):
            fs = [f for f in range(f0, f0 + HLEN, 4) if f in pos and f + 4 in pos]
            rooms = {pos[f][0] for f in fs}
            push, run, worst = 0, 0, 0
            for f in fs:
                still = abs(pos[f][1] - pos[f + 4][1]) + abs(pos[f][2] - pos[f + 4][2]) < 0.01
                if still and keys[f] & 0xF:
                    push += 4; run += 4; worst = max(worst, run)
                else:
                    run = 0
            ok = rooms == {str(room)}
            win, bw = 180, (None, 1e9)   # the best 3 s window of the part (fewest frames of pushing, then most distance) = where the trailer cuts in
            for off in range(0, HLEN - win + 1, 12):
                ws = [f for f in fs if f0 + off <= f < f0 + off + win]
                pu = sum(4 for f in ws if keys[f] & 0xF and abs(pos[f][1] - pos[f + 4][1]) + abs(pos[f][2] - pos[f + 4][2]) < 0.01)
                dist = sum(abs(pos[f][1] - pos[f + 4][1]) + abs(pos[f][2] - pos[f + 4][2]) for f in ws)
                if pu - dist < bw[1]:
                    bw = (off, pu - dist, pu, dist)
            print(f"h_{room:<4d} rec_{rec}  room {'ok ' if ok else 'BAD ' + ','.join(sorted(rooms))}  push {100 * push // HLEN:3d} %  longest {worst:4d} frames  best3s @{bw[0]:3d} (push {bw[2]:3d} fr, {bw[3]:4.1f} cells)")


if __name__ == "__main__":
    main()
