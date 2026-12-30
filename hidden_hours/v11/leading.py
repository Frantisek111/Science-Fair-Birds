"""Close plumage and the feathered skin tensioned across the elbow."""
from array import array
from math import cos, sin, tau
from random import Random

from mathutils import Vector as V

from . import groom, vane
from .anatomy import Shell

# Longitudinal dimension and two ellipse radii of the buried soft tissues.
# Dimensions are in mm in these construction functions.
_ARMS = ((16.65, 3.64, 1.68), (19.42, 3.08, 1.32), (15.88, 1.93, .93))
_UNIT = V((1., 0., 0.))


def _position(index, t, a):
    """Taper at both ends. The remiges supply the longer trailing edge."""
    length, breadth, depth = _ARMS[index]
    f = min(.9997, max(.0003, t))
    arch = sin(f*tau*.5)**.38
    profile = (.13+.87*arch)*(1.-.19*f)
    b = breadth*profile
    h = depth*profile
    along = -.77+(length+1.54)*t
    if index in (1, 2):
        # A tapered elbow and a tapered palm met end to end at the carpus.
        # Overlap the fleshy part on both sides of that pivot. The trailing
        # side carries more depth where the thumb and primaries diverge.
        d = length-along if index == 1 else along
        shoulder = groom.smooth(-.76, -.18, d)*groom.smooth(6.7, .36, d)
        b += shoulder*max(0., 2.43-.13*sin(a)-b)
        h += shoulder*max(0., 1.24-.087*sin(a)-h)
    normal = V((-.2*cos(f*tau*.5), h*cos(a), b*sin(a))).normalized()
    p = V((along, b*cos(a), h*sin(a)*(.95+.05*cos(2*a))))
    return p, normal


def _pigment(index, t, a):
    dark = vane.SLATE.lerp(vane.MOSS, .76 if index == 0 else .05)
    dark = dark.lerp(vane.ASH, .132+.079*sin(3.83*t+7.*a))
    light = vane.ASH.lerp(vane.SILVER, .25+.24*t)
    return dark.lerp(light, .44*(1.-sin(a)))*(.85+.07*sin(8*a+11*t))


def _coat(bird, parent, index, label, side, brush, detailed):
    rng = Random(19729+index*300+side)
    field = groom.Fibres()
    attempts = (1900, 1640, 1020)[index]
    # The arm and the hand point towards the rump when folded. The forearm
    # returns toward the face, so its contour tips must point in reverse.
    direction = -1. if index == 1 else 1.
    if not detailed:
        attempts = int(.47*attempts)
    for i in range(attempts):
        t = (i+rng.random())/attempts
        a = rng.uniform(-tau*.5, tau*.5)
        step = direction*rng.uniform(.069, .172)*(1.-.16*index)
        sweep = rng.uniform(-.17, .19) - .31*side*cos(a) + .09*sin(17*t+4*a)
        base, nb = _position(index, t, a)
        mid, nm = _position(index, t+.52*step, a+.61*sweep)
        end, ne = _position(index, t+step, a+sweep)
        tangent = (end-base).cross(nm).normalized()
        if tangent.length_squared < .98:
            tangent = _UNIT.cross(nm).normalized()
        thickness = rng.uniform(.26, .64)*(1.-.133*index)
        normal_end = nm.lerp(ne, .63).normalized()
        width = rng.uniform(.166, .34)
        tint = _pigment(index, t, a)*rng.uniform(.83, 1.12)
        # One loose tip plus several narrow barb ribbons sharing its flow.
        for j in range(6 if detailed else 4):
            q = width*rng.uniform(-1., 1.) if j else 0.
            length = rng.uniform(.88, 1.19) if j else .9
            h = thickness*(rng.uniform(.74, 1.38) if j else .72)
            v = tangent*q
            root = base-.052*nb+.25*v
            crest = mid+.74*h*nm+.87*v
            last = end+(end-mid)*(2.*length-2.)+h*normal_end+v
            weight = width*.64 if not j else rng.uniform(.019, .042)
            field.tuft(root*.001, crest*.001, last*.001, nm, tangent, weight*.001,
                       tint*rng.uniform(.92, 1.11), rng.uniform(.51, .67),
                       (0., 0., 0.), rng.uniform(.92, 1.15), root_width=.42)
    return field.publish(bird, label+" | Marginals", brush, joint=parent)


