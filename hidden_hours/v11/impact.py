"""Sparse frost on the dowel. Geometry and animation are local to the rail."""
from math import cos, exp, hypot, sin, tau
from random import Random
from types import SimpleNamespace

import bpy
from bpy_extras.anim_utils import action_get_channelbag_for_slot
from mathutils import Matrix, Vector

from .contract import CONTACT, GROUND, RAIL_RADIUS, RAIL_TOP, SECOND_CONTACT
from .environment import Surface
from .motion import seconds


_MM = .001
_DRY = .007
_UP = Vector((0, 0, 1))
_Y = Vector((0, 1, 0))


def _finish(clear):
    """Air-filled granules and denser clear ice. Surface relief is geometry."""
    name = "Fracture faces" if clear else "Settled rime"
    tint = (.79, .87, .92) if clear else (.67, .73, .78)
    s = Surface("Rail  •  "+name, tint, .174 if clear else .46)
    s.inputs["IOR"].default_value = 1.31
    s.inputs["Transmission Weight"].default_value = .54 if clear else .115
    s.inputs["Subsurface Weight"].default_value = .012 if clear else .055
    s.inputs["Subsurface Scale"].default_value = .000057
    return s.mat


def _radial(angle):
    # Zero is the top of the rail. Increasing angle descends toward the lens.
    return Vector((-sin(angle), 0., cos(angle)))


def _seat(y, arc, rise=0.):
    """Unroll the grip in mm. Positive arc goes from the crown toward −X."""
    angle = arc*_MM/RAIL_RADIUS
    return _Y*(y*_MM) + _radial(angle)*(RAIL_RADIUS+rise*_MM)


class _Shell:
    def __init__(self):
        self.verts = []
        self.faces = []

    def attach(self, layer, name, material, *, flat=True):
        data = bpy.data.meshes.new(name)
        data.from_pydata(self.verts, [], self.faces, shade_flat=flat)
        data.materials.append(material)
        data.update()
        obj = bpy.data.objects.new(name, data)
        layer.collection.objects.link(obj)
        obj.parent = layer.rail
        return obj

    def nodule(self, y, arc, r, rng):
        """A frozen bead with a narrow foot, a bulging flank and a tilted crown."""
        phase = rng.uniform(0., tau)
        squash = rng.uniform(.53, .94)
        height = rng.uniform(.66, 1.31)*r
        lean = rng.uniform(-.24, .24)*r
        outline = []
        for i in range(7):
            a = tau*i/7 + phase + rng.uniform(-.12, .12)
            reach = r*rng.uniform(.78, 1.12)
            outline.append((reach*cos(a), reach*sin(a)*squash, rng.uniform(.85, 1.06)))
        first = len(self.verts)
        for size, t in ((.51, 0.), (.94, .21), (1., .49), (.65, .83)):
            row = len(self.verts)
            for dy, ds, slope in outline:
                z = height*t*slope if t else -.043
                self.verts.append(_seat(y+dy*size, arc+ds*size+lean*t, z))
            if row > first:
                for j in range(7):
                    a, b = row+j, row+(j+1) % 7
                    self.faces.append((a-7, b-7, b, a))
        tip = len(self.verts)
        self.verts.append(_seat(y, arc+lean, height))
        self.faces.extend((row+i, row+(i+1) % 7, tip) for i in range(7))
        self.faces.append(tuple(reversed(range(first, first+7))))
        return height

    def plate(self, base, angle, r, rng, stretch=1., *, upright=False):
        """One chipped grain, with a buried foot and a bevel around the top."""
        normal = _radial(angle)
        tangent = _Y.cross(normal)
        across = _Y
        if upright:
            normal = (normal + _Y*rng.uniform(-.43, .43)).normalized()
            across = normal.cross(tangent)
        phase = rng.uniform(0., tau)
        aspect = rng.uniform(.22, .45) if upright else rng.uniform(.53, .97)
        lean = rng.uniform(-.26, .26)
        height = rng.uniform(.55, 1.05)*r*stretch
        ring = []
        for i in range(6):
            a = tau*i/6. + phase + rng.uniform(-.12, .12)
            d = (tangent*cos(a) + across*(aspect*sin(a)))*r*rng.uniform(.78, 1.11)
            # Keep each cap planar even when the six corners chip unevenly.
            ring.append((d, height*(1. + lean*d.dot(tangent)/r)))
        first = len(self.verts)
        profile = ((.56, -.18), (1., .76), (.81, .87)) if upright else (
            (.69, -.42), (1., .42), (.72/stretch**.5, .87))
        for width, h in profile:
            row = len(self.verts)
            for d, z in ring:
                self.verts.append(base + d*width + normal*(z*h))
            if row > first:
                for j in range(6):
                    a, b = row+j, row+(j+1) % 6
                    self.faces.append((a-6, b-6, b, a))
        self.faces.extend((tuple(reversed(range(first, first+6))), tuple(range(row, row+6))))


