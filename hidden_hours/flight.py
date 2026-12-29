"""Bake The Hidden Hours' bird and tray into native Blender actions."""
from dataclasses import replace
from math import pi

from mathutils import Euler, Vector

import kinematics as motion


def _key(obj, frame, *paths):
    for path in paths:
        obj.keyframe_insert(data_path=path, frame=frame)


# Folded sweep and cant, each from the first blade to the last in a row.
# The two rows of pale tips sit over the same primaries. Follow the wrist
# with both, including the underside that faces out on the resting bird.
_ARM = {
    "Secondary":      (.82, .54, -.39, -.22),
    "Axillary":       (.79, .52, -.31, -.16),
    "Greater covert": (.74, .37, -.19, -.10),
    "Lesser covert":  (.71, .38, -.16, -.08),
}
_HAND = {
    "Greater covert": ( .04, .25,  .00, -.02),
    "Lesser covert":  ( .03, .24,  .00, -.02),
    "Underwing":      (-.03, .24, -.04, -.05),
    "Underwing tip":  ( .02, .25, -.03, -.04),
}


def _rows(pivot, rows):
    """Cache the bind angles, independent of object names' numeric suffixes."""
    groups = {name: [] for name in rows}
    for vane in pivot.children:
        name = vane.name.partition(".")[0]
        if name in groups:
            groups[name].append(vane)
    for name, vanes in groups.items():
        a, b, low, high = rows[name]
        for i, vane in enumerate(sorted(vanes, key=lambda v: v.location.y)):
            u = i/max(1, len(vanes) - 1)
            yield vane, vane.rotation_euler.z, a + u*(b - a), low + u*(high - low)


def _wing_controls(actor):
    for shoulder, wrist, primaries in actor.wings:
        arm = tuple(_rows(shoulder, _ARM))
        coverts = tuple(_rows(wrist, _HAND))
        tips = [(obj, obj.rotation_euler.z) for obj in primaries]
        yield shoulder, wrist, arm, coverts, tips


def _sweep(row, fold, frame):
    for vane, sweep, closed, cant in row:
        vane.rotation_euler.x = cant*fold
        vane.rotation_euler.z = sweep + (closed - sweep)*fold
        if vane.name.startswith("Secondary"):
            vane.scale.y = 1 - .16*fold
            _key(vane, frame, "scale")
        _key(vane, frame, "rotation_euler")


def _wing(controls, side, p, frame):
    shoulder, wrist, arm, coverts, tips = controls
    # Stagger the elbows and let the carpus finish the fold a little later.
    # Both terms vanish at full extension and at rest.
    fold = p.fold + .11*side*p.fold*(1 - p.fold)
    flying = 1 - fold
    wrist_fold = fold - .24*fold*flying
    lag = (p.lag + side*.078*p.lift)*flying
    lift = (p.lift + side*(.077*p.lag - .043*p.lift))*flying
    recovery = max(0., -lag)
    # The mirror already flips Y. Seat the leading edge under the scapulars
    # but keep its full chord visible down the flank. On the upstroke the
    # near arm sweeps farther back to separate the two fans over the cheek.
    shoulder.location = (-.012*fold - .018*p.press - .024*lag,
                         .158*fold + .025*max(0., lift) + .042*fold*flying,
                         .036*fold - .025*p.press + .012*lag)
    shoulder.scale = (1 - .29*fold, 1 - .31*fold, 1 - .42*fold)
    shoulder.rotation_euler = (lift + .05*fold, -.24 - .99*fold + .055*lag,
                               .07 + 1.56*fold + .07*recovery - .10*side*max(0., lift))
    _key(shoulder, frame, "location", "rotation_euler", "scale")
    wrist.rotation_euler = (.205*lift + .145*lag + .155*wrist_fold,
                            .084*lag - .065*lift, .22*wrist_fold + .14*recovery)
    _key(wrist, frame, "rotation_euler")

    _sweep(arm, fold, frame)
    _sweep(coverts, wrist_fold, frame)
    # Primary roots already step back .028 per feather. Converge their
    # tips towards the rump without shrinking or reversing the blade order.
    spread = 1 - .145*recovery + .092*max(0., lift)*p.fan
    for j, (vane, sweep) in enumerate(tips):
        u = j/max(1, len(tips) - 1)
        closed = .048 - .166*u
        opened = sweep*spread + .10*max(0., -lift)
        vane.rotation_euler = ((.057 + .016*u)*lag, (.024 - .046*u)*lift,
                               opened + (closed - opened)*wrist_fold)
        _key(vane, frame, "rotation_euler")


