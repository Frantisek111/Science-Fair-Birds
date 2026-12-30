"""Sunflower hulls, pale kernels and two millet colours on the V11 wire deck."""
from array import array
from functools import lru_cache
from math import cos, floor, sin, tau
from random import Random

from .cabinet import BIN_EDGES, DECK, PANE_BOTTOM, PANE_X


PICKUP = (.050, 0., .0052)
FINISHES = ("shell", "groat", "millet", "red", "straw")
# Full XYZ extents in metres, with Y the major axis for the bill handoff.
SIZES = {
    "shell": (.0051, .0095, .0033),
    "groat": (.0041, .0083, .0024),
    "millet": (.0020, .0030, .0019),
    "red": (.0021, .0028, .00195),
}


@lru_cache(maxsize=80)
def _grain(kind, variation, close):
    """Whole or broken grain. The unbroken pickup retains its measured size."""
    w, length, h = SIZES[kind]
    long = kind in ("shell", "groat")
    if long:
        profile = [(-.93, .54), (-.68, .87), (-.35, .97), (0, 1),
                   (.38, .82), (.70, .52), (.94, .17)]
    else:
        profile = [(-.82, .56), (-.46, .90), (0, 1), (.59, .79), (.85, .45)]
    n = (32 if long else 16) if close else (20 if kind == "shell" else 12 if long else 8)
    husk = kind == "shell"
    # Leave the measured pickup (whole, variant zero) exactly as authored.
    chipped = kind == "groat" and variation in (4, 7, 9)
    phase = tau*(variation*.61803399 % 1)
    if chipped:
        profile = profile[:-2] + [(.54, .668), (.66, .617)]
    verts = [(0., -length/2, 0.)]
    veins = [0.]
    faces, indices = [], []
    for t, r in profile:
        # A gentle lateral bend ends at the beak of the seed.
        bend = (.045 if long else .015) * sin(1.7*variation+1)*t*t
        for i in range(n):
            angle = tau*i/n
            if husk:
                angle += t*.145*cos(phase)
            width = r*sin(angle)
            depth = r*cos(angle)
            if long:
                # Folds on the shoulders of the husk, split seam on the kernel.
                width *= 1 - .085*sin(4*angle)**2
                if kind == "groat" and depth > 0 and i == 1:
                    depth *= .89
            u = t
            if chipped and t > .60:
                u += .023*sin(3*angle+phase) - .072*width
            if husk:
                # Irregular longitudinal ridges. Vary stripe count, length, edge
                # softness and pigment by hull, including plain black sunflower.
                width *= (.91+.075*cos(phase))*(1-.055*cos(6*angle+phase))
                depth *= .955+.035*sin(phase+2*angle)
                stain = 0.
                for stripe in range(variation % 4):
                    delta = angle-phase-stripe*2.35-.083*sin(5*t+stripe)
                    line = max(0., cos(delta))**(32+11*((variation+stripe) % 7))
                    fade = .72+.24*sin(5*t+phase+stripe)-.24*t*t
                    stain = max(stain, line*fade)
                veins.append(stain)
            else:
                veins.append(0.)
            verts.append(((width+bend)*w/2, u*length/2, depth*h/2))
    tip = len(verts)
    verts.append((0., length*(.327 if chipped else .5), 0.))
    veins.append(0.)
    tone = FINISHES.index("straw" if kind == "millet" and variation % 3 else kind)
    for i in range(n):
        j = (i+1) % n
        faces.append((0, 1+j, 1+i))
        for row in range(len(profile)-1):
            p = 1+n*row
            faces.append((p+i, p+j, p+n+j, p+n+i))
        faces.append((tip, tip-n+i, tip-n+j))
        indices.extend([tone]*(len(profile)+1))
    return verts, faces, indices, veins


def _type(rng, s, pocket=0.):
    q = rng.random()
    husks = (.236 if s > 0 else .099) + pocket*.076
    if q < husks:
        return "shell"
    if q < husks + (.105 if s > 0 else .222):
        return "groat"
    if q < (.48 if s > 0 else .515):
        return "red"
    return "millet"


