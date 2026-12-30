"""Reopen the screened Windows landing and save an independent, verified revision."""
import argparse
import json
import math
import os
from pathlib import Path
import sys
from uuid import uuid4

import bpy

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"film")]
import ankle_finish
import edit
from handoff import fresh, require
import inspect_shot
import render
import roll
import snow_ink


TAG = "HH landing finish"
FOLD = "Robin | Lower shank"
FOLD_GAIN = .13


def fold_finish(scene, check=False):
    """Broaden the glint on rings 2–4 without changing the existing pores or pigment."""
    feet = [scene.objects[n] for n in json.loads(scene["HH bird"])["feet"]]
    shins = [next(o for o in foot.children if "socket_z" in o) for foot in feet]
    original = shins[0].active_material
    require(len(shins) == 2 and all(o.active_material == original and o.data.users == 1
            and len(o.data.materials) == 1 for o in shins), "Check the two shank materials")
    mat = original if check else original.copy()
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf, = [n for n in nodes if n.bl_idname == "ShaderNodeBsdfPrincipled"]
    flow, = [n for n in nodes if n.bl_idname == "ShaderNodeAttribute"
             and n.attribute_name == "Feather coordinates"]
    rough = bsdf.inputs["Roughness"]
    settings = (("From Min", 3.4), ("From Max", 6.1), ("To Min", FOLD_GAIN), ("To Max", 0.))
    if check:
        add = rough.links[0].from_node
        ramp = add.inputs[1].links[0].from_node
        split = ramp.inputs["Value"].links[0].from_node
        require(mat.name == FOLD and mat.users == 2 and add.operation == "ADD"
                and add.inputs[0].links[0].from_node.bl_idname == "ShaderNodeMapRange"
                and ramp.inputs["Value"].links[0].from_socket == split.outputs["X"]
                and split.inputs[0].links[0].from_socket == flow.outputs["Vector"]
                and ramp.interpolation_type == "SMOOTHSTEP"
                and all(abs(ramp.inputs[k].default_value-v) < .00001 for k, v in settings),
                "Check the saved fold material and its two users")
        return

    # The shank's longitudinal grain coordinate is exactly its row number.
    # The original noise graph still supplies the local variation in roughness.
    source = rough.links[0].from_socket
    require(source.node.bl_idname == "ShaderNodeMapRange", "Missing original roughness ramp")
    mat.name = FOLD
    split = nodes.new("ShaderNodeSeparateXYZ")
    split.location = (-880, -850)
    ramp = nodes.new("ShaderNodeMapRange")
    ramp.location = (-640, -850)
    ramp.label = "Fold to plated skin"
    ramp.interpolation_type = "SMOOTHSTEP"
    ramp.clamp = True
    for key, value in settings:
        ramp.inputs[key].default_value = value
    add = nodes.new("ShaderNodeMath")
    add.operation, add.location = "ADD", (-300, -850)
    links.new(flow.outputs["Vector"], split.inputs[0])
    links.new(split.outputs["X"], ramp.inputs["Value"])
    links.new(source, add.inputs[0])
    links.new(ramp.outputs["Result"], add.inputs[1])
    links.new(add.outputs[0], rough)
    for shin in shins:
        shin.data.materials[0] = mat


def original(scene, args, source):
    """Require the reviewed MapV2 camera, including both its words and its motion."""
    ctx = render.shot(scene)
    require((ctx.id, ctx.start, ctx.n, ctx.contact) == ("05", 609, 146, 73)
            and scene["HH private words"] and TAG not in scene,
            "Open the original lettered landing from the two-minute edit")
    clock = edit.read(args.map)
    require(clock == json.loads(scene["HH timeline"]), "Different embedded edit")
    receipt = roll._reviewed_cameras(args, clock)["05"]
    expected = dict(shot=ctx.id, first=ctx.start, frames=ctx.n,
                    source=render.signature(source), recipe=render.signature(HERE/"render.py"),
                    clock=render.signature(HERE/"edit.py"))
    require(all(receipt.get(k) == v for k, v in expected.items()),
            "The original 05 camera or its scripts differ from the screened version")
    return expected["source"]


