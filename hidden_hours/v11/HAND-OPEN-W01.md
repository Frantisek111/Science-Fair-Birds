# Opening the supporting hand | Windows W01

**The left index crosses the middle finger as the grip opens.** This affects both directions. The desk remains clear. The widest thumb web occurs with the pinch already released, and the crossings start before the wrist step warning. Inspect the open finger pose and the weight transition as well as the fully loaded saddle. These measurements do not identify a unique cause.

## Release and approach

- The [W02 room](ROOM-W02.md) sample at 1282 reproduces exactly at 1.906722, 53 edges above 1.8 and 37.04343 mm^2 affected. Both left thumb saddle and thumb/index warnings persist through 1292. The longest edge shifts from 17306-35418 at 1282 to 35418-35421 through 1291, then 17305-35419 at 1292.
- By 1285 the peak is 2.771681. Across 1285–1288 the same 494-edge count touches 358.3087 of 620.99318 mm^2, about 58% of the patch. Index/middle compression reaches 0.2821 and 0.2445 on fresh surfaces at 1284 and 1285. Left self-crossings span 1284–1290. Wrist steps exceed 15 mm on the left at 1287–1295 and right at 1287–1298. Neither side exceeds 25 degrees per sample.
- Pickup begins with an existing overlap. At 1137 the peak is 2.735397, edge 35418-35421, and index/middle reaches 0.2569. The 218 crossing pairs fall to 128 at 1138 and zero at 1139. Both thumb warnings last from 1137 through 1140. No wrist or angle warnings. The onset before 1137 is outside the evidence.
- All recorded left build fields agree at half pinch (1139 and 1283) and full pinch (1142 and 1281). Pickup 1150 matches [W04 Lift](HAND-MOTION-W04.md). The closest desk approaches are +0.801 mm on release and +0.815 mm on pickup. Both skin_below_desk maps stay empty.
- No neutral, right self or between-hand crossings. The only intersecting parts are left Index 1 and Index 2 against Middle 1. The two counts in the crossing tables account for every reported pair. These are intersecting triangle pairs, not penetration depths.

## Reading the tables

Distances are mm and angles are degrees at 24 fps. Each left first web has 1739 edges and 935 faces. Above / below counts edges longer than 1.8 or shorter than 0.5 times rest. Affected area sums the neutral faces touching long edges. The last two columns track the former witness edges. Face statistics come from the build. Fresh marks the saved project's independent surface checks. Crossing tables include every reopened frame and every crossing frame. The four web ranges use fresh geometry only.

The gap tables give left-hand minima and active pad gaps. Case means nearest hand surface to case, nail means nail to case. A dash means no active measurement. No left deck gap was reported. Active pad targets apply at 1281 and 1142–1150. Peak normal and lateral errors are 0.0088 and 0.0176 mm against 0.20 and 0.70 limits. Partial pinch uses the hand clearance and has no separate thumb pad target.

The replay checks fitted wrist and joint rotations and pad compression against the saved controls. Limits are 0.003 mm, 0.02 degrees and 0.0001 compression. Reopened scalar clearances matched at recorded precision and the largest patch error change was 0.00005 mm. The peak joint column gives a bound for unlisted hinges. The trace does not isolate a separate inverse kinematics residual for each link. First steps are zero by convention.

## Release 1281–1298

