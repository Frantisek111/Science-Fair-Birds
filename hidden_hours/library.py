"""Extract one private, editable collection from a selected Windows camera."""
import argparse
from collections import defaultdict
from hashlib import file_digest, sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "film")]
import edit
import records
from robin_cast import CREDIT


DESK = ("Study | Worktop and room", "Study | Reading lamp", "Study | Window and practical",
        "Study | Handset", "Study | Laptop", "Study | Hinged display", "Study | Keyboard",
        "Observer | left hand", "Observer | right hand", "Display | Birdfy")
GROUPS = {
    "01": ("Winter orchard", ("Garden | Evergreen distance", "Garden | Orchard",
                              "Garden | Crabapple", "Garden | Winter sunlight",
                              "Garden | Flurries", "Garden | Loose crystals")),
    "02": ("Birdfy Bamboo", ("03 | Bamboo feeder", "04 | Sunflower", "Garden | Snow on Bamboo")),
    "04": ("Eurasian robin in flight", ("01 | Erithacus rubecula",)),
    "08": ("Observation desk - pickup", DESK),
    "09": ("Observation desk - entry", DESK + ("Display | Observation sheet",)),
}
WORLDS = {"01": "Winter | Clear air above the orchard",
          "08": "Study | Blue shadow", "09": "Study | Blue shadow"}
PHOTO = "The Hidden Hours | Bird in feeder photograph"
CREDITS = {"04": "The Hidden Hours | Robin attribution", "08": PHOTO, "09": PHOTO}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def private(path):
    path = path.resolve()
    require(len(path.drive) == 2 and not path.is_relative_to(HERE.parent)
            and not any((p / ".git").exists() for p in path.parents),
            "Use local private Windows paths outside the checkout")
    return path


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blender", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    signature = parser.add_mutually_exclusive_group(required=True)
    signature.add_argument("--recipe", type=Path)
    signature.add_argument("--sha256", help="Previously verified camera hash")
    parser.add_argument("--out", type=Path, required=True, help="Private asset folder")
    args = parser.parse_args()
    source = private(args.source)
    sid = source.stem
    require(source.suffix == ".blend" and sid in GROUPS and source.is_file(),
            "Select 01, 02, 04, 08 or 09.blend")
    expected = args.sha256
    if args.recipe:
        recipe = json.loads(private(args.recipe).read_text(encoding="utf-8-sig"))
        require(recipe["shot"] == sid, "Receipt is for a different shot")
        expected = recipe["source"]
    with source.open("rb") as stream:
        digest = file_digest(stream, "sha256").hexdigest()
    require(digest == expected.lower(), "Camera differs from the selected version")

    dest = private(args.out) / (GROUPS[sid][0] + ".blend")
    require(not dest.exists() and dest.parent != source.parent, "Use a fresh asset destination")
    dest.parent.mkdir(parents=True, exist_ok=True)
    flags = [args.blender.resolve(strict=True), "--background", "--factory-startup",
             "--disable-autoexec", "--python-exit-code", "1"]
    script = ["--python", Path(__file__).resolve(), "--", sid, digest]
    with TemporaryDirectory(dir=dest.parent) as folder:
        staged = Path(folder) / dest.name
        subprocess.run([*flags, source, *script, "write", staged], check=True)
        subprocess.run([*flags, *script, "append", staged], check=True)
        # Windows rename also refuses a destination created during the checks.
        staged.rename(dest)
    print("Verified local collection", dest)


