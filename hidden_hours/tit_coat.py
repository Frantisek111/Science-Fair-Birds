"""A continuous, neck-weighted winter coat for an adult male Parus major."""
from bisect import bisect_right
from math import cos, pi, sin
from random import Random

from mathutils import Matrix, Vector

import world as w
from plumage import _attributes, _fibres, _shell, _smooth


NECK = Vector((.48, 0, .287))
_DOWN = "Tit | winter down"
_ROUGH = "Down roughness"
_GOLD, _LEMON, _BUFF, _OLIVE, _MOSS, _RUMP, _BLACK, _GLOSS, _WHITE, _EAR = (
    Vector(w.rgb(code)) for code in (
        "e6b942", "ffdc3d", "e6ddbf", "969937", "778944",
        "6a7975", "101215", "1a242c", "faf7ec", "c6cfc9"))

# Body-space X, dorsal and ventral Z, half breadth. Round crown, full
# breast, short raised rump. The eye centres sit at (.704, ±.299, .346).
_PROFILE = (
    (-.866, -.016, -.026, .009), (-.832, .036, -.086, .072),
    (-.751,  .108, -.163, .147), (-.632, .174, -.237, .211),
    (-.467,  .251, -.322, .298), (-.281, .328, -.390, .362),
    (-.085,  .382, -.426, .399), ( .097, .424, -.437, .406),
    ( .240,  .476, -.414, .395), ( .347, .562, -.369, .373),
    ( .459,  .621, -.303, .352), ( .560, .637, -.221, .334),
    ( .650,  .625, -.124, .320), ( .704, .604, -.056, .302),
    ( .755,  .565,  .039, .272), ( .812, .495,  .137, .212),
    ( .852,  .417,  .190, .150), ( .878, .363,  .227, .101),
    ( .891,  .316,  .257, .052), ( .896, .292,  .282, .009),
)


def _sections():
    points = [Vector(s) for s in (_PROFILE[0], *_PROFILE, _PROFILE[-1])]
    for i in range(len(_PROFILE) - 1):
        a, b, c, d = points[i:i+4]
        for j in range(12):
            u = j/12
            yield b + .5*u*((c-a) + u*((2*a-5*b+4*c-d) + u*(3*(b-c)+d-a)))
    yield points[-1]


def _markings(x, y, z):
    """Keep the collar, bib and black belly uninterrupted at every angle."""
    ripple = .0043*sin(91*x + 43*y) + .0027*sin(147*y - 65*z + 26*x)
    h = z + ripple
    yellow = _GOLD.lerp(_LEMON, .22 + .70*_smooth(-.32, .43, x))
    straw = .19*_smooth(-.36, -.04, h) + .78*_smooth(-.18, -.75, x)
    belly = yellow.lerp(_BUFF, straw)
    back = _OLIVE.lerp(_MOSS, _smooth(.25, -.43, x))
    back = back.lerp(_RUMP, .91*_smooth(-.29, -.74, x))
    body = belly.lerp(back, _smooth(-.015, .135, h - .18*x))

    # The stripe widens again between the legs. It crosses the throat
    # before the black nape rolls under both cheeks to meet it.
    half = .066 + .029*_smooth(-.08, -.38, x) + .235*_smooth(.25, .646, x)
    width = abs(y) + .004*sin(85*x) + ripple
    stripe = _smooth(half+.010, half-.010, width) * _smooth(-.704, -.56, x)
    stripe *= _smooth(.105, -.024, h - .13*x)
    nape = .184 + .30*max(0, .42-h) + 1.88*max(0, .34-h)**2
    hood = _smooth(nape-.012, nape+.012, x)
    dark = max(hood, stripe)
    coal = _BLACK.lerp(_GLOSS, .12 + .73*_smooth(.22, .62, h))

    # White below the eye only, high toward the ear and pointed by the bill.
    upper = .365 - .078*_smooth(.40, .78, x) + .008*_smooth(.74, .854, x)
    lower = .051 + .175*_smooth(.57, .868, x) + .16*_smooth(.51, .29, x)
    rear = .289 + 5.6*(h-.273)**2
    edge = min(upper-h, h-lower, x-rear, abs(y)-.122, .864-x)
    cheek = hood * _smooth(-.010, .010, edge)
    ear = _WHITE.lerp(_EAR, .65*_smooth(.678, .31, x)*_smooth(.30, .055, h))
    color = body.lerp(coal, dark).lerp(ear, cheek)
    rough = .58 - dark*(1-cheek)*(.154 + .091*_smooth(.17, .50, h))
    return color, rough


def _at(sections, xs, x):
    k = bisect_right(xs, x)
    return sections[k-1].lerp(sections[k], (x-xs[k-1])/(xs[k]-xs[k-1]))


def _scapulars(sections, xs, point, faces):
    """Olive mantle feathers overlap the moving arm at the shoulder seam."""
    for side in (-1, 1):
        for course in range(3):
            for i in range(9):
                phase = 2.37*i + 4.65*course + .31*side
                start = .214 - .038*i - .019*course + .012*cos(phase)
                length = .154 + .018*course + .029*sin(phase)
                arc = .49 + .132*course + .006*i + .037*sin(2*phase)
                shade = .91 + .088*sin(phase+.54)
                green = _OLIVE.lerp(_MOSS, .49+.22*sin(phase))
                for j in range(7):
                    u = j/6
                    section = _at(sections, xs, start-length*u)
                    center = arc - (.21 + .045*cos(phase))*u
                    width = (.041+.007*sin(phase))*(.04+sin(pi*u**1.49)**.56)
                    lift = -.009 + .016*_smooth(0, .35, u) + (.034-.007*course)*u*u
                    color = green.lerp(_RUMP, (.58-.19*course)*u)
                    for col in range(5):
                        q = (col-2)/2
                        a = (pi if side < 0 else 0) + side*center + q*width/section.w
                        height = lift + .0055*(1-q*q)*sin(pi*u)
                        idx = point(section, a, height, shade+.12*u+.07*abs(q),
                                    scapular=color)
                        if j and col:
                            faces.append((idx-6, idx-1, idx, idx-5))


