"""Scrubbable great tit performance. All offsets are zero-based edit pictures."""
from dataclasses import dataclass, replace
from math import cos, pi, sin, tau


BRANCH = (-10., .2, 1.30)
BRAKE = (-.65, 0., .34)
RAIL = (0., 0., 0.)
NECK = (.48, 0., .287)
SEED = (.88, 0., .022)
BILL_GRIP = .57
CRACK = 39  # pictures after bite
VISITS = ("03", "04", "05", "06", "07", "10a", "10c", "10e", "12")
_SLOW = .14
_SLOPE = _SLOW + 3 * (1 - _SLOW)


def step(x, start, end):
    t = min(1., max(0., (x - start) / (end - start)))
    return t * t * (3 - 2 * t)


def pulse(x, start, peak, end):
    return step(x, start, peak) - step(x, peak, end)


def _travel(t):
    # Integral of a quadratic fall in velocity. Seven strokes share the same
    # clock as the distance travelled, including the last, slowly opening fan.
    return _SLOW * t + (1 - _SLOW) * (1 - (1 - t)**3)


def motion_seconds(ctx, i):
    """Local time for drifting snow. The edit and camera keep wall time."""
    if ctx.id == "04":
        start = ctx.event("launch")
        if i > start:
            length = ctx.n - 1 - start
            return (start + length * _travel((i - start) / length) / _SLOPE) / ctx.fps
    if ctx.id == "05":
        rate = _SLOW / _SLOPE
        after = max(0, i - ctx.contact)
        ramp = 1.5 * ctx.fps
        t = min(1., after / ramp)
        # Integrated smoothstep returns to normal speed with no velocity jump.
        recovery = ramp * t**3 * (1 - .5*t) + max(0, after - ramp)
        return (i * rate + (1 - rate) * recovery) / ctx.fps
    return i / ctx.fps


@dataclass(frozen=True)
class Foot:
    x: float = 0.
    z: float = 0.
    pitch: float = 0.
    # Medial/lateral order follows the original rig's -1, 0, 1, 2 (hallux).
    reach: tuple = (0., 0., 0., 0.)


@dataclass(frozen=True)
class Pose:
    root: tuple = RAIL
    yaw: float = 0.
    body: tuple = (0., 0., .64)
    pitch: float = 0.
    bank: float = 0.
    twist: float = 0.            # swivel above planted legs
    neck: tuple = NECK
    look: tuple = (.12, -.05, 0.)  # bill pitch, turn, head cant
    blink: float = 0.
    gape: float = 0.
    lift: float = 0.             # shoulder elevation in radians
    lag: float = 0.              # signed phase lag of the hand
    fold: float = 1.
    tail: float = .08
    fan: float = 0.
    press: float = 0.            # leg loading, independent of body pitch
    feet: tuple = (Foot(), Foot())

    @property
    def neck_angles(self):
        nod, turn, cant = self.look
        return cant - self.bank, nod - self.pitch, turn


def _watch(u, root=BRANCH, yaw=0.):
    # A small head snap, a held inspection, then sight down the flight path.
    near = step(u, .09, .125) - step(u, .37, .41)
    far = step(u, .46, .50) - step(u, .79, .84)
    listen = pulse(u, .17, .24, .38)
    breath = sin(tau * (2*u + .045*sin(tau*u)))
    turn = -.05 - .46*near + .31*far
    toes = .25*pulse(u, .27, .30, .35)
    return Pose(root=root, yaw=yaw, body=(.014*listen, -.015*near, .64 + .011*breath),
                pitch=.035*near - .024*far, bank=.023*near,
                look=(.12 + .14*listen - .14*far, turn, .14*listen - .07*far),
                blink=pulse(u, .42, .433, .456),
                tail=.08 + .022*breath + .14*pulse(u, .65, .68, .74),
                feet=(Foot(reach=(toes, 0., 0., 0.)), Foot()))


def _push(i, start, leaving):
    """Stay on the perch through the leg drive."""
    lead = min(18, start) if leaving else start
    if i < start - lead:
        # Angle the tail past the convex lens while facing out from the rail.
        return replace(_watch(i / (start - lead), RAIL, pi), twist=-.43)
    t = 1 + (i - start) / lead
    load = pulse(t, 0., .74, 1.)
    spring = step(t, .73, 1.)
    spread = step(t, .37, 1.)
    toes = tuple(step(t, onset, 1.) for onset in (.87, .83, .89, .78))
    if leaving:
        # Facing -X puts the rear claw next to the apron at X .136.
        # Its wrapped edge reaches .132, but the open tip would reach .205.
        toes = (*toes[:3], 0.)
    foot = Foot(reach=toes)
    return Pose(root=RAIL if leaving else BRANCH, yaw=pi if leaving else 0.,
                body=(.053*spring + .047*load, 0., .64 - .095*load + .037*spring),
                pitch=.21*load + .06*spring, press=load, twist=-.43 if leaving else 0.,
                look=(.12 + .058*load - .03*spring, -.05, 0.),
                lift=.94*step(t, .54, 1.), fold=1 - spread,
                tail=.08 + .094*load - .08*spring, fan=.74*spread,
                feet=(foot, foot))


