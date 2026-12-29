"""Original hands for the desk, with joined skin and editable gesture shapes."""
from math import cos, exp, pi, sin

import bpy
from mathutils import Matrix, Vector as V

import world as w


_SKIN = "Observer | skin"
_NAIL = "Observer | nail bed"
_FOLD = "Observer | cuticle"
_EDGE = "Observer | trimmed edge"
_WOOL = "Observer | juniper wool"


def materials():
    for name, tint, rough, weight in (
        (_SKIN, "bd846b", .50, .19), (_FOLD, "b57461", .47, .12),
        (_NAIL, "d99d8b", .34, .08), (_EDGE, "dab6a3", .39, .07),
    ):
        mat = w.paint(name, tint, rough=rough)
        nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
        p = nodes.get("Principled BSDF")
        p.inputs["Subsurface Weight"].default_value = weight
        p.inputs["Subsurface Scale"].default_value = .021
        p.inputs["Subsurface Radius"].default_value = (1., .48, .28)
        if name != _SKIN:
            p.inputs["Coat Weight"].default_value = .12
            continue
        # Generated coordinates stay attached to the unposed skin.
        flush = nodes.new("ShaderNodeTexNoise")
        flush.inputs["Scale"].default_value = 5.2
        hue = nodes.new("ShaderNodeValToRGB")
        for stop, code in zip(hue.color_ramp.elements, ("ac6b57", "d79e7e")):
            stop.color = (*w.rgb(code), 1)
        link(flush.outputs["Fac"], hue.inputs[0])
        link(hue.outputs[0], p.inputs["Base Color"])
        pores = nodes.new("ShaderNodeTexNoise")
        pores.inputs["Scale"].default_value = 254
        pores.inputs["Detail"].default_value = 2.3
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = .22
        bump.inputs["Distance"].default_value = .0011
        link(pores.outputs["Fac"], bump.inputs["Height"])
        link(bump.outputs["Normal"], p.inputs["Normal"])

    cloth = w.paint(_WOOL, "30464a", rough=.88)
    nodes, link = cloth.node_tree.nodes, cloth.node_tree.links.new
    p = nodes.get("Principled BSDF")
    p.inputs["Sheen Weight"].default_value = .72
    p.inputs["Sheen Roughness"].default_value = .81
    p.inputs["Sheen Tint"].default_value = (*w.rgb("557072"), 1)
    uv = nodes.new("ShaderNodeTexCoord").outputs["UV"]
    pattern = nodes.new("ShaderNodeTexChecker")
    pattern.inputs["Scale"].default_value = 1
    pattern.inputs["Color1"].default_value = (*w.rgb("2a4146"), 1)
    pattern.inputs["Color2"].default_value = (*w.rgb("364f52"), 1)
    link(uv, pattern.inputs["Vector"])
    link(pattern.outputs["Color"], p.inputs["Base Color"])
    weave = nodes.new("ShaderNodeMixRGB")
    link(pattern.outputs["Fac"], weave.inputs[0])
    for i, axis in enumerate(("X", "Y"), 1):
        thread = nodes.new("ShaderNodeTexWave")
        thread.bands_direction = axis
        thread.inputs["Scale"].default_value = pi/10
        thread.inputs["Distortion"].default_value = .28
        link(uv, thread.inputs["Vector"])
        link(thread.outputs["Fac"], weave.inputs[i])
    relief = nodes.new("ShaderNodeBump")
    relief.inputs["Strength"].default_value = .38
    relief.inputs["Distance"].default_value = .0032
    link(weave.outputs[0], relief.inputs["Height"])
    link(relief.outputs["Normal"], p.inputs["Normal"])


