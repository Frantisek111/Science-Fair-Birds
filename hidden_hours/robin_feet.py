"""Editable rail grip for the supplied robin. Only the shins follow its rig."""
from math import atan2, cos, hypot, isfinite, pi, sin

import bpy
from mathutils import Vector

import tit_macro as macro
import world as w
from plumage import _attributes, _fibres, _shell, _smooth


_SKIN = "Robin | russet scutes"
_HORN = "Robin | worn horn"
_PAD = "Robin | plantar skin"
_FOLD, _SHIELD, _SOLE, _ROOT, _TIP = (
    Vector(w.rgb(code)) for code in ("34221f", "946b50", "875845", "271b19", "876346"))

# Scene units, outside the imported rig's metre-to-stage transform. The
# ankle pivot is on the rail. The shin pivots *inside* the plantar cushion.
_PIVOT = (-.003, 0., .020)
_SPAN = .365  # bough._carry sets the resting socket midpoint at Z .384.
_CUFF_RADIUS = .045  # 3 mm covers the measured 2.65 mm rim at Leg.*.005.
_SWELL = .04


def _finish(name, roughness, relief):
    """Keep pores and highlights registered to the moving plates."""
    mat = _fibres(name, roughness, relief)
    tree = mat.node_tree
    nodes = {n.bl_idname: n for n in tree.nodes}
    finish = tree.nodes.new("ShaderNodeMapRange")
    finish.location = (-300, -450)
    finish.inputs["From Min"].default_value = .25
    finish.inputs["From Max"].default_value = .75
    finish.inputs["To Min"].default_value = roughness + .07
    finish.inputs["To Max"].default_value = roughness - .07
    tree.links.new(nodes["ShaderNodeTexNoise"].outputs["Fac"], finish.inputs["Value"])
    tree.links.new(finish.outputs["Result"], nodes["ShaderNodeBsdfPrincipled"].inputs["Roughness"])


def _skin(shading, up):
    # The source shield pattern already follows the raised distal lip.
    # Read its value only, with a warmer, softer pad on the underside.
    scute = _FOLD.lerp(_SHIELD, .10 + .83*_smooth(.085, .345, shading.y))
    return scute.lerp(_SOLE, .68*_smooth(-.2, -.93, up))


def _profile(side, digit):
    # Keep the V2 arc, reach, lift and spread. The aperture between the
    # bamboo and the feeder apron is just .021 scene units.
    if digit == 2:  # hallux
        return -1, 1.21, .149, .035, -.022*side, 8
    if digit == 0:
        return 1, 1.05, .106, .044, -.005*side, 9
    if digit == side:
        return 1, .965, .096, .039, .077*digit, 8
    return 1, .886, .089, .033, .066*digit, 7


def _toe(profile):
    """Broaden the joints and narrow the sheath without moving the sole."""
    sign = profile[0]
    for grip, reach, grain, shade in macro._toe(*profile):
        # Unpack the normalized ring from the source toe's grain coordinates.
        u, y, up = grain[0]/44, grain[1]/4.5, grain[2]/4.5
        knuckle = sin(3*pi*u)**4
        sheath = _smooth(.85, 1., u)
        # Width only. Every XZ tangent plane and every intermediate Reach
        # clearance remains the same as on the measured V2 rail wrap.
        lateral = grip[1] + sign*y*(.0017*knuckle - .0029*sheath)
        color = _skin(shade, up).lerp(_ROOT, .41*sheath)
        yield ((grip[0], lateral, grip[2]), (reach[0], lateral, reach[2]),
               grain, color)


def _claw(profile):
    for grip, reach, grain, _ in macro._talon(*profile[:-1]):
        t, y, up = grain[0]/3, grain[1]/6, grain[2]/6
        # Fine lengthwise horn grain and lighter wear along the cutting edge.
        wear = .36*t*t + .17*_smooth(.05, -.91, up) + .05*cos(17*y + 2*t)
        yield grip, reach, grain, _ROOT.lerp(_TIP, .08 + wear)


