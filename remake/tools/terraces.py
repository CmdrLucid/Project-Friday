#!/usr/bin/env python3
"""Mark outdoor terrace edges for the display mesh. Run after editing outdoor ground."""
import json
from pathlib import Path
import landscape as land
import world

OUT = Path(__file__).resolve().parents[1] / "godot/rooms/terraces.json"
SIDES = ((1, 0), (0, 1), (-1, 0), (0, -1))


def maze_reserve(n, room):
    """Leave openings, their approaches and special models on the existing ground."""
    if n not in land.PLANTED:
        return set()
    centres = [(x, y) for name, x, y, *_ in room["items"]
               if any(k in name for k in ("Cave", "Mouth", "Tunnel", "Shaft", "Well"))]
    centres += [e["at"][:2] for e in room["exits"] if e["to"] not in land.LANDS["insel"]["sea"]]
    return {(int(x//16)+i, int(y//16)+j) for x, y in centres
            for i in range(-3, 4) for j in range(-3, 4)}


def terraces(n):
    room = world.load(n)
    if room.get("paved"):
        return []
    cells = land.cells_of(n, room)
    ground = {(x, y): (k, h) for x, y, k, h in room["ground"]}
    # Only the authored terrain beside places he can stand. Ignore the generated
    # belt, room connectors, water, sand, crossings and floors carried by props.
    solid = {p: h for p, (k, h) in ground.items()
             if p in cells and k in ("g", "d", "r") and (cells[p][1] or cells[p][0] == h)}
    keep = maze_reserve(n, room)
    for file, x, y, *_ in room["items"]:
        if file.endswith(("Pine.glb", "Shrub.glb")):
            keep.add((int(x//16), int(y//16)))
            continue
        radius = 3 if any(s in file for s in ("Cave", "Mouth", "Gate", "Bridge", "House", "Stone_Face")) else 1
        for i in range(-radius, radius+1):
            for j in range(-radius, radius+1):
                keep.add((int(x//16)+i, int(y//16)+j))
    for (x, y), (kind, _) in ground.items():
        if kind in ("s", "w", "k"):
            keep.update((x+i, y+j) for i in (-1, 0, 1) for j in (-1, 0, 1))
    edges = set()
    for (x, y), h in solid.items():
        p = x, y
        if cells[p][1]:
            continue
        for dx, dy in SIDES:
            q = x+dx, y+dy
            if q not in solid:
                continue
            if abs(h - solid[q]) < 1:
                continue
            if ground[p][0] == ground[q][0] == "d" and abs(h - solid[q]) == 1:
                # The jump pass owns both the height and the visible tread here.
                keep.update((x+i, y+j) for i in (-1, 0, 1) for j in (-1, 0, 1))
            else:
                edges.update((p, q))
    return [[x, y, solid[x, y]*16] for x, y in sorted(edges - keep)]


def jump_steps(n):
    """One full rise between two open cells of actual ground, including grass
    stairs. The island builder also smooths one cell beyond each dirt ramp."""
    room = world.load(n)
    cells = world.cells(n)
    floor = {(x, y): h for x, y, kind, h in room["ground"]
             if kind in ("d", "g", "r") and cells.get((x, y)) == (h, 0)}
    for cell in maze_reserve(n, room):
        floor.pop(cell, None)
    steps = set()
    for (x, y), h in floor.items():
        for dx, dy in SIDES:
            q = x + dx, y + dy
            if floor.get(q) == h + 1:
                steps.update(((x, y), q))
    rim = {(x+i, y+j) for x, y in steps for i in (-1, 0, 1) for j in (-1, 0, 1)}
    jumps = [[x, y, floor[x, y]*16] for x, y in sorted(steps)] + [
        [x, y, floor[x, y]*16, 1] for x, y in sorted((rim & floor.keys()) - steps)]
    # Continue flat path tops beyond the ramp. Stopping at the last soft
    # cell left a square lip above the next hard cell in Ryuma (22,41).
    dirt = {(x, y) for x, y, kind, _ in room["ground"] if kind == "d"} & floor.keys()
    approach = {(x, y) for x, y in steps & dirt
                if any((x+i, y+j) in dirt and abs(floor[x+i, y+j] - floor[x, y]) == 1
                       for i, j in SIDES)}
    for _ in range(3):
        approach |= {(x+dx, y+dy) for x, y in approach for dx, dy in SIDES
                     if (x+dx, y+dy) in dirt and floor[x+dx, y+dy] == floor[x, y]}
    props = {(int(x//16), int(y//16)) for _, x, y, *_ in room["items"]}
    return jumps, [[x, y, floor[x, y]*16, 1] for x, y in sorted(approach - steps - props)]


def maze_paths(n):
    """Match dirt and the adjoining strip of grass on the same level."""
    room = world.load(n)
    cells = world.cells(n)
    keep = maze_reserve(n, room)
    keep.update((int(x//16), int(y//16)) for _, x, y, *_ in room["items"])
    ground = {(x, y): (k, h) for x, y, k, h in room["ground"]
              if (x, y) not in keep and cells.get((x, y)) == (h, 0)}
    return [[x, y, int(k == "d")] for (x, y), (k, h) in sorted(ground.items())
            if k == "d" or (k == "g" and any(ground.get((x+i, y+j)) == ("d", h)
                                              for i, j in SIDES))]


def maze_firs(n):
    """Runs of authored, blocked pine cells. Never fill gaps from this list."""
    room = world.load(n)
    cells = world.cells(n)
    keep = maze_reserve(n, room)
    trees = {(int(x//16), int(y//16)) for name, x, y, *_ in room["items"]
             if name.endswith("/Pine.glb")}
    runs = []
    for y, x in sorted((y, x) for x, y in trees - keep if cells.get((x, y), (0, 0))[1]):
        if runs and runs[-1][0] == y and runs[-1][2] == x - 1:
            runs[-1][2] = x
        else:
            runs.append([y, x, x])
    return runs


def write(path, rooms):
    path.write_text("{\n" + ",\n".join(f'"{n}":' + json.dumps(rows, separators=(",", ":"))
                                         for n, rows in rooms.items()) + "\n}\n")
    print(path.name, len(rooms), "rooms,", sum(map(len, rooms.values())), "cells")


if __name__ == "__main__":
    skip = (land.CLEAR | land.DAM | land.TOWN | land.GARDEN | land.PIERS | land.SWAMP) - land.PLANTED
    rooms = {n: rows for n in sorted(set(land.LANDS["insel"]["sea"]) - skip) if (rows := terraces(n))}
    jumps = {}
    for n in sorted(set(land.LANDS["insel"]["sea"]) - land.GARDEN):
        rows, approach = jump_steps(n)
        if rows:
            jumps[n] = rows
        if approach:
            existing = {(x, y) for x, y, _ in rooms.get(n, [])}
            rooms.setdefault(n, []).extend(row for row in approach if tuple(row[:2]) not in existing)
    write(OUT, dict(sorted(rooms.items())))
    write(OUT.with_name("jump_steps.json"), jumps)
    write(OUT.with_name("maze_paths.json"), {n: rows for n in sorted(land.PLANTED) if (rows := maze_paths(n))})
    write(OUT.with_name("maze_firs.json"), {n: maze_firs(n) for n in sorted(land.PLANTED)})
