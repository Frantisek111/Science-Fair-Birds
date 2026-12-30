"""Metric skin detail and knitted sleeves for the two Studio hands."""
from hashlib import sha256
from math import cos, exp, isclose, pi, sin, tau
from types import SimpleNamespace

import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree


MACRO = "skin/Image_skin_texture.jpg"
MACRO_SHA = "03947d566743beed2fe2357be32a1c3d195ab293d000c910d351e436daa17733"
FIELD = (.090, .060)  # Estimated full photograph in metres. See HUMAN.md.
WINDOW = (.49, .775, .245, .635)  # Left, right, top, bottom from the upper left.
RADIUS = .00024


def _photograph(ctx):
    path = ctx.asset(MACRO)
    if path.stat().st_size != 1040257 or sha256(path.read_bytes()).hexdigest() != MACRO_SHA:
        raise ValueError("Check the private skin photograph against SKIN-INTAKE.md")
    image = bpy.data.images.load(str(path), check_existing=False)
    if tuple(image.size) != (3693, 2462) or image.source != 'FILE' or image.packed_file:
        raise ValueError("Expected the linked 3693 by 2462 skin photograph")
    w, h = FIELD
    if (ctx.scene.unit_settings.scale_length != 1. or min(w, h, RADIUS) <= 0.
            or not isclose(w/h, image.size[0]/image.size[1])):
        raise ValueError("Skin projection requires metres and square source pixels")
    left, right, top, bottom = WINDOW
    # Keep the entire sampling footprint inside the inspected clean region.
    if not (.42 + RADIUS/w <= left < right <= .79 - RADIUS/w
            and .22 + RADIUS/h <= top < bottom <= .66 - RADIUS/h):
        raise ValueError("Skin samples would leave the inspected region")
    image.colorspace_settings.name = "sRGB"
    image["Credit"] = "Anonymous via Pixnio | Wikimedia Commons | CC0 1.0"
    image["Source"] = "https://commons.wikimedia.org/wiki/File:Image_skin_texture.jpg"
    image["SHA256"] = MACRO_SHA
    image["Estimated field in metres"] = list(FIELD)
    return image


class _Nodes:
    def __init__(self, tree):
        self.tree = tree
        self.rows = {}

    def node(self, kind, column):
        prefix = "Node" if kind in ("GroupInput", "GroupOutput") else "ShaderNode"
        n = self.tree.nodes.new(prefix + kind)
        n.location = (column*290, self.rows.get(column, 0))
        tall = kind in ("TexNoise", "TexImage", "Mapping", "MapRange")
        self.rows[column] = n.location.y - (530 if tall else 270)
        return n

    def feed(self, node, key, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, node.inputs[key])
        else:
            node.inputs[key].default_value = value

    def attr(self, name, output="Vector", column=-10):
        n = self.node("Attribute", column)
        n.attribute_name = name
        return n.outputs[output]

    def components(self, source, column=-9):
        n = self.node("SeparateXYZ", column)
        self.feed(n, 0, source)
        return tuple(n.outputs)

    def uv(self, u, v, column):
        n = self.node("CombineXYZ", column)
        self.feed(n, 0, u)
        self.feed(n, 1, v)
        return n.outputs[0]

    def noise(self, coord, frequency, column=-8):
        n = self.node("TexNoise", column)
        self.feed(n, "Vector", coord)
        self.feed(n, "Scale", frequency)
        self.feed(n, "Detail", 2.)
        self.feed(n, "Roughness", .56)
        return n.outputs["Fac"]

    def math(self, op, x, y, column):
        n = self.node("Math", column)
        n.operation = op
        self.feed(n, 0, x)
        if y is not None:
            self.feed(n, 1, y)
        return n.outputs[0]

    def scale_add(self, x, scale, base, column):
        n = self.node("Math", column)
        n.operation = 'MULTIPLY_ADD'
        for i, value in enumerate((x, scale, base)):
            self.feed(n, i, value)
        return n.outputs[0]

    def mix(self, a, b, weight, column, mode="MIX"):
        n = self.node("MixRGB", column)
        n.blend_type = mode
        for i, value in enumerate((weight, a, b)):
            self.feed(n, i, value)
        return n.outputs[0]

    def bump(self, height, distance, strength, column, normal=None):
        n = self.node("Bump", column)
        for k, v in (("Height", height), ("Distance", distance), ("Strength", strength)):
            self.feed(n, k, v)
        if normal is not None:
            self.feed(n, "Normal", normal)
        return n.outputs["Normal"]


