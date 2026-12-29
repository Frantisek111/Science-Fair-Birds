# Supplied Eurasian robin pose measurements

Windows, Science-Fair-Birds `d6bd32110dfe24287a1397d22310c1b346af162c`. Blender 5.1.2 factory scene, automatic scripts disabled, default FBX orientation and no image search. The private measurement copy matched the archived FBX by SHA-256. No render. See [asset notes](../film/ROBIN-ASSET.md) for attribution and import details.

The FBX 7400 import gave 609 bones, 15 actions, 30 fps and unit scale. One Blender unit equals 1,000 mm. Forward is −Y, right is −X and up is +Z. Tables use evaluated scene XYZ in mm before carrier motion. Source frames are one-based. Select the first slot of each `Bird|Bird|` action and evaluate the frame before reading the meshes.

## Joins and movement

Start and Land mean `land_fly_start_A` and `land_fly_end_A`. Air means `air_fly_A0`. Maximum corresponding vertex distances across body, wings and feathers were under 0.0002 mm at every listed join.

| End | Compatible first frame |
|---|---|
| Land 37 | Idle A0, A1, A2 or Start 1 |
| Idle A0 26, A1 73, A2 75 | Start 1 |
| Start 37 | Air 1 |
| Air 31 | Air 1 or Land 1 |

Loop Air 1–30. Avoid holding the duplicate endpoint. Nine helper heads differ at the Start/Air and Air/Land joins, by up to 119.48 and 270.00 mm respectively. Do not follow `Leg.Props` for travel. The stationary Root needs a carrier.

- **Launch.** Start 1 is folded. The right ankle lifts to Z 8.15 at 7, then drops to 2.50 at 12. Head Z reaches the first crouch low of 51.59 at 11. The first broad downstroke is 12. Stage departure over 15–16 as the ankle moves back to Y 27.91 then 34.13. By 20 the front toe trails at Y 55.11, Z −12.75. Lift the carrier for clearance. There is no unambiguous ground-release frame in this stationary clip. Frame 37 is the first exact Air match.
- **Wing sound.** Both distal .009 heads reach downstroke lows at Start 12, 18, 23, 28, 35 and Air 6, 14, 21, 29. The corresponding wing mesh Z lows are Start 13, 18, 23, 28, 35 and Air 7, 14, 22, 29. Both measures give Land 6 through the first 11 frames.
- **Landing.** Land 11 gives a raised fan. The right ankle peaks at 13. The body mesh crosses Z zero again at 16 after extension. Right ankle height reaches 3.04 at 19, then its Y travels 51.66 mm by 25. Pin each foot separately. Land 37 returns to folded perch.
- **Feeding.** Measure elevation from the midpoint of the two eyeballs to the bill tip against horizontal. Idle A0 is a quiet hold (−5.04° to −0.96°). A1 has its lowest bill at 30 (67.11 mm), lifts to +5.16° at 48 and pitches to −13.38° at 57. A2 at 53 gives the lowest idle bill (65.10 mm, −13.27°). Use it as the start of a reach. Add body and neck flexion and lower-bill motion for seed contact.

## Rig landmarks

`Root → Center → Head` carries `Head.Upperpeck`, `Head.Lowerpeck` and the eyes. The measured upper tip is fully weighted to Upperpeck at bone-local (0, 20, 0.95) mm. `EyelidA.R.001/.002` follow `Eyeball.R.001`, while .003–.006 follow Head. Check the lid skin before keying a blink. The neck bridges chest-side `Neck.005`–`.008` and head-side `NeckA..005`–`..008`. Rotating the chest alone will leave Head behind.

From `Spine.003.Chest`, the main wing chain is `wing.R.000 → .003 → .005 → .007 → .009`. Use .007 as the wrist proxy. In the folded pose .005 bends forward to .007 and .009 folds back. The right wrist moves from (−42.77, −12.52, 28.87) at Air 5 to (−16.75, 9.65, 62.95) at Land 37.

From `Spine.001.Pelvis`, follow `Leg.R.002 → .004 → .005 → .007` for the attachment, bend, hock and toe pivot. The .006 child points back up the shank. The front branches from `Toe.R.007` end in .006_end, .010_end and .013_end. The rear branch runs from `Toe.R.001` to .003_end. Mirror R to L. The imported `LegIK.R.001` is a baked helper under `Leg.Props.001` with no live IK constraint.

## Land landmarks

The torso low is the lowest body vertex dominated by a Spine or Neck group. Body low includes toes. Either minimum can switch vertices.

