"""Reopen three isolated V11 studies and measure their native animation on Windows."""
import argparse
from hashlib import sha256
import json
from math import isfinite
import os
from pathlib import Path
from types import SimpleNamespace
import sys
from time import perf_counter

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent))
import edit
from v11 import anatomy, feet, motion
from v11.contract import CONTACT, LAUNCH, PROOF, RAIL_TOP, SECOND_CONTACT, TAKEOFF, Study


# Preserved private edit, independently recorded in hidden_hours/FOLD-CHECK.md.
CLOCK = "069eaec998af055800aa009fdccdf756a9bd85e87686df45e08ac009b47fa3d3"
SETS = ("flight", "feeding", "departure")


def _digest(path):
    digest = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024*1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _write(path, data):
    with path.open("x", encoding="utf-8") as output:
        json.dump(data, output, allow_nan=False, indent=2)


def _arguments():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--home", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--only", choices=SETS)
    if "--" not in sys.argv:
        parser.error("Pass study options after Blender's -- separator")
    sep = sys.argv.index("--")
    args = parser.parse_args(sys.argv[sep+1:])
    if (os.name != "nt" or not bpy.app.background or bpy.data.filepath
            or bpy.app.version[:3] != (5, 1, 2)):
        parser.error("Use a fresh Windows Blender 5.1.2 background process")
    flags = set(sys.argv[:sep])
    if (not {"--factory-startup", "--disable-autoexec"} <= flags
            or flags & {"-y", "--enable-autoexec"}):
        parser.error("Use factory startup with automatic project scripts disabled")
    if not args.home.is_absolute() or args.home.drive.startswith("\\"):
        parser.error("Use an absolute local Windows film root")
    home = args.home.resolve(strict=True)
    root = home/"Film"/"V11"
    library = root/"Library"
    mapping = home/"Private"/"MapV2"/"edit.json"
    if (home.drive.startswith("\\") or root.is_relative_to(HERE.parent.parent)
            or not library.is_dir() or library.resolve() != library
            or not mapping.is_file() or mapping.resolve() != mapping):
        parser.error("Choose the local private film root, outside the source checkout")
    out = args.out
    if (out.drive or out.root or len(out.parts) != 2 or out.parts[0] != "Tests"
            or out.name in {".", ".."} or out.name.endswith((" ", "."))
            or ":" in out.name or out.is_reserved()):
        parser.error("Use --out Tests/<new folder>")
    dest = root/out
    if dest.resolve() != dest or os.path.lexists(dest):
        parser.error("Choose a fresh direct child of Film/V11/Tests")
    dest.mkdir(parents=True, exist_ok=False)
    return library, mapping, dest, (args.only,) if args.only else SETS


def _study(name, library, timeline):
    if "FINISHED" not in bpy.ops.wm.read_factory_settings(use_empty=True):
        raise RuntimeError("Could not initialise an empty study")
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.
    scene.render.fps = timeline["fps"]
    scene.render.fps_base = 1.
    ctx = Study(scene, library, "feet", CONTACT+1, *PROOF, timeline)
    if name == "feeding":
        cue = ctx.event("06", "bite")
        ctx = Study(scene, library, "feet", cue, cue-42, cue+44, timeline)
    elif name == "departure":
        cue = ctx.event("12", "depart")
        ctx = Study(scene, library, "feet", cue, cue-15, cue+15, timeline)
    scene.frame_end, scene.frame_start = ctx.last, ctx.first
    scene.name = "V11 | "+name
    scene["MapV2"] = CLOCK
    scene.frame_set(ctx.frame)
    if name == "feeding":
        from v11 import product
        ctx.product = product.build(ctx)
    ctx.bird = anatomy.build(ctx)
    scene.frame_set(ctx.frame)
    bpy.context.view_layer.update()
    return ctx


