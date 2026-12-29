"""Editable, front-facing Blender artwork for the observer's glass and laptop.

Call world.group before drawing. Local XY is the display plane. Position anchors
are independent of the measured glyph offsets, so a chart can animate location
and scale directly. Each object owns its geometry and has one material slot.
"""
from functools import lru_cache
from math import cos, pi, sin
from os import environ
from pathlib import Path

import bpy
import world as w


COLORS = {
    "ink": "edf8f7",
    "muted": "a9c2ce",
    "accent": "47e1d3",
    "rule": "34516a",
    "panel": "101c29",
    "night": "08131f",
    "raised": "1a3043",
    "selected": "12383e",
}


def _emission(name, rgb):
    mat = bpy.data.materials.new("HH display | " + name)
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    ink = tree.nodes.new("ShaderNodeEmission")
    ink.inputs["Color"].default_value = mat.diffuse_color
    ink.inputs["Strength"].default_value = 1.
    output = tree.nodes.new("ShaderNodeOutputMaterial")
    output.location.x = 275
    tree.links.new(ink.outputs[0], output.inputs["Surface"])
    return mat, ink


@lru_cache(maxsize=None)
def material(color):
    """Shared, angle-independent screen colour. Copy the material before fading it."""
    code = COLORS.get(color, color).lstrip("#")
    return _emission(code, w.rgb(code))[0]


@lru_cache(maxsize=2)
def _font(bold):
    root = Path(environ.get("WINDIR", "C:/Windows")) / "Fonts"
    choices = ("seguisb.ttf", "segoeui.ttf", "arial.ttf") if bold else (
        "segoeui.ttf", "seguisb.ttf", "arial.ttf")
    for filename in choices:
        path = root / filename
        if path.is_file():
            face = bpy.data.fonts.load(str(path), check_existing=True)
            if face.packed_file:
                raise ValueError("Keep the Windows display font external")
            return face
    raise FileNotFoundError("The display needs an installed Segoe UI or Arial face")


def _attach(parent, name, data, pos, color):
    data.materials.append(material(color) if isinstance(color, str) else color)
    obj = w.obj(name, data, parent=parent, pos=pos)
    # Tiny emissive letters are not independent light sources in the room.
    obj.visible_shadow = obj.visible_diffuse = obj.visible_volume_scatter = False
    return obj


def label(parent, name, text, x, y, z, height, width, color="ink", bold=False, align="LEFT"):
    """Fit one line without stretching. Height and width bound the ink itself."""
    if bpy.data.use_autopack or min(width, height) <= 0 or align not in ("LEFT", "CENTER", "RIGHT"):
        raise ValueError("Check automatic packing, display alignment and the ink rectangle")
    if not text.strip() or "\n" in text:
        raise ValueError("Expected a single nonempty display line")
    data = bpy.data.curves.new(name, "FONT")
    data.body = text
    data.font = _font(bold)
    data.align_x, data.align_y = align, 'CENTER'
    data.size = 1.
    obj = _attach(parent, name, data, (x, y, z), color)
    bpy.context.view_layer.update()
    shape = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    xs, ys, _ = zip(*shape.bound_box)
    dx, dy = max(xs)-min(xs), max(ys)-min(ys)
    if min(dx, dy) <= 0:
        raise ValueError("Display type has no measurable outline")
    size = min(height/dy, width/dx)
    anchor = {"LEFT": min(xs), "RIGHT": max(xs), "CENTER": (min(xs)+max(xs))/2}
    data.size = size
    obj.delta_location = (-size*anchor[align], -size*(min(ys)+max(ys))/2, 0)
    obj["ink_width"], obj["ink_height"] = size*dx, size*dy
    return obj


def _outline(width, height, radius):
    a, b = width/2, height/2
    if not 0 <= radius <= min(a, b) or min(a, b) <= 0:
        raise ValueError("Invalid display rectangle")
    if radius == 0:
        return [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0)]
    points = []
    for side, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(11):
            # A capsule has two coincident tangencies at each rounded end.
            if i == 10 and (a if side % 2 == 0 else b) == radius:
                continue
            angle = (side + i/10) * pi/2
            points.append((sx*(a-radius) + radius*cos(angle),
                           sy*(b-radius) + radius*sin(angle), 0))
    return points


def rect(parent, name, x, y, z, width, height, color="panel", radius=0):
    """Centred XY plane, front normal +Z. Unscaled for subsequent animation."""
    verts = _outline(width, height, radius)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], [tuple(range(len(verts)))])
    mesh.update()
    return _attach(parent, name, mesh, (x, y, z), color)


def capture(parent, image, x, y, z, width):
    """Use every pixel of the packed clean 07 image with square-pixel aspect."""
    if not image or not image.packed_file:
        raise ValueError("Pack the clean 07 capture before opening the phone")
    pixels, lines = image.size
    if lines <= 0 or abs(pixels/lines - 3840/1608) > .005:
        raise ValueError("Expected the full scope image from 07")
    height = width * lines / pixels
    mat, ink = _emission("07 capture", (1, 1, 1))
    tree = mat.node_tree
    sample = tree.nodes.new("ShaderNodeTexImage")
    sample.image = image
    sample.extension = 'EXTEND'
    sample.interpolation = 'Linear'
    sample.location.x = -310
    tex = tree.nodes.new("ShaderNodeUVMap")
    tex.uv_map = "Capture"
    tex.location.x = -555
    tree.links.new(tex.outputs["UV"], sample.inputs["Vector"])
    tree.links.new(sample.outputs["Color"], ink.inputs["Color"])
    photo = rect(parent, "07 | Feeder photograph", x, y, z, width, height, mat)
    uv = photo.data.uv_layers.new(name=tex.uv_map)
    for loop in photo.data.loops:
        p = photo.data.vertices[loop.vertex_index].co
        uv.uv[loop.index].vector = (.5 + p.x/width, .5 + p.y/height)
    photo.data.update()
    photo["source_shot"] = "07"
    return photo
