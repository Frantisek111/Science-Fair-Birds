"""Short contour feathers where the upper wing tucks into the neck and mantle."""
from array import array
from functools import lru_cache
from math import acos, cos, floor, pi, sin, sqrt
from random import Random

from mathutils import Vector as V

from . import groom, vane
from .anatomy import rgb
from .groom import smooth
from .leading import wrist_line


_STEEL = rgb("687b92")
_MEADOW = rgb("778050")
_SEDGE = rgb("a29a66")


def _wrist(x):
    """Lower blue edge rolls behind the alula and up towards the coverts."""
    return -2.69+.026*(x+1.86)**2+.19*sin(1.34*x)+.12*sin(2.07*x+.43)


class Saddle:
    """Trace the broad tract over the wing and back to the body when the arm lifts."""

    def __init__(self, bird, flank, side):
        self.body, self.flank, self.side = bird, flank, side

        @lru_cache(maxsize=416)
        def section(index):
            # Sample the same upper and lower rings as the groom. The thigh
            # and orbital recess are outside the field of this construction.
            x = index*.0001
            top = 1000.*bird.surface(x, 0.).z
            keel = 1000.*bird.surface(x, pi).z
            radius = abs(1000.*bird.surface(x, pi*.5).y)
            return top, keel, radius
        self.section = section

    def station(self, x):
        i = floor(10.*x)
        t = 10.*x-i
        return tuple(a+(b-a)*t for a, b in zip(self.section(i), self.section(i+1)))

    def profile(self, x, z):
        top, bottom, radius = self.station(x)
        s = min(.999, max(-.999, (2.*z-top-bottom)/(top-bottom)))
        return radius*sqrt(1.-s*s)*(1.-.048*s)

    @staticmethod
    def hood(x, z):
        # The dark hood and cheek sweep forward as they approach the breast.
        return smooth(11.45, 6.85, x+.287*z)

    def shape(self, x, z, slate):
        inner = self.profile(x, z)
        # The back falls away towards the tail. A fixed world height left
        # a flat olive blade showing through the upper shoulder at 411.
        upper = self.station(x)[0]
        edge = self.hood(x, z)*smooth(14.88, 10.65, z)
        edge *= smooth(upper+.41, upper-3.14, z)
        edge *= smooth(-19.42, -13.1, x)
        # A soft return into the marginal coverts removes the thick dark
        # lip which stood proud of the leading edge in the 411 profile.
        layer = 2.68+.043*slate+.087*cos(1.69*z+.39*x)
        layer -= 1.63*smooth(2.98, -.93, z-_wrist(x))
        # The short blue coverts sweep into the wing bar like a thin roof,
        # losing height where the shorter olive ends disappear under them.
        layer -= .63*slate*smooth(-9.8, -16.3, x)
        layer += .059*sin(2.32*z-.81*x)+.079*cos(1.39*z+.56*x)
        return inner+.12 + max(0., self.flank(x, z)+layer-inner)*edge

    def roll(self, x, y, z, relief):
        """Tuck the upper webs under this same shoulder arc during a fold."""
        high = self.station(x)[0]
        limit = high-.075
        # Smooth minimum keeps the shaft continuous across the bend.
        dz = z-limit
        height = z-.5*(dz+sqrt(dz*dz+.14))
        target = self.shape(x, height, 0.)-.19+.23*relief
        dy = y-max(.35, target)
        tucked = y-.5*(dy+sqrt(dy*dy+.059))
        blend = smooth(5.89, 8.84, z)
        return y+blend*(tucked-y), z+blend*(height-z)

    def guide(self, x, z, slate):
        # A tuft which begins on the shoulder can end several millimetres
        # farther down the curve of the rump. Follow that curve to its tip.
        above = z-self.station(x)[0]+.112
        z -= .5*(above+sqrt(above*above+.131))
        y = self.shape(x, z, slate)
        nx = self.shape(x-.225, z, slate) - self.shape(x+.225, z, slate)
        nz = self.shape(x, z-.225, slate) - self.shape(x, z+.225, slate)
        normal = V((nx, self.side*.45, nz)).normalized()
        return V((x, self.side*y, z)), normal


