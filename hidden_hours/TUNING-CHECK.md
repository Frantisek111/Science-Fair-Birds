# Landing edit · Windows verification

The [direct sequencer workflow](EDITING.md) preserved the impact timing and the edited balance. **For an exact endpoint use the separate WAV correction below.** The direct AAC export ran 544 samples past the last picture.

I checked the clean Windows Science-Fair-Birds worktree on `indy/video/frantisek111` at `282625bf3451a1cf40eb9b801def9bd85f358f4f` on 30 December 2026. I used the Indy team and vault skills, cinematic-film and verify-and-stop. Jobs ran individually. All paths start in the private `Videos/The Hidden Hours/Film/V8` folder. All new projects, exports, credit and test scripts are in `Review/Tuning126`. Free space on C was 106,404,298,752 bytes before the test and 106,265,198,592 after playback.

## What to do in Blender 5.1.2

1. Open `Edit/The Hidden Hours.blend`. Use **File → Save As** in a new folder with relative paths remapped. I used Blender background factory startup with `--disable-autoexec --python-exit-code 1` and `bpy.ops.wm.save_as_mainfile` with `copy=True, relative_remap=True` to make `Working.blend`.
2. Reopen that copy. All 26 image strips on channel 3 resolved by relative paths to the 2,880 original numbered PNGs under `Frames/Final`. Both packed sounds matched the viewing WAV hashes. In the sequencer sidebar change the effects strip on channel 2 from 1.0 to 0.5. Leave channel 1 at 1.0. I saved this change as `Half effects.blend` before changing any output settings. Reopening it confirmed both gains, the 1–2880 range and the impact marker at 683.
3. Set start **635**, end **731**, sequencer enabled, Standard view, 3840 × 1608 at 100%, 24 fps with base 1. Use a fresh output prefix. I used `Landing-` with extensions enabled. In Output Properties change the media type from Image to Video. I set `render.image_settings.media_type='VIDEO'` and `file_format='FFMPEG'`. Under Encoding use MPEG-4, H.264 and High quality. The installed `render.ffmpeg` settings were `format='MPEG4'`, `codec='H264'`, `constant_rate_factor='HIGH'`, `audio_codec='AAC'`, `audio_channels='STEREO'`, `audio_mixrate=48000` and `audio_bitrate=192`.
4. Use **Render → Render Animation**. I used `bpy.ops.render.render(animation=True)` and restored frames 1–2880 afterwards. The saved half-volume project retains its original PNG output setup. The adjacent `Credit.txt` contains the title, author and original robin attribution checked against the reopened project.

## Picture and impact

`Landing-0635-0731.mp4` is 5,483,844 bytes, SHA-256 `bc8865ddfd0f7269781338a633516b20a59a6563cdf77aa587dd869b42106d4b`. FFprobe reported H.264 High yuv420p TV range, BT.709 matrix, transfer and primaries. This short export has different transfer metadata from the finished viewing file. It bypasses the production grain pass. Keep it for checking edits.

All 97 pictures decoded. Presentation times started at zero and advanced by 512 ticks of a 1/12288 s clock. The table compares decoded RGB with the original PNGs at 640 × 268 using area reduction. In each case the intended frame gave the smallest error among all 97 candidates.

| Test picture | Blender frame | Native picture | Mean absolute channel error out of 255 | 99th percentile |
| ---: | ---: | --- | ---: | ---: |
| 0 | 635 | 05/000634.png | 2.449 | 5 |
| 48 | 683 | 05/000682.png | 2.441 | 6 |
| 96 | 731 | 05/000730.png | 2.470 | 9 |

The reference is the packed score plus 0.5 times the packed effects on the film sample interval [1268000, 1462000). Near-pad contact at global sample 1364000 lands at excerpt sample 96000, picture 48, exactly 2 s. The direct AAC and corrected AAC both peaked at zero sample lag independently on left and right in a ±3,000-sample search. I checked the interior [4000, 190000), the opening [4000, 28000), contact [90000, 112000) and ending [164000, 190000). Interior correlations were 0.996264 and 0.995928 for direct AAC, 0.998422 and 0.998226 after correction. Lag resolution is one sample, about 20.8 µs. Lossy AAC alone is a poor measure of the quieter effects gain.

## Exact-duration correction

The direct file has 4.041667 s of picture and 4.053000 s of 48 kHz stereo AAC LC. Its declared 194,544 audio samples include an extra 11.333 ms of signal at the end. Leave the start alone.

Reopen `Half effects.blend`, set the same 635–731 range and use **Render → Render Audio** to create a fresh WAV. The tested Blender call was `bpy.ops.sound.mixdown(filepath=path, container='WAV', codec='PCM', format='S24', channels='STEREO', mixrate=48000, accuracy=256)`. This produced 194,208 sample frames. Its first 194,000 matched the requested mix to a maximum absolute error of 5.97 × 10⁻⁸. Fitted gains were 1.000000 and 0.500000 on each channel. Subtracting the score located the effects waveform at zero lag through the 7,920-sample near-pad cue.

From the isolated test directory, trim the WAV by sample count and reuse the encoded video. Choose an unused filename.

```powershell
ffmpeg -v error -xerror -nostdin -n -i "Landing-0635-0731.mp4" -i "Landing.wav" -map 0:v:0 -map 1:a:0 -c:v copy -af "atrim=end_sample=194000,asetpts=PTS-STARTPTS" -ar 48000 -ac 2 -c:a aac -b:a 256k -movie_timescale 48000 -movflags +faststart "Timed.mp4"
```

`Timed.mp4` is 5,518,162 bytes, SHA-256 `abc392d993bfae4317bb8950cb897d7a70548b909ee4c871a805a846c5e65e7b`. Both tracks start at zero and last **4.041667 s**. All 97 video packet hashes, timestamps and durations matched the direct export. The 191 AAC packets include 1,024 skipped priming samples. The last starts at 193536 and lasts 464 samples, closing at 194000. **Raw decoding still returned 194,560 samples per channel for both MP4s.** The extra 560 are outside the corrected presentation interval. For PCM comparisons trim decoded output to 194,000. Both files played to exit 0 in FFplay. I measured signal timing without subjective listening.

## Landing reference for a separate revision

I opened the unchanged `Shots/05.blend` in factory mode. Coordinates are native 3840 × 1608 pixels from top left, rounded to the nearest pixel. The near cushion is the one with smaller camera depth. I projected its object origin and the mean of evaluated tarsus edge intersections with the cushion mesh. The rim estimate includes the hidden side. Its projected centre differs from the buried rig pivot.

| 05 offset | Global picture | Pad | Shank rim | Buried pivot |
| ---: | ---: | --- | --- | --- |
| 73 | 682 | 2323, 772 | 2316, 718 | 2324, 765 |
| 79 | 688 | 2332, 757 | 2332, 703 | 2332, 750 |
| 100 | 709 | 2361, 756 | 2352, 697 | 2361, 748 |

## Originals before and after

| Unchanged file | SHA-256 |
| --- | --- |
| Edit/The Hidden Hours.blend | `67bce0c49788189bf8cfe34e03781982b1278f75bab8d0d5678121aadfa75c1e` |
| Edit/Review.blend | `b4dd8b785dc7bb35f17388b7c81ed4b8fa63330589920df10c3b154a44a782b6` |
| Delivery/Viewing/The Hidden Hours.mp4 | `a0658013f1a8e3c03912b2f7c928f0979046c66ffb125e388b1625f549a0e0bc` |
