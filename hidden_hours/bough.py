"""Place the skinned Eurasian robin between a yielding twig and the feeder."""
from dataclasses import replace
from math import pi

import bpy
from mathutils import Euler, Matrix, Vector

import flight
import kinematics
import robin_feet


def _performance(ctx, i):
    p = kinematics.pose(ctx, i)
    if ctx.id == "04" and i <= ctx.event("launch"):
        from winter import launch_dip
        x, y, z = p.root
        p = replace(p, root=(x, y, z+launch_dip(ctx, i)))
    return p


def _cache(actor, ctx):
    """Sample the original action before keying the parent that carries it."""
    scene = bpy.context.scene
    result = []
    for i in range(ctx.n):
        scene.frame_set(i+1)
        a, b = [s.matrix_world.translation.copy() for s in actor.sockets]
        center = a.lerp(b, .5)
        result.append(actor.align.matrix_world.inverted() @ center)
    scene.frame_set(1)
    return result


def _carry(actor, p, rest, frame):
    """The feet follow the rail while the FBX body banks around its hips."""
    actor.root.location = p.root
    actor.root.rotation_euler.z = p.yaw
    flight._key(actor.root, frame, "location", "rotation_euler")
    # The source pose already rotates the breast and tail on launch.
    # Apply only the bank and a heading change above the planted feet.
    rotate = Euler((p.bank, 0., p.twist)).to_matrix() @ Matrix.Rotation(pi/2, 3, 'Z')
    actor.align.rotation_euler = rotate.to_euler("XYZ", actor.align.rotation_euler)
    x, y, height = p.body
    tuck = sum(foot.z for foot in p.feet)/.496
    hip = Vector((.64*x - .025 - .086*tuck, y, height - .256 + .053*tuck))
    # Preserve the measured relative motion between both sockets. Only
    # the common midpoint is stabilised. Motion is in scene units here.
    actor.align.location = hip - rotate @ (rest*actor.align.scale.x)
    flight._key(actor.align, frame, "location", "rotation_euler")


def _frame_feet(actor, feet, p, frame):
    for side, controls in enumerate(feet):
        flight._foot(controls, p.feet[side], p.press*(1 - .12*side), frame)
    # Both ankle orientation and skinning must be current before fitting
    # the exposed segment. The saved shot retains keys, never this solver.
    bpy.context.view_layer.update()
    for foot, socket in zip(actor.feet, actor.sockets):
        robin_feet.connect(foot, socket.matrix_world.translation.copy(), frame)


def animate(ctx, actor, prop):
    if actor is None:
        flight.animate(ctx, None, prop)
        return
    scene = bpy.context.scene
    seed, oats = prop
    grains = [(o, o.location.copy(), o.rotation_euler.z)
              for o in sorted(oats, key=lambda o: o.location.length)[:10]]
    feet = tuple(flight._foot_controls(foot) for foot in actor.feet)
    sockets = _cache(actor, ctx)
    for i, center in enumerate(sockets):
        frame = i+1
        scene.frame_set(frame)
        p = _performance(ctx, i)
        _carry(actor, p, center, frame)
        _frame_feet(actor, feet, p, frame)
        bounce = 0.
        if ctx.id == "05":
            age = i-ctx.contact
            flight._grain_kick(grains, age, frame)
            bounce = flight._hop(age/7)
        seed.location = Vector(kinematics.SEED) + Vector((0., 0., .018*bounce))
        seed.rotation_euler = (pi/2, .125*bounce, 0.)
        flight._key(seed, frame, "location", "rotation_euler")
    scene.frame_set(1)
