"""Locate strain and contact on reopened Studio hands at final subdivision."""
from collections import Counter
import json
from pathlib import Path
import sys
from time import perf_counter
from types import SimpleNamespace

import bpy
from mathutils import Euler, Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
if not __package__:
    sys.path.insert(0, str(HERE.parent))
    __package__ = "v11"

from . import check_hands as replay
from . import collision, hand, human_rig, interaction, skin
from .contract import Study


WEB = "Thumb/Index"
CUP = "First web cup"
# Windows W03, checkout 6fb8711. Each receipt in turn identifies its native
# project, measurement log, clock, skin image and the source of the rig.
RECEIPTS = {
    "tap": ("HandsTap03", 1214, "Left",
            "2e2fd400c8c2a8282c4b76ede6c388dc9253fa8bb1b0cdd87c784da7f3aab4d3"),
    "lift": ("HandsLift03", 1170, "Left",
             "3277f33f7ffec45f17325c72b14597d59ba4eb554f941ce5a9ba1ade74d60a50"),
    "enter": ("HandsEnter03", 1382, "Right",
              "964f1ca51c96ade3e4c89636abd1f4675b67f7713b19d0ec93a717349b67645f"),
    "relax": ("HandsRelax03", 1396, "Right",
              "7ae8af6e1b3d353fc272751575f4dcfa1159ef667e9bc822ab639f01f1af528d"),
    "setdown": ("HandsSetdown03", 1281, "Left",
                "6eacf32b87f9f2ca90ac49f30cd2faa95e013b1273b6b6893f62c7c956610403"),
}


def _open(library, mapping, window, report):
    """Only reopen an authenticated motion study with unchanged hand dependencies."""
    folder, picture, side, expected = RECEIPTS[window]
    src = library.parent/"Tests"/folder
    project, trace, receipt = (src/name for name in ("hands.blend", "measurements.jsonl", "summary.json"))
    if any(p.resolve(strict=True) != p or not p.is_file() for p in (project, trace, receipt)):
        raise ValueError("Expected private hand files")
    if replay._digest(receipt) != expected:
        raise ValueError("Check Windows W03 summary")
    saved = json.loads(receipt.read_text(encoding="utf-8"))
    report["input_sha256"] = {p.name: replay._digest(p) for p in (receipt, project, trace)}
    first, frame, last = replay.WINDOWS[window]
    frames = list(range(first, last+1))
    if (saved["window"] != window or saved["blender"] != bpy.app.version_string
            or saved["status"] not in ("review", "measured") or saved["errors"]
            or saved["frames"] != frames or picture not in saved["surface_frames"]
            or saved["skin_sha256"] != skin.MACRO_SHA
            or saved["clock_sha256"] != replay.CLOCK or replay._digest(mapping) != replay.CLOCK
            or any(report["input_sha256"][p.name] != saved["files_sha256"][p.name]
                   for p in (project, trace))):
        raise ValueError("Hand provenance mismatch")
    # Other roles can revise scenery and optical studies after this hand build.
    for name in ("edit", "__init__", "check_hands", "contract", "interaction", "skin",
                 "hand", "human_pose", "human_rig", "collision"):
        path = (HERE.parent if name == "edit" else HERE)/(name+".py")
        if replay._digest(path) != saved["code_sha256"][path.name]:
            raise ValueError("Hand source changed")
    rows = [json.loads(line) for line in trace.read_text(encoding="utf-8").splitlines()]
    if [r["frame"] for r in rows] != frames or any(r["errors"] for r in rows):
        raise ValueError("Incomplete native replay")
    kind = "phone" if frame < 1256 else "desk"
    ctx = Study(None, library, kind, picture, first, last, replay.edit.read(mapping))
    checks = {r["frame"]: r["build"] for r in rows}
    # The project stores the rig and measurements. Reconstruct the open edge
    # list from the original neutral skin after reopening.
    replay._reopen(ctx, project, window, checks, saved["neutral"], [])
    scene = ctx.scene
    scene.frame_set(picture)
    if (ctx.event("08", "tap") != 1214 or scene.render.fps != 24 or scene.render.fps_base != 1
            or scene.unit_settings.scale_length != 1 or bpy.data.libraries or bpy.data.sounds):
        raise ValueError("Unexpected hand clock or links")
    state = interaction.sample(ctx, picture)
    targets = replay._targets(picture, state, checks[picture], [])
    if json.loads(json.dumps(targets)) != rows[picture-first]["targets"]:
        raise ValueError("Changed support or device")
    if window == "tap" and (state.left.pinch, state.left.support, state.right.pressure) != (1., 1., 1.):
        raise ValueError("Not the supported tap")
    report.update(targets=targets, frame=picture, side=side)
    return ctx, state, {r["frame"]: r for r in rows}


