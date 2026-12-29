"""The observer's hand-held and desktop controls. Dimensions from INTERIOR.md."""
from math import cos, pi, radians, sin
from types import SimpleNamespace

import world as w


_CASE = "Device | Brushed graphite"
_EDGE = "Device | Diamond cut aluminium"
_BLACK = "Device | Black ceramic"
_SEAL = "Device | Rubber seal"
_DARK = "Device | Aperture"
_LENS = "Device | Coated lens"
_PANEL = "Device | Sleeping glass"
_PAD = "Device | Etched trackpad"
_CAP = "Device | PBT"
_PRINT = "Device | Inlay"


def _finish(name, color, metal, rough, pitch, depth):
    """Local strokes stay on the casing and caps as the controls move."""
    mat = w.paint(name, color, metal=metal, rough=rough, texture=1)
    tree = mat.node_tree
    nodes = {n.bl_idname: n for n in tree.nodes}
    coords = tree.nodes.new("ShaderNodeTexCoord")
    grain = tree.nodes.new("ShaderNodeVectorMath")
    grain.operation = 'MULTIPLY'
    coords.location, grain.location = (-1120, 0), (-880, 0)
    grain.inputs[1].default_value = pitch
    noise = nodes["ShaderNodeTexNoise"]
    noise.inputs["Detail"].default_value = 1.6
    tree.links.new(coords.outputs["Object"], grain.inputs[0])
    tree.links.new(grain.outputs[0], noise.inputs["Vector"])
    bump = nodes["ShaderNodeBump"]
    bump.inputs["Strength"].default_value = .14
    bump.inputs["Distance"].default_value = depth
    ramp = nodes["ShaderNodeValToRGB"]
    for stop, gain in zip(ramp.color_ramp.elements, (.89, 1.055)):
        stop.color = (*[c*gain for c in w.rgb(color)], 1)
    polish = tree.nodes.new("ShaderNodeMapRange")
    polish.location = (-300, -530)
    polish.inputs["To Min"].default_value = rough + .10
    polish.inputs["To Max"].default_value = rough - .10
    tree.links.new(noise.outputs["Fac"], polish.inputs["Value"])
    tree.links.new(polish.outputs["Result"], nodes["ShaderNodeBsdfPrincipled"].inputs["Roughness"])


def _materials():
    _finish(_CASE, "747980", 1., .32, (6, 235, 205), .00042)
    _finish(_CAP, "26282c", 0., .44, (142, 142, 142), .00047)
    _finish(_PAD, "50555b", 0., .48, (110, 108, 121), .00025)
    w.paint(_EDGE, "c4c6c7", metal=1, rough=.215)
    w.paint(_BLACK, "101216", rough=.205)
    w.paint(_SEAL, "17191c", rough=.69)
    w.paint(_DARK, "040509", rough=.57)
    w.paint(_LENS, "193448", metal=.75, rough=.095)
    inlay = w.paint(_PRINT, "e3dfd5", rough=.39, glow=.11)
    # Keep the legends legible in the hand's shadow without asking Cycles
    # to sample every individual letter as a light source.
    cycles = getattr(inlay, "cycles", None)
    if hasattr(cycles, "emission_sampling"):
        cycles.emission_sampling = 'NONE'
    panel = w.paint(_PANEL, "070a0f", rough=.23)
    panel.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .18


def _rim(width, height, radius, z, n=8, dy=0.):
    """One counterclockwise section of a rounded rectangle."""
    ring = []
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        x, y = sx*(width/2 - radius), sy*(height/2 - radius) + dy
        for j in range(n+1):
            angle = (k + j/n)*pi/2
            ring.append((x + radius*cos(angle), y + radius*sin(angle), z))
    return ring


def _slab(name, parent, pos, size, radius, material, roll, n=8):
    """Rolled arrises with a planar support loop on each flat face."""
    width, height, depth = size
    edge = min(roll, .43*depth, .6*radius)
    lower = [(1.26*edge, -depth/2)]
    for j in range(5):
        angle = j*pi/8
        lower.append((edge*(1-sin(angle)), -depth/2 + edge*(1-cos(angle))))
    profile = lower + [(inset, -z) for inset, z in reversed(lower)]
    rings = [_rim(width-2*d, height-2*d, radius-d, z, n) for d, z in profile]
    return w.surface(name, rings, material, parent, pos)


def _eyelet(parent, x, y, z, radius):
    """Concentric dark baffle, blue coating and pupil inside a polished edge."""
    for name, scale, h, finish in (("Lens seat", 1., .06, _DARK),
                                   ("Lens ring", .82, .095, _EDGE),
                                   ("Lens coating", .74, .14, _LENS),
                                   ("Aperture", .40, .16, _BLACK)):
        w.oval(name, (x, y, z), (radius*scale, radius*scale, radius*h),
               finish, parent, n=32)


