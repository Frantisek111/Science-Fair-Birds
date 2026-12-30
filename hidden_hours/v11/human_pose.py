"""Fit the supporting hand to three planes and the writing index to a moving pad target."""
from dataclasses import dataclass
from math import cos, sin, sqrt

from mathutils import Euler, Matrix, Quaternion, Vector as V

from .human_rig import ease, evaluated


X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))


def _frame(forward, dorsal):
    y = forward.normalized()
    x = y.cross(dorsal)
    if x.length < .00001:
        x = y.orthogonal()
    x.normalize()
    return Matrix((x, y, x.cross(y))).transposed().to_quaternion()


def _turn(digit, segment, axis, dorsal):
    return _frame(axis, dorsal) @ _frame(digit.axes[segment], digit.up).inverted()


def _ray(yaw, bend):
    return V((sin(yaw)*cos(bend), cos(yaw)*cos(bend), -sin(bend)))


def _terminal(digit, left):
    # Distal axis, direction of the nail and the outward object normal, all
    # in the phone frame for the grip or the palm frame for the right index.
    if not left:
        return _turn(digit, 2, _ray(.025, .94), Z), Z
    axis, dorsal, normal = {
        "Thumb": (V((-.17, .92, -.35)), X + .29*Z, X),
        "Index": (V((.28, .76, -.59)), -X + .26*Z, -X),
        "Middle": (V((.88, .37, .25)), -Z, -Z),
    }[digit.name]
    return _turn(digit, 2, axis, dorsal), normal


def _patch(vertices, group, direction):
    pts = [v.co.copy() for v in vertices if any(g.group == group and g.weight > .98
                                                for g in v.groups)]
    if not pts:
        raise ValueError("No distal skin found for a contact")
    height = min(p.dot(direction) for p in pts)
    rim = [p for p in pts if p.dot(direction) <= height + .00032]
    center = sum(rim, V()) / len(rim)
    return center + direction*(height - center.dot(direction))


@dataclass
class Pad:
    terminal: Quaternion
    direction: V
    group: int
    free: V
    loaded: V
    key: object

    def offset(self, amount):
        return self.free.lerp(self.loaded, amount)


def calibrate(rig):
    """Measure the smoothed rest patches twice, before and after pressure."""
    fingers = [d for d in rig.digits if d.name in rig.contacts]
    with evaluated(rig.body) as mesh:
        for digit in fingers:
            q, normal = _terminal(digit, rig.left)
            direction = q.inverted() @ normal
            group = rig.body.vertex_groups[digit.bones[-1]].index
            origin = _patch(mesh.vertices, group, direction)
            rig.pads[digit.name] = Pad(q, direction, group, origin, origin.copy(), None)

    for digit in fingers:
        pad = rig.pads[digit.name]
        pad.key = rig.body.shape_key_add(name=digit.name + " compression", from_mix=False)
        depth = .00085 if rig.left else .00110
        for v in rig.body.data.vertices:
            if not any(g.group == pad.group and g.weight > .80 for g in v.groups):
                continue
            offset = v.co - pad.free
            gap = offset.dot(pad.direction)
            radial = offset - gap*pad.direction
            # Flatten the flesh and let displaced volume spread to the rim.
            push = max(0., depth - gap)*(1 - ease(radial.length, .005, .009))
            bulge = .062*(1 - ease(gap, depth, .004))*(1 - ease(radial.length, .003, .008))
            pad.key.data[v.index].co = v.co + push*pad.direction + bulge*radial
        pad.key.value = 1.
    with evaluated(rig.body) as mesh:
        for digit in fingers:
            pad = rig.pads[digit.name]
            pad.loaded = _patch(mesh.vertices, pad.group, pad.direction)
    for digit in fingers:
        pad = rig.pads[digit.name]
        pad.key.value = 0.
        pad.free -= digit.joints[2]
        pad.loaded -= digit.joints[2]


