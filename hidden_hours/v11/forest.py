"""Foreground silver fir, winter borders and irregular banks of bare trees."""
from math import cos, sin, tau
from random import Random

from mathutils import Matrix, Vector

from .branch import Batch, UP, deposit, smooth_path
from .environment import Surface, mottled


def _foot(g, x, y):
    return Vector((x, y, g.height(x, y)))


def _radial(angle):
    return Vector((cos(angle), sin(angle), 0.))


def _needle_material():
    s = Surface("Silver fir  •  Needles", (.021, .055, .029), .47)
    back = s.node("NewGeometry", -340, 320).outputs["Backfacing"]
    colour = s.mix(back, (.024, .061, .031, 1), (.097, .149, .111, 1), 0, 320)
    s.put(s.inputs["Base Color"], colour)
    s.inputs["Sheen Weight"].default_value = .14
    reverse = s.node("BsdfTranslucent", 550, -370)
    reverse.inputs["Color"].default_value = (.085, .146, .039, 1)
    mix = s.node("MixShader", 920, 180)
    mix.inputs[0].default_value = .12
    s.put(mix.inputs[1], s.bsdf.outputs[0])
    s.put(mix.inputs[2], reverse.outputs[0])
    s.output.location.x = 1150
    s.put(s.output.inputs["Surface"], mix.outputs[0])
    return s.mat


def _needles(blades, path, rng):
    """Two ranks on a flattened spray. Folded vanes keep an edge in profile."""
    for a, b in zip(path, path[1:]):
        axis = (b-a).normalized()
        lateral = UP.cross(axis).normalized()
        count = max(1, round((b-a).length/.00265))
        for i in range(count):
            for side in (-1, 1):
                p = a.lerp(b, (i+rng.uniform(.06, .94))/count)
                direction = (axis*rng.uniform(.26, .8) + lateral*side +
                             UP*rng.uniform(-.13, .52)).normalized()
                length = rng.uniform(.015, .030)
                rim = UP.cross(direction).normalized()*rng.uniform(.00075, .001)
                for t, w in ((0., .38), (.24, .93), (.71, 1.), (.96, .79), (1., .35)):
                    point = p + direction*(t*length) + UP*(t*t*length*.16)
                    j = len(blades.verts)
                    blades.verts.extend((point-rim*w, point+UP*(w*.00024), point+rim*w))
                    if t:
                        blades.faces.extend(((j-3, j, j+1, j-2), (j-2, j+1, j+2, j-1)))


def _near_fir(g, group):
    """One branch extends into the left of the 32 mm frame from a real trunk."""
    rng = Random(48539)
    trunk, wood, needles, powder = Batch(uv=True), Batch(), Batch(), Batch()
    base = _foot(g, -2.80, -.13)-UP*.08
    fork = Vector((-2.765, -.15, .41))
    trunk.tube([base, base+UP*.19, fork, fork+UP*.81, fork+UP*2.7],
               [.12, .086, .071, .052, .023], 20, grain=.68, offset=(.06, .42))
    for i, end in enumerate(((-2.039, -.489, .224), (-2.32, .27, .45),
                             (-2.35, -.474, -.19), (-3.26, -.28, .12),
                             (-2.97, .44, .605), (-2.43, -.562, .842))):
        root = fork + UP*(0., .21, -.37, -.16, .33, .57)[i]
        tip = Vector(end)
        path, widths = smooth_path([root, root.lerp(tip, .54)-UP*.055, tip],
                                   [.023, .009, .0015], 8)
        wood.tube(path, widths, 13, grain=.53)
        for k in range(3, len(path)):
            along = (path[k]-path[k-1]).normalized()
            across = UP.cross(along).normalized()
            for side in (-1, 1):
                span = rng.uniform(.085, .215)*(1-.56*k/len(path))
                lead = (along*.64 + across*side + UP*rng.uniform(-.21, .29)).normalized()
                p = path[k]
                shoot, radii = smooth_path([p, p+lead*span*.55, p+lead*span+UP*.024],
                                           [.0037, .00195, .00052], 3)
                wood.tube(shoot, radii, 7)
                _needles(needles, shoot, rng)
                if rng.random() < .28:
                    deposit(powder, shoot[1]+UP*.007, shoot[4]+UP*.009, .016, .009, rng)
    bark = mottled("Silver fir  •  Young grey bark", (.049, .045, .037),
                   (.162, .154, .126), 8., .81, .0011)
    trunk.emit(group, "Silver fir  •  Near trunk", bark)
    wood.emit(group, "Silver fir  •  Springwood", g.shoot)
    needles.emit(group, "Silver fir  •  Two-ranked sprays", _needle_material())
    powder.emit(group, "Silver fir  •  Retained snow", g.snow)


