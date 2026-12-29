# RobinV2 approach screening

Windows 11, Blender 5.1.2, revision `093198193580ed2461c2128c9886903ce43328c7`, MapV1. The local **RobinV2** folder holds the two editable projects in Shots, resumable pictures in Frames, Approach.mp4 in Screening and the MotionMaxxing sheets in Review/Look. RobinV1 is intact.

## Selection

Compared clean 04 offsets 0, 17, 24, 43, 70, 123 and 140. The revised branch light separates the orange breast and eye rim better. Median 8-bit luma in the opening breast crop rose from 59 to 89. The near wing remains shaded. Both fans and dangling feet clear the frame, with no clipped snow or distracting hot spot in these samples. The right panel narrowed from 19.5% to 15.8% of the last wide picture. The pale wedge beside the iris remains visible in the 3840 × 1608 check (11.295 s). Both rebuilt 04 projects passed inspection. Both 05 copies matched the approved originals by SHA-256.

## Motion and type

The two largest decoded picture changes were the planned cuts at 141 and 242. The launch has a short burst of wing blur. The body stays readable as the strokes slow and the wings spread. No visible pose jump at the action joins. The macro descent is deliberately slow, with the near pad in focus, followed by the second foot, curling claws and snow falling away. The ankle crease remains visible. The return to the folded perch is clean.

The four 04 lettering checks retained Δ95 values of 151, 151, 177 and 140. At 04/140 the wing stays below the type, with 0 of 128 stroke probes blocked. There is no foreground overlap there. The cue at 67–75 remains clear of the bird but allows just 375 ms to read. The crossing at 133–152 stays visible. Its bright bounding box shifts about 33 pixels left and 75 down at the macro cut, with similar height and brightness.

## Verification

* 287 pictures at 1600 × 670, 16 samples maximum, 24 fps and 11.9583 s. Render times were 147.004 s and 229.113 s. PNGs total 324,006,422 bytes. The credited H.264/AAC movie is 8,594,794 bytes.
* No near-black or repeated frames. MotionMaxxing passed G0, G2 and G3. Mean luma change was 4.1/255. Neither camera cut coincides with a detected onset. The near pad at 214 (8.9167 s) aligns with the 8.91 s onset.
* Each 48 kHz stereo WAV has 574,000 sample frames. Ten wing cues, branch release at 42,000, near and far pads at 428,000 and 432,000, then grip at 436,000. The decoded stems sum within one PCM24 step. Four AAC sync checks returned zero shift and correlation ≥0.998576.
* Full-speed FFplay playback completed. EveryInc TypeScript passed. Continuous, Launch-04, Contact-05 and Shot-05 played at 1× with no reported dropped frames or page errors. The fresh Studio process listened only on loopback and was stopped after review.
