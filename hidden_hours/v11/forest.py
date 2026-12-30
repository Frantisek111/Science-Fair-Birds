"""Foreground silver fir, winter borders and irregular banks of bare trees."""
from math import cos, pi, sin, tau
from random import Random

from mathutils import Matrix, Vector

from .branch import Batch, UP, smooth_path
from .environment import Surface, mottled


def _foot(g, x, y):
    return Vector((x, y, g.plant_height(x, y)))


def _radial(angle):
    return Vector((cos(angle), sin(angle), 0.))


def _snow_band(snow, row, sides):
    for j in range(sides):
        a, b = row+j, row+(j+1) % sides
        snow.faces.append((a-sides, b-sides, b, a))


def _rime(snow, path, radii, rng, *, breadth=None, grains=None, midpoints=()):
    """A broken cap follows the bends of an exposed branch, down to its bark."""
    if len(path) < 3 or abs((path[-1]-path[0]).normalized().z) > .84:
        return
    # Never sweep a cap round a vertical tangent. Its lateral would flip
    # and turn the next strip inside out. Check before writing any rings.
    frames = []
    for i in range(len(path)):
        axis = (path[min(len(path)-1, i+1)]-path[max(0, i-1)]).normalized()
        lateral = UP.cross(axis)
        if lateral.length < .39:
            return
        lateral.normalize()
        if frames and frames[-1][0].dot(lateral) < .35:
            return
        frames.append((lateral, axis.cross(lateral)))
    phase = rng.random()*tau
    first = len(snow.verts)
    sides = 12 if grains is not None else 9
    for i, (p, r) in enumerate(zip(path, radii, strict=True)):
        t = i/(len(path)-1)
        lateral, above = frames[i]
        width = breadth if breadth is not None else 1.14*r
        if grains is not None:
            if breadth is None:
                width = .91*r
            width = min(width, 2.1*r+.001, .0085)
            depth = min(.0036, width*.53)
        else:
            width = min(width, 2.1*r+.009, .066)
            depth = min(.038, width*.69)
        envelope = (.06+.94*sin(pi*t)**.61)*rng.uniform(.74, 1.09)
        envelope *= .83+.17*cos(phase+12*t)
        # Sink both ends into the wood. The wider, loaded centre spills
        # down either shoulder instead of forming a round bead.
        lift = r*(.91 if grains is not None else .71+.32*envelope)
        pivot = p + above*lift + lateral*width*.16*cos(6*t+phase)*envelope
        row = len(snow.verts)
        for j in range(sides):
            a = tau*j/sides
            k = envelope*(1.+.117*sin(3*a+phase+5*t)+rng.uniform(-.067, .067))
            z = sin(a)
            sag = 0. if grains is not None else min(r, width)*.37*cos(a)**4
            point = pivot + (lateral*(width*cos(a)) + above*(depth*z*(1 if z > 0 else .6)-sag))*k
            snow.verts.append(point)
            if grains is not None and 0 < i < len(path)-1 and z > .04:
                size = min(.00062, width*.12)*rng.uniform(.22, 1.)
                grains.oval(point, (size, size*.67, size*.79), above, 6, 2, rough=.22)
        if i and midpoints:
            # Follow the extra ring in a bank bough without drawing another
            # set of random weights from the stream shared by its next whorl.
            shift = midpoints[i-1]-path[i-1].lerp(p, .5)
            snow.verts[row:row] = [snow.verts[k-sides].lerp(snow.verts[k], .5)+shift
                                   for k in range(row, row+sides)]
            _snow_band(snow, row, sides)
            row += sides
        if i:
            _snow_band(snow, row, sides)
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
    # Reach in from the camera side of the opening. The complete spray
    # then stays to the left of the crown in the reverse 13 mm view.
    base = _foot(g, -3.32, -1.87)
    fork = Vector((-3.394, -1.76, .64))
    line = [base-UP*.23, base, base+Vector((.037, -.041, .54)), fork,
            fork+Vector((-.058, .026, .81)), fork+Vector((-.081, .14, 2.7))]
    trunk.tube(*smooth_path(line, [.175, .124, .086, .071, .052, .023], 4),
               20, grain=.97, offset=(.06, .42))
    _drift(g, powder, base, .112, rng)
    for level, end in ((0., (-2.112, -.353, .207)), (.23, (-4.2, -1.17, .789)),
                       (.51, (-2.58, -2.11, 1.015))):
        root = fork.lerp(line[-2], level/.81)
        tip = Vector(end)
        if level == 0.:
            arm = [root, Vector((-2.957, -.841, .509)), Vector((-2.452, -.426, .324)), tip]
        else:
            arm = [root, root.lerp(tip, .36)-UP*.062, root.lerp(tip, .78)-UP*.044, tip]
        path, widths = smooth_path(arm, [.025, .014, .0057, .0015], 5)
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
                if rng.random() < .22:
                    _rime(powder, shoot[1:6], radii[1:6], rng,
                          breadth=rng.uniform(.0028, .0062), grains=grains)
        _needles(needles, path[-3:], rng)
    trunk.emit(group, "Silver fir  •  Near trunk", g.tree_bark)
    wood.emit(group, "Silver fir  •  Springwood", g.shoot)
    needles.emit(group, "Silver fir  •  Two-ranked sprays", g.needles)
    powder.emit(group, "Silver fir  •  Retained snow", g.snow)
    grains.emit(group, "Silver fir  •  Loose grains", g.ice)


def _bowed_stem(path):
    """Keep the rooted third upright, then turn the dry stem towards −Y."""
    # Rotate each original span about X, retaining its length and lateral
    # wander. Ease the neck up a little under the spreading seed head.
    arc = path[:4]
    turns = (.14, .47, .825, 1.08, 1.17, 1.14)
    for a, b, angle in zip(path[3:-1], path[4:], turns, strict=True):
        arc.append(arc[-1] + Matrix.Rotation(angle, 3, 'X') @ (b-a))
    return arc