def build(bird, parent, index, label, side, material, brush, detailed):
    """A closed, pigmented core stays just beneath the directional feather layer."""
    parts, rows = Shell(), []
    for i in range(29):
        t = i/28.
        row = []
        for j in range(40):
            a = tau*j/40
            p, normal = _position(index, t, a)
            row.append(((p-.042*normal)*.001, _pigment(index, t, a)))
        rows.append(row)
    parts.strip(rows, caps=True)
    skin = bird.mesh(label+" | Skin", parts, material, parent)
    return skin, _coat(bird, parent, index, label, side, brush, detailed)


def wrist_line(z, side):
    """Front edge of the folded blue plumage in the thorax profile, in mm."""
    u = min(2.9, max(-6.6, z+1.))
    return (6.37+.69*u-.077*u*u
            +.087*sin(1.72*z+.49*side)+.057*cos(3.43*z))


def tuck(obj, origin, rotation, side, *, under_palm=False):
    """Seat the elbow and palm together at rest, leaving the long shafts free."""
    obj.shape_key_add(name="Basis", from_mix=False)
    closed = obj.shape_key_add(name="Seated wrist", from_mix=False)
    points = array('f', [0.])*(3*len(obj.data.vertices))
    obj.data.vertices.foreach_get("co", points)
    # Map each joint's local metres to the same folded X,Z profile in mm.
    # All depths at one station move together, so the feather layer stays
    # outside the core and its thin edge keeps its full cross section.
    matrix = rotation.to_matrix()
    xx, xy, xz = matrix[0]*1000.
    zx, zy, zz = matrix[2]*1000.
    dx, dy, dz = rotation.inverted() @ V((0., -side*.001, 0.))
    for k in range(0, len(points), 3):
        u, v, w = points[k], points[k+1], points[k+2]
        if under_palm:
            # Closed elbow and palm point in nearly opposite directions.
            # The bridging tips roll under the palm, within its soft core.
            u, v, w = .00105+.16*u, .21*v, .21*w
            points[k], points[k+1], points[k+2] = u, v, w
        z = origin.z + zx*u + zy*v + zz*w
        x = origin.x + xx*u + xy*v + xz*w
        if z >= 2.7 or x < -5.:
            continue
        edge = wrist_line(z, side)
        weight = groom.smooth(2.7, .32, z)*groom.smooth(edge-2.27, edge+1.67, x)
        shift = (1.72+.76*groom.smooth(-1.85, -5.7, z))*weight
        points[k] += shift*dx
        points[k+1] += shift*dy
        points[k+2] += shift*dz
    closed.data.foreach_set("co", points)
    return closed


def _carpus(side, detailed):
    """Short feathers crossing the joint. Local X is zero at the carpus."""
    rng = Random(28501+side)
    field = groom.Fibres()

    def surface(x, angle):
        j = 1 if x < 0. else 2
        length = _ARMS[j][0]
        station = x+length if j == 1 else x
        p, n = _position(j, (station+.77)/(length+1.54),
                         angle if side < 0 else .5*tau-angle)
        p.x = x
        return p, n

    count = 384 if detailed else 152
    for i in range(count):
        # Cover the full arc including the ventral edge of the thumb.
        # Stagger the roots on the forearm and fan over the palm.
        a = tau*(i+rng.random())/count
        arc = -.48*cos(a)+rng.uniform(-.29, .28)
        b, nb = surface(rng.uniform(-2.51, -.91), a)
        m, nm = surface(rng.uniform(.09, .66), a+.57*arc)
        p, nt = surface(rng.uniform(1.38, 3.65), a+arc)
        tangent = (p-b).cross(nm).normalized()
        light = groom.smooth(.12, -.86, sin(a))
        pigment = vane.SLATE.lerp(vane.ASH, .105+.64*light)
        pigment = pigment.lerp(vane.SILVER, light*(.15+.09*sin(5.*a)))
        # The dark edge continues onto the separate alula. Several fine
        # tips interrupt each wider vane and soften the carpal outline.
        pigment *= rng.uniform(.72, 1.14)*(1.-.26*groom.smooth(.53, .95, cos(a)))
        width = rng.uniform(.13, .29)
        loft = rng.uniform(.37, .82)
        for k in range(5 if detailed else 3):
            v = tangent*(rng.uniform(-width, width) if k else 0.)
            h = loft*(rng.uniform(.83, 1.23) if k else .86)
            end = p+(p-m)*rng.uniform(-.19, .23)+.53*h*nt+v
            field.tuft((b-.096*nb+.17*v)*.001, (m+h*nm+.69*v)*.001, end*.001,
                       nm, tangent, (.78*width if not k else rng.uniform(.017, .042))*.001,
                       pigment, rng.uniform(.52, .69), (1., .42, 0.), rng.uniform(.88, 1.14),
                       root_width=.58)
    return field


