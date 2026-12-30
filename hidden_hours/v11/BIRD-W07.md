# W07 | Great tit in six poses

The narrower breast stripe and the continuous closed lid hold up in matched views. The new upper tail cover closes the conspicuous opening at 411. The nearly vertical blue edge on the near wing and the constriction at the raised wrist still draw attention. These are isolated technical stills. Motion, loaded grip, cabinet occlusion and final lighting remain outside this check.

## Shoulder and tail at 411

Compare [Head](review/bird-w07-head.jpg) with [W06](BIRD-W06.md). The straight edge switches surfaces within four pixels. At x931 from y675 through 740 the sampled hits are elbow marginals, elbow skin, then wrist marginals twice. At x935 all four rays hit body layers. Soften the joint outline across both segments. Changing a single covert would leave exposed skin in the middle row.

On Profile the pale band around x960–1100, y260–405 tapers into a narrow fan. Counts above Pillow L 140 across that strip at y295,335,385 changed from 19,18,21 to 15,26,14. The pale tips are staggered and continuous with some regular comb spacing below. Front separates the legs that align in Profile. In Back411, the former grey triangle at (870,370) changed from RGB 95/99/103 to 63/86/104. Steel-blue rows now extend over the base of the tail between the converging wings. Their spacing and repeated dark strokes look regular. A dark point crosses the far edge and the rest of the tail projects clear. A projection alone cannot establish penetration.

## Eyelid

At 165 mm the open eye has a dark brown iris and a rectangular reflection. The upper lid cuts through that reflection at 392. At 393 the curve closes into a smooth dark seam without a bright leak or the old segmented vertical marks. At 394 a thin slit remains, narrower than at 392. In the 148 mm Blink view the eye still reads as a rounded bead. The tapered brow ends still cluster in small bunches. In the half-open crop x820–1080, y240–540 the number of pixels above Pillow L 125 in Open, Eye392, Eye393, Eye394 changed from 4123/734/0/0 to 4183/886/0/0. This counts bright reflection area, not pupil area.

## Sensor and Axis at 1068

Compared with the males in [BREAST](refs/BREAST.md), the inverted wedge now narrows towards a plausible fifth of the breast. The Sensor head remains larger and the wedge stays broad longer. The longer Axis lens narrows it sooner. The stripe now has a slight waist and some irregular widening towards the legs, though the lower outline still appears level between the two conspicuous pointed cuffs.

Across x810–1109 in the RGB8 conversion of each original, take pixels with R minus B at least 16. Divide the central gap between the nearest qualifying pixels either side of x960 by the inclusive span of the outermost pair. At y470, varying the threshold from 10 to 24 gives Sensor endpoints 39 and 41 px versus 61 and 64 previously, Axis 29 and 31 versus 47 and 50. Near the legs this includes background. In particular Axis y520 misses at centre despite hitting on both sides. Do not treat that row as dark feather width.

| Row | W06 Sensor | W07 Sensor | W06 Axis | W07 Axis |
|---|---|---|---|---|
| 410 | 172/224 (76.8%) | 165/224 (73.7%) | 137/199 (68.8%) | 133/198 (67.2%) |
| 430 | 130/220 (59.1%) | 102/219 (46.6%) | 95/196 (48.5%) | 61/192 (31.8%) |
| 450 | 82/212 (38.7%) | 47/212 (22.2%) | 58/194 (29.9%) | 33/194 (17.0%) |
| 470 | 61/192 (31.8%) | 41/192 (21.4%) | 49/177 (27.7%) | 30/177 (16.9%) |
| 480 | 60/183 (32.8%) | 37/183 (20.2%) | 48/164 (29.3%) | 29/164 (17.7%) |
| 497 | 56/159 (35.2%) | 36/159 (22.6%) | 44/146 (30.1%) | 32/150 (21.3%) |
| 505 | 54/143 (37.8%) | 36/150 (24.0%) | 41/140 (29.3%) | 32/147 (21.8%) |
| 514 | 51/126 (40.5%) | 38/143 (26.6%) | 38/121 (31.4%) | 35/136 (25.7%) |
| 520 | 47/106 (44.3%) | 36/137 (26.3%) | 67/89 (75.3%) | 67/133 (50.4%) |

