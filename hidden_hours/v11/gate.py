"""Reopen one V11 landing camera. Measure the physical film gate without rendering."""
import argparse
import json
from pathlib import Path
import sys
from time import perf_counter
from types import SimpleNamespace

import bpy
from mathutils import Vector
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from v11 import angles, check_bird as native, check_clearance as survey, feet, wing
from v11.contract import FPS, NATIVE, PROOF


EDGES = ("left", "top", "right", "bottom")


def _arguments():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--angle", required=True, choices=angles.BY_NAME)
    parser.add_argument("--window", nargs=2, type=int, metavar=("FIRST", "LAST"))
    parser.add_argument("--shutter", type=float, default=.22, help="Centred duration in pictures")
    parser.add_argument("--steps", type=int, choices=(2, 4), default=2)
    args = survey._options(parser)
    cut = angles.BY_NAME[args.angle]
    sequence = [f for shot in angles.CUTS for f in range(shot.first, shot.stop)]
    if sequence != list(range(PROOF[0], PROOF[1]+1)):
        parser.error("The five angles must cover the proof exactly once, in order")
    first, last = args.window or (cut.first, cut.stop-1)
    if first > last or not (cut.includes(first) and cut.includes(last)):
        parser.error(f"Choose an inclusive window inside {cut.first} to {cut.stop-1}")
    if not 0. <= args.shutter <= 1.:
        parser.error("Use a shutter between 0 and 1 picture")
    offsets = ([args.shutter*(k/args.steps-.5) for k in range(args.steps+1)]
               if args.shutter else [0.])
    return (*survey._paths(parser, args), cut, list(range(first, last+1)), offsets)


def _attribute(mesh, name):
    values = np.empty(3*len(mesh.vertices), dtype=np.float32)
    mesh.attributes[name].data.foreach_get("vector", values)
    if not values.size or not np.isfinite(values).all():
        raise ValueError(f"Check {name} coordinates on {mesh.name}")
    return values.reshape(-1, 3)


def _vane_tip(graph, name):
    """Pick a triangle on the distal web. Averaging the fringe can aim into air."""
    part = survey.Surface(graph, name)
    field = _attribute(bpy.context.scene.objects[name].data, "Barb field")
    station, width = field[part.faces, 0], field[part.faces, 1]
    # vane.form places narrow web columns at u = +/- .04 beside the
    # shaft. Barb field stores 1.8 * abs(u). Exclude the open shaft end.
    lateral = width.max(axis=1)
    web = ((station.min(axis=1) >= .994*station.max())
           & (lateral > 0.) & (lateral < .08))
    if not web.any() or station.max() <= 0.:
        raise ValueError(f"Check the distal web of {name}")
    faces = part.faces[web]
    return faces[station[web].mean(axis=1).argmax()]


