"""Wind-packed drifts, branch rime and the small pieces that come loose."""
from math import ceil, cos, exp, pi, sin, tau
from random import Random

from mathutils import Vector as V

import world as w

POWDER = "Winter | Powder"
ICE = "Winter | Fractured ice"
FLAKE = "Winter | Airborne snow"
LAUNCH = V((-10, .2, 1.30))
OPENING = V((-16.50, -10.65, 4.40))
RAIL = V((0, 0, 0))
RADIUS = .115
DRY = .41


class Batch:
    """Keep connected surfaces and small details together on one editable mesh."""
    def __init__(self):
        self.verts, self.faces, self.slots, self.materials = [], [], [], []

    def face(self, ids, mat):
        if mat not in self.materials:
            self.materials.append(mat)
        self.faces.append(tuple(ids))
        self.slots.append(self.materials.index(mat))

    def grid(self, rows, mat, closed=False):
        start, n = len(self.verts), len(rows[0])
        for i, row in enumerate(rows):
            self.verts.extend(row)
            if i:
                a = start + (i-1)*n
                for j in range(n if closed else n-1):
                    b, c = a+j, a+(j+1) % n
                    self.face((b, c, c+n, b+n), mat)
        if closed:
            end = len(self.verts)
            self.face(reversed(range(start, start+n)), mat)
            self.face(range(end-n, end), mat)

    def chip(self, p, r, rng, mat=ICE):
        """A tilted, chipped platelet. The silhouettes survive native defocus."""
        base = len(self.verts)
        rot = rng.random()*tau
        x = V((cos(rot), sin(rot), 0))
        y = V((-x.y, x.x, rng.uniform(-1.35, 1.35))).normalized()
        z = x.cross(y) * r
        self.verts.extend((p+z*.55, p-z*.36))
        for j in range(6):
            a = (j + rng.uniform(-.13, .13))*pi/3
            self.verts.append(p + (x*cos(a) + y*.73*sin(a)) * (r*rng.uniform(.72, 1.2)))
        for j in range(6):
            a, b = base+2+j, base+2+(j+1) % 6
            self.face((base, a, b), mat)
            self.face((base+1, b, a), mat)

    def model(self, name, parent=None, smooth=True):
        o = w.mesh(name, self.verts, self.faces, self.materials[0], parent, smooth=smooth)
        for mat in self.materials[1:]:
            o.data.materials.append(w.palette[mat])
        if len(self.materials) > 1:
            o.data.polygons.foreach_set('material_index', self.slots)
        return o


def finishes():
    snow = w.paint(POWDER, "dce7ed", rough=.74, texture=63)
    tree = snow.node_tree
    noise = next(n for n in tree.nodes if n.bl_idname == "ShaderNodeTexNoise")
    coord = tree.nodes.new("ShaderNodeTexCoord")
    coord.location = (-880, 0)
    tree.links.new(coord.outputs["Object"], noise.inputs["Vector"])
    noise.inputs["Detail"].default_value = 2
    bump = next(n for n in tree.nodes if n.bl_idname == "ShaderNodeBump")
    bump.inputs["Distance"].default_value = .003
    bump.inputs["Strength"].default_value = .19
    for mat, color, rough in ((ICE, "edf7fa", .37), (FLAKE, "e7f2f6", .48)):
        m = w.paint(mat, color, rough=rough)
        p = m.node_tree.nodes["Principled BSDF"].inputs
        p["IOR"].default_value = 1.31
        p["Sheen Weight"].default_value = .24