# (Axial position, arc from top) in mm. Outer 1 on each bank is tracked in
# BIRD-W02. Keep its velocity, drag and object name independent of the dressing.
_RELEASES = {
    CONTACT: (((-18.92, 6.93), (-19.90, 5.85), (-20.71, 7.72),
               (-22.68, 6.43), (-23.91, 4.84)), ((-1.42, 4.80), (-.28, 5.70))),
    SECOND_CONTACT: (((18.76, 6.60), (19.67, 4.58), (21.72, 6.52),
                      (23.60, 5.47)), ((.64, 6.35), (1.54, 6.41))),
}
_SLIP_ANGLE = 1.414
# Rail-local Y, slide along the circumference, duration in animal seconds.
_SLIPS = {CONTACT: (-.01846, .00038, .009), SECOND_CONTACT: (.01823, .00024, .007)}


def _deposits(layer, pads):
    """Grow small groups along the grain. Every gap exposes the actual dowel."""
    bed, grains = _Shell(), _Shell()
    sites, slots, occupied = {}, [], []
    for hit, banks in _RELEASES.items():
        sites[hit] = []
        for bank in banks:
            sites[hit].append([(_seat(y, s), s*_MM/RAIL_RADIUS) for y, s in bank])
            slots.extend((y, s, .395 if i == 0 else .30) for i, (y, s) in enumerate(bank))
    # Clear the short arcs of both pieces that slip but stay on the rail.
    for y, shift, _ in _SLIPS.values():
        mid = (_SLIP_ANGLE*RAIL_RADIUS+shift/2)/_MM
        slots.append((y/_MM, mid, .28+shift/(2*_MM)))

    def cluster(y0, s0, length, width, slant, radius, count, seed):
        rng = Random(seed)
        left = count
        for attempt in range(count*4):
            # A few large nuclei surrounded by progressively smaller grains.
            t = rng.random()**.5 if attempt else 0.
            phase = rng.uniform(0., tau)
            dy = t*length*cos(phase)
            y = y0+dy
            s = s0+t*width*sin(phase)+slant*dy
            r = radius*(1.-.72*t)*rng.uniform(.76, 1.)
            if any(abs(y*_MM-pad) < _DRY+(.52+1.24*r)*_MM for pad in pads):
                continue
            if any((y-u)**2+(s-v)**2 < (r+gap)**2 for u, v, gap in slots):
                continue
            # Neighbouring crowns can touch above the narrower feet.
            if any((y-u)**2+(s-v)**2 < (.76*(r+q))**2 for u, v, q in occupied):
                continue
            occupied.append((y, s, r))
            angle = s*_MM/RAIL_RADIUS
            if r < .139 or rng.random() < .21:
                stretch = rng.uniform(1.15, 2.45) if r < .20 else 1.
                grains.plate(_seat(y, s), angle, r*_MM, rng, stretch)
            else:
                height = bed.nodule(y, s, r, rng)
                if rng.random() < .62:
                    # Root a tipped, clearer facet inside the cloudy shoulder.
                    base = _seat(y, s, .64*height)
                    tilt = angle+rng.uniform(-.52, .52)
                    if rng.random() < .39:
                        reach = min(.089, r*rng.uniform(.17, .28))
                        grains.plate(base, tilt, reach*_MM, rng, rng.uniform(4.3, 6.7),
                                     upright=True)
                    else:
                        grains.plate(base, tilt, r*_MM*rng.uniform(.28, .44),
                                     rng, rng.uniform(1.35, 2.45))
            left -= 1
            if not left:
                break

    # Broken banks near the claws. The centre has one tuft and a much sparser
    # diagonal trail toward the second fracture, with wood visible between.
    for i, patch in enumerate((
            (-19.75, 4.04, 1.53, 1.34, .27, .54, 22),
            (-22.08, 6.61, 2.04, 1.07, -.46, .49, 26),
            (-23.56, 2.17, 1.62, 1.47, -.16, .51, 22),
            (-19.34, 6.85, 1.46, .70, .31, .37, 13),
            (-24.63, 5.41, 1.20, .58, .48, .27, 11),
            (-1.10, 3.98, .99, .66, -.45, .42, 12),
            (-.68, 5.36, .86, .40, .15, .26, 6),
            (.98, 7.08, 1.19, .41, .32, .32, 9),
            (1.50, 5.46, .76, .27, -.23, .19, 5),
            (18.94, 5.84, 1.14, 1.55, .50, .41, 16),
            (20.36, 3.27, 1.74, .87, -.28, .45, 17),
            (22.81, 5.66, 1.98, 1.13, -.64, .49, 21),
            (23.46, 2.69, 1.35, .63, .22, .39, 13))):
        cluster(*patch, 2190+i)

    # Uneven lee-side deposits away from the contact. Leave long bare runs.
    for i, (y, s, radius) in enumerate((
            (-89., 1.2, .41), (-76., 3.1, .24), (-54., -.3, .39), (-42., 4.5, .30),
            (-31., .86, .36), (-27., 2.90, .22), (27., 1.31, .37), (31., 2.24, .33),
            (39., 3.35, .23), (58., -.8, .38), (66., .1, .26), (76., 4.72, .29),
            (88., 1.85, .42))):
        cluster(y, s, 2.8, .96, .19*cos(i*3.), radius, 22, 3800+i)
    rng = Random(52375)
    for side in (-1, 1):
        for i in range(42):
            cluster(side*rng.uniform(18., 93.), rng.uniform(-2.6, 8.), .59, .25,
                    rng.uniform(-.45, .45), rng.uniform(.083, .137), 4, 6000+side*(i+1))

    layer.crust = bed.attach(layer, "Frost | Sheltered lip", _finish(False), flat=False)
    layer.fixed = grains.attach(layer, "Frost | Adherent crystals", layer.ice)
    layer.collection["seated_grains"] = len(occupied)
    return sites


