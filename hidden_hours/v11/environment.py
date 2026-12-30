"""V11 exterior assembly. The driver owns cameras, lights and file I/O."""
import re
from functools import partial
from types import SimpleNamespace

import bpy


def _key(name):
    return re.sub("[^a-z0-9]", "", name.casefold())


class Library:
    """Resolve publisher spellings only inside the approved asset directory."""

    def __init__(self, ctx):
        self.ctx = ctx
        self._files = {}

    def find(self, slug, suffixes, *roles):
        if slug not in self._files:
            root = self.ctx.library.resolve()
            folders = [p for p in root.iterdir() if p.is_dir() and _key(p.name) == _key(slug)]
            if len(folders) != 1 or not folders[0].resolve().is_relative_to(root):
                raise FileNotFoundError(f"Expected one Library/{slug} folder")
            self._files[slug] = [p.relative_to(root) for p in folders[0].rglob("*")
                                 if p.is_file() and "__MACOSX" not in p.parts
                                 and not p.name.startswith(".")]
        candidates = []
        for path in self._files[slug]:
            stem = _key(path.stem)
            if path.suffix.casefold() not in suffixes:
                continue
            if any(word in stem for word in ("preview", "thumb", "render", "contactsheet")):
                continue
            if roles and not any(_key(r) in stem for r in roles):
                continue
            candidates.append(path)
        if len(candidates) != 1:
            raise FileNotFoundError(f"Need one {slug} {roles or suffixes} in Library, got {candidates}")
        return self.ctx.asset(candidates[0])

    def image(self, slug, roles, size, *, colour=False, extensions=(".png",)):
        path = self.find(slug, extensions, *roles)
        image = bpy.data.images.load(str(path), check_existing=True)
        image.colorspace_settings.name = "sRGB" if colour else "Non-Color"
        if tuple(image.size) != (size, size):
            raise ValueError(f"Expected a {size}² map at {path.name}, got {tuple(image.size)}")
        return image

    def plants(self, slug, letters):
        """Append only inspected mesh IDs. Exclude preview worlds and scatter demos."""
        path = self.find(slug, (".blend",))
        existing = {im.as_pointer() for im in bpy.data.images}
        with bpy.data.libraries.load(str(path), link=False) as (source, dest):
            names = []
            for suffix in letters:
                preferred = f"{slug}_{suffix}"
                hits = [n for n in source.objects if _key(n) == _key(preferred)]
                if len(hits) != 1:
                    raise ValueError(f"{path.name} requires one {preferred}, got {hits}")
                names.append(hits[0])
            dest.objects = names
        for image in bpy.data.images:
            if image.as_pointer() in existing or image.source != 'FILE' or image.packed_file:
                continue
            # An appended material may retain //textures relative to its source.
            # Rebase by exact publisher basename within this asset only.
            filename = image.filepath.replace("\\", "/").rsplit("/", 1)[-1]
            hits = [p for p in self._files[slug] if _key(p.name) == _key(filename)]
            if len(hits) != 1:
                raise FileNotFoundError(f"{slug} needs exactly one dependency {filename}")
            image.filepath = str(self.ctx.asset(hits[0]))
        for obj in dest.objects:
            if obj is None or obj.type != 'MESH' or not obj.data.polygons or not obj.data.materials:
                raise ValueError(f"{slug} expected populated, shaded meshes")
        print("V11 library", slug, [(obj.name, len(obj.data.polygons)) for obj in dest.objects])
        return dest.objects


class Surface:
    """A small editable Principled graph. Colour constants are linear RGB."""

    def __init__(self, name, rgb, roughness):
        self.mat = bpy.data.materials.new("Garden  •  " + name)
        self.mat.use_nodes = True
        self.mat.diffuse_color = (*rgb, 1)
        self.tree = self.mat.node_tree
        self.tree.nodes.clear()
        self.bsdf = self.node("BsdfPrincipled", 540, 300)
        self.inputs = self.bsdf.inputs
        self.inputs["Base Color"].default_value = (*rgb, 1)
        self.inputs["Roughness"].default_value = roughness
        self.output = self.node("OutputMaterial", 870, 300)
        self.put(self.output.inputs["Surface"], self.bsdf.outputs[0])

    def node(self, kind, x, y, label=""):
        n = self.tree.nodes.new("ShaderNode"+kind)
        n.location, n.label = (x, y), label
        return n

    def put(self, socket, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, socket)
        else:
            socket.default_value = value

    def mix(self, factor, a, b, x, y, mode='MIX'):
        n = self.node("MixRGB", x, y)
        n.blend_type = mode
        for i, val in enumerate((factor, a, b)):
            self.put(n.inputs[i], val)
        return n.outputs[0]

    def noise(self, coord, scale, detail, x, y):
        n = self.node("TexNoise", x, y)
        self.put(n.inputs["Vector"], coord)
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        return n.outputs["Fac"]

    def texture(self, image, uv, x, y):
        n = self.node("TexImage", x, y, image.name)
        n.image = image
        self.put(n.inputs["Vector"], uv)
        return n.outputs["Color"]

    def normal(self, colour, power, x, y):
        n = self.node("NormalMap", x, y)
        self.put(n.inputs["Color"], colour)
        n.inputs["Strength"].default_value = power
        return n.outputs[0]

    def bump(self, height, distance, weight, x, y, normal=None):
        n = self.node("Bump", x, y)
        self.put(n.inputs["Height"], height)
        if normal is not None:
            self.put(n.inputs["Normal"], normal)
        n.inputs["Distance"].default_value = distance
        n.inputs["Strength"].default_value = weight
        return n.outputs[0]


