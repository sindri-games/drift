"""The pieces a DRIFT room is built from: ribs, wall bays, deck and overhead.

Every function takes a `Face` and fills part of it. A wall's own plane is where
its collider is, so a panel stands a centimetre or two proud of it and
everything dug into the wall is only seen, never felt."""
import numpy as np

from kit import STEEL, turn

RIB = 0.13          # how wide a rib is
PROUD = 0.075       # and how far it stands into the room


def rib(face, u, height, material="slate", low=0.0, bolts=True):
    """An upright frame at `u`: a web, two flanges, bolts and a gusset at the head."""
    w = RIB
    face.block(material, u - w / 2, low, w, height - low, -0.09, PROUD - 0.02, 0.008, STEEL)
    for side in (-1, 1):
        face.block(material, u + side * (w / 2 - 0.018) - 0.018, low, 0.036, height - low, PROUD - 0.03, PROUD, 0.005, STEEL)
    if bolts:
        for v in np.arange(low + 0.16, height - 0.1, 0.32):
            face.bolt(u, v, PROUD - 0.02, 0.013)


def beam(face, v, width, material="slate", u=0.0):
    """The same section lying along `u`, for the overhead."""
    w = RIB
    face.block(material, u, v - w / 2, width, w, -0.09, PROUD - 0.02, 0.008, STEEL)
    for side in (-1, 1):
        face.block(material, u, v + side * (w / 2 - 0.018) - 0.018, width, 0.036, PROUD - 0.03, PROUD, 0.005, STEEL)


def panel(face, u, v, w, h, material="white", proud=0.014, gap=0.007, bolts=True, bevel=0.007, edge=None):
    """A plate with a dark seam round it. Some edges have lost their paint."""
    if edge is None and face.rng.random() < 0.45:
        edge = STEEL
    face.block(material, u + gap, v + gap, w - 2 * gap, h - 2 * gap, -0.03, proud, bevel, edge)
    if bolts and w > 0.2 and h > 0.2:
        face.bolts(u + gap, v + gap, w - 2 * gap, h - 2 * gap, proud - 0.001, 0.032, 0.008)


def inset_panel(face, u, v, w, h, material="white", inner=None):
    """A pressed plate: a rim standing round a field set back from it."""
    rim = 0.055
    panel(face, u, v, w, h, material, 0.006, bolts=False)
    for a, b, c, d in ((u, v, w, rim), (u, v + h - rim, w, rim), (u, v + rim, rim, h - 2 * rim), (u + w - rim, v + rim, rim, h - 2 * rim)):
        face.block(material, a + 0.007, b + 0.007 * (d > rim or b == v), c - 0.014, d - 0.007, 0.0, 0.021, 0.007)
    if inner:
        face.block(inner, u + rim + 0.02, v + rim + 0.02, w - 2 * rim - 0.04, h - 2 * rim - 0.04, 0.0, 0.015, 0.008, STEEL)
    face.bolts(u, v, w, h, 0.0205, 0.03, 0.009)


def louvre(face, u, v, w, h, material="slate"):
    """An air vent: slats over a dark duct, in a frame."""
    face.block("void", u + 0.01, v + 0.01, w - 0.02, h - 0.02, -0.09, -0.075, 0)
    rim = 0.035
    for a, b, c, d in ((u, v, w, rim), (u, v + h - rim, w, rim), (u, v, rim, h), (u + w - rim, v, rim, h)):
        face.block(material, a, b, c, d, -0.06, 0.018, 0.006, STEEL)
    count = max(3, int((h - 2 * rim) / 0.055))
    step = (h - 2 * rim) / count
    for i in range(count):
        centre = face.at(u + w / 2, v + rim + step * (i + 0.5), -0.022)
        face.kit.box("gunmetal", centre, (w - 2 * rim, 0.05, 0.004), face.basis @ turn((1, 0, 0), 38), 0)
    face.bolts(u, v, w, h, 0.017, 0.0175, 0.007)


