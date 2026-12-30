# Measuring V11 bird motion on Windows

Zoe runs this check on the verified Windows checkout when Mark schedules it. Use a fresh Blender 5.1.2 background process with the [approved library](WINTER-INTAKE.md) and original private edit in place. The command creates a new directory under `Film/V11/Tests`. It never reuses a previous result.

```powershell
$homeFilm = Join-Path $env:USERPROFILE 'Videos\The Hidden Hours'
$blender = 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe'
$tool = (Resolve-Path 'hidden_hours\v11\check_bird.py').Path
$options = @('--background','--factory-startup','--disable-autoexec',
             '--python-exit-code','1','--python',$tool,'--','--home',$homeFilm)
& $blender @options --out Tests/BirdMotion01
if ($LASTEXITCODE) {throw 'Inspect the console and the new summary.json'}
```

For a single scheduled check choose a different unused directory and append `--only flight`, `--only feeding` or `--only departure`. Record the checkout revision and console log with the private results. The script compares the [preserved edit digest](../FOLD-CHECK.md) before and after the run. It reads MapV2 with `edit.read` and uses the [absolute study clock](CONTRACT.md).

| Study | Native keys and whole-picture checks | Quarter-picture surface measurements |
|---|---|---|
| flight | Body alone, 480–719 inclusive | 481–492 on the branch and 666–695 at the rail |
| feeding | Body and measured feeder, bite −42 through +44 | Bite −3 through +2 |
| departure | Outward-facing body, departure −15 through +15 | Departure −8 through +3 |

## Reading the evidence

Each study starts empty, saves `bird.blend`, then reopens it with project scripts disabled. The run writes `summary.json` with Blender version, source and edit hashes and the selected results. Check for all three study names when reviewing a complete run. Each study retains its own `result.json` with timings, hashes and the [anatomy measurements](BIRD.md). A failed check records its phase, error, source location and available picture or foot. Other requested studies can still finish. Treat any missing summary, missing study or nonzero exit as incomplete or failed.

`poses.jsonl` records each whole picture in order. Positions in metres come from the reopened transforms. Seconds, phase and spread come from the reference performance. At selected poses `surface_gaps_m` lists both feet in anatomical order, each as pad, hallux I, II, III, IV. The first foot faces −Y on arrival and +Y on departure. Negative gaps mean penetration. In `verification.sweeps`, inspect both extrema, drift and the 683 pair, expected near zero and +0.000925 m. Feeding also records the original kernel centre, distance above the wire plane and attachment influence. Check that the kernel holds still across the bite and moves with the mouth after lift.

The sweep uses nominal 6 mm cylinders and a conservative lip clearance. It samples between pictures and can miss a shorter event. The isolated checks omit feathers, garden, camera and lighting. They produce no renders. Use the separate [pilot views](STAGE.md) to judge the actual jaw, shadows, real bark contact, rail fit, folded wing and silhouette. A numerical pass alone leaves those questions open.
