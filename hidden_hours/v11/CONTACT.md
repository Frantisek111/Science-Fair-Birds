# Landing sound and picture clock

**Use +6 dB on the two pad strikes and rail resonance for the next proof.** Both tested formats retained 1.5 dB of true-peak headroom. The isolated impact gained 6 dB while the complete mix gained just 0.06 dB RMS in the first 125 ms. Check the balance by ear with the new picture before choosing the final level.

## Scope

Verified the clean isolated Windows Science-Fair-Birds checkout on `indy/video/frantisek111` at `9961b5c409c1c874eb32310c2c9c06fed6a7fc48`. Used indy-team-rules, indy-vault and verify-and-stop. The author-game-foley skill was unavailable on this workstation. I used the existing [assembly procedure](../ASSEMBLY.md) and original effects implementation. No new sounds, movie assembly, renders or changes to earlier versions.

The private comparison lives in `Film/V11/Audio/Impact06`. The two stem folders are `Base` and `Plus06`. The latter also contains the audio-only `test.m4a`. The source digest remained unchanged. The MapV2 hash matched the previous review audit. The assembly help exposed both effects controls. I called `mix.stems` for the whole board with effects level 1 and landing trims 0 and +6 dB.

## Isolation and levels

The three baseline WAVs matched their V10 counterparts byte for byte. The score WAV also matched across both trials. The common linear gain stayed at 0.85616364. The approved recording starts at source sample frame 800. The edit has 5,760,000 stereo sample frames.

The near pad and rail start at edit sample 1,364,000. The far pad follows 4,000 samples later (83.33 ms). In both effects and combined PCM24, 11,919 stereo sample frames differed, from 1,364,001 through 1,375,919 inclusive. The attack starts at zero. All bytes outside [1,364,000, 1,375,920) matched. Subtracting the expected gain change for the three panned components left a maximum absolute residual below 0.000000121 of full scale across both comparisons.

Stereo RMS and sample peaks below use the first 6,000 sample frames from contact, in dBFS. The impact row measures just the three contact components.

| Signal | Base RMS | +6 RMS | Base peak | +6 peak |
|---|---:|---:|---:|---:|
| Impact | −35.82 | −29.82 | −22.05 | −16.05 |
| Song | −9.86 | −9.86 | −3.33 | −3.33 |
| All effects | −35.72 | −29.79 | −21.98 | −16.02 |
| Combined | −9.82 | −9.76 | −3.36 | −3.06 |

The impact moved from 25.97 to 19.97 dB below the song by RMS. Full-program combined sample peaks remained −1.60 dBFS. Muted effects with +6 dB and a +12.01 dB request both raised the expected validation error.

## Decoded checks

Both +6 versions decoded to 120.000 seconds, 48 kHz stereo, exactly 5,760,000 sample frames. FFmpeg measured true peaks using EBU R128. The AAC target was 320 kb/s and FFprobe reported 316,812 b/s.

| File | Sample peak dBFS | True peak dBTP | Minimum correlation |
|---|---:|---:|---:|
| PCM24 WAV | −1.60 | −1.5 | 1.000000 |
| AAC in M4A | −1.57 | −1.5 | 0.999835 |

Both files returned zero sample offsets at 15.6, 46.8, 75.6 and 102 seconds against the intended mix. The byte comparison applies to PCM only. Recheck the final encode after picture assembly.

## Stage clock

Loaded MapV2 with `edit.read`. The feet study centred on picture 683 returned exactly 682, 683 and 684 inclusive. Contact was 682, the phone tap 1214 and Enter 1382. Changing the source start to 801 in memory raised the expected MapV2 error. No camera scene was created.
