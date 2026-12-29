# MotionMaxxing for Daybreak

We use Tejas Makwana's [MotionMaxxing](https://github.com/Tejashmakwana/motionmaxxing/tree/8c8ec0f2a6f6c9a0da15cd24f7b1298ab298368c) for shot design, timing and MP4 review. Blender owns the geometry, lights, camera and editable keys. The original skill is Apache-2.0. Its `NOTICE` lists separate licenses for bundled components.

## Reproduce the install

In PowerShell with the default Codex home, run this once if the destination is absent. Keep existing copies intact.

```powershell
$skills = Join-Path $HOME '.codex/skills'
python "$skills/.system/skill-installer/scripts/install-skill-from-github.py" --repo Tejashmakwana/motionmaxxing --ref 8c8ec0f2a6f6c9a0da15cd24f7b1298ab298368c --path . --name motionmaxxing --method download
```

## Stage an eight-second study

At 30 fps, plan 240 frames. Follow the [storyboard](STORYBOARD.md) from the empty bamboo feeder to the mark on the page. Contact falls on export offset 56, Blender frame 57, in A–C. In [Capture](CAPTURE.md) the glint peaks on this frame, and the feet land at offset 84, Blender frame 85. Follow the outermost tail and wing feathers through the braking action. Check the entire bird at the edges of both the horizontal and vertical views. On the night set, compare the light lettering against the canopy and keep the eye catchlight visible through the turn.

Use the measured curves from `runtime/motion.js` for camera moves. For elapsed fraction `t` clamped to [0, 1], settle a 12-frame reframe with `softLand = (1 - exp(-3.41*t)) / (1 - exp(-3.41))`. Accelerate into a cut with `accelExit = t**2.6`. Sample directly at each frame to preserve the same pose when scrubbing. Time wing joints and foot contact separately.

## Screen the local previews

Use the editor's Windows Python 3.11 with NumPy. Make FFmpeg and ffprobe available in the current shell. From the checkout root, choose the [movie folder](remotion/README.md), the original recording and a separate private folder for review. Keep these out of the web project. Run only the check for the new export. The commands below cover the robin pair, the earlier blue tit Capture pair and the original six movies in that order.

```powershell
$movies = Read-Host 'Folder with the local MP4s'
$source = Read-Host 'Path to your original recording'
$proof = Read-Host 'Separate folder for the review sheets'
py -3.11 -X utf8 film/screen.py "$movies" "$source" --out "$proof" --start 4.000 --study robin
py -3.11 -X utf8 film/screen.py "$movies" "$source" --out "$proof" --start 4.000 --study capture
py -3.11 -X utf8 film/screen.py "$movies" "$source" --out "$proof" --start 4.000
```

The helper checks the dimensions, frame count, frame rate, duration and stream formats. It measures the music offset by comparing the audio decoded from each MP4 with the eight seconds beginning at the given start. A positive offset means the movie sound is late. For these straight cuts with short edge fades, review a delay over half a frame or a correlation below 0.90. A remix or a new song section needs a fresh reference.

For each movie that passes these checks, the helper calls the installed `scripts/look.py` with `--expect 8 --expect-audio --frames 24 --strict`. Its `--events` file comes directly from `timing.events(study)`, so a quick change of lens is distinguishable from a cut. Each movie gets its own folder.

## Judge the pictures

Before encoding, compare the eye on offsets 95 and 96 in Matchcut and 111 and 112 in both Capture films. Check the recoil at 56–59 in Impact. In Robin and Capture look for continuous wing motion through 56–76, toes above the rail at 56 and a clear landing at 84. At the glint make sure the near wing leaves the orange face in view. Across all cuts, watch the left fingertips move free of the case at 162 and the contact shadow settle at 171. At 178 the phone should lie still to the left of the wire. Inspect the blank cell at 200, the bend at 209 and the complete stroke at 221 in Ink. Check the heading, species name and both column labels in both formats.

Read `gates.json` for playback, motion and duration (G0), runs of more than three flat frames (G2), and the ending (G3). Allow at most 60 frames for the last shot and 42 for an unchanged hold. Check the loudness, especially the true peak, and listen for audible edge clicks.

Inspect `sheet.jpg`, the cut strips and real-time playback for readable action (G1) and a single focal subject (G4). Can you follow the same bird from the garden to the phone? Can you read Birdfy and see the nib make contact before the mark appears? Check for clipped words, reflected faces and stray overlays by eye. HTML lint (G5) cannot evaluate Blender output.

For the earlier blue tit, see the [original screening report for A–C](NOTE.md) and the [Capture screening report](CAPTURE-REVIEW.md). Use the [local comparison grids](remotion/README.md) to choose an edit and record timing changes before the final render.
