"""Build a self-contained, scrubbable Daybreak study in Blender 5.1."""
import argparse
from pathlib import Path
import sys
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
import bird
import plumage
import feeder
import world
import grove
import desk
import surfaces
import liveview
import shots
from timing import ACCENT, CUTS, FPS, FRAMES, edit


def build(study,out,portrait,caption_path,model_path=None):
    is_robin = study == "robin"
    if is_robin and (not model_path or not model_path.is_file()):
        raise ValueError("The robin study needs the supplied local bird model via --model")
    if model_path and not is_robin:
        raise ValueError("Use --study robin to render the supplied model")
    motion = edit(study)
    out.mkdir(exist_ok=True,parents=True)
    s = bpy.context.scene
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    s.frame_start, s.frame_end = 1, FRAMES
    s.render.fps = FPS
    s.render.resolution_x, s.render.resolution_y = (1080,1920) if portrait else (1920,1080)
    s.render.engine = "CYCLES"
    s.cycles.samples = 12
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 3
    s.cycles.device = 'GPU'
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.render.filepath = "//frames/"+study+"_"
    if is_robin:
        import robin
        actor = robin.make(model_path.resolve())
    else:
        actor = bird.make()
        plumage.detail(actor, close=motion == "capture")
        if motion == "capture":
            import flight_detail
            flight_detail.detail(actor)
    prop = world.feeder()
    feeder.make()
    world.woods()
    grove.detail()
    interior = desk.make("Eurasian robin" if is_robin else "Blue tit")
    surfaces.detail(interior)
    liveview.detail(interior.phone, robin=is_robin)
    shots.bake(motion,actor,prop,interior,world.studio())
    shots.frame_bird(s,motion)
    if caption_path:
        import lyrics
        lyrics.bake(s,motion,caption_path)
    s.frame_set(ACCENT + 1)
    if portrait:
        study += "-portrait"
        s.render.filepath = "//frames/"+study+"_"
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = 'CAMERA'
                area.spaces.active.overlay.show_overlays = False
                area.spaces.active.shading.color_type = 'MATERIAL'
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(study+".blend")),compress=True)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--study",choices=CUTS,required=True)
    parser.add_argument("--lyrics",type=Path)
    parser.add_argument("--model",type=Path,help="Local Eurasian robin model for the robin study")
    parser.add_argument("--portrait",action="store_true")
    parser.add_argument("--out",type=Path,required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    build(args.study,args.out.resolve(),args.portrait,args.lyrics,args.model)
