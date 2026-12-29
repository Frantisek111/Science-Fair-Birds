# Screening a private reel

The launch and contact proof lasts **287 frames**, or about 11.96 seconds. Its first frame is global offset 434. The first pad touches at proof offset 214, exactly 428,000 sample frames into the clip. This uses the [selected clock](TIMING.md). Recut versions follow their own edit map.

## What goes into the mix

| Action | Emitter and material | Listening position |
|---|---|---|
| Launch | A flexing twig and a small slide of rime | Just off the branch |
| Stroke | Air displaced by successive dips of the great tit's shoulder | Tracking alongside the bird |
| Grip | A pad against hollow bamboo, then another pad two frames later | Close to the near foot |
| Snow | Scattered chips with short, irregular decays | Along the rail |
| Feeding | A beak tap and two sunflower hulls | Near the tray |
| Notification | A handset vibrating against the wood | At the desk |
| Entry | A key reaching the end of its travel and returning on its spring | Just above the keys |

These are original effects made from filtered noise, brief resonances and timed envelopes. The actual song remains at normal speed. The tool decodes the first audio stream to 48 kHz stereo, trims by sample number, leaves headroom and fades only the outer edges of the excerpt. It writes the score, effects and combined mix as separate 24-bit PCM WAV files, all with the same duration. The level control affects only the effects. Use `--foley 0` for a score-only comparison. Do not mix the combined track with either of its stems.

## Run on the Windows PC

Use the isolated checkout and the same PowerShell variables as [PROOF.md](PROOF.md). Keep FFmpeg and ffprobe available in this process. Set `$pass` to the actual version with approved private Blender projects and finished frames.

```powershell
py -3.11 hidden_hours/assemble.py --map $editMap --music $music --shots "$pass\Shots" --frames "$pass\Frames" --ids 04 05 --out "$pass\Screening"
if ($LASTEXITCODE) { throw 'Check the pictures, encoder and sound sync' }
Start-Process -FilePath "$pass\Screening\Approach.mp4"
```

Omit `--ids 04 05` for all 17 projects. Supply `--shots` pointing to the matching directory of numbered Blender projects and `--frames` to the parent of the numbered image folders. Use a fresh private destination each time. The frame volume needs to support NTFS hard links. Temporary links let FFmpeg see a continuous series of PNGs without copying the entire sequence. The original image names and bytes remain in place.

Review the all-shot animatic and native stills first. After approval of the picture sequence, the same command with production folders creates `The Hidden Hours.mp4`. Add `--master` and use another destination for `The Hidden Hours.mov`. The latter requires 3840 × 1608 16-bit source pictures and exports a 10-bit ProRes 422 HQ stream with uncompressed 24-bit stereo.

## Inspection

The program compares project hashes to the render receipts, checks each PNG header and end marker, encodes the reel and decodes every picture of the export. It checks the number of pictures, duration, frame rate, sound channels, video format and alignment against the intended mix at four points. Timing checks operate on decoded samples, including encoder priming. A private `audit.json` lists the main picture changes, near-black images, possible holds and sound cues. These are review points. Look for an intended camera change or still subject before diagnosing a fault.

Watch the export once at full speed with sound. Check that the wing strokes widen with the slowing bird and the near claw lands with the musical accent. Then step through the macro transition, including the frame before and after the edit, and inspect all words against the foreground. Listen separately to the two WAV stems and compare with the combined mix. Keep the entire folder on the review computer.