def _rig(scene, side, subject):
    prefix = side+" | "
    objects = scene.objects
    body = objects[prefix+"Studio relief"]
    left = side == "Left"
    if side == subject:
        # Leave every original action, key and object alone. Keep the armature,
        # its pose and the real two-level curvature modifier on the study copy.
        original = body
        body = original.copy()
        body.data = original.data.copy()
        keys = body.data.shape_keys
        if not keys or keys == original.data.shape_keys:
            raise ValueError("Expected an independent copy of the loaded skin")
        keys.animation_data_clear()
        for key in list(keys.key_blocks)[1:]:
            key.value = original.data.shape_keys.key_blocks[key.name].value
        scene.collection.objects.link(body)
    arm = objects[prefix+"Digits"]
    smooth = body.modifiers["Final curvature"]
    deform = body.modifiers["Anatomical controls"]
    if (deform.object != arm or not deform.show_viewport or not smooth.show_viewport
            or smooth.levels != 2 or smooth.render_levels != 2):
        raise ValueError("Expected final Studio skin")
    pads = {d: SimpleNamespace(group=body.vertex_groups[d+" 3"].index)
            for d in (("Thumb", "Index", "Middle") if left else ("Index",))}
    return SimpleNamespace(side=side, left=left, body=body, arm=arm, pads=pads, webs={},
                           sleeve=objects[prefix+"Turned cuff"],
                           digits=[SimpleNamespace(name=d) for d in human_rig.DIGITS],
                           nails=[objects[prefix+d+" nail"] for d in human_rig.DIGITS])


def _phone(state):
    return (Matrix.Translation(state.phone.location)
            @ Euler(state.phone.rotation).to_matrix().to_4x4()).inverted()


def _transition(ctx, rows, report):
    """Read the real key changes and the lowest point of the left skin, without a new pose."""
    rig = _rig(ctx.scene, "Left", None)
    frames = range(1270, 1282) if report["window"] == "setdown" else (1150, 1160, 1161, 1162, 1170)
    previous, last = {}, None
    report["motion"] = []
    for frame in frames:
        ctx.scene.frame_set(frame)
        state = interaction.sample(ctx, frame)
        source = rows[frame]
        arm = rig.arm.evaluated_get(bpy.context.evaluated_depsgraph_get())
        tip = arm.matrix_world @ arm.pose.bones["Middle 3"].tail
        joints = {name: arm.pose.bones[name].rotation_quaternion.copy()
                  for name in ("Middle 1", "Middle 2", "Middle 3")}
        step = {n: round(replay._angle(previous[n], q), 5) for n, q in joints.items() if last == frame-1}
        previous, last = joints, frame
        peak = source["motion"]["Left"]
        if peak["joint"] in step and abs(step[peak["joint"]]-peak["step_deg"]) > .02:
            raise ValueError("Middle finger motion changed")
        with human_rig.evaluated(rig.body) as mesh:
            world = rig.body.matrix_world
            points = [world @ v.co for v in mesh.vertices]
            i = min(range(len(points)), key=lambda k: points[k].z)
            v, point = mesh.vertices[i], points[i]
            below = Counter(collision.bone(rig.body, vertex) for vertex, p in zip(mesh.vertices, points)
                            if p.z < interaction.DESK_Z)
            gap = round(1000*(point.z-interaction.DESK_Z), 5)
            old = source["build"]["Left"]
            if old["desk_part"] == rig.body.name and abs(old["desk_mm"]-gap) > .01:
                raise ValueError("Desk clearance changed")
            pads = hand._contacts(rig, state, mesh, world)
            report["motion"].append(dict(
                frame=frame, support=state.left.support, pinch=state.left.pinch,
                cup=rig.body.data.shape_keys.key_blocks[CUP].value,
                middle_steps_deg=step, middle_tip_mm=replay._mm(tip),
                phone_low_mm=source["targets"]["low_edge_mm"], skin_gap_mm=gap,
                vertex=i, dominant=collision.bone(rig.body, v), below_by_bone=dict(below),
                world_mm=replay._mm(point), wrist_mm=replay._mm(v.co),
                phone_mm=replay._mm(_phone(state) @ point), pads=pads))
    ctx.scene.frame_set(ctx.frame)


