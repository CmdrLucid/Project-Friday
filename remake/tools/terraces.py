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
    # Heights the user has laid in the Build Mode ("block" in the room file) stand
    # as blocks, by the water and beside things too: one raised cell was a cone.
    laid = set()
    for p in map(tuple, room.get("block", [])):
        for dx, dy in SIDES:
            q = p[0]+dx, p[1]+dy
            if p in solid and q in solid and abs(solid[p] - solid[q]) >= 1:
                laid.update((p, q))
    return [[x, y, solid[x, y]*16] for x, y in sorted((edges - keep) | laid)]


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


def edges(n):
    """Every cell he can stand on where the ground beside it is higher or lower:
    steps, tops of cliffs, banks of water. Fourth value 1 = banks that carry a
    bridge and the floor of a pit, there the drawing is made flat in any case."""
    room = world.load(n)
    cells = world.cells(n)
    ground = {(x, y): (k, h) for x, y, k, h in room["ground"]}
    floor = {p: h for p, (k, h) in ground.items() if k in ("d", "g", "r") and cells.get(p) == (h, 0)}
    pit = {p: cells[p][0] for p, (k, h) in ground.items()
           if k != "w" and p in cells and not cells[p][1] and h - cells[p][0] > 1.5}
    for cell in maze_reserve(n, room):
        floor.pop(cell, None)
    sand = {p for p, (k, _) in ground.items() if k == "s"}
    bridge = {p for p, (k, _) in ground.items() if k == "w" and p in cells and not cells[p][1]}
    loose = ("Pine.glb", "Shrub.glb", "Signpost.glb", "Platform_Drip.glb", "Stone_Step.glb", "Stone_Step_Edge.glb",
             "Pit_Rim.glb", "Log_Bridge.glb", "Log_Bridge_Short.glb")
    under = {(int(x//16), int(y//16)) for name, x, y, *_ in room["items"] if not name.endswith(loose)}
    stone = {(x + i, y + j) for name, px, py, _, yaw, *_ in room["items"] if "/Stone_Step" in name
             for x, y in [(int(px//16), int(py//16))]
             for i, j in (((0, 0), (0, -1)) if yaw % 180 else ((0, 0), (-1, 0)))}      # no earth over the steps of stone
    free = {(int(px//16), int(py//16)) for name, px, py, *_ in room["items"] if name.endswith("Stone_Step_Edge.glb")}
    rows = []
    for (x, y), h in sorted(floor.items()):
        beside = [(x+i, y+j) for i, j in SIDES]
        corner = [(x+i, y+j) for i in (-1, 1) for j in (-1, 1)]
        if (x, y) in under or any(q in sand for q in beside + corner):
            continue
        if (x, y) in stone or any(q in bridge for q in beside) or any(q in pit for q in beside + corner):
            # fifth value: the free east side of a step of stone, there the earth inside keeps back by so much
            rows.append([x, y, h*16, 1] + [16] * ((x, y) in free))
        elif any(q in ground and (ground[q][0] == "w" or abs(ground[q][1] - h) >= 1) for q in beside + corner):
            rows.append([x, y, h*16])
    return rows + [[x, y, h*16, 1] for (x, y), h in sorted(pit.items()) if (x, y) not in under]


def maze_paths(n):
    """Match dirt and the adjoining strip of grass on the same level."""
    room = world.load(n)
    cells = world.cells(n)
    keep = maze_reserve(n, room)
    keep.update((int(x//16), int(y//16)) for _, x, y, *_ in room["items"])
    ground = {(x, y): (k, h) for x, y, k, h in room["ground"]
              if (x, y) not in keep and cells.get((x, y)) == (h, 0)}
    # At a few turns the riser hid part of the landing in the overhead
    # view. Carry the tread to the lip. The high corner above the gnome
    # in 567 is grass, with dirt on the approaches.
    corrected = {(x, y): kind for x, y, kind in MAZE_TREADS.get(n, ())}
    for (x, y), kind in corrected.items():
        if (x, y) in ground:
            ground[x, y] = (kind, ground[x, y][1])
    return [[x, y, int(k == "d")] for (x, y), (k, h) in sorted(ground.items())
            if k == "d" or (x, y) in corrected or (k == "g" and any(ground.get((x+i, y+j)) == ("d", h)
                                              for i, j in SIDES))]


MAZE_TREADS = {
    563: [(27, y, "d") for y in range(8, 12)] + [(26, 27, "d"), (27, 27, "d")],
    564: [(30, 34, "d"), (31, 34, "d")],
    567: [(11, y, "g") for y in range(19, 23)],
    570: [(6, y, "d") for y in range(9, 13)],
}


def maze_hedges(n):
    """Walkable treetops sit one step above the lawn. Leave the signpost clear."""
    room = world.load(n)
    cells = world.cells(n)
    signs = {(int(x//16), int(y//16)) for name, x, y, *_ in room["items"]
             if name.endswith("/Signpost.glb")}
    hedges = []
    for name, x, y, z, *_ in room["items"]:
        k = int(x//16), int(y//16)
        if name.endswith("/Shrub.glb") and k not in signs and cells.get(k) == (z/16 + 1, 0):
            hedges.append([*k, int(z)])
    return sorted(hedges)


def maze_firs(n):
    """Keep the original thinning deep in the wood. Mark the wayside rows
    and old lawn overrides as required even on an already built island."""
    room = world.load(n)
    cells = world.cells(n)
    keep = maze_reserve(n, room)
    trees = {(int(x//16), int(y//16)) for name, x, y, *_ in room["items"]
             if name.endswith("/Pine.glb")}
    # The north side of the well is a continuous row, outside its mouth.
    if n == 567:
        keep.difference_update((x, 10) for x in range(41, 44))
    # These are gaps or round bushes inside continuous pine stands in the
    # earlier island. Never replace a hedge whose top is a step.
    infill = {560: {(8, 13), (15, 15), (30, 24)}, 563: {(10, 23)},
              566: {(11, 35), (13, 33), (16, 33)}}.get(n, set())
    trees.update(infill)
    soft = {(x, y) for x, y, *_ in room.get("soft", [])}
    runs = []
    for y, x in sorted((y, x) for x, y in trees - keep if cells.get((x, y), (0, 0))[1]):
        required = (x, y) in infill or (x, y) in soft or any(cells.get((x+i, y+j), (0, 1))[1] == 0
                                         for i in (-1, 0, 1) for j in (-1, 0, 1))
        if runs and runs[-1][0] == y and runs[-1][2] == x - 1 and runs[-1][3] == int(required):
            runs[-1][2] = x
        else:
            runs.append([y, x, x, int(required)])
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
    write(OUT.with_name("edges.json"), {n: rows for n in sorted(set(land.LANDS["insel"]["sea"]) - land.GARDEN) if (rows := edges(n))})
    write(OUT, dict(sorted(rooms.items())))
    write(OUT.with_name("jump_steps.json"), jumps)
    write(OUT.with_name("maze_paths.json"), {n: rows for n in sorted(land.PLANTED) if (rows := maze_paths(n))})
    write(OUT.with_name("maze_firs.json"), {n: maze_firs(n) for n in sorted(land.PLANTED)})
    write(OUT.with_name("maze_hedges.json"), {n: rows for n in sorted(land.PLANTED) if (rows := maze_hedges(n))})
