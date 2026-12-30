"""Reopen one short, fully feathered V11 geometry study on the private Windows PC."""
import argparse
from bisect import bisect_right
from dataclasses import replace
from functools import cached_property
import json
import os
from pathlib import Path
import re
import sys
from time import perf_counter

import bpy
from mathutils.bvhtree import BVHTree
import numpy as np

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent))
from v11 import anatomy, bamboo, check_bird as native, cinema, feathers, feet, impact, product, wing
from v11.contract import CAPTURE, CONTACT, LAUNCH, NATIVE, RAIL_TOP, SECOND_CONTACT, Study


GROUPS = {
    "portrait": (411,),
    "launch": (LAUNCH, 501),
    "flight": (574, 608),
    "landing": (681, CONTACT, 683, SECOND_CONTACT, 689, 701, 710),
    "pickup": (833, 834, 835, 836),
    "capture": (CAPTURE,),
}

# A separate choice keeps the original windows intact. Never key the long
# interval between the sitting portrait, launch, recovery and feeder view.
WING_TAIL = {"portrait": (411,), "launch": (480,), "landing": (701, 710, 719),
             "capture": (CAPTURE,)}

_TRANSVERSE = .0001  # mm, on each side of both planes and along their common line
_GAP_ALLOWANCE = .0001  # mm on each bound of a pickup measurement
_BATCH = 1024


def _arguments():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--only", required=True, choices=GROUPS)
    parser.add_argument("--frames", type=int, nargs="+")
    parser.add_argument("--wing-tail", action="store_true",
                        help="Measure the long wing feathers against the moving tail")
    parser.add_argument("--full-keys", action="store_true",
                        help="Key the entire feeding action (792–878) for pickup")
    sampling = parser.add_mutually_exclusive_group()
    sampling.add_argument("--half-frames", dest="steps", action="store_const", const=2,
                          help="Sample native halves between consecutive pickup pictures")
    sampling.add_argument("--quarter-frames", dest="steps", action="store_const", const=4,
                          help="Sample native quarters between consecutive pickup pictures")
    args = _options(parser)
    schedule = WING_TAIL if args.wing_tail else GROUPS
    if args.only not in schedule:
        parser.error("Use portrait, launch, landing or capture with --wing-tail")
    if args.full_keys and args.only != "pickup":
        parser.error("Use --full-keys with pickup only")
    frames = sorted(set(args.frames or schedule[args.only]))
    allowed = range(822, 837) if args.only == "pickup" else schedule[args.only]
    if not set(frames).issubset(allowed):
        parser.error("Select pictures from the chosen group only")
    if args.steps:
        if (args.only != "pickup" or len(frames) < 2
                or frames != list(range(frames[0], frames[-1]+1))):
            parser.error("Half and quarter steps need consecutive pickup pictures")
        # Integer ticks include the final picture. Keep every whole frame an
        # int for native keying, handles and the original JSON frame labels.
        steps = args.steps
        frames = [n/steps if n % steps else n//steps
                  for n in range(steps*frames[0], steps*frames[-1]+1)]
    return (*_paths(parser, args), args.only, frames, args.wing_tail, args.full_keys)


def _options(parser):
    parser.add_argument("--home", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    if "--" not in sys.argv:
        parser.error("Pass options after Blender's -- separator")
    sep = sys.argv.index("--")
    args = parser.parse_args(sys.argv[sep+1:])
    flags = set(sys.argv[:sep])
    if (os.name != "nt" or bpy.app.version[:3] != (5, 1, 2) or bpy.data.filepath
            or not bpy.app.background or not {"--factory-startup", "--disable-autoexec"} <= flags
            or flags & {"-y", "--enable-autoexec"}):
        parser.error("Use a fresh Windows Blender 5.1.2 background process with scripts disabled")
    return args


def _paths(parser, args):
    if not args.home.is_absolute() or args.home.drive.startswith("\\"):
        parser.error("Choose an absolute local film root")
    home = args.home.resolve(strict=True)
    root = home/"Film"/"V11"
    library = root/"Library"
    mapping = home/"Private"/"MapV2"/"edit.json"
    if (home.drive.startswith("\\") or home.is_relative_to(HERE.parent.parent)
            or not library.is_dir() or library.resolve() != library
            or not mapping.is_file() or mapping.resolve() != mapping):
        parser.error("Use the existing private film root outside the checkout")
    out = args.out
    if (out.drive or out.root or len(out.parts) != 2 or out.parts[0] != "Tests"
            or not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_-]{0,63}", out.name)
            or re.fullmatch(r"con|aux|prn|nul|com[0-9]|lpt[0-9]", out.name, re.I)):
        parser.error("Use --out Tests/<new folder> with a short alphanumeric name")
    dest = root/out
    if dest.resolve() != dest or os.path.lexists(dest):
        parser.error("Choose a fresh direct child of Film/V11/Tests")
    dest.mkdir(parents=True, exist_ok=False)
    return library, mapping, dest


def _maps(library):
    maps = {}
    for image in bpy.data.images:
        if not image.users or image.source != 'FILE' or image.packed_file:
            continue
        path = Path(bpy.path.abspath(image.filepath, library=image.library)).resolve(strict=True)
        if not path.is_file() or not path.is_relative_to(library):
            raise ValueError(f"Check linked map {image.name} in the private library")
        stat = path.stat()
        maps[image.name] = (path.relative_to(library).as_posix(), stat.st_size, stat.st_mtime_ns)
    required = {spec[0].casefold() for spec in bamboo.MAPS.values()}
    if not required <= {file.casefold() for file, _, _ in maps.values()}:
        raise ValueError("Missing linked product maps")
    return maps


def _view(group, frame):
    if group == "landing":
        return "feet" if frame <= 689 else "flight"
    return "flight" if group == "launch" else group