The lowest sampled central hit is Thigh and vent in both views. Sensor reaches y525 at body (7.1714, 0.0707, −17.8867) mm, missing at 530. Axis reaches y514 at (4.3601, 0.0805, −18.4024) mm, missing at 520. Axis x946 and x974 still hit at 520. These bound the silhouette at sampled rows only.

## Raised and closing wings

At 574 the new Palm lining covers the pale stepped bands in [W06 Under](review/bird-w06-under.jpg). Both shoulders connect. The near leading edge still pinches around (800,195), beside an upright dark projection. Two light slivers near x550 survive. The short feathers overlap with a scalloped, unusually regular edge. The far white tips stand clear against blue. Flight retains the two fans, low contrast near tips against grey, and a new blue wedge covering the base of the tail. A small pointed fringe trails over the near leg above the tucked claws.

At 701 Fold keeps the spread tips below the tail clear of the curled toes. Side701 resolves a small tuft at the shank, mostly hidden by the wing. Neither 574 nor 701 clearly isolates the full hock. The pale band is continuous with rounded steps. The triangular shoulder, black line beneath the coverts and narrow dark slot by the shank remain. Use Fold for the primary ends cropped by Side701.

## Settled tail at 719

Rest shows a closed wing above the long, slightly lowered tail. In Back719 the old opening at (720,310) changes from RGB 95/99/103 to 61/84/102. The new rows bridge the entire triangle. The blue tips are evenly repeated. Side719 still shows a projecting dark point at (480,371), a row of exposed blue ends beneath the closed fan and a sharply defined white bar. The hock cuff is distinctly tapered here.

## Windows receipt

Clean isolated Science-Fair-Birds checkout on Windows, indy/video/frantisek111 at `0efcdb3283f6f69d727a4f7f8f8d3d7c84e4f8cb`. Private V11 Library present. Blender 5.1.2, OptiX, RTX 4060 Laptop GPU driver 617.14. Free GPU 5917 of 8188 MiB, RAM 9443308 of 33233400 KiB, commit headroom 8295848 of 59835492 KiB, disk free 85426663424 bytes. Serial launches with 4096 MiB start check and guards at 1024 MiB free RAM or commit and 8100 MiB GPU use.

Use [VIEWS](VIEWS.md) and [STAGE](STAGE.md) with the private V11 home. Run in order 411, 393, 1068, 574, 701, 719. Substitute N, kind, width and samples from the table in VIEWS. Add --sharp for capture and flight, --trace on the second command only for 411 and 1068. Use fresh destinations for a repeat.

```text
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python hidden_hours/v11/stage.py -- --home HOME --out Tests/Bird07/PoseN --kind KIND --component bird --light neutral --build-only --frame N --width WIDTH --samples SAMPLES
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python hidden_hours/v11/viewpoints.py -- --home HOME --input Tests/Bird07/PoseN --out Tests/Bird07/CheckN
```

Portrait and capture use 1920 × 804 at 20 samples, flight 1600 × 670 at 16. Exposure −0.36, zero shutter. Each fresh inspection reopened its build and the saved CheckN/Views.blend. Checked the edit, source code and project SHA-256 values against PoseN/study.json and CheckN/views.json. Verified the RGB16 PNG digests and decoded dimensions. Review copies use native RGB JPEG quality 97, 4:4:4, standard JFIF header only. Times below are last monitor samples per process and per-view render seconds. Memory extrema combine both processes in MiB. Digests show the first 12 hex digits.

All 12 processes exited successfully. Compared W06 settings and each view's frame, origin, rotation, focal length, stop, focus and sharp flag at absolute tolerance 0.000001. All matched. See [BIRD](BIRD.md), [PLUMAGE](PLUMAGE.md) and [W06](BIRD-W06.md) for the controls.

