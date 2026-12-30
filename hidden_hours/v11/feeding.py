"""Camera tests on the original feeding action. Frames are absolute, stop exclusive."""
from dataclasses import replace

from mathutils import Vector as V

from .cinema import Setup, _smooth
from .contract import LENS_TIP
from .motion import EYES, KERNEL, MOUTH


FIRST, DOWN, TURN, STOP = 755, 802, 881, 943


def actor_keys(ctx):
    """Keep the lift curve identical to the native feeding verification."""
    first, last = ctx.first, ctx.last
    if first >= 792 and last <= 878:
        first, last = 792, 878
    ctx.scene["Feeding keys"] = [first, last]
    return replace(ctx, first=first, last=last)


def _side(ctx, frame):
    t = _smooth(FIRST-8, DOWN+4, frame)
    eye = V(ctx.bird.eye_world(frame, 0))
    rest = V((.022, -.010, .055))
    target = rest.lerp(eye, .46) + V((.0105, 0., -.003))
    side = V((.183-.223*t, -1., .086+.058*t)).normalized()
    return Setup(target+side*(.446-.039*t), target, eye, 122., 15.)


def _point(ctx, frame):
    """Follow the grip until the kernel turns inside the beak, then the eye."""
    pose = ctx.bird.pose(frame)
    age = frame-ctx.bird.pose.bite
    approach = _smooth(-14, -2, age) * (1.-_smooth(0, 1, age))
    mouth = pose.head_world(MOUTH)
    point = mouth.lerp(KERNEL, .64*approach)
    return point.lerp(pose.head_world(EYES[0]), _smooth(8, 17, age))


def _pickup(ctx, frame):
    # The eye travels farther than the vertical picture. Taper the short
    # reversal at the bottom of the dip while focusing on the actual grip.
    weights = ((-4, 1), (-2, 4), (0, 6), (2, 4), (4, 1))
    centre = sum((_point(ctx, frame+k)*w for k, w in weights), V())/16.
    focus = _point(ctx, frame)
    t = _smooth(DOWN-5, TURN+7, frame)
    side = V((-.238+.128*t, -1., .303-.074*t)).normalized()
    # Sight over the near cheek. Leave space above the grip for the eye
    # and room beside it for the group ending against the dark tray.
    target = centre + V((.011, -.0015, .0043-.004*_smooth(843, 856, frame)))
    return Setup(target+side*(.277-.024*t), target, focus, 100., 12.5)


def _turn(ctx, frame):
    # Two real landmarks share the gate. The glass remains fixed while
    # the iris turns towards it and the lens takes over the focus.
    eye = V(ctx.bird.eye_world(frame, 0))
    glass = V(LENS_TIP)
    t = _smooth(TURN-5, STOP, frame)
    edge = V((.063, -.005, .051))
    target = edge.lerp(eye.lerp(glass, .53), .32)
    target += V((.006*t, 0., .003))
    side = V((-.469-.127*t, -1., .116-.063*t)).normalized()
    focus = eye.lerp(glass, _smooth(907, 938, frame))
    return Setup(target+side*(.648-.044*t), target, focus, 126., 14.)


def optics(ctx, frame):
    scene = next(s for s in ctx.timeline["scenes"] if s["id"] == "06")
    cuts = tuple(scene["start"]+k for k in scene["cuts"])
    if ((scene["start"], cuts, scene["start"]+scene["n"], ctx.bird.pose.bite)
            != (FIRST, (DOWN, TURN), STOP, 834) or not FIRST <= ctx.frame < STOP):
        raise ValueError("Check the original feeding duration, cut pictures and grip")
    # Keep one physical camera through each shutter. The neighbouring
    # action poses continue across cuts without interpolating the lenses.
    shot = _side if ctx.frame < DOWN else _pickup if ctx.frame < TURN else _turn
    return shot(ctx, frame)


def inspect(scene):
    """Read the actual stored camera and evaluated landmark centres at the exposure."""
    camera = scene.camera
    lens = camera.matrix_world.inverted()
    ratio = camera.data.lens/camera.data.sensor_width
    aspect = scene.render.resolution_x/scene.render.resolution_y
    focus = camera.data.dof.focus_distance
    points = {"eye": scene.objects["Near | Eye"].matrix_world.translation,
              "bill": scene.objects["Culmen tip"].matrix_world.translation,
              "seed": scene.objects["Pickup · kernel"].matrix_world.translation,
              "glass": V(LENS_TIP)}
    out = {}
    for label, point in points.items():
        x, y, z = lens @ point
        if z >= -camera.data.clip_start:
            out[label] = None
            continue
        out[label] = dict(gate=[round(.5-ratio*x/z, 5), round(.5-ratio*aspect*y/z, 5)],
                          behind_focus_mm=round(1000.*(-z-focus), 4))
    return dict(keys=list(scene["Feeding keys"]), centres=out)
