"""Meter the glass and follow the observer's gesture, in the coordinates of the set."""
from math import cos, hypot, sin, sqrt

import bpy
from mathutils import Vector as V

from . import interaction
from .cinema import Setup, _smooth
from .contract import NATIVE


GESTURES = {"Handset": (1094, 1256), "Set down": (1256, 1342),
            "Keystroke": (1342, 1431), "Saved row": (1431, 1553)}


def gesture(kind, frame):
    for label, (first, stop) in GESTURES.items():
        if first <= frame < stop and kind == ("phone" if label == "Handset" else "desk"):
            return label
    raise ValueError("Select phone 1094–1255 or desk 1256–1552 for the gesture route")


def configure(ctx):
    shots = {row["id"]: row for row in ctx.timeline["scenes"]}
    phone, desk = shots["08"], shots["09"]
    cuts = (phone["start"], desk["start"], *(desk["start"]+k for k in desk["cuts"]),
            desk["start"]+desk["n"])
    if (phone["cuts"] or phone["start"]+phone["n"] != desk["start"]
            or tuple(zip(cuts, cuts[1:])) != tuple(GESTURES.values())):
        raise ValueError("Keep the original notification, typing and confirmation cuts")
    ctx.scene["Gesture cut"] = gesture(ctx.kind, ctx.frame)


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


def _compose(mark, focus, offset, lens, aperture, x, y):
    """Keep the chosen mark on its film coordinate throughout a mechanical move."""
    toward = -offset.normalized()
    right = toward.cross(V((0., 0., 1.))).normalized()
    up = right.cross(toward)
    width = offset.length*36./lens
    centre = mark + right*((.5-x)*width) + up*((.5-y)*width*NATIVE[1]/NATIVE[0])
    return Setup(centre+offset, centre, focus, lens, aperture)


def _keystroke(cue, frame):
    # Pan past the last letter to the return key. Hold the focus on
    # the resting plane throughout the 1.5 mm press.
    move = _smooth(cue.species+3, cue.enter-7, frame)
    release = _smooth(cue.enter+3, cue.enter+53, frame)
    cap = V(interaction.KEYS["T"].top()).lerp(V(interaction.KEYS["Enter"].top()), move)
    offset = V((-.210, -.433, .166)).lerp(V((-.255, -.484, .198)), release)
    # See the space round the descending pad and keep the count
    # above the film gate while the label is off screen. Preserve
    # the chosen distance, horizontal bearing and magnification.
    pitch = .625+.041*release
    back = V((offset.x, offset.y, 0.)).normalized()
    offset = offset.length*(cos(pitch)*back+V((0., 0., sin(pitch))))
    return _compose(cap, cap, offset, 100., 18., .589-.051*release, .418+.059*release)


def _gesture(ctx, frame):
    cut = ctx.scene["Gesture cut"]
    cue = interaction.cues(ctx)
    if cut == "Handset":
        # Come down to the height of the raised glass. Hold just to its
        # left so the approaching fingertip stays clear of the bird.
        fall = _smooth(cue.notice+19, cue.tap-14, frame)
        arc = _smooth(cue.tap-31, cue.desk_start+8, frame)
        offset = V((-.286, -.592, .782)).lerp(V((-.470, -.781, .343)), fall)
        offset += V((-.044, .017, -.034))*arc
        mark = _track(ctx, frame)
        pad = V(interaction.sample(ctx, frame).tap)
        approach = _smooth(cue.tap-18, cue.tap-3, frame)*(1.-_smooth(cue.tap+4, cue.tap+18, frame))
        return _compose(mark, mark.lerp(pad, approach), offset, 85., 14.,
                        .372+.144*fall+.033*arc, .494)
    if cut == "Set down":
        # Pan into the opposite hand as it crosses the keyboard.
        lower = _smooth(cue.desk_start-2, cue.desk_start+26, frame)
        write = _smooth(cue.desk_start+22, cue.date-1, frame)
        move = _smooth(cue.desk_start-7, cue.species+7, frame)
        eye = V((-.400, -.740, .661)).lerp(V((-.302, -.776, .370)), move)
        centre = V((-.121, -.065, .141)).lerp(V((-.108, -.037, .033)), lower)
        centre = centre.lerp(V((.017, .044, .042)), write)
        keys = V(interaction.KEYS["N"].top()).lerp(
            V(interaction.KEYS["T"].top()), _smooth(cue.date+3, cue.species-7, frame))
        return Setup(eye, centre, _track(ctx, frame).lerp(keys, write), 62., 15.)
    if cut == "Keystroke":
        return _keystroke(cue, frame)
    if cut == "Saved row":
        u = _smooth(1411, 1575, frame)
        screen = interaction.SCREEN
        axis = V(screen.vector((-.137+.118*u, .031, 1.))).normalized()
        centre = V(screen.point((0., 0., -.00062)))
        focus = V(screen.point((.016, -.0485, -.00062)))
        return _compose(centre, focus, axis*(1.238-.088*u), 82., 14., .606+.024*u, .496)
    raise ValueError("Unknown gesture lens")


def optics(ctx, frame):
    if "Gesture cut" in ctx.scene:
        return _gesture(ctx, frame)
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


