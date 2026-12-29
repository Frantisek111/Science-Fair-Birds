"""Editable standard Birdfy Feeder Bamboo. The round perch is tangent to Z=0."""
from math import cos, pi, sin
from random import Random

import world as w


def _timber(name, axis, dark="aa6730", light="f7cf8e"):
    """Align the same fibre field with the cut, including on rounded ends."""
    mat = w.paint(name, light, texture=1)
    nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
    base = {n.bl_idname: n for n in nodes}
    noise = base["ShaderNodeTexNoise"]
    ramp = base["ShaderNodeValToRGB"]
    bump = base["ShaderNodeBump"]
    for stop, tint in zip(ramp.color_ramp.elements, (dark, light)):
        stop.color = (*w.rgb(tint), 1)
    coord = nodes.new("ShaderNodeTexCoord")
    coord.location = (-1110, 0)
    cut = nodes.new("ShaderNodeMapping")
    cut.location = (-880, 0)
    scale = [26, 26, 26]
    scale[axis] = 1.15
    cut.inputs["Scale"].default_value = scale
    link(coord.outputs["Object"], cut.inputs["Vector"])
    link(cut.outputs["Vector"], noise.inputs["Vector"])
    noise.noise_dimensions = '4D'
    noise.inputs["Detail"].default_value = 3.5
    noise.inputs["Distortion"].default_value = .12
    offset = nodes.new("ShaderNodeObjectInfo")
    offset.location = (-880, -450)
    link(offset.outputs["Random"], noise.inputs["W"])
    bump.inputs["Strength"].default_value = .16
    bump.inputs["Distance"].default_value = .005
    polish = nodes.new("ShaderNodeMapRange")
    polish.location = (-300, 20)
    polish.inputs["To Min"].default_value = .64
    polish.inputs["To Max"].default_value = .34
    link(noise.outputs["Fac"], polish.inputs["Value"])
    link(polish.outputs["Result"], nodes["Principled BSDF"].inputs["Roughness"])


def _finishes():
    _timber("Bamboo face", 2)
    _timber("Bamboo cheeks", 0)
    _timber("Bamboo perch", 1, "b6783f", "ffda99")
    _timber("Ebonised siding", 2, "141519", "333436")
    w.paint("Graphite lid", "303135", rough=.52, texture=62)
    w.paint("Black gasket", "101215", rough=.59)
    w.paint("Silver trim", "c4c6c7", metal=1, rough=.26)
    w.paint("Laser mark", "713a17", rough=.78)
    w.paint("Camera fascia", "141619", rough=.135)
    w.paint("Smoke sensor", "232429", rough=.085)
    w.paint("Lens barrel", "37383a", metal=1, rough=.32)
    w.paint("Blued iris", "28576b", metal=1, rough=.19)
    w.paint("Aperture", "030810", rough=.17)
    glass = w.paint("Optical glass", "8ccfee", rough=.055)
    shader = glass.node_tree.nodes["Principled BSDF"]
    shader.inputs["Transmission Weight"].default_value = 1
    shader.inputs["IOR"].default_value = 1.52
    # Keep both sides of the clear sheet out of the three-bounce refraction budget.
    pane = w.paint("Clear polycarbonate", "cedde3", metal=1, rough=.13)
    pane.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .06

    mix = w.paint("Packed grain", "946234", rough=.68, texture=64)
    ramp = next(n.color_ramp for n in mix.node_tree.nodes
                if n.bl_idname == "ShaderNodeValToRGB")
    ramp.elements[0].color = (*w.rgb("38251e"), 1)
    ramp.elements[1].color = (*w.rgb("edcc8c"), 1)
    ramp.elements.new(.49).color = (*w.rgb("90603d"), 1)


