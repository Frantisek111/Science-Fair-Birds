"""Lens and lighting presets. Units in metres apart from the focal length in mm."""
from math import cos, exp, radians, sin
from typing import NamedTuple

import bpy
from mathutils import Vector as V

from .contract import CONTACT, LENS_TIP, OUTDOOR, TAKEOFF


class Setup(NamedTuple):
    position: V
    target: V
    focus: V
    mm: float
    stop: float


def fixed(position, target, focus, mm, stop):
    return Setup(V(position), V(target), V(focus), mm, stop)


def _smooth(a, b, x):
    u = min(1., max(0., (x-a)/(b-a)))
    return u*u*(3.-2.*u)


def _eye(ctx, frame):
    return V(ctx.bird.eye_world(frame, 0))


def _position(ctx, frame):
    return V(ctx.bird.pose(frame).position)


def _trace(ctx, frame):
    # Smooth bird shoulder travel independently of feather tip velocity.
    first, last = 465, 754
    return sum((_position(ctx, min(last, max(first, frame+k)))*w
                for k, w in ((-4, 1), (-2, 4), (0, 6), (2, 4), (4, 1))), V()) / 16


def exterior(ctx, frame):
    kind = ctx.kind
    if kind == "garden":
        t = _smooth(-32, 235, frame) - .5
        target = V((.06, .23-.14*t, .065+.09*t))
        return fixed((-2.44+.88*t, -1.03+.49*t, .27-.18*t),
                     target, (.08, 0, .13), 32, 5.6)
    if kind == "product":
        u = _smooth(193, 296, frame)
        phi = radians(16+21*u)
        aim = V((.105, -.018, .135))
        delta = V((-cos(phi), -sin(phi), .106-.047*u))
        pos = aim + delta*(1.809-.09*u)
        return Setup(pos, aim, V(LENS_TIP), 64, 13)
    if kind == "portrait":
        u = _smooth(338, 472, frame)
        face = _eye(ctx, frame)
        rest = V(TAKEOFF) + V((.021, -.009, .050))
        # A controlled drift across the bird's profile. Focus can move
        # independently with the eye while the head turns in the frame.
        aim = rest + V((-.010, 0., -.003)) + .29*(face-rest)
        direction = V((.305-.18*u, -1., .068)).normalized()
        return Setup(aim + direction*(.427-.055*u), aim, face, 148, 13)
    if kind == "flight":
        center = _trace(ctx, frame)
        u = _smooth(478, 619, frame)
        brake = _smooth(558, 628, frame)
        offset = V((.36-.61*brake, -1., .14-.07*u)).normalized()
        aim = center + V((.015-.027*u, 0., .008+.005*u))
        # Include the fan in the vertical gate, with lead room at release.
        return Setup(aim + offset*(1.73-.14*u), aim, _eye(ctx, frame), 94, 8)
    if kind == "feet":
        pad = V(ctx.bird.foot_world(frame, 0))
        v = _smooth(610, 700, frame)
        lock = _smooth(659, CONTACT-2, frame)
        travel = V((pad.x, 0., pad.z))
        centre = travel.lerp(V((0., 0., .002)), lock)
        centre += V((.002, -.003, .001))
        hit = max(0, frame-CONTACT)
        if hit:
            centre.z += .00022*exp(-.56*hit)*sin(2.46*hit)
        direction = V((-.75+.16*v, -1., .24-.14*v)).normalized()
        focal_plane = pad.lerp(V((-.0006, -.0099, 0.)), .76*lock)
        return Setup(centre + direction*(.227-.069*v), centre, focal_plane, 100, 19)
    if kind == "capture":
        camera = V(LENS_TIP) - V((.001, 0, 0))
        # Wide real viewpoint, no additional flash or artificial overlay.
        return Setup(camera, V((-.008, 0., .035)), _eye(ctx, frame), 13, 9.5)
    raise ValueError(f"No exterior camera for {kind}")


def interior(ctx, frame):
    if ctx.kind == "phone":
        t = _smooth(1100, 1235, frame)
        return fixed((-.13+.05*t, -.883+.044*t, .785-.045*t),
                     (-.186, -.104, .185), (-.1996, -.107, .188), 75, 12)
    return fixed((.120, -.962, .602), (.054, .093, .103),
                 (.035, .147, .1135), 60, 14)


def _key(obj, frame, props):
    for prop in props:
        obj.keyframe_insert(data_path=prop, frame=frame)


