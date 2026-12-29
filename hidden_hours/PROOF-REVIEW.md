# First winter great tit proof

Review the [twelve clean frames](review/study.jpg) in reading order. Source revision `378a2377240bc3dddf348c38ff1d4a72595f22e2` on Windows 11, Blender 5.1.2, Cycles OptiX, RTX 4060 Laptop GPU. The six JPEGs landed in `0adf3fa`. All offsets here are zero-based within each shot at 24 fps.

## What the camera sees

* **04** — 0, 25, [31](review/lift.jpg), [70](review/flight.jpg), [140](review/approach.jpg). Launch is at 21. The white cheek and yellow breast read against the trees. The fan stays in frame, but the shoulder looks like a separate plate and the dark eye nearly disappears. The native still resolves the feather layers and smooths much of the six-sample background noise.
* **05** — 0, 67, 73, 76, [79](review/grip.jpg), 83, [145](review/settle.jpg). The near pad reaches the bare rail at 73. The talons curl on opposite sides, with a thin strip of light under the forward toe at +6. A few pale flecks show below the pad. The rear foot falls out of focus. In the wide view the folded wing meets a dark trunk. Check the release of snow and continuity of contact in motion before sign-off.

Both clean projects reopened with 673 objects each. Scrubbing reproduced the camera and root transforms. The 04 lens spans 56.6–91.6 mm over 141 pictures starting at global 434, with 127 distinct root positions. The 05 lens spans 73.5–109 mm over 146 pictures starting at 575, with 74 distinct positions. The closest full-bird margin was 5.4% in each shot, at 04/87 and 05/145. The macro deliberately crops the bird. At contact the near ankle at (0, −0.164, 0) projected to (0.5995, 0.4771) at depth 3.0131.

## Private lettering

The reopened variants showed 44 active pictures in 04 and 23 in 05. Minimum margins were 11.00% and 10.91%, with minimum projected line heights of 136.2 and 136.6 native pixels. Each row compares a private six-sample PNG with the clean image at the same offset. Δ95 is the 95th percentile absolute change in 8-bit luma inside the projected box. It measures separation from the background and can include sampling noise. Focus gap is the inspector's distance from the focus plane in scene units.

| Shot | Offset | Blocked of 16 | Focus gap | Δ95 |
|---|---:|---:|---:|---:|
| 04 | 8 | 0 | 0.357 | 162 |
| 04 | 40 | 0 | 0.740 | 92 |
| 04 | 71 | 0 | 0.497 | 78 |
| 04 | 140 | 2 | 0.388 | 45 |
| 05 | 0 | 0 | 0.028 | 218 |
| 05 | 6 | 0 | 0.028 | 218 |
| 05 | 73 | 0 | 0.023 | 103 |

**Recheck 04/140 before a moving proof.** The raised wing enters the right side of the projected box and the bright sky behind the rest gives weak separation. Try shifting the line clear of the fan and increasing contrast against the sky. The macro has a much smaller focus gap and clear sightlines up to contact. These spot checks cannot establish readability at playback speed.

## Native cost and local outputs

The initial 1280 × 536 clean checks took 2.913 s for five pictures and 4.174 s for seven. Repeating 04/70 reused one image and wrote zero. The seven private checks took 2.533 s and 2.558 s per shot batch. The two clean native stills used 3840 × 1608 RGB16 PNG, 32 samples maximum and adaptive threshold 0.025.

| Shot / offset | Global | Render and save | PNG bytes | Peak used / minimum free MiB |
|---|---:|---:|---:|---:|
| 04 / 140 | 574 | 10.583 s | 26,538,214 | 5,892 / 2,065 |
| 05 / 79 | 654 | 15.078 s | 26,099,014 | 5,942 / 2,015 |

Times exclude Blender startup. GPU readings are sampled device totals from NVIDIA SMI, with about 3,150 MiB already in use. About 175 GiB remained on the drive. These two frames give a cost sample only. No sequence was rendered.

Under the local Videos folder, `The Hidden Hours/Private/MapV1` holds the timing inputs. In `The Hidden Hours/Proof/V1`, `Clean` and `Shots` hold the editable clean and private projects. `Check`, `PrivateCheck` and `Native` hold the corresponding PNGs and receipts by shot ID. Use six-digit global numbers. Keep those folders local and use fresh destinations for changed recipes as described in [PROOF.md](PROOF.md).
