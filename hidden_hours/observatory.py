"""A winter study. The devices share the same worktop in all five interiors."""
from math import cos, pi, radians, sin

import hardware
import world as w


_WOOD = "Study | Oiled walnut"
_WALL = "Study | Mineral plaster"
_FRAME = "Study | Midnight lacquer"
_BRASS = "Study | Aged brass"
_SHADE = "Study | Amber linen"
_STITCH = "Study | Flax thread"
_CORD = "Study | Braided cord"
_BULB = "Study | Opal glass"


def _walnut():
    """A wandering pith along local X. The same field runs through each cut."""
    wood = w.paint(_WOOD, "855338", rough=.48)
    tree = wood.node_tree
    shader = tree.nodes["Principled BSDF"]
    link = tree.links.new

    def node(kind, label, x, y):
        n = tree.nodes.new("ShaderNode" + kind)
        n.location, n.label = (x, y), label
        return n

    coord = node("TexCoord", "Timber axes", -2050, 100)
    offset = node("ObjectInfo", "Board", -2050, 510)
    origin = node("CombineXYZ", "Offset from heartwood", -1800, 510)
    link(offset.outputs["Random"], origin.inputs["Y"])
    origin.inputs["Z"].default_value = .73
    shift = node("VectorMath", "Centre", -1550, 420)
    shift.operation = 'ADD'
    link(coord.outputs["Object"], shift.inputs[0])
    link(origin.outputs[0], shift.inputs[1])

    def noise(label, scale, y):
        grain = node("VectorMath", label, -1550, y)
        grain.operation = 'MULTIPLY'
        grain.inputs[1].default_value = scale
        link(shift.outputs[0], grain.inputs[0])
        field = node("TexNoise", label, -1290, y)
        field.inputs["Scale"].default_value = 1.
        field.inputs["Detail"].default_value = 2.
        link(grain.outputs[0], field.inputs["Vector"])
        return field

    # Broad drift changes the arc of successive growth rings. Stretched
    # pores on the face become open cells on a cut perpendicular to X.
    drift = noise("Figure", (.29, .75, .81), 80)
    warp = node("VectorMath", "Wander", -1050, 350)
    warp.operation = 'SCALE'
    warp.inputs["Scale"].default_value = .21
    link(drift.outputs["Color"], warp.inputs[0])
    bent = node("VectorMath", "Growth centre", -825, 380)
    bent.operation = 'ADD'
    link(shift.outputs[0], bent.inputs[0])
    link(warp.outputs[0], bent.inputs[1])
    rings = node("TexWave", "End grain", -600, 410)
    rings.wave_type, rings.rings_direction = 'RINGS', 'X'
    rings.inputs["Scale"].default_value = 5.8
    rings.inputs["Distortion"].default_value = 1.4
    rings.inputs["Detail"].default_value = 2.
    link(bent.outputs[0], rings.inputs["Vector"])
    fibre = noise("Long grain", (.84, 19, 23), -300)
    pores = noise("Pores", (8, 92, 96), -710)
    normal = node("SeparateXYZ", "Cut angle", -1230, -1170)
    link(coord.outputs["Normal"], normal.inputs[0])
    ends = node("Math", "Exposed cells", -980, -1170)
    ends.operation = 'MULTIPLY'
    link(normal.outputs["X"], ends.inputs[0])
    link(normal.outputs["X"], ends.inputs[1])

    # Short latewood bands, rolling grain and the matte, darker end share
    # one relief map. The sheen breaks where the pores interrupt the oil.
    tone = fibre.outputs["Fac"]
    for j, (field, gain) in enumerate(((rings.outputs["Fac"], .29),
                                        (pores.outputs["Fac"], .67),
                                        (ends.outputs[0], .16))):
        mix = node("Math", "Surface density", -390 + j*210, -160-j*130)
        mix.operation = 'MULTIPLY_ADD'
        link(field, mix.inputs[0])
        mix.inputs[1].default_value = gain
        link(tone, mix.inputs[2])
        tone = mix.outputs[0]
    color = node("ValToRGB", "Walnut oil", 290, 420)
    ramp = color.color_ramp
    for stop, position, code in ((ramp.elements[0], .62, "a47850"),
                                 (ramp.elements[1], 1.365, "45291e")):
        stop.position = position/2
        stop.color = (*w.rgb(code), 1)
    ramp.elements.new(.50).color = (*w.rgb("805238"), 1)
    level = node("MapRange", "Density range", 70, 350)
    level.inputs["From Max"].default_value = 2.
    link(tone, level.inputs["Value"])
    link(level.outputs["Result"], color.inputs["Fac"])
    link(color.outputs["Color"], shader.inputs["Base Color"])
    polish = node("MapRange", "Pore roughness", 330, 10)
    polish.inputs["To Min"].default_value = .27
    polish.inputs["To Max"].default_value = .68
    link(level.outputs["Result"], polish.inputs["Value"])
    link(polish.outputs["Result"], shader.inputs["Roughness"])
    bump = node("Bump", "Vessels", 325, -370)
    bump.invert = True
    bump.inputs["Strength"].default_value = .20
    bump.inputs["Distance"].default_value = .0024
    link(tone, bump.inputs["Height"])
    link(bump.outputs["Normal"], shader.inputs["Normal"])
    shader.inputs["Coat Weight"].default_value = .115
    shader.inputs["Coat Roughness"].default_value = .42
    shader.location = (650, 200)
    tree.nodes["Material Output"].location = (980, 200)


