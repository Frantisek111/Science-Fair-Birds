# Great tit W05 | Windows inspection

## Leading fold at 574

![Under](review/bird-w05-under.jpg)

The [W04 underside](review/bird-w04-under.jpg) exposed an angular elbow with a sawtooth edge on one side and crossed pale roots on the other. The new fold covers both rows. A continuous dark triangle joins shoulder and wrist. Compared with the rounded transition in the [landing photograph](https://commons.wikimedia.org/wiki/File:Great_tit_landing.jpg), it narrows abruptly at x 800, y 195. Two slivers around x 550, y 150 and a repeated stack of pale coverts remain visible. This close crop excludes the outer tips.

![Flight](review/bird-w05-flight.jpg)

The [W04 Flight](review/bird-w04-flight.jpg) elbow had an abrupt inside corner. At the same scale W05 fills it without exposing background. The fold reads as a dark wedge and a small upright projection remains above it. Both fans fit comfortably. The closed inner fan and separated outer feathers follow the [approach reference](https://commons.wikimedia.org/wiki/File:Parus_major_in_flight_01.jpg), but the pale near tips nearly disappear against neutral gray. The far fan retains clearer spacing. Its brighter inner edge now draws the eye.

![Fold](review/bird-w05-fold.jpg)

At 701 the white bar reads continuously and the dark gap below the raised olive strip in [W04 Fold](review/bird-w04-fold.jpg) closes. A rounded triangular olive-blue panel remains at x 880, y 380. A short black sliver is still visible along the lower edge around x 845, y 445. The wing clears the curled feet and the narrow primary tips remain separated below the tail. These sharp poses cannot establish continuity or exclude a reversal during folding.

## Eye and folded shoulder

![Head](review/bird-w05-head.jpg)

At 411 the rear upper lid masks a little more of the cornea. Short feather tips interrupt its upper contour and the glint is clipped slightly along its upper edge. One angular reflection, a dark pupil and a fine brown iris remain visible. The rim still looks round beside the [reference eye](https://commons.wikimedia.org/wiki/File:Great_tit_(Parus_major),_North_Rhine-Westphalia.jpg). The white cheek sweeps toward the bill without visibly crossing the eye. The isolated olive tab in [W04](BIRD-W04.md) has gone. A small blue point remains near the white bar. Fine ends break up the bar, though several pale primary edges still stop close together.

![Blink](review/bird-w05-blink.jpg)

At 393 the glint disappears. The lid still reads as a dark rounded dome. A faint horizontal join and a short upper arc of points are visible, but I cannot trace a single seam from corner to corner. The still cannot rule out small corneal leaks or show the sliding arc. The assigned Blink command adds only the frame to Head, so depth of field remains active. The tracked 148 mm f/14 camera focuses at 439.0 mm here and 429.0 mm at 411.

In the matched 411 glint patch (x 1153–1180, y 320–339), the count of pixels at or above 100 fell from 219 in [W04 Head](review/bird-w04-head.jpg) to 157. Peak intensity remained 191. The corresponding 393 patch shifted with the eye to x 1143–1170, y 326–345. Its maximum was 70 with no pixels reaching 100. Measurements use Pillow L on the upper eight bits of the RGB16 originals, inclusive coordinates from top left.

![Front](review/bird-w05-front.jpg)
![Profile](review/bird-w05-profile.jpg)

At 411 compare [W04 Front](review/bird-w04-front.jpg) and [W04 Profile](review/bird-w04-profile.jpg). The olive ends now blend into the slate shoulder. The row of paired notches below the bar is much less conspicuous. The pale edges still form parallel steps, especially at the outer tips. The [side portrait](https://commons.wikimedia.org/wiki/File:Parus_major_poised.jpg) shows a more continuous sweep. A dark shelf remains beneath the lower coverts. The eye stays distinct from the cap in both views. The hock cuff has a longer swept tuft behind the near shank. Profile superimposes the legs, while Front separates them.

## Grip and frost

![First contact](review/bird-w05-683.jpg)
![Settled grip](review/bird-w05-689.jpg)

At [683](review/bird-w04-683.jpg) the near heel retains a tight contact shadow. The rear toe arcs away from its shadow toward the tip. The far foot looks raised but its nominal 0.925 mm clearance cannot be measured from this defocused projection. At [689](review/bird-w04-689.jpg) the two rear claws wrap down, the near toe shadow draws in and the belly fringe overlaps the upper shank. No wing edge enters the grip crop. The crown retains a broad pale sheen and fine longitudinal grain under the broken frost. Outer chips soften in both side views.

Mean absolute W04 to W05 differences in grayscale levels at 683 / 689 were 1.768 / 1.857 on the lower shank (x 1020–1099, y 255–354), 0.084 / 0.112 on the near heel (x 1060–1149, y 380–441) and 0.033 / 0.061 on the rail (x 673–798, y 574–619). These describe image changes, without proving identical geometry.

![Toes](review/bird-w05-toes.jpg)

Compared with [W04 Toes](review/bird-w04-toes.jpg) the larger shields have less even spacing on the near shank. Several parallel lines still stand out above the transition into the smaller oval heel cells. The swept hock cuff softens the upper join. The far shank is too dark for a comparable scale check. Three forward toes are distinguishable on each foot. Two adjacent claw tips overlap in each group and the far outside claw stands off the rail. The side views resolve the two rear hooks better. Narrow shadows remain beneath the near pad and inside toe. Separate ice fragments silhouette against gray. Their motion and individual claw clearances need separate checks.

All three grip logs report 17 frost objects, 19,457 vertices, 35,062 triangles, 814 fixed roots, a dry half-width of 7.750 mm and near / centre / far relief of 0.744 / 0.331 / 0.511 mm. These match W04.

## Windows evidence

Clean isolated Science-Fair-Birds checkout on Windows Win32NT, branch `indy/video/frantisek111`. Held revision `3221e8609fc91317b618ef3be95b21a9afa9c676` through all ten studies. Private V11 Library present. Blender 5.1.2, Cycles OptiX, RTX 4060 Laptop GPU on driver 617.14. Free / total MiB at preflight were 8755 / 32454 RAM, 8776 / 58433 commit and 5907 / 8188 GPU. Disk free 88,952,938,496 bytes. Serial processes with 1024 MiB RAM and commit floors and an 8100 MiB GPU limit. System-wide samples can miss brief peaks.

| Folder | Build and reopen s | Render s | Wall s | Min RAM free MiB | Min commit free MiB | Peak GPU used MiB |
|---|---:|---:|---:|---:|---:|---:|
| Under | 45.795 | 2.423 | 53.58 | 7217 | 5689 | 3103 |
| Head | 45.393 | 2.568 | 51.88 | 7254 | 5425 | 3541 |
| Blink | 45.273 | 2.861 | 52.25 | 7242 | 6266 | 3135 |
| 683 | 53.737 | 6.249 | 64.38 | 6568 | 4365 | 3943 |
| 689 | 52.621 | 6.262 | 63.20 | 6675 | 4587 | 3537 |
| Flight | 43.929 | 2.215 | 49.97 | 7329 | 6584 | 3103 |
| Fold | 45.274 | 1.847 | 50.72 | 7352 | 6572 | 2591 |
| Front | 46.565 | 2.203 | 52.72 | 7244 | 5801 | 3135 |
| Profile | 45.442 | 2.430 | 52.33 | 7253 | 5868 | 3135 |
| Toes | 53.142 | 4.779 | 61.86 | 6756 | 4727 | 3537 |

Each fresh private folder under `Film/V11/Tests/Bird05/` contains a project named by kind, a six-digit RGB16 PNG and study.json. Logs and memory CSVs sit alongside. All ten builds reopened with automatic scripts disabled and exited zero without a split. Verified project, image, source and MapV2 hashes. All nine W04 pairs match camera including focus, frame, image settings, neutral light, sharp flag and exposure. Exposure −0.36, shutter zero. Inspected unlettered JPEGs at native width, quality 97, 4:4:4 with source metadata removed. These checks cover isolated poses only. No daylight, motion sweep or sequence was run.

Recorded commands use the [W02 PowerShell base](BIRD-W02.md). Use fresh folders for any later comparison.

```powershell
& $blender @base --out Tests/Bird05/Under --light neutral --kind flight --frame 574 --component bird --width 1600 --samples 16 --sharp --camera -.244 -.295 .113 -.373 -.005 .179 -.373 -.005 .172 100 19
& $blender @base --out Tests/Bird05/Head --light neutral --kind portrait --component bird --width 1920 --samples 20
& $blender @base --out Tests/Bird05/Blink --light neutral --kind portrait --component bird --width 1920 --samples 20 --frame 393
& $blender @base --out Tests/Bird05/683 --light neutral --kind feet --component grip --frame 683 --width 1920 --samples 20
& $blender @base --out Tests/Bird05/689 --light neutral --kind feet --component grip --frame 689 --width 1920 --samples 20
& $blender @base --out Tests/Bird05/Flight --light neutral --kind flight --frame 574 --component bird --width 1600 --samples 16 --sharp
& $blender @base --out Tests/Bird05/Fold --light neutral --kind flight --frame 701 --component bird --width 1600 --samples 16 --sharp
& $blender @base --out Tests/Bird05/Front --light neutral --kind portrait --component bird --width 1920 --samples 20 --camera -1.35 -.575 .149 -1.546 .12 .112 -1.52 .105 .124 105 16
& $blender @base --out Tests/Bird05/Profile --light neutral --kind portrait --component bird --width 1920 --samples 16 --camera -1.546 -.602 .142 -1.546 .12 .112 -1.52 .105 .124 105 16
& $blender @base --out Tests/Bird05/Toes --light neutral --kind feet --frame 689 --component grip --width 1920 --samples 20 --sharp --camera .057 -.184 .100 .001 -.003 .0015 .005 -.011 -.002 100 19
```
