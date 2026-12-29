"""A continuous blue tit coat, fitted to the pivots in bird.make and shots.pose."""
from math import cos, sin, tau

from mathutils import Matrix, Vector
from world import angles, bpy, paint, rgb, surface


_NECK = Vector((.48, 0, .287))
_FLOW = "Feather coordinates"
_TINT = "Plumage markings"

# Body-space sections from the tail coverts to the base of the bill.
# X, back/crown height, belly/throat height, half breadth. The section at
# .704 seats the eyes at (.224, +/-.299, .059) relative to the neck pivot.
_PROFILE = (
    (-.920, -.050, -.062, .009), (-.880, .006, -.115, .070),
    (-.800,  .062, -.171, .133), (-.650, .160, -.251, .216),
    (-.480,  .270, -.335, .307), (-.260, .365, -.413, .378),
    (-.040,  .427, -.450, .420), ( .140, .484, -.446, .421),
    ( .300,  .567, -.409, .399), ( .450, .650, -.338, .374),
    ( .580,  .667, -.239, .350), ( .650, .646, -.169, .330),
    ( .704,  .618, -.098, .310), ( .760, .571, -.012, .267),
    ( .810,  .507,  .094, .217), ( .851, .439,  .170, .155),
    ( .880,  .381,  .223, .095), ( .895, .322,  .261, .044),
    ( .898,  .292,  .281, .009),
)


def _sections():
    # Catmull-Rom keeps the crown, nape and back tangent across every section.
    points = [_PROFILE[0], *_PROFILE, _PROFILE[-1]]
    for i in range(len(_PROFILE)-1):
        a, b, c, d = (Vector(p) for p in points[i:i+4])
        for j in range(7):
            t = j/7
            yield b + .5*t*((c-a) + t*((2*a-5*b+4*c-d) + t*(3*(b-c)+d-a)))
    yield _PROFILE[-1]


def _smooth(lo, hi, value):
    t = min(1, max(0, (value-lo)/(hi-lo)))
    return t*t*(3-2*t)


_LEMON, _GOLD, _CREAM, _OLIVE, _MOSS, _WHITE, _INK, _NAVY, _BLUE, _SKY = (
    Vector(rgb(code)) for code in ("f6df49", "fbc832", "efe5c3", "91984a", "738766",
                                   "faf6e9", "101722", "173258", "1753a1", "3a91d1"))


def _markings(x, y, z):
    # Sweep olive over the shoulders, easing into straw near the vent.
    breast = _LEMON.lerp(_GOLD, .64*_smooth(-.24, .60, x))
    breast = breast.lerp(_CREAM, .76*_smooth(-.10, -.75, x))
    mantle = _OLIVE.lerp(_MOSS, _smooth(.30, -.66, x))
    body = breast.lerp(mantle, _smooth(.015, .225, z-.16*x))

    # A single curved navy collar outlines both cheeks and closes under
    # the chin. Slightly uneven boundaries break the clean edge of a decal.
    h = z + .004*sin(99*x+31*y) + .002*sin(154*y-43*x)
    collar = h - .085 - 3.5*max(0, .515-x)**2 + .026*_smooth(.65, .8, x)
    if collar <= -.012:
        return body
    rim = .036 + .10*_smooth(.55, .28, x) + .028*_smooth(.68, .84, x)
    dark = _INK.lerp(_NAVY, _smooth(.57, .29, x))
    face = dark.lerp(_WHITE, _smooth(rim-.012, rim+.012, collar))
    bib = _smooth(.71, .80, x)*_smooth(.135, .065, abs(y))*_smooth(.30, .24, h)
    face = face.lerp(_INK, bib)

    # The eye stripe rises behind the socket, then thins into the bill.
    line = .404 - .16*(x-.35) - .55*max(0, x-.64)**2
    width = .023 + .015*_smooth(.46, .28, x) + .018*_smooth(.09, 0, abs(x-.704))
    face = face.lerp(dark, _smooth(width+.010, width-.009, abs(h-line)))
    cap = .465 + .032*cos(8*(x-.51)) + .088*_smooth(.69, .85, x)
    blue = _BLUE.lerp(_SKY, .72*_smooth(.47, .67, h))
    face = face.lerp(blue, _smooth(cap-.012, cap+.014, h))
    return body.lerp(face, _smooth(-.012, .012, collar))


