"""Editable remiges, rectrices and coverts. Dimensions for template construction are mm."""
from math import cos, pi, sin, sqrt, tau
from random import Random

import bpy
from mathutils import Vector as V

from .anatomy import rgb
from .groom import smooth


INK = rgb("272a30")
SLATE = rgb("505d6b")
ASH = rgb("808f9b")
MOSS = rgb("7a8043")
CHALK = rgb("deded5")
SILVER = rgb("bfc3c4")
SHAFT = rgb("685d4c")
LONG = {"P", "S", "R"}
LINING = {"Under", "Axillary", "Palm lining"}


def wrist_turn(index, station):
    """Additional millimetres over P01, measured at the barb's shaft origin."""
    # The first primary sits on the hand. Its camber rises under the two
    # outer ends of the bar as the wrist turns. Keep their short roots
    # buried in the forearm and let the rachis lead the whole web round.
    peak = 1.12 if index == 1 else .44 if index == 2 else 0.
    return peak*smooth(.42, .925, station)


def material():
    """The two sides have distinct pigments. Barbs share a bent rest coordinate."""
    mat = bpy.data.materials.new("Parus major | Interlocked pennaceous vane")
    mat.use_nodes = True
    tree = mat.node_tree
    nodes, join = tree.nodes, tree.links.new
    def node(code, x, y):
        n = nodes.new("ShaderNode"+code)
        n.location = x, y
        return n

    face = node("NewGeometry", -1090, 420)
    side = node("MixRGB", -638, 370)
    join(face.outputs["Backfacing"], side.inputs[0])
    for idx, label in enumerate(("Upper vane", "Lining"), 1):
        tint = node("Attribute", -855, 425-180*idx)
        tint.attribute_name = label
        join(tint.outputs["Color"], side.inputs[idx])
    rest = node("Attribute", -1040, -180)
    rest.attribute_name = "Barb field"
    noise = node("TexNoise", -787, -205)
    noise.inputs["Scale"].default_value = 1.
    noise.inputs["Detail"].default_value = 2.
    noise.inputs["Roughness"].default_value = .58
    join(rest.outputs["Vector"], noise.inputs["Vector"])
    # Also resolve groups of coarser branching barbs. A single 86 micron
    # field falls below one pixel in a wider lens, leaving featureless webs.
    # Both textures share the bent, rest-space line of each barb right
    # through the fold and the wing's elastic deflection.
    bundle = node("TexNoise", -785, -578)
    bundle.label = "Groups of interlocked barbs"
    bundle.inputs["Scale"].default_value = .265
    bundle.inputs["Detail"].default_value = 1.65
    bundle.inputs["Roughness"].default_value = .49
    join(rest.outputs["Vector"], bundle.inputs["Vector"])
    grain_field = node("MixRGB", -536, -183)
    grain_field.inputs[0].default_value = .58
    join(noise.outputs["Fac"], grain_field.inputs[1])
    join(bundle.outputs["Fac"], grain_field.inputs[2])
    modulation = node("MapRange", -536, 110)
    modulation.inputs["From Min"].default_value = .26
    modulation.inputs["From Max"].default_value = .74
    modulation.inputs["To Min"].default_value = .53
    modulation.inputs["To Max"].default_value = 1.36
    join(grain_field.outputs[0], modulation.inputs["Value"])
    tone = node("MixRGB", -320, 364)
    tone.blend_type = 'MULTIPLY'
    tone.inputs[0].default_value = .94
    join(side.outputs[0], tone.inputs[1])
    join(modulation.outputs["Result"], tone.inputs[2])
    grain = node("Bump", -336, -105)
    grain.inputs["Strength"].default_value = .22
    grain.inputs["Distance"].default_value = .000023
    join(grain_field.outputs[0], grain.inputs["Height"])
    base = nodes["Principled BSDF"]
    base.location = (-85, 363)
    base.inputs["Roughness"].default_value = .555
    base.inputs["Specular IOR Level"].default_value = .26
    base.inputs["Sheen Weight"].default_value = .071
    join(tone.outputs[0], base.inputs["Base Color"])
    join(grain.outputs[0], base.inputs["Normal"])
    thin = node("BsdfTranslucent", -61, -265)
    join(tone.outputs[0], thin.inputs["Color"])
    weight = node("Attribute", 162, 550)
    weight.attribute_name = "Feather light"
    mix = node("MixShader", 286, 286)
    join(weight.outputs["Fac"], mix.inputs[0])
    join(base.outputs[0], mix.inputs[1])
    join(thin.outputs[0], mix.inputs[2])
    nodes["Material Output"].location = (535, 286)
    join(mix.outputs[0], nodes["Material Output"].inputs["Surface"])
    return mat


