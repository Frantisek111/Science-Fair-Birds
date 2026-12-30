"""Editable handset and notebook hardware. All modelling dimensions are metres."""
from math import asin, cos, pi, sin
from types import SimpleNamespace

import bpy

from . import interaction as contact
from .cabinet import _extrude, _loft, circle, rectangle


GLASS = .00045
PIXEL_Z = -.00065
LID_RADIUS = .003
CAP_ROOF = .00085
LINK_SPAN = .008
LINK_DEPTH = .0005
STROKES = ("N", "T", "Enter")
CABLE_ENTRY = (.390, .318)
RIM_HEIGHT = .00036


class Parts:
    """Keep local dimensions on the mesh. Moving surfaces have unit-scale parents."""

    def __init__(self, scene, materials):
        self.materials = materials
        self.collection = bpy.data.collections.new("Observation desk")
        scene.collection.children.link(self.collection)
        self.group = self.collection
        self.root = self.empty(None, "Desk | Surface datum")

    def section(self, name):
        self.group = bpy.data.collections.new("Desk | " + name)
        self.collection.children.link(self.group)

    def link(self, parent, name, data, at):
        obj = bpy.data.objects.new(name, data)
        self.group.objects.link(obj)
        obj.parent = parent
        obj.location = at
        return obj

    def empty(self, parent, name, at=(0., 0., 0.)):
        obj = self.link(parent, name, None, at)
        obj.empty_display_size = .006
        return obj

    def mesh(self, parent, name, finish, at, verts, faces, edge=0., smooth=False):
        data = bpy.data.meshes.new(name)
        data.from_pydata(verts, [], faces, shade_flat=not smooth)
        data.update()
        data.materials.append(self.materials[finish])
        obj = self.link(parent, name, data, at)
        if edge:
            fillet = obj.modifiers.new("Edge break", "BEVEL")
            fillet.limit_method = 'ANGLE'
            fillet.width = edge
            fillet.segments = 4
            fillet.harden_normals = True
        return obj

    def plate(self, parent, name, finish, at, size, radius=0., edge=0.,
              *, holes=(), axis=2, outline=None):
        if outline is None:
            outline = rectangle(size[(axis+1) % 3], size[(axis+2) % 3], radius, n=10)
        verts, faces = _extrude(axis, size[axis], outline, holes)
        return self.mesh(parent, name, finish, at, verts, faces, edge)

    def turn(self, parent, name, finish, at, profile, *, axis=2, n=48, closed=False):
        verts, faces = _loft(axis, profile, n, closed)
        obj = self.mesh(parent, name, finish, at, verts, faces, smooth=True)
        if not closed:
            for i in (-1, -2):
                obj.data.polygons[i].use_smooth = False
        return obj

    def cord(self, parent, name, finish, points, radius, *, tangents=None):
        curve = bpy.data.curves.new(name, 'CURVE')
        curve.dimensions = '3D'
        curve.bevel_depth = radius
        curve.bevel_resolution = 4
        curve.resolution_u = 16
        curve.use_fill_caps = True
        path = curve.splines.new('BEZIER')
        path.bezier_points.add(len(points)-1)
        for i, (knot, point) in enumerate(zip(path.bezier_points, points)):
            knot.co = point
            if tangents is None:
                knot.handle_left_type = knot.handle_right_type = 'AUTO'
            else:
                knot.handle_left_type = knot.handle_right_type = 'FREE'
                knot.handle_left = tuple(v-d for v, d in zip(point, tangents[i]))
                knot.handle_right = tuple(v+d for v, d in zip(point, tangents[i]))
        curve.materials.append(self.materials[finish])
        return self.link(parent, name, curve, (0, 0, 0))


def _display(a, anchor, size, radius, active, corners, camera_y, phone):
    """The anchor sits on the air interface. The ink opening follows the pixels."""
    w, h = size
    r = .00105 if phone else .00136
    sensor = circle(r, 0., camera_y)
    window = rectangle(*active, corners, n=12)
    a.plate(anchor, "Carbon mask", "frit", (0, 0, -.000484),
            (w-.00024, h-.00024, .000048), radius-.00012, holes=[window, sensor])
    a.plate(anchor, "Panel backplane", "frit", (0, 0, -.001),
            (w, h, .00032), radius)
    glass = a.plate(anchor, "Bonded cover glass", "glass", (0, 0, -GLASS/2),
                    (w, h, GLASS), radius, .000105)
    a.turn(anchor, "Camera entrance", "optics", (0, camera_y, 0),
           ((-.00084, r), (-.00062, r), (-.00055, .81*r)))
    a.turn(anchor, "Camera pupil", "black", (0, camera_y, 0),
           ((-.00056, .57*r), (-.00054, .53*r)))
    anchor["active_m"] = list(active)
    anchor["radius_m"] = corners
    anchor["emitter_z_m"] = PIXEL_Z
    return glass


