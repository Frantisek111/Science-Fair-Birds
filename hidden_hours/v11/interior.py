"""V11 measured interior. Hand motion, camera, light and file I/O belong to the stage."""
from types import SimpleNamespace

import bpy
from mathutils import Vector

from . import desk, devices, displays, interaction


def _limits(obj, graph, local=None):
    """Bounds of the evaluated stock in world coordinates or a moving mount."""
    shape = obj.evaluated_get(graph)
    matrix = shape.matrix_world
    if local is not None:
        matrix = local.evaluated_get(graph).matrix_world.inverted() @ matrix
    axes = tuple(zip(*(matrix @ v.co for v in shape.data.vertices)))
    return tuple(map(min, axes)), tuple(map(max, axes))


def measure(ctx, room):
    """Check the selected integer picture without driving or changing any controls."""
    frame = ctx.scene.frame_current
    if frame not in ctx.frames or ctx.scene.frame_subframe:
        raise ValueError("Select an authored whole picture for the desk check")
    pose = interaction.sample(ctx, frame)
    graph = bpy.context.evaluated_depsgraph_get()
    errors = []

    def check(label, actual, target):
        error = abs(actual-target)
        if not error <= .000003:
            raise ValueError(f"{label} at {frame} measures {actual:g}, expected {target:g}")
        errors.append(error)

    def centre(obj, target):
        origin = obj.evaluated_get(graph).matrix_world.translation
        check(obj.name+" position", (origin-Vector(target)).length, 0)

    def seat(obj, point, normal):
        """Check the precise fingertip seat, including any evaluated edge bevel."""
        shape = obj.evaluated_get(graph)
        inverse = shape.matrix_world.inverted()
        start = inverse @ (Vector(point)+Vector(normal)*.002)
        direction = inverse.to_3x3() @ -Vector(normal)
        hit, local, _, _ = shape.ray_cast(start, direction, distance=.003)
        if not hit:
            raise ValueError(f"Missed the contact surface on {obj.name} at {frame}")
        check(obj.name+" seat", (shape.matrix_world @ local - Vector(point)).length, 0)

    if len(room.keys) != 78 or room.keys.keys() != interaction.KEYS.keys():
        raise ValueError("Check the full V11 keyboard")
    centre(room.case, pose.phone.location)
    centre(room.hinge, interaction.HINGE.location)
    for anchor, skin, target, panel in (
            (room.phone, room.glass, pose.glass, room.displays[0]),
            (room.screen, room.cover, interaction.SCREEN, room.displays[1])):
        centre(anchor, target.location)
        basis = anchor.evaluated_get(graph).matrix_world.to_3x3()
        for axis in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
            delta = basis @ Vector(axis) - Vector(target.vector(axis))
            check(anchor.name+" axes", delta.length, 0)
        low, high = _limits(skin, graph, anchor)
        check(anchor.name+" glass face", high[2], 0)
        check(anchor.name+" glass back", low[2], -devices.GLASS)
        if not panel.objects or any(obj.parent != anchor or not -.00078 <= obj.location.z <= -.00052
                                    for obj in panel.objects.values()):
            raise ValueError(f"Check artwork mount and depth at {anchor.name}")

    left, right = _limits(room.band, graph, room.case)
    check("Left side", left[0], -interaction.HALF_W)
    check("Right side", right[0], interaction.HALF_W)
    check("Case length", right[1]-left[1], interaction.PHONE_SIZE[1])
    back, _ = _limits(room.back, graph, room.case)
    check("Middle pad", back[2], -interaction.HALF_D)
    for obj, local, normal in (
            (room.band, interaction.THUMB_LOCAL, (1, 0, 0)),
            (room.band, interaction.INDEX_LOCAL, (-1, 0, 0)),
            (room.back, interaction.SUPPORT_LOCAL, (0, 0, -1))):
        seat(obj, pose.phone.point(local), pose.phone.vector(normal))
    seat(room.glass, pose.tap, pose.glass.normal)
    check("Worktop", _limits(room.table, graph)[1][2], interaction.DESK_Z)
    check("Palm rest", _limits(room.deck, graph)[1][2], interaction.DECK_TOP)
    bed = _limits(room.bed, graph)[1][2]
    check("Key well", bed, interaction.BED_TOP)
    check("Trackpad", _limits(room.trackpad, graph)[1][2], interaction.TRACKPAD[2])
    clearance = []
    for label, obj in room.keys.items():
        key = interaction.KEYS[label]
        top = pose.key_top(label)
        centre(obj, top)
        lower, upper = _limits(obj, graph)
        check(label+" width", upper[0]-lower[0], key.width)
        check(label+" height", upper[1]-lower[1], key.height)
        check(label+" contact", upper[2], top[2])
        check(label+" skirt", lower[2], top[2]-interaction.CAP_DEPTH)
        clearance.append(lower[2]-bed)
        if label in devices.STROKES:
            seat(obj, top, interaction.UP)
            stem = _limits(room.switches[label], graph)[1][2]
            check(label+" switch", stem, top[2]-devices.CAP_ROOF)
            for bar, _ in room.scissors[label][1]:
                base, tip = _limits(bar, graph)
                check(label+" lower link", base[2], bed)
                check(label+" upper link", tip[2], stem)
    if min(clearance) < .001149:
        raise ValueError(f"A key collides with the bed at {frame}")
    return dict(picture=frame, maximum_error_m=max(errors), skirt_clearance_m=min(clearance),
                phone_glass_m=tuple(room.phone.matrix_world.translation), press=pose.press)


def build(ctx):
    """Build both devices for both views, with exactly one set of display states."""
    if ctx.kind not in ("phone", "desk") or ctx.capture is None:
        raise ValueError("Build a phone or desk study with the verified V11 capture")
    a = devices.Parts(ctx.scene, desk.materials(ctx))
    room = SimpleNamespace(root=a.root, **vars(devices.handset(a)), **vars(devices.laptop(a)),
                           **vars(desk.furnish(a)))
    devices.key_motion(ctx, room)
    room.displays = displays.build(ctx, room.phone, room.screen)
    for name, value in measure(ctx, room).items():
        room.root[name] = value
    return room
