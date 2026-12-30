# V8 codec and exposure checks

On 30 December 2026 the isolated Windows Science-Fair-Birds checkout was clean at `1e1366ebf02f7a3e79a3fd8788d9b4a7fda95f4f` on `indy/video/frantisek111`. Paths start at the private `Videos/The Hidden Hours/Film/V8/` folder. I used indy-team-rules, indy-vault, cinematic-film and the approved verify-and-stop fallback because iterate-until-verified was unavailable on this PC. All tests ran serially. No production sequence was started.

## Decoded levels

The [assembly trial](ASSEMBLY.md) ran with Python 3.11 and `hidden_hours/finish.py --still` on `Assets/07/001068.png`, the 3840 × 1608 RGB16 reference. Each temporary file used 32 repetitions of the same image, moving grain and a nonmusical stereo test signal. Both passed the 24 fps clock and decode checks. The trial took about 11.5 seconds. The grain check measured bias −0.2602, deviation 0.6729, temporal change 0.9498 and chroma change zero.

| Output | Pixel format | Sound | Bytes | Range tag | Sample offsets |
|---|---|---|---:|---|---|
| H.264 MP4 | yuv420p | AAC | 3,228,698 | tv | 0, 0, 0, 0 |
| ProRes 422 HQ MOV, profile 3 | yuv422p10le | PCM 24-bit | 90,413,467 | unknown | 0, 0, 0, 0 |

Both reported BT.709 primaries, IEC 61966-2-1 transfer and BT.709 matrix. The previous trial stopped on the unknown MOV range tag. This rerun checked the decoded 10-bit luma values themselves. Every 37th pixel of picture zero was considered, keeping 66,337 samples where the two predictions differ by at least 24 codes. Mean absolute error was **2.2483 codes against studio range** and **38.4106 against full range**. The first is below 12 and about 5.85% of the second, passing the 40% limit. This evidence concerns the test picture. The actual master will need its own first-picture check.

`compare.probe` accepted the existing 1280 × 536 preview with TV range and the same three colour tags. The two positive controls passed. Nine in-memory calls to `finish.colour` correctly raised ValueError for missing, unknown or explicit full H.264 range, explicit full ProRes range, incorrect ProRes transfer, primaries or matrix, and implicit range with the wrong ProRes profile or pixel format. See `finish117.log` and `neg117.log`. The rejection tests changed only Python dictionaries.

## Selected camera exposures

Blender 5.1.2 used the RTX 4060 Laptop GPU and OptiX. Each row is one fresh process using `render.py --stage master` with an explicit sample cap and local offsets. The first time includes the first exposure in the process. Subsequent times are warm exposures. Neither includes starting Blender. All 16 new pictures passed RGB16 PNG checks at 3840 × 1608. Each `Frames/Pilot<cap>/<camera>/recipe.json` matched the source camera, approved review digest, renderer and edit clock. Keep each receipt with its original pictures. Use only a matching production recipe for reuse.

| Camera | Cap | Offsets | First s | Warm s | PNG bytes |
|---|---:|---|---:|---|---:|
| 07 | 96 | 43, 44, 45 | 18.40 | 18.38, 18.18 | 72,594,952 |
| 04 | 64 | 138, 139 | 9.72 | 9.19 | 46,607,787 |
| 05 | 64 | 73, 74, 75 | 15.92 | 17.06, 17.30 | 73,142,616 |
| 06 | 64 | 112, 113 | 14.70 | 14.00 | 50,807,381 |
| 01 | 48 | 110, 111 | 6.73 | 6.19 | 45,407,011 |
| 09 | 48 | 126, 127 | 12.87 | 9.63 | 40,573,119 |
| 12 | 48 | 217, 218 | 6.75 | 6.05 | 40,508,265 |

