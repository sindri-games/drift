#!/usr/bin/env python3
"""Builds the *Tern*: `assets/models/refuge.glb` and `assets/models/ruin.glb`.

    pip install numpy pillow
    python3 art/real/fetch_scans.py
    python3 art/real/station.py

The refuge is the cabin and the airlock, inside and out; the ruin is the torn
cargo hold across the gap. Both are drawn in the scene's own coordinates and
placed at its origin. Their colliders stay the plain slabs `art/hold.py`
authors: the models only have to agree with them, which is why the rooms'
measurements come from there."""
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[1] / "tools"))

import hold  # noqa: E402
import rooms  # noqa: E402
from kit import STEEL, Face, Kit, turn  # noqa: E402

MODELS = HERE.parents[1] / "assets" / "models"
X, Y, Z = np.eye(3)
DOOR = hold.DOOR_Z
DOOR_H = hold.DOOR_TOP - hold.DECK


def faces(kit, lo, hi):
    """A room's six sides, each looking in."""
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    return {"port": Face(kit, (x0, y0, z0), X, Y), "starboard": Face(kit, (x1, y0, z1), -X, Y),
            "aft": Face(kit, (x0, y0, z1), -Z, Y), "fore": Face(kit, (x1, y0, z0), Z, Y),
            "deck": Face(kit, (x0, y0, z1), X, -Z), "overhead": Face(kit, (x0, y1, z0), X, Z)}


def outsides(kit, lo, hi):
    """The same box from outside, each side looking out."""
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    return {"port": Face(kit, (x1, y0, z0), -X, Y), "starboard": Face(kit, (x0, y0, z1), X, Y),
            "aft": Face(kit, (x0, y0, z0), Z, Y), "fore": Face(kit, (x1, y0, z1), -Z, Y),
            "deck": Face(kit, (x0, y0, z0), X, Z), "overhead": Face(kit, (x0, y1, z1), X, -Z)}


# --- the cabin ----------------------------------------------------------------

def bunk(kit, lo, hi):
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    front = Face(kit, (x0, y0, z1), X, Y)
    w, h = x1 - x0, y1 - y0
    front.block("slate", 0, 0, w, h - 0.14, -0.78, -0.02, 0.015, STEEL)
    for i in range(3):
        a = 0.03 + i * (w - 0.06) / 3
        front.block("cream", a + 0.01, 0.06, (w - 0.06) / 3 - 0.02, h - 0.26, -0.03, 0.0, 0.01, STEEL)
        front.block("gunmetal", a + (w - 0.06) / 6 - 0.06, h - 0.27, 0.12, 0.025, -0.01, 0.02, 0.006, STEEL)
    front.block("gunmetal", 0, h - 0.15, w, 0.035, -0.8, 0.0, 0.008, STEEL)
    # A mattress, the blanket still thrown back from it, and a pillow.
    front.block("suit", 0.04, h - 0.115, w - 0.08, 0.13, -0.77, -0.04, 0.045)
    front.block("blanket", 0.55, h - 0.10, w - 0.62, 0.135, -0.785, -0.02, 0.05)
    front.block("blanket", 0.50, h - 0.0, 0.34, 0.07, -0.76, -0.05, 0.034, spin=4)
    front.block("suit", 0.09, h + 0.0, 0.36, 0.09, -0.66, -0.16, 0.044, spin=-3)
    for u in (0.35, 1.25):
        front.block("webbing", u, h - 0.12, 0.05, 0.16, -0.79, -0.012, 0.006)


def console(kit, lo, hi):
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    front = Face(kit, (x0, y0, z1), X, Y)
    w, h = x1 - x0, y1 - y0
    front.block("slate", 0, 0, w, h - 0.18, -0.58, -0.05, 0.02, STEEL)
    for i in range(2):
        rooms.hatch(Face(kit, front.at(w / 2 * i, 0.08, -0.055), X, Y), 0.02, 0.0, w / 2 - 0.04, h - 0.34, "cream")
    front.block("charcoal", -0.02, h - 0.2, w + 0.04, 0.05, -0.6, 0.0, 0.015, STEEL)
    # The desk tips towards whoever stands at it.
    lean = turn(X, -62)
    desk = Face(kit, front.at(0, h - 0.145, -0.02), X, lean @ Y)
    desk.block("charcoal", 0, 0, w, 0.34, -0.03, 0.01, 0.008, STEEL)
    desk.display(3, 0.07, 0.05, 0.26, 0.21, 0.018)
    desk.display(3, 0.87, 0.05, 0.26, 0.21, 0.018)
    for r in range(3):
        for c in range(9):
            desk.block("gunmetal", 0.40 + c * 0.045, 0.06 + r * 0.045, 0.037, 0.037, 0.0, 0.021, 0.005)
    desk.rod("gunmetal", (0.6, 0.25, 0.0), (0.6, 0.25, 0.03), 0.028, segments=18)
    desk.rod(STEEL, (0.6, 0.25, 0.03), (0.6, 0.25, 0.05), 0.02, segments=18)
    # Three screens standing on the back of it.
    for i, (which, u, yaw) in enumerate(((0, 0.0, 14), (1, 0.42, 0), (2, 0.84, -14))):
        base = front.at(u + 0.18, h - 0.1, -0.47 + (0.05 if yaw else 0.0))
        spin = turn(Y, yaw)
        screen = Face(kit, base - spin @ X * 0.18 + Y * 0.12, spin @ X, Y)
        screen.display(which, 0.0, 0.0, 0.36, 0.30, 0.03)
        screen.block("charcoal", 0.02, 0.02, 0.32, 0.26, -0.05, 0.0, 0.02)
        screen.rod("gunmetal", (0.18, -0.14, -0.03), (0.18, 0.02, -0.03), 0.018)
    front.rod("cream", (1.08, h - 0.15, -0.12), (1.08, h - 0.06, -0.12), 0.036, top=0.04, segments=18)


