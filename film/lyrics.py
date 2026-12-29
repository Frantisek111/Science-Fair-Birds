"""Editable, depth-occluded type for the Daybreak Blender shots.

The private input is a Remotion Caption[] timed from the start of the cut.
Only the supplied text is used. It stays in the local project.
"""
import json
from math import atan2, ceil, radians
from os import environ
from pathlib import Path

import bpy
from mathutils import Euler, Vector

from timing import FPS, FRAMES, shot, tween


def _phrases(path):
    rows = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(rows, list):
        raise ValueError("Expected an array of timed words or phrases")
    groups = []
    for row in rows:
        start, end = float(row["startMs"]), float(row["endMs"])
        words = row["text"].split()
        if not words or end <= 0 or start >= 1000 * FRAMES / FPS:
            continue
        if end <= start or (groups and start < groups[-1][0]):
            raise ValueError("Check caption order and durations")
        if groups:
            a, b, prev = groups[-1]
            if (start - b <= 220 and len(prev + words) <= 3
                    and len(" ".join(prev + words)) <= 14):
                groups[-1] = (a, max(b, end), prev + words)
                continue
        groups.append((start, end, words))
    if not groups:
        raise ValueError("No captions fall inside the edit")
    for i, (start, end, words) in enumerate(groups):
        # A short visual pickup gives the first line the opening frame.
        first = 0 if i == 0 and start <= 500 else max(0, round(start * FPS / 1000))
        following = (round(groups[i+1][0] * FPS / 1000)
                     if i + 1 < len(groups) else FRAMES)
        stop = min(FRAMES, following, ceil(end * FPS / 1000) + 2)
        if first < stop:
            yield first, stop, words


def _line(words, portrait, study):
    line = " ".join(words)
    if portrait and len(words) > 1 and len(line) > 8:
        splits = [(" ".join(words[:i]), " ".join(words[i:])) for i in range(1, len(words))]
        line = "\n".join(min(splits, key=lambda pair: max(map(len, pair))))
    return line.upper() if study == "impact" else line


def _ink(name, rgb):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    ink = tree.nodes.new("ShaderNodeEmission")
    ink.inputs["Color"].default_value = mat.diffuse_color
    ink.location.x = -240
    tree.links.new(ink.outputs[0], out.inputs["Surface"])
    return mat


def _lettering(collection, name, line, font, inks):
    data = bpy.data.curves.new(name, "FONT")
    if font:
        data.font = font
    data.body = line
    data.align_x = data.align_y = "CENTER"
    data.space_line = .86
    data.space_character = .97
    face = bpy.data.objects.new(name, data)
    face.rotation_mode = "QUATERNION"
    edge = bpy.data.objects.new(name + " • edge", data.copy())
    edge.parent = face
    edge.location = (.013, -.018, -.002)
    for obj, mat in zip((face, edge), inks):
        obj.data.materials.append(mat)
        collection.objects.link(obj)
        # Visible to the lens only, never reflected in the phone or the eye.
        for ray in ("diffuse", "glossy", "transmission", "volume_scatter", "shadow"):
            setattr(obj, "visible_" + ray, False)
    return face, edge


def _window(obj, start, stop):
    # Frame offsets are zero-based, Blender frame numbers start at one.
    for frame, hidden in ((start, True), (start + 1, False), (stop + 1, True)):
        obj.hide_render = obj.hide_viewport = hidden
        obj.keyframe_insert(data_path="hide_render", frame=frame)
        obj.keyframe_insert(data_path="hide_viewport", frame=frame)


