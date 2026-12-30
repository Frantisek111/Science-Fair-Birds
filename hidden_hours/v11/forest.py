"""Foreground silver fir, winter borders and irregular banks of bare trees."""
from math import cos, pi, sin, tau
from random import Random

from mathutils import Matrix, Vector

from .branch import Batch, UP, smooth_path
from .environment import Surface, mottled


def _foot(g, x, y):
    return Vector((x, y, g.height(x, y)))


def _radial(angle):
    return Vector((cos(angle), sin(angle), 0.))


def _rime(snow, path, radii, rng, *, breadth=None, grains=None):
    """A broken cap follows the bends of an exposed branch, down to its bark."""
    if abs((path[-1]-path[0]).normalized().z) > .84:
        return
    phase = rng.random()*tau
    first = len(snow.verts)
    sides = 12 if grains is not None else 9
    for i, (p, r) in enumerate(zip(path, radii, strict=True)):
        t = i/(len(path)-1)
        axis = (path[min(len(path)-1, i+1)]-path[max(0, i-1)]).normalized()
        lateral = UP.cross(axis).normalized()
        above = axis.cross(lateral)
        width = breadth if breadth is not None else min(.071, 1.07*r)
        depth = min(.029, width*.82)
        envelope = (.12+.88*sin(pi*t)**.4)*rng.uniform(.84, 1.09)
        lift = max(.83*r, min(width*.18, depth*.38))
        pivot = p + above*lift + lateral*width*.16*cos(6*t+phase)*envelope
        row = len(snow.verts)
        for j in range(sides):
            a = tau*j/sides
            k = envelope*(1.+.117*sin(3*a+phase+5*t)+rng.uniform(-.067, .067))
            z = sin(a)
            point = pivot + (lateral*(width*cos(a)) + above*(depth*z*(1 if z > 0 else .6)))*k
            snow.verts.append(point)
            if grains is not None and 0 < i < len(path)-1 and z > .04:
                size = min(.0011, width*.17)*rng.uniform(.22, 1.)
                grains.oval(point, (size, size*.67, size*.79), above, 6, 2, rough=.22)
        if i:
            for j in range(sides):
                a, b = row+j, row+(j+1) % sides
                snow.faces.append((a-sides, b-sides, b, a))
    snow.faces.extend((tuple(reversed(range(first, first+sides))), tuple(range(row, row+sides))))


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
    """A silver fir enters high on the left of the 35 mm opening."""
    rng = Random(48539)
    trunk, wood, needles, powder, grains = Batch(uv=True), Batch(), Batch(), Batch(), Batch()
    base = _foot(g, -2.80, -.13)-UP*.08
    fork = Vector((-2.765, -.15, .41))
    trunk.tube([base, base+UP*.19, fork, fork+UP*.81, fork+UP*2.7],
               [.12, .086, .071, .052, .023], 20, grain=.68, offset=(.06, .42))
    for i, end in enumerate(((-2.012, -.269, .222), (-2.32, .27, .45),
                             (-2.116, -.227, -.064), (-3.26, -.28, .12),
                             (-2.97, .44, .605), (-2.43, -.562, .842))):
        root = fork + UP*(0., .21, -.37, -.16, .33, .57)[i]
        tip = Vector(end)
        path, widths = smooth_path([root, root.lerp(tip, .36)-UP*.062,
                                    root.lerp(tip, .78)-UP*.044, tip],
                                   [.023, .013, .0057, .0015], 5)
        wood.tube(path, widths, 13, grain=.53)
        _rime(powder, path[3:11], widths[3:11], rng, grains=grains)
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
                if rng.random() < .33:
                    _rime(powder, shoot[1:6], radii[1:6], rng,
                          breadth=rng.uniform(.009, .017), grains=grains)
    bark = mottled("Silver fir  •  Young grey bark", (.049, .045, .037),
                   (.162, .154, .126), 8., .81, .0011)
    trunk.emit(group, "Silver fir  •  Near trunk", bark)
    wood.emit(group, "Silver fir  •  Springwood", g.shoot)
    needles.emit(group, "Silver fir  •  Two-ranked sprays", g.needles)
    powder.emit(group, "Silver fir  •  Retained snow", g.snow)
    grains.emit(group, "Silver fir  •  Loose grains", g.ice)


