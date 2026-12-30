# Opening the supporting hand | Windows W03

**The extra 96 Open pinch sweeps cleared both left thumb warnings in these four intervals.** No edge fell outside 0.5–1.8, no face fell below half area and no frame produced a checker error or warning. The largest measured edge ratio was 1.747992, leaving 0.052008 to the upper limit. The seated controls remain unchanged.

## Comparison with [W02](HAND-OPEN-W02.md)

- Release 1284–1292 previously warned. At 1288 the peak fell from 1.828117 to 1.747985. Nine long edges affecting 5.50301 mm² of 620.99318 mm² fell to zero. This run peaks at 1289 on 6877–36625.
- Approach 1128–1137 previously warned. At 1136 the peak fell from 1.828108 to 1.747977, clearing the same count and area. Peak stretch now occurs at 1132 on 6877–36625.
- Pickup 1137 and 1138 fell from 1.824784 and 1.808433 to 1.747427 and 1.744723. All seven and two long edges are now within range. The case stays down through 1142. At 1143 the low edge clears the desk by 0.0254 mm. Both side pads remain seated as it rises through 1150.
- The two seated controls at 1142 and 1281 stay at **1.724370**. The half-pressure guides at 1139 and 1283 match and both peaks fall from 1.781107 to **1.740362**. At 1136 and 1288 Open pinch is one with zero side pressure. The different shifts reflect two points on the reach. The former crossing intervals remain clear.
- Type retained the warning-free transition. N stays 9 mm below the pad at 1304 and 1308. The projected patch is (41.76250, 26.95004, 21.79999) mm against (41.76250, 26.95000, 21.80000) with zero pressure and press. Deck and nearest other key gaps are 2.266 and 2.703 mm. By 1314 pressure is 0.94208 and press is zero. N gap is 0.5213 mm, lateral error 0.06373 mm, free index nail gap 5.9318 mm. The actual N stroke at 1316 is outside this selection.

## Windows receipt

Clean isolated Science-Fair-Birds on indy/video/frantisek111 at `65aa0dd9a183581010c0d3c4408018950c764f93`, including b4e94c9. Windows 10.0.26300, free RAM 8447424/33233400 KiB, free commit 8554668 KiB, disk free 77577654272 bytes. Blender 5.1.2 with the OptiX-capable RTX 4060 Laptop GPU, 5919/8188 MiB free, driver 617.14. No rendering. Four serial factory-startup background processes with autoexec disabled, Python exit code 1 on error. Memory guard requires 4096 MiB RAM and commit free at start, 1024 MiB running. GPU use ceilings 5500 and 8100 MiB respectively. All exited zero.

Follow [HAND-CHECKS](HAND-CHECKS.md) with the private V11 Library and film home. For each capitalised NAME in table order run check_hands.py with `--home HOME --only LOWER --out Tests/HandsOpenNAME07`, where LOWER is NAME in lowercase. Paths relative to Film/V11. Each fresh folder holds hands.blend, measurements.jsonl and summary.json. Sibling logs, sampled CSVs and process peak readings stay private. Each project and trace SHA-256 matched its receipt for both 07 and the preserved W02 folders ending in 06. Verified current source hashes, edit and skin. Last two columns below are SHA-256 prefixes. Times are checker seconds. Memory columns are machine samples in MiB.

| Window | Status | Build range | Rows | Fresh surfaces | Count | Seconds | Min RAM | Min commit | Peak GPU | Project | Trace |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Release | measured | 1281-1298 | 18 | 1281-1290, 1292-1293, 1298 | 13 | 143.292 | 7549 | 7235 | 2038 | 1886ea5175 | b955356fda |
| Approach | measured | 1105-1137 | 33 | 1105, 1113, 1120, 1128, 1132, 1136-1137 | 7 | 176.391 | 7684 | 7184 | 2038 | f23a946ed0 | c61f01cf27 |
| Pickup | measured | 1137-1150 | 14 | 1137-1142, 1150 | 7 | 109.36 | 7692 | 7285 | 2038 | 2fa3f1d441 | 03dd7104a8 |
| Type | measured | 1298-1314 | 17 | 1298, 1300, 1304, 1308, 1314 | 5 | 114.581 | 7601 | 7219 | 2038 | a6b3914830 | d9040d075d |