def _linen():
    """Cross warp and weft on the cone, with an integral number of repeats."""
    mat = w.paint(_SHADE, "b8865b", rough=.86)
    tree = mat.node_tree
    new, link = tree.nodes.new, tree.links.new
    shader = tree.nodes["Principled BSDF"]
    coord, xyz = new("ShaderNodeTexCoord"), new("ShaderNodeSeparateXYZ")
    coord.location, xyz.location = (-1560, 30), (-1340, 30)
    link(coord.outputs["Object"], xyz.inputs[0])
    angle = new("ShaderNodeMath")
    angle.operation, angle.location = 'ARCTAN2', (-1140, 320)
    link(xyz.outputs["Y"], angle.inputs[0])
    link(xyz.outputs["X"], angle.inputs[1])
    cloth = new("ShaderNodeMath")
    cloth.operation, cloth.location = 'MULTIPLY', (-480, 90)
    for i, origin in enumerate((angle.outputs[0], xyz.outputs["Z"])):
        pitch, thread = new("ShaderNodeMath"), new("ShaderNodeMath")
        pitch.operation, thread.operation = 'MULTIPLY', 'SINE'
        pitch.location, thread.location = (-915, 310-i*330), (-700, 310-i*330)
        pitch.inputs[1].default_value = 240. if i == 0 else 261.
        link(origin, pitch.inputs[0])
        link(pitch.outputs[0], thread.inputs[0])
        link(thread.outputs[0], cloth.inputs[i])
    bump = new("ShaderNodeBump")
    bump.location = (-270, -200)
    bump.inputs["Strength"].default_value = .16
    bump.inputs["Distance"].default_value = .00135
    link(cloth.outputs[0], bump.inputs["Height"])
    link(bump.outputs[0], shader.inputs["Normal"])
    shader.inputs["Sheen Weight"].default_value = .34
    shader.inputs["Emission Color"].default_value = (*w.rgb("ffb473"), 1)
    # The centre of the shade faces the bulb. Light falls off towards both
    # turned hems. The area source beneath it supplies the cast shadow.
    distance = new("ShaderNodeMath")
    distance.operation, distance.location = 'SUBTRACT', (-1100, -480)
    distance.inputs[1].default_value = .805
    link(xyz.outputs["Z"], distance.inputs[0])
    falloff = new("ShaderNodeMath")
    falloff.operation, falloff.location = 'MULTIPLY', (-880, -480)
    link(distance.outputs[0], falloff.inputs[0])
    link(distance.outputs[0], falloff.inputs[1])
    glow = new("ShaderNodeMapRange")
    glow.location = (-645, -480)
    glow.inputs["From Max"].default_value = .72
    glow.inputs["To Min"].default_value = 1.
    glow.inputs["To Max"].default_value = .39
    link(falloff.outputs[0], glow.inputs["Value"])
    dimmer = new("ShaderNodeMath")
    dimmer.operation, dimmer.location = 'MULTIPLY', (-400, -610)
    dimmer.label = "Warm practical"
    link(glow.outputs[0], dimmer.inputs[0])
    link(dimmer.outputs[0], shader.inputs["Emission Strength"])
    return dimmer.inputs[1]


