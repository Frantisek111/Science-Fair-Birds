"""Reopen native wing actions and measure selected landing poses without rendering."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys
from tempfile import SpooledTemporaryFile
from time import perf_counter

import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from v11 import anatomy, angles, check_bird as native, check_clearance as survey
from v11 import stage, wing, wing_contact as contact
from v11.contract import FPS, PROOF, Study


SIDES = ("Near", "Far")
TRACTS = (("S", 9), ("P", 10), ("Greater", 5), ("Palm lining", 4))
NAMES = tuple(f"{side} | {kind} {i:02d}" for side in SIDES
              for kind, count in TRACTS for i in range(1, count+1))
GROUPS = {"control": 304, "g05": 38}
RELOAD_MM = .0005


def _arguments():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--frames", type=int, nargs="+", required=True)
    parser.add_argument("--shutter", type=float, default=0., help="Centred duration in pictures")
    parser.add_argument("--steps", type=int, choices=(2, 4), default=2)
    args = survey._options(parser)
    frames = sorted(set(args.frames))
    if frames != sorted(args.frames) or frames[0] < PROOF[0] or frames[-1] > PROOF[1]:
        parser.error("Choose distinct absolute pictures in 480–719")
    if not 0. <= args.shutter <= 1.:
        parser.error("Use a shutter between 0 and 1 picture")
    offsets = ([args.shutter*(k/args.steps-.5) for k in range(args.steps+1)]
               if args.shutter else [0.])
    return (*survey._paths(parser, args), frames, offsets)


def _tracks(frames, shutter):
    if not shutter:
        yield "poses", "flight", frames[0], frames[0]-1, frames[-1]+1, frames
        return
    # Subframes need the same endpoint handles as the complete native take.
    for cut in angles.CUTS:
        selected = [f for f in frames if cut.includes(f)]
        if selected:
            yield cut.name, cut.kind, cut.sample, cut.first-1, cut.stop, selected


def _build(library, timeline, name, kind, cue, first, last):
    if "FINISHED" not in bpy.ops.wm.read_factory_settings(use_empty=True):
        raise RuntimeError("Could not initialise an empty wing study")
    scene = bpy.context.scene
    scene.name = "V11 | Wing sweep | "+name
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.
    scene.render.fps, scene.render.fps_base = FPS, 1.
    scene.frame_end, scene.frame_start = last, first
    scene["MapV2"] = native.CLOCK
    scene.frame_set(cue)
    ctx = Study(scene, library, kind, cue, first, last, timeline)
    ctx.bird = anatomy.build(ctx)
    wing.make(ctx)
    return ctx


def _seek(scene, frame, previous):
    scene.frame_set(int(frame), subframe=frame-int(frame))
    actual = scene.frame_current_final
    if not np.isfinite(actual) or abs(actual-frame) > .0001:
        raise ValueError("Check evaluated picture against the requested clock")
    if previous is not None and actual <= previous:
        raise ValueError("Check distinct shutter samples at Blender precision")
    return actual, bpy.context.evaluated_depsgraph_get()


def _vertices(graph):
    return np.concatenate([survey.Surface(graph, name).points for name in NAMES])


def _measure(ctx, graph, frame):
    objects = ctx.scene.objects

    def matrix(name):
        return np.asarray(objects[name].evaluated_get(graph).matrix_world, dtype=np.float64)

    world = matrix("Thorax | Flight")
    axes = world[:3, :3]
    if np.linalg.det(axes) <= 0. or not np.allclose(axes.T @ axes, np.eye(3), atol=1.e-6):
        raise ValueError("Check body scale and orientation")
    inverse = np.linalg.inv(world)
    totals = {k: Counter(dict.fromkeys(contact.COUNTS, 0), pairs=0, box_tests=0,
                         overlap_pairs=0, external_pairs=0) for k in GROUPS}
    pairs, wrist, joints = [], [], {}
    for side in SIDES:
        elbow = inverse @ matrix(side+" | Elbow")
        hand = inverse @ matrix(side+" | Wrist")
        keys = objects[side+" | P 01"].data.shape_keys.evaluated_get(graph).key_blocks
        joints[side] = dict(elbow_mm=(1000*elbow[:3, 3]).tolist(),
                            wrist_mm=(1000*hand[:3, 3]).tolist(),
                            hand_in_forearm=(elbow[:3, :3].T @ hand[:3, :3]).tolist(),
                            p01_load=keys["Load at tip"].value)
        long = [contact.Blade(graph, inverse, side, kind, i) for kind, count in TRACTS[:2]
                for i in range(1, count+1)]
        for kind, count in TRACTS[2:]:
            for i in range(1, count+1):
                a = contact.Blade(graph, inverse, side, kind, i)
                group = "g05" if kind == "Greater" and i == 5 else "control"
                total = totals[group]
                for b in long:
                    if kind == "Greater" and i <= 2 and b.name in (side+" | P 01", side+" | P 02"):
                        ray = contact._over_hand(a, b, i)
                        s = ray["samples"]
                        ray["hits"] = s["vertices"]+s["centres"]-s["misses"]
                        wrist.append(ray)
                    total["pairs"] += 1
                    if np.any(np.maximum(a.low, b.low) > np.minimum(a.high, b.high)+.001):
                        continue
                    total["box_tests"] += 1
                    pair = contact._pair(a, b, ())
                    if pair:
                        for key in ("same_face", "behind_pixels", "closest_external"):
                            del pair[key]
                        pairs.append(dict(group=group, **pair))
                        total.update({key: pair[key] for key in contact.COUNTS})
                        total["overlap_pairs"] += 1
                        total["external_pairs"] += int(bool(pair["external_core"]))
    if len(wrist) != 8 or any(totals[k]["pairs"] != n for k, n in GROUPS.items()):
        raise ValueError("Incomplete wing or wrist coverage")
    p = ctx.bird.pose(frame)
    clock = dict(seconds=p.seconds, phase_rad=p.phase, spread=p.spread, brake=p.brake,
                 body_load=p.load)
    return dict(clock=clock, joints=joints, totals=totals, overlaps=pairs, wrist=wrist)


def _record(report, row):
    at = dict(frame=row["frame"], offset=row["offset"], evaluated=row["evaluated"])
    hits = [ray for ray in row["wrist"] if ray["minimum"]]
    worst_ray = min(hits, key=lambda ray: ray["minimum"]["gap_mm"], default=None)
    sample = dict(**at, totals=row["totals"], elapsed_s=row["elapsed_s"],
                  reload_max_mm=row["reload_max_mm"], least_signed=worst_ray)
    report["measured"].append(sample)
    least = report["least_signed"]
    if worst_ray and (not least or worst_ray["minimum"]["gap_mm"] < least["minimum"]["gap_mm"]):
        report["least_signed"] = dict(**at, **worst_ray)
    for key, counts in row["totals"].items():
        report["totals"][key].update(counts)
    for pair in row["overlaps"]:
        worst = report["longest"][pair["group"]]
        for section in pair["sections"]:
            core = section["zone"] != "root" and set(section["parts"]) <= {"web", "shaft"}
            for kind in (("finite", "core") if core else ("finite",)):
                span = section["longest"]["span_mm"]
                if kind not in worst or span > worst[kind]["span_mm"]:
                    worst[kind] = dict(**at, span_mm=span, short=pair["short"],
                                       remex=pair["remex"], section=section)


def _track(report, output, dest, library, timeline, name, kind, cue, first, last, frames):
    project = dest/(name+".blend")
    start = perf_counter()
    ctx = _build(library, timeline, name, kind, cue, first, last)
    track = dict(name=name, kind=kind, first=first, last=last, cue=cue, frames=frames,
                 objects=len(ctx.scene.objects), build_s=perf_counter()-start)
    report["tracks"].append(track)
    # Keep numerical snapshots only. A long selection spills to the private
    # destination and the temporary stream closes even on a failed reopen.
    with SpooledTemporaryFile(max_size=48*1024**2, dir=dest) as snapshots:
        start = perf_counter()
        for frame in frames:
            previous = None
            for offset in report["offsets"]:
                previous, graph = _seek(ctx.scene, frame+offset, previous)
                np.save(snapshots, _vertices(graph), allow_pickle=False)
        del graph
        track["before_s"] = perf_counter()-start
        snapshots.seek(0)
        start = perf_counter()
        ctx.scene.frame_set(cue)
        native._reopen(ctx, project)
        if (not contact.viewpoints._isolated(ctx.scene) or ctx.scene.unit_settings.scale_length != 1.
                or (ctx.scene.render.fps, ctx.scene.render.fps_base) != (FPS, 1.)):
            raise ValueError("Check native assets, scale and clock after reopening")
        track.update(reopen_s=perf_counter()-start, project_sha256=native._digest(project))
        for frame in frames:
            previous = None
            for offset in report["offsets"]:
                start = perf_counter()
                previous, graph = _seek(ctx.scene, frame+offset, previous)
                before, after = np.load(snapshots, allow_pickle=False), _vertices(graph)
                if before.shape != after.shape:
                    raise ValueError("Changed vertex count on reopen")
                delta = float(np.linalg.norm(after-before, axis=1).max())
                if delta > RELOAD_MM:
                    raise ValueError(f"Wing moved {delta:g} mm on reopen at {previous}")
                row = _measure(ctx, graph, previous)
                row.update(track=name, frame=frame, offset=offset, evaluated=previous,
                           reload_max_mm=delta, elapsed_s=perf_counter()-start)
                print(json.dumps(row, allow_nan=False), file=output, flush=True)
                _record(report, row)
                print("Measured", name, previous, round(row["elapsed_s"], 3), "s", flush=True)


def run():
    library, mapping, dest, frames, offsets = _arguments()
    start = perf_counter()
    trace = dest/"poses.jsonl"
    report = dict(blender=bpy.app.version_string, fps=FPS, selected=frames, offsets=offsets,
                  shutter=offsets[-1]-offsets[0], transverse_mm=survey._TRANSVERSE,
                  ray_tolerance_mm=contact.RAY_EPS,
                  reload_limit_mm=RELOAD_MM, tracks=[], measured=[], complete=False,
                  totals={k: Counter() for k in GROUPS}, least_signed=None,
                  longest={k: {} for k in GROUPS})
    phase = "private inputs"
    try:
        report["clock_sha256"] = native._digest(mapping)
        if report["clock_sha256"] != native.CLOCK:
            raise ValueError("Use the preserved private MapV2 edit")
        report["code_sha256"] = stage.source_signatures("flight", "bird", False)
        timeline = native.edit.read(mapping)
        with trace.open("x", encoding="utf-8") as output:
            for track in _tracks(frames, offsets[-1] > 0.):
                phase = "wing actions "+track[0]
                _track(report, output, dest, library, timeline, *track)
        phase = "coverage and inputs"
        actual = [(r["frame"], r["offset"]) for r in report["measured"]]
        if actual != [(f, d) for f in frames for d in offsets]:
            raise ValueError("Missing or repeated native samples")
        if (native._digest(mapping) != native.CLOCK or
                stage.source_signatures("flight", "bird", False) != report["code_sha256"]):
            raise ValueError("Edit or source changed during measurement")
        report.update(trace_sha256=native._digest(trace), complete=True)
    except Exception as exc:
        report["failure"] = native._failure(exc, phase)
    report["elapsed_s"] = perf_counter()-start
    native._write(dest/"summary.json", report)
    if not report["complete"]:
        raise RuntimeError("Incomplete wing sweep. Inspect the new summary.json.")
    print("Inspect sampled sections and signed hits alongside the Under study.", flush=True)


if __name__ == "__main__":
    run()