At 24 fps the four inclusive windows contain 82 build rows and 80 distinct pictures. Both shared frames 1137 and 1298 match on targets, build and fresh surface fields. Steps reset at each window start. All frames replayed wrist, digit, compression and web controls. All 32 scheduled fresh surface samples were present. Every neutral, build and fresh crossing check returned zero left self, right self and between-hand pairs and no examples. All below-desk maps are empty. No numerical warnings were waived.

## Time and control differences

Checker totals were 542.668 s for W02 and 543.624 s for W03. Wall times including startup were 148.27, 180.50, 113.23 and 119.00 s. The approach sample set changed, so the 0.956 s total increase does not isolate calibration cost. Peak working set is from the Windows process counters. New and omitted entries compare the two fresh subsets. Every corresponding build target and motion record matched W02. The 31 common fresh rows retain the same right measurements and left contact fields.

| Window | W02 / W03 s | Peak working set MiB | Targets changed | Motion changed | Right builds changed | New / omitted fresh | Left edge changes | Max desk / case delta mm |
|---|---|---|---|---|---|---|---|---|
| Release | 144.395 / 143.292 | 536.54 | 0 | 0 | 0 | - / - | 1297-1298 | 0.0 / 0.0 |
| Approach | 179.452 / 176.391 | 527.71 | 0 | 0 | 0 | 1132 / 1131, 1133 | 1115, 1120-1123 | 0.0 / 0.0 |
| Pickup | 106.162 / 109.36 | 523.26 | 0 | 0 | 0 | - / - | - | 0.0 / 0.0 |
| Type | 112.659 / 114.581 | 532.44 | 0 | 0 | 0 | - / - | 1298-1300, 1305 | 0.0 / 0.0 |

| Window | Common fresh | Changed right fresh | Changed left contact fields | Left pressure error | Middle pressure error | Open key error | Changed build checks outside first web and warnings |
|---|---|---|---|---|---|---|---|
| Release | 13 | 0 | 0 | 0 | 0.0 | 2.95e-08 | - |
| Approach | 6 | 0 | 0 | 1.2e-09 | 0.0 | 2.95e-08 | - |
| Pickup | 7 | 0 | 0 | 2.35e-08 | 0.0 | 2.35e-08 | - |
| Type | 5 | 0 | 0 | 0 | 0.0 | 1.93e-08 | - |

## Guide and pressure controls

The [guide equations](interaction.py) use the measured approach and pinch, with notice 1105 and desk start 1256. Projecting through the recorded phone centre (−208, −52, 5) mm and yaw 0.085 rad gives the world positions below. These are calculated guides. The checker reports actual projected patches only when a pad is tracked. Full-pressure thumb and index target positions at 1142 and 1281 agree with these projections within 0.0001 mm. Both half-pressure controls rise 161/81 mm above the seated guides as specified in [HUMAN](HUMAN.md). Side pressure applies to thumb and index. Open denotes Open pinch.

