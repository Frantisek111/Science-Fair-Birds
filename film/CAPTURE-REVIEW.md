# Capture screening

The two D tuning previews use the approved Windows build at `f5c41eb`. The [flight sheet](review/capture.jpg) and [full-resolution wing](review/capture-wing.jpg) are the only changes at the export revision `ecfada6`. The [earlier six movies](NOTE.md) and their editable projects remain unchanged.

## What to compare

Watch the downstroke at offset 22, then the lens glint at 56. The claws are still above the rail at the glint. The wing opens and the toes reach forward until contact at 84. The [flight clock](CAPTURE.md) slows the bird to 16% while the camera and recording continue at normal speed. The shutter shortens from 0.28 to 0.13 frames through the slow section. Both sides of the cuts, the glint and the landing stay sharp.

The sheet shows offsets 0, 22, 35, 56, 66, 84, 111, 112, 171 and 221 in landscape, followed by 22, 56, 66, 84, 111 and 112 in portrait. Add one for the Blender timeline.

## Geometry and contact

Blender 5.1.2 on Windows 11 measured **342,220 evaluated triangles across 702 visible bird objects** in each view at Blender frame 57. Matchcut counted 324,068 triangles. The first Capture pass counted 211,244. It used linear traces for the feather trim. The subsequent revision added curved shoulder coverts and refined the face. The last revision changed the vane depth and tail reflection without changing the triangle count.

Both reopened projects passed the timeline, glint, travel, foot, handset and pen checks. There were 21 distinct airborne positions over offsets 56–76 and 0.5822 radians of shoulder travel. The near eye moved less than 0.002 pixels at full project resolution across the cut from 111 to 112. The 1920 × 1080 still at offset 66 took 13.06 seconds including loading and checks at 24 samples. The two 12-sample OptiX movie passes took about 18 minutes each on an RTX 4060 Laptop GPU.

## Movie checks

Ran `film/screen.py --study capture` on the new pair with the original local eight-second excerpt starting at 4.000 seconds. Each H.264 yuv420p stream decoded to 240 distinct frames at 30 fps. Both video and AAC streams measured 8.000 seconds. Both mixes used −2.5 dB gain, 15 ms entry and 60 ms exit fades. Neither had detected dropouts.

| Movie | Size | G0 / G2 / G3 | LUFS | Peak dBFS | Delay | Correlation | Mean luma change |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| capture.mp4 | 1280 × 720 | Pass / Pass / Pass | −12.7 | −2.6 | +0.00 ms | 0.9980 | 7.26 |
| capture-portrait.mp4 | 720 × 1280 | Pass / Pass / Pass | −12.7 | −2.6 | +0.00 ms | 0.9980 | 4.19 |

The last shot runs 1.83 seconds with no end hold. There was no unchanged stretch of 0.60 seconds. A second decode to 128 × 72 gray samples found no black picture. The darkest landscape and portrait frames were 172 and 177, with mean values of 22.15 and 15.35 out of 255. Both show the dark worktop as the phone settles.

## Visual review and limits

**G1, readability.** The opening shows the bamboo, seed bins and camera. The foot is low contrast on approach but opens visibly before touchdown. The revised blue tail, layered shoulder and pale inner vanes stay distinct at 66. The folded wing clears the breast. Birdfy and the field table read in both layouts. The fingers leave the phone beside the wire. Crops at 200, 209, 215 and 221 show the tapered check following the nib.

**G4, focus.** The eye carries the action from the perch to the live view. The camera pulls back to reveal the hand and then follows the writing. Portrait leaves more dark sky and desk around the subject. Its motion score is slightly below the tool’s reference band. Review the perceived pause on a phone. G5 HTML lint does not apply to these Blender renders.

The 24-frame sheets and cut strips were checked with the private lettering masked. The sheet generator lacked a timecode font, so the review used the cut list. Separate neutral text previews checked clearance above the wing, alongside local measurements of the private text. The handset deliberately obscures the last four frames of one phrase at 112–115. The next phrase begins at 129. The student should confirm the transcription, pacing and audible fades before any final render. The feeder glint, app and visit record are illustrative.
