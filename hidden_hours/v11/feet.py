"""A plantar cushion, hock and four independently rolling digits per foot."""
from math import atan2, cos, exp, hypot, pi, sin, tau
from random import Random

from mathutils import Euler, Vector

from .anatomy import Shell, _section, animate, hook, material, rgb, shape
from .contract import CONTACT, LAUNCH, RAIL_RADIUS, RAIL_TOP, SECOND_CONTACT, TAKEOFF
from .motion import ease


_PIVOT = Vector((0., 0., .00132))
_TARSUS = .0184
_BLUE, _SCALE, _FOLD = rgb("717784"), rgb("92949b"), rgb("414552")
_SOLE, _DUST = rgb("8c7c75"), rgb("66534a")
_HORN, _EDGE = rgb("413939"), rgb("806e5b")
_STEPS = 4
_PAD = (
    # Height, anterior and lateral radii, centre X in mm.
    (0., .055, .105, 0.), (.034, .493, .85, .013),
    (.214, 1.18, 1.58, .052), (.68, 1.75, 2.01, .10),
    (1.19, 1.8, 2.13, .15), (1.7, 1.51, 1.94, .09),
    (2.18, 1.15, 1.48, -.08), (2.94, .988, 1.12, -.046),
    (4.38, .824, .86, -.039), (7.5, .732, .742, -.073),
    (10.4, .715, .701, -.042), (14.2, .765, .79, .017),
    (16.88, .884, .915, -.026), (18.41, 1.077, 1.015, -.088),
    (19.16, 1.203, 1.112, -.105), (19.72, 1.14, 1.011, -.08),
)


def _shield(cycle, a, face, patches):
    """Convex shields and a thin undercut on the trailing edge."""
    f = (cycle+.086*cos(2.*a)+.052*sin(3.*a+.38*cycle)) % 1.
    ridge = (ease(.015, .18, f)*(1.-ease(.82, .996, f))) * face
    groove = exp(-((f-.055)/.073)**2)*face
    ink = _BLUE.lerp(_SCALE, .62*ridge).lerp(_FOLD, .74*groove)
    ink = ink.lerp(_DUST, .59*patches)
    return .000066*ridge*(.54+.46*f)-.000027*groove, ink


def _shank(bird, parent, side, label, mat):
    shell, rows, weights = Shell(), [], []
    heights = [2.4*(i/24.)**1.72 for i in range(24)]
    heights.extend(2.4+(19.72-2.4)*i/204. for i in range(205))
    for z in heights:
        width, depth, offset = _section(_PAD, z)
        shaft = ease(2.94, 4.38, z)*ease(19.66, 17.76, z)
        row = []
        for j in range(48):
            a = tau*j/48.
            x, y = cos(a), sin(a)
            cycle = .80*z+.22*sin(.68*z+.7*side)+.18*side
            cycle += shaft*(.275*y*side+.093*sin(1.37*z-1.6*y))
            plate = ease(-.23, .62, x)*ease(1.46, 2.8, z)
            stain = exp(-((z-6.1-side*1.3)/1.13)**2-((y-.7*side)/.32)**2)
            stain += .6*exp(-((z-13.25+side*.63)/.72)**2-((x-.51)/.32)**2)
            relief, pigment = _shield(cycle, a, plate, stain)
            # Smaller, irregular lateral reticulation and compressed flexor folds.
            pattern = sin(8.*a+sin(z*2.7))*sin(z*8.6+.43*sin(5.*a))
            relief += .000021*(1.-plate)*pattern*ease(.08, .68, z)
            # A fine pair of posterior ridges and a darker trough. The
            # oblique anterior shields never continue as hoops on the back.
            tendon = exp(-((x+.84)/.132)**2)
            relief += .000044*shaft*tendon
            pigment = pigment.lerp(_FOLD, .32*shaft*ease(-.94, -.998, x))
            pigment = pigment.lerp(_SCALE, .43*shaft*tendon)
            pigment *= .94+.055*pattern+.044*sin(z*1.97+3.*a)
            pigment = pigment.lerp(_SOLE, .83*ease(2.56, .11, z))
            p = Vector((offset*.001+x*(width*.001+relief),
                        y*(depth*.001+relief), z*.001))
            row.append((p, pigment))
            weights.append(ease(1.32, 3.18, z))
        rows.append(row)
    shell.strip(rows, caps=True)
    obj = bird.mesh(label+" | Plantar pad and tarsus", shell, mat, parent)
    pivot = bird.empty(label+" | Tarsal hinge", parent, _PIVOT)
    hook(obj, pivot, _PIVOT, weights, "Tarsal rotation")
    return obj, pivot


