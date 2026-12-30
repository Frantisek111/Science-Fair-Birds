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

The names select inclusive absolute pictures at 24 fps. Use a fresh process and folder for each selection. For the extended Open pinch fit start with [the 07 comparison](#unloaded-web-comparison-07).

| Action | Values for `--only` and pictures |
|---|---|
| Touch and return | `tap` 1211–1216, `enter` 1381–1384, `relax` 1395–1397 |
| Phone to desk cut | `cut` 1255–1257 |
| Grip and support | `approach` 1105–1137, `pickup` 1137–1150, `lift` 1150–1170, `hold` 1170–1188 |
| Set down | `setdown` 1255–1281, `release` 1281–1298 |
| Other strokes | `date` 1314–1319, `species` 1337–1342, `repeat` 1759–1764 |
| Approach and withdrawal | `reach` 1188–1211, `withdraw` 1216–1243, `park` 1243–1255 |
| Between keys | `type` 1298–1314, `across` 1319–1337, `return` 1342–1363, `aim` 1363–1381, `ease` 1384–1395 |

## Reading the evidence

1. Check `summary.json` for `status`, the complete `frames` list, `surface_frames`, edit, source and file hashes. A missing result, nonzero exit or `failed` means incomplete evidence or a technical mismatch. Read `failure` or the per-picture `errors`. A successful replay can still say `review`. Read every named warning. Even `measured` needs visual inspection.
2. Read one line per picture in `measurements.jsonl`. The `build` section holds the native evaluated surface measurements and open control. Compare `motion` with `targets`. Every picture replays wrist and digit transforms, pad compression and the left `web_keys` against the fitted controls. Replay tolerances are 0.003 mm, 0.02° and 0.0001 for compression and web weights. A wrist step over 15 mm or a joint step over 25° flags the named joint for inspection. The first step in each run is zero by convention.
3. Check `reopened` for fresh evaluated measurements. Short runs of up to eight pictures remeasure every pose. Longer ones sample both ends, the inspection picture, both sides of full grip or support transitions, the cut, the highest crossing count, the most build warnings and both left first-web edge extremes. Fixed samples retain the W01 and W04 comparisons. The same skin and nail meshes supply vertex clearances and [triangle crossing groups](HUMAN.md). Compare `left_self`, `right_self`, `between` and up to four examples with the open control. Any crossing needs review. The peak web stretch must replay within 0.002 of the original ratio. Use the provisional range of 0.5–1.8 times the neutral edge length to prioritise visual inspection.
4. Compare `patches` against the [world targets](INTERACTION.md). The measured position projects the centroid of the lowest 0.32 mm band of distal skin onto the lowest contact plane. All positions and clearances use millimetres. Negative gaps indicate penetration. A replay change over 0.01 mm in a gap or pad error is a technical failure. Inspect pad errors above 0.20 mm normal or 0.70 mm lateral. Above 0.15 mm lift the two side pads must stay seated. The middle pad takes the back by 103 mm of low-edge clearance. Check the right index at 1214, N at 1316, T at 1339 and Enter at 1382 and 1761 through the key return.
5. Inspect `deck_site`, `nail_case_mm`, `other_key` and `free_digit` over the active key. At the 1255–1256 cut expect unchanged device and grip controls and near-zero `cut_step_mm`, the maximum travel of corresponding skin and nail vertices per hand.

These are whole-picture samples. The deck, rounded case and key footprints are analytical. A bevel can change a marginal result. The triangle check excludes attached cuticles, shared vertices, tangencies and coplanar touches. It can miss enclosure, sleeve contact and motion between pictures. Compare the actual W02 views and 100 mm profiles at 1214 and 1382 for web creases, nail edges, skin response, silhouette, contact shadows and cuff continuity before accepting a pose.

## Unloaded web comparison 07

Use the PowerShell setup above with the integrated checkout. Keep the Windows baseline at `46d6830` intact. The values below come from its individual window reports. Run one selection at a time as scheduled, using a fresh folder for each.

```powershell
& $blender @options --only release --out Tests/HandsOpenRelease07
if ($LASTEXITCODE) {throw 'Inspect the release summary and private Blender log'}
```

| Selection and output | Baseline for the left thumb web |
|---|---|
| `release` `Tests/HandsOpenRelease07` | 1281–1298. Warnings at 1284–1292. At 1288 the peak was 1.828117 with nine long edges on 5.50301 mm². The minimum desk gap was +0.914 mm. Left and right wrist steps peaked at 10.713 and 11.5243 mm. |
| `approach` `Tests/HandsOpenApproach07` | 1105–1137. Warnings at 1128–1137. At 1136 the peak was 1.828108 with the same count and area. Left wrist steps peaked at 10.7794 mm and the right remained fixed. |
| `pickup` `Tests/HandsOpenPickup07` | 1137–1150. Match the shared 1137 with Approach. Peaks at 1137 and 1138 were 1.824784 and 1.808433 with seven and two long edges. The minimum desk gap was +0.910 mm. |
| `type` `Tests/HandsOpenType07` | 1298–1314. Keep the warning-free transition and 9 mm gap over N at 1304. Left and right wrist steps peaked at 10.7794 and 7.6685 mm. |

1. Compare edge 6877–36625 against the [calibration controls](HUMAN.md#residual-stretch-in-open-pinch). At 1142 and 1281 expect the same seated 1.724370 peak, full side pressure and no long edges. Compare half pressure at 1139 and 1283 with the former 1.781107. At 1136 and 1288 inspect full **Open pinch** with zero pad pressure. Report any change of longest edge.
2. Record the worst ratio across all 1,739 first-web edges per hand, the affected neutral area, shortest edge and minimum face ratio. Require all edges in 0.5–1.8, no face below half area, positive desk clearance and zero self or between-hand crossings. Preserve the 15 mm wrist and 25° joint checks and all pad and replay tolerances above. Compare every build picture, both overlap boundaries and the fresh samples separately. Include elapsed time to assess the extra calibration.
3. Keep the loaded controls for comparison. At 1214 the prior Tap peak was 1.754354 on 17306–35433 and all four contact gaps were within 0.0043 mm. Cut peaked at 1.754393 with zero corresponding travel at 1255–1256. Inspect the skin in matched room and gesture views separately from this numerical replay.

## Opening the grip in W05

Use the PowerShell setup above with the integrated checkout. Run one selection at a time as scheduled, changing the name and destination together. Keep the [opening W01](HAND-OPEN-W01.md) and [motion W04](HAND-MOTION-W04.md) folders intact.

```powershell
& $blender @options --only release --out Tests/HandsRelease05
if ($LASTEXITCODE) {throw 'Inspect the release summary and private Blender log'}
```

| Selection and fresh folder under Tests | Comparison in order |
|---|---|
| `release` HandsRelease05 | Check 1281–1290 on reopened surfaces. At 1282 W01 measured 53 long edges. At 1285 the peak was 2.771681 and the index/middle minimum was 0.2445. Follow the old crossings through 1290 and the wrist peaks at 1292 and 1293. |
| `pickup` HandsPickup05 | Compare 1137–1139 with 218, 128 and zero left crossing pairs. Inspect the half pinch at 1139 against 1283. The case must stay on the desk until the full grip at 1142. |
| `approach` HandsApproach05 | Follow the left hand from the notice at 1105 through half reach at 1120, the descent at 1136 and the shared 1137 boundary. Check the nearest digit and cuff against the case, deck and desk. |
| `type` HandsType05 | Continue from 1298. The right index arrives over N at 1304. The left settles by 1314. Check `targets.left_approach` and `targets.approach` for left and right respectively. |
| `tap` HandsTap05, `cut` HandsCut05 | Compare the four long edges at 1214, including 17306–35433, and the same web with the right hand away. Keep all four contacts at Tap and zero travel across 1255–1256. |
| `setdown` HandsSetdown05, `lift` HandsLift05 | Follow the right reach from 1262 as well as the supporting fingers. Match 1264–1265, the hinge at 1274, the desk at 1281 and the rising side grip at 1150 against W04. |
| `date` HandsDate05, `enter` HandsEnter05, `relax` HandsRelax05 | Keep N seated at 1316 and Enter at 1382. Check the spring, free fingers, nail, deck and Right Shift. Confirm the right first web stays open at 1396. |

Report the worst step and frame for each hand. Require zero crossing pairs, first-web edges within 0.5–1.8, no faces below half area and positive desk clearance. Check all build frames and report the exact fresh subset separately. The [matched room views](HUMAN.md#opening-the-hand-above-the-case) remain a separate visual check.

## Localise the first web on the W03 hand

Start with Tap alone on the Windows checkout Mark schedules. Use the same `$homeFilm` and `$blender` as above, a fresh output name and the existing [W03](HAND-MOTION-W03.md) input. This command runs no build or render.

```powershell
$web = (Resolve-Path 'hidden_hours\v11\web_contact.py').Path
$study = @('--background','--factory-startup','--disable-autoexec',
           '--python-exit-code','1','--python',$web,'--','--home',$homeFilm)
& $blender @study --only tap --out Tests/WebTap01
if ($LASTEXITCODE) {throw 'Inspect the private web summary and Blender log'}
```

[web_contact.py](web_contact.py) pins the W03 receipts from `6fb8711` under `Film/V11/Tests`. It checks the hand dependencies, edit, project and trace before reopening, then verifies the saved clock, measurements and linked skin. It never saves the project. A failed receipt needs investigation on the original checkout. Keep the originals and refuse a substitute.

| Selection | Source folder | Measurements in this process |
|---|---|---|
| `tap` | HandsTap03 | 1214 left. Check the original full cup first, then 0 and 0.5 on a detached copy. Both wrists, every bone, pad compression and phone pose stay fixed. |
| `lift` | HandsLift03 | 1170 left at the saved strength. Inspect skin height at 1150, 1160–1162 and 1170. Compare 1150 with 1277 in phone space. |
| `setdown` | HandsSetdown03 | 1281 left. Trace the middle joints and lowest skin vertex at 1270–1281, including the 1272 turn and 1278–1281 desk crossings. |
| `enter` | HandsEnter03 | 1382 right. Check pressure on Enter, clearance to the deck and Right Shift. |
| `relax` | HandsRelax03 | 1396 right. Compare the shortest web edges and their neighbouring faces with Enter. |

For a requested follow-up, change both the selection and output folder, for example `--only setdown --out Tests/WebSetdown01`. Each follow-up inspects the native key values. Joint steps are measured only on consecutive pictures. A bone label names the largest vertex weight. The reported middle tip is a bone endpoint.

### Reading the private summary

* Expect `review` on a reproduced warning. `failed` means the comparison is incomplete. Check the original Tap range against 0.9106–2.3198, the seated right index and three left contacts, 5.347 mm right nail clearance and zero sampled crossings. Inspect the other strengths for new warnings.
* The same neutral edges as [collision.py](collision.py) have a first endpoint within 12 mm of the thumb/index landmark and length over 0.1 mm. The probe reads the final two levels of subdivision. Compare counts outside 0.5–1.8, percentiles and the neutral area touching long edges against total sampled area. A face below half its neutral area is a local review cue. A lone short edge with ordinary neighbours warrants different treatment from a connected stretch across the palm.
* `witnesses` tracks the same extreme edges across settings. Read neutral lengths, wrist-local and world endpoints, phone coordinates, direction, adjacent edge ratios and incident face areas. Lengths use mm and areas use mm². For Tap, `reach` estimates which strengths could keep all edge lengths below 1.8 times rest if midpoint error is at most 0.001 mm. A null interval rules out that scalar alone under linear interpolation. This estimate excludes compression, contacts and unsampled motion.
* Keep the JSON, project and log private. Report only revisions, relative folders, status, anonymous indices, ratios, physical measurements and warnings. For a matched photograph compare the loaded lower bezel with [Alert](review/room-w01-alert.jpg) and [Photo](review/room-w01-photo.jpg). The straight band persists after the right hand withdraws. The [Tap profile](review/room-w01-tap.jpg) shows the pointing nail and reflection, with the supporting web outside the crop. Check the [gesture references](HUMAN.md) separately before modifying the pose.