def _free(digit, angles):
    """Three rotations relative to the neutral hand, preserving each rest length."""
    return tuple(_turn(digit, i, _ray(yaw, bend), Z if i < 2 else V((0., 1., .45)))
                 for i, (yaw, bend) in enumerate(angles))


def _right(rig, state):
    r = state.right
    normal = V(r.normal)
    direction = V(r.pad) - V(r.wrist)
    direction -= normal*direction.dot(normal)
    root = Quaternion(normal, -.18) @ _frame(direction, normal)
    press = r.pressure
    gather = .46*r.approach + .44*(1 - normal.z) + .21*press
    phone = ease(1 - normal.z, .02, .32)
    release = r.approach*(1-press)
    rotations = {}
    for d in rig.digits:
        if d.name == "Index":
            pad = rig.pads[d.name]
            q0 = _turn(d, 0, _ray(.015, -.045 + .13*press), Z)
            q1 = _turn(d, 1, _ray(.016, .51 + .12*press), Z)
            rotations[d.name] = q0, q1, pad.terminal
            # Solve from the deformed patch back to the wrist. The pad and
            # moving key share the same world target during return travel.
            contact = (d.joints[0] + q0 @ (d.joints[1] - d.joints[0])
                       + q1 @ (d.joints[2] - d.joints[1]) + pad.terminal @ pad.offset(press))
            wrist = V(r.pad) - root @ contact
        elif d.name == "Thumb":
            # W01 put the free distal thumb through the palm rest during Enter.
            # Raise it from the saddle. On the tilted phone open the thumb
            # farther round the near edge, away from the supporting thumbnail.
            arc = ((-.74 - .30*phone, .038 - .075*phone),
                   (-.46 - .40*phone, .196 + .038*gather - .095*phone),
                   (-.10 - .50*phone, .31 - .09*phone))
            rotations[d.name] = tuple(_turn(d, i, _ray(yaw, bend), V((-.90, .22, .45)))
                                      for i, (yaw, bend) in enumerate(arc))
        else:
            j = {"Middle": 0, "Ring": 1, "Little": 2}[d.name]
            spread = .047 + (.075 + .033*release)*j
            rotations[d.name] = _free(d, (
                (spread, -.33 + .047*j - .07*gather + .056*phone - .032*j*release),
                (spread, .47 + .09*j + .22*gather + .095*phone - .072*release),
                (spread*.5, .99 + .075*j + .31*gather + .105*phone - .125*release)))
    return wrist, root, rotations, {"Index": press}


def _chain(digit, delta, pole, last):
    """Two remaining links reach the fixed distal hinge in the bend plane."""
    a, b = digit.lengths[:2]
    distance = min(a+b-.00005, max(abs(a-b)+.00005, delta.length))
    line = delta.normalized()
    bend = (pole - line*line.dot(pole)).normalized()
    along = (a*a - b*b + distance*distance)/(2*distance)
    first = line*along + bend*sqrt(max(0., a*a - along*along))
    second = line*distance - first
    up = V((.65, 0., .76)) if digit.name == "Thumb" else Z
    proximal = _turn(digit, 0, first, up)
    # Split axial twist over the chain. Forcing a fresh roll on a near-vertical
    # phalanx flips the nail when the middle finger curls under the back.
    mid = proximal.slerp(last, .54)
    mid = (mid @ digit.axes[1]).rotation_difference(second.normalized()) @ mid
    return proximal, mid, last


