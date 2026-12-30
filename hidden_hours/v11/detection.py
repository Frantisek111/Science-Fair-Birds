"""One view into the glass, then the feeder photograph. The actor never sees a flash."""
from dataclasses import replace
from math import cos, isfinite, radians, sin

import bpy
from bpy_extras.anim_utils import action_get_channelbag_for_slot
from mathutils import Vector as V

from .cinema import Setup, _smooth
from .contract import CAPTURE, LENS_TIP

FIRST, CUT, STOP = 943, 999, 1094
WINDOWS = {"lens": (FIRST, CUT), "record": (CUT, STOP)}
EYE = V(LENS_TIP) - V((.001, 0., 0.))
AIM = V((-.008, 0., .035))


def exposure(ctx):
    """Build the same three-picture rig as the phone source for each held picture."""
    chapter = next(s for s in ctx.timeline["scenes"] if s["id"] == "07")
    a, b = WINDOWS[ctx.kind]
    if ((chapter["start"], chapter["cuts"], chapter["n"], ctx.event("07", "capture"))
            != (FIRST, [CUT-FIRST], STOP-FIRST, CAPTURE) or not a <= ctx.frame < b):
        raise ValueError("Check chapter 07, original cut and capture cue")
    if ctx.frame < CAPTURE:
        return ctx
    # Keep keys on both sides of the physical exposure to preserve its
    # fitted action. Do not construct the later blink on the photographed bird.
    return replace(ctx, frame=CAPTURE, first=CAPTURE-1, last=CAPTURE+1)


def _curves(scene):
    """Only subject motion, including animated shape keys and air currents."""
    visited = set()
    for obj in scene.objects:
        if (obj.type in {"CAMERA", "LIGHT", "FONT"} or obj.name == "Plane of focus"
                or obj.name.startswith("Voice | ")):
            continue
        for owner in (obj, obj.data, getattr(obj.data, "shape_keys", None)):
            anim = getattr(owner, "animation_data", None)
            if not anim or not anim.action:
                continue
            if anim.action_slot is None:
                raise ValueError(f"Unassigned action on {owner.name}")
            key = (anim.action.as_pointer(), anim.action_slot.as_pointer())
            if key in visited:
                continue
            visited.add(key)
            bag = action_get_channelbag_for_slot(anim.action, anim.action_slot)
            if bag is not None:
                yield from bag.fcurves


def hold(ctx, shot):
    """Clamp the animal, seed, willow, frost and snow, leaving the voice clock live."""
    if ctx.frame < CAPTURE:
        return
    for name in ("product", "garden", "bird", "plumage", "frost"):
        setattr(ctx, name, getattr(shot, name))
    count = 0
    for curve in _curves(ctx.scene):
        # The limit changes only evaluation time. Original keys and tangents
        # stay editable and the photographer can undo the hold in the graph.
        cap = curve.modifiers.new(type="LIMITS")
        cap.max_x = float(CAPTURE)
        cap.use_max_x = True
        count += 1
    if not count:
        raise ValueError("Missing subject motion at the photographic hold")
    ctx.scene["Photograph channels"] = count
    ctx.scene.frame_set(ctx.frame)


def optics(ctx, frame):
    if ctx.kind == "lens":
        # Approach from the open cheek. At the end the optic lies just to
        # the right of centre and there is still air between bird and lens.
        t = _smooth(FIRST-8, CUT+4, frame)
        phi = radians(44.-16.*t)
        radial = V((-cos(phi), -sin(phi), 0.))
        right = V((sin(phi), -cos(phi), 0.))
        glass = V(LENS_TIP)
        pos = glass + radial*(.314-.113*t) + V((0., 0., .041-.029*t))
        aim = glass - right*(.0181-.0084*t) + V((0., 0., .0031-.0024*t))
        focus = glass + V((.0031*(1.-_smooth(FIRST, FIRST+30, frame)), 0., 0.))
        return Setup(pos, aim, focus, 100., 18.)
    # An editorial focus correction. Keep the actual viewpoint and field
    # identical to the clean phone camera, including the final shutter.
    eye = V(ctx.bird.eye_world(min(frame, CAPTURE), 0))
    focus = eye + (eye-EYE)*(.139*(1.-_smooth(CUT+1, CUT+18, frame)))
    return Setup(EYE.copy(), AIM.copy(), focus, 13., 9.5)


def inspect(scene):
    """Report the actual reopened optic, sensor sightline and held channel values."""
    camera = scene.camera
    world = camera.matrix_world
    lens = world.inverted()
    ratio = camera.data.lens/camera.data.sensor_width
    frame = scene.frame_current
    aspect = scene.render.resolution_x/scene.render.resolution_y
    focus = camera.data.dof.focus_distance
    result = dict(frame=frame, cut=CUT, capture=CAPTURE, centres={})
    for key, name in (("iris", "Near | Eye"), ("beak", "Culmen tip"),
                      ("objective", "Convex objective")):
        pos = scene.objects[name].matrix_world.translation
        x, y, z = lens @ pos
        if z < -camera.data.clip_start:
            result["centres"][key] = dict(
                gate=[round(.5-ratio*x/z, 6), round(.5-ratio*aspect*y/z, 6)],
                behind_focus_mm=round(1000.*(-z-focus), 5))
    if scene["Study"] == "lens":
        sample = result["centres"].get("objective")
        if not sample or not all(.1 <= v <= .9 for v in sample["gate"]):
            raise ValueError("Check lens centre within the optical macro")
        graph = bpy.context.evaluated_depsgraph_get()
        first = []
        for y, z in ((0., 0.), (.004, 0.), (-.004, 0.), (0., .004), (0., -.004)):
            ray = V(LENS_TIP) + V((.00095, y, z)) - world.translation
            hit, _, _, _, obj, _ = scene.ray_cast(
                graph, world.translation, ray.normalized(), distance=ray.length+.002)
            first.append(obj.name if hit else None)
        result["to_glass"] = first
        if first[0] != "Convex objective":
            raise ValueError(f"The centre of the optic is blocked by {first[0]}")
        return result
    delta = (world.translation-EYE).length
    vector = world.to_quaternion() @ V((0., 0., -1.))
    if (delta > .000001 or vector.dot((AIM-EYE).normalized()) < .999999
            or camera.data.lens != 13. or camera.data.dof.aperture_fstop != 9.5):
        raise ValueError("Check the physical feeder viewpoint")
    if frame >= CAPTURE:
        if abs(result["centres"]["iris"]["behind_focus_mm"]) > .002:
            raise ValueError("The photographed eye moved out of the captured plane")
        count, largest = 0, 0.
        for curve in _curves(scene):
            cap = curve.modifiers[-1] if curve.modifiers else None
            if (cap is None or cap.type != "LIMITS" or not cap.use_max_x or cap.mute
                    or cap.max_x != CAPTURE):
                raise ValueError("Check the photograph hold on all moving subjects")
            change = abs(curve.evaluate(CAPTURE)-curve.evaluate(STOP-1))
            if not isfinite(change):
                raise ValueError("Invalid channel on the captured exposure")
            largest = max(largest, change)
            count += 1
        if count != scene["Photograph channels"] or largest > 1.e-7:
            raise ValueError("The subject changed between the photograph and the phone")
        result["hold"] = dict(channels=count, last=STOP-1, largest_change=largest)
    return result
