# Daybreak · From feeder to field log

How does a bird landing on a feeder become a mark on a page? Follow one blue tit from the bamboo perch into Birdfy and onto a student's field log. This is a demonstration of the recording method. The [storyboard](STORYBOARD.md) explains how it connects to the science fair question about the busiest hour at the feeder.

## Pick an edit

Start with **D · Capture**. Watch the flight slow down at the glint in the feeder lens. Compare the same moment in B, where the bird is already on the perch. Each preview runs eight seconds. Play the MP4s on the Windows PC or open [the comparison timeline](remotion/README.md) to scrub all four together.

[![Capture flight sheet, from the empty feeder through the glint and landing to the phone and field notes](review/capture.jpg)](review/capture.jpg)

[![Capture close-up of the blue tit opening its wing above the perch](review/capture-wing.jpg)](review/capture-wing.jpg)

**[Play the earlier blue tit comparison](review/capture.gif)** · Silent Capture study, eight seconds, 384 × 216 at 15 fps. Watch the toes reach for the bamboo as the camera passes the wing. After the eye match, follow the hand as it lets go of the phone.

See the [Capture screening notes](CAPTURE-REVIEW.md) for the full-speed timing checks. On the review PC, [open the local viewer](PRODUCT-LAUNCH.md) to compare the four edits or [play an editable Blender copy](PLAYBACK.md) to hear its mix while scrubbing.

| Study | What to watch | Preview files on the PC |
| --- | --- | --- |
| [A · Impact](review/impact.jpg) | The bird brakes, its toes grip the rail and the seeds jump. | `impact.mp4` · `impact-portrait.mp4` |
| [B · Matchcut](review/matchcut.jpg) | The bird’s eye stays in place as the garden becomes the live view. | `matchcut.mp4` · `matchcut-portrait.mp4` |
| [C · Ink](review/ink.jpg) | The nib pauses at the blank cell for four extra frames before the first stroke. | `ink.mp4` · `ink-portrait.mp4` |
| [D · Capture](CAPTURE.md) | The camera moves past the opening wing while the bird slows in midair. | `capture.mp4` · `capture-portrait.mp4` |

![Matchcut, from the bamboo feeder at night to the phone and the checked Blue tit row. The lower strip shows the separate portrait framing.](review/matchcut.jpg)

The shared stills and silent GIF omit the lyrics. Keep all captions, music, preview movies and listening projects on the owner's PC. To request a change, name the edit, screen shape, moment and change. For example, “B in portrait. Keep the eye match and hold the phone still a little longer.”

## Find a moment in Blender

Open the corresponding [listening copy](PROTOTYPES.md#scrub-the-music-in-blender) in Blender 5.1.2. It starts at frame 1. Press Space in the 3D viewport to play. The silent camera originals open on frame 57. Use solid view for fast scrubbing and rendered view to check the light on the feathers and bamboo.

| Blender frame | Action |
| --- | --- |
| 1 | Empty feeder, first words behind the roof in captioned projects |
| 57 | The lens catches the bird in D. The toes meet the perch in A, B and C. |
| 57 → 77 | In D the wing opens at 16% speed while the camera moves around the bird. |
| 85 | The bird lands in D. |
| 96 → 97 | Last outdoor frame and first phone frame in Matchcut |
| 112 → 113 | The same eye transition in Capture |
| 152 → 172 | The hand releases the phone and the case settles beside the notebook |
| 202 | The nib reaches the paper. Ink holds here through frame 206. |
| 222 | The checkmark is complete |

## Inspect the proof sheets

The [Capture guide](CAPTURE.md) gives the best moments for inspecting the flight feathers and feet. Each of the original sheets below shows six landscape frames in reading order, then four portrait frames. These offsets use the editor's count from zero. Add one for Blender.

| Study | Landscape offsets | Portrait offsets |
| --- | --- | --- |
| Impact | 0, 40, 56, 116, 162, 178 | 0, 56, 162, 221 |
| Matchcut | 0, 56, 95, 96, 178, 221 | 95, 96, 162, 178 |
| Ink | 135, 162, 178, 200, 209, 221 | 0, 56, 178, 221 |

## Adjust the action

The left hand starts releasing the case at offset 151. By 162 the fingers have cleared the underside. The case settles flat on the worktop at 171, with a gap to the notebook wire. Scrub **Phone grip** to adjust the release. **Handheld** and **Display tracking** must share the same transform so the live bird stays on the screen.

The outliner groups the puppet, camera, prop, woods and lights. Select **Flight path** for travel, **Breast** for body tilt or **Neck** for head motion. **Shoulder**, **Wrist**, individual primaries and **Tail pitch** have separate actions. Change a small range with proportional editing in the Graph Editor, or adjust the pose functions in `shots.py` and rebuild into a fresh folder. Rebuilding writes over the named output. Keep hand edits in a separate copy.

## Night lighting

The opening uses a warm side light across the bamboo grain and two cool sources along the roof and feathers. The sky emission varies with world height, leaving a band of teal between the ridges. On the desk, a small lamp grazes the fingers and a cool window reflection separates the handset from the dark wood. The phone and field log use warm ivory text and mint highlights. Check the lettering above the roof with the actual caption file only on the local PC.

## Rebuild on Windows

From the repository root in PowerShell, choose a fresh local output directory. Set `$blender` to the installed executable if needed.

```powershell
$blender = "$env:ProgramFiles/Blender Foundation/Blender 5.1/blender.exe"
$out = Join-Path ([Environment]::GetFolderPath('MyVideos')) ('Daybreak/Rebuild-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
if (Test-Path -LiteralPath $out) { throw 'Choose a new build folder' }
& $blender --background --factory-startup --python-exit-code 1 --python film/build.py -- --study matchcut --out $out
& $blender --background --factory-startup --python-exit-code 1 --python film/build.py -- --study matchcut --out $out --portrait
```

Use `capture`, `impact`, `matchcut` or `ink` after `--study`. The first command makes a 1920 × 1080 project. The second makes a separate 1080 × 1920 project with the suffix `-portrait`. The portrait camera changes position, roll, lens and aim during the same action. Both use native geometry and Cycles. The phone display uses the original keyed bird under a second transform at the camera cut. It is an illustrated interpretation. No camera footage, network connection or application login is involved.

To bake editable type, add `--lyrics PATH` to the build command, passing a local JSON array of timed words. Each row has `text`, `startMs` and `endMs` relative to the eight-second clip. Omit the option for review sheets. Keep captions, captioned projects and exports outside the repository. The Windows builds use local system fonts when available.

## Inspect stills

```powershell
& $blender --background --factory-startup --python-exit-code 1 "$out/matchcut.blend" --python film/preview.py -- --frames 0 56 96 138 201 221 --width 960 --samples 6
```

The still renderer uses OptiX when available and falls back to CPU. It writes JPEGs beside the project. The width argument controls the longer edge in either orientation. Frame suffixes count from zero, matching `timing.py`. Add one for Blender. For each cut offset inspect both the preceding frame and the offset itself. The preview script scrubs the reopened timeline out of order and checks markers, toe contact and both ink strokes. Before saving, the camera pass projects each bird part into the frame at every offset in the landing and live shots. It widens the lens gradually within each shot to leave a 5.4% border around the silhouette.

For MotionMaxxing’s MP4 checks after the still review, use `--expect 8` with the study's offsets from `timing.events`. See [the installation note](MOTIONMAXXING.md) for the review process.
