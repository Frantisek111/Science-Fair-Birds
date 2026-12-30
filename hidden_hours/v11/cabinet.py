"""Editable cut stock, joinery, feed deck and post for the standard Bamboo."""
from math import cos, hypot, pi, sin, tau

import bpy
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from . import bamboo, contract


DECK = .004
LIP_X = .022
LIP_Z = .011
LID_Z = .296
PANE_X = .119                  # Inside surface
PANE_BOTTOM = .020
BIN_EDGES = (.043, .096)       # Absolute distance to centre line


def _xyz(axis, t, u, v):
    """Local U,V form a right-handed basis around the extrusion axis."""
    return ((t, u, v), (v, t, u), (u, v, t))[axis]


def circle(r, u=0, v=0, n=32):
    return [(u + r*cos(i*tau/n), v + r*sin(i*tau/n)) for i in range(n)]


def rectangle(w, h, r=0, u=0, v=0, n=6):
    corners = ((1, 1), (-1, 1), (-1, -1), (1, -1))
    if not r:
        return [(u + a*w/2, v + b*h/2) for a, b in corners]
    if not 0 < r < min(w, h)/2:
        raise ValueError("Corner radius must leave a straight edge")
    points = []
    for k, (a, b) in enumerate(corners):
        for i in range(n + 1):
            angle = (k + i/n)*pi/2
            points.append((u + a*(w/2-r) + r*cos(angle), v + b*(h/2-r) + r*sin(angle)))
    return points


def _edges(loop):
    return zip(loop, loop[1:] + loop[:1])


def _area(loop):
    return .5 * sum(a*d - b*c for (a, b), (c, d) in _edges(loop))


def _inside(x, y, loop):
    return sum((b > y) != (d > y) and x < a + (c-a)*(y-b)/(d-b)
               for (a, b), (c, d) in _edges(loop)) % 2


def _cut(outer, holes):
    """Triangulate the constrained outlines and keep the stock between cuts."""
    if not holes:
        return outer, [list(range(len(outer)))]
    points, constraints = [], []
    for outline in [outer, *holes]:
        start = len(points)
        points.extend(Vector(p) for p in outline)
        constraints.extend(_edges(list(range(start, len(points)))))
    points, _, triangles, *_ = delaunay_2d_cdt(points, constraints, [], 1, 1e-8, False)
    caps, area = [], 0
    for tri in triangles:
        poly = [points[i] for i in tri]
        x, y = sum(poly, Vector((0, 0))) / len(poly)
        if not _inside(x, y, outer) or any(_inside(x, y, hole) for hole in holes):
            continue
        signed = _area(poly)
        caps.append(tri if signed > 0 else tri[::-1])
        area += abs(signed)
    expected = _area(outer) - sum(abs(_area(hole)) for hole in holes)
    if not caps or abs(area - expected) > max(1e-11, expected * 2e-5):
        raise ValueError(f"Unresolved section cut: {area:g} m² vs {expected:g} m²")
    return points, caps


def _extrude(axis, depth, outer, holes):
    return _solid(axis, depth, *_cut(outer, holes))


def _solid(axis, depth, points, caps):
    """Mirror an oriented cap and close only its unmatched boundary edges."""
    count = len(points)
    verts = [_xyz(axis, t, u, v) for t in (-depth/2, depth/2) for u, v in points]
    faces, rim = [], set()
    for cap in caps:
        faces.extend((cap[::-1], [i + count for i in cap]))
        for i, j in _edges(cap):
            if (j, i) in rim:
                rim.remove((j, i))
            else:
                rim.add((i, j))
    faces.extend((i, j, j+count, i+count) for i, j in sorted(rim))
    return verts, faces


def _loft(axis, profile, n, closed):
    # A section travels from the lower to upper end on its *outside*.
    # Closing the profile via a smaller radius makes a true bore.
    verts = [_xyz(axis, t, u, v) for t, r in profile for u, v in circle(r, n=n)]
    faces = []
    for k in range(len(profile) if closed else len(profile)-1):
        low, high = n*k, n*((k+1) % len(profile))
        for i in range(n):
            j = (i+1) % n
            faces.append((low+i, low+j, high+j, high+i))
    if not closed:
        faces.extend((list(reversed(range(n))), list(range(len(verts)-n, len(verts)))))
    return verts, faces