def _greater_tip(top, i, t, u, noise):
    """Blue-grey lips meet a broken band of warm pale tips on the outer face."""
    # Count from the wrist to the elbow. Both ends of the bar taper
    # into blue, especially where the innermost vane turns over the back.
    centre = sin(pi*(i-1)/8.)
    lip = smooth(-.46, -.93, u)*smooth(.46, .74, t)
    top = top.lerp(INK, .48-.24*lip+.063*sin(1.83*i))
    top = top.lerp(ASH, .53*lip)
    # The border runs obliquely down each exposed web. Locate it by
    # shaft station so the same barbs stay pale throughout a wingbeat.
    start = .903-.053*centre+.012*cos(2.07*i)+.013*noise
    start += .021*u+.011*sin(2.56*i+u*5.36)
    chalk = smooth(start, start+.036, t)
    seam = smooth(-.85, -.994, u)*smooth(.985, .921, t)
    strength = .674+.213*centre+.048*noise+.046*sin(i*1.95)
    return top.lerp(CHALK, chalk*(strength-.184*seam))


def _tone(kind, i, t, u, noise):
    edge = smooth(.855, .994, abs(u))
    leading = smooth(-.71, -.956, u)
    edge_start = .876+.011*noise-.023*abs(u)+.008*sin(2.56*i+u*5.36)
    end = smooth(edge_start, edge_start+.049, t)
    # P counts from wrist out. S includes the three stepped tertials.
    if kind == "P":
        top = INK.lerp(SLATE, .25*(1.-t)+.19)
        trim = smooth(-.874+.013*noise, -.98, u)*smooth(.14, .45, t)
        trim *= .14+.86*smooth(.99, .766+.079*sin(i*1.41), t)
        top = top.lerp(ASH.lerp(SILVER, .19), (.81+.08*cos(1.7*i))*trim+.023*edge)
        underside = SLATE.lerp(SILVER, .28+.34*t)
    elif kind == "S":
        top = INK.lerp(SLATE, .232+.089*t+.075*sin(1.48*i+.6))
        wear = .021*sin(2.05*i+4.3*t)+.014*noise
        trim = smooth(-.883+wear, -.987+wear, u)*smooth(.14, .41, t)
        # A long pale outer line breaks up before curling around each
        # terminal. A full-width stripe at the bend reads as a staircase.
        last = .788+.070*sin(1.84*i)
        trim *= .132+.868*smooth(.988, last, t)
        if i >= 7:
            # The pale margin thins as it turns around the tip. A white
            # cap on the whole distal surface drew three regular wedges.
            worn = smooth(.922, .998, u)*(.19+.067*noise)
            top = top.lerp(CHALK, .81*max(trim, worn, .084*smooth(.986, .999, t)))
        else:
            pale = SILVER.lerp(ASH, .34+.079*sin(.72*i))
            top = top.lerp(pale, .034*edge+(.58+.084*cos(i*2.7))*trim)
        underside = SLATE.lerp(SILVER, .39+.19*t)
    elif kind == "R":
        top = INK.lerp(SLATE, .62 if i < 4 else .27)
        top = top.lerp(ASH, .52*edge)
        stripe = 0.
        if i == 6:
            stripe = .85*smooth(.16, -.32, u)*smooth(.08, .47, t)
        elif i == 5:
            stripe = .68*leading*smooth(.64, .85, t)
        top = top.lerp(CHALK, stripe)
        underside = SLATE.lerp(CHALK, .31+.62*stripe)
    elif kind == "Axillary":
        top = SLATE.lerp(ASH, .34+.108*noise)
        underside = ASH.lerp(CHALK, .64+.081*noise-.14*abs(u))
        underside = underside.lerp(MOSS, .17*(1.-t))
    elif kind in {"Under", "Palm lining"}:
        # A soft grey lining between wing and shoulder, with subdued tips.
        top = ASH.lerp(SILVER, .28+.107*noise)
        underside = top.lerp(SILVER, .39+.11*sin(1.69*i)-.24*end+.12*noise)
        if kind == "Palm lining":
            underside = underside.lerp(ASH, .21+.31*t+.09*sin(i*1.41))
    elif kind == "Alula":
        top = INK.lerp(ASH, .19+.68*edge)
        underside = SLATE
    elif kind == "Scapular":
        top = MOSS.lerp(SLATE, .107+.38*t*t+.084*noise+.053*sin(2.75*i))
        top *= .914+.095*abs(u)+.085*sin(2.41*i+4.11*t)
        underside = SLATE
    else:
        top = SLATE.lerp(ASH, .26-.17*t+.17*edge+.04*noise)
        if kind == "Greater":
            top = _greater_tip(top, i, t, u, noise)
        elif kind == "Lesser":
            top = top.lerp(MOSS, .09+.24*(1.-t))
        elif kind == "Carpal":
            top = top.lerp(INK, .53-.23*edge)
        underside = ASH.lerp(SILVER, .33+.18*end)
    k = (.84+.15*t+.096*noise)
    return top*k, underside*(k+.065)


