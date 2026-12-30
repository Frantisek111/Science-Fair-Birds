# Great tit W04 | Windows inspection

## Portrait at 411

![Head](review/bird-w04-head.jpg)

The [W03 portrait](BIRD-W03.md) had a smooth olive patch and a hard dark shelf below the blue shoulder. Fine swept strands now cover the upper back. The lower edge rounds into the flank with a narrower shadow. A small isolated olive tab remains beside the white bar. The bar is less scalloped, with fine loose ends. Several pale primary edges break at conspicuously similar angles. The [side photograph](https://commons.wikimedia.org/wiki/File:Parus_major_poised.jpg) shows a more continuous sweep.

The ear patch changes direction across the cheek and tapers toward the bill. The lid meets the cheek more closely, but looks quite round beside the [reference eye](https://commons.wikimedia.org/wiki/File:Great_tit_(Parus_major),_North_Rhine-Westphalia.jpg). The rectangular light reflection persists. The bill has a narrow pale line and a subdued upper highlight. No blink or head-on eye clearance was tested.

![Profile](review/bird-w04-profile.jpg)

The long folded feathers now sit closer to the tail. The pale edges still read as parallel layers with abrupt stops. A small fringe breaks up the shank entry at the belly. The two feet overlap almost completely in this projection.

![Front](review/bird-w04-front.jpg)

The oblique Front separates the legs. It also exposes a staircase of bright edges at the folded tips, the olive tab and a dark ledge under the shoulder. The white cheek has convincing directional changes around the eye.

## Wing attachment

![Flight](review/bird-w04-flight.jpg)
![Under](review/bird-w04-under.jpg)

At 574 the W03 hook hugs the leading edge more closely. The opposite projection is less conspicuous. Both wings fit in Flight. The near pale tips almost disappear against gray, while the far fan is broader with visible gaps. Compare the asymmetry and separated tips in the [landing photograph](https://commons.wikimedia.org/wiki/File:Great_tit_landing.jpg).

Under now frames the raised wing instead of the feet, so use Flight for the matched comparison. The shoulder sits on the back without a visible air gap. The dark arm still makes a near right angle. At native width a row of dark teeth projects along the right edge of the upright section. On the left, pale covert roots cross in a regular ladder. The wrist looks connected, but this repetition and the squared ends of several secondaries are conspicuous. The crop excludes the outer tips.

![Fold](review/bird-w04-fold.jpg)

At 701 the near wing hangs below the tail and ends in narrow separated points. A raised olive strip and triangular pale blue patch above the bend persist. These sharp poses cannot establish how the joint reads in motion.

## Grip and bamboo

![683](review/bird-w04-683.jpg)
![689](review/bird-w04-689.jpg)

At 683 the warm near heel shows smaller rounded scales. Strong transverse striping has receded since W03. The transition into the dark claw is smoother, possibly too smooth on the shank. The near contact shadow holds. The far foot looks raised but defocus prevents measuring the nominal 0.925 mm gap from the image. At 689 both rear toes curl down and the near claw turns back toward the rail. Some faint bands and abrupt edges remain above the tapering horn. Belly fringe hides the upper join.

![Toes](review/bird-w04-toes.jpg)

The sharp oblique angle separates three forward toes on each foot. There is a thin dark shadow under the near pad and along the inside toe. Adjacent dark claw tips overlap in projection. The outer far claw stands clear of the rail. The broad bands on the lower near shank still look evenly spaced. Several chips silhouette against gray. A still cannot distinguish flying chips from suspended ones.

The [installed feeder](https://cdn.shopify.com/s/files/1/0782/9346/7416/files/Feeder_Bamboo5.6_480x480.jpg?v=1697612277) shows the pale round rail but lacks detail for matching fibre width. W04 has clearer lengthwise grain below the broken clusters of ice. A broad cream band remains on the crown. I see no continuous seam on the exposed side. The underside is hidden. Outer chips soften in both side views. The [frost photograph](https://all-creatures.org/pica/frost-05a.html) is useful for comparing cluster edges.

In the same PNG patch below the frost (x 673–798, y 574–619 inclusive from top left, Pillow 8-bit L), mean absolute difference between adjacent rows rose from 0.798 to 1.402 at 683 and 0.804 to 1.401 at 689. Between columns it rose from 0.301 to 0.400 and 0.321 to 0.413 respectively. Median intensity fell from 154 to 149 and 148. This measures local contrast only.

All three reopened grip projects resolved six linked image nodes to three external files with Polish, Surviving relief and Vessel profile labels. Each had 17 frost objects, 19,457 vertices, 35,062 triangles, 814 fixed roots and a 7.750 mm dry half-width. Cluster peaks measured 0.744, 0.331 and 0.511 mm. All 15 checked spans crossed the surface with bottoms −0.112 to −0.041 mm and tops 0.086 to 0.261 mm.

## Windows evidence

Clean isolated Science-Fair-Birds checkout on Windows Win32NT, branch `indy/video/frantisek111`, revision `6d653ec5a6bd6397455df4761188ef2a1f1d332a`. Blender 5.1.2, Cycles OptiX, RTX 4060 Laptop GPU, driver 617.14. Initial free/total MiB were 5974/8188 GPU, 9028/32454 RAM and 8948/58433 commit. Disk free was 90,274,783,232 bytes. Private `Film/V11/Library` present. One Blender job at a time, with stop thresholds below 1024 MiB available RAM or commit, or above 8100 MiB GPU use. No guard trips or split required. Memory figures are sampled system values.

| Folder | Wall s | Render s | Min RAM free MiB | Min commit free MiB | Peak GPU used MiB |
|---|---:|---:|---:|---:|---:|
| Head | 51.12 | 2.845 | 7397 | 5904 | 3060 |
| Profile | 49.62 | 2.759 | 7410 | 5508 | 3466 |
| Flight | 50.41 | 2.214 | 7437 | 6610 | 2474 |
| Fold | 49.98 | 1.717 | 7466 | 6608 | 2306 |
| 683 | 61.86 | 6.183 | 6833 | 4931 | 3464 |
| 689 | 61.25 | 6.112 | 6857 | 4960 | 3464 |
| Front | 50.75 | 2.376 | 7352 | 5902 | 3062 |
| Under | 51.59 | 2.548 | 7202 | 5607 | 2464 |
| Toes | 60.97 | 5.327 | 6819 | 4924 | 3464 |

Each private `Film/V11/Tests/Bird04/<folder>/` contains the reopened project named by kind, six-digit RGB16 PNG and study.json. Logs and CSV samples sit beside the folders. Verified project, image, code and MapV2 clock hashes. All views except Under matched W03 camera, frame, settings, light, sharp flag and exposure. Inspected native-width JPEGs at quality 97, 4:4:4 with source metadata removed. These nine unlettered technical studies cover single poses only.

Use the [W02 PowerShell base](BIRD-W02.md) with factory startup and automatic scripts disabled. Recorded arguments follow. Choose unused output folders for any repeat.

```powershell
& $blender @base --out Tests/Bird04/Head --light neutral --kind portrait --component bird --width 1920 --samples 20
& $blender @base --out Tests/Bird04/Profile --light neutral --kind portrait --component bird --width 1920 --samples 16 --camera -1.546 -.602 .142 -1.546 .12 .112 -1.52 .105 .124 105 16
& $blender @base --out Tests/Bird04/Flight --light neutral --kind flight --frame 574 --component bird --width 1600 --samples 16 --sharp
& $blender @base --out Tests/Bird04/Fold --light neutral --kind flight --frame 701 --component bird --width 1600 --samples 16 --sharp
& $blender @base --out Tests/Bird04/683 --light neutral --kind feet --component grip --frame 683 --width 1920 --samples 20
& $blender @base --out Tests/Bird04/689 --light neutral --kind feet --component grip --frame 689 --width 1920 --samples 20
& $blender @base --out Tests/Bird04/Front --light neutral --kind portrait --component bird --width 1920 --samples 20 --camera -1.35 -.575 .149 -1.546 .12 .112 -1.52 .105 .124 105 16
& $blender @base --out Tests/Bird04/Under --light neutral --kind flight --frame 574 --component bird --width 1600 --samples 16 --sharp --camera -.244 -.295 .113 -.373 -.005 .179 -.373 -.005 .172 100 19
& $blender @base --out Tests/Bird04/Toes --light neutral --kind feet --frame 689 --component grip --width 1920 --samples 20 --sharp --camera .057 -.184 .100 .001 -.003 .0015 .005 -.011 -.002 100 19
```
