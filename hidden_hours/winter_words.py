r"""Private Windows placement trial for the end of RobinV2/04.

From the isolated checkout, with $blender set to Blender 5.1.2, run serially.
The first command measures the original and searches without editing any keys.

    $proof = Join-Path $env:USERPROFILE 'Videos\The Hidden Hours\Proof'
    $src = Join-Path $proof 'RobinV2\Shots\04.blend'
    $new = Join-Path $proof 'RobinWordsV1\Shots\04.blend'
    $flags = @('--background','--factory-startup','--disable-autoexec','--python-exit-code','1')
    & $blender @flags $src --python hidden_hours/winter_words.py

Only after a recommendation, repeat with a fresh destination. Stop on error
or KEEP. Reopen the new copy for the measurements and independent inspector.

    & $blender @flags $src --python hidden_hours/winter_words.py -- --out $new
    & $blender @flags $new --python hidden_hours/winter_words.py -- --verify
    & $blender @flags $new --python hidden_hours/inspect_shot.py -- --type-rays 128 --frames 133 136 138 140

Offsets are zero-based. wing_pct weights the covered ink by feather opacity.
wing_hits counts samples at least half hidden by that wing. other_hits checks
the final phrase only. The independent inspector counts geometric
hits on any object. Compare matched private pictures at those offsets and
the cut to unchanged 05/0. Review feather tips, contrast, blur and reading
speed in motion. Keep all projects, images and console output on the PC.
"""
import argparse
from bisect import bisect_left
from dataclasses import dataclass
from itertools import accumulate, product
import json
from math import floor, hypot, sqrt
import os
from pathlib import Path
import sys
from uuid import uuid4

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "film")]
import render
import spatial


SECTIONS = ((1, 16), (36, 46), (68, 76), (134, 141))  # Inclusive Blender frames.
ZERO = (0., 0.)
RAYS = 256
# At 1280 x 536 the near tip is around (508,194) and the upper fan (575,158).
# Follow that rise from the original lower-right corner (516,117). Include a
# straight drop and a slight left step to minimise the cut to the fixed 05.
OFFSETS = tuple((dx, round(dy + .8*dx, 3))
                for dx in (-.01, 0., .015, .03, .05, .07)
                for dy in (-.13, -.145, -.16, -.175, -.19))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def strokes(face, transform):
    """Sample filled, front-facing strokes. Cover large triangles in their interior."""
    mesh = face.to_mesh()
    try:
        mesh.calc_loop_triangles()
        caps = [t for t in mesh.loop_triangles if t.normal.z > .99 and t.area > 0]
        area = list(accumulate(t.area for t in caps))
        require(area, "Missing front surfaces on the active type")
        points = []
        for i in range(RAYS):
            tri = caps[bisect_left(area, (i + .5) * area[-1] / RAYS)]
            a, b, c = (mesh.vertices[j].co for j in tri.vertices)
            # Deterministic barycentric samples avoid counting a broad stem's
            # centroid repeatedly as the wing moves through it.
            r = sqrt(((i + .5) * .754877666) % 1)
            s = ((i + .5) * .569840291) % 1
            points.append(transform @ (a * (1-r) + b * (r*(1-s)) + c * (r*s)))
        return points
    finally:
        face.to_mesh_clear()


def feather_alpha(wing):
    """Read the same packed opacity channel used by the feather material."""
    images = {n.image for slot in wing.material_slots
              for n in slot.material.node_tree.nodes
              if n.type == 'TEX_IMAGE' and n.label == 'barbs'}
    require(len(images) == 1, "Missing wing opacity map")
    image = images.pop()
    w, h = image.size
    require(image.packed_file and image.channels == 4 and w*h, "Check the packed feather map")
    rgba = np.empty(w*h*4, dtype=np.float32)
    image.pixels.foreach_get(rgba)
    alpha = rgba.reshape(h, w, 4)[:, :, 3].copy()

    def sample(uv):
        # Blender image rows start at the bottom. Bilinear repeat at pixel centres.
        x, y = uv.x*w - .5, uv.y*h - .5
        i, j = floor(x), floor(y)
        u, v = x-i, y-j
        lo, hi = alpha[j % h], alpha[(j+1) % h]
        return float((1-v) * ((1-u)*lo[i % w] + u*lo[(i+1) % w]) +
                     v * ((1-u)*hi[i % w] + u*hi[(i+1) % w]))

    return sample