def _down(sections, point, faces):
    """Scatter short raised vanes along the grain, with roots inside the skin."""
    rng = Random(15841)
    xs = [s.x for s in sections]
    _scapulars(sections, xs, point, faces)
    # Number, longitude, angular spread, X limits, length and breadth factors.
    tracts = [
        (260,  pi/2, .56,  .18, .823, .72, .81),
        (175,  pi/2, .74, -.72, .242, 1.1, 1.1),
        (420, -pi/2, .57, -.63, .693, 1.06, 1.07),
    ]
    for side in (-1, 1):
        base = 0 if side > 0 else pi
        tracts.extend([
            (360, base-.78*side, .60, -.62, .60, 1.0, .91),
            (310, base+.16*side, .50,  .29, .65, .48, .54),
            (110, base-.62*side, .24,  .56, .74, .51, .68),
        ])
    for count, axis, spread, lo, hi, size, girth in tracts:
        rim = abs(axis) == pi/2
        for i in range(count):
            start = lo + (hi-lo)*(i+rng.random())/count
            # Neighbouring filaments lean together in small loose tufts.
            if i % 4 == 0:
                tuft = rng.uniform(-spread, spread)
                wind = rng.uniform(-.065, .065)
            a = axis + tuft + rng.uniform(-.038, .038)
            sweep = (wind + rng.uniform(-.034, .034) - .084*cos(a))*size
            length = rng.uniform(.040, .098)*size
            width = rng.uniform(.003, .010)*girth
            lift = rng.uniform(.005, .020 if rim else .012)*girth
            shade = rng.uniform(.86, 1.11)
            for j in range(5):
                u = j/4
                section = _at(sections, xs, start - length*u)
                half = width*(.035 + (1-u)**.52)
                height = -.004 + .0046*_smooth(0, .52, u) + lift*sin(1.76*u)
                for q in (-1, 0, 1):
                    angle = a + sweep*u*u + q*half/section.w
                    crest = height + (.19*half if q == 0 else 0)
                    idx = point(section, angle, crest, shade, .14*length*u)
                    if j and q != -1:
                        faces.append((idx-4, idx-1, idx, idx-3))


def coat(body, head):
    """Comb pigment, grain and gloss in rest space before the native neck bend."""
    vertices, flow, tint, roughness, weights = [], [], [], [], {}

    def point(section, a, lift=0, shade=1, drag=0, scapular=None):
        x, top, bottom, breadth = section
        # A low undulation under the individual wisps keeps groups legible
        # at proof size. Fade it out at the eye sockets and the tail bind.
        loft = _smooth(-.84, -.58, x)*_smooth(.685, .55, x)
        lift += loft*(.0028*sin(41*x+11*a+sin(18*x+3*a)) + .0017*cos(63*x-21*a+sin(7*a)))
        y = (breadth+lift)*cos(a)
        z = (top+bottom)*.5 + ((top-bottom)*.5+lift)*sin(a)
        # A trace of root colour carries across a boundary at the free tips.
        color, rough = _markings(x+drag, y, z)
        if scapular is not None:
            color = color.lerp(scapular, .85)
        tint.extend((*(color*shade), 1))
        roughness.append(rough)
        # Circular coordinates leave no grain seam between the two sides.
        frequency = (32 + 11*_smooth(.09, .50, x))*_smooth(.005, .21, breadth)
        angle = a + .45*cos(a)*max(0, x-.21) + .012*sin(9*x+3*a)
        flow.extend((x*(12+4*x), frequency*cos(angle), frequency*sin(angle)))
        weight = round(_smooth(-.07, .744, x+.85*z), 3)
        if weight:
            weights.setdefault(weight, []).append(len(vertices))
        vertices.append((x, y, z))
        return len(vertices)-1

    sections, around = list(_sections()), w.angles(224)
    for section in sections:
        for a in around:
            point(section, a)
    faces = _shell(len(sections), len(around))
    _down(sections, point, faces)

    tree = _fibres(_DOWN, .58, .0045).node_tree
    gloss = tree.nodes.new("ShaderNodeAttribute")
    gloss.attribute_name = _ROUGH
    gloss.location = (-300, -420)
    tree.links.new(gloss.outputs["Fac"], tree.nodes["Principled BSDF"].inputs["Roughness"])
    bird = w.mesh("Great tit | crown to rump", vertices, faces, _DOWN, body)
    _attributes(bird.data, flow, tint)
    finish = bird.data.attributes.new(name=_ROUGH, type='FLOAT', domain='POINT')
    finish.data.foreach_set("value", roughness)

    neck = bird.vertex_groups.new(name="Neck blend")
    for weight, indices in weights.items():
        neck.add(indices, weight, 'REPLACE')
    hook = bird.modifiers.new("Follow neck", 'HOOK')
    hook.object = head
    hook.vertex_group = neck.name
    hook.matrix_inverse = Matrix.Translation(-NECK)
    return bird