class _Surface(_Nodes):
    def __init__(self, title, tint, roughness):
        mat = self.mat = bpy.data.materials.new(title)
        mat.use_nodes = True
        mat.diffuse_color = (*tint, 1.)
        super().__init__(mat.node_tree)
        self.tree.nodes.clear()
        self.bsdf = self.node("BsdfPrincipled", 0)
        self.feed(self.bsdf, "Base Color", mat.diffuse_color)
        self.feed(self.bsdf, "Roughness", roughness)
        self.feed(self.node("OutputMaterial", 1), "Surface", self.bsdf.outputs[0])


def _detail_group(image):
    """Five linear-light samples remove the mean and local linear gradients."""
    tree = bpy.data.node_groups.new("Skin | Local contrast in metres", 'ShaderNodeTree')
    tree.interface.new_socket(name="Metres", in_out='INPUT', socket_type='NodeSocketVector')
    tree.interface.new_socket(name="Signed detail", in_out='OUTPUT', socket_type='NodeSocketFloat')
    s = _Nodes(tree)
    m = s.math
    x, y, _ = s.components(s.node("GroupInput", -15).outputs["Metres"], -14)
    w, h = FIELD
    left, right, top, bottom = WINDOW
    u = m("PINGPONG", m("DIVIDE", x, w, -13), right-left, -12)
    v = m("PINGPONG", m("DIVIDE", y, h, -13), bottom-top, -12)
    uv = s.uv(m("ADD", u, left, -11), m("ADD", v, 1-bottom, -11), -10)

    def sample(du, dv):
        offset = s.node("VectorMath", -9)
        offset.operation = 'ADD'
        s.feed(offset, 0, uv)
        s.feed(offset, 1, (du/w, dv/h, 0.))
        tex = s.node("TexImage", -8)
        tex.image = image
        tex.extension = 'EXTEND'
        s.feed(tex, "Vector", offset.outputs[0])
        grey = s.node("RGBToBW", -7)
        s.feed(grey, 0, tex.outputs["Color"])
        return grey.outputs[0]

    centre = sample(0., 0.)
    across = m("ADD", sample(-RADIUS, 0.), sample(RADIUS, 0.), -6)
    along = m("ADD", sample(0., -RADIUS), sample(0., RADIUS), -6)
    average = m("MULTIPLY", m("ADD", across, along, -5), .25, -5)
    delta = m("SUBTRACT", centre, average, -4)
    local = m("DIVIDE", delta, m("ADD", average, .035, -4), -3)
    # Bound the signed response to +/-0.5 and attenuate high-contrast outliers.
    t = m("MULTIPLY", local, 6., -3)
    detail = m("DIVIDE", t, m("ADD", 1., m("MULTIPLY", t, t, -2), -2), -1)
    s.feed(s.node("GroupOutput", 0), "Signed detail", detail)
    return tree


def _project(s, side, rest, group):
    """Blend three planes using undeformed normals so flexion cannot move the map."""
    # Break up straight mirror boundaries with a low-frequency variation in
    # the projection only. The hand, anatomical creases and pad remain intact.
    warp = s.node("TexNoise", -17)
    s.feed(warp, "Vector", rest)
    s.feed(warp, "Scale", 34.)
    s.feed(warp, "Detail", 1.)
    shift = s.node("VectorMath", -16)
    shift.operation = 'MULTIPLY'
    s.feed(shift, 0, warp.outputs["Color"])
    s.feed(shift, 1, (.0026, .0026, .0026))
    coord = s.node("VectorMath", -15)
    coord.operation = 'ADD'
    s.feed(coord, 0, rest)
    s.feed(coord, 1, shift.outputs[0])
    x, y, z = s.components(coord.outputs[0], -14)
    weights = s.components(s.attr("Dermal planes", column=-14), -13)
    sign = 1. if side == "Left" else -1.
    planes = ((x, y, .21, "Palm and back"), (z, y, -.42, "Sides"), (x, z, .61, "Ends"))
    layers = []
    for i, (a, b, angle, label) in enumerate(planes):
        mapping = s.node("Mapping", -12)
        mapping.vector_type = 'POINT'
        s.feed(mapping, "Vector", s.uv(a, b, -13))
        s.feed(mapping, "Rotation", (0., 0., angle*sign))
        s.feed(mapping, "Location", (.008*sign + .011*i, .017*i + .005*sign, 0.))
        patch = s.node("Group", -11)
        patch.node_tree = group
        patch.label = label
        s.feed(patch, "Metres", mapping.outputs[0])
        layers.append(s.math("MULTIPLY", patch.outputs[0], weights[i], -10))
    return s.math("ADD", layers[0], s.math("ADD", layers[1], layers[2], -9), -8)


