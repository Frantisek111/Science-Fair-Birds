"""Rebuild the supplied robin's two UV sets in Cycles. No remote assets."""
from pathlib import Path

import bpy


_MAPS = {
    "colour": "UV1_eurasianrobin_color.png",
    "normal": "UV1_eurasianrobin_normal.png",
    "roughness": "UV1_eurasianrobin_rough.png",
    "specular": "UV1_eurasianrobin_spec.png",
    "barbs": "UV2_eurasianrobin_normal.png",
}


def _maps(folder):
    files = {path.name.casefold(): path for path in folder.iterdir() if path.is_file()}
    images = {}
    for role, name in _MAPS.items():
        path = files.get(name.casefold())
        if not path:
            raise FileNotFoundError(f"Keep {name} beside the supplied FBX")
        # The FBX importer can leave a placeholder with an absolute path
        # from the artist's computer. Read only the chosen local copies.
        image = bpy.data.images.load(str(path), check_existing=False)
        image.colorspace_settings.name = "sRGB" if role == "colour" else "Non-Color"
        if role == "barbs":
            # RGB stores a tangent normal. The independent alpha stores
            # the silhouette of each wisp and must not change its normal.
            image.alpha_mode = 'CHANNEL_PACKED'
        if min(image.size) <= 0:
            raise ValueError(f"Blender could not read {name}")
        image.pack()
        if not image.packed_file:
            raise ValueError(f"Blender could not pack {name}")
        images[role] = image
    return images


def _surface(name, images):
    feather = name == "feather"
    eye = name == "eyes"
    material = bpy.data.materials.new("Robin • " + name)
    material.use_nodes = True
    tree = material.node_tree
    nodes, link = tree.nodes, tree.links.new
    shader = nodes.get("Principled BSDF")
    shader.location = (140, 180)
    nodes.get("Material Output").location = (500, 180)
    coords = {}
    for i, uv in enumerate(("UVMap", "UVMap.001") if feather else ("UVMap",)):
        mapping = nodes.new("ShaderNodeUVMap")
        mapping.uv_map = uv
        mapping.location = (-1120, 330-700*i)
        coords[uv] = mapping.outputs["UV"]

    def texture(role, y, uv="UVMap"):
        sample = nodes.new("ShaderNodeTexImage")
        sample.image = images[role]
        sample.label = role
        sample.location = (-850, y)
        sample.interpolation = 'Linear'
        link(coords[uv], sample.inputs["Vector"])
        return sample.outputs

    colour = texture("colour", 650)
    link(colour["Color"], shader.inputs["Base Color"])
    if eye:
        # Keep the original painted iris and a clean reflection in the cornea.
        shader.inputs["Roughness"].default_value = .10
        shader.inputs["Coat Weight"].default_value = .35
        shader.inputs["Coat Roughness"].default_value = .075
        return material

    for role, y, target, lo, hi in (("roughness", 330, "Roughness", .28, .84),
                                   ("specular", 5, "Specular IOR Level", .12, .58)):
        sample = texture(role, y)
        adjust = nodes.new("ShaderNodeMapRange")
        adjust.location = (-390, y)
        adjust.inputs["To Min"].default_value = lo
        adjust.inputs["To Max"].default_value = hi
        link(sample["Color"], adjust.inputs["Value"])
        link(adjust.outputs["Result"], shader.inputs[target])

    uv = "UVMap.001" if feather else "UVMap"
    sample = texture("barbs" if feather else "normal", -325, uv)
    normal = nodes.new("ShaderNodeNormalMap")
    normal.location = (-375, -330)
    normal.uv_map = uv
    normal.inputs["Strength"].default_value = .28 if feather else .46
    link(sample["Color"], normal.inputs["Color"])
    link(normal.outputs["Normal"], shader.inputs["Normal"])
    if feather:
        link(sample["Alpha"], shader.inputs["Alpha"])
    return material


def dress(source, meshes):
    """Keep the original slot indices, authored colours and alpha feather edges."""
    images = _maps(Path(source).parent)
    materials = {name: _surface(name, images) for name in ("body", "eyes", "feather")}
    used = set()
    for obj in meshes:
        for slot in obj.material_slots:
            role = slot.material.name.partition(".")[0].casefold()
            if role not in materials:
                raise ValueError(f"Unexpected material on {obj.name}: {role}")
            uv = obj.data.uv_layers
            if "UVMap" not in uv or (role == "feather" and "UVMap.001" not in uv):
                raise ValueError(f"Missing original UV coordinates on {obj.name}")
            slot.material = materials[role]
            used.add(role)
    if used != set(materials):
        raise ValueError("Check the robin body, eyes and feather slots")
    # Many transparent vanes overlap at a grazing angle across the chest.
    # An early path cutoff renders them as black streaks in Cycles.
    bpy.context.scene.cycles.transparent_max_bounces = 64