def _air(phase, tuck, brake=0., extend=0.):
    """Keep the first downstroke over the perch, then use the full span."""
    first = 1 - step(phase, pi, tau)
    phase += .15 * sin(phase)
    lift = .10 + .84*cos(phase) + .09*brake
    lift += .49 * first * (1 - cos(phase)) / 2
    lag = sin(phase)
    feet = tuple(Foot(-.31*tuck + advance*extend,
                      .248*tuck + clearance*extend, .94*tuck,
                      (1 - .88*tuck,)*4)
                 for advance, clearance in ((.09, 0.), (.05, .026)))
    # Lengthen the neck along the flight line as the feet tuck away. Return
    # to the bind pivot before braking finishes and for every feeding pose.
    neck = (NECK[0] + .056*tuck, NECK[1], NECK[2] - .027*tuck)
    return Pose(body=(.053 - .112*brake, 0., .64 + .037*cos(phase) + .01*brake),
                pitch=.06 + .036*lag - .36*brake,
                neck=neck, look=(.09 + .025*lag - .042*brake - .04*tuck, -.05, 0.),
                lift=lift, lag=lag, fold=0.,
                tail=.075*(1 - cos(phase)) + .096*brake,
                fan=.74 - .49*tuck + .26*brake, feet=feet)


def _approach(s):
    if s >= 1.:
        return replace(_air(0., 0., 1., 1.), root=BRAKE)
    brake = step(s, .77, 1.)
    tuck = step(s, 0., .16) - step(s, .64, .93)
    p = _air(7*tau*s, tuck, brake, step(s, .79, 1.))
    x = BRANCH[0] + (BRAKE[0] - BRANCH[0])*s
    y = BRANCH[1]*(1 - step(s, 0., .85)) + .13*sin(tau*s)*sin(pi*s)
    z = (BRANCH[2] + (BRAKE[2] - BRANCH[2])*s + 2.6*s*(1 - s)
         + .28*pulse(s, 0., .073, .30))
    return replace(p, root=(x, y, z), yaw=-.064*sin(pi*s),
                   bank=.115*sin(tau*s)*sin(pi*s))


def _landing_foot(d, side, t):
    # Foot pivots stop separately. Closing the digits never rotates the pad.
    age = d - 2*side
    x = (.09 - .04*side)*(1 - step(t, .05, .93))
    z = .026*side*(1 - step(age, -2, 0))
    reach = tuple(1 - step(age, begin, end)
                  for begin, end in ((1, 8), (0, 6), (2, 10), (0, 9)))
    return Foot(x, z, 0., reach)


def _land(ctx, i):
    if i == 0:
        return _approach(1.)
    d = i - ctx.contact
    t = min(1., i / ctx.contact)
    # Match the incoming velocity. Lose horizontal speed before stopping
    # vertically, so the pad lands on the crown without skating along it.
    root = (BRAKE[0]*(1 - t)**2*(1 + .8*t), 0., BRAKE[2]*(1 - t)*(1 + .16*t))
    settle = step(d, 1, 27)
    load = pulse(d, 0, 6, 22)
    rebound = pulse(d, 15, 25, 36)
    fold = step(d, 8, 41)
    brace = pulse(t, 0., .62, 1.)
    sweep = step(t, 0., 1.)
    scan = step(d, 32, 38) - step(d, 49, 56)
    breath = .01*step(d, 21, 33)*sin(tau*d/max(1, ctx.n - 1 - ctx.contact))
    feet = tuple(_landing_foot(d, side, t) for side in range(2))
    return Pose(root=root, body=(-.059 + .029*sweep + .108*load + .03*settle,
                                 -.021*load + .009*rebound,
                                 .687 - .115*load - .047*settle + .015*rebound + breath),
                pitch=-.30 + .045*sweep + .194*load + .255*settle,
                bank=.059*load - .026*rebound - .03*brace,
                look=(.048 + .072*settle + .135*pulse(d, 2, 9, 24),
                      -.05 - .31*scan, -.073*scan),
                blink=pulse(d, 29, 31, 33),
                lift=1.03 - .51*brace - .21*sweep + .13*load - .82*fold,
                lag=.62*sin(tau*t) + .54*pulse(d, 5, 14, 33),
                fold=fold, tail=.096 + .092*brace - .106*load - .016*settle,
                fan=1 - step(d, 12, 45), press=pulse(d, 0, 5, 19), feet=feet)


