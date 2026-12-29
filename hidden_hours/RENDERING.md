# Rendering the review and the final cut

Run one foreground command on the owner's Windows workstation, with the working copy that supplied the selected shots. The camera files and rendered images stay in the private film directory. The script starts one Blender instance at a time in shot order. It never uses the CPU as a fallback. It closes the current process before opening another and stops on a failed camera.

## Review

Open [CAMERAS.md](CAMERAS.md) for the private folder layout and build procedure. Complete the camera checks first. Set `$root` to the version that has all 17 chosen files in its Shots folder, `$blender` to Blender.exe, `$map` to [MapV2](SCORE.md)'s edit.json and `$music` to the original recording. Include the approved FFmpeg and ffprobe directory in the PowerShell process path. The full plan should count 2,880 pictures.

```powershell
$common = @('--blender',$blender,'--map',$map,'--shots',"$root\Shots")
$preview = @('--out',"$root\Frames\Review",'--stage','animatic','--width','1280','--samples','6')
py -3.11 hidden_hours/roll.py @common @preview --plan
if ($LASTEXITCODE) {throw 'Review the camera selection'}
py -3.11 hidden_hours/roll.py @common @preview
if ($LASTEXITCODE) {throw 'Check the current camera log before resuming'}
py -3.11 hidden_hours/assemble.py --map $map --music $music --shots "$root\Shots" --frames "$root\Frames\Review" --out "$root\Review\Animatic"
if ($LASTEXITCODE) {throw 'Check the review frames and sound'}
```

The review is one third of the width and height of delivery. Use the actual voices and the finished camera moves. This pass omits subframe motion blur and runs at a smaller sample limit. Judge shutter, surface noise and fine type on representative full-size frames. Watch the entire review movie before selecting the production settings. See [WATCH.md](WATCH.md) for the local playback workflow. The viewer, all local recording data and the media stay on Windows.

## Final images

Proceed only after reviewing the complete movie and representative high-resolution frames. The review audit verifies that the whole edit was encoded and decoded. It cannot certify the artistic decisions. The following cap is an example. Use the values selected from the actual stills and review timings. The adaptive sampler may finish quiet areas before the cap.

Every master plan and run requires the full animatic audit for this edit map. Before offering a plan or opening Blender, the script checks each selected camera's ID, first global picture, frame count and SHA-256 hashes of its `.blend`, `render.py` and `edit.py` against the reviewed receipts. A mismatch stops the entire selection. Restore the reviewed files or refresh the affected review images, assemble the complete animatic again and review it before proceeding.

```powershell
$final = @('--out',"$root\Frames\Final",'--stage','master','--samples','24','--review',"$root\Review\Animatic\audit.json")
py -3.11 hidden_hours/roll.py @common @final --plan
if ($LASTEXITCODE) {throw 'Check the approved review and master selection'}
py -3.11 hidden_hours/roll.py @common @final
if ($LASTEXITCODE) {throw 'Inspect the last camera and its log'}
```

Use `--ids 06 07` to process just those chapters. Omit it for all 17. To set a different maximum on a chosen camera add `--quality 05=32 06=32` when those two are in the selection. Resume with the same quality settings. Native pictures are 3840 × 1608 RGB16, with OptiX, AgX, denoising and the shot-specific shutter. See [ASSEMBLY.md](ASSEMBLY.md) for the separate MP4 and ProRes encodes and [TIMELINE.md](TIMELINE.md) for the independent, editable Blender timeline.

**Windows check without rendering.** With a fresh output path, add `--ids 06 07 --quality 07=32 --plan` to the master command. Expect both cameras and the new sample cap for 07. Keep the original audit unchanged. In one private copy, alter only `recipes["07"]["source"]`. In another, increase only `recipes["07"]["first"]` by one. Point `--review` at each copy in turn and repeat with `--plan`. Both should stop before printing a plan and name 07 and the changed field.

## If a render stops

1. Check that the previous Blender process has ended. A lost connection to a terminal can leave a healthy render running. Inspect the timestamps under the private frame folder before starting another process.
2. Read the last camera log in `Logs`. Each command has a fresh timestamped folder. After a successful camera, `completed.jsonl` records the size in bytes, new and total picture counts, elapsed seconds, free disk space and a provisional time estimate for the remaining work. Scene cost varies. A short shot's estimate is especially uncertain.
3. Use the same command with `--plan` to inspect existing receipts and intact PNG envelopes. The script compares the exact Blender file, edit and renderer signatures, shot number, first global picture, count, gate, depth and sample cap. The Blender renderer checks its version and OptiX device for a partially complete run.
4. Resume the same command after resolving the underlying issue. Ignore `in-progress.png` when counting complete pictures. A fresh render writes that temporary image and replaces the numbered destination only when the image is complete. A changed shot or different quality needs a fresh directory. Preserve the earlier files. FFmpeg verifies the compressed pixels when it decodes every frame during assembly.