def _neutral(rig):
    """Recover the same directed edge selection and neutral space as hand._neutral."""
    body = rig.body
    deform = body.modifiers["Anatomical controls"]
    keys = body.data.shape_keys.key_blocks
    values = {k.name: k.value for k in list(keys)[1:]}
    sign = 1 if rig.left else -1
    rig.webs = {WEB: human_rig._neutral(sign, human_rig.WEBS[WEB])}
    try:
        deform.show_viewport = False
        for key in list(keys)[1:]:
            key.value = 0.
        with human_rig.evaluated(body) as mesh:
            origin = Vector((-.102*sign, -.06, .061))
            rest = collision.Surface(rig)
            rest.add(body, mesh, [origin+v.co for v in mesh.vertices])
            lengths = {(i, j): length for i, j, length, _ in rest.web}
            incident = {tuple(sorted(e)): e for e in lengths}
            adjacent = {e: [] for e in lengths}
            areas = {}
            for face in mesh.polygons:
                corners = tuple(face.vertices)
                for a, b in zip(corners, corners[1:]+corners[:1]):
                    key = (min(a, b), max(a, b))
                    if key in incident:
                        adjacent[incident[key]].append(face.index)
                        areas[face.index] = face.area
            if not lengths or not all(adjacent.values()) or min(areas.values()) <= 0:
                raise ValueError("Incomplete neutral tissue")
            vertices = {i for edge in lengths for i in edge}
            ring = {}
            for edge in mesh.edges:
                i, j = edge.vertices
                if i in vertices or j in vertices:
                    d = (rest.points[j]-rest.points[i]).length
                    if d > .0001:
                        ring[i, j] = d
            vertices.update(i for edge in ring for i in edge)
            return SimpleNamespace(lengths=lengths, adjacent=adjacent, ring=ring, areas=areas,
                                   local={i: mesh.vertices[i].co.copy() for i in vertices},
                                   labels={i: rest.labels[i] for i in vertices},
                                   size=(len(mesh.vertices), len(mesh.polygons)))
    finally:
        rig.webs = {}
        for name, value in values.items():
            keys[name].value = value
        deform.show_viewport = True


class _Skin(collision.Surface):
    """Keep the web from the same mesh that supplies pad and collision evidence."""
    def __init__(self, rig, patch):
        super().__init__(rig)
        self.patch = patch

    def add(self, obj, mesh, points):
        super().add(obj, mesh, points)
        if self.patch and obj == self.rig.body:
            if self.patch.size != (len(mesh.vertices), len(mesh.polygons)):
                raise ValueError("Final topology changed")
            self.world = {i: points[i] for i in self.patch.local}
            self.local = {i: mesh.vertices[i].co.copy() for i in self.patch.local}
            self.areas = {i: mesh.polygons[i].area for i in self.patch.areas}


def _distribution(values):
    ordered = sorted(values)
    return {f"p{p}": round(ordered[round((len(ordered)-1)*p/100)], 5)
            for p in (0, 5, 50, 95, 99, 100)}


def _measure(rigs, subject, state, rest, weight):
    if weight is not None:
        keys = subject.body.data.shape_keys
        keys.key_blocks[CUP].value = weight
        keys.update_tag()
    pair = [_Skin(r, rest if r is subject else None) for r in rigs]
    contacts = {s.rig.side: hand._clearance(s.rig, state, s) for s in pair}
    if weight is not None and abs(keys.key_blocks[CUP].value-weight) > .00001:
        raise ValueError("Key did not hold")
    tissue = pair[0 if subject.left else 1]
    cross = collision.inspect(*pair)
    ring = {(i, j): (tissue.world[j]-tissue.world[i]).length/d for (i, j), d in rest.ring.items()}
    stretch = {e: ring[e] for e in rest.lengths}
    area = {i: tissue.areas[i]/a for i, a in rest.areas.items()}
    high = [edge for edge, ratio in stretch.items() if ratio > 1.8]
    affected = {i for edge in high for i in rest.adjacent[edge]}
    footprint = sum(rest.areas[i] for i in affected)
    smallest = sorted(area, key=area.get)[:3]
    row = dict(cup=weight, edge_ratios=_distribution(stretch.values()),
               over_1_8=len(high), under_0_5=sum(v < .5 for v in stretch.values()),
               rest_area_touching_over_mm2=round(1e6*footprint, 5),
               face_ratios=_distribution(area.values()),
               faces_under_half=sum(v < .5 for v in area.values()),
               most_compressed=[dict(face=i, rest_mm2=round(rest.areas[i]*1e6, 6),
                                     posed_mm2=round(tissue.areas[i]*1e6, 6),
                                     ratio=round(area[i], 5)) for i in smallest],
               contacts=contacts, crossings=cross)
    review = [name for name in replay.COUNTS if cross[name]]
    for side, values in contacts.items():
        for pad, data in values["pads"].items():
            if abs(data["error_mm"]) > .20 or data["lateral_mm"] > .70:
                review.append(side+" "+pad)
        for field in ("case_mm", "nail_case_mm", "desk_mm", "deck_mm", "active_key_mm", "other_key_mm"):
            if values[field] is not None and values[field] < -.15:
                review.append(side+" "+field)
    if high or row["under_0_5"] or row["faces_under_half"]:
        review.append(subject.side+" web")
    row["review"] = review
    return SimpleNamespace(row=row, tissue=tissue, stretch=stretch, area=area, ring=ring)


