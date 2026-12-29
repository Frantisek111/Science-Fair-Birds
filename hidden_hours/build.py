"""Build a native, editable chapter of The Hidden Hours on Windows."""
import argparse
import json
import os
from pathlib import Path
import sys

import bpy

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"film")]
import camera
import edit
import render
import type_design
import world


def new_scene(ctx, data):
    scene = bpy.context.scene
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    for collection in tuple(bpy.data.collections):
        bpy.data.collections.remove(collection)
    scene.name = f"{ctx.id} | {ctx.label}"
    scene.frame_start, scene.frame_end = 1, ctx.n
    scene.frame_set(1)
    scene["HH timeline"] = json.dumps(data, ensure_ascii=False)
    scene["HH shot"] = ctx.id
    scene["HH global first"] = ctx.start
    scene["HH author"] = edit.AUTHOR
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1/15
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.
    scene.view_settings.gamma = 1.
    render.settings(scene, "master")
    scene.render.filepath = "//Frames/"+ctx.id+"/"
    scene.render.use_motion_blur = True
    for frame, label in sorted(edit.markers(data)):
        if ctx.start <= frame < ctx.start+ctx.n:
            scene.timeline_markers.new(label, frame=frame-ctx.start+1)
    if scene.render.bl_rna.properties["motion_blur_shutter"].is_animatable:
        for i in range(ctx.n):
            scene.render.motion_blur_shutter = render.shutter(ctx, i)
            scene.keyframe_insert(data_path="render.motion_blur_shutter", frame=i+1)
    else:
        scene.render.motion_blur_shutter = .2
    return scene


def exterior(scene, ctx, model):
    import bough
    import feeder
    import winter

    prop = world.feeder()
    cabinet = feeder.make()
    winter.make(ctx, cabinet)
    actor = None
    if ctx.id in edit.BIRD:
        import robin_cast
        actor = robin_cast.make(ctx, model)
    bough.animate(ctx, actor, prop)
    if actor is not None:
        scene["HH bird"] = json.dumps(dict(
            name="Eurasian robin",
            root=actor.root.name,
            rig=actor.rig.name,
            meshes=[o.name for o in actor.meshes],
            eyes=[o.name for o in actor.eyes],
            feet=[o.name for o in actor.feet],
            sockets=[o.name for o in actor.sockets],
            wrists=[o.name for o in actor.wrists],
            bill=actor.bill.name,
        ))
    scene.frame_set(1)
    camera.build(ctx, actor, prop)
    if ctx.id == "12":
        import title
        title.build(ctx)


def _capture(path, data):
    """Use only the delivered gate and the actual marked picture from 07."""
    ctx = edit.scene(data, "07")
    frame = ctx.start+ctx.event("capture")
    if not path or not path.is_file() or path.resolve().is_relative_to(HERE.parent):
        raise ValueError("Select the private clean camera picture for this interior")
    path = path.resolve()
    if path.name != f"{frame:06}.png" or path.parent.name != "07":
        raise ValueError("Use the global capture picture from 07")
    recipe = json.loads((path.parent/"recipe.json").read_text(encoding="utf-8-sig"))
    if (recipe["stage"] != "still" or recipe["shot"] != "07" or
            recipe["first"] != ctx.start or recipe["frames"] != ctx.n or
            (recipe["width"], recipe["height"]) != edit.SIZE or
            recipe["depth"] != 16 or not render.complete(path, recipe)):
        raise ValueError("Make a clean full-size 16-bit still from the marked photo first")
    return path


def _voice(ctx, words):
    # Frame the top of the laptop for any words that actually intersect this
    # camera. Keep the chart large during the unvoiced end of the sequence.
    ctx.voice = []
    if words:
        for phrase in type_design.phrases(words, ctx.fps):
            if phrase.stop-phrase.first >= type_design.MIN_SECONDS*ctx.fps:
                ctx.voice.extend(type_design.sections(ctx, phrase))


def viewport():
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_perspective = 'CAMERA'
                view.overlay.show_overlays = False
                view.shading.color_type = "MATERIAL"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--map", type=Path, required=True)
    p.add_argument("--id", choices=edit.BOARD, required=True)
    p.add_argument("--model", type=Path, help="Local supplied FBX next to its texture files")
    p.add_argument("--photo", type=Path, help="Marked frame in the clean 07 still sequence")
    p.add_argument("--words", type=Path)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args(sys.argv[sys.argv.index("--")+1:])
    dest = args.out.resolve()/(args.id+".blend")
    if os.name != 'nt' or dest.is_relative_to(HERE.parent) or dest.exists():
        p.error("Use a new private destination on the Windows PC")
    if args.words and (not args.words.is_file() or args.words.resolve().is_relative_to(HERE.parent)):
        p.error("Select the approved word intervals or omit --words for a clean test")
    if args.id in edit.BIRD and (
        not args.model or not args.model.is_file() or args.model.suffix.lower() != ".fbx"
        or args.model.resolve().is_relative_to(HERE.parent)
    ):
        p.error("Choose the supplied Eurasian robin FBX in its private Windows folder")
    if bpy.data.filepath:
        p.error("Use a new private Blender factory process per camera")
    render.optix()
    data = edit.read(args.map)
    ctx = edit.scene(data, args.id)
    scene = new_scene(ctx, data)
    _voice(ctx, args.words)
    if ctx.id in edit.OUTDOOR:
        exterior(scene, ctx, args.model)
    else:
        import indoor
        indoor.make(scene, ctx, _capture(args.photo, data))
    scene["HH private words"] = bool(args.words)
    if args.words:
        import spatial
        spatial.bake(ctx, args.words)
    scene.frame_set(1)
    viewport()
    dest.parent.mkdir(parents=True, exist_ok=True)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(dest), compress=True):
        raise RuntimeError("The camera project could not be saved")
    print("Saved", dest.name, ctx.n, "frames, global start", ctx.start,
          "objects", len(scene.objects), "vocal pass", bool(args.words), flush=True)


if __name__ == "__main__":
    main()
