"""Expose individual full-size photographs from the privately screened cameras."""
import argparse
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import edit
import render
from robin_cast import CREDIT


# Offsets within each shot, before Blender adds one. Keep the 07 sensor image
# intact in Assets. Its companion still here looks back at the objective.
SELECTS = {
    "01": [(110, "First light")],
    "02": [(68, "Bamboo in frost")],
    "03": [(82, "Eurasian robin")],
    "04": [(138, "Wide wings")],
    "05": [(75, "The second foot")],
    "06": [(95, "Sunflower seed")],
    "07": [(44, "Inside the lens")],
    "08": [(140, "A new visit - demonstration")],
    "09": [(126, "Enter")],
    "10e": [(40, "Afternoon light")],
    "11": [(419, "Visits by hour - demonstration")],
    "12": [(217, "Leaving the rail"), (460, "The Hidden Hours")],
}


def credit(folder):
    line = (f"{edit.TITLE}\n{edit.AUTHOR}\n\n"
            "Private production stills. Tables and charts use demonstration data.\n\n"
            + CREDIT + "\n")
    file = folder/"Credit.txt"
    if not file.exists():
        with file.open("x", encoding="utf-8") as out:
            out.write(line)
    if file.read_text(encoding="utf-8") != line:
        raise ValueError("Keep earlier credits intact and choose a new folder")


def check_camera(scene, ctx, source, audit):
    data = json.loads(scene["HH timeline"])
    info = json.loads(audit.read_text(encoding="utf-8-sig"))
    recipe = info["recipes"][ctx.id]
    original = render.signature(source)
    if (data.get("version") != "MapV2" or data["frames"] != info["pictures"]
            or info["ids"] != list(edit.BOARD) or info["start"] != 0
            or recipe["stage"] != "animatic" or recipe["source"] != original
            or (recipe["shot"], recipe["first"], recipe["frames"]) != (ctx.id, ctx.start, ctx.n)
            or scene.view_settings.view_transform != "AgX"):
        raise ValueError("Use the camera from the approved complete animatic")
    letters = scene.collection.children["Voice • " + ctx.id]
    voices = {o for o in scene.objects if "voice_lines" in o}
    if (not voices or voices != set(letters.all_objects)
            or any(tuple(o.users_collection) != (letters,) for o in voices)):
        raise ValueError("Expected a separate vocal collection")
    # A collection exclusion covers the shutter interval too. Individual
    # visibility switches are keyframed and could turn back on at a subframe.
    letters.hide_render = True
    if ctx.id == "11" and not any(o.type == "FONT" and o.data.body == "Demonstration data"
                                  for o in scene.objects if o not in voices):
        raise ValueError("Missing demonstration label")
    return original


def expose(scene, ctx, i, output, config, original, device):
    scene.frame_set(i+1)
    opening = render.shutter(ctx, i)
    scene.render.use_motion_blur = opening > 0
    scene.render.motion_blur_shutter = opening
    started = perf_counter()
    with TemporaryDirectory(dir=output.parent) as tmp:
        image = Path(tmp)/"Picture.png"
        scene.render.filepath = str(image)
        if ("FINISHED" not in bpy.ops.render.render(write_still=True)
                or not render.complete(image, config)):
            raise RuntimeError(f"Check the exposure in {ctx.id} at {i}")
        record = dict(**config, shot=ctx.id, source=original, frame=i+1,
                      global_offset=ctx.start+i, sha256=render.signature(image),
                      version=bpy.app.version_string, device=device, shutter=opening,
                      lens=scene.camera.data.lens, seconds=round(perf_counter()-started, 2))
        receipt = Path(tmp)/"Picture.json"
        receipt.write_text(json.dumps(record, indent=2), encoding="utf-8")
        # Windows rename protects a picture that appeared during this exposure.
        image.rename(output)
        receipt.rename(output.parent/"Index"/(output.stem+".json"))
    print("Exposure", output.name, "camera frame", i+1, "seconds", record["seconds"], flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--audit", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--samples", type=int, default=48)
    p.add_argument("--offset", type=int, help="Override with one local zero-based offset")
    args = p.parse_args(sys.argv[sys.argv.index("--")+1:])
    source = Path(bpy.data.filepath).resolve()
    audit, dest = args.audit.resolve(), args.out.resolve()
    if (os.name != "nt" or not bpy.app.background or not source.is_file()
            or not audit.is_file() or args.samples < 1
            or any(path.is_relative_to(HERE.parent) or len(path.drive) != 2
                   for path in (source, audit, dest))):
        p.error("Use a saved private camera and local folders on the Windows PC")
    scene = bpy.context.scene
    ctx = render.shot(scene)
    choices = SELECTS.get(ctx.id, ())
    if args.offset is not None:
        choices = [(args.offset, f"Frame {args.offset+1:04d}")]
    if not choices or any(i < 0 or i >= ctx.n for i, _ in choices):
        p.error("Choose an offset within this camera")
    original = check_camera(scene, ctx, source, audit)
    files = [(i, dest/f"{ctx.id} - {name}.png") for i, name in choices]
    if any(path.exists() or (dest/"Index"/(path.stem+".json")).exists() for _, path in files):
        p.error("Choose a new still folder to preserve an earlier selection")
    (dest/"Index").mkdir(parents=True, exist_ok=True)
    credit(dest)
    device = render.optix()
    config = render.settings(scene, "still", args.samples)
    for i, output in files:
        expose(scene, ctx, i, output, config, original, device)
    if render.signature(source) != original:
        raise ValueError("Camera file changed during exposure")


if __name__ == "__main__":
    main()
