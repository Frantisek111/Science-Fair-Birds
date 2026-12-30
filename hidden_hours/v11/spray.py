"""Optional lower limb of the near fir and sightlines through the reopened lens."""
from random import Random

import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

from . import forest
from .branch import Batch, UP, smooth_path
from .cabinet import BIN_EDGES, PANE_BOTTOM, PANE_X


_GROUP = "04b  •  Drooping silver fir"
_TRUNK = "Silver fir  •  Near trunk"
_ARM = "Silver fir  •  Low arm"
_PROBE = "Fir sight | "


def build(g):
    """Append one independent bough after environment.build, with its own pivot."""
    if _GROUP in g.root.children or _TRUNK not in g.ctx.scene.objects:
        raise ValueError("Add the lower limb once to the complete silver fir")
    group = g.group(_GROUP)
    seed = 746193
    rng = Random(seed)
    stem, shoots, blades, snow, ice = Batch(uv=True), Batch(), Batch(), Batch(), Batch()
    # Leave the same fork as forest._near_fir on its +X side. The loaded
    # limb bends down beyond the collar and levels out below the first arm.
    knots = [V(p) for p in (
        (-3.394, -1.760, .640), (-3.299, -1.723, .611), (-3.258, -1.583, .477),
        (-3.220, -1.390, .310), (-3.186, -1.217, .139), (-3.180, -1.065, .070),
        (-3.067, -.928, .024), (-2.920, -.768, .011), (-2.873, -.722, .007),
        (-2.810, -.685, .005))]
    path, radii = smooth_path(knots, [.019, .022, .017, .014, .011, .0088,
                                      .0054, .0031, .0021, .001], 5)
    sides = 16
    stem.tube(path, radii, sides, grain=.86, offset=(.353, .159))
    arm = stem.emit(group, _ARM, g.tree_bark, pivot=path[0])
    arm["Spray seed"] = seed
    # One uninterrupted sweep through the change from bark to springwood.
    arm.data.materials.append(g.shoot)
    for face in arm.data.polygons:
        if min(face.vertices) >= 30*sides:
            face.material_index = 1
    for label, ring in (("fork", 0), ("bend", 25), ("heel", 35), ("tip", 45)):
        arm[_PROBE+label] = (ring*sides, sides)

    def add(batch, name, material):
        obj = batch.emit(group, "Silver fir  •  "+name, material, pivot=path[0])
        obj.parent = arm
        obj.location = (0., 0., 0.)
        return obj

    # Stagger the short upward tips on either side of the drooping stem.
    # Each first ring is centred in the parent wood. Leave a bare elbow.
    tips = {}
    for ring, side, span, rise in (
            (18, 1, .159, .029), (20, -1, .135, .012), (24, 1, .077, .021),
            (28, -1, .159, .028), (30, 1, .125, .019), (32, -1, .093, .032),
            (35, 1, .078, .008), (37, -1, .083, .014), (41, 1, .046, .010)):
        start = path[ring]
        tangent = path[ring+1]-path[ring-1]
        across = UP.cross(tangent).normalized()*side
        along = across.cross(UP)*side
        reach = (along*rng.uniform(.65, 1.55)+across).normalized()*span
        elbow = start+reach*.46+along*(span*.09)-UP*min(.007, span*.043)
        end = start+reach+UP*rise
        width = min(radii[ring]*.65, .0043)
        shoot, taper = smooth_path([start, elbow, end], [width, width*.64, .00052], 5)
        shoots.tube(shoot, taper, 9, grain=.52)
        forest._needles(blades, shoot, rng)
        if ring in (18, 28, 37):
            forest._rime(snow, shoot[1:8], taper[1:8], rng, breadth=.0043, grains=ice)
        if ring in (28, 35, 37):
            tips["fan "+str(ring)] = (len(shoots.verts)-9, 9)

    forest._needles(blades, path[32:], rng)
    forest._rime(snow, path[26:31], radii[26:31], rng, breadth=.0068, grains=ice)
    first = len(snow.verts)
    forest._rime(snow, path[35:40], radii[35:40], rng, breadth=.0038, grains=ice)
    # Probe the middle cross-section, away from both buried ends.
    row = (len(snow.verts)-first)//5
    crown = max(range(first+2*row, first+3*row), key=lambda i: snow.verts[i].z)
    fans = add(shoots, "Lower shoots", g.shoot)
    for label, indices in tips.items():
        fans[_PROBE+label] = indices
    add(blades, "Lower needles", g.needles)
    cap = add(snow, "Lower rime", g.snow)
    cap[_PROBE+"rime"] = (crown, 1)
    add(ice, "Lower crystals", g.ice)
    return arm