def _umbel(stalks, husks, frost, p, span, rng):
    """Dried umbels with bent secondary spokes and dark cup-shaped husks."""
    for i in range(rng.randint(9, 15)):
        radial = _radial(i*2.39996+rng.uniform(-.12, .12))
        offset = radial*span*rng.uniform(.17, 1.)
        tip = p+offset+UP*span*(.96-.42*offset.length/span)
        stalks.tube([p, p.lerp(tip, .63)-UP*.003, tip], [.00083, .00053, .00031], 6)
        for j in range(4):
            cup = tip+(_radial(j*1.571+i)*.003 + UP*rng.uniform(.002, .005))
            stalks.tube([tip, cup], [.00031, .00018], 5)
            husks.oval(cup, (.0016, .0014, .0024), (cup-tip).normalized(), 7, 3, tip=.18)
        if rng.random() < .53:
            frost.oval(tip+UP*.0058, (.005, .0053, .0037), sides=9, rings=4, rough=.24)


def _border(g, group):
    rng = Random(8302)
    stalks, husks, frost = Batch(), Batch(), Batch()
    # Keep the umbel heads away from the product lens path and the two
    # negative-Y cameras looking across the flight and gripping volume.
    for x, y, reach, count in ((-1.56, -1.26, 1.98, 4), (-2.16, -.26, 1.78, 3),
                               (2.26, -.62, 1.39, 7), (2.07, 3.18, 1.46, 9),
                               (-3.36, 1.27, 1.18, 5), (4.24, 1.21, 1.58, 8)):
        for _ in range(count):
            base = _foot(g, x+rng.uniform(-.092, .092), y+rng.uniform(-.07, .07))-UP*.027
            lean = Vector((rng.uniform(-.18, .16), rng.uniform(-.16, .21), 0))
            tip = base + lean + UP*reach*rng.uniform(.72, 1.08)
            path, widths = smooth_path([base, base.lerp(tip, .58)+lean*.23, tip],
                                       [.0062, .0038, .0017], 4)
            stalks.tube(path, widths, 9)
            _umbel(stalks, husks, frost, tip, rng.uniform(.032, .065), rng)
            j = rng.choice((4, 5, 6))
            bud = path[j] + _radial(rng.random()*tau)*.093 + UP*.23
            stalks.tube([path[j], path[j].lerp(bud, .43)-UP*.041, bud],
                        [.0028, .0018, .0011], 7)
            husks.oval(bud, (.008, .008, .019), sides=10, rings=5, rough=.18)
    stalks.emit(group, "Border  •  Brittle stems", g.straw)
    husks.emit(group, "Border  •  Empty seed cups", g.bud)
    frost.emit(group, "Border  •  Caught crystals", g.snow)


def _fork(wood, tips, snow, start, heading, reach, width, rng, near):
    """Split an arm above its elbow. Attach finer twigs to actual centre lines."""
    out = _radial(heading)
    aside = UP.cross(out)
    rise = rng.uniform(.26, .71)
    end = start + (out + UP*rise)*reach
    elbow = start + (out*.38 + aside*rng.uniform(-.135, .12) + UP*rise*.26)*reach
    mid = elbow.lerp(end, .64) + aside*rng.uniform(-.135, .11)*reach
    points, radii = smooth_path([start, elbow, mid, end], [width, width*.73, width*.41, .003], 3)
    wood.tube(points, radii, 11 if near else 8, grain=.68, offset=(rng.random(), rng.random()))
    if near and width > .021 and rng.random() < .55:
        j = rng.choice((1, 2, 4))
        deposit(snow, points[j]+UP*radii[j], points[j+1]+UP*radii[j+1],
                radii[j]*.88, min(.024, radii[j]*.65), rng)
    for j in rng.sample(range(3, 10), rng.randint(4, 6)):
        base = points[j]
        side = -1 if j % 2 else 1
        axis = _radial(heading + side*rng.uniform(.36, 1.49))
        extent = reach*rng.uniform(.22, .58)
        shoot = base + (axis + UP*rng.uniform(.38, 1.32))*extent
        branch = [base, base.lerp(shoot, .38)+out*.17*extent,
                  base.lerp(shoot, .63)-UP*.13*extent, shoot]
        r = min(.012, radii[j]*.72)
        tips.tube(branch, [r, r*.8, r*.42, .0011], 8 if near else 6)
        for k in rng.sample((1, 2, 3), rng.randint(1, 3)):
            origin = branch[k]
            angle = heading+rng.uniform(-1.32, 1.32)
            vector = (_radial(angle)*.75 + UP*rng.uniform(.3, 1.))*extent*rng.uniform(.24, .69)
            tips.tube([origin, origin + vector*.49 - axis*extent*.073, origin+vector],
                      [min(r*.62, .0038), .0017, .00052], 6)


