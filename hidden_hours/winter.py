"""Outdoor stage for The Hidden Hours. The camera and AgX settings belong to build."""
from math import cos, exp, pi, radians, sin

import frost
import winter_trees
import world as w


def launch_dip(ctx, i):
    """Signed Z motion shared with the perched bird. Exactly zero at release."""
    t = (i - ctx.event("launch")) * 24 / ctx.fps
    if t < -8 or t > 18:
        return 0.
    if t < -2:
        return -.018 * (1 - cos(pi * (t + 8) / 6))
    if t <= 0:
        return .036 * sin(pi * t / 4)
    return .041 * exp(-.23 * t) * sin(pi * t / 4.5)


def _atmosphere():
    """Direct sunlight casts shadows. This world supplies sky fill and reflections."""
    sky = w.bpy.data.worlds.new("Winter | Clear air above the orchard")
    w.scene.world = sky
    sky.use_nodes = True
    nodes, link = sky.node_tree.nodes, sky.node_tree.links.new
    nodes.clear()

    def node(kind, x, y, label):
        n = nodes.new("ShaderNode" + kind)
        n.location, n.label = (x, y), label
        return n

    def interval(socket, start, end, x, y, label):
        n = node("MapRange", x, y, label)
        n.inputs["From Min"].default_value = start
        n.inputs["From Max"].default_value = end
        n.clamp = True
        link(socket, n.inputs["Value"])
        return n.outputs["Result"]

    def scaled(socket, y, label):
        n = node("VectorMath", -170, y, label)
        n.operation = 'SCALE'
        link(socket, n.inputs["Scale"])
        return n

    # The world texture direction stays fixed as the camera travels through the trees.
    ray = node("TexCoord", -1100, 0, "Sky direction").outputs["Generated"]
    xyz = node("SeparateXYZ", -890, 250, "Height")
    link(ray, xyz.inputs[0])
    elevation = interval(xyz.outputs["Z"], -.045, .62, -650, 310, "Horizon to zenith")
    gradient = scaled(elevation, 310, "Change in skylight")
    sky_tint = node("VectorMath", 50, 310, "Horizon haze")
    sky_tint.operation = 'ADD'
    link(gradient.outputs[0], sky_tint.inputs[1])

    aim = node("VectorMath", -890, -140, "Sun direction")
    aim.operation = 'DOT_PRODUCT'
    link(ray, aim.inputs[0])
    cos_angle = aim.outputs["Value"]
    halo = interval(cos_angle, .82, 1, -650, 0, "Warm air")
    falloff = node("Math", -410, 0, "Soft aureole")
    falloff.operation = 'POWER'
    falloff.inputs[1].default_value = 4
    link(halo, falloff.inputs[0])
    warmth = scaled(falloff.outputs[0], 0, "Low sun glow")
    disc = scaled(interval(cos_angle, .999966, .999994, -650, -300, "Solar disc"),
                  -300, "Sun in reflections")
    color = sky_tint.outputs[0]
    for j, layer in enumerate((warmth, disc)):
        add = node("VectorMath", 265 + 205*j, 120, "Sky radiance")
        add.operation = 'ADD'
        link(color, add.inputs[0])
        link(layer.outputs[0], add.inputs[1])
        color = add.outputs[0]
    background = node("Background", 690, 120, "Open sky")
    link(color, background.inputs["Color"])
    link(background.outputs[0], node("OutputWorld", 920, 120, "Winter sky").inputs["Surface"])
    return (aim.inputs[1], sky_tint.inputs[0], gradient.inputs[0],
            warmth.inputs[0], disc.inputs[0])


def _daylight(ctx):
    w.group("Garden | Winter sunlight")
    direction, horizon, gradient, glow, disc = _atmosphere()
    data = w.bpy.data.lights.new("Winter | Low sun", 'SUN')
    data.angle = radians(2.4)
    sun = w.obj("Winter | Low sun", data, pos=(-6, 8, 11))
    # Broad sky opening on the tracking side and a narrow, warm reflection in
    # the lens. Rectangles let the dark cap and glass keep a dark side.
    opening = w.light("Winter | Open snowfield", (-4.2, -7, 5.2), (-4, 0, 1.2),
                      0, 12, "c1dfff").data
    opening.shape, opening.size_y = 'RECTANGLE', 4.8
    edge = w.light("Winter | Light between trunks", (-5.1, -1.65, 2.85),
                   (1.84, 0, .91), 0, .94, "ffdbaf").data
    edge.shape, edge.size_y = 'RECTANGLE', 2.7

    frames = sorted({0, ctx.n-1, *range(0, ctx.n, 6), *ctx.cuts,
                     *(cut-1 for cut in ctx.cuts)})
    samples = [(i, max(0., min(1., ctx.day(i)))) for i in frames]
    steady = len({d for _, d in samples}) == 1
    for i, d in samples:
        high, late = sin(pi*d), d*d
        altitude = radians(7 + 24*high - 3*d)
        azimuth = radians(148 - 109*d)
        sun.rotation_euler = (pi/2 - altitude, 0, azimuth + pi/2)
        direction.default_value = (cos(altitude)*cos(azimuth),
                                   cos(altitude)*sin(azimuth), sin(altitude))
        data.energy = 1.52 + 2.05*high**.58 + .4*late
        data.color = (1, .54 + .34*high - .19*late, .295 + .42*high - .17*late)
        opening.energy = 157 + 100*high - 44*late
        edge.energy = 42 + 15*high + 8*late
        edge.color = (1, .71 + .16*high - .22*late, .48 + .25*high - .23*late)

        low = (.26 + .20*high + .045*late, .36 + .20*high - .12*late,
               .49 + .19*high - .24*late)
        zenith = (.037 + .073*high, .089 + .107*high - .026*late,
                  .185 + .185*high - .055*late)
        horizon.default_value = low
        gradient.default_value = tuple(z-h for z, h in zip(zenith, low))
        glow.default_value = tuple(c * (.88 - .39*high + .48*late) for c in data.color)
        disc.default_value = tuple(c * (4 + 2*high) for c in data.color)
        if steady:
            # Keep the world shader static through the approach and macro grip.
            break
        for owner, path in ((sun, "rotation_euler"), (data, "energy"), (data, "color"),
                            (opening, "energy"), (edge, "energy"), (edge, "color")):
            owner.keyframe_insert(data_path=path, frame=i + 1)
        for socket in (direction, horizon, gradient, glow, disc):
            socket.keyframe_insert(data_path="default_value", frame=i + 1)


def make(ctx, feeder_root):
    """Called once per exterior file, immediately after feeder.make()."""
    _daylight(ctx)
    frost.finishes()
    frost.feeder(feeder_root)
    winter_trees.garden(ctx, launch_dip)
    frost.weather(ctx, feeder_root, launch_dip)