def _lid(root, rng):
    # The graphite lid ends at X .245 / 4.045, Y ±2.1, Z 4.35. Concentrate
    # samples at its edges, where the scoured lip is visible against the sky.
    cap, n = Batch(), 57
    rows = []
    for j in range(n):
        row = []
        v = sin(pi*(j/(n-1) - .5))
        for k in range(n):
            u = sin(pi*(k/(n-1) - .5))
            corner = .042*(u*v)**14
            x = 2.145 + u*(1.915 - corner + .029*sin(9*v+2) + .018*cos(26*v))
            y = v*(2.112 - corner + .024*cos(12*u+1) + .012*sin(33*u))
            shoulder = ((1-u**14)*(1-v**14))**.45
            drift = .176 + .051*u + .037*sin(2.6*x + 1.4*y) + .023*cos(4*y-x)
            crust = .011*cos(14*y+4*x)*sin(11*x) + .006*sin(21*y-8*x)
            z = 4.395 + shoulder*drift + crust + .019*cos(9*u+7*v)
            row.append(V((x, y, z)))
        rows.append(row)
    cap.grid(rows, POWDER)
    rim = [*range(n), *range(2*n-1, n*n, n), *range(n*n-2, n*n-n-1, -1),
           *range(n*n-2*n, 0, -n)]
    base = len(cap.verts)
    for j, a in enumerate(rim):
        p = cap.verts[a]
        # Return the underside into the roof. Never extend down the front panel.
        cap.verts.append((2.145 + .935*(p.x-2.145), .935*p.y, 4.337))
        k = (j+1) % len(rim)
        cap.face((a, base+j, base+k, rim[k]), POWDER)
    cap.face(reversed(range(base, base+len(rim))), POWDER)
    cap.model("Snow | Sculpted rain lid", root)
    grit = Batch()
    for _ in range(95):
        p = cap.verts[rng.choice(rim)]
        grit.chip(p, rng.uniform(.006, .025), rng)
    grit.model("Snow | Fractured rim", root, smooth=False)


def crumble(batch, p, normal, radius, rng):
    """A compact, ragged clod embedded in a drift. All pieces share its mesh."""
    side = V((normal.z, 0, -normal.x)).normalized()
    along = normal.cross(side)
    stretch = rng.uniform(.72, 1.54)
    rows = []
    for h, width in ((-.62, .68), (.02, 1.), (.55, .81), (.82, .29)):
        row = []
        for a in w.angles(7):
            v = side*cos(a) + along*(stretch*sin(a))
            row.append(p + radius*(normal*h + v*width*rng.uniform(.78, 1.19)))
        rows.append(row)
    batch.grid(rows, POWDER, closed=True)


def _shoulder(center, side, t, u, near=DRY, far=.69, height=.043):
    """Uneven windward drift, deeply scalloped at both ends of a patch."""
    phase = side*(8*near + center.x)
    # Warp the two ends inwards. No part of a drift can enter the sole patch.
    start = .12*(.5+.5*cos(7*u+phase)) + .065*u*u
    stop = 1 - .18*(.5+.5*sin(6*u+phase)) - .084*u*u
    v = start+(stop-start)*t
    y = near + (far-near)*v
    # Sample the width at the warped position so adjacent rows cannot fold.
    spread = .36 + .57*sin(pi*v)**.54 + .127*sin(19*v+phase) + .093*cos(38*v)
    angle = -.5 + .21*sin(7*v+phase) + .091*cos(23*v+phase) + u*spread
    depth = height*(.89 + .23*sin(12*v+phase+u) + .14*cos(23*v+3*u) + .09*sin(36*v))
    edge = (max(0., 1-u*u)*max(0., sin(pi*t)))**.63
    r = RADIUS - .004 + depth*edge
    return center + V((r*sin(angle), side*y, r*cos(angle)-RADIUS))


def seat(batch, center, long=False):
    """Snow flanks the two dry landing patches. The soles meet wood at Z zero."""
    rng = Random(108 if long else 385)
    for side in (-1, 1):
        patches = [(DRY, .69, .043)]
        if long:
            if side < 0:
                patches.extend(((.696, .826, .023), (.89, 1.264, .051), (1.23, 1.59, .037)))
            else:
                patches.extend(((.654, 1.19, .035), (1.36, 1.59, .051)))
        for patch in patches:
            rows = [[_shoulder(center, side, j/32, k/8-1, *patch) for k in range(17)]
                    for j in range(33)]
            batch.grid(rows if side > 0 else rows[::-1], POWDER)
            for k in range(41):
                t = rng.uniform(.055, .96)
                u = rng.uniform(-.89, .78)
                p = _shoulder(center, side, t, u, *patch)
                normal = V((p.x-center.x, 0, p.z-center.z+RADIUS)).normalized()
                room = min(abs(p.y-center.y)-DRY, 1.59-abs(p.y-center.y))
                r = min(room*.5, rng.uniform(.008, .029) if k < 13 else rng.uniform(.002, .009))
                if r > .001:
                    if k < 13:
                        crumble(batch, p, normal, r, rng)
                    else:
                        batch.chip(p, r, rng)