def _phone():
    w.group("Study | Handset")
    phone = w.obj("phone", pos=(-2.85, -.39, .066))
    phone.rotation_euler.z = .11
    # A flat back, flush buttons and two proud metal rails let the hand
    # close around the nominal width all the way down to the desk.
    _slab("Back", phone, (0, 0, -.054), (1.125, 2.385, .024), .15, _CASE, .009, 14)
    _slab("Side band", phone, (0, 0, .005), (1.121, 2.381, .1), .148, _CASE, .004, 14)
    _slab("Cut rim", phone, (0, 0, .054), (1.125, 2.385, .010), .15, _EDGE, .003, 14)
    _slab("Ceramic bezel", phone, (0, 0, .061), (1.114, 2.374, .010),
          .145, _BLACK, .004, 14)
    for side, y, length in ((-1, .63, .18), (-1, .84, .18), (1, .70, .29)):
        for name, width, extra, x, finish in (("Button seal", .046, .01, .561, _SEAL),
                                              ("Inlaid switch", .038, 0., .5617, _CASE)):
            part = _slab(name, phone, (side*x, y, .001), (width, length+extra, .0016),
                         .45*width, finish, .0005, 5)
            part.rotation_euler.y = side*pi/2
    # Connector and paired grilles on the exposed lower edge.
    for width, h, y, finish in ((.149, .048, -1.1907, _EDGE),
                                (.141, .041, -1.1911, _DARK),
                                (.097, .009, -1.1915, _CASE)):
        port = _slab("Charging socket", phone, (0, y, .002), (width, h, .0016),
                     .44*h, finish, .0004)
        port.rotation_euler.x = pi/2
    for side in (-1, 1):
        for j in range(7):
            w.oval("Grille", (side*(.161 + j*.038), -1.1904, .002),
                   (.012, .0014, .012), _DARK, phone, n=14)
    _slab("Receiver", phone, (0, 1.154, .066), (.211, .015, .0018), .007, _DARK, .0006)
    _eyelet(phone, -.163, 1.154, .0655, .017)

    # The control coincides with the top of the sleeping display. The first
    # layer of screen art is .001 higher. Nothing covers its rounded corners.
    glass = w.obj("glass", parent=phone, pos=(0, 0, .068))
    w.surface("Black display", [_rim(1.044, 2.250, .102, z, 16) for z in (-.003, 0.)],
              _PANEL, glass, smooth=False)
    return phone, glass


def _base(deck):
    """The deck is open under the switches all the way down to the key bed."""
    for x in (-1.47, 2.67):
        for y in (-1.14, 1.64):
            _slab("Non-slip foot", deck, (x, y, .012), (.36, .141, .024), .067, _SEAL, .005)
    _slab("Lower pan", deck, (.60, .25, .079), (4.747, 3.307, .118), .163, _CASE, .033)
    _slab("Parting line", deck, (.60, .25, .133), (4.742, 3.302, .011),
          .16, _SEAL, .003)
    # Outer wall, bright rolled edge, palm rest, return down the key well.
    rings = [_rim(4.76-2*d, 3.32-2*d, .165-d, z, 12) for d, z in
             ((.005, .138), (0., .144), (0., .170), (.003, .177),
              (.009, .180), (.013, .180))]
    rings.extend(_rim(4.24+2*d, 1.715+2*d, .078+d, z, 12, dy=.39)
                 for d, z in ((.015, .18), (.006, .18), (.002, .178),
                              (0., .174), (0., .138)))
    w.surface("Deck and recessed keyboard", rings, _CASE, deck, (.60, .25, 0), loop=True)
    _slab("Keyboard bed", deck, (.60, .64, .139), (4.246, 1.72, .008), .078, _DARK, .001)
    _slab("Trackpad gasket", deck, (.60, -.75, .179), (1.945, .957, .006),
          .078, _SEAL, .001)
    _slab("Frosted trackpad", deck, (.60, -.75, .182), (1.921, .933, .004),
          .067, _PAD, .0015)
    # Two perforated speaker rails, batched into one mesh.
    verts, faces = [], []
    circle = w.angles(10)
    for side in (-1, 1):
        for j in range(34):
            for col in range(3):
                x = .60 + side*(2.24 + .036*(col-1))
                y = .018 + .037*j + .0185*(col % 2)
                base = len(verts)
                verts.extend((x+.009*cos(a), y+.009*sin(a), .1802) for a in circle)
                faces.append(tuple(range(base, base+len(circle))))
    w.mesh("Microperforations", verts, faces, _DARK, deck, smooth=False)


