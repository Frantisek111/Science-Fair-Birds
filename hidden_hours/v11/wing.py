"""A three-joint folding wing with separately posed feather shafts."""
from dataclasses import dataclass
from math import cos, pi, radians, sin
from types import SimpleNamespace

from mathutils import Matrix, Quaternion, Vector as V

from . import groom, leading, mantle, vane
from .anatomy import material as lining
from .groom import smooth


# Numbered outwards from P1 at the wrist. The root is buried in the hand.
PRIMARY = (60., 61., 63., 68., 71., 70.5, 69., 66., 53., 24.)
SECONDARY = (59., 58.5, 58., 56.5, 54.5, 51.5, 48.5, 37.5, 27.5)
RECTRIX = (65., 65., 65.5, 65., 64., 62.)
X = V((1., 0., 0.))
Z = V((0., 0., 1.))


def _mirror(v, side):
    return V((v.x, side*v.y, v.z))


def _span(angle):
    return V((0., cos(angle), sin(angle)))


def _upper(angle):
    return V((0., -sin(angle), cos(angle)))


def _rotation(along, normal):
    x = along.normalized()
    y = normal.cross(x).normalized()
    if y.length_squared < .9:
        raise ValueError("Check feather roll axis")
    return Matrix((x, y, x.cross(y))).transposed().to_quaternion()


def _key(obj, frame, location, rotation):
    if rotation.dot(obj.rotation_quaternion) < 0:
        rotation.negate()
    obj.location, obj.rotation_quaternion = location, rotation
    obj.keyframe_insert(data_path="location", frame=frame)
    obj.keyframe_insert(data_path="rotation_quaternion", frame=frame)


def _flex(obj, frame, value):
    if obj.data.shape_keys is not None:
        key = obj.data.shape_keys.key_blocks["Load at tip"]
        key.value = max(-1., min(1., value))
        key.keyframe_insert(data_path="value", frame=frame)


@dataclass
class Fold:
    """Canonical +Y wing. Points are body-local millimetres."""
    shoulder: V
    elbow: V
    wrist: V
    knuckle: V
    cover: V
    fore: V
    hand: V
    span: V
    sweep: V
    upstroke: float
    spread: float
    brake: float
    phase: float


def _joint(a, b, t, length):
    """Spherical interpolation avoids collapsing a segment midway through folding."""
    return a.normalized().slerp(b.normalized(), t)*length


def joints(pose, side, hinge):
    phase = pose.phase + side*(.055+.032*pose.brake)
    s = pose.spread
    rising = max(0., -sin(phase))**1.65
    brake = pose.brake
    # The upper arm reverses first, then forearm, then the hand.
    shoulder = _mirror(hinge, side)*1000.
    beat = .88*cos(phase)+.038*side+brake*.22
    fore = 1.02*cos(phase-.22)+brake*.14
    hand = 1.13*cos(phase-.38)+brake*.11
    e0 = V((-16., 2.45, -3.72))
    e1 = (-8.6-2.85*rising)*X+15.0*_span(beat)
    elbow = shoulder+_joint(e0, e1, s, 16.65)
    w0 = V((16.65, 1.58, -9.43))
    w1 = (8.95+3.1*brake)*X + (17.7-5.3*rising)*_span(fore)
    wrist = elbow+_joint(w0, w1, s, 19.42)
    m0 = V((-15.6, -.95, -2.35))
    m1 = (1.9-10.2*rising+1.6*brake)*X + 15.8*_span(hand)
    knuckle = wrist+_joint(m0, m1, s, 15.88)
    folded = V((.03, .965, .265)).normalized()
    # Twist the underside toward the air on recovery.
    def plane(angle, twist):
        n = (_upper(angle) + X*twist).normalized()
        return folded.slerp(n, s)
    cover_plane = plane(beat, -.18*brake)
    fore_plane = plane(fore, .12*sin(phase)-.26*brake)
    palm = plane(hand, .29*sin(phase-.12)-.29*brake)
    span = _span(fore)
    sweep = _span(hand)
    return Fold(shoulder, elbow, wrist, knuckle, cover_plane, fore_plane,
                palm, span, sweep, rising, s, brake, phase)


@dataclass(frozen=True)
class Tract:
    kind: str
    count: int
    width: float
    joint: int


