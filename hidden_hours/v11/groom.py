"""Contour tips and grouped barbs sampled from the bird's undeformed coat."""
from array import array
from bisect import bisect_right
from math import cos, exp, sin, tau
from random import Random

import bpy


def smooth(a, b, x):
    s = min(1., max(0., (x-a)/(b-a)))
    return s*s*(3.-2.*s)


_AXIS = "Barb direction"
_POLISH = "Exposed keratin"


def _reflections(tree, base):
    """Keep the brightest ridge attached to each moving tuft, even on a head turn."""
    nodes, join = tree.nodes, tree.links.new
    along = nodes.new("ShaderNodeTangent")
    along.direction_type = "UV_MAP"
    along.uv_map = _AXIS
    along.location = (-525, -790)
    join(along.outputs["Tangent"], base.inputs["Tangent"])
    cover = nodes.new("ShaderNodeAttribute")
    cover.attribute_name = _POLISH
    cover.location = (-1110, -180)
    # One editable gain for a matched zero-return exposure in the same pose.
    gain = nodes.new("ShaderNodeMath")
    gain.operation = "MULTIPLY"
    gain.name = gain.label = "Black feather reflections"
    gain.location = (-840, -185)
    gain.inputs[1].default_value = 1.
    gain.use_clamp = True
    join(cover.outputs["Fac"], gain.inputs[0])
    for i, (socket, slope) in enumerate((
            ("Anisotropic", .67), ("Specular IOR Level", .385), ("Sheen Weight", .135))):
        scale = nodes.new("ShaderNodeMath")
        scale.operation = "MULTIPLY_ADD"
        scale.label = socket
        scale.location = (-570, -157-204*i)
        scale.inputs[1].default_value = slope
        scale.inputs[2].default_value = base.inputs[socket].default_value
        join(gain.outputs[0], scale.inputs[0])
        join(scale.outputs[0], base.inputs[socket])


