"""V11 product finishes. UV distances are metres on a one-metre veneer sheet."""
from math import atan2, pi
from random import Random

import bpy

from .contract import RAIL_RADIUS


MAPS = {
    "diff": ("bamboo_veneer/bamboo_veneer_diff_8k.jpg", 8192, "sRGB"),
    "rough": ("bamboo_veneer/bamboo_veneer_rough_4k.jpg", 4096, "Non-Color"),
    "nor_gl": ("bamboo_veneer/bamboo_veneer_nor_gl_4k.jpg", 4096, "Non-Color"),
}
UV = "Veneer · metres"
ACRYLIC_UV = "Slide · metres"
PLY = "Bamboo stock · metres"
CORE = .0048


def _maps(ctx):
    paths = {key: ctx.asset(spec[0]) for key, spec in MAPS.items()}
    images = {}
    for key, path in paths.items():
        _, pixels, space = MAPS[key]
        image = bpy.data.images.load(str(path), check_existing=True)
        if tuple(image.size) != (pixels, pixels):
            raise ValueError(f"{path.name}: expected {pixels} square, got {tuple(image.size)}")
        image.colorspace_settings.name = space
        images[key] = image
    return images


def grain_uv(mesh, axis, board, radius=None):
    """The received grain runs along U. Place the rail's UV seam underneath."""
    rng = Random(board)
    offset = rng.uniform(.19, .81), rng.uniform(.19, .81)
    layer = mesh.uv_layers.new(name=UV)
    coords = []
    for face in mesh.polygons:
        normal = max(range(3), key=lambda k: abs(face.normal[k]))
        cross = [k for k in range(3) if k != axis]
        if normal == axis:
            # The ends need an exposed transverse cut, including inside the bores.
            face.material_index = 1
            u, v = cross
        else:
            u, v = axis, 3 - normal - axis
        # Keep a right-handed tangent space on opposite faces of the same cut.
        direction = 1 if face.normal[normal] > 0 else -1
        if v != (u+1) % 3:
            direction = -direction
        for index in face.vertices:
            p = mesh.vertices[index].co
            s, t = p[u], direction*p[v]
            if radius is not None and normal != axis:
                angle = atan2(p.x, p.z)
                if angle * face.normal.x < 0 and abs(angle) > pi * .99:
                    angle += 2 * pi if angle < 0 else -2 * pi
                t = -angle * radius
            coords.extend((s + offset[0], t + offset[1]))
    layer.uv.foreach_set("vector", coords)


def layup(mesh, grain, through, key):
    """Local length, width and signed depth through a three-ply panel."""
    if grain == through or {grain, through} - {0, 1, 2}:
        raise ValueError(f"Check the axes of {mesh.name}")
    width = 3-grain-through
    rng = Random("Stock " + key)
    u, v = rng.uniform(.2, .8), rng.uniform(.2, .8)
    layer = mesh.attributes.new(PLY, 'FLOAT_VECTOR', 'POINT')
    coords = []
    for vert in mesh.vertices:
        p = vert.co
        coords.extend((p[grain]+u, p[width]+v, p[through]))
    layer.data.foreach_set("vector", coords)
    mesh["core_m"] = CORE
    mesh["thickness_axis"] = through


def slide_uv(mesh, side):
    """Run wiping marks down the sheet, offset between the two separate slides."""
    layer = mesh.uv_layers.new(name=ACRYLIC_UV)
    coords = []
    for loop in mesh.loops:
        p = mesh.vertices[loop.vertex_index].co
        coords.extend((p.z+.27, p.y+.5+side*.135))
    layer.uv.foreach_set("vector", coords)


def _node(tree, kind, x, y, label=""):
    node = tree.nodes.new("ShaderNode" + kind)
    node.location = (x, y)
    node.label = label
    return node


def _surface(name, colour, rough, metal=0):
    mat = bpy.data.materials.new("Bamboo | " + name)
    if mat.node_tree is None:
        mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    bsdf = _node(tree, "BsdfPrincipled", 0, 0)
    mat.diffuse_color = (*colour, 1)
    bsdf.inputs["Base Color"].default_value = mat.diffuse_color
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    output = _node(tree, "OutputMaterial", 660, 0)
    tree.links.new(bsdf.outputs[0], output.inputs["Surface"])
    return mat, bsdf, output


def _noise(tree, vector, scale, x, y):
    noise = _node(tree, "TexNoise", x, y)
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 2.4
    noise.inputs["Roughness"].default_value = .58
    tree.links.new(vector, noise.inputs["Vector"])
    return noise.outputs["Fac"]


