"""Dark handset artwork. The bird in Live is the original keyed Blender rig."""

from math import cos, sin, tau
from os import environ
from pathlib import Path
from random import Random

import bpy

from world import rgb


def _pixel(name, color, horizon=None):
    """Unlit screen color. The night sky rises from a dim strip at the horizon."""
    mat = bpy.data.materials.new("Display • " + name)
    mat.diffuse_color = (*rgb(color), 1)
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    output = tree.nodes.new("ShaderNodeOutputMaterial")
    light = tree.nodes.new("ShaderNodeEmission")
    light.location.x = -220
    light.inputs["Color"].default_value = mat.diffuse_color
    tree.links.new(light.outputs[0], output.inputs["Surface"])
    if horizon:
        coords = tree.nodes.new("ShaderNodeTexCoord")
        coords.location.x = -890
        axes = tree.nodes.new("ShaderNodeSeparateXYZ")
        axes.location.x = -700
        sky = tree.nodes.new("ShaderNodeValToRGB")
        sky.location.x = -520
        low, high = sky.color_ramp.elements
        low.position, low.color = .24, (*rgb(horizon), 1)
        high.color = mat.diffuse_color
        tree.links.new(coords.outputs["Generated"], axes.inputs[0])
        tree.links.new(axes.outputs["Y"], sky.inputs["Fac"])
        tree.links.new(sky.outputs["Color"], light.inputs["Color"])
    return mat


class _Picture:
    """One shallow, editable mesh per little camera view, with local XY coordinates."""

    def __init__(self, colors):
        self.colors = colors
        self.vertices, self.faces, self.materials = [], [], []

    def shape(self, shade, z, points):
        first = len(self.vertices)
        self.vertices.extend((x, y, z) for x, y in points)
        self.faces.append(tuple(range(first, len(self.vertices))))
        self.materials.append(shade)

    def oval(self, shade, z, x, y, rx, ry):
        self.shape(shade, z, [(x + rx*cos(tau*i/20), y + ry*sin(tau*i/20))
                             for i in range(20)])

    def attach(self, parent, label, size, offset):
        mesh = bpy.data.meshes.new(label)
        mesh.from_pydata(self.vertices, [], self.faces)
        for material in self.colors.values():
            mesh.materials.append(material)
        index = {name: i for i, name in enumerate(self.colors)}
        mesh.polygons.foreach_set("material_index", [index[s] for s in self.materials])
        mesh.update()
        obj = bpy.data.objects.new(label, mesh)
        parent.users_collection[0].objects.link(obj)
        obj.parent = parent
        obj.scale = (*size, 1)
        obj.location = offset
        obj.visible_shadow = obj.visible_diffuse = obj.visible_glossy = False


def _hills(pic, rng):
    # Keep the middle lower so the beak and eye have a clean, quiet background.
    for band, (shade, base) in enumerate((("ridge", .40), ("pine", .27), ("fir", .14))):
        layer = .0006 * (band + 1)
        line = []
        for i in range(51):
            x = .016 + .968*i/50
            y = base + .17*(2*x-1)**2 + .055*sin(9*x+2*band)
            line.append((x, y))
            if 1 < i < 49:
                height = rng.uniform(.048, .17)
                for step in range(3):
                    w = .014 * (1 - .25*step)
                    lo = y-.016+height*.24*step
                    pic.shape(shade, layer, [(x-w, lo), (x+w, lo), (x, lo+height*.56)])
        pic.shape(shade, layer, [(.016, .052), (.984, .052), *reversed(line)])
    for _ in range(13):
        x, y = rng.choice((.14, .86)) + rng.uniform(-.096, .096), rng.uniform(.23, .83)
        radius = rng.uniform(.0015, .004)
        pic.oval("glint", .0021, x, y, radius, 1.4*radius)