def hatch(face, u, v, w, h, material="white", sign=None):
    """An access door: hinges, two latches and a recess to pull it by."""
    panel(face, u, v, w, h, material, 0.006, bolts=False)
    face.block(material, u + 0.05, v + 0.05, w - 0.1, h - 0.1, 0.0, 0.026, 0.012, STEEL)
    for t in (0.22, 0.78):
        at = v + h * t
        face.rod(STEEL, (u + 0.045, at - 0.045, 0.024), (u + 0.045, at + 0.045, 0.024), 0.012, segments=10)
        face.block("gunmetal", u + 0.045, at - 0.03, 0.07, 0.06, 0.02, 0.031, 0.003)
    for t in (0.3, 0.7):
        at = v + h * t
        face.block("gunmetal", u + w - 0.13, at - 0.028, 0.07, 0.056, 0.02, 0.034, 0.005, STEEL)
        face.rod(STEEL, (u + w - 0.095, at, 0.03), (u + w - 0.095, at, 0.046), 0.017, segments=12)
        face.block(STEEL, u + w - 0.102, at - 0.028, 0.014, 0.056, 0.042, 0.052, 0.003)
    if sign:
        face.sign(sign, u + 0.12, v + h * 0.44, min(w - 0.34, 0.34), 0.0275)


def lockers(face, u, v, w, h, count=2, material="slate"):
    each = w / count
    for i in range(count):
        a = u + i * each
        panel(face, a, v, each, h, material, 0.006, bolts=False)
        face.block(material, a + 0.02, v + 0.02, each - 0.04, h - 0.04, 0.0, 0.035, 0.012, STEEL)
        for k in range(4):
            face.block("void", a + 0.08, v + h - 0.12 - k * 0.032, each - 0.16, 0.013, 0.02, 0.0358, 0)
        face.block("gunmetal", a + each - 0.1, v + h * 0.42, 0.045, 0.15, 0.03, 0.044, 0.004, STEEL)
        face.block(STEEL, a + each - 0.09, v + h * 0.44, 0.022, 0.09, 0.04, 0.062, 0.006)


def services(face, u, v, w, h, busy=1.0):
    """Where a panel is missing: what runs behind every other one."""
    rng = face.rng
    face.block("void", u, v, w, h, -0.2, -0.19, 0)
    for a, b, c, d in ((u, v, w, 0.012), (u, v + h - 0.012, w, 0.012), (u, v, 0.012, h), (u + w - 0.012, v, 0.012, h)):
        face.block("charcoal", a, b, c, d, -0.2, 0.004, 0.003, STEEL)
    # Pipes across, clamped to two uprights.
    for x in (u + w * 0.2, u + w * 0.8):
        face.block("gunmetal", x - 0.02, v, 0.04, h, -0.18, -0.15, 0.003, STEEL)
    at = v + 0.07
    pipes = ("copper", STEEL, "white", "gunmetal", STEEL, "orange", "white", "gunmetal")
    while at < v + h - 0.05:
        r = float(rng.choice([0.012, 0.018, 0.026, 0.034]))
        what = pipes[int(rng.integers(len(pipes)))]
        face.rod(what, (u, at, -0.13 + r * 0.5), (u + w, at, -0.13 + r * 0.5), r, segments=12, bevel=0)
        for x in (u + w * 0.2, u + w * 0.8):
            face.rod("gunmetal", (x - 0.014, at, -0.13 + r * 0.5), (x + 0.014, at, -0.13 + r * 0.5), r + 0.004, segments=10, bevel=0)
        at += r * 2 + float(rng.uniform(0.02, 0.09)) / busy
    # A junction box, and cables that were once tied up.
    bw, bh = min(0.2, w * 0.35), min(0.16, h * 0.35)
    bu, bv = u + w * 0.48, v + h * 0.3
    face.block("slate", bu, bv, bw, bh, -0.12, -0.03, 0.006, STEEL)
    face.bolts(bu, bv, bw, bh, -0.031, 0.018, 0.006)
    for i, light in enumerate(("led-green", "led-amber", "led-red")):
        face.block(light, bu + 0.03 + i * 0.028, bv + bh - 0.04, 0.01, 0.01, -0.031, -0.027, 0.001)
    for i in range(int(4 * busy)):
        what = ("rubber", "cable-orange", "rubber", "cable-yellow")[i % 4]
        a = (bu + 0.03 + i * 0.035, bv, -0.07)
        side = u + (0.0 if i % 2 else w)
        b = (side, v + float(rng.uniform(0.05, 0.3)) * h, -0.09)
        middle = ((a[0] + b[0]) / 2, min(a[1], b[1]) - float(rng.uniform(0.02, 0.12)), float(rng.uniform(-0.05, 0.03)))
        face.tube(what, [a, middle, b], 0.0065, bend=0.2, segments=8, steps=8)