def material(name, transmission=.068, *, directional=False):
    """The opaque core is coloured keratin. Thin edges transmit diffuse light."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    nodes, join = tree.nodes, tree.links.new
    source = nodes.new("ShaderNodeAttribute")
    source.attribute_name = "Fibre tint"
    source.location = (-590, 110)
    base = nodes["Principled BSDF"]
    base.location = (-260, 100)
    base.inputs["IOR"].default_value = 1.49
    base.inputs["Specular IOR Level"].default_value = .29
    base.inputs["Sheen Weight"].default_value = .038
    if directional:
        _reflections(tree, base)
    join(source.outputs["Color"], base.inputs["Base Color"])
    join(source.outputs["Alpha"], base.inputs["Roughness"])
    thin = nodes.new("ShaderNodeBsdfTranslucent")
    thin.location = (-240, -390)
    join(source.outputs["Color"], thin.inputs["Color"])
    layer = nodes.new("ShaderNodeMixShader")
    layer.location = (120, 10)
    layer.inputs[0].default_value = transmission
    join(base.outputs[0], layer.inputs[1])
    join(thin.outputs[0], layer.inputs[2])
    output = nodes["Material Output"]
    output.location = (365, 10)
    join(layer.outputs[0], output.inputs["Surface"])
    return mat


class Patch:
    """Transport a tuft across the same cheek and mantle as the skin beneath it."""

    def __init__(self, bird):
        self.b = bird
        self.n = bird.sides
        self.p = [v.co.copy() for v in bird.skin.data.vertices]
        self.x = [self.p[i*self.n].x for i in range(bird.rings)]
        if any(a >= b for a, b in zip(self.x, self.x[1:])):
            raise ValueError("Check body longitudinal rings before grooming")

    def get(self, x, a):
        n = self.n
        r = max(0, min(len(self.x)-2, bisect_right(self.x, x)-1))
        t = min(1., max(0., (x-self.x[r])/(self.x[r+1]-self.x[r])))
        j = (a % tau)*n/tau
        u = j-int(j)
        i0, i1 = r*n+int(j)%n, r*n+(int(j)+1)%n

        def value(v):
            first = v[i0].lerp(v[i1], u)
            return first.lerp(v[i0+n].lerp(v[i1+n], u), t)

        point = value(self.p)
        tangent = (self.p[i1]-self.p[i0]).lerp(self.p[i1+n]-self.p[i0+n], t)
        along = (self.p[i0+n]-self.p[i0]).lerp(self.p[i1+n]-self.p[i1], u)
        normal = tangent.cross(along).normalized()
        return point, normal, tangent.normalized(), value(self.b.colors), self.b.weight(point)


# Two adjacent quads, two tapered triangles. U increases from root to tip.
# V follows the two shoulders of the raised ridge. Each triangle has area
# in parameter space even where the tip narrows to a single vertex.
_UV = array("f", (0., 0., 0., .5, .5, .5, .5, .195,
                  0., .5, 0., 1., .5, .805, .5, .5,
                  .5, .195, .5, .5, 1., .5,
                  .5, .5, .5, .805, 1., .5))


class Fibres:
    """Bulk arrays keep the memory cost independent of Python's per-tuple overhead."""

    def __init__(self, *, directional=False):
        self.xyz, self.ink, self.weights = (array('f') for _ in range(3))
        self.start, self.ids = array('i'), array('i')
        self.polish = array('f') if directional else None

    def tuft(self, base, mid, end, normal, tangent, width, colour, rough, weight, tint,
             *, gloss=0., root_width=1.):
        # A low ridged section takes a narrow glint. Its two sides meet
        # along a curved spine. Root and tip weights follow different rings.
        v = len(self.weights)
        m = len(self.ids)
        curve = normal*(width*.31)
        w0 = tangent*(-width)
        w1 = w0*.61
        w0 *= root_width
        self.xyz.extend((*(base-w0), *(base+curve*root_width), *(base+w0),
                         *(mid-w1), *(mid+curve*.72), *(mid+w1), *end))
        self.weights.extend((weight[0],)*3+(weight[1],)*3+(weight[2],))
        r, g, b = colour
        def tone(scale):
            return r*scale, g*scale, b*scale, rough
        self.ink.extend(tone(.78)*3 + tone(tint)*3 + tone(tint*1.07))
        if self.polish is not None:
            # The buried root, exposed midrib and free tip scatter differently.
            self.polish.extend((.08*gloss, .19*gloss, .08*gloss,
                                .53*gloss, .94*gloss, .53*gloss, gloss))
        self.start.extend((m, m+4, m+8, m+11))
        self.ids.extend((v, v+1, v+4, v+3, v+1, v+2, v+5, v+4,
                         v+3, v+4, v+6, v+4, v+5, v+6))

    def publish(self, bird, name, mat, *, joint=None):
        mesh = bpy.data.meshes.new(name)
        mesh.vertices.add(len(self.weights))
        mesh.vertices.foreach_set("co", self.xyz)
        mesh.loops.add(len(self.ids))
        mesh.loops.foreach_set("vertex_index", self.ids)
        mesh.polygons.add(len(self.start))
        mesh.polygons.foreach_set("loop_start", self.start)
        mesh.polygons.foreach_set("use_smooth", array("b", [1])*len(self.start))
        mesh.update(calc_edges=True)
        layer = mesh.attributes.new("Fibre tint", 'FLOAT_COLOR', 'POINT')
        layer.data.foreach_set("color", self.ink)
        if self.polish is not None:
            count, remainder = divmod(len(self.weights), 7)
            if remainder or len(self.ids)*2 != count*len(_UV):
                raise ValueError(f"Check directional feather topology on {name}")
            layer = mesh.attributes.new(_POLISH, 'FLOAT', 'POINT')
            layer.data.foreach_set("value", self.polish)
            uv = mesh.uv_layers.new(name=_AXIS, do_init=False)
            mesh.attributes[uv.name].data.foreach_set("vector", _UV*count)
        mesh.materials.append(mat)
        obj = bpy.data.objects.new(name, mesh)
        bird.collection.objects.link(obj)
        obj.parent = joint if joint is not None else bird.body
        if joint is None:
            bird.bind(obj, self.weights)
        obj["Tapered vanes"] = len(self.weights)//7
        return obj


def _orbit_clear(samples, eye, extra=.00015):
    # The cornea points slightly forward. Its projection is displaced half
    # a millimetre towards the bill. Protect the aperture, not a round hole
    # centred over the globe, and break up the outer ring with short cover.
    return all(((p.x-eye.x-.0005)/(.00226+extra))**2
               + ((p.z-eye.z+.00002)/(.00202+extra))**2 > 1. for p in samples)


