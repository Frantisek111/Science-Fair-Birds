# Native motion W01 | Windows verification

**All three reopened studies passed.** The near pad first seats at 682, the far pad at 684. The kernel changes attachment at 834 and clears the wire at 836. Both pads remain seated through departure picture 2582. These are isolated numerical checks. The moving silhouette, feathers, support deformation and shadows still need visual review.

## Reproduction

Confirmed a clean isolated Windows Science-Fair-Birds checkout on `indy/video/frantisek111` at `2e53b1a1a51d6351e8d8e7b6d8e29598dc09536e`, the private V11 Library and Blender 5.1.2. The private MapV2 digest matched the preserved [edit identity](../FOLD-CHECK.md) before and after the checks. Used indy-team-rules, indy-vault and verify-and-stop.

With the [Windows setup](BIRD-CHECK.md), the following ran once in a fresh directory. It exited 0. Use a new destination for any subsequent test.

```powershell
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python hidden_hours/v11/check_bird.py -- --home $homeFilm --out Tests/Motion01
```

Private output under `Film/V11/Tests/Motion01/` contains `summary.json` and the three study folders below. Each retains `bird.blend`, `result.json` and `poses.jsonl`. Console output is in the sibling `Motion01.log`. The only warning came from `check_bird.py:70` using `PurePath.is_reserved()`, deprecated for removal in Python 3.15. PowerShell labelled that stderr stream NativeCommandError. The success summary and exit code agree. No renders or source changes.

## Coverage and timing

| Folder | Whole pictures inclusive | Count | Quarter-picture sweeps inclusive | Samples | Elapsed s |
|---|---|---:|---|---:|---:|
| flight | 480–719 | 240 | 481–492 and 666–695 | 45 + 117 | 10.675 |
| feeding | 792–878 | 87 | 831–836 | 21 | 5.370 |
| departure | 2567–2597 | 31 | 2574–2585 | 45 | 3.989 |

Independently checked all 33 source hashes, three project hashes and three trace hashes against the receipts. Each result matched its summary entry. The 358 whole-picture rows were consecutive within each study. Sweep endpoints and counts matched four subdivisions per interval plus the last endpoint, 228 samples in total. Individual subframe rows are not retained, so only sweep aggregates and selected whole-picture gaps can be reviewed afterwards.

MapV2 has 2,880 absolute pictures at 24 fps and 48 kHz, or 2,000 samples per picture. Recomputed the bite and departure from section starts plus event offsets. Independently integrated the cubic speed curves using Simpson's rule on each picture interval, setting release at 489 to zero. The largest discrepancy from trace seconds was 7.11e-14 s. Launch to first contact spans 193 screen intervals (8.041667 s), 0.402028304 s of animal motion and 7.07 phase cycles. The clock and phase fields are reference values. The saved control transforms were measured after reopening. Their maximum position error was 0.000121 mm rounded upward and maximum basis error was 5.97e-8 or less.

## Contact and release

Pad gaps below are in millimetres from the nominal 6 mm radius support. The first foot faces negative Y on arrival and positive Y on departure.

| Picture | First pad | Second pad | Event |
|---:|---:|---:|---|
| 489 | ~0 | ~0 | Last seated branch pose |
| 490 | 6.72257 | 6.72257 | Both clear |
| 681 | 0.97896 | 2.82447 | Both approaching |
| 682 | 0 | 1.850 | Near seated |
| 683 | 0 | 0.925 | Far still clear |
| 684 | 0 | 0 | Both seated |
| 2582 | 0 | 0 | Last seated departure pose |
| 2583 | 20.76352 | 20.76352 | Both clear |

All sweeps reported 0 mm maximum locked drift for a 0.002 mm limit. The minimum over pads and digits on each side was +0.000000894 mm at the branch and 0 mm in each rail sweep. No sampled early contact, delayed release, penetration or lip-envelope failure occurred. At 684 the closest individual toe gaps were 0.106 and 0.129 mm. At 710 all eight toe gaps were 0.00383–0.00389 mm. The continuing toe closure is distinct from pad seating. Quarter-picture sampling can miss shorter events.

## Feeding transfer

The saved attachment influence was zero through 833 and one from 834 through 878. The kernel remained on the deck through 835 within 0.000001 mm. The minimum deck gap was -0.000000276 mm, within the 0.005 mm tolerance. Clearance reached 0.336641 mm at 836, 1.324606 mm at 837 and 36.360820 mm at 847. Maximum centre error against the requested trajectory was 0.00000768 mm. The transfer check measures attachment, pose and clearance against the wire plane. Actual visible bill contact still needs inspection.