TRACTS = (Tract("P", 10, 8.6, 2), Tract("S", 9, 9.6, 1),
          Tract("Carpal", 8, 4.12, 2), Tract("Greater", 9, 5.34, 1),
          Tract("Median", 11, 5.10, 1), Tract("Lesser", 14, 4.25, 1),
          Tract("Under", 12, 5.9, 1), Tract("Alula", 3, 4.15, 2),
          Tract("Scapular", 12, 4.75, 0), Tract("Axillary", 9, 4.93, 0),
          Tract("Palm lining", 8, 4.96, 2))


def _flank(x, z):
    """Outer surface of the folded wing in body space, before layering."""
    rear = max(0., -x-3.)
    y = 17.73 - .009*min(26., rear)**2 - .166*max(0., rear-26.)
    y -= .036*max(0., x-2.6)**2 + 2.92*smooth(1.05, 11., x)
    # Roll from the waist onto the shoulder and from the primaries to the hip.
    y -= .018*(z+.38)**2 + .035*max(0., z-7.5)**2 + 1.91*smooth(6.5, 14., z)
    return max(3.21, y)


def _depth(kind, u):
    # The next higher row covers the base, leaving the pale tips visible.
    return {"P": -.86+.43*u, "S": -.16+1.12*u, "Greater": 1.06+.7*u,
            "Median": 1.7+.61*u, "Lesser": 2.12+.47*u,
            "Scapular": 2.11+.54*u, "Under": -3.08-.32*u,
            "Carpal": .45+.39*u, "Alula": 1.49+.15*u,
            "Axillary": -3.76-.26*u, "Palm lining": -2.91-.33*u}[kind]


def _rest(kind, index, u):
    """Fold into a shallow fan, with the primaries lying *over* the tail."""
    wave = .112*sin(index*3.78+.19)+.068*cos(index*1.41-.34)
    if kind == "P":
        x, z = 5.32-14.35*u, -1.26-.84*u
        # The folded hand is above the tail, but the long inner margins
        # settle down over its upper surface beyond the back of the rump.
        # The small outermost primary stays high at the wrist.
        settle = smooth(27., 54., PRIMARY[index-1]-x)
        tx, tz = x-PRIMARY[index-1]+7., -1.12+1.16*u-3.74*settle
    elif kind == "S":
        x, z = 5.5-15.35*u, -.97+8.53*u
        tx, tz = x-SECONDARY[index-1]+4., -2.95+8.18*u+.39*sin(pi*u)
    elif kind == "Greater":
        x, z = 5.65-11.71*u, .12+8.3*u
        tx = -15.57-5.24*u+.126*cos(index*2.7)-.38*sin(pi*u)
        tz = -3.24+11.24*u+.46*sin(pi*u)
    elif kind == "Median":
        x, z = 6.88-12.65*u, 1.69+8.26*u
        tx, tz = -10.75-6.95*u, -.85+9.32*u
    elif kind == "Lesser":
        x, z = 7.24-13.84*u, 3.28+7.61*u
        tx, tz = -4.25-9.17*u, 1.45+7.29*u
    elif kind == "Under":
        x, z = 4.93-14.52*u, -1.+7.*u
        tx, tz = -10.-12.*u, -4.04+6.91*u
    elif kind == "Palm lining":
        # Fold underneath the primary coverts. Shorten toward the outer
        # digits and keep the pale tips above the folded trailing edge.
        x, z = 5.84-10.86*u, -.12-1.6*u
        tx, tz = x-13.29+4.81*u, -3.08-.32*u
    elif kind == "Axillary":
        # These tuck between the flank and the inner wing. Keep them
        # shy of the lower edge so white underwing never rims the wrist.
        x, z = 5.26-12.14*u, 5.24+3.01*u
        tx, tz = -11.21-12.65*u, -.46+4.13*u
    elif kind == "Carpal":
        x, z = 6.41-10.55*u, .19-1.6*u
        tx, tz = -8.81-8.74*u, -4.3+.11*u
    elif kind == "Alula":
        x, z = 7.54-1.83*u, 2.22-2.68*u
        tx, tz = -.35-8.2*u, -3.45-.67*u
    else:
        x, z = 6.38-8.28*u, 12.34-4.45*u
        tx, tz = -14.97-2.03*u, 9.32-3.74*u
    h = _depth(kind, u)
    return V((x, _flank(x, z)+h-1.48, z)), V((tx, _flank(tx, tz)+h, tz+wave))


