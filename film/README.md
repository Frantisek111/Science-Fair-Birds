# Daybreak studies

These eight-second night illustrations follow a blue tit from a camera feeder to a Birdfy live view and a hand-written field log. The mark demonstrates the act of recording a visit. It makes no claim about an observation, count or winning hour. See [the storyboard](STORYBOARD.md).

| Study | Emphasis | Selected stills |
| --- | --- | --- |
| `impact` | Fast approach, toe contact, camera recoil | [Landing](review/impact.jpg) |
| `matchcut` | Follow the bird from the rail into the handset | [Live view](review/matchcut.jpg) |
| `ink` | A closer view of the pen pausing and depositing ink | [Field log](review/ink.jpg) |

Each sheet shows six landscape frames in reading order, then four portrait frames. The offsets below start at zero. The stills omit the private lettering.

| Study | Landscape offsets | Portrait offsets |
| --- | --- | --- |
| Impact | 0, 40, 56, 116, 162, 178 | 0, 56, 162, 221 |
| Matchcut | 0, 56, 95, 96, 178, 221 | 95, 96, 162, 178 |
| Ink | 135, 162, 178, 200, 209, 221 | 0, 56, 178, 221 |

Impact compresses the approach into 25 frames and kicks back at touchdown. Matchcut aligns the eye across the cut into the phone. Ink pushes closest to the nib and holds for four extra frames before writing.

The left hand starts releasing the case at offset 151. By 162 the fingers have cleared the underside. The case settles flat on the worktop at 171, with a gap to the notebook wire. Scrub **Phone grip** to adjust the release. **Handheld** and **Display tracking** must share the same transform so the live bird stays on the screen.

## Open and edit

Open a generated `.blend` file in Blender 5.1.2. The camera view starts on frame 57. Press Space to play frames 1–240 at 30 fps. Use rendered view to see depth of field, grain and lighting. Solid view is faster for scrubbing. No scripts, external textures or sound files are needed to play the keyed actions.

The outliner groups the puppet, camera, prop, woods and lights. Select **Flight path** for travel, **Breast** for body tilt or **Neck** for head motion. **Shoulder**, **Wrist**, individual primaries and **Tail pitch** have separate actions. Change a small range with proportional editing in the Graph Editor, or adjust the pose functions in `shots.py` and rebuild into a fresh folder. Rebuilding writes over the named output. Keep hand edits in a separate copy.

## Night lighting

The opening uses a warm side light across the bamboo grain and two cool sources along the roof and feathers. The sky emission varies with world height, leaving a band of teal between the ridges. On the desk, a small lamp grazes the fingers and a cool window reflection separates the handset from the dark wood. The phone and field log use warm ivory text and mint highlights. Check the lettering above the roof with the actual caption file only on the local PC.

## Rebuild on Windows

From the repository root in PowerShell, choose a fresh local output directory. Set `$blender` to the installed executable if needed.

```powershell
$blender = "$env:ProgramFiles/Blender Foundation/Blender 5.1/blender.exe"
$out = Join-Path ([Environment]::GetFolderPath('MyVideos')) 'Daybreak'
& $blender --background --factory-startup --python-exit-code 1 --python film/build.py -- --study matchcut --out $out
& $blender --background --factory-startup --python-exit-code 1 --python film/build.py -- --study matchcut --out $out --portrait
```

Substitute any study name from the table. The first command makes a 1920 × 1080 project. The second makes a separate 1080 × 1920 project with the suffix `-portrait`. The phone camera changes position, roll, lens and aim during the same action. Both use native geometry and Cycles. The relief on the phone uses the original keyed bird under a second transform at the camera cut. The phone display is an illustrated interpretation. No camera footage, network connection or application login is involved.

To bake editable type, add `--lyrics PATH` to the build command, passing a local JSON array of timed words. Each row has `text`, `startMs` and `endMs` relative to the eight-second clip. Omit the option for review sheets. Keep captions, captioned projects and exports outside the repository. The Windows builds use local system fonts when available.

## Inspect stills

```powershell
& $blender --background --factory-startup --python-exit-code 1 "$out/matchcut.blend" --python film/preview.py -- --frames 0 56 96 138 201 221 --width 960 --samples 6
```

The still renderer uses OptiX when available and falls back to CPU. It writes JPEGs beside the project. The width argument controls the longer edge in either orientation. Frame suffixes count from zero, matching `timing.py`. Add one for Blender. For each cut offset inspect both the preceding frame and the offset itself. The preview script scrubs the reopened timeline out of order and checks markers, toe contact and both ink strokes. Before saving, the camera pass projects each bird part into the frame at every offset in the landing and live shots. It widens the lens gradually within each shot to leave a 5.4% border around the silhouette.

For MotionMaxxing’s MP4 checks after the still review, use `--expect 8` with the study's offsets from `timing.events`. See [the installation note](MOTIONMAXXING.md) for the review process.
