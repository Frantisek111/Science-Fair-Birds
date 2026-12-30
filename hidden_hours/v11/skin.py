"""Metric skin detail and knitted sleeves for the two Studio hands."""
from math import cos, exp, pi, sin, tau
from types import SimpleNamespace

import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree


class _Surface:
    def __init__(self, title, tint, roughness):
        mat = self.mat = bpy.data.materials.new(title)
        mat.use_nodes = True
        mat.diffuse_color = (*tint, 1.)
        self.tree = mat.node_tree
        self.tree.nodes.clear()
        self.rows = {}
        self.bsdf = self.node("BsdfPrincipled", 0)
        self.feed(self.bsdf, "Base Color", mat.diffuse_color)
        self.feed(self.bsdf, "Roughness", roughness)
        self.feed(self.node("OutputMaterial", 1), "Surface", self.bsdf.outputs[0])

    def node(self, kind, column):
        n = self.tree.nodes.new("ShaderNode" + kind)
        n.location = (column*245, self.rows.get(column, 0))
        self.rows[column] = n.location.y - (510 if kind == "TexNoise" else 260)
        return n

    def feed(self, node, key, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, node.inputs[key])
        else:
            node.inputs[key].default_value = value

    def attr(self, name, output="Vector"):
        n = self.node("Attribute", -10)
        n.attribute_name = name
        return n.outputs[output]

    def components(self, source):
        n = self.node("SeparateXYZ", -9)
        self.feed(n, 0, source)
        return tuple(n.outputs)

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


def complexion(side):
    s = _Surface(side + " | Capillaries and keratin", (.47, .223, .14), .49)
    m = s.math
    rest = s.attr("Dermal position")
    tone = s.attr("Circulation", "Color")
    phase, fold_mask, whorl = s.components(s.attr("Flexion"))
    mottling = s.noise(rest, 91)
    pores = s.noise(rest, 2800)
    dry = s.noise(rest, 625)
    tint = s.mix((.68, .55, .50, 1.), (1.19, 1.24, 1.25, 1.), mottling, -5)
    tone = s.mix(tone, tint, .72, -4, "MULTIPLY")
    # Fine changes of pigment belong below the pore relief. Keep the spots
    # fixed to the rest mesh even as the web expands.
    flecks = m("SUBTRACT", s.noise(rest, 414), .665, -7)
    flecks = m("MULTIPLY", m("MAXIMUM", flecks, 0., -6), 1.32, -5)
    tone = s.mix(tone, (.19, .067, .031, 1.), flecks, -3)
    # One main flexion line per joint and a softer offset echo. The phase
    # follows the finger through all three bones, including the inside bend.
    warp = m("MULTIPLY", m("SUBTRACT", dry, .5, -7), .055, -6)
    wave = m("MULTIPLY", m("ADD", phase, warp, -5), pi, -4)
    lines = []
    for angle, exponent in ((wave, 172.), (m("ADD", wave, .19, -4), 315.)):
        base = m("ABSOLUTE", m("COSINE", angle, None, -4), None, -3)
        lines.append(m("POWER", base, exponent, -3))
    folds = m("ADD", lines[0], m("MULTIPLY", lines[1], .45, -3), -3)
    folds = m("MULTIPLY", folds, fold_mask, -2)
    tone = s.mix(tone, (.195, .064, .044, 1.), m("MULTIPLY", folds, .43, -2), -2)
    ridges = m("SINE", m("MULTIPLY", whorl, tau/.00048, -6), None, -5)
    relief = m("ADD", pores, m("MULTIPLY", ridges, .085, -4), -3)
    micro = s.bump(relief, .000064, .48, -2)
    normal = s.bump(m("SUBTRACT", 1., folds, -2), .00028, .68, -1, micro)
    pressure = s.node("Value", -4)
    pressure.label = "Pad compression"
    pressure.outputs[0].default_value = 0.
    blanch = m("MULTIPLY", pressure.outputs[0], s.attr("Pressure area", "Fac"), -3)
    tone = s.mix(tone, (.64, .36, .235, 1.), m("MULTIPLY", blanch, .33, -2), -1)
    rough = m("ADD", .34, m("MULTIPLY", dry, .30, -3), -1)
    s.bsdf.subsurface_method = 'RANDOM_WALK_SKIN'
    for key, value in (("Base Color", tone), ("Normal", normal), ("Roughness", rough),
                       ("IOR", 1.4), ("Subsurface Weight", .32),
                       ("Subsurface Scale", .00105), ("Subsurface Radius", (1., .48, .25))):
        s.feed(s.bsdf, key, value)
    return s.mat, pressure.outputs[0]