def mottled(name, dark, light, scale, roughness=.73, relief=.00024):
    s = Surface(name, dark, roughness)
    xyz = s.node("TexCoord", -960, 100).outputs["Object"]
    stain = s.noise(xyz, scale, 4, -690, 250)
    grain = s.noise(xyz, scale*11, 2, -690, -120)
    s.put(s.inputs["Base Color"], s.mix(stain, (*dark, 1), (*light, 1), -230, 250))
    s.put(s.inputs["Normal"], s.bump(grain, relief, .38, -230, -120))
    return s.mat


def _willow(lib, *, woodland=False):
    name = "Grove  •  Willow and pale lichens" if woodland else "Willow  •  Mature bark, one metre"
    s = Surface(name, (.11, .073, .045), .72)
    coord = s.node("TexCoord", -1370, 280)
    uv = coord.outputs["UV"]
    diffuse = lib.image("bark_willow", ("diff", "albedo"), 4096,
                        colour=True, extensions=(".jpg", ".jpeg", ".png"))
    rough = lib.image("bark_willow", ("rough",), 4096)
    normal = lib.image("bark_willow", ("nor_gl", "normalgl"), 4096)
    height = lib.image("bark_willow", ("disp", "height"), 4096, extensions=(".exr", ".png"))
    colour = s.texture(diffuse, uv, -700, 600)
    finish = s.texture(rough, uv, -700, 270)
    pores = s.normal(s.texture(normal, uv, -700, -60), .68, -350, -60)
    fissures = s.texture(height, uv, -700, -390)
    relief = s.bump(fissures, .005, .42, 0, -160, pores)
    if woodland:
        # The metre UV unwrap follows each branch. Damp streaks run along
        # it, while patches of lichen continue around the cylindrical seam.
        along = s.node("VectorMath", -1110, 1180)
        along.operation = 'MULTIPLY'
        s.put(along.inputs[0], uv)
        along.inputs[1].default_value = (1., .18, 1.)
        ridges = s.noise(along.outputs[0], 17., 3., -890, 1350)
        plate = s.node("MapRange", -596, 1350, "Dry ridges above damp grooves")
        plate.interpolation_type = 'SMOOTHSTEP'
        s.put(plate.inputs["Value"], ridges)
        plate.inputs["From Min"].default_value = .428
        plate.inputs["From Max"].default_value = .549
        exposed = plate.outputs["Result"]
        dark = s.mix(exposed, (.29, .22, .18, 1.), (1.21, 1.16, 1.09, 1.), -351, 1370)
        colour = s.mix(.83, colour, dark, -227, 602, 'MULTIPLY')
        # The same centimetre-scale plates vary colour, moisture and shadow
        # at a distance where the fine pores on the scan are barely resolved.
        relief = s.bump(exposed, .0043, .46, 237, -151, relief)
        dryness = s.mix(exposed, (.48, .48, .48, 1.), (.89, .89, .89, 1.), -401, 243)
        finish = s.mix(.43, finish, dryness, 4, 272)
        xyz = coord.outputs["Object"]
        bloom = s.noise(xyz, 5.2, 5., -1080, 875)
        patch = s.node("MapRange", -566, 942, "Lichens on older wood")
        patch.interpolation_type = 'SMOOTHSTEP'
        s.put(patch.inputs["Value"], bloom)
        for label, value in (("From Min", .488), ("From Max", .607),
                             ("To Min", .012), ("To Max", .82)):
            patch.inputs[label].default_value = value
        age = s.node("ObjectInfo", -565, 1650).outputs["Random"]
        ash = s.mix(age, (.183, .175, .136, 1.), (.343, .361, .32, 1.), -351, 1660)
        scurf = s.mix(exposed, (.017, .014, .012, 1.), ash, -47, 1054)
        colour = s.mix(patch.outputs["Result"], colour, scurf, 232, 751, 'SCREEN')
    s.put(s.inputs["Base Color"], colour)
    s.put(s.inputs["Roughness"], finish)
    s.put(s.inputs["Normal"], relief)
    return s.mat


def _inventory(root):
    """Report source mesh counts without triangulating or realizing instances."""
    for group in root.children:
        meshes = [obj.data for obj in group.objects if obj.type == 'MESH']
        unique = set(meshes)
        count = {m: len(m.loops)-2*len(m.polygons) for m in unique}
        group["Unique triangles"] = sum(count.values())
        group["Placed triangles"] = sum(count[m] for m in meshes)
        print("V11 garden", group.name, len(unique), "meshes,", len(meshes), "objects,",
              group["Unique triangles"], "unique triangles,", group["Placed triangles"], "placed")


def build(ctx, *, ridge=False):
    """Assemble a complete garden or report a missing input before rendering."""
    from . import branch, forest, terrain, weather
    from .motion import seconds

    root = bpy.data.collections.new("Garden  •  Willow clearing")
    ctx.scene.collection.children.link(root)

    def group(name):
        collection = bpy.data.collections.new(name)
        root.children.link(collection)
        return collection

    clock = partial(seconds, depart=ctx.event("12", "depart"))
    g = SimpleNamespace(ctx=ctx, root=root, group=group, lib=Library(ctx), seconds=clock)
    g.sun = weather.world(g, ridge=ridge)
    g.bark = _willow(g.lib)
    g.shoot = mottled("Cinnamon shoots", (.054, .020, .014), (.19, .092, .035), 86)
    g.bud = mottled("Closed buds", (.042, .012, .008), (.27, .066, .029), 185, .48, .00007)
    g.scar = mottled("Leaf scars", (.10, .067, .036), (.32, .238, .134), 224)
    terrain.build(g)
    g.shed = branch.build(g)
    g.tree_bark = _willow(g.lib, woodland=True)
    forest.build(g)
    weather.flakes(g)
    _inventory(root)
    return g