def recycler(kit, lo, hi):
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    front = Face(kit, (x1, y0, z1), -Z, Y)     # its working side looks up the cabin
    side = Face(kit, (x0, y0, z0), X, Y)
    side = Face(kit, (x1, y0, z0), -X, Y)
    w, h = z1 - z0, y1 - y0
    kit.box("cream", ((x0 + x1) / 2, y0 + h / 2, (z0 + z1) / 2), (x1 - x0 - 0.06, h, w - 0.06), None, 0.03, STEEL)
    for v in (0.0, h - 0.08):
        kit.box("slate", ((x0 + x1) / 2, y0 + v + 0.04, (z0 + z1) / 2), (x1 - x0, 0.08, w), None, 0.015, STEEL)
    for face, wide in ((front, w), (side, x1 - x0)):
        face.origin = face.origin - face.out * 0.03
        rooms.louvre(face, 0.12, 0.16, wide - 0.24, 0.42)
        rooms.hatch(face, 0.1, 0.66, wide - 0.2, 0.5, "white", "o2")
    front.display(0, 0.24, 1.26, 0.42, 0.36, 0.03)
    # Oxygen bottles strapped to its side, plumbed in over the top.
    for i in range(2):
        u = 0.27 + i * 0.36
        side.rod("green", (u, 1.24, 0.09), (u, 1.62, 0.09), 0.075, segments=18, bevel=0.03)
        side.rod("brass", (u, 1.60, 0.09), (u, 1.68, 0.09), 0.022, segments=12)
        side.tube("copper", [(u, 1.67, 0.09), (u, 1.86, 0.09), (u, 1.86, -0.12), (u, 2.4, -0.12)], 0.011)
        for v in (1.32, 1.54):
            side.rod("webbing", (u, v, 0.09), (u, v + 0.035, 0.09), 0.079, segments=18)
    front.tube("white", [(0.2, h, -0.3), (0.2, 2.5, -0.3)], 0.055, segments=16)
    front.tube(STEEL, [(0.55, h, -0.22), (0.55, 2.12, -0.22), (0.72, 2.12, -0.22), (0.72, 2.5, -0.22)], 0.028, segments=14)