def camera(ctx, override=None, sharp=False):
    data = bpy.data.cameras.new("36 mm horizontal film gate")
    data.sensor_fit = "HORIZONTAL"
    data.sensor_width = 36.
    data.clip_start, data.clip_end = .00045, 180.
    data.dof.use_dof = not sharp
    data.dof.aperture_blades = 9
    data.dof.aperture_ratio = 1.
    cam = bpy.data.objects.new("Camera | " + ctx.kind.title(), data)
    ctx.scene.collection.objects.link(cam)
    cam.rotation_mode = 'QUATERNION'
    ctx.scene.camera = cam
    marker = bpy.data.objects.new("Plane of focus", None)
    marker.empty_display_size = .002
    marker.empty_display_type = 'SPHERE'
    ctx.scene.collection.objects.link(marker)
    shot = exterior if ctx.kind in OUTDOOR else interior
    for frame in ctx.frames:
        position, target, focus, focal, stop = override or shot(ctx, frame)
        axis = (target-position).normalized()
        distance = (focus-position).dot(axis)
        if min(distance, focal, stop) <= data.clip_start:
            raise ValueError(f"Incorrect optics in {ctx.kind} at picture {frame}")
        direction = axis.to_track_quat('-Z', 'Y')
        if direction.dot(cam.rotation_quaternion) < 0:
            direction.negate()
        cam.location, cam.rotation_quaternion = position, direction
        marker.location = focus
        data.lens = focal
        data.dof.focus_distance = distance
        data.dof.aperture_fstop = stop
        _key(cam, frame, ("location", "rotation_quaternion"))
        _key(data, frame, ("lens", "dof.focus_distance", "dof.aperture_fstop"))
        _key(marker, frame, ("location",))
    return cam


def _area(ctx, name, centre, vector, size, watts, tint):
    light = bpy.data.lights.new(name, 'AREA')
    light.energy, light.color = watts, tint
    light.shape = 'RECTANGLE'
    light.size, light.size_y = size
    obj = bpy.data.objects.new(name, light)
    ctx.scene.collection.objects.link(obj)
    obj.location = V(centre) + V(vector)
    obj.rotation_euler = (-V(vector)).to_track_quat('-Z', 'Y').to_euler()
    return obj


def _surround(ctx, strength):
    sky = bpy.data.worlds.new("Inspection surround")
    sky.use_nodes = True
    sky.node_tree.nodes["Background"].inputs['Color'].default_value = (.78, .82, .88, 1)
    sky.node_tree.nodes["Background"].inputs['Strength'].default_value = strength
    ctx.scene.world = sky


def light(ctx, look):
    """The winter key must agree with the bright area of the actual HDRI."""
    if ctx.kind in OUTDOOR:
        if ctx.kind == "portrait":
            centre = V(TAKEOFF) + V((0., 0., .041))
        elif ctx.kind == "flight" and ctx.bird is not None:
            centre = _position(ctx, ctx.frame)
        else:
            centre = V((0., 0., .09))
    else:
        centre = V((0., .05, .09))
    if look in {"neutral", "rake"}:
        _surround(ctx, .21)
        delta = (-.51, -.81, .89) if look == "neutral" else (.96, .18, .24)
        _area(ctx, "Texture check", centre, delta, (.82, .44), 33., (1., .98, .96))
        _area(ctx, "Return card", centre, (-.44, .7, .3), (.60, .75), 6., (.94, .97, 1.))
        return
    if ctx.kind not in OUTDOOR:
        _surround(ctx, .043)
        _area(ctx, "Winter window", centre, (-1.05, .33, .9),
              (1.23, 1.85), 68., (.89, .946, 1.))
        _area(ctx, "Lamp through linen", centre, (.63, .28, .34),
              (.36, .34), 5., (1., .733, .492))
        _area(ctx, "Opposite wall", centre, (.18, -1.15, .55),
              (1.55, .79), 5.5, (1., .913, .831))
        return
    if ctx.garden is None or ctx.scene.world is None:
        raise ValueError("Use the winter HDRI or select neutral/rake for an isolated study")
    if look == "sky":
        return
    source = V(ctx.garden.sun).normalized()
    if source.z <= 0:
        raise ValueError("Check sky orientation against the ground plane")
    key = bpy.data.lights.new("Soft break in the cloud", 'SUN')
    key.angle, key.energy, key.color = radians(4.6), 1.35, (1., .922, .806)
    sun = bpy.data.objects.new(key.name, key)
    ctx.scene.collection.objects.link(sun)
    sun.rotation_euler = (-source).to_track_quat('-Z', 'Y').to_euler()
    # Broad negative-Y bounce preserves the second reflection in the glass.
    _area(ctx, "Skylight off snow", (-.53, 0., .07), (-.34, -1.03, .32),
          (2.43, .64), 5.8, (.848, .932, 1.))
