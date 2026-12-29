"""A continuous blue tit coat, fitted to the pivots in bird.make and shots.pose."""
from bisect import bisect_right
from math import cos, pi, sin
from random import Random

from mathutils import Matrix, Vector
from world import angles, bpy, mesh, paint, rgb, strand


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


def _sections(steps=7):
    # Catmull-Rom keeps the crown, nape and back tangent across every section.
    points = [_PROFILE[0], *_PROFILE, _PROFILE[-1]]
    for i in range(len(_PROFILE)-1):
        a, b, c, d = (Vector(p) for p in points[i:i+4])
        for j in range(steps):
            t = j/steps
            yield b + .5*t*((c-a) + t*((2*a-5*b+4*c-d) + t*(3*(b-c)+d-a)))
    yield Vector(_PROFILE[-1])


def _smooth(lo, hi, value):
    t = min(1, max(0, (value-lo)/(hi-lo)))
    return t*t*(3-2*t)


_LEMON, _GOLD, _CREAM, _OLIVE, _MOSS, _WHITE, _INK, _NAVY, _BLUE, _SKY = (
    Vector(rgb(code)) for code in ("f6df49", "fbc832", "efe5c3", "91984a", "738766",
                                   "faf6e9", "101722", "173258", "1753a1", "3a91d1"))


def _markings(x, y, z, close=False):
    # Sweep olive over the shoulders, easing into straw near the vent.
    breast = _LEMON.lerp(_GOLD, .64*_smooth(-.24, .60, x))
    breast = breast.lerp(_CREAM, .76*_smooth(-.10, -.75, x))
    mantle = _OLIVE.lerp(_MOSS, _smooth(.30, -.66, x))
    body = breast.lerp(mantle, _smooth(.015, .225, z-.16*x))

    # A single curved navy collar outlines both cheeks and closes under
    # the chin. Slightly uneven boundaries break the clean edge of a decal.
    ripple = .004*sin(99*x+31*y) + .002*sin(154*y-43*x)
    h = z + (.39 if close else 1)*ripple
    collar = h - .085 - 3.5*max(0, .515-x)**2 + .026*_smooth(.65, .8, x)
    if collar <= -.012:
        return body
    rim = .036 + .10*_smooth(.55, .28, x) + .028*_smooth(.68, .84, x)
    dark = _INK.lerp(_NAVY, _smooth(.57, .29, x))
    cheek = _WHITE
    if close:
        # A soft blue shadow below the ear and a warmer cheek by the bill.
        cheek = cheek.lerp(_NAVY, .23*_smooth(.43, .14, h)*_smooth(.76, .27, x))
    face = dark.lerp(cheek, _smooth(rim-.012, rim+.012, collar))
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


def _fibres(name, rough, relief):
    """One paint graph per finish. Each surface supplies its own grain and tint."""
    mat = paint(name, "ffffff", rough=rough, texture=1)
    tree = mat.node_tree
    nodes = {node.bl_idname: node for node in tree.nodes}
    noise = nodes["ShaderNodeTexNoise"]
    coords = tree.nodes.new("ShaderNodeAttribute")
    coords.attribute_name = _FLOW
    coords.location = (-880, 0)
    tree.links.new(coords.outputs["Vector"], noise.inputs["Vector"])
    noise.inputs["Detail"].default_value = 2.2
    noise.inputs["Roughness"].default_value = .46
    nodes["ShaderNodeBump"].inputs["Distance"].default_value = relief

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
    return mat


def _attributes(data, grain, tint):
    attr = data.attributes.new(name=_FLOW, type='FLOAT_VECTOR', domain='POINT')
    attr.data.foreach_set("vector", grain)
    attr = data.attributes.new(name=_TINT, type='FLOAT_COLOR', domain='POINT')
    attr.data.foreach_set("color", tint)


def _shell(rows, count):
    """Join consecutive cross sections and close the two ends."""
    faces = []
    end = (rows-1)*count
    for base in range(0, end, count):
        for j in range(count):
            p, q = base+j, base+(j+1) % count
            faces.append((p, q, q+count, p+count))
    faces.extend((tuple(reversed(range(count))), tuple(range(end, end+count))))
    return faces