def cabin(kit):
    lo, hi = hold.CABIN
    side = faces(kit, lo, hi)
    length, height, width = hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]
    ribs = [2.0, 4.0]
    rooms.deck(side["deck"], length, width)
    rooms.overhead(side["overhead"], length, width, ribs,
                   [(0.95, 1.55, 1.1, 0.3, "lamp-warm"), (3.95 + 0.1, 1.55, 1.0, 0.3, "lamp-warm")])
    half = rooms.RIB / 2
    # Port, from the bunk to the inner bulkhead.
    for u in ribs:
        rooms.rib(side["port"], u, height)
        rooms.rib(side["starboard"], length - u, height)
    rooms.wall_bay(side["port"], 0, 2.0 - half, height, "lockers")
    rooms.wall_bay(side["port"], 2.0 + half, 2.0 - 2 * half, height, "screens")
    rooms.wall_bay(side["port"], 4.0 + half, 2.0 - half, height, "open")
    # Starboard, looking out: its `u` runs aft from the inner bulkhead.
    rooms.window_bay(side["starboard"], 0, 2.0 - half, height, (0.50, 1.02), (1.0, 0.66))
    rooms.wall_bay(side["starboard"], 2.0 + half, 2.0 - 2 * half, height, "hatch")
    rooms.wall_bay(side["starboard"], 4.0 + half, 2.0 - half, height, "plain")
    rooms.wall_bay(side["aft"], 0, width / 2 - half, height, "plain")
    rooms.rib(side["aft"], width / 2, height)
    rooms.wall_bay(side["aft"], width / 2 + half, width / 2 - half, height, "vents")
    side["starboard"].sign("medical", 2.35, 1.72, 0.14, 0.0285)
    side["starboard"].sign("number", 4.6, 1.5, 0.4, 0.0085)
    # The inner bulkhead, round its door.
    fore = side["fore"]
    d0, d1 = DOOR[0] - lo[2], DOOR[1] - lo[2]
    post = 0.13
    rooms.wall_bay(fore, 0, d0 - post, height, "open")
    if width - d1 - post > 0.05:
        fore.block("slate", d1 + post, 0, width - d1 - post, height, -0.04, 0.012, 0.006, STEEL)
    fore.block("white", d0 - post, DOOR_H + post, d1 - d0 + 2 * post, height - DOOR_H - post, -0.04, 0.012, 0.008, STEEL)
    rooms.doorway(fore, d0, d1 - d0, DOOR_H, height, width, sign="airlock")
    rooms.rail(side["starboard"], 2.3, 0.78, 1.3, "yellow")
    # An extinguisher, a bag on a hook and a coil of hose: someone lived here.
    port = side["port"]
    port.rod("red", (4.25, 0.72, 0.10), (4.25, 1.12, 0.10), 0.062, segments=18, bevel=0.025)
    port.rod("gunmetal", (4.25, 1.10, 0.10), (4.25, 1.19, 0.10), 0.02)
    port.tube("rubber", [(4.25, 1.16, 0.10), (4.33, 1.16, 0.13), (4.34, 0.8, 0.13)], 0.009, bend=0.05)
    for v in (0.8, 1.02):
        port.rod(STEEL, (4.25, v, 0.10), (4.25, v + 0.025, 0.10), 0.066, segments=18)
    starboard = side["starboard"]
    starboard.block("webbing", 4.95, 1.05, 0.34, 0.42, 0.01, 0.15, 0.06)
    starboard.block("webbing", 4.98, 1.30, 0.28, 0.17, 0.09, 0.175, 0.03)
    starboard.tube("webbing", [(5.02, 1.44, 0.08), (5.12, 1.66, 0.03), (5.22, 1.44, 0.08)], 0.012, bend=0.08)
    bunk(kit, (lo[0], lo[1], lo[2]), (lo[0] + 2.0, lo[1] + 0.55, lo[2] + 0.8))
    console(kit, (lo[0] + 3.5, lo[1], lo[2]), (lo[0] + 4.7, lo[1] + 1.0, lo[2] + 0.6))
    recycler(kit, (lo[0], lo[1], hi[2] - 0.9), (lo[0] + 0.9, lo[1] + 1.8, hi[2]))
    # A cable that has come down from the overhead.
    kit.slack("rubber", (-13.9, hi[1] - 0.04, -0.7), (-12.1, hi[1] - 0.04, -0.4), 0.16, 0.011)
    kit.slack("cable-orange", (-13.9, hi[1] - 0.04, -0.62), (-12.1, hi[1] - 0.04, -0.5), 0.24, 0.008)


# --- the airlock --------------------------------------------------------------

def chamber(kit):
    lo, hi = hold.CHAMBER
    side = faces(kit, lo, hi)
    length, height, width = hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]
    rooms.deck(side["deck"], length, width, 0.2, 1.1)
    rooms.overhead(side["overhead"], length, width, [length / 2 - 0.55, length / 2 + 0.55],
                   [(length / 2 - 0.3, width / 2 - 0.3, 0.6, 0.6, "lamp-cool")], "cream")
    for name in ("port", "starboard"):
        face = side[name]
        ribs = [length / 2 - 0.55, length / 2 + 0.55]
        rooms.wall_bay(face, 0, ribs[0] - rooms.RIB / 2, height, "plain", "cream")
        rooms.wall_bay(face, ribs[1] + rooms.RIB / 2, ribs[0] - rooms.RIB / 2, height, "plain" if name == "port" else "vents", "cream")
        middle, wide = ribs[0] + rooms.RIB / 2, 1.1 - rooms.RIB
        if name == "port":
            rooms.wall_bay(face, middle, wide, height, "open")
        else:
            # The control panel hangs here, so the bay behind it is plain.
            face.block("void", middle, 0, wide, height, -0.05, -0.035, 0)
            rooms.kick(face, middle, wide)
            rooms.panel(face, middle, 0.58, wide, height - 0.88, "slate", 0.004)
            face.block("slate", middle, height - 0.296, wide, 0.296, -0.03, 0.006, 0.004)
            rooms.conduit(face, middle, height - 0.23, wide)
            face.block("gunmetal", length / 2 - 0.24, 1.14, 0.48, 1.0, 0.0, 0.03, 0.014, STEEL)
            face.block("glass-black", length / 2 - 0.21, 1.76, 0.42, 0.34, 0.02, 0.034, 0.004)
            face.tube("rubber", [(length / 2, 1.16, 0.02), (length / 2, 0.75, 0.03), (length / 2 + 0.2, 0.7, 0.03), (length / 2 + 0.2, 0.55, 0.0)], 0.012)
        for u in ribs:
            rooms.rib(face, u, height)
        rooms.rail(face, 0.12, 1.02, ribs[0] - 0.3, "yellow", 0.075)
        rooms.rail(face, ribs[1] + 0.17, 1.02, ribs[0] - 0.3, "yellow", 0.075)
        # Gas nozzles in the corners, for the pumping.
        for u in (0.07, length - 0.07):
            for v in (0.35, height - 0.42):
                face.rod("brass", (u, v, 0.0), (u, v, 0.07), 0.03, top=0.02, segments=14)
                face.rod("void", (u, v, 0.066), (u, v, 0.0715), 0.013, segments=12, bevel=0)
    d0, d1, post = DOOR[0] - lo[2], DOOR[1] - lo[2], 0.13
    side["aft"].sign("airlock", 0.02, 0.01, 0.01, -0.02)
    for name, sign in (("fore", "vacuum"), ("aft", None)):
        face = side[name]
        a, b = (d0, d1) if name == "fore" else (width - d1, width - d0)
        for u, w in ((0, a - post), (b + post, width - b - post)):
            if w > 0.03:
                rooms.panel(face, u, 0, w, height, "slate", 0.01, bolts=False)
        rooms.panel(face, a - post, DOOR_H + post, b - a + 2 * post, height - DOOR_H - post, "cream", 0.012)
        rooms.doorway(face, a, b - a, DOOR_H, height, width)
        if sign:
            face.sign(sign, a + 0.32, DOOR_H + post + 0.045, 0.55, 0.0135, 0.19)
    side["port"].sign("caution", 1.68, 1.5, 0.38, 0.0085)


