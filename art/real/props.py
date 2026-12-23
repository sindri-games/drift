#!/usr/bin/env python3
"""Builds everything in DRIFT that moves or is handled, as `assets/models/*.glb`.

    python3 art/real/props.py

Doors, crates, grab bars, controls, bottles, wreckage and the diver. Where a
part collides by its shape, `art/hold.py` still gives it the plain one from
`art/wreck.py`; these agree with it in size."""
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[1] / "tools"))

import hold  # noqa: E402
import rooms  # noqa: E402
import wreck as shapes  # noqa: E402
from kit import STEEL, Face, Kit, turn  # noqa: E402

MODELS = HERE.parents[1] / "assets" / "models"
X, Y, Z = np.eye(3)


def door():
    """A pressure door, sliding in its bulkhead: 0.15 thick, seen from both sides."""
    kit = Kit(seed=3, pixels=512)
    h, w = hold.DOOR_TOP - hold.DECK, hold.DOOR_Z[1] - hold.DOOR_Z[0]
    kit.box("slate", (0, 0, 0), (0.09, h, w), None, 0.01, STEEL)
    for face in (Face(kit, (0.045, -h / 2, w / 2), -Z, Y), Face(kit, (-0.045, -h / 2, -w / 2), Z, Y)):
        rim = 0.09
        for a, b, c, d in ((0, 0, w, rim), (0, h - rim, w, rim), (0, rim, rim, h - 2 * rim), (w - rim, rim, rim, h - 2 * rim)):
            face.block("cream", a, b, c, d, 0.0, 0.028, 0.008, STEEL)
        for v, t in ((0.12, 0.16), (h - 0.28, 0.16)):
            face.block("hazard", rim + 0.02, v, w - 2 * rim - 0.04, t, 0.0, 0.012, 0.005, STEEL)
        for v in (0.40, 1.0):
            face.block("cream", rim + 0.03, v, w - 2 * rim - 0.06, 0.52, 0.0, 0.016, 0.02, STEEL)
            for u in (0.3, 0.6, 0.9):
                face.block("slate", u - 0.02, v + 0.05, 0.04, 0.42, 0.012, 0.026, 0.006, STEEL)
        # A slot to look through, and the lever that never works.
        face.block("gunmetal", 0.36, 1.56, 0.48, 0.15, 0.0, 0.028, 0.02, STEEL)
        face.block("glass-black", 0.40, 1.59, 0.40, 0.09, 0.02, 0.030, 0.004)
        face.bolts(0.36, 1.56, 0.48, 0.15, 0.027, 0.022, 0.008)
        face.rod("gunmetal", (0.96, 0.96, 0.0), (0.96, 0.96, 0.03), 0.05, segments=18)
        face.block("red", 0.935, 0.80, 0.05, 0.2, 0.018, 0.03, 0.008, STEEL)
        for v in np.arange(0.045, h, 0.24):
            face.bolt(0.045, v, 0.027, 0.01)
            face.bolt(w - 0.045, v, 0.027, 0.01)
    kit.write(MODELS / "door.glb", "door")


def crate():
    """A cargo case one unit across, scaled by whoever places it."""
    kit = Kit(seed=5, texel=1.2, pixels=512)
    kit.box("orange", (0, 0, 0), (0.93, 0.93, 0.93), None, 0.02)
    sides = [Face(kit, (-0.465, -0.465, 0.465), X, Y), Face(kit, (0.465, -0.465, -0.465), -X, Y),
             Face(kit, (0.465, -0.465, 0.465), -Z, Y), Face(kit, (-0.465, -0.465, -0.465), Z, Y)]
    for i, face in enumerate(sides):
        w = 0.93
        for a, b, c, d in ((0, 0, w, 0.09), (0, w - 0.09, w, 0.09)):
            face.block("charcoal", a, b, c, d, 0.0, 0.035, 0.01, STEEL)
        for a in (0.22, 0.655):
            face.block("orange", a, 0.09, 0.055, w - 0.18, 0.0, 0.026, 0.01, STEEL)
        for a in (0.0, w - 0.075):
            for b in (0.0, w - 0.13):
                face.block("gunmetal", a, b, 0.075, 0.13, 0.0, 0.035, 0.012, STEEL)
        if i < 2:
            face.sign("cargo", 0.30, 0.42, 0.33, 0.004, 0.13)
            for u in (0.15, 0.72):
                face.block("gunmetal", u, 0.70, 0.07, 0.14, 0.01, 0.036, 0.008, STEEL)
        else:
            face.tube("gunmetal", [(0.33, 0.60, 0.0), (0.33, 0.60, 0.03), (0.6, 0.60, 0.03), (0.6, 0.60, 0.0)], 0.011, bend=0.02)
            face.sign("load", 0.31, 0.22, 0.32, 0.004)
        face.bolts(0.0, 0.0, w, w, 0.0345, 0.035, 0.012)
    for s, face in ((1, Face(kit, (-0.465, 0.465, 0.465), X, -Z)), (-1, Face(kit, (-0.465, -0.465, -0.465), X, Z))):
        for a, b, c, d in ((0, 0, 0.93, 0.09), (0, 0.84, 0.93, 0.09), (0, 0.09, 0.09, 0.75), (0.84, 0.09, 0.09, 0.75)):
            face.block("charcoal", a, b, c, d, 0.0, 0.035, 0.01, STEEL)
        face.block("orange", 0.2, 0.2, 0.53, 0.53, 0.0, 0.018, 0.02, STEEL)
    kit.write(MODELS / "crate.glb", "crate")


