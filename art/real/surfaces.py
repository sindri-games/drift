"""The surfaces DRIFT is made of, mixed from photo scans.

Each surface is up to three pictures: colour (sRGB), a tangent-space normal
map, and occlusion/roughness/metalness packed the way glTF packs them. The
paint is the interesting one: the scan's paint layer is recoloured to an old
enamel, its chips show the steel under it, and grime from other scans dulls it,
so no two square metres look alike without a second texture."""
import functools
import io
import pathlib

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SCANS = pathlib.Path(__file__).resolve().parent / "scans"
FONT = pathlib.Path(__file__).resolve().parents[2] / "assets" / "fonts" / "ChakraPetch-Regular.ttf"
SIZE = 1024


def scan(name, kind, size=SIZE):
    image = Image.open(SCANS / name / f"{kind}.jpg").convert("RGB").resize((size, size), Image.LANCZOS)
    return np.asarray(image).astype(np.float32) / 255.0


def grey(name, kind, size=SIZE):
    return scan(name, kind, size).mean(axis=2)


def linear(srgb):
    return np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)


def encoded(light):
    light = np.clip(light, 0, 1)
    return np.where(light <= 0.0031308, light * 12.92, 1.055 * light ** (1 / 2.4) - 0.055)


def spread(values, low, high):
    """`values` stretched so its 5th and 95th percentile fall at low and high."""
    a, b = np.percentile(values, [5, 95])
    return np.clip((values - a) / max(b - a, 1e-6), 0, 1) * (high - low) + low


def turned(values, quarter, shift=(0, 0)):
    return np.roll(np.rot90(values, quarter), shift, (0, 1))


def jpeg(pixels, quality=88):
    out = io.BytesIO()
    Image.fromarray((np.clip(pixels, 0, 1) * 255 + 0.5).astype(np.uint8)).save(
        out, "JPEG", quality=quality, subsampling=0 if quality > 90 else 2, optimize=True)
    return out.getvalue()


def packed(occlusion, roughness, metalness):
    return np.stack([occlusion, np.clip(roughness, 0.04, 1), metalness], axis=2)


def blend_normals(a, b, weight=1.0):
    a, b = a * 2 - 1, b * 2 - 1
    mixed = np.concatenate([a[..., :2] + b[..., :2] * weight, a[..., 2:] * b[..., 2:]], axis=2)
    return mixed / np.linalg.norm(mixed, axis=2, keepdims=True) * 0.5 + 0.5


@functools.cache
def paint():
    """Old white enamel over steel. A material's base colour tints it."""
    metal = grey("PaintedMetal002", "Metalness")
    chips = np.clip((metal - 0.45) / 0.3, 0, 1)
    # The scan's own streaks and scratches, as light and dark in the enamel.
    wear = spread(scan("PaintedMetal002", "Color")[..., 1], -1, 1) * (1 - chips)
    grime = spread(turned(grey("Metal046B", "Displacement"), 1, (200, 90)), 0, 1)
    fine = spread(turned(grey("Metal046B", "Color"), 0), -1, 1)
    rust = scan("MetalPlates013", "Color")
    streaks = np.clip((rust[..., 0] - rust[..., 2]) * 6 - 0.35, 0, 1)
    streaks = turned(streaks, 0, (300, 500)) * 0.35
    enamel = np.array([0.66, 0.645, 0.60]) * (1 + wear * 0.05 + fine * 0.035)[..., None]
    dirt = np.array([0.30, 0.265, 0.21])
    enamel = enamel * (1 - grime[..., None] ** 2.2 * 0.32) + dirt * grime[..., None] ** 2.2 * 0.10
    enamel = enamel * (1 - streaks[..., None] * 0.55) + np.array([0.24, 0.13, 0.07]) * streaks[..., None] * 0.55
    steel = np.array([0.34, 0.33, 0.32]) * (1 + fine * 0.2)[..., None]
    # A chip's rim holds dirt, which is what makes it read as a depth of paint.
    rim = np.asarray(Image.fromarray((chips * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2)))
    rim = np.clip(rim / 255.0 * (1 - chips) * 2.2, 0, 1)
    colour = enamel * (1 - chips[..., None]) + steel * chips[..., None]
    colour = colour * (1 - rim[..., None] * 0.45)
    rough = 0.36 + grime * 0.28 + streaks * 0.3 + fine * 0.05 - wear * 0.05
    rough = rough * (1 - chips) + (0.42 + fine * 0.08) * chips
    normal = blend_normals(scan("PaintedMetal002", "NormalGL"), scan("Metal046B", "NormalGL"), 1.5)
    return {"colour": jpeg(encoded(colour)), "normal": jpeg(normal, 90),
            "orm": jpeg(packed(1 - rim * 0.3, rough, chips))}


