"""Sparse frost on the dowel. Geometry and animation are local to the rail."""
from math import cos, exp, pi, sin, tau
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
    """Keep the product's cool whites. The broken faces transmit more light."""
    name = "Fracture faces" if clear else "Settled rime"
    s = Surface("Rail  •  "+name, (.81, .85, .89), .22 if clear else .66)
    xyz = s.node("TexCoord", -1050, 100).outputs["Object"]
    packing = s.noise(xyz, 2180., 2.4, -750, 280)
    tooth = s.noise(xyz, 11800., 1.6, -750, -80)
    pale = s.mix(packing, (.72, .77, .81, 1), (.91, .94, .96, 1), -295, 280)
    s.put(s.inputs["Base Color"], pale)
    s.put(s.inputs["Normal"], s.bump(tooth, .000013 if clear else .000026, .32, -295, -80))
    s.inputs["IOR"].default_value = 1.31
    s.inputs["Transmission Weight"].default_value = .24 if clear else .025
    s.inputs["Subsurface Weight"].default_value = .015 if clear else .075
    s.inputs["Subsurface Scale"].default_value = .00012
    return s.mat


def _radial(angle):
    # Zero is the top of the rail. Increasing angle descends toward the lens.
    return Vector((-sin(angle), 0., cos(angle)))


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

    def plate(self, base, angle, r, rng):
        """One chipped grain, with a buried foot and a bevel around the top."""
        normal = _radial(angle)
        tangent = _Y.cross(normal)
        phase = rng.uniform(0., tau)
        aspect = rng.uniform(.53, .97)
        lean = rng.uniform(-.26, .26)
        height = rng.uniform(.55, 1.05)*r
        ring = []
        for i in range(6):
            a = tau*i/6. + phase + rng.uniform(-.12, .12)
            d = (tangent*cos(a) + _Y*(aspect*sin(a)))*r*rng.uniform(.78, 1.11)
            # Keep each cap planar even when the six corners chip unevenly.
            ring.append((d, height*(1. + lean*d.dot(tangent)/r)))
        first = len(self.verts)
        for width, h in ((.69, -.42), (1., .42), (.72, .87)):
            row = len(self.verts)
            for d, z in ring:
                self.verts.append(base + d*width + normal*(z*h))
            if row > first:
                for j in range(6):
                    a, b = row+j, row+(j+1) % 6
                    self.faces.append((a-6, b-6, b, a))
        self.faces.extend((tuple(reversed(range(first, first+6))), tuple(range(row, row+6))))


def _ridge(bed, grains, rng, start, end, front, back, peak, release=0):
    """A closed patch in cylindrical coordinates. Lengths in mm, angles in radians."""
    rows = max(8, round((end-start)/.24))
    cols = max(9, round((front-back)*RAIL_RADIUS/(_MM*.24)))
    pitch = cols+1
    phase = rng.uniform(0., tau)
    chosen = {round(rows*(.18+.64*(i+.5)/release)): 1+i % 2 for i in range(release)}
    roots, underside = [], []
    first = len(bed.verts)
    count = (rows+1)*pitch
    for i in range(rows+1):
        t = i/rows
        width = sin(pi*t)**.54
        lip = front + .061*sin(t*16+phase) - .13*(1-width) + rng.uniform(-.041, .041)
        rear = back + .084*cos(t*8-phase) + .11*(1-width) + rng.uniform(-.05, .05)
        rear = min(lip-.13, rear)
        for j in range(pitch):
            u = j/cols
            angle = lip + (rear-lip)*u
            y = _MM*(start + (end-start)*t + .092*sin(7.*u+phase) + .032*cos(23.*u))
            load = width*sin(pi*u)**.44
            grain = .83+.11*sin(23*t+7*u+phase)+.12*cos(15*u-4*t)+rng.uniform(-.13, .13)
            relief = _MM*(peak*load*grain - .022)
            normal = _radial(angle)
            contact = normal*RAIL_RADIUS + _Y*y
            p = contact + normal*relief
            bed.verts.append(p)
            underside.append(contact - normal*.000072)
            if chosen.get(i) == j:
                # The moving piece itself occupies this site before load.
                roots.append((p, angle))
            elif relief > .000016 and (j > 3 or i not in chosen) and rng.random() < .105:
                grains.plate(p, angle, _MM*rng.uniform(.042, .157), rng)
            if i and j:
                a = first + i*pitch + j
                quad = (a-pitch-1, a-pitch, a, a-1)
                bed.faces.extend((quad, tuple(k+count for k in reversed(quad))))
    bed.verts.extend(underside)
    rim = (list(range(cols)) + [i*pitch+cols for i in range(rows)] +
           [rows*pitch+j for j in range(cols, 0, -1)] +
           [i*pitch for i in range(rows, 0, -1)])
    for i, j in zip(rim, rim[1:]+rim[:1]):
        a, b = first+i, first+j
        bed.faces.append((b, a, a+count, b+count))
    return roots