def select(scene, sid, digest):
    import render

    ctx = render.shot(scene)
    require(ctx.id == sid and scene.get("HH author") == edit.AUTHOR
            and render.signature(Path(bpy.data.filepath)) == digest,
            "Expected the selected Hidden Hours camera")
    label, names = GROUPS[sid]
    root = bpy.data.collections.new(label)
    for name in names:
        group = scene.collection.children[name]
        require(group.objects and not group.children, "Expected a populated camera collection")
        root.children.link(group)
    root["Shot"], root["Frames"], root["Camera SHA-256"] = sid, ctx.n, digest
    # Real ID pointers survive appending just the collection. A fake user alone
    # keeps unused clips on disk but cannot bring them across with the actor.
    if sid in WORLDS:
        root["World"] = scene.world
    if sid in CREDITS:
        root["Credit"] = bpy.data.texts[CREDITS[sid]]
    if sid == "04":
        for action in bpy.data.actions:
            if action.name.startswith("Bird|Bird|"):
                root[action.name] = action
    if sid in ("08", "09"):
        require(json.loads(scene["HH observations"]) == records.example(),
                "Only the labelled demonstration is eligible")
        root["Photo SHA-256"] = scene["HH photo hash"]
        root["Contact"] = ctx.event("tap" if sid == "08" else "key") + 1
    root.asset_mark()
    root.asset_data.author = edit.AUTHOR
    root.asset_data.description = f"{edit.TITLE} / {label} / 1–{ctx.n} at 24 fps" + (
        " / Bird model by Nestaeric, see Credit" if sid in CREDITS else "")
    return root


def dependencies(root):
    """Follow outgoing ID references only, including modifiers and custom properties."""
    edges = defaultdict(set)
    for block, users in bpy.data.user_map().items():
        for user in users:
            edges[user].add(block)
    seen, todo = set(), [root]
    while todo:
        block = todo.pop()
        if block not in seen:
            seen.add(block)
            todo.extend(edges[block] - seen)
    return seen


def lettering(sid, objects):
    """Only the maker's mark, key legends and known demonstration UI are text."""
    allowed = {"Birdfy"} if sid == "02" else set()
    if sid in ("08", "09"):
        from hardware import _layout

        arrows = {"Up": "↑", "Down": "↓", "Left": "←", "Right": "→"}
        allowed = {arrows.get(k, k.split()[0]) for k, *_ in _layout() if k not in ("Enter", "Space")}
        allowed.update(("Demonstration data", "Birdfy", "Moments", "New visit", "View photo",
                        "ID", "Date", "Local time", "Species", edit.QUESTION, "Editing", "Entered"))
        demo = records.example()
        index = demo["focus"]["first"]
        for row in demo["rows"][index-2:index+1]:
            for value in row.values():
                # The typed cells in 09 include partial, keyed strings.
                allowed.update(value[:i] for i in range(1, len(value)+1))
    labels = {o.data.body for o in objects if o.type == "FONT"}
    require(labels <= allowed, "Unexpected lettering in the asset")
    if sid in ("08", "09"):
        require({"Demonstration data", "Eurasian robin"} <= labels, "Missing visit labels")


def audit(root, sid, digest):
    label, names = GROUPS[sid]
    require(root.name == label and root.asset_data and root["Shot"] == sid
            and root["Camera SHA-256"] == digest, "Missing asset mark or wrong source")
    require(not root.objects and set(root.children.keys()) == set(names)
            and all(not c.children and c.objects for c in root.children),
            "Unexpected collection structure")
    blocks = dependencies(root)
    objects = set(root.all_objects)
    T = bpy.types
    valid = (T.Collection, T.Object, T.Armature, T.Action, T.Key, T.Mesh, T.Curve,
             T.Material, T.Light, T.World, T.NodeTree, T.Text, T.VectorFont, T.Image)
    require(all(isinstance(b, valid) and not b.library and not b.name.startswith("Voice ")
                and "voice_lines" not in b for b in blocks), "Unexpected ID or vocal data")
    require({b for b in blocks if isinstance(b, T.Object)} == objects
            and {b for b in blocks if isinstance(b, T.Collection)} == {root, *root.children},
            "An indirect reference escapes the selected collections")
    require(all(o.type in {"EMPTY", "MESH", "CURVE", "FONT", "ARMATURE", "LIGHT"}
                and (not o.parent or o.parent in objects)
                and (o.type != "MESH" or len(o.data.vertices)) for o in objects),
            "Unexpected object, missing parent or empty mesh")
    lettering(sid, objects)
    texts = {b for b in blocks if isinstance(b, T.Text)}
    if sid in CREDITS:
        note = root["Credit"]
        require(texts == {note} and note.name == CREDITS[sid] and not note.filepath
                and note.as_string().strip() == CREDIT, "Check the model credit")
    else:
        require(not texts, "Unexpected text block")
    worlds = {b.name for b in blocks if isinstance(b, T.World)}
    require(worlds == ({WORLDS[sid]} if sid in WORLDS else set()), "Wrong lighting world")
    images = {b for b in blocks if isinstance(b, T.Image)}
    require(len(images) == {"04": 5, "08": 1, "09": 1}.get(sid, 0)
            and all(i.source == "FILE" and i.packed_file and i.packed_file.size for i in images),
            "Wrong or unpacked images")
    fonts = (Path(os.environ["WINDIR"]) / "Fonts").resolve()
    paths = bpy.data.file_path_map(subset=list(blocks))
    for block in blocks:
        if isinstance(block, T.VectorFont):
            require(not block.packed_file, "Keep system fonts external")
            if block.filepath not in ("", "<builtin>"):
                path = Path(bpy.path.abspath(block.filepath)).resolve()
                require(path.parent == fonts and path.is_file(), "Missing Windows font")
        elif block not in images:
            require(not any(paths.get(block, ())), "Unpacked external dependency")
    return images


