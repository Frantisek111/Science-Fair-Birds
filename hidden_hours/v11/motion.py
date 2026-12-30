"""Absolute MapV2 pictures drive a single, continuously retimed great tit."""
from dataclasses import dataclass
from math import cos, pi, sin, tau

from mathutils import Euler, Vector

from .contract import CONTACT, FPS, LAUNCH, SECOND_CONTACT, TAKEOFF


NECK = Vector((.012, 0, .009))
EYES = tuple(Vector((.025, s*.00955, .016)) for s in (-1, 1))
BILL = Vector((.032, 0, .013))
TIP = Vector((.0421, 0, .01245))
# Head-space kernel centre fitted between the two distal edges at full
# pickup gape. The lowering solve and the transfer must use this same point.
MOUTH = Vector((.041651, 0, .0105345))
KERNEL = Vector((.050, 0, .0052))
SHOULDERS = tuple(Vector((.005, s*.012, .010)) for s in (-1, 1))
TAIL = Vector((-.032, 0, -.008))


def ease(a, b, x):
    s = min(1., max(0., (x-a)/(b-a)))
    return s*s*(3.-2.*s)


def pulse(a, b, c, x):
    return ease(a, b, x)*(1.-ease(b, c, x))


# Real seconds of animal action per screen second. Integrate the smooth
# transitions analytically so shutters and isolated stills agree on phase.
_RATES = ((425, .85), (468, .31), (482, .105), (LAUNCH, .096), (518, .083),
          (560, .062), (601, .035), (632, .025), (678, .019), (692, .025),
          (721, .18), (756, .80), (799, 1.))
_RETURN = ((-15, 1.), (-5, .24), (10, .24), (32, .48), (62, 1.))


def _integral(frame, rates=_RATES):
    result = (frame-rates[0][0])*rates[0][1]
    for (a, low), (b, high) in zip(rates, rates[1:]):
        if frame <= a:
            break
        t = min(1., (frame-a)/(b-a))
        area = (b-a)*t**3*(1.-.5*t) + max(0., frame-b)
        result += (high-low)*area
    return result/FPS


_RELEASE = _integral(LAUNCH)
_FLIGHT = _integral(CONTACT)-_RELEASE


def seconds(frame, depart=None):
    result = _integral(frame)-_RELEASE
    if depart is not None and frame-depart > _RETURN[0][0]:
        d = frame-depart
        result += _integral(d, _RETURN)-(d-_RETURN[0][0])/FPS
    return result


@dataclass(frozen=True)
class Foot:
    position: Vector
    rotation: Euler
    reach: tuple  # I (hallux), II (medial), III, IV. One is open.


@dataclass(frozen=True)
class Pose:
    position: Vector
    rotation: Euler
    look: Euler
    feet: tuple
    seconds: float
    phase: float
    spread: float
    fan: float
    brake: float
    load: float
    blink: float
    gape: float

    def body_world(self, point):
        return self.position + self.rotation.to_matrix() @ point

    def head_world(self, point):
        return self.body_world(NECK + self.look.to_matrix() @ (point-NECK))


def _path(u):
    # Nonzero horizontal velocity on release and just before impact.
    s = u*u*(3.-2.*u) + u*(1.-u)*(.57-.8*u)
    origin = Vector(TAKEOFF)*(1.-s)
    origin.z += .44*u*(1.-u)
    origin.y -= .018*sin(pi*u)**2
    return origin


def _feet(frame, origin, tuck, reverse, release):
    pair = []
    for index, side in enumerate((-1, 1)):
        sign = -1 if reverse else 1
        pos = origin + Vector((-sign*.017*tuck, sign*side*(.010+.001*tuck),
                               .016*tuck))
        if reverse or frame <= LAUNCH:
            # Uncurl before the jump. The plantar pad carries the final load.
            reach = tuple((1.-.67*tuck)*ease(release-7+j*.6, release, frame)
                          for j in (0, 2, 1, 3))
        else:
            touch = SECOND_CONTACT if index else CONTACT
            age = frame-touch
            if index:
                pos.z += .00185*ease(646, 677, frame)*(1.-ease(-2, 0, age))
            # Lower the distal tips during the flare, before the pads load.
            approach = (1.-.67*tuck)*(1.-.29*ease(-21, -2, age))
            reach = tuple(approach*(1.-ease(start, end, age))
                          for start, end in ((0, 10), (1, 8), (0, 6), (2, 9)))
        pair.append(Foot(pos, Euler((0., -.38*tuck, pi if reverse else 0.)), reach))
    return tuple(pair)