def _count_clearance(scene, ctx, graph):
    """Project this frame's actual count over the complete keypress camera move."""
    glass = scene.objects["Laptop | Outer glass"]
    layer, = (o for o in glass.children if o.name.split(".")[0] == "Notebook | Sheet size"
              and not o.hide_render and o.visible_camera)
    obj = layer.evaluated_get(graph)
    corners = [obj.matrix_world @ V(p) for p in obj.bound_box]
    h = scene.render.resolution_y
    ratio = scene.render.resolution_x/scene.camera.data.sensor_width
    first, stop = GESTURES["Keystroke"]
    # The scene reference in ctx belongs to the closed build. Read
    # only the original timeline from it. The optics are analytic.
    cue = interaction.cues(ctx)
    margins = []
    for frame in range(first, stop):
        setup = _keystroke(cue, frame)
        axis = (setup.target-setup.position).normalized()
        up = axis.to_track_quat('-Z', 'Y') @ V((0., 1., 0.))
        rays = [point-setup.position for point in corners]
        if min(axis.dot(ray) for ray in rays) <= scene.camera.data.clip_start:
            raise ValueError("Check screen depth on the keyboard angle")
        # The lowest projected corner must clear the top of the image.
        above = min(up.dot(ray)/axis.dot(ray) for ray in rays)
        margins.append(above*ratio*setup.mm-.5*h)
    minimum = min(margins)
    live = margins[scene.frame_current-first]
    lens = scene.camera.matrix_world.inverted()
    seen = min(-ratio*scene.camera.data.lens*p.y/p.z-.5*h for p in (lens @ q for q in corners))
    if abs(live-seen) > .05:
        raise ValueError("Check the reopened 100 mm camera against the intended move")
    return dict(pictures=len(margins), closest=first+margins.index(minimum),
                min_top_px=round(minimum, 3), top_px=round(seen, 3),
                width_mm=round(layer["ink_mm"][0], 4))


def gesture_survey(scene, ctx):
    """Compare the active target with the actual glass and three moving caps."""
    from .human_rig import evaluated

    frame = scene.frame_current
    expected = gesture(ctx.kind, frame)
    if scene["Gesture cut"] != expected or scene.camera.data.lens != {
            "Handset": 85., "Set down": 62., "Keystroke": 100., "Saved row": 82.}[expected]:
        raise ValueError("Check the reopened gesture lens")
    state = interaction.sample(ctx, frame)
    glass = scene.objects["Phone | Outer glass"]
    actual = glass.matrix_world @ V(interaction.TAP_LOCAL)
    if (actual-V(state.tap)).length > .000003:
        raise ValueError("The notification moved away from its glass")
    camera = scene.camera
    origin = camera.matrix_world.translation
    ratio = camera.data.lens/camera.data.sensor_width
    aspect = scene.render.resolution_x/scene.render.resolution_y
    lens = camera.matrix_world.inverted()
    graph = bpy.context.evaluated_depsgraph_get()

    def mark(point):
        x, y, z = lens @ point
        if z >= -camera.data.clip_start:
            return dict(gate=None)
        gate = [.5-ratio*x/z, .5-ratio*aspect*y/z]
        result = dict(gate=[round(v, 5) for v in gate],
                      behind_focus_mm=round((-z-camera.data.dof.focus_distance)*1000., 4))
        if all(0. <= v <= 1. for v in gate):
            span = point-origin
            found, p, _, _, obj, _ = scene.ray_cast(graph, origin, span.normalized(),
                                                    distance=span.length+.0001)
            if found:
                result.update(first=obj.name, ahead_mm=round(1000.*(span.length-(p-origin).length), 4))
        return result

    guide = V(state.right.pad)
    points = {"tap": mark(actual), "pad_guide": mark(guide)}
    if state.right.approach == 1.:
        # Match the 0.32 mm band in check_hands on the reopened subdivision.
        index = scene.objects["Right | Studio relief"]
        group = index.vertex_groups["Index 3"].index
        normal = V(state.right.normal)
        with evaluated(index) as mesh:
            rim = [index.matrix_world @ v.co for v in mesh.vertices
                   if any(g.group == group and g.weight > .98 for g in v.groups)]
        if not rim:
            raise ValueError("Check evaluated index weights")
        heights = [(p-guide).dot(normal) for p in rim]
        floor = min(heights)
        band = [p for p, h in zip(rim, heights) if h < floor + .00032]
        delta = sum(band, V())/len(band) - guide
        tangent = delta - normal*delta.dot(normal)
        contact = mark(guide+tangent+normal*floor)
        contact.update(vertices=len(band), error_mm=round(floor*1000., 5),
                       lateral_mm=round(tangent.length*1000., 5))
        points["skin"] = contact
    for label in ("N", "T", "Enter"):
        obj = scene.objects["Key | "+label]
        point = obj.matrix_world.translation
        if (point-V(state.key_top(label))).length > .000003:
            raise ValueError("The key top changed after reopening")
        points[label] = mark(point)
        k = interaction.KEYS[label]
        points[label]["cap"] = _projection(scene, obj.matrix_world,
                                          (-k.width/2, -k.height/2, k.width/2, k.height/2))
    result = dict(cut=expected, press=state.press, key=state.key, contact=points)
    if expected == "Keystroke":
        result["count"] = _count_clearance(scene, ctx, graph)
    return result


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
             ("Workbook", "Disclosure", "Sheet size", "Edited record", "ID | A017", "Date | A017",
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
