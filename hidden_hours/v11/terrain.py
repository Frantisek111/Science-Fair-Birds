"""A continuous snow surface with photogrammetric relief and exposed borders."""
from array import array
from bisect import bisect_right
from math import cos, exp, floor, pi, sin, sqrt, tau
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


def _windrows(g):
    """Ribbon centres, headings and half lengths of wind-trapped winter debris."""
    # At feeder height the lower edges of the 35 and 64 mm studies
    # mostly see beyond the near lawn. Carry the margin onto both banks.
    rng = Random(8783)
    for x, y, angle, reach in (
            (3.91, 2.71, .4, 1.18), (5.96, 3.62, -.54, 2.09),
            (7.36, 5.85, .62, 1.42), (8.03, 3.15, -.71, 1.47),
            (10.89, 5.53, -.13, 2.38), (13.71, 4.61, 1.49, 1.87),
            (7.32, .91, -.32, 1.84), (10.85, .21, .53, 1.52),
            (8.39, -1.32, -.25, 1.44), (12.21, -1.78, .29, 1.97),
            (6.85, -3.69, .76, 1.93), (9.13, -4.11, -.41, 2.24),
            (11.57, -5.97, -.28, 1.54), (13.54, -3.23, .95, 1.31),
            (-4.94, -2.72, .64, 1.97), (-6.77, -1.37, .98, 1.41),
            (-5.85, 2.67, .72, 1.54), (-8.31, 5.14, -.63, 2.37),
            (-1.38, 6.56, .47, 1.71), (2.12, 4.68, -.84, 1.13)):
        run = Vector((cos(angle), sin(angle), 0.))
        phase = rng.random()*tau
        bed = []
        for _ in range(rng.randint(6, 11)):
            u = rng.uniform(-1., 1.)
            bow = .24*sin(4*u+phase)+rng.gauss(0., .17)
            p = Vector((x, y, 0.))+run*(reach*u)+UP.cross(run)*bow
            p.z = g.plant_height(p.x, p.y)
            bed.append(p)
        yield run, bed


def _falloff(x, y):
    return exp(-(x*x+y*y))


