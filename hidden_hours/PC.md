# The Hidden Hours · Windows production check

The clean Science-Fair-Birds checkout on `indy/video/frantisek111` matched
session `0ab253dfb87f66ec789df3b2db44c73ecd40957e`, including the
[production plan](PRODUCTION.md) and [contract](CONTRACT.md) from
`9e1492a`. This was a read-only input check. No render, installation or
new transcription was performed.

## What the PC can run

| Resource | Observed on the review PC |
|---|---|
| System | Windows 11 Home x64, build 26300 |
| CPU | Intel Core i9-12900H, 14 cores, 20 logical processors |
| Memory | 32 GiB installed, 31.7 GiB visible, 9.0 GiB free at inspection |
| GPU | NVIDIA GeForce RTX 4060 Laptop GPU, driver 617.14, 8,188 MiB VRAM, 4,764 MiB free at inspection |
| Storage | 174.4 GiB free on the production volume at inspection |
| Blender | 5.1.2, build ec6e62d40fa9. A factory-startup process with automatic scripts disabled enumerated the NVIDIA OptiX device. The separate HIP library warning did not prevent OptiX detection. |
| FFmpeg and ffprobe | n7.1-23-g4ea558152f. Encoder list includes libx264, h264_nvenc, prores, prores_aw, prores_ks and ffv1. Availability was checked without encoding. |
| Python | 3.11.9, NumPy 2.4.6 and Pillow 13.0.0 |
| Existing viewer | EveryInc checkout 68660ae, Node 26.13.0, Remotion 4.0.450. Existing Studio process listened on 127.0.0.1 port 3000. No viewer changes. |

At 3840 × 1608, 24 fps and 110 seconds, 2,640 uncompressed frames take
45.5 GiB for 8-bit RGB, 91.1 GiB for 16-bit RGB, 121.5 GiB for half-float
RGBA or 242.9 GiB for full-float RGBA, excluding overhead. Full-float RGBA
alone exceeds current free space. Measure disk use, memory and elapsed
time on representative winter frames before choosing samples and storage.
Allow for projects, proof versions and the master. Free memory and VRAM
are snapshots, and no winter performance estimate has been measured.

Font character maps cover uppercase and lowercase Czech accented letters
in Segoe UI regular, semibold and bold, Arial and Calibri regular and bold,
Tahoma, Verdana, Segoe UI Variable and Bahnschrift. Try static Segoe UI
Semibold first. Check actual outlines, spacing and accents in the camera.

## Private recording and word timing

The approved local MP3 is stereo, 44.1 kHz, 192 kb/s. FFprobe reports
120.711837 seconds and a stream start of 0.025057 seconds. The file also
contains attached artwork. Select the audio stream explicitly. Decoding
to 16 kHz mono produced 1,930,786 samples (120.674125 seconds), enough for
a continuous 110-second cut. Use one agreed offset from the decoded audio
for the edit, word cues and mix. Do not infer the final offset from the
earlier eight-second prototypes.

The existing offline environment imports faster-whisper 1.2.1 and
CTranslate2 4.9.5 under Python 3.11.9. CPU int8 is supported. The cached
English base model includes weights, tokenizer, vocabulary and configuration.
Two earlier recognition passes contain individual word rows in JSON arrays.
This fabricated example shows the field types in milliseconds.

```json
[{"text":"sample","startMs":120,"endMs":400,"timestampMs":120,"confidence":0.8}]
```

| Existing pass | Rows | Last end | Confidence below 0.5 | Longest uncovered interval |
|---|---:|---:|---:|---|
| Shorter list | 154 | 119.36 s | 42 | 55.84–69.10 s |
| Longer list | 167 | 119.08 s | 36 | 84.28–114.28 s |

Both begin at zero, with positive non-overlapping durations and timestampMs
equal to startMs. Each has median confidence near 0.85. Sequence matching
after case and punctuation normalization aligned 101 words, 87 within
200 ms by start time. This measures agreement, not accuracy. Individual
word spans reach 6.4 seconds. Review long spans, disagreements and gaps
against the recording before committing type to a shot.

In 50 ms mono RMS windows, the only run below −50 dBFS for at least half
a second began at 119.90 seconds, near the end. The threshold measures
the whole mix. Missing recognition does not establish a vocal rest.

## Research evidence

The designated Science Fair Birds folder, project checkout and known
earlier study outputs yielded no usable visit-start table or daily set
of 24 hourly counts. The structured study files held screening events,
geometry, checks and timing information. No complete observation day
could be verified. This is missing evidence, not a count of zero visits.

Label any example chart **Demonstration data**. Do not report a busiest
hour until observation records and day completeness are verified. Preserve
ties and keep the coverage label visible alongside any later result.
