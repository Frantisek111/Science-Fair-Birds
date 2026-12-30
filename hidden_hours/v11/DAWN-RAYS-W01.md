# Dawn at 100 | W01 ray check

**The first stalk in the first border group crosses all five sampled rows.** Of 105 rays, 25 first hit `Border  •  Brittle stems` within 1.3 m. The other 80 returned no hit within that distance. The run of 24 main stem hits moves left from x1504–1508 near the top to 1486–1496 near the bottom. Faces 63–67 join rings 7 and 8. Faces 73–75 join rings 8 and 9. The extra ray at (1520,16) hits face 88 on the first six-sided umbel spoke, after the 90 main vertices. The stems starting at 679 and 1468 supplied no sampled first hits.

The saved forest.py digest matches this checkout. In [forest.py](forest.py) the first group in _border has nominal XY (−1.91, −0.925) m, reach 1.71 m and count three. The first tube starts at world (−1.905352, −0.926945, −1.628400) m. Its tip and attached spoke both matter when adjusting the plant.

## Registered first hits

Camera | Garden at (−2.452719, −0.960725, −0.301608) m, frame 100, 32 mm, 1920 × 804 at 100%, no border. Top-left pixel centres at x1480 through 1520 inclusive in steps of two, y16, 204, 402, 600, 788. Per-row hits 4, 4, 5, 6, 6. The evaluated scene uses the inverse camera projection with saved pixel aspect and normalized world directions. Face and vertex indices are zero-based. Coordinates rounded to six decimals.

| y | x | Face | Vertices | World XYZ m |
|---|---|---|---|---|
| 16 | 1504 | 73 | 73,74,83,82 | -1.826727, -0.848806, -0.056620 |
| 16 | 1506 | 74 | 74,75,84,83 | -1.826749, -0.849525, -0.056769 |
| 16 | 1508 | 75 | 75,76,85,84 | -1.826361, -0.850172, -0.056756 |
| 16 | 1520 | 88 | 95,90,96,101 | -1.812463, -0.852089, -0.052176 |
| 204 | 1500 | 73 | 73,74,83,82 | -1.821712, -0.842821, -0.126785 |
| 204 | 1502 | 74 | 74,75,84,83 | -1.821810, -0.843554, -0.126910 |
| 204 | 1504 | 75 | 75,76,85,84 | -1.821603, -0.844228, -0.126951 |
| 204 | 1506 | 75 | 75,76,85,84 | -1.820915, -0.844814, -0.126859 |
| 402 | 1494 | 63 | 63,64,73,72 | -1.815481, -0.835768, -0.199453 |
| 402 | 1496 | 64 | 64,65,74,73 | -1.816552, -0.836691, -0.199682 |
| 402 | 1498 | 65 | 65,66,75,74 | -1.816668, -0.837425, -0.199756 |
| 402 | 1500 | 65 | 65,66,75,74 | -1.816543, -0.838111, -0.199793 |
| 402 | 1502 | 66 | 66,67,76,75 | -1.815906, -0.838699, -0.199747 |
| 600 | 1490 | 63 | 63,64,73,72 | -1.810885, -0.829819, -0.271497 |
| 600 | 1492 | 64 | 64,65,74,73 | -1.811465, -0.830647, -0.271540 |
| 600 | 1494 | 65 | 65,66,75,74 | -1.811599, -0.831383, -0.271563 |
| 600 | 1496 | 65 | 65,66,75,74 | -1.811476, -0.832067, -0.271573 |
| 600 | 1498 | 66 | 66,67,76,75 | -1.810970, -0.832674, -0.271566 |
| 600 | 1500 | 67 | 67,68,77,76 | -1.809632, -0.833116, -0.271520 |
| 788 | 1486 | 63 | 63,64,73,72 | -1.806151, -0.824092, -0.338883 |
| 788 | 1488 | 64 | 64,65,74,73 | -1.806655, -0.824907, -0.338833 |
| 788 | 1490 | 65 | 65,66,75,74 | -1.806864, -0.825658, -0.338801 |
| 788 | 1492 | 65 | 65,66,75,74 | -1.806744, -0.826339, -0.338788 |
| 788 | 1494 | 66 | 66,67,76,75 | -1.806419, -0.826977, -0.338787 |
| 788 | 1496 | 66 | 66,67,76,75 | -1.805737, -0.827542, -0.338806 |

## Ring centres in world metres

Each centre averages nine successive tube vertices starting at the listed first vertex plus nine times the ring number.

| Ring | First vertex 0 | First vertex 679 | First vertex 1468 |
|---|---|---|---|
| 0 | -1.905352, -0.926945, -1.628400 | -1.957493, -0.897559, -1.623143 | -1.848953, -0.943959, -1.633456 |
| 1 | -1.890770, -0.912912, -1.454609 | -1.991389, -0.927802, -1.436394 | -1.834765, -0.952055, -1.483073 |
| 2 | -1.876187, -0.898879, -1.280818 | -2.025284, -0.958045, -1.249644 | -1.820576, -0.960150, -1.332690 |
| 3 | -1.860977, -0.883791, -1.107175 | -2.052589, -0.982980, -1.061269 | -1.819673, -0.963211, -1.182237 |
| 4 | -1.838984, -0.860919, -0.902121 | -2.072476, -1.002850, -0.840703 | -1.850932, -0.955027, -1.003971 |
| 5 | -1.816364, -0.836993, -0.697227 | -2.085710, -1.017354, -0.619045 | -1.895352, -0.941822, -0.827469 |
| 6 | -1.802248, -0.822307, -0.491181 | -2.098433, -1.030081, -0.397237 | -1.915461, -0.936535, -0.648979 |
| 7 | -1.804504, -0.825310, -0.343611 | -2.108401, -1.037938, -0.238405 | -1.891964, -0.945261, -0.518399 |
| 8 | -1.815307, -0.837598, -0.196270 | -2.117854, -1.044016, -0.079451 | -1.844315, -0.961799, -0.392263 |
| 9 | -1.826111, -0.849885, -0.048929 | -2.127308, -1.050095, 0.079504 | -1.796667, -0.978337, -0.266127 |

## Windows receipt and limits

Clean isolated Science-Fair-Birds checkout indy/video/frantisek111 at `7ec38d23406600be494f40f110edb84e0aa0313b`. Private V11 Library present. [Garden W06](GARDEN-W06.md) built at 39b894a. Film/V11/Tests/Garden06/DawnBuild/garden.blend matched study.json before and after, SHA-256 `aa030bf8e92d70e72a09a860e33441495e2e5257b17ff312af263a2f1308454d`.

Windows 10.0.26300, Blender 5.1.2 with OptiX device RTX 4060 Laptop GPU, driver 617.14. Free GPU 5917/8188 MiB, RAM 8480136/33233400 KiB, free commit 8591796 KiB, free disk 79584645120 bytes. One background factory-startup process with autoexec disabled, project path, Python exit code 1 on error and read-only Python expression. Exit 0 after 5.25 s. Sampled minimum free RAM and commit 7877 and 7858 MiB, peak GPU use 2040 MiB. Both 1024 MiB guards held.

No render or scene save. The rays describe the nearest surface along a sparse grid. They cannot establish full silhouette width, focus blur, hidden geometry, clearance between samples or motion at adjacent frames. Skills used were indy-team-rules, indy-vault, cinematic-film and verify-and-stop.
