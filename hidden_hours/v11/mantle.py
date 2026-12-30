"""Short contour feathers where the upper wing tucks into the neck and mantle."""
from array import array
from functools import lru_cache
from math import cos, pi, sin, sqrt
from random import Random

from mathutils import Vector as V

from . import groom, vane
from .anatomy import rgb
from .groom import smooth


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
        edge *= smooth(-19.42, -13.1, x)
        # A soft return into the marginal coverts removes the thick dark
        # lip which stood proud of the leading edge in the 411 profile.
        layer = 2.94+.12*slate+.087*cos(1.69*z+.39*x)
        layer -= 1.53*smooth(1.81, -.93, z-_wrist(x))
        layer += .059*sin(2.32*z-.81*x)+.079*cos(1.39*z+.56*x)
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
    edge = smooth(3.42, .05, z-_wrist(x))
    diagonal = 3.03-.311*x+.36*sin(x*.85+z)+.19*cos(.72*z-1.26*x)
    slate = smooth(diagonal+1.55, diagonal-1.46, z+rng.uniform(-.69, .69))
    olive = _MEADOW.lerp(_SEDGE, .31+.15*cos(z+x*.83)+.12*sin(x*3.1+z*.87))
    steel = _STEEL.lerp(vane.SLATE, .26+.19*sin(z*1.25+x*.34)+.18*edge)
    tone = olive.lerp(steel, slate)
    hue = tone*rng.uniform(.67, 1.25)
    run = rng.uniform(1.49, 3.29)+.29*slate+.49*edge
    turn = (.052+.104*slate-.268*smooth(6., 12., z)-.126*sin(.61*x+z*.92))
    turn += .096*cos(2.47*z-.4*x)+edge*(.15-.42*smooth(-4.2, 4.1, x))
    turn += rng.uniform(-.235, .191)
    root, n0 = guide.guide(x, z, slate)
    crest, n1 = guide.guide(x-.54*run, z+.41*run*turn, slate)
    tip, n2 = guide.guide(x-run, z+run*turn, slate)
    tangent = (tip-root).cross(n1).normalized()
    if tangent.length_squared < .98:
        return
    radius = rng.uniform(.153, .335)
    h = rng.uniform(.175, .566)
    # A thin overlap catches the light on the steel margin without making
    # a continuous ridge which would read as a hard leading edge in profile.
    for j in range(6 if detail else 4):
        offset = tangent*(radius*rng.uniform(-1., 1.) if j else 0.)
        extra = rng.uniform(-.11, .26) if j else -.036
        lift = h*(rng.uniform(.61, 1.6) if j else .81)
        width = rng.uniform(.018, .046) if j else radius*.75
        a = root-.21*n0+.2*offset
        b = crest+.75*lift*n1+.73*offset
        c = tip+(tip-crest)*extra+lift*n2+offset*(1.+.42*edge)
        points = (a*.001, b*.001, c*.001)
        weights = tuple(bird.weight(p) for p in points)
        fibres.tuft(*points, n1, tangent, width*.001, hue*rng.uniform(.86, 1.17),
                    rng.uniform(.49, .66), weights, rng.uniform(.84, 1.16))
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
            cap = guide.section(round(10.*x))[0]-.22-.69*slate
            seat = min(z, cap)
            reach = max(.16, guide.profile(x, seat)+rise-1.19*slate)
            flat.extend((.001*guide.side*min(y, reach), .001*seat))


def grow(bird, side, flank, brush, detailed, label):
    """Build the moving contact fringe in body coordinates with baked shape keys."""
    guide = Saddle(bird, flank, side)
    rng = Random(11218+side)
    field = groom.Fibres()
    flat = array('f')
    count = 3920 if detailed else 1630
    for i in range(count):
        x = -14.69+25.51*(i+rng.random())/count
        top = min(14.38, guide.section(round(10.*x))[0]-.23)
        floor = _wrist(x)+rng.uniform(-.41, .64)
        z = rng.uniform(floor, top)
        if guide.hood(x, z) < .02 or z > 14.15:
            continue
        _tufts(bird, field, flat, guide, x, z, rng, detailed)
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