def _reopen(ctx, path):
    # Keep only plain names and numbers across open_mainfile. Every old RNA
    # reference, including the scene and all the constraints, becomes invalid.
    b = ctx.bird
    single = {k: getattr(b, k).name for k in ("body", "head", "skin", "tip")}
    pairs = {k: [obj.name for obj in getattr(b, k)] for k in ("feet", "eye_targets")}
    patches = [[obj.name for obj in row] for row in b.contact_surfaces]
    weights = tuple(b.weights)
    grain = (ctx.product.kernel.name, ctx.product.deck_z) if ctx.product else None
    count = len(ctx.scene.objects)
    if os.path.lexists(path):
        raise FileExistsError(path.name)
    if "FINISHED" not in bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True):
        raise RuntimeError("Could not save the native study")
    if "FINISHED" not in bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False,
                                                 use_scripts=False):
        raise RuntimeError("Could not reopen the native study")
    ctx.scene = bpy.context.scene
    objects = ctx.scene.objects
    if (ctx.scene.get("MapV2") != CLOCK or len(objects) != count
            or (ctx.scene.frame_start, ctx.scene.frame_end) != (ctx.first, ctx.last)):
        raise ValueError("Check scene identity and range after reopening")
    ctx.bird = SimpleNamespace(
        **{k: objects[n] for k, n in single.items()},
        **{k: tuple(objects[n] for n in names) for k, names in pairs.items()},
        contact_surfaces=[[objects[n] for n in row] for row in patches],
        weights=weights, pose=motion.Performance(ctx))
    if grain:
        ctx.product = SimpleNamespace(kernel=objects[grain[0]], deck_z=grain[1])
    ctx.scene.frame_set(ctx.frame)
    bpy.context.view_layer.update()


def _sample(ctx, frame, measure_surfaces):
    """Compare every baked root transform with the absolute-frame performance."""
    ctx.scene.frame_set(frame)
    graph = bpy.context.evaluated_depsgraph_get()
    b = ctx.bird
    pose = b.pose(frame)
    row = dict(frame=frame, seconds=pose.seconds, phase_rad=pose.phase,
               spread=pose.spread, feet_m=[], max_error_m=0., max_basis_error=0.)

    def control(obj, position, basis):
        world = obj.evaluated_get(graph).matrix_world
        if not all(isfinite(x) for axis in world for x in axis):
            raise ValueError(f"{obj.name} has an invalid transform at {frame}")
        distance = (world.translation-position).length
        error = max(abs(world[i][j]-basis[i][j]) for i in range(3) for j in range(3))
        if distance > .000003 or error > .00003:
            raise ValueError(f"{obj.name} at {frame} differs by {distance} m, basis {error}")
        row["max_error_m"] = max(row["max_error_m"], distance)
        row["max_basis_error"] = max(row["max_basis_error"], error)
        return list(world.translation)

    basis = pose.rotation.to_matrix()
    row["body_m"] = control(b.body, pose.position, basis)
    control(b.head, pose.body_world(motion.NECK), basis @ pose.look.to_matrix())
    for obj, foot in zip(b.feet, pose.feet):
        row["feet_m"].append(control(obj, foot.position, foot.rotation.to_matrix()))
    if measure_surfaces:
        origin = TAKEOFF if frame <= LAUNCH+3 else RAIL_TOP
        row["surface_gaps_m"] = [[feet._surface_gap(obj, graph, origin) for obj in group]
                                 for group in b.contact_surfaces]
    if ctx.product:
        kernel = ctx.product.kernel.evaluated_get(graph)
        world = kernel.matrix_world
        d = frame-b.pose.bite
        t = motion.ease(13, 26, d)
        inside = motion.MOUTH.lerp(Vector((.023, 0., .01245)), t)
        expected = motion.KERNEL if d < 0 else pose.head_world(inside)
        offset = (world.translation-expected).length
        gap = min((world @ v.co).z for v in kernel.data.vertices)-ctx.product.deck_z
        attached = kernel.constraints["Transfer to bill"].influence
        if d <= 1:
            twist = max(abs(world[i][j]-float(i == j)) for i in range(3) for j in range(3))
            if twist > .00003 or abs(gap) > .000005:
                raise ValueError(f"Kernel moved on the wire at {frame}, basis {twist}, gap {gap} m")
        if (not isfinite(offset+gap+attached) or offset > .000003 or gap < -.000005
                or abs(attached-float(d >= 0)) > .00001):
            raise ValueError(f"Kernel at {frame}, offset {offset} m, deck gap {gap} m, grip {attached}")
        row.update(kernel_m=list(world.translation), kernel_error_m=offset,
                   kernel_deck_gap_m=gap, grip=attached)
    return row


