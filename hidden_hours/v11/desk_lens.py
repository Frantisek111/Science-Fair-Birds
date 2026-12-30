"""Meter the glass and follow the observer's gesture, in the coordinates of the set."""
from math import cos, hypot, sin, sqrt

import bpy
from mathutils import Vector as V

from . import interaction
from .cinema import Setup, _smooth


def hourly(kind, frame):
    return kind == "desk" and 1953 <= frame < 2373


def _ledger(ctx, frame):
    """Stay on the principal picture's lens, even on an exposure handle."""
    chapter = next(s for s in ctx.timeline["scenes"] if s["id"] == "11")
    offset, = chapter["cuts"]
    first, count = chapter["start"], chapter["n"]
    cut = first + offset
    if (first, count, cut) != (1953, 420, 2026):
        raise ValueError("Check the original MapV2 sheet cut")

    if ctx.frame < cut:
        # Find the right edge of the display with a slight arc. The
        # foreground never gets closer to the axis than the left margin.
        t = _smooth(first-10, cut-1, min(frame, cut-1))
        width, x, y = .566-.045*t, .076+.004*t, -.007+.008*t
        lens, tilt, stop = 67., -.290+.148*t, 15.
    else:
        # The last four pictures of the phrase survive the change of
        # lens. Move in on the following rest, then give back the margin
        # before the voice returns. The bars stay on the physical LCD.
        f = max(cut, frame)
        dates = cut + round((count-1-offset)*.11)
        push = _smooth(2030, dates, f) * (1.-_smooth(2134, 2170, f))
        settle = _smooth(2170, first+count-1, f)
        width = .521-.195*push-.036*settle
        x, y = .080*(1.-push)-.002*settle, .001+.006*push+.003*settle
        lens, tilt, stop = 81., 0., 13.

    distance = width*lens/36.
    target = V(interaction.SCREEN.point((x, y, -.00062)))
    axis = V(interaction.SCREEN.vector((sin(tilt), 0., cos(tilt))))
    eye = target + axis*distance
    focus = V(interaction.SCREEN.point((0., y, -.00062)))
    return Setup(eye, target, focus, lens, stop)


def _track(ctx, frame):
    # Small mechanical settling of the phone must stay visible inside the
    # composition. The lens follows a weighted lift, never the shutter buzz.
    return sum((V(interaction.sample(ctx, frame+i).glass.location)*w
                for i, w in ((-6, 1), (-3, 4), (0, 6), (3, 4), (6, 1))), V())/16


def optics(ctx, frame):
    if hourly(ctx.kind, ctx.frame):
        return _ledger(ctx, frame)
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


def _projection(scene, matrix, limits):
    """Project a rectangle to the gate and measure its shorter upright edge."""
    camera = scene.camera
    lens = camera.matrix_world.inverted() @ matrix
    ratio = camera.data.lens/camera.data.sensor_width
    w, h = scene.render.resolution_x, scene.render.resolution_y
    l, b, r, t = limits
    points = []
    for i, j in ((l, b), (l, t), (r, b), (r, t)):
        x, y, z = lens @ V((i, j, 0.))
        if z >= -camera.data.clip_start:
            return dict(bounds=None, min_height_px=0.)
        points.append((.5-x*ratio/z, .5-y*ratio*w/(z*h)))
    xx, yy = zip(*points)
    span = min(hypot(w*(xx[i+1]-xx[i]), h*(yy[i+1]-yy[i])) for i in (0, 2))
    bounds = (min(xx), min(yy), max(xx), max(yy))
    return dict(bounds=[round(v, 5) for v in bounds], min_height_px=round(span, 2))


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
    projection = _projection(scene, obj.matrix_world, (left, top-height, left+width, top))
    return dict(in_frame=on_gate, covered=covered, **projection)


