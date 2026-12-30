"""Fit the inspected Studio hand in a wrist frame, with an editable native armature."""
from contextlib import contextmanager
from dataclasses import dataclass
from math import cos, exp, pi, sin

import bpy
from mathutils import Matrix, Vector as V

from . import skin


SOURCE = "human_base_meshes/human_base_meshes_bundle.blend"
OBJECT = "Hand  - Realistic"  # Two spaces in the 1.4.1 library.
SCALE = .90
WRIST = V((-.03, .35, 0.))  # Original cage section centre, in millimetres.
DIGITS = ("Thumb", "Index", "Middle", "Ring", "Little")

# Local cage millimetres. See the connected sections in WORKSPACE-INTAKE.md.
LANDMARKS = {
    "Thumb": ((24, 9, -22), (57.9, 16.5, -61.9), (73, 22.1, -82.2), (86.3, 21.1, -112.7)),
    "Index": ((31.93, -.22, -88.07), (44.6, -1.2, -141.6), (51, 6.9, -166.6), (53.9, 12.6, -189.3)),
    "Middle": ((9.54, -1.63, -84.40), (14.5, -3.2, -148.8), (17.2, 7.5, -179.2), (18.3, 13.8, -204.7)),
    "Ring": ((-12.03, 2.33, -85.37), (-13.5, 2.3, -145.3), (-13.1, 12.5, -170.1), (-11.5, 20.6, -193.8)),
    "Little": ((-31.09, 9.18, -82.41), (-41, 9.4, -120.9), (-48.3, 15.8, -145.3), (-53.3, 20.6, -165.7)),
}
NAIL_NORMALS = {
    "Thumb": (.756, -.467, .458), "Index": (.041, -.909, -.416),
    "Middle": (-.093, -.903, -.420), "Ring": (-.132, -.882, -.452),
    "Little": (-.286, -.902, -.322),
}
WEBS = {
    "Thumb/Index": (49.8, 12.4, -72), "Index/Middle": (21.2, 5.5, -120.4),
    "Middle/Ring": (-1.9, -.4, -122.6), "Ring/Little": (-26.9, 7.2, -111.4),
}


def ease(t, a, b):
    t = min(1., max(0., (t-a)/(b-a)))
    return t*t*(3 - 2*t)


def _neutral(sign, xyz):
    x, y, z = V(xyz) - WRIST
    return V((sign*x, -z, -y))*(SCALE*.001)


def append(ctx, collection):
    """Keep the original multires sculpt hidden and work from its evaluated relief."""
    with bpy.data.libraries.load(str(ctx.asset(SOURCE)), link=False) as (available, take):
        if OBJECT not in available.objects:
            raise ValueError(f"{SOURCE} must contain {OBJECT!r}")
        take.objects = [OBJECT]
    original = take.objects[0]
    collection.objects.link(original)
    if original.type != 'MESH' or len(original.data.vertices) != 831 or original.parent:
        raise ValueError("Check the original CC0 cage against HAND-INTAKE.md")
    multires = next((m for m in original.modifiers if m.type == 'MULTIRES'), None)
    if multires is None or multires.total_levels != 1:
        raise ValueError("Expected the Studio hand with one multires level")
    multires.levels = 1
    original.location = (0., 0., 0.)
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    data = bpy.data.meshes.new_from_object(original.evaluated_get(graph),
                                           preserve_all_data_layers=True, depsgraph=graph)
    if len(data.vertices) != 3300 or not data.uv_layers:
        raise ValueError("The evaluated hand topology or UV map changed")
    original.hide_render = original.hide_viewport = True
    original["Source"] = "Blender Studio and contributors | Human Base Meshes 1.4.1 | CC0"
    return data


@dataclass
class Digit:
    name: str
    joints: tuple
    up: V

    def __post_init__(self):
        self.bones = tuple(f"{self.name} {i+1}" for i in range(3))
        spans = [b-a for a, b in zip(self.joints, self.joints[1:])]
        self.lengths = [step.length for step in spans]
        self.axes = [step.normalized() for step in spans]

    def project(self, point):
        """Return distance, continuous joint phase and the nearest axis point."""
        best = None
        for i, (axis, length) in enumerate(zip(self.axes, self.lengths)):
            delta = point - self.joints[i]
            t = delta.dot(axis) / length
            u = min(1., max(0., t))
            center = self.joints[i] + axis*(length*u)
            distance = (point-center).length
            if best is None or distance < best[0]:
                phase = t if i == 0 and t < 0 else i + u
                best = distance, phase, center
        return best


