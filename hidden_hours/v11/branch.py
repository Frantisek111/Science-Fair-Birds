"""Editable sweeps in metres, shared by the launch willow and the garden."""
from array import array
from functools import partial
from math import cos, exp, pi, sin, tau
from random import Random

import bpy
from mathutils import Vector

from .contract import LAUNCH, RAIL_RADIUS, TAKEOFF


UP = Vector((0, 0, 1))


class Batch:
    """Keep small surfaces in one mesh per material, with real object origins."""

    def __init__(self, uv=False):
        self.verts = []
        self.faces = []
        self.uv = array("f") if uv else None

    def emit(self, group, name, material, pivot=None):
        mesh = bpy.data.meshes.new(name)
        vertices = self.verts if pivot is None else [v - pivot for v in self.verts]
        mesh.from_pydata(vertices, [], self.faces, shade_flat=False)
        if self.uv is not None:
            layer = mesh.uv_layers.new(name="Metres", do_init=False)
            mesh.attributes[layer.name].data.foreach_set("vector", self.uv)
        mesh.materials.append(material)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        if pivot is not None:
            obj.location = pivot
        group.objects.link(obj)
        return obj

    def tube(self, points, radii, sides=8, *, grain=0., offset=(0., 0.)):
        """Parallel-transport rings with the UV seam under horizontal limbs."""
        phase = tau * offset[0]
        distance = offset[1]
        base = len(self.verts)
        for i, (p, r) in enumerate(zip(points, radii, strict=True)):
            tangent = (points[min(i+1, len(points)-1)] - points[max(i-1, 0)]).normalized()
            if i:
                distance += (p - points[i-1]).length
                normal = previous.rotation_difference(tangent) @ normal
            else:
                ref = -UP if abs(tangent.z) < .92 else Vector((0, 1, 0))
                normal = (ref - tangent * ref.dot(tangent)).normalized()
            previous = tangent
            across = tangent.cross(normal)
            row = len(self.verts)
            for j in range(sides):
                a = tau*j/sides
                ripple = .055*sin(3*a + phase + 2*distance) + .026*cos(7*a - 5*distance)
                if grain > 1.3 and sides >= 12:
                    # Intermittent raised plates along the older trunks only.
                    ridge = cos(5*a+phase+sin(4.7*distance))
                    ripple += .032*max(0., ridge)**3*(.5+.5*cos(31*distance-3*a))
                self.verts.append(p + (normal*cos(a) + across*sin(a))*r*(1 + grain*ripple))
            if i:
                for j in range(sides):
                    a, b = row + j, row + (j+1) % sides
                    self.faces.append((a-sides, b-sides, b, a))
                    if self.uv is not None:
                        u0, u1 = tau*(j/sides - .5), tau*((j+1)/sides - .5)
                        u = offset[0]
                        self.uv.extend((u + u0*last_r, last_v, u + u1*last_r, last_v,
                                        u + u1*r, distance, u + u0*r, distance))
            last_r, last_v = r, distance
        self.faces.append(tuple(reversed(range(base, base+sides))))
        self.faces.append(tuple(range(row, row+sides)))
        if self.uv is not None:
            for v, r, indices in ((offset[1], radii[0], reversed(range(sides))),
                                  (distance, radii[-1], range(sides))):
                for j in indices:
                    a = tau*j/sides
                    self.uv.extend((offset[0]+r*cos(a), v+r*sin(a)))

    def oval(self, centre, radii, axis=UP, sides=8, rings=4, tip=0., rough=0.):
        """Ellipsoid with polar vertices, optional taper and broken outline."""
        z = axis.normalized()
        x = (UP.cross(z) if abs(z.z) < .98 else Vector((0, 1, 0)).cross(z)).normalized()
        y = z.cross(x)
        x, y, z = (v*r for v, r in zip((x, y, z), radii))
        south = len(self.verts)
        self.verts.append(centre - z)
        for i in range(1, rings+1):
            phi = pi*(i/(rings+1)-.5)
            h = sin(phi)
            span = cos(phi)*(1-tip*h)
            row = len(self.verts)
            for j in range(sides):
                a = tau*(j+.12*sin(phi))/sides
                uneven = 1 + rough*(.6*cos(3*a+phi)+.4*sin(5*a-2*phi))
                self.verts.append(centre + z*h + (x*cos(a) + y*sin(a))*span*uneven)
            for j in range(sides):
                a, b = row+j, row+(j+1) % sides
                self.faces.append((south, b, a) if i == 1 else (a-sides, b-sides, b, a))
        north = len(self.verts)
        self.verts.append(centre + z)
        for j in range(sides):
            self.faces.append((row+j, row+(j+1) % sides, north))