def wing_rays(wing, view, alpha):
    """One evaluated wing BVH per picture, shared by every translation."""
    mesh = wing.data
    mesh.calc_loop_triangles()
    local = view @ wing.matrix_world
    verts = [local @ v.co for v in mesh.vertices]
    tris = mesh.loop_triangles
    # The armature deforms positions only. Original UVs are available even
    # when background evaluation drops an unused viewport data layer.
    source = wing.original.data
    require(len(source.loops) == len(mesh.loops), "Unexpected change to wing topology")
    uv = source.uv_layers["UVMap.001"].uv
    tree = BVHTree.FromPolygons(verts, [tuple(t.vertices) for t in tris], all_triangles=True)

    def trace(direction, limit):
        # A feather card can be clear. Accumulate the opacity of overlapping
        # vanes up to the glyph, stopping once the stack is effectively opaque.
        start = Vector((0, 0, 0))
        transmission = 1.
        for _ in range(64):
            hit, _, index, distance = tree.ray_cast(start, direction, limit)
            if hit is None:
                break
            tri = tris[index]
            coords = [Vector(uv[k].vector).to_3d() for k in tri.loops]
            texel = barycentric_transform(hit, *(verts[k] for k in tri.vertices), *coords)
            transmission *= 1 - alpha(texel)
            limit -= distance + .00001
            if transmission < .005 or limit <= 0:
                break
            start = hit + direction * .00001
        return 1 - transmission

    return trace


@dataclass
class Reading:
    offset: int
    coverage: float
    hits: int
    other: int | None
    margin: float
    gap: float
    ink: float
    clear: bool
    location: Vector

    def report(self, label):
        print(label, self.offset, "wing_pct", round(100*self.coverage, 2), "wing_hits", self.hits,
              "other_hits", self.other, "margin", round(self.margin, 4),
              "focus_gap", round(self.gap, 5), "ink_px", round(self.ink, 1),
              "clear", self.clear, flush=True)


def picture(scene, obj, bird, alpha, offsets, confirm):
    """Use camera-space translations at the original depth, including lens changes."""
    graph = bpy.context.evaluated_depsgraph_get()
    camera = scene.camera
    view = camera.matrix_world.normalized().inverted()
    rotate = camera.matrix_world.to_quaternion()
    origin = camera.matrix_world.translation
    x0, y0, w, h = spatial._gate(camera, scene)
    focus, _, _ = spatial._depth(camera, w, False)
    face = obj.evaluated_get(graph)
    transform = view @ face.matrix_world
    corners = [transform @ Vector(p) for p in face.bound_box]
    depth = -sum(p.z for p in corners) / len(corners)
    gap = -max(p.z for p in corners) - focus
    require(gap > 0 and -min(p.z for p in corners) < camera.data.clip_end,
            "The original lettering is outside its depth range")
    points = strokes(face, transform)
    wing = scene.objects["robin_wings"]
    trace = wing_rays(wing.evaluated_get(graph), view, alpha)

    def box(points):
        xs, ys = zip(*[((-p.x/p.z-x0)/w, (-p.y/p.z-y0)/h) for p in points])
        return min(xs), min(ys), max(xs), max(ys)

    # Guard the head including the bill, and both legs from cuff to toe.
    def landmarks(names):
        return [view @ scene.objects[name].matrix_world.translation for name in names]

    rig = scene.objects[bird["rig"]].evaluated_get(graph)
    head = landmarks(bird["eyes"] + [bird["bill"]])
    head.append(view @ rig.matrix_world @ rig.pose.bones["Head"].head)
    legs = landmarks(bird["feet"] + bird["sockets"])
    protected = []
    for pivots, radius in ((head, .23), (legs, .21)):
        protected.append(box(p + Vector((x, y, z)) for p in pivots
                             for x, y, z in product((-radius, radius), repeat=3)))

    for dx, dy in offsets:
        shift = Vector((dx*w*depth, dy*h*depth, 0))
        left, bottom, right, top = box(p + shift for p in corners)
        margin = min(left, bottom, 1-right, 1-top)
        ink = (top-bottom)*1608 / obj["voice_lines"]
        clear = all(right < x0 or left > x1 or top < y0 or bottom > y1
                    for x0, y0, x1, y1 in protected)
        if (dx, dy) != ZERO and (not clear or margin < .05):
            continue
        covered, hits = 0., 0
        # Earlier phrases only need wing measurements. Check every ray for
        # all other obstructions on the eight frames eligible for movement.
        other = 0 if confirm and scene.frame_current >= SECTIONS[-1][0] else None
        for p in points:
            ray = p + shift
            direction = ray.normalized()
            limit = ray.length * .99999
            opacity = trace(direction, limit)
            if confirm and (opacity or other is not None):
                # Confirm the first object against the whole scene. A body,
                # cabinet or snowflake cannot count towards wing coverage.
                hit, _, _, _, front, _ = scene.ray_cast(
                    graph, origin, rotate @ direction, distance=limit)
                if not hit or front.original != wing:
                    if (other is not None and hit and front.original != obj
                            and front.visible_camera and not front.hide_render):
                        other += 1
                    continue
            covered += opacity
            hits += opacity >= .5
        yield (dx, dy), Reading(scene.frame_current-1, covered/RAYS, hits, other,
                                margin, gap, ink, clear, obj.location + rotate @ shift)


