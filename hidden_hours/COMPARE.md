# Compare the three finished movies

The [animatic](RENDERING.md) fixes the camera choice, action and edit timing. The [viewing copy and master](ASSEMBLY.md) add native detail, shutter blur and subtle grain. A shot should stay on its original side of each cut. The two native exports should agree closely in colour and framing.

## Run on the production PC

Use the [Windows setup](PC.md), FFmpeg and ffprobe on the process path, and the same `$root` and `$map` used for the approved camera set. Keep the three original screening folders with their audit files and soundtracks. Choose a new report filename on a local drive.

```powershell
$comparison = Join-Path $root 'Review\Delivery comparison.json'
py -3.11 hidden_hours/compare.py --map $map --preview "$root\Review\Animatic" --viewing "$root\Delivery\Viewing" --master "$root\Delivery\Master" --out $comparison
if ($LASTEXITCODE) {throw 'Inspect the last comparison step and the selected files'}
```

The checker opens one local decoder at a time. It keeps a reduced copy of the viewing pictures in memory, about 353 MiB. It writes one private numerical report. The three movies, camera files, images, soundtracks and audits stay unchanged.

## What to verify

| Check | Evidence | Expected result |
|---|---|---|
| Picture timing | Presentation timestamps and individual packet durations in each encoded file | Every picture 0–2879 appears once in presentation order at 24 fps. |
| Sound timing | Native audio format, stream start and duration, packet boundaries and priming | Stereo 48 kHz begins at zero, with continuous sample times up to the end of the picture. |
| Camera choice | The original map and 17 render receipts per export | Same camera hashes and ranges. The MP4 and ProRes use identical native receipts and finish. |
| Colour and gate | Video stream metadata | Studio range, Rec. 709 primaries and matrix, sRGB transfer and square pixels throughout. 1280 × 536 for review, 3840 × 1608 for both deliveries and 10-bit ProRes 422 HQ for the master. |
| Mix | Three sets of WAV checksums and decoded PCM | All copies of each stem match. All 5,760,000 stereo sample frames in the master match the screening mix. |
| Compressed sound | 960 intervals per channel per MP4, 125 ms each | No sudden loss of one channel. Listen at each `audio` entry's `first_picture` numbers, left then right, alongside the four timing checks in the assembly audits. |
| Edit | Both pictures around all 25 cuts, for each comparison | Inspect any transition marked `review` and confirm the exact cut in the [viewer](WATCH.md). |
| Composition | All 2,880 paired pictures for each comparison | Inspect the largest changes, confirm the expected causes and check fine details at actual size. |

## Read the screening notes

The `clocks` section records the encoded range, primaries, transfer and matrix under `signal`. The MP4 values are `tv`, `bt709`, `iec61966-2-1` and `bt709`. The sRGB transfer matches the AgX images from Blender. Only the ProRes HQ master can omit a range declaration. It must also pass the [native studio-range measurement](ASSEMBLY.md#native-finish) in `prores_range`. Inspect black levels and a bright patch of snow beside the original frame. For sound, account for any skipped encoder samples at the head before counting time. Check the original packet start times independently of waveform alignment.

In the report, `preview` and `master` each compare against the native viewing MP4. Positions count from zero across the film. Add one for the [Blender edit](TIMELINE.md). A transition is flagged when the picture is at least as close to the viewing picture across the edit as it is to the corresponding picture. A quiet match cut can legitimately do this.

For comparison, FFmpeg averages each picture down to 320 × 134 in 8-bit studio range. `Y`, `Cb` and `Cr` measure the mean absolute changes in luma and the two chroma channels. `bias` measures the signed shift, candidate minus viewing copy. `local_Y` tracks the most changed part of the frame on a 20 × 8 grid. Each list gives six peaks separated by at least four pictures. Look closely at moving outlines, dark branches, screen labels and edges of the lettering.

For AAC the comparison ignores padding after the intended last sample. The report lists each channel's largest root-mean-square difference from the reference waveform. The dropout check stops if a channel falls below 1% of its reference level during an interval where the reference is above 0.001 full scale. Check the original files and listen before diagnosing the cause.

These are inspection priorities. They cannot establish that small text reads well, a wing moves naturally or the music feels in sync. Watch the complete movie with sound, look at the [within-shot changes](CONTINUITY.md), and check the flagged regions at native size before releasing the viewing copy.
