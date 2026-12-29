# Approach and landing proof

The test joins **04** and **05**. Watch the feet hang just above the rail as the wing fan opens. The next lens comes in close enough to see the toes curl. A trace of movement in the snow reveals first contact before the cut back to the whole animal.

The owner selected the [supplied Eurasian robin](../film/ROBIN-ASSET.md) for all production shots. Set `$model` to the full path of the original `eurasian robin_free.fbx` beside its PNG files in the private extracted folder. Keep the originals in place. The scene uses the supplied animation and upper body with a removable mask over the lower legs. Two separately articulated feet fit the round perch. The earlier [V1](PROOF-REVIEW.md) and [V2](SECOND-LOOK.md) studies used different bird geometry. Keep them separate from the new **RobinV1** check.

## Set up the private edit

Use the isolated Windows project checkout, Blender 5.1.2, Python 3.11 with NumPy and FFmpeg on the process path. Confirm the Windows checkout and session revision before each run. Keep the recording, words, projects and rendered media outside Git. Set `$blender` to the installed executable and `$music` to the approved local MP3. Reuse [MapV1](TIMING.md) for all camera tests. Use a fresh proof version for a different camera, voice or sample pass.

```powershell
$homeFilm = Join-Path $env:USERPROFILE 'Videos\The Hidden Hours'
$voice = Join-Path $homeFilm 'Private\VoiceV1\confirmed.json'
$map = Join-Path $homeFilm 'Private\MapV1'
$pass = Join-Path $homeFilm 'Proof\RobinV1'
$model = Read-Host 'Full path to the supplied Eurasian robin FBX'
$clean = Join-Path $pass 'Clean'
$shots = Join-Path $pass 'Shots'
$editMap = Join-Path $map 'edit.json'
$words = Join-Path $map 'words.json'
$flags = @('--background','--factory-startup','--disable-autoexec','--python-exit-code','1')
if (-not (Test-Path -LiteralPath $editMap)) {
    py -3.11 hidden_hours/listen.py --music $music --words $voice --reviewed --start 1.4333333333333333 --out $map
    if ($LASTEXITCODE) { throw 'Review the source or timings' }
}
$clock = Get-Content -Raw -Encoding UTF8 $editMap | ConvertFrom-Json
$flight = $clock.scenes | Where-Object id -eq '04'
$grip = $clock.scenes | Where-Object id -eq '05'
$launch = $flight.events.launch
$touch = $grip.events.contact
```

`--reviewed` keeps the supplied corroborated rows. It never completes a partial transcript. The word pass operates on decoded recording milliseconds. The edit map applies the music offset exactly once to create `words.json`. Check the printed contact difference, voice coverage, `markers.csv` and the actual recording. A strong onset should coincide with the near pad touching wood. To move the music cut, set `--start` in seconds and write a fresh map. Rebuild every dependent project from that map.

## Check the clean cameras

```powershell
foreach ($id in @('04','05')) {
    & $blender @flags --python hidden_hours/build.py -- --map $editMap --id $id --model $model --out $clean
    if ($LASTEXITCODE) { throw "Build $id" }
    $file = Join-Path $clean "$id.blend"
    & $blender @flags $file --python hidden_hours/inspect_shot.py -- --clean
    if ($LASTEXITCODE) { throw "Inspection $id" }
    if ($id -eq '04') {
        $picks = @(0, ($launch+4), ($launch+10), [int]($flight.n/2), ($flight.n-1))
    } else {
        $picks = @(0, ($touch-6), $touch, ($touch+3), ($touch+6), ($touch+10), ($grip.n-1))
    }
    & $blender @flags $file --python hidden_hours/render.py -- --stage check --out "$pass\Check" --frames @picks
    if ($LASTEXITCODE) { throw "Camera check $id" }
}
```

In the flight view, check wing tips, gaze, orange breast, overlapping feather edges, lower legs, feet and all four framing edges. Look at the near pad on the macro cut, the direction of the talons, light under the grip, snow release and the return to a quiet body pose. Review actual frames before committing to a moving test.

The inspector checks the source armature, skinning, action strips, packed maps, credit and the gap between each new shin and its attachment on the posed bird. It projects the actual deformed meshes through the camera. It prints the largest relative focal length step away from hard cuts. Check any abrupt jump against the pictures. A ray aimed at the eye can hit `robin_body` or a translucent feather card. Inspect the image directly for occlusion. On 05, read the paired clearance reports in near, far order. Values use Blender units. Zero means the deformed toe surface meets the ideal round rail. A negative value indicates penetration into the cylinder. The second number counts vertices inside the apron. It should stay at zero.