def _foot_controls(foot):
    """Pair scuted toes and talons by digit, independent of Blender suffixes."""
    digits = []
    shin = None
    for obj in foot.children:
        kind = obj.name.partition(".")[0]
        if kind == "Tarsus":
            shin = obj
        elif kind in ("Toe", "Talon"):
            if "digit" in obj:
                index = obj["digit"] + 1
                key = obj.data.shape_keys.key_blocks["Reach"]
            else:
                # The earlier bird.py uses bevelled curves at the same pivot.
                tip = obj.data.splines[0].bezier_points[-1].co
                index = 3 if tip.x < 0 else 1 + round(tip.y/.072)
                key = None
            digits.append((index, obj, key))
    if shin is None or sorted(index for index, _, _ in digits) != [0, 0, 1, 1, 2, 2, 3, 3]:
        raise ValueError(f"{foot.name} needs a Tarsus and four Toe/Talon pairs")
    return foot, shin, digits


def _foot(controls, foot_pose, press, frame):
    foot, shin, digits = controls
    foot.location.x, foot.location.z = foot_pose.x, foot_pose.z
    foot.rotation_euler.y = foot_pose.pitch
    _key(foot, frame, "location", "rotation_euler")
    # Move the tarsus above the pivot. Its lower end stays inside the pad.
    shin.rotation_euler.y = .155*press - .21*foot_pose.x
    shin.scale.z = 1 - .16*press
    _key(shin, frame, "rotation_euler", "scale")
    for index, obj, key in digits:
        reach = foot_pose.reach[index]
        if key is not None:
            key.value = reach
            _key(key, frame, "value")
        else:
            obj.rotation_euler.y = (.29 if index == 3 else -.29)*reach
            obj.scale.z = 1 - .82*reach
            obj.location.z = .014*reach
            _key(obj, frame, "location", "rotation_euler", "scale")


def _bird(actor, wings, feet, p, frame):
    actor.root.location = p.root
    actor.root.rotation_euler.z = p.yaw
    _key(actor.root, frame, "location", "rotation_euler")
    actor.body.location = p.body
    actor.body.rotation_euler = (p.bank, p.pitch, p.twist)
    _key(actor.body, frame, "location", "rotation_euler")
    actor.head.location = p.neck
    actor.head.rotation_euler = p.neck_angles
    _key(actor.head, frame, "location", "rotation_euler")
    for eye in actor.eyes:
        eye.scale.z = 1 - .935*p.blink
        _key(eye, frame, "scale")
    for sign, bill in zip((-1, 1), actor.bill):
        bill.rotation_euler.y = sign*p.gape
        _key(bill, frame, "rotation_euler")

    for side, wing in zip((-1, 1), wings):
        _wing(wing, side, p, frame)
    # The tail counters the bank and rolls through the braking fan. As the
    # wing folds, lower the rectrices into the line of the trailing primaries.
    actor.tail.rotation_euler = (.165 + .14*p.fan - .62*p.bank + .063*p.lag,
                                 p.tail - .13*p.fold + .018*p.lag,
                                 .045*p.fan - .17*p.bank - .05*p.lag)
    _key(actor.tail, frame, "rotation_euler")
    middle = (len(actor.fan) - 1)/2
    for j, feather in enumerate(actor.fan):
        # A local +Y vane points towards -X at pi/2. Keep positive-Y
        # rectrices on that side of the centre line as they open.
        feather.rotation_euler.z = pi/2 - (j - middle)*(.031 + .065*p.fan)
        _key(feather, frame, "rotation_euler")
    for side, controls in enumerate(feet):
        _foot(controls, p.feet[side], p.press*(1 - .12*side), frame)


def _hop(t):
    return max(0., 4*t*(1 - t))


def _grain_kick(grains, age, frame):
    """A small impulse travels out from the rail, leaving the grains displaced."""
    for j, (grain, base, angle) in enumerate(grains):
        flight = (age - .27*j)/(7 + j % 4)
        u = min(1., max(0., flight))
        side = -1 if base.y < 0 else 1
        lift = (.046 - .0025*j)*(_hop(flight) + .17*_hop(2.4*(flight - 1)))
        grain.location = base + Vector((.035*u, side*(.013 + .005*(j % 3))*u, lift))
        grain.rotation_euler.z = angle + side*.34*u
        _key(grain, frame, "location", "rotation_euler")