def grab_bar(name, length):
    """A yellow bar along X on two or more feet; its back stands on -Z."""
    kit = Kit(seed=int(length * 100), texel=0.7, pixels=256)
    kit.rod("yellow", (-length / 2, 0, 0.02), (length / 2, 0, 0.02), 0.021, segments=18, bevel=0.008)
    for x in np.linspace(-length / 2 + 0.05, length / 2 - 0.05, max(2, round(length / 0.9) + 1)):
        kit.rod("gunmetal", (x, 0, -0.12), (x, 0, 0.02), 0.013, segments=12)
        kit.rod("yellow", (x - 0.02, 0, 0.02), (x + 0.02, 0, 0.02), 0.027, segments=18)
        kit.box("gunmetal", (x, 0, -0.112), (0.085, 0.085, 0.016), None, 0.006, STEEL)
        for a in (-0.027, 0.027):
            for b in (-0.027, 0.027):
                kit.lathe(STEEL, (x + a, b, -0.105), Z, [(0, 0.009), (0.006, 0.008), (0.007, 0)], 6)
    kit.write(MODELS / f"{name}.glb", name)


def keypad():
    """An airlock control, 0.3 high; its lit face looks along +Z."""
    kit = Kit(seed=9, texel=0.5, pixels=256)
    face = Face(kit, (-0.11, -0.15, 0.0), X, Y)
    face.block("charcoal", 0, 0, 0.22, 0.30, -0.03, 0.03, 0.012, STEEL)
    face.bolts(0, 0, 0.22, 0.30, 0.0295, 0.016, 0.006)
    face.block("yellow", 0.03, 0.03, 0.16, 0.13, 0.025, 0.038, 0.008, STEEL)
    face.rod("gunmetal", (0.11, 0.095, 0.035), (0.11, 0.095, 0.046), 0.052, segments=24)
    face.rod("led-green", (0.11, 0.095, 0.04), (0.11, 0.095, 0.052), 0.038, segments=24)
    face.block("glass-black", 0.03, 0.18, 0.16, 0.085, 0.025, 0.034, 0.004)
    for i in range(4):
        face.block("led-green" if i < 3 else "led-amber", 0.045 + i * 0.036, 0.205, 0.02, 0.035, 0.033, 0.0355, 0.001)
    kit.write(MODELS / "keypad.glb", "keypad")


def beacon():
    """A red alarm lamp in a cage; it hangs from +Y."""
    kit = Kit(seed=13, texel=0.5, pixels=256)
    kit.rod("gunmetal", (0, 0.07, 0), (0, 0.035, 0), 0.085, segments=24)
    kit.lathe("led-red", (0, 0.04, 0), -Y, [(0, 0.055), (0.05, 0.053), (0.08, 0.036), (0.09, 0)], 20)
    for i in range(4):
        a = np.pi / 2 * i + 0.4
        spoke = np.array([np.cos(a), 0, np.sin(a)])
        kit.tube("gunmetal", [spoke * 0.074 + Y * 0.04, spoke * 0.074 - Y * 0.035, spoke * 0.02 - Y * 0.068], 0.0045, bend=0.03, segments=8)
    ring = [np.array([np.cos(a) * 0.075, 0.0, np.sin(a) * 0.075]) for a in np.linspace(0, 2 * np.pi, 25)]
    kit.tube("gunmetal", ring, 0.0045, bend=0, segments=6, steps=1)
    kit.write(MODELS / "beacon.glb", "beacon")


def rope(name, material, twist, length, axis=0, steps=96):
    """A rope one unit long and one across, stretched by whoever places it."""
    kit = Kit(seed=17, pixels=256)
    turns = np.linspace(0, 1, steps + 1)
    spokes = np.linspace(0, 2 * np.pi, 8)
    order = np.roll(np.arange(3), axis)
    for s in range(3):
        phase = 2 * np.pi * s / 3 + turns * twist * 2 * np.pi
        points, normals, uvs, triangles = [], [], [], []
        for i, t in enumerate(turns):
            ring = np.stack([np.zeros(8), np.cos(spokes), np.sin(spokes)], 1)
            points.append(np.array([t - 0.5, np.cos(phase[i]) * 0.24, np.sin(phase[i]) * 0.24]) + ring * 0.26)
            normals.append(ring)
            uvs.append(np.stack([spokes / 6.28 * 0.5, np.full(8, t * length * 9)], 1))
        for i in range(steps):
            for k in range(7):
                a, b = i * 8 + k, (i + 1) * 8 + k
                triangles += [(a, a + 1, b + 1), (a, b + 1, b)]
        kit.add(material, np.concatenate(points)[:, order], np.concatenate(normals)[:, order], np.concatenate(uvs), triangles)
    kit.write(MODELS / f"{name}.glb", name)


def star():
    """The star the light comes from: a disc too bright to look at."""
    kit = Kit(seed=1)
    kit.lathe("star", (0, -1.4, 0), Y, [(1.4 - 1.4 * np.cos(a), 1.4 * np.sin(a)) for a in np.linspace(0, np.pi, 13)], 24)
    kit.write(MODELS / "local-star.glb", "local-star")