def _blink(frame, cues):
    return max(pulse(c-1.6, c, c+2.2, frame) for c in cues)


def _hold(d, first, last):
    """A quick turn onto a fixed point, then a slightly slower release."""
    return ease(first-3, first, d)-ease(last, last+5, d)


class Performance:
    """Only cue numbers enter the actor. No current-scene time or saved code."""

    def __init__(self, ctx):
        self.bite = ctx.event("06", "bite")
        self.capture = ctx.event("07", "capture")
        self.depart = ctx.event("12", "depart")
        self.return_cut = next(s["start"] for s in ctx.timeline["scenes"] if s["id"] == "12")

    def __call__(self, frame):
        t = seconds(frame, self.depart)
        u = max(0., min(1., t/_FLIGHT))
        origin = _path(u)
        tuck = ease(0., .044, t)*(1.-ease(_FLIGHT-.111, _FLIGHT-.032, t))
        brake = ease(_FLIGHT-.107, _FLIGHT-.016, t)*(1.-ease(686, 714, frame))
        load = pulse(CONTACT, 689, 711, frame)
        push = pulse(478, 485, LAUNCH, frame)
        lift = pulse(485, LAUNCH, 504, frame)
        spread = ease(-.022, .040, t)*(1.-ease(688, 715, frame))
        fan = .09 + .24*spread + .32*lift + .58*brake
        # The first power stroke begins fast and decelerates into the flare.
        # Extrapolate at the two end rates through the unfolding and recovery.
        turns = 8.82*u - 1.75*u*u
        turns += (8.82*min(0., t) + 5.32*max(0., min(t-_FLIGHT, .18)))/_FLIGHT
        phase = tau*turns
        cruise = sin(pi*u)**2
        breathe = sin(tau*.91*t)
        perched = 1.-spread
        x = -.001 + .002*push + .0095*lift - .005*brake + .003*load
        z = (.0365 + .00045*breathe*perched - .0049*push + .0048*lift
             + .003*brake - .0064*load - .00135*cos(phase)*cruise)
        position = origin + Vector((x, -.0009*load, z))
        rotation = Euler((.042*load - .065*cruise, -.17+.19*lift+.403*cruise
                          -.074*brake+.155*load, -.083*cruise))
        # Body motion and gaze separate. Short saccades are followed by holds.
        glance = ease(381, 385, frame)-ease(421, 426, frame)
        listen = ease(438, 441, frame)-ease(456, 460, frame)
        search = ease(714, 719, frame)-ease(746, 751, frame)
        inspect = pulse(self.capture-50, self.capture-24, self.capture-9, frame)
        watch = _hold(frame-self.bite, 56, 83)
        listen_again = _hold(frame-self.capture, -116, -93)
        look = Euler((.054*glance-.096*listen+.07*search,
                      .139-.17*cruise+.18*brake+.087*listen+.20*search,
                      -.081-.164*glance+.46*listen-.34*search-.42*inspect+.071*cruise))
        look.x += .093*listen_again-.034*watch
        look.y += .10*listen_again-.235*watch
        look.z += .52*watch-.36*listen_again
        # A second brief, monocular inspection in the camera photograph.
        lens = ease(self.capture-7, self.capture-3, frame)-ease(
            self.capture+10, self.capture+13, frame)
        look.x -= .078*lens
        look.z += .39*lens
        blink = _blink(frame, (393, 447, 717, self.bite+23, self.capture-36,
                               self.capture+19, self.depart-44))
        gape = 0.
        reverse = frame >= self.return_cut

        if self.bite-42 <= frame <= self.bite+44:
            # Solve the exact position of the closed grip from the stationary
            # kernel, sharing a two-sided hold across the attachment key.
            d = frame-self.bite
            lower = ease(-42, -1, d)*(1.-ease(1, 17, d))
            swallow = pulse(14, 23, 44, d)
            # Open above the kernel. Take up the last 0.020 rad from
            # outside its shoulder, easing into the fitted grip at bite-1.
            gape = .395*ease(-12, -7, d)*(1.-ease(17, 26, d))
            gape += .020*pulse(-12, -7, -1, d)
            gape += .055*pulse(13, 19, 23, d)
            angles = Euler((0., .65, 0.))
            glance_down = Euler((0., .60, 0.))
            grip = NECK + glance_down.to_matrix() @ (MOUTH-NECK)
            position = position.lerp(KERNEL-angles.to_matrix() @ grip, lower)
            rotation = Euler(tuple(a+(b-a)*lower for a, b in zip(rotation, angles)))
            look = Euler(tuple(a+(b-a)*lower for a, b in zip(look, glance_down)))
            look.y -= .21*swallow
        elif 1553 <= frame <= 1617:
            # 10a. Inspect the tray with one eye, then tip the closed bill
            # down. The chest settles just behind the neck. Blink on the rise.
            check = _hold(frame, 1562, 1570)
            dip = ease(1568, 1574, frame)-ease(1580, 1586, frame)
            near = _hold(frame, 1586, 1605)
            position.z -= .00068*(ease(1570, 1576, frame)-ease(1581, 1589, frame))
            look.x += .070*check-.026*dip+.047*near
            look.y += .095*check+.397*dip-.079*near
            look.z += -.184*check+.067*dip-.212*near
            blink = max(blink, _blink(frame, (1583,)))
        elif 1668 <= frame <= 1736:
            # 10c. Cross directly between two bearings, then cock the
            # head a little farther once the near cheek has come round.
            turn = ease(1696, 1700, frame)
            far = ease(1674, 1677, frame)-turn
            near = turn-ease(1721, 1726, frame)
            tilt = _hold(frame, 1705, 1716)
            look.x += -.077*far+.046*near+.106*tilt
            look.y += -.033*far+.048*near-.040*tilt
            look.z += .310*far-.249*near
        elif 1785 <= frame <= 1871:
            # 10e. Lift from the housing to the sky in two steps, keeping
            # the near eye open towards the camera on the negative Y side.
            housing = _hold(frame, 1796, 1808)
            sky = ease(1812, 1817, frame)-ease(1855, 1863, frame)
            follow = _hold(frame, 1824, 1842)
            look.x += -.063*housing+.128*sky-.085*follow
            look.y += .050*housing-.190*sky-.070*follow
            look.z += .107*housing-.224*sky-.108*follow
        elif reverse:
            # The camera returns after the desk sequence. The bird is facing
            # away from the product with the same anatomical left and right.
            d = frame-self.depart
            action = t-seconds(self.depart, self.depart)
            h = max(0., action)
            push = pulse(-8, -3, 0, d)
            lift = pulse(-3, 0, 4, d)
            spread = ease(-3, 2, d)
            fan = .11+.54*pulse(-5, 1, 8, d)+.20*spread
            phase = tau*max(turns, 10.+18.*action)
            origin = Vector((-2.35*h, .57*h, .96*h))
            position = origin + Vector((.001-.009*lift, 0., z-.004*push+.004*lift))
            rotation = Euler((0., -.17+.32*spread, pi-.21*spread))
            scan = _hold(d, -128, -103)-.76*_hold(d, -72, -52)
            look = Euler((.03-.082*scan, .14-.09*spread+.07*scan,
                          .24*pulse(-32, -20, -8, d)+.41*scan))
            tuck = ease(0., .043, action)

        feet = _feet(frame, origin, tuck, reverse, self.depart if reverse else LAUNCH)
        return Pose(position, rotation, look, feet, t, phase, spread, fan, brake,
                    load, blink, gape)
