#!/usr/bin/env python3
"""Takes the picture each of DRIFT's rooms reflects: `assets/textures/*-light.jpg`.

    pip install bpy numpy pillow      # Blender as a Python module
    python3 art/real/rooms_light.py

Cycles looks all round from the middle of the cabin, the airlock and the ruin,
with the light of the scene's own lamps bouncing about in the models that
`station.py` built. The game lights its surfaces with these, so a wall takes the
colour of the floor beside it and metal mirrors the lamps. Prints how much light
each picture's white stands for, which goes into `ROOM_LIGHT` in `hold.py`."""
import math
import pathlib
import sys

import bpy
import numpy as np
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import hold  # noqa: E402

ASSETS = HERE.parents[1] / "assets"
half = (hold.LENGTH / 2, hold.HEIGHT / 2, hold.WIDTH / 2)
ROOMS = {
    "cabin": tuple((a + b) / 2 for a, b in zip(*hold.CABIN)),
    "chamber": tuple((a + b) / 2 for a, b in zip(*hold.CHAMBER)),
    "ruin": (hold.HOLD_OFFSET, 0.0, 0.0),
}


def blender(p):
    """The scene's metres, Y up, as Blender's, Z up."""
    return (p[0], -p[2], p[1])


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name in ("refuge", "ruin"):
        bpy.ops.import_scene.gltf(filepath=str(ASSETS / "models" / f"{name}.glb"))
    door = ASSETS / "models" / "door.glb"
    for x in ((hold.CABIN[1][0] + hold.CHAMBER[0][0]) / 2, hold.CHAMBER[1][0] + hold.WALL / 2):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(door))
        for thing in set(bpy.data.objects) - before:
            if thing.parent is None:
                thing.location = blender((x, (hold.DECK + hold.DOOR_TOP) / 2, sum(hold.DOOR_Z) / 2))
    # The lamps: the scene's point lights, as Blender counts light. A light of
    # one a metre away leaves a white wall as bright as this many watts do.
    for part in hold.scene()["entities"]:
        light = part.get("components", {}).get("sindri.light")
        if not light or light["kind"] != "point" or part["id"].startswith(("alarm", "shuttle", "wreck")):
            continue
        data = bpy.data.lights.new(part["id"], "POINT")
        data.energy = light["intensity"] * 4 * math.pi * math.pi
        data.color = light["color"]
        data.shadow_soft_size = 0.12
        thing = bpy.data.objects.new(part["id"], data)
        at = part["transform_3d"]["position"]
        thing.location = blender((at[0], at[1] - 0.12, at[2]))
        thing.visible_camera = False
        bpy.context.scene.collection.objects.link(thing)
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy, sun.color, sun.angle = 5.0 * math.pi, (1.0, 0.95, 0.88), 0.009
    thing = bpy.data.objects.new("sun", sun)
    from mathutils import Vector
    thing.rotation_euler = Vector(blender(hold.star_position())).to_track_quat("Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(thing)
    world = bpy.data.worlds.new("sky")
    world.use_nodes = True
    nodes, links = world.node_tree.nodes, world.node_tree.links
    picture = nodes.new("ShaderNodeTexEnvironment")
    picture.image = bpy.data.images.load(str(ASSETS / "textures" / "sky.jpg"))
    links.new(picture.outputs["Color"], nodes["Background"].inputs["Color"])
    bpy.context.scene.world = world


def main():
    build()
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 96
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.sample_clamp_indirect = 8
    scene.render.resolution_x, scene.render.resolution_y = 1024, 512
    scene.render.image_settings.file_format = "OPEN_EXR"
    scene.view_settings.view_transform = "Raw"
    camera = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
    camera.data.type = "PANO"
    camera.data.panorama_type = "EQUIRECTANGULAR"
    camera.data.clip_start = 0.02
    camera.rotation_euler = (math.radians(90), 0, 0)
    scene.collection.objects.link(camera)
    scene.camera = camera
    for name, centre in ROOMS.items():
        camera.location = blender(centre)
        out = HERE / "scans" / f"{name}.exr"
        scene.render.filepath = str(out)
        bpy.ops.render.render(write_still=True)
        expose(name)


def expose(name):
    """Writes a room's picture so that its walls, not its lamps, fill it. The
    lamps themselves go past white: the scene's own lights stand for them."""
    image = bpy.data.images.load(str(HERE / "scans" / f"{name}.exr"))
    light = np.array(image.pixels[:], dtype=np.float32).reshape(512, 1024, 4)[::-1, :, :3]
    share = np.cos((0.5 - (np.arange(512) + 0.5) / 512) * np.pi)[:, None, None]
    mean = float((light * share).mean() / share.mean())
    bright = light.max(axis=2)
    typical = float(np.average(np.minimum(bright, np.percentile(bright, 90)), weights=np.broadcast_to(share[..., 0], bright.shape)))
    white = min(float(np.percentile(bright, 98.5)), typical * 7)
    shown = np.clip(light / white, 0, 1)
    shown = np.where(shown <= 0.0031308, shown * 12.92, 1.055 * shown ** (1 / 2.4) - 0.055)
    Image.fromarray((shown * 255 + 0.5).astype(np.uint8)).save(ASSETS / "textures" / f"{name}-light.jpg", quality=90)
    print(f'"{name}": {white:.3f},  # mean {mean:.4f}')


if __name__ == "__main__":
    if "--expose" in sys.argv:
        for room in ROOMS:
            expose(room)
    else:
        main()