def _ramp(tree, signal, start, end, x, y):
    ramp = _node(tree, "ValToRGB", x, y)
    for stop, level, colour in zip(ramp.color_ramp.elements, (.24, .76), (start, end)):
        stop.position = level
        stop.color = (*colour, 1)
    tree.links.new(signal, ramp.inputs["Fac"])
    return ramp.outputs["Color"]


def _relief(bsdf, signal, depth, strength, normal=None):
    tree = bsdf.id_data
    bump = _node(tree, "Bump", -260, -510)
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = depth
    tree.links.new(signal, bump.inputs["Height"])
    if normal is not None:
        tree.links.new(normal, bump.inputs["Normal"])
    tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])


def _range(tree, signal, limits, target, x, y, label="", *, smooth=False):
    remap = _node(tree, "MapRange", x, y, label)
    if smooth:
        remap.interpolation_type = 'SMOOTHSTEP'
    remap.clamp = True
    for key, v in zip(("From Min", "From Max", "To Min", "To Max"), (*limits, *target)):
        remap.inputs[key].default_value = v
    tree.links.new(signal, remap.inputs["Value"])
    return remap.outputs["Result"]


def _combine(tree, op, first, second, x, y):
    node = _node(tree, "Math", x, y)
    node.operation = op
    tree.links.new(first, node.inputs[0])
    if isinstance(second, (int, float)):
        node.inputs[1].default_value = second
    else:
        tree.links.new(second, node.inputs[1])
    return node.outputs[0]


def _scuffs(tree, uv, angle):
    """Fine interrupted scratches, in the coordinates of the cut or slide."""
    rotate = _node(tree, "VectorRotate", -1570, -1040, "Handling direction")
    rotate.rotation_type = 'Z_AXIS'
    rotate.inputs["Angle"].default_value = angle
    tree.links.new(uv, rotate.inputs["Vector"])
    scale = _node(tree, "VectorMath", -1340, -1030)
    scale.operation = 'MULTIPLY'
    scale.inputs[1].default_value = (115, 5380, 1)
    tree.links.new(rotate.outputs[0], scale.inputs[0])
    lines = _noise(tree, scale.outputs[0], 1, -1130, -1030)
    return _range(tree, lines, (.675, .805), (0., 1.), -890, -1030)


def _end_grain(tree, uv):
    """Original strip stock for the plain boards and black stain."""
    pores = _node(tree, "TexVoronoi", -1560, -662, "Exposed bundles")
    pores.voronoi_dimensions = '2D'
    pores.inputs["Scale"].default_value = 1210
    tree.links.new(uv, pores.inputs["Vector"])
    field = _range(tree, pores.outputs["Distance"], (.075, .246), (.10, .93), -1310, -669)
    xy = _node(tree, "SeparateXYZ", -1580, -1137)
    tree.links.new(uv, xy.inputs[0])
    cuts = _combine(tree, 'MULTIPLY', xy.outputs[0], 2/.0036, -1340, -1120)
    distance = _combine(tree, 'PINGPONG', cuts, 1., -1140, -1120)
    seam = _range(tree, distance, (.006, .054), (.32, 1.), -947, -1080)
    return _combine(tree, 'MULTIPLY', field, seam, -714, -715)


def _stock_field(tree, point, rates, x, y, label):
    scale = _node(tree, "VectorMath", x, y, label)
    scale.operation = 'MULTIPLY'
    scale.inputs[1].default_value = rates
    tree.links.new(point, scale.inputs[0])
    return scale.outputs[0]


def _sawn_fibres(tree, stock, *, core=False):
    """Local XZ on the dowel. Panel skins follow length, the core follows width."""
    link = tree.links.new
    if stock is None:
        point = _node(tree, "TexCoord", -4240, -850, "Dowel metres").outputs["Object"]
    elif core:
        point = stock
    else:
        axes = _node(tree, "SeparateXYZ", -4480, -850, "Length, width, thickness")
        link(stock, axes.inputs[0])
        skin = _node(tree, "CombineXYZ", -4230, -850, "Through the outer ply")
        for i, key in enumerate(("Y", "X", "Z")):
            link(axes.outputs[key], skin.inputs[i])
        point = skin.outputs[0]
    # Follow the same slow variation that bends the bundles. Leave patches
    # of lighter tissue between dense groups, even on a transverse cut.
    y = 3670 if core else -690
    depth, drift = _bundle_field(tree, point, y)
    tissue = _range(tree, drift, (.31, .69), (.09, 0.), -1450, y-410, "Pale tissue")
    limits = (.55, .02) if core else (.70, .15)
    grain = _range(tree, depth, (0., 1.72), limits, -1450, y, "Sanded fibres")
    return _combine(tree, 'ADD', grain, tissue, -1190, y)