def _umbel(stalks, husks, frost, p, span, rng):
    """Dried umbels with bent secondary spokes and dark cup-shaped husks."""
    exposed = rng.random()
    bend = _radial(rng.random()*tau)*rng.uniform(.09, .47)
    for i in range(rng.randint(8, 15)):
        radial = _radial(i*2.39996+rng.uniform(-.24, .24))
        offset = radial*span*rng.uniform(.19, 1.)
        tip = p+offset+UP*span*(.93-.54*offset.length/span+bend.dot(radial))
        kink = p.lerp(tip, .55) - UP*.006 + bend*span*.19
        stalks.tube(*smooth_path([p, kink, tip], [.00083, .00053, .00031], 2), 6)
        for j in range(rng.randint(2, 5)):
            cup = tip+(_radial(j*1.571+i)*.003 + UP*rng.uniform(.0015, .005))
            stalks.tube([tip, cup], [.00031, .00018], 5)
            husks.oval(cup, (.0016, .0014, .0024), (cup-tip).normalized(), 7, 3, tip=.18)
        if rng.random() < .28+.7*exposed:
            r = rng.uniform(.0038, .0096)
            frost.oval(tip+UP*.0051, (r, .85*r, .58*r), sides=10, rings=4, rough=.31)
            frost.oval(cup+UP*.0024, (.002, .0026, .0023), sides=7, rings=2, rough=.27)


def _bent_grass(straw, base, size, rng):
    """Dry grass crushed to one side with a few upright panicles."""
    wind = _radial(rng.random()*tau)
    for _ in range(rng.randint(13, 36)):
        spread = _radial(rng.random()*tau)
        p = base+spread*rng.uniform(.003, .071)
        blade = (spread*rng.uniform(.24, .91) + wind*.51)*size
        height = rng.uniform(.4, 1.19)*size
        rim = UP.cross(blade).normalized()*rng.uniform(.00077, .0026)
        arch = rng.uniform(.24, 1.32)
        for j in range(7):
            t = j/6.
            point = p + blade*t**1.87 + UP*(height*t*(1.-arch*t*t))
            edge = rim*(1.-.94*t*t)
            a = len(straw.verts)
            straw.verts.extend((point-edge, point+UP*.00048, point+edge))
            if j:
                straw.faces.extend(((a-3, a, a+1, a-2), (a-2, a+1, a+2, a-1)))
        if arch < .46 and rng.random() < .72:
            straw.oval(point, (.0019, .0024, .012), (blade+UP*.03).normalized(),
                       6, 3, tip=.41, rough=.24)


def _border(g, group):
    rng = Random(8302)
    stalks, husks, frost = Batch(), Batch(), Batch()
    # Keep the umbel heads away from the product lens path and the two
    # negative-Y cameras looking across the flight and gripping volume.
    for x, y, reach, count in ((-1.91, -.925, 1.71, 3), (-2.17, -.22, 1.55, 3),
                               (3.28, -2.36, 1.42, 6), (2.07, 3.18, 1.23, 7),
                               (-3.36, 1.27, 1.18, 5), (4.54, -.18, 1.51, 8),
                               (3.3, 3.82, 1.07, 5), (6.2, 2.59, 1.24, 7)):
        for _ in range(count):
            base = _foot(g, x+rng.uniform(-.092, .092), y+rng.uniform(-.07, .07))-UP*.027
            lean = Vector((rng.uniform(-.18, .16), rng.uniform(-.16, .21), 0))
            tip = base + lean + UP*reach*rng.uniform(.72, 1.08)
            elbow = _radial(rng.random()*tau)*rng.uniform(.026, .126)
            path, widths = smooth_path([base, base.lerp(tip, .33)+lean*.23,
                                        base.lerp(tip, .72)+elbow, tip],
                                       [.0051, .0039, .0025, .0013], 3)
            stalks.tube(path, widths, 9)
            _umbel(stalks, husks, frost, tip, rng.uniform(.032, .065), rng)
            j = rng.randrange(3, 7)
            bud = path[j] + elbow*1.53 + UP*rng.uniform(.12, .29)
            stalks.tube(*smooth_path([path[j], path[j].lerp(bud, .43)-UP*.041, bud],
                                     [.0028, .0018, .0011], 3), 7)
            husks.oval(bud, (.008, .008, .019), sides=10, rings=5, rough=.18)
    # The low margin follows an irregular arc around the open ground.
    for i in range(89):
        a = rng.uniform(-.91, 1.77)
        offset = (4.92+.83*sin(3.2*a)+.46*cos(9.74*a)+rng.gauss(0., .29))
        p = _radial(a)*offset
        _bent_grass(stalks, _foot(g, p.x, p.y)-UP*.033, rng.uniform(.094, .42), rng)
    stalks.emit(group, "Border  •  Brittle stems", g.straw)
    husks.emit(group, "Border  •  Empty seed cups", g.bud)
    frost.emit(group, "Border  •  Caught crystals", g.snow)


