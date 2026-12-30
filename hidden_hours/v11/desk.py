"""Dark timber worktop, observer's tools and the sources reflected by the devices."""
from math import cos, pi, sin, tau
from types import SimpleNamespace

import bpy

from .bamboo import _node, _noise, _ramp, _relief
from .cabinet import circle, rectangle
from .devices import CABLE_ENTRY


MAPS = {
    "diff": ("wood_table_001/wood_table_001_diff_8k.jpg", 8192, 12207870, "sRGB"),
    "rough": ("wood_table_001/wood_table_001_rough_4k.jpg", 4096, 3630403, "Non-Color"),
    "nor_gl": ("wood_table_001/wood_table_001_nor_gl_4k.jpg", 4096, 2326816, "Non-Color"),
}
WOOD_UV = "Wood Table 001 · 1.5 m"
FLOOR = -.746
LAMP = (.63, .33, .43)
WINDOW = (-1.05, .38, .99)


def _surface(name, colour, rough, metal=0.):
    mat = bpy.data.materials.new("Desk | "+name)
    if mat.node_tree is None:
        mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    bsdf = _node(tree, "BsdfPrincipled", 0, 0)
    out = _node(tree, "OutputMaterial", 360, 0)
    mat.diffuse_color = (*colour, 1)
    bsdf.inputs["Base Color"].default_value = mat.diffuse_color
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    tree.links.new(bsdf.outputs[0], out.inputs[0])
    return mat, bsdf


def _finish(name, colour, rough, metal=0., *, scale=0., depth=0., spread=.072, glass=False):
    """Broader rub marks and fine, spatially fixed surface roughness."""
    mat, bsdf = _surface(name, colour, rough, metal)
    if glass:
        bsdf.inputs["Transmission Weight"].default_value = 1.
        bsdf.inputs["IOR"].default_value = 1.47
    if scale:
        tree = mat.node_tree
        vector = _node(tree, "TexCoord", -1310, 0).outputs["Object"]
        micro = _noise(tree, vector, scale, -1060, -235)
        patch = _noise(tree, vector, scale*.037, -1060, 130)
        mix = _node(tree, "MixRGB", -755, 30)
        mix.inputs[0].default_value = .46
        tree.links.new(micro, mix.inputs[1])
        tree.links.new(patch, mix.inputs[2])
        value = _node(tree, "MapRange", -430, 50)
        for socket, v in (("From Min", .25), ("From Max", .75),
                          ("To Min", rough-spread), ("To Max", rough+spread)):
            value.inputs[socket].default_value = v
        tree.links.new(mix.outputs[0], value.inputs["Value"])
        tree.links.new(value.outputs["Result"], bsdf.inputs["Roughness"])
        if depth:
            _relief(bsdf, micro, depth, .18)
    return mat