def _cross_ply(tree, point, colour, gloss, fibre):
    """Read the very same core through a nick, a bore or a straight edge."""
    link = tree.links.new
    coords = _node(tree, "SeparateXYZ", -2710, 1870, "Stock section")
    link(point, coords.inputs[0])
    depth = _node(tree, "Math", -2480, 1870, "Distance to midplane")
    depth.operation = 'ABSOLUTE'
    link(coords.outputs["Z"], depth.inputs[0])
    half = CORE/2
    core = _range(tree, depth.outputs[0], (half-.00007, half+.00007),
                  (1., 0.), -2220, 1870, "Bond line", smooth=True)

    # Unequal strips run across the panel. Keep their colour boundaries
    # nearly square, with a little runout across the full width of a piece.
    strips = _stock_field(tree, point, (1., .009, .021), -2710, 1470, "Cross strips")
    joints = _node(tree, "TexVoronoi", -2450, 1470, "Strip ends")
    joints.inputs["Scale"].default_value = 67.
    joints.inputs["Detail"].default_value = 0.
    joints.inputs["Randomness"].default_value = .73
    link(strips, joints.inputs["Vector"])
    split = _node(tree, "SeparateXYZ", -2190, 1440)
    link(joints.outputs["Color"], split.inputs[0])
    piece = _combine(tree, 'MULTIPLY', split.outputs["X"], .12, -1920, 1460)

    # The second stock coordinate is width. On the cheek this runs up Z,
    # exposing long fibres on the front and their ends across the top.
    # Reserve room below the colour ramp's .76 ceiling even on pale strips.
    grain = _sawn_fibres(tree, point, core=True)
    tone = _combine(tree, 'ADD', piece, grain, -960, 1810)
    cut_colour = _ramp(tree, tone, (.134, .078, .042), (.407, .291, .178), -700, 1690)
    cut_rough = _range(tree, grain, (.02, .64), (.756, .446), -700, 1210, "Open pores")

    def mix(skin, cross, y, label):
        blend = _node(tree, "MixRGB", -105, y, label)
        link(core, blend.inputs[0])
        link(skin, blend.inputs[1])
        link(cross, blend.inputs[2])
        return blend.outputs[0]

    return (mix(colour, cut_colour, 1440, "Face and core"),
            mix(gloss, cut_rough, 1150, "Sanded edge"),
            mix(fibre, grain, 860, "Through the ply"), core)


