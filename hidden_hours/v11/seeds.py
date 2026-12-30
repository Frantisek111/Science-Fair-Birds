"""Sunflower hulls, pale kernels and two millet colours on the V11 wire deck."""
from array import array
from bisect import bisect_left, bisect_right
from functools import lru_cache
from math import cos, inf, pi, sin, tau
from random import Random

from .bamboo import SEED_AXIS, SEED_COAT, SEED_TONE
from .cabinet import BIN_EDGES, DECK, PANE_BOTTOM, PANE_X


PICKUP = (.050, 0., .0052)
WIRE_PITCH = .00126  # upper, X-running wires in cabinet._grate
MIRROR = round(sum(BIN_EDGES)/WIRE_PITCH)*WIRE_PITCH
FINISHES = ("shell", "groat", "millet", "red", "straw")
# Full XYZ extents in metres, with Y the major axis for the bill handoff.
SIZES = {
    "shell": (.0051, .0095, .0033),
    "groat": (.0041, .0083, .0024),
    "millet": (.0020, .0030, .0019),
    "red": (.0021, .0028, .00195),
}


def _stripe_delta(angle, phase, stripe, t):
    """Angle from the centre of one of the shell's original broad markings."""
    return angle-phase-stripe*2.35-.083*sin(5*t+stripe)


def _coat(kind, variant, n, phase, chipped, t, radius, angle):
    """Signed distance across the fold, its local strength and the worn end."""
    wave = sin(phase+3.7*t)
    span = radius
    heel = (.19+.09*cos(phase))*max(0., (-t-.79)/.21)
    if kind == "shell":
        fold = strength = 0.
        if variant % 4 and radius:
            # Pick the nearest stripe around the ring. Reverse the other
            # shoulders so the sign agrees across the narrow wrap past zero.
            bands = ((_stripe_delta(angle, phase, i, t), i) for i in range(variant % 4))
            delta, stripe = max(bands, key=lambda pair: cos(pair[0]))
            fold = (delta if stripe == 0 else -delta) + .018*wave
            # Taper the group with the hull and fade before the next centre
            # can take over. Oil-black variants have no group at all.
            span = (.76+.24*radius)*(.98+.14*cos(phase+stripe+2.7*t))
            strength = min(1., max(0., (cos(delta)-.83)*8.))
            strength *= .84+.15*sin(phase+stripe+4.3*t)
        wear = .31*max(0., (t-.82)/.18)
    elif kind == "groat":
        # Meet the actual depressed meridian (sample 1) on the upper face.
        # The return on the other face is shallower and sometimes interrupted.
        fold = angle-tau/n-.026*wave-.016*sin(3*phase+9.4*t)
        strength = (.72+.24*cos(angle))*(1.-.58*max(0., sin(phase+5*t))**2)
        # A broad cut heel with a broken margin, separate from the point.
        heel = (.59+.16*sin(phase+3*angle)+.12*cos(7*angle-phase))*max(0., (-t-.61)/.39)
        if chipped:
            # The last ring is cut on a slant. Catch the pale exposed interior
            # at different heights around it, leaving the cut face unpolished.
            wear = min(.93, max(0., (t-.565)*7.4+.16*sin(5*angle+phase)))
        else:
            wear = .78*max(0., (t-.65)/.35)
    else:
        # A single curling overlap of the two glossy millet bracts.
        fold = angle-phase-.17*wave
        strength = .56+.34*cos(fold)
        wear = .61*max(0., (t-.68)/.32)
    return span*sin(fold), strength*min(1., 2.4*radius), max(heel, wear)


