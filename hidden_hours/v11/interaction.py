"""Shared device surfaces and hand targets in metres, sampled in absolute MapV2 pictures."""
from dataclasses import dataclass
from math import atan2, cos, pi, sin
from types import MappingProxyType

from .contract import FPS, Study


Point = tuple[float, float, float]
UP = (0., 0., 1.)


def _add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def _mix(a, b, t):
    if t == 0. or t == 1.:
        return a if t == 0. else b
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def _ease(value, start, end):
    t = min(1., max(0., (value - start) / (end - start)))
    return t * t * t * (10. + t * (6. * t - 15.))


def _glide(value, start, end):
    """Integrate a smooth rise and fall in speed around a steady reach."""
    t = min(1., max(0., (value - start) / (end - start)))
    ramp = .22
    if ramp <= t <= 1. - ramp:
        return (t - .5*ramp)/(1. - ramp)
    u = min(t, 1. - t)/ramp
    distance = ramp*u**3*(1. - .5*u)/(1. - ramp)
    return distance if t < .5 else 1. - distance


@dataclass(frozen=True)
class Pose:
    """Local +X right, +Y toward the top, +Z out of the surface."""
    location: Point
    pitch: float = 0.
    yaw: float = 0.

    @property
    def rotation(self):
        return self.pitch, 0., self.yaw  # Blender XYZ

    def vector(self, local):
        x, y, z = local
        c, s = cos(self.pitch), sin(self.pitch)
        y, z = c*y - s*z, s*y + c*z
        c, s = cos(self.yaw), sin(self.yaw)
        return c*x - s*y, s*x + c*y, z

    def point(self, local):
        return _add(self.location, self.vector(local))

    @property
    def normal(self):
        return self.vector(UP)

    def offset(self, local):
        return Pose(self.point(local), self.pitch, self.yaw)


# The back and top glass are flush with the limits of the fitted case.
DESK_Z = 0.
PHONE_SIZE = (.075, .157, .010)
PHONE_RADIUS = .0115
HALF_W, HALF_H, HALF_D = (d / 2 for d in PHONE_SIZE)
GLASS_LOCAL = (0., 0., HALF_D)
DISPLAY_SIZE = (.0657, .146)
DISPLAY_RADIUS = .008
ALERT_CENTER = (0., .016, 0.)  # On glass. Keep the thumbnail left of the tap.
ALERT_SIZE = (.061, .044)
TAP_LOCAL = (.016, .013, 0.)
REST = Pose((-.208, -.052, DESK_Z + HALF_D), yaw=.085)
HELD = Pose((-.200, -.103, .185), atan2(.8, .6), .100)
# Seat near the upper part of the flat side band to leave room above the desk.
THUMB_LOCAL = (HALF_W, -.056, .0027)
INDEX_LOCAL = (-HALF_W, -.031, .0027)
SUPPORT_LOCAL = (-.027, -.052, -HALF_D)

# Desk coordinates throughout. A lid child uses SCREEN_LOCAL directly.
DECK = Pose((.035, .015, DESK_Z))
DECK_SIZE = (.314, .220)
DECK_TOP = .0115
TRACKPAD = (.035, -.046, DECK_TOP)
TRACKPAD_SIZE = (.119, .062)
HINGE = Pose((.035, .120, .012), atan2(.96, .28))
LID_SIZE = (.314, .213, .005)
SCREEN_LOCAL = (0., .105, LID_SIZE[2] / 2)
SCREEN = HINGE.offset(SCREEN_LOCAL)
SCREEN_SIZE = (.3016, .1885)

PITCH = .01905
KEY_GAP = .0026
WELL_CENTER = (.035, .0575, DECK_TOP)
WELL_SIZE = (.287, .111)
KEY_TOP = .0128
TRAVEL = .0015
BED_TOP = .0078
CAP_DEPTH = .00235


@dataclass(frozen=True)
class Key:
    """Plan dimensions include the skirt. The surface pivot is the top centre."""
    x: float
    y: float
    width: float
    height: float

    def top(self, press=0.):
        return self.x, self.y, KEY_TOP - press * TRAVEL


