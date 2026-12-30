"""Assemble the five existing V11 takes on Windows after the six still reviews."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import assemble
import edit
import finish
import mix
import render
import timeline
from v11 import angles, develop, expose
from v11.check_bird import CLOCK
from v11.contract import CONTACT, FPS, LAUNCH, PROOF, SECOND_CONTACT

FIRST, LAST = PROOF
COUNT = LAST-FIRST+1
SAMPLES = COUNT*edit.SAMPLES
STEMS = (mix.SCORE, mix.EFFECTS, mix.COMBINED)
NAME = "The Hidden Hours - Landing"
EVENTS = {LAUNCH: "Lift", CONTACT: "Near foot", SECOND_CONTACT: "Far foot"}


def _inputs():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for key in ("home", "input", "out"):
        parser.add_argument("--"+key, type=Path, required=True)
    parser.add_argument("--audio", default="GreatTit01")
    sep = sys.argv.index("--")
    options = parser.parse_args(sys.argv[sep+1:])
    flags = set(sys.argv[:sep])
    if (os.name != "nt" or bpy.app.version[:3] != (5, 1, 2) or not bpy.app.background
            or bpy.data.filepath or not {"--factory-startup", "--disable-autoexec"} <= flags
            or flags & {"-y", "--enable-autoexec"}):
        parser.error("Use a new Windows Blender 5.1.2 background process with scripts disabled")
    home = options.home.resolve(strict=True)
    root = (home/"Film"/"V11").resolve(strict=True)
    if (not options.home.is_absolute() or home.drive.startswith(chr(92))
            or root != home/"Film"/"V11" or root.is_relative_to(HERE.parent.parent)
            or not options.audio.isascii() or not options.audio.isalnum()
            or render.signature(home/"Private"/"MapV2"/"edit.json") != CLOCK):
        parser.error("Use the existing private Windows V11 and original edit")
    audio = root/"Audio"/options.audio
    src, dest = (develop._folder(root, p) for p in (options.input, options.out))
    if (audio.resolve(strict=True) != audio or not src.is_dir() or os.path.lexists(dest)
            or src != root/options.input or dest != root/options.out
            or src.is_relative_to(dest) or dest.is_relative_to(src)
            or not all(p.is_relative_to(root/"Tests") for p in (src, dest))):
        parser.error("Choose separate private Tests directories and a new destination")
    if shutil.disk_usage(root).free < 2*1024**3:
        raise OSError("Keep room for checks and temporary files")
    return root, src, dest, audio


def _plates(root, src):
    """Check all provenance without resuming or altering an exposure."""
    master = render.signature(src/"recipe.json")
    recipe = expose._json(src/"recipe.json")
    gate = recipe["gate"]
    if ((recipe["clock"], recipe["first"], recipe["stop"], recipe["fps"],
         recipe["detail"], recipe["light"]) != (CLOCK, FIRST, LAST+1, FPS, "hero", "day")
            or gate["depth"] != 16 or gate["width"]*67 != gate["height"]*160):
        raise ValueError("Check clock, camera gate or lighting of the private exposure")
    sources, pictures = {}, []
    for cut in angles.CUTS:
        path = src/"Cameras"/(cut.name+".json")
        camera = expose._json(path)
        key = render.signature(path)
        build = develop._folder(root, Path(camera["source"]))
        if not build.is_relative_to(root/"Tests"):
            raise ValueError("Use V11 landing camera projects")
        study = expose._json(build/"study.json")
        blend = build/(cut.kind+".blend")
        if (camera["series"] != master or camera["name"] != cut.name
                or camera["first"] != cut.first or camera["stop"] != cut.stop
                or camera["profile"] != render.signature(build/"study.json")
                or blend.resolve() != blend or camera["project"] != render.signature(blend)
                or study["project"] != camera["project"] or study["angle"] != cut.name
                or study["kind"] != cut.kind or study["clock"] != CLOCK or not study["words"]
                or study["component"] != "all" or study["sharp"] or not study["shutter"] > 0
                or study["shutter"] != camera["shutter"] or study["daylight"] != recipe["daylight"]
                or study["winter_sky"] != recipe["winter_sky"]
                or study["take"] != dict(first=cut.first, stop=cut.stop)
                or study["settings"] != camera["settings"] or study["code"] != recipe["code"]
                or any(camera["settings"][k] != v for k, v in gate.items())):
            raise ValueError(f"Check the saved camera and receipt for {cut.name}")
        sources[cut.name] = blend
        for frame in range(cut.first, cut.stop):
            row = expose._json(src/"Receipts"/f"{frame:06}.json")
            picture = src/"Frames"/f"{frame:06}.png"
            marks = [[a, b] for a, b, start, stop in angles.PAGES if start <= frame < stop]
            if (frame != FIRST+len(pictures) or row["frame"] != frame
                    or row["camera"] != key or row["lens"] != cut.focal
                    or row["marks"] != marks or not row["focus"] > 0
                    or picture.resolve() != picture or not render.complete(picture, gate)
                    or render.signature(picture) != row["picture"]):
                raise ValueError(f"Review receipt and picture at {frame}")
            pictures.append(picture)
    if len(pictures) != COUNT or set((src/"Frames").glob("*.png")) != set(pictures):
        raise ValueError("Review the full set of 240 consecutive plates")
    return master, gate, sources, pictures


def _sound(audio, out):
    """Take a sample-exact excerpt with a 10 ms taper only at the two new edges."""
    start = FIRST*edit.SAMPLES
    timing = expose._json(audio/"timing.json")
    paths = [audio/name for name in STEMS]
    if (timing["clock"] != CLOCK or timing["first_contact"] != CONTACT*edit.SAMPLES
            or timing["samples"] != 120*edit.RATE
            or timing["max_peak_error_samples"] > 1 or any(p.resolve() != p for p in paths)
            or timing["output"] != [render.signature(p) for p in paths]):
        raise ValueError("Use the verified private recording, effects and screening mix")
    n = edit.RATE//100
    fade = np.sin(np.linspace(0, np.pi/2, n, dtype=np.float32))[:, None]**2
    tracks = []
    for path in paths:
        excerpt = mix.decode(path, start, start+SAMPLES)
        excerpt[:n] *= fade
        excerpt[-n:] *= fade[::-1]
        mix.save(out/path.name, excerpt)
        actual = mix.decode(out/path.name)
        if (len(actual) != SAMPLES or not np.array_equal(excerpt[n:-n], actual[n:-n])
                or np.max(abs(excerpt-actual)) > 1.1*2**-23):
            raise ValueError("Private excerpt did not survive PCM24 round trip")
        tracks.append(actual)
    if np.max(abs(tracks[2]-tracks[0]-tracks[1])) > 5*2**-23:
        raise ValueError("The two editable stems differ from the screening mix")
    return tracks[2]


def _ticks():
    ticks = [(f-FIRST+1, name) for f, name in EVENTS.items()]
    ticks += [(cut.first-FIRST+1, cut.name.title()) for cut in angles.CUTS]
    for line, part, first, stop in angles.PAGES:
        ticks.append((max(first, FIRST)-FIRST+1, f"Vocal {line:02}.{part}"))
        if stop <= LAST and not any(p[2] == stop for p in angles.PAGES):
            ticks.append((stop-FIRST+1, f"Rest after {line:02}.{part}"))
    return sorted(ticks)


def _build(out, master, gate, sources, pictures):
    scene = bpy.context.scene
    if scene.sequence_editor:
        if len(scene.sequence_editor.strips):
            raise ValueError("Start with an empty factory file")
        scene.sequence_editor_clear()
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    scene.name = NAME
    scene.frame_start, scene.frame_end = 1, COUNT
    scene["First absolute picture"] = FIRST
    scene["Exposure SHA256"], scene["MapV2"] = master, CLOCK
    r = scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = gate["width"], gate["height"], 100
    r.fps, r.fps_base = FPS, 1
    r.pixel_aspect_x = r.pixel_aspect_y = 1
    r.use_compositing, r.use_sequencer = False, True
    r.filepath = "//Revision/Frame_"
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.color_depth = "16"
    # The RGB plates already carry the AgX display transform.
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.sequencer_colorspace_settings.name = "sRGB"
    scene.sync_mode, scene.use_audio_scrub = "AUDIO_SYNC", True
    strips = scene.sequence_editor_create().strips
    lines = [edit.TITLE, edit.AUTHOR, "Great tit  /  Parus major", "",
             "Frame 1 is absolute picture 480. The two feet land at 203 and 205.",
             "Keep channels 1 and 2 at unity to match the private screening.",
             "The relative image paths reference the existing exposure.",
             "To edit the animation or the spatial lettering, open these camera files.", ""]
    for cut in angles.CUTS:
        files = pictures[cut.first-FIRST:cut.stop-FIRST]
        start = cut.first-FIRST+1
        clip = strips.new_image(cut.name, str(files[0]), 3, start, fit_method="ORIGINAL")
        for path in files[1:]:
            clip.elements.append(path.name)
        clip.frame_final_duration = len(files)
        clip.directory = "//"+os.path.relpath(files[0].parent, out)+os.sep
        clip.colorspace_settings.name = "sRGB"
        clip.blend_type = "REPLACE"
        clip.select = False
        lines.append(f"{start:03}   {cut.name:8}   {os.path.relpath(sources[cut.name], out)}")
    for channel, stem in enumerate(STEMS[:2], 1):
        clip = strips.new_sound(Path(stem).stem, str(out/stem), channel, 1)
        clip.sound.pack()
        clip.volume, clip.show_waveform, clip.select = 1., True, False
    for frame, name in _ticks():
        scene.timeline_markers.new(name, frame=frame)
    timeline.note("Landing | Sources", "\n".join(lines))
    timeline.view()
    scene.frame_set(1)
    target = out/(NAME+".blend")
    if "FINISHED" not in bpy.ops.wm.save_as_mainfile(filepath=str(target), copy=True,
                                                      compress=True, relative_remap=False):
        raise RuntimeError("Could not save the private sequence")
    return target


def _reopen(target, gate, pictures, reference, work):
    if "FINISHED" not in bpy.ops.wm.open_mainfile(filepath=str(target), load_ui=False,
                                                 use_scripts=False):
        raise RuntimeError("Could not reopen the private sequence")
    scene = bpy.context.scene
    r = scene.render
    strips = scene.sequence_editor.strips
    if ((r.fps, r.fps_base, r.resolution_x, r.resolution_y, scene.frame_start, scene.frame_end)
            != (FPS, 1, gate["width"], gate["height"], 1, COUNT)
            or sorted((m.frame, m.name) for m in scene.timeline_markers) != _ticks()
            or len(strips) != len(angles.CUTS)+2 or any(s.mute for s in strips)):
        raise ValueError("Check clock, markers and active strips in the saved sequence")
    for cut in angles.CUTS:
        clip = strips[cut.name]
        directory = Path(bpy.path.abspath(clip.directory)).resolve()
        files = [directory/e.filename for e in clip.elements]
        if ((clip.type, clip.channel, clip.frame_final_start, clip.frame_final_end)
                != ("IMAGE", 3, cut.first-FIRST+1, cut.stop-FIRST+1)
                or not clip.directory.startswith("//")
                or files != pictures[cut.first-FIRST:cut.stop-FIRST]):
            raise ValueError(f"Check the sequence for {cut.name}")
    for channel, stem in enumerate(STEMS[:2], 1):
        clip = strips[Path(stem).stem]
        packed = clip.sound.packed_file
        if ((clip.type, clip.channel, clip.frame_final_start, clip.frame_final_end)
                != ("SOUND", channel, 1, COUNT+1) or clip.volume != 1. or not packed
                or sha256(packed.data).hexdigest() != render.signature(target.parent/stem)):
            raise ValueError(f"Check the packed audio on channel {channel}")
    test = work/"check.wav"
    if "FINISHED" not in bpy.ops.sound.mixdown(filepath=str(test), container="WAV",
            codec="PCM", format="S24", channels="STEREO", mixrate=edit.RATE, accuracy=256):
        raise RuntimeError("Could not measure the saved edit audio")
    actual = mix.decode(test)
    sync = _measure_audio(reference, actual)
    rms = float(np.sqrt(np.mean((actual[:SAMPLES]-reference)**2)))
    if rms > .0001:
        raise ValueError(f"Check sequencer mixdown, RMS error {rms:.7f}")
    # Render the index and colour transform of each edit boundary from the VSE.
    inspect = {*EVENTS, *(f for c in angles.CUTS for f in (c.first, c.stop-1))}
    errors = {}
    for frame in sorted(inspect):
        scene.frame_set(frame-FIRST+1)
        png = work/f"{frame:06}.png"
        scene.render.filepath = str(png)
        if "FINISHED" not in bpy.ops.render.render(write_still=True):
            raise RuntimeError(f"Could not check the sequencer at {frame}")
        diff = abs(timeline.probe(png)-timeline.probe(pictures[frame-FIRST]))
        errors[frame] = round(float(diff.mean()), 4)
        if diff.mean() > 1.5 or np.percentile(diff, 99) > 5:
            raise ValueError(f"Check the source number and display transform at {frame}")
    return dict(audio=sync, rms=rms, colour=errors)


def _measure_audio(reference, actual):
    checks = assemble.timing_error(reference, actual)
    # The last generic window spans the first pad. Also test the
    # actual two strikes as one window, along with both music edit edges.
    for i in (2600, (CONTACT-FIRST)*edit.SAMPLES, SAMPLES-10792):
        wanted = reference[i:i+8192].mean(axis=1)
        found = actual[i-2100:i+8192+2100].mean(axis=1)
        index = int(np.argmax(np.correlate(found, wanted, mode="valid")))
        correlation = float(np.corrcoef(wanted, found[index:index+len(wanted)])[0, 1])
        if abs(index-2100) > 24 or not .97 < correlation <= 1.00001:
            raise ValueError(f"Check the excerpt audio at sample {i}")
        checks.append(dict(sample=i, delta=index-2100, correlation=round(correlation, 6)))
    return checks


def _encode(out, pictures):
    path = out/(NAME+".mp4")
    cuts = ",".join(f"{(c.first-FIRST)/FPS:.6f}" for c in angles.CUTS)
    pattern = pictures[0].parent/"%06d.png"
    subprocess.run([
        "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n", "-framerate", str(FPS),
        "-start_number", str(FIRST), "-start_number_range", "1", "-i", str(pattern),
        "-i", str(out/mix.COMBINED), "-map", "0:v:0", "-map", "1:a:0", "-map_metadata", "-1",
        "-vf", finish.PLATE+",format=yuv420p,setsar=1,"+finish.SIGNAL,
        "-fps_mode", "passthrough", "-color_range", "tv", "-colorspace", "bt709",
        "-color_primaries", "bt709", "-color_trc", finish.TRANSFER,
        "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-g", str(FPS*2), "-force_key_frames", cuts,
        "-c:a", "aac", "-b:a", "320k", "-ar", str(edit.RATE), "-ac", "2",
        "-metadata", "title="+NAME, "-metadata", "artist="+edit.AUTHOR,
        "-metadata", "comment=Private Science Fair landing study. Parus major.",
        "-movflags", "+faststart+write_colr", str(path)
    ], check=True)
    return path


def _compare(pictures, movie):
    """Match every decoded picture against its source and flag discontinuities."""
    def sample(args):
        raw = subprocess.check_output([
            "ffmpeg", "-nostdin", "-v", "error", "-xerror", *args, "-map", "0:v:0", "-an",
            "-vf", "scale=192:80:flags=area,format=rgb24", "-fps_mode", "passthrough",
            "-f", "rawvideo", "-"
        ])
        return np.frombuffer(raw, dtype=np.uint8).reshape(COUNT, 80, 192, 3).astype(np.int16)

    decoded = sample(["-i", str(movie)])
    source = sample(["-framerate", str(FPS), "-start_number", str(FIRST),
                     "-start_number_range", "1", "-i", str(pictures[0].parent/"%06d.png")])
    error = abs(source-decoded).mean(axis=(1, 2, 3))
    light = decoded.mean(axis=(1, 2, 3))
    delta = abs(np.diff(decoded, axis=0)).mean(axis=(1, 2, 3))
    if error.max() > 4:
        raise ValueError(f"Check frame index and colour at {FIRST+int(error.argmax())}")
    return dict(max_rgb_error=round(float(error.max()), 4), worst=FIRST+int(error.argmax()),
                dark=(np.flatnonzero(light < 4)+FIRST).tolist(),
                repeated=(np.flatnonzero(delta < .005)+FIRST+1).tolist(),
                changes=[(FIRST+int(i)+1, round(float(delta[i]), 4))
                         for i in np.argsort(delta)[-18:][::-1]])


def _audit(movie, gate, pictures, reference):
    def probe(*what):
        return json.loads(subprocess.check_output(
            ["ffprobe", "-v", "error", *what, "-of", "json", str(movie)]))

    video, audio = probe("-show_streams")["streams"]
    if ((video["codec_name"], video["pix_fmt"], video["width"], video["height"])
            != ("h264", "yuv420p", gate["width"], gate["height"])
            or Fraction(video["avg_frame_rate"]) != FPS or int(video["nb_frames"]) != COUNT
            or (audio["codec_name"], audio["channels"], int(audio["sample_rate"]))
            != ("aac", 2, edit.RATE) or abs(float(video["duration"])-COUNT/FPS) > .0001
            or float(audio["start_time"]) != 0 or abs(float(audio["duration"])-COUNT/FPS) > .022):
        raise ValueError("Check movie layout, time and rate")
    frames = probe("-select_streams", "v:0", "-show_frames", "-show_entries",
                   "frame=pts,key_frame")["frames"]
    step = Fraction(video["time_base"])*FPS
    if len(frames) != COUNT or any(int(f["pts"])*step != i for i, f in enumerate(frames)):
        raise ValueError("Movie has missing or displaced picture timestamps")
    if any(not frames[cut.first-FIRST]["key_frame"] for cut in angles.CUTS):
        raise ValueError("Check the entry keyframe at each camera change")
    decoded = mix.decode(movie)
    crest = float(np.max(abs(decoded)))
    if not 0. < crest < 1.:
        raise ValueError("AAC clip risk. Review levels before screening")
    return dict(signal=finish.colour(video), frames=len(frames),
                peak_dbfs=round(float(20*np.log10(crest)), 3),
                audio=_measure_audio(reference, decoded), picture=_compare(pictures, movie))


def run():
    root, src, dest, audio = _inputs()
    with expose._single_process(root/"Tests"):
        master, gate, sources, pictures = _plates(root, src)
        dest.mkdir(parents=True)
        timing = render.signature(audio/"timing.json")
        reference = _sound(audio, dest)
        target = _build(dest, master, gate, sources, pictures)
        with tempfile.TemporaryDirectory(dir=dest) as folder:
            editor = _reopen(target, gate, pictures, reference, Path(folder))
        movie = _encode(dest, pictures)
        encoded = _audit(movie, gate, pictures, reference)
        if (_plates(root, src)[0] != master or timing != render.signature(audio/"timing.json")
                or expose._json(audio/"timing.json")["output"] !=
                    [render.signature(audio/k) for k in STEMS]):
            raise ValueError("The original exposure or sound changed during the check")
        receipt = dict(first=FIRST, last=LAST, gate=gate, fps=FPS, clock=CLOCK, series=master,
                       samples=SAMPLES, start_sample=FIRST*edit.SAMPLES, fade_samples=edit.RATE//100,
                       contacts=[(f-FIRST)*edit.SAMPLES for f in (CONTACT, SECOND_CONTACT)],
                       audio_source=timing,
                       outputs={p.name: render.signature(p)
                                for p in (target, movie, *(dest/k for k in STEMS))},
                       editor=editor, encoded=encoded)
        expose._record(dest/"screening.json", receipt)
        print("Verified", len(pictures), "pictures. Inspect the finished cut privately.", flush=True)


if __name__ == "__main__":
    run()