def rail(face, u, v, w, material="yellow", stand=0.055):
    """A grab rail on three standoffs."""
    face.rod(material, (u, v, stand), (u + w, v, stand), 0.015, segments=14)
    for t in (0.06, 0.5, 0.94):
        x = u + w * t
        face.rod("gunmetal", (x, v, 0.0), (x, v, stand), 0.009, segments=10)
        face.rod("gunmetal", (x, v, 0.0), (x, v, 0.018), 0.024, segments=12)


def conduit(face, u, v, w, rows=3, radius=0.014):
    """Pipes running along the wall in saddles."""
    mixes = ("gunmetal", "white", "copper", "rubber", "orange")
    for i in range(rows):
        at = v + i * radius * 2.8
        face.rod(mixes[(i + int(u * 7)) % len(mixes)], (u, at, radius + 0.012), (u + w, at, radius + 0.012), radius, segments=12, bevel=0)
    x = u + 0.15
    while x < u + w - 0.05:
        face.block("gunmetal", x, v - radius * 1.6, 0.03, (rows - 1) * radius * 2.8 + radius * 3.2, 0.0, radius * 2 + 0.018, 0.003, STEEL)
        x += 0.55


def kick(face, u, w, material="slate", height=0.52):
    """The foot of a wall, where boots land."""
    face.block("void", u, 0, w, height, -0.05, -0.035, 0)
    count = max(1, round(w / 0.95))
    for i in range(count):
        a = u + w / count * i
        if face.rng.random() < 0.22:
            louvre(face, a + 0.01, 0.12, w / count - 0.02, height - 0.16)
            panel(face, a, 0.0, w / count, 0.12, material, bolts=False)
        else:
            panel(face, a, 0.0, w / count, height, material)
    face.block("rubber", u, height + 0.004, w, 0.05, -0.02, 0.03, 0.012)


def wall_bay(face, u, w, height, kind="plain", upper="white", lower="slate"):
    """One stretch of wall between two ribs."""
    face.block("void", u, 0, w, height, -0.215 if kind == "open" else -0.05, -0.21 if kind == "open" else -0.035, 0)
    kick(face, u, w, lower)
    top = height - 0.30
    base = 0.58
    tall = top - base
    if kind == "plain":
        split = face.rng.choice([0.0, 0.5, 0.36])
        if split:
            inset_panel(face, u, base, w * split, tall, upper)
            inset_panel(face, u + w * split, base, w * (1 - split), tall, upper)
        else:
            inset_panel(face, u, base, w, tall, upper)
    elif kind == "hatch":
        hatch(face, u, base, w * 0.55, tall, upper, "small")
        inset_panel(face, u + w * 0.55, base, w * 0.45, tall * 0.62, upper)
        louvre(face, u + w * 0.55 + 0.01, base + tall * 0.62 + 0.01, w * 0.45 - 0.02, tall * 0.38 - 0.02)
    elif kind == "open":
        side = w * 0.34
        inset_panel(face, u, base, side, tall, upper)
        services(face, u + side, base, w - side, tall)
    elif kind == "lockers":
        lockers(face, u, base, w, tall, max(2, round(w / 0.5)), lower)
    elif kind == "vents":
        inset_panel(face, u, base, w, tall * 0.55, upper)
        louvre(face, u + 0.01, base + tall * 0.55 + 0.01, w * 0.5 - 0.02, tall * 0.45 - 0.02)
        hatch(face, u + w * 0.5, base + tall * 0.55, w * 0.5, tall * 0.45, upper)
    elif kind == "screens":
        inset_panel(face, u, base, w, tall, lower)
        wide = min(0.5, w * 0.42)
        face.display(1, u + w * 0.05 + 0.03, base + tall * 0.42, wide, wide * 0.78, 0.045)
        face.display(2, u + w * 0.53, base + tall * 0.42, wide, wide * 0.78, 0.045)
        face.display(3, u + w * 0.05 + 0.03, base + tall * 0.12, wide, wide * 0.42, 0.045)
        face.block("charcoal", u + w * 0.53, base + tall * 0.1, wide, wide * 0.45, 0.0, 0.07, 0.01, STEEL)
    # The head of the wall carries what the room runs on.
    face.block(lower, u, top + 0.004, w, height - top - 0.004, -0.03, 0.006, 0.004)
    conduit(face, u, top + 0.07, w)


