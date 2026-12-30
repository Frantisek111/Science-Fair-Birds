"""Reopen one short, isolated hand performance on the private Windows workstation."""
import argparse
from hashlib import sha256
import json
from math import atan2, degrees
import os
from pathlib import Path
import sys
from time import perf_counter
from types import SimpleNamespace

import bpy
from mathutils import Quaternion, Vector

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent))
import edit
from v11 import collision, hand, human_pose, interaction, skin
from v11.contract import Study


CLOCK = "069eaec998af055800aa009fdccdf756a9bd85e87686df45e08ac009b47fa3d3"
# Inclusive first, inspection picture, inclusive last. Adjacent spans overlap
# so the step into the next span survives separate Blender invocations.
WINDOWS = {
    "tap": (1211, 1214, 1216), "enter": (1381, 1382, 1384),
    "relax": (1395, 1396, 1397), "cut": (1255, 1256, 1257),
    "approach": (1105, 1120, 1137),
    "pickup": (1137, 1142, 1150), "lift": (1150, 1158, 1170),
    "hold": (1170, 1184, 1188), "reach": (1188, 1206, 1211),
    "withdraw": (1216, 1231, 1243), "park": (1243, 1250, 1255),
    "setdown": (1255, 1270, 1281), "release": (1281, 1285, 1298),
    "type": (1298, 1304, 1314), "date": (1314, 1316, 1319),
    "across": (1319, 1329, 1337), "species": (1337, 1339, 1342),
    "return": (1342, 1354, 1363), "aim": (1363, 1374, 1381),
    "ease": (1384, 1388, 1395), "repeat": (1759, 1761, 1764),
}
COUNTS = ("left_self", "right_self", "between")


def _arguments():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--home", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--only", choices=WINDOWS, required=True)
    if "--" not in sys.argv:
        parser.error("Pass options after Blender's -- separator")
    sep = sys.argv.index("--")
    args = parser.parse_args(sys.argv[sep+1:])
    flags = set(sys.argv[:sep])
    if (os.name != "nt" or not bpy.app.background or bpy.data.filepath
            or bpy.app.version[:3] != (5, 1, 2)
            or not {"--factory-startup", "--disable-autoexec"} <= flags
            or flags & {"-y", "--enable-autoexec"}):
        parser.error("Use a fresh Windows Blender 5.1.2 background process with scripts disabled")
    if not args.home.is_absolute() or args.home.drive.startswith("\\"):
        parser.error("Choose an absolute local Windows film root")
    home = args.home.resolve(strict=True)
    root = home/"Film"/"V11"
    library = root/"Library"
    mapping = home/"Private"/"MapV2"/"edit.json"
    if (home.drive.startswith("\\") or root.is_relative_to(HERE.parent.parent)
            or not library.is_dir() or library.resolve() != library
            or not mapping.is_file() or mapping.resolve() != mapping):
        parser.error("Use the local private film root outside the checkout")
    out = args.out
    if (out.drive or out.root or len(out.parts) != 2 or out.parts[0] != "Tests"
            or out.name.endswith((" ", ".")) or ":" in out.name or out.is_reserved()):
        parser.error("Choose --out Tests/<new folder>")
    dest = root/out
    if dest.resolve() != dest or os.path.lexists(dest):
        parser.error("The private Tests folder must be fresh")
    dest.mkdir(parents=True, exist_ok=False)
    return library, mapping, dest, args.only


def _digest(path):
    digest = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024*1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _inventory(rest):
    # Store only detached data across open_mainfile. Never retain mesh references.
    rig = rest.rig
    return dict(side=rig.side, left=rig.left, root=rig.root.name, arm=rig.arm.name,
                body=rig.body.name, sleeve=rig.sleeve.name, nails=[n.name for n in rig.nails],
                pads={k: (v.group, v.key.name) for k, v in rig.pads.items()},
                parts=rest.parts, labels=rest.labels, web=rest.web)