def _back(a, case):
    # A recessed dual camera leaves the back plane free for the middle pad.
    width, length, _ = contact.PHONE_SIZE
    y = .0555
    opening = rectangle(.050, .016, .0076, v=y, n=12)
    back = a.plate(case, "Flat protector", "case", (0, 0, -.0045),
                   (width, length, .001), contact.PHONE_RADIUS, .00026, holes=[opening])
    a.plate(case, "Camera island", "frit", (0, y, -.00418),
            (.0499, .0159, .00036), .00755, .00007)
    for x in (-.016, -.0015):
        a.turn(case, "Rear optical mount", "edge", (x, y, 0),
               ((-.00496, .0057), (-.00484, .0061), (-.00436, .0061),
                (-.00436, .0051), (-.00496, .00528)), closed=True)
        a.turn(case, "Rear camera", "optics", (x, y, 0),
               ((-.00486, .00495), (-.00477, .00516), (-.00436, .00516)))
        a.turn(case, "Rear aperture", "black", (x, y, 0),
               ((-.00488, .0025), (-.00485, .0026)))
    a.turn(case, "Flash diffuser", "paper", (.016, y, 0),
           ((-.00458, .0023), (-.00436, .0024)))
    return back


def _phone_ports(a, case):
    # Break the straight run between the lower corner arcs for the pierced insert.
    w, h, _ = contact.PHONE_SIZE
    y = -h/2
    boundary = rectangle(w, h, contact.PHONE_RADIUS, n=10)
    boundary[33:33] = [(-.0245, y), (-.0245, y+.002), (.0245, y+.002), (.0245, y)]
    band = a.plate(case, "Handset rails", "case", (0, 0, -.00013),
                   (w, h, .00774), edge=.00014, outline=boundary)
    # The Y-normal section is ordered Z, X.
    cuts = [rectangle(.00355, .0093, .00163)]
    cuts.extend(circle(.00062, 0, s*(.008+i*.0022), 16)
                for s in (-1, 1) for i in range(7))
    a.plate(case, "Grilles and USB-C", "case", (0, y+.001, -.00013),
            (.04893, .002, .00774), edge=.00009, axis=1, holes=cuts)
    a.plate(case, "Port shadow", "black", (0, y+.00194, -.00013),
            (.045, .00010, .005))
    a.plate(case, "Connector tongue", "edge", (0, y+.0012, -.00013),
            (.0067, .00144, .00055), .00021, .00005, axis=1)
    for name, sy, height in (("Lock", .046, .0105), ("Volume", .024, .019)):
        a.plate(case, name+" gasket", "black", (w/2+.00005, sy, -.00008),
                (.00011, height+.00055, .00268), .00123, axis=0)
        a.plate(case, name, "edge", (w/2+.00027, sy, -.00008),
                (.00045, height, .00215), .001, .00014, axis=0)
    return band


def handset(a):
    a.section("01 · Handset")
    case = a.empty(a.root, "Phone | Case centre")
    back, band = _back(a, case), _phone_ports(a, case)
    phone = a.empty(case, "Phone | Outer glass", contact.GLASS_LOCAL)
    w, h, _ = contact.PHONE_SIZE
    outer = w-.0018, h-.0018
    radius = contact.PHONE_RADIUS-.0009
    a.plate(case, "Display seal", "black", (0, 0, .00379),
            (w-.00014, h-.00014, .0001), contact.PHONE_RADIUS-.00007)
    a.plate(case, "Polished reveal", "edge", (0, 0, .00429),
            (w-.00026, h-.00026, .00090), contact.PHONE_RADIUS-.00013, .00013,
            holes=[rectangle(outer[0]+.00004, outer[1]+.00004, radius+.00002, n=10)])
    glass = _display(a, phone, outer, radius, contact.DISPLAY_SIZE,
                     contact.DISPLAY_RADIUS, .0750, True)
    a.plate(phone, "Receiver slot", "black", (0, .07688, -.000458),
            (.0134, .00039, .000012), .00018)
    return SimpleNamespace(case=case, band=band, back=back, phone=phone, glass=glass)