def _air(kind, index, u, f):
    """Feather attachments follow the respective elbow, wrist or palm."""
    if kind in {"P", "Carpal", "Alula", "Palm lining"}:
        normal = f.hand
        base = f.wrist.lerp(f.knuckle, .05+.94*u)
        if kind == "Alula":
            # Keep the thumb feathers on the leading surface in cruise.
            # A small slot opens above the palm as the bird brakes.
            # Keep the three vanes close together along the moving ridge
            # in cruise. Retain the fully separated braking position.
            base = f.wrist+X*(.48+.65*u+(1.62+.30*u)*f.brake)
            base += normal*(.36+.45*u+.7*f.brake)
            theta = 95.+6.2*u+(12.+8.8*u)*f.brake
            rise = .047+.12*f.brake
        elif kind == "Palm lining":
            # The first vane crosses behind the last forearm covert.
            # Keep the palm and its short row together on the upstroke.
            base = f.wrist.lerp(f.knuckle, .012+.852*u)
            base -= normal*(.63+.18*sin(pi*u))
            theta = 13.41+58.63*u+.91*sin(1.48*index)
            theta += f.brake*(5.+11.*u)-f.upstroke*(7.+24.*u)
            rise = -.051+.016*sin(2.27*index)
        else:
            if kind == "P":
                theta = (21., 29., 37., 46., 56., 67., 77., 87., 97., 104.)[index-1]
                rise = .035+.055*u
            else:
                theta, rise = 24.+53.*u, .081
                base += X*.63+normal*.97
            theta += f.brake*(5.+11.*u)-f.upstroke*(7.+24.*u)
        angle = radians(theta)
        direction = -cos(angle)*X + sin(angle)*f.sweep + rise*normal
    elif kind == "Scapular":
        base = f.shoulder.lerp(f.elbow, .053+.83*u)+f.cover*(1.12-.69*u)
        normal = f.cover
        direction = -X + f.span*(.029+.56*u)-.062*normal
    elif kind == "Axillary":
        # The underside needs its own cover between the shoulder and
        # elbow. The inner shafts lie against the body and the outer ones
        # spread onto the bases of the secondaries as the humerus lifts.
        normal = f.cover
        base = f.shoulder.lerp(f.elbow, .055+.89*u)-normal*(.23+.72*sin(pi*u))
        along = (f.elbow-f.shoulder).normalized()
        span = (along-X*along.x).normalized()
        direction = -X+span*(.114+.36*u)-normal*(.163-.083*u)
    else:
        normal = f.fore
        base = f.wrist.lerp(f.elbow, u)
        if kind == "S":
            angle = radians((14., 10.1, 7.3, 4.6, 2.1, -.4, -2.9, -6.3, -9.7)[index-1])
            rise = .019+.015*u
        else:
            # Bury the shafts in the forearm. The old roots stood in
            # front of its leading edge or crossed underneath it.
            base = f.wrist.lerp(f.elbow, .053+.884*u)
            d, h = {"Greater": (.02, .38), "Median": (.55, .63),
                    "Lesser": (1.02, .92), "Under": (.31, -.61)}[kind]
            depth = .34+.66*sin(pi*(.053+.884*u))**.61
            base += (X*d + h*normal)*depth
            angle = radians(16.-26.*u)
            rise = .024
            if kind == "Under":
                # The row changes sweep where the forearm meets the wrist.
                # Keep the ends against the lining as this shallow fan opens.
                rise = -.018-.026*u+.014*sin(1.69*index)
                angle += radians(3.21*sin(pi*u)+1.08*sin(2.18*index))
        direction = -cos(angle)*X + sin(angle)*f.span + rise*normal
    return base, direction.normalized(), normal


def _surface(kind, i, u, direction, normal, side, spread, phase):
    if kind == "Scapular":
        folded = V((.11, .689, .716)).normalized()
        normal = folded.slerp(normal, spread)
    basis = _rotation(direction, _mirror(normal, side))
    roll = .082*sin(1.37*i) + .11*(u-.5)
    if kind in vane.LINING:
        roll = .021*sin(1.19*i)+.046*(u-.5)
    if kind in {"P", "S"}:
        roll -= .42*(1.-spread)
        roll += .109*sin(phase-.34*u)*spread
    return Quaternion(direction, side*roll)@basis