def _bones(arm, digits, forearm):
    view = bpy.context.view_layer
    view.update()
    previous = view.objects.active
    view.objects.active = arm
    arm.select_set(True)
    try:
        bpy.ops.object.mode_set(mode='EDIT')
        bones = arm.data.edit_bones
        palm = bones.new("Palm")
        palm.head, palm.tail = (0., 0., 0.), (0., .071, 0.)
        sleeve = bones.new("Forearm")
        sleeve.head, sleeve.tail, sleeve.parent = palm.head, forearm, palm
        for digit in digits:
            parent = palm
            for i, name in enumerate(digit.bones):
                bone = bones.new(name)
                bone.head, bone.tail = digit.joints[i:i+2]
                bone.parent = parent
                bone.use_connect = i > 0
                bone.align_roll(digit.up)
                parent = bone
    finally:
        if arm.mode == 'EDIT':
            bpy.ops.object.mode_set(mode='OBJECT')
        arm.select_set(False)
        view.objects.active = previous
    for bone in arm.pose.bones:
        bone.rotation_mode = 'QUATERNION'
    arm.data.display_type = 'STICK'
    arm.show_in_front = True


def _profile(digits, point):
    ranks = [(digit.project(point), digit) for digit in digits]
    (distance, phase, center), digit = min(ranks, key=lambda x: x[0][0])
    # Blend through the palm behind the first joint. Keep adjacent fingers
    # independent distal to their shared web, including the opposing thumb.
    radius = .019 if digit.name == "Thumb" else .013
    active = ease(phase, -.24, .29) * (1 - ease(distance, radius, radius + .009))
    # A percentage of each bone gave the shorter section only about 5 mm
    # of bending room on the inside of the index joint. Share that turn
    # across a symmetric strip of skin measured along the hinge bisector.
    bisector = (digit.axes[0] + digit.axes[1]).normalized()
    along = (point - digit.joints[1]).dot(bisector)
    width = min(.0175, .64*digit.lengths[1])
    distal = ease(phase, 1.78, 2.22)
    bent = max(distal, ease(along, -width, width))
    weight = {"Palm": 1. - active, digit.bones[0]: active*(1-bent),
              digit.bones[1]: active*(bent-distal), digit.bones[2]: active*distal}
    arm = 1 - ease(point.y, -.023, .017)
    if arm:
        weight = {k: v*(1-arm) for k, v in weight.items()}
        weight["Forearm"] = arm
    return digit, phase, center, distance, weight


def _blend_webs(rig, profiles):
    """Share motion through connected palm skin without bridging separate digits."""
    data = rig.body.data
    links = [[] for _ in data.vertices]
    for edge in data.edges:
        i, j = edge.vertices
        links[i].append(j)
        links[j].append(i)
    blend, saddle = {}, {}
    for v, profile in zip(data.vertices, profiles):
        # Pin the calibrated distal patches and preserve the wrist transition.
        if any(name.endswith(" 3") and strength > 0. for name, strength in profile.items()):
            continue
        p = v.co
        distance = min((p-centre).length for centre in rig.webs.values())
        web = 1 - ease(distance, .008, .034)
        palm = ease(p.y, .023, .054)*(1 - ease(p.y, .074, .109))
        amount = max(.87*web, .52*palm)
        if amount > 0.:
            blend[v.index] = amount
        # The supporting thumb spreads against a fixed index. Distribute
        # that pull into the palm on both sides of the measured first web.
        # The tapping hand and all distal pressure vertices stay unchanged.
        if rig.left:
            extent = (p-rig.webs["Thumb/Index"]).length
            if extent < .032:
                saddle[v.index] = .83*(1 - ease(extent, .013, .032))
    # Diffuse on the sculpt's own edges. Close opposing surfaces have no
    # influence unless they are connected through the fold of the web.
    for step in range(25 if saddle else 13):
        previous = profiles.copy()
        region = blend if step < 13 else saddle
        for i, t in region.items():
            weights = {k: (1-t)*w for k, w in previous[i].items()}
            for j in links[i]:
                for k, w in previous[j].items():
                    if w:
                        weights[k] = weights.get(k, 0.) + t*w/len(links[i])
            profiles[i] = weights