def _cap(a, parent, label, key):
    """From the inner roof down the hollow skirt, then up to the flat finger seat."""
    bottom = -contact.CAP_DEPTH
    profile = ((.00088, .00091, -CAP_ROOF), (.00058, .00113, bottom),
               (.00010, .00154, bottom), (0., .00164, bottom+.00015),
               (.00006, .00163, bottom+.00039), (.00038, .00155, -.00071),
               (.00049, .00146, -.00039), (.00066, .00139, -.00016),
               (.00089, .00128, -.00004), (.00121, .00117, 0.))
    verts, faces = [], []
    for inset, radius, z in profile:
        ring = rectangle(key.width-2*inset, key.height-2*inset, radius, n=6)
        p, n = len(verts), len(ring)
        verts.extend((x, y, z) for x, y in ring)
        if p:
            for i in range(n):
                j = (i+1) % n
                faces.append((p+i-n, p+j-n, p+j, p+i))
    faces.extend((tuple(reversed(range(n))), tuple(range(p, p+n))))
    cap = a.mesh(parent, "Key | "+label, "key", key.top(), verts, faces, smooth=True)
    for i in (-1, -2):
        cap.data.polygons[i].use_smooth = False
    return cap


def _legend(a, cap, label, key):
    """Use native outline text and four drawn arrows, independent of OS fonts."""
    w, h = key.width, key.height
    directions = {"Up": 0., "Down": pi, "Left": pi/2, "Right": -pi/2}
    if label in directions:
        shape = [(0, 1.43), (-1.38, .04), (-1.09, -.25), (-.21, .63),
                 (-.21, -1.42), (.21, -1.42), (.21, .63), (1.09, -.25), (1.38, .04)]
        arrow = a.mesh(cap, "Direction", "ink", (0, 0, .000008),
                       [(x*.001, y*.001, 0) for x, y in shape], [list(range(len(shape)))])
        arrow.rotation_euler.z = directions[label]
        return
    if label == "Space":
        a.plate(cap, "Space bar dash", "ink", (0, -.0049, .000006),
                (.010, .00036, .000008), .00016)
        return

    def print_at(mark, x, y, size, align='LEFT'):
        data = bpy.data.curves.new("Legend | "+label, "FONT")
        data.body = mark
        data.size = size
        data.align_x, data.align_y = align, 'CENTER'
        data.resolution_u = 6
        data.materials.append(a.materials["ink"])
        a.link(cap, "Ink | "+label, data, (x, y, .000008))

    alternate = dict(zip("`1234567890-=[]\\;',./", '~!@#$%^&*()_+{}|:"<>?'))
    if label in alternate:
        print_at(alternate[label], -w/2+.0031, .00315, .00355)
        print_at(label, -w/2+.0031, -.00265, .0038)
    elif len(label) == 1:
        print_at(label, -w/2+.00305, h/2-.0041, .00425)
    elif label in {"Enter", "Backspace", "Shift R", "Ctrl R", "Alt R", "Del"}:
        print_at(label.removesuffix(" R"), w/2-.0028, 0., .00345, 'RIGHT')
    else:
        print_at(label, -w/2+.0029, 0., .00345)
    if label in {"F", "J"}:
        a.plate(cap, "Locator", "key", (0, -.00527, .000052),
                (.005, .00053, .000104), .00023, .000044)


def _scissors(a, group, label, key):
    """Two pairs of rigid links. Their ends slide along the bed and cap roof."""
    pivot = a.empty(group, "Scissor | "+label, (key.x, key.y, contact.BED_TOP))
    links = []
    for side in (-1, 1):
        x = side*.00415
        a.turn(pivot, "Scissor pivot", "edge", (x, 0, 0),
               ((-.00073, .00032), (.00073, .00032)), axis=0, n=16)
        for direction in (-1, 1):
            bar = a.plate(pivot, "Sliding link", "alloy", (x+direction*.00031, 0, 0),
                          (.00056, LINK_SPAN+LINK_DEPTH, LINK_DEPTH),
                          LINK_DEPTH/2-.000001, .000032, axis=0)
            links.append((bar, direction))
    return pivot, links


