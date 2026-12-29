"""A moonlit tree line for both garden cameras. Call detail() after world.woods()."""
from math import cos, exp, pi, sin
from random import Random

from mathutils import Vector as V

import world as w

_UP = V((0, 0, 1))


class _Growth:
    """Collect connected sweeps, folded sprays and leaf blades into one mesh."""

    def __init__(self):
        self.verts, self.faces, self.slots = [], [], []

    def grid(self, rows, slots, closed=False):
        start, n = len(self.verts), len(rows[0])
        for row in rows:
            self.verts.extend(row)
        for i in range(len(rows)-1):
            a = start + i*n
            for j, slot in enumerate(slots):
                b, c = a+j, a+(j+1) % n
                self.faces.append((b, c, c+n, b+n))
                self.slots.append(slot)
        if closed:
            end = len(self.verts)
            self.faces.extend((tuple(reversed(range(start, start+n))), tuple(range(end-n, end))))
            self.slots.extend((slots[0], slots[0]))

    def wood(self, path, radii, sides=8):
        # Carry the cross-section down the branch so furrows follow each fork.
        rings, axis = [], V((1, 0, 0))
        for i, (p, r) in enumerate(zip(path, radii)):
            tangent = (path[min(i+1, len(path)-1)] - path[max(i-1, 0)]).normalized()
            axis -= tangent * tangent.dot(axis)
            if axis.length_squared < 1e-6:
                axis = tangent.orthogonal()
            axis.normalize()
            across = tangent.cross(axis)
            ring = []
            for a in w.angles(sides):
                ridge = 1 + .095*sin(3*a + .33*i) + .053*cos(5*a - .2*i)
                ring.append(p + (axis*cos(a) + across*sin(a)) * (r*ridge))
            rings.append(ring)
        self.grid(rings, (0,)*sides, closed=True)

    def mesh(self, name, materials):
        obj = w.mesh(name, self.verts, self.faces, materials[0])
        for mat in materials[1:]:
            obj.data.materials.append(w.palette[mat])
        if len(materials) > 1:
            obj.data.polygons.foreach_set('material_index', self.slots)
        return obj


def _fir(rng, mat):
    """Stagger the boughs around a bent leader, with a folded fan on each side."""
    tree = _Growth()
    phase = rng.random()*pi

    def stem(d):
        return V((.09*sin(1.33*d + phase), .068*cos(d), -d))

    depths = [11, *[i*.5 for i in range(14, 0, -1)], -.12]
    tree.wood([stem(d) for d in depths], [.008 + .014*d for d in depths], 6)
    for i in range(63):
        t = (i + 1)/63
        theta = phase + 2.4*i + rng.uniform(-.31, .31)
        out = V((cos(theta), sin(theta), 0))
        side = V((-out.y, out.x, 0))
        p = stem(t*6.4)
        size = (.07 + t**.71) * rng.uniform(.72, 1.21)
        length = out * size
        droop = _UP * (size * rng.uniform(.19, .49) - .11)
        spine = []
        for u in (0, .28, .53, .78, 1):
            mid = p + (length-droop)*u + _UP*(.08*u**3)
            width = side * size * (.11-.106*u)
            spine.append((mid+width, mid+_UP*(.048*size), mid-width))
        tree.grid(spine, (0, 0))
        # Each spray forks and turns up at the tip, leaving air between tiers.
        for hand in (-1, 1):
            for j in range(3):
                u = j*.265
                base = p + (length-droop)*u
                wing = side * (size * hand * (.33-.06*j))
                mid = base + (length-droop)*.23 + wing*.6
                tip = base + (length-droop)*.47 + wing + _UP*(.08 + size*.06)
                fan = [(base-wing*.18, base+_UP*.04, base+wing*.07),
                       (mid-wing*.63, mid+_UP*(.092*size), mid+wing*.43),
                       (tip-wing*.08, tip+_UP*.025, tip+wing*.04)]
                tree.grid(fan if hand < 0 else [row[::-1] for row in fan], (0, 0))
    return tree.mesh("Fir sprays", (mat,))


def _distant(rng):
    # Wrap the two directions of view. Keep the easternmost branches west of
    # the desk at X=16, even as the opening lens moves round the feeder.
    for depth, (rx, ry, height, count, mat) in enumerate((
            (13.55, 19.8, 4.0, 46, "Mist"), (11.4, 15.0, 2.35, 38, "Firs"),
            (9.1, 10.4, .45, 28, "Pine"))):
        models = [_fir(rng, mat) for _ in range(2)]
        bank = []
        for i in range(count):
            angle = -.99 + 4.14*(i + rng.uniform(-.24, .24))/(count-1)
            gap = max(exp(-((angle-a)/.38)**2) for a in (.37, 1.65))
            crest = height + .67*sin(5*angle + depth) - 1.95*gap
            z = crest + rng.uniform(-.94, .94)
            fir = models[i] if i < 2 else w.obj("Fir", rng.choice(models).data)
            fir.location = (rx*cos(angle), ry*sin(angle), z)
            # Continue the northern hills round the east side of the garden.
            # The low folded bank hides the bases even in the tall framing.
            foot = V(((rx-.65)*cos(angle), (ry-.75)*sin(angle), crest-4.3))
            out = V((cos(angle), sin(angle), 0))
            bank.append((foot-_UP*22-out*.9, foot-_UP*1.1-out*.43,
                         foot+_UP*(.34*sin(9*angle)), foot+out*.62-_UP*.48))
            fir.rotation_euler.z = rng.uniform(-pi, pi)
            size = rng.uniform(.86, 1.18)
            fir.scale = (size, size, rng.uniform(.93, 1.27))
        slope = _Growth()
        slope.grid(bank, (0, 0, 0))
        slope.mesh("Forest floor", (mat,))