def _umbel(stalks, husks, frost, p, span, rng, incline=None):
    """Dried umbels with bent secondary spokes and dark cup-shaped husks."""
    exposed = rng.random()
    bend = _radial(rng.random()*tau)*rng.uniform(.09, .47)
    for i in range(rng.randint(8, 15)):
        radial = _radial(i*2.39996+rng.uniform(-.24, .24))
        offset = radial*span*rng.uniform(.19, 1.)
        tip = p+offset+UP*span*(.93-.54*offset.length/span+bend.dot(radial))
        kink = p.lerp(tip, .55) - UP*.006 + bend*span*.19
        if incline is not None:
            # The spokes follow the bowed neck. The little cups open
            # upwards and catch snow on their upper rims as before.
            kink = p + incline @ (kink-p)
            tip = p + incline @ (tip-p)
        stalks.tube(*smooth_path([p, kink, tip], [.00083, .00053, .00031], 2), 6)
        for j in range(rng.randint(2, 5)):
            cup = tip+(_radial(j*1.571+i)*.003 + UP*rng.uniform(.0015, .005))
            stalks.tube([tip, cup], [.00031, .00018], 5)
            husks.oval(cup, (.0016, .0014, .0024), (cup-tip).normalized(), 7, 3, tip=.18)
            if rng.random() < .12+.72*exposed:
                # Broken crust on the cup rim. Leave the underside dark.
                r = rng.uniform(.0018, .0046)
                frost.oval(cup+UP*.0017, (r, .73*r, .69*r), sides=7, rings=2, rough=.37)
                if r > .0038:
                    frost.oval(cup+UP*.0034+radial*.0027,
                               (.0021, .0019, .0021), sides=6, rings=2, rough=.33)


