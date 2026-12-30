"""Recessed eyes, curved blink, feathered nares and a two-piece feeding bill."""
from math import cos, exp, hypot, pi, sin, tau
from random import Random

from mathutils import Quaternion, Vector

from .anatomy import Shell, _section, animate, keratin_finish, material, rgb, shape
from .motion import BILL, EYES, MOUTH, NECK, TIP, ease


_PUPIL, _IRIS, _LIMBUS = rgb("040608"), rgb("251f1e"), rgb("101118")
_MARGIN, _LID = rgb("48423e"), rgb("151b22")
_SLATE_DOWN, _ASH_DOWN = rgb("293849"), rgb("bdbfbe")
_CHARCOAL = rgb("17191a")
_FOLD_GRAIN = "Palpebral grain"
_APEX = .00190
_SAG = .001025


def _rim(c, s, side, w=0.):
    """Uncovered corneal perimeter. The outer fold sinks under the cap."""
    # Keep a generous round centre. The roof flattens near the bill and
    # the lower margin lifts a little into the forward corner.
    height = .872 if s >= 0. else .822
    height += .014*sin(6.5*c+.37*side)-.067*c-.092*c*c
    fold = 1.+.083*sin(8.*c+.38*side)+.049*sin(19.*c+side)
    outer = ease(.63, 1., w)
    x = (1.005+(.164*w+.121*outer)*fold)*c
    return x, .036*x+(height+(.18*w+.14*outer)*fold)*s


def _overlap(c, s, side, w):
    """Open upper lid, fuller on the nape side. Both corners still meet."""
    hood = exp(-((c+.58)/.46)**2)+.32*exp(-((c-.04)/.41)**2)
    return s*(1.-w)**2*hood*(.105+.009*sin(13.*c+side))


def _rim_fan(shell, rng, at, side, sign, root, patch=None):
    """Five short filaments share a bend where down meets the lid."""
    cheek = 0. if sign > 0 else ease(.46, 1.13, root)*ease(2.50, 1.78, root)
    lean = .118+.037*sin(4.*root+side)+rng.uniform(-.031, .031)-.032*cheek
    origin = rng.uniform(.90, .97)
    reach = rng.uniform(.394, .614)
    hue = _LID.lerp(_SLATE_DOWN, rng.uniform(.14, .77))
    if patch is not None:
        rake, shade, cover = patch
        lean += .78*(rake-lean)
        hue = hue.lerp(_CHARCOAL, shade)
        # A low patch sits closer to the skin and exposes shorter ends.
        reach += (.614-reach)*.65*(1.-cover)
    for strand in range(-2, 3):
        drift = .013*strand+rng.uniform(-.004, .004)
        stop = reach+.018*abs(strand)+rng.uniform(-.044, .044)
        breadth = rng.uniform(.0028, .0064)
        curl = rng.uniform(-.019, .019)
        emerge = rng.uniform(.135, .275)
        height = rng.uniform(.000054, .000078)+.000023*cheek
        if patch is not None:
            breadth *= .57+.36*cover
            curl *= 1.47
            emerge += .23*(1.-cover)
            height -= .000015*(1.-cover)
        # Interleave a few pale cheek fibres with dark neighbours. Keep
        # their lightest part at the base, clear of the moist edge.
        pale = cheek*.46*rng.random()**2
        rows = []
        for step in range(10):
            t, row = step/9., []
            # The open aperture is w=0. Even the longest tip ends at
            # w >= .35. Both lids move inwards beneath this fringe.
            w = origin+(stop-origin)*t
            mid = root-lean*t+drift*(.66+.34*t)+curl*sin(pi*t)
            width = breadth*(.16+.84*ease(0., emerge, t))*(1.-.98*ease(.29, 1., t))
            lift = -.000083+(.000083+height)*ease(0., emerge, t)
            lift += .000009*sin(pi*t)-.00084*ease(.75, 1., w)
            ink = hue.lerp(_ASH_DOWN, pale*(1.-.97*ease(.12, .87, t)))
            for d in (-1, 0, 1):
                angle = mid+d*width
                c, s = -cos(angle), sign*sin(angle)
                x, z = _rim(c, s, side, w)
                if sign > 0:
                    z -= _overlap(c, s, side, w)
                point = at(x, z, lift-.000007*abs(d)*(1.-t))
                row.append((point, ink*(1.-.14*abs(d))))
            rows.append(row)
        shell.strip(rows, loop=False, reverse=side*sign < 0)