def _timber(ctx):
    """Zoe's verified colour, roughness and normal captures share one registration."""
    mat, bsdf = _surface("Smoked veneer", (.123, .068, .034), .39)
    tree = mat.node_tree
    link = tree.links.new
    uv = _node(tree, "UVMap", -1320, 160, "V along the desk")
    uv.uv_map = WOOD_UV
    samples = {}
    for role, y in (("diff", 565), ("rough", 197), ("nor_gl", -167)):
        file, side, count, colour = MAPS[role]
        path = ctx.asset(file)
        if path.stat().st_size != count:
            raise ValueError(f"Check the V11 desktop intake for {file}")
        image = bpy.data.images.load(str(path), check_existing=True)
        if tuple(image.size) != (side, side):
            raise ValueError(f"Expected {side} square pixels for {file}")
        image.colorspace_settings.name = colour
        tex = _node(tree, "TexImage", -1040, y, role)
        tex.image = image
        link(uv.outputs[0], tex.inputs["Vector"])
        samples[role] = tex.outputs["Color"]

    stain = _node(tree, "MixRGB", -470, 450, "Dark oil stain")
    stain.blend_type = 'MULTIPLY'
    stain.inputs[0].default_value = 1.
    stain.inputs[2].default_value = (.46, .398, .365, 1.)
    link(samples["diff"], stain.inputs[1])
    link(stain.outputs[0], bsdf.inputs["Base Color"])
    sheen = _node(tree, "MapRange", -467, 130, "Pore and finish")
    sheen.inputs["To Min"].default_value = .256
    sheen.inputs["To Max"].default_value = .587
    link(samples["rough"], sheen.inputs["Value"])
    link(sheen.outputs["Result"], bsdf.inputs["Roughness"])
    bsdf.inputs["Coat Weight"].default_value = .108
    bsdf.inputs["Coat Roughness"].default_value = .316
    normal = _node(tree, "NormalMap", -626, -214, "OpenGL tangent space")
    normal.uv_map = WOOD_UV
    normal.inputs["Strength"].default_value = .63
    link(samples["nor_gl"], normal.inputs["Color"])
    fibre = _node(tree, "VectorMath", -1022, -571, "Fibre ends")
    fibre.operation = 'MULTIPLY'
    fibre.inputs[1].default_value = (3670, 130, 1)
    link(uv.outputs[0], fibre.inputs[0])
    _relief(bsdf, _noise(tree, fibre.outputs[0], 1, -690, -553),
            .000038, .17, normal.outputs[0])
    return mat


def _practical(bsdf, colour, strength):
    # cinema.light supplies the illumination. These surfaces show the fixture
    # to the camera and in polished devices without adding another area light.
    tree = bsdf.id_data
    rays = _node(tree, "LightPath", -850, -770)
    visible = _node(tree, "Math", -588, -772)
    visible.operation = 'MAXIMUM'
    tree.links.new(rays.outputs["Is Camera Ray"], visible.inputs[0])
    tree.links.new(rays.outputs["Is Glossy Ray"], visible.inputs[1])
    power = _node(tree, "Math", -307, -765)
    power.operation = 'MULTIPLY'
    power.inputs[1].default_value = strength
    tree.links.new(visible.outputs[0], power.inputs[0])
    bsdf.inputs["Emission Color"].default_value = (*colour, 1.)
    tree.links.new(power.outputs[0], bsdf.inputs["Emission Strength"])


def _linen():
    mat, bsdf = _surface("Warm linen", (.69, .50, .31), .90)
    tree = mat.node_tree
    uv = _node(tree, "TexCoord", -1410, 210).outputs["UV"]
    # The shade's UVs are arc distance and height in metres.
    threads = _node(tree, "MixRGB", -661, 262, "Warp and weft")
    parity = _node(tree, "TexChecker", -1030, 730, "Alternating over and under")
    parity.inputs["Scale"].default_value = 1/.0016
    tree.links.new(uv, parity.inputs["Vector"])
    tree.links.new(parity.outputs["Fac"], threads.inputs[0])
    for slot, axis in enumerate(("X", "Y"), 1):
        bands = _node(tree, "TexWave", -1030, 841-slot*438)
        bands.wave_type = 'BANDS'
        bands.bands_direction = axis
        bands.inputs["Scale"].default_value = tau/(20*.0016)
        bands.inputs["Distortion"].default_value = .34
        tree.links.new(uv, bands.inputs["Vector"])
        tree.links.new(bands.outputs["Fac"], threads.inputs[slot])
    signal = threads.outputs[0]
    cloth = _ramp(tree, signal, (.57, .41, .255), (.76, .608, .394), -351, 379)
    tree.links.new(cloth, bsdf.inputs["Base Color"])
    bsdf.inputs["Sheen Weight"].default_value = .53
    bsdf.inputs["Sheen Roughness"].default_value = .55
    _relief(bsdf, signal, .000125, .24)
    _practical(bsdf, (1., .682, .387), 1.31)
    return mat