def _roster(ctx):
    def meshes(root):
        return sorted(o.name for o in root.children_recursive if o.type == 'MESH')

    p, b, layer = ctx.product, ctx.bird, ctx.frost
    fixed = [layer.crust.name, layer.fixed.name]
    moving = [o.name for o in layer.fragments+layer.slips]
    cabinet = sorted(set(meshes(p.root)) - set(fixed+moving+[p.rail.name]))
    wings = {arm.label: meshes(arm.parts[0])+[arm.label+" | Mantle over scapula"]
             for arm in ctx.plumage.wings}
    wings["Tail"] = meshes(ctx.plumage.tail.root)
    eyes = [next(o.name for o in eye.children if o.name.endswith(" | Iris and cornea"))
            for eye in b.eye_targets]
    pads = [[o.name for o in row] for row in b.contact_surfaces]
    if (len(eyes) != 2 or [len(row) for row in pads] != [5, 5] or len(moving) != 15
            or set(wings) != {"Near", "Far", "Tail"} or min(map(len, wings.values())) < 2
            or not {p.kernel.name, p.lip.name, p.deck.name, p.roof.name} <= set(cabinet)):
        raise ValueError("Check the integrated bird, ice and cabinet mesh groups")
    return dict(cabinet=cabinet, rail=p.rail.name, kernel=p.kernel.name, deck_mm=1000*p.deck_z,
                fixed=fixed, moving=moving, wings=wings, pads=pads, eyes=eyes,
                bill=["Culmen", "Mandible | Gape"])


def _study(library, timeline, group, frames, path, *, cut=None, shutter=0., full_keys=False):
    if "FINISHED" not in bpy.ops.wm.read_factory_settings(use_empty=True):
        raise RuntimeError("Could not initialise an empty study")
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.
    scene.render.fps, scene.render.fps_base = timeline["fps"], 1.
    scene.render.resolution_x, scene.render.resolution_y = NATIVE
    scene.render.resolution_percentage = 100
    scene.render.pixel_aspect_x = scene.render.pixel_aspect_y = 1.
    if cut is not None:
        # Match the entire native track, including its endpoint handles,
        # even when gate.py measures just a single inspection picture.
        scene["Angle"] = cut.name
        scene.render.use_motion_blur = bool(shutter)
        scene.render.motion_blur_shutter = shutter
        first, last, picture = cut.first-1, cut.stop, cut.sample
    elif full_keys:
        # Match check_bird's feeding study, including its initial scene time.
        # Native curves can change between keys near a truncated action end.
        first, last, picture = 792, 878, 834
    else:
        first, last, picture = frames[0]-1, frames[-1]+1, frames[0]
    scene.frame_end, scene.frame_start = last, first
    scene["MapV2"] = native.CLOCK
    scene.frame_set(picture)
    views = [cut.kind] if cut else list(dict.fromkeys(_view(group, frame) for frame in frames))
    ctx = Study(scene, library, "feet" if group == "pickup" else views[0], picture,
                scene.frame_start, scene.frame_end, timeline)
    if group == "pickup" and ctx.event("06", "bite") != 834:
        raise ValueError("Check the pickup window against MapV2")
    ctx.product = product.build(ctx)
    if cut and cut.name == "release":
        from v11 import environment
        ctx.garden = environment.build(ctx)
    ctx.bird = anatomy.build(ctx)
    ctx.plumage = feathers.build(ctx)
    ctx.frost = impact.build(ctx)
    roster = _roster(ctx)
    if group == "pickup":
        roster["deck"] = ctx.product.deck.name
    if cut:
        roster["bird"] = sorted(o.name for o in ctx.bird.collection.objects if o.type == 'MESH')
        # These are values, never live references into the outgoing scene.
        roster["optics"] = {f: cinema.exterior(ctx, f) for f in frames}
    cameras = {}
    for view in views:
        override = None
        if view == "pickup":
            target = (.05, 0., .0052)
            override = cinema.fixed((.013, -.156, .064), target, target, 100, 19)
        setup = replace(ctx, kind="feet" if override else view)
        cameras[view] = cinema.camera(setup, override, sharp=cut is None).name
    scene.camera = scene.objects[cameras[views[0]]]
    scene.frame_set(picture)
    bpy.context.view_layer.update()
    maps, count = _maps(library), len(scene.objects)
    if os.path.lexists(path):
        raise FileExistsError(path.name)
    if "FINISHED" not in bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True):
        raise RuntimeError("Could not save study")
    # All RNA handles from the original build expire here.
    if "FINISHED" not in bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False,
                                                 use_scripts=False):
        raise RuntimeError("Could not reopen study")
    scene = bpy.context.scene
    if (scene.get("MapV2") != native.CLOCK or len(scene.objects) != count
            or (scene.frame_start, scene.frame_end) != (first, last)
            or maps != _maps(library)):
        raise ValueError("Study or linked assets changed on reopening")
    return roster, cameras, maps


class Surface:
    """Evaluated world millimetres. Postpone triangles until a pair needs them."""
    def __init__(self, graph, name):
        self.names = [name]
        self.starts = [0]
        obj = bpy.context.scene.objects[name].evaluated_get(graph)
        if obj.type != 'MESH' or obj.hide_render or not len(obj.data.polygons):
            raise ValueError(f"Expected visible mesh {name}")
        self.mesh = obj.data
        xyz = np.empty(3*len(self.mesh.vertices), dtype=np.float32)
        self.mesh.vertices.foreach_get("co", xyz)
        world = np.asarray(obj.matrix_world, dtype=np.float64)
        self.points = 1000*(xyz.reshape(-1, 3) @ world[:3, :3].T + world[:3, 3])
        if not np.isfinite(self.points).all():
            raise ValueError(f"Invalid surface on {name}")
        self.low, self.high = self.points.min(axis=0), self.points.max(axis=0)

    @cached_property
    def faces(self):
        self.mesh.calc_loop_triangles()
        triangles = self.mesh.loop_triangles
        indices = np.empty(3*len(triangles), dtype=np.int32)
        triangles.foreach_get("vertices", indices)
        return indices.reshape(-1, 3)

    @cached_property
    def tree(self):
        return BVHTree.FromPolygons(self.points.tolist(), self.faces.tolist(), all_triangles=True)

    @classmethod
    def ice(cls, graph, names):
        # A single nearest query sees *all* chips. Keep their local triangle IDs.
        layer = cls.__new__(cls)
        layer.names, layer.starts = names, []
        vertices, triangles = [], []
        offset = count = 0
        for name in names:
            part = cls(graph, name)
            vertices.append(part.points)
            triangles.append(part.faces+offset)
            layer.starts.append(count)
            offset += len(part.points)
            count += len(part.faces)
        layer.points, layer.faces = np.concatenate(vertices), np.concatenate(triangles)
        return layer

    def identify(self, triangle):
        i = bisect_right(self.starts, triangle)-1
        return self.names[i], int(triangle-self.starts[i])