def stanchion():
    kit = Kit(seed=19, pixels=256)
    h = hold.HEIGHT
    kit.box("yellow", (0, 0, 0), (0.05, h, 0.30), None, 0.008, STEEL)
    for z in (-0.15, 0.15):
        kit.box("yellow", (0, 0, z), (0.30, h, 0.035), None, 0.008, STEEL)
    for y in (-h / 2 + 0.02, h / 2 - 0.02):
        kit.box("gunmetal", (0, y, 0), (0.48, 0.04, 0.48), None, 0.01, STEEL)
    for y in np.arange(-h / 2 + 0.35, h / 2 - 0.2, 0.5):
        for x in (-0.09, 0.09):
            for z in (-0.169, 0.169):
                kit.lathe(STEEL, (x, y, z), Z * np.sign(z), [(0, 0.016), (0.01, 0.014), (0.012, 0)], 6)
    kit.write(MODELS / "stanchion.glb", "stanchion")


def canister():
    """Salvage: a sealed flask banded orange, its light still green."""
    kit = Kit(seed=21, texel=0.6, pixels=512)
    kit.lathe("cream", (0, -0.3, 0), Y, [(0, 0), (0, 0.15), (0.02, 0.18), (0.06, 0.2), (0.54, 0.2), (0.58, 0.18), (0.6, 0.12), (0.6, 0)], 32)
    for y in (-0.21, 0.15):
        kit.rod("orange", (0, y, 0), (0, y + 0.06, 0), 0.212, segments=32)
    kit.rod("gunmetal", (0, 0.3, 0), (0, 0.36, 0), 0.12, segments=24)
    kit.tube(STEEL, [(-0.08, 0.35, 0), (-0.08, 0.44, 0), (0.08, 0.44, 0), (0.08, 0.35, 0)], 0.012, bend=0.03)
    for i in range(4):
        a = np.pi / 2 * i
        kit.box("gunmetal", (np.cos(a) * 0.2, -0.03, np.sin(a) * 0.2), (0.05, 0.34, 0.03), turn(Y, 90 - np.degrees(a)), 0.006, STEEL)
    face = Face(kit, (-0.05, -0.08, 0.215), X, Y)
    face.block("charcoal", 0, 0, 0.1, 0.16, -0.02, 0.006, 0.006, STEEL)
    face.block("led-green", 0.03, 0.09, 0.04, 0.04, 0.0, 0.009, 0.002)
    kit.write(MODELS / "salvage-flask.glb", "salvage-flask")


def oxygen():
    kit = Kit(seed=23, texel=0.5, pixels=256)
    kit.lathe("green", (0, -0.21, 0), Y, [(0, 0), (0, 0.07), (0.02, 0.1), (0.05, 0.11), (0.33, 0.11), (0.38, 0.085), (0.42, 0.035), (0.42, 0)], 28)
    kit.rod("white", (0, 0.0, 0), (0, 0.08, 0), 0.1125, segments=28, bevel=0.002)
    kit.rod("led-green", (0, 0.034, 0), (0, 0.046, 0), 0.1155, segments=28, bevel=0.002)
    kit.rod("brass", (0, 0.20, 0), (0, 0.29, 0), 0.026, segments=16)
    kit.rod("brass", (0, 0.255, 0), (0.075, 0.255, 0), 0.013, segments=12)
    kit.lathe("red", (0, 0.29, 0), Y, [(0, 0), (0, 0.04), (0.006, 0.046), (0.018, 0.046), (0.024, 0.04), (0.024, 0)], 12)
    for a in (0, 120, 240):
        d = np.array([np.cos(np.radians(a)), 0, np.sin(np.radians(a))])
        kit.tube("gunmetal", [d * 0.07 + Y * 0.17, d * 0.075 + Y * 0.33, d * 0.02 + Y * 0.345], 0.007, bend=0.04)
    kit.rod("rubber", (0, -0.212, 0), (0, -0.16, 0), 0.114, segments=28)
    kit.write(MODELS / "oxygen-bottle.glb", "oxygen-bottle")


def torn_plate():
    """A hull plate bent across its middle, ribs still riveted to its back."""
    kit = Kit(seed=31, pixels=512)
    for side, material, angle in ((-1, "white", 12), (1, "rusted", -12)):
        spin = turn(Z, angle)
        centre = np.array([side * 0.38, 0.05, 0.0])
        kit.box(material, centre + spin @ Y * 0.012, (0.8, 0.012, 1.0), spin, 0.003, STEEL)
        kit.box("rusted-dark", centre, (0.78, 0.012, 0.97), spin, 0.002, STEEL)
        for z in (-0.35, 0.0, 0.35):
            kit.box("gunmetal", centre + spin @ np.array([0, -0.03, z]), (0.76, 0.05, 0.018), spin, 0.003, STEEL)
            kit.box("gunmetal", centre + spin @ np.array([0, -0.052, z]), (0.76, 0.008, 0.06), spin, 0.003, STEEL)
        for x in np.arange(-0.34, 0.36, 0.115):
            for z in (-0.46, 0.46):
                kit.lathe(STEEL, centre + spin @ np.array([x, 0.018, z]), spin @ Y, [(0, 0.009), (0.005, 0.007), (0.006, 0)], 6)
    for i in range(9):
        z = -0.45 + i * 0.112
        kit.box("rusted", (0.76, -0.03 + 0.02 * (i % 3), z), (0.10 + 0.05 * (i % 2), 0.008, 0.09), turn((0.3, 0.2, 1), -20 - 9 * (i % 4)), 0.002, STEEL)
    spin = turn(Z, 12)
    face = Face(kit, np.array([-0.38, 0.05, 0]) + spin @ np.array([-0.34, 0.0185, 0.36]), spin @ X, -Z)
    face.sign("nostep", 0.05, 0.12, 0.55, 0.0006)
    kit.tube("cable-orange", [(-0.2, 0.0, -0.35), (0.1, -0.12, -0.3), (0.3, -0.2, -0.1), (0.35, -0.12, 0.1)], 0.008, bend=0.15, steps=8)
    kit.write(MODELS / "torn-plate.glb", "torn-plate")


