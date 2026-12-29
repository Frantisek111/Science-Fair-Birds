"""Close-up finishes for the night desk. Call directly after desk.make()."""
from math import cos, sin, pi
from random import Random

from world import V, angles, box, bpy, obj, oval, palette, surface


def _parts(parent, name):
    return [o for o in parent.children if o.name.partition(".")[0] == name]


def _finish(name, source, roughness, metal=0, coat=0):
    # Keep the shot palette. In particular the pen shares paint with the trees
    # and the mark shares its original Jade with the printed column headings.
    mat = palette[name] = palette[source].copy()
    mat.name = name
    p = mat.node_tree.nodes["Principled BSDF"].inputs
    p["Roughness"].default_value = roughness
    p["Metallic"].default_value = metal
    p["Coat Weight"].default_value = coat
    p["Coat Roughness"].default_value = .12
    return mat


def _grain(name, scale, rough, depth, tint=0):
    """Keep pores fixed on moving objects and layer over any existing grain."""
    tree = palette[name].node_tree
    new, link = tree.nodes.new, tree.links.new
    p = tree.nodes["Principled BSDF"].inputs
    coord, mapping = new("ShaderNodeTexCoord"), new("ShaderNodeMapping")
    noise, bump = new("ShaderNodeTexNoise"), new("ShaderNodeBump")
    finish = new("ShaderNodeMapRange")
    for node, x, y in ((coord,-1320,-660), (mapping,-1100,-660), (noise,-850,-660),
                       (finish,-530,-520), (bump,-260,-820)):
        node.location = (x, y)
    mapping.inputs["Scale"].default_value = scale
    noise.inputs["Scale"].default_value = 1
    noise.inputs["Detail"].default_value = 2
    noise.inputs["Distortion"].default_value = .32
    link(coord.outputs["Object"], mapping.inputs["Vector"])
    link(mapping.outputs["Vector"], noise.inputs["Vector"])
    finish.inputs["To Min"].default_value, finish.inputs["To Max"].default_value = rough
    link(noise.outputs["Fac"], finish.inputs["Value"])
    link(finish.outputs["Result"], p["Roughness"])
    bump.inputs["Strength"].default_value = .28
    bump.inputs["Distance"].default_value = depth
    if p["Normal"].is_linked:
        link(p["Normal"].links[0].from_socket, bump.inputs["Normal"])
    link(noise.outputs["Fac"], bump.inputs["Height"])
    link(bump.outputs["Normal"], p["Normal"])
    if tint:
        ramp = new("ShaderNodeValToRGB")
        ramp.location = (-530, 50)
        color = p["Base Color"].default_value[:3]
        for end, sign in zip(ramp.color_ramp.elements, (-1, 1)):
            end.position = .50 + .22*sign
            end.color = (*[c*(1+sign*tint) for c in color], 1)
        link(noise.outputs["Fac"], ramp.inputs[0])
        link(ramp.outputs[0], p["Base Color"])


def _outline(x, y, radius, rng=None):
    # The radial offsets share a corner center on the handset. The journal
    # has four independently torn edges, finer than the setback of each leaf.
    edge = []
    for i, (sx, sy) in enumerate(((1,1), (-1,1), (-1,-1), (1,-1))):
        for j in range(10):
            a = (i+j/9)*pi/2
            edge.append((sx*x+radius*cos(a), sy*y+radius*sin(a)))
        if rng:
            dx, dy = cos(a), sin(a)
            length = 2*(x if i % 2 == 0 else y)
            u, v = edge[-1]
            drift = 0
            for k in range(1, 161):
                drift = .82*drift + rng.uniform(-.003, .003)
                h = drift + rng.uniform(-.002, .002)
                edge.append((u-dy*length*k/161+dx*h, v+dx*length*k/161+dy*h))
    return edge