def _cluster(patch, out, rng, x, a, definition):
    p, normal, width_axis, pigment, neck = patch.get(x, a)
    cap = smooth(.007, .019, x+.27*p.z)
    mantle = smooth(.001, .011, p.z)*(1.-cap)
    throat = smooth(.005, -.008, p.z)*smooth(.002, .018, x)
    leg = exp(-((x+.005)/.010)**2)*smooth(-.009, -.016, p.z)
    cheek = smooth(.0056, .0093, p.z)*cap*(1.-smooth(.0154, .019, p.z))
    cheek *= smooth(.31, .82, abs(sin(a)))
    # Soft groups divide around the ear and sweep back from the bill.
    # At the lower margin their direction turns up into the white patch.
    ear = smooth(.0076, .0154, p.z)
    clump = sin(1020.*x+14.*a+.67*cos(810.*x-11.*a))
    curl = sin(1691.*x-27.*a+.54*clump)
    # Local guide fields turn smoothly over the brow, through the ear
    # coverts and around the breast, never straight down all over the body.
    corridor = sin(a)*(.19 + (.62*ear-.47)*cheek + .32*throat - .23*mantle)
    corridor += .19*sin(360.*x + 4.*a + .41*sin(11*a))
    corridor += .095*sin(565.*x - 7.*a) + .21*sin(2.*a)
    corridor += (.105*clump+.088*curl)*(1.+.44*cheek)
    lean = corridor + rng.uniform(-.182, .182)
    # Visible tips only. The downy portion lies inside the coat envelope.
    step = rng.uniform(.00171, .00432)*(1.-.544*cap+.038*cheek+.27*leg)
    step = min(x+.0351, step)
    if step < .00029:
        return
    radius = max(.0048, abs(p.y), .54*abs(p.z), .014-.24*abs(x))
    drift = lean*step/radius
    bow = (.074*clump-.061*curl)*step/radius
    m, mn, mt, mid_colour, mw = patch.get(x-step*.53, a+.45*drift+bow)
    e, en, et, _, ew = patch.get(x-step, a+drift)
    if x > .016 and not _orbit_clear((p, m, e), patch.b.eyes[0], .00024):
        return
    height = rng.uniform(.000171, .000626)*(1.-.39*cap+.46*leg+.14*clump)
    tuft_width = rng.uniform(.00018, .00047)*(1.-.47*cap)
    wave = .046*sin(1040.*x + 21.*a + .31*sin(24*a)) + .031*cos(8.*a-669.*x)
    shade = rng.uniform(.86, 1.16)+wave+.084*clump+.057*curl
    # A whole clump follows one marking. Pull the transition beneath the
    # tips so a few stray chalk barbs overlap the ink of the cheek margin.
    base = pigment.lerp(mid_colour, .76)*shade
    dark = smooth(.092, .019, max(base))
    # Cool keratin can catch a grazing reflection over the cap. Keep the
    # black throat, yellow breast and eye rim as separate landmarks.
    crown = dark*cap*smooth(.0135, .020, p.z)
    base.x *= 1.+.072*crown
    base.y *= 1.+.122*crown
    base.z *= 1.+.207*crown
    # Male black tracts have different directional returns. A restrained
    # throat gives way to the breast below it, then duller abdominal tips.
    # Work in thorax rest space so the boundary never crawls through a turn.
    breast = smooth(.003, -.009, p.z)*smooth(-.007, .011, p.x)
    bib = smooth(.010, .004, p.z)*smooth(-.025, -.008, p.x)
    gloss = dark*max(.54*cap*smooth(.012, .019, p.z), .44*bib, .98*breast)
    gloss *= .83+.105*clump+.065*curl
    rough = min(.85, max(.36, .708 - .237*dark + rng.uniform(-.073, .059)))
    wt = (neck, mw, ew)
    # Broad central cover almost flush, then separated tapering barbs.
    # Do not let any broad material read as identical scales in side light.
    out.tuft(p-.000105*normal, m+.43*height*mn, e+.64*height*en,
             mn, mt, tuft_width*.57, base, rough, wt, .98, gloss=.62*gloss)
    count = rng.randint(4, 8) if definition else rng.randint(3, 5)
    edge = rng.uniform(.034, .128)
    for k in range(count):
        q = (k+rng.uniform(.09, .91))*2./count - 1.
        length = rng.uniform(.73, 1.15) - .069*q*q
        scatter = rng.uniform(-.124, .127)
        tint = rng.uniform(.84, 1.17)
        tip_lift = height*rng.uniform(.81, 1.21)
        if rng.random() < edge:
            tip_lift *= 1.49+.44*leg
            length += .15
        # The edges leave the centre line in small fans and reconverge.
        across = tuft_width*q
        start = p + .28*across*width_axis - .000082*normal
        middle = m + (.93*across+scatter*tuft_width)*mt + .63*tip_lift*mn
        tip = e + 2.*(length-1.)*(e-m) + tip_lift*en
        tip += (.78*across + 1.83*scatter*tuft_width)*et
        if x > .016 and not _orbit_clear((middle, tip), patch.b.eyes[0]):
            continue
        tip_weight = min(1., max(0., ew + 2.*(length-1.)*(ew-mw)))
        fine = rng.uniform(.000017, .000047)*(1.-.25*cap+.12*leg)
        out.tuft(start, middle, tip, mn, mt, fine, base*tint, rough,
                 (neck, mw, tip_weight), rng.uniform(.97, 1.16),
                 gloss=gloss*min(1.11, tip_lift/height))


