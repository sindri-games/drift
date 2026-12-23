#!/usr/bin/env python3
"""Paints the sky round the *Tern*: `assets/textures/sky.jpg`.

An equirectangular picture, its middle facing -Z and its right half towards +X,
as `sindri.sky` reads it: stars by the brightnesses stars really come in, the
galaxy's band with its dust, and the banded planet the wreck is falling round,
lit from the scene's own star."""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageFilter

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import hold  # noqa: E402

WIDTH, HEIGHT = 4096, 2048
STAR = np.array(hold.star_position()) / hold.STAR_DISTANCE
PLANET = np.array([0.52, -0.30, -0.80])
PLANET /= np.linalg.norm(PLANET)
PLANET_SIZE = np.radians(27)


def directions(width, height):
    lon = ((np.arange(width) + 0.5) / width - 0.5) * 2 * np.pi
    lat = (0.5 - (np.arange(height) + 0.5) / height) * np.pi
    lon, lat = np.meshgrid(lon, lat)
    return np.stack([np.sin(lon) * np.cos(lat), np.sin(lat), -np.cos(lon) * np.cos(lat)], axis=-1).astype(np.float32)


def lattice(seed):
    return np.random.default_rng(seed).random((64, 64, 64)).astype(np.float32)


def noise(points, seed):
    """Smooth noise from 0 to 1 at each point."""
    grid = lattice(seed)
    cell = np.floor(points).astype(int)
    f = points - cell
    f = f * f * f * (f * (f * 6 - 15) + 10)
    cell &= 63
    after = (cell + 1) & 63
    x, y, z = f[..., 0], f[..., 1], f[..., 2]

    def at(a, b, c):
        return grid[a[..., 0], b[..., 1], c[..., 2]]

    near = (at(cell, cell, cell) * (1 - x) + at(after, cell, cell) * x) * (1 - y) + \
           (at(cell, after, cell) * (1 - x) + at(after, after, cell) * x) * y
    far = (at(cell, cell, after) * (1 - x) + at(after, cell, after) * x) * (1 - y) + \
          (at(cell, after, after) * (1 - x) + at(after, after, after) * x) * y
    return near * (1 - z) + far * z


def clouds(points, seed, octaves=6, gain=0.5):
    total, weight, size = 0.0, 0.0, 1.0
    for i in range(octaves):
        total = total + noise(points + i * 17.3, seed + i) * size
        weight += size
        size *= gain
        points = points * 2.03
    return total / weight


def galaxy(d):
    pole = np.array([0.35, 0.72, 0.6])
    pole /= np.linalg.norm(pole)
    core = np.cross(pole, (0.0, 0.0, 1.0))
    core /= np.linalg.norm(core)
    lat = d @ pole
    towards = np.clip(d @ core * 0.5 + 0.5, 0, 1)
    wisp = clouds(d * 5.0 + 9, 3)
    fine = clouds(d * 16.0 + 4, 11)
    width = 0.10 + 0.13 * towards ** 3
    band = np.exp(-(lat / width) ** 2) * (0.35 + 1.1 * towards ** 2)
    dust = np.clip(1.6 - np.abs(lat + (wisp - 0.5) * 0.22) / 0.035, 0, 1) * np.clip(fine * 2.4 - 0.55, 0, 1)
    light = band * np.clip(wisp * 2.2 - 0.55, 0, 1.2) * (0.55 + fine * 0.9) * (1 - dust * 0.85)
    warm = np.array([1.0, 0.86, 0.70]) * towards[..., None] + np.array([0.66, 0.78, 1.0]) * (1 - towards[..., None])
    haze = np.clip(clouds(d * 2.2 + 30, 21) - 0.52, 0, 1)[..., None] * np.array([0.010, 0.004, 0.012])
    return light[..., None] * warm * 0.030 + haze, band


def stars(picture, band):
    rng = np.random.default_rng(7)
    count = 15000
    way = rng.normal(size=(count * 3, 3))
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    lon = np.arctan2(way[:, 0], -way[:, 2])
    column = ((lon / (2 * np.pi) + 0.5) * WIDTH).astype(int) % WIDTH
    row = np.clip(((0.5 - np.arcsin(way[:, 1]) / np.pi) * HEIGHT).astype(int), 0, HEIGHT - 1)
    # Thicker towards the galaxy.
    keep = rng.random(len(way)) < 0.22 + 0.7 * band[row, column]
    lon, way = lon[keep][:count], way[keep][:count]
    # Ten times as many for every step fainter, near enough.
    light = np.minimum(0.016 * (1 - rng.random(len(way))) ** -0.82, 26.0)
    heat = rng.random(len(way))
    colours = np.array([[1.0, 0.72, 0.48], [1.0, 0.90, 0.78], [0.96, 0.97, 1.0], [0.72, 0.82, 1.0]])
    at = heat * 3
    low = np.minimum(at.astype(int), 2)
    colour = colours[low] * (1 - (at - low))[:, None] + colours[low + 1] * (at - low)[:, None]
    for i in range(len(way)):
        lat = np.arcsin(way[i, 1])
        x, y = (lon[i] / (2 * np.pi) + 0.5) * WIDTH - 0.5, (0.5 - lat / np.pi) * HEIGHT - 0.5
        stretch = 1 / max(np.cos(lat), 0.05)
        sigma = 0.46 + 0.13 * np.log1p(light[i])
        reach = int(3 * sigma + 1)
        wide = min(int(reach * stretch) + 1, 60)
        rows = np.arange(max(0, int(y) - reach), min(HEIGHT, int(y) + reach + 2))
        columns = np.arange(int(x) - wide, int(x) + wide + 2)
        spot = np.exp(-((columns - x) / stretch) ** 2 / (2 * sigma ** 2))[None, :] * np.exp(-(rows - y) ** 2 / (2 * sigma ** 2))[:, None]
        picture[np.ix_(rows, columns % WIDTH)] += spot[..., None] * colour[i] * light[i]


