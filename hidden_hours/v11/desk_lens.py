"""Meter the glass and follow the observer's gesture, in the coordinates of the set."""
from math import sqrt

import bpy
from mathutils import Vector as V

from . import interaction
from .cinema import Setup, _smooth


def _track(ctx, frame):
    # Small mechanical settling of the phone must stay visible inside the
    # composition. The lens follows a weighted lift, never the shutter buzz.
    return sum((V(interaction.sample(ctx, frame+i).glass.location)*w
                for i, w in ((-6, 1), (-3, 4), (0, 6), (3, 4), (6, 1))), V())/16


def optics(ctx, frame):
    cue = interaction.cues(ctx)
    phone = _track(ctx, frame)
    if ctx.kind == "phone":
        # Look down as the display wakes. As it lifts, arc to the observer's
        # left and ease down until the fingertip recedes to the right of it.
        first = cue.notice if frame < cue.insert_start else cue.reminder
        lift = _smooth(first+22, first+89, frame) if first == cue.notice else 0.
        push = _smooth(first-14, first+142, frame)
        eye = V((-.557, -.520, .865)).lerp(V((-.456, -.912, .772)), lift)
        eye += V((.046, .023, -.022))*push
        centre = phone + V((.014-.021*lift, -.008+.007*lift, -.004*lift))
        # The target sits just inside the glass while the bright event
        # frame replaces the notification in the same part of the image.
        return Setup(eye, centre, phone, 75, 12.5)

    # Open a wider lens at the original edit. Hold the same grip into the
    # return, settle near the keys, then pull focus along the open display.
    down = _smooth(cue.desk_start-2, cue.desk_start+27, frame)
    cross = _smooth(cue.desk_start+20, cue.date+12, frame)
    dolly = _smooth(cue.desk_start+7, cue.enter+23, frame)
    saved = _smooth(cue.enter-1, cue.enter+15, frame)
    if frame >= cue.insert_start:
        saved = _smooth(cue.repeat-1, cue.repeat+12, frame)
    eye = V((-.465, -.833, .644)).lerp(V((-.238, -.981, .555)), dolly)
    centre = V((-.127, -.073, .157)).lerp(V((-.113, -.038, .033)), down)
    centre = centre.lerp(V((.078, .071, .096)), cross)
    centre += V((.003, .017, .011))*saved
    keys = V((.092, .053, .012))
    field = V(interaction.SCREEN.point((.016, -.0485, 0.)))
    focus = phone.lerp(keys, cross).lerp(field, saved)
    return Setup(eye, centre, focus, 56, 14)


def _glints(scene, glass, size):
    """Project each actual studio emitter in the front plane of the cover."""
    w, h = size
    normal = glass.matrix_world.to_3x3().col[2].normalized()
    eye = scene.camera.matrix_world.translation
    fields = {}
    for lamp in scene.objects:
        if lamp.type != 'LIGHT' or lamp.data.type != 'AREA':
            continue
        inverse = lamp.matrix_world.inverted()
        rotate = inverse.to_3x3()
        samples = []
        for j in range(13):
            for i in range(9):
                point = glass.matrix_world @ V(((i-4)*w*.116, (j-6)*h*.079, 0.))
                path = point-eye
                path -= (2.*path.dot(normal))*normal
                p = inverse@point
                ray = rotate@path
                if p.z >= 0. or ray.z <= 1.e-7:
                    continue
                q = p-ray*(p.z/ray.z)
                x, y = 2.*abs(q.x)/lamp.data.size, 2.*abs(q.y)/lamp.data.size_y
                radial = sqrt(x*x+y*y) if lamp.data.shape == 'ELLIPSE' else max(x, y)
                samples.append(radial)
        fields[lamp.name] = dict(inside=sum(d <= 1. for d in samples),
                                 samples=len(samples), nearest=round(min(samples), 4) if samples else None)
    return fields


def _label(scene, graph, layer, glass):
    """Look at the patch above each measured label through the real camera."""
    camera = scene.camera
    eye = camera.matrix_world.translation
    lens = camera.matrix_world.inverted()
    ratio = camera.data.lens/camera.data.sensor_width
    aspect = scene.render.resolution_x/scene.render.resolution_y
    obj = layer.evaluated_get(graph)
    xx, yy, _ = zip(*obj.bound_box)
    left, top = min(xx), max(yy)
    width, height = max(xx)-left, top-min(yy)
    transform = glass.matrix_world.inverted() @ obj.matrix_world
    on_gate, covered = 0, 0
    for i in range(5):
        for j in range(3):
            p = transform @ V((left+width*(i+.5)/5., top-height*(j+.5)/3., 0.))
            p.z = 0.  # project the ink to the outside of the cover
            world = glass.matrix_world @ p
            x, y, z = lens @ world
            if z >= -camera.data.clip_start:
                continue
            u, v = .5-x*ratio/z, .5-y*ratio*aspect/z
            if not (0. <= u <= 1. and 0. <= v <= 1.):
                continue
            on_gate += 1
            ray = world-eye
            if scene.ray_cast(graph, eye, ray.normalized(), distance=ray.length-.000025)[0]:
                covered += 1
    return dict(in_frame=on_gate, covered=covered)


def inspect(scene):
    """Measure the primary device at the reopened picture. No screen data is read."""
    phone = scene["Study"] == "phone"
    glass = scene.objects["Phone | Outer glass" if phone else "Laptop | Outer glass"]
    names = (("Phone time", "App", "Arrival", "Alert title", "Thumbnail", "Detection",
              "Species", "Event time", "Day", "Device", "Disclosure", "Date", "Section",
              "Activity", "Event source", "Station") if phone else
             ("Workbook", "Disclosure", "Edited record", "ID | A017", "Date | A017",
              "Time | A017", "Species | A017"))
    graph = bpy.context.evaluated_depsgraph_get()
    prefix = "Phone | " if phone else "Notebook | "
    fields = {}
    for layer in glass.children:
        if layer.hide_render or not layer.visible_camera:
            continue
        name = layer.name.removeprefix(prefix).split(".")[0]
        if name in names:
            fields[name] = _label(scene, graph, layer, glass)
    return dict(glare=_glints(scene, glass, glass["active_m"]), labels=fields)