def _plane(one, other):
    """Unnormalised signed heights, with a 0.0001 mm transverse tolerance."""
    v = one[:, 0]
    normal = np.cross(one[:, 1]-v, one[:, 2]-v)
    heights = np.einsum("ijk,ik->ij", other-v[:, None, :], normal)
    eps = _TRANSVERSE*np.linalg.norm(normal, axis=1)
    return heights, (heights.min(axis=1) < -eps) & (heights.max(axis=1) > eps)


def _intersections(a, b, claw=None):
    """Keep the original plane test alongside finite transverse evidence."""
    pairs = a.tree.overlap(b.tree)
    hits = {}
    for start in range(0, len(pairs), _BATCH):
        batch = pairs[start:start+_BATCH]
        cross, spans = _spans(a, b, batch)
        rows = []
        for (i, j), transverse in zip(batch, cross, strict=True):
            target, local = b.identify(j)
            part = "talon" if claw is not None and claw[i] else "surface"
            row = hits.setdefault((target, part), dict(target=target, part=part,
                                                        pairs=0, across=0, finite=0))
            row["pairs"] += 1
            row["across"] += int(transverse)
            key = "crossing" if transverse else "touch"
            if key not in row or (i, local) < row[key]:
                row[key] = (i, local)
            rows.append((row, (i, local)))
        for k, segment, _, _, span in spans:
            row, pair = rows[k]
            row["finite"] += 1
            old = row.get("longest")
            if old is None or (-span, pair) < (-old["span_mm"], old["triangles"]):
                row["longest"] = dict(triangles=pair, span_mm=span, ends_world_mm=segment.tolist(),
                                      world_mm=segment.mean(axis=0).tolist())
    return [hits[key] for key in sorted(hits)]


def _proximity(a, b, claw=None):
    """Bound the shortest triangle separation, including the interiors."""
    distances = np.empty(len(a.points))
    nearest = np.empty(len(a.points), dtype=np.int32)
    for i, point in enumerate(a.points.tolist()):
        _, _, tri, gap = b.tree.find_nearest(point)
        if tri is None:
            raise ValueError(f"Missing nearest face for {a.names[0]}")
        distances[i], nearest[i] = gap, tri
    # Distance to any union of triangles is 1-Lipschitz. From each corner the
    # whole face lies within its longer incident edge. Take the tightest of
    # the three lower bounds per face, then the least across the surface.
    corners = a.points[a.faces]
    edges = np.linalg.norm(corners-np.roll(corners, 1, axis=1), axis=2)
    radii = np.maximum(edges, np.roll(edges, -1, axis=1))
    lows = (distances[a.faces]-radii).max(axis=1)

    def bounds(mask):
        ids = np.unique(a.faces[mask])
        vertex = int(ids[distances[ids].argmin()])
        target, tri = b.identify(nearest[vertex])
        return dict(lower_mm=max(0., float(lows[mask].min())-.0005),
                    upper_mm=float(distances[vertex])+.0005,
                    vertex=vertex, target=target, triangle=tri)

    info = bounds(slice(None))
    if claw is not None:
        info["talon"] = bounds(claw)
    info["tested_overlap"] = info["lower_mm"] == 0.
    info["hits"] = _intersections(a, b, claw) if info["tested_overlap"] else []
    return info


def _talon(surface, digit):
    # W03 uses one continuous mesh. Include the transition from the last
    # scute course to 44 terminal rings and the cap. Fail on stale topology.
    n = len(list(feet._plates(feet._SHIELDS[digit], .0093)))
    if len(surface.points) != (n+44)*feet._SIDES:
        raise ValueError(f"Revisit the claw boundary for {surface.names[0]}")
    return surface.faces.min(axis=1) >= (n-1)*feet._SIDES


def _grip(graph, roster, frame, flags):
    rail = Surface(graph, roster["rail"])
    layers = {k: Surface.ice(graph, roster[k]) for k in ("fixed", "moving")}
    results = []
    for hit, names in zip((CONTACT, SECOND_CONTACT), roster["pads"]):
        for number, name in enumerate(names):
            part = Surface(graph, name)
            claw = _talon(part, number-1) if number else None
            row = dict(name=name, triangles=len(part.faces))
            # The lean sweep also enforces a lip envelope. Preserve the rest
            # of the pose evidence even when a toe exceeds that envelope.
            try:
                gap = 1000*feet._surface_gap(bpy.context.scene.objects[name], graph, RAIL_TOP)
            except ValueError as exc:
                if "clearance envelope" not in str(exc):
                    raise
                flags.append(str(exc))
                row["cylinder_mm"] = None
            else:
                row["cylinder_mm"] = gap
                if (gap < -.005 or (frame < hit and gap <= 0.)
                        or (number == 0 and frame >= hit and abs(gap) > .005)
                        or (number == 0 and frame == 683 and hit == 684 and abs(gap-.925) > .005)):
                    flags.append(f"{name} cylinder gap {gap:.6f} mm")
            row["rail"] = _proximity(part, rail, claw)
            if row["rail"]["hits"]:
                flags.append(f"{name} vs rail")
            for key, layer in layers.items():
                info = row[key] = _proximity(part, layer, claw)
                if info["hits"] or not info["lower_mm"]:
                    flags.append(f"{name} vs {key} ice")
            results.append(row)
    return results


def _dot(x, y):
    return np.einsum("ij,ij->i", x, y)


