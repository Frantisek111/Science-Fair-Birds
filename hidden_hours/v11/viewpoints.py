"""Print isolated bird views or measure the registered W07 cameras without rendering."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from time import perf_counter

import bpy
from mathutils import Vector as V

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import edit
import render
from v11 import cinema, develop, stage
from v11.check_bird import CLOCK
from v11.contract import Study

# Diagnostic stills only. Leave the existing cameras and absolute clock intact.
POSES = {
    393: ("portrait", "Blink"), 411: ("portrait", "Head"),
    574: ("flight", "Flight"), 701: ("flight", "Fold"),
    719: ("flight", "Rest"), 1068: ("capture", "Sensor"),
}
FLIGHT = {574: ("Under", 100, 19), 701: ("Side701", 90, 16), 719: ("Side719", 90, 16)}
EYES = {"Open": 411, "Eye392": 392, "Eye393": 393, "Eye394": 394}
# BIRD-W07.md, Windows receipt. SHA-256 prefixes of views.json, Views.blend,
# the original flight.blend and the selected print, in that order.
W07 = {
    574: ("e1ce0b9e6c82", "380d09e7c310", "170b51ad21fa", "8b5a2cf84fbc"),
    701: ("4036424ad016", "9e4cce7edc59", "4c20d846a272", "e5d956c5b6e6"),
    719: ("f15fad660a3e", "616fa9c3b378", "85a198ba5270", "a2d69a76ed6c"),
}


def _set(ctx):
    f, scene = ctx.frame, ctx.scene
    original = scene.camera
    head = scene.objects["Near | Eye"].matrix_world.translation.copy()
    body = scene.objects["Thorax | Flight"].matrix_world.translation.copy()
    views = {POSES[f][1]: (original.name, f)}

    def add(name, eye, aim, focus, mm, stop, sharp=True, frames=None):
        data = cinema.fixed(eye, aim, focus, mm, stop)
        obj = cinema.camera(ctx, data, sharp)
        obj.name = "Inspection | "+name
        for picture in frames or (f,):
            label = name+str(picture) if frames else name
            views[label] = (obj.name, picture)

    if f == 393:
        # Keep the camera still while the lid crosses the iris. Adjacent
        # handles are native poses, with the original focus marker intact.
        add("Eye", head+V((.018, -.087, .004)), head, head, 165, 16,
            frames=(392, 393, 394))
    if f == 411:
        aim, focus = (-1.546, .12, .112), (-1.52, .105, .124)
        # Match the W05 105 mm pair in full, including its optical focus.
        add("Profile", (-1.546, -.602, .142), aim, focus, 105, 16, False)
        add("Front", (-1.35, -.575, .149), aim, focus, 105, 16, False)
        add("Open", head+V((.018, -.087, .004)), head, head, 165, 16)
    if f in (411, 719):
        centre = body+V((-.029, 0., -.005))
        add("Back"+str(f), centre+V((-.012, -.196, .467)), centre, centre, 105, 16)
    if f == 574:
        add("Under", (-.244, -.295, .113), (-.373, -.005, .179),
            (-.373, -.005, .172), 100, 19)
    if f in (701, 719):
        centre = body+V((-.019, 0., -.005))
        add("Side"+str(f), centre+V((.060, -.522, .117)), centre, head, 90, 16)
    if f == 1068:
        # Same line of sight. Preserve the angle and magnification on the
        # centre plane so width changes reveal perspective and foreshortening.
        centre = V((-.008, 0., .035))
        delta = original.matrix_world.translation-centre
        add("Axis", centre+delta*(105./13.), centre, head, 105, 16)
    scene.camera = original
    scene.frame_set(f)
    return views


def _isolated(scene):
    """The neutral character has only native meshes and procedural surfaces."""
    return (not bpy.data.libraries and not bpy.data.sounds
            and not any(obj.type == 'FONT' for obj in scene.objects)
            and not any(im.source == 'FILE' and im.users for im in bpy.data.images))


def _optics(scene, views, study):
    result = {}
    for label, (name, f) in views.items():
        scene.camera = scene.objects[name]
        if stage.validate(scene, f) != study["maps"]:
            raise ValueError(f"Check linked inputs at {label}")
        obj = scene.camera
        lens, focus = obj.data, obj.data.dof
        result[label] = dict(frame=f, camera=obj.name, origin=list(obj.location),
                             rotation=list(obj.rotation_quaternion), lens_mm=lens.lens,
                             aperture=focus.aperture_fstop, focus_m=focus.focus_distance,
                             sharp=not focus.use_dof)
    return result


def _grid(xs, ys):
    return [(x, y) for y in ys for x in xs]


def _mm(point):
    return [round(v*1000., 4) for v in point]


def _mantle_face(obj, index, graph):
    """Approximate the face pigment only on native, topology-preserving fibres."""
    data = obj.data if obj.type == "MESH" else None
    if data is None or index < 0 or index >= len(data.polygons):
        return None
    layer = data.attributes.get("Fibre tint")
    if (not layer or layer.domain != "POINT" or layer.data_type != "FLOAT_COLOR"
            or any(m.show_viewport and m.type not in ("HOOK", "ARMATURE") for m in obj.modifiers)):
        return None
    poly = data.polygons[index]
    loaded = obj.evaluated_get(graph).data
    if (len(data.polygons) != len(loaded.polygons)
            or tuple(loaded.polygons[index].vertices) != tuple(poly.vertices)):
        return None
    points = [layer.data[i].color for i in poly.vertices]
    # This is the linear tint attribute on the corners. The actual print
    # also contains anisotropy, transmission, shadows and the AgX transform.
    return [round(sum(rgb[channel] for rgb in points)/len(points), 6) for channel in range(3)]


def _transects(scene, label):
    """Which evaluated feathers face the camera at these positions on the print?"""
    paths = {
        "Head": [(x, y) for y in (675, 700, 725, 740)
                 for x in (860, 894, 914, 923, 927, 931, 935, 941, 949, 964)],
        "Mantle": _grid((760, 820, 850, 870, 887, 899, 907, 916, 928, 939),
                        range(396, 572, 2)),
        "Sensor": [(x, y) for y in (450, 480, 497, 505, 514, 520, 525, 530)
                   for x in (933, 943, 960, 977, 987)],
        "Axis": [(x, y) for y in (450, 480, 497, 505, 514, 520, 525, 530, 540, 550)
                 for x in (935, 946, 960, 974, 985)],
        # Pinch, upright edge, then the two slivers across the dark fan.
        "Under": _grid((745, 760, 775, 788, 795, 800, 805, 812, 818, 822, 828, 835, 845, 855, 865),
                       (118, 140, 160, 176, 185, 192, 195, 198, 202, 206, 211, 220, 240, 264))
                 + _grid((795, 807, 815, 821, 828, 833, 839, 845, 852, 860, 870), (20, 56, 86, 107))
                 + _grid((526, 535, 540, 545, 550, 555, 562, 570, 580, 590),
                         (115, 131, 136, 142, 147, 153, 159, 177, 183, 187, 190, 194, 200, 215)),
        "Side701": _grid((868, 895, 914, 931, 946, 958, 964, 970, 976, 982, 990, 1004),
                         (337, 350, 358, 364, 368, 372, 378, 384, 390, 395, 400, 407, 419, 435)),
        # Include background immediately beside the point and under the tips.
        "Side719": _grid((474, 480, 484, 490, 503, 517, 536, 550, 564, 575),
                         (346, 354, 361, 366, 369, 370, 371, 372, 374, 378, 383, 388))
                   + _grid((557, 569, 580, 600, 620, 640, 660, 680, 695, 705, 718, 730, 745),
                           (382, 388, 394, 399, 402, 405, 409, 413, 418, 424)),
    }
    if label in EYES:
        paths[label] = _grid((740, 790, 835, 850, 875, 900, 920, 960, 1005, 1020,
                              1050, 1080, 1100, 1150), range(130, 611, 4))
    elif label == "FarBar":
        # A second set on the opposite wing. Retain the registered Under
        # grid in full for both the current clearance study and its control.
        paths[label] = _grid((910, 916, 922, 928, 934, 940, 946, 952, 958, 964,
                              970, 974, 978, 980, 982, 986, 990, 996, 1002, 1008),
                             range(290, 431, 2))
    if label not in paths:
        return []
    rend = scene.render
    w, h = rend.resolution_x, rend.resolution_y
    graph = bpy.context.evaluated_depsgraph_get()
    cam = scene.camera.evaluated_get(graph)
    lens_name = "Under" if label == "FarBar" else label
    flight = lens_name in {spec[0] for spec in FLIGHT.values()}
    gate = (1600, 670) if flight else (1920, 804)
    if ((w, h) != gate or rend.resolution_percentage != 100
            or rend.use_border or cam.data.type != "PERSP"):
        raise ValueError(f"{label} needs the full {gate} perspective gate")
    if flight or label in EYES:
        lens = cam.data
        if flight:
            expected = FLIGHT.get(scene.frame_current)
        else:
            lens_name = "Open" if label == "Open" else "Eye"
            expected = (lens_name, 165, 16) if scene.frame_current == EYES[label] else None
        if (expected != (lens_name, lens.lens, lens.dof.aperture_fstop)
                or scene.frame_subframe or cam.name != "Inspection | "+lens_name or cam.parent
                or lens.dof.use_dof or lens.sensor_fit != "HORIZONTAL" or lens.sensor_width != 36.
                or lens.shift_x or lens.shift_y or abs(lens.clip_start-.00045) > 1.e-9
                or lens.clip_end != 180. or (rend.pixel_aspect_x, rend.pixel_aspect_y) != (1., 1.)):
            raise ValueError(f"Check the sharp 36 mm inspection gate at {label}")
    projection = cam.calc_matrix_camera(graph, x=w, y=h, scale_x=rend.pixel_aspect_x,
                                        scale_y=rend.pixel_aspect_y)
    inverse = projection.inverted()
    body = scene.objects["Thorax | Flight"].evaluated_get(graph).matrix_world.inverted()
    camera = cam.matrix_world.normalized()
    world_to_clip = projection @ camera.inverted()
    near, far = cam.data.clip_start, cam.data.clip_end
    rows = []
    for x, y in paths[label]:
        # A perspective ray through the centre of one pixel, before defocus.
        point = inverse @ V(((x+.5)*2./w-1., 1.-(y+.5)*2./h, 0., 1.))
        line = point.to_3d()/(-point.z)
        start = camera @ (line*near)
        direction = camera.to_3x3() @ line
        hit, p, normal, polygon, obj, matrix = scene.ray_cast(
            graph, start, direction.normalized(), distance=(far-near)*line.length)
        row = dict(pixel=[x, y], object=None)
        if hit:
            clip = world_to_clip @ V((*p, 1.))
            if clip.w <= 0.:
                raise ValueError(f"Ray behind the gate at {label} {x} {y}")
            px = .5*w*(1.+clip.x/clip.w)-.5
            py = .5*h*(1.-clip.y/clip.w)-.5
            error = max(abs(px-x), abs(py-y))
            if not error < .1:
                raise ValueError(f"Check ray projection at {label} {x} {y}")
            row.update(object=obj.name, polygon=polygon, error_px=round(error, 5),
                       body_mm=_mm(body @ p))
            if label in EYES or label in ("Mantle", "FarBar"):
                row.update(distance_mm=round((p-camera.translation).length*1000., 5),
                           incidence=round(abs(normal.normalized().dot(direction.normalized())), 5))
            if label == "Mantle":
                row["face_rgb"] = _mantle_face(obj, polygon, graph)
            if flight or label in EYES:
                if obj.type != "MESH" or obj.hide_render or not obj.visible_camera or polygon < 0:
                    raise ValueError(f"Ambiguous first surface at {label} {x} {y}")
            if flight:
                # Shafts have their own rotation. Skin and marginal tufts
                # belong to a segment. A weighted rump mesh spans the tail root.
                local = obj if "Vane length mm" in obj else obj.parent
                if obj.name.startswith("Rump | "):
                    local = scene.objects["Pygostyle | Fan"]
                space = matrix if local == obj else local.evaluated_get(graph).matrix_world
                row.update(mesh=obj.data.name, local_frame=local.name,
                           local_mm=_mm(space.inverted() @ p))
        rows.append(row)
    if not any(row["object"] for row in rows):
        raise ValueError(f"All reference rays missed the bird at {label}")
    return rows


def _trace(scene, label, view):
    view["surfaces"] = _transects(scene, label)
    if label == "Head":
        view["mantle"] = _transects(scene, "Mantle")
    if view["frame"] in FLIGHT:
        graph = bpy.context.evaluated_depsgraph_get()
        thorax = scene.objects["Thorax | Flight"]
        body = thorax.evaluated_get(graph).matrix_world.inverted()
        view["sensor_width_mm"] = scene.camera.data.sensor_width
        tail = scene.objects["Pygostyle | Fan"]
        joints = {tail.name: _mm(body @ tail.evaluated_get(graph).matrix_world.translation)}
        for side in ("Near", "Far"):
            parent = thorax
            for name in ("Shoulder", "Elbow", "Wrist"):
                node = scene.objects[side+" | "+name]
                if node.parent != parent:
                    raise ValueError("Check the isolated bird's wing hierarchy")
                joints[node.name] = _mm(body @ node.evaluated_get(graph).matrix_world.translation)
                parent = node
        view["joints_body_mm"] = joints


def _check_pose(study):
    frame = study["frame"]
    if (frame not in POSES or POSES[frame][0] != study["kind"] or study["clock"] != CLOCK
            or study["component"] != "bird" or study["detail"] != "hero" or study["words"]
            or study["light"] != "neutral" or study["shutter"]
            or any(k in study for k in ("angle", "take", "camera_override"))):
        raise ValueError("Select an isolated, unlettered neutral hero pose with its original camera")


def _measure_only(home, root, src, dest):
    """Open just the registered W07 camera copy. Its source predates this probe."""
    archive = root/"Tests"/"Bird07"
    f = next((f for f in W07 if src == archive/f"Check{f}"), None)
    if f is None or dest.is_relative_to(archive):
        raise ValueError("Measure Check574, Check701 or Check719 into a new folder outside Bird07")
    label = FLIGHT[f][0]
    pose = archive/f"Pose{f}"
    receipt, project, photo = src/"views.json", src/"Views.blend", src/(label+".png")
    original, recipe = pose/"flight.blend", pose/"study.json"
    clock = home/"Private"/"MapV2"/"edit.json"
    if any(p.resolve(strict=True) != p for p in (receipt, project, photo, original, recipe, clock)):
        raise ValueError("Keep the registered projects and receipts in place")
    raw = receipt.read_bytes()
    digest = sha256(raw).hexdigest()
    if not digest.startswith(W07[f][0]):
        raise ValueError("The camera receipt does not match BIRD-W07")
    saved = json.loads(raw)
    study = json.loads(recipe.read_bytes())
    _check_pose(study)
    settings = dict(stage="still", width=1600, height=670, samples=16, depth=16, threshold=.023)
    if (study["frame"] != f or "picture" in study or study["version"] != bpy.app.version_string
            or study["maps"] or study["sharp"] is not True or study["denoise"] is not True
            or saved["build"] != pose.relative_to(root).as_posix()
            or saved["original"] != study["project"] or render.signature(clock) != CLOCK
            or saved["clock"] != CLOCK or saved["settings"] != settings or study["settings"] != settings
            or saved["exposure"] != -.36 or study["exposure"] != -.36
            or not render.complete(photo, settings)):
        raise ValueError("Expected the original neutral W07 flight pose, edit and RGB16 print")
    records = saved["views"]
    files = ((project, saved["project"]), (original, saved["original"]),
             (photo, records[label]["picture"]))
    for (path, expected), prefix in zip(files, W07[f][1:], strict=True):
        if not expected.startswith(prefix) or render.signature(path) != expected:
            raise ValueError(f"W07 signature mismatch for {path.name}")

    # Each inspection lens added one camera and one focus marker. Verify the
    # saved copy against that inventory and the original active flight lens.
    views = {POSES[f][1]: ("Camera | Flight", f), label: ("Inspection | "+label, f)}
    if f == 719:
        views["Back719"] = ("Inspection | Back719", f)
    scene = develop._scene(dict(study, objects=study["objects"]+2*(len(views)-1)), project)
    develop._check_camera(scene, study)
    rig = scene.collection.children.get("Parus major | Male")
    if (not _isolated(scene) or not rig or len(bpy.data.scenes) != 1 or len(scene.view_layers) != 1
            or scene.camera.name != "Camera | Flight" or set(records) != set(views)
            or scene.unit_settings.scale_length != 1. or scene.get("Production") != "The Hidden Hours / V11"
            or any(o.type == "MESH" and o.name not in rig.objects for o in scene.objects)):
        raise ValueError("Require the isolated W07 rig and its original lenses")
    measured = _optics(scene, views, study)
    for name, optics in measured.items():
        if any(records[name][key] != value for key, value in optics.items()):
            raise ValueError(f"W07 camera changed at {name}")
    view = measured[label]
    scene.camera = scene.objects[view["camera"]]
    scene.frame_set(f)
    _trace(scene, label, view)
    view["picture"] = records[label]["picture"]
    result = dict(mode="measure-only", w07_source="0efcdb3283f6f69d727a4f7f8f8d3d7c84e4f8cb",
                  probe=render.signature(HERE/"viewpoints.py"), receipt=digest, clock=CLOCK,
                  original=saved["original"], project=saved["project"], settings=settings,
                  views={label: view})
    dest.mkdir(parents=True, exist_ok=False)
    with (dest/"trace.json").open("x", encoding="utf-8") as file:
        json.dump(result, file, indent=2, allow_nan=False)
    print("Measured W07", label, len(view["surfaces"]), "rays", flush=True)


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("home", "input", "out"):
        parser.add_argument("--"+name, type=Path, required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--trace", action="store_true",
                      help="Trace the eye, shoulder, stripe or flight grids on current prints")
    mode.add_argument("--measure-only", action="store_true",
                      help="Read a registered Bird07 Check folder and write only trace.json")
    flags = set(sys.argv[:sys.argv.index("--")])
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    if (os.name != "nt" or bpy.app.version[:3] != (5, 1, 2) or not bpy.app.background
            or bpy.data.filepath or not {"--factory-startup", "--disable-autoexec"} <= flags
            or flags & {"-y", "--enable-autoexec"}):
        parser.error("Use a fresh Windows Blender 5.1.2 with scripts disabled")
    home = args.home.resolve(strict=True)
    root = (home/"Film"/"V11").resolve(strict=True)
    src, dest = (develop._folder(root, path) for path in (args.input, args.out))
    if (not root.is_relative_to(home) or root.is_relative_to(HERE.parent.parent)
            or not all(p.is_relative_to(root/"Tests") for p in (src, dest))
            or dest.is_relative_to(src) or os.path.lexists(dest)):
        parser.error("Choose a private V11 test and a fresh sibling directory")

    if args.measure_only:
        if (not args.home.is_absolute() or root.drive.startswith(chr(92))
                or root/args.input != src or root/args.out != dest):
            parser.error("Use a local absolute home and direct W07 test folders")
        return _measure_only(home, root, src, dest)

    study, project = develop._project(home, src)
    _check_pose(study)
    frame, kind = study["frame"], study["kind"]
    if args.trace:
        width = study["settings"]["width"]
        if not ((frame in (393, 411, 1068) and width == 1920)
                or (frame in FLIGHT and width == 1600 and study["sharp"] is True)):
            parser.error("--trace needs 1920-wide 393/411/1068 or sharp 1600-wide 574/701/719")
    scene = develop._scene(study, project)
    develop._check_camera(scene, study)
    if study["maps"] or not _isolated(scene):
        raise ValueError("Isolated bird inspection requires a self-contained rig")
    source = scene.camera.name
    ctx = Study(scene, root/"Library", kind, frame, frame-1, frame+1,
                edit.read(home/"Private"/"MapV2"/"edit.json"))
    views = _set(ctx)
    record = _optics(scene, views, study)
    scene.camera = scene.objects[source]
    scene.frame_set(frame)
    dest.mkdir(parents=True, exist_ok=False)
    copy = dest/"Views.blend"
    if ("FINISHED" not in bpy.ops.wm.save_as_mainfile(filepath=str(copy), compress=True)
            or "FINISHED" not in bpy.ops.wm.open_mainfile(filepath=str(copy), load_ui=False,
                                                          use_scripts=False)):
        raise RuntimeError("Could not save and reopen the additional cameras")
    scene = bpy.context.scene
    develop._check_camera(scene, study)
    if (_optics(scene, views, study) != record or not _isolated(scene)
            or render.signature(project) != study["project"] or scene["MapV2"] != CLOCK):
        raise ValueError("Optics, rig source or exposure changed")
    devices = render.optix()
    for label, view in record.items():
        scene.camera = scene.objects[view["camera"]]
        scene.frame_set(view["frame"])
        if args.trace and (label in EYES or label in ("Head", "Sensor", "Axis")
                           or frame in FLIGHT and label == FLIGHT[frame][0]):
            _trace(scene, label, view)
            if label == "Under":
                view["far_bar"] = _transects(scene, "FarBar")
        final = dest/(label+".png")
        pending = dest/"printing.png"
        scene.render.filepath = str(pending)
        print("Printing", label, {k: v for k, v in view.items()
                                  if k not in ("surfaces", "mantle", "far_bar")}, flush=True)
        start = perf_counter()
        if ("FINISHED" not in bpy.ops.render.render(write_still=True)
                or not render.complete(pending, study["settings"])):
            raise RuntimeError(f"Incomplete 16-bit picture at {label}")
        pending.rename(final)
        view.update(picture=render.signature(final), seconds=round(perf_counter()-start, 3))
    with (dest/"views.json").open("x", encoding="utf-8") as file:
        json.dump(dict(build=src.relative_to(root).as_posix(), original=study["project"],
                       settings=study["settings"], exposure=study["exposure"], clock=CLOCK,
                       project=render.signature(copy), devices=devices, views=record), file, indent=2)
    print("Verified", len(record), "still views of", frame, flush=True)


if __name__ == "__main__":
    run()
