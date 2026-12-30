# W07 flight surfaces | Three saved views

The raised wrist exposes skin between two groups of marginal feathers. Both pale slivers share a greater covert. The pointed silhouette behind the settled wing comes from far primaries. The lower blue tips come from the rump. These conclusions apply to the sampled camera rays only.

## Read-only receipt

Clean isolated Science-Fair-Birds checkout indy/video/frantisek111 at `306f9da3d8ed005bdfa9afa9104a849fb019ec2b`, Windows NT 10.0.26300, Blender 5.1.2. V11 Library present. RTX 4060 Laptop GPU, driver 617.14, 5917 of 8188 MiB free. The registered W07 pictures used OptiX. This check uses geometric rays only. Free RAM 9419340 of 33233400 KiB, commit headroom 9138588 of 59835492 KiB, disk free 83217797120 bytes. Launch threshold 4096 MiB, RAM and commit floors 1024 MiB. All three independent processes exited zero.

Use [VIEWS](VIEWS.md) and the absolute home from [STAGE](STAGE.md). Run N = 574, 701, 719 in that order. The recorded destinations are occupied.

```text
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python ABSOLUTE_CHECKOUT/hidden_hours/v11/viewpoints.py -- --home HOME --measure-only --input Tests/Bird07/CheckN --out Tests/Bird07Trace/CheckN
```

All test paths are relative to Film/V11. Confirmed [W07](BIRD-W07.md) revision `0efcdb3283f6f69d727a4f7f8f8d3d7c84e4f8cb` in each trace. Matched PoseN/flight.blend and study.json, CheckN/Views.blend, views.json and the named PNG to their registered receipts and checked the MapV2 digest. Each new CheckN/trace.json is under Bird07Trace with log and memory CSV alongside the folder. No camera edits, renders or saves to Bird07. The historical source identity rests on the registered evidence.

The three grids contain 812 distinct view/pixel pairs with 732 hits. Coordinates match the ordered grids in viewpoints.py. Each camera matches its recorded position, quaternion, sharp setting, focal length, stop and focus. The original settings are 1600 × 670 RGB16, 16 samples, 36 mm horizontal gate. The first four file columns below use SHA-256 prefixes. Joint XYZ values are in thorax millimetres.

| View | mm / stop / focus m | Rays / hits | Max error px | Wall s | Min RAM / commit MiB | Peak GPU MiB |
|---|---|---|---|---|---|---|
| Under | 100 / 19 / 0.322762 | 394 / 384 | 0.00155 | 11 | 8673 / 8323 | 2040 |
| Side701 | 90 / 16 / 0.518412 | 168 / 167 | 0.00048 | 10.25 | 8401 / 7853 | 2040 |
| Side719 | 90 / 16 / 0.515388 | 250 / 181 | 0.00077 | 12.2 | 8631 / 8262 | 2040 |

| Frame | Build | Views | Receipt | PNG | Trace SHA-256 |
|---|---|---|---|---|---|
| 574 | 170b51ad21fa | 380d09e7c310 | e1ce0b9e6c82 | 8b5a2cf84fbc | 19fd0c481caad6c6839b58919e523b4c739bd327b66ec4c075371dda845f55ec |
| 701 | 4c20d846a272 | 9e4cce7edc59 | 4036424ad016 | e5d956c5b6e6 | 81ecb1e5e435bb7e23e636741091fe03e57568d0c00162c1323ef9d4e069d6ab |
| 719 | 85a198ba5270 | 616fa9c3b378 | f15fad660a3e | a2d69a76ed6c | b2f1cffaed2c5a8f53ba5db44dde70ba5f3775069e97e321277c304519dbb9a8 |

Probe SHA-256 279de30d07207b737ee536efa26c2a4a50ea75dcb8165df19e9fc29eb43a6606