def _seating(obj, origin, angle):
    """Measure the rest pose even in a late study that only keys the fall."""
    turn = Matrix.Rotation(-angle, 3, 'Y')
    points = (origin + turn @ v.co for v in obj.data.vertices)
    relief = [hypot(p.x, p.z)-RAIL_RADIUS for p in points]
    low, high = min(relief), max(relief)
    if not low < 0 < high:
        raise ValueError(f"{obj.name} misses the dowel surface before release")
    obj["seated_span_m"] = (low, high)


def _key(obj, hit, times, pose):
    """Analytic picture samples with shutter handles and constant end holds."""
    obj["release_picture"] = hit
    for frame, t in times:
        location, rotation, finished = pose(t)
        obj.location = location
        obj.rotation_euler = rotation
        obj.keyframe_insert("location", frame=frame)
        obj.keyframe_insert("rotation_euler", frame=frame)
        if finished:
            break
    # A Bezier tangent across the impulse can shift the grain before the pad
    # arrives. Linear segments also give the same shutter path in a still.
    anim = obj.animation_data
    bag = action_get_channelbag_for_slot(anim.action, anim.action_slot)
    for curve in bag.fcurves:
        for key in curve.keyframe_points:
            key.interpolation = 'LINEAR'


def _drop(layer, ctx, hit, times, site, inner, index, seed):
    """A small clump falls away from the exposed face, clear of the tray."""
    p, angle = site
    rng = Random(seed)
    side = -1 if hit == CONTACT else 1
    lead = index == 0 and not inner
    radius = _MM*(.26 if lead else rng.uniform(.097, .215))
    shell = _Shell()
    shell.plate(Vector((0, 0, 0)), 0., radius, rng)
    if lead or index % 3 == 2:
        shell.plate(Vector((.65, .35, .39))*radius, .51, .62*radius, rng)
        shell.plate(Vector((-.39, -.22, .58))*radius, -.28, .49*radius, rng)
    # Rebase the pivot without changing the prior, embedded pose.
    centre = sum(shell.verts, Vector((0, 0, 0)))/len(shell.verts)
    shell.verts = [v-centre for v in shell.verts]
    origin = p + Matrix.Rotation(-angle, 3, 'Y') @ centre
    name = "Middle" if inner else "Outer"
    obj = shell.attach(layer, f"Frost | {hit} {name} {index+1}", layer.ice)
    _seating(obj, origin, angle)
    if lead:
        velocity = Vector((-.235, -.036, .142) if side < 0 else (-.184, .026, .097))
        terminal = .82 if side < 0 else .72
    else:
        vy = -side*rng.uniform(.003, .009) if inner else side*rng.uniform(.015, .062)
        velocity = Vector((-rng.uniform(.164, .314), vy, rng.uniform(.083, .193)))
        terminal = .46 + 2.03*radius/_MM
    spin = Vector(tuple(rng.uniform(-43., 43.) for _ in range(3)))
    drag = terminal/9.81
    final = origin + velocity*drag
    garden = getattr(ctx, "garden", None)
    grade = garden.height(final.x, final.y) if garden is not None else GROUND
    # At the snow surface the tiny fragment beds into the top layer. End the
    # action there, so later cuts keep the broken edge without a reset.
    floor = grade - layer.rail.location.z - .008
    obj["start_local_m"] = tuple(origin)
    obj["velocity_mps"] = tuple(velocity)
    obj["terminal_mps"] = terminal

    def pose(t):
        response = drag*(1.-exp(-t/drag))
        location = origin + (velocity+_UP*terminal)*response - _UP*(terminal*t)
        settled = location.z <= floor
        if settled:
            location = Vector((final.x, final.y, floor))
            response = drag
        rotation = Vector((0., -angle, 0.)) + spin*response
        return location, rotation, settled

    _key(obj, hit, times, pose)
    layer.fragments.append(obj)