def _over_rump(blade, x, height, web, u):
    """Turn a folded long web from the flank onto the upper tail, in mm.

    All shafts use the same body station. The webs therefore converge as a
    group, with the wider three tertials returning over the outer six.
    """
    secondary = blade.kind == "S"
    if secondary:
        turn = smooth(-17.8, -51.7, x)
        # A few long, separated pale rims run into a dark, tapered point.
        axial = -1.30 + 1.42*u + .73*smooth(.625, 1., u)
        width = .245 + .109*smooth(.69, 1., u)
        outward = -.54*web
    else:
        turn = smooth(-28.5, -64., x)
        axial = -2.01 + .74*u
        width = .28
        outward = .86-.55*web
    axial += .084*sin(1.48*blade.i+.51*blade.phase)
    return height+turn*(axial+width*web-height), turn*outward


def _seated(obj, blade, root, aim, u, inverse, guide):
    """Flex each web around a common flank, preserving the raised stem and barbs."""
    kind = blade.kind
    if obj.data.shape_keys is None:
        obj.shape_key_add(name="Basis", from_mix=False)
    seat = obj.shape_key_add(name="Flank camber", from_mix=False)
    dx = (aim-root).normalized().x
    offset = _depth(kind, u)
    if kind == "Greater":
        arc = .59*sin(pi*u)-.31+.142*cos(2.07*blade.i+.39*blade.phase)
        skew = .435+.067*cos(pi*u)+.033*sin(blade.phase)
    coords = []
    for i, (x, y, z) in enumerate(blade.xyz):
        # The stored field coordinate follows a single rachis station even
        # along each tilted barb and the several vertices across its shaft.
        t = blade.space[i*3]/(blade.length*11.7)
        mm = 1000.*x
        s = min(1., max(0., mm/blade.length))
        line = blade.curve*blade.length*t*t*(1.-.49*blade.outer*t*t)
        rise = blade.camber(t)
        v = 1000.*blade.side*y-line
        tilt = (aim.z-root.z)/blade.length
        x1 = root.x+mm*dx+tilt*.73*v
        # The inner web of the last tertials turns over onto the wedge
        # of the rump. Their edges present as narrow lines in profile.
        sweep = sin(pi*s)
        width = .69 if blade.long else .87
        if kind == "S":
            width *= 1.-.56*smooth(.627, .98, u)*smooth(.05, 2.67, v)
        z1 = root.z+(aim.z-root.z)*s+.43*sweep+v*width
        turn = 0.
        if blade.long:
            z1 -= (1.25-.91*u)*sweep*s
            z1, turn = _over_rump(blade, x1, z1, v, u)
        elif kind == "Greater":
            # The visible ends travel on a shallow curve. The centre
            # reaches a little farther across the secondary shafts than
            # either end, with small offsets between adjacent vanes.
            wear = .065*sin(3.21*v+blade.phase)
            x1 -= (skew*v+arc+wear)*smooth(.47, .96, t)
        # Exposed rims retain the local cambers and their small stem relief.
        # The deep part enters the leading-edge plumage instead of a gap.
        # A feather's leading margin lies over the preceding one. Prevent
        # the full flight camber from swallowing that fine pale selvage.
        relief = 1000.*z-rise
        if kind == "S":
            relief = .184*relief - .085*v - .061*max(0., v-.84)**2*smooth(.62, .99, u)
        elif kind == "P":
            relief = .218*relief - .041*v
        elif kind == "Greater":
            # Let the exposed lip rise near the vane that covers it.
            # Keep the inner web tucked to retain a single broken line.
            relief = .39*relief - .054*v
            relief += .088*smooth(-.04, -1.11, v)*smooth(.61, .87, t)
        else:
            relief *= .46
        bury = 2.83 if kind in {"Scapular", "Lesser", "Median", "Alula"} else 1.69
        y1 = _flank(x1, z1)+offset+relief+turn-bury*(1.-smooth(0., .34, t))
        if kind == "S":
            # The near edge of a distal web turns under its neighbour at
            # the end of the shaft. Keep the thin, straight rim visible
            # further up, especially along the outer secondaries.
            tuck = smooth(.741+.053*cos(blade.phase), 1., s)
            y1 -= tuck*(.114+.364*smooth(.55, 1., u))
        if kind == "Scapular":
            # Fold the inner tip behind the blue tracts at the bar.
            # The olive terminal was exposed in front of the white tips.
            y1 -= 2.43*smooth(.46, .84, t)*smooth(8.7, 4.29, z1)
        if kind in {"Scapular", "Lesser", "Median"} and z1 > 5.89:
            y1, z1 = guide.roll(x1, y1, z1, relief)
        local = _mirror(V((x1, y1, z1))-root, blade.side)
        coords.extend(inverse@(local*.001))
    seat.data.foreach_set("co", coords)
    return seat


