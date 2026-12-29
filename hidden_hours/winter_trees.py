"""Layered spruce stands, a bare orchard and two close crabapple branches."""
from math import cos, exp, pi, sin, tau
from random import Random

from mathutils import Vector as V

import frost
import world as w

UP = V((0, 0, 1))
BARK = "Winter | Apple bark"
TWIG = "Winter | Young wood"
BUD = "Winter | Dormant bud"
FRUIT = "Winter | Crabapple"
FIELD = "Winter | Snowfield"
# Cool, less saturated distant silhouettes separate the tree lines without a volume.
STANDS = (
    ("Blue ridge", "788fa0", "92a8b5", "bdcbd3"),
    ("Shaded spruce", "304857", "405d68", "95acbc"),
    ("Spruce tips", "142c30", "25433f", "98afba"),
)


def _materials():
    for label, dark, lit, snow in STANDS:
        for suffix, color in (("", dark), (" | Tips", lit), (" | Snow", snow)):
            w.paint(label+suffix, color, rough=.87)
    w.paint(FIELD, "bdceda", rough=.91, texture=62)
    w.paint(BUD, "94704b", rough=.59)
    apple = w.paint(FRUIT, "962c20", rough=.38, texture=17)
    apple.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = .18
    for name, tint, stretch in ((BARK, "50423b", (3.4, 3.4, .45)),
                                (TWIG, "684935", (8, .97, 8))):
        tree = w.paint(name, tint, rough=.84, texture=4.4).node_tree
        coord = tree.nodes.new("ShaderNodeTexCoord")
        mapping = tree.nodes.new("ShaderNodeMapping")
        coord.location, mapping.location = (-1190, 0), (-950, 0)
        mapping.inputs["Scale"].default_value = stretch
        noise = next(n for n in tree.nodes if n.bl_idname == "ShaderNodeTexNoise")
        noise.inputs["Distortion"].default_value = .44
        noise.inputs["Detail"].default_value = 4
        tree.links.new(coord.outputs["Object"], mapping.inputs["Vector"])
        tree.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])


def _wood(batch, path, radii, mat=BARK, sides=7, seat=False):
    """Transport a ridged cross section through every fork without twisting it."""
    rings, axis = [], UP.copy()
    for i, (p, r) in enumerate(zip(path, radii)):
        d = (path[min(len(path)-1, i+1)] - path[max(0, i-1)]).normalized()
        axis = axis - d*d.dot(axis)
        if axis.length_squared < .00001:
            axis = d.orthogonal()
        axis.normalize()
        straight = seat and abs(p.y-frost.LAUNCH.y) <= .74
        if straight:
            # Match the 48-sided Bamboo rail exactly under the toes.
            axis = UP.copy()
        across = d.cross(axis)
        row = []
        for a in w.angles(sides):
            grain = 1 if straight else 1 + .055*sin(3*a+.26*i) + .038*cos(5*a-.15*i)
            row.append(p + (axis*cos(a)+across*sin(a))*(r*grain))
        rings.append(row)
    batch.grid(rings, mat, closed=True)


def _mantle(batch, path, radii, depth=.58):
    """A broken roll of snow on the upward-facing sector of a crooked limb."""
    rows = []
    for j in range(len(path)-1):
        d = (path[j+1]-path[j]).normalized()
        side = d.cross(UP).normalized()
        normal = side.cross(d)
        for i in range(7 if j == len(path)-2 else 6):
            t = i/6
            p = path[j].lerp(path[j+1], t)
            r = radii[j]*(1-t) + radii[j+1]*t
            s = (j+t)/(len(path)-1)
            strength = sin(pi*s)**.42 * (1 + .16*sin(19*s) + .08*cos(46*s))
            row = []
            for k in range(9):
                u = k/4-1
                a = u*(1.06 + .092*sin(25*s)) - .08
                h = r*(.89 + depth*strength*(1-u*u)**.52)
                row.append(p + (normal*cos(a) + side*sin(a))*h)
            rows.append(row)
    batch.grid(rows, frost.POWDER)