@functools.cache
def steel():
    """Bare dark steel, handled and oiled: edges, pipes, frames, bolts."""
    fine = spread(grey("Metal046B", "Color"), -1, 1)
    blotch = spread(grey("Metal046B", "Displacement"), 0, 1)
    scratches = np.clip(grey("PaintedMetal002", "Metalness") - 0.3, 0, 1)
    colour = np.array([0.42, 0.41, 0.40]) * (1 + fine * 0.16 - blotch * 0.2 + scratches * 0.35)[..., None]
    rough = 0.36 + blotch * 0.22 + fine * 0.05 - scratches * 0.1
    return {"colour": jpeg(encoded(colour)),
            "normal": jpeg(blend_normals(scan("Metal046B", "NormalGL"), scan("PaintedMetal002", "NormalGL"), 0.4), 90),
            "orm": jpeg(packed(np.ones_like(rough), rough, np.clip(1 - blotch * 0.15, 0, 1)))}


@functools.cache
def rusted():
    """Hull plate left to itself: grey steel streaked and pitted with rust."""
    colour = linear(scan("MetalPlates013", "Color")) * 1.5
    rust = np.clip((scan("MetalPlates013", "Color")[..., 0] - scan("MetalPlates013", "Color")[..., 2]) * 5 - 0.1, 0, 1)
    deep = linear(scan("Rust004", "Color")) * 1.6
    colour = colour * (1 - rust[..., None] * 0.6) + deep * rust[..., None] * 0.6
    metal = grey("MetalPlates013", "Metalness") * (1 - rust * 0.8) * 0.9
    rough = np.clip(grey("MetalPlates013", "Roughness") * 0.8 + rust * 0.3, 0, 1)
    return {"colour": jpeg(encoded(colour)), "normal": jpeg(scan("MetalPlates013", "NormalGL"), 90),
            "orm": jpeg(packed(grey("MetalPlates013", "AmbientOcclusion"), rough, metal))}


@functools.cache
def tread():
    """Deck plate: raised tread worn bright on top, dirt between."""
    high = grey("DiamondPlate008C", "Displacement")
    grime = spread(turned(grey("Metal046B", "Displacement"), 1, (100, 400)), 0, 1)
    tops = np.clip((high - 0.35) * 2.2, 0, 1)
    colour = np.array([0.155, 0.155, 0.16]) * (1 + tops * 0.9 - grime * 0.45)[..., None]
    colour += np.array([0.03, 0.022, 0.012]) * grime[..., None] * (1 - tops[..., None])
    rough = 0.58 - tops * 0.24 + grime * 0.2
    metal = np.clip(0.6 + tops * 0.4 - grime * 0.3, 0, 1)
    return {"colour": jpeg(encoded(colour)), "normal": jpeg(scan("DiamondPlate008C", "NormalGL"), 90),
            "orm": jpeg(packed(grey("DiamondPlate008C", "AmbientOcclusion"), rough, metal))}


@functools.cache
def rubber():
    size = 512
    colour = linear(scan("Rubber004", "Color", size)) * 1.3
    return {"colour": jpeg(encoded(colour)), "normal": jpeg(scan("Rubber004", "NormalGL", size), 90),
            "orm": jpeg(packed(np.ones((size, size)), grey("Rubber004", "Roughness", size) * 1.1, np.zeros((size, size))))}


