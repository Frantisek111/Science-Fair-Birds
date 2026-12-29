"""Rebuild and screen an editable, local Blender cut from the measured reel."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import assemble
import edit
import line_index
import mix
from robin_cast import CREDIT
import watch


def cuts(shots, first):
    """Split at every lens cut. Source filenames stay globally numbered."""
    for ctx in shots:
        edges = (0, *ctx.cuts, ctx.n)
        for index, (a, b) in enumerate(zip(edges, edges[1:]), 1):
            name = f"{ctx.id}  {ctx.label}"
            if ctx.cuts:
                name += f"  {index}"
            yield name, ctx.start+a-first, ctx.start+b-first


def note(title, body):
    page = bpy.data.texts.new(title)
    page.write(body)
    page.use_fake_user = True
    return page


def view():
    """Leave a large picture monitor and a strip timeline on the opening screen."""
    window = bpy.context.window
    screen = window.screen if window else bpy.data.screens.get("Layout")
    if not screen:
        return
    candidates = [area for area in screen.areas if area.type == "VIEW_3D"]
    if not candidates:
        return
    area = max(candidates, key=lambda a: a.width*a.height)
    area.type = "SEQUENCE_EDITOR"
    space = area.spaces.active
    space.view_type = "SEQUENCER_PREVIEW"
    space.show_region_ui = False
    if window and not bpy.app.background:
        for region in area.regions:
            if region.type in {"WINDOW", "PREVIEW"}:
                with bpy.context.temp_override(window=window, area=area, region=region):
                    fit = (bpy.ops.sequencer.view_all if region.type == "WINDOW" else
                           bpy.ops.sequencer.view_all_preview)
                    if fit.poll():
                        fit()


def build(args, target, info, clock, scenes, paths, ticks, index):
    scene = bpy.context.scene
    if bpy.data.filepath or (scene.sequence_editor and len(scene.sequence_editor.strips)):
        raise ValueError("Start in a fresh factory scene with no project open")
    if scene.sequence_editor:
        # Blender 5.1 creates this unused editor even at factory startup.
        scene.sequence_editor_clear()
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    scene.name = "The Hidden Hours | Edit"
    first, count = info["start"], info["pictures"]
    scene.frame_start, scene.frame_end = 1, count
    scene.frame_set(1)
    output = scene.render
    output.resolution_x, output.resolution_y = info["width"], info["height"]
    output.resolution_percentage = 100
    output.pixel_aspect_x = output.pixel_aspect_y = 1
    output.fps, output.fps_base = edit.FPS, 1
    output.use_compositing = False
    output.use_sequencer = True
    output.filepath = "//Revision/Frame_"
    output.image_settings.file_format = "PNG"
    output.image_settings.color_mode = "RGB"
    output.image_settings.color_depth = str(info["recipes"][scenes[0].id]["depth"])
    # Cycles has already transformed the saved RGB plates through AgX.
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.sequencer_colorspace_settings.name = "sRGB"
    scene.sync_mode = "AUDIO_SYNC"
    scene.use_audio_scrub = True
    scene["HH cut"] = json.dumps(clock, ensure_ascii=False)
    scene["HH global first"] = first
    scene["HH map hash"] = info["map_hash"]
    scene["HH author"] = edit.AUTHOR
    editor = scene.sequence_editor_create()
    for name, a, b in cuts(scenes, first):
        clip = editor.strips.new_image(name, str(paths[a]), 3, 1+a, fit_method="ORIGINAL")
        for path in paths[a+1:b]:
            clip.elements.append(path.name)
        clip.frame_final_duration = b-a
        # A first save has no existing .blend path from which to remap.
        clip.directory = "//"+os.path.relpath(paths[a].parent, target.parent)+os.sep
        clip.colorspace_settings.name = "sRGB"
        clip.blend_type = "REPLACE"
        clip.select = False
    for channel, filename in enumerate((mix.SCORE, mix.EFFECTS), 1):
        clip = editor.strips.new_sound(Path(filename).stem, str(args.reel/filename), channel, 1)
        clip.sound.pack()
        clip.show_waveform = True
        clip.volume = 1.
        clip.select = False
    for frame, label in ticks:
        scene.timeline_markers.new(label, frame=frame)
    # Save the short source index, not a second copy of the large shot scenes.
    entries = []
    for ctx in scenes:
        path = os.path.relpath(args.shots/f"{ctx.id}.blend", target.parent)
        entries.append(f"{ctx.start-first+1:04}   {ctx.label:12}   {path}")
    note("The Hidden Hours | Source shots", "\n".join([
        edit.TITLE, edit.AUTHOR, "", edit.QUESTION, "",
        "3   Picture cuts from the rendered cameras",
        "2   Original sound effects",
        "1   Supplied recording at normal speed", "",
        "The image strips use the rendered frames beside the edit.",
        "Both audio tracks are packed. Keep the two volumes at 1 for the approved mix.",
        "Open a camera file to edit the motion or the lettering.",
        "The starting frame numbers below refer to this edit.", "", *entries, "",
        "Observation examples in this film are labelled Demonstration data.",
        "Keep this private project and the supplied material on the production PC.",
    ]))
    note("The Hidden Hours | Robin attribution", CREDIT)
    if index:
        note(line_index.INDEX, index)
    view()


def probe(path):
    pixels = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-frames:v", "1",
        "-filter:v", "scale=320:134:flags=area,format=rgb24", "-f", "rawvideo", "-"
    ])
    return np.frombuffer(pixels, dtype=np.uint8).reshape(134, 320, 3).astype(np.int16)


def verify(args, info, scenes, paths, ticks, index, work):
    scene = bpy.context.scene
    first, count = info["start"], info["pictures"]
    if (scene.frame_start, scene.frame_end, scene.render.fps, scene.render.fps_base,
            scene.render.resolution_x, scene.render.resolution_y) != (
            1, count, edit.FPS, 1, info["width"], info["height"]):
        raise ValueError("The reopened timeline has a different clock or size")
    if sorted((m.frame, m.name) for m in scene.timeline_markers) != sorted(ticks):
        raise ValueError("The edit markers moved")
    if index and bpy.data.texts[line_index.INDEX].as_string().rstrip("\n") != index:
        raise ValueError("The vocal index changed on reopening the edit")
    if bpy.data.texts["The Hidden Hours | Robin attribution"].as_string().strip() != CREDIT.strip():
        raise ValueError("Check the robin credit in the timeline")
    strips = scene.sequence_editor.strips
    expected = list(cuts(scenes, first))
    if len(strips) != len(expected)+2 or any(s.mute for s in strips):
        raise ValueError("Unexpected or muted channel")
    for name, a, b in expected:
        clip = strips[name]
        if (clip.type, clip.channel, clip.frame_final_start, clip.frame_final_end) != (
                "IMAGE", 3, a+1, b+1):
            raise ValueError(f"Incorrect image handles at {name}")
        folder = Path(bpy.path.abspath(clip.directory)).resolve()
        if not clip.directory.startswith("//") or [
            folder/element.filename for element in clip.elements
        ] != paths[a:b]:
            raise ValueError(f"Broken picture sequence in {name}")
    for channel, filename in enumerate((mix.SCORE, mix.EFFECTS), 1):
        clip = strips[Path(filename).stem]
        if (clip.type, clip.channel, clip.frame_final_start, clip.frame_final_end) != (
                "SOUND", channel, 1, count+1):
            raise ValueError(f"Check soundtrack duration for {filename}")
        packed = clip.sound.packed_file
        if (not packed or clip.volume != 1. or
                sha256(packed.data).hexdigest() != assemble.digest(args.reel/filename)):
            raise ValueError(f"Unpacked or different {filename}")
    test = work/"check.wav"
    if "FINISHED" not in bpy.ops.sound.mixdown(
            filepath=str(test), container="WAV", codec="PCM", format="S24",
            channels="STEREO", mixrate=edit.RATE, accuracy=256):
        raise RuntimeError("Blender could not mix the reopened sound strips")
    reference = mix.decode(args.reel/mix.COMBINED)
    actual = mix.decode(test)
    if len(reference) != count*edit.SAMPLES:
        raise ValueError("The WAV duration differs from the picture count")
    sync = assemble.timing_error(reference, actual)
    error = float(np.sqrt(np.mean((reference-actual[:len(reference)])**2)))
    if error > .0001:
        raise ValueError(f"Reopened mix differs from the approved stems by {error:.6f} RMS")
    print("Reopened mix", sync, "RMS difference", error, flush=True)
    probes = {frame-1 for frame, label in ticks
              if label.split()[0] in ("Contact", "Capture", "Key", "Tap", "L01", "L30")}
    for i in sorted({0, count-1, *(a for _, a, _ in expected), *probes}):
        scene.frame_set(1+i)
        output = work/"edit.png"
        scene.render.filepath = str(output)
        if "FINISHED" not in bpy.ops.render.render(write_still=True):
            raise RuntimeError(f"Blender could not inspect picture {i}")
        difference = abs(probe(output) - probe(paths[i]))
        print("Edit check", i+1, paths[i].name, float(difference.mean()), flush=True)
        if difference.mean() > 1.5 or np.percentile(difference, 99) > 5:
            raise ValueError(f"Check the colour transform and source index at {i+1}")
    print("Verified", count, "pictures,", len(expected), "cuts,", len(ticks), "markers")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("map", "reel", "frames", "shots", "out"):
        parser.add_argument("--"+name, type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    for key, path in vars(args).items():
        setattr(args, key, path.resolve())
    target = args.out
    if (os.name != "nt" or target.exists() or target.suffix.lower() != ".blend"
            or any(path.is_relative_to(HERE.parent) for path in vars(args).values())):
        parser.error("Choose private locations on Windows and a new Blender file")
    info = json.loads((args.reel/"audit.json").read_text(encoding="utf-8-sig"))
    clock = edit.read(args.map)
    if info["map_hash"] != assemble.digest(args.map):
        parser.error("The original screening map is required")
    watch.programme(clock, info)
    scenes = [edit.scene(clock, sid) for sid in info["ids"]]
    paths, _, recipes = assemble.pictures(args.frames, args.shots, scenes)
    if recipes != info["recipes"]:
        parser.error("Use the original shot projects and exact rendered pictures")
    sections = line_index.read(args.map, clock, info)
    index = line_index.reference(sections) if sections else None
    ticks = line_index.markers(clock, info, sections)
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as temp:
        work = Path(temp)
        # Stage alongside the final file to keep relative paths stable.
        staged = target.with_name(work.name+"-"+target.name)
        if staged.exists():
            raise FileExistsError("Use a new private destination")
        build(args, target, info, clock, scenes, paths, ticks, index)
        if "FINISHED" not in bpy.ops.wm.save_as_mainfile(
                filepath=str(staged), copy=True, compress=True, relative_remap=False):
            raise RuntimeError("Could not save the private edit")
        if "FINISHED" not in bpy.ops.wm.open_mainfile(
                filepath=str(staged), load_ui=False, use_scripts=False):
            raise RuntimeError("Could not reopen the private edit")
        verify(args, info, scenes, paths, ticks, index, work)
        staged.rename(target)
    print("Verified edit saved", target.name, flush=True)


if __name__ == "__main__":
    main()