def materials(ctx):
    pane, sky = _surface("Winter pane", (.71, .76, .79), .59)
    _practical(sky, (.81, .918, 1.), 1.64)
    glass = _finish("Coated display glass", (.999, 1., 1.), .021,
                    scale=1650, spread=.011, glass=True)
    return {
        "timber": _timber(ctx), "glass": glass, "pane": pane, "linen": _linen(),
        "ply": _finish("Cut ply", (.155, .084, .043), .57, scale=870, depth=.000097),
        "end": _finish("End ply", (.092, .053, .026), .66, scale=1220, depth=.00018),
        "alloy": _finish("Satin graphite", (.225, .245, .263), .34, 1.,
                         scale=5800, depth=.000007),
        "edge": _finish("Machined bright edge", (.59, .606, .63), .252, 1., scale=3700),
        "brass": _finish("Brushed brass", (.69, .425, .18), .36, 1.,
                         scale=2320, depth=.000014),
        "trackpad": _finish("Etched glass", (.102, .115, .127), .408, scale=5150),
        "key": _finish("Moulded keys", (.023, .027, .031), .48, scale=3740, depth=.000011),
        "ink": _finish("Printed legends", (.79, .81, .786), .527),
        "case": _finish("Blue graphite sleeve", (.042, .068, .075), .45,
                        scale=3050, depth=.000023),
        "rubber": _finish("Soft elastomer", (.014, .016, .018), .59, scale=1150),
        "braid": _finish("Cord", (.027, .031, .032), .71, scale=2780, depth=.000115),
        "black": _finish("Recess", (.004, .005, .006), .57),
        "frit": _finish("Printed border", (.0015, .0019, .0021), .34),
        "optics": _finish("Coated lens", (.024, .061, .104), .13, 1.),
        "plaster": _finish("Limewash", (.268, .246, .213), .82, scale=283, depth=.00045),
        "joinery": _finish("Dark sill", (.051, .067, .071), .51, scale=245, depth=.00019),
        "paper": _finish("Notebook paper", (.674, .584, .441), .79, scale=2140, depth=.00008),
        "book": _finish("Green bookcloth", (.025, .097, .088), .72, scale=1840, depth=.00019),
        "ochre": _finish("Ochre lacquer", (.576, .254, .039), .355, scale=1130),
    }


def _wood_coordinates(mesh):
    """Map the 1.5 m sample with V along world X on the face and both long edges."""
    layer = mesh.uv_layers.new(name=WOOD_UV)
    coords = []
    for face in mesh.polygons:
        k = max(range(3), key=lambda i: abs(face.normal[i]))
        sign = 1 if face.normal[k] > 0 else -1
        for index in face.vertices:
            x, y, z = mesh.vertices[index].co
            u, v = ((sign*y, z), (sign*z, x), (-sign*y, x))[k]
            coords.extend((.5+u/1.5, .5+v/1.5))
    layer.uv.foreach_set("vector", coords)


def _table(a):
    a.section("04 · Laminated worktop")
    group = a.empty(a.root, "Table | Zero at finished surface")
    gx, gy = CABLE_ENTRY
    holes = [circle(.018, gx, gy-.04, 72)]
    top = a.plate(group, "Continuous face veneer", "timber", (0, .04, -.0015),
                  (1.48, .800, .003), .012, .00081, holes=holes)
    _wood_coordinates(top.data)
    for ply in range(9):
        a.plate(group, "Lamination", "ply" if ply % 2 else "end",
                (0, .04, -.0045-ply*.003), (1.48, .800, .003), .012,
                .000075 if ply < 8 else .00036, holes=holes)
    a.turn(group, "Lead grommet", "rubber", (gx, gy, 0),
           ((-.030, .01795), (-.00049, .01795), (0, .0174),
            (0, .0167), (-.00065, .016), (-.030, .016)), n=72, closed=True)
    for side in (-1, 1):
        x = side*.607
        a.plate(group, "Bracket", "alloy", (x, .04, -.033),
                (.074, .664, .006), .009, .00085)
        a.plate(group, "Trestle", "joinery", (x, .04, (FLOOR-.036+.031)/2),
                (.045, .088, -FLOOR-.036-.031), .006, .0013)
        a.plate(group, "Runner", "joinery", (x, .04, FLOOR+.019),
                (.057, .65, .024), .017, .002)
        for end in (-1, 1):
            a.plate(group, "Glide", "rubber", (x, .04+end*.265, FLOOR+.0035),
                    (.052, .044, .007), .006, .0007)
    return top