def _layout(roster, wide):
    """Cache only invariant indices. Poses and camera matrices come from the reopened file."""
    scene = bpy.context.scene
    graph = bpy.context.evaluated_depsgraph_get()
    groups, pads, claws, ends, centres = {}, {}, {}, {}, {}
    for side, (pad, *digits) in zip(("Near", "Far"), roster["pads"], strict=True):
        groups[side+" foot"] = [pad]
        groups[side+" digits"] = digits
        z = _attribute(scene.objects[pad].data, "Rest")[:, 2]
        centres[pad] = np.flatnonzero((z > .00068) & (z < .00138))
        if not len(centres[pad]):
            raise ValueError(f"Check the cushion rings of {pad}")
        if not wide:
            # Include the plantar cushion through the hinge blend. A high
            # shank leaving the top of a macro is intentional.
            pads[pad] = np.flatnonzero(z <= .00318)
            if not 0 < len(pads[pad]) < len(z):
                raise ValueError(f"Check the plantar patch of {pad}")
        for digit, name in enumerate(digits):
            part = survey.Surface(graph, name)
            mask = survey._talon(part, digit)
            start = int(part.faces[mask].min())
            if len(part.points)-start != 45*feet._SIDES:
                raise ValueError(f"Check terminal rings of {name}")
            claws[name] = start

    if wide:
        for name in roster["eyes"]:
            groups[name] = [name]
        groups["Bill"] = roster["bill"]
        for name in groups["Bill"]:
            x = _attribute(scene.objects[name].data, "Rest")[:, 0]
            ends[name] = np.flatnonzero(x >= x.max()-.00025)
        groups["Tail"] = roster["wings"]["Tail"]
        if len(groups["Tail"]) != 2*len(wing.RECTRIX):
            raise ValueError("Check both halves of the fan")
        for side in ("Near", "Far"):
            remaining = set(roster["wings"][side])
            for kind, sizes in (("P", wing.PRIMARY), ("S", wing.SECONDARY)):
                names = sorted(n for n in remaining if n.startswith(f"{side} | {kind} "))
                if len(names) != len(sizes):
                    raise ValueError(f"Check {side} {kind} vane count")
                groups[side+" "+kind] = names
                remaining.difference_update(names)
            groups[side+" cover"] = sorted(remaining)
        used = {name for names in groups.values() for name in names}
        groups["Body and face"] = sorted(set(roster["bird"])-used)
        for label, names in groups.items():
            # Keep all vane geometry, including the individual frayed ends.
            # The separate contour fields still participate in the ray test.
            groups[label] = [n for n in names if not scene.objects[n].get("Tapered vanes")]
            if not groups[label]:
                raise ValueError(f"Missing hero meshes for {label}")
            if label == "Tail" or label.endswith((" P", " S")):
                for name in names:
                    ends[name] = _vane_tip(graph, name)
    return groups, pads, claws, ends, centres


def _lens(scene, cut, cam, expected):
    data = cam.data
    if (scene.get("Angle") != cut.name or data.sensor_fit != 'HORIZONTAL'
            or abs(data.sensor_width-36.) > .0001 or abs(data.lens-cut.focal) > .0001
            or not data.dof.use_dof or scene.render.resolution_percentage != 100
            or scene.render.fps != FPS or scene.render.fps_base != 1.):
        raise ValueError("Check the reopened landing camera, frame rate and sensor")
    if expected is not None:
        # Compare integer keys with the original optical brief. At a shutter
        # edge measure Blender interpolation, never a new analytical pose.
        position, target, focus, lens, aperture = expected
        axis = (target-position).normalized()
        basis = axis.to_track_quat('-Z', 'Y').to_matrix()
        rotation_error = max(abs(cam.matrix_world[i][j]-basis[i][j])
                             for i in range(3) for j in range(3))
        if (rotation_error > .00003 or (cam.matrix_world.translation-position).length > .000003
                or abs(data.lens-lens) > .0001 or abs(data.dof.aperture_fstop-aperture) > .0001
                or abs(data.dof.focus_distance-(focus-position).dot(axis)) > .000003):
            raise ValueError("Reopened camera disagrees with the original keyed optics")
    return dict(position_m=list(cam.matrix_world.translation),
                quaternion=list(cam.matrix_world.to_quaternion()), lens_mm=data.lens,
                focus_m=data.dof.focus_distance, aperture=data.dof.aperture_fstop)


def _probe(graph, cam, matrix, part, point, claw=None):
    """First surface on the segment from the near plane to a real mesh sample."""
    clip = matrix[:, :3] @ point + matrix[:, 3]
    if not cam.data.clip_start <= clip[3] <= cam.data.clip_end:
        return dict(status="depth")
    pixel = (clip[:2]/clip[3]*(.5, -.5)+.5)*NATIVE
    result = dict(xy_px=pixel.tolist())
    if np.any(pixel < 0.) or np.any(pixel >= NATIVE):
        return dict(result, status="outside")
    eye = cam.matrix_world.translation
    target = Vector((point*.001).tolist())
    start = eye.lerp(target, cam.data.clip_start/float(clip[3]))
    ray = target-start
    # Allow two micrometres at a target face for finite ray precision.
    hit, p, _, index, obj, _ = bpy.context.scene.ray_cast(
        graph, start, ray.normalized(), distance=ray.length+.000002)
    if not hit:
        return dict(result, status="miss")
    result.update(hit=obj.name, polygon=index, ahead_mm=(ray.length-(p-start).length)*1000.)
    if obj.name != part.names[0]:
        return dict(result, status="covered")
    if claw is not None:
        # A toe and its claw are the SAME object. The first face may
        # belong to a proximal fold even if the ray aimed at the point.
        if not 0 <= index < len(part.mesh.polygons):
            return dict(result, status="unknown face")
        ring = (min(part.mesh.polygons[index].vertices)-claw)//feet._SIDES
        if ring < 0:
            return dict(result, status="proximal")
        result["ring"] = ring
    return dict(result, status="target")


