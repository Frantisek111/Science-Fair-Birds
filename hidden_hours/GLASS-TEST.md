# Moving lens comparison

**Use a 768-sample cap if revising the lens close-up.** At 100% the grainy edge of the reflection in picture 997 looked smoother than in the screened 384-sample image. Fine speckling remained. At 1536 I saw little further change there, and the measured residual increased slightly. I would keep the screened V8 intact and skip the higher cap.

## Matched test

I verified the clean Windows Science-Fair-Birds checkout at `13f16f84ff51347d79e4206c97e443d51e533c26`. I used the Indy team and vault, cinematic-film and verify-and-stop skills. All paths below are relative to Film. I checked the V8 shot, render script, edit clock, MapV2 and ProRes master against their receipts or recorded hashes before and after the trials. The four baseline PNG hashes also stayed unchanged.

Blender 5.1.2 ran in background factory mode with auto-execution disabled. I opened `V8/Shots/07.blend` and ran `hidden_hours/render.py` with `--stage master --samples 768 --frames 43 44 45 54 --out LensStudy/Frames/Pilot768`. The second run used 1536 and Pilot1536. Only the cap differed in the saved recipes. Both used OptiX on the RTX 4060 Laptop GPU, threshold 0.035, 3840 × 1608 RGB16, shot start 943 and the same 151-picture camera. No sequence or replacement movie was made.

| Recipe folder | Seconds for 43 / 44 / 45 / 54 | Four-picture render loop | PNG bytes |
| --- | --- | ---: | ---: |
| `V8/Frames/Final/07` at 384 | 29.67 / 29.90 / 30.62 / ≈38.08 | Separate runs | Existing |
| `LensStudy/Frames/Pilot768/07` | 35.29 / 34.87 / 35.75 / 45.60 | 151.543 s | 97,989,630 |
| `LensStudy/Frames/Pilot1536/07` | 40.25 / 40.96 / 41.98 / 52.59 | 175.816 s | 97,997,959 |

The first three baseline pictures matched the [384 pilot](MASTER-FRAMES.md) by hash. For 54 only, I estimated time from adjacent final PNG write times. The 768 run cost roughly 5.8 extra seconds per tested picture relative to 384, or about five extra minutes over the 56-picture lens segment if representative. A fresh 56-picture pass at the measured 768 rate would take about 35 minutes. Costs can vary outside these four late frames.

## Native texture

I used the [same test](CODEC-CHECK.md) on 240 × 150 crops centred at the listed native pixels from the top left. The values are standard deviations of 8-bit grey after subtracting a Gaussian blur with sigma 1.25 pixels. The residual includes real texture. The first three rows list pictures 986, 987 and 988 in that order. The last row samples the lower left boundary of the bright reflection in 997.

| Centre | 384 | 768 | 1536 |
| --- | --- | --- | --- |
| 2064, 936 | 2.118 / 2.048 / 2.084 | 1.866 / 1.831 / 1.753 | 1.856 / 1.794 / 1.775 |
| 2328, 732 | 2.638 / 2.455 / 2.345 | 2.445 / 2.151 / 2.140 | 2.288 / 2.073 / 1.997 |
| 2130, 630 | 1.360 / 1.137 / 1.038 | 1.332 / 1.127 / 0.965 | 1.264 / 1.163 / 0.935 |
| 1620, 760 at 997 | 3.317 | 2.628 | 2.665 |

All ten residuals fell at 768, including 20.76% at 997. Visible stipple remained on the blue reflection and diagonal bright edge, warranting the last trial. The 1536 cap improved the diagonal edge by another 3.63–6.71%, but three of ten readings worsened, including 997 by 1.41%. The extra render time was 24.273 seconds across four pictures.

For 987 against each neighbour I searched ±70 pixels. The blurred reflection moved 18–28 pixels horizontally. Fine texture peaked at zero displacement in all six comparisons per cap. Peak correlations were 0.265–0.671 at 384, 0.224–0.597 at 768 and 0.227–0.570 at 1536. Correlation at the moving reflection displacement stayed within ±0.016. The screen-fixed component survives both increases.

Whole-frame mean absolute grey changes were 0.459, 0.477, 0.471 and 0.679 codes from 384 to 768, then 0.452, 0.464, 0.462 and 0.660 from 768 to 1536. Absolute signed means stayed below 0.011. These native PNG comparisons establish a local improvement. Its visibility after encoding and at projection distance remains untested.