def window(face, u, v, w, h, corner=0.12, deep=0.30):
    """A rounded port through the wall: a bolted ring, a gasket and a tunnel."""
    def loop(grow, n):
        points = []
        r = corner + grow
        for cu, cv, start in ((u + w - corner, v + h - corner, 0), (u + corner, v + h - corner, 90),
                              (u + corner, v + corner, 180), (u + w - corner, v + corner, 270)):
            for k in range(7):
                a = np.radians(start + 15 * k)
                points.append(face.at(cu + r * np.cos(a), cv + r * np.sin(a), n))
        return points

    kit = face.kit
    centre = face.at(u + w / 2, v + h / 2, 0)

    def wall(material, front, back, inward):
        for i in range(len(front)):
            j = (i + 1) % len(front)
            middle = (front[i] + front[j]) / 2
            away = (centre - middle) if inward else (middle - centre)
            away = away - face.out * np.dot(away, face.out)
            away = away / np.linalg.norm(away)
            quad = [(front[i], away), (front[j], away), (back[j], away), (back[i], away)]
            kit._facing(material, quad, away, front[j] - front[i])

    kit.ring("gunmetal", loop(0.10, 0.045), loop(0.022, 0.045), face.out)
    wall("gunmetal", loop(0.10, 0.045), loop(0.10, -0.03), False)
    wall(STEEL, loop(0.022, 0.045), loop(0.022, 0.02), True)
    kit.ring("rubber", loop(0.022, 0.02), loop(0.0, 0.02), face.out)
    wall("charcoal", loop(0.0, 0.02), loop(0.0, -deep), True)
    for i, p in enumerate(loop(0.06, 0.045)):
        if i % 2 == 0:
            a = np.array([np.dot(p - face.origin, face.right), np.dot(p - face.origin, face.up)])
            face.bolt(a[0], a[1], 0.044, 0.011)


def window_bay(face, u, w, height, at, size, upper="white", lower="slate"):
    """A bay with a port in it: the panels round the hole, and nothing behind."""
    kick(face, u, w, lower)
    top, base = height - 0.30, 0.58
    (a, b), (pw, ph) = at, size
    edge = 0.085
    left, right, down, up = a - edge, a + pw + edge, b - edge, b + ph + edge
    panel(face, u, base, left - u, top - base, upper)
    panel(face, right, base, u + w - right, top - base, upper)
    panel(face, left, base, right - left, down - base, upper)
    panel(face, left, up, right - left, top - up, upper)
    for x, y, ww, hh in ((u, base, left - u, top - base), (right, base, u + w - right, top - base),
                         (left, base, right - left, down - base), (left, up, right - left, top - up)):
        face.block("void", x, y, ww, hh, -0.05, -0.035, 0)
    window(face, a, b, pw, ph)
    face.block(lower, u, top + 0.004, w, height - top - 0.004, -0.03, 0.006, 0.004)
    conduit(face, u, top + 0.07, w)


def light(face, u, v, w, h, glow="lamp-warm", housing="slate"):
    """A caged strip light standing a little off its ceiling."""
    face.block(housing, u, v, w, h, -0.02, 0.05, 0.012, STEEL)
    face.block(glow, u + 0.03, v + 0.03, w - 0.06, h - 0.06, 0.03, 0.058, 0.008)
    along = w > h
    count = max(3, int((w if along else h) / 0.13))
    for i in range(count):
        t = (i + 0.5) / count
        if along:
            face.tube("gunmetal", [(u + w * t, v + 0.012, 0.045), (u + w * t, v + 0.012, 0.085), (u + w * t, v + h - 0.012, 0.085), (u + w * t, v + h - 0.012, 0.045)], 0.004, bend=0.02, segments=6, steps=2)
        else:
            face.tube("gunmetal", [(u + 0.012, v + h * t, 0.045), (u + 0.012, v + h * t, 0.085), (u + w - 0.012, v + h * t, 0.085), (u + w - 0.012, v + h * t, 0.045)], 0.004, bend=0.02, segments=6, steps=2)
    for t in (0.33, 0.67):
        a, b = ((u, v + h * t, 0.085), (u + w, v + h * t, 0.085)) if along else ((u + w * t, v, 0.085), (u + w * t, v + h, 0.085))
        face.rod("gunmetal", a, b, 0.004, segments=6)


