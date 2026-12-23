"""A small kit for building worn machinery out of bevelled parts, as GLB.

Nothing here is a plain box: every edge is cut back a few millimetres and lit
as if it were round, because a real edge catches light and a mathematical one
does not. Parts are measured in metres and textured by the metre, each from its
own place on its surface, so neighbours never repeat each other.

`Kit` collects parts; `Face` places them on a wall, floor or ceiling, measured
right, up and out from one corner of it."""
import json
import math
import struct

import numpy as np

import surfaces

STEEL = "steel"

# name: (surface, metres a texture covers, base colour, extra glTF)
MATERIALS = {
    "white": ("paint", 1.9, (0.90, 0.88, 0.84)),
    "cream": ("paint", 1.6, (0.86, 0.80, 0.68)),
    "slate": ("paint", 1.6, (0.20, 0.235, 0.27)),
    "charcoal": ("paint", 1.4, (0.075, 0.08, 0.085)),
    "orange": ("paint", 1.3, (0.70, 0.23, 0.06)),
    "red": ("paint", 1.3, (0.52, 0.055, 0.035)),
    "green": ("paint", 1.3, (0.20, 0.245, 0.20)),
    # The hull's second white, from another batch of plate.
    "plate": ("paint", 2.3, (0.66, 0.67, 0.66)),
    "yellow": ("paint", 0.9, (0.86, 0.48, 0.07)),
    "hazard": ("hazard", 0.8, (1, 1, 1)),
    "steel": ("steel", 0.9, (1, 1, 1)),
    "gunmetal": ("steel", 0.9, (0.32, 0.33, 0.35)),
    "brass": ("steel", 0.7, (1.0, 0.68, 0.32)),
    "copper": ("steel", 0.7, (0.80, 0.44, 0.29)),
    "rusted": ("rusted", 2.2, (1, 1, 1)),
    "rusted-dark": ("rusted", 1.7, (0.42, 0.42, 0.44)),
    "tread": ("tread", 1.1, (1, 1, 1)),
    "rubber": ("rubber", 0.5, (1, 1, 1)),
    "cable-orange": ("fabric", 0.12, (0.90, 0.24, 0.03)),
    "cable-yellow": ("fabric", 0.12, (0.95, 0.55, 0.05)),
    "blanket": ("fabric", 0.35, (0.20, 0.27, 0.36)),
    "webbing": ("fabric", 0.18, (0.55, 0.42, 0.18)),
    "suit": ("fabric", 0.22, (0.80, 0.76, 0.66)),
    "foil": ("steel", 0.5, (1.0, 0.70, 0.26)),
}
# Lights, glass and dark: no picture, just light or its absence.
PLAIN = {
    "void": {"base": (0.012, 0.012, 0.013), "rough": 0.95, "metal": 0.0},
    "soot": {"base": (0.03, 0.026, 0.023), "rough": 0.97, "metal": 0.0},
    "lamp-warm": {"base": (0.02, 0.02, 0.02), "rough": 0.4, "metal": 0.0, "glow": (1.0, 0.80, 0.56), "strength": 9.0},
    "lamp-cool": {"base": (0.02, 0.02, 0.02), "rough": 0.4, "metal": 0.0, "glow": (0.80, 0.90, 1.0), "strength": 9.0},
    "lamp-dim": {"base": (0.02, 0.02, 0.02), "rough": 0.4, "metal": 0.0, "glow": (1.0, 0.74, 0.46), "strength": 2.2},
    "led-green": {"base": (0, 0, 0), "rough": 0.4, "metal": 0.0, "glow": (0.12, 1.0, 0.42), "strength": 4.0},
    "led-red": {"base": (0, 0, 0), "rough": 0.4, "metal": 0.0, "glow": (1.0, 0.07, 0.03), "strength": 5.0},
    "led-amber": {"base": (0, 0, 0), "rough": 0.4, "metal": 0.0, "glow": (1.0, 0.45, 0.06), "strength": 4.0},
    "led-teal": {"base": (0, 0, 0), "rough": 0.4, "metal": 0.0, "glow": (0.06, 0.9, 0.7), "strength": 0.8},
    "star": {"base": (0, 0, 0), "rough": 1.0, "metal": 0.0, "glow": (1.0, 0.95, 0.88), "strength": 60.0},
    "glass-black": {"base": (0.006, 0.007, 0.008), "rough": 0.12, "metal": 0.0},
    "gold": {"base": (1.0, 0.70, 0.28), "rough": 0.16, "metal": 1.0},
}


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def turn(axis, degrees):
    """The matrix turning about `axis`."""
    x, y, z = unit(axis)
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s],
                     [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                     [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])