def _grip_finish(root):
    """Keep the original longitudinal grain and add a finer, worn contact band."""
    rail = next(o for o in root.children if o.name.partition(".")[0] == "Landing rail")
    mat = rail.data.materials[0].copy()
    mat.name = "Winter | Worn bamboo"
    rail.data.materials[0] = mat
    nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
    p = nodes["Principled BSDF"].inputs
    coord = next(n for n in nodes if n.bl_idname == "ShaderNodeTexCoord")
    size = nodes.new("ShaderNodeVectorMath")
    fibre = nodes.new("ShaderNodeTexNoise")
    bump = nodes.new("ShaderNodeBump")
    size.location, fibre.location, bump.location = (-990, -740), (-735, -740), (-235, -680)
    size.operation = 'MULTIPLY'
    size.inputs[1].default_value = (146, 8, 146)
    fibre.inputs["Scale"].default_value = 1
    fibre.inputs["Detail"].default_value = 1.5
    bump.inputs["Strength"].default_value = .13
    bump.inputs["Distance"].default_value = .0015
    link(coord.outputs["Object"], size.inputs[0])
    link(size.outputs[0], fibre.inputs["Vector"])
    link(fibre.outputs["Fac"], bump.inputs["Height"])
    link(p["Normal"].links[0].from_socket, bump.inputs["Normal"])
    link(bump.outputs["Normal"], p["Normal"])

    # A little contact polish follows the rail axis. The apron still shares
    # the standard material, and the geometric radius stays exactly .115.
    xyz = nodes.new("ShaderNodeSeparateXYZ")
    distance = nodes.new("ShaderNodeMath")
    wear = nodes.new("ShaderNodeMapRange")
    finish = nodes.new("ShaderNodeMath")
    xyz.location, distance.location = (-1100, 660), (-875, 660)
    wear.location, finish.location = (-648, 660), (-248, 640)
    distance.operation, finish.operation = 'ABSOLUTE', 'MULTIPLY'
    wear.inputs["From Min"].default_value = .17
    wear.inputs["From Max"].default_value = DRY
    wear.inputs["To Min"].default_value = .86
    wear.clamp = True
    link(coord.outputs["Object"], xyz.inputs[0])
    link(xyz.outputs["Y"], distance.inputs[0])
    link(distance.outputs[0], wear.inputs["Value"])
    link(p["Roughness"].links[0].from_socket, finish.inputs[0])
    link(wear.outputs["Result"], finish.inputs[1])
    link(finish.outputs[0], p["Roughness"])


def feeder(root):
    w.group("Garden | Snow on Bamboo")
    rng = Random(1340)
    _grip_finish(root)
    _lid(root, rng)
    edge = Batch()
    seat(edge, RAIL, long=True)
    # Side cheeks are .16 wide at Y ±1.68 and end at Z .094. Sheltered
    # channels, logo, front apron, seed tray, sensor and lens stay untouched.
    for side in (-1, 1):
        for start, end, deep in ((-.187, .197, .059), (.215, .42, .022)):
            rings = []
            for j in range(19):
                t = j/18
                f = .035 + .965*sin(pi*t)**.48
                x = start + (end-start)*t
                y = side*(1.697 + .006*sin(7*t))
                h = deep*(.88 + .21*cos(10*t+side) + .07*sin(18*t))
                rings.append([(x, y+.061*f*cos(a), .093+f*h*sin(a)) for a in w.angles(12)])
            edge.grid(rings, POWDER, closed=True)
    edge.model("Snow | Rail ends and exposed cheeks", root)