def _journal(page):
    rng = Random(534)
    stock, = _parts(page, "Pages")
    punches = _parts(page, "Punch")
    count, pitch, top = 9, .007, .235
    stock.scale.z = 1 - count*pitch/.19
    stock.location.z -= count*pitch/2
    # Opposite winding punches real apertures through the extruded leaves.
    holes = [[(p.location.x+.054*cos(a), p.location.y-.054*sin(a))
              for a in angles(24)] for p in punches]
    for i in range(count):
        data = bpy.data.curves.new("Deckled stock", 'CURVE')
        data.dimensions, data.fill_mode = '2D', 'BOTH'
        data.extrude, data.bevel_depth, data.bevel_resolution = .0029, .0005, 0
        data.materials.append(palette["Paper"])
        edge = _outline(2.12+rng.uniform(-.008,.008), 2.825+rng.uniform(-.009,.009), .09, rng)
        for line in [edge] + holes:
            s = data.splines.new('POLY')
            s.points.add(len(line)-1)
            for point, (x, y) in zip(s.points, line):
                point.co = (x,y,0,1)
            s.use_cyclic_u = True
        obj("Black drawing paper", data, page, (0,0,top-(i+.5)*pitch))

    for p in punches:
        p.location.z = top-count*pitch
        lip = ((.051, .222), (.075, .231), (.069, .2355), (.056, .239), (.051, .236))
        surface("Compressed punch rim", [[(r*cos(t),r*sin(t),z) for t in angles(24)]
                                         for r,z in lip], "Paper", page,
                (p.location.x,p.location.y,0), loop=True)
    for wire in _parts(page, "Coil"):
        wire.data.bevel_depth = .013
        wire.data.materials[0] = palette["Burnished wire"]
        wire.data.resolution_u = 10
        path = wire.data.splines[0].bezier_points
        y = path[-1].co.y
        path.add(1)
        for p,(x,z) in zip(path, ((-2.18,-.05),(-2.425,.18),(-2.22,.39),
                                 (-2.05,.319),(-2.034,.177))):
            p.co, p.radius = (x,y,z), 1
            p.handle_left_type = p.handle_right_type = 'AUTO'
        wire.location.y = -.021
        obj("Return wire", wire.data, page, (0,.021,0))


def _ink(desk):
    # Both original Ink curves stay under shots.desk_action. The same tangent
    # and width at the turn close the notch without an early dot or third key.
    ink = _finish("Wet gel", "Jade", .18, coat=.68)
    a, bend, end = desk.points
    turn = ((bend-a).normalized() + (end-bend).normalized()).normalized()
    widths = ((0,.77,.94,1.04,1.09), (1.09,1.06,1,.97,.91,.85,.77,.56,0))
    for i, stroke in enumerate(desk.strokes):
        a, b = desk.points[i:i+2]
        data = stroke.data
        data.materials[0] = ink
        data.bevel_depth, data.bevel_resolution = .023, 4
        data.bevel_factor_end = 0
        data.bevel_factor_mapping_end = 'SPLINE'
        stroke.location.z, stroke.scale.z = .2353, .125
        s = data.splines[0]
        s.resolution_u, s.use_smooth = 10, True
        n = len(widths[i])-1
        s.bezier_points.add(n-1)
        step = (b-a)/n
        joint = 0 if i else n
        for k, point in enumerate(s.bezier_points):
            p = a.lerp(b, k/n)
            p.z = 0
            tangent = turn*step.length*.42 if k == joint else step/3
            point.co, point.radius = p, widths[i][k]
            point.handle_left_type = point.handle_right_type = 'FREE'
            point.handle_left, point.handle_right = p-tangent, p+tangent


def _pen(pen):
    shaft, = _parts(pen, "Nib")
    point, = _parts(shaft, "Point")
    barrel, = _parts(shaft, "Barrel")
    # Turn a sleeve around the original refill. The ball meets the page below
    # the keyed contact plane without moving the nib or either grip anchor.
    point.scale = (.65, .65, .95)
    oval("Roller ball", (0,0,-.001), (.0135,)*3, "Turned steel", shaft)
    profile = ((.004,.012), (.012,.016), (.052,.018), (.056,.023), (.075,.027),
               (.081,.032), (.093,.032), (.099,.039), (.228,.087), (.248,.095),
               (.259,.097), (.272,.097), (.276,.092), (.285,.092), (.289,.097),
               (.305,.097), (.31,.093), (.32,.093), (.325,.097), (.44,.097))
    surface("Socket and collar", [[(r*cos(t),r*sin(t),z) for t in angles(48)]
                                  for z,r in profile], "Turned steel", shaft)
    for band in _parts(shaft, "Ferrule"):
        band.data.materials[0] = palette["Burnished wire"]
        band.data.bevel_resolution = 6
        band.data.use_fill_caps = True

    # Cut the diamonds inward. The peaks retain the original .097 grip radius.
    barrel.data.materials[0] = palette["Lacquer"]
    path = barrel.data.splines[0].bezier_points
    path.add(2)
    for p,z,r in zip(path, (.32,1.51,1.534,3.43), (.92,.92,1,1)):
        p.co, p.radius = (0,0,z), r
        p.handle_left_type = p.handle_right_type = 'VECTOR'
    rings = []
    for j in range(129):
        phase = j*pi/4
        ring = []
        for a in angles(72):
            r = .097-.0025*(sin(9*a+phase)**6 + sin(9*a-phase)**6)
            ring.append((r*cos(a), r*sin(a), .436+j*.0085))
        rings.append(ring)
    surface("Diamond cut grip", rings, "Knurl", shaft, smooth=False)


