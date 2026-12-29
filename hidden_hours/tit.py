"""The Hidden Hours. Original great tit, facing +X with its grip at the origin."""
from bisect import bisect_right
from math import atan2, cos, hypot, pi, sin, sqrt
from random import Random
from types import SimpleNamespace

from mathutils import Vector

import world as w
from flight_detail import _RING, _SECTIONS, _trace
from plumage import _attributes, _fibres, _shell, _smooth
from tit_coat import NECK, coat
from tit_macro import feet


_WING, _TAIL, _QUILL = "Tit | flight vanes", "Tit | tail vanes", "Tit | rachis"
_INK, _SLATE, _ASH, _SILVER, _CHALK, _MOSS = (
    Vector(w.rgb(code)) for code in (
        "283039", "465e71", "708496", "b2bdbf", "f0f0df", "909248"))


def _stations(outer, splits):
    """Spend extra rings on small separations along the trailing vane."""
    for i, (u, broad, narrow) in enumerate(_SECTIONS):
        radius = broad + (narrow-broad)*outer
        yield u, radius, 0
        if i in splits:
            end, wide, thin = _SECTIONS[i+1]
            for f, cut in ((.42, 0), (.49, .14), (.57, 0)):
                yield u + f*(end-u), radius + f*(wide+(thin-wide)*outer-radius), cut


def _barbs(vertices, faces, flow, tint, phase, long):
    """Short, swept edge fibres share the blade mesh and its rest-space grain."""
    rng = Random(round(phase*1000))
    stride = len(_RING)
    span = [p[1] for p in vertices[::stride]]
    for column, side, count in ((5, -1, 25 if long else 9), (0, 1, 12 if long else 4)):
        for i in range(count):
            y = span[-1]*(.39 + .57*(i+rng.random())/count)
            j = bisect_right(span, y)
            u = (y-span[j-1])/(span[j]-span[j-1])
            a, b = (j-1)*stride+column, j*stride+column
            start, end = Vector(vertices[a]), Vector(vertices[b])
            edge = start.lerp(end, u)
            along = (end-start).normalized()
            out = Vector((along.y, -along.x, 0))*side
            width = rng.uniform(.0015, .0045)
            reach = min(.67*(span[-1]-y), rng.uniform(.010, .025))
            root = edge - .002*out
            tip = edge + along*reach + out*rng.uniform(.0025, .007)
            tip.z += rng.uniform(-.002, .002)
            color = Vector(tint[4*a:4*a+3]).lerp(Vector(tint[4*b:4*b+3]), u)
            color *= rng.uniform(.88, 1.10)
            uv = Vector(flow[3*a:3*a+3]).lerp(Vector(flow[3*b:3*b+3]), u)
            k = len(vertices)
            for p in (root-width*along, root+width*along, tip):
                vertices.append(p)
                flow.extend((uv.x+14*(p.x-edge.x), uv.y+68*(p.y-y), uv.z))
                tint.extend((*color, 1))
            faces.append((k, k+1, k+2) if side < 0 else (k+1, k, k+2))


