# Photographic inspection on Windows

The study builder makes one editable Blender project, reopens it with script execution disabled, checks its available maps and records a single 16-bit RGB PNG in a fresh version folder. Use the private Windows installation and the preserved MapV2 edit. The driver requires the new V11 builders, their [shared coordinate system](CONTRACT.md) and their verified local libraries. Keep the [archived material](WORKSTATION.md) out of every new image.

## First use

From the exact source checkout being checked, set the private film root and the installed Blender executable. Choose a new Tests folder each time. The examples below use PowerShell. No user preferences are saved. No projects are overwritten.

```powershell
$homeFilm = Join-Path $env:USERPROFILE 'Videos\The Hidden Hours'
$blender = 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe'
$tool = (Resolve-Path 'hidden_hours\v11\stage.py').Path
$base = @('--background','--factory-startup','--disable-autoexec',
          '--python-exit-code','1','--python',$tool,'--','--home',$homeFilm)
& $blender @base --kind product --component product --light neutral --out Tests/Product01 --width 1280 --samples 12 --sharp
if ($LASTEXITCODE) {throw 'Inspect the Blender output before continuing'}
```

Look at the generated 000243.png, then change just the light to `rake` in a fresh folder. Compare edge highlights and fibre direction with [the matched views](refs/BAMBOO.md). Check the centre panel, grain scale, panel edges, seed volume and optical stack. Under the same lighting compare a black and natural board. The actual garden supplies reflections for the integrated test. For a frontal inspection override the physical setup with `--camera -1.78 0 .135 .105 0 .135 .105 0 .05 69 14`. The eleven values are position, aim, focus, focal length in mm and f-number. All three points are in metres.

## Building the six studies

| Kind | Component | Required work |
|---|---|---|
| garden, product | all | New feeder and environment. Use land alone to inspect planting. |
| portrait, feet, flight, capture | all | Garden, feeder, original bird, facial and toe rig, body and flight plumage. |
| portrait, feet, flight | body, bird or grip | Anatomy, dressed character, or dressed character with product. Select neutral or rake light. |
| phone, desk | all | New clean capture, devices, room and anatomical hands. Select desk to isolate the room without hands. |
| phone, desk | hands | Only the anatomical hands, sleeves, camera and inspection lights. Omit the capture. Choose neutral or rake. |

With full assets, start with the actual HDRI using `--light sky`. Compare the same camera at `--light day`, which aligns a broad directional source with the sky break and adds a soft snow reflection. Inspect the base of the feeder, cheek and eyelid response to directional light. The indoor day setup uses a soft window and a lower warm practical. Use `--sharp` for the diagnostic pass only. Verify contacts on the undenoised image at the same camera and resolution using `--no-denoise`. Test shadow alignment under a second key. Do not use any of the diagnostic views as a presentation image.

```powershell
& $blender @base --kind portrait --out Tests/Portrait01 --width 1920 --samples 24 --light day
if ($LASTEXITCODE) {throw 'Inspect the character and asset log'}
& $blender @base --kind feet --out Tests/Feet01 --width 1920 --samples 24 --light day
if ($LASTEXITCODE) {throw 'Check the perch and toe surfaces'}
```

For an interior with the room or devices, produce `--kind capture` at picture 1068 in the actual set. Verify that the great tit is on the rail and that there are no words in the sensor view. Pass the approved V11 photograph to both cameras.

```powershell
$picture = Join-Path $homeFilm 'Film\V11\Tests\Capture01\001068.png'
& $blender @base --kind phone --capture $picture --out Tests/Phone01 --width 1920 --samples 24
if ($LASTEXITCODE) {throw 'Check the hand and notification'}
```

## Inspecting the hands alone

Use the [inspected Studio hand](HAND-INTAKE.md) and the PowerShell variables under First use. Run the approved checks one at a time in fresh folders. The hands follow the original MapV2 targets in empty space. The isolated study loads no device, room, display or sensor picture. Begin with a save and reload of the tap. Inspect the console and private receipt before rendering.

```powershell
$hands = @('--component','hands','--sharp','--width','1920','--samples','24')
& $blender @base @hands --kind phone --frame 1214 --light neutral --out Tests/HandsCheck01 --build-only
if ($LASTEXITCODE) {throw 'Inspect the hand build and saved measurements'}
```

In `study.json`, `hand_surfaces` gives the centre picture and available handles keyed by absolute picture number. The builder compares these **pre-save** measurements to the stored values after reopening. It does not recompute the skin on reload. Inspect each `review` list, named part, gap, target error and lateral offset in millimetres. See [the fitting notes](HUMAN.md) for tolerances. An isolated study checks analytical surfaces. Repeat the comparison against the real devices in the integrated study.

The open pair requires an explicit camera. This oblique overhead view aims for both wrists, cuffs and fingertip ends in the 36 mm horizontal gate. For the palm side use the same setup with eye Z set to `-1.213` and a new folder. Inspect the webbing, mirror direction, nails, knuckles and cuff junction. An open pair records `open_palms` and its camera override without contact measurements.

```powershell
& $blender @base @hands --kind desk --frame 1396 --light neutral --open-palms --out Tests/HandsOpen01 --camera 0 -0.235 1.335 0 0 0.061 0 0 0.061 60 14
if ($LASTEXITCODE) {throw 'Inspect the open hands and framing'}
```

Keep the original 75 mm phone and 60 mm desk lenses for these four clean comparisons. Check left support and right hover at 1212, glass contact at 1214, Enter pressure at 1382 and the relaxed hand at 1396. Compare another light from the same camera by changing `neutral` to `rake` in a fresh folder.

```powershell
& $blender @base @hands --kind phone --frame 1212 --light neutral --out Tests/HandsHover01
if ($LASTEXITCODE) {throw 'Inspect the approach'}
& $blender @base @hands --kind phone --frame 1214 --light neutral --out Tests/HandsTap01
if ($LASTEXITCODE) {throw 'Inspect the tap'}
& $blender @base @hands --kind desk --frame 1382 --light neutral --out Tests/HandsEnter01
if ($LASTEXITCODE) {throw 'Inspect the stroke'}
& $blender @base @hands --kind desk --frame 1396 --light neutral --out Tests/HandsRelease01
if ($LASTEXITCODE) {throw 'Inspect the release'}
```

For a 100 mm profile of the loaded pad, repeat the 1214 command with `--camera -0.580 -0.157 0.217 -0.1845 -0.0975 0.198 -0.1845 -0.0975 0.198 100 18`. For Enter at 1382 use `--camera -0.215 0.010 0.052 0.1564 0.050 0.0113 0.1564 0.050 0.0113 100 18`. Give each its own output folder. Inspect nail clearance, flesh compression and the neighbouring fingers.

## Acceptance on the actual device

Use `--frame` to check the neighbouring pose. The project keeps one handle on either side of the chosen picture. Keep the initial shutter at zero for still texture and contact checks. Compare physical motion with a short exposure such as `--shutter 0.18`. Camera f-numbers are on the real metre scale. The full gate is 3840 × 1608. Measure true costs before setting a presentation sample count. Use `--build-only` for a save and reload check without the still.

Each study directory contains a project and study.json with the actual Cycles device, settings, source hashes, MapV2 digest, object and mesh counts, local map sizes, camera, timing, project digest and image digest when rendered. Retain the console log and GPU memory observations beside the study. A receipt proves file and recipe identity. Compare rendered details against the photographs in [refs](refs) before judging quality. These are clean studies. Compare matching spatial words privately on the PC. The film, original music, cue text and source assets stay local. Keep the full sequence paused through the six stills, the ten-second proof and the owner's review.