def smooth_path(controls, radii, steps):
    """Cubic centre line. Keep each specified knot and blend the taper."""
    points, widths = [], []
    tangents = [(controls[min(i+1, len(controls)-1)] - controls[max(i-1, 0)]).normalized()
                for i in range(len(controls))]
    for i, (a, b) in enumerate(zip(controls, controls[1:])):
        chord = (b-a).length
        for j in range(steps):
            t = j/steps
            lift = (tangents[i]*(1-t) - tangents[i+1]*t) * (t*(1-t)*chord)
            points.append(a.lerp(b, t*t*(3-2*t)) + lift)
            widths.append(radii[i]*(1-t) + radii[i+1]*t)
    return points + [controls[-1]], widths + [radii[-1]]


def _lip(snow, grains, start, run, width, depth, rng, *, support=None):
    """A slumped D-section, with individual crystals seated on its upper rim."""
    axis = run.normalized()
    lateral = UP.cross(axis).normalized()
    above = axis.cross(lateral)
    n = max(10, round(run.length/(width*.32)))
    begin = len(snow.verts)
    sides = 18
    phase = tau*rng.random()
    for i in range(n+1):
        t = i/n
        edge = .09+.91*sin(pi*t)**.33
        load = edge*(.85 + .15*cos(t*11+phase) + rng.uniform(-.07, .07))
        if support is None:
            centre = start + run*t
        else:
            # Keep the original chord for the sample count and random stream.
            # The snow itself beds into the curved wood, thinning in the wind.
            p, radius, axis = support(t)
            lateral = UP.cross(axis).normalized()
            above = axis.cross(lateral)
            centre = p + above*(.87*radius)
            load *= .77 + .16*cos(9*t+phase) + .07*sin(22*t+phase)
        centre += lateral*(width*.11*sin(t*8+phase))
        row = len(snow.verts)
        for j in range(sides):
            a = tau*j/sides
            sz = sin(a)
            bulge = 1+.106*cos(3*a+phase+t*8)+rng.uniform(-.067, .067)
            side = lateral*width*cos(a)
            lift = above*(depth*sz*(1 if sz > 0 else .52))
            point = centre + (side+lift)*load*bulge
            snow.verts.append(point)
            if 0 < i < n and sz > -.1 and rng.random() < .37:
                r = rng.uniform(.00018, .00056)
                grains.oval(point, (r, .85*r, r*1.14), sides=6, rings=2, rough=.18)
        if i:
            for j in range(sides):
                a, b = row+j, row+(j+1) % sides
                snow.faces.append((a-sides, b-sides, b, a))
    snow.faces.extend((tuple(reversed(range(begin, begin+sides))), tuple(range(row, row+sides))))


def deposit(snow, start, end, width, depth, rng, grains=None):
    """Interrupted ridges on horizontal spans, extra geometry at the launch grip."""
    run = end - start
    if grains is not None:
        _lip(snow, grains, start, run, width, depth, rng)
        return
    axis = run.normalized()
    lateral = UP.cross(axis).normalized()
    n = max(2, round(run.length / (1.45*width)))
    for i in range(n):
        size = rng.uniform(.72, 1.15)
        p = start + run*((i+.5)/n) + lateral*(width*rng.uniform(-.17, .17))
        snow.oval(p, (width*size, depth*size, run.length*.79/n), axis,
                  sides=8, rings=3, rough=.14)