def _shell(name, parent, mat, sections, bevel=.006, loop=False):
    """Loft rounded rectangles given as (height, half width, half depth, radius)."""
    rings = []
    for z, x, y, r in sections:
        ring = []
        for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for j in range(9):
                a = (i + j / 8) * pi / 2
                ring.append((sx * (x-r) + r*cos(a), sy * (y-r) + r*sin(a), z))
        rings.append(ring)
    return w.surface(name, rings, mat, parent, bevel=bevel, loop=loop)


def _cabinet(root):
    # Standard version without the extension. 283 x 280 x 320 mm at .015 units/mm.
    w.box("Flat rain lid", (2.145, 0, 4.26), (3.80, 4.20, .18),
          "Graphite lid", root, .018)
    w.box("Rear wall", (3.86, 0, 1.86), (.16, 3.2, 4.62), "Ebonised siding", root)
    w.box("Bamboo faceboard", (2.105, 0, 2.165), (.16, 1.36, 4.01),
          "Bamboo face", root, .018)
    w.box("Seed tray", (1.99, 0, -.23875), (3.58, 3.2, .4225),
          "Bamboo cheeks", root, .012)
    w.box("Front apron", (.168, 0, -.213), (.064, 3.2, .474),
          "Bamboo perch", root, .009)
    for s in (-1, 1):
        w.box("Side panel", (2.91, s*1.68, 1.86), (2.06, .16, 4.62),
              "Ebonised siding", root, .015)
        w.box("Perch cheek", (.84, s*1.68, -.178), (2.08, .16, .544),
              "Bamboo cheeks", root, .014)
        w.box("Window channel", (2.09, s*1.575, 2.085), (.11, .05, 4.17),
              "Bamboo face", root, .006)
        w.box("Seed divider", (2.9825, s*.63, 2.085), (1.595, .10, 4.17),
              "Bamboo face", root)
    rail = [[(.115*sin(a), y, .115*cos(a)) for a in w.angles(48)]
            for y in (-1.75, 1.75)]
    w.surface("Landing rail", rail, "Bamboo perch", root, (0, 0, -.115), bevel=.006)
    w.box("Pole socket", (3.23, 0, -.51), (.72, .8, .14), "Graphite lid", root, .024)
    w.surface("Mounting pole", [[(.22*cos(a), .22*sin(a), z) for a in w.angles(36)]
                               for z in (-14, -.55)], "Graphite lid", root, (3.23, 0, 0))


def _kernels(parent, grain, rng, pos, side):
    """Batch one strip of real husks. Link strips instead of filling the volume."""
    verts, faces, shades = [], [], []
    palette = (0, 0, 1, 1, 2, 2 if side < 0 else 0)
    for j in range(6):
        for i in range(13):
            y = (i-6)*.066 + rng.uniform(-.015, .015)
            z = (j-2.5)*.067 + rng.uniform(-.016, .016)
            a, scale = rng.uniform(-pi, pi), rng.uniform(.72, 1.17)
            c, s = cos(a), sin(a)
            start = len(verts)
            for v in grain.vertices:
                x, u, h = v.co * scale
                verts.append((x, y + u*c-h*s, z + h*c+u*s))
            faces.extend(tuple(start+k for k in p.vertices) for p in grain.polygons)
            shades.extend([rng.choice(palette)] * len(grain.polygons))
    patch = w.mesh("Seed layer", verts, faces, "Oat", parent, pos)
    for mat in ("Husk", "Straw"):
        patch.data.materials.append(w.palette[mat])
    patch.data.polygons.foreach_set('material_index', shades)
    return patch