def _laterals(tips, snow, base, vector, radius, rng, near):
    """Turn a shoot back toward the light, then fork at staggered nodes."""
    length = vector.length
    cross = UP.cross(vector).normalized()
    kink = cross*rng.uniform(-.13, .14)*length
    bow = UP*rng.uniform(-.19, .053)*length
    controls = [base, base+vector*.29+kink+bow, base+vector*.70-kink*.52+bow,
                base+vector]
    points, widths = smooth_path(controls, [radius, radius*.77, radius*.41, radius*.08],
                                 3 if near else 2)
    tips.tube(points, widths, 7 if near else 5)
    if near and radius > .007 and rng.random() < .38:
        _rime(snow, points[1:6], widths[1:6], rng)
    sign = rng.choice((-1, 1))
    for j in sorted(rng.sample(range(2, len(points)-1), rng.randint(2, 4))):
        joint = points[j]
        sign *= -1
        lead = (points[j+1]-points[j-1]).normalized()
        delta = (lead*.75 + cross*sign*rng.uniform(.31, .87)
                 + _radial(rng.random()*tau)*.36 + UP*rng.uniform(.06, .69))
        delta *= length*rng.uniform(.14, .43)
        arc = _radial(rng.random()*tau)*(.092*delta.length)
        r = min(widths[j]*.64, .0046)
        sprig = [joint, joint+delta*.32+arc, joint+delta*.71-arc*.49, joint+delta]
        tips.tube(sprig, [r, r*.73, r*.46, r*.13], 6 if near else 5)
        if near and rng.random() < .71:
            spur = delta*.34 + (lead+UP)*delta.length*.21
            tips.tube([sprig[2], sprig[2]+spur*.51+arc, sprig[2]+spur],
                      [r*.37, r*.21, r*.074], 5)


def _fork(wood, tips, snow, start, heading, reach, width, rng, near):
    """Heavy bent scaffold, then unequal limbs on the actual centre line."""
    out = _radial(heading)
    aside = UP.cross(out)
    rise = rng.uniform(.12, 1.16)
    bend = rng.uniform(-.35, .29)
    elbow = start + (out*.29 + aside*bend*.31 + UP*rng.uniform(-.081, .27))*reach
    mid = start + (out*.54 + aside*bend + UP*(rise*.42-.059))*reach
    crook = start + (out*.84 + aside*bend*.66 + UP*rise*.64)*reach
    end = start + (out + UP*rise + aside*rng.uniform(-.23, .23))*reach
    points, radii = smooth_path([start, elbow, mid, crook, end],
                                [width*k for k in (1., .78, .54, .26, .032)], 4 if near else 3)
    wood.tube(points, radii, 14 if near else 8, grain=.77, offset=(rng.random(), rng.random()))
    if near and width > .014:
        j = rng.randrange(1, 5)
        n = j + rng.randint(4, 9)
        _rime(snow, points[j:n], radii[j:n], rng)
    for j in sorted(rng.sample(range(3, len(points)), rng.randint(5, 8))):
        base = points[j]
        side = -1 if j % 2 else 1
        axis = _radial(heading + side*rng.uniform(.37, 1.53))
        extent = reach*rng.uniform(.23, .67)*(1.13-.55*j/len(points))
        delta = (axis + UP*rng.uniform(.24, 1.39))*extent
        _laterals(tips, snow, base, delta, min(.021, radii[j]*.68), rng, near)


