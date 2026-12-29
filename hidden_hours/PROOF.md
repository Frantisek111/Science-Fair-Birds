# Approach and landing proof

The test joins **04** and **05**. Watch the feet hang just above the rail as the wing fan opens. The next lens comes in close enough to see the toes curl. A trace of movement in the snow reveals first contact before the cut back to the whole animal.

## Set up the private edit

Use the isolated Windows project checkout, Blender 5.1.2, Python 3.11 with NumPy and FFmpeg on the process path. Confirm the Windows checkout and session revision before each run. Keep the recording, words, projects and rendered media outside Git. Set `$blender` to the installed executable and `$music` to the approved local MP3. Use a fresh version number for any new camera, voice or sample pass.

```powershell
$homeFilm = Join-Path $env:USERPROFILE 'Videos\The Hidden Hours'
$voice = Join-Path $homeFilm 'Private\VoiceV1\confirmed.json'
$map = Join-Path $homeFilm 'Private\MapV1'
$pass = Join-Path $homeFilm 'Proof\V1'
$clean = Join-Path $pass 'Clean'
$shots = Join-Path $pass 'Shots'
$editMap = Join-Path $map 'edit.json'
$words = Join-Path $map 'words.json'
$flags = @('--background','--factory-startup','--disable-autoexec','--python-exit-code','1')
py -3.11 hidden_hours/listen.py --music $music --words $voice --reviewed --out $map
if ($LASTEXITCODE) { throw 'Review the source or timings' }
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
    & $blender @flags --python hidden_hours/build.py -- --map $editMap --id $id --out $clean
    if ($LASTEXITCODE) { throw "Build $id" }
    $file = Join-Path $clean "$id.blend"
    & $blender @flags $file --python hidden_hours/inspect_shot.py -- --clean
    if ($LASTEXITCODE) { throw "Inspection $id" }
    if ($id -eq '04') {
        $picks = @(0, ($launch+4), ($launch+10), [int]($flight.n/2), ($flight.n-1))
    } else {
        $picks = @(0, ($touch-6), $touch, ($touch+6), ($grip.n-1))
    }
    & $blender @flags $file --python hidden_hours/render.py -- --stage check --out "$pass\Check" --frames @picks
    if ($LASTEXITCODE) { throw "Camera check $id" }
}
```

In the flight view, check wing tips, gaze, yellow breast, white cheeks, feet and all four framing edges. Look at the near pad on the macro cut, the direction of the talons, light under the grip, snow release and the return to a quiet body pose. Review actual frames before committing to a moving test.

## Review the private typography and motion

```powershell
foreach ($id in @('04','05')) {
    & $blender @flags --python hidden_hours/build.py -- --map $editMap --id $id --words $words --out $shots
    if ($LASTEXITCODE) { throw "Voice build $id" }
    $file = Join-Path $shots "$id.blend"
    & $blender @flags $file --python hidden_hours/inspect_shot.py --
    if ($LASTEXITCODE) { throw "Voice inspection $id" }
}
```

Use the local **one-based** `HH_TYPE` first and last numbers to choose a visible frame. Subtract one for `--frames` on both tools. A diagnostic such as `--type-rays 16 --frames 17 20` samples the strokes at those offsets. A blocked ray can mean intentional wing overlap or an obstruction. Inspect a still to distinguish those cases. Only clean original CGI without any words leaves the PC.

```powershell
foreach ($id in @('04','05')) {
    $file = Join-Path $shots "$id.blend"
    & $blender @flags $file --python hidden_hours/render.py -- --stage proof --width 960 --samples 6 --out "$pass\Frames"
    if ($LASTEXITCODE) { throw "Moving proof $id" }
}
```

The proof uses 960 × 402 RGB pictures. Each shot has its own subfolder with six-digit **zero-based global** filenames. Rerun the same command after interruption. Check the skip count on a repeated frame. Each receipt records the saved shot hash, renderer hash, clock hash, device, Blender version, first global picture and settings. The render replaces a temporary image only after checking its PNG header and end marker. Final assembly also decodes the sequence. A different receipt requires a fresh directory.

For representative native images use `--stage still --frames` with selected local offsets and a separate destination. Record seconds per image, available memory, storage, denoising quality and motion. The complete animatic and native proofs must be reviewed before starting the full sequence.