def _veneer(images, name, tint, low, high, *, end=False, layered=False, turned=False):
    mat, bsdf, _ = _surface(name, tint, low)
    tree = mat.node_tree
    link = tree.links.new
    uv = _node(tree, "UVMap", -1500, 80, "1 UV unit = 1 metre")
    uv.uv_map = UV
    maps = {}
    for key, y in (("diff", 600), ("rough", 250), ("nor_gl", -100)):
        tex = _node(tree, "TexImage", -1080, y, key)
        tex.image = images[key]
        link(uv.outputs[0], tex.inputs["Vector"])
        maps[key] = tex.outputs["Color"]

    point = None
    if layered:
        stock = _node(tree, "Attribute", -4790, 1470, "Panel coordinates")
        stock.attribute_name = PLY
        point = stock.outputs["Vector"]
    sawn = end and (layered or turned)
    if end:
        shade = .52 if sawn else .36
        fibre = _sawn_fibres(tree, point) if sawn else _end_grain(tree, uv.outputs[0])
        # Retain low-contrast variation in the real stock, suppress long streaks.
        cross = _node(tree, "MixRGB", -802, 386, "Transverse cut")
        cross.inputs[0].default_value = .69
        link(maps["diff"], cross.inputs[1])
        cross.inputs[2].default_value = (.58, .376, .232, 1.)
        maps["diff"] = cross.outputs[0]
    else:
        shade = .57 if layered else .75
        path = _stock_field(tree, uv.outputs[0], (86, 3150, 1), -1280, -580, "Long fibres")
        fibre = _noise(tree, path, 1, -1010, -590)
    if layered:
        # Carry the broad figure over the arris at lower contrast on a cut.
        path = _stock_field(tree, point, (21, 847, 941), -2650, 150, "Outer lamina")
        bundles = _noise(tree, path, 1., -2400, 150)
        weight = .14 if end else .62
        groups = _range(tree, bundles, (.31, .70), (0., weight), -2120, 150, "Long bundles")
        strands = _combine(tree, 'MULTIPLY', fibre, 1.-weight, -790, -450)
        fibre = _combine(tree, 'ADD', groups, strands, -565, -440)
    tint_field = _ramp(tree, fibre, tuple(v*shade for v in tint), tint, -775, 710)
    colour = _node(tree, "MixRGB", -420, 400, "Sealed lamina")
    colour.blend_type = 'MULTIPLY'
    colour.inputs[0].default_value = 1
    link(maps["diff"], colour.inputs[1])
    link(tint_field, colour.inputs[2])
    albedo = colour.outputs[0]

    sheen = _node(tree, "MapRange", -445, 100, "Sealed finish")
    sheen.inputs["To Min"].default_value = low
    sheen.inputs["To Max"].default_value = high
    link(maps["rough"], sheen.inputs["Value"])
    gloss = sheen.outputs["Result"]
    if sawn:
        scatter = _range(tree, fibre, (.15, .79), (.121, -.038), -810, -990, "Open ends")
        gloss = _combine(tree, 'ADD', gloss, scatter, -224, 152)
    elif not end:
        if layered:
            scatter = _range(tree, fibre, (.2, .8), (.066, -.031), -760, -1400)
            gloss = _combine(tree, 'ADD', gloss, scatter, -521, -1310)
        marks = _scuffs(tree, uv.outputs[0], .127)
        fibre = _combine(tree, 'SUBTRACT', fibre, marks, -610, -646)
        dull = _combine(tree, 'MULTIPLY', marks, .195, -542, -884)
        gloss = _combine(tree, 'ADD', gloss, dull, -224, 152)
    if layered:
        albedo, gloss, fibre, core = _cross_ply(tree, point, albedo, gloss, fibre)
    link(albedo, bsdf.inputs["Base Color"])
    link(gloss, bsdf.inputs["Roughness"])
    bsdf.inputs["Coat Weight"].default_value = .025 if end else .095
    bsdf.inputs["Coat Roughness"].default_value = .42 if end else .30
    normal = _node(tree, "NormalMap", -710, -240, "OpenGL tangent space")
    normal.uv_map = UV
    normal.inputs["Strength"].default_value = .07 if end else .51
    if layered and not end:
        strength = _range(tree, core, (0., 1.), (.51, .07), -1800, 520, "Fade outer grain")
        link(strength, normal.inputs["Strength"])
    link(maps["nor_gl"], normal.inputs["Color"])
    _relief(bsdf, fibre, .000084 if end else .000049, .28, normal.outputs[0])
    return mat


def _rail_maps(tree, images, x, z):
    """Keep the original cut. Cross the bottom seam with a second strip of the same sheet."""
    link = tree.links.new
    uv = _node(tree, "UVMap", -2530, 1570, "Original cut along Y")
    uv.uv_map = UV
    axis = _node(tree, "SeparateXYZ", -2270, 1570)
    link(uv.outputs[0], axis.inputs[0])
    # Primary V = offset - r*atan2(x,z). The alternate arc increases in
    # the same direction, but its branch cut is at the unused top.
    down = _combine(tree, 'MULTIPLY', z, -1., -2920, 790)
    angle = _combine(tree, 'ARCTAN2', x, down, -2680, 1040)
    arc = _combine(tree, 'MULTIPLY', angle, RAIL_RADIUS, -2460, 1040)
    v = _combine(tree, 'ADD', arc, .52, -2240, 1040)
    underside = _node(tree, "CombineXYZ", -2020, 1270, "Unbroken lower arc")
    link(axis.outputs["X"], underside.inputs["X"])
    link(v, underside.inputs["Y"])
    mask = _range(tree, down, (.60*RAIL_RADIUS, .96*RAIL_RADIUS), (0., 1.),
                  -2030, 700, "Blend at underside", smooth=True)

    maps = {}
    for key, y in (("diff", 1550), ("rough", 960), ("nor_gl", 370)):
        mix = _node(tree, "MixRGB", -1140, y, "Lower arc · " + key)
        link(mask, mix.inputs[0])
        for i, vector in enumerate((uv.outputs[0], underside.outputs[0]), 1):
            tex = _node(tree, "TexImage", -2060+i*300, y, key)
            tex.image = images[key]
            link(vector, tex.inputs["Vector"])
            link(tex.outputs["Color"], mix.inputs[i])
        maps[key] = mix.outputs[0]
    return maps