def _leaf(tree, rng, root, direction):
    """A rolled blade with scalloped edges and a raised, tapering midrib."""
    along = direction.normalized()
    roll = rng.uniform(-1.32, 1.32)
    axis = along.cross(_UP).normalized()
    side = axis*cos(roll) + along.cross(axis)*sin(roll)
    normal = side.cross(along)
    length = rng.uniform(.26, .53)
    curl = rng.uniform(-.35, .29)
    breadth = length*rng.uniform(.146, .225)
    blade = []
    for i in range(13):
        t = i/12
        arch = sin(pi*t)
        r = breadth * (.006 + arch**.74) * (1.13-.32*t)
        mid = root + length*(along*t + normal*(curl*t*t + .055*arch))
        mid += side * (.14*r*sin(1.6*pi*t))
        lip = side * (r if i % 2 else .92*r)
        fold = normal*r
        blade.append((mid-lip-fold*(.13+.34*t), mid-side*(.034*r),
                      mid+side*(.034*r), mid+lip-fold*(.37-.24*t)))
    shade = rng.choice((1, 1, 1, 2))
    tree.grid(blade, (shade, 3, shade))


def _shoot(rng):
    tree = _Growth()
    branch = [V(p) for p in ((0, 0, 0), (.38, .08, .27), (.76, .13, .33),
                             (1.24, .08, .37), (1.53, -.03, .61),
                             (1.87, -.07, .72), (2.18, -.03, .98))]
    tree.wood(branch, (.083, .072, .057, .044, .031, .019, .008))
    for j, p in enumerate(branch[1:-1]):
        sign = (-1)**j
        tilt = V((rng.uniform(.24, .59), sign*rng.uniform(.36, .72),
                  rng.uniform(.19, .73)))
        twig = [p, p + tilt*.36 + _UP*.07, p + tilt*.68, p + tilt + _UP*.08]
        tree.wood(twig, (.027, .021, .014, .005), 5)
        for point in twig[1:]:
            for hand in (-1, 1):
                leaf = tilt*.69 + V((hand*.47, -hand*sign*.43, rng.uniform(-.4, .45)))
                _leaf(tree, rng, point, leaf)
    _leaf(tree, rng, branch[-1], branch[-1]-branch[-2])
    return tree.mesh("Leafy shoot", ("Grove bark", "Wax leaf", "Pine", "Firs"))


def _edges(rng):
    # Reuse the set's colours. A stretched field follows the upright trunks.
    bark = w.palette["Bark"].copy()
    bark.name = "Grove bark"
    w.palette["Grove bark"] = bark
    nodes = bark.node_tree.nodes
    noise = next(n for n in nodes if n.bl_idname == "ShaderNodeTexNoise")
    coord, scale = nodes.new("ShaderNodeTexCoord"), nodes.new("ShaderNodeMapping")
    coord.location, scale.location = (-1110, 0), (-865, 0)
    scale.inputs["Scale"].default_value = (4, 4, .39)
    bark.node_tree.links.new(coord.outputs["Object"], scale.inputs["Vector"])
    bark.node_tree.links.new(scale.outputs["Vector"], noise.inputs["Vector"])
    leaf = w.palette["Leaf"].copy()
    leaf.name = "Wax leaf"
    w.palette["Wax leaf"] = leaf
    inputs = leaf.node_tree.nodes["Principled BSDF"].inputs
    inputs["Coat Weight"].default_value = .24
    inputs["Coat Roughness"].default_value = .28
    inputs["Emission Strength"].default_value = .075

    shoots = [_shoot(rng) for _ in range(3)]
    # Trunks bracket the wide east-facing shot and the tighter north-facing one.
    sites = ((7.7, -9.1, 1.34), (5.8, 10.1, -1.95), (-6.6, 7.6, .16),
             (-11.6, 6.7, .45), (9.1, -4.9, -.93))
    for n, (x, y, angle) in enumerate(sites):
        tree = _Growth()
        path = [V((.47*sin(i*1.04+n), .31*cos(i*.91+n), z))
                for i, z in enumerate((-13, -5, -2.6, -.65, .21, 2.7, 5.2, 6.6, 9.5, 14))]
        tree.wood(path, (.64, .5, .47, .39, .41, .32, .26, .25, .16, .055), 14)
        trunk = tree.mesh("Gnarled trunk", ("Grove bark",))
        trunk.location = (x, y, 0)
        for j, k in enumerate((2, 3, 4, 6, 7, 8)):
            shoot = shoots[j] if n == 0 and j < 3 else w.obj("Shoot", rng.choice(shoots).data)
            shoot.parent, shoot.location = trunk, path[k]
            shoot.rotation_euler = (rng.uniform(-.46, .46), rng.uniform(-.49, .24),
                                    angle + (pi if j % 3 == 2 else 0) + rng.uniform(-.54, .54))
            size = rng.uniform(.75, 1.32)
            shoot.scale = (size, size, size)


def detail():
    """Retain the sky, distant ridges, lights and sparse glints in world.woods()."""
    forest = w.bpy.data.collections.get("05 | Forest layers")
    if forest:
        for obj in forest.objects:
            if obj.name.partition(".")[0] in {"Fir", "Canopy", "Sapling", "Bough", "Leaf"}:
                obj.hide_render = obj.hide_viewport = True

    rng = Random(951)
    w.group("05 | Forest skyline")
    _distant(rng)
    w.group("05 | Woodland margins")
    _edges(rng)
    for x, y, z, r in ((10.6, -4.5, 1.44, .022), (10.4, -4.2, 1.65, .011),
                       (8.4, -6.8, -1.7, .023), (11.2, -7.2, 3.8, .019)):
        w.oval("Eastern glint", (x, y, z), (r, r, r), "Sunspots", n=8)