def _keyboard(a):
    a.section("03 · Scissor keyboard")
    group = a.empty(a.root, "Keyboard | World datum")
    caps, switches, scissors, shared = {}, {}, {}, {}
    bed = contact.BED_TOP
    rise = contact.KEY_TOP-CAP_ROOF-bed
    for label, key in contact.KEYS.items():
        shape = round(key.width, 7), round(key.height, 7)
        at = (key.x, key.y, bed)
        if shape not in shared:
            cap = _cap(a, group, label, key)
            # The dome seats against the underside of the cap throughout its travel.
            switch = a.turn(group, "Switch | "+label, "rubber", at,
                            ((0., .0028), (.0004, .0028), (.0014, .00205),
                             (rise-.00038, .00181), (rise, .00164)), n=24)
            shared[shape] = cap.data, switch.data
        else:
            top, stem = shared[shape]
            cap = a.link(group, "Key | "+label, top, key.top())
            switch = a.link(group, "Switch | "+label, stem, at)
        caps[label], switches[label] = cap, switch
        cap["legend"] = label
        _legend(a, cap, label, key)
        if label in STROKES:
            scissors[label] = _scissors(a, group, label, key)
        if key.width > .030:
            # Side guides stay beneath the lowest edge of the moving roof.
            for side in (-1, 1):
                a.plate(group, "Stabiliser", "rubber",
                        (key.x+side*(key.width/2-.005), key.y, bed+.0012),
                        (.0025, .0047, .0024), .00052, .00013)
    return caps, switches, scissors


def key_motion(ctx, room):
    """Sample the same absolute poses as the hand, including both sides of the edit."""
    bed = contact.BED_TOP
    rise = contact.KEY_TOP-CAP_ROOF-bed
    for frame in ctx.frames:
        pose = contact.sample(ctx, frame)
        room.case.location, room.case.rotation_euler = pose.phone.location, pose.phone.rotation
        room.case.keyframe_insert(data_path="location", frame=frame)
        room.case.keyframe_insert(data_path="rotation_euler", frame=frame)
        for label in STROKES:
            key, switch = room.keys[label], room.switches[label]
            key.location = pose.key_top(label)
            key.keyframe_insert(data_path="location", index=2, frame=frame)
            height = key.location.z-CAP_ROOF-bed
            switch.scale.z = height/rise
            switch.keyframe_insert(data_path="scale", index=2, frame=frame)
            pivot, links = room.scissors[label]
            pivot.location.z = bed+height/2
            pivot.keyframe_insert(data_path="location", index=2, frame=frame)
            angle = asin((height-LINK_DEPTH)/LINK_SPAN)
            for bar, direction in links:
                bar.rotation_euler.x = direction*angle
                bar.keyframe_insert(data_path="rotation_euler", index=0, frame=frame)


def _polish(a, part, finish="cut"):
    """Give only the existing bevel faces a polished finish."""
    part.data.materials.append(a.materials[finish])
    part.modifiers["Edge break"].material = len(part.data.materials)-1