def _orbital_down(bird, target, side, label, down, at):
    """Cluster the cap in small overlapping patches, leaving both corners bare."""
    rng, shell = Random(4581+side), Shell()
    # Keep one jitter draw per fan in the W09 stream so the 64 cheek
    # fans stay put. Patch spacing and direction use their own stream.
    clumps = Random(19081+side)
    cap_count, cheek_count = 72, 64
    first = 0
    while first < cap_count:
        # Leave at least three neighbours for the final patch.
        remaining = cap_count-first
        count = remaining if remaining <= 7 else clumps.randint(3, min(7, remaining-3))
        centre = first+.5*count
        spacing = clumps.uniform(.49, 1.18)
        if first == 0 or count == remaining:
            spacing = min(spacing, 1.)
        patch = (clumps.uniform(.035, .215), clumps.uniform(.46, .95),
                 clumps.uniform(.22, 1.))
        for i in range(first, first+count):
            slot = centre+spacing*(i+rng.uniform(.17, .83)-centre)
            root = .40+(2.89-.40)*slot/cap_count
            _rim_fan(shell, rng, at, side, 1, root, patch)
        first += count
    for i in range(cheek_count):
        root = .55+(2.59-.55)*(i+rng.uniform(.17, .83))/cheek_count
        _rim_fan(shell, rng, at, side, -1, root)
    bird.mesh(label+" | Orbital down", shell, down, target)


def _lid_finish(a, w, side, sign, roll):
    """Broken shallow folds travel with the skin between lip and roots."""
    corner = sin(a)
    tissue = ease(.082, .19, w)*ease(.76, .52, w)*ease(0., .32, corner)
    # Furrows bend with the lid and die away at different longitudes.
    bend = 1.8*sin(4.*a+side+3.*w)+.69*sin(15.*a+9.*w+sign)
    fold = sin(27.*w+bend+sign)*(.51+.36*sin(9.*a-11.*w+side))
    fold += .24*sin(19.*a+.53*bend+14.*w)
    # In W09 the upper crests were simultaneously lighter, smoother
    # and more reflective. Spread the lobe across that skin and leave
    # its fine detail to the closed-surface grain. Keep the lip clear.
    if sign > 0:
        fold *= .34
    # The drier skin under the short down darkens into the cheek.
    root = ease(.48, .75, w+.058*sin(12.*a+side)+.025*sin(31.*a+sign))
    root *= ease(0., .27, corner)
    ink = _LID.lerp(_MARGIN, .082+.161*roll*corner+.043*tissue*(1.+fold))
    ink = ink.lerp(_PUPIL, .78*ease(.019, .003, w))
    ink *= .96+.04*sin(5.*a+side+13.*w)+.026*sin(8.*a-17.*w+sign)
    ink *= (1.+.18*tissue*fold)*(1.-.33*root)
    rough = .71-.078*tissue*fold+.065*root
    if sign > 0:
        rough += .046*tissue
        specular = .33-.042*tissue-.073*root
    else:
        specular = .33+.061*tissue*fold-.073*root
    return ink, (rough, 0., specular)


