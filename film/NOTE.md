# Daybreak prototype screening

The six A–C studies were built and screened on Windows 11 at `24d9bea95f2b6215df2d227eb0241b0fc21fe7a0`. These are tuning copies. The later Capture study has a different flight clock and is outside this review.

## Measured results

Blender 5.1.2 used the RTX 4060 Laptop GPU with OptiX, 12 samples per pixel and a 0.28-frame shutter. Each cut boundary and landing was sharp. The separate landscape and portrait cameras produced 1280 × 720 and 720 × 1280 H.264 previews at CRF 16, yuv420p, with 48 kHz AAC. Each file decoded to 240 distinct pictures at 30 fps. Both streams measured 8.000 seconds.

One run of `film/screen.py` checked the full set against the same local excerpt and ran MotionMaxxing’s strict checks. Offsets below start at zero. The change column measures mean absolute frame-to-frame luma difference on a 0–255 scale.

| Movie | G0 | G2 | G3 | Last shot | Change | LUFS | Peak dBFS | Delay ms | Correlation |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| impact.mp4 | Pass | Pass | Pass | 1.87 s | 5.67 | −12.7 | −2.6 | +0.00 | 0.9980 |
| impact-portrait.mp4 | Pass | Pass | Pass | 1.87 s | 3.45 | −12.7 | −2.6 | +0.00 | 0.9980 |
| matchcut.mp4 | Pass | Pass | Pass | 1.83 s | 5.84 | −12.7 | −2.6 | +0.00 | 0.9980 |
| matchcut-portrait.mp4 | Pass | Pass | Pass | 1.83 s | 3.48 | −12.7 | −2.6 | +0.00 | 0.9980 |
| ink.mp4 | Pass | Pass | Pass | 1.93 s | 5.14 | −12.7 | −2.6 | +0.00 | 0.9980 |
| ink-portrait.mp4 | Pass | Pass | Pass | 1.93 s | 3.08 | −12.7 | −2.6 | +0.00 | 0.9980 |

G0 checked duration and audio presence. G2 found no run of more than three flat frames. No unchanged stretch reached 0.60 s. G3 passed with zero end hold in every movie. The camera moves through the last frame as the pen lifts. The common −2.5 dB gain and short fades yielded no detected dropouts. The installed sheet generator could not locate a timecode font. Use the cut list alongside each sheet.

## Picture review

Reviewed each 24-frame sheet and the three-frame strips across every cut, with private words masked for inspection. Separate local checks used neutral text for roof clearance and measured bright lettering in the private opening, approach, landing and desk frames. The type sits in the scene so the bird and feeder can pass in front. The student still needs to confirm the transcription, timing and readability at playback speed.

| Study | G1 · What reads | G4 · Where attention goes |
| --- | --- | --- |
| Impact | Both views keep the blue tit, bamboo bins, camera and rail visible at contact. | The raised wing and camera recoil emphasize the landing at 56. The portrait frame leaves more air above the wing. |
| Matchcut | The downstroke at 36 has distinct feathers. Motion blur softens the next frame. The tail stays inside both views. | At 95–96 the near eye stays aligned as the image changes to the handset. The pullback reveals Birdfy and the hand. The small portrait thumbnails are secondary. |
| Ink | The phone clears the wire, the fingers withdraw and the case rests flat before the writing cut. The heading and both column labels remain visible. | At 200 the cell is blank. At 209 the nib turns the corner and by 221 the mint check is complete. Portrait retains more desk around the mark. |

Cycles skipped deformation blur on the growing ink curves because their topology changes. Frame crops at 200, 209, 215 and 221 in all six versions showed the stroke following the nib. G5 HTML lint does not apply to a Blender camera render. The illustrated phone controls belong to the scene. The app, animal and journal entry illustrate the observation workflow and provide no experimental result.

## Student review

Compare the punch of Impact with the eye match in Matchcut and the pause in Ink. All portrait motion scores fall below the tool’s reference band, consistent with the larger areas of dark desk and sky. Watch on a phone before deciding how tightly to frame the action. Listen at normal speed to judge the entry and exit fades. Keep recordings, captions, movie files and inspection sheets local.