def _fraction(num, den):
    """Closed segment coordinate. A collapsed edge supplies its first endpoint."""
    t = np.divide(num, den, out=np.zeros_like(num), where=den != 0.)
    return np.clip(t, 0., 1.)[:, None]


def _features(p, q):
    """Closest points and a supporting-plane lower bound for each triangle pair."""
    left, right = p[:, 0].copy(), q[:, 0].copy()
    best = _dot(right-left, right-left)

    def offer(x, y):
        diff = y-x
        d = _dot(diff, diff)
        keep = d < best
        best[keep], left[keep], right[keep] = d[keep], x[keep], y[keep]

    for edges, faces, reverse in ((p, q, False), (q, p, True)):
        base = faces[:, 0]
        u, v = faces[:, 1]-base, faces[:, 2]-base
        normal = np.cross(u, v)
        squared = _dot(normal, normal)
        for i in range(3):
            start = edges[:, i]
            edge = edges[:, i-1]-start
            cut = _fraction(_dot(base-start, normal), _dot(edge, normal))
            # Include vertex projections and edges piercing a face. Clamping
            # keeps the witness on the triangle even outside its footprint.
            for x in (start, start+cut*edge):
                s = _fraction(_dot(np.cross(x-base, v), normal), squared)
                t = _fraction(_dot(np.cross(u, x-base), normal), squared)
                y = base+s*u+np.minimum(t, 1.-s)*v
                if reverse:
                    offer(y, x)
                else:
                    offer(x, y)

    # Nine finite edge pairs include the boundary of each face and all
    # corners. After clipping on the second edge, refit on the first.
    for i in range(3):
        a = p[:, i]
        u = p[:, i-1]-a
        for j in range(3):
            b = q[:, j]
            v, w = q[:, j-1]-b, b-a
            axis = np.cross(u, v)
            s = _fraction(_dot(np.cross(w, v), axis), _dot(axis, axis))
            t = _fraction(_dot(s*u-w, v), _dot(v, v))
            s = _fraction(_dot(w+t*v, u), _dot(u, u))
            offer(a+s*u, b+t*v)

    # Any unit direction gives a valid lower bound from extrema of both
    # projected triangles. This independently checks the feature search,
    # including nearly parallel edges, grazing and degenerate triangles.
    distance = np.sqrt(best)
    axis = (right-left)/np.where(distance > 0., distance, 1.)[:, None]
    high = np.einsum("ijk,ik->ij", p, axis).max(axis=1)
    low = np.einsum("ijk,ik->ij", q, axis).min(axis=1)
    k = int(distance.argmin())
    return float((low-high).min()), float(distance[k]), k, left[k], right[k]


def _bill_point(bill, point):
    """Use the culmen's rigid basis for both tips, including during gape."""
    return (bill[:3, :3].T @ (np.asarray(point)-1000*bill[:3, 3])).tolist()


def _wire_plane(jaw, crest, bill):
    """Bound wire distance below by the gap between horizontal support planes."""
    vertex = int(jaw.points[:, 2].argmin())
    point = jaw.points[vertex]
    height = float(point[2]-crest)
    foot = point.copy()
    foot[2] = crest
    # A vertex attains the lowest Z of a triangle. Its projection onto the
    # infinite plane can fall in a hole or completely outside the wire floor.
    return dict(vertex=vertex, height_mm=height, lower_mm=max(0., height-_GAP_ALLOWANCE),
                jaw_world_mm=point.tolist(), jaw_bill_mm=_bill_point(bill, point),
                jaw_local_mm=[1000*x for x in jaw.mesh.vertices[vertex].co],
                plane_world_mm=foot.tolist(), plane_bill_mm=_bill_point(bill, foot))


def _jaw_surface(jaw, seed, info, bill):
    """Bound the entire jaw against the evaluated kernel, in world millimetres."""
    p, q = jaw.points[jaw.faces], seed.points[seed.faces]
    pl, ph = p.min(axis=1), p.max(axis=1)
    ql, qh = q.min(axis=1), q.max(axis=1)
    # Start with a real pair incident to the coarse witness. Use its actual
    # feature distance, never a rounded BVH reading, to discard distant boxes.
    i = int(np.flatnonzero((jaw.faces == info["vertex"]).any(axis=1))[0])
    j = info["triangle"]
    _, best, _, x, y = _features(p[i:i+1], q[j:j+1])
    allowance = _GAP_ALLOWANCE
    radius = best+allowance
    near = np.flatnonzero(((ph >= seed.low-radius) & (pl <= seed.high+radius)).all(axis=1))
    lower, tested = best, 0
    for start in range(0, len(near), 64):
        source = near[start:start+64]
        for offset in range(0, len(q), 512):
            target = slice(offset, offset+512)
            # A gap on just one axis greater than an existing upper bound
            # excludes that pair. The bound can only shrink. Keep equality.
            radius = best+allowance
            rows, cols = np.nonzero(((ph[source, None] >= ql[target]-radius) &
                                     (pl[source, None] <= qh[target]+radius)).all(axis=2))
            for first in range(0, len(rows), _BATCH):
                block = slice(first, first+_BATCH)
                a, b = source[rows[block]], offset+cols[block]
                bound, gap, k, one, two = _features(p[a], q[b])
                tested += len(a)
                lower = min(lower, bound)
                if (gap, a[k], b[k]) < (best, i, j):
                    best, i, j, x, y = gap, int(a[k]), int(b[k]), one, two

    lo, hi = max(0., lower-allowance), best+allowance
    if not tested or not np.isfinite(lo+hi) or not 0. <= hi-lo <= .001:
        raise ValueError(f"Unresolved {jaw.names[0]} surface gap {lo} to {hi} mm")

    def direction(v):
        v = bill[:3, :3].T @ v
        length = np.linalg.norm(v)
        return (v/length).tolist() if length else None

    for hit in info["hits"]:
        if hit["finite"]:
            witness = hit["longest"]
            witness["bill_mm"] = _bill_point(bill, witness["world_mm"])
    normal = np.cross(p[i, 1]-p[i, 0], p[i, 2]-p[i, 0])
    return dict(lower_mm=lo, upper_mm=hi, triangles=(i, j), pairs=len(p)*len(q),
                tested=tested, jaw_world_mm=x.tolist(), kernel_world_mm=y.tolist(),
                jaw_bill_mm=_bill_point(bill, x), kernel_bill_mm=_bill_point(bill, y),
                jaw_normal_bill=direction(normal),
                toward_kernel_bill=direction(y-x) if lo > 0. else None)


