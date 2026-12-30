# Rhythm check for the V10 prototype

**Keep the timing as a reference.** No credible clock error emerged. Both launch and near-pad contact sit on local maxima of the source accent measure. Contact passes the stronger peak test below. Launch falls below its threshold. A change to landing emphasis can be assessed independently of picture timing. Production remains on hold.

Checked the clean isolated Windows Science-Fair-Birds checkout at `e2acf118380dd5fe04b64a2b3885071cccce6623` using indy-team-rules, indy-vault, cinematic-film and MotionMaxxing. The V10 audit matched the MapV2 hash and the map matched the supplied line file hash. I reused the existing screening logs. The source analysis used only the approved local recording. No movie, mix, timing or project was changed.

## Why the screening report says zero

All 25 event rows match the map and the screening event list at 24 fps. Printed times agree within half a millisecond. The first parsing check stopped on a separate pixel-change diagnostic below the event rows. The same spike is in V8. It contributes no extra edit. The comparison uses all and only the 25 event cuts.

MotionMaxxing found 55 abrupt level rises in the finished mix. None fell within ±80 ms of a cut. Its detector uses mono 8 kHz audio and 10 ms RMS bins. The larger of the current and next levels must reach −38 dBFS, exceed the median of the seven bins preceding the immediately previous bin by at least 8 dB and exceed that previous bin by more than 3 dB. It keeps the first onset and skips detections within 80 ms. A frequency change can occur with little change in total level. The mix also contains effects. All 12 action markers fall inside shots, outside the set tested for cut alignment.

## Source and supplied entrances

I used the same first-stream mono 12 kHz decode and positive log-spectrum changes as `listen.samples` and `cue.accents` in the score check. The score weights normalized bass changes 60% and upper-band changes 40%. The 800-sample source trim at 48 kHz is exactly two 120 Hz ticks. I applied it once, then used five ticks per picture across 14,400 ticks. Supplied entrances use the same nearest-picture rule as `score.frame`, including forward rounding of ties.

Within the film, 734 top-decile local maxima over ±2 ticks met the threshold of 0.51594. Keeping the strongest first and excluding candidates within 10 ticks of each retained peak left 453. Distances below use the nearest retained peak, with inclusive windows of 16.7 and 75 ms.

| Group | Count | On a supplied entrance | Within 2 ticks | Within 9 ticks | Median distance in ticks |
|---|---:|---:|---:|---:|---:|
| All cuts | 25 | 8 | 12 | 15 | 3 |
| Between camera projects | 16 | 7 | 9 | 10 | 2 |
| Within camera projects | 9 | 1 | 3 | 5 | 9 |
| Montage entries including the first | 6 | 4 | 2 | 2 | 27.5 |
| Action markers including title | 12 | 1 | 5 | 7 | 4 |

The montage row is a subset of the camera boundaries. Its five internal transitions include three supplied entrances and one strong peak within 75 ms. The seven original action controls through the first keyboard entry have four matches within two ticks and five within nine. The landing matches exactly. The closest retained peak to launch is ten ticks away. These measures distinguish camera changes, supplied vocal timing and photographed actions.

## Descriptive comparison

The mean strongest source score within ±2 ticks of each cut was 0.59139. Shifting the same 25 positions together by every nonzero whole-picture offset with circular wrap gave a median of 0.43923. Of 2,879 shifts, 2,840 were lower and none tied, an empirical percentile of 98.65. This compares local scores before peak filtering. The original edit already used the recording, so this is descriptive and carries no claim of statistical significance.

Across integer lags of 40–90 ticks, normalized mean-centred autocorrelation of unweighted positive spectral changes peaked at 52 ticks (0.433 s, 0.635), with a secondary peak at 78 ticks (0.596). The weighted score also peaked at 52 ticks (0.536). This describes recurrence in onset energy. It cannot establish a unique beat grid, perceptual sync or the preferred impact level.