def _bundle_field(tree, position, y=-230):
    """Sample one solid in metres. The middle coordinate runs along the fibres."""
    link = tree.links.new

    def grain(source, across, along, detail, x, row, label):
        vector = _stock_field(tree, source, (across, along, across), x, row, label + " axes")
        noise = _node(tree, "TexNoise", x+240, row, label)
        noise.inputs["Scale"].default_value = 1.
        noise.inputs["Detail"].default_value = detail
        noise.inputs["Roughness"].default_value = .46
        link(vector, noise.inputs["Vector"])
        return noise.outputs

    # A slow change of direction shared by every strand and its open vessels.
    growth = grain(position, 273, 69, 1., -3900, y-460, "Fibre drift")
    shift = _stock_field(tree, growth["Color"], (.00042, .00089, .00042),
                         -3420, y-460, "Runout")
    path = _node(tree, "VectorMath", -3190, y-460, "Bent longitudinal cut")
    path.operation = 'ADD'
    link(position, path.inputs[0])
    link(shift, path.inputs[1])
    point = path.outputs[0]
    strands = grain(point, 5070, 242, .38, -2920, y, "Fine strands")
    bundles = grain(point, 1260, 86, .82, -2920, y-530, "Vascular bundles")
    fine = _range(tree, strands["Fac"], (.27, .73), (0., .66), -2420, y)
    band = _range(tree, bundles["Fac"], (.32, .68), (0., .34), -2420, y-530)
    fibres = _combine(tree, 'ADD', fine, band, -2180, y-30)

    # A central cut through a scattered vessel is about 0.15 mm wide
    # at half tone. Grazing sections are shorter.
    cells = _stock_field(tree, point, (2180, 329, 2180), -2920, y-1050, "Vessel axes")
    pores = _node(tree, "TexVoronoi", -2680, y-1050, "Cut vessels")
    pores.voronoi_dimensions = '3D'
    pores.feature = 'F1'
    pores.inputs["Scale"].default_value = 1.
    pores.inputs["Detail"].default_value = 0.
    link(cells, pores.inputs["Vector"])
    hollow = _range(tree, pores.outputs["Distance"], (.046, .28), (.72, 0.),
                    -2420, y-1050, "Vessel profile", smooth=True)
    cluster = _range(tree, band, (.045, .28), (.10, 1.), -2180, y-530, "Group by bundle")
    pits = _combine(tree, 'MULTIPLY', hollow, cluster, -1940, y-610)
    depth = _combine(tree, 'ADD', fibres, pits, -1700, y-30)
    return depth, growth["Fac"]


def _rail_detail(tree, position, z):
    """Apply wear only to the long surface of the turned rail."""
    depth, drift = _bundle_field(tree, position)
    # Patchy burnishing on the upper roll reduces pigment, relief and scatter together.
    crown = _range(tree, z, (-.38*RAIL_RADIUS, .95*RAIL_RADIUS), (0., 1.),
                   -2180, -1680, "Upper roll", smooth=True)
    rub = _range(tree, drift, (.34, .68), (0., 1.), -2180, -2080, "Rubbed patches")
    wear = _combine(tree, 'MULTIPLY', crown, rub, -1940, -1680)
    retained = _range(tree, wear, (0., 1.), (1., .68), -1700, -1320, "Surviving relief")
    return _combine(tree, 'MULTIPLY', depth, retained, -1460, -440), wear


def _turned_grip(images):
    """The grip has a distinct sealed finish. All contact geometry stays in cabinet.py."""
    mat, bsdf, _ = _surface("Turned grip", (1, .94, .81), .38)
    tree = mat.node_tree
    link = tree.links.new
    local = _node(tree, "TexCoord", -4470, 120, "Dowel metres").outputs["Object"]
    xyz = _node(tree, "SeparateXYZ", -4190, 760)
    link(local, xyz.inputs[0])
    maps = _rail_maps(tree, images, xyz.outputs["X"], xyz.outputs["Z"])
    depth, wear = _rail_detail(tree, local, xyz.outputs["Z"])

    factor = _combine(tree, 'DIVIDE', depth, 1.72, -1120, -390)
    pigment = _node(tree, "MixRGB", -830, 1540, "Pale fibre to open vessel")
    link(factor, pigment.inputs[0])
    pigment.inputs[1].default_value = (1.15, 1.11, 1.01, 1.)
    pigment.inputs[2].default_value = (.40, .29, .20, 1.)
    colour = _node(tree, "MixRGB", -490, 1380, "Sealed bamboo")
    colour.blend_type = 'MULTIPLY'
    colour.inputs[0].default_value = 1.
    link(maps["diff"], colour.inputs[1])
    link(pigment.outputs[0], colour.inputs[2])
    link(colour.outputs[0], bsdf.inputs["Base Color"])

    stock = _range(tree, maps["rough"], (0., 1.), (.38, .56), -830, 1010)
    scatter = _range(tree, factor, (0., 1.), (-.078, .184), -830, 620)
    rough = _combine(tree, 'ADD', stock, scatter, -490, 730)
    link(rough, bsdf.inputs["Roughness"])
    bsdf.inputs["Coat Weight"].default_value = .095
    polish = _range(tree, wear, (0., 1.), (.40, .25), -490, 285, "Polish")
    link(polish, bsdf.inputs["Coat Roughness"])
    normal = _node(tree, "NormalMap", -830, 225, "OpenGL tangent space")
    normal.uv_map = UV
    normal.inputs["Strength"].default_value = .51
    link(maps["nor_gl"], normal.inputs["Color"])
    height = _combine(tree, 'MULTIPLY', depth, -1., -830, -510)
    _relief(bsdf, height, .000035, .32, normal.outputs[0])
    return mat


