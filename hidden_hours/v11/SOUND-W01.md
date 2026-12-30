# Wing air W01 | Windows PCM comparison

**The 28 wing cues match their targets.** The recording and the stronger landing contact remain unchanged. Private listening was unavailable in this session. Perceived balance at landing and departure remains unreviewed.

Ran after [the native check](MOTION-W02.md) in the same clean Windows checkout `54ca8b1b8f818a996c4d10441afae6a8519896fd`, Blender 5.1.2 with FFmpeg n7.1-23-g4ea558152f on PATH. The [sound comparison](SOUND.md) exited 0 in 18.81 s. Minimum available RAM 8470 MiB, minimum free commit 8281 MiB and sampled peak GPU use 1983 MiB. No picture render or external media.

```powershell
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python hidden_hours/v11/wing_audio.py -- --home $homeFilm --name GreatTit01
```

Private folders under `Film/V11/Audio/` are `Impact06/Base`, `Impact06/Plus06` and the new `GreatTit01`. The latter retains three WAVs and timing.json. Use the individual recording and effects stems for editing. Mute the combined track when using both. Log and memory CSV remain under `Film/V11/Tests/`.

## Identity and timing

Verified the preserved MapV2 digest and original and output hashes against the receipt. Each stereo PCM24 file has 5,760,000 sample frames at 48 kHz, exactly 120 seconds. The score WAV matched byte for byte across all three folders. Comparing Base and Plus06 reproduced the [strong contact check](CONTACT.md) with 11,919 changed stereo frames per effects and combined track, 1,364,001 through 1,375,919 inclusive. The common linear gain was 0.85616364. Maximum original air mismatch was 1.19 × 10⁻⁷ full scale.

The first strike remains at edit sample 1,364,000 (picture 682), the second at 1,368,000 (684). The attack begins at zero. The complete 11,920-frame contact interval matched Plus06 exactly in all three outputs. In a 480-based excerpt these cues fall at 404,000 and 408,000 samples.

All seven approach and 21 departure peak indices matched the wrist-derived target indices exactly. The script verified unchanged samples outside the old and new air windows. Those windows contain 366,521 stereo frames. Direct PCM comparison found 366,495 changed frames in each of the effects and combined outputs. The last approach difference is at 1,270,773 and the first departure difference at 5,158,520. The combined track differs from the sum of the quantized stems by at most two PCM24 steps.

## Headroom

| Track | PCM sample peak dBFS | FFmpeg true peak dBTP |
|---|---:|---:|
| Recording | −1.60 | unchanged, not remeasured |
| Effects | −16.016 | −16.0 |
| Screening mix | −1.60 | −1.5 |

Measured stored WAV samples directly and used FFmpeg ebur128 with true peak enabled on both revised files. The combined contact interval peaks at −1.853 dBFS. These results cover PCM only. No listening samples left the workstation.
