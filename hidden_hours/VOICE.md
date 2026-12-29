# Private voice timing

The Windows pass uses the supplied recording and the two earlier recognition
arrays described in [PC.md](PC.md). The source checkout was `93117d1`.
The helper ran locally with faster-whisper 1.2.1, the cached base.en model
and CTranslate2 4.9.5 on CPU in int8 mode. No new model or text was fetched.

## What the edit can use

Under the review account's **Videos → The Hidden Hours → Private → VoiceV1**,
`confirmed.json` contains UTF-8 rows with `text`, `startMs`, `endMs` and
`confidence`. Each row is a word corroborated by automated passes of the
same model. The score is a median recognition probability. It cannot
establish that a person has checked the word by ear.

Times are milliseconds from the first decoded sample. Subtract the chosen
music start **once** to get global edit times for [spatial type](CONTRACT.md).
Drop rows outside the edit, clip crossing intervals and preserve order.
The separate `unresolved.json` lists only startMs and endMs for every
uncovered interval, including short pauses. These intervals say nothing
about whether the singer was silent. Leave unresolved phrases out and
avoid joining words across long gaps.

| Source interval in seconds | Word starts | Covered seconds |
|---|---:|---:|
| 0–120.674 | 79 | 27.925 |
| 0–110 | 77 | 27.075 |
| 18–30 | 10 | 3.880 |
| 55.84–69.10 | 12 | 2.190 |
| 84.28–114.28 | 0 | 0.300 |

Coverage is sparse. Accepted intervals cover 23.14% of recording time.
This is not a percentage of the lyrics recognized correctly. A word from
before 84.28 extends to 84.58. The longest uncovered interval then runs
to 117.72. Nine accepted rows have scores below 0.8. The 79 rows and
47 uncovered intervals partition the decoded timeline without overlap.
The recording and both input arrays retained their original hashes.

## Repeat privately

Use the existing speech environment with FFmpeg on the process path.
Pass the original local audio, the complete cached snapshot directory,
the two distinct full-length arrays and a **new** private output directory.
The Windows helper refuses to replace an existing destination.

```powershell
& $speechPython -B -X utf8 hidden_hours/vocals.py $recording $snapshot $first $second $newPrivateFolder
```

The helper decodes two mono 16 kHz streams in memory. It checks direct
audio and a 150–5000 Hz mid channel in 16-second windows spaced six
seconds apart, shifting the second set by three seconds. The final
windows shorten at the end of the recording. The 39 windows use no
prompt or previous text. Only local model files are allowed.

Each reading rejects repeated runs, malformed tokens and durations
outside 60–1400 ms. Matching uses normalized spelling, overlapping
intervals and starts within 200 ms. Each source gets one vote. At least
two thirds of nearby votes must agree, including a fresh reading.
Two-vote matches require an earlier pass and stronger scores. Matches
without either earlier pass require three fresh votes. Overlap conflicts
favor greater support, then confidence. The chosen text comes directly
from a supporting reading. No missing passage is filled in.
