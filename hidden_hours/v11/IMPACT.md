# Frost at the two rail contacts

These are source predictions for the Windows inspection. The [first garden pictures](GARDEN-W01.md) predate the contact layer. They establish the product scale, colours and illumination. No close-up of this frost has been approved.

## Assembly

In the exterior stage or preview call `ctx.impact = impact.build(ctx)` once after both [product](PRODUCT.md) and [bird](BIRD.md) exist. The outdoor set is optional. This includes the isolated **grip** study. Skip isolated models and land. The caller owns lighting, shutter and cameras. Neither the bare rail nor the bird is modified.

The **Bamboo | Frost at contact** collection contains two fixed meshes, thirteen detached clumps and two pieces that slip and catch. All are children of **Landing rail** and use metres. The returned namespace exposes `collection`, `rail`, `crust`, `fixed`, `fragments`, `slips` and the shared `ice` material. The two procedural finishes use the cool range of the roof deposits with finer relief for the 100 mm shot. Exposed chips have flat bevels around tilted faces. Highlights come from the scene. The collection reports the actual triangle count and dry half-width on construction. No image, particle cache or runtime script is added.

The two pads land at Y −10 and +10 mm. The builder checks their centre line at the two cues. Each has at least 7 mm of bare rail on either side along Y. The short central slivers lie down the −X face. The check covers fixed vertices and the full Y travel of spheres enclosing the rotating pieces. This measures clearance from the two pad centres. Inspect the evaluated spreading toes, claws and moving skin separately.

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

1. Start with `--kind feet --component grip --light rake --frame 683 --sharp --shutter 0`. Reopen the saved project. Compare the dry gaps and both loaded states in the 682–684 handles. Inspect individual plate edges, the occlusion line under each pad and the bare bamboo between the digits. Look for grain intersections, detached fragments before contact or a halo from denoising.
2. Compare the same 100 mm view under `--component all --light day` at normal focus. Check a native crop with and without denoising. Compare zero shutter with `--shutter 0.18`. Defocus can hide a submillimetre fragment. Check the sharp view before changing any sizes.
3. In the 480–719 project seek from 710 back to 683, then play through both impacts. Compare the same named objects against the isolated 683 result. Check intermediate positions at quarter pictures and inspect the front claws against the lip. The [native bird check](BIRD-CHECK.md) measures the clean cylinder. It cannot certify the visible ice. Save the actual revision, paths, peak memory, counts and any conflicts for review with Mark.
