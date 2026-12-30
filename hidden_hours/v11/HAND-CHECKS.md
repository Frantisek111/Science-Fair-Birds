# Checking the observer’s hands on Windows

Zoe runs one window at a time on the clean checkout Mark schedules. Use Windows Blender 5.1.2, the private [Studio hand](HAND-INTAKE.md), [linked skin photograph](SKIN-INTAKE.md) and [preserved edit](../FOLD-CHECK.md). From the repository root in PowerShell run the requested window with an unused output name.

```powershell
$homeFilm = Join-Path $env:USERPROFILE 'Videos\The Hidden Hours'
$blender = 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe'
$tool = (Resolve-Path 'hidden_hours\v11\check_hands.py').Path
$options = @('--background','--factory-startup','--disable-autoexec',
             '--python-exit-code','1','--python',$tool,'--','--home',$homeFilm)
& $blender @options --only tap --out Tests/HandsTap01
if ($LASTEXITCODE) {throw 'Inspect the new hand summary and private Blender log'}
```

The example writes `Film/V11/Tests/HandsTap01/` under the private film root. Keep `hands.blend`, `summary.json`, `measurements.jsonl`, the checkout revision and the console log private. Record the revision, window, result, relative evidence location and worst measurements in the handoff. Each invocation starts empty, builds one hero pair with [hand.build](hand.py), saves and reopens it with scripts disabled. It creates no room, device meshes, camera or renders.

## Choosing a window

The names select inclusive absolute pictures at 24 fps. Start with the first row and the short cut check. Use a fresh process and folder for each subsequent selection.

| Action | Values for `--only` and pictures |
|---|---|
| Touch and return | `tap` 1211–1216, `enter` 1381–1384, `relax` 1395–1397 |
| Phone to desk cut | `cut` 1255–1257 |
| Grip and support | `pickup` 1137–1150, `lift` 1150–1170, `hold` 1170–1188 |
| Set down | `setdown` 1255–1281, `release` 1281–1298 |
| Other strokes | `date` 1314–1319, `species` 1337–1342, `repeat` 1759–1764 |
| Approach and withdrawal | `reach` 1188–1211, `withdraw` 1216–1243, `park` 1243–1255 |
| Between keys | `type` 1298–1314, `across` 1319–1337, `return` 1342–1363, `aim` 1363–1381, `ease` 1384–1395 |

## Reading the evidence

1. Check `summary.json` for `status`, the complete `frames` list, `surface_frames`, edit, source and file hashes. A missing result, nonzero exit or `failed` means incomplete evidence or a technical mismatch. Read `failure` or the per-picture `errors`. A successful replay can still say `review`. Read every named warning. Even `measured` needs visual inspection.
2. Read one line per picture in `measurements.jsonl`. The `build` section holds the native evaluated surface measurements and open control. Compare `motion` with `targets`. Every picture replays wrist and digit transforms and pad compression against the fitted controls. Replay tolerances are 0.003 mm, 0.02° and 0.0001 compression. A wrist step over 15 mm or a joint step over 25° flags the named joint for inspection. The first step in each run is zero by convention.
3. Check `reopened` for fresh evaluated measurements. Short runs of up to eight pictures remeasure every pose. Longer ones sample both ends, the inspection picture, both sides of full grip or support transitions, the cut, the highest crossing count and the most build warnings. The same skin and nail meshes supply vertex clearances and [triangle crossing groups](HUMAN.md). Compare `left_self`, `right_self`, `between` and up to four examples with the open control. Any crossing needs review. The peak web stretch must replay within 0.002 of the original ratio. Use the provisional range of 0.5–1.8 times the neutral edge length to prioritise visual inspection.
4. Compare `patches` against the [world targets](INTERACTION.md). The measured position projects the centroid of the lowest 0.32 mm band of distal skin onto the lowest contact plane. All positions and clearances use millimetres. Negative gaps indicate penetration. A replay change over 0.01 mm in a gap or pad error is a technical failure. Inspect pad errors above 0.20 mm normal or 0.70 mm lateral. Above 0.15 mm lift the two side pads must stay seated. The middle pad takes the back by 103 mm of low-edge clearance. Check the right index at 1214, N at 1316, T at 1339 and Enter at 1382 and 1761 through the key return.
5. Inspect `deck_site`, `nail_case_mm`, `other_key` and `free_digit` over the active key. At the 1255–1256 cut expect unchanged device and grip controls and near-zero `cut_step_mm`, the maximum travel of corresponding skin and nail vertices per hand.

These are whole-picture samples. The deck, rounded case and key footprints are analytical. A bevel can change a marginal result. The triangle check excludes attached cuticles, shared vertices, tangencies and coplanar touches. It can miss enclosure, sleeve contact and motion between pictures. Compare the actual W02 views and 100 mm profiles at 1214 and 1382 for web creases, nail edges, skin response, silhouette, contact shadows and cuff continuity before accepting a pose.