def _skin_regions(s, side, rest, phase, fold_mask):
    """Keep broad joint shading and pad response attached to the neutral sculpt."""
    m = s.math
    x, y, _ = s.components(rest, -16)

    def fade(source, start, end, label):
        ramp = s.node("MapRange", -15)
        ramp.label = label
        ramp.interpolation_type = 'SMOOTHSTEP'
        ramp.clamp = True
        s.feed(ramp, "Value", source)
        for key, value in (("From Min", start), ("From Max", end), ("To Min", 0.), ("To Max", 1.)):
            s.feed(ramp, key, value)
        return ramp.outputs["Result"]

    # Flexion also carries the wrist and palm lines. Fade in beyond those
    # lines and spread each finger crease over a wider patch of skin.
    finger = fade(y, .062, .094, "Palm to fingers")
    wave = m("COSINE", m("MULTIPLY", phase, pi, -14), None, -13)
    crest = m("ABSOLUTE", wave, None, -12)
    bend = m("MULTIPLY", m("POWER", crest, 8., -11), fold_mask, -10)
    bend = m("MULTIPLY", bend, finger, -9)
    shaft = m("SUBTRACT", finger, bend, -8)

    area = s.attr("Pressure area", "Fac")
    if side == "Left":
        # The single keyed maximum describes the paired pinch. In the
        # fitted wrist frame this ramp crosses the gap between the middle
        # and index tips. Leave the independently moving middle pad alone.
        pair = fade(x, .026, .036, "Left thumb and index")
        area = m("MULTIPLY", area, pair, -8)
    pressure = s.node("Value", -8)
    pressure.label = "Pad compression"
    pressure.outputs[0].default_value = 0.
    # Narrow the spatial mask while keeping the animated load linear.
    load = m("MULTIPLY", pressure.outputs[0], m("MULTIPLY", area, area, -7), -6)
    return bend, shaft, pressure.outputs[0], load