class Vane:
    """A cambered sheet, a raised stem and sparse barbs breaking the outline."""

    def __init__(self, kind, i, side, length, width, seed, detailed=True):
        self.kind, self.long = kind, kind in LONG
        self.i, self.side = i, side
        self.length = length
        self.width = width
        self.rng = Random(seed)
        self.phase = self.rng.random()*tau
        self.xyz, self.faces, self.dorsal, self.lining = [], [], [], []
        self.space, self.bleed = [], []
        self.detailed = detailed
        self.outer = smooth(2., 9., i) if kind == "P" else 0.
        self.curve = -.022 - .041*self.outer if kind == "P" else .019*sin(self.phase)
        self.form()
        self.stem()
        self.strays()
        if self.detailed and (kind in LINING or kind in {"Greater", "Scapular", "Lesser", "Median"}):
            self.fringe()

    def point(self, x, y, z, t, u, top, under, bleed):
        self.xyz.append((.001*x, .001*y*self.side, .001*z))
        self.dorsal.extend((*top, 1.))
        self.lining.extend((*under, 1.))
        self.bleed.append(bleed)
        self.space.extend((self.length*t*11.7, 1.8*abs(u), self.phase))
        return len(self.xyz)-1

    def face(self, *vertices):
        self.faces.append(vertices if self.side > 0 else vertices[::-1])

    def camber(self, t):
        if self.long:
            return self.length*(.043*sin(pi*t)-.020*t*t)
        # A lining feather cups away from the wing. Copying the dorsal
        # curve here exposed twelve deep, regularly spaced troughs.
        return (-.24 if self.kind in LINING else .69)*sin(pi*t)

    def sample(self, t, u, cut=0.):
        """u < 0 is the narrow outer web, u > 0 the sheltered inner web."""
        kind, outer = self.kind, self.outer
        asym = .15+.25*outer if kind == "P" else (.18 if kind == "R" else .045)
        broad = .5*(1.+asym if u > 0. else 1.-asym)
        blend = smooth(.36, .86, t)
        neck = 1.-outer*.38*blend*(1. if u <= 0 else .58)
        shoulder = .068+.932*sqrt(smooth(.03, .31, t))
        closing = .78-.17*outer if self.long else .64
        tip = max(.013, sqrt(max(0., 1.-(max(0., t-closing)/(1.-closing))**2)))
        if kind == "Greater":
            # Short broad terminals meet almost flush in the folded bar.
            # Feather-specific wear keeps their boundary slightly irregular.
            closing = .779+.038*cos(self.phase+.45*u)
            profile = max(0., (t-closing)/(1.-closing))
            tip = max(.013, max(0., 1.-profile**2.93)**.385)
        trim = 1.-cut*smooth(.47, .99, abs(u))
        spread = self.width*broad*neck*shoulder*tip*trim
        delta = spread*u
        # The mesh lines run from the shaft outwards and distally. A barb
        # leaving the rachis at t reaches the rim further along the vane.
        reach = (.92+.36*outer) if self.long else .52
        x = self.length*t + abs(delta)*reach*smooth(1., .77 if self.long else .57, t)
        line = self.curve*self.length*t*t*(1.-.49*outer*t*t)
        y = line+delta
        z = self.camber(t)
        roll = .056 if kind in LINING else .16+.042*outer
        z += roll*delta*(.2*t+.45*sin(self.phase))
        # A narrow quill has almost no web camber. A full trough at t=0
        # puts two opposing spurs on every covert root.
        rim = -.034 if kind in LINING else (.082 if self.long else .111)
        z -= self.width*rim*u*u*tip*(1. if kind == "R" else shoulder)
        return x, y, z

    def form(self):
        cols = (-1., -.965, -.86, -.6, -.24, -.04, 0., .04, .26, .6, .86, .965, 1.)
        if self.detailed and self.kind in {"P", "S"}:
            cols = (-1., -.973, -.921, -.848, -.72, -.56, -.24, -.04,
                    0., .04, .26, .6, .86, .965, 1.)
        if not self.long and not self.detailed:
            cols = (-1., -.91, -.55, 0., .58, .92, 1.)
        stations = (47 if self.long else 29) if self.detailed else (34 if self.long else 15)
        values = [(i/stations, 0., 0.) for i in range(stations+1)]
        if self.detailed:
            values.extend((q, 0., 0.) for q in (.984, .995, .999))
        if self.kind == "R" and self.detailed:
            for k in range(3):
                t = .38+.24*k+self.rng.uniform(-.041, .04)
                cut = self.rng.uniform(.072, .209)
                values.extend(((t-.004, 0., 0.), (t, cut, 1. if k else -1.),
                               (t+.005, 0., 0.)))
        elif self.long and self.detailed:
            # A few damaged edges at independent stations. Avoid cutting
            # successive pale rims at the same place across a closed wing.
            gaps = self.rng.sample(range(14, 43), self.rng.choice((0, 1, 1, 2, 3)))
            for gap in gaps:
                t = (gap+self.rng.uniform(.32, .68))/stations
                cut = self.rng.uniform(.037, .127)
                edge = -1. if self.rng.random() < .32 else 1.
                values.extend(((t-.004, 0., 0.), (t, cut, edge), (t+.005, 0., 0.)))
        width = len(cols)
        for row, (t, cut, which) in enumerate(sorted(values)):
            noise = .45*sin(self.phase+17.*t)+.26*sin(56.*t)+.23*cos(self.phase)
            for column, u in enumerate(cols):
                xyz = self.sample(t, u, cut if which*u > 0 else 0.)
                up, down = _tone(self.kind, self.i, t, u, noise)
                glint = (.078+.087*abs(u)) if self.long else .066
                j = self.point(*xyz, t, u, up, down, glint)
                if column and row:
                    self.face(j-width-1, j-1, j, j-width)

    def stem(self):
        width = 6
        stations = 21 if self.long else 10
        radius = .177 if self.long else .095
        for row in range(stations+1):
            t = row/stations
            x, y, z = self.sample(t, 0.)
            r = (.085+.915*(1.-t)**1.39)*radius
            top, _ = _tone(self.kind, self.i, t, 0., -.32)
            tint = top.lerp(SHAFT, .54*(1.-t)).lerp(INK, .19)
            for j in range(width):
                a = tau*j/width
                tone = tint*(.85+.22*sin(a))
                k = self.point(x, y+r*cos(a), z+r*(sin(a)+.11), t, 0., tone, tone, .015)
                if j == width-1 and row:
                    a0 = k-2*width+1
                    for column in range(width):
                        p, q = a0+column, a0+(column+1)%width
                        self.face(p, q, q+width, p+width)

    def strays(self):
        # Sparse separated tips, with tiny bright edges inside the darker vane.
        count = (164 if self.detailed else 27) if self.long else (91 if self.detailed else 5)
        for k in range(count):
            sign = 1 if k%2 else -1
            tip = not self.long and k%3 == 2
            t = self.rng.uniform(.745, .988) if tip else self.rng.uniform(.27, .972)
            outer = tip or self.rng.random() < .55
            root = self.rng.uniform(.64, .87) if outer else .15
            finish = self.rng.uniform(1.015, 1.14) if outer else .95
            start = len(self.xyz)
            tint = self.rng.uniform(.76, 1.16)
            for j in range(4):
                v = j/3.
                u = sign*(root+v*(finish-root))
                x, y, z = self.sample(t, u)
                w = (.022 if self.long else .028)*(1.-.90*v)
                top, down = _tone(self.kind, self.i, t, u, -.12)
                height = (.019+.029*v*v)*(-1 if self.kind in LINING else 1)
                for dx in (-w, w):
                    self.point(x+dx, y, z+height, t, u, top*tint, down, .21)
                if j:
                    i = start+2*j
                    face = (i-2, i-1, i+1, i)
                    self.face(*(face if sign > 0 else face[::-1]))

    def fringe(self):
        """Tapered, splayed distal barbs follow the shaft through the folded key."""
        for k in range(182 if self.kind == "Greater" else 104):
            sign = 1 if k % 2 else -1
            start = self.rng.uniform(.31, .887)
            tip = min(.995, start+self.rng.uniform(.091, .263))
            inner = self.rng.uniform(.034, .68)
            outer = self.rng.uniform(.83, 1.125)
            tint = self.rng.uniform(.70, 1.24)
            height = self.rng.uniform(.044, .193)
            curl = self.rng.uniform(-.090, .14)
            width = self.rng.uniform(.018, .046)
            fringe = (self.kind == "Greater" or self.kind in LINING) and k%3 == 2
            if fringe:
                # Extend a broken fringe from the distal web, not just
                # the sides of the vane. Reuse the same number of strips.
                start = .84+.083*inner
                tip = .952+.038*outer
                inner *= .68
                extension = .114+.121*sin(self.phase+1.57*k)+.185*outer
            for step in range(4):
                w = step/3.
                t = start+(tip-start)*w
                u = sign*(inner+(outer-inner)*w+curl*sin(pi*w))
                x, y, z = self.sample(t, u)
                if fringe:
                    x += extension*w*w
                    y += sign*(.17+.28*inner)*w*w
                a, b = _tone(self.kind, self.i, t, u, .34*sin(.73*k+2.*w))
                breadth = width*(1.-.94*w*w)
                lift = height*(.18+1.23*w-.27*w*w)
                for d in (-breadth, breadth):
                    under = self.kind in LINING
                    self.point(x+d, y-sign*.61*d, z-lift if under else z+lift,
                               t, u, a*tint, b*tint if under else b, .18)
                if step:
                    i = len(self.xyz)-2
                    verts = (i-2, i-1, i+1, i)
                    self.face(*(verts if sign > 0 else verts[::-1]))

    def create(self, bird, parent, name, mat):
        mesh = bpy.data.meshes.new(name)
        # A deployed covert leaves the forearm at skin level and rises
        # over the remiges. Keep its folded coordinates independent.
        lift = {"Greater": 1.68, "Median": 2.31, "Lesser": 2.63, "Under": -.43,
                "Axillary": -.41, "Scapular": .93, "Palm lining": -.54}.get(self.kind)
        points = self.xyz
        if lift:
            points = []
            intervals = {"Greater": 8, "Median": 10, "Lesser": 13}.get(self.kind)
            outer = smooth(.79, .13, (self.i-1)/intervals) if intervals else None
            for idx, (x, y, z) in enumerate(self.xyz):
                t = min(1., max(0., x*1000./self.length))
                bend = smooth(0., .31, t)*(.86+.14*sin(pi*t))
                height = lift*bend
                if outer is not None:
                    # Near local X 19.76 mm two edges of Greater 02 crossed
                    # S02 and S03 respectively. Climb with the underlying fan
                    # over a common physical distance across all three rows.
                    # Rachis, web and fringe use the same local coordinates.
                    rim = min(1., (2000.*y/self.width)**2)
                    height += smooth(2.42, 19.65, 1000.*x)*(.96+.62*outer+.185*rim)
                    if self.kind == "Greater" and self.i <= 2:
                        station = self.space[3*idx]/(self.length*11.7)
                        height += wrist_turn(self.i, station)
                points.append((x, y, z+.001*height))
        mesh.from_pydata(points, [], self.faces)
        mesh.update()
        mesh.polygons.foreach_set("use_smooth", [True]*len(mesh.polygons))
        for label, colour in (("Upper vane", self.dorsal), ("Lining", self.lining)):
            data = mesh.attributes.new(label, "FLOAT_COLOR", "POINT")
            data.data.foreach_set("color", colour)
        mesh.attributes.new("Barb field", "FLOAT_VECTOR", "POINT").data.foreach_set(
            "vector", self.space)
        mesh.attributes.new("Feather light", "FLOAT", "POINT").data.foreach_set(
            "value", self.bleed)
        mesh.materials.append(mat)
        o = bpy.data.objects.new(name, mesh)
        bird.collection.objects.link(o)
        o.parent = parent
        o.rotation_mode = "QUATERNION"
        o["Vane length mm"] = self.length
        if self.long:
            o.shape_key_add(name="Basis", from_mix=False)
            key = o.shape_key_add(name="Load at tip", from_mix=False)
            key.slider_min, key.slider_max = -1., 1.
            coords = []
            for x, y, z in self.xyz:
                t = min(1., max(0., x*1000./self.length))
                lift = .001*self.length*(.127*t*t*t + .024*t*t)
                coords.extend((x-lift*.084*t, y, z+lift+.16*y*t))
            key.data.foreach_set("co", coords)
        return o
