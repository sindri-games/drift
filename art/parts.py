#!/usr/bin/env python3
"""Builds DRIFT's two parts made of light, under `assets/models/`: the flame a
thruster shows while it fires, and the target marker. What they belong to is in
`art/real/props.py`. Everything is drawn from fixed numbers, so re-running this
changes nothing.
"""
import pathlib
import sys

TOOLS = pathlib.Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))

from glb import Material, Mesh  # noqa: E402

MODELS = pathlib.Path(__file__).resolve().parent.parent / "assets" / "models"

MATERIALS = {
    "flame": Material("#000000", emissive="#4f8dff", strength=5.0),
    "flame-core": Material("#000000", emissive="#dfeaff", strength=20.0),
    "marker": Material("#000000", emissive="#ffc23d", strength=3.0),
}


def flame():
    """The exhaust: a glowing cone beyond the nozzle, shown while firing."""
    mesh = Mesh()
    mesh.cylinder("flame", (0, 0, -0.75), 0.3, 0.7, top=0.04, segments=24, rotation=(90, 0, 0))
    mesh.cylinder("flame-core", (0, 0, -0.6), 0.16, 0.4, top=0.02, segments=20, rotation=(90, 0, 0))
    mesh.write(MODELS / "flame.glb", MATERIALS, name="flame")


def marker():
    """Four glowing corner brackets around a point: what ACTION will use."""
    mesh = Mesh()
    for x in (-1, 1):
        for y in (-1, 1):
            mesh.box("marker", (x * 0.14, y * 0.18, 0), (0.08, 0.015, 0.015))
            mesh.box("marker", (x * 0.18, y * 0.14, 0), (0.015, 0.08, 0.015))
    mesh.write(MODELS / "marker.glb", MATERIALS, name="marker")


def main():
    MODELS.mkdir(parents=True, exist_ok=True)
    flame()
    marker()


if __name__ == "__main__":
    main()
