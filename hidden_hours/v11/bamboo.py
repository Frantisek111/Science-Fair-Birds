"""V11 product finishes. UV distances are metres on a one-metre veneer sheet."""
from math import atan2, pi
from random import Random

import bpy


MAPS = {
    "diff": ("bamboo_veneer/bamboo_veneer_diff_8k.jpg", 8192, "sRGB"),
    "rough": ("bamboo_veneer/bamboo_veneer_rough_4k.jpg", 4096, "Non-Color"),
    "nor_gl": ("bamboo_veneer/bamboo_veneer_nor_gl_4k.jpg", 4096, "Non-Color"),
}
UV = "Veneer · metres"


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


def _veneer(images, name, tint, low, high, *, end=False):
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

    stretch = _node(tree, "VectorMath", -1240, -580, "Cut ends" if end else "Long fibres")
    stretch.operation = 'MULTIPLY'
    stretch.inputs[1].default_value = (2860 if end else 86, 3150, 1)
    link(uv.outputs[0], stretch.inputs[0])
    fibre = _noise(tree, stretch.outputs[0], 1, -1010, -590)
    tint_field = _ramp(tree, fibre, tuple(v * (.50 if end else .81) for v in tint),
                       tint, -775, 710)
    colour = _node(tree, "MixRGB", -420, 400, "Sealed lamina")
    colour.blend_type = 'MULTIPLY'
    colour.inputs[0].default_value = 1
    link(maps["diff"], colour.inputs[1])
    link(tint_field, colour.inputs[2])
    link(colour.outputs[0], bsdf.inputs["Base Color"])

    sheen = _node(tree, "MapRange", -445, 100, "Sealed finish")
    sheen.inputs["To Min"].default_value = low
    sheen.inputs["To Max"].default_value = high
    link(maps["rough"], sheen.inputs["Value"])
    link(sheen.outputs["Result"], bsdf.inputs["Roughness"])
    bsdf.inputs["Coat Weight"].default_value = .025 if end else .095
    bsdf.inputs["Coat Roughness"].default_value = .42 if end else .30
    normal = _node(tree, "NormalMap", -710, -240, "OpenGL tangent space")
    normal.uv_map = UV
    normal.inputs["Strength"].default_value = .12 if end else .48
    link(maps["nor_gl"], normal.inputs["Color"])
    _relief(bsdf, fibre, .000065 if end else .000035, .26, normal.outputs[0])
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


def _clear(name, ior, rough, sheet=False):
    mat, bsdf, output = _surface(name, (.99, .997, 1), rough)
    bsdf.inputs["Transmission Weight"].default_value = 1
    bsdf.inputs["IOR"].default_value = ior
    if sheet:
        # Preserve refractive camera rays. Let direct winter light reach the seed
        # without requiring refractive caustics through both sides of each pane.
        tree = mat.node_tree
        path = _node(tree, "LightPath", 10, 620)
        through = _node(tree, "BsdfTransparent", 200, 320)
        through.inputs["Color"].default_value = (.949, .955, .956, 1)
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
        "rail": _veneer(images, "Turned grip", (1, .94, .81), .38, .56),
        "cut": _veneer(images, "Cut ends", (.90, .70, .56), .44, .68, end=True),
        "blackwood": _veneer(images, "Black stain", (.042, .056, .076), .36, .58),
        "acrylic": _clear("Sliding acrylic", 1.49, .048, sheet=True),
        "glass": _clear("Optical crown", 1.52, .018),
        "steel": _mottled("Brushed steel", (.43, .44, .45), (.59, .60, .61),
                          .29, 4200, .000008, 1),
        "paint": _mottled("Black powder coat", (.014, .016, .019), (.028, .031, .035),
                          .43, 2100, .000025),
        "snow": _mottled("Loose frost", (.74, .79, .84), (.91, .94, .97),
                         .71, 1500, .00036),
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
        ("iris", "Lens coating", (.034, .084, .115), .114, 1),
        ("pupil", "Barrel interior", (.002, .003, .005), .59, 0),
    ):
        palette[key] = _surface(name, rgb, rough, metal)[0]
    led, bsdf, _ = _surface("Awake", (.015, .068, .43), .18)
    bsdf.inputs["Emission Color"].default_value = (.008, .041, 1, 1)
    bsdf.inputs["Emission Strength"].default_value = 1.9
    palette["led"] = led

    for key, dark, light, rough in (
        ("shell", (.019, .011, .008), (.079, .050, .034), .48),
        ("stripe", (.17, .098, .049), (.48, .345, .203), .55),
        ("groat", (.49, .245, .075), (.85, .642, .37), .59),
        ("millet", (.32, .15, .043), (.70, .458, .169), .52),
        ("red", (.12, .028, .008), (.381, .135, .035), .49),
    ):
        palette[key] = _mottled(key.title(), dark, light, rough, 1870, .000048)
    return palette