def truss():
    kit = Kit(seed=37, pixels=512)
    length, bays = 3.0, 5
    for z in (-0.3, 0.3):
        kit.rod("rusted", (-length / 2, 0, z), (length / 2, 0, z), 0.055, segments=18, bevel=0.01)
        for x in (-length / 2 + 0.02, length / 2 - 0.08):
            kit.rod("gunmetal", (x, 0, z), (x + 0.06, 0, z), 0.075, segments=18)
    bay = length / bays
    for i in range(bays + 1):
        x = -length / 2 + bay * i
        x = min(max(x, -length / 2 + 0.06), length / 2 - 0.06)
        kit.rod("rusted-dark", (x, 0, -0.3), (x, 0, 0.3), 0.03, segments=14)
        for z in (-0.3, 0.3):
            kit.box("gunmetal", (x, 0, z), (0.13, 0.13, 0.13), None, 0.02, STEEL)
    for i in range(bays):
        s = 1 if i % 2 else -1
        kit.rod("rusted-dark", (-length / 2 + bay * i, 0, -0.3 * s), (-length / 2 + bay * (i + 1), 0, 0.3 * s), 0.022, segments=12)
    kit.tube("rubber", [(-1.2, 0.07, -0.3), (0.0, 0.08, -0.32), (0.9, 0.075, -0.3), (1.2, 0.2, -0.1)], 0.013, bend=0.2, steps=8)
    kit.write(MODELS / "truss.glb", "truss")


def derelict():
    """A survey module broken off its ship: eight-sided, one end torn away."""
    kit = Kit(seed=41, pixels=512)
    rng = kit.rng
    length, radius, sides = shapes.WRECK_LENGTH, shapes.WRECK_RADIUS, shapes.WRECK_SIDES
    step = 360 / sides
    wide = 2 * radius * np.tan(np.radians(step / 2))
    segments, segment = 4, length / 4
    gone = {(1, 3), (2, 3), (5, 3), (6, 3), (2, 2)}
    for s in range(sides):
        spin = turn(X, s * step)
        up, across = spin @ Y, spin @ Z
        # Outside looks out along `up`, inside looks back along it.
        for k in range(segments):
            x = -length / 2 + segment * k
            if (s, k) in gone:
                continue
            tilt = turn(across, float(rng.uniform(-6, 9))) if k == 3 else np.eye(3)
            base = up * (radius + 0.06) + X * x - across * -wide / 2
            face = Face(kit, base, tilt @ X, -across)
            rows = 2
            for j in range(rows):
                material = ("white", "white", "rusted", "slate", "rusted-dark")[int(rng.integers(5))]
                n = 1 + int(rng.random() < 0.5)
                for i in range(n):
                    proud = float(rng.uniform(0.0, 0.02))
                    face.block(material, segment / n * i + 0.006, wide / rows * j + 0.006, segment / n - 0.012, wide / rows - 0.012, -0.05, proud, 0.006, STEEL)
                    face.bolts(segment / n * i, wide / rows * j, segment / n, wide / rows, proud, 0.05, 0.010)
            inner = Face(kit, up * (radius - 0.06) + X * x + across * -wide / 2, tilt @ X, across)
            inner.block("soot", 0.0, 0.05, segment, wide - 0.1, -0.05, -0.02, 0)
            pick = rng.random()
            if pick < 0.35:
                inner.block("soot", 0.1, 0.1, segment - 0.2, wide - 0.2, -0.06, -0.05, 0)
                rooms.conduit(inner, 0.05, 0.4, segment - 0.1, 5, 0.03)
            else:
                rooms.inset_panel(inner, 0.05, 0.08, segment - 0.1, wide - 0.16, ("rusted", "cream", "green")[int(rng.integers(3))])
        for k in range(segments + 1):
            x = -length / 2 + segment * k
            if k == segments and s in (1, 2, 5, 6):
                continue
            ring = radius - 0.1
            kit.box("slate", up * ring + X * x, (0.12, 0.2, wide * 0.98), spin, 0.012, STEEL)
            kit.box("slate", up * (ring - 0.1) + X * x, (0.24, 0.03, wide * 0.92), spin, 0.008, STEEL)
        corner = turn(X, (s + 0.5) * step) @ Y * (radius / np.cos(np.radians(step / 2)) - 0.06)
        end = length / 2 + (0.0 if s in (1, 5) else float(rng.uniform(0.1, 0.9)))
        kit.rod("rusted-dark", corner - X * length / 2, corner + X * end, 0.06, segments=12)
    # The near end: a bulkhead, its hatch shut and striped.
    back = Face(kit, (-length / 2 - 0.02, -radius, -radius), Z, Y)
    for s in range(sides):
        a, b = turn(X, (s - 0.5) * step) @ Y * radius * 1.06, turn(X, (s + 0.5) * step) @ Y * radius * 1.06
        at = np.array([-length / 2 - 0.05, 0, 0])
        kit._facing("slate" if s % 2 else "cream", [(at, -X), (at + a, -X), (at + b, -X)], -X, a)
        kit.rod(STEEL, at + a, at + b, 0.03, segments=10)
        kit.rod("slate", at + a * 0.42, at + a * 0.98, 0.05, segments=12)
        inside = np.array([-length / 2 + 0.05, 0, 0])
        kit._facing("rusted", [(inside, X), (inside + a, X), (inside + b, X)], X, a)
    kit.rod("hazard", (-length / 2 - 0.16, 0, 0), (-length / 2 - 0.04, 0, 0), 0.98, segments=48)
    kit.rod("gunmetal", (-length / 2 - 0.2, 0, 0), (-length / 2 - 0.05, 0, 0), 0.78, segments=48)
    kit.rod("slate", (-length / 2 - 0.23, 0, 0), (-length / 2 - 0.1, 0, 0), 0.66, segments=48)
    kit.rod(STEEL, (-length / 2 - 0.3, 0, 0), (-length / 2 - 0.2, 0, 0), 0.05)
    wheel = [np.array([-length / 2 - 0.29, np.cos(a) * 0.28, np.sin(a) * 0.28]) for a in np.linspace(0, 2 * np.pi, 33)]
    kit.tube("red", wheel, 0.02, bend=0, segments=12, steps=1)
    for a in (0, 60, 120):
        d = np.array([0, np.cos(np.radians(a)), np.sin(np.radians(a))]) * 0.28
        kit.rod("red", np.array([-length / 2 - 0.29, 0, 0]) - d, np.array([-length / 2 - 0.29, 0, 0]) + d, 0.014)
    # Torn metal and cable round the open end, and the lamp still burning.
    for i in range(46):
        a = float(rng.uniform(0, 360))
        out = turn(X, a) @ Y
        reach = float(rng.uniform(0.15, 1.0))
        kit.box(("rusted", "rusted-dark", "gunmetal", "white")[i % 4], out * radius * float(rng.uniform(0.94, 1.05)) + X * (length / 2 + reach / 2 - 0.35),
                (reach, 0.02, float(rng.uniform(0.1, 0.55))), turn(rng.normal(size=3), float(rng.uniform(5, 38))) @ turn(X, a), 0.003, STEEL)
    for i in range(12):
        a = float(rng.uniform(0, 360))
        p = turn(X, a) @ Y * (radius - 0.2) + X * (length / 2 - 0.3)
        way = X * 0.4 + rng.normal(size=3) * 0.25
        kit.tube(("rubber", "cable-orange", "copper", STEEL)[i % 4], [p, p + way, p + way * 1.6 + rng.normal(size=3) * 0.4], 0.016, bend=0.2, steps=6)
    kit.box("gunmetal", (0.5, -radius + 0.33, 0), (0.7, 0.08, 0.28), None, 0.015, STEEL)
    kit.box("led-red", (0.5, -radius + 0.37, 0), (0.56, 0.05, 0.16), None, 0.012)
    for x in (-2.4, 1.8):
        kit.box("orange", (x, -radius + 0.5, 1.0), (0.7, 0.5, 0.5), turn(Y, 12), 0.02, STEEL)
    kit.write(MODELS / "derelict.glb", "derelict")