class Assembly:
    """All parts use local mesh coordinates and the same identity parent."""

    def __init__(self, scene, palette):
        self.palette = palette
        self.collection = bpy.data.collections.new("Birdfy | Bamboo")
        scene.collection.children.link(self.collection)
        self.group = self.collection
        self.root = bpy.data.objects.new("Bamboo | Grip origin", None)
        self.root.empty_display_size = .02
        self.collection.objects.link(self.root)

    def section(self, name):
        self.group = bpy.data.collections.new("Bamboo | " + name)
        self.collection.children.link(self.group)

    def link(self, name, data, at):
        obj = bpy.data.objects.new(name, data)
        self.group.objects.link(obj)
        obj.parent = self.root
        obj.location = at
        return obj

    def mesh(self, name, material, at, verts, faces, *, bevel=0, grain=None,
             radius=None, smooth=False, through=None):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts, [], faces, shade_flat=not smooth)
        mesh.update()
        finishes = (material,) if isinstance(material, str) else material
        for key in finishes:
            mesh.materials.append(self.palette[key])
        if grain is not None:
            stock = f"{name} {at}"
            end = "blackcut" if material == "blackwood" else "cut"
            if through is not None:
                bamboo.layup(mesh, grain, through, stock)
                end = "plycut"
            elif material == "rail":
                end = "railcut"
            mesh.materials.append(self.palette[end])
            bamboo.grain_uv(mesh, grain, stock, radius)
        obj = self.link(name, mesh, at)
        if bevel:
            fillet = obj.modifiers.new("Edge radius", 'BEVEL')
            fillet.limit_method = 'ANGLE'
            fillet.width = bevel
            fillet.segments = 4
            fillet.harden_normals = True
        return obj

    def panel(self, name, mat, at, size, bevel=.0004, *, axis=0, radius=0,
              holes=(), grain=None, through=None):
        """Section outlines are local YZ for X, ZX for Y and XY for Z."""
        rect = rectangle(size[(axis+1) % 3], size[(axis+2) % 3], radius)
        v, f = _extrude(axis, size[axis], rect, holes)
        return self.mesh(name, mat, at, v, f, bevel=bevel, grain=grain, through=through)

    def turn(self, name, mat, at, axis, profile, n=48, *, closed=False, bevel=0,
             grain=None):
        verts, faces = _loft(axis, profile, n, closed)
        radius = profile[0][1] if grain is not None else None
        obj = self.mesh(name, mat, at, verts, faces, bevel=bevel, grain=grain,
                        radius=radius, smooth=True)
        if not closed:
            obj.data.polygons[-1].use_smooth = False
            obj.data.polygons[-2].use_smooth = False
        return obj

    def rod(self, name, mat, at, axis, length, radius, bevel=0, n=40):
        return self.turn(name, mat, at, axis, [(-length/2, radius), (length/2, radius)],
                         n, bevel=bevel)


def _screw(a, at, axis, side, r=.0027, finish="steel", depth=.006):
    """Recessed driver opening with a floor and a small turned rim."""
    notch = [(-1, -3), (1, -3), (1, -1), (3, -1), (3, 1), (1, 1),
             (1, 3), (-1, 3), (-1, 1), (-3, 1), (-3, -1), (-1, -1)]
    cross = [(u*r*.2, v*r*.2) for u, v in notch]
    verts, faces = _extrude(axis, r*.29, circle(r), [cross])
    seat = list(at)
    seat[axis] -= side*r*.215
    a.rod("Drive recess", "alloy", seat, axis, r*.15, r*.91)
    seat[axis] -= side*depth/2
    a.rod("Screw shank", finish, seat, axis, depth, r*.56, n=20)
    a.mesh("Cross head", finish, at, verts, faces, bevel=r*.042)


