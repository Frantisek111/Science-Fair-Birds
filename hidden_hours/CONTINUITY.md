# Screen motion and light between cuts

Use the complete MP4 from [assembly](ASSEMBLY.md) and its adjacent `audit.json` on the owner's Windows PC. Set `$map` to the exact private edit JSON used for this reel and `$root` to the matching [render directory](RENDERING.md). Use the same Python 3.11, NumPy, FFmpeg and ffprobe as assembly. Finish the current render or encode first.

```powershell
$reel = Join-Path $root 'Review\Animatic'
$fresh = Join-Path $root 'Review\ContinuityV1'
py -3.11 hidden_hours/continuity.py --map $map --reel $reel --out $fresh
if ($LASTEXITCODE) {throw 'Check the edit, audit and MP4 before screening'}
Get-Content -LiteralPath (Join-Path $fresh 'continuity.txt')
```

After the 4K viewing export, repeat with `Delivery\Viewing` and a new `Delivery\ContinuityV1` folder. Choose a fresh name on every revision. Keep both inputs and the report on local private storage outside the checkout. The tool reads the source files in place and writes only a new text report. It excludes excerpts and the separate ProRes master.

## Find the picture

Read the four ranked lists, then [play the film](WATCH.md) with interpolation off. Start with the highest scores and inspect the strongest example in each other camera segment. Loop about half a second on either side at 24 fps. Step through the source pictures where a change looks wrong. Compare the clean PNG with the MP4 at full size before changing an animation or a light.

All positions and camera parts start at zero. **Local** is the offset from the beginning of the shot, even after an internal cut. Add one for that shot's Blender frame. **Global** is the full movie offset and six-digit PNG number. Reported ranges include both ends. Action cues in the summary are local.

| List | What the score measures | What to check |
|---|---|---|
| Brightness reversal | At a peak or dip, the smaller of the two changes in mean grey | A one-picture light pulse. The feeder capture in 07 has no flash. |
| Picture return | The smaller step into and out of the centre picture, less the difference between its neighbours | An odd pose, misplaced image or briefly missing object. A fast wing crossing can also return to a similar view. |
| Movement jump | The arriving picture's change above the median of up to six other steps on each side | A skipped pose or a shift in framing. Check the planned tap, key press and camera acceleration. |
| Repeated run | Number of consecutive pictures whose adjacent changes stay below 0.005, as in the assembly audit | A possible freeze. Inspect both ends. The capture pose and final title can legitimately hold. |

These are viewing priorities. A quiet take can lead its own segment with a tiny score. Each step is the mean absolute pixel difference between two 160 × 67 area-averaged grey images in 8-bit levels. A light change can produce a large step even in a static view. Grain or a moving background can conceal a held pose. Small feather, colour and lettering errors still need native inspection.

## Check coverage

The checker matches the map hash, full board, render receipts, mix clock and MP4 format. It checks every video packet's presentation time against the selected duration, then runs one video-only decode through a pipe. A missing, extra or partial picture stops the review. Only the current picture and two previous grey images are needed for comparisons.

Each shot start and internal camera cut begins a new segment. A segment of length `n` has `n − 1` adjacent pairs and `max(0, n − 2)` centred triples. Action cues do not reset comparisons. In [MapV1](EDIT-CHECK.md), the recovery in 05 begins at local 101, global 676. Omit the pair 675–676 and triples centred at 675 and 676. Keep 674–675 and 676–677. Inspect actual cuts separately in playback.

For that 110-second map, expect 2,640 pictures, 26 segments, 2,614 pairs and 2,588 triples. A 120-second edit at 24 fps has 2,880 pictures. Its segment boundaries follow its own map. Confirm the printed totals and check the first and last segment against the selected edit before reporting results.