def _split(seed, with_kernel):
    """Open the original striped mesh along two meridians. Leave linked husks alone."""
    import world as w

    source = seed.data
    collection = seed.users_collection[0]
    other = seed.copy()
    other.name = "Far half of striped seed"
    collection.objects.link(other)
    kernel = None
    if with_kernel:
        kernel = seed.copy()
        kernel.name = "Sunflower heart"
        kernel.data = source.copy()
        kernel.data.materials.clear()
        kernel.data.materials.append(w.palette["Oat"])
        for poly in kernel.data.polygons:
            poly.material_index = 0
        kernel.scale = (.54, .54, .72)
        collection.objects.link(kernel)

    for side, obj in ((-1, seed), (1, other)):
        faces = [f for f in source.polygons if len(f.vertices) == 4 and f.center.x*side > 0]
        used = sorted({v for f in faces for v in f.vertices})
        remap = {v: j for j, v in enumerate(used)}
        data = w.bpy.data.meshes.new(obj.name)
        data.from_pydata([source.vertices[v].co for v in used], [],
                         [[remap[v] for v in f.vertices] for f in faces])
        for mat in source.materials:
            data.materials.append(mat)
        for poly, original in zip(data.polygons, faces):
            poly.material_index = original.material_index
            poly.use_smooth = True
        data.update()
        obj.data = data
        obj.modifiers.new("Shell thickness", 'SOLIDIFY').thickness = .002
    return (seed, other), kernel


def _grasp(p, depth):
    """Head-local grip in tray space for 06, which has a fixed root at the origin."""
    head = Euler(p.neck_angles).to_matrix()
    body = Euler((p.bank, p.pitch, p.twist)).to_matrix()
    return Vector(p.body) + body @ (Vector(p.neck) + head @ Vector((depth, 0, 0)))


def _feed(shells, kernel, release, p, d, frame):
    """Lift, split and swallow. The shell fragments stay on the tray in 07."""
    age = d - motion.CRACK
    point = Vector(motion.SEED) if d < 0 else _grasp(p, motion.BILL_GRIP)
    spin = 0. if d < 0 else p.look[1]
    for side, shell in zip((-1, 1), shells):
        if age <= 0:
            shell.location = point
            shell.rotation_euler = (pi/2, 0., spin)
        else:
            destination = Vector((1.13 + .17*side, -.04 + .14*side, motion.SEED[2]))
            t = age/(7 + side)
            u = min(1., t)
            center = release.lerp(destination, u)
            center.z += (release.z - destination.z + .08)*u*(1 - u) + .034*_hop(2*(t - 1))
            shell.location = center
            shell.rotation_euler = (pi/2, side*pi/2*u, -.05 + side*.48*u)
        _key(shell, frame, "location", "rotation_euler")
    if kernel is not None:
        swallow = motion.step(age, 1, 12)
        kernel.location = _grasp(p, motion.BILL_GRIP - .32*swallow) if age > 0 else point
        kernel.rotation_euler = (pi/2, 0., spin + pi/2*swallow)
        _key(kernel, frame, "location", "rotation_euler")


def animate(ctx, actor, prop):
    """Key local picture i at i+1. The camera can sample these actions immediately."""
    if ctx.id not in motion.VISITS:
        if ctx.id in ("01", "02", "10f") and prop is not None:
            prop[0].location = motion.SEED
            prop[0].rotation_euler = (pi/2, 0., 0.)
        return
    wings = tuple(_wing_controls(actor))
    feet = tuple(_foot_controls(foot) for foot in actor.feet)
    seed, oats = prop
    grains = [(o, o.location.copy(), o.rotation_euler.z)
              for o in sorted(oats, key=lambda o: o.location.length)[:10]]
    if ctx.id == "04":
        from winter import launch_dip
    if ctx.id in ("06", "07"):
        shells, kernel = _split(seed, ctx.id == "06")
        # The bill returns to the neutral sightline at the end of the shake.
        release = _grasp(motion.Pose(), motion.BILL_GRIP)

    for i in range(ctx.n):
        p = motion.pose(ctx, i)
        frame = i + 1
        if ctx.id == "04" and i <= ctx.event("launch"):
            x, y, z = p.root
            p = replace(p, root=(x, y, z + launch_dip(ctx, i)))
        _bird(actor, wings, feet, p, frame)
        if ctx.id == "05":
            _grain_kick(grains, i - ctx.contact, frame)
        if ctx.id in ("06", "07"):
            _grain_kick(grains, 20, frame)
            d = i - ctx.event("bite") if ctx.id == "06" else motion.CRACK + 20
            _feed(shells, kernel, release, p, d, frame)
        else:
            bounce = _hop((i - ctx.contact)/7) if ctx.id == "05" else 0.
            seed.location = Vector(motion.SEED) + Vector((0., 0., .018*bounce))
            seed.rotation_euler = (pi/2, .125*bounce, 0.)
            _key(seed, frame, "location", "rotation_euler")
