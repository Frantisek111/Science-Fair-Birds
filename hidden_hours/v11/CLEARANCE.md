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

For the next approved run choose a fresh name, e.g. `--only landing --frames 681 682 684 689 701 710 --out Tests/ClearanceLandA`. Omit `--frames` to take the defaults of **one** group. By default the driver keys the short interval with one picture of handles on either side. It measures only the selected pictures in order. Each process still needs the full geometry and veneer maps.

| Group | Absolute pictures | Surfaces and view |
|---|---|---|
| portrait | 411 | Both iris and cornea meshes and the bill in the 148 mm portrait |
| launch | 489, 501 | Eyes, bill, both wings and tail against the flight gate |
| flight | 574, 608 | Same gate plus wing and tail clearance from the rail and cabinet |
| landing | 681, 682, 683, 684, 689, 701, 710 | Grip, ice, wings and tail at every pose. The 100 mm macro checks digits through 689. The 108 mm flight view checks eyes, bill, wings and tail at 701 and 710 |
| pickup | Default 833–836. Select whole pictures from 822–836. | Both jaws, wire crest and original kernel in a 100 mm inspection view from (13, −156, 64) mm toward (50, 0, 5.2) mm. Optional [native quarters and full feeding keys](#approach-and-lift-on-the-full-action). |
| capture | 1068 | Eyes and bill only with the physical 13 mm feeder view |

## Folded wing and moving tail

The [W05 profile at 411](review/bird-w05-profile.jpg) shows pale tips stacked above the tail. In [the recovery at 701](review/bird-w05-fold.jpg) several reach below it. Use `--wing-tail` to check the [revised fold](PLUMAGE.md#sweeping-the-long-feathers-over-the-tail) on both sides of the actual fan. This option selects the four short windows below. Without it the original table applies. Each group keeps its camera and any grip and obstacle checks. The 411 camera remains the 148 mm portrait. The geometry check includes feathers outside that crop.

Use the PowerShell variables above on the approved Windows revision. Start with 411. Check exit status, free commit, available RAM, peak GPU memory, elapsed time and the full report before each subsequent approved command. Keep the 1024 MiB memory guard. Choose new folders for repeats.

```powershell
& $blender @options --wing-tail --only portrait --frames 411 --out Tests/WingTail411A
if ($LASTEXITCODE) {throw 'Inspect the portrait study'}
$run = Join-Path $homeFilm 'Film\V11\Tests\WingTail411A'
$r = Get-Content (Join-Path $run 'summary.json') -Raw | ConvertFrom-Json
if (!$r.complete -or $r.measured[0] -ne 411 -or $r.wing_tail.'411'.pairs -ne 456) {throw 'Incomplete check'}
$r.wing_tail
$r.review
Get-Content (Join-Path $run 'poses.jsonl') | ForEach-Object {
    $pose = $_ | ConvertFrom-Json
    $pose.wing_tail.tested | Where-Object { $_.hits.Count } | ConvertTo-Json -Depth 9
}
```

| Group | Separate Windows command |
|---|---|
| Before launch | `& $blender @options --wing-tail --only launch --frames 480 --out Tests/WingTail480A` |
| Recovery | `& $blender @options --wing-tail --only landing --frames 701 710 719 --out Tests/WingTailRestA` |
| Feeder view | `& $blender @options --wing-tail --only capture --frames 1068 --out Tests/WingTail1068A` |

Omit `--frames` to select the entire indicated window or specify one of its subsets. Recovery keys pictures 700 through 720 with handles. If memory is tight, request one pose per process. Check `selected`, `measured`, `complete` and all six sets of 456 pairs. Compare the source and edit digests across runs. Keep the project and reports private.

### Reading wing and tail evidence

* **Coverage.** Compare ten primaries and nine secondaries on each wing with twelve rectrices. This excludes self-contact and pairs within the wings or within the tail. The check transforms evaluated surfaces into thorax millimetres. X points toward the bill, Y toward the far wing and Z toward the back. `profile_boxes` counts overlapping XZ boxes in strict side projection. `separated_y` counts those separated laterally by over 0.001 mm. These boxes bound the silhouette. They do not prove visible overlap in a perspective view.
* **Intersections.** Boxes within 0.001 mm get a [triangle BVH comparison](https://docs.blender.org/api/current/mathutils.bvhtree.html?highlight=bvh). `tested` gives the count in the summary and the named pairs in the trace. `overlaps` counts returned triangle pairs. Within each hit group, `plane_pairs` counts both planes straddled by over 0.0001 mm on each side. The original `across` and its alias `finite` also require a common segment longer than 0.0001 mm. Inspect `pairs - across` as grazing or unresolved, with a `touch` example when present. Counts reflect tessellation, so several pairs may belong to one crossing.
* **Layers.** The stored Barb field identifies each continuous web, its last narrow rim column (absolute width coordinate at least 0.96), central shaft and separate barbs. `core_across` counts transverse pairs entirely on webs or shafts. Rim and loose barb contacts remain in the trace and review flags. Examine `core_distal_30` first, then all `distal_30` pairs. Both include any segment reaching the last 30 mm along the authored wing shaft, including the whole of a shorter feather.
* **Position.** Each group reports `body_x_mm` and distances from both feather tips over its transverse segments. The shaft stations follow the rest labels through deformation. `crossing` locates the longest segment's midpoint. `distal` locates the endpoint closest to the wing tip within 30 mm. Both give `body_mm`, `world_mm` and the zero-based wing and tail loop triangle indices in that pose. Inspect each flagged intersection in the saved file and compare the [Back411, Side701 and Back719 photographs](VIEWS.md). The six poses alone cannot establish clearance between them.

## What survives reopening

Each study builds the [product](PRODUCT.md), [bird](BIRD.md), [plumage](PLUMAGE.md), [rail frost](IMPACT.md) and selected cameras. It saves `clearance.blend`, reopens it with scripts disabled and measures the evaluated meshes. There is no garden, light setup, soundtrack, lettering or rendering. The cameras retain their keyed focus distances with depth of field disabled. When inspecting a mixed landing project manually, select the camera named in that picture's row.

`summary.json` records the Blender version, edit and source hashes, linked map metadata, object names, project and trace hashes, measured pictures and items for review. A failed operation records the phase and available source location. Treat missing files, a nonzero exit, an incomplete picture list or `complete=false` as a failed study. **Complete means measurements were collected.** Read the actual contacts and margins before judging a pose. Every completed picture is flushed separately to `poses.jsonl`.

## Reading the evidence

* **Grip.** The ten entries are pad with shank, hallux I, II, III and IV on each foot. `cylinder_mm` is the minimum signed radial clearance of the complete triangulated surface from the 6 mm Y cylinder. Negative values penetrate it. The [contact sweep](BIRD-CHECK.md) supplies the same calculation and a 0.005 mm tolerance. An exceeded lip envelope produces a null value and a review item. Check for near contact at 682, near zero and far +0.925 mm at 683 and two seated pads from 684. These are targets for the new build.
* **Ice and rail.** Compare `fixed` (crust and adherent grains), `moving` (thirteen fragments and two slips) and `rail` (the actual bevelled dowel). Each toe includes its nail. A separate `talon` interval covers the last scute edge through 44 horn rings and the cap. A positive ice lower bound gives evidence of separation. A zero lower bound calls for close inspection. A planted pad can graze the dowel.
* **Wings and tail.** `clearance` splits both sides and the fan against rail and cabinet. The cabinet includes the roof, deck, fasteners, seeds and post. The rail frost is measured against the grip separately. `box_mm` gives the smallest conservative gap between world boxes over all object pairs in that group. Only pairs within 0.001 mm need detailed triangle checks. `tested` records those pairs even if no triangles meet. An overlapping box alone says nothing about a crossing.
* **Pickup.** Inspect both jaw intervals, finite intersections and heights over the wires. During the hold the intended kernel gaps are positive and very small. Attachment influence should rise from zero at 833 to one at 834. The lowest evaluated kernel vertex should stay at the wire plane through 835 and rise by 836.
* **Camera.** `gate` projects evaluated vertices with the [native camera matrix](https://docs.blender.org/api/current/bpy.types.Object.html#bpy.types.Object.calc_matrix_camera). Read `margins_px` in left, top, right, bottom order at 3840 × 1608. Each signed margin names its limiting mesh in `edge_objects`. Negative values fall outside the gate. Check `clipped_depth` before using the margins. The macro excludes the upper shanks and wing tips. Projection alone cannot tell whether an eyelid, the far cheek or a feeder part hides the subject. In the [W02 feeder view](review/garden-w02-view.jpg) the head fits well inside the image but only a bright crescent of the far eye reads against the trees.

## Distance limits

For each source vertex the [Blender BVH](https://docs.blender.org/api/main/mathutils.bvhtree.html) locates the nearest target triangle. The closest sampled point supplies an upper bound and its object, local triangle and source vertex. On each source triangle, subtract each corner's longer incident edge from its measured distance. Distance can fall by at most that length anywhere on the face. Keep the largest of the three lower bounds and take the minimum across faces. Both ends include 0.0005 mm of numerical allowance. The interval can be wide on long faces.

For solids against the rail, fixed or moving ice, cabinet and kernel, each `hits` group keeps the original BVH count `pairs` and `across` count of pairs straddling both planes by over 0.0001 mm on each side. The original `crossing` and `touch` give example source and target loop triangle indices. They start at zero on the named objects, even for an individual grain in a combined ice check. `finite` counts the subset with over 0.0001 mm of shared length after clipping both triangles on the line where their planes meet. When present, `longest` gives `triangles`, `span_mm`, `ends_world_mm` and the midpoint `world_mm`. Length on this line does not measure penetration depth. Grazing, coplanar and enclosed surfaces can all give zero finite spans.

Repeat **landing 683** with the command at the top in a fresh folder such as `Tests/Clearance683B`. Compare the first entry in `grip` against [Windows W01](CLEARANCE-W01.md#landing-and-obstacle-interpretation). Its near pad had zero signed cylinder gap, 16 pairs, three plane flags, nearest vertex 14 and rail triangle 3072. Pad triangles 26 and 28 border the crown. The neighbouring rim vertex at X ≈ 0.00616 mm lies about 0.000101 mm across the opposite facet's extended plane. The 192-sided rail fits inside the cylinder. Expect support contact here. Inspect any positive finite span in the reopened mesh. Check the far pad at +0.925 mm and retain the ice, camera and talon fields. On unchanged wings compare the six W01 poses with 2,736 pairs, 490 detailed tests and no overlaps.

## Pickup surface distance

Use the [guarded Windows setup](#measuring-v11-feathers-toes-and-bill-on-windows) above. Keep the 1024 MiB RAM and free commit floors and 8100 MiB GPU ceiling. Use a new folder for each approved run. **The default `--only pickup` still selects 833–836.** Choose either `--half-frames` or `--quarter-frames` for subframes. Each requires at least two consecutive whole pickup pictures. Supply every integer in the interval. The study keeps the original integer keys and evaluates the reopened scene at each selected time, including both endpoints. These options and `--full-keys` apply only to pickup.

### Approach and lift on the full action

For comparison with [native feeding](BIRD-CHECK.md), `--full-keys` builds pictures **792–878 inclusive**, starting the scene at bite 834. The [Windows W02 comparison](CLEARANCE-W02.md#transfer) found different automatic curve handles near the end of a short action. At 835.5 the kernel rose 0.046793 mm with 829–837 keys and 0.085282 mm with all feeding keys. Both gave 0.336679 mm at 836. Keep the key range fixed when comparing subframes or rechecking a smaller interval.

Start with 41 samples from 826 through 836. The full action adds keying work even for a short measurement. Record elapsed time, memory and the last completed time on any interruption. Keep the trace and project private.

```powershell
& $blender @options --only pickup --frames 826 827 828 829 830 831 832 833 834 835 836 --quarter-frames --full-keys --out Tests/ClearanceFeedQ
if ($LASTEXITCODE) {throw 'Inspect the quarter-picture log and summary'}
$run = Join-Path $homeFilm 'Film\V11\Tests\ClearanceFeedQ'
$r = Get-Content (Join-Path $run 'summary.json') -Raw | ConvertFrom-Json
$rows = @(Get-Content (Join-Path $run 'poses.jsonl') | ForEach-Object { $_ | ConvertFrom-Json })
if (!$r.complete -or !$r.pickup_keys.full -or $r.pickup_keys.first -ne 792 -or $r.pickup_keys.last -ne 878) {throw 'Check feeding keys'}
if ($rows.Count -ne 41 -or $r.selected.Count -ne 41 -or $r.measured.Count -ne 41) {throw 'Incomplete trace'}
for ($i = 0; $i -lt 41; $i++) {
    $t = 826.0 + $i / 4
    $pose = $rows[$i]
    $p = $pose.pickup
    if ($t -ne $r.selected[$i] -or $t -ne $r.measured[$i] -or $t -ne $pose.frame -or $t -ne $p.evaluated) {throw 'Check time'}
    foreach ($jaw in 'Culmen', 'Mandible | Gape') {
        $j = $p.jaws.$jaw
        $w = $j.wire_plane
        $s = $j.surface
        if (!$w -or !$s -or !$j.kernel_state -or $s.lower_mm -gt $s.upper_mm -or ($s.upper_mm - $s.lower_mm) -gt .001) {throw 'Check measurements'}
        $height = $w.jaw_world_mm[2] - $p.crest_mm
        if ($w.plane_world_mm[2] -ne $p.crest_mm -or [math]::Abs($height - $w.height_mm) -gt 1e-8) {throw 'Check wire plane'}
        if ([math]::Abs([math]::Max(0.0, $height - .0001) - $w.lower_mm) -gt 1e-8) {throw 'Check wire bound'}
        [pscustomobject]@{Frame=$t; Jaw=$jaw; State=$j.kernel_state; Low=$s.lower_mm; High=$s.upper_mm;
            Height=$w.height_mm; WireBound=$w.lower_mm; Lift=$p.deck_mm; Transfer=$p.influence}
        $j.hits | ConvertTo-Json -Depth 8
    }
}
$r.review
```

For a focused follow-up retain `--quarter-frames --full-keys` and use a new folder. Select `--frames 830 831 832 833` for 13 samples across the approach or `--frames 835 836` for five across lift. To check onset, select `--frames 822 823 824 825 826` for 17 samples including one common endpoint. Selecting all integers from 822 through 836 gives 57 unique samples. Compare shared times on the same revision, including the actual `pickup.evaluated` time, the two intervals, `hits`, transfer and lift. A change in the selected samples alone should leave those poses unchanged with full keys.

### Wire height and kernel contact

* **Crest.** `pickup.crest_mm` is the maximum world Z over the reopened, evaluated wire floor at this sample. Compare with the nominal 4 mm. The existing `deck_mm` remains the kernel's signed height above the nominal plane. Each jaw's `wire_plane.height_mm` subtracts the evaluated crest from the lowest vertex Z. Linear height reaches its minimum on a triangle at a vertex. Thus `wire_plane.lower_mm` bounds separation from every wire by the positive part of that height less 0.0001 mm allowance. Zero calls for inspection. Even a negative height can put the tip between individual wires or beyond the grate.
* **Location.** `wire_plane.vertex` identifies the lowest evaluated jaw vertex. Compare `jaw_world_mm`, its mesh coordinates `jaw_local_mm` and the common upper-jaw coordinates `jaw_bill_mm`. The point directly below or above it on the infinite plane appears as `plane_world_mm` and `plane_bill_mm`. This projection need not touch a wire. The probe performs no jaw–wire triangle intersection test.
* **Contact.** Inspect each jaw's `kernel_state` alongside the original coarse warnings. `finite_crossing` requires a clipped transverse segment. `unresolved` covers other hits and intervals reaching zero. A separated interval before 833 gives `approach_clear`. From 833 through 836 `hold_target` requires the entire refined interval inside 0.002–0.008 mm and no hits. Other positive gaps give `hold_review`. A coarse zero lower bound can still accompany a confirmed positive refined gap.
* **Comparison.** The [short-key Windows study](CLEARANCE-W02.md#jaw-evidence) found 231, 238, 228, 232, 246 and 220 finite lower-jaw pairs at 830 through 832.5 in half steps. The longest at 832.5 spanned 0.068850 mm on triangles [28840, 343]. Check both jaws at every quarter, including 832.75. Compare the [834 and 836 close-ups](PRODUCT-W06.md#transfer) at the left shoulder of the grain and the opposite dark tip. Neither photograph resolves the minute gaps or the earlier approach.

### Short-key control

```powershell
& $blender @options --only pickup --frames 830 831 832 833 834 835 836 --half-frames --out Tests/ClearanceFeedShort
if ($LASTEXITCODE) {throw 'Inspect the pickup log and summary'}
$run = Join-Path $homeFilm 'Film\V11\Tests\ClearanceFeedShort'
$r = Get-Content (Join-Path $run 'summary.json') -Raw | ConvertFrom-Json
$rows = @(Get-Content (Join-Path $run 'poses.jsonl') | ForEach-Object { $_ | ConvertFrom-Json })
if (!$r.complete -or $rows.Count -ne 13 -or $r.measured.Count -ne 13) {throw 'Incomplete pickup'}
for ($i = 0; $i -lt 13; $i++) {
    $pose = $rows[$i]
    $t = 830 + $i / 2
    if ($r.measured[$i] -ne $t -or $pose.frame -ne $t -or $pose.pickup.evaluated -ne $t) {throw 'Check time'}
    foreach ($jaw in 'Culmen', 'Mandible | Gape') {
        $contact = $pose.pickup.jaws.$jaw
        $s = $contact.surface
        if (!$s -or $s.lower_mm -gt $s.upper_mm -or ($s.upper_mm - $s.lower_mm) -gt .001) {throw 'Check gap'}
        [pscustomobject]@{Frame=$t; Jaw=$jaw; Low=$s.lower_mm; High=$s.upper_mm; Tested=$s.tested}
        $contact.hits | ConvertTo-Json -Depth 8
    }
}
$r.review
```

`--half-frames` requires at least two consecutive selected pickup pictures. The command above keys 829–837 at integer pictures including handles. The reopened scene supplies all thirteen poses, including the actual [Copy Transforms](https://docs.blender.org/api/current/bpy.types.CopyTransformsConstraint.html) blend at 833.5. Read `influence` at 833 and 834 as zero and one respectively. It may be fractional between them. Through 835 compare the kernel centre and orientation against rest. From 833 compare them against the evaluated grip as well. Check `rest_error_mm` and `grip_error_mm` within 0.003 mm and the corresponding basis errors within 0.00003. Check `deck_mm` within ±0.005 mm through 835, no dip through the wire during lift and positive clearance over 0.005 mm at 836.

At [W01](CLEARANCE-W01.md#pickup-requires-review) the upper jaw returned 105 pairs and 105 plane flags per pose including [28556, 104]. The lower jaw had no hits but only a 0–0.05109 mm bound. The [revised grip](BIRD.md#windows-holds) changes the geometry of this comparison. Inspect both jaws on approach, particularly 832 and 832.5. Any finite crossing deserves review. From 833 through 836 target a full `surface` interval inside 0.002–0.008 mm on each jaw. The report flags definite gaps above 0.010 mm there and keeps the original coarse warnings. Inspect unresolved zero, borderline cases and any abrupt change in witness position. Compare the [actual feeding frames](SEEDS.md#windows-inspection) for visible contact. No sample schedule excludes motion between poses.

### Reading the two witnesses

* Each jaw retains its original interval and hit groups. A finite hit also gives `longest.bill_mm`. Under `surface`, `triangles` identifies the nearest jaw and kernel loop triangles. The two points appear as `jaw_world_mm`, `kernel_world_mm`, `jaw_bill_mm` and `kernel_bill_mm`. Bill coordinates use the current culmen's origin at BILL and axes even for the open lower jaw. `jaw_normal_bill` follows the triangle winding. `toward_kernel_bill` is a unit vector between the points for a positive lower bound. It stays null at unresolved contact.
* The distance search uses the coarse witness only to start with a real pair. A larger gap on any box axis excludes a triangle pair. For every remaining pair the search tests projected corners, edges piercing faces and all nine finite edge pairs. Each point stays on its triangle. Their separation gives an upper bound. Projecting both triangles onto that direction gives an independent lower bound. Keep the least lower and upper bounds over the search, with 0.0001 mm allowance on each side. A width above 0.001 mm fails the measurement.
* A jaw has 28,892 triangles and the pickup has 448, giving 12,943,616 potential pairs per jaw. Compare `surface.tested` after box exclusion with `surface.pairs`. Box comparisons use at most 64 × 512 entries per tile. Feature batches contain at most 1,024 pairs. The two raw triangle arrays and their boxes use about 3.4 MiB per jaw check before scratch space. [W02](CLEARANCE-W02.md#windows-receipt) took 73.02 s wall time and reached 7,810 MiB minimum free commit for 26 jaw distances. Record time and memory separately for the 82 distances at 826–836 with full keys.

## Following the five moving cameras

Use [gate.py](gate.py) for framing after the original controls above. Mark schedules each Windows process separately. Keep the memory monitor on through construction, save, reopen and sampling. Record the revision, elapsed time, private path, minimum free commit and available RAM, peak GPU use and a copy of the console. Stop at the existing guard. Keep partial evidence and report the last completed sample if memory runs short. Release always builds the [full garden](GARDEN.md) with its moving stem and airborne snow.

Every audit uses the actual [camera](ANGLES.md), bird, ice and product. Each private `gate.blend` holds a complete track plus one picture of motion on each side, even for a single control. Pass, reach, grasp and rest omit the garden. All five omit the lighting rig, mist, lettering, audio and rendering. Leave contact and triangle intersections to `check_clearance.py`. Use the [photographs](STAGE.md) and [take checks](TAKES.md) for contrast, motion blur, text and depth of field.

### Controls and order

1. Read the original landing 683 and flight 574 measurements with their matching stills. Retain the old view names. Use the Windows variables at the top of this page for the new controls.
2. Run grasp 683 below. Compare grasp 689 with the [two W03 views](BIRD-W03.md#rail-at-683-and-689). The lower angle hides most forward digits. The sharp reverse reveals them and hides the rear points. The new camera should let the viewer distinguish both feet through contact. Compare the [grain and ice](RAIL.md) in the corresponding new photographs.
3. Inspect pass 574, release 489, reach 640 and rest 701 separately with `--window N N --shutter 0`. Compare the keyed camera, the worst edges and the first surface in front of the near eye or toes. At release, check the willow against the tail. Confirm the full garden was present. Check memory and time on each control before committing to a longer run.
4. For one approved full interval, omit `--window`, set `--shutter 0.22` and choose a new output directory. Review each receipt before starting another. Use the following order to check the contacts first.

```powershell
$gateTool = (Resolve-Path 'hidden_hours\v11\gate.py').Path
$gateArgs = @('--background','--factory-startup','--disable-autoexec',
              '--python-exit-code','1','--python',$gateTool,'--','--home',$homeFilm)
& $blender @gateArgs --angle grasp --window 683 683 --shutter 0 --out Tests/GateGrasp683A
if ($LASTEXITCODE) {throw 'Inspect the gate console and failure phase'}
$run = Join-Path $homeFilm 'Film\V11\Tests\GateGrasp683A'
$r = Get-Content (Join-Path $run 'summary.json') -Raw | ConvertFrom-Json
if (!$r.complete -or $r.samples -ne 1 -or $r.measured[0] -ne 683) {throw 'Incomplete control'}
$r.limits.All
$r.clipped
$r.sight.'Near | I | Hallux'
Get-Content (Join-Path $run 'gate.jsonl') | ForEach-Object {
    $row = $_ | ConvertFrom-Json
    $row.rays.'Near | I | Hallux'.cap
}
```

| `--angle` | Lens | Pictures inclusive | Pictures | Default samples | Main comparison |
|---|---:|---|---:|---:|---|
| grasp | 100 mm | 668–692 | 25 | 75 | Near load at 682, far load at 684 and six forward talons at 689 |
| reach | 100 mm | 609–667 | 59 | 177 | Both plantar pads, extending digits and opposing points as the rail enters |
| rest | 132 mm | 693–719 | 27 | 81 | Low wing, folded fan, eye and blink around 717 |
| pass | 128 mm | 538–608 | 71 | 213 | Both wing extremes, beak lead and near pupil |
| release | 98 mm | 480–537 | 58 | 174 | Feet leaving the stem and the first complete extension |

A full set covers **240 pictures and 720 samples** at the default shutter. `--window FIRST LAST` selects consecutive integers inside one angle. The default `--steps 2` samples opening, centre and close at offsets −0.11, 0 and +0.11 picture. `--steps 4` adds both midpoints for a suspect interval. `--shutter` accepts 0 through 1 picture. Zero measures only the centre. The lens at 537.11 is still release. The lens at 537.89 is already pass. There is no interpolation across an edit.

### Deciding what to inspect

* **Coverage.** Check the exit status, `complete`, `selected`, `measured`, `samples`, offsets and camera against the table or requested subset. Compare the source and edit hashes across the set. Each `gate.jsonl` row gives the integer picture, requested time, actual evaluated time, camera, edge measurements, ray observations and elapsed seconds. Source, project and trace digests identify that run. Completion reports coverage only.
* **Edges.** Read `limits.All` and each group in `limits`. Each edge names the mesh, zero-based evaluated vertex, signed distance in native pixels, picture and fractional time. Half those distances apply at 1920 × 804. Inspect every negative margin and depth clip in `clipped`. The trace gives the per-object measurements for the affected sample. A fully depth-clipped object has no projected edges. The flight views measure the body, face, eyes, bill, coverts, both sets of ten primaries and nine secondaries, twelve tail feathers and both feet. The separate fine contour fields remain available to sight rays. The macros measure each complete digit and the pad through 3.18 mm of rest height. All views isolate each terminal claw as well.
* **Sight lines.** [Blender scene rays](https://docs.blender.org/api/5.1/bpy.types.Scene.html#bpy.types.Scene.ray_cast) start at the near plane and test the segment to a mesh landmark. Look in `sight` for `exceptions` by probe, outcome and first object. Inspect the first and last times in the trace and check intervening samples for gaps. In flight, check `Near | Iris and cornea` for a wing crossing its centre or pupil. Expect the far cheek to hide much of the opposite eye. Check the bill and the web just inside every flight feather tip. For both feet inspect each `cap`, the cushion and the extra integer probes along the nail. A `covered` hit names the intervening mesh. A `proximal` hit reached the same toe before its terminal rings. Read `cap_rings` from 0 at the last scute to 44 at the point. A low ring can mask the point even when the ray reaches the same claw.
* **Limits of the evidence.** `same_region` counts hits on the requested mesh or terminal section. `ahead_mm` gives the distance along the ray from first hit to landmark. Review misses, unknown faces and out-of-frame probes. A mesh can project outside the gate while hidden by another surface. Rays also intersect transparent geometry. Neither result alone describes the visible silhouette. Check the clean frame, especially the pupil during a blink, the folded wing and the far talons behind wood. No finite sample grid rules out motion between samples.
