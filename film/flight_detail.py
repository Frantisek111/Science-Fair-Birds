"""Capture's close flight pass. Call after plumage.detail, before shots.bake."""
from math import cos, hypot, pi, sin, sqrt

from mathutils import Vector

from plumage import _FLOW, _TINT, _attributes, _smooth
from world import mesh, paint, palette, rgb


# Keep bird.feather's closed 15 x 10 mesh. Spend the last six rings on
# the tip. Columns are distance, half-width of a rounded inner vane and
# half-width of the slotted outer primaries, all relative to the original.
_SECTIONS = (
    (.000, .022, .022), (.100, .240, .240), (.215, .480, .480),
    (.335, .680, .690), (.450, .841, .850), (.550, .951, .940),
    (.640, 1.00, .890), (.720, .980, .747), (.790, .930, .606),
    (.850, .841, .497), (.900, .728, .390), (.940, .593, .280),
    (.970, .443, .190), (.990, .265, .104), (1.00, .032, .022),
)

# Leading edge to trailing edge along the underside, then back over
# the crown. Both faces have a vertex exactly on the shaft (2 and 8).
_RING = (1, .61, 0, -.37, -.79, -1, -.79, -.37, 0, .61)
_SLATE, _BLUE, _TEAL, _SILVER, _PEARL, _SMOKE = (
    Vector(rgb(code)) for code in ("203956", "225993", "468ead",
                                   "94afc6", "d3d9d7", "667e94"))


def _trace(curve, paths, width, material):
    """Run the existing bevel down mesh edges without Bezier overshoot."""
    data = curve.data
    data.materials[0] = palette[material]
    data.bevel_depth = width
    data.bevel_resolution = 1
    data.use_fill_caps = True
    for i, path in enumerate(paths):
        line = data.splines[i] if i < len(data.splines) else data.splines.new('BEZIER')
        line.resolution_u = 1
        line.use_smooth = True
        points = line.bezier_points
        points.add(len(path)-len(points))
        length = path[-1][1]
        for p, co in zip(points, path):
            u = co[1]/length
            p.co = co
            p.handle_left_type = p.handle_right_type = 'VECTOR'
            p.radius = (.12 + .88*_smooth(.025, .24, u))*(1-.86*u**1.7)
            p.radius *= 1-.99*_smooth(.63, .92, u)


