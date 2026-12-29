"""Inspect a saved study at selected zero-based offsets. No sound."""
import argparse
from pathlib import Path
import sys
import bpy


def preview():
    parser = argparse.ArgumentParser()
    parser.add_argument("--frames",nargs="+",type=int,required=True)
    parser.add_argument("--width",type=int,default=960)
    parser.add_argument("--samples",type=int,default=5)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    project = Path(bpy.data.filepath)
    s = bpy.context.scene
    assert (s.frame_start,s.frame_end,s.render.fps)==(1,240,30)
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from timing import CUTS, LANDING
    study = project.stem.removesuffix("-portrait")
    assert sorted(m.frame-1 for m in s.timeline_markers)==[0,*CUTS[study]]
    assert s.camera.animation_data.action and s.camera.data.animation_data.action
    assert not bpy.data.libraries
    if study=="matchcut":
        from bpy_extras.object_utils import world_to_camera_view
        eye = min((o for o in s.objects if o.name.partition(".")[0]=="Blink"),
                  key=lambda o:o.location.y)
        cut = CUTS[study][1]
        points = []
        for frame in (cut,cut+1):
            s.frame_set(frame)
            points.append(world_to_camera_view(s,s.camera,eye.matrix_world.translation))
        jump = max(abs(points[0][i]-points[1][i]) for i in (0,1))
        print("Eye displacement as a fraction of frame",jump)
        assert jump < .025
    # Scrub out of order to catch dependencies on the preceding frame.
    for offset in (239, LANDING, 0, 200, 210, 221, LANDING+5, 162, 171, 181):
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
        if offset in (LANDING,LANDING+5):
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