# --- outside ------------------------------------------------------------------

def hull(face, w, h, holes=(), upper="white", step=1.15, busy=0.5):
    """Plating in courses, no two the same height, with what is bolted to it."""
    rng = face.rng
    face_low = -0.12
    rows = max(1, round(h / step))
    edges_v = np.linspace(0, h, rows + 1)

    for j in range(rows):
        v0, v1 = edges_v[j], edges_v[j + 1]
        cuts = [0.0]
        while cuts[-1] < w - 0.01:
            cuts.append(min(w, cuts[-1] + float(rng.uniform(0.6, 1.7))))
            if w - cuts[-1] < 0.45:
                cuts[-1] = w
        for a, c in zip(cuts, cuts[1:]):
            plates = cut([(a, v0, c - a, v1 - v0)], holes)
            for u, v, pw, ph in plates:
                if pw < 0.02 or ph < 0.02:
                    continue
                pick = rng.random()
                material = upper if pick < 0.74 else ("plate" if pick < 0.93 else ("slate" if pick < 0.97 else "rusted-dark"))
                proud = float(rng.uniform(0.0, 0.022))
                gap = 0.006
                face.block(material, u + gap, v + gap, pw - 2 * gap, ph - 2 * gap, -0.03, proud, 0.007, STEEL)
                if pw > 0.4 and ph > 0.4:
                    for t in np.arange(0.06, pw - 0.03, 0.29):
                        for b in (0.045, ph - 0.045):
                            face.bolt(u + t, v + b, proud - 0.001, 0.0075)
                    if rng.random() < busy:
                        fitting(face, u + 0.12, v + 0.12, pw - 0.24, ph - 0.24, proud)
    # What shows in the seams.
    for u, v, pw, ph in cut([(0, 0, w, h)], holes):
        face.block("void", u, v, pw, ph, face_low, -0.028, 0)


def fitting(face, u, v, w, h, n):
    rng = face.rng
    pick = int(rng.integers(0, 6))
    if pick == 0:
        rooms.louvre(Face(face.kit, face.at(u, v, n + 0.05), face.right, face.up), 0, 0, min(w, 0.6), min(h, 0.4))
    elif pick == 1:
        bw, bh = min(w, 0.42), min(h, 0.3)
        face.block("slate", u, v, bw, bh, n, n + 0.12, 0.02, STEEL)
        face.bolts(u, v, bw, bh, n + 0.119, 0.04, 0.012)
        face.tube("rubber", [(u + bw, v + bh / 2, n + 0.05), (u + bw + 0.12, v + bh / 2, n + 0.05), (u + bw + 0.12, v + bh + 0.3, n + 0.03)], 0.014)
    elif pick == 2:
        for i in range(4):
            face.block("gunmetal", u, v + i * 0.09, min(w, 0.8), 0.035, n, n + 0.09, 0.006, STEEL)
    elif pick == 3:
        face.rod("gunmetal", (u + 0.12, v + 0.12, n), (u + 0.12, v + 0.12, n + 0.05), 0.11, segments=20)
        face.rod("rusted-dark", (u + 0.12, v + 0.12, n + 0.04), (u + 0.12, v + 0.12, n + 0.08), 0.07, segments=20)
    elif pick == 4 and w > 0.5:
        rooms.rail(face, u, v + h / 2, min(w, 0.7), "yellow", 0.07)
    else:
        for i in range(3):
            face.tube(("copper", STEEL, "rubber")[i], [(u, v + 0.04 + i * 0.05, n + 0.02), (u + w, v + 0.04 + i * 0.05, n + 0.02)], 0.014, segments=10)


