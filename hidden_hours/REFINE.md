# Refining the landing

The [first full-size screening](FINAL-REVIEW.md) revealed a straight rim at the lower end of the shank and a sharp join between the rear toe and pad. In the same close-up, the first six pictures of a line cross pale snow. The original lighting and camera movement work well on the following pictures. A separate working copy lets us compare the two revisions at the same instant.

## Reopen the original

Use the reviewed, lettered V8 project in **Windows Blender 5.1.2**. The project already contains the supplied robin and its textures. Keep the system font available. Run from the matching source folder, with the original movie, recording and project files outside it. Set `$blender` to the verified Blender executable. Choose a new version folder for each attempt. A failed check can leave a `check-*.blend` file for diagnosis. Only a verified copy receives the name `05.blend`.

```powershell
$homeFilm = Join-Path $env:USERPROFILE 'Videos\The Hidden Hours'
$original = Join-Path $homeFilm 'Film\V8'
$root = Join-Path $homeFilm 'Film\V9'
$map = Join-Path $homeFilm 'Private\MapV2\edit.json'
$review = Join-Path $original 'Review\Animatic\audit.json'
$shot = Join-Path $root 'Shots\05.blend'
$flags = @('--background','--factory-startup','--disable-autoexec','--python-exit-code','1')
& $blender @flags "$original\Shots\05.blend" --python hidden_hours/refine.py -- --map $map --review $review --out $shot
if ($LASTEXITCODE) {throw 'Inspect the source, joints and lettering before rendering'}
```

[refine.py](refine.py) checks the source camera, edit, renderer and clock against the original complete review. It applies [the joint treatment](ankle_finish.py) and [the snow adjustment](snow_ink.py) once in memory. It saves a new compressed project and reopens it without running embedded scripts. The scene property **HH landing finish** records the source digest and local adjustments. The existing camera, rig, eyes, bill, wrists, ankles, sockets, toe movement, focus, aperture, shutter, lettering, spacing and fades are compared across all 146 frames. The verification includes the original grip, feather maps, credit and the edited exposure curve. Control checks alone cannot tell us how a seam or a word reads in motion.

## Compare the pictures

Run one command at a time on the Windows GPU. The image test uses the same sampling, denoising and shutter as the finished original. Open corresponding numbered PNGs from **V8 → Frames → Final → 05** and **V9 → Frames → Pilot64 → 05** at 100%. The filenames start at 000609. Local offset 73 is Blender frame 74 in this shot, picture 682 in the movie and Blender frame 683 in the complete edit.

```powershell
& $blender @flags $shot --python hidden_hours/inspect_shot.py -- --type-rays 64 --frames 0 11 50 59 60 62 64 65 72 73 74 75 76 79 82 90 100 101 145
if ($LASTEXITCODE) {throw 'Review the measured clearance and voice positions'}
& $blender @flags $shot --python hidden_hours/render.py -- --stage master --samples 64 --frames 59 60 61 62 63 64 65 72 73 74 75 76 79 100 --out "$root\Frames\Pilot64"
if ($LASTEXITCODE) {throw 'Inspect the last native test exposure'}
```

- Check the [original projected joints](TUNING-CHECK.md#landing-reference-for-a-separate-revision) against the new ones. Look for an uninterrupted outline through the shank, a fold at the rear toe, steady shadows, soft compression and two distinct grips. Check early extension and late compression as well as the instant of contact.
- At global pictures 668–673 compare median stroke brightness and contrast using identical sample locations on both PNGs. Look for a quick flash, clipped strokes or a halo. At 682 the strength should be back at the original level. Verify the effect in the encoded movie as well.
- Reject a regression and keep the screened version. If the comparison passes, copy the sixteen unchanged projects and matching review sequences into the fresh version. Use the same clean 07 photograph and MapV2. Render the changed 05 review sequence and screen the entire new [animatic](RENDERING.md) before resuming the production queue.

For the [native sequence](RENDERING.md#final-images), use the **new** review audit. The original 05 frames belong with their own source. Reuse only the new 05 pilot frames and their matching recipe alongside the sixteen unchanged sequences. Recreate both edits, the 05 [clean photograph](STILLS.md), the [two full-size exports](ASSEMBLY.md) and the [smaller playback copy](PROJECTOR-CHECK.md). Check the complete movies, compare the sound and review moving footage again before selecting the delivery.

## Adjust the ankle reflection

The [first comparison](REFINE-CHECK.md) found a small wet glint on both ankles. At local offset 79, the mean brightness of a 15 × 15 pixel patch reached 161 near the camera and 129 on the far foot, with surrounding values of 68 and 45. Rays through those patches hit the first few rings of the lower leg. A second version uses the existing grain coordinate to add 0.13 to the roughness through ring 3.4, falling smoothly to zero by ring 6.1. Only the two shanks use the new material. In the Shader Editor, find **Robin | Lower shank** and adjust **To Min** on **Fold to plated skin** to change the amount. The original pore texture, pigment and light directions remain in place.

For this comparison start again with the original V8 camera, its review and MapV2 from the first command. Keep V9 intact.

```powershell
$root = Join-Path $homeFilm 'Film\V10'
$shot = Join-Path $root 'Shots\05.blend'
& $blender @flags "$original\Shots\05.blend" --python hidden_hours/refine.py -- --map $map --review $review --out $shot --soften-folds
if ($LASTEXITCODE) {throw 'Inspect the saved skin material and control comparison'}
& $blender @flags $shot --python hidden_hours/render.py -- --stage master --samples 64 --frames 59 64 73 75 78 79 80 100 --out "$root\Frames\Pilot64"
if ($LASTEXITCODE) {throw 'Inspect the last lower-leg sample'}
```

Compare both versions at 73, 75, 79 and 100. Look for a highlight that describes the rounded fold without taking attention from the gripping toes. Check 78–80 for an expanded light patch or a sudden change in brightness. Recheck the snow page at 59 and 64. Use the same version for the selected 05 project, its preview, still and all native pictures.
