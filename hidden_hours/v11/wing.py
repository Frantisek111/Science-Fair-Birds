"""A three-joint folding wing with separately posed feather shafts."""
from dataclasses import dataclass
from math import cos, radians, sin, tau

from mathutils import Matrix, Quaternion, Vector as V

from . import vane
from .anatomy import Shell, material as lining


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
          Tract("Scapular", 12, 4.75, 0))


def _rest(kind, index, u):
    """Set the folded roots and ends of each row against the flank, in mm."""
    wave = .22*sin(index*3.78+.19)
    if kind == "P":
        root = V((5.95-14*u, 16.32+.54*sin(3.14*u), -.7-4.1*u))
        aim = V((-61., 4.5+5.25*u, -8.65-4.74*u))
    elif kind == "S":
        root = V((5.52-15.35*u, 16.42-.86*u, -1.06+8.38*u))
        aim = V((-56.+20.*u**4, 5.85+1.27*u, -8.11+5.0*u))
    elif kind == "Greater":
        root = V((6.3-15.1*u, 15.41-2.31*u, 3.91+6.85*u))
        aim = V((-6.15-14.6*u, 17.12-3.52*u, -3.18+7.86*u+.45*sin(3.14*u)))
    elif kind == "Median":
        root = V((7.42-14.73*u, 14.28-2.8*u, 6.+5.14*u))
        aim = V((-3.83-12.65*u, 17.21-2.54*u, .37+6.33*u))
    elif kind == "Lesser":
        root = V((8.24-15.74*u, 11.46-1.6*u, 8.44+3.75*u))
        aim = V((1.17-15.29*u, 17.02-3.12*u, 2.03+6.5*u))
    elif kind == "Under":
        root = V((5.1-15.*u, 13.2, -1.+7.*u))
        aim = V((-10.-11.*u, 14.23-3.27*u, -4.04+6.91*u))
    elif kind == "Carpal":
        root = V((6.41-10.55*u, 15.84, 1.12-3.26*u))
        aim = V((-8.81-8.74*u, 16.11-1.8*u, -5.3-1.41*u))
    elif kind == "Alula":
        root = V((7.9-1.7*u, 15.43, 2.22-2.68*u))
        aim = V((-.35-7.63*u, 17.29, -4.03-1.24*u))
    else:
        root = V((6.21-7.39*u, 8.13+3.21*u, 12.21-3.13*u))
        aim = V((-11.21-11.52*u, 11.31+1.2*u, 9.42-6.14*u))
    aim.z += wave
    return root, aim


def _air(kind, index, u, f):
    """Feather attachments follow the respective elbow, wrist or palm."""
    if kind in {"P", "Carpal", "Alula"}:
        normal = f.hand
        base = f.wrist.lerp(f.knuckle, .05+.94*u)
        if kind == "Alula":
            base = f.wrist+X*(2.5+.7*u)+normal*(.81+.7*u)
            theta = 104.+19.*u+12*f.brake
            rise = .13+.14*f.brake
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
        base = f.shoulder.lerp(f.elbow, .88*u)+f.cover*(2.42-1.2*u)
        normal = f.cover
        direction = -X + f.span*(.029+.56*u)-.062*normal
    else:
        normal = f.fore
        base = f.wrist.lerp(f.elbow, u)
        if kind == "S":
            angle = radians((14., 10.1, 7.3, 4.6, 2.1, -.4, -2.9, -6.3, -9.7)[index-1])
            rise = .019+.015*u
        else:
            d, h = {"Greater": (1.4, 1.52), "Median": (2.31, 2.47),
                    "Lesser": (3.53, 2.58), "Under": (.68, -1.58)}[kind]
            base += X*d + h*normal
            angle = radians(16.-26.*u)
            rise = .045 if kind == "Under" else -.031
        direction = -cos(angle)*X + sin(angle)*f.span + rise*normal
    return base, direction.normalized(), normal


