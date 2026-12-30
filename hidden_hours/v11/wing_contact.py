"""Reopen the verified Under camera at 574 and measure both wings without rendering."""
import argparse
from collections import Counter
from functools import cached_property
from hashlib import sha256
import json
from pathlib import Path
import sys

import bpy
from mathutils.bvhtree import BVHTree
import numpy as np

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent))
import render
from v11 import check_clearance as survey, develop, vane, viewpoints


# FLIGHT-W07.md. The sealed trace includes the full hashes of the camera
# receipt, original study, camera copy, print and MapV2 edit.
BASELINE = "19fd0c481caad6c6839b58919e523b4c739bd327b66ec4c075371dda845f55ec"
RAY_EPS = .002  # mm, for comparing separate scene and per-vane ray queries
SHORT = ("Greater", "Palm lining")
LONG = ("S", "P")
COUNTS = ("candidates", "planes", "plane_only", "finite", "unresolved", "external_core",
          "external_rim", "external_loose", "shared_root")


def _read(path):
    if path.resolve(strict=True) != path:
        raise ValueError("Keep the registered files in their original folders")
    raw = path.read_bytes()
    return json.loads(raw), sha256(raw).hexdigest()


def _open(home, root, edition):
    """Keep archived provenance distinct from a current source-checked build."""
    tests = root/"Tests"
    prior, digest = _read(tests/"Bird07Trace"/"Check574"/"trace.json")
    if digest != BASELINE:
        raise ValueError("Expected the registered W07 Under trace from FLIGHT-W07")
    reference = prior["views"]["Under"]
    group = tests/("Bird"+edition[1:])
    pose, check = group/"Pose574", group/"Check574"
    saved, receipt = _read(check/"views.json")
    study, recipe = _read(pose/"study.json")
    project, original = check/"Views.blend", pose/"flight.blend"
    photo = check/"Under.png"
    clock = home/"Private"/"MapV2"/"edit.json"
    if any(p.resolve(strict=True) != p for p in (project, original, photo, clock)):
        raise ValueError("Use direct private flight study paths")
    records = saved["views"]
    picture = records["Under"]["picture"]
    if edition == "W07":
        if (receipt != prior["receipt"] or saved["project"] != prior["project"]
                or saved["original"] != prior["original"] or picture != reference["picture"]
                or render.signature(original) != prior["original"]):
            raise ValueError("Changed W07 flight study")
    elif develop._project(home, pose) != (study, original):
        raise ValueError("Expected a fresh build and its matching source")
    viewpoints._check_pose(study)
    if (study["frame"] != 574 or study["maps"] or "picture" in study
            or study["version"] != bpy.app.version_string or study["sharp"] is not True
            or study["denoise"] is not True or study["exposure"] != -.36
            or saved["exposure"] != study["exposure"] or saved["clock"] != prior["clock"]
            or render.signature(clock) != prior["clock"] or saved["settings"] != prior["settings"]
            or study["settings"] != prior["settings"] or saved["original"] != study["project"]
            or saved["build"] != pose.relative_to(root).as_posix()
            or render.signature(project) != saved["project"]
            or not render.complete(photo, study["settings"]) or render.signature(photo) != picture):
        raise ValueError("Check the original neutral pose, clock, projects and Under print")

    scene = develop._scene(dict(study, objects=study["objects"]+2), project)
    develop._check_camera(scene, study)
    rig = scene.collection.children.get("Parus major | Male")
    views = {"Flight": ("Camera | Flight", 574), "Under": ("Inspection | Under", 574)}
    if (not viewpoints._isolated(scene) or not rig or len(bpy.data.scenes) != 1
            or len(scene.view_layers) != 1 or scene.unit_settings.scale_length != 1.
            or scene.camera.name != "Camera | Flight" or set(records) != set(views)
            or scene.get("Production") != "The Hidden Hours / V11"
            or any(o.type == "MESH" and o.name not in rig.objects for o in scene.objects)):
        raise ValueError("Expected one isolated flight study")
    measured = viewpoints._optics(scene, views, study)
    for label, optics in measured.items():
        if any(records[label][k] != v for k, v in optics.items()):
            raise ValueError(f"Changed camera at {label}")
    view = measured["Under"]
    if any(reference[k] != v for k, v in view.items()):
        raise ValueError("Under must match the W07 inspection lens exactly")
    scene.camera = scene.objects[view["camera"]]
    scene.frame_set(574)
    viewpoints._trace(scene, "Under", view)
    grid = view.pop("surfaces")
    baseline = reference["surfaces"]
    if len(grid) != 394 or [r["pixel"] for r in grid] != [r["pixel"] for r in baseline]:
        raise ValueError("Expected the W07 pixel grid")
    for repeat in (records["Under"].get("surfaces"), baseline if edition == "W07" else None):
        if repeat is not None and any((a["pixel"], a["object"], a.get("polygon")) !=
                                      (b["pixel"], b["object"], b.get("polygon"))
                                      for a, b in zip(grid, repeat, strict=True)):
            raise ValueError("First surfaces disagree with the saved trace")
    source = dict(edition=edition, w07_source=prior["w07_source"],
                  current_code=develop._digest(study["code"]) if edition != "W07" else None,
                  baseline=BASELINE, receipt=receipt, study=recipe, original=saved["original"],
                  project=saved["project"], picture=picture, clock=prior["clock"], view=view,
                  probes={f: render.signature(HERE/f)
                          for f in ("wing_contact.py", "viewpoints.py", "check_clearance.py")})
    return source, grid, baseline