def _tufts(bird, fibres, flat, guide, x, z, rng, detail, *, nape=False):
    # Feather direction follows the nape, the diagonal lower boundary of the
    # olive saddle and finally the blue coverts. All dimensions below are mm.
    edge = smooth(3.42, .05, z-_wrist(x))
    diagonal = 3.03-.311*x+.36*sin(x*.85+z)+.19*cos(.72*z-1.26*x)
    slate = smooth(diagonal+1.55, diagonal-1.46, z+rng.uniform(-.69, .69))
    olive = _MEADOW.lerp(_SEDGE, .31+.15*cos(z+x*.83)+.12*sin(x*3.1+z*.87))
    steel = _STEEL.lerp(vane.SLATE, .33+.16*sin(z*1.25+x*.34)+.18*edge)
    # Neighbouring filaments share the slope of the back. A shallow wave
    # runs along the row and turns towards the blue margin over the wrist.
    # Follow the real change in height over the length of one contour.
    strength = rng.uniform(.82, 1.134)
    ridge = smooth(4.6, 11.6, z)
    if nape:
        # A long straight chord shortcuts the turn into the side of the
        # neck. Shorter groups can climb from below the longer feathers.
        run = rng.uniform(1.43, 2.31)
    else:
        run = rng.uniform(1.94, 3.29)+.17*slate+.41*edge
    slope = (guide.station(x-run)[0]-guide.station(x)[0])/run
    stream = sin(1.57*z-.34*x+.44*sin(.62*z+.28*x))
    ripple = cos(2.46*z-.55*x+.83)
    turn = (.019+.092*slate)*(1.-ridge) + .70*ridge*slope
    turn += .061*stream+.026*ripple+edge*(.151-.38*smooth(-4.2, 4.1, x))
    turn += rng.uniform(-.072, .069)
    if nape:
        turn = .73*turn-.061+.057*sin(.81*x+1.23*z)
    tone = olive.lerp(steel, slate+.128*(1.-slate)*(1.-.52*ridge))
    hue = tone*(strength+.041*stream+.026*ripple)
    root, n0 = guide.guide(x, z, slate)
    crest, n1 = guide.guide(x-.54*run, z+.41*run*turn, slate)
    tip, n2 = guide.guide(x-run, z+run*turn, slate)
    tangent = (tip-root).cross(n1).normalized()
    if tangent.length_squared < .98:
        return
    radius = rng.uniform(.147, .273)
    h = rng.uniform(.149, .284)+.026*stream+.054*edge
    if nape:
        radius *= .85
        h *= .49
    # A smooth overlapping core carries a small fan. Keep the fine margins
    # in order along the vane. The old independent offsets often crossed
    # above a neighbour, casting black seams across the olive shoulder.
    count = 5 if detail else 3
    for j in range(count+1):
        spread = ((j-rng.uniform(.13, .87))*2./count-1.) if j else 0.
        offset = tangent*(radius*spread)
        extra = rng.uniform(.018, .218)-.082*spread**2 if j else -.021
        lift = h*(rng.uniform(.91, 1.32)-.09*spread**2 if j else .83)
        width = rng.uniform(.014, .029) if j else radius*.83
        a = root-(.242 if nape else .165)*n0+.31*offset
        b = crest+.73*lift*n1+.91*offset
        c = tip+(tip-crest)*extra+lift*n2+offset*(.83+.28*edge)
        points = (a*.001, b*.001, c*.001)
        weights = tuple(bird.weight(p) for p in points)
        fibres.tuft(*points, n1, tangent, width*.001, hue*rng.uniform(.915, 1.095),
                    rng.uniform(.47, .62), weights, rng.uniform(.907, 1.092))
        # Recover the same clump at a lower arc when the shoulder opens.
        # Olive filaments nestle in the moving body coat. The blue edging
        # retracts underneath the greater and lesser coverts as they leave.
        first = len(fibres.xyz)-21
        for i, rise in enumerate((-.31, -.31, -.31, .04, .04, .04, .14)):
            k = first+3*i
            x = fibres.xyz[k]*1000.
            y = guide.side*fibres.xyz[k+1]*1000.
            z = fibres.xyz[k+2]*1000.
            # At the rump even a short feather can reach past the steep
            # contour. Fold its height as well as its width at full spread.
            cap = guide.station(x)[0]-.22-.69*slate
            seat = min(z, cap)
            reach = max(.16, guide.profile(x, seat)+rise-1.19*slate)
            flat.extend((.001*guide.side*min(y, reach), .001*seat))