@lru_cache(maxsize=160)
def _grain(kind, variation, close, deep=False):
    """Whole or broken grain. The unbroken pickup retains its measured size."""
    w, length, h = SIZES[kind]
    long = kind in ("shell", "groat")
    if long:
        profile = [(-.93, .54), (-.68, .87), (-.35, .97), (0, 1),
                   (.38, .82), (.70, .52), (.94, .17)]
    else:
        profile = [(-.82, .56), (-.46, .90), (0, 1), (.59, .79), (.85, .45)]
    n = (32 if long else 16) if close else (20 if kind == "shell" else 12 if long else 8)
    if deep:
        n = 8
    husk = kind == "shell"
    # Leave the measured pickup (whole, variant zero) exactly as authored.
    chipped = kind == "groat" and variation in (4, 7, 9)
    phase = tau*(variation*.61803399 % 1)
    if chipped:
        profile = profile[:-2] + [(.54, .724), (.66, .59)]
    verts = [(0., -length/2, 0.)]
    veins = [0.]
    faces, indices = [], []
    axis, coat = array("f"), array("f")

    def mark(width, t, depth, r, angle):
        if not deep:
            # Capture before settling, turning, scaling or shearing the pile.
            axis.extend((width, t, depth))
            coat.extend(_coat(kind, variation, n, phase, chipped, t, r, angle))

    mark(0., -1., 0., 0., 0.)
    for t, r in profile:
        # A gentle lateral bend ends at the beak of the seed.
        bend = (.045 if long else .015) * sin(1.7*variation+1)*t*t
        for i in range(n):
            angle = tau*i/n
            if husk:
                # Twist the ridges while keeping both supporting meridians at
                # depth zero. Every other point projects inside their outline.
                angle += t*.145*cos(phase)*cos(angle)
            width = r*sin(angle)
            depth = r*cos(angle)
            if long:
                # Folds on the shoulders of the husk, split seam on the kernel.
                width *= 1 - .085*sin(4*angle)**2
                if kind == "groat" and depth > 0 and i == 1:
                    depth *= .89
            u = t
            if chipped and t > .60:
                u -= .033*width
            if husk:
                # Irregular longitudinal ridges. Vary stripe count, length, edge
                # softness and pigment by hull, including plain black sunflower.
                width *= (.91+.075*cos(phase))*(1-.045*(1+cos(6*angle+phase))*cos(angle)**2)
                depth *= .955+.035*sin(phase+2*angle)
                stain = 0.
                for stripe in range(variation % 4):
                    delta = _stripe_delta(angle, phase, stripe, t)
                    line = max(0., cos(delta))**(32+11*((variation+stripe) % 7))
                    fade = .72+.24*sin(5*t+phase+stripe)-.24*t*t
                    stain = max(stain, line*fade)
                veins.append(stain)
            else:
                veins.append(0.)
            verts.append(((width+bend)*w/2, u*length/2, depth*h/2))
            mark(width, u, depth, r, angle)
    tip = len(verts)
    verts.append((0., length*(.35 if chipped else .5), 0.))
    mark(0., .70 if chipped else 1., 0., 0., 0.)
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
    return verts, faces, indices, veins, axis, coat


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


def _chain(points, sign):
    """Lower (+1) or upper (-1) contact edges, ordered by increasing Y."""
    edge = []
    for y, z in points:
        while len(edge) >= 2:
            (u, v), (a, b) = edge[-2:]
            if sign*((a-u)*(z-b)-(b-v)*(y-a)) > 0.:
                break
            edge.pop()
        edge.append((y, z))
    return edge


def _at(edge, y):
    """Interpolate along the edge, including steps with repeated Y values."""
    i = bisect_right(edge, (y, inf))
    if not i:
        return edge[0][1]
    if i == len(edge):
        return edge[-1][1]
    a, b = edge[i-1]
    u, v = edge[i]
    return b+(v-b)*(y-a)/(u-a)


def _rest(surface, bottom, y):
    """Lower until contact. A linear gap reaches its minimum at a vertex of
    one of the two curves. Check both sets, including the sides of each step.
    """
    left, right = y+bottom[0][0], y+bottom[-1][0]
    i = bisect_left(surface, (left,))
    j = bisect_right(surface, (right, inf))
    rise = max(_at(surface, y+u)-z for u, z in bottom)
    for u, z in surface[i:j]:
        rise = max(rise, z-_at(bottom, u-y))
    return rise


def _cover(surface, top, y, z):
    """Replace only the skyline hidden by the new grain, keeping both steps."""
    left, right = y+top[0][0], y+top[-1][0]
    i = bisect_left(surface, (left,))
    j = bisect_right(surface, (right, inf))
    ridge = [(left, _at(surface, left))]
    ridge.extend((y+u, z+v) for u, v in top)
    ridge.append((right, _at(surface, right)))
    surface[i:j] = ridge


def _crest(s, x, y):
    return (.248 + .005*s + .0034*sin(87*x+92*y) + .0013*sin(228*y-s)
            + .0016*cos(72*x-97*y) + .17*(abs(y)-sum(BIN_EDGES)/2))


def _toe(s, y):
    half = (BIN_EDGES[1]-BIN_EDGES[0])/2
    edge = abs(abs(y)-sum(BIN_EDGES)/2)/half
    return .094+.004*edge**3+.00175*sin(231*y+s)+.0012*sin(662*y-s)