At the same offsets in [Pilot32](NATIVE-CHECK.md), 04/138–139 took 7.58 and 7.87 seconds, 05/73–75 took 11.31–12.39 and 06/112 took 10.97. At 32 samples, 01/110 took 6.38, 09/126–127 took 7.75 and 8.04, and 12/217 took 5.84 seconds. Some of these were warm exposures. The numbers are useful for budgeting but do not isolate the sample cap from shot motion or startup cost.

Native crops showed similar iris and feather detail on 04, toe contact shadow on 05, breast feathers on 06, bamboo and seed texture on 01, fingertip shading on 09 and soft wing motion on 12. The pale iris edge remains at 64. Outside a padded lettering mask, mean absolute differences from matched 32-sample pictures were 0.155–0.275 grey levels for 64 and 0.053–0.099 for 48 on an 8-bit scale. These samples give little visual reason to increase every camera's cap.

## Lens recommendation

Use the **192-sample master cap for 07** at the standard 0.035 threshold. The follow-up below showed a visible improvement over 96. At offset 44 the 96-sample setting took 18.38 seconds versus 11.88 at 32. The warm 96-sample mean of 18.28 seconds would imply about 46 minutes for 151 pictures if the close-up cost held throughout. The three actual test pictures cover only the lens approach.

The separate clean 96-sample exposure in `Review/Lens96/` used `stills.py --samples 96 --offset 44` at threshold 0.025. It took 24.15 seconds and measured 24,373,523 bytes. The original clean 48-sample photograph in `Delivery/Stills/` took 15.85 seconds. Both files retained their receipt hashes. The preview and its owner copy also matched their original SHA-256.

For each 240 × 150 patch at offset 44, subtract a Gaussian blur with sigma 1.25 pixels from 8-bit grey, then take the residual standard deviation. Coordinates are native pixel centres from the top left. This measures high-frequency detail, including texture and noise.

| Centre | 32 master | 48 clean | 96 master | 96 clean |
|---|---:|---:|---:|---:|
| 2064, 936 | 6.722 | 5.799 | 3.970 | 4.005 |
| 2328, 732 | 8.157 | 4.671 | 4.318 | 3.235 |
| 2130, 630 | 5.333 | 2.356 | 1.679 | 1.629 |

With 96 master samples the reflections moved 18–28 pixels horizontally between 44 and its neighbours. Matching the residual over a ±70 pixel search still peaked at zero displacement, with correlations 0.293–0.768 versus −0.020 to 0.006 at the reflection displacement. The stationary speckles weakened visibly but did not disappear. The tighter clean setting improved the bright edge at the second centre. It cost about six seconds more and also hid the lettering, so it is an imperfect comparison. No three-picture test at the tighter threshold was run. See `lens117.log` and `detail117.log` for the measurements.

### Follow-up at 192 samples

The follow-up ran at `36ac4eef0cd508ab2754b0c325d6e0dd209a5e49`, which added only this report to the checked revision. The three RGB16 images in `Frames/Pilot192/07/` total 72,346,149 bytes. The entire recipe matched Pilot96 except the sample cap. The first picture took 23.83 seconds and the next two took 23.62 and 24.29 seconds. The warm mean rose to 23.96 seconds, approximately 14 extra minutes if that difference persisted across shot 07.

| Patch centre | 96 samples, offsets 43 / 44 / 45 | 192 samples, offsets 43 / 44 / 45 |
|---|---|---|
| 2064, 936 | 4.106 / 3.970 / 4.092 | 2.869 / 2.778 / 2.836 |
| 2328, 732 | 3.994 / 4.318 / 3.401 | 2.980 / 2.807 / 2.872 |
| 2130, 630 | 2.776 / 1.679 / 1.683 | 1.844 / 1.167 / 1.111 |

The moving bright edge looks smoother at native size. Residuals fell in all nine comparisons, including a 35% reduction at the second centre on 44. Fine texture still correlates most strongly at zero displacement (0.236–0.711). Raising the cap reduces the pattern without eliminating it. See `p192_07.log` and `lens192.log`.
