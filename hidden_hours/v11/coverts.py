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
_RUMP = anatomy.rgb("636956")
_SMOKE = anatomy.rgb("526273")
_WARM = anatomy.rgb("d6d1bc")
_PALE = anatomy.rgb("c8c8bb")
_ASH = anatomy.rgb("a3a6a4")


def _follow(point):
    # All overlapping vanes follow the same bend irrespective of their
    # individual rest lengths. Lock their ends to the fan during braking.
    return smooth(25., 45., -1000.*point.x)


def _loose_tips(fibres, point, seed, length, crown, detail):
    """Narrow groups sweep across the dorsal rows and beyond the vane ends."""
    rng = Random(seed)
    groups = round((21 if detail else 9)*crown)
    for j in range(groups):
        # A few groups carry over the rounded end. Others part along the
        # middle of the web. Keep their heading closer to the shaft than
        # the small interlocked barbs below them.
        end_t = rng.uniform(.969, .998) if j % 3 == 0 else rng.uniform(.54, .972)
        run = rng.uniform(2.94, 5.32)/length
        side = -1. if j % 2 else 1.
        reach = side*rng.uniform(.16, .95)
        p, pn, _ = point(end_t-run, .53*reach)
        m, mn, shade = point(end_t-.44*run, .84*reach)
        e, en, _ = point(end_t, reach)
        # A broad web contracts at its tip. Aim the last free barbs in
        # the preceding direction rather than turning back to the shaft.
        sweep = (m-p).normalized()
        transverse = sweep.cross(mn).normalized()
        if transverse.length_squared < .98:
            continue
        flow = smooth(.79, .999, end_t)
        e = e.lerp(m+.44*run*length*sweep, .86*flow)
        width = rng.uniform(.13, .33)
        height = rng.uniform(.106, .285)
        value = rng.uniform(.86, 1.095)
        count = 6 if detail else 3
        for i in range(count):
            s = (2.*(i+rng.uniform(.12, .88))/count-1.)*width
            lift = height*rng.uniform(.83, 1.17)
            overhang = rng.uniform(-.24, .38)+flow*rng.uniform(.04, .94)
            root = p-.059*pn+.25*s*transverse
            mid = m+.72*lift*mn+.84*s*transverse
            tip = e+overhang*sweep+lift*en+s*transverse
            pts = (root*.001, mid*.001, tip*.001)
            fibres.tuft(*pts, mn, transverse, rng.uniform(.000015, .000033),
                        shade*(value*rng.uniform(.9, 1.13)), rng.uniform(.52, .69),
                        tuple(map(_follow, pts)), rng.uniform(.93, 1.14), root_width=.42)


def _flank(p, c):
    # The wing overlaps the side of the rump. Even the horizontal part
    # of a distal web has descended below the blue ridge at this point.
    return smooth(-3.42, -6.61, p.z)*smooth(.58, .08, c)


def _vent_tips(brush, point, seed, length, offset, detail):
    """Fine separated tips falling back from each flank towards the vent."""
    rng = Random(seed)
    downhill = 1. if sin(offset) > 0 else -1.
    groups = 37 if detail else 14
    for j in range(groups):
        t = .33+.66*(j+rng.random())/groups
        run = min(t-.043, rng.uniform(2.54, 5.18)/length)
        u = rng.uniform(-.86, .86)
        shift = downhill*rng.uniform(.09, .38)
        p, pn, _ = point(t-run, max(-.91, min(.91, u*.82-shift)))
        m, mn, shade = point(t-.44*run, u*.94-.46*shift)
        e, en, _ = point(t, u)
        amount = _flank(m, mn.z)*smooth(-.97, -.42, mn.z)
        if amount < .05 or rng.random() > amount:
            continue
        # Near a tip the outer edge hooks in towards the shaft. Comb
        # across that edge, leaving individual strands clear of the web.
        e = e.lerp(m+.79*(m-p), .86*smooth(.71, .98, t))
        e.z -= rng.uniform(.14, .72)*smooth(-.9, -.15, mn.z)
        flow = (e-p).normalized()
        across = flow.cross(mn).normalized()
        if across.length_squared < .98:
            continue
        height = rng.uniform(.29, .73)
        width = rng.uniform(.16, .43)
        tint = shade.lerp(_PALE, rng.uniform(.02, .29))*rng.uniform(.84, 1.04)
        number = 7 if detail else 4
        for i in range(number):
            s = (2.*(i+rng.uniform(.1, .9))/number-1.)*width
            lift = height*rng.uniform(.84, 1.19)
            root = p-.083*pn+.29*s*across
            mid = m+.71*lift*mn+.91*s*across
            tip = e+lift*en+rng.uniform(-.25, .65)*flow+s*across
            pts = (root*.001, mid*.001, tip*.001)
            brush.tuft(*pts, mn, across, rng.uniform(.000018, .000042),
                       tint*rng.uniform(.84, 1.15), rng.uniform(.56, .71),
                       tuple(map(_follow, pts)), rng.uniform(.95, 1.13), root_width=.42)


def _feather(surface, fibres, flanks, tier, index, count, rng, detail):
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
    crown = smooth(-.12, .69, cos(offset))
    # Break the straight ends of the three upper rows without changing
    # the attachment points or the pale feathers wrapping the underside.
    length += crown*(1.34*sin(2.72*index+.81*tier)+.68*cos(phase))
    length = min(length, 56.06-root)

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
        lift -= crown*(.094*tier+.11*smooth(.73, 1., t))
        p += n*lift
        under = smooth(-.26, -.78, c)
        shade = start.lerp(_DEEP, (.11+.4*t)*(1.-.33*tier))
        # Keep the transition from olive to slate continuous between
        # interlocking rows, following distance down the back.
        if crown > 0.:
            top = _RUMP.lerp(_SMOKE, smooth(20., 35., s+.91*sin(5.*a)))
            top = top.lerp(_DEEP, .43*smooth(38., 55., s))
            shade = shade.lerp(top, .67*crown)
        colour = shade.lerp(_ASH, .78*_flank(p, c)).lerp(vent, under)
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
    if crown > 0.:
        _loose_tips(fibres, point, 42117+318*tier+index, length, crown, detail)
    if abs(sin(offset)) > .38:
        _vent_tips(flanks, point, 85993+113*tier+index, length, offset, detail)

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
    shell, brush, flanks = anatomy.Shell(), groom.Fibres(), groom.Fibres()
    for tier, count in enumerate((16, 19, 21)):
        for i in range(count):
            _feather(shell, brush, flanks, tier, i, count, rng, ctx.detail == "hero")
    coat = bird.mesh("Rump | Tail coverts", shell,
                     anatomy.material("Slate and vent | Contour", .58, grain=1630.,
                                      bump=.000021), bird.body)
    tips = groom.material("Slate and vent | Tips", .063)
    fringe = brush.publish(bird, "Rump | Exposed barbs", tips, joint=bird.body)
    edge = flanks.publish(bird, "Rump | Flank tips", tips, joint=bird.body)
    for obj, weights in ((coat, list(map(_follow, shell.points))),
                         (fringe, brush.weights), (edge, flanks.weights)):
        anatomy.hook(obj, tail.root, bird.tail, weights, "Tail bend")
    return coat, fringe, edge