def _eye(bird, target, side, label, glass, skin, down):
    normal = Vector((.388, .921*side, -.044)).normalized()
    right = Vector((.921, -.388*side, 0.)).normalized()
    up = right.cross(normal)*side

    def at(x, z, offset=0.):
        # Seat both surfaces together. Keep the curvature which picks up
        # the small opening in the sky in the 411 daylight portrait.
        depth = _APEX - _SAG*(x*x+z*z) + offset
        return right*(.00218*x) + up*(.00204*z) + normal*depth

    # The catchlight is a real reflection. The annulus inside the cornea
    # carries narrow radial pigment streaks and a shaded peripheral ring.
    globe, rows = Shell(), []
    for i in range(57):
        r = .001 + 1.082*i/56.
        row = []
        for j in range(144):
            a = tau*j/144.
            c, s = cos(a), sin(a)
            u, v = _rim(c, s, side)
            # Keep the pupil round. Only the peripheral tissue follows the
            # almond opening. Roll the edge down behind the moving margin.
            f = ease(.51, 1., r)
            x, z = r*(c+f*(u-c)), r*(s+f*(v-s))
            radius = hypot(x, z)
            streak = .93+.095*sin(41*a+2*r)+.11*sin(23*a+side)+.064*sin(57*a-r)
            ink = _PUPIL.lerp(_IRIS*streak, ease(.678, .761, radius))
            ink = ink.lerp(_LIMBUS, ease(.797, .985, radius))
            row.append((at(x, z, -.00052*ease(1.01, 1.08, r)), ink))
        rows.append(row)
    globe.strip(rows, reverse=side < 0)
    centre = tuple(range(144))
    globe.faces.append(centre if side < 0 else centre[::-1])
    bird.mesh(label+" | Iris and cornea", globe, glass, target)

    lids, closed, arch, finish = Shell(), [], [], []
    for sign in (1, -1):
        rows = []
        for i in range(29):
            # Resolve the turned edge at the moving end of each lid.
            f = i/28.
            w, row = f*(.14+.86*f), []
            for j in range(145):
                a = pi*j/144.
                c, s = -cos(a), sign*sin(a)
                x, z = _rim(c, s, side, w)
                edge_x, edge_z = _rim(c, s, side)
                bow = .222+.041*c-.059*c*c+.009*sin(5.*a+side)
                join = .036*edge_x+(bow-.014*sign)*sin(a)
                shut = z+(join-edge_z)*(1.-w)**2
                if sign > 0:
                    z -= _overlap(c, s, side, w)
                # The upper lip rolls over the lower one. Equal depth at
                # the overlap made the old centre seam change sides.
                corner = sin(a)
                roll = exp(-((w-.037-.004*sin(6.*a+side))/.024)**2)
                offset = .000031+.000009*roll*corner-.00084*ease(.75, 1., w)
                closed_lift = .000018*roll
                if sign > 0:
                    closed_lift += .000033*ease(.088, .015, w)
                ink, surface = _lid_finish(a, w, side, sign, roll)
                finish.append(surface)
                point = at(x, z, offset)
                row.append((point, ink))
                closed.append(at(x, shut, offset+corner*closed_lift))
                # A linear chord would disappear through the convex cornea.
                arch.append(point + normal*(.25*_SAG*(shut-z)**2))
            rows.append(row)
        lids.strip(rows, loop=False, reverse=side*sign > 0)
    lid = bird.mesh(label+" | Palpebral folds", lids, skin, target)
    keratin_finish(lid, finish)
    # The open fold is a narrow strip. Sample grain on the unfurled
    # surface so its pores cannot stretch into bars during closure.
    field = lid.data.attributes.new(_FOLD_GRAIN, 'FLOAT_VECTOR', 'POINT')
    field.data.foreach_set("vector", [v for p in closed for v in p])
    _orbital_down(bird, target, side, label, down, at)
    return shape(lid, "Blink", closed), shape(lid, "Corneal arc", arch)


# Millimetres from the hinge. Width, culmen, lower edge, mouth line.
_HORN = (
    (-2.1, 1.83, 2.19, 1.4, -.35), (0., 2.05, 2.62, 1.68, -.43),
    (1.7, 1.95, 2.50, 1.65, -.51), (4.1, 1.51, 2.12, 1.35, -.53),
    (7.4, .865, 1.18, .74, -.47), (9., .48, .57, .38, -.46),
    (9.74, .232, .255, .18, -.50), (10.1, .042, .057, .044, -.55),
)
_CULMEN, _LOWER, _CUT = rgb("282d35"), rgb("28272c"), rgb("bcafa0")
_SLATE = rgb("424951")
_GAPE, _NARIS = rgb("1b1519"), rgb("110f13")


def _horn_point(x, a, upper, section):
    width, upper_h, lower_h, seam = section
    u, v = cos(a), sin(a)
    h, sign = (upper_h, 1) if upper else (lower_h, -1)
    # Low, nearly flat lingual surface. Recess each naris directly into
    # the convex upper horn, with a slightly raised crescent at its edge.
    rise = v**1.22 if v >= 0 else -.024*v
    ink = _CULMEN.lerp(_SLATE, .43*ease(.08, .96, v)) if upper else _LOWER
    # Longitudinal growth lines, with the brightest wear confined to
    # the cutting edge. Fade out at the measured hinge and distal tip.
    strand = (.53*sin(19*a+.37*x+1.4*sin(5*a-.24*x))
              +.31*sin(31*a-.28*x+.69*cos(3*a))+.16*cos(12*a-.46*x))
    exposed = ease(-.05, .24, v)*ease(.31, 1.82, x)*ease(10., 8.53, x)
    relief = .018*exposed*strand
    ink = ink*(1.+.27*exposed*strand)
    dent = 0.
    if upper and v > 0:
        # A low central ridge and two shallow channels break up the reflection.
        # Keep the contact faces, hinge and distal taper unchanged.
        crown = exp(-(u/.17)**2)-.37*exp(-((abs(u)-.39)/.22)**2)
        relief += .047*exposed*crown*ease(.24, .81, v)*ease(8.43, 6.21, x)
        r2 = ((x-1.9+.64*(v-.62))/.67)**2+((abs(u)-.735)/.096)**2
        hood = .038+.061*ease(.59, .77, v)
        dent = .26*exp(-1.3*r2)-hood*exp(-((r2-1.13)/.48)**2)
        ink = ink.lerp(_NARIS, ease(1.37, .34, r2))
    wear = .227+.086*cos(.85*x+u)+.063*sin(3.2*x-.7*u)
    edge = exp(-((v-.103-.034*strand)/.061)**2)*ease(9.9, 7.55, x)
    ink = ink.lerp(_CUT, wear*edge*(1. if upper else .52))
    ink = ink.lerp(_GAPE, ease(.05, -.13, v))
    lip = .031*(1.-ease(8.65, 10., x))
    z = seam + sign*(lip+h*rise+(relief-dent)*v)
    p = Vector((x*.001, u*(width+relief-dent)*.001, z*.001))
    basal = ease(3.83, .91, x)
    # Keep a worn cutting edge and a drier upper face. The narrow flutes
    # remain aligned to the bill under head motion and independent gape.
    dry = exposed*ease(.09, .78, v)
    rough = .578+.071*strand*exposed+.048*basal-.076*edge-.054*ease(7., 9.91, x)
    rough += .042*dry+.025*sin(5.*a+.82*x)
    return p, ink, (rough, .031+.053*basal, .197+.063*edge-.036*dry)