def _dorsum(rig, p):
    """Fan the raised extensor paths into separate metacarpal heads."""
    ridge = 0.
    blend = ease(p.y, -.012, .080)
    for i, d in enumerate(rig.digits[1:]):
        base = d.joints[0]
        path = base.x*(.43 + .57*blend) + .0021*sin(pi*blend + .26*i)*rig.sign
        width = (.0037, .0034, .0031, .0033)[i]
        across = (p.x-path)/width
        ridge += (1., 1.16, .78, .62)[i]*exp(-across*across)
    ridge *= ease(p.y, -.021, .015)*(1 - ease(p.y, .061, .082))
    # A shallow hollow bounded by two tendon paths on the thumb side.
    x = rig.sign*p.x
    along = ease(p.y, .001, .052)
    inner, outer = .018 + .011*along, .026 + .018*along
    hollow = .47*exp(-((x-inner)/.0032)**2) + .58*exp(-((x-outer)/.0036)**2)
    hollow -= .54*exp(-((x-(inner+outer)/2)/.0052)**2)
    return ridge + hollow*ease(p.y, -.012, .009)*(1 - ease(p.y, .037, .059))


def _anatomy(rig):
    """Sculpt restrained form on the Studio relief and paint in its rest space."""
    obj = rig.body
    data = obj.data
    attributes = data.attributes
    for name, kind in (("Dermal position", "FLOAT_VECTOR"), ("Dermal planes", "FLOAT_VECTOR"),
                       ("Circulation", "FLOAT_COLOR"),
                       ("Flexion", "FLOAT_VECTOR"), ("Ridge influence", "FLOAT"),
                       ("Pressure area", "FLOAT")):
        attributes.new(name, kind, "POINT")
    groups = {b.name: obj.vertex_groups.new(name=b.name) for b in rig.arm.data.bones}
    profiles = []
    normals = [v.normal.copy() for v in data.vertices]
    for v, normal in zip(data.vertices, normals):
        p = v.co.copy()
        digit, phase, center, distance, weights = _profile(rig.digits, p)
        profiles.append(weights)
        finger = (1 - ease(distance, .012, .023))*ease(phase, -.40, .16)
        dorsal = ease(normal.z*(1-finger) + normal.dot(digit.up)*finger, -.12, .72)
        # A continuous phase-zero stripe across the back in W02 came from
        # treating the knuckles as flexion lines. Give each a local oval
        # and reserve the fine paired folds for the two finger joints.
        index = DIGITS.index(digit.name)
        axis = digit.axes[0]
        across = axis.cross(digit.up).normalized()
        offset = p - digit.joints[0]
        lateral = offset.dot(across)
        along = offset.dot(axis) - (.001, .0014, -.0017, .0023, -.002)[index]
        breadth = (.0072, .006, .0065, .0057, .0052)[index]
        knuckle = exp(-(along/.0087)**2 - (lateral/breadth)**2)
        knuckle *= (1 - ease(distance, .016, .025))*(.56, 1., 1.12, .87, .73)[index]
        fold = finger*ease(phase, .31, .70)*(1 - ease(phase, 2.24, 2.49))
        joint = exp(-((phase-round(phase))/.145)**2)*fold
        tendon = dorsal*_dorsum(rig, p)
        vein = exp(-((p.x + rig.sign*.006 + .008*sin(58*p.y + rig.sign))/.0022)**2)
        branch = p.x - rig.sign*(.43*p.y - .019) + .002*sin(155*p.y + rig.sign)
        vein += .62*exp(-(branch/.0018)**2)*ease(p.y, .009, .032)
        vein *= dorsal*ease(p.y, -.04, 0.)*(1 - ease(p.y, .035, .068))
        delta = normal*(.00078*tendon + .00024*vein + .0023*knuckle*dorsal
                        + .00081*joint*(2*dorsal - 1))
        pad = ease(phase, 2.3, 2.78) * (1 - ease(normal.dot(digit.up), -.32, .23))
        nail_axis = digit.axes[-1].cross(digit.up).normalized()
        whorl = (((p-center).dot(nail_axis) + rig.sign*.00073)**2
                 + ((phase - 2.69)*digit.lengths[2]*.74)**2)**.5
        # Shorter creases on the dorsal surface. Offset their centres and
        # curve the ends across each digit without repeating a stamped line.
        phase += (.034 + .013*sin(index*2.7 + rig.sign))*sin(lateral*240 + index)
        fold *= (1 - .16*dorsal)*(.85 + .15*cos(lateral*455 + phase*5.7))
        # A short oblique furrow inside the opposing thumb. Keep it
        # separate from both the long palm lines and the fingertip folds.
        web = (p-rig.webs["Thumb/Index"]).length
        if web < .024 and phase < 1.65:
            rise = p.y-.060
            phase = (rig.sign*p.x-.041-.54*rise+13*rise*rise)/.043
            fold = (.69 - .34*dorsal)*(1 - ease(web, .009, .024))
        if abs(p.y) < .02:
            phase = (p.y + .0013*sin(92*p.x + rig.sign))/.012
            fold = (1 - ease(abs(p.y), .009, .020))*(.62 - .42*dorsal)
        elif p.y < .071 and finger < .1 and normal.z < 0:
            # The transverse palmar creases rise towards the outer knuckles.
            u = rig.sign*p.x/.038
            phase = (p.y + .010*sin(1.7*u) - .043 - .004*u*u)/(.021 - .003*u)
            fold = .52*ease(p.y, .025, .038)*(1 - ease(p.y, .061, .071))
            fold *= 1 - ease(abs(u), .63, 1.)
        warmth = .24*joint + .27*knuckle*dorsal + .14*pad
        palm = (1 - dorsal)*ease(p.y, -.02, .014)
        color = (.416 + .064*palm + .055*warmth - .085*vein,
                 .202 + .034*palm - .134*warmth - .014*vein,
                 .143 + .025*palm - .058*warmth + .009*vein, 1.)
        attributes["Dermal position"].data[v.index].vector = p
        planes = (normal.z**4, normal.x**4, normal.y**4)
        total = sum(planes)
        if total < 1e-8:
            raise ValueError(f"Missing rest normal on {rig.side} skin vertex {v.index}")
        attributes["Dermal planes"].data[v.index].vector = tuple(a/total for a in planes)
        attributes["Circulation"].data[v.index].color = color
        attributes["Flexion"].data[v.index].vector = (phase, fold, whorl)
        attributes["Ridge influence"].data[v.index].value = pad
        attributes["Pressure area"].data[v.index].value = pad if digit.name in rig.contacts else 0.
        v.co = p + delta
    _blend_webs(rig, profiles)
    for index, weights in enumerate(profiles):
        for name, strength in weights.items():
            if strength > 0.:
                groups[name].add([index], strength, 'REPLACE')
    data.update()