def _restore(scene, names, group):
    objects = scene.objects
    body = objects[names["body"]]
    pads = {}
    for digit, (index, key) in names["pads"].items():
        if body.vertex_groups[digit+" 3"].index != index:
            raise ValueError("Distal weights changed")
        pads[digit] = SimpleNamespace(group=index, key=body.data.shape_keys.key_blocks[key])
    nodes = body.data.materials[0].node_tree.nodes
    if sum(n.type == "GROUP" and n.node_tree == group for n in nodes) != 3:
        raise ValueError("Missing skin projections")
    rig = SimpleNamespace(left=names["left"], side=names["side"], body=body, pads=pads,
                          root=objects[names["root"]], arm=objects[names["arm"]],
                          sleeve=objects[names["sleeve"]], nails=[objects[n] for n in names["nails"]])
    return SimpleNamespace(rig=rig, parts=names["parts"], web=names["web"], labels=names["labels"])


def _expected(rig, state):
    wrist, root, rotations, pressure = (human_pose._left if rig.left else human_pose._right)(rig, state)
    turns = {f"{digit} {i}": tuple(q) for digit, chain in rotations.items()
             for i, q in enumerate(chain, 1)}
    shapes = {k.name: v for k, v in human_pose._web_keys(rig, state)} if rig.left else {}
    return tuple(wrist), tuple(root), turns, pressure, shapes


def _angle(a, b):
    # atan2 is stable for tiny differences and q and -q represent the same pose.
    q = a.rotation_difference(b)
    return degrees(2*atan2(Vector((q.x, q.y, q.z)).length, abs(q.w)))


def _mm(point):
    return [round(1000*x, 5) for x in point]


def _motion(rig, graph, expected, previous, review, errors):
    target, root, turns, pressure, shapes = expected
    world = rig.root.evaluated_get(graph).matrix_world.copy()
    bones = rig.arm.evaluated_get(graph).pose.bones
    wrist = world.translation
    actual = {"Wrist": world.to_quaternion()}
    actual.update({b.name: b.rotation_quaternion.copy() for b in bones})
    angular = {"Wrist": _angle(actual["Wrist"], Quaternion(root))}
    for name, turn in turns.items():
        bone = bones[name]
        q = bone.matrix.to_quaternion() @ bone.bone.matrix_local.to_quaternion().inverted()
        angular[name] = _angle(q, Quaternion(turn))
    values = {k: v.key.value for k, v in rig.pads.items()}
    compression = max(abs(values[name]-v) for name, v in pressure.items())
    web = {name: rig.body.data.shape_keys.key_blocks[name].value for name in shapes}
    web_error = max((abs(web[name]-v) for name, v in shapes.items()), default=0.)
    drift = (wrist - Vector(target)).length*1000
    if drift > .003 or max(angular.values()) > .02 or compression > .0001 or web_error > .0001:
        errors.append(rig.side+" controls")
    last, angles = previous.get(rig.side, (wrist, actual))
    step = (wrist-last).length*1000
    jump, joint = max((_angle(q, angles[name]), name) for name, q in actual.items())
    if step > 15 or jump > 25:
        review.append(rig.side+" step")
    previous[rig.side] = wrist.copy(), actual
    return dict(wrist_mm=_mm(wrist), compression=values, web_keys=web, web_error=web_error,
                step_mm=round(step, 4),
                step_deg=round(jump, 4), joint=joint, wrist_error_mm=round(drift, 6),
                angle_error_deg=round(max(angular.values()), 6), compression_error=compression)