def _vane(parent, kind, i, start, length, width, sweep):
    """Closed asymmetric feather with a cambered blade and two fields of barbs."""
    primary = kind == "Primary"
    tail = kind == "Rectrix"
    long = primary or tail or kind == "Secondary"
    under = kind in ("Axillary", "Underwing", "Underwing tip")
    barred = kind in ("Greater covert", "Underwing")
    outer = _smooth(7, 0, i) if primary else 0
    phase = 2.39*i + .83*start[1]
    split = (5 + i%3, 9 + i%2) if long else ()
    length *= 1 + .007*sin(phase)
    sign = (i-4)/4 if tail else 1
    bias, bend = .14 + .23*outer, -.14
    dorsal, ventral = _INK.lerp(_SLATE, .56), _ASH.lerp(_SILVER, .44)
    if kind == "Secondary":
        inner = _smooth(2.4, 0, i)
        length *= 1 - .16*inner
        bend += .055*inner
        ventral = _SLATE.lerp(_ASH, .6)
    elif tail:
        bias, bend = .15*sign, .022*sign
        dorsal, ventral = _INK.lerp(_SLATE, .43), _INK.lerp(_ASH, .40)
    elif not long:
        dorsal, ventral = _SLATE.lerp(_ASH, .34), _SLATE.lerp(_ASH, .54)
        if kind == "Lesser covert":
            dorsal = dorsal.lerp(_MOSS, .17)
        if kind == "Axillary":
            ventral = _ASH.lerp(_SILVER, .17)

    vertices, flow, tint = [], [], []
    for u, spread, cut in _stations(outer, split):
        radius = width*spread
        y = length*u
        mid = length*(bend*u*u + .078*outer*u**5)
        z = .043*sin(pi*u) - .062*u*u + .004*sin(.62*i)*u**3
        if primary:
            z -= .010*i*u
        elif kind == "Axillary":
            z = -.088*_smooth(.06, .89, u)
        elif under:
            z = -.022*sin(pi*u) - .049*u*u
        if not long and kind != "Axillary":
            # Bury both courses at the carpus before they arc over the fan.
            z -= .68*start[2]*(1-_smooth(0, .39, u))
        roll = (.022*sin(.62*i+.6) + .026*outer)*u*u
        camber = .015 if tail else (.005 if primary else .009)
        thick = .00065 + (.007 if long else .0045)*sqrt(spread)*(1-.54*u)
        tip = _smooth(.68, .99, u)
        shift = radius*bias*(1-.80*tip)
        bar = _smooth(.722 if under else .766, .84, u) if barred else 0
        for j, q in enumerate(_RING):
            offset = radius*q - shift*abs(q)
            offset *= 1 - .19*tip*max(0, sign*q) - (cut if q == -1 else 0)
            ridge = z - camber*spread*q*q + roll*offset
            h = thick*sqrt(1-q*q)
            vertices.append((mid + shift + offset, y, ridge-h if j < 5 else ridge+h))
            rake = .57 + .36*u + (.21 if q < 0 else 0) + .043*sin(phase+7*u)
            flow.extend((offset*14, (y-rake*abs(offset))*(68+6*sin(phase)), phase))

            # Pale edges, a dark quill shadow and just one chalk band across
            # the tips of the coverts, including the visible side of the fold.
            color = ventral if j < 5 else dorsal
            if abs(q) == 1:
                color = color.lerp(_SILVER, .63 if q > 0 else .30)
            elif j > 5:
                color = color.lerp(_ASH, .69*max(0, q))
            if tail:
                white = _smooth(.71, 1, abs(sign))*_smooth(-.1, .61, q*sign)
                color = color.lerp(_CHALK, .89*white*_smooth(.08, .38, u))
            elif barred:
                color = color.lerp(_CHALK, bar*(.94 if under else 1))
            gain = .84 + .14*u + .076*sin(phase) + .085*abs(q)
            gain += .038*sin(phase+14*u-2.1*abs(q))
            tint.extend((*(color*gain), 1))

    count = len(_RING)
    faces = _shell(len(vertices)//count, count)
    if long:
        paths = (vertices[2::count], vertices[8::count])
    _barbs(vertices, faces, flow, tint, phase, long)
    blade = w.mesh(kind, vertices, faces, _TAIL if tail else _WING, parent, start)
    blade.rotation_euler.z = sweep
    _attributes(blade.data, flow, tint)
    if long:
        # Both faces have a vertex on the rib. The two splines taper out
        # before the tip and inherit every local sweep and wrist movement.
        shaft = w.strand("Shaft", paths[0][:2], .0024, _QUILL, blade)
        _trace(shaft, paths, .0024, _QUILL)
    return blade


def _shoulder(arm):
    """Short coverts turn around the leading edge, over and under the arm."""
    radius = (.18, .41, .119)
    cushion = w.oval("Leading edge", (0, .29, 0), radius, "Tit | scapulars", arm, n=40)
    vertices, faces, flow, tint = [], [], [], []
    for side in (-1, 1):
        for course in range(4):
            for i in range(16):
                phase = 2.4*i + 1.73*course + .37*side
                base = -.26 + .685*course + .119*sin(phase)
                lat = -1.285 + .153*(i + .48*(course % 2)) + .035*sin(phase)
                mantle = (.55 if side < 0 else .88)*_smooth(.82, -.78, lat+.19*course-.18)
                for row in range(9):
                    u = row/8
                    width = (.139 + .024*sin(2*phase))*(.04+sin(pi*u**1.46)**.45)
                    for col in range(5):
                        q = (col-2)/2
                        angle = base + (1.27 + .16*cos(phase) + .72*width*q)*u
                        a = lat + width*q + (.17 - .085*lat + .05*sin(phase))*u
                        x, y, z = cos(a)*cos(angle), sin(a), side*cos(a)*sin(angle)
                        normal = Vector((x/radius[0], y/radius[1], z/radius[2])).normalized()
                        lift = -.009 + .017*_smooth(.03, .44, u) + (.014+.006*sin(2*phase))*u*u
                        lift += .004*(1-q*q)*sin(pi*u)
                        p = Vector((radius[0]*x, radius[1]*y, radius[2]*z))
                        idx = len(vertices)
                        vertices.append(p + normal*lift)
                        flow.extend((width*q*6, u*12 - abs(q)*2.1, phase))
                        color = _SLATE.lerp(_ASH, .14+.38*u).lerp(_MOSS, mantle)
                        color = color.lerp(_SILVER, .16*u**3 + .075*abs(q))
                        gain = .79 + .12*sin(phase) + .18*u + .053*(1-abs(q))
                        tint.extend((*(color*gain), 1))
                        if row and col:
                            face = (idx-6, idx-1, idx, idx-5)
                            faces.append(face if side < 0 else face[::-1])
    cover = w.mesh("Shoulder coverts", vertices, faces, _WING, cushion)
    _attributes(cover.data, flow, tint)


def _wing(body, side):
    # Keep the handed frame, shoulder and carpal joint from film/shots.py.
    mirror = w.obj("Port" if side < 0 else "Starboard", parent=body,
                   pos=(.12, .22*side, .11))
    mirror.scale.y = side
    arm = w.obj("Shoulder", parent=mirror)
    wrist = w.obj("Wrist", parent=arm, pos=(.025, .61, 0))
    _shoulder(arm)
    w.oval("Carpal down", (-.027, .073, -.005), (.17, .18, .11),
           "Tit | scapulars", wrist, n=32)
    for i in range(9):
        _vane(arm, "Secondary", i, (-.02, i*.073, .012-i*.003),
              .742-.015*i, .126, 1.52-i*.088)
    fingers = []
    for i in range(10):
        length = (1.16-.0058*(i-3)**2)*(1-.082*max(0, 1-i/2)**2)
        fingers.append(_vane(wrist, "Primary", i, (.09-.028*i, .014*i, -i*.006),
                             length, .107, .013+i*.106))
    for pivot, count, length in ((wrist, 9, .544), (arm, 8, .46)):
        for i in range(count):
            if pivot == wrist:
                x, y, z, angle = .08-i*.024, i*.016, .075-i*.005, .06+i*.114
            else:
                x, y, z, angle = 0, i*.077, .078-.003*i, 1.45-i*.114
            _vane(pivot, "Greater covert", i, (x, y, z), length, .107, angle)
            _vane(pivot, "Lesser covert", i, (x+.023, y, z+.038),
                  length*.75, .098, angle)
    for i in range(10):
        x, y, z, angle = .08-i*.024, i*.016, -.048-.006*i, .045+i*.117
        _vane(wrist, "Underwing", i, (x, y, z), .456, .096, angle)
        _vane(wrist, "Underwing tip", i, (x, y, z-.036), .307, .088, angle)
    for i in range(7):
        _vane(arm, "Axillary", i, (.012, .082*i, -.056), .394, .106, 1.34-.094*i)
    return arm, wrist, fingers


def _eyes(head):
    """Seat the wet cornea in a dark rim. All optical detail blinks together."""
    w.paint("Tit | orbital velvet", "15181c", rough=.52)
    w.paint("Tit | lid", "8b8170", rough=.32)
    eye = w.paint("Tit | cornea", "06090b", rough=.20)
    tree = eye.node_tree
    shader = tree.nodes["Principled BSDF"]
    shader.inputs["Coat Weight"].default_value = .95
    shader.inputs["Coat Roughness"].default_value = .058
    shader.inputs["Coat IOR"].default_value = 1.376
    pigment = tree.nodes.new("ShaderNodeAttribute")
    pigment.attribute_name = "Iris"
    pigment.location = (-300, 240)
    tree.links.new(pigment.outputs["Color"], shader.inputs["Base Color"])
    pupil, umber = Vector(w.rgb("05080a")), Vector(w.rgb("593b24"))
    eyes = []
    for side in (-1, 1):
        blink = w.obj("Blink", parent=head, pos=(.224, side*.299, .059))
        eyes.append(blink)
        orbit = w.oval("Orbital ring", (0, 0, 0), (.058, .017, .056),
                       "Tit | orbital velvet", blink, n=48)
        optic = w.oval("Onyx", (.004, side*.008, .002), (.046, .031, .046),
                       "Tit | cornea", blink, n=80)
        for part in (orbit, optic):
            part.rotation_euler = (side*.20, 0, -side*.46)
        tint = []
        for vertex in optic.data.vertices:
            x, _, z = vertex.co
            r, a = hypot(x, z)/.046, atan2(z, x)
            iris = _smooth(.51, .62, r)*_smooth(.96, .83, r)
            iris *= .62 + .091*sin(32*a + 3*r) + .073*sin(47*a) - 3.8*z
            tint.extend((*pupil.lerp(umber, iris), 1))
        attr = optic.data.attributes.new(name="Iris", type='FLOAT_COLOR', domain='POINT')
        attr.data.foreach_set("color", tint)
        # Two broken, tapered arcs pick up the sky without outlining the
        # whole eye. The wet highlight itself comes from the garden lights.
        lids = (("Lower lid", -2.91, 2.49, .0026), ("Upper lid", .98, 1.65, .0019))
        for name, start, span, width in lids:
            arc = [start + span*i/24 for i in range(25)]
            w.strand(name, [(.045*cos(a), side*.0074, .045*sin(a)) for a in arc],
                     width, "Tit | lid", optic, [.07 + .93*sin(pi*i/24) for i in range(25)])
    return eyes


def _bill(head):
    """Two hinged cutting edges, paired recessed nares and a slim curved point."""
    material = "Tit | striated horn"
    _fibres(material, .34, .00086)
    rows, cols = 42, 33
    faces = _shell(rows, cols)
    pale, pit = Vector(w.rgb("9c907d")), Vector(w.rgb("121518"))
    bill = []
    for side in (1, -1):
        vertices, flow, tint = [], [], []
        base = Vector(w.rgb("333c43" if side > 0 else "474744"))
        for i in range(rows):
            u = i/(rows-1)
            taper = (1-u)**.82
            height = (.060 if side > 0 else .039)*taper + .0013
            for j in range(cols):
                a = pi*j/(cols-1)
                h = sin(a)
                color = base.lerp(pale, .55*_smooth(.24, 0, h)*(1-u))
                depth = 1
                if side > 0:
                    r = ((u-.34)/.084)**2 + ((h-.57+.43*(u-.34))/.171)**2
                    hollow = _smooth(1.09, .30, r)
                    rim = _smooth(.76, 0, abs(r-1.28))
                    depth += .038*rim - .18*hollow
                    color = color.lerp(pale, .20*rim).lerp(pit, hollow)
                y = side*(.069*taper + .0012)*cos(a)*depth
                z = side*(.00085 + height*h*depth) - .010*u*u
                vertices.append((.219*u, y, z))
                flow.extend((u*2.7, cos(a)*8, h*6))
                tint.extend((*color, 1))
        part = w.mesh("Upper bill" if side > 0 else "Lower bill", vertices, faces,
                      material, head, (.371, 0, 0))
        smooth = ([True]*(cols-1) + [False])*(rows-1) + [False, False]
        part.data.polygons.foreach_set('use_smooth', smooth)
        _attributes(part.data, flow, tint)
        bill.append(part)
    return bill


def make():
    """Return the film/bird.py controls in their bind spaces, ready for flight."""
    w.group("01 | Parus major")
    root = w.obj("Flight path")
    root["Species"] = "Parus major"
    body = w.obj("Breast", parent=root, pos=(0, 0, .64))
    head = w.obj("Neck", parent=body, pos=NECK)
    plumage = coat(body, head)
    eyes, bill = _eyes(head), _bill(head)

    w.paint(_QUILL, "626969", rough=.45)
    w.paint("Tit | scapulars", "4f636d", rough=.59, texture=54)
    wing = _fibres(_WING, .50, .0041)
    grain = next(n for n in wing.node_tree.nodes if n.bl_idname == "ShaderNodeValToRGB")
    for stop, position, gain in zip(grain.color_ramp.elements, (.34, .66), (.61, 1.29)):
        stop.position = position
        stop.color = (gain, gain, gain, 1)
    tail_finish = _fibres(_TAIL, .65, .0028)
    finish = tail_finish.node_tree.nodes["Principled BSDF"]
    finish.inputs["Specular IOR Level"].default_value = .18
    wings = [_wing(body, side) for side in (-1, 1)]
    tail = w.obj("Tail pitch", parent=body, pos=(-.565, 0, -.015))
    fan = [_vane(tail, "Rectrix", i+4, (0, .022*i, .004*i),
                 1.076-.014*abs(i), .085, pi/2-.031*i) for i in range(-4, 5)]
    ankles, digits, shins = feet(root)
    return SimpleNamespace(root=root, body=body, head=head, coat=plumage,
                           eyes=eyes, bill=bill, wings=wings, tail=tail,
                           fan=fan, feet=ankles, digits=digits, shins=shins)
