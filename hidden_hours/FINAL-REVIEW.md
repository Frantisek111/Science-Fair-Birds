# The Hidden Hours · Final screening

On 30 December 2026 I checked the clean Windows Science-Fair-Birds worktree on `indy/video/frantisek111` at `3fd48fef828a0427e31e15d3288b723721602990`. Paths are relative to the private `Videos/The Hidden Hours/Film/V8` folder. I used the Indy team and vault skills, cinematic-film, MotionMaxxing and EveryInc product-launch-video. Screening, decoding and comparison jobs ran serially.

## Playback recommendation

On this PC the fewest reported drops came from the local projector file in plain Chrome. Use Fit to keep the full scope image. No measured run was drop-free. Trial the actual presentation computer with speakers before showing the film. The tests used instrumented playback with sound enabled. I inspected the decoded images and measured the audio. I could not listen personally, assess the balance by ear or establish how easily an audience can follow the words in motion.

I rechecked all three movie SHA-256 values against [the native deliveries](MASTER-CHECK.md) and [the projection report](PROJECTOR-CHECK.md). The viewing and master files are `Delivery/Viewing/The Hidden Hours.mp4` and `Delivery/Master/The Hidden Hours.mov`. The smaller file is `Delivery/Projector/The Hidden Hours - 1920.mp4`.

| Local test | UTC log window | Playback seconds | Reported drops |
| --- | --- | ---: | ---: |
| Chrome native MP4 | 08:01:18–08:03:21 | 120.082 | 17 |
| Chrome projector | 08:03:33–08:05:35 | 120.068 | 5 |
| FFplay native MP4 | 08:05:35–08:07:37 | 121.234 | 481 |
| FFplay projector | 08:07:37–08:09:38 | 120.933 | 574 |
| EveryInc Studio native MP4 including subsequent seeks | 08:12:09–08:14:52 | 120.024 to loop | 16 |
| FFplay ProRes master | 08:15:18–08:17:19 | 121.254 | 486 |
| Chrome projector after readiness checks | 08:17:26–08:19:28 | 120.753 | 12 |

Chrome ran headless on Windows with audio unmuted, rate 1 and a 1920 × 804 video element for both files. The first two runs used a 1.2 second preload delay. The extra trial explicitly waited for canplaythrough and the first decoded video frame with the clock paused at zero and readyState 4. All three reached 120.000 media seconds, counted 2,880 frames, reported zero waiting events and delivered the last video callback at 119.958333 s. Counts use the change in droppedVideoFrames. Missed JavaScript callbacks are separate. One trial of each setup cannot predict future drops.

FFplay opened a 1280 × 536 window with audio as the clock and automatic exit. In table order for the FFplay runs, median absolute A/V clock differences were 13, 14 and 12 ms. Peaks reached 444, 450 and 404 ms. The counts exceeding one frame were 107 of 2,423, 196 of 2,343 and 120 of 2,418 readings. FFplay and Chrome use different drop counters. The complete ProRes run reached 119.98 s but was unsuitable for smooth projection.

## Timing and visual coverage

I ran [watch.py and continuity.py](WATCH.md) under Python 3.11 with `--map ../../Private/MapV2/edit.json --reel Delivery/Viewing` and fresh destinations `Review/Final screening` and its `Continuity` subfolder. Both exited 0. EveryInc's `src/HiddenHoursFinalScreening` entry passed TypeScript. I verified the guarded Studio listener on 127.0.0.1 port 3054 and stopped it after review. Studio reached 119.920721 s before the loop without page errors. All 30 line views opened within 0.000032 frame of their mapped lead-ins, including the wing crossing.

All picture numbers start at zero. I decoded the full native MP4 in order to `Review/Final screening/Grids/01.jpg` through `60.jpg`, each with 48 consecutive numbered 256 × 107 cells. I inspected every picture, using full sheet size for 01–02 and half-size overviews for 03–60. I also reviewed the separate 50-picture cut sheet, the masked MotionMaxxing sheets and 33 selected frames under `Detail`, including native-size crops. The installed sheet tool lacked a timecode font. The numbered grids and events file provided frame positions. Private lettering was masked in the inspection views and measured separately on decoded pixels.