def _brow(patch, out, close):
    """Conform individual brow filaments to both recessed orbital slopes."""
    for sign, eye in zip((-1, 1), patch.b.eyes):
        rng = Random(15817+sign)

        def find(a, extra):
            x = eye.x+.0005+(.00226+extra)*cos(a)
            z = eye.z-.00002+(.00202+extra)*sin(a)
            lo, hi = 0., tau*.5
            for _ in range(12):
                mid = .5*(lo+hi)
                if patch.b.surface(x, mid).z > z:
                    lo = mid
                else:
                    hi = mid
            p, n, tangent, color, _ = patch.get(x, -sign*.5*(lo+hi))
            return p, n, color

        for i in range(620 if close else 270):
            a = rng.random()*tau
            # Alternate the overlap at the lid margin. The upper tips lie
            # back, and those under the eye flow outward into the cheek.
            crown = smooth(-.45, .56, sin(a))
            gap = rng.uniform(.000048, .000265) + .000054*sin(a*8.+.43*sign)
            gap = max(.000045, gap)
            start = gap+rng.uniform(.00047, .00122)
            delta = .23*sin(a+.45)+.093*sin(a*3.)+rng.uniform(-.115, .112)
            root, n0, color = find(a-delta, start)
            mid, n, dye = find(a-delta*.53, .5*(gap+start))
            tip, n1, _ = find(a, gap)
            along = (tip-root).normalized()
            tangent = along.cross(n).normalized()
            if tangent.length_squared < .9:
                continue
            reach = rng.uniform(.000084, .000254)
            lifted = mid+reach*n
            end = tip+(.69+.16*crown)*reach*n1
            if not _orbit_clear((lifted, end), eye, .000038):
                continue
            plume = color.lerp(dye, .61)*rng.uniform(.77, 1.15)
            for k in range(4 if close else 2):
                side = tangent*rng.uniform(-.000107, .000107)
                q = end + .89*side - along*rng.uniform(0., .000104)
                if not _orbit_clear((q,), eye, .000029):
                    continue
                # The W06 macro exposed short, square-cut footings. Embed
                # a narrower quill, keep the body of the filament visible
                # and rake only its final segment toward its neighbours.
                base = root-.000129*n0+.23*side
                out.tuft(base, lifted+side, q, n, tangent,
                         rng.uniform(.000010, .000029), plume, .48,
                         tuple(patch.b.weight(p) for p in (base, lifted, q)),
                         rng.uniform(.89, 1.12), root_width=.25)


def grow(ctx):
    """Field counts stay fixed within each camera through every shutter sample."""
    bird = ctx.bird
    patch = Patch(bird)
    close = ctx.detail == "hero"
    density = 1. if close else .44
    # Area-biased bands. A jittered longitudinal stratum prevents bare rings
    # while the angular distribution stays uncorrelated between neighbours.
    tracts = (
        ("Mantle and rump", -.034, .009, -1.60, 1.60, 5050, 1309),
        ("Flanks and breast", -.033, .010, 1.53, 4.75, 5880, 9241),
        ("Crown and throat", .009, .03314, -.025, tau, 11560, 6149),
        ("Auriculars near", .012, .03097, .92, 2.45, 1540, 2371),
        ("Auriculars far", .012, .03097, 3.84, 5.36, 1540, 3581),
        ("Thigh and vent", -.024, .012, 2.17, 4.11, 2580, 3879),
    )
    mat = material("Parus major | Contour and loose barbs")
    sheen = material("Parus major | Hood and breast", directional=True)
    layers = []
    for label, lo, hi, start, end, amount, seed in tracts:
        count = round(density*amount)
        rng = Random(seed)
        # Both head and breast strata cross the same black marking. Keep
        # tangent storage off the back, wing margins and rear rump.
        glints = label != "Mantle and rump"
        fibres = Fibres(directional=glints)
        for i in range(count):
            x = lo+(hi-lo)*(i+rng.random())/count
            a = rng.uniform(start, end)
            _cluster(patch, fibres, rng, x, a, close)
        if label == "Crown and throat":
            _brow(patch, fibres, close)
        layers.append(fibres.publish(bird, label, sheen if glints else mat))
    return layers
