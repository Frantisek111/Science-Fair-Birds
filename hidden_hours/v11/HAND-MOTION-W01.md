# Hand motion W01 | Windows replay

**Revise the thumb paths and left webs.** All four projects replayed successfully. Tap and Cut require review. Enter and Relax have no flags. The revised left hand clears its own fingers, but the two thumbs now cross during the tap. The cut preserves the pose exactly at the recorded precision.

## Tap, 1211–1216

All six pictures flag left thumb/index stretch and ring/little compression. Pictures 1212–1216 also flag **between**. Every crossing involves Left Thumb 2. At 1213 the nail accounts for 12 of 196 pairs. All others involve Right Thumb 3. Locations are approximate world XYZ in mm.

| Picture | Right pad to glass mm | Right nail to case mm | Skin pairs | Nail pairs |
|---:|---:|---:|---:|---:|
| 1211 | 5.8765 | 10.055 | 0 | 0 |
| 1212 | 2.1395 | 6.318 | 108 | 0 |
| 1213 | 0.3229 | 4.501 | 184 | 12 |
| 1214 | 0 | 3.078 | 138 | 0 |
| 1215 | 0 | 3.628 | 187 | 0 |
| 1216 | 1.6218 | 5.800 | 128 | 0 |

At 1213 the skin group centres near (−133.47, −156.08, 126.23) and the nail near (−132.91, −163.30, 130.38). At 1214 and 1215 the skin groups centre near (−134.44, −167.21, 131.62) and (−134.43, −157.32, 132.25).

Compared with [W02](HAND-W02.md), the left case minimum improved from −0.192 to zero and the left self count from 308 to zero. The earlier between count was zero. Left nail minimum is now 5.383 mm. Peak absolute normal / lateral patch errors were 0.00160 / 0.00907 mm for the supporting thumb, at most 0.00005 / 0.00009 for the supporting index and middle, and 0.00003 / 0.03538 for the tapping index. Keep the index trajectory while separating the thumbs.

## Enter and release

W02's 2030 left self pairs per desk picture have cleared. At 1382 Thumb 3 remains 2.805 mm above the palm rest. The loaded index stays seated through return and its nail is the closest free part above Enter at +3.0782 mm throughout 1381–1384. Peak absolute normal / lateral errors are 0.00001 / 0.00007 mm. The release target hovers above right Shift with errors 0 / 0.00004 mm. At 1396 deck clearance has decreased from 9.671 to 9.065 mm.

| Picture | Right deck mm | Enter gap mm | Right Shift gap mm |
|---:|---:|---:|---:|
| 1381 | 4.305 | 0 | 8.634 |
| 1382 | 2.805 | 0 | 7.134 |
| 1383 | 3.555 | 0 | 7.884 |
| 1384 | 4.305 | 0 | 8.634 |
| 1395 | 8.912 | inactive | 12.8204 |
| 1396 | 9.065 | inactive | 12.9739 |
| 1397 | 9.091 | inactive | 13.0000 |

## Cut and web deformation

At 1255–1256 the stored targets match. Maximum corresponding skin and nail vertex travel is 0.000000 mm on both sides. Low edge clearance remains 119.2 mm through 1257. At 1256 pinch and support are both 1, with left thumb / index / middle gaps −0.0016 / 0 / 0 mm. Worst cut patch errors are 0.00159 normal and 0.00894 lateral in mm. Left case minimum is zero and nail minimum 5.383 mm. All three pictures retain the two left web warnings.

Extrema below are edge length relative to rest. The provisional review band is 0.5–1.8. The left middle/ring maximum also exceeds that band even though the summary names only the greatest stretch. All right webs remain inside the band.

| Window | Left thumb/index | Left index/middle | Left middle/ring | Left ring/little | Right overall |
|---|---|---|---|---|---|
| Tap | 0.6646–3.3975 | 0.7486–1.4228 | 0.8281–2.1799 | 0.4891–1.4814 | 0.7195–1.5684 |
| Cut | 0.6647–3.3974 | 0.7486–1.4228 | 0.8281–2.1798 | 0.4891–1.4813 | 0.7644–1.3178 |
| Enter | 0.9784–1.0982 | 0.9762–1.0082 | 0.9774–1.0363 | 0.9744–1.0427 | 0.7660–1.5608 |
| Relax | 0.9784–1.0982 | 0.9762–1.0082 | 0.9774–1.0363 | 0.9744–1.0427 | 0.6943–1.3014 |

## Motion and integrity

The first step in each window is zero by convention. Tap peaks at 1214 on the right (7.4495 mm wrist, 16.0705° Little 2) and 1215 on the left (0.1805 mm, 0.241° forearm). Right wrist / forearm maxima at Enter and Relax are 1.5 mm / 0.2375° at 1382 and 0.5667 mm / 0.0243° at 1396. The left hand stays fixed in both. Both hands have zero recorded steps through Cut.

All 16 whole pictures received fresh surface checks. Maximum wrist and compression replay errors were zero to reported precision. Largest angle error was 0.000029°. Pad gaps and peak web ratios reproduced exactly at stored precision. Build versus reopened normal and lateral errors differed by at most 0.00005 mm. All neutral crossing counts and both posed self counts were zero. Between counts were zero outside the listed tap pictures.

## Windows evidence

Clean isolated Science-Fair-Birds Windows checkout `acb7cab81620d46eb3ced27b1d4b8f280da613cf`, V11 Library present, Blender 5.1.2, RTX 4060 Laptop GPU on driver 617.14. Free / total MiB at preflight were 9119 / 32454 RAM, 8993 / 58433 commit, 5974 / 8188 GPU. Free disk 90637475840 bytes. Four fresh guarded processes exited zero with no replay errors. Checked all summary and measurement rows, MapV2, skin, 44 code digests, projects and traces. No renders.

Use the [PowerShell setup](HAND-CHECKS.md) with factory startup and automatic execution disabled.

```powershell
& $blender @options --only tap --out Tests/HandsTap01
& $blender @options --only enter --out Tests/HandsEnter01
& $blender @options --only relax --out Tests/HandsRelax01
& $blender @options --only cut --out Tests/HandsCut01
```

Private folders under `Film/V11/Tests/` hold hands.blend, summary.json and measurements.jsonl. Logs and memory CSVs are siblings. Windows samples may miss short peaks. GPU usage peaked at 1983 MiB throughout. RAM and commit floors were 1024 MiB.

| Folder | Study / wall seconds | Minimum available RAM MiB | Free commit start / minimum MiB |
|---|---:|---:|---:|
| HandsTap01 | 73.819 / 78.20 | 8604 | 9069 / 7919 |
| HandsEnter01 | 45.560 / 50.28 | 8470 | 9035 / 7917 |
| HandsRelax01 | 37.036 / 41.05 | 8539 | 8989 / 7618 |
| HandsCut01 | 38.102 / 43.31 | 8563 | 8921 / 7865 |

Triangle pairs do not measure penetration depth. Attached cuticles, tangencies, coplanar touches and shared vertices are excluded. Enclosure, sleeves and subframe crossings may escape detection. Device surfaces are analytical. Actual bevels, contact shadows and cuff appearance remain untested.