def _deposits(layer):
    # Unequal exposure along the member. Two short slivers lie between the
    # feet on the camera side, well below the top of the dowel.
    bed, grains = _Shell(), _Shell()
    sites = {}
    for hit, outer, inner in (
            (CONTACT, (-25.1, -17.7, 1.27, .14, .43, 5), (-2.36, -.31, 1.22, .61, .26, 2)),
            (SECOND_CONTACT, (17.8, 24.7, 1.24, .24, .34, 4), (.28, 2.32, 1.31, .75, .21, 2))):
        sites[hit] = (_ridge(bed, grains, Random(hit+79), *outer),
                      _ridge(bed, grains, Random(hit+143), *inner))
    # Number each outer row from its foot toward the retaining cheek.
    sites[CONTACT][0].reverse()
    rng = Random(52375)
    for patch in ((-92., -81., .66, -.36, .34), (-78., -74., .94, .46, .14),
                  (-59., -48., .38, -.41, .32), (-44., -35., .97, .24, .19),
                  (-34., -26.4, .53, -.23, .27), (25.6, 32., .76, -.29, .33),
                  (36., 41.7, .82, .28, .17), (56., 70., .58, -.37, .31),
                  (73.3, 80., 1.14, .45, .22), (81., 93., .55, -.26, .41)):
        _ridge(bed, grains, rng, *patch)
    for side in (-1, 1):
        for _ in range(37):
            y = side*rng.uniform(.018, .093)
            angle = rng.uniform(-.44, 1.33)
            for _ in range(rng.randrange(2, 8)):
                a = angle+rng.uniform(-.036, .036)
                p = _radial(a)*RAIL_RADIUS + _Y*(y+rng.uniform(-.00044, .00044))
                grains.plate(p, a, _MM*rng.uniform(.034, .109), rng)
    layer.crust = bed.attach(layer, "Frost | Sheltered lip", _finish(False), flat=False)
    layer.fixed = grains.attach(layer, "Frost | Adherent crystals", layer.ice)
    return sites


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
    near = hit == CONTACT
    y = -.01846 if near else .01823
    shift = .00038 if near else .00024
    rng = Random(213+hit)
    piece = _Shell()
    piece.plate(Vector((0, 0, 0)), 0., .00019, rng)
    piece.plate(Vector((.000082, .000105, .000062)), -.32, .000107, rng)
    obj = piece.attach(layer, f"Frost | {hit} Slip", layer.ice)
    obj["arc_m"] = shift

    def pose(t):
        u = min(1., t/(.009 if near else .007))
        a = 1.414 + shift/RAIL_RADIUS*(1.-(1.-u)**3)
        return _radial(a)*RAIL_RADIUS + _Y*y, (0., -a, 0.), u == 1.

    _key(obj, hit, times, pose)
    layer.slips.append(obj)


def _clearance(layer, pads):
    """Reserve two dry intervals along Y, including every tumbling orientation."""
    limit = layer.rail["useful_half_span_m"]
    nearest = limit
    for obj in (layer.crust, layer.fixed):
        for vertex in obj.data.vertices:
            y = vertex.co.y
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
    sites = _deposits(layer)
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
    triangles = sum(len(o.data.loops)-2*len(o.data.polygons) for o in group.objects)
    group["dry_half_width_m"] = margin
    group["triangles"] = triangles
    print("V11 rail frost", len(group.objects), "objects,", triangles,
          "triangles, minimum dry half-width", margin, "m")
    return layer