@functools.cache
def fabric():
    """Woven cloth: the bunk and the suit. A material's base colour tints it."""
    size = 512
    weave = spread(grey("Fabric030", "Color", size), 0.62, 1.0)
    colour = np.stack([weave * 0.8] * 3, axis=2)
    return {"colour": jpeg(encoded(colour)), "normal": jpeg(scan("Fabric030", "NormalGL", size), 90),
            "orm": jpeg(packed(grey("Fabric030", "AmbientOcclusion", size), np.full((size, size), 0.88), np.zeros((size, size))))}


@functools.cache
def hazard():
    """The enamel in amber and black diagonals, chipped by the same chips."""
    base = np.asarray(Image.open(io.BytesIO(paint()["colour"]))).astype(np.float32) / 255.0
    base = linear(base)
    y, x = np.mgrid[0:SIZE, 0:SIZE]
    stripe = ((x + y) // (SIZE // 8)) % 2
    chips = np.clip((grey("PaintedMetal002", "Metalness") - 0.45) / 0.3, 0, 1)[..., None]
    tint = np.where(stripe[..., None] == 1, np.array([1.0, 0.52, 0.06]), np.array([0.05, 0.05, 0.05]))
    colour = base * (tint * (1 - chips) + chips)
    return {"colour": jpeg(encoded(colour)), "normal": paint()["normal"], "orm": paint()["orm"]}


@functools.cache
def sized(surface, pixels):
    """A surface's pictures, no larger than `pixels` across."""
    out = {}
    for kind, data in globals()[surface]().items():
        image = Image.open(io.BytesIO(data))
        if image.width > pixels:
            kept = np.asarray(image.resize((pixels, pixels), Image.LANCZOS)).astype(np.float32) / 255.0
            data = jpeg(kept, 88)
        out[kind] = data
    return out


# What the stencil sheet holds: words, and the cell each is drawn in, as
# (left, top, right, bottom) of a sheet 1 across and 1 down.
STENCILS = {}


def _stencil(draw, name, box, words, size, colour, bar=None):
    font = ImageFont.truetype(str(FONT), size)
    left, top, right, bottom = box
    if bar:
        draw.rectangle(box, fill=bar)
    spacing = size * 1.08
    lines = words.split("\n")
    y = (top + bottom) / 2 - spacing * (len(lines) - 1) / 2
    for line in lines:
        draw.text(((left + right) / 2, y), line, font=font, fill=colour, anchor="mm")
        y += spacing
    STENCILS[name] = (left / 1024, top / 1024, right / 1024, bottom / 1024)


@functools.cache
def stencils():
    """Painted words and signs, worn through where the paint would be."""
    sheet = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    draw = ImageDraw.Draw(sheet)
    white, black, amber, red = (222, 218, 206, 255), (24, 24, 26, 255), (228, 150, 26, 255), (170, 34, 24, 255)
    _stencil(draw, "airlock", (0, 0, 512, 128), "AIRLOCK 02", 88, black)
    _stencil(draw, "caution", (512, 0, 1024, 192), "CAUTION\nDEPRESSURISATION", 50, black, amber)
    _stencil(draw, "vacuum", (0, 128, 512, 320), "DANGER\nVACUUM BEYOND", 58, white, red)
    _stencil(draw, "tern", (512, 192, 1024, 384), "TERN", 190, black)
    _stencil(draw, "o2", (0, 320, 256, 512), "O2", 170, black)
    _stencil(draw, "number", (256, 320, 512, 512), "07", 180, black)
    _stencil(draw, "load", (512, 384, 1024, 512), "MAX LOAD 400 KG", 56, black)
    _stencil(draw, "small", (0, 512, 512, 640), "CONTACT YARD BEFORE OPENING\nPANEL C-14  /  28 VDC", 28, black)
    _stencil(draw, "medical", (512, 512, 768, 704), "+", 230, red)
    _stencil(draw, "arrow", (768, 512, 1024, 704), ">>>", 110, amber)
    _stencil(draw, "ternwhite", (0, 640, 512, 832), "TERN", 190, white)
    _stencil(draw, "hold", (512, 704, 1024, 832), "HOLD 3", 110, white)
    _stencil(draw, "nostep", (0, 832, 512, 960), "NO STEP", 90, red)
    _stencil(draw, "cargo", (512, 832, 1024, 1024), "TERN SALVAGE\nTHIS WAY UP", 56, white)
    pixels = np.asarray(sheet).copy()
    worn = np.clip(grey("PaintedMetal002", "Opacity") * 2.4, 0, 1)
    speck = spread(grey("Metal046B", "Displacement"), 0, 1)
    keep = (worn < 0.55) & (speck < 0.93)
    pixels[..., 3] = np.where(keep, pixels[..., 3], 0)
    for left, top, right, bottom in list(STENCILS.values()):
        pass
    out = io.BytesIO()
    Image.fromarray(pixels).save(out, "PNG", optimize=True)
    return {"colour": out.getvalue()}


@functools.cache
def screens():
    """What the ship's displays show, lit from within: one sheet of four."""
    sheet = Image.new("RGB", (512, 512), (0, 0, 0))
    draw = ImageDraw.Draw(sheet)
    small = ImageFont.truetype(str(FONT), 15)
    large = ImageFont.truetype(str(FONT), 26)
    teal, dim, amber, red = (90, 230, 220), (24, 84, 84), (255, 170, 60), (255, 66, 44)
    rng = np.random.default_rng(5)
    # Life support: bars and a falling trace.
    draw.rectangle((0, 0, 255, 255), fill=(2, 10, 12))
    draw.text((14, 10), "LIFE SUPPORT", font=large, fill=teal)
    for i, (name, level) in enumerate((("O2", 0.62), ("CO2", 0.35), ("N2", 0.8), ("H2O", 0.44), ("PWR", 0.21))):
        y = 58 + i * 26
        draw.text((14, y), name, font=small, fill=teal)
        draw.rectangle((64, y + 2, 240, y + 14), outline=dim)
        draw.rectangle((66, y + 4, 66 + int(172 * level), y + 12), fill=red if level < 0.3 else teal)
    points = [(14 + i * 4, 218 + 14 * np.sin(i * 0.4) + rng.normal(0, 3) + i * 0.2) for i in range(57)]
    draw.line(points, fill=amber, width=2)
    # The hull, half of it gone.
    draw.rectangle((256, 0, 511, 255), fill=(12, 3, 2))
    draw.text((270, 10), "STRUCTURE", font=large, fill=red)
    for i in range(7):
        x = 274 + i * 32
        draw.rectangle((x, 104, x + 26, 156), outline=red if i > 2 else teal, width=2)
        if i > 2:
            draw.line((x, 104, x + 26, 156), fill=red, width=2)
    draw.text((270, 180), "SECTIONS 3-7 NO CARRIER", font=small, fill=red)
    draw.text((270, 204), "HULL BREACH  00:04:12", font=small, fill=amber)
    # A log nobody finished.
    draw.rectangle((0, 256, 255, 511), fill=(2, 9, 8))
    for i in range(13):
        text = "".join(rng.choice(list("0123456789ABCDEF ")) for _ in range(int(rng.integers(10, 25))))
        draw.text((14, 266 + i * 18), text, font=small, fill=teal if i % 4 else amber)
    # Buttons and lights.
    draw.rectangle((256, 256, 511, 511), fill=(4, 4, 5))
    for row in range(6):
        for column in range(6):
            x, y = 268 + column * 40, 268 + row * 40
            colour = [(40, 44, 46), teal, amber, red, (40, 44, 46), (200, 210, 214)][int(rng.integers(0, 6))]
            draw.rounded_rectangle((x, y, x + 28, y + 24), 4, fill=colour)
    lines = np.asarray(sheet).astype(np.float32) / 255.0
    lines[::3] *= 0.72
    return {"emissive": jpeg(lines, 92)}
