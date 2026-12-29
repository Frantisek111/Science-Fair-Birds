# Screen the night studies

Start with **Robin**. The four eight-second edits share a musical accent at **1.867 seconds**, Blender **frame 57**. In [Robin and Capture](CAPTURE.md) the feeder catches the bird in midair at this moment. The bird slows, spreading its feathers before landing on frame **85**. In the first three studies the toes already touch down on frame **57**. Compare the weight of the landing in **Impact**, the transition into the handset in **Matchcut** and the pen stroke in **Ink**. Each has its own landscape and portrait camera.

Open [the individual clips or paired views](remotion/README.md) on the review PC. Play a first pass at normal speed. Then pause before and after the toes touch down. Check whether the eye, folded wing and fine feathers still read against the night trees. Check the first words behind the feeder and watch the same bird turn on the phone. Follow the nib as it touches the empty cell.

To give tuning notes, include the cut, the shape of the screen and one thing to change or keep. For example, “Impact on the phone. Keep the wide wing pose but hold the landing a little longer.” The final render waits for the choice and any changes.

## Recreate an individual preview

Use the [Windows Blender projects](README.md) made with local captions. Keep them and the recording on the owner's PC. The following PowerShell example runs from the project checkout with the installed Blender 5.1, the NVIDIA OptiX device and FFmpeg on the current shell's path.

```powershell
$blender = "$env:ProgramFiles/Blender Foundation/Blender 5.1/blender.exe"
$projects = Read-Host 'Folder with the approved captioned camera for this edit'
$music = Read-Host 'Original local recording'
$work = Read-Host 'Private folder for intermediate frames'
$movies = Read-Host 'Private folder for the review movies'
$study = 'robin'
& $blender --background --factory-startup --disable-autoexec (Join-Path $projects "$study.blend") --python-exit-code 1 --python film/prototype.py -- --music "$music" --work "$work" --out "$movies" --start 4.000
```

Choose `robin`, `impact`, `matchcut`, `ink` or `capture`. Add `-portrait` for the vertical camera. Run one project at a time. The script reads the saved project, keeps its keys and aspect ratio, and renders 1280 × 720 or 720 × 1280 PNGs. Its working settings never overwrite the Blender project. The [Cycles shutter](https://docs.blender.org/manual/en/latest/render/cycles/render_settings/motion_blur.html) opens for 0.28 frames during motion and shortens to 0.13 in the slow passage. Contact, the musical accent and both sides of each cut remain sharp so a camera jump between sets cannot streak across the picture.

If interrupted, repeat the same command. Completed frames are reused only when the project, export script and sample count match. For a new mix, choose a new movie folder. The same picture frames can be reused. FFmpeg takes eight seconds from the original recording, makes short edge fades and writes H.264 with AAC. The initial gain is −2.5 dB. Inspect true peak and listen before accepting the mix. Changing the music start also requires new relative lyric timings in the projects.

Run the [screening checks](MOTIONMAXXING.md) with `--study robin` to check just the two robin movies. Open the [local comparison timeline](remotion/README.md) once the ten movies are together. Keep the original song, captions, model, textures and intermediate frames out of the media directory.

## Scrub the music in Blender

The private listening copies start on frame **1**. Open a copy, press Space in the 3D viewport and drag the timeline to hear the sound at the playhead. For contact, type **85** in Robin or Capture, or **57** in the other studies. The [sound strip](https://docs.blender.org/manual/en/5.0/video_editing/edit/montage/strips/sound.html) sits on channel 1 in the Video Sequencer. Mute it there to study the animation in silence. Playback follows the audio and can skip viewport frames on a busy PC. Use the screened MP4 for a smooth preview of the full lighting and motion.

Use **Videos → Daybreak → Listening** on the PC. To make a fresh set, use the same Windows shell, `$blender` and `$movies` as above. Select the matching captioned robin projects, the original `Private` camera folder for A–C and `CaptureV3/Private` for D. Choose a new output folder outside the movie directory. Each study takes its own eight-second mix from the matching MP4, so the fades and level match the screening. The [Blender sound packer](https://github.com/blender/blender/blob/v5.1.2/source/blender/makesrna/intern/rna_sound_api.cc) stores that sound inside the new project. Keep the copies private.

```powershell
$originals = Read-Host 'Captioned camera folder for Impact, Matchcut and Ink'
$capture = Read-Host 'Revised captioned camera folder for Capture'
$robin = Read-Host 'Approved captioned camera folder for Robin'
$listening = Read-Host 'New folder for the private listening copies'
foreach ($study in 'robin','robin-portrait','capture','capture-portrait','impact','impact-portrait','matchcut','matchcut-portrait','ink','ink-portrait') {
    $folder = if ($study -like 'robin*') { $robin } elseif ($study -like 'capture*') { $capture } else { $originals }
    $camera = Join-Path $folder "$study.blend"
    if (-not (Test-Path -LiteralPath $camera -PathType Leaf)) { throw "Missing camera for $study" }
    & $blender --background --factory-startup --disable-autoexec $camera --python-exit-code 1 --python film/playback.py -- --movies "$movies" --out "$listening"
    if ($LASTEXITCODE -ne 0) { throw "Check the listening copy for $study" }
}
```

The helper reopens each copy after removing its temporary WAV, checks the packed strip and landing, and leaves the original camera projects untouched. It refuses to overwrite an existing listening copy. To redo one study, use the single Blender command in the loop with that study's name and a fresh destination.
