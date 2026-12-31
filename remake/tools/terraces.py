#!/usr/bin/env python3
"""Mark outdoor terrace edges for the display mesh. Run after editing outdoor ground."""
import json
from pathlib import Path
import landscape as land
import world

OUT = Path(__file__).resolve().parents[1] / "godot/rooms/terraces.json"
SIDES = ((1, 0), (0, 1), (-1, 0), (0, -1))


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
    keep = set()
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
    steps = set()
    for (x, y), h in floor.items():
        for dx, dy in SIDES:
            q = x + dx, y + dy
            if floor.get(q) == h + 1:
                steps.update(((x, y), q))
    rim = {(x+i, y+j) for x, y in steps for i in (-1, 0, 1) for j in (-1, 0, 1)}
    return [[x, y, floor[x, y]*16] for x, y in sorted(steps)] + [
        [x, y, floor[x, y]*16, 1] for x, y in sorted((rim & floor.keys()) - steps)]


def write(path, rooms):
    path.write_text("{\n" + ",\n".join(f'"{n}":' + json.dumps(rows, separators=(",", ":"))
                                         for n, rows in rooms.items()) + "\n}\n")
    print(path.name, len(rooms), "rooms,", sum(map(len, rooms.values())), "cells")


if __name__ == "__main__":
    skip = land.PLANTED | land.CLEAR | land.DAM | land.TOWN | land.GARDEN | land.PIERS | land.SWAMP
    rooms = {n: rows for n in sorted(set(land.LANDS["insel"]["sea"]) - skip) if (rows := terraces(n))}
    write(OUT, rooms)
    jumps = {n: rows for n in sorted(set(land.LANDS["insel"]["sea"]) - land.PLANTED - land.GARDEN)
             if (rows := jump_steps(n))}
    write(OUT.with_name("jump_steps.json"), jumps)