def measure(scene, sections, bird, alpha, offsets, confirm=True):
    trials = {key: [] for key in offsets}
    for obj in sections:
        for frame in range(obj["first_frame"], obj["last_frame"]+1):
            scene.frame_set(frame)
            require(not obj.hide_viewport and not obj.hide_render, "Unexpected hidden type")
            for key, reading in picture(scene, obj, bird, alpha, offsets, confirm):
                trials[key].append(reading)
    return trials


def cut_jump(offset):
    """Approximate change to the next shot at the measured 1600 x 670 gate."""
    dx, dy = offset
    return -33 - dx*1600, -75 - dy*670  # Positive Y is up.


def rank(offset, rows):
    """Prefer a small continuous crossing, with no one-picture spike or heavy cover."""
    if len(rows) != 8 or any(not r.clear or r.margin < .05 or (r.other or 0) > .02*RAYS
                             or not 0 <= r.coverage <= .10 for r in rows):
        return None
    good = [r.coverage >= .03 and r.hits > 0 for r in rows]
    if not any(a and b for a, b in zip(good, good[1:])):
        return None
    peak = max(r.coverage for r in rows)
    # Prefer keeping the handoff within the original reading distance.
    # Among moves within roughly a letter stroke, prefer the quieter peak.
    jump = hypot(*cut_jump(offset))
    return (jump <= hypot(*cut_jump(ZERO)), -round(jump/8), any(good[-3:]),
            min(4, sum(good)), -abs(peak-.06), -jump)


def choices(trials):
    scored = [(score, key) for key, rows in trials.items()
              if (score := rank(key, rows)) is not None]
    return [key for _, key in sorted(scored, reverse=True)]


def save_copy(dest):
    # Write alongside the destination for correct relative font paths. Windows
    # rename fails if the destination appeared while Blender was saving.
    dest.parent.mkdir(parents=True, exist_ok=True)
    stage = dest.with_name(uuid4().hex + ".blend")
    try:
        result = bpy.ops.wm.save_as_mainfile(filepath=str(stage), copy=True,
                                             relative_remap=True, compress=True)
        require('FINISHED' in result, "The placement copy could not be saved")
        os.rename(stage, dest)
    finally:
        stage.unlink(missing_ok=True)


