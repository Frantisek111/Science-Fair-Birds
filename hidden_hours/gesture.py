"""Bake the pickup, alert and log entry against the actual desk controls."""
from math import pi, sin

from mathutils import Euler, Quaternion, Vector as V

import dexterity
import world as w


_HELD = V((-2.78, -.74, 2.57))
_READ = V((.73, -.074, .042))
_PARK = V((.74, -4.64, .54))  # Behind the front lip at y = -3.9.
_Z = (0., 0., 1.)
_ALERT = V((-.12, .235, .006))
_TRAVEL = .022


def _step(i, a, b):
    t = min(1., max(0., (i-a)/max(.001, b-a)))
    return t*t*(3-2*t)


def _pulse(i, a, b, c):
    return _step(i, a, b) - _step(i, b, c)


def _vibrate(ctx, i):
    # Two short motor bursts at the same offsets as the desk sound.
    amount = 0.
    for onset in (0., .135):
        t = (i-ctx.event("notice"))/ctx.fps - onset
        if 0 <= t < .13:
            amount += (1-t/.13)*sin(2*pi*9*t+.8)
    return amount


def _phone(ctx, i, phone, origin, angles):
    lift = buzz = rock = breathe = 0.
    if ctx.id in ("08", "10b"):
        buzz = _vibrate(ctx, i)
    if ctx.id == "08":
        notice, tap = ctx.event("notice"), ctx.event("tap")
        phase = (i-notice)/(tap-notice)
        lift = _step(phase, .34, .76)
        rock = _pulse(i, tap-1, tap+1, tap+6)
        breathe = _step(phase, .71, .84)*(1-_step(i, tap+8, ctx.n-1))
        breathe *= sin(.177*(i-tap)+.26)
    elif ctx.id == "09":
        lift = 1-_step(i, 2, 25)
    arc = sin(pi*lift)
    center = origin.lerp(_HELD, lift)
    center += V((.011*buzz-.106*arc, -.057*arc+.012*breathe,
                 .14*arc+.019*breathe-.013*rock))
    # Lift the lower edge off the desk before pitching toward the observer.
    euler = angles.lerp(_READ, lift*(.8+.2*lift))
    euler += V((-.013*rock+.009*breathe, -.056*arc, .004*buzz+.037*arc))
    phone.location = center
    phone.rotation_euler = euler
    phone.keyframe_insert(data_path="location", frame=i+1)
    phone.keyframe_insert(data_path="rotation_euler", frame=i+1)
    return center, Euler(euler).to_quaternion(), lift


def _hold(ctx, i, hand, center, turn, lift):
    if ctx.id == "08":
        notice = ctx.event("notice")
        phase = (i-notice)/(ctx.event("tap")-notice)
        approach = _step(phase, .05, .24)
        lower = _step(phase, .212, .303)
        pinch = _step(phase, .263, .335)
        gather = _step(phase, .18, .366)
    else:
        # Settle the case first. The wrist rises after the pads separate.
        pinch = 1-_step(i, 25, 29)
        gather = 1-_step(i, 24, 31)
        lower = 1-_step(i, 28, 33)
        approach = 1-_step(i, 30, 42)
    support = _step(lift, .17, .46)
    offset = V((-1.58, -3.95, 0.))*(1-approach)
    offset.z = .56*(1-lower) + .21*sin(pi*approach)
    local = Quaternion(_Z, -.16*(1-approach))
    hand.pose(i+1, offset, local, (1-pinch, support, 1-gather), (center, turn))


def _point(i, hand, target, rotation, reach, lift, press, gather):
    # Subtract the measured pad position in the oriented hand frame.
    pos = _PARK.lerp(target, reach)
    pos += V((.16, -.19, .51))*sin(pi*reach)
    q = Quaternion(_Z, .23).slerp(rotation, reach)
    weights = (.28+(lift-.28)*reach, press, .49+(gather-.49)*reach)
    hand.pose(i+1, pos - q @ hand.seat, q, weights)