| Frame | Thumb local mm | Index local mm | Thumb world mm | Index world mm | Side / middle pressure | Roll / flat / cup / open | W02 peak | W03 peak | Edge | Fresh |
|---|---|---|---|---|---|---|---|---|---|---|
| 1281 | 37.500000, -56.000000, 2.700000 | -37.500000, -31.000000, 2.700000 | -165.881117, -104.614159, 7.700000 | -242.732785, -86.071743, 7.700000 | 1.0 / 0.0 | 1.0 / 1.0 / 0.0 / 0.0 | 1.72437 | 1.72437 | [6877, 36625] | yes |
| 1283 | 38.600000, -56.000000, 4.687654 | -38.200000, -31.000000, 4.687654 | -164.785088, -104.520771, 9.687654 | -243.430257, -86.131171, 9.687654 | 0.5 / 0.0 | 1.0 / 0.5 / 0.0 / 0.5 | 1.781107 | 1.740362 | [6877, 36625] | yes |
| 1284 | 39.472266, -56.000000, 8.496875 | -38.755078, -31.000000, 8.496875 | -163.915972, -104.446718, 13.496875 | -243.983332, -86.178296, 13.496875 | 0.103516 / 0.0 | 1.0 / 0.103516 / 0.0 / 0.896484 | 1.81843 | 1.746365 | [6877, 36625] | yes |
| 1285 | 39.700000, -56.000000, 14.453086 | -38.900000, -31.000000, 14.453086 | -163.689060, -104.427384, 19.453086 | -244.127730, -86.190600, 19.453086 | 0.0 / 0.0 | 1.0 / 0.0 / 0.0 / 1.0 | 1.828105 | 1.747989 | [6877, 36625] | yes |
| 1288 | 38.891379, -57.326138, 39.930979 | -39.708621, -32.326138, 39.930979 | -164.382175, -105.817384, 44.930979 | -244.820846, -87.580600, 44.930979 | 0.0 / 0.0 | 1.0 / 0.0 / 0.0 / 1.0 | 1.828117 | 1.747985 | [6877, 36625] | yes |
| 1292 | 26.329549, -77.927540, 67.681294 | -52.270451, -52.927540, 67.681294 | -175.149642, -127.410879, 72.681294 | -255.588312, -109.174095, 72.681294 | 0.0 / 0.0 | 0.968399 / 0.0 / 0.0 / 0.968399 | 1.803103 | 1.724038 | [6877, 36625] | yes |
| 1136 | 39.700000, -56.000000, 22.110687 | -38.900000, -31.000000, 22.110687 | -163.689060, -104.427384, 27.110687 | -244.127730, -86.190600, 27.110687 | 0.0 / 0.0 | 1.0 / 0.0 / 0.0 / 1.0 | 1.828108 | 1.747977 | [6877, 36625] | yes |
| 1137 | 39.621914, -56.000000, 14.453086 | -38.850309, -31.000000, 14.453086 | -163.766864, -104.434013, 19.453086 | -244.078218, -86.186381, 19.453086 | 0.035494 / 0.0 | 1.0 / 0.035494 / 0.0 / 0.964506 | 1.824784 | 1.747427 | [6877, 36625] | yes |
| 1137 | 39.621914, -56.000000, 14.453086 | -38.850309, -31.000000, 14.453086 | -163.766864, -104.434013, 19.453086 | -244.078218, -86.186381, 19.453086 | 0.035494 / 0.0 | 1.0 / 0.035494 / 0.0 / 0.964506 | 1.824784 | 1.747427 | [6877, 36625] | yes |
| 1138 | 39.238272, -56.000000, 8.496875 | -38.606173, -31.000000, 8.496875 | -164.149121, -104.466583, 13.496875 | -243.834964, -86.165655, 13.496875 | 0.209877 / 0.0 | 1.0 / 0.209877 / 0.0 / 0.790123 | 1.808433 | 1.744723 | [6877, 36625] | yes |
| 1139 | 38.600000, -56.000000, 4.687654 | -38.200000, -31.000000, 4.687654 | -164.785088, -104.520771, 9.687654 | -243.430257, -86.131171, 9.687654 | 0.5 / 0.0 | 1.0 / 0.5 / 0.0 / 0.5 | 1.781107 | 1.740362 | [6877, 36625] | yes |
| 1142 | 37.500000, -56.000000, 2.700000 | -37.500000, -31.000000, 2.700000 | -165.881117, -104.614159, 7.700000 | -242.732785, -86.071743, 7.700000 | 1.0 / 0.0 | 1.0 / 1.0 / 0.0 / 0.0 | 1.72437 | 1.72437 | [6877, 36625] | yes |

## Web measurements

Across 1,739 first-web edges and 935 faces per hand the affected neutral area is zero throughout. Short and long counts use the 0.5 and 1.8 thresholds. Fresh ranges refer to the evaluated surfaces after reopening. The following tables also list every change of longest left edge relative to W02. Fresh drift compares the maximum thumb/index ratio with the build value, including trace rounding. Tolerance is 0.002.

| Window / side | Edge min / max @ peak frame | Longest | Short / long peak | Affected peak mm2 | Area min / max | Faces <0.5 peak | Reopened thumb-index / index-middle |
|---|---|---|---|---|---|---|---|
| Release Left | 0.811981 / 1.747992 @ 1289 | 6877-36625 | 0 / 0 | 0.0 | 0.973658 / 1.537399 | 0 | 0.812..1.748 / 0.6086..1.2432 |
| Release Right | 0.592357 / 1.114997 @ 1298 | 21211-21212 | 0 / 0 | 0.0 | 0.580558 / 1.12201 | 0 | 0.5924..1.115 / 0.6758..1.1815 |
| Approach Left | 0.811982 / 1.747992 @ 1132 | 6877-36625 | 0 / 0 | 0.0 | 0.973658 / 1.52748 | 0 | 0.812..1.748 / 0.6086..1.2431 |
| Approach Right | 0.547888 / 1.114874 @ 1105 | 6807-6808 | 0 / 0 | 0.0 | 0.531172 / 1.127752 | 0 | 0.5479..1.1149 / 0.8216..1.31 |
| Pickup Left | 0.813209 / 1.747427 @ 1137 | 6877-36625 | 0 / 0 | 0.0 | 0.97436 / 1.538248 | 0 | 0.8132..1.7474 / 0.6114..1.242 |
| Pickup Right | 0.547888 / 1.114874 @ 1137 | 6807-6808 | 0 / 0 | 0.0 | 0.531172 / 1.127752 | 0 | 0.5479..1.1149 / 0.8216..1.31 |
| Type Left | 0.881854 / 1.46679 @ 1298 | 6877-36625 | 0 / 0 | 0.0 | 0.993368 / 1.349009 | 0 | 0.8819..1.4668 / 0.7657..1.1418 |
| Type Right | 0.554226 / 1.115576 @ 1303 | 21211-21212 | 0 / 0 | 0.0 | 0.538296 / 1.126997 | 0 | 0.5542..1.1156 / 0.6758..1.3092 |