def _pickup(graph, roster, frame, flags):
    name = roster["kernel"]
    seed = Surface(graph, name)
    scene = bpy.context.scene
    kernel = scene.objects[name].evaluated_get(graph)
    transfer = kernel.constraints["Transfer to bill"]
    if (transfer.type != "COPY_TRANSFORMS" or not transfer.target or transfer.mute
            or transfer.target.name != "Tip grip | Kernel" or transfer.mix_mode != "REPLACE"
            or (transfer.owner_space, transfer.target_space) != ("WORLD", "WORLD")):
        raise ValueError("Check the original kernel transfer")
    if scene.frame_current_final != frame:
        raise ValueError(f"Unexpected pickup time at {frame}")
    world = np.asarray(kernel.matrix_world, dtype=np.float64)
    rest = np.asarray(kernel.parent["pickup_rest_m"], dtype=np.float64)
    grip = scene.objects[transfer.target.name].evaluated_get(graph)
    target = np.asarray(grip.matrix_world, dtype=np.float64)
    bill = scene.objects["Culmen"].evaluated_get(graph)
    basis = np.asarray(bill.matrix_world, dtype=np.float64)
    axes = basis[:3, :3]
    if np.linalg.det(axes) <= 0. or not np.allclose(axes.T @ axes, np.eye(3), atol=1.e-6):
        raise ValueError("Check the culmen reference frame")
    crest = float(Surface(graph, roster["deck"]).high[2])
    report = dict(name=name, evaluated=scene.frame_current_final, crest_mm=crest,
                  deck_mm=float(seed.low[2]-roster["deck_mm"]),
                  rest_error_mm=float(1000*np.linalg.norm(world[:3, 3]-rest)),
                  grip_error_mm=float(1000*np.linalg.norm(world[:3, 3]-target[:3, 3])),
                  rest_basis_error=float(np.max(np.abs(world[:3, :3]-np.eye(3)))),
                  grip_basis_error=float(np.max(np.abs(world[:3, :3]-target[:3, :3]))),
                  influence=transfer.influence, jaws={})
    if abs(crest-roster["deck_mm"]) > _GAP_ALLOWANCE:
        flags.append("Check evaluated wire crest against nominal deck")
    # Between 833 and 834 the native curve can blend coincident rest and grip poses.
    if (not 0. <= report["influence"] <= 1.
            or (not 833 < frame < 834 and abs(report["influence"]-float(frame >= 834)) > .00001)
            or (frame <= 835 and (report["rest_error_mm"] > .003 or report["rest_basis_error"] > .00003))
            or (frame >= 833 and (report["grip_error_mm"] > .003 or report["grip_basis_error"] > .00003))
            or (frame <= 835 and abs(report["deck_mm"]) > .005)
            or report["deck_mm"] < -.005
            or (frame == 836 and report["deck_mm"] <= .005)):
        flags.append("Check deck clearance and attachment")
    for jaw in roster["bill"]:
        part = Surface(graph, jaw)
        info = report["jaws"][jaw] = _proximity(part, seed)
        gap = info["surface"] = _jaw_surface(part, seed, info, basis)
        plane = info["wire_plane"] = _wire_plane(part, crest, basis)
        if not plane["lower_mm"]:
            flags.append(f"Check {jaw} against individual wires at the crest plane")
        # Preserve the coarse review labels. Classify seating separately using
        # the refined interval and actual clipped segments on this same pose.
        if info["hits"] or not info["lower_mm"]:
            flags.append(f"{jaw} vs kernel")
        elif frame >= 834:
            flags.append(f"{jaw} separated from kernel by at least {info['lower_mm']:.5f} mm")
        if any(hit["finite"] for hit in info["hits"]):
            info["kernel_state"] = "finite_crossing"
            flags.append(f"{jaw} crosses the kernel surface")
        elif info["hits"] or not gap["lower_mm"]:
            info["kernel_state"] = "unresolved"
        elif frame < 833:
            info["kernel_state"] = "approach_clear"
        elif gap["lower_mm"] >= .002 and gap["upper_mm"] <= .008:
            info["kernel_state"] = "hold_target"
        else:
            info["kernel_state"] = "hold_review"
            flags.append(f"Check {jaw} against the 0.002–0.008 mm hold interval")
        if frame >= 833 and gap["lower_mm"] > .010:
            flags.append(f"{jaw} surface gap exceeds 0.010 mm")
    return report


def _box_gaps(part, low, high):
    delta = np.maximum(0., np.maximum(low-part.high, part.low-high))
    return np.linalg.norm(delta, axis=1)


class VaneSurface(Surface):
    """Same evaluated vertices and loop triangles, in thorax millimetres."""
    def __init__(self, source, inverse):
        self.names, self.starts = source.names, source.starts
        self.mesh, self.faces = source.mesh, source.faces
        self.points = source.points @ inverse[:3, :3].T + 1000*inverse[:3, 3]
        self.low, self.high = self.points.min(axis=0), self.points.max(axis=0)
        obj = bpy.context.scene.objects[self.names[0]]
        # Only the station label comes from the rest mesh. As in gate.py,
        # shape keys preserve vertex indices across both moving surfaces.
        data = obj.data.attributes["Barb field"]
        keys = obj.data.shape_keys
        if (obj.modifiers or data.domain != 'POINT' or len(data.data) != len(self.points)
                or not obj.animation_data or not keys or not keys.animation_data
                or "Load at tip" not in keys.key_blocks
                or (" | Rectrix " not in obj.name and "Flank camber" not in keys.key_blocks)):
            raise ValueError(f"Check the moving vane topology of {obj.name}")
        field = np.empty(3*len(self.points), dtype=np.float32)
        data.data.foreach_get("vector", field)
        station, width, _ = field.reshape(-1, 3).T
        length = obj["Vane length mm"]
        self.tip = length - station.astype(np.float64)/11.7
        if (not np.isfinite(field).all() or not np.isfinite(self.points).all()
                or not 0. < length < 100. or abs(self.tip.min()) > .0001
                or abs(self.tip.max()-length) > .0001):
            raise ValueError(f"Check shaft stations on {obj.name}")
        self.tip = self.tip.clip(0., length)
        # vane.form spans two shaft stations. Stem faces have u=0, loose
        # strips each have one station, and the final web column has |u|>=.96.
        u = width[self.faces]/1.8
        self.region = np.full(len(self.faces), "web", dtype="U5")
        self.region[u.min(axis=1) >= .96] = "rim"
        self.region[np.ptp(station[self.faces], axis=1) == 0.] = "barb"
        self.region[u.max(axis=1) == 0.] = "shaft"
        if set(self.region) != {"web", "rim", "shaft", "barb"}:
            raise ValueError(f"Revisit the long feather components on {obj.name}")


