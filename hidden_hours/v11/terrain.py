"""A continuous snow surface with photogrammetric relief and exposed borders."""
from math import cos, exp, floor, pi, sin, tau
from random import Random
from types import SimpleNamespace

import numpy as np
from mathutils import Vector

from .branch import Batch, UP, deposit
from .contract import GROUND, SUPPORT
from .environment import Surface, mottled


# The publisher's dimensions are zero for both packs. These two estimates
# also drive the sampled geometry. Rebuild after changing either one.
FRESH_REPEAT_M = 2.
THAW_REPEAT_M = 2.


def _falloff(x, y):
    return exp(-(x*x+y*y))


def _edge(x, y):
    # A crossing track, a sheltered hedge margin, and small warm root zones.
    track = (y-2.34-.56*sin(.81*x)-.12*cos(3.1*x))/.43
    slope = (x-4.8-.58*sin(.96*y))/.74
    shelter = (_falloff((x+1.98)/.55, (y-.83)/.61) +
               _falloff((x-SUPPORT[0])/.27, (y-SUPPORT[1])/.26))
    return min(1., .86*exp(-track*track) + .78*exp(-slope*slope) + .86*shelter)


def _patch(x, y):
    """Warp the two exposures gently in the same world-metre UV field."""
    return (x + .128*sin(.51*x+.76*y) + .027*cos(2.56*y),
            y + .083*cos(.73*x-.47*y) + .021*sin(2.94*x))


def _scan(lib, slug, repeat, depth):
    colour = lib.image(slug, ("color", "albedo", "diffuse"), 2048, colour=True)
    normal = lib.image(slug, ("normalgl", "nor_gl"), 2048)
    rough = lib.image(slug, ("roughness",), 2048)
    relief = lib.image(slug, ("displacement", "height"), 2048)
    # Filter the height signal before sampling the physical mesh. The GL
    # normal and fine grain carry detail below the ground grid's spacing.
    raw = np.empty(len(relief.pixels), dtype=np.float32)
    relief.pixels.foreach_get(raw)
    levels = raw.reshape(64, 32, 64, 32, -1)[:, :, :, :, 0].mean(axis=(1, 3))
    levels = (levels-levels.mean())*depth
    return SimpleNamespace(slug=slug, colour=colour, normal=normal, rough=rough,
                           levels=levels, repeat=repeat)


def _sample(scan, u, v):
    x, y = 64*u/scan.repeat-.5, 64*v/scan.repeat-.5
    i, j = floor(x), floor(y)
    s, t = x-i, y-j
    a, b = scan.levels[j % 64], scan.levels[(j+1) % 64]
    return float((1-t)*((1-s)*a[i % 64] + s*a[(i+1) % 64]) +
                 t*((1-s)*b[i % 64] + s*b[(i+1) % 64]))


def _grade(x, y, fresh, thaw):
    u, v = _patch(x, y)
    edge = _edge(x, y)
    relief = (1-edge)*_sample(fresh, u, v) + edge*_sample(thaw, u, v)
    distance = (x-SUPPORT[0])**2 + (y-SUPPORT[1])**2
    bank = .37*exp(-((y-4.2-.48*sin(.76*x))/1.76)**2)
    bank += .56*exp(-((x-8.5-.67*sin(.54*y))/3.1)**2)
    bank += 1.47*(1-exp(-distance/510))*(1+.31*cos(.36*y+.18*x))
    rolls = .032*sin(1.6*x+.6*y) + .068*sin(.85*y-.55*x) + .023*cos(2.14*y)
    crust = .006*cos(6*x-4.4*y) + .003*sin(9.3*x+12.1*y) - .024*edge
    return GROUND + (1-exp(-distance/.24))*(bank + rolls + crust + relief)


def _mapped(s, coord, scan, x, y):
    estimate = s.node("Value", x-465, y-85, scan.slug + "  •  Repeat in metres")
    estimate.outputs[0].default_value = scan.repeat
    rate = s.node("Math", x-215, y-85, "Tiles per metre")
    rate.operation = 'DIVIDE'
    rate.inputs[0].default_value = 1.
    s.put(rate.inputs[1], estimate.outputs[0])
    n = s.node("VectorMath", x, y, scan.slug)
    n.operation = 'SCALE'
    s.put(n.inputs[0], coord)
    s.put(n.inputs["Scale"], rate.outputs[0])
    return n.outputs[0]


