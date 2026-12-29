"""Posed grips for the desk. All measurements are local to the carried prop."""
from math import cos, sin

from mathutils import Vector as V
from world import angles, mesh, obj, palette, surface


def _sleeve(parent, wrist, side):
    p, width, back = map(V, wrist)
    forward = width.cross(back).normalized() * side
    rings = []
    # Ease the sleeve into a ribbed welt, then roll the lip inside the wrist.
    for distance, scale, ribs in (
        (-4.2, 1.43, 0), (-1.38, 1.33, 0), (-1.02, 1.38, 0), (-.88, 1.30, 0),
        (-.83, 1.17, 0), (-.79, 1.22, .023), (-.71, 1.24, .038),
        (-.08, 1.17, .038), (.01, 1.19, .015), (.06, 1.16, 0),
        (.08, 1.10, 0), (.06, 1.01, 0), (-.03, .91, 0),
    ):
        center = p + distance * forward
        rings.append([center + (width*cos(t) + side*back*sin(t)) * (scale + ribs*cos(24*t))
                      for t in angles(96)])
    surface("Rib knit | turned cuff", rings, "Knit", parent)
    return forward


class _Hand:
    """Four fingers share the palm rim and the thumb branches from its side."""

    def __init__(self, prop, side, sections, knuckles, dorsal):
        self.root = obj("Phone grip" if side == 1 else "Writing grip", parent=prop)
        self.side = side
        self.verts, self.faces, self.nails = [], [], []
        forward = _sleeve(self.root, sections[0], side)

        # Across the palm from index to little finger, then back over the dorsum.
        rows = []
        for center, width, back in sections:
            p, u, v = map(V, (center, width, back))
            arc = [u*x + v*z for x, z in zip(
                (-.93, -.76, -.50, -.25, 0, .25, .50, .76, .93),
                (-.58, -.86, -.96, -1, -1, -.98, -.93, -.83, -.56))]
            rows.append(self._ring([p-u] + [p+a for a in arc] + [p+u] + [p-a for a in arc]))
        # Bury the end cap far enough inside the knit to keep a full wrist at the lip.
        wrist = self._ring([self.verts[i] - .32*forward for i in rows[0]])
        self.faces.append(wrist[::-1])
        self._join(wrist, rows[0])
        saddle = 1 if side == 1 else 2
        for i, (a, b) in enumerate(zip(rows, rows[1:])):
            self._join(a, b, skip=(1, 2, 3) if i == saddle else ())
        self.thumb = rows[saddle][1:5] + rows[saddle+1][4:0:-1]

        # The three internal dividers are shared by adjacent finger sockets.
        points = list(map(V, knuckles))
        edges = [points[0] + .45*(points[0]-points[1])]
        edges.extend(a.lerp(b, .5) for a, b in zip(points, points[1:]))
        edges.append(points[3] + .42*(points[3]-points[2]))
        mids = self._ring(edges)
        pad, back = [], []
        for i in range(9):
            p = points[i//2] if i % 2 else edges[i//2]
            depth = V(dorsal) * (.79 if i % 2 == 0 else 1) * (1 - .16*(i/8)**3)
            pad.append(p-depth)
            back.append(p+depth)
        pad, back = self._ring(pad), self._ring(back)
        self._join(rows[-1], [mids[0]] + pad + [mids[-1]] + back[::-1])
        self.fingers = [[mids[i]] + pad[2*i:2*i+3] + [mids[i+1]] + back[2*i:2*i+3][::-1]
                        for i in range(4)]

    def _ring(self, points):
        start = len(self.verts)
        self.verts.extend(points)
        return list(range(start, len(self.verts)))

    def _join(self, a, b, skip=()):
        for i in range(len(a)):
            if i in skip:
                continue
            j = (i+1) % len(a)
            self.faces.append((a[i], a[j], b[j], b[i]))

    def _nail(self, base, mid, tip):
        # A continuous loop lets subdivision round the material boundary. Keep
        # a deeper arc at the cuticle and a slightly squarer trimmed free edge.
        rim = base[5:8] + [mid[7]] + tip[7:4:-1] + [mid[5]]
        crown = mid[6]
        center = self.verts[crown]
        inset = (.32, .07, .32, .09, .24, .06, .24, .09)
        edge = self._ring([self.verts[i].lerp(center, t) for i, t in zip(rim, inset)])
        plate = self._ring([self.verts[i].lerp(center, .38) for i in edge])
        self._join(rim, edge)
        start = len(self.faces)
        self._join(edge, plate)
        for i in range(0, 8, 2):
            self.faces.append((plate[i-1], plate[i], plate[i+1], crown))
        self.nails.extend(range(start, len(self.faces)))

    def digit(self, base, joint, hinge, pad, radius, nail):
        """Transport the nail orientation back along the three bones to the web."""
        origin = sum((self.verts[i] for i in base), V((0, 0, 0))) / len(base)
        a, b, c = map(V, (joint, hinge, pad))
        axis = (c-b).normalized()
        width = V(nail).cross(axis).normalized() * self.side
        # Paired rings give a slight joint swell and a hollow before the nail bed.
        sections = [
            (origin.lerp(a, .44), 1.29), (origin.lerp(a, .82), 1.16), (a, 1.23),
            (a.lerp(b, .24), 1.14), (a.lerp(b, .72), 1.06), (b, 1.14),
            (b.lerp(c, .23), 1.05), (b.lerp(c, .40), 1.12), (c, 1.16),
            (c+axis*radius*.48, 1.01), (c+axis*radius*.84, .63), (c+axis*radius, .20),
        ]
        rings = [None] * len(sections)
        for i in reversed(range(len(sections))):
            p, size = sections[i]
            if i < len(sections)-1:
                prev = sections[i-1][0] if i else origin
                tangent = (sections[i+1][0]-prev).normalized()
                width = axis.rotation_difference(tangent) @ width
                axis = tangent
            back = axis.cross(width) * self.side
            ring = []
            for j, t in enumerate(angles(8)):
                # The nail is part of the skin mesh, with a curved cuticle and free edge.
                lip = {7: -.13, 9: .11}.get(i, 0) if j == 6 else 0
                fold = .09 if i in (3, 6) and j in (1, 2, 3) else 0
                ring.append(p + radius*(axis*lip - (size-fold)*(width*cos(t) + back*.97*sin(t))))
            rings[i] = self._ring(ring)
        self.faces.append(rings[-1])
        for i, (near, far) in enumerate(zip(rings, rings[1:])):
            self._join(near, far, skip=(5, 6) if i in (7, 8) else ())
        self._nail(*rings[7:10])

        # Align the octagons without twisting the skin where the thumb opposes the palm.
        def distance(k):
            return sum((self.verts[v]-self.verts[base[(j+k) % 8]]).length_squared
                       for j, v in enumerate(rings[0]))
        k = min(range(8), key=distance)
        self._join(base[k:]+base[:k], rings[0])

    def finish(self):
        faces = self.faces if self.side == 1 else [f[::-1] for f in self.faces]
        skin = mesh("Palm, webbing and fingertips", self.verts, faces, "Clay", self.root)
        skin.data.materials.append(palette["Nail"])
        for i in self.nails:
            skin.data.polygons[i].material_index = 1
        sub = skin.modifiers.new("Soft knuckles", 'SUBSURF')
        sub.levels = sub.render_levels = 2
        return self.root


def left_hand(phone):
    """Support the phone from behind, opposing the thumb at the left bevel."""
    hand = _Hand(phone, 1, [
        ((-2.10, -1.95, -.13), (.54, -.36, 0), (0, 0, -.415)),
        ((-1.91, -1.67, -.17), (.59, -.34, 0), (0, 0, -.414)),
        ((-1.77, -1.23, -.20), (.65, -.50, -.10), (-.03, 0, -.41)),
        ((-1.42, -.75, -.35), (.54, -.72, -.06), (0, 0, -.34)),
        ((-1.23, -.40, -.40), (.36, -.84, -.04), (0, 0, -.28)),
    ], [(-1.145, .53, -.386), (-.985, .069, -.378),
        (-.864, -.392, -.355), (-.800, -.813, -.345)], (0, 0, -.25))
    for socket, joint, hinge, pad, r in zip(hand.fingers,
        [(-.39, .76, -.47), (-.10, .20, -.49), (-.07, -.33, -.46), (-.21, -.86, -.41)],
        [(.16, .86, -.35), (.42, .28, -.37), (.39, -.31, -.345), (.22, -.91, -.31)],
        [(.53, .87, -.296), (.765, .31, -.31), (.72, -.33, -.30), (.51, -.97, -.27)],
        [.190, .202, .193, .164]):
        hand.digit(socket, joint, hinge, pad, r, (0, 0, -1))
    hand.digit(hand.thumb, (-1.62, -.69, .25), (-1.32, -.25, .25),
               (-1.18, .145, .19), .234, (-.54, 0, .86))
    return hand.finish()


def right_hand(pen):
    """Tripod grip around the tilted barrel. The nib is the origin on the page."""
    hand = _Hand(pen, -1, [
        ((3.21, -1.38, .83), (.284, .407, -.407), (.16, .228, .341)),
        ((2.98, -1.14, .86), (.291, .408, -.413), (.17, .239, .355)),
        ((2.64, -.76, .96), (.31, .445, -.588), (.305, .282, .409)),
        ((2.245, -.346, 1.02), (.36, .44, -.693), (.34, .331, .391)),
        ((1.95, .069, 1.027), (.41, .309, -.74), (.26, .253, .269)),
    ], [(1.47, .314, 1.57), (1.55, .564, 1.175),
        (1.835, .665, .763), (2.114, .654, .405)], (.181, .182, .113))
    along = V((sin(.61), 0, cos(.61)))
    under = V((cos(.61), 0, -sin(.61)))

    def seat(s, x, y, radius, pressure=0):
        # Allow a little pad compression to compensate for subdivision rounding.
        return s*along + (.097+.97*radius-pressure)*(x*under + V((0, y, 0)))

    index, middle, ring, little = hand.fingers
    hand.digit(hand.thumb, (1.43, -.535, 1.265), (.82, -.425, 1.09),
               seat(.96, -.55, -.835, .234), .234, (-.53, -.68, .74))
    hand.digit(index, (.818, .551, 1.58), (.49, .286, 1.042),
               seat(.76, -.56, .83, .190, pressure=.018), .190, (-.46, .90, .48))
    hand.digit(middle, (1.124, .644, .807), (.88, .342, .601),
               seat(.72, 1, 0, .202), .202, (-.5, .9, .42))
    hand.digit(ring, (1.388, .573, .445), (1.164, .106, .281),
               (1.203, -.266, .253), .193, (-.86, .08, -.5))
    hand.digit(little, (1.789, .419, .298), (1.671, .044, .203),
               (1.75, -.269, .197), .164, (-.87, .04, -.49))
    return hand.finish()