def _spruce(rng, level):
    """A bent leader, drooping boughs, serrated side sprays and snow saddles."""
    tree = frost.Batch()
    label = STANDS[level][0]
    bend = rng.uniform(-.55, .55)

    def stem(t):
        return V((bend*t**2, .17*sin(t*7), 20*t))

    _wood(tree, [stem(t/10) for t in range(11)],
          [.39-.365*t/10 for t in range(11)], label, sides=7)
    count = (42, 55, 74)[level]
    for i in range(count):
        h = .07 + .925*(i+rng.random())/count
        p = stem(h)
        a = i*2.39996 + rng.uniform(-.22, .22)
        ray = V((cos(a), sin(a), 0))
        across = ray.cross(UP)
        length = (.18 + 4.65*(1-h)**.72)*rng.uniform(.73, 1.17)
        weight = rng.uniform(.25, .48)
        spine, snow = [], []
        tips = label + " | Tips" if rng.random() < .4 else label
        laden = rng.random() < (.48, .32, .24)[level]
        for k in range(6):
            t = k/5
            m = p + length*(ray*t + UP*(.19*t**4-weight*t))
            width = (.035 + .225*(1-t)**.65)*length
            ridge = UP*(width*.52)
            edge = across*width
            spine.append((m-edge, m+ridge, m+edge))
            snow.append((m-edge*.72+ridge*.32, m+ridge*1.35, m+edge*.69+ridge*.36))
            if level == 2 and k in (1, 2, 3):
                for sign in (-1, 1):
                    wing = across*width*sign
                    end = m + ray*length*.38 + wing*1.7
                    tree.grid(((m-edge*.4, m+edge*.4),
                               (end-edge*.07, end+edge*.07)), tips)
        tree.grid(spine, tips)
        if laden:
            tree.grid(snow[1:5], label + " | Snow")
    return tree.model(label)


def _valley(rng):
    # The pole terminates at -14. The ground meets it just above that point.
    rows = []
    for j in range(-38, 39):
        row = []
        for i in range(-38, 39):
            x, y = 3.2*i, 3.2*j
            swell = min(1., (x*x+y*y)/1900)
            z = -13.46 + .12*sin(.79*x+.46*y) + swell*(.7+1.5*cos(.17*x)*sin(.19*y))
            row.append((x, y, z))
        rows.append(row)
    ground = frost.Batch()
    ground.grid(rows, FIELD)
    ground.model("Garden | Snow over the lawn")
    # Two full rings for both the side track and the feeder's reverse angle.
    # The near trees leave the entire negative-Y camera corridor open.
    for level, (radius, crest, count) in enumerate(((76, 11., 84), (46, 6., 55),
                                                   (26, 2.4, 25))):
        models = [_spruce(rng, level) for _ in range(2)]
        for i in range(count):
            a = (i + rng.uniform(-.28, .28))/count
            theta = a*tau if level < 2 else -.54 + 4.07*a
            r = radius+rng.uniform(-2.2, 2.2)
            x, y = -4 + r*cos(theta), r*sin(theta)
            top = crest + 2.45*sin(5*theta+level) + rng.uniform(-2.2, 2.2)
            # Let the low sun reach the perch through an opening in the wood.
            top -= 2.4*exp(-((theta-2.27)/.32)**2)
            if x < -13 and abs(y+.455*x) < 9:
                top = min(top, -.43*x - 4.4)
            tree = models[i] if i < 2 else w.obj("Spruce", rng.choice(models).data)
            tree.location = (x, y, -15.25)
            tree.rotation_euler.z = rng.uniform(0, tau)
            scale = (top+15.25)/20
            spread = scale*rng.uniform(.91, 1.29)
            tree.scale = (spread, spread, scale)


def _fork(tree, rng, p, reach, r, depth):
    """Keep the original direction through a fork, then kick up new growth."""
    side = reach.cross(UP).normalized()
    kink = side * (reach.length*rng.uniform(-.135, .135))
    path = [p, p + reach*.36 + kink, p + reach*.68 + kink*.64, p + reach]
    sizes = (r, .81*r, .61*r, .35*r)
    _wood(tree, path, sizes, sides=6)
    if r > .075 and abs(reach.z) < .57*reach.length:
        _mantle(tree, path, sizes)
    if not depth:
        return
    for j in (1, 2, 3):
        length = reach.length*rng.uniform(.37, .68)
        spread = rng.uniform(.32, .91) * (-1 if j == 2 else 1)
        if j == 3:
            spread *= -.31
        aim = reach.normalized() + side*spread + UP*rng.uniform(-.13, .52)
        _fork(tree, rng, path[j], aim.normalized()*length, r*.42, depth-1)