@contextmanager
def evaluated(obj):
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    final = obj.evaluated_get(graph)
    mesh = final.to_mesh(preserve_all_data_layers=True, depsgraph=graph)
    try:
        yield mesh
    finally:
        final.to_mesh_clear()


def _cup_surface(data, rest, held, mobility, pull):
    """Cup the posed skin while sharing tension along connected edges."""
    links = []
    for edge in data.edges:
        i, j = edge.vertices
        a, b = mobility.get(i, 0.), mobility.get(j, 0.)
        if a + b > 0.:
            rate = .74 / max(.7, a + b)
            links.append((i, j, (rest[i]-rest[j]).length, a*rate, b*rate))

    goal = {i: held[i] + pull*w for i, w in mobility.items()}
    points = [goal.get(i, p).copy() for i, p in enumerate(held)]
    # Avoid a tight pinch at the border of the moving patch. The weak
    # attraction to the cupped pose leaves room for the web to unfold.
    for _ in range(32):
        for i, target in goal.items():
            points[i] = points[i].lerp(target, .018)
        for i, j, length, a, b in links:
            across = points[j] - points[i]
            d = across.length
            if d > 1e-8 and not .83*length <= d <= 1.16*length:
                change = across*((d - min(1.16*length, max(.83*length, d)))/d)
                points[i] += change*a
                points[j] -= change*b
    return points