def complexion(side, group):
    s = _Surface(side + " | Capillaries and keratin", (.47, .223, .14), .49)
    m = s.math
    rest = s.attr("Dermal position", column=-18)
    detail = _project(s, side, rest, group)
    tone = s.attr("Circulation", "Color")
    phase, fold_mask, whorl = s.components(s.attr("Flexion", column=-16), -15)
    bend, shaft, pressure, load = _skin_regions(s, side, rest, phase, fold_mask)
    mottling = s.noise(rest, 91)
    pores = s.noise(rest, 2800)
    dry = s.noise(rest, 625)
    tint = s.mix((.72, .52, .47, 1.), (1.15, 1.28, 1.29, 1.), mottling, -5)
    tone = s.mix(tone, tint, .81, -4, "MULTIPLY")
    # Fine changes of pigment belong below the pore relief. Keep the spots
    # fixed to the rest mesh even as the web expands.
    flecks = m("SUBTRACT", s.noise(rest, 414), .665, -7)
    flecks = m("MULTIPLY", m("MAXIMUM", flecks, 0., -6), 1.32, -5)
    tone = s.mix(tone, (.19, .067, .031, 1.), flecks, -3)
    # Break the flanking creases into short uneven lengths. Keep the
    # principal crease slightly broader so it survives the room framing.
    warp = m("MULTIPLY", m("SUBTRACT", dry, .5, -7), .052, -6)
    wave = m("MULTIPLY", m("ADD", phase, warp, -5), pi, -4)
    spacing = m("ADD", .085, m("MULTIPLY", mottling, .29, -7), -6)
    lines = []
    branch = m("MULTIPLY", spacing, 1.48, -5)
    for angle, exponent in ((wave, 89.), (m("ADD", wave, spacing, -4), 214.),
                            (m("SUBTRACT", wave, branch, -4), 280.)):
        base = m("ABSOLUTE", m("COSINE", angle, None, -4), None, -3)
        lines.append(m("POWER", base, exponent, -3))
    echo = m("MAXIMUM", 0., m("SUBTRACT", dry, .13, -5), -4)
    broken = m("MAXIMUM", 0., m("SUBTRACT", mottling, .23, -5), -4)
    folds = m("ADD", lines[0], m("MULTIPLY", lines[1], echo, -3), -3)
    folds = m("ADD", folds, m("MULTIPLY", lines[2], broken, -3), -3)
    folds = m("MULTIPLY", folds, fold_mask, -2)
    tone = s.mix(tone, (.195, .064, .044, 1.), m("MULTIPLY", folds, .52, -2), -2)
    ridges = m("SINE", m("MULTIPLY", whorl, tau/.00048, -6), None, -5)
    # Resolve more of the signed photograph between joints. Centre the
    # synthetic pores before fading them to avoid embossing the mask itself.
    rough_patch = s.scale_add(mottling, .91, .52, -7)
    gain = s.scale_add(m("SUBTRACT", shaft, bend, -7), .24, 1., -6)
    photo = m("MULTIPLY", m("MULTIPLY", detail, rough_patch, -6), gain, -5)
    stipple = s.scale_add(bend, -.13, .19, -6)
    relief = s.scale_add(m("SUBTRACT", pores, .5, -6), stipple, photo, -4)
    ridges = m("MULTIPLY", ridges, s.attr("Ridge influence", "Fac"), -4)
    relief = s.scale_add(ridges, .095, relief, -3)
    relief = m("MULTIPLY", relief, s.scale_add(load, -.36, 1., -4), -3)
    micro = s.bump(relief, .000085, .62, -2)
    normal = s.bump(m("SUBTRACT", 1., folds, -2), .00034, .71, -1, micro)
    tone = s.mix(tone, (.64, .36, .235, 1.), m("MULTIPLY", load, .33, -2), -1)
    # Break up the long highlight along a phalanx. Let the raised skin
    # catch light across a bend, leaving the short furrows more diffuse.
    patch = s.scale_add(mottling, .24, -.12, -7)
    rough = s.scale_add(dry, .30, .34, -7)
    rough = s.scale_add(shaft, patch, rough, -6)
    rough = s.scale_add(bend, -.045, rough, -5)
    rough = s.scale_add(load, -.035, rough, -4)
    rough = s.scale_add(detail, -.10, rough, -3)
    rough = s.scale_add(m("MULTIPLY", folds, bend, -2), .065, rough, -1)
    s.bsdf.subsurface_method = 'RANDOM_WALK_SKIN'
    for key, value in (("Base Color", tone), ("Normal", normal), ("Roughness", rough),
                       ("IOR", 1.4), ("Subsurface Weight", .32),
                       ("Subsurface Scale", .00105), ("Subsurface Radius", (1., .48, .25))):
        s.feed(s.bsdf, key, value)
    return s.mat, pressure


def _nail_surface(title, tint, roughness):
    """Keep the physical zones editable with a continuous finish across their borders."""
    s = _Surface(title, tint, roughness)
    rough, scatter, contrast = s.components(s.attr("Nail finish"))
    grain = s.noise(s.attr("Nail grain"), 1.)
    # The grain breaks up the reflected strip along the plate. It is most
    # visible in colour where the pale free end leaves the nail bed.
    fibre = s.mix((.86, .84, .82, 1.), (1.14, 1.16, 1.18, 1.), grain, -6)
    tone = s.mix(s.attr("Nail bed", "Color"), fibre, contrast, -4, "MULTIPLY")
    variation = s.scale_add(grain, .18, -.09, -6)
    rough = s.math("ADD", rough, variation, -4)
    for key, value in (("Base Color", tone), ("Roughness", rough),
                       ("Normal", s.bump(grain, .000014, .26, -2)),
                       ("IOR", 1.44), ("Specular IOR Level", .36), ("Coat Weight", 0.),
                       ("Subsurface Scale", .00032), ("Subsurface Radius", (1., .61, .39)),
                       ("Subsurface Weight", scatter)):
        s.feed(s.bsdf, key, value)
    return s