def _pile(s, x, width, seed, *, spill, deep):
    """Settle a vertical slice from the wires up, in the plane X = x.

    The two broad meridians of each grain lie on that plane. Their contact
    is shared in 3D. Vary thickness either side without crossing into the
    next slice. The pile has no solid backing or hidden support surface.
    """
    rng = Random(seed)
    # A little lateral runout is possible in front of the slide stops.
    runout = .0018 if spill and x+width/2 < .11185 else 0.
    inner = BIN_EDGES[0]+.0001-runout
    lo, hi = sorted((s*inner, s*(MIRROR-inner)))
    surface = [(lo, DECK), (hi, DECK)]
    misses = 0
    for _ in range(260 if spill else 3200):
        if misses >= 26:
            break
        misses += 1
        kind = _type(rng, s, .56*sin(227*x+seed))
        # Keep some narrow courses of millet between the larger shells.
        if kind in ("shell", "groat") and rng.random() < .47:
            kind = "millet"
        if .82*SIZES[kind][2] > width-.00005:
            kind = "groat" if width > .00214 else "millet"
        data = _grain(kind, rng.randrange(12), False, deep)
        h = SIZES[kind][2]
        scale = rng.uniform(.82, min(1.11, (width-.00005)/h))
        angle = rng.uniform(0., tau)
        if spill and kind in ("shell", "groat"):
            angle = rng.choice((-.5*pi, .5*pi))+rng.uniform(-.51, .51)
        c, b = scale*cos(angle), scale*sin(angle)
        outline = sorted((c*u-b*v, b*u+c*v) for u, v, d in data[0] if abs(d) < 1e-10)
        bottom, top = _chain(outline, 1), _chain(outline, -1)
        toe, low = min(bottom, key=lambda p: p[1])
        high = max(v for u, v in top)
        start, end = lo-bottom[0][0], hi-bottom[-1][0]
        best = None
        # Try different hollows, then refine the seat toward a lower neighbour.
        for trial in range(8):
            if trial < 4:
                y = rng.uniform(start, end)
            elif best is not None:
                y = best[1]+(-.00042, .00042, -.00016, .00016)[trial-4]
            else:
                break
            if not start <= y <= end:
                continue
            z = _rest(surface, bottom, y)
            if z+low <= DECK+1e-10:
                y = round((y+toe)/WIRE_PITCH)*WIRE_PITCH-toe
                if not start <= y <= end:
                    continue
                z = _rest(surface, bottom, y)
            if spill:
                ceiling = min(PANE_BOTTOM-.00019, DECK+.65*(x+.0024-_toe(s, y)))
            else:
                ceiling = _crest(s, x, y)
            if z+high <= ceiling and (best is None or z < best[0]):
                best = z, y
        if best is None:
            continue
        z, y = best
        _cover(surface, top, y, z)
        misses = 0
        # Lightly vary the two sides while retaining the supporting outline.
        limit = min(scale*1.14, (width-.00005)/h)
        front, back = (rng.uniform(.96*scale, limit) for _ in range(2))
        placed = []
        for u, v, d in data[0]:
            px = x+d*(front if d < 0 else back)
            py, pz = y+c*u-b*v, z+b*u+c*v
            if spill:
                # All outlet piles lean forward together. An affine shear
                # along X preserves their contacts and the X-running wires.
                px -= .00023+.046*(PANE_BOTTOM-pz)+.007*(s*py-MIRROR/2)
            placed.append((px, py, pz))
        yield placed, data[1:], z+low <= DECK+1e-10


def _pigment(mesh, tones, veins, axis, coat, shade):
    mesh.polygons.foreach_set("material_index", tones)
    if max(veins, default=0.) > 0.:
        attr = mesh.attributes.new("Hull striation", 'FLOAT', 'POINT')
        attr.data.foreach_set("value", veins)
    if axis:
        for label, field in ((SEED_AXIS, axis), (SEED_COAT, coat)):
            attr = mesh.attributes.new(label, 'FLOAT_VECTOR', 'POINT')
            attr.data.foreach_set("vector", field)
        attr = mesh.attributes.new(SEED_TONE, 'FLOAT', 'POINT')
        attr.data.foreach_set("value", shade)


def _tone(index, size):
    """One stable shade for the whole grain, independent of the packing RNG."""
    return array("f", [(.5 + .61803399*index) % 1.])*size