def _ports(a, chassis):
    """Rebate the right wall for the audio, reader and two USB-C openings."""
    w, h = contact.DECK_SIZE
    x, y, _ = contact.DECK.location
    bottom = .00235
    top = contact.BED_TOP
    z = (top+bottom)/2
    boundary = rectangle(w, h, .0105, n=10)
    boundary.extend(((w/2, -.014), (w/2-.003, -.014),
                     (w/2-.003, .084), (w/2, .084)))
    bed = a.plate(chassis, "Machined lower wall", "satin", (x, y, z),
                  (w, h, top-bottom), edge=.00024, outline=boundary)
    bed.data.materials.append(a.materials["black"])
    for face in bed.data.polygons:
        if face.normal.z > .99:
            face.material_index = 1
    edge = x+w/2
    holes = [circle(.00178, u=-.038), rectangle(.025, .00165, .00055, u=-.014),
             rectangle(.00915, .00343, .00161, u=.0145),
             rectangle(.00915, .00343, .00161, u=.038)]
    a.plate(chassis, "Port block", "satin", (edge-.0015, y+.035, z),
            (.003, .09792, top-bottom), edge=.00012, axis=0, holes=holes)
    a.plate(chassis, "Socket interiors", "black", (edge-.00290, y+.035, z),
            (.0001, .092, .004))
    a.plate(chassis, "USB-C tongue", "edge", (edge-.00178, y+.0495, z),
            (.00225, .006, .00046), .00021, .00004, axis=0)

    jack = y+.073
    a.plate(chassis, "Charging connector", "edge", (edge-.0007, jack, z),
            (.003, .00865, .00308), .00147, .00011, axis=0)
    a.plate(chassis, "Cable moulding", "rubber", (edge+.0084, jack, z),
            (.0154, .0113, .0057), .0023, .00071, axis=0)
    radius = .0019
    a.turn(chassis, "Strain relief", "rubber", (edge+.016, jack, z),
           ((.0001, .00248), (.0017, .0025), (.0043, .00226),
            (.0075, .00201), (.010, radius)), axis=0)
    gx, gy = CABLE_ENTRY
    # A little free length lets the lead sweep out past the entry. Approach
    # the rim radially and turn down inside it. The wood contacts stay level.
    lead = [(edge+.026, jack, z), (.239, .086, .00315), (.272, .082, radius),
            (.359, .111, radius), (.408, .199, radius), (.405, .261, radius),
            (gx+.00504, gy-.01728, radius+RIM_HEIGHT),
            (gx+.0014, gy-.0048, -.00046), (gx, gy, -.010), (gx, gy, -.086)]
    handles = [(.005, 0, 0), (.008, -.00125, -.00085), (.018, 0, 0),
               (.025, .019, 0), (.0045, .027, 0), (-.004, .018, 0),
               (-.00168, .00576, 0), (-.00098, .00336, -.00263),
               (0, 0, -.005), (0, 0, -.016)]
    return bed, a.cord(chassis, "Charging lead", "flex", lead, radius, tangents=handles)


def _deck(a, chassis):
    x, y, _ = contact.DECK.location
    w, h = contact.DECK_SIZE
    top, bed = contact.DECK_TOP, contact.BED_TOP
    for side in (-1, 1):
        for end in (-1, 1):
            a.plate(chassis, "Non-slip foot", "rubber", (x+side*.126, y+end*.092, .00055),
                    (.035, .006, .0011), .0028, .00019)
    a.plate(chassis, "Lower pan", "satin", (x, y, .0017),
            (w-.0016, h-.0016, .0012), .010, .00043)
    a.plate(chassis, "Case joint", "black", (x, y, .002325),
            (w-.0017, h-.0017, .00005), .00995)
    floor, cable = _ports(a, chassis)
    wx, wy, _ = contact.WELL_CENTER
    px, py, _ = contact.TRACKPAD
    tw, th = contact.TRACKPAD_SIZE
    cuts = [rectangle(*contact.WELL_SIZE, .0033, wx-x, wy-y),
            rectangle(tw+.00054, th+.00054, .00402, px-x, py-y),
            rectangle(.279, .0076, .0024, v=contact.HINGE.location[1]-y)]
    cuts.extend(rectangle(.007, .087, .0033, side*.150, .041) for side in (-1, 1))
    palm = a.plate(chassis, "Palm rest", "satin", (x, y, (top+bed)/2),
                   (w, h, top-bed), .0105, .00031, holes=cuts)
    _polish(a, palm)
    a.plate(chassis, "Trackpad gap", "black", (px, py, bed+.00015),
            (tw+.00050, th+.00050, .0003), .004)
    trackpad = a.plate(chassis, "Frosted trackpad", "trackpad", (px, py, (top+bed+.0003)/2),
                       (tw, th, top-bed-.0003), .00375, .00020)
    _polish(a, trackpad, "pad bevel")

    # One editable port grille is linked across the keyboard. Bores reveal a dark recess.
    pores = [circle(.00042, col*.00152, (row+.5*(col % 2))*.00156, 10)
             for row in range(-25, 26) for col in (-1, 0, 1)]
    for side in (-1, 1):
        at = (x+side*.150, y+.041, top-.00052)
        a.plate(chassis, "Acoustic veil", "black", (at[0], at[1], bed+.00032),
                (.0069, .0869, .00064), .0032)
        if side < 0:
            grille = a.plate(chassis, "Perforated speaker", "satin", at,
                             (.00694, .08694, .00096), .00327, holes=pores)
        else:
            a.link(chassis, "Perforated speaker", grille.data, at)
    return palm, floor, trackpad, cable


