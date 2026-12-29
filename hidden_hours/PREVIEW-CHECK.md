# Windows preview checks

## V7 decision

Hold the preview. The feeder covers the end of the earlier page in 06. Mark requested a new revision before the full sequence. V7 contains no full render, assembled movie or delivery copy. All offsets below start at zero within the shot.

The clean Windows Science-Fair-Birds checkout on `indy/video/frantisek111` was at `7c3da2fb4ba7fc418e96c569550112d62526acd4`. Checks used Blender 5.1.2 in factory mode with auto-execution disabled, one job at a time, and the indy-team-rules, indy-vault, cinematic-film and MotionMaxxing skills.

Paths are relative to the owner's `Videos/The Hidden Hours/`. The 14 unchanged projects in `Film/V7/Shots/`, plus `Clean/07.blend`, `Assets/07/001068.png` and `Assets/07/recipe.json` under V7, matched V6 by SHA-256. The capture digest was `02af2bb9d61155bc8d82777d4a1b2925d1214b327212076c25665b293f607605`. Packed bytes matched in 08, 09, 10b, 10d and 11.

| Rebuilt project under Film/V7/Shots | Bytes | Build / reopen / initial sample seconds | Checked PNGs |
|---|---:|---:|---:|
| 06.blend | 44,878,486 | 18.0 / 5.3 / 9.9 | 28 |
| 08.blend | 24,190,729 | 4.5 / 7.0 / 10.7 | 19 |
| 09.blend | 24,286,654 | 5.8 / 10.0 / 29.0 | 74 |

Timings approximate elapsed time from log timestamps. Ten additional 06 pictures took 6.6 s. The 15 opening and three flight checks took 7.9 and 4.1 s. All 139 six-sample PNGs in `Film/V7/Check/<shot>/` passed file verification at 1280 × 536.

## Timing and visibility

Against `Private/MapV2/edit.json`, `check_words.py` verified 17 cameras, 30 lines, 194 tokens and 62 pages in 24.8 s. The 78 shot sections matched the source text independently. All 2,880 pictures at 24 fps were accounted for, with 2,274 active and 606 rests. A 64-ray scan of every active picture found obstructions only in 01 and 06. Pixel tests sampled 256 projected letter-face points per check. Luma uses a 0–255 scale. Sparse probes can miss fine edges.

* **06** — The page at 69–116 passes its midpoint. At 107–116 the blocked counts rise through 4, 11, 16, 20, 24, 27, 30, 32, 32 and 34 of 64. The side panel dominates. At 116 median stroke luma drops to 96 and the tenth percentile to 17. The corrected 117–126 interval is clear, with medians 181–218 against backgrounds 38–76. A 2% gate grid tested the actual depth gap plus 0.08. No fixed 18% square cleared either side throughout. A candidate box spans x 74–88%, y 74–90% from the bottom, moving left over 98–106 to x 62–76%. Verify the actual rebuilt strokes before rendering.
* **08 and 09** — All 98 and 217 active pictures respectively returned zero hits. At 08/55–64 the median was 182–219 against 52–58. At 09/59–85 it was 179–219 against 25–32. Across 31 checks at 86–131 it was 183–218 against 2–3. Withdrawal at 142–143 gave 219 against 2. Screen and hand movement left the lettering readable.
* **01** — Frost briefly clips strokes at 2–35, peaking at 6/64. The lid clips one ray each at 106–107 and the panel clips two then three at 197–198. Across 15 checks the tenth percentile stayed at least 179 and at most 19/256 samples fell below 120. Retain the small overlaps.
* **04** — Both wings remain visible beside the page at 138–140. All sampled strokes read 231 with no crossing. In memory, 40 additional placements on 133–140 were tested with `winter_words.measure`. Moving right 5% of the gate with unchanged height gives 3.31%, 3.11% and 3.59% opacity-weighted feather coverage on the final three pictures, with no other hits. This candidate needs rendered confirmation. V7 is unchanged.

* **05** — Keep the landing unchanged. A matching 5% shift returned zero blocked stroke rays at 0–11, yet the projected toe and talon entered the moved box on every picture. At offset 0 their left edges within the lettering height are 34.63% and 34.15% against a proposed right edge of 37.42%. At 11 the talon reaches 33.41% against 38.77%.

## Hand continuity

At 08/33, 43, 48, 90, 120, 161 and 09/0, 15, 25, 27, 29, 42 the thumb and wrist remain connected. The phone has the same position (−2.78, −0.74, 2.57) and Euler rotation (0.73, −0.074, 0.042) across the cut and rests on the desk by 09/42. The tap at 08/120 and Enter at 09/126 measure zero gap. The capture matches across the handoff. No face entered the sampled views.
