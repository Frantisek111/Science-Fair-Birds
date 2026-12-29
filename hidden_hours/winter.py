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
    halo = interval(cos_angle, .90, 1, -650, 0, "Warm air")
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


def _sunbreaks():
    """Thin, softly bounded pockets of sunlit haze in the back garden.

    The sheets run down the sun rays through two breaks in the canopy. Depth
    and defocus come from Cycles. Branches in front interrupt the light, and
    neither the foreground nor the reverse angle gets a wash of mist.
    """
    name = "Winter | Light in the orchard"
    mat = w.paint(name, "c4d2dd")
    winter_trees.camera_only(mat)
    nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
    nodes.clear()
    clear = nodes.new("ShaderNodeBsdfTransparent")
    light = nodes.new("ShaderNodeEmission")
    add = nodes.new("ShaderNodeAddShader")
    out = nodes.new("ShaderNodeOutputMaterial")
    clear.location, light.location, add.location = (-485, 210), (-485, 0), (-230, 160)
    link(clear.outputs[0], add.inputs[0])
    link(light.outputs[0], add.inputs[1])
    link(add.outputs[0], out.inputs["Surface"])
    geom = nodes.new("ShaderNodeNewGeometry")
    facing = nodes.new("ShaderNodeVectorMath")
    facing.operation = 'DOT_PRODUCT'
    fade = nodes.new("ShaderNodeMapRange")
    fade.inputs["From Min"].default_value = .29
    fade.inputs["From Max"].default_value = .91
    fade.clamp = True
    falloff = nodes.new("ShaderNodeAttribute")
    falloff.attribute_name = "Air density"
    weight = nodes.new("ShaderNodeMath")
    weight.operation = 'MULTIPLY'
    geom.location, facing.location, fade.location = (-1560, 250), (-1320, 250), (-1110, 250)
    falloff.location, weight.location = (-1100, -90), (-820, 40)
    link(geom.outputs["Incoming"], facing.inputs[0])
    link(facing.outputs["Value"], fade.inputs["Value"])
    link(fade.outputs["Result"], weight.inputs[0])
    link(falloff.outputs["Fac"], weight.inputs[1])
    link(weight.outputs[0], light.inputs["Strength"])
    verts, faces, density = [], [], []
    for offset, height, length, width, gain in ((0, 0, 16, 1.48, 1.),
                                                (-.55, 1.71, 13, .47, .54),
                                                (-7.15, -.4, 18, 2.2, .67)):
        for j in range(13):
            t = j/12
            for k in range(11):
                u = k/5-1
                v = width*u*(.68+.62*t)
                a = len(verts)
                verts.append((offset+v*.48, height+v, -t*length))
                density.append(gain*(1-u*u)**2*sin(pi*t)**1.35)
                if j and k:
                    faces.append((a-12, a-11, a, a-1))
    mist = w.mesh(name, verts, faces, name, pos=(-14.55, 24, 2.25))
    attr = mist.data.attributes.new(name="Air density", type='FLOAT', domain='POINT')
    attr.data.foreach_set("value", density)
    for ray in ("diffuse", "glossy", "transmission", "volume_scatter", "shadow"):
        setattr(mist, "visible_" + ray, False)
    return mist, facing.inputs[1], light.inputs["Color"]


