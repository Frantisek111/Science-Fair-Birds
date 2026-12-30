"""Develop a reviewed landing take on the Windows PC, one RGB16 picture at a time."""
import argparse
from contextlib import contextmanager
import json
from math import isclose
import os
from pathlib import Path
import shutil
import sys
from time import perf_counter
from uuid import uuid4

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import render
from v11 import angles, cinema, develop, stage
from v11.check_bird import CLOCK
from v11.contract import FPS, PROOF


def _options():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--home", required=True, type=Path)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--maps", type=int, default=2048, choices=(1024, 2048, 4096, 8192))
    parser.add_argument("--frames", type=int, nargs="+", help="Selected frames within the take")
    parser.add_argument("--persistent", action="store_true", help="Retain Cycles data between pictures")
    if "--" not in sys.argv:
        parser.error("Pass options after Blender's -- separator")
    sep = sys.argv.index("--")
    flags = set(sys.argv[:sep])
    args = parser.parse_args(sys.argv[sep+1:])
    if (os.name != "nt" or bpy.app.version[:3] != (5, 1, 2) or bpy.data.filepath
            or not bpy.app.background or not {"--factory-startup", "--disable-autoexec"} <= flags
            or flags & {"-y", "--enable-autoexec"}):
        parser.error("Use a fresh Windows Blender 5.1.2 background process with scripts disabled")
    if not args.home.is_absolute() or args.home.drive.startswith(chr(92)):
        parser.error("Choose the absolute local film folder")
    home = args.home.resolve(strict=True)
    root = (home/"Film"/"V11").resolve(strict=True)
    if (not root.is_relative_to(home) or not (root/"Library").is_dir()
            or root.is_relative_to(HERE.parent.parent)):
        parser.error("Work from the private V11 library")
    src, dest = (develop._folder(root, p) for p in (args.input, args.out))
    if (not all(d.is_relative_to(root/"Tests") for d in (src, dest))
            or src.is_relative_to(dest) or dest.is_relative_to(src)):
        parser.error("Choose disjoint Tests folders for the project and exposure")
    return args, home, root, src, dest


@contextmanager
def _single_process(tests):
    """The OS releases the byte lock on interruption. The empty job is resumable."""
    import msvcrt

    lock = tests/"V11-exposure.lock"
    if lock.resolve().parent != tests:
        raise ValueError("Check the exposure lock location")
    with lock.open("a+b") as handle:
        handle.seek(0)
        try:
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as err:
            raise RuntimeError("Unable to reserve the PC for one landing exposure") from err
        try:
            yield
        finally:
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)


def _json(path):
    if path.resolve() != path:
        raise ValueError("Keep the original receipts in the exposure folder")
    return json.loads(path.read_text(encoding="utf-8"))


def _record(path, value):
    """Use a unique scratch file and a non-replacing rename on Windows."""
    tmp = path.with_name("."+uuid4().hex+".tmp")
    with tmp.open("x", encoding="utf-8") as file:
        json.dump(value, file, ensure_ascii=False, allow_nan=False, sort_keys=True, indent=2)
        file.flush()
        os.fsync(file.fileno())
    tmp.rename(path)


def _agree(path, value):
    if os.path.lexists(path):
        if _json(path) != value:
            raise ValueError("Different settings or source. Retain the old exposure and choose a new one.")
    else:
        _record(path, value)
    return render.signature(path)


def _preflight(args, home, src):
    study, project = develop._project(home, src)
    if ("take" not in study or study["clock"] != CLOCK or not study["words"]
            or study["sharp"] or study["component"] != "all" or study["detail"] != "hero"
            or study["light"] != "day" or study["settings"]["depth"] != 16):
        raise ValueError("Select an intact full landing take with the original clock and curves")
    cut = angles.choose(study["angle"], study["kind"], study["frame"])
    if study["take"] != dict(first=cut.first, stop=cut.stop):
        raise ValueError("Landing interval changed")
    frames = sorted(set(args.frames)) if args.frames else list(range(cut.first, cut.stop))
    if not frames or not all(cut.includes(f) and PROOF[0] <= f <= PROOF[1] for f in frames):
        raise ValueError("Choose only pictures belonging to this take")
    scene = develop._scene(study, project)
    r = scene.render
    if (scene.get("Landing take") != cut.name
            or (scene.frame_start, scene.frame_end) != (cut.first-1, cut.stop)
            or not r.use_motion_blur or r.fps != FPS or r.fps_base != 1
            or not isclose(r.motion_blur_shutter, study["shutter"], abs_tol=1.e-6)
            or not scene.camera.data.dof.use_dof
            or study["linked"] != stage.outside_inputs(home)
            or study["winter_sky"] != cinema.sun_in(scene)
            or study["daylight"] != cinema.openings_in(scene)):
        raise ValueError("Inspect the take, shutter, camera or linked files")
    cards = render.optix()
    develop.limit(scene, args.maps)
    r.use_persistent_data = args.persistent
    return study, project, cut, frames, scene, cards


def continuity(study):
    """The camera may change. The tree placements, sun, lettering mode and edit may not."""
    if (study.get("word_motion") != "scene"
            or not study.get("fir_bank", {}).get("layout_sha256")):
        raise ValueError("Rebuild the landing source with spatial words and the needled fir bank")
    return {k: study[k] for k in ("clock", "code", "version", "exposure", "detail",
                                  "light", "mist_per_m", "bounce_scale", "opening_scale",
                                  "bounce_drop_m", "low_fill_scale", "tray_return_scale",
                                  "daylight", "winter_sky", "word_motion", "fir_bank")}