def _drift(g, snow, base, radius, rng):
    """Settle a bank into the actual grade, heaped against one side of the tree."""
    phase = rng.random()*tau
    wide = rng.uniform(.26, .71)
    height = rng.uniform(.047, .165)
    sides = 26
    for t in (0., .18, .41, .61, .83, 1.):
        row = len(snow.verts)
        for i in range(sides):
            a = tau*i/sides
            lee = .69+.38*cos(a-phase)+.16*sin(4*a+phase)
            distance = radius*.68 + wide*t*(.49+.78*lee)
            p = base+_radial(a)*distance
            mound = height*lee*(1-t*t)**2 + .012*cos(5*a+2*t+phase)
            p.z = g.height(p.x, p.y) + mound - .069*t**5
            snow.verts.append(p)
        if t:
            for i in range(sides):
                a, b = row+i, row+(i+1) % sides
                snow.faces.append((a-sides, a, b, b-sides))


def _tree(wood, tips, snow, base, height, radius, rng, near, high_crown=False):
    # One fluted flare enters the grade. Roots disappear under the drift.
    tilt = _radial(rng.random()*tau)*rng.uniform(.018, .119)*height
    if high_crown:
        tilt.y *= .34
    tip = base + UP*height + tilt
    nodes = [base-UP*max(.34, radius*2.7), base, base+UP*.27+tilt*.039]
    for f in (.21, .34, .48, .63, .78, .91):
        drift = _radial(rng.random()*tau)*height*rng.uniform(.009, .036)
        if high_crown:
            drift.y *= .41
        nodes.append(base.lerp(tip, f+rng.uniform(-.041, .041)) + drift)
    nodes.append(tip)
    radii = [radius*s for s in (1.79, 1.28, 1.06, .87, .78, .61, .45, .29, .137, .028)]
    wood.tube(*smooth_path(nodes, radii, 4 if near else 2), 22 if near else 10, grain=1.33,
              offset=(rng.random(), rng.random()))
    phase = rng.random()*tau
    spread = rng.uniform(.83, 1.19)
    first = 5 if high_crown else rng.choice((3, 3, 4))
    for index in range(first, 10):
        phase += rng.uniform(1.39, 3.79)
        reach = height*rng.uniform(.16, .37)*(1.19-.069*index)*spread
        _fork(wood, tips, snow, nodes[index], phase, reach, radii[index]*.59, rng, near)
        if rng.random() < .32:
            _fork(wood, tips, snow, nodes[index], phase-1.42, reach*.71,
                  radii[index]*.38, rng, near)