def _vane(feather, index):
    """Bend one local blade. Leave the wrist, sweep, scale and pivot alone."""
    data = feather.data
    kind = feather.name.partition(".")[0]
    tail = kind == "Rectrix"
    # Primary 0 is the short outermost finger. Leave the bases overlapping
    # even there. The inner hand flows into the rounder secondary fan.
    outer = _smooth(7, 0, index) if kind == "Primary" else 0
    length = data.vertices[-1].co.y
    width = (data.vertices[90].co.x - data.vertices[95].co.x)*.5
    if kind == "Primary":
        length *= 1 - .074*max(0, 1-index/2)**2
    phase = index*2.39 + (.64 if tail else 0)
    side = 1
    bias = .14 + .23*outer
    sweep = -.14
    dorsal = _SLATE.lerp(_BLUE, .49-.29*outer)
    ventral = _SMOKE.lerp(_SILVER, .56-.31*outer)
    if kind == "Secondary":
        ventral = _BLUE.lerp(_SMOKE, .57)
        # The innermost pair lies against the rump. Keep its narrow tips
        # from coming back through the curved underside of the breast.
        inner = _smooth(2.4, 0, index)
        sweep += .055*inner
        length *= 1-.16*inner
    if tail:
        # Feather X points across the tail. Mirror the narrow outer vane
        # about the middle rectrix instead of hooking the whole fan sideways.
        side = (4-index)/4
        bias, sweep = .15*side, .022*side
        dorsal = _SLATE.lerp(_BLUE, .52+.25*abs(side))
        ventral = _SLATE.lerp(_BLUE, .39+.28*abs(side))

    # Keep neighbouring tips in order. The small variations in grain and
    # width can change faster than the bend across the fan.
    bend = .004*sin(.62*index)
    twist = .022*sin(.62*index+.6) + .026*outer
    # On a raised wing the leading and trailing edges cross in projection.
    # A shallow camber preserves their physical order under changing flex.
    camber = .018 if tail else (.005 if kind == "Primary" else .010)
    vertices, grain, tint = [], [], []
    for u, broad, narrow in _SECTIONS:
        spread = broad + (narrow-broad)*outer
        radius = width*spread*(1 + .018*sin(phase)*u)
        y = length*u
        mid = length*(sweep*u*u + .078*outer*u**5)
        z = .043*sin(pi*u) - .062*u*u + bend*u**3
        if kind == "Primary":
            z -= .010*index*u
        roll = twist*u*u
        thickness = .001 + .010*sqrt(spread)*(1-.54*u)
        # Round the narrow side first. Bring the shaft back towards the
        # centre as the blade closes to avoid a sudden kink in the hook.
        tip = _smooth(.68, .99, u)
        shift = radius*bias*(1-.80*tip)
        for j, q in enumerate(_RING):
            offset = (radius*q-shift*abs(q))*(1-.19*tip*max(0, side*q))
            crown = z - camber*spread*q*q + roll*offset
            lower = j < 5
            h = thickness*sqrt(1-q*q)
            vertices.append((mid+shift+offset, y, crown-h if lower else crown+h))

            # Grain starts at the same raised rib on each face. Barbs rake
            # farther down the broad trailing vane and converge near the tip.
            rake = .58 + .36*u + (.21 if q < 0 else 0)
            grain.extend((offset*10, (y-rake*abs(offset))*54, phase))
            if abs(q) == 1:
                color = dorsal.lerp(_SMOKE, .45)
            elif lower:
                # The outer fingers carry pale silver towards the tips.
                # The closer blue coverts cast a softer shadow at the base.
                light = .12*_smooth(.39, .87, u) if kind == "Primary" else .065*u
                color = ventral.lerp(_TEAL if tail else _PEARL, light)
            else:
                color = dorsal.lerp(_TEAL, (.13 if tail else .38)*max(q, 0))
            shade = .91 + .08*u + .045*sin(phase) + .05*abs(q)
            tint.extend((*(color*shade), 1))

    data.vertices.foreach_set("co", [c for v in vertices for c in v])
    if tail:
        # plumage._wing_barbs only prepares the two wings.
        _attributes(data, grain, tint)
        data.materials[0] = palette["Tail vanes"]
    else:
        data.attributes[_FLOW].data.foreach_set("vector", grain)
        data.attributes[_TINT].data.foreach_set("color", tint)
    data.update()
    for child in feather.children:
        if child.name.startswith("Shaft"):
            _trace(child, (vertices[2::10], vertices[8::10]), .0031, "Quill")
        elif child.name.startswith("Fringe"):
            _trace(child, (vertices[5::10],), .0018, "Vane edge")


_UNDER = {
    "Underwing": _BLUE.lerp(_SMOKE, .28),
    "Pale band": _SILVER.lerp(_PEARL, .13),
    "Underwing tip": _BLUE.lerp(_TEAL, .34),
    "Axillary": _BLUE.lerp(_SMOKE, .43),
}