def _batch(a, s, name, slices, *, spill=False, deep=False):
    """Join closed, separately selectable grains, retaining per-point pigment."""
    verts, faces, tones, veins = [], [], array("i"), array("f")
    axis, coat, shade = array("f"), array("f"), array("f")
    count = on_wire = 0
    wire_error = 0.
    origin = slices[0][0]
    # In the right outlet a short run of russet millet reads as a stripe in
    # T2. Pick the foremost seated grain near each of two physical wires.
    # Keep the cached hulls, their random sequence and every contact intact.
    accents = {-40: "straw", -45: "millet"} if spill and s < 0 else {}
    front = {}
    for x, width, seed in slices:
        for placed, (polys, labels, pigment, frame, marks), grounded in _pile(
                s, x, width, seed, spill=spill, deep=deep):
            start = len(verts)
            verts.extend((px-origin, py, pz) for px, py, pz in placed)
            faces.extend(tuple(start+i for i in face) for face in polys)
            tones.extend(labels)
            veins.extend(pigment)
            if not deep:
                axis.extend(frame)
                coat.extend(marks)
                shade.extend(_tone(seed+count, len(placed)))
            count += 1
            on_wire += grounded
            if grounded:
                _, y, z = min(placed, key=lambda p: p[2])
                wire_error = max(wire_error, abs(y-round(y/WIRE_PITCH)*WIRE_PITCH), abs(z-DECK))
                if accents and x < .103 and labels[0] == FINISHES.index("red"):
                    centre = sum(p[1] for p in placed)/len(placed)
                    for wire in accents:
                        offset = abs(centre-wire*WIRE_PITCH)
                        if offset < WIRE_PITCH:
                            candidate = (x, offset, len(tones)-len(labels), len(tones))
                            if wire not in front or candidate < front[wire]:
                                front[wire] = candidate
    for wire, (_, _, first, end) in front.items():
        tones[first:end] = array("i", [FINISHES.index(accents[wire])])*(end-first)
    obj = a.mesh(name, FINISHES, (origin, 0, 0), verts, faces, smooth=True)
    _pigment(obj.data, tones, veins, axis, coat, shade)
    if accents:
        obj["retinted_grains"] = len(front)
    obj["pieces"] = count
    obj["on_wires"] = on_wire
    obj["wire_error_m"] = wire_error
    return obj


def _chamber(a, s):
    """Real piles to the rear wall. Link rearranged interior courses in depth."""
    root = a.link("Left grain" if s > 0 else "Right grain", None, (0, 0, 0))
    root.empty_display_size = .008
    batches, sources = [], []
    rng = Random(7204+s)
    widths = (.00360, .00260, .00370)
    x = PANE_X+.0001
    seed = 9240+50*s
    # Fourteen groups fill 138.6 mm. Each distinct front mesh has its own
    # packing. Half turns in the interior map wire centres to wire centres.
    for depth in range(14):
        order = list(range(3))
        if depth:
            rng.shuffle(order)
        for i in order:
            width = widths[i]
            middle = x+width/2
            if not depth:
                name = ("Hulls against acrylic", "Second seed layer", "Inner mix")[i]
                obj = _batch(a, s, name, [(middle, width, seed+i)], deep=i > 0)
                sources.append(obj)
            else:
                source = sources[i]
                turn = rng.random() < .5
                y = s*MIRROR if turn else 0.
                obj = a.link("Stored grain", source.data, (middle, y, 0))
                obj.rotation_euler.z = pi if turn else 0.
                obj["pieces"] = source["pieces"]
                obj["on_wires"] = source["on_wires"]
            obj.parent = root
            batches.append(obj)
            x += width

    # Short, independent piles step down to the deck. Vary course thickness
    # and leave the loose grains around the pickup a separate footprint.
    x = PANE_X
    runout = []
    outlet_widths = (.0037, .0025, .0035, .00335, .0022, .0036, .0032, .00247, .0037)
    for i, width in enumerate(outlet_widths):
        runout.append((x-width/2, width, seed+10+i))
        x -= width
    spill = _batch(a, s, "Grain at the outlet", runout, spill=True)
    spill.parent = root
    batches.append(spill)
    front = sources[0]
    root["pane_gap_m"] = front.location.x+min(v.co.x for v in front.data.vertices)-PANE_X
    root["outlet_gap_m"] = PANE_BOTTOM-max(v.co.z for v in spill.data.vertices)
    root["unique_vertices"] = sum(len(o.data.vertices) for o in (*sources, spill))
    root["wire_contacts"] = sum(o["on_wires"] for o in batches)
    root["wire_error_m"] = max(o["wire_error_m"] for o in (*sources, spill))
    print("V11", root.name, root["unique_vertices"], "unique vertices,",
          spill["pieces"], "outlet grains,", root["wire_contacts"], "wire contacts,",
          "worst wire error m", root["wire_error_m"], "slide gaps m",
          root["pane_gap_m"], root["outlet_gap_m"])
    return (root, *batches)


def _single(a, kind, variant, name, at):
    verts, faces, tones, veins, axis, coat = _grain(kind, variant, True)
    obj = a.mesh(name, FINISHES, at, verts, faces, smooth=True)
    _pigment(obj.data, tones, veins, axis, coat, _tone(variant, len(verts)))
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
        y = rng.randint(-row, row)*WIRE_PITCH
        if abs(y) < .014 and x < .076:
            continue
        kind = _type(rng, 1 if y > 0 else -1)
        key = (kind, rng.choice((4, 7, 9)) if middle and kind == "groat" else rng.randrange(4))
        scale = rng.uniform(.89, 1.07)
        radius = SIZES[kind][1]*scale/2
        if not middle and x+radius > .089:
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