def _fall(ctx, times):
    """Linked vertical repeats travel without a wrap key or a motion-blur streak."""
    w.group("Garden | Flurries")
    rng = Random(707)
    pitch = 27.
    # Pin the last frame of 04 to the first of 05 across their shared slow ramp.
    epoch = ctx.start/ctx.fps
    if ctx.id == "04":
        epoch += ctx.n/ctx.fps - times[-1]
    # Nothing falls inside the feeder, in the grip plane or between the macro
    # lens and the feet. Distant clusters need extra width to survive defocus.
    bands = ((-9.2, -3.85, 13, .018), (2.76, 6.8, 32, .024), (9, 20, 32, .037))
    for near, far, count, size in bands:
        for _ in range(6):
            drift = Batch()
            speed, phase = rng.uniform(3.5, 7.7), rng.random()*tau
            for _ in range(count):
                p = V((rng.uniform(-20, 12), rng.uniform(near, far),
                       pitch*(rng.random() - .5)))
                drift.chip(p, size*(.43 + .57*rng.random()**2), rng, FLAKE)
            root = w.obj("Snow | Breeze")
            panel = drift.model("Snow | Fine ice", root, smooth=False)
            offset = (epoch*speed) % pitch
            for j in range(1, 1 + ceil((offset + speed*times[-1])/pitch)):
                w.obj("Snow | Fine ice", panel.data, root, (0, 0, pitch*j))
            for i in sorted({*range(0, ctx.n, 4), ctx.n-1}):
                t = times[i]+epoch
                root.location = (.86*sin(.71*t+phase) + .21*cos(2.4*t+phase),
                                 .22*sin(1.7*t+phase), -offset-speed*times[i])
                root.keyframe_insert(data_path="location", frame=i+1)


def _release(ctx, times, root, dip):
    # Each chip is already resting on a snow shoulder before the impulse.
    # Stagger the two foot strikes. Launch disturbs both sides at once.
    if ctx.id == "01":
        cue, count, size = round(.18*(ctx.n-1)), 6, .021
    elif ctx.id == "04":
        cue, count, size = ctx.event("launch"), 9, .029
    elif ctx.id == "05":
        cue, count, size = ctx.contact, 12, .013
    else:
        return
    w.group("Garden | Loose crystals")
    rng, shapes = Random(146+ctx.shot), []
    for j in range(count):
        side = 1 if j % 3 == 2 else -1
        start = cue + (2 if ctx.id == "05" and side > 0 else 0)
        if start >= ctx.n:
            continue
        parent = root if ctx.id == "05" else None
        if j < 3:
            chip = Batch()
            chip.chip(V((0, 0, 0)), 1, rng)
            o = chip.model("Snow | Loose crystal", parent, smooth=False)
            shapes.append(o.data)
        else:
            o = w.obj("Snow | Loose crystal", rng.choice(shapes), parent)
        radius = size*rng.uniform(.52, 1.15)
        o.scale = (radius,)*3
        if ctx.id == "01":
            p = OPENING + V((rng.uniform(-.02, .02), rng.uniform(-.052, .052), 0))
            velocity = V((rng.uniform(-2.2, -.8), -.8, rng.uniform(.14, 1.6)))
        else:
            center = LAUNCH if ctx.id == "04" else RAIL
            p = _shoulder(center, side, rng.uniform(.2, .49), rng.uniform(-.78, -.21))
            # At the ramp's slowest point the first six contact pictures
            # cover only 19 ms of travel. Send a few chips wide off the back
            # of the rail so the macro sees a fan to the left of the ankle.
            if ctx.id == "05" and side < 0:
                speed = 5.3 + .82*j + rng.uniform(-.66, .66)
                velocity = V((-speed, -rng.uniform(.14, 1.74), rng.uniform(3.5, 6.8)))
            else:
                velocity = V((-rng.uniform(2.6, 5.2), side*rng.uniform(.32, 1.5),
                              rng.uniform(3.4, 6.4)))
        spin = rng.uniform(-27, 24)
        drag = rng.uniform(.077, .143)
        gravity = 15*9.81
        # Analytic linear drag. Evaluate the original launch state at each
        # sample, including when a camera move slows to a fraction of real time.
        first = max(0, start - (9 if ctx.id == "04" else 1))
        for i in range(first, ctx.n):
            t = max(0., times[i] - times[start])
            travel = drag*(1-exp(-t/drag))
            q = p + velocity*travel
            q.z -= gravity*drag*(t-travel)
            if ctx.id == "04" and i < start:
                q.z += dip(ctx, i)
            o.location = q
            o.rotation_euler = (spin*t, -spin*.43*t, spin*.65*t)
            o.keyframe_insert(data_path="location", frame=i+1)
            o.keyframe_insert(data_path="rotation_euler", frame=i+1)
            if q.z < -15:
                break


def weather(ctx, feeder_root, dip):
    from kinematics import motion_seconds

    times = [motion_seconds(ctx, i) for i in range(ctx.n)]
    _fall(ctx, times)
    _release(ctx, times, feeder_root, dip)
