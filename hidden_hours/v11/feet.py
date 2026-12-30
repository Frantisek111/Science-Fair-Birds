"""A plantar cushion, hock and four independently rolling digits per foot."""
from math import atan2, ceil, cos, exp, hypot, pi, sin, tau
from random import Random

from mathutils import Euler, Vector

from .anatomy import Shell, _section, animate, hook, keratin_finish, material, rgb, shape
from .contract import CONTACT, LAUNCH, RAIL_RADIUS, RAIL_TOP, SECOND_CONTACT, TAKEOFF
from .motion import ease


_PIVOT = Vector((0., 0., .00132))
_TARSUS = .0184
_BLUE, _SCALE, _FOLD = rgb("525e6b"), rgb("9ba9b6"), rgb("353239")
_SOLE, _DUST = rgb("96806e"), rgb("705b4a")
_HORN, _EDGE, _QUICK = rgb("393837"), rgb("7c7b74"), rgb("85736c")
_STEPS = 4
_PAD = (
    # Height, anterior and lateral radii, centre X in mm.
    (0., .055, .105, 0.), (.026, .625, 1.28, .013),
    (.19, 1.34, 1.775, .052), (.49, 1.727, 2.04, .052),
    (.93, 1.81, 2.08, .09), (1.38, 1.686, 2.026, .111), (1.7, 1.51, 1.94, .09),
    (2.18, 1.15, 1.48, -.08), (2.94, .988, 1.12, -.046),
    (4.38, .824, .86, -.039), (7.5, .732, .742, -.073),
    (10.4, .715, .701, -.042), (14.2, .765, .79, .017),
    (16.88, .884, .915, -.026), (18.41, 1.077, 1.015, -.088),
    (19.16, 1.203, 1.112, -.105), (19.72, 1.14, 1.011, -.08),
)


# From proximal crease to distal lip. Position, height in mm, overhang as a
# fraction of the interval and local pigment. Turn the lip back under itself
# on the exposed surface only. The plantar rows always advance monotonically.
_LIP = (
    (0., -.024, 0., .04), (.044, -.008, 0., .15), (.136, .016, 0., .43),
    (.42, .036, 0., .54), (.73, .055, 0., .63), (.873, .075, .023, .76),
    (.933, .079, .044, .96), (.958, .051, .012, .69),
    (.98, -.004, -.028, .17), (1., -.024, 0., .04),
)


def _plates(stations, step):
    """Spend extra rows on each turned edge, even on the short terminal scales."""
    for k, (start, end) in enumerate(zip(stations, stations[1:])):
        span = end-start
        for p, q in zip(_LIP, _LIP[1:]):
            n = ceil(abs(span)*(q[0]-p[0])/step)
            for j in range(n):
                f, height, advance, tone = (a+(b-a)*j/n for a, b in zip(p, q))
                yield start+span*f, height, span*advance, tone, k
    yield stations[-1], _LIP[-1][1], 0., _LIP[-1][3], len(stations)-2


def _cells(mm, a, phase):
    """Staggered small scales, continuous across the angular seam."""
    v = 2.89*mm+.16*sin(3.*a+.83*mm+phase)+.083*cos(7.*a-.91*mm)
    u = 13.*a/tau+.5*round(v)+.19*sin(2.*a+1.6*mm+phase)
    x, y = abs(u-round(u)), abs(v-round(v))
    d = max(x, y)+.34*min(x, y)
    return 1.-ease(.21, .56, d)


def _skin(plate, tone, cell, soft, stain, mottling):
    """Warm, compliant skin beneath a colder, weathered shield."""
    colour = _BLUE.lerp(_SCALE, .21+.57*plate*tone+.15*cell)
    colour = colour.lerp(_SOLE, .77*soft).lerp(_DUST, .47*stain)
    crease = plate*(1.-ease(.03, .48, tone))+(1.-plate)*.45*(1.-cell)
    colour = colour.lerp(_FOLD, .76*crease)*mottling
    hard = plate*tone
    finish = (.62-.19*hard+.061*crease, .087+.127*soft-.059*hard, .29+.11*hard)
    return colour, finish