| Joint | 574 | 701 | 719 |
|---|---|---|---|
| Pygostyle / Fan | -32.0, 0.0, -8.0 | -32.0, -0.0, -8.0 | -32.0, 0.0, -8.0 |
| Near / Shoulder | 5.0, -12.0, 10.0 | 5.0, -12.0, 10.0 | 5.0, -12.0, 10.0 |
| Near / Elbow | -3.2814, -23.8927, 18.1978 | -8.0041, -20.3018, 3.7393 | -11.04, -14.4561, 6.2707 |
| Near / Wrist | 5.4817, -34.9612, 31.5332 | 6.2644, -29.6706, -5.5221 | 5.8007, -16.0542, -3.2673 |
| Far / Shoulder | 5.0, 12.0, 10.0 | 5.0, 12.0, 10.0 | 5.0, 12.0, 10.0 |
| Far / Elbow | -3.2814, 23.8433, 18.269 | -8.002, 20.2772, 3.7026 | -11.04, 14.4561, 6.2707 |
| Far / Wrist | 5.4817, 35.7205, 30.8895 | 6.108, 28.9961, -6.3981 | 5.8007, 16.0542, -3.2673 |

## Reading the sections

Pixels start at upper left. Miss tables list only the sampled coordinates. A hit can be behind a near-wing gap. The following cross sections use the evaluated polygon number and local XYZ millimetres. Each object and its mesh have identical names. Slashes replace the vertical bars in Blender names. Shaft means the object's own frame. Segment names indicate parent space. Both rump groups use the fan pivot. The ranges cover all hits in each local frame, including those outside the selected sections. They do not measure distances along bent vanes. A centre ray cannot resolve subpixel coverage, shading or physical collision.

## Under

[Under 574](review/bird-w07-under.jpg) has 210 wrist, 44 upright and 140 sliver probes. At y195 the first surface changes from elbow marginals at 760 to wrist marginals at 775–795, wrist skin at 800 and 805, then wrist marginals through 822. Far P 02 shows at 828. The gap between the wings can expose the far fan. Two rays miss at y220. The central skin patch at the pinch is directly visible.

The upright feature samples Near Alula 02 at x833 and 839 on both y56 and 107. These straddle the requested x835, which the upright grid omits. The wrist grid supplies the exact (835,140) lower sample on the same vane. Alula 03 takes the outer edge at x845. At y107 the background shows at 860 before Far P 03 at 870.

Both x550 sliver centres hit Greater 02 near local X 19.76 mm on opposite sides of its shaft. At x545 the upper one changes to Greater 01 and the lower to Greater 03. Both lines return to the underlying secondaries by x562. No sliver ray missed.

| Miss row y | Sampled x with no hit |
|---|---|
| 20 | 815, 821, 870 |
| 56 | 870 |
| 86 | 870 |
| 107 | 860 |
| 140 | 855, 865 |
| 220 | 828, 835 |

