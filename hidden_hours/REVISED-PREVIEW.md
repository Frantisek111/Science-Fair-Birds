# V10 preview review

**Keep V10 as the review candidate.** The softer ankles retain their shape through contact, the snow lettering stays brighter and the original mix is intact. I found no new picture or timing defect. Playback drops varied by player. Check the mix by ear before release. The root preview and V8 remain unchanged. No native sequence was rendered.

## Reproduce the review

I used the clean isolated Windows Science-Fair-Birds checkout on `indy/video/frantisek111` at `03dce858228ed27d936fc0ff1c122e67a8c6e8e8`. Skills used were indy-team-rules, indy-vault, cinematic-film, MotionMaxxing and EveryInc product-launch-video. Paths below are relative to the private film root. Blender 5.1.2 used factory startup and disabled project scripts. Heavy jobs ran one at a time.

I copied 2,801 files (3,002,322,427 bytes) to previously absent destinations under `Film/V10`. SHA-256 matched each V8 input. The copies cover 16 camera projects and their 16 review recipes, 2,734 numbered review pictures, both Assets/07 files, the five Delivery/Library projects, 12 regular stills, Fine glass, matching indexes and both credits. I excluded the previous 05 files, logs, nested reviews, master sequences and edits. The selected `Film/V10/Shots/05.blend` retained the [native pilot hash](FOLD-CHECK.md).

The RENDERING.md plan found exactly 146 missing pictures. The six-sample OptiX animatic pass took 78.202 s inside camera 05. Only global 609–754 were new. All 17 recipes in `Film/V10/Frames/Review` match V8 except for the source hash of 05. Assembly from MapV2 and the approved recording took approximately 33 s.

## Movie and edit

- `Film/V10/Review/Animatic/The Hidden Hours.mp4` is 71,656,335 bytes. SHA-256 `fa5e4347871632f20811ac79e70ba2c82a9be3d93cdd151062d09ec0c7b28105`. Keep the adjacent `audit.json`.
- FFprobe confirmed H.264, 1280 × 536, 24 fps, 2,880 pictures, TV range, BT.709 matrix and primaries, IEC 61966-2-1 transfer, AAC stereo 48 kHz. Both streams last 120.000 s. The decoder found zero near-black pictures and zero indistinguishable adjacent frames. Mean luma ranged from 10.39 to 103.61.
- Music, Foley and screening mix WAV hashes all matched V8. The 5,760,000-sample clock had zero offsets at 15.6, 46.8, 75.6 and 102 s with minimum correlation 0.999352. MotionMaxxing measured −11.1 LUFS integrated, 7.1 LU range and −1.4 dBFS true peak.
- `Film/V10/Edit/Review.blend` passed the TIMELINE.md reopen test with 2,880 linked pictures, 26 segments and 59 markers. All 35 edit picture comparisons returned 0.0. The near grip at global 682 is edit frame 683, sample 1,364,000.
- The WORDS.md check of all 17 projects passed in about 28.5 s. All 30 lines, 194 tokens, 62 pages and 78 sections passed timing and margin checks. There were 2,274 active pictures and 606 rests. Maximum timing adjustment was 960 samples (20 ms). The landing camera retained its 0.0807 minimum margin.

## Picture and sound review

I checked all 25 cut pairs and the 146 landing pictures on local masked grids from the decoded movie. The continuity pass covered 2,854 adjacent pairs and 2,828 centred triples. The approach cuts to the toes at 609. The pads settle at 682 and 684, the snow scatters and the wider pose returns at 710 before the head cut at 755. No new flash or sliding contact stood out. The [eight native comparisons](FOLD-CHECK.md) remain the better evidence for the ankle crease. The defocused far highlight attracts less attention.

I reused the projected masks and 256 sample positions from V8 because lettering placement and camera controls match. On decoded full-range Rec.709 RGB, minimum median stroke luma at 601–608 was 201.8 and at 609–620 was 206.2. The wing still crosses the edge before the cut and the lettering moves at the cut. The weakest snow entrance at 668–673 had a minimum median stroke of 208.0 and median local contrast of at least 48.3 against the ±5 px local minimum. At 682 the contrast was 80.6. Median stroke minus nearby background stayed at least 87.9 at 824–871 and 109.7 at 872–880. The eye and bill remain clear. These pixel checks do not substitute for a reader judging every word.

The hand briefly covers the phone photograph at the tap, then clears the species and demonstration label. The finger reaches the key and the entry appears. The example chart retains its demonstration label, 20 visits and 00–23 axis. The question, title and author remain visible on picture 2879. MotionMaxxing reports only three nearly static final frames because the background keeps moving. It also reports low mean change (2.6/255) and zero of 25 cuts within 80 ms of its detected audio onsets. These describe the slow holds and cut timing. The independent sample checks found no track displacement.

## Playback limitations

The WATCH.md run wrote the local MotionMaxxing and continuity reports under `Film/V10/Review/First screening`. Mean absolute channel changes from V8 across the Look sheet, middle sheet and strips stayed below 0.16 on an 8-bit scale. I used separate masked grids for visual inspection to keep private text on the PC.

EveryInc TypeScript passed. A new review entry ran at `127.0.0.1:3051`. I checked the Studio process before and during playback and found only the loopback listener. Studio was stopped after testing. All 30 line views started within half a frame of their scheduled positions. The complete 1× run with audio enabled reached the end and looped with no page errors. Chrome reported six dropped frames in Studio. Separate Launch-04, Shot-05 and Contact-05 runs reported zero each.

FFplay took 122.017 s and reported 270 dropped frames. Absolute audio/video drift peaked at 29 ms over 2,611 observations. I would avoid that player for judging motion on this PC. Direct Chrome playback reached 120.000 s with audio enabled, 14 drops and no buffering waits. The differing drop counts indicate a presentation limitation. Sound assessment here covers decoding, channel format, level and sample timing. I could not judge the mix by ear.

## Photographs and preservation

Blender reopened 08, 09, 10b, 10d and 11. Each contained one packed picture matching `Film/V10/Assets/07/001068.png` at 3840 × 1608, SHA-256 `02af2bb9d61155bc8d82777d4a1b2925d1214b327212076c25665b293f607605`. All five reusable projects in `Film/V10/Delivery/Library` matched V8 by hash.

The only new native exposure was `Film/V10/Delivery/Stills/05 - The second foot.png` at offset 75, shot frame 76. It took 21.82 s at 64 samples. Blender logged an unavailable HIP library and rendered successfully on the NVIDIA OptiX device. The clean still shows both feet, the bamboo contact shadow and the snow without lettering. SHA-256 `37adee5e5c7174557f54e233588a936da027650a572a413f63ee7171a1a8a37f`.

All 13 regular images and the Fine glass alternative passed PNG verification at 3840 × 1608 RGB16. Every receipt matched its photograph and camera hash. Both credits remained intact. The original 48-sample and alternate 384-sample 07 stills both use camera frame 45. Final rehashing confirmed all 2,801 copies, their inputs, the V8 landing camera, both V8 timelines and the root `Preview.mp4`. V10 review edit SHA-256 `1ce4f87c997ad4f25155ef8d64da379e228d69ea1058a87e485acaf97db15b0c`.
