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
            (.0089, .0114), (.0089, .0088), (.00338, .0088), (.00290, .0093)),
           112, closed=True)
    a.turn("Polished rim", "bezel", at, 0,
           ((.00271, .00930), (.00284, .00950), (.00310, .0095),
            (.00310, .00912), (.00272, .00912)), 112, closed=True)
    a.turn("Inner retaining ring", "pupil", at, 0,
           ((.00182, .00815), (.00225, .00898), (.0045, .00898), (.0045, .00630),
            (.00261, .00630), (.00182, .00665)), 112, closed=True)
    a.turn("Inner lens coating", "iris", at, 0,
           ((.00378, .0057), (.0042, .0062), (.0047, .0062),
            (.0047, .0031), (.00394, .0031)), 96, closed=True)
    a.rod("Entrance pupil", "pupil", (at[0]+.0052, at[1], at[2]), 0,
          .0009, .0070, n=96)
    # Shallow convex front and back faces. Flat central caps are 0.1 mm across.
    profile = [(0, .00005)]
    for i in range(1, 21):
        radius = .00627*i/20
        profile.append((.0106 - (.0106**2-radius**2)**.5, radius))
    profile.append((.00248, .00627))
    for i in range(15, -1, -1):
        radius = max(.00005, .00627*i/16)
        profile.append((.00355 - .00104*(radius/.00627)**2, radius))
    return a.turn("Convex objective", "glass", at, 0, profile, 112)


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
    for _ in range(125):
        size = rng.uniform(.00055, .003)
        deposit(rng.uniform(.092, .260), rng.uniform(-.160, .100), roof,
                size, size*rng.uniform(.63, 1.6), size*.53, 3, 10)
    for s in (-1, 1):
        for _ in range(25):
            size = rng.uniform(.00027, .0016)
            deposit(rng.uniform(-.009, .080), s*.1045+rng.uniform(-.0027, .0027),
                    .013, size*1.6, size, size*.64, 3, 10)
    return a.mesh("Lid drifts and cheek frost", "snow", (0, 0, 0),
                  points, faces, smooth=True)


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
