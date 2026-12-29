"""Reopen a saved shot without executing project scripts. Verify the baked motion."""
import argparse
import json
import math
from pathlib import Path
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"film")]
import camera
import edit
import render


def check(condition, message):
    if not condition:
        raise ValueError(message)


def verify(scene, ctx, clean, rays=0, selected=None):
    check(not bpy.data.libraries, "Unexpected external linked library")
    check(scene.render.engine == 'CYCLES' and scene.view_settings.view_transform == 'AgX',
          "Check the camera render profile")
    check((scene.render.resolution_x, scene.render.resolution_y) == edit.SIZE, "Incorrect gate")
    check(bool(scene["HH private words"]) != clean, "Incorrect clean / private project")
    check(not scene.sequence_editor or not scene.sequence_editor.strips, "Camera has edit strips")
    check(not bpy.data.sounds, "The camera should have no mix")
    check(scene.camera.data.animation_data and scene.camera.animation_data.action, "No keyed lens")
    events = set((m.frame-1) for m in scene.timeline_markers)
    check(events == {0, *ctx.cuts, *ctx.events.values()}, "Missing timeline markers")
    subjects = []
    if ctx.id in edit.BIRD:
        names = json.loads(scene["HH bird"])
        root = scene.objects[names["root"]]
        feet = [scene.objects[n] for n in names["feet"]]
        wrists = [scene.objects[n] for n in names["wrists"]]
        check(len(feet) == len(wrists) == len(names["eyes"]) == 2, "Incomplete great tit")
        subjects = [item for item in root.children_recursive if item.type in {"MESH", "CURVE"}]
        check(len(subjects) > 40 and root.animation_data, "Missing rig geometry or motion")
    gaps = []
    voice = []
    if not clean:
        import spatial
    elif any("voice_lines" in obj for obj in scene.objects):
        raise ValueError("Unexpected voice text in clean scene")
    translations, rotations, lenses = [], [], []
    for i in range(ctx.n):
        scene.frame_set(i+1)
        cam = scene.camera
        lenses.append(cam.data.lens)
        check(cam.data.dof.use_dof and cam.data.dof.focus_distance > .02,
              f"Missing depth focus at {i}")
        if not clean:
            samples = rays if selected and i in selected else 0
            for entry in spatial.inspect_frame(scene, rays=samples):
                check(entry["margin"] >= .049, f"Insufficient text clearance at {i}")
                check(entry["focus_gap"] > 0, f"Text in front of focal plane at {i}")
                if samples:
                    print("Voice coverage", json.dumps(entry), flush=True)
                voice.append(entry)
        if camera.full_bird(ctx, i):
            margin = .5-camera._extent(cam, subjects)*cam.data.lens/36
            check(math.isfinite(margin) and margin >= .047, f"Flight crop {margin:.3f} at {i}")
            gaps.append((margin, i))
        if ctx.id in {"04", "05"}:
            translations.append(root.matrix_world.translation.copy())
            rotations.append(wrists[0].matrix_world.to_quaternion().copy())
        if ctx.id == "05" and i == ctx.contact:
            point = feet[0].matrix_world.translation
            position = world_to_camera_view(scene, cam, point)
            check(abs(point.z) < .02 and abs(point.x) < .035, "Near foot misses the bamboo")
            check(position.z > 0 and .09 < position.x < .91 and .09 < position.y < .91,
                  "Near grip is outside the macro camera")
            print("Near ankle", tuple(round(v, 5) for v in point), "projected",
                  tuple(round(v, 4) for v in position))
    if gaps:
        print("Full flight minimum margin and offset", min(gaps))
    if voice:
        print("Voice pictures", len(voice), "min margin", min(v["margin"] for v in voice),
              "min line pixels", min(v["ink_px"] for v in voice))
    if translations:
        keys = {tuple(round(v, 5) for v in k) for k in translations}
        check(len(keys) > 12, "Flight is static")
        lift = max(q.rotation_difference(rotations[0]).angle for q in rotations)
        check(lift > .15, "Wrist is static")
        print("Unique root positions", len(keys), "wrist change", round(lift, 5))
    # Seek non-sequentially to catch stateful expressions and dependencies.
    for i in [ctx.n-1, 0, ctx.contact, ctx.n//4, *ctx.events.values()]:
        scene.frame_set(i+1)
        check(abs(scene.camera.data.lens-lenses[i]) < .001, "Lens drift")
        if translations:
            check((root.matrix_world.translation-translations[i]).length < .0001, "Rig drift")
    print("Verified", ctx.id, ctx.n, "frames,", len(scene.objects),
          "objects, lens range", round(min(lenses), 1), round(max(lenses), 1), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clean", action="store_true")
    parser.add_argument("--type-rays", type=int, default=0)
    parser.add_argument("--frames", type=int, nargs="+", help="Local offsets for ink rays")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    current = bpy.context.scene
    ctx = render.shot(current)
    if args.type_rays < 0 or (args.type_rays and not args.frames):
        parser.error("Provide selected --frames with the nonnegative --type-rays count")
    if args.frames and not 0 <= min(args.frames) <= max(args.frames) < ctx.n:
        parser.error("Select local picture offsets inside this shot")
    verify(current, ctx, args.clean, args.type_rays, args.frames)