def _cuff(bird, parent, label, mat):
    """Overlap the hock and disappear under the feathered thigh."""
    shell, rows = Shell(), []
    low, high = rgb("938f82"), rgb("d3cbaa")
    for i in range(23):
        t, row = i/22., []
        for j in range(44):
            a = tau*j/44.
            plume = sin(17.*a+3.*t)+.44*sin(11.*a-5.3*t)
            r = (.00112+.00242*ease(0., .73, t))*(1.+.046*plume)
            z = .012*t+.00015*plume*(1.-t)
            ink = low.lerp(high, ease(0., .4, t))*(.944+.054*plume)
            row.append((Vector((r*cos(a), .92*r*sin(a), z)), ink))
        rows.append(row)
    shell.strip(rows, caps=True)
    return bird.mesh(label+" | Tibial cuff", shell, mat, parent)


def _fringe(bird, pivot, label, side, mat):
    """Short loose down at the feather line, in the unscaled tarsal frame."""
    rng, shell = Random(55642+side), Shell()
    shadow, straw, cream = rgb("827d6c"), rgb("d0c493"), rgb("e7e5d6")
    for i in range(84):
        a = tau*(i+rng.random())/84.
        n = Vector((cos(a), sin(a), 0.))
        along = Vector((-sin(a), cos(a), 0.))
        rear = .5*(1.-n.x)
        # Bury the fan roots inside the fully weighted end of the shank.
        root = n*rng.uniform(.00073, .00091)+Vector((-.00008, 0., _TARSUS-.00025))
        reach = rng.uniform(.00205, .00399)+rear*.00081
        outward = rng.uniform(.00031, .00121)
        twist = rng.uniform(-.00051, .00051)
        colour = straw.lerp(cream, rng.uniform(.33, .93))
        for strand in range(5):
            lean = twist+.00012*(strand-2)+rng.uniform(-.00008, .00008)
            length = reach*rng.uniform(.91, 1.11)
            width = rng.uniform(.000017, .000041)*(.95 if strand else 1.65)
            rows = []
            for j in range(6):
                t = j/5.
                spine = root + n*(t*outward+.00037*sin(pi*t))
                spine += along*(lean*t+.000065*sin(5.*t+a))
                spine.z -= t*length
                ink = shadow.lerp(colour, ease(0., .65, t))*(.96+.07*sin(a*3.+t))
                r = width*(1.015-t)**.74
                rows.append([(spine+r*(cos(b)*along+sin(b)*n), ink)
                             for b in (0., tau/3., 2.*tau/3.)])
            shell.strip(rows)
    return bird.mesh(label+" | Hock fringe", shell, mat, pivot)


# Digit I opposes II–IV. Signed lateral positions are relative to the outside
# of this particular foot. Tissue and claw sweeps are angles at the rail axis.
_DIGITS = (
    ("I | Hallux", -1, .14, -.68, 1.54, .665, 8),
    ("II | Medial", 1, -1.18, -3.72, 1.30, .538, 8),
    ("III | Central", 1, .02, .10, 1.65, .617, 11),
    ("IV | Lateral", 1, 1.18, 4.12, 1.408, .559, 10),
)


def _digit_rows(side, number):
    """Cross-sections in cylindrical coordinates. Distances are in metres."""
    _, direction, root, end, sweep, claw, count = _DIGITS[number]
    for i in range(137):
        u, nail = min(1., i/104.), max(0., (i-104)/32.)
        theta = .067+(sweep-.067)*u+claw*nail
        outward = side*(root+(end-root)*ease(0., 1., u)+.31*nail*end/4.)
        outward += .153*sin(pi*u)*sin(2.82*u+side+number)
        pad = sin(pi*(1+number)*u)**2
        stain_at = .41+.175*sin(number*1.85+1.6*side)
        radius = .000743-.00021*u+.000071*pad+.000093*exp(-((u-.92)/.065)**2)
        for j in range(32):
            a = tau*j/32.
            dorsal, lateral = sin(a), cos(a)
            if nail:
                # The horn exits below the last shield and bends under it.
                r = .00047*(1.-nail)**.83+.000014
                gap = .000038+.000511*(1.-nail)+.000114*sin(pi*nail)+dorsal*r
                half = r*.77*lateral
                ink = _HORN.lerp(_EDGE, .72*nail**2+.09*cos(3.*a)**2)
            else:
                plate = ease(-.07, .68, dorsal)*ease(.025, .16, u)
                stain = exp(-((u-stain_at)/.105)**2-((lateral+.4*side)/.69)**2)
                relief, ink = _shield(u*count+.11*number+.16*side, a, plate, stain)
                ink = ink.lerp(_SOLE, ease(.14, -.8, dorsal))
                ink *= .92+.05*sin(3.*a+19.*u)+.061*pad
                # Rounded volar pads bear on the 6 mm cylinder. The lifted
                # creases sit between them, independent of the dorsal shields.
                folded = .000052*(1.-pad)**4
                gap = (.000004+folded+.00043*ease(.165, 0., u)
                       +radius*(1.+dorsal)+relief*max(0., dorsal))
                half = lateral*(radius*.96+relief)
            yield (direction, theta, gap, .001*outward+direction*half, ink)