def _tarsus(ankle, side):
    """One closed, plated shaft with a rounded end buried inside the cuff."""
    rest, flexed, domed, flow, tint = [], [], [], [], []

    def point(x, y, z, bow, grain, color):
        rest.append((x, y, z))
        flexed.extend((x - .032*bow, y, z))
        # Keep one radius on either side of the socket at the same scale.
        # Carry the correction down the shaft linearly to zero at the pad.
        offset = max(z - _SPAN, -z*_CUFF_RADIUS/(_SPAN - _CUFF_RADIUS))
        domed.extend((x, y, z + offset))
        flow.extend(grain)
        tint.extend((*color, 1))

    for u, y, front, lift, shade in macro._plates(13, lambda t: _smooth(.88, .70, t)):
        # The back of the hock rounds off as it approaches the feather cuff.
        # Both ends of the centreline are identical in the two bend shapes.
        bow = _smooth(0, .61, u)*_smooth(.91, .61, u)
        heel = _smooth(.25, .02, u)
        cuff = _smooth(.69, .91, u)
        radius = .0135 + .0035*heel + (_CUFF_RADIUS - .0135)*cuff
        x = -.012*bow + front*(radius + lift)
        y_pos = -.004*side*bow - y*(radius + .76*lift)
        color = _skin(shade, front).lerp(_FOLD, _smooth(.85, 1., u))
        point(x, y_pos, _SPAN*u, bow, (u*78, 5*y, 5*front), color)

    # Start on the ring above, whose centre is the exact socket target.
    for row in range(1, 7):
        angle = 1.55*row/6
        radius = _CUFF_RADIUS*cos(angle)
        z = _SPAN + _CUFF_RADIUS*sin(angle)
        for a in macro._RING:
            point(radius*sin(a), -radius*cos(a), z, 0.,
                  (78 + 5*sin(angle), 5*cos(a), 5*sin(a)), _FOLD)

    n = len(macro._RING)
    shin = w.mesh("Tarsus", rest, _shell(len(rest)//n, n), _SKIN, ankle, pos=_PIVOT)
    shin["socket_z"] = _SPAN
    _attributes(shin.data, flow, tint)
    shin.shape_key_add(name="Basis", from_mix=False)
    flex = shin.shape_key_add(name="Flex", from_mix=False)
    flex.data.foreach_set("co", flexed)
    dome = shin.shape_key_add(name="Cuff depth", from_mix=False)
    dome.slider_min, dome.slider_max = -1., 8.
    dome.data.foreach_set("co", domed)
    return shin


def feet(root):
    """Return ankles, pairs of Reach keys and shins, negative Y first."""
    _finish(_SKIN, .47, .00115)
    _finish(_HORN, .31, .00042)
    skin = w.paint(_PAD, "654033", rough=.56, texture=11)
    bump = next(n for n in skin.node_tree.nodes if n.bl_idname == "ShaderNodeBump")
    bump.inputs["Distance"].default_value = .001

    ankles, digits, shins = [], [], []
    for side in (-1, 1):
        foot = w.obj("Ankle", parent=root, pos=(0, side*.164, 0))
        ankles.append(foot)
        shins.append([_tarsus(foot, side)])
        w.oval("Plantar cushion", (-.003, 0, .018), (.029, .035, .018), _PAD, foot, n=32)
        row = []
        for digit in (-1, 0, 1, 2):
            profile = _profile(side, digit)
            toe = macro._reach_mesh(foot, digit, "Toe", _SKIN, _toe(profile))
            claw = macro._reach_mesh(foot, digit, "Talon", _HORN, _claw(profile))
            row.append([toe, claw])
        digits.append(row)
    return ankles, digits, shins


def connect(foot, world_socket, frame):
    """Replace flight._foot's provisional shin keys after posing the FBX."""
    shin = next(o for o in foot.children if "socket_z" in o)
    graph = bpy.context.evaluated_depsgraph_get()
    ankle = foot.evaluated_get(graph).matrix_world
    axis = ankle.inverted() @ world_socket - shin.location
    length = axis.length
    if not isfinite(length) or length <= _CUFF_RADIUS*(1 + _SWELL):
        raise ValueError(f"{foot.name} has an invalid cuff target at frame {frame}")

    # XYZ Euler, no spin about the leg. Ry(pitch) Rx(roll) maps local +Z
    # onto the ankle-to-cuff vector, including a tilted or reversed foot.
    roll = atan2(-axis.y, hypot(axis.x, axis.z))
    pitch = atan2(axis.x, axis.z)
    shin.rotation_euler = (roll, pitch, 0.)
    stretch = length / shin["socket_z"]
    width = 1. + _SWELL*_smooth(1., .66, stretch)
    shin.scale = (width, width, stretch)
    shin.keyframe_insert(data_path="rotation_euler", frame=frame)
    shin.keyframe_insert(data_path="scale", frame=frame)

    flex = shin.data.shape_keys.key_blocks["Flex"]
    flex.value = _smooth(1.05, .62, stretch)*_smooth(.0, .58, stretch)
    flex.keyframe_insert(data_path="value", frame=frame)

    # At the cuff, stretch * (1 + value) = width. The joint stays round
    # through compression even on the pad-facing side of the cut.
    dome = shin.data.shape_keys.key_blocks["Cuff depth"]
    dome.value = width/stretch - 1.
    dome.keyframe_insert(data_path="value", frame=frame)
