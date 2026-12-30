"""An editable, instanced spray at every woody terminal of the bank conifers."""
from array import array
from collections import Counter
from hashlib import sha256
from math import sin, pi
from random import Random

import bpy
from mathutils import Matrix, Vector as V

from .branch import Batch, UP

WOOD = "05b  •  Wooded banks"
LIBRARY = "Silver fir | Terminal shoots"
NODE = "Silver fir | Opposing ranks"
FORM, RAKE, SIZE = "Needle form", "Needle rotation", "Needle scale"
# Shoot length, half-width of the supporting fan, both in metres.
SIZES = ((.058, .016), (.092, .026), (.138, .039), (.194, .049),
         (.268, .055), (.366, .06))
VARIANTS = 3


def _blade(mesh, root, direction, length, rng):
    """Flat lamina with a short petiole, two shoulders and a shallow apical notch."""
    rim = UP.cross(direction).normalized()*rng.uniform(.00077, .00098)
    bend = rng.uniform(.0028, .0056)
    for t, w in ((0., .23), (.16, .91), (.64, 1.), (.949, .88), (1., .49)):
        p = root+direction*(t*length)+UP*(bend*t*t)
        keel = UP*(w*.00017)
        if t == 1.:
            keel -= direction*.00028
        k = len(mesh.verts)
        mesh.verts.extend((p-w*rim, p+keel, p+w*rim))
        if t:
            mesh.faces.extend(((k-3, k, k+1, k-2), (k-2, k+1, k+2, k-1)))


def _branch(mesh, path, radius, rng, smaller=False):
    """Stagger two ranks, shorter on the sun side. A small winter bud closes the tip."""
    span = rng.uniform(.0215, .0285)*(.87 if smaller else 1.)
    short = rng.choice((-1, 1))
    count = 0
    for a, b in zip(path, path[1:]):
        axis = (b-a).normalized()
        lateral = UP.cross(axis).normalized()
        n = max(1, round((b-a).length/rng.uniform(.0020, .0028)))
        for j in range(n):
            for side in (-1, 1):
                high = side == short
                root = a.lerp(b, (j+rng.uniform(.09, .91))/n)
                size = span*rng.uniform(.88, 1.09)*(.723 if high else 1.)
                pitch = rng.uniform(.20, .58) if high else rng.uniform(-.27, .18)
                unit = (side*lateral+axis*rng.uniform(.20, .72)+UP*pitch).normalized()
                _blade(mesh, root, unit, size, rng)
                count += 1
    end = len(mesh.faces)
    mesh.tube(path, [radius*(1.-.49*i/(len(path)-1)) for i in range(len(path))], 8)
    bud = len(mesh.faces)
    tip = (path[-1]-path[-2]).normalized()
    mesh.oval(path[-1]+tip*.0017, (.0017, .00157, .0031), tip, 8, 4, .18, .07)
    return count, end, bud


