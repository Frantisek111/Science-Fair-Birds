# RobinV1 still review

Windows 11, Blender 5.1.2 and revision `c7f82b6a972115d821e8cf9a2e32b149a68b3b00`. The local RobinV1 folder holds the 21-frame comparison strip, Clean and Shots projects, Check and PrivateCheck pairs, and Native stills. Earlier proofs are untouched.

## Reopened scenes

Both versions of 04 and 05 passed inspection. Each has the supplied 609-bone rig, three armature-driven skins, native action strips, five packed images, 64 transparent bounces and the Nestaeric credit. The 30 fps source plays on a 24 fps scene clock. Non-sequential seeks reproduced root and lens values.

| Shot | Lens range | Biggest step outside cuts | Minimum full-bird margin | Shin span | Maximum socket error |
|---|---|---|---|---|---|
| 04 | 65.4–85.6 mm | 0.964% | 5.4% at 103 | 0.2489–0.4912 | 0.000002 |
| 05 | 77.4–109 mm | 0.287% | 5.4% at 145 | 0.2986–0.4878 | 0.0000001 |

Shin measurements use scene units. All 35 sampled eye rays reached the body. The near pad seated at 05/73 and the far pad at 75. Ten paired probes found no apron intersections or measurable rail penetration.

## Pictures

The clean strip reads across in rows of three. Local offsets are 04 at 0, 17, 21, 24, 31, 43, 70, 100, 123, 136, 140 and 05 at 0, 40, 67, 73, 75, 79, 83, 101, 114, 145.

On the opening branch the orange breast and eye glint read, but the iris rim, folded wing and overlapping legs lose detail in shadow. Lift the face and near wing slightly. The spread tips clear the frame, the shoulder folds back against the body and the cuffs appear connected. At 04/140 the feeder side covers the rightmost 19.5%. The native image resolves individual breast feathers and a pale wedge beside the iris. At 05/79 the shin meets the pad with a visible crease. The pad touches wood, the toe arches above it and loose snow falls clear. Check the eye and ankle through motion.

## Timing and lettering

Ordinary Python 3.11.9 imported `assemble`, `mix`, `watch` and `robin_time.downstrokes`. MapV1 places Start 15 at 04/21 and 12/177. Ten wing lows in 04 span offsets 19.114–99.749. Land 11 bridges 04/140 and 05/0, Land 16 hits at 05/73 and Land 37 meets Idle A0 at 05/101.

All six saved text sections matched the mapped tokens and spans. Active counts were 44 and 23. No sampled stroke was blocked in 112 rays. Matched 1280 × 536 six-sample crops gave Δ95 of 151, 151, 177, 140 at 04/8, 40, 71, 140 and 212, 212, 124 at 05/0, 6, 73. Both sides of the cut use Segoe UI Semibold at strength 1.569. The nine-frame cue needs a playback check. The four-frame cue was skipped.

## Native cost

OptiX on the RTX 4060 Laptop GPU, 3840 × 1608 RGB16, 32-sample cap. Render and save took 11.267 s at 04/140 and 18.638 s at 05/79. Sampled device usage peaked at 6,608 and 6,577 MiB respectively, leaving at least 1,349 MiB in the readings. These are isolated stills. No sequence was rendered.