def deck(face, w, h, gutter=0.24, step=1.0):
    """Tread plates down the middle and gratings along both walls."""
    face.block("void", 0, 0, w, h, -0.09, -0.075, 0)
    wide = h - 2 * gutter
    count = max(1, round(w / step))
    rows = max(1, round(wide / 1.1))
    for i in range(count):
        for j in range(rows):
            a, b = w / count * i, gutter + wide / rows * j
            face.block("tread", a + 0.004, b + 0.004, w / count - 0.008, wide / rows - 0.008, -0.04, 0.002, 0.004, STEEL)
            face.bolts(a, b, w / count, wide / rows, 0.0015, 0.04, 0.010)
    for v in (0.0, h - gutter):
        face.block("gunmetal", 0, v + (gutter - 0.02 if v == 0 else 0), w, 0.02, -0.04, 0.004, 0.003, STEEL)
        bars = int(w / 0.06)
        for i in range(bars):
            face.block("gunmetal", w / bars * i + 0.018, v + 0.01, 0.014, gutter - 0.03, -0.035, -0.004, 0)
        for t in (0.33, 0.67):
            face.block("gunmetal", 0, v + gutter * t, w, 0.008, -0.04, -0.012, 0)
        # What runs under the grating.
        face.rod("copper", (0, v + gutter * 0.3, -0.06), (w, v + gutter * 0.3, -0.06), 0.015, segments=8, bevel=0)
        face.rod("rubber", (0, v + gutter * 0.6, -0.062), (w, v + gutter * 0.6, -0.062), 0.011, segments=8, bevel=0)


def overhead(face, w, h, ribs, lamps, material="white"):
    """The ceiling: plates between the beams, a duct, and the lights."""
    face.block("void", 0, 0, w, h, -0.06, -0.045, 0)
    edges = [0.0, *ribs, w]
    for a, b in zip(edges, edges[1:]):
        if b - a < 0.2:
            continue
        rows = max(2, round(h / 0.85))
        for j in range(rows):
            if face.rng.random() < 0.8:
                inset_panel(face, a, h / rows * j, b - a, h / rows, material)
            else:
                panel(face, a, h / rows * j, b - a, h / rows, "slate")
    for u in ribs:
        # The beam's section, lying across the room.
        face.block("slate", u - RIB / 2, 0, RIB, h, -0.05, PROUD - 0.02, 0.008, STEEL)
        for side in (-1, 1):
            face.block("slate", u + side * (RIB / 2 - 0.018) - 0.018, 0, 0.036, h, PROUD - 0.03, PROUD, 0.005, STEEL)
    for lamp in lamps:
        light(face, *lamp)


def doorway(face, u, w, h, height, width, deep=0.4, sign=None, trim="hazard"):
    """The wall round a door: a heavy frame, hazard paint and a lit lintel."""
    post = 0.13
    face.block("gunmetal", u - post, 0, post, h + post, -0.06, 0.06, 0.02, STEEL)
    face.block("gunmetal", u + w, 0, post, h + post, -0.06, 0.06, 0.02, STEEL)
    face.block("gunmetal", u - post, h, w + 2 * post, post, -0.06, 0.066, 0.02, STEEL)
    face.block(trim, u - post + 0.03, 0.05, post - 0.05, h - 0.02, 0.05, 0.064, 0.004, STEEL)
    face.block(trim, u + w + 0.02, 0.05, post - 0.05, h - 0.02, 0.05, 0.064, 0.004, STEEL)
    for v in np.arange(0.2, h, 0.42):
        face.bolt(u - post + 0.012, v, 0.058, 0.01)
        face.bolt(u + w + post - 0.012, v, 0.058, 0.01)
    # The reveal, through half the wall; the other face does its own half.
    half = deep / 2
    for a in (u - 0.012, u + w):
        face.block("charcoal", a, 0, 0.012, h, -half + 0.085, 0.0, 0.002, STEEL)
    face.block("charcoal", u, h, w, 0.012, -half + 0.085, 0.0, 0.002, STEEL)
    face.block("rubber", u - 0.02, 0, 0.026, h, -half + 0.085, -half + 0.115, 0.006)
    face.block("rubber", u + w - 0.006, 0, 0.026, h, -half + 0.085, -half + 0.115, 0.006)
    face.block("tread", u, -0.03, w, 0.034, -half, 0.0, 0.004, STEEL)
    if sign:
        face.sign(sign, u + w / 2 - 0.26, h + post + 0.03, 0.52, 0.03)
