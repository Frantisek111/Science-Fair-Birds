"""Outdoor photography before and after the approach and landing."""
from math import cos, exp, pi, sin

import bpy
from mathutils import Vector as V

from camera import BRANCH, FROST, LENS, _eye, ease, key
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
        p, aim = _orbit(_HOUSE, .65-.46*u, 24.7-1.6*u,
                        5.6-3.85*u, 1.48-.65*u)
        key(cam, i, p, aim, _HOUSE.lerp(LENS, u), 54+3*u, 6.7, -.012*(1-u))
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


def paths(ctx, bird, prop):
    """Sample landmarks independently of camera transforms and focus pulls."""
    if ctx.id != "06":
        return None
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
        aim = target+V((-.17+.074*t, 0., .125+.035*lift))
        key(cam, i, p, aim, _SEED.lerp(bills[i], lift), 101+5*sin(pi*t),
            14.5+4.3*ease(d, -17, -2), -.018+.023*t)
    else:
        p = V((1.22-2.56*t, -6.25-2.47*t, 2.01+.36*t))
        focus = bills[i].lerp(eyes[i], ease(t, .01, .51))
        aim = bill.lerp(eye, .54)+V((-.154-.17*t, 0., -.08-.112*t))
        key(cam, i, p, aim, focus, 96-9*t, 10.7-2.3*t, .009*(1-t))


def record(cam, ctx, i, bird, _):
    part, t = ctx.segment(i)
    if part == 0:
        p, aim = _orbit(LENS, .76-.55*t, 3.04-1.46*t, .47-.39*t, .212*(1-t))
        key(cam, i, p, aim, LENS, 94+6*t, 17.6, -.025*(1-t))
        return
    # The physical front optic is the viewpoint. A quick focus correction
    # settles into a digital still. There is no flash or visible emitter.
    d = i-ctx.event("capture")
    lock = ease(d, -23, -4)
    p, aim = _SENSOR, V((0., .016, .80))
    focus = _eye(bird, p)
    focus = p.lerp(focus, 1.23-.23*ease(t, .035, .24))
    key(cam, i, p, aim, focus, 14.6+1.96*lock, 5.6+2.7*lock)


def visit(cam, ctx, i, bird, _):
    # Preserve the rail's place on screen between each change of sunlight.
    stage = {"10a": 0, "10c": 1, "10e": 2}[ctx.id]
    u = (stage+ctx.u(i))/3
    look = .58+.25*u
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
        p = V((-20., -25., 2.2)).lerp(V((-16., -20., 2.94)), drift)
        aim = V((-8.4, 2., 4.9)).lerp(V((-6.15, 2.4, 4.56)), drift)
        key(cam, i, p, aim, aim, 31.7+1.3*drift, 6.85)


CAMERAS = {"01": garden, "02": bamboo, "03": watch, "06": feed, "07": record,
           "10a": visit, "10c": visit, "10e": visit, "10f": dusk, "12": leave}
