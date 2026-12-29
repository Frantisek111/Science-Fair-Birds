"""Camera and seed hopper for the cedar tray. Call make() after world.feeder()."""
from math import cos, pi, sin
from random import Random

import world as w


def _finishes():
    w.paint("Porcelain enamel", "f7ebce", rough=.34, texture=88)
    w.paint("Pine lacquer", "145349", rough=.29, texture=75)
    w.paint("Deep pine", "092e2c", rough=.42)
    w.paint("Rubber seal", "101e21", rough=.62)
    w.paint("Lens barrel", "28363c", metal=1, rough=.31)
    w.paint("Blued iris", "28576b", metal=1, rough=.19)
    w.paint("Aperture", "030810", rough=.17)

    # Vary the polish, preserving the linear reflectance of the brass.
    brass = w.paint("Satin brass", "f2dca0", metal=1, rough=.26)
    nodes, link = brass.node_tree.nodes, brass.node_tree.links.new
    grain = nodes.new("ShaderNodeTexNoise")
    grain.location = (-640, -100)
    grain.inputs["Scale"].default_value = 48
    finish = nodes.new("ShaderNodeMapRange")
    finish.location = (-380, -100)
    finish.inputs["To Min"].default_value = .16
    finish.inputs["To Max"].default_value = .36
    link(grain.outputs["Fac"], finish.inputs["Value"])
    link(finish.outputs["Result"], nodes["Principled BSDF"].inputs["Roughness"])

    for name, tint, ior in (("Optical glass", "8ccfee", 1.52),
                            ("Seed window", "fff9eb", 1.42)):
        glass = w.paint(name, tint, rough=.055)
        shader = glass.node_tree.nodes["Principled BSDF"]
        shader.inputs["Transmission Weight"].default_value = 1
        shader.inputs["IOR"].default_value = ior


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


def _hopper(root):
    # Grain centres start at |Y|=.27 and the longest husks extend another .111.
    # Keep the boot inside that gap up to the top of the animated seed hop.
    _shell("Compression gasket", root, "Rubber seal", [
        (-.028, .26, .154, .065), (.009, .26, .154, .065)])
    _shell("Saddle", root, "Deep pine", [
        (.006, .25, .145, .06), (.136, .24, .145, .06),
        (.155, .25, .23, .08), (.189, .26, .483, .12)])
    _shell("Flared discharge lip", root, "Pine lacquer", [
        (.158, .245, .49, .105), (.19, .28, .63, .132),
        (.24, .28, .65, .135), (.268, .264, .64, .13)], bevel=.012)
    _shell("Hopper ferrule", root, "Satin brass", [
        (.246, .274, .645, .13), (.27, .274, .645, .13)])
    _shell("Ivory seed hopper", root, "Porcelain enamel", [
        (.265, .252, .617, .128), (.32, .245, .61, .125),
        (.42, .257, .677, .125), (.54, .27, .72, .12),
        (1.60, .27, .72, .12), (1.73, .266, .707, .12),
        (1.82, .255, .675, .12), (1.915, .225, .47, .12),
        (1.965, .21, .22, .10)])


def _canopy(root):
    # Sweep XZ sections from +Y to -Y. The arched eaves also draw back in X.
    def layer(name, mat, width, inset, bottom, top, bevel):
        rings = []
        for i in range(49):
            y = width * (1 - i/24)
            u = (y/1.14)**2
            z = 1.94 - .28*u
            front, back = -.62 + .105*u + inset, .54 - .045*u - inset
            rings.append([(front, y, z+bottom), (back, y, z+bottom),
                          (back, y, z+top), (front, y, z+top)])
        w.surface(name, rings, mat, root, bevel=bevel)

    layer("Under eaves", "Deep pine", 1.11, .037, 0, .057, .017)
    layer("Rolled rain edge", "Satin brass", 1.14, 0, .055, .091, .011)
    layer("Crowned weather cap", "Pine lacquer", 1.129, .012, .089, .18, .028)


