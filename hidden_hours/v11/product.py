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


def _lid_snow(a, roof):
    """Seat closed, wind-swept banks in the plane of the opening lid."""
    stock = roof.data.vertices
    front, back = min(v.co.x for v in stock), max(v.co.x for v in stock)
    side = max(v.co.y for v in stock)
    top = max(v.co.z for v in stock)
    points, faces, finishes = [], [], []
    rng = Random(8631)
    footprint = 0.

    def drift(stations):
        # Millimetres in the lid plane. Each station gives Y, setback from
        # the front edge, length downwind and crest height. A shear sweeps
        # the thinning tails towards the hinge without folding the surface.
        nonlocal footprint
        start = len(points)
        cols = max(10, round(max(r[2] for r in stations)/1.8))
        n = cols+3
        for segment, (low, high) in enumerate(zip(stations, stations[1:])):
            steps = max(1, round((high[0]-low[0])/.95))
            for k in range(1 if segment else 0, steps+1):
                y, x, run, h = (u+(v-u)*k/steps for u, v in zip(low, high))
                x = max(1., x+.84*sin(.36*y)+.43*cos(.82*y)+rng.uniform(-.31, .31))
                run *= .98+.088*sin(.21*y)+.054*cos(.67*y)+rng.uniform(-.039, .039)
                base = len(points)
                for col in range(cols+1):
                    u = col/cols
                    px = x+run*u
                    # Packed windward face, long taper and shallow ripples.
                    ridge = 1.44*(1-u)**1.28*(1-(1-u)**11)
                    relief = 1+.08*sin(.36*y-.085*px)+.044*cos(.87*y+.11*px)
                    # Wind cuts channels through the fine lee edge first.
                    scour = max(0., .69*sin(.62*y+.02*px)+.42*cos(.29*y-.15*px))
                    powder = h*relief+min(.28, h*.14)*rng.uniform(-1, 1)
                    z = max(0., ridge*powder-1.6*u*u*scour)-.14
                    points.append((front+px*.001, (y+.19*px)*.001, z*.001))
                # Both toes and the return lie inside the flat stock, clear
                # of the 0.72 mm fillet. Even the thinnest ends are seated.
                for i in (base+cols, base):
                    points.append((*points[i][:2], -.00036))
                if base != start:
                    footprint += (y-prev_y)*(run+prev_run)*.5e-6
                    for i in range(n):
                        j = (i+1) % n
                        face = (base+i-n, base+j-n, base+j, base+i)
                        faces.append(face)
                        mean_z = .25*sum(points[p][2] for p in face)
                        finishes.append(int(mean_z < .0012))
                prev_y, prev_run = y, run
        faces.extend((tuple(reversed(range(start, start+n))), tuple(range(base, base+n))))
        finishes.extend((1, 1))

    # One deep catch on the projecting end. The crest retreats from the
    # front in two places, leaving dark, irregular openings in the low view.
    drift(((-132, 13, 5, 0), (-123, 6, 32, 1.6), (-111, 1, 42, 4.1),
           (-102, 3, 29, 2.8), (-85, 1, 68, 7.5), (-74, 2, 81, 8.6),
           (-61, 8, 63, 6.2), (-47, 21, 41, 2.4), (-31, 5, 65, 4.1),
           (-23, 1, 51, 5.3), (-15, 2, 23, 3.2), (7, 16, 8, 0)))
    drift(((29, 48, 5, 0), (46, 22, 38, 1.9), (57, 6, 42, 2.6),
           (62, 2, 31, 3.8), (76, 1, 21, 2.2), (84, 5, 28, 1.2), (91, 4, 6, 0)))
    drift(((105, 2, 4, 0), (111, 1, 11, 1.5), (116, 4, 21, .9), (123, 9, 3, 0)))
    drift(((-76, 138, 12, 0), (-51, 117, 49, 2.1), (-27, 128, 28, 1.5),
           (8, 104, 57, 4.3), (26, 107, 40, 2.7), (61, 130, 9, 0)))
    if any(min(x-front, back-x, side-abs(y)) < .0008 for x, y, _ in points):
        raise ValueError("Snow crosses the bevel on the rain lid")
    if footprint >= (back-front)*side:
        raise ValueError("Leave half of the lid exposed between the drifts")
    snow = a.mesh("Wind on the lid", ("snow", "crust"), (0, 0, top),
                  points, faces, smooth=True)
    snow.parent = roof
    snow.data.polygons.foreach_set("material_index", finishes)
    snow["crest_m"] = max(p[2] for p in points)
    snow["footprint_upper_m2"] = footprint

    # Flattened beads wet the newly exposed face beside the receding edge.
    for x, y, r in ((4, -124, .52), (2, -57, .41), (4, -54, .82),
                    (9, -49, .33), (3, -9, .61), (3, 54, .39), (4, 89, .47)):
        profile = [(z*r*.001, radius*r*.001) for z, radius in
                   ((-.15, .81), (.03, 1.), (.23, .86), (.38, .55), (.45, .11))]
        bead = a.turn("Thaw on the lid", "melt", (front+x*.001, y*.001, top), 2, profile, 16)
        bead.parent = roof
        bead.scale.x = 1.27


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

    radius = rng.uniform(.000065, .000146)
    spur(x, y, angle, reach, radius)
    for i in range(1, 5):
        distance = reach*i*.174
        for side in (-1, 1):
            theta = angle + side*rng.uniform(.72, 1.21)
            span = reach*(1-i*.125)*rng.uniform(.24, .48)
            spur(x+cos(angle)*distance, y+sin(angle)*distance, theta, span, radius*.56)