def _roll(direction, theta, gap, y, reach):
    # Unwind onto a tangent, preserving length along the centre of the toe.
    # Every analytic sample lies outside the rail since its squared radius
    # is (R+gap)^2+extension^2, including the underside of the claw.
    beta = theta*(1.-reach)
    extension = (RAIL_RADIUS+.00055)*(theta-beta)
    radial = RAIL_RADIUS+gap
    x = radial*sin(beta)+extension*cos(beta)
    z = radial*cos(beta)-extension*sin(beta)-RAIL_RADIUS
    return Vector((direction*x, y*(1.+.126*reach*theta), z))


def _digit(bird, parent, side, number, label, skin, horn):
    samples = list(_digit_rows(side, number))
    shell = Shell()
    base = [(_roll(*s[:4], 0.), s[4]) for s in samples]
    shell.strip([base[i:i+32] for i in range(0, len(base), 32)], caps=True)
    obj = bird.mesh(label+" | "+_DIGITS[number][0], shell, skin, parent)
    obj.data.materials.append(horn)
    for face in obj.data.polygons:
        if min(face.vertices) >= 104*32:
            face.material_index = 1
    previous, keys = None, []
    for k in range(1, _STEPS+1):
        points = [_roll(*s[:4], k/_STEPS) for s in samples]
        key = shape(obj, f"Unroll {k}/{_STEPS}", points)
        if previous is not None:
            key.relative_key = previous
        keys.append(key)
        previous = key
    return obj, keys


def _aim(v):
    return Euler((-atan2(v.y, hypot(v.x, v.z)), atan2(v.x, v.z), 0.))


class Legs:
    def __init__(self, bird):
        skin = material("Scutes | Blue grey", .51, grain=7640., bump=.000027)
        horn = material("Talons | Dry horn", .34, grain=4830., bump=.000012)
        cuff = material("Thigh | Down at hock", .79, grain=5410., bump=.000048)
        bird.feet = tuple(bird.empty(label+" | Load") for label in ("Near", "Far"))
        self.controls, bird.contact_surfaces = [], []
        for side, label, parent in zip((-1, 1), ("Near", "Far"), bird.feet):
            pad, pivot = _shank(bird, parent, side, label, skin)
            cover = _cuff(bird, parent, label, cuff)
            _fringe(bird, pivot, label, side, cuff)
            digits = [_digit(bird, parent, side, j, label, skin, horn) for j in range(4)]
            bird.contact_surfaces.append((pad, *(obj for obj, _ in digits)))
            self.controls.append((parent, side, pivot, cover, [keys for _, keys in digits]))

    def key(self, frame, p):
        for foot, control in zip(p.feet, self.controls):
            parent, side, pivot, cover, digits = control
            animate(parent, "location", foot.position, frame)
            animate(parent, "rotation_euler", foot.rotation, frame)
            inverse = foot.rotation.to_matrix().transposed()
            knee = p.body_world(Vector((-.003, side*.0078, -.006)))
            guide = p.body_world(Vector((-.009, side*.0085, -.008)))
            axis = (inverse @ (guide-foot.position)-_PIVOT).normalized()
            animate(pivot, "rotation_euler", _aim(axis), frame)
            hock = _PIVOT+axis*(_TARSUS-.00075)
            bridge = inverse @ (knee-foot.position)-hock
            animate(cover, "location", hock, frame)
            animate(cover, "rotation_euler", _aim(bridge), frame)
            animate(cover, "scale", (1., 1., bridge.length/.012), frame)
            for keys, reach in zip(digits, foot.reach):
                for j, key in enumerate(keys):
                    animate(key, "value", min(1., max(0., _STEPS*reach-j)), frame)


