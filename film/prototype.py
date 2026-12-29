"""Export one local 720p prototype from its approved Blender project.

Run inside Windows Blender as described in PROTOTYPES.md. No changes are
saved to the project. Completed frames survive an interrupted preview.
"""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from timing import ACCENT, CUTS, FPS, FRAMES, RAMP_FRAMES, edit, landing, markers


def prepare(scene, study, portrait, samples):
    if (scene.frame_start, scene.frame_end, scene.render.fps, scene.render.fps_base) != (
            1, FRAMES, FPS, 1):
        raise ValueError("Check project duration and frame rate before rendering")
    if sorted(m.frame - 1 for m in scene.timeline_markers) != markers(study):
        raise ValueError("The scene markers disagree with the chosen edit")
    if "09 | Lyrics" not in scene.collection.children:
        raise ValueError("Open the local project built with the checked captions")
    r = scene.render
    if portrait != (r.resolution_y > r.resolution_x):
        raise ValueError("The project filename and camera format disagree")
    r.resolution_x, r.resolution_y = (720, 1280) if portrait else (1280, 720)
    r.resolution_percentage = 100
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.color_depth = "8"
    r.image_settings.compression = 20
    r.use_file_extension = True
    r.use_persistent_data = True
    r.engine = "CYCLES"
    r.motion_blur_shutter = .28
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.refresh_devices()
    for device in prefs.devices:
        device.use = device.type == "OPTIX"
        if device.use:
            print("OptiX", device.name, flush=True)
    if not any(d.use for d in prefs.devices):
        raise RuntimeError("The expected Windows OptiX device is unavailable")
    scene.cycles.device = "GPU"


def render_frames(scene, study, folder):
    # The camera travels between two sets in a single frame. A centred
    # shutter must never sample that jump. Keep the toes sharp on contact.
    sharp = {0, ACCENT, landing(study), FRAMES - 1}
    for cut in CUTS[study]:
        sharp.update((cut - 1, cut))
    folder.mkdir(parents=True, exist_ok=True)
    pending = folder / "rendering.png"
    for f in range(FRAMES):
        png = folder / f"{f:04d}.png"
        if png.is_file():
            continue
        scene.frame_set(f + 1)
        if edit(study) == "capture":
            # Shorten exposure as the wing comes up, then return to the
            # regular shutter by touchdown. No time stretching of the movie.
            ramp = max(0, min(1, 1 + (f-ACCENT)/RAMP_FRAMES, (landing(study)-f)/RAMP_FRAMES))
            scene.render.motion_blur_shutter = .28 - .15*ramp
        scene.render.use_motion_blur = f not in sharp
        scene.render.filepath = str(pending)
        if "FINISHED" not in bpy.ops.render.render(write_still=True):
            raise RuntimeError(f"Render stopped at offset {f}")
        pending.replace(png)
        if f in sharp or (f + 1) % FPS == 0:
            print(f"{study}   {f+1}/{FRAMES}", flush=True)


def encode(ffmpeg, folder, movie, recording, start, gain):
    duration = FRAMES / FPS
    audio = (f"atrim=start={start}:duration={duration},asetpts=PTS-STARTPTS,"
             f"volume={gain}dB,afade=t=in:d=0.015,afade=t=out:st={duration-.06}:d=0.06")
    metadata = []
    if movie.stem.removesuffix("-portrait") == "robin":
        from robin_credit import CREDIT
        metadata = ["-metadata", "comment=" + " ".join(CREDIT.splitlines())]
    # Publish the name locally only after a complete encode. Windows rename
    # refuses to overwrite a file that has appeared while we were rendering.
    with tempfile.TemporaryDirectory(dir=movie.parent.parent) as tmp:
        output = Path(tmp) / movie.name
        subprocess.run([
            ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "warning", "-n",
            "-framerate", str(FPS), "-start_number", "0", "-i", str(folder / "%04d.png"),
            "-i", str(recording), "-map", "0:v:0", "-map", "1:a:0", "-map_metadata", "-1",
            "-t", str(duration), "-vf", "scale=out_color_matrix=bt709:out_range=tv",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
            "-af", audio, "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
            *metadata, "-movflags", "+faststart", str(output),
        ], check=True)
        output.rename(movie)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--music", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--samples", type=int, default=12)
    parser.add_argument("--gain", type=float, default=-2.5, help="Audio gain in dB")
    parser.add_argument("--start", type=float, default=4.0)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    project = Path(bpy.data.filepath)
    stem = project.stem
    study = stem.removesuffix("-portrait")
    if os.name != "nt" or study not in CUTS or not project.is_file():
        parser.error("Open a saved Daybreak study in the owner's Windows Blender")
    if not args.music.is_file() or not 0 <= args.start < float("inf"):
        parser.error("Select the local recording and a valid start in seconds")
    if args.samples < 1 or not -60 <= args.gain <= 0:
        parser.error("Check sample count and gain")
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        parser.error("Add the existing FFmpeg directory to the current shell PATH")
    movie = args.out.resolve() / (stem + ".mp4")
    if movie.exists():
        parser.error(f"{movie.name} already exists. Choose a fresh output folder")
    if args.work.resolve().is_relative_to(movie.parent):
        parser.error("Keep intermediate frames outside the review media directory")
    encoders = subprocess.check_output([ffmpeg, "-hide_banner", "-encoders"])
    if b" libx264 " not in encoders or b" aac " not in encoders:
        parser.error("Choose an FFmpeg build with the libx264 and AAC encoders")
    # A changed render recipe or edited project must get fresh frames.
    digest = hashlib.sha256(Path(__file__).read_bytes())
    with project.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    version = digest.hexdigest()[:16]
    folder = args.work.resolve() / f"{stem}-{version}-{args.samples}spp"
    movie.parent.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    prepare(scene, study, stem.endswith("-portrait"), args.samples)
    render_frames(scene, study, folder)
    encode(ffmpeg, folder, movie, args.music.resolve(), args.start, args.gain)
    print("Prototype ready for screening", movie.name, flush=True)


if __name__ == "__main__":
    main()
