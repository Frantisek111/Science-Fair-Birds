"""Move a physical scope camera through the exterior performances."""
from math import cos, exp, pi, sin

import bpy
from mathutils import Euler, Vector as V

import edit
import world as w


ASPECT = edit.SIZE[1]/edit.SIZE[0]
BRANCH = V((-10., .2, 1.30))
RAIL = V((0, 0, 0))
LENS = V((1.84, 0, .91))
PAD = V((0, -.164, 0))
FROST = V((-16.5, -10.65, 4.4))


def ease(t, a, b):
    return edit.smooth((t-a)/(b-a))


def place_camera(scene, label):
    w.group("Camera | "+label)
    optics = bpy.data.cameras.new("36 mm scope gate")
    optics.sensor_fit = "HORIZONTAL"
    optics.sensor_width = 36
    optics.clip_start = .016
    optics.clip_end = 750
    optics.dof.use_dof = True
    optics.dof.aperture_blades = 9
    optics.dof.aperture_ratio = 1.04
    cam = w.obj("Photography | "+label, optics)
    cam.rotation_mode = "QUATERNION"
    scene.camera = cam
    return cam


def key(cam, i, position, aim, focus, lens, aperture, roll=0):
    """Keep the focus perpendicular to the optical axis, even off centre."""
    position, aim, focus = V(position), V(aim), V(focus)
    axis = (aim-position).normalized()
    distance = (focus-position).dot(axis)
    if distance <= .02 or lens <= 0 or aperture <= 0:
        raise ValueError(f"Unusable lens or focus at {i}")
    cam.location = position
    rotation = axis.to_track_quat('-Z', 'Y') @ Euler((0, 0, roll)).to_quaternion()
    if cam.rotation_quaternion.dot(rotation) < 0:
        rotation.negate()
    cam.rotation_quaternion = rotation
    cam.data.lens = lens
    cam.data.dof.focus_distance = distance
    # The outdoor stage spans 15 Blender units per metre. Scale the model
    # aperture like the set while keeping the field of view independent.
    cam.data.dof.aperture_fstop = aperture/15
    cam["Physical f-stop"] = float(aperture)
    cam["Focus point"] = tuple(focus)
    for prop in ("location", "rotation_quaternion", '["Physical f-stop"]', '["Focus point"]'):
        cam.keyframe_insert(data_path=prop, frame=i+1)
    for prop in ("lens", "dof.focus_distance", "dof.aperture_fstop"):
        cam.data.keyframe_insert(data_path=prop, frame=i+1)


def _eye(actor, position):
    return min((eye.matrix_world.translation.copy() for eye in actor.eyes),
               key=lambda e: (position-e).length_squared)


def _carriage(ctx):
    """Translate the dolly on a smoothed path, independent of the shoulder beat."""
    from kinematics import pose

    positions = [V(pose(ctx, i).root) for i in range(ctx.n)]
    weights = [(j, exp(-.5*(j/3.2)**2)) for j in range(-9, 10)]
    total = sum(k for j, k in weights)
    return [sum((positions[max(0, min(i+j, ctx.n-1))]*k for j, k in weights),
                V((0, 0, 0))) / total for i in range(ctx.n)]


def _flight(cam, ctx, i, a, track):
    t = ctx.u(i)
    r = a.root.matrix_world.translation.copy()
    u = ease(t, .055, .79)
    brake = ease(t, .57, 1)
    # Come around the orange breast as the bird slows. Keep the two fans
    # distinct while limiting how much of the near reservoir crosses the gate.
    arc = -.114 + .550*u + .038*brake
    radius = 15.9 - .76*u - .85*brake
    p = track[i] + V((radius*sin(arc), -radius*cos(arc),
                      3.27 - 1.79*u + 1.55*brake))
    aim = r.lerp(track[i], .33) + V((.47-.71*u-.13*brake, .03, .83+.25*brake))
    focus = _eye(a, p)
    key(cam, i, p, aim, focus, 87+10*u+7*brake, 5.1+1.5*brake,
        -.014 + .039*sin(t*pi)**2)