def _covert(feather, kind):
    """Keep the original coverts and white wing bar over the moving wrist."""
    data = feather.data
    if kind in _UNDER:
        tint = []
        for row in range(15):
            u = row/14
            base = _UNDER[kind].lerp(_SILVER, .25*_smooth(.40, .96, u))
            for j in range(10):
                color = base if 0 < j < 5 else base.lerp(_SLATE, .34)
                if kind == "Axillary":
                    # The old straight bases poked through the shoulder as
                    # white chevrons. Seat the root inside, then sweep out.
                    p = data.vertices[row*10+j].co
                    relief = p.z - (.043*sin(pi*u) - .062*u*u)
                    p.z = relief*(.15+.68*sin(pi*u)**.58) - .088*_smooth(.06, .89, u)
                tint.extend((*color, 1))
        if kind == "Axillary":
            feather.location.x = .012
            feather.location.z = -.056
        data.attributes[_TINT].data.foreach_set("color", tint)
        data.update()

    # On an unmodified ring the high and low points straddle the axis.
    # Sink the trim into that face so it cannot float off the closing wing.
    v = data.vertices
    j = 2 if kind in _UNDER else 7
    rib = [v[k+j].co.lerp(v[k+j+1].co, .5) for k in range(0, 150, 10)]
    edge = [v[k+5].co.copy() for k in range(0, 150, 10)]
    for child in feather.children:
        if child.name.startswith("Shaft"):
            _trace(child, (rib,), .0019, "Snow" if kind == "Wing bar" else "Quill")
        elif child.name.startswith("Fringe"):
            _trace(child, (edge,), .0014, "Snow" if kind == "Wing bar" else "Vane edge")


def _shoulder(elbow):
    """Short coverts follow the curved leading edge and turn over the arm."""
    shoulder = next(o for o in elbow.children if o.name.startswith("Leading edge"))
    shoulder.data.materials[0] = palette["Shoulder down"]
    vertices, faces, flow, tint = [], [], [], []
    # Parametrize the existing elliptical cushion from the leading edge
    # around the underside. Each overlapping course starts inside it. The
    # individual tips stand free of the next course and catch the rim.
    for band in range(4):
        for i in range(16):
            phase = 2.4*i + 1.73*band
            start = -.40 + .79*band + .042*sin(phase)
            arc = 1.25 + .072*cos(phase)
            lat = -1.26 + .159*(i + .43*(band % 2))
            span = .132 + .009*sin(2*phase)
            for row in range(11):
                u = row/10
                width = span*(.04 + sin(pi*u**1.25)**.56)
                angle = start + arc*u
                for col in range(7):
                    q = (col-3)/3
                    a = lat + width*q + .085*u - .04*lat*u
                    x = cos(a)*cos(angle)
                    y = sin(a)
                    z = -cos(a)*sin(angle)
                    normal = Vector((x/.19, y/.42, z/.125)).normalized()
                    crest = .003*(1-q*q)*sin(pi*u)
                    lift = -.009 + .014*_smooth(.03, .44, u) + .008*u*u + crest
                    p = Vector((.19*x, .42*y, .125*z)) + normal*lift
                    idx = len(vertices)
                    vertices.append(p)
                    flow.extend((width*q*4, u*8 - abs(q)*1.5, phase))
                    base = _SLATE.lerp(_BLUE, .62 + .25*sin(angle))
                    color = base.lerp(_TEAL, (.13 + .055*band)*_smooth(.25, .92, u))
                    gain = .88 + .045*sin(phase) + .13*u + .045*(1-abs(q))
                    tint.extend((*(color*gain), 1))
                    if row and col:
                        faces.append((idx-8, idx-1, idx, idx-7))
    cover = mesh("Shoulder coverts", vertices, faces, "Flight vanes", shoulder)
    _attributes(cover.data, flow, tint)


def _wings(b):
    paint("Quill", "435969", rough=.40)
    paint("Vane edge", "67899e", rough=.52)
    paint("Shoulder down", "224e77", rough=.56, texture=71)
    # The long blue rim reflects almost directly off the spread tail during
    # the arc. Keep its grain and use a broader, weaker highlight there.
    tail = palette["Tail vanes"] = palette["Flight vanes"].copy()
    tail.name = "Tail vanes"
    finish = tail.node_tree.nodes.get("Principled BSDF")
    finish.inputs["Roughness"].default_value = .69
    finish.inputs["Specular IOR Level"].default_value = .15
    for elbow, wrist, fingers in b.wings:
        _shoulder(elbow)
        for i, feather in enumerate(fingers):
            _vane(feather, i)
        arm = sorted((o for o in elbow.children if o.name.startswith("Secondary")),
                     key=lambda o: o.location.y)
        for i, feather in enumerate(arm):
            _vane(feather, i)
        for feather in (*elbow.children, *wrist.children):
            kind = feather.name.partition(".")[0]
            if kind in _UNDER or kind in ("Wing bar", "Greater covert", "Lesser covert"):
                _covert(feather, kind)
    for i, feather in enumerate(b.fan):
        _vane(feather, i)


