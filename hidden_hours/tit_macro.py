"""Editable anisodactyl feet for the landing rail and the launch branch."""
from math import atan2, cos, pi, sin

from mathutils import Vector

import world as w
from plumage import _attributes, _fibres, _shell, _smooth


_RAIL = .115
_RING = w.angles(24)
_SKIN, _HORN = "Tit | shield scales", "Tit | claw keratin"
_CREASE, _PLATE, _LIP, _PAD, _DARK, _AMBER, _CUFF = (
    Vector(w.rgb(code)) for code in
    ("313945", "899aa8", "b3b8b2", "947e77", "272934", "856a53", "c6bf99"))


def _plates(count, strength):
    """The curved distal lip, broad shield and narrow joint share one skin."""
    for row in range(count * 6 + 1):
        u = row / (count * 6)
        for a in _RING:
            y, up = cos(a), sin(a)
            # The low lens sees the lateral faces of the digits. Carry the
            # hard lip around both sides, tapering to zero before the sole.
            phase = (count*u + .18*y*y + .044*sin(23*u + y)) % 1
            crown = _smooth(-.48, .24, up) * strength(u)
            plate = crown * _smooth(0, .26, phase) * _smooth(1, .79, phase)
            lip = plate * _smooth(.37, .82, phase)
            lift = .00165*plate + .0013*lip
            pigment = _CREASE.lerp(_PLATE, .22 + .59*plate + .06*sin(35*u + a))
            pigment = pigment.lerp(_LIP, .34*lip)
            yield u, y, up, lift, pigment.lerp(_PAD, .63*_smooth(-.19, -.90, up))