class Carpal:
    """Two moving bases share one pivot. Roots on forearm, tips on hand."""

    def __init__(self, bird, parent, label, side, brush, detailed, origin, rotation):
        field = _carpus(side, detailed)
        obj = field.publish(bird, label+" | Carpal tips", brush, joint=parent)
        self.closed = tuck(obj, origin, rotation, side, under_palm=True)
        self.keys = []
        # In palm coordinates, the elbow end rotates about the very same
        # wrist. Blend each point p as p + weight*(R-I)p. R varies per pose.
        # Each fixed displacement below is one coefficient of that matrix.
        for i in range(3):
            for j in range(3):
                shape = obj.shape_key_add(name=f"Forearm {i+1}.{j+1}", from_mix=False)
                shape.slider_min, shape.slider_max = -2., 1.
                coords = field.xyz[:]
                coords[i::3] = array("f", (p+w*q for p, q, w in
                                           zip(field.xyz[i::3], field.xyz[j::3], field.weights)))
                shape.data.foreach_set("co", coords)
                self.keys.append((i, j, shape))

    def pose(self, frame, spread, forearm_in_palm):
        opened = groom.smooth(.096, .72, spread)
        self.closed.value = 1.-opened
        self.closed.keyframe_insert(data_path="value", frame=frame)
        transform = forearm_in_palm.to_matrix()
        for i, j, key in self.keys:
            key.value = opened*(transform[i][j]-float(i == j))
            key.keyframe_insert(data_path="value", frame=frame)


# Local dimensions of the unfolded template, in mm. X climbs from the
# shoulder to the wrist. The bend of the elbow lies on its positive Y side.
_SPAN, _BEND, _DEPTH = 30., 13.2, 9.1


def _edge(t, a, side):
    """Short, rounded nose and a cambered return over both arm segments."""
    f = min(.9998, max(.0002, t))
    arch = sin(tau*.5*f)**.46
    # Carry the short feathered skin over the joint where the two
    # tapered arm sections used to expose a pinch at full reach.
    carpus = groom.smooth(.63, .935, f)*groom.smooth(1.046, .932, f)
    elbow = min(f*_SPAN/_BEND, (1.-f)*_SPAN/(_SPAN-_BEND))
    root = -1.32*arch-.90*carpus
    back = _DEPTH*elbow+1.64*arch+.74*carpus
    u = .5+.5*cos(a)
    h = (1.42+.49*(1.-u))*arch+.54*carpus
    z = h*sin(a)+side*(.35-.31*u)*arch
    p = V((t*_SPAN, root+(back-root)*u, z))
    n = V((-.12*cos(.5*tau*f), h*cos(a), .5*(back-root)*sin(a))).normalized()
    return p, n


def _margin(t, a, side):
    # The upper row passes from the olive back to the grey wrist. A narrow
    # warm lining lies on the underside of the armpit in the braking pose.
    outer = groom.smooth(.03, .61, t)
    upper = vane.MOSS.lerp(vane.SLATE, .19+.75*outer)
    lower = vane.ASH.lerp(vane.SILVER, .28+.27*t)
    lower = lower.lerp(vane.MOSS, .34*(1.-outer))
    return upper.lerp(lower, groom.smooth(.33, -.44, side*sin(a)))