| Pose | Build/check sampled s | Min RAM | Min commit | Peak GPU | Original | Views.blend | views.json |
|---|---|---|---|---|---|---|---|
| 411 | 53.66 / 28.67 | 7073 | 4653 | 3417 | 725103d0695a | 1cbf4ab1b78f | bf38e526653e |
| 393 | 53.0 / 28.92 | 7440 | 4961 | 3597 | 9c8e28558353 | b9a1bf5952e0 | d373c2b9062d |
| 1068 | 53.7 / 20.06 | 7194 | 5216 | 3299 | bfd3a038c17c | 9ce41372a15e | b70176695cd5 |
| 574 | 54.69 / 19.42 | 7428 | 5583 | 3459 | 170b51ad21fa | 380d09e7c310 | e1ce0b9e6c82 |
| 701 | 53.72 / 19.38 | 7464 | 5598 | 3191 | 4c20d846a272 | 9e4cce7edc59 | 4036424ad016 |
| 719 | 53.7 / 21.55 | 7328 | 5322 | 3465 | 85a198ba5270 | 616fa9c3b378 | f15fad660a3e |

| Review | Frame | mm | f/ | Focus m | Sharp | Seconds | PNG |
|---|---|---|---|---|---|---|---|
| [Head](review/bird-w07-head.jpg) | 411 | 148.0 | 14.0 | 0.429 | False | 3.228 | 8ef9fed68b1a |
| [Profile](review/bird-w07-profile.jpg) | 411 | 105.0 | 16.0 | 0.7071 | False | 2.181 | 1f111f9d0555 |
| [Front](review/bird-w07-front.jpg) | 411 | 105.0 | 16.0 | 0.701 | False | 2.16 | ee35c61d76fa |
| [Open](review/bird-w07-open.jpg) | 411 | 165.0 | 16.0 | 0.0889 | True | 3.118 | cd92183ff300 |
| [Back411](review/bird-w07-back411.jpg) | 411 | 105.0 | 16.0 | 0.5066 | True | 2.297 | 091157f9255c |
| [Blink](review/bird-w07-blink.jpg) | 393 | 148.0 | 14.0 | 0.439 | False | 3.126 | 5d52bcc386bf |
| [Eye392](review/bird-w07-eye392.jpg) | 392 | 165.0 | 16.0 | 0.0889 | True | 3.64 | a44355fecd45 |
| [Eye393](review/bird-w07-eye393.jpg) | 393 | 165.0 | 16.0 | 0.0889 | True | 3.83 | 0550bda76af2 |
| [Eye394](review/bird-w07-eye394.jpg) | 394 | 165.0 | 16.0 | 0.0889 | True | 3.911 | 8acd905ebbee |
| [Sensor](review/bird-w07-sensor.jpg) | 1068 | 13.0 | 9.5 | 0.0785 | True | 2.565 | aa9677418f76 |
| [Axis](review/bird-w07-axis.jpg) | 1068 | 105.0 | 16.0 | 0.8782 | True | 2.061 | a28560cc3ea9 |
| [Flight](review/bird-w07-flight.jpg) | 574 | 108.0 | 11.0 | 1.8177 | True | 2.479 | 7822647995f3 |
| [Under](review/bird-w07-under.jpg) | 574 | 100.0 | 19.0 | 0.3228 | True | 2.356 | 8b5a2cf84fbc |
| [Fold](review/bird-w07-fold.jpg) | 701 | 108.0 | 11.0 | 1.8027 | True | 2.509 | 1d2ad4240e85 |
| [Side701](review/bird-w07-side701.jpg) | 701 | 90.0 | 16.0 | 0.5184 | True | 2.052 | e5d956c5b6e6 |
| [Rest](review/bird-w07-rest.jpg) | 719 | 108.0 | 11.0 | 1.7995 | True | 2.516 | c93de0de3dbc |
| [Back719](review/bird-w07-back719.jpg) | 719 | 105.0 | 16.0 | 0.5066 | True | 2.097 | 0a22225119d0 |
| [Side719](review/bird-w07-side719.jpg) | 719 | 90.0 | 16.0 | 0.5154 | True | 1.697 | a2d69a76ed6c |

## Pixel centre traces

103 first hits in 130 rays. Coordinates are relative to the thorax in millimetres. A dash denotes no hit. A central geometric ray cannot identify every contributor to a defocused pixel.

### Head

40 rays, 40 hits. Maximum reprojection error 0.00317 px.