def _tap(ctx, i, hand, center, turn, glass):
    d = i-ctx.event("tap")
    reach = _step(d, -35, -6)*(1-_step(d, 3, min(29, ctx.n-1-ctx.event("tap"))))
    close = _step(d, -11, 0)*(1-_step(d, .6, 6))
    contact = _pulse(d, -1.5, 0, 2.25)
    # Pull diagonally clear of the picture as it opens. The index comes from
    # the right, with the other fingers gathered behind the moving pad.
    away = V((.48, -.386, .182))*(1-close)
    target = center + turn @ (glass + _ALERT + away)
    q = turn @ Quaternion(_Z, 1.055 + .105*(1-close))
    _point(i, hand, target, q, reach, .79*(1-close), contact,
           .19+.48*_pulse(d, -17, -3, 10))


def _writing(ctx):
    """Two quiet strokes finish Jan and robin as those fields appear."""
    if ctx.id == "09":
        ready = min(ctx.event("key")-3, ctx.cuts[0]-3)
        if ready >= 57 and ctx.event("key")-ready >= 12:
            return (42+round((ready-42)*3/7), ready)
    return ()


def _keycap(control, top, i, hits):
    weight = max(_pulse(i, hit-1, hit, hit+2) for hit in hits)
    control.location = top - V((0., 0., _TRAVEL*weight))
    control.keyframe_insert(data_path="location", frame=i+1)
    return control.location.copy()


def _type(ctx, i, hand, stage, enter, letter, strokes):
    key = ctx.event("key")
    target = _keycap(stage.enter, enter, i, (key,))
    slide = 1.
    if strokes:
        start = _keycap(stage.keys["N"], letter, i, strokes)
        slide = _step(i, strokes[-1]+1, key-8)
        target = start.lerp(target, slide)
    # In 09 the hand comes over from the phone and enters the close view
    # already moving. The short 10d insert begins with the index poised.
    hits = (*strokes, key)
    reach = _step(i, hits[0]-32, hits[0]-8) if ctx.id == "09" else 1.
    reach *= 1-_step(i, key+8, min(key+33, ctx.n-1))
    close = max(_step(i, hit-6, hit-1)*(1-_step(i, hit+1, hit+6)) for hit in hits)
    pressure = max(_step(i, hit-3, hit-1)*(1-_step(i, hit+1, hit+4)) for hit in hits)
    arc = sin(pi*slide)
    hover = 1-close
    target += hover*V((-.064+.033*sin(.18*i), -.073+.051*arc, .032+.14*arc))
    q = Quaternion(_Z, .21+.193*(1-slide)+.034*sin(.15*i)*hover)
    gather = .23+.49*max(_pulse(i-hit, -10, -3, 9) for hit in hits)
    _point(i, hand, target, q, reach, (.48+.37*arc)*hover, pressure, gather)


def animate(ctx, stage):
    """Bake the real prop controls and expose the anatomical contact points."""
    if ctx.id not in ("08", "09", "10b", "10d"):
        return
    w.scene.frame_set(1)
    origin = stage.phone.location.copy()
    angles = V(stage.phone.rotation_euler)
    if ctx.id == "10b":
        for i in range(ctx.n):
            _phone(ctx, i, stage.phone, origin, angles)
        w.scene.frame_set(1)
        return

    dexterity.materials()
    left = None
    if ctx.id in ("08", "09"):
        left = dexterity.Hand(True, parent=stage.phone)
    if ctx.id == "08":
        right = dexterity.Hand(False, marker="Observer | glass contact")
        stage.tap_tip = right.tip
        glass = stage.glass.location.copy()
    else:
        right = dexterity.Hand(False, marker="Observer | Enter contact")
        stage.key_tip = right.tip
        strokes = _writing(ctx)
        enter = stage.enter.location.copy()
        letter = stage.keys["N"].location.copy() if strokes else None
    stage.hands = tuple(hand.skin for hand in (left, right) if hand)
    for i in range(ctx.n):
        if left:
            center, turn, lift = _phone(ctx, i, stage.phone, origin, angles)
            _hold(ctx, i, left, center, turn, lift)
        if ctx.id == "08":
            _tap(ctx, i, right, center, turn, glass)
        else:
            _type(ctx, i, right, stage, enter, letter, strokes)
    right.bake_tip(w.scene, ctx.n)
    w.scene.frame_set(1)