def soft(kit, material, centre, size, rotation=None):
    """Padded cloth: a box rounded all over."""
    centre, half = np.asarray(centre, float), np.asarray(size, float) / 2
    spin = np.eye(3) if rotation is None else rotation
    n, m = 22, 14
    u, v = np.linspace(0, 2 * np.pi, n + 1), np.linspace(0, np.pi, m + 1)
    uu, vv = np.meshgrid(u, v)

    def power(x, e):
        return np.sign(x) * np.abs(x) ** e

    e = 0.42
    p = np.stack([power(np.sin(vv), e) * power(np.cos(uu), e), power(np.cos(vv), e), power(np.sin(vv), e) * power(np.sin(uu), e)], -1)
    q = 2 / e
    normal = np.sign(p) * np.abs(p) ** (q - 1) / half
    normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-9)
    scale = 1 / kit.metres(material)
    girth = 2 * (half[0] + half[2]) * 2
    uvs = np.stack([uu / (2 * np.pi) * girth * scale, (1 - p[..., 1]) * half[1] * scale], -1)
    points = (p * half).reshape(-1, 3) @ spin.T + centre
    w = n + 1
    triangles = [t for j in range(m) for i in range(n) for t in ((j * w + i, j * w + i + 1, (j + 1) * w + i + 1), (j * w + i, (j + 1) * w + i + 1, (j + 1) * w + i))]
    kit.add(material, points, normal.reshape(-1, 3) @ spin.T, uvs.reshape(-1, 2), triangles)


