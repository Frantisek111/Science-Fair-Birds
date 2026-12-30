"""Fit the supporting hand to three planes and the writing index to a moving pad target."""
from dataclasses import dataclass
from math import cos, sin, sqrt

from mathutils import Euler, Matrix, Quaternion, Vector as V
from mathutils.bvhtree import BVHTree

from . import interaction, saddle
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
        # A shallow pad contact leaves the nail facing out. Recalibrate
        # both compression states on that exact section of the fingertip.
        return _turn(digit, 2, _ray(.025, .455), Z), Z
    axis, dorsal, normal = {
        "Thumb": (V((-.17, .92, -.35)), X + .29*Z, X),
        "Index": (V((.28, .76, -.59)), -X + .26*Z, -X),
        "Middle": (V((.86, .36, .38)), -Z, -Z),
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


@dataclass
class Roll:
    angle: float
    slide: V
    key: object


def _roll(rig, pad):
    """Find the smallest lift with the nail intact and the side patch still seated."""
    # Rotation about the case normal leaves the original pressure plane and
    # the set of points nearest it unchanged. Bound the desk side of the
    # rigid tip with the loaded control hull and the finished nail plate.
    tip = {}
    for v in rig.body.data.vertices:
        for g in v.groups:
            if g.group == pad.group and g.weight > .32:
                tip[v.index] = (pad.key.data[v.index].co.copy(), g.weight)
    with evaluated(rig.nails[0]) as mesh:
        plate = [v.co.copy() for v in mesh.vertices]
        nail = BVHTree.FromPolygons(plate, [tuple(p.vertices) for p in mesh.polygons])
    envelope = [p-pad.loaded for p in plate] + [p-pad.loaded for p, _ in tip.values()]
    floor = -interaction.HALF_D - interaction.THUMB_LOCAL[2]

    def clearance(angle):
        up = (Quaternion(X, angle) @ pad.terminal).inverted() @ Z
        return min(p.dot(up) for p in envelope)-floor

    angle = max((.18, .22, .26, .30, .34, .38), key=clearance)
    lift = max(0., .0012-clearance(angle))
    flat = Quaternion(X, angle) @ pad.terminal
    shift = flat.inverted() @ (-lift*Z)
    key = rig.body.shape_key_add(name="Thumb pad roll", from_mix=False)
    for i, (p, weight) in tip.items():
        # Move the pulp down relative to the raised bone. The lower rim
        # compresses against the table while the nail bed follows the bone.
        local = flat @ (p-pad.loaded)
        amount = ease(weight, .32, .91)*(1-ease(local.x, .0018, .012))
        amount *= ease(local.z, floor+.0012-lift, -.0026)
        amount *= ease(nail.find_nearest(p)[3], .0018, .006)
        key.data[i].co = rig.body.data.vertices[i].co + amount*shift
    key.value = 1.
    try:
        # Re-seat the smoothed rim. The armature receives the opposite
        # offset even on a partial roll, so the pad stays on the guide.
        with evaluated(rig.body) as mesh:
            slide = _patch(mesh.vertices, pad.group, pad.direction) - pad.loaded
    finally:
        key.value = 0.
    rig.body["Flat thumb roll in radians"] = angle
    rig.body["Seated thumb shift in mm"] = [round(x*1000, 5) for x in slide]
    return Roll(angle, slide, key)


def _height(phone):
    return phone.point((0., -interaction.HALF_H, -interaction.HALF_D))[2] - interaction.DESK_Z


def _gather(grip):
    return ease(grip.approach, .08, .96)


def _rock(state):
    # Solve the same tip orientation at arm's length. The free fingers
    # unwind at their hinges once the hand has cleared the phone.
    return 1-ease(_height(state.phone), .011, .072)


def _web_keys(rig, state):
    grip = state.left
    gather = _gather(grip)
    return ((rig.roll.key, _rock(state)*gather),
            (rig.flat, grip.pinch*(1-grip.support)),
            (rig.cup, grip.pinch*grip.support),
            (rig.open_web, (1-grip.pinch)*gather))


def calibrate(rig, ctx):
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
    if rig.left:
        rig.roll = _roll(rig, rig.pads["Thumb"])
    for digit in fingers:
        pad = rig.pads[digit.name]
        pad.key.value = 0.
        pad.free -= digit.joints[2]
        pad.loaded -= digit.joints[2]
    if rig.left:
        # Fit the unloaded hand too. Pad pressure reaches zero before the
        # knuckles have left the case. Use the same anchors even for stills.
        cues = interaction.cues(ctx)
        region = saddle.Saddle(rig)
        poses = ((cues.tap, "First web cup", 1., 1.),
                 (cues.desk_start+25, "Flat pinch", 1., 0.),
                 (cues.desk_start+29, "Open pinch", 0., 0.))
        try:
            for frame, label, pinch, support in poses:
                state = interaction.sample(ctx, frame)
                grip = state.left
                if (grip.approach, grip.pinch, grip.support) != (1., pinch, support):
                    raise ValueError(f"Check the {label} calibration pose against MapV2")
                _, root, rotations, pressure = _left(rig, state)
                case = Euler(state.phone.rotation, 'XYZ').to_quaternion()
                _digits(rig, rotations)
                for name, value in pressure.items():
                    rig.pads[name].key.value = value
                rig.roll.key.value = _rock(state)
                palm = case.inverted() @ root
                if support:
                    rig.cup = region.fit(label, palm, support)
                    _, second, third = rotations["Middle"]
                    rig.support_joint = second.inverted() @ third
                elif pinch:
                    rig.flat = region.fit(label, palm, support)
                else:
                    # The pads have separated but the knuckles still oppose
                    # each other. Share the residual strain before retreat.
                    rig.open_web = region.fit(label, palm, support, extra_sweeps=96)
        finally:
            rig.roll.key.value = 0.
            for bone in rig.arm.pose.bones:
                bone.rotation_quaternion = Quaternion()
            for pad in rig.pads.values():
                pad.key.value = 0.


def _neighbours(digit, phone, release):
    """Draw the three free fingers under the pointer, then rest them over the keys."""
    i = {"Middle": 0, "Ring": 1, "Little": 2}[digit.name]
    # Absolute segment angles. The second joint passes vertical in the
    # phone pose, so _arc carries the dorsal axis around the bend with it.
    tucked = ((.38, 1.66, 2.37), (.56, 1.91, 2.58), (.68, 2.04, 2.72))[i]
    typing = ((-.14, .36, .69), (-.145, .43, .78), (-.202, .403, .706))[i]
    loose = ((-.042, .18, .41), (-.018, .21, .47), (-.036, .285, .56))[i]
    relax = ease(release, (.04, .16, .29)[i], (.73, .89, 1.)[i])
    keys = tuple(a + (b-a)*relax for a, b in zip(typing, loose))
    give = (.048, .032, .021)[i]*relax
    bends = tuple(a + (b-give-a)*phone for a, b in zip(keys, tucked))
    spread = (.021, .083, .154)[i] + relax*(.004, .011, .019)[i]
    spread += ((-.025, .008, .053)[i] - spread)*phone
    return _arc(digit, spread, bends)


def _right(rig, state):
    r = state.right
    normal = V(r.normal)
    direction = V(r.pad) - V(r.wrist)
    direction -= normal*direction.dot(normal)
    phone = ease(1 - normal.z, .02, .32)
    # Pivot about the tapping pad. At an estimated radius of 100 mm the
    # free thumb sweeps about 24 mm out of the support thumb's path.
    # Solve the wrist from the rotated contact below. A level key gets no turn.
    root = Quaternion(normal, -.18 + .24*phone) @ _frame(direction, normal)
    press = r.pressure
    release = r.approach*(1-press)
    rotations = {}
    for d in rig.digits:
        if d.name == "Index":
            pad = rig.pads[d.name]
            # Follow the key spring. Unload the two longer links in
            # succession without rotating the calibrated patch off its plane.
            base = .205 - .148*ease(release, .03, .86)
            middle = .37 - .165*ease(release, .23, 1.)
            base += (.125 + .028*press - base)*phone
            middle += (.27 + .042*press - middle)*phone
            q0 = _turn(d, 0, _ray(.015, base), Z)
            q1 = _turn(d, 1, _ray(.016, middle), Z)
            rotations[d.name] = q0, q1, pad.terminal
            # Solve from the deformed patch back to the wrist. The pad and
            # moving key share the same world target during return travel.
            contact = (d.joints[0] + q0 @ (d.joints[1] - d.joints[0])
                       + q1 @ (d.joints[2] - d.joints[1]) + pad.terminal @ pad.offset(press))
            wrist = V(r.pad) - root @ contact
        elif d.name == "Thumb":
            # Raise the saddle as the wrist comes lower over the deck.
            # Oppose the tucked fingers with a bent tip beside the handset.
            slack = release*(1-phone)
            # Open the first joint on the return. The loaded key and phone
            # arcs keep their original thumb position.
            arc = ((-.66 - .10*phone - .031*slack, -.088 - .155*phone + .033*slack),
                   (-.44 - .22*phone, .133 + .107*phone - .039*slack),
                   (-.22 - .16*phone, .28 + .67*phone - .058*slack))
            rotations[d.name] = tuple(_turn(d, i, _ray(yaw, bend), V((-.90, .22, .45)))
                                      for i, (yaw, bend) in enumerate(arc))
        else:
            rotations[d.name] = _neighbours(d, phone, release)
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
    # Swing the knuckle from the individual rest ray. Projecting one global
    # dorsal vector onto every link can twist the shared base of the fingers.
    proximal = digit.axes[0].rotation_difference(first.normalized())
    if digit.name == "Middle":
        # The supporting pad faces nearly opposite the extended finger.
        # Keep the second link oriented by the bend plane as it passes
        # vertical, independent of the quaternion sign of the terminal.
        mid = _turn(digit, 1, second, line.cross(bend).cross(second))
    else:
        mid = proximal.slerp(last, .54)
        mid = (mid @ digit.axes[1]).rotation_difference(second.normalized()) @ mid
    return proximal, mid, last


def _arc(digit, spread, angles):
    """Keep the back of a curling finger on the outside, even past vertical."""
    sweep = Quaternion(Z, -spread)
    turns = []
    for i, angle in enumerate(angles):
        frame = sweep @ Quaternion(X, -angle)
        turns.append(_turn(digit, i, frame @ Y, frame @ Z))
    return tuple(turns)


def _resting(digit):
    # Preserve the measured splay, web spacing and thumb saddle of the open
    # control. The outer fingers flex a little more when the grip releases.
    curls = {"Thumb": (.045, .12, .17), "Index": (.035, .12, .20),
             "Middle": (.05, .17, .24), "Ring": (.08, .22, .30),
             "Little": (.11, .26, .36)}
    return tuple(Quaternion(X, -a) for a in curls[digit.name])


def _blend(a, b, weight):
    if weight == 1.:
        return b
    return tuple(u.slerp(v, weight) for u, v in zip(a, b))


def _unfold(name, rest, posed, gather):
    """Interpolate each free hinge in its parent's frame, from palm to tip."""
    # The thumb lets go first. The outside fingers keep a small curl a
    # little longer. Keep the knuckle line together along the shared webs.
    lead = {"Thumb": .30, "Index": .10, "Middle": .02, "Ring": -.09, "Little": -.16}[name]
    slack = lead*gather*(1-gather)
    rest_parent, posed_parent, parent = Quaternion(), Quaternion(), Quaternion()
    turns = []
    for i, (u, v) in enumerate(zip(rest, posed, strict=True)):
        start = rest_parent.inverted() @ u
        end = posed_parent.inverted() @ v
        parent = parent @ start.slerp(end, gather - .5*i*slack)
        turns.append(parent)
        rest_parent, posed_parent = u, v
    return tuple(turns)


def _outer(digit, support):
    # The outer knuckles follow the middle finger with less abduction at
    # the shared webs. Finish curling in the two free links farther out.
    if digit.name == "Ring":
        flat = _arc(digit, -.26, (.04, .23, .42))
        folded = _arc(digit, -.345, (.64, 1.535, 2.37))
        return _blend(flat, folded, ease(support, .16, .94))
    flat = _arc(digit, -.40, (.02, .17, .34))
    folded = _arc(digit, -.59, (.56, 1.43, 2.18))
    return _blend(flat, folded, ease(support, .26, 1.))


def _left(rig, state):
    grip = state.left
    case = Euler(state.phone.rotation, 'XYZ').to_quaternion()
    reach = _gather(grip)
    relaxed = {d.name: _resting(d) for d in rig.digits}
    rest = case @ Quaternion(Z, .16)
    if not reach:
        return V(grip.wrist), rest, relaxed, {name: 0. for name in rig.pads}

    # Bring the knuckle line diagonally across the near corner. Rolling the
    # outer palm down on lift places the middle knuckle behind and below the
    # index instead of making both proximal links cross to reach the wall.
    support = grip.support
    palm = Quaternion(Z, .77 + .066*support) @ Quaternion(Y, -.085 - .32*support)
    root = case @ palm
    wrist = V(grip.wrist) + case @ V((.037 + .006*support, .001 - .0035*support, -.014*support))
    targets = {"Thumb": grip.thumb, "Index": grip.index, "Middle": grip.middle}
    pressure = {"Thumb": grip.pinch, "Index": grip.pinch, "Middle": ease(support, .81, 1.)}
    # The old thumb pole drove the proximal joint out toward the other
    # hand and pulled the web across the index. Prefer the resting saddle
    # direction with a lift above the near corner in the case frame.
    thumb = next(d for d in rig.digits if d.name == "Thumb")
    poles = {"Thumb": (palm @ thumb.axes[0]) + .65*Z,
             "Index": V((-.69, .20, .74)), "Middle": V((-1., .15, .30))}
    rotations, constraints = {}, []
    for d in rig.digits:
        if d.name not in targets:
            rotations[d.name] = _outer(d, support)
            continue
        pad = rig.pads[d.name]
        terminal = pad.terminal
        patch = pad.offset(pressure[d.name])
        if d.name == "Thumb":
            roll = _rock(state)
            terminal = Quaternion(X, roll*rig.roll.angle) @ terminal
            patch += rig.roll.slide*roll
        tip = palm.inverted() @ terminal
        if d.name == "Middle":
            # Follow the outside of the index while the case is flat. The
            # free finger cannot pull the planted thumb and index off target.
            side = _arc(d, -.145 - .018*(1-grip.pinch), (.06, .27, .49))
            down = _arc(d, -.18, (.43, 1.15, 1.74))
            rotations[d.name] = _blend(side, down, ease(support, .04, .45))
            if support <= .45:
                continue
        target = root.inverted() @ (V(targets[d.name]) - wrist)
        hinge = target - tip @ patch
        constraints.append((d, hinge - d.joints[0], tip))

    # Each chain admits a range of wrist positions. Project the shared wrist
    # into all three ranges before bending any finger. No bone scaling.
    shift = V()
    for _ in range(12):
        for digit, delta, _tip in constraints:
            influence = ease(support, .73, .94) if digit.name == "Middle" else 1.
            a, b = digit.lengths[:2]
            vec = delta - shift
            distance = min(a+b-.00065, max(abs(a-b)+.00065, vec.length))
            shift += (vec - vec.normalized()*distance)*influence
    for digit, delta, tip in constraints:
        name = digit.name
        turns = _chain(digit, delta - shift, palm.inverted() @ poles[name], tip)
        if name == "Middle":
            turns = _blend(rotations[name], turns, ease(support, .45, .97))
        rotations[name] = turns
    if 0. < support < 1.:
        # Interpolate just the last hinge in its parent's frame. Two
        # absolute turns previously compounded into a 29-degree local step.
        first, second, third = rotations["Middle"]
        straight = side[1].inverted() @ side[2]
        fold = straight.slerp(rig.support_joint, ease(_height(state.phone), .021, .103))
        fold = fold.slerp(second.inverted() @ third, ease(support, .84, 1.))
        rotations["Middle"] = first, second, second @ fold
    wrist += root @ shift
    if reach < 1.:
        rotations = {k: _unfold(k, relaxed[k], turns, reach) for k, turns in rotations.items()}
        wrist = V(grip.wrist).lerp(wrist, reach)
        root = rest.slerp(root, reach)
    return wrist, root, rotations, pressure


def _rotate(obj, q, f):
    if obj.rotation_quaternion.dot(q) < 0:
        q = q.copy()
        q.negate()
    obj.rotation_quaternion = q
    obj.keyframe_insert(data_path="rotation_quaternion", frame=f)


def _digits(rig, rotations, frame=None):
    for digit in rig.digits:
        parent = Quaternion()
        for name, turn in zip(digit.bones, rotations[digit.name]):
            bone = rig.arm.pose.bones[name]
            rest = bone.bone.matrix_local.to_quaternion()
            local = rest.inverted() @ parent.inverted() @ turn @ rest
            if frame is None:
                bone.rotation_quaternion = local
            else:
                _rotate(bone, local, frame)
            parent = turn


def pose(rig, state, frame):
    """Bake only native controls. Blender evaluates the rig after the script exits."""
    wrist, root, rotations, pressure = (_left if rig.left else _right)(rig, state)
    rig.root.location = wrist
    rig.root.keyframe_insert(data_path="location", frame=frame)
    _rotate(rig.root, root, frame)
    _digits(rig, rotations, frame)
    if rig.left:
        for key, amount in _web_keys(rig, state):
            key.value = amount
            key.keyframe_insert(data_path="value", frame=frame)

    # Aim the forearm back to the operator. Keep the sleeve over the wrist
    # section when the palm tips toward the observer.
    across = (-.35 + .9*state.left.approach if rig.left
              else .48 + .72*(1 - state.right.normal[2]))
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