def _keyboard():
    # Each row occupies 15 pitch units, including half the gap at each end.
    rows = (
        (.10495, (("Esc", 1.5), *(f"F{i}" for i in range(1, 13)), ("Del", 1.5))),
        (.050 + 2*PITCH, (*"`1234567890-=", ("Backspace", 2))),
        (.050 + PITCH, (("Tab", 1.5), *"QWERTYUIOP[]", ("\\", 1.5))),
        (.050, (("Caps", 1.75), *"ASDFGHJKL;'", ("Enter", 2.25))),
        (.050 - PITCH, (("Shift", 2.25), *"ZXCVBNM,./", ("Shift R", 2.75))),
        (.050 - 2*PITCH, ("Fn", ("Ctrl", 1.25), ("Meta", 1.25), ("Alt", 1.25),
                          ("Space", 5), ("Alt R", 1.25), "Ctrl R", "Left", "Up", "Right")),
    )
    for row, (y, keys) in enumerate(rows):
        cursor = -7.5
        for item in keys:
            label, units = (item, 1) if isinstance(item, str) else item
            x = DECK.location[0] + (cursor + units/2) * PITCH
            cursor += units
            width = units*PITCH - KEY_GAP
            height = .0128 if row == 0 else PITCH - KEY_GAP
            if label == "Up":
                half = (height - .0015) / 2
                shift = (height - half) / 2
                yield "Up", Key(x, y + shift, width, half)
                yield "Down", Key(x, y - shift, width, half)
            else:
                yield label, Key(x, y, width, height)


KEYS = MappingProxyType(dict(_keyboard()))


@dataclass(frozen=True)
class Cues:
    notice: int
    tap: int
    desk_start: int
    date: int
    species: int
    enter: int
    insert_start: int
    reminder: int
    insert_end: int
    repeat: int


def cues(ctx: Study) -> Cues:
    """Share the last glyph of each typed field with its physical keystroke."""
    scenes = {item["id"]: item for item in ctx.timeline["scenes"]}
    row, insert = scenes["09"], scenes["10b"]
    start = row["start"]
    enter = ctx.event("09", "key")
    first = start + 42
    last = min(enter, start + row["cuts"][0]) - 3
    date = first + round((last - first) * 3 / 7)
    return Cues(ctx.event("08", "notice"), ctx.event("08", "tap"), start,
                date, last, enter, insert["start"], ctx.event("10b", "notice"),
                insert["start"] + insert["n"], ctx.event("10d", "key"))


@dataclass(frozen=True)
class Grip:
    wrist: Point
    thumb: Point
    index: Point
    middle: Point
    approach: float
    pinch: float
    support: float


@dataclass(frozen=True)
class Reach:
    wrist: Point
    pad: Point
    normal: Point
    approach: float
    pressure: float


@dataclass(frozen=True)
class Interaction:
    phone: Pose
    glass: Pose
    tap: Point
    display: str
    left: Grip
    right: Reach
    key: str | None
    press: float

    def key_top(self, label):
        return KEYS[label].top(self.press if label == self.key else 0.)


def _buzz(age):
    """Two damped pulses in the plane of the desk."""
    result = 0.
    for onset in (0., .135):
        t = age/FPS - onset
        if 0. <= t < .13:
            result += (1. - t/.13)**2 * sin(2*pi*9*t)
    return result


def _phone(f, c):
    # Pinch, lift, then rotate. On the descent the case lies flat before it
    # touches the table. The two sides of the edit contain the same held pose.
    lift = _ease(f, c.notice + 37, c.tap - 26) * (1 - _ease(f, c.desk_start + 2, c.desk_start + 25))
    tilt = _ease(lift, .09, .96)
    arc = 4*lift*(1 - lift)
    buzz = _buzz(f - c.notice) + _buzz(f - c.reminder)
    d = f - c.tap
    recoil = _ease(d, -1, 1) * (1 - _ease(d, 1, 6))
    settle = sin(.35*d) * _ease(d, -26, -20) * (1 - _ease(d, -12, -4))
    location = _add(_mix(REST.location, HELD.location, lift),
                    (.0006*buzz - .009*arc, -.004*arc + .0007*recoil,
                     .019*arc - .0006*recoil + .00065*settle))
    return Pose(location, HELD.pitch*tilt - .008*recoil + .006*settle,
                REST.yaw + (HELD.yaw - REST.yaw)*lift + .041*arc + .002*buzz)


def _grasp(f, c, phone):
    age, down = f - c.notice, f - c.desk_start
    # Finish the long reach above the case. On return raise the palm first
    # so opening the side pads needs very little sideways travel.
    approach = _glide(age, 1, 29) * (1 - _glide(down, 30, 58))
    lower = _ease(age, 24, 36) * (1 - _ease(down, 25, 37))
    pinch = _ease(age, 31, 37) * (1 - _ease(down, 25, 29))
    # The low back edge bounds available space for the curled middle finger.
    clearance = phone.point((0., -HALF_H, -HALF_D))[2] - DESK_Z
    support = _ease(clearance, .021, .103)
    away = 1 - approach
    shift = (-.100*away, -.164*away, .056*(1 - lower) + .080*away*approach)

    def place(local):
        return phone.point(_add(local, shift))

    # The thumb has more room to open. Limit the index travel toward the
    # next knuckle, especially while the finger backs are still nearly level.
    thumb = place(_add(THUMB_LOCAL, (.0022*(1 - pinch), 0., 0.)))
    index = place(_add(INDEX_LOCAL, (-.0014*(1 - pinch), 0., 0.)))
    # Clear the wall, curl underneath, then seat the third pad against the back.
    drop = _ease(clearance, .021, .060)
    curl = _ease(clearance, .051, .087)
    load = _ease(clearance, .080, .103)
    middle = place(_add(SUPPORT_LOCAL, (-.030*(1 - curl), 0.,
                                        .013*(1 - drop) - .011*(drop - load))))
    wrist = place((-.020, -.157, .040 - .003*pinch))
    return Grip(wrist, thumb, index, middle, approach, pinch, support)