def _model(g, collection, slot):
    rng = Random(292285+slot)
    length, width = SIZES[slot//VARIANTS]
    swing = rng.uniform(-.12, .12)
    path = [V((length*t, width*swing*sin(2*pi*t),
               width*(.395*sin(pi*t)+.087*t*t))) for t in (i/10 for i in range(11))]
    mesh = Batch()
    tips = 0
    materials = array('i')

    def dress(points, radius, smaller=False):
        nonlocal tips
        first = len(mesh.faces)
        n, end, bud = _branch(mesh, points, radius, rng, smaller)
        materials.extend([0]*(end-first)+[1]*(bud-end)+[2]*(len(mesh.faces)-bud))
        tips += n

    dress(path, .0017+.0037*length)
    sides = rng.choice((-1, 1))
    for j in range(min(slot//VARIANTS, 4)):
        start = path[2+j*2]
        tip = start+V((length*rng.uniform(.092, .21), sides*width*rng.uniform(.54, .89),
                       width*rng.uniform(-.18, .26)))
        mid = start.lerp(tip, .54)+UP*width*.074
        dress((start, mid, tip), .00146, True)
        sides *= -1
    shoot = mesh.emit(collection, f"Alternating fir | {slot:02d}", g.needles)
    shoot.data.materials.append(g.shoot)
    shoot.data.materials.append(g.bud)
    shoot.data.polygons.foreach_set("material_index", materials)
    shoot.data.update()
    shoot["Needles"] = tips
    shoot["Length mm"] = 1000.*length


def _nodes(g):
    # This collection is referenced only through the group. The original
    # shoots must never appear at the world origin over the landing perch.
    collection = bpy.data.collections.new(LIBRARY)
    for slot in range(len(SIZES)*VARIANTS):
        _model(g, collection, slot)
    group = bpy.data.node_groups.new(NODE, 'GeometryNodeTree')
    for role in ("INPUT", "OUTPUT"):
        group.interface.new_socket(name="Geometry", in_out=role, socket_type='NodeSocketGeometry')
    link = group.links.new

    def node(kind, x, y):
        obj = group.nodes.new(kind)
        obj.location = x, y
        return obj

    source = node("NodeGroupInput", -740, 330)
    shoots = node("GeometryNodeCollectionInfo", -740, 145)
    shoots.inputs["Collection"].default_value = collection
    shoots.inputs["Separate Children"].default_value = True
    shoots.inputs["Reset Children"].default_value = True
    orient = node("FunctionNodeEulerToRotation", -407, -242)
    place = node("GeometryNodeInstanceOnPoints", -134, 330)
    place.inputs["Pick Instance"].default_value = True
    link(source.outputs["Geometry"], place.inputs["Points"])
    link(shoots.outputs["Instances"], place.inputs["Instance"])
    for i, (name, sink) in enumerate(((FORM, place.inputs["Instance Index"]),
                                      (RAKE, orient.inputs["Euler"]), (SIZE, place.inputs["Scale"]))):
        attr = node("GeometryNodeInputNamedAttribute", -740, -107-172*i)
        attr.data_type = 'INT' if name == FORM else 'FLOAT_VECTOR'
        attr.inputs["Name"].default_value = name
        link(attr.outputs["Attribute"], sink)
    link(orient.outputs["Rotation"], place.inputs["Rotation"])
    link(place.outputs["Instances"], node("NodeGroupOutput", 167, 330).inputs["Geometry"])
    return group


def _origins(old):
    """Recover the planting frames from the seven coordinates in forest._spray."""
    if len(old.vertices) % 7 or len(old.polygons)*7 != len(old.vertices)*6:
        raise ValueError(f"Unfamiliar terminal layout in {old.name}")
    origins, slots, angles, scales = [], array("i"), array("f"), array("f")
    rng = Random("Fir bank "+old.name)
    for k in range(0, len(old.vertices), 7):
        joint, low, crest, high, apex = (old.vertices[k+i].co.copy() for i in range(5))
        edge = (high-low)*.5
        axis = apex-joint+.33*edge
        forward = axis.normalized()
        up = forward.cross(edge)
        if (min(axis.length, up.length) < .001
                or (joint+.51*axis+.43*up-crest).length > .00001):
            raise ValueError(f"Check woody terminal {k//7} in {old.name}")
        z = up.normalized()
        orient = Matrix((forward, z.cross(forward), z)).transposed()
        family = min(range(len(SIZES)), key=lambda i: abs(SIZES[i][0]-axis.length))
        length, width = SIZES[family]
        origins.append(joint)
        slots.append(family*VARIANTS+rng.randrange(VARIANTS))
        angles.extend(orient.to_euler("XYZ"))
        # Match the centre and the supporting arch of the retained snow.
        # Avoid stretching the needle ranks to the full former fan width.
        scales.extend((axis.length/length, min(1.19, max(.84, edge.length/width)), up.length/width))
    data = bpy.data.meshes.new(old.name+" | Nodes")
    data.from_pydata(origins, [], [])
    data.attributes.new(FORM, 'INT', 'POINT').data.foreach_set("value", slots)
    for field, values in ((RAKE, angles), (SIZE, scales)):
        data.attributes.new(field, 'FLOAT_VECTOR', 'POINT').data.foreach_set("vector", values)
    data.update()
    return data


def _crowns():
    return [obj for obj in bpy.data.collections[WOOD].objects
            if obj.name.startswith("Bank  •  Fir ") and " crown" in obj.name]


def build(g):
    """Replace the crown meshes, retaining the tree placements, bark and snow."""
    if LIBRARY in bpy.data.collections or NODE in bpy.data.node_groups:
        raise ValueError("The bank already has a fir library")
    group = _nodes(g)
    forms = {}
    for obj in _crowns():
        old = obj.data
        if old not in forms:
            forms[old] = _origins(old)
        obj.data = forms[old]
        obj.modifiers.new(NODE, 'NODES').node_group = group
    if not forms:
        raise ValueError("No bank crowns were replaced")
    g.ctx.scene["Fir bank"] = NODE


def _positions(mesh, *, slots=None):
    """Hash a local mesh once, independently of how often the scene instances it."""
    digest = sha256()
    values = array("f", [0.])*(3*len(mesh.vertices))
    mesh.vertices.foreach_get("co", values)
    digest.update(values)
    if slots is not None:
        digest.update(slots)
        for field in (RAKE, SIZE):
            mesh.attributes[field].data.foreach_get("vector", values)
            digest.update(values)
    return digest.digest()


def inspect(scene):
    """Check the actual occurrence count of every shoot after reopening, without realizing."""
    if scene.get("Fir bank") != NODE or scene != bpy.context.scene:
        raise ValueError("Expected the instanced bank of firs")
    sources = sorted(bpy.data.collections[LIBRARY].objects, key=lambda x: x.name)
    if (len(sources) != len(SIZES)*VARIANTS or any(o.name in scene.objects for o in sources)
            or any(o.hide_render or not o.visible_camera or o["Needles"] <= 0 for o in sources)):
        raise ValueError("Check the collection of editable shoot originals")
    graph = bpy.context.evaluated_depsgraph_get()
    layout = sha256()
    for source in sources:
        layout.update(source.name.encode("utf-8"))
        layout.update(_positions(source.data))
    expected, actual, counts, forms = Counter(), Counter(), {}, {}
    crowns = sorted(_crowns(), key=lambda o: o.name)
    for obj in crowns:
        modifier = obj.modifiers.get(NODE)
        if (not modifier or not modifier.show_render or not modifier.show_viewport
                or modifier.node_group != bpy.data.node_groups[NODE] or obj.hide_render
                or not obj.visible_camera or len(obj.data.polygons) or not len(obj.data.vertices)):
            raise ValueError(f"Check the new crown on {obj.name}")
        if obj.data not in counts:
            slots = array("i", [0])*len(obj.data.vertices)
            obj.data.attributes[FORM].data.foreach_get("value", slots)
            if min(slots) < 0 or max(slots) >= len(sources):
                raise ValueError("Check the selected shoot variants")
            counts[obj.data] = Counter(sources[i].name for i in slots)
            forms[obj.data] = _positions(obj.data, slots=slots)
        expected.update(counts[obj.data])
        matrix = obj.evaluated_get(graph).matrix_world
        layout.update(obj.name.encode("utf-8"))
        layout.update(forms[obj.data])
        layout.update(array("f", (v for row in matrix for v in row)))
    for item in graph.object_instances:
        if item.is_instance and item.instance_object:
            name = item.instance_object.name
            if name.startswith("Alternating fir | "):
                actual[name] += 1
    if not expected or actual != expected:
        raise ValueError(f"Check bank instances, expected {dict(expected)}, got {dict(actual)}")
    return dict(layout_sha256=layout.hexdigest(),
                crowns=len(crowns), forms=len(counts), shoots=sum(actual.values()),
                variants=dict(actual), unique_triangles=sum(len(obj.data.loops)-2*len(obj.data.polygons)
                                                           for obj in sources),
                needles=sum(obj["Needles"]*actual[obj.name] for obj in sources))