def _cheek_drift(points, faces, finishes, side, start, stop, crests):
    """One closed strip in mm. Its top emerges through the wood in torn patches."""
    rng = Random(4853 + 31*side + round(10*start))
    phase = rng.uniform(0, tau)
    centre = side*104.5
    rows, cols = round((stop-start)/.28), 26
    stride = cols+3
    first = len(points)
    edge = []
    for row in range(rows+1):
        x = start + (stop-start)*row/rows
        if 0 < row < rows:
            x += rng.uniform(-.065, .065)
        base = len(points)
        for col in range(cols+1):
            y = .30*(col-cols/2)
            h = -.072
            if 0 < col < cols and 0 < row < rows:
                y += rng.uniform(-.074, .074)
                # All crests feed one surface. Warp the leading edge and
                # sweep both cheeks towards +Y as on the lid, never mirror it.
                u = x + .24*sin(1.7*y+.56*x+phase) + .09*cos(3*y-2*x)
                v = y + .24*sin(.91*x-.43*y+phase) + .10*cos(2.5*x+.68*y)
                load = 0.
                for cx, cy, head, tail, width, weight in crests:
                    dx = u-cx
                    along = dx/(head if dx < 0 else tail)
                    across = (v-cy-.19*dx)/width
                    load += weight*max(0., 1.-along**2-across**2)**1.4
                # Cracks reach bare wood at the thin margins. Keep the
                # powder connected over the deeper, windward shoulders.
                flute = sin(5.7*(y-.19*x)+phase+.8*sin(.7*x+.37*y))
                h += .58*(1.-exp(-load)) + min(1., 5*load)*(
                    .042*flute + rng.uniform(-.054, .054))
                if 0 < h < .105 and abs(y) < 2.6 and start+.6 < x < stop-2.1:
                    edge.append((x*.001, (centre+y)*.001))
            points.append((x*.001, (centre+y)*.001, (13+h)*.001))
        # Return under the flat cheek, entirely below the lowest trough.
        for i in (base+cols, base):
            points.append((*points[i][:2], .01279))
        if row:
            for i in range(base, base+stride):
                j = i+1 if i+1 < base+stride else base
                face = (i-stride, i, j, j-stride)
                faces.append(face)
                # Mean relief below 0.14 mm exposes the pressed finish.
                finishes.append(int(sum(points[k][2] for k in face) < 4*.01314))

    # Cap the hidden ends without triangulating a row of collinear points.
    for ring, step in ((first, 1), (base, -1)):
        middle = len(points)
        points.append((points[ring][0], centre*.001, .01286))
        for i in range(stride):
            faces.append((middle, ring+i, ring+(i+step) % stride))
            finishes.append(1)
    return rng.sample(edge, min(len(edge), round((stop-start)*.42)))


