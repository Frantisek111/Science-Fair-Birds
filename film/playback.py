"""Make a private, editable Blender copy with its approved preview soundtrack."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from timing import CUTS, FPS, FRAMES, landing, markers


def check_scene(scene, study):
    if (scene.frame_start, scene.frame_end, scene.render.fps, scene.render.fps_base) != (
            1, FRAMES, FPS, 1):
        raise ValueError("Unexpected duration or frame rate")
    if sorted(m.frame - 1 for m in scene.timeline_markers) != markers(study):
        raise ValueError("This camera has a different edit")
    if (not scene.camera or not scene.camera.animation_data
            or "09 | Lyrics" not in scene.collection.children):
        raise ValueError("Open a saved camera project with the checked local words")
    scene.frame_set(landing(study) + 1)
    if study == "robin":
        import robin
        robin.check_contact(scene)
    elif any(abs(scene.objects[n].matrix_world.translation.z) > .0001
             for n in ("Ankle", "Ankle.001")):
        raise ValueError("Check toe contact before preparing the review copy")
    scene.frame_set(1)


def add_mix(scene, movie, clip):
    # Decode the screened mix once. This preserves the fades and avoids an
    # extra MP3 seek or a difference in how players handle the AAC priming.
    subprocess.run([
        "ffmpeg", "-nostdin", "-v", "error", "-n", "-i", str(movie),
        "-map", "0:a:0", "-map_metadata", "-1", "-t", str(FRAMES / FPS),
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(clip),
    ], check=True)
    with wave.open(str(clip), "rb") as sound:
        if sound.getnframes() * FPS != FRAMES * sound.getframerate():
            raise ValueError("The preview does not have eight full seconds of sound")
    editor = scene.sequence_editor_create()
    strip = editor.strips.new_sound("Review mix", str(clip), 1, 1)
    strip.show_waveform = True
    strip.sound.pack()
    scene.sync_mode = "AUDIO_SYNC"
    scene.use_audio_scrub = True
    # Keep F12 on the actual 3D camera even with a sound strip on the timeline.
    scene.render.use_sequencer = False
    return clip.stat().st_size


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--movies", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    source = Path(bpy.data.filepath)
    study = source.stem.removesuffix("-portrait")
    if os.name != "nt" or not source.is_file() or source.suffix != ".blend" or study not in CUTS:
        parser.error("Open a Daybreak camera project on the Windows PC")
    scene = bpy.context.scene
    if scene.sequence_editor and len(scene.sequence_editor.strips):
        parser.error("This project already has a sequence. Choose the original camera study")
    movie = args.movies.resolve() / (source.stem + ".mp4")
    target = args.out.resolve() / source.name
    if not movie.is_file() or target.exists() or target.is_relative_to(movie.parent):
        parser.error("Choose the matching movie and a new copy outside the movie directory")
    if (scene.render.resolution_y > scene.render.resolution_x) != source.stem.endswith("-portrait"):
        parser.error("The filename and camera format disagree")
    check_scene(scene, study)
    if study == "robin":
        import robin_credit
        credit_name = robin_credit.attach()
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as work:
        folder = Path(work)
        # Keep the temporary .blend beside the destination so even relative
        # font paths are valid after the final rename.
        staged = target.with_name(folder.name + "-" + source.name)
        if staged.exists():
            raise FileExistsError("Choose a fresh output directory")
        clip = folder / (source.stem + "-mix.wav")
        size = add_mix(scene, movie, clip)
        if "FINISHED" not in bpy.ops.wm.save_as_mainfile(
                filepath=str(staged), copy=True, compress=True):
            raise RuntimeError("Could not save the review copy")
        clip.unlink()
        # Reopen without the temporary WAV so missing packing cannot go unnoticed.
        if "FINISHED" not in bpy.ops.wm.open_mainfile(
                filepath=str(staged), load_ui=False, use_scripts=False):
            raise RuntimeError("Could not reopen the review copy")
        scene = bpy.context.scene
        check_scene(scene, study)
        if study == "robin":
            credit = bpy.data.texts.get(credit_name)
            if credit is None or credit.as_string().strip() != robin_credit.CREDIT:
                raise ValueError("The robin attribution did not survive reopening")
        strip, = scene.sequence_editor.strips
        if (strip.type != "SOUND" or not strip.sound.packed_file
                or strip.sound.packed_file.size != size or strip.mute
                or (strip.frame_final_start, strip.frame_final_duration) != (1, FRAMES)):
            raise ValueError("The saved project needs an intact, unmuted review mix")
        # Windows rename fails safely if another process made the target file.
        staged.rename(target)
    print("Reopened with packed review mix and confirmed landing", target.name, flush=True)


if __name__ == "__main__":
    main()