def _sections(xyz, heights, tip):
    """Cut each straddling triangle on the other plane, interpolating station too."""
    positive = heights > 0.
    row, i = np.nonzero(positive != np.roll(positive, -1, axis=1))
    j = (i+1) % 3
    h = heights[row, i]
    t = h/(h-heights[row, j])
    start = xyz[row, i]
    ends = start + t[:, None]*(xyz[row, j]-start)
    if tip is None:
        return ends.reshape(-1, 2, 3), None
    mm = tip[row, i] + t*(tip[row, j]-tip[row, i])
    return ends.reshape(-1, 2, 3), mm.reshape(-1, 2)


def _spans(a, b, pairs, *, stations=False):
    """Return all plane flags and the clipped overlap of the two finite sections."""
    left, right = np.asarray(pairs).T
    f, g = a.faces[left], b.faces[right]
    p, q = a.points[f], b.points[g]
    hq, crosses_p = _plane(p, q)
    hp, crosses_q = _plane(q, p)
    cross = crosses_p & crosses_q
    ids = np.flatnonzero(cross)
    if not len(ids):
        return cross, ()
    one = _sections(p[ids], hp[ids], a.tip[f[ids]] if stations else None)
    two = _sections(q[ids], hq[ids], b.tip[g[ids]] if stations else None)
    return cross, _clip_sections(ids, *one, *two)


def _clip_sections(ids, wing_xyz, wing_mm, tail_xyz, tail_mm):
    """A shared corner has zero length. Only feather sections carry tip stations."""
    origin = wing_xyz[:, 0]
    axis = wing_xyz[:, 1]-origin
    length = np.linalg.norm(axis, axis=1)
    if not np.all(length > 0.):
        raise ValueError("Degenerate surface section")
    axis /= length[:, None]
    tail = np.einsum("ijk,ik->ij", tail_xyz-origin[:, None, :], axis)
    lo = np.maximum(0., tail.min(axis=1))
    hi = np.minimum(length, tail.max(axis=1))
    for k in np.flatnonzero(hi-lo > _TRANSVERSE):
        # Only process positive-length intersections returned by the BVHs.
        distance = np.array([lo[k], hi[k]])
        segment = origin[k] + distance[:, None]*axis[k]
        if wing_mm is None:
            yield ids[k], segment, None, None, float(hi[k]-lo[k])
            continue
        w0, w1 = wing_mm[k]
        t0, t1 = tail_mm[k]
        x0, x1 = tail[k]
        yield (ids[k], segment, w0+(w1-w0)*distance/length[k],
               t0+(t1-t0)*(distance-x0)/(x1-x0), float(hi[k]-lo[k]))


def _vane_hits(a, b, world):
    pairs = sorted(a.tree.overlap(b.tree))
    if not pairs:
        return []
    groups, rows = {}, []
    planes, spans = _spans(a, b, pairs, stations=True)
    for (i, j), plane in zip(pairs, planes, strict=True):
        key = str(a.region[i]), str(b.region[j])
        row = groups.setdefault(key, dict(wing=key[0], tail=key[1], pairs=0, plane_pairs=0, across=0,
                                          distal_30=0))
        row["pairs"] += 1
        row["plane_pairs"] += int(plane)
        rows.append(row)
    crossed = set()
    for k, segment, remex, rectrix, span in spans:
        crossed.add(k)
        row = rows[k]
        row["across"] += 1
        near = int(remex.argmin())
        if remex[near] <= 30.:
            row["distal_30"] += 1
            if "distal" not in row or remex[near] < row["distal"]["wing_tip_mm"]:
                row["distal"] = dict(triangles=pairs[k], body_mm=segment[near].tolist(),
                                     wing_tip_mm=float(remex[near]), tail_tip_mm=float(rectrix[near]))
        for field, values in (("body_x_mm", segment[:, 0]), ("wing_tip_mm", remex),
                              ("tail_tip_mm", rectrix)):
            lo, hi = row.get(field, (np.inf, -np.inf))
            row[field] = (min(lo, float(values.min())), max(hi, float(values.max())))
        # The midpoint of the common segment lies on both triangles.
        if "crossing" not in row or span > row["crossing"]["span_mm"]:
            row["crossing"] = dict(triangles=pairs[k], span_mm=span,
                                   body_mm=segment.mean(axis=0).tolist(),
                                   wing_tip_mm=float(remex.mean()), tail_tip_mm=float(rectrix.mean()))
    for k, row in enumerate(rows):
        if k not in crossed:
            row.setdefault("touch", pairs[k])
    for row in groups.values():
        row["finite"] = row["across"]  # Wing-tail already used finite intervals.
        for key in ("crossing", "distal"):
            if key in row:
                body = row[key]["body_mm"]
                row[key]["world_mm"] = (world[:3, :3] @ body + 1000*world[:3, 3]).tolist()
    return [groups[key] for key in sorted(groups)]