def _feet(b):
    """Blue-grey scutes stay on the curved toes as each digit uncurls."""
    skin = paint("Scuted skin", "596471", rough=.48)
    tree = skin.node_tree
    shader = tree.nodes.get("Principled BSDF")
    link = tree.links.new
    coord = tree.nodes.new("ShaderNodeTexCoord")
    coord.location = (-1120, 0)
    size = tree.nodes.new("ShaderNodeVectorMath")
    size.location = (-880, 0)
    size.operation = 'MULTIPLY'
    size.inputs[1].default_value = (46, 28, 54)
    link(coord.outputs["Object"], size.inputs[0])
    cells = tree.nodes.new("ShaderNodeTexVoronoi")
    cells.location = (-660, 0)
    cells.feature = 'DISTANCE_TO_EDGE'
    cells.inputs["Scale"].default_value = 1
    cells.inputs["Randomness"].default_value = .53
    link(size.outputs[0], cells.inputs["Vector"])
    plates = tree.nodes.new("ShaderNodeValToRGB")
    plates.location = (-410, 250)
    plates.color_ramp.interpolation = 'EASE'
    for stop, pos, code in zip(plates.color_ramp.elements, (.02, .18), ("39414c", "798593")):
        stop.position = pos
        stop.color = (*rgb(code), 1)
    link(cells.outputs["Distance"], plates.inputs[0])
    link(plates.outputs[0], shader.inputs["Base Color"])
    bump = tree.nodes.new("ShaderNodeBump")
    bump.location = (-320, -130)
    bump.inputs["Strength"].default_value = .28
    bump.inputs["Distance"].default_value = .003
    link(plates.outputs[0], bump.inputs["Height"])
    link(bump.outputs[0], shader.inputs["Normal"])

    claw = paint("Talon horn", "33343c", rough=.31)
    for foot in b.feet:
        for part in foot.children:
            kind = part.name.partition(".")[0]
            if kind in ("Tarsus", "Toe", "Talon"):
                part.data.materials[0] = claw if kind == "Talon" else skin
                part.data.use_fill_caps = True
                if kind == "Tarsus":
                    for p, r in zip(part.data.splines[0].bezier_points, (1.13, .86, 1.04)):
                        p.radius = r


def _eyes(b):
    """A warm iris around the pupil, under the existing corneal reflections."""
    eye = paint("Umber iris", "040b14", metal=.13, rough=.12)
    tree = eye.node_tree
    tint = tree.nodes.new("ShaderNodeAttribute")
    tint.location = (-330, 300)
    tint.attribute_name = "Iris"
    tree.links.new(tint.outputs["Color"], tree.nodes.get("Principled BSDF").inputs["Base Color"])
    pupil, umber = Vector(rgb("040b14")), Vector(rgb("493629"))
    for blink in b.eyes:
        data = next(o.data for o in blink.children if o.name.startswith("Onyx"))
        colors = []
        for v in data.vertices:
            x, _, z = v.co
            r = hypot(x/.076, z/.077)
            ring = _smooth(.46, .69, r)*_smooth(.96, .82, r)
            colors.extend((*pupil.lerp(umber, ring*(.70-2.6*z)), 1))
        attr = data.attributes.new(name="Iris", type='FLOAT_COLOR', domain='POINT')
        attr.data.foreach_set("color", colors)
        data.materials[0] = eye
        data.update()


def detail(b):
    """Refine the one Capture bird in place, including its phone view."""
    if getattr(b, "flight_detailed", False):
        return
    _wings(b)
    _feet(b)
    _eyes(b)
    b.flight_detailed = True
