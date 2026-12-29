"""Capture. The bird brakes in the air as the feeder catches its image."""
from math import atan, cos, exp, pi, sin

from mathutils import Vector as V

import world
from timing import ACCENT, CAPTURE_LANDING, flight_time, tween


def fixture():
    """Keep the optical cue on the real lens and the light on the bird."""
    lens = world.scene.objects["Objective"]
    # The long axis of the new approach reaches beyond the old key light.
    world.light("Gap in canopy", (-6.2, -3.4, 4.9), (-5.1, 0, 1.7), 158, 3.1, "b6dbff")
    world.light("Long wing rim", (-5, 2.8, 3.7), (-5.6, 0, 1.9), 205, 2.1, "79caff")
    world.light("Perch bounce", (-2.85, -1.65, .04), (-1.6, 0, .85), 12, 1.8, "acd5fa")
    light = world.light("Exposure", (1.74, -.14, .97), (-1, 0, 1.4), 0, .51, "c4edff")
    # A small specular crescent and pin in front of the convex objective.
    # The rest of the picture stays at its night exposure.
    world.paint("Cold reflection", "d3f8ff", glow=6)
    arc = [(.092*cos(t*.18+.24), -.155, .092*sin(t*.18+.24)) for t in range(13)]
    line = world.strand("Shutter crescent", arc, .009, "Cold reflection", lens,
                        [.05 + .95*sin(i*pi/12) for i in range(13)])
    point = world.oval("Shutter glint", (.036, -.163, .032), (.04, .006, .033),
                       "Cold reflection", lens, n=20)
    for offset, strength in ((-4, 0), (-2, .14), (-1, .53), (0, 1), (1, .52), (4, 0)):
        frame = ACCENT + offset + 1
        size = max(.0001, strength)
        point.scale = (size, size, size)
        line.scale = (size, 1, size)
        light.data.energy = 44*strength
        for item, path in ((point, "scale"), (line, "scale"), (light.data, "energy")):
            item.keyframe_insert(data_path=path, frame=frame)


def _spread(b, time, flap, key):
    """Uncurl each foot from the ankle, then wrap the existing curved digits."""
    opened = tween(time, 44, 49.5, "softInOut") - tween(time, 53, 56, "softInOut")
    for ankle in b.feet:
        for toe in ankle.children:
            if toe.name.partition(".")[0] not in ("Toe", "Talon"):
                continue
            tip = toe.data.splines[0].bezier_points[-1].co
            direction = 1 if tip.x > 0 else -1
            toe.rotation_euler.y = -.64*opened*direction
            key(toe, "rotation_euler")

    # Progressive flex through the long primaries. Tip rotation trails the
    # shoulder. At contact this hands back the unmodified fold to the rig.
    flight = 1 - tween(time, 51, 56, "softInOut")
    for side, (_, wrist, fingers) in enumerate(b.wings):
        wrist.rotation_euler.y = (.12*sin(.57*time - .23*side) - .10*flap)*flight
        key(wrist, "rotation_euler")
        for i, vane in enumerate(fingers):
            u = i/(len(fingers)-1)
            # Share most of the bend. An independent twist on each finger
            # used to let a neighbouring tip cut across its tapered vane.
            vane.rotation_euler.x = (.060 + .018*u)*sin(.61*time - .23*u)*flight
            vane.rotation_euler.y = (.024 - .048*u)*flight*flap
            key(vane, "rotation_euler")
    b.tail.rotation_euler.y += .18*opened
    key(b.tail, "rotation_euler")


def fly(b, prop, f):
    """Bake a unique pose at fractional source time and move a real-time camera."""
    from shots import key, kernels, look, pose

    v = flight_time(f)
    b.root["Flight clock"] = v
    key(b.root, '["Flight clock"]')
    remaining = max(0, 56-v)
    # A brisk, shallow glide followed by reduced forward speed as the feet
    # reach out. The root and the grip both meet the rail at exactly zero.
    x = -remaining**2*(.148 + .0007*remaining)/(remaining + .70)
    y = .012*remaining*sin(.18*v)
    z = .086*remaining/(1+.0125*remaining)
    reach = tween(v, 45, 54.5, "softInOut")
    yaw = -.13*(1-reach)
    native = hasattr(b, "place")
    if native:
        # Enter a little toward the far end of the perch, then curve in.
        # The bill follows the tangent. The slope and its derivative vanish
        # at both ends, so the toes arrive square to the round bamboo.
        length, drift = 2.2, .46
        u = min(1., -x/length)
        y *= tween(-x, length, 2*length, "softInOut")
        y += drift*u**3*(10+u*(6*u-15))
        yaw = -atan(30*drift/length*(u*(1-u))**2)
    braking = tween(v, 43, 47, "softInOut")
    fold = tween(v, 57, 79, "softInOut")
    shock = max(0, 1-abs(v-59)/4)
    stroke = .91*cos(.71*(v-40))
    # A broad lifting stroke is still unfolding during the slow passage.
    flare = (.26 + 1.02*tween(v, 46, 50.8, "softInOut")
             - .37*tween(v, 51.2, 54.7, "softInOut"))
    flap = stroke*(1-braking) + braking*(flare + .14*tween(v, 55, 58, "softInOut"))
    bank = .17*sin(v*.33)*(1-braking) - .10*braking*(1-reach)
    pitch = -.31*braking + .34*fold + .21*shock
    nod = .22*tween(v, 71, 81)
    eye = pose(b, v, (x, y, z), yaw, flap, fold, bank, pitch, nod,
               -.14*braking*(1-reach) - .29*fold, .005, reach)
    if not native:
        _spread(b, v, flap, key)
    kernels(b, prop, v)

    # The camera keeps moving while the wing slows down. Include the glazed
    # lens at the accent, then arc towards the eye to see the primary tips.
    lead = 1 - tween(f, 22, 46, "softInOut")
    lens = tween(f, 36, 53, "softInOut") - tween(f, 57, 68, "softInOut")
    close = tween(f, 56, 71, "softInOut") - tween(f, 76, 84, "softInOut")
    arc = tween(f, 53, 79, "softInOut")
    settle = tween(f, CAPTURE_LANDING, 111, "softInOut")
    elapsed = max(0, f-CAPTURE_LANDING)
    kick = sin(.96*elapsed)*exp(-.23*elapsed)
    # Lift the framing in anticipation of a raised wing. Using the wingbeat
    # itself here would make the lens bob on every fast stroke.
    center = V((x-.22 + 1.12*lead + .79*lens - .14*settle,
                y, z+.85+.37*braking+.095*close-.45*settle+.105*kick))
    width = 6.18 + .88*lead + .38*lens - 1.58*close - 2*settle - .29*shock
    if world.scene.render.resolution_y > world.scene.render.resolution_x:
        width -= .46*close
    camera = V((x-.74-2.6*lens + 1.18*arc,
                y-7+.63*close, z+1.95-.64*close-.23*settle))
    if native:
        # From behind, the near wing covers the face on the shutter beat.
        # Stay level with the eye at the glint while keeping the front of
        # the feeder lens visible. Let the turn carry us into the wing fan.
        camera.x += 2.94*lens + 1.54*close
        camera.z += .32*close
    focus = eye.lerp(V((1.84, 0, .91)), .22*lens)
    look(camera, center, width, focus, roll=.035*lead-.042*close+.046*kick,
         stop=1.05+2.35*lens)