| Frame | Fresh | Edge min / max | Longest | Above / below | Affected mm^2 | Face min / max | Faces <0.5 | 35419-35422 | 17306-35418 |
|---|---|---|---|---|---|---|---|---|---|
| 1281 | yes | 0.829176 / 1.754257 | 6877-36625 | 0 / 0 | 0.0 | 1.020745 / 1.566506 | 0 | 1.720926 | 1.734659 |
| 1282 | yes | 0.844941 / 1.906722 | 17306-35418 | 53 / 0 | 37.04343 | 1.008305 / 1.665787 | 0 | 1.896459 | 1.906722 |
| 1283 | - | 0.912407 / 2.272861 | 35418-35421 | 381 / 0 | 273.9006 | 0.949878 / 2.122894 | 0 | 2.267808 | 2.270696 |
| 1284 | yes | 0.88156 / 2.666111 | 35418-35421 | 488 / 0 | 354.12307 | 0.871822 / 2.6438 | 0 | 2.662924 | 2.65871 |
| 1285 | yes | 0.834481 / 2.771681 | 35418-35421 | 494 / 0 | 358.3087 | 0.843485 / 2.789402 | 0 | 2.768841 | 2.762896 |
| 1286 | - | 0.834464 / 2.771655 | 35418-35421 | 494 / 0 | 358.3087 | 0.843494 / 2.789408 | 0 | 2.768841 | 2.7629 |
| 1287 | - | 0.834482 / 2.771655 | 35418-35421 | 494 / 0 | 358.3087 | 0.843477 / 2.789394 | 0 | 2.768843 | 2.7629 |
| 1288 | - | 0.834471 / 2.771663 | 35418-35421 | 494 / 0 | 358.3087 | 0.84349 / 2.789401 | 0 | 2.768839 | 2.762896 |
| 1289 | - | 0.836426 / 2.742753 | 35418-35421 | 491 / 0 | 356.29845 | 0.845629 / 2.760636 | 0 | 2.739943 | 2.734349 |
| 1290 | - | 0.848067 / 2.58453 | 35418-35421 | 467 / 0 | 341.32357 | 0.858436 / 2.603091 | 0 | 2.581848 | 2.578227 |
| 1291 | - | 0.878097 / 2.247867 | 35418-35421 | 372 / 0 | 273.13783 | 0.890662 / 2.266382 | 0 | 2.245531 | 2.245628 |
| 1292 | - | 0.925468 / 1.807344 | 17305-35419 | 6 / 0 | 5.36901 | 0.939309 / 1.820378 | 0 | 1.802374 | 1.806346 |
| 1293 | - | 0.972755 / 1.408394 | 17305-35434 | 0 / 0 | 0.0 | 0.983486 / 1.412109 | 0 | 1.401006 | 1.407514 |
| 1294 | - | 0.978864 / 1.168521 | 35431-35434 | 0 / 0 | 0.0 | 0.997892 / 1.153656 | 0 | 1.154726 | 1.162005 |
| 1295 | - | 0.978282 / 1.090968 | 7423-35428 | 0 / 0 | 0.0 | 0.993618 / 1.065051 | 0 | 1.071483 | 1.078751 |
| 1296 | - | 0.978235 / 1.088314 | 7423-35428 | 0 / 0 | 0.0 | 0.993368 / 1.061811 | 0 | 1.068416 | 1.0757 |
| 1297 | - | 0.978235 / 1.088314 | 7423-35428 | 0 / 0 | 0.0 | 0.993368 / 1.061811 | 0 | 1.068416 | 1.0757 |
| 1298 | yes | 0.978235 / 1.088314 | 7423-35428 | 0 / 0 | 0.0 | 0.993368 / 1.061811 | 0 | 1.068416 | 1.0757 |

| Frame | Pinch | Desk | Vertex / bone | Case | Nail | Thumb | Index | Middle | Deck | Wrist step | Peak joint step deg |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1281 | 1.0 | 0.914 | 31104 / Index 3 | -0.0 | 5.358 | 0.0088 | -0.0 | - | - | 0.0 | Thumb 3 0.0 |
| 1282 | 0.89648 | 0.901 | 31104 / Index 3 | 1.449 | 6.895 | - | - | - | - | 0.307 | Thumb 2 8.0852 |
| 1283 | 0.5 | 0.851 | 31104 / Index 3 | 5.401 | 12.783 | - | - | - | - | 3.0784 | Index 3 12.4039 |
| 1284 | 0.10352 | 0.801 | 31104 / Index 3 | 6.947 | 18.671 | - | - | - | - | 3.402 | Index 3 15.1832 |
| 1285 | 0.0 | 4.005 | 6645 / Thumb 3 | 9.317 | 20.343 | - | - | - | - | 3.346 | Index 3 4.5565 |
| 1286 | 0.0 | 18.538 | 6645 / Thumb 3 | 18.762 | 24.024 | - | - | - | - | 14.5331 | Forearm 2.2536 |
| 1287 | 0.0 | 25.042 | 55531 / Forearm | 34.82 | 38.21 | - | - | - | - | 20.8745 | Forearm 3.2432 |
| 1288 | 0.0 | 25.143 | 24141 / Forearm | 49.675 | 54.186 | - | - | - | - | 17.8495 | Forearm 2.9176 |
| 1289 | 0.0 | 24.281 | 61796 / Forearm | 55.443 | 60.741 | - | - | - | - | 15.6394 | Forearm 2.6769 |
| 1290 | 0.0 | 22.605 | 68011 / Forearm | 60.244 | 64.955 | - | - | - | - | 23.5326 | Thumb 3 4.4541 |
| 1291 | 0.0 | 20.474 | 24719 / Forearm | 68.753 | 73.822 | - | - | - | - | 32.1134 | Index 3 9.4447 |
| 1292 | 0.0 | 18.904 | 74100 / Forearm | 83.484 | 89.451 | - | - | - | - | 37.4184 | Index 3 13.3019 |
| 1293 | 0.0 | 18.748 | 24720 / Forearm | 95.527 | 99.942 | - | - | - | - | 37.1967 | Index 3 12.9637 |
| 1294 | 0.0 | 19.865 | 24720 / Forearm | 101.907 | 105.381 | - | - | - | - | 31.5222 | Index 3 8.5033 |
| 1295 | 0.0 | 21.337 | 74053 / Forearm | 109.541 | 112.284 | - | - | - | - | 22.8212 | Forearm 3.4055 |
| 1296 | 0.0 | 22.379 | 24335 / Forearm | 115.878 | 118.203 | - | - | - | - | 13.9344 | Forearm 3.3332 |
| 1297 | 0.0 | 22.836 | 24335 / Forearm | 118.97 | 121.134 | - | - | - | - | 6.2895 | Forearm 1.504 |
| 1298 | 0.0 | 22.911 | 24335 / Forearm | 119.502 | 121.64 | - | - | - | - | 1.0579 | Forearm 0.2504 |