| Pixel | Object and mesh | Face | Local frame | Local XYZ mm |
|---|---|---|---|---|
| 835, 140 | Near / Alula 02 | 98 | shaft | 4.224, 1.4315, 0.245 |
| 760, 195 | Near / Elbow / Marginals | 39307 | Near / Elbow | 19.018, -1.8222, -1.1724 |
| 775, 195 | Near / Wrist / Marginals | 822 | Near / Wrist | 0.3635, -0.2878, -1.5052 |
| 788, 195 | Near / Wrist / Marginals | 315 | Near / Wrist | 0.4959, 0.7076, -1.3078 |
| 795, 195 | Near / Wrist / Marginals | 626 | Near / Wrist | 0.5939, 1.2963, -1.2723 |
| 800, 195 | Near / Wrist / Skin | 114 | Near / Wrist | 0.5482, 1.4851, -0.9437 |
| 805, 195 | Near / Wrist / Skin | 115 | Near / Wrist | 0.5735, 1.8156, -0.8012 |
| 812, 195 | Near / Wrist / Marginals | 1849 | Near / Wrist | 0.5783, 2.2174, -0.5219 |
| 818, 195 | Near / Wrist / Marginals | 1056 | Near / Wrist | 0.5861, 2.5691, -0.292 |
| 822, 195 | Near / Wrist / Marginals | 649 | Near / Wrist | 0.3917, 2.4074, 0.3871 |
| 828, 195 | Far / P 02 | 669 | shaft | 46.4937, 2.3684, 0.8576 |
| 833, 56 | Near / Alula 02 | 279 | shaft | 10.0902, 0.6152, 0.3258 |
| 839, 56 | Near / Alula 02 | 278 | shaft | 10.2663, 1.2837, 0.1342 |
| 845, 56 | Near / Alula 03 | 234 | shaft | 10.0039, -0.1868, 0.6043 |
| 833, 107 | Near / Alula 02 | 159 | shaft | 6.4089, 0.7741, 0.5783 |
| 839, 107 | Near / Alula 02 | 158 | shaft | 6.5907, 1.4405, 0.3914 |
| 845, 107 | Near / Alula 03 | 135 | shaft | 6.4683, 0.5108, 0.578 |
| 540, 142 | Near / S 02 | 243 | shaft | 20.831, 1.2353, 1.9553 |
| 545, 142 | Near / Greater 01 | 334 | shaft | 20.5755, -1.8935, 1.189 |
| 550, 142 | Near / Greater 02 | 326 | shaft | 19.7573, 1.4638, 1.2975 |
| 555, 142 | Near / Greater 02 | 326 | shaft | 19.3718, 1.5328, 1.3569 |
| 562, 142 | Near / S 02 | 215 | shaft | 18.8231, 1.7595, 1.7634 |
| 540, 187 | Near / S 03 | 327 | shaft | 20.3593, 1.0113, 1.8105 |
| 545, 187 | Near / Greater 03 | 337 | shaft | 19.6993, 0.9611, 1.1441 |
| 550, 187 | Near / Greater 02 | 335 | shaft | 19.7685, -2.1931, 1.1666 |
| 555, 187 | Near / Greater 02 | 334 | shaft | 19.4107, -2.1541, 1.2768 |
| 562, 187 | Near / S 03 | 257 | shaft | 18.336, 1.4157, 1.6079 |

