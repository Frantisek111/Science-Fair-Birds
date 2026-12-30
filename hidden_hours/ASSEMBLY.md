# Screening a private reel

The [owner's song edit](SCORE.md) lasts **2,880 frames**, exactly two minutes. Its first pad touches at global offset 682, exactly 1,364,000 sample frames into the movie. The original source includes an extra 800 samples before the in-point. Both the review and final mixes should have 5,760,000 stereo sample frames.

The [earlier launch and contact proof](TIMING.md) lasts **287 frames**, or about 11.96 seconds. Its first frame is global offset 434 in MapV1. The first pad touches at proof offset 214, exactly 428,000 sample frames into that clip.

## What goes into the mix

| Action | Emitter and material | Listening position |
|---|---|---|
| Launch | A flexing twig and a small slide of rime | Just off the branch |
| Stroke | Air displaced on the downstrokes of the supplied Eurasian robin | Tracking alongside the bird |
| Grip | A pad against hollow bamboo, then another pad two frames later | Close to the near foot |
| Snow | Scattered chips with short, irregular decays | Along the rail |
| Feeding | A beak tap and two sunflower hulls | Near the tray |
| Notification | A handset vibrating against the wood | At the desk |
| Entry | A key reaching the end of its travel and returning on its spring | Just above the keys |

These are original effects made from filtered noise, brief resonances and timed envelopes. The actual song remains at normal speed. The tool decodes the first audio stream to 48 kHz stereo, trims by sample number, leaves headroom and fades only the outer edges of the excerpt. It writes the score, effects and combined mix as separate 24-bit PCM WAV files, all with the same duration. The level control affects only the effects. Use `--foley 0` for a score-only comparison. Do not mix the combined track with either of its stems.

### Adjust the two contacts

Use `--impact-db 6` for a stronger first trial. It increases the two pad strikes and the short bamboo resonance by 6 dB each. The 83.3 ms gap between the feet, their stereo positions, the snow, claw movement and all other sounds stay in place. The original music and the air under the contact keep their former gain. The increase applies to the contact components alone. The total soundtrack will change by less.

On the full MapV2 clock, the affected interval starts at sample frame 1,364,000 and ends immediately before 1,375,920. Check the original and revised **Waterfalls.wav** hashes for equality. Compare the effects and mix as PCM outside this window. AAC can change neighbouring decoded samples. The audit records the trim under `sound.impact_db` and the local half-open interval under `sound.impact_samples`. A shorter edit uses its own in-point.

The default trim of zero reproduces the earlier balance. Keep `--foley` at 1 for this comparison. With camera 05 included and effects enabled, the impact control accepts −12 to +12 dB. If an increase would exceed the original sample ceiling, reduce the trim. Always check true peaks again after encoding. Use the same chosen setting for every export being compared, including the two packed stems in the editable cut.

## Run on the Windows PC

Use the isolated checkout and the same PowerShell variables as [PROOF.md](PROOF.md). Keep FFmpeg and ffprobe available in this process. Set `$pass` to the actual version with approved private Blender projects and finished frames.

```powershell
py -3.11 hidden_hours/assemble.py --map $editMap --music $music --shots "$pass\Shots" --frames "$pass\Frames" --ids 04 05 --out "$pass\Screening"
if ($LASTEXITCODE) { throw 'Check the pictures, encoder and sound sync' }
Start-Process -FilePath "$pass\Screening\Approach.mp4"
```

Omit `--ids 04 05` for all 17 projects. Supply `--shots` pointing to the matching directory of numbered Blender projects and `--frames` to the parent of the numbered image folders. Use a fresh private destination each time. The frame volume needs to support NTFS hard links. Temporary links let FFmpeg see a continuous series of PNGs without copying the entire sequence. The original image names and bytes remain in place.

## Native finish

The measured V8 PNGs use full-range RGB with Rec. 709 primaries and the sRGB transfer curve. The camera has already applied AgX. Convert the range and matrix for video and keep the original transfer so that the shadows match the review. The [FFmpeg setparams filter](https://ffmpeg.org/ffmpeg-filters.html#setparams) marks the output frames after conversion. The [Blender display guide](https://docs.blender.org/manual/en/latest/render/color_management/displays_views.html) explains the display transform. The delivery probe must read back `tv`, `bt709`, `iec61966-2-1`, `bt709` for range, primaries, transfer and matrix on the MP4.

The QuickTime master uses the same encoding. [FFmpeg 7.1's MOV writer](https://ffmpeg.org/doxygen/7.1/movenc_8c_source.html#l02453) stores the three colour identifiers in `nclc`. Its separate full-range bit belongs to `nclx`. FFprobe can therefore return `unknown` for the range of this ProRes HQ file. Verify the three identifiers and the decoded samples independently.

The test compares every 37th luma sample of the first native movie image with the same RGB location in the original PNG. It derives [Rec. 709 luma](https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.709-6-201506-I%21%21PDF-E.pdf) and predicts both [studio-range 10-bit codes](https://developer.apple.com/library/archive/technotes/tn2162/_index.html) from 64 to 940 and full-range codes from 0 to 1023. It uses at least 1,000 samples where the predictions differ by 24 or more. The production tolerance allows for film grain and compression. Mean absolute error against studio levels must stay below 12 codes and 40% of the full-range error. Inspect `prores_range` in the master audit and check shadow and snow detail on a calibrated display.

Review the all-shot animatic and native stills first. Use the clean 3840 × 1608 RGB16 feeder photo for a short technical check in a private Windows folder. This checks both delivery codecs with 32 repeated frames and a quiet, filtered nonmusical test signal. Its temporary files are removed when the check ends. Use a Windows account that can create a temporary folder beside the image.

```powershell
py -3.11 hidden_hours/finish.py --still $photo
if ($LASTEXITCODE) {throw 'Inspect the grain, matrix, codec or clock check'}
```

The original plates already have the Cycles denoise and AgX look. The delivery conversion runs through 10-bit 4:2:2 with an explicit Rec. 709 matrix. The [FFmpeg blend](https://ffmpeg.org/ffmpeg-filters.html#blend) uses a separate, moving, seeded [noise source](https://ffmpeg.org/ffmpeg-filters.html#noise). Only luminance receives grain. The check compares a 448 × 256 native crop over eight pictures with the same crop before grain, reporting the bias, spread and change in 8-bit-equivalent levels. Both chroma planes should be identical. No grain is applied to review images or the Blender timeline's PNGs. The default 0.096 blend opacity can be reduced or turned off with `--grain 0`. Use the same setting for the two final encodes.

After review, use the matching `$root`, `$map` and `$music` from [RENDERING.md](RENDERING.md). Use a new destination for each deliverable.

```powershell
$source = @('--map',$map,'--music',$music,'--shots',"$root\Shots",'--frames',"$root\Frames\Final")
py -3.11 hidden_hours/assemble.py @source --out "$root\Delivery\Viewing"
if ($LASTEXITCODE) {throw 'Check the MP4 export'}
py -3.11 hidden_hours/assemble.py @source --master --out "$root\Delivery\Master"
if ($LASTEXITCODE) {throw 'Check the ProRes export'}
```

The first folder has `The Hidden Hours.mp4`, a 4:2:0 H.264 file with AAC audio. The second has `The Hidden Hours.mov`, a 10-bit ProRes 422 HQ stream with uncompressed 24-bit stereo. Each has an independent audit and its own copy of the exact source mix.

## Inspection

The program compares project hashes to the render receipts, checks each PNG header and end marker, encodes the reel and decodes every picture of the export. It checks the number of pictures, duration, frame rate, sound channels, video format and alignment against the intended mix at four points. Timing checks operate on decoded samples, including encoder priming. A private `audit.json` lists the main picture changes, near-black images, possible holds and sound cues. These are review points. Look for an intended camera change or still subject before diagnosing a fault.

Watch the export once at full speed with sound. Check that the wing strokes widen with the slowing bird and the near claw lands with the musical accent. Then step through the macro transition, including the frame before and after the edit, and inspect all words against the foreground. Listen separately to the two WAV stems and compare with the combined mix. Keep the entire folder on the review computer.

Run the [three-film comparison](COMPARE.md) to check packet timing and match the actual decoded frames of the viewing copy, preview and master.
