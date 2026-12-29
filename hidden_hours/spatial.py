"""Editable, depth-occluded vocal phrases. Call bake(ctx, path) after the camera."""
from bisect import bisect_left
from itertools import accumulate
import json
from math import pi, sin, tanh
from os import environ
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Euler, Vector

from timing import ease
import type_design as design
import world as w


_SPREAD = 1.054


def _font(ctx):
    # Keep the system font external even in a project with packed media.
    if bpy.data.use_autopack:
        raise ValueError("Disable automatic packing before adding local system type")
    root = Path(environ.get("WINDIR", "C:/Windows")) / "Fonts"
    # Give the strokes crossing the pale sky more weight. Keep the same
    # letterforms when the camera cuts from the wing to the near claw.
    weights = ("segoeuisl.ttf", "seguisb.ttf")
    if ctx.id in ("04", "05"):
        weights = ("seguisb.ttf", "segoeuisl.ttf")
    for name in (*weights, "segoeui.ttf", "arial.ttf"):
        if (root / name).is_file():
            font = bpy.data.fonts.load(str(root / name), check_existing=True)
            if font.packed_file:
                raise ValueError("The voice needs an external system font")
            return font
    raise FileNotFoundError("No suitable local Windows typeface for the voice")


def _ink_strength(ctx, phrase):
    """Choose one exposure per phrase as the darker trees give way to sky."""
    if ctx.id == "04":
        last = min(ctx.n - 1, phrase.stop - ctx.start - 1)
        sky = ease("softInOut", ctx.u(last))
    elif ctx.id == "05" and phrase.first < ctx.start:
        # A phrase straddling this cut already reached the open sky in 04.
        sky = 1.
    else:
        return 1.
    return 2 ** (.65 * sky)


def _lettering(name, font, strength):
    data = bpy.data.curves.new(name, "FONT")
    data.font = font
    data.align_x = data.align_y = "CENTER"
    data.space_line = .94
    data.space_character = _SPREAD
    data.extrude = .001
    face = w.obj(name, data)
    face.rotation_mode = "QUATERNION"
    for ray in ("diffuse", "glossy", "transmission", "volume_scatter", "shadow"):
        setattr(face, "visible_" + ray, False)

    mat = bpy.data.materials.new(name + " • frost")
    mat.diffuse_color = (1.54, 1.44, 1.27, 1)
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    clear = tree.nodes.new("ShaderNodeBsdfTransparent")
    ink = tree.nodes.new("ShaderNodeEmission")
    ink.label = "Warm ivory"
    ink.inputs["Color"].default_value = mat.diffuse_color
    ink.inputs["Strength"].default_value = strength
    mix = tree.nodes.new("ShaderNodeMixShader")
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    clear.location, ink.location, mix.location = (-460, 110), (-460, -80), (-230, 0)
    tree.links.new(clear.outputs[0], mix.inputs[1])
    tree.links.new(ink.outputs[0], mix.inputs[2])
    tree.links.new(mix.outputs[0], out.inputs["Surface"])
    data.materials.append(mat)
    return face, mix.inputs[0]


def _bounds(face):
    evaluated = face.evaluated_get(bpy.context.evaluated_depsgraph_get())
    corners = [Vector(p) for p in evaluated.bound_box]
    center = sum(corners, Vector((0, 0, 0))) / len(corners)
    offsets = [p - center for p in corners]
    if max(p.x for p in offsets) <= 0 or max(p.y for p in offsets) <= 0:
        raise ValueError(f"Empty glyph bounds on {face.name}")
    return center, offsets


def _layout(face, words, boxes, aspect):
    """Reserve room at the widest tracking so tighter spacing won't inflate the type."""
    width = min(r-l for l, b, r, t in boxes)
    height = min(t-b for l, b, r, t in boxes)

    def measure(line, count):
        face.data.body = line
        bpy.context.view_layer.update()
        _, corners = _bounds(face)
        dx, dy = (2 * max(p[k] for p in corners) for k in (0, 1))
        scale = min(.89 * width * aspect / dx, .88 * height / dy, .085 * count / dy)
        return scale, scale * dy / count

    line = " ".join(words)
    scale, ink = measure(line, 1)
    if ink < .057 and len(words) > 1 and height >= .145:
        pairs = ((" ".join(words[:j]), " ".join(words[j:])) for j in range(1, len(words)))
        pair = min(pairs, key=lambda p: max(map(len, p)))
        double, two_ink = measure("\n".join(pair), 2)
        if two_ink > ink:
            return double, 2
        face.data.body = line
    return scale, 1