| Object and mesh | Local frame | Hits | X mm | Y mm | Z mm |
|---|---|---|---|---|---|
| Far / P 01 | shaft | 7 | 36.9084 to 42.5663 | -3.2092 to 0.7145 | 1.2193 to 1.6995 |
| Far / P 02 | shaft | 47 | 40.0822 to 50.3261 | -3.6435 to 4.2394 | 0.3069 to 1.4157 |
| Far / P 03 | shaft | 2 | 51.8994 to 53.0336 | 0.6717 to 1.8988 | 0.1966 to 0.2424 |
| Near / Alula 01 | shaft | 10 | 3.9440 to 10.0558 | 0.7062 to 1.9070 | 0.0308 to 0.6607 |
| Near / Alula 02 | shaft | 13 | 2.4981 to 10.2663 | -0.5236 to 1.4405 | 0.1342 to 0.5783 |
| Near / Alula 03 | shaft | 19 | 1.3767 to 13.0718 | -1.8402 to 1.8041 | -0.0248 to 0.6572 |
| Near / Elbow / Marginals | Near / Elbow | 27 | 13.0219 to 19.3642 | -1.9216 to 2.5761 | -1.3968 to 1.0151 |
| Near / Elbow / Skin | Near / Elbow | 7 | 19.3227 to 19.6322 | 1.1725 to 2.3147 | -0.9854 to 0.3030 |
| Near / Greater 01 | shaft | 5 | 19.1901 to 21.0107 | -2.4265 to -1.5331 | 1.1812 to 1.2776 |
| Near / Greater 02 | shaft | 12 | 18.8193 to 20.5836 | -2.5725 to 2.1546 | 1.0826 to 1.4717 |
| Near / Greater 03 | shaft | 3 | 19.2352 to 19.6993 | 0.7112 to 1.3840 | 1.0933 to 1.3342 |
| Near / Leading coverts | Near / Propatagium | 12 | 24.9646 to 29.1274 | -1.6599 to 3.2360 | -0.9731 to 1.7836 |
| Near / Leading fold | Near / Propatagium | 4 | 26.1994 to 26.7183 | -0.8757 to 0.5966 | 0.8473 to 1.3920 |
| Near / Palm lining 01 | shaft | 10 | 1.8428 to 3.0427 | -1.4366 to 1.0225 | -0.5431 to -0.2472 |
| Near / Palm lining 02 | shaft | 3 | 1.8511 to 3.1767 | -0.2045 to 1.2689 | -0.5767 to -0.3353 |
| Near / Palm lining 03 | shaft | 3 | 1.6870 to 3.1534 | -0.6313 to 0.9892 | -0.6022 to -0.2265 |
| Near / S 01 | shaft | 11 | 17.1343 to 22.6173 | -3.3812 to 0.8244 | 1.3619 to 1.9601 |
| Near / S 02 | shaft | 44 | 15.8914 to 22.2127 | -4.8106 to 4.4207 | 1.0417 to 2.0238 |
| Near / S 03 | shaft | 40 | 15.4159 to 21.5405 | 0.9261 to 4.4335 | 0.5102 to 1.8437 |
| Near / S 04 | shaft | 25 | 14.8082 to 20.3153 | 2.1986 to 4.7570 | 0.3705 to 1.3912 |
| Near / Under 02 | shaft | 2 | 2.7440 to 2.7787 | 0.1358 to 0.8295 | -0.3856 to -0.3296 |
| Near / Under 03 | shaft | 1 | 2.3565 to 2.3565 | 0.0784 to 0.0784 | -0.3612 to -0.3612 |
| Near / Wrist / Marginals | Near / Wrist | 56 | -0.3383 to 12.9733 | -0.5933 to 2.6315 | -1.5123 to 0.4408 |
| Near / Wrist / Skin | Near / Wrist | 21 | -0.0867 to 12.9165 | -0.9103 to 2.3856 | -1.1239 to 0.2286 |

## Side701

[Half closure](review/bird-w07-side701.jpg) has 168 rays. The junction at (970,368) hits Near Lesser 01. At x982 the leading coverts take over. Going down x970 the narrow line includes wrist marginals at y378 and 384 and Alula 03 from 390 through 407. At x931 the samples go from Lesser 01 at 384 through Median 01 at 390 to Carpal 02 at 395. Only the bottom right corner misses. The dark line has intervening surfaces in this grid.

| Miss row y | Sampled x with no hit |
|---|---|
| 435 | 1004 |

| Pixel | Object and mesh | Face | Local frame | Local XYZ mm |
|---|---|---|---|---|
| 970, 350 | Near / Leading fold | 1786 | Near / Propatagium | 18.4791, 0.366, -1.6867 |
| 970, 358 | Near / Lesser 02 | 20 | shaft | 0.7352, -0.3511, 0.1039 |
| 958, 368 | Near / Lesser 01 | 87 | shaft | 3.8003, 0.6035, 2.6611 |
| 970, 368 | Near / Lesser 01 | 51 | shaft | 2.1072, 0.4299, 1.2846 |
| 976, 368 | Near / Lesser 01 | 27 | shaft | 1.2299, 0.2753, 0.458 |
| 982, 368 | Near / Leading coverts | 20997 | Near / Propatagium | 21.3833, -0.907, -1.5374 |
| 1004, 368 | Crown and throat | 5201 | Thorax / Flight | 8.5902, -13.9953, -6.6617 |
| 970, 378 | Near / Wrist / Marginals | 191 | Near / Wrist | -0.319, -1.3955, 1.2887 |
| 970, 384 | Near / Wrist / Marginals | 494 | Near / Wrist | 0.5205, -0.7868, 1.3893 |
| 970, 390 | Near / Alula 03 | 55 | shaft | 2.6236, -0.1472, 0.5043 |
| 970, 407 | Near / Alula 03 | 110 | shaft | 5.5973, 1.1445, 0.6862 |
| 970, 419 | Near / Wrist / Marginals | 6264 | Near / Wrist | 4.2622, 2.014, 0.2336 |
| 970, 435 | Thigh and vent | 56557 | Thorax / Flight | 2.462, -8.6739, -16.5204 |