def _witness(edge, rest, samples, inverse):
    i, j = edge
    neighbours = [e for e in rest.ring if e != edge and (i in e or j in e)]
    details = []
    for sample in samples:
        local, world = sample.tissue.local, sample.tissue.world
        span = local[j]-local[i]
        phone = [inverse @ world[k] for k in edge]
        details.append(dict(
            cup=sample.row["cup"], ratio=round(sample.stretch[edge], 6),
            length_mm=round(span.length*1000, 6),
            wrist_mm=[replay._mm(local[k]) for k in edge],
            world_mm=[replay._mm(world[k]) for k in edge],
            phone_mm=[replay._mm(p) for p in phone],
            case_gaps_mm=[round(hand._case_gap(p)*1000, 5) for p in phone],
            direction_wrist=[round(x, 6) for x in span.normalized()],
            adjacent_edges=[(a, b, round(sample.ring[a, b], 5)) for a, b in neighbours],
            adjacent_faces=[(f, round(sample.area[f], 5)) for f in rest.adjacent[edge]]))
    return dict(edge=edge, dominant=[rest.labels[k] for k in edge],
                rest_mm=[replay._mm(rest.local[k]) for k in edge],
                rest_length_mm=round(1000*rest.lengths[edge], 6),
                rest_faces_mm2=[(f, round(rest.areas[f]*1e6, 6)) for f in rest.adjacent[edge]],
                samples=details)


def _reach(samples, rest):
    """Can changing only this scalar bring every long edge under 1.8 times rest?"""
    zero, half, full = (next(s.tissue.local for s in samples if s.row["cup"] == w)
                        for w in (0., .5, 1.))
    residual = max((half[i]-zero[i].lerp(full[i], .5)).length for i in zero)
    result = dict(midpoint_error_mm=round(1000*residual, 7))
    if residual > .000001:
        return result
    # Interpolate vectors, not their lengths. For fixed bones, the armature
    # and final subdivision should preserve linear displacements of the key.
    low, high, impossible = 0., 1., 0
    for (i, j), length in rest.lengths.items():
        start = zero[j]-zero[i]
        delta = (full[j]-full[i])-start
        centre = -start.dot(delta)/delta.length_squared if delta.length_squared else 0.
        nearest = start+delta*min(1., max(0., centre))
        if nearest.length > 1.8*length:
            impossible += 1
        elif delta.length_squared:
            slack = (1.8*length)**2-(start+delta*centre).length_squared
            radius = (max(0., slack)/delta.length_squared)**.5
            low, high = max(low, centre-radius), min(high, centre+radius)
    result.update(always_over=impossible, upper_limit_interval=None)
    if not impossible and low <= high:
        result["upper_limit_interval"] = [round(low, 6), round(high, 6)]
    return result


def _controls(rigs):
    """Freeze both wrists, all bones, and all pressure keys for this comparison."""
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    result = []
    for rig in rigs:
        arm = rig.arm.evaluated_get(graph)
        matrices = [arm.matrix_world, rig.body.matrix_world, *(b.matrix for b in arm.pose.bones)]
        result.extend(x for matrix in matrices for row in matrix for x in row)
        result.extend(k.value for k in rig.body.data.shape_keys.key_blocks if k.name != CUP)
    return tuple(result)