class _Probe(collision.Surface):
    """Keep the contact vertices from the same evaluated mesh used for crossings."""
    def add(self, obj, mesh, points):
        super().add(obj, mesh, points)
        if obj == self.rig.body:
            self.patches = {name: [] for name in self.rig.pads}
            groups = {v.group: name for name, v in self.rig.pads.items()}
            for v, point in zip(mesh.vertices, points):
                for g in v.groups:
                    if g.weight > .98 and g.group in groups:
                        self.patches[groups[g.group]].append(point)

    def patch(self, state, name):
        if self.rig.left:
            axis = Vector(state.phone.vector((1, 0, 0)))
            normal = {"Thumb": axis, "Index": -axis, "Middle": -Vector(state.glass.normal)}[name]
            target = Vector(getattr(state.left, name.lower()))
            points = self.patches[name]
        else:
            normal = Vector(state.right.normal)
            target = Vector(state.right.pad)
            points = self.patches["Index"]
        # Report the centroid of the lowest 0.32 mm band on its support plane.
        heights = [(p-target).dot(normal) for p in points]
        floor = min(heights)
        band = [p for p, h in zip(points, heights) if h < floor + .00032]
        delta = sum(band, Vector())/len(band) - target
        tangent = delta - normal*delta.dot(normal)
        return dict(xyz_mm=_mm(target+tangent+normal*floor), target_mm=_mm(target),
                    error_mm=round(floor*1000, 5), lateral_mm=round(tangent.length*1000, 5))

    def webs(self, review):
        ranges = {}
        for i, j, length, name in self.web:
            stretch = (self.points[i] - self.points[j]).length/length
            low, high = ranges.get(name, (stretch, stretch))
            ranges[name] = min(stretch, low), max(stretch, high)
        if len(ranges) != 4:
            review.append(self.rig.side+" incomplete webs")
        for name, (low, high) in ranges.items():
            if low < .5:
                review.append(self.rig.side+" compressed "+name)
        return {k: [round(low, 4), round(high, 4)] for k, (low, high) in ranges.items()}

    def free_digit(self, state):
        if not state.key:
            return None
        key = interaction.KEYS[state.key]
        top = state.key_top(state.key)[2]
        # The right index pad may touch this cap. Its nail may not.
        low = min(((p.z-top, i) for i, p in enumerate(self.points)
                   if (self.rig.left or self.labels[i] != "Index 3")
                   and abs(p.x-key.x) <= key.width/2 and abs(p.y-key.y) <= key.height/2),
                  default=None)
        if low:
            gap, i = low
            return dict(gap_mm=round(gap*1000, 4), part=self.labels[i], xyz_mm=_mm(self.points[i]))
        return None


def _inspect(frame, rests, state, saved, cut, review, errors):
    pair = [_Probe(rest.rig, rest) for rest in rests]
    measured = {}
    for surface in pair:
        rig = surface.rig
        side = rig.side
        values = hand._clearance(rig, state, surface)
        poses = {name: surface.patch(state, name) for name in values["pads"]}
        free = surface.free_digit(state)
        if free and free["gap_mm"] < 0:
            review.append(side+" free digit over "+state.key)
        measured[side] = dict(surfaces=values, patches=poses, free_digit=free,
                              web_ratios=surface.webs(review))
        original = saved[side]
        if original["pads"].keys() != poses.keys():
            errors.append(side+" patch set")
        for name, patch in poses.items():
            if name not in original["pads"]:
                continue
            old = original["pads"][name]
            if (abs(values["pads"][name]["gap_mm"]-old["gap_mm"]) > .01
                    or abs(patch["error_mm"]-old["error_mm"]) > .01
                    or abs(patch["lateral_mm"]-old["lateral_mm"]) > .01):
                errors.append(side+" "+name+" pad drift")
        for k, old in original.items():
            if k.endswith("_mm"):
                new = values[k]
                if (old is None) != (new is None) or (old is not None and abs(new-old) > .01):
                    errors.append(side+" "+k)
        if frame == 1255:
            cut[side] = tuple(surface.points)
        if frame == 1256:
            travel = max((a-b).length for a, b in zip(cut.pop(side), surface.points, strict=True))
            measured[side]["cut_step_mm"] = round(1000*travel, 6)
            if travel > .000003:
                review.append(side+" cut discontinuity")
    cross = measured["crossings"] = collision.inspect(*pair)
    before = saved["crossings"]
    groups = [(e["parts"], e["pairs"]) for e in cross["examples"]]
    original_groups = [(e["parts"], e["pairs"]) for e in before["examples"]]
    if any(cross[k] != before[k] for k in COUNTS) or groups != original_groups:
        errors.append("crossings changed")
    for side, (name, ratio) in cross["max_web_ratio"].items():
        old = before["max_web_ratio"][side]
        if name != old[0] or abs(ratio-old[1]) > .002:
            errors.append(side+" web changed")
    return measured