def _motion(phrase, frame, fps):
    """Opacity, tracking and breathing all follow the unsplit global phrase."""
    duration = phrase.stop - phrase.first
    age = frame - phrase.first
    u = age / max(1, duration - 1)
    attack = min(.26 * fps, duration * .30)
    release = min(.21 * fps, duration * .28)
    enter = 1 - ease("softLand", age / attack)
    leave = ease("accelExit", 1 - (duration - age - 1) / release)
    alpha = ease("softInOut", min((age + 1) / attack, (duration - age) / release))
    return u, enter, leave, .12 + .88 * alpha


def _key_style(face, opacity, ctx, phrase, first, stop):
    for i in range(first, stop):
        _, enter, leave, alpha = _motion(phrase, ctx.start + i, ctx.fps)
        face.data.space_character = 1 + (_SPREAD - 1) * (enter + .72 * leave)
        face.data.keyframe_insert(data_path="space_character", frame=i+1)
        opacity.default_value = alpha
        opacity.keyframe_insert(data_path="default_value", frame=i+1)


def _window(face, first, stop):
    # Separate objects on the two sides of every cut prevent motion-blur streaks.
    for frame, hidden in ((first, True), (first+1, False), (stop+1, True)):
        face.hide_render = face.hide_viewport = hidden
        face.keyframe_insert(data_path="hide_render", frame=frame)
        face.keyframe_insert(data_path="hide_viewport", frame=frame)


def _gate(camera, scene):
    # Unit depth rays, including optical shift and any change in focal length.
    corners = camera.data.view_frame(scene=scene)
    xs, ys = ([-p[k] / p.z for p in corners] for k in (0, 1))
    return min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)


def _depth(camera, width, macro):
    data, dof = camera.data, camera.data.dof
    focus = dof.focus_distance
    if dof.focus_object:
        delta = dof.focus_object.matrix_world.translation - camera.matrix_world.translation
        focus = -(camera.matrix_world.to_quaternion().inverted() @ delta).z
    if data.type != "PERSP" or focus <= data.clip_start:
        raise ValueError("Spatial type requires a perspective camera with positive focus")
    # Approximate defocus diameter in pixels at the 3840-wide delivery gate:
    # aperture * pixels per unit ray * (1/focus - 1/depth).
    blur = 0.
    gap = min(.20 if macro else 1.40, focus * .095)
    if dof.use_dof and dof.aperture_fstop > 0:
        blur = data.lens * .001 * 3840 / (dof.aperture_fstop * width)
        ratio = 3.0 * focus / blur
        if ratio < 1:
            gap = min(gap, focus * ratio / (1 - ratio))
    return focus, gap, blur