def inventory(root, images):
    """Compare the source selection with the appended geometry and packed bytes."""
    parts = sorted((o.name, o.type, o.parent.name if o.parent else "",
                    [s.material.name if s.material else "" for s in o.material_slots],
                    len(o.data.vertices) if o.type == "MESH" else 0,
                    len(o.data.polygons) if o.type == "MESH" else 0)
                   for o in root.all_objects)
    photos = sorted((i.name, sha256(i.packed_file.data).hexdigest()) for i in images)
    return sha256(json.dumps([parts, photos]).encode()).hexdigest()


def flight(scene, root, images):
    import robin_materials
    from flight import _foot_controls

    objects = root.all_objects
    rig = objects["Bird"]
    actions = [root[k] for k in root.keys() if k.startswith("Bird|Bird|")]
    require(len(rig.data.bones) == 609 and len(set(actions)) == 15
            and all(a.slots and root[a.name] == a for a in actions), "Check the original rig and clips")
    strips = [s for t in rig.animation_data.nla_tracks for s in t.strips if not t.mute and not s.mute]
    require(len(strips) == 3 and {s.action.name.split("|")[-1] for s in strips} ==
            {"land_fly_start_A", "air_fly_A0", "land_fly_end_A"}
            and all(s.use_animated_time and s.action in actions for s in strips),
            "Missing timed flight strips")
    require({Path(i.filepath).name.lower() for i in images} ==
            {name.lower() for name in robin_materials._MAPS.values()}, "Check the five surface maps")
    for name, count in (("robin_body", 5747), ("robin_wings", 6686), ("robin_feather", 20250)):
        skin = objects[name]
        require(skin.parent == rig and len(skin.data.vertices) == count
                and "UVMap" in skin.data.uv_layers
                and (name == "robin_body" or "UVMap.001" in skin.data.uv_layers)
                and any(m.type == "ARMATURE" and m.object == rig for m in skin.modifiers),
                "Check the original skinned surfaces")
    require("HH | Fit macro feet" in objects["robin_body"].modifiers, "Missing leg mask")
    for name in ("Ankle", "Ankle.001"):
        foot, shin, digits = _foot_controls(objects[name])
        require(foot.animation_data and shin.animation_data
                and all(key and key.id_data.animation_data for _, _, key in digits),
                "Missing articulated feet")
    scene.frame_set(1)
    wrist = rig.pose.bones["wing.R.007"]
    start = wrist.matrix.translation.copy()
    origin = objects["Flight path"].location.copy()
    scene.frame_set(root["Frames"])
    require((wrist.matrix.translation-start).length > .001
            and (objects["Flight path"].location-origin).length > 8, "Flight is static")
    print("609 bones, 15 clips, three timed strips, two articulated grips")


