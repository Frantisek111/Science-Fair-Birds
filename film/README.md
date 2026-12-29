# Daybreak studies

These six-second illustrations follow a blue tit to the feeder. They leave the prediction open. See [the storyboard](STORYBOARD.md) and [the motion and review guide](MOTIONMAXXING.md).

| Study | Action at Blender frame 113 | Contact sheet |
| --- | --- | --- |
| `wingbeat` | Brake above the wooden rail | [Landing](review/wingbeat.jpg) |
| `clockwork` | Cross the face of the dial | [Crossing](review/clockwork.jpg) |
| `seedfall` | Close the bill around the striped seed | [Catch](review/seedfall.jpg) |

## Open and edit

Open a generated `.blend` file in Blender 5.1.2. The camera view starts on frame 113. Press Space to play frames 1–180 at 30 fps. Use rendered view to see depth of field, grain and lighting. Solid view is faster for scrubbing. No scripts, external textures or sound files are needed to play the keyed actions.

The outliner groups the puppet, camera, prop, woods and lights. Select **Flight path** for travel, **Breast** for body tilt or **Neck** for head motion. **Shoulder**, **Wrist**, individual primaries and **Tail pitch** have separate actions. Change a small range with proportional editing in the Graph Editor, or adjust the pose functions in `shots.py` and rebuild into a fresh folder. Rebuilding writes over the named output. Keep hand edits in a separate copy.

## Rebuild on Windows

From the repository root in PowerShell, choose a fresh local output directory. Set `$blender` to the installed executable if needed.

```powershell
$blender = "$env:ProgramFiles/Blender Foundation/Blender 5.1/blender.exe"
$out = Join-Path ([Environment]::GetFolderPath('MyVideos')) 'Daybreak'
& $blender --background --factory-startup --python-exit-code 1 --python film/build.py -- --study clockwork --out $out
& $blender --background --factory-startup --python-exit-code 1 --python film/build.py -- --study clockwork --out $out --portrait
```

Substitute any study name from the table. The first command makes a 1920 × 1080 project. The second makes a separate 1080 × 1920 project with the suffix `-portrait`. The phone camera changes position, roll, lens and aim during the same action. Both use native geometry and Cycles.

## Inspect stills

```powershell
& $blender --background --factory-startup --python-exit-code 1 "$out/clockwork.blend" --python film/preview.py -- --frames 0 55 112 165 --width 960 --samples 6
```

The still renderer uses OptiX when available and falls back to CPU. It writes JPEGs beside the project. The width argument controls the longer edge in either orientation. Frame suffixes count from zero, matching `timing.py`. Add one for Blender. For each cut offset inspect both the preceding frame and the offset itself. MotionMaxxing’s MP4 checks apply after the still review.