_PARKED = Reach((.208, -.432, .120), (.115, -.306, .092), UP, 0., 0.)


def _reach(pad, wrist_offset, normal, approach, pressure):
    if approach == 0.:
        return _PARKED
    arc = (0., 0., .14*approach*(1 - approach))
    wrist = _mix(_PARKED.wrist, _add(pad, wrist_offset), approach)
    tip = _mix(_PARKED.pad, pad, approach)
    return Reach(_add(wrist, arc), _add(tip, arc), normal, approach, pressure)


def _tap(d, glass):
    approach = _ease(d, -35, -6) * (1 - _ease(d, 3, 29))
    close = _ease(d, -9, 0) * (1 - _ease(d, 1, 6))
    hover = 1 - close
    pressure = _ease(d, -1, 0) * (1 - _ease(d, 0, 2))
    pad = glass.point(_add(TAP_LOCAL, (.034*hover, -.019*hover, .028*hover)))
    wrist = glass.vector((.149, -.039, .045 - .016*hover))
    # Rotate toward the glass progressively while coming in from the right.
    normal = Pose(glass.location, glass.pitch*approach, glass.yaw).normal
    return _reach(pad, wrist, normal, approach, pressure)


def _typing(f, c):
    """Track the cap through its return spring before lifting the pad."""
    if f >= c.repeat - 36:
        hits = (("Enter", c.repeat),)
        aim, arc = KEYS["Enter"].top(), 0.
        approach = _ease(f, c.repeat - 36, c.repeat - 12)
    else:
        hits = (("N", c.date), ("T", c.species), ("Enter", c.enter))
        # Leave the cut parked. The free hand can already start towards N
        # while the supporting hand is lowering the phone to the desk.
        approach = _glide(f, c.desk_start + 6, c.date - 12)
        across = _ease(f, c.date + 3, c.species - 8)
        return_key = _ease(f, c.species + 5, c.enter - 8)
        aim = _mix(KEYS["N"].top(), KEYS["T"].top(), across)
        aim = _mix(aim, KEYS["Enter"].top(), return_key)
        arc = 4*(across*(1 - across) + return_key*(1 - return_key))
    approach *= 1 - _ease(f, hits[-1][1] + 20, hits[-1][1] + 40)
    if approach == 0.:
        return _PARKED, None, 0.
    label, hit = min(hits, key=lambda pair: abs(f - pair[1]))
    d = f - hit
    press = _ease(d, -1, 0) * (1 - _ease(d, 0, 2))
    seat = _ease(d, -6, -1) * (1 - _ease(d, 2, 6))
    relax = _ease(f, hits[-1][1] + 4, hits[-1][1] + 15)
    if seat == 1.:
        pad = KEYS[label].top(press)
    else:
        hover = 1 - seat
        pad = _add(aim, ((.002 + .009*relax)*hover, -(.004 + .011*relax)*hover,
                         (.009 + .004*relax + .013*arc)*hover))
    # Most key travel comes from the knuckles. The wrist follows by a fraction.
    wrist_z = .054 + .007*arc + .002*relax - .001*seat - .0003*press
    wrist = (.053 + .007*arc, -.141, wrist_z - pad[2])
    return _reach(pad, wrist, UP, approach, seat), label if seat else None, press


def sample(ctx: Study, frame: float) -> Interaction:
    """World-space targets for an absolute picture, independent of seek order."""
    c = cues(ctx)
    phone = _phone(frame, c)
    glass = phone.offset(GLASS_LOCAL)
    if c.notice <= frame < c.tap:
        display = "alert"
    elif c.tap <= frame < c.insert_start:
        display = "photo"
    elif c.reminder <= frame < c.insert_end:
        display = "reminder"
    else:
        display = "asleep"
    if frame < c.desk_start:
        right, key, press = _tap(frame - c.tap, glass), None, 0.
    else:
        right, key, press = _typing(frame, c)
    return Interaction(phone, glass, glass.point(TAP_LOCAL), display,
                       _grasp(frame, c, phone), right, key, press)
