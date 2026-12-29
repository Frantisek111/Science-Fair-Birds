# Editable approach check

Windows 11, Blender 5.1.2, revision `ae4e536a65687cf8ce4d698c995a1eb969ab8c61`. Paths below start in the local film folder. The reviewed movie is `Proof/RobinV2/Screening/Approach.mp4` (8,594,794 bytes). Open `Proof/RobinV2/Edit/Approach.blend` (6,263,055 bytes) to edit the sequence. Keep the adjacent Frames and Shots folders with it. Skills used were indy-team-rules, indy-vault and cinematic-film.

## Reopened edit

Factory startup created an empty sequencer even with an empty scene. The guard in `timeline.py` rejected it. In a fresh background process with automatic scripts disabled, I verified that no project was open and there were zero strips, then called `scene.sequence_editor_clear()` before running the unchanged script. No source project was modified.

The edit reopened at 1600 × 670, 24 fps, 287 pictures. Handles below are one-based, with exclusive ends.

| Channel | Handles | Material |
|---|---|---|
| 3 | [1, 142) | 04, global PNGs 434–574 |
| 3 | [142, 243) | 05 macro, 575–675 |
| 3 | [243, 288) | 05 recovery, 676–720 |
| 2 | [1, 288) | Packed effects |
| 1 | [1, 288) | Packed recording excerpt |

The source index resolves to `../Shots/04.blend` at 1 and `../Shots/05.blend` at 142. The attribution matched the model credit. Markers were 1, 22 (launch), 142, 215 (contact) and 243. At 320 × 134, the sequencer pictures at 1, 142, 215, 243 and 287 each had mean absolute difference 0 from their source PNGs.

Both unmuted tracks had volume 1.0. Each packed file matched its WAV by SHA-256 and contained 3,444,102 bytes. Blender’s reopened stereo mix differed from the reference by RMS 8.41 × 10⁻⁸. At sample frames 74,620, 223,860, 361,620 and 487,900 the measured shifts were zero and correlations rounded to 1.000000.

## Feeding landmarks

Factory import of the 609-bone source, `land_idle_A2` frame 53. XYZ in mm before carrier motion and scaling. The midpoint averages the two .005 bone heads. Bill bases are the rotation pivots. Tips are the most distal evaluated vertices along each bill bone’s local +Y among vertices weighted at least 0.5 to it.

| Landmark | Source XYZ | XYZ relative to hock midpoint |
|---|---|---|
| Leg.R.005 | −3.25 26.71 21.32 | −9.23 4.79 −0.15 |
| Leg.L.005 | 15.21 17.13 21.62 | 9.23 −4.79 0.15 |
| Midpoint | 5.98 21.92 21.47 | 0 0 0 |
| Eyeball.R | −17.99 −9.25 69.70 | −23.98 −31.17 48.23 |
| Eyeball.L | −11.78 −20.14 70.94 | −17.76 −42.06 49.47 |
| Head | −10.71 −12.43 69.28 | −16.69 −34.35 47.81 |
| Upper base | −16.96 −16.05 68.79 | −22.94 −37.97 47.32 |
| Upper tip | −33.87 −26.12 65.10 | −39.86 −48.04 43.63 |
| Lower base | −15.79 −15.71 65.94 | −21.77 −37.63 44.47 |
| Lower tip | −33.37 −25.86 64.92 | −39.36 −47.78 43.45 |
| Lowest masked body vertex | −2.95 25.33 20.80 | −8.93 3.41 −0.67 |

The lower-leg mask leaves 3,907 body vertices. The lowest point is off centre near a cuff. Within 2 mm of the midpoint’s X coordinate, the lowest retained vertex is 3.22 mm above the midpoint.

| Bone | Local X in source axes | Local Y | Local Z |
|---|---|---|---|
| Head | .4931 −.8644 .0986 | −.8602 −.5013 −.0933 | .1301 −.0388 −.9907 |
| Head.Upperpeck | .4931 −.8644 .0986 | −.8535 −.5026 −.1377 | .1686 −.0163 −.9856 |
| Head.Lowerpeck | .4931 −.8644 .0986 | −.8625 −.5005 −.0748 | .1140 −.0482 −.9923 |

Track the tips at bone-local (0, 20.00, 0.95) and (0, 20.33, −0.50) mm. Positive local X rotation turns +Y toward downward +Z. Dip Head with neck support, then rotate the lower bill about its own pivot to open the grip. At the bite in 06/79, test the seed against both evaluated tips. The unmodified pose still has the upper tip 43.63 mm above the hocks. The final reach requires a separate check.

## Eye at 04/140

The pale wedge persists in native and movie views. Camera rays at native y=778 hit Eyeball.R through x=2314, then body faces weighted to EyelidA.R.003 and .004 at sampled x=2318–2332. The wedge at (2323, 778) maps to pale UV1 colour (131, 122, 101). The separate glint at (2309, 769) maps to dark eye colour (38, 15, 15) and renders at (182, 184, 187). Adjust the lid pose if needed while retaining the corneal reflection.

## MapV1 offsets

Starts are global, cuts and events local, all zero-based. Add the start to each offset for the global picture. Add one more for the full-film Blender frame. These 17 sections span 2,640 pictures. Only 04–05 are in the verified edit.

| Shot | Start | Count | Cuts | Events |
|---|---:|---:|---|---|
| 01 | 0 | 174 | — | — |
| 02 | 174 | 140 | 77 | — |
| 03 | 314 | 120 | — | — |
| 04 | 434 | 141 | — | launch 21 |
| 05 | 575 | 146 | 101 | contact 73 |
| 06 | 721 | 188 | 47, 126 | bite 79 |
| 07 | 909 | 151 | 56 | capture 125 |
| 08 | 1060 | 162 | — | notice 11, tap 120 |
| 09 | 1222 | 267 | 86, 175 | key 126 |
| 10a | 1489 | 59 | — | — |
| 10b | 1548 | 50 | — | notice 8, tap 36 |
| 10c | 1598 | 70 | — | — |
| 10d | 1668 | 48 | — | key 24 |
| 10e | 1716 | 70 | — | — |
| 10f | 1786 | 62 | — | — |
| 11 | 1848 | 334 | 73 | — |
| 12 | 2182 | 458 | 256 | depart 177, title 272 |