def finishes(ctx):
    detail = _detail_group(_photograph(ctx))
    nail = _nail_surface("Observer | Rose nail bed", (.49, .224, .192), .39)
    edge = _nail_surface("Observer | Thin free edge", (.548, .384, .330), .47)
    fold = _nail_surface("Observer | Cuticle", (.39, .166, .126), .56)

    wool = _Surface("Observer | Moss grey merino", (.064, .084, .073), .83)
    m = wool.math
    yarn = wool.attr("Yarn metres")
    u, v, wear = wool.components(yarn)
    # Two columns of paired loops per 4 mm rib. Do not feed the wear mask
    # into the yarn coordinates, which would stretch the nap over the welt.
    warp = m("MULTIPLY", u, tau/.002, -8)
    weft = m("MULTIPLY", v, tau/.00165, -8)
    arc = m("MULTIPLY", m("COSINE", weft, None, -7), 1.12, -6)
    thread = m("COSINE", m("ADD", warp, arc, -6), None, -5)
    return_leg = m("COSINE", m("SUBTRACT", warp, arc, -6), None, -5)
    loops = m("MAXIMUM", thread, return_leg, -4)
    nap = wool.noise(wool.uv(u, v, -8), 2700, -7)
    height = m("ADD", m("MULTIPLY", loops, .37, -4), m("MULTIPLY", nap, .32, -4), -3)
    wool.feed(wool.bsdf, "Normal", wool.bump(height, .00024, .69, -1))
    dye = m("ADD", m("MULTIPLY", nap, .64, -4), wear, -3)
    dye = m("ADD", dye, m("MULTIPLY", loops, .19, -3), -2)
    wool.feed(wool.bsdf, "Base Color", wool.mix((.029, .042, .039, 1.),
                                               (.114, .14, .118, 1.), dye, -1))
    wool.feed(wool.bsdf, "Sheen Weight", .43)
    wool.feed(wool.bsdf, "Sheen Roughness", .81)
    return SimpleNamespace(nail=nail.mat, edge=edge.mat, cuticle=fold.mat, wool=wool.mat,
                           detail=detail)


def _mesh(name, points, faces):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    mesh.update()
    for face in mesh.polygons:
        face.use_smooth = True
    return mesh


def sleeve(rig, material):
    """Turned cuff, ribbing and loose cloth beyond it, bound to the forearm."""
    count = 192 if rig.hero else 96
    phase = .93 if rig.left else -.34
    # Return the underside into the sleeve and roll over the lip on a
    # semicircle. The edge remains rounded from either side of the wrist.
    rows = [(.034, .0245, .017, .0), (.022, .0245, .0175, .0)]
    for i in range(9):
        a = pi*i/8
        rows.append((.019 - .0035*sin(a), .028 - .0035*cos(a),
                     .021 - .0035*cos(a), .14*sin(a/2)**2))
    for i in range(13):
        t = i/12
        rows.append((.022 + .038*t, .031 + .002*t, .024 + .002*t, .04*(1 - t)))
    rows += [(.061, .034, .027, .08), (.062, .034, .027, .09),
             (.063, .0327, .0257, .0)]
    # Integrate the fold angle along the yarn so crests have real depth
    # without stretching the stitch interval across the slope.
    length, extra = .063, 0.
    for i in range(1, 103):
        t = i*.0032
        angle = .62*exp(-12*t)*sin(168*t + phase) + .21*sin(73*t - phase)
        length += .0032*cos(angle)
        extra += .0032*sin(angle)
        width = .034 + extra + .006*(1 - exp(-10*t))
        rows.append((length, width, width - .006, .0))

    verts, faces, arc = [], [], [0.]
    for i, (s, width, height, wear) in enumerate(rows):
        if i:
            ds, dr = s - rows[i-1][0], width - rows[i-1][1]
            arc.append(arc[-1] + (ds*ds + dr*dr)**.5)
        for j in range(count):
            a = tau*j/count
            welt = s < .063
            inner = max(0., -sin(a))**2
            rib = .00061*cos(48*a + sin(59*s + phase) + .21*sin(7*a)) if welt else 0.
            furrow = .00055*cos(7*a + sin(70*s + phase)) + .00033*cos(12*a - 65*s - phase)
            # Cloth bunches on the inner wrist. The two sleeves twist in
            # different directions beyond the turned edge.
            twist = sin(2*a + 18*s*rig.sign + phase)
            fold = rib + furrow*(.76 if welt else 1.8)
            fold += (.00078 if welt else .0016)*twist
            # Short folds gather on the flexor side of the cuff and die
            # into the sleeve. The axial ripple follows the entire return.
            bunch = inner*exp(-((s-.058)/.031)**2)
            fold += .0022*bunch*sin(222*s + 3*a + phase)
            lip = .0025*sin(2*a + phase) + .0013*cos(5*a + rig.sign)
            axis = rig.forearm * (s / -rig.forearm.y)
            point = axis + V(((width + fold)*cos(a), lip*exp(-((s-.018)/.037)**2)
                              + .0018*cos(3*a + phase) + .0013*rig.sign + .0016*twist,
                              (height + fold)*sin(a)))
            verts.append(point)
            if i:
                k, n = i*count + j, i*count + (j + 1) % count
                faces.append((k-count, n-count, n, k))
    cloth = _mesh(rig.side + " | Turned cuff", verts, faces)
    yarn = cloth.attributes.new("Yarn metres", "FLOAT_VECTOR", "CORNER")
    for face in cloth.polygons:
        j = face.index % count
        for loop in face.loop_indices:
            i, col = divmod(cloth.loops[loop].vertex_index, count)
            u = count if col == 0 and j == count-1 else col
            yarn.data[loop].vector = (.192*u/count, arc[i], rows[i][3])
    return rig.attach(cloth, "Forearm", (material,), 1)


