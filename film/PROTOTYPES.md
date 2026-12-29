# Screen the night studies

The six eight-second studies share a landing. It is at **1.867 seconds** in each movie and **frame 57** in the Blender projects. Compare the weight of the landing in **Impact**, the transition into the handset in **Matchcut** and the pen stroke in **Ink**. Each has its own landscape and portrait camera.

Play a first pass at normal speed. Then pause before and after the toes touch down. Check whether the eye, folded wing and fine feathers still read against the night trees. Check the first words behind the feeder and watch the same bird turn on the phone. Follow the nib as it touches the empty cell.

To give tuning notes, include the cut, the shape of the screen and one thing to change or keep. For example, “Impact on the phone. Keep the wide wing pose but hold the landing a little longer.” The final render waits for the choice and any changes.

## Recreate an individual preview

Use the [Windows Blender projects](README.md) made with local captions. Keep them and the recording on the owner's PC. The following PowerShell example runs from the project checkout with the installed Blender 5.1, the NVIDIA OptiX device and FFmpeg on the current shell's path.

```powershell
$blender = "$env:ProgramFiles/Blender Foundation/Blender 5.1/blender.exe"
$projects = Read-Host 'Folder with the approved .blend files'
$music = Read-Host 'Original local recording'
$work = Read-Host 'Private folder for intermediate frames'
$movies = Read-Host 'Fresh folder for the six review movies'
$study = 'matchcut'
& $blender --background --factory-startup --disable-autoexec (Join-Path $projects "$study.blend") --python-exit-code 1 --python film/prototype.py -- --music "$music" --work "$work" --out "$movies" --start 4.000
```

Use one of `impact`, `matchcut`, `ink`, `impact-portrait`, `matchcut-portrait` or `ink-portrait` as the study. Run one project at a time. The script reads the saved project, keeps its keys and aspect ratio, and renders 1280 × 720 or 720 × 1280 PNGs. Its working settings never overwrite the Blender project. The [Cycles shutter](https://docs.blender.org/manual/en/latest/render/cycles/render_settings/motion_blur.html) opens for 0.28 frames during motion. Contact and both sides of each cut remain sharp so a camera jump between sets cannot streak across the picture.

If interrupted, repeat the same command. Completed frames are reused only when the project, export script and sample count match. For a new mix, choose a new movie folder. The same picture frames can be reused. FFmpeg takes eight seconds from the original recording, makes short edge fades and writes H.264 with AAC. The initial gain is −2.5 dB. Inspect true peak and listen before accepting the mix. Changing the music start also requires new relative lyric timings in the projects.

After all six movies finish, run the [screening checks](MOTIONMAXXING.md) and open the [local comparison timeline](remotion/README.md). Keep the original song, captions and intermediate frames out of the media directory.

## Scrub the music in Blender

The private listening copies start on frame **1**. Open a copy, press Space in the 3D viewport and drag the timeline to hear the sound at the playhead. For a clear view of contact, type **57** in the current frame field. The [sound strip](https://docs.blender.org/manual/en/5.0/video_editing/edit/montage/strips/sound.html) sits on channel 1 in the Video Sequencer. Mute it there to study the animation in silence. Playback follows the audio and can skip viewport frames on a busy PC. Use the screened MP4 for a smooth preview of the full lighting and motion.

To make a listening copy after screening, use the same Windows shell and paths as above. Use a fresh folder outside the movie directory. Each study takes its own eight-second mix from the corresponding local MP4, so the short fades and level match the screening. The [Blender sound packer](https://github.com/blender/blender/blob/v5.1.2/source/blender/makesrna/intern/rna_sound_api.cc) stores that sound inside the new project. Keep the copies private.

```powershell
$listening = Read-Host 'New folder for the private listening copies'
foreach ($study in 'impact','impact-portrait','matchcut','matchcut-portrait','ink','ink-portrait') {
    & $blender --background --factory-startup --disable-autoexec (Join-Path $projects "$study.blend") --python-exit-code 1 --python film/playback.py -- --movies "$movies" --out "$listening"
    if ($LASTEXITCODE -ne 0) { throw "Check the listening copy for $study" }
}
```

The helper reopens each copy after removing its temporary WAV, checks the packed strip and landing, and leaves the original camera projects untouched. It refuses to overwrite an existing listening copy. To redo one study, use the single Blender command in the loop with that study's name and a fresh destination.