def _cuff(parent, wrist):
    # A ribbed welt turns back into the wrist. The long sleeve lies along -Y.
    rings, lengths = [], []
    for y, size, ribs in (
        (-5., 1.31, 0), (-3., 1.23, 0), (-1.84, 1.19, 0),
        (-1.58, 1.29, 0), (-1.39, 1.15, 0), (-1.19, 1.25, 0),
        (-1.02, 1.19, 0), (-.94, 1.22, 0), (-.82, 1.04, 0),
        (-.79, 1.09, .005), (-.72, 1.08, .022), (-.18, 1., .023),
        (-.065, .997, .016), (-.035, 1.006, .008), (-.011, .987, 0),
        (.001, .944, 0), (-.009, .90, 0), (-.067, .85, 0), (-.18, .835, 0),
    ):
        row = []
        for t in w.angles(96):
            fold = min(1., max(0., -y-.74))
            r = size + ribs*cos(24*t) + fold*(.044*cos(6*t+y) + .038*sin(3*t-2*y))
            row.append(V((.49*r*cos(t), y + .072*fold*sin(2*t-3*y), -.345*r*sin(t))))
        lengths.append(lengths[-1]+(row[0]-rings[-1][0]).length if rings else 0.)
        rings.append(row)
    cuff = w.surface("Observer | turned cuff", rings, _WOOL, parent, wrist)
    cuff.visible_glossy = False
    uv = cuff.data.uv_layers.new(name="Thread spacing")
    for poly in cuff.data.polygons[:-2]:
        start = poly.index % 96
        for index in poly.loop_indices:
            row, col = divmod(cuff.data.loops[index].vertex_index, 96)
            if col < start:
                col += 96
            uv.uv[index].vector = col, lengths[row]/.029
    sub = cuff.modifiers.new("Rolled edge", 'SUBSURF')
    sub.levels = sub.render_levels = 1
    cuff.rotation_mode = 'QUATERNION'
    return cuff