def _small_coverts(bird, parent, label, side, brush, detailed):
    field = groom.Fibres()
    rng = Random(83913+side)
    count = 1420 if detailed else 428
    for i in range(count):
        t = .015+.97*(i+rng.random())/count
        face = 1. if i%2 else -1.
        a = face*rng.uniform(.49, 3.43)
        step = rng.uniform(.033, .097)*(.66-t)+rng.uniform(-.027, .059)
        step = min(1.014-t, max(-.014-t, step))
        arc = min(abs(a)-.045, rng.uniform(.41, .93))
        b, nb = _edge(t, a, side)
        m, nm = _edge(t+.48*step, a-.46*face*arc, side)
        p, tip_normal = _edge(t+step, a-face*arc, side)
        tangent = (p-b).cross(nm).normalized()
        if tangent.length_squared < .98:
            continue
        colour = _margin(t, a, side)*rng.uniform(.74, 1.15)
        extent = rng.uniform(.14, .29)
        for k in range(4 if detailed else 2):
            h = rng.uniform(.19, .45)
            v = tangent*(rng.uniform(-extent, extent) if k else 0.)
            tip = p+(p-m)*rng.uniform(-.24, .38)+h*tip_normal+v
            field.tuft((b-.073*nb+.19*v)*.001, (m+.92*h*nm+.69*v)*.001,
                       tip*.001, nm, tangent, (.67*extent if not k else rng.uniform(.019, .042))*.001,
                       colour, rng.uniform(.50, .72), (0., 0., 0.), rng.uniform(.86, 1.11))
    return field.publish(bird, label+" | Leading coverts", brush, joint=parent)


def _anchors(obj):
    """Two endpoint displacements and one elbow shear, common to shell and plumage."""
    obj.shape_key_add(name="Basis", from_mix=False)
    coords = array("f", [0.])*(3*len(obj.data.vertices))
    obj.data.vertices.foreach_get("co", coords)
    # Stored positions are metres. Multiplying the following weights
    # (barycentric coordinates scaled by .001) by 25 mm gives metres.
    elbow = [y/_DEPTH for y in coords[1::3]]
    wrist = [(x-h*_BEND)/_SPAN for x, h in zip(coords[::3], elbow)]
    keys = []
    for label, offset, weights in (("Wrist reach", 0, wrist), ("Elbow station", 0, elbow),
                                   ("Trailing edge", 1, elbow)):
        shape = obj.shape_key_add(name=label, from_mix=False)
        shape.slider_min, shape.slider_max = -1., 1.
        target = coords[:]
        target[offset::3] = array("f", (p+25.*w for p, w in zip(coords[offset::3], weights)))
        shape.data.foreach_set("co", target)
        keys.append(shape)
    return keys


class Propatagium:
    """Continuous feathered fold around the shoulder, elbow and wrist triangle."""

    def __init__(self, bird, parent, side, label, material, brush, detailed):
        self.parent = bird.empty(label+" | Propatagium", parent)
        self.parent.rotation_mode = "QUATERNION"
        shell = Shell()
        rows = []
        for i in range(58):
            t = i/57.
            row = []
            for j in range(40):
                a = tau*j/40.
                p, n = _edge(t, a, side)
                row.append(((p-.034*n)*.001, _margin(t, a, side)))
            rows.append(row)
        shell.strip(rows, caps=True)
        core = bird.mesh(label+" | Leading fold", shell, material, self.parent)
        fringe = _small_coverts(bird, self.parent, label, side, brush, detailed)
        self.keys = [_anchors(o) for o in (core, fringe)]

    def pose(self, frame, wrist, elbow):
        axis = wrist.normalized()
        span = wrist.length
        station = elbow.dot(axis)
        depth = (elbow-station*axis).length
        values = ((span-_SPAN)/25., (station-_BEND)/25., (depth-_DEPTH)/25.)
        if min(depth, span) < .3 or max(map(abs, values)) > 1.:
            raise ValueError(f"Check leading fold at {frame}")
        for keys in self.keys:
            for shape, weight in zip(keys, values):
                shape.value = weight
                shape.keyframe_insert(data_path="value", frame=frame)