def _slip(layer, hit, times):
    """One loose scale travels a short arc and catches against the wood."""
    y, shift, duration = _SLIPS[hit]
    rng = Random(213+hit)
    piece = _Shell()
    piece.plate(Vector((0, 0, 0)), 0., .00019, rng)
    piece.plate(Vector((.000082, .000105, .000062)), -.32, .000107, rng)
    obj = piece.attach(layer, f"Frost | {hit} Slip", layer.ice)
    obj["arc_m"] = shift
    _seating(obj, _radial(_SLIP_ANGLE)*RAIL_RADIUS + _Y*y, _SLIP_ANGLE)

    def pose(t):
        u = min(1., t/duration)
        a = _SLIP_ANGLE + shift/RAIL_RADIUS*(1.-(1.-u)**3)
        return _radial(a)*RAIL_RADIUS + _Y*y, (0., -a, 0.), u == 1.

    _key(obj, hit, times, pose)
    layer.slips.append(obj)


def _clearance(layer, pads):
    """Reserve two dry intervals along Y, including every tumbling orientation."""
    limit = layer.rail["useful_half_span_m"]
    nearest = limit
    peaks = [0., 0., 0.]
    for obj in (layer.crust, layer.fixed):
        for vertex in obj.data.vertices:
            x, y, z = vertex.co
            if abs(y) <= .026:
                region = 0 if y < pads[0] else 2 if y > pads[1] else 1
                peaks[region] = max(peaks[region], hypot(x, z)-RAIL_RADIUS)
            nearest = min(nearest, abs(y-pads[0]), abs(y-pads[1]))
            if abs(y) > limit:
                raise ValueError("Rail frost extends beyond the grip")
    for obj in layer.fragments + layer.slips:
        # Linear drag has monotone axial travel. Expand the full interval by
        # the radius of a sphere enclosing the rotating fragment at its pivot.
        if "start_local_m" in obj:
            a = obj["start_local_m"][1]
            b = a + obj["velocity_mps"][1]*obj["terminal_mps"]/9.81
        else:
            a = b = obj.location.y
        r = max(v.co.length for v in obj.data.vertices)
        lo, hi = min(a, b)-r, max(a, b)+r
        if lo < -limit or hi > limit:
            raise ValueError(f"{obj.name} travels beyond the dowel cheeks")
        for pad in pads:
            nearest = min(nearest, max(pad-hi, lo-pad))
    if nearest < _DRY:
        raise ValueError(f"Check the grip before dressing the rail, margin {nearest} m")
    layer.collection["bank_peaks_m"] = peaks
    return nearest