def refuge_outside(kit):
    w = hold.WALL
    (cx0, cy0, cz0), (cx1, cy1, cz1) = hold.CABIN
    (hx0, hy0, hz0), (hx1, hy1, hz1) = hold.CHAMBER
    lo, hi = (cx0 - w, cy0 - w, cz0 - w), (hx0, cy1 + w, cz1 + w)
    out = outsides(kit, lo, hi)
    length, height, width = (b - a for a, b in zip(lo, hi))
    # The port in the starboard side, measured from its outside corner.
    port = (cx1 - 0.50 - 1.0 - lo[0] - 0.05, cy0 + 1.02 - lo[1] - 0.05, 1.1, 0.76)
    hull(out["starboard"], length, height, [port])
    rooms.window(out["starboard"], port[0] + 0.05, port[1] + 0.05, 1.0, 0.66, deep=0.15)
    hull(out["port"], length, height)
    hull(out["aft"], width, height)
    hull(out["overhead"], length, width)
    hull(out["deck"], length, width, busy=0.8)
    # The cabin's forward face, beyond the chamber it narrows to.
    hull(out["fore"], width, height, [(0.0, 0.0, width - (hz0 - w - lo[2]), hy1 + w - lo[1])])
    lo2, hi2 = (hx0, hy0 - w, hz0 - w), (hx1 + w, hy1 + w, hz1 + w)
    out2 = outsides(kit, lo2, hi2)
    length2, height2, width2 = (b - a for a, b in zip(lo2, hi2))
    for name, span in (("starboard", height2), ("port", height2), ("overhead", width2), ("deck", width2)):
        hull(out2[name], length2, span, busy=0.7)
    door = (hi2[2] - DOOR[1] - 0.13, w, 1.2 + 0.26, DOOR_H + 0.13)
    hull(out2["fore"], width2, height2, [(door[0], door[1], door[2], door[3])], "orange", busy=0.0)
    front = Face(kit, (hi2[0], hold.DECK, DOOR[1]), -Z, Y)
    rooms.doorway(front, 0, DOOR[1] - DOOR[0], DOOR_H, height2, width2)
    front.sign("vacuum", 0.3, DOOR_H + 0.18, 0.6, 0.03, 0.2)
    out["starboard"].sign("tern", 1.0, 2.1, 1.9, 0.024)
    out["port"].sign("tern", 3.9, 2.1, 1.9, 0.024)
    # Radiators, an aerial and tanks: a silhouette, not a crate.
    top = out["overhead"]
    for i in range(3):
        top.block("white", 0.7 + i * 1.35, 0.5, 1.2, 1.7, 0.18, 0.21, 0.01, STEEL)
        for t in range(9):
            top.block(STEEL, 0.74 + i * 1.35, 0.6 + t * 0.18, 1.12, 0.03, 0.205, 0.226, 0.004)
        for u in (0.9, 1.7):
            top.rod("gunmetal", (u + i * 1.35, 1.35, 0.0), (u + i * 1.35, 1.35, 0.19), 0.03)
    top.tube(STEEL, [(5.9, 3.4, 0.0), (5.9, 3.4, 1.5)], 0.02)
    top.rod("white", (5.9, 3.4, 1.5), (5.9, 3.4, 1.62), 0.05, top=0.36, segments=28, bevel=0.004)
    for u in (5.7, 6.1):
        top.rod("gunmetal", (u, 3.4, 0.0), (u + 0.3 * (u - 5.9), 3.4, 1.0), 0.012)
    under = out["deck"]
    for i in range(3):
        under.rod("foil", (0.8, 0.8 + i * 1.1, 0.42), (3.6, 0.8 + i * 1.1, 0.42), 0.36, segments=28, bevel=0.14)
        for u in (1.3, 3.0):
            under.block("gunmetal", u, 0.5 + i * 1.1, 0.07, 0.6, 0.0, 0.8, 0.01, STEEL)
    # Where the rest of the ship tore away from the airlock's end.
    rng = kit.rng
    end = Face(kit, (hi2[0], lo2[1], hi2[2]), -Z, Y)
    for i in range(16):
        side = i % 4
        t = float(rng.uniform(0.04, 0.96))
        u, v = ((t * width2, -0.02), (t * width2, height2 + 0.02), (-0.02, t * height2), (width2 + 0.02, t * height2))[side]
        reach = float(rng.uniform(0.12, 0.55))
        lean = turn(unit_of(rng), float(rng.uniform(8, 40)))
        centre = end.at(u, v, reach / 2 - 0.05)
        kit.box(("rusted-dark", "rusted", "gunmetal")[i % 3], centre, (float(rng.uniform(0.08, 0.4)), 0.018, reach),
                lean @ end.basis @ (np.eye(3) if side < 2 else turn(Z, 90)), 0.003, STEEL)
    for i in range(7):
        u, v = float(rng.uniform(0.1, width2 - 0.1)), (0.08 if i % 2 else height2 - 0.08)
        end.tube(("rubber", "cable-orange", "copper")[i % 3],
                 [(u, v, 0), (u + rng.uniform(-0.1, 0.1), v + rng.uniform(-0.1, 0.1), 0.25),
                  (u + rng.uniform(-0.4, 0.4), v + rng.uniform(-0.35, 0.35), float(rng.uniform(0.35, 0.8)))], 0.012, bend=0.2, steps=8)


def unit_of(rng):
    v = rng.normal(size=3)
    return v / np.linalg.norm(v)


# --- the ruin -----------------------------------------------------------------

# Where plating is gone altogether and space shows, in the hold's own
# coordinates: small enough, and barred, that nobody expects to fit through.
TORN = {
    "starboard": [(2.95, 0.75, 0.75, 1.0), (9.25, -1.35, 0.6, 1.15)],      # x, y, along x, up y
    "overhead": [(6.35, 0.75, 0.75, 1.05)],                              # x, z, along x, along z
}