def _targets(frame, state, saved, review):
    height = state.phone.point((0., -interaction.HALF_H, -interaction.HALF_D))[2] - interaction.DESK_Z
    pads = saved["Left"]["pads"]
    if height > .00015:
        for name in ("Thumb", "Index", "Middle"):
            if name == "Middle" and height < .103:
                continue
            if name not in pads or abs(pads[name]["gap_mm"]) > .20 or pads[name]["lateral_mm"] > .70:
                review.append("lost support "+name)
    hits = {1214: "Glass", 1316: "N", 1339: "T", 1382: "Enter", 1761: "Enter"}
    if frame in hits or state.right.pressure == 1.:
        label = hits.get(frame, state.key or "Glass")
        if frame in hits and (state.right.pressure != 1. or (label != "Glass" and state.press != 1.)):
            review.append("missed stroke "+label)
        patch = saved["Right"]["pads"].get(label)
        if not patch or abs(patch["gap_mm"]) > .20 or patch["lateral_mm"] > .70:
            review.append("lost seat "+label)
    for side in ("Left", "Right"):
        for field in ("nail_case_mm", "deck_mm", "other_key_mm"):
            value = saved[side][field]
            if value is not None and value < 0 and side+" "+field not in review:
                review.append(side+" "+field)
        web, ratio = saved["crossings"]["max_web_ratio"][side]
        if not web or ratio > 1.8:
            review.append(side+" web "+web)
    return dict(phone_mm=_mm(state.phone.location), rotation_rad=state.phone.rotation,
                low_edge_mm=round(height*1000, 4), pinch=state.left.pinch,
                support=state.left.support, left_approach=state.left.approach,
                approach=state.right.approach,
                pressure=state.right.pressure, key=state.key, press=state.press)


def _samples(ctx, checks, states):
    if len(ctx.frames) <= 8:
        return set(ctx.frames)
    # Keep the W01 opening and W04 support witnesses even if the warning
    # peaks move. Sample the free fingers on both sides of each half reach.
    frames = {ctx.first, ctx.frame, ctx.last, 1113, 1128, *range(1136, 1143),
              1255, 1256, 1264, 1265, *range(1281, 1291),
              1292, 1293, 1300, 1308}.intersection(ctx.frames)
    for f in ctx.frames[1:]:
        for name in ("pinch", "support"):
            if (getattr(states[f-1].left, name) == 1.) != (getattr(states[f].left, name) == 1.):
                frames.update((f-1, f))
    frames.add(max(ctx.frames, key=lambda f: sum(checks[f]["crossings"][k] for k in COUNTS)))
    frames.add(max(ctx.frames, key=lambda f: len(checks[f]["review"])))
    frames.add(max(ctx.frames, key=lambda f: checks[f]["Left"]["first_web"]["edge_max"]))
    frames.add(min(ctx.frames, key=lambda f: checks[f]["Left"]["first_web"]["edge_min"]))
    return frames


def _build(library, timeline, window):
    if "FINISHED" not in bpy.ops.wm.read_factory_settings(use_empty=True):
        raise RuntimeError("Empty scene required")
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.
    scene.render.fps, scene.render.fps_base = timeline["fps"], 1.
    first, frame, last = WINDOWS[window]
    ctx = Study(scene, library, "phone" if frame < 1256 else "desk", frame, first, last, timeline)
    scene.frame_end, scene.frame_start = ctx.last, ctx.first
    scene.frame_set(ctx.frame)
    scene["MapV2"], scene["Hand window"] = CLOCK, window
    hands = hand.build(ctx)
    states = {f: interaction.sample(ctx, f) for f in ctx.frames}
    guides = {f: {r.side: _expected(r, state) for r in (hands.left, hands.right)}
              for f, state in states.items()}
    return ctx, states, guides, hands.checks, hands.baseline, [_inventory(s) for s in hands.controls]


def _reopen(ctx, project, window, checks, baseline, names):
    if "FINISHED" not in bpy.ops.wm.open_mainfile(filepath=str(project), load_ui=False, use_scripts=False):
        raise RuntimeError("Cannot reopen study")
    ctx.scene = scene = bpy.context.scene
    if (scene["MapV2"] != CLOCK or scene["Hand window"] != window
            or (scene.frame_start, scene.frame_end) != (ctx.first, ctx.last)
            or scene.camera or sum(o.type == "ARMATURE" for o in scene.objects) != 2
            or set(checks) != set(ctx.frames)
            or json.loads(scene["Hand neutral crossings"]) != baseline
            or json.loads(scene["Hand surface measurements"]) != {str(f): r for f, r in checks.items()}):
        raise ValueError("Unexpected saved hand study")
    group = bpy.data.node_groups["Skin | Local contrast in metres"]
    textures = [n.image for n in group.nodes if n.type == "TEX_IMAGE"]
    path = ctx.asset(skin.MACRO)
    if (len(textures) != 5 or any(img != textures[0] for img in textures)
            or textures[0].packed_file or textures[0].colorspace_settings.name != "sRGB"
            or Path(bpy.path.abspath(textures[0].filepath)).resolve() != path
            or tuple(textures[0].size) != (3693, 2462) or _digest(path) != skin.MACRO_SHA):
        raise ValueError("Check linked skin photograph")
    return [_restore(scene, n, group) for n in names]