class _Cage:
    """Share the four finger webs and branch the thumb from the thenar pad."""

    def __init__(self, left, sections, knuckles, depth, tension):
        self.left = left
        self.sign = 1 if left else -1
        self.vertices, self.faces, self.regions = [], [], {}
        self.wrist = V(sections[0][0])
        self.knuckles = list(map(V, knuckles))
        rows = []
        for row, (center, width, back) in enumerate(sections):
            c, u, v = map(V, (center, width, back))
            palm, dorsum = [], []
            for j in range(17):
                x = (j-8)/8.6
                h = (1-abs(x)**2.55)**.5
                # The thenar mound and the tendons narrow toward the cuff.
                muscle = .26*exp(-12*(x+.56)**2)*sin(pi*row/(len(sections)-1))
                tendon = (.036+.026*tension)*sin(j*pi/4)**2*row/(len(sections)-1)
                palm.append(c + u*x - v*(h+muscle))
                dorsum.append(c + u*x + v*(h+tendon))
            rows.append(self.ring([c-u] + palm + [c+u] + dorsum[::-1]))
        hidden = self.ring([self.vertices[i] - V((0, .35, 0)) for i in rows[0]])
        self.faces.append(hidden[::-1])
        self.join(hidden, rows[0])
        # The opposing thumb rolls forward on the thenar pad in the pinch.
        saddle = 2 if left else 1
        for j, (a, b) in enumerate(zip(rows, rows[1:])):
            self.join(a, b, skip=range(1, 6) if j == saddle else ())
        self.thumb = rows[saddle][1:7] + rows[saddle+1][6:0:-1]

        k = self.knuckles
        edges = [k[0]+.48*(k[0]-k[1]), *(a.lerp(b, .5) for a, b in zip(k, k[1:])),
                 k[3]+.43*(k[3]-k[2])]
        mids = self.ring(edges)
        palm, dorsum = [], []
        for j in range(17):
            i = min(j//4, 3)
            t = (j-4*i)/4
            p = edges[i].lerp(edges[i+1], t)
            arch = sin(pi*t)**2
            v = V(depth) * (1-.18*(j/16)**3)
            palm.append(p-v*(.79+.16*arch))
            dorsum.append(p+v*(.75+(.31+.09*tension)*arch))
        palm, dorsum = self.ring(palm), self.ring(dorsum)
        self.join(rows[-1], [mids[0]] + palm + [mids[-1]] + dorsum[::-1])
        self.webs = [[mids[i]] + palm[4*i:4*i+5] + [mids[i+1]]
                     + dorsum[4*i:4*i+5][::-1] for i in range(4)]

    def ring(self, points):
        start = len(self.vertices)
        self.vertices.extend(points)
        return list(range(start, len(self.vertices)))

    def join(self, a, b, skip=(), material=0):
        for i in range(len(a)):
            if i in skip:
                continue
            j = (i+1) % len(a)
            if material:
                self.regions[len(self.faces)] = material
            self.faces.append((a[i], a[j], b[j], b[i]))

    def nail(self, base, mid, tip, normal):
        rim = base[8:11] + [mid[10]] + tip[10:7:-1] + [mid[8]]
        crown = self.vertices[mid[9]]
        inset = (.26, .05, .26, .055, .20, .04, .20, .055)
        fold = self.ring([self.vertices[i].lerp(crown, t) - normal*.002
                          for i, t in zip(rim, inset)])
        plate = self.ring([self.vertices[i].lerp(crown, .115) + normal*.003 for i in fold])
        self.join(rim, fold)
        self.join(fold, plate, material=2)
        for j in (4, 5):
            self.regions[len(self.faces)-8+j] = 3
        for i in range(0, 8, 2):
            self.regions[len(self.faces)] = 1
            self.faces.append((plate[i-1], plate[i], plate[i+1], mid[9]))

    def digit(self, web, m, d, pad, radius, nail, rail=0, spread=0., hook=0.,
              push=0., rail_from=4):
        """Transport the nail frame through both hinges, keeping a soft pad."""
        origin = sum((self.vertices[j] for j in web), V())/len(web)
        m, d, pad = map(V, (m, d, pad))
        axis = (pad-d).normalized()
        width = V(nail).cross(axis).normalized()*self.sign
        normal = axis.cross(width)*self.sign
        # Narrow creases sit just distal to the two broader knuckles.
        sections = [
            (origin.lerp(m, .36), 1.18), (origin.lerp(m, .76), 1.07),
            (origin.lerp(m, .95), 1.15), (m.lerp(d, .12), 1.14),
            (m.lerp(d, .24), 1.055), (m.lerp(d, .64), 1.),
            (m.lerp(d, .91), 1.062), (d.lerp(pad, .11), 1.035),
            (d.lerp(pad, .29), .98), (d.lerp(pad, .71), 1.035),
            (pad+axis*radius*.26, 1.), (pad+axis*radius*.62, .83),
            (pad+axis*radius*.91, .50), (pad+axis*radius*1.04, .18),
        ]
        rings = [None]*len(sections)
        angles = w.angles(12)
        angles[8], angles[10] = 1.5*pi-.738, 1.5*pi+.738
        for i in reversed(range(len(sections))):
            p, size = sections[i]
            if i < len(sections)-1:
                prev = sections[i-1][0] if i else origin
                tangent = (sections[i+1][0]-prev).normalized()
                width = axis.rotation_difference(tangent) @ width
                axis = tangent
            back = axis.cross(width)*self.sign
            row = []
            for j, t in enumerate(angles):
                flex = .10 if i in (3, 7) and 1 < j < 5 else 0
                lip = {8: -.12, 10: .13}.get(i, 0) if j == 9 else 0
                depth = .89 if j > 6 else 1.04
                point = p + radius*(lip*axis - size*cos(t)*width
                                    - (size-flex)*sin(t)*depth*back)
                if rail and i >= rail_from:
                    # The pinch starts on the two straight side rails. Only
                    # once clear of the desk may the pad wrap under the case.
                    under = min(.052, max(0., -.076-point.z))*hook
                    wall = .5625 + spread - under
                    point.x = rail*max(wall, rail*point.x)
                if self.left:
                    point.z = max(point.z, -.054 - .138*hook)
                elif push and i >= 9:
                    point.z = max(point.z, .060)
                row.append(point)
            rings[i] = self.ring(row)
        self.faces.append(rings[-1])
        for i, (a, b) in enumerate(zip(rings, rings[1:])):
            self.join(a, b, skip=(8, 9) if i in (8, 9) else ())
        self.nail(*rings[8:11], normal)

        # Match the rim to the first cross section only on the rest cage.
        # Shape keys reuse that topology even when the thumb rotates.
        def distance(k):
            return sum((self.vertices[v]-self.vertices[web[(j+k) % 12]]).length_squared
                       for j, v in enumerate(rings[0]))
        k = min(range(12), key=distance)
        self.join(web[k:]+web[:k], rings[0])


def _left(opening=0., cradle=0., relax=0.):
    """Overhand grip around the lower corners in the phone's local space."""
    cage = _Cage(True, [
        ((-.472, -2.695, .60), (-.396, -.018, -.047), (-.028, 0, .246)),
        ((-.429, -2.357, .58), (-.468, -.040, -.065), (-.030, 0, .239)),
        ((-.421, -2.015, .57), (-.522, -.062, -.076), (-.032, 0, .236)),
        ((-.457, -1.751, .56), (-.564, -.094, -.075), (-.030, 0, .201)),
        ((-.507, -1.587, .55), (-.588, -.119, -.063), (-.025, 0, .167)),
    ], [(-.119, -1.315, .61), (-.424, -1.354, .57),
        (-.728, -1.433, .528), (-1.005, -1.557, .481)],
        (-.024, 0, .147), 1-opening)
    a, b = opening, cradle
    cage.digit(cage.webs[0], (-.487-.066*a, -.947, .461+.042*a),
               (-.681-.122*a, -.725, .237+.105*a-.028*b),
               (-.651-.17*a, -.547+.055*a, .067+.175*a-.082*b),
               .115, (-.91, .03, .41), -1, .146*a, b)
    # The middle finger braces the index without trying to occupy its rail.
    for i, (p, q, tip, r) in enumerate((
        ((-.819, -.985, .405), (-.971, -.768, .235), (-.949, -.722, .086), .119),
        ((-1.128, -1.113, .364), (-1.243, -.943, .187), (-1.205, -.953, .062), .111),
        ((-1.325, -1.339, .300), (-1.436, -1.202, .167), (-1.399, -1.256, .081), .094),
    ), 1):
        delta = V((-.025*i, .093+.024*i, .126-.015*i))*relax
        cage.digit(cage.webs[i], V(p)+delta*.27, V(q)+delta*.62, V(tip)+delta,
                   r, (-.78, .51, .28))
    # Work back from the same pad targets using the writing thumb's two
    # lengths. Only the distal rings reach the rail past the lower corner.
    pad = V((.669+.13*a, -.973, .077+.167*a-.092*b))
    distal = V((.03+.17*a, .87+.06*a-.07*b, -.49+.19*a-.11*b))
    proximal = V((.42+.18*a+.08*b, .75-.01*a-.05*b, -.50+.21*a-.01*b))
    hinge = pad - .292*distal.normalized()
    knuckle = hinge - .380*proximal.normalized()
    cage.digit(cage.thumb, knuckle, hinge, pad, .138, (.92, .05, .40),
               1, .123*a, b, rail_from=7)
    return cage


def _right(lift=0., pressure=0., gather=0.):
    """Fixed phalanx lengths from each knuckle. +Y reaches, +Z is dorsal."""
    cage = _Cage(False, [
        ((.446, -2.404, .659), (.410, -.018, -.037), (.027, 0, .244)),
        ((.428, -2.103, .642), (.476, -.025, -.051), (.029, 0, .244)),
        ((.418, -1.804, .627), (.558, -.048, -.059), (.028, 0, .243)),
        ((.424, -1.543, .63), (.591, -.065, -.061), (.023, 0, .213)),
        ((.446, -1.314, .632), (.605, -.078, -.063), (.019, 0, .17)),
    ], [(.010, -1.055, .661), (.316, -1.026, .66),
        (.619, -1.088, .609), (.907, -1.222, .549)],
        (.022, 0, .147), .62+.38*pressure)
    for i, (lengths, pitch, yaw, radius) in enumerate((
        ((.560, .360, .228), (.133-.20*lift+.037*pressure,
                             .58-.24*lift+.05*pressure, .935-.136*lift+.07*pressure),
         -.034, .113),
        ((.583, .379, .238), (-.422+.085*gather, .82+.12*gather, 1.31+.145*gather),
         .047, .119),
        ((.552, .346, .231), (-.456+.094*gather, .939+.102*gather, 1.397+.16*gather),
         .114, .111),
        ((.431, .267, .196), (-.372+.081*gather, .966+.13*gather, 1.42+.172*gather),
         .187, .094),
    )):
        points = []
        p = cage.knuckles[i]
        for length, angle in zip(lengths, pitch):
            p = p + length*V((sin(yaw)*cos(angle), cos(yaw)*cos(angle), -sin(angle)))
            points.append(p)
        cage.digit(cage.webs[i], *points, radius, (sin(yaw), cos(yaw), .23),
                   push=pressure if i == 0 else 0.)
    cage.digit(cage.thumb, (-.339, -1.663, .457),
               (-.493+.105*gather, -1.332, .356),
               (-.535+.178*gather, -1.046, .312+.055*gather),
               .139, (-.89, -.01, .51))
    return cage


class Hand:
    """Relative shape keys share one skin. The cuff aims back to the observer."""

    def __init__(self, left, marker=None, parent=None):
        self.left = left
        prefix = "Observer | left" if left else "Observer | right"
        w.group(prefix + " hand")
        self.root = w.obj(prefix + " wrist", parent=parent)
        self.root.rotation_mode = 'QUATERNION'
        if left:
            base = _left()
            shapes = {"Open pinch": _left(opening=1), "Support": _left(cradle=1),
                      "Uncurl": _left(relax=1)}
        else:
            base = _right()
            shapes = {"Lift": _right(lift=1), "Pressure": _right(pressure=1),
                      "Gather": _right(gather=1)}
        self.wrist = base.wrist
        self.cuff = _cuff(self.root, self.wrist)
        faces = base.faces if left else [face[::-1] for face in base.faces]
        self.skin = w.mesh(prefix + " hand", base.vertices, faces, _SKIN, self.root)
        self.skin.visible_glossy = False
        for mat in (_NAIL, _FOLD, _EDGE):
            self.skin.data.materials.append(w.palette[mat])
        for i, material in base.regions.items():
            self.skin.data.polygons[i].material_index = material
        self.skin.shape_key_add(name="Basis")
        self.controls = {}
        for name, pose in shapes.items():
            key = self.skin.shape_key_add(name=name, from_mix=False)
            for point, position in zip(key.data, pose.vertices):
                point.co = position
            self.controls[name] = key
        sub = self.skin.modifiers.new("Knuckles and nail folds", 'SUBSURF')
        sub.levels = sub.render_levels = 2
        if marker:
            self.tip = w.obj(marker, parent=self.root)
            self.tip.empty_display_size = .029
            self._measure_pad()

    def _measure_pad(self):
        """Track the same subdivided skin vertex through every relative shape."""
        def surface():
            bpy.context.view_layer.update()
            graph = bpy.context.evaluated_depsgraph_get()
            return self.skin.evaluated_get(graph).data.vertices

        press = self.controls["Pressure"]
        press.value = 1.
        index = min((v for v in surface() if abs(v.co.x) < .20 and v.co.y > -.28),
                    key=lambda v: v.co.z).index
        press.value = 0.
        self.neutral = surface()[index].co.copy()
        self.delta = {}
        for name, key in self.controls.items():
            key.value = 1.
            self.delta[name] = surface()[index].co.copy() - self.neutral
            key.value = 0.
        self.seat = self.neutral + self.delta["Pressure"]
        self.tip["Surface vertex"] = index

    def bake_tip(self, scene, count):
        """Read the actual posed pad after all gesture keys have been set."""
        index = self.tip["Surface vertex"]
        graph = bpy.context.evaluated_depsgraph_get()
        samples = []
        for frame in range(1, count+1):
            scene.frame_set(frame)
            # Skin and marker share a wrist parent. The skin has identity
            # local transform, so the vertex is already in marker space.
            skin = self.skin.evaluated_get(graph)
            samples.append(skin.data.vertices[index].co.copy())
        for frame, point in enumerate(samples, 1):
            self.tip.location = point
            self.tip.keyframe_insert(data_path="location", frame=frame)

    def pose(self, frame, location, rotation, weights, parent=None):
        self.root.location = location
        self.root.rotation_quaternion = rotation
        self.root.keyframe_insert(data_path="location", frame=frame)
        self.root.keyframe_insert(data_path="rotation_quaternion", frame=frame)
        for key, weight in zip(self.controls.values(), weights):
            key.value = weight
            key.keyframe_insert(data_path="value", frame=frame)
        # A wrist can hinge upward as the phone rises. Aim the forearm back
        # over the worktop independently, keeping the welt seated on the skin.
        wrist = location + rotation @ self.wrist
        if parent is not None:
            position, turn = parent
            wrist = position + turn @ wrist
            rotation = turn @ rotation
        direction = rotation @ V((0., 1., 0.))
        direction.z = 0.
        direction = direction.normalized().lerp(V((.24 if self.left else -.24, .97, 0)), .38)
        direction.z = (wrist.z-1.14)/5
        y = direction.normalized()
        z = (rotation @ V((1., 0., 0.))).cross(y).normalized()
        sleeve = Matrix((y.cross(z), y, z)).transposed().to_quaternion()
        self.cuff.rotation_quaternion = rotation.inverted() @ sleeve
        self.cuff.keyframe_insert(data_path="rotation_quaternion", frame=frame)