def _left(rig, state):
    grip = state.left
    case = Euler(state.phone.rotation, 'XYZ').to_quaternion()
    yaw = Quaternion(Z, .16 + .12*grip.support)
    root = case @ yaw
    wrist = V(grip.wrist)
    targets = {"Thumb": grip.thumb, "Index": grip.index, "Middle": grip.middle}
    pressure = {"Thumb": grip.pinch, "Index": grip.pinch, "Middle": ease(grip.support, .81, 1.)}
    # Lead the index bend out round the case, with space below for the
    # supporting middle finger. Keep the two bend planes distinct.
    poles = {"Thumb": V((.90, -.22, .39)),
             "Index": yaw.inverted() @ V((-.77, .14, .59)),
             "Middle": yaw.inverted() @ V((-1., .18, .33))}
    rotations, constraints = {}, []
    for d in rig.digits:
        if d.name not in targets:
            little = d.name == "Little"
            open_pose = _free(d, (
                (-.96 if not little else -1.02, -.12 + .04*little),
                (-.81, .39), (-.18, 1.06 + .10*little)))
            # Only fold underneath once the lifted case clears the desk.
            # The shorter little finger trails the ring finger on the outside.
            axes = (((-.65, -.53, -.55), (-.12, -.34, -.93), (.73, .09, -.68)) if little
                    else ((-.47, -.125, -.875), (.46, -.11, -.88), (.94, .21, -.26)))
            curl = ease(grip.support, .18 + .10*little, .98)
            back = (V((-.38, .52, .55)), V((-.86, .35, -.28)), -Z)
            turns = [_turn(d, i, yaw.inverted() @ V(axis), yaw.inverted() @ back[i])
                     for i, axis in enumerate(axes)]
            rotations[d.name] = tuple(a.slerp(b, curl) for a, b in zip(open_pose, turns))
            continue
        pad = rig.pads[d.name]
        tip = pad.terminal
        if d.name == "Middle":
            side = _turn(d, 2, V((.10, .45, -.88)), V((-.96, .29, .20)))
            tip = side.slerp(tip, ease(grip.support, .04, .83))
        tip = yaw.inverted() @ tip
        target = root.inverted() @ (V(targets[d.name]) - wrist)
        hinge = target - tip @ pad.offset(pressure[d.name])
        constraints.append((d, hinge - d.joints[0], tip))

    # Each chain admits a range of wrist positions. Project the shared wrist
    # into all three ranges before bending any finger. No bone scaling.
    shift = V()
    for _ in range(12):
        for digit, delta, _tip in constraints:
            a, b = digit.lengths[:2]
            vec = delta - shift
            distance = min(a+b-.00065, max(abs(a-b)+.00065, vec.length))
            shift += vec - vec.normalized()*distance
    for digit, delta, tip in constraints:
        name = digit.name
        rotations[name] = _chain(digit, delta - shift, poles[name], tip)
    return wrist + root @ shift, root, rotations, pressure


def _rotate(obj, q, f):
    if obj.rotation_quaternion.dot(q) < 0:
        q = q.copy()
        q.negate()
    obj.rotation_quaternion = q
    obj.keyframe_insert(data_path="rotation_quaternion", frame=f)


def pose(rig, state, frame):
    """Bake only native controls. Blender evaluates the rig after the script exits."""
    wrist, root, rotations, pressure = (_left if rig.left else _right)(rig, state)
    rig.root.location = wrist
    rig.root.keyframe_insert(data_path="location", frame=frame)
    _rotate(rig.root, root, frame)
    for digit in rig.digits:
        parent = Quaternion()
        for name, turn in zip(digit.bones, rotations[digit.name]):
            bone = rig.arm.pose.bones[name]
            rest = bone.bone.matrix_local.to_quaternion()
            local = rest.inverted() @ parent.inverted() @ turn @ rest
            _rotate(bone, local, frame)
            parent = turn

    # Aim the forearm back to the operator. Keep the sleeve over the wrist
    # section when the palm tips toward the observer.
    across = -.35 if rig.left else .48 + .72*(1 - state.right.normal[2])
    back = V((across, -1., max(-.43, (.063 - wrist.z)/.33))).normalized()
    axis = root.inverted() @ back
    forearm = rig.arm.pose.bones["Forearm"]
    rest = forearm.bone.matrix_local.to_quaternion()
    turn = rig.forearm.rotation_difference(axis)
    _rotate(forearm, rest.inverted() @ turn @ rest, frame)
    for name, amount in pressure.items():
        key = rig.pads[name].key
        key.value = amount
        key.keyframe_insert(data_path="value", frame=frame)
    rig.pressure.default_value = max(pressure.values())
    rig.pressure.keyframe_insert(data_path="default_value", frame=frame)