def sleeve(kit, material, a, b, r0, r1, folds=5, segments=26):
    """A sleeve or a trouser leg, gathered into soft folds."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    length = np.linalg.norm(b - a)
    rows = folds * 6 + 1
    t = np.linspace(0, 1, rows)
    swell = 1 + 0.055 * np.cos(t * folds * 2 * np.pi)
    radius = (r0 + (r1 - r0) * t) * swell
    profile = [(0, 0)] + [(float(x * length), float(r)) for x, r in zip(t, radius)] + [(length, 0)]
    # Smooth along its length: average the normals the lathe would facet.
    axis = (b - a) / length
    side = np.cross(axis, Y if abs(axis[1]) < 0.9 else X)
    side /= np.linalg.norm(side)
    other = np.cross(axis, side)
    turns = np.linspace(0, 2 * np.pi, segments + 1)
    spokes = np.outer(np.cos(turns), side) + np.outer(np.sin(turns), other)
    slope = np.gradient(radius, t * length)
    points, normals, uvs = [], [], []
    scale = 1 / kit.metres(material)
    for i in range(rows):
        points.append(a + axis * t[i] * length + spokes * radius[i])
        n = spokes - axis * slope[i]
        normals.append(n / np.linalg.norm(n, axis=1, keepdims=True))
        uvs.append(np.stack([turns * r0 * scale, np.full(segments + 1, t[i] * length * scale)], 1))
    w = segments + 1
    triangles = [q for j in range(rows - 1) for i in range(segments) for q in ((j * w + i, j * w + i + 1, (j + 1) * w + i + 1), (j * w + i, (j + 1) * w + i + 1, (j + 1) * w + i))]
    triangles = np.array(triangles)
    p = np.concatenate(points)
    c = np.cross(p[triangles[0, 1]] - p[triangles[0, 0]], p[triangles[0, 2]] - p[triangles[0, 0]])
    if np.dot(c, np.concatenate(normals)[triangles[0, 0]]) < 0:
        triangles = triangles[:, ::-1]
    kit.add(material, p, np.concatenate(normals), np.concatenate(uvs), triangles)
    del profile


def glove(kit, at, spin=np.eye(3), mirror=1):
    """A heavy glove, half closed; its fingers run along -Z and curl down."""
    def place(p):
        return at + spin @ (np.array(p) * (mirror, 1, 1))
    soft(kit, "rubber", place((0, 0, 0.0)), (0.105, 0.062, 0.12), spin)
    soft(kit, "charcoal", place((0, 0.022, 0.005)), (0.085, 0.03, 0.085), spin)
    for i in range(4):
        x = -0.038 + i * 0.0255
        long = (0.040, 0.046, 0.043, 0.034)[i]
        a, b, c = (x, 0.004, -0.052), (x, 0.002, -0.056 - long), (x, -0.028, -0.066 - long * 1.35)
        d = (x, -0.056, -0.052 - long * 1.1)
        kit.tube("rubber", [place(a), place(b), place(c), place(d)], 0.0132, bend=0.014, segments=14)
        soft(kit, "rubber", place(d), (0.027, 0.03, 0.027), spin)
        soft(kit, "charcoal", place((x, 0.012, -0.075)), (0.021, 0.014, 0.028), spin)
    kit.tube("rubber", [place((0.045, -0.006, 0.02)), place((0.072, -0.018, -0.02)), place((0.056, -0.034, -0.062))], 0.0150, bend=0.03, segments=14)
    soft(kit, "rubber", place((0.056, -0.034, -0.062)), (0.031, 0.031, 0.034), spin)


def forearm():
    """The diver's left forearm, held up in view; its -Z runs elbow to glove."""
    kit = Kit(seed=43, texel=0.55, pixels=512)
    sleeve(kit, "suit", (0, 0, 0.42), (0, 0, -0.085), 0.082, 0.060, 7)
    kit.rod("gunmetal", (0, 0, -0.075), (0, 0, -0.105), 0.061, segments=32, bevel=0.005)
    kit.rod("red", (0, 0, -0.088), (0, 0, -0.095), 0.0625, segments=32, bevel=0.001)
    for a in range(0, 360, 60):
        d = turn(Z, a) @ X
        kit.box(STEEL, d * 0.062 + Z * -0.083, (0.008, 0.014, 0.012), turn(Z, a), 0.002)
    glove(kit, np.array([0, -0.002, -0.165]))
    # The wrist computer, strapped over the sleeve: its glass is where the
    # words are, which lie just above it.
    kit.box("charcoal", (0, 0.068, 0.02), (0.132, 0.028, 0.172), None, 0.009, STEEL)
    kit.box("gunmetal", (0, 0.080, 0.02), (0.122, 0.010, 0.160), None, 0.004, STEEL)
    kit.box("glass-black", (0, 0.0855, 0.02), (0.108, 0.006, 0.138), None, 0.002)
    for z in (-0.045, 0.085):
        kit.rod("webbing", (0, 0, z - 0.013), (0, 0, z + 0.013), 0.0815 if z > 0 else 0.0735, segments=32, bevel=0.002)
    for i in range(3):
        kit.rod("yellow" if i == 1 else "gunmetal", (0.066, 0.070, -0.02 + i * 0.035), (0.073, 0.070, -0.02 + i * 0.035), 0.007, segments=12)
    kit.tube("rubber", [(-0.06, 0.07, 0.08), (-0.085, 0.05, 0.14), (-0.084, 0.02, 0.24), (-0.08, 0.0, 0.36)], 0.0065, bend=0.05)
    kit.write(MODELS / "suit-forearm.glb", "suit-forearm")