| Window | Frames | W02 longest | W03 longest |
|---|---|---|---|
| Release | 1297-1298 | (17306, 35418) | (6877, 36625) |
| Approach | 1115 | (35432, 35435) | (35429, 35432) |
| Approach | 1120 | (17306, 35418) | (35432, 35435) |
| Approach | 1121 | (17306, 35418) | (6878, 36626) |
| Approach | 1122-1123 | (17306, 35418) | (6877, 36625) |
| Type | 1298 | (17306, 35418) | (6877, 36625) |
| Type | 1299 | (17306, 35418) | (6878, 36626) |
| Type | 1300 | (17306, 35418) | (35432, 35435) |
| Type | 1305 | (35432, 35435) | (35429, 35432) |

| Window / side | Minimum edge | Minimum ratio @ frame | Min face | Minimum area ratio @ frame | Max area ratio | Max fresh edge drift |
|---|---|---|---|---|---|---|
| Release Left | [6805, 33337] | 0.811981 @ 1289 | 18143 | 0.973658 @ 1285 | 1.537399 | 3.8e-05 |
| Release Right | [35406, 35407] | 0.592357 @ 1281 | 21917 | 0.580558 @ 1281 | 1.12201 | 4.4e-05 |
| Approach Left | [6805, 33337] | 0.811982 @ 1132 | 18143 | 0.973658 @ 1134 | 1.52748 | 3.8e-05 |
| Approach Right | [35404, 35405] | 0.547888 @ 1105 | 21917 | 0.531172 @ 1105 | 1.127752 | 2.6e-05 |
| Pickup Left | [6805, 33337] | 0.813209 @ 1137 | 18143 | 0.97436 @ 1137 | 1.538248 | 3.8e-05 |
| Pickup Right | [35404, 35405] | 0.547888 @ 1137 | 21917 | 0.531172 @ 1137 | 1.127752 | 2.6e-05 |
| Type Left | [771, 12528] | 0.881854 @ 1298 | 48944 | 0.993368 @ 1310 | 1.349009 | 2.9e-05 |
| Type Right | [35404, 35405] | 0.554226 @ 1314 | 21917 | 0.538296 @ 1314 | 1.126997 | 3.9e-05 |

## Motion and contacts

Steps stayed below 15 mm and 25°. Replay tolerances were 0.003 mm wrist, 0.02° angular and 0.0001 compression and web weights. Maximum web weight error was 2.95 × 10⁻⁸. The joint replay and pad projection check the fitted solution. No independent inverse-kinematics solve was run.