def _window(root, side):
    # In each window's local frame +Z points out, +Y points up the hopper.
    port = w.obj("Seed level", parent=root, pos=(0, side*.72, 1.058))
    port.rotation_euler = (pi/2, 0, pi if side > 0 else 0)
    _shell("Window bed", port, "Deep pine", [
        (-.018, .157, .51, .15), (.02, .157, .51, .15)])
    _shell("Window reveal", port, "Pine lacquer", [
        (.016, .123, .465, .118), (.016, .158, .508, .15),
        (.092, .15, .494, .145), (.092, .123, .465, .118)], loop=True)
    _shell("Sight glass rim", port, "Satin brass", [
        (.09, .118, .461, .114), (.09, .142, .486, .136),
        (.108, .142, .486, .136), (.108, .118, .461, .114)], loop=True)
    _shell("Clear inspection pane", port, "Seed window", [
        (.083, .124, .47, .118), (.096, .124, .47, .118)], bevel=.003)

    # Linked grains behind the pane, with a sloping fill line and headspace.
    rng = Random(31)
    grains = {}
    for row in range(7):
        for column in range(3):
            if row == 6 and column == 2:
                continue
            mat = rng.choice(("Oat", "Oat", "Husk", "Straw"))
            pos = ((column-1)*.071 + rng.uniform(-.005, .005),
                   -.377 + .103*row + .016*column + rng.uniform(-.009, .009), .047)
            if mat in grains:
                seed = w.obj("Stored grain", grains[mat], port, pos)
            else:
                seed = w.oval("Stored grain", pos, (.032, .052, .027), mat,
                              port, taper=.31, n=14)
                grains[mat] = seed.data
            seed.rotation_euler.z = rng.uniform(-.69, .69)
            seed.scale.y = rng.uniform(.91, 1.14)


def _camera(root):
    face = w.obj("Camera module", parent=root, pos=(-.27, 0, .96))
    face.rotation_euler = (pi/2, 0, -pi/2)
    slot = w.obj("Seed outlet", parent=face, pos=(0, -.62, -.02))
    _shell("Metering throat", slot, "Rubber seal", [
        (-.016, .413, .061, .055), (.016, .39, .046, .044)])
    for x, angle in ((-.23, 1.2), (-.12, -1.45), (.19, .94)):
        grain = w.oval("Seed at lip", (x, -.035, .023), (.023, .06, .021),
                       "Oat", slot, taper=.3, n=14)
        grain.rotation_euler.z = angle

    _shell("Weather seal", face, "Rubber seal", [
        (-.024, .376, .544, .318), (.023, .376, .544, .318)])
    _shell("Camera escutcheon", face, "Pine lacquer", [
        (.019, .366, .536, .31), (.053, .353, .523, .302),
        (.068, .33, .50, .29)])

    # world.ring turns around Y. Rotate that axis so negative Y faces the rail.
    lens = w.obj("Objective", parent=face, pos=(0, .08, 0))
    lens.rotation_euler.x = -pi/2
    w.ring(lens, .236, .097, .065, -.09, "Lens barrel")
    w.ring(lens, .251, .044, .034, -.13, "Satin brass")
    w.ring(lens, .207, .047, .035, -.131, "Lens barrel")
    w.ring(lens, .181, .022, .016, -.136, "Satin brass")
    w.oval("Aperture", (0, -.081, 0), (.19, .012, .19), "Aperture", lens, n=48)
    w.ring(lens, .115, .04, .012, -.092, "Blued iris")
    w.oval("Convex front element", (0, -.132, 0), (.184, .038, .184),
           "Optical glass", lens, n=64)

    for side in (-1, 1):
        head = w.oval("Brass screw", (side*.233, -.29, .067),
                      (.034, .034, .013), "Satin brass", face)
        head.rotation_euler.z = side*.67
        w.box("Slot", (0, 0, .012), (.049, .008, .004), "Deep pine", head, .001)
    for i in range(-2, 3):
        w.oval("Microphone port", (i*.041, -.324, .068),
               (.012, .012, .004), "Rubber seal", face, n=12)


def make():
    """Add the static housing without reparenting the tray or its animated seed."""
    w.group("03 | Feeder camera")
    _finishes()
    root = w.obj("Hopper and camera", pos=(1.66, 0, 0))
    _hopper(root)
    _canopy(root)
    for side in (-1, 1):
        _window(root, side)
    _camera(root)
    return root