def _phone(phone):
    # The edge starts outside the .929 half-width. No glass over the live rig.
    profile = ((.206,.134), (.253,.134), (.248,.142),
               (.236,.15), (.217,.155), (.206,.154))
    surface("Rounded cover glass", [[(x,y,z) for x,y in _outline(.724,1.7135,r)]
                                     for r,z in profile], "Obsidian", phone, loop=True)
    box("Side key recess", (1.009,.42,0), (.025,.54,.092), "Graphite", phone, .01)
    box("Side key", (1.022,.42,0), (.024,.482,.065), "Turned steel", phone, .01)
    for button in _parts(phone, "Button"):
        button.data.materials[0] = palette["Turned steel"]
    oval("Receiver lens seat", (.166,1.763,.171), (.039,.039,.005), "Knurl", phone)
    oval("Receiver lens", (.166,1.763,.175), (.03,.03,.007), "Obsidian", phone)


def _skin(desk):
    # Local joint coordinates and a falloff mask interpolate across subdivision.
    # Only the thumb hinges and writing index face the camera. No vertex moves.
    joints = ((desk.phone, "Phone grip", [((-1.32,-.25,.25), (.45,.9,-.08))]),
              (desk.pen, "Writing grip", [((.82,-.425,1.09), (-.88,.23,-.37)),
                                          ((.49,.286,1.042), (-.46,-.31,-.82))]))
    for parent, name, axes in joints:
        grip, = _parts(parent, name)
        skin, = _parts(grip, "Palm, webbing and fingertips")
        field = skin.data.attributes.new("Finger folds", 'FLOAT_VECTOR', 'POINT')
        for v, sample in zip(skin.data.vertices, field.data):
            offsets = [(v.co-V(p), V(axis)) for p,axis in axes]
            d, axis = min(offsets, key=lambda pair: pair[0].length_squared)
            u = .5+d.dot(axis)+.01*sin(11*d.x+7*d.y)
            sample.vector = (u, max(0, min(.42, (.37-d.length)*4)), 0)
    tree = palette["Clay"].node_tree
    new, link = tree.nodes.new, tree.links.new
    attr, split = new("ShaderNodeAttribute"), new("ShaderNodeSeparateXYZ")
    fold, bump = new("ShaderNodeValToRGB"), new("ShaderNodeBump")
    attr.location, split.location = (-1200,-1300), (-950,-1300)
    fold.location, bump.location = (-730,-1300), (-310,-1230)
    attr.attribute_name = "Finger folds"
    link(attr.outputs["Vector"], split.inputs[0])
    link(split.outputs["X"], fold.inputs[0])
    ramp = fold.color_ramp
    ramp.elements[0].color = (1,1,1,1)
    for x,h in ((.447,1),(.46,.51),(.474,1),(.488,1),(.501,.04),(.517,1)):
        ramp.elements.new(x).color = (h,h,h,1)
    normal = tree.nodes["Principled BSDF"].inputs["Normal"]
    bump.inputs["Distance"].default_value = .009
    link(split.outputs["Y"], bump.inputs["Strength"])
    link(fold.outputs[0], bump.inputs["Height"])
    link(normal.links[0].from_socket, bump.inputs["Normal"])
    link(bump.outputs["Normal"], normal)


def detail(interior):
    """Finish the desk in its active collection before visibility and motion keys."""
    _finish("Turned steel", "Steel", .21, 1)
    _finish("Burnished wire", "Bronze", .26, 1)
    _finish("Obsidian", "Graphite", .12, coat=.85)
    _finish("Lacquer", "Pine", .31, coat=.35)
    knurl = _finish("Knurl", "Steel", .31, 1)
    color = knurl.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
    color.default_value = (*[c*.36 for c in color.default_value[:3]], 1)
    _grain("Desk", (6,110,24), (.40,.74), .003)
    _grain("Paper", (24,95,50), (.67,.99), .0036, .24)
    _grain("Turned steel", (18,18,162), (.13,.30), .0007)
    _grain("Clay", (104,104,104), (.42,.73), .0018, .055)
    _grain("Nail", (48,56,48), (.25,.44), .0009)
    _journal(interior.page)
    _ink(interior)
    _pen(interior.pen)
    _phone(interior.phone)
    _skin(interior)