def _bearings(a, chassis, hinge, seat):
    """Sleeves under the display, with a flat shoulder against the shell."""
    x, y, z = contact.HINGE.location
    shaft = a.turn(chassis, "Hinge spindle", "black", contact.HINGE.location,
                   ((-.13876, .00098), (-.13858, .00115), (-.138, .00115),
                    (-.138, .00086), (.138, .00086), (.138, .00115),
                    (.13858, .00115), (.13876, .00098)), axis=0, n=64)
    shaft.rotation_euler = contact.HINGE.rotation
    bore = circle(.00092, n=64)
    # Include the exact lower tangent so the outer bearings meet the two
    # plinths in the deck slot even though the hinge frame follows the lid.
    pitch = contact.HINGE.pitch
    angles = [pi*(.5+i/40) for i in range(41)]
    angles[round(40*(1-pitch/pi))] = 1.5*pi-pitch

    def sleeve(name, finish, centre, span, r):
        arc = [(r*cos(t), r*sin(t)) for t in angles]
        section = [(seat, .00118), (0., .00118), *arc, (0., -.00165), (seat, -.00165)]
        part = a.plate(hinge, name, finish, (centre, 0, 0), (span, 2*r, 2*r),
                       edge=.000075, axis=0, holes=[bore], outline=section)
        for face in part.data.polygons:
            if abs(face.normal.x) < .001 and face.center.y < 0:
                face.use_smooth = True
        if finish == "satin":
            _polish(a, part)

    sleeve("Hinge shroud", "black", 0., .1568, .00275)
    radius = .0035
    height = z-radius-contact.BED_TOP
    for side in (-1, 1):
        sleeve("Bearing", "satin", side*.095, .032, radius)
        sleeve("Bearing", "satin", side*.125, .026, radius)
        a.plate(chassis, "Bearing saddle", "black",
                (x+side*.125, y, contact.BED_TOP+height/2),
                (.020, .0042, height), .00056, .00006)


def _lid(a, chassis):
    hinge = a.empty(chassis, "Laptop | Hinge", contact.HINGE.location)
    hinge.rotation_euler = contact.HINGE.rotation
    width, length, depth = contact.LID_SIZE
    seat = .0013
    _bearings(a, chassis, hinge, seat)
    # Rebate the straight run between the two lower corner arcs only. The
    # cover starts 1.5 mm above the axis. The glass and display stay fixed.
    steps = 10
    outline = rectangle(width, length, .0084, n=steps)
    bottom = -length/2
    i = 3*(steps+1)
    outline[i:i] = [(-.143, bottom), (-.141, bottom+seat),
                    (.141, bottom+seat), (.143, bottom)]
    lip = .00116
    lid = a.plate(hinge, "Display lid", "satin", (0, length/2, -lip/2),
                  (width, length, depth-lip), edge=.00078, outline=outline)
    _polish(a, lid)
    screen = a.empty(hinge, "Laptop | Outer glass", contact.SCREEN_LOCAL)
    # The active area sits 1.5 mm below the midpoint of the lid.
    outer = width-.0028, length-.006
    a.plate(hinge, "Rubber surround", "rubber", (0, length/2, depth/2-.00065),
            (width-.00048, length-.00048, .00102), .00816, .00017,
            holes=[rectangle(outer[0]+.00008, outer[1]+.00008, .00672,
                             v=contact.SCREEN_LOCAL[1]-length/2, n=10)])
    glass = _display(a, screen, outer, .00668, contact.SCREEN_SIZE, LID_RADIUS, .099, False)
    for side in (-1, 1):
        a.turn(screen, "Microphone", "black", (side*.028, .099, 0),
               ((-.00047, .00049), (-.000454, .00044)), n=24)
    return hinge, lid, screen, glass


def laptop(a):
    a.section("02 · Laptop")
    chassis = a.empty(a.root, "Laptop | World datum")
    deck, bed, pad, cable = _deck(a, chassis)
    hinge, lid, screen, cover = _lid(a, chassis)
    keys, switches, scissors = _keyboard(a)
    return SimpleNamespace(chassis=chassis, deck=deck, bed=bed, trackpad=pad, cable=cable,
                           hinge=hinge, lid=lid, screen=screen, cover=cover,
                           keys=keys, switches=switches, scissors=scissors, enter=keys["Enter"])
