# Winter grove and feeder camera | W02 technical inspection

Use **Day** at 100 and **On** at 243 for the next comparisons. No approval or sequence follows from these diagnostic stills.

## Clearing at 100

![Day](review/garden-w02-day.jpg)
![Sky](review/garden-w02-sky.jpg)

The wooded ridge fills the open horizon in [W01](GARDEN-W01.md). Day separates the shoulders of the hill and keeps the black support distinct below the tray. The snow cap clears the closest branches in this view. The distant saplings still form conspicuous rows of near-vertical poles. Some thicker trunks end abruptly at the snow. Against the [Oettern photograph](https://commons.wikimedia.org/wiki/File:Kahler_Apfelbaum_mit_%C3%84pfeln_im_Schnee_Ende_November,_Oettern,_Th%C3%BCringen_01.jpg), the grassy tufts are isolated, the forks repeat and the clearing has little fine cover. The foreground heads have smoother white caps than the irregular [frosted seedheads](https://www.rhs.org.uk/garden-inspiration/seasonal/winter-seedheads). The left fir remains soft. Parallax and edge clearance during motion are untested.

Sky deepens the silhouettes but loses both seed mixes. At x 1132 and 1218, width 22, y 365–473, Day has window medians 72 and 73 versus 11 and 5 for Sky. Day leaves a bright fleck cluster at the left outlet. The two lighting setups differ in several ways, so this pair alone cannot quantify haze.

## Reflected light at 243

![Bounce disabled](review/garden-w02-off.jpg)
![Bounce enabled](review/garden-w02-on.jpg)

The [oblique product view](https://www.birdfy.com/cdn/shop/files/nest_3.png?v=1753254737&width=720) and [front view](https://cdn.shopify.com/s/files/1/0782/9346/7416/files/Feeder_Bamboo5.6_480x480.jpg?v=1697612277) show the single projecting perch and distinct glazed bays. On restores that separation and the vertical bamboo grain. The top right reflection has a hard horizontal edge around y 355. The front layer still looks unusually tightly packed, with dark blocks under both outlets. W01 daylight also showed a reflection band and dark seed. Compare only the matched W02 pair numerically.

Display values from the private PNGs using Pillow L on the upper eight bits, top left origin, end coordinates excluded. Entries give median / 90th percentile. No sampled region reached 255.

| Area | x, y | Off | On |
|---|---|---:|---:|
| Left seed | 825–875, 235–590 | 31 / 42 | 68 / 122 |
| Right seed | 1066–1116, 235–590 | 31 / 73 | 83 / 132 |
| Right below reflection | 1066–1116, 385–590 | 26 / 35 | 66 / 124 |
| Bamboo | 920–1020, 180–390 | 87 / 90 | 147 / 151 |
| Roof | 850–1140, 104–117 | 32 / 33 | 50 / 52 |
| Snow | 1250–1320, 525–610 | 135 / 138 | 136 / 138 |

## Portrait at 411

![Portrait](review/garden-w02-head.jpg)

The grey background separates the crown and bill. The cheek retains directional strands, though they lie in very similar lines. Compared with the [great tit photograph](https://commons.wikimedia.org/wiki/File:Great_tit_(Parus_major),_North_Rhine-Westphalia.jpg), the eye is dark with a broad rectangular reflection and heavy rim. Compared with [Bird W02](BIRD-W02.md), the shoulder covers more of the dark notch. The white tips still form regular scallops and the primary edges look stacked. Grain is obvious in the defocused background at 20 samples.

## Feeder camera at 1068

![Physical sensor view](review/garden-w02-view.jpg)

The 13 mm camera centres the great tit between both tray sides. Seed is visible on the mesh. The legs reach the rail line but the lip hides the toes, so this angle cannot establish grip. The face and bib nearly disappear against bright snow. Median L in the bib (910,356 to 1010,456) is 1, near cheek (895,288 to 930,315) 77 and snow (1270,356 to 1370,456) 126. A bright sliver outlines the far eye. Test soft fill from the camera side before approving a phone crop.

Private desk test input `Film/V11/Tests/Garden02/View2048/001068.png` and adjacent `study.json` meet the [capture checks](stage.py) for kind, component, frame, MapV2, clean flag and picture digest. SHA-256 `25e8ba89626799b8c3c3c988e02d06a44ed7ed2799ec92da3ad1e690f602222c`.

## Windows reproduction

Clean isolated retry at `5dd385b0c63e64e925af361d35428e3e7fe031d8` using the [split procedure](STAGE.md). Under `Film/V11/Tests/Garden02/`, append `Build` to each case name for the project, then `2048` to the case name for the developed six-digit PNG. Each directory has its own study.json. Logs and CSVs sit beside the directories.

Use stage.py with `--component all --width 1920 --samples 20 --build-only`, garden (Day and Sky), product (Off and On), portrait (Head), capture (View). Use daylight except `--light sky` for Sky, explicit `--bounce 0` for Off and `--bounce 1` for On. Follow each with a separate develop.py process at `--maps 2048`. All 12 commands exited zero. OptiX, RGB16 1920 × 804, exposure −0.36, denoise enabled, shutter zero. Verified all six project and picture digests, 40 source hashes per receipt, clock, texture ceiling and matched camera and settings within both pairs. The 35 mm garden and 64 mm product pairs are different framings. All JPEGs preserve native dimensions at quality 97, 4:4:4, with descriptive metadata removed.

Times are seconds. Wall times include startup and monitoring. Each memory entry gives free commit at start / minimum free commit / minimum available RAM / peak GPU used in MiB across the system. Samples roughly 0.7 seconds apart can miss spikes. Commit limit observed at start was 58433 MiB.

| Case | Build wall | Build memory | Develop wall | Develop memory | Render only |
|---|---:|---|---:|---|---:|
| Day | 17.56 | 8247 / 5535 / 7179 / 2901 | 13.83 | 7866 / 2162 / 5259 / 4425 | 8.398 |
| Sky | 26.00 | 8054 / 5772 / 6814 / 2314 | 15.42 | 8274 / 2243 / 4864 / 4019 | 8.504 |
| Off | 26.23 | 8297 / 5642 / 6828 / 2319 | 17.64 | 8286 / 2292 / 4966 / 4146 | 10.588 |
| On | 25.39 | 8399 / 5706 / 6960 / 2216 | 17.70 | 8440 / 2792 / 5138 / 3998 | 10.407 |
| Head | 62.86 | 8478 / 5513 / 6232 / 2107 | 25.33 | 8620 / 1489 / 4053 / 4223 | 12.542 |
| View | 62.83 | 8689 / 5735 / 6291 / 2098 | 24.61 | 8673 / 1527 / 4161 / 4224 | 11.861 |

The portrait had only 465 MiB above the guard at its tightest sample. Free commit recovered to 8640 MiB before the capture build. Keep the guard and serial scheduling. These trials cannot establish headroom for unrestricted maps or separate the effects of the process split, texture cap and source changes.

## Daylight memory stop at 100

Windows, clean isolated Science-Fair-Birds at `fceb2da1a8c0c4165d3001c20d93fd839c5a4004`. Blender 5.1.2, OptiX RTX 4060 Laptop GPU, driver 617.14. Preflight found 5321 of 8188 MiB GPU free, 8508072 of 33233400 KiB physical memory available and 92727705600 bytes of free disk.

The first `--kind garden --component all --light day --width 1920 --samples 20` study constructed 1508 objects in 11.9 s and reopened the 35 mm f/6.3 camera at 2.817 m focus. At 19.17 s, system commit headroom reached 748 MiB, below the 1024 MiB guard. The monitor stopped Blender at 19.55 s with exit code 1. No Python traceback, picture or completed receipt. Available RAM fell from 8513 to 4736 MiB and whole-device GPU usage peaked at 5574 MiB in sampled data. After exit, Windows reported 7935 MiB free against a 58433 MiB commit limit. Starting commit and the limit at peak were not logged.

Private `Film/V11/Tests/Garden02/day/garden.blend` is 49825938 bytes, SHA-256 `1ce9d5c6a93d1f9368fe7003505be36cc32f9f51a46629f27c066fc21574a139`. Logs and memory samples remain in `Garden02/day.log` and `Garden02/day.csv`. Wooded banks accounted for 6376576 placed triangles from 252090 unique triangles. Every requested outdoor view includes this environment. The counts alone cannot isolate the cause of the commit peak.
