"""Comb the blue tit's down once, immediately after bird.make()."""

_FLOW = "Feather coordinates"


def _grain(point, head):
    # Stretch the noise along X and bend it around the tapered oval. Short
    # strokes at the bill open into longer ones at the slope of the breast.
    x, y, z = point
    if head:
        wrap = 1 + 2.2*x*x
        return (x*(12 + 5*x), 48*y*wrap, 56*((z + .08)*wrap - .22*x))
    wrap = 1 + x*(.70*x - .25)
    return (x*(8 + 1.5*x), 44*y*wrap, 50*(z - .20*x)*wrap)


def _down(source):
    # Keep world.paint's shared palette, wing bars, eye rings and bill intact.
    mat = source.copy()
    mat.name = source.name + " down"
    tree = mat.node_tree
    nodes = {node.bl_idname: node for node in tree.nodes}
    noise = nodes["ShaderNodeTexNoise"]
    coords = tree.nodes.new("ShaderNodeAttribute")
    coords.attribute_name = _FLOW
    coords.location = (-880, 0)
    tree.links.new(coords.outputs["Vector"], noise.inputs["Vector"])
    noise.inputs["Scale"].default_value = 1
    noise.inputs["Detail"].default_value = 1.5
    noise.inputs["Roughness"].default_value = .4

    # Narrow the light/dark range about the original midpoint. The same
    # grain drives relief so the highlights follow the vanes in motion.
    ramp = nodes["ShaderNodeValToRGB"].color_ramp
    for stop, gain in zip(ramp.elements, (.78, 1.07)):
        stop.color = (*[v*gain for v in mat.diffuse_color[:3]], 1)
    nodes["ShaderNodeBump"].inputs["Distance"].default_value = .006
    return mat


def detail(b):
    """Apply parent-local feather grain without adding geometry or rig controls."""
    materials = {}
    for parent, patches in ((b.body, {"Lemon down", "Mantle", "Breast plumage"}),
                            (b.head, {"Cheek and crown"})):
        head = parent == b.head
        for obj in parent.children:
            if obj.type != "MESH" or obj.name.partition(".")[0] not in patches:
                continue
            mesh = obj.data
            if _FLOW in mesh.attributes:
                continue
            # Use a common space across all overlapping tufts. The coordinates
            # ride on the vertices, independent of later head and body poses.
            basis = obj.matrix_basis
            flow = mesh.attributes.new(name=_FLOW, type='FLOAT_VECTOR', domain='POINT')
            values = [c for v in mesh.vertices for c in _grain(basis @ v.co, head)]
            flow.data.foreach_set("vector", values)
            for slot in obj.material_slots:
                source = slot.material
                if source not in materials:
                    materials[source] = _down(source)
                slot.material = materials[source]