def suit():
    """The diver below the eye. Its origin is the neck and it faces -Z."""
    kit = Kit(seed=47, texel=0.8, pixels=512)
    kit.rod("gunmetal", (0, -0.09, 0), (0, -0.045, 0), 0.165, segments=36)
    kit.rod("red", (0, -0.078, 0), (0, -0.068, 0), 0.1665, segments=36, bevel=0.002)
    soft(kit, "suit", (0, -0.34, 0.0), (0.46, 0.56, 0.31))
    soft(kit, "suit", (0, -0.60, 0.0), (0.40, 0.24, 0.29))
    soft(kit, "suit", (0, -0.75, 0.0), (0.40, 0.22, 0.28))
    # The chest pack: valves, hoses, a light.
    chest = Face(kit, (-0.15, -0.38, -0.155), X, Y)
    chest = Face(kit, (0.15, -0.38, -0.155), -X, Y)
    chest.block("cream", 0, 0, 0.30, 0.20, -0.05, 0.045, 0.02, STEEL)
    chest.bolts(0, 0, 0.3, 0.2, 0.044, 0.022, 0.006)
    chest.rod("gunmetal", (0.08, 0.07, 0.04), (0.08, 0.07, 0.07), 0.034, segments=24)
    chest.rod("red", (0.08, 0.07, 0.065), (0.08, 0.07, 0.078), 0.026, segments=8)
    chest.block("glass-black", 0.15, 0.10, 0.11, 0.06, 0.04, 0.048, 0.003)
    chest.block("led-teal", 0.16, 0.115, 0.06, 0.008, 0.047, 0.0495, 0.001)
    chest.block("led-teal", 0.16, 0.135, 0.035, 0.008, 0.047, 0.0495, 0.001)
    for u in (0.16, 0.19, 0.22):
        chest.block("yellow" if u < 0.17 else "gunmetal", u, 0.045, 0.02, 0.025, 0.04, 0.058, 0.003, STEEL)
    for s in (-1, 1):
        kit.tube("rubber", [(s * 0.10, -0.33, -0.19), (s * 0.13, -0.42, -0.24), (s * 0.24, -0.40, -0.12), (s * 0.23, -0.30, 0.12)], 0.016, bend=0.08)
        # Straps over the shoulders.
        kit.tube("webbing", [(s * 0.13, -0.40, -0.165), (s * 0.14, -0.13, -0.15), (s * 0.14, -0.085, 0.0), (s * 0.14, -0.14, 0.15)], 0.017, bend=0.06)
    kit.box("webbing", (0, -0.615, 0), (0.425, 0.045, 0.315), None, 0.02)
    kit.box("gunmetal", (0, -0.615, -0.16), (0.075, 0.055, 0.018), None, 0.006, STEEL)
    for x in (-0.15, 0.15):
        soft(kit, "charcoal", (x, -0.66, -0.13), (0.10, 0.12, 0.07))
    # The pack on the back.
    kit.box("cream", (0, -0.34, 0.24), (0.38, 0.54, 0.17), None, 0.035, STEEL)
    kit.box("slate", (0, -0.34, 0.33), (0.26, 0.40, 0.03), None, 0.012, STEEL)
    for x in (-0.13, 0.13):
        kit.rod("green", (x, -0.55, 0.34), (x, -0.12, 0.34), 0.052, segments=24, bevel=0.02)
        kit.rod("brass", (x, -0.12, 0.34), (x, -0.07, 0.34), 0.018)
    for s in (-1, 1):
        x = s * 0.115
        sleeve(kit, "suit", (x, -0.74, 0.0), (x, -1.24, -0.01), 0.115, 0.088, 6)
        soft(kit, "charcoal", (x, -1.25, -0.045), (0.155, 0.17, 0.13))
        sleeve(kit, "suit", (x, -1.24, 0.0), (x, -1.63, 0.0), 0.088, 0.078, 5)
        kit.rod("gunmetal", (x, -1.60, 0), (x, -1.635, 0), 0.082, segments=28)
        soft(kit, "charcoal", (x, -1.675, -0.035), (0.150, 0.13, 0.27))
        kit.box("rubber", (x, -1.735, -0.04), (0.152, 0.035, 0.285), None, 0.012)
        for z in (-0.10, -0.03, 0.04):
            kit.box("webbing", (x, -1.655, z), (0.156, 0.09, 0.02), None, 0.006)
    # The right arm, hanging a little forward.
    soft(kit, "suit", (0.27, -0.17, 0.0), (0.19, 0.19, 0.21))
    sleeve(kit, "suit", (0.285, -0.18, 0.0), (0.315, -0.46, -0.01), 0.083, 0.070, 5)
    soft(kit, "charcoal", (0.318, -0.475, 0.02), (0.13, 0.12, 0.13))
    sleeve(kit, "suit", (0.315, -0.47, -0.01), (0.325, -0.71, -0.10), 0.070, 0.058, 5)
    kit.rod("gunmetal", (0.325, -0.70, -0.096), (0.327, -0.735, -0.109), 0.061, segments=28)
    glove(kit, np.array([0.33, -0.79, -0.13]), turn(X, -70) @ turn(Z, 80), -1)
    kit.write(MODELS / "suit.glb", "suit")


