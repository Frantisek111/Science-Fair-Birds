# Hand motion W02 | Windows replay

**The pivot cleared the thumb crossings. The left thumb/index web still needs review.** All six Tap pictures and all three Cut pictures flag that web. The other three left webs and all four right webs stay within the provisional 0.5–1.8 range. Compare [W01](HAND-MOTION-W01.md).

## Tap

The W01 crossings were Left Thumb 2 against Right Thumb 3 and, at 1213, the right nail. All those groups disappeared. Right glass and nail clearances stayed the same at recorded precision. The supporting thumb moved from a slight negative gap to a small positive one. Pinch and support stayed at 1. Low edge clearance ranged from 118.9469 to 119.2 mm.

| Picture | Right index to glass mm | Right nail to case mm | Left thumb gap mm | Between pairs W01 → W02 |
|---:|---:|---:|---:|---:|
| 1211 | 5.8765 | 10.055 | 0.0047 | 0 → 0 |
| 1212 | 2.1395 | 6.318 | 0.0047 | 108 → 0 |
| 1213 | 0.3229 | 4.501 | 0.0047 | 196 → 0 |
| 1214 | 0 | 3.078 | 0.0046 | 138 → 0 |
| 1215 | 0 | 3.628 | 0.0046 | 187 → 0 |
| 1216 | 1.6218 | 5.800 | 0.0047 | 128 → 0 |

Left case and nail minima were 0 and 5.383 mm. Left index and middle gaps were within 0.0001 mm of zero. Peak absolute normal / lateral patch errors in mm were 0.00467 / 0.02333 for the supporting thumb, 0.00005 / 0.00009 for the index, 0.00002 / 0.00009 for the middle and 0.00004 / 0.03535 for the tapping index. The thumb error increased from 0.00160 / 0.00907 but remains within the 0.20 / 0.70 mm inspection limits.

## Enter and Relax

Both windows returned `measured` with no warnings. Clearances match W01. Right Thumb 3 was closest to the palm rest. The index nail stayed 3.0782 mm above Enter as the closest free part throughout the stroke. Right Shift was the nearest other key. The release had no active key or free-digit test. Peak absolute normal / lateral errors were 0.00001 / 0.00007 mm on Enter and 0 / 0.00004 mm on the Shift hover target.

| Picture | Right deck mm | Enter gap mm | Right Shift gap mm |
|---:|---:|---:|---:|
| 1381 | 4.305 | 0 | 8.634 |
| 1382 | 2.805 | 0 | 7.134 |
| 1383 | 3.555 | 0 | 7.884 |
| 1384 | 4.305 | 0 | 8.634 |
| 1395 | 8.912 | inactive | 12.8204 |
| 1396 | 9.065 | inactive | 12.9739 |
| 1397 | 9.091 | inactive | 13.0000 |

## Cut and web strain

Across 1255–1256 the stored targets match and both hands show 0.000000 mm maximum corresponding skin and nail vertex travel. Through 1257 the low edge stays at 119.2 mm, pinch and support at 1. Left thumb / index / middle gaps are +0.0047 / 0 / 0 mm compared with −0.0016 / 0 / 0 in W01. Left case and nail minima remain 0 and 5.383 mm. Peak absolute normal / lateral errors in mm are 0.00467 / 0.02333 for the thumb, 0 / 0.00003 for the index and 0.00001 / 0.00008 for the middle.

Tap and Cut returned `review`. Their only warning was `Left web Thumb/Index` at 1211–1216 and 1255–1257. The peak fell from 3.3975 in Tap and 3.3974 in Cut to 2.2161 at every grip sample. It persists with the right hand withdrawn. Inspect the supporting thumb base before changing the tapping index again. The left middle/ring maximum fell from 2.1799 to 1.6006 in Tap and the ring/little minimum rose from 0.4891 to 0.6626.

The table gives edge lengths relative to rest across each window.

| Window | Left thumb/index | Left index/middle | Left middle/ring | Left ring/little | Right overall |
|---|---|---|---|---|---|
| Tap | 0.8742–2.2161 | 0.7479–1.4225 | 0.6885–1.6006 | 0.6626–1.3461 | 0.7195–1.5684 |
| Cut | 0.8742–2.2161 | 0.7479–1.4225 | 0.6885–1.6005 | 0.6627–1.3460 | 0.7644–1.3178 |
| Enter | 0.9778–1.0887 | 0.9762–1.0082 | 0.9774–1.0363 | 0.9744–1.0427 | 0.7660–1.5608 |
| Relax | 0.9778–1.0887 | 0.9762–1.0082 | 0.9774–1.0363 | 0.9744–1.0427 | 0.6943–1.3014 |

## Motion and replay

First steps are zero by convention. Tap peaks at 1214 on the right (7.2970 mm wrist versus 7.4495 in W01, 16.0705° Little 2) and 1215 on the left (0.1805 mm wrist, 0.2410° forearm). Right wrist and forearm maxima were 1.5000 mm and 0.2375° at 1382, 0.5667 mm and 0.0243° at 1396. The left hand stayed fixed in both desk checks. Neither hand stepped through Cut. No steps exceeded 15 mm or 25°.

All 16 whole pictures had fresh reopened surfaces and matched W01 targets. Neutral, built and reopened left self, right self and between counts were all zero with no crossing groups. Wrist and compression replay drift was zero at recorded precision. Maximum joint angle drift was 0.000029°. Pad gaps, surface clearances and peak web ratios reproduced exactly at stored precision. Normal and lateral patch errors changed by at most 0.00005 mm each.

## Windows evidence

Clean isolated Science-Fair-Birds checkout on Windows Win32NT, branch `indy/video/frantisek111`, revision `170b5d539732d264e763e02bdba7b90792ea9a20` including `ada2811`. Private V11 Library present. Blender 5.1.2, RTX 4060 Laptop GPU, driver 617.14. Preflight free / total MiB were 8932 / 32454 RAM, 8831 / 58433 commit, 5974 / 8188 GPU. Free disk 89,397,628,928 bytes.

Used the [PowerShell setup](HAND-CHECKS.md) at 24 fps with factory startup and automatic scripts disabled. Ran one fresh process at a time without rendering.

```powershell
& $blender @options --only tap --out Tests/HandsTap02
& $blender @options --only enter --out Tests/HandsEnter02
& $blender @options --only relax --out Tests/HandsRelax02
& $blender @options --only cut --out Tests/HandsCut02
```

Each private folder under `Film/V11/Tests/` holds hands.blend, summary.json and measurements.jsonl. Logs and memory CSVs sit alongside the folders. Verified the edit, skin, 46 code hashes per run, project and trace digests. All four exits were zero with no technical errors. RAM and free commit floors were 1024 MiB. Peak sampled GPU use was 1983 MiB throughout. Sampling can miss transient peaks.

| Folder | Study / wall seconds | Minimum available RAM MiB | Free commit start / minimum MiB |
|---|---:|---:|---:|
| HandsTap02 | 66.822 / 72.33 | 8360 | 8833 / 7734 |
| HandsEnter02 | 42.415 / 47.27 | 8319 | 8756 / 7849 |
| HandsRelax02 | 34.888 / 38.86 | 8359 | 8891 / 7777 |
| HandsCut02 | 37.820 / 42.17 | 8371 | 8870 / 8048 |

Triangle tests exclude attached cuticles, shared vertices, tangencies and coplanar touches. They can miss enclosure, sleeve contact and motion between pictures. Analytical device surfaces omit actual bevels. Web appearance, nail edges, shadows and cuff continuity still need visual inspection.