def _place(scene, face, size, center, study, f, start, stop, portrait):
    cam = scene.camera
    origin = cam.matrix_world.translation
    rot = cam.matrix_world.to_quaternion()
    corners = cam.data.view_frame(scene=scene)
    w, h = (2 * max(abs(p[i] / p.z) for p in corners) for i in (0, 1))
    index = shot(study, f)[0]
    outside = index < 2
    entry = 1 - tween(f, start, start + 7, "snapSettle")
    exit_ = tween(f, stop - 5, stop, "accelExit")
    travel = (f - start) / (stop - start)
    sign = -1 if study == "ink" else 1
    x = sign * (.029 * (travel - .5) - .025 * entry + .025 * exit_)
    y = (.332 if portrait else .345) + .012 * (exit_ - entry)
    if outside:
        # Clear the rear of the taller bamboo hopper during the approach.
        distance = cam.data.dof.focus_distance + 3.2
        tilt = {"impact": 1.5, "matchcut": 0, "ink": -1.9, "capture": 0}[study]
        pose = rot @ Euler((0, 0, radians(tilt))).to_quaternion()
        width, height = .72, .177 if portrait else .163
        if index == 1:
            # Leave the right-hand hopper and the near edge of the roof clear.
            x -= .095 if portrait else .123
            width, height = (.58, .106) if portrait else (.565, .136)
            if study == "capture":
                # The raised primary tips cross the centre of the frame.
                # Keep the words in the open sky above the near wing.
                entering = tween(f, 33, 48, "softInOut")
                settled = tween(f, 85, 104, "softInOut")
                x = .18*x - .14*entering
                y = (.31 if portrait else .391) - (.067 if portrait else .042)*settled
                width, height = (.48, .091) if portrait else (.44+.09*settled, .094)
            elif portrait:
                # The roof crosses the upper third during the approach.
                y = .335 - .141 * tween(f, 43, 53, "softInOut")
                y += .036 * tween(f, 56, 83, "softInOut")
                x -= .101 * (1 - tween(f, 53, 61, "softInOut"))
                width = .426 + .15 * tween(f, 53, 61, "softInOut")
            else:
                # The near corner sweeps over the final letter before touchdown.
                approach = 1 - tween(f, 43, 55, "softInOut")
                x = -.148 + x * .17
                y += .055 * approach
                width = .54 - .086 * approach
                height -= .048 * approach
    else:
        # Cast the optical ray to the desktop. Paper, phone and hands
        # stay in front of the letters through every change of focus.
        y = .382 + .009 * (exit_ - entry)
        width, height = (.75, .125) if portrait else (.67, .105)
        right = rot @ Vector((1, 0, 0))
        pose = Euler((0, 0, atan2(right.y, right.x))).to_quaternion()
        ray = rot @ Vector((w*x, h*y, -1))
        if ray.z >= 0:
            raise ValueError("The desktop is outside the camera view")
        distance = (.018 - origin.z) / ray.z
    scale = distance * min(width * w / size.x, height * h / size.y)
    scale *= 1 + .046 * entry - .045 * exit_
    # Font alignment uses the baseline and advance widths. Centre the
    # actual glyph bounds, including the overhang of the italic face.
    anchor = origin + rot @ Vector((x*w, y*h, -1)) * distance
    face.location = anchor - (pose @ center) * scale
    face.rotation_quaternion = pose
    face.scale = (scale,) * 3
    for key in ("location", "rotation_quaternion", "scale"):
        face.keyframe_insert(data_path=key, frame=f+1)


def bake(scene, study, caption_path):
    """Run after the cameras are keyed. Omit the file for a text-free proof."""
    if not caption_path:
        return
    phrases = list(_phrases(caption_path))
    portrait = scene.render.resolution_y > scene.render.resolution_x
    family = {"impact": "ariblk.ttf", "matchcut": "arialbd.ttf", "ink": "georgiaz.ttf",
              "capture": "arialbd.ttf"}
    path = Path(environ.get("WINDIR", "C:/Windows")) / "Fonts" / family[study]
    font = bpy.data.fonts.load(str(path), check_existing=True) if path.is_file() else None
    collection = bpy.data.collections.new("09 | Lyrics")
    scene.collection.children.link(collection)
    pine = _ink("Letterpress • pine", (.006, .043, .034))
    ivory = _ink("Letterpress • ivory", (1.45, 1.18, .77))
    current = scene.frame_current
    try:
        for first, stop, words in phrases:
            # Separate objects at edits prevent a motion-blurred leap between sets.
            while first < stop:
                index, offset, length = shot(study, first)
                last = min(stop, first + length - offset)
                # The close wide shot fills the frame with paper. Let the
                # page take over cleanly instead of flashing partial glyphs.
                if index == 3 and not portrait:
                    break
                line = _line(words, portrait and index < 2, study)
                inks = (ivory, pine)
                face, edge = _lettering(collection, f"Words {first+1:03d}", line, font, inks)
                bpy.context.view_layer.update()
                size = face.dimensions.copy()
                center = sum((Vector(v) for v in face.bound_box), Vector((0, 0, 0))) / 8
                if min(size.x, size.y) <= 0:
                    raise ValueError(f"Empty type at frame {first+1}")
                for obj in (face, edge):
                    _window(obj, first, last)
                for f in range(first, last):
                    scene.frame_set(f+1)
                    _place(scene, face, size, center, study, f, first, last, portrait)
                first = last
    finally:
        scene.frame_set(current)
