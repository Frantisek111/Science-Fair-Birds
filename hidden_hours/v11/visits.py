"""The fixed perch carries the four outdoor pieces of the MapV2 montage."""
from dataclasses import replace
from math import radians
from types import SimpleNamespace

from mathutils import Vector as V

from . import cinema
from .contract import LENS_TIP, RAIL_TOP


# The two interior reverses still belong to desk_lens. Out points are exclusive.
WINDOWS = {"10a": (1553, 1618), "10c": (1668, 1737),
           "10e": (1785, 1872), "10f": (1872, 1953)}


def episode(kind, frame):
    for cut, (start, stop) in WINDOWS.items():
        if start <= frame < stop and kind == ("dusk" if cut == "10f" else "visits"):
            return cut
    raise ValueError("Use visits at 1553–1617, 1668–1736 or 1785–1871, or dusk at 1872–1952")


def configure(ctx):
    frames = {s["id"]: (s["start"], s["start"]+s["n"]) for s in ctx.timeline["scenes"]}
    if any(frames.get(cut) != span for cut, span in WINDOWS.items()):
        raise ValueError("Check all four exterior montage cuts against MapV2")
    ctx.scene["Visit cut"] = episode(ctx.kind, ctx.frame)


def after_visit(ctx):
    """Match the two earlier pad prints. The bird has already taken the kernel."""
    from . import impact, motion
    pose = motion.Performance(ctx)
    pads = SimpleNamespace(foot_world=lambda hit, side: pose(hit).feet[side].position)
    ctx.frost = impact.build(replace(ctx, bird=pads))
    ctx.product.kernel.hide_render = True
    ctx.product.kernel.hide_viewport = True


def optics(ctx, frame):
    # One low slider creeps towards the tray over the two desk reverses.
    # A cut on the same axis lets the eye discover the empty rail.
    u = cinema._smooth(1490, 1985, frame)
    camera = V((-.386+.067*u, -.785+.061*u, .155+.024*u))
    target = V((.007, 0., .043))
    if ctx.kind == "visits":
        focus = V(ctx.bird.eye_world(frame, 0))
    else:
        away = cinema._smooth(1872, 1956, frame)
        camera = camera.lerp(V((-1.968, -1.34, .32)), away)
        target = target.lerp(V((.078, .12, .143)), away)
        focus = V((.025, -.0095, .056)).lerp(V(LENS_TIP), cinema._smooth(1871, 1911, frame))
    return cinema.Setup(camera, target, focus, 96., 16.)


def _heading(frame):
    # An authored time lapse. Retain the elevation measured in the sky plate.
    return radians(40.475-.34*(frame-1553))


def sweep(ctx):
    """Let the shadows advance through the two shots inside, too."""
    scene, world = ctx.scene, ctx.scene.world
    _, _, angle, sun = cinema._winter_sources(scene)
    for frame in ctx.frames:
        scene.frame_set(frame)
        heading = _heading(frame)
        source = cinema._direction(world, heading)
        angle.default_value = world["Source azimuth rad"] - heading
        angle.keyframe_insert(data_path="default_value", frame=frame)
        sun.rotation_euler = (-source).to_track_quat('-Z', 'Y').to_euler('XYZ', sun.rotation_euler)
        sun.keyframe_insert(data_path="rotation_euler", frame=frame)
        world["Opening direction"] = tuple(source)
        world.keyframe_insert(data_path='["Opening direction"]', frame=frame)
    scene.frame_set(ctx.frame)
    return cinema._direction(world, _heading(ctx.frame))


def inspect(scene):
    """Check all stored sky keys and report the photographed marks after reopening."""
    frame, kind = scene["Picture"], scene["Study"]
    cut = episode(kind, frame)
    if scene["Visit cut"] != cut:
        raise ValueError("The study changed its montage cut")
    if kind == "dusk" and ("Near | Eye" in scene.objects
                           or not scene.objects["Pickup · kernel"].hide_render):
        raise ValueError("Check the empty perch and the spent kernel")
    bearings = {}
    if "Weather" in scene.world:
        try:
            for f in range(scene.frame_start, scene.frame_end+1):
                scene.frame_set(f)
                toward = V(cinema.sun_in(scene)["direction"])
                if (toward-cinema._direction(scene.world, _heading(f))).length > .00001:
                    raise ValueError(f"Check the daylight sweep at {f}")
                bearings[str(f)] = list(toward)
        finally:
            scene.frame_set(frame)
    camera = scene.camera
    lens = camera.matrix_world.inverted()
    ratio = camera.data.lens/camera.data.sensor_width
    aspect = scene.render.resolution_x/scene.render.resolution_y
    focus = camera.data.dof.focus_distance
    centres = {}
    points = {"rail": V(RAIL_TOP), "glass": V(LENS_TIP)}
    if kind == "visits":
        points.update(eye=scene.objects["Near | Eye"].matrix_world.translation,
                      bill=scene.objects["Culmen tip"].matrix_world.translation)
    for label, point in points.items():
        x, y, z = lens @ point
        if z >= -camera.data.clip_start:
            raise ValueError(f"Check {label} against the montage lens")
        centres[label] = dict(gate=[round(.5-ratio*x/z, 5), round(.5-ratio*aspect*y/z, 5)],
                              behind_focus_mm=round(1000.*(-z-focus), 4))
    return dict(cut=cut, keys=bearings, centres=centres)