def _thickets(g, group):
    wood, stems, buds, snow = Batch(uv=True), Batch(), Batch(), Batch()
    # Each pocket follows its own sinuous run with a common windward lean.
    patches = ((-.37, 5.1, 1.62, .3, 17), (1.72, 4.26, 2.01, 2.1, 22),
               (-4.2, 1.34, 1.85, .8, 12), (4.11, -.57, 1.16, 1.87, 11),
               (5.68, 4.19, 1.42, -.14, 14), (3.37, 4.62, 1.78, 1.7, 21),
               (4.68, -3.84, 1.65, -.37, 15), (6.68, .87, 1.28, 1.32, 13),
               (7.94, -4.73, 2.18, -.82, 26))
    for k, (cx, cy, height, heading, count) in enumerate(patches):
        rng = Random(735+k)
        run = _radial(heading)
        wind = _radial(heading+rng.uniform(-1.61, 1.33))
        for i in range(count):
            u = rng.uniform(-1., 1.)
            offset = run*u + UP.cross(run)*(.23*sin(4*u)+rng.gauss(0., .13))
            root = _foot(g, cx+offset.x, cy+offset.y) - UP*.084
            reach = height*rng.uniform(.42, 1.13)*(1.-.26*u*u)
            lean = wind*rng.uniform(.08, .45) + run*rng.uniform(-.31, .49)
            arch = _radial(rng.random()*tau)*rng.uniform(.04, .26)
            tip = root + (lean + UP)*reach
            elbow = root.lerp(tip, .34)+arch*reach
            wrist = root.lerp(tip, .71)+arch*reach*.52+run*rng.uniform(-.21, .19)
            r = rng.uniform(.006, .021) if i % 4 else rng.uniform(.023, .039)
            path, widths = smooth_path([root, elbow, wrist, tip], [r, r*.62, r*.29, .001], 4)
            parent = wood if r > .021 else stems
            parent.tube(path, widths, 9, grain=.59, offset=(rng.random(), rng.random()))
            if parent is wood:
                _rime(snow, path[3:9], widths[3:9], rng)
            for j in rng.sample(range(3, 12), rng.randint(2, 5)):
                direction = _radial(rng.random()*tau) + wind*.38 + UP*rng.uniform(.09, 1.28)
                length = reach*rng.uniform(.13, .39)
                _laterals(stems, snow, path[j], direction*length, widths[j]*.56, rng, True)
            if i % 3:
                for j in (9, 10, 12):
                    axis = (path[j]-path[j-1]).normalized()
                    p = path[j] + run*widths[j]*(-1 if j % 2 else 1)
                    buds.oval(p, (.0018, .0016, .0045), axis, 7, 3, tip=.39)
    wood.emit(group, "Hedge  •  Old bent stems", g.bark)
    stems.emit(group, "Hedge  •  Tangled winter growth", g.shoot)
    buds.emit(group, "Hedge  •  Overwintering buds", g.bud)
    if snow.faces:
        snow.emit(group, "Hedge  •  Caught snow", g.snow)


def _grove(g, group):
    # On opposite sides of the feeder, leave two distinct views through
    # the older wood. The tall central tree lifts its forks above both.
    trees = [(-4.3, 2.67, 5.6, .131), (-3.82, -1.92, 4.12, .102),
             (.73, 4.41, 5.71, .154), (2.27, 5.81, 4.96, .109),
             (3.02, -3.52, 4.81, .087), (4.64, .188, 7.26, .144),
             (4.14, 5.32, 4.91, .113), (6.76, 7.64, 7.52, .181),
             (7.48, -5.84, 6.18, .147)]
    wood, tips, snow = Batch(uv=True), Batch(), Batch()
    for j, angle, reach, width in ((1, 2.71, .59, .024), (2, 1.53, .85, .018),
                                   (3, 3.37, .82, .014), (4, 2.15, .41, .008)):
        _fork(wood, tips, snow, g.willow[j], angle, reach, width, Random(772+j), True)
    for i, (x, y, height, radius) in enumerate(trees):
        base = _foot(g, x, y)
        _tree(wood, tips, snow, base, height, radius, Random(521+i), True, high_crown=i == 5)
        _drift(g, snow, base, radius, Random(813+i))
    wood.emit(group, "Grove  •  Fluted trunks and bent scaffold branches", g.bark)
    tips.emit(group, "Grove  •  Terminal growth", g.shoot)
    snow.emit(group, "Grove  •  Snow at forks and roots", g.snow)
    _thickets(g, group)


def _spray(wood, blades, base, vector, rng):
    """A drooping branchlet. At woodland distance a fold groups fine needles."""
    lateral = UP.cross(vector).normalized()
    bend = UP*vector.length*rng.uniform(-.37, -.11)
    line = [base+vector*t+bend*(4*t*(1.-t)) for t in (0., .25, .5, .75, 1.)]
    wood.tube(line, [.006, .0042, .0031, .0019, .00073], 5)
    for i in range(9):
        t = (i+.2)/9.
        index = int(t*4)
        joint = line[index].lerp(line[index+1], t*4-index)
        for side in (-1, 1):
            lean = lateral*side + UP*rng.uniform(-.34, .52)
            reach = (1.-.56*t)*min(rng.uniform(.087, .162), .044+.32*vector.length)
            axis = (vector.normalized()+lean)*reach
            edge = UP.cross(axis).normalized()*min(rng.uniform(.009, .021), .24*reach)
            knee = joint + axis*.51 - UP*min(.016, .21*reach)
            j = len(blades.verts)
            blades.verts.extend((joint, knee-edge, knee+UP*(edge.length*.67), knee+edge,
                                 joint+axis-edge*.17, joint+axis+edge*.23+UP*(edge.length*.52)))
            blades.faces.extend(((j, j+1, j+2), (j, j+2, j+3),
                                 (j+1, j+4, j+2), (j+2, j+4, j+5, j+3)))