def _prepare(root, src, dest, study, cut, cards, args):
    # A single series can use different per-camera samples and apertures.
    shared = continuity(study)
    shared.update(first=PROOF[0], stop=PROOF[1]+1, fps=FPS, devices=cards,
                  gate={k: study["settings"][k] for k in ("width", "height", "depth")},
                  media=[row for row in study["linked"] if row[0] != "font"])
    recipe = dest/"recipe.json"
    if dest.exists() and not os.path.lexists(recipe) and any(dest.iterdir()):
        raise ValueError("Choose a fresh exposure or one with an intact recipe")
    dest.mkdir(parents=True, exist_ok=True)
    master = _agree(recipe, shared)
    for name in ("Frames", "Receipts", "Cameras", "Work"):
        directory = dest/name
        if directory.resolve() != directory:
            raise ValueError("Unexpected redirect in the exposure")
        directory.mkdir(exist_ok=True)
    shot = dest/"Cameras"/(cut.name+".json")
    camera = dict(series=master, name=cut.name, first=cut.first, stop=cut.stop,
                  project=study["project"], source=src.relative_to(root).as_posix(),
                  profile=render.signature(src/"study.json"), settings=study["settings"],
                  shutter=study["shutter"], maps=args.maps, persistent=args.persistent)
    if not os.path.lexists(shot):
        for frame in range(cut.first, cut.stop):
            paths = [dest/"Frames"/f"{frame:06}.png", dest/"Receipts"/f"{frame:06}.json"]
            if any(os.path.lexists(p) for p in paths):
                raise ValueError("Pictures exist without their camera receipt")
    return _agree(shot, camera)


def _finish(dest, frame, camera, settings):
    receipt = dest/"Receipts"/f"{frame:06}.json"
    target = dest/"Frames"/f"{frame:06}.png"
    if not os.path.lexists(receipt):
        if os.path.lexists(target):
            raise ValueError(f"Unverified picture at {frame}. Preserve it and choose a fresh exposure.")
        return False
    row = _json(receipt)
    if row["camera"] != camera or row["frame"] != frame:
        raise ValueError(f"Unexpected camera or time at {frame}")
    # An interruption may leave the verified picture waiting to be installed.
    candidate = target
    if not os.path.lexists(target):
        candidate = dest/"Work"/row["file"]
        if candidate.parent != dest/"Work" or not candidate.name.endswith(".png"):
            raise ValueError("Unexpected recovery location")
    if (candidate.resolve() != candidate or not render.complete(candidate, settings)
            or render.signature(candidate) != row["picture"]):
        raise ValueError(f"Changed or missing picture at {frame}. Preserve evidence and start a fresh exposure.")
    if candidate != target:
        candidate.rename(target)
    return True


def _expose(scene, cut, frame, dest, camera, settings):
    begin = perf_counter()
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    lens = scene.camera.data
    marks = [(a, b) for a, b, first, stop in angles.PAGES if first <= frame < stop]
    visible = [(o["Cue"], o["Part"]) for o in scene.objects
               if o.type == 'FONT' and "Cue" in o and not o.hide_render]
    if (marks != visible or lens.lens != cut.focal or not lens.dof.focus_distance > 0
            or scene.frame_current != frame or scene.frame_subframe):
        raise ValueError(f"Inspect active lens, cue and focus at {frame}")
    path = dest/"Work"/f"{frame:06}-{uuid4().hex}.png"
    scene.render.filepath = str(path)
    if ("FINISHED" not in bpy.ops.render.render(write_still=True)
            or not render.complete(path, settings)):
        raise RuntimeError(f"Incomplete picture at {frame}")
    row = dict(frame=frame, camera=camera, file=path.name, picture=render.signature(path),
               marks=marks, lens=lens.lens, focus=lens.dof.focus_distance,
               stop=lens.dof.aperture_fstop, seconds=round(perf_counter()-begin, 3))
    _record(dest/"Receipts"/f"{frame:06}.json", row)
    _finish(dest, frame, camera, settings)
    print("Verified", frame, cut.name, row["seconds"], "seconds", flush=True)


def run():
    args, home, root, src, dest = _options()
    with _single_process(root/"Tests"):
        study, project, cut, frames, scene, cards = _preflight(args, home, src)
        camera = _prepare(root, src, dest, study, cut, cards, args)
        profile = study["settings"]
        todo = [f for f in frames if not _finish(dest, f, camera, profile)]
        remaining = profile["width"]*profile["height"]*7*len(todo)
        if todo and shutil.disk_usage(dest).free < remaining+1024**3:
            raise OSError("Insufficient room for the selected RGB16 exposures")
        print("To expose", len(todo), "verified", len(frames)-len(todo), flush=True)
        for f in todo:
            _expose(scene, cut, f, dest, camera, profile)
        if render.signature(project) != study["project"] or study["linked"] != stage.outside_inputs(home):
            raise ValueError("The camera or linked files changed during the exposure")
        print("Completed", cut.name, len(frames), "selected pictures", flush=True)


if __name__ == "__main__":
    run()
