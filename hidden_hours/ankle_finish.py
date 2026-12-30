"""Local skin transitions for an isolated copy of the V8 landing shot."""
import json
from math import cos, exp, sin, tau

from mathutils import Vector
from mathutils.bvhtree import BVHTree


_RING = 24
_TINT = "Plumage markings"
_HEEL = "HH | Ankle fold"


def _ease(a, b, x):
    t = min(1., max(0., (x-a)/(b-a)))
    return t*t*(3.-2.*t)


def _parts(foot):
    """Check both original ring charts before changing either ankle."""
    pad, = [o for o in foot.children if o.name.partition(".")[0] == "Plantar cushion"]
    shin, = [o for o in foot.children if "socket_z" in o]
    toe, = [o for o in foot.children if o.get("digit") == 2 and
            o.name.partition(".")[0] == "Toe"]
    if len(pad.data.vertices) != 17*32 or _HEEL in shin.vertex_groups:
        raise ValueError(f"Expected an unfinished V8 ankle on {foot.name}")
    for obj, rows, names in ((shin, 85, ["Basis", "Flex", "Cuff depth"]),
                             (toe, 49, ["Basis", "Reach"])):
        mesh = obj.data
        tint = mesh.attributes[_TINT]
        if (len(mesh.vertices) != rows*_RING
                or [key.name for key in mesh.shape_keys.key_blocks] != names
                or tint.domain != 'POINT' or tint.data_type != 'FLOAT_COLOR'):
            raise ValueError(f"Unexpected V8 skin on {obj.name}")
    return pad, shin, toe


def _skin(tint, base, t, fold, amount=1.):
    """Let the original scale colour return beyond a fine, curved crease."""
    old = Vector(tint.color[:3])
    pigment = base.lerp(old, _ease(.12, .94, t))
    pigment *= 1. - .12*exp(-((t-fold)/.105)**2)
    tint.color = (*old.lerp(pigment, amount), 1.)


def _hallux(pad, toe, side, base):
    # Pad and digit are static in ankle space. Sample the actual faceted
    # cushion once and use its smooth ellipsoid tangent for both Reach poses.
    surface = BVHTree.FromPolygons([pad.location+v.co for v in pad.data.vertices],
                                   [tuple(p.vertices) for p in pad.data.polygons])
    mesh = toe.data
    keys = mesh.shape_keys.key_blocks
    tint = mesh.attributes[_TINT].data
    for k in range(_RING):
        a = tau*k/_RING
        c, up = cos(a), sin(a)
        amount = _ease(-.45, 0., up)
        if not amount:  # Keep the whole rail-facing arc on its original wrap.
            continue
        y, z = -.0045*side - .0217*c, .015 + .0172*up
        hit = surface.ray_cast(Vector((-.06, y, z)), Vector((1, 0, 0)))[0]
        if hit is None:
            raise ValueError(f"{toe.name} missed {pad.name} at ring sample {k}")
        d = hit-pad.location
        normal = Vector((d.x/.029**2, d.y/.035**2, d.z/.018**2))
        dy, dz = .0037*c, .00025 - .00285*up
        dx = -(normal.y*dy + normal.z*dz)/normal.x
        start = hit + Vector((.0003, 0, 0))  # Bury the first ring just inside.
        tangent = hit + Vector((dx, dy, dz))
        for index, key in enumerate(keys):
            data = key.data
            handle = data[11*_RING+k].co.copy()
            end = data[14*_RING+k].co.copy()
            for row in range(4, 14):
                i = row*_RING+k
                t = (row-4)/10
                u = 1.-t
                arc = (u**3*start + 3*u*u*t*tangent + 3*u*t*t*handle + t**3*end)
                data[i].co = data[i].co.lerp(arc, amount*(1.-_ease(.5, 1., t)))
                if index == 0:
                    mesh.vertices[i].co = data[i].co
                    _skin(tint[i], base, t, .31+.055*c, amount)
    mesh.update()


def _tarsus(pad, shin, base):
    # The shin pitches independently of the pad. Start the projection above
    # the cushion, then peel off along the moving shaft towards original row 7.
    mesh = shin.data
    weights = shin.vertex_groups.new(name=_HEEL)
    for row in range(1, 7):
        t = (row-1)/6
        weights.add(list(range(row*_RING, (row+1)*_RING)), 1.-t*t*(1.55-.55*t), 'REPLACE')

    keys = mesh.shape_keys.key_blocks
    tint = mesh.attributes[_TINT].data
    for row in range(1, 7):
        t = (row-1)/6
        for k in range(_RING):
            i = row*_RING+k
            a = tau*k/_RING
            front, c = sin(a), cos(a)
            fold = .34 + .07*sin(2*a+.5)
            flare = (1.-t)**2
            r = .0166 - .00032*exp(-((t-fold)/.12)**2)
            old = keys[0].data[i].co.copy()
            p = Vector((front*(r+.0055*flare), -c*(r+.0074*flare), 0.))
            p = p.lerp(old, _ease(.15, 1., t))
            p.z = shin["socket_z"]*7/78 - .0018*(1.-t)
            # Move all three rest coordinates together. The original Flex
            # and Cuff depth offsets and their animated values stay intact.
            delta = p-old
            for key in keys:
                key.data[i].co += delta
            mesh.vertices[i].co = keys[0].data[i].co
            _skin(tint[i], base, t, fold)
    mesh.update()
    wrap = shin.modifiers.new(_HEEL, 'SHRINKWRAP')
    wrap.target = pad
    wrap.vertex_group = weights.name
    wrap.wrap_method = 'PROJECT'
    wrap.wrap_mode = 'ABOVE_SURFACE'
    wrap.use_project_x = wrap.use_project_y = False
    wrap.use_project_z = True
    wrap.use_positive_direction = False
    wrap.use_negative_direction = True
    wrap.offset = -.00062


def apply(scene):
    """Finish the two existing animated ankles without retiming the scene."""
    if (scene.get("HH shot") != "05" or scene.get("HH global first") != 609
            or (scene.frame_start, scene.frame_end, scene.frame_current) != (1, 146, 1)):
        raise ValueError("Expected the V8 landing shot at Blender frame 1")
    near, far = json.loads(scene["HH bird"])["feet"]
    pair = [_parts(scene.objects[name]) for name in (near, far)]
    changed = []
    for side, (pad, shin, toe) in zip((-1, 1), pair):
        base = Vector(pad.active_material.diffuse_color[:3])
        _hallux(pad, toe, side, base)
        _tarsus(pad, shin, base)
        changed.extend((toe.name, shin.name))
    return {"objects": changed, "ankles": len(pair)}
