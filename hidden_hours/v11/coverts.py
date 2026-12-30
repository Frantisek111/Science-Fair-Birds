"""Short upper and lower tail feathers over the independently moving fan."""
from math import cos, sin, sqrt, tau
from random import Random

from mathutils import Vector

from . import anatomy, groom
from .groom import smooth


# Distance behind the thorax, back height, underside and half width in mm.
# The vane roots run inside the rump. Their edges sweep around both sides
# of the bases of the twelve long tail feathers, below the folded wing.
_SECTIONS = (
    (17., 8.6, -12.4, 12.35), (22., 6.1, -11.2, 11.32),
    (26., 4.65, -10.97, 10.83), (31., 2.45, -10.61, 10.83),
    (36., .12, -10.22, 10.57), (42., -2.22, -9.93, 10.06),
    (49., -4.59, -9.76, 8.87), (57., -6.34, -9.53, 7.52),
)

_SLATE = anatomy.rgb("65798e")
_EDGE = anatomy.rgb("566c7f")
_DEEP = anatomy.rgb("303f50")
_WARM = anatomy.rgb("d6d1bc")
_PALE = anatomy.rgb("c8c8bb")


def _follow(point):
    # All overlapping vanes follow the same bend irrespective of their
    # individual rest lengths. Lock their ends to the fan during braking.
    return smooth(25., 45., -1000.*point.x)


def _feather(surface, fibres, tier, index, count, rng, detail):
    arc = tau/count
    offset = (index+.43*tier+rng.uniform(-.083, .083))*arc
    twist = .047*sin(offset*3.17)+rng.uniform(-.021, .021)
    sweep = (.071+.027*tier)*sin(offset)
    phase = rng.random()*tau
    root = (24.3, 21.8, 18.9)[tier]+rng.uniform(-1.04, .98)
    length = (54.9, 45.4, 37.6)[tier]-root-3.75*sin(offset)**2
    length += rng.uniform(-1.02, .94)
    width = arc*rng.uniform(.872, 1.032)
    brightness = rng.uniform(.86, 1.12)
    start = _SLATE.lerp(_EDGE, .37+.22*cos(offset*3))
    vent = _WARM.lerp(_PALE, .5+.37*cos(offset*5.2))

    def point(t, u):
        # A feather narrows near its insertion, then tapers into an uneven,
        # rounded tip. Adjacent webs have slightly different worn edges.
        taper = max(0., t-.59)/.41
        flare = (.37+.63*smooth(0., .41, t))*sqrt(max(.001, 1.-taper**2))
        wear = .047*sin(37*t+phase)+.013*sin(81*t-1.6*phase)
        a = offset+sweep*(t-.21)+twist*t*t + width*u*flare*(1.+wear)
        s = root + length*t - .49*u*u*flare
        high, low, breadth = anatomy._section(_SECTIONS, s)
        c, h = cos(a), sin(a)
        n = Vector((-.145-.084*c, h, c)).normalized()
        p = Vector((-s, breadth*h, .5*(high+low+(high-low)*c)))
        lift = (.11+.29*tier-.27*u*u+.077*u+.065*sin(11*t+phase))
        lift += .043*smooth(.063, 0., abs(u)) - 1.16*smooth(.31, .0, t)
        p += n*lift
        under = smooth(-.26, -.78, c)
        shade = start.lerp(_DEEP, (.11+.4*t)*(1.-.33*tier))
        colour = shade.lerp(vent, under)
        colour *= brightness*(.87+.16*t+.054*u+.08*smooth(.15, .96, abs(u)))
        return p, n, colour

    rows = []
    steps = 30 if detail else 16
    for j in range(steps+1):
        row = []
        for u in (-1., -.93, -.67, -.32, -.058, 0., .058, .29, .64, .919, 1.):
            p, _, ink = point(j/steps, u)
            row.append((p*.001, ink))
        rows.append(row)
    surface.strip(rows, loop=False)

    # Narrow separated barbs on top of each opaque web. These follow the
    # same arch, including on the ventral side when the tail tilts down.
    pairs = 48 if detail else 20
    for k in range(pairs):
        t = .16+.71*(k+rng.random())/pairs
        for sign in (-1., 1.):
            reach = sign*rng.uniform(.76, 1.12)
            run = rng.uniform(.087, .154)*(1.-.39*smooth(.65, .9, t))
            p, n0, _ = point(t, sign*rng.uniform(.03, .31))
            m, n, colour = point(t+run*.49, reach*.63)
            e, n1, _ = point(t+run, reach)
            tangent = (e-p).cross(n).normalized()
            end = rng.uniform(.062, .226)
            pts = ((p-.049*n0)*.001, (m+.098*n)*.001, (e+end*n1)*.001)
            fibres.tuft(*pts, n, tangent, rng.uniform(.000018, .000055),
                        colour*rng.uniform(.83, 1.11), rng.uniform(.48, .65),
                        tuple(map(_follow, pts)), rng.uniform(.92, 1.13), root_width=.42)


def grow(ctx, tail):
    """The trunk owns the rows. A weighted hook follows the animated pygostyle."""
    bird, rng = ctx.bird, Random(73041)
    shell, brush = anatomy.Shell(), groom.Fibres()
    for tier, count in enumerate((16, 19, 21)):
        for i in range(count):
            _feather(shell, brush, tier, i, count, rng, ctx.detail == "hero")
    coat = bird.mesh("Rump | Tail coverts", shell,
                     anatomy.material("Slate and vent | Contour", .58, grain=1630.,
                                      bump=.000021), bird.body)
    fringe = brush.publish(bird, "Rump | Exposed barbs",
                           groom.material("Slate and vent | Tips", .063), joint=bird.body)
    for obj, weights in ((coat, list(map(_follow, shell.points))), (fringe, brush.weights)):
        anatomy.hook(obj, tail.root, bird.tail, weights, "Tail bend")
    return coat, fringe
