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

Use [the viewing notes](CONTRACT.md#six-photographs-to-review-together) alongside the new prints. Start with the garden. The [Ridge sky](RIDGE-W01.md) at 86° and the [individual fir shoots](FIR-BANK-W01.md) have been seen together at 100. Check the revised wood and snow there before carrying that light to the other cameras. Those combinations still need Windows inspection. Reuse an existing print when its source, assets and settings already match.

Keep the Windows memory guard active for both processes. Check the isolated checkout and revision, private Library, Blender 5.1.2, OptiX, disk and available memory. Run one process at a time. Start with at least 4096 MiB each of available RAM and free commit and at most 5500 MiB GPU memory in use. Stop below 1024 MiB free in either pool or above 8100 MiB GPU use. These commands supply the Blender arguments. The external guard is separate.

Set the four variables under **First use**. Skip its neutral test if it has already been checked. For the first clean comparisons use the same zero shutter, AgX −0.36 EV, hero detail and noise threshold 0.023. The 1920 × 804 prints at 20 samples and a 2048 map limit are for judging composition and deciding what to repair.

```powershell
$series = 'Tests/Selection01'
$study = @('--component','all','--light','day','--width','1920','--samples','20','--build-only')
$outdoor = @('--weather','ridge','--sun-bearing','86','--mist','0.006','--bank-needles')
$picture = Join-Path $homeFilm "Film/V11/$series/Sensor2048/001068.png"
$indoor = @('--room-return','corner','--room-window','soft','--capture',$picture)
```

| Study folder | Add to `@base @study` | Reopened lens and stop |
|---|---|---|
| Garden | `@outdoor --kind garden --frame 100` | 35 mm f/6.3 |
| Product | `@outdoor --kind product --frame 243 --opening-route dawn` | 76 mm f/16 |
| Portrait | `@outdoor --kind portrait --frame 411 --opening-route dawn` | 159 mm f/18 |
| Feet | `@outdoor --kind feet --frame 683 --angle grasp` | 100 mm f/22 |
| Sensor | `@outdoor --kind capture --frame 1068` | 13 mm f/9.5 |
| Phone | `@indoor --kind phone --frame 1212` | 75 mm f/12.5 |
| Desk | `@indoor --kind desk --frame 1396` | 56 mm f/14 |

For example, build the sensor only after checking the exterior. Use its own pair of fresh folders. Change the name and the arguments from the table together for another study.

```powershell
$name = 'Sensor'
& $blender @base @study @outdoor --kind capture --frame 1068 --out "$series/${name}Build"
if ($LASTEXITCODE) {throw 'Inspect the saved project and memory log'}
```

Inspect the reopened `study.json` and memory samples. When ready, use the same source in a fresh process.

```powershell
$develop = @('--background','--factory-startup','--disable-autoexec',
             '--python-exit-code','1','-t','3','--python','hidden_hours/v11/develop.py',
             '--','--home',$homeFilm,'--input',"$series/${name}Build")
& $blender @develop --out "$series/${name}2048" --maps 2048
if ($LASTEXITCODE) {throw 'Inspect the private log and original build receipt'}
```

Check the RGB16 image and the build and print receipts together. Verify the camera, clock, project, source and picture digests. Across the exteriors compare `winter_sky`, `daylight`, `fir_bank.layout_sha256` and shoot counts. Under Tests, omitting `--bank-needles` selects the older silhouette. Outdoor presentations with a garden and all five landing takes require the new shoots.

Before either interior, verify the clean 1068 image shows the bird on the rail and contains no words. Keep its receipt beside the PNG. Give both interiors this same file. Wherever the photograph is actually linked, match `display_capture.picture` and `display_capture.layout_sha256` to the sensor's `picture` and `fir_bank.layout_sha256`. Omit `--room-route` for both stills. In the [gesture sequence](GESTURE.md), 1396 is a 100 mm key close-up and the saved row gets its own view at 1431.

For the separate [private words and clean comparison](PLATES.md) at 683, retain the chosen exterior light and use the same 0.22 shutter for both prints from that build. Compare the clean photograph with its lettered partner. Reserve fresh Stills folders for selected photographs.

### Isolated comparisons

| Kind | Component | Required work |
|---|---|---|
| garden, product | all | New feeder and environment. Use land alone to inspect planting. |
| portrait, feet, flight, capture | all | Garden, feeder, original bird, facial and toe rig, body and flight plumage. |
| portrait, feet, flight | body, bird or grip | Anatomy, dressed character, or dressed character with product. Select neutral or rake light. |
| phone, desk | all | New clean capture, devices, room and anatomical hands. Select desk to isolate the room without hands. |
| phone, desk | hands | Only the anatomical hands, sleeves, camera and inspection lights. Omit the capture. Choose neutral or rake. |

For a separate sky comparison, start with the default HDRI using `--light sky` and `--bank-needles` on the complete exterior. Omit the daylight overrides in `@outdoor`. Compare the same camera and sky at `--light day`, which aligns a broad directional source with the sky break and adds a soft snow reflection. Inspect the base of the feeder, cheek and eyelid response to directional light. The indoor day setup uses a soft window and a lower warm practical. Use `--sharp` for the diagnostic pass only. Verify contacts on the undenoised image at the same camera and resolution using `--no-denoise`. Test shadow alignment under a second key. Do not use any of the diagnostic views as a presentation image.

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

## Second outdoor comparison

The [garden and cabinet tests](GARDEN-W01.md) showed an exposed horizon and insufficient detail in the windows at 243. Daylight now includes a low elliptical return below the front of the feeder, aimed toward its openings, and a finite layer of scattering air. The separately authored garden determines the actual silhouettes behind the product. The sky-only test still gives the calibrated HDRI alone. All measurements below are proposed study settings. Verify the effect in the resulting PNG.

| Picture | First comparison |
|---|---|
| 100 | Move at the feeder's height with the 35 mm. Inspect branches crossing the left quarter, gaps in the skyline and rooted plants from near to far. Check both the distant glades and the nearest buds. |
| 243 | Look from the positive Y side with the 64 mm. Keep the cabinet, lens, rail, snow and sky in the same position while comparing `--bounce 0` and `--bounce 1`. Measure window values with the roof and bamboo as references. |
| 411 | Inspect the [new shoulder and orbital margins](PLUMAGE.md) at 148 mm under neutral and real winter light. The closer framing gives the crown room. Compare the original whole-bird view with the new profile override. |
| 574 | At 108 mm, inspect both raised wings from slightly above. The lateral offset separates their leading edges in projection. Scrub the flight study either way and check intermediate spread. |
| 682 to 689 | Use the 100 mm with `--component grip --light neutral` for alignment. Compare with `--component all --light day`. The macro eases to 183 mm from the target and lowers its optical axis. Keep the claw tips inside the frame and watch both [deposits](IMPACT.md). |

Use the same scene revision, width, samples and exposure to change one control at a time. `--mist 0` removes the homogeneous air volume. The trial density of 0.014 per metre keeps short paths clear and separates more distant silhouettes. The volume boundary has no surface material. Compare branch contrast, noise in the dark cheek, white balance, VRAM and render times. Retain the lighter setup if the difference is negligible or the volume creates a veil over the near subject.

Whenever the study contains a dressed bird and installed feeder, even in the isolated grip mode, the builder adds a narrow layer of rail frost with two release cues. The receipt includes the minimum reserved dry half-width. [The independent motion check](MOTION-W01.md) measured attachment on a bare cylinder. The rendered close-ups must also establish that frost, the real dowel, hocks and moving toes are clear of each other.

## Acceptance on the actual device

Use `--frame` to check the neighbouring pose. The project keeps one handle on either side of the chosen picture. Keep the initial shutter at zero for still texture and contact checks. Compare physical motion with a short exposure such as `--shutter 0.18`. Camera f-numbers are on the real metre scale. The full gate is 3840 × 1608. Measure true costs before setting a presentation sample count. Use `--build-only` for a save and reload check without the still.

Each study directory contains a project and study.json with the actual Cycles device, settings, source hashes, MapV2 digest, object and mesh counts, local map sizes, camera, timing, project digest and image digest when rendered. Retain the console log and GPU memory observations beside the study. A receipt proves file and recipe identity. Compare rendered details against the photographs in [refs](refs) before judging quality. These are clean studies. Compare matching spatial words privately on the PC. The film, original music, cue text and source assets stay local. Keep the full sequence paused through the six stills, the ten-second proof and the owner's review.


## Third daylight comparison

The [second study](GARDEN-W02.md) shows a hard reflection across the right seed chamber and a rectangular reflection on the eye. The reverse angle loses the bird's dark throat. Keep the 13 mm camera in its housing and the daylight fixed across the cut. The lip can conceal the toes in this view. The macro side angle is the place to judge the grip.

The light shaders now taper an elliptical patch gradually to zero at its perimeter. Both the [area coordinates](https://github.com/blender/blender/blob/v5.1.2/intern/cycles/kernel/light/area.h#L395-L408) and [the texture coordinates in Cycles](https://github.com/blender/blender/blob/v5.1.2/intern/cycles/kernel/svm/attribute.h#L178-L180) put the centre at half width and half height. The radius is measured in this local space. The surface integral keeps the original wattage while the boundary softens. The sky opening at the branch and the snow return beside the eave sit at fixed world positions. They stay on through every outdoor day setup. Neither is attached to the lens or timed to the capture.

Use the two processes below, a fresh pair of directories per setting and the same source revision, 1920 width, 20 samples, 2048 texture ceiling, default focus, shutter and exposure. Keep the folder with the commands and timing receipt.

| Picture | Inspect in the native PNG |
|---|---|
| 100 | Does the pole connect convincingly to the mount? Check the left outlet for bright pinpoints, the lit foreground edge and the tree roots. |
| 243 | Use `--bounce 1`. Measure above and below y 355 in the right window and the earlier seed and snow regions. Check for an artificial luminous band across the acrylic. |
| 411 | Compare `--openings 0` to `--openings 1`. Check the small catchlight, lid silhouette, dark cap texture, cheek highlight and shoulder. |
| 1068 | Repeat the same pair. Measure the same bib, cheek and background snow boxes as W02. Check that the near iris, crown and bill separate from their surroundings. Inspect both the full image and the intended screen crop before choosing a new source. |

The new receipt records `opening_scale` and the origin, size, wattage and colour of each soft source in `daylight`. The two additional returns are absent at zero. The shaped broad sky remains. Compare only shots on the same revision when attributing a change to an individual source. Keep all earlier trials.

## When the garden leaves too little committed memory

Separate the save and reopen checks from the OptiX process. A change to the Windows commit limit or page file is unnecessary for this test. Leave a failed study in its own folder. The PowerShell example uses the variables above. Check available memory before each command and keep the external memory guard active.

```powershell
& $blender @base --kind garden --component all --light day --width 1920 --samples 20 --build-only --out Tests/Garden02/DayBuild
if ($LASTEXITCODE) {throw 'Inspect the saved assembly before proceeding'}
$develop = @('--background','--factory-startup','--disable-autoexec',
             '--python-exit-code','1','--python','hidden_hours/v11/develop.py',
             '--','--home',$homeFilm,'--input','Tests/Garden02/DayBuild')
& $blender @develop --out Tests/Garden02/Day2048 --maps 2048
if ($LASTEXITCODE) {throw 'Inspect the memory log and the original assembly receipt'}
```

The second process accepts only a complete build-only receipt from the same source, Blender version and clock. It verifies the project digest, loaded study, maps, camera and Cycles configuration. Keep the two directories together. The output receipt refers back to the original project in `assembled_in` and reports the actual `texture_limit`. An unmodified input receipt may support multiple comparisons, each in a different new output directory. The clean 1068 still with a verified receipt can be passed through `--capture` as usual.

The two processes use the same `source_signatures` list. On a new phone or desk assembly with either device present, compare `code["records.py"]` in the build receipt with the lower-case SHA256 of `hidden_hours/records.py`. That file supplies the twenty example visits. The hands-only and outdoor studies omit it. All studies keep the V11 modules and the common edit and render scripts. A vocal study also keeps the three timing and lettering modules. File names must be distinct. To reopen an older assembly, use its original source revision in a separate clean checkout. Preserve the receipt unchanged.

The Cycles [render texture limit](https://github.com/blender/blender/blob/v5.1.2/intern/cycles/blender/addon/properties.py#L939-L944) applies in memory during this comparison. Use `--maps 0` for native resolution when there is measured headroom. A square RGBA8 map at 2048 needs 16 MiB for one copy, or 64 MiB at 4096. Float buffers, decoding, acceleration structures, denoising and temporary uploads can use more. The file size on disk cannot predict peak memory. Record Windows free commit, available RAM and GPU use throughout both commands. The saved project and original maps stay unchanged. Compare the nearest visible texture at native zoom before choosing a limit for any approval frame.
