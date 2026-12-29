# Exterior camera checks

All paths below start in the private film folder. All offsets are zero-based within a shot. The filenames use global MapV1 offsets and Blender starts at 1. No source was replaced. The review covers selected frames. Continuous motion still needs screening.

## Sources and repeatability

I verified the Science-Fair-Birds README, Windows worktree on `indy/video/frantisek111` and clean status at both revisions. The first run used `414eff1ec9656a531ae6fea116a560be9c49b45a` in `Film/V1`. The second used `9a519b2e7315e9dcd2ad8dd46ce3ee29c61a3cf1` in `Film/V2`. Both used the same local `Private/MapV1`, approved Eurasian robin FBX and surface maps. I used the Indy team and vault skills for coordination and the cinematic-film and MotionMaxxing guidance for composition, focus, contacts and transitions.

Each new project was built and reopened separately in Windows Blender 5.1.2 with factory startup and automatic scripts disabled. Cycles used OptiX on the RTX 4060 Laptop GPU. [Camera samples](CAMERAS.md) and active cue probes are under `Check/<id>` at 1280 × 536, six samples. Probes cast 32 rays at ink surfaces at each cue midpoint. The checks include all offset positions for type bounds and focal depth. Ray hits on feather cards can occur on transparent pixels. I compared the actual rendered pictures before judging visibility.

Use `Film/V2/Assets/07/001034.png` for the phone. This is the clean exposure at 07 offset 125, Blender frame 126. Its recipe source hash matches `Film/V2/Clean/07.blend`. The RGB16 PNG is 3840 × 1608, 32 samples, 23,468,278 bytes. Render time was 10.091 s. Both feet meet the rail, the entire bill opens against sky and the iris is dark with a small highlight. The first exposure cut off the feet. Preserve it for comparison only.

## First pass

| V1 shot | Build / inspect / check seconds | Observations |
|---|---|---|
| 01 | 3.9 / 3.0 / 7.4 | Frost and berries lead into the feeder. The intentional twig crosses 2 of 32 rays at 15. Focus settles by 57. Separate clean stills at 0 and 110. Only the wordless opening was shared. |
| 02 | 3.8 / 4.3 / 8.8 | A near branch crosses the feeder at 69–76. Depth probes place Second row of buds around 5 units away against the faceboard at 23.3. |
| 03 | 17.4 / 5.4 / 7.1 | Toes stay on the twig. Tail, folded wing, eye and bill read in profile. Minimum full-body margin 5.4% at 119. |
| 04 and 05 | Existing projects | SHA-256 matched the originals in `Proof/RobinWordsV1/Shots/04.blend` and `Proof/RobinV2/Shots/05.blend`. Keep the adjusted final cue and the reviewed rail contact. See [wing check](WING-CHECK.md) and [screening](SCREENING.md). |
| 06 | 24.0 / 3.6 / held | The reopened project failed the grip test. At 78 all 32 rays hit the bird, split 24 wing, 4 body and 4 feather. |
| 07 | 20.0 / 4.6 / 7.8 | Strong blue lens reflections before the 55–56 cut. Foot crop at capture despite 19.43% eye margin. |
| 10a | 15.8 / 4.7 / 6.6 | The lid covers the eye at 29. Open eye and separate bill visible at 46. |
| 10c | 15.6 / 4.0 / 6.9 | Brighter background and a clear eye at 35. Matched rail. Last cue has just one picture in this section. |
| 10e | 16.2 / 3.6 / 7.8 | Warmer edge light. Back of head at 0, 35, 40 and 69, with feather hits at all 13 sightlines. Backup only pending a clearer profile. |
| 10f | 2.8 / 2.3 / 5.2 | Empty tray area in a widening view. Blue shadows against a pink sky. |
| 12 | 42.9 / 8.9 / 8.0 | Wing silhouette clear in flight. Two near branches obstruct the slate. Of 256 rays per line at 318, 328, 360, 390, 420 and 457, peaks were 34 on title, 42 on question and 51 on credit. The question still lost 25 at 457. |