def _mandible(bird, upper, horn):
    rows, finish = [], []
    reach = 10.1 if upper else 9.78
    for i in range(129):
        x = -2.1+(reach+2.1)*i/128.
        section = _section(_HORN, x)
        row = []
        for j in range(112):
            p, ink, surface = _horn_point(x, tau*j/112., upper, section)
            row.append((p, ink))
            finish.append(surface)
        rows.append(row)
    shell = Shell()
    shell.strip(rows, caps=True, reverse=not upper)
    name = "Culmen" if upper else "Mandible | Gape"
    obj = bird.mesh(name, shell, horn, bird.head, BILL-NECK)
    return keratin_finish(obj, finish)


def _bristles(bird):
    rng = Random(54628)
    shell = Shell()
    dark, silver = rgb("171b25"), rgb("55535a")
    for side in (-1, 1):
        for i in range(208):
            # Splay the leading few filaments over the bare keratin. Short
            # fans stop at the back of each naris, leaving the opening clear.
            f = (i+rng.random())/208.
            a = -side*(.008+1.72*f)
            origin = bird.surface(rng.uniform(.03087, .03266), a)-NECK
            n = Vector((0., -sin(a), cos(a)))
            origin -= .00011*n
            rim = min(1.555, abs(a)+rng.uniform(-.067, .055))
            angle = pi/2-side*rim
            x = rng.uniform(1.87, 3.8)+.24*sin(19.*f+side)
            short = ease(.18, .061, abs(abs(cos(angle))-.735))
            x += (rng.uniform(1.37, 1.71)-x)*short
            endpoint = _horn_point(x, angle, True, _section(_HORN, x))[0]
            end = BILL-NECK+endpoint+n*rng.uniform(.00008, .00031)
            breadth = rng.uniform(.000017, .000045)
            tangent = (end-origin).normalized()
            across = tangent.cross(n).normalized()
            tint = dark.lerp(silver, rng.random()**3)
            arch = n*rng.uniform(.00041, .00098)+across*rng.uniform(-.00026, .00026)
            rows = []
            for j in range(6):
                t = j/5.
                spine = origin.lerp(end, t)+arch*sin(pi*t)
                r = breadth*(1.025-t)**.74
                rows.append([(spine+r*(cos(a0)*across+sin(a0)*tangent.cross(across)),
                              tint*(.85+.22*t)) for a0 in (0., tau/3., 2.*tau/3.)])
            shell.strip(rows)
    bird.mesh("Nasal filaments", shell, material("Nasal down", .67), bird.head)


class Face:
    def __init__(self, ctx, bird):
        glass = material("Iris | Reflected sky", .36, coat=.76)
        skin = material("Lids | Bare margin", .71, grain=8640., bump=.000026,
                        grain_attribute=_FOLD_GRAIN, grain_axes=(.57, .81, 1.54),
                        keratin=True)
        down = material("Cap | Lid fringe", .72, grain=8640., bump=.000012)
        horn = material("Bill | Dark keratin", .578, grain=7170., bump=.000024,
                        grain_axes=(.137, 1.33, 1.), keratin=True)
        bird.eye_targets = tuple(bird.empty(label+" | Eye", bird.head, eye-NECK)
                                 for label, eye in zip(("Near", "Far"), EYES))
        self.lids = [_eye(bird, obj, s, label, glass, skin, down)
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