def _wing_tail(graph, roster, flags, surfaces):
    """Only independent P/S to rectrix pairs. Keep twelve target BVHs at most."""
    wings = roster["wings"]
    sides = ("Near", "Far")
    names = []
    for side in sides:
        for kind, sizes in (("P", wing.PRIMARY), ("S", wing.SECONDARY)):
            prefix = f"{side} | {kind} "
            found = sorted(n for n in wings[side] if n.startswith(prefix))
            if found != [f"{prefix}{i+1:02d}" for i in range(len(sizes))]:
                raise ValueError(f"Check the {side} {kind} long feathers")
            names.extend(found)
    fan = [f"{side} | Rectrix {i+1}" for side in sides for i in range(len(wing.RECTRIX))]
    if len(names) != 38 or len(fan) != 12 or sorted(fan) != sorted(wings["Tail"]):
        raise ValueError("Check both wings and the twelve tail feathers")
    objects = bpy.context.scene.objects
    body = objects["Thorax | Flight"].evaluated_get(graph)
    root = objects["Pygostyle | Fan"]
    if (not root.animation_data or root.parent != body.original
            or any(objects[n].parent != root for n in fan)):
        raise ValueError("Check the animated fan and its body attachment")
    world = np.asarray(body.matrix_world, dtype=np.float64)
    axes = world[:3, :3]
    if np.linalg.det(axes) <= 0. or not np.allclose(axes.T @ axes, np.eye(3), atol=1.e-6):
        raise ValueError("Check the orientation and scale of the thorax")
    inverse = np.linalg.inv(world)

    def blade(name):
        # Retain just the world surfaces for the original cabinet and gate checks.
        surfaces[name] = Surface(graph, name)
        return VaneSurface(surfaces[name], inverse)

    tail = [blade(n) for n in fan]
    low, high = np.stack([r.low for r in tail]), np.stack([r.high for r in tail])
    report = dict(pairs=0, profile_boxes=0, separated_y=0, tested=[], overlaps=0,
                  across=0, core_across=0, distal_30=0, core_distal_30=0)
    for name in names:
        part = blade(name)
        gaps = _box_gaps(part, low, high)
        # The XZ side profile loses lateral separation. Count those apparent
        # overlaps independently from evidence on the actual 3D surfaces.
        profile = ((high >= part.low) & (low <= part.high))[:, [0, 2]].all(axis=1)
        report["pairs"] += len(tail)
        report["profile_boxes"] += int(profile.sum())
        report["separated_y"] += int((profile & (gaps > .001)).sum())
        for i in np.flatnonzero(gaps <= .001):
            hits = _vane_hits(part, tail[i], world)
            report["tested"].append(dict(source=name, target=fan[i], hits=hits))
            if not hits:
                continue
            total = sum(h["pairs"] for h in hits)
            across = sum(h["across"] for h in hits)
            inner = [h for h in hits if {h["wing"], h["tail"]} <= {"web", "shaft"}]
            core = sum(h["across"] for h in inner)
            report["overlaps"] += total
            report["across"] += across
            report["core_across"] += core
            report["distal_30"] += sum(h["distal_30"] for h in hits)
            report["core_distal_30"] += sum(h["distal_30"] for h in inner)
            flags.append(f"{name} vs {fan[i]}: {core} core, {across-core} rim or barb, "
                         f"{total-across} unresolved or grazing pairs")
    return report


class Obstacles:
    """Conservative boxes for the whole cabinet. Only build nearby BVHs."""
    def __init__(self, graph, names):
        self.graph, self.names, self.cache = graph, names, {}
        boxes = []
        for name in names:
            obj = bpy.context.scene.objects[name].evaluated_get(graph)
            box = np.asarray(obj.bound_box, dtype=np.float64)
            world = np.asarray(obj.matrix_world, dtype=np.float64)
            if obj.type != 'MESH' or obj.hide_render or np.all(box == -1):
                raise ValueError(f"Missing evaluated bounds on {name}")
            boxes.append(1000*(box @ world[:3, :3].T + world[:3, 3]))
        if not np.isfinite(boxes).all():
            raise ValueError("Invalid obstacle bounds")
        self.low, self.high = np.min(boxes, axis=1), np.max(boxes, axis=1)

    def test(self, part, report, flags):
        src = part.names[0]
        gaps = _box_gaps(part, self.low, self.high)
        i = int(gaps.argmin())
        if "box_mm" not in report or gaps[i] < report["box_mm"]:
            report.update(box_mm=float(gaps[i]), nearest_boxes=[src, self.names[i]])
        report["pairs"] += len(self.names)
        for i in np.flatnonzero(gaps <= .001):
            name = self.names[i]
            if name not in self.cache:
                self.cache[name] = Surface(self.graph, name)
            hits = _intersections(part, self.cache[name])
            report["tested"].append(dict(source=src, target=name, hits=hits))
            if hits:
                flags.append(f"{src} vs {name}")


def _inspect(matrix, camera, parts, flags, obstacles=None, clearance=None, *, witnesses=False):
    """Accumulate the native gate and identify the object nearest each edge."""
    data = camera.data
    bounds = np.full(4, np.inf)
    names = [None]*4
    vertices = [None]*4
    report = dict(vertices=0, clipped_depth=0)
    for part in parts:
        if obstacles:
            for key, group in obstacles.items():
                group.test(part, clearance.setdefault(key, dict(pairs=0, tested=[])), flags)
        if matrix is None:
            continue
        clip = part.points @ matrix[:, :3].T + matrix[:, 3]
        depth = clip[:, 3]
        valid = (depth >= data.clip_start) & (depth <= data.clip_end)
        report["vertices"] += len(depth)
        report["clipped_depth"] += int((~valid).sum())
        if not valid.any():
            continue
        pixels = (clip[valid, :2]/depth[valid, None]*(.5, -.5)+.5)*NATIVE
        margins = np.concatenate((pixels.min(axis=0), NATIVE-pixels.max(axis=0)))
        if witnesses:
            ids = np.concatenate((pixels.argmin(axis=0), pixels.argmax(axis=0)))
            ids = np.flatnonzero(valid)[ids]
        for k in np.flatnonzero(margins < bounds):
            names[k] = part.names[0]
            bounds[k] = margins[k]
            if witnesses:
                vertices[k] = int(ids[k])
    if matrix is None:
        return
    if report["clipped_depth"] or np.any(bounds < 0):
        flags.append(f"Check gate edges {names}, depth clips {report['clipped_depth']}")
    if np.isfinite(bounds).all():
        report.update(margins_px=bounds.tolist(), edge_objects=names)
        if witnesses:
            report["edge_vertices"] = vertices
    return report