def _mottled(name, dark, light, rough, scale, depth, metal=0):
    mat, bsdf, _ = _surface(name, light, rough, metal)
    tree = mat.node_tree
    coord = _node(tree, "TexCoord", -1150, 0)
    grain = _noise(tree, coord.outputs["Object"], scale, -895, 0)
    colour = _ramp(tree, grain, dark, light, -470, 240)
    tree.links.new(colour, bsdf.inputs["Base Color"])
    sheen = _node(tree, "MapRange", -535, -115)
    sheen.inputs["To Min"].default_value = rough + .08
    sheen.inputs["To Max"].default_value = rough - .08
    tree.links.new(grain, sheen.inputs["Value"])
    tree.links.new(sheen.outputs["Result"], bsdf.inputs["Roughness"])
    _relief(bsdf, grain, depth, .18)
    return mat


SEED_AXIS = "Seed axis"
SEED_COAT = "Seed fold and ends"
SEED_TONE = "Seed tone"


def _seed_finish(key, dark, light, worn, rough):
    """Keep long fibres, the fold, polish and wear in the same seed frame."""
    mat, bsdf, _ = _surface(key.title(), light, rough)
    tree = mat.node_tree
    link = tree.links.new
    kernel, husk = key == "groat", key == "shell"
    long = kernel or husk

    def field(name, socket, x, y):
        attr = _node(tree, "Attribute", x, y, name)
        attr.attribute_name = name
        return attr.outputs[socket]

    axis = field(SEED_AXIS, "Vector", -4550, 30)
    tone = field(SEED_TONE, "Fac", -4320, -320)
    rates = (13., 2.1, 8.) if long else (5.5, 1.8, 5.)
    fibres = _stock_field(tree, axis, rates, -4320, 50, "Along the seed")
    offset = _node(tree, "VectorMath", -4070, 50, "Shift each coat")
    offset.operation = 'ADD'
    link(fibres, offset.inputs[0])
    link(tone, offset.inputs[1])
    grain = _noise(tree, offset.outputs[0], 1., -3840, 50)
    tint = _combine(tree, 'MULTIPLY', tone, .36, -3570, -570)
    fleck = _combine(tree, 'MULTIPLY', grain, .64, -3570, -350)
    value = _combine(tree, 'ADD', fleck, tint, -3300, -395)

    # Interpolate a signed coordinate before narrowing the fold. A painted
    # vertex line would spread over a whole facet on a low-sided millet.
    marks = field(SEED_COAT, "Vector", -4070, 1100)
    split = _node(tree, "SeparateXYZ", -3840, 1100, "Across · strength · wear")
    link(marks, split.inputs[0])
    wear = split.outputs["Z"]
    runout = _range(tree, grain, (.24, .76), (-.018, .018), -3560, 370, "Uneven edge")
    seam = _combine(tree, 'ADD', split.outputs["X"], runout, -3330, 930)

    def stroke(at, width, gain, y):
        dist = _combine(tree, 'SUBTRACT', seam, at, -3100, y)
        across = _node(tree, "Math", -2890, y)
        across.operation = 'ABSOLUTE'
        link(dist, across.inputs[0])
        band = _range(tree, across.outputs[0], (.005, width), (gain, 0.),
                      -2680, y, "Feather the edge", smooth=True)
        return _combine(tree, 'MULTIPLY', band, split.outputs["Y"], -2450, y)

    if husk:
        # Thin the old wash only where individual ribs can take its place.
        # The deep courses carry Hull striation alone.
        streak = field("Hull striation", "Fac", -2680, 2090)
        stripe = _range(tree, streak, (.085, .68), (0., .73), -2450, 2090, "Faded ivory")
        base = _range(tree, split.outputs["Y"], (0., .63), (1., .42), -2210, 2350,
                      "Pigment between ribs")
        wash = _combine(tree, 'MULTIPLY', stripe, base, -1940, 2090)
        # Sample the longitudinal fibres at each rib so their breaks differ.
        inside = stroke(-.226, .041, .79, 1690)
        margin = stroke(-.046, .094, .99, 1310)
        outer = stroke(.134, .048, .91, 930)
        thread = stroke(.278, .031, .74, 550)
        pair = _combine(tree, 'MAXIMUM', inside, margin, -2210, 1480)
        fringe = _combine(tree, 'MAXIMUM', outer, thread, -2210, 750)
        ribs = _combine(tree, 'MAXIMUM', pair, fringe, -1940, 1200)
        broken = _range(tree, grain, (.39, .54), (0., 1.), -1940, 430,
                        "Interrupted stripes", smooth=True)
        ivory = _combine(tree, 'MULTIPLY', ribs, broken, -1680, 1070)
        pale = _combine(tree, 'MAXIMUM', wash, ivory, -1410, 1250)
        ridge = _combine(tree, 'MULTIPLY', ivory, .24, -1410, -430)
        height = _combine(tree, 'ADD', grain, ridge, -1000, -720)
    elif kernel:
        # The near lip rolls up before the split. A much smaller step
        # catches light on the far side of the depressed meridian.
        lip = stroke(-.118, .095, 1., 1310)
        rim = stroke(.076, .048, .64, 930)
        crease = stroke(.004, .052, 1., 550)
        pale = _combine(tree, 'MAXIMUM', lip, rim, -2210, 1160)
        rise = _combine(tree, 'MULTIPLY', pale, .54, -1940, 970)
        step = _combine(tree, 'SUBTRACT', rise, crease, -1680, 750)
        cut = _combine(tree, 'MULTIPLY', crease, .38, -2210, 370)
        value = _combine(tree, 'SUBTRACT', value, cut, -1940, 60)

        # Shorten the grain at the ends. One field drives both the pale
        # fragments and the darker pits left by worn patches.
        ends = _stock_field(tree, offset.outputs[0], (1., 10., 1.),
                            -3300, -900, "Across the broken ends")
        crumbs = _noise(tree, ends, 1., -3060, -900)
        pits = _range(tree, crumbs, (.31, .42), (1., 0.), -2780, -730,
                      "Worn flecks", smooth=True)
        skin = _range(tree, crumbs, (.34, .57), (.12, 1.06), -2780, -1120,
                      "Dry cut face", smooth=True)
        chip = _combine(tree, 'MULTIPLY', pits, wear, -2490, -760)
        wear = _combine(tree, 'MULTIPLY', skin, wear, -2490, -1190)
        loss = _combine(tree, 'MULTIPLY', chip, .58, -2210, -690)
        value = _combine(tree, 'SUBTRACT', value, loss, -1420, 60)
        relief = _combine(tree, 'ADD', grain, step, -1410, -430)
        height = _combine(tree, 'SUBTRACT', relief, loss, -1000, -720)
    else:
        pale = stroke(0., .115, .56, 570)
        height = _combine(tree, 'ADD', grain, pale, -930, -570)

    edge = _combine(tree, 'MAXIMUM', pale, wear, -685, 810)
    pigment = _ramp(tree, value, dark, light, -493, 360)
    coat = _node(tree, "MixRGB", -240, 680, "Husk, bract or broken heart")
    link(edge, coat.inputs[0])
    link(pigment, coat.inputs[1])
    coat.inputs[2].default_value = (*worn, 1.)
    link(coat.outputs[0], bsdf.inputs["Base Color"])
    polish = _range(tree, value, (.22, .78), (rough+.093, rough-.084),
                    -715, -250, "Surface polish")
    dry = _combine(tree, 'MULTIPLY', wear, .14, -705, -650)
    finish = _combine(tree, 'ADD', polish, dry, -470, -190)
    link(finish, bsdf.inputs["Roughness"])
    _relief(bsdf, height, .000074 if kernel else .000037 if husk else .000018, .38)
    return mat