| x | y | Object | Face | Body XYZ mm |
|---|---|---|---|---|
| 860 | 675 | Near / Mantle over scapula | 80539 | 3.8221, -19.5702, -0.9853 |
| 894 | 675 | Near / Elbow / Marginals | 36193 | 5.0583, -16.8152, -1.4491 |
| 914 | 675 | Near / Elbow / Marginals | 37313 | 6.0898, -16.5123, -1.6354 |
| 923 | 675 | Near / Elbow / Skin | 1045 | 6.5609, -16.4057, -1.7171 |
| 927 | 675 | Near / Elbow / Skin | 1084 | 6.743, -16.2356, -1.7617 |
| 931 | 675 | Near / Elbow / Marginals | 38645 | 6.9406, -16.1351, -1.8017 |
| 935 | 675 | Crown and throat | 9435 | 7.0912, -15.8207, -1.856 |
| 941 | 675 | Continuous undercoat | 22223 | 7.3125, -15.3277, -1.939 |
| 949 | 675 | Crown and throat | 8727 | 7.8007, -15.5458, -1.9908 |
| 964 | 675 | Crown and throat | 20278 | 8.5889, -15.3771, -2.1267 |
| 860 | 700 | Near / Alula 01 | 181 | 3.367, -18.6001, -2.3913 |
| 894 | 700 | Near / Elbow / Marginals | 39075 | 4.9491, -17.3572, -2.7581 |
| 914 | 700 | Near / Elbow / Skin | 1089 | 5.9559, -16.9487, -2.9518 |
| 923 | 700 | Near / Elbow / Skin | 1088 | 6.3529, -16.5118, -3.0567 |
| 927 | 700 | Near / Elbow / Marginals | 39205 | 6.5368, -16.3497, -3.1012 |
| 931 | 700 | Near / Elbow / Skin | 1080 | 6.6803, -16.0063, -3.1584 |
| 935 | 700 | Flanks and breast | 159487 | 6.811, -15.6029, -3.2199 |
| 941 | 700 | Crown and throat | 6483 | 7.1819, -15.7865, -3.2566 |
| 949 | 700 | Flanks and breast | 158208 | 7.5203, -15.3232, -3.3555 |
| 964 | 700 | Crown and throat | 4311 | 8.3298, -15.2498, -3.4848 |
| 860 | 725 | Near / Wrist / Marginals | 3847 | 2.8317, -17.291, -3.8285 |
| 894 | 725 | Near / Elbow / Skin | 1054 | 4.6696, -17.1468, -4.1189 |
| 914 | 725 | Near / Wrist / Marginals | 1153 | 5.7847, -17.2176, -4.2783 |
| 923 | 725 | Near / Wrist / Skin | 4 | 6.2181, -16.9461, -4.3721 |
| 927 | 725 | Near / Wrist / Marginals | 72 | 6.3724, -16.6528, -4.4266 |
| 931 | 725 | Near / Wrist / Marginals | 144 | 6.4106, -15.8359, -4.5196 |
| 935 | 725 | Flanks and breast | 152629 | 6.4945, -15.2214, -4.5978 |
| 941 | 725 | Flanks and breast | 156872 | 6.8165, -15.1825, -4.6502 |
| 949 | 725 | Flanks and breast | 159723 | 7.2424, -15.1144, -4.7212 |
| 964 | 725 | Crown and throat | 23510 | 7.9823, -14.7189, -4.8742 |
| 860 | 740 | Near / Wrist / Marginals | 4576 | 2.6765, -17.2231, -4.642 |
| 894 | 740 | Near / Wrist / Marginals | 2327 | 4.5643, -17.2968, -4.9157 |
| 914 | 740 | Near / Wrist / Marginals | 1177 | 5.6543, -17.256, -5.0828 |
| 923 | 740 | Near / Wrist / Skin | 42 | 6.1038, -17.057, -5.1716 |
| 927 | 740 | Near / Wrist / Marginals | 81 | 6.2986, -16.9454, -5.2128 |
| 931 | 740 | Near / Wrist / Marginals | 604 | 6.393, -16.3821, -5.2882 |
| 935 | 740 | Continuous undercoat | 21876 | 6.317, -15.0492, -5.4218 |
| 941 | 740 | Flanks and breast | 158530 | 6.644, -15.0327, -5.4724 |
| 949 | 740 | Crown and throat | 734 | 7.1249, -15.2136, -5.5245 |
| 964 | 740 | Continuous undercoat | 22230 | 7.7845, -14.4513, -5.7059 |

