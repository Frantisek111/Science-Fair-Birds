"""Body-space landmarks, rest skin and native controls of one adult Parus major."""
from bisect import bisect_right
from math import cos, exp, pi, sin, tau

import bpy
from mathutils import Matrix, Vector

from .contract import CONTACT, LAUNCH, SECOND_CONTACT
from .motion import BILL, EYES, KERNEL, NECK, SHOULDERS, TAIL, TIP, Performance, ease


def rgb(code):
    """Linear reflectance from three sRGB bytes."""
    def linear(channel):
        x = channel / 255.
        return x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4
    return Vector(tuple(linear(c) for c in bytes.fromhex(code)))


class Shell:
    """Accumulate oriented rows, each sample carrying its own rest pigment."""

    def __init__(self):
        self.points = []
        self.colors = []
        self.faces = []

    def strip(self, rows, *, loop=True, caps=False, reverse=False):
        start = len(self.points)
        width = len(rows[0])
        for i, row in enumerate(rows):
            if len(row) != width:
                raise ValueError("Surface rows must have the same topology")
            for point, color in row:
                self.points.append(point)
                self.colors.append(color)
            if i:
                for j in range(width if loop else width-1):
                    a = start + (i-1)*width
                    p, q = a+j, a+(j+1) % width
                    quad = (p, q, q+width, p+width)
                    self.faces.append(quad[::-1] if reverse else quad)
        if caps:
            front = tuple(range(start, start+width))
            back = tuple(range(len(self.points)-width, len(self.points)))
            self.faces.extend((front, back[::-1]) if reverse else (front[::-1], back))