def _clear(name, ior, rough, sheet=False):
    mat, bsdf, output = _surface(name, (.99, .997, 1), rough)
    bsdf.inputs["Transmission Weight"].default_value = 1
    bsdf.inputs["IOR"].default_value = ior
    if sheet:
        tree = mat.node_tree
        uv = _node(tree, "UVMap", -1860, -492, "Metres down the slide")
        uv.uv_map = ACRYLIC_UV
        marks = _scuffs(tree, uv.outputs[0], -.041)
        wave = _noise(tree, uv.outputs[0], 38., -1030, -356)
        polish = _range(tree, wave, (.31, .70), (rough-.011, rough+.023), -756, -147)
        wear = _combine(tree, 'MULTIPLY', marks, .163, -625, -799)
        surface = _combine(tree, 'ADD', polish, wear, -315, -59)
        tree.links.new(surface, bsdf.inputs["Roughness"])
        relief = _combine(tree, 'SUBTRACT', wave, marks, -512, -480)
        _relief(bsdf, relief, .000023, .34)
        # A normal-incidence acrylic interface transmits about 96%. Direct
        # shadows pass both interfaces. Camera and reflection rays refract.
        path = _node(tree, "LightPath", 10, 620)
        through = _node(tree, "BsdfTransparent", 200, 320)
        through.inputs["Color"].default_value = (.958, .961, .960, 1)
        mix = _node(tree, "MixShader", 430, 80, "Shadow transmission only")
        tree.links.new(path.outputs["Is Shadow Ray"], mix.inputs[0])
        tree.links.new(bsdf.outputs[0], mix.inputs[1])
        tree.links.new(through.outputs[0], mix.inputs[2])
        tree.links.new(mix.outputs[0], output.inputs["Surface"])
    return mat


