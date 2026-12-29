# V8 playback and edit checks

The Windows Science-Fair-Birds checkout was clean on `indy/video/frantisek111` at `956179316191f18fb38e4f5d89a4abf8ac3b573b`. Paths below start at `Videos/The Hidden Hours/Film/V8/`. I used the Indy team and vault skills, cinematic-film, MotionMaxxing and EveryInc product-launch-video. One foreground job ran at a time.

## Picture and sound clocks

The private screening source was `Review/Animatic/The Hidden Hours.mp4`, 120.000 seconds, 2,880 pictures at 24 fps with 48 kHz stereo. The numbered cut list and MotionMaxxing results are in `Review/First screening/Look/`. Use the numbers in `cuts.txt` because the contact sheet tool warned about missing fonts. The inspection found no audio dropouts. The audible range was 0.06–119.81 seconds, integrated loudness −11.1 LUFS, loudness range 7.1 LU and true peak −1.4 dB. The AAC clock check counted 5,626 packets, 1,024 priming samples, no tail discard and an end at 5,760,000 samples.

The EveryInc entry `src/HiddenHoursFirstScreening/` passed TypeScript. The new Studio listener was verified on 127.0.0.1 port 3051 and stopped after use. The 30 line views opened at their mapped lead-ins, all within 0.000032 frame of the requested position. These checks cover seeking. They do not measure display smoothness.

## Full-speed playback

The file decoded completely. **None of the real-time passes achieved zero reported drops.** All runs used the original MP4 at normal speed with audio enabled. Different players count drops differently.

| Player | Elapsed seconds | Reported drops | Observation |
|---|---:|---:|---|
| EveryInc Studio in Chrome | 120.025 | 62 | Reached 119.913 s before looping, no page errors |
| Plain Chrome video at 1280 × 536 | 120.076 | 4 | Ended at 120 s, 2,880 frames counted and zero waiting events |
| Plain Chrome video at 640 × 268 | 120.078 | 9 | Ended at 120 s, 2,880 frames counted and zero waiting events |
| FFplay with audio clock | 121.72 | 522 | Last status at 119.96 s, audio minus video −30 ms |

Across 2,393 FFplay readings the median absolute clock difference was 14 ms, with 172 readings exceeding one picture and a peak of 445 ms. For this PC, the full-size plain video element had the fewest reported drops. Use Studio for jumps. Playback was instrumented. I inspected selected frames and measured audio continuity, but did not personally hear the soundtrack or watch every picture. Musical phrasing, sound balance by ear and uninterrupted visual readability still need a real-time viewing and listening pass.

## What changed on screen

The continuity report in `Review/First screening/Continuity/continuity.txt` covers 2,854 adjacent pairs and 2,828 centred triples within 26 segments. The scan found no repeated run. MotionMaxxing marked seven quiet stretches, the longest 1.54 seconds during the chart hold. The final image still moves slightly. Watch and continuity took about 7.8 and 4.8 seconds.

I inspected paired source images on both sides of all 25 cuts and selected action neighbours with private lettering masked. The abrupt scale change at 609 moves from wing tips to toes in the air. Contact follows at 682. The largest movement jump at 491 coincides with the branch release. The strongest brightness reversal at 839 is about two grey levels during seed lift. The bill carries the seed upward through 840–843. The phone lights at 1105 and 1626. At 1214 the photo opens under the finger and the hand withdraws. The finger sits over Enter at 1382. The two return flags at 1110 and 1535 fall on the illuminated phone and log display. Neither shows a full-frame flash in the inspected neighbours. No human face was visible in the samples. At 2227 the chart shows the demonstration label, 20 visits over five dates, a 00–23 axis and equal peaks of four at 08 and 12.

For each of 2,274 active pictures I projected 256 stroke samples from the saved 3D lettering onto the decoded movie. The first and last active pictures, 1 and 2875, measured median stroke luma 185 and 190. Both sides of the wing cut measured 232. The smallest margin occurs over pale snow at 668–673. At 668 the median stroke was 197 against 178 nearby, with a median difference of 36 to the darkest pixel within five pixels. That local difference rose to 50 at 669. Check this brief onset at viewing distance. The probes measure contrast and cannot establish how easily a viewer reads each word.

At 05 offsets 65, 73 and 80 the median stroke stays at 219 while nearby luma falls from 168 to 141 to 117. The difference stays at least 51 through offset 83. Retain V8 for the native samples and include the first quarter-second of this page in the viewing pass.

## Editable timeline

`Edit/Review.blend` is 52,683,344 bytes. Blender 5.1.2 built and reopened it in about 17 seconds. The 26 image strips use relative paths into `Frames/Review/`. Keep those folders together. The original recording excerpt and effects are separate packed strips. Both matched their WAVs by SHA-256 and were unmuted at unit volume. The reopened mix had zero sample delta and correlation 1.0 at all four probes, with RMS difference 6.89 × 10⁻⁸.

All 59 combined markers, the 30-line vocal index, source list and model credit passed verification. The 35 reduced picture comparisons at 320 × 134 returned zero mean difference, including all strip starts, first and last line markers at Blender frames 2 and 2788, contact 683, capture 1069, tap 1215, Enter 1383 and the final picture 2880.

## Production plan only

The original review audit selected 339 pictures at width 3840. Camera 06 planned 188 pictures at 24 samples and 07 planned 151 at 32 samples. Two fresh private copies in `Review/First screening/` changed only the 07 source digest or incremented its first picture by one. Both exited 1 before printing a plan and identified camera 07 and the affected field. The original audit digest stayed unchanged. No native sequence was started.

## Comparison check

Two independent decodes of the same preview into RAM returned zero mean and worst difference for Y, Cb, Cr, their signed biases and the largest local luma tile. All 50 sides of 25 cuts matched the corresponding reference exactly. The smallest opposite-side difference was 2.62701. This checks the comparison method on one file. No native deliverable was compared.

At this revision `compare.probe` rejected the transfer tag. FFprobe reported TV range, BT.709 matrix and primaries, and IEC 61966-2-1 transfer for the MP4. Both `Frames/Review/01/000000.png` and the native `Assets/07/001068.png` use full-range RGB with the same primaries and transfer. The checker expected BT.709 transfer. The source and movie were preserved and the discrepancy was sent to Mark.
