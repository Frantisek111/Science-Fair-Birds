"""Recessed eyes, curved blink, feathered nares and a two-piece feeding bill."""
from math import cos, exp, pi, sin, tau
from random import Random

from mathutils import Quaternion, Vector

from .anatomy import Shell, _section, animate, material, rgb, shape
from .motion import BILL, EYES, MOUTH, NECK, TIP, ease


_PUPIL, _IRIS, _LIMBUS = rgb("070609"), rgb("503523"), rgb("191618")
_MARGIN, _LID = rgb("574841"), rgb("212127")
_SAG = .00120


def _eye(bird, target, side, label, glass, skin):
    normal = Vector((.388, .921*side, -.044)).normalized()
    right = Vector((.921, -.388*side, 0.)).normalized()
    up = right.cross(normal)*side

    def at(x, z, offset=0.):
        depth = .00258 - _SAG*(x*x+z*z) + offset
        return right*(.00228*x) + up*(.00203*z) + normal*depth

    # The catchlight is a real reflection. The annulus inside the cornea
    # carries narrow radial pigment streaks and a shaded peripheral ring.
    globe, rows = Shell(), []
    for i in range(49):
        r = .001 + 1.32*i/48.
        row = []
        for j in range(144):
            a = tau*j/144.
            streak = .94+.11*sin(41*a+2*r)+.14*sin(23*a+side)+.074*sin(57*a-r)
            iris = _IRIS*(streak*(.78+.22*cos(14.*(r-.68))))
            ink = _PUPIL.lerp(iris, ease(.57, .608, r))
            ink = ink.lerp(_LIMBUS, ease(.79, .945, r))
            row.append((at(r*cos(a), r*sin(a)), ink))
        rows.append(row)
    globe.strip(rows, reverse=side < 0)
    centre = tuple(range(144))
    globe.faces.append(centre if side < 0 else centre[::-1])
    bird.mesh(label+" | Iris and cornea", globe, glass, target)

    lids, closed, arch = Shell(), [], []
    for sign in (1, -1):
        rows = []
        for i in range(15):
            w, row = i/14., []
            for j in range(73):
                a = pi*j/72.
                x = -(1.045+.40*w)*cos(a)
                edge = .92 if sign > 0 else -.843
                z = .052*x+(edge+sign*.55*w)*sin(a)
                shut = z + (.172-.021*sign-edge)*sin(a)*(1.-w)**1.25
                # The seam lifts over the dome as the lower lid rises.
                offset = (.000093+.000049*exp(-((w-.19)/.142)**2)
                          -.00037*ease(.62, 1., w))
                ink = _MARGIN.lerp(_LID, ease(0., .45, w))*(.89+.10*sin(27*a+side))
                point = at(x, z, offset)
                row.append((point, ink))
                closed.append(at(x, shut, offset))
                # A linear chord would disappear through the convex cornea.
                arch.append(point + normal*(.25*_SAG*(shut-z)**2))
            rows.append(row)
        lids.strip(rows, loop=False, reverse=side*sign > 0)
    lid = bird.mesh(label+" | Palpebral folds", lids, skin, target)
    return shape(lid, "Blink", closed), shape(lid, "Corneal arc", arch)


# Millimetres from the hinge. Width, culmen, lower edge, mouth line.
_HORN = (
    (-2.1, 1.83, 2.19, 1.4, -.35), (0., 2.05, 2.62, 1.68, -.43),
    (1.7, 1.95, 2.50, 1.65, -.51), (4.1, 1.51, 2.02, 1.35, -.53),
    (7.4, .865, 1.08, .74, -.47), (9., .48, .54, .38, -.46),
    (9.74, .232, .255, .18, -.50), (10.1, .042, .057, .044, -.55),
)
_CULMEN, _LOWER, _CUT = rgb("303139"), rgb("45434a"), rgb("69615b")
_GAPE, _NARIS = rgb("1b1519"), rgb("110f13")


def _horn_point(x, a, upper, section):
    width, upper_h, lower_h, seam = section
    u, v = cos(a), sin(a)
    h, sign = (upper_h, 1) if upper else (lower_h, -1)
    # Low, nearly flat lingual surface. Recess each naris directly into
    # the convex upper horn, with a slightly raised crescent at its edge.
    rise = v**1.22 if v >= 0 else -.024*v
    ink = _CULMEN if upper else _LOWER
    dent = 0.
    if upper and v > 0:
        r2 = ((x-1.42+.5*(v-.62))/.655)**2+((abs(u)-.735)/.097)**2
        dent = .26*exp(-1.3*r2)-.044*exp(-((r2-1.13)/.48)**2)
        ink = ink.lerp(_NARIS, ease(1.37, .34, r2))
    ink = ink.lerp(_CUT, .53*ease(.87, 1., abs(u))+.18*ease(7.7, 10., x))
    ink = ink.lerp(_GAPE, ease(.05, -.13, v))
    lip = .043*(1.-ease(8.65, 10., x))
    z = seam + sign*(lip+h*rise-dent*v)
    return Vector((x*.001, u*(width-dent)*.001, z*.001)), ink