| Frame | Left self pairs | Index 1 / 2 vs Middle 1 | Thumb/index | Index/middle | Middle/ring | Ring/little |
|---|---|---|---|---|---|---|
| 1281 | 0 | - | 0.8292..1.7543 | 0.6704..1.214 | 0.6937..1.3874 | 0.7995..1.1148 |
| 1282 | 0 | - | 0.8449..1.9067 | 0.6437..1.2168 | 0.6934..1.3875 | 0.7995..1.1148 |
| 1284 | 188 | 121 / 67 | 0.8816..2.6661 | 0.2821..1.2855 | 0.6905..1.388 | 0.7995..1.1148 |
| 1285 | 224 | 142 / 82 | 0.8345..2.7717 | 0.2445..1.2985 | 0.6902..1.3881 | 0.7995..1.1148 |
| 1286 | 224 | 142 / 82 | - | - | - | - |
| 1287 | 224 | 142 / 82 | - | - | - | - |
| 1288 | 224 | 142 / 82 | - | - | - | - |
| 1289 | 224 | 141 / 83 | - | - | - | - |
| 1290 | 170 | 110 / 60 | - | - | - | - |
| 1298 | 0 | - | 0.9782..1.0883 | 0.9763..1.0082 | 0.9774..1.0363 | 0.9744..1.0433 |

| Hand | Wrist max mm @ frame | Peak step deg @ frame | Replay drift mm / deg / compression | Desk | Deck | Case | Nail |
|---|---|---|---|---|---|---|---|
| Left | 37.4184 @ 1292 | Index 3 15.1832 @ 1284 | 0 / 3.1e-05 / 0 | 0.801..25.143 | - | -0.0..119.502 | 5.358..121.64 |
| Right | 26.7242 @ 1293 | Ring 2 3.1603 @ 1293 | 0 / 2.9e-05 / 0 | 19.544..22.948 | 24.543..78.3 | 185.057..340.658 | 186.831..341.834 |

## Pickup 1137–1150