def _tree(g, wood, tips, snow, plant, rng, near):
    x, y, height, radius = plant
    base = _foot(g, x, y)-UP*.116
    tilt = _radial(rng.random()*tau)*rng.uniform(.021, .162)*height
    tip = base + UP*height + tilt
    nodes = [base, base + UP*.23]
    for f in (.22, .36, .51, .65, .78, .93):
        nodes.append(base.lerp(tip, f) + _radial(rng.random()*tau)*height*rng.uniform(.01, .047))
    nodes.append(tip)
    radii = [radius*s for s in (1.45, 1., .86, .77, .63, .49, .32, .15, .043)]
    wood.tube(*smooth_path(nodes, radii, 4), 17 if near else 12, grain=1,
              offset=(rng.random(), rng.random()))
    phase = rng.random()*tau
    for i in range(rng.randint(6, 9)):
        # A low fork, asymmetric high crown and smaller near-vertical whips.
        index = min(8, 2+i)
        phase += rng.uniform(1.7, 3.2)
        reach = height*rng.uniform(.18, .38)*(1.12-.065*index)
        _fork(wood, tips, snow, nodes[index], phase, reach, radii[index]*.56, rng, near)
    if near:
        for i in range(5):
            root = base + _radial(i*2.39)*rng.uniform(.38, .82)
            root.z = g.height(root.x, root.y)-.11
            wood.tube([base+UP*.34, base.lerp(root, .41)+UP*.16, root],
                      [radius*.62, radius*.56, radius*.18], 12, grain=1, offset=(.42, .73))


def _grove(g, group):
    # Break the near line at the azimuths of the feeder, eye and flight arc.
    # Avoid a radial distribution of equally spaced, similarly sized trunks.
    trees = [(-4.3, 2.67, 5.6, .131), (-3.82, -1.92, 4.12, .102),
             (.73, 4.41, 5.71, .154), (2.27, 5.81, 4.96, .109),
             (3.4, -1.49, 4.5, .087), (4.39, .69, 6.62, .158),
             (4.95, 4.78, 4.21, .113), (6.76, 7.12, 7.52, .181)]
    far = Random(6901)
    for x, y in ((-8, -4), (-11, 4), (-7, 8), (-3, 12), (4, 13),
                 (9, 10), (12, 4), (13, -2), (7, -8), (-2, -11)):
        for _ in range(far.randint(2, 4)):
            trees.append((x+far.uniform(-1.65, 1.65), y+far.uniform(-1.47, 1.47),
                          far.uniform(6.7, 15.9), far.uniform(.11, .26)))
    for first in range(0, len(trees), 8):
        wood, tips, snow = Batch(uv=True), Batch(), Batch()
        if first == 0:
            for j, angle, reach, width in ((1, 2.71, .59, .024), (2, 1.53, .85, .018),
                                           (3, 3.37, .82, .014), (4, 2.15, .41, .008)):
                _fork(wood, tips, snow, g.willow[j], angle, reach, width, Random(772+j), True)
        for i, plant in enumerate(trees[first:first+8], first):
            _tree(g, wood, tips, snow, plant, Random(521+i), i < 8)
        wood.emit(group, "Grove  •  Flared trunks and scaffold branches", g.bark)
        tips.emit(group, "Grove  •  Terminal growth", g.shoot)
        if snow.faces:
            snow.emit(group, "Grove  •  Ridges over forks", g.snow)
    # Whippy winter shoots rooted in clusters along the far side of the lawn.
    stems = Batch()
    rng = Random(735)
    for cx, cy in ((-.37, 5.1), (1.72, 4.26), (-4.2, 1.34),
                   (4.26, -.28), (5.82, 4.18), (3.37, 4.62)):
        start = _foot(g, cx, cy) - UP*.064
        for _ in range(rng.randint(8, 19)):
            axis = _radial(rng.random()*tau)*rng.uniform(.28, .96)
            end = start + axis + UP*rng.uniform(1.23, 2.16)
            points, widths = smooth_path([start, start.lerp(end, .5)+axis*.31, end],
                                         [.015, .008, .0013], 5)
            stems.tube(points, widths, 8)
            for j in (5, 6, 8):
                length = _radial(rng.random()*tau)*.14 + UP*rng.uniform(.18, .56)
                stems.tube([points[j], points[j]+length*.45+axis*.09, points[j]+length],
                           [.0046, .003, .00063], 6)
    stems.emit(group, "Coppice  •  New rods", g.shoot)


