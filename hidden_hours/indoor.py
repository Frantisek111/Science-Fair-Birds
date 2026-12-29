"""The observation desk, filmed from the observer's side of the table."""
import json
from math import exp

import bpy
from mathutils import Vector as V

import camera
import render
from camera import ease, key


_TAP = V((-.12, .235, .006))


def _hold(glass, ctx):
    """Do not rigidly attach a several-kilogram camera to a buzzing phone."""
    scene = bpy.context.scene
    trajectory = []
    for i in range(ctx.n):
        scene.frame_set(i+1)
        mat = glass.matrix_world
        trajectory.append((mat.translation.copy(), mat.to_quaternion()))
    smooth = []
    for i in range(ctx.n):
        position, total = V((0., 0., 0.)), 0.
        rot = trajectory[i][1]
        for j in range(-10, 11):
            point, angle = trajectory[max(0, min(ctx.n-1, i+j))]
            k = exp(-.5*(j/4.2)**2)
            total += k
            position += k*point
            rot = rot.slerp(angle, k/total)
        smooth.append((position/total, rot))
    scene.frame_set(1)
    return smooth


def _phone(cam, ctx, i, stage, trail):
    """Widen for pickup and push in again as the glass settles in the hand."""
    short = ctx.id == "10b"
    tap = ctx.event("tap")
    open_view = 0. if short else ease(i, tap-5, tap+13)
    held = 0. if short else ease(i, 43, tap-14)
    wide = 0. if short else ease(i, 25, 55)-ease(i, 68, tap-9)
    drift = ctx.u(i)
    width = 3.64-.66*drift+3.01*wide-.23*open_view
    lens = 68.-14.*wide+5.*open_view
    point, basis = trail[i]
    lateral = -.59-.32*wide+.184*open_view+.106*drift
    vertical = .36-.38*wide-.132*open_view
    aim = point+basis@V((lateral, vertical, .004))
    axis = V((.146-.117*held, -.641+.578*held, .92)).normalized()
    p = aim+basis@axis*(width*lens/36.)
    focus = stage.glass.matrix_world @ V((-.085+.085*open_view, .321, .005))
    key(cam, i, p, aim, focus, lens, 12.6+4.8*held, -.056+.048*held)


def _display(cam, ctx, i, stage, part, t):
    """Move from a raking perspective to square axes as the rows aggregate."""
    chart = ctx.id == "11"
    close = chart and part == 1
    u = .48*t+.52*ease(t, .01, .93)
    if close:
        width, dx, dy, lens = 5.17-.37*u, -.042+.044*u, .027-.025*u, 81.
    elif chart:
        width, dx, dy, lens = 5.47-.30*u, .201-.119*u, .091-.041*u, 73.
    elif ctx.id == "10d":
        width, dx, dy, lens = 5.21-.25*u, -.105+.07*u, .06-.018*u, 77.
    else:
        width, dx, dy, lens = 5.25-.38*u, -.129+.102*u, .072-.031*u, 78.
    # Leave space above the top bezel only during actual sung phrases.
    # Move the camera as a continuous track through short breaks in singing.
    active = max((ease(i, first-24, first-3)*(1-ease(i, stop+3, stop+26))
                  for first, stop in ctx.voice if stop > 0 and first < ctx.n), default=0.)
    width += (7.85-width)*active
    panel = stage.screen.matrix_world
    aim = panel @ V((-.29*active, .491*active, .006))
    axis = V((dx, dy, 1.)).normalized()
    p = aim+panel.to_quaternion() @ axis*(width*lens/36)
    focus = panel @ V((0., 0., .005))
    key(cam, i, p, aim, focus, lens, 10.1+2.6*active, .007*(1-u))


def _entry(cam, ctx, i, stage, trail):
    part, t = ctx.segment(i)
    if part == 0:
        # The left hand sets down the phone. Follow the attention across
        # the grain to the opposite hand rather than showing the operator.
        shift = ease(i, 16, 72)
        p = V((-.15+1.2*t, -10.73+1.43*t, 9.36-1.11*t))
        aim = V((-.78+.85*shift, .16+.22*shift, 1.14-.35*shift))
        focus = (stage.glass.matrix_world @ _TAP).lerp(
            stage.enter.matrix_world.translation, shift)
        key(cam, i, p, aim, focus, 41+6*t, 6.7+.8*t, -.017+.026*t)
    elif part == 1:
        press = i-ctx.event("key")
        center = stage.enter.matrix_world.translation.copy()
        # See the approaching index from above the knuckles. The original
        # low lens lost the entire vocal line behind the hand on its arc.
        p = V((2.12, -2.90, 4.60))
        aim = V((2.03, .82, .22))
        push = ease(press, -28, 0) * (1.-ease(press, 6, 32))
        key(cam, i, p, aim, center, 60+4*push, 14.8)
    else:
        _display(cam, ctx, i, stage, part, t)


def _take(ctx, stage):
    scene = bpy.context.scene
    cam = camera.place_camera(scene, ctx.label)
    trail = _hold(stage.glass, ctx) if ctx.id in ("08", "10b") else None
    for i in range(ctx.n):
        scene.frame_set(i+1)
        if ctx.id in ("08", "10b"):
            _phone(cam, ctx, i, stage, trail)
        elif ctx.id == "09":
            _entry(cam, ctx, i, stage, trail)
        else:
            _display(cam, ctx, i, stage, *ctx.segment(i))
    scene.frame_set(1)


def make(scene, ctx, photo):
    import gesture
    import interfaces
    import observatory
    import records

    image = bpy.data.images.load(str(photo), check_existing=False)
    if tuple(image.size) != (3840, 1608):
        raise ValueError("Use the clean, full-size 07 capture")
    image.name = "Eurasian robin | Photograph from 07"
    image.pack()
    image.use_fake_user = True
    from robin_cast import CREDIT
    note = bpy.data.texts.new("The Hidden Hours | Bird in feeder photograph")
    note.write(CREDIT)
    note.use_fake_user = True
    ctx.photo = image
    ctx.data = records.example()
    records.validate(ctx.data)
    if ctx.data.get("demonstration") is not True:
        raise ValueError("This cut uses clearly identified example records")
    scene["HH photo"] = image.name
    scene["HH photo hash"] = render.signature(photo)
    scene["HH observations"] = json.dumps(ctx.data, ensure_ascii=False)
    stage = observatory.make(ctx)
    interfaces.build(ctx, stage)
    if ctx.id == "11":
        import hours
        hours.build(ctx, stage.screen)
    gesture.animate(ctx, stage)
    ids = ("phone", "glass", "deck", "enter", "screen", "tap_tip", "key_tip",
           "capture", "alert", "record", "cursor")
    scene["HH desk"] = json.dumps({k: getattr(stage, k).name for k in ids
                                   if getattr(stage, k, None) is not None})
    _take(ctx, stage)