def _tarsus(ankle, side):
    # One object at the ankle pivot lets flight animate the hock separately
    # while the metatarsal pad and all four toe bases stay on the support.
    vertices, flow, tint = [], [], []
    for u, y, front, lift, color in _plates(12, lambda t: _smooth(.73, .57, t)):
        joint = _smooth(.15, .02, abs(u - .48))
        cuff = _smooth(.58, .92, u)
        r = .016 + .012*(1-u)**6 + .0055*joint + .026*cuff
        x = .002 - .088*sin(pi*u) + .019*u**4
        # -Y at the start of each ring gives outward normals on the +Z leg.
        vertices.append((x + front*(r + lift), -.006*side*sin(pi*u) - y*(r + .76*lift),
                         .019 + .366*u))
        flow.extend((u*78, 5*y, 5*front))
        tint.extend((*color.lerp(_CUFF, .86*cuff), 1))
    faces = _shell(len(vertices)//len(_RING), len(_RING))
    shin = w.mesh("Tarsus", vertices, faces, _SKIN, ankle)
    _attributes(shin.data, flow, tint)
    return shin


def _reach_mesh(ankle, digit, name, material, rows):
    """Bind the matching surfaces once. Reach is the only digit channel."""
    closed, opened, grain, tint = [], [], [], []
    for grip, reach, flow, color in rows:
        closed.append(grip)
        opened.extend(reach)
        grain.extend(flow)
        tint.extend((*color, 1))
    faces = _shell(len(closed)//len(_RING), len(_RING))
    part = w.mesh(name, closed, faces, material, ankle)
    part["digit"] = digit
    _attributes(part.data, grain, tint)
    part.shape_key_add(name="Basis", from_mix=False)
    key = part.shape_key_add(name="Reach", from_mix=False)
    key.data.foreach_set("co", opened)
    return key


def _point(sign, angle, radius, y, x, z, tilt, height):
    """Sweep a ring in both poses in the ankle's local XZ plane."""
    sn, cs = sin(angle), cos(angle)
    grip = (sign*(radius + height)*sn, y, (radius + height)*cs - _RAIL)
    x += height*sin(tilt)
    z += height*cos(tilt)
    # A key interpolates in a straight line. Keep BOTH ends outside the same
    # tangent plane so the in-between pose cannot cut through the cylinder.
    gap = max(0, _RAIL - x*sn - (z + _RAIL)*cs)
    return grip, (sign*(x + gap*sn), y, z + gap*cs)


def _toe(sign, arc, length, rise, spread, plates):
    for u, y, up, lift, color in _plates(plates, lambda t: _smooth(.02, .22, t)):
        joint = sin(3*pi*u)**2
        sheath = _smooth(.924, 1, u)
        depth = .010 + .004*(1-u)**2 + .0018*joint - .001*sheath
        height = up*(depth + lift)
        lateral = spread*(.16 + .84*u) + sign*y*(depth + .001 + .81*lift)
        # Flexor pads touch at the knuckles, with air under the folds.
        center = _RAIL + depth + .0014*joint
        tilt = atan2(-6*rise*u*(1-u), length)
        closed, opened = _point(sign, arc*u, center, lateral, length*u,
                                depth + rise*_smooth(0, 1, u), tilt, height)
        yield closed, opened, (u*44, y*4.5, up*4.5), color.lerp(_DARK, .27*sheath)


def _talon(sign, arc, length, rise, spread):
    # Start just inside the last pad. The heel claw has room to extend
    # behind the rail. In front, the apron begins at X=.136 in feeder.py.
    rear = sign < 0
    end = 2.04 if rear else arc + .61
    x0 = .956*length
    span = (.205 if rear else .128) - x0
    drop = .083 if rear else .071
    for row in range(23):
        t = row / 22
        turn = t*pi/2
        angle = .956*arc*(1-t) + end*t
        center = _RAIL + .0005 + .010*(1-t**1.45) + .003*sin(pi*t)
        x, z = x0 + span*sin(turn), .010 + rise - drop*(1-cos(turn))
        tilt = atan2(drop*sin(turn), span*cos(turn))
        r = .00026 + (.0084 if rear else .0074)*(1-t)**.76
        for a in _RING:
            up, y = sin(a), cos(a)
            lateral = spread*(.96 + .13*t) + sign*.77*r*y
            closed, opened = _point(sign, angle, center, lateral, x, z, tilt,
                                    up*r*(.84 + .16*up))
            color = _DARK.lerp(_AMBER, .12 + .37*t*t + .15*_smooth(.1, -.9, up))
            yield closed, opened, (t*3, y*6, up*6), color


def feet(root):
    """Three front digits and a hallux per ankle, in film/bird.py order."""
    _fibres(_SKIN, .47, .00145)
    _fibres(_HORN, .29, .00055)
    skin = w.paint("Tit | plantar cushion", "697077", rough=.52, texture=9)
    bump = next(n for n in skin.node_tree.nodes if n.bl_idname == "ShaderNodeBump")
    bump.inputs["Distance"].default_value = .001
    ankles, digits, shins = [], [], []
    for side in (-1, 1):
        ankle = w.obj("Ankle", parent=root, pos=(0, side*.164, 0))
        ankles.append(ankle)
        shins.append([_tarsus(ankle, side)])
        w.oval("Plantar cushion", (-.003, 0, .018), (.029, .035, .018),
               "Tit | plantar cushion", ankle, n=32)
        row = []
        for digit in (-1, 0, 1, 2):
            # Direction, closed angle, open reach, lift, lateral splay, shields.
            if digit == 2:
                shape = (-1, 1.21, .149, .035, -.022*side, 8)
            elif digit == 0:
                shape = (1, 1.05, .106, .044, -.005*side, 9)
            elif digit == side:
                shape = (1, .965, .096, .039, .077*digit, 8)
            else:
                shape = (1, .886, .089, .033, .066*digit, 7)
            toe = _reach_mesh(ankle, digit, "Toe", _SKIN, _toe(*shape))
            claw = _reach_mesh(ankle, digit, "Talon", _HORN, _talon(*shape[:-1]))
            row.append([toe, claw])
        digits.append(row)
    return ankles, digits, shins
