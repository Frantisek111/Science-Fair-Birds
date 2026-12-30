# V8 native samples and editable collections

## Windows setup

30 December 2026, Prague local time. The clean Science-Fair-Birds checkout on `indy/video/frantisek111` was at `cdd57b3712a767a6c07f90ef4344362c150c5fd1`. All paths below start at the private `Videos/The Hidden Hours/Film/V8/` folder. I used indy-team-rules, indy-vault and cinematic-film. Blender 5.1.2 used OptiX on the RTX 4060 Laptop GPU. Jobs ran serially. No full sequence was started.

## Colour and delivery checks

The approved preview at `Review/Animatic/The Hidden Hours.mp4` passed the revised probe. The input to the delivery test was `Assets/07/001068.png`. Logs remain in `probe115.log` and `finish115.log`.

| Stream | Range | Primaries | Transfer | Matrix |
|---|---|---|---|---|
| V8 H.264 preview | tv | bt709 | iec61966-2-1 | bt709 |
| Native H.264 test | tv | bt709 | iec61966-2-1 | bt709 |
| Native ProRes test | unknown | bt709 | iec61966-2-1 | bt709 |

The 32-picture H.264 test measured 3,228,698 bytes with zero sample error at all four probes. Grain bias was −0.2602, deviation 0.6729, temporal change 0.9498 and chroma change zero. The ProRes test stopped in `finish.colour` at line 31 because FFprobe did not identify the range. That metadata result alone cannot establish the encoded levels. Mark received the error for a separate range test. The original preview and camera files were preserved.

## Clean photographs

`Delivery/Stills/` contains 13 PNGs, 280,893,724 bytes in total, plus `Credit.txt` and 13 records in `Index/`. All are 3840 × 1608 RGB16, rendered with the voice collection hidden, a 48-sample cap and 0.025 adaptive threshold. Every PNG passed integrity checks. All source and output hashes matched their records and the approved camera selection. The original camera lettering remains editable.

| Camera | Local offset | Global picture | Exposure seconds |
|---|---:|---:|---:|
| 01 | 110 | 110 | 7.11 |
| 02 | 68 | 271 | 8.28 |
| 03 | 82 | 430 | 10.18 |
| 04 | 138 | 606 | 10.18 |
| 05 | 75 | 684 | 17.79 |
| 06 | 95 | 850 | 20.56 |
| 07 | 44 | 987 | 15.85 |
| 08 | 140 | 1234 | 9.60 |
| 09 | 126 | 1382 | 13.35 |
| 10e | 40 | 1825 | 12.41 |
| 11 | 419 | 2372 | 5.22 |
| 12 | 217 | 2590 | 8.10 |
| 12 | 460 | 2833 | 5.04 |

The warm roof shadow falls across the bamboo grain. Seed detail and the maker inscription remain visible on 02. The pale edge of the iris is more obvious on 04 than on 03 or 10e. The 05 toes cast narrow contact shadows. In 06 the striped seed is sharper than the eye. The departing bird partly blends into the dusk trees at 12/217. The phone and chart retain the demonstration label. The title, question and accented author credit remain visible. These observations come from the full compositions and native-scale crops.

## Selected production exposures

`Frames/Pilot32/<camera>/` contains 26 requested RGB16 pictures plus two additional lens checks, 616,432,772 bytes total. The 11 camera receipts remain beside the pictures. They identify the V8 sources, renderer and clock, with a 32-sample cap and 0.035 threshold. Only explicit offsets were rendered. Recheck the receipt before any reuse, especially if changing quality. The 07 neighbours were a second invocation after 44.

| Camera | Offsets in render order | First exposure s | Subsequent exposures s | PNG bytes |
|---|---|---:|---|---:|
| 01 | 110 | 6.38 | — | 22,682,878 |
| 02 | 68 | 6.94 | — | 24,675,190 |
| 03 | 82 | 8.66 | — | 27,163,869 |
| 04 | 137, 138, 139 | 8.73 | 7.58, 7.87 | 70,006,403 |
| 05 | 59, 65, 73, 74, 75 | 13.63 | 12.86, 11.31, 12.20, 12.39 | 124,115,540 |
| 06 | 95, 112, 119 | 14.91 | 10.97, 10.20 | 77,890,106 |
| 07 | 44 then 43, 45 | 11.88 and 11.59 | 11.07 | 71,272,566 |
| 08 | 56, 120, 140 | 11.05 | 6.82, 5.11 | 60,090,343 |
| 09 | 86, 126, 127 | 12.53 | 7.75, 8.04 | 62,750,727 |
| 11 | 280, 419 | 5.07 | 4.49 | 16,791,860 |
| 12 | 211, 217, 460 | 6.89 | 5.84, 4.48 | 58,993,290 |