def _arm_skin(bird, parent, index, label, mat):
    """Cover the moving leading edge from scapula to wrist under the rows."""
    length, breadth, depth = ((16.65, 4.52, 3.08), (19.42, 3.85, 2.71),
                              (15.88, 2.49, 1.77))[index]
    parts = Shell()
    rows = []
    for i in range(25):
        t = i/24
        x = -.84 + (length+1.68)*t
        profile = (.16+.84*sin(t*3.14159265)**.38)*(1.-.19*t)
        row = []
        for j in range(32):
            a = tau*j/32
            y = breadth*profile*cos(a)
            z = depth*profile*sin(a)*(.92+.079*cos(2*a))
            top = vane.SLATE.lerp(vane.MOSS, .49 if index == 0 else .06)
            lining_colour = vane.ASH.lerp(vane.SILVER, .35)
            colour = top.lerp(lining_colour, .45*(1.-sin(a)))
            row.append((V((x,y,z))*.001, colour*(.96+.054*cos(a*7.+t*9.))))
        rows.append(row)
    parts.strip(rows, caps=True)
    return bird.mesh(label, parts, mat, parent)


class Wing:
    def __init__(self, bird, side, layer, lining_mat, detailed):
        self.bird = bird
        self.side = side
        self.hinge = bird.shoulders[0 if side < 0 else 1]
        self.parts, self.shafts = [], []
        self.label = "Near" if side < 0 else "Far"
        base = bird.body
        for j, name in enumerate(("Shoulder", "Elbow", "Wrist")):
            obj = bird.empty(self.label+" | "+name, base)
            obj.rotation_mode = 'QUATERNION'
            self.parts.append(obj)
            _arm_skin(bird, obj, j, self.label+" | "+name+" lining", lining_mat)
            base = obj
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
                seed = 39117 + 1000*row + i*11 + side
                blade = vane.Vane(tract.kind, i, side, length, breadth, seed, detailed)
                label = f"{self.label} | {tract.kind} {i:02d}"
                obj = blade.create(bird, self.parts[tract.joint], label, layer)
                self.shafts.append((obj, tract, i, u, root, (aim-root).normalized()))

    def pose(self, frame, pose):
        f = joints(pose, self.side, self.hinge)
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
        for obj, tract, i, u, root, rest in self.shafts:
            start, axis, normal = _air(tract.kind, i, u, f)
            pos, inverse = pivots[tract.joint]
            # Carry the roots along the turning joint. The air target is
            # defined from this frame's joint positions even at partial fold.
            p = _mirror(root.lerp(start, f.spread), sign)
            direction = _mirror(rest.slerp(axis, f.spread), sign)
            if tract.kind == "Scapular":
                folded = V((.11, .689, .716)).normalized()
                normal = folded.slerp(normal, f.spread)
            basis = _rotation(direction, _mirror(normal, sign))
            roll = .082*sin(1.37*i) + .11*(u-.5)
            if tract.kind in {"P", "S"}:
                roll -= .42*(1.-f.spread)
                roll += .109*sin(f.phase-.34*u)*f.spread
            twist = Quaternion(direction, sign*roll)
            _key(obj, frame, inverse@((p-pos)*.001), inverse@(twist@basis))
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
        pitch = .127 + .052*sin(motion.seconds*6.4) - .14*motion.spread
        pitch -= .44*motion.brake + .095*motion.load
        yaw = .042*sin(motion.seconds*5.36+.7) + .084*motion.brake
        turn = Quaternion(Z, yaw)@Quaternion(V((0., 1., 0.)), pitch)
        _key(self.root, frame, bird.tail, turn)
        for obj, sign, i in self.shafts:
            u = (i-.5)/6.
            root = V((-.00014*i, sign*u*.0031, -.000132*i))
            fan = (.069+.54*motion.fan)*u
            arc = V((-cos(fan), sign*sin(fan), -.058*u*u))
            basis = _rotation(arc, V((0., sign*.21*u, 1.)))
            _key(obj, frame, root, basis)
            _flex(obj, frame, -.24*motion.brake+.11*motion.spread*sin(motion.phase-.21*i))


def make(ctx):
    """Baked native keys retain their pivots and work after an offline reopen."""
    bird, detailed = ctx.bird, ctx.detail == "hero"
    material = vane.material()
    core = lining("Parus major | Wing lining", .67, grain=3270., bump=.000024)
    parts = [Wing(bird, s, material, core, detailed) for s in (-1, 1)]
    tail = Tail(bird, material, detailed)
    for frame in ctx.frames:
        pose = bird.pose(frame)
        for wing in parts:
            wing.pose(frame, pose)
        tail.pose(frame, pose, bird)
    return parts, tail