def _snow(a, roof):
    """Broken wind-scoured deposits. Never alter the analytic gripping radius."""
    a.section("06 · Settled snow")
    _lid_snow(a, roof)
    points, faces, finishes, sites = [], [], [], []
    # X, offset along world Y, windward and lee runs, half-width (mm), load.
    # Leave the lip shoulder at X 22–32 visible between the two catches.
    for side, front, rear in (
            (-1, ((-7.5, -1.5, 1.1, 6.2, .88, .53), (-4., -.65, 1.3, 8.6, 1.4, .78),
                  (.8, -1.1, 1.7, 9.2, 1.52, 1.), (4.3, .61, 1.5, 7.5, 1.2, .62),
                  (9.1, -.53, 1.8, 9.4, 1.42, 1.16), (12.9, -1.6, 1., 5.9, .71, .47)),
             ((35.9, .33, 1.2, 8.1, 1.25, .66), (38.2, -1.6, 1.5, 12.6, 1.44, 1.31),
              (45.3, -.48, 1.2, 6.2, .8, .47), (55.7, .81, .9, 4.7, .8, .45),
              (62.4, -.52, 2., 11.6, 1.58, 1.12), (67.8, -1.5, 1.8, 10., 1.06, .72))),
            (1, ((-6.1, .31, .9, 5.3, .71, .4), (-2.4, -1.3, 1.9, 10.1, 1.14, .92),
                 (3.4, .23, 1.6, 6.1, 1.66, 1.36), (11.8, -1.2, 1.1, 7.4, .9, .71)),
             ((36.3, -1.7, 1.6, 13., 1.39, .87), (41.9, .19, 1.55, 8.3, 1.27, .74),
              (49.3, -.97, 1., 7., .83, .61), (61.2, -.84, 1.7, 10.3, 1.73, 1.04),
              (67.1, .68, 1.1, 6.5, 1., .49), (72.6, -1.5, .94, 6., .83, .62)))):
        sites.extend(_cheek_drift(points, faces, finishes, side, -10.6, 20.8, front))
        sites.extend(_cheek_drift(points, faces, finishes, side, 33.6, 80.8, rear))
    first_ice = len(faces)
    rng = Random(4853)
    for x, y in sites:
        _fern(points, faces, rng, x, y, .013, rng.uniform(-.37, .75), rng.uniform(.00076, .0017))
    if any(not .100 <= abs(y) <= .109 or not -.011 < x < .081 or .022 <= x <= .032
           for x, y, _ in points):
        raise ValueError("Check cheek frost against the bevel, ends and lip joint")
    snow = a.mesh("Cheek frost", ("snow", "crust"), (0, 0, 0),
                  points, faces, smooth=True)
    snow.data.polygons.foreach_set("material_index", finishes+[1]*(len(faces)-first_ice))
    for i in range(first_ice, len(faces)):
        snow.data.polygons[i].use_smooth = False
    snow["cheek_crest_m"] = max(p[2] for p in points)-.013
    snow["edge_crystals"] = len(sites)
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
    # Measure the stock attributes on both sides of each part before bevels.
    # A missing layer would expose the dark core over the entire face.
    stock = {obj.name: obj for obj in p.root.children if obj.type == 'MESH'
             and bamboo.PLY in obj.data.attributes}
    for label, axis, thickness in (
            ("Right return", 1, .011), ("Left dowel cheek", 1, .011),
            ("Right dowel cheek", 1, .011), ("Tray lip", 0, .010),
            ("Pivoting camera cover", 0, .010)):
        if label not in stock:
            raise ValueError(f"Missing laminate coordinates on {label}")
        board = stock[label].data
        layers = board.attributes[bamboo.PLY].data
        depths = [point.vector[2] for point in layers]
        if (board["thickness_axis"] != axis or abs(max(depths)+min(depths)) > .000001
                or any(abs(z-v.co[axis]) > .000001
                       for v, z in zip(board.vertices, depths, strict=True))):
            raise ValueError(f"Check the lamination axis on {label}")
        skin = (max(depths)-min(depths)-board["core_m"])/2
        check(label+" skin_m", skin, (thickness-bamboo.CORE)/2)
    for side in ("Left", "Right"):
        cheek = stock[side+" dowel cheek"]
        check(side+" socket_gap_m", cheek["socket_clearance_m"],
              (contract.RAIL_RADIUS+.00004)*cos(pi/cheek["socket_flats"])-contract.RAIL_RADIUS)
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
    snow = _snow(a, roof)
    product = SimpleNamespace(
        root=a.root, rail=rail, lens=Vector(contract.LENS_TIP), objective=objective,
        deck=deck, deck_z=cabinet.DECK, lip=lip, roof=roof, door=door, panes=panes,
        pole=pole, bracket=bracket, kernel=kernel, chambers=chambers, snow=snow,
    )
    _check_fit(product)
    return product
