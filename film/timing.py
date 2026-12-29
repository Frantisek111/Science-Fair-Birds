"""Shot boundaries and easing for the Daybreak Blender studies.

The edit uses zero-based frame offsets. Subtract one from Blender's frame
number at the boundary, before computing a pose or looking up a shot.
Curve parameters follow Tejashmakwana/motionmaxxing, revision 8c8ec0f.
"""

from bisect import bisect_right
from math import expm1


FPS = 30
FRAMES = 8 * FPS
ACCENT = 56
LANDING = ACCENT  # The first three cuts share toe contact on the accent.
CAPTURE_LANDING = 84
SLOW_RATE = .16
RAMP_FRAMES = 8
ORIGINALS = ("impact", "matchcut", "ink")
CUTS = {
    "impact": (40, 92, 184),
    "matchcut": (36, 96, 185),
    "ink": (42, 90, 182),
    "capture": (22, 112, 185),
}
# Keep a separate output stem for the supplied robin. It performs the
# same camera edit and stays aligned with both original Capture movies.
CUTS["robin"] = CUTS["capture"]


def edit(study):
    return "capture" if study == "robin" else study


def landing(study):
    return CAPTURE_LANDING if edit(study) == "capture" else LANDING


def markers(study):
    # MotionMaxxing only sees actual edits. The extra markers in Blender let
    # the editor jump to the lens reflection and the later physical contact.
    frames = [0, *CUTS[study]]
    if edit(study) == "capture":
        frames.extend((ACCENT, CAPTURE_LANDING))
    return sorted(frames)


def flight_time(f):
    """Source pose time for Capture. The camera and the mix keep wall time."""
    if f >= CAPTURE_LANDING:
        # A floating-point Blender property must stay floating point even
        # when the recovered motion advances by exactly one frame.
        return float(LANDING + f - CAPTURE_LANDING)
    # Integrate a cubic smoothstep in velocity, keeping both position and
    # velocity continuous at the joins. The middle span advances at 16%.
    def integral(start):
        x = f - start
        if x <= 0:
            return 0
        if x >= RAMP_FRAMES:
            return x - RAMP_FRAMES/2
        t = x / RAMP_FRAMES
        return RAMP_FRAMES * t**3 * (1 - .5*t)

    lost = (1-SLOW_RATE) * (integral(ACCENT-RAMP_FRAMES)
                            - integral(CAPTURE_LANDING-RAMP_FRAMES))
    # The existing rig expects its compression and recovery to start at 56.
    return f - lost - SLOW_RATE * (CAPTURE_LANDING - ACCENT)


def shot(study, f):
    """Return the shot number (0–3), local offset and duration in frames."""
    if not 0 <= f < FRAMES:
        raise ValueError(f"Frame offset {f} is outside this study")
    cuts = CUTS[study]
    index = bisect_right(cuts, f)
    start = cuts[index - 1] if index else 0
    end = cuts[index] if index < len(cuts) else FRAMES
    return index, f - start, end - start


def events(study):
    """Return the actual edit boundaries for MotionMaxxing's look.py."""
    return [{"type": "cut", "frame": f} for f in CUTS[study]]


def ease(name, t):
    """Map time to travel, clamped outside the motion's active interval."""
    t = min(1.0, max(0.0, t))
    if name == "softLand":
        return expm1(-3.41 * t) / expm1(-3.41)
    if name == "snapSettle":
        # Fast pickup with a residual linear drift into the landing.
        def travel(x):
            return 0.058 * x - 0.942 * expm1(-x / 0.118)

        return travel(t) / travel(1.0)
    if name == "accelExit":
        return t ** 2.6
    if name == "whip":
        return 1.0 - (1.0 - t) ** 2.52
    if name == "softInOut":
        return t ** 1.42 / (t ** 1.42 + (1.0 - t) ** 1.42)
    if name == "cruise":
        return t
    raise ValueError(f"Unknown motion curve {name!r}")


def tween(f, start, end, name="softLand"):
    """Normalized motion progress with explicit endpoints, safe to scrub."""
    if end <= start:
        raise ValueError("A motion must end after it starts")
    return ease(name, (f - start) / (end - start))
