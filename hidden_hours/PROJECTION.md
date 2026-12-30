# A smaller copy for the science fair

Play **The Hidden Hours - 1920.mp4** from **Delivery → Projector** on a computer that struggles with the native viewing copy. Choose **Fit** in the player and leave the picture centred. On a 16:9 screen the extra space belongs above and below the film. Filling the whole screen would crop the wings and some letters. The movie lasts two minutes. Check the first grip at 28.417 seconds, the phone tap at 50.583 seconds and the chart just before the return outdoors at 98.875 seconds.

The picture comes from the finished ProRes master with its shutter blur, colour and grain. The new image is 1920 × 804, half of each native dimension. The H.264 encoder uses a 16 Mb/s video rate limit with a 24 Mb buffer. Sound is copied directly from the native viewing MP4. The attribution remains in the file. Keep the [credit and screening notes](CREDITS.md) with the film. All research displays use demonstration data.

## Rebuild on Windows

First complete [assembly](ASSEMBLY.md) and [compare the two native files with the preview](COMPARE.md). Use the same Windows Python 3.11, FFmpeg and ffprobe. Choose a new folder under the existing private **Delivery** directory, on a fixed drive without links or redirects. Set `$root` to the absolute path of the chosen film version and `$map` to the MapV2 edit file as in [the rendering guide](RENDERING.md).

```powershell
$projection = Join-Path $root 'Delivery\Projector'
py -3.11 hidden_hours/projection.py --map $map --viewing "$root\Delivery\Viewing" --master "$root\Delivery\Master" --out $projection
if ($LASTEXITCODE) {throw 'Inspect the projection checks and prior destination'}
Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $projection 'The Hidden Hours - 1920.mp4')
```

Compare the hash with **projection.json** in the same folder. Check both `source_movies` digests against the native movie checksums. The script checks the camera receipts, 2,880 presentation times, four sound positions, each AAC packet's time, duration and payload, the decoded stereo samples and the embedded robin credit.

The script compares all 2,880 frames against the master at 320 × 134, including both sides of each cut. The report lists picture numbers from zero. Add one for the [Blender edit](TIMELINE.md). Inspect the largest differences in `against_master.measures`, any flagged transitions, any near-black pictures or repeats and all 30 line changes at normal speed. Check actual playback with audio enabled on the intended display.

The script stages its new files beside the chosen destination. An existing folder, an output inside either native delivery or a conflicting camera receipt must stop the run. Preserve the originals, including both audit files and the viewing mix. The projection copy has its own report and never serves as a source of native pictures.
