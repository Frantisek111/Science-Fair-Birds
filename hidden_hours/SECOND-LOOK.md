# Winter flight and landing, second look

Windows 11, Blender 5.1.2, OptiX on the RTX 4060 Laptop GPU. Rebuilt from `3cfdc1c2b8a7f28fec40e3ef002f574f1c1ce739` with MapV1. The [clean sheet](review/v2-study.jpg) reads across each row. The first two rows show 04 at offsets 0, 25, 31, 70, 123, 136, 139 and 140. The remaining rows show 05 at 0, 6, 40, 67, 73, 75, 76, 79, 83, 101, 114 and 145.

## Camera and rail

All four reopened projects passed the checks for keyed motion, focus, markers and empty sound and sequence tracks. Full-bird margins reached a minimum of 5.4% at 04/39 and 05/145. Every sampled eye ray reached Onyx (26 in 04, nine in 05). Away from cuts, the largest relative lens steps were 1.504% at 04/127 and 0.287% at 05/145. Lens ranges were 56.6–82.0 and 77.4–109.0 mm.

At 05/72 the near and far clearances were 0.005393 and 0.031393 scene units. At 73 they were 0 and 0.026. The far gap halved at 74 and closed at 75. All later probes through 85 showed both pads seated. No measurable penetration or apron intersections in ten paired checks. The near ankle projected to (0.6078, 0.4795) at contact.

## Matched lettering checks

Seven matched 1280 × 536 six-sample pairs used the [same crop method](PROOF.md). Segoe UI Semibold carried across the cut at strength 1.569. The line spans 04/133–140 and 05/0–11 without a gap. Active counts were 44 and 23 with minimum margins of 10.27% and 10.21%. The nine-frame line remains short and a four-frame cue was skipped.

| Shot | Offsets | Δ95 in 8-bit levels | Blocked of 16 per offset | Focus gap |
|---|---|---|---|---|
| 04 | 8, 40, 71, 140 | 160, 146, 174, 187 | 0, 0, 0, 1 | 0.517, 0.684, 0.513, 0.336 |
| 05 | 0, 6, 73 | 212, 212, 127 | 0, 0, 0 | 0.029, 0.028, 0.026 |

The sky crossing improved from [45 levels](PROOF-REVIEW.md) to 187. Some wing overlap remains. The wide frame has softer edges than the macro. At the cut the 95th percentile horizontal grayscale step in the private crop rises from 62 to 83. These measurements include background detail and cannot establish reading speed.

## Native spot checks

Clean 3840 × 1608 RGB16 stills, 32 samples maximum. Times include saving and exclude startup. GPU readings are sampled device totals, starting near 3,480 MiB used.

| Offset | Seconds | PNG bytes | Peak used / minimum free MiB |
|---|---:|---:|---:|
| [04/140](review/v2-approach.jpg) | 9.979 | 22,687,037 | 6,236 / 1,721 |
| [05/79](review/v2-grip.jpg) | 15.406 | 24,778,685 | 6,306 / 1,651 |

The iris and feather edges read clearly. A smooth dark band remains at the raised wing joint, the crown catches a bright highlight and the feeder side fills the right quarter of the approach. At +6 the toe scales are distinct, the pad touches the rail and a strip of light remains under the arched toe. Snow clears the grip and falls left. Check the panel entrance, highlight flicker, snow movement and the cut back to the folded wing in motion after still review. No sequence was rendered.