def build(ctx):
    """Call after the installed product and the bird, with or without the garden."""
    rail = ctx.product.rail
    top = Vector(RAIL_TOP)
    if (abs(rail["radius_m"]-RAIL_RADIUS) > .000001 or
            (rail.location + _UP*RAIL_RADIUS - top).length > .000001):
        raise ValueError("Expected the V11 dowel centred below RAIL_TOP")
    hits = (CONTACT, SECOND_CONTACT)
    pads = []
    for i, hit in enumerate(hits):
        position = ctx.bird.foot_world(hit, i)-top
        if abs(position.x) > .000001 or abs(position.z) > .000001:
            raise ValueError(f"Pad {i} misses the rail at picture {hit}")
        pads.append(position.y)
    group = bpy.data.collections.new("Bamboo | Frost at contact")
    ctx.scene.collection.children.link(group)
    layer = SimpleNamespace(rail=rail, collection=group, ice=_finish(True),
                            fragments=[], slips=[])
    sites = _deposits(layer, pads)
    depart = ctx.event("12", "depart")
    first, last = ctx.frames.start-1, ctx.frames.stop
    for hit in hits:
        origin = seconds(hit, depart)
        times = [(f, max(0., seconds(f, depart)-origin)) for f in range(first, last+1)
                 if f >= hit-1 or f in (first, last)]
        for inner, row in enumerate(sites[hit]):
            for i, site in enumerate(row):
                _drop(layer, ctx, hit, times, site, inner, i, 100*hit+10*inner+i)
        _slip(layer, hit, times)
    margin = _clearance(layer, pads)
    vertices = sum(len(o.data.vertices) for o in group.objects)
    triangles = sum(len(o.data.loops)-2*len(o.data.polygons) for o in group.objects)
    group["dry_half_width_m"] = margin
    group["vertices"] = vertices
    group["triangles"] = triangles
    print("V11 rail frost", len(group.objects), "objects,", vertices, "vertices,",
          triangles, "triangles, minimum dry half-width", margin, "m,",
          group["seated_grains"], "fixed roots, near/centre/far relief m",
          tuple(group["bank_peaks_m"]))
    return layer