def _orchard(rng):
    # These open crowns bracket the flight instead of running across the cheek.
    for x, y, height in ((-31, 1, 7.3), (-27, 12, 2.6), (-16.6, 16, 5.1),
                         (-2.2, 15, 8.4), (7.7, 11.6, 6.1), (12, 4, 8.9),
                         (12.5, -8.4, 7.2)):
        tree = frost.Batch()
        a = rng.uniform(0, tau)
        spine = [V((x+.48*sin(.88*j+a), y+.43*cos(j+a), z))
                 for j, z in enumerate((-14.6, -8.4, -5.2, -2.7, -.5, height*.43,
                                        height*.69, height))]
        _wood(tree, spine, (.82, .64, .54, .46, .38, .29, .18, .043), sides=13)
        for j, p in enumerate(spine[2:]):
            angle = a+2.42*j
            length = rng.uniform(1.7, 3.78)
            reach = V((length*cos(angle), length*sin(angle), rng.uniform(.35, 1.4)))
            _fork(tree, rng, p, reach, .17-.025*j, 3)
        tree.model("Orchard | Bare fruit tree")


def _berries(tree, p, count):
    """Pendant red fruit with a dark calyx and thin frost on the upper lobes."""
    for j in range(count):
        a = 2.4*j
        q = p + V((.125*cos(a), .132*sin(a), -.16-.065*(j % 2)))
        r = .066 + .009*cos(3*a)
        _wood(tree, (p, p.lerp(q, .46)+UP*.058, q), (.012, .008, .006), TWIG, 5)
        rows = []
        for i in range(9):
            t = pi*(i/8-.5)
            row = []
            for b in w.angles(13):
                width = r*(.05 + .95*cos(t))*(1+.049*sin(5*b+a))
                row.append(q + V((width*cos(b), width*sin(b), r*.92*sin(t))))
            rows.append(row)
        tree.grid(rows, FRUIT, closed=True)
        _wood(tree, (q-UP*(.84*r), q-UP*(1.025*r)), (.019, .011), BARK, 5)
        if j % 2 == 0:
            tree.grid([[q+(v-q)*1.063 for v in row] for row in rows[-3:]],
                      frost.POWDER, closed=True)