def _mandible(bird, upper, horn):
    rows = []
    reach = 10.1 if upper else 9.78
    for i in range(129):
        x = -2.1+(reach+2.1)*i/128.
        section = _section(_HORN, x)
        rows.append([_horn_point(x, tau*j/112., upper, section) for j in range(112)])
    shell = Shell()
    shell.strip(rows, caps=True, reverse=not upper)
    name = "Culmen" if upper else "Mandible | Gape"
    return bird.mesh(name, shell, horn, bird.head, BILL-NECK)


def _bristles(bird):
    rng = Random(54628)
    shell = Shell()
    dark, silver = rgb("191e25"), rgb("4d4945")
    for side in (-1, 1):
        for i in range(92):
            # Short tapered nasal fans leave a break over each opening.
            f = (i+rng.random())/92.
            a = -side*(.04+1.50*f)
            origin = bird.surface(rng.uniform(.031, .03236), a)-NECK
            n = Vector((0., -sin(a), cos(a)))
            origin -= .00011*n
            x = rng.uniform(1.63, 3.27) - 1.48*exp(-((f-.59)/.13)**2)
            angle = pi/2+a
            endpoint = _horn_point(x, angle, True, _section(_HORN, x))[0]
            end = BILL-NECK+endpoint+n*rng.uniform(.00007, .00032)
            breadth = rng.uniform(.000025, .000066)
            tangent = (end-origin).normalized()
            across = tangent.cross(n).normalized()
            tint = dark.lerp(silver, rng.random()**3)
            rows = []
            for j in range(6):
                t = j/5.
                spine = origin.lerp(end, t)+n*(.00036*sin(pi*t))
                r = breadth*(1.025-t)
                rows.append([(spine+r*(cos(a0)*across+sin(a0)*tangent.cross(across)),
                              tint*(.85+.22*t)) for a0 in (0., tau/3., 2.*tau/3.)])
            shell.strip(rows)
    bird.mesh("Nasal filaments", shell, material("Nasal down", .67), bird.head)


class Face:
    def __init__(self, ctx, bird):
        glass = material("Iris | Reflected sky", .22, coat=.96)
        skin = material("Lids | Bare margin", .44, grain=6400., bump=.000009)
        horn = material("Bill | Dark keratin", .36, grain=5500., bump=.000013)
        bird.eye_targets = tuple(bird.empty(label+" | Eye", bird.head, eye-NECK)
                                 for label, eye in zip(("Near", "Far"), EYES))
        self.lids = [_eye(bird, obj, s, label, glass, skin)
                     for obj, s, label in zip(bird.eye_targets, (-1, 1), ("Near", "Far"))]
        bird.tip = bird.empty("Culmen tip", bird.head, TIP-NECK)
        _mandible(bird, True, horn)
        self.jaw = _mandible(bird, False, horn)
        _bristles(bird)
        self.bite = bird.pose.bite
        self.pose = bird.pose
        self.transfer = None
        if ctx.product is None:
            if ctx.first <= self.bite+26 and ctx.last >= self.bite:
                raise ValueError("Build the feeder with its original kernel for pickup")
            return
        # Preserve the measured grain, its material, and its original rest
        # transform until the tips straddle it. No copy or visibility cut.
        self.grip = bird.empty("Tip grip | Kernel", bird.head, MOUTH-NECK)
        p = self.pose(self.bite)
        self.inverse = (p.rotation.to_matrix() @ p.look.to_matrix()).transposed().to_quaternion()
        self.grip.rotation_mode = 'QUATERNION'
        self.transfer = ctx.product.kernel.constraints.new('COPY_TRANSFORMS')
        self.transfer.name = "Transfer to bill"
        self.transfer.target = self.grip
        self.transfer.owner_space = self.transfer.target_space = 'WORLD'

    def key(self, frame, p):
        animate(self.jaw, "rotation_euler", (0., p.gape, 0.), frame)
        # Extra samples retain the convex path inside a quick blink.
        times = [frame]
        if p.blink or self.pose(frame+1).blink:
            times.extend(frame+k/4. for k in (1, 2, 3))
        for t in times:
            u = p.blink if t == frame else self.pose(t).blink
            for close, arc in self.lids:
                animate(close, "value", u, t)
                animate(arc, "value", 4.*u*(1.-u), t)
        if self.transfer is not None:
            d = frame-self.bite
            inside = ease(13, 26, d)
            local = MOUTH.lerp(Vector((.023, 0., .01245)), inside)
            aligned = Quaternion((0., 0., 1.), -pi/2.)
            turn = self.inverse.slerp(aligned, ease(12, 21, d))
            animate(self.grip, "location", local-NECK, frame)
            animate(self.grip, "rotation_quaternion", turn, frame)
            animate(self.transfer, "influence", float(d >= 0), frame)