Times approximate process duration from private log creation to last write. For each version the logs are `build<id>.log`, `inspect<id>.log` and `check<id>.log`. The separate clean capture uses `Cleanbuild07.log`, `Cleaninspect07.log` and `Assets07.log`.

## Why the first grip failed

At 06 offset 79 the original controller had a 0.18 radian X key. The only lower-bill constraint was valid at full influence. The upper and lower mandibles are siblings under Head. The rig world scale was 15 and the local scale was one. With both spaces local, muting the hinge changed no matrix element by more than 0.0000003. The upper tip was (0.883537, −0.001612, 0.019903) and the lower tip (0.876463, 0.001612, 0.024096). Separation stayed at 0.008833 scene units. Changing only the unparented target to world space in memory gave 0.059283. No diagnostic change was saved.

## Second pass

| V2 shot | Build / inspect / check seconds | Observations |
|---|---|---|
| 02 | 2.6 / 2.3 / 7.0 | Roof and base remain visible at 69, 72 and 76. The lens cut at 77 separates the device from the seeds. Wood grain, individual seeds and reflected light resolve through 139. |
| 06 | 18.7 / 3.2 / 9.3 | The upper-right cue clears all 32 rays at 78. At 79 the seed midpoint error is zero to six decimals, jaw width 0.09465 (6.31 mm), seed margin 29.37%. Leg spans 0.3402–0.4105, peak socket error 0.0000001. At 84 the seed lifts, at 99 the striped hull reads, at 118 the jaw presses and at 120–121 the kernel separates. By 126 the bill is closed. |
| 07 | 14.7 / 3.2 / 6.4 | Both clean and lettered views keep the whole bird after the cut. Minimum margin 5.90% at 121, capture eye margin 16.72%, largest lens step 0.54%. The still pose holds through 150. |
| 12 | 30.2 / 6.2 / 7.2 | At 177 the bird lifts, at 185 it clears the rail, and by 255 the wings are silhouetted. Minimum protected margin 5.4% at 183. The cut at 256 lets the bird leave left by the slate. No foreground obstruction in 4,608 rays over the same six offsets as V1. |

On reopening 06 the 0.296 radian X key gave 0.094645 separation with the hinge enabled and 0.008833 muted. The upper tip stayed at (0.921093, −0.008901, 0.043715). The lower tip moved from (0.913947, −0.005617, 0.047736) muted to (0.838907, 0.008901, 0.000285) enabled. See `Film/V2/measure.log`. The seed stays visible at the split, but the eye is clipped and the hulls vanish too quickly. At 95 the lower tip is only 2.05% above the bottom. At 120 the nearer eye center is at 4.39% and the shell centers at −3.15% and 8.24%. Both shell centers are outside at 121. Tilt down or widen through the split and review the fall before committing to this angle.

At 328, 390 and 457 the three approved end lines are distinct. At 390 their bright strokes cover approximately 48, 27 and 24 rows in the check picture. Luma peaks are 235, 232 and 222 against row medians of 98, 100 and 53 in the left and center area. The inspector matched the approved copy. Minimum checked margins for title, question and author are 12.19%, 12.36% and 28.15%. The moving cues in the chosen shots retain positive focus gaps. The closest case for contrast is 07/20 on bamboo, with 95th percentile luma 219 and median 155 inside its projected box. Check at playback size.

## Selection for the next screening

- Keep `Film/V1/Shots` for 01, 03, 04, 05, 10a, 10c and 10f. Keep 10e there as a backup while its profile is revised.
- Use `Film/V2/Shots` for 02, 07 and 12. Use 06 there as the working grip reference pending the split framing change.
- I verified all 80 sampled PNGs across the ten new camera choices including backups, matched the ten recipe hashes to the corresponding projects, and retained the two previously screened files. No whole sequence was rendered. Recheck the two replacement shots before full production.