class Blade(survey.Surface):
    """Evaluated triangles in thorax mm with the original vertex station labels."""
    def __init__(self, graph, inverse, side, kind, i):
        self.name, self.kind = f"{side} | {kind} {i:02d}", kind
        super().__init__(graph, self.name)
        obj = bpy.context.scene.objects[self.name]
        parent = "Elbow" if kind in ("Greater", "S") else "Wrist"
        keys = obj.data.shape_keys
        field = obj.data.attributes["Barb field"]
        if (obj.modifiers or not obj.animation_data or not keys or not keys.animation_data
                or "Flank camber" not in keys.key_blocks or not obj.visible_camera
                or (kind in LONG) != ("Load at tip" in keys.key_blocks)
                or obj.parent.name != side+" | "+parent or field.domain != 'POINT'
                or len(field.data) != len(self.points)):
            raise ValueError(f"Check the moving feather and its attachment on {self.name}")
        self.points = self.points @ inverse[:3, :3].T + 1000*inverse[:3, 3]
        posed = np.asarray(obj.evaluated_get(graph).matrix_world, dtype=np.float64)
        self.outward = inverse[:3, :3] @ posed[:3, 2]
        if abs(np.linalg.norm(self.outward)-1.) > 1.e-5:
            raise ValueError("Read feather relief in unscaled local millimetres")
        self.outward /= np.linalg.norm(self.outward)
        self.deployed = 1.-keys.key_blocks["Flank camber"].value
        self.low, self.high = self.points.min(axis=0), self.points.max(axis=0)
        self.length = float(obj["Vane length mm"])
        data = np.empty(3*len(self.points), dtype=np.float32)
        field.data.foreach_get("vector", data)
        station, width, _ = data.reshape(-1, 3).T
        self.tip = self.length-station.astype(np.float64)/11.7
        if (not np.isfinite(data).all() or not np.isfinite(self.points).all()
                or not 0. < self.length < 100. or abs(self.tip.min()) > .0001
                or abs(self.tip.max()-self.length) > .0001):
            raise ValueError(f"Check the shaft stations on {self.name}")
        self.tip = self.tip.clip(0., self.length)
        self.polygons = np.empty(len(self.faces), dtype=np.int32)
        self.mesh.loop_triangles.foreach_get("polygon_index", self.polygons)
        # A stray strip holds one station. In vane.fringe the station varies,
        # but both vertices across each narrow strip share (station, |u|).
        t, u = station[self.faces], width[self.faces]/1.8
        doubled = (t == np.roll(t, 1, axis=1)) & (u == np.roll(u, 1, axis=1))
        self.region = np.full(len(t), "web", dtype="U6")
        self.region[u.min(axis=1) >= .96] = "rim"
        self.region[doubled.any(axis=1)] = "fringe"
        self.region[np.ptp(t, axis=1) == 0.] = "barb"
        self.region[u.max(axis=1) == 0.] = "shaft"
        expected = {"web", "rim", "barb", "shaft"}
        if kind in SHORT:
            expected.add("fringe")
        if set(self.region) != expected:
            raise ValueError(f"Check web, stem and strip topology on {self.name}")

    @cached_property
    def sheet(self):
        # Keep the continuous outer rim in the backing surface behind a ray.
        ids = np.flatnonzero(~np.isin(self.region, ("barb", "fringe")))
        tree = BVHTree.FromPolygons(self.points.tolist(), self.faces[ids].tolist(),
                                    all_triangles=True)
        return tree, ids

    def at(self, point, triangle):
        indices = self.faces[triangle]
        p = self.points[indices]
        uv, _, rank, _ = np.linalg.lstsq((p[1:]-p[0]).T, point-p[0], rcond=None)
        if rank != 2:
            raise ValueError(f"Degenerate visible triangle on {self.name}")
        tip = self.tip[indices]
        s = float(self.length-tip[0]-uv @ (tip[1:]-tip[0]))
        return dict(name=self.name, face=int(self.polygons[triangle]), triangle=int(triangle),
                    part=str(self.region[triangle]), shaft_mm=s, ratio=s/self.length)

    def layer(self, eye, point):
        tree, indices = self.sheet
        delta = point-eye
        depth = np.linalg.norm(delta)
        p, _, index, distance = tree.ray_cast(eye.tolist(), (delta/depth).tolist())
        if index is None:
            return None
        behind = float(distance-depth)
        order = "behind" if behind > RAY_EPS else "ahead" if behind < -RAY_EPS else "uncertain"
        return dict(self.at(np.asarray(p), indices[index]), behind_mm=behind, order=order)


