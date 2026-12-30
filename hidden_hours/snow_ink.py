"""Ease the V8 landing page out of bright snow on a private copy of camera 05.

The original opacity handles the entrance. At its faintest point (picture 668)
use the ivory exposure already seen at the wing cut. Let the extra light fall
away as the moving background darkens, reaching normal strength by first grip.
On Windows compare V8 and V9 stroke luma and nearby contrast at 668–673.
Watch for a flash, clipped white or a halo. Check 609, 667 and 682 as controls.
"""


_START = 609
_ONSET = 668
_GRIP = 682
_STOPS = .65


def _strength(face):
    """Follow the existing fade to its emission. Never change a shared material."""
    if face.data.users != 1 or len(face.material_slots) != 1:
        raise ValueError("Expected one independent landing text curve")
    material = face.active_material
    if not material or material.users != 1 or material.library or not material.node_tree:
        raise ValueError("Expected a private local landing material")
    tree = material.node_tree
    output, = (n for n in tree.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
    mix = output.inputs["Surface"].links[0].from_node
    if (mix.type != "MIX_SHADER" or mix.mute or mix.inputs[0].is_linked
            or mix.inputs[1].links[0].from_node.type != "BSDF_TRANSPARENT"):
        raise ValueError("Expected the existing transparent fade")
    ink = mix.inputs[2].links[0].from_node
    if ink.type != "EMISSION" or ink.mute or ink.label != "Warm ivory":
        raise ValueError("Expected the original ivory emission")
    strength = ink.inputs["Strength"]
    if strength.is_linked or ink.inputs["Color"].is_linked or strength.default_value != 1.0:
        raise ValueError("Expected the original single-exposure landing page")

    # Blender 5.1 stores the opacity keys on the material node tree's action
    # slot. Add one independent curve there without touching any existing key.
    anim = tree.animation_data
    action = anim and anim.action
    if (not action or not anim.action_slot or action.users != 1 or action.library
            or anim.drivers or anim.nla_tracks or len(action.layers) != 1
            or len(action.layers[0].strips) != 1):
        raise ValueError("Expected an independent keyed landing fade")
    bag = action.layers[0].strips[0].channelbag(anim.action_slot)
    fade = mix.inputs[0].path_from_id("default_value")
    if not bag or len(bag.fcurves) != 1 or bag.fcurves[0].data_path != fade:
        raise ValueError("Expected only the V8 opacity curve before tuning")
    return bag.fcurves, strength.path_from_id("default_value")


def apply(scene):
    """Key only the page beginning at 668. Leave the caller's scene at frame 1."""
    if (scene.get("HH shot") != "05" or scene.get("HH global first") != _START
            or not scene.get("HH private words") or scene.frame_current != 1
            or scene.frame_subframe or (scene.render.fps, scene.render.fps_base) != (24, 1)):
        raise ValueError("Open the private MapV2 landing shot at frame 1")
    first = _ONSET - _START + 1
    pages = [obj for obj in scene.objects if obj.type == "FONT" and "voice_lines" in obj
             and obj.get("first_frame") == first]
    if len(pages) != 1:
        raise ValueError("Expected one landing page beginning at picture 668")
    last = pages[0].get("last_frame")
    if type(last) is not int or last <= first + 5 or last > scene.frame_end:
        raise ValueError("The landing page does not cover the snow passage")
    settle = min(last, _GRIP - _START + 1)
    channels, path = _strength(pages[0])

    # The first key is hidden. Strength stays at unity outside the interval.
    # A sine ease has zero slope at both visible endpoints.
    keys = ((first-1, 1.), (first, 2 ** _STOPS), (settle, 1.))
    curve = channels.new(path)
    try:
        curve.extrapolation = 'CONSTANT'
        curve.keyframe_points.add(len(keys))
        for point, position in zip(curve.keyframe_points, keys, strict=True):
            point.co = position
            point.interpolation = 'SINE'
            point.easing = 'EASE_IN_OUT'
        curve.update()
        samples = [curve.evaluate(i / 2) for i in range(2*first, 2*settle+1)]
        if not (all(abs(curve.evaluate(f) - value) < 1e-5 for f, value in keys)
                and all(a >= b for a, b in zip(samples, samples[1:]))):
            raise ValueError("Check the landing exposure keys")
        return {"first_global": _ONSET, "last_global": _START + last - 1,
                "settled_global": _START + settle - 1, "gain_stops": _STOPS,
                "peak_strength": round(samples[0], 6),
                "strength_keys_blender": [[f, round(curve.evaluate(f), 6)] for f, _ in keys]}
    except Exception:
        channels.remove(curve)
        raise
