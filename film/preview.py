"""Inspect a saved study at selected zero-based offsets. No sound."""
import argparse
from pathlib import Path
import sys
import bpy


def measure_bird(scene):
    """Measure evaluated geometry, including the bevelled feather and toe curves."""
    graph = bpy.context.evaluated_depsgraph_get()
    unique = {}
    drawn = objects = 0
    flock = scene.objects["Flight path"].users_collection[0]
    for obj in flock.all_objects:
        if obj.type not in {"MESH", "CURVE"} or obj.hide_render:
            continue
        evaluated = obj.evaluated_get(graph)
        mesh = evaluated.to_mesh()
        if not mesh:
            continue
        try:
            mesh.calc_loop_triangles()
            triangles = len(mesh.loop_triangles)
            drawn += triangles
            unique.setdefault(obj.data.as_pointer(), triangles)
            objects += 1
        finally:
            evaluated.to_mesh_clear()
    print("Bird at Blender frame", scene.frame_current, "objects", objects,
          "triangles per unique data block", sum(unique.values()), "instanced total", drawn)


def check_capture(scene):
    from bpy_extras.object_utils import world_to_camera_view
    from timing import ACCENT, CAPTURE_LANDING, RAMP_FRAMES, SLOW_RATE, flight_time

    root = scene.objects["Flight path"]
    native = root.get("Subject") == "Eurasian robin"
    if native:
        import robin
    else:
        shoulder = scene.objects["Shoulder"]
    lens = scene.objects["Convex front element"]
    positions, lifts = [], []
    for offset in range(ACCENT, CAPTURE_LANDING-RAMP_FRAMES+1):
        scene.frame_set(offset+1)
        assert abs(root["Flight clock"] - flight_time(offset)) < .0001
        positions.append(root.location.x)
        lifts.append(robin.wing_height(scene) if native else shoulder.rotation_euler.x)
        if offset == ACCENT:
            p = world_to_camera_view(scene, scene.camera, lens.matrix_world.translation)
            assert .05 < p.x < .95 and .05 < p.y < .95 and p.z > 0
            assert scene.objects["Exposure"].data.energy > 40
            if native:
                rig = scene.objects["Bird"]
                for side in ("R", "L"):
                    ankle = rig.matrix_world @ rig.pose.bones[f"Leg.{side}.007"].head
                    assert ankle.z > .4
            else:
                assert scene.objects["Ankle"].matrix_world.translation.z > .4
    assert all(b > a for a, b in zip(positions, positions[1:]))
    assert max(lifts)-min(lifts) > (.12 if native else .25)
    for f, speed in ((32, 1), (ACCENT, SLOW_RATE), (CAPTURE_LANDING, 1)):
        scene.frame_set(f+1)
        start = root["Flight clock"]
        scene.frame_set(f+2)
        assert abs(root["Flight clock"] - start - speed) < .0001
    label = "wing height change" if native else "shoulder travel in radians"
    print("Capture pose checks passed, distinct airborne positions", len(positions),
          label, round(max(lifts)-min(lifts), 4))


