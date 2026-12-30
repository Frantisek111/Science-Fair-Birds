"""Print a few alternate optical views of one isolated bird from its editable Windows study."""
import argparse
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


def _transects(scene, label):
    """Which evaluated feathers face the camera at these positions on the print?"""
    paths = {
        "Head": [(x, y) for y in (675, 700, 725, 740)
                 for x in (860, 894, 914, 923, 927, 931, 935, 941, 949, 964)],
        "Sensor": [(x, y) for y in (450, 480, 497, 505, 514, 520, 525, 530)
                   for x in (933, 943, 960, 977, 987)],
        "Axis": [(x, y) for y in (450, 480, 497, 505, 514, 520, 525, 530, 540, 550)
                 for x in (935, 946, 960, 974, 985)],
    }
    if label not in paths:
        return []
    rend = scene.render
    w, h = rend.resolution_x, rend.resolution_y
    graph = bpy.context.evaluated_depsgraph_get()
    cam = scene.camera.evaluated_get(graph)
    if ((w, h) != (1920, 804) or rend.resolution_percentage != 100
            or rend.use_border or cam.data.type != "PERSP"):
        raise ValueError("The reference transects need a full 1920 × 804 perspective gate")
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
        hit, p, _, polygon, obj, _ = scene.ray_cast(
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
                       body_mm=[round(v*1000., 4) for v in body @ p])
        rows.append(row)
    if not any(row["object"] for row in rows):
        raise ValueError(f"All reference rays missed the bird at {label}")
    return rows


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("home", "input", "out"):
        parser.add_argument("--"+name, type=Path, required=True)
    parser.add_argument("--trace", action="store_true",
                        help="Measure the shoulder at 411 or the stripe at 1068")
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

    study, project = develop._project(home, src)
    frame, kind = study["frame"], study["kind"]
    if args.trace and (frame not in (411, 1068) or study["settings"]["width"] != 1920):
        parser.error("--trace requires a 1920-wide 411 or 1068 study")
    if (frame not in POSES or POSES[frame][0] != kind or study["clock"] != CLOCK
            or study["component"] != "bird" or study["detail"] != "hero" or study["words"]
            or study["light"] != "neutral" or study["shutter"]
            or any(k in study for k in ("angle", "take", "camera_override"))):
        parser.error("Select an isolated, unlettered neutral hero pose with its original camera")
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
        if args.trace and label in ("Head", "Sensor", "Axis"):
            view["surfaces"] = _transects(scene, label)
        final = dest/(label+".png")
        pending = dest/"printing.png"
        scene.render.filepath = str(pending)
        print("Printing", label, {k: v for k, v in view.items() if k != "surfaces"}, flush=True)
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