def _shank(bird, parent, side, label, mat):
    shell, rows, weights, finish = Shell(), [], [], []
    # Long front plates give way to short, tightly stacked scales above
    # the metatarsal pad. Keep the low anchor and its cap exactly at zero.
    stops = (19.72, 17.45, 14.19, 11.46, 8.29, 5.79, 4.26, 3.38,
             2.81, 2.32, 1.91, 1.59, 1.30)
    heights = [(1.3*(i/26.)**1.72, 0., 0., 0., 0) for i in range(26)]
    heights.extend(reversed(list(_plates(stops, .078))))
    for z, lip, advance, tone, index in heights:
        width, depth, offset = _section(_PAD, z)
        shaft = ease(2.11, 4.38, z)*ease(19.72, 17.76, z)
        joint = ease(1.34, 2.12, z)*ease(5.35, 3.06, z)
        heel = ease(.026, .43, z)*ease(2.32, 1.17, z)
        row = []
        for j in range(56):
            a = tau*j/56.
            x, y = cos(a), sin(a)
            plate = ease(-.37, .42, x+.12*sin(2.4*z+side*y))*ease(1.39, 2.1, z)
            plate += (1.-plate)*joint*(.63+.16*y)
            skew = (.29*side*y+.093*sin(3.*a-.51*z))*(shaft+.31*joint)
            cell = _cells(z-.66*max(0., z-4.1), a, side)
            tendon = exp(-((x+.84+.038*sin(.7*z))/.132)**2)
            trough = ease(-.91, -.998, x)
            # The heel is low and broad with two soft lobes below the tendon.
            valley = heel*exp(-((x+.17)/.32)**2)
            relief = lip*plate+.057*shaft*tendon-.066*valley
            relief += .047*(cell-.46)*(1.-plate)*ease(.035, .21, z)*(1.-.6*shaft)
            relief += heel*(.051*sin(3.*a+side*.4)+.036*cos(5.*a-.41))
            stain = exp(-((z-6.1-side*1.3)/1.13)**2-((y-.7*side)/.32)**2)
            stain += .6*exp(-((z-13.25+side*.63)/.72)**2-((x-.51)/.32)**2)
            mottling = 1.+.093*sin(3.*a+2.7*z)+.12*sin(2.61*index+side)*plate
            pigment, surface = _skin(plate, tone, cell, ease(2.12, .12, z), stain, mottling)
            pigment = pigment.lerp(_FOLD, .4*shaft*trough+.31*valley)
            pigment = pigment.lerp(_SCALE, .52*shaft*tendon)
            p = .001*Vector((offset+x*(width+relief), y*(depth+relief),
                             z+skew+advance*plate))
            row.append((p, pigment))
            weights.append(ease(.00132, .00318, p.z))
            finish.append(surface)
        rows.append(row)
    shell.strip(rows, caps=True)
    obj = bird.mesh(label+" | Plantar pad and tarsus", shell, mat, parent)
    keratin_finish(obj, finish)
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
    shadow, straw, cream = rgb("716b5c"), rgb("b5ae8a"), rgb("dfdcc9")
    for i in range(64):
        a = tau*(i+rng.random())/64.
        n = Vector((cos(a), sin(a), 0.))
        along = Vector((-sin(a), cos(a), 0.))
        rear = .5*(1.-n.x)
        # Bury the fan roots inside the fully weighted end of the shank.
        root = n*rng.uniform(.00073, .00091)+Vector((-.00008, 0., _TARSUS-.00025))
        reach = rng.uniform(.00127, .00289)+rear*.00066
        outward = rng.uniform(.00021, .00087)
        twist = rng.uniform(-.00031, .00031)+.00044*n.y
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
    ("I | Hallux", -1, .14, -.68, 1.54, .665),
    ("II | Medial", 1, -1.18, -3.72, 1.30, .538),
    ("III | Central", 1, .02, .10, 1.65, .617),
    ("IV | Lateral", 1, 1.18, 4.12, 1.408, .559),
)
_SIDES = 40
# Broad dorsal shields narrow around the nail bed. Skin folds on the
# opposite side occur at the joints, independently of these boundaries.
_SHIELDS = (
    (0., .123, .265, .454, .625, .764, .848, .916, .966, 1.),
    (0., .136, .261, .368, .544, .696, .826, .901, .958, 1.),
    (0., .108, .223, .316, .451, .537, .667, .779, .842, .917, .969, 1.),
    (0., .133, .228, .364, .449, .556, .694, .804, .897, .96, 1.),
)
_FOLDS = ((.181, .818), (.169, .478, .823), (.158, .353, .595, .854),
          (.168, .301, .461, .654, .839))


def _nail(t, a, dorsal, lateral, phase):
    """Crescent in the same polar coordinates as the toe, in millimetres."""
    ridge = .5+.5*sin(7.*a+.65*sin(4.*a+phase)+1.4*t)
    r = .504*(1.-t)**.85+.013
    gap = .026+.092*(1.-t)+.21*sin(pi*t)
    gap += r*(1.+dorsal)*(.97+.05*ridge)
    # A deep dorsal keel and a narrower ventral edge, worn along the sides.
    half = lateral*r*(.716+.102*dorsal+.045*ridge)
    quick = ease(.55, 0., t)*ease(.88, -.8, dorsal)
    wear = .13+.24*ridge+.27*abs(lateral)-.27*ease(.62, 1., t)
    ink = _HORN.lerp(_EDGE, max(0., wear)).lerp(_QUICK, .71*quick)
    return gap, half, ink, (.343+.083*ridge, .025+.153*quick, .402-.04*quick)