| Object and mesh | Local frame | Hits | X mm | Y mm | Z mm |
|---|---|---|---|---|---|
| Continuous undercoat | Thorax / Flight | 1 | 6.3461 to 6.3461 | -13.4677 to -13.4677 | -9.5296 to -9.5296 |
| Crown and throat | Thorax / Flight | 10 | 7.4445 to 9.2090 | -15.5072 to -11.8327 | -11.4759 to -1.9820 |
| Flanks and breast | Thorax / Flight | 6 | 1.8392 to 8.2402 | -13.1515 to -5.3856 | -17.6534 to -9.0041 |
| Near / Alula 02 | shaft | 3 | 1.9805 to 5.3262 | -1.9430 to -0.7894 | 0.2420 to 0.8767 |
| Near / Alula 03 | shaft | 24 | 0.8031 to 12.2179 | -1.9958 to 1.6785 | 0.0008 to 1.0512 |
| Near / Carpal 02 | shaft | 3 | 3.8705 to 8.7241 | -1.1713 to -0.7509 | 0.7358 to 0.9248 |
| Near / Carpal 03 | shaft | 3 | 2.6909 to 5.1813 | -0.9564 to 0.1101 | 0.4074 to 0.8732 |
| Near / Carpal 04 | shaft | 2 | 6.5631 to 10.6344 | -1.4043 to -1.2785 | 0.5850 to 0.7054 |
| Near / Carpal 05 | shaft | 2 | 0.9747 to 2.8660 | -0.9570 to 0.0942 | 0.0684 to 0.3847 |
| Near / Carpal 06 | shaft | 2 | 2.6204 to 4.6356 | -1.0056 to 0.3230 | 0.4194 to 0.6366 |
| Near / Elbow / Marginals | Near / Elbow | 1 | 18.0277 to 18.0277 | 1.7492 to 1.7492 | 0.9802 to 0.9802 |
| Near / Elbow / Skin | Near / Elbow | 3 | 18.5371 to 19.6290 | 0.9532 to 1.5896 | 0.6808 to 0.8871 |
| Near / Greater 01 | shaft | 1 | 4.0422 to 4.0422 | 1.2893 to 1.2893 | 1.2260 to 1.2260 |
| Near / Leading coverts | Near / Propatagium | 15 | 16.3044 to 22.9886 | -2.1460 to 3.2272 | -2.1255 to -0.1089 |
| Near / Leading fold | Near / Propatagium | 7 | 16.2123 to 20.5221 | -1.9587 to 1.7153 | -1.7357 to -0.9890 |
| Near / Lesser 01 | shaft | 26 | 0.9962 to 12.1635 | -1.1150 to 1.7710 | 0.2857 to 2.9864 |
| Near / Lesser 02 | shaft | 11 | 0.7352 to 10.8844 | -1.0978 to 1.3802 | 0.1039 to 2.9382 |
| Near / Lesser 03 | shaft | 5 | 1.1727 to 9.6668 | -0.5695 to 0.4327 | 0.5232 to 2.8644 |
| Near / Lesser 04 | shaft | 3 | 3.3682 to 8.5005 | -1.0596 to 0.4566 | 2.3231 to 2.6941 |
| Near / Lesser 05 | shaft | 2 | 4.6584 to 7.4050 | -0.7407 to 0.2792 | 2.4663 to 2.6529 |
| Near / Lesser 06 | shaft | 1 | 6.1652 to 6.1652 | -0.5384 to -0.5384 | 2.6174 to 2.6174 |
| Near / Median 01 | shaft | 10 | 2.4716 to 15.2875 | -0.1806 to 1.8014 | 0.8546 to 2.5139 |
| Near / Median 02 | shaft | 3 | 13.2123 to 13.6259 | -0.5598 to 1.0353 | 2.1326 to 2.2651 |
| Near / Median 03 | shaft | 3 | 11.7354 to 11.9808 | -0.6188 to 0.4635 | 2.2891 to 2.4368 |
| Near / Median 04 | shaft | 2 | 10.3392 to 10.5426 | -0.9507 to 0.1786 | 2.3920 to 2.4652 |
| Near / Median 05 | shaft | 1 | 9.0077 to 9.0077 | -1.5222 to -1.5222 | 2.4623 to 2.4623 |
| Near / P 03 | shaft | 1 | 10.7616 to 10.7616 | -0.9383 to -0.9383 | 1.4828 to 1.4828 |
| Near / Wrist / Marginals | Near / Wrist | 8 | -0.3190 to 4.2622 | -1.3955 to 2.3042 | 0.2336 to 1.3893 |
| Near / Wrist / Skin | Near / Wrist | 1 | 0.6603 to 0.6603 | 1.2224 to 1.2224 | 0.8671 to 0.8671 |
| Thigh and vent | Thorax / Flight | 7 | 2.4620 to 7.2991 | -12.2977 to -8.5766 | -16.7172 to -12.1011 |