def _room():
    w.group("Study | Worktop and room")
    _walnut()
    w.paint(_WALL, "303c43", rough=.83, texture=5)
    w.paint(_FRAME, "242629", rough=.46)
    w.paint(_BRASS, "c4a471", metal=1, rough=.35, texture=25)
    w.paint(_STITCH, "e0b583", rough=.78)
    w.paint(_CORD, "27221e", rough=.73, texture=64)
    w.paint(_BULB, "ffe0b0", rough=.41, glow=2.6)

    # Edge-glued boards. Keep the entire phone on the second board. All
    # mating surfaces, including the little rubber feet, refer to Z zero.
    edges = (-3.9, -1.75, .95, 3.25, 6.60)
    for a, b in zip(edges, edges[1:]):
        w.box("Walnut board", (0, (a+b)/2, -.24), (17.4, b-a, .48), _WOOD, bevel=.012)
    for x in (-7.68, 7.68):
        for y in (-2.84, 5.56):
            w.box("Upright", (x, y, -5.79), (.67, .67, 10.62), _FRAME, bevel=.055)
        w.box("Side apron", (x, 1.36, -.91), (.43, 7.73, .86), _FRAME, bevel=.03)
    w.box("Long apron", (0, 5.56, -.91), (14.69, .43, .86), _WOOD, bevel=.026)
    w.box("Floor", (0, 0, -11.2), (36, 34, .2), _FRAME, bevel=0)
    w.box("Back wall", (0, 9.55, 1), (32, .30, 26), _WALL, bevel=0)
    w.box("Picture rail", (0, 9.33, 2.82), (28, .15, .12), _FRAME, bevel=.024)

    # A real aperture on the left. Both the light and its reflections pass
    # through the reveal and the two muntins, leaving the rear wall quiet.
    for y, z, depth, height in ((-6.75, 1., 13.5, 26.), (7.5, 1., 4.5, 26.),
                                (2.625, -5.25, 5.25, 13.5), (2.625, 11.6, 5.25, 4.8)):
        w.box("Window reveal", (-12., y, z), (.48, depth, height), _WALL, bevel=.015)
    w.box("Window sill", (-11.81, 2.625, 1.48), (1.13, 5.70, .16), _FRAME, bevel=.025)
    for y in (.07, 2.27, 5.18):
        w.box("Window stile", (-12, y, 5.35), (.22, .14, 7.7), _FRAME, bevel=.014)
    for z in (1.60, 6.42, 9.13):
        w.box("Window rail", (-12, 2.625, z), (.22, 5.25, .14), _FRAME, bevel=.014)
    w.box("Blind headrail", (-11.65, 2.625, 9.21), (.53, 5.33, .18), _FRAME, bevel=.014)
    for y in (.63, 4.62):
        w.box("Blind tape", (-11.62, y, 8.58), (.025, .108, 1.26), _CORD, bevel=.005)
    for j in range(5):
        slat = w.box("Upper blind", (-11.62, 2.625, 9.01-.255*j),
                     (.445, 5.17, .043), _FRAME, bevel=.008)
        slat.rotation_euler.y = radians(-26)


def _turned(name, pos, profile, material, closed=False, sides=56):
    rings = [[(r*cos(t), r*sin(t), z) for t in w.angles(sides)] for z, r in profile]
    return w.surface(name, rings, material, pos=pos, loop=closed)


def _stitch(pos):
    """Short thread arcs enter the two rolled hems. One curve for both rows."""
    thread = w.bpy.data.curves.new("Shade stitching", 'CURVE')
    thread.dimensions, thread.bevel_depth, thread.bevel_resolution = '3D', .0048, 1
    thread.materials.append(w.palette[_STITCH])
    for z, radius, count in ((.066, 1.147, 112), (1.596, .895, 87)):
        for j in range(count):
            arc = thread.splines.new('POLY')
            arc.points.add(4)
            for k, point in enumerate(arc.points):
                a = 2*pi*(j + .79*k/4)/count
                r = radius - .006 + .016*sin(pi*k/4)
                point.co = r*cos(a), r*sin(a), z, 1.
    w.obj("Two rows of flax stitches", thread, pos=pos)


