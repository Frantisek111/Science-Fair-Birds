"""Outdoor photography before and after the approach and landing."""
from math import atan, cos, exp, pi, sin, tan

import bpy
from mathutils import Vector as V

from camera import ASPECT, BRANCH, FROST, LENS, _eye, ease, key
from kinematics import SEED


_HOUSE = V((1.86, 0, 1.99))
_SENSOR = LENS - V((.033, 0., 0.))
_SEED = V(SEED)


def _orbit(subject, yaw, radius, elevation, right):
    p = V(subject) + V((-radius*cos(yaw), -radius*sin(yaw), elevation))
    aim = V(subject) + V((-sin(yaw), cos(yaw), 0))*right
    return p, aim


def garden(cam, ctx, i, *unused):
    """Slip above the fork as the first crystals fall into the morning."""
    t = ctx.u(i)
    travel = .53*t+.47*ease(t, .11, .96)
    p = V((-20.65, -13.8, 5.12)).lerp(V((-8.75, -6.8, 3.8)), travel)
    p += V((-.52, .48, .81))*sin(pi*travel)
    point = FROST.lerp(_HOUSE, ease(t, .205, .45))
    aim = (FROST+V((.15, -.31, .035))).lerp(
        _HOUSE+V((-.93, 1.29, .12)), ease(t, .02, .512))
    key(cam, i, p, aim, point, 34-3*travel, 4.1+1.6*travel,
        -.035*(1-travel)**2)


def bamboo(cam, ctx, i, *unused):
    part, t = ctx.segment(i)
    if not part:
        u = .44*t+.56*ease(t, .02, 1)
        # Travel just inside both orchard forks after the opening. The
        # camera clears the second row before moving toward the lens.
        p, aim = _orbit(_HOUSE, .71-.31*u, 20.25-1.35*u,
                        4.52-3.08*u, 1.48-.65*u)
        key(cam, i, p, aim, _HOUSE.lerp(LENS, u), 44+3*u, 6.7, -.012*(1-u))
    else:
        # A tangential look across the acrylic bay, then the lens. Sliding
        # across the faceboard moves the bright window along the front glass.
        u = .27*t+.73*ease(t, 0, .94)
        p, aim = _orbit(LENS, .76-.57*u, 6.95-2.31*u,
                        1.24-1.12*u, .57-.38*u)
        key(cam, i, p, aim, V((1.93, -.95, 1.14)).lerp(LENS, u),
            74+10*t, 10.1+1.7*u, -.026+.026*u)


def watch(cam, ctx, i, bird, _):
    t = ctx.u(i)
    u = .65*t+.35*ease(t, .38, .90)
    yaw = -.083+.46*u
    p = BRANCH+V((sin(yaw)*16.42, -cos(yaw)*16.42, 2.67-1.12*u))
    aim = BRANCH+V((-.32+.15*u, -.029, .704+.051*u))
    key(cam, i, p, aim, _eye(bird, p), 100+20*u, 5.4+.8*u, -.009*(1-u))


def _smooth(points, i, radius=5):
    weights = [(j, exp(-.5*(j/(radius*.51))**2)) for j in range(-radius, radius+1)]
    return sum((points[max(0, min(len(points)-1, i+j))]*k for j, k in weights),
               V((0, 0, 0)))/sum(k for j, k in weights)


def _sensor_gate(ctx, bird):
    """Choose one field of view around the real toe, crown and wing extrema."""
    import numpy as np
    import robin

    scene = bpy.context.scene
    subjects = [o for o in bird.root.children_recursive
                if o.type in {"MESH", "CURVE"} and not o.hide_render]
    low, high, wide = float("inf"), -float("inf"), 0.
    for i in range(ctx.cuts[0], ctx.event("capture")+1):
        scene.frame_set(i+1)
        graph = bpy.context.evaluated_depsgraph_get()
        for obj in subjects:
            posed = obj.evaluated_get(graph)
            vertices = (robin.vertices(obj, graph) if obj.get("Imported robin")
                        else np.asarray([tuple(v) for v in posed.bound_box]))
            transform = np.asarray(posed.matrix_world)
            relative = vertices @ transform[:3, :3].T + transform[:3, 3] - np.asarray(_SENSOR)
            forward = -relative[:, 0]
            if forward.min() <= .016:
                raise ValueError("Check clearance between the robin and the sensor")
            slope = relative[:, 2]/forward
            low, high = min(low, float(slope.min())), max(high, float(slope.max()))
            wide = max(wide, float((abs(relative[:, 1])/forward).max()))
    # Bisect the angles, not the world heights. The head is closer to the
    # feeder than the grip. Holding one gate avoids chasing the eye or claws.
    tilt = .5*(atan(high)+atan(low))
    depth = cos(tilt)+min(low*sin(tilt), high*sin(tilt))
    slope = max(tan(.5*(atan(high)-atan(low)))/ASPECT, wide/depth)
    focal = min(16.56, .441*36./slope)
    aim = V((0., 0., _SENSOR.z+_SENSOR.x*tan(tilt)))
    print("Fixed sensor aim height and final lens", round(aim.z, 4), round(focal, 4))
    scene.frame_set(1)
    return aim, focal


def paths(ctx, bird, prop):
    """Sample landmarks independently of camera transforms and focus pulls."""
    if ctx.id == "07":
        return _sensor_gate(ctx, bird)
    if ctx.id != "06":
        return None
    # The dipping cheek occupies the entire upper-left opening at the
    # contact. Use the fixed tray-side gap for this complete macro angle.
    ctx.type_box = lambda i: (.675, .674, .939, .917) if ctx.segment(i)[0] == 1 else None
    scene = bpy.context.scene
    optics, grasp = [], []
    for i in range(ctx.n):
        scene.frame_set(i+1)
        optics.append(_eye(bird, V((1., -6., 1.45))))
        grasp.append(bird.bill.matrix_world.translation.copy())
    scene.frame_set(1)
    return optics, grasp