### Sensor

40 rays, 35 hits. Maximum reprojection error 6e-05 px.

| x | y | Object | Face | Body XYZ mm |
|---|---|---|---|---|
| 933 | 450 | Crown and throat | 140930 | 17.9521, -3.3529, -6.9402 |
| 943 | 450 | Crown and throat | 130863 | 17.809, -2.091, -6.9449 |
| 960 | 450 | Continuous undercoat | 26312 | 17.7325, 0.0634, -6.9474 |
| 977 | 450 | Crown and throat | 126845 | 17.5283, 2.2249, -6.9542 |
| 987 | 450 | Continuous undercoat | 26143 | 17.1736, 3.5102, -6.9658 |
| 933 | 480 | Crown and throat | 96907 | 14.9032, -3.4637, -10.9545 |
| 943 | 480 | Crown and throat | 93112 | 14.9916, -2.1545, -10.9477 |
| 960 | 480 | Crown and throat | 89408 | 15.3756, 0.065, -10.9186 |
| 977 | 480 | Crown and throat | 93451 | 15.0064, 2.2848, -10.9466 |
| 987 | 480 | Crown and throat | 90360 | 14.9536, 3.5924, -10.9506 |
| 933 | 497 | Crown and throat | 73582 | 12.4648, -3.5534, -13.4114 |
| 943 | 497 | Crown and throat | 74033 | 12.794, -2.2047, -13.3784 |
| 960 | 497 | Crown and throat | 74467 | 13.4466, 0.0663, -13.3129 |
| 977 | 497 | Crown and throat | 77230 | 12.7692, 2.3389, -13.3809 |
| 987 | 497 | Crown and throat | 63127 | 12.5521, 3.684, -13.4027 |
| 933 | 505 | Thigh and vent | 70973 | 11.1123, -3.6033, -14.6302 |
| 943 | 505 | Crown and throat | 53552 | 11.5082, -2.2342, -14.5859 |
| 960 | 505 | Crown and throat | 64898 | 12.1403, 0.0673, -14.5153 |
| 977 | 505 | Crown and throat | 51042 | 11.5584, 2.3683, -14.5803 |
| 987 | 505 | Crown and throat | 46048 | 11.2745, 3.7329, -14.612 |
| 933 | 514 | Crown and throat | 37047 | 9.8707, -3.6488, -16.0022 |
| 943 | 514 | Crown and throat | 35698 | 10.2243, -2.2635, -15.9582 |
| 960 | 514 | Thigh and vent | 69799 | 10.0031, 0.0688, -15.9857 |
| 977 | 514 | Crown and throat | 43800 | 10.6382, 2.3903, -15.9066 |
| 987 | 514 | Crown and throat | 38406 | 9.8034, 3.7891, -16.0106 |
| 933 | 520 | Flanks and breast | 161571 | 7.2499, -3.7472, -17.1728 |
| 943 | 520 | Crown and throat | 16764 | 8.5416, -2.3026, -17.0008 |
| 960 | 520 | Flanks and breast | 163182 | 8.7292, 0.0697, -16.9758 |
| 977 | 520 | Crown and throat | 43802 | 9.5495, 2.4169, -16.8665 |
| 987 | 520 | Flanks and breast | 162806 | 7.8648, 3.8644, -17.0909 |
| 933 | 525 | Flanks and breast | 150775 | 5.0896, -3.8283, -18.1789 |
| 943 | 525 | Crown and throat | 12199 | 7.6349, -2.3235, -17.8217 |
| 960 | 525 | Thigh and vent | 65183 | 7.1714, 0.0707, -17.8867 |
| 977 | 525 | Thigh and vent | 62626 | 5.5093, 2.5176, -18.12 |
| 987 | 525 | Flanks and breast | 145902 | 2.8507, 4.0611, -18.493 |
| 933 | 530 | - | - | - |
| 943 | 530 | - | - | - |
| 960 | 530 | - | - | - |
| 977 | 530 | - | - | - |
| 987 | 530 | - | - | - |