| Frame | Fresh | Edge min / max | Longest | Above / below | Affected mm^2 | Face min / max | Faces <0.5 | 35419-35422 | 17306-35418 |
|---|---|---|---|---|---|---|---|---|---|
| 1137 | yes | 0.850591 / 2.735397 | 35418-35421 | 492 / 0 | 356.83941 | 0.853353 / 2.739056 | 0 | 2.732417 | 2.727048 |
| 1138 | - | 0.929357 / 2.558766 | 35418-35421 | 473 / 0 | 343.988 | 0.899506 / 2.498197 | 0 | 2.555106 | 2.552711 |
| 1139 | - | 0.912407 / 2.272861 | 35418-35421 | 381 / 0 | 273.9006 | 0.949878 / 2.122894 | 0 | 2.267808 | 2.270696 |
| 1140 | - | 0.864469 / 2.001581 | 17306-35418 | 106 / 0 | 72.91568 | 0.993477 / 1.781275 | 0 | 1.993279 | 2.001581 |
| 1141 | yes | 0.834771 / 1.790001 | 17306-35418 | 0 / 0 | 0.0 | 1.016431 / 1.582476 | 0 | 1.777456 | 1.790001 |
| 1142 | yes | 0.829176 / 1.754257 | 6877-36625 | 0 / 0 | 0.0 | 1.020745 / 1.566506 | 0 | 1.720926 | 1.734659 |
| 1143 | - | 0.829176 / 1.754238 | 6877-36625 | 0 / 0 | 0.0 | 1.02076 / 1.566503 | 0 | 1.720924 | 1.734637 |
| 1144 | - | 0.829173 / 1.754243 | 6877-36625 | 0 / 0 | 0.0 | 1.020752 / 1.566498 | 0 | 1.720931 | 1.734643 |
| 1145 | - | 0.829176 / 1.75425 | 6877-36625 | 0 / 0 | 0.0 | 1.020752 / 1.566509 | 0 | 1.720906 | 1.734639 |
| 1146 | - | 0.829176 / 1.754256 | 6877-36625 | 0 / 0 | 0.0 | 1.020749 / 1.566495 | 0 | 1.720935 | 1.734651 |
| 1147 | - | 0.829179 / 1.754238 | 6877-36625 | 0 / 0 | 0.0 | 1.020739 / 1.566513 | 0 | 1.720918 | 1.734662 |
| 1148 | - | 0.829179 / 1.75424 | 6877-36625 | 0 / 0 | 0.0 | 1.020746 / 1.566492 | 0 | 1.720933 | 1.734647 |
| 1149 | - | 0.829174 / 1.754255 | 6877-36625 | 0 / 0 | 0.0 | 1.020758 / 1.566502 | 0 | 1.720904 | 1.734659 |
| 1150 | yes | 0.829175 / 1.754256 | 6877-36625 | 0 / 0 | 0.0 | 1.020742 / 1.566477 | 0 | 1.720933 | 1.734635 |

| Frame | Pinch | Desk | Vertex / bone | Case | Nail | Thumb | Index | Middle | Deck | Wrist step | Peak joint step deg |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1137 | 0.03549 | 1.065 | 6645 / Thumb 3 | 6.838 | 19.681 | - | - | - | - | 0.0 | Index 3 0.0 |
| 1138 | 0.20988 | 0.815 | 31104 / Index 3 | 7.547 | 17.091 | - | - | - | - | 1.5755 | Index 3 7.3535 |
| 1139 | 0.5 | 0.851 | 31104 / Index 3 | 5.401 | 12.783 | - | - | - | - | 2.4598 | Index 3 10.7936 |
| 1140 | 0.79012 | 0.888 | 31104 / Index 3 | 2.565 | 8.475 | - | - | - | - | 2.2865 | Index 3 9.3234 |
| 1141 | 0.96451 | 0.91 | 31104 / Index 3 | 0.497 | 5.885 | - | - | - | - | 0.8371 | Thumb 2 5.6325 |
| 1142 | 1.0 | 0.914 | 31104 / Index 3 | -0.0 | 5.358 | 0.0088 | -0.0 | - | - | 0.1065 | Thumb 2 2.4512 |
| 1143 | 1.0 | 0.94 | 31104 / Index 3 | -0.0 | 5.358 | 0.0088 | -0.0001 | - | - | 0.0262 | Forearm 0.0041 |
| 1144 | 1.0 | 1.111 | 31104 / Index 3 | -0.0 | 5.358 | 0.0087 | 0.0 | - | - | 0.1763 | Forearm 0.0273 |
| 1145 | 1.0 | 1.556 | 31104 / Index 3 | -0.0 | 5.358 | 0.0088 | -0.0 | - | - | 0.4578 | Forearm 0.071 |
| 1146 | 1.0 | 2.383 | 31104 / Index 3 | 0.0 | 5.358 | 0.0088 | 0.0 | - | - | 0.8505 | Forearm 0.1318 |
| 1147 | 1.0 | 3.68 | 31104 / Index 3 | 0.0 | 5.358 | 0.0088 | 0.0 | - | - | 1.3342 | Forearm 0.2068 |
| 1148 | 1.0 | 5.517 | 31104 / Index 3 | 0.0 | 5.358 | 0.0088 | -0.0 | - | - | 1.8893 | Forearm 0.2928 |
| 1149 | 1.0 | 7.943 | 31104 / Index 3 | -0.0 | 5.358 | 0.0088 | -0.0001 | - | - | 2.4962 | Forearm 0.3867 |
| 1150 | 1.0 | 10.991 | 31104 / Index 3 | -0.0 | 5.358 | 0.0088 | -0.0 | - | - | 3.1358 | Forearm 0.4856 |