def _digit_rows(side, number):
    """Shape in millimetres, then hand the solver signed Y and gap in metres."""
    _, direction, root, end, sweep, claw = _DIGITS[number]
    phase = 1.85*number+1.6*side
    stain_at = .41+.175*sin(phase)
    courses = list(_plates(_SHIELDS[number], .0093))
    for i in range(len(courses)+44):
        u, lip, advance, tone, index = courses[min(i, len(courses)-1)]
        nail = max(0., (i+1-len(courses))/44.)
        curve = .067+(sweep-.067)*u+claw*nail
        outward = side*(root+(end-root)*ease(0., 1., u)+.31*nail*end/4.)
        outward += .153*sin(pi*u)*sin(2.82*u+side+number)
        joint = min(_FOLDS[number], key=lambda v: abs(v-u))
        radius = .554+.18*ease(0., .139, u)-.204*u+.075*exp(-((u-.905)/.068)**2)
        for j in range(_SIDES):
            a = tau*j/_SIDES
            dorsal, lateral = sin(a), cos(a)
            plate = ease(-.14, .55, dorsal+.102*sin(19.*u+phase))*ease(.043, .172, u)
            skew = (.018*lateral*sin(8.7*u+phase)+.013*dorsal)*sin(pi*u)
            theta = curve+(sweep-.067)*plate*(advance+skew)
            d = u-joint+.009*lateral*side
            crease = exp(-(d/.014)**2)+.48*exp(-((d-.029)/.009)**2)
            knuckle = exp(-((d+.016)/.056)**2)
            soft = ease(.38, -.86, dorsal)
            cell = _cells(6.6*curve, a, phase)
            relief = lip*plate+(1.-plate)*(.056*(cell-.46)-.072*crease)
            r = radius+.098*knuckle
            half = lateral*(r*(.94+.08*soft)+relief)
            # Compress the under-surface into lobes. Keep the low vertices
            # on the old 4 µm envelope and carve each fold away from it.
            gap = .004+.063*crease+.43*ease(.165, 0., u)
            gap += r*(1.+dorsal)*(1.-.52*ease(-.34, -1., dorsal))
            gap += relief*max(0., dorsal)+.018*(1.-cell)*soft*ease(-1., -.73, dorsal)
            stain = exp(-((u-stain_at)/.105)**2-((lateral+.4*side)/.69)**2)
            mottling = (.97+.09*sin(3.*a+19.*u+phase)+.10*sin(index*3.71+phase)*plate
                        -.21*crease*(1.-plate))
            ink, finish = _skin(plate, tone, cell, soft, stain, mottling)

            # Let the horn grow out under an oblique last scale. Crossfade
            # the full section and optical properties before the old seam.
            bed = nail+(u-1.)*(sweep-.067)/claw-.058*dorsal-.037*lateral*side
            mix = ease(-.224, .104, bed)
            if mix:
                depth, width, colour, sheen = _nail(nail, a, dorsal, lateral, phase)
                gap += (depth-gap)*mix
                half += (width-half)*mix
                ink = ink.lerp(colour, mix)
                finish = tuple(b+(e-b)*mix for b, e in zip(finish, sheen))
            # Only the excess 63 µm of gathered skin can relax as the toe
            # straightens. The low envelope, horn and planted pad stay fixed.
            relax = .000042*crease*soft*(1.-mix)
            yield (direction, theta, gap*.001, (outward+direction*half)*.001,
                   ink, finish, relax)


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


def _digit(bird, parent, side, number, label, skin):
    samples = list(_digit_rows(side, number))
    shell = Shell()
    base = [(_roll(*s[:4], 0.), s[4]) for s in samples]
    shell.strip([base[i:i+_SIDES] for i in range(0, len(base), _SIDES)], caps=True)
    obj = bird.mesh(label+" | "+_DIGITS[number][0], shell, skin, parent)
    keratin_finish(obj, [s[5] for s in samples])
    previous, keys = None, []
    for k in range(1, _STEPS+1):
        reach = k/_STEPS
        points = [_roll(direction, theta, gap-reach*relax, y, reach)
                  for direction, theta, gap, y, _, _, relax in samples]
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
        skin = material("Scutes to talons | Blue grey", .56, grain=10840., bump=.000031,
                        keratin=True)
        cuff = material("Thigh | Down at hock", .79, grain=5410., bump=.000048)
        bird.feet = tuple(bird.empty(label+" | Load") for label in ("Near", "Far"))
        self.controls, bird.contact_surfaces = [], []
        for side, label, parent in zip((-1, 1), ("Near", "Far"), bird.feet):
            pad, pivot = _shank(bird, parent, side, label, skin)
            cover = _cuff(bird, parent, label, cuff)
            _fringe(bird, pivot, label, side, cuff)
            digits = [_digit(bird, parent, side, j, label, skin) for j in range(4)]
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
