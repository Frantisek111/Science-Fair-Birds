"""Place the skinned Eurasian robin between a yielding twig and the feeder."""
from dataclasses import replace
from math import pi

import bpy
from mathutils import Euler, Matrix, Vector

import flight
import kinematics
import nibble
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


def _carry(actor, p, rest, frame, feeding=None, offset=0):
    """The feet follow the rail while the FBX body banks around its hips."""
    actor.root.location = p.root
    actor.root.rotation_euler.z = p.yaw
    flight._key(actor.root, frame, "location", "rotation_euler")
    # The source pose already rotates the breast and tail on launch.
    # Apply only the bank and a heading change above the planted feet.
    rotate = Euler((p.bank, 0., p.twist)).to_matrix() @ Matrix.Rotation(pi/2, 3, 'Z')
    x, y, height = p.body
    tuck = sum(foot.z for foot in p.feet)/.496
    hip = Vector((.64*x - .025 - .086*tuck, y, height - .256 + .053*tuck))
    if feeding is not None and feeding.kernel is not None:
        # Replace the procedural bird's breast solve with one measured
        # between the supplied mandibles and the hock midpoint.
        neutral = Vector((-.025, 0., .384))
        hip, rotate = nibble.pose(feeding, offset, neutral)
    # Preserve the measured relative motion between both sockets. Only
    # the common midpoint is stabilised. Motion is in scene units here.
    actor.align.rotation_euler = rotate.to_euler("XYZ", actor.align.rotation_euler)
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


def _hold_capture(ctx, actor):
    """Keep A1 at source 48 after the digital capture. No armature edits."""
    hit = ctx.event("capture")+1
    last = max((s for t in actor.rig.animation_data.nla_tracks for s in t.strips),
               key=lambda s: s.frame_end)
    if not last.frame_start < hit < last.frame_end:
        raise ValueError("The feeder capture must occur during the last look")
    clock = next(c for c in last.fcurves if c.data_path == "strip_time")
    source = clock.evaluate(hit)
    if abs(source-48.) > .05:
        raise ValueError("The supplied robin should be looking at the lens")
    for key in clock.keyframe_points:
        if key.co.x >= hit:
            key.co.y = source
    clock.update()
    actor.rig.update_tag()


def animate(ctx, actor, prop):
    if actor is None:
        flight.animate(ctx, None, prop)
        return
    scene = bpy.context.scene
    seed, oats = prop
    if ctx.id == "07":
        _hold_capture(ctx, actor)
    grains = [(o, o.location.copy(), o.rotation_euler.z)
              for o in sorted(oats, key=lambda o: o.location.length)[:10]]
    feet = tuple(flight._foot_controls(foot) for foot in actor.feet)
    feeding = nibble.prepare(actor, ctx, seed) if ctx.id in ("06", "07") else None
    sockets = _cache(actor, ctx)
    for i, center in enumerate(sockets):
        frame = i+1
        scene.frame_set(frame)
        p = _performance(ctx, min(i, ctx.event("capture")) if ctx.id == "07" else i)
        _carry(actor, p, center, frame, feeding, i-ctx.events.get("bite", 0))
        _frame_feet(actor, feet, p, frame)
        if feeding is not None:
            flight._grain_kick(grains, 20, frame)
            nibble.seed_motion(feeding, actor, ctx, i)
            continue
        bounce = 0.
        if ctx.id == "05":
            age = i-ctx.contact
            flight._grain_kick(grains, age, frame)
            bounce = flight._hop(age/7)
        seed.location = Vector(kinematics.SEED) + Vector((0., 0., .018*bounce))
        seed.rotation_euler = (pi/2, .125*bounce, 0.)
        flight._key(seed, frame, "location", "rotation_euler")
    scene.frame_set(1)