def _bent_grass(g, straw, base, size, run, rng):
    """Dry grass crushed to one side with a few upright panicles."""
    wind = run*.54 + _radial(rng.uniform(-.63, .37))*.63
    for _ in range(rng.randint(9, 23)):
        spread = _radial(rng.random()*tau)
        p = base+spread*rng.uniform(.003, .057)
        p.z = g.plant_height(p.x, p.y) - .037
        blade = (spread*rng.uniform(.24, .91) + wind*.51)*size
        height = rng.uniform(.4, 1.19)*size
        rim = UP.cross(blade).normalized()*rng.uniform(.0013, .0037)
        arch = rng.uniform(.24, 1.32)
        for j in range(7):
            t = j/6.
            point = p + blade*t**1.87 + UP*(height*t*(1.-arch*t*t))
            edge = rim*(1.-.94*t*t)
            a = len(straw.verts)
            straw.verts.extend((point-edge, point+UP*.00048, point+edge))
            if j:
                straw.faces.extend(((a-3, a, a+1, a-2), (a-2, a+1, a+2, a-1)))
        if arch < .46 and rng.random() < .59:
            straw.oval(point, (.0026, .0033, .018), (blade+UP*.03).normalized(),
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
        for plant in range(count):
            base = _foot(g, x+rng.uniform(-.092, .092), y+rng.uniform(-.07, .07))-UP*.027
            lean = Vector((rng.uniform(-.18, .16), rng.uniform(-.16, .21), 0))
            tip = base + lean + UP*reach*rng.uniform(.72, 1.08)
            elbow = _radial(rng.random()*tau)*rng.uniform(.026, .126)
            path, widths = smooth_path([base, base.lerp(tip, .33)+lean*.23,
                                        base.lerp(tip, .72)+elbow, tip],
                                       [.0051, .0039, .0025, .0013], 3)
            # DAWN-RAYS-W01 identifies this plant by its first 90 vertices
            # and first spoke (face 88). Use the same plant in every shot.
            bowed = (x, y, plant) == (-1.91, -.925, 0)
            if bowed:
                path = _bowed_stem(path)
            head = Matrix.Rotation(.93, 3, 'X') if bowed else None
            stalks.tube(path, widths, 9)
            _umbel(stalks, husks, frost, path[-1], rng.uniform(.032, .065), rng, head)
            j = rng.randrange(3, 7)
            bud = path[j] + elbow*1.53 + UP*rng.uniform(.12, .29)
            knee = path[j].lerp(bud, .43)-UP*.041
            axis = UP
            if bowed:
                # The side stem springs from the same ring. Carry the
                # whole offshoot and its pod round the bend together.
                turn = Matrix.Rotation((.37, .72, 1.13, 1.62)[j-3], 3, 'X')
                knee = path[j] + turn @ (knee-path[j])
                bud = path[j] + turn @ (bud-path[j])
                axis = turn @ UP
            stalks.tube(*smooth_path([path[j], knee, bud],
                                     [.0028, .0018, .0011], 3), 7)
            husks.oval(bud, (.008, .008, .019), axis, sides=10, rings=5, rough=.18)
    for run, bed in g.windrows:
        height = rng.uniform(.21, .53)
        for p in bed:
            _bent_grass(g, stalks, p, height*rng.uniform(.47, 1.16), run, rng)
    stalks.emit(group, "Border  •  Brittle stems", g.straw)
    husks.emit(group, "Border  •  Empty seed cups", g.bud)
    frost.emit(group, "Border  •  Caught crystals", g.snow)


def _retained(leaves, p, heading, rng):
    """A curled, wind-torn remnant, still attached by its narrow petiole."""
    along = (_radial(heading)*rng.uniform(.24, .93) - UP*rng.uniform(.25, .98)).normalized()
    side = UP.cross(along).normalized()
    face = along.cross(side)
    span = rng.uniform(.037, .087)
    turn = rng.uniform(-1.16, 1.16)
    for t, w in ((0., .013), (.19, .077), (.39, .219), (.68, .235), (.88, .14), (1., .016)):
        centre = p + span*(along*t+face*(.17*sin(pi*t)-.19*t*t))
        roll = turn*(.47+t)
        edge = (side*cos(roll)+face*sin(roll))*w*span
        ridge = (face*cos(roll)-side*sin(roll))*w*span*.42
        a = len(leaves.verts)
        leaves.verts.extend((centre-edge*rng.uniform(.6, 1.08), centre+ridge, centre+edge))
        if t:
            leaves.faces.extend(((a-3, a, a+1, a-2), (a-2, a+1, a+2, a-1)))


def _collar(points, widths, parent, radius):
    """Flare the child just where it emerges through its parent's bark."""
    origin = points[0]
    walk = parent.normalized()
    # Measure distance out from the parent axis. A steep crotch emerges
    # farther along the child than one growing horizontally.
    stations = iter((radius*.72, radius*.98, radius*1.28, radius*1.65))
    mark = next(stations)
    line, sizes = [origin], [widths[0]]
    previous = 0.
    for j in range(1, len(points)):
        distance = (points[j]-origin).cross(walk).length
        while mark is not None and previous < mark <= distance:
            t = (mark-previous)/(distance-previous)
            if .08 < t < .92:
                line.append(points[j-1].lerp(points[j], t))
                sizes.append(widths[j-1]*(1.-t)+widths[j]*t)
            mark = next(stations, None)
        line.append(points[j])
        sizes.append(widths[j])
        previous = distance
        if mark is None:
            line.extend(points[j+1:])
            sizes.extend(widths[j+1:])
            break
    for i, p in enumerate(line):
        x = (p-origin).cross(walk).length/radius
        if x > 1.68:
            break
        sizes[i] *= 1.+.39*max(0., 1.-abs(x-.98)/.7)**1.39
    return line, sizes


def _laterals(tips, snow, base, vector, radius, rng, near, leaves=None):
    """Turn a shoot back toward the light, then fork at staggered nodes."""
    length = vector.length
    cross = UP.cross(vector).normalized()
    kink = cross*rng.uniform(-.115, .142)*length
    bow = UP*rng.uniform(-.179, .045)*length
    upturn = UP*(.19*length-.125*vector.z)
    controls = [base, base+vector*.26+kink+bow*.31, base+vector*.71+kink*.47+bow,
                base+vector+upturn]
    tip = max(radius*.081, min(.00023, radius*.36))
    points, widths = smooth_path(controls, [radius*1.16, radius*.79, radius*.38, tip],
                                 3 if near else 2)
    tips.tube(points, widths, 7 if near and radius > .009 else 5)
    if radius < .00135:
        # Stop on the young shoot. Further splitting would produce rings
        # approaching float precision in the mesh of the high branches.
        return
    if near and radius > .007 and rng.random() < .38:
        _rime(snow, points[1:6], widths[1:6], rng)
    sign = rng.choice((-1, 1))
    retained = leaves is not None and rng.random() < .61
    heading = rng.random()*tau
    for j in sorted(rng.sample(range(2, len(points)-1), rng.randint(2, 4))):
        joint = points[j]
        sign *= -1
        lead = (points[j+1]-points[j-1]).normalized()
        delta = (lead*.75 + cross*sign*rng.uniform(.31, .87)
                 + _radial(rng.random()*tau)*.36 + UP*rng.uniform(.06, .69))
        delta *= length*rng.uniform(.14, .43)
        arc = _radial(rng.random()*tau)*(.069*delta.length)
        r = min(widths[j]*.74, .0093)
        sprig = [joint, joint+delta*.32+arc, joint+delta*.71+arc*.59,
                 joint+delta+UP*delta.length*.11]
        tips.tube(sprig, [r*1.12, r*.75, r*.45, r*.092], 5)
        if retained and delta.length > .068 and rng.random() < .76:
            for k in range(rng.randint(2, 5)):
                a = rng.choice((1, 2))
                p = sprig[a].lerp(sprig[a+1], rng.random())
                _retained(leaves, p, heading+k*2.39, rng)
        if near and rng.random() < .71:
            spur = (lead*.34+UP*.59-cross*sign*.31)*delta.length
            tips.tube([sprig[2], sprig[2]+spur*.51+arc, sprig[2]+spur],
                      [r*.42, r*.24, r*.062], 5)
        if j % 3 == 2 and delta.length > .14:
            # A second, more upright season's growth on an older side bud.
            whip = (UP*.54-lead*.22+cross*sign*.18)*delta.length
            tips.tube([sprig[1], sprig[1]+whip*.49-arc, sprig[1]+whip],
                      [r*.57, r*.35, r*.088], 5)
        if near and r > .003 and j % 2:
            axis = (sprig[-1]-sprig[-2]).normalized()
            bud = min(.0031, .53*r)
            tips.oval(sprig[-1]+axis*bud, (bud, .81*bud, 1.83*bud),
                      axis, 5, 2, tip=.38)


def _stub(wood, tips, snow, start, parent, radius, out, length, rng):
    """Broken spur seated in a swollen collar, with a small russet scar."""
    run = out.normalized()*length
    end = start+run
    axis = (run+UP*length*.18).normalized()
    r = min(radius*.38, length*.21)
    path = [start, start+run*.57+UP*length*.053, end-axis*r*.49, end]
    sizes = [r, r*.91, r*.77, r*.62]
    line, widths = _collar(path, sizes, parent, radius)
    wood.tube(line, widths, 10, grain=1.5, offset=(rng.random(), rng.random()))
    tips.oval(end-axis*r*.036, (r*.47, r*.43, r*.081), axis, 9, 2, rough=.13)
    _rime(snow, line[1:], widths[1:], rng)
    # A live shoot issues behind the dead end, at a break in the bark.
    lead = UP*rng.uniform(.36, 1.07) + UP.cross(axis)*rng.uniform(-.51, .29) + axis*.51
    _laterals(tips, snow, path[2], lead*length*1.42, r*.26, rng, True)


def _fork(wood, tips, snow, start, heading, reach, width, rng, near, parent, parent_radius):
    """Heavy bent scaffold, then unequal limbs on the actual centre line."""
    out = _radial(heading)
    aside = UP.cross(out)
    rise = rng.uniform(-.054, 1.23)
    bend = rng.uniform(-.33, .38)
    sag = rng.uniform(-.21, .078)
    turn = rng.uniform(-.28, .27)
    # Follow the parent out of the crotch before carrying weight outwards.
    # The crook left by an old leader displaces only the end of the arm.
    detail = Random(f"Old wood {heading} {reach}")
    change = detail.uniform(.34, .68)
    drift = detail.uniform(-.17, .18)
    join = parent.normalized()
    knots = [start]
    for t in (.12, .29, .51, .74, .88, 1.):
        fork = max(0., (t-change)/(1.-change))
        sideways = bend*sin(pi*t)+turn*t*t+drift*fork**1.42
        lift = .081*(1.-(1.-t)**6)+rise*t**1.67+sag*sin(pi*t)**2
        knuckle = join*(.069*(1.-(1.-t)**9)*(1.-t)**2)
        knots.append(start+(out*t+aside*sideways+UP*lift+knuckle)*reach)
    heavy = width > .032
    points, radii = smooth_path(knots, [width*k for k in (1., .92, .69, .44, .236, .11, .022)],
                                3 if near or heavy else 2)
    if heavy or (near and width > .008):
        line, sizes = _collar(points, radii, parent, parent_radius)
    else:
        line, sizes = points, radii
    wood.tube(line, sizes, 14 if near else 8, grain=.93, offset=(rng.random(), rng.random()))
    if heavy or (near and width > .014):
        j = detail.randrange(2, 6)
        n = j + detail.randint(5, 10)
        _rime(snow, points[j:n], radii[j:n], detail)
        if n+4 < len(points) and detail.random() < .72:
            _rime(snow, points[n+1:n+6], radii[n+1:n+6], detail)
    if heavy and near:
        j = detail.randrange(5, 10)
        step = aside*detail.choice((-1, 1)) + out*.34 + UP*detail.uniform(.19, .83)
        _stub(wood, tips, snow, points[j], points[j+1]-points[j-1], radii[j],
              step, radii[j]*detail.uniform(2.6, 4.9), detail)
        # Older upright water shoots gather around a single pruning site.
        for k in (j-1, j+1):
            step = UP*detail.uniform(.15, .41) + aside*detail.uniform(-.16, .24) + out*.053
            _laterals(tips, snow, points[k], step*reach, radii[k]*.32, detail, True)
    count = rng.randint(6, 9) if near else rng.randint(4, 6)
    if width < .004:
        count = 3
    side = rng.choice((-1, 1))
    for i, j in enumerate(sorted(rng.sample(range(2, len(points)-1), count))):
        side *= -1
        axis = _radial(heading + side*rng.uniform(.37, 1.53))
        extent = reach*rng.uniform(.24, .69)*(1.19-.53*j/len(points))
        if i == 1:
            extent *= 1.52
        delta = (axis + UP*rng.uniform(-.12, 1.43))*extent
        _laterals(tips, snow, points[j], delta, min(.033, radii[j]*.7), rng, near)


def _drift(g, snow, base, radius, rng, *, distant=False):
    """Seat a torn lip around the trunk, then merge its lee into the slope."""
    phase = rng.uniform(-.81, .47)
    roll = rng.random()*tau
    wide = rng.uniform(.26, .52)+radius*1.63
    height = rng.uniform(.061, .128)+radius*.68
    sides = 12 if distant else 26
    steps = (0., .25, .6, 1.) if distant else (0., .09, .18, .27, .38, .53, .68, .84, 1.)
    centre = len(snow.verts)
    snow.verts.append(base+UP*height*.61)
    for t in steps:
        row = len(snow.verts)
        for i in range(sides):
            a = tau*i/sides
            lee = .73+.34*cos(a-phase)+.16*sin(3*a+roll)+.106*cos(5*a+roll)
            distance = radius*.62 + wide*t*(.42+.91*lee)
            p = base+_radial(a)*distance
            # Sink into the uphill side and ride higher against the bark.
            mound = height*(lee+.13*sin(7*a-3*t))*((1.-t)**1.39)
            mound += height*.29*sin(pi*t)*(.69+.31*sin(4*a+2*t+roll))
            if not distant:
                # A shallow, scalloped lip where the trunk shields the drift.
                shoulder = .26+.084*cos(3*a+roll)+.043*sin(6*a)
                crust = max(0., 1.-abs(t-shoulder)/.16)
                mound += height*crust*(.12+.071*cos(a-phase)+.063*sin(5*a))
            p.z = g.plant_height(p.x, p.y) + mound - .115*t**5
            snow.verts.append(p)
        for i in range(sides):
            a, b = row+i, row+(i+1) % sides
            snow.faces.append((a-sides, a, b, b-sides) if t else (centre, a, b))


def _lee(g, straw, base, radius, rng):
    """Broken tufts collect against one shoulder of a settled snow bank."""
    side = _radial(rng.uniform(-2.44, 1.57))
    for _ in range(rng.randint(1, 3)):
        p = base+side*(radius+rng.uniform(.19, .45)) + UP.cross(side)*rng.uniform(-.24, .24)
        _bent_grass(g, straw, p, rng.uniform(.22, .47), side, rng)


def _tree(wood, tips, snow, base, height, radius, rng, near, habit="open"):
    """A continuous leader with a root swell and a displaced crown."""
    heading = rng.random()*tau
    along = _radial(heading)
    across = UP.cross(along)
    reach = rng.uniform(.048, .237)
    bend = rng.uniform(-.083, .067)
    crook = rng.uniform(-.034, .032)
    nodes = [base-UP*max(.36, radius*2.7), base]
    for f in (.033, .071, rng.uniform(.143, .226), rng.uniform(.268, .348),
              rng.uniform(.39, .475), rng.uniform(.53, .62), .738, .877, 1.):
        rise = along*(reach*f**1.25 + crook*sin(2.42*pi*f))
        rise += across*(bend*sin(1.37*pi*f)+.011*sin(4*pi*f))
        rise += along*(.0072*sin(heading+6*pi*f)*min(1., 9*f))
        if habit == "clear":
            rise.y *= .39
        nodes.append(base + (UP*f + rise)*height)
    # Carry less wood above a divided leader. A second shoulder at the
    # first scaffold interrupts the straight cone above the root flare.
    taper = .81 if habit in ("orchard", "split") else 1.
    radii = [radius*s for s in (1.95, 1.45, 1.12, .94, .812)]
    radii.extend(radius*taper*s for s in (.627, .491, .351, .213, .089, .014))
    radii[6 if habit == "clear" else 4] *= 1.074
    wood.tube(*smooth_path(nodes, radii, 5 if near else 3), 24 if near else 12, grain=1.83,
              offset=(rng.random(), rng.random()))
    # Unequal leaders on the broad old trees. Keep the low spreading arm
    # of the nearest one on the left of the feeder in the 35 mm view.
    if habit in ("orchard", "split"):
        fork = nodes[4]
        side = _radial(2.37) if habit == "orchard" else -along
        lift = rng.uniform(.35, .63)
        off = height*rng.uniform(.18, .32)
        second = [fork, fork+side*(off*.24)+UP*height*.079,
                  fork+side*(off*.68)+UP*height*(lift*.31),
                  fork+side*off+UP*height*(lift*.72)+across*off*.09,
                  fork+side*off*.91+UP*height*lift+across*off*.27]
        widths = [radius*x for x in (.57, .418, .271, .116, .025)]
        line, sizes = smooth_path(second, widths, 4 if near else 3)
        if near or widths[0] > .032:
            line, sizes = _collar(line, sizes, nodes[5]-nodes[3], radii[4])
        wood.tube(line, sizes, 16 if near else 10, grain=1.38, offset=(rng.random(), rng.random()))
        _rime(snow, line[4:11], sizes[4:11], Random(f"Cleft {heading}"))
        for j in (1, 2, 3):
            _fork(wood, tips, snow, second[j], heading+2.17*j, height*rng.uniform(.18, .32),
                  widths[j]*.64, rng, near, second[j+1]-second[j-1], widths[j])
    phase = rng.random()*tau
    spread = 1.23 if habit == "orchard" else rng.uniform(.77, 1.15)
    first = 6 if habit == "clear" else rng.choice((4, 4, 5))
    for index in range(first, len(nodes)):
        phase += rng.uniform(1.23, 3.33)
        reach = height*rng.uniform(.18, .4)*(1.37-.091*index)*spread
        axis = nodes[min(index+1, len(nodes)-1)]-nodes[index-1]
        _fork(wood, tips, snow, nodes[index], phase, reach, radii[index]*.61, rng, near,
              axis, radii[index])
        if rng.random() < .19:
            _fork(wood, tips, snow, nodes[index], phase-1.42, reach*.71, radii[index]*.36,
                  rng, near, axis, radii[index])
    if habit in ("orchard", "clear"):
        # A low wound and sparse regrowth below the main crown. Keep the
        # new shoots on the outer side of each tree, away from the lid.
        j = 4 if habit == "clear" else 3
        out = _radial(-2.01 if habit == "clear" else 1.27)
        _stub(wood, tips, snow, nodes[j], nodes[j+1]-nodes[j-1], radii[j],
              out+UP*.34, radius*(2.08 if habit == "clear" else 2.69), rng)
        for k in (j, j+1):
            step = out*rng.uniform(.21, .53)+UP*rng.uniform(.37, .98)
            step += UP.cross(out)*rng.uniform(-.24, .21)
            _laterals(tips, snow, nodes[k], step, rng.uniform(.008, .015), rng, True)
    elif not near and radius > .074:
        # Side buds on the older bank trees interrupt the long bare section
        # where the main scaffold is above the upper edge of the frame.
        for j in (3, 4):
            step = _radial(heading+2.39*j)*rng.uniform(.37, .82)+UP*rng.uniform(.43, 1.13)
            _laterals(tips, snow, nodes[j], step, radii[j]*.17, rng, False)


def _briar(wood, stems, snow, leaves, root, heading, height, radius, rng, near):
    """A low bowed cane with side growth before the first bend."""
    out = _radial(heading)
    side = UP.cross(out)*rng.uniform(-.32, .36)
    run = rng.uniform(.47, 1.24)
    tip = rng.uniform(.31, 1.18)
    knee = .23+.093*sin(heading*3.1+height)
    joints = [root,
              root+(out*run*knee*.46+side*.27+UP*knee)*height,
              root+(out*run*.38+side+UP*(.19+knee+.08*tip))*height,
              root+(out*run*.74+side*.75+UP*(.24+knee*.63+.36*tip))*height,
              root+(out*run+side*.64+UP*tip)*height]
    widths = [radius*s for s in (1., .78, .54, .31, .052)]
    path, w = smooth_path(joints, widths, 3 if near else 2)
    parent = wood if radius > .013 else stems
    depth = .11 if near else .64
    parent.tube([root-UP*depth, *path], [radius*1.43, *w], 8 if near else 6,
                grain=.81, offset=(rng.random(), rng.random()))
    if near and radius > .014 and rng.random() < .61:
        _rime(snow, path[4:10], w[4:10], rng)
    # Carry enough taper through the side growth to keep the smaller
    # forks visible together in the defocused product background.
    sign = rng.choice((-1, 1))
    for j in sorted(rng.sample(range(1, len(path)-1), rng.randint(3, 5))):
        direction = _radial(heading+sign*rng.uniform(.31, 1.64))
        direction += UP*rng.uniform(-.18, 1.24)
        length = height*rng.uniform(.26, .65)
        _laterals(stems, snow, path[j], direction*length, w[j]*.66, rng, near, leaves)
        sign *= -1
    return path, w


def _coppice(wood, twigs, snow, leaves, foot, heading, span, rng):
    """Old cut stool, a leaning leader and short shoots of different ages."""
    wind = _radial(heading)
    joint = foot+UP*span*.11+wind*.067
    r = .023*span
    wood.tube([foot-UP*.39, foot, joint, joint+UP*.056],
              [r*1.78, r*1.31, r, r*.73], 9, grain=1.5)
    for i in range(5):
        direction = _radial(heading+i*2.39+rng.uniform(-.42, .32))
        height = span*(1.-.154*i)*rng.uniform(.83, 1.09)
        stride = wind*.29+direction*rng.uniform(.17, .76)
        start = foot.lerp(joint, rng.uniform(.21, .94))
        bow = UP.cross(direction)*rng.uniform(-.17, .14)
        tip = start+(UP+stride)*height
        path, radii = smooth_path([start, start+(stride*.21+UP*.32+bow*.53)*height,
                                    tip-(UP*.31+stride*.26+bow)*height, tip],
                                   [r*.47, r*.34, r*.189, .0011], 3)
        wood.tube(path, radii, 7, grain=.68, offset=(rng.random(), rng.random()))
        for j in sorted(rng.sample(range(2, 9), 4)):
            fan = _radial(heading+2.39*j+i)
            reach = height*rng.uniform(.21, .49)
            delta = (fan*.78+UP*rng.uniform(.17, .91)+wind*.39)*reach
            _laterals(twigs, snow, path[j], delta, radii[j]*.71, rng, False,
                      leaves if i == 2 else None)


def _thickets(g, group):
    wood, stems, buds, snow, leaves = Batch(uv=True), Batch(), Batch(), Batch(), Batch()
    # Each pocket follows its own sinuous run with a common windward lean.
    patches = ((-.37, 5.1, 1.62, .3, 4), (1.72, 4.26, 2.01, 2.1, 5),
               (-5.35, 2.26, 1.36, .8, 3), (4.11, -.57, 1.16, 1.87, 2),
               (5.68, 4.19, 1.42, -.14, 3), (3.37, 4.62, 1.78, 1.7, 5),
               (4.68, -3.84, 1.65, -.37, 3), (6.68, .87, 1.28, 1.32, 3),
               (7.94, -4.73, 2.18, -.82, 6))
    for k, (cx, cy, height, heading, count) in enumerate(patches):
        rng = Random(735+k)
        run = _radial(heading)
        wind = _radial(heading+rng.uniform(-1.61, 1.33))
        for _ in range(count):
            u = rng.uniform(-1., 1.)
            offset = run*u + wind*(.41*sin(4*u)+rng.gauss(0., .18))
            stool = _foot(g, cx+offset.x, cy+offset.y)
            _drift(g, snow, stool, .048, rng, distant=True)
            growth = heading+rng.uniform(-1.9, 1.71)
            retained = leaves if rng.random() < .47 else None
            for _ in range(rng.randint(2, 4)):
                reach = height*rng.uniform(.31, .92)*(1.-.26*u*u)
                p = stool+_radial(rng.random()*tau)*rng.uniform(.026, .174)
                root = _foot(g, p.x, p.y) - UP*.033
                r = rng.uniform(.008, .024)
                path, widths = _briar(wood, stems, snow, retained, root,
                                      growth+rng.uniform(-1.54, 1.72), reach, r, rng, True)
                for j in (9, 10, 12):
                    axis = (path[j]-path[j-1]).normalized()
                    p = path[j] + run*widths[j]*(-1 if j % 2 else 1)
                    buds.oval(p, (.0018, .0016, .0045), axis, 7, 3, tip=.39)
    # Loose groups behind the hedge. Stagger crowns in depth and lean
    # across the bank, leaving an opening above the lid in both views.
    for i, (x, y, angle, reach) in enumerate((
            (14.63, -2.63, .73, 1.89), (12.07, -5.72, -1.31, 2.14),
            (24.29, 17.82, 2.17, 3.08), (20.36, 10.27, .88, 2.61),
            (26.38, 11.55, -1.54, 2.04))):
        base = _foot(g, x, y)
        rng = Random(10578+i)
        _drift(g, snow, base, .023*reach, rng, distant=True)
        _coppice(wood, stems, snow, leaves, base-UP*.066, angle, reach, rng)
    wood.emit(group, "Hedge  •  Old bent stems", g.tree_bark)
    stems.emit(group, "Hedge  •  Tangled winter growth", g.shoot)
    buds.emit(group, "Hedge  •  Overwintering buds", g.bud)
    if snow.faces:
        snow.emit(group, "Hedge  •  Caught snow", g.snow)
    if leaves.faces:
        leaves.emit(group, "Hedge  •  Last curled leaves", g.russet)


def _grove(g, group):
    # On opposite sides of the feeder, leave two distinct views through
    # the older wood. The tall central tree lifts its forks above both.
    trees = [(-4.3, 2.67, 5.6, .131), (-5.06, -2.43, 4.12, .102),
             (.73, 4.41, 5.71, .154), (2.27, 5.81, 4.96, .109),
             (3.02, -3.52, 4.81, .087), (4.64, .188, 7.26, .144),
             (4.14, 5.32, 4.91, .139), (6.52, 8.29, 7.52, .134),
             (7.48, -5.84, 6.18, .147)]
    wood, tips, snow, straw = Batch(uv=True), Batch(), Batch(), Batch()
    limb, radii = g.willow_arm
    for a, b in ((8, 15), (17, 24)):
        _rime(snow, limb[a:b], radii[a:b], Random(584+a))
    for j, angle, reach, width in ((1, 2.49, .49, .024), (2, 1.53, .85, .018),
                                   (3, 3.37, .82, .014), (4, 2.15, .41, .008)):
        _fork(wood, tips, snow, g.willow[j], angle, reach, width, Random(772+j), True,
              g.willow[j]-g.willow[j-1], g.willow_radii[j])
    for i, (x, y, height, radius) in enumerate(trees):
        base = _foot(g, x, y)
        habit = {1: "split", 5: "clear", 6: "orchard"}.get(i, "open")
        _tree(wood, tips, snow, base, height, radius, Random(521+i), True, habit)
        _drift(g, snow, base, radius, Random(813+i))
        _lee(g, straw, base, radius, Random(1187+i))
    wood.emit(group, "Grove  •  Fluted trunks and bent scaffold branches", g.tree_bark)
    tips.emit(group, "Grove  •  Terminal growth", g.shoot)
    snow.emit(group, "Grove  •  Snow at forks and roots", g.snow)
    straw.emit(group, "Grove  •  Grass at the foot of the trees", g.straw)
    _thickets(g, group)


def _fir_drift(snow, joint, axis, edge, phase):
    """Bed a broken snow cap across the common arch of all three shoot variants."""
    lead = axis.normalized()
    ridge = lead.cross(edge)
    # Follow the rolled needle bed across the stem. Let the raised part
    # settle vertically in this section even on a tilted spray.
    above = (UP-lead*lead.z).normalized()*edge.length
    first, sides = len(snow.verts), 12

    def arch(t):
        # The ten chords in fir_bank._model share this height after scaling.
        return .395*sin(pi*t)+.087*t*t

    for i in range(-4, 5):
        angle = pi*i/8
        u = sin(angle)
        t = .5+u*(.21+.023*sin(phase+u))
        k = int(10*t)
        v = 10*t-k
        lift = (1.-v)*arch(k/10)+v*arch((k+1)/10)
        centre = joint+axis*t+ridge*lift
        # All swing variants pass through the exact centre at t=.5.
        # The lips extend over the two ranks and sag beyond the bed.
        mound = max(0., cos(angle))**.83
        breadth = .23+mound*(.415+.084*cos(phase+4.2*u))
        depth = .057+mound*(.31+.075*sin(phase+5.1*u))
        row = len(snow.verts)
        for j in range(sides):
            a = tau*j/sides
            x, z = cos(a), sin(a)
            ripple = sin(phase+3*a+5*u)
            across = breadth*x*(1.+.065*ripple+.104*x*cos(phase+u))
            crown = z*depth*(1.+.097*ripple) if z > 0 else .052*z
            sag = (.025+.063*mound)*x**4
            snow.verts.append(centre+edge*across+above*(crown-sag))
        if row != first:
            _snow_band(snow, row, sides)
    snow.faces.extend((tuple(reversed(range(first, first+sides))), tuple(range(row, row+sides))))


def _spray(wood, blades, snow, base, vector, radius, variant, rng, parent):
    """Groups of needles on an arched twig, turned to expose their pale backs."""
    lateral = UP.cross(vector).normalized()
    droop = (.18, .056, .32)[variant]*rng.uniform(.61, 1.27)
    bend = -UP*vector.length*droop
    line = [base+vector*t+bend*(4*t*(1.-t)) for t in (0., .33, .67, 1.)]
    r = min(.0065, .76*radius)
    taper = (r, r*.73, r*.37, r*.12)
    seats, widths = [base], [r]
    rows = (7, 6, 8)[variant]
    roll = rng.uniform(-.49, .49)
    load = rng.random() < (.48, .29, .21)[variant] and vector.length > .18
    for i in range(rows):
        t = (i+rng.uniform(.07, .93))/rows
        index = int(t*3)
        joint = line[index].lerp(line[index+1], t*3-index)
        seats.append(joint)
        widths.append(taper[index]+(taper[index+1]-taper[index])*(t*3-index))
        stem = (line[index+1]-line[index]).normalized()
        for side in (-1, 1):
            reach = min(.087+.66*vector.length, rng.uniform(.199, .388))*(1.-.47*t)
            reach *= (1.14, .89, 1.09)[variant]
            rake = (.04, .49, -.36)[variant]+rng.uniform(-.29, .34)
            lead = (stem+lateral*side*rng.uniform(.54, 1.21)+UP*rake).normalized()
            axis = lead*reach
            width = min(rng.uniform(.039, .074), (.34, .29, .23)[variant]*reach)
            turn = roll+side*rng.uniform(-.18, .42)
            across = UP.cross(lead).normalized()
            edge = (across*cos(turn)+lead.cross(across)*sin(turn))*width
            ridge = lead.cross(edge)
            knee = joint+axis*.51-ridge*.37
            crest = knee+ridge*.8
            # A cleft between two unequal ends breaks the outline against
            # the sky. All six triangles wind towards the top of the fold.
            j = len(blades.verts)
            blades.verts.extend((joint, knee-edge, crest, knee+edge,
                                 joint+axis-edge*.33, joint+axis*.79+ridge*.17,
                                 joint+axis*.92+edge*.43))
            blades.faces.extend(((j, j+1, j+2), (j, j+2, j+3),
                                 (j+1, j+4, j+2), (j+2, j+4, j+5),
                                 (j+2, j+5, j+6), (j+2, j+6, j+3)))
            if load and i in (2, 3) and side == 1 and ridge.z > width*.74:
                _fir_drift(snow, joint, axis, edge, 17.*turn+3.8*t)
    # Keep every planted joint and its original direction. Replace the
    # three straight chords under them with a sweep through those joints.
    seats.append(line[-1])
    widths.append(taper[-1])
    path, radii = smooth_path(seats, widths, 2)
    wood.tube(*_collar(path, radii, parent, radius), 6, grain=.19)


def _whorls(variant, rng):
    """Successive years leave unequal fans, partly stripped on the windy side."""
    tiers = (9, 11, 11)[variant]
    skirt = (.066, .118, .279)[variant]
    phase = rng.random()*tau
    wind = rng.random()*tau
    for level in range(tiers):
        phase += rng.uniform(.53, 1.47)
        rise = level+rng.uniform(.13, .72)
        count = rng.randint(4, 6) if variant == 0 else rng.randint(3, 5)
        for i in range(count):
            angle = phase+tau*(i+rng.uniform(-.24, .24))/count
            t = skirt+(1.-skirt)*(rise+rng.uniform(-.11, .16))/tiers
            shelter = .93+(.17, .24, .38)[variant]*cos(angle-wind)+.13*sin(2*angle+level)
            if level < 3 and shelter < .7 and i % 2:
                continue
            yield t, angle, shelter


def _fir(wood, green, snow, variant, rng):
    """A low broad skirt, a rising crown and a taller, storm-bared leader."""
    height = (4.38, 6.37, 8.92)[variant]
    radius = height*rng.uniform(.014, .019)
    tilt = _radial(rng.random()*tau)*rng.uniform(.031, .118)
    bend = UP.cross(tilt)*rng.uniform(-.63, .88)
    spine, widths = [], []
    for j in range(25):
        t = j/24
        spine.append(((UP+tilt)*t+bend*sin(pi*t))*height)
        widths.append(radius*(.042+(1.-t)**.82+.42*(1.-t)**23))
    wood.tube([-UP*.38, *spine], [radius*1.72, *widths], 14, grain=1.32)
    if variant == 2:
        # A few broken lower limbs remain below the living skirt.
        for j in (2, 4, 5):
            step = _radial(2.4*j)*rng.uniform(.16, .43)
            wood.tube([spine[j], spine[j]+step*.47-UP*.051, spine[j]+step-UP*.02],
                      [.026, .016, .0084], 7, grain=.68)
    spread = (.407, .241, .264)[variant]
    taper = (.51, .84, .68)[variant]
    for t, phase, shelter in _whorls(variant, rng):
        out = _radial(phase)
        side = UP.cross(out)
        j = min(23, int(24*t))
        root = spine[j].lerp(spine[j+1], 24*t-j)
        profile = (1.-t)**taper
        extent = (.106+spread*height*profile)*shelter*rng.uniform(.79, 1.24)
        pitch = (.054, .39, -.13)[variant]+.36*t-rng.uniform(.09, .24)
        tip = root + (out+UP*pitch)*extent
        bow = root.lerp(tip, .54)+(side*rng.uniform(-.18, .15)-UP*rng.uniform(.06, .18))*extent
        # Every even ring is an original station. Preserve the chords
        # used to orient the six sprays and the five snow samples.
        branch, sizes = smooth_path([root, bow, tip], [.036*(1-t)+.003, .017*(1-t)+.002,
                                                      .0016], 6)
        path, radii = branch[::2], sizes[::2]
        trunk = spine[j+1]-spine[j]
        seat = widths[j]+(widths[j+1]-widths[j])*(24*t-j)
        wood.tube(*_collar(branch, sizes, trunk, seat), 9, grain=.42)
        for j in range(1, 7):
            axis = (path[j]-path[j-1]).normalized()
            delta = side*(-1 if j % 2 else 1)*(.4 if j == 6 else 1.)
            delta += axis*rng.uniform(.47, 1.21)
            delta += UP*((-.13, .15, -.57)[variant]+rng.uniform(-.18, .21))
            vector = delta*extent*(1.15-.12*j)*rng.uniform(.37, .68)
            _spray(wood, green, snow, path[j], vector, radii[j], variant, rng, axis)
        if rng.random() < (.69, .48, .37)[variant] and extent > .42:
            _rime(snow, path[1:6], radii[1:6], rng, breadth=rng.uniform(.031, .067),
                  midpoints=branch[3:10:2])
    return radius


def _understorey(wood, twigs, snow, leaves, variant, rng):
    """Staggered bases, a prevailing lean and overlapping low sprays."""
    span = (.91, 1.65, 1.24, 2.38, 1.86)[variant]
    wind = rng.random()*tau
    if variant == 3:
        _coppice(wood, twigs, snow, leaves, Vector((0, 0, 0)), wind, span, rng)
        return .023*span
    for _ in range((5, 3, 6, 4, 5)[variant]):
        foot = _radial(rng.random()*tau)*rng.uniform(.033, .31)
        remnant = leaves if variant in (0, 2, 4) and rng.random() < .83 else None
        _briar(wood, twigs, snow, remnant, foot, wind+rng.uniform(-1.93, 2.35),
               span*rng.uniform(.53, 1.11), rng.uniform(.014, .032), rng, False)
    return .071


def _habit(p, kind, variant):
    """Vary the visible banks without drawing new locations for the set."""
    if p.x < 0:
        if abs(p.y) < .24*(.104-p.x)+.31:
            return "Scrub", variant % 3
    else:
        bearing = (p.y+.87)/(p.x+2.62)
        if .416 < bearing < .505 and kind != "Scrub":
            # A thin leader stood alone on the lip of the rise at 100.
            return "Scrub", 3 if p.x > 15. else 4
        if kind == "Fir" and -.062 < bearing < .33:
            # Put the broad, low fan between two taller, thinner crowns.
            if bearing < .10:
                return "Fir", 2
            return "Fir", 0 if bearing < .227 else 1
    return kind, variant


def _form(g, group, kind, variant):
    """Make one editable set of meshes at a local root, reused across the wood."""
    wood, tips, snow, leaves = Batch(uv=True), Batch(), Batch(), Batch()
    rng = Random(f"Bank {kind} {variant}")
    if kind == "Fir":
        radius = _fir(wood, tips, snow, variant, rng)
    elif kind == "Scrub":
        radius = _understorey(wood, tips, snow, leaves, variant, rng)
    else:
        height = (4.2, 5.61, 7.12, 8.68, 10.71, 13.41)[variant]
        radius = height*rng.uniform(.011, .018)
        habit = "split" if variant in (1, 4) else "open"
        _tree(wood, tips, snow, Vector((0, 0, 0)), height, radius, rng, False, habit)
    label = f"Bank  •  {kind} {variant+1}"
    parts = [wood.emit(group, label+" bark", g.tree_bark),
             tips.emit(group, label+" crown", g.needles if kind == "Fir" else g.shoot)]
    if snow.faces:
        parts.append(snow.emit(group, label+" snow", g.snow))
    if leaves.faces:
        parts.append(leaves.emit(group, label+" retained leaves", g.russet))
    return parts, radius


def _behind_subject(p):
    """Reserve soft growth behind the lid and the reverse view of the head."""
    if p.x <= 0:
        return abs(p.y) < .207*(.104-p.x)+.23
    # Horizontal projections from the two fixed study positions through
    # the centre of the physical lid, widened to allow camera movement.
    garden = abs(p.y+.87-.306*(p.x+2.62)) < .129*(p.x+2.62)+.21
    product = abs(p.y-.54+.314*(p.x+1.59)) < .208*(p.x+1.59)+.22
    return garden or product


def _woodland(g, group):
    """Place linked stems in three broken stands along the rise and its return."""
    forms = {}
    banks, straw = Batch(), Batch()
    drifts = Random(37819)
    planted = 0
    for band, (lo, hi, count) in enumerate(((9.2, 15.6, 40), (16., 26., 66), (26., 41., 103))):
        rng = Random(6901+band)
        for i in range(count):
            angle = tau*(i+rng.uniform(-.64, .64))/count
            start = _radial(angle)*(rng.uniform(lo, hi)+.73*sin(5*angle))
            # The outer southern hollow lies behind both travel cameras
            # and beyond the reverse lens. Keep scattered trees for light.
            if band and abs(start.x) < -.47*start.y and i % 3:
                continue
            # Trees of similar age gather, with juvenile growth in the gaps.
            dense = .236 + .14*cos(4*angle+band) + .083*sin(11*angle)
            for j in range(1+int(rng.random() < .38)):
                p = start + _radial(rng.random()*tau)*rng.uniform(.83, 2.17)*j
                light = g.sun.x*p.y-g.sun.y*p.x
                gap = p.dot(g.sun) > 0 and -1.87 < light < 3.14
                behind = _behind_subject(p)
                # Keep the near banks low along the two sightlines. Across
                # the hollow, broad firs can break the low skyline there.
                if gap or (behind and band < 2) or (j and rng.random() < .82):
                    kind, number = "Scrub", 5
                elif behind:
                    kind, number = ("Fir", 3) if rng.random() < .47 else ("Scrub", 5)
                elif rng.random() < dense:
                    kind, number = "Fir", 3
                else:
                    kind, number = "Deciduous", 6
                key = _habit(p, kind, rng.randrange(number))
                new = key not in forms
                if new:
                    forms[key] = _form(g, group, *key)
                parts, radius = forms[key]
                base = _foot(g, p.x, p.y)
                root = base - UP*(.047+.027*band)
                yaw = Matrix.Rotation(rng.random()*tau, 4, 'Z')
                w = rng.uniform(.82, 1.19)
                depth, height = w*rng.uniform(.84, 1.13), rng.uniform(.74, 1.19)
                if behind and band == 0:
                    height *= .72
                scale = Matrix.Diagonal((w, depth, height, 1.))
                matrix = Matrix.Translation(root) @ yaw @ scale
                for part in parts:
                    tree = part if new else part.copy()
                    if not new:
                        group.objects.link(tree)
                    tree.matrix_world = matrix
                _drift(g, banks, base, radius*w, drifts, distant=band > 0 or radius*w < .08)
                if band == 0 and kind != "Scrub" and drifts.random() < .72:
                    _lee(g, straw, base, radius*w, drifts)
                planted += 1
    banks.emit(group, "Banks  •  Settled drift around each root", g.snow)
    if straw.faces:
        straw.emit(group, "Banks  •  Old grass against the drifts", g.straw)
    group["Root forms"] = len(forms)
    group["Plantings"] = planted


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
    sites = ((3.66, 2.45, 1.28, .12), (-3.82, .76, -.43, -.35), (4.38, 1.97, -1.02, .38),
             (7.68, 3.73, 2.37, -.36), (9.13, -4.46, 1.32, .43), (8.81, -1.07, -2.13, .02))
    for model, (x, y, yaw, roll) in zip(tuple(variants)*2, sites, strict=True):
        stick = _place(group, model, _foot(g, x, y), yaw, roll=roll)
        mat = stick.matrix_world.copy()
        offsets = []
        for i in range(0, len(stick.data.vertices), 4):
            point = mat @ stick.data.vertices[i].co
            offsets.append(g.plant_height(point.x, point.y) - point.z)
        offsets.sort(reverse=True)
        stick.location.z += offsets[len(offsets)//12] - .003


def _native_plants(g, group):
    sticks = g.lib.plants("dry_branches_medium_01", "abc")
    grass = g.lib.plants("grass_medium_02", "abcde")
    # A and C have quite different crowns. Omitting the intermediate B
    # avoids 150,876 unique triangles before populating the banks.
    firs = g.lib.plants("fir_sapling", "ac")
    _deadwood(g, group, sticks)
    # Reuse the static tufts. The distribution example in the same file
    # evaluates to over a million triangles before any garden planting.
    rng = Random(7379)
    for run, bed in g.windrows:
        for p in rng.sample(bed, rng.randint(3, 6)):
            origin = p + run*rng.uniform(-.18, .16)
            origin.z = g.plant_height(origin.x, origin.y) - rng.uniform(.032, .086)
            _place(group, rng.choice(grass), origin, rng.random()*tau,
                   rng.uniform(.81, 1.25), rng.uniform(-.39, .36))
    pockets = Batch()
    for i, x, y, angle, scale in ((0, 4.04, 3.91, .18, 1.06),
                                 (1, 4.37, 3.51, -1.15, .81),
                                 (1, -3.72, 1.38, .78, 1.01),
                                 (0, -4.43, -1.17, 2.03, .92),
                                 (0, 6.85, -4.43, 1.94, 1.17),
                                 (1, 7.59, -4.27, -.32, .94),
                                 (1, 6.52, .31, 1.09, 1.16)):
        base = _foot(g, x, y)
        _place(group, firs[i], base-UP*.039, angle, scale, rng.uniform(-.13, .12))
        _drift(g, pockets, base, .027, rng)
    pockets.emit(group, "Young firs  •  Wind pockets", g.snow)


def build(g):
    g.straw = mottled("Dry straw", (.099, .049, .019), (.367, .228, .089), 64)
    g.russet = mottled("Retained winter leaves", (.045, .016, .009), (.29, .137, .042), 39)
    g.needles = _needle_material()
    _native_plants(g, g.group("03  •  Scanned wood, tufts and firs"))
    edge = g.group("04  •  Needles and umbels")
    _near_fir(g, edge)
    _border(g, edge)
    _grove(g, g.group("05  •  Winter wood"))
    _woodland(g, g.group("05b  •  Wooded banks"))
