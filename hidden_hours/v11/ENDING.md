# From the outstretched wing to the empty feeder

The close camera slides past the exposed side of the great tit. It opens out before launch, leaving room for the first two strokes. The long pan moves with the body while the focal plane follows the eye. Cutting to the empty feeder returns to the same part of the clearing seen in the opening. The last three lines stay in that clearing during a small inward arc.

## Pictures to inspect

All numbers are absolute pictures on the verified MapV2 edit, starting at zero. The first return picture has no earlier shutter key. Interpolating from the desk into the reversed pose would create an artificial spin.

| Camera | Pictures inclusive | What to check in a Windows study |
|---|---|---|
| departure, 105 mm f/14 | 2373–2660 | At 2373 and 2490 check the pupil, gaze direction, grip and empty tray slot. At 2579, 2582, 2585 and 2592 check the claws through release, both wing tips, lead room and pan. At 2620 and 2660 check the flight path through the planting. |
| titles, 64 mm f/13 | 2661–2879 | Compare the empty cabinet at 2661 with 2660. Inspect the roof, foreground branches, seed slot and the same two frost disturbances as the previous visits. Check the first line at 2677, question at 2694, credit at 2711, settled shapes at 2761, final phrase at 2810 and last picture at 2879. |

## Private studies on Windows

Use the [study setup](STAGE.md), the Windows film root and fresh output names. The examples create a single editable study, then a photograph from the same checkout.

```powershell
& $blender @base --kind titles --frame 2761 --component all --light day --weather veil --exposure -0.36 --samples 20 --width 1920 --shutter 0 --build-only --out Tests/Ending01/TitleBuild
if ($LASTEXITCODE) {throw 'Inspect the build log'}
$develop = (Resolve-Path 'hidden_hours\v11\develop.py').Path
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 -t 3 --python $develop -- --home $homeFilm --input Tests/Ending01/TitleBuild --out Tests/Ending01/Title2048 --maps 2048
if ($LASTEXITCODE) {throw 'Inspect the photograph and log'}
```

For a gesture study use `--kind departure --frame 2582`. To isolate the models use `--component grip` for departure or `--component product` for the empty feeder with neutral or rake light. Omit the outdoor controls. To inspect the background without any credit or lettering use `--kind titles --clean-ending` in a separate build.

The title camera places the owner's wording in three editable text objects under **Winter inscription**. Positions and spacing use the measured curves in the local Windows fonts. Each line rises through 1.2% of the gate across nineteen exposures, then stays fixed. The camera moves through an arc with a 15 cm change of radius. For the private vocal comparison include `--words` and use the [paired print procedure](TYPE-W01.md). Check the same page across 2660 and 2661, especially its spacing and sweep. A paired print excludes just the voice. **Both sides can contain the credit.** Keep these files on the owner's PC even when no words are sung.

Read `ending_survey` in the reopened study receipt. Coordinates start at bottom left. Positive distances are beyond the focal plane. On a private title study the projected bounds and 144 weighted rays per visible line show where to inspect actual ink against branches. The minimum vertical gap between adjacent projected outlines is 1.8% of the picture height. Check every letter against the finished photograph for contrast and legibility. The geometry probes cannot judge brightness, texture, reflections or motion blur. This procedure only prepares still studies for review.
