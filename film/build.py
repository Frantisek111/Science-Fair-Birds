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
from timing import ACCENT, CUTS, FPS, FRAMES


def build(study,out,portrait,caption_path):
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
    actor = bird.make()
    plumage.detail(actor, close=study == "capture")
    if study == "capture":
        import flight_detail
        flight_detail.detail(actor)
    prop = world.feeder()
    feeder.make()
    world.woods()
    grove.detail()
    interior = desk.make()
    surfaces.detail(interior)
    liveview.detail(interior.phone)
    shots.bake(study,actor,prop,interior,world.studio())
    shots.frame_bird(s,study)
    if caption_path:
        import lyrics
        lyrics.bake(s,study,caption_path)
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
    parser.add_argument("--portrait",action="store_true")
    parser.add_argument("--out",type=Path,required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    build(args.study,args.out.resolve(),args.portrait,args.lyrics)
