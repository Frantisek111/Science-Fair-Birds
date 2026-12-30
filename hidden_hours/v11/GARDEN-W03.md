# Winter orchard W03 | Windows development studies

## Orchard and cabinet

![100 daylight](review/garden-w03-day.jpg)

At 100 the dark pole meets the cabinet without a visible gap. The mounting hardware is hidden. Compared with [W02](GARDEN-W02.md), the ridge has fewer straight poles and the snow gathers around more trunk bases. The dry leaves and branching shrubs break up the bare foreground. The left quarter is busy, with soft white buds crossing dark twigs and a strong lit snow edge behind them. A slim upright remains near the middle of the skyline. Several right-side conifers still share a similar outline. The [Oettern photograph](https://commons.wikimedia.org/wiki/File:Kahler_Apfelbaum_mit_%C3%84pfeln_im_Schnee_Ende_November,_Oettern,_Th%C3%BCringen_01.jpg) has finer irregular forks. The lower left window has exchanged scattered glints for a broad light patch that obscures seed.

![243 product](review/garden-w03-pane.jpg)

At 243 the [installed feeder](https://cdn.shopify.com/s/files/1/0782/9346/7416/files/Feeder_Bamboo5.6_480x480.jpg?v=1697612277) and [oblique reference](https://www.birdfy.com/cdn/shop/files/nest_3.png?v=1753254737&width=720) help check the projecting cheeks, roof and single rail. Both seed mixes and outlet piles read clearly. W02's horizontal reflection boundary at y 355 is absent. A small bright patch remains on the right upright. Packing still looks dense against the glass. The hedge behind the cabinet has repeated fork shapes. Several revisions changed planting, grain and lighting together, so W02 differences cannot isolate a single change.

All measurements use display brightness from Pillow L on the upper eight bits of the original RGB16 PNGs. Rectangles start at the upper left and exclude the last coordinate. These are image values, not calibrated light measurements.

| Picture and region | x range, y range | W02 median / P90 | W03 median / P90 |
|---|---|---:|---:|
| 100 left | 1132–1154, 365–474 | 72 / 95 | 88 / 128 |
| 100 right | 1218–1240, 365–474 | 73 / 99 | 96 / 124 |
| 100 lower left | 1132–1154, 460–489 | 71 / 104 | 151 / 171 |
| 243 left | 825–875, 235–590 | 68 / 122 | 80 / 127 |
| 243 right | 1066–1116, 235–590 | 83 / 132 | 94 / 142 |
| 243 above | 1066–1116, 235–355 | 101 / 140 | 87 / 130 |
| 243 below | 1066–1116, 355–475 | 66 / 124 | 98 / 148 |
| 243 lower right | 1066–1116, 385–590 | 66 / 124 | 100 / 148 |
| 243 bamboo | 920–1020, 180–390 | 147 / 151 | 152 / 163 |
| 243 roof | 850–1140, 104–117 | 50 / 52 | 52 / 54 |
| 243 snow | 1250–1320, 525–610 | 136 / 138 | 143 / 146 |

## Portrait at 411

![Openings disabled](review/garden-w03-head0.jpg)
![Openings enabled](review/garden-w03-head1.jpg)

Prefer **Head1**. The bright point above the diffuse reflection is smaller than the W02 rectangular catchlight. The lid remains round and conspicuous against the [reference eye](https://commons.wikimedia.org/wiki/File:Great_tit_(Parus_major),_North_Rhine-Westphalia.jpg). The cap gains texture and the cheek keeps its fine strands. The throat stays dark. The shoulder transition is softer than W02, though a smooth patch remains high on the olive back and the pale primary edges still repeat. Background grain is visible at 20 samples.

| Region | x range, y range | W02 median | Head0 median | Head1 median |
|---|---|---:|---:|---:|
| Throat | 1090–1190, 545–630 | 8 | 9 | 11 |
| Iris edge | 1145–1156, 343–361 | 13 | 16 | 17 |
| Eye | 1138–1225, 316–386 | 18 | 19 | 21 |
| Crown | 1100–1230, 220–285 | 15 | 16 | 22 |
| Cheek | 1025–1145, 402–475 | 140 | 144 | 159 |
| Bill | 1430–1470, 363–388 | 30 | 29 | 36 |

The eye rectangle includes the rim and some adjacent feathers. Its maximum rose from 140 to 209 across the pair.

## Feeder camera at 1068

![Openings disabled](review/garden-w03-view0.jpg)
![Openings enabled](review/garden-w03-view1.jpg)

Use **View1 for desk testing**. Both clean 13 mm captures meet the receipt checks in [stage.py](stage.py). The bright near eye, textured crown, pale cheek and bill separate better from one another. The iris measurement includes the catchlight. Its P90 rises from 25 to 147. The bib stays almost black. A bright sliver remains at the far eye. The lip hides the feet, so use the grip studies for contact.

The full view keeps the tray sides and mesh. Within the [square alert crop](displays.py) at x 558–1361 and full height, the bird stays centred with crown, legs, lip and several grains inside. Both tray sides fall outside. The wider detection view retains the full image. This is a framing check on the source. Screen reflections and readability on the actual handset remain untested.

| Region | x range, y range | W02 median | View0 median | View1 median |
|---|---|---:|---:|---:|
| Bib | 910–1010, 356–456 | 1 | 1 | 1 |
| Cheek | 895–930, 288–315 | 77 | 80 | 153 |
| Snow | 1270–1370, 356–456 | 126 | 143 | 143 |
| Near iris region | 909–922, 248–270 | 7 | 8 | 17 |
| Crown | 958–1030, 216–260 | 3 | 3 | 14 |
| Bill | 1016–1056, 286–304 | 21 | 22 | 45 |
| Throat | 936–1020, 317–350 | 0 | 0 | 1 |

Private test source `Film/V11/Tests/Garden03/View12048/001068.png` with adjacent study.json. SHA-256 `592b115e7edcb90982fd1a8e69171e19647c2a9a48c0e16736613c9ff603aa42`. Keep View02048 as the control.

## Windows receipts

Clean isolated Science-Fair-Birds Windows checkout `726316e439dc8ca64f8fe74c0e7f32e26d11f028`. Private V11 Library present, original MapV2 digest matched the previous native receipt before work. Blender 5.1.2, Cycles OptiX, RTX 4060 Laptop GPU on driver 617.14. Available / total MiB were 9195 / 32454 RAM, 9024 / 58433 commit and 5974 / 8188 GPU. Disk free 91272749056 bytes.

Follow [STAGE.md](STAGE.md) with factory startup, automatic execution disabled and one process at a time. Use `--component all --width 1920 --samples 20 --light day --build-only` for stage.py. Day uses garden, Pane product, Head portrait and View capture. The digit following Head or View is the explicit `--openings` value. Day and Pane used the default 1. Bounce 1, exposure −0.36, zero shutter. Matched camera, exposure, light, shutter and image settings to the corresponding W02 daylight controls. Pair members also match in maps, mist, bounce and source hashes.

Append Build to the case name under `Film/V11/Tests/Garden03/` for the private input, then use develop.py with that input and `--maps 2048` in a fresh process. Append 2048 to the case name for the output directory, e.g. `Head12048`. Both directories retain study.json. Logs and memory CSVs are adjacent. Checked project, PNG, MapV2 and 43 source digests per receipt. All 12 processes exited zero. No fallback, overwrite or sequence. Review copies are 1920 × 804, quality 97 JPEGs, 4:4:4 with descriptive metadata removed.

UTC receipt modification times on 2026-12-30. Durations are wall seconds. Memory gives start free commit / lowest free commit / lowest available RAM / peak GPU use in MiB across Windows. Samples roughly 0.7 seconds apart can miss spikes. The free commit guard was 1024 MiB.

| Case | Receipt UTC | Build s | Build memory | Develop s | Develop memory | Render s |
|---|---|---:|---|---:|---|---:|
| Day | 11:23:38 | 30.12 | 9054 / 6547 / 7217 / 1983 | 17.59 | 9017 / 2995 / 5165 / 3884 | 10.113 |
| Pane | 11:24:36 | 28.84 | 9030 / 6666 / 7244 / 1983 | 17.58 | 8975 / 2951 / 5160 / 3884 | 10.433 |
| Head0 | 11:26:15 | 66.86 | 8393 / 6033 / 6483 / 1983 | 23.70 | 9052 / 2081 / 4416 / 4564 | 10.977 |
| Head1 | 11:27:53 | 65.69 | 9030 / 6064 / 6403 / 1983 | 23.75 | 9032 / 2094 / 4426 / 4122 | 11.113 |
| View0 | 11:29:34 | 67.27 | 9014 / 6172 / 6508 / 1983 | 23.08 | 9018 / 1939 / 4330 / 4130 | 10.972 |
| View1 | 11:31:11 | 64.55 | 9017 / 6019 / 6285 / 1983 | 23.84 | 8939 / 1971 / 4353 / 4534 | 11.160 |

These are still comparisons. They do not establish parallax, temporal noise, final texture fidelity or approval.
