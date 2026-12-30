# Frost at the two rail contacts

The [first Windows grip study](BIRD-W02.md) measured two independent releases on
the 6 mm radius perch. At 683 the near chip had moved about 0.20 mm toward −X
while the second was seated. At 689 both had moved. In the actual 100 mm
images the smooth white faces stayed nearly continuous. The two central
deposits looked like parallel brush marks. Most small chips disappeared into
those highlights. The revised geometry below awaits Windows comparison.

## What survives a close-up

[Frost on a wooden rail](https://all-creatures.org/pica/frost-05a.html)
thins from a bright broken edge into tiny translucent beads. In the
[closer view along the grain](https://all-creatures.org/pica/frost-04a.html),
thin upright crystals lean across each other above dark gaps. In the
[sparser growth on red wood](https://all-creatures.org/pica/frost-2b.html),
light catches the plate edges while the timber shows through their faces.
These are visual references only. The sizes here are shot estimates.

In [impact.py](impact.py) the frost now consists of separate closed bodies.
Their positions use millimetres along Y and around the actual cylinder from
the crown toward −X. Each rounded grain has a buried narrow foot and a
bulging shoulder. Clear chips and thin upright plates lean out from some shoulders. Others stand
directly on the wood. Each group thins toward its perimeter, leaving open
pockets for shadows. A central tuft gives way to scattered diagonal crystals.
The positions of the thirteen released pieces and two short slips are reserved
before the stationary grains grow, so each release opens a real gap.

## Assembly

The stage calls `ctx.frost = impact.build(ctx)` once after both [product](PRODUCT.md) and [bird](BIRD.md) exist. The outdoor set is optional. This includes the isolated **grip** study. Skip isolated models and land. The caller owns lighting, shutter and cameras. The bare rail and bird stay unchanged.

The **Bamboo | Frost at contact** collection contains two fixed meshes and the
fifteen moving objects. All are children of **Landing rail** and use metres.
The returned namespace exposes `collection`, `rail`, `crust`, `fixed`,
`fragments`, `slips` and the shared `ice` material. Two Principled finishes
use IOR 1.31. Cloudy granules scatter light and wetter fracture faces transmit
more. The glints and shadows come from geometry under scene light.

The pad centres at Y −10 and +10 mm each require 7 mm of bare rail on either
side. Check the actual spreading toes and claws separately. The collection
records the following values for comparison after reopening.

| Property | Interpretation |
|---|---|
| `dry_half_width_m` | Smallest gap to either pad centre across all fixed vertices and the full Y travel of spheres enclosing the moving pieces. The build rejects values below 0.007. W02 measured 0.007519. |
| `bank_peaks_m` | Three maximum heights above the dowel within Y ±26 mm, ordered near, centre and far. Computed on the fixed vertices as √(X² + Z²) − 0.006 in rail space. |
| `seated_grains` | Fixed roots on the rail, excluding the facets attached to their tops. |
| `vertices`, `triangles` | All 17 objects. Aim below 40,000 vertices and the W02 count of 81,528 triangles. |

Each moving object also stores `seated_span_m`, the minimum and maximum
radial relief at rest. The build requires a buried base and an exposed top,
even for a study starting after release.

## What moves

Each footfall jars its own edge of the crust. The starting velocities and grain sizes are artistic estimates. About 0.85 ms of bird time passes between pictures 682 and 683. Inspect with zero shutter first. For a detached piece, subtract its saved `start_local_m` from its rail-local location. Use its `velocity_mps` and `terminal_mps` properties to check the applied motion.

```text
t = max(0, seconds(picture, depart) - seconds(release_picture, depart))
drag = terminal_mps / 9.81
response = drag * (1 - exp(-t / drag))
displacement = velocity_mps * response + Z * terminal_mps * (response - t)
```

Here Z is the up unit vector. [The same clock](motion.py) drives the wings and [garden](GARDEN.md). The approximation includes linear drag and decaying rotation. Once a piece reaches the ground it stays buried 8 mm into snow at the estimated landing point. An isolated grip uses the contract ground level. The two slips follow the cylinder for 9 and 7 ms and hold. One picture of handles on either side and linear interpolation preserve the contact boundary when seeking. The action holds constant before release and after settling.

| Absolute picture | Expected local movement from the seated pose |
|---|---|
| 681, 682 | Both banks intact. The near pad takes load at 682. |
| 683 | **Frost \| 682 Outer 1** has moved approximately (−0.20, −0.03, +0.12) mm. The far pad is still 0.925 mm high and its fragments remain seated. |
| 684, 685 | Far foot loads at 684. At 685 **Frost \| 684 Outer 1** is approximately (−0.17, +0.02, +0.08) mm from rest. |
| 697, 710, 719 | Slips stay 0.38 and 0.24 mm farther around the rail. Loose pieces fall out on the −X side, away from the X +22 mm lip and feed. Small gaps remain in the crust. |
| Bite, 1068, reverse departure | The breaks persist. Check the original kernel and the bill path, the lens view and the opposed claw as the foot turns out. |

## Comparison on the owner’s PC

Use the [stage instructions](STAGE.md) after the caller integrates this module. Keep auto-execution off. Use a fresh private destination for each authorised comparison.

1. Repeat W02 at 683 and 689 with `--kind feet --component grip --light neutral --width 1920 --samples 20 --shutter 0`. Compare the spaces between grains, the shadow under each pad and the same named fragments against the [saved W02 displacements](BIRD-W02.md). The seats changed, so subtract each new starting point. Use `--light rake --frame 683 --sharp` for ambiguous edges and contact in the 682–684 handles. Check for detached grains, intersections and denoising halos.
2. Compare the same 100 mm view under `--component all --light day` at normal focus. Check a native crop with and without denoising. Compare zero shutter with `--shutter 0.18`. Defocus can hide a submillimetre fragment. Check the sharp view before changing any sizes.
3. In the 480–719 project seek from 710 back to 683, then play through both impacts. Compare the same named objects against the isolated 683 result. Check intermediate positions at quarter pictures and inspect the front claws against the lip. The [native bird check](BIRD-CHECK.md) measures the clean cylinder. It cannot certify the visible ice. Save the actual revision, paths, peak memory, counts and any conflicts for review with Mark.
