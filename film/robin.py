"""Use the student's skinned FBX and its native actions on the Capture cut."""
from math import pi

import bpy
from mathutils import Matrix, Vector
import numpy as np

import robin_materials
import world
from timing import CAPTURE_LANDING, FRAMES, flight_time, tween


_SCALE = 17.5  # Staged miniature units per metre of the original FBX.
_RAIL = .115
_MESHES = ("robin_body", "robin_wings", "robin_feather")
_EYE = "Eyeball.R"
_ANKLES = ("Leg.R.007", "Leg.L.007")


def _import(path):
    if path.suffix.lower() != ".fbx":
        raise ValueError("Select the original eurasian robin_free.fbx and its adjacent PNGs")
    previous = set(bpy.data.objects)
    if 'FINISHED' not in bpy.ops.import_scene.fbx(filepath=str(path), use_image_search=False):
        raise ValueError("The robin FBX could not be opened")
    objects = {o.name: o for o in bpy.data.objects if o not in previous}
    rig = objects.get("Bird")
    if (not rig or rig.type != "ARMATURE" or len(rig.data.bones) != 609
            or not all(name in objects for name in _MESHES)
            or not all(name in rig.pose.bones for name in (_EYE, *_ANKLES))):
        raise ValueError("The selected FBX does not match the inspected Eurasian robin")
    meshes = [objects[name] for name in _MESHES]
    for obj in objects.values():
        if obj != rig and obj not in meshes:
            # Only the private scene copy of the demo ground and cylinder.
            bpy.data.objects.remove(obj, do_unlink=True)
            continue
        for collection in tuple(obj.users_collection):
            collection.objects.unlink(obj)
        world.collection.objects.link(obj)
        if obj.type == 'MESH':
            if not any(m.type == "ARMATURE" and m.object == rig for m in obj.modifiers):
                raise ValueError("A robin mesh lost its skinning")
            obj["Imported robin"] = True
    robin_materials.dress(path, meshes)
    return rig


def _time_curve(strip, start, stop, sample):
    """Key the NLA time control, keeping all 609 original bone tracks editable."""
    strip.use_animated_time = True
    curve = next(c for c in strip.fcurves if c.data_path == "strip_time")
    times = [start, *(i for i in range(1, FRAMES+1) if start < i < stop), stop]
    keys = curve.keyframe_points
    keys.clear()
    keys.add(len(times))
    for point, frame in zip(keys, times):
        point.co = frame, sample(frame-1)
        point.interpolation = 'LINEAR'
    curve.update()


def _sequence(rig):
    # The static default pose has outstretched wings. Do not mix it into
    # any of the authored flight, touchdown or resting poses.
    actions = {a.name.rsplit("|", 1)[-1]: a for a in bpy.data.actions
               if a.name.startswith("Bird|Bird|")}
    for action in actions.values():
        action.use_fake_user = True
    rig.animation_data_clear()
    data = rig.animation_data_create()
    data.use_nla = True

    def take(name, first, last):
        track = data.nla_tracks.new()
        action = actions[name]
        track.name = name
        strip = track.strips.new(name, int(first), action)
        strip.action_slot = action.slots[0]
        strip.extrapolation = 'NOTHING'
        strip.blend_type = 'REPLACE'
        strip.use_sync_length = False
        strip.frame_start = first
        strip.frame_end = last
        return strip

    # At capture time 41 the last air pose (31) matches landing pose 1.
    # At time 56 the first toe touches. Time 77 joins idle at pose 1.
    switch = 42 - flight_time(0)  # Blender frame 46.48 in the current edit.
    perch = CAPTURE_LANDING + 21 + 1
    air = take("air_fly_A0", 1, switch)
    _time_curve(air, 1, switch, lambda f: max(1, min(31, flight_time(f)-10)))
    landing = take("land_fly_end_A", switch, perch)
    _time_curve(landing, switch, perch, lambda f: max(1, min(37, flight_time(f)-40)))
    idle = take("land_idle_A0", perch, FRAMES+1)
    idle.scale = 1.4
    idle.repeat = 4
    rig.update_tag()


def vertices(obj, graph):
    evaluated = obj.evaluated_get(graph)
    points = np.empty((len(evaluated.data.vertices), 3), dtype=np.float32)
    evaluated.data.vertices.foreach_get("co", points.ravel())
    return points


def _rail_gap(points):
    """Lowest vertical separation on the circular rail under either foot."""
    inside = np.abs(points[:, 0]) < _RAIL
    if not np.any(inside):
        raise ValueError("The robin missed the bamboo rail")
    x, z = points[inside, 0], points[inside, 2]
    return float(np.min(z + _RAIL - np.sqrt(_RAIL**2 - x*x)))