def run(scene, out, verify):
    source = Path(bpy.data.filepath).resolve()
    require(os.name == "nt" and bpy.app.background and bpy.data.is_saved
            and not source.is_relative_to(HERE.parent) and not bpy.data.use_autopack,
            "Open the saved private project in Windows background Blender")
    ctx = render.shot(scene)
    require((ctx.id, ctx.start, ctx.n) == ("04", 434, 141) and scene.get("HH private words")
            and scene.camera.data.type == 'PERSP', "Expected the private MapV1 flight")
    if not verify:
        require(source.match("RobinV2/Shots/04.blend"),
                "Search only the original RobinV2 flight")
    if out:
        out = out.resolve()
        require(out.match("Shots/04.blend") and out.parents[2] == source.parents[2]
                and out.parents[1] != source.parents[1] and not out.is_relative_to(HERE.parent)
                and not out.exists(), "Use a fresh private proof destination")

    sections = sorted((o for o in scene.objects if o.type == 'FONT' and "voice_lines" in o),
                      key=lambda o: o["first_frame"])
    require(tuple((o["first_frame"], o["last_frame"]) for o in sections) == SECTIONS,
            "Unexpected phrase timing")
    target = sections[-1]
    require(not target.parent and not target.constraints, "Expected unparented type")
    for obj in sections:
        font = obj.data.font
        require(not font.packed_file and Path(bpy.path.abspath(font.filepath)).is_file(),
                "The original external font is required")
    bird = json.loads(scene["HH bird"])
    wing = scene.objects.get("robin_wings")
    require(wing and wing.name in bird["meshes"] and wing.get("Imported robin")
            and wing.visible_camera and not wing.hide_render, "Expected the supplied wing")
    alpha = feather_alpha(wing)

    print("MapV1 04, samples per picture", RAYS, flush=True)
    original = measure(scene, sections, bird, alpha, (ZERO,))[ZERO]
    for row in original:
        row.report("VERIFY" if verify else "BASE")
    last = original[-8:]
    if verify:
        require(rank(ZERO, last) is not None, "Reopened copy misses the wing or readability target")
        print("Verified", len(original), "active pictures,", RAYS, "samples per picture")
        return
    if rank(ZERO, last) is not None:
        print("KEEP existing overlap")
        return

    # Shortlist on the deformed wing only. Limit full scene queries to three
    # candidates. The original transformations remain untouched during search.
    fast = measure(scene, [target], bird, alpha, OFFSETS, confirm=False)
    shortlist = choices(fast)[:3]
    print("Gate trials", len(fast), "clear for all eight pictures",
          sum(len(rows) == 8 for rows in fast.values()), "shortlisted", len(shortlist), flush=True)
    if shortlist:
        trials = measure(scene, [target], bird, alpha, shortlist)
        shortlist = choices(trials)
    if not shortlist:
        print("KEEP no safe sustained wing crossing")
        return
    best = shortlist[0]
    rows = trials[best]
    print("PROPOSE gate dx dy", *best, "estimated cut px",
          *(round(v, 1) for v in cut_jump(best)), flush=True)
    for row in rows:
        row.report("TRIAL")
    if not out:
        return

    # Blender 5.1 can use two slots of the same action for the text object's
    # transform and the text curve's tracking. Exclude every unrelated user.
    action = target.animation_data and target.animation_data.action
    require(action and target.data.users == 1 and not action.use_fake_user,
            "Expected independent location keys")
    owners = bpy.data.user_map(subset={action}).get(action, set())
    expected = {target}
    if target.data.animation_data and target.data.animation_data.action == action:
        expected.add(target.data)
    require(owners == expected and action.users == len(expected),
            "This lettering action belongs to another object or strip")
    for row in rows:
        target.location = row.location
        require(target.keyframe_insert(data_path="location", frame=row.offset+1,
                                       options={'INSERTKEY_REPLACE'}),
                "Missing original location key")
    actual = measure(scene, [target], bird, alpha, (ZERO,))[ZERO]
    require(rank(ZERO, actual) is not None, "Keyed placement failed the wing check")
    for before, planned, after in zip(last, rows, actual):
        # A small tilt changes the projected height during vertical movement
        # even though font size, world scale and focus depth are unchanged.
        require((planned.location-after.location).length < .00005
                and abs(before.gap-after.gap) < .00005
                and abs(after.ink-planned.ink) < .1 and after.ink >= .95*before.ink,
                "The placement changed depth, size or position unexpectedly")
    target["min_margin"] = round(min(r.margin for r in actual), 4)
    target["min_ink_px_per_line"] = round(min(r.ink for r in actual), 1)
    scene.frame_set(1)
    save_copy(out)
    print("SAVED one private 04 copy. Reopen with --verify before screening.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--out", type=Path, help="New private .blend in a separate proof version")
    group.add_argument("--verify", action="store_true", help="Measure the reopened trial only")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    run(bpy.context.scene, args.out, args.verify)