def check_robin(scene):
    """The supplied mesh must survive both the flight and the live-view cut."""
    collection = scene.objects["Flight path"].users_collection[0]
    source = [o for o in collection.all_objects if o.type == "MESH" and o.get("Imported robin")]
    assert source, "The local model is missing from this camera"
    rig = scene.objects["Bird"]
    assert len(source) == 3 and len(rig.pose.bones) == 609
    assert len(rig.animation_data.nla_tracks) == 3 and not rig.animation_data.action
    maps = {n.image for item in source for mat in item.data.materials
            for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE'}
    assert len(maps) == 5 and all(image and image.packed_file for image in maps)
    assert scene.cycles.transparent_max_bounces >= 64
    for offset in (56, 66, 84, 111, 112, 139):
        scene.frame_set(offset+1)
        assert any(not item.hide_render and item.matrix_world.to_scale().length > .001
                   for item in source), f"Missing robin at offset {offset}"
    scene.frame_set(222)
    page = scene.objects["Field notes"]
    labels = {item.data.body: item for item in page.children if item.type=="FONT"}
    assert "Blue tit" not in labels
    tag = labels["Eurasian robin"]
    assert .1 < tag.dimensions.x and tag.location.x+tag.dimensions.x < .25
    print("Robin meshes and journal verified", len(source), "species width", tag.dimensions.x)


def preview():
    parser = argparse.ArgumentParser()
    parser.add_argument("--frames",nargs="+",type=int,required=True)
    parser.add_argument("--width",type=int,default=960)
    parser.add_argument("--samples",type=int,default=5)
    parser.add_argument("--measure-bird",action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    project = Path(bpy.data.filepath)
    s = bpy.context.scene
    assert (s.frame_start,s.frame_end,s.render.fps)==(1,240,30)
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from timing import ACCENT, CUTS, edit, landing, markers
    study = project.stem.removesuffix("-portrait")
    contact = landing(study)
    assert sorted(m.frame-1 for m in s.timeline_markers)==markers(study)
    assert s.camera.animation_data.action and s.camera.data.animation_data.action
    assert not bpy.data.libraries
    if args.measure_bird:
        s.frame_set(ACCENT+1)
        measure_bird(s)
    if edit(study)=="capture":
        check_capture(s)
    if study=="robin":
        check_robin(s)
    if edit(study) in ("matchcut","capture"):
        from bpy_extras.object_utils import world_to_camera_view
        from shots import eye_position
        cut = CUTS[study][1]
        points = []
        for frame in (cut,cut+1):
            s.frame_set(frame)
            points.append(world_to_camera_view(s,s.camera,eye_position(s)))
        jump = max(abs(points[0][i]-points[1][i]) for i in (0,1))
        print("Eye displacement as a fraction of frame",jump)
        assert jump < .025
    # Scrub out of order to catch dependencies on the preceding frame.
    for offset in (239, contact, 0, 200, 210, 221, contact+5, 162, 171, 181):
        s.frame_set(offset+1)
        if offset>=162:
            phone = s.objects["Handheld"]
            carrier = s.objects["Display tracking"]
            assert s.objects["Phone grip"].location.x < -2
            assert (phone.location-carrier.location).length < .0001
            assert phone.rotation_euler.to_matrix() == carrier.rotation_euler.to_matrix()
            if offset>=171:
                assert abs(phone.location.z-.11)<.0001 and phone.location.x < 27.3
                assert max(abs(a) for a in phone.rotation_euler[:2]) < .0001
                assert abs(phone.rotation_euler.z-.054)<.0001
        if offset in (contact,contact+5):
            if study == "robin":
                import robin
                robin.check_contact(s)
            else:
                for name in ("Ankle","Ankle.001"):
                    assert abs(s.objects[name].matrix_world.translation.z)<.0001
        if offset>=200:
            ink = [o.data.bevel_factor_end for o in s.objects
                   if o.type=="CURVE" and o.name.partition(".")[0]=="Ink"]
            assert len(ink)==2 and (offset!=200 or sum(ink)==0)
            assert offset<221 or sum(ink)==2
    print("Edit, toe contact, handset release and writing checks passed",project.stem)
    size = (args.width,args.width*9//16)
    if s.render.resolution_y > s.render.resolution_x:
        size = size[::-1]
    s.render.resolution_x,s.render.resolution_y = size
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 96
    s.render.use_persistent_data = True
    s.cycles.samples = args.samples
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = 'OPTIX'
    prefs.refresh_devices()
    for device in prefs.devices:
        device.use = device.type=='OPTIX'
        if device.use:
            print("Device",device.name)
    s.cycles.device = 'GPU' if any(d.use for d in prefs.devices) else 'CPU'
    for f in args.frames:
        assert 0<=f<240
        s.frame_set(f+1)
        s.render.filepath = str(project.with_name(f"{project.stem}-{f:03}.jpg"))
        bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    preview()