class Wing:
    def __init__(self, bird, side, layer, lining_mat, brush, detailed):
        self.bird = bird
        self.side = side
        self.hinge = bird.shoulders[0 if side < 0 else 1]
        self.parts, self.shafts = [], []
        self.label = "Near" if side < 0 else "Far"
        guide = mantle.Saddle(bird, _flank, side)
        self.mantle = mantle.grow(bird, guide, brush, detailed, self.label)
        f = joints(SimpleNamespace(spread=0., phase=0., brake=0.), side, self.hinge)
        closed = ((f.shoulder, f.elbow, f.cover), (f.elbow, f.wrist, f.fore),
                  (f.wrist, f.knuckle, f.hand))
        self.wrist_fit = []
        base = bird.body
        for j, name in enumerate(("Shoulder", "Elbow", "Wrist")):
            obj = bird.empty(self.label+" | "+name, base)
            obj.rotation_mode = 'QUATERNION'
            self.parts.append(obj)
            layers = leading.build(bird, obj, j, self.label+" | "+name, side,
                                   lining_mat, brush, detailed)
            if j:
                a, b, normal = closed[j]
                basis = _rotation(_mirror(b-a, side), _mirror(normal, side))
                self.wrist_fit.extend(leading.tuck(layer, a, basis, side)
                                      for layer in layers)
                if j == 2:
                    self.carpus = leading.Carpal(bird, obj, self.label, side, brush,
                                                  detailed, a, basis)
            base = obj
        self.fold = leading.Propatagium(bird, self.parts[0], side, self.label,
                                       lining_mat, brush, detailed)
        for row, tract in enumerate(TRACTS):
            for i in range(1, tract.count+1):
                u = (i-1)/(tract.count-1)
                root, aim = _rest(tract.kind, i, u)
                length = (aim-root).length
                breadth = tract.width*(1.+.045*cos(3.13*i+side))
                if tract.kind == "P":
                    length = PRIMARY[i-1] - (4.8 if i == 10 else 7.)
                    breadth *= (1.-.20*u) if i < 10 else .53
                elif tract.kind == "S":
                    length = SECONDARY[i-1] - (5.5 if i <= 6 else 3.)
                    breadth *= 1.+.19*u
                elif tract.kind == "Under":
                    length *= .93+.081*sin(pi*u)+.047*sin(1.51*i)+.025*cos(2.89*i)
                    breadth *= .942+.091*sin(.38+1.86*i)
                elif tract.kind == "Palm lining":
                    length *= 1.+.055*cos(2.172*i+.3*side)
                    breadth *= 1.-.24*u+.053*sin(1.92*i)
                elif tract.kind == "Axillary":
                    length *= .954+.076*sin(pi*u)+.039*sin(2.74*i)
                    breadth *= .982+.056*cos(1.8*i)
                seed = 39117 + 1000*row + i*11 + side
                blade = vane.Vane(tract.kind, i, side, length, breadth, seed, detailed)
                label = f"{self.label} | {tract.kind} {i:02d}"
                obj = blade.create(bird, self.parts[tract.joint], label, layer)
                rest = (aim-root).normalized()
                a, b, normal = closed[tract.joint]
                q0 = _rotation(_mirror(b-a, side), _mirror(normal, side))
                local = q0.inverted()@_mirror(root-a, side)
                surf = _surface(tract.kind, i, u, _mirror(rest, side), normal, side, 0., 0.)
                seat = _seated(obj, blade, root, aim, u, surf.inverted(), guide)
                self.shafts.append((obj, tract, i, u, local, rest, seat))

    def pose(self, frame, pose):
        f = joints(pose, self.side, self.hinge)
        self.mantle.value = smooth(.012, .68, f.spread)
        self.mantle.keyframe_insert(data_path="value", frame=frame)
        for key in self.wrist_fit:
            key.value = 1.-smooth(.012, .35, f.spread)
            key.keyframe_insert(data_path="value", frame=frame)
        sign = self.side
        data = ((f.shoulder, f.elbow, f.cover), (f.elbow, f.wrist, f.fore),
                (f.wrist, f.knuckle, f.hand))
        pivots = []
        last_p = V((0., 0., 0.))
        last_q = Quaternion((1., 0., 0., 0.))
        for obj, (a, b, normal) in zip(self.parts, data):
            pos = _mirror(a, sign)
            rot = _rotation(_mirror(b-a, sign), _mirror(normal, sign))
            inv = last_q.inverted()
            _key(obj, frame, inv@((pos-last_p)*.001), inv@rot)
            last_p, last_q = pos, rot
            pivots.append((pos, rot.inverted()))
        self.carpus.pose(frame, f.spread, pivots[2][1] @ pivots[1][1].inverted())
        # The fold is a child of the shoulder like the other flight
        # surfaces. Its two hinge displacements follow the real joints.
        upper = _mirror(f.elbow-f.shoulder, sign)
        reach = _mirror(f.wrist-f.shoulder, sign)
        axes = _rotation(reach, reach.cross(upper))
        inverse = pivots[0][1]
        # Carry the soft fold inward a little longer as the fan closes.
        # The short coverts can slide over it across the half-fold at 701.
        tucked = V((0., -sign*.0022, 0.))*(1.-smooth(.095, .817, f.spread))
        _key(self.fold.parent, frame, inverse@tucked, inverse@axes)
        self.fold.pose(frame, reach, upper)
        for obj, tract, i, u, root, rest, seat in self.shafts:
            start, axis, normal = _air(tract.kind, i, u, f)
            pos, inverse = pivots[tract.joint]
            # Interpolate attachment offsets on the moving bone. A world
            # interpolation leaves sections behind during the halfway pose.
            attachment = root.lerp(inverse@(_mirror(start, sign)-pos), f.spread)
            direction = _mirror(rest.slerp(axis, f.spread), sign)
            basis = _surface(tract.kind, i, u, direction, normal, sign, f.spread, f.phase)
            _key(obj, frame, attachment*.001, inverse@basis)
            seat.value = 1.-smooth(.018, .78, f.spread)
            seat.keyframe_insert(data_path="value", frame=frame)
            if tract.kind in {"P", "S"}:
                flex = (.32+.51*u) if tract.kind == "P" else .28-.12*u
                force = .85*sin(f.phase-.41-.39*u)+.27*f.brake
                _flex(obj, frame, flex*force*f.spread)