def inspect(scene, root, sid, images):
    objects = root.all_objects
    if sid in WORLDS:
        scene.world = root["World"]
        require(scene.world.node_tree and any(o.type == "LIGHT" for o in objects),
                "Set lost its world shader or lights")
    if sid == "04":
        flight(scene, root, images)
    elif sid == "02":
        require({"Landing rail", "Maker inscription", "Seed tray", "Striped seed", "Seed layer",
                 "Convex front element", "Snow | Sculpted rain lid",
                 "Snow | Rail ends and exposed cheeks"} <= set(objects.keys()),
                "Incomplete snowy feeder")
    elif sid == "01":
        flurry = objects["Snow | Breeze"]
        scene.frame_set(1)
        height = flurry.location.z
        scene.frame_set(root["Frames"])
        require(objects["Winter | Low sun"].data.type == "SUN" and flurry.location.z < height
                and "Orchard | Spring under the toes" in objects, "Check the animated orchard")
    else:
        image, = images
        capture = objects["07 | Feeder photograph"]
        nodes = capture.active_material.node_tree.nodes
        require(tuple(image.size) == edit.SIZE
                and sha256(image.packed_file.data).hexdigest() == root["Photo SHA-256"]
                and any(n.type == "TEX_IMAGE" and n.image == image for n in nodes),
                "Check the packed 07 picture")
        for side in ("left", "right"):
            keys = objects[f"Observer | {side} hand"].data.shape_keys
            require(len(keys.key_blocks) == 4 and keys.animation_data, "Missing hand articulation")
        scene.frame_set(root["Contact"])
        tip, pad = (("Observer | glass contact", "Open capture") if sid == "08"
                    else ("Observer | Enter contact", "enter"))
        target = objects[pad].matrix_world.translation
        gap = (objects[tip].matrix_world.translation - target).length
        require(gap <= .018 and (sid == "08" or abs(target.z-.204) <= .001),
                "Check fingertip contact on the selected desk")
        print("Contact frame", root["Contact"], "gap", round(gap, 6))


def blender(sid, digest, mode, path):
    require(bpy.app.background and bpy.app.version == (5, 1, 2) and not bpy.data.use_autopack
            and {"--disable-autoexec", "--factory-startup"} <= set(sys.argv[:sys.argv.index("--")]),
            "Use Windows Blender 5.1.2 with factory startup and automatic scripts disabled")
    path = private(Path(path))
    if mode == "write":
        require(not path.exists() and bpy.data.is_saved, "Select a new library path")
        root = select(bpy.context.scene, sid, digest)
        images = audit(root, sid, digest)
        root["Contents SHA-256"] = inventory(root, images)
        bpy.data.libraries.write(str(path), {root}, path_remap="ABSOLUTE",
                                 fake_user=True, compress=True)
        return

    require(mode == "append" and not bpy.data.filepath, "Append into a fresh factory process")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    label, names = GROUPS[sid]
    with bpy.data.libraries.load(str(path), link=False, clear_asset_data=False) as (src, dst):
        require(not (src.scenes or src.cameras or src.sounds or src.speakers or src.movieclips)
                and set(src.collections) == {label, *names}
                and set(src.texts) == ({CREDITS[sid]} if sid in CREDITS else set()),
                "Unexpected camera, media or text in library")
        object_names = set(src.objects)
        image_names = set(src.images)
        dst.collections = [label]
    root, = dst.collections
    scene = bpy.context.scene
    scene.collection.children.link(root)
    scene.frame_end = root["Frames"]
    scene.render.fps = edit.FPS
    scene.unit_settings.scale_length = 1/15
    images = audit(root, sid, digest)
    require(object_names == set(root.all_objects.keys()) and image_names == {i.name for i in images}
            and inventory(root, images) == root["Contents SHA-256"],
            "Geometry, hierarchy or packed image changed on append")
    inspect(scene, root, sid, images)
    print("Appended", label, len(object_names), "objects,", len(images), "packed images")


if __name__ == "__main__":
    require(os.name == "nt", "Run on the owner's Windows PC")
    if "bpy" in sys.modules:
        import bpy
        blender(*sys.argv[sys.argv.index("--")+1:])
    else:
        run()
