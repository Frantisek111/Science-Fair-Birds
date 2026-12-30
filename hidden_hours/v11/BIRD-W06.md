# Great tit W06 | Matched Windows views

## Folded wing at 411

[Profile](review/bird-w06-profile.jpg) and [Front](review/bird-w06-front.jpg) show the long pale margins converging over the tail. Compare the blunt stack in [W05 Profile](review/bird-w05-profile.jpg). The new tips make a much narrower wedge. The evenly spaced light lines still look combed beneath the white bar. The legs line up in Profile and separate in Front. At the [portrait scale](review/bird-w06-head.jpg) the short upper brow breaks the rim, but the eye still reads as round with an angular reflection.

![Back at 411](review/bird-w06-back411.jpg)

The overhead view reveals a triangular opening near (870,370) between far wing, tail and rump. The pixel there matches the neutral background. The far tip overlaps the tail in projection and the two wings remain visibly separate. An image cannot prove clearance. Check [the surface measurements](CLEARANCE.md) before approving the fold.

## Blink

[Open](review/bird-w06-open.jpg) at 411 shows a dark brown iris and a white rectangular highlight. The upper feather ends look cut square at this magnification. [392](review/bird-w06-eye392.jpg) clips the reflection. [393](review/bird-w06-eye393.jpg) covers it completely. The closed surface shows fine vertical bands and a broken hairline seam without a visible iris leak. [394](review/bird-w06-eye394.jpg) exposes a narrower slit than 392 and the highlight remains covered. In the 165 mm RGB16 prints decoded to Pillow L, the count above 125 in x 820–1079, y 240–539 is 4,123 / 734 / 0 / 0 respectively.

The [148 mm blink](review/bird-w06-blink.jpg) still looks like a rounded dark bead at normal scale. In the matched [W05](review/bird-w05-blink.jpg) and W06 JPEG eye crops (990,170) to (1340,480) the mean absolute RGB difference is 0.30 on a 0–255 scale. The broad bands were present before this wing change.

## Breast at 1068

[Sensor](review/bird-w06-sensor.jpg) uses the 13 mm feeder lens. [Axis](review/bird-w06-axis.jpg) moves back by 105/13 along the same axis at 105 mm. The near lens enlarges the head and extends the flare down the breast. Both show a dark rounded V, then a nearly parallel stripe down to a level hem. Both leave little thigh cover over the shanks. These neutral studies exclude the cabinet. Keep the actual [daylight exposure](GARDEN-W04.md) for the phone.

| Row from top | Sensor dark / breast px | Axis dark / breast px |
|---|---|---|
|410|172/224 (77%)|137/199 (69%)|
|430|130/220 (59%)|95/196 (48%)|
|450|82/212 (39%)|58/194 (30%)|
|470|61/192 (32%)|49/177 (28%)|
|480|60/183 (33%)|48/164 (29%)|

In each original decoded to 8-bit RGB, find yellow by red minus blue ≥16 between x 810 and 1109. Divide the gap between the inner yellow edges by the inclusive span of the outer edges. Thresholds 10–24 move the row 470 results to 31–33% and 27–29%. The rows measure projected width, with different anatomical heights possible. Even the distant stripe appears wider than the approximate sixth to fifth in the [male photographs](refs/BREAST.md). Test a smaller flare and narrower central stripe under the same light before attributing the width to perspective alone.

## Wrist at 574

[Flight](review/bird-w06-flight.jpg) retains both fans. Pale near tips still lose contrast against grey. The dark upright projection above the near wrist remains. [Under](review/bird-w06-under.jpg) shows fuller coverage and more irregular shading below the bend than [W05](review/bird-w05-under.jpg). There is still an abrupt waist near (800,195), two small pale slivers around x 550, y 150–190 and a stack of remarkably similar short coverts. The shoulder stays joined to the body. Under crops the ends by design.

## Closing at 701

[Fold](review/bird-w06-fold.jpg) shows tips still spread below the tail, clear of the curled toes. The white bar stays continuous. The olive triangle above the blue coverts and the short black sliver underneath persist from [W05](review/bird-w05-fold.jpg). [Side701](review/bird-w06-side701.jpg) resolves a dark line beneath the coverts and a second gap-like line next to the shank. This angle crops the longest primaries at the bottom. Use Fold for their full silhouette.

## Settled at 719

[Rest](review/bird-w06-rest.jpg) reads as a closed wing over a slightly lowered tail. [Side719](review/bird-w06-side719.jpg) shows a pointed dark feather projecting left above the tail near (480,371). [Back719](review/bird-w06-back719.jpg) again shows a triangular background opening near (720,310) and a narrow dark feather across the far tail edge. The long tail remains exposed beyond both fans. Check that asymmetry in the rig. These six static poses establish neither collision clearance nor smooth motion.

## Windows receipt

Clean isolated Science-Fair-Birds on Windows, branch `indy/video/frantisek111` at `eab73434e8619f5f67428ed9b805dfd64974202c` throughout. Blender 5.1.2, Cycles OptiX, RTX 4060 Laptop GPU, driver 617.14, 5,907 of 8,188 MiB GPU memory free before work. RAM 8,948 of 32,454 MiB free, commit 8,888 of 58,433 MiB available and 87.0 GB free disk. Private Film/V11/Library present. Compared the MapV2 digest with the prior day study.

Use the [VIEWS instructions](VIEWS.md) and [stage variables](STAGE.md) with the following two commands per row. All outputs are under `Film/V11/Tests/Bird06`. Each Pose folder contains the original kind-named project and study.json. Each Check folder holds Views.blend, views.json and the named prints.

```powershell
$group = 'Tests/Bird06'
$extra = if ($n -gt 411) { @('--sharp') } else { @() }
& $blender @base --light neutral --component bird --build-only --frame $n --kind $kind --width $width --samples $samples @extra --out "$group/Pose$n"
# Check success and memory before opening a fresh process.
$views = (Resolve-Path 'hidden_hours/v11/viewpoints.py').Path
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python $views -- --home $homeFilm --input "$group/Pose$n" --out "$group/Check$n"
```

| Frame | Kind | Width | Samples | Build and reopen s | Individual print seconds in order |
|---|---|---:|---:|---:|---|
|411|portrait|1920|20|44.991|Head 2.789, Profile 1.942, Front 1.827, Open 3.318, Back411 2.634|
|393|portrait|1920|20|46.355|Blink 2.640, Eye392 3.277, Eye393 3.640, Eye394 3.445|
|1068|capture|1920|20|44.543|Sensor 2.279, Axis 1.681|
|574|flight|1600|16|45.245|Flight 2.182, Under 2.104|
|701|flight|1600|16|46.538|Fold 2.184, Side701 1.597|
|719|flight|1600|16|44.010|Rest 1.961, Back719 1.728, Side719 1.630|

Twelve serial processes completed. Sampled minima were 6,965 MiB free RAM and 5,263 MiB available commit. Peak sampled GPU use was 3,543 MiB. The guard stops below 1,024 MiB RAM or commit or above 8,100 MiB GPU use. Each build reopened. Each camera copy reopened with matched optics. Checked study and views receipts against code, clock, exposure, settings, original project, Views.blend and all 18 RGB16 PNGs using SHA-256 for file signatures. Decoded every print and its native 1920 × 804 or 1600 × 670 JPEG at quality 97 with 4:4:4 sampling and no personal metadata. Only these unlettered technical images and this report enter Git.