class Tail:
    def __init__(self, bird, material, detailed):
        self.root = bird.empty("Pygostyle | Fan", bird.body, bird.tail)
        self.root.rotation_mode = 'QUATERNION'
        self.shafts = []
        for sign, label in ((-1, "Near"), (1, "Far")):
            for i, length in enumerate(RECTRIX, 1):
                shape = vane.Vane("R", i, sign, length, 8.67-.205*i, 2700+100*i+sign,
                                  detailed)
                obj = shape.create(bird, self.root, f"{label} | Rectrix {i}", material)
                self.shafts.append((obj, sign, i))

    def pose(self, frame, motion, bird):
        pitch = .062 + .037*sin(motion.seconds*6.4) - .12*motion.spread
        pitch -= .44*motion.brake + .095*motion.load
        yaw = .042*sin(motion.seconds*5.36+.7) + .084*motion.brake
        turn = Quaternion(Z, yaw)@Quaternion(V((0., 1., 0.)), pitch)
        _key(self.root, frame, bird.tail, turn)
        for obj, sign, i in self.shafts:
            u = (i-.5)/6.
            root = V((-.00014*i, sign*u*.0031, -.000132*i))
            fan = (.086+.61*motion.fan)*u
            arc = V((-cos(fan), sign*sin(fan), -.019*u*u))
            basis = _rotation(arc, V((0., sign*.21*u, 1.)))
            _key(obj, frame, root, basis)
            _flex(obj, frame, -.24*motion.brake+.11*motion.spread*sin(motion.phase-.21*i))


def make(ctx):
    """Baked native keys retain their pivots and work after an offline reopen."""
    bird, detailed = ctx.bird, ctx.detail == "hero"
    material = vane.material()
    core = lining("Parus major | Wing lining", .67, grain=3270., bump=.000024)
    brush = groom.material("Parus major | Wing margins", .083)
    parts = [Wing(bird, s, material, core, brush, detailed) for s in (-1, 1)]
    tail = Tail(bird, material, detailed)
    for frame in ctx.frames:
        pose = bird.pose(frame)
        for wing in parts:
            wing.pose(frame, pose)
        tail.pose(frame, pose, bird)
    return parts, tail