def check_contact(scene):
    """Test actual vertices in world space after reopening the project."""
    graph = bpy.context.evaluated_depsgraph_get()
    obj = scene.objects["robin_body"]
    transform = np.asarray(obj.evaluated_get(graph).matrix_world)
    points = vertices(obj, graph) @ transform[:3, :3].T + transform[:3, 3]
    gap = _rail_gap(points)
    if abs(gap) > .002:
        raise ValueError(f"Check robin foot clearance at frame {scene.frame_current}: {gap}")
    print("Robin to bamboo clearance", scene.frame_current, round(gap, 6))


def eye(scene):
    rig = scene.objects["Bird"]
    return rig.matrix_world @ rig.pose.bones[_EYE].head


def wing_height(scene):
    wings = scene.objects["robin_wings"]
    points = vertices(wings, bpy.context.evaluated_depsgraph_get())
    return float(points[:, 2].max())*_SCALE


def projected_extent(obj, inverse, aspect, graph):
    """A changing wing is much narrower in profile than its rest-pose box."""
    local = np.asarray(inverse @ obj.evaluated_get(graph).matrix_world)
    points = vertices(obj, graph) @ local[:3, :3].T + local[:3, 3]
    depth = -points[:, 2]
    if depth.min() <= 0:
        raise ValueError("A robin vertex is behind the camera")
    extent = np.maximum(abs(points[:, 0]), abs(points[:, 1])/aspect)
    return float(np.max(extent/depth))


def _placements(scene, rig):
    """Measure the moving feet before adding any travel or phone transform."""
    rotation = Matrix.Rotation(pi/2, 3, 'Z')
    body = scene.objects["robin_body"]
    graph = bpy.context.evaluated_depsgraph_get()
    samples = []
    for f in range(FRAMES):
        scene.frame_set(f+1)
        bones = rig.pose.bones
        point = bones[_EYE].head.copy()
        a, b = (bones[name].head for name in _ANKLES)
        feet = a.lerp(b, .5)
        # A small offset from the ankle places the pads over the rail.
        feet.y -= .003
        v = flight_time(f)
        ahead = .034 - .025*tween(v, 48, 54, "softInOut")
        center = Vector((0, point.y+ahead, 0))
        center = center.lerp(Vector((feet.x, feet.y, 0)), tween(v, 53, 56, "softInOut"))
        shift = -(rotation @ center)*_SCALE
        if f >= CAPTURE_LANDING:
            points = vertices(body, graph)
            # Rotation around Z takes the supplied -Y bill direction to +X.
            points[:, 0] = -points[:, 1]*_SCALE + shift.x
            points[:, 2] *= _SCALE
            shift.z = -_rail_gap(points)
        samples.append((shift, (rotation @ point)*_SCALE))
    # Carry the first tiny vertical correction into the approach, so the
    # sole meets the bamboo smoothly while the legs are still extending.
    correction = samples[CAPTURE_LANDING][0].z
    for f in range(CAPTURE_LANDING-5, CAPTURE_LANDING):
        samples[f][0].z = correction*tween(f, CAPTURE_LANDING-5, CAPTURE_LANDING)
    scene.frame_set(1)
    return samples


class Robin:
    """Native actions give the pose. Two parent controls provide travel and grip."""

    def __init__(self, path):
        world.group("01 | Erithacus rubecula")
        rig = _import(path)
        _sequence(rig)
        self.samples = _placements(world.scene, rig)
        self.root = world.obj("Flight path")
        self.root["Subject"] = "Eurasian robin"
        self.root["Source"] = "Supplied FBX with original air, landing and idle actions"
        credit = bpy.data.texts.new("Robin model credit")
        credit.write("Eurasian Robin (Free download)\n"
                     "Supplied model. Likely creator: Nestaeric\n"
                     "https://www.fab.com/listings/41a8352b-d3cf-49bc-9364-8e8862ac1998\n"
                     "The local archive has no author or licence text. Confirm before publishing.\n"
                     "Adapted for the Daybreak film with retimed action strips, rail alignment "
                     "and rebuilt Cycles materials.\n")
        self.align = world.obj("Robin rail alignment", parent=self.root)
        self.align.rotation_euler.z = pi/2
        self.align.scale = (_SCALE,)*3
        rig.parent = self.align
        rig.matrix_parent_inverse = Matrix.Identity(4)
        self.wings = ()  # Wing movement lives on the original bones.

    def place(self, f, position, yaw, bank, key):
        shift, point = self.samples[f]
        self.root.location = position
        self.root.rotation_euler = (bank*.46, 0, yaw)
        self.align.location = shift
        key(self.root, "location", "rotation_euler")
        key(self.align, "location")
        return self.root.matrix_basis @ (point+shift)


def make(path):
    return Robin(path)
