# V8 native picture sequence

## Windows render

The approved Science-Fair-Birds checkout was clean at `d4d60b32cf60e1313ccc6be1ce00234a94358cee` on `indy/video/frantisek111`. I used indy-team-rules, indy-vault and cinematic-film. All paths below start at the owner's private `Videos/The Hidden Hours/Film/V8/` folder. The 24 fps MapV2 edit and `Review/Animatic/audit.json` selected 17 cameras. Blender 5.1.2 used Cycles, OptiX on the RTX 4060 Laptop GPU, AgX and the master adaptive threshold of 0.035.

The single serial queue started 30 December 2026 at 00:20:04 UTC and ended at 07:31:17 UTC. It ran for 7 h 11 min 13 s without interruption or a restart. No power settings were changed. The 2,880 RGB16 PNGs at 3840 × 1608 total 57,227,742,224 bytes. The drive reported 162.34 GiB free at launch and 107.96 GiB at completion.

## Lens cap

Before the queue, three isolated 07 pictures at offsets 43, 44 and 45 took 29.67, 29.90 and 30.62 seconds at 384 samples. The warm average was 30.26 seconds. The `Frames/Pilot384/07/` receipt matched Pilot192 apart from the cap. I compared the same native reflection areas and residuals used in [the earlier lens checks](CODEC-CHECK.md). The bright edge looked smoother and residual standard deviation fell in all nine comparisons. Some screen-fixed texture persists.

| Patch centre | 192 samples at 43 / 44 / 45 | 384 samples at 43 / 44 / 45 |
|---|---|---|
| 2064, 936 | 2.869 / 2.778 / 2.836 | 2.118 / 2.048 / 2.084 |
| 2328, 732 | 2.980 / 2.807 / 2.872 | 2.638 / 2.455 / 2.345 |
| 2130, 630 | 1.844 / 1.167 / 1.111 | 1.360 / 1.137 / 1.038 |

## Timing and storage

The fresh `Frames/Final/` selection reused 18 pictures and eight recipes verified by SHA-256. Pilot32 supplied 11, Pilot48 supplied 01, 09 and 12, Pilot64 supplied 04, 05 and 06, and Pilot384 supplied 07. The initial plan counted 2,862 pending. Each camera's elapsed time includes opening and checking it. Seconds per new picture exclude reused pictures from the denominator.

| Camera | Cap | Total | New | Elapsed s | s/new | PNG bytes |
|---|---:|---:|---:|---:|---:|---:|
| 01 | 48 | 203 | 201 | 1327.837 | 6.61 | 4,770,592,330 |
| 02 | 64 | 145 | 145 | 1502.167 | 10.36 | 3,677,555,447 |
| 03 | 64 | 120 | 120 | 1115.864 | 9.30 | 3,173,535,642 |
| 04 | 64 | 141 | 139 | 1079.325 | 7.76 | 3,446,000,330 |
| 05 | 64 | 146 | 143 | 2260.131 | 15.81 | 3,683,286,711 |
| 06 | 64 | 188 | 186 | 3534.328 | 19.00 | 5,047,251,955 |
| 07 | 384 | 151 | 148 | 3163.114 | 21.37 | 3,580,088,727 |
| 08 | 48 | 162 | 162 | 975.436 | 6.02 | 3,117,281,803 |
| 09 | 48 | 297 | 295 | 2107.718 | 7.14 | 4,899,778,717 |
| 10a | 64 | 65 | 65 | 831.997 | 12.80 | 1,659,567,354 |
| 10b | 48 | 50 | 50 | 280.904 | 5.62 | 991,987,621 |
| 10c | 64 | 69 | 69 | 963.326 | 13.96 | 1,824,920,332 |
| 10d | 48 | 48 | 48 | 225.610 | 4.70 | 481,775,564 |
| 10e | 64 | 87 | 87 | 934.369 | 10.74 | 2,232,507,088 |
| 10f | 48 | 81 | 81 | 520.693 | 6.43 | 1,891,539,523 |
| 11 | 32 | 420 | 418 | 1667.041 | 3.99 | 3,089,701,572 |
| 12 | 48 | 507 | 505 | 3382.604 | 6.70 | 9,660,371,508 |

The original records are in `Frames/Final/Logs/20261230-012004-918700/completed.jsonl`. See `plan119.log`, `master119.log` and `done119.log` for the two plans and the render. The final master plan exited successfully with zero pending across the 17 cameras.

## Independent checks and handoff

The final audit took 122.4 seconds. It checked the 17 receipts against the reviewed camera hashes, renderer, edit clock, sample caps and device. It verified the dimensions, bit depth, RGB colour type, PNG integrity, exact file ranges and byte totals. Pictures 000000 through 002879 had 2,880 distinct SHA-256 file digests. The 18 reused pictures and eight recipes still matched their pilot files. The private digest list is `master119.sha256`, with paths relative to `Frames/Final/`. See `audit119.log` for cumulative counts.

I inspected selected full compositions and native crops with private words masked. Numbers below are global, zero-based pictures unless a shot is specified.

* **Opening and flight.** Focus moves from the frosted twig at 0 to the bamboo and lens at 110 and 202–203. The cut at 347–348 reveals the robin. At 467–468 the framing widens before launch. The bird leaves the branch at 489–491. At 578 and 608 the wing tips remain inside the picture. The near wing approaches the lettering at the macro cut to 609.
* **Grip and feeding.** At 05/72 the near pad is above its shadow. The pad meets the rail at 73 and the shadow tightens under it through 74. At 75–76 both feet settle, the claws turn around the rail and loose snow separates below. The grip wraps farther at 709 before the wide recovery at 710. At 834 the bill tips meet the striped seed. At 987 a small amount of fixed stipple remains in the blue lens reflection.
* **Recording and display.** The frontal capture at 1068 reappears on the phone at 1214 and 1255. The handoff at 1256 and key contact at 1382 are visible. At 1431 and 1552 the highlighted entry sits above the next input cell. The sheet at 2025–2026 leads into the demonstration chart. At 2372 the two equal peaks, hour scale and demonstration label are visible.
* **Closing.** The cut to the feeder at 2373 restores the night exterior. The departing silhouette is visible across 2660–2661. The last picture at 2879 holds the title, question and accented credit above the garden.

The sampled checks revealed no new blocking defect. Use `Frames/Final/` with the same `Shots/` and MapV2 for assembly. This check covers the image sequence. Native encoding, audio synchronization and delivery playback require separate checks.
