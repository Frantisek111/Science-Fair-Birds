"""Last two camera setups and the three physical lines left in the clearing."""
from math import cos, radians, sin
from typing import NamedTuple

import bpy
from mathutils import Vector as V

import edit
from . import cinema, lettering
from .contract import LENS_TIP, NATIVE, RAIL_TOP


LIFT, CUT, TITLE = 2582, 2661, 2677
WINDOWS = {"departure": (2373, CUT), "titles": (CUT, 2880)}
_REGISTER = 2772
_GROUP = "Winter inscription"
_PREFIX = "December | "


class Line(NamedTuple):
    name: str
    body: str
    weight: str
    tracking: float
    first: int
    height: float
    width: float
    rise: float
    depth: float
    strength: float


# Heights and widths are fractions of the recorded gate. Font metrics include
# the diacritics on the actual local credit, measured with the final spacing.
_LINES = (
    Line("Title", edit.TITLE, "semi", 1.16, TITLE, .134, .564, .555, .180, 2.64),
    Line("Question", edit.END_QUESTION, "regular", 1.008, TITLE+17, .053, .582, .405, .220, 2.32),
    Line("Credit", edit.AUTHOR, "regular", 1.102, TITLE+34, .042, .235, .297, .255, 2.04),
)


def configure(ctx, clean):
    row = next(s for s in ctx.timeline["scenes"] if s["id"] == "12")
    start = row["start"]
    if (start != WINDOWS["departure"][0] or start+row["n"] != WINDOWS["titles"][1]
            or row["cuts"] != [CUT-start] or ctx.event("12", "depart") != LIFT
            or ctx.event("12", "title") != TITLE):
        raise ValueError("Check the two return cameras and both cues against MapV2")
    ctx.scene["Last cut"] = ctx.kind
    ctx.scene["Inscription"] = ctx.kind == "titles" and not clean


def optics(ctx, frame):
    # Hold the same camera at its handles, even across a cut. The actor is
    # looking out from the rail. Its anatomical far eye now faces the dolly.
    if ctx.kind == "departure":
        slide = cinema._smooth(2357, 2545, frame)
        room = cinema._smooth(2518, 2607, frame)
        pan = cinema._smooth(2560, LIFT, frame)
        start = V((-.620, -.858, .139)).lerp(V((-.159, -.860, .107)), slide)
        position = start.lerp(V((.155, -2.015, .198)), room)
        lead = ctx.bird.pose(frame).position + V((-.058, 0., .020))
        centre = V((-.023, 0., .042)).lerp(lead, pan)
        return cinema.Setup(position, centre, V(ctx.bird.eye_world(frame, 1)), 105., 14.)
    if ctx.kind != "titles":
        raise ValueError("Select one of the two winter return cameras")
    # Keep the cabinet near the far third during a 15 cm dolly and a narrow
    # arc. The last three type planes hold their own axes as the lens passes.
    u = cinema._smooth(2625, 2902, frame)
    heading = radians(35.5+2.4*u)
    axis = V((cos(heading), sin(heading), .041)).normalized()
    right = axis.cross(V((0., 0., 1.))).normalized()
    up = right.cross(axis)
    distance = 3.35-.15*u
    width = distance*36./64.
    height = width*NATIVE[1]/NATIVE[0]
    centre = V((.126, 0., .142)) - right*(.272*width) + up*(.06*height)
    return cinema.Setup(centre-axis*distance, centre, V(LENS_TIP), 64., 13.)


def inscription(ctx):
    """Raise each physical line once. All subsequent travel belongs to the camera."""
    group = bpy.data.objects.new(_GROUP, None)
    group.empty_display_size = .035
    ctx.scene.collection.objects.link(group)
    register = optics(ctx, _REGISTER)
    for line in _LINES:
        label = _PREFIX+line.name
        data = bpy.data.curves.new(label, "FONT")
        data.font = lettering._font(line.weight)
        data.align_x, data.align_y = "CENTER", "CENTER"
        data.size, data.space_character = 1., line.tracking
        data.extrude, data.bevel_depth = .0028, .00086
        data.bevel_resolution, data.resolution_u = 2, 16
        data.body = line.body
        obj = bpy.data.objects.new(label, data)
        obj.parent, obj.rotation_mode = group, "QUATERNION"
        obj.visible_shadow = obj.visible_diffuse = obj.visible_volume_scatter = False
        ctx.scene.collection.objects.link(obj)
        centre, x, y = lettering._measure(obj)
        box = (.37-line.width/2, line.rise-line.height/2,
               .37+line.width/2, line.rise+line.height/2)
        style = lettering.Placement(box, line.depth, 0., "CENTER", 1,
                                    line.weight, output=line.strength)
        turn, pivot, w, h = lettering._gate(register, style)
        scale = min(w*line.width/x, h*line.height/y)
        obj.rotation_quaternion, obj.scale = turn, (scale,)*3
        rest = pivot - turn @ (centre*scale)
        obj["Start"], obj["Offset m"] = line.first, line.depth
        edge, opacity = lettering._mask(obj, style, centre, x)
        edge.default_value = 1.30
        for f, hidden in ((line.first-1, True), (line.first, False)):
            obj.hide_viewport = obj.hide_render = hidden
            cinema._key(obj, f, ("hide_viewport", "hide_render"))
        for step in range(19):
            u = lettering._ease((step+1)/19.)
            obj.location = rest - turn @ V((0., h*.012*(1.-u), 0.))
            cinema._key(obj, line.first+step, ("location",))
            opacity.default_value = u
            opacity.keyframe_insert(data_path="default_value", frame=line.first+step)
    ctx.scene.frame_set(ctx.frame)
    bpy.context.view_layer.update()