def _trace(ctx, path):
    # Keep individual toe gaps at review poses as well as the swept extrema.
    bite, depart = ctx.bird.pose.bite, ctx.bird.pose.depart
    focus = {LAUNCH-1, LAUNCH, LAUNCH+1, CONTACT-1, CONTACT, CONTACT+1, SECOND_CONTACT,
             689, 694, 710, bite-1, bite, bite+1, bite+13, bite+26, depart-1, depart, depart+1}
    peak = 0.
    with path.open("x", encoding="utf-8") as output:
        for frame in ctx.frames:
            row = _sample(ctx, frame, frame in focus)
            peak = max(peak, row["max_error_m"])
            print(json.dumps(row, allow_nan=False), file=output, flush=True)
    return dict(pictures=len(ctx.frames), max_control_error_m=peak, trace_sha256=_digest(path))


def _failure(exc, phase):
    # The verifier restores the scene time on exit. Attribute an error to
    # the failing sample in its traceback, never to the restored playhead.
    info = dict(phase=phase, type=type(exc).__name__, message=str(exc), source=[])
    tb = exc.__traceback__
    while tb:
        code = tb.tb_frame.f_code
        data = tb.tb_frame.f_locals
        info["source"].append([Path(code.co_filename).name, code.co_name, tb.tb_lineno])
        if isinstance(data.get("frame"), (int, float)):
            info["frame"] = data["frame"]
        if code.co_name == "check_contact" and "i" in data:
            info["foot"] = ("near", "far")[data["i"]]
            if tb.tb_next is None and "gaps" in data:
                info["surface_gaps_m"] = data["gaps"]
        tb = tb.tb_next
    return info


def _check(name, dest, library, timeline):
    folder = dest/name
    folder.mkdir()
    project = folder/"bird.blend"
    result = dict(study=name, passed=False)
    start = perf_counter()
    phase = "build"
    try:
        print("Building", name, flush=True)
        ctx = _study(name, library, timeline)
        result.update(first=ctx.first, last=ctx.last, cue=ctx.frame,
                      product=ctx.product is not None, objects=len(ctx.scene.objects))
        phase = "save and reopen"
        _reopen(ctx, project)
        result["project_sha256"] = _digest(project)
        phase = "native pose trace"
        result.update(_trace(ctx, folder/"poses.jsonl"))
        phase = "native contact and neck"
        result["verification"] = anatomy.verify(ctx, subdivisions=4)
        sweeps = result["verification"]["sweeps"]
        expected = {
            "flight": [(LAUNCH-8, LAUNCH+3), (CONTACT-16, SECOND_CONTACT+11)],
            "feeding": [(ctx.frame-3, ctx.frame+2)],
            "departure": [(ctx.frame-8, ctx.frame+3)],
        }[name]
        if ([(s["first"], s["last"]) for s in sweeps] != expected
                or any(s["samples"] != 4*(s["last"]-s["first"])+1 for s in sweeps)
                or (name == "flight" and len(sweeps[1].get("gaps_at_683_m", [])) != 2)):
            raise ValueError("Incomplete contact intervals or missing foot evidence")
        result["passed"] = True
    except Exception as exc:
        result["failure"] = _failure(exc, phase)
        print(name, result["failure"], flush=True)
    result["elapsed_s"] = round(perf_counter()-start, 3)
    _write(folder/"result.json", result)
    return result


def run():
    library, mapping, dest, names = _arguments()
    report = dict(blender=bpy.app.version_string, studies=names, passed=False, results=[])
    phase = "clock"
    try:
        report["clock_sha256"] = _digest(mapping)
        if report["clock_sha256"] != CLOCK:
            raise ValueError("The private MapV2 digest differs from the preserved edit")
        timeline = edit.read(mapping)
        report["code_sha256"] = {p.name: _digest(p)
                                 for p in [HERE.parent/"edit.py", *sorted(HERE.glob("*.py"))]}
        phase = "studies"
        for name in names:
            report["results"].append(_check(name, dest, library, timeline))
        phase = "clock after studies"
        if _digest(mapping) != CLOCK:
            raise ValueError("The private edit changed during measurement")
        report["passed"] = all(item["passed"] for item in report["results"])
    except Exception as exc:
        report["failure"] = _failure(exc, phase)
    _write(dest/"summary.json", report)
    if not report["passed"]:
        raise RuntimeError("Bird check failed. Read the new summary.json and per-study results.")
    print("Native checks passed for", ", ".join(names), flush=True)


if __name__ == "__main__":
    run()