def _shoot(wood, buds, seams, root, delta, radius, rng, *, split=False, stem=True):
    """Young red stems with alternate nodes and overlapping bud scales."""
    bend = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), .6))*delta.length*.085
    path, widths = smooth_path([root, root+delta*.42+bend, root+delta*.72+bend, root+delta],
                               [radius, radius*.77, radius*.57, radius*.30], 4)
    if stem:
        wood.tube(path, widths, sides=10)
    for j, k in enumerate((3, 6, 9, 12)):
        axis = (path[k]-path[k-1]).normalized()
        side = axis.cross(Vector((.4, .9, .1))).normalized() * (-1 if j % 2 else 1)
        r = rng.uniform(.00068, .00120)
        foot = path[k] + side*widths[k]*.56
        lead = (axis + side*(.12 if k == 12 else .52)).normalized()
        if split:
            # A sliver of cambium follows the grain into the bud scale.
            # Both ends tuck inside the shoot, only the torn lip catches light.
            mid = path[k-1].lerp(path[k], .54)
            edge = (side + axis.cross(side)*.13).normalized()
            seams.tube([path[k-1] + side*widths[k-1]*.79,
                        mid + edge*(.46*widths[k-1] + .54*widths[k]), foot],
                       [.00004, .13*r, .00006], 6)
        seams.oval(foot, (r, .9*r, .76*r), lead, 9, 4)
        buds.oval(foot + lead*(r*1.45), (r, .87*r, 2.1*r), lead, 10, 5, tip=.42)
        wood.oval(foot + lead*(r*.69) + side*(.33*r),
                  (.84*r, .77*r, 1.26*r), lead, 9, 4, tip=.22)
    return path, widths


def _tip_profile(arm, widths):
    """Sample the fixed wood from the last straight knot to the spring hinge."""
    # In Day the last two spans differ markedly in foreshortening.
    # Continue the low arch beyond the dry grip through the lateral shoots,
    # then turn into the hanging end. The knots locate the live shoots.
    directions = [Vector(v).normalized() for v in (
        (-.105, -1, -.157), (-.48, -1, -.42), (-.55, -1, -.30),
        (-.43, -1, -.34), (-1.55, -1, -.55))]

    def sample(i, t):
        a, b = arm[i:i+2]
        u = 1.-t
        length = (b-a).length
        left = directions[i-9]*length
        right = directions[i-8]*length
        blend = t*t*(3.-2*t)
        p = a.lerp(b, blend) + (left*u-right*t)*(t*u)
        tangent = (b-a)*(6*t*u) + left*(u*(1.-3*t)) + right*(t*(3*t-2.))
        # Slow the taper at each bud attachment.
        radius = widths[i]*(1.-blend) + widths[i+1]*blend
        return p, radius, tangent.normalized()

    return sample


def _bud_fork(grip, buds, seams, snow, grains, profile, side):
    """A low snow saddle at the first split and a short spur on the last one."""
    rng = Random(6217)
    path, radii = side
    # The first side shoot runs towards the camera. Join its upper surface
    # to the next arm before the two separate. Leave both outer tips bare.
    a = path[1].lerp(path[2], .38) + UP*(.8*(radii[1]*.62 + radii[2]*.38))
    p, radius, axis = profile(10, .23)
    b = p + (UP-axis*axis.z).normalized()*(.81*radius)
    deposit(snow, a, b, .0031, .0023, rng, grains)
    # A shorter season of growth diverges above the returning spring.
    root, _, _ = profile(12, .36)
    _shoot(grip, buds, seams, root, Vector((-.006, -.023, .008)),
           .00186, rng, split=True)


