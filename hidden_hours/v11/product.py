"""V11 Birdfy Feeder Bamboo. The study driver owns lights, camera and timeline."""
from math import cos, exp, pi, sin, tau
from random import Random
from types import SimpleNamespace

import bpy
from mathutils import Vector

from . import bamboo, cabinet, contract, seeds
from .cabinet import circle, rectangle


def _objective(a):
    """Turned parts around +X. The negative X face is the exposed glass surface."""
    at = contract.LENS_TIP
    a.turn("Recessed barrel", "alloy", at, 0,
           ((.00290, .0109), (.00316, .0113), (.00384, .0116), (.0079, .0116),
            (.0089, .0114), (.0089, .0088), (.00484, .0088),
            (.00448, .00904), (.00338, .00904), (.00290, .0093)),
           112, closed=True)
    a.turn("Polished rim", "bezel", at, 0,
           ((.00271, .00930), (.00284, .00950), (.00290, .0095),
            (.00290, .00912), (.00272, .00912)), 112, closed=True)
    a.turn("Inner retaining ring", "pupil", at, 0,
           ((.00182, .00815), (.00225, .00898), (.00446, .00898), (.00446, .00630),
            (.00261, .00630), (.00182, .00665)), 112, closed=True)
    a.turn("Blackened lens seat", "rubber", at, 0,
           ((.00256, .00622), (.00262, .00629), (.00356, .00629),
            (.00356, .00591), (.00266, .00591)), 112, closed=True)
    a.turn("Inner lens coating", "iris", at, 0,
           ((.00378, .0057), (.0042, .0062), (.0047, .0062),
            (.0047, .0031), (.00394, .0031)), 96, closed=True)
    a.rod("Entrance pupil", "pupil", (at[0]+.0052, at[1], at[2]), 0,
          .0009, .0070, n=96)
    # One closed element. Matched radial stations expose any crossing and
    # keep the edge above 0.4 mm thick. The two tiny central caps are flat.
    front, rear = [], []
    for i in range(25):
        radius = max(.00005, .00627*i/24)
        near = .0106 - (.0106**2-radius**2)**.5 if i else 0.
        far = .00355 - .00104*(radius/.00627)**2
        if far-near < .0004:
            raise ValueError("Check optical surface separation")
        front.append((near, radius))
        rear.append((far, radius))
    element = a.turn("Convex objective", "glass", at, 0, front+rear[::-1], 128)
    # Split the cylindrical ground rim from the two polished optical normals.
    for i in range(24*128, 25*128):
        element.data.polygons[i].use_smooth = False
    return element


def _camera(a):
    a.section("04 · Camera and optics")
    # The body fits through the opening. The gasket and border overlap its edges.
    a.panel("Camera cassette", "rubber", (.140, 0, .069),
            (.051, .0498, .0798), .00049, radius=.0093)
    a.panel("Cassette seat", "rubber", (.145, 0, .02255),
            (.037, .033, .0131), .00055)
    a.rod("Threaded antenna base", "alloy", (.153, .014, .112), 2,
          .007, .0044, .00033)
    a.rod("Enclosed antenna", "rubber", (.153, .014, .1575), 2,
          .084, .0036, .0011)
    a.panel("Gasket", "rubber", (.11463, 0, .069),
            (.00074, .054, .084), .00016, radius=.0115,
            holes=[rectangle(.0501, .0801, .0095)])
    a.panel("Satin surround", "bezel", (.11318, 0, .069),
            (.00216, .0525, .082), .00028, radius=.0108,
            holes=[rectangle(.0477, .0773, .0087, n=11)])
    apertures = [circle(.01171, v=-.019, n=80), circle(.00115, .016, -.003),
                 circle(.00179, -.016, -.003), circle(.00052, .016, .0016)]
    a.panel("Piano black inset", "fascia", (.11365, 0, .069),
            (.0017, .04755, .07715), .00012, radius=.0086, holes=apertures)
    a.panel("PIR collar", "fascia", (.11217, 0, .088),
            (.00126, .0385, .0275), .00037, radius=.006)
    a.panel("Smoked motion window", "pir", (.11048, 0, .088),
            (.00212, .0357, .0245), .00087, radius=.0058)
    a.rod("Microphone opening", "pupil", (.11352, .016, .0706),
          0, .00065, .0005, n=28)
    a.rod("Blue operating indicator", "led", (.11340, .016, .066),
          0, .00127, .00108, .00019)
    a.rod("White lamp · unlit", "lamp", (.11346, -.016, .066),
          0, .00143, .00172, .00027)
    mark = bpy.data.curves.new("Installed cover lettering", 'FONT')
    mark.body = "BIRDFY"
    mark.align_x = mark.align_y = 'CENTER'
    mark.size = .0071
    mark.space_character = 1.12
    mark.extrude = .000009
    mark.materials.append(a.palette["mark"])
    obj = a.link("Scorched wordmark", mark, (.114995, 0, .121))
    obj.rotation_euler = (pi/2, 0, -pi/2)
    return _objective(a)