def _room(a):
    """Light centres come from cinema.light. Keep the two cameras inside the walls."""
    a.section("05 · Winter light and room")
    group = a.empty(a.root, "Study | Reflection geometry")
    x, y, z = WINDOW
    mid = (FLOOR+2.12)/2
    height = 2.12-FLOOR
    a.plate(group, "Window reveal", "plaster", (x-.06, 0, mid),
            (.06, 2.94, height), holes=[rectangle(1.33, 1.93, u=y, v=z-mid)], axis=0)
    pane = a.plate(group, "Overcast glazing", "pane", (x-.084, y, z),
                   (.006, 1.33, 1.93))
    for offset in (-.641, .126, .641):
        a.plate(group, "Rebate", "joinery", (x-.049, y+offset, z),
                (.061, .048, 1.93), edge=.002)
    for offset in (-.941, .24, .941):
        a.plate(group, "Sash rail", "joinery", (x-.047, y, z+offset),
                (.061, 1.33, .048), edge=.002)
    a.plate(group, "Deep sill", "joinery", (x+.014, y, z-.98),
            (.165, 1.43, .03), edge=.003)
    a.plate(group, "Floor", "end", (.155, 0, FLOOR-.014), (2.47, 2.94, .028))
    a.plate(group, "Ceiling", "plaster", (.155, 0, 2.134), (2.47, 2.94, .028))
    a.plate(group, "Right wall", "plaster", (1.405, 0, mid), (.03, 2.94, height))
    for sign in (-1, 1):
        a.plate(group, "Plaster wall", "plaster", (.155, sign*1.485, mid),
                (2.47, .03, height))
        a.plate(group, "Skirting", "joinery", (.155, sign*1.462, FLOOR+.042),
                (2.47, .016, .084), edge=.001)
    return pane


def _lamp(a):
    a.section("06 · Linen reading lamp")
    lamp = a.empty(a.root, "Lamp | Brass column", (*LAMP[:2], 0))
    a.turn(lamp, "Felt foot", "rubber", (0, 0, 0), ((0, .068), (.002, .069)), n=80)
    a.turn(lamp, "Cast base", "brass", (0, 0, 0),
           ((.002, .069), (.003, .072), (.009, .072), (.012, .070),
            (.015, .062), (.017, .021), (.022, .014), (.027, .013)), n=96)
    a.turn(lamp, "Stem", "brass", (0, 0, 0),
           ((.027, .008), (.031, .007), (.322, .007), (.334, .013)))
    a.turn(lamp, "Ceramic holder", "paper", (0, 0, 0),
           ((.334, .015), (.352, .018), (.383, .018), (.388, .016)))
    a.turn(lamp, "Opal bulb", "paper", (0, 0, 0),
           ((.388, .014), (.412, .017), (.432, .030), (.445, .030),
            (.455, .026), (.464, .018), (.469, .007), (.47, .001)))
    rings = 128
    profile = ((-.144, .17), (.144, .123), (.144, .1218), (-.144, .1688))
    shade = a.turn(lamp, "Woven shade", "linen", (0, 0, LAMP[2]),
                   profile, n=rings, closed=True)
    # The area source already represents light after passing the cloth.
    shade.visible_shadow = False
    layer = shade.data.uv_layers.new(name="Linen metres")
    uv = []
    for face in shade.data.polygons:
        for corner, vert in enumerate(face.vertices):
            column = face.index % rings + (corner in (1, 2))
            uv.extend((column*tau*.1465/rings, shade.data.vertices[vert].co.z+.144))
    layer.uv.foreach_set("vector", uv)
    for height, radius in profile[:2]:
        turn = [(.002*sin(tau*i/12), radius+.002*cos(tau*i/12)) for i in range(12)]
        a.turn(lamp, "Bound rim", "linen", (0, 0, LAMP[2]+height), turn,
               n=rings, closed=True)
    for i in range(3):
        t = i*tau/3
        a.cord(lamp, "Shade spider", "brass",
               [(0, 0, .363), (.032*cos(t), .032*sin(t), .356),
                (.169*cos(t), .169*sin(t), LAMP[2]-.144)], .00135)
    a.cord(lamp, "Lamp cord", "braid",
           [(0, .068, .006), (-.006, .093, .003), (-.010, .109, .002),
            (-.012, .117, -.004), (-.012, .122, -.06), (.02, .165, -.421)], .00195)
    return lamp


