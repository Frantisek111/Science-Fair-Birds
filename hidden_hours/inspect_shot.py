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


def _gate(scene, point, margin, label):
    p = world_to_camera_view(scene, scene.camera, point)
    remaining = min(p.x, 1-p.x, p.y, 1-p.y)
    check(p.z > 0 and remaining >= margin, f"{label} gate {tuple(round(v, 4) for v in p)}")
    return remaining


def _desk(scene, ctx):
    import records
    data = records.validate(json.loads(scene["HH observations"]))
    check(data == records.example(), "Unexpected data in the demonstration")
    photo = bpy.data.images[scene["HH photo"]]
    check(photo.packed_file and tuple(photo.size) == edit.SIZE, "Missing 07 capture")
    desk = {k: scene.objects[n] for k, n in json.loads(scene["HH desk"]).items()}
    if ctx.id in ("08", "09"):
        capture = desk["capture"]
        check(any(n.type == 'TEX_IMAGE' and n.image == photo for s in capture.material_slots
                  for n in s.material.node_tree.nodes), "Wrong phone picture")
    if ctx.id == "11":
        screen = desk["screen"]
        check(screen["HH demonstration"] and list(screen["HH counts"]) == data["counts"],
              "Incorrect on-screen hourly bins")
        visits = [m for m in scene.objects if "visit_id" in m]
        check(len(visits) == len(data["rows"]), "Wrong number of chart marks")
        times = {row["id"]: int(row["time"][:2]) for row in data["rows"]}
        check({m["visit_id"]: m["hour"] for m in visits} == times, "Wrong visit marks")
        check({(m["hour"], m["level"]) for m in visits}
              == {(h, j) for h, n in enumerate(data["counts"]) for j in range(n)},
              "Missing or duplicated stack position")
        labels = {o.data.body for o in scene.objects if o.type == "FONT"}
        check({"Demonstration data", edit.QUESTION, "00", "23"}.issubset(labels),
              "Missing status, question or edge hour")
        print("Demonstration", len(visits), "visits, 24 bins, hold", screen["HH chart hold"])
    print("Capture signature", scene["HH photo hash"])
    return desk


def _desk_frame(scene, ctx, i, desk):
    if ctx.id == "08" and i == ctx.event("tap"):
        gap = (desk["tap_tip"].matrix_world.translation-desk["alert"].matrix_world.translation).length
        check(gap <= .018, f"Finger misses phone target by {gap:.4f}")
        print("Tap gap", round(gap, 6))
    if ctx.id in ("09", "10d") and i == ctx.event("key"):
        top = desk["enter"].matrix_world.translation
        gap = (desk["key_tip"].matrix_world.translation-top).length
        check(abs(top.z-.204) <= .001 and gap <= .018,
              f"Finger misses depressed Enter by {gap:.4f} or incorrect travel {top.z:.4f}")
        print("Enter gap", round(gap, 6))
    if (ctx.id == "08" and i == ctx.n-1) or (ctx.id == "09" and i in (0, 42)):
        handle = desk["phone"].matrix_world
        print("Phone at", i, tuple(round(v, 4) for v in handle.translation),
              tuple(round(v, 4) for v in handle.to_euler()))
        if i == 42:
            check(abs(handle.translation.z-.066) < .003, "Phone did not reach desk")
        else:
            check((handle.translation-Vector((-2.78, -.74, 2.57))).length < .025,
                  "Phone moved at the handoff")
    if ctx.id in ("10d", "11") or (ctx.id == "09" and i >= ctx.cuts[-1]):
        mat = desk["screen"].matrix_world
        return min(_gate(scene, mat @ Vector((x, y, .006)), .025, f"Table {i}")
                   for x in (-2.08, 2.08) for y in (-.82, .82))
    if ctx.id == "08" and i >= ctx.event("tap")+12:
        mat = desk["glass"].matrix_world
        return min(_gate(scene, mat @ Vector((x, y, .006)), .025, f"Phone {i}")
                   for x in (-.478, .478) for y in (-.234, .675))