def _projection(frame):
    """Read the actual native camera after the requested time has evaluated."""
    scene = bpy.context.scene
    graph = bpy.context.evaluated_depsgraph_get()
    cam = scene.camera.evaluated_get(graph)
    if (cam.data.type != 'PERSP' or not scene.camera.animation_data
            or (scene.render.resolution_x, scene.render.resolution_y) != NATIVE
            or scene.render.pixel_aspect_x != scene.render.pixel_aspect_y):
        raise ValueError(f"Check the saved camera and gate at {frame}")
    projection = cam.calc_matrix_camera(graph, x=NATIVE[0], y=NATIVE[1], scale_x=1., scale_y=1.)
    matrix = np.array(projection @ cam.matrix_world.normalized().inverted(), dtype=np.float64)
    if not np.isfinite(matrix).all():
        raise ValueError(f"Check camera projection at {frame}")
    matrix[:, :3] /= 1000.  # World millimetres to the camera's metre basis.
    return graph, cam, matrix


def _measure(group, frame, roster, cameras, *, wing_tail=False):
    view = _view(group, frame)
    scene = bpy.context.scene
    scene.camera = scene.objects[cameras[view]]
    scene.frame_set(int(frame), subframe=frame-int(frame))
    bpy.context.view_layer.update()
    graph, cam, matrix = _projection(frame)
    flags, gate = [], {}
    row = dict(frame=frame, view=view, camera=cam.name, position_m=list(cam.matrix_world.translation),
               lens_mm=cam.data.lens, focus_m=cam.data.dof.focus_distance, gate=gate, review=flags)

    def project(names):
        parts = (Surface(graph, name) for name in names)
        return _inspect(matrix, cam, parts, flags)

    if view == "feet":
        for names in roster["pads"]:
            gate[names[0]+" digits"] = project(names[1:])
    elif view == "pickup":
        gate["kernel"] = project([roster["kernel"]])
    else:
        for name in roster["eyes"]:
            gate[name] = project([name])
    if view != "feet":
        gate["bill"] = project(roster["bill"])
    surfaces = {}
    if wing_tail:
        row["wing_tail"] = _wing_tail(graph, roster, flags, surfaces)
    if view == "flight" or group == "landing":
        obstacles = {}
        if group in ("landing", "flight"):
            obstacles = dict(rail=Obstacles(graph, [roster["rail"]]),
                             cabinet=Obstacles(graph, roster["cabinet"]))
        for label, names in roster["wings"].items():
            # The macro camera deliberately crops both wings and the tail.
            parts = (surfaces.pop(name, None) or Surface(graph, name) for name in names)
            clearance = {}
            margins = _inspect(matrix if view == "flight" else None, cam, parts, flags,
                               obstacles, clearance)
            if clearance:
                row.setdefault("clearance", {})[label] = clearance
            if view == "flight":
                gate[label] = margins
    if group == "landing":
        row["grip"] = _grip(graph, roster, frame, flags)
    if group == "pickup":
        row["pickup"] = _pickup(graph, roster, frame, flags)
    return row


def _source():
    return {p.name: native._digest(p) for p in [HERE.parent/"edit.py", *sorted(HERE.glob("*.py"))]}


def run():
    library, mapping, dest, group, frames, wing_tail, full_keys = _arguments()
    start = perf_counter()
    trace, project = dest/"poses.jsonl", dest/"clearance.blend"
    report = dict(blender=bpy.app.version_string, group=group, selected=frames, measured=[],
                  resolution=NATIVE, complete=False, review={})
    if wing_tail:
        report["wing_tail"] = {}
    phase = "private inputs"
    try:
        report["clock_sha256"] = native._digest(mapping)
        if report["clock_sha256"] != native.CLOCK:
            raise ValueError("Use the preserved private MapV2 edit")
        report["code_sha256"] = _source()
        timeline = native.edit.read(mapping)
        phase = "build and reopen"
        roster, cameras, maps = _study(library, timeline, group, frames, project, full_keys=full_keys)
        if group == "pickup":
            scene = bpy.context.scene
            report["pickup_keys"] = dict(full=full_keys, first=scene.frame_start, last=scene.frame_end)
        report.update(project_sha256=native._digest(project), meshes=roster, cameras=cameras, maps=maps)
        with trace.open("x", encoding="utf-8") as output:
            for frame in frames:
                phase = f"picture {frame}"
                print("Measuring", group, frame, flush=True)
                row = _measure(group, frame, roster, cameras, wing_tail=wing_tail)
                print(json.dumps(row, allow_nan=False), file=output, flush=True)
                if wing_tail:
                    check = row["wing_tail"]
                    report["wing_tail"][frame] = {k: v for k, v in check.items() if k != "tested"}
                    report["wing_tail"][frame]["tested"] = len(check["tested"])
                report["measured"].append(frame)
                report["review"][frame] = row["review"]
        phase = "verify inputs"
        if (native._digest(mapping) != native.CLOCK or _source() != report["code_sha256"]
                or maps != _maps(library)):
            raise ValueError("Edit, source or linked assets changed during study")
        report["trace_sha256"] = native._digest(trace)
        report["complete"] = True
    except Exception as exc:
        report["failure"] = native._failure(exc, phase)
    report["elapsed_s"] = round(perf_counter()-start, 3)
    native._write(dest/"summary.json", report)
    if not report["complete"]:
        raise RuntimeError("Incomplete clearance study. Inspect the new summary.json.")
    print("Measurements complete. Review the gap bounds, triangle pairs and gate margins.", flush=True)


if __name__ == "__main__":
    run()