def _down(scene, graph, phone):
    """Trace the suspected lid streak from the same pinhole as Down 1281."""
    from mathutils.bvhtree import BVHTree
    camera = scene.camera
    glass, = (child for child in phone.children if child.name.startswith("Bonded cover glass"))
    eye = camera.matrix_world.translation
    axes = camera.matrix_world.to_3x3()
    normal = phone.matrix_world.to_3x3().col[2].normalized()
    step = camera.data.sensor_width/(1920*camera.data.lens)
    if (camera.data.sensor_fit != 'HORIZONTAL' or camera.data.shift_x or camera.data.shift_y
            or abs(scene.render.resolution_y/scene.render.resolution_x-804/1920) > .002):
        raise ValueError("Check the original horizontal desk gate")
    # A Bevel modifier can introduce a face with no original polygon ID.
    # Recast against the lid's actual evaluated polygons to resolve the finish.
    lid = scene.objects["Display lid"].evaluated_get(graph)
    mesh = lid.data
    tree = BVHTree.FromPolygons([v.co.copy() for v in mesh.vertices],
                               [tuple(p.vertices) for p in mesh.polygons])
    inv = lid.matrix_world.inverted()
    rows = []
    for y in (462, 480, 501, 522, 532, 552, 578):
        # Top left pixel indices in the 1920-wide W02 print. Probe across
        # the narrow diagonal and the broader highlight near the right edge.
        for x in (*range(741, 763), *range(787, 813, 2), 800):
            ray = (axes @ V(((x-959.5)*step, (401.5-y)*step, -1.))).normalized()
            hit, spot, n, _, first, _ = scene.ray_cast(graph, eye, ray)
            row = dict(pixel=[x, y], first=first.name if hit else None)
            rows.append(row)
            if not hit or first.name != glass.name or abs(n.dot(normal)) < .9999:
                continue
            out = ray.reflect(normal)
            origin = spot+.00001*normal
            ok, point, _, _, obj, _ = scene.ray_cast(graph, origin, out)
            row["reflected"] = obj.name if ok else None
            if not ok:
                continue
            row["distance_mm"] = round(1000.*(point-spot).length, 4)
            if obj.name != lid.name:
                continue
            local, _, face, _ = tree.ray_cast(inv @ origin, (inv.to_3x3() @ out).normalized())
            if local is None or ((lid.matrix_world @ local)-point).length > .00001:
                row["unresolved"] = True
                continue
            row["lid_mm"] = [round(1000.*v, 4) for v in local]
            row["lid_material"] = mesh.materials[mesh.polygons[face].material_index].name
    return rows


def inspect(scene):
    """Measure both disclosures and the primary device without reading any text."""
    phone = scene["Study"] == "phone"
    glass = scene.objects["Phone | Outer glass" if phone else "Laptop | Outer glass"]
    names = (("Phone time", "App", "Arrival", "Alert title", "Thumbnail", "Detection",
              "Species", "Event time", "Day", "Device", "Disclosure", "Date", "Section",
              "Activity", "Event source", "Station") if phone else
             ("Workbook", "Disclosure", "Edited record", "ID | A017", "Date | A017",
              "Time | A017", "Species | A017"))
    chart = hourly(scene["Study"], scene.frame_current)
    graph = bpy.context.evaluated_depsgraph_get()
    prefix = "Phone | " if phone else "Notebook | "
    fields = {}
    for layer in glass.children:
        if layer.hide_render or not layer.visible_camera:
            continue
        name = layer.name.removeprefix(prefix).split(".")[0]
        if name in names or (chart and layer.type == 'FONT' and "ink_mm" in layer):
            # Keep disjoint text blocks with the same base name distinguishable.
            key = layer.name.removeprefix(prefix) if name in fields else name
            fields[key] = _label(scene, graph, layer, glass)
    result = dict(glare=_glints(scene, glass, glass["active_m"]), labels=fields)
    result["example_labels"] = {}
    for device in ("Phone", "Notebook"):
        layer = scene.objects.get(device+" | Disclosure")
        if layer and not layer.hide_render and layer.visible_camera:
            result["example_labels"][device] = _label(scene, graph, layer, layer.parent)
    if (scene["Study"] == "desk" and scene.frame_current == 1281
            and abs(scene.camera.data.lens-56.) < .001 and "Word motion" not in scene):
        result["reflection_paths"] = _down(scene, graph, scene.objects["Phone | Outer glass"])
    if chart:
        result["chart_area"] = _projection(scene, glass.matrix_world, (-.139, -.052, .139, .052))
    return result