| Frame | Head pivot | Upper bill tip | Torso low | Body low |
|---|---|---|---|---|
| 10 | -1.87 -11.85 69.22 | -5.25 -38.03 62.48 | 2.71 34.22 29.78 | 11.86 -0.84 0.04 |
| 11 | -1.23 -7.96 78.53 | -4.17 -34.18 71.74 | 3.49 32.05 31.39 | -13.69 -4.30 8.16 |
| 13 | 0.69 -17.40 85.79 | -0.98 -44.15 80.84 | 4.54 19.85 32.71 | -4.83 -22.56 14.78 |
| 16 | 0.49 -47.00 76.36 | -0.42 -74.19 77.98 | 2.06 -6.28 28.52 | 10.70 -38.01 -0.31 |
| 19 | 0.38 -51.52 62.29 | -2.89 -78.40 65.40 | 0.83 -28.34 24.54 | 6.54 -18.70 -0.36 |
| 25 | 0.31 -14.19 49.51 | 0.39 -40.25 41.63 | -0.56 21.25 19.95 | 18.87 8.45 -0.45 |
| 37 | -0.84 -3.99 75.44 | 7.10 -30.03 75.98 | 6.60 26.60 24.39 | 17.33 -13.44 -0.43 |

| Frame | Attach R | Attach L | Hock R | Hock L |
|---|---|---|---|---|
| 10 | -7.44 25.17 43.22 | 9.93 22.66 43.18 | -4.49 31.69 29.33 | 10.12 25.40 26.72 |
| 11 | -6.75 24.76 45.52 | 10.47 21.13 45.58 | -4.34 25.01 28.89 | 11.02 18.02 28.37 |
| 13 | -5.66 13.46 47.08 | 11.39 9.12 47.35 | -6.21 1.57 31.47 | 12.67 -4.13 32.29 |
| 16 | -6.46 -16.80 41.32 | 10.76 -17.20 40.37 | -6.85 -19.71 22.69 | 11.51 -27.66 20.68 |
| 19 | -7.19 -16.96 37.38 | 9.96 -13.50 37.29 | -10.05 -20.03 18.49 | 10.01 -11.53 21.32 |
| 25 | -9.21 35.40 37.00 | 8.55 37.52 38.14 | -10.78 34.27 15.29 | 9.52 39.91 20.58 |
| 37 | -4.13 22.25 38.60 | 13.71 16.94 40.36 | -5.08 25.26 22.92 | 13.38 16.77 22.07 |

| Frame | Ankle R | Ankle L | Belly seam R | Belly seam L |
|---|---|---|---|---|
| 10 | -10.78 14.18 14.74 | 15.05 5.68 14.66 | -4.76 30.94 29.03 | 10.30 24.56 26.71 |
| 11 | -10.67 4.59 18.80 | 15.92 -3.58 20.11 | -4.66 24.21 28.96 | 11.17 17.21 28.65 |
| 13 | -11.06 -20.44 24.34 | 17.41 -26.48 26.20 | -6.52 1.04 32.08 | 12.80 -4.64 32.97 |
| 16 | -12.82 -39.05 10.47 | 16.17 -45.05 5.36 | -7.12 -20.48 22.99 | 11.76 -28.20 21.26 |
| 19 | -14.39 -37.39 3.04 | 14.40 -25.86 3.04 | -10.25 -20.81 18.81 | 10.30 -12.35 21.27 |
| 25 | -14.33 14.27 3.19 | 14.36 24.43 3.38 | -11.08 33.53 15.66 | 9.76 39.07 20.60 |
| 37 | -13.01 15.11 3.10 | 13.16 2.67 3.09 | -5.59 24.55 22.84 | 13.55 15.93 22.18 |

## Cuff boundary

The legs share a connected body mesh. On an adaptation copy only, sum weights for `Leg.R.005`, `.006`, `.007` and all `Toe.R.*` groups per vertex. Select sums ≥0.5. Repeat separately for L. Each side gives 920 selected vertices, 15 selected boundary vertices and 15 adjacent retained vertices. The belly seam above is the centroid of those **retained** neighbours. Selecting all leg groups reaches the torso.

At Land 37 the selected rim centres in .005 local mm are (0.17, 1.38, 0.08) R and (−0.18, 1.36, 0.16) L. Maximum retained distance from the .005 head across all six sampled actions was 2.65 mm rounded. Start with a 2.8 mm cover radius and verify overlap in the adapted shots. The source measurements alone cannot certify the replacement surface.