class Kit:
    def __init__(self, seed=1, texel=1.0, pixels=1024):
        self.rng = np.random.default_rng(seed)
        self.parts = {}
        self.move = np.eye(4)
        # Smaller things carry their textures at a finer scale.
        self.texel = texel
        # How large its pictures are: a hand-sized thing needs few.
        self.pixels = pixels

    # --- the raw mesh ---------------------------------------------------------

    def add(self, material, points, normals, uvs, triangles):
        points = np.asarray(points, float) @ self.move[:3, :3].T + self.move[:3, 3]
        normals = np.asarray(normals, float) @ self.move[:3, :3].T
        bucket = self.parts.setdefault(material, [[], [], [], [], 0])
        bucket[0].append(points)
        bucket[1].append(normals)
        bucket[2].append(np.asarray(uvs, float))
        bucket[3].append(np.asarray(triangles, int) + bucket[4])
        bucket[4] += len(points)

    def metres(self, material):
        entry = MATERIALS.get(material)
        return (entry[1] if entry else 1.0) * self.texel

    def polygon(self, material, points, normals, along=None):
        """A flat convex face, textured by the metre in its own plane."""
        points = np.asarray(points, float)
        normals = np.asarray(normals, float)
        flat = np.cross(points[1] - points[0], points[2] - points[0])
        length = np.linalg.norm(flat)
        if length < 1e-12:
            return
        flat = flat / length
        if along is None:
            along = points[1] - points[0]
        right = unit(along - flat * np.dot(along, flat))
        up = np.cross(flat, right)
        scale = 1.0 / self.metres(material)
        shift = self.rng.random(2)
        uvs = np.stack([points @ right, -(points @ up)], axis=1) * scale + shift
        count = len(points)
        self.add(material, points, normals, uvs, [(0, i, i + 1) for i in range(1, count - 1)])

    # --- parts ----------------------------------------------------------------

    def box(self, material, centre, size, rotation=None, bevel=0.006, edge=None):
        """A box with its edges cut back; `edge` is what the cut shows."""
        centre = np.asarray(centre, float)
        half = np.asarray(size, float) / 2
        spin = np.eye(3) if rotation is None else np.asarray(rotation, float)
        # Too thin to see an edge on.
        bevel = 0 if half.min() < 0.0075 and self.texel >= 1 else min(bevel, half.min() * 0.6)
        corner = {}
        for axis in range(3):
            a, b = (axis + 1) % 3, (axis + 2) % 3
            for side in (-1, 1):
                normal = np.zeros(3)
                normal[axis] = side
                loop = []
                for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    p = np.zeros(3)
                    p[axis], p[a], p[b] = side * half[axis], sa * (half[a] - bevel), sb * (half[b] - bevel)
                    signs = [0, 0, 0]
                    signs[axis], signs[a], signs[b] = side, sa, sb
                    corner[(axis, tuple(signs))] = (centre + spin @ p, spin @ normal)
                    loop.append(centre + spin @ p)
                if side < 0:
                    loop.reverse()
                longest = np.eye(3)[a if half[a] >= half[b] else b]
                self.polygon(material, loop, [spin @ normal] * 4, spin @ longest)
        if bevel <= 0:
            return
        edge = edge or material
        for axis in range(3):           # the edges along each axis
            a, b = (axis + 1) % 3, (axis + 2) % 3
            for sa in (-1, 1):
                for sb in (-1, 1):
                    def at(face, end):
                        signs = [0, 0, 0]
                        signs[axis], signs[a], signs[b] = end, sa, sb
                        return corner[(face, tuple(signs))]
                    ring = [at(a, -1), at(a, 1), at(b, 1), at(b, -1)]
                    self._facing(edge, ring, spin @ (np.eye(3)[a] * sa + np.eye(3)[b] * sb), spin @ np.eye(3)[axis])
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    ring = [corner[(axis, (sx, sy, sz))] for axis in range(3)]
                    self._facing(edge, ring, spin @ np.array([sx, sy, sz], float), None)

    def _facing(self, material, ring, outward, along):
        points = [p for p, _ in ring]
        normals = [n for _, n in ring]
        if np.dot(np.cross(points[1] - points[0], points[2] - points[0]), outward) < 0:
            points.reverse()
            normals.reverse()
        self.polygon(material, points, normals, along)

    def lathe(self, material, start, axis, profile, segments=16, smooth=True):
        """A turned part: `profile` is (distance along, radius) pairs."""
        start, axis = np.asarray(start, float), unit(axis)
        side = unit(np.cross(axis, (0, 1, 0) if abs(axis[1]) < 0.9 else (1, 0, 0)))
        other = np.cross(axis, side)
        turns = np.linspace(0, 2 * math.pi, segments + 1)
        spokes = np.outer(np.cos(turns), side) + np.outer(np.sin(turns), other)
        scale = 1.0 / self.metres(material)
        shift = self.rng.random(2)
        run = shift[1]
        for (d0, r0), (d1, r1) in zip(profile, profile[1:]):
            length = math.hypot(d1 - d0, r1 - r0)
            if length < 1e-9:
                continue
            slope = np.array([r1 - r0, d1 - d0]) / length      # (along, out) of the normal: (-dr, dd)
            normals = spokes * slope[1] - axis * slope[0]
            radius = max(r0, r1)
            points = np.concatenate([start + axis * d0 + spokes * r0, start + axis * d1 + spokes * r1])
            u = turns / (2 * math.pi) * max(1, round(2 * math.pi * radius * scale * 2) / 2) if radius * scale > 0.08 \
                else turns * radius * scale
            uvs = np.concatenate([np.stack([u + shift[0], np.full_like(u, run)], 1),
                                  np.stack([u + shift[0], np.full_like(u, run + length * scale)], 1)])
            run += length * scale
            n = segments + 1
            triangles = []
            for i in range(segments):
                if r0 > 1e-9:
                    triangles.append((i, i + 1, n + i + 1) if True else None)
                if r1 > 1e-9:
                    triangles.append((i, n + i + 1, n + i))
                elif r0 > 1e-9 and r1 <= 1e-9:
                    pass
            triangles = np.array(triangles)
            a, b, c = points[triangles[:, 0]], points[triangles[:, 1]], points[triangles[:, 2]]
            facing = np.einsum("ij,ij->i", np.cross(b - a, c - a), normals[triangles[:, 0] % n])
            flip = facing < 0
            triangles[flip] = triangles[flip][:, ::-1]
            self.add(material, points, np.concatenate([normals, normals]), uvs, triangles)

    def rod(self, material, a, b, radius, segments=12, bevel=None, top=None):
        """A cylinder from a to b, its rims cut back."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        length = np.linalg.norm(b - a)
        top = radius if top is None else top
        bevel = min(radius, top, length / 2) * 0.18 if bevel is None else bevel
        self.lathe(material, a, b - a, [(0, 0), (0, radius - bevel), (bevel, radius), (length - bevel, top),
                                        (length, top - bevel), (length, 0)], segments)

    def tube(self, material, points, radius, bend=0.08, segments=10, steps=5):
        """A pipe or cable along `points`, its corners bent rather than mitred."""
        points = [np.asarray(p, float) for p in points]
        path = [points[0]]
        for before, here, after in zip(points, points[1:], points[2:]):
            into, out = here - before, after - here
            reach = min(bend, np.linalg.norm(into) * 0.49, np.linalg.norm(out) * 0.49)
            start, end = here - unit(into) * reach, here + unit(out) * reach
            for i in range(steps + 1):
                t = i / steps
                path.append(start * (1 - t) ** 2 + here * 2 * t * (1 - t) + end * t * t)
        path.append(points[-1])
        path = [p for i, p in enumerate(path) if i == 0 or np.linalg.norm(p - path[i - 1]) > 1e-6]
        path = np.array(path)
        tangents = np.gradient(path, axis=0)
        tangents /= np.linalg.norm(tangents, axis=1, keepdims=True)
        side = unit(np.cross(tangents[0], (0, 1, 0) if abs(tangents[0][1]) < 0.9 else (1, 0, 0)))
        rows, normals, uvs = [], [], []
        scale, shift, run = 1.0 / self.metres(material), self.rng.random(2), 0.0
        turns = np.linspace(0, 2 * math.pi, segments + 1)
        for i, (p, t) in enumerate(zip(path, tangents)):
            side = unit(side - t * np.dot(side, t))
            up = np.cross(t, side)
            spokes = np.outer(np.cos(turns), side) + np.outer(np.sin(turns), up)
            if i:
                run += np.linalg.norm(p - path[i - 1]) * scale
            rows.append(p + spokes * radius)
            normals.append(spokes)
            uvs.append(np.stack([turns * radius * scale + shift[0], np.full(segments + 1, run + shift[1])], 1))
        n = segments + 1
        triangles = [t for r in range(len(path) - 1) for i in range(segments) for t in (
            (r * n + i, r * n + i + 1, (r + 1) * n + i + 1), (r * n + i, (r + 1) * n + i + 1, (r + 1) * n + i))]
        self.add(material, np.concatenate(rows), np.concatenate(normals), np.concatenate(uvs), triangles)

    def slack(self, material, a, b, sag, radius, segments=8, pull=(0, -1, 0)):
        """A cable hanging between two points."""
        a, b, pull = np.asarray(a, float), np.asarray(b, float), np.asarray(pull, float)
        t = np.linspace(0, 1, 13)[:, None]
        points = a * (1 - t) + b * t + pull * sag * 4 * t * (1 - t)
        self.tube(material, list(points), radius, bend=0.0, segments=segments, steps=1)

    def ring(self, material, outer, inner, normal, edge=None):
        """A flat band between two loops of points, one inside the other."""
        for i in range(len(outer)):
            j = (i + 1) % len(outer)
            quad = [(outer[i], normal), (outer[j], normal), (inner[j], normal), (inner[i], normal)]
            self._facing(material, quad, normal, outer[j] - outer[i])

    def picture(self, material, corners, box):
        """Part of a sheet on a quad: corners from the top left, clockwise."""
        corners = np.asarray(corners, float)
        left, top, right, bottom = box
        normal = unit(np.cross(corners[3] - corners[0], corners[1] - corners[0]))
        self.add(material, corners, [normal] * 4, [(left, top), (right, top), (right, bottom), (left, bottom)],
                 [(0, 3, 2), (0, 2, 1)])

    # --- the file -------------------------------------------------------------

    def heaviest(self):
        return sorted(((sum(len(t) for t in b[3]), len(b[3]), m) for m, b in self.parts.items()), reverse=True)[:8]

    def triangles(self):
        return sum(len(t) for bucket in self.parts.values() for t in bucket[3])

    def write(self, path, name):
        blob, views, accessors, primitives = bytearray(), [], [], []
        materials, images, textures = [], [], {}

        def view(data, target=None):
            while len(blob) % 4:
                blob.append(0)
            views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data)})
            if target:
                views[-1]["target"] = target
            blob.extend(data)
            return len(views) - 1

        def texture(data):
            if data not in textures:
                kind = "image/png" if data[:4] == b"\x89PNG" else "image/jpeg"
                images.append({"bufferView": view(data), "mimeType": kind})
                textures[data] = {"index": len(images) - 1}
            return dict(textures[data])

        for material in sorted(self.parts):
            points, normals, uvs, triangles, _ = self.parts[material]
            points = np.concatenate(points).astype("<f4")
            normals = np.concatenate(normals)
            normals = (normals / np.linalg.norm(normals, axis=1, keepdims=True)).astype("<f4")
            uvs = np.concatenate(uvs).astype("<f4")
            triangles = np.concatenate(triangles)
            wide = len(points) > 65535
            attributes = {}
            for key, data, kind in (("POSITION", points, "VEC3"), ("NORMAL", normals, "VEC3"), ("TEXCOORD_0", uvs, "VEC2")):
                accessor = {"bufferView": view(data.tobytes(), 34962), "componentType": 5126, "count": len(data), "type": kind}
                if key == "POSITION":
                    accessor["min"], accessor["max"] = points.min(0).tolist(), points.max(0).tolist()
                accessors.append(accessor)
                attributes[key] = len(accessors) - 1
            flat = triangles.astype("<u4" if wide else "<u2").reshape(-1)
            accessors.append({"bufferView": view(flat.tobytes(), 34963), "componentType": 5125 if wide else 5123,
                              "count": len(flat), "type": "SCALAR"})
            primitives.append({"attributes": attributes, "indices": len(accessors) - 1, "material": len(materials)})
            materials.append(self._material(material, texture))
        document = {
            "asset": {"version": "2.0", "generator": "DRIFT art/real"},
            "extensionsUsed": ["KHR_materials_emissive_strength"],
            "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": name}],
            "meshes": [{"name": name, "primitives": primitives}], "materials": materials,
            "samplers": [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}],
            "accessors": accessors, "bufferViews": views, "buffers": [{"byteLength": 0}],
        }
        if images:
            document["images"] = images
            document["textures"] = [{"source": i, "sampler": 0} for i in range(len(images))]
        while len(blob) % 4:
            blob.append(0)
        document["buffers"][0]["byteLength"] = len(blob)
        text = json.dumps(document, separators=(",", ":")).encode()
        text += b" " * (-len(text) % 4)
        path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(blob)) +
                         struct.pack("<I4s", len(text), b"JSON") + text +
                         struct.pack("<I4s", len(blob), b"BIN\0") + bytes(blob))
        print(f"{path.name}: {self.triangles():,} triangles, {len(materials)} materials, {path.stat().st_size / 1e6:.1f} MB")

    def _material(self, name, texture):
        if name in PLAIN:
            plain = PLAIN[name]
            out = {"name": name, "pbrMetallicRoughness": {
                "baseColorFactor": [*plain["base"], 1.0], "metallicFactor": plain["metal"], "roughnessFactor": plain["rough"]}}
            if "glow" in plain:
                out["emissiveFactor"] = list(plain["glow"])
                out["extensions"] = {"KHR_materials_emissive_strength": {"emissiveStrength": plain["strength"]}}
            return out
        if name == "stencil":
            return {"name": name, "alphaMode": "MASK", "alphaCutoff": 0.5, "pbrMetallicRoughness": {
                "baseColorTexture": texture(surfaces.stencils()["colour"]), "metallicFactor": 0.0, "roughnessFactor": 0.6}}
        if name == "screen":
            return {"name": name, "emissiveTexture": texture(surfaces.screens()["emissive"]), "emissiveFactor": [1, 1, 1],
                    "extensions": {"KHR_materials_emissive_strength": {"emissiveStrength": 1.6}},
                    "pbrMetallicRoughness": {"baseColorFactor": [0.01, 0.01, 0.012, 1], "metallicFactor": 0.0, "roughnessFactor": 0.18}}
        surface, _, tint = MATERIALS[name]
        maps = surfaces.sized(surface, self.pixels)
        orm = texture(maps["orm"])
        return {"name": name, "normalTexture": texture(maps["normal"]), "occlusionTexture": orm,
                "pbrMetallicRoughness": {"baseColorTexture": texture(maps["colour"]), "baseColorFactor": [*tint, 1.0],
                                         "metallicRoughnessTexture": orm, "metallicFactor": 1.0, "roughnessFactor": 1.0}}


class Face:
    """One side of a room, measured right, up and out from its corner."""

    def __init__(self, kit, origin, right, up):
        self.kit = kit
        self.origin = np.asarray(origin, float)
        self.right, self.up = unit(right), unit(up)
        self.out = np.cross(self.right, self.up)
        self.basis = np.stack([self.right, self.up, self.out], axis=1)
        self.rng = kit.rng

    def at(self, u, v, n=0.0):
        return self.origin + self.right * u + self.up * v + self.out * n

    def block(self, material, u, v, w, h, low, high, bevel=0.006, edge=None, spin=0.0):
        """A part covering w by h from its lower left, standing from low to high."""
        rotation = self.basis if not spin else self.basis @ turn((0, 0, 1), spin)
        self.kit.box(material, self.at(u + w / 2, v + h / 2, (low + high) / 2), (w, h, high - low), rotation, bevel, edge)

    def rod(self, material, a, b, radius, **how):
        self.kit.rod(material, self.at(*a), self.at(*b), radius, **how)

    def tube(self, material, points, radius, **how):
        self.kit.tube(material, [self.at(*p) for p in points], radius, **how)

    def bolt(self, u, v, n, radius=0.011, material=STEEL):
        """A hex head, or where it would be too small to tell, a domed rivet."""
        if radius > 0.0115:
            self.kit.lathe(material, self.at(u, v, n), self.out, [(0, radius), (radius * 0.6, radius * 0.86), (radius * 0.6, 0)], 6)
            return
        turns = np.arange(7) * np.pi / 3.5
        rim = np.cos(turns)[:, None] * self.right + np.sin(turns)[:, None] * self.up
        centre = self.at(u, v, n)
        points = np.concatenate([[centre + self.out * radius * 0.62], centre + rim * radius])
        normals = np.concatenate([[self.out], rim * 0.94 + self.out * 0.34])
        uvs = np.concatenate([[(0, 0)], np.stack([np.cos(turns), np.sin(turns)], 1) * radius]) / self.kit.metres(material) + self.rng.random(2)
        self.kit.add(material, points, normals, uvs, [(0, i + 1, (i + 1) % 7 + 1) for i in range(7)])

    def bolts(self, u, v, w, h, n, inset=0.03, radius=0.011, material=STEEL):
        for a in (u + inset, u + w - inset):
            for b in (v + inset, v + h - inset):
                self.bolt(a, b, n, radius, material)

    def sign(self, name, u, v, w, n, height=None):
        """A stencilled word, w wide, its lower left at (u, v)."""
        surfaces.stencils()
        left, top, right, bottom = surfaces.STENCILS[name]
        h = height or w * (bottom - top) / (right - left)
        self.kit.picture("stencil", [self.at(u, v + h, n), self.at(u + w, v + h, n), self.at(u + w, v, n), self.at(u, v, n)],
                         (left, top, right, bottom))

    def display(self, which, u, v, w, h, n):
        box = [(0, 0, 0.5, 0.5), (0.5, 0, 1, 0.5), (0, 0.5, 0.5, 1), (0.5, 0.5, 1, 1)][which]
        self.block("charcoal", u - 0.025, v - 0.025, w + 0.05, h + 0.05, n - 0.03, n + 0.008, 0.008, STEEL)
        n += 0.0095
        self.kit.picture("screen", [self.at(u, v + h, n), self.at(u + w, v + h, n), self.at(u + w, v, n), self.at(u, v, n)], box)