def _wisps(sections, point, faces, close=False):
    # Short, cambered vanes only where rim light grazes the outline. Their
    # buried roots and tapered tips use the coat's own coordinates and hook.
    rng = Random(9348)
    xs = [p.x for p in sections]
    fields = [(125, pi/2, .15, .71, "rim"), (165, -pi/2, -.55, .54, "rim")]
    if close:
        # A second, finer coat on both cheeks and flanks. Keep clear of the
        # eye sockets and use the same head weights as the surface under it.
        fields += [(215, -.72, -.57, .52, "flank"), (215, pi+.72, -.57, .52, "flank"),
                   (205, .25, .34, .655, "cheek"), (205, pi-.25, .34, .655, "cheek")]
    for count, center, lo, hi, area in fields:
        fine = area != "rim"
        for i in range(count):
            start = lo + (hi-lo)*(i+rng.random())/count
            angle = center + rng.uniform(-.49, .49)
            sweep = rng.uniform(-.085, .085)
            length = rng.uniform(.048, .098)*(.53 if area == "cheek" else 1)
            width = rng.uniform(.005, .011)*(.54 if fine else 1)
            height = rng.uniform(.003, .010)*(.55 if fine else 1)
            shade = rng.uniform(.90, 1.10) if fine else rng.uniform(.94, 1.06)
            for j in range(5):
                t = j/4
                x = start - length*t
                k = bisect_right(xs, x)
                u = (x-xs[k-1])/(xs[k]-xs[k-1])
                section = sections[k-1].lerp(sections[k], u)
                half = width*(.04 + (1-t)**.70)
                lift = -.004 + .005*_smooth(0, .48, t) + height*t
                for side in (-1, 0, 1):
                    a = angle + sweep*t*t + side*half/section.w
                    idx = point(section, a, lift + (.18*half if side == 0 else 0), shade)
                    if j and side != -1:
                        faces.append((idx-4, idx-1, idx, idx-3))


def _coat(b, close=False):
    vertices, tint, grain, weights = [], [], [], {}
    sections = list(_sections(15 if close else 7))
    steps = angles(256 if close else 144)

    def point(section, a, lift=0, shade=1):
        x, top, bottom, breadth = section
        y = (breadth+lift)*cos(a)
        z = (top+bottom)*.5 + ((top-bottom)*.5+lift)*sin(a)
        tint.extend((*(_markings(x, y, z, close)*shade), 1))
        # A circular texture field keeps the down continuous across the seam.
        freq = (19 + 5*_smooth(.03, .44, x))*_smooth(.005, .205, breadth)
        if close:
            freq *= 1.52
        flow = a + .42*cos(a)*max(0, x-.25)
        grain.extend((x*(9+3*x), freq*cos(flow), freq*sin(flow)))
        weight = round(_smooth(-.085, .76, x+.85*z), 3)
        if weight:
            weights.setdefault(weight, []).append(len(vertices))
        vertices.append((x, y, z))
        return len(vertices)-1

    for section in sections:
        for a in steps:
            point(section, a)
    faces = _shell(len(sections), len(steps))
    _wisps(sections, point, faces, close)
    _fibres("Contour down", .55, .006)
    coat = mesh("Nape to rump", vertices, faces, "Contour down", b.body)
    _attributes(coat.data, grain, tint)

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


def _wing_barbs(b):
    """Fan the grain out from each shaft in the existing feather's own space."""
    satin = _fibres("Flight vanes", .46, .0045)
    for elbow, wrist, _ in b.wings:
        for index, feather in enumerate((*elbow.children, *wrist.children)):
            # bird.feather has 15 cambered sections of ten points. Skip the
            # shoulder oval, empty pivots and any already shaded linked data.
            if feather.type != "MESH":
                continue
            data = feather.data
            if len(data.vertices) != 150 or _FLOW in data.attributes:
                continue
            color = data.materials[0].diffuse_color[:3]
            grain, tint = [], []
            for row in range(15):
                u = row/14
                right = data.vertices[row*10].co.x
                left = data.vertices[row*10+5].co.x
                span = max(right-left, .0001)
                shaft = left + .54*span
                for j in range(10):
                    p = data.vertices[row*10+j].co
                    offset = p.x-shaft
                    barb = p.y - abs(offset)*(.68+.24*u)
                    grain.extend((offset*11, barb*48, index*.71))
                    edge = abs(offset)/span
                    gain = .92 + .12*_smooth(0, .60, u) + .09*_smooth(.35, .50, edge)
                    tint.extend((*[c*gain for c in color], 1))
            _attributes(data, grain, tint)
            data.materials[0] = satin


