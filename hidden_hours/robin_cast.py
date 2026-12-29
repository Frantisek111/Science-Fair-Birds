"""Cast the owner's supplied Eurasian robin in The Hidden Hours.

The encoder also imports CREDIT outside Blender. Keep Blender dependencies
local to the scene builder and leave the original FBX and maps untouched.
"""
from math import pi
from pathlib import Path
from types import SimpleNamespace


# Adapted from film/robin_credit.py for this film and its macro landing.
CREDIT = (
    "Bird model — Eurasian Robin (Free download) by Nestaeric\n"
    "https://sketchfab.com/3d-models/eurasian-robin-free-download-1fe1c2ba2c854eaca7703cce3c296b57\n"
    "The matching model on Sketchfab is licensed under CC BY 4.0.\n"
    "https://creativecommons.org/licenses/by/4.0/\n"
    "The Hidden Hours retimes the supplied rig's actions, rebuilds the Cycles "
    "materials from the original maps and stages a new flight path. Detailed "
    "articulated feet replace the masked lower legs for the bamboo perch.\n"
    "This credit and licence apply to the model alone."
)
_SIDES = ("R", "L")  # Native -X becomes -Y under the alignment rotation.


def _import(scene, path):
    """Keep the original metre scale and native action frame numbers."""
    import bpy
    import robin

    if any(name in bpy.data.objects for name in ("Bird", *robin._MESHES)):
        raise ValueError("Build the robin once in a fresh camera project")
    units, render = scene.unit_settings, scene.render
    scale, fps, base = units.scale_length, render.fps, render.fps_base
    try:
        # The FBX importer reads scene units and can replace the render fps.
        # The shot's 1/15 scale would apply the carrier scale twice.
        units.scale_length = 1.
        render.fps, render.fps_base = 30, 1.
        rig = robin._import(Path(path))
    finally:
        units.scale_length = scale
        render.fps, render.fps_base = fps, base

    meshes = tuple(bpy.data.objects[name] for name in robin._MESHES)
    if rig.parent or any(obj.parent != rig for obj in meshes):
        raise ValueError("Expected three skinned meshes parented directly to Bird")
    return rig, meshes


def _mask_legs(body):
    """Keep the original skin and weights editable underneath both cuffs."""
    import bpy

    data = body.data
    hidden = set()
    for side in _SIDES:
        # Proximal Leg groups also weight the belly. Keep their vertices at
        # the cut unless the lower chain carries at least half the weight.
        lower = {f"Leg.{side}.{n:03}" for n in (5, 6, 7)}
        groups = {g.index for g in body.vertex_groups
                  if g.name in lower or g.name.startswith(f"Toe.{side}.")}
        leg = {v.index for v in data.vertices
               if sum(g.weight for g in v.groups if g.group in groups) >= .5}
        rim = set()
        for edge in data.edges:
            a, b = edge.vertices
            if (a in leg) != (b in leg):
                rim.add(b if a in leg else a)
        if len(leg) != 920 or len(rim) != 15 or hidden.intersection(leg):
            raise ValueError(f"Check the robin's {side} cuff before fitting the feet "
                             f"({len(leg)} lower vertices, {len(rim)} retained rim)")
        hidden.update(leg)

    # A binary group after the original armature gives the same border on
    # every pose. Disabling just this modifier reveals the supplied legs.
    group = body.vertex_groups.new(name="HH | Native lower legs")
    group.add(sorted(hidden), 1., "REPLACE")
    mask = body.modifiers.new("HH | Fit macro feet", "MASK")
    mask.vertex_group = group.name
    mask.invert_vertex_group = True
    mask.threshold = .5
    graph = bpy.context.evaluated_depsgraph_get()
    visible = len(body.evaluated_get(graph).data.vertices)
    if visible != len(data.vertices) - len(hidden):
        raise ValueError(f"Check the fitted robin body after masking ({visible} vertices)")


def _landmark(rig, label, bone, *, offset_mm=None):
    """Follow a pose bone, optionally with an offset in its local axes."""
    import world as w

    if bone not in rig.pose.bones:
        raise ValueError(f"Missing robin landmark bone {bone}")
    joint = w.obj(label if offset_mm is None else label + " joint", parent=rig)
    joint.empty_display_size = .0015
    follow = joint.constraints.new("COPY_TRANSFORMS")
    follow.target = rig
    follow.subtarget = bone
    if offset_mm is None:
        return joint
    tip = w.obj(label, parent=joint, pos=tuple(v * .001 for v in offset_mm))
    tip.empty_display_size = .0015
    return tip


def make(ctx, path):
    """Create one editable actor. All paired controls start on the -Y side."""
    import bpy
    from mathutils import Matrix

    import robin_feet
    import robin_time
    import world as w

    w.group("01 | Erithacus rubecula")
    rig, meshes = _import(w.scene, path)
    robin_time.animate(ctx, rig)
    _mask_legs(meshes[0])

    root = w.obj("Flight path")
    root["Species"] = "Erithacus rubecula"
    align = w.obj("Robin rail alignment", parent=root)
    align.rotation_euler.z = pi/2
    align.scale = (15.,) * 3
    rig.parent = align
    rig.matrix_parent_inverse = Matrix.Identity(4)

    eyes = tuple(_landmark(rig, f"Robin eye {s}", f"Eyeball.{s}") for s in _SIDES)
    wrists = tuple(_landmark(rig, f"Robin wrist {s}", f"wing.{s}.007") for s in _SIDES)
    bill = _landmark(rig, "Robin bill tip", "Head.Upperpeck", offset_mm=(0., 20., .95))
    # The .005 heads are inside the retained plumage. The ankles instead
    # live on the unscaled carrier and can stay planted during the landing.
    sockets = tuple(_landmark(rig, f"Robin cuff {s}", f"Leg.{s}.005") for s in _SIDES)
    feet = robin_feet.feet(root)[0]

    note = bpy.data.texts.new("The Hidden Hours | Robin attribution")
    note.write(CREDIT)
    note.use_fake_user = True
    root["Attribution"] = note.name
    return SimpleNamespace(root=root, align=align, rig=rig, meshes=meshes, eyes=eyes,
                           wrists=wrists, bill=bill, sockets=sockets, feet=feet)