def materials(ctx):
    """Linear reflectances. Each shared image has one colour interpretation."""
    images = _maps(ctx)
    palette = {
        "board": _veneer(images, "Caramel face", (1, .84, .64), .31, .56),
        "ply": _veneer(images, "Laminated bamboo", (1., .86, .67), .31, .56, layered=True),
        "apron": _veneer(images, "Feed lip", (.83, .67, .49), .36, .59, layered=True),
        "plycut": _veneer(images, "Sawn laminate", (.91, .75, .59), .45, .68,
                          end=True, layered=True),
        "rail": _turned_grip(images),
        "railcut": _veneer(images, "Dowel section", (.98, .81, .63), .44, .68,
                           end=True, turned=True),
        "cut": _veneer(images, "Cut ends", (.90, .70, .56), .44, .68, end=True),
        "blackwood": _veneer(images, "Black stain", (.042, .056, .076), .36, .58),
        "blackcut": _veneer(images, "Stained end", (.045, .059, .082), .42, .61, end=True),
        "acrylic": _clear("Sliding acrylic", 1.49, .031, sheet=True),
        "glass": _clear("Optical crown", 1.52, .024),
        "melt": _clear("Meltwater", 1.333, .067),
        "steel": _mottled("Brushed steel", (.43, .44, .45), (.59, .60, .61),
                          .29, 4200, .000008, 1),
        "paint": _mottled("Black powder coat", (.014, .016, .019), (.028, .031, .035),
                          .43, 2100, .000025),
        "snow": _mottled("Loose frost", (.74, .79, .84), (.91, .94, .97),
                         .71, 1500, .00036),
        "crust": _mottled("Pressed frost", (.61, .685, .73), (.87, .915, .955),
                          .40, 3500, .000052),
        "core": _mottled("Shadow among seeds", (.017, .011, .009), (.26, .139, .051),
                         .83, 370, .0011),
    }
    for key, name, rgb, rough, metal in (
        ("mesh", "Oxide mesh", (.035, .031, .028), .49, .85),
        ("bronze", "Warm hinge", (.74, .43, .145), .30, 1),
        ("bezel", "Satin trim", (.76, .77, .79), .225, 1),
        ("alloy", "Anodised rim", (.078, .080, .086), .245, 1),
        ("rubber", "Mount seal", (.010, .010, .012), .64, 0),
        ("mark", "Scorched lettering", (.13, .052, .016), .68, 0),
        ("fascia", "Polished face", (.006, .006, .007), .128, 0),
        ("pir", "Smoked PIR", (.024, .023, .025), .205, 0),
        ("lamp", "Daylight diffuser", (.91, .82, .64), .23, 0),
        ("iris", "Lens coating", (.026, .056, .078), .192, 1),
        ("pupil", "Barrel interior", (.002, .003, .005), .59, 0),
    ):
        palette[key] = _surface(name, rgb, rough, metal)[0]
    led, bsdf, _ = _surface("Awake", (.015, .068, .43), .18)
    bsdf.inputs["Emission Color"].default_value = (.008, .041, 1, 1)
    bsdf.inputs["Emission Strength"].default_value = 1.9
    palette["led"] = led

    for key, dark, light, worn, rough in (
        ("shell", (.012, .009, .008), (.062, .052, .044), (.51, .413, .282), .49),
        ("groat", (.38, .248, .143), (.792, .64, .41), (.87, .759, .555), .57),
        ("millet", (.35, .18, .066), (.67, .455, .19), (.788, .623, .362), .415),
        ("straw", (.485, .337, .16), (.804, .682, .462), (.839, .74, .532), .438),
        ("red", (.128, .029, .012), (.338, .113, .045), (.49, .254, .119), .426),
    ):
        palette[key] = _seed_finish(key, dark, light, worn, rough)
    return palette