def _notebook(a):
    """Keep tools behind the pickup path and leave the typing area clear."""
    a.section("07 · Field notebook")
    book = a.empty(a.root, "Field notebook", (-.319, .182, 0))
    book.rotation_euler.z = .131
    for z in (.0007, .0131):
        a.plate(book, "Wrapped cover", "book", (0, 0, z),
                (.142, .204, .0014), .0045, .00048)
    a.plate(book, "Cloth spine", "book", (-.0698, 0, .0069),
            (.003, .198, .0122), .0014, .00073)
    for i in range(11):
        a.plate(book, "Sewn section", "paper", (.00018*sin(i), .00014*cos(i), .0019+i*.001),
                (.136, .198, .001), .003, .000068)
    for y in (-.097, .097):
        a.plate(book, "Hinge crease", "joinery", (-.063, y/2, .01382),
                (.00043, .097, .00005), .00018)
    a.plate(book, "Elastic", "joinery", (.056, 0, .01416),
            (.0065, .205, .00072), .00036, .00016)
    for side in (-1, 1):
        a.plate(book, "Elastic return", "joinery", (.056, side*.1023, .007),
                (.0065, .0006, .014), edge=.00019)
    a.plate(book, "Page marker", "ochre", (-.038, -.1065, .0054),
            (.0051, .0185, .00015), .0003, .00005)
    # Small foil feather impressed into the cover. No field notes or visit data.
    spine = [(-.041, .023, .01381), (-.032, .046, .01381), (-.018, .063, .01381)]
    a.cord(book, "Foil shaft", "brass", spine, .00019)
    for i in range(9):
        t = i/9
        x, y = -.038+.014*t, .031+.026*t
        for side in (-1, 1):
            span = side*(.0043+.004*sin(pi*t))*(1-.5*t)
            a.cord(book, "Foil barb", "brass",
                   [(x, y, .01381), (x+.001+span*.65, y+.003, .01381),
                    (x+.004+span, y+.007, .01381)], .000134)
    pencil = a.empty(book, "Pencil", (.016, .004, .01725))
    pencil.rotation_euler = (0, pi/6, -.17)
    shaft = a.turn(pencil, "Six flats", "ochre", (0, 0, 0),
                   ((-.064, .00398), (.065, .00398)), axis=1, n=6)
    for face in shaft.data.polygons:
        face.use_smooth = False
    a.turn(pencil, "Sharpened cedar", "ply", (0, 0, 0),
           ((-.078, .00094), (-.064, .00398)), axis=1, n=6)
    a.turn(pencil, "Graphite", "alloy", (0, 0, 0),
           ((-.081, .00011), (-.078, .00093)), axis=1, n=12)
    a.turn(pencil, "Ferrule", "brass", (0, 0, 0),
           ((.065, .00338), (.066, .00345), (.068, .00345), (.0683, .00325),
            (.0686, .00345), (.073, .00345), (.07325, .00325), (.0735, .00345),
            (.074, .00341)), axis=1)
    a.turn(pencil, "Eraser", "paper", (0, 0, 0),
           ((.074, .00322), (.080, .00322), (.08045, .0028)), axis=1)
    return book


def furnish(a):
    return SimpleNamespace(table=_table(a), window=_room(a), lamp=_lamp(a), book=_notebook(a))