## Side719

[Settled side](review/bird-w07-side719.jpg) has 120 point and 130 lower-edge probes. The exact point (480,371) misses. One pixel above it Far P 07 ends against the background. At (484,371) Far P 06 appears, and (490,370) catches Far P 05. The point involves overlapping far primaries. At x480 the first sampled near primary below the gap appears at y383.

Across y405 x600 reaches Rump exposed barbs and every sampled position from 620 through 730 reaches Rump tail coverts. The blue ends beneath the closed fan belong to this group in the sample. At x557 the first hit is Near Rectrix 3. The lower grid misses at (745,418) and across the entire last row at 424.

| Miss row y | Sampled x with no hit |
|---|---|
| 346 | 474, 480, 484, 490, 503, 517, 536, 550, 564, 575 |
| 354 | 474, 480, 484, 490, 503, 517, 536 |
| 361 | 474, 480, 484, 490, 503 |
| 366 | 474, 480, 484, 490 |
| 369 | 474, 480, 517, 536, 550 |
| 370 | 474, 503, 517 |
| 371 | 474, 480, 490, 503, 517 |
| 372 | 474, 480, 484, 490, 503, 517 |
| 374 | 474, 480, 484, 490, 503 |
| 378 | 474, 480, 484, 490 |
| 383 | 474 |
| 418 | 745 |
| 424 | 557, 569, 580, 600, 620, 640, 660, 680, 695, 705, 718, 730, 745 |

| Pixel | Object and mesh | Face | Local frame | Local XYZ mm |
|---|---|---|---|---|
| 480, 369 | miss | - | - | - |
| 484, 369 | Far / P 07 | 668 | shaft | 61.0208, 1.5058, 2.2735 |
| 490, 369 | Far / P 06 | 724 | shaft | 61.7624, 1.8538, 2.1206 |
| 480, 370 | Far / P 07 | 682 | shaft | 61.5971, 1.3714, 2.3618 |
| 484, 370 | Far / P 06 | 753 | shaft | 62.5953, 1.9057, 2.1289 |
| 490, 370 | Far / P 05 | 752 | shaft | 63.3723, 1.4783, 2.2657 |
| 480, 371 | miss | - | - | - |
| 484, 371 | Far / P 06 | 747 | shaft | 62.6587, 1.4441, 2.3956 |
| 490, 371 | miss | - | - | - |
| 480, 383 | Near / P 06 | 684 | shaft | 61.0691, -2.6352, 1.7077 |
| 557, 405 | Near / Rectrix 3 | 158 | shaft | 20.8774, 2.3513, 1.8989 |
| 569, 405 | Rump / Tail coverts | 4187 | Pygostyle / Fan | -18.8787, -7.7896, 1.7051 |
| 600, 405 | Rump / Exposed barbs | 4940 | Pygostyle / Fan | -14.3395, -9.3831, 1.7094 |
| 620, 405 | Rump / Tail coverts | 3814 | Pygostyle / Fan | -11.5036, -10.047, 1.6316 |
| 660, 405 | Rump / Tail coverts | 8946 | Pygostyle / Fan | -6.0321, -10.5042, 1.2816 |
| 695, 405 | Rump / Tail coverts | 8872 | Pygostyle / Fan | -1.4219, -10.0466, 0.7824 |
| 730, 405 | Rump / Tail coverts | 14596 | Pygostyle / Fan | 3.2123, -9.7418, 0.3181 |

