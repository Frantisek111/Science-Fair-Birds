# Preparing and resuming a landing exposure

This route is limited to the ten-second proof. **Validate the six photographs before rendering any moving footage.** Keep the completed proof for owner review before considering a full render. The earlier film, review media, music and captions remain in their private folders.

## The cut

Use the [five optical setups](ANGLES.md) in order. All five see the same outdoor lighting and actor clock. Each native file holds its own prime lens, moving plane of focus, spatial text, the actual feeder, bird, frost, winter garden and a one-picture handle at each end. Keep those handles out of the edit. The exposure driver checks the local 120-second MapV2 digest and original external files on opening. It only accepts pictures in the selected take.

| Project | Kind | First | Last | Check at |
|---|---|---:|---:|---|
| release | flight | 480 | 537 | 489 |
| pass | flight | 538 | 608 | 574 |
| reach | feet | 609 | 667 | 640 |
| grasp | feet | 668 | 692 | 683 |
| rest | flight | 693 | 719 | 701 |

## One camera, two processes

Run on the Windows workstation in the same clean project checkout throughout. Copy the PowerShell variables for Blender and the film root from [the still guide](STAGE.md). Use one Blender process at a time and the measured memory guard. Start with a new Tests folder. This example uses a candidate exposure for one camera. Choose the active samples, shutter, aperture and texture limit by inspecting the clean static and private lettered comparisons.

```powershell
$version = 'Tests/Landing01'
$camera = 'grasp'
$kind = 'feet'
$project = "$version/Build/$camera"
$series = "$version/Exposure"
& $blender @base --take --build-only --bank-needles --kind $kind --angle $camera --out $project --words --shutter 0.22 --width 1920 --samples 32 --threshold 0.018
if ($LASTEXITCODE) {throw 'Inspect the build log'}
```

The build produces `feet.blend` and `study.json`. The latter contains the measured camera at the sample picture and a geometric survey of any visible page there. Review that geometry in the actual photograph. The receipt also identifies the project, complete source checkout, linked textures, local fonts and cue files. Use the same version of Blender to make an exposure.

A take always has [individual fir shoots](FIR-BANK.md). Copy the accepted study's sky, sun bearing, mist and lights to each build. Compare the **layout_sha256** field and the instance totals across the five reopened projects before exposing any sequence. The series receipt requires the same layout, spatial lettering mode, tray return and remaining daylight controls on every camera. Screening checks those fields again before making the edit. The focal lengths, shutter and sample count may vary by shot.

```powershell
$exposer = (Resolve-Path 'hidden_hours\v11\expose.py').Path
$develop = @('--background','--factory-startup','--disable-autoexec',
             '--python-exit-code','1','--python',$exposer,'--','--home',$homeFilm,
             '--input',$project,'--out',$series,'--maps','2048')
& $blender @develop --frames 683
if ($LASTEXITCODE) {throw 'Inspect the benchmark log'}
```

Inspect the actual RGB16 file and note the total time, peak GPU memory and lowest free commit. Compare motion blur with the earlier sharp photograph. After that check, `& $blender @develop` handles just the remaining pictures of **grasp**. Choose each camera from the table in a separate monitored job, retaining the shared Exposure directory. Each build has its own new input folder. The sample cap, noise threshold and shutter may vary by camera. Keep the whole series at the same width, colour settings, light configuration, source revision, device and original edit.

The default releases Cycles working data between frames. The optional `--persistent` setting can help a long take at the cost of greater memory use. Compare peaks in a separate study and reserve enough memory for the largest deformed wing and moving letters. Use the same setting throughout a given camera. Stop on memory pressure, device change or visible defects. Keep prior versions intact.

## Restart behaviour

A job holds a Windows byte lock during development. Closing Blender releases it, including after an interruption. The lock file can remain. Reissue the exact exposure command against the same source. The program checks the version receipt, camera receipt and requested existing PNG files before scheduling missing pictures.

* `Exposure/recipe.json` identifies the series. `Cameras/grasp.json` identifies the camera's native study, settings, map limit and source.
* `Frames/000683.png` is the published private picture. `Receipts/000683.json` records its digest, lens, focus, camera digest, active numeric cue and elapsed time.
* Only a complete RGB16 image with the right dimensions and a matching digest is reusable. The file first goes to a unique name inside `Work`. After the receipt is in place, the program moves it beside the other pictures. A restart can finish that move. Incomplete scratch files have no receipt and stay outside the sequence.
* An unverified picture or changed source stops the run. Preserve the suspect file, check free space, logs and revision, and use a separate version when settings or assets change. Reopening must use the exact checkout that built the project. Changing the code between two views invalidates that comparison.

The result is a continuous series from `000480.png` through `000719.png`. Read it at 24 fps. Start the existing 48 kHz screening mix at stereo sample 960,000, keep 480,000 samples and keep both stereo channels. The [verified stereo mix](SOUND-W01.md) already contains the landing at offset 404,000 and the second foot at 408,000. Do not mix in a second copy of either isolated stem.