def _eyes(b):
    paint("Iris reflection", "846446", rough=.32, glow=.10)
    rim = paint("Orbital velvet", "142133", rough=.56)
    for eye in b.eyes:
        side = 1 if eye.location.y > 0 else -1
        # Seat a shallow orbital rim on the angled cheek. The parent still
        # closes the entire eye, including its single small sky reflection.
        for child in eye.children:
            name = child.name.partition(".")[0]
            child.rotation_euler = (side*.18, 0, -side*.48)
            if name == "Orbital ring":
                child.data.materials[0] = rim
                child.scale = (.65, .33, .64)
            elif name == "Onyx":
                child.location = (.004, side*.007, .001)
                child.scale = (.66, .48, .64)
                # A slim warm reflection on the lower iris, in corneal space.
                arc = [-2.84 + .21*j for j in range(12)]
                strand("Iris crescent", [(.066*cos(a), side*.0325, .066*sin(a))
                                         for a in arc], .0024, "Iris reflection", child,
                       [.10 + .9*sin(pi*j/11) for j in range(12)])
            elif name == "Sky reflection":
                child.location = (.026, side*.024, .019)
                child.scale = (.60, .58, .52)


def _bill(b):
    # Keep both animated hinges. The nares are shallow, dark recesses in
    # the upper surface and the lighter cutting edges meet along flat faces.
    horn = _fibres("Striated horn", .36, .0013)
    edge = Vector(rgb("a28a69"))
    rows, cols = 38, 33
    faces = _shell(rows, cols)
    for side, part in zip((1, -1), b.bill):
        vertices, grain, tint = [], [], []
        base = Vector(rgb("303a49" if side > 0 else "625b54"))
        for i in range(rows):
            u = i/(rows-1)
            taper = (1-u)**.84
            height = (.064 if side > 0 else .040)*taper + .002
            for j in range(cols):
                a = pi*j/(cols-1)
                h = sin(a)
                tone = base.lerp(edge, .60*_smooth(.22, 0, h)*(1-u))
                depth = 1
                if side > 0:
                    r = ((u-.37)/.080)**2 + ((h-.57+.35*(u-.37))/.17)**2
                    pit = _smooth(1.1, .30, r)
                    lip = _smooth(.77, 0, abs(r-1.28))
                    depth += .038*lip - .16*pit
                    tone = tone.lerp(edge, .16*lip).lerp(_INK, pit)
                y = side*(.070*taper+.002)*cos(a)*depth
                z = side*(.001 + height*h*depth) - .011*u*u
                vertices.append((.219*u, y, z))
                grain.extend((u*2.7, cos(a)*6, h*5))
                tint.extend((*tone, 1))
        data = part.data
        data.clear_geometry()
        data.from_pydata(vertices, [], faces)
        smooth = ([True]*(cols-1) + [False])*(rows-1) + [False, False]
        data.polygons.foreach_set('use_smooth', smooth)
        data.materials.clear()
        data.materials.append(horn)
        _attributes(data, grain, tint)
        data.update()


def detail(b, close=False):
    """Replace only the original overlapping patches, before shots.bake()."""
    if hasattr(b, "coat"):
        return
    b.coat = _coat(b, close)
    _wing_barbs(b)
    _eyes(b)
    _bill(b)
    for parent, patches in ((b.body, {"Lemon down", "Mantle", "Breast plumage"}),
                            (b.head, {"Cheek and crown"})):
        for obj in tuple(parent.children):
            if obj.type == "MESH" and obj.name.partition(".")[0] in patches:
                bpy.data.objects.remove(obj, do_unlink=True)