def _place(scene, face, ctx, i, area, anchor, size, motion):
    camera = scene.camera
    origin = camera.matrix_world.translation
    rot = camera.matrix_world.to_quaternion()
    x0, y0, width, height = _gate(camera, scene)
    macro = ctx.id == "05"
    focus, gap, blur = _depth(camera, width, macro)
    # Keep the entire angled text surface in the air behind the subject.
    # Near the desk a second surface (walnut or the display) is less than
    # one unit behind focus. Leave room for both tracking and the far corner.
    clearance = None
    if ctx.id == "08" and i < 90:
        gap = min(gap, .37 + 1.4 * design._glide((i-64)/26))
        if i <= 64:
            clearance = .65
    elif ctx.id == "09" and i < ctx.cuts[1]:
        wide = i < ctx.cuts[0]
        gap = min(gap, .18 if wide else .21)
        clearance = .45 if wide else .40
    u, enter, leave, _ = motion
    breath = sin(pi * u)
    near = focus + gap * (1 + .21 * enter + .13 * leave - .08 * breath)

    # Camera translation separates the far letters from the tracked subject.
    # Limit the excursion on a long dolly to keep the reader in negative space.
    travel = rot.inverted() @ (origin - anchor)
    disparity = 1 / focus - 1 / near
    px = tanh(travel.x * disparity / (.026 * width))
    py = tanh(travel.y * disparity / (.016 * height))
    left, bottom, right, top = area
    x = left + (right-left) * (.5 + .031 * px + .027 * (leave-enter))
    y = bottom + (top-bottom) * (.5 + .035 * py + .031 * breath)
    rx, ry = x0 + x * width, y0 + y * height
    yaw = (.014 if macro else .045) * (1.25 - u)
    tilt = Euler((0, yaw, 0)).to_quaternion()
    center, corners = _bounds(face)
    offsets = [tilt @ p for p in corners]
    front = max(p.z for p in offsets)

    # k is world scale / axis depth. Bound the perspective divide on the
    # closest corner, then move the entire outline behind the focal plane.
    k = size * height * (focus + gap) / near
    slack_x = min(x-left, right-x) * width
    slack_y = min(y-bottom, top-y) * height
    k = min(k, slack_x / (max(abs(p.x + rx*p.z) for p in offsets) + slack_x*front),
            slack_y / (max(abs(p.y + ry*p.z) for p in offsets) + slack_y*front))
    depth = near / (1 - k * front)
    scale = depth * k
    pose = rot @ tilt
    face.location = origin + rot @ (Vector((rx, ry, -1)) * depth) - (pose @ center) * scale
    face.rotation_quaternion = pose
    face.scale = (scale,) * 3
    for prop in ("location", "rotation_quaternion", "scale"):
        face.keyframe_insert(data_path=prop, frame=i+1)

    xs = [x + k * (p.x + rx*p.z) / ((1-k*p.z) * width) for p in offsets]
    ys = [y + k * (p.y + ry*p.z) / ((1-k*p.z) * height) for p in offsets]
    margin = min(min(xs), min(ys), 1-max(xs), 1-max(ys))
    far = depth - scale * min(p.z for p in offsets)
    if clearance is not None and far > focus + clearance:
        raise ValueError(f"Outside the measured desk clearance in {ctx.id} at {i+1}")
    if margin < .05 or near <= focus or far >= camera.data.clip_end:
        raise ValueError(f"Unsafe type projection in {ctx.id} at {i+1}")
    return margin, (max(ys)-min(ys))*1608, blur * (1/focus - 1/far)


def _section(scene, ctx, phrase, first, stop, font):
    strength = _ink_strength(ctx, phrase)
    face, opacity = _lettering(f"Voice {ctx.id} • {first+1:04d}", font, strength)
    boxes = [design.box(ctx, i, phrase) for i in range(first, stop)]
    aspect = scene.render.resolution_x / scene.render.resolution_y
    size, lines = _layout(face, phrase.words, boxes, aspect)
    _key_style(face, opacity, ctx, phrase, first, stop)
    samples = []
    for i, area in enumerate(boxes, first):
        scene.frame_set(i+1)
        if i == first:
            anchor = scene.camera.matrix_world.translation.copy()
        motion = _motion(phrase, ctx.start + i, ctx.fps)
        samples.append(_place(scene, face, ctx, i, area, anchor, size, motion))
    _window(face, first, stop)

    margins, ink, blur = zip(*samples)
    height = min(ink) / lines
    # These are full gate geometry estimates. Only a picture can assess
    # foreground occlusion and contrast after exposure and denoising.
    face["first_frame"], face["last_frame"] = first+1, stop
    face["voice_lines"] = lines
    face["min_margin"] = round(min(margins), 4)
    face["min_ink_px_per_line"] = round(height, 1)
    face["max_defocus_px"] = round(max(blur), 2)
    flags = []
    if height < 72:
        flags.append("small")
    if max(blur) > .06 * height:
        flags.append("soft")
    if phrase.stop - phrase.first < .45 * ctx.fps:
        flags.append("short")
    if phrase.stop - phrase.first > 3.5 * ctx.fps:
        flags.append("long")
    return {"first": first+1, "last": stop, "lines": lines, "review": flags,
            "font": Path(font.filepath).name, "ink_strength": round(strength, 3),
            "margin": face["min_margin"],
            "ink_px": face["min_ink_px_per_line"], "blur_px": face["max_defocus_px"],
            "tightest_frame": first+1 + margins.index(min(margins)),
            "softest_frame": first+1 + blur.index(max(blur))}


