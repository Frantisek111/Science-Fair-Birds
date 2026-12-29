# Two-minute camera verification

**Hold the review render for corrections in 06, 08 and 09.** The 17 V6 projects passed reopening and timing checks. Parts of the lettering disappear behind foreground objects. The midpoint checks missed a short obstruction in 08. Check the full affected intervals after rebuilding.

## Source clock

Windows Science-Fair-Birds, clean isolated branch `indy/video/frantisek111` at `5c4e4aa0a2ba9191db4a7086cfb2f50c759cc9dd`. Paths start at the private film folder. I used the Indy team and vault skills for coordination and the film and MotionMaxxing guidance for composition, focus, continuity and contacts.

I ran [the score procedure](SCORE.md) using the supplied recording, `Private/OwnerV1/Timing.lrc`, VoiceV1 and the original MapV1. The source timing hash matched [the owner's file](LINE-CHECK.md). The new `Private/MapV2` contains 30 ordered lines and 194 words. I compared the rejoined text exactly, including punctuation and case. All 62 groups are accounted for once in order. Their 78 camera sections partition the intended spans without duplication or holes. The maximum onset shift is 960 samples (20 ms). Only one interior change used a local match. Internal timing remains editorial.

The decode check passed for 5,760,000 stereo sample frames starting at 800, with edge fades of 480 and 5,760 samples. All seven retained actions resolve to their original source positions. Launch and grip are local accent maxima at samples 978,800 and 1,364,800 with measured strengths 0.40571 and 1.74242. The first grip is global picture 682 or 28.4167 seconds into the edit.

## Pictures and scene checks

I used Blender 5.1.2, factory startup with automatic scripts disabled, Cycles OptiX on the RTX 4060 Laptop GPU and one foreground process at a time. `Film/V6/Clean/07.blend` built in 18.1 s and reopened in 3.7 s. Its 32-sample RGB16 still `Assets/07/001068.png` is 3840 × 1608 and took 12.538 render seconds. The source recipe matches. The crown, open bill, dark eye, both feet and rail are visible. Minimum whole-bird margin is 5.90% after the lens cut and capture eye margin is 16.72%. Each of the five room files contains the exact packed PNG by SHA-256.

All 17 new `Film/V6/Shots/<id>.blend` files reopened and passed the inspector including out-of-order seeks. I verified the 194 PNGs under `Film/V6/Check/<id>` against requested offsets, PNG structure, dimensions and project recipe hashes. These are selected 1280 × 536 pictures at six samples. Each section midpoint used 32 rays. Of 2,496 midpoint rays, 48 hit foreground geometry. The minimum projected line height was 98 native pixels and the minimum type margin 5.91%. Times below are approximate process seconds from log creation to final write.

| Camera | Samples | Midpoints | Blocked rays at midpoints | Build / inspect / render seconds |
|---|---:|---:|---:|---|
| 01 | 10 | 5 | 0 | 3.2 / 2.5 / 5.8 |
| 02 | 9 | 4 | 0 | 2.7 / 2.2 / 5.5 |
| 03 | 8 | 5 | 0 | 14.4 / 3.3 / 6.6 |
| 04 | 13 | 5 | 0 | 20.3 / 4.7 / 8.4 |
| 05 | 15 | 5 | 0 | 19.7 / 3.9 / 9.9 |
| 06 | 21 | 7 | 15 | 18.5 / 3.5 / 11.3 |
| 07 | 11 | 5 | 0 | 20.6 / 4.2 / 8.2 |
| 08 | 12 | 3 | 0 | 4.5 / 5.3 / 9 |
| 09 | 21 | 9 | 33 | 6.5 / 7.1 / 11.9 |
| 10a | 6 | 3 | 0 | 11.9 / 2.5 / 5.7 |
| 10b | 6 | 1 | 0 | 2.6 / 2.3 / 3.7 |
| 10c | 6 | 3 | 0 | 12.4 / 2.4 / 5.6 |
| 10d | 4 | 1 | 0 | 3.5 / 3.5 / 4.6 |
| 10e | 5 | 2 | 0 | 12.1 / 2.6 / 5.2 |
| 10f | 5 | 2 | 0 | 2.3 / 1.8 / 3.8 |
| 11 | 19 | 8 | 0 | 8.6 / 4.7 / 7.7 |
| 12 | 23 | 10 | 0 | 49.1 / 10 / 15.4 |

The independent reopen compared the saved type objects with all 78 expected sections after normalizing line breaks. All matched. The inspector counted 2,274 active pictures out of 2,880. For each midpoint I sampled rendered luma at 256 points on the projected front surfaces of the letters. Compare dark stroke samples against the ray tests, since a bright median alone can hide a missing part of the text. Logs are `score.log`, `build<id>.log`, `inspect<id>.log`, `check<id>.log`, `ink.log`, `depth.log` and `over.log` in V6.

## Corrections before playback

Local offsets start at zero. Positions are fractions of the frame from the bottom left. Depth differences use the camera axis, positive behind focus. The follow-up used 64 stroke rays per active frame in the affected intervals and a 2% grid with the lettering hidden in memory. Treat the rectangles as sampled bounds and recheck actual moving strokes.

- **06, offsets 117–125.** The side panel, bezel and adjacent fittings hide much of the upper-right group. At 121 the first pass hit 15 of 32 rays and the tenth percentile of stroke luma fell to 24. Across the interval the closest sampled blocker was 1.65823 units in front of focus. Move this group to x 0.08–0.38, y 0.74–0.92. The sampled rectangle was clear to at least two units beyond focus. Preserve the split and tray view. Offset 46 also registered one hit in 32, with no repeat in the denser pass.
- **08, offsets 55–57.** The walnut desktop hides all 64 rays at 55. The nearest hit is 0.75923 past focus on axis or 0.76671 along the ray. At 56 the first pass hit 29 of 32 rays and the projected box's 95th percentile luma was only 78. At 64 the lettering clears. Keep the far edge within 0.65 units behind focus during pickup.
- **09, offsets 59–85.** The display, bezel and active row cross the lettering. The nearest hit is 0.76944 past focus. At x 0.08–0.42, y 0.82–0.94 the nearest sampled surface was 0.6406 beyond focus. Keep the far edge within 0.45 there.
- **09, offsets 86–112, 131 and 142–143.** The right hand hides all 64 rays at 100–101. At 100 it reaches 1.70964 units in front of focus. Across 86–131 every one of 585 positions in x 0.06–0.94, y 0.70–0.94 was obstructed before focus at least once. Neither upper corner is safe throughout the close-up. Reframe to leave a clear band or put the lettering in front of the hand. Protect the contact and key symbol. This revision predates the separate left-thumb adjustment.

### Alternative keyboard framing

I also tested the rays for a quarter-frame upward lens shift without saving a camera change. Across 09/86–131 the shifted upper grid still had no consistently clear point. Even the best point had an obstruction 0.9999 units in front of focus at some time. The Enter key would fit with a minimum bottom margin of only 2.48%. At the press its bounding box would span x 0.424–0.730, y 0.044–0.296, with the fingertip at y 0.204. At 86 the fingertip would be below frame. A vertical shift alone will not solve the overlap. See `shift.log` and `key.log`.

The wider test found a usable view with position (2.12, −2.90, 4.60), aim (2.03, 0.82, 0.22), lens 60 mm, zero roll and focus on Enter. Across all 89 pictures from 86 through 174 the key retained a minimum 22.75% margin. At 126 its center projects to (0.618, 0.324). At y 0.80–0.94 the left rectangle x 0.08–0.46 had at least 0.573 units of axial clearance past focus and the right rectangle x 0.56–0.94 had 0.637. These are geometric measurements on a 2% grid, recorded in `wideverify.log`. Keep the far edge of the letters within 0.40 and verify any animated lens change separately. The saved V6 camera is unchanged.

## Continuity and display

The garden focus moves from the twig to the bamboo and lens. The robin remains fully framed through the wide flight with minimum clearance 5.4%. Group 8.2 runs from 04/133–140 into 05/0–11 as one continuous 20-picture span. Median stroke luma is 231 at 04/138–140 and 05/0–1. The projected center moves about 65 check pixels left and 22 up at the cut. The near foot seats at 05/73, the other at 75, with no apron intersections at the probes. Bite offset 79 has zero midpoint gap and jaw opening 0.09465. Both hulls separate and remain visible in the wider angle through the fall.

At the phone handoff the position and orientation agree. The phone returns to the desk by 09/42. The tap and both Enter gaps measure zero. The photo, ID, date, time, species and committed cell remain readable after the hand withdraws. No face appeared in the sampled images. The afternoon profile shows the eye. The late empty view and departure retain the changing light.

In 11 the 20 example marks matched their IDs, hours and stack positions in 24 bins. The demonstration label and hours 00 and 23 remain visible on the hold from 274. The lettering clears the active panel by at least 12.53 check pixels over 271 active frames. Only the approved original demonstration chart at 11/419 was shared in Indy, with no phone, robin, song text or private data. In 12 the departure at 209 and exit across 287–288 preserve the flight silhouette. The three approved closing lines have zero obstructions at the inspector probes. Across all 156 frames with simultaneous closing and vocal type the minimum vertical separation was 82.50 check pixels. Offset 506 is clear of vocal type.

The [review plan](RENDERING.md) in `Film/V6/plan.log` exited successfully with 17 cameras and 2,880 pictures pending at 1280 × 536, six samples. No full sequence was started.