def ragged(face, u, v, w, h, deep=0.4):
    """A hole through a wall: its torn edge, and the bars still across it."""
    rng = face.rng
    for a, b, c, d in ((u - 0.02, v - 0.02, w + 0.04, 0.03), (u - 0.02, v + h - 0.01, w + 0.04, 0.03),
                       (u - 0.02, v, 0.03, h), (u + w - 0.01, v, 0.03, h)):
        face.block("rusted-dark", a, b, c, d, -deep, 0.0, 0.004, STEEL)
    for i in range(14):
        side = i % 4
        t = float(rng.uniform(0.02, 0.9))
        size = float(rng.uniform(0.08, 0.24))
        a, b = ((u + t * w, v), (u + t * w, v + h), (u, v + t * h), (u + w, v + t * h))[side]
        spin = turn(unit_of(rng), float(rng.uniform(10, 38)))
        face.kit.box("rusted" if i % 2 else "rusted-dark", face.at(a, b, float(rng.uniform(-0.12, 0.05))),
                     (size, size * float(rng.uniform(0.5, 1.2)), 0.012), face.basis @ spin, 0.002, STEEL)
    for t in (0.34, 0.7):
        face.rod("gunmetal", (u + w * t, v - 0.05, -0.16), (u + w * t + 0.05, v + h + 0.05, -0.13), 0.022, segments=10)
    face.tube("cable-orange", [(u + 0.1, v + h, -0.05), (u + 0.2, v + h * 0.6, 0.12), (u + 0.12, v + h * 0.35, 0.22)], 0.009, bend=0.2, steps=8)


def cut(plates, holes):
    """Rectangles with the holes taken out of them."""
    for hu, hv, hw, hh in holes:
        left = []
        for u, v, w, h in plates:
            if u + w <= hu or u >= hu + hw or v + h <= hv or v >= hv + hh:
                left.append((u, v, w, h))
                continue
            if u < hu:
                left.append((u, v, hu - u, h))
            if u + w > hu + hw:
                left.append((hu + hw, v, u + w - hu - hw, h))
            a, b = max(u, hu), min(u + w, hu + hw)
            if v < hv:
                left.append((a, v, b - a, hv - v))
            if v + h > hv + hh:
                left.append((a, hv + hh, b - a, v + h - hv - hh))
        plates = left
    return [p for p in plates if p[2] > 0.03 and p[3] > 0.03]