def _assembly(scene, graph):
    """Recover the actual rings and rime peak without the construction context."""
    group = bpy.data.collections[_GROUP]
    parts = [scene.objects[item.name].evaluated_get(graph) for item in group.objects]
    marks, triangles = {}, {}
    for obj in parts:
        mesh = obj.data
        triangles[obj.name] = len(mesh.loops)-2*len(mesh.polygons)
        for key in obj.keys():
            if key.startswith(_PROBE):
                start, count = obj[key]
                ring = (mesh.vertices[i].co for i in range(start, start+count))
                marks[key[len(_PROBE):]] = obj.matrix_world @ (sum(ring, V())/count)
    if len(parts) != 5 or len(marks) != 8 or min(triangles.values()) <= 0:
        raise ValueError("Check the saved fir meshes and sight points")

    # Test the buried start against the short, closed trunk mesh alone.
    trunk = scene.objects[_TRUNK].evaluated_get(graph)
    tree = BVHTree.FromPolygons([trunk.matrix_world @ v.co for v in trunk.data.vertices],
                               [tuple(p.vertices) for p in trunk.data.polygons])
    p, normal, _, depth = tree.find_nearest(marks["fork"])
    if (p-marks["fork"]).dot(normal) <= 0. or depth < .021:
        raise ValueError("The start of the new arm must sit inside the near fir")
    return parts, marks, dict(seed=scene.objects[_ARM]["Spray seed"], triangles=triangles,
                              fork_depth_mm=round(depth*1000., 3))


def _lower_candidates(parts, eye, x, limits):
    """Conservative box test against the bottom 35 mm on both legs.

    The reflected cone continues from a virtual eye behind the acrylic.
    Linear side planes also work for boxes that straddle the real lens.
    """
    boxes = {obj.name: [obj.matrix_world @ V(p) for p in obj.bound_box] for obj in parts}
    # Every reflected vertex is above this bound, even between the probes.
    # It includes points which fall to the side of the slides or off camera.
    floor = min(eye.z+(p.z-eye.z)*(x-eye.x)/(2*x-p.x-eye.x)
                for box in boxes.values() for p in box)
    result = dict(reflection_floor_mm=round(1000.*floor, 3))
    for name, (y0, y1) in limits.items():
        result[name] = paths = dict(direct=[], reflected=[])
        for label, box in boxes.items():
            for leg, origin_x in (("direct", eye.x), ("reflected", 2*x-eye.x)):
                scale = [(p.x-origin_x)/(x-origin_x) for p in box]
                if max(scale) <= 0.:
                    continue
                for axis, lo, hi in ((1, y0, y1), (2, PANE_BOTTOM, PANE_BOTTOM+.035)):
                    start = eye[axis]
                    if (all(p[axis] < start+(lo-start)*t for p, t in zip(box, scale))
                            or all(p[axis] > start+(hi-start)*t for p, t in zip(box, scale))):
                        break
                else:
                    paths[leg].append(label)
    return result


