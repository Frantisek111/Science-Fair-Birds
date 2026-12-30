# Native motion W02 | Windows verification

**All three checks passed.** Rebuilt and reopened the native projects at clean isolated Science-Fair-Birds revision `54ca8b1b8f818a996c4d10441afae6a8519896fd`. Windows, private V11 Library, Blender 5.1.2, RTX 4060 Laptop GPU on driver 617.14. Free / total MiB at preflight were 9217 / 32454 RAM, 9038 / 58433 commit and 5974 / 8188 GPU. Free disk 91431059456 bytes. One job at a time with the 1024 MiB RAM and commit floors and 8100 MiB GPU guard.

With the [Windows setup](BIRD-CHECK.md), the following exited 0 in 75.72 s. Minimum available RAM 8747 MiB, minimum free commit 8137 MiB, peak GPU usage 1983 MiB sampled system-wide.

```powershell
& $blender @options --out Tests/BirdMotion02
```

Private `Film/V11/Tests/BirdMotion02/` holds summary.json and each study's bird.blend, result.json and poses.jsonl. Log and memory CSV sit beside the directory. Verified MapV2, 42 source digests, all project and trace hashes and agreement between results and summary. All 358 whole-picture rows were consecutive. The four quarter-picture sweeps report 228 samples and zero locked drift. Individual subframe rows are unavailable.

| Study | Inclusive pictures | Sweeps | Elapsed s | Max control error mm | Verification max error mm |
|---|---|---|---:|---:|---:|
| Flight | 480–719 | 481–492, 666–695 | 37.888 | 0.00012037 | 0.00023866 |
| Feeding | 792–878 | 831–836 | 18.737 | 0.00000527 | 0.00001004 |
| Departure | 2567–2597 | 2574–2585 | 14.087 | 0.00003332 | 0.00006189 |

Maximum basis error 5.97 × 10⁻⁸ or less. The [W01](MOTION-W01.md) windows and events repeat. Timings increased from 10.675, 5.370 and 3.989 s. System load and source both vary.

## Pad gap to the nominal cylinder in mm

| Picture | First | Second | Comparison |
|---:|---:|---:|---|
| 489 | ~0 | ~0 | Last branch seat |
| 490 | 6.59683 | 6.60929 | W01 both 6.72257 |
| 681 | 0.96964 | 2.81833 | W01 0.97896 and 2.82447 |
| 682 | 0 | 1.850 | Near pad takes load |
| 683 | 0 | 0.925 | Far pad still clear |
| 684 | 0 | 0 | Both seated |
| 2582 | 0 | 0 | Last departure seat |
| 2583 | 20.62943 | 20.64528 | W01 both 20.76352 |

The first foot faces negative Y on arrival and positive Y on departure. The branch minimum was +0.000000894 mm, the rail minima zero. Launch to first contact still covers 0.402028304 animal seconds and 7.07 phase cycles. At 684 the closest toes were 0.12138 and 0.13255 mm clear versus 0.106 and 0.129 in W01. At 710 all eight toe gaps were 0.003849–0.003903 mm.

## Kernel

Attachment switched from zero to one at 834 and remained one through 878. The kernel stayed on the wire plane through 835 within 0.000001 mm. Minimum gap −0.000000276 mm. Clearance reached 0.336641 mm at 836, 1.324606 at 837 and 36.360820 at 847. Maximum centre error 0.00000768 mm. These match W01 to reported precision.

The sweeps can miss brief crossings. The nominal support and wire checks cannot establish visible contact with bark, frost or bill surfaces. No frames rendered.
