"""Render an interruptible shot on the verified Windows Blender workstation."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import struct
import sys
from time import perf_counter

import bpy

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"film")]
import edit


PROFILES = {
    # Long edge, sample limit, bits per channel, adaptive threshold.
    "check": (1280, 6, 8, .075),
    "proof": (1280, 9, 8, .052),
    "animatic": (640, 3, 8, .11),
    "still": (3840, 32, 16, .025),
    "master": (3840, 20, 16, .035),
}


def optix():
    if os.name != "nt":
        raise RuntimeError("Run on the student's Windows Blender installation")
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.refresh_devices()
    cards = []
    for device in prefs.devices:
        device.use = device.type == "OPTIX"
        if device.use:
            cards.append(device.name)
    if not cards:
        raise RuntimeError("Selected Windows Blender has no available OptiX device")
    print("OptiX", ", ".join(cards), flush=True)
    return cards


def settings(scene, stage, samples=None, width=None):
    base_width, limit, depth, noise = PROFILES[stage]
    width = width or base_width
    count = samples or limit
    if count < 1 or width < 320 or width % 320:
        raise ValueError("Choose positive samples and a long edge divisible by 320")
    engine, cycles = scene.render, scene.cycles
    engine.engine = 'CYCLES'
    engine.fps, engine.fps_base = edit.FPS, 1
    engine.resolution_x, engine.resolution_y = width, width*67//160
    engine.resolution_percentage = 100
    engine.pixel_aspect_x = engine.pixel_aspect_y = 1
    engine.use_persistent_data = True
    engine.use_sequencer = False
    engine.image_settings.file_format = 'PNG'
    engine.image_settings.color_mode = 'RGB'
    engine.image_settings.color_depth = str(depth)
    engine.image_settings.compression = 12
    engine.use_file_extension = True
    engine.film_transparent = False
    cycles.device = 'GPU'
    cycles.samples = count
    cycles.use_adaptive_sampling = True
    cycles.adaptive_threshold = noise
    cycles.adaptive_min_samples = min(4, count)
    cycles.use_denoising = True
    cycles.denoiser = 'OPTIX'
    cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    cycles.max_bounces = 4
    cycles.diffuse_bounces = 2
    cycles.glossy_bounces = 2
    cycles.transmission_bounces = 4
    cycles.transparent_max_bounces = max(cycles.transparent_max_bounces, 12)
    cycles.volume_bounces = 1
    cycles.caustics_reflective = cycles.caustics_refractive = False
    cycles.sample_clamp_indirect = 5.
    return dict(stage=stage, width=width, height=engine.resolution_y, depth=depth,
                samples=count, threshold=noise)


def shutter(ctx, i):
    if ctx.sharp(i):
        return 0.
    if ctx.id == "04":
        return .32-.18*edit.smooth((ctx.u(i)-.23)/.51)
    if ctx.id == "05":
        return .13+.17*edit.smooth((i-ctx.contact)/16)
    if ctx.id in {"08", "09", "11"}:
        return .24
    return .34


def shot(scene):
    data = json.loads(scene["HH timeline"])
    edit.validate(data)
    ctx = edit.scene(data, scene["HH shot"])
    if (scene.frame_start, scene.frame_end, scene.render.fps, scene.render.fps_base) != (
            1, ctx.n, edit.FPS, 1):
        raise ValueError("The scene timeline differs from the saved edit map")
    if not scene.camera or not scene.camera.animation_data:
        raise ValueError("Missing animated shot camera")
    return ctx


def signature(path):
    digest = sha256()
    with path.open('rb') as source:
        for block in iter(lambda: source.read(1024*1024), b''):
            digest.update(block)
    return digest.hexdigest()


def complete(path, profile):
    """Only reuse images with an intact PNG envelope and the selected gate."""
    if not path.is_file() or path.stat().st_size < 72:
        return False
    with path.open("rb") as f:
        header = f.read(26)
        f.seek(-12, 2)
        trailer = f.read()
    return (header[:8] == b"\x89PNG\r\n\x1a\n" and header[12:16] == b"IHDR"
            and struct.unpack(">IIBB", header[16:26]) ==
            (profile["width"], profile["height"], profile["depth"], 2)
            and trailer == b"\0\0\0\0IEND\xaeB\x60\x82")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--stage", choices=PROFILES, required=True)
    p.add_argument("--samples", type=int)
    p.add_argument("--width", type=int)
    p.add_argument("--start", type=int, default=0, help="Local offset")
    p.add_argument("--stop", type=int, help="Exclusive local offset")
    p.add_argument("--step", type=int, default=1)
    p.add_argument("--frames", type=int, nargs="+", help="Selected local offsets")
    args = p.parse_args(sys.argv[sys.argv.index("--")+1:])
    source = Path(bpy.data.filepath)
    scene = bpy.context.scene
    ctx = shot(scene)
    if not source.is_file() or args.out.resolve().is_relative_to(HERE.parent):
        p.error("Select a saved shot and a private Windows frame folder")
    if args.step <= 0 or args.width == 0 or args.samples == 0:
        p.error("Use positive step, width and sample count")
    if args.stage == "still" and not args.frames:
        p.error("Choose individual frames for the full-size proof")
    stop = ctx.n if args.stop is None else args.stop
    frames = list(dict.fromkeys(args.frames or range(args.start, stop, args.step)))
    if not frames or min(frames) < 0 or max(frames) >= ctx.n:
        p.error(f"Choose offsets 0 through {ctx.n-1} for scene {ctx.id}")
    cards = optix()
    config = settings(scene, args.stage, args.samples, args.width)
    directory = args.out.resolve()/ctx.id
    directory.mkdir(parents=True, exist_ok=True)
    info = dict(**config, source=signature(source), recipe=signature(Path(__file__)),
                clock=signature(HERE/"edit.py"), version=bpy.app.version_string,
                devices=cards, first=ctx.start, frames=ctx.n, shot=ctx.id)
    receipt = directory/"recipe.json"
    if receipt.exists():
        if json.loads(receipt.read_text(encoding="utf-8")) != info:
            p.error("Different source or quality settings. Select a fresh frame folder.")
    else:
        if any(directory.glob("*.png")):
            p.error("Select an empty destination or a matching frame sequence")
        with receipt.open("x", encoding="utf-8") as file:
            json.dump(info, file, indent=2)
    pending = directory/"in-progress.png"
    started = perf_counter()
    done = 0
    for i in frames:
        output = directory/f"{ctx.start+i:06}.png"
        if complete(output, config):
            continue
        scene.frame_set(i+1)
        opening = shutter(ctx, i)
        scene.render.use_motion_blur = opening > 0 and args.stage not in {"check", "animatic"}
        scene.render.motion_blur_shutter = opening
        scene.render.filepath = str(pending)
        before = perf_counter()
        if 'FINISHED' not in bpy.ops.render.render(write_still=True) or not complete(pending, config):
            raise RuntimeError(f"Unfinished image at {ctx.id} offset {i}")
        pending.replace(output)
        done += 1
        if len(frames) < 20 or done == 1 or done % edit.FPS == 0:
            print("Picture", ctx.id, i, output.name, f"{perf_counter()-before:.2f}s",
                  "mean", round((perf_counter()-started)/done, 3), flush=True)
    print("Complete", ctx.id, "new", done, "reused", len(frames)-done,
          "seconds", round(perf_counter()-started, 3), flush=True)


if __name__ == "__main__":
    main()