def inspect(scene):
    """Report pinhole pixels, flat front-face reflections and first mesh hits."""
    graph = bpy.context.evaluated_depsgraph_get()
    parts, marks, result = _assembly(scene, graph)
    cam = scene.camera.evaluated_get(graph)
    eye = cam.matrix_world.translation
    gate = scene.render
    w, h = gate.resolution_x, gate.resolution_y
    if cam.data.type != 'PERSP' or gate.resolution_percentage != 100 or gate.use_border:
        raise ValueError("Use the full perspective gate for the fir study")
    projection = cam.calc_matrix_camera(graph, x=w, y=h, scale_x=gate.pixel_aspect_x,
                                        scale_y=gate.pixel_aspect_y)
    world_to_clip = projection @ cam.matrix_world.normalized().inverted()

    def pixel(point):
        clip = world_to_clip @ V((*point, 1.))
        if not cam.data.clip_start < clip.w < cam.data.clip_end:
            return None
        return [round(.5*w*(1.+clip.x/clip.w)-.5, 2), round(.5*h*(1.-clip.y/clip.w)-.5, 2)]

    def on_gate(pair):
        return pair and -.5 <= pair[0] < w-.5 and -.5 <= pair[1] < h-.5

    def trace(start, target):
        span = target-start
        hit, p, n, _, obj, _ = scene.ray_cast(graph, start, span.normalized(),
                                              distance=span.length+.0001)
        return (obj.name if hit else None), p, n

    def primary(target):
        depth = (world_to_clip @ V((*target, 1.))).w
        return trace(eye.lerp(target, cam.data.clip_start/depth), target)

    inner, outer = BIN_EDGES
    limits = {"Left": (inner, outer), "Right": (-outer, -inner)}
    x = PANE_X-.003
    tops = []
    for side in limits:
        slide = scene.objects[side+" acrylic slide"].evaluated_get(graph)
        box = [slide.matrix_world @ V(p) for p in slide.bound_box]
        if abs(min(p.x for p in box)-x) > .00001 or abs(min(p.z for p in box)-PANE_BOTTOM) > .00001:
            raise ValueError("Check the outer plane of the acrylic slides")
        tops.append(max(p.z for p in box))
    if eye.x >= x or any(point.x >= x for point in marks.values()):
        raise ValueError("The fir and the study lens must face the front of the slides")
    result.update(frame=scene.frame_current, gate_px=[w, h], pane_x_m=round(x, 6), probes={},
                  lower_box_candidates=_lower_candidates(parts, eye, x, limits),
                  model="Flat outer face, pinhole, first geometry only. Lower 35 mm boxes are conservative.")
    for label, point in sorted(marks.items()):
        # Intersect the line from the eye to the mirror image of the mark.
        t = (x-eye.x)/(2*x-point.x-eye.x)
        pane = eye.lerp(point, t)
        pane.x = x
        row = dict(world_m=[round(c, 6) for c in point], direct_px=pixel(point),
                   yz_mm=[round(c*1000., 2) for c in (pane.y, pane.z)], slide=None)
        result["probes"][label] = row
        if on_gate(row["direct_px"]):
            row["direct_first"] = primary(point)[0]
        # Leave the top and bottom fillets out of the flat model.
        if not PANE_BOTTOM+.0005 <= pane.z <= min(tops)-.0005:
            continue
        side = next((name for name, (a, b) in limits.items() if a <= pane.y <= b), None)
        if not side:
            continue
        row.update(slide=side, pane_px=pixel(pane))
        if not on_gate(row["pane_px"]):
            continue
        first, spot, normal = primary(pane)
        row["to_slide"] = first
        if (first != side+" acrylic slide" or abs(normal.x) < .9999
                or (spot-pane).length > .00002):
            continue
        # Start ten microns out in air, on the second leg of the same ray.
        start = pane+(point-pane)*(.00001/(x-point.x))
        name, hit, _ = trace(start, point)
        row["from_slide"] = name
        if name:
            row["before_mark_mm"] = round(((point-pane).length-(hit-pane).length)*1000., 2)
    return result