def _pack(rng, s, u0, u1, v0, v1):
    """Fill a visible surface by rejecting collisions with nearby seed capsules."""
    grid = {}
    cell = .006

    def nearby(u, v, radius):
        i, j = floor(u/cell), floor(v/cell)
        for a in range(i-1, i+2):
            for b in range(j-1, j+2):
                for x, y, r in grid.get((a, b), ()):
                    if (u-x)**2 + (v-y)**2 < (radius+r)**2:
                        return True
        return False

    # Big hulls fit more often early on. Small grains find the interstices.
    for _ in range(int((u1-u0)*(v1-v0)*950_000)):
        u, v = rng.uniform(u0, u1), rng.uniform(v0, v1)
        pocket = sin(87*u+43*v+s)*cos(16*u-119*v)
        kind = _type(rng, s, pocket)
        scale = rng.uniform(.82, 1.11)
        w, length, h = (d*scale for d in SIZES[kind])
        angle = rng.uniform(0, tau)
        c, b = cos(angle), sin(angle)
        dx = (abs(c)*w+abs(b)*length)/2
        dy = (abs(b)*w+abs(c)*length)/2
        if not (u0+dx < u < u1-dx and v0+dy < v < v1-dy):
            continue
        reach = (length-w)/2
        dots = [(u-b*t, v+c*t, w*.48) for t in (-reach, 0, reach)]
        if any(nearby(*dot) for dot in dots):
            continue
        for x, y, r in dots:
            grid.setdefault((floor(x/cell), floor(y/cell)), []).append((x, y, r))
        yield kind, rng.randrange(12), u, v, scale, c, b, h


def _crest(s, x, y):
    return (.248 + .005*s + .0034*sin(87*x+92*y) + .0013*sin(228*y-s)
            + .0016*cos(72*x-97*y) + .17*(abs(y)-sum(BIN_EDGES)/2))


def _toe(s, y):
    half = (BIN_EDGES[1]-BIN_EDGES[0])/2
    edge = abs(abs(y)-sum(BIN_EDGES)/2)/half
    return .094+.004*edge**3+.00175*sin(231*y+s)+.0012*sin(662*y-s)


def _bank(s, x, y):
    # The slope runs out before the feed lip. Preserve the gap beneath the pane.
    height = .67*(x-_toe(s, y))
    return DECK + max(.0001, min(height, PANE_BOTTOM-DECK-.0036))


def _core(a, s, y0, y1):
    """Covered interior with an inclined throat. Both ends are closed."""
    cols = 36
    front, back = PANE_X+.0086, .2578
    verts, faces = [], []
    for i in range(cols+1):
        y = y0+(y1-y0)*i/cols
        # Follow the upper boundary back to front and return along the floor.
        row = [(back, DECK)]
        row += [(x, _crest(s, x, y)) for x in
                (back-(back-front)*j/22 for j in range(23))]
        toe = _toe(s, y)
        slope = [front]+[toe+(PANE_X-toe)*j/6 for j in range(6, -1, -1)]
        row += [(x, _bank(s, x, y)) for x in slope]
        row += [(toe, DECK)]
        n = len(row)
        verts.extend((x, y, z) for x, z in row)
        if i:
            for j in range(n):
                p = (i-1)*n+j
                q = (i-1)*n+(j+1) % n
                faces.append((p, p+n, q+n, q))
    faces.extend((tuple(range(n)), tuple(reversed(range(cols*n, (cols+1)*n)))))
    return a.mesh("Seed interior", "core", (0, 0, 0), verts, faces)


def _against_glass(local, rng, distance, scale):
    """Tilt the hull into depth, fitting its true outline behind the sheet."""
    angle = rng.uniform(-.252, .252)
    ct, st = cos(angle), sin(angle)
    tilted = [(x, y*ct-z*st, z*ct+y*st) for x, y, z in local]
    for form in (tilted, local):
        near = min(z for x, y, z in form)
        far = max(z for x, y, z in form)
        slack = .00415-scale*(far-near)
        if slack > .00004:
            depth = PANE_X+distance-near*scale+rng.uniform(.10, .45)*slack
            return form, depth
    raise ValueError("Sunflower thickness exceeds the available depth")


def _pigment(mesh, tones, veins):
    mesh.polygons.foreach_set("material_index", tones)
    if max(veins, default=0.) > 0.:
        attr = mesh.attributes.new("Hull striation", 'FLOAT', 'POINT')
        attr.data.foreach_set("value", veins)