def _measure(cut, frame, offset, expected, layout, eyes):
    before = perf_counter()
    t = frame+offset
    scene = bpy.context.scene
    scene.frame_set(int(t), subframe=t-int(t))
    evaluated = scene.frame_current_final
    if abs(evaluated-t) > .0001:
        raise ValueError(f"Requested picture {t} but evaluated {evaluated}")
    graph, cam, matrix = survey._projection(t)
    lens = _lens(scene, cut, cam, expected if not offset else None)
    groups, pads, claws, ends, centres = layout
    gate, clipped, rays = {}, {}, {}

    def include(label, part, indices=None):
        # Each object contributes its actual deformed vertices. Keep the
        # individual exceptions as well as the four limiting objects.
        name = part.names[0]
        sample = part if indices is None else SimpleNamespace(
            names=part.names, points=part.points[indices])
        flags = []
        test = survey._inspect(matrix, cam, [sample], flags, witnesses=True)
        if indices is not None and "edge_vertices" in test:
            test["edge_vertices"] = [int(indices[i]) for i in test["edge_vertices"]]
        if flags:
            clipped.setdefault(label, {})[name] = test
        group = gate.setdefault(label, dict(vertices=0, clipped_depth=0, edges={}))
        group["vertices"] += test["vertices"]
        group["clipped_depth"] += test["clipped_depth"]
        for edge, margin, vertex in zip(EDGES, test.get("margins_px", []),
                                        test.get("edge_vertices", [])):
            previous = group["edges"].get(edge)
            if previous is None or margin < previous["px"]:
                group["edges"][edge] = dict(px=margin, mesh=name, vertex=vertex)

    for label, names in groups.items():
        for name in names:
            part = survey.Surface(graph, name)
            points = part.points
            include(label, part, pads.get(name))
            probes = {}
            if name in claws:
                tip = points[claws[name]:].reshape(45, feet._SIDES, 3)
                include(name+" | Talon", part, np.arange(claws[name], len(points)))
                probes["cap"] = tip[-1].mean(axis=0)
                if not offset:
                    probes["middle"] = tip[22].mean(axis=0)
                    probes["base"] = tip[8].mean(axis=0)
            elif name in eyes:
                # The cap and four points inside the pupil. The far eye
                # and the near eye have different, deliberate sight lines.
                iris = points.reshape(57, 144, 3)
                probes["centre"] = iris[0].mean(axis=0)
                if not offset:
                    for j in range(0, 144, 36):
                        probes[str(j)] = .5*(iris[19, j]+iris[20, j+1])
            elif name in centres:
                probes["cushion"] = points[centres[name]].mean(axis=0)
            elif name in ends:
                probes["end"] = points[ends[name]].mean(axis=0)
            if probes:
                rays[name] = {key: _probe(graph, cam, matrix, part, point, claws.get(name))
                              for key, point in probes.items()}
    return dict(frame=frame, time=t, evaluated=evaluated, offset=offset, camera=lens, gate=gate,
                clipped=clipped, rays=rays, elapsed_s=round(perf_counter()-before, 4))