| Object and mesh | Local frame | Hits | X mm | Y mm | Z mm |
|---|---|---|---|---|---|
| Far / P 04 | shaft | 6 | 52.9663 to 58.6886 | 0.1777 to 2.8829 | 1.5603 to 2.5452 |
| Far / P 05 | shaft | 5 | 55.2577 to 63.3723 | -0.2414 to 2.3323 | 1.7044 to 2.4416 |
| Far / P 06 | shaft | 4 | 53.1530 to 62.6587 | 1.4441 to 3.6476 | 0.6976 to 2.3956 |
| Far / P 07 | shaft | 3 | 56.2805 to 61.5971 | 1.3714 to 2.6683 | 1.4539 to 2.3618 |
| Near / P 02 | shaft | 1 | 30.2794 to 30.2794 | 2.4943 to 2.4943 | -0.5508 to -0.5508 |
| Near / P 04 | shaft | 4 | 47.1920 to 52.9922 | 0.6836 to 1.0357 | 0.5654 to 1.6619 |
| Near / P 06 | shaft | 4 | 53.2195 to 61.0691 | -3.7036 to -2.6352 | 0.7848 to 1.7077 |
| Near / P 07 | shaft | 1 | 39.5931 to 39.5931 | 0.5684 to 0.5684 | 0.0906 to 0.0906 |
| Near / P 08 | shaft | 31 | 40.7148 to 58.4479 | -3.0960 to 0.3085 | 0.4978 to 2.4533 |
| Near / P 09 | shaft | 6 | 41.7989 to 45.0150 | -1.5715 to -0.6505 | 1.2659 to 1.6275 |
| Near / Rectrix 3 | shaft | 2 | 20.8774 to 21.0307 | 0.6817 to 2.3513 | 1.8989 to 2.2202 |
| Near / Rectrix 6 | shaft | 5 | 18.7079 to 20.3298 | 0.3037 to 2.4806 | 1.5459 to 2.1388 |
| Near / S 01 | shaft | 4 | 31.3992 to 40.4380 | 2.3635 to 3.1433 | 0.0336 to 0.4818 |
| Near / S 02 | shaft | 4 | 35.1067 to 41.1231 | 2.5067 to 2.9924 | -0.6725 to 0.2436 |
| Near / S 03 | shaft | 2 | 41.8961 to 44.6485 | 2.7604 to 3.0259 | -0.2142 to 0.0823 |
| Near / S 04 | shaft | 1 | 45.3686 to 45.3686 | 3.5795 to 3.5795 | -0.1912 to -0.1912 |
| Near / S 05 | shaft | 1 | 47.1652 to 47.1652 | 3.2189 to 3.2189 | -0.5900 to -0.5900 |
| Near / S 07 | shaft | 12 | 43.3258 to 45.4378 | 1.5043 to 4.1656 | -2.9485 to -1.5397 |
| Rump / Exposed barbs | Pygostyle / Fan | 5 | -17.3810 to -5.9266 | -10.7892 to -7.3180 | -0.0179 to 2.2952 |
| Rump / Tail coverts | Pygostyle / Fan | 80 | -20.8195 to 5.5240 | -11.4323 to -4.5681 | -2.6447 to 3.6876 |