def _surface_gap(obj, graph, origin):
    """Signed contact against the Y cylinder, including triangle interiors."""
    import numpy as np

    evaluated = obj.evaluated_get(graph)
    mesh = evaluated.data
    points = np.empty(3*len(mesh.vertices), dtype=np.float32)
    mesh.vertices.foreach_get("co", points)
    transform = np.asarray(evaluated.matrix_world, dtype=np.float64)[[0, 2]]
    xz = points.reshape(-1, 3) @ transform[:, :3].T + transform[:, 3]
    xz -= (origin[0], origin[2]-RAIL_RADIUS)
    if not np.isfinite(xz).all():
        raise ValueError(f"{obj.name} has an invalid evaluated position")
    # A quad diagonal can flip as it flexes. Read the actual triangulation.
    mesh.calc_loop_triangles()
    ids = np.empty(3*len(mesh.loop_triangles), dtype=np.int32)
    mesh.loop_triangles.foreach_get("vertices", ids)
    corners = xz[ids.reshape(-1, 3)]
    edges = np.roll(corners, -1, axis=1)-corners
    cross = corners[:, :, 0]*edges[:, :, 1]-corners[:, :, 1]*edges[:, :, 0]
    if np.any(np.all(cross > 1e-16, axis=1) | np.all(cross < -1e-16, axis=1)):
        return -RAIL_RADIUS
    dd = np.einsum("ijk,ijk->ij", edges, edges)
    t = -np.einsum("ijk,ijk->ij", corners, edges)/np.maximum(dd, 1.e-24)
    closest = corners+np.clip(t, 0., 1.)[:, :, None]*edges
    gap = float(np.sqrt(np.min(np.einsum("ijk,ijk->ij", closest, closest))))-RAIL_RADIUS
    if origin == RAIL_TOP:
        low = xz[:, 1] < RAIL_RADIUS+.013
        if np.any(xz[low, 0] > .016):
            raise ValueError(f"{obj.name} exceeds the feeder clearance envelope")
    return gap


def check_contact(ctx, subdivisions):
    """Inspect native keys and modifiers only within this study's handles."""
    import bpy

    bird = ctx.bird
    bite, depart = bird.pose.bite, bird.pose.depart
    windows = ((LAUNCH-8, LAUNCH+3, TAKEOFF), (CONTACT-16, SECOND_CONTACT+11, RAIL_TOP),
               (bite-3, bite+2, RAIL_TOP), (depart-8, depart+3, RAIL_TOP))
    report = []
    for start, end, origin in windows:
        lo, hi = max(ctx.first, start), min(ctx.last, end)
        if lo > hi:
            continue
        result = dict(first=lo, last=hi, samples=0, min_gap_m=[1., 1.], max_drift_m=0.)
        for tick in range(lo*subdivisions, hi*subdivisions+1):
            frame = tick/subdivisions
            ctx.scene.frame_set(int(frame), subframe=frame-int(frame))
            graph = bpy.context.evaluated_depsgraph_get()
            result["samples"] += 1
            for i, surfaces in enumerate(bird.contact_surfaces):
                touch = (CONTACT, SECOND_CONTACT)[i]
                locked = frame <= LAUNCH or touch <= frame <= depart
                gaps = [_surface_gap(obj, graph, origin) for obj in surfaces]
                least = min(gaps)
                result["min_gap_m"][i] = min(result["min_gap_m"][i], least)
                if least < -.000005 or (locked and abs(gaps[0]) > .000005):
                    raise ValueError(f"Bad grip at {frame} on foot {i}, gaps {gaps}")
                if not locked and least <= 0.:
                    raise ValueError(f"Early or late contact at {frame} on foot {i}")
                if locked:
                    sign = (-1, 1)[i]*(-1 if frame >= bird.pose.return_cut else 1)
                    target = Vector(origin)+Vector((0., sign*.010, 0.))
                    actual = bird.feet[i].evaluated_get(graph).matrix_world.translation
                    drift = (actual-target).length
                    result["max_drift_m"] = max(result["max_drift_m"], drift)
                    if drift > .000002:
                        raise ValueError(f"Pad {i} slid {drift} m at {frame}")
                if frame == CONTACT+1:
                    result.setdefault("gaps_at_683_m", []).append(gaps[0])
                    if abs(gaps[0]-.000925*i) > .000005:
                        raise ValueError(f"Check the visible separation of pad {i} at 683")
        report.append(result)
    return report