def _fir(wood, green, snow, rng):
    """Irregular tiers of downward bows and raised tips. All growth has depth."""
    height = rng.uniform(6.7, 10.1)
    offset = _radial(rng.random()*tau)*rng.uniform(.055, .38)
    base = -UP*.38
    leader = UP*height+offset
    wood.tube([base, UP*.34, leader*.46, leader*.81, leader],
              [.188, .124, .096, .039, .0045], 13, grain=.68)
    phase = rng.random()*tau
    spread = rng.uniform(.164, .216)
    for i in range(52):
        t = .068+(i+rng.random())*.932/52.
        phase += rng.uniform(1.75, 2.92)
        out = _radial(phase)
        side = UP.cross(out)
        root = leader*t
        extent = (.088+spread*height*(1-t)**.81)*rng.uniform(.69, 1.18)
        tip = root + (out+UP*(t*.39-.27))*extent
        bow = root.lerp(tip, .54)-UP*extent*rng.uniform(.093, .22)
        path, radii = smooth_path([root, bow, tip], [.036*(1-t)+.003, .017*(1-t)+.002,
                                                    .0016], 3)
        wood.tube(path, radii, 7, grain=.42)
        for j in range(1, 7):
            axis = (path[j]-path[j-1]).normalized()
            delta = side*(-1 if j % 2 else 1)+axis*rng.uniform(.3, 1.15)
            vector = delta*extent*(1.1-.11*j)*rng.uniform(.21, .5)
            _spray(wood, green, path[j], vector, rng)
        if i % 4 and extent > .44:
            _rime(snow, path[1:6], radii[1:6], rng, breadth=rng.uniform(.062, .119))


def _understorey(wood, twigs, snow, rng):
    """A low, intertwined group with roots staggered both along and across the bank."""
    for _ in range(9):
        foot = Vector((rng.uniform(-1.22, 1.15), rng.uniform(-.65, .71), -.49))
        tilt = _radial(rng.random()*tau)*rng.uniform(.22, .94)
        crown = foot + tilt + UP*rng.uniform(1.44, 3.86)
        bow = foot.lerp(crown, .36)+_radial(rng.random()*tau)*.27
        spine, widths = smooth_path([foot, bow, crown], [.048, .031, .002], 4)
        # A linked clump can span a sloping bank. Extend each individual
        # root below the downhill grade, even for the short foreground form.
        wood.tube([foot-UP*2.35, *spine], [.057, *widths], 7, grain=1.)
        for j in rng.sample(range(3, 9), 4):
            vector = _radial(rng.random()*tau)*rng.uniform(.24, .96) + UP*rng.uniform(.19, .94)
            _laterals(twigs, snow, spine[j], vector, widths[j]*.56, rng, False)


def _form(g, group, kind, variant):
    """Make one editable set of meshes at a local root, reused across the wood."""
    wood, tips, snow = Batch(uv=True), Batch(), Batch()
    rng = Random(f"Bank {kind} {variant}")
    if kind == "Fir":
        _fir(wood, tips, snow, rng)
    elif kind == "Scrub":
        _understorey(wood, tips, snow, rng)
    else:
        _tree(wood, tips, snow, Vector((0, 0, 0)), rng.uniform(7.7, 14.3),
              rng.uniform(.097, .223), rng, False)
    label = f"Bank  •  {kind} {variant+1}"
    parts = [wood.emit(group, label+" bark", g.bark),
             tips.emit(group, label+" crown", g.needles if kind == "Fir" else g.shoot)]
    if snow.faces:
        parts.append(snow.emit(group, label+" snow", g.snow))
    return parts


def _behind_roof(p):
    """Reserve a lighter, more distant crown line behind the lid."""
    if p.x <= 0:
        return False
    # Horizontal projections from the two fixed study positions through
    # the centre of the physical lid, widened to allow camera movement.
    garden = abs(p.y+.87-.306*(p.x+2.62)) < .129*(p.x+2.62)+.21
    product = abs(p.y-.54+.314*(p.x+1.59)) < .208*(p.x+1.59)+.22
    return garden or product