def _record(summary, row):
    """Reduce only the current sample. Keep the full observations in the private trace."""
    at = dict(frame=row["frame"], time=row["time"])
    summary["samples"] += 1
    if not row["offset"]:
        summary["measured"].append(row["frame"])
    for label, group in row["gate"].items():
        for key in ("All", label):
            limits = summary["limits"].setdefault(key, {})
            for edge, witness in group["edges"].items():
                if edge not in limits or witness["px"] < limits[edge]["px"]:
                    limits[edge] = dict(witness, group=label, **at)
    if row["clipped"]:
        summary["clipped"].append(dict(at, groups={k: list(v) for k, v in row["clipped"].items()}))
    for name, probes in row["rays"].items():
        target = summary["sight"].setdefault(name, dict(rays=0, same_region=0, exceptions={}))
        for probe, result in probes.items():
            target["rays"] += 1
            if result["status"] == "target":
                target["same_region"] += 1
                if probe == "cap":
                    rings = target.setdefault("cap_rings", {})
                    ring = str(result["ring"])
                    rings[ring] = rings.get(ring, 0)+1
                continue
            key = probe+" | "+result["status"]
            if "hit" in result:
                key += " | "+result["hit"]
            issue = target["exceptions"].setdefault(key, dict(count=0, first=at))
            issue["count"] += 1
            issue["last"] = at


def run():
    library, mapping, dest, cut, frames, offsets = _arguments()
    before = perf_counter()
    trace, project = dest/"gate.jsonl", dest/"gate.blend"
    shutter = offsets[-1]-offsets[0]
    report = dict(blender=bpy.app.version_string, angle=cut.name, kind=cut.kind,
                  first=cut.first, stop=cut.stop, selected=frames, measured=[], resolution=NATIVE,
                  fps=FPS, shutter=shutter, offsets=offsets, garden=cut.name == "release",
                  samples=0, complete=False, limits={}, clipped=[], sight={})
    phase = "private inputs"
    try:
        report["clock_sha256"] = native._digest(mapping)
        if report["clock_sha256"] != native.CLOCK:
            raise ValueError("Use the preserved private MapV2 edit")
        report["code_sha256"] = survey._source()
        timeline = native.edit.read(mapping)
        phase = "build and reopen"
        print("Building landing gate", cut.name, flush=True)
        roster, cameras, maps = survey._study(library, timeline, cut.kind, frames, project,
                                              cut=cut, shutter=shutter)
        expected = roster.pop("optics")
        scene = bpy.context.scene
        if (scene.camera.name != cameras[cut.kind] or scene.get("Angle") != cut.name
                or scene.render.use_motion_blur != bool(shutter)
                or abs(scene.render.motion_blur_shutter-shutter) > .000001):
            raise ValueError("Check the reopened camera and exposure")
        layout = _layout(roster, cut.kind == "flight")
        report.update(camera=scene.camera.name, meshes=layout[0], objects=len(scene.objects),
                      project_sha256=native._digest(project), maps=maps,
                      preparation_s=round(perf_counter()-before, 3))
        with trace.open("x", encoding="utf-8") as output:
            for frame in frames:
                print("Measuring", cut.name, frame, flush=True)
                previous = None
                for offset in offsets:
                    phase = f"{cut.name} picture {frame}, offset {offset:g}"
                    row = _measure(cut, frame, offset, expected[frame], layout, roster["eyes"])
                    if previous is not None and row["evaluated"] <= previous:
                        raise ValueError("Selected shutter samples coincide at Blender precision")
                    previous = row["evaluated"]
                    print(json.dumps(row, allow_nan=False), file=output, flush=True)
                    _record(report, row)
        phase = "verify coverage and inputs"
        if report["measured"] != frames or report["samples"] != len(frames)*len(offsets):
            raise ValueError("Missing selected pictures or shutter samples")
        if (native._digest(mapping) != native.CLOCK or survey._source() != report["code_sha256"]
                or survey._maps(library) != maps):
            raise ValueError("Edit, source or linked assets changed during the gate audit")
        report["trace_sha256"] = native._digest(trace)
        report["complete"] = True
    except Exception as exc:
        report["failure"] = native._failure(exc, phase)
    report["elapsed_s"] = round(perf_counter()-before, 3)
    native._write(dest/"summary.json", report)
    if not report["complete"]:
        raise RuntimeError("Incomplete gate audit. Inspect the new summary.json.")
    print("Inspect limits, clipped samples and sight exceptions against the photographs.", flush=True)


if __name__ == "__main__":
    run()