def material(name, roughness, *, grain=0., bump=0., coat=0., grain_axes=None,
             grain_attribute="Rest", keratin=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Specular IOR Level"].default_value = .19 if coat else .33
    if coat:
        # A single wet outer surface supplies the catchlight. Keep the
        # broader reflection on the pigmented tissue beneath it subdued.
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = .104
        bsdf.inputs["Coat IOR"].default_value = 1.376

    def node(kind, x, y):
        item = nodes.new("ShaderNode"+kind)
        item.location = (x, y)
        return item

    ink = node("Attribute", -700, 360)
    ink.attribute_name = "Pigment"
    color = ink.outputs["Color"]
    if keratin:
        # A continuous surface can turn from compliant tissue into a dry
        # shield or polished horn without a material seam at a ring of faces.
        layer = node("Attribute", -710, 680)
        layer.attribute_name = "Keratin"
        channels = node("SeparateXYZ", -430, 680)
        links.new(layer.outputs["Vector"], channels.inputs["Vector"])
        if not grain:
            links.new(channels.outputs["X"], bsdf.inputs["Roughness"])
        links.new(channels.outputs["Y"], bsdf.inputs["Subsurface Weight"])
        links.new(channels.outputs["Z"], bsdf.inputs["Specular IOR Level"])
        bsdf.inputs["Subsurface Scale"].default_value = .00019
        bsdf.inputs["Subsurface Radius"].default_value = (1., .61, .38)
    if grain:
        rest = node("Attribute", -980, 30)
        rest.attribute_name = grain_attribute
        coords = rest.outputs["Vector"]
        if grain_axes is not None:
            rest.location.x -= 235
            scale = node("VectorMath", -980, 30)
            scale.operation = 'MULTIPLY'
            links.new(coords, scale.inputs[0])
            scale.inputs[1].default_value = grain_axes
            coords = scale.outputs["Vector"]
        noise = node("TexNoise", -720, 30)
        links.new(coords, noise.inputs["Vector"])
        noise.inputs["Scale"].default_value = grain
        noise.inputs["Detail"].default_value = 2.
        noise.inputs["Roughness"].default_value = .56
        if keratin:
            # The same fine furrows break up the reflection on a scale or
            # bill as the animal turns. Sample in rest space through flexion.
            grain_gloss = node("Math", -455, 96)
            grain_gloss.operation = 'MULTIPLY_ADD'
            links.new(noise.outputs["Fac"], grain_gloss.inputs[0])
            grain_gloss.inputs[1].default_value = -.184
            grain_gloss.inputs[2].default_value = .092
            rough = node("Math", -174, 520)
            rough.operation = 'ADD'
            rough.use_clamp = True
            links.new(channels.outputs["X"], rough.inputs[0])
            links.new(grain_gloss.outputs[0], rough.inputs[1])
            links.new(rough.outputs[0], bsdf.inputs["Roughness"])
        mix = node("MixRGB", -420, 360)
        mix.blend_type = 'MULTIPLY'
        mix.inputs[0].default_value = .29
        links.new(color, mix.inputs[1])
        links.new(noise.outputs["Fac"], mix.inputs[2])
        color = mix.outputs[0]
        relief = node("Bump", -295, -180)
        relief.inputs["Distance"].default_value = bump
        relief.inputs["Strength"].default_value = .28
        links.new(noise.outputs["Fac"], relief.inputs["Height"])
        links.new(relief.outputs["Normal"], bsdf.inputs["Normal"])
    links.new(color, bsdf.inputs["Base Color"])
    return mat


def keratin_finish(obj, values):
    """Local roughness, scattering weight and specular level in vertex order."""
    if len(values) != len(obj.data.vertices):
        raise ValueError(f"{obj.name} needs one keratin sample per vertex")
    layer = obj.data.attributes.new("Keratin", 'FLOAT_VECTOR', 'POINT')
    layer.data.foreach_set("vector", [v for sample in values for v in sample])
    return obj


def shape(obj, name, points):
    if obj.data.shape_keys is None:
        obj.shape_key_add(name="Basis", from_mix=False)
    key = obj.shape_key_add(name=name, from_mix=False)
    key.data.foreach_set("co", [c for p in points for c in p])
    return key


def animate(item, field, value, frame):
    setattr(item, field, value)
    item.keyframe_insert(data_path=field, frame=frame)


def hook(obj, control, pivot, weights, name):
    """Give the control origin in the mesh's aligned rest coordinates."""
    if len(weights) != len(obj.data.vertices):
        raise ValueError(f"{name} requires one weight per rest vertex")
    group = obj.vertex_groups.new(name=name)
    buckets = {}
    for i, weight in enumerate(weights):
        level = round(max(0., min(1., weight))*1024)
        if level:
            buckets.setdefault(level, []).append(i)
    for level, indices in buckets.items():
        group.add(indices, level/1024., 'REPLACE')
    mod = obj.modifiers.new(name, 'HOOK')
    mod.object = control
    mod.vertex_group = group.name
    mod.matrix_inverse = Matrix.Translation(-pivot)
    mod.center = pivot
    mod.falloff_type = 'NONE'
    mod.strength = 1.
    return mod


# Millimetres along X. Each station gives crown, keel, lateral radius.
# One uninterrupted profile runs from the caudal coverts to the forehead.
_BODY = (
    (-36, -6.5, -8, .45), (-32, -1, -9.75, 6), (-28, 3, -10.52, 9.1),
    (-23, 6.46, -11.76, 11.7), (-17, 9.94, -13.72, 13.5),
    (-11, 12.32, -15.96, 14.66), (-4, 14.15, -17.73, 15.72),
    (1, 15.48, -18.36, 16.15), (6, 17.68, -17.75, 15.65),
    (10, 20.17, -15.82, 14.55), (13.5, 22.53, -12.64, 13.26),
    (17.25, 24.36, -8.13, 12.20), (20.45, 25.29, -3.32, 11.97),
    (23, 25.34, .4, 11.49), (26, 24.77, 3, 10.52),
    (28.5, 23.21, 4.7, 9.14), (30.75, 20.85, 6.69, 7.06),
    (32.44, 17.91, 9.12, 4.16), (33.45, 15.08, 11.1, 1.9),
    (34.6, 13.4, 12.4, .48),
)
_CHEEK = (
    (11.8, 12.8, 12.8), (13.7, 9.8, 15.69), (17., 7.31, 16.3),
    (20., 6.82, 15.9), (23.5, 7.21, 14.15), (26., 8.16, 13.7),
    (29., 10.1, 13.28), (32.6, 12.45, 12.45),
)


def _section(stations, x):
    """Slope-limited Hermite interpolation keeps the crown and bill join smooth."""
    i = max(0, min(len(stations)-2, bisect_right(stations, (x, float('inf')))-1))
    a, b = stations[i:i+2]
    span = b[0]-a[0]
    t = max(0., min(1., (x-a[0])/span))

    def slope(k, j):
        l, m, r = stations[max(0, k-1)], stations[k], stations[min(k+1, len(stations)-1)]
        if l == m or m == r:
            return (r[j]-l[j])/(r[0]-l[0])
        u = (m[j]-l[j])/(m[0]-l[0])
        v = (r[j]-m[j])/(r[0]-m[0])
        return 2.*u*v/(u+v) if u*v > 0 else 0.

    return tuple(a[j] + (b[j]-a[j])*t*t*(3.-2.*t)
                 + span*t*(1.-t)*((1.-t)*slope(i, j)-t*slope(i+1, j))
                 for j in range(1, len(a)))


def _point(x, section, angle):
    top, bottom, width = section
    c, s = cos(angle), sin(angle)
    z = .5*(top+bottom+(top-bottom)*c)
    y = -s*width*(1.-.048*c)
    # Soft thigh covers on either side of the keel. The ocular recess
    # follows the narrowing forehead, with a much slighter brow above.
    thigh = exp(-((x+5.25)/7.84)**2-((abs(y)-8.22)/4.51)**2)*ease(-.21, -.79, c)
    # Let the breast round into the keel between the two thigh covers.
    # Keep the centreline and maximum flank radius used by the mantle.
    thigh *= 1.-.61*ease(0., 6.6, abs(y))*exp(-((x-1.)/7.)**2)
    z -= 3.66*thigh
    socket = exp(-((x-25.)/2.5)**2-((z-16.)/2.44)**2)
    brow = exp(-((x-24.65)/3.2)**2-((z-18.7)/1.13)**2)
    y += s*(.75*socket-.34*brow)
    return Vector((x*.001, y*.001, z*.001))


_CAP, _BIB, _BLUE = rgb("141e2b"), rgb("151923"), rgb("2d3e51")
_CHEEK_WHITE, _NAPE = rgb("eeeee8"), rgb("ced0bc")
_MANTLE, _RUMP = rgb("747e47"), rgb("617385")
_BREAST, _FLANK, _VENT = rgb("e7cc45"), rgb("bfb469"), rgb("dbd6bc")


def _pigment(point, cheek):
    x, y, z = point*1000.
    jitter = .078*sin(1.41*x+.8*y-.4*z)+.047*sin(2.28*y+4.3*z)
    u = abs(y)+jitter
    flank = _BREAST.lerp(_FLANK, ease(4., 15., u)*.82)
    thigh = exp(-((x+6.)/8.5)**2)*ease(-10., -18., z)*ease(4.5, 8., u)
    flank = flank.lerp(_VENT, max(ease(-10., -25., x), .94*thigh))
    back = _MANTLE.lerp(_RUMP, max(ease(-15., -29., x), .31*ease(8., 15., u)))
    coat = flank.lerp(back, ease(-1.5, 3., z+jitter+.13*max(0., -x)))
    # The collar ends well above the keel. Let yellow intrude in small
    # groups along one side, then the other, before the widening at X -8.
    pinch = ease(-1.6, -7.1, z)
    band = pinch*ease(0., 8., x)
    width = 3.04 + 1.96*exp(-((x+8.)/8.1)**2) - .31*band
    width += 1.31*ease(4., 17., x)*(1.-pinch)
    width += 7.72*ease(-7.65, .2, z)*ease(8.7, 16.3, x)
    width += .14*sin(.91*x-.37*z)+.09*sin(1.7*z+.3*y)
    centre = band*(.32*sin(.56*x+.16*z)+.14*sin(1.53*z-.48*x))
    stripe = ease(.5, -.5, abs(y-centre)+jitter-width)
    tie = stripe*ease(1., -3., z)*ease(-26., -18., x)
    coat = coat.lerp(_BIB, tie)
    hood = ease(-.65, .65, x+.32*z-12.5+jitter)
    # The hood otherwise repaints the whole upper breast black below the
    # cheeks even when the underlying stripe has already narrowed.
    hood *= max(stripe, ease(-2.2, -.55, z+.51*jitter))
    # Subdued slate at the throat and over the brow, separate from the
    # highlights contributed by the directional groom and the sky.
    throat = exp(-((z-3.)/5.5)**2-((x-18.)/7.)**2)
    crown = ease(17., 25., z)*ease(4., 12., x)
    dark = _BIB.lerp(_CAP, ease(5., 19., z))
    dark = dark.lerp(_BLUE, .21*throat+.17*crown)
    coat = coat.lerp(dark, hood)
    nape = ((x-8.5)/2.75)**2 + (u/4.5)**2
    coat = coat.lerp(_NAPE, ease(1.18, .67, nape)*ease(16., 19., z))
    low, high = cheek
    margin = min(z-low, high-z, x-11.8, 32.6-x, u-2.)+jitter
    return coat.lerp(_CHEEK_WHITE, ease(-.49, .49, margin))


class Bird:
    neck, eyes, bill, shoulders, tail = NECK, EYES, BILL, SHOULDERS, TAIL
    rings, sides = 221, 176
    x_range = (-.036, .0346)

    def __init__(self, ctx):
        self.collection = bpy.data.collections.new("Parus major | Male")
        ctx.scene.collection.children.link(self.collection)
        self.pose = Performance(ctx)
        self.body = self.empty("Thorax | Flight")
        self.head = self.empty("Atlas | Attention", self.body, NECK)
        self._skin()

    def empty(self, name, parent=None, location=(0., 0., 0.)):
        obj = bpy.data.objects.new(name, None)
        self.collection.objects.link(obj)
        obj.empty_display_size = .002
        obj.parent, obj.location = parent, location
        return obj

    def mesh(self, name, shell, mat, parent, location=(0., 0., 0.)):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(shell.points, [], shell.faces)
        mesh.update()
        mesh.polygons.foreach_set("use_smooth", [True]*len(mesh.polygons))
        ink = mesh.attributes.new("Pigment", 'FLOAT_COLOR', 'POINT')
        ink.data.foreach_set("color", [v for color in shell.colors for v in (*color, 1.)])
        rest = mesh.attributes.new("Rest", 'FLOAT_VECTOR', 'POINT')
        rest.data.foreach_set("vector", [v for p in shell.points for v in p])
        mesh.materials.append(mat)
        obj = bpy.data.objects.new(name, mesh)
        self.collection.objects.link(obj)
        obj.parent, obj.location = parent, location
        return obj

    def bind(self, obj, weights):
        if obj.parent != self.body:
            raise ValueError("Groom vertices must be in thorax rest space")
        return hook(obj, self.head, NECK, weights, "Atlas influence")

    @staticmethod
    def surface(x, a):
        return _point(1000.*x, _section(_BODY, 1000.*x), a)

    @staticmethod
    def weight(point):
        x, _, z = point*1000.
        return round(1024*ease(5., 20., x+.55*(z-9.)))/1024.

    def _skin(self):
        shell, rows = Shell(), []
        low, high = self.x_range
        for i in range(self.rings):
            x = 1000.*(low+(high-low)*.5*(1.-cos(pi*i/(self.rings-1))))
            section, cheek = _section(_BODY, x), _section(_CHEEK, x)
            row = []
            for j in range(self.sides):
                p = _point(x, section, tau*j/self.sides)
                row.append((p, _pigment(p, cheek)))
            rows.append(row)
        shell.strip(rows, caps=True)
        self.colors = shell.colors
        self.weights = [self.weight(v) for v in shell.points]
        self.skin = self.mesh("Continuous undercoat", shell,
                              material("Down | Ground", .82, grain=2870., bump=.000036),
                              self.body)
        neck = self.skin.data.attributes.new("Neck", 'FLOAT', 'POINT')
        neck.data.foreach_set("value", self.weights)
        self.bind(self.skin, self.weights)

    def eye_world(self, frame, side=0):
        return self.pose(frame).head_world(self.eyes[side])

    def foot_world(self, frame, side=0):
        return self.pose(frame).feet[side].position


def build(ctx):
    from . import face, feet

    bird = Bird(ctx)
    head = face.Face(ctx, bird)
    legs = feet.Legs(bird)
    for frame in ctx.frames:
        p = bird.pose(frame)
        animate(bird.body, "location", p.position, frame)
        animate(bird.body, "rotation_euler", p.rotation, frame)
        animate(bird.head, "rotation_euler", p.look, frame)
        head.key(frame, p)
        legs.key(frame, p)
    return bird


def verify(ctx, subdivisions=4):
    """Optional Windows diagnostic. Use a freshly built Study with ctx.bird set."""
    from .feet import check_contact

    if not isinstance(subdivisions, int) or subdivisions < 2:
        raise ValueError("Check at least one subframe between pictures")
    bird = ctx.bird
    before = ctx.scene.frame_current, ctx.scene.frame_subframe
    flight = [bird.pose(i) for i in range(LAUNCH, CONTACT+1)]
    elapsed = flight[-1].seconds-flight[0].seconds
    strokes = (flight[-1].phase-flight[0].phase)/tau
    if abs(elapsed-.4020283) > 1.e-6 or abs(strokes-7.07) > 1.e-6:
        raise ValueError("Check integrated action time and wing reversals")
    for a, b in zip(flight, flight[1:]):
        if not (a.seconds < b.seconds and a.phase < b.phase):
            raise ValueError("Clock stopped or reversed in flight")
    result = dict(flight_s=elapsed, strokes=strokes, anchor_frames=[], max_error_m=0.)
    try:
        result["sweeps"] = check_contact(ctx, subdivisions)
        bite = bird.pose.bite
        checks = {ctx.frame, ctx.first, ctx.last, 411, LAUNCH, 574, 608, 609,
                  CONTACT, CONTACT+1, SECOND_CONTACT, 689, 710, bite-1, bite,
                  bite+1, bird.pose.capture, bird.pose.depart}
        # Backwards seeks catch evaluation dependencies on the previous frame.
        for frame in sorted(checks, reverse=True):
            if not ctx.first <= frame <= ctx.last:
                continue
            ctx.scene.frame_set(frame)
            graph = bpy.context.evaluated_depsgraph_get()
            pose = bird.pose(frame)
            targets = [(bird.tip, pose.head_world(TIP))]
            targets.extend(zip(bird.eye_targets, map(pose.head_world, EYES)))
            if ctx.product is not None and abs(frame-bite) <= 1:
                targets.append((ctx.product.kernel, KERNEL))
            errors = [(obj.evaluated_get(graph).matrix_world.translation-p).length
                      for obj, p in targets]
            skin = bird.skin.evaluated_get(graph)
            for i in range(0, len(bird.weights), 113):
                p = bird.skin.data.vertices[i].co
                expected = pose.body_world(p).lerp(pose.head_world(p), bird.weights[i])
                actual = skin.matrix_world @ skin.data.vertices[i].co
                errors.append((expected-actual).length)
            if max(errors) > .000003:
                raise ValueError(f"Check neck, eye, bill or kernel at {frame}, error {max(errors)} m")
            result["anchor_frames"].append(frame)
            result["max_error_m"] = max(result["max_error_m"], max(errors))
        return result
    finally:
        ctx.scene.frame_set(before[0], subframe=before[1])