def _fly_away(d):
    turn = step(d, 0, 40)
    p = _air(tau*d/6.5, step(d, 0, 8))
    # Hold through the last supported picture. At +1 the pads are already
    # at X about -.207. Ease the halluces into the existing tuck by +2.
    release = step(d, 0, 2)
    feet = tuple(replace(f, reach=(*f.reach[:3], f.reach[3]*release)) for f in p.feet)
    return replace(p, feet=feet, root=(-.22*d, .10*d*turn, .095*d),
                   yaw=pi - .43*turn, bank=-.21*pulse(d, 0, 19, 51),
                   twist=-.43*(1 - step(d, 0, 10)), pitch=p.pitch - .23*step(d, 0, 10))


def _feed(d, u):
    """Solve the breast position at closure from the actual beak and seed."""
    pitch, nod = .63, 1.08
    x = SEED[0] - NECK[0]*cos(pitch) - NECK[2]*sin(pitch) - BILL_GRIP*cos(nod)
    z = SEED[2] + NECK[0]*sin(pitch) - NECK[2]*cos(pitch) + BILL_GRIP*sin(nod)
    search = pulse(d, -49, -32, -19)
    dip = step(d, -12, 0) - step(d, 1, 13)
    opening = step(d, -8, -3) - step(d, -3, 0)
    hold = step(d, -8, -3) - step(d, CRACK + 6, CRACK + 12)
    shake = pulse(d, 26, 31, 35) - pulse(d, 32, 36, CRACK)
    swallow = pulse(d, CRACK, CRACK + 9, CRACK + 18)
    glance = step(d, 66, 70) - step(d, 86, 91)
    breath = .009*sin(3*tau*u)*(1 - step(d, -27, -13) + step(d, 55, 65))
    return Pose(body=(x*dip, 0., .64 + (z - .64)*dip + breath),
                pitch=pitch*dip + .11*search - .095*swallow,
                look=(.12 + (nod - .12)*dip + .41*search - .29*swallow + .14*shake,
                      -.05*(1 - dip) - .21*search + .20*shake - .48*glance, -.13*glance),
                gape=.175*hold + .125*opening + .025*swallow,
                blink=pulse(d, 49, 51, 53), press=.62*dip, tail=.08 - .38*dip)


def pose(ctx, i):
    """Direct lookup. No simulation, dependency graph or previous pose needed."""
    if ctx.id == "03":
        return _watch(ctx.u(i))
    if ctx.id in ("04", "12"):
        leaving = ctx.id == "12"
        start = ctx.event("depart" if leaving else "launch")
        if i < start:
            return _push(i, start, leaving)
        if leaving:
            return _fly_away(i - start)
        return _approach(_travel((i - start) / (ctx.n - 1 - start)))
    if ctx.id == "05":
        return _land(ctx, i)
    if ctx.id == "06":
        return _feed(i - ctx.event("bite"), ctx.u(i))
    if ctx.id == "07":
        # Turn one white cheek toward the feeder. Let the eye settle before
        # capture, keeping the eyelid and saccade off the extracted picture.
        d = i - ctx.event("capture")
        hold = step(d, -22, -15) - step(d, 13, 19)
        return Pose(body=(0., 0., .64 + .009*sin(2*tau*ctx.u(i))*(1 - hold)),
                    look=(.12 - .08*hold, -.05 - .54*hold, .075*hold),
                    blink=pulse(d, 20, 22, 24))
    # Same perch, three brief returns. Inspect the tray, listen, scan the sky.
    t = ctx.u(i)
    level = pulse(t, 0., .48, 1.)
    if ctx.id == "10a":
        return Pose(pitch=.26*level, look=(.16 + .53*level, -.16, 0.), tail=.13*level)
    if ctx.id == "10c":
        return Pose(look=(.09, -.2 + .48*step(t, .36, .44), .22*level),
                    blink=pulse(t, .68, .71, .76), tail=.12*level)
    if ctx.id == "10e":
        return Pose(pitch=-.07*level, look=(-.32*level, -.11 - .56*level, -.11*level))
    raise ValueError(f"No bird performance for shot {ctx.id}")
