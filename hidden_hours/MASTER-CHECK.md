# The Hidden Hours · Native delivery checks

On 30 December 2026 I verified the clean Windows Science-Fair-Birds worktree on `indy/video/frantisek111` at `4a651a6877c564d0e957602387aec12a74a0c54c`. All files below are private under `Videos/The Hidden Hours/Film/V8` unless stated. Jobs ran individually. I used the Indy team and vault skills for coordination and the cinematic-film and MotionMaxxing skills for the picture and motion review.

## Deliverables

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `Delivery/Viewing/The Hidden Hours.mp4` | 542,351,040 | `a0658013f1a8e3c03912b2f7c928f0979046c66ffb125e388b1625f549a0e0bc` |
| `Delivery/Master/The Hidden Hours.mov` | 8,071,344,666 | `fa8cbc5c5395401c766980c931fe40b9d53aad434dd6e4d63ebb802e094ef410` |
| `Edit/The Hidden Hours.blend` | 52,687,612 | `67bce0c49788189bf8cfe34e03781982b1278f75bab8d0d5678121aadfa75c1e` |

The preview at `Review/Animatic/The Hidden Hours.mp4` still matches `../../Preview.mp4` at `36746dce9080e9ab7aebb05b11650dd42ed85d6238966886b7aa2db8bc0898ef`. I checked the MapV2 digest and all 17 camera file hashes, frame ranges, recipe and clock identities against the original preview and native receipts.

Each reel has identical score, Foley and combined WAVs, each 34,560,102 bytes. Their respective SHA-256 values are

- `80e1be87f86218bab9011ee9a2b1edcdf769abbc98a238420bea45a1ad52fd19`
- `a2d094c90c1fe2b87a65f55fe74e3a3cc71ea12c3707b9cd84992da9c8fc6c61`
- `5d98b2adc5c52de44155241bf8782e151d1cf95e94116d7b3fd033b76ab17303`

## Assembly

I ran [assemble.py](ASSEMBLY.md) twice with Python 3.11, `--map ../../Private/MapV2/edit.json --music <approved-local-recording> --shots Shots --frames Frames/Final`, first with `--out Delivery/Viewing` and then with `--master --out Delivery/Master`. Paths here are relative to V8. Both used grain 0.096. Each movie has its own adjacent `audit.json`.

Each export contains 2,880 square-pixel 3840 × 1608 pictures at 24 fps and 120.000 seconds of stereo 48 kHz audio. Both report BT.709 matrix and primaries with IEC 61966-2-1 transfer. The MP4 uses H.264 High yuv420p with TV range and AAC LC. The MOV uses ProRes 422 HQ yuv422p10le with 24-bit PCM. ffprobe reports unknown MOV range. Picture 0 had 101,376 useful 10-bit luma samples against the source PNG. Mean absolute error was 2.0885 codes for studio range versus 43.8375 for full range.

The decoded brightness spans were 9.89–103.63 for viewing and 10.27–103.68 for master. Neither audit flagged near-black frames or adjacent repeats. The largest adjacent change was at picture 999 in both. At sample positions 748800, 2246400, 3628800 and 4896000 both movies showed zero offset. Viewing correlations were 0.999352, 0.999861, 0.999825 and 0.999582. Master correlations were all 1. The source interval was [800, 5760800) with a mix peak of 0.831764 and Foley peak of 0.079590.

## Reopened edit

Blender 5.1.2 ran in background factory mode with auto-execution disabled and Python exit code 1 on error. I used [timeline.py](TIMELINE.md) with the same map, shots and frames plus `--reel Delivery/Viewing --out "Edit/The Hidden Hours.blend"`. Keep the native PNG sequence with the project. Its two audio tracks are packed and matched the original stem hashes at unity gain.

The reopened edit has a 3840 × 1608 gate, frames 1–2880 at 24 fps, 26 image strips and 59 markers. The title, robin credit, 17 relative camera paths and vocal index passed verification. The index has 78 entries covering 30 lines. The four mix checks returned zero offsets and unit correlations. Reopened mix RMS difference was 6.89 × 10⁻⁸. The largest mean absolute picture difference across 35 checks reduced to 320 × 134 was 0.00403. Tested Blender frames were 1, 2, 204, 283, 349, 469, 610, 683, 711, 756, 803, 882, 944, 1000, 1069, 1095, 1215, 1257, 1343, 1383, 1432, 1554, 1619, 1655, 1669, 1738, 1762, 1786, 1873, 1954, 2027, 2374, 2662, 2788 and 2880.

## Movie comparison

I ran [compare.py](COMPARE.md) with the same map and `--preview Review/Animatic --viewing Delivery/Viewing --master Delivery/Master --out "Review/Delivery comparison.json"`. Movie picture numbers start at zero.

All three video clocks passed every packet timestamp and duration check. Each AAC track had 5,626 packets, 1,024 samples of priming and zero terminal padding. The master had 5,625 PCM packets with no priming. All ended at 5,760,000 samples per channel. All master stereo samples matched the combined WAV exactly. Across 960 windows of 125 ms per channel, both MP4s peaked at 0.846520. The highest RMS residuals against PCM were 0.026165 on the left starting at picture 2220 and 0.035307 on the right at 1218. These are signal measurements. Listening on the intended playback system remains a separate check.

Each comparison used the viewing MP4 as reference over 2,880 paired reduced pictures. Both sides of all 25 cuts were closer to the correct picture in each comparison. No transition needed review.

| Compared movie | Mean absolute Y, Cb, Cr | Mean signed Y, Cb, Cr | Largest mean absolute Y | Largest local Y |
| --- | --- | --- | --- | --- |
| Preview | 0.95604, 0.34748, 0.37611 | +0.37275, +0.10568, +0.13165 | 5.14529 at 842 | 18.59191 at 842 |
| ProRes | 0.29557, 0.33156, 0.35112 | −0.04230, −0.02631, −0.08211 | 0.32934 at 264 | 0.49632 at 2008 |

## Native inspection and limits

I reviewed masked selections from the decoded movies, including the largest whole-picture and local changes, and compared 18 pairs of 480 × 158 RGB crops at actual size. Mean absolute differences between corresponding crops ranged from 0.863 to 2.505 on an 8-bit scale. The snow on the opening twig and the tree shadows agreed visually with the source. Feeder grain and seeds at 264 and the table at 2008 stayed aligned. The wing-to-toe cut at 608–609 and the perch contact at 682 were intact.

The preview peak at 842 coincides with the rapid pullback during seed lift. The native pictures show stronger motion blur on the breast and tray. Both exports show the seed between the bill tips at 859. Fine stippling remains around the lens reflection at 997 before the cut to the feeder view at 999. The phone photo, keyboard and log appear in sequence. At 2227 the chart explicitly identifies demonstration data, 20 visits on five dates, a local 00–23 axis and equal peaks of four at 08 and 12. The end title, question and František Bajgar credit remain visible in both exports through 2879.

For each of 2,274 active pictures per movie I sampled 256 projected lettering positions on the native luma plane. I compared each stroke sample with the darkest point on a three-pixel grid extending 15 pixels around it. The lowest median difference was 31 codes in both movies at 668 over pale snow, increasing to 42 and 41.5 at 669. At 608 and 609 the respective viewing medians were 122 and 181, with master medians 121 and 181. At 861 and 871 they were 130 and 120.5 for viewing, 128 and 118 for master. Review the brief pale onset at viewing distance. The measurements cannot establish reading ease or real-time playback quality. Private text was masked in inspection sheets. No movie or project was overwritten.
