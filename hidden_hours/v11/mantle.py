"""Short contour feathers where the upper wing tucks into the neck and mantle."""
from array import array
from functools import lru_cache
from math import cos, pi, sin, sqrt
from random import Random

from mathutils import Vector as V

from . import groom, vane
from .anatomy import rgb
from .groom import smooth


_STEEL = rgb("566e8a")
_MEADOW = rgb("757f43")
_SEDGE = rgb("939451")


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

    def profile(self, x, z):
        top, bottom, radius = self.section(round(10.*x))
        s = min(.999, max(-.999, (2.*z-top-bottom)/(top-bottom)))
        return radius*sqrt(1.-s*s)*(1.-.048*s)

    @staticmethod
    def hood(x, z):
        # The dark hood and cheek sweep forward as they approach the breast.
        return smooth(11.45, 6.85, x+.287*z)

    def shape(self, x, z, slate):
        inner = self.profile(x, z)
        edge = self.hood(x, z)*smooth(14.55, 10.1, z)
        layer = 2.98 + .23*slate + .08*cos(1.69*z+.39*x)
        return inner+.12 + max(0., self.flank(x, z)+layer-inner)*edge

    def guide(self, x, z, slate):
        y = self.shape(x, z, slate)
        nx = self.shape(x-.225, z, slate) - self.shape(x+.225, z, slate)
        nz = self.shape(x, z-.225, slate) - self.shape(x, z+.225, slate)
        normal = V((nx, self.side*.45, nz)).normalized()
        return V((x, self.side*y, z)), normal


def _tufts(bird, fibres, flat, guide, x, z, rng, detail):
    # Feather direction follows the nape, the diagonal lower boundary of the
    # olive saddle and finally the blue coverts. All dimensions below are mm.
    diagonal = 4.12-.357*x+.23*sin(x*.93+z)
    slate = smooth(diagonal+1.06, diagonal-1.37, z+rng.uniform(-.37, .37))
    olive = _MEADOW.lerp(_SEDGE, .2+.12*cos(z+x*.83)+.066*sin(x*3.1+z*.87))
    steel = _STEEL.lerp(vane.SLATE, .19+.19*sin(z*1.25+x*.34))
    tone = olive.lerp(steel, slate)
    hue = tone*rng.uniform(.78, 1.15)
    run = rng.uniform(1.71, 3.61) + .42*slate
    turn = (.06+.12*slate-.27*smooth(6., 12., z)-.061*sin(x+z*.84))
    turn += rng.uniform(-.17, .15)
    root, n0 = guide.guide(x, z, slate)
    crest, n1 = guide.guide(x-.54*run, z+.41*run*turn, slate)
    tip, n2 = guide.guide(x-run, z+run*turn, slate)
    tangent = (tip-root).cross(n1).normalized()
    if tangent.length_squared < .98:
        return
    radius = rng.uniform(.124, .298)
    h = rng.uniform(.18, .48)
    # A thin overlap catches the light on the steel margin without making
    # a continuous ridge which would read as a hard leading edge in profile.
    for j in range(6 if detail else 4):
        offset = tangent*(radius*rng.uniform(-1., 1.) if j else 0.)
        extra = rng.uniform(-.064, .14) if j else -.036
        lift = h*(rng.uniform(.61, 1.6) if j else .81)
        width = rng.uniform(.018, .046) if j else radius*.75
        a = root-.21*n0+.2*offset
        b = crest+.75*lift*n1+.73*offset
        c = tip+(tip-crest)*extra+lift*n2+offset
        points = (a*.001, b*.001, c*.001)
        weights = tuple(bird.weight(p) for p in points)
        fibres.tuft(*points, n1, tangent, width*.001, hue*rng.uniform(.86, 1.17),
                    rng.uniform(.49, .66), weights, rng.uniform(.84, 1.16))
        # Recover the same clump at a lower arc when the shoulder opens.
        # Olive filaments nestle in the moving body coat. The blue edging
        # retracts underneath the greater and lesser coverts as they leave.
        for point, count, rise in ((a, 3, -.31), (b, 3, .04), (c, 1, .14)):
            y = guide.profile(point.x, point.z)
            side = guide.side
            depth = max(0., side*point.y-y-rise+1.19*slate)
            flat.extend([.001*side*depth]*count)


def grow(bird, side, flank, brush, detailed, label):
    """Build the moving contact fringe in body coordinates with baked shape keys."""
    guide = Saddle(bird, flank, side)
    rng = Random(11218+side)
    field = groom.Fibres()
    flat = array('f')
    count = 3920 if detailed else 1630
    for i in range(count):
        x = -10.71+21.53*(i+rng.random())/count
        top = min(14.38, guide.section(round(10.*x))[0]-1.46)
        floor = -.54+.035*(x+1.)**2 + .23*sin(x*1.32)
        z = rng.uniform(floor, top)
        if guide.hood(x, z) < .02 or z > 14.15:
            continue
        _tufts(bird, field, flat, guide, x, z, rng, detailed)
    obj = field.publish(bird, label+" | Mantle over scapula", brush)
    obj.shape_key_add(name="Basis", from_mix=False)
    open_key = obj.shape_key_add(name="Arm clears mantle", from_mix=False)
    if len(flat)*3 != len(field.xyz):
        raise ValueError("Check shoulder feather point count")
    for j, depth in enumerate(flat):
        field.xyz[3*j+1] -= depth
    open_key.data.foreach_set("co", field.xyz)
    return open_key