def valid_line(obj):
    """Permit only the three known, independent curves on a private paired print."""
    line = next((item for item in _LINES if obj.name == _PREFIX+item.name), None)
    return bool(line and obj.type == "FONT" and obj.parent and obj.parent.name == _GROUP
                and obj.data.name == obj.name and obj.data.body == line.body
                and obj.data.font.filepath not in ("", "<builtin>") and not obj.data.font.packed_file
                and obj.data.users == 1 and not obj.data.animation_data
                and obj.get("Start") == line.first and obj.animation_data
                and obj.active_material and obj.active_material.users == 1
                and obj.active_material.name == obj.name+" | Porcelain"
                and obj.active_material.node_tree.animation_data)


def inspect(scene, clean):
    """Measure the photographed marks and outlines without writing any text bodies."""
    kind, frame = scene["Study"], scene["Picture"]
    first, stop = WINDOWS[kind]
    show = kind == "titles" and not clean
    if (scene["Last cut"] != kind or not first <= frame < stop
            or bool(scene["Inscription"]) != show or frame != scene.frame_current):
        raise ValueError("The study changed its last cut or inscription state")
    camera = scene.camera
    lens = camera.matrix_world.inverted()
    ratio = camera.data.lens/camera.data.sensor_width
    aspect = scene.render.resolution_x/scene.render.resolution_y
    focus = camera.data.dof.focus_distance
    centres, lines = {}, {}
    points = {"rail": V(RAIL_TOP), "glass": V(LENS_TIP)}
    if kind == "departure":
        points.update(eye=scene.objects["Far | Eye"].matrix_world.translation,
                      bill=scene.objects["Culmen tip"].matrix_world.translation)
    elif "Far | Eye" in scene.objects or not scene.objects["Pickup · kernel"].hide_render:
        raise ValueError("Check the empty rail and the spent kernel at the title")
    for label, point in points.items():
        x, y, z = lens @ point
        if z >= -camera.data.clip_start:
            raise ValueError(f"Check {label} against the return lens")
        centres[label] = dict(gate=[round(.5-ratio*x/z, 5), round(.5-ratio*aspect*y/z, 5)],
                              behind_focus_mm=round(1000.*(-z-focus), 4))
    if abs(centres["eye" if kind == "departure" else "glass"]["behind_focus_mm"]) > .01:
        raise ValueError("The bird eye or glass left the photographed focus plane")
    expected = {_PREFIX+line.name for line in _LINES} if show else set()
    if ({o.name for o in scene.objects if o.name.startswith(_PREFIX)} != expected
            or (_GROUP in scene.objects) != show):
        raise ValueError("Check the independent winter credit curves")
    if show:
        for line in _LINES:
            obj = scene.objects[_PREFIX+line.name]
            visible = frame >= line.first
            if (not valid_line(obj) or obj.hide_render == visible or obj.hide_viewport == visible
                    or not obj.visible_camera):
                raise ValueError("Verify the reopened private credit and title")
            if visible:
                lines[line.name] = lettering._survey(scene, obj, 144)
    return dict(cut=kind, centres=centres, private_inscription=show, inscription=lines)


def spacing(recipe):
    """Keep the vocals above the research question. Use true projected outlines."""
    survey = recipe["ending_survey"]
    lines = survey["inscription"]
    if not lines:
        return
    bounds = [entry["bounds"] for entry in lines.values()]
    active = recipe.get("lettering", {}).get("visible", [])
    if active:
        bounds.insert(0, active[0]["bounds"])
    gaps = [round(upper[1]-lower[3], 5) for upper, lower in zip(bounds, bounds[1:])]
    if (any(gap < .018 for gap in gaps)
            or any(l < .02 or b < .03 or r > .98 or t > .97 for l, b, r, t in bounds)):
        raise ValueError("Check the measured space above and between the private lines")
    survey["vertical_gaps"] = gaps
