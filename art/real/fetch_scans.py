#!/usr/bin/env python3
"""Fetches the photo-scanned surfaces DRIFT's materials are mixed from.

All of them are from ambientCG (https://ambientcg.com), released under CC0 1.0.
They go to `art/real/scans/`, which git ignores: what the game ships is what
`surfaces.py` mixes from them, and that is inside the committed models."""
import io
import pathlib
import urllib.request
import zipfile

SCANS = pathlib.Path(__file__).resolve().parent / "scans"
NAMES = ("PaintedMetal002", "MetalPlates013", "DiamondPlate008C", "Metal046B", "Metal032",
         "Rubber004", "Fabric030", "Rust004", "MetalWalkway014")
KEPT = ("Color", "NormalGL", "Roughness", "Metalness", "AmbientOcclusion", "Opacity", "Displacement")


def main():
    for name in NAMES:
        folder = SCANS / name
        if folder.exists():
            continue
        address = f"https://ambientcg.com/get?file={name}_1K-JPG.zip"
        request = urllib.request.Request(address, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request) as reply:
            pack = zipfile.ZipFile(io.BytesIO(reply.read()))
        folder.mkdir(parents=True)
        for kind in KEPT:
            member = f"{name}_1K-JPG_{kind}.jpg"
            if member in pack.namelist():
                (folder / f"{kind}.jpg").write_bytes(pack.read(member))
        print("fetched", name)


if __name__ == "__main__":
    main()