def _place(group, source, anchor, yaw, scale=1., roll=0.):
    """Keep one mesh, material set and UV layout per native variant."""
    instance = source.copy()
    instance.parent = None
    instance.animation_data_clear()
    instance.hide_render = instance.hide_viewport = False
    basis = source.matrix_basis.copy()
    basis.translation = (0., 0., 0.)
    turn = Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(roll, 4, 'Y')
    group.objects.link(instance)
    instance.matrix_world = Matrix.Translation(anchor) @ turn @ Matrix.Scale(scale, 4) @ basis
    return instance


def _deadwood(g, group, variants):
    # The Y-oriented scans sit across the melt edge. Fit to the grade below
    # the actual wood, burying a small fraction of its uneven underside.
    for model, (x, y, yaw, roll) in zip(variants, ((3.66, 2.45, 1.28, .12),
                                                 (-3.82, .76, -.43, -.35),
                                                 (4.38, 1.97, -1.02, .38))):
        stick = _place(group, model, _foot(g, x, y), yaw, roll=roll)
        mat = stick.matrix_world.copy()
        offsets = []
        for i in range(0, len(stick.data.vertices), 4):
            point = mat @ stick.data.vertices[i].co
            offsets.append(g.height(point.x, point.y) - point.z)
        offsets.sort(reverse=True)
        stick.location.z += offsets[len(offsets)//12] - .003


def _native_plants(g, group):
    sticks = g.lib.plants("dry_branches_medium_01", "abc")
    grass = g.lib.plants("grass_medium_02", "abcde")
    firs = g.lib.plants("fir_sapling", "abc")
    _deadwood(g, group, sticks)
    # Reuse the static tufts. The distribution example in the same file
    # evaluates to over a million triangles before any garden planting.
    rng = Random(7379)
    for cx, cy in ((3.25, 2.93), (4.5, 1.15), (4.07, 2.22), (2., .32),
                   (1.21, 2.91), (-1.84, 1.03), (-3.74, -.33), (-3.48, .79),
                   (-1.58, -1.18), (5.53, 3.78), (-.34, 3.96), (3.69, -1.33)):
        for _ in range(rng.randint(4, 9)):
            x, y = rng.gauss(cx, .22), rng.gauss(cy, .15)
            origin = _foot(g, x, y)-UP*rng.uniform(.028, .079)
            _place(group, rng.choice(grass), origin, rng.random()*tau,
                   rng.uniform(.79, 1.14), rng.uniform(-.27, .27))
    for i, x, y, angle, scale in ((0, 3.91, 3.95, .18, 1.02),
                                 (1, 4.12, 3.23, -1.15, .95),
                                 (2, -3.72, 1.07, .78, 1.01),
                                 (0, -4.43, -1.17, 2.03, .92),
                                 (2, .17, 4.22, -1.3, .92)):
        _place(group, firs[i], _foot(g, x, y)-UP*.018, angle, scale)


def build(g):
    g.straw = mottled("Dry straw", (.099, .049, .019), (.367, .228, .089), 64)
    _native_plants(g, g.group("03  •  Scanned wood, tufts and firs"))
    edge = g.group("04  •  Needles and umbels")
    _near_fir(g, edge)
    _border(g, edge)
    _grove(g, g.group("05  •  Winter wood"))