def old_wall(face, w, h, ribs, holes=(), rows=(0.0, 0.55, 1.9, 3.1, 4.45, 5.0)):
    """A hold's wall after the breach: panels lost, bent, rusted and open."""
    rng = face.rng
    for u, v, a, b in cut([(0, 0, w, h)], holes):
        face.block("void", u, v, a, b, -0.2, -0.19, 0)
    edges = [0.0, *ribs, w]
    half = rooms.RIB / 2
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        a, b = a + (half if i else 0), b - (half if b < w else 0)
        for r, (v0, v1) in enumerate(zip(rows, rows[1:])):
            cell = (a, v0, b - a, v1 - v0)
            pieces = cut([cell], holes)
            pick = rng.random()
            thin = v1 - v0 < 0.7
            if len(pieces) == 1 and pieces[0] == cell and not thin:
                u, v, pw, ph = cell
                if pick < 0.24:
                    rooms.services(face, u, v, pw, ph)
                elif pick < 0.40:
                    rooms.hatch(face, u, v, pw * 0.5, ph, "green" if r % 2 else "rusted")
                    rooms.louvre(face, u + pw * 0.5 + 0.01, v + 0.01, pw * 0.5 - 0.02, ph - 0.02)
                elif pick < 0.72:
                    rooms.inset_panel(face, u, v, pw, ph, ("green", "rusted", "cream")[int(rng.integers(3))])
                elif pick < 0.88:
                    rooms.inset_panel(face, u, v, pw * 0.5, ph, "rusted")
                    rooms.inset_panel(face, u + pw * 0.5, v, pw * 0.5, ph, "green")
                else:                       # hanging by two bolts
                    rooms.services(face, u, v, pw, ph)
                    lean = face.basis @ turn((0.2, 1.0, 0.1), float(rng.uniform(14, 24)))
                    face.kit.box("rusted", face.at(u + pw * 0.45, v + ph / 2, 0.16), (pw * 0.8, ph * 0.92, 0.014), lean, 0.003, STEEL)
                continue
            for u, v, pw, ph in pieces:
                rooms.panel(face, u, v, pw, ph, "slate" if thin else "rusted")
    for u in ribs:
        rooms.rib(face, u, h, "yellow" if len(ribs) > 5 and abs(u - ribs[len(ribs) // 2]) < 0.1 else "slate")
    for hole in holes:
        ragged(face, *hole)
    for v in (0.62, h - 0.62):
        rooms.conduit(face, 0, v, w, 2, 0.02)


def ruin():
    kit = Kit(seed=29)
    half = (hold.LENGTH / 2, hold.HEIGHT / 2, hold.WIDTH / 2)
    lo = (hold.HOLD_OFFSET - half[0], -half[1], -half[2])
    hi = (hold.HOLD_OFFSET + half[0], half[1], half[2])
    side = faces(kit, lo, hi)
    length, height, width = hold.LENGTH, hold.HEIGHT, hold.WIDTH
    ribs = [2.0, 4.0, 6.0, 8.0, 10.0, 12.0]
    starboard = [(hi[0] - x - w, y - lo[1], w, h) for x, y, w, h in TORN["starboard"]]
    old_wall(side["port"], length, height, ribs)
    old_wall(side["starboard"], length, height, ribs, starboard)
    # Deck and overhead.
    rooms.deck(side["deck"], length, width, 0.45, 1.0)
    for u in (3.0, 9.0):
        side["deck"].block("hazard", u, 0.55, 0.12, width - 1.1, 0.0, 0.006, 0.002, STEEL)
    top = side["overhead"]
    above = [(x - lo[0], z - lo[2], w, h) for x, z, w, h in TORN["overhead"]]
    for u, v, a, b in cut([(0, 0, length, width)], above):
        top.block("void", u, v, a, b, -0.2, -0.19, 0)
    edges = [0.0, *ribs, length]
    for a, b in zip(edges, edges[1:]):
        for j in range(4):
            cell = (a, width / 4 * j, b - a, width / 4)
            pieces = cut([cell], above)
            if pieces == [cell] and top.rng.random() < 0.28:
                rooms.services(top, *cell)
            else:
                for piece in pieces:
                    rooms.panel(top, *piece, "rusted" if top.rng.random() < 0.6 else "slate")
    for u in ribs:
        top.block("slate", u - 0.1, 0, 0.2, width, -0.05, 0.10, 0.012, STEEL)
        for s in (-1, 1):
            top.block("slate", u + s * 0.09 - 0.02, 0, 0.04, width, 0.08, 0.125, 0.006, STEEL)
    for hole in above:
        ragged(top, *hole)
    for x in (-4.5, 0.0, 4.5):
        rooms.light(top, x + half[0] - 0.5, width / 2 - 0.16, 1.0, 0.32, "lamp-warm")
    for v in (0.5, 0.62, 4.3):
        top.rod("white" if v < 0.6 else "copper", (0, v, 0.16), (length, v, 0.16), 0.045 if v < 0.6 else 0.02, segments=14, bevel=0)
        for u in np.arange(0.5, length, 1.0):
            top.block("gunmetal", u, v - 0.05, 0.04, 0.1, 0.0, 0.2, 0.004, STEEL)
    # The bulkheads: a door aft, the open hatch forward.
    d0, d1, post = DOOR[0] - lo[2], DOOR[1] - lo[2], 0.13
    aft = side["aft"]
    a, b = width - d1, width - d0
    opening = (a - post, 0, b - a + 2 * post, DOOR_H + post)
    for u, v, pw, ph in cut([(0, 0, width, 1.9), (0, 1.9, width, 1.4), (0, 3.3, width, 1.7)], [opening]):
        n = max(1, round(pw / 1.1))
        for i in range(n):
            rooms.inset_panel(aft, u + pw / n * i, v, pw / n, ph, ("rusted", "green", "slate")[int(aft.rng.integers(3))])
    rooms.doorway(aft, a, b - a, DOOR_H, height, width)
    aft.sign("hold", 0.4, 3.6, 1.3, 0.024)
    fore = side["fore"]
    h0, h1 = hold.HATCH_Z[0] - lo[2], hold.HATCH_Z[1] - lo[2]
    v0, v1 = hold.HATCH_Y[0] - lo[1], hold.HATCH_Y[1] - lo[1]
    trim = 0.2
    for u, v, pw, ph in cut([(0, 0, width, 1.0), (0, 1.0, width, 3.0), (0, 4.0, width, 1.0)], [(h0 - trim, v0 - trim, h1 - h0 + 2 * trim, v1 - v0 + 2 * trim)]):
        n = max(1, round(pw / 1.2))
        for i in range(n):
            rooms.inset_panel(fore, u + pw / n * i, v, pw / n, ph, ("rusted", "slate")[int(fore.rng.integers(2))])
    outer = Face(kit, (hi[0] + hold.WALL, lo[1], hi[2]), -Z, Y)
    rooms.light(outer, width / 2 - 0.4, v1 + trim + 0.06, 0.8, 0.26, "lamp-cool")
    for face, u in ((fore, h0), (outer, width - h1)):
        for a_, b_, c_, d_ in ((u - trim, v0 - trim, h1 - h0 + 2 * trim, trim), (u - trim, v1, h1 - h0 + 2 * trim, trim),
                               (u - trim, v0, trim, v1 - v0), (u + h1 - h0, v0, trim, v1 - v0)):
            face.block("hazard", a_, b_, c_, d_, -0.05, 0.05, 0.015, STEEL)
        for t in np.arange(0.0, 3.3, 0.36):
            for e in (v0 - trim / 2, v1 + trim / 2):
                face.bolt(u - trim / 2 + t, e, 0.049, 0.018)
        for (p, q, r, s) in ((u, v0 - 0.012, h1 - h0, 0.012), (u, v1, h1 - h0, 0.012), (u - 0.012, v0, 0.012, v1 - v0), (u + h1 - h0, v0, 0.012, v1 - v0)):
            face.block("charcoal", p, q, r, s, -hold.WALL / 2, 0.0, 0.002, STEEL)
    # Cables with nothing left to hold them, floating where they were cut.
    rng = kit.rng
    for i in range(9):
        x = float(rng.uniform(lo[0] + 1, hi[0] - 1))
        s = -1 if i % 2 else 1
        z = s * float(rng.uniform(1.0, 2.2))
        path = [np.array([x, hi[1] - 0.05, z])]
        step = np.array([rng.uniform(-0.2, 0.2), -0.3, rng.uniform(-0.1, 0.1)])
        for _ in range(4):
            step = step * 0.8 + rng.normal(size=3) * 0.1
            path.append(path[-1] + step)
        kit.tube(("rubber", "cable-orange", "rubber", "cable-yellow")[i % 4], path, 0.010, bend=0.3, segments=8, steps=8)
    # Cargo still netted to the port wall's foot.
    port = side["port"]
    for u, w, h, material in ((8.3, 0.7, 0.55, "orange"), (9.05, 0.55, 0.42, "cream"), (10.3, 0.9, 0.62, "green")):
        port.block(material, u, 0.05, w, h, 0.09, 0.09 + 0.24, 0.02, STEEL)
        port.block("gunmetal", u + 0.05, 0.05 + h * 0.45, w - 0.1, 0.04, 0.3, 0.345, 0.006, STEEL)
        for t in (0.25, 0.75):
            port.block("webbing", u + w * t - 0.025, 0.02, 0.05, h + 0.07, 0.08, 0.342, 0.006)

    # Outside.
    t = hold.WALL
    olo, ohi = tuple(v - t for v in lo), tuple(v + t for v in hi)
    out = outsides(kit, olo, ohi)
    ol, oh, ow = length + 2 * t, height + 2 * t, width + 2 * t
    hull(out["starboard"], ol, oh, [(x - olo[0], y - olo[1], w, h) for x, y, w, h in TORN["starboard"]])
    hull(out["port"], ol, oh)
    hull(out["overhead"], ol, ow, [(x - olo[0], ohi[2] - z - h, w, h) for x, z, w, h in TORN["overhead"]])
    hull(out["deck"], ol, ow, busy=0.8)
    hull(out["fore"], ow, oh, [(1.0 + 0.2 + t - 0.2 - trim + 0.0, 1.0 + t - trim, 3.0 + 2 * trim, 3.0 + 2 * trim)], busy=0.0)
    hull(out["aft"], ow, oh, [(DOOR[0] - post - olo[2], t, 1.2 + 2 * post, DOOR_H + post)], "orange", busy=0.2)
    rooms.doorway(Face(kit, (olo[0], hold.DECK, DOOR[0]), Z, Y), 0, 1.2, DOOR_H, oh, ow)
    out["starboard"].sign("tern", 4.6, 3.4, 4.2, 0.024)
    out["port"].sign("tern", 5.4, 3.4, 4.2, 0.024)
    # Where it broke from the airlock: plating torn back all round its end.
    end = out["aft"]
    for i in range(34):
        at = i % 4
        k = float(rng.uniform(0.02, 0.98))
        u, v = ((k * ow, 0), (k * ow, oh), (0, k * oh), (ow, k * oh))[at]
        reach = float(rng.uniform(0.15, 0.8))
        lean = turn(unit_of(rng), float(rng.uniform(6, 42)))
        kit.box(("rusted-dark", "rusted", "gunmetal", "white")[i % 4], end.at(u, v, reach / 2 - 0.08),
                (float(rng.uniform(0.1, 0.6)), 0.02, reach), lean @ end.basis @ (np.eye(3) if at < 2 else turn(Z, 90)), 0.003, STEEL)
    for i in range(8):
        u, v = (0.25 if i % 2 else ow - 0.25), float(rng.uniform(0.3, oh - 0.3))
        end.tube((STEEL, "copper", "rubber", "cable-orange")[i % 4],
                 [(u, v, -0.1), (u, v, 0.3), (u + rng.uniform(-0.4, 0.4), v + rng.uniform(-0.4, 0.4), float(rng.uniform(0.5, 1.1)))],
                 float(rng.choice([0.014, 0.03, 0.045])), bend=0.15, steps=6)
    # Longerons still standing out of the forward end.
    for u, v, reach in ((0.2, 0.2, 1.7), (ow - 0.2, 0.2, 0.9), (0.2, oh - 0.2, 0.7), (ow - 0.2, oh - 0.2, 2.3)):
        out["fore"].block("rusted-dark", u - 0.08, v - 0.08, 0.16, 0.16, -0.1, reach, 0.012, STEEL)
    kit.write(MODELS / "ruin.glb", "ruin")


def refuge():
    kit = Kit(seed=11)
    cabin(kit)
    chamber(kit)
    refuge_outside(kit)
    kit.write(MODELS / "refuge.glb", "refuge")


if __name__ == "__main__":
    refuge()
    ruin()