def _launch(ctx, dip, rng):
    tree = frost.Batch()
    support = V((-14.8, 5.1, -2.16))
    spine = [V((-15.9, 5.8, -14.6)), V((-15.6, 5.6, -7.2)), support,
             V((-15.66, 4.12, .43)), V((-16.66, 2.81, 3.1)), V((-18.2, 1.3, 5.45))]
    _wood(tree, spine, (.72, .62, .46, .36, .235, .085), sides=15)
    _fork(tree, rng, spine[3], V((-2.2, -.62, 1.3)), .22, 3)
    _fork(tree, rng, spine[4], V((-2.6, -.36, .2)), .13, 3)
    tree.model("Orchard | Launch tree")

    arm = frost.Batch()
    c = frost.LAUNCH - UP*frost.RADIUS
    path = [V((-11.27, -2.25, .71)), V((-10.67, -1.72, .78)),
            V((-10.14, -.98, 1.07)), c-V((0, .84, 0)),
            c-V((0, .72, 0)), c, c+V((0, .72, 0)), c+V((0, .84, 0)),
            V((-10.4, 2.14, 1.03)), V((-11.53, 3.55, .81)),
            V((-12.58, 4.34, -.22)), support]
    sizes = (.024, .058, .081, .107, .115, .115, .115, .118, .145, .179, .245, .32)
    _wood(arm, path, sizes, TWIG, 48, seat=True)
    frost.seat(arm, frost.LAUNCH)
    _mantle(arm, path[:4], sizes[:4])
    _mantle(arm, path[7:], sizes[7:])
    spur = (path[9], V((-11.97, 3.21, 1.2)), V((-12.39, 3.03, 1.29)))
    _wood(arm, spur, (.056, .031, .011), TWIG)
    _berries(arm, spur[-1], 3)
    _fork(arm, rng, path[1], V((-.59, -.35, -.26)), .034, 2)
    _fork(arm, rng, path[10], V((-.7, -.91, .21)), .098, 2)
    for k in range(28):
        # Fine, interrupted bands on the flank, outside the entire toe wrap.
        y = rng.uniform(frost.DRY+.015, .71) * (-1 if k % 2 else 1)
        a = rng.uniform(-2.36, -1.17)
        scar = [c + V((.114*sin(a+b), y, .114*cos(a+b))) for b in (-.11, 0, .11)]
        _wood(arm, scar, (.001, .004, .001), BUD if k % 3 else BARK, 5)
    bough = arm.model("Orchard | Spring under the toes")
    if ctx.id not in {"04", "12"}:
        return
    # A single mesh includes the snow, bark and fruit. Anchor its root in the
    # trunk and keep the whole contact patch at the bird's exact displacement.
    bough.shape_key_add(name="Rest")
    flex = bough.shape_key_add(name="Elastic bend")
    flex.slider_min = -1
    for v in flex.data:
        weight = min(1., max(0., (support.y-v.co.y)/4.))
        v.co.z += .05*weight*weight*(3-2*weight)
    launch = ctx.id == "04"
    cue = ctx.event("launch" if launch else "depart")
    for i in range(max(0, cue-9), min(ctx.n, cue+62)):
        if launch:
            z = dip(ctx, i)
        else:
            # One quiet movement as the departing bird passes above the tree.
            z = .021*sin(pi*min(1., max(0., (i-cue-36)/22)))**2
        flex.value = z/.05
        flex.keyframe_insert(data_path="value", frame=i+1)


def _foreground(rng):
    # The first camera passes between these two twigs, then transfers focus
    # from the release point to the feeder. Both stay west of the side track.
    tree = frost.Batch()
    p = frost.OPENING - UP*.073
    path = [V((-15.46, -15.1, -14.6)), V((-15.1, -14.8, -.5)),
            V((-15.44, -13.1, 2.62)), V((-16.14, -11.42, 4.18)),
            p-V((0, .16, 0)), p+V((0, .16, 0)), V((-16.66, -10.18, 4.67)),
            V((-16.74, -9.93, 4.99))]
    radii = (.58, .34, .18, .084, .052, .052, .026, .009)
    _wood(tree, path, radii, TWIG, 12)
    _mantle(tree, path[3:7], radii[3:7], depth=.56)
    _fork(tree, rng, path[2], V((-.6, -.69, 1.8)), .098, 3)
    _fork(tree, rng, path[3], V((.35, .39, .53)), .034, 2)
    _berries(tree, path[3], 2)
    # Rime feathers grow in short combs, with a few chipped tips at the focus.
    for _ in range(42):
        t = rng.uniform(.06, .96)
        q = path[3].lerp(path[4], t)
        q += V((-.045, 0, .036))*(1.4-.5*t)
        tip = q+V((-.022, -.006, rng.uniform(.019, .061)))
        _wood(tree, (q, tip), (.005, .0008), frost.ICE, 5)
    tree.model("Orchard | Frost at the first focus")

    other = frost.Batch()
    branch = [V((-19.4, -2.8, -14.6)), V((-18.1, -3.2, -1.8)),
              V((-16.74, -4.13, 1.68)), V((-15.42, -4.74, 3.42)),
              V((-14.14, -5.16, 3.54))]
    radii = (.64, .42, .24, .12, .032)
    _wood(other, branch, radii, sides=11)
    _mantle(other, branch[-3:], radii[-3:])
    _fork(other, rng, branch[2], V((.74, .82, 2.25)), .12, 3)
    _fork(other, rng, branch[-1], V((.36, -.18, .67)), .033, 2)
    other.model("Orchard | Second row of buds")


def garden(ctx, dip):
    _materials()
    w.group("Garden | Evergreen distance")
    _valley(Random(409))
    w.group("Garden | Orchard")
    _orchard(Random(503))
    w.group("Garden | Crabapple")
    _foreground(Random(516))
    _launch(ctx, dip, Random(612))