def planet(d):
    """The planet over the sky: its colour, and how much of the sky it hides."""
    radius = np.sin(PLANET_SIZE)
    along = d @ PLANET
    off = np.sqrt(np.clip(1 - along ** 2, 0, None))
    near = along > 0
    # Its edge, softened over a pixel, and the air standing above it.
    pixel = 2 * np.pi / d.shape[1]
    angle = np.arccos(np.clip(along, -1, 1))
    cover = np.clip((PLANET_SIZE - angle) / pixel + 0.5, 0, 1) * near
    depth = along - np.sqrt(np.clip(radius ** 2 - off ** 2, 0, None))
    normal = d * depth[..., None] - PLANET
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    tilt = np.array([0.30, 0.90, 0.31])
    tilt /= np.linalg.norm(tilt)
    height = normal @ tilt
    warp = clouds(normal * np.array([3.0, 3.0, 3.0]) + 5, 31)
    swirl = clouds(normal * 9.0 + warp[..., None] * 3.0, 41, 7, 0.55)
    streak = clouds(np.stack([height * 26 + warp * 3.4 + swirl * 1.7, normal[..., 0] * 1.6 + swirl, normal[..., 2] * 1.6], -1), 51, 5)
    broad = clouds(np.stack([height * 7 + warp * 1.1, np.zeros_like(height) + 3.7, np.zeros_like(height)], -1), 61, 3)
    tones = np.array([[0.105, 0.060, 0.038], [0.30, 0.185, 0.115], [0.53, 0.40, 0.285], [0.66, 0.60, 0.52]])
    t = np.clip((broad * 0.62 + streak * 0.55 - 0.27) * 2.0 + (swirl - 0.5) * 0.45, 0, 1) * 2.999
    i = t.astype(int)
    colour = tones[i] * (1 - (t - i))[..., None] + tones[i + 1] * (t - i)[..., None]
    # Pale and blue towards the poles.
    pole = np.clip((np.abs(height) - 0.62) * 2.6, 0, 1)[..., None]
    colour = colour * (1 - pole * 0.55) + np.array([0.20, 0.24, 0.29]) * pole * 0.55
    sun = normal @ STAR
    day = np.clip(sun * 1.05 + 0.03, 0, None) ** 0.85
    facing = np.clip(-(normal * d).sum(-1), 0, 1)
    dusk = np.exp(-((sun - 0.03) / 0.10) ** 2)[..., None] * np.array([0.10, 0.030, 0.008])
    rim = (1 - facing) ** 3.5 * np.clip(sun + 0.25, 0, 1)
    colour = colour * day[..., None] * (0.35 + 0.65 * facing[..., None] ** 0.45) + dusk * 0.7 + rim[..., None] * np.array([0.20, 0.26, 0.34]) * 0.55
    # A thin bright line of air beyond the edge, on the day side.
    edge = d - PLANET * along[..., None]
    edge /= np.maximum(np.linalg.norm(edge, axis=-1, keepdims=True), 1e-6)
    lit = np.clip(edge @ STAR + 0.25, 0, 1)
    air = np.exp(-np.clip(angle - PLANET_SIZE, 0, None) / 0.0075) * lit * (1 - cover) * near
    return colour * 0.62, cover, air[..., None] * np.array([0.10, 0.15, 0.22])


def main():
    d = directions(WIDTH, HEIGHT)
    picture, band = galaxy(d)
    picture = picture + np.array([0.00035, 0.0004, 0.0006])
    stars(picture, band)
    colour, cover, air = planet(d)
    picture = picture * (1 - cover[..., None]) + colour * cover[..., None] + air
    picture = np.clip(picture, 0, 1)
    encoded = np.where(picture <= 0.0031308, picture * 12.92, 1.055 * picture ** (1 / 2.4) - 0.055)
    rng = np.random.default_rng(1)
    encoded = encoded * 255 + rng.random(encoded.shape)
    image = Image.fromarray(np.clip(encoded, 0, 255).astype(np.uint8))
    path = HERE.parents[1] / "assets" / "textures" / "sky.jpg"
    image.save(path, "JPEG", quality=90, subsampling=0, optimize=True, progressive=False)
    print(path.name, path.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