def _nail_sample(index, phase, t, u, x, along):
    """Sample the neutral plate. Rows reach the end of the bed at 1 and the tip at 2."""
    def fade(value, low, high):
        a = min(1., max(0., (value-low)/(high-low)))
        return a*a*(3-2*a)

    # Metres in the distal bone frame. Let fine lines wander gently but
    # stay with the plate as the finger rolls over a key or the glass.
    grain = (x/.00040 + .12*sin(610*along + phase), along/.0038, phase)
    side = abs(u)
    fold = max(1-fade(t, .043, .115), fade(side, .74, .94))
    groove = exp(-((side-.79)/.072)**2)*(1-min(t, 1.)**4)
    groove += .70*exp(-((t-.079)/.028)**2)*(1-.32*side)

    # The pale base extends furthest on the thumb. Deeper at the sides,
    # the proximal fold hides most of it on the smaller fingers.
    extent = (.248, .202, .184, .142, .107)[index] - .21*u*u + .017*sin(phase+u)
    moon = 1-fade(t, extent-.047, extent+.047)
    wash = .58*sin(phase+2.3*u+3*t) + .27*sin(5.5*u-4*t+.64*phase) + .15*cos(phase)
    band = exp(-((t-.94-.011*sin(phase+3*u))/.047)**2)
    bed = (.490 + .021*wash + .037*moon + .012*band,
           .224 - .011*wash + .078*moon - .018*band,
           .192 - .009*wash + .076*moon - .015*band)

    # Vary the transition to keratin over the existing curved margin.
    # The two sides of the groove meet the same warm fold as the root.
    free = fade(t + .085*sin(phase+3.1*u), .94, 1.59)
    free *= .89 - .15*u*u + .06*sin(phase+2.4*u)
    ivory, skin = (.548, .384, .330), (.390, .166, .126)
    plate = tuple(a + free*(b-a) for a, b in zip(bed, ivory))
    tone = tuple(a + fold*(b-a) - shadow*groove
                 for a, b, shadow in zip(plate, skin, (.031, .021, .018)))
    finish = (.389 + .012*sin(phase) + .086*free + .147*fold + .025*groove,
              .34 - .14*free - .08*fold, (.18 + .62*free)*(1-.64*fold))
    return grain, (*tone, 1.), finish


