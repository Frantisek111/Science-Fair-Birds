"""Sunflower hulls, pale kernels and two millet colours on the V11 wire deck."""
from array import array
from functools import lru_cache
from math import cos, floor, sin, tau
from random import Random

from .cabinet import BIN_EDGES, DECK, PANE_BOTTOM, PANE_X


PICKUP = (.050, 0., .0052)
FINISHES = ("shell", "stripe", "groat", "millet", "red")
# Full XYZ extents in metres, with Y the major axis for the bill handoff.
SIZES = {
    "shell": (.0051, .0095, .0033),
    "groat": (.0041, .0083, .0024),
    "millet": (.0020, .0030, .0019),
    "red": (.0021, .0028, .00195),
}


@lru_cache(maxsize=32)
def _grain(kind, variation, close):
    """A closed husk. The end points and central section preserve measured size."""
    w, length, h = SIZES[kind]
    long = kind in ("shell", "groat")
    if long:
        profile = [(-.93, .54), (-.68, .87), (-.35, .97), (0, 1),
                   (.38, .82), (.70, .52), (.94, .17)]
    else:
        profile = [(-.82, .56), (-.46, .90), (0, 1), (.59, .79), (.85, .45)]
    n = (32 if long else 16) if close else (12 if long else 8)
    verts = [(0., -length/2, 0.)]
    faces, indices = [], []
    for t, r in profile:
        # A gentle lateral bend ends at the beak of the seed.
        bend = (.045 if long else .015) * sin(1.7*variation+1)*t*t
        for i in range(n):
            angle = tau*i/n
            width = r*sin(angle)
            depth = r*cos(angle)
            if long:
                # Folds on the shoulders of the husk, split seam on the kernel.
                width *= 1 - .085*sin(4*angle)**2
                if kind == "groat" and depth > 0 and i == 1:
                    depth *= .89
            verts.append(((width+bend)*w/2, t*length/2, depth*h/2))
    tip = len(verts)
    verts.append((0., length/2, 0.))
    for i in range(n):
        j = (i+1) % n
        tone = FINISHES.index(kind)
        if kind == "shell" and variation:
            stripe = (i+variation) % (n//2)
            if stripe == 1 or (variation == 3 and stripe == n//3):
                tone = FINISHES.index("stripe")
        faces.append((0, 1+j, 1+i))
        for row in range(len(profile)-1):
            p = 1+n*row
            faces.append((p+i, p+j, p+n+j, p+n+i))
        faces.append((tip, tip-n+i, tip-n+j))
        indices.extend([tone]*(len(profile)+1))
    return verts, faces, indices


def _type(rng, s):
    q = rng.random()
    if q < (.36 if s > 0 else .15):
        return "shell"
    if q < .46:
        return "groat"
    if q < (.58 if s > 0 else .70):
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
        kind = _type(rng, s)
        scale = rng.uniform(.86, 1.11)
        w, length, h = (d*scale for d in SIZES[kind])
        angle = rng.uniform(0, tau)
        c, b = cos(angle), sin(angle)
        u, v = rng.uniform(u0, u1), rng.uniform(v0, v1)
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
        yield kind, rng.randrange(4), u, v, scale, c, b, h


def _crest(s, x, y):
    return (.248 + .005*s + .0021*sin(87*x+92*y) + .0013*sin(228*y-s)
            + .0016*cos(72*x-97*y))


def _bank(s, x, y):
    # The slope runs out before the feed lip. Preserve the gap beneath the pane.
    height = .57*(x-.094) + .0007*cos(y*242+s)
    return DECK + max(.0001, min(height, PANE_BOTTOM-DECK-.0036))


def _core(a, s, y0, y1):
    """Covered interior with an inclined throat. Both ends are closed."""
    cols = 16
    front, back = PANE_X+.0086, .2578
    verts, faces = [], []
    for i in range(cols+1):
        y = y0+(y1-y0)*i/cols
        # Follow the upper boundary back to front and return along the floor.
        row = [(back, DECK)]
        row += [(x, _crest(s, x, y)) for x in
                (back-(back-front)*j/22 for j in range(23))]
        row += [(x, _bank(s, x, y)) for x in (front, .116, .106, .095)]
        row += [(.095, DECK)]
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
    angle = rng.uniform(-.135, .135)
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


def _batch(a, rng, s, y0, y1, name, *, distance=None, spill=False):
    """Two window strata, exposed top and discharge each form one editable mesh."""
    verts, faces, tones = [], [], array("i")
    if distance is not None:
        bounds = y0, y1, .0164, .260
    elif spill:
        bounds = .092, PANE_X, y0, y1
    else:
        bounds = PANE_X+.0086, .2578, y0, y1
    count = 0
    for kind, variant, u, v, scale, c, b, h in _pack(rng, s, *bounds):
        local, polys, labels = _grain(kind, variant, False)
        placed = []
        if distance is not None:
            if v > _crest(s, PANE_X+.0086, u):
                continue
            form, level = _against_glass(local, rng, distance, scale)
            for x, y, z in form:
                placed.append((level+scale*z, u+scale*(c*x-b*y), v+scale*(b*x+c*y)))
        else:
            surface = _bank if spill else _crest
            rise = (surface(s, u+.001, v)-surface(s, u-.001, v))/.002
            ct = 1/(1+rise*rise)**.5
            st = rise*ct
            level = surface(s, u, v) + h*.46/ct
            for x, y, z in local:
                along = c*x-b*y
                placed.append((u+scale*(along*ct-z*st), v+scale*(b*x+c*y),
                               level+scale*(along*st+z*ct)))
            if spill and any(PANE_X-.003 <= x <= PANE_X and z >= PANE_BOTTOM
                             for x, y, z in placed):
                continue
        start = len(verts)
        verts.extend(placed)
        faces.extend(tuple(start+i for i in face) for face in polys)
        tones.extend(labels)
        count += 1
    obj = a.mesh(name, FINISHES, (0, 0, 0), verts, faces, smooth=True)
    obj.data.polygons.foreach_set("material_index", tones)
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
    verts, faces, tones = _grain(kind, variant, True)
    obj = a.mesh(name, FINISHES, at, verts, faces, smooth=True)
    obj.data.polygons.foreach_set("material_index", tones)
    return obj


def populate(a):
    """Link the loose tray pieces. Keep exactly one independent, unkeyed pickup."""
    a.section("05 · Split grain and pickup")
    chambers = _chamber(a, 1), _chamber(a, -1)
    rng, shapes, used = Random(961), {}, []
    for _ in range(150):
        x = rng.uniform(.038, .087)
        y = rng.randint(-71, 71)*.00126  # land on a longitudinal wire
        if abs(y) < .014 and x < .076:
            continue
        kind = _type(rng, 1 if y > 0 else -1)
        key = (kind, rng.randrange(4))
        scale = rng.uniform(.89, 1.07)
        radius = SIZES[kind][1]*scale/2
        if any((x-u)**2 + (y-v)**2 < (radius+r)**2 for u, v, r in used):
            continue
        used.append((x, y, radius))
        at = (x, y, DECK + scale*SIZES[kind][2]/2)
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