def _bin(root, side):
    parent = w.obj("Seed bin", parent=root, pos=(0, side*1.115, 0))
    w.box("Sliding clear panel", (2.085, 0, 2.19), (.032, .9, 3.96),
          "Clear polycarbonate", parent, .006)
    bank = w.box("Seed mass", (2.965, 0, 1.876), (1.63, .878, 3.80),
                 "Packed grain", parent, .008)
    for v in bank.data.vertices:
        if v.co.z > 0:
            v.co.z += .11*v.co.y*side
    grain = w.oval("Loose kernel", (1.34, .18*side, 0), (.027, .028, .044),
                   "Straw", parent, taper=.18, n=8)
    grain.rotation_euler.x = pi/2
    rng = Random(31 + side)
    layers = []
    for row in range(9):
        pos = (2.135, 0, .177 + .42*row)
        if row < 2:
            strip = _kernels(parent, grain.data, rng, pos, side)
            layers.append(strip.data)
        else:
            strip = w.obj("Seed layer", layers[row % 2], parent, pos)
            strip.rotation_euler.x = pi if row % 3 else 0
        strip.scale.z = 1.05
        if row == 8:
            strip.rotation_euler.x += .11*side
    slope = w.box("Seed discharge", (1.935, 0, .005), (.43, .878, .065),
                  "Packed grain", parent, .004)
    for v in slope.data.vertices:
        if v.co.z > 0:
            v.co.z += .18*v.co.x
    spill = w.obj("Outflow", layers[0], parent, (1.935, 0, .042))
    spill.rotation_euler.y = pi/2 - .18


def _camera(root):
    # Local XY lies on the vertical faceboard. Positive Z projects toward the rail.
    face = w.obj("Camera module", parent=root, pos=(2.025, 0, 1.18))
    face.rotation_euler = (pi/2, 0, -pi/2)
    mark = w.bpy.data.curves.new("Burnt lettering", "FONT")
    mark.body = "Birdfy"
    mark.align_x = mark.align_y = 'CENTER'
    mark.size, mark.extrude, mark.bevel_depth = .22, .002, .001
    mark.materials.append(w.palette["Laser mark"])
    w.obj("Maker inscription", mark, face, (0, .86, -.001))

    _shell("Mount seal", face, "Black gasket", [
        (-.01, .415, .68, .196), (.014, .415, .68, .196)])
    _shell("Silver bezel", face, "Silver trim", [
        (.01, .364, .631, .151), (.01, .408, .673, .19),
        (.057, .408, .673, .19), (.057, .364, .631, .151)], loop=True)
    _shell("Recessed face", face, "Camera fascia", [
        (.012, .37, .637, .157), (.041, .37, .637, .157)])
    sensor = w.obj("Motion detector", parent=face, pos=(0, .284, .039))
    _shell("Sensor surround", sensor, "Lens barrel", [
        (0, .309, .228, .089), (.03, .29, .207, .083)])
    _shell("Smoked sensor window", sensor, "Smoke sensor", [
        (.028, .281, .196, .08), (.049, .265, .18, .076)], bevel=.011)
    for s in (-1, 1):
        port = w.oval("Light port", (s*.255, -.032, .041), (.032, .032, .012),
                      "Silver trim", face)
        w.oval("Diffuser", (0, 0, .011), (.023, .023, .005), "Straw", port, n=16)

    # The turned rings use the Y axis. The lens apex sits at (1.84, 0, .91).
    lens = w.obj("Objective", parent=face, pos=(0, -.27, .022))
    lens.rotation_euler.x = -pi/2
    w.ring(lens, .166, .076, .067, -.048, "Black gasket")
    w.ring(lens, .145, .047, .057, -.093, "Lens barrel")
    w.ring(lens, .143, .014, .013, -.121, "Silver trim")
    w.ring(lens, .121, .029, .036, -.119, "Aperture")
    w.oval("Aperture", (0, -.083, 0), (.135, .012, .135), "Aperture", lens, n=40)
    w.ring(lens, .079, .032, .012, -.095, "Blued iris")
    w.oval("Convex front element", (0, -.132, 0), (.117, .031, .117),
           "Optical glass", lens, n=48)


def make():
    """Add the static feeder after world.feeder() creates the animated seed."""
    w.group("03 | Bamboo feeder")
    _finishes()
    root = w.obj("Bamboo feeder")
    _cabinet(root)
    for side in (-1, 1):
        _bin(root, side)
    _camera(root)
    return root