| Frame | Left self pairs | Index 1 / 2 vs Middle 1 | Thumb/index | Index/middle | Middle/ring | Ring/little |
|---|---|---|---|---|---|---|
| 1137 | 218 | 137 / 81 | 0.8506..2.7354 | 0.2569..1.294 | 0.6903..1.3881 | 0.7995..1.1148 |
| 1138 | 128 | 89 / 39 | - | - | - | - |
| 1141 | 0 | - | 0.8348..1.79 | 0.6612..1.2149 | 0.6935..1.3874 | 0.7995..1.1148 |
| 1142 | 0 | - | 0.8292..1.7543 | 0.6704..1.214 | 0.6937..1.3874 | 0.7995..1.1148 |
| 1150 | 0 | - | 0.8292..1.7543 | 0.6704..1.214 | 0.6936..1.3874 | 0.7995..1.1148 |

| Hand | Wrist max mm @ frame | Peak step deg @ frame | Replay drift mm / deg / compression | Desk | Deck | Case | Nail |
|---|---|---|---|---|---|---|---|
| Left | 3.1358 @ 1150 | Index 3 10.7936 @ 1139 | 0 / 2.3e-05 / 2.354751e-08 | 0.815..10.991 | - | -0.0..7.547 | 5.358..19.681 |
| Right | 0.0 @ 1137 | Little 1 0.0 @ 1137 | 0 / 1.1e-05 / 0 | 22.395 | - | 337.617..340.806 | 338.731..341.981 |

## Windows receipt

Clean isolated Science-Fair-Birds checkout indy/video/frantisek111 at `c10188c6276ed666ba5827a602fb94dc43acce16`, Windows NT 10.0.26300, Blender 5.1.2, RTX 4060 Laptop GPU driver 617.14 with 5917 of 8188 MiB free. V11 Library present. OptiX was used for the earlier room prints. These checks do not render. RAM free 9316112 of 33233400 KiB, commit headroom 9033916 of 59835492 KiB, free disk 83202007040 bytes. Serial launches, 4096 MiB start threshold and 1024 MiB RAM and commit floors.

Before launching, compared with W04 at 8f62ebb and the W02 Down build. The following SHA-256 prefixes matched both receipts.

| Source | Prefix |
|---|---|
| human_pose.py | 19de121da023 |
| human_rig.py | 25865176b6b2 |
| interaction.py | b7320465db17 |
| saddle.py | 57be95b6d754 |
| hand.py | 88225b16ebed |
| check_hands.py | 6912095fd2c3 |
| skin.py | 7014422e486a |
| collision.py | eff7680fa3f4 |

Follow [HAND-CHECKS](HAND-CHECKS.md) with its absolute home and script variables. The two occupied destinations under Film/V11/Tests contain hands.blend, measurements.jsonl and summary.json. Logs and memory CSVs are alongside them. No retries. Both exited zero with review status and no technical errors. Verified MapV2, linked skin, all 56 source signatures and both project and trace hashes per run. Read all 32 rows, including all nine scheduled fresh checks.

```powershell
$options = @('--background','--factory-startup','--disable-autoexec','--python-exit-code','1','--python',$tool,'--','--home',$homeFilm)
& $blender @options --only release --out Tests/HandsRelease05
& $blender @options --only pickup --out Tests/HandsPickup05
```

| Folder | Study / wall seconds | Min free RAM / commit MiB | Peak GPU MiB | Project / trace SHA-256 prefixes |
|---|---|---|---|---|
| HandsRelease05 | 108.635 / 113.00 | 8571 / 7708 | 2040 | 174a643fd00e / 0949ff242399 |
| HandsPickup05 | 91.301 / 95.94 | 8485 / 7745 | 2040 | 42ad3e0b94f5 / 4d09ca59fb3e |