def _title(scene):
    import spatial

    lines = sorted((o for o in scene.objects if "HH line" in o), key=lambda o: o["HH line"])
    check([o.data.body for o in lines] == [edit.TITLE, edit.END_QUESTION, edit.AUTHOR],
          "Closing title, question or credit differs from approved copy")
    for obj in lines:
        check(not obj.hide_render and not obj.data.font.packed_file, "Check closing type")
        margin = min(_gate(scene, obj.matrix_world @ Vector(v), .05, obj.name)
                     for v in obj.bound_box)
        graph = bpy.context.evaluated_depsgraph_get()
        blocked = spatial._occlusion(scene, graph, obj.evaluated_get(graph), 128)
        print("Closing", obj.name, round(margin, 5), "obstructions", blocked, "/ 128")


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
    desk = _desk(scene, ctx) if ctx.id not in edit.OUTDOOR else None
    panels = []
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
        if desk:
            gap = _desk_frame(scene, ctx, i, desk)
            if gap is not None:
                panels.append((gap, i))
        if ctx.id == "06" and i == ctx.event("bite"):
            from kinematics import SEED
            upper = scene.objects[names["bill"]].matrix_world.translation
            lower = scene.objects[scene["HH lower bill"]].matrix_world.translation
            hull = scene.objects[scene["HH husk"]].matrix_world.translation
            grip = (upper.lerp(lower, .5)-hull).length
            width = (upper-lower).length
            check(grip < .0003 and (hull-Vector(SEED)).length < .0003 and .075 < width < .113,
                  f"Check bill contact {grip:.5f} aperture {width:.4f}")
            print("Bite gap", round(grip, 6), "jaw width", round(width, 5),
                  "margin", round(_gate(scene, hull, .12, "Seed"), 4))
        if ctx.id == "06" and "HH far husk" in scene:
            from kinematics import CRACK
            age = i-ctx.event("bite")
            if 15 <= age and i < ctx.cuts[1]:
                lower = scene.objects[scene["HH lower bill"]].matrix_world.translation
                _gate(scene, lower, .055, f"Lower bill {i}")
            if CRACK <= age and i < ctx.cuts[1]:
                point = min((o.matrix_world.translation for o in eyes),
                            key=lambda v: (v-cam.matrix_world.translation).length_squared)
                _gate(scene, point, .055, f"Feeding eye {i}")
                for field in ("HH husk", "HH far husk", "HH kernel"):
                    obj = scene.objects[scene[field]]
                    for vertex in obj.bound_box:
                        _gate(scene, obj.matrix_world @ Vector(vertex), .024, f"{field} {i}")
        if ctx.id == "07" and i == ctx.event("capture"):
            check((cam.matrix_world.translation-camera.LENS).length < .05, "Moved off sensor")
            point = min((o.matrix_world.translation for o in eyes),
                        key=lambda v: (v-cam.matrix_world.translation).length_squared)
            print("Capture eye", sightline(scene, cam, eyes),
                  "margin", round(_gate(scene, point, .045, "Feeder eye"), 4))
        if ctx.id == "12" and i in (ctx.event("title")+62, ctx.n-1):
            _title(scene)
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
        if camera.full_bird(ctx, i) or (ctx.id == "07" and i >= ctx.cuts[0]):
            margin = .5-camera._extent(cam, subjects)*cam.data.lens/36
            check(math.isfinite(margin) and margin >= .047, f"Flight crop {margin:.3f} at {i}")
            gaps.append((margin, i))
            if i % 6 == 0 or i in (*ctx.events.values(), ctx.n-1):
                front = sightline(scene, cam, eyes)
                eye_checks.setdefault(front, []).append(i)
        if ctx.id in edit.BIRD:
            if ctx.id in {"04", "05", "12"}:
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
    if panels:
        print("Minimum active display margin and offset", min(panels))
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
    if joint_lengths:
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
