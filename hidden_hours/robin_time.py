"""Time the supplied robin's native actions. The mixer uses the same clock."""
from math import ceil, floor

from kinematics import _travel


_START = "land_fly_start_A"
_AIR = "air_fly_A0"
_LAND = "land_fly_end_A"
_IDLE, _LOOK, _DIP = "land_idle_A0", "land_idle_A1", "land_idle_A2"
_FPS = 30

# One-based frames of the original 30 fps clips. Each shared end pose counts
# once. The wing mesh lows exclude two small preparatory twitches at 2 and 8.
_END = {_START: 37, _AIR: 31, _LAND: 37, _IDLE: 26, _LOOK: 73, _DIP: 75}
_LOWS = {_START: (13, 18, 23, 28, 35), _AIR: (7, 14, 22, 29), _LAND: (6,)}


def _span(names):
    return sum(_END[name] - 1 for name in names)


def _ease(t, incoming, outgoing):
    """Cubic between 0 and 1, with slopes relative to the average speed."""
    # Keep time monotonic even if a revised cut leaves a very short idle.
    incoming, outgoing = min(incoming, 3.), min(outgoing, 3.)
    return t + t*(1-t)*((incoming-1)*(1-t) + (1-outgoing)*t)


def _flight(ctx):
    leaving = ctx.id == "12"
    release = ctx.event("depart" if leaving else "launch")
    lead = min(18, release) if leaving else release
    rest = release - lead
    watch = (_LOOK, _DIP, _IDLE) if rest else ()
    span = _span(watch)
    end = ctx.n - 1
    if leaving:
        # Continue past the camera at native speed, without a second brake.
        remaining = (end-release)*_FPS/ctx.fps - (_END[_START]-15)
        clips = watch + (_START,) + (_AIR,)*max(0, ceil(remaining/(_END[_AIR]-1)))
    else:
        clips = (_START, _AIR, _LAND)

    def frame(i):
        if i < release:
            # Start 11 is the compressed breast. Extend on the same picture
            # that the supporting feet release, then trail the legs behind.
            u = (i-rest)/lead
            if u < .74:
                return 1 + 10*_ease(u/.74, .35, .55)
            return 11 + 4*_ease((u-.74)/.26, .5, 1.8)
        if leaving:
            return 15 + (i-release)*_FPS/ctx.fps
        # Start 15..37, Air 1..31, Land 1..11. Distance and pose decelerate
        # together, right through the raised fan on the last wide picture.
        return 15 + 62*_travel((i-release)/(end-release))

    return clips, [1 + span*i/rest if i < rest else span + frame(i)
                   for i in range(ctx.n)]


def _landing(ctx):
    hit, cut, end = ctx.contact, ctx.cuts[0], ctx.n - 1
    rate = 5/hit
    # Reach Land 37 at the recovery cut. Finish a whole number of breaths
    # before the next scene, matching the idle speed at the join.
    breath = _END[_IDLE]-1
    breaths = max(1, round((end-cut)*_FPS/ctx.fps/breath))
    idle_rate = breath*breaths/(end-cut)
    average = 21/(cut-hit)

    def frame(i):
        if i <= hit:
            return 11 + 5*i/hit
        if i < cut:
            t = (i-hit)/(cut-hit)
            return 16 + 21*_ease(t, rate/average, idle_rate/average)
        return 37 + breath*breaths*(i-cut)/(end-cut)

    return (_LAND,) + (_IDLE,)*breaths, [frame(i) for i in range(ctx.n)]


def _clock(ctx):
    """An unwrapped source frame at each zero-based local picture."""
    if ctx.id in ("04", "12"):
        return _flight(ctx)
    if ctx.id == "05":
        return _landing(ctx)
    if ctx.id in ("06", "07"):
        # A2 gives the lowest bill at 53, before a further reach to the seed.
        # A1 raises the bill to its high point at 48 for the feeder camera.
        if ctx.id == "06":
            names, cue, before = (_IDLE, _DIP, _LOOK), "bite", _END[_IDLE]-1 + 52
        else:
            names = (_LOOK, _IDLE, _LOOK)
            cue, before = "capture", _span(names[:2]) + 47
        at = ctx.event(cue)
        after = _span(names) - before
        return names, [1 + before*i/at if i <= at else
                       1 + before + after*(i-at)/(ctx.n-1-at)
                       for i in range(ctx.n)]
    names = {"03": (_DIP, _LOOK),
             "10a": (_DIP,), "10c": (_LOOK,), "10e": (_IDLE, _IDLE)}[ctx.id]
    span = _span(names)
    return names, [1 + span*i/(ctx.n-1) for i in range(ctx.n)]


def _strips(ctx):
    """Split the sampled clock exactly where matching poses share a subframe."""
    clips, clock = _clock(ctx)
    names = iter(clips)
    name = next(names)
    keys = [(0., clock[0])]
    base = 0
    for i, value in enumerate(clock[1:], 1):
        while value > base + _END[name]:
            edge = base + _END[name]
            join = i-1 + (edge-clock[i-1])/(value-clock[i-1])
            if join > keys[-1][0]:
                keys.append((join, _END[name]))
            yield name, keys
            base = edge - 1
            name = next(names)
            keys = [(join, 1.)]
        keys.append((float(i), value-base))
    yield name, keys


def downstrokes(ctx):
    """Fractional local offsets of visible wing lows, usable outside Blender."""
    result = []
    if ctx.id in ("04", "12"):
        for name, keys in _strips(ctx):
            for (a, x), (b, y) in zip(keys, keys[1:]):
                for low in _LOWS.get(name, ()):
                    if x < low <= y:
                        result.append(a + (b-a)*(low-x)/(y-x))
    return result


def animate(ctx, rig):
    """Keep the original armature and clips editable under the travel controls."""
    import bpy

    actions = {a.name.rsplit("|", 1)[-1]: a for a in bpy.data.actions
               if a.name.startswith("Bird|Bird|")}
    if len(actions) < 15:
        raise ValueError("The supplied Eurasian robin should have all 15 native actions")
    for name, end in _END.items():
        action = actions.get(name)
        if (not action or not action.slots or abs(action.frame_range[0]-1) > .01
                or abs(action.frame_range[1]-end) > .01):
            raise ValueError(f"Check the original robin's 30 fps import for {name}")
    for action in actions.values():
        action.use_fake_user = True
    # Remove the imported static spread pose from playback only.
    rig.animation_data_clear()
    data = rig.animation_data_create()
    data.use_nla = True
    for index, (name, keys) in enumerate(_strips(ctx), 1):
        action = actions[name]
        track = data.nla_tracks.new()
        track.name = f"{index:02} | {name}"
        # Pad only the outer edges of the file for subframe shutter samples.
        if keys[0][0] == 0:
            keys.insert(0, (-1., keys[0][1]))
        if keys[-1][0] == ctx.n-1:
            keys.append((float(ctx.n), keys[-1][1]))
        first = keys[0][0] + 1
        strip = track.strips.new(name, floor(first), action)
        strip.action_slot = action.slots[0]
        strip.extrapolation = 'NOTHING'
        strip.blend_type = 'REPLACE'
        strip.use_sync_length = False
        strip.frame_start = first
        strip.frame_end = keys[-1][0] + 1
        strip.use_animated_time = True
        curve = next(c for c in strip.fcurves if c.data_path == "strip_time")
        points = curve.keyframe_points
        points.clear()
        points.add(len(keys))
        for point, (offset, source) in zip(points, keys):
            point.co = offset+1, source
            point.interpolation = 'LINEAR'
        curve.update()
    rig.update_tag()
