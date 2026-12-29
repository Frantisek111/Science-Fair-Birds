# Shots 04 and 05 screening audio

The Windows check used revision `c277f253f6294390916b9a0ff4f9cd937b057c3e`, the approved recording and [MapV1](TIMING.md). The 287 pictures start at global picture 434. At 2,000 sample frames per picture, the source range is [936,800, 1,510,800) after resampling to 48 kHz. The continuous excerpt runs 11.958333 seconds.

## Stem integrity

FFprobe and a fresh decode confirmed stereo PCM24 at 48 kHz and 574,000 sample frames per channel for all three WAVs. Peak and RMS below are sample measurements over both channels, in dBFS.

| Signal | Peak | RMS |
|---|---:|---:|
| Recording | −1.6000 | −14.2252 |
| Effects | −21.7937 | −50.7503 |
| Screening mix | −1.6037 | −14.2243 |

The recording trim was −2.6 dB, effects level 1.0 and common gain 0.8661892 (−1.2477 dB). The outside fades span 2,640 and 6,720 samples. The mix endpoints were zero. Adding the two decoded stems matched the decoded mix within one PCM24 step (1.193 × 10⁻⁷ full scale). The saved mix differed from its in-memory reference by at most 1.190 × 10⁻⁷.

The near pad is scheduled at local sample 428,000, global picture 648. Muting only this knock while preserving the random sequence changed samples 428,001 through 435,919. The attack envelope starts at zero, so the first nonzero difference is one sample after the cue. A second calculation of both stems including their fades matched each WAV within one PCM24 step. The far pad follows at 432,000 and the claw grip at 436,000.

## AAC alignment

The 256 kb/s AAC encode of the screening WAV decoded to 574,464 stereo sample frames. Its 464 extra samples fit within one AAC packet. Decoded sample peak was −1.7509 dBFS. The four 8,192-sample comparisons in `assemble.timing_error` passed against the original floating-point mix.

| Local sample | Shift in samples | Correlation |
|---:|---:|---:|
| 74,620 | 0 | 0.999378 |
| 223,860 | 0 | 0.999416 |
| 361,620 | 0 | 0.999433 |
| 487,900 | 0 | 0.998618 |

This checks audio conversion only. Repeat the timing check on the multiplexed film after picture assembly.

## Unresolved passages

A second offline pass ran 36 shifted windows in 67 seconds, prioritizing 84–118 seconds and checking earlier gaps. The cached English base model received three views of the original audio, using the mid channel, a side-attenuated spectral filter and a slightly left-weighted channel blend. No prompt or previous text was supplied.

Candidates required the [existing consensus checks](VOICE.md), a median score of at least 0.88, agreement across all three views and one earlier pass, and clearance of at least 40 ms from the approved rows. These are repeated observations from one model. **Zero new rows qualified.** The private candidate list is empty. All nine input hashes matched before and after the checks, including the original recording and the VoiceV1 and MapV1 files. No timing changes were made.