def _ground_material(fresh, thaw):
    s = Surface("Open crust and thinned track", (.71, .72, .72), .74)
    coords = s.node("TexCoord", -2330, 380)
    m = s.node("Attribute", -1510, 1200, "Exposure on the bank")
    m.attribute_name = "Thaw"
    breakup = s.noise(coords.outputs["Object"], 3.25, 4, -1520, 840)
    delta = s.node("Math", -1220, 1140)
    delta.operation = 'SUBTRACT'
    s.put(delta.inputs[0], m.outputs["Fac"])
    s.put(delta.inputs[1], breakup)
    rim = s.node("MapRange", -980, 1140)
    rim.interpolation_type = 'SMOOTHSTEP'
    rim.inputs["From Min"].default_value = -.21
    rim.inputs["From Max"].default_value = .24
    s.put(rim.inputs["Value"], delta.outputs[0])
    mask = rim.outputs["Result"]
    maps = []
    for i, scan in enumerate((fresh, thaw)):
        uv = _mapped(s, coords.outputs["UV"], scan, -1450, 390-i*480)
        maps.append([s.texture(image, uv, -1070+i*320, 605-j*335)
                     for j, image in enumerate((scan.colour, scan.rough, scan.normal))])
    colour, rough, normal = [s.mix(mask, a, b, -366, 620-330*j)
                             for j, (a, b) in enumerate(zip(*maps))]
    s.put(s.inputs["Base Color"], colour)
    s.put(s.inputs["Roughness"], rough)
    s.inputs["IOR"].default_value = 1.32
    grain = s.noise(coords.outputs["Object"], 1070., 2, -365, -387)
    s.put(s.inputs["Normal"], s.bump(grain, .00021, .24, 245, -108,
                                     s.normal(normal, .86, -40, -40)))
    return s.mat


def _crust(fresh):
    """Triplanar snow on small irregular caps. Preserve their modelled edges."""
    s = Surface("Mounded snow", (.76, .77, .77), .72)
    xyz = s.node("TexCoord", -1900, 100).outputs["Object"]
    uv = _mapped(s, xyz, fresh, -1150, 400)
    for i, (name, image) in enumerate((("Base Color", fresh.colour), ("Roughness", fresh.rough))):
        tex = s.node("TexImage", -825, 610-i*335)
        tex.image, tex.projection, tex.projection_blend = image, 'BOX', .24
        s.put(tex.inputs["Vector"], uv)
        s.put(s.inputs[name], tex.outputs["Color"])
    clusters = s.noise(xyz, 166., 4, -825, -60)
    grains = s.noise(xyz, 1310., 2, -825, -402)
    relief = s.bump(clusters, .0014, .49, -430, -30)
    s.put(s.inputs["Normal"], s.bump(grains, .00028, .41, -80, -110, relief))
    s.inputs["IOR"].default_value = 1.31
    s.inputs["Subsurface Weight"].default_value = .046
    s.inputs["Subsurface Scale"].default_value = .002
    return s.mat


def _surface(g, group, fresh, thaw):
    # One indexed sheet. Denser foreground, then gradual coarsening out
    # beyond the tree line. No coincident meshes at the melt boundary.
    half = ([i*.06 for i in range(81)] + [4.8+.18*i for i in range(1, 53)] +
            [14.16+.83*i for i in range(1, 41)])
    coords = [-x for x in reversed(half[1:])] + half
    n = len(coords)
    grid, uv, thawed = Batch(uv=True), [], []
    for j, y in enumerate(coords):
        for i, x in enumerate(coords):
            grid.verts.append((x, y, g.height(x, y)))
            uv.append(_patch(x, y))
            thawed.append(_edge(x, y))
            if i and j:
                a = (j-1)*n+i-1
                grid.faces.append((a, a+1, a+n+1, a+n))
    grid.uv = np.asarray(uv, dtype=np.float32)[np.asarray(grid.faces, dtype=np.int32)].ravel()
    obj = grid.emit(group, "Snow  •  Track below the hedge", _ground_material(fresh, thaw))
    attr = obj.data.attributes.new("Thaw", 'FLOAT', 'POINT')
    attr.data.foreach_set("value", np.asarray(thawed, dtype=np.float32))
    return obj