def _woodland(g, group):
    """Place linked stems in three broken stands along the rise and its return."""
    forms = {}
    for band, (lo, hi, count) in enumerate(((9.2, 15.6, 48), (16., 26., 84), (26., 41., 137))):
        rng = Random(6901+band)
        for i in range(count):
            angle = tau*(i+rng.uniform(-.45, .45))/count
            start = _radial(angle)*(rng.uniform(lo, hi)+.73*sin(5*angle))
            # Trees of similar age gather, with juvenile growth in the gaps.
            dense = .21 + .13*cos(4*angle+band) + .08*sin(11*angle)
            for j in range(1+int(rng.random() < .43)):
                p = start + _radial(rng.random()*tau)*rng.uniform(.83, 2.17)*j
                light = g.sun.x*p.y-g.sun.y*p.x
                gap = p.dot(g.sun) > 0 and -1.87 < light < 3.14
                behind = _behind_roof(p)
                # Keep the near banks low along the two sightlines. Across
                # the hollow, broad firs can break the low skyline there.
                if gap or (behind and band < 2) or (j and rng.random() < .82):
                    kind, number = "Scrub", 4
                elif behind:
                    kind, number = ("Fir", 3) if rng.random() < .43 else ("Scrub", 4)
                elif rng.random() < dense:
                    kind, number = "Fir", 3
                else:
                    kind, number = "Deciduous", 6
                key = (kind, rng.randrange(number))
                new = key not in forms
                if new:
                    forms[key] = _form(g, group, *key)
                root = _foot(g, p.x, p.y) - UP*(.082+.061*band)
                yaw = Matrix.Rotation(rng.random()*tau, 4, 'Z')
                w = rng.uniform(.82, 1.19)
                depth, height = w*rng.uniform(.84, 1.13), rng.uniform(.74, 1.19)
                if behind and band == 0:
                    height *= .48
                scale = Matrix.Diagonal((w, depth, height, 1.))
                matrix = Matrix.Translation(root) @ yaw @ scale
                for part in forms[key]:
                    tree = part if new else part.copy()
                    if not new:
                        group.objects.link(tree)
                    tree.matrix_world = matrix
    group["Root forms"] = len(forms)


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
                   (-1.58, -1.18), (5.53, 3.78), (-.34, 3.96), (3.69, -1.33),
                   (4.38, -3.72), (4.06, -2.96), (6.49, .43), (2.31, 4.13)):
        for _ in range(rng.randint(4, 9)):
            x, y = rng.gauss(cx, .22), rng.gauss(cy, .15)
            origin = _foot(g, x, y)-UP*rng.uniform(.028, .079)
            _place(group, rng.choice(grass), origin, rng.random()*tau,
                   rng.uniform(.79, 1.14), rng.uniform(-.27, .27))
    for i, x, y, angle, scale in ((0, 3.91, 3.95, .18, 1.02),
                                 (1, 4.12, 3.23, -1.15, .95),
                                 (2, -3.72, 1.07, .78, 1.01),
                                 (0, -4.43, -1.17, 2.03, .92),
                                 (2, .17, 4.22, -1.3, .92),
                                 (1, 4.37, -3.26, 1.94, .87),
                                 (2, 4.96, -3.67, -.32, 1.12),
                                 (0, 6.43, .36, 1.09, 1.08),
                                 (1, 6.92, .08, -.68, .84)):
        _place(group, firs[i], _foot(g, x, y)-UP*rng.uniform(.032, .063), angle, scale)


def build(g):
    g.straw = mottled("Dry straw", (.099, .049, .019), (.367, .228, .089), 64)
    g.needles = _needle_material()
    _native_plants(g, g.group("03  •  Scanned wood, tufts and firs"))
    edge = g.group("04  •  Needles and umbels")
    _near_fir(g, edge)
    _border(g, edge)
    _grove(g, g.group("05  •  Winter wood"))
    _woodland(g, g.group("05b  •  Wooded banks"))