def _lower_limb(p, start):
    """Roll the approach over a round shoulder, then continue on its tangent."""
    run = p.y-start.y
    if run <= 0.:
        return p
    radius = .100
    angle = min(1.43, run/radius)
    straight = run-radius*angle
    offset = radius+p.z-start.z
    return Vector((p.x, start.y+offset*sin(angle)+straight*cos(angle),
                   start.z-radius+offset*cos(angle)-straight*sin(angle)))


def _side_growth(grip, buds, seams, snow, grains, root, node):
    """Two winters of regrowth below the grip. Keep the release seed separate."""
    rng = Random(4866)
    # A short overwintering bud below the approach. Let its scales enclose
    # the end of the taper instead of presenting a blunt cut to Day.
    end = node+Vector((-.010, .003, -.006))
    path, w = smooth_path([node, node+Vector((-.006, .001, -.003)), end],
                          [.0031, .0022, .00079], 3)
    grip.tube(path, w, 12, grain=.47)
    axis = (end-path[-2]).normalized()
    top = (UP-axis*axis.z).normalized()
    seams.oval(end, (.0012, .0011, .0006), axis, 10, 3, rough=.09)
    buds.oval(end+axis*.0013, (.0011, .00095, .00215), axis, 10, 5, tip=.38)
    snow.oval(path[4]+top*(.81*w[4]), (.0018, .0014, .0026), axis, 9, 4, rough=.22)
    for delta, spur, radius in (((.087, -.026, .044), (.037, .008, -.019), .0045),
                                ((-.065, .018, .035), (-.028, -.019, .042), .0032)):
        branch, widths = _shoot(grip, buds, seams, root, Vector(delta), radius, rng)
        _shoot(grip, buds, seams, branch[7], Vector(spur), widths[7]*.73, rng)
        # A shallow pocket on the upper side of the crotch. Use the actual
        # normal to the wood after bending. Leave the buds at the tips clear.
        a, b = branch[2], branch[6]
        axis = (b-a).normalized()
        top = (UP-axis*axis.z).normalized()
        deposit(snow, a+top*widths[2]*.8, b+top*widths[6]*.83,
                radius*1.41, radius*1.12, rng, grains)


def _young_bark(g):
    """Keep the one-metre willow scan, with shallower fissures on the young wood."""
    mat = g.bark.copy()
    mat.name = "Willow  •  Cinnamon over green-grey bark"
    tree = mat.node_tree
    old = {node.bl_idname: node for node in tree.nodes}
    old["ShaderNodeNormalMap"].inputs["Strength"].default_value = .18
    old["ShaderNodeBump"].inputs["Distance"].default_value = .00038
    bsdf = old["ShaderNodeBsdfPrincipled"]
    bsdf.location = (1000, 300)
    old["ShaderNodeOutputMaterial"].location = (1320, 300)

    def node(kind, x, y):
        n = tree.nodes.new("ShaderNode"+kind)
        n.location = (x, y)
        return n

    # Axial UVs stay on the bark through recoil. The older willow is
    # visible in patches between fine, long cinnamon-coloured ridges.
    stretch = node("VectorMath", -1110, 1020)
    stretch.operation = 'MULTIPLY'
    tree.links.new(old["ShaderNodeTexCoord"].outputs["UV"], stretch.inputs[0])
    stretch.inputs[1].default_value = (1., .23, 1.)
    grain = node("TexNoise", -810, 1050)
    tree.links.new(stretch.outputs[0], grain.inputs["Vector"])
    grain.inputs["Scale"].default_value = 720.
    grain.inputs["Detail"].default_value = 3.
    bark = node("ValToRGB", -420, 1050)
    tree.links.new(grain.outputs["Fac"], bark.inputs[0])
    dark, light = bark.color_ramp.elements
    dark.position, dark.color = .29, (.042, .018, .012, 1.)
    light.position, light.color = .72, (.286, .156, .077, 1.)
    bark.color_ramp.elements.new(.53).color = (.124, .055, .029, 1.)
    mix = node("MixRGB", 400, 710)
    mix.inputs[0].default_value = .31
    tree.links.new(bark.outputs[0], mix.inputs[1])
    tree.links.new(bsdf.inputs["Base Color"].links[0].from_socket, mix.inputs[2])
    tree.links.new(mix.outputs[0], bsdf.inputs["Base Color"])
    skin = node("Bump", 475, -110)
    skin.inputs["Distance"].default_value = .00019
    skin.inputs["Strength"].default_value = .46
    tree.links.new(grain.outputs["Fac"], skin.inputs["Height"])
    tree.links.new(old["ShaderNodeBump"].outputs[0], skin.inputs["Normal"])
    tree.links.new(skin.outputs[0], bsdf.inputs["Normal"])
    return mat