def thruster():
    """A shuttle's engine: its housing on a plate, the bell pointing along -Z."""
    kit = Kit(seed=53, texel=0.8, pixels=512)
    kit.box("slate", (0, 0, 0.43), (0.9, 0.9, 0.13), None, 0.03, STEEL)
    back = Face(kit, (0.45, -0.45, 0.365), -X, Y)
    back.bolts(0, 0, 0.9, 0.9, 0.0, 0.08, 0.03)
    kit.lathe("gunmetal", (0, 0, 0.38), -Z, [(0, 0.36), (0.06, 0.36), (0.08, 0.33), (0.30, 0.33), (0.33, 0.29), (0.40, 0.22), (0.44, 0.17), (0.47, 0.17)], 36)
    for z in (0.28, 0.13):
        kit.lathe("yellow" if z < 0.2 else STEEL, (0, 0, z + 0.025), -Z, [(0, 0.325), (0.004, 0.345), (0.046, 0.345), (0.05, 0.325)], 36)
    # The bell, blued and sooted by its own fire, and the dark inside it.
    bell = [(0.0, 0.17), (0.04, 0.165), (0.12, 0.215), (0.22, 0.27), (0.34, 0.32), (0.44, 0.345), (0.455, 0.345), (0.455, 0.33)]
    kit.lathe("copper", (0, 0, -0.06), -Z, bell[:4], 40)
    kit.lathe("gunmetal", (0, 0, -0.06), -Z, bell[3:], 40)
    kit.lathe("soot", (0, 0, -0.515), Z, [(0.0, 0.33), (0.12, 0.30), (0.26, 0.24), (0.40, 0.13), (0.41, 0.0)], 32)
    for t in (0.16, 0.30):
        r = float(np.interp(t, [a for a, _ in bell], [b for _, b in bell]))
        kit.lathe(STEEL, (0, 0, -0.05 - t), -Z, [(0, r - 0.01), (0.004, r + 0.014), (0.02, r + 0.018), (0.024, r)], 40)
    # Propellant lines round the outside, and a gimbal's two struts.
    for side in (-1, 1):
        kit.tube("copper", [(side * 0.30, 0.30, 0.36), (side * 0.34, 0.24, 0.16), (side * 0.24, 0.14, -0.04), (side * 0.17, 0.08, -0.1)], 0.022, bend=0.06)
        kit.tube("rubber", [(side * 0.32, -0.28, 0.36), (side * 0.38, -0.2, 0.2), (side * 0.31, -0.1, 0.05)], 0.018, bend=0.06)
        kit.rod(STEEL, (side * 0.38, 0, 0.36), (side * 0.27, 0, -0.22), 0.02, segments=14)
    kit.write(MODELS / "thruster.glb", "thruster")


def seat():
    """The pilot's seat, facing -Z, with a lit console before it."""
    kit = Kit(seed=59, texel=0.6, pixels=512)
    kit.rod(STEEL, (0, 0, 0), (0, 0.2, 0), 0.07, segments=20)
    kit.box("gunmetal", (0, 0.015, 0), (0.4, 0.03, 0.4), None, 0.008, STEEL)
    kit.box("slate", (0, 0.2, 0), (0.6, 0.06, 0.6), None, 0.018, STEEL)
    kit.box("blanket", (0, 0.275, 0), (0.52, 0.1, 0.52), None, 0.035)
    lean = turn(X, 8)
    kit.box("slate", (0, 0.74, 0.33), (0.6, 0.92, 0.05), lean, 0.018, STEEL)
    for y, h in ((0.55, 0.36), (0.92, 0.32)):
        kit.box("blanket", (0, y, 0.275 + (y - 0.74) * 0.14), (0.5, h, 0.08), lean, 0.032)
    kit.box("blanket", (0, 1.24, 0.375), (0.3, 0.2, 0.09), lean, 0.035)
    for side in (-1, 1):
        kit.box("rubber", (side * 0.34, 0.5, 0.0), (0.08, 0.05, 0.4), None, 0.018)
        kit.rod(STEEL, (side * 0.34, 0.2, 0.12), (side * 0.34, 0.48, 0.12), 0.016, segments=12)
        kit.tube("webbing", [(side * 0.14, 1.1, 0.27), (side * 0.13, 0.8, 0.20), (side * 0.04, 0.42, 0.16)], 0.016, bend=0.1, segments=8)
    kit.rod("rubber", (0.34, 0.52, -0.13), (0.34, 0.66, -0.15), 0.024, segments=14)
    kit.box("red", (0.34, 0.672, -0.151), (0.03, 0.012, 0.03), None, 0.004)
    # The console, leaning towards whoever sits here.
    kit.rod("gunmetal", (0, 0, -0.72), (0, 0.55, -0.7), 0.05, segments=16)
    tilt = turn(X, -25)
    kit.box("slate", (0, 0.7, -0.68), (0.92, 0.52, 0.1), tilt, 0.03, STEEL)
    face = Face(kit, np.array([-0.46, 0.7, -0.68]) + tilt @ np.array([0, -0.26, 0.05]), X, tilt @ Y)
    face.display(0, 0.06, 0.13, 0.38, 0.31, 0.006)
    face.display(1, 0.49, 0.13, 0.37, 0.31, 0.006)
    for i in range(9):
        face.block(("led-amber", "led-teal", "led-green")[i % 3], 0.09 + i * 0.088, 0.045, 0.045, 0.035, 0.0, 0.012, 0.004)
    kit.write(MODELS / "seat.glb", "seat")


if __name__ == "__main__":
    thruster()
    seat()
    door()
    crate()
    grab_bar("grab-bar", 0.7)
    grab_bar("grab-rail", hold.HATCH_Z[1] - hold.HATCH_Z[0])
    keypad()
    beacon()
    rope("guide-rope", "cable-yellow", 20, 6.0)
    rope("service-cable", "rubber", 9, 5.0)
    rope("tether-rope", "cable-orange", 3, 0.6, axis=2, steps=18)
    star()
    stanchion()
    canister()
    oxygen()
    torn_plate()
    truss()
    derelict()
    forearm()
    suit()
