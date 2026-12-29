# Robin widescreen prototype

The wide test is complete. The change to *The Hidden Hours* deferred the
portrait movie, portrait listening project and Studio comparisons. Studio
was left unchanged. This version is a private review copy.

On the review PC open `Movies/robin.mp4` under the Daybreak video folder.
For editable playback use `Listening/robin.blend`. The [camera review](ROBIN-REVIEW.md)
describes the source project in `RobinV2/Private`. Keep source material,
frames, screening sheets and listening projects on that PC.

## What to watch

Offsets start at zero. The first cut at 22 reveals the approaching robin.
The near wing blurs during the fast upstroke around 45–46. The face is
clear beside the glint at 56 and the two fans separate at 66. The first
foot meets the rail at 84. The bird transfers weight and folds its wings.
The eye carries across 111–112 into the phone. The fingers release the
case by 162 and the phone settles beside the notebook at 171.

At 185 the camera cuts to the field entry. The visit cell is blank at
200, the first stroke is visible by 209 and the check is complete at 221.
Cycles disabled motion blur on the changing ink geometry. The stroke
remains visible and the final frame continues the camera move.

The decoded picture matches the private captioned stills over the visible
lettering at 0, 56 and 139. At 112 the close phone obscures the desktop
title. The completed entry at 221 has no overlay. This checks sampled
visibility. The student still needs to judge wording and listening level.

## Windows checks

The export used revision `b3d95e23f3336439b568c1b0aff0e9debdda0ce8`
and the approved wide camera built at `abed69f`. Blender 5.1.2 ran with
factory settings and automatic scripts disabled, using OptiX on an RTX
4060 Laptop GPU. [prototype.py](prototype.py) used 12 samples, the approved
local recording from 4.000 seconds and −2.5 dB gain. Intermediate PNGs are
in `RobinV2/Frames`. The eight earlier movies, original recording and
other baseline files retained their hashes.

| Check | Result |
| --- | --- |
| Full decode | 240 distinct source PNGs and 240 unique decoded frames with consecutive timestamps |
| Picture | 1280 × 720, H.264, 30 fps, 8.000 s |
| Sound | AAC, 48 kHz, 8.000 s, no detected dropouts |
| Reference alignment | 0.00 ms delay, 0.9980 correlation |
| Loudness | −12.7 LUFS integrated, 0.5 LU range, −2.6 dBTP |
| MotionMaxxing | G0, G2 and G3 passed. Mean luma change 6.47/255. Last shot 1.83 s |
| Reopened Blender mix | 0.00 ms delay against the movie, correlation 1.0000 rounded |

The single wide pass used [screen.py](screen.py)'s per-movie check with
the robin events, strict mode and 24 review samples. Results are in
`RobinV2/Screening/robin`. The local sheet generator lacked a timecode
font, so a separate decoded frame sheet supplied numbered offsets.
Muted Chrome playback reached the end twice without a media error.
Chrome reported two dropped frames on the first run and one on the second.
The independent full decode verified every encoded frame.

[playback.py](playback.py) packed the screened mix into an unmuted channel
1 strip spanning Blender frames 1–240. Reopening with the temporary WAV
removed confirmed camera and lens keys, the air, landing and idle actions,
five packed maps and rail contact at Blender frame 85. A fresh PCM mixdown
provided the comparison above. The movie comment and Blender text both
match the [model credit](robin_credit.py) for Nestaeric under CC BY 4.0.
That licence applies to the bird model alone.