def _visible(row, vane, remiges, eye):
    """Match the first photographed polygon, then look behind and beside it."""
    point = np.asarray(row["body_mm"])
    ids = np.flatnonzero(vane.polygons == row["polygon"])
    if not len(ids):
        raise ValueError(f"Missing visible polygon at {row['pixel']}")
    faces = vane.points[vane.faces[ids]]
    _, error, k, _, nearest = survey._features(np.broadcast_to(point, faces.shape), faces)
    if error > RAY_EPS:
        raise ValueError(f"First face changed at {row['pixel']}")
    layers, neighbours = [], []
    for blade in remiges:
        tree, indices = blade.sheet
        p, _, index, distance = tree.find_nearest(point.tolist())
        neighbours.append(dict(blade.at(np.asarray(p), indices[index]), gap_mm=distance))
        layer = blade.layer(eye, point)
        if layer:
            layers.append(layer)
    return dict(pixel=row["pixel"], body_mm=row["body_mm"], local_mm=row["local_mm"],
                first=vane.at(nearest, ids[k]), face_error_mm=error,
                closest=min(neighbours, key=lambda x: x["gap_mm"]),
                s02=next(x for x in neighbours if x["name"].endswith(" | S 02")),
                layers=sorted(layers, key=lambda x: x["behind_mm"]))


def _range(group, key, values):
    lo, hi = group.get(key, (np.inf, -np.inf))
    group[key] = (min(lo, float(values.min())), max(hi, float(values.max())))