def _moment(pic, number, robin=False):
    # Three tiny static illustrations of the same encounter. No dates, counts
    # or thumbnails of a real person's camera roll are needed for the story.
    x, y = ((.56, .47), (.62, .39), (.49, .405))[number]
    facing = -1 if number == 2 else 1
    pic.shape("reed", .0024, [(.05, .09), (.95, .09), (.95, .15), (.05, .15)])
    for foot in (-.04, .055):
        pic.shape("black", .0026, [(x+foot, .15), (x+foot+.02, .15), (x+foot+.03, y)])
    if robin:
        # A russet face, pale belly and short brown tail stay recognisable
        # in the tiny gallery tiles. Only the live panel holds the 3D model.
        head = x + facing*.128
        top = y + (.048 if number == 2 else .129)
        pic.shape("umber", .0029, [(x-facing*.12, y-.055), (x-facing*.397, y-.116),
                                   (x-facing*.391, y-.05), (x, y+.024)])
        pic.oval("cream", .0031, x, y, .19, .155)
        pic.oval("umber", .0032, x-facing*.042, y+.056, .161, .122)
        pic.oval("umber", .0033, head, top, .124, .132)
        pic.shape("black", .0034, [(head, top+.04), (head+facing*.205, top-.003),
                                   (head, top-.027)])
        pic.oval("russet", .0036, head+.041*facing, top-.024, .093, .119)
        pic.oval("russet", .0037, x+.114*facing, y+.02, .094, .122)
        wing = y + (.32 if number == 0 else .039)
        pic.shape("umber", .004, [(x+.05*facing, y+.07), (x-.271*facing, wing),
                                   (x-.145*facing, y-.045), (x, y-.012)])
        pic.oval("black", .0043, head+.039*facing, top+.019, .025, .028)
        pic.oval("white", .0044, head+.047*facing, top+.027, .008, .008)
        return
    pic.shape("blue", .0029, [(x-facing*.12, y-.04), (x-facing*.43, y-.10),
                              (x-facing*.40, y-.035), (x, y+.038)])
    pic.oval("breast", .0032, x, y, .197, .139)
    head = x + facing*.156
    top = y + (.042 if number == 2 else .117)
    pic.oval("white", .0034, head, top, .116, .118)
    pic.oval("blue", .0037, head-facing*.015, top+.083, .10, .052)
    pic.shape("black", .004, [(head-facing*.11, top+.035), (head+facing*.19, top-.023),
                             (head+facing*.02, top-.018), (head-facing*.11, top+.009)])
    pic.oval("black", .0043, head+facing*.032, top+.009, .021, .023)
    wing = y + (.33 if number == 0 else .048)
    pic.shape("blue", .0045, [(x+.058*facing, y+.07), (x-.24*facing, wing),
                            (x-.148*facing, y-.018), (x-.018*facing, y-.036)])
    pic.oval("white", .0048, x-.074*facing, y+.044, .014, .04)


def _header(phone, items, colors):
    path = Path(environ.get("WINDIR", "C:/Windows")) / "Fonts" / "seguisb.ttf"
    font = bpy.data.fonts.load(str(path), check_existing=True) if path.is_file() else None
    for item in items:
        if item.type != "FONT" or item.data.body not in {"Birdfy", "Live", "Moments"}:
            continue
        if font:
            item.data.font = font
        word = item.data.body
        item.data.materials[0] = colors["mint" if word == "Live" else "white"]
        if word == "Birdfy":
            item.data.align_x = "CENTER"
            item.location.x = 0
            item.data.size = .253
        elif word == "Live":
            item.location.x = .795
            item.data.size = .132
        else:
            item.data.size = .171
    menu = _Picture(colors)
    for y in (1.354, 1.394, 1.434):
        menu.shape("white", 0, [(-.797, y-.007), (-.683, y-.007),
                                (-.683, y+.007), (-.797, y+.007)])
    menu.shape("mint", 0, [(.72, -.54), (.765, -.49), (.72, -.44),
                            (.699, -.44), (.744, -.49), (.699, -.54)])
    menu.attach(phone, "Menu and Moments", (1, 1), (0, 0, .169))


def detail(phone, robin=False):
    """Call once after desk.make(), before the shot keys or visibility tracks."""
    colors = {k: _pixel(k, v) for k, v in {
        "ridge": "34516a", "pine": "193549", "fir": "102735", "reed": "987048",
        "glint": "eeb96e", "white": "edf8f7", "mint": "47e1d3", "blue": "3375b4",
        "black": "081621", "breast": "f6cf57",
    }.items()}
    if robin:
        colors.update(umber=_pixel("umber", "8e7358"),
                      russet=_pixel("russet", "f47d30"),
                      cream=_pixel("cream", "ecdcc5"))
    sky = _pixel("Night sky", "101e36", "547e91")
    items = list(phone.children)
    _header(phone, items, colors)
    panels = []
    for item in items:
        name = item.name.partition(".")[0]
        if name in {"Fir in live view", "Canopy", "Perch"}:
            bpy.data.objects.remove(item, do_unlink=True)
        elif name == "Live indicator":
            item.location.x = .503
            item.data.materials[0] = colors["mint"]
        elif name == "Rail in live view":
            item.data.materials[0] = bpy.data.materials["Bamboo cheeks"]
        elif name in {"Thumbnail", "Forest view"}:
            panels.append(item)
    bpy.context.view_layer.update()
    # Keep the three Moments ordered by screen position, followed by Live.
    panels.sort(key=lambda p: (p.name.startswith("Forest view"), p.location.x))
    for i, panel in enumerate(panels):
        live = panel.name.startswith("Forest view")
        panel.data.materials[0] = sky
        pic = _Picture(colors)
        _hills(pic, Random(822 + i))
        if not live:
            _moment(pic, i, robin)
        width, height, depth = panel.dimensions
        pic.attach(panel, "Treeline" if live else "Visit", (width, height),
                   (-width/2, -height/2, depth/2))