The 26 segments yielded 2,854 within-shot adjacent pairs and 2,828 centred triples. The cuts begin at 203, 282, 348, 468, 609, 710, 755, 802, 881, 943, 999, 1094, 1256, 1342, 1431, 1553, 1618, 1668, 1737, 1785, 1872, 1953, 2026, 2373 and 2661. All pairs agreed with the cut list. The [three-movie comparison](MASTER-CHECK.md) found no wrong-side match. The largest master versus viewing mean luma difference was 0.32934 at 264 and the largest local difference was 0.49632 at 2008. The earlier native crop checks retained detail in feeder seeds and the table.

MotionMaxxing passed duration, sound presence and empty-frame checks. Average frame change was 2.6/255. The last 0.12 s retained slight motion. Four quiet intervals at 44.500–45.583, 93.625–94.250, 95.625–96.375 and 97.458–98.417 seconds coincide with the frontal capture and chart holds. Continuity found zero repeated runs. I saw no isolated full-frame flash or human face in the reviewed grids.

### Action and colour

- The opening focus moves from the twig to warm bamboo against blue trees. The camera pushes into the lens before the robin appears at 348. The largest movement jump at 491 follows branch release. The silhouette stays within the wide flight frame where visible. The wing approaches the masked lettering before the macro at 609. The mask hides part of the wing, so I used the original camera checks and stroke measurements for this crossing.
- The near foot touches the rail at 682, with shadow under the pad. Toes wrap around the curved surface and snow dislodges at 688. The grip holds into 709 before the wider view at 710. The macro makes the segmented toe joints conspicuous.
- At 834 the bill tips bracket the striped seed. The largest brightness reversal at 839 is 1.7048 levels during lift. The largest preview difference at 842 coincides with motion blur across the tray and body during the pullback. The seed remains between the jaws at 859. Two hull pieces fall clear by 876. Fine stippling persists in the reflection at 997 before the frontal cut at 999.
- The 1068 capture matches the phone image. I relied on the [five packed-image hash checks](ANIMATIC.md) and verified source identities from the native audit. Alert changes at 1105 and 1626 stay local to the phone. The picture opens under the finger at 1214, the hand clears it, and the wide desk view resumes at 1256. The three picture-return flags at 1110, 1382 and 1535 fall on the illuminated phone, Enter press and highlighted log. No return to another shot appeared.
- At 2220 the chart reads Demonstration data, 20 visits on five dates, 08–12 January. The vertical scale shows 0–4 visits. Local hours 00–06 and 17–23 show zero. Counts from 07 through 16 are 1, 4, 2, 2, 1, 4, 1, 2, 2, 1. Both peaks are four, at 08 and 12. The bird leaves against the sunset and recedes to the left. The title, research question and František Bajgar credit remain legible on the closing plate at 2879.

### Moving lettering

I read the full native stroke series from `Scope121/V.txt` for the verified unchanged MP4. It covers 256 projected positions in each of 2,274 active pictures. The first and last active frames, 1 and 2875, had median luma 177 and 180. Local contrast is the median difference to the darkest point in the sampled 15-pixel neighbourhood. Across 601–608 the minimum was 98 and across 609–620 it was 93. The saved 04 feather tests measured up to 3.59% coverage at 608. The same page shifts toward the upper left at 609, clear of the landing toes. Across 824–880 the minimum was 78.

The weakest passage is 668–673, beginning at 27.833 s. Median stroke luma was 186, 195, 201, 203, 204 and 205 against snow, with local differences of 31, 42, 47, 43, 43 and 44. Check this quarter-second at audience distance. Bright stroke samples cannot establish the readability of an entire word.

### Audio

MotionMaxxing recorded −11.1 LUFS integrated, 7.1 LU range and −1.4 dBFS true peak. Its generic −14 LUFS target triggered a warning. I preserved the approved mix. Both AAC decodes matched each other exactly and ProRes PCM matched the reference WAV over 5,760,000 stereo sample frames.

For each channel I compared 125 ms windows against PCM over a ±2,000-sample lag search. All twelve peaks were at zero delay. The four standard positions began at samples 748800, 2246400, 3628800 and 4896000. The remaining two were the largest compressed residuals from [the comparison](COMPARE.md).

| Picture and start time | Left / right correlation | Left / right RMS error |
| --- | --- | --- |
| 1218 at 50.750 s | 0.994578 / 0.989539 | 0.025503 / 0.035307 |
| 2220 at 92.500 s | 0.992794 / 0.995578 | 0.026165 / 0.021336 |

Both channels retained signal at both positions. The measurements separate encoded alignment from player clock drift. Audition these intervals and the contact sound near 28.417 s on the intended system.
