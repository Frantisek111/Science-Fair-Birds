"""Editable typography in the final winter landscape."""
from os import environ
from pathlib import Path

import bpy
from mathutils import Vector as V

import camera
import edit
import spatial
import world as w


_LINES = (
    # Text, reveal offset, horizontal centre, vertical centre, gate width,
    # gate height, letter spacing, luminance, font.
    (edit.TITLE, 0, .422, .594, .589, .131, 1.17, 1.75, "seguisb.ttf"),
    (edit.END_QUESTION, 17, .423, .426, .604, .050, 1.012, 1.57, "segoeui.ttf"),
    (edit.AUTHOR, 34, .422, .304, .253, .045, 1.112, 1.06, "segoeui.ttf"),
)


def build(ctx):
    """Keep the original Unicode title, research question and author editable."""
    scene = bpy.context.scene
    cam = scene.camera
    w.group("12 | Winter titles")
    root = Path(environ.get("WINDIR", "C:/Windows"))/"Fonts"
    if bpy.data.use_autopack:
        raise ValueError("Keep the Windows fonts external")
    for j, (body, delay, x, y, width, height, spacing, light, font_name) in enumerate(_LINES):
        begin = ctx.event("title")+delay
        font = bpy.data.fonts.load(str(root/font_name), check_existing=True)
        obj, alpha = spatial._lettering(("Film title", "Research question", "Author")[j],
                                       font, light)
        obj.data.body = body
        obj.data.space_character = spacing
        obj["HH line"] = j
        bpy.context.view_layer.update()
        center, bounds = spatial._bounds(obj)
        dx = 2*max(p.x for p in bounds)
        dy = 2*max(p.y for p in bounds)
        scale = min(width/dx, camera.ASPECT*height/dy)
        spatial._window(obj, begin, ctx.n)
        for i in range(begin, ctx.n):
            scene.frame_set(i+1)
            appear = camera.ease(i, begin-1, begin+19)
            drift = camera.ease(i, begin, ctx.n+10)
            alpha.default_value = appear
            alpha.keyframe_insert(data_path="default_value", frame=i+1)
            # Separate planes give the three lines different travel. Leave
            # the feeder on the right, and real near flakes in front.
            depth = cam.data.dof.focus_distance*(.746+.043*j)
            gate = depth*36./cam.data.lens
            k = scale*gate*(.963+.031*appear+.006*drift)
            target = V(((x-.5-.009*(1-drift))*gate,
                        (y-.5-.036*(1-appear))*gate*camera.ASPECT, -depth))
            rot = cam.matrix_world.to_quaternion()
            obj.location = cam.matrix_world.translation+rot@(target-center*k)
            obj.rotation_quaternion = rot
            obj.scale = (k,)*3
            for name in ("location", "rotation_quaternion", "scale"):
                obj.keyframe_insert(data_path=name, frame=i+1)
    scene.frame_set(1)