def _daylight(ctx):
    w.group("Garden | Winter sunlight")
    direction, horizon, gradient, glow, disc = _atmosphere()
    data = w.bpy.data.lights.new("Winter | Low sun", 'SUN')
    data.angle = radians(3.35)
    sun = w.obj("Winter | Low sun", data, pos=(-6, 8, 11))
    mist, reverse, scatter = _sunbreaks()
    # Broad sky opening on the tracking side and a narrow, warm reflection in
    # the lens. Rectangles let the dark cap and glass keep a dark side.
    opening = w.light("Winter | Open snowfield", (-4.2, -7, 5.2), (-4, 0, 1.2),
                      0, 12, "c1dfff").data
    opening.shape, opening.size_y = 'RECTANGLE', 4.8
    edge = w.light("Winter | Light between trunks", (-5.1, -1.65, 2.85),
                   (1.84, 0, .91), 0, .94, "ffdbaf").data
    edge.shape, edge.size_y = 'RECTANGLE', 2.7
    # A distant, bright sky opening makes a small, moving corneal reflection.
    # The low strip of snow beyond the perch picks out the toes below the belly.
    window = w.light("Winter | High window", (2.65, -7.6, 6.7), (-3.7, 0, 1.6),
                     0, 3.2, "f3f8ff").data
    window.shape, window.size_y = 'RECTANGLE', 1.77
    rim = w.light("Winter | Snow bank beyond the rail", (-2.47, 1.32, 1.06),
                  (-.04, -.16, .055), 0, 1.76, "c1e0ff").data
    rim.shape, rim.size_y = 'RECTANGLE', .61
    if ctx.id in {"03", "04"}:
        # A patch of snow outside the frame reflects the early sunlight.
        # Its fixed position near the shaded branch lets the bird naturally
        # leave the reflection as the blue sky opens above the feeder.
        snow = w.light("Winter | Sunlit snow under the apple tree",
                       (-8.13, -4.17, 2.68), (-9.72, .19, 2.02),
                       58., 3.65, "fff4ea").data
        snow.shape, snow.size_y = 'RECTANGLE', 2.05

    frames = sorted({0, ctx.n-1, *range(0, ctx.n, 6), *ctx.cuts,
                     *(cut-1 for cut in ctx.cuts)})
    samples = [(i, max(0., min(1., ctx.day(i)))) for i in frames]
    steady = len({d for _, d in samples}) == 1
    for i, d in samples:
        high, late = sin(pi*d), d*d
        altitude = radians(7 + 24*high - 3*d)
        azimuth = radians(148 - 109*d)
        sun.rotation_euler = (pi/2 - altitude, 0, azimuth + pi/2)
        mist.rotation_euler = sun.rotation_euler
        direction.default_value = (cos(altitude)*cos(azimuth),
                                   cos(altitude)*sin(azimuth), sin(altitude))
        reverse.default_value = tuple(-c for c in direction.default_value)
        data.energy = 1.67 + 2.32*high**.58 + .4*late
        data.color = (1, .54 + .34*high - .19*late, .295 + .42*high - .17*late)
        scatter.default_value = (*(c*(.041-.014*high) for c in data.color), 1)
        opening.energy = 175 + 112*high - 55*late
        edge.energy = 42 + 15*high + 8*late
        edge.color = (1, .71 + .16*high - .22*late, .48 + .25*high - .23*late)
        window.energy = 266 + 156*high - 92*late
        rim.energy = 13 + 12*high - 5*late

        low = (.125 + .135*high + .05*late, .185 + .162*high - .065*late,
               .259 + .192*high - .133*late)
        zenith = (.037 + .073*high, .089 + .107*high - .026*late,
                  .185 + .185*high - .055*late)
        horizon.default_value = low
        gradient.default_value = tuple(z-h for z, h in zip(zenith, low))
        glow.default_value = tuple(c * (.48 - .21*high + .44*late) for c in data.color)
        disc.default_value = tuple(c * (4 + 2*high) for c in data.color)
        if steady:
            # Keep the world shader static through the approach and macro grip.
            break
        for owner, path in ((sun, "rotation_euler"), (mist, "rotation_euler"),
                            (data, "energy"), (data, "color"), (window, "energy"),
                            (opening, "energy"), (edge, "energy"), (edge, "color"),
                            (rim, "energy")):
            owner.keyframe_insert(data_path=path, frame=i + 1)
        for socket in (direction, horizon, gradient, glow, disc, reverse, scatter):
            socket.keyframe_insert(data_path="default_value", frame=i + 1)


def make(ctx, feeder_root):
    """Called once per exterior file, immediately after feeder.make()."""
    _daylight(ctx)
    frost.finishes()
    frost.feeder(feeder_root)
    winter_trees.garden(ctx, launch_dip)
    frost.weather(ctx, feeder_root, launch_dip)