These are per-picture times inside Blender, excluding application startup. A single picture gives no warm measurement. Across the original 26 pilots the camera-weighted estimates for 2,880 pictures were 5.93 hours using warm means where available and 7.57 hours using first exposures. Allow about 59.35 GB for PNGs alone. I estimated 10a and 10c from 06, 10b from 08, 10d from 09, 10e from 06 and 10f from 01. The estimate excludes assembly, quality changes and retries. Free space measured 176.12 GB before and 175.28 GB after testing. Intermittent device readings peaked at 4,166 of 8,188 MiB and 99% utilization. A brief higher peak could have gone unsampled.

### Reading the samples

I reviewed the compositions with private words masked and measured strokes on the originals. At 04/137–139 the wing approaches the edge of the type and the median strokes hold at 232 on a 0–255 scale. At 05/59 the median is 198 against 178 nearby, rising to 220 against 170 at 65 and 220 against 142 at 73. The first six pictures are the most vulnerable to pale snow. The toes settle over the rail at 73–75. At 06/112 and 119 the median differences are 129 and 137. The grip, phone tap and Enter press land in the intended poses. At 11/280 the type stays above the chart. The final type and title occupy separate bands.

Twelve poses match the clean selection. Outside a padded lettering box, mean absolute luma differences between the two quality settings range from 0.054 to 0.441 levels in 8-bit inspection copies. The 95th percentile is at most two levels. The desk displays and warm wood shadows remain similar. The comparison includes denoising, differences in adaptive sampling and any light from the lettering. These PNGs precede movie grain.

**Test the 07 reflection again before committing to a full run.** At native scale the blue glass shows stipple even in the 48-sample photograph. Three 240 × 150 patches on 07/44 tracked against 43 and 45 moved horizontally by 17–28 pixels with blurred correlation 0.995–0.999. The fine detail after subtracting a 1.25-pixel Gaussian blur correlated most strongly at zero displacement (0.460–0.904). At the reflection displacement the correlation was −0.014 to 0.018. The pattern appears fixed on screen. At one bright edge the residual standard deviation fell from 8.16 to 4.67 levels in the 48-sample still. Test a higher cap and tighter threshold on these same three pictures before selecting settings.

## Verified append

The five files in `Delivery/Library/` total 93,016,337 bytes. Each source matched its `Frames/Review/` receipt. The exporter wrote and appended each collection in separate factory processes. A second append checked the saved files, material slots and supports.

Use the camera ID to locate `Frames/Review/<ID>/recipe.json` and `lib<ID>.log`. The output digest column gives the first 16 hexadecimal characters of SHA-256.

| File | ID | Bytes | Output digest prefix | Objects | Materials in use | Packed maps | Export and check s |
|---|---|---:|---|---:|---:|---:|---:|
| Eurasian robin in flight.blend | 04 | 41,964,315 | 20f27f8608fc017e | 36 | 6 | 5 | 5.4 |
| Birdfy Bamboo.blend | 02 | 814,731 | a58d49136b3a519b | 154 | 22 | 0 | 4.1 |
| Winter orchard.blend | 01 | 2,006,097 | 70d63a6e350fd8d3 | 248 | 19 | 0 | 3.5 |
| Observation desk - entry.blend | 09 | 24,134,539 | 72286168d0081df8 | 426 | 32 | 1 | 4.9 |
| Observation desk - pickup.blend | 08 | 24,096,655 | 9f43fa3dbdc2799f | 384 | 30 | 1 | 4.4 |

The robin retained 609 bones, 15 original actions, three timed NLA strips, both articulated grips and the attribution text. The flight control matches the branch at (−10, 0.2, 1.30) on Blender frames 1 and 22 and reaches (−0.65, 0, 0.34) at 141. The bamboo rail spans y −1.75 to 1.75 with the top at x and z zero. The orchard retained its lit world and moving flurries. Both desk assets retained hand controls, packed capture, credit and demonstration labels. Pickup at frame 121 and Enter at 127 each measured zero gap. Choose the accompanying world for each lit set and keep the external Windows fonts as described in [the library guide](LIBRARY.md).