def feed(cam, ctx, i, bird, points):
    part, t = ctx.segment(i)
    eyes, bills = points
    eye = _smooth(eyes, i)
    bill = _smooth(bills, i, 3)
    d = i-ctx.event("bite")
    if part == 0:
        p = V((1.45-.83*t, -5.53+.96*t, 1.91-.28*t))
        aim = eye+V((-.102+.071*t, 0, -.048))
        key(cam, i, p, aim, eyes[i], 100+6*t, 12.5, .012-.016*t)
    elif part == 1:
        lift = ease(d, 1, 13)
        # Let the beak come into the seed's plane, then follow it upwards.
        target = _SEED.lerp(bill, lift)
        p = V((1.56-.62*t, -4.18+.36*t, 1.26+.54*lift))
        aim = target+V((-.17+.074*t, 0., .125-.162*lift))
        # Back out during the lift. The two fragments fall to separate
        # sides of the tray almost immediately after the beak closes.
        open_view = ease(d, 10, 36)
        p = p.lerp(V((.82, -10.56, 2.45)), open_view)
        center = V((.53, .42*eye.y, .034+.50*max(bill.z, eye.z)))
        aim = aim.lerp(center, open_view)
        focus = _SEED.lerp(bills[i], lift).lerp(eyes[i], .56*open_view)
        focal = (101+5*sin(pi*t))*(1-open_view)+84*open_view
        key(cam, i, p, aim, focus, focal, 14.5+4.3*ease(d, -17, -2)-5.*open_view,
            -.018+.023*t)
    else:
        p = V((1.22-2.56*t, -6.25-2.47*t, 2.01+.36*t))
        focus = bills[i].lerp(eyes[i], ease(t, .01, .51))
        aim = bill.lerp(eye, .54)+V((-.154-.17*t, 0., -.08-.112*t))
        key(cam, i, p, aim, focus, 96-9*t, 10.7-2.3*t, .009*(1-t))


def record(cam, ctx, i, bird, gate):
    part, t = ctx.segment(i)
    if part == 0:
        p, aim = _orbit(LENS, .76-.55*t, 3.04-1.46*t, .47-.39*t, .212*(1-t))
        key(cam, i, p, aim, LENS, 94+6*t, 17.6, -.025*(1-t))
        return
    # The physical front optic is the viewpoint. A quick focus correction
    # settles into a digital still. There is no flash or visible emitter.
    d = i-ctx.event("capture")
    lock = ease(d, -23, -4)
    p = _SENSOR
    aim, focal = gate
    focus = _eye(bird, p)
    focus = p.lerp(focus, 1.23-.23*ease(t, .035, .24))
    key(cam, i, p, aim, focus, focal*(.934+.066*lock), 5.6+2.7*lock)


def visit(cam, ctx, i, bird, _):
    # Preserve the rail's place on screen between each change of sunlight.
    stage = {"10a": 0, "10c": 1, "10e": 2}[ctx.id]
    u = (stage+ctx.u(i))/3
    look = .58+.25*u
    if ctx.id == "10e":
        # The afternoon idle faces forward for the whole clip. Move the
        # camera beyond the wing to see the eye in the amber side light.
        look = pi/2+.065+.118*ctx.u(i)
    p, aim = _orbit(V((-.08, 0., .734)), look, 14.37-1.27*u, 3.32-1.53*u,
                    .41-.24*u)
    key(cam, i, p, aim, _eye(bird, p), 73+7*u, 6.8+.65*u, -.012+.024*u)


def dusk(cam, ctx, i, *unused):
    t = ctx.u(i)
    p, aim = _orbit(_HOUSE, .83-.09*t, 21+4*t, 3.36-.61*t, 1.71+1.2*t)
    key(cam, i, p, aim, LENS.lerp(_HOUSE, t), 52-6*t, 6.6, -.01*t)


def leave(cam, ctx, i, bird, _):
    part, t = ctx.segment(i)
    if part == 0:
        d = i-ctx.event("depart")
        u = ease(d, -26, 72)
        v = ease(d, -8, 34)
        p = V((-5.4-2.4*t-6.1*u, -12.8-.86*t-5.22*u, 2.46-.61*t+2.30*u))
        aim = V((.19-.26*t, .07, .79))+V((-13.7*u, 5.1*u, 6.5*u))
        focus = _eye(bird, p)
        key(cam, i, p, aim, focus, 93-13*t-31*v, 6.2+1.7*v, -.01+.031*u)
    else:
        # The distant bird clears the upper-left edge, leaving warm sky and
        # one side of the feeder in the wide shot while the title resolves.
        drift = .54*t+.46*ease(t, 0, 1)
        # Clear the opening fork to the west and keep the last group of
        # buds below the title. Focus between the lettering and the garden.
        p = V((-10.56, -23.5, 5.5)).lerp(V((-8.46, -18.6, 5.6)), drift)
        aim = V((-5.38, 2., 5.46)).lerp(V((-4.36, 2.7, 4.6)), drift)
        key(cam, i, p, aim, p.lerp(aim, .81), 31.7+1.3*drift, 9.6)


CAMERAS = {"01": garden, "02": bamboo, "03": watch, "06": feed, "07": record,
           "10a": visit, "10c": visit, "10e": visit, "10f": dusk, "12": leave}