def _leaf(blade, vein, base, length, angle, curl):
    tangent = Vector((cos(angle), sin(angle), 0.))
    side = UP.cross(tangent)
    stem = []
    for i in range(11):
        t = i*.1
        centre = base + length*(tangent*t + side*.093*sin(t*3) + UP*(curl*t*t+.06*sin(5*t)))
        stem.append(centre)
        width = length*(.011+.231*sin(pi*t)**.77)*(.92+.08*cos(28*t))
        bend = UP*(.31*width)
        j = len(blade.verts)
        blade.verts.extend((centre - side*width + bend, centre, centre + side*width*.85 + bend*.6))
        if i:
            blade.faces.extend(((j-3, j, j+1, j-2), (j-2, j+1, j+2, j-1)))
    vein.tube(stem[::2], [.00058, .00049, .00042, .00032, .00022, .00009], 5)


def _bank(g, group):
    rng = Random(541)
    stone = mottled("Weathered shale", (.05, .048, .038), (.22, .19, .16), 19)
    grit = mottled("Grit and seed husks", (.023, .017, .011), (.17, .11, .047), 139)
    ochre = mottled("Cold russet", (.052, .017, .008), (.31, .117, .04), 54)
    moss = mottled("Moss cushions", (.018, .023, .009), (.121, .139, .04), 130)
    rocks, snow, chips, leaves, veins, cushions = [Batch() for _ in range(6)]
    for cx, cy, r in ((3.48, 2.71, .21), (3.17, 2.8, .13), (4.72, .11, .27),
                      (-3.81, -.07, .16), (-3.55, .08, .08), (.81, 3.19, .19)):
        base = Vector((cx, cy, g.height(cx, cy)))
        rocks.oval(base-UP*(.21*r), (r, .79*r, .72*r), Vector((.24, -.35, 1)),
                   sides=19, rings=9, rough=.23)
        axis = Vector((1, -.24, .12))
        centre = base + UP*(.43*r)
        deposit(snow, centre-axis*(r*.54), centre+axis*(r*.49), .46*r, .022, rng)
        for _ in range(26):
            theta = rng.uniform(-.72, .83)
            p = base + Vector((sin(theta)*.88, -.63*cos(theta), .08))*r
            cushions.oval(p, (.17*r, .21*r, .16*r), sides=9, rings=3, rough=.27)
    for i in range(44):
        cx = rng.uniform(-6., 7.)
        cy = 2.34+.56*sin(.81*cx)+rng.uniform(-.3, .3)
        if i % 3 == 0:
            cy = rng.uniform(-3., 6.)
            cx = 4.8+.58*sin(.96*cy)
        for _ in range(rng.randint(10, 27)):
            x, y = rng.gauss(cx, .18), rng.gauss(cy, .14)
            p = Vector((x, y, g.height(x, y)))
            if rng.random() < .24:
                _leaf(leaves, veins, p-UP*.002, rng.uniform(.032, .093),
                      rng.random()*tau, rng.uniform(.07, .43))
            else:
                r = rng.uniform(.002, .014)
                chips.oval(p, (r, .66*r, .48*r), sides=7, rings=3, rough=.26)
    for batch, name, mat in ((rocks, "Half-buried stones", stone), (snow, "Wind pockets", g.snow),
                             (chips, "Gravel in the thaw", grit), (leaves, "Curled leaves", ochre),
                             (veins, "Veins", g.scar), (cushions, "Shale moss", moss)):
        batch.emit(group, "Bank  •  "+name, mat)


def build(g):
    group = g.group("02  •  Thaw line")
    fresh = _scan(g.lib, "Snow014", FRESH_REPEAT_M, .016)
    thaw = _scan(g.lib, "Snow015", THAW_REPEAT_M, .024)
    g.height = lambda x, y: _grade(x, y, fresh, thaw)
    g.snow = _crust(fresh)
    ice = Surface("Grains", (.83, .84, .85), .38)
    ice.inputs["IOR"].default_value = 1.31
    g.ice = ice.mat
    g.terrain = _surface(g, group, fresh, thaw)
    _bank(g, group)