def _pair(a, b, samples):
    """Keep triangle evidence separate from the ordering of two visible layers."""
    pairs = sorted(a.tree.overlap(b.tree))
    if not pairs:
        return None
    seen = [s for s in samples if any(h["name"] == b.name and h["order"] == "behind"
                                      for h in s["layers"])]
    visible_faces = {s["first"]["face"] for s in seen}
    points = np.array([s["body_mm"] for s in seen])
    groups, closest = {}, None
    plane = finite = roots = loose = rim = external = on_face = 0
    for start in range(0, len(pairs), survey._BATCH):
        batch = pairs[start:start+survey._BATCH]
        flags, spans = survey._spans(a, b, batch, stations=True)
        plane += int(flags.sum())
        for k, segment, a_tip, b_tip, span in spans:
            i, j = batch[k]
            finite += 1
            short, long = a.length-a_tip, b.length-b_tip
            sa, sb = short/a.length, long/b.length
            # Only call a segment proximal when BOTH ends are in the
            # shoulder growth zone on BOTH shafts. Keep exact stations.
            zone = "root" if max(sa.max(), sb.max()) <= .31 else "outer"
            if sa.max() >= .75:
                zone = "tip"
            parts = (str(a.region[i]), str(b.region[j]))
            group = groups.setdefault((zone, *parts), dict(zone=zone, parts=parts, finite=0))
            group["finite"] += 1
            for name, values in (("short_mm", short), ("short_ratio", sa),
                                 ("remex_mm", long), ("remex_ratio", sb)):
                _range(group, name, values)
            faces = (int(a.polygons[i]), int(b.polygons[j]))
            if "longest" not in group or span > group["longest"]["span_mm"]:
                group["longest"] = dict(triangles=[i, j], faces=faces, span_mm=span,
                                        ends_body_mm=segment.tolist(), short_mm=short.tolist(),
                                        remex_mm=long.tolist())
            if zone == "root":
                roots += 1
                continue
            if set(parts) & {"barb", "fringe"}:
                loose += 1
                continue
            if "rim" in parts:
                rim += 1
                continue
            external += 1
            if not seen:
                continue
            on_face += int(faces[0] in visible_faces)
            axis = segment[1]-segment[0]
            t = ((points-segment[0]) @ axis/(axis @ axis)).clip(0., 1.)
            p = segment[0]+t[:, None]*axis
            gaps = np.linalg.norm(points-p, axis=1)
            m = int(gaps.argmin())
            if closest is None or gaps[m] < closest["gap_mm"]:
                closest = dict(pixel=seen[m]["pixel"], gap_mm=float(gaps[m]), faces=faces,
                               triangles=[i, j], body_mm=p[m].tolist(), parts=parts,
                               short_mm=float(short[0]+t[m]*(short[1]-short[0])),
                               remex_mm=float(long[0]+t[m]*(long[1]-long[0])))
    return dict(short=a.name, remex=b.name, lengths_mm=[a.length, b.length],
                candidates=len(pairs), planes=plane, finite=finite, plane_only=plane-finite,
                unresolved=len(pairs)-finite, external_core=external, same_face=on_face,
                external_rim=rim, external_loose=loose, shared_root=roots,
                behind_pixels=[s["pixel"] for s in seen], closest_external=closest,
                sections=[groups[key] for key in sorted(groups)])


def _priority(pair):
    # Prefer the photographed polygon over an overlap elsewhere on the vane.
    core = [g for g in pair["sections"] if g["zone"] != "root"
            and set(g["parts"]) <= {"web", "shaft"}]
    distance = pair["closest_external"]
    return (not pair["same_face"], distance is None, not core,
            distance["gap_mm"] if distance else np.inf,
            -max((g["short_ratio"][1] for g in core), default=0.),
            not pair["external_rim"], not pair["external_loose"],
            not pair["finite"], pair["short"], pair["remex"])


def _over_hand(a, b, index):
    """Signed clearances along the covert's +Z, independent of the camera."""
    sheet, remex_faces = b.sheet
    ratio = 1.-a.tip/a.length
    ids = np.flatnonzero(np.isin(a.region, ("web", "rim", "shaft")))
    # Include rim points even where the rolled edge lies well below its
    # shaft. At a triangle centre use the interpolated lift of its vertices.
    vertices = np.unique(a.faces[ids])
    lift = a.deployed*np.array([vane.wrist_turn(index, t) for t in ratio])
    samples = dict(vertices=0, centres=0, misses=0, below=0, grazing=0)
    least = None
    for mode, keys in (("vertices", vertices), ("centres", ids)):
        for key in keys:
            group = [key] if mode == "vertices" else a.faces[key]
            t = float(ratio[group].mean())
            if t < .6:
                continue
            samples[mode] += 1
            p = a.points[group].mean(axis=0)
            # Start above the deployed bar so a primary passing through
            # from below still yields a negative separation.
            _, _, face, depth = sheet.ray_cast((p+8.*a.outward).tolist(),
                                                (-a.outward).tolist(), 16.)
            if face is None:
                samples["misses"] += 1
                continue
            gap = depth-8.
            samples["below"] += int(gap < -RAY_EPS)
            samples["grazing"] += int(abs(gap) <= RAY_EPS)
            if least is None or gap < least["gap_mm"]:
                tri = int(remex_faces[face])
                least = dict(mode=mode, index=int(key), ratio=t, body_mm=p.tolist(),
                             lift_mm=float(lift[group].mean()), gap_mm=gap,
                             remex_face=int(b.polygons[tri]), remex_part=str(b.region[tri]))
    return dict(short=a.name, remex=b.name, axis=a.outward.tolist(), fraction=a.deployed,
                samples=samples, minimum=least)