def _approach(seat, radii):
    """Run one tangent from the last shoot into the first dry ring."""
    # Five samples per interval between arm knots 3 and 6. Preserve
    # their Y stations, both ends and every point in the contact zone.
    a, b = seat[15], seat[30]
    slope = seat[20]-seat[10]
    rise = slope*((a.y-b.y)/(-slope.y))
    exit_tangent = Vector((0., b.y-a.y, 0.))
    for j in range(16, 30):
        t = (a.y-seat[j].y)/(a.y-b.y)
        blend = t*t*(3.-2*t)
        seat[j] = a.lerp(b, blend)+(rise*(1.-t)-exit_tangent*t)*(t*(1.-t))
        radii[j] = radii[15]*(1.-blend)+radii[30]*blend
    # On the far edge of the seat a small swelling eases into knot 9.
    # Its outgoing slope matches the first direction in _tip_profile.
    for j in range(36, 45):
        t = (seat[35].y-seat[j].y)/(seat[35].y-seat[45].y)
        seat[j] += Vector((.0022, 0., .0033))*(t*t*(1.-t))
        radii[j] += .00019*(4.*t*(1.-t))**2


def _stem(g, group, grip, seat, radii, free, widths, dry, bend):
    """One closed, metre-unwrapped sweep through the moving spring joint."""
    # Blend the last fixed tangent into the live one either side of the
    # hinge. Retain all original free knots and the snow release point.
    blend, taper = smooth_path(seat[-3:]+free[1:3], radii[-3:]+widths[1:3], 2)
    line = seat[:-1]+blend[3:6]+free[1:]
    sizes = radii[:-1]+taper[3:6]+widths[1:]
    sizes[-1] *= .33  # tuck the closed end into the terminal bud scale
    hinge = len(seat)
    wood = Batch(uv=True)
    wood.tube(line, sizes, 36, offset=(.317, .41))
    run = 0.
    for i, (centre, radius) in enumerate(zip(line, sizes, strict=True)):
        if i:
            run += (centre-line[i-1]).length
        if 30 <= i <= 35:
            continue
        # Low, meandering ribs break up the grazing highlight. Ease them
        # out before reaching the cylindrical grip or the terminal bud.
        edge = min(1., max(0., (abs(centre.y-TAKEOFF[1])-.030)/.019))
        relief = min(.00022, radius*.036)*edge
        for j in range(36):
            angle = tau*j/36
            ridge = .47*sin(3*angle+29*run) + .28*cos(6*angle-15*run)
            ridge += .23*sin(9*angle+2.6*sin(45*run)) + .16*cos(171*run-2*angle)
            step = max(-.00009, relief*ridge)
            k = i*36+j
            p = centre + (wood.verts[k]-centre)*(1.+step/radius)
            wood.verts[k] = _lower_limb(p, bend)
    # The change of tangent upstream would otherwise rotate the dry
    # polygon rings slightly about Y, despite an identical centre line.
    wood.verts[30*36:36*36] = dry
    weights = []
    for i in range(len(line)):
        weight = (0., .12, .5, .88, 1.)[max(0, min(4, i-hinge+2))]
        weights.extend([weight]*36)

    # Retain the same object and collection order. The younger side growth
    # keeps its own cinnamon material and does not inherit the spring hook.
    first, count = len(wood.verts), len(wood.faces)
    wood.verts.extend(grip.verts)
    wood.faces.extend(tuple(first+k for k in face) for face in grip.faces)
    wood.uv.extend(array("f", [0.])*sum(2*len(face) for face in grip.faces))
    weights.extend([0.]*len(grip.verts))
    obj = wood.emit(group, "Willow  •  Bare 12 mm seat and adventitious shoots", g.shoot)
    obj.data.materials.append(_young_bark(g))
    obj.data.polygons.foreach_set("material_index", [1]*count+[0]*len(grip.faces))
    obj.data.update()
    return obj, weights