def _landing(cam, ctx, i, a):
    part, t = ctx.segment(i)
    elapsed = i-ctx.contact
    rebound = (sin(elapsed*1.35)*exp(-.27*elapsed)) if elapsed > 0 else 0
    if part == 0:
        # A macro lens on the descending digits. Move along the perch
        # while focus transfers from the nearest pad to the curved grip.
        settle = ease(elapsed, -22, 5)
        pad = a.feet[0].matrix_world.translation.copy()
        focus = pad.lerp(PAD+V((.011, -.020, .002)), .9*settle)
        aim = pad.lerp(PAD, .62*settle) + V((-.114, .004, .061-.047*settle))
        p = aim+V((-1.46+.76*t, -2.94+.28*t, 1.06-.41*t+.017*rebound))
        key(cam, i, p, aim, focus, 101+8*t, 13.5+5.5*settle,
            .034-.056*t+.012*rebound)
    else:
        # Allow a full body recovery before moving to the seed. The optical
        # centre stays almost still while the head and chest settle.
        p = V((.84-3.38*t, -13.1+.71*t, 3.12-.85*t))
        aim = V((-.46+.22*t, 0, .87+.045*t))
        key(cam, i, p, aim, _eye(a, p), 88+14*t, 6.3, -.011*(1-t))


def _extent(cam, objects):
    """Measure all visible flight tips on both axes at the actual depth."""
    view = cam.matrix_basis.inverted()
    extent = 0.
    graph = None
    for obj in objects:
        if obj.hide_render:
            continue
        if obj.get("Imported robin"):
            # A feather card can point far outside its rest-pose bounds.
            # Project the skinned mesh itself in the current evaluated pose.
            import robin
            if graph is None:
                graph = bpy.context.evaluated_depsgraph_get()
            extent = max(extent, robin.projected_extent(obj, view, ASPECT, graph))
            continue
        local = view @ obj.matrix_world
        for corner in obj.bound_box:
            x, y, z = local @ V(corner)
            if z >= -.016:
                raise ValueError("Flight subject crosses the camera")
            extent = max(extent, abs(x)/(-z), abs(y)/(-z*ASPECT))
    return extent


def _soft_fit(ctx, cam, planned):
    """Protect the whole flight without zooming in and out on every beat."""
    for i, (focal, _) in planned.items():
        group = ctx.segment(i)[0]
        # A long envelope spans multiple beats. A per-pose focal adjustment
        # otherwise zooms in during every upstroke and pulses at normal speed.
        factor = max(1+(ratio-1)*exp(-((i-j)/30)**2)
                     for j, (_, ratio) in planned.items()
                     if ctx.segment(j)[0] == group)
        cam.data.lens = focal/factor
        cam.data.keyframe_insert(data_path="lens", frame=i+1)
    if planned:
        print("Scope adjustment", ctx.id, len(planned), round(max(d[1] for d in planned.values()), 4))


def full_bird(ctx, i):
    return (ctx.id in {"03", "04", "10a", "10c", "10e"}
            or (ctx.id == "05" and i >= ctx.cuts[0])
            or (ctx.id == "12" and i < ctx.cuts[0]))


def build(ctx, actor, prop):
    """Bake the camera after every animated object has finished keying."""
    import outdoor
    scene = bpy.context.scene
    cam = place_camera(scene, ctx.label)
    subjects = [] if not actor else [item for item in actor.root.children_recursive
                                     if item.type in {"MESH", "CURVE"}]
    planned = {}
    track = _carriage(ctx) if ctx.id == "04" else outdoor.paths(ctx, actor, prop)
    for i in range(ctx.n):
        scene.frame_set(i+1)
        if ctx.id == "04":
            _flight(cam, ctx, i, actor, track)
        elif ctx.id == "05":
            _landing(cam, ctx, i, actor)
        else:
            outdoor.CAMERAS[ctx.id](cam, ctx, i, actor, track)
        if full_bird(ctx, i):
            ratio = _extent(cam, subjects)*cam.data.lens/(36*.446)
            planned[i] = cam.data.lens, max(1., ratio)
    _soft_fit(ctx, cam, planned)
    scene.frame_set(1)
    return cam