def fit_web(rig, palm):
    """Fit the loaded first web once, then store a native pre-armature corrective."""
    obj = rig.body
    rest = [v.co.copy() for v in obj.data.vertices]
    anchor = rig.webs["Thumb/Index"]
    mobility = {}
    for v in obj.data.vertices:
        radius = (v.co-anchor).length
        if radius >= .041:
            continue
        weights = {obj.vertex_groups[g.group].name: g.weight for g in v.groups}
        # Diffusion leaves traces of the distal weights well inside the
        # palm. Taper before the first substantial tip influence and keep
        # all calibrated pad vertices pinned.
        distal = sum(w for name, w in weights.items() if name.endswith(" 3"))
        second = sum(w for name, w in weights.items() if name.endswith(" 2"))
        move = (1 - ease(radius, .009, .041))*(1 - ease(second, .25, .79))
        move *= 1 - ease(distal, .003, .075)
        move *= ease(v.co.x, .013, .028)*(1 - ease(v.co.y, .083, .102))
        if move > 0.:
            mobility[v.index] = move

    if not mobility:
        raise ValueError("Missing mobile skin around the left thumb saddle")
    key = obj.shape_key_add(name="First web cup", from_mix=False)
    key.value = 0.
    smooth = obj.modifiers["Final curvature"]
    enabled = smooth.show_viewport

    def cage():
        obj.data.shape_keys.update_tag()
        with evaluated(obj) as mesh:
            if len(mesh.vertices) != len(rest):
                raise ValueError("Check the Studio cage before fitting the first web")
            return [v.co.copy() for v in mesh.vertices]

    try:
        # Shape keys run before skinning. Measure each local basis in the
        # actual volume-preserving armature with three 1 mm displacements.
        smooth.show_viewport = False
        held = cage()
        pull = palm.inverted() @ V((-.001, -.012, -.0035))
        cupped = _cup_surface(obj.data, rest, held, mobility, pull)
        axes = []
        key.value = 1.
        for step in (V((.001, 0, 0)), V((0, .001, 0)), V((0, 0, .001))):
            for i in mobility:
                key.data[i].co = rest[i] + step
            axes.append(cage())
        for i in mobility:
            basis = Matrix(tuple((p[i]-held[i])*1000 for p in axes)).transposed()
            if not .95 < basis.determinant() < 1.05:
                raise ValueError(f"Check the held first web deformation at vertex {i}")
            delta = basis.inverted() @ (cupped[i]-held[i])
            key.data[i].co = rest[i] + delta
    finally:
        key.value = 0.
        smooth.show_viewport = enabled
    return key


class Hand:
    def __init__(self, base, collection, materials, left, hero):
        self.left, self.hero, self.collection = left, hero, collection
        self.side = "Left" if left else "Right"
        self.sign = 1 if left else -1
        self.contacts = ("Thumb", "Index", "Middle") if left else ("Index",)
        self.forearm = _neutral(self.sign, (4.65, -10.71, 75.96))
        self.webs = {name: _neutral(self.sign, point) for name, point in WEBS.items()}
        self.digits = []
        for name in DIGITS:
            path = tuple(_neutral(self.sign, xyz) for xyz in LANDMARKS[name])
            x, y, z = NAIL_NORMALS[name]
            up = V((self.sign*x, -z, -y)).normalized()
            self.digits.append(Digit(name, path, up))

        self.root = self._object(self.side + " | Wrist", None)
        self.root.empty_display_size = .018
        self.root.rotation_mode = 'QUATERNION'
        armature = bpy.data.armatures.new(self.side + " | Digits")
        self.arm = self._object(armature.name, armature)
        self.arm.parent = self.root
        _bones(self.arm, self.digits, self.forearm)
        data = base.copy()
        data.name = self.side + " | Studio relief"
        # The right thumb points towards -X with palm down and fingers pointing
        # forward. Bake the reflection into the left mesh, never its rig scale.
        frame = Matrix(((self.sign, 0, 0), (0, 0, -1), (0, -1, 0)))
        data.transform((frame*SCALE).to_4x4() @ Matrix.Translation(-WRIST*.001))
        if left:
            data.flip_normals()
        for polygon in data.polygons:
            polygon.use_smooth = True
        data.update()
        material, self.pressure = skin.complexion(self.side, materials.detail)
        self.body = self.attach(data, None, (material,), 2 if hero else 1)
        _anatomy(self)
        self.body.shape_key_add(name="Studio with tendons")
        self.pads = {}
        self.sleeve = skin.sleeve(self, materials.wool)
        with evaluated(self.body) as rest:
            self.nails = list(skin.nails(self, materials, rest))

    def _object(self, label, data):
        obj = bpy.data.objects.new(label, data)
        self.collection.objects.link(obj)
        return obj

    def attach(self, data, bone, materials, levels):
        obj = self._object(data.name, data)
        obj.parent = self.root
        for material in materials:
            data.materials.append(material)
        if bone:
            group = obj.vertex_groups.new(name=bone)
            group.add(list(range(len(data.vertices))), 1., 'REPLACE')
        deform = obj.modifiers.new("Anatomical controls", 'ARMATURE')
        deform.object = self.arm
        deform.use_deform_preserve_volume = True
        smooth = obj.modifiers.new("Final curvature", 'SUBSURF')
        smooth.levels = smooth.render_levels = levels
        return obj