def _grate(a):
    """Two crimp layers sharing one mesh. Upper centre wire supports the kernel."""
    verts, faces = [], []
    wire = .00022
    for axis, length, first, last in ((0, .228, -78, 78), (1, .200, -89, 89)):
        half = length/2
        tube, quads = _loft(axis, ((-half, wire), (half, wire)), 12, False)
        for i in range(first, last+1):
            x, y = (.145, i*.00126) if axis == 0 else (.145+i*.00126, 0)
            z = DECK - wire*(1 + 2*axis)
            start = len(verts)
            verts.extend((x+u, y+v, z+w) for u, v, w in tube)
            faces.extend(tuple(start+j for j in face) for face in quads)
    deck = a.mesh("Removable wire floor", "mesh", (0, 0, 0), verts, faces, smooth=True)
    deck["top_m"] = DECK
    for s in (-1, 1):
        a.panel("Mesh bearer", "paint", (.145, s*.097, .0021),
                (.226, .004, .002), .00018)
    return deck


def _apron(a):
    """Local wear on the upper front arris, away from the contact dowel."""
    height = LIP_Z+.024
    ring = rectangle(height, .010, .00058)
    cuts = [(-.099, 0.)]
    for y, span, chip in ((-.0771, .0031, .00032), (-.0432, .0011, .00046),
                          (-.0133, .0036, .00058), (.0031, .0019, .00017),
                          (.0538, .0011, .00035), (.0871, .0023, .00028)):
        cuts.extend((y+span*t, chip*d) for t, d in
                    ((-.56, 0), (-.28, .58), (.13, 1.), (.20, .36), (.56, 0)))
    cuts.append((.099, 0.))
    verts, faces = [], []
    n = len(ring)
    for y, chip in cuts:
        p = len(verts)
        for i, (z, x) in enumerate(ring):
            if i >= 3*n//4:
                # The last quadrant joins the front plane to the top surface.
                t = (i-3*n//4)/(n//4-1)
                x += chip*t
                z -= chip*(1-t)*.81
            verts.append((x, y, z))
            if p:
                j = (i+1) % n
                faces.append((p+i-n, p+j-n, p+j, p+i))
    faces.extend((tuple(reversed(range(n))), tuple(range(p, p+n))))
    lip = a.mesh("Tray lip", "apron", (LIP_X+.005, 0, (LIP_Z-.024)/2),
                 verts, faces, grain=1, through=0, smooth=True)
    for face in lip.data.polygons:
        if face.index >= len(faces)-2 or face.index % (n//4) == n//4-1:
            face.use_smooth = False
    return lip


def _cheek_stock(bore, sides):
    """Keep the triangulation on the flat, behind the moving bevel edges."""
    # Local ZX. Expand each cut and inset the rectangle for the triangulation
    # only. The actual outline and each drilled wall keep their original size.
    def profile(margin):
        return (rectangle(.037-2*margin, .098-2*margin),
                circle(bore+margin, .0055-contract.RAIL_RADIUS, -.035, sides),
                circle(.0019+margin, -.0005, -.022),
                circle(.0030+margin, -.0005, -.008))

    guides = profile(.0012)
    points, caps = _cut(guides[0], guides[1:])
    count = len(points)

    def index(p):
        # The triangulator may reorder vertices. No constraints should split.
        xy = Vector(p)
        i = min(range(count), key=lambda k: (points[k]-xy).length_squared)
        if (points[i]-xy).length > 1e-7:
            raise ValueError("Missing support vertex on a dowel cheek")
        return i

    for outline, (guide, rim) in enumerate(zip(guides, profile(0), strict=True)):
        inner = [index(p) for p in guide]
        start = len(points)
        points.extend(rim)
        for i, current in enumerate(inner):
            j = (i+1) % len(inner)
            # Outside runs counterclockwise, holes clockwise. Both share
            # their guide edge in reverse with the fixed field triangles.
            quad = [start+i, start+j, inner[j], current]
            caps.append(quad[::-1] if outline else quad)
    if len(points) != 2*count or any(_area([points[i] for i in f]) <= 0 for f in caps):
        raise ValueError("Check cheek support rings and cap winding")
    return _solid(1, .011, points, caps)


def _socket(cheek, radius, sides):
    """Keep the original through-bore. Only its drilled wall takes the cut finish."""
    mesh = cheek.data
    x, _, z = cheek.location

    # Inspect the actual stock before beveling, including both Y faces.
    for axis, half in enumerate((.049, .0055, .0185)):
        coords = [v.co[axis] for v in mesh.vertices]
        if abs(min(coords)+half) > 1e-7 or abs(max(coords)-half) > 1e-7:
            raise ValueError(f"Check stock dimensions on {cheek.name}")
    edges = {(i, j) for f in mesh.polygons for i, j in _edges(tuple(f.vertices))}
    if len(edges) != len(mesh.loops) or any((j, i) not in edges for i, j in edges):
        raise ValueError(f"Open or overlapping stock on {cheek.name}")
    for sign in (-1, 1):
        cap = [f for f in mesh.polygons if abs(f.center.y-sign*.0055) < 1e-7]
        if not cap or any(sign*f.normal.y < .99999 or f.material_index != 0 for f in cap):
            raise ValueError(f"Check grain and winding on {cheek.name} face {sign:+d}")

    def radial(p):
        return hypot(x+p.x, z+p.z+contract.RAIL_RADIUS)

    walls = [f for f in mesh.polygons if abs(f.normal.y) < .001
             and all(abs(radial(mesh.vertices[i].co)-radius) < 1e-7 for i in f.vertices)]
    if len(walls) != sides:
        raise ValueError(f"Check the drilled faces on {cheek.name}")
    for wall in walls:
        wall.material_index = 1
        wall.use_smooth = True
    # Compare against a full cylinder, including the flats between vertices.
    clearance = min(radial(f.center) for f in walls)-contract.RAIL_RADIUS
    if clearance <= 0:
        raise ValueError(f"Socket on {cheek.name} intersects the perch")
    cheek["socket_flats"] = len(walls)
    cheek["socket_clearance_m"] = clearance


def _landing(a):
    a.section("01 · Dowel and removable deck")
    r = contract.RAIL_RADIUS
    rail = a.turn("Landing rail", "rail", (0, 0, -r), 1,
                  ((-.1098, r), (.1098, r)), 192, grain=1, bevel=.00018)
    rail["radius_m"] = r
    rail["useful_half_span_m"] = .095
    rail["contact_top"] = contract.RAIL_TOP
    lip = _apron(a)
    bore, sides = r+.00004, 64
    verts, faces = _cheek_stock(bore, sides)
    for s, hand in ((1, "Left"), (-1, "Right")):
        cheek = a.mesh(hand + " dowel cheek", "ply", (.035, s*.1045, -.0055),
                       verts, faces, bevel=.00044, grain=0, through=1)
        _socket(cheek, bore, sides)
        _screw(a, (.027, s*.10975, -.006), 1, s, finish="alloy", depth=.016)
    return rail, lip, _grate(a)


_HINGE_Y = .1084
_HINGE_Z = .2835
_BARREL = .00159


def _hinge_stock(a, name, material, at, size, bevel, *, lid=False, holes=()):
    """Cut the same open seat along X in the lid, return and rear wall."""
    # Keep the original local centres. The grain registration uses the name
    # and centre, and the lid also carries its own snow and meltwater.
    depth, width, height = size
    section = rectangle(width, height)
    sign = 1 if lid else -1
    z = _HINGE_Z+sign*_BARREL-at[2]
    # The slope leaves room for both fillets. The flat beyond it bears on
    # the barrel crown at Y 108.4 mm, well inside the outside roundover.
    seat = [(.1059-at[1], -sign*height/2), (.1071-at[1], z), (width/2, z)]
    if lid:
        section[-1:] = seat                 # Lower +Y corner
    else:
        section[:1] = reversed(seat)        # Upper +Y corner
    verts, faces = _extrude(0, depth, section, holes)
    return a.mesh(name, material, at, verts, faces, bevel=bevel, grain=0 if lid else 2)


def _hinge(a):
    """Closed joint. The two outer knuckles locate the pin in its bore."""
    half, bore, pin = .01855/2, .00075, .00069
    # Matching facet angles keep the contact rings concentric with the pin.
    sides = 64
    for i in range(9):
        profile = [(-half, _BARREL-.00012), (-half+.000035, _BARREL-.000035),
                   (-half+.00012, _BARREL), (half-.00012, _BARREL),
                   (half-.000035, _BARREL-.000035), (half, _BARREL-.00012),
                   (half, bore+.00006), (half-.00006, bore)]
        if i in (0, 8):
            # A narrow swage seats the shaft without coincident tube walls.
            profile.extend(((.00028, bore), (0., pin), (-.00028, bore)))
        profile.extend(((-half+.00006, bore), (-half, bore+.00006)))
        part = a.turn("Lid knuckle", "alloy", (.100+i*.019, _HINGE_Y, _HINGE_Z),
                      0, profile, sides, closed=True)
        # Keep the two annular end faces planar up to the eased rims.
        for row in (5, len(profile)-1):
            for j in range(sides):
                part.data.polygons[row*sides+j].use_smooth = False
    a.rod("Hinge pin", "steel", (.176, _HINGE_Y, _HINGE_Z), 0, .174, pin, .00008, n=sides)

    # Pull in only the +Y edge, from 107 to 105 mm. The centre opening and
    # the other three edges stay fixed. A continuous 7 mm strip remains.
    verts, faces = _extrude(2, .001, rectangle(.152, .212, v=-.001),
                            [rectangle(.136, .196, .003)])
    a.mesh("Weather seal", "rubber", (.190, 0, _HINGE_Z), verts, faces, bevel=.00012)


def casework(a):
    rail, lip, deck = _landing(a)
    a.section("02 · Bins and side-opening roof")
    port = circle(.005, .026, .112)
    _hinge_stock(a, "Rear wall · cable access", "board", (.2635, 0, .1295),
                 (.011, .220, .307), .00045, holes=[port])
    a.turn("Cable grommet", "rubber", (.269, .026, .2415), 0,
           ((-.002, .00495), (0, .0062), (.0008, .0062),
            (.0008, .0037), (-.002, .0037)), closed=True)
    roof = _hinge_stock(a, "Side-opening rain lid", "blackwood", (.1765, -.030, LID_Z-.006),
                        (.185, .280, .012), .00072, lid=True)
    _hinge(a)

    panels = []
    for s, hand in ((1, "Left"), (-1, "Right")):
        if s > 0:
            _hinge_stock(a, hand + " return", "blackwood", (.171, s*.1045, .1295),
                         (.174, .011, .307), .00052)
        else:
            a.panel(hand + " return", "ply", (.171, s*.1045, .1295),
                    (.174, .011, .307), .00052, grain=2, through=1)
        a.panel(hand + " camera partition", "board", (.1915, s*.038, .148),
                (.133, .004, .270), .00029, grain=2)
        for y in (.0415, .0975):
            # Opposed beads flank a 3.2 mm slot. The clear face sits in the slot.
            for x in (.1139, .1211):
                a.panel(hand + " window bead", "board", (x, y*s, .1515),
                        (.004, .003, .263), .00020, grain=2)
            a.panel(hand + " slide stop", "board", (.1175, y*s, .0188),
                    (.0112, .003, .0024), .00017, grain=1)
        height = .282 - PANE_BOTTOM
        slide = a.panel(hand + " acrylic slide", "acrylic",
                        (PANE_X-.0015, s*sum(BIN_EDGES)/2, PANE_BOTTOM+height/2),
                        (.003, .0558, height), .00049)
        bamboo.slide_uv(slide.data, s)
        panels.append(slide)

    door = a.panel("Pivoting camera cover", "ply", (.120, 0, .148),
                   (.010, .080, .270), .00045, grain=2, through=0,
                   holes=[rectangle(.0504, .0804, .0096, v=-.079, n=12)])
    a.panel("Camera well floor", "board", (.1915, 0, .0145),
            (.133, .072, .003), .00022, grain=0)
    a.panel("Compartment top", "board", (.1915, 0, .281),
            (.133, .072, .004), .00022, grain=0)
    for s in (-1, 1):
        a.panel("Pivot strap", "bronze", (.124, s*.0405, .017),
                (.012, .001, .0045), .00012)
        a.rod("Cover pivot", "bronze", (.121, s*.040, .017), 1, .002, .0017, .00009)
        a.panel("Keeper", "bronze", (.126, s*.024, .274), (.002, .012, .008), .00027)
        _screw(a, (.12735, s*.024, .274), 0, 1, .00165, "bronze")
    return rail, lip, deck, roof, door, tuple(panels)


def _clip(a, x, y, z):
    """A bent band passes through two vertical slots and around the actual pole."""
    r = .01625
    half = .00021
    angles = [pi*(i/48-.5) for i in range(49)]
    arc = [((r+half)*cos(t), (r+half)*sin(t)) for t in angles]
    arc += [((r-half)*cos(t), (r-half)*sin(t)) for t in reversed(angles)]
    v, f = _extrude(2, .009, arc, ())
    a.mesh("Clip · curved back", "steel", (x, y, z), v, f, bevel=.000065)
    a.panel("Clip · bridge", "steel", (x-.027, y, z),
            (2*half, 2*r+2*half, .009), .000065)
    slots = [rectangle(.0052, .00085, .0003, v=.0023*i, n=3)
             for i in range(-4, 5)]
    for s in (-1, 1):
        a.panel("Clip · pierced strap", "steel", (x-.0135, y+s*r, z),
                (.027, 2*half, .009), .000045, axis=1, holes=slots)
    a.rod("Clip · tightening barrel", "steel", (x-.002, y-.01965, z),
          0, .013, .00365, .00032)
    a.rod("Clip · spindle", "alloy", (x+.0065, y-.01965, z), 0, .0045, .002)
    a.panel("Clip · wing", "steel", (x+.012, y-.01965, z),
            (.008, .00115, .010), .00018, axis=1, radius=.0011)


def mounting(a):
    a.section("03 · Rear hook and pole")
    x, y, _ = contract.SUPPORT
    z = .145
    holes = [circle(.00185, s*.036, t*.057, 20) for s in (-1, 1) for t in (-1, 1)]
    a.panel("Fixed back receiver", "paint", (.2705, 0, z),
            (.003, .098, .124), .00028, radius=.005, holes=holes)
    for s in (-1, 1):
        for t in (-1, 1):
            _screw(a, (.27232, s*.036, z+t*.057), 0, 1, .003, "alloy")
    a.panel("Hook · crown", "paint", (.276, 0, z+.0515), (.008, .090, .003), .00039)
    a.panel("Hook · fold", "paint", (.2785, 0, z+.043), (.003, .090, .014), .00039)
    holes = [circle(.0031, s*.038, t*.036) for s in (-1, 1) for t in (-1, 1)]
    holes += [rectangle(.004, .056, .00185, s*.01625) for s in (-1, 1)]
    plate = a.panel("Slotted hanging plate", "paint", (.275, 0, z),
                    (.0025, .100, .100), .00022, radius=.004, holes=holes)
    for s in (-1, 1):
        a.panel("Folded hinge return", "paint", (.2795, s*.049, z-.009),
                (.0065, .002, .082), .00031)
        a.panel("Saddle", "rubber", (.280125, 0, z+s*.018),
                (.00775, .022, .013), .00041)
        _clip(a, x, y, z+s*.018)

    ground = contract.GROUND
    post = a.turn("Rear support", "paint", (x, y, 0), 2,
                  ((ground-.105, .0008), (ground-.044, .016), (.257, .016)), 72)
    a.rod("Pole cap", "rubber", (x, y, .259), 2, .004, .01645, .001)
    return post, plate