def _batch(a, rng, s, y0, y1, name, *, distance=None, spill=False):
    """Two window strata, exposed top and discharge each form one editable mesh."""
    verts, faces, tones, veins = [], [], array("i"), array("f")
    if distance is not None:
        bounds = y0, y1, .0164, .260
    elif spill:
        bounds = .090, PANE_X, y0, y1
    else:
        bounds = PANE_X+.0086, .2578, y0, y1
    count = 0
    for kind, variant, u, v, scale, c, b, h in _pack(rng, s, *bounds):
        local, polys, labels, pigment = _grain(kind, variant, False)
        placed = []
        if distance is not None:
            if v > _crest(s, PANE_X+.0086, u):
                continue
            # Occasionally see the second bed between the frontmost pieces.
            if distance == 0 and rng.random() < .091+.079*sin(178*u-104*v+s):
                continue
            form, level = _against_glass(local, rng, distance, scale)
            for x, y, z in form:
                placed.append((level+scale*z, u+scale*(c*x-b*y), v+scale*(b*x+c*y)))
        else:
            if spill and u < _toe(s, v)-.0012:
                continue
            surface = _bank if spill else _crest
            rise = (surface(s, u+.001, v)-surface(s, u-.001, v))/.002
            ct = 1/(1+rise*rise)**.5
            st = rise*ct
            level = surface(s, u, v) + h*.46/ct
            for x, y, z in local:
                along = c*x-b*y
                placed.append((u+scale*(along*ct-z*st), v+scale*(b*x+c*y),
                               level+scale*(along*st+z*ct)))
            if spill:
                # Settle the actual inclined hull on the irregular bank. Allow
                # 0.1 mm burial in the feed, never below the top of the wires.
                lift = max(_bank(s, x, y)-.0001-z for x, y, z in placed)
                placed = [(x, y, z+lift) for x, y, z in placed]
                if any(x >= PANE_X-.003 and z >= PANE_BOTTOM for x, y, z in placed):
                    continue
        start = len(verts)
        verts.extend(placed)
        faces.extend(tuple(start+i for i in face) for face in polys)
        tones.extend(labels)
        veins.extend(pigment)
        count += 1
    obj = a.mesh(name, FINISHES, (0, 0, 0), verts, faces, smooth=True)
    _pigment(obj.data, tones, veins)
    obj["pieces"] = count
    return obj


def _chamber(a, s):
    y0, y1 = sorted(s*x for x in BIN_EDGES)
    rng = Random(7204+s)
    return (
        _core(a, s, y0, y1),
        _batch(a, rng, s, y0, y1, "Hulls against acrylic", distance=0),
        _batch(a, rng, s, y0, y1, "Second seed layer", distance=.00415),
        _batch(a, rng, s, y0, y1, "Fill crest"),
        _batch(a, rng, s, y0, y1, "Feed slope", spill=True),
    )


def _single(a, kind, variant, name, at):
    verts, faces, tones, veins = _grain(kind, variant, True)
    obj = a.mesh(name, FINISHES, at, verts, faces, smooth=True)
    _pigment(obj.data, tones, veins)
    return obj


def populate(a):
    """Link the loose tray pieces. Keep exactly one independent, unkeyed pickup."""
    a.section("05 · Split grain and pickup")
    chambers = _chamber(a, 1), _chamber(a, -1)
    rng, shapes, used = Random(961), {}, []
    for attempt in range(180):
        # A few broken pieces below the camera interrupt the dark opening
        # between the feed slopes. Keep the bill target alone at the front.
        middle = attempt % 4 == 0
        x = rng.uniform(.089, .114) if middle else rng.uniform(.038, .085)
        row = 28 if middle else 71
        y = rng.randint(-row, row)*.00126  # land on a longitudinal wire
        if abs(y) < .014 and x < .076:
            continue
        kind = _type(rng, 1 if y > 0 else -1)
        key = (kind, rng.choice((4, 7, 9)) if middle and kind == "groat" else rng.randrange(4))
        scale = rng.uniform(.89, 1.07)
        radius = SIZES[kind][1]*scale/2
        if not middle and x+radius > .089 and abs(y)+radius > BIN_EDGES[0]:
            continue
        if any((x-u)**2 + (y-v)**2 < (radius+r)**2 for u, v, r in used):
            continue
        used.append((x, y, radius))
        # A ridged shell can be thinner than its nominal packing capsule.
        bottom = min(p[2] for p in _grain(*key, True)[0])
        at = (x, y, DECK - scale*bottom)
        if key in shapes:
            obj = a.link("Tray · " + kind, shapes[key], at)
        else:
            obj = _single(a, *key, "Tray · " + kind, at)
            shapes[key] = obj.data
        obj.scale = (scale,)*3
        obj.rotation_euler.z = rng.uniform(0, tau)
        if len(used) >= 68:
            break
    kernel = _single(a, "groat", 0, "Pickup · kernel", PICKUP)
    return kernel, chambers
