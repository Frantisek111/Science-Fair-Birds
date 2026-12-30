# Hands W02 | Windows inspection

**Revise the left hand before approval.** All seven isolated studies saved, reopened and rendered. The right thumb clears the deck and the hands clear each other. The supporting hand still intersects itself and enters the case. The left hand also folds through itself outside the desk crop.

## Phone at 75 mm and tap at 100 mm

![Hover at 1212](review/hand-w02-1212.jpg)
![Touch at 1214](review/hand-w02-1214.jpg)
![Loaded index in profile](review/hand-w02-tap.jpg)

The opposed grip and independent tapping index follow the two-handed condition in [Lehmann and Kipp](https://michaelkipp.de/publication/LehmannKipp18.pdf#page=3). The thumbs now separate visibly. The right webs look smoother than [W01](HAND-W01.md), though the thumb is spread widely. The left index folds sharply over the middle finger. The right cuff encloses the wrist. The lower crop hides the left wrist.

At 1214 the supporting thumb, index and middle pad gaps are +0.0045, 0 and 0 mm. The right pad lateral error is 0.0001 mm. Despite those contacts the nearest left skin (Studio relief) enters the analytical case by 0.192 mm across 1211–1215. Left nail clearance is 4.917 mm. Both **Left case_mm** and **left_self** remain flagged throughout.

| Picture | Right case gap mm | Right nail to case mm |
|---|---:|---:|
| 1211 | 5.877 | 10.037 |
| 1212 | 2.140 | 6.300 |
| 1213 | 0.323 | 4.484 |
| 1214 | 0 | 3.061 |
| 1215 | 0 | 3.611 |

The profile shows a short flattened underside and distinct nail wall. A broad white highlight makes the plate look polished. Fine texture is visible beside the nail and over the joint. The [finger pad study](https://eprints.whiterose.ac.uk/id/eprint/116164/1/SRT%202017%20Measuring%20Finger-Pad%20Contact%20Area%20ARC.pdf) distinguishes contact area from the appearance of the pad. The stills give no force or pressure estimate. Blanching is difficult to separate from lighting.

## Desk at 60 mm and Enter at 100 mm

![Enter at 1382](review/hand-w02-1382.jpg)
![Release at 1396](review/hand-w02-1396.jpg)
![Enter profile](review/hand-w02-enter.jpg)

The 60 mm view clips the wrist and hides the loaded pad. Thumb and little finger have distinct postures as in the [keyboard study](https://stacks.cdc.gov/view/cdc/185811/cdc_185811_DS1.pdf#page=9), though the change at release is small. The profile shows skin lowest, a flat fingertip and lifted adjacent fingers. The nail edge appears clear. The receipt gives the minimum over the whole hand, with skin nearest Enter. It does not give a separate nail-to-key distance. At 1382 the active pad lateral error is 0.0001 mm. Thumb 3 at (126.249, −19.267, 14.305) mm clears the 11.5 mm palm rest by 2.805 mm, up from −2.372 in W01. **left_self** remains flagged at all six desk samples.

| Picture | Right deck mm | Enter mm | Nearest other key mm |
|---|---:|---:|---:|
| 1381 | 4.305 | 0 | 8.653 |
| 1382 | 2.805 | 0 | 7.153 |
| 1383 | 3.555 | 0 | 7.903 |
| 1395 | 9.518 | inactive | 12.820 |
| 1396 | 9.671 | inactive | 12.974 |
| 1397 | 9.697 | inactive | 13.000 |

## Control and crossings

![Open control](review/hand-w02-open.jpg)

The open pair has continuous wrist joins, visible tendon shading and narrow nail borders. The cuffs and fingers look very symmetrical. A reddish band crosses both sets of knuckles. The close views show fine, fairly uniform grain without an obvious hair or mirror seam. Motion stability and physical pore scale are unverified.

Neutral left self / right self / between counts are 0 / 0 / 0 in the open log and every animated row. Posed right self and between are zero throughout. These are intersecting triangle pairs under [collision.py](collision.py), with exceptions described in [HUMAN.md](HUMAN.md). W01 counted polygon overlaps. Neither count measures depth.

| Window | Left self per picture | Peak left web ratio | Peak right web ratio |
|---|---:|---|---|
| 1211–1215 | 308 | Thumb/index 2.429 | Thumb/index 2.088 |
| 1381–1383 | 2030 | Middle/ring 4.026 | Index/middle 1.595 |
| 1395–1397 | 2030 | Middle/ring 4.026 | Index/middle 1.368 |

At 1214 the four reported groups are index 1 / middle 1 (137 near −232.31, −163.74, 157.75 mm), index 1 / index 2 (77), index 1 / itself (36) and middle 1 / itself (25). At 1382 they are middle 2 / ring 1 (322 near −352.46, −271.10, 103.90 mm), index 1 / middle 1 (262), little 1 / middle 3 (261) and little 1 / middle 2 (247). Inspect the left pinch and the curled resting pose separately. Preserve the right index targets. The analytical checks omit actual devices and between-frame motion.

## Reproduction and integrity

Clean isolated Science-Fair-Birds Windows checkout `693a1877377a7a67ccd39a62580074b8e39b9bd9`. Blender 5.1.2 OptiX, RTX 4060 Laptop GPU, driver 617.14. Free / total MiB at preflight were 9081 / 32454 RAM, 8423 / 58433 commit and 5886 / 8188 GPU. Disk free 92150226944 bytes. Across serial runs minimum free RAM 8347 MiB, minimum free commit 6940 MiB and sampled peak GPU use 3188 MiB.

Use the [W01 PowerShell base](HAND-W01.md#reproduction-and-integrity) with factory startup and automatic execution disabled. Under private `Film/V11/Tests/Hand02/` each named directory holds the kind’s blend, six-digit RGB16 PNG and study.json. Logs and memory CSVs are adjacent. Wall seconds in command order were 31.98, 32.09, 28.83, 29.55, 16.67, 30.92 and 29.44.

```powershell
$hands = @('--width','1600','--samples','16','--component','hands','--light','neutral','--sharp')
& $blender @base @hands --out Tests/Hand02/1214 --kind phone --frame 1214
& $blender @base @hands --out Tests/Hand02/1212 --kind phone --frame 1212
& $blender @base @hands --out Tests/Hand02/1382 --kind desk --frame 1382
& $blender @base @hands --out Tests/Hand02/1396 --kind desk --frame 1396
& $blender @base @hands --out Tests/Hand02/open --kind desk --frame 1396 --open-palms --camera 0 -0.235 1.335 0 0 0.061 0 0 0.061 60 14
& $blender @base @hands --out Tests/Hand02/tap --kind phone --frame 1214 --camera -0.580 -0.157 0.217 -0.1845 -0.0975 0.198 -0.1845 -0.0975 0.198 100 18
& $blender @base @hands --out Tests/Hand02/enter --kind desk --frame 1382 --camera -0.215 0.010 0.052 0.1564 0.050 0.0113 0.1564 0.050 0.0113 100 18
```

All project, PNG, code and MapV2 hashes matched receipts. Repeated hand measurements matched exactly across the two lens pairs and shared frame 1213. The [CC0 Studio input](HAND-INTAKE.md) bundle measured SHA-256 `3c121505651140ceb4d69fd1d8923f7788ffadd81672f5be14845a5f2c75c137`. All seven reopened studies reported one external [CC0 skin image](SKIN-INTAKE.md), 1040257 bytes. The local 3693 × 2462 JPEG matched the digest in HUMAN.md. Only the seven clean CGI views were exported as 1600 × 670 quality 97 JPEGs, 4:4:4, with descriptive metadata removed.
