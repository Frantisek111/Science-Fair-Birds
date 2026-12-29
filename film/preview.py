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
    # Scrub out of order to catch dependencies on the preceding frame.
    for offset in (239, LANDING, 0, 200, 210, 221, LANDING+5):
        s.frame_set(offset+1)
        if offset in (LANDING,LANDING+5):
            for name in ("Ankle","Ankle.001"):
                assert abs(s.objects[name].matrix_world.translation.z)<.0001
        if offset>=200:
            ink = [o.data.bevel_factor_end for o in s.objects
                   if o.type=="CURVE" and o.name.partition(".")[0]=="Ink"]
            assert len(ink)==2 and (offset!=200 or sum(ink)==0)
            assert offset<221 or sum(ink)==2
    print("Edit, toe contact and writing checks passed",project.stem)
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