def _rim(points, faces, rng, low, high):
    """A broken wind lip around the front arris, anchored into the lid."""
    origin = len(points)
    count = int((high-low)/.00115)
    for row in range(count+1):
        t = row/count
        y = low+t*(high-low)
        edge = .10+.90*min(1., t*7, (1-t)*9)
        h = edge*(.0038+.00128*sin(123*y)+.00091*cos(375*y)+rng.uniform(-.00048, .00048))
        width = .003+edge*(.012+.004*cos(213*y)+rng.uniform(-.001, .001))
        over = edge*(.0011+.00075*sin(448*y)+rng.uniform(-.00025, .00025))
        # Counter-clockwise in ZX, around +Y. The buried return closes the strip.
        section = ((-.00023, width), (-.00024, .0022), (-.35*h, .00018),
                   (-.28*h, -over*.77), (.09*h, -over), (.63*h, -.24*over),
                   (h, width*.17), (.87*h, width*.42), (.47*h, width*.79))
        n = len(section)
        p = len(points)
        points.extend((.084+x, y, cabinet.LID_Z+z) for z, x in section)
        if row:
            for i in range(n):
                j = (i+1) % n
                faces.append((p+i-n, p+j-n, p+j, p+i))
    faces.extend((tuple(reversed(range(origin, origin+n))), tuple(range(p, p+n))))


def _fern(points, faces, rng, x, y, z, angle, reach):
    """One thin crystal with asymmetric side branches on the support plane."""
    def spur(px, py, theta, length, radius):
        p = len(points)
        dx, dy = cos(theta), sin(theta)
        points.extend(((px-radius*dy, py+radius*dx, z-.000025),
                       (px+radius*dy, py-radius*dx, z-.000025),
                       (px+.18*length*dx, py+.18*length*dy, z+radius*1.1),
                       (px+length*dx, py+length*dy, z+.000018)))
        faces.extend(((p, p+1, p+2), (p+1, p+3, p+2),
                      (p+3, p, p+2), (p, p+3, p+1)))

    radius = rng.uniform(.000115, .000236)
    spur(x, y, angle, reach, radius)
    for i in range(1, 5):
        distance = reach*i*.174
        for side in (-1, 1):
            theta = angle + side*rng.uniform(.72, 1.21)
            span = reach*(1-i*.125)*rng.uniform(.24, .48)
            spur(x+cos(angle)*distance, y+sin(angle)*distance, theta, span, radius*.56)


def _snow(a):
    """Broken wind-scoured deposits. Never alter the analytic gripping radius."""
    a.section("06 · Settled snow")
    points, faces = [], []
    rng = Random(4853)

    def deposit(x, y, z, width, length, height, rings, sides):
        start = len(points)
        phase = rng.uniform(0, tau)
        points.append((x, y, z+height))
        for row in range(1, rings+1):
            fraction = row / rings
            for col in range(sides):
                angle = tau*col/sides
                edge = 1 + .065*sin(5*angle+phase) + .035*sin(11*angle-phase)
                u = edge*fraction*cos(angle)
                v = edge*fraction*sin(angle)
                drift = .9 + .17*sin(4*u-2*v+phase) + .08*cos(14*v+3*u)
                crust = (.53 + .47*exp(-1.6*v*v)) * drift
                h = height*(1-fraction**3)**.69*crust
                h += min(.00032, height*.15)*rng.uniform(-1, 1)
                if row == rings:
                    h = -min(.00018, height*.14)
                points.append((x+width*u, y+length*v, z+h))
                i = start+1+(row-1)*sides+col
                j = start+1+(row-1)*sides+(col+1) % sides
                faces.append((start, i, j) if row == 1 else (i-sides, i, j, j-sides))
        faces.append(list(reversed(range(len(points)-sides, len(points)))))

    roof = cabinet.LID_Z
    deposit(.186, -.033, roof, .071, .108, .010, 26, 120)
    deposit(.124, .055, roof, .029, .040, .0045, 12, 72)
    deposit(.224, -.122, roof, .027, .036, .0056, 12, 72)
    for low, high in ((-.164, -.098), (-.084, -.066), (-.060, .028), (.047, .101)):
        _rim(points, faces, rng, low, high)
    for y, scale in ((-.131, .00094), (-.124, .00049), (.072, .00064)):
        # Small melt beads hang from the wet edge. Keep the centre clear.
        profile = [(h*scale, r*scale) for h, r in
                   ((-2.8, .14), (-2.67, .59), (-2.32, .94), (-1.88, 1.),
                    (-1.35, .89), (-.49, .57), (.12, .46))]
        a.turn("Thaw on the lip", "melt", (.08383, y, roof-.00041), 2, profile, 20)
    for _ in range(125):
        size = rng.uniform(.00055, .003)
        deposit(rng.uniform(.092, .260), rng.uniform(-.160, .100), roof,
                size, size*rng.uniform(.63, 1.6), size*.53, 3, 10)
    for s in (-1, 1):
        for x, length in ((.018, .0083), (.044, .0037), (.072, .0096)):
            spread = rng.uniform(.00157, .0029)
            deposit(x+rng.uniform(-.006, .002), s*.1045+rng.uniform(-.0015, .0015),
                    .013, length, spread, spread*.54, 6, 25)
        for _ in range(25):
            size = rng.uniform(.00027, .0016)
            deposit(rng.uniform(-.009, .080), s*.1045+rng.uniform(-.0027, .0027),
                    .013, size*1.6, size, size*.64, 3, 10)
    first_ice = len(faces)
    for _ in range(87):
        _fern(points, faces, rng, rng.uniform(.089, .106), rng.uniform(-.159, .100),
              roof, rng.uniform(-.95, .95), rng.uniform(.0028, .0076))
    for side in (-1, 1):
        for _ in range(35):
            _fern(points, faces, rng, rng.uniform(-.008, .076), side*.1045+rng.uniform(-.001, .001),
                  .013, rng.uniform(-.54, .54), rng.uniform(.00165, .0041))
    snow = a.mesh("Lid drifts and cheek frost", ("snow", "crust"), (0, 0, 0),
                  points, faces, smooth=True)
    for i in range(first_ice, len(faces)):
        face = snow.data.polygons[i]
        face.material_index = 1
        face.use_smooth = False
    return snow