def bake(ctx, path):
    """Key local Blender frames from a global word file. None is a clean build.

    Return and print text-free review metrics. All frame numbers in the report
    are local Blender pictures, inclusive at both ends.
    """
    if path is None:
        return []
    scene = bpy.context.scene
    current, subframe = scene.frame_current, scene.frame_subframe
    font = None
    report = []
    try:
        for phrase in design.phrases(path, ctx.fps):
            for first, stop in design.sections(ctx, phrase):
                # Never lengthen an isolated fragment across a rest. A
                # continuation through a cut keeps its full global duration.
                if phrase.stop - phrase.first < design.MIN_SECONDS * ctx.fps:
                    report.append({"first": first+1, "last": stop, "review": ["too_short_skipped"]})
                    continue
                if font is None:
                    font = _font(ctx)
                    w.group("Voice • " + ctx.id)
                report.append(_section(scene, ctx, phrase, first, stop, font))
    finally:
        if font is not None:
            scene.frame_set(current, subframe=subframe)
    print("HH_TYPE", ctx.id, json.dumps(report), flush=True)
    return report


def _occlusion(scene, graph, face, rays):
    """Sample real ink, excluding the empty gaps in an outline's bounding box."""
    origin = scene.camera.matrix_world.translation
    mesh = face.to_mesh()
    try:
        mesh.calc_loop_triangles()
        caps = [t for t in mesh.loop_triangles if t.normal.z > .99 and t.area > 0]
        areas = list(accumulate(t.area for t in caps))
        if not areas:
            raise ValueError("The visible type has no front surface")
        blocked = 0
        # Area quantiles give broad strokes more weight than tiny bevel faces.
        for i in range(rays):
            t = caps[bisect_left(areas, (i + .5) * areas[-1] / rays)]
            center = sum((mesh.vertices[v].co for v in t.vertices), Vector((0, 0, 0))) / 3
            ray = face.matrix_world @ center - origin
            hit, _, _, _, other, _ = scene.ray_cast(
                graph, origin, ray.normalized(), distance=ray.length * .99999)
            if hit and other.original != face.original and other.visible_camera and not other.hide_render:
                blocked += 1
        return blocked
    finally:
        face.to_mesh_clear()


def inspect_frame(scene, rays=0):
    """Inspect one saved picture without reading or returning any words.

    Set the active scene's frame before calling. The result is empty for a
    rest. Positive rays request a geometric coverage estimate for a selected
    frame. Transparent materials, motion blur and denoising still need a render.
    """
    graph = bpy.context.evaluated_depsgraph_get()
    camera, frame = scene.camera, scene.frame_current
    report = []
    for obj in scene.objects:
        if obj.type != "FONT" or "voice_lines" not in obj:
            continue
        active = obj["first_frame"] <= frame <= obj["last_frame"]
        hidden = not active
        if obj.hide_render != hidden or obj.hide_viewport != hidden:
            raise ValueError(f"Check voice visibility keys at frame {frame}")
        if not active:
            continue
        face = obj.evaluated_get(graph)
        font = obj.data.font
        if font.packed_file or not Path(bpy.path.abspath(font.filepath)).is_file():
            raise ValueError(f"Check the external system font at frame {frame}")
        # Check the evaluated saved keys independently of the placement math.
        screen = [world_to_camera_view(scene, camera, face.matrix_world @ Vector(p))
                  for p in face.bound_box]
        xs, ys, zs = zip(*screen)
        focus, _, _ = _depth(camera, _gate(camera, scene)[2], False)
        margin = min(min(xs), min(ys), 1-max(xs), 1-max(ys))
        item = {"frame": frame, "margin": round(margin, 4),
                "box": [round(x, 4) for x in (min(xs), min(ys), max(xs), max(ys))],
                "focus_gap": round(min(zs)-focus, 5),
                "ink_px": round((max(ys)-min(ys))*1608 / obj["voice_lines"], 1)}
        if rays > 0:
            item.update(rays=rays, blocked_rays=_occlusion(scene, graph, face, rays))
        report.append(item)
    return report