def finishes():
    nail = _Surface("Observer | Rose nail bed", (.45, .208, .177), .325)
    grain = nail.noise(nail.attr("Nail grain"), 1.)
    nail.feed(nail.bsdf, "Base Color", nail.attr("Nail bed", "Color"))
    nail.feed(nail.bsdf, "Normal", nail.bump(grain, .000017, .20, -1))
    nail.feed(nail.bsdf, "Coat Weight", .14)
    nail.feed(nail.bsdf, "Coat Roughness", .22)
    nail.feed(nail.bsdf, "Subsurface Scale", .00038)
    nail.feed(nail.bsdf, "Subsurface Weight", .23)
    edge = _Surface("Observer | Thin free edge", (.54, .354, .277), .38)
    fold = _Surface("Observer | Cuticle", (.393, .148, .104), .54)

    wool = _Surface("Observer | Moss grey merino", (.064, .084, .073), .83)
    m = wool.math
    yarn = wool.attr("Yarn metres")
    u, v, wear = wool.components(yarn)
    warp = m("MULTIPLY", u, tau/.0016, -8)
    weft = m("MULTIPLY", v, tau/.0013, -8)
    loops = m("COSINE", m("ADD", weft, m("COSINE", warp, None, -7), -6), None, -5)
    rib = m("COSINE", warp, None, -7)
    nap = wool.noise(yarn, 3300)
    yarn_top = m("ADD", m("MULTIPLY", rib, .38, -6), m("MULTIPLY", loops, .22, -4), -3)
    height = m("ADD", yarn_top, m("MULTIPLY", nap, .36, -4), -2)
    wool.feed(wool.bsdf, "Normal", wool.bump(height, .00017, .54, -1))
    dye = m("ADD", m("MULTIPLY", nap, .76, -4), wear, -3)
    wool.feed(wool.bsdf, "Base Color", wool.mix((.029, .042, .039, 1.),
                                               (.114, .14, .118, 1.), dye, -1))
    wool.feed(wool.bsdf, "Sheen Weight", .31)
    wool.feed(wool.bsdf, "Sheen Roughness", .81)
    return SimpleNamespace(nail=nail.mat, edge=edge.mat, cuticle=fold.mat, wool=wool.mat)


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
    rows = [(.034, .0245, .017, .0), (.020, .025, .0175, .0),
            (.016, .0275, .020, .09), (.0165, .031, .024, .17),
            (.018, .032, .025, .19), (.0205, .0315, .0248, .10)]
    for i in range(13):
        t = i/12
        rows.append((.022 + .038*t, .031 + .002*t, .024 + .002*t, .04*(1 - t)))
    rows += [(.061, .034, .027, .08), (.062, .033, .026, .06),
             (.063, .033, .026, .0)]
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
            rib = .00043*cos(48*a + sin(46*s + phase)) if welt else 0.
            furrow = .00055*cos(7*a + sin(70*s + phase)) + .00033*cos(12*a - 65*s - phase)
            fold = rib + furrow*(.48 if welt else 1.8)
            axis = rig.forearm * (s / -rig.forearm.y)
            point = axis + V(((width + fold)*cos(a), .0018*cos(3*a + phase) + .0013*rig.sign,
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


def nails(rig, materials, surface):
    """Fit the bed to the actual neutral skin, then rigidly bind to each tip."""
    tree = BVHTree.FromPolygons([v.co for v in surface.vertices],
                                [p.vertices[:] for p in surface.polygons])
    for digit in rig.digits:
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
        half = .71 * sum(radii)/2
        shift = (radii[1] - radii[0])/2
        pts, faces, coords, zones, tones = [], [], [], [], []
        steps = 16
        rows = (0., .028, .055, .074, .11, .23, .42, .62, .78, .87, .92, .966, 1.)
        for i, t in enumerate(rows):
            for j in range(steps + 1):
                u = 2*j/steps - 1
                base = .36 + .10*u*u + .012*u
                tip = .92 - .061*u*u + .009*rig.sign
                along = base + (tip - base)*t
                x = shift + u*half*(1 - .13*(1-t)**3 - .16*t**6)
                seed = start.lerp(end, along) + across*x
                hit = tree.ray_cast(seed + normal*.019, -normal, .033)[0]
                if hit is None:
                    # Near a very rounded corner, follow the nearest point
                    # on the same inspected skin instead of extending the bed.
                    hit = tree.find_nearest(seed + normal*.003, .005)[0]
                if hit is None or (hit - seed).length > .014:
                    raise ValueError(f"Check {rig.side} {digit.name} nail projection")
                height = .00021 + .00015*(1 - u*u) + .00014*t**5
                height -= .00031*u**12
                if i < 4:
                    height = (-.00026, .00032, .00038, .00014)[i] - .0003*u**8
                pts.append(hit + normal*height)
                coords.append((x/.00032, t*3, 0.))
                # Pink capillary bed under translucent keratin, a shallow
                # proximal crescent, and a less saturated band before the tip.
                moon = exp(-((t-.085+.18*u*u)/.098)**2)
                edge = .073*t**6 + .058*moon - .042*u**4
                rose = .022*sin(9*t + 1.3*u + digit.lengths[2]*230)
                tones.append((.449 + edge + rose, .203 + 1.32*edge - .36*rose,
                              .177 + 1.12*edge - .27*rose, 1.))
                if i and j:
                    k = len(pts) - 1
                    faces.append((k-steps-2, k-steps-1, k, k-1))
                    zones.append(2 if i <= 3 or j in (1, steps) else 1 if i >= 11 else 0)
        mesh = _mesh(rig.side + " | " + digit.name + " nail", pts, faces)
        grain = mesh.attributes.new("Nail grain", "FLOAT_VECTOR", "POINT")
        for item, coord in zip(grain.data, coords):
            item.vector = coord
        bed = mesh.attributes.new("Nail bed", "FLOAT_COLOR", "POINT")
        for item, tint in zip(bed.data, tones):
            item.color = tint
        obj = rig.attach(mesh, digit.bones[-1], (materials.nail, materials.edge, materials.cuticle), 1)
        for face, zone in zip(mesh.polygons, zones):
            face.material_index = zone
        wall = obj.modifiers.new("Free edge thickness", 'SOLIDIFY')
        wall.thickness = .00046
        wall.offset = -1.
        yield obj