def _check_fit(p):
    """Measure the unposed, axis-aligned stock before anatomy takes the kernel."""
    def edge(obj, axis, extreme):
        return obj.location[axis] + extreme(v.co[axis] for v in obj.data.vertices)

    def check(key, value, target):
        if abs(value-target) > .000001:
            raise ValueError(f"Bamboo {key} measures {value:g} m, expected {target:g} m")
        p.root[key] = value

    check("rail_top_m", edge(p.rail, 2, max), contract.RAIL_TOP[2])
    check("rail_radius_m", edge(p.rail, 0, max), contract.RAIL_RADIUS)
    check("mesh_top_m", edge(p.deck, 2, max), cabinet.DECK)
    check("apron_front_m", edge(p.lip, 0, min), cabinet.LIP_X)
    check("apron_top_m", edge(p.lip, 2, max), cabinet.LIP_Z)
    check("lens_apex_x_m", edge(p.objective, 0, min), p.lens.x)
    check("lid_top_m", edge(p.roof, 2, max), cabinet.LID_Z)
    nearest = min(abs(v.co.y) for v in p.snow.data.vertices if v.co.z < .25)
    if nearest < .099:
        raise ValueError("Check cheek frost against the landing corridor")
    p.root["cheek_frost_min_y_m"] = nearest
    for i, pane in enumerate(p.panes):
        check(f"pane_{i}_back_m", edge(pane, 0, max), cabinet.PANE_X)
        check(f"pane_{i}_base_m", edge(pane, 2, min), cabinet.PANE_BOTTOM)
    check("pickup_base_m", edge(p.kernel, 2, min), cabinet.DECK)
    for i, span in enumerate(seeds.SIZES["groat"]):
        check("pickup_" + "xyz"[i] + "_m",
              edge(p.kernel, i, max)-edge(p.kernel, i, min), span)
    p.root["lens_front_m"] = tuple(p.lens)
    p.root["pickup_rest_m"] = tuple(p.kernel.location)
    p.root["bin_pieces"] = sum(obj["pieces"] for bank in p.chambers for obj in bank[1:])


def build(ctx):
    """Build once before the environment and anatomy. Only anatomy keys the kernel."""
    a = cabinet.Assembly(ctx.scene, bamboo.materials(ctx))
    rail, lip, deck, roof, door, panes = cabinet.casework(a)
    pole, bracket = cabinet.mounting(a)
    objective = _camera(a)
    kernel, chambers = seeds.populate(a)
    snow = _snow(a)
    product = SimpleNamespace(
        root=a.root, rail=rail, lens=Vector(contract.LENS_TIP), objective=objective,
        deck=deck, deck_z=cabinet.DECK, lip=lip, roof=roof, door=door, panes=panes,
        pole=pole, bracket=bracket, kernel=kernel, chambers=chambers, snow=snow,
    )
    _check_fit(product)
    return product
