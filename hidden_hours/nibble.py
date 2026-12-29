"""Fit the owner's two mandibles to one sunflower seed, in scene units."""
from math import atan2, hypot, pi, sqrt
from types import SimpleNamespace

import bpy
from mathutils import Matrix, Vector as V

import flight
import kinematics as move
import world as w


_SEED = V(move.SEED)
_Z = Matrix.Rotation(pi/2, 3, 'Z')


def _gape(actor, ctx):
    """Keep the original pose and add one local hinge after its animation."""
    from robin_cast import _landmark

    w.group("Feeding | Mandibles")
    lower = _landmark(actor.rig, "Robin lower tip", "Head.Lowerpeck",
                      offset_mm=(0., 20.33, -.50))
    control = w.obj("Mandible | opening")
    control.rotation_mode = 'XYZ'
    hinge = actor.rig.pose.bones["Head.Lowerpeck"].constraints.new("COPY_ROTATION")
    hinge.name = "Offset from the original jaw pose"
    hinge.target = control
    # This control has no parent. Blender's local target conversion removes
    # the object's own rotation. Read its keyed world angle into bone space.
    hinge.target_space = 'WORLD'
    hinge.owner_space = 'LOCAL'
    hinge.mix_mode = 'AFTER'
    for i in range(ctx.n):
        d = i - ctx.event("bite")
        # A stroke before the pickup, a second during the crack, then close.
        hold = move.step(d, -8, -3) - move.step(d, move.CRACK, move.CRACK+9)
        wide = move.pulse(d, -7, -3, 0)
        press = move.pulse(d, move.CRACK-6, move.CRACK, move.CRACK+4)
        # A 20.33 mm jaw should hold the seed across its 6 mm diameter.
        control.rotation_euler.x = .296*hold + .075*wide - .107*press
        flight._key(control, i+1, "rotation_euler")
    return lower


def _grasp(actor, lower):
    # Position the narrow dimension between the two bill tips.
    return actor.bill.matrix_world.translation.lerp(lower.matrix_world.translation, .5)


def prepare(actor, ctx, seed):
    """Solve the one contact pose from the actual FBX. Keep the toes planted."""
    shells, kernel = flight._split(seed, ctx.id == "06")
    state = SimpleNamespace(shells=shells, kernel=kernel, release=None)
    if kernel is None:
        return state
    scene = bpy.context.scene
    state.lower = _gape(actor, ctx)
    scene.frame_set(ctx.event("bite")+1)
    span = (actor.bill.matrix_world.translation-state.lower.matrix_world.translation).length
    if not .075 < span < .113:
        raise ValueError(f"Check the lower bill hinge before fitting the grip ({span:.5f})")
    center = sum((x.matrix_world.translation for x in actor.sockets), V())*.5
    delta = _grasp(actor, state.lower) - center
    # The A2 action looks down over one shoulder. Pivot the torso as a unit,
    # then bend forward to reach the resting seed without shifting either pad.
    height = .321
    fall = height-_SEED.z
    horizontal = sqrt(max(0., delta.length_squared-fall**2))
    state.hip = V((_SEED.x-horizontal, _SEED.y, height))
    state.yaw = -atan2(delta.y, delta.x)
    state.pitch = atan2(delta.z, hypot(delta.x, delta.y)) + atan2(fall, horizontal)
    if not (-.48 < state.hip.x < .25 and abs(state.yaw) < 1.3 and 0 < state.pitch < 1.35):
        raise ValueError(f"Check the original A2 action and grip at {tuple(delta)}")
    scene["HH lower bill"] = state.lower.name
    scene["HH husk"] = shells[0].name
    scene["HH far husk"] = shells[1].name
    scene["HH kernel"] = kernel.name
    print("Bite fit", tuple(round(v, 4) for v in state.hip),
          round(state.pitch, 4), round(state.yaw, 4))
    scene.frame_set(1)
    return state


def pose(state, d, hip):
    """Approach quickly, hesitate for a picture and spring back under load."""
    bend = move.step(d, -12, 0) - move.step(d, 1, 13)
    turn = move.step(d, -19, 0) - move.step(d, 1, 17)
    toss = move.pulse(d, 25, 30, 35) - move.pulse(d, 33, 37, 41)
    lift = move.pulse(d, move.CRACK, move.CRACK+8, move.CRACK+18)
    angle = state.pitch*bend - .108*lift + .047*toss
    yaw = state.yaw*turn + .11*toss
    rotation = Matrix.Rotation(angle, 3, 'Y') @ Matrix.Rotation(yaw, 3, 'Z') @ _Z
    return hip.lerp(state.hip, bend), rotation


def seed_motion(state, actor, ctx, i):
    """A closed twin husk follows the real bill, then two pieces fall free."""
    frame = i+1
    d = i-ctx.event("bite") if ctx.id == "06" else move.CRACK+20
    age = d-move.CRACK
    location = _SEED
    if state.kernel is not None and d >= 0:
        location = _grasp(actor, state.lower)
        if not d:
            gap = (location-_SEED).length
            if gap > .0002:
                raise ValueError(f"Missed the seed by {gap:.6f} units")
        if not age:
            state.release = location.copy()
    spin = .094*move.pulse(d, 4, 27, 38)
    for side, hull in zip((-1, 1), state.shells):
        if age <= 0:
            hull.location = location
            hull.rotation_euler = (pi/2, 0., spin)
        else:
            # At 15 units per metre, a one-unit fall takes about 3 pictures.
            # The close-up holds it twice as long, with a much smaller bounce.
            dest = V((1.13+.17*side, -.04+.14*side, _SEED.z))
            t = age/(7+side)
            u = min(1., t)
            start = state.release if state.release is not None else dest
            point = start.lerp(dest, u)
            point.z += (start.z-dest.z+.08)*u*(1-u) + .034*flight._hop(2*(t-1))
            hull.location = point
            # The split is along local X. Turn about the long axis so the
            # two concave shells lie open with their cut faces uppermost.
            hull.rotation_euler = (pi/2, side*pi/2*u, side*.48*u)
        flight._key(hull, frame, "location", "rotation_euler")
    if state.kernel is not None:
        swallow = move.step(age, 0, 10)
        base = actor.bill.parent.matrix_world.translation
        state.kernel.location = location.lerp(base, .94*swallow)
        state.kernel.rotation_euler = (pi/2, 0., spin+pi/2*swallow)
        state.kernel.scale = V((.54, .54, .72)) * (1.-.9999*move.step(age, 5, 11))
        flight._key(state.kernel, frame, "location", "rotation_euler", "scale")