### Axis

50 rays, 28 hits. Maximum reprojection error 0.00025 px.

| x | y | Object | Face | Body XYZ mm |
|---|---|---|---|---|
| 935 | 450 | Crown and throat | 115788 | 16.5292, -3.8883, -8.4497 |
| 946 | 450 | Crown and throat | 121478 | 16.9014, -2.1416, -8.4602 |
| 960 | 450 | Continuous undercoat | 25784 | 16.8688, 0.0794, -8.4593 |
| 974 | 450 | Crown and throat | 110804 | 16.7149, 2.3009, -8.4549 |
| 985 | 450 | Crown and throat | 123351 | 16.3187, 4.0482, -8.4437 |
| 935 | 480 | Crown and throat | 70904 | 12.6815, -3.9044, -13.1239 |
| 946 | 480 | Crown and throat | 61901 | 12.8568, -2.151, -13.1279 |
| 960 | 480 | Crown and throat | 77659 | 13.6258, 0.0797, -13.1455 |
| 974 | 480 | Crown and throat | 62009 | 12.9403, 2.3102, -13.1298 |
| 985 | 480 | Crown and throat | 76743 | 12.6543, 4.0641, -13.1232 |
| 935 | 497 | Thigh and vent | 70970 | 10.0839, -3.9153, -15.7818 |
| 946 | 497 | Crown and throat | 35692 | 10.5999, -2.1562, -15.792 |
| 960 | 497 | Thigh and vent | 69804 | 10.2441, 0.08, -15.7849 |
| 974 | 497 | Crown and throat | 53442 | 10.3716, 2.3166, -15.7875 |
| 985 | 497 | Crown and throat | 28892 | 9.7629, 4.0768, -15.7754 |
| 935 | 505 | Crown and throat | 4682 | 7.5876, -3.9261, -17.0144 |
| 946 | 505 | Crown and throat | 27746 | 8.4954, -2.1611, -17.0311 |
| 960 | 505 | Flanks and breast | 163182 | 8.6743, 0.0801, -17.0344 |
| 974 | 505 | Crown and throat | 11493 | 8.2951, 2.3219, -17.0274 |
| 985 | 505 | Thigh and vent | 68690 | 7.7568, 4.0857, -17.0175 |
| 935 | 514 | Thigh and vent | 55540 | 2.335, -3.9488, -18.3684 |
| 946 | 514 | Thigh and vent | 59173 | 4.2443, -2.1712, -18.4005 |
| 960 | 514 | Thigh and vent | 61391 | 4.3601, 0.0805, -18.4024 |
| 974 | 514 | Thigh and vent | 57881 | 4.0587, 2.3327, -18.3973 |
| 985 | 514 | Thigh and vent | 57060 | 3.4277, 4.1052, -18.3868 |
| 935 | 520 | - | - | - |
| 946 | 520 | Flanks and breast | 133423 | -0.4433, -2.1824, -19.2917 |
| 960 | 520 | - | - | - |
| 974 | 520 | Thigh and vent | 47315 | -2.4857, 2.3496, -19.2597 |
| 985 | 520 | Flanks and breast | 117488 | -3.724, 4.1376, -19.2402 |
| 935 | 525 | - | - | - |
| 946 | 525 | - | - | - |
| 960 | 525 | - | - | - |
| 974 | 525 | - | - | - |
| 985 | 525 | - | - | - |
| 935 | 530 | - | - | - |
| 946 | 530 | - | - | - |
| 960 | 530 | - | - | - |
| 974 | 530 | - | - | - |
| 985 | 530 | - | - | - |
| 935 | 540 | - | - | - |
| 946 | 540 | - | - | - |
| 960 | 540 | - | - | - |
| 974 | 540 | - | - | - |
| 985 | 540 | - | - | - |
| 935 | 550 | - | - | - |
| 946 | 550 | - | - | - |
| 960 | 550 | - | - | - |
| 974 | 550 | - | - | - |
| 985 | 550 | - | - | - |