def _trace(ctx, states, guides, checks, rests, trace, report):
    selected = _samples(ctx, checks, states)
    report["surface_frames"] = sorted(selected)
    previous, cut = {}, {}
    with trace.open("x", encoding="utf-8") as output:
        for f in ctx.frames:
            report["frame"] = f
            ctx.scene.frame_set(f)
            graph = bpy.context.evaluated_depsgraph_get()
            state, saved = states[f], checks[f]
            review, errors = list(saved["review"]), []
            targets = _targets(f, state, saved, review)
            motion = {r.rig.side: _motion(r.rig, graph, guides[f][r.rig.side], previous,
                                          review, errors) for r in rests}
            row = dict(frame=f, targets=targets, build=saved, motion=motion, review=review, errors=errors)
            if f in selected:
                row["reopened"] = _inspect(f, rests, state, saved, cut, review, errors)
            if f == 1256:
                if states[f-1] != state or any(m["step_deg"] > .02 or m["step_mm"] > .003
                                               for m in motion.values()):
                    review.append("cut controls")
                report["cut_step_mm"] = {k: row["reopened"][k]["cut_step_mm"] for k in motion}
            if review:
                report["review"][f] = review
            if errors:
                report["errors"][f] = errors
            print(json.dumps(row, allow_nan=False), file=output, flush=True)
            report["frames"].append(f)
    del report["frame"]


def run():
    library, mapping, dest, window = _arguments()
    project, trace = dest/"hands.blend", dest/"measurements.jsonl"
    start = perf_counter()
    report = dict(blender=bpy.app.version_string, window=window, status="failed",
                  frames=[], review={}, errors={})
    phase = "edit"
    try:
        report["clock_sha256"] = _digest(mapping)
        if report["clock_sha256"] != CLOCK:
            raise ValueError("Check MapV2")
        timeline = edit.read(mapping)
        report["code_sha256"] = {path.name: _digest(path) for path in
                                 [HERE.parent/"edit.py", *sorted(HERE.glob("*.py"))]}
        phase = "build"
        ctx, states, guides, checks, baseline, names = _build(library, timeline, window)
        report["neutral"] = baseline
        phase = "save"
        if "FINISHED" not in bpy.ops.wm.save_as_mainfile(filepath=str(project), compress=True):
            raise RuntimeError("Cannot save study")
        phase = "reload"
        rests = _reopen(ctx, project, window, checks, baseline, names)
        report["skin_sha256"] = skin.MACRO_SHA
        phase = "replay"
        _trace(ctx, states, guides, checks, rests, trace, report)
        phase = "evidence"
        report["files_sha256"] = {p.name: _digest(p) for p in (project, trace)}
        if _digest(mapping) != CLOCK or report["frames"] != list(ctx.frames):
            raise ValueError("Changed edit or incomplete measurements")
        if not report["errors"]:
            report["status"] = "review" if report["review"] else "measured"
    except Exception as exc:
        # Exception messages and absolute paths can identify a private workstation.
        tb = exc.__traceback__
        while tb.tb_next:
            tb = tb.tb_next
        code = tb.tb_frame.f_code
        report["failure"] = dict(phase=phase, type=type(exc).__name__, source=Path(code.co_filename).name,
                                 function=code.co_name, line=tb.tb_lineno)
    report["seconds"] = round(perf_counter()-start, 3)
    with (dest/"summary.json").open("x", encoding="utf-8") as output:
        json.dump(report, output, allow_nan=False, indent=2)
    print("Hand study", window, report["status"], "review", sorted(report["review"]), flush=True)
    if report["status"] == "failed":
        raise RuntimeError("Hand study failed. Read the private summary.json")


if __name__ == "__main__":
    run()