def nails(rig, materials, surface):
    """Fit the bed to the actual neutral skin, then rigidly bind to each tip."""
    tree = BVHTree.FromPolygons([v.co for v in surface.vertices],
                                [p.vertices[:] for p in surface.polygons])
    for index, digit in enumerate(rig.digits):
        start, end = digit.joints[-2:]
        axis = (end - start).normalized()
        across = axis.cross(digit.up).normalized()
        normal = across.cross(axis)
        # Measure lateral room at the nail bed rather than matching every
        # nail to one ellipse. Both rays start on the internal centreline.
        center = start.lerp(end, .57)
        radii = [tree.ray_cast(center, across*sign, .015)[3] for sign in (-1, 1)]
        if None in radii:
            raise ValueError(f"{rig.side} {digit.name} nail bed is outside the skin")
        half = (.723, .705, .718, .693, .678)[index] * sum(radii)/2
        shift = (radii[1] - radii[0])/2
        length = (.884, .905, .901, .887, .871)[index] + .006*rig.sign
        skew = (.018, -.009, .012, -.014, .022)[index]*rig.sign
        margin = (.00077, .00070, .00066, .00061, .00053)[index]
        pts, faces, zones, samples = [], [], [], []
        phase = 1.71*(index+1) + .63*rig.sign
        steps = 24
        # The last three rows span a measured free margin. Let the very
        # end run back into the pad instead of projecting a dark shelf.
        rows = (0., .027, .050, .079, .13, .25, .46, .65, .81, .94, 1.)
        rows += (1.42, 1.82, 2.)
        for i, t in enumerate(rows):
            for j in range(steps + 1):
                u = 2*j/steps - 1
                base = .322 + .115*u*u + skew*u
                tip = length - .048*u*u - .066*u**6 - .52*skew*u
                width = margin*(1 - .28*u*u + .075*sin(4*u + index))/digit.lengths[2]
                along = base + (tip-width-base)*min(t, 1.) + width*max(t-1., 0.)
                progress = (along-base)/(tip-base)
                x = shift + u*half*(1 - .13*(1-progress)**3 - .13*progress**6)
                seed = start.lerp(end, along) + across*x
                hit = tree.ray_cast(seed + normal*.019, -normal, .033)[0]
                if hit is None:
                    # Near a very rounded corner, follow the nearest point
                    # on the same inspected skin instead of extending the bed.
                    hit = tree.find_nearest(seed + normal*.003, .005)[0]
                if hit is None or (hit - seed).length > .014:
                    raise ValueError(f"Check {rig.side} {digit.name} nail projection")
                height = .00012 + .00010*(1 - u*u)
                # A shallow lateral groove separates skin from the bed.
                # Curl both corners down and taper the side folds near the tip.
                side = .00019*exp(-((abs(u)-.92)/.065)**2)
                side -= .00012*exp(-((abs(u)-.79)/.072)**2)
                height += side*(1-progress**4)
                if i < 4:
                    height = (-.00021, .00025, .00020, .000042)[i]
                if t >= 1.:
                    height = .00016 - .00021*(t-1.)**2
                height -= .00029*u**10
                pts.append(hit + normal*height)
                samples.append(_nail_sample(index, phase, t, u, x, along*digit.lengths[2]))
                if i and j:
                    k = len(pts) - 1
                    faces.append((k-steps-2, k-steps-1, k, k-1))
                    zones.append(2 if i <= 3 or j <= 2 or j > steps-2 else 1 if t > 1. else 0)
        mesh = _mesh(rig.side + " | " + digit.name + " nail", pts, faces)
        grain = mesh.attributes.new("Nail grain", "FLOAT_VECTOR", "POINT")
        for item, (coord, _, _) in zip(grain.data, samples, strict=True):
            item.vector = coord
        bed = mesh.attributes.new("Nail bed", "FLOAT_COLOR", "POINT")
        for item, (_, tint, _) in zip(bed.data, samples, strict=True):
            item.color = tint
        finish = mesh.attributes.new("Nail finish", "FLOAT_VECTOR", "POINT")
        for item, (_, _, response) in zip(finish.data, samples, strict=True):
            item.vector = response
        obj = rig.attach(mesh, digit.bones[-1], (materials.nail, materials.edge, materials.cuticle), 1)
        for face, zone in zip(mesh.polygons, zones):
            face.material_index = zone
        wall = obj.modifiers.new("Free edge thickness", 'SOLIDIFY')
        wall.thickness = .00029
        wall.offset = -1.
        yield obj