def controls(scene):
    """Keep the text in memory only. Compare every visible transform at every frame."""
    ctx = render.shot(scene)
    bird = json.loads(scene["HH bird"])
    feet = [scene.objects[name] for name in bird["feet"]]
    require(len(feet) == 2, "Expected two tracked ankle controls")
    names = [bird["root"], bird["rig"], bird["bill"], *bird["eyes"], *bird["wrists"],
             *bird["feet"], *bird["sockets"]]
    tracked = [scene.camera, *(scene.objects[name] for name in names)]
    shapes = []
    for foot in feet:
        shin, = [obj for obj in foot.children if "socket_z" in obj]
        if TAG in scene:
            wrap, = [m for m in shin.modifiers if m.type == 'SHRINKWRAP']
            require(wrap.target and wrap.target.parent == foot and wrap.show_render
                    and wrap.vertex_group in shin.vertex_groups,
                    "Check the saved shank projection and its weight group")
        digits = sorted((obj for obj in foot.children if "digit" in obj), key=lambda o: o.name)
        require(len(digits) == 8, "Each foot needs four toes with matching claws")
        tracked.append(shin)
        shapes.extend(shin.data.shape_keys.key_blocks[k] for k in ("Flex", "Cuff depth"))
        shapes.extend(obj.data.shape_keys.key_blocks["Reach"] for obj in digits)
    letters = sorted((obj for obj in scene.objects if "voice_lines" in obj),
                     key=lambda o: o["first_frame"])
    require(sum(o["first_frame"] == 60 for o in letters) == 1, "Missing snow crossing")
    pages, surfaces = [], []
    for obj in letters:
        font = obj.data.font
        path = Path(bpy.path.abspath(font.filepath)).resolve(strict=True)
        require(not font.packed_file and path.is_file(), "Check the local system font")
        pages.append((obj.name, obj.data.body, path, obj["first_frame"], obj["last_frame"]))
        nodes = obj.active_material.node_tree.nodes
        mix, = [n for n in nodes if n.bl_idname == "ShaderNodeMixShader"]
        ink, = [n for n in nodes if n.bl_idname == "ShaderNodeEmission"]
        surfaces.append((mix.inputs[0], ink.inputs["Strength"]))

    frames, exposure = [], {}
    for frame in range(1, ctx.n+1):
        scene.frame_set(frame)
        camera = scene.camera.data
        values = [camera.lens, camera.dof.focus_distance, camera.dof.aperture_fstop,
                  scene.render.motion_blur_shutter, *(key.value for key in shapes)]
        visible = []
        for obj, (opacity, strength) in zip(letters, surfaces):
            require(obj.hide_render != (obj["first_frame"] <= frame <= obj["last_frame"]),
                    f"Voice visibility changed at frame {frame}")
            if not obj.hide_render:
                visible.append(obj)
                exposure[ctx.start+frame-1, obj.name] = strength.default_value
                values.extend((obj.data.space_character, opacity.default_value))
        for obj in (*tracked, *visible):
            values.extend(x for row in obj.matrix_world for x in row)
        frames.append(values)
    scene.frame_set(1)
    identity = (scene["HH timeline"], scene["HH bird"], scene["HH private words"],
                tuple(o.name for o in tracked), pages)
    return identity, frames, exposure


def compare(before, after, ink):
    require(before[0] == after[0], "Unexpected edit, bird, type or timing change")
    worst = 0.
    for frame, (a, b) in enumerate(zip(before[1], after[1], strict=True), 1):
        for x, y in zip(a, b, strict=True):
            require(math.isclose(x, y, abs_tol=.00001, rel_tol=1e-7),
                    f"Position, articulation, lens or type changed at local frame {frame}")
            worst = max(worst, abs(x-y))
    start, stop = ink["first_global"], ink["settled_global"]
    require(start == 668 and 673 < stop <= 682 and before[2].keys() == after[2].keys(),
            "Check the snow page and its exposure interval")
    for (picture, name), original_value in before[2].items():
        expected = original_value
        if start <= picture < stop:
            fall = .5 + .5*math.cos(math.pi*(picture-start)/(stop-start))
            expected += fall*(ink["peak_strength"]-original_value)
        require(abs(after[2][picture, name] - expected) < .00001,
                f"Check the saved ivory curve at picture {picture}")
    print("Landing control frames", len(before[1]), "maximum difference", worst, flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--map", type=Path, required=True)
    p.add_argument("--review", type=Path, required=True, help="Original animatic audit")
    p.add_argument("--out", type=Path, required=True, help="New private Shots/05.blend")
    p.add_argument("--soften-folds", action="store_true", help="Local lower-leg finish comparison")
    args = p.parse_args(sys.argv[sys.argv.index("--")+1:])
    source, dest = Path(bpy.data.filepath), args.out
    require(os.name == "nt" and bpy.app.background and not bpy.data.use_autopack
            and source.is_file() and source.name == dest.name == "05.blend"
            and source.parent != dest.parent and not source.resolve().is_relative_to(HERE.parent),
            "Use Windows background Blender and a separate private camera folder")
    fresh(dest, create=True)
    scene = bpy.context.scene
    parent = original(scene, args, source)
    before = controls(scene)
    joints = ankle_finish.apply(scene)
    require(joints["ankles"] == 2 and len(set(joints["objects"])) == 4,
            "Expected one shank and one rear toe per ankle")
    if args.soften_folds:
        fold_finish(scene)
        joints["roughness_rise"] = FOLD_GAIN
    scene.frame_set(1)
    ink = snow_ink.apply(scene)
    scene.frame_set(1)
    receipt = json.dumps(dict(original=parent, joints=joints, ink=ink), allow_nan=False)
    scene[TAG] = receipt

    # A sibling keeps all relative paths valid after the final Windows rename.
    output = dest.parent/"Frames"/"05"
    scene.render.filepath = bpy.path.relpath(str(output)) + "/"
    pending = dest.with_name(f"check-{uuid4().hex}.blend")
    fresh(pending)
    require("FINISHED" in bpy.ops.wm.save_as_mainfile(
        filepath=str(pending), compress=True, copy=True, relative_remap=True),
        "Failed to write the independent copy")
    require("FINISHED" in bpy.ops.wm.open_mainfile(
        filepath=str(pending), use_scripts=False, load_ui=False), "Failed to reopen the copy")
    scene = bpy.context.scene
    require(scene[TAG] == receipt, "Lost the change receipt")
    require(Path(bpy.path.abspath(scene.render.filepath)).resolve() == output,
            "The manual output path should stay beside the new camera")
    if args.soften_folds:
        fold_finish(scene, check=True)
    compare(before, controls(scene), ink)
    inspect_shot.verify(scene, render.shot(scene), clean=False)
    require(render.signature(source) == parent, "The original project changed during review")
    fresh(dest)
    pending.rename(dest)  # On Windows this refuses to replace even a racing writer.
    print("Verified", dest.name, receipt, flush=True)


if __name__ == "__main__":
    main()
