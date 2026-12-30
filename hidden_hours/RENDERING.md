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

For V8, the [complete preview](ANIMATIC-REVIEW.md), [native stills](NATIVE-CHECK.md) and [moving lens tests](CODEC-CHECK.md) were checked before the [full run](MASTER-FRAMES.md). Repeat that review for a new edit. Inspect wing clearance, foot contact, moving reflections and lettering alongside the encode and decode checks.

The Windows machine rendered 2,862 new images and reused 18 verified test images. The 2,880 RGB16 PNGs at 3840 × 1608 total 57,227,742,224 bytes. The queue took 7 h 11 min 13 s on the RTX 4060 Laptop GPU. Allow additional space and time for the master, viewing copy and checks. The adaptive threshold is 0.035. Cycles can finish quiet areas before reaching these limits.

| Cameras | Maximum samples |
|---|---:|
| 01, 08, 09, 10b, 10d, 10f, 12 | 48 |
| 02, 03, 04, 05, 06, 10a, 10c, 10e | 64 |
| 07, including the moving lens reflection | 384 |
| 11, hourly chart | 32 |

Every master plan and run requires the full animatic audit for this edit map. Before offering a plan or opening Blender, the script checks each selected camera's ID, first global picture, frame count and SHA-256 hashes of its `.blend`, `render.py` and `edit.py` against the reviewed receipts. A mismatch stops the entire selection. Restore the reviewed files or refresh the affected review images, assemble the complete animatic again and review it before proceeding.

### Inspect the selected version

Set `$root` to the absolute path of **Film → V8**, `$map` to **Private → MapV2 → edit.json** and `$blender` to the verified Blender executable. Run from the matching source folder. The following plan only reads the selection. Expect 17 cameras, 2,880 pictures and zero remaining on the finished V8 selection. Its numbered files start at `Frames\Final\01\000000.png` and finish at `Frames\Final\12\002879.png`.

```powershell
$common = @('--blender',$blender,'--map',$map,'--shots',"$root\Shots")
$final = @('--out',"$root\Frames\Final",'--stage','master','--samples','48','--review',"$root\Review\Animatic\audit.json")
$caps = @('--quality','02=64','03=64','04=64','05=64','06=64','07=384','10a=64','10c=64','10e=64','11=32')
py -3.11 hidden_hours/roll.py @common @final @caps --plan
if ($LASTEXITCODE) {throw 'Check the approved review and master selection'}
```

### Start a new version or resume an interrupted one

Keep the finished V8 tree intact. For a new version, set `$root` to the new reviewed version, update `$map` if needed and run the entire planning block above again. An empty destination should report 2,880 pictures remaining. For a partial run, first verify that the previous process has stopped. Use the same selection and settings to resume. When the plan matches the work left, run the following command.

```powershell
py -3.11 hidden_hours/roll.py @common @final @caps
if ($LASTEXITCODE) {throw 'Inspect the last camera and its log'}
```

For just the feeding and capture chapters, include only their two caps. A quality entry for a camera outside `--ids` stops the command. The pair contains 339 pictures. Remove `--plan` only to start or resume an incomplete pair with the selected settings.

```powershell
py -3.11 hidden_hours/roll.py @common @final --ids '06' '07' --quality '06=64' '07=384' --plan
if ($LASTEXITCODE) {throw 'Check the feeding and capture cameras'}
```

Native pictures use OptiX, AgX, denoising and the shot-specific shutter. See [assembly](ASSEMBLY.md) for the separate MP4 and ProRes encodes, [timeline](TIMELINE.md) for the editable Blender sequence and [projection](PROJECTION.md) for an extra half-size copy.

**Check the camera guard without rendering.** Use the two-camera plan above. Keep the original audit unchanged. In one private copy, alter only `recipes["07"]["source"]`. In another, increase only `recipes["07"]["first"]` by one. Point `--review` in `$final` at each copy in turn and repeat with `--plan`. Both should stop before printing a plan and name 07 and the changed field. Restore the original planning variables afterwards.

## If a render stops

1. Check that the previous Blender process has ended. A lost connection to a terminal can leave a healthy render running. Inspect the timestamps under the private frame folder before starting another process.
2. Read the last camera log in `Logs`. Each command has a fresh timestamped folder. After a successful camera, `completed.jsonl` records the size in bytes, new and total picture counts, elapsed seconds, free disk space and a provisional time estimate for the remaining work. Scene cost varies. A short shot's estimate is especially uncertain.
3. Use the same command with `--plan` to inspect existing receipts and intact PNG envelopes. The script compares the exact Blender file, edit and renderer signatures, shot number, first global picture, count, gate, depth and sample cap. The Blender renderer checks its version and OptiX device for a partially complete run.
4. Resume the same command after resolving the underlying issue. Ignore `in-progress.png` when counting complete pictures. A fresh render writes that temporary image and replaces the numbered destination only when the image is complete. A changed shot or different quality needs a fresh directory. Preserve the earlier files. FFmpeg verifies the compressed pixels when it decodes every frame during assembly.