## Review the private typography and motion

```powershell
foreach ($id in @('04','05')) {
    & $blender @flags --python hidden_hours/build.py -- --map $editMap --id $id --model $model --words $words --out $shots
    if ($LASTEXITCODE) { throw "Voice build $id" }
    $file = Join-Path $shots "$id.blend"
    if ($id -eq '04') { $ink = @(8, 40, 71, 140) } else { $ink = @(0, 6, 73) }
    & $blender @flags $file --python hidden_hours/inspect_shot.py -- --type-rays 16 --frames @ink
    if ($LASTEXITCODE) { throw "Voice inspection $id" }
    $cleanFile = Join-Path $clean "$id.blend"
    & $blender @flags $cleanFile --python hidden_hours/render.py -- --stage check --out "$pass\Check" --frames @ink
    if ($LASTEXITCODE) { throw "Clean reference $id" }
    & $blender @flags $file --python hidden_hours/render.py -- --stage check --out "$pass\PrivateCheck" --frames @ink
    if ($LASTEXITCODE) { throw "Private check $id" }
}
```

The offsets above are active under MapV1. Expect 44 pictures carrying type in 04 and 23 in 05. For a different cut, use the local **one-based** `HH_TYPE` first and last numbers to choose a visible frame. Subtract one for `--frames` on both tools. A blocked ray can mean intentional wing overlap or an obstruction. Inspect a still to distinguish those cases. Keep every robin frame on the owner's PC, including clean images, contact sheets and the phone photograph.

### Compare the branch light

The first robin check showed a readable orange breast and a glint on the eye, with weak separation on the shaded wing, iris and shins. The near side panel filled 19.5% of the last wide picture. For **RobinV2**, compare 04 offsets 0, 17, 24, 43, 70, 123 and 140 against the same pictures from RobinV1. Check the near wing and the edge of the iris, the brightness of snow near the twig, separation of the two braking fans and the cabinet edge. The new bounce light is fixed in the world. Watch for a hot spot as the bird passes it.

Rebuild 04 in a fresh folder and inspect both the lettered and clean files. The light is confined to 03 and 04. The revised camera turn affects only 04. Keep the approved 05 projects from the first check if their source map and settings are unchanged. Copy the projects into the matching new folders only if the destination files are absent and confirm identical hashes. Keep every version separately for comparison.

### Compare the sky with the rail

Use the same source revision, map, camera, sample count and shutter for each pair. The check profile renders both at 1280 × 536 with six samples and a closed shutter. A picture from an earlier camera version would measure the camera change along with the lettering. The two key filenames are `04/000574.png` and `05/000575.png` in both the Check and PrivateCheck folders. Check the revised `HH_TYPE` report for the same external font on both sides, preferably `seguisb.ttf`, with `ink_strength` near 1.569 on the phrase crossing the cut.

1. Use the private inspector's projected box in left, bottom, right, top order. Multiply horizontal coordinates by image width. For the upper image row multiply one minus top by image height. For the lower image row use one minus bottom.
2. Compare the same crop in each image. Convert both to 8-bit grayscale and then to signed or floating point values before subtraction. Take the 95th percentile of the absolute differences. Save the number and blocked ray count privately.
3. In [V1](PROOF-REVIEW.md) the wide frame at 04 offset 140 gave only 45 levels out of 255, with two of 16 sampled strokes behind the wing. One picture later the macro gave 218 and no blocked strokes. Inspect both at the intended viewing size. Look for a clear phrase that survives the cut and a wing that still passes naturally in front of the letters. Noise also affects the difference score.

### Watch the joined motion

```powershell
foreach ($id in @('04','05')) {
    $file = Join-Path $shots "$id.blend"
    & $blender @flags $file --python hidden_hours/render.py -- --stage proof --width 1600 --samples 16 --out "$pass\Frames"
    if ($LASTEXITCODE) { throw "Moving proof $id" }
}
```

The proof uses 1600 × 670 RGB pictures. Each shot has its own subfolder with six-digit **zero-based global** filenames. Rerun the same command after interruption. Check the skip count on a repeated frame. Each receipt records the saved shot hash, renderer hash, clock hash, device, Blender version, first global picture and settings. The render replaces a temporary image only after checking its PNG header and end marker. Final assembly also decodes the sequence. A different receipt requires a fresh directory.

For representative native images use `--stage still --frames` with selected local offsets and a separate destination. Record seconds per image, available memory, storage, denoising quality and motion. The complete animatic and native proofs must be reviewed before starting the full sequence.