def _display(deck):
    w.group("Study | Hinged display")
    hinge = w.obj("hinge", parent=deck, pos=(.60, 1.87, .20))
    hinge.rotation_euler.x = radians(74)
    for x in (-1.72, 1.72):
        bearing = w.surface("Clutch", [[(r*cos(t), r*sin(t), h) for t in w.angles(32)]
                            for h, r in ((-.315, .064), (-.307, .071), (.307, .071), (.315, .064))],
                            _CASE, hinge, (x, 0., 0.))
        bearing.rotation_euler.y = pi/2
    _slab("Display housing", hinge, (0, 1.535, 0), (4.76, 3.070, .075),
          .142, _CASE, .017, 12)
    _slab("Gasket", hinge, (0, 1.535, .036), (4.733, 3.044, .010), .13, _SEAL, .003)
    _slab("Screen bezel", hinge, (0, 1.535, .041), (4.710, 3.021, .010),
          .122, _BLACK, .0035)
    _eyelet(hinge, 0., 3.002, .0455, .020)
    screen = w.obj("screen", parent=hinge, pos=(0, 1.535, .048))
    w.box("Sleeping screen", (0, 0, -.002), (4.58, 2.8625, .004), _PANEL, screen, bevel=0)
    return screen


def _layout():
    """Left edge -1.48, right edge 2.68. All keys use top-centre pivots."""
    # The .037 gap is the same at the edges of the wide modifier keys.
    for y, start, letters, end in (
        (1.088, ("`", .247), "1234567890-=", ("Backspace", .468)),
        (.804, ("Tab", .405), "QWERTYUIOP[]", ("\\", .310)),
        (.520, ("Caps", .499), "ASDFGHJKL;'", ("Enter", .500)),
        (.236, ("Shift", .584), "ZXCVBNM,./", ("Shift R", .699)),
    ):
        x = -1.48
        for label, width in (start, *((char, .247) for char in letters), end):
            yield label, x+width/2, y, width, .247
            x += width+.037

    x = -1.48
    for label in ("Fn", "Ctrl", "Alt", "Meta", "Space", "Alt R", "Ctrl R", "Left", "Up", "Right"):
        width = 1.604 if label == "Space" else .247
        if label == "Up":
            yield "Up", x+width/2, .020, width, .111
            yield "Down", x+width/2, -.116, width, .111
        else:
            yield label, x+width/2, -.048, width, .247
        x += width+.037
    x = -1.48
    for label in ("Esc", *(f"F{i}" for i in range(1, 13)), "Del"):
        width = .3575 if label in ("Esc", "Del") else .247
        yield label, x+width/2, 1.343, width, .182
        x += width+.037


def _legend(key, label, font):
    if label == "Space":
        return
    if label == "Enter":
        # A bent return inlay, clear of the index contact at the cap centre.
        xy = ((-.060, -.006), (-.021, -.041), (-.021, -.014), (.048, -.014),
              (.048, .042), (.034, .042), (.034, .001), (-.021, .001), (-.021, .029))
        w.mesh("Return inlay", [(x, y, 0) for x, y in xy], [tuple(range(len(xy)))],
               _PRINT, key, (.131, 0, .00018), smooth=False)
        return
    name = {"Up": "↑", "Down": "↓", "Left": "←", "Right": "→"}.get(label, label.split()[0])
    data = w.bpy.data.curves.new("Key inlay", "FONT")
    data.font, data.body = font, name
    data.align_x = data.align_y = 'CENTER'
    data.size = .115 if len(name) == 1 else .074
    data.materials.append(w.palette[_PRINT])
    w.obj("Legend " + label, data, key, (0, 0, .00018))
    if label in ("F", "J"):
        _slab("Home ridge", key, (0, -.081, .001), (.063, .011, .005), .005, _CAP, .002)


def _keyboard(ctx, deck):
    from spatial import _font

    w.group("Study | Keyboard")
    font = _font(ctx)
    keys, caps, seats = {}, {}, {}
    for label, x, y, width, height in _layout():
        size = width, height
        name = "enter" if label == "Enter" else "Key " + label
        if size in caps:
            key = w.obj(name, caps[size], deck, (x, y, .226))
            w.obj("Switch seat", seats[size], deck, (x, y, .143))
        else:
            # At full travel the hollow skirt ends at .154, above the .151
            # shoulder. The .186 stem still clears the inner roof at .192.
            seat = w.surface("Switch seat", [_rim(width-2*d, height-2*d, r, z, 4)
                             for z, d, r in ((-.002, 0., .032), (.006, 0., .032),
                                              (.008, .029, .021), (.043, .029, .021))],
                             _SEAL, deck, (x, y, .143))
            rings = [_rim(width-2*d, height-2*d, .038-d, z, 6)
                     for z, d in ((-.012, .023), (-.050, .023),
                                  (-.050, .004), (-.046, 0.), (-.039, 0.),
                                  (-.012, .004), (-.006, .006), (-.002, .010),
                                  (0., .016), (0., .021))]
            key = w.surface(name, rings, _CAP, deck, (x, y, .226))
            caps[size], seats[size] = key.data, seat.data
        keys[label] = key
        _legend(key, label, font)
    return keys


def make(ctx):
    _materials()
    phone, glass = _phone()
    w.group("Study | Laptop")
    deck = w.obj("deck")
    _base(deck)
    screen = _display(deck)
    keys = _keyboard(ctx, deck)
    return SimpleNamespace(phone=phone, glass=glass, deck=deck, screen=screen,
                           enter=keys["Enter"], keys=keys)