| Window / hand | Max step mm @ frame | Max degrees @ frame and joint | Replay wrist mm / angle deg / compression | Desk min mm @ frame | Part / vertex / bone |
|---|---|---|---|---|---|
| Release Left | 10.713 @ 1298 | 5.6177 @ 1283 Thumb 2 | 0 / 2.2e-05 / 0 | 0.914 @ 1281 | Left / Studio relief 31104 Index 3 |
| Release Right | 11.5243 @ 1295 | 1.2454 @ 1284 Ring 2 | 0 / 2.1e-05 / 0 | 13.173 @ 1298 | Right / Turned cuff 80590 Forearm |
| Approach Left | 10.7794 @ 1121 | 4.6872 @ 1121 Index 2 | 0 / 3.1e-05 / 1.196e-09 | 12.534 @ 1137 | Left / Studio relief 6645 Thumb 3 |
| Approach Right | 0.0 @ 1105 | 0.0 @ 1105 Little 1 | 0 / 1.1e-05 / 0 | 22.395 @ 1105 | Right / Turned cuff 55483 Forearm |
| Pickup Left | 6.3076 @ 1138 | 4.5368 @ 1141 Thumb 2 | 0 / 2.5e-05 / 2.355e-08 | 0.91 @ 1141 | Left / Studio relief 31104 Index 3 |
| Pickup Right | 0.0 @ 1137 | 0.0 @ 1137 Little 1 | 0 / 1.1e-05 / 0 | 22.395 @ 1137 | Right / Turned cuff 55483 Forearm |
| Type Left | 10.7794 @ 1300 | 4.6872 @ 1300 Index 2 | 0 / 3.1e-05 / 0 | 18.559 @ 1302 | Left / Turned cuff 74100 Forearm |
| Type Right | 7.6685 @ 1299 | 13.6023 @ 1313 Ring 2 | 0 / 2.5e-05 / 2.665e-08 | 4.18 @ 1312 | Right / Turned cuff 80590 Forearm |

Gaps in mm. Dashes indicate no applicable sample. Negative signed gaps indicate penetration. The smallest signed index pad reading of −0.0001 mm is inside the 0.01 mm replay tolerance. Case, nail, deck, desk and key gaps matched on all fresh samples at recorded precision. Required support stayed within 0.20 mm normal and 0.70 mm lateral. The lowest 0.32 mm band defines the projected pad centroid.

| Window / side | Desk | Case | Nail-case | Deck | Other key | Active key | Free digit fresh |
|---|---|---|---|---|---|---|---|
| Release Left | 0.914 @ 1281 | -0.0 @ 1281 | 5.358 @ 1281 | - | - | - | - |
| Release Right | 13.173 @ 1298 | 180.168 @ 1298 | 181.782 @ 1298 | 14.659 @ 1298 | 14.571 @ 1298 | - | - |
| Approach Left | 12.534 @ 1137 | 5.205 @ 1137 | 9.99 @ 1137 | - | - | - | - |
| Approach Right | 22.395 @ 1105 | 340.494 @ 1109 | 341.671 @ 1109 | - | - | - | - |
| Pickup Left | 0.91 @ 1141 | -0.0 @ 1142 | 5.358 @ 1142 | - | - | - | - |
| Pickup Right | 22.395 @ 1137 | 337.617 @ 1150 | 338.731 @ 1150 | - | - | - | - |
| Type Left | 18.559 @ 1302 | 75.184 @ 1298 | 80.711 @ 1298 | - | - | - | - |
| Type Right | 4.18 @ 1312 | 175.513 @ 1312 | 176.933 @ 1312 | 1.179 @ 1312 | 2.21 @ 1311 | 0.521 @ 1314 | 5.9318 @ 1314 |

| Window / hand / pad | Build gap mm | Build peak normal / lateral | Fresh peak normal / lateral | Replay max gap / normal / lateral | Fresh frames |
|---|---|---|---|---|---|
| Release Left Index | -0.0 | 0.0 / 0.0 | 1e-05 / 5e-05 | 0.0 / 0.0 / 0.0 | 1281 |
| Release Left Thumb | 0.0087 | 0.0087 / 0.0175 | 0.0087 / 0.01747 | 0.0 / 0.0 / 0.0 | 1281 |
| Pickup Left Index | -0.0001..-0.0 | 0.0001 / 0.0001 | 1e-05 / 7e-05 | 0.0 / 0.0 / 0.0 | 1142, 1150 |
| Pickup Left Thumb | 0.0087 | 0.0087 / 0.0175 | 0.00872 / 0.01747 | 0.0 / 0.0 / 0.0 | 1142, 1150 |
| Type Right N | 0.5213..9.0 | 0.0 / 0.1093 | 1e-05 / 0.06373 | 0.0 / 0.0 / 0.0 | 1304, 1308, 1314 |

## Limits

Only these four windows ran. Tap at 1214 and Cut at 1255–1256 remain W02 controls, with peaks 1.754354 and 1.754393, tap gaps within 0.0043 mm and zero cut travel. No new measurement of those poses is claimed. Analytical case, desk and key surfaces omit bevel details. The crossing test excludes attached cuticles, shared vertices, tangencies and coplanar touches. It can miss enclosure, sleeve contact and motion between whole frames. Matched room and gesture views are still needed to inspect folds, shading and silhouette. Skills used were indy-team-rules, indy-vault, cinematic-film and verify-and-stop.