def _down():
    mat = paint("Contour down", "ffffff", rough=.55, texture=1)
    tree = mat.node_tree
    nodes = {node.bl_idname: node for node in tree.nodes}
    noise = nodes["ShaderNodeTexNoise"]
    coords = tree.nodes.new("ShaderNodeAttribute")
    coords.attribute_name = _FLOW
    coords.location = (-880, 0)
    tree.links.new(coords.outputs["Vector"], noise.inputs["Vector"])
    noise.inputs["Detail"].default_value = 2.2
    noise.inputs["Roughness"].default_value = .46
    nodes["ShaderNodeBump"].inputs["Distance"].default_value = .006

    ramp = nodes["ShaderNodeValToRGB"]
    for stop, gain in zip(ramp.color_ramp.elements, (.77, 1.12)):
        stop.color = (gain, gain, gain, 1)
    ramp.location = (-610, 340)
    tint = tree.nodes.new("ShaderNodeAttribute")
    tint.attribute_name = _TINT
    tint.location = (-610, 650)
    mix = tree.nodes.new("ShaderNodeVectorMath")
    mix.operation = 'MULTIPLY'
    mix.location = (-300, 340)
    tree.links.new(tint.outputs["Color"], mix.inputs[0])
    tree.links.new(ramp.outputs[0], mix.inputs[1])
    tree.links.new(mix.outputs[0], nodes["ShaderNodeBsdfPrincipled"].inputs["Base Color"])


def _coat(b):
    rings, tint, grain, weights = [], [], [], {}
    steps = angles(144)
    for x, top, bottom, breadth in _sections():
        ring = []
        radius = (top-bottom)*.5
        # A circular texture field keeps the down continuous across the seam.
        # Tiny cheek feathers lengthen over the nape and across the flank.
        freq = (19 + 5*_smooth(.03, .44, x))*_smooth(.005, .205, breadth)
        for a in steps:
            y = breadth*cos(a)
            z = bottom + radius*(1+sin(a))
            tint.extend((*_markings(x, y, z), 1))
            flow = a + .42*cos(a)*max(0, x-.25)
            grain.extend((x*(9+3*x), freq*cos(flow), freq*sin(flow)))
            weight = round(_smooth(-.085, .76, x+.85*z), 3)
            if weight:
                weights.setdefault(weight, []).append(len(rings)*len(steps)+len(ring))
            ring.append((x, y, z))
        rings.append(ring)

    _down()
    coat = surface("Nape to rump", rings, "Contour down", b.body)
    attr = coat.data.attributes.new(name=_FLOW, type='FLOAT_VECTOR', domain='POINT')
    attr.data.foreach_set("vector", grain)
    attr = coat.data.attributes.new(name=_TINT, type='FLOAT_COLOR', domain='POINT')
    attr.data.foreach_set("color", tint)

    # A common parent cancels the phone's non-uniform scale. Only the face
    # follows the neck fully, leaving the shoulders free for the wing rig.
    neck = coat.vertex_groups.new(name="Neck blend")
    for weight, indices in weights.items():
        neck.add(indices, weight, 'REPLACE')
    hook = coat.modifiers.new("Follow neck", 'HOOK')
    hook.object = b.head
    hook.vertex_group = neck.name
    hook.matrix_inverse = Matrix.Translation(-_NECK)
    return coat


def _face(b):
    for eye in b.eyes:
        side = 1 if eye.location.y > 0 else -1
        # Seat a shallow orbital rim on the angled cheek. The parent still
        # closes the entire eye, including its single small sky reflection.
        for child in eye.children:
            name = child.name.partition(".")[0]
            child.rotation_euler = (side*.18, 0, -side*.48)
            if name == "Orbital ring":
                child.scale = (.65, .33, .64)
            elif name == "Onyx":
                child.location = (.004, side*.007, .001)
                child.scale = (.66, .48, .64)
            elif name == "Sky reflection":
                child.location = (.026, side*.024, .019)
                child.scale = (.54, .58, .54)

    # Reshape the existing two hinged mandibles. Flat meeting edges, a
    # higher upper ridge and a shared slight downturn keep the tip fine.
    for side, part in zip((1, -1), b.bill):
        for v in part.data.vertices:
            u = min(1, v.co.x/.25)
            a = tau*(v.index % 20)/20
            taper = (1-u)**.84
            height = (.059 if side > 0 else .039)*taper + .002
            z = side*(.001 + height*max(0, side*sin(a))) - .011*u*u
            v.co = (.219*u, (.070*taper+.002)*cos(a), z)
        part.data.update()


def detail(b):
    """Replace only the original overlapping patches, before shots.bake()."""
    if hasattr(b, "coat"):
        return
    b.coat = _coat(b)
    _face(b)
    for parent, patches in ((b.body, {"Lemon down", "Mantle", "Breast plumage"}),
                            (b.head, {"Cheek and crown"})):
        for obj in tuple(parent.children):
            if obj.type == "MESH" and obj.name.partition(".")[0] in patches:
                bpy.data.objects.remove(obj, do_unlink=True)