def build(g):
    """Hold the entire swept contact patch straight through the launch."""
    from .anatomy import hook

    rng = Random(2471)
    origin = Vector(TAKEOFF) - UP*RAIL_RADIUS
    group = g.group("01  •  Launch willow")
    trunk, grip = Batch(uv=True), Batch()
    snow, grains, buds, seams = Batch(), Batch(), Batch(), Batch()
    base = origin + Vector((-.46, .71, 0))
    base.z = g.height(base.x, base.y) - .105
    fork = origin + Vector((-.417, .618, -.38))
    local = [(-.112, .23, -.026), (-.089, .183, -.017), (-.053, .13, -.008),
             (-.012, .083, -.003), (0, .051, 0), (0, .04, 0), (0, .03, 0),
             (0, -.03, 0), (0, -.04, 0), (0, -.051, 0), (-.009, -.078, -.005),
             (-.032, -.112, -.018), (-.043, -.16, -.026), (-.082, -.208, -.04)]
    arm = [origin + Vector(co) for co in local]
    widths = [.010, .0106, .0083, .0071] + [RAIL_RADIUS]*6 + [.0056, .0045, .0036, .0022]
    seat, radii = smooth_path(arm[:10], widths[:10], 5)
    profile = _tip_profile(arm, widths)
    for i in range(9, 13):
        for step in range(1, 11):
            point, radius, _ = profile(i, step/10)
            seat.append(point)
            radii.append(radius)
    # Continue the fluted trunk through the old fork. The young branch
    # leaves a lower crotch, below the wing in the reverse 13 mm camera.
    crotch = fork + Vector((-.058, .08, -.36))
    crown = [fork, fork+Vector((-.145, .034, .33)), fork+Vector((-.245, -.084, .73)),
             fork+Vector((-.34, -.03, 1.37)), fork+Vector((-.59, .08, 2.09))]
    g.willow_radii = [.068, .044, .031, .021, .009]
    g.willow = crown
    main = [base, base+Vector((.058, -.036, .44)), crotch, *crown]
    trunk.tube(*smooth_path(main, [.142, .095, .081, *g.willow_radii], 6),
               28, grain=1, offset=(.62, .17))
    joint = _lower_limb(arm[0], arm[4])
    low = [crotch, crotch+Vector((.046, -.063, .044)),
           origin+Vector((-.387, .557, -.668)), origin+Vector((-.306, .361, -.631)),
           origin+Vector((-.243, .173, -.542)), origin+Vector((-.213, .093, -.429)),
           origin+Vector((-.164, .111, -.263)), joint, _lower_limb(seat[1], arm[4])]
    # Swell through the bark, then end the last ring inside the young wood.
    sizes = [.046, .054, .041, .031, .021, .016, .013, .011, .0081]
    g.willow_arm = smooth_path(low, sizes, 6)
    trunk.tube(*g.willow_arm, 18, grain=.84, offset=(.32, .25))
    trunk.emit(group, "Willow  •  Fluted trunk and low fork", g.bark)
    # Preserve the six loaded rings from the original sweep before easing
    # its approach. No temporary reference geometry enters the scene.
    reference = Batch()
    reference.tube(seat[:37], radii[:37], 36)
    dry = reference.verts[30*36:36*36]
    _approach(seat, radii)
    # Keep bark pores and bud scars off the exact pad and claw surface.
    for i in (0, 1, 2, 3, 10, 11, 12):
        for _ in range(16):
            j = rng.randrange(5)
            t, a = rng.random(), rng.uniform(-1.3, 1.3)
            if i >= 9:
                p, radius, axis = profile(i, (j+t)/5)
            else:
                j += i*5
                p = seat[j].lerp(seat[j+1], t)
                radius = radii[j]*(1-t) + radii[j+1]*t
                axis = (seat[j+1]-seat[j]).normalized()
            side = axis.cross(UP).normalized()
            normal = side.cross(axis)
            centre = p + (normal*cos(a) + side*sin(a))*radius*.99
            seams.oval(centre, (.00014, .00013, rng.uniform(.00025, .00074)), axis, 6, 2)
    # The upper shoot now continues out along -Y. Its former +Y return
    # made a tight hook when projected into the 66 mm inspection camera.
    for i, delta in ((1, (-.098, .024, .021)), (2, (-.077, -.044, .032)),
                     (3, (.048, .032, -.025)), (10, (-.062, -.022, -.014)),
                     (11, (.015, -.051, -.077)), (12, (-.037, -.031, .017))):
        shoot = _shoot(grip, buds, seams, arm[i], Vector(delta),
                       rng.uniform(.0015, .0025), rng, split=i >= 10)
        if i == 10:
            _bud_fork(grip, buds, seams, snow, grains, profile, shoot)
    for i in (0, 1, 2, 10, 11):
        start = arm[i]+UP*widths[i]
        run = arm[i+1]+UP*widths[i+1]-start
        _lip(snow, grains, start, run, widths[i]*.93, widths[i]*.59, rng,
             support=partial(profile, i) if i >= 10 else None)
    # Bend the finished surfaces together past the +51 mm knot. This keeps
    # the 60 mm seat vertices, pore sampling and free-tip random stream exact.
    for batch in (grip, snow, grains, buds, seams):
        batch.verts = [_lower_limb(p, arm[4]) for p in batch.verts]
    _side_growth(grip, buds, seams, snow, grains, joint, _lower_limb(seat[18], arm[4]))
    tip = arm[-1]
    axis = Vector((-.067, -.026, -.018))
    loose = [Batch() for _ in range(5)]
    path, free = _shoot(*loose[:3], tip, axis, .0021, rng, stem=False)
    ledge = path[3] + UP*free[3]

    def ledge_support(t):
        i = min(4, 1+int(4*t))
        u = 4*t+1-i
        point = path[i].lerp(path[i+1], u)
        a = (path[i+1]-path[i-1]).normalized()
        b = (path[i+2]-path[i]).normalized()
        return point, free[i]*(1.-u)+free[i+1]*u, a.lerp(b, u).normalized()

    start = path[1]+UP*free[1]
    _lip(loose[3], loose[4], start, path[5]+UP*free[5]-start,
         .0023, .0018, rng, support=ledge_support)
    wood, weights = _stem(g, group, grip, seat, radii, path, free, dry, arm[4])
    buds.emit(group, "Willow  •  Russet bud scales", g.bud)
    seams.emit(group, "Willow  •  Lenticels and leaf scars", g.scar)
    snow.emit(group, "Willow  •  Broken crust", g.snow)
    grains.emit(group, "Willow  •  Hoarfrost at the lip", g.ice)
    for batch, mat in zip(loose, (g.shoot, g.bud, g.scar, g.snow, g.ice)):
        obj = batch.emit(group, "Willow  •  Spring tip", mat, pivot=tip)
        if batch is loose[0]:
            hook(wood, obj, tip, weights, "Willow  •  Spring flexion")
        for frame in range(LAUNCH, LAUNCH+265):
            t = g.seconds(frame)
            obj.rotation_euler.x = -.089*exp(-11*t)*sin(41*t) if t < .55 else 0.
            obj.keyframe_insert("rotation_euler", index=0, frame=frame)
            if t >= .55:
                break
    return ledge