def _study(source, grid, baseline):
    scene = bpy.context.scene
    graph = bpy.context.evaluated_depsgraph_get()
    body = scene.objects["Thorax | Flight"].evaluated_get(graph)
    world = np.asarray(body.matrix_world, dtype=np.float64)
    axes = world[:3, :3]
    if np.linalg.det(axes) <= 0. or not np.allclose(axes.T @ axes, np.eye(3), atol=1.e-6):
        raise ValueError("Check body scale and orientation")
    inverse = np.linalg.inv(world)
    eye = 1000*(inverse @ np.array([*source["view"]["origin"], 1.]))[:3]
    slivers = [dict(pixel=b["pixel"], w07=a["object"], first=b["object"], face=b.get("polygon"),
                    body_mm=b.get("body_mm"))
               for a, b in zip(baseline, grid, strict=True) if b["pixel"][0] <= 590]
    if len(slivers) != 140:
        raise ValueError("Check the two pale sliver transects")
    exposed = sum((r["first"] or "").startswith("Near | Greater ") for r in slivers)
    pairs, rays, totals, wrist = [], [], {}, []
    measure_turn = source["edition"] not in ("W07", "W08")
    for side in ("Near", "Far"):
        long = [Blade(graph, inverse, side, kind, i) for kind, count in (("S", 9), ("P", 10))
                for i in range(1, count+1)]
        for kind in SHORT:
            for i in range(1, 5):
                a = Blade(graph, inverse, side, kind, i)
                seen = [_visible(r, a, long, eye) for r in grid if r["object"] == a.name]
                rays.extend(seen)
                # Even when W08 hides a W07 tip, ask where that same vane
                # now sits behind the new first surface on this sightline.
                for r in slivers:
                    if r["w07"] == a.name and r["first"]:
                        r["original_vane"] = a.layer(eye, np.asarray(r["body_mm"]))
                for b in long:
                    if (measure_turn and kind == "Greater" and i <= 2
                            and b.name in (side+" | P 01", side+" | P 02")):
                        wrist.append(_over_hand(a, b, i))
                    group = f"{side} | {kind} vs {b.kind}"
                    if group not in totals:
                        totals[group] = Counter(dict.fromkeys(COUNTS, 0), box_tests=0,
                                                external_pairs=0)
                    total = totals[group]
                    total["pairs"] += 1
                    if np.any(np.maximum(a.low, b.low) > np.minimum(a.high, b.high)+.001):
                        continue
                    total["box_tests"] += 1
                    pair = _pair(a, b, seen)
                    if pair:
                        pairs.append(pair)
                        for key in COUNTS:
                            total[key] += pair[key]
                        total["external_pairs"] += int(bool(pair["external_core"]))
    if measure_turn and len(wrist) != 8:
        raise ValueError("Check both outer coverts and the first two primaries on both wings")
    for counts in totals.values():
        counts["external_pair_ratio"] = counts["external_pairs"]/counts["pairs"]
    return dict(source=source, transverse_mm=survey._TRANSVERSE, ray_tolerance_mm=RAY_EPS,
                sliver_hits=exposed, sliver_ratio=exposed/len(slivers), slivers=slivers,
                first_hits=rays, totals=totals, overlaps=sorted(pairs, key=_priority),
                wrist=wrist)


def run():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--study", required=True, choices=tuple(f"W{i:02d}" for i in range(7, 100)))
    args = survey._options(parser)
    library, _, dest = survey._paths(parser, args)
    result = _study(*_open(args.home.resolve(strict=True), library.parent, args.study))
    with (dest/"contact.json").open("x", encoding="utf-8") as file:
        json.dump(result, file, indent=2, allow_nan=False)
    print(args.study, "Under 574", result["sliver_hits"], "greater hits in 140 rays",
          len(result["overlaps"]), "feather pairs with BVH candidates", flush=True)


if __name__ == "__main__":
    run()
