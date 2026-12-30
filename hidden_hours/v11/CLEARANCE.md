# Measuring V11 feathers, toes and bill on Windows

Mark schedules one short study at a time with Zoe on the verified Windows checkout. Start with **landing 683**. Keep the [Windows memory guard](GARDEN-W02.md), and record the checkout revision, Blender console and private output path. Use the existing [V11 library](WINTER-INTAKE.md) and [preserved MapV2 edit](../FOLD-CHECK.md). The command creates a new directory under the owner's private `Film/V11/Tests`. Keep the project, trace and report there.

```powershell
$homeFilm = Join-Path $env:USERPROFILE 'Videos\The Hidden Hours'
$blender = 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe'
$tool = (Resolve-Path 'hidden_hours\v11\check_clearance.py').Path
$options = @('--background','--factory-startup','--disable-autoexec',
             '--python-exit-code','1','--python',$tool,'--','--home',$homeFilm)
& $blender @options --only landing --frames 683 --out Tests/Clearance683A
if ($LASTEXITCODE) {throw 'Inspect the console and new summary.json'}
$run = Join-Path $homeFilm 'Film\V11\Tests\Clearance683A'
Get-Content (Join-Path $run 'summary.json') -Raw | ConvertFrom-Json | Select-Object complete,measured,review
Get-Content (Join-Path $run 'poses.jsonl') | ForEach-Object {
    $pose = $_ | ConvertFrom-Json
    $pose.grip | Select-Object name,cylinder_mm,@{n='fixed_lower_mm';e={$_.fixed.lower_mm}},
        @{n='moving_lower_mm';e={$_.moving.lower_mm}}
}
```

For the next approved run choose a fresh name, e.g. `--only landing --frames 681 682 684 689 701 710 --out Tests/ClearanceLandA`. Omit `--frames` to take every picture in **one** group. The driver keys the short interval with one picture of handles on either side. It measures only the selected pictures in order. A smaller subset reduces keying and sampling time. Each process still needs the full geometry and veneer maps.

| Group | Absolute pictures | Surfaces and view |
|---|---|---|
| portrait | 411 | Both iris and cornea meshes and the bill in the 148 mm portrait |
| launch | 489, 501 | Eyes, bill, both wings and tail against the flight gate |
| flight | 574, 608 | Same gate plus wing and tail clearance from the rail and cabinet |
| landing | 681, 682, 683, 684, 689, 701, 710 | Grip, ice, wings and tail at every pose. The 100 mm macro checks digits through 689. The 108 mm flight view checks eyes, bill, wings and tail at 701 and 710 |
| pickup | 833, 834, 835, 836 | Both jaws and the original kernel in an inspection view aimed at (50, 0, 5.2) mm from (13, −156, 64) mm at 100 mm |
| capture | 1068 | Eyes and bill only with the physical 13 mm feeder view |

## What survives reopening

Each study builds the [product](PRODUCT.md), [bird](BIRD.md), [plumage](PLUMAGE.md), [rail frost](IMPACT.md) and selected cameras. It saves `clearance.blend`, reopens it with scripts disabled and measures the evaluated meshes. There is no garden, light setup, soundtrack, lettering or rendering. The cameras retain their keyed focus distances with depth of field disabled. When inspecting a mixed landing project manually, select the camera named in that picture's row.

`summary.json` records the Blender version, edit and source hashes, linked map metadata, object names, project and trace hashes, measured pictures and items for review. A failed operation records the phase and available source location. Treat missing files, a nonzero exit, an incomplete picture list or `complete=false` as a failed study. **Complete means measurements were collected.** Read the actual contacts and margins before judging a pose. Every completed picture is flushed separately to `poses.jsonl`.

## Reading the evidence

* **Grip.** The ten entries are pad with shank, hallux I, II, III and IV on each foot. `cylinder_mm` is the minimum signed radial clearance of the complete triangulated surface from the 6 mm Y cylinder. Negative values penetrate it. The [contact sweep](BIRD-CHECK.md) supplies the same calculation and a 0.005 mm tolerance. An exceeded lip envelope produces a null value and a review item. Check for near contact at 682, near zero and far +0.925 mm at 683 and two seated pads from 684. These are targets for the new build.
* **Ice and rail.** Compare `fixed` (crust and adherent grains), `moving` (thirteen fragments and two slips) and `rail` (the actual bevelled dowel). Each toe includes its nail. A separate `talon` interval covers the last scute edge through 44 horn rings and the cap. A positive ice lower bound gives evidence of separation. A zero lower bound calls for close inspection. A planted pad can graze the dowel.
* **Wings and tail.** `clearance` splits both sides and the fan against rail and cabinet. The cabinet includes the roof, deck, fasteners, seeds and post. The rail frost is measured against the grip separately. `box_mm` gives the smallest conservative gap between world boxes over all object pairs in that group. Only pairs within 0.001 mm need detailed triangle checks. `tested` records those pairs even if no triangles meet. An overlapping box alone says nothing about a crossing.
* **Pickup.** Inspect the two jaw intervals and pairs. A small touch can be correct. Look for an air gap, a deep crossing or the kernel passing through one side. Attachment influence should rise from zero to one at 834. The lowest evaluated kernel vertex should stay at the wire plane through 835 and lift at 836.
* **Camera.** `gate` projects evaluated vertices with the [native camera matrix](https://docs.blender.org/api/current/bpy.types.Object.html#bpy.types.Object.calc_matrix_camera). Read `margins_px` in left, top, right, bottom order at 3840 × 1608. Each signed margin names its limiting mesh in `edge_objects`. Negative values fall outside the gate. Check `clipped_depth` before using the margins. The macro excludes the upper shanks and wing tips. Projection alone cannot tell whether an eyelid, the far cheek or a feeder part hides the subject. In the [W02 feeder view](review/garden-w02-view.jpg) the head fits well inside the image but only a bright crescent of the far eye reads against the trees.

## Distance limits

For each source vertex the [Blender BVH](https://docs.blender.org/api/main/mathutils.bvhtree.html) locates the nearest target triangle. The closest sampled point supplies an upper bound and its object, local triangle and source vertex. On each source triangle, subtract each corner's longer incident edge from its measured distance. Distance can fall by at most that length anywhere on the face. Keep the largest of the three lower bounds and take the minimum across faces. Both ends include 0.0005 mm of numerical allowance. The interval can be wide on long faces.

Where separation is unresolved, `hits` gives the overlapping triangle count by target and part. The zero-based witness pairs refer to source and target loop triangles in that pose. `across` counts pairs straddling both planes by more than 0.0001 mm. `crossing` and `touch` show examples. Grazing and nearly coplanar faces are sensitive to precision. Entirely enclosed pieces may have no surface crossing. Use the saved file to check suspect pairs. No sampled pose can exclude an event between pictures. Repeat the lean sweep and inspect the [matched stills](BIRD-W02.md) under the scheduled W03 light before approving motion.
