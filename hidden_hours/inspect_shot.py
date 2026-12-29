"""Reopen a saved shot without executing project scripts. Verify the baked motion."""
import argparse
import json
import math
from pathlib import Path
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"film")]
import camera
import edit
import render


def check(condition, message):
    if not condition:
        raise ValueError(message)


def claw_clearance(foot, graph):
    """Signed distance of the actual deformed vertices to the round support."""
    smallest = float("inf")
    apron = 0
    for obj in foot.children:
        if "digit" not in obj:
            continue
        part = obj.evaluated_get(graph)
        transform = part.matrix_world
        for vertex in part.data.vertices:
            point = transform @ vertex.co
            gap = math.hypot(point.x, point.z+.115)-.115
            smallest = min(smallest, gap)
            if .136 < point.x < .20 and -.45 < point.z < .024:
                apron += 1
    check(math.isfinite(smallest), "No evaluated claws")
    return round(smallest, 6), apron


def sightline(scene, cam, eyes):
    origin = cam.matrix_world.translation.copy()
    eye = min(eyes, key=lambda e: (origin-e.matrix_world.translation).length_squared)
    position = eye.matrix_world.translation
    ray = position-origin
    graph = bpy.context.evaluated_depsgraph_get()
    hit, _, _, _, blocker, _ = scene.ray_cast(graph, origin, ray.normalized(),
                                              distance=ray.length+.055)
    return blocker.name.partition(".")[0] if hit else "miss"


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
        eyes = [scene.objects[n] for n in names["eyes"]]
        sockets = [scene.objects[n] for n in names["sockets"]]
        shins = [next(child for child in foot.children if "socket_z" in child)
                 for foot in feet]
        check(len(feet) == len(wrists) == len(eyes) == len(sockets) == 2,
              "Incomplete Eurasian robin")
        rig = scene.objects[names["rig"]]
        check(rig.type == "ARMATURE" and len(rig.data.bones) == 609, "Wrong robin armature")
        check(rig.animation_data and rig.animation_data.nla_tracks, "Missing source motion")
        check(scene.cycles.transparent_max_bounces >= 64, "Feather transparency too shallow")
        check(sum(bool(image.packed_file) for image in bpy.data.images) >= 5,
              "Check the supplied colour, feather and surface maps")
        check(any("Nestaeric" in item.as_string() for item in bpy.data.texts),
              "Missing source credit")
        check(len(names["meshes"]) == 3, "Missing component of the supplied model")
        for item in names["meshes"]:
            skin = scene.objects[item]
            check(skin.get("Imported robin") and
                  any(m.type == "ARMATURE" and m.object == rig for m in skin.modifiers),
                  f"Check skin weights for {item}")
        subjects = [item for item in root.children_recursive if item.type in {"MESH", "CURVE"}]
        check(all(scene.objects[item] in subjects for item in names["meshes"])
              and root.animation_data, "Missing rig geometry or motion")
        print("Eurasian robin", len(rig.data.bones), "bones, NLA",
              [(s.action.name, round(s.frame_start, 3), round(s.frame_end, 3))
               for t in rig.animation_data.nla_tracks for s in t.strips])
    gaps = []
    voice = []
    if not clean:
        import spatial
    elif any("voice_lines" in obj for obj in scene.objects):
        raise ValueError("Unexpected voice text in clean scene")
    translations, rotations, lenses = [], [], []
    eye_checks, zoom, joint_lengths, joint_errors = {}, [], [], []
    for i in range(ctx.n):
        scene.frame_set(i+1)
        cam = scene.camera
        lenses.append(cam.data.lens)
        if i and i not in ctx.cuts:
            zoom.append((abs(lenses[-1]/lenses[-2]-1), i))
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
            if i % 6 == 0 or i in (*ctx.events.values(), ctx.n-1):
                front = sightline(scene, cam, eyes)
                eye_checks.setdefault(front, []).append(i)
        if ctx.id in {"04", "05"}:
            translations.append(root.matrix_world.translation.copy())
            rotations.append(wrists[0].matrix_world.to_quaternion().copy())
            for foot, socket, shin in zip(feet, sockets, shins):
                length = (foot.matrix_world.translation-socket.matrix_world.translation).length
                check(math.isfinite(length) and .07 < length < .82,
                      f"Leg length {length:.3f} at {i}")
                joint_lengths.append(length)
                end = shin.matrix_world @ Vector((0, 0, shin["socket_z"]))
                error = (socket.matrix_world.translation - end).length
                check(error < .00015, f"Shin gap {error:.6f} at {i}")
                joint_errors.append(error)
        if ctx.id == "05" and i-ctx.contact in {-6, -2, -1, 0, 1, 2, 3, 6, 10, 12}:
            deps = bpy.context.evaluated_depsgraph_get()
            checks = [claw_clearance(foot, deps) for foot in feet]
            print("Rail clearance and apron intersections", i-ctx.contact, checks, flush=True)
            for side, (gap, apron) in enumerate(checks):
                check(gap >= -.0001 and not apron, f"Digit intersection at {i}")
                if i >= ctx.contact+2*side:
                    check(gap < .0005, f"Unseated pad at {i}")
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
    if zoom:
        print("Maximum relative lens step and offset", max(zoom))
    if eye_checks:
        print("Eye sightlines", json.dumps(eye_checks))
    if voice:
        print("Voice pictures", len(voice), "min margin", min(v["margin"] for v in voice),
              "min line pixels", min(v["ink_px"] for v in voice))
    if translations:
        keys = {tuple(round(v, 5) for v in k) for k in translations}
        check(len(keys) > 12, "Flight is static")
        lift = max(q.rotation_difference(rotations[0]).angle for q in rotations)
        check(lift > .15, "Wrist is static")
        print("Unique root positions", len(keys), "wrist change", round(lift, 5))
        print("Leg span", round(min(joint_lengths), 4), round(max(joint_lengths), 4),
              "max socket error", round(max(joint_errors), 7))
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