def _lamp():
    w.group("Study | Reading lamp")
    emission = _linen()
    base = (5.38, 2.83, 0)
    _turned("Felt", base, ((0., .805), (.036, .827)), _CORD)
    _turned("Lamp foot", base, ((.029, .826), (.043, .88), (.075, .898),
                                (.157, .897), (.195, .863), (.215, .793),
                                (.224, .393), (.263, .242), (.284, .158)),
            _FRAME)
    _turned("Boss", base, ((.251, .195), (.262, .204), (.315, .204),
                           (.344, .118), (.414, .108), (.42, .094)), _BRASS)
    w.strand("Lamp cord", [(5.38, 3.664, .083), (5.44, 4.05, .033),
                           (5.60, 4.69, .033), (5.58, 5.52, .033),
                           (5.51, 5.82, .033), (5.50, 5.88, -.11)], .033, _CORD)
    _turned("Cable guide", (5.5, 5.88, 0), ((-.02, .129), (.006, .129),
            (.019, .115), (.019, .083), (.006, .077), (-.02, .077)), _FRAME, closed=True)
    _turned("Guide recess", (5.5, 5.88, 0), ((-.03, .082), (.003, .082)), _CORD)
    w.strand("Bent brass stem", [(5.38, 2.83, .39), (5.38, 2.83, 1.45),
                                 (5.27, 2.71, 1.94), (4.42, 1.895, 2.79),
                                 (4.32, 1.79, 3.29), (4.32, 1.79, 3.69)], .062, _BRASS)
    shade = (4.32, 1.79, 3.28)
    _turned("Ceramic socket", shade, ((.29, .129), (.32, .157), (.529, .154),
                                     (.551, .132)), _FRAME)
    w.oval("Frosted bulb", (4.32, 1.79, 4.084), (.332, .332, .432), _BULB, n=40)
    for angle in w.angles(3):
        x, y = cos(angle), sin(angle)
        w.strand("Shade support", [(4.32+.14*x, 1.79+.14*y, 3.70),
                                  (4.32+.49*x, 1.79+.49*y, 3.69),
                                  (4.32+1.14*x, 1.79+1.14*y, 3.309)], .016, _BRASS)
    _turned("Bound linen shade", shade,
            ((0., 1.130), (.006, 1.152), (.021, 1.16), (.036, 1.157),
             (.043, 1.149), (.086, 1.142), (.096, 1.135), (1.56, .894),
             (1.569, .898), (1.62, .89), (1.64, .891), (1.657, .884),
             (1.66, .872), (1.65, .859), (1.61, .865), (.043, 1.122), (.017, 1.116)),
            _SHADE, closed=True, sides=128)
    _stitch(shade)
    return emission


def _day(ctx, i):
    # The first visit straddles the cut between 08 and 09. Later interiors
    # pick up the window colour at the end of the preceding outdoor visit.
    if ctx.id == "10b":
        return .27
    if ctx.id == "10d":
        return .57
    if ctx.id == "11":
        return .96 + .04*ctx.u(i)
    return ctx.day(i)


def _light(ctx, linen):
    w.group("Study | Window and practical")
    world = w.bpy.data.worlds.new("Study | Blue shadow")
    world.color = (.009, .013, .021)
    world.use_nodes = True
    nodes = world.node_tree.nodes
    nodes.clear()
    sky_color = nodes.new("ShaderNodeBackground")
    sky_color.location = (-280, 0)
    sky_color.inputs["Color"].default_value = (*world.color, 1)
    world.node_tree.links.new(sky_color.outputs[0], nodes.new("ShaderNodeOutputWorld").inputs[0])
    w.scene.world = world

    # Light comes through the actual opening. The large source paints the
    # cool edge on the phone and the smaller one rakes across the grain.
    sky = w.light("Light from snow", (-12.44, 2.625, 5.35), (0, 2.625, 5.35),
                  0, 5.15, "bbdbff").data
    sky.shape, sky.size_y = 'RECTANGLE', 7.5
    sun = w.light("Winter sun", (-12.56, 3.2, 4.5), (0, 0, 0), 0, 1.17, "ffe9bd")
    lamp = w.light("Light under the shade", (4.32, 1.79, 3.225), (4.32, 1.79, 0),
                   0, 1.93, "ffca93").data
    bounce = w.light("Warm wall return", (-2.67, -4.43, 4.65), (-.93, 0, .57),
                     0, 5.55, "ffebd4").data
    bounce.shape, bounce.size_y = 'RECTANGLE', 1.76
    offsets = sorted({0, ctx.n-1, *range(0, ctx.n, 12)})
    samples = [(i, _day(ctx, i)) for i in offsets]
    steady = len({d for _, d in samples}) == 1
    for i, d in samples:
        high, late = sin(pi*d), d*d
        sky.energy = 247 + 947*high
        sky.color = (.37 + .28*high, .59 + .20*high, 1.)
        sun.location = (-12.56, 3.12 + 1.42*d, 2.47 + 4.26*high)
        sun.rotation_euler = (-sun.location).to_track_quat('-Z', 'Y').to_euler()
        sun.data.color = (1., .50 + .33*high - .19*late, .26 + .39*high - .14*late)
        sun.data.energy = 58 + 305*high
        lamp.energy = 138 - 48*high + 12*late
        bounce.energy = 79 + 32*high
        linen.default_value = .79 - .36*high + .15*late
        if steady:
            break
        for owner, prop in ((sky, "energy"), (sky, "color"), (sun, "location"),
                            (sun, "rotation_euler"), (sun.data, "color"), (sun.data, "energy"),
                            (lamp, "energy"), (bounce, "energy"), (linen, "default_value")):
            owner.keyframe_insert(data_path=prop, frame=i + 1)


def make(ctx):
    """Build the set once. Displays, gestures and camera follow in that order."""
    _room()
    _light(ctx, _lamp())
    stage = hardware.make(ctx)
    w.bpy.context.view_layer.update()
    return stage