def _verify(sample, row, side):
    """The unaltered key must reproduce W03 before interpreting any other setting."""
    build = row["build"]
    low, high = row["reopened"][side]["web_ratios"][WEB]
    if abs(low-min(sample.stretch.values())) > .002 or abs(high-max(sample.stretch.values())) > .002:
        raise ValueError("W03 web extrema changed")
    if any(sample.row["crossings"][k] != build["crossings"][k] for k in replay.COUNTS):
        raise ValueError("W03 crossings changed")
    for name, result in sample.row["contacts"].items():
        old = build[name]
        if result["pads"].keys() != old["pads"].keys():
            raise ValueError("W03 pad set changed")
        for pad, values in result["pads"].items():
            if any(abs(x-old["pads"][pad][k]) > .01 for k, x in values.items()):
                raise ValueError("W03 pad contact changed")
        for k, value in result.items():
            if k.endswith("_mm") and value != old[k]:
                if None in (value, old[k]) or abs(value-old[k]) > .01:
                    raise ValueError("W03 clearance changed")


def _compare(scene, state, row, report):
    side = report["side"]
    rigs = [_rig(scene, name, side) for name in ("Left", "Right")]
    subject = next(r for r in rigs if r.side == side)
    original = subject.body.data.shape_keys.key_blocks[CUP].value if subject.left else None
    if report["window"] == "tap" and original != 1.:
        raise ValueError("Missing full support")
    fixed = _controls(rigs)
    rest = _neutral(subject)
    report.update(original_cup=original, edge_count=len(rest.lengths), face_count=len(rest.areas),
                  rest_area_mm2=round(sum(rest.areas.values())*1e6, 5))
    samples, witness = [], set()
    # Begin with the unchanged native control. Never pose the hand again.
    weights = (1., 0., .5) if report["window"] == "tap" else (original,)
    for weight in weights:
        sample = _measure(rigs, subject, state, rest, weight)
        if scene.frame_current != report["frame"] or _controls(rigs) != fixed:
            raise ValueError("The grip moved during the comparison")
        if not samples:
            _verify(sample, row, side)
        samples.append(sample)
        ranked = sorted(sample.stretch, key=sample.stretch.get)
        witness.update(ranked[:2]+ranked[-3:])
    inverse = _phone(state)
    report["samples"] = [s.row for s in samples]
    report["witnesses"] = [_witness(edge, rest, samples, inverse) for edge in sorted(witness)]
    if len(samples) == 3:
        report["reach"] = _reach(samples, rest)


def run():
    # The motion driver owns the Windows version, autoexec and private path guards.
    library, mapping, dest, window = replay._arguments()
    start = perf_counter()
    report = dict(window=window, status="failed", tool_sha256=replay._digest(Path(__file__)),
                  blender=bpy.app.version_string, clock_sha256=replay.CLOCK)
    phase = "receipt"
    try:
        ctx, state, rows = _open(library, mapping, window, report)
        if window in ("setdown", "lift"):
            phase = "motion"
            _transition(ctx, rows, report)
        phase = "tissue"
        _compare(ctx.scene, state, rows[ctx.frame], report)
        phase = "evidence"
        src = library.parent/"Tests"/RECEIPTS[window][0]
        if (replay._digest(mapping) != replay.CLOCK or
                any(replay._digest(src/name) != digest for name, digest in report["input_sha256"].items())):
            raise ValueError("Original study changed")
        flagged = any(s["review"] for s in report["samples"])
        flagged |= any(s["skin_gap_mm"] < -.15 or max(s["middle_steps_deg"].values(), default=0.) > 25
                       for s in report.get("motion", []))
        report["status"] = "review" if flagged else "measured"
        json.dumps(report, allow_nan=False)
    except Exception as exc:
        tb = exc.__traceback__
        while tb.tb_next:
            tb = tb.tb_next
        code = tb.tb_frame.f_code
        report = dict(window=window, status="failed", phase=phase, type=type(exc).__name__,
                      source=Path(code.co_filename).name, function=code.co_name, line=tb.tb_lineno)
    report["seconds"] = round(perf_counter()-start, 3)
    with (dest/"summary.json").open("x", encoding="utf-8") as output:
        json.dump(report, output, allow_nan=False, indent=2)
    if report["status"] == "failed":
        raise RuntimeError("Read the private web summary")
    for sample in report["samples"]:
        print("Web", report["frame"], report["side"], sample["cup"], sample["edge_ratios"],
              "over", sample["over_1_8"], "under", sample["under_0_5"], flush=True)


if __name__ == "__main__":
    run()