def _edge(x, y):
    # Broken patches of thinner cover under grass and along the windward
    # bank. The open snow between them should stay almost continuous.
    track = (y-2.34-.56*sin(.81*x)-.12*cos(3.1*x))/.31
    slope = (x-4.8-.58*sin(.96*y))/.48
    shelter = (_falloff((x+1.98)/.55, (y-.83)/.61) +
               _falloff((x-SUPPORT[0])/.27, (y-SUPPORT[1])/.26))
    wind = .46 + .12*cos(1.9*x+.81*y) + .11*sin(4.17*y-2.23*x)
    patch = max(exp(-track*track), .92*exp(-slope*slope))
    radial = x*x+y*y
    if 24. < radial < 330.:
        # Exposed straw breaks through in dashes between cleaner drifts.
        fold = sin(1.59*y+.86*x+.45*cos(2.4*x))
        ragged = .31*cos(3.13*x-.72*y)+.18*sin(2.1*y+4.23*x)
        fade = min(1., (radial-24.)/32., (330.-radial)/117.)
        patch = max(patch, .82*fade*max(0., fold+ragged-.11))
    return min(.7, wind*patch + .63*shelter)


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
    # The long ridge falls away again before the end of the ground mesh.
    # Offset the lower banks so there is no shared horizon through the trees.
    run = sqrt(distance) + 1.61*sin(.37*x+.19*y) + .82*cos(.55*y-.11*x)
    ridge = 2.56 + .96*sin(.14*x-.17*y) + .61*cos(.36*y+.18*x)
    bank = ridge*exp(-((run-29.)/12.3)**2)
    bank += (.59+.24*sin(.96*y+.32*x))*exp(-((run-13.2)/3.62)**2)
    bank += (.38+.13*cos(1.3*x))*exp(-((y-4.2-.48*sin(.76*x))/1.62)**2)
    bank += .42*exp(-((x-8.5-.89*sin(.54*y))/2.68)**2)
    bank += .15*exp(-((x-5.77-.54*cos(1.05*y))/.82)**2)*(.73+.27*cos(2.94*y))
    rolls = .032*sin(1.6*x+.6*y) + .068*sin(.85*y-.55*x) + .023*cos(2.14*y)
    crust = .006*cos(6*x-4.4*y) + .003*sin(9.3*x+12.1*y) - .024*edge
    # Confine the new fluting to the banks. Preserve the existing grade
    # at the launch willow, product support and settling rail fragments.
    if distance > 24.:
        fold = .025*sin(2.74*y+1.61*x+.91*cos(2.03*x))*exp(-((run-9.)/5.38)**2)
        crust += min(1., (distance-24.)/32.)*(fold-.014*edge)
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
    rim.inputs["From Min"].default_value = -.17
    rim.inputs["From Max"].default_value = .41
    rim.inputs["To Max"].default_value = .64
    s.put(rim.inputs["Value"], delta.outputs[0])
    mask = rim.outputs["Result"]
    maps = []
    for i, scan in enumerate((fresh, thaw)):
        uv = _mapped(s, coords.outputs["UV"], scan, -1450, 390-i*480)
        maps.append([s.texture(image, uv, -1070+i*320, 605-j*335)
                     for j, image in enumerate((scan.colour, scan.rough, scan.normal))])
    straw = s.node("HueSaturation", -685, 960, "Spent winter grass")
    straw.inputs["Saturation"].default_value = .33
    s.put(straw.inputs["Color"], maps[1][0])
    maps[1][0] = straw.outputs["Color"]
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
    # At woodland distances the surface has 83 cm cells. Interpolate
    # between their actual corners instead of growing a tree on a ripple
    # which was never sampled by the mesh. Keep only the Z values.
    z = array("f", (p[2] for p in grid.verts))

    def plant_height(x, y):
        i = min(n-2, max(0, bisect_right(coords, x)-1))
        j = min(n-2, max(0, bisect_right(coords, y)-1))
        s = (x-coords[i])/(coords[i+1]-coords[i])
        t = (y-coords[j])/(coords[j+1]-coords[j])
        a = n*j+i
        return (1-t)*((1-s)*z[a]+s*z[a+1]) + t*((1-s)*z[a+n]+s*z[a+n+1])

    g.plant_height = plant_height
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
    moss = mottled("Moss cushions", (.02, .025, .018), (.09, .105, .043), 130)
    rocks, snow, chips, leaves, veins, cushions = [Batch() for _ in range(6)]
    for cx, cy, r in ((3.48, 2.71, .21), (3.17, 2.8, .13), (4.72, .11, .27),
                      (-3.81, -.07, .16), (-3.55, .08, .08), (.81, 3.19, .19)):
        base = Vector((cx, cy, g.height(cx, cy)))
        yaw = rng.uniform(-.76, .64)
        axis = Vector((cos(yaw), sin(yaw), rng.uniform(-.26, .18))).normalized()
        normal = (UP-axis*axis.z).normalized()
        height = rng.uniform(.53, .78)*r
        rocks.oval(base-UP*(.21*r), (.78*r, r, height), normal, sides=19, rings=9, rough=.26)
        centre = base + normal*(height-.065*r) - UP*(.21*r)
        deposit(snow, centre-axis*(r*.53), centre+axis*(r*.41), .48*r, .018+.061*r, rng)
        # Split flakes of stone sink into the snow beside the large slab.
        for _ in range(rng.randint(3, 9)):
            angle = yaw+rng.uniform(-1.9, 1.2)
            span = r*rng.uniform(.78, 1.33)
            x, y = cx+span*cos(angle), cy+span*sin(angle)
            size = r*rng.uniform(.088, .31)
            p = Vector((x, y, g.height(x, y)-size*.18))
            rocks.oval(p, (size*.74, size, size*.49), normal, 9, 4, rough=.33)
        for _ in range(rng.randint(7, 18)):
            theta = rng.uniform(-.72, .83)
            p = base + (axis*(.81*sin(theta))-UP.cross(axis)*(.62*cos(theta)))*r
            cushions.oval(p, (.17*r, .21*r, .16*r), sides=9, rings=3, rough=.27)
    for i in range(20):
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
    for run, bed in g.windrows:
        # The same rows catch the standing blades in forest.py. Larger
        # fragments collect around some tussocks and leave others clean.
        for centre in bed:
            if rng.random() < .47:
                continue
            for _ in range(rng.randint(2, 6)):
                p = centre + run*rng.gauss(0., .17) + UP.cross(run)*rng.gauss(0., .093)
                p.z = g.plant_height(p.x, p.y)
                if rng.random() < .68:
                    _leaf(leaves, veins, p-UP*.009, rng.uniform(.051, .133),
                          rng.gauss(-.28, .96), rng.uniform(.07, .53))
                else:
                    r = rng.uniform(.006, .021)
                    chips.oval(p, (r, r*.52, r*.39), sides=7, rings=3, rough=.41)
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
    g.windrows = list(_windrows(g))
    _bank(g, group)