def _nape(bird, fibres, flat, guide, detailed):
    """Interleave the short shoulder contours where the long roots thin out."""
    rng = Random(63803+guide.side)
    # Work in the same oblique coordinate as Saddle.hood. Stagger the
    # roots across the 2.67 mm step seen from the side in W08. Ahead
    # of the old cut-off, each root sits below the hood and its tip
    # points back into the olive feathers. Keep the old seed intact.
    courses, rows = (6, 96) if detailed else (4, 50)
    for i in range(courses):
        for j in range(rows):
            z = 2.88+9.92*(j+rng.random())/rows
            station = 8.06+3.46*(i+rng.random())/courses
            station += .107*sin(1.69*z+.64*i)+.092*cos(.86*z-.71*i)
            x = station-.287*z
            _tufts(bird, fibres, flat, guide, x, z, rng, detailed, nape=True)


def _flank_tips(bird, guide, brush, detailed, label):
    """The short body feathers along the front of the folded wrist stay on the bird."""
    patch = groom.Patch(bird)
    fibres = groom.Fibres()
    rng = Random(84133+guide.side)

    def sample(x, z):
        top, bottom, _ = guide.station(x)
        c = min(.999, max(-.999, (2.*z-top-bottom)/(top-bottom)))
        return patch.get(.001*x, -guide.side*acos(c))

    count = 302 if detailed else 104
    for i in range(count):
        z = rng.uniform(-6.65, -1.32)
        reach = rng.uniform(2.06, 3.85)
        # Some groups originate farther forward on the breast. The others
        # fall across the new curved edge in small irregular partings.
        if i % 3 == 0:
            x = rng.uniform(8.43, 9.84)-reach
        else:
            x = wrist_line(z, guide.side)+rng.uniform(-1.39, 1.31)
        fall = rng.uniform(.26, 1.03)+.19*sin(2.34*z+.79*x)
        p, pn, pt, ink, pw = sample(x+reach, z+fall)
        m, mn, mt, tone, mw = sample(x+.47*reach, z+.51*fall+.084*sin(2.*x))
        e, en, et, _, ew = sample(x, z)
        tint = ink.lerp(tone, .72)*rng.uniform(.83, 1.12)
        height = rng.uniform(.00022, .00051)
        width = rng.uniform(.00015, .00032)
        n = 5 if detailed else 3
        for j in range(n+1):
            s = (2.*(j-rng.uniform(.15, .85))/n-1.)*width if j else 0.
            h = height*rng.uniform(.77, 1.31) if j else .61*height
            tip = e+et*s+en*h+(e-m)*rng.uniform(-.28, .23)
            mid = m+mt*(s*.87)+mn*(.73*h)
            root = p+pt*(s*.24)-pn*.000082
            span = rng.uniform(.000014, .000031) if j else .61*width
            fibres.tuft(root, mid, tip, mn, mt, span, tint*rng.uniform(.92, 1.13),
                        rng.uniform(.59, .76), (pw, mw, ew), rng.uniform(.93, 1.08),
                        root_width=.42)
    fibres.publish(bird, label+" | Flank over wrist", brush)


def grow(bird, guide, brush, detailed, label):
    """Build the moving contact fringe in body coordinates with baked shape keys."""
    _flank_tips(bird, guide, brush, detailed, label)
    rng = Random(11218+guide.side)
    field = groom.Fibres()
    flat = array('f')
    count = 4080 if detailed else 1670
    for i in range(count):
        x = -16.57+27.39*(i+rng.random())/count
        top = min(14.38, guide.station(x)[0]-.23)
        floor = _wrist(x)+rng.uniform(-.41, .64)
        z = rng.uniform(floor, top)
        if guide.hood(x, z) < .02 or z > 14.15:
            continue
        _tufts(bird, field, flat, guide, x, z, rng, detailed)
    # A short overlapping fan follows the dorsal ridge, especially where
    # the long olive scapulars curve into the far side of the silhouette.
    for _ in range(310 if detailed else 113):
        x = rng.uniform(-14.55, 5.85)
        top = min(14.21, guide.station(x)[0])
        z = top-rng.uniform(.31, 2.69)
        _tufts(bird, field, flat, guide, x, z, rng, detailed)
    _nape(bird, field, flat, guide, detailed)
    obj = field.publish(bird, label+" | Mantle over scapula", brush)
    obj.shape_key_add(name="Basis", from_mix=False)
    open_key = obj.shape_key_add(name="Arm clears mantle", from_mix=False)
    if len(flat)*3 != 2*len(field.xyz):
        raise ValueError("Check shoulder feather point count")
    for j in range(len(flat)//2):
        field.xyz[3*j+1] = flat[2*j]
        field.xyz[3*j+2] = flat[2*j+1]
    open_key.data.foreach_set("co", field.xyz)
    return open_key
